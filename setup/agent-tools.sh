#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if command -v python3 >/dev/null && python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
  exec python3 -B "$root/agent_tools.py" "$@"
fi
if [[ -n ${AGENT_KIT_PYTHON:-} ]]; then
  exec "$AGENT_KIT_PYTHON" -B "$root/agent_tools.py" "$@"
fi
echo 'Install Python 3.10+ on PATH, or set AGENT_KIT_PYTHON to an existing Python executable.' >&2
exit 1
