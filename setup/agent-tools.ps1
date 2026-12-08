# SPDX-License-Identifier: AGPL-3.0-only
#Requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('claude','codex')][string]$Agent,
    [Parameter(Mandatory)][ValidateSet('tokeneconomizer','ccusage','open-code-review','repomix','gitleaks','pre-commit','actionlint','agents-md')][string[]]$Tool,
    [string]$Repo,
    [switch]$Apply
)
$ErrorActionPreference = 'Stop'
$engine = Join-Path $PSScriptRoot 'agent_tools.py'
$arguments = @('--host', $Agent)
foreach ($name in $Tool) { $arguments += @('--tool', $name) }
if ($Repo) { $arguments += @('--repo', $Repo) }
if ($Apply) { $arguments += '--apply' }
. (Join-Path $PSScriptRoot 'resolve-python.ps1')
$names = if ($env:AGENT_KIT_PYTHON) { @($env:AGENT_KIT_PYTHON) } else { @('python.exe', 'py.exe') }
foreach ($name in $names) {
    $launcher = Find-KitPython $name
    if (-not $launcher) { continue }
    $flags = if ([IO.Path]::GetFileName($launcher) -ieq 'py.exe') { @('-3') } else { @() }
    & $launcher @flags -I -B -c 'import sys; sys.exit(sys.version_info < (3, 10))'
    if ($LASTEXITCODE -eq 0) {
        & $launcher @flags -I -B $engine @arguments
        exit $LASTEXITCODE
    }
}
throw 'Install Python 3.10+ on PATH, or set AGENT_KIT_PYTHON to an existing Python executable.'
