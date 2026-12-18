#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if (($# == 0)) || [[ $1 == --help ]]; then
  echo 'Usage: bash kit.sh --host claude|codex --tool NAME [--tool NAME ...] [--repo ROOT] [--apply]'
  exit 0
fi
original=("$@")
host='' apply=0 tools=0 repo='' needs_repo=0
while (($#)); do
  case "$1" in
    --host | --tool | --repo)
      if (($# < 2)) || [[ $2 == --* || -z $2 ]]; then
        echo "Missing value: $1" >&2
        exit 2
      fi
      case "$1" in
        --host) host=$2 ;;
        --repo) repo=$2 ;;
        --tool)
          case "$2" in
            tokeneconomizer | ccusage | open-code-review | repomix | gitleaks | actionlint) ;;
            pre-commit | agents-md) needs_repo=1 ;;
            *)
              echo "Unknown tool: $2" >&2
              exit 2
              ;;
          esac
          tools=$((tools + 1))
          ;;
      esac
      shift
      ;;
    --apply) apply=1 ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
  shift
done
if ((!tools)) || { ((needs_repo)) && [[ -z $repo ]]; }; then
  echo 'Choose at least one --tool; pre-commit and agents-md require --repo.' >&2
  exit 2
fi
bootstrap=(--prerequisites-only) skills=()
case "$host" in
  claude | codex) bootstrap+=("--$host") ;;
  *)
    echo 'Choose a supported --host.' >&2
    exit 2
    ;;
esac
if ((apply)); then
  bootstrap+=(--apply)
  skills+=(--apply)
fi
# Resolve to a fixed executable before bootstrap can modify its search path.
# shellcheck source-path=SCRIPTDIR
# shellcheck source=setup/resolve-python.sh
# shellcheck disable=SC1091
source "$root/setup/resolve-python.sh"
requested_python=${AGENT_KIT_PYTHON:-python3}
if ! python_bin=$(find_kit_python "$requested_python") ||
  ! python_dir=$(cd -- "$(dirname -- "$python_bin")" && pwd -P) ||
  ! "$python_dir/${python_bin##*/}" -I -B -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
  echo 'Install Python 3.10+ on PATH, or set AGENT_KIT_PYTHON to an existing Python 3.10+ executable.' >&2
  exit 1
fi
python_bin="$python_dir/${python_bin##*/}"
printf '\n1) Prerequisites\n'
if ((apply)); then
  node_handoff=$(mktemp)
  trap 'rm -f -- "$node_handoff"' EXIT
  bash "$root/bootstrap/unix.sh" "${bootstrap[@]}" --report-node-dir 3>"$node_handoff"
  if ! IFS= read -r node_dir <"$node_handoff" || [[ ! -x "$node_dir/node" && ! -x "$node_dir/node.exe" ]]; then
    echo 'Bootstrap did not report a usable Node installation.' >&2
    exit 1
  fi
  export PATH="$node_dir:$HOME/.local/bin:$PATH"
  if ! command -v npm >/dev/null || ! node -e 'process.exit(process.release.lts && [22, 24, 26].includes(Number(process.versions.node.split(".")[0])) ? 0 : 1)'; then
    echo 'The selected Node/npm is not supported.' >&2
    exit 1
  fi
else
  bash "$root/bootstrap/unix.sh" "${bootstrap[@]}"
  export PATH="$HOME/.local/bin:$PATH"
fi
printf '\n2) Step 0: agent tools\n'
AGENT_KIT_PYTHON="$python_bin" bash "$root/setup/agent-tools.sh" "${original[@]}"
printf '\n3) Skills\n'
case "$host" in
  claude | codex) bash "$root/install/link-skills.sh" "$host" ${skills[@]+"${skills[@]}"} ;;
esac
if ((!apply)); then
  printf '\nApply after review: bash %q' "$root/kit.sh"
  printf ' %q' "${original[@]}" --apply
  printf '\n'
fi
