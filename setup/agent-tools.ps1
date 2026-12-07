# SPDX-License-Identifier: AGPL-3.0-only
#Requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('claude','codex','opencode','copilot-cli','pi')][string]$Agent,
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
if ($env:AGENT_KIT_PYTHON) {
    & $env:AGENT_KIT_PYTHON -B $engine @arguments
    exit $LASTEXITCODE
}
if (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue) {
    & python.exe -c 'import sys; sys.exit(sys.version_info < (3, 10))'
    if ($LASTEXITCODE -eq 0) {
        & python.exe -B $engine @arguments
        exit $LASTEXITCODE
    }
}
if (Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue) {
    & py.exe -3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'
    if ($LASTEXITCODE -eq 0) {
        & py.exe -3 -B $engine @arguments
        exit $LASTEXITCODE
    }
}
throw 'Install Python 3.10+ on PATH, or set AGENT_KIT_PYTHON to an existing Python executable.'
