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
if (($Tool -contains 'pre-commit' -or $Tool -contains 'agents-md') -and -not $Repo) {
    throw '-Repo is required for pre-commit or agents-md.'
}
if ($env:AGENT_KIT_PYTHON) {
    & $env:AGENT_KIT_PYTHON -c 'import sys; sys.exit(sys.version_info < (3, 10))'
} elseif (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue) {
    & python.exe -c 'import sys; sys.exit(sys.version_info < (3, 10))'
} elseif (Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue) {
    & py.exe -3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'
} else { throw 'Install Python 3.10+ or set AGENT_KIT_PYTHON before running the kit.' }
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10+ is required; set AGENT_KIT_PYTHON to select it.' }
$bootstrap = @{ PrerequisitesOnly = $true; Apply = $Apply }
$setup = @{ Agent = $Agent; Tool = $Tool; Repo = $Repo; Apply = $Apply }
$skills = @{ Apply = $Apply }
switch ($Agent) {
    'claude' { $bootstrap.Claude = $true; $skills.Agent = $Agent }
    'codex' { $bootstrap.Codex = $true; $skills.Agent = $Agent }
    'opencode' { $bootstrap.OpenCode = $true; $skills.Agent = $Agent }
    'copilot-cli' {
        Write-Host 'Prerequisite: install Copilot CLI using its official guide.'
        $config = if ($env:COPILOT_HOME) { $env:COPILOT_HOME } else { Join-Path $HOME '.copilot' }
        $skills.Destination = Join-Path $config 'skills'
    }
    'pi' {
        Write-Host 'Prerequisite: install Pi using its official guide.'
        $config = if ($env:PI_CODING_AGENT_DIR) { $env:PI_CODING_AGENT_DIR } else { Join-Path $HOME '.pi\agent' }
        $skills.Destination = Join-Path $config 'skills'
    }
}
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
