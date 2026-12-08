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
if (($Tool -contains 'pre-commit' -or $Tool -contains 'agents-md') -and -not $Repo) {
    throw '-Repo is required for pre-commit or agents-md.'
}
$pythonOK = $false
$versionProbe = 'import sys; sys.exit(sys.version_info < (3, 10))'
if ($env:AGENT_KIT_PYTHON) {
    & $env:AGENT_KIT_PYTHON -I -B -c $versionProbe
    $pythonOK = ($LASTEXITCODE -eq 0)
} else {
    if (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue) {
        & python.exe -I -B -c $versionProbe
        $pythonOK = ($LASTEXITCODE -eq 0)
    }
    if (-not $pythonOK -and (Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue)) {
        & py.exe -3 -I -B -c $versionProbe
        $pythonOK = ($LASTEXITCODE -eq 0)
    }
}
if (-not $pythonOK) { throw 'Python 3.10+ is required; set AGENT_KIT_PYTHON to select it.' }
$bootstrap = @{ PrerequisitesOnly = $true; Apply = $Apply }
$setup = @{ Agent = $Agent; Tool = $Tool; Repo = $Repo; Apply = $Apply }
$skills = @{ Apply = $Apply }
switch ($Agent) {
    'claude' { $bootstrap.Claude = $true; $skills.Agent = $Agent }
    'codex' { $bootstrap.Codex = $true; $skills.Agent = $Agent }
}
# The bootstrap's process-local PATH and installer flags are needed by its
# downstream stages, but must not survive this script (even on a failed preview).
$environment = @{}
foreach ($name in @('Path', 'UV_NO_MODIFY_PATH', 'NPM_CONFIG_AUDIT', 'NPM_CONFIG_FUND', 'NPM_CONFIG_UPDATE_NOTIFIER')) {
    $environment[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
}
try {
    Write-Host '1) Prerequisites'
    $global:LASTEXITCODE = 0
    & (Join-Path $PSScriptRoot 'bootstrap\windows.ps1') @bootstrap
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host '2) Step 0: agent tools'
    & (Join-Path $PSScriptRoot 'setup\agent-tools.ps1') @setup
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host '3) Skills'
    $global:LASTEXITCODE = 0
    & (Join-Path $PSScriptRoot 'install\link-skills.ps1') @skills
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if (-not $Apply) {
        $cmd = "& '" + $PSCommandPath.Replace("'", "''") + "' -Agent $Agent -Tool " + ($Tool -join ',')
        if ($Repo) { $cmd += " -Repo '" + $Repo.Replace("'", "''") + "'" }
        Write-Host "Apply after review: $cmd -Apply"
    }
} finally {
    foreach ($name in $environment.Keys) {
        [Environment]::SetEnvironmentVariable($name, $environment[$name], 'Process')
    }
}
