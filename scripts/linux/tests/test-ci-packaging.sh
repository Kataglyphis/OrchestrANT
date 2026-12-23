#!/usr/bin/env bash
# The packaging lane grades the packages it built and stops at a failed grade. The hub's drivers are stand-ins.
set -u
scripts="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ANTFRASTRUCTURE_DIR:-$scripts/../../third_party/ANTfrastructure}/linux/scripts/tests/test-harness.sh"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT

stand_in() {
  mkdir -p "$(dirname "$work/hub/linux/scripts/$1")"
  cat > "$work/hub/linux/scripts/$1"
}
stand_in lib/container-guard.sh <<< 'require_container_run() { :; }'
stand_in lib/fetch-data-lock.py <<< ''
stand_in 02-toolchain/python/ci_packaging.sh <<'SH'
for package in $PACKAGES; do
  mkdir -p "$WORKSPACE_ROOT/dist/packages"
  : > "$WORKSPACE_ROOT/dist/packages/$package"
done
SH
stand_in 02-toolchain/python/test-free-threaded-wheel.sh <<< 'echo "wheel tests ran"'
stand_in 06-packaging/verify-elf-hardening.sh <<'SH'
echo "graded: ${*##*/dist/packages/}"
exit "$GATE_STATUS"
SH

# Usage: lane PACKAGES GATE_STATUS; sets out to the lane's output and its exit status.
lane() {
  rm -rf "$work/repo"
  mkdir "$work/repo"
  out="$(KATAGLYPHIS_REPO_ROOT="$work/repo" ANTFRASTRUCTURE_DIR="$work/hub" PACKAGES="$1" GATE_STATUS="$2" \
    bash "$scripts/ci_packaging.sh" 2>&1; echo "status $?")"
}
pattern='site-packages/orchestrant/[!_]*.so:library:no-fortify'

t_case "every finished package is graded, then the wheel tests run"
lane "app.deb app.tar.gz app.AppImage" 0
t_assert_eq "graded: --in app.deb app.tar.gz app.AppImage -- $pattern"$'\nwheel tests ran\nstatus 0' "$out"

t_case "a module without hardening stops the lane"
lane "app.deb app.tar.gz app.AppImage" 1
t_assert_eq "graded: --in app.deb app.tar.gz app.AppImage -- $pattern"$'\nstatus 1' "$out"

t_case "the gate is asked for a format that was not built, so it can refuse it"
lane "app.deb" 0
t_assert_contains "$out" "graded: --in app.deb *.tar.gz *.AppImage"

t_case "riscv64 builds wheels only, so nothing is graded"
lane "" 0
t_assert_eq $'wheel tests ran\nstatus 0' "$out"

t_summary
