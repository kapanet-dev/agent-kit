---
name: long-running-jobs
description: >-
  Run and recover work that outlasts a session. Use for slow tests, batch jobs and downloads that may cross machine shutdown or maintenance windows.
---
<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# Long-running jobs

1. Record input revision, expected duration, output/log paths, timeout and stop conditions. Compare with shutdown and maintenance windows. Use an approved durable runner or schedule when the local machine cannot stay up.
2. Start the job in the background with a completion notification or monitor. Record job ID and start time; capture exit code and retained log. Do not replace a pending job with another just because the terminal disconnected. Keep one writer per output and distinguish a dead parent from surviving children.
3. Write atomic checkpoints after durable batches with job ID, input version and completed range. On restart, check liveness and lock ownership, validate checkpoint compatibility and resume idempotently. Test forced interruption. Verify final output and exit code before reporting success or starting dependent jobs.
