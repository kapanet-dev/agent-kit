---
name: workflow-design-first
description: >-
  Design stages and gates before changing a system. Use for substantial, multi-step, dependent, or cross-repository work and handoffs.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Workflow design first

1. Write a short workflow before implementation: goal, non-goals, inputs, outputs, owners, permissions and stop conditions. Note unresolved decisions separately from decisions already made.
2. For each stage list dependencies, entry evidence, deliverable, verification gate and rollback or resume point. Identify work that can run in parallel, shared resources, and branch/PR merge order. Put an integration test on the combined result, not just the separate branches.
3. Keep a living handoff guide with current stage, exact revision or artifact IDs, what ran and passed, known gaps, next action and who owns it. Update it after each gate. Archive obsolete plans as history without making them competing sources of truth.
