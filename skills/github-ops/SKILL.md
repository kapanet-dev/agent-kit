---
name: github-ops
description: >-
  Coordinate GitHub issue, Project and ruleset operations across repositories. Use when planning an epic, syncing roadmap metadata, or changing required checks.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# GitHub operations

- Define a shared taxonomy: `type:epic|task|bug`, `area:ci|docs|security`, `priority:high|normal|low`, `needs:review|decision`. Use identical milestone titles across participating repos. Put each epic in a coordination repo with a goal, dependencies and exit criteria; link real cross-repo sub-issues in the repositories that own the work. Reuse existing issues.
- In Projects v2, use workstream, status and priority fields and expose workstream/repository views. Repository-scoped fine-grained tokens may not be able to create or write a user-owned project; verify the permissions for the specific endpoint. Prefer UI setup or appropriately scoped, explicitly approved project credentials, separate from repo credentials. Do not silently escalate scopes.
- Preview the diff, match existing objects by stable IDs or unambiguous names, and send only changes. Serialize writes with at least one second between mutating calls and set a per-run write budget. Honor `Retry-After` and rate-limit reset headers; on unexpected authorization or rate-limit errors stop, reconcile partial writes, and resume idempotently after authorization or backoff.
- Before making a check required in a ruleset, prove it reports under the intended event and integration, including on irrelevant-path changes and merge-queue events if used. Keep required job/check names stable; migrate names by validating the new check before removing the old requirement.
