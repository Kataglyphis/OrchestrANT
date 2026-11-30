#!/usr/bin/env bash
# This repo's shell suites, run by the hub's pre-push hook after the lint gates: a pin move that turns one red stops the push.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."
# Git Bash on Windows lacks dpkg-deb and mksquashfs, which the suites build packages with; there they run in the CI image.
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    exec bash third_party/ANTfrastructure/linux/scripts/run-in-ci-image.sh . -- bash scripts/linux/pre-push-checks.sh ;;
esac
for suite in scripts/linux/tests/test-*.sh; do bash "${suite}"; done
