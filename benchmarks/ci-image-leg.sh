#!/usr/bin/env bash
# One benchmarks.yml leg in the family image: `bash benchmarks/ci-image-leg.sh pinned|pinnedt <uv run args>`, through the hub's ci-image-leg.sh.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"
[ "$#" -ge 2 ] || { printf 'usage: %s pinned|pinnedt <uv run arguments...>\n' "$0" >&2; exit 2; }
leg="$1"
shift

# shellcheck source=/dev/null
source "${REPO_ROOT}/scripts/linux/lib/antfrastructure.sh"
# The hub refuses anywhere but the image and binds uv to a fresh venv, never /opt/venv, whose packages would leak in.
antfrastructure_exec linux/scripts/ci-image-leg.sh "${leg}" "${REPO_ROOT}/.venv-bench-${leg}" uv run "$@"
