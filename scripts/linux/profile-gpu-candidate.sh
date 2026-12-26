#!/usr/bin/env bash
# Runs the three finished packages of a candidate on this machine's GPU without installing them; docs/source/getting-started.md#check-a-candidate-on-your-gpu
set -euo pipefail

if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
  echo 'usage: profile-gpu-candidate.sh PACKAGE_DIR nvidia|amd x64|arm64 [--print-archive]' >&2
  exit 2
fi
package_dir=$(realpath -e "$1") vendor=$2 arch=$3 mode=${4:-}
case "$vendor:$arch" in
  nvidia:x64) machine=x86_64; debarch=amd64; device=cuda ;;
  nvidia:arm64) machine=aarch64; debarch=arm64; device=cuda ;;
  amd:x64) machine=x86_64; debarch=amd64; device=migraphx ;;
  *) echo 'Unsupported GPU candidate' >&2; exit 2 ;;
esac
case "$mode" in ''|--print-archive) ;; *) echo 'Unknown mode' >&2; exit 2 ;; esac
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
hub="$repo/third_party/ANTfrastructure"
# shellcheck source=/dev/null
source "$hub/linux/scripts/lib/gpu-profile-env.sh"
prefix="$package_dir/orchestrant-gpu-$vendor"
archive=$(gpu_package_only "$vendor $arch tarball" "$prefix"-*-linux-"$machine".tar.gz)
if [ "$mode" = --print-archive ]; then
  printf '%s\n' "$archive"
  exit 0
fi
deb=$(gpu_package_only "$vendor $arch DEB" "$prefix"_*_"$debarch".deb)
appimage=$(gpu_package_only "$vendor $arch AppImage" "$prefix"-*-"$machine".AppImage)
stage="$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/orchestrant-profile.XXXXXXXX")"
trap 'rm -rf -- "$stage"' EXIT
stage=$(realpath -e "$stage")
# A check for a receipt keeps its reports; else they go with the unpacked packages.
evidence="${GPU_EVIDENCE_DIR:-$stage}"
python3 -I "$hub/linux/scripts/lib/fetch-data-lock.py" --lock "$repo/scripts/linux/ai-regression.lock" --dest "$stage" --only two_cats.jpg

# The host's SDK library path stays; no other host setting reaches the package.
in_package() { gpu_package_env "${GPU_PACKAGE_ENV[@]}" "$@"; }

# Usage: check FORMAT LAUNCHER_DIR; model operators must run on the GPU, and the photo must give the CPU's detections.
check() {
  echo "Checking the $1 package on $device"
  in_package "$2/orchestrant-smoke" --ort-profile "$device" --verify-default | tee "$evidence/$1-profile.json"
  in_package "$2/yolo-monitor" --self-test --self-test-image "$stage/two_cats.jpg" --device "$device" | tee "$evidence/$1-detections.json"
  python3 -I "$hub/shared/python/compare_detector_parity.py" "$repo/tests/unit/detector/two_cats_golden.json" "$evidence/$1-detections.json"
}

gpu_package_open tar "$archive" "$stage"
mapfile -t roots < <(find "$GPU_PACKAGE_ROOT" -mindepth 1 -maxdepth 1 -type d)
[ "${#roots[@]}" -eq 1 ] || { echo 'Expected exactly one candidate bundle' >&2; exit 1; }
check tar "${roots[0]}/bin"
rm -rf -- "$GPU_PACKAGE_ROOT"
gpu_package_open deb "$deb" "$stage"
check deb "$GPU_PACKAGE_ROOT/opt/orchestrant/bin"
rm -rf -- "$GPU_PACKAGE_ROOT"
# AppRun dispatches by the alias name.
gpu_package_image "$appimage" "$stage"
mkdir "$stage/aliases"
for name in orchestrant-smoke yolo-monitor; do ln -s "$GPU_PACKAGE_IMAGE" "$stage/aliases/$name"; done
check appimage "$stage/aliases"
