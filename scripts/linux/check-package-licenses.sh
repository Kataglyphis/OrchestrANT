#!/usr/bin/env bash
# Proves the DEB, tar and AppImage ship the locked model texts, the third-party notice and its supplied texts, and the logo.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib/antfrastructure.sh"
if [ "$#" -ne 1 ]; then
  printf 'Usage: %s PACKAGE_DIRECTORY\n' "$0" >&2
  exit 2
fi
package_dir="$(realpath -e -- "$1")"
repo="${KATAGLYPHIS_REPO_ROOT}"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
fetcher="$(antfrastructure_path linux/scripts/lib/fetch-data-lock.py)"
verifier="$(antfrastructure_path linux/scripts/06-packaging/verify-package-licenses.sh)"
lock="${repo}/resources/models/models.lock"
model_texts="$(awk '!/^#/ && NF >= 3 && $2 ~ /\.(LICENSE|NOTICE)$/ { print $2 }' "$lock")"
[ -n "$model_texts" ] || { printf 'No model LICENSE or NOTICE row in %s\n' "$lock" >&2; exit 1; }
only=()
for name in $model_texts; do only+=(--only "$name"); done
python3 -I "$fetcher" --lock "$lock" --dest "$tmp" "${only[@]}"
antfrastructure_source linux/scripts/lib/app-packaging-artifacts.sh
# The hub helper fills these three through namerefs, so they exist before the call.
deb='' tarball='' appimage=''
app_packaging_linux_artifacts "$package_dir" deb tarball appimage
# The native libraries' texts come from the hub's catalogue, as the bundle builder takes them.
native="${tmp}/native-licenses"
python3 -I "$(antfrastructure_path linux/scripts/06-packaging/third_party_notices_catalogue.py)" \
  "${repo}/packaging/third-party-native.toml" "$native" --platform linux >/dev/null
# Bundle-relative path and source of every text the packages must carry byte for byte.
texts=("licenses=${repo}/packaging/licenses" "licenses=${native}"
  "THIRD-PARTY-NOTICES.txt=${repo}/packaging/THIRD-PARTY-NOTICES.txt")
for name in $model_texts; do
  texts+=("share/orchestrant/models/${name}=${tmp}/${name}")
done
logo="orchestrant.png=${repo}/images/logo.png"
bash "$verifier" "${deb[0]}" "${texts[@]/#/opt/orchestrant/}" "usr/share/icons/hicolor/256x256/apps/${logo}"
bash "$verifier" "${tarball[0]}" "${texts[@]/#/*/}"
bash "$verifier" "${appimage[0]}" "${texts[@]/#/usr/lib/orchestrant/}" "$logo"
python3 -I "${repo}/scripts/third_party_notices.py" check "${tarball[0]}"
