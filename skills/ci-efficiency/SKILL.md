---
name: ci-efficiency
description: >-
  Reduce CI time while preserving merge protections. Use when adding path gates, matrix jobs, caching or ruleset checks.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Efficient CI

- Cancel superseded runs in a concurrency group scoped to the workflow and PR/ref. Exclude irreversible jobs and avoid cancelling deploys or merge-queue checks that must finish. Batch related local fixes before pushing.
- If a check is required, leave its workflow triggered. Determine changed paths inside the workflow and skip only expensive steps or optional jobs. Treat ambiguous diffs, unknown file types and build/CI configuration changes conservatively. Keep a stable result job that reports even on skips and fails when required work failed or never ran. Test both selective and full paths.
- Shard the slow suites by measured runtime across required OSes. Cache dependency downloads by OS, toolchain and lockfile; do not cache secrets or treat cache hits as test results. Reassess sharding and cache use against run times rather than adding jobs blindly.
