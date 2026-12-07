# SPDX-License-Identifier: AGPL-3.0-only
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted((ROOT / 'skills').glob('*/SKILL.md'))
BASH = shutil.which('bash')
POWERSHELL = shutil.which('powershell.exe')


class InstallTests(unittest.TestCase):
    def exercise_copy(self, command, destination_option, apply_option):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / 'skills with spaces'
            base = [*command, destination_option, str(dest)]
            result = subprocess.run(base, cwd=ROOT, capture_output=True, text=True, check=True)
            self.assertIn('dry-run', result.stdout)
            self.assertFalse(dest.exists())
            subprocess.run([*base, apply_option], cwd=ROOT, capture_output=True, check=True)
            for expected in SKILLS:
                self.assertEqual((dest / expected.parent.name / expected.name).read_bytes(), expected.read_bytes())
            keep = dest / SKILLS[0].parent.name / 'SKILL.md'
            keep.write_bytes(b'existing skill\n')
            subprocess.run([*base, apply_option], cwd=ROOT, capture_output=True, check=True)
            self.assertEqual(keep.read_bytes(), b'existing skill\n')

    @unittest.skipUnless(BASH, 'Bash is not available')
    def test_bash_copy(self):
        # Git Bash does not translate paths passed from a native Python process.
        if os.name == 'nt':
            self.skipTest('Run Bash filesystem smoke tests on Ubuntu')
        self.exercise_copy([BASH, 'install/link-skills.sh', 'codex'], '--dest', '--apply')

    @unittest.skipUnless(BASH and os.name != 'nt', 'Requires Unix Bash symlinks')
    def test_bash_symlink(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / 'skills'
            subprocess.run([BASH, 'install/link-skills.sh', 'opencode', '--dest', str(dest), '--symlink', '--apply'],
                           cwd=ROOT, capture_output=True, check=True)
            for expected in SKILLS:
                path = dest / expected.parent.name / expected.name
                self.assertTrue(path.is_symlink())
                self.assertEqual(path.resolve(), expected.resolve())

    @unittest.skipUnless(POWERSHELL, 'Windows PowerShell is not available')
    def test_powershell_copy(self):
        self.exercise_copy([POWERSHELL, '-NoProfile', '-NonInteractive', '-File',
                            'install/link-skills.ps1', '-Agent', 'claude'], '-Destination', '-Apply')
