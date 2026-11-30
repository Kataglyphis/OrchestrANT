# AGENTS.md

Guidance for coding agents (and new contributors) working in OrchestrANT.

**Reuse before adding Bash or PowerShell code.** Search this repository and every direct
submodule, including `third_party/ANTfrastructure`, for an existing implementation. Call or
extend its canonical owner, passing project-specific values as arguments. For new behavior
needed by multiple consumers, create or extend one shared owner module and call it here.
Keep unique product logic in this repository.

Laid out per ANTfrastructure's
[`shared/templates/AGENTS.md.template`](third_party/ANTfrastructure/shared/templates/README.md).
The rule that shapes it: *would this still be true in a different project?* If
yes, ANTfrastructure owns it and § 2 links to it. If no, it is written out in § 4.

## 1. What this project is

Four things in one repository, by owner decision (2026-09-15): the **package** for AI
workload orchestration (camera pipelines, YOLO monitoring, system/GPU metrics),
the **family's LLM benchmark lab**, the **template** a new Python AI project starts from
(what the repository description advertises), and the **Flet viewer** for the lab's
results. They are not split and no code moves between them: a change that only makes
sense for one of the four still belongs here. It is Python, managed with `uv`. `requires-python`
allows ≥ 3.11, but the lanes test only `PYTHON_VERSION` from the hub's `linux/scripts/01-core/versions.env`.

| Path | What lives there |
| --- | --- |
| `orchestrant/` | The package: `pipeline/`, `yolo/`, `monitoring/`, `smoke/`, `benchmark/`, `genai/` (the GenAI engine behind `orchestrant-chat`, `-serve` and `-text`), `documents/` (`orchestrant-docs`) |
| `orchestrant/yolo/` | `yolo-monitor`: `monitor.py` the entry point, `cli.py` its flags, `startup.py` the model, camera and viewer, `loop.py` the detection loop (`_process_frame` per frame), `self_test.py` the install check, `core/detector.py` the one wiring of preprocess, run and decode they and the golden share |
| `orchestrant/benchmark/` | The LLM endpoint runner behind the `orchestrant-bench` console script — the measuring half of the lab |
| `tests/` | `unit/`, `integration/` |
| `benchmarks/` | The LLM benchmark lab (`bench_*.py`, `nas_census.py`, prompts, tracked results, `docs/`) — see [`benchmarks/README.md`](benchmarks/README.md) |
| `frontend/` | The Flet benchmark viewer (the `frontend` extra), `python -m frontend.frontend [--web]` from the root |
| `bench/` | The profiling demo set the hub's `ci_tests.sh` runs (cProfile, line_profiler, memory_profiler, py-spy) and the plain-pytest hot-path timings — not the lab |
| `examples/` | Runnable example scripts (`monitoring.py`), run by path from [`docs/source/getting-started.md`](docs/source/getting-started.md#demos) § *Demos* |
| `scripts/linux/` | Eight thin wrappers over ANTfrastructure drivers: the four Python CI lanes, plus `run-lint-gates.sh`, `ci-image-ref.sh`, `renovate-local.sh` and `serve-stack.sh` (the lab's gateway). Beside them sit this repo's own scripts: `ai-regression.sh`, `perf-host.sh`, `check-package-licenses.sh`, `profile-gpu-candidate.sh`, `pre-push-checks.sh`, `quality-report.sh` and their Python helpers |
| `scripts/windows/` | `python-ci.psd1` (the hub's Windows build driver reads it, § 2), `Build-WindowsArm64.ps1` and `Stage-Arm64Tests.ps1` (§ 5), the `Resolve-BuildModule.ps1` bootstrap, `Invoke-Lint.ps1` (the PowerShell lint wrapper), `Initialize-HubScript.ps1` (the DirectML and package scripts' dot-sourced prologue; callers set `$ErrorActionPreference = 'Stop'` first) and `tests/WindowsSuite.Fixture.psm1` (script-style suite setup) |
| `docs/` | Sphinx documentation |
| `resources/models/` | `models.lock`: the default model, ModelANT's DEIM-D-FINE-N (Apache-2.0), with its LICENSE and NOTICE, by SHA-256 and URL. `llm.lock`: SmolLM2-135M for `orchestrant-serve` and `orchestrant-chat`. The hub's `linux/scripts/lib/fetch-data-lock.py` puts the files beside them; see [`resources/models/README.md`](resources/models/README.md) and § 4 |
| `*.allow` at the root | The lint ratchets' freeze files (`function-size`, `file-size`, `code-complexity`, `comment-size`, `dead-functions`), seeded from the first `--ratchets` run. Each file's header states its format and what makes a row go stale. A budget only shrinks: growth fails the lint lane, which `quality-ratchet-mutations.yml` proves by growing one function, one file and one complexity count (`scripts/linux/tests/quality-ratchet-mutations.json`). Retire a row by splitting the code, never by raising its number. `doc-dupes-hub.allow` lists the passages a page here must share with a hub page; a row whose overlap is gone fails |
| `third_party/ANTfrastructure` | The submodule owning every reusable script, module and doc |
| `third_party/OxidANT` | The Rust engine: its `crates/py_bridge` holds OmniAccelerANT's devices and tasks as plain Rust, tested there |
| `native/` | `orchestrant._oxidant`, the PyO3 module over OxidANT's `kataglyphis_py_bridge`, with its own `Cargo.lock` (OxidANT has no Cargo features, owner 2026-10-20, so the Python binding lives here). Every wheel carries it (`setup.py`, wherever the submodule and cargo are); an editable sync, which tests the source, builds it only with `ORCHESTRANT_OXIDANT=1`, which `scripts/linux/ci_tests.sh` sets with `ORCHESTRANT_REQUIRE_OXIDANT=1`; `0` leaves it out. Without it the mutation recipes' fresh venvs compiled Rust past their 300 s |
| `orchestrant/engines.py` | What `--engine auto` means in this build, from `find_spec` alone: the CLI imports it, and suites that fake numpy import the CLI |
| `orchestrant/oxidant.py` | The adapter: `RustDetector` behind the monitor's `Detector` interface, `RustGenaiEngine` behind `GenaiEngine`'s `generate` and `cancel`. `--engine auto`, the default of `yolo-monitor` and `orchestrant-chat` (owner 2026-11-30), is oxidant wherever the build carries the module and python with `engine_fallback` elsewhere (the Windows arm64 cross wheel, riscv64, an sdist); `--engine python` keeps ONNX Runtime from Python |
| `build_support/kataglyphis_wheel.py` | The hub-owned, manifest-checked wheel rewriter; `MANIFEST.in` includes it in the sdist |

**The distribution name is not the module name.** `pyproject.toml` declares
`name = "OrchestrANT"`; the importable package is `orchestrant`. Anything deriving one
from the other is wrong (§ 4).

## 2. What ANTfrastructure owns — links only

**Do not restate these procedures here.** Start at
[`third_party/ANTfrastructure/docs/INDEX.md`](third_party/ANTfrastructure/docs/INDEX.md),
which maps topic → owning document, so these links survive upstream
reorganisation.

| Topic | Where |
| --- | --- |
| Wiring this repo to ANTfrastructure — resolver, actions, libraries | `docs/adopting-in-a-new-project.md` |
| Linux container builds | `docs/linux-build-basics.md` |
| Running Linux containers on a Windows host | `docs/rancher-desktop-linux-containers.md` |
| The Windows image, its entrypoint and known traps | `docs/windows-builds.md` |
| Bind mount vs tar-pipe, Dev Drive filter setup, container reuse | `docs/windows-container-build-performance.md` |
| Which CI lanes run when, `[ci <lane>]` in a commit message, and the release on a push to `main` (here since 2026-10-16; this repo's lanes: § 5) | [`docs/branch-and-release-strategy.md`](third_party/ANTfrastructure/docs/branch-and-release-strategy.md), `docs/ci-build-triggers.md` |
| Dependency upgrades — Renovate as a local CLI, and what `--apply` moves | `third_party/ANTfrastructure/docs/dependency-updates.md` |
| Python CI lanes and the uv traps | [`docs/python-ci.md`](third_party/ANTfrastructure/docs/python-ci.md) |
| The installable packages: the relocatable bundle, its MSI/zip/deb/AppImage/tar.gz, `packaging/app.json`'s keys, how each is started in CI | [`docs/python-app-bundles.md`](third_party/ANTfrastructure/docs/python-app-bundles.md) |
| The five shell-safety bug classes | `third_party/ANTfrastructure/AGENTS.md` § *Shell safety conventions* |
| Code comments: one line, only the why; API docs short; gated | `third_party/ANTfrastructure/AGENTS.md` § *Comments: one line, only the why* |
| Searching the tree: `rg`, not `grep -r` | `third_party/ANTfrastructure/AGENTS.md` § *Searching the tree: ripgrep (`rg`)* |

The Windows-on-ARM lab host (Snapdragon X) has no Rancher Desktop: rootless `nerdctl`
runs directly inside WSL (`Ubuntu-26.04`), so § 5's `run-in-ci-image.sh` recipe runs from a WSL
shell, where it picks `nerdctl`.

**The eight scripts in the table below are wrappers, not implementations.** Each sources
`scripts/linux/lib/antfrastructure.sh` and calls `antfrastructure_exec` into the
submodule; `renovate-local.sh` calls `antfrastructure_renovate_exec`. Change behaviour
**upstream**: a fix made in the wrapper is a fix the other consumers never get. The other
scripts in `scripts/linux/` hold this repo's own logic (§ 4, § 5).

| Wrapper | Upstream driver (under `third_party/ANTfrastructure/linux/scripts/`) |
| --- | --- |
| `ci_tests.sh` | `02-toolchain/python/ci_tests.sh` |
| `ci_static_analysis.sh` | `02-toolchain/python/ci_static_analysis.sh` |
| `ci_build_docs.sh` | `02-toolchain/python/ci_build_docs.sh` |
| `ci_packaging.sh` | `lib/fetch-data-lock.py` over `resources/models/models.lock`, then `02-toolchain/python/ci_packaging.sh`, then `02-toolchain/python/test-free-threaded-wheel.sh` |
| `run-lint-gates.sh` | `run-lint-gates.sh` (passes this repo's root) |
| `ci-image-ref.sh` | `ci-image-ref.sh` |
| `renovate-local.sh` | `renovate-local.sh` (passes this repo's root) |
| `serve-stack.sh` | `../llm-stack/scripts/serve-stack.sh` (exports the prompts dir; renders from `LLM_BACKENDS` when set) |

What the wrappers keep locally:

- **`ci_packaging.sh`** runs the hub's `fetch-data-lock.py` first, since the packages ship
  the model (§ 4), then the hub driver in a subshell, then the hub's
  `test-free-threaded-wheel.sh` (since 2026-10-12; a local script until then). The
  driver's free-threaded proof creates each cp314t module but never runs its body. The
  second step installs the proved `cp314-cp314t` wheel into a fresh 3.14t venv, with the
  lock's set and the `test` extra, and runs `tests/unit/test_thread_safety.py` against it
  from a directory outside the checkout, under `python -I`. With
  `ORCHESTRANT_REQUIRE_COMPILED=1` the test fails when a module under test came from
  source, or when the GIL is on once every module is imported. The step skips where the
  driver builds no twin. Its knobs are `pyproject.toml`'s
  `[tool.antfrastructure.free-threaded-wheel-tests]`, which the Windows x64 build and the
  `windows-11-arm` stage (`wheel-tests-ft.cmd`) read too; the step itself is the hub's
  (`docs/python-ci.md` § The suite on the installed wheel).
- **`ci_static_analysis.sh`** was a local fork until upstream gated; why, and what moved:
  [`CHANGELOG.md`](CHANGELOG.md) *[Unreleased] > Fixed* and
  [`docs/python-ci.md`](third_party/ANTfrastructure/docs/python-ci.md). What it keeps is
  in § 4.
- **`serve-stack.sh`** keeps the directory of the pinned tools prompt
  (`benchmarks/prompts/`), which the hub's gateway renderer cannot know, and
  `LLM_BACKENDS`, passed on as the registry to render, so the gateway and the lab read one
  file.
- `run-lint-gates.sh`, `ci-image-ref.sh` and `renovate-local.sh` are the same shape over
  three more ANTfrastructure entry points (§ 5). `renovate-entrypoint.yml` checks the
  Renovate wrapper and config in CI without applying upgrades.

Two upstream facts repeated here only because they bite before you reach a doc:

- Every ANTfrastructure PowerShell module declares `#requires -Version 7.0`, so the
  hub's build driver and `Build-WindowsArm64.ps1` do too — launch with `pwsh`, never
  `powershell`. Under 5.1 it fails as an opaque `Import-Module` error.
- Composite actions resolve at `@develop`, so a ANTfrastructure change a workflow
  depends on must be pushed **before** the consumer change.

**This repo's glue** (deliberately thin):

- `setup.py` delegates wheel rewriting to `build_support/kataglyphis_wheel.py`, the
  `python-wheel-rewrite` shared asset. Change its canonical copy under the hub's
  `shared/python/`, then refresh this copy. Keep it in the sdist: isolated source builds
  must not import the hub or require a populated submodule.

- `scripts/windows/Resolve-BuildModule.ps1` and `scripts/linux/lib/antfrastructure.sh`
  (its bash twin) cannot live upstream, because they are what *find* the submodule. Both
  are copies of the hub's templates, compared byte for byte below their header: re-copy
  them after an upstream change, never edit them here
  ([the hub's `shared/config/README.md`](third_party/ANTfrastructure/shared/config/README.md#the-template-trees-are-owners-too)).
- There are no local PowerShell modules and, since 2026-10-19, no local x64 build script:
  `python-ci-windows.yml` runs the hub's `windows/scripts/python/Invoke-PythonCiBuild.ps1`,
  which takes this repo's values from `scripts/windows/python-ci.psd1`
  ([`python-ci.md` § *The Windows build driver*](third_party/ANTfrastructure/docs/python-ci.md#the-windows-build-driver)).
  `Build-WindowsArm64.ps1` imports the one hub module it calls, `WindowsPythonWheel.Common`;
  `Stage-Arm64Tests.ps1` adds `WindowsPythonApp.Common` for the free-threaded site and calls
  `Initialize-PythonAppDirectory -Empty` before staging, so stale output and allocation errors
  cannot hide in the test artifact. The requested Windows x64 lane runs the hub's shared
  stage-directory Pester fixture. Both Windows build lanes check out direct
  submodules only to avoid the ANTfrastructure/DocumANTation recursion.

## 3. Critical invariant: submodule pins

Builds are only supported against the **recorded submodule gitlink**, the commit CI builds
green; `git submodule update --checkout --recursive` restores it. If a drifted submodule
is what you actually want, update the gitlink **and** fix the fallout in the same change.
Drift is guarded by ANTfrastructure's shared Pester suite, run from
[`.github/workflows/submodule-pins.yml`](.github/workflows/submodule-pins.yml)
after any pin bump.

What crosses the pin, each with its gate:

- **The `ruff` version** (`.pre-commit-config.yaml`, `pyproject.toml` and `uv.lock` with
  it) and, since 2026-09-29, torch, torchvision and onnxruntime-genai (§ 4): the lint
  aggregator's consumer-pins gate compares them against `versions.env`.
- **The tools prompt** (`benchmarks/prompts/tool-disambiguation.md`, CRLF, `-text` in
  `.gitattributes`): the hub registry's `serving.gateway.prompts` pins its raw-byte
  sha256, held equal to the P8.1 reports by `tests/unit/benchmark/test_serving_evidence.py`.
- **What `orchestrant/benchmark/gateway.py` reads from the gateway** (the lane behind
  each alias, the `X-Gw-Lane`/`X-Gw-Rerouted` headers, the `/gateway/info` keys and
  registry sha): held to the hub's renderer and plugin by
  `tests/unit/benchmark/test_bench_gateway.py` (`TestAgreesWithTheHub`).
- **The CI image tag**: the lint aggregator's CI image ref gate holds every workflow
  literal to it.
- **The hub's `backends.json`**, which the lab reads: a bump can move what a `--backend`
  name measures (§ 4).

The opposite move, for local work on the newest code, is
`bash third_party/ANTfrastructure/linux/scripts/git-sync-branches.sh` (`--dry-run`
first): [`adopting-in-a-new-project.md` § *Putting every checkout on its branch*](third_party/ANTfrastructure/docs/adopting-in-a-new-project.md#putting-every-checkout-on-its-branch).

## 4. Pitfalls specific to this project

Everything here is false or meaningless in another repo — that is why it is
written out rather than linked.

- **The packages are proven only through `yolo-monitor --self-test`.** CI
  starts every MSI, zip, deb, AppImage and tar.gz with it (`packaging/app.json`'s
  `self_test`), so three things must hold:
  - It must keep printing its JSON report last, between a bare `{` line and a
    bare `}` line, with `"ok": true`. ONNX Runtime prints a notice with braces
    before it.
  - It must keep naming `onnxruntime_module`; that must lie inside the
    package.
  - The model and every other runtime file must be found through
    `ORCHESTRANT_DATA_DIR` / `orchestrant/paths.py`, never relative to a
    checkout.

  The `app` extra's conflicts with every `ml-ai*` extra are load-bearing:
  without them uv reuses the riscv64 git `opencv-python` (4.13) on win32.
- **One owner per fact.** The default model's file name lives only in `models.lock`: code calls
  `orchestrant.paths.default_model_name()`, `packaging/app.json` ships the lock through a `lock`
  data row, and scripts read its rows. The COCO names live only in the synced
  `orchestrant/yolo/core/coco-classes.txt`; edit them in the hub's `shared/config/coco-classes.txt`.
- **The model is fetched, never tracked** (2026-10-17). The default is ModelANT's
  DEIM-D-FINE-N (Apache-2.0); why it replaced Ultralytics YOLO26:
  [`resources/models/README.md`](resources/models/README.md). `resources/models/models.lock` pins the `.onnx`, its LICENSE and its NOTICE in
  OxidANT's format and entries, and the hub's `linux/scripts/lib/fetch-data-lock.py` is the
  only way in (2026-10-19; `scripts/fetch_models.py` and its unit test until then, which the
  hub's `tests/test-fetch-data-lock.sh` replaces). A checkout has no model until it runs, so
  every packaging entry point runs it first: `ci_packaging.sh`, the hub's Windows driver
  (`DataLocks` in `scripts/windows/python-ci.psd1`) and `Build-WindowsArm64.ps1`, the
  Windows two with the interpreter `Find-UvPython` resolves.
  `packaging/app.json` ships all three files, since Apache-2.0 asks for the NOTICE to
  travel with the model. Both Linux clean-host jobs check the original locked texts in the
  actual DEB, tar and AppImage with `scripts/linux/check-package-licenses.sh`.
  The Windows lanes also prove both originals in their built ZIP, MSI and MSIX using
  `scripts/windows/Test-PackageLicenses.ps1` and the hub's MSI file mapping.
- **`packaging/THIRD-PARTY-NOTICES.txt` is generated from built packages, never edited.**
  Every package ships it at its root (issue #21). The same package checks fail when a built
  tar or zip carries a distribution, license text or native binary the notice does not list, so
  a lock bump, a new hub image or a new native library turns them red until it is regenerated
  from that round's four package artifacts (`linux-x86_64`/`linux-aarch64` tar.gz,
  `windows-x64`/`windows-arm64` zip):
  `python scripts/third_party_notices.py generate <the four packages>`. A native binary no
  row of `packaging/third-party-native.toml` covers stops generation; add its component there
  with license and source. A wheel without its own license text gets the upstream text in
  `packaging/licenses/`, a `python_text` row and an `app.json` data entry. The checks also
  prove the logo on the shipped bytes: the DEB and AppImage icons, and each Windows launcher's
  icon resource.
  A new model goes into ModelANT, and only the lock moves here.
- **The model's metadata picks the preprocessing.** `kataglyphis.preprocess=stretch`
  (ModelANT's models) is a plain resize with one scale per axis
  (`wants_stretch`, `DecodeConfig.scale` as an (x, y) pair); every other model
  keeps the letterbox, so a YOLO export passed with `--model` still decodes.
- **The model's metadata names the output layout, once.** `kataglyphis.output` is read when the
  session opens (`output_layout`, then `DecodeConfig.layout`); an unknown value stops the start.
  `orchestrant/yolo/core/layout.py` holds the three names, the ones AccelerANTgine's
  `layout_from_metadata` maps, with one decode per name that reads columns by position.
  `xyxy_score_class` rows get no overlap suppression, the two raw layouts keep it. Only a model
  without the key reaches the guessing decoder (`_decode_guessed`); keep value checks out of the
  named path.
- **Preprocessing follows ModelANT's inference-v1 contract.** Nearest-pixel sampling and a
  letterbox content size rounded half up (`int(x + 0.5)`, never `round()` or truncation).
  `tests/unit/detector/` replays all four cases, and the contract's nine decode cases through
  `postprocess` (raw rows in, detections out, in row order), and matches the two-cats golden on CPU with the
  model required on CI (`ORCHESTRANT_REQUIRE_MODEL=1`); move the contract pin only in
  `scripts/linux/ai-regression.lock`, and re-record the golden only for a deliberate change
  ([`docs/source/overview.md` § The model](docs/source/overview.md#the-model)).
- **MIGraphX is a plugin module, not a provider in ONNX Runtime's list**
  ([`docs/source/getting-started.md` § AMD's MIGraphX plugin](docs/source/getting-started.md#amds-migraphx-plugin)).
  Its path and registration policy is the hub's exact `orchestrant/ort_plugin_eps.py`
  (`ort-plugin-registration-python`); never edit that copy, change the hub. `orchestrant/yolo/plugin_ep.py`
  adapts it and takes the loaded `onnxruntime` as an argument. The module is
  `$ORT_AMDGPU_EP_ROOT/lib/libmigraphx-ep.so` when the variable is not empty (every image but the rocm one
  sets it to nothing), never a fallback; else it is in `onnxruntime/capi/`. It is registered once per process
  under `MIGraphX`, a registration another library made is used, and it is never unregistered. The session gets one device with `device_id` only, on new session options, without
  `providers=` (they would replace the device) and with `enable_fallback=False`. `--self-test` must
  keep reporting `registered_plugin_eps`: the hub's AMD bundle gate reads it. The `amd.*` recipes in
  `scripts/linux/tests/package-license-mutations.json` hold these rules by their source lines: a new
  branch gets a test and a recipe. The module's licence
  texts are tracked as `packaging/native-licenses/onnxruntime-ep-amdgpu-*` at the hub's
  `ORT_AMDGPU_EP_*` pins; `tests/unit/test_third_party_notices.py` fails when a pin moves.
- **ORT threads come from `--threads` or `--config`.** `[onnxruntime] intra_op_threads` in a
  TOML file, overridden by `--threads`; `create_session(..., intra_op_threads=)` sets
  `SessionOptions.intra_op_num_threads`, and 0 keeps ORT's default.
- **`PACKAGE_NAME` must be exported explicitly.** The upstream drivers default it from
  the distribution name, `OrchestrANT`, which is not an importable module, so
  `ci_tests.sh` and `ci_static_analysis.sh` export `PACKAGE_NAME=orchestrant` before
  delegating. Without it, coverage and the analysis target silently point at a directory
  that does not exist.
- **A static-analysis finding fails CI, on both lanes**; the aggregation is upstream's
  ([`docs/python-ci.md`](third_party/ANTfrastructure/docs/python-ci.md) and the drivers
  it names). What is local lives in `scripts/linux/ci_static_analysis.sh`: the
  `PACKAGE_NAME` export (above), `UV_PROJECT_ENVIRONMENT` pointed at the venv the driver
  creates but never activates (with `UV_NO_SYNC=1`), `STATIC_ANALYSIS_EXTRA_PATHS` and
  `BANDIT_EXCLUDES`, kept equal to `ExtraPaths` and `BanditExcludes` in
  `scripts/windows/python-ci.psd1`.
  It no longer clears `VIRTUAL_ENV`: the family image stopped exporting
  `VIRTUAL_ENV=/opt/venv` and `UV_PYTHON` with hub CON18 (`:latest` of 2026-09-29).
- **`WORKSPACE_ROOT` is pinned by `antfrastructure_exec`; a wrapper that stops going
  through it loses the export silently.** `ci_static_analysis.sh` needs the root before
  that call, so it falls back to `KATAGLYPHIS_REPO_ROOT`; see
  [`shared/linux/templates/README.md`](third_party/ANTfrastructure/shared/linux/templates/README.md).
- **The torch backend is an extra, and the choice is yours.**
  `uv sync --extra pytorch-cpu` (default), `--extra pytorch-cu130` (CUDA 13.0,
  Linux/Windows wheels only, hence the darwin exclusion), `--extra pytorch-rocm10`, or
  `--extra pytorch-custom` with `--find-links` pointing at your own wheelhouse.
  - Pinned at `torch==2.14.1` / `torchvision==0.29.1` across all of them, equal to the
    hub's `PYTORCH_VERSION` / `TORCHVISION_VERSION`: its image force-installs those over
    this lock, and the lint aggregator's consumer-pins gate fails when they differ, so a
    torch bump starts in `versions.env`.
  - `pytorch-rocm10` is for ROCm 10 systems but takes pytorch.org's `rocm7.14` wheel
    line, as the hub's Linux ROCm image does, because no published torch 2.14 wheel is
    built against ROCm 10 (the hub's Windows rocm image compiles its own since
    2026-09-29). That wheel pulls `rocm[device-all,libraries]`, whose packages the extra
    lists only so `[tool.uv.sources]` can route them (uv ignores sources on transitive
    dependencies). It was `pytorch-rocm71` up to v0.0.28.
- **The hub's images build this repo's `develop`.** Since 2026-09-29 the hub's `APP_REF`
  is `develop`, resolved to its current commit when an image build starts. A push here is
  what the next image contains, with no release tag in between, so a fix the image build
  needs goes to `develop` directly. The image's `org.opencontainers.image.version` label
  names the commit it was built from.
- **riscv64 is in the lock since 2026-10-02.** `[tool.uv] environments` names it as a
  real environment, and every non-riscv64 row also says `platform_machine != 'riscv64'`:
  without that the riscv64 row forks win32/darwin into impossible riscv64 cross-products
  and `uv lock` fails on `onnxruntime-directml` (no cp314 wheel). torch/torchvision
  resolve through the `pytorch-cpu`/`pytorch-cu130`/`pytorch-rocm10` git sources;
  `pytorch-custom` stays **empty** on riscv64 on purpose (a git source would shadow a
  local wheel, and no PyPI wheel exists). `uv sync` does not resolve fresh for an
  uncovered platform, as was once claimed: with uv 0.12.17 every mode (`--locked`,
  `--frozen`, plain) errors on the lock's environment check.
- **The registry's lane models are the served models.** The `model` of `geniex-npu`,
  `geniex-gpu` and `geniex-cpu-9b` in the hub's `backends.json` is what `--backend`
  measures and what the gateway pins for its lanes, and a gitlink bump can move one.
  Compare by the `model` a report recorded, not by the backend name. Change a lane's model
  in the hub's `linux/llm-stack/backends.json`, never here: push it there, then bump the gitlink (§ 3).
  - `Start-GeniexServers.ps1` warms each lane by compute name: `geniex-npu`'s and
    `geniex-gpu`'s models, but `geniex-cpu`'s 4B on the CPU lane, so the gateway's
    `agent` lane (`geniex-cpu-9b`) needs
    `-Models @{cpu='empero-ai/Qwen3.8-9B-Distill-GGUF:Q4_K_M'}`, as
    `benchmarks/README.md` § *Through the gateway* passes.
  - Since 2026-09-25 `geniex-gpu` serves `unsloth/Qwen3-4B-Instruct-2507-GGUF:Q4_0`
    (the gateway's `chat-long` lane); earlier reports under that name measured the base
    `Qwen3-4B-GGUF`. `geniex-cpu` keeps the 4B; the 9B distill is `geniex-cpu-9b`.
- **Hold serving during a lab campaign.** The gateway forwards any keyed client (`webui`,
  `agent`, `lab`) to the very lanes a direct-lane campaign measures: one request from it
  is load no report names, and it breaks the repeat spacer (GenieX answers an identical
  follow-up along a cache path). P1 has no `hold`/`release` yet (P2/P3), so
  `bash scripts/linux/serve-stack.sh down` before a direct campaign and `up` after it.
- **The gateway re-encodes bodies: `lab-raw-*` is not byte-transparent.** What APISIX
  changes on the way through, and why that can change the tokens:
  [`benchmarks/README.md`](benchmarks/README.md#through-the-gateway-lab--backends). A
  transparency comparison sends its direct baseline with sorted keys, or first shows key
  order does not matter.
- **Every module is compiled, and the cp314t build runs it with the GIL off.**
  `setup.py` cythonizes each `.py` under `orchestrant/` with
  `freethreading_compatible=True`, so module-level mutable state is shared across threads
  without a GIL. A process-wide tally, a lazy singleton or a check-then-act on a queue
  needs a lock or an atomic operation. The ones the 2026-10-11 audit found are fixed and
  driven from eight threads by `tests/unit/test_thread_safety.py`: `gateway._SERVED`,
  `openai_api.gpu_probe()`, the GStreamer reader's frame buffer, queue and `process`,
  the `LatestSlot` behind `FrameCapture`'s and the Flet viewer's frames (pure Python, so the
  free-threaded leg drives it; the two classes' own tests need cv2 and Flet), `log_buffer_lines` and
  the Flet viewer's trend history; `plugin_ep`'s registration record is driven there too. Extend that file when you add such state. The 3.14t test leg runs it against the source, and `ci_packaging.sh`'s wheel
  step against the wheel (§ 2).
- **Every test must also pass on the compiled wheel**: `windows-11-arm`'s free-threaded leg
  runs the whole suite on it (§ 5). There a module's `__file__` is its `.pyd` (read the `.py`
  beside it), `inspect` finds no source, and a `None` in `sys.modules` imports as `None`,
  because Cython's `import` returns the entry; make a wheel absent with a finder that raises,
  as `tests/unit/test_smoke_checks.py` does.
- **Flet code under `orchestrant/` is compiled with `binding: False`.** Flet cannot read a
  compiled handler's signature, so it passes the event: every handler takes one argument.
  Flet's `run_task` asks for a coroutine function, which a compiled `async def` may not
  pass, so the viewer draws from a `page.run_thread` pump that hands
  Flet's own coroutines to `page.loop` (`asyncio.run_coroutine_threadsafe`).
- **The packages have no Flet.** They ship the `app` extra, so `yolo-monitor --ui auto`
  falls back to OpenCV's window there until the hub bundles a Flet desktop client
  offline; `flet_desktop` would otherwise fetch one from GitHub on first start.
- **A Cython build leaves its C files next to the Python.** After `setup.py` cythonizes,
  each `.py` under `orchestrant/` has its `.c` beside it; `.gitignore` keeps them out of git.
  Tooling that globs the package directory must not treat them as source.
- **`pythonpath = ["."]` in `pyproject.toml` is load-bearing.** The `pytest`
  console script does not put the repo root on `sys.path`, and a
  `tests/__init__.py` would clash with `benchmarks/tests` as the `tests` package.
- **A comment edit in a lab tool changes `tool_sha256`.** `tool_fingerprint`
  hashes the raw source, so reports taken before and after the edit compare as
  different tool versions.
- **GPU monitoring is two vendors with different mechanisms.**
  `orchestrant/monitoring/gpu.py` is a facade over NVML (NVIDIA, the `nvidia-ml-py`
  extra) and `gpu_amd.py` (ADL on Windows, amdgpu sysfs on Linux). On Windows the probe
  reads the ADL PMLog sensors (`ADL2_New_QueryPMLogData_Get`); the legacy Overdrive5 calls
  that `pyadl` wraps return `ADL_ERR` on RDNA-era cards (verified on an RX 9070 XT), so
  there is no `pyadl` dependency. AMD adapters are ordered by dedicated VRAM, largest
  first, so `gpu_index=0` is the discrete GPU on an APU+dGPU host.
- **The lab's candidate sandbox shares uid 1001 with the GitHub runner.** RLIMIT_NPROC is
  checked against every task of the UID, and in CI the runner agent is uid 1001 too,
  outside the container's `/proc`. So `bench_coding._nproc_ceiling` takes the kernel's
  count (a thread-start probe), never a `/proc` census alone: under qemu-user every
  candidate's start creates a QEMU thread, and a census ceiling killed them all with
  `qemu_thread_create: Resource temporarily unavailable` (riscv64 run 37520541295). How
  the address-space ceiling survives qemu-user: the sandbox note in
  [`benchmarks/README.md`](benchmarks/README.md#which-model-writes-code-that-actually-runs-bench_codingpy).
- **A nested `python -m pytest` in `benchmarks/tests` loads no plugins.** The suite's
  conftest sets `PYTEST_DISABLE_PLUGIN_AUTOLOAD` for its subprocesses: this venv's
  plugins cost 49 of each nested run's 60 s under QEMU. A nested run that needs one names
  it with `-p`.
- **The viewer's Flet is pinned exactly, in three places.** The `frontend` extra,
  `uv.lock` and `benchmarks.yml`'s viewer job; `tests/unit/frontend/test_viewer_job.py`
  fails when the job's pin is not the lock's. The desktop client Flet downloads is the
  pinned release's, so a bump moves all three together. `flet-web` before 1.0.5 passes
  `openapi_prefix`, which FastAPI 0.145 removed (flet-dev/flet#6984); `test_view.py` builds
  `flet-web`'s app, so a Flet or FastAPI move that breaks `--web` fails there first.
- **`flet-web` is left out on Windows, on purpose.** Its `platform_machine != "ARM64"`
  marker makes uv resolve Windows ARM64 on its own, and there the CUDA and DirectML extras
  have no wheels: their markers exclude `arm64` and `aarch64`, not Windows' `ARM64`. Taking
  it in means giving those extras that exclusion first.

## 5. Build, run, test

**Security audit lane.** `.github/workflows/security-audit.yml` calls the hub's reusable `security-audit.yml` on push, pull request, Mondays and dispatch. It scans `uv.lock` with the hub-pinned osv-scanner, records `cargo_security_checks.sh` for each `Cargo.lock`, fails a push or PR that adds a HIGH or CRITICAL advisory absent from the base commit, lists every finding on the weekly and dispatched runs, and uploads `security-audit.json`. Locally: `bash third_party/ANTfrastructure/linux/scripts/security-audit.sh`. The lint gates enforce the hub's `sha-pin` workflow convention (`workflow-conventions: sha-pin`): every third-party `uses:` names a 40-hex commit SHA.

`bash scripts/linux/quality-report.sh` measures this checkout into `logs/code-quality/measurements.json`
and `queue.md`; `--compare <file>` or `--compare previous-develop` grades it (exit 0 ok, 1 regressed,
2 incomplete). `quality-report.toml` declares this repo's lane outputs and metrics: hub
`docs/code-quality-tooling.md` § quality-report. A regressed verdict on develop is fixed or recorded
in `BACKLOG.md` before new feature work. `bash scripts/linux/quality-report.sh --perf-host` runs the
latency commands that toml declares inside `:latest` and grades them against `perf/baseline-<cpu>.json`;
it refuses a dirty tree, a loaded host or a running image chain. It times two-cats p50/p95 at the shipped
thread default and at ORT's default, and SmolLM2-135M time to first token and decode rate; run it as a
`systemd-run --user` unit, and `--update-baseline` rewrites the baseline: hub `docs/fleet-health.md` § perf-host.

Console scripts (`pyproject.toml`): `yolo-monitor`, `orchestrant-smoke`, `orchestrant-bench`,
`orchestrant-chat`, `orchestrant-serve`, `orchestrant-text` and `orchestrant-docs`.

**bench-history keys** (hub action `bench-history`, artifact `bench-history-<key>`, none gated):
`hot-paths-x64-gil` and `hot-paths-x64-free-threaded` (`linux-x64.yml` job `bench-history`, the
`bench/` labels' `p50_ms`/`p95_ms`), and `ai-regression-x64` (`ai-regression.yml`: SmolLM2-135M
request and first-token latency, the two-cats detector run); `quality-report.toml` declares each as a
`benchmark` output, which the hub's fleet-health reads. `ai-regression.yml` runs weekly and on
dispatch in `:latest` through `scripts/linux/ai-regression.sh`; it fails only on an `error` contract
answer, a failed text-generation-v1 replay or a failed two-cats check (`docs/source/language-models.md`
§ The weekly AI regression run).

`package-license-mutations.yml` also proves the `genai.*` and `yolo.*` recipes: each mutates
`orchestrant/genai/` or `orchestrant/yolo/core/` and must fail a fake-engine test
(`tests/unit/genai/test_engine_fake_genai.py`, the server's `FakeEngine`, synthetic detector
outputs). A new branch in those paths gets a test and a recipe (`docs/source/language-models.md` § Tests).
The `bench.*` recipes do the same for the lab's verdict rules (what leaves the denominator, what fails a case,
what counts once, the decode floor, the refused agent, the Wilson interval and the sign test): a new rule that
decides a verdict gets a test and a recipe too.

**Language models** (`docs/source/language-models.md`): `seed`, `json_schema` and `stop` must reach
GenAI; the `genai.*` mutation recipes prove it on a fake GenAI module. Schema tests assert
`json_schema_unsupported` where GenAI lacks llguidance, never skip. `ci_tests.sh` fetches SmolLM2-135M
from `llm.lock` for the exact-id contract test. It also sets `ORCHESTRANT_REQUIRE_GENAI=1` and
`ORCHESTRANT_REQUIRE_MODEL=1`, so a venv without GenAI, ONNX Runtime or OpenCV fails the genai and
detector cases instead of skipping them: run it in the CI image (the `run-in-ci-image.sh` recipe
below). `orchestrant-serve` binds loopback by default; keep its 8-handler bound, 30 s socket timeout
and per-request cancel.

Text from a document, a file name or a detector reaches a model only through `orchestrant/genai/untrusted.py`: never in a
system message, always fenced, its control tokens split. Answers are untrusted output and trigger no action; no fence makes
a model immune (`docs/source/language-models.md` § Documents are data). The document commands open no connection and write
nothing to the tree; a NAS is a path argument, never a host. The tiny model proves plumbing: claim no quality figure from it.
`benchmarks/nas_census.py` stays standard-library-only by loading `orchestrant/documents/extract.py` by path; keep that file free of third-party imports.

The Linux GPU inventory and Windows DirectML candidate workflows accept dispatch and reusable calls; keep hardware profiling default-off and inventory outputs distinct.
Linux and Windows GPU uploads and their package-check and profile consumers use the same run-attempt-specific, validated invocation-scope name, without overwrite; partial matrix failures must not suppress checks for successful candidates.

```bash
uv sync --extra pytorch-cpu          # or pytorch-cu130 / pytorch-rocm10 / pytorch-custom

bash scripts/linux/ci_tests.sh           # pytest + coverage; CI legs fail below 60 % (coverage-min: '60' in linux-x64.yml and linux-arm64.yml)
uv run pytest bench/                     # gates Linux x64; hot-path timings; ORCHESTRANT_BENCH_JSON names the report (default logs/test-results/bench/orchestrant-hot-paths-<gil|free-threaded>.json)
bash scripts/linux/ci_static_analysis.sh # lint + type check (GATING: exits 1 on any finding)
bash scripts/linux/ci_build_docs.sh      # Sphinx
bash scripts/linux/ci_packaging.sh       # wheel + sdist

# The lint gate. The wrapper and .github/workflows/lint-gates.yml are two
# callers of ONE aggregator and must keep saying the same thing: the wrapper
# passes --ratchets unconditionally, the lane passes ratchets: true.
bash scripts/linux/run-lint-gates.sh     # the hub lint aggregator: the gates its header names, plus ratchets and agents drift
bash scripts/linux/tests/test-quality-ratchets.sh  # only the size and complexity ratchets, as the ratchet mutation recipes run them

# The Linux test step by hand in the family CI image; the named volume keeps uv's cache between runs.
bash third_party/ANTfrastructure/linux/scripts/run-in-ci-image.sh . \
  --volume orchestrant-uv-cache:/root/.cache/uv -- bash scripts/linux/ci_tests.sh
bash scripts/linux/ci-image-ref.sh       # [--windows] for the Windows tag

# The lab's gateway: APISIX in front of the GenieX lanes, from WSL (rootless
# nerdctl). Backends and acceptance: benchmarks/README.md § Through the gateway.
bash scripts/linux/serve-stack.sh up     # keys | up | status | reload | down

# Dependency upgrades, never by hand: third_party/ANTfrastructure/docs/dependency-updates.md.
# Commit a new hub gitlink before updating Torch/vision: only the parent-pinned hub pair can approve them.
bash scripts/linux/renovate-local.sh                   # what is behind, every manager the tree has
bash scripts/linux/renovate-local.sh --managers pep621,regex # pyproject pins and tagged Git lookups
bash scripts/linux/renovate-local.sh --apply --dry-run # the plan; --apply writes it

# The git hooks, once per clone from its top level; absolute, so a linked worktree without the hub runs them too.
git config core.hooksPath "$PWD/third_party/ANTfrastructure/shared/linux/templates/git-hooks"
# ruff and ruff-format by hand; the pre-commit framework cannot install beside core.hooksPath (owner, 2026-11-13).
uv pip install pre-commit && pre-commit run --all-files
```

Windows:

```powershell
# Inside :winamd64 (ci-image-ref.sh --windows names it), from the repo root: the hub's driver, as windows-x64.yml runs it.
pwsh -NoProfile -File .\third_party\ANTfrastructure\windows\scripts\python\Invoke-PythonCiBuild.ps1

# Inside :winarm64 (ci-image-ref.sh --windows-arm64 names it): the arm64 bundle, zip, MSI and MSIX into dist\windows-arm64.
pwsh -NoProfile -File .\scripts\windows\Build-WindowsArm64.ps1

# The PowerShell lint gate: the hub's parse + AST-trap + PSScriptAnalyzer
# passes over scripts/windows, with its ruleset consumed by reference. CI runs
# the same gate over the same tree as the `lint-powershell` job of
# .github/workflows/windows-x64.yml; this wrapper is its dev-box twin.
pwsh -NoProfile -File .\scripts\windows\Invoke-Lint.ps1
```

**CI rounds and releases follow the family rule**, ANTfrastructure's
[`branch-and-release-strategy.md`](third_party/ANTfrastructure/docs/branch-and-release-strategy.md)
(here since 2026-10-16). A push or PR runs Linux x64 and the gates; Linux arm64, Linux riscv64,
Windows x64 and Windows arm64 run on request (`[ci arm64]`, `[ci riscv64]`, `[ci windows]`,
`[ci all]`). A push to `main` releases the `VERSION.txt` version with every lane's `packages/`:
`release.yml` calls the hub's `release-publish.yml`, which collects them with its `collect`
options and tags `v<version>` (since 2026-10-19; `gh workflow run release.yml --ref develop -f
dry-run=true` collects and lists them, tags nothing). It replaced the pushed `v*` tags, whose
four lanes each attached their own files, so a red lane still left a release without its packages.

| CI lane | What it runs |
| --- | --- |
| `.github/workflows/linux-x64.yml`, `.github/workflows/linux-arm64.yml` | native x86-64 and arm64, one `arches` row each |
| `.github/workflows/linux-riscv64.yml` | the riscv64 image under QEMU on an amd64 runner, `arches: riscv64`, tests only |
| `.github/workflows/windows-x64.yml` | the container build and, through the `lint-powershell: true` input, the PowerShell gate (parse + AST traps + PSScriptAnalyzer over `scripts/windows`) as a second job that runs even when the build fails; the standalone `powershell-lint.yml` it replaced is gone |
| `.github/workflows/windows-arm64-cross.yml` | "Windows arm64 · cross build + test" (2026-10-01; the badge name moved from "… + run" on 2026-10-02, the day the device pytest came in), below |
| `.github/workflows/powershell-quality.yml` | the hub's PowerShell lint and complexity scan over `scripts/windows` on every push and PR, complexity strict (15 cyclomatic, 5 nesting, 80 lines per function): split a script into named functions, never raise a limit; a dispatch without `strict` only measures |
| `.github/workflows/lint-gates.yml` | the hub lint aggregator: the gates the `third_party/ANTfrastructure/linux/scripts/run-lint-gates.sh` header names, plus `ratchets: true` and `agents-drift: true` |
| `.github/workflows/benchmarks.yml` | the lab's live-ollama contract job and the viewer, in the family image on its pinned X.Y and X.Yt (`benchmarks/ci-image-leg.sh`, owner 2026-10-20); the lab's offline suite, `benchmarks/tests`, is in `testpaths` since 2026-10-06, so every lane runs it |
| `.github/workflows/submodule-pins.yml` | § 3 |
| `.github/workflows/code-quality-report.yml` | `quality-report.sh` on every push and PR; uploads `code-quality-measurements` |
| `.github/workflows/python-static.yml` | the hub's Ruff and ty lane |
| `.github/workflows/python-refactor.yml` | an on-demand refactor preview; uploads a patch and publishes nothing |
| `.github/workflows/quality-ratchet-mutations.yml` | the recipes that prove the size and complexity budgets can fail |
| `.github/workflows/renovate-entrypoint.yml` | checks the Renovate wrapper and config; runs no upgrade |
| `.github/workflows/linux-gpu-inventory.yml`, `.github/workflows/windows-directml.yml` | dispatch-only, unverified GPU and DirectML candidates |

All but the benchmarks lane are pure configuration for ANTfrastructure reusable
workflows; as of 2026-09-15 that includes the lint, pin and PowerShell-lint lanes, whose
jobs used to be inline copies here.

**Windows arm64.** `scripts/windows/Build-WindowsArm64.ps1` cross-builds the arm64 bundle
and its zip, MSI and MSIX in the hub's `:winarm64` image. The `windows-11-arm` job starts
the bundle and the unpacked zip, and runs the whole pytest suite twice: under the bundle's own
arm64 `python.exe`, so the shipped package is what it tests, and under the free-threaded kit's
`python3.Yt.exe` with the cp3XYt wheel:

- `scripts/windows/Stage-Arm64Tests.ps1` stages the tests, `pytest`, `pytest-timeout`, `requests`,
  coverage and the report plugins, offline from the image's wheel store
  `PYTHON_WHEELS` (hub CON67, `:winarm64` since 2026-10-10; PyPI is never asked). They are
  resolved against a `+gil` interpreter: a bare `3.14` can pick a free-threaded build,
  whose cp314t `.pyd` wheels refuse to load in the bundle's plain-3.14 runtime (the hub's
  `uv_python_request` rule).
- The free-threaded leg (`run-pytest-ft.cmd`, CON111, 2026-10-20) gets `site-ft`: the
  cross lane's cp3XYt wheel and the lock's core and `test` set, as x64's free-threaded leg
  syncs them, installed for the target with the image's `python3.Yt` by the hub's
  `Install-PythonCrossSite`. psutil's cp315t wheel, which PyPI lacks, comes from the image's
  `wheels-free-threaded\deps`; pyyaml builds pure. line-profiler (no free-threading declared)
  and py-spy (a Rust binary, sdist only) stay out: no test imports them. The wheel ships no
  `.py`, so the stage copies each compiled module's source beside its `.pyd` for the tool
  fingerprints; the import still takes the `.pyd`, which `ORCHESTRANT_REQUIRE_COMPILED=1` proves.
- It adds a manifest entry for x64's `bench/demo_pytest_benchmark.py`, but no
  `orchestrant` package beside the tests. Static analysis and the Cython wheel stay on x64, and no package
  is installed on the device (hub `docs/python-app-bundles.md` § Packages).
- `test-results-path: results/*` (hub 305a1c92) uploads the device's coverage/junit/html/md
  reports as the `-test-results` artifact. Without it they exist only in the job log,
  since the `-tests` artifact is uploaded before the device runs.

**Workflow names follow the fleet convention**
([`adopting-in-a-new-project.md` § *Workflow file names and display names*](third_party/ANTfrastructure/docs/adopting-in-a-new-project.md#workflow-file-names-and-display-names));
the last file named the old way, `ubuntu-26.04-amd64-arm64.yml`, became `linux-x64.yml` +
`linux-arm64.yml` on 2026-10-01. Every lane file sets a top-level `permissions: contents: read`;
`on-request.yml` and `release.yml` start from `{}` and grant per job; only `release.yml`'s two
calls of `release-publish.yml` get `contents: write`, which GitHub checks against every job of the
called file, its read-only check job included. `.github/actionlint.yaml` only adds the
`ubuntu-26.04` runner labels the pinned actionlint predates; it disables no rule.
`retry-disk-refusal.yml` re-runs one job the hub's `prepare-linux-ci-host` refused for runner disk,
never `On request`, `release.yml` or the GPU inventory lane.

## 6. Docs owned by this repo

**`run-lint-gates.sh --agents-drift` holds this file to the tree**: section 1 names every package and
module, section 5 every workflow and program, the docs build list every page, and `BACKLOG.md` every open
`LAI-P` ID. A finding is fixed by naming the thing, never by an exception.

**Write docs like a developer: short and precise** (owner, 2026-10-19). Say what a thing does,
how to run it and what breaks; no filler, no marketing, no repetition.

- Sphinx sources in `docs/`, published to <https://orchestr-ant-ion.jonasheinle.de/>.
  A new page goes into `docs/source/index.rst`'s toctree. `conf.py` calls the family
  theme's `setup_theme()`, which `docs/Makefile` installs editable from the hub's vendored
  DocumANTation before every build. It is not a uv path source: a checkout without that
  submodule, such as the hub image's clone of this repo, would then fail every
  `uv sync --locked`. The docs build copies
  `README.md` and `CHANGELOG.md` into `docs/source/` first, and `pyproject.toml`'s
  `readme` makes the README the package's long description, so the README links
  with absolute GitHub URLs.
- `README.md` is the short overview the family's README rule asks for
  ([`repository-family.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/repository-family.md#the-readme-rule)).
  Installing, demos, tests and the development setup are
  [`docs/source/getting-started.md`](docs/source/getting-started.md); the package,
  `yolo-monitor`, the model and the extras are
  [`docs/source/overview.md`](docs/source/overview.md).
- `CHANGELOG.md` and `VERSION.txt` — `pyproject.toml` reads the version from
  `VERSION.txt`, so bump it there, not in the TOML.
- Update docs in the same PR as user-facing behaviour changes.
