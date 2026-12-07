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
SPEC = importlib.util.spec_from_file_location('agent_kit_setup', ROOT / 'setup' / 'agent_tools.py')
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)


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
            with patch.object(ENGINE, 'HOME', root), patch.dict(os.environ, {
                name: str(root / name) for name in ('AGENT_KIT_HOME', 'CODEX_HOME', 'CLAUDE_CONFIG_DIR',
                                                   'COPILOT_HOME', 'PI_CODING_AGENT_DIR', 'XDG_CONFIG_HOME')
            }), patch.object(ENGINE, 'command') as run:
                for host, expected in [('claude', 'claude plugin install'), ('codex', 'codex plugin add'),
                                       ('copilot-cli', 'copilot plugin install'), ('pi', 'pi install'),
                                       ('opencode', 'Symlink:')]:
                    with self.subTest(host=host):
                        result, output, errors = self.invoke('--host', host, '--tool', 'tokeneconomizer',
                                                             '--tool', 'agents-md', '--repo', folder)
                        self.assertEqual(result, 0, errors)
                        self.assertIn(expected, output)
                        self.assertIn('AGENTS.md', output)
                run.assert_not_called()
                self.assertEqual(list(root.iterdir()), [])

    def test_invalid_host_tool_and_repo_selection(self):
        for args in [('--host', 'unknown', '--tool', 'repomix'),
                     ('--host', 'pi', '--tool', 'unknown'), ('--host', 'pi', '--tool', 'pre-commit')]:
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args)[0], 2)

    def test_existing_plugins_skip_registration(self):
        fixture = {'claude': 'tokeneconomizer@tokeneconomizer (disabled)',
                   'codex': '{"installed":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}',
                   'copilot-cli': 'tokeneconomizer@tokeneconomizer (enabled)',
                   'pi': 'git:github.com/microsoft/TokenEconomizer'}
        for host, recorded in fixture.items():
            with self.subTest(host=host), patch.object(ENGINE, 'command', return_value=recorded) as run:
                result, output, errors = self.invoke('--host', host, '--tool', 'tokeneconomizer', '--apply')
                self.assertEqual(result, 0, errors)
                self.assertIn('Keep existing', output)
                self.assertEqual(run.call_count, 1)
                self.assertIn('list', run.call_args.args[0])

    def test_codex_available_plugin_is_not_installed(self):
        responses = ['{"installed":[],"available":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}',
                     '{"marketplaces":[]}', None, None, None, '{"installed":[{"pluginId":"tokeneconomizer@tokeneconomizer"}]}']
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {'AGENT_KIT_HOME': folder}), \
                patch.object(ENGINE, 'command', side_effect=responses) as run:
            result, _, errors = self.invoke('--host', 'codex', '--tool', 'tokeneconomizer', '--apply')
            self.assertEqual(result, 0, errors)
            self.assertIn(['codex', 'plugin', 'add', ENGINE.TE_ID], [call.args[0] for call in run.call_args_list])

    def test_existing_binary_is_verified_and_not_reinstalled(self):
        with patch.object(ENGINE.shutil, 'which', return_value='fixture'), patch.object(ENGINE, 'command') as run:
            result, output, errors = self.invoke('--host', 'opencode', '--tool', 'repomix', '--apply')
            self.assertEqual(result, 0, errors)
            self.assertIn('Keep existing: repomix', output)
            run.assert_called_once_with(['repomix', '--version'])

    def test_agents_md_apply_preserves_user_edits(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / 'AGENTS.md'
            args = ('--host', 'codex', '--tool', 'agents-md', '--repo', folder, '--apply')
            result, _, errors = self.invoke(*args)
            self.assertEqual(result, 0, errors)
            self.assertEqual(dest.read_bytes(), (ROOT / 'setup' / 'AGENTS.template.md').read_bytes())
            dest.write_text('my instructions', encoding='utf-8')
            result, output, errors = self.invoke(*args)
            self.assertEqual(result, 0, errors)
            self.assertIn('Keep existing', output)
            self.assertEqual(dest.read_text(encoding='utf-8'), 'my instructions')
