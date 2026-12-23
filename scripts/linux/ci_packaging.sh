#!/usr/bin/env bash
# Thin wrapper: change behaviour upstream in the hub's linux/scripts/02-toolchain/python/ci_packaging.sh.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib/antfrastructure.sh"
source "${SCRIPT_DIR}/lib/container-guard.sh"
require_container_run

# The hub's cached build takes CC and CXX as single executables; setup.py defaults both to clang.
export CC="${CC:-clang}" CXX="${CXX:-clang}"
# The Cython and setuptools-rust compiles go through sccache with both levels: docs/source/ci.md#the-wrappers.
export PYTHON_BUILD_COMPILER_CACHE="${PYTHON_BUILD_COMPILER_CACHE:-on}"

# The packages ship the model, which no checkout tracks: fetched by checksum before the hub copies app.json's data.
fetcher="$(antfrastructure_path linux/scripts/lib/fetch-data-lock.py)"
python3 -I "${fetcher}" --lock "${KATAGLYPHIS_REPO_ROOT}/resources/models/models.lock"

# A subshell, so the exec returns here: the hub's proof loads the cp314t modules, the next step runs them threaded.
( antfrastructure_exec "linux/scripts/02-toolchain/python/ci_packaging.sh" "$@" )

# riscv64 ships wheels only. [!_] leaves out __init__ and the Rust module, for rustc builds in no stack protector.
if [[ -d "${KATAGLYPHIS_REPO_ROOT}/dist/packages" ]]; then
  bash "$(antfrastructure_path linux/scripts/06-packaging/verify-elf-hardening.sh)" \
    --in "${KATAGLYPHIS_REPO_ROOT}"/dist/packages/*.{deb,tar.gz,AppImage} \
    -- 'site-packages/orchestrant/[!_]*.so:library:no-fortify'
fi

# The tests on the installed cp3XYt wheel, named in pyproject.toml's [tool.antfrastructure.free-threaded-wheel-tests].
antfrastructure_exec "linux/scripts/02-toolchain/python/test-free-threaded-wheel.sh" ${1:+--python-version "$1"}
