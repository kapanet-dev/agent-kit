---
name: subagent-orchestration
description: >-
  Delegate implementation and independent review without colliding. Use when coordinating multiple coding or research agents, including handoffs after auth failures.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Subagent orchestration

1. Write a brief with objective, base SHA, expected output, evidence to collect, commands allowed, no-touch paths, and stop conditions. Assign narrowly scoped worktrees. Explicitly say which shared `.git` metadata mutations are permitted (such as creating an assigned branch or committing) and forbid unrelated refs, config and remotes. Never let one agent's tools run inside another's worktree; use a dedicated integration worktree.
2. Separate implementer and reviewer, preferably by model. Start a fresh reviewer on the contract, frozen SHA and clean evidence inputs before it reads the author's answers or prior findings. Ask for reproducible observations and file/line evidence. Then compare results and adjudicate against the contract and primary sources.
3. Verify the branch, diff, changed-file allowlist and reported checks yourself. Test combined work before landing it. Require a fresh review for material changes. Keep credentials with the authorized operator and outside child processes.
4. On authentication failure, stop writes and record task ID, last confirmed output, SHA and failed boundary. Have the operator restore authorization through the normal flow, then check what succeeded and resume from the verified checkpoint. Never bypass the boundary or assume a failed request had no effect.
