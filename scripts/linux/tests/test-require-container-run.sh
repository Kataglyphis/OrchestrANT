#!/usr/bin/env bash
# The build, test and packaging entry points refuse a host run; only run-in-container.sh's marker 1 passes the guard.
set -u
tests_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$tests_dir/../../.." && pwd)"
hub="${ANTFRASTRUCTURE_DIR:-$repo/third_party/ANTfrastructure}"
source "$hub/linux/scripts/tests/test-harness.sh"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT

probe="$work/probe.sh"
printf '#!/usr/bin/env bash\nset -euo pipefail\nsource %q\nrequire_container_run\necho "guard passed"\n' \
  "$repo/scripts/linux/lib/container-guard.sh" > "$probe"

# run_in <script> [VAR=VALUE...]: the script's exit code without an inherited marker; its output goes to $work/out.
run_in() { local script="$1"; shift; (cd "$work" && env -u KATAGLYPHIS_IN_CONTAINER "$@" bash "$script" > "$work/out" 2>&1); }

for entry in ci_tests.sh ci_static_analysis.sh ci_packaging.sh; do
  t_case "$entry on the host stops with exit 2 before any work and names the wrapper"
  t_assert_rc 2 run_in "$repo/scripts/linux/$entry"
  t_assert_grep "$work/out" "run-in-container\.sh bash scripts/linux/$entry"
  t_assert_eq 1 "$(grep -c . "$work/out")"
done

t_case "a marker other than 1 does not pass the guard"
t_assert_rc 2 run_in "$probe" KATAGLYPHIS_IN_CONTAINER=0

t_case "the marker 1, which the hub runner sets, passes the guard"
t_assert_rc 0 run_in "$probe" KATAGLYPHIS_IN_CONTAINER=1
t_assert_grep "$work/out" '^guard passed$'

t_summary
