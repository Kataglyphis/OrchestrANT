#!/usr/bin/env bash
# Every local run goes through the CI image, so the host's Python and compilers never grade a change.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/antfrastructure.sh
source "${SCRIPT_DIR}/lib/antfrastructure.sh"
[[ $# -gt 0 && "$1" != -h && "$1" != --help ]] || { echo "usage: run-in-container.sh <command...>" >&2; exit 2; }
# This repo's named volumes, not the runner's checkout-named default, so every clone of it shares each cache.
RUN_IN_CONTAINER_ARGS=(--volume orchestrant-uv-cache:/root/.cache/uv --volume orchestrant-sccache:/var/cache/sccache)
antfrastructure_exec linux/scripts/run-in-ci-image.sh "${KATAGLYPHIS_REPO_ROOT}" "${RUN_IN_CONTAINER_ARGS[@]}" -- "$@"
