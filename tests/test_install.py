# SPDX-License-Identifier: AGPL-3.0-only
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
BASH = shutil.which("bash")
POWERSHELL = shutil.which("powershell.exe")


class InstallTests(unittest.TestCase):
    def exercise_copy(self, command, destination_option, apply_option):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "skills with spaces"
            base = [*command, destination_option, str(dest)]
            result = subprocess.run(
                base, cwd=ROOT, capture_output=True, text=True, check=True
            )
            self.assertIn("dry-run", result.stdout)
            self.assertFalse(dest.exists())
            subprocess.run(
                [*base, apply_option], cwd=ROOT, capture_output=True, check=True
            )
            for expected in SKILLS:
                self.assertEqual(
                    (dest / expected.parent.name / expected.name).read_bytes(),
                    expected.read_bytes(),
                )
            keep = dest / SKILLS[0].parent.name / "SKILL.md"
            keep.write_bytes(b"existing skill\n")
            subprocess.run(
                [*base, apply_option], cwd=ROOT, capture_output=True, check=True
            )
            self.assertEqual(keep.read_bytes(), b"existing skill\n")

    @unittest.skipUnless(BASH, "Bash is not available")
    def test_bash_copy(self):
        # Git Bash does not translate paths passed from a native Python process.
        if os.name == "nt":
            self.skipTest("Run Bash filesystem smoke tests on Ubuntu")
        self.exercise_copy(
            [BASH, "install/link-skills.sh", "codex"], "--dest", "--apply"
        )

    @unittest.skipUnless(BASH and os.name != "nt", "Requires Unix Bash symlinks")
    def test_bash_symlink(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "skills"
            subprocess.run(
                [
                    BASH,
                    "install/link-skills.sh",
                    "codex",
                    "--dest",
                    str(dest),
                    "--symlink",
                    "--apply",
                ],
                cwd=ROOT,
                capture_output=True,
                check=True,
            )
            for expected in SKILLS:
                path = dest / expected.parent.name / expected.name
                self.assertTrue(path.is_symlink())
                self.assertEqual(path.resolve(), expected.resolve())

    @unittest.skipUnless(POWERSHELL, "Windows PowerShell is not available")
    def test_powershell_copy(self):
        self.exercise_copy(
            [
                POWERSHELL,
                "-NoProfile",
                "-NonInteractive",
                "-File",
                "install/link-skills.ps1",
                "-Agent",
                "claude",
            ],
            "-Destination",
            "-Apply",
        )

    @unittest.skipUnless(BASH and os.name != "nt", "Requires Unix Bash")
    def test_bash_failed_link_then_copy_retry(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            ln = folder / "ln"
            ln.write_text("#!/bin/sh\nexit 9\n", encoding="utf-8")
            ln.chmod(0o755)
            env = dict(os.environ, PATH=f"{folder}{os.pathsep}{os.environ['PATH']}")
            dest = folder / "skills"
            base = [
                BASH,
                "install/link-skills.sh",
                "codex",
                "--dest",
                str(dest),
                "--apply",
            ]
            failed = subprocess.run(
                [*base, "--symlink"], cwd=ROOT, env=env, capture_output=True
            )
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(b"Install failed", failed.stderr)
            self.assertEqual(list(dest.iterdir()), [])
            subprocess.run(base, cwd=ROOT, capture_output=True, check=True)
            self.assertEqual(len(list(dest.glob("*/SKILL.md"))), len(SKILLS))

    @unittest.skipUnless(POWERSHELL, "Windows PowerShell is not available")
    def test_powershell_failed_link_then_copy_retry(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "skills"
            env = dict(os.environ, SKILLS_DEST=str(dest))
            wrapper = """
function New-Item {
    param($Path, $Name, $ItemType, $Value)
    if ($ItemType -eq 'SymbolicLink') { throw 'Fixture: symbolic link privilege unavailable' }
    Microsoft.PowerShell.Management\\New-Item -Path $Path -Name $Name -ItemType $ItemType
}
& './install/link-skills.ps1' -Destination $env:SKILLS_DEST -Symlink -Apply
"""
            failed = subprocess.run(
                [POWERSHELL, "-NoProfile", "-Command", wrapper],
                cwd=ROOT,
                env=env,
                capture_output=True,
            )
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(b"Install failed", failed.stdout)
            self.assertEqual(list(dest.iterdir()), [])
            subprocess.run(
                [
                    POWERSHELL,
                    "-NoProfile",
                    "-File",
                    "install/link-skills.ps1",
                    "-Destination",
                    str(dest),
                    "-Apply",
                ],
                cwd=ROOT,
                capture_output=True,
                check=True,
            )
            self.assertEqual(len(list(dest.glob("*/SKILL.md"))), len(SKILLS))

    def test_incomplete_destination_is_a_conflict(self):
        if POWERSHELL:
            command = [
                POWERSHELL,
                "-NoProfile",
                "-File",
                "install/link-skills.ps1",
                "-Destination",
            ]
        elif BASH:
            command = [BASH, "install/link-skills.sh", "--dest"]
        else:
            self.skipTest("Requires Bash or Windows PowerShell")
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "skills"
            item = dest / SKILLS[0].parent.name
            item.mkdir(parents=True)
            result = subprocess.run(
                [*command, str(dest)], cwd=ROOT, capture_output=True
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Conflict:", result.stdout + result.stderr)
            self.assertEqual(list(item.iterdir()), [])

    def assert_full_copy_after_failure(self, command, env, dest, retry):
        failed = subprocess.run(command, cwd=ROOT, env=env, capture_output=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn(b"Install failed", failed.stdout + failed.stderr)
        self.assertFalse(any(dest.glob("*/SKILL.md")), "Partial file was published")
        subprocess.run(retry, cwd=ROOT, capture_output=True, check=True)
        for expected in SKILLS:
            self.assertEqual(
                (dest / expected.parent.name / expected.name).read_bytes(),
                expected.read_bytes(),
            )

    @unittest.skipUnless(BASH and os.name != "nt", "Requires Unix Bash")
    def test_bash_partial_copy_then_retry(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            cp = folder / "cp"
            cp.write_text('#!/bin/sh\nprintf prefix > "$3"\nexit 9\n', encoding="utf-8")
            cp.chmod(0o755)
            dest = folder / "skills"
            command = [BASH, "install/link-skills.sh", "--dest", str(dest), "--apply"]
            env = dict(os.environ, PATH=f"{folder}{os.pathsep}{os.environ['PATH']}")
            self.assert_full_copy_after_failure(command, env, dest, command)

    @unittest.skipUnless(POWERSHELL, "Windows PowerShell is not available")
    def test_powershell_partial_copy_then_retry(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "skills"
            env = dict(os.environ, SKILLS_DEST=str(dest))
            wrapper = """
function Copy-Item {
    param($LiteralPath, $Destination)
    [IO.File]::WriteAllText($Destination, 'prefix')
    throw 'Fixture: copy interrupted after writing a prefix'
}
& './install/link-skills.ps1' -Destination $env:SKILLS_DEST -Apply
"""
            command = [POWERSHELL, "-NoProfile", "-Command", wrapper]
            retry = [
                POWERSHELL,
                "-NoProfile",
                "-File",
                "install/link-skills.ps1",
                "-Destination",
                str(dest),
                "-Apply",
            ]
            self.assert_full_copy_after_failure(command, env, dest, retry)
