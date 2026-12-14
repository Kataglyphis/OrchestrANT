#!/usr/bin/env bash
# Every local run goes through the CI image, so the host's Python and compilers never grade a change.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib/antfrastructure.sh"
[[ $# -gt 0 ]] || { echo "usage: run-in-container.sh <command...>" >&2; exit 2; }
# Named volumes, not the checkout's basename default, so every clone shares one uv cache and one sccache disk level.
antfrastructure_exec linux/scripts/run-in-ci-image.sh "${KATAGLYPHIS_REPO_ROOT}" \
  --volume orchestrant-uv-cache:/root/.cache/uv --volume orchestrant-sccache:/var/cache/sccache -- "$@"
