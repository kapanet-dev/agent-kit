# SPDX-License-Identifier: AGPL-3.0-only
from contextlib import redirect_stdout, redirect_stderr
import importlib.util
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "agent_kit_setup", ROOT / "setup" / "agent_tools.py"
)
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)


def make_search_dirs(folder):
    root = Path(folder).resolve()
    cwd, trusted = root / "cwd", root / "trusted"
    cwd.mkdir()
    trusted.mkdir()
    (cwd / "relative").mkdir()
    return cwd, trusted


class SetupTests(unittest.TestCase):
    def invoke(self, *args):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                code = ENGINE.main(args)
            except SystemExit as error:
                code = error.code
        return code, stdout.getvalue(), stderr.getvalue()

    def test_dry_run_host_tool_matrix_no_writes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with (
                patch.object(ENGINE, "HOME", root),
                patch.dict(
                    os.environ,
                    {
                        name: str(root / name)
                        for name in (
                            "AGENT_KIT_HOME",
                            "CODEX_HOME",
                            "CLAUDE_CONFIG_DIR",
                        )
                    },
                ),
                patch.object(
                    ENGINE, "resolve_executable", side_effect=lambda name: name + ".exe"
                ),
                patch.object(ENGINE, "command") as run,
            ):
                for host, expected in [
                    ("claude", "claude plugin install"),
                    ("codex", "codex plugin add"),
                ]:
                    with self.subTest(host=host):
                        result, output, errors = self.invoke(
                            "--host",
                            host,
                            "--tool",
                            "tokeneconomizer",
                            "--tool",
                            "agents-md",
                            "--repo",
                            folder,
                        )
                        self.assertEqual(result, 0, errors)
                        self.assertIn(expected, output)
                        self.assertIn("AGENTS.md", output)
                run.assert_not_called()
                self.assertEqual(list(root.iterdir()), [])

    def test_invalid_host_tool_and_repo_selection(self):
        for args in [
            ("--host", "unknown", "--tool", "repomix"),
            ("--host", "claude", "--tool", "unknown"),
            ("--host", "claude", "--tool", "pre-commit"),
        ]:
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args)[0], 2)

    def test_existing_plugins_skip_registration(self):
        fixture = {
            "claude": "tokeneconomizer@tokeneconomizer (disabled)",
            "codex": '{"installed":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}',
        }
        for host, recorded in fixture.items():
            with (
                self.subTest(host=host),
                patch.object(ENGINE, "command", return_value=recorded) as run,
            ):
                result, output, errors = self.invoke(
                    "--host", host, "--tool", "tokeneconomizer", "--apply"
                )
                self.assertEqual(result, 0, errors)
                self.assertIn("Keep existing", output)
                self.assertEqual(run.call_count, 1)
                self.assertIn("list", run.call_args.args[0])

    def test_codex_available_plugin_is_not_installed(self):
        responses = [
            '{"installed":[],"available":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}',
            '{"marketplaces":[]}',
            None,
            None,
            None,
            '{"installed":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}',
        ]
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.dict(os.environ, {"AGENT_KIT_HOME": folder}),
            patch.object(ENGINE, "resolve_executable", return_value="codex.exe"),
            patch.object(ENGINE, "command", side_effect=responses) as run,
        ):
            result, _, errors = self.invoke(
                "--host", "codex", "--tool", "tokeneconomizer", "--apply"
            )
            self.assertEqual(result, 0, errors)
            self.assertIn(
                ["codex", "plugin", "add", ENGINE.TE_ID],
                [call.args[0] for call in run.call_args_list],
            )

    def test_existing_binary_is_verified_and_not_reinstalled(self):
        with (
            patch.object(ENGINE, "resolve_executable", return_value="fixture"),
            patch.object(ENGINE, "command") as run,
        ):
            result, output, errors = self.invoke(
                "--host", "codex", "--tool", "repomix", "--apply"
            )
            self.assertEqual(result, 0, errors)
            self.assertIn("Keep existing: repomix", output)
            run.assert_called_once_with(["repomix", "--version"])

    def test_agents_md_apply_preserves_user_edits(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "AGENTS.md"
            args = (
                "--host",
                "codex",
                "--tool",
                "agents-md",
                "--repo",
                folder,
                "--apply",
            )
            result, _, errors = self.invoke(*args)
            self.assertEqual(result, 0, errors)
            self.assertEqual(
                dest.read_bytes(), (ROOT / "setup" / "AGENTS.template.md").read_bytes()
            )
            dest.write_text("my instructions", encoding="utf-8")
            result, output, errors = self.invoke(*args)
            self.assertEqual(result, 0, errors)
            self.assertIn("Keep existing", output)
            self.assertEqual(dest.read_text(encoding="utf-8"), "my instructions")

    def test_windows_batch_shim_stops_before_clone_with_spaced_path(self):
        with tempfile.TemporaryDirectory(prefix="kit home ") as folder:
            home = Path(folder)
            clone = home / ".agent-kit" / "TokenEconomizer"
            launcher = str(home / "npm tools" / "codex.cmd")
            with (
                patch.object(ENGINE, "WINDOWS", True),
                patch.object(ENGINE, "HOME", home),
                patch.dict(os.environ, {"AGENT_KIT_HOME": str(clone.parent)}),
                patch.object(ENGINE, "resolve_executable", return_value=launcher),
                patch.object(ENGINE, "command", return_value='{"installed":[]}') as run,
            ):
                args = ("--host", "codex", "--tool", "tokeneconomizer")
                result, output, errors = self.invoke(*args)
                self.assertEqual(result, 0, errors)
                line = next(
                    line.strip()
                    for line in output.splitlines()
                    if " plugin marketplace add " in line
                )
                left, right = line.split(" plugin marketplace add ", 1)
                self.assertTrue(left.startswith("& '") and left.endswith("'"))
                self.assertTrue(right.startswith("'") and right.endswith("'"))
                self.assertEqual(Path(left[3:-1]).resolve(), Path(launcher).resolve())
                self.assertEqual(Path(right[1:-1]).resolve(), clone.resolve())
                self.assertIn("rerun the original apply command", output)
                run.assert_not_called()
                result, _, errors = self.invoke(*args, "--apply")
                self.assertEqual(result, 1)
                self.assertIn("requires a native executable", errors)
                run.assert_called_once_with(
                    ["codex", "plugin", "list", "--json"], cwd=home, capture=True
                )
                self.assertFalse(clone.parent.exists())
                run.return_value = (
                    '{"installed":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}'
                )
                result, output, errors = self.invoke(*args, "--apply")
                self.assertEqual(result, 0, errors)
                self.assertIn("Keep existing", output)

    def test_windows_native_host_takes_precedence(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("codex.exe", "codex.cmd"):
                (root / name).write_text("fixture", encoding="utf-8")
                (root / name).chmod(0o755)
            with (
                patch.object(ENGINE, "WINDOWS", True),
                patch.dict(os.environ, {"PATH": folder, "PATHEXT": ".cmd;.exe"}),
            ):
                self.assertEqual(
                    ENGINE.resolve_executable("codex"), str(root / "codex.exe")
                )

    def test_executable_search_ignores_cwd_and_relative_path(self):
        with tempfile.TemporaryDirectory() as folder:
            cwd, trusted = make_search_dirs(folder)
            suffix = ".cmd" if ENGINE.WINDOWS else ""
            for path in (
                cwd / ("git" + suffix),
                cwd / "git.exe",
                cwd / "relative" / ("git" + suffix),
                trusted / ("git" + suffix),
            ):
                path.write_text("fixture", encoding="utf-8")
                path.chmod(0o755)
            old = os.getcwd()
            try:
                os.chdir(cwd)
                with patch.dict(
                    os.environ,
                    {
                        "PATH": os.pathsep.join(("", ".", "relative", str(trusted))),
                        "PATHEXT": ".cmd;.exe",
                    },
                ):
                    self.assertEqual(
                        ENGINE.resolve_executable("git"),
                        str(trusted / ("git" + suffix)),
                    )
                    with patch.object(ENGINE.subprocess, "run") as run:
                        ENGINE.command(["git", "--version"])
                        self.assertEqual(
                            run.call_args.args[0][0], str(trusted / ("git" + suffix))
                        )
                with patch.dict(
                    os.environ, {"PATH": os.pathsep.join(("", ".", "relative"))}
                ):
                    self.assertIsNone(ENGINE.resolve_executable("git"))
            finally:
                os.chdir(old)

    def test_pre_commit_ignores_default_pre_push_and_preserves_custom_hook(self):
        import subprocess

        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve()
            subprocess.run(["git", "init", "-q", folder], check=True)
            config = repo / ".pre-commit-config.yaml"
            config.write_text(
                "default_install_hook_types: [pre-push]\nrepos: []\n", encoding="utf-8"
            )
            hooks = repo / ".git" / "hooks"
            hooks.mkdir(exist_ok=True)
            custom = hooks / "pre-push"
            custom.write_bytes(b"#!/bin/sh\necho custom\n")
            real = ENGINE.command
            calls = []

            def fixture(args, **kwargs):
                if args[0] != "pre-commit":
                    return real(args, **kwargs)
                calls.append(args)
                if args[1] == "install":
                    name = args[3] if args[2:] else "pre-push"
                    (hooks / name).write_bytes(b"File generated by pre-commit\n")

            which = ENGINE.shutil.which
            with (
                patch.object(
                    ENGINE,
                    "resolve_executable",
                    side_effect=lambda n: "fixture" if n == "pre-commit" else which(n),
                ),
                patch.object(ENGINE, "command", side_effect=fixture),
            ):
                result, output, errors = self.invoke(
                    "--host",
                    "claude",
                    "--tool",
                    "pre-commit",
                    "--repo",
                    folder,
                    "--apply",
                )
            self.assertEqual(result, 0, errors)
            self.assertIn("hooks", output)
            self.assertEqual(
                calls[-1], ["pre-commit", "install", "--hook-type", "pre-commit"]
            )
            self.assertEqual(custom.read_bytes(), b"#!/bin/sh\necho custom\n")
            self.assertEqual(
                (hooks / "pre-commit").read_bytes(), b"File generated by pre-commit\n"
            )

    def test_bash_invalid_python_override_never_enters_bootstrap(self):
        import shutil
        import subprocess

        bash = shutil.which("bash")
        if not bash:
            self.skipTest("Requires Bash")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copyfile(ROOT / "kit.sh", root / "kit.sh")
            (root / "bootstrap").mkdir()
            (root / "setup").mkdir()
            shutil.copyfile(
                ROOT / "setup" / "resolve-python.sh",
                root / "setup" / "resolve-python.sh",
            )
            (root / "bootstrap" / "unix.sh").write_text(
                "echo entered > bootstrap-entered\n", encoding="utf-8"
            )
            env = dict(os.environ, AGENT_KIT_PYTHON="./missing-python")
            result = subprocess.run(
                [bash, "./kit.sh", "--host", "codex", "--tool", "repomix", "--apply"],
                cwd=root,
                env=env,
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Python 3.10+", result.stderr)
            self.assertNotIn(b"1) Prerequisites", result.stdout)
            self.assertFalse((root / "bootstrap-entered").exists())

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_powershell_python_override_search(self):
        import subprocess

        with tempfile.TemporaryDirectory() as folder:
            cwd, trusted = make_search_dirs(folder)
            for path in (
                cwd / "python.exe",
                cwd / "relative" / "py.exe",
                trusted / "python.exe",
                trusted / "python.cmd",
                trusted / "py.exe",
                trusted / "other.cmd",
            ):
                path.write_text("fixture", encoding="utf-8")
            helper = ROOT / "setup" / "resolve-python.ps1"
            script = ". $env:FIXTURE_HELPER; $result = Find-KitPython $env:AGENT_KIT_PYTHON; if ($result) { $result }"

            def lookup(name, path):
                env = dict(
                    os.environ,
                    FIXTURE_HELPER=str(helper),
                    AGENT_KIT_PYTHON=name,
                    PATH=path,
                    PATHEXT=".CMD;.EXE;.BAT",
                )
                result = subprocess.run(
                    [
                        os.path.join(
                            os.environ["SystemRoot"],
                            "System32",
                            "WindowsPowerShell",
                            "v1.0",
                            "powershell.exe",
                        ),
                        "-NoProfile",
                        "-Command",
                        script,
                    ],
                    cwd=cwd,
                    env=env,
                    text=True,
                    capture_output=True,
                    check=True,
                )
                return result.stdout.strip()

            path = ";".join(("", ".", "relative", str(trusted)))
            for name in ("python", "py"):
                with self.subTest(name=name):
                    self.assertEqual(
                        lookup(name, path).lower(),
                        str(trusted / (name + ".exe")).lower(),
                    )
            self.assertEqual(
                lookup("other", path).lower(), str(trusted / "other.cmd").lower()
            )
            self.assertEqual(
                lookup("python.exe", path).lower(), str(trusted / "python.exe").lower()
            )
            self.assertEqual(
                lookup(str(trusted / "python.cmd"), ""), str(trusted / "python.cmd")
            )
            for name in ("python", "py", r".\python.exe", "C:python.exe"):
                self.assertEqual(lookup(name, ";.;relative"), "")

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_guided_preview_restores_environment_on_success_and_failure(self):
        import shutil
        import subprocess

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copyfile(ROOT / "kit.ps1", root / "kit.ps1")
            for name in ("bootstrap", "setup", "install"):
                (root / name).mkdir()
            shutil.copyfile(
                ROOT / "setup" / "resolve-python.ps1",
                root / "setup" / "resolve-python.ps1",
            )
            (root / "bootstrap" / "windows.ps1").write_text(
                """
param([switch]$PrerequisitesOnly, [switch]$Apply, [switch]$Claude)
$env:Path += ';fixture-path'
$env:UV_NO_MODIFY_PATH = '1'
$env:NPM_CONFIG_AUDIT = 'false'
$env:NPM_CONFIG_FUND = 'false'
$env:NPM_CONFIG_UPDATE_NOTIFIER = 'false'
""",
                encoding="utf-8",
            )
            (root / "setup" / "agent-tools.ps1").write_text(
                """
param($Agent, $Tool, $Repo, [switch]$Apply)
if ($env:FAIL_PREVIEW) { exit 31 }; exit 0
""",
                encoding="utf-8",
            )
            (root / "install" / "link-skills.ps1").write_text(
                "param($Agent, [switch]$Apply)\n", encoding="utf-8"
            )
            wrapper = """
$env:NPM_CONFIG_AUDIT = 'original'
Remove-Item Env:UV_NO_MODIFY_PATH -ErrorAction SilentlyContinue
$vars = @('Path','UV_NO_MODIFY_PATH','NPM_CONFIG_AUDIT','NPM_CONFIG_FUND','NPM_CONFIG_UPDATE_NOTIFIER')
$before = @{}
foreach ($n in $vars) { $before[$n] = [Environment]::GetEnvironmentVariable($n, 'Process') }
& './kit.ps1' -Agent claude -Tool repomix
$result = $LASTEXITCODE
foreach ($n in $vars) {
    if ($before[$n] -cne [Environment]::GetEnvironmentVariable($n, 'Process')) { throw "Leaked $n" }
}
if ($env:FAIL_PREVIEW -and $result -ne 31) { throw 'Expected failed preview' }
'Environment restored'
"""
            for fail in ("", "1"):
                with self.subTest(fail=fail):
                    env = dict(
                        os.environ,
                        FAIL_PREVIEW=fail,
                        AGENT_KIT_PYTHON=__import__("sys").executable,
                    )
                    result = subprocess.run(
                        ["powershell.exe", "-NoProfile", "-Command", wrapper],
                        cwd=root,
                        env=env,
                        capture_output=True,
                    )
                    self.assertEqual(
                        result.returncode, 0, result.stdout + result.stderr
                    )
                    self.assertIn(b"Environment restored", result.stdout)

    def test_unix_npm_packages_install_and_verify_in_user_prefix(self):
        for tool, name, package in [
            ("repomix", "repomix", "repomix"),
            ("open-code-review", "ocr", "@alibaba-group/open-code-review"),
        ]:
            with self.subTest(tool=tool), tempfile.TemporaryDirectory() as folder:
                home = Path(folder)
                expected_bin = str(home / ".local" / "bin")
                calls = []

                def run(args, **kwargs):
                    self.assertEqual(
                        os.environ["PATH"].split(os.pathsep)[0], expected_bin
                    )
                    calls.append(args)
                    return "git version 2.49" if args[0] == "git" else "fake cache"

                with (
                    patch.object(ENGINE, "WINDOWS", False),
                    patch.object(ENGINE, "HOME", home),
                    patch.dict(os.environ),
                    patch.object(ENGINE, "resolve_executable", return_value=None),
                    patch.object(ENGINE, "command", side_effect=run),
                ):
                    code, _, errors = self.invoke(
                        "--host", "codex", "--tool", tool, "--apply"
                    )
                    self.assertEqual(code, 0, errors)
                self.assertIn(
                    ["npm", "install", "-g", "--prefix", str(home / ".local"), package],
                    calls,
                )
                self.assertEqual(calls[-1], [name, "--version"])

    @unittest.skipUnless(os.name == "nt", "Requires Windows PowerShell")
    def test_guided_preview_falls_back_to_py_launcher(self):
        import shutil
        import subprocess

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copyfile(ROOT / "kit.ps1", root / "kit.ps1")
            for directory, file, params in [
                (
                    "bootstrap",
                    "windows.ps1",
                    "[switch]$PrerequisitesOnly,[switch]$Apply,[switch]$Claude",
                ),
                ("setup", "agent-tools.ps1", "$Agent,$Tool,$Repo,[switch]$Apply"),
                ("install", "link-skills.ps1", "$Agent,[switch]$Apply"),
            ]:
                (root / directory).mkdir()
                (root / directory / file).write_text(
                    f"param({params})\n", encoding="utf-8"
                )
            (root / "setup" / "resolve-python.ps1").write_text(
                "function Find-KitPython([string]$Name) { return $Name }\n",
                encoding="utf-8",
            )
            wrapper = """
Remove-Item Env:AGENT_KIT_PYTHON -ErrorAction SilentlyContinue
function python.exe { $global:LASTEXITCODE = 1; 'old-python' }
function py.exe { $global:LASTEXITCODE = 0; 'new-python' }
function Get-Command { param($Name,$CommandType,$ErrorAction); return $true }
& './kit.ps1' -Agent claude -Tool repomix
exit $LASTEXITCODE
"""
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", wrapper],
                cwd=root,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(b"old-python", result.stdout)
            self.assertIn(b"new-python", result.stdout)
            self.assertIn(b"3) Skills", result.stdout)

    @unittest.skipIf(os.name == "nt", "Requires Unix executable fixtures")
    def test_guided_apply_reuses_bootstrap_node_without_loading_nvm(self):
        import shutil
        import subprocess
        import sys

        bash = shutil.which("bash")
        if not bash:
            self.skipTest("Requires Bash")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copyfile(ROOT / "kit.sh", root / "kit.sh")
            for name in ("bootstrap", "setup", "install", "selected-node", "nvm"):
                (root / name).mkdir()
            for name in ("node", "npm"):
                path = root / "selected-node" / name
                path.write_text(
                    '#!/bin/sh\nexit "${FIXTURE_NODE_EXIT:-0}"\n', encoding="utf-8"
                )
                path.chmod(0o755)
            shutil.copyfile(
                ROOT / "setup" / "resolve-python.sh",
                root / "setup" / "resolve-python.sh",
            )
            files = {
                "bootstrap/unix.sh": 'printf "%s\\n" "$PWD/selected-node" >&3',
                "setup/agent-tools.sh": 'test "$(command -v node)" = "$PWD/selected-node/node" && touch entered-setup',
                "install/link-skills.sh": "exit 0",
                "nvm/nvm.sh": "touch entered-nvm",
            }
            for name, body in files.items():
                (root / name).write_text(body + "\n", encoding="utf-8")
            for status in ("1", "0"):
                with self.subTest(status=status):
                    env = dict(
                        os.environ,
                        AGENT_KIT_PYTHON=sys.executable,
                        HOME=folder,
                        NVM_DIR=str(root / "nvm"),
                        FIXTURE_NODE_EXIT=status,
                    )
                    result = subprocess.run(
                        [
                            bash,
                            "kit.sh",
                            "--host",
                            "codex",
                            "--tool",
                            "repomix",
                            "--apply",
                        ],
                        cwd=root,
                        env=env,
                        capture_output=True,
                    )
                    self.assertEqual(
                        result.returncode, int(status), result.stdout + result.stderr
                    )
                    self.assertFalse((root / "entered-nvm").exists())
                    self.assertEqual((root / "entered-setup").exists(), status == "0")

    def test_claude_resumes_existing_marketplace_without_registering_again(self):
        with tempfile.TemporaryDirectory(prefix="kit home ") as folder:
            root = Path(folder).resolve()
            clone = root / "TokenEconomizer"
            (clone / ".git").mkdir(parents=True)
            add_plugin = ["claude", "plugin", "install", ENGINE.TE_ID]
            list_plugins = ["claude", "plugin", "list"]
            list_markets = ["claude", "plugin", "marketplace", "list"]
            verify_origin = ["git", "remote", "get-url", "origin"]
            for source, expected in [
                (f"Folder ({clone})", 0),
                (f"Folder ({clone} other)", 1),
                (f"Git ({clone})", 1),
                (None, 1),
            ]:
                with self.subTest(source=source):
                    source_line = f"    Source: {source}\n" if source else ""
                    output = (
                        "Configured marketplaces:\n\n"
                        "  ❯ tokeneconomizer\n" + source_line + "\n"
                        "  ❯ another-market\n"
                        f"    Source: Folder ({clone})\n"
                    )
                    responses = ["", output]
                    if not expected:
                        responses += [ENGINE.TE_SOURCE, None, ENGINE.TE_ID]
                    with (
                        patch.dict(os.environ, {"AGENT_KIT_HOME": str(root)}),
                        patch.object(
                            ENGINE, "resolve_executable", return_value="claude.exe"
                        ),
                        patch.object(ENGINE, "command", side_effect=responses) as run,
                    ):
                        result, _, errors = self.invoke(
                            "--host", "claude", "--tool", "tokeneconomizer", "--apply"
                        )
                    self.assertEqual(result, expected, errors)
                    calls = [call.args[0] for call in run.call_args_list]
                    if expected:
                        self.assertEqual(calls, [list_plugins, list_markets])
                        self.assertIn("no replacement made", errors)
                    else:
                        self.assertEqual(
                            calls,
                            [
                                list_plugins,
                                list_markets,
                                verify_origin,
                                add_plugin,
                                list_plugins,
                            ],
                        )
