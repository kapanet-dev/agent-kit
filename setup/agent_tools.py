# SPDX-License-Identifier: AGPL-3.0-only
"""Shared, standard-library-only Step 0 planner for both shell front ends."""

import argparse
import filecmp
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

WINDOWS = os.name == "nt"
HOSTS = ("claude", "codex")
TOOLS = (
    "tokeneconomizer",
    "ccusage",
    "open-code-review",
    "repomix",
    "gitleaks",
    "pre-commit",
    "actionlint",
    "agents-md",
)
HOME = Path.home()
TE_SOURCE = "https://github.com/microsoft/TokenEconomizer.git"
TE_ID = "tokeneconomizer@tokeneconomizer"
REPO_ROOT = Path(__file__).resolve().parents[1]


def resolve_executable(name):
    """Search only absolute PATH directories, without implicit CWD lookup."""
    if not name or os.path.basename(name) != name or name in (".", ".."):
        return None
    directories = [
        entry
        for entry in os.environ.get("PATH", "").split(os.pathsep)
        if os.path.isabs(entry) and (os.name != "nt" or os.path.splitdrive(entry)[0])
    ]
    extensions = [""]
    if WINDOWS:
        extensions = [
            ext
            for ext in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";")
            if ext.startswith(".") and not any(c in ext for c in "/\\:")
        ]
        if any(name.lower().endswith(ext.lower()) for ext in extensions):
            extensions = [""]
    names = [name + ext for ext in extensions]
    if WINDOWS and name in HOSTS:
        names.sort(key=lambda candidate: not candidate.lower().endswith(".exe"))
    for candidate in names if WINDOWS and name in HOSTS else [None]:
        for directory in directories:
            for filename in [candidate] if candidate else names:
                path = os.path.join(directory, filename)
                if os.path.isfile(path) and os.access(path, os.X_OK):
                    return path
    return None


def command(args, *, cwd=None, capture=False):
    exe = resolve_executable(args[0])
    if not exe:
        raise ValueError(f"Missing prerequisite: {args[0]}")
    # Windows npm shims are batch files. Keep their arguments static and never
    # pass user-controlled paths to them. Native Git/host commands take argv.
    if WINDOWS and is_batch_shim(exe):
        if any(not re.fullmatch(r"[a-zA-Z0-9_@./:=+\-]+", a) for a in args[1:]):
            raise ValueError(
                f"Unsafe arguments for Windows command shim: {args[0]}; use a native binary"
            )
    return subprocess.run(
        [exe, *args[1:]],
        cwd=cwd,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        encoding="utf-8",
        errors="replace",
    ).stdout


def is_batch_shim(path):
    return bool(path and path.lower().endswith((".cmd", ".bat")))


def powershell_literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def configured(env, default):
    return Path(os.environ.get(env) or default).expanduser().resolve()


def claude_marketplace_sources(output, name):
    """Read the Source field of each matching configured marketplace block."""
    sources = []
    current = None
    for line in output.splitlines():
        if line == "From claude.ai:":
            break  # Account suggestions are not local registrations.
        entry = re.fullmatch(r"\s*❯\s+([\w.-]+)\s*", line)
        if entry:
            current = None
            if entry[1] == name:
                current = []
                sources.append(current)
        elif current is not None:
            source = re.fullmatch(r"\s+Source:\s*(.+?)\s*", line)
            if source:
                current.append(source[1])
    return sources


def is_claude_marketplace_folder(fields, clone):
    if len(fields) != 1:
        return False
    folder = re.fullmatch(r"Folder \((.+)\)", fields[0])
    return bool(
        folder
        and Path(folder[1]).is_absolute()
        and Path(folder[1]).resolve() == clone.resolve()
    )


def writable_once(source, dest):
    # Atomic no-replace publication; interruptions cannot expose a partial file.
    fd, name = tempfile.mkstemp(dir=dest.parent, prefix=".agent-kit-")
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as output, source.open("rb") as original:
            shutil.copyfileobj(original, output)
        os.link(temp, dest)
    finally:
        temp.unlink(missing_ok=True)


class Setup:
    def __init__(self, options):
        self.options = options
        self.apply = options.apply
        self.repo = options.repo.resolve() if options.repo else None

    def plan(self, args, *, cwd=None):
        prefix = f"(in {cwd}) " if cwd else ""
        display = subprocess.list2cmdline(args) if WINDOWS else shlex.join(args)
        print(f"  {prefix}{display}", flush=True)
        if self.apply:
            command(args, cwd=cwd)

    def changes(self, *paths):
        for path in paths:
            print(f"  May write: {path}", flush=True)

    def package(self, name, install, verify):
        if resolve_executable(name):
            print(f"  Keep existing: {name} (PATH)")
        else:
            self.plan(install)
        if self.apply:
            command([name, *verify])

    def tokeneconomizer(self):
        host = self.options.host
        clone = configured("AGENT_KIT_HOME", HOME / ".agent-kit") / "TokenEconomizer"
        exe = host
        if host == "claude":
            config = configured("CLAUDE_CONFIG_DIR", HOME / ".claude")
            paths = (
                config / "settings.json",
                config / "plugins" / "known_marketplaces.json",
                config / "plugins" / "installed_plugins.json",
                config / "plugins" / "cache",
            )
        else:
            config = configured("CODEX_HOME", HOME / ".codex")
            paths = (config / "config.toml", config / "plugins", config / ".tmp")
        self.changes(clone, *paths)
        # Run outside the target repo so project plugin settings are not selected.
        inventory = [exe, "plugin", "list"]
        markets = [exe, "plugin", "marketplace", "list"]
        verb = "add" if host == "codex" else "install"
        launcher = resolve_executable(exe)
        if self.apply and self.has_plugin(host, inventory):
            print("  Keep existing plugin (enabled or disabled)")
            return
        if WINDOWS and (not launcher or is_batch_shim(launcher)):
            self.manual_marketplace(exe, launcher, clone, verb)
            if self.apply:
                raise ValueError(
                    "Marketplace registration requires a native executable or the manual steps above"
                )
            return
        if self.apply:
            if host == "codex":
                data = json.loads(command([*markets, "--json"], cwd=HOME, capture=True))
                matching = [
                    item
                    for item in data["marketplaces"]
                    if item["name"] == "tokeneconomizer"
                ]
                expected = all(
                    Path(item["root"]).resolve() == clone for item in matching
                )
            else:
                market_list = command(markets, cwd=HOME, capture=True)
                matching = claude_marketplace_sources(market_list, "tokeneconomizer")
                expected = all(
                    is_claude_marketplace_folder(fields, clone) for fields in matching
                )
            if matching:
                if not expected or not clone.is_dir():
                    raise ValueError(
                        "Review the existing marketplace manually; no replacement made"
                    )
                self.checkout(clone)
            else:
                self.checkout(clone)
                self.plan([exe, "plugin", "marketplace", "add", str(clone)], cwd=HOME)
        else:
            print(
                "  Apply checks plugin and marketplace inventory before cloning or registering."
            )
            self.checkout(clone)
            self.plan([exe, "plugin", "marketplace", "add", str(clone)], cwd=HOME)
        self.plan([exe, "plugin", verb, TE_ID], cwd=HOME)
        if self.apply and not self.has_plugin(host, inventory):
            raise ValueError(
                "Plugin registration could not be verified; check the host inventory"
            )
        print(
            "  Restart host and review any trust/hook prompts manually; use the status command in the guide."
        )

    @staticmethod
    def manual_marketplace(exe, launcher, clone, verb):
        shell_exe = "& " + powershell_literal(
            Path(launcher).resolve() if launcher else exe
        )
        print(
            "  Windows manual steps if only an npm batch shim is available (no clone is made by the kit):"
        )
        print(
            f"  1. Inspect {shell_exe} plugin marketplace list; stop if the name points elsewhere."
        )
        if not os.path.lexists(clone):
            print("  2. Clone only if it does not already exist:")
            print(
                f"     New-Item -ItemType Directory -Force -Path {powershell_literal(clone.parent)}"
            )
            print(f"     git clone {TE_SOURCE} {powershell_literal(clone)}")
        else:
            print(
                f"  2. Verify that the existing clone is the reviewed official checkout: {clone}"
            )
        print(
            "  3. Run from your home directory; skip marketplace add if the exact clone is already registered:"
        )
        print(f"     {shell_exe} plugin marketplace add {powershell_literal(clone)}")
        print(f"     {shell_exe} plugin {verb} {TE_ID}")
        print(
            f"  4. Verify with {shell_exe} plugin list; rerun the original apply command to resume."
        )

    @staticmethod
    def has_plugin(host, inventory):
        if host == "codex":
            data = json.loads(command([*inventory, "--json"], cwd=HOME, capture=True))
            return any(item.get("pluginId") == TE_ID for item in data["installed"])
        return (
            re.search(
                r"(?<![\w@.-])" + re.escape(TE_ID) + r"(?![\w@.-])",
                command(inventory, cwd=HOME, capture=True),
            )
            is not None
        )

    def checkout(self, clone):
        if os.path.lexists(clone):
            if clone.is_symlink() or not (clone / ".git").is_dir():
                raise ValueError(f"Existing clone target is unexpected: {clone}")
            if (
                self.apply
                and command(
                    ["git", "remote", "get-url", "origin"], cwd=clone, capture=True
                ).strip()
                != TE_SOURCE
            ):
                raise ValueError("Existing clone origin does not match official source")
            print(f"  Keep existing clone: {clone}")
            return
        if self.apply:
            clone.parent.mkdir(parents=True, exist_ok=True)
        self.plan(["git", "clone", TE_SOURCE, str(clone)])

    def pre_commit(self):
        assert self.repo is not None
        config = self.repo / ".pre-commit-config.yaml"
        if not config.is_file() or config.is_symlink():
            raise ValueError(
                f"Review and add {config} first; no sample hooks are installed automatically"
            )
        # Git may redirect hooks via core.hooksPath or a separate Git directory.
        if not resolve_executable("git"):
            raise ValueError("Git is required to locate the selected repo hook")
        top = command(
            ["git", "rev-parse", "--show-toplevel"], cwd=self.repo, capture=True
        ).strip()
        if Path(top).resolve() != self.repo:
            raise ValueError("--repo must name the root of the selected Git repository")
        hook_path = subprocess.run(
            [resolve_executable("git"), "config", "--get", "core.hooksPath"],
            cwd=self.repo,
            capture_output=True,
            text=True,
        )
        if hook_path.returncode != 1:
            raise ValueError(
                "Custom or unreadable core.hooksPath; install the hook manually"
            )
        hook = Path(
            command(
                [
                    "git",
                    "rev-parse",
                    "--path-format=absolute",
                    "--git-path",
                    "hooks/pre-commit",
                ],
                cwd=self.repo,
                capture=True,
            ).strip()
        )
        cache = configured("XDG_CACHE_HOME", HOME / ".cache") / "pre-commit"
        self.changes(hook, configured("PRE_COMMIT_HOME", cache))
        if os.path.lexists(hook):
            if hook.is_file() and not hook.is_symlink():
                with hook.open("rb") as existing:
                    if b"File generated by pre-commit" in existing.read(4096):
                        print(f"  Keep existing pre-commit hook: {hook}")
                        return
            raise ValueError(f"Existing custom hook left untouched: {hook}")
        if not resolve_executable("pre-commit"):
            self.changes(
                "uv tool directory and executable directory, as configured by uv"
            )
            if self.apply:
                for args in (["uv", "tool", "dir"], ["uv", "tool", "dir", "--bin"]):
                    self.changes(command(args, capture=True).strip())
                bin_path = command(["uv", "tool", "dir", "--bin"], capture=True).strip()
                os.environ["PATH"] = bin_path + os.pathsep + os.environ.get("PATH", "")
        self.package(
            "pre-commit", ["uv", "tool", "install", "pre-commit"], ["--version"]
        )
        self.plan(["pre-commit", "install", "--hook-type", "pre-commit"], cwd=self.repo)
        if self.apply and not hook.is_file():
            raise ValueError(f"Hook not found after installation: {hook}")

    def agents_md(self):
        assert self.repo is not None
        if not self.repo.is_dir():
            raise ValueError("--repo must name an existing project directory")
        dest = self.repo / "AGENTS.md"
        self.changes(dest)
        if os.path.lexists(dest):
            if not dest.is_file() or dest.is_symlink():
                raise ValueError(f"Conflicting AGENTS.md left untouched: {dest}")
            print(f"  Keep existing: {dest}")
            return
        source = REPO_ROOT / "setup" / "AGENTS.template.md"
        print(
            f"  Copy {source} -> {dest}; adapt the template and verify in a new host session.",
            flush=True,
        )
        if self.apply:
            writable_once(source, dest)
            if not filecmp.cmp(source, dest, shallow=False):
                raise ValueError("AGENTS.md copy verification failed")

    def run(self, tool):
        print(f"[{tool}]", flush=True)
        if tool == "tokeneconomizer":
            self.tokeneconomizer()
        elif tool == "ccusage":
            print(
                "  No persistent install or configuration. npx may download/cache the package."
            )
            os.environ["CCUSAGE_TELEMETRY_DISABLED"] = "1"
            self.plan(["npx", "--yes", "ccusage@latest", "--version"])
            print(
                "  Usage is separate: npx ccusage@latest --offline (Codex: add codex before --offline)."
            )
        elif tool in ("open-code-review", "repomix"):
            package = (
                "@alibaba-group/open-code-review"
                if tool == "open-code-review"
                else "repomix"
            )
            exe = "ocr" if tool == "open-code-review" else tool
            install = ["npm", "install", "-g"]
            if WINDOWS:
                self.changes("npm global prefix (as configured by npm); no host config")
            else:
                prefix = HOME / ".local"
                bindir = prefix / "bin"
                install += ["--prefix", str(prefix)]
                self.changes(prefix, bindir)
                if self.apply:
                    os.environ["PATH"] = (
                        str(bindir) + os.pathsep + os.environ.get("PATH", "")
                    )
            if self.apply and not resolve_executable(exe):
                keys = ("prefix", "cache") if WINDOWS else ("cache",)
                for key in keys:
                    self.changes(
                        command(["npm", "config", "get", key], capture=True).strip()
                    )
            if (
                self.apply
                and tool == "open-code-review"
                and not resolve_executable(exe)
            ):
                text = command(["git", "--version"], capture=True)
                version = re.search(r"(\d+)\.(\d+)", text)
                if not version or tuple(map(int, version.groups())) < (2, 41):
                    raise ValueError("Open Code Review requires Git 2.41 or newer")
            self.package(exe, [*install, package], ["--version"])
            if tool == "open-code-review":
                print(
                    "  Optional host integration and provider setup are manual; see the catalogue."
                )
        elif tool in ("gitleaks", "actionlint"):
            module = (
                "github.com/zricethezav/gitleaks/v8"
                if tool == "gitleaks"
                else "github.com/rhysd/actionlint/cmd/actionlint"
            )
            self.changes(
                "Homebrew prefix"
                if sys.platform == "darwin"
                else "Go bin and module cache; no host config"
            )
            args = (
                ["brew", "install", tool]
                if sys.platform == "darwin"
                else ["go", "install", module + "@latest"]
            )
            if (
                tool == "actionlint"
                and sys.platform != "darwin"
                and not resolve_executable(tool)
                and not resolve_executable("go")
            ):
                print(
                    "  Install Go or download the matching archive from https://github.com/rhysd/actionlint/releases, "
                    "extract actionlint into a directory already on PATH, then run actionlint -version."
                )
                if self.apply:
                    raise ValueError(
                        "Install Go or the official actionlint binary before applying"
                    )
                return
            if (
                self.apply
                and tool == "actionlint"
                and sys.platform != "darwin"
                and not resolve_executable(tool)
            ):
                gobin, gopath, gomodcache = command(
                    ["go", "env", "GOBIN", "GOPATH", "GOMODCACHE"], capture=True
                ).splitlines()
                bindir = gobin or str(Path(gopath.split(os.pathsep)[0]) / "bin")
                self.changes(bindir, gomodcache)
                os.environ["PATH"] = bindir + os.pathsep + os.environ.get("PATH", "")
            if (
                not resolve_executable(tool)
                and tool == "gitleaks"
                and sys.platform != "darwin"
            ):
                print(
                    "  Manual: install the official platform binary from https://github.com/gitleaks/gitleaks/releases, then rerun to verify."
                )
                if self.apply:
                    raise ValueError("Gitleaks is not on PATH")
                return
            self.package(
                tool, args, ["version"] if tool == "gitleaks" else ["-version"]
            )
        elif tool == "pre-commit":
            self.pre_commit()
        else:
            self.agents_md()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=HOSTS, required=True)
    parser.add_argument(
        "--tool",
        action="append",
        choices=TOOLS,
        required=True,
        help="repeat to select additional tools",
    )
    parser.add_argument(
        "--repo", type=Path, help="explicit project root for pre-commit or AGENTS.md"
    )
    parser.add_argument("--apply", action="store_true")
    options = parser.parse_args(argv)
    if {"pre-commit", "agents-md"}.intersection(options.tool) and not options.repo:
        parser.error("--repo is required for pre-commit and agents-md")
    print("Mode: apply" if options.apply else "Mode: dry-run (no writes)")
    failed = False
    for tool in dict.fromkeys(options.tool):
        try:
            Setup(options).run(tool)
        except (
            KeyError,
            TypeError,
            ValueError,
            OSError,
            subprocess.CalledProcessError,
        ) as error:
            print(f"  {tool}: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
