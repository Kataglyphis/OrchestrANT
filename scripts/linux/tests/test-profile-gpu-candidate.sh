#!/usr/bin/env bash
# profile-gpu-candidate.sh with stand-in launchers: how each finished package is run, what it sees of the host, and which results are refused.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
hub=${1:-"$repo/third_party/ANTfrastructure"}
fixture="$(mktemp -d)"
trap 'rm -rf -- "$fixture"' EXIT
packages="$fixture/packages" own_hub="$fixture/repo/third_party/ANTfrastructure" golden=tests/unit/detector/two_cats_golden.json
mkdir -p "$packages" "$fixture/cache" "$fixture/incomplete" "$fixture/staged/bin" "$fixture/deb/DEBIAN" "$fixture/deb/opt/orchestrant/bin" \
  "$fixture/repo/scripts/linux" "$fixture/repo/tests/unit/detector" \
  "$own_hub/linux/scripts/lib" "$own_hub/linux/scripts/01-core" "$own_hub/shared/python"
selector="$fixture/repo/scripts/linux/profile-gpu-candidate.sh"
gpu_env="$own_hub/linux/scripts/lib/gpu-profile-env.sh"
gpu_bootstrap="$own_hub/linux/scripts/lib/log-bootstrap.sh"
for file in scripts/linux/profile-gpu-candidate.sh "$golden"; do cp "$repo/$file" "$fixture/repo/$file"; done
for file in lib/gpu-profile-env.sh lib/log-bootstrap.sh lib/fetch-data-lock.py 01-core/logging.sh; do
  cp "$hub/linux/scripts/$file" "$own_hub/linux/scripts/$file"
done
cp "$hub/shared/python/compare_detector_parity.py" "$own_hub/shared/python/"
# The fetcher finds the photo in its cache, so this suite needs no network.
sha="$(printf 'two cats' | sha256sum | cut -d' ' -f1)"
printf 'two cats' > "$fixture/cache/$sha-two_cats.jpg"
printf '%s  two_cats.jpg  https://example.invalid/two_cats.jpg\n' "$sha" > "$fixture/repo/scripts/linux/ai-regression.lock"
export KATAGLYPHIS_MODEL_CACHE="$fixture/cache" FAKE_SEEN="$fixture/seen" FAKE_GOLDEN="$fixture/repo/$golden" LD_LIBRARY_PATH=/host/gpu-sdk
cat > "$fixture/staged/bin/orchestrant-smoke" <<'LAUNCHER'
#!/usr/bin/env bash
set -euo pipefail
[[ -z "${LD_PRELOAD+x}${LD_AUDIT+x}${PYTHONPATH+x}${PYTHONHOME+x}${ORT_AMDGPU_EP_ROOT+x}${KATAGLYPHIS_MODEL_CACHE+x}" ]]
[[ -z "${MIGRAPHX_SKIP_BENCHMARKING+x}${MIGRAPHX_UNKNOWN+x}${ORT_MIGRAPHX_MODEL_CACHE_PATH+x}" ]]
[[ "$LD_LIBRARY_PATH" == /host/gpu-sdk ]]
case "$0" in
  */tar/*) format=tar ;;
  */deb/*) format=deb ;;
  */aliases/*) format=appimage; [[ "${APPIMAGE_EXTRACT_AND_RUN:-}" == 1 && -d "$TMPDIR" ]] ;;
  *) exit 1 ;;
esac
program="${0##*/}" detected="$(cat "$FAKE_GOLDEN")"
[[ "${FAKE_WRONG:-}" != "$format" ]] || detected="${detected/'"class": 15'/'"class": 16'}"
if [[ "$program" == yolo-monitor ]]; then
  [[ "$(cat "$3")" == 'two cats' ]]
  set -- "$1" "$2" PHOTO "${@:4}"
  printf '{"ok": true, "detected": %s}\n' "$detected"
else
  printf '{"providers": {"%s": 12}}\n' "$2"
fi
printf '%s:%s %s\n' "$format" "$program" "$*" >> "$FAKE_SEEN"
[[ "${FAKE_FAIL:-}" != "$format:$program" ]]
LAUNCHER
chmod +x "$fixture/staged/bin/orchestrant-smoke"
for launcher in "$fixture/staged/bin/yolo-monitor" "$fixture/deb/opt/orchestrant/bin/"{orchestrant-smoke,yolo-monitor}; do
  cp "$fixture/staged/bin/orchestrant-smoke" "$launcher"
done
cat > "$fixture/deb/DEBIAN/control" <<'CONTROL'
Package: orchestrant-fixture
Version: 1.0
Architecture: all
Maintainer: Test <test@example.invalid>
Description: GPU profiling fixture
CONTROL
for row in 'nvidia x86_64 amd64' 'nvidia aarch64 arm64' 'amd x86_64 amd64'; do
  read -r vendor machine debarch <<< "$row"
  tar -C "$fixture" -czf "$packages/orchestrant-gpu-$vendor-1.0-linux-$machine.tar.gz" staged
  dpkg-deb --root-owner-group --build "$fixture/deb" "$packages/orchestrant-gpu-${vendor}_1.0_${debarch}.deb" >/dev/null
  # Actions artifact downloads discard executable permissions.
  install -m 0644 "$fixture/staged/bin/orchestrant-smoke" "$packages/orchestrant-gpu-$vendor-1.0-$machine.AppImage"
done
[[ "$(bash "$selector" "$packages" nvidia x64 --print-archive)" == "$packages/orchestrant-gpu-nvidia-1.0-linux-x86_64.tar.gz" ]]
[[ "$(bash "$selector" "$packages" nvidia arm64 --print-archive)" == "$packages/orchestrant-gpu-nvidia-1.0-linux-aarch64.tar.gz" ]]
[[ "$(bash "$selector" "$packages" amd x64 --print-archive)" == "$packages/orchestrant-gpu-amd-1.0-linux-x86_64.tar.gz" ]]
mv "$gpu_env" "$fixture/gpu-profile-env.sh"
if bash "$selector" "$packages" amd x64 >/dev/null 2>&1; then echo 'Missing GPU environment helper was accepted' >&2; exit 1; fi
printf '# Missing API\n' > "$gpu_env"
if bash "$selector" "$packages" amd x64 >/dev/null 2>&1; then echo 'Missing GPU environment API was accepted' >&2; exit 1; fi
mv "$fixture/gpu-profile-env.sh" "$gpu_env"
mv "$gpu_bootstrap" "$fixture/log-bootstrap.sh"
if bash "$selector" "$packages" amd x64 >/dev/null 2>&1; then echo 'Missing GPU logging bootstrap was accepted' >&2; exit 1; fi
mv "$fixture/log-bootstrap.sh" "$gpu_bootstrap"
export MIGRAPHX_SKIP_BENCHMARKING=poison MIGRAPHX_UNKNOWN=poison ORT_MIGRAPHX_MODEL_CACHE_PATH=poison
export ORT_AMDGPU_EP_ROOT=/image/onnxruntime-ep-amdgpu RUNNER_TEMP="$fixture"
for row in 'nvidia x64 cuda' 'nvidia arm64 cuda' 'amd x64 migraphx'; do
  read -r vendor arch device <<< "$row"
  : > "$FAKE_SEEN"
  evidence="$fixture/evidence-$vendor-$arch"
  mkdir "$evidence"
  GPU_EVIDENCE_DIR="$evidence" PYTHONPATH=/wrong PYTHONHOME=/wrong bash "$selector" "$packages" "$vendor" "$arch"
  for format in tar deb appimage; do
    printf "$format:%s\n" "orchestrant-smoke --ort-profile $device --verify-default" "yolo-monitor --self-test --self-test-image PHOTO --device $device"
  done > "$fixture/expected"
  cmp "$fixture/expected" "$FAKE_SEEN"
  [[ "$(cd "$evidence" && echo *)" == "$(echo {appimage,deb,tar}-{detections,profile}.json)" ]]
  grep -q "\"$device\": 12" "$evidence/tar-profile.json"
  grep -q '"detected"' "$evidence/tar-detections.json"
done
bash "$selector" "$packages" amd x64 >/dev/null
for format in tar deb appimage; do
  for program in orchestrant-smoke yolo-monitor; do
    if FAKE_FAIL="$format:$program" bash "$selector" "$packages" amd x64 >/dev/null 2>&1; then
      echo "A failure of $program in the $format package was accepted" >&2; exit 1
    fi
  done
  if FAKE_WRONG="$format" bash "$selector" "$packages" amd x64 >/dev/null 2>&1; then
    echo "Other detections of the $format package were accepted" >&2; exit 1
  fi
done
if compgen -G "$fixture/orchestrant-profile.*" >/dev/null; then echo 'A check left its unpacked packages behind' >&2; exit 1; fi
if bash "$selector" "$packages" amd arm64 --print-archive >/dev/null 2>&1; then exit 1; fi
if bash "$selector" "$fixture/incomplete" nvidia arm64 --print-archive >/dev/null 2>&1; then echo 'Missing tarball was accepted' >&2; exit 1; fi
mv "$packages/orchestrant-gpu-nvidia_1.0_amd64.deb" "$fixture/missing.deb"
if bash "$selector" "$packages" nvidia x64 >/dev/null 2>&1; then echo 'Missing DEB was accepted' >&2; exit 1; fi
mv "$fixture/missing.deb" "$packages/orchestrant-gpu-nvidia_1.0_amd64.deb"
cp "$packages/orchestrant-gpu-nvidia-1.0-x86_64.AppImage" "$packages/orchestrant-gpu-nvidia-2.0-x86_64.AppImage"
if bash "$selector" "$packages" nvidia x64 >/dev/null 2>&1; then echo 'Duplicate AppImage was accepted' >&2; exit 1; fi
touch "$packages/orchestrant-gpu-nvidia-2.0-linux-x86_64.tar.gz"
if bash "$selector" "$packages" nvidia x64 --print-archive >/dev/null 2>&1; then echo 'Duplicate tarball was accepted' >&2; exit 1; fi
echo 'GPU candidate package profiling fixtures passed'
