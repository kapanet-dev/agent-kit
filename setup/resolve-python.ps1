# SPDX-License-Identifier: AGPL-3.0-only
# Resolve launchers without PowerShell's current-directory or relative PATH lookup.
function Find-KitPython([string]$Name) {
    if ($Name -match '^(?:[A-Za-z]:[\\/]|\\\\[^\\]+\\[^\\]+)') {
        if ([IO.File]::Exists($Name)) { return $Name }
        return $null
    }
    if ($Name -match '[/\\:]' -or $Name -in @('.', '..')) { return $null }
    $extensions = if ($env:PATHEXT) { $env:PATHEXT -split ';' } else { @('.COM', '.EXE', '.BAT', '.CMD') }
    $extensions = @($extensions | Where-Object { $_ -match '^\.[a-zA-Z0-9]+$' })
    $names = @($Name)
    if (-not [IO.Path]::GetExtension($Name)) {
        # Prefer native executables over command shims within each PATH directory.
        $extensions = @($extensions | Where-Object { $_ -ieq '.exe' }) + @($extensions | Where-Object { $_ -ine '.exe' })
        $names = @($extensions | ForEach-Object { $Name + $_ }) + @($Name)
    }
    foreach ($dir in ($env:PATH -split ';')) {
        if ($dir -notmatch '^(?:[A-Za-z]:[\\/]|\\\\[^\\]+\\[^\\]+)') { continue }
        foreach ($filename in $names) {
            $candidate = [IO.Path]::Combine($dir, $filename)
            if ([IO.File]::Exists($candidate)) { return $candidate }
        }
    }
    return $null
}
