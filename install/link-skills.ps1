# SPDX-License-Identifier: AGPL-3.0-only
#Requires -Version 5.1
[CmdletBinding()]
param(
    [ValidateSet('claude', 'codex', 'opencode')][string]$Agent = 'claude',
    [string]$Destination,
    [switch]$Symlink,
    [switch]$Apply
)
$ErrorActionPreference = 'Stop'
if (-not $Destination) {
    switch ($Agent) {
        'claude' {
            $config = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
            $Destination = Join-Path $config 'skills'
        }
        'codex' { $Destination = Join-Path $HOME '.agents\skills' }
        'opencode' {
            $config = if ($env:XDG_CONFIG_HOME) { $env:XDG_CONFIG_HOME } else { Join-Path $HOME '.config' }
            $Destination = Join-Path $config 'opencode\skills'
        }
    }
}
$Destination = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\skills')).Path
if ($Destination.TrimEnd('\', '/') -eq $source) { throw 'Destination is the source directory.' }
if ($Apply) { Write-Host 'Mode: apply'; [void][IO.Directory]::CreateDirectory($Destination) }
else { Write-Host 'Mode: dry-run' }
foreach ($dir in Get-ChildItem -LiteralPath $source -Directory) {
    $file = Join-Path $dir.FullName 'SKILL.md'
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { continue }
    $target = Join-Path $Destination $dir.Name
    if (Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue) {
        Write-Host "Keep existing: $target"
        continue
    }
    if ($Symlink) { Write-Host "symlink $file -> $target" } else { Write-Host "copy $file -> $target" }
    if ($Apply) {
        New-Item -Path $Destination -Name $dir.Name -ItemType Directory | Out-Null
        $targetFile = Join-Path $target 'SKILL.md'
        if ($Symlink) {
            New-Item -Path $targetFile -ItemType SymbolicLink -Value $file | Out-Null
        } else { [IO.File]::Copy($file, $targetFile, $false) }
    }
}
