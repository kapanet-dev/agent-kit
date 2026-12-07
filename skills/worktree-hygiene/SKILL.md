---
name: worktree-hygiene
description: >-
  Preserve Git work before cleanup. Use when pruning worktrees, retiring local branches, or reclaiming disk after a merge.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Worktree hygiene

1. Maintain a local registry: repo, worktree, branch and HEAD, owner/job, last activity and keep reason. Compare it with `git worktree list --porcelain`; never clean up the primary checkout, a locked/active worktree, or one used in the last few hours (default to six hours). If activity cannot be established, keep it.
2. Dry-run first. Fetch the intended remote, confirm the fetch succeeded, and prove the exact HEAD is reachable from a current remote branch or a verified remote archive ref. A squash merge does not preserve original commits. If remote reachability is uncertain, keep the worktree.
3. Before deleting a local-only branch, create a non-overwriting `refs/archive/<date>/<branch>` pointing to its exact tip using `git update-ref` with a create-only check. Verify with `git rev-parse`. To recover, create a branch from that ref. Local archive refs are not backups; publish only to an approved remote after checking contents and authorization.
4. Apply only to reviewed candidates with agents stopped. Recheck HEAD, reachability, open PRs, registry and clean status including untracked files immediately before removal. Check ignored build or user data separately. Stop on errors rather than treating missing output as clean. Use `git worktree remove` without force; handle branch deletion separately and verify the retained ref.
