# SPDX-License-Identifier: AGPL-3.0-only
#Requires -Version 5.1
[CmdletBinding()]
param([switch]$Apply, [switch]$Claude, [switch]$Codex, [switch]$OpenCode, [switch]$PrerequisitesOnly)
$ErrorActionPreference = 'Stop'
$failed = 0
$agentBin = Join-Path $HOME '.local\agent-cli'
function Refresh-Path {
    # Keep existing process entries, then pick up paths added by installers.
    $paths = @($env:Path, [Environment]::GetEnvironmentVariable('Path', 'Machine'),
        [Environment]::GetEnvironmentVariable('Path', 'User'), $agentBin, (Join-Path $HOME '.local\bin'))
    $env:Path = (($paths -split ';' | Where-Object { $_ } | Select-Object -Unique) -join ';')
}
function Find-Exe([string]$Name) {
    Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
}
function Run-Install([string]$Exe, [string[]]$Arguments) {
    Write-Host ('  {0} {1}' -f $Exe, ($Arguments -join ' '))
    if ($Apply) {
        $global:LASTEXITCODE = 0
        & $Exe @Arguments
        if ($LASTEXITCODE -ne 0) { throw "$Exe exited with code $LASTEXITCODE" }
        Refresh-Path
    }
}
function Install-Package([string]$Id, [string]$ScoopPackage) {
    if (Find-Exe winget.exe) {
        Run-Install winget.exe @('install', '--id', $Id, '--exact', '--source', 'winget',
            '--accept-package-agreements', '--accept-source-agreements')
    } elseif (Get-Command scoop -ErrorAction SilentlyContinue) {
        Run-Install scoop @('install', $ScoopPackage)
    } else { throw 'Install WinGet (App Installer) or Scoop first.' }
}
function Test-NodeLts {
    $node = Find-Exe node.exe
    if (-not $node -or -not (Find-Exe npm.cmd)) { return $false }
    & $node.Source -e 'process.exit(process.release.lts && [22, 24, 26].includes(Number(process.versions.node.split(''.'')[0])) ? 0 : 1)'
    return ($LASTEXITCODE -eq 0)
}
function Find-OpenCode {
    Find-Exe opencode
}
function Test-OpenCodeVersion($Command) {
    $version = & $Command.Source --version
    $exitCode = $LASTEXITCODE
    $text = ($version -join "`n").Trim()
    Write-Host "  OpenCode version: $text"
    return ($exitCode -eq 0 -and $text -match '^(?:OpenCode\s+)?v?2\.\d+\.\d+(?:[+-][a-zA-Z0-9.+-]+)?$')
}
function Install-OpenCode {
    $existing = Find-OpenCode
    if ($existing) {
        if (-not (Test-OpenCodeVersion $existing)) {
            throw 'OpenCode v2 is required. The existing install was not replaced; select the v2 binary on PATH and retry.'
        }
        return
    }
    $arch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    switch ($arch) {
        AMD64 { $platform = 'x64' }
        ARM64 { $platform = 'arm64' }
        default { throw "No official OpenCode v2 binary for $arch." }
    }
    $url = "https://opencode.ai/update/api/latest/cli/opencode/opencode-windows-$platform.zip"
    Write-Host "  Download standalone OpenCode v2: $url"
    if (-not $Apply) { return }
    $temporary = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($temporary)
    try {
        $zipPath = Join-Path $temporary 'opencode.zip'
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zipPath
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [IO.Compression.ZipFile]::OpenRead($zipPath)
        try {
            $entries = @($zip.Entries | Where-Object { $_.Name -ieq 'opencode.exe' })
            if ($entries.Count -ne 1) { throw 'Expected one opencode.exe in the official ZIP.' }
            $candidate = Join-Path $temporary 'opencode.exe'
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entries[0], $candidate)
        } finally { $zip.Dispose() }
        if (-not (Test-OpenCodeVersion ([pscustomobject]@{ Source = $candidate }))) { throw 'Downloaded executable is not OpenCode v2.' }
        [void][IO.Directory]::CreateDirectory($agentBin)
        [IO.File]::Copy($candidate, (Join-Path $agentBin 'opencode.exe'), $false)
    } finally { Remove-Item -LiteralPath $temporary -Recurse -Force }
}
function Add-Step([string]$Name, [scriptblock]$Action) {
    try { & $Action } catch {
        Write-Warning ('{0}: {1}' -f $Name, $_.Exception.Message)
        $script:failed++
    }
}
function Ensure-SecretsTemplate {
    $dir = Join-Path $HOME '.agent-secrets'
    Write-Host "Ensure local folder and README template (verify permissions before storing values): $dir"
    if (-not $Apply) { return }
    $entry = Get-Item -LiteralPath $dir -Force -ErrorAction SilentlyContinue
    if ($entry -and (-not $entry.PSIsContainer -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint))) {
        throw 'Refusing an unexpected secrets-folder entry.'
    }
    [void][IO.Directory]::CreateDirectory($dir)
    $readme = Join-Path $dir 'README.md'
    if (-not (Get-Item -LiteralPath $readme -Force -ErrorAction SilentlyContinue)) {
        $stream = [IO.File]::Open($readme, [IO.FileMode]::CreateNew)
        try {
            $text = [Text.Encoding]::UTF8.GetBytes("# Local secrets - never commit or share`nOne value per file. Name: <service>-<account>-<purpose>.txt. No values in this README.`n")
            $stream.Write($text, 0, $text.Length)
        } finally { $stream.Dispose() }
    }
}
# Process-local only. This script does not persist environment settings.
$env:UV_NO_MODIFY_PATH = '1'
$env:NPM_CONFIG_AUDIT = 'false'
$env:NPM_CONFIG_FUND = 'false'
$env:NPM_CONFIG_UPDATE_NOTIFIER = 'false'
Refresh-Path
if ($Apply) { Write-Host 'Mode: apply' } else { Write-Host 'Mode: dry-run' }
$packages = @(
    @('git.exe', 'Git.Git', 'git'),
    @('gh.exe', 'GitHub.cli', 'gh'),
    @('uv.exe', 'astral-sh.uv', 'uv'),
    @('rg.exe', 'BurntSushi.ripgrep.MSVC', 'ripgrep'),
    @('jq.exe', 'jqlang.jq', 'jq')
)
if (-not $PrerequisitesOnly) { $packages += @(
    @('gitleaks.exe', 'Gitleaks.Gitleaks', 'gitleaks'),
    @('actionlint.exe', 'rhysd.actionlint', 'actionlint')
) }
foreach ($pkg in $packages) {
    if (-not (Find-Exe $pkg[0])) { Add-Step $pkg[0] { Install-Package $pkg[1] $pkg[2] } }
}
Add-Step 'Node.js LTS' {
    if (Test-NodeLts) { return }
    if (Find-Exe node.exe) {
        throw 'Existing Node/npm is unsupported; select a supported Node LTS (22, 24 or 26) with npm on PATH and retry. No replacement was made.'
    }
    Install-Package 'OpenJS.NodeJS.LTS' 'nodejs-lts'
}
if (-not $PrerequisitesOnly -and -not (Find-Exe pre-commit.exe)) { Add-Step 'pre-commit' { Run-Install uv.exe @('tool', 'install', 'pre-commit') } }
$requested = @($packages | ForEach-Object { $_[0] }) + @('node.exe', 'npm.cmd')
if (-not $PrerequisitesOnly) { $requested += 'pre-commit.exe' }
foreach ($agent in @(@($Claude, 'claude', '@anthropic-ai/claude-code'), @($Codex, 'codex', '@openai/codex'))) {
    if (-not $agent[0]) { continue }
    $exe = "$($agent[1]).cmd"
    if (Find-Exe "$($agent[1]).exe") { $exe = "$($agent[1]).exe" }
    $requested += $exe
    if (-not (Find-Exe $exe)) {
        Add-Step $agent[1] {
            if ($Apply -and -not (Test-NodeLts)) { throw 'Node.js LTS and npm are required.' }
            Run-Install npm.cmd @('install', '-g', '--prefix', $agentBin, $agent[2])
        }
    }
}
Add-Step 'secrets template' { Ensure-SecretsTemplate }
if ($OpenCode) { Add-Step 'OpenCode v2' { Install-OpenCode } }
Write-Host "`nVerification (current PATH):"
if ($OpenCode) {
    $command = Find-OpenCode
    if (-not $command) { Write-Host '  MISSING opencode'; if ($Apply) { $failed++ } }
    elseif (Test-OpenCodeVersion $command) { Write-Host '  OK      opencode (v2)' }
    else { Write-Host '  UNSUPPORTED opencode'; $failed++ }
}
foreach ($exe in $requested) {
    $available = if ($exe -eq 'node.exe') { Test-NodeLts } else { Find-Exe $exe }
    if ($exe -eq 'node.exe' -and -not $available -and (Find-Exe node.exe)) { Write-Host '  UNSUPPORTED node.exe (or npm missing)'; $failed++ }
    elseif ($available) { Write-Host "  OK      $exe" }
    else { Write-Host "  MISSING $exe"; if ($Apply) { $failed++ } }
}
if ($failed -gt 0) { exit 1 }
