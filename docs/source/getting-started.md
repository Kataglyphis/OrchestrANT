# Getting started

Two ways in: a ready-made package that carries its own Python, or the `orchestrant` library in
an environment of your own. What the package, the app `orchestrant` and the extras are is
[overview.md](overview.md); how to contribute to any of the family's repositories is
ANTfrastructure's [`repository-family.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/repository-family.md).

## Install a package

**Ready-made packages: no Python needed.** Every lane run builds them as CI artifacts, and every
push to `main` publishes them as the `v<version>` GitHub release once every lane is green
(`release.yml`). Each one carries its own CPython, the locked dependencies,
ONNX Runtime and the detection model with its LICENSE and NOTICE, and CI starts each one once
(`yolo-monitor --self-test`) before it ships. On a bare Ubuntu runner the Linux tarball also runs
`--self-test --self-test-image two_cats.jpg`, whose report then carries what it found (`detected`, the
shape of `tests/unit/detector/two_cats_golden.json`), and the hub's `compare_detector_parity.py` holds it to
that golden:

| Platform | Package | After installing |
|---|---|---|
| Windows x64 / arm64 | `orchestrant-<version>-windows-<x64\|arm64>.msi` | Start menu → OrchestrANT; `orchestrant`, `orchestrant-bench` and `orchestrant-smoke` on `PATH` |
| Windows x64 / arm64 | `orchestrant-<version>-windows-<x64\|arm64>.msix` | trust the `…-test-signing.cer` first (below); then Start menu → OrchestrANT, and the same commands as execution aliases |
| Windows x64 / arm64 | `orchestrant-<version>-windows-<x64\|arm64>.zip` | unzip anywhere, run `orchestrant.exe` |
| Linux x86_64 / arm64 | `orchestrant_<version>_<amd64\|arm64>.deb` | `sudo apt install ./orchestrant_<version>_<arch>.deb`, then `orchestrant` |
| Linux x86_64 / arm64 | `orchestrant-<version>-<x86_64\|aarch64>.AppImage` | `chmod +x`, then run it |
| Linux x86_64 / arm64 | `orchestrant-<version>-linux-<x86_64\|aarch64>.tar.gz` | unpack anywhere, run `bin/orchestrant` |

### Windows DirectML candidate

The on-request Windows x64 DirectML candidate workflow builds ZIP, MSI and MSIX packages
in the NVIDIA and AMD Windows x64 registry images and uploads distinct candidates. Both use
the images' DirectML-capable ONNX Runtime. The build checks that the provider is present
and runs the bundled model explicitly on CPU through the launcher, including when testing
the packaged installers. The bundle report must name only the CPU provider and locate its
runtime and model inside the bundle.
The vendor packages share the same MSI upgrade family and MSIX identity; choose the
candidate for your GPU instead of treating them as side-by-side installations.
Each DirectML package selects its named vendor's physical adapter by default, preferring
the adapter with the most dedicated video memory. If none is found, launch from a terminal
to see the error, or run `yolo-monitor --device cpu` to use CPU. Pass `--gpu N` to choose
a specific adapter, or `--device auto` to use the general automatic fallback behavior.
The finished candidate's ONNX Runtime core, Python extension, DirectML DLL and every
bundled provider DLL must match the same chain wheel and survive packaging byte for byte.
The tracked notice carries both DirectML inventory labels. Regenerate it when an inventory moves; see the
[backlog](https://github.com/Kataglyphis/OrchestrANT/blob/develop/BACKLOG.md).
For the inventory round, dispatch the workflow with `inventory-only` selected. It uploads
separately named ZIPs and an `INVENTORY-ONLY.txt` warning, with no MSI or MSIX and no
claim that the notice is complete. Generate the new notice from the matching CPU and GPU
archives, then rerun the normal candidate and check each vendor's ZIP independently.
Both GPU workflows (this one and the Linux inventory below) run on dispatch or as a reusable
workflow call. A release takes their packages only after a [check on a GPU](#check-a-candidate-on-your-gpu):

- **Uploads** carry the run-attempt number and are never overwritten; each check takes the
  package from its own attempt. Use **Re-run all jobs**: rerunning only failed or downstream
  jobs leaves the attempt without a package, and its checks fail rather than use an older
  upload.
- **`inventory-only`** (Windows, default off): the inventory round above.
- **`gpu-vendor`** (Windows): `all` (default), `amd` or `nvidia`. **`gpu-tuple`** (Linux):
  `all` (default), `nvidia-x64`, `nvidia-arm64` or `amd-x64`.
- **`invocation-scope`**: give each overlapping call in one parent workflow its own scope,
  1–32 lowercase ASCII letters, digits or hyphens, starting with a letter. `default` keeps
  the plain artifact names; any other scope adds a suffix. Two calls with the same scope are
  not isolated. An invalid scope or target fails before an image is pulled.
- **A failed matrix row** does not skip the clean-host or licence checks of the rows that
  passed; a missing upload fails its own checks.

### Linux GPU inventory candidates

The Linux GPU inventory candidates workflow uses the registry's
NVIDIA image for x64 and arm64 and its ROCm image for x64. The builds upload wheels, tests
and packages as `unverified-gpu-*`, for collecting package inventories. The candidate,
`unverified-orchestrant-linux-VENDOR-ARCH`, has the three packages alone. No GPU has run
it yet. The packages need the compatible CUDA/cuDNN or ROCm/MIGraphX runtime and driver on
the host.
The inventory builds test the pinned GIL interpreter and skip free-threaded wheels;
the separate CPU lanes retain their free-threaded checks.
Each candidate passes the licence check of the CPU lanes before its upload: the notice, every
licence text and the logo in all three packages.

### Check a candidate on your GPU

No hosted runner has a GPU, so a release takes a GPU package only after it ran on the owner's.
`.github/gpu-packages.json` names our packages and their checks. ANTfrastructure describes the
[whole way](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/gpu-hand-receipts.md)
from a build to a release:

1. A workflow above builds the packages. Its `clean-host` job installs the same bytes on a runner
   without a GPU and runs the model on the CPU.
2. On a machine with the card, check out the run's commit and check the same run's packages:

   ```bash
   python3 third_party/ANTfrastructure/shared/python/gpu_hand_run.py RUN_ID linux-amd-x64
   ```

   The other variants are `linux-nvidia-x64`, `windows-nvidia-x64` and `windows-amd-x64`. Windows
   starts it with `python`. The command files the receipt of a check that passed.
3. A release waits for the owner's approval. Its `gpu-promote` job then compares both receipts with
   the packages, and without them the release fails.

`scripts/linux/profile-gpu-candidate.sh` checks the tarball, the DEB and the AppImage, each opened
without an install. It needs `dpkg-deb`, space for the extracted packages and the host GPU SDK, but
no FUSE. `scripts/windows/Test-GpuPackage.ps1` checks the ZIP. Both use the package's own launcher,
Python, ONNX Runtime and model, and want two things:

- Model operators run on the GPU's provider, when the command names it and by default. On Windows
  that includes `--device auto`.
- The photo of the two cats gives the CPU's detections, which
  `tests/unit/detector/two_cats_golden.json` holds.

The checks choose the card themselves, so `--device-index` has no effect. Linux takes GPU 0. If that
is another vendor's card, the check fails. Windows takes the vendor's card with the most video
memory. The MSI and the MSIX are not installed there: the clean host does that, and the build
compares the runtime files of all three packages.

Nobody has a Linux arm64 machine with an NVIDIA card. Those packages are built and checked on the
CPU, but no release ships them.

To look into a difference, unpack the ZIP and run `scripts/diagnostics/detector_parity.py --device directml`
with the bundle's `runtime\python.exe`; its [README](https://github.com/Kataglyphis/OrchestrANT/blob/develop/scripts/diagnostics/README.md)
has the capture and comparison steps.

Use `yolo-monitor --self-test --device cpu` to test CPU inference, or choose `cuda`,
`migraphx`, or `directml` to require the corresponding ONNX Runtime provider (`--engine`, the
Rust engine and its extra devices: [overview.md](overview.md#yolo-monitor)). `--gpu 1`
selects a different device index. CUDA needs a compatible NVIDIA driver and CUDA/cuDNN
runtime; MIGraphX needs a compatible AMD driver and ROCm/MIGraphX runtime; DirectML needs
a compatible Windows GPU and driver. MIGraphX is AMD's plugin module
([AMD's MIGraphX plugin](#amds-migraphx-plugin)); it first copies a few bytes to the selected GPU, and
after 30 seconds without an answer `migraphx` fails and `auto` moves on to the next provider.
CUDA first runs one kernel on the selected card. This ONNX Runtime has no kernel for an A100, or
for a card older than an RTX 20xx. There `cuda` fails naming the card, and `auto` moves on, to the CPU in the end.
Provider activation does not prove every model
operator ran on the GPU; use an inference profile to check placement.
For a Linux bundle, run `bin/orchestrant-smoke --ort-profile cuda` or
`bin/orchestrant-smoke --ort-profile migraphx` to require actual GPU node placement;
`--ort-profile cpu` verifies the CPU path without GPU hardware. Add `--gpu 1` to select
another device. The JSON report gives the model, runtime and counts by provider; for
`migraphx` the provider is `MIGraphX` and `plugin_module` is the bundle's module.

The Linux packages carry the image's glibc and the family's own GStreamer, so they start on
Debian 13 and Ubuntu 24.04 too; CI installs and starts them on a bare `ubuntu-26.04` runner. Which
release first did so: `CHANGELOG.md`. On Windows, OpenCV is the build without Media
Foundation, so it also runs on Windows N and Server Core.

The MSIX is signed with a test certificate, not a trusted publisher, so Windows
installs it only after you trust that certificate. From an elevated PowerShell:

```powershell
Import-Certificate -FilePath .\orchestrant-<version>-windows-x64-test-signing.cer -CertStoreLocation Cert:\LocalMachine\TrustedPeople
Add-AppxPackage .\orchestrant-<version>-windows-x64.msix
```

The MSI needs no such step. How the packages are built, and what each CI check proves, is
ANTfrastructure's
[`python-app-bundles.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-app-bundles.md).

### AMD's MIGraphX plugin

Not proven on a card: the tests run the real ONNX Runtime with no module, with a file that is no
library and with another vendor's plugin module under the name `MIGraphX`. The card proof is an open
`BACKLOG.md` entry.

The ROCm image has no MIGraphX provider built into ONNX Runtime. `--device migraphx` loads AMD's plugin module `libmigraphx-ep.so` instead, on Linux only:

- **Where the module is looked for.** `$ORT_AMDGPU_EP_ROOT/lib/libmigraphx-ep.so` when the
  variable is not empty; a root without the module fails, it never falls back. With the variable
  empty, `libmigraphx-ep.so` beside the loaded ONNX Runtime, where the hub's builder
  puts it in an AMD package. The policy is the hub's
  `third_party/ANTfrastructure/shared/python/ort_plugin_eps.py`, which the build copies into the wheel.
- **Registration.** The module is registered once per process under the name `MIGraphX`
  (`orchestrant/yolo/plugin_ep.py`); a registration another library of the process made is used. AMD's module takes that name as its provider name, so the
  session's providers, the self-test report and ONNX Runtime profiles say `MIGraphX`. The device name on the command line stays `migraphx`.
- **Device.** The session gets one device, the one `--gpu` counts to among those the module
  offers, with the option `device_id` and no other: AMD's module fails on an option it does not
  list. The copy to the GPU described above runs before the registration, which calls HIP.
- **When it cannot load.** `--device migraphx` fails and says why: the places searched and the
  variable's value when no module is found, the module and ONNX Runtime's reason when the
  registration fails (AMD's module asks HIP for its devices and fails without a card), or the
  number of devices offered when `--gpu` names none of them. `--device auto` skips MIGraphX
  where no module is on disk, and goes on to the next provider with a warning in the other
  cases. A registered plugin may still claim no operator; only a profile shows placement.
- **The self-test report** names what was registered in `registered_plugin_eps`, which the
  hub's AMD bundle gate requires to hold `MIGraphX`, and the reason for a failed attempt in
  `plugin_ep_errors`. `--device cpu` registers nothing. Without a card the registration fails
  with HIP error 100, measured on the hosted runner. There the hub's gate takes that error in
  place of the name, but only when it names the bundle's own module. The gate runs the
  self-test with `ORT_AMDGPU_EP_ROOT` unset, so the app finds that module and not the image's.
- **Package proofs use the package's module.** `orchestrant-smoke --ort-profile migraphx`
  fails when the module found is outside the bundle, and `scripts/linux/profile-gpu-candidate.sh`
  unsets `ORT_AMDGPU_EP_ROOT`: inside the ROCm image the variable names the image's copy.
- **Licence texts.** Every Linux package carries the texts of the module and of its linked code in
  `licenses/onnxruntime-ep-amdgpu/`; the hub's license catalogue names their sources. The AMD package also has the image's
  own copy, with the commit it was built from, in `image/` below it. The module links ONNX Runtime by its short name, so the
  package holds that library twice, as one build.
- **The hub's profile checker.** `third_party/ANTfrastructure/shared/python/verify_ort_profile.py` expects the provider
  `MIGraphX` for `--device migraphx`; no trace from a card has been checked with it.

## Install the Python library

Three ways to use OrchestrANT as a library:

1. pip, from GitHub:
   ```bash
   pip install OrchestrANT@git+https://github.com/Kataglyphis/OrchestrANT
   ```
   or a tagged version:
   ```bash
   pip install OrchestrANT@git+https://github.com/Kataglyphis/OrchestrANT@v0.0.1
   ```

2. From a clone:
   ```bash
   git clone --recurse-submodules https://github.com/Kataglyphis/OrchestrANT
   pip install .
   ```

   or `pip install -e .` for an editable install, which reflects changes in the clone.

3. **As a submodule of your repository** (not generally recommended: your repo's
   installation then has to install all of OrchestrANT's dependencies itself):
   ```bash
   git submodule add https://github.com/Kataglyphis/OrchestrANT
   ```

The heavy dependencies are extras, chosen at install time: [overview.md § Extras](overview.md#extras).

### The camera in a browser

`yolo-monitor --web` below is this repository's camera page. The Raspberry Pi camera's own live
page is ObservANT's (OxidANT `crates/observant`, packaged by OmniAccelerANT as `omni-observant`),
which also serves it to phones on the network.

## Demos

```bash
python third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py --lock resources/models/models.lock   # once: the model
uv run --extra app python -m orchestrant.yolo.monitor
python scripts/web_fonts.py   # once, for the browser: the emoji fonts
uv run --extra app --extra frontend python -m orchestrant.yolo.monitor --web   # in a browser
uv run python examples/monitoring.py
```

The browser loads no font from Google. `web_fonts.py` fetches them once; without it, emoji are boxes. Chinese and
Japanese characters stay boxes there.

`yolo-monitor` imports OpenCV and ONNX Runtime, which only the `app` extra (or an `ml-ai*`
extra) installs. `uv run --extra app yolo-monitor --self-test` is the check without a camera.

## Development setup

A virtual environment on the pinned CPython, `PYTHON_VERSION` in
`third_party/ANTfrastructure/linux/scripts/01-core/versions.env`; `requires-python` allows `>=3.12`,
but the lanes test the pin alone:

```bash
uv venv --python 3.15    # 3.15t for the free-threaded build
```

`pyproject.toml` asks for uv 0.11.3 or newer (`[tool.uv] required-version`). An older uv stops with
`Required uv version ... does not match the running version` before it reads `uv.lock`. The lanes run
`UV_VERSION` from the same `versions.env`.

On the Windows-on-ARM lab host, `run-in-ci-image.sh` runs from WSL, on rootless `nerdctl`.

The ruff configuration behind `pre-commit run`, the static-analysis gate, binary-only wheels and the tools are shared with
WebDavClient: [ANTfrastructure `python-ci.md` § Working on a Python consumer locally](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-ci.md#working-on-a-python-consumer-locally).

Compiled wheels use `build_support/kataglyphis_wheel.py`, the manifest-checked copy of
ANTfrastructure's shared wheel build. It sets up the compiler and holds the Cython directives.
It also provides the build commands. The wheel loses its sources and signatures, and `RECORD`
is written again. `setup.py` keeps the metadata and module list.
`MANIFEST.in` includes the helper, so an isolated sdist builds without submodules. Edit the helper in
ANTfrastructure, then refresh the copy.

Dependency upgrades go through Renovate, never by hand. Its GitHub App opens the pull requests.
To run it locally:

```bash
bash scripts/linux/renovate-local.sh                           # what is behind, every manager
bash scripts/linux/renovate-local.sh --managers pep621,regex   # pyproject pins and tagged Git lookups
bash scripts/linux/renovate-local.sh --apply --dry-run         # the plan; --apply writes it
```

The copied wrapper initializes an absent pinned hub only for a real `--apply`; a report or
`--apply --dry-run` needs that checkout initialized or an existing hub supplied explicitly.
The driver updates the direct hub gitlink to its remote default branch tip regardless of its
`.gitmodules branch` setting.
For Torch/vision, publish and commit the ANTfrastructure submodule pin first. The shared
Renovate driver then checks all seven riscv64 Git tags against GitHub and moves those URLs,
the wheel pins and `uv.lock` only for the pair accepted by that pinned hub version.

## Tests

The Windows lanes' own tests: [ci.md § The Windows lanes](ci.md#the-windows-lanes).

```bash
# In the CI image, with sccache's disk and S3 levels; ci_tests.sh refuses a host run.
bash scripts/linux/run-in-container.sh bash scripts/linux/ci_tests.sh   # what the Linux lane runs: pytest + coverage
bash scripts/linux/run-in-container.sh uv run pytest tests/unit
```

Each stable Linux test leg (x64 and arm64, GIL and free-threaded) fails below 60 % of package
lines: both workflows pass `coverage-min: '60'` to the hub's lane, and the leg's
`test report check:` line ends in `(minimum 60%)`.

The LLM lab's own suite, `benchmarks/tests`, is in `testpaths` beside `tests`, so
every lane runs it. Its ten harness modules skip on Windows: the candidate sandbox
needs POSIX rlimits, process groups and shell fixtures.

### Hot-path timings

`bench/demo_pytest_benchmark.py` times five hot paths with plain pytest, no plugin:
the detector's letterbox preprocess of a 1280x720 frame, the decode of a YOLOv8-shaped
`(1, 84, 8400)` output, the shipped model's own path (a 1920x1080 frame stretched to its input,
and its `[1, 300, 6]` output decoded by the named layout), and `orchestrant-serve`'s
chat-completions body check (`orchestrant.genai.server.parse_request`). Each runs 3 warm-up and 30 timed calls on
synthetic inputs and asserts its output, so a wrong result fails before a slow one is recorded.
The YOLOv8-shaped decode's time includes its 0.45-IoU overlap suppression (NMS); the
`[1, 300, 6]` rows are one per object and have none.

```bash
bash scripts/linux/run-in-container.sh uv run pytest bench/
bash scripts/linux/run-in-container.sh env ORCHESTRANT_BENCH_JSON=logs/hot-paths.json uv run pytest bench/
```

The report goes to `ORCHESTRANT_BENCH_JSON`, default
`logs/test-results/bench/orchestrant-hot-paths-gil.json` (`-free-threaded.json` on a free-threaded
interpreter), so it rides in each lane's `test-reports-<arch>` artifact,
in the envelope `orchestrant-bench` writes (`benchmark`, `provenance`, `config`, `reports`).
Each `reports` entry has a `label` (`detector_preprocess`, `detector_decode`,
`detector_preprocess_stretch_1080p`, `detector_decode_e2e_300x6`, `serve_request_parse`), `p50_ms`, `p95_ms`, `min_ms`, `mean_ms`, `better: "lower"` and the raw
`results`; these are the keys a bench-history caller declares. Wall time is recorded, never
gated: `linux-x64.yml`'s `bench-history` job compares each flavour's `p50_ms` and `p95_ms` with the
median of up to 20 earlier develop runs (keys `hot-paths-x64-gil`, `hot-paths-x64-free-threaded`)
and only warns. On a free-threaded interpreter without OpenCV the preprocess timing skips, visibly:
OpenCV publishes no free-threaded wheel.

`yolo-monitor` times each frame's stages itself: capture wait, preprocess, inference, decode, draw
and present. Its session summary prints p50 and p95 of each, over the last 10,000 frames.

## Static analysis

```bash
bash scripts/linux/run-in-container.sh bash scripts/linux/ci_static_analysis.sh > "ci_analysis_$(date +%Y%m%d_%H%M%S).log" 2>&1
```

The CI gate on both lanes: `ruff check --no-fix`, `ruff format --check`, `ty`, `bandit`,
`vulture` and `codespell`. It exits `1` on any finding, which the redirect hides
([why](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-ci.md#working-on-a-python-consumer-locally)).

## Binary-only wheels

The shipped wheels compile every module with Cython; inspecting one:
[ANTfrastructure `python-ci.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-ci.md#working-on-a-python-consumer-locally).

**Before an editable install over a Cython build**, delete the files the build generated. They
all sit under `orchestrant/` (`.gitignore`'s `orchestrant/**/*.c`):

```bash
find orchestrant -type f \( -name '*.c' -o -name '*.so' -o -name '*.pyd' \) -delete
```

On Windows:

```powershell
Get-ChildItem -Path orchestrant -Recurse -File | Where-Object { $_.Extension -in '.c', '.so', '.pyd' } | Remove-Item
```
