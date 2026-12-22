# SPDX-License-Identifier: AGPL-3.0-only
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which("bash")
NODE = shutil.which("node")


@unittest.skipUnless(BASH and NODE and os.name != "nt", "Requires Unix Bash and Node")
class BootstrapTests(unittest.TestCase):
    def run_fixture(self, major, *, fail_uv=False, replay=False):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            home = root / "home"
            home.mkdir()

            def executable(name, body):
                path = bin_dir / name
                path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
                path.chmod(0o755)

            for name in (
                "git",
                "gh",
                "rg",
                "jq",
                "curl",
                "gitleaks",
                "actionlint",
                "npm",
                "apt-get",
                "sudo",
            ):
                executable(name, 'echo unexpected-command >> "$FIXTURE_LOG"; exit 93')
            empty_prefix = root / "empty brew prefix"
            empty_prefix.mkdir()
            executable(
                "brew",
                """if [ "$#" -eq 2 ] && [ "$1" = --prefix ] && [ "$2" = node@24 ]; then
    printf '%s\n' "$BREW_PREFIX_FIXTURE"; exit 0
fi
echo unexpected-brew-command >> "$FIXTURE_LOG"; exit 93""",
            )
            if not fail_uv:
                executable("pre-commit", "exit 0")
            executable("uv", 'echo uv-called >> "$FIXTURE_LOG"; exit 9')
            executable(
                "node",
                '''exec "$FIXTURE_NODE" -e '
const process = {release: {lts: "Fixture"}, versions: {node: Number(globalThis.process.env.NODE_FIXTURE) + ".0.0"}, exit: globalThis.process.exit};
eval(globalThis.process.argv[1]);' "$2"''',
            )
            log = root / "calls"
            env = dict(
                os.environ,
                HOME=str(home),
                PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
                FIXTURE_LOG=str(log),
                BREW_PREFIX_FIXTURE=str(empty_prefix),
                FIXTURE_NODE=NODE,
                NODE_FIXTURE=str(major),
                NVM_DIR=str(root / "isolated-nvm"),
            )
            args = [BASH, "bootstrap/unix.sh"]
            folder = home / ".agent-secrets"
            template = folder / "README.md"

            def run(*options):
                return subprocess.run(
                    [*args, *options], cwd=ROOT, env=env, capture_output=True, text=True
                )

            result = run("--apply") if fail_uv else run()
            if not fail_uv:
                self.assertEqual(list(home.iterdir()), [])
            if replay:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Mode: dry-run", result.stdout)
                self.assertIn(str(folder), result.stdout)

                def apply():
                    applied = run("--apply")
                    self.assertEqual(applied.returncode, 0, applied.stderr)
                    self.assertIn("Mode: apply", applied.stdout)
                    self.assertEqual(set(home.rglob("*")), {folder, template})
                    self.assertFalse(folder.is_symlink() or template.is_symlink())
                    return template.read_bytes()

                original = apply()
                self.assertTrue(original.startswith(b"# Local secrets"))
                os.utime(template, (1000000000, 1000000000))
                stamp = template.stat().st_mtime_ns
                self.assertEqual(apply(), original)
                self.assertEqual(template.stat().st_mtime_ns, stamp)
                template.write_bytes(b"fixture marker")
                self.assertEqual(apply(), b"fixture marker")
            self.assertEqual(
                log.read_text() if log.exists() else "",
                "uv-called\n" if fail_uv else "",
            )
            self.assertEqual(template.exists(), fail_uv or replay)
            return result

    def test_lts_gate(self):
        supported = self.run_fixture(22)
        self.assertEqual(supported.returncode, 0, supported.stderr)
        self.assertIn("OK      node", supported.stdout)
        eol = self.run_fixture(20)
        self.assertNotEqual(eol.returncode, 0)
        self.assertIn("UNSUPPORTED node", eol.stdout)
        self.assertNotIn("brew  install  node", eol.stdout)
        self.assertNotIn("nvm install", eol.stdout)

    @unittest.skipIf(
        hasattr(os, "geteuid") and os.geteuid() == 0, "Apply intentionally refuses root"
    )
    def test_isolated_template_replay(self):
        self.run_fixture(24, replay=True)

    @unittest.skipIf(
        hasattr(os, "geteuid") and os.geteuid() == 0, "Apply intentionally refuses root"
    )
    def test_failed_installer_is_nonzero(self):
        result = self.run_fixture(24, fail_uv=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Step failed: run", result.stderr)


POWERSHELL = shutil.which("powershell.exe")


@unittest.skipUnless(POWERSHELL and NODE, "Requires Windows PowerShell and Node")
class WindowsBootstrapTests(unittest.TestCase):
    def test_lts_gate_and_isolated_template_replay(self):
        # Substitute only command discovery and execution; evaluate the real Node
        # predicate against fixture process metadata inside Node itself.
        wrapper = r"""
function global:Test-FixtureNode {
    & $env:REAL_NODE -e 'const process = {release:{lts:true},versions:{node:globalThis.process.env.NODE_FIXTURE},exit:globalThis.process.exit}; eval(globalThis.process.argv[1]);' $args[1]
}
function global:Get-Command {
    param($Name, $CommandType, $ErrorAction)
    $source = if ($Name -eq 'node.exe') { 'Test-FixtureNode' }
    else { 'Unexpected-Fixture-Command' }
    [pscustomobject]@{ Source = $source }
}
$ErrorActionPreference = 'Stop'
Set-Variable -Name HOME -Value $env:FIXTURE_HOME -Force
if (!$HOME -or $HOME -ne $env:FIXTURE_HOME) { throw 'Unsafe fixture home' }
& './bootstrap/windows.ps1'
if (!$?) { exit 1 }
if (Get-ChildItem -LiteralPath $HOME -Force) { throw 'Dry-run wrote files' }
if ($env:NODE_FIXTURE -ne '22.0.0') { exit 0 }
& './bootstrap/windows.ps1' -PrerequisitesOnly -Apply
$file = Join-Path $HOME '.agent-secrets\README.md'
if (!(Get-Content -LiteralPath $file -Raw).Contains('# Local secrets')) { throw 'Missing template' }
[IO.File]::SetLastWriteTimeUtc($file, [datetime]::new(2001, 1, 1, 0, 0, 0, [DateTimeKind]::Utc))
$stamp = [IO.File]::GetLastWriteTimeUtc($file)
$original = [IO.File]::ReadAllBytes($file)
function Assert-OriginalTemplate {
    if ([IO.File]::GetLastWriteTimeUtc($file) -ne $stamp) { throw 'Template rewritten' }
    if ([Convert]::ToBase64String([IO.File]::ReadAllBytes($file)) -cne [Convert]::ToBase64String($original)) {
        throw 'Template changed'
    }
}
& './bootstrap/windows.ps1' -PrerequisitesOnly
Assert-OriginalTemplate
& './bootstrap/windows.ps1' -PrerequisitesOnly -Apply
Assert-OriginalTemplate
[IO.File]::WriteAllText($file, 'fixture marker')
& './bootstrap/windows.ps1' -PrerequisitesOnly -Apply
exit 0
"""
        for version, expected in [("22.0.0", 0), ("20.0.0", 1)]:
            with self.subTest(version=version):
                with tempfile.TemporaryDirectory() as work:
                    env = dict(
                        os.environ,
                        NODE_FIXTURE=version,
                        REAL_NODE=NODE,
                        FIXTURE_HOME=work,
                    )
                    result = subprocess.run(
                        [POWERSHELL, "-NoProfile", "-Command", wrapper],
                        cwd=ROOT,
                        env=env,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(
                        result.returncode, expected, result.stdout + result.stderr
                    )
                    self.assertIn(
                        "UNSUPPORTED node.exe" if expected else "OK      node.exe",
                        result.stdout,
                    )
                    folder = Path(work) / ".agent-secrets"
                    if expected:
                        self.assertFalse(folder.exists())
                    else:
                        self.assertEqual(result.stdout.count("Mode: dry-run"), 2)
                        self.assertEqual(result.stdout.count("Mode: apply"), 3)
                        self.assertEqual(
                            set(Path(work).rglob("*")), {folder, folder / "README.md"}
                        )
                        self.assertEqual(
                            (folder / "README.md").read_bytes(), b"fixture marker"
                        )
