---
name: secrets-files
description: >-
  Manage local credentials without exposing them. Use when setting up secret files, handing off to agents, injecting CI secrets, or rotating credentials.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Local secret files

1. Prefer a credential manager where available. Otherwise keep one value per file in a dedicated directory outside every checkout (for example `~/.agent-secrets/`), named `<service>-<account>-<purpose>.txt`. Restrict access to your user; verify ACLs or modes before writing values. Do not sync the directory. A README can describe the convention, never the values.
2. Only the authorized operator handles values. Give subagents redacted fixtures and explicitly deny access to the whole secret directory, credential stores and sensitive environment variables. Use real filesystem/process isolation when possible; a prompt is not an access control.
3. For a single-line token, read in-process and strip trailing CR/LF only; reject empty or remaining multiline input. Preserve other bytes and handle multiline secrets under a different contract. PowerShell pipelines can append CRLF or change encoding: use the consumer's documented file input with an already normalized file, or pass exact bytes via stdin without a text pipeline. Verify through a non-disclosing check, not by echoing the input.
4. Keep values out of arguments, shell tracing, logs, messages and diffs. Use least privilege and short expiry. On rotation, verify the replacement, revoke the old value at the provider and delete stale local copies. If exposed, revoke immediately, then audit usage and remove residual copies; deleting a file does not revoke a token.
