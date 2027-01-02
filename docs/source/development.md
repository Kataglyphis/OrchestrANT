# Development notes

What is true only in this repository, and why. The one-line rules are in
[`AGENTS.md` § 4](https://github.com/Kataglyphis/OrchestrANT/blob/develop/AGENTS.md#4-pitfalls-specific-to-this-project);
this page holds the detail behind them.

## Packages and their texts

CI starts every MSI, MSIX, zip, deb, AppImage and tar.gz with `yolo-monitor --self-test`, named as
`self_test` in `packaging/app.json`. ONNX Runtime prints a notice with braces before the report, so
the report must stay last, between a bare `{` line and a bare `}` line.

A package whose wheel lacks `orchestrant._oxidant` fails that self-test, whichever `--engine` it names (`package_fault` in
`orchestrant/engines.py`). `setup.py` leaves the module out without an error where it finds no
OxidANT or no cargo, and `--engine auto` would then run the slower Python engine. A checkout and a
plain venv are not packages and keep running Python's engine. A package also fails when OxidANT cannot
use ONNX Runtime and falls back to tract; no package is meant to run on tract. The Windows arm64 package is the one
exception, because its cross lane builds no module. `test_thread_safety.py` asks the same of the
free-threaded Windows x64 wheel, which no package holds.

A test sync leaves its compiled module in the tree, and the sdist takes it along. `setup.py` drops
the compiled files of earlier builds from each wheel (`build_support/oxidant_wheel.py`). Only a binary wheel
from the sdist keeps one: the module, if its ABI is the wheel's.

The same file puts the licence texts of the module's Rust crates beside it, in
`orchestrant/_oxidant_licenses`, with the hub's `stage-cargo-licenses.py` and OxidANT's
`third_party/OxidANT/packaging/cargo-license-policy.json`. A crate that has no text fails the build: add its row to OxidANT's
policy. The self-test and `third_party_notices.py check` fail for a package that holds the module without
one of them. The stager runs on Linux and Windows only, so a build from source on macOS warns and goes on
without the texts; a test keeps macOS out of the lanes. `packaging/THIRD-PARTY-NOTICES.txt` does not repeat the crates.

The `app` extra's conflicts with every `ml-ai*` extra are load-bearing. Without them uv reuses the
riscv64 git `opencv-python` (4.13) on win32.

The model is fetched, never tracked. `resources/models/models.lock` pins the `.onnx`, its LICENSE
and its NOTICE in OxidANT's format and entries. The hub's `third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py` is
the only way in. A checkout has no model until it runs, so every packaging entry point runs it
first: `ci_packaging.sh`, the hub's Windows driver (`DataLocks` in `scripts/windows/python-ci.psd1`)
and `Build-WindowsArm64.ps1`. The two Windows ones use the interpreter `Find-UvPython` resolves.
`packaging/app.json` ships all three files, since Apache-2.0 asks for the NOTICE to travel with the
model. A new model goes into ModelANT, and only the lock moves here.

Both Linux clean-host jobs check the original locked texts in the actual DEB, tar and AppImage with
`scripts/linux/check-package-licenses.sh`. The Windows lanes prove both originals in their built
ZIP, MSI and MSIX with `scripts/windows/Test-PackageLicenses.ps1`, in the MSI by installed path.

`packaging/THIRD-PARTY-NOTICES.txt` is generated from built packages, never edited. Every package
ships it at its root. The package checks fail when a built tar or zip carries a distribution,
licence text or native binary the notice does not list. A lock bump, a new hub image or a new native
library therefore turns them red until the notice is generated again. Generate it from that round's
four CPU archives (`linux-x86_64` and `linux-aarch64` tar.gz, `windows-x64` and `windows-arm64` zip)
plus one per GPU variant shipped:

```bash
python scripts/third_party_notices.py generate <those archives>
```

CPU and GPU inventories have separate platform labels, and generation rejects a duplicate label. The
Windows DirectML AMD and NVIDIA builds have distinct labels, so include both and check each ZIP on its own.

The native libraries' licences, sources and texts come from the hub's
[license catalogue](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/native-license-catalogue.md).
`packaging/third-party-native.toml` names each one's `id`, `platforms` and `files`. Every package carries the texts of
all rows for its system, as `licenses/<id>/`. When a hub bump or an edit of the table changes an answer,
`tests/unit/test_third_party_notices.py` fails. Then write the notice anew, without any package:

```bash
python scripts/third_party_notices.py refresh
```

A native binary that no row covers stops generation; add a row with its `id`. A library that the catalogue lacks
gets a full row, with `name`, `license` and `source`.

For code under a GNU or Mozilla license the notice names the source of exactly the shipped version. The catalogue
gives it for its libraries, a full row needs `version` and that version's `source`, and a Python distribution needs a
`python_source` row. The libraries that a wheel brings in its own `<name>.libs` folder need rows too. Rows for GNU
libraries give the hash in the file name, so a new wheel stops generation until its source was looked up.

The recipe can be ahead of the image that the packages come from. A `[[shipped]]` row then names the version and
source of what the image holds, and the text by which the library's file states it. The package check fails once the
file states another version.

A library copied from the image's Ubuntu packages names one
`[component.archive.<arch>]` table per Debian architecture: the .deb's URL (`archive.ubuntu.com` for
amd64, `ports.ubuntu.com` for arm64), its SHA-256 from Ubuntu's signed package index, and the library
inside it. `generate` takes every pinned .deb with `--archive` and compares each bundled library with
the archive of its own package's architecture; another architecture's archive never stands in. A wheel without its own licence text gets the upstream text
in `packaging/licenses/`, a `python_text` row and an `app.json` data entry. The checks also prove the
logo on the shipped bytes: the DEB and AppImage icons, and each Windows launcher's icon resource.

The `amd.*` recipes in `scripts/linux/tests/package-license-mutations.json` hold the plugin rules by
their source lines, so a new branch there gets a test and a recipe. The plugin's search, registration
and device rules: [getting-started § AMD's MIGraphX plugin](getting-started.md#amds-migraphx-plugin).

## The detector

`[onnxruntime] intra_op_threads` in a TOML file sets the ORT threads, and `--threads` overrides it.
`create_session(..., intra_op_threads=)` sets `SessionOptions.intra_op_num_threads`; 0 keeps ORT's
default.

The model's metadata picks the preprocessing and names the output layout:
[overview § The model](overview.md#the-model). `orchestrant/yolo/core/layout.py` holds the three
layout names, one decode per name, reading columns by position. Only a model without the key reaches
the guessing decoder (`_decode_guessed`), so value checks stay out of the named path.

## Static analysis and the wrappers

The upstream drivers default `PACKAGE_NAME` from the distribution name, `OrchestrANT`, which is no
importable module. `ci_tests.sh` and `ci_static_analysis.sh` therefore export
`PACKAGE_NAME=orchestrant` before delegating. Without it, coverage and the analysis target silently
point at a directory that does not exist.

What is local in `scripts/linux/ci_static_analysis.sh`: that export, `UV_PROJECT_ENVIRONMENT` pointed
at the venv the driver creates but never activates (with `UV_NO_SYNC=1`), `STATIC_ANALYSIS_EXTRA_PATHS`
and `BANDIT_EXCLUDES`. The last two stay equal to `ExtraPaths` and `BanditExcludes` in
`scripts/windows/python-ci.psd1`. The script needs the root before `antfrastructure_exec` pins
`WORKSPACE_ROOT`, so it falls back to `KATAGLYPHIS_REPO_ROOT`.

## Torch and the platforms

The torch backend is an extra: `uv sync --extra pytorch-cpu` (the default), `--extra pytorch-cu135`
(CUDA 13.4, Linux and Windows wheels only, hence the darwin exclusion), `--extra pytorch-rocm10`, or
`--extra pytorch-custom` with `--find-links` at your own wheelhouse.

- All of them pin `torch==2.16.0` and `torchvision==0.29.2`, equal to the hub's `PYTORCH_VERSION` and
  `TORCHVISION_VERSION`. The hub's image force-installs those over this lock, and the consumer-pins
  gate fails when they differ, so a torch bump starts in `versions.env`.
- `pytorch-rocm10` is for ROCm 10.2 systems. No index carries a torch wheel built against ROCm 10, so the
  extra has no index: its wheels come from our own build through `--find-links`, as `pytorch-custom` does.
  It lists no ROCm runtime packages: on PyPI, `rocm` and `rocm-sdk-*` hold one 0.1.0 release each and
  `triton-rocm` holds 3.0.0rc1, none of them the ROCm runtime.
- riscv64 is a `[tool.uv] environments` entry. Every other row adds `platform_machine != 'riscv64'`,
  or `uv lock` forks win32 and darwin into riscv64 and fails on `onnxruntime-directml`. Torch comes from
  the git sources there, and `pytorch-custom` is empty there on purpose.

The hub's `APP_REF` is `develop`, resolved to its current commit when an image build starts. A push
here is what the next image contains, with no release tag between. A fix the image build needs goes to
`develop` directly. The image's `org.opencontainers.image.version` label names the commit it was built
from.

## Compiled modules and free threading

`setup.py` cythonizes each `.py` under `orchestrant/` with `freethreading_compatible=True`. Module-level
mutable state is then shared across threads without a GIL. A process-wide tally, a lazy singleton or a
check-then-act on a queue needs a lock or an atomic operation.

`tests/unit/test_thread_safety.py` drives the known cases from eight threads: `gateway._SERVED`,
`openai_api.gpu_probe()`, the GStreamer reader's frame buffer, queue and `process`, the `LatestSlot`
behind the Flet viewer's frames, `log_buffer_lines`, the Flet viewer's trend history and the
registration record of `plugin_ep`. Extend that file when you add such state. The free-threaded test
leg runs it against the source, and the wheel step of `ci_packaging.sh` against the wheel.

Every test must also pass on the compiled wheel, which the free-threaded leg of `windows-11-arm` runs
whole. There a module's `__file__` is its `.pyd`, so read the `.py` beside it, and `inspect` finds no
source. A `None` in `sys.modules` imports as `None`, because Cython's `import` returns the entry. Make a
wheel absent with a finder that raises, as `tests/unit/test_smoke_checks.py` does.

After `setup.py` cythonizes, each `.py` under `orchestrant/` has its `.c` beside it, which `.gitignore`
keeps out of git. Tooling that globs the package directory must not treat them as source. Each build writes
them again (`force=True`): Cython keeps a `.c` by its date alone, so an old one would hide a changed compiler directive.

`pythonpath = ["."]` in `pyproject.toml` is load-bearing. The `pytest` console script does not put the
repo root on `sys.path`, and a `tests/__init__` would clash with `benchmarks/tests` as the `tests`
package.

## Flet

Flet is the frontend of every user interface here, and each one carries [the repository's name and icon](window.md#its-name-and-icon).
OpenCV's window is only the way out where no Flet client exists.

Flet code under `orchestrant/` is compiled with `binding: False`. Flet cannot read a compiled handler's
signature, so it passes the event, and every handler takes one argument. Flet's `run_task` asks for a
coroutine function, which a compiled `async def` may not pass. The viewer therefore draws from a
`page.run_thread` pump that hands Flet's own coroutines to `page.loop`
(`asyncio.run_coroutine_threadsafe`).

The packages for Linux and Windows x64 open the Flet window. `flet_client` in `packaging/app.json` has the
hub build a desktop client into them, and the `app` extra brings Flet itself. Both name the same
platforms, and `tests/unit/test_package_window.py` holds them together. Windows arm64 has no client, so its
package opens OpenCV's window. `yolo-monitor --self-test` names the window as `window` and fails a package
that carries only the client or only Flet.

The app looks like OmniAccelerANT where the client is built with ANThology's
[`anthology_flet`](https://github.com/Kataglyphis/ANThology/tree/develop/packages/anthology_flet). The packages' client is.
Each package build makes it from the submodule `third_party/ANThology`, which `flet_anthology` in `packaging/app.json` names
([how](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-app-flet.md)). To ship a newer ANThology, move
the submodule; no image has to change. The hub holds the client's `pubspec.lock`. If a package's version changed in
ANThology, move `third_party/ANTfrastructure` in the same pull request.
`orchestrant/pipeline/ui/anthology.py` declares those Flutter widgets as Flet controls, and [the window](window.md) is built from them. Any other client, such as the one Flet downloads, would show a red
box for each, so `client_draws_anthology` looks for ANThology's files in the client and keeps the plain window without them.
A default value there must be the one in Dart, because Flet does not send defaults.

Both Flet viewers wear the family's kataglyphis-theme. Their colours are one data file,
`orchestrant/pipeline/ui/kataglyphis-theme.json`, because the benchmark viewer runs without the package's
dependencies and cannot import it. `tests/unit/frontend/test_kataglyphis_theme.py` holds the file to the hub's `brand.css`.
DocumANTation generates the JSON and ANTfrastructure syncs it as `brand-flet-json`; never hand-edit it
([refresh contract](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/shared/config/README.md#dart-and-flet-brand-artifacts)).

The viewer's Flet is pinned exactly in three places: the `frontend` extra, `uv.lock` and the viewer job
of `benchmarks.yml`. `tests/unit/frontend/test_viewer_job.py` fails when the job's pin is not the lock's.
The desktop client Flet downloads is the pinned release's, so a bump moves all three together. `flet-web`
before 1.0.5 passes `openapi_prefix`, which FastAPI 0.145 removed. `test_view.py` builds the app of
`flet-web`, so a Flet or FastAPI move that breaks `--web` fails there first.

`flet-web` is left out on Windows on purpose. Its `platform_machine != "ARM64"` marker makes uv resolve
Windows ARM64 on its own. There the CUDA and DirectML extras have no wheels, since their markers exclude
`arm64` and `aarch64`, not Windows' `ARM64`. Taking it in means giving those extras that exclusion first.

## GPU monitoring

`orchestrant/monitoring/gpu.py` is a facade over NVML (NVIDIA, the `nvidia-ml-py` extra) and
`gpu_amd.py` (ADL on Windows, amdgpu sysfs on Linux). On Windows the probe reads the ADL PMLog sensors
(`ADL2_New_QueryPMLogData_Get`). The legacy Overdrive5 calls that `pyadl` wraps return `ADL_ERR` on
RDNA-era cards, so there is no `pyadl` dependency. AMD adapters are ordered by dedicated VRAM, largest
first, so `gpu_index=0` is the discrete GPU on an APU and dGPU host.

## The lab

The `model` of `geniex-npu`, `geniex-gpu` and `geniex-cpu-9b` in the hub's `backends.json` is what
`--backend` measures and what the gateway pins for its lanes. A gitlink bump can move one, so compare
reports by the `model` they recorded, not by the backend name. Change a lane's model in the hub's
`third_party/ANTfrastructure/linux/llm-stack/backends.json`, never here: push it there, then bump the gitlink.

`Start-GeniexServers.ps1` warms each lane by compute name: the models of `geniex-npu` and `geniex-gpu`,
but the 4B of `geniex-cpu` on the CPU lane. The gateway's `agent` lane (`geniex-cpu-9b`) therefore needs
`-Models @{cpu='empero-ai/Qwen3.8-9B-Distill-GGUF:Q4_K_M'}`, as the benchmarks README's *Through the
gateway* passes. `geniex-gpu` serves `unsloth/Qwen3-4B-Instruct-2507-GGUF:Q4_0`, the gateway's `chat-long`
lane; older reports under that name measured the base `Qwen3-4B-GGUF`. `geniex-cpu` keeps the 4B; the 9B
distill is `geniex-cpu-9b`.

Hold serving during a direct-lane campaign. The gateway forwards any keyed client (`webui`, `agent`, `lab`)
to the very lanes the campaign measures. One request from it is load no report names, and it breaks the
repeat spacer, since GenieX answers an identical follow-up along a cache path. There is no `hold` or
`release` yet, so run `bash scripts/linux/serve-stack.sh down` before a direct campaign and `up` after it.

The gateway re-encodes bodies, so `lab-raw-*` is not byte-transparent. A transparency comparison sends its
direct baseline with sorted keys, or first shows that key order does not matter. What APISIX changes on
the way through is in the benchmarks README.

`tool_fingerprint` hashes the raw source, so a comment edit in a lab tool changes `tool_sha256`. Reports
taken before and after the edit compare as different tool versions.

The lab's candidate sandbox shares uid 1001 with the GitHub runner. RLIMIT_NPROC counts every task of the
UID, and in CI the runner agent is uid 1001 too, outside the container's `/proc`. So
`bench_coding._nproc_ceiling` takes the kernel's count from a thread-start probe, never a `/proc` census
alone. Under qemu-user every candidate's start creates a QEMU thread, and a census ceiling killed them all
with `qemu_thread_create: Resource temporarily unavailable`.

The suite's conftest sets `PYTEST_DISABLE_PLUGIN_AUTOLOAD` for the nested `python -m pytest` runs of
`benchmarks/tests`. This venv's plugins cost 49 of each nested run's 60 s under QEMU. A nested run that
needs a plugin names it with `-p`.
