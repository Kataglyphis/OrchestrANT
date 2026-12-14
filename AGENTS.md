# AGENTS.md

Guidance for coding agents (and new contributors) working in OrchestrANT.

**Reuse before adding Bash or PowerShell code.** Search this repository and every direct
submodule, including `third_party/ANTfrastructure`, for an existing implementation. Call or
extend its canonical owner, passing project-specific values as arguments. For new behavior
needed by multiple consumers, create or extend one shared owner module and call it here.
Keep unique product logic in this repository.

Laid out per the hub's [`AGENTS.md.template`](third_party/ANTfrastructure/shared/templates/README.md):
what would be true in another project is linked in § 2, the rest is written out in § 4.

## 1. What this project is

Four things in one repository, never split, with no code moving between them: the package for AI
workload orchestration, the family's LLM benchmark lab, the template a new Python AI project starts
from, and the Flet viewer for the lab's results ([`overview.md`](docs/source/overview.md)). It is Python, managed with `uv`; `requires-python`
allows ≥ 3.12, but the lanes test only `PYTHON_VERSION` from the hub's `third_party/ANTfrastructure/linux/scripts/01-core/versions.env`.

| Path | What lives there |
| --- | --- |
| `orchestrant/` | The package: `pipeline/`, `yolo/`, `monitoring/`, `smoke/`, `benchmark/`, `genai/` (the GenAI engine behind `orchestrant-chat`, `-serve` and `-text`), `documents/` (`orchestrant-docs`) |
| `orchestrant/yolo/` | `yolo-monitor`: `monitor.py` the entry point, `cli.py` its flags, `startup.py` the model, camera and viewer, `loop.py` the detection loop, `self_test.py` the install check, `orchestrant/yolo/core/detector.py` the one wiring of preprocess, run and decode |
| `orchestrant/benchmark/` | The LLM endpoint runner behind `orchestrant-bench` |
| `orchestrant/engines.py` | What `--engine auto` means in this build, from `find_spec` alone: the CLI imports it, and suites that fake numpy import the CLI |
| `orchestrant/oxidant.py` | `RustDetector` behind the monitor's `Detector`, `RustGenaiEngine` behind `GenaiEngine`. `--engine auto`, the default of `yolo-monitor` and `orchestrant-chat`, is oxidant wherever the build carries the module, else python with `engine_fallback`; `--engine python` keeps ONNX Runtime from Python |
| `native/` | `orchestrant._oxidant`, the PyO3 module over OxidANT's `kataglyphis_py_bridge`, with its own `Cargo.lock`. Wheels build it when the submodule and cargo exist, except the arm64 cross wheel (`setup.py`). An editable sync builds it only with `ORCHESTRANT_OXIDANT=1`, which `scripts/linux/ci_tests.sh` sets with `ORCHESTRANT_REQUIRE_OXIDANT=1` (off riscv64); `0` skips it |
| `tests/` | `unit/`, `integration/` |
| `benchmarks/` | The LLM benchmark lab (`bench_*.py`, `nas_census.py`, prompts, tracked results, `docs/`): [`benchmarks/README.md`](benchmarks/README.md) |
| `frontend/` | The Flet benchmark viewer (the `frontend` extra), `python -m frontend.frontend [--web]` from the root |
| `bench/` | The profiling demos and hot-path timings, not the lab |
| `examples/` | Example scripts (`monitoring.py`), run from [`getting-started.md` § Demos](docs/source/getting-started.md#demos) |
| `scripts/linux/` | Nine thin wrappers over hub drivers ([`docs/source/ci.md`](docs/source/ci.md#the-wrappers)): the four Python CI lanes, `run-in-container.sh`, `run-lint-gates.sh`, `ci-image-ref.sh`, `renovate-local.sh` and `serve-stack.sh`. Beside them this repo's own `ai-regression.sh`, `perf-host.sh`, `check-package-licenses.sh`, `profile-gpu-candidate.sh`, `pre-push-checks.sh` and `quality-report.sh` |
| `scripts/windows/` | `python-ci.psd1` (read by the hub's Windows build driver), `Build-WindowsArm64.ps1`, `Stage-Arm64Tests.ps1`, the `Resolve-BuildModule.ps1` bootstrap, `Invoke-Lint.ps1`, `Initialize-HubScript.ps1` (the dot-sourced prologue; callers set `$ErrorActionPreference = 'Stop'` first) and `scripts/windows/tests/WindowsSuite.Fixture.psm1` |
| `build_support/kataglyphis_wheel.py` | The hub-owned, manifest-checked wheel rewriter; `MANIFEST.in` keeps it in the sdist |
| `resources/models/` | `models.lock` (ModelANT's DEIM-D-FINE-N with its LICENSE and NOTICE) and `llm.lock` (SmolLM2-135M), by SHA-256 and URL: [`resources/models/README.md`](resources/models/README.md) |
| `docs/` | Sphinx documentation |
| `*.allow` at the root | The ratchets' freeze files. A budget only shrinks: retire a row by splitting the code, never by raising its number. `doc-dupes-hub.allow` lists the passages a page must share with a hub page |
| `third_party/ANTfrastructure` | The submodule owning every reusable script, module and doc |
| `third_party/OxidANT` | The Rust engine: its `crates/py_bridge` holds OmniAccelerANT's devices and tasks as plain Rust |

**The distribution name is not the module name.** `pyproject.toml` declares `name = "OrchestrANT"`;
the importable package is `orchestrant`. Anything deriving one from the other is wrong (§ 4).

## 2. What ANTfrastructure owns — links only

**Do not restate these procedures here.** Start at
[`third_party/ANTfrastructure/docs/INDEX.md`](third_party/ANTfrastructure/docs/INDEX.md), which maps
topic → owning document.

| Topic | Where |
| --- | --- |
| Wiring this repo to ANTfrastructure — resolver, actions, libraries | `third_party/ANTfrastructure/docs/adopting-in-a-new-project.md` |
| Linux container builds; local runs with both sccache levels | `third_party/ANTfrastructure/docs/linux-build-basics.md`, [`sccache-standard.md`](third_party/ANTfrastructure/docs/sccache-standard.md) |
| Running Linux containers on a Windows host | `third_party/ANTfrastructure/docs/rancher-desktop-linux-containers.md` |
| The Windows image, its entrypoint and known traps | `third_party/ANTfrastructure/docs/windows-builds.md` |
| Bind mount vs tar-pipe, Dev Drive filter setup, container reuse | `third_party/ANTfrastructure/docs/windows-container-build-performance.md` |
| Which CI lanes run when, `[ci <lane>]` in a commit message, and the release on a push to `main` | [`third_party/ANTfrastructure/docs/branch-and-release-strategy.md`](third_party/ANTfrastructure/docs/branch-and-release-strategy.md), `third_party/ANTfrastructure/docs/ci-build-triggers.md` |
| Dependency upgrades — Renovate as a local CLI, and what `--apply` moves | `third_party/ANTfrastructure/docs/dependency-updates.md` |
| Python CI lanes and the uv traps | [`third_party/ANTfrastructure/docs/python-ci.md`](third_party/ANTfrastructure/docs/python-ci.md) |
| The installable packages, `packaging/app.json`'s keys, how each is started in CI | [`third_party/ANTfrastructure/docs/python-app-bundles.md`](third_party/ANTfrastructure/docs/python-app-bundles.md) |
| The five shell-safety bug classes | `third_party/ANTfrastructure/AGENTS.md` § *Shell safety conventions* |
| Code comments: one line, only the why; API docs short; gated | `third_party/ANTfrastructure/AGENTS.md` § *Comments: one line, only the why* |
| Searching the tree: `rg`, not `grep -r` | `third_party/ANTfrastructure/AGENTS.md` § *Searching the tree: ripgrep (`rg`)* |

- The wrappers in `scripts/linux/` are not implementations: change behaviour upstream, since a fix
  made in a wrapper is one the other consumers never get. What each keeps locally:
  [`docs/source/ci.md` § The wrappers](docs/source/ci.md#the-wrappers).
- Every hub PowerShell module declares `#requires -Version 7.0`, so the hub's build driver and
  `Build-WindowsArm64.ps1` do too: launch with `pwsh`, never `powershell`.
- Composite actions resolve at `@develop`, so a hub change a workflow depends on is pushed **before**
  the consumer change.
- `build_support/kataglyphis_wheel.py` is the hub's `python-wheel-rewrite` asset: change its copy under
  the hub's `shared/python/`, then refresh this one. Keep it in the sdist, since isolated source builds
  must not import the hub or need a populated submodule.
- `scripts/windows/Resolve-BuildModule.ps1` and `scripts/linux/lib/antfrastructure.sh` find the
  submodule, so they cannot live upstream. Both are copies of the hub's templates: re-copy them after an
  upstream change, never edit them here
  ([`third_party/ANTfrastructure/shared/config/README.md`](third_party/ANTfrastructure/shared/config/README.md#the-template-trees-are-owners-too)).
- No local PowerShell modules, no local x64 build script:
  [`python-ci.md` § *The Windows build driver*](third_party/ANTfrastructure/docs/python-ci.md#the-windows-build-driver).
- On the Windows-on-ARM lab host § 5's `run-in-container.sh` runs from WSL, on rootless `nerdctl`.

## 3. Critical invariant: submodule pins

Builds are only supported against the **recorded submodule gitlink**, the commit CI builds green;
`git submodule update --checkout --recursive` restores it. If a drifted submodule is what you want,
update the gitlink **and** fix the fallout in the same change. ANTfrastructure's Pester suite guards
drift from [`.github/workflows/submodule-pins.yml`](.github/workflows/submodule-pins.yml).

What crosses the pin, each with its gate:

- The `ruff` version (`.pre-commit-config.yaml`, `pyproject.toml` and `uv.lock`), torch, torchvision
  and onnxruntime-genai: the consumer-pins gate compares them against `versions.env`.
- The tools prompt (`benchmarks/prompts/tool-disambiguation.md`, CRLF, `-text` in `.gitattributes`):
  the hub registry's `serving.gateway.prompts` pins its raw-byte sha256, held equal to the P8.1 reports
  by `tests/unit/benchmark/test_serving_evidence.py`.
- What `orchestrant/benchmark/gateway.py` reads from the gateway (the lane behind each alias, the
  `X-Gw-Lane`/`X-Gw-Rerouted` headers, the `/gateway/info` keys and registry sha): held to the hub by
  `tests/unit/benchmark/test_bench_gateway.py` (`TestAgreesWithTheHub`).
- The CI image tag: the CI image ref gate holds every workflow literal to it.
- The hub's `backends.json`, which the lab reads: a bump can move what a `--backend` name measures.

For local work on the newest code instead:
`bash third_party/ANTfrastructure/linux/scripts/git-sync-branches.sh` (`--dry-run` first):
[adopting § *Putting every checkout on its branch*](third_party/ANTfrastructure/docs/adopting-in-a-new-project.md#putting-every-checkout-on-its-branch).

## 4. Pitfalls specific to this project

The why and the detail: [`docs/source/development.md`](docs/source/development.md).

- **The packages are proven only through `yolo-monitor --self-test`**, which CI starts every package
  with. It must keep printing its JSON report last, between a bare `{` line and a bare `}` line, with
  `"ok": true`; keep naming `onnxruntime_module`, which must lie inside the package; and find the model
  and every runtime file through `ORCHESTRANT_DATA_DIR` / `orchestrant/paths.py`, never relative to a
  checkout. Keep the `app` extra's conflicts with every `ml-ai*` extra.
- **One owner per fact.** The default model's file name lives only in `models.lock`: code calls
  `orchestrant.paths.default_model_name()`, `packaging/app.json` ships the lock through a `lock` data
  row. The COCO names live only in the synced `orchestrant/yolo/core/coco-classes.txt`; edit them in
  the hub's `third_party/ANTfrastructure/shared/config/coco-classes.txt`.
- The model is fetched, never tracked, only through the hub's `fetch-data-lock.py`, and every
  packaging entry point fetches it first. A new model goes into ModelANT; only the lock moves here.
- **`packaging/THIRD-PARTY-NOTICES.txt` is generated from built packages, never edited**; a native
  binary needs its row in `packaging/third-party-native.toml`
  ([development § Packages](docs/source/development.md#packages-and-their-texts)).
- Preprocessing follows ModelANT's inference-v1 contract and the model's metadata picks it and
  the output layout ([`overview.md` § The model](docs/source/overview.md#the-model)). Move the contract
  pin only in `scripts/linux/ai-regression.lock`; re-record the golden only for a deliberate change.
  Keep value checks out of the named-layout decode path.
- **MIGraphX is a plugin module** ([getting-started § AMD's MIGraphX plugin](docs/source/getting-started.md#amds-migraphx-plugin)).
  Its policy is the hub's exact `orchestrant/ort_plugin_eps.py`: never edit that copy, change the hub.
  `orchestrant/yolo/plugin_ep.py` adapts it with the loaded `onnxruntime` as argument. A non-empty
  `$ORT_AMDGPU_EP_ROOT` never falls back. The module is registered once per process as `MIGraphX` and
  never unregistered; the session gets one device with `device_id` only, on new session options,
  without `providers=` and with `enable_fallback=False`. `--self-test` keeps reporting
  `registered_plugin_eps`. A new branch gets a test and an `amd.*` mutation recipe.
- ORT threads come from `--threads` or `--config` (`[onnxruntime] intra_op_threads`); 0 keeps ORT's default.
- **`PACKAGE_NAME=orchestrant` must be exported explicitly** by `ci_tests.sh` and
  `ci_static_analysis.sh`; without it coverage and analysis silently target a missing directory.
- A static-analysis finding fails CI, on both lanes. Keep `STATIC_ANALYSIS_EXTRA_PATHS` and
  `BANDIT_EXCLUDES` in `ci_static_analysis.sh` equal to `ExtraPaths` and `BanditExcludes` in
  `scripts/windows/python-ci.psd1`.
- `WORKSPACE_ROOT` is pinned by `antfrastructure_exec`; a wrapper that stops going through it loses
  the export silently ([`third_party/ANTfrastructure/shared/linux/templates/README.md`](third_party/ANTfrastructure/shared/linux/templates/README.md)).
- The torch backend is an extra (`pytorch-cpu`, `pytorch-cu134`, `pytorch-rocm10`, `pytorch-custom`),
  pinned equal to the hub's `PYTORCH_VERSION` / `TORCHVISION_VERSION`: a torch bump starts in `versions.env`.
- riscv64 is a `[tool.uv] environments` entry; every other row adds `platform_machine != 'riscv64'`.
  `uv sync` refuses an unlisted platform.
- The hub's images build this repo's `develop`, so a fix the image build needs goes to `develop` directly.
- Change a lab lane's model in the hub's `third_party/ANTfrastructure/linux/llm-stack/backends.json`, never here, and compare
  reports by the `model` they recorded, not the backend name ([development § The lab](docs/source/development.md#the-lab)).
- Hold serving during a lab campaign: `bash scripts/linux/serve-stack.sh down` before a direct
  campaign and `up` after it.
- **The gateway re-encodes bodies: `lab-raw-*` is not byte-transparent
  ([`benchmarks/README.md`](benchmarks/README.md#through-the-gateway-lab--backends)).
- A comment edit in a lab tool changes `tool_sha256`.
- `bench_coding._nproc_ceiling` takes the kernel's count, never a `/proc` census alone: the
  sandbox shares uid 1001 with the runner ([`benchmarks/README.md`](benchmarks/README.md#which-model-writes-code-that-actually-runs-bench_codingpy)).
- A nested `python -m pytest` in `benchmarks/tests` loads no plugins; name one with `-p`.
- Every module is compiled, and the free-threaded build runs it with the GIL off: module-level
  mutable state needs a lock or an atomic operation, and `tests/unit/test_thread_safety.py` gets a case.
- Every test must also pass on the compiled wheel: there `__file__` is the `.pyd` and `inspect`
  finds no source; make a wheel absent with a finder that raises.
- Flet code under `orchestrant/` is compiled with `binding: False`: every handler takes one
  argument, and the viewer draws from a `page.run_thread` pump.
- The packages have no Flet; `--ui auto` falls back to OpenCV's window.
- Tooling that globs `orchestrant/` must not treat the Cython `.c` files as source.
- `pythonpath = ["."]` in `pyproject.toml` is load-bearing; add no `tests/__init__`.
- The viewer's Flet is pinned exactly, in three places (the `frontend` extra, `uv.lock`,
  `benchmarks.yml`'s viewer job); a bump moves all three.
- `flet-web` is left out on Windows, on purpose, until the CUDA and DirectML extras exclude Windows' `ARM64`.
- GPU monitoring is two vendors**: NVML, and ADL PMLog or amdgpu sysfs for AMD (`gpu_amd.py`); no `pyadl`.

## 5. Build, run, test

Prefer local runs: [how](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/consumer-image-contract.md#run-it-locally-first).

Console scripts (`pyproject.toml`): `yolo-monitor`, `orchestrant-smoke`, `orchestrant-bench`,
`orchestrant-chat`, `orchestrant-serve`, `orchestrant-text` and `orchestrant-docs`.

```bash
# In the CI image with both sccache levels (third_party/ANTfrastructure/docs/sccache-standard.md); a host run is refused.
c="bash scripts/linux/run-in-container.sh"
$c bash scripts/linux/ci_tests.sh             # pytest + coverage; CI legs fail below 60 %
$c uv run pytest bench/                       # gates Linux x64; hot-path timings; ORCHESTRANT_BENCH_JSON names the report
$c bash scripts/linux/ci_static_analysis.sh   # lint + type check (GATING: exits 1 on any finding)
$c bash scripts/linux/ci_build_docs.sh        # Sphinx
$c bash scripts/linux/ci_packaging.sh         # wheel + sdist

# The wrapper passes --ratchets unconditionally, lint-gates.yml passes ratchets: true: one aggregator.
$c bash scripts/linux/run-lint-gates.sh       # the hub's gates, plus ratchets and agents drift
$c bash scripts/linux/tests/test-quality-ratchets.sh  # only the size and complexity ratchets
bash scripts/linux/ci-image-ref.sh       # [--windows] for the Windows tag

# The lab's gateway: APISIX in front of the GenieX lanes, from WSL (rootless nerdctl).
bash scripts/linux/serve-stack.sh up     # keys | up | status | reload | down

# Dependency upgrades, never by hand: third_party/ANTfrastructure/docs/dependency-updates.md.
# Commit a new hub gitlink before updating Torch/vision: only the parent-pinned hub pair can approve them.
bash scripts/linux/renovate-local.sh                   # what is behind, every manager the tree has
bash scripts/linux/renovate-local.sh --managers pep621,regex # pyproject pins and tagged Git lookups
bash scripts/linux/renovate-local.sh --apply --dry-run # the plan; --apply writes it

# The git hooks, once per clone from its top level; absolute, so a linked worktree runs them too.
git config core.hooksPath "$PWD/third_party/ANTfrastructure/shared/linux/templates/git-hooks"
# ruff and ruff-format by hand; the pre-commit framework cannot install beside core.hooksPath.
uv pip install pre-commit && pre-commit run --all-files
```

Windows:

```powershell
# Inside :winamd64 (ci-image-ref.sh --windows names it), from the repo root, as windows-x64.yml runs it.
pwsh -NoProfile -File .\third_party\ANTfrastructure\windows\scripts\python\Invoke-PythonCiBuild.ps1
# Inside :winarm64 (ci-image-ref.sh --windows-arm64): the arm64 bundle, zip, MSI and MSIX into dist\windows-arm64.
pwsh -NoProfile -File .\scripts\windows\Build-WindowsArm64.ps1
# The PowerShell lint gate over scripts/windows, the dev-box twin of windows-x64.yml's lint-powershell job.
pwsh -NoProfile -File .\scripts\windows\Invoke-Lint.ps1
```

`bash scripts/linux/quality-report.sh` measures this checkout into `logs/code-quality/`; `--compare <file>`
or `--compare previous-develop` grades it (exit 0 ok, 1 regressed, 2 incomplete). A regressed verdict on
develop is fixed or recorded in `BACKLOG.md` before new feature work. `--perf-host` grades two-cats and
SmolLM2-135M latency against `perf/baseline-<cpu>.json`; it refuses a dirty tree, a loaded host or a
running image chain, so run it as a `systemd-run --user` unit (hub `third_party/ANTfrastructure/docs/fleet-health.md` § perf-host).

**Language models** ([`language-models.md`](docs/source/language-models.md)): `seed`, `json_schema` and
`stop` must reach GenAI. Schema tests assert `json_schema_unsupported` where GenAI lacks llguidance, never
skip. `ci_tests.sh` sets `ORCHESTRANT_REQUIRE_GENAI=1` and `ORCHESTRANT_REQUIRE_MODEL=1`, so run it in the
CI image. `orchestrant-serve` binds loopback by default; keep its 8-handler bound, 30 s socket timeout and
per-request cancel. A new branch in `orchestrant/genai/` or `orchestrant/yolo/core/`, or a new lab verdict
rule, gets a test and a mutation recipe ([`ci.md`](docs/source/ci.md#benchmarks-and-mutation-recipes)).

Text from a document, a file name or a detector reaches a model only through `orchestrant/genai/untrusted.py`:
never in a system message, always fenced, its control tokens split. Answers are untrusted output and trigger
no action. The document commands open no connection and write nothing to the tree; a NAS is a path argument,
never a host. Claim no quality figure from the tiny model. `benchmarks/nas_census.py` stays
standard-library-only by loading `orchestrant/documents/extract.py` by path; keep that file free of
third-party imports.

GPU workflows: profiling stays default-off, uploads are per run attempt and invocation scope and never
overwritten, and a failed matrix row must not skip checks of the rows that passed.

**CI**: a push or PR runs Linux x64 and the gates; the rest run on request (`[ci arm64]`,
`[ci riscv64]`, `[ci windows]`, `[ci all]`); a push to `main` releases `VERSION.txt`'s version.
Lane by lane: [`docs/source/ci.md`](docs/source/ci.md).

| Workflow | What it runs |
| --- | --- |
| `.github/workflows/linux-x64.yml`, `.github/workflows/linux-arm64.yml` | Native x86-64 and arm64 |
| `.github/workflows/linux-riscv64.yml` | The riscv64 image under QEMU, tests only |
| `.github/workflows/windows-x64.yml` | The container build and the PowerShell gate |
| `.github/workflows/windows-arm64-cross.yml` | The arm64 cross build, then `windows-11-arm` runs it |
| `.github/workflows/powershell-quality.yml` | PowerShell complexity, strict (15 cyclomatic, 5 nesting, 80 lines per function): split a script, never raise a limit |
| `.github/workflows/lint-gates.yml` | The hub lint aggregator with ratchets and agents drift |
| `.github/workflows/benchmarks.yml` | The lab's live-ollama contract job and the viewer |
| `.github/workflows/ai-regression.yml` | Weekly: the AI regression run |
| `.github/workflows/package-license-mutations.yml` | The package-licence and code mutation recipes |
| `.github/workflows/quality-ratchet-mutations.yml` | The recipes that prove the size and complexity budgets can fail |
| `.github/workflows/submodule-pins.yml` | § 3 |
| `.github/workflows/code-quality-report.yml` | `quality-report.sh` on every push and PR |
| `.github/workflows/security-audit.yml` | The hub's lockfile audit |
| `.github/workflows/python-static.yml` | The hub's Ruff and ty lane |
| `.github/workflows/python-refactor.yml` | An on-demand refactor preview; publishes nothing |
| `.github/workflows/renovate-entrypoint.yml` | Checks the Renovate wrapper and config; runs no upgrade |
| `.github/workflows/on-request.yml` | Starts the lanes a commit message's `[ci ...]` tokens name |
| `.github/workflows/release.yml` | A push to `main`: every lane, then `v<version>` |
| `.github/workflows/retry-disk-refusal.yml` | Re-runs one job refused for runner disk; never `On request`, `release.yml` or the GPU inventory lane |
| `.github/workflows/linux-gpu-inventory.yml`, `.github/workflows/windows-directml.yml` | Dispatch-only, unverified GPU and DirectML candidates |

## 6. Docs owned by this repo

**`run-lint-gates.sh --agents-drift` holds this file to the tree**: section 1 names every package and
module, section 5 every workflow and program, the docs build list every page, and `BACKLOG.md` every open
`LAI-P` ID. A finding is fixed by naming the thing, never by an exception.

**Write docs like a developer: short and precise** ([the hub's rules](third_party/ANTfrastructure/docs/writing-docs.md)).
State what a thing does, how to run it and what breaks; no filler, no marketing, no repetition.

- Sphinx sources in `docs/`, published to <https://orchestr-ant-ion.jonasheinle.de/>. A new page goes into
  `docs/source/index.rst`'s toctree. `conf.py` calls the family theme's `setup_theme()`, which
  `docs/Makefile` installs editable from the hub's vendored DocumANTation before every build; it is not a
  uv path source, or a checkout without that submodule would fail every `uv sync --locked`. The docs build
  copies `README.md` and `CHANGELOG.md` into `docs/source/`, and `pyproject.toml`'s `readme` makes the
  README the package's long description, so the README links with absolute GitHub URLs.
- `README.md` is the short overview of the [family's README rule](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/repository-family.md#the-readme-rule).
  Installing, demos, tests and the development setup are [`getting-started.md`](docs/source/getting-started.md);
  the package, `yolo-monitor`, the model and the extras are [`overview.md`](docs/source/overview.md); the
  pitfalls' detail is [`development.md`](docs/source/development.md); CI is [`ci.md`](docs/source/ci.md).
- `pyproject.toml` reads the version from `VERSION.txt`, so bump it there, not in the TOML.
- Update docs in the same PR as the behaviour.
