#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 3 ] || [ "$#" -gt 4 ]; then
  echo 'usage: profile-gpu-candidate.sh ARTIFACT_DIR nvidia|amd x64|arm64 [--print-archive]' >&2
  exit 2
fi
artifact_dir=$(realpath -e "$1") vendor=$2 arch=$3 mode=${4:-}
case "$vendor:$arch" in
  nvidia:x64) machine=x86_64; debarch=amd64; device=cuda ;;
  nvidia:arm64) machine=aarch64; debarch=arm64; device=cuda ;;
  amd:x64) machine=x86_64; debarch=amd64; device=migraphx ;;
  *) echo 'Unsupported GPU candidate' >&2; exit 2 ;;
esac
case "$mode" in ''|--print-archive) ;; *) echo 'Unknown mode' >&2; exit 2 ;; esac
# shellcheck source=/dev/null
source "$(dirname "${BASH_SOURCE[0]}")/../../third_party/ANTfrastructure/linux/scripts/lib/gpu-profile-env.sh"
prefix="$artifact_dir/packages/orchestrant-gpu-$vendor"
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

# Usage: profile LAUNCHER; the host's SDK library path stays, no other host setting reaches the package.
profile() { gpu_package_env "${GPU_PACKAGE_ENV[@]}" "$1" --ort-profile "$device" --verify-default; }

gpu_package_open tar "$archive" "$stage"
mapfile -t roots < <(find "$GPU_PACKAGE_ROOT" -mindepth 1 -maxdepth 1 -type d)
[ "${#roots[@]}" -eq 1 ] || { echo 'Expected exactly one candidate bundle' >&2; exit 1; }
echo 'Profiling the TAR bundle'
profile "${roots[0]}/bin/orchestrant-smoke"
rm -rf -- "$GPU_PACKAGE_ROOT"
gpu_package_open deb "$deb" "$stage"
echo 'Profiling the DEB payload'
profile "$GPU_PACKAGE_ROOT/opt/orchestrant/bin/orchestrant-smoke"
rm -rf -- "$GPU_PACKAGE_ROOT"
# AppRun dispatches by the alias name.
gpu_package_image "$appimage" "$stage"
ln -s "$GPU_PACKAGE_IMAGE" "$stage/orchestrant-smoke"
echo 'Profiling the finished AppImage'
profile "$stage/orchestrant-smoke"
