# SPDX-License-Identifier: AGPL-3.0-only
# Resolve launchers without PowerShell's current-directory or relative PATH lookup.
function Find-KitPython([string]$Name) {
    if ($Name -match '^(?:[A-Za-z]:[\\/]|\\\\[^\\]+\\[^\\]+)') {
        if ([IO.File]::Exists($Name)) { return $Name }
        return $null
    }
    if ($Name -match '[/\\:]' -or $Name -in @('.', '..')) { return $null }
    foreach ($dir in ($env:PATH -split ';')) {
        if ($dir -notmatch '^(?:[A-Za-z]:[\\/]|\\\\[^\\]+\\[^\\]+)') { continue }
        $candidate = [IO.Path]::Combine($dir, $Name)
        if ([IO.File]::Exists($candidate)) { return $candidate }
    }
    return $null
}
