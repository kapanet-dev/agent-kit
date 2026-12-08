#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source-path=SCRIPTDIR
# shellcheck source=resolve-python.sh
# shellcheck disable=SC1091
source "$root/resolve-python.sh"
if python_bin=$(find_kit_python "${AGENT_KIT_PYTHON:-python3}") && "$python_bin" -I -B -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
  exec "$python_bin" -I -B "$root/agent_tools.py" "$@"
fi
echo 'Install Python 3.10+ on PATH, or set AGENT_KIT_PYTHON to an existing Python 3.10+ executable.' >&2
exit 1
