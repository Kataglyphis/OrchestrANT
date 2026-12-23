#!/usr/bin/env bash
# The test, analysis and packaging lanes refuse a host run; the hub tests the guard itself.
set -u
scripts="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ANTFRASTRUCTURE_DIR:-$scripts/../../third_party/ANTfrastructure}/linux/scripts/tests/test-harness.sh"

t_case "the test, analysis and packaging lanes refuse a host run"
t_assert_container_only "$scripts"/ci_{tests,static_analysis,packaging}.sh

t_summary
