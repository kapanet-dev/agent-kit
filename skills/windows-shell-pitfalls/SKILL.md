---
name: windows-shell-pitfalls
description: >-
  Diagnose portable shell and filesystem failures on Windows. Use when PowerShell 5.1, CRLF, paths, Git ownership or locked renames behave differently from Unix.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Windows shell pitfalls

- Test in Windows PowerShell 5.1, not just PowerShell 7. `&&`, `||` and `??` are unavailable; check `$LASTEXITCODE` immediately after native commands (cmdlet errors use different rules). Avoid implicit encoding: `Out-File` defaults to UTF-16LE in 5.1, and text pipes can add CRLF. Use explicit encoding or byte/file I/O for byte-exact input; use LF for shell scripts.
- Pass paths as separate quoted arguments. Python interprets `\r`, `\n` and `\t` even inside byte-string literals; use `pathlib.Path`, forward slashes or escaped backslashes instead of interpolating Windows paths into source. For APIs supporting long paths, the `\\?\` prefix requires a normalized absolute native path (`\\?\UNC\` for a network share). Prefer short workspace paths and test with the actual tool.
- Investigate Git dubious-ownership errors. For a verified trusted checkout, scope an override to one invocation (`git -c "safe.directory=$repo" -C "$repo" status`); do not whitelist all repositories.
- For a locked rename, check for running agents, terminals in the directory and open handles first. Retry only known transient sharing violations with a bounded delay; stop on persistent access denial and retain the original directory. Verify the destination before cleanup.
