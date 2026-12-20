# SPDX-License-Identifier: AGPL-3.0-only
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "ci-efficiency",
    "github-ops",
    "long-running-jobs",
    "pr-review-loop",
    "secrets-files",
    "subagent-orchestration",
    "windows-shell-pitfalls",
    "workflow-design-first",
    "worktree-hygiene",
)


class HostPlanTests(unittest.TestCase):
    def test_guided_plans(self):
        for host, folder in (("codex", ".agents"), ("claude", ".claude")):
            with self.subTest(host=host), tempfile.TemporaryDirectory() as home:
                env = dict(os.environ, HOME=home, AGENT_KIT_PYTHON=sys.executable)
                env.pop("CLAUDE_CONFIG_DIR", None)
                if os.name == "nt":
                    command = [
                        "powershell.exe",
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-Command",
                        "Set-Variable HOME $env:HOME -Force -ErrorAction Stop; "
                        f"& ./kit.ps1 -Agent {host} -Tool ccusage,repomix",
                    ]
                else:
                    command = [
                        "bash",
                        "kit.sh",
                        "--host",
                        host,
                        "--tool",
                        "ccusage",
                        "--tool",
                        "repomix",
                    ]
                result = subprocess.run(
                    command, cwd=ROOT, env=env, capture_output=True, text=True
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                lines = result.stdout.splitlines()
                gaps = any(line.strip().startswith("MISSING ") for line in lines)
                status = "incomplete" if gaps else "ready"
                self.assertIn(f"Prerequisites: {status}", lines)
                self.assertIn("[ccusage]", lines)
                self.assertIn("[repomix]", lines)
                filename = "SKILL.md" if os.name == "nt" else ""
                dest = Path(home) / folder / "skills"
                self.assertCountEqual(
                    [line for line in lines if line.startswith("copy ")],
                    [
                        f"copy {ROOT / 'skills' / skill / filename} -> {dest / skill}"
                        for skill in SKILLS
                    ],
                )
                self.assertFalse(dest.exists())
