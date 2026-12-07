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
$conflicts = $false
foreach ($dir in Get-ChildItem -LiteralPath $source -Directory) {
    $file = Join-Path $dir.FullName 'SKILL.md'
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { continue }
    $target = Join-Path $Destination $dir.Name
    $targetFile = Join-Path $target 'SKILL.md'
    if (Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue) {
        if (Test-Path -LiteralPath $targetFile -PathType Leaf) {
            Write-Host "Keep existing: $target"
        } else {
            Write-Warning "Conflict: $target lacks SKILL.md. Repair or move the entry, then retry."
            $conflicts = $true
        }
        continue
    }
    if ($Symlink) { Write-Host "symlink $file -> $target" } else { Write-Host "copy $file -> $target" }
    if ($Apply) {
        New-Item -Path $Destination -Name $dir.Name -ItemType Directory | Out-Null
        try {
            if ($Symlink) {
                New-Item -Path $targetFile -ItemType SymbolicLink -Value $file | Out-Null
                if (-not (Test-Path -LiteralPath $targetFile -PathType Leaf)) { throw 'Symbolic link target is unavailable.' }
            } else {
                $temporary = Join-Path $target ('.copy-' + [Guid]::NewGuid().ToString('N'))
                $stream = [IO.File]::Open($temporary, [IO.FileMode]::CreateNew)
                try {
                    $stream.Dispose()
                    Copy-Item -LiteralPath $file -Destination $temporary
                    # Same-directory move publishes only a complete file, without overwriting.
                    [IO.File]::Move($temporary, $targetFile)
                } finally { [IO.File]::Delete($temporary) }
            }
        } catch {
            # Non-recursive delete: never remove a directory that now contains data.
            try { [IO.Directory]::Delete($target, $false) }
            catch { Write-Warning "Inspect incomplete directory: $target" }
            Write-Warning "Install failed: $target. Retry with copy mode if links are unavailable."
            throw
        }
    }
}
if ($conflicts) { exit 1 }
