#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python_bin=${AGENT_KIT_PYTHON:-python3}
if command -v "$python_bin" >/dev/null && "$python_bin" -I -B -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
  exec "$python_bin" -I -B "$root/agent_tools.py" "$@"
fi
echo 'Install Python 3.10+ on PATH, or set AGENT_KIT_PYTHON to an existing Python 3.10+ executable.' >&2
exit 1
