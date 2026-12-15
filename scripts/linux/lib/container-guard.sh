#!/usr/bin/env bash
# Builds, tests and packages run in the CI image: run-in-container.sh sets the marker, a host run stops here.
require_container_run() {
  [[ "${KATAGLYPHIS_IN_CONTAINER:-}" == 1 ]] && return 0
  printf 'error: %s runs in the CI image only: bash scripts/linux/run-in-container.sh bash scripts/linux/%s ...\n' \
    "${0##*/}" "${0##*/}" >&2
  exit 2
}
