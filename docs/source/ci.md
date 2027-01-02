# Continuous integration

The lanes, the wrappers they run and what each keeps locally. The rules an agent needs first are in
[`AGENTS.md`](https://github.com/Kataglyphis/OrchestrANT/blob/develop/AGENTS.md#5-build-run-test).

## Rounds and the release

CI rounds follow the family rule in ANTfrastructure's
[`branch-and-release-strategy.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/branch-and-release-strategy.md).
The rounds come in three tiers:

- A pull request into `develop` or `main`, and a push to either, runs the cheap gates and one Linux x64 leg.
  That leg is the pinned X.Y alone, the one with every extra. It skips the X.Yt twin, the hot-path history
  and the clean-host package check.
- `nightly.yml` runs at 01:29 UTC when `develop` moved. It runs Linux x64 with both legs and the jobs after
  them, the licence mutation recipes, the benchmarks lane and the code quality report. Its last
  job, `Nightly verdict`, is the check `main` waits for.
- A push to `main` publishes a release candidate, or runs every lane through `release.yml` without one.

Linux arm64, Linux riscv64, Windows x64 and Windows arm64 also run on request: `[ci arm64]`, `[ci riscv64]`,
`[ci windows]` or `[ci all]` in a commit message. `quality-ratchet-mutations.yml` runs on its own each night,
since in the nightly run its artifact name would collide with the licence recipes'. `codeql.yml` runs the
hub's CodeQL lane on Sundays and on a push to `main`.

A push to `main` releases the `VERSION.txt` version with every lane's `packages/`. `release.yml` calls the
hub's `release-publish.yml`, which collects them with its `collect` options and tags `v<version>`.
`gh workflow run release.yml --ref develop -f candidate=true` builds them on `develop` and keeps them, and `main` then
publishes them for exactly that commit ([how](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/release-build-once.md)). With `dry-run=true` it
lists them and keeps nothing.

## The lanes

| Workflow | What it runs |
| --- | --- |
| `linux-x64.yml`, `linux-arm64.yml` | Native x86-64 and arm64, one `arches` row each; coverage fails below 60 % (`coverage-min: '60'`). `linux-x64.yml` runs both legs with `full: true`, on a push to `main`, or off push and PR |
| `nightly.yml` | The heavy lanes on `develop` when it moved, then `Nightly verdict` |
| `release-rehearsal.yml` | Sundays at 05:29 UTC: starts `release.yml` as a dry run on `develop`. It builds and checks every package, the GPU ones too, and publishes nothing |
| `codeql.yml` | The hub's CodeQL lane for Actions, C/C++, Python and Rust, weekly and on `main` |
| `linux-riscv64.yml` | The riscv64 image under QEMU on an amd64 runner, `arches: riscv64`, tests only |
| `windows-x64.yml` | The container build, and the PowerShell gate as a second job through `lint-powershell: true`; that job runs even when the build fails |
| `windows-arm64-cross.yml` | The arm64 cross build, then the device run below |
| `lint-gates.yml` | The hub lint aggregator with the flags of `quality-report.toml`'s `[lint-gates]` table, then the script suites (`script-suites: true`) and, [in the same job](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/one-lint-job.md), the lockfile audit, the submodule pins, the Renovate wrapper, Ruff and ty (report only), and PowerShell over `scripts/windows`. Its complexity check is strict (15 cyclomatic, 5 nesting, 80 lines per function): split a script, never raise a limit |
| `benchmarks.yml` | The lab's live-ollama contract job and the viewer, in the family image on its pinned X.Y and X.Yt (`benchmarks/ci-image-leg.sh`); nightly and by hand |
| `ai-regression.yml` | Weekly and on dispatch: the AI regression run of `language-models.md` |
| `package-license-mutations.yml` | The mutation recipes below |
| `quality-ratchet-mutations.yml` | The recipes that prove the size and complexity budgets can fail; `bash scripts/linux/tests/test-quality-ratchets.sh` runs the budgets alone |
| `code-quality-report.yml` | `quality-report.sh` in the nightly run, after the lanes it grades; uploads `code-quality-measurements` with `quality-report-mode: auto` for declared remote artifacts. The caller follows the hub workflow at `@develop`; hosted use needs a compatible hub `develop` first |
| `security-audit.yml` | The hub's lockfile audit, below |
| `python-refactor.yml` | An on-demand refactor preview; publishes nothing |
| `on-request.yml` | Starts the lanes a commit message's `[ci ...]` tokens name |
| `release.yml` | By hand on `develop`: a release candidate. A push to `main`: `v<version>` from it, or every lane first |
| `retry-disk-refusal.yml` | Re-runs one job refused for runner disk, below |
| `linux-gpu-inventory.yml`, `windows-directml.yml` | The GPU and DirectML candidates, by hand, on `[ci gpu]` and for a release ([getting started](getting-started.md#install-a-package)) |
| `gpu-receipt.yml` | Files the receipt of a check on the owner's GPU ([getting started](getting-started.md#check-a-candidate-on-your-gpu)) |

All but the benchmarks lane are configuration for ANTfrastructure's reusable workflows. The lab's offline
suite, `benchmarks/tests`, is in `testpaths`, so every lane runs it.

## Workflow conventions

Workflow names follow the fleet convention of the hub's `adopting-in-a-new-project.md`. Every lane file sets
a top-level `permissions: contents: read`. `on-request.yml` and `release.yml` start from `{}` and grant per
job. Only the `release-publish.yml` and `release-finished.yml` calls of `release.yml` get `contents: write`. GitHub checks that
grant against every job of the called file, its read-only check job included. The lint lane runs actionlint
with the hub's `third_party/ANTfrastructure/.github/actionlint.yaml`. That file adds the `ubuntu-26.04`
runner labels the pinned actionlint predates and disables no rule. A run by hand names it with `-config-file`.

`retry-disk-refusal.yml` re-runs one job that the hub's `prepare-linux-ci-host` refused for runner disk. It
never re-runs `On request`, `release.yml` or the GPU inventory lane.

## Security audit

The lint job audits the lockfiles on push and pull request, and `security-audit.yml` on Mondays and by
hand. Both scan `uv.lock` with the hub-pinned osv-scanner and record `cargo_security_checks.sh` for each
`Cargo.lock`. A push or PR that adds a HIGH or CRITICAL advisory absent from the base commit fails. The
weekly and dispatched runs list every finding and upload `security-audit.json`. Locally:
`bash third_party/ANTfrastructure/linux/scripts/security-audit.sh`. The lint gates enforce the hub's
`sha-pin` workflow convention: every third-party `uses:` names a 40-hex commit SHA.

## Benchmarks and mutation recipes

The hub action `bench-history` keeps these keys, as artifacts `bench-history-<key>`, none gated:

- `hot-paths-x64-gil` and `hot-paths-x64-free-threaded`: the `bench-history` job of `linux-x64.yml` in the
  nightly run, from the `p50_ms` and `p95_ms` of the `bench/` labels.
- `ai-regression-x64`: `ai-regression.yml`, with SmolLM2-135M request and first-token latency and the two-cats
  detector run.

`quality-report.toml` declares each as a `benchmark` output, which the hub's fleet-health reads.
`ai-regression.yml` runs in `:latest` through `scripts/linux/ai-regression.sh`. It fails only on an `error`
contract answer, a failed text-generation-v1 replay or a failed two-cats check.

`package-license-mutations.yml` also proves the `genai.*` and `yolo.*` recipes. Each mutates
`orchestrant/genai/` or `orchestrant/yolo/core/` and must fail a fake-engine test: the GenAI fake, the server's
`FakeEngine`, or synthetic detector outputs. The `bench.*` recipes do the same for the lab's verdict rules:
what leaves the denominator, what fails a case, what counts once, the decode floor, the refused agent, the
Wilson interval and the sign test. The `amd.*` recipes hold the MIGraphX rules by their source lines.

## The wrappers

Nine scripts in `scripts/linux/` are wrappers, not implementations. Each sources
`scripts/linux/lib/antfrastructure.sh` and calls `antfrastructure_exec` into the submodule;
`renovate-local.sh` calls `antfrastructure_renovate_exec`. Change behaviour upstream: a fix made in a wrapper
is one the other consumers never get.

| Wrapper | Upstream driver (under `third_party/ANTfrastructure/linux/scripts/`) |
| --- | --- |
| `ci_tests.sh` | `third_party/ANTfrastructure/linux/scripts/02-toolchain/python/ci_tests.sh` |
| `ci_static_analysis.sh` | `third_party/ANTfrastructure/linux/scripts/02-toolchain/python/ci_static_analysis.sh` |
| `ci_build_docs.sh` | `third_party/ANTfrastructure/linux/scripts/02-toolchain/python/ci_build_docs.sh` |
| `ci_packaging.sh` | `third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py` over `resources/models/models.lock`, then `third_party/ANTfrastructure/linux/scripts/02-toolchain/python/ci_packaging.sh`, then `third_party/ANTfrastructure/linux/scripts/02-toolchain/python/test-free-threaded-wheel.sh` |
| `run-in-container.sh` | `run-in-ci-image.sh` (this repo's uv cache and sccache volumes) |
| `run-lint-gates.sh` | `run-lint-gates.sh` (passes this repo's root) |
| `ci-image-ref.sh` | `ci-image-ref.sh` |
| `renovate-local.sh` | `renovate-local.sh` (passes this repo's root) |
| `serve-stack.sh` | `../llm-stack/scripts/serve-stack.sh` (exports the prompts dir; renders from `LLM_BACKENDS` when set) |

What the wrappers keep locally:

- `ci_packaging.sh` fetches the model first, since the packages ship it. It then runs the hub driver in a
  subshell, then the hub's `test-free-threaded-wheel.sh`. The driver's free-threaded proof creates each
  cp3XYt module but never runs its body. The second step installs the proved `cp3XY-cp3XYt` wheel into a
  fresh free-threaded venv, with the lock's set and the `test` extra. It runs
  `tests/unit/test_thread_safety.py` against it from outside the checkout, under `python -I`. With
  `ORCHESTRANT_REQUIRE_COMPILED=1` the test fails when a module under test came from source, or when the GIL
  is on once every module is imported. The step skips where the driver builds no twin. Its knobs are
  `[tool.antfrastructure.free-threaded-wheel-tests]` in `pyproject.toml`. The Windows x64 build and the
  `windows-11-arm` stage (`wheel-tests-ft.cmd`) read them too.
- `ci_packaging.sh` grades the finished DEB, tarball and AppImage with the hub's `verify-elf-hardening.sh`. Each
  compiled module needs RELRO, BIND_NOW and a stack protector. `scripts/linux/tests/test-ci-packaging.sh` tests the
  call.
- `ci_packaging.sh` and `ci_tests.sh` default `PYTHON_BUILD_COMPILER_CACHE` to `on` and `CC`/`CXX` to clang, so their
  C and Rust compiles go through sccache, under the
  [two-level standard](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/sccache-standard.md). On GitHub
  the x64 lane keeps that cache between runs under the key `python-x64`, and the nightly deletes the older entry
  ([how fast the lane is and why](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-lane-speed.md)).
- A pull request into `develop` takes `orchestrant._oxidant` from the lane's store when an earlier run compiled it from the
  same inputs: every file of `native/`, `third_party/OxidANT` and `build_support/`, `setup.py`, the compilers and their
  settings. `build_support/built_modules.py` makes that key. The notices of the crates are staged anew either way. The
  nightly and a release always compile, and so does every local build.
- `ci_tests.sh`, `ci_static_analysis.sh` and `ci_packaging.sh` refuse a host run: start them through
  `run-in-container.sh`.
- `ci_static_analysis.sh` keeps only the exports of the AGENTS.md pitfalls.
- `serve-stack.sh` keeps the directory of the pinned tools prompt (`benchmarks/prompts/`), which the hub's
  gateway renderer cannot know. It passes `LLM_BACKENDS` on as the registry to render, so the gateway and the
  lab read one file.
- `run-lint-gates.sh`, `ci-image-ref.sh` and `renovate-local.sh` have the same shape over three more hub entry
  points. The lint job checks the Renovate wrapper and config in CI without applying upgrades.

## The Windows lanes

There are no local PowerShell modules and no local x64 build script. `python-ci-windows.yml` runs the hub's
`third_party/ANTfrastructure/windows/scripts/python/Invoke-PythonCiBuild.ps1`, which takes this repo's values from
`scripts/windows/python-ci.psd1`. `Build-WindowsArm64.ps1` imports the one hub module it calls,
`WindowsPythonWheel.Common`. `Stage-Arm64Tests.ps1` adds `WindowsPythonApp.Common` for the free-threaded site.
It calls `Initialize-PythonAppDirectory -Empty` before staging, so stale output and allocation errors cannot
hide in the test artifact.

The Windows x64 wheels are built from the checkout, not from the sdist: `BinaryWheelSource` in
`python-ci.psd1`, which `Build-DirectML.ps1` reads too. The sdist carries neither `native/` nor OxidANT, so a
wheel built from it has no Rust engine. What the setting does is the hub's
[What a binary wheel is built from](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-ci.md#what-a-binary-wheel-is-built-from).

The requested Windows x64 lane runs the hub's shared stage-directory Pester fixture. Its last job
[installs the MSI and the MSIX](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/windows-installed-package-check.md)
on a runner without the image and runs the self-test from each. Both Windows build lanes check out direct
submodules only, to avoid the ANTfrastructure and DocumANTation recursion.

`scripts/windows/Build-WindowsArm64.ps1` cross-builds the arm64 bundle and its zip, MSI and MSIX in the hub's
`:winarm64` image. The `windows-11-arm` job starts the bundle, the unpacked zip, the installed MSI and the
installed MSIX. It runs the whole pytest suite twice: under the bundle's own arm64 `python.exe`, so the shipped
package is what it tests, and under the free-threaded kit's `python3.Yt.exe` with the cp3XYt wheel.

- `Stage-Arm64Tests.ps1` stages the tests, `pytest`, `pytest-timeout`, `requests`, coverage and the report
  plugins. They come offline from the image's wheel store `PYTHON_WHEELS`; PyPI is never asked. They are
  resolved against a `+gil` interpreter. A bare `3.Y` can pick a free-threaded build, whose cp3XYt `.pyd`
  wheels refuse to load in the bundle's GIL runtime.
- The free-threaded leg (`run-pytest-ft.cmd`) gets `site-ft`. It holds the cross lane's cp3XYt wheel and the
  lock's core and `test` set, installed for the target with the image's `python3.Yt` by the hub's
  `Install-PythonCrossSite`. psutil's cp315t wheel, which PyPI lacks, comes from the image's
  `wheels-free-threaded\deps`; pyyaml builds pure. The wheel ships no `.py`, so the stage copies each compiled
  module's source beside its `.pyd` for the tool fingerprints. The import still takes the `.pyd`, which
  `ORCHESTRANT_REQUIRE_COMPILED=1` proves.
- The stage adds a manifest entry for x64's `bench/demo_pytest_benchmark.py`, but no `orchestrant` package
  beside the tests. Static analysis and the Cython wheel stay on x64.
- `test-results-path: results/*` uploads the device's coverage, junit, html and md reports as the
  `-test-results` artifact. Without it they exist only in the job log, since the `-tests` artifact is uploaded
  before the device runs.

## The published reports

The Linux x64 lane publishes its reports with the docs:
[coverage](https://orchestr-ant-ion.jonasheinle.de/_static/coverage/index.html),
[tests](https://orchestr-ant-ion.jonasheinle.de/_static/test_results/pytest-report.html) and
[free-threaded tests](https://orchestr-ant-ion.jonasheinle.de/_static/test_results/pytest-report-free-threaded.html).
A push to `develop` runs the X.Y leg alone, so only a release publishes the free-threaded report. The
nightly run keeps both in its `test-reports-x64` artifact.
