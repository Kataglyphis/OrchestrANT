# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added (2026-12-29, French, and more shared with OmniAccelerANT)

- The window and the benchmark viewer speak French beside German and English, and the viewer has a language button. The
  legal texts stay German and English ([the languages](docs/source/window.md#its-languages)).
- The profiling page shows how long each step of a picture takes.
- ANThology draws the live picture's boxes, the photo page and the board's panel, and holds the sentences OmniAccelerANT
  says too. The boxes stay sharp at any window size, and their names follow the language.

### Changed (2026-12-29, the app is called OrchestrANT)

- Every window and tab is called OrchestrANT and shows the repository's own icon, the conducting ant: the app, its web
  page and the benchmark viewer. They were "YOLO Monitor" and "LLM Benchmark Viewer" under Flet's icon.
- The command `orchestrant` starts the app, and the menu entry and the AppImage start it too. `yolo-monitor` still works.
- The packages' Flet client carries the name and the icon itself, so a dock or a taskbar shows them as well.

### Added (2026-12-29, the window has OmniAccelerANT's other pages)

- The window detects on photos, chats with a language model, runs an agent with tools, connects an ESP32-S3 board and
  shows the owner's page ([the window](docs/source/window.md)). OxidANT does the work behind the assistant and the board.
- The assistant downloads its models itself and runs them on this device, or talks to a server with the OpenAI format.
  The packages carry the chain's ONNX Runtime GenAI for it and no model.
- The third-party notice names GenAI with everything linked into it, and Microsoft's `D3D12Core.dll` and `DirectML.dll`
  in the Windows package, each with its license text. The wheels' own texts leave these out.
- The agent asks before a tool changes something.

### Added (2026-12-29, the window looks like OmniAccelerANT)

- `yolo-monitor`'s Flet window has OmniAccelerANT's frame, camera page and profiling page, drawn by ANThology's own
  Flutter widgets: search with `Ctrl K`, German and English, light and dark, the legal texts and the open source licences.
- It needs a client built with ANThology. Each package build makes that client itself, from the new submodule
  `third_party/ANThology`, so a change there needs no new image. With any other client the plain window opens as before.

### Changed (2026-12-29, a release is built once)

- `release.yml` with `candidate=true` builds a release on `develop` and keeps its files. `main` then publishes them for
  exactly that commit and builds nothing again ([how](docs/source/ci.md)).

### Added (2026-12-28, the installed app opens its Flet window)

- The packages for Linux and Windows x64 carry Flet 1.2.0 and a desktop client of the same release, so an installed `yolo-monitor` opens
  the Flet viewer and downloads nothing. Windows arm64 keeps OpenCV's window: Flet's client does not exist there yet.
- `yolo-monitor --self-test` reports the window as `window` and fails a package that carries only one half of Flet.
- The `.deb` asks for `libegl1` and `libgles2`, which Flet's client opens by name. The tarball and the AppImage need both
  from the system, as a desktop has them.
- The notice names Flet's client, the Flutter engine and each GTK library that comes with it.
- The README shows the installed app.

### 2026-12-28 — capability-driven quality reports

- The ANTfrastructure pin moves to `7e87d09b3` and the report caller selects `quality-report-mode: auto` for declared
  remote artifacts. Hosted CI needs the compatible hub workflow on `develop` first.

### Fixed (2026-12-27, Berkeley DB only where it is)

- The notice lists Berkeley DB for the AMD package alone. Only the Python that `uv` installs has the module `_dbm`; the
  build image's Python, which every other Linux package carries, lacks it.
- `refresh` keeps a linked library with the packages of its own row.

### 2026-12-27 — The same badges as every repository

- The badges follow the hub's one set: the same names in the same order in every repository, and the rest behind
  `All workflows`. A badge turns red only for a run on the default branch.

### 2026-12-26 — The pins follow the hub: torch 2.16.0, GenAI 0.20.0, Flet 1.2.0

- torch 2.16.0 in every extra and in the riscv64 git source; torchvision stays 0.29.2, its newest release.
- ONNX Runtime 1.32.0, `onnxruntime-genai` and `onnxruntime-genai-cuda` 0.20.0, Flet 1.2.0, protobuf 7.37.1, ruff 0.17.8.
- ANTfrastructure moves to the commit that carries these versions.

### 2026-12-27 — A release page says which file you need

- The page of a release opens with a table of the downloads, as OmniAccelerANT's does.

### Changed (2026-12-26, no second build after a merge)

- A push to `develop` skips its Linux x64 build when the merged pull request was green with exactly the same files. The
  nightly run and a release always build.

### 2026-12-25 — No old compiled file reaches a wheel

- A wheel built in a developer's checkout took any `.pyd` or `.so` that an earlier build had left there. `setup.py` now
  leaves them all out, and the module comes from the build itself. Only a binary wheel from the sdist keeps the module it finds.
- `yolo-monitor --self-test --engine python` fails too in a package without `orchestrant._oxidant`. Before, only
  `--engine auto` noticed.

### 2026-12-25 — The Rust module's lock follows OxidANT

- `native/Cargo.lock` takes tract 0.23.11, windows 0.101 and jiff 1, which OxidANT's newest develop asks for.
  The patched `tract-linalg` has a folder without a version there, so its next update needs no change here.

### 2026-12-25 — A card without a CUDA kernel is named again

- CUDA's plugin leaves the name `cudaErrorNoKernelImageForDevice` out of its error, and `yolo/cuda_probe.py` looked for
  nothing else. So `auto` stayed on such a card instead of taking the CPU. The texts now come from the hub's
  `ort_plugin_eps.lacks_cuda_kernel`.

### 2026-12-25 — GPU packages ship with a receipt from the owner's machine

- A release took every GPU package that started on a runner without a GPU. It now ships one only with two receipts for
  its exact bytes: the clean runner's, and one from the owner's machine, where ANTfrastructure's `gpu_hand_run.py` runs
  the package on the card ([how](docs/source/getting-started.md#check-a-candidate-on-your-gpu)).
- That check also compares the detections in the photo of the two cats with the CPU's. Before, it counted the operators
  on the GPU and nothing else.
- `.github/gpu-packages.json` names the packages and their checks once, and `gpu-receipt.yml` files a receipt. The jobs
  for self-hosted runners are gone, and with them the input `verify-gpu`: no such runner exists.
- The clean Windows host now installs a candidate's MSI and MSIX too, and starts the monitor from each.
- The Linux arm64 NVIDIA packages stay a candidate and leave the release, because there is no such device to check them.
  A release no longer builds them.
- The sources of the FFmpeg in the Windows GPU packages have an upload of their own, so the release still carries them.
- The first job now runs the clean host's commands with stand-ins, and fails when one checks nothing. It also asks whether
  the pinned ANTfrastructure has what we call; the list in `.github/gpu-packages.json` replaces our own checks.
- The NVIDIA check starts OxidANT's engine with `--device cuda`, so OxidANT moves to its newest develop. The older one
  could not use CUDA with the images since November.

### 2026-12-25 — The packages name the source of their GNU and Mozilla code

- The Linux packages list the libraries inside the wheels of opencv-python, numpy and Pillow, which no entry named: FFmpeg
  8.1.1, Qt 5.15.19 and GCC's Fortran runtime among them. The Windows x64 package names the GCC runtime in numpy's OpenBLAS.
- For code under a GNU or Mozilla license `THIRD-PARTY-NOTICES.txt` gives the source of exactly the shipped version,
  tqdm's too. Generation and the package checks fail without it.

### 2026-12-25 — The native libraries' licences come from the hub's catalogue

- `packaging/third-party-native.toml` names 53 of its 54 native components by their `id` in the hub's license catalogue.
  Name, licence, source and texts come from there, so `packaging/native-licenses/` and its provenance page are gone.
- A package now carries the licence texts of every native library that its table lists for its system, in
  `licenses/<id>/`. Before, 39 of the 54 rows only named a web address.
- The notice names each part under another licence. PCRE2, libICE, libSM, libX11 and libXext have a settled licence.
- The notice also lists the libraries that are linked into another one: dav1d, libvpl, x264 and x265 in FFmpeg, and those
  in the Python that `uv` installs on Linux. For Berkeley DB, in its module `_dbm`, it says where the complete source is.
- `python scripts/third_party_notices.py refresh` gives the notice the catalogue's present answers without any package,
  and a test fails until that has run.

### 2026-12-25 — The Windows checks read `models.lock` through the hub

- `Test-DirectMLRuntime.ps1` and `Test-PackageLicenses.ps1` call ANTfrastructure's `Get-DataLockFile` instead of a reader of
  this repository. The license check now stops when the lock pins the model without its `LICENSE` or its `NOTICE`. Before,
  one of the two was enough.

### 2026-12-25 — The packages carry the notices of the Rust crates

- Every wheel and package with `orchestrant._oxidant` now has the original licence texts of its Rust crates in
  `orchestrant/_oxidant_licenses`, about 190 crates and 2 MB. Before, no package named them.
- A crate without a licence text fails the wheel's build. A package that lacks one of the texts fails its self-test and
  the licence checks.
- A build from source on macOS goes on without the texts and says so. No lane publishes a macOS wheel.

### 2026-12-25 — A wheel holds only libraries that its tag names

- The `py3-none-any` wheel held the x86_64 `orchestrant._oxidant` of the Linux test run, and the x64 cp315t wheel held the
  cp315 one, which it cannot load. `setup.py` now drops both. The cp315 wheel and the packages keep theirs.
- A released Linux cp315t wheel keeps its own Rust engine, because a release tests both Pythons first. The x64 one of a
  push or pull request run has none, as that run tests only the pinned Python.

### 2026-12-25 — The Windows x64 packages carry the Rust engine

- The Windows x64 wheels, also the DirectML ones, are built from the checkout. They came from the sdist, which has neither
  `native/` nor OxidANT, so every Windows x64 package ran the slower Python engine and nothing failed.
- A package without `orchestrant._oxidant`, or with one that does not load, now fails `yolo-monitor --self-test`. A
  checkout still runs Python's engine, and so does the Windows arm64 package, whose cross lane builds no module.
- A package whose Rust engine cannot use ONNX Runtime and falls back to tract fails its self-test, too.
- The monitor's start log says why Python's engine runs. Before, only the self-test did.

### 2026-12-25 — docutils and sqlparse leave their open advisories behind

- The lock takes docutils 0.23.2, sqlparse 0.6.1, Sphinx 9.2.0 and myst-parser 5.2.1.
- The `docs` extra needs Python 3.13 or newer, because Sphinx for 3.12 still holds the older docutils. The package itself
  runs on 3.12 as before.

### 2026-12-25 — The benchmark's load comes from the hub

- `quality-report.sh --perf-host` takes the prompt, the reply's length and the run counts from ANTfrastructure's
  `perf-host.json`. The detector takes 30 timed captures, as in the other repositories, instead of 40.
- Both files in `perf/` hold 40 captures. They have to be recorded again on their hosts, a Ryzen 9 and a Cortex-A76.

### 2026-12-25 — A new MSI replaces an installed one of the same version

- The MSI comes from ANTfrastructure's one WiX source. Before, a second build of one version stayed installed beside the
  first. An older version is replaced as before.
- Both Windows lanes install the MSI of the latest release first, and the new one must replace it.

### 2026-12-25 — The CPU count, the card choice and the Ruff settings come from the hub

- `orchestrant/cpus.py` and `orchestrant/smoke/directml.py` use the hub's `usable_cpus` and `dxgi_adapters`, which
  `setup.py` copies into the wheel. The hub's own suites test both rules, so the doubled tests are gone here.
- A `cpu.max` text that is no number sets no limit. It ended the detector and the describe engine with an error before.
- `pyproject.toml` extends the hub's `ruff-base.toml` and keeps only what is this repository's own. No rule changes.
- The flags of the lint gates stand once, in the `[lint-gates]` table of `quality-report.toml`.
- The licence jobs of the Windows workflows install the Python that `versions.env` pins. Both GPU workflows get the
  image's name from `ci-image-ref.sh --repository`.
- `.github/readme-badges.json` drops six labels that are the hub's defaults.

### 2026-12-25 — The arm64 test stage carries the hub's notice helpers

- `Stage-Arm64Tests.ps1` copies the hub's `third_party_notices_core.py`. The notice script imports it since 22 December,
  and every unit test loads that script, so the next arm64 cross run would have stopped before its first test.

### 2026-12-25 — The docs say that the Renovate app runs here

- `.github/renovate.json` said the app is installed nowhere, and `docs/source/getting-started.md` named only the local
  CLI. The app opens this repository's upgrade pull requests.

### 2026-12-25 — The actionlint config and the sponsor file have one shared copy

- `.github/actionlint.yaml` is gone. The hub's linter uses its own file where a repository has none, and that file names
  the two `ubuntu-26.04` labels. The GPU labels were never checked: actionlint cannot see through `matrix.gpu-runner`.
- `.github/FUNDING.yml` is gone. GitHub shows the one in the account's public `.github` repository.

### 2026-12-25 — `orchestrant-serve` takes `--engine`, as the chat does

- `orchestrant-serve` runs OxidANT's Rust engine wherever the build carries it, else the Python engine with the reason
  on stderr. The Rust engine leaves a model's `<think>` block out of the answer; `--engine python` keeps the old
  behaviour. Both commands open their engine through `orchestrant/engines.py`.
- The Rust engine loads only the chain's GenAI build. Beside PyPI's, which the `ml-ai` and `gpu` extras install, `auto`
  now says so and runs the Python engine. The chat ended there with exit 2.
- A number or a text the Rust bridge cannot hold, such as `top_k` -1 for a sampled answer, is a 400 `invalid_options`.
  PyO3's own error would have dropped the connection. A greedy answer ignores `top_k`, as it does on Python. A value that
  GenAI refuses, such as `top_p` 7, is a 400 on both engines too. So are a sampled `top_k` that no 32-bit number holds
  and, on the Python engine, messages that the chat template turns into nothing.
- Out of memory or a lost device is a 500 `generation_failed` on both engines. The Python engine blamed the request when
  that happened before the first token. GenAI's out-of-memory text names `max_length`, so the benchmark lab would have
  taken the 400 for the model's limit.
- `--engine oxidant` in a build without the bridge exits 2 with the way out; the chat ended in a traceback.
- The `usage` of `orchestrant-serve` names the hidden thinking as `reasoning_tokens`, as OpenAI's does. Without it,
  `orchestrant-bench` divided all tokens by the short time after the thinking and printed a rate many times too high.
  Where a tokenizer has no single token for each `<think>` tag, the count is an estimate from the characters.
- A client that leaves ends its run while the model still thinks. The Rust engine shows no text meanwhile, and the server
  noticed a closed connection only when it had text to send. A streaming client that closes only its sending side and
  reads on now counts as gone too, as one that waits for a whole answer did before.

### 2026-12-25 — The MIGraphX policy comes from the hub at build time

- `orchestrant/ort_plugin_eps.py`, a tracked copy, is gone. `setup.py` copies the hub's module into the wheel as it does
  `verify_ort_profile`, and a checkout reads the hub's own file. `yolo-monitor` behaves as before.
- `hub_module` registers what it loads in `sys.modules`; without that a hub module with a dataclass could not load.
- The four `amd.*` recipes on the copy go; the hub's suite holds those rules.

### 2026-12-25 — The dummy pipeline goes

- `orchestrant/dummy.py`, its tests and the four profiling demos in `bench/` that ran it are gone, so the wheel no longer
  ships them. `bench/demo_pytest_benchmark.py` stays: it times the product's own hot paths.
- The `test` extra drops `line_profiler`, `memory-profiler` and `py-spy`, which only the demos used. The arm64 test stage
  no longer has to leave two of them out.

### 2026-12-25 — The coding benchmark reads its stream as every other lane does

- `bench_coding.ask` uses `answers.read_stream`, and `benchmarks/bench_coding_stream.py` is gone. A chunk that is no JSON,
  or any `error` but null, now makes the attempt `ERROR`. Before, the chunk was skipped and the rest graded as the answer.
- Whole replies read as before: the recorded transcripts, the hub's stream cases and 20,000 built streams gave the same
  text, thinking, token counts and finish reason through both readers.
- The tool's `tool_sha256` moves, so a coding baseline from before reads `BENCHMARK SOURCE CHANGED`. A run against a model
  server is still open (`BACKLOG.md`).

### 2026-12-25 — The detector timings hold every frame's preprocessing

- `perf_host_run.py` and `ai_regression_run.py` time `orchestrant.yolo.core.detector`, which yolo-monitor runs. Before,
  they timed the diagnostic's wiring for old bundles: it preprocesses once for two runs, so half of that work was missing.
- The `perf.detector_*` figures in `perf/baseline-*.json` are from before. They are not comparable until each host records
  them again with `bash scripts/linux/quality-report.sh --perf-host --update-baseline`.

### 2026-12-25 — A leak in a unit test fails the run again

- The offline guard of `tests/unit/benchmark` let every test of the session leak, not only its own folder's, so a
  `ResourceWarning` failed nothing. It now marks its own tests alone and closes the socket it refuses, as the guard of
  `benchmarks/tests` has done.

### 2026-12-24 — The two Flet viewers wear the kataglyphis-theme

- The benchmark viewer and the camera viewer take the brand's colours, as the family's websites, slides and apps do:
  square panels, no copied green. Good, warning and failed are the theme's own colours, which read on a light page too.
- Both read `orchestrant/pipeline/ui/kataglyphis-theme.json`. A test holds it to the hub's `brand.css`.

### 2026-12-23 — The notice lists the new image's x86_64 libraries

- The CI image of 23 December links libcamera and its libraries into GStreamer on x86_64 too, as it did on arm64. The
  package check refused the built packages for 16 unlisted files. The notice is generated again from that run's package.

### 2026-12-23 — The compiled Python modules are hardened

- The Linux modules are built with a stack protector, `-z now` and `_FORTIFY_SOURCE`, from ANTfrastructure's
  `kataglyphis_wheel.py`. The 64 modules of 0.0.32 have none of them. The modules grow by 0.4 %.
- `ci_packaging.sh` runs ANTfrastructure's `verify-elf-hardening.sh` on the finished DEB, tarball and AppImage, so a
  pull request that loses the hardening fails.

### 2026-12-23 — One check for the finished DirectML packages

- `Test-DirectMLRuntime.ps1` lists each runtime file, the monitor, the models and the vendor marker once.
  ANTfrastructure's `Assert-PackagePayload` compares the ZIP, the MSI and the MSIX with that list and refuses any other
  ONNX Runtime DLL.

### 2026-12-23 — CI runs every script suite

- The lint workflow runs all suites in `scripts/linux/tests` through ANTfrastructure's shared runner. Before, no pull
  request ran them: three ran in the nightly mutation lanes, and the test of the container guard only before a push.
- That test uses ANTfrastructure's `t_assert_container_only`: it starts the three lanes on the host and wants each to
  stop. The guard itself is tested there.

### 2026-12-22 — The Windows licence check looks at each text's place

- `Test-PackageLicenses.ps1` gives the hub's check one table of texts for the ZIP, the MSI and the MSIX. The MSI's texts
  are now found by installed path. Before, a text only had to be somewhere in the MSI under its file name.

### 2026-12-22 — The Linux licence check opens each package once

- `check-package-licenses.sh` hands all texts of a package to ANTfrastructure's `verify-package-licenses.sh` in one
  call. Before, the AppImage unpacked itself again for each of its 38 texts.
- `packaging/licenses` and `packaging/native-licenses` are named as folders, so a new text there is checked at once.

### 2026-12-22 — CI installs the MSI and the MSIX on a clean Windows, and the licence check has one path

- Both Windows lanes install the finished MSI and MSIX on a runner without the build image, run `yolo-monitor --self-test`
  from each and remove them, through ANTfrastructure's shared check. No lane ever installed the MSIX before, and only
  the x64 build container installed the MSI.
- The hub's packager does the same with the DirectML packages on their hosted runner.
- `Test-PackageLicenses.ps1` always checks each package's texts in one call. The slower path for older hub pins is gone.

### 2026-12-22 — The GPU package check opens and starts packages through the hub

- `profile-gpu-candidate.sh` uses ANTfrastructure's `gpu_package_open` and `gpu_package_env`. The packaged programs
  no longer see any inherited `KATAGLYPHIS_*`, `ORT_*`, `MIGRAPHX_*` or `GST_*` setting. Before, only a few were cleared.
- The Windows check of the packaged model files names the lock only; the hub's `verify_locked_files.py` reads the files from it.

### 2026-12-22 — The third-party notices share the hub's core

- `third_party_notices.py` and `third_party_notices_binary.py` import the license, glob and binary-header helpers from
  ANTfrastructure's `third_party_notices_core.py`, which AccelerANTgine uses too. This repository's copies are gone.

### 2026-12-22 — The stage-directory suite runs through the hub's Pester lane

- `windows-x64.yml`'s `stage-directory-reuse` job calls ANTfrastructure's `cmake-product-pester.yml` with this one
  suite. The suite now runs at the hub's `PESTER_VERSION` instead of a copied 6.2.0.

### 2026-12-22 — The DirectML test's MSI comes from the hub

- `DirectMLRuntime.Tests.ps1` builds its MSI through ANTfrastructure's `WindowsMsiDatabase.Fixture.psm1`, which
  AccelerANTgine's GPU package fixture uses too. The hub pin moves to `2a12891f`, the first commit that has it.

### 2026-12-22 — run-in-container.sh is the hub's template

- `scripts/linux/run-in-container.sh` is ANTfrastructure's `run-in-container-sh` template, declared in
  `.antfrastructure-shared.manifest` so the shared-config check compares it. Only its `RUN_IN_CONTAINER_ARGS` line is
  this repository's: the `orchestrant-uv-cache` and `orchestrant-sccache` volumes, as before. `-h` and `--help` now
  print the usage too. The hub pin moves to `f9ab5df`, the first commit with the template.

### 2026-12-22 — the Cython wheel build is the hub's

- `setup.py` takes the clang setup, the compiler arguments and directives and the `build_ext` and `bdist_wheel`
  commands from `build_support/kataglyphis_wheel.py`, the hub's checked copy, which WebDavClient builds with too.
  The wheel has the same name and entries as before. The hub pin moves to the commit that has them.

### 2026-12-22 — The benchmark legs run through the hub's ci-image-leg.sh

- `benchmarks/ci-image-leg.sh` keeps its `pinned|pinnedt <uv run args>` call and hands it to ANTfrastructure's
  `linux/scripts/ci-image-leg.sh`. The hub script does what this copy did: it refuses anywhere but the family image,
  makes a fresh venv of the pinned X.Y or X.Yt and binds uv to it. The venv is now `.venv-bench-pinned` or
  `.venv-bench-pinnedt`.

### 2026-12-22 — the CI-image guard is the hub's

- The CI-image guard `require_container_run` is ANTfrastructure's `linux/scripts/lib/container-guard.sh`;
  this repository's copy is gone. The hub pin moves to `8077d38`, the first commit that has it.

### 2026-12-22 — the freetype smoke check names its font

- `check_opencv_freetype` loads matplotlib's `DejaVuSans.ttf` by name. It took the first bundled font the filesystem
  listed, and 15 of the 40 draw nothing for its text. A working image could report `putText drew no pixels`.
- A missing `DejaVuSans.ttf` is an optional failure that names the path. No other font stands in, so the fallback to
  `/usr/share/fonts` is gone.

### 2026-12-17 — GenieX honours temperature 0: no top_k stand-in

- GenieX v0.12.0 uses an explicitly set temperature 0 as given (qualcomm/GenieX #1693). On the pinned 0.12.2 CPU build,
  the contract's `temperature0_deterministic`, `greedy_deterministic`, `temperature0_is_greedy` and
  `seed_deterministic` all answer `yes`, twice. An unseeded `temperature: 1.0` control still varies.
- `contract.check_identical_repeat` now judges the repeat at `temperature: 0`, not at the `temperature: 0.01`,
  `top_k: 1` stand-in. `temperature0_is_greedy` keeps that reference, so a GenieX that reads 0 as unset again shows up.
- `test_bench_integration.py` holds `bench_coding.ask`, `bench_tools.call`, `call_multi` and the determinism probe to
  a body with integer `temperature: 0` and no `top_k`, even when a registry entry sets a temperature.
- `bench_coding.py`'s docstring changed, so a coding report saved before this reads `BENCHMARK SOURCE CHANGED`.

### 2026-12-17 — two upstream-fixed workarounds retired

- `benchmarks/geniex_toolcall_shim.py`'s proxy is gone: GenieX v0.6.0 and later parse Qwen's tool-call template, and
  the hub pins 0.12.2. Its reader stays as `benchmarks/tool_template.py`, which `bench_tools` grades a call written as
  text with and hashes in every case-suite run; a tool report saved before this change reads `BENCHMARK SOURCE CHANGED`.
- The `pyarrow>=26` override is gone: mlflow 3.18.1 and later allow `pyarrow<27` themselves. mlflow is relocked at
  3.18.2, and pyarrow stays at 26.0.0.

### 2026-12-16 — CI in three tiers: PR, nightly, release

- Pull requests and pushes to `develop` or `main` run the cheap gates and one Linux x64 leg, the pinned X.Y.
  The X.Yt twin, the hot-path history and the clean-host check run when `linux-x64.yml` gets `full: true`, on a
  push to `main`, or off push and PR. `release.yml` passes it. A called lane sees its caller's event, so every
  heavy-job condition treats a push to `main` (the release) as full.
- `nightly.yml` (01:29 UTC, only when `develop` moved) runs Linux x64 in full, the licence mutation recipes,
  `benchmarks.yml` and the code quality report, then `Nightly verdict`. Windows x64 runs on request and on `main`.
- `benchmarks.yml` loses its push and PR triggers. `package-license-mutations.yml`, `code-quality-report.yml` and
  `quality-ratchet-mutations.yml` keep push and PR on `develop` and `main`, which the hub's consumer-lanes gate
  reads, but their job skips there, except on a push to `main`. `quality-ratchet-mutations.yml` runs on its own at 01:29 UTC: in the nightly
  run its `mutation-gates-<run id>` artifact would collide with the licence recipes'.
- `quality-report.toml` reads the Linux x64 and licence-recipe artifacts from `nightly.yml`.
- Every push or PR workflow gets a concurrency group that never cancels a `develop` run.
- `codeql.yml` calls the hub's CodeQL lane on Sundays at 03:29 UTC and on a push to `main`, for Actions, C/C++,
  Python and Rust. It replaces GitHub's default setup once that is switched off.
- `on-request.yml` has a group per run that never cancels, so each lane's own group still decides which request wins.

## [0.0.33] - 2026-12-16

### 2026-12-16 — the Windows lanes pass again

- `Stage-Arm64Tests.ps1` stages the hub's `versions.env`, which `test_third_party_notices.py` reads since the notices follow the hub's CUDA pins.
- It stages `.gitattributes` too, which the same suite reads to check that every NVIDIA licence text keeps its bytes.
- ANTfrastructure moves to the commit whose sdist compiler check accepts empty lines in uv's output.

### 2026-12-15 — the docs site has the family's one structure

- The hub writes the start page and the sidebar from the README's
  documentation table, so `docs/source/index.rst` is gone. The links to the published test and coverage reports moved to `docs/source/ci.md`.

### 2026-12-15 — ruff 0.17.7, the hub's RUFF_VERSION

- ANTfrastructure moves 8ae12fa50 -> 796f8beab, which carries `RUFF_VERSION=0.17.7` (hub #798). `pyproject.toml`
  pins `ruff==0.17.7` and `.pre-commit-config.yaml` takes ruff-pre-commit `v0.17.7`, so the consumer-pins gate passes.
- `uv.lock` is relocked in the CI image (uv 0.13.7) through the hub's `uv-lock-in-image.sh`; only ruff's entries change.
- `ruff check` and `ruff format --check` 0.17.7 are clean over the tree, and the lint gates pass at the new pin.

### 2026-12-14 — local runs go through the CI image, with both sccache levels

- `scripts/linux/run-in-container.sh` runs a command in the CI image through the hub's `run-in-ci-image.sh`, with
  the `orchestrant-uv-cache` and `orchestrant-sccache` volumes. The runner adds the S3 level from the host's key
  file, `RUSTC_WRAPPER` and `KATAGLYPHIS_IN_CONTAINER=1` by default.
- `ci_tests.sh`, `ci_static_analysis.sh` and `ci_packaging.sh` refuse a host run (`scripts/linux/lib/container-guard.sh`,
  tested by `scripts/linux/tests/test-require-container-run.sh`). `pre-push-checks.sh` re-execs through the wrapper.
- `ci_packaging.sh` defaults `CC`/`CXX` to clang and `PYTHON_BUILD_COMPILER_CACHE` to `on`, so the Cython and
  setuptools-rust compiles go through sccache (carried over from #56).
- ANTfrastructure moves to 0aa933283, whose runner holds these defaults, whose container action sets the marker in
  CI, and whose git hooks run the lint gates through `scripts/linux/run-in-container.sh`.

### 2026-12-10 — ROCm 10 takes our own wheels, not the rocm7.14 line

- `pytorch-rocm10` has no index now. No published torch wheel is built against ROCm 10.2, so the extra takes its torch and torchvision pins from our own build, through `--find-links`, as `pytorch-custom` does.
- The extra no longer lists `triton-rocm`, `rocm` or the `rocm-sdk-*` packages. On PyPI those names hold one release each (`rocm` and `rocm-sdk-*` 0.1.0, `triton-rocm` 3.0.0rc1), so uv would have locked them instead of the ROCm runtime.
- `uv.lock` is relocked with uv 0.13.13, the hub's `UV_VERSION`, on the host.

### 2026-12-08 — consumer pins follow versions.env; torch 2.15.0 for cp315 (#624, #626)

- The hub's `consumer pins` gate passes again. `pyproject.toml` takes the hub's values: torch and the riscv64
  `pytorch.git` tag at `v2.15.0`, torchvision and the riscv64 `vision.git` tag at `v0.29.2`, and the CUDA extra
  moves from `pytorch-cu130` to `pytorch-cu134` (the hub's `PYTORCH_CUDA_INDEX`). `uv.lock` is relocked with
  uv 0.13.13 (the hub's `UV_VERSION`) in the family image, through the hub's `uv-lock-in-image.sh`.
- The Python 3.15 venv needs a cp315 torch wheel. torch 2.14.1 has none on PyPI. torch 2.15.0 has one there, and on
  the pytorch.org cpu, cu134 and rocm7.14 lines. torchvision 0.29.2 ships `py3-none` wheels, so it installs on 3.15
  too. The hub's pins already name these versions and are unchanged.

### 2026-12-05 — the README keeps to the family's README rule

- The README is one paragraph, six highlights, quick start and the documentation table again. The Renovate
  paragraph and the *GPU package candidates* section leave it: `docs/source/getting-started.md` already held both,
  and the table links them, `BACKLOG.md` and the docs site's candidate section. The DirectML highlight, a procedure,
  goes the same way.

### 2026-12-02 — the linux/x64 bundle passes again on today's image (hub `edeb9307`)

- The hub moves from `93750af2` to `edeb9307` (4 commits). At `93750af2` the hub's `python-app-bundle.sh`
  refused the image's DNNL EP, whose `libdnnl.so.3` only an image built after hub CON191 carries; `edeb9307` allows
  it to stay unresolved until then.

### 2026-12-02 — Flet 1.1.4, the release the image's `flet build apk` uses (hub CON321)

- `flet[desktop]`, `flet-web` and the benchmark viewer jobs' `--with "flet=="` move from 1.0.5 to 1.1.4 with the
  hub's `FLET_VERSION`, so the app's Python side matches the Flutter client in an APK the image builds. The lock
  moved only the three Flet packages (`uv lock --upgrade-package`, Python 3.14 in the CI image); the rest of its
  diff is uv's marker form. In the CI image on 3.15 the frontend, viewer, YOLO CLI and thread-safety suites pass
  (108 passed, 5 skipped).
- The hub moves from `b8de1516` to `93750af2` (32 commits).

### 2026-12-01 — tool calls replay the hub's contract (CON308)

- `orchestrant/benchmark/answers.py` reads tool calls: a whole answer's in order, a stream's deltas joined by index,
  and a call without a name raises. Before, `read_stream` dropped every call. `test_tool_calls_contract.py` replays
  the hub's `shared/contracts/openai-tool-calls.json` (hub at `b8de1516`).
- `geniex_toolcall_shim.py` reads Qwen3's JSON form, `<tool_call>{"name": …, "arguments": …}</tool_call>`, beside the
  coder form, and replays the file's template cases; every whole answer it re-streams reads back call for call.

### 2026-12-01 — the amd package's Rust engine loads the wheel's ORT

- The amd bundle's `capi` also holds the MIGraphX plugin's core `libonnxruntime.so.1`, which sorts first, so
  `orchestrant.oxidant` gave OxidANT that file instead of the wheel's `libonnxruntime.so.1.31.1` that Python loads.
  It now takes only the full version. The hub at `b9841dc2` reads the RUNPATH the same way; `gpu-amd-linux-x64`
  failed its bundle census on `b2f7a2e`.
- When OxidANT runs on the CPU, `--self-test` has Python register the bundle's MIGraphX module
  (`plugin_ep.probe`), so the amd gate sees it registered or why it has no device. On `85e4501` the Rust engine named
  no plugin and the gate failed.

### 2026-12-01 — the packaged Rust engine finds the chain wheel's ORT

- The chain wheel ships its core as `libonnxruntime.so.1.31.1`, so `orchestrant.oxidant` looked for
  `libonnxruntime.so` and `libonnxruntime.so.1` in its `capi` in vain. Outside the image, nothing pointed OxidANT at
  the chain ORT: a package's `--engine auto` fell back to tract and `--device cpu` failed. It now names the
  versioned file, never a provider library (`test_the_wheels_versioned_core_library_is_the_one_named`).
- `native/build.rs` gives the module the RUNPATH `$ORIGIN/../onnxruntime/capi`, which the hub's ORT census follows
  to that file and proves to be the chain's. The bundle census failed on `1ad76e9` as UNRESOLVED; with the hub at the
  census fix, the module built in `:latest` beside the wheel's `capi` passes.

### 2026-12-01 — choosing the engine imports neither engine

- `orchestrant/engines.py` decides what `--engine auto` means from `find_spec` alone. The CLI imported it through
  `orchestrant.oxidant`, which loads `yolo.core.constants` and its `np.random`, so `test_ort_profile.py`, whose
  bundle profile calls `parse_args` under a faked numpy, failed both its `cuda` and `migraphx` cases, and with them the
  mutation gates' two `amd.profile-*` recipes on `2bbc242`.
  `test_choosing_the_engine_imports_neither_engine` holds the CLI to that.

### 2026-11-30 — an editable sync builds the Rust engine only when asked

- Every recipe of the package-licence and inventory mutation gates timed out at 300 s on `572ee94`: each fresh
  editable venv compiled `orchestrant._oxidant` in release with fat LTO, though `recipe-pytest.sh` imports the
  source copy. `setup.py` now builds the module into every wheel as before, but into an editable sync only with
  `ORCHESTRANT_OXIDANT=1`. `scripts/linux/ci_tests.sh` sets it with `ORCHESTRANT_REQUIRE_OXIDANT=1`, so the Linux
  lanes still run the Rust suites; the Windows test legs skip them and the packages' self-test runs the module.
- `test_the_tiny_model_answers_with_its_oracle` names `--engine python`, and
  `test_the_tiny_model_answers_its_oracle_through_the_rust_engine` replays the same oracle on the default engine.
- The hub moves to `de793a5f`: its `run-in-ci-image.sh` runs Linux images in Rancher's WSL distro on a Windows host,
  trusts submodules as git `safe.directory` and refuses a linked worktree by name.
- The Linux wheel failed auditwheel's `manylinux_2_41` repair on `572ee94`: built against the image's glibc 2.43,
  `orchestrant._oxidant` took that release's new versions of `acosf`, `asinf`, `coshf`, `sinhf`, `acoshf` and
  `log10f` through tract's `f32` math. `native/src/glibc_compat.c` gives the module hidden wrappers bound to the
  baseline versions (`GLIBC_2.2.5` on x86_64, `2.17` on aarch64, `2.27` on riscv64), which `native/build.rs` links
  whole; in `:latest` the module's newest glibc symbol is now 2.34 and it still imports.
- `--engine` defaults to `auto` in `yolo-monitor` and `orchestrant-chat`: the Rust engine wherever this build carries
  `orchestrant._oxidant`, else Python's ONNX Runtime with the reason, which the self-test reports as
  `engine_fallback`. The Windows arm64 cross wheel is built from the sdist and has no module, so its packages' self-test
  would have failed on a bare `oxidant` default; `setup.py` also skips the module on that cross target, whose cargo
  would build for the x64 host, and `ci_tests.sh` leaves riscv64 under QEMU without it (D10). A named
  `--engine oxidant` still fails without the module, and `--device tract` says why.
- `scripts/linux/pre-push-checks.sh` reruns itself in the CI image from Git Bash on Windows, which lacks the
  `dpkg-deb` and `mksquashfs` its package suites build with (hub CON323); a worktree is refused there, so push from a
  clone.

### 2026-11-30 — OxidANT's Rust engine, OmniAccelerANT's devices, is the default

- `yolo-monitor` and `orchestrant-chat` run on OxidANT's Rust engine (`--engine oxidant`, the default by owner
  decision of 2026-11-30) through `orchestrant._oxidant`, the PyO3 module in `native/` over OxidANT's
  `kataglyphis_py_bridge` (`third_party/OxidANT`, new submodule). Its devices are OmniAccelerANT's: `auto`, `cpu`,
  `cuda`, `migraphx` (Linux) or `directml` (Windows), `xnnpack`, `dnnl` and `tract`; a named device runs or fails, and
  only `auto` falls back to tract, which the self-test reports as `fallback_reason`. `--engine python` keeps the
  ONNX Runtime session from Python and its device list.
- `setup.py` builds the module wherever the submodule and cargo are (`ORCHESTRANT_OXIDANT=1` requires it, `0` leaves
  it out); an sdist has no `third_party` and builds without, and `--engine oxidant` there says to pass
  `--engine python`. The extension builds in release, since tract in debug takes seconds a frame.
- The self-test keeps `onnxruntime_module`, `available_providers` and `registered_plugin_eps` on either engine and
  adds `engine`, `device`, `backend`, `execution_provider` and `fallback_reason`; a Rust session on MIGraphX reports
  the plugin under its name.
- In `:winamd64` under Python 3.15, the Rust engine matches `two_cats_golden.json` with the hub's comparator on
  `tract`, `auto` and `cpu` (`tests/unit/detector/test_oxidant_two_cats.py`); `xnnpack` and `dnnl` skip there, since
  that image's ORT lacks them (hub CON319).

### 2026-11-30 — fleet-health regressions fixed in code (hub issue #364)

- The arm64 stage installs pytest-timeout from the image's wheel store, which carries it since the `:winarm64` of
  2026-11-24 (hub CON238), so `test_pytest_timeout` no longer skips without it.
- `test_lab_import_without_rlimits` hides `resource` in-process instead of running a child interpreter.
- `sandbox._candidate_rlimits` refuses a platform without rlimits by name; four tests narrow their optional values,
  which brings ty back to its 2026-11-23 count.

### 2026-11-28 — `orchestrant-docs index --max-file-mb`

- `orchestrant-docs index --max-file-mb N` sets the size above which a file is indexed as `too_large`, unread; the
  default stays 256 MiB, and 0, a negative or a fraction is refused with exit 2. A file stored as `too_large` was
  `unchanged` to every later walk, so a raised limit never reached it; it is now read once its size fits under the
  walk's limit. `test_a_file_over_the_limit_is_read_once_a_later_walk_allows_it` and
  `test_index_takes_its_size_limit_in_mib` fail without the re-read, without the option reaching the limits, and
  with 0 accepted. A smaller limit does not drop a file already indexed.

### 2026-11-28 — four error paths answer as their contracts say

- `orchestrant-serve` dropped the connection without a status on `top_k: 1e400`, which JSON reads as infinity, on a
  `temperature` too large for a float, and on a body nested 100 000 deep: `int()` and `float()` raised
  `OverflowError` and `json.loads` `RecursionError`, which the handler did not catch. `top_k` now takes the finite
  integer check of `max_tokens` (400 `invalid_options`), and the other two are 400 `invalid_request`.
  `test_an_overflow_or_a_deep_nest_is_a_400_not_a_dropped_connection` covers the three; removing any one part of the
  fix fails its own case.
- `orchestrant-docs` given a `--db` that is no SQLite file died with a `sqlite3.DatabaseError` traceback and exit 1,
  the code of a walk that could not be trusted: the index caught only `OperationalError`, its child, and left the
  connection open, as a schema mismatch did too. The index now closes the connection and names the file, and `main`
  turns any `sqlite3.Error`, such as a lock a second indexer holds, into exit 2 on stderr. Three new tests in
  `tests/unit/documents` failed before; each part of the fix, undone alone, fails its own.
- A benchmark report recorded `git_dirty: false`, a clean tree, when `git status` failed or ran past its 10 s timeout,
  because the git helper returned None for both a failure and empty output. It now returns `""` for empty output, so
  `provenance.git_dirty()` gives None for a status git could not give; the field is then listed in `incomplete`,
  `compare()` names the unknown tree, and the upgrade check's manifest says `tree state unknown`. The failed and
  timed-out cases and the comparison case in `test_bench_provenance_git.py`, and two upgrade-check tests, failed
  before; each of the five parts, undone alone, fails a test. The suites share `collect()`'s offline stubs through
  `provenance_offline.py`, so `test_bench_provenance.py` stays under the 800-line limit.
- `orchestrant-bench lanes` exited 0 when every request failed: `main` returned nothing, so a driver read a dead
  endpoint as a pass. It now exits 1 when a probe it was asked for measured nothing, a batching probe with a failed
  request or a lane run in which every lane failed, as the speed runner does, and the script guard passes the status
  on. `TestExitStatus` (four cases) and the live envelope test's new `== 0` failed before; each of the four parts,
  undone alone, fails a case. The guard case reads the `lanes.py` beside the module, not `inspect.getsource`, so it
  also passes on the compiled wheel, where `inspect` finds no source.

### 2026-11-28 — the thread rules count the cgroup quota, as the hub's cases say

- The detector's shipped thread count and the describe engine's text rule counted only the affinity mask, so a
  container run with `--cpus 3` on an eight-CPU host took seven threads for three CPUs. Both now take
  `orchestrant.cpus.usable_cpus`: the mask capped by the smallest cgroup v2 `cpu.max` quota from the process's own
  cgroup up to the root, in whole CPUs, at least 1 (hub CON304). `tests/unit/test_cpus.py` replays the hub's
  `shared/contracts/usable-cpus.json` (11 cases) and walks fake cgroup trees; the two thread tests set the usable
  count instead of the mask, so a host's own quota cannot move them. Reading only the own cgroup fails the walk
  test; the mutation gate's bounded-count case still finds its line.

### 2026-11-28 — the stage suite runs under Pester 6.2.0

- `windows-x64.yml` runs `StageDirectoryReuse.Tests.ps1` under Pester 6.2.0, the hub's `:latest` copy, instead of
  3.4.0, through the hub's `run-pester-suite`, which runs Pester 5 and later since hub 4b8353a00. Its setup moved
  into `BeforeAll`, which Pester 5 and 6 run after discovering a file. 3 of 3 pass under 6.2.0, as under 3.4.0.

### 2026-11-28 — the hosted AMD inventory proves the bundle's own MIGraphX module without a GPU

- The hub pin moves to 84c5eec00. With 5f8bc07ae the inventory got past the closure and stopped at the self-test
  (run 46072754506): AMD's module asks HIP for its devices while it registers, so the hosted runner answered
  `HIP failure 100: no ROCm-capable device is detected`, and the report named the image's module. The hub's
  self-test now runs with `ORT_AMDGPU_EP_ROOT` unset, so `yolo-monitor --self-test` registers the bundle's capi
  copy. Where `/dev/kfd` is missing it accepts that one HIP error from a module under the bundle in place of the
  registration (hub c9e6e8574, develop-red #276). `getting-started.md` says so instead of predicting the failure.

### 2026-11-27 — the AMD inventory finds its plugin's core; the package checks use the hub's helpers

- The hub pin moves to 5f8bc07ae. Its `python-app-bundle.sh` copies the chain's `libonnxruntime.so.1` beside the
  plugin MIGraphX EP in `onnxruntime/capi` and puts capi on the launchers' library path, so `gpu-lin / inventory
  (amd, x64, latest-rocm)` no longer stops on `capi/libmigraphx-ep.so -> libonnxruntime.so.1` (hub develop-red #276).
- `check-package-licenses.sh` takes the one DEB, tarball and AppImage from the hub's `app_packaging_linux_artifacts`,
  and `Test-DirectMLRuntime.ps1` checks the ZIP, MSI and MSIX provider sets with `Assert-PackageOrtProviderSet`;
  the local copies of both checks are gone (hub #364).

### 2026-11-27 — the lab imports on Windows again; the arm64 stage and the DirectML notice catch up

- `benchmarks/sandbox.py` imports `resource` only where it exists. Since the sandbox move every Windows test leg failed
  to import `bench_agent` (`ModuleNotFoundError: resource`); the sandbox run itself stays POSIX only.
  `test_lab_import_without_rlimits.py` and the `bench.lab-imports-without-rlimits` recipe guard it.
- `Stage-Arm64Tests.ps1` stages the hub's three answer contracts `test_stream_lines_contract.py` reads.
- The notice's two DirectML rows name ONNX Runtime 1.31.1, which their candidate packages carry on the new images
  (run 45643582264, the only difference it reported); the licence files are the ones compared for 427324a.

### 2026-11-27 — the Windows legs pass the plugin, source and timeout tests again

- The MIGraphX plugin tests placed `libmigraphx-ep.so` under an advertised root's `lib/`, which only Linux reads: on
  Windows the shared lookup wants `migraphx-ep.dll` in the root itself, so about 40 tests failed on both Windows legs
  since the shared policy landed. `plugin_ep.module_filename` names the platform's file, and the not-found message
  uses it too, which named the Linux file on Windows. The thread-cap test sets the affinity call Windows lacks.
- The arm64 stage tests the installed wheel with no checkout beside it. The source scans (`test_detector_wiring`,
  `test_no_double_encoded_text`, a constant census, the hub checkout test) carry the `source_tree` marker and skip
  there by name instead of failing or scanning nothing; the viewer collection check runs its inner pytest without
  `addopts`, and the timeout test skips where pytest-timeout is not installed (hub CON238).

### 2026-11-25 — AMD's MIGraphX plugin registers through the hub's shared policy (ANTfrastructure CON231)

- The exact `orchestrant/ort_plugin_eps.py` decides the module path and the registration; `plugin_ep.py` only adapts
  it and keeps its messages and `--self-test` report. A registration another library of the process made is still
  used (`reuse_existing`). Changed: an `ORT_AMDGPU_EP_ROOT` without the module now fails instead of falling back. On
  the RX 9070 XT a session over the plugin runs `MIGraphX` operators and matches the CPU within 1e-3; detector
  parity is still the open CON224 item.

### 2026-11-23 — ModelANT's full-size frames and raw heads replay here (ANTfrastructure CON288 (e))

- `ai-regression.lock` pins ModelANT f845b60, whose `inference-v1.json` adds `digest_cases` and `raw_decode`.
  `test_modelant_contracts.py` builds each full-size frame byte by byte, padding and offset included, runs the
  production `preprocess` and matches the tensor's SHA-256 and samples bit for bit; it feeds each raw-head case's
  output to the production `postprocess` and matches the classes, scores and boxes in score order, the suppression
  in model-input pixels among them (owner D6). `decoded` and `assert_detections` serve the old decode cases too.

### 2026-11-23 — the think split's final, the fixture's refusals and the hub's ORT count (ANTfrastructure CON288, CON289)

- The hub pin moves to 7b1e32d2. `answers.final_answer` is the lab's text after the last `</think>`, cut at a block that
  opens after it and never closes (owner, 2026-11-23): such a reply was graded on `X<think>b`. `split_answer` and the
  correctness probe use it, and `test_stream_lines_contract.py` grades the 11 finals of `think-split.json`.
- The GenAI engine refuses a NUL byte in a message and in a stop string, and the fixture replay passes `temperature`,
  the hub's `"NaN"` as a float NaN, and `stop`, so its five new refusals run.
- `orchestrant.hub.hub_module` loads the hub's `verify_ort_profile`: `setup.py` copies it into `orchestrant/_hub`
  (ignored by git), where Cython compiles it with the rest of the wheel, and a checkout reads the hub's own file.
  `ort_profile.operator_counts` calls it, so the bundle counts by the hub's one rule and keeps no copy (owner,
  2026-11-23).

### 2026-11-22 — the benchmark readers follow owner decision D8 (ANTfrastructure CON288)

- The hub pin moves to 44d37673. `answers.stream_chunks` fails the stream on any non-null `error`, `false`, `""` and
  `{}` among them, with the message or else the error's JSON (`error_text`), and on a chunk that is not an object,
  which it skipped before. `from_body` fails on an error or a body that is no object instead of returning an empty
  reply, and `from_text` reads a body's text. `token_count` and `usage_counts` read counts as whole, non-negative
  numbers, a whole-number float among them; `_token_counts` and `hidden_reasoning_tokens` use them, so a negative
  count no longer reaches a row. `test_stream_lines_contract.py` replays the 22 stream cases and the 10 whole answers
  of `openai-chat-answers.json`; one recipe is re-pointed and three guard the chunk that is not an object, the
  error in a whole answer and the negative count.

### 2026-11-21 — orchestrant-stream retired (owner decision D11)

- The `orchestrant-stream` console script, `orchestrant.streaming` (the Picamera2 Flet page and its `FrameCapture`),
  `tests/unit/test_streaming.py` and the streaming case of `test_thread_safety.py` are gone. ObservANT serves the
  Raspberry Pi camera to browsers and phones (OxidANT `crates/observant`, OmniAccelerANT's `omni-observant`), and
  `yolo-monitor --web` stays this repository's camera page. `orchestrant.pipeline.latest.LatestSlot`, which the page
  shared with the pipeline, stays with its own tests. The decision is D11 of the oxidation review.

### Earlier in this cycle

#### Security (2026-12-01)
- The README shows the newest release in its Release row, by the
  [family's versioning rule](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/versioning.md).
- Close Dependabot #147-#151: oauthlib 4.0.1, opentelemetry-api/-sdk 1.45.2, soupsieve 4.1.3. soupsieve 3.0.2+ needs
  Python 3.11.5, so `requires-python` rises to `>=3.12` (owner 2026-12-01); the lanes test only the hub's pinned 3.15,
  and the lock drops its 3.11-only forks (numpy, scipy, networkx, sphinx). No shipped package changes, so the notice stays.

#### Changed (2026-11-27, fewer Ruff findings behind the frozen benchmark codes: ANTfrastructure #364)

- `orchestrant/benchmark/answers.py` is fully annotated and raises each error through a named message, and
  `thinking_share` takes `cut` by keyword only; its two positional callers pass `cut=`. No message or result changes;
  the `bench.stream-error-line-unchecked` recipe finds the new text and still fails its test.
- The four `test_stream_lines_contract.py` tests carry docstrings, `test_lab_import_without_rlimits.py` is annotated
  and reads its path through `pathlib`, and `sandbox.py`'s import block is sorted.
- `ruff_hidden_by_frozen_codes` falls from 14428 to 14335; the 2026-11-16 record was 14394.

#### Fixed (2026-11-24, the docs match the tree again)

- The docs drop what the tree no longer has: `streaming/` and its stream page, the FastAPI cap, a pin that blocks
  the GPU workflows, a notice without DirectML labels, `.c` files in a fresh checkout and a count of eight lint gates.
- They name `genai/`, `documents/`, the seven console scripts, `llm.lock`, `doc-dupes-hub.allow`, this repo's own
  `scripts/linux/` scripts and the 400 `context_length_exceeded` answer. AGENTS.md adds the arm64 build command and
  the two variables `ci_tests.sh` sets.
- The host name is gone from the tracked files.

#### Changed (2026-11-20, the riscv64 free-threaded leg)

- `linux-riscv64.yml` tests `pinned pinnedt`: the free-threaded leg runs beside the GIL one from the hub's seeded
  cache (ANTfrastructure CON110).

#### Changed (2026-11-20, the genai suite replays the hub's fixture cases)

- `tests/unit/genai/test_engine.py` replays every case of the hub tiny model's `fixture.json` (pin `14ea0aaf`,
  ANTfrastructure CON237), the list OxidANT and AccelerANTgine replay too.
- `GenaiEngine` names a schema object llguidance cannot build a grammar from `generation_failed`, as C++ and Rust do
  (owner decision 2026-11-13); a GenAI without guidance still answers `json_schema_unsupported`.

#### Changed (2026-11-19, stream lines read as the hub's shared cases say)

- `benchmark/answers.stream_chunks` fails on a stream chunk that is no JSON; it skipped it, and the chunk's text was
  lost in silence (owner decision 2026-11-19, ANTfrastructure CON237). `test_stream_lines_contract.py` replays every
  case of the hub's `shared/contracts/openai-stream-lines.json` (pin `7e45cff3`), which OxidANT's reader replays too.
  3422 passed in the image.

#### Changed (2026-11-19, the golden tests read ModelANT's lossless photo)

- `tests/unit/detector`'s two golden cases read ModelANT's `contracts/fixtures/two_cats.png`, the lossless decode of
  `two_cats.jpg`, so this detector, OxidANT's and AccelerANTgine's get the same pixels (ANTfrastructure CON234).
  `scripts/linux/ai-regression.lock` pins ModelANT `bd4094a` and gains the PNG's row. `two_cats_golden.json` stays:
  OpenCV's JPEG decode already matched the PNG, and AccelerANTgine's re-recorded run now matches it too.

#### Changed (2026-11-19, the local test step runs through the hub's run-in-ci-image.sh)

- AGENTS.md gave the CI image by hand as a commented `nerdctl run`. It names
  `run-in-ci-image.sh . --volume orchestrant-uv-cache:/root/.cache/uv -- bash scripts/linux/ci_tests.sh` now
  (ANTfrastructure CON242), so uv's cache survives between runs. Run once on 2026-11-19 on a Raspberry Pi 5 in the
  same image and volume: 3410 passed, 37 skipped, package coverage 85.18 %, 579 s.

#### Added (2026-11-18, a perf-host baseline for the Raspberry Pi 5)

- `perf/baseline-cortex-a76.json`: the perf-host latency baseline of a Raspberry Pi 5 (Cortex-A76, all four CPUs),
  recorded at night on a quiet host with the text thread rule; every collected metric's spread was under 5 %.
  DNNL is not collected there, as the aarch64 chain ONNX Runtime does not carry it.

#### Changed (2026-11-17, perf-host's text model takes the text thread rule)

- `scripts/linux/perf-host.sh setup` copies the text model with `genai-model-threads.py --threads text` (half the
  ORT pool, 1 to 4) instead of a fixed 7, so a baseline times what ships and a 4-CPU host is not oversubscribed.
  The hub pin moves to 47eac65c for that flag. Text figures in an older baseline are not comparable until it is
  re-recorded.

#### Changed (2026-11-17, the document index commits in batches and says how far it is)
- `DocumentIndex.update` commits every 200 files or 5 seconds instead of once per file, each file whole inside a
  savepoint, and commits what it stored when interrupted, so the next walk skips those files as unchanged. A
  `progress` hook hears each batch; `orchestrant-docs index` prints `<n> files, <n> read, <n> unchanged` on stderr
  while stdout keeps the JSON report. Tests: a batch is visible to a second connection when progress hears it, and
  a Ctrl-C mid-walk keeps the finished files.

#### Changed (2026-11-17, a GenAI decoder without a cap takes the text thread rule)
- `GenaiEngine` without `threads` lays half the detector's pool, 1 to 4 intra-op threads, over the decoder
  (`text_threads`), where GenAI's own default ignored the affinity mask (hub CON218, owner decision on a Pi 5
  measurement: one text thread slowed a DEIM detector beside it by 36-44 % and answered fastest, three by 87 %).
  A model whose `genai_config.json` names its own count keeps it; the describe engine keeps its one thread.

#### Changed (2026-11-17, one determinism_extra for the three benches)
- `bench_tools.py` and `bench_coding.py` each held the same `_determinism_extra`; it is now
  `orchestrant/benchmark/determinism.py`'s `determinism_extra`, which both import under the old name (so does
  `bench_chat`, through `bench_tools`). `determinism.py` is in every lane's `tool_sha256`, so the lab baselines
  re-record at the next lab session, as already owed. Package tests cover the empty run, the first candidate and a
  missing key; the bench tests patch `determinism.determinism_probe`.

#### Changed (2026-11-16, the agent lane's verify() runs in the coding lane's sandbox)
- The sandbox (resource limits, the bounded read, the process-group kill, `unshare -rn`) moved from `bench_coding.py`
  to `benchmarks/sandbox.py` (`launch(cmd, cwd, timeout, ..., tmp=None)`), and `bench_agent.verify()` runs the
  repository a model edited through it: only `PATH`, the locale and its own `TMPDIR`, no network, 1 MiB of output, the
  whole tree killed at 120 s or a task's `verify_timeout`. `--self-test` proves a marker variable not arriving, a
  forked child gone after the timeout and endless output cut; `benchmarks/tests/test_bench_agent_sandbox.py` holds the
  same and more, and the recipes `bench.verify-env-scrubbed` and `bench.verify-kills-the-tree` are caught. Both lanes
  hash `sandbox.py`, so their `tool_sha256` changes (re-record with the lab baselines).

#### Added (2026-11-16, the graders in benchmarks/ have their own coverage floor)
- Hub pin 3c39fac6 -> 090ce458, whose `ci_tests.sh` measures `PYTHON_COVERAGE_EXTRA` trees with their own report and
  floor. `linux-x64.yml` passes `coverage-extra: 'benchmarks=88'`; `pyproject.toml` leaves `benchmarks/tests/` out of
  the measurement. Measured with the hub driver: the package alone 85.14 % (floor 60), `benchmarks/` 91.19 % (floor
  88); the package's floor no longer reads a number that `benchmarks/` could hold up.

#### Added (2026-11-15, a recipe that proves the in-image lane reaps, hub CON274)
- `bench.agent-tree-survives-timeout` drops the timed-out agent's process-group kill, and its test runs with
  `ORCHESTRANT_REQUIRE_REAPED=1`, under which `_gone` counts a zombie as alive. Its unmutated run therefore passes
  only where PID 1 reaps: in the hub's in-image lane, which starts the container with `docker run --init` since
  2026-11-15. Checked here: it bites in `pi-ci`, and the strict test fails under a Python PID 1 without an init.

#### Added (2026-11-15, the monitor reports frame age and dropped frames)
- The GStreamer capture counts the frames it delivers and the ones its two-frame queue drops unread, and stamps each
  frame (`frame_stats()`, also on `CameraCapture`); the start's first frame is not counted twice. `yolo-monitor`
  records each frame's age at read and its session summary prints `Frame age at read: p50 ..., p95 ...` and
  `Dropped frames: N of M the camera delivered`, or `not counted by this backend` for OpenCV. Tests: numbered frames
  offered faster than read give the newest last and dropped = produced - consumed; the summary lines for both
  backends; the tracker's age percentiles.

#### Fixed (2026-11-15, the rlimit tests in a rootless container)
- `TestCandidateRlimits` takes root as exempt from `RLIMIT_NPROC` only in the initial user namespace
  (`/proc/self/uid_map` is `0 0 4294967295`): the kernel checks `CAP_SYS_RESOURCE` there, so a rootless container's
  root is charged, and the probe read 160 tasks where the test expected 0. `CapEff` cannot tell, since a user
  namespace shows every capability. The whole suite passes in the Pi's `pi-ci` without a deselect.

#### Changed (2026-11-15, one context-overflow rule for the lab's lanes)
- `orchestrant/benchmark/failures.py`'s `classify_failure` decides whether a raised request is an `overflow` (a 4xx
  whose body says the prompt did not fit; never a 429, a 5xx or a rate limit, quota or billing body) or `errored`,
  reading an HTTP body once and keeping it. `bench_coding` and `bench_chat` drop their two copies of the rule;
  `bench_tools` had none, so such a 400 was `errored` there: it is now an overflow row, outside the denominator and
  counted as `overflow` in the summary, as in the other two lanes. `failures.py` joins the three lanes'
  fingerprints, so the lab baselines are re-recorded at the next lab session (owner decision). Tests in
  `tests/unit/benchmark/test_failures.py` and two tools cases; the coding tests read the shared rule.

#### Changed (2026-11-15, one frame slot for the camera and the Flet viewer)
- `orchestrant/pipeline/latest.py`'s `LatestSlot` is the "newest value, number, Condition" slot `FrameCapture` and
  `FletViewer` each wrote themselves. It needs no cv2, so `test_thread_safety.py` drives it from eight threads on the
  free-threaded leg too (the two classes' own tests still skip without cv2 and Flet), and a closed slot wakes its
  reader at once. `AGENTS.md` § 4 says so.

#### Added (2026-11-15, the scored lanes run over HTTP every week)
- `ai-regression.sh` runs `bench_chat`, `bench_tools` and `bench_coding --task-set classic` against the SmolLM2
  `orchestrant-serve` it already starts, and compares each report with itself; the tiny model's 512-token context
  overflowed every case. `ai_regression_verdicts.py --lab-dir` writes one verdict line per lane and turns the run
  red on a crash, a missing or empty report, a row in two states at once or an unclean self-comparison; no score
  is read. Tests and recipes `ai-regression.lab-double-state-accepted` and `ai-regression.lab-exit-code-unread`.

#### Fixed (2026-11-15, the agent timeout test in a container without an init)
- `test_partial_output_survives_a_timeout_and_the_tree_dies` counts a zombie as killed: the mutation lane's container
  runs Python as PID 1, which never reaps the killed grandchild, so `os.kill(pid, 0)` still found it (run
  43657675126). `bench.agent-edited-test-accepted` runs only the protected-test classes (28 s instead of 397 s).

#### Added (2026-11-15, recipes for the lab's verdict rules)
- Eight `bench.*` mutation recipes, each on an existing test: an errored attempt leaves the denominator, a call
  written as text fails a no-call case, agreeing repeats count once, a cut coding attempt is not wrong, the 50 ms
  decode floor, an edited protected test refuses the agent, the Wilson interval and the two-sided sign test.
  `AGENTS.md` § 5 asks a test and a recipe for each new verdict rule.

#### Added (2026-11-14, the shipped path benched; stage timers in the loop)
- **Two bench rows for the shipped model**: `detector_preprocess_stretch_1080p` (a 1920x1080 frame stretched to
  the RGB input) and `detector_decode_e2e_300x6` (the `[1, 300, 6]` rows decoded by the named layout), beside the
  letterbox and YOLOv8 rows; bench-history records them ungated like the others. First numbers on the Pi 5 in the
  CI image: 4.7 ms and 1.7 ms p50.
- **Stage timers in `yolo-monitor`**: `Detector.detect` returns `preprocess_ms` and `decode_ms` beside
  `inference_ms`, the loop times capture wait, draw and present, and `PerformanceTracker` keeps the last 10,000
  of each; the session summary prints p50 and p95 per stage. A ticking-clock test proves each stage gets one
  sample per frame; recipes `loop.decode-stage-untimed` and `tracker.stage-p95-is-median`.

#### Changed (2026-11-14, the describe engine leaves the cores to detection; two perf measurements)
- **`yolo-monitor --describe` decodes on one thread** unless `--describe-threads` says otherwise (owner decision).
  `GenaiEngine(..., threads=N)` lays `intra_op_num_threads` over the model's `genai_config.json` (GenAI's
  `Config.overlay`). Measured on the Pi 5 in the CI image: the detector took 238 ms per frame alone, 1157 ms beside a
  description on seven threads and 570 ms beside one capped at one thread.
- **`perf_host_run.py`**: the text run records `load_s` and `peak_rss_mb`, and `detector-describing` times the
  detector while a description decodes in the same process, as the monitor runs them; `quality-report.toml`
  declares both (a metric the Ryzen baseline lacks is not graded).
- Tests and recipes `genai.thread-cap-dropped` and `describe.threads-not-passed`.

#### Changed (2026-11-14, defaults written once; no power guess on a Pi)
- **One score threshold**: `DEFAULT_SCORE_THRESHOLD` (0.25) in `orchestrant/pipeline/constants.py` is the monitor's
  `--conf` default and `DecodeConfig`'s; the decoder's default was 0.5, which only tests used.
- **The CLI's camera size and rate are `CameraConfig`'s**, not a second copy of 1920, 1080 and 30.
- `DEFAULT_QUEUE_SIZE` and `DEFAULT_CAPTURE_INTERVAL`, read nowhere, are gone.
- **No power estimate without a power source or `KATAGLYPHIS_CPU_TDP_WATTS`** (owner decision): the 45 W desktop TDP
  scaled by CPU load read several times too high on a Pi, which has no RAPL. RAPL, Windows' and macOS' readings and
  a named TDP work as before.
- `tests/unit/test_monitor_defaults.py`; recipes `cfg.camera-default-retyped`, `cfg.power-guess-back` and
  `cfg.unread-constant`.
- **The loop reads `LoopFlags`**, a frozen dataclass of the nine flags it uses, built once in `build_context`
  (`LoopFlags.from_args`), not the raw `argparse.Namespace`; the loop tests build it instead of faking seven
  flags. Recipe `cfg.loop-flag-lost`.

#### Changed (2026-11-14, one set of telemetry strings; a detection has a type)
- **The OpenCV panel takes its text from the viewer's `ViewLabels`** (`draw.panel_rows` calls `format_labels`), so a
  window and a browser read the same strings; the panel's GPU and process rows now use the viewer's ` | ` too.
  `PerformanceMetrics.headroom_percent` replaces the three copies of `max(0, 100 - budget)` (panel, viewer,
  resource log).
- **A detection is `Detection`, a `TypedDict` of `bbox`, `score` and `class_id`** (`orchestrant/yolo/core/postprocess.py`):
  the decoders, `Detector`, the loop and the drawer carry it, so ty holds the field names, and the field ladders in
  `_draw_detection_boxes` (with its `# noqa: C901`) and `_update_tracks_if_enabled` are gone. The describer and the
  self-test read any mapping of those fields, as before.
- Tests: the panel rows equal the `ViewLabels` fields, and an overrun budget leaves no headroom; recipes
  `ui.panel-formats-its-own-text` and `ui.headroom-goes-negative`.

#### Changed (2026-11-14, preprocess, run and decode are wired once)
- `orchestrant/yolo/core/detector.py`: `Detector.load(session)` reads the input name, input size, stretch flag and
  output layout once (an unknown layout raises there, before any frame), and `detect()` preprocesses, runs and
  decodes one frame. The loop's `MonitorContext` holds a `Detector` in place of its five loose session fields, and
  `run_self_test` and the two-cats golden use it too; before, each assembled the sequence itself and a wrong stretch
  flag in one of them went unseen. `scripts/diagnostics/detector_parity.py` runs a bundle's `Detector` when it has
  one and keeps its own wiring for older bundles, command line and JSON unchanged.
- `tests/unit/test_detector_wiring.py` holds `preprocess(` and `postprocess(` to `core/detector.py`. Recipes
  `cv.detector-stretch-forced-off` (the golden fails) and `cv.postprocess-wired-twice`; `cv.layout-dropped-in-the-loop`
  and `selftest.image-stretch-flipped` now point at the `Detector`.

#### Added (2026-11-14, the detection loop as users run it is tested on every push)
- `tests/unit/detector/test_monitor_runs_two_cats.py` runs `run_yolo_monitor` with the shipped model on ModelANT's
  `two_cats.jpg` for four frames, once with `--no-display` and once with a viewer that has its own event loop (the
  two-thread arrangement Flet gets). It asserts both cats in every frame, four reads, four renders that carry each
  frame's detections, the camera released and exit 0; the Linux legs run it, as they need the model. Recipe
  `cv.viewer-told-no-detections`.
- `orchestrant/pipeline/capture/still.py`: `StillCamera` plays one picture as a camera and ends the run like Ctrl+C;
  the weekly `scripts/linux/language_e2e.py` loop check uses it instead of its own copy. `--source`, `--max-frames`
  and `--report` wait until the Pi baseline needs a user-facing command.

#### Changed (2026-11-14, `yolo-monitor` in five modules instead of one at its limit)
- `orchestrant/yolo/monitor.py` had 791 of 800 lines, `parse_args` 80 of 80 and `_run_detection_loop` 80 of 80, so the
  next flag or loop feature tripped a ratchet. Now `monitor.py` (150) holds the entry point and `resolve_ui`,
  `startup.py` the banner, model, camera, viewer and `build_context`, `loop.py` the context and the loop, whose body
  is `_process_frame` (46 lines; the loop 37), and `self_test.py` gains `run_self_test`. `parse_args` (25) calls
  `_add_camera_args`, `_add_model_args` and `_validate`; the flags and their order are unchanged. Every test patch
  and `scripts/linux/language_e2e.py`'s stand-in camera point at the module that now holds the name, and the
  recipes `cv.layout-dropped-in-the-loop` and `selftest.image-stretch-flipped` at theirs. `AGENTS.md` § 1 names the
  modules. Checked by hand once: a stand-in camera through `run_yolo_monitor` reaches the loop and ends clean.

#### Checked (2026-11-14, the uv lower bound stands)
- `uv.lock` is lock version 1, revision 5. uv's source sets `REVISION` to 3 up to 0.12.21 and to 5 from 0.12.22
  (`crates/uv-lock/src/lock/mod.rs` at those tags), and its lock format promises that a uv reading version 1 reads a
  higher revision. uv 0.11.3 syncs this lock with `--locked` on the Pi host, so `required-version = ">=0.11.3"`
  stays; the comment beside it says why. A relock to lock version 2 raises it in the same commit.

#### Fixed (2026-11-14, the Flet viewer forgets a closed tab)
- **A session leaves `FletViewer._sessions` when its pump ends**, so a long `yolo-monitor --web` run no longer keeps a
  page and about 30 controls per page load or reconnect. The desktop's "never opened" error reads its own flag,
  not the list.
- **The trend history adds one sample per stats refresh** (new readings from the monitor), not one per frame, so its
  120 samples span 120 readings instead of about 12.
- `tests/unit/test_flet_viewer.py` waits on each draw and on the event loop instead of fixed sleeps (17 tests in
  1.3 s in the arm64 image); an AST test keeps `time.sleep` out of it. Recipes `flet.closed-session-kept`,
  `flet.trend-sample-per-frame` and `flet.opened-window-reads-as-never`.

#### Fixed (2026-11-14, the Python detector samples like the contract on full-size frames)
- **`preprocess()` samples by ModelANT's `nearest_floor` on every frame size.** OpenCV 5.0.0's own nearest
  resize (`cv2.resize(..., INTER_NEAREST)`) picks other columns than `x * src // dst` for a 2304x1296 frame, the
  size of a 3 MP camera, stretched and letterboxed; Rust and C++ already index with integer maths. `cv2.remap`
  over cached whole-number maps is exact and costs about 0.2 ms more than `cv2.resize` per frame at 1080p in the
  arm64 image (an index take in numpy cost about 1.5 ms more). `tests/unit/test_preprocess_large_frames.py` holds
  2304x1296, 1920x1080, 1280x720 and 480x659 to an integer reference; recipes `cv.opencv-nearest-sampler` and
  `cv.sampler-rounds`, and `cv.bilinear-resize` points at the new call.
- The GPU log line and the temperature plot printed a double-encoded degree sign; `test_no_double_encoded_text.py`
  scans the tree for such text (recipe `ui.gpu-degree-double-encoded`).
- `bench/demo_pytest_benchmark.py` expects `result_format` in its report envelope.

#### Changed (2026-11-14, a stream's 200 goes out with its first token; owner decision)
- **`orchestrant-serve` sends a stream's 200, headers and role chunk with the first token**, not before
  `generate` starts. A failure before it (a GenAI error, a missing library, a native `RuntimeError`) now answers
  with its own status and JSON error, as a whole answer does (500 `generation_failed`, 503
  `library_unavailable`, ...); after the first token it stays an `error` event, then `[DONE]`. An answer without a
  piece still streams its role, finish and `[DONE]`. `failure_of` maps a failure the same way for both paths.
  Tests in `tests/unit/genai/test_server.py`; recipes `genai.serve-stream-status-sent-early` and
  `genai.serve-stream-error-after-token-unsent`.

#### Added (2026-11-14, the lab's report format has a number)
- **`result_format` (1) at the top of every lab report and the speed runner's**, from `RESULT_FORMAT` in
  `orchestrant/benchmark/client.py`. `bench_compare` and `contract --diff` refuse a number they do not know with
  both numbers named; a report without it predates the key and still compares. `schema_version` stays the
  provenance block's own number. The `--seed` half of the backlog entry needed nothing: no lane sends a seed (each
  records `seed: None`). Tests `test_result_format.py`; recipes `bench.result-format-unchecked` and
  `bench.result-format-unwritten`.

#### Fixed (2026-11-14, two CI legs the pytest-timeout and `answers.py` changes broke)
- **pytest runs without the project now carry `pytest-timeout` too.** Since `addopts` passes `--timeout=900`, a
  pytest without the plugin refuses with exit 4: the viewer job's two legs (`benchmarks.yml`) and 18 mutation
  recipes on `uv run --no-project --with pytest`. The viewer legs pin `pytest-timeout==2.4.0`, the lock's, and
  `test_viewer_job.py` holds every pytest there to it; the 18 recipes run through the hub's `recipe-pytest.sh`
  like the other 160.
- `test_bench_chat.py` expects `answers.py` in chat's `TOOL_FILES`.

#### Fixed (2026-11-14, a Ctrl-C or a raising grader no longer loses a lab run; owner decision)
- **Every finished row lands in `<output>.partial.jsonl` as it is measured**, in `bench_tools`, `bench_coding`,
  `bench_chat` and `bench_agent` (`RowLog` in `orchestrant/benchmark/client.py`, the speed runner's rule). A
  Ctrl-C ends the run through `run_candidates` without a report and names the side file; `write_report` removes
  it, so a leftover always means a cut run. Before, every lane held its rows in memory until the last
  candidate, so a Ctrl-C or one raise lost hours of measurement.
- **One attempt gives one row**: `_attempt` in `bench_tools.py` and `_attempt_row` in `bench_coding.py` take the
  call, the grading and the row out of `evaluate()` (266 -> 233 and 372 -> 293 lines), and a grader that raises on
  one odd reply fails that row with `the grader raised …`, in chat's `run_case` too.
- Tests: `test_lab_cut_runs.py`, three cases in `test_bench_tools_evaluate.py`; recipes `bench.row-log-dropped`,
  `bench.ctrl-c-keeps-no-file-name`, `bench.side-file-outlives-report` and three `bench.*-grader-raise-ends-run`.
  The tools lane's `tool_sha256` moved again (`tool_reply.py`), inside the same one re-record.

#### Fixed (2026-11-14, one odd reply no longer ends a tools run, and the lanes hash what grades them; owner decision)
- **`benchmarks/tool_reply.py` reads a tool call the same way for every grader** of the tools lane: `calls_of`,
  `call_parts`, `parse_args` and `reply_message`. A null or text `function`, a call without a name, arguments that
  are JSON but no object (`"null"`, `"3"`, a list), a non-list `tool_calls` and a null `message` are now a failed row
  with a reason; before, each raised in the grader after the HTTP call's `try` and cost the candidate's run.
  `_parse_args` moved there, so `bench_tools.py` shrinks to 1741 lines, and `_grade` and `grade_error_recovery`
  fall under the complexity limit, so their frozen rows go.
- **`answers.py` joins chat's and coding's `TOOL_FILES`, `stats.py` agent's, and `tool_reply.py` tools'**: each
  decides a row (chat grades through `from_body`, coding takes `thinking_share`, agent stores `pass_hat_k` and its
  interval). `benchmarks/tests/test_lab_declared_files.py` holds that every lab module these lanes import is hashed
  or on a short list that decides nothing, with a reason each. The four lanes' `tool_sha256` moved, as it had with
  this day's `mark_or_keep` and stream-reader changes: their baselines need one re-record, which the owner does.
- Tests: 16 malformed replies through `grade`, `grade_error_recovery`, `_message_hash` and `_call_key`; recipes
  `bench.tool-call-function-unchecked`, `bench.tool-args-not-object-accepted` and `bench.lab-module-unhashed`.

#### Added (2026-11-14, a hung test fails by its name; owner decision)
- **pytest-timeout joins the `test` extra**, and `addopts` carries `--timeout=900`: a test that hangs fails after 15
  minutes under its own name instead of running into the lane's time limit. `--timeout`, not a `timeout` ini key,
  because the windows-11-arm run overrides `addopts` and its offline wheel store has no pytest-timeout yet (hub
  CON238). The limit is generous for the riscv64 lane's QEMU.
- **The lock was made in the image, on 3.15**: `uv lock` builds the riscv64 git source of torchvision for its
  metadata, and only against the image's own torch 2.14.1+cpu (PyPI has no cp315 wheel), so the lock ran with
  `--no-build-isolation-package torchvision` and the image venv; it moved by pytest-timeout alone. What the image and
  the hub lack for that is hub CON272.
- Test: a nested pytest whose test sleeps past `--timeout=1` fails and names it; the suite's `addopts` hold a limit.

#### Changed (2026-11-14, the recipes and ty use the hub's Python; owner decision)
- **The mutation recipes run on the hub's pinned Python, in the CI image.** 126 of them ran
  `uv run --frozen --python 3.13 ...` on a bare runner, a Python no CI test leg runs: PyPI has no ORT or GenAI
  wheel for the pinned 3.15. They now call the hub's `linux/scripts/02-toolchain/python/recipe-pytest.sh [--extra NAME]... -- ARGS`, which
  syncs one venv per extras set and lock with the hub's `python_uv.sh` (its `DEFAULT_PYTHON_VERSION` from
  `PYTHON_VERSION` in `versions.env`, the chain's ORT in place of PyPI's) and runs pytest from the recipe's copy;
  the owner wants the hub as the one source of such scripts. No recipe names a
  Python any more. `package-license-mutations.yml` passes the hub lane's new `in-image: true`.
- **ty checks against 3.15**, the hub's pinned version, not 3.13. Its one new finding, `POINTER` of an `Any`-typed
  structure read as the deprecated string form, is gone: `_Pdh._Item` is typed as a `ctypes.Structure` class.
- Local runs on the Pi go through the image too (`pi-heavy pi-ci`), not the host venv.

#### Added (2026-11-14, the installed tarball must find the golden's two cats)
- **`--self-test --self-test-image` reports what it found**: `detections_on_image` and `detected`, in the shape of
  `tests/unit/detector/two_cats_golden.json` (class, score, box per detection). It used to print only a count named
  `detections_on_blank_frame`, also for an image; a blank frame keeps that key.
- **The clean-host job holds the installed Linux tarball to the golden**: it fetches `two_cats.jpg` over
  `scripts/linux/ai-regression.lock`, runs the tarball's own `yolo-monitor --self-test --self-test-image` on the bare
  runner and compares `detected` with the golden through the hub's `compare_detector_parity.py` (IoU >= 0.90, score
  within 0.05, nothing added or lost). A black frame proved only that a session runs.
- Tests: the image self-test against the golden in `tests/unit/detector`; recipe `selftest.image-stretch-flipped`.

#### Changed (2026-11-14, the OpenCV backend says what the camera agreed to)
- The open logs the negotiated FOURCC beside size and rate, and names the backend OpenCV chose
  (`getBackendName()`, for example "OpenCV V4L2"); `get_info` carries `fourcc` and no longer says "OpenCV
  DirectShow" on every OS. A build that cannot name its backend says "OpenCV". Nothing is asked for yet: whether
  MJPG must be requested waits for a measurement on a free camera (`BACKLOG.md`). Test with a fake
  `cv2.VideoCapture`; recipe `capture.opencv-says-directshow`.

#### Fixed (2026-11-14, a pipeline that ends before its first frame fails at once)
- `_start_pipeline` waited `GST_FRAME_QUEUE_TIMEOUT` (five seconds) for a first frame even after the reader thread
  had seen the pipe end. `_first_frame` now asks the queue every 50 ms and stops as soon as the reader has stopped,
  with a last look for the one frame it may have queued on its way out. Test with a gst-launch that is still there
  after the start-up wait and then closes its pipe without a byte; recipe
  `capture.first-frame-waits-out-a-dead-reader`.

#### Fixed (2026-11-14, a failed suspect recount no longer costs a finished lab run)
- **`compare_suspect.mark_or_keep`** runs the recount of the cases a control also fails; on any error it puts every
  row back as measured (the recount rewrites `passed` and `total` in place), prints the reason, and hands the writer
  `provenance.incomplete: ["suspect_cases"]` with `suspect_cases_error`. `bench_tools`, `bench_coding` and
  `bench_chat` write the report either way and then exit 1. Before, an exception there ended the run between the
  measurement and the write, and the rows were lost.
- Tests: `benchmarks/tests/test_bench_suspect_guard.py` (a raising recount in `bench_tools` and `bench_chat` still
  writes the rows and exits 1; a recount that fails half-way leaves the rows as measured); recipes
  `bench.suspect-recount-unguarded` and `bench.suspect-recount-half-applied`.

#### Fixed (2026-11-14, the GenAI commands name a native error and exit 2)
- **GenAI's config, tokenizer and prompt-size calls carry a kind too.** `og.Config` and `clear_providers` ran outside
  the load's error mapping, `og.Tokenizer` and `prompt_tokens`' `encode` outside any; a broken model directory left
  `orchestrant-chat`, `orchestrant-text` and `orchestrant-docs ask` with a traceback. Loading now fails as
  `model_load_failed` and counting the prompt as `generation_failed`, so every command prints
  `<command>: <kind>: <detail>` and exits 2.
- Tests: the fake GenAI fails at each load call, and each command meets a load, an encode and a decode failure.

#### Fixed (2026-11-14, every stream reader of the lab sees an error sent inside the stream)
- **`lanes` and the contract's `stream_usage` probe read through `answers.stream_chunks`.** The lane probe had its
  own parser that skipped an error chunk, so a failed stream became a row of tokens at 0.0 tok/s; it now lands in
  the row's `error` key, and `stream_once` still never raises. The contract probe counted the error chunk as a
  normal one and answered `no`; it answers `error`.
- **A lane's rate comes from `answers.decode_fields`**, with the speed tool's 50 ms floor: a burst of pieces has no
  rate (`decode_tok_per_sec` null, `decode_rate_note` says why) instead of thousands of tok/s. Lane reports change
  where a failure used to count as zero tokens, and the lanes tool's `tool_sha256` moves.
- Tests: six recorded transcripts under `tests/unit/benchmark/streams` (a usage chunk, `data:` without a space, an
  error object, an `error:` line, a cut stream, reasoning deltas) pass through all three readers; recipes
  `bench.stream-error-object-unchecked`, `bench.stream-error-line-unchecked` and `bench.lanes-rate-without-floor`.

#### Fixed (2026-11-13, a native GenAI error no longer ends the scene describer)
- **Every native call in `GenaiEngine.generate` is `generation_failed`.** `tokenizer.encode`, `GeneratorParams`,
  `set_search_options`, `create_stream`, `is_done` and `stream.decode` raised a bare `RuntimeError`, which the
  server answered as a 500 without a kind. They now go through `native()`, as `next_token` did; a `GenaiError`
  passes unchanged.
- **The describer survives any failure.** Its worker caught only `GenaiError` and `OSError`; any other error ended
  the thread with the wake set, so `idle()` stayed false and no scene was described again, silently. It now counts
  and logs every failure with its type, clears the wake in a `finally`, and passes its own stop to `generate`, since
  the engine-wide cancel is cleared when a run takes the lock.
- Tests: one fake-GenAI case per call site, a describer whose model fails once and then describes the next offer,
  and the run's own stop; recipes `genai.native-call-unwrapped`, `yolo.describe-without-its-own-stop`, and
  `yolo.describe-failure-kills-thread` updated. The CLIs' exit code stays in `BACKLOG.md`.

#### Changed (2026-11-13, `orchestrant-serve` answers busy and cancels a whole answer whose client left; owner decision)
- **503 `busy` with `Retry-After: 30`.** Up to 8 requests were admitted and 7 waited on the engine lock with no
  deadline. The server now owns the turn lock: a request waits for the model up to 300 s (`TURN_WAIT`), then gets
  503 `busy`. One request at a time reaches the engine, as before.
- **A whole answer stops when its client leaves.** Only a stream noticed a client that went away; a non-streamed
  request decoded its whole budget for nobody. After each token it now checks the socket (`client_left`: readable
  with nothing to read; bytes the client sent early are no close) and cancels its own run.
- Tests in `tests/unit/genai/test_server.py`, recipes `genai.serve-*`, two rows in `docs/source/language-models.md`.
  Sending a stream's 200 only with its first token waits for the owner (BACKLOG).

#### Changed (2026-11-13, the agent lane's environment is an allow-list; owner decision)
- **The agent no longer inherits every variable.** `opencode_env` started from `dict(os.environ)`, so a sweep that
  ran keyed backends handed each API key to an agent a small local model steers. It now starts from
  `AGENT_ENV_ALLOWED` (path, home, locale, temp, proxy and certificate variables, and the Windows basics) plus each
  variable the opencode config names as `{env:NAME}`. Test and recipe `bench.agent-env-inherits-everything`.
- **The agent lane's `tool_sha256` moves** with `bench_agent.py`; its baseline is re-recorded at the next run.
  `verify()` without limits stays in `BACKLOG.md`.

#### Changed (2026-11-13, the default score threshold is 0.25; owner decision, hub CON235)
- **`yolo-monitor --conf` defaults to 0.25.** It was 0.5 while the cameras, the app's bridge and the C++ detector
  used 0.25, the value measured at the cameras, so one picture gave different results per product. **A caller that
  relied on 0.5 passes `--conf 0.5`.** The shared contract replay and the golden comparison set their own
  thresholds and do not move.

#### Changed (2026-11-13, a named GStreamer backend is not replaced; owner decision)
- **`--backend gstreamer` no longer falls back to OpenCV.** When GStreamer cannot open the camera, the monitor ends
  with `Failed to open camera` and says that OpenCV was not tried, because the backend was asked for by name. Before,
  OpenCV took over behind a warning.
- **A test picture is no camera.** `autovideosrc` is gone from every platform's source table: without a camera it
  shows colour bars, and the monitor ran on those (seen in the CI image on 2026-11-13). macOS gets
  `avfvideosrc device-index=<N>` in its place, which was not run on a Mac.
- Tests: `tests/unit/test_capture_core.py` (new) and the table tests; recipes
  `capture.named-gstreamer-falls-back-to-opencv` and `capture.gst-test-picture-counts-as-a-camera`.

#### Fixed (2026-11-13, the GStreamer backend's start on Linux)
- **Each platform tries its own camera sources.** `--backend gstreamer` tried `mfvideosrc`, `ksvideosrc` and
  `dshowvideosrc` on every OS, ten pipelines each with a one-second sleep per try: on Linux thirty failed tries
  before the first useful one. The table is now per platform (`camera_sources` in
  `orchestrant/pipeline/capture/gstreamer.py`): Windows as before, byte for byte; Linux
  `v4l2src device=/dev/video<N>`, then `libcamerasrc` where `gst-inspect-1.0 --exists` finds it; `autovideosrc` last
  everywhere. `--camera N` now reaches `v4l2src`.
- **A pipeline that ended is not waited for.** The start waits on the process (`wait(timeout=1.0)`) in place of the
  sleep. In the CI image without a camera, twenty failed tries took about one second together (measured once).
- **A source without a camera number says so.** With `--camera 1`, `autovideosrc`, `libcamerasrc` and
  `dshowvideosrc` log that they open the default camera, not camera 1.
- **A lost camera says what its backend knows.** When gst-launch ends mid-run, `CameraLostError` carries
  `gst-launch exited with code <n>` and the last 300 characters of its stderr; before, only "delivered no frame".
- Tests with a fake `Popen` in `tests/unit/test_gstreamer_capture.py` (it had none of `open()`), six `capture.*`
  recipes. Not run: a real camera, and Windows beyond its unit tests. Two findings stay in `BACKLOG.md`: a start
  that still waits five seconds on a dead pipeline, and the owner's question about falling back to OpenCV.

#### Fixed (2026-11-13, a lab report outlives a failed provenance block)
- **A finished lab run is written even when collecting provenance raises.** `write_report` in
  `orchestrant/benchmark/client.py` called `provenance.collect()` unguarded after the measurement, so an exception
  there lost every row. It now goes through `collect_or_error`, as the speed runner does: the report is written with
  its rows and `provenance {"error": "<type>: <message>", "incomplete": ["provenance"]}`, then the tool prints the
  reason and exits 1. This holds for every tool that writes through it: `bench_tools`, `bench_coding`, `bench_chat`,
  `bench_agent`, `bench_embeddings`, `orchestrant-bench lanes`, `depth` and `contract`, and
  `scripts/linux/ai_regression_run.py`. One unit test makes `collect` raise, and the recipe
  `bench.provenance-failure-loses-the-report` proves it. `mark_suspect_cases` still runs before the write in
  `bench_tools` and `bench_coding`; that part stays in `BACKLOG.md`.

#### Changed (2026-11-13, a lower bound on uv)
- **`pyproject.toml` asks for uv 0.11.3 or newer.** `[tool.uv] required-version = ">=0.11.3"`: an older uv stops
  with `Required uv version ... does not match the running version` before it reads `uv.lock`. It is a lower bound,
  not the hub's pin, so a newer local uv keeps working. 0.11.3 is the oldest release seen reading the revision-5
  lock (`uv sync --locked` on the Pi host); the first release that reads it was not looked up. `uv.lock` is
  unchanged, and uv 0.13.7 in the CI image accepts it (`uv lock --check --offline`).

#### Changed (2026-11-13, the hub's hook pair)
- **A push runs the lint gates and the shell suites.** The hub pin moves from da9b23a to ed3d170, which holds the
  consumer hook pair: `git config core.hooksPath third_party/ANTfrastructure/shared/linux/templates/git-hooks`
  once per clone. A commit then checks what is staged in seconds; a push runs `scripts/linux/run-lint-gates.sh`
  and the new `scripts/linux/pre-push-checks.sh`. The wrapper loses its own stale-recipe loop, which the hub's
  gates do now. Owner, 2026-11-13: the hub pair is this repo's hook, and `.pre-commit-config.yaml` stays as the
  configuration for a run by hand, because the pre-commit framework cannot install beside `core.hooksPath`.

#### Changed (2026-11-13, MIGraphX is AMD's plugin module)
- **`--device migraphx` goes through AMD's plugin execution provider. It has not run with AMD's module yet.** Hub
  `ffdbcf1c` removed the in-tree MIGraphX provider from the ROCm image, so the old request found no provider. The
  module `libmigraphx-ep.so` is looked for under `$ORT_AMDGPU_EP_ROOT/lib` when that variable is not empty, then
  beside the loaded ONNX Runtime (`onnxruntime/capi/`), where the hub's builder puts it in an AMD package. It is
  registered once per process under the name `MIGraphX` and appended as one device with the option `device_id` and no
  other (`orchestrant/yolo/plugin_ep.py`, one row per plugin). Sessions, the self-test and ONNX Runtime profiles now
  say `MIGraphX`, no longer `MIGraphXExecutionProvider`; the device name stays `migraphx`. Owner, 2026-11-12: all
  four consumers move, the name is the hub's, and CUDA keeps its present loading.
- **A request that cannot load fails and says why.** No module: the places searched and the variable's value. A
  failed registration: the module and ONNX Runtime's reason. A device the module does not offer: the number it
  offers. `--device auto` skips MIGraphX where no module is on disk and goes on to the next provider in the other
  cases. A place that may not be read counts as holding no module, also before Python 3.14, where asking raises.
  An in-tree `MIGraphXExecutionProvider` in a runtime's list is no longer used.
- **The self-test reports `registered_plugin_eps` and `plugin_ep_errors`.** The hub's AMD bundle gate requires
  `MIGraphX` in the first. The hub also says AMD's registration fails without a GPU (HIP error 100). If that holds,
  the hosted AMD build stops at the gate and the second key gives the reason. AMD's registration without a card was
  not run.
- **Package proofs use the package's own module.** `orchestrant-smoke --ort-profile migraphx` fails when the module
  found is outside the bundle, and `scripts/linux/profile-gpu-candidate.sh` unsets `ORT_AMDGPU_EP_ROOT`: inside the
  ROCm image that variable names the image's copy.
- **The GPU inventory preflight checks `PYTHON_APP_PLUGIN_EP_API=1`.** It looked for the TensorRT marker the hub
  replaced, and stopped before any image was pulled.
- **Every package carries the module's licence texts.** No hub helper copies the image's `licenses/` tree into a
  Python bundle, so the 16 texts are tracked as `packaging/native-licenses/onnxruntime-ep-amdgpu-*` and shipped
  through `app.json`, as the NVIDIA texts are. They come from the source archives the hub pins, each checked against
  its SHA-256, by the rule of the hub's build, plus utf8_range's text, which libprotobuf links and the hub's rule
  leaves out. A native component row asks for all of them wherever the module is. A test fails when a hub pin of the
  plugin moves. `packaging/THIRD-PARTY-NOTICES.txt` is not regenerated: no package of the new form exists yet.
- **Proof.** Unit tests on a fake runtime for the search order, the option, the names, the single registration (also
  from eight threads) and each failure. Against the real ONNX Runtime, each case in a process of its own: no module,
  a file that is no library, the CPU provider's device through the plugin's append path, and in the arm64 image
  Qualcomm's plugin module registered as `MIGraphX`, which offers no device there. Twenty-three recipes (`amd.*`)
  hold the new branches. The hub pin moves from d66d390 to da9b23a, whose `verify_ort_profile.py` expects the new
  name.

#### Added (2026-11-12, ModelANT's decode cases are replayed)
- **The detector replays the nine decode cases of ModelANT's `inference-v1.json`.** The contract held four cases, all
  for preprocessing; since ModelANT a6eaca1 it also holds the five rules for end-to-end rows (a finite score at least
  the threshold, a class inside the range, finite corners in order, no overlap suppression, boxes cut to the frame) as
  raw rows with their expected detections. `tests/unit/detector/test_modelant_contracts.py` runs each through the
  production `postprocess`, in row order, and fails when ModelANT adds a case this file does not replay.
  `scripts/linux/ai-regression.lock` pins the five files at that commit; only the contract's checksum changed. Three
  recipes (`cv.contract-*`) hold the replay to suppression, to the row rule and to the cut.

#### Changed (2026-11-12, rows no detector of the family keeps)
- **An end-to-end row with no such class or with its corners swapped is dropped (owner, 2026-11-12).** AccelerANTgine
  dropped such rows, this decoder and OxidANT's kept them: a class past the name table got its number as a label, and
  swapped corners became a box of negative width. A row whose corners are equal, a point, stays, as it does in C++.
  A class that is no number, or a fraction under zero, is no class either: the bare cast made NaN class 0 on ARM and
  a negative number on x86, and -0.5 class 0 everywhere.

#### Changed (2026-11-12, hub pin, ruff 0.17.3 and ONNX Runtime GenAI 0.19.0)
- **The hub moves from 1f63914 to d66d390 (153 commits)** (owner, 2026-11-12: move all pins). CI already builds in the
  image and with the actions of the hub's `develop`; the pin decides which copy of the hub's scripts and gates this
  checkout runs.
- **Two pins follow, because the hub's `versions.env` is their source of truth:** `ruff` 0.17.3 (`pyproject.toml` and
  `.pre-commit-config.yaml`) and `onnxruntime-genai` and `onnxruntime-genai-cuda` 0.19.0, the release the image's wheel
  already is. `uv lock --upgrade-package` for those three with the hub's uv 0.13.7 under Python 3.14 moved exactly these
  three of the lock's 271 packages; that uv also writes the dependency markers in a shorter form, which is most of the
  lock's diff. On this host a sync from the new lock changes one installed package, ruff. The tree passes ruff 0.17.3
  unchanged.

#### Changed (2026-11-12, the detector takes its output layout from the model, once)
- **`yolo-monitor` decodes by the layout the model names, chosen when the session opens.** The decoder guessed the
  layout again from the shapes and values of every frame: boxes under 1.5 were taken for normalised ones, more than
  30 % of the rows with x2 below x1 turned every row into a centre box, and 85 or more columns meant objectness.
  `kataglyphis.output` now picks one of `xyxy_score_class`, `cxcywh_objectness_scores` and `cxcywh_scores_by_anchor`,
  the three names AccelerANTgine's detector maps, and `orchestrant/yolo/core/layout.py` decodes each by column position.
  `xyxy_score_class` rows get no overlap suppression; the two raw layouts keep it. The detector diagnostic, and with it
  the two-cats golden and the perf run, decode the same way; against a bundle built before this change, which has no
  `output_layout`, `scripts/diagnostics/detector_parity.py` still runs and lets that bundle's decoder guess.
- **An unknown `kataglyphis.output` value stops the start and names the value**, in `yolo-monitor` and in `--self-test`.
  An output too small for its named layout is an error too, not a guess.
- **A model without the key is decoded as before.** The guessing decoder is unchanged and the log says once at start
  that the layout is guessed; classification models and the pair and triplet forms still go through it.
- Ten `yolo.*` recipes and two `cv.layout-dropped-*` recipes hold the new branches.
- **Boxes are cut to the picture, and a row that is no number is dropped (owner, 2026-11-12).** OxidANT's detector
  always cut its boxes to the frame; here and in AccelerANTgine a box could reach past the edge. The monitor, the
  self-test and the diagnostic pass the frame's size and get boxes inside it. A NaN score or corner passed the threshold
  test and then stopped the decode with a `ValueError`; such rows are skipped, as the other two detectors skip them.

#### Changed (2026-11-12, the local gates see stale mutation recipes)
- **`scripts/linux/run-lint-gates.sh` checks the mutation recipes first.** The preprocessing rewrite of c36b10a moved the
  line two recipes named; the local gates passed and CI's mutation gate failed after the push. The hub's
  `verify_mutations.py --stale-check` takes a tenth of a second per manifest and runs before the gates now. `core.<pid>`
  and `vgcore.*` files are ignored.

#### Fixed (2026-11-12, the notice after the image's ONNX Runtime 1.31.1, and a test's Windows file)
- **The third-party notice names `onnxruntime-dnnl` 1.31.1 on `linux-x86_64`.** The hub's image ships that wheel since its
  November round, so the package check failed on every push. 1.31.0 and 1.31.1 carry byte-identical `LICENSE` and
  `ThirdPartyNotices.txt` (sha256 `2f07c727...` and `143764b9...` at both upstream tags and in the built package) and the
  same licence metadata, so the row moves by hand; the built `linux-x86_64` tar.gz passes the check against it.
  The `linux-aarch64` (`onnxruntime-webgpu`) and the `windows-x64` and `windows-arm64` (`onnxruntime`) rows follow, as
  run 43202366785's packages name 1.31.1 too. The two DirectML rows stay at 1.31.0 until their candidate packages say
  otherwise.
- **The capture test for gst-launch's stderr file passes on Windows.** It asked for an `io.IOBase`; a `TemporaryFile`
  there is a wrapper around one. The code under test was right on both.

#### Changed (2026-11-12, the Flet viewer's numbers)
- **`yolo-monitor --ui flet` updates its labels and trends five times a second, not once per frame.** Each update set
  every label, rebuilt five trend lines and had Flet diff and send the page, 30 times a second for numbers nobody reads
  that fast. The picture is still drawn for every frame.

#### Fixed (2026-11-12, one box per object, and thinking nobody streamed)
- **A raw YOLO head gives one box per object.** `[1, 4 + classes, anchors]` outputs (a YOLOv8 export without its
  end-to-end head) were decoded without non-maximum suppression, so one cat came back once per anchor that saw it. The
  boxes of one class that overlap by more than 0.45 IoU are one object now; an end-to-end model's six-column rows are
  left as they are.
- **Reasoning a server counts and never streams no longer inflates the decode rate.** `reasoning_tokens` in the usage
  without a reasoning delta or a `<think>` were decoded before the first token the client saw, yet counted into the
  window after it: 400 hidden tokens and a 20-token answer in half a second read as 838 tok/s. The row keeps them as
  `hidden_reasoning_tokens`, its decode rate and the pooled one leave them out, and its wait for the first token is no
  prefill rate.

#### Fixed (2026-11-12, a document search count below one)
- **`orchestrant-docs search` and `ask` refuse `--top-k` below 1** with exit code 2. SQLite reads a negative `LIMIT` as
  none, so `--top-k -1` returned every matching chunk, and `--top-k 0` returned none, which read like an index without
  the answer; both ended with exit code 0.

#### Fixed (2026-11-12, stopping a scene description)
- **`yolo-monitor --describe` ends at once when a description is running.** The worker cleared its wake event after the
  cancelled description returned, which erased the wake `stop()` had just set: it parked for ever, and every exit waited
  the whole 5 s join. A failed description is also asked again at the next interval; it counted as described, so an
  unchanged scene was never asked about again.

#### Fixed (2026-11-12, lanes behind a key)
- **`orchestrant-bench lanes` sends what a lane's registry entry asks for.** Its probes built their own request with only a
  `Content-Type`, so a backend with `api_key_env` (every `lab-*` entry) answered 401, and `request_extra` such as
  `enable_thinking: false` reached `speed` but not `lanes`. `--lanes <backend name>` and `--batching --backend` now send
  the entry's key, headers and extras; a full `name=URL,model=MODEL` spec sends none, as before. A missing key stops the
  run and names its variable.

#### Fixed (2026-11-11, camera capture, yolo-monitor, bench failures)
- The GStreamer capture reads whole frames. It took one `read` per frame from `gst-launch`'s pipe,
  and a pipe hands over 64 to 256 KiB at a time, so a 1920x1080 frame (6 MiB) never arrived on
  Linux and the backend fell back to OpenCV after its timeout. The reader now reads until the frame
  is full; a short read is the pipe closing.
- Every GStreamer pipeline ends in `video/x-raw,format=BGR` at the reader's width and height. The
  fallbacks that relaxed size or format let the camera's own format through, which the reader
  sliced as BGR.
- `gst-launch`'s stderr goes to a temporary file instead of a pipe nobody drained: with `GST_DEBUG`
  set, the full pipe stopped the stream.
- `yolo-monitor` stops when the camera does. A failed read used to spin the loop at full speed
  with one warning each turn, and the window could not be closed; now it retries for 5 s (a closed
  device: not at all) and exits 1. An error inside the loop exits 1 too, where it returned 0.
- "Frame Budget Used" is measured against the camera's own frame rate, not the loop's. The loop's
  rate contains the inference, so the budget could never pass 100 %: 60 ms inference on a 30 FPS
  camera read as 86 %, and is 180 %.
- An end-to-end model with a dynamic row count decodes at one to five rows (they were read as class
  scores or turned on their side) and at none (`np.max` of an empty array ended the session).
- `orchestrant-stream` shows every tab the newest frame. Its queue gave each frame to one tab,
  oldest first, and a slow tab ran ten frames behind. The camera is stopped and closed on exit and
  before a restart, and a restart that fails is retried instead of ending the capture thread.
- `orchestrant-bench speed`: a server error sent inside a stream (`error:` or `data: {"error": …}`)
  is an error row, as in `depth`; it was a completed request with 0 tokens. An HTTP error row
  carries the response body. A reply without `usage` that was not streamed is no longer "1 token
  (estimated)". A run in which every request failed still writes its report and exits 1.
- The correctness probe reads `finish_reason` and the reasoning field. A reply the budget cut is
  `truncated`, not wrong, when its thinking sat in `reasoning`/`reasoning_content` or carried no
  `<think>` tag, and `content: null` no longer ends the run before the report is written.

#### Changed (2026-11-11, input blob)
- The detector's input blob is built with one lookup per pixel into its final layout: 3.3 ms
  instead of 10 ms for 640x640 on a Pi 5 (6.3 ms plus the copy ONNX Runtime made of the transposed
  view), with the same floats.

#### Fixed (2026-11-04)
- riscv64: the document test accepts the real wheel honouring the schema on a leg that does not require it, and the
  preprocess timing skips where OpenCV has no wheel.
- The Windows arm64 test stage carries `orchestrant/documents/extract.py`, which `nas_census.py` loads by path; without it
  `test_nas_census.py` could not be collected on `windows-11-arm`.

#### Security (2026-11-04)
- Move hydra-core to 1.3.8 (Dependabot #146: unsafe PyYAML loading through the legacy target blacklist). Only its lock
  entry moves. The third-party notice's rows follow by hand: the wheel's license text and metadata are unchanged, and each
  package lane checks the notice against its bytes. GPU packages stay unproven until their next owner-dispatched round.

#### Added (2026-11-04, embedding candidates measured)
- **`bench_embeddings.py` grades ten German document triples apart from the English five**, and reports `throughput` in
  texts per second; `--query-prefix` and `--passage-prefix` serve models that ask for them. The English keys and lines are
  unchanged. The candidates' first figures, and what fifteen triples cannot show, are in
  [`nas-document-ai.md` § 10](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/docs/nas-document-ai.md#10-embedding-candidates-measured-2026-11-04). The default
  model is unchanged, and the choice stays the owner's.

#### Changed (2026-11-04, a too-small runner)
- **A job the hub's `prepare-linux-ci-host` refused for runner disk re-runs alone** (`retry-disk-refusal.yml`, hub CON216). Any other
  failure stays failed. `On request`, `release.yml` and GPU candidate lanes are not named, so they never re-run.

#### Added (2026-11-04, language tasks, documents and scenes)
- **`orchestrant-text`: classification, entities, summaries and translation, German and English** (LAI-P4), each answer
  bound by a closed JSON schema on the chain GenAI and checked again. An entity the text does not contain is rejected, a
  document over the context is cut and says so, and a failed answer is a named error.
- **Documents are data** (`genai/untrusted.py`): document text stays out of the system message, in a fence it cannot
  close, with the model's control tokens split. A source that reads like orders is withheld or flagged. This does not make a
  model immune: with the poisoned source let back in, SmolLM2-135M followed it.
- **`orchestrant-docs`: the first slice of the NAS document AI** (LAI-P3): a read-only walk into a local SQLite FTS5 index,
  search, and answers with checked citations. The share is a path argument. An empty, unreadable or cut walk cannot purge the
  index. OCR, images and embeddings remain open.
- **`yolo-monitor --describe`** (LAI-P5): a sentence about the detected objects, in its own thread. `--self-test-image` runs
  the self-test on a real image.
- **`scripts/linux/language_e2e.py`**, run by `ai-regression.sh`. The tiny model proves the plumbing, not the quality, and
  no quality figure exists for any of this.

#### Changed (2026-11-04, the census's extractors)
- **`benchmarks/nas_census.py` loads its extractors from `orchestrant/documents/extract.py`**, by path, so it still runs on a
  bare Python; a test runs it under `-I -S`. Office members are now read with a 256 MiB bound. `yolo/monitor.py` hands its
  resource log to `yolo/resource_log.py` and stays under the file-size limit.

#### Fixed (2026-11-03, a card without a CUDA kernel)
- **A card the NVIDIA packages have no kernel for gets a message, or the CPU.** `yolo/cuda_probe.py` runs a one-`Relu`
  model on CUDA before the real session. On `cudaErrorNoKernelImageForDevice`, `--device cuda` fails naming the card
  and its compute capability, and `auto` moves on. Both used to create the session and stop on its first node. Every
  other probe failure stays for the real session to report. Seen on an RTX 2080 (compute capability 7.5) with the
  images' `86;87;89;120`.

#### Changed (2026-11-03, allow debt)
- **`yolo.ui.draw.draw_stats_panel` draws from row lists**, with its output pixel-identical over 400 random inputs against
  the old body, and **`yolo.monitor.build_context` delegates its start-up steps**. Both are public now, have tests
  (`test_draw_stats_panel.py`, `test_monitor_build_context.py`, which also passed on the old body) and left
  `function-size.allow`.
- **Four files leave `file-size.allow` by their named seams.** `benchmark/served_models.py` takes the model files and
  drivers from `provenance.py`, with their tests; `benchmarks/bench_chat_cases.py` takes the cases and graders; and
  `benchmark/contract_cli.py` takes the check table and the command line. `bench_chat` and `contract` hash the new
  file too, so their next comparison prints `BENCHMARK SOURCE CHANGED` once. `test_bench_tools_multi_turn.py` takes
  three classes from `test_bench_tools.py`.
- **`bench_coding.ask` reads its stream through `bench_coding_stream.StreamReply`**, leaving the size and complexity
  freezes; `bench_coding` hashes that file too.

#### Added (2026-11-03, DirectML parity)
- **`scripts/diagnostics/detector_parity.py --device directml`** is the documented check for the DirectML packages.
  Without `--gpu` it uses the package vendor's adapter, through the monitor's new `yolo.cli.default_gpu`.

#### Fixed (2026-11-03, MIGraphX hang)
- **MIGraphX no longer waits without end on an AMD GPU that does not answer.** `yolo/hip_probe.py` copies four bytes
  to the selected GPU in a child process first. After 30 seconds `--device migraphx` fails with a message naming
  `--device cpu`, and `auto` moves on to the next provider. Seen under WSL on the RX 9070 XT, hub CON202.

#### Changed (2026-11-03, quality regressions)
- **`host_info.py` carries no `# nosec`.** Its probes catch only what a missing or malformed `/proc` file,
  `platform` or psutil raises, so an unexpected error now surfaces; `top_cpu_processes` also survives an
  unlistable `/proc`. `tests/unit/benchmark/test_bench_host_info.py` proves both.
- **The benchmark helpers split out of oversized functions are annotated**, and `stream` and `has_gpu` became
  keyword-only there; `speed_cli.py` takes the speed parser, which keeps `openai_api.py` under 800 lines.
  The `serve` fixture types its engine as `Engine` and drops its `noqa`.

#### Changed (2026-11-03, detector model)
- **The detector model is `deim_dfine_n_coco-v2`.** v1 finds nothing on DirectML, where MatMul of a matrix by a
  1-D vector computes wrongly (hub CON220).

#### Changed (2026-11-02, perf-host)
- **The detector's default thread count is the usable CPUs but one, at most 8**, not ORT's own count, which
  ignores the affinity mask. `--threads 0` or `intra_op_threads = 0` keeps ORT's default.

#### Added (2026-11-02, perf-host)
- **`quality-report.sh --perf-host` latencies** in `quality-report.toml`, with
  `scripts/linux/perf-host.sh` and `perf_host_run.py`, and a tracked `perf/baseline-<cpu>.json`.

#### Changed (2026-11-02, AGENTS.md matches the tree)
- **The lint gates hold it there.** `run-lint-gates.sh` and `lint-gates.yml` run the hub's
  `verify_agents_drift.py`.
- **`AGENTS.md` section 5 names every console script, every workflow and `--perf-host`.**
  `BACKLOG.md` lists LAI-P3, LAI-P4 and LAI-P5.

#### Fixed (2026-11-02, Windows arm64)
- **The staged arm64 tests carry the detector suites' inputs.** `Stage-Arm64Tests.ps1` now stages the
  hub's data fetcher and detector comparator and `models.lock`; `tests/unit/detector/` errored at setup
  without them on `windows-11-arm`.

#### Changed (2026-11-02, duplication)
- **Shared Windows helpers replace copied script and suite setup.** `scripts/windows/Initialize-HubScript.ps1`
  owns the strict-mode, checkout, hub and module prologue, the one-file lookup and the pending-then-move
  publication. `scripts/windows/tests/WindowsSuite.Fixture.psm1` owns suite setup, fixture copies and the
  result verdict, and `using module` makes a missing fixture fail at parse time.
  `SharedScriptHelpers.Tests.ps1` tests both directly in `windows-directml.yml`. DirectML's MSI fixture Four new recipes in `package-license-mutations.json` prove that suite bites.
  now takes its payload from the ZIP and MSIX member list, so `Write-Msi -DuplicateRuntime` became
  `-NestedRuntime`, and it stops on a missing fixture file.
- **Benchmark pages link one owner instead of quoting it.** The chat and depth rows live in the campaign's
  P7.7 and P7.2 tables, the paired rule in `benchmarks/README.md`, and the first upgrade check's command in
  its `MANIFEST.md`. The manifest's internal repetition stays: `benchmark_results/` is historical evidence.

#### Changed (2026-11-02, one owner per fact)
- **The COCO names and the default model's file name have one owner each.**
  `orchestrant/yolo/core/coco-classes.txt` is the hub's `coco-classes` copy, held by the
  shared-config check, and `constants.py` loads it. `orchestrant.paths.default_model_name()`
  reads the `.onnx` row of `models.lock` (`MODEL_NAME` is gone), `packaging/app.json` ships the
  lock and everything it names through the hub's `lock` data row, and the package checks and
  CI read the same rows. An install with neither a lock nor `ORCHESTRANT_MODEL` now says so.
  New suite `tests/unit/test_model_lock_name.py` and three `model-name.*` recipes.

#### Added (2026-11-01, CV)
- **ModelANT inference-v1 and a two-cats golden in the test legs.** `tests/unit/detector/`
  fetches `inference-v1.json` and `two_cats.jpg` at ModelANT `78d10cfa` (new row in
  `scripts/linux/ai-regression.lock`) and the model from `models.lock` with the hub's fetcher,
  replays all four contract cases against `preprocess()` and compares a CPU run with the tracked
  `two_cats_golden.json` through the hub's `compare_detector_parity.py` (IoU at least 0.90).
  `scripts/linux/ci_tests.sh` sets `ORCHESTRANT_REQUIRE_MODEL=1`, so GIL legs off riscv64 fail
  rather than skip without them. Six `cv.*` recipes in `package-license-mutations.json` (channel
  swap against the golden and the contract, truncated letterbox, bilinear resize, dropped thread
  count from the CLI and from config) bite.
- **`yolo-monitor --threads N` and `--config <toml>`** (`[onnxruntime] intra_op_threads`) set
  ONNX Runtime's intra-op thread count; `create_session` takes `intra_op_threads`. 0 keeps ORT's
  default.

#### Fixed (2026-11-01, CV)
- **Preprocessing matches ModelANT's inference-v1.** The letterbox rounds its content size half
  up instead of truncating (`letterbox_rounded_content` failed), both modes sample the nearest
  pixel as the contract does instead of OpenCV's bilinear default, and a letterbox whose rounded
  axes differ returns an (x, y) scale.

#### Added (2026-11-01, language models)
- **`seed`, `json_schema` and `stop` in `GenerationOptions`**, forwarded by `orchestrant-chat`
  (`--seed`, `--json-schema`, `--stop`) and `orchestrant-serve` (OpenAI `seed`, `response_format`,
  `stop`). A GenAI without llguidance answers `json_schema_unsupported`. Tests on the tiny model
  (GenAI required on Linux), a fake GenAI module on every leg, and four `genai.*` mutation recipes; five existing ones follow the refactored engine.
- **Real-model contract test.** `ci_tests.sh` fetches SmolLM2-135M from `llm.lock` and ModelANT's
  text-generation-v1; `tests/unit/genai/test_contract.py` asserts its exact ids and `Paris`.
- **`orchestrant-serve --cors-origin` and `--api-key-env`.** OPTIONS answers 204 with CORS headers
  for the named origin; a wrong or missing Bearer token answers 401.

#### Changed (2026-11-01, language models)
- **`orchestrant-serve` hardening.** An unknown model answers 404 `model_not_found`;
  `max_tokens: Infinity` 400 `invalid_options`; a budget over the context 400
  `context_length_exceeded` (was `invalid_options`); a GenAI `RuntimeError` 500 `generation_failed`;
  a failed stream ends with an error event and `[DONE]`. A client that leaves cancels only its own
  run, at most 8 requests are handled at once and the socket timeout is 30 s.
- **The `onnxruntime-genai` smoke check decodes.** It compares greedy token ids with the
  `fixture.json` of the model `ORCHESTRANT_SMOKE_GENAI_MODEL` names, instead of checking attributes.

#### Added (2026-11-01)
- **Linux test legs fail below 60 % package line coverage.** `linux-x64.yml` and `linux-arm64.yml`
  pass `coverage-min: '60'`, so every GIL and free-threaded leg prints `(minimum 60%)`.
- **25 recipes on the GenAI engine, the server and YOLO pre/postprocessing.**
  `tests/unit/genai/test_engine_fake_genai.py` drives `GenaiEngine` over a fake
  `onnxruntime_genai` module; with the server's `FakeEngine` tests, new `infer_input_size` and
  85-channel postprocess tests, it catches every `genai.*` and `yolo.*` mutant in
  `package-license-mutations.json`.
- **`ai-regression.yml`, weekly and on dispatch, in `:latest`.** `scripts/linux/ai-regression.sh`
  probes `orchestrant-serve` with `orchestrant-bench contract` on the hub's tiny GenAI model and
  SmolLM2-135M, replays ModelANT's text-generation-v1 case and runs the two-cats detector check; it
  fails on an `error` answer, a failed replay or a failed detector check, records the other answers
  ungraded and stores p50/p95 as bench-history key `ai-regression-x64`. New
  `ai_regression_verdicts.py` (stdlib, six `ai-regression.*` recipes), `ai_regression_run.py` and
  `ai-regression.lock`. See `docs/source/language-models.md` § The weekly AI regression run.
- **`linux-x64.yml` feeds bench-history.** Its `bench-history` job compares each leg's hot-path
  timings with earlier develop runs (`hot-paths-x64-gil`, `hot-paths-x64-free-threaded`), ungated;
  `bench/` writes `logs/test-results/bench/orchestrant-hot-paths-<flavour>.json`, which the
  test-report artifact carries.

#### Fixed (2026-11-01)
- **A prompt plus budget over the model's context answers 400.** `GenaiEngine` turns GenAI's
  refusal into `GenaiError` `invalid_options`; before, the `RuntimeError` escaped and
  `orchestrant-serve` closed the connection without a response.

#### Changed (2026-11-01)
- **The size and complexity freeze files hold 34 rows, down from 56** (function-size 19 → 9,
  file-size 12 → 11, code-complexity 25 → 14), by splitting the code; no budget rose.
  `openai_api.py` drops under 800 lines: the hardware block and `top_cpu_processes` move to
  `orchestrant/benchmark/host_info.py`, the console table to `speed_table.py` and the prompt set
  to `speed_prompts.py`, all three now in `SPEED_TOOL_FILES`; `print_table`, `benchmark_chat` and
  `main` call smaller helpers. `bench_embeddings.run`, `bench_sweep.sweep`,
  `bench_compare.normalise`, `tools_opencode.translate_expect`, `nas_census.extract_xlsx_text`,
  `lanes.stream_once`/`main`, `viewmodel.format_labels` and `monitor._log_periodic_metrics` split
  the same way, and `format_labels` loses its C901 suppression. Two new `test_nas_census.py`
  cases pin the xlsx member-missing (`""`) and corrupt (`None`) results.
- **`quality-ratchet-mutations.yml` proves a frozen budget can only shrink.** Its three recipes
  grow `bench_compare.compare` by a line, `bench_tasks.py` by two and
  `bench_agent.old_name_uses` by one path, and `scripts/linux/tests/test-quality-ratchets.sh`
  (the hub's `verify_code_size.py` and `verify_code_complexity.py`, as `lint-gates.yml` runs them)
  must fail each.
- `quality-report.toml` declares the three bench-history artifacts (`hot-paths-x64-gil`,
  `hot-paths-x64-free-threaded`, `ai-regression-x64`) as `benchmark` outputs, so fleet-health reads
  their newest develop verdicts.
- **PowerShell complexity is strict on push and PR.** `Stage-Arm64Tests.ps1` copies the compiled
  modules' sources and removes setuptools' launcher stubs in two helper functions, so
  `scripts/windows` has no unit over the hub's limits (it had one, the script at cyclomatic 17), and
  `powershell-quality.yml` passes `strict: true` outside a measuring dispatch. The staged tree is unchanged.

#### Fixed (2026-11-01)
- **The arm64 device run stages what the new GPU-profile tests read.** `Stage-Arm64Tests.ps1` copies
  every `.github/workflows/*.yml` and `orchestrant/yolo/providers.py` into the test tree; the
  workflow and ORT-profile tests added on 2026-10-31 failed 34 cases on windows-11-arm without them.

#### Fixed (2026-11-01)
- **Ruff findings 5 -> 0 and ty diagnostics other than unresolved imports 126 -> 24** in the hub's
  `python-static.sh` (unresolved imports stay at 169, all optional dependencies). The bench task,
  case and tool tables and `evaluate`'s rows are annotated as dict lists; the AMD backend takes an
  `_AdlSource` protocol that `_AdlApi` and the test double both satisfy; the frontend lab summary
  narrows its optional core counts; HTTP handler stubs override `log_message` with its real
  signature; tests pass a real `Message` to `HTTPError`, record calls in small classes instead of
  function attributes, and narrow optional regex, spec and string results before use.
  `build_support/` gets an `__init__.py` and four shebang scripts their executable mode.
- `[tool.ty.environment] extra-paths` names `benchmarks` and `benchmarks/tests`, the directories the
  bench tests put on `sys.path`, so ty resolves `bench_compare` and `test_bench_compare` (unresolved
  imports in the static lane 181 -> 178; every remaining one is a third-party package).

#### Added (2026-10-31)
- **`scripts/linux/quality-report.sh`** runs the hub's `quality-report.sh` on this checkout; the
  tracked `quality-report.toml` declares the docs build list, lane outputs and repo metrics it reads.
  The code-quality-report workflow sets `quality-report: true`, so every push and PR is graded against
  the newest successful develop record and uploads `code-quality-measurements`.
- **Security audit lane and enforced `sha-pin`.** `security-audit.yml` calls the hub's lockfile audit on push, PR, Mondays and dispatch; the lint gates arm the hub's `sha-pin` workflow convention.
- **`pytest bench/` gates the Linux x64 test legs** through the hub's `bench-gate: true`, which
  replaces the best-effort `bench/demo_pytest_benchmark.py` run.

#### Changed (2026-10-31)
- **`bench/` drops pytest-benchmark for plain pytest timings.** pytest-benchmark 5.3.0 fails with
  `AttributeError: _nodeid` under the locked pytest 9.2.0; it leaves `pyproject.toml`'s `test`
  extra and `uv.lock`. `bench/demo_pytest_benchmark.py` now times the detector preprocess, the
  YOLO decode and `orchestrant-serve`'s request check, asserts their outputs, and writes an
  `orchestrant-bench` report to `ORCHESTRANT_BENCH_JSON` (default
  `logs/bench/orchestrant-hot-paths.json`). `uv run pytest bench/` collects it through
  `python_files`. `orchestrant.genai.server.parse_request` is the handler's body check, now
  callable on its own. See `docs/source/getting-started.md` § Hot-path timings.

#### Added

- Select one Linux GPU tuple or Windows GPU vendor; isolate overlapping reusable workflow calls with validated invocation scopes.
- Scope Linux and Windows GPU uploads and their downstream checks to the current run attempt, with replacement disabled.
- Allow the Linux GPU inventory and Windows DirectML candidate workflows to be called by other workflows, with hardware profiling still opt-in.
- Add an on-request Windows x64 DirectML candidate with distinct package names and an optional
  hardware profile on a self-hosted runner. The candidate is not a release and a hosted build
  does not establish that model operators ran on a GPU.
- Add a separately labelled, ZIP-only DirectML inventory mode to gather the next round's
  notice inputs before building verified installers; it does not bypass the candidate gate.
- Check explicit CPU inference in each DirectML bundle and its package startup tests,
  including that the report uses only the CPU provider and the bundled model and runtime.
- Verify the DirectML package's ONNX Runtime core, Python extension and provider DLLs
  against one wheel and compare their bytes in the finished ZIP, MSI and MSIX.
- **Language models on the chain GenAI (LAI-P1, P2).** `orchestrant/genai/` follows the family's text
  contract over the GenAI wheel, with streaming, cancel and the speed figures. `orchestrant-chat`
  streams an answer to stdout; `orchestrant-serve` is an OpenAI-compatible server over one model
  directory, which `orchestrant-bench` measures as the hub's `chain-genai` backend.
  `resources/models/llm.lock` pins ModelANT's SmolLM2 release. The suites decode the hub's tiny
  GenAI model. ANTfrastructure moves to 239545e8, whose `backends.json` names `chain-genai`.
  See `docs/source/language-models.md`.

#### Fixed

- Profile the Linux GPU candidate's DEB and AppImage as well as its TAR, so a
  provider failure in a finished format fails the hardware check.
- Linux GPU hardware checks now profile the normal YOLO provider selection as well as
  explicit selection, and reject a default that falls back to CPU or another provider.

- The riscv64 lane's packaging finds the cross Python headers again: the hub pin moves to
  `2129ce53`, which looks under the sysroot's `usr/local/include`, where the image's Python 3.15 lives.
- The riscv64 lane's packaging venvs sync for the host again: the hub pin moves to `e19c24df`,
  which sets the riscv64 cross environment only around the target wheel build, so line-profiler's
  sdist no longer compiles for riscv64 and links with the host `g++`.

#### Changed

- Add `yolo-monitor --device` to force CPU or require CUDA, MIGraphX or DirectML without
  silently falling back to another provider; the existing automatic selection stays the default.
- Select ONNX Runtime's MIGraphX provider for AMD GPUs and report available and active providers
  separately in the model self-test.
- Move the benchmarks job to setup-uv v10.3.2 and the ollama service image to the digest of
  ollama 0.40.12.
- Move Flet and flet-web to 1.0.5, in the frontend extra and the benchmarks viewer job, and drop
  the `fastapi<0.145` cap: flet-web 1.0.5 passes `root_path` instead of the removed
  `openapi_prefix` (flet-dev/flet#6984), so the web server builds on FastAPI 0.162.
- Refresh `uv.lock` (Renovate lock maintenance): 43 entries move, among them pandas 3.1, starlette
  1.10, sqlalchemy 2.1.6, mlflow 3.17.2 and line-profiler 5.1. IREE, ONNX Runtime and GenAI stay at
  the hub's pins; fonttools, hydra-core, protobuf and win32_setctime stay at the versions the
  third-party notice lists until a package round regenerates it.
- Regenerate `THIRD-PARTY-NOTICES.txt` from the first green round of all four package lanes:
  the Windows packages now ship pillow 13.0.0.
- Ship `THIRD-PARTY-NOTICES.txt` at the root of every package (#21): each bundled Python
  distribution with its license and the in-package paths of its own texts, and each native
  component outside `site-packages` with its license and source. `scripts/third_party_notices.py`
  generates it from built packages and `packaging/third-party-native.toml`; four wheels that ship
  no license text (Cython, flatbuffers, loguru, antlr4) get their upstream texts in `licenses/`.
  The inventory shows the Windows packages carry the chain FFmpeg, built with `--enable-gpl
  --enable-version3`, so those DLLs are GPL-3.0-or-later.
- Fail each lane's package check when the built tar or zip holds a distribution, license text or
  native binary its notice does not list, or lists one it lacks; check the notice and the supplied
  texts byte for byte in every DEB, tarball, AppImage, ZIP, MSI and MSIX.
- Check the shipped logo: the DEB's desktop icon and the AppImage icon equal `images/logo.png`,
  and every Windows launcher EXE embeds it as its icon resource (`scripts/check_launcher_icon.py`).
- Rename the package checks to `check-package-licenses.sh`, `Test-PackageLicenses.ps1` and
  `package-license-mutations.yml`.
- Verify the locked model licence and notice in built Linux DEB, tar and AppImage and Windows ZIP, MSI and MSIX packages on x64 and arm64; exercise each check with mutation tests.
- Share the arm64 stage-directory Pester assertions with OxidANT through an ANTfrastructure
  fixture; keep the Python-specific reset command and callback here.
- Make both Windows builds check out direct submodules, avoiding the
  ANTfrastructure/DocumANTation recursion before the container starts.
- Reuse ANTfrastructure's empty-stage directory helper for Windows arm64 test
  staging; test stale cleanup and failed allocation.
- Bound that Windows stage regression job to 20 minutes to satisfy the workflow gate.
- Pin ANTfrastructure's shared Bash/PowerShell reuse scanner so the existing CI quality
  report shows consumer-to-hub overlap candidates.
- Use the shared Windows Git helper when Renovate runs in WSL against a Windows checkout, so
  its CRLF `.gitmodules` stays clean during hub bootstrap and dependency updates.
- Bootstrap a missing pinned ANTfrastructure checkout during a real Renovate apply and follow
  direct submodules' remote default tips; reports and previews do not clone.
- Track all seven riscv64 Torch/vision Git tags in Renovate. The shared driver moves the Git URLs,
  nine wheel pins and `uv.lock` together after the accepted ANTfrastructure pair is pinned and
  committed; incomplete lookups, a dirty hub pin and a stale lock now fail the update.
- Verify the Renovate wrapper and shared config in CI without applying updates.
- Add shared CI quality reports, Ruff/ty analysis, PowerShell lint and complexity reporting,
  and a manual Python refactor preview. Generated reports stay under ignored `logs/`.
- Wheel rewriting is shared with WebDavClient through the manifest-checked
  `build_support/kataglyphis_wheel.py` helper from ANTfrastructure. The sdist carries the helper,
  so isolated builds retain compression, metadata and valid `RECORD` hashes without a hub import.
- **The README header shows OrchestrANT's own logo, `images/logo.svg`** (2026-10-21, owner): an
  ant conducting with a baton, from the family set DocumANTation's `scripts/make_repo_logos.py`
  draws. `images/logo.png`, the packages' icon (`packaging/app.json`), is rendered from it at
  256 px.
- **The docs site shows OrchestrANT's own logo** (2026-10-21, owner): `docs/source/conf.py` sets
  `html_logo` and `html_favicon` to `images/logo.svg` after `setup_theme()`, in place of the theme's
  shared wireframe.
- **Windows runs the thread-safety tests on the installed cp3XYt wheel too** (hub CON122). The
  subset moved from `scripts/linux/ci_packaging.sh`'s flags into `pyproject.toml`'s
  `[tool.antfrastructure.free-threaded-wheel-tests]`, unchanged; the Linux twin, the hub's
  Windows x64 build and `Stage-Arm64Tests.ps1` (`wheel-tests-ft.cmd` on `site-ft`) all read it,
  and the hub's runner fails a run that left the GIL enabled. The third_party/ANTfrastructure
  gitlink moves to the hub commit that adds them.
- **`benchmarks.yml`'s viewer job runs in the family image, on its pinned X.Y and X.Yt** (owner
  2026-10-20, hub CON124). It ran on the runner's `/usr/bin/python3` through `setup-uv`, GIL only
  (run 39270082041). `benchmarks/ci-image-leg.sh pinned|pinnedt <uv run args>` makes a fresh venv
  of the image's interpreter with the hub's `uv_venv_create` (no download) and runs the job's old
  `uv run` in it: fresh, not `/opt/venv`, whose loguru would hide a viewer test that imports the
  package. The contract job stays on the runner until the Linux image carries pwsh (hub CON131):
  in `:latest` its 39 PowerShell tests skip, and this job is the only place they run.
- **The `windows-11-arm` job runs the suite free-threaded too** (hub CON111). The cross build
  stages `site-ft`, the cp3XYt wheel with the lock's core and `test` set for the target
  (`Install-PythonCrossSite`), and `run-pytest-ft.cmd` runs it on the free-threaded kit's
  interpreter. psutil's cp315t wheel comes from `:winarm64`'s store, which builds it since hub
  02be3a97; line-profiler and py-spy have no cp3XYt win_arm64 wheel and stay off the leg.
  - The leg runs the compiled modules, so the stage copies each one's source beside its `.pyd`
    for the tool fingerprints, and `ORCHESTRANT_REQUIRE_COMPILED=1` proves the `.pyd` imports.
  - Its first device run failed 24 tests that assumed source. The smoke checks' absent wheels
    now raise from a finder, since Cython's `import` hands back a `None` from `sys.modules`; two
    tests read the `.py` beside a module instead of `__file__` or `inspect`; three fresh-interpreter
    tests keep the inherited `PYTHONPATH`, the only way to `site-ft`.
- **Every UI is Flet** (owner, 2026-10-19: "migrate everything"). `yolo-monitor`'s wxPython and
  DearPyGui viewers became one Flet viewer, and the Flask MJPEG camera page a Flet web page.
  - `yolo-monitor --ui` takes `auto` (the new default), `flet` or `opencv`; `dearpygui` and
    `wxpython` are gone. `auto` opens the Flet viewer where the `frontend` extra is installed
    and OpenCV's window elsewhere. That includes the packages, which ship no Flet client yet.
  - `yolo-monitor --web [--host H --port N]` serves the same viewer to browsers (JPEG frames),
    on `127.0.0.1:8550` by default; a window gets raw RGBA instead. Flet's Linux client needs
    `libsecret-1-0`; when the client exits before its window opens, the monitor says why.
  - The viewer shows what both old ones did: the frame, the Overview, Performance, System and
    Process panels from `viewmodel.format_labels`, the detections and the log tail, plus
    DearPyGui's two trend plots drawn on a Flet canvas. Each window or tab draws the newest
    frame and drops the ones it cannot keep up with, so a slow browser never slows detection.
    Frames go out at most 1280 px on their long edge: a 1080p camera costs a window 111 MB/s
    of RGBA instead of 249, and a browser 11 MB/s of JPEG instead of 34 (noise frames, 30 fps).
  - `orchestrant-stream` serves the Picamera2 camera on port 5000 as before, and
    `KATAGLYPHIS_STREAM_HOST` binds it. It is a console script because `python -m` cannot run
    the compiled wheel's `__main__`. Flask left the core dependencies; `create_app`,
    `gen_frames`, the HTML template and `KATAGLYPHIS_SECRET_KEY` went with it, and `jpeg`,
    `stream_page` and `run` replace them.
  - wxPython left the `frontend` extra (the lock loses it, nothing else moved), and
    `Build-Windows.ps1` its `-NoBuildIsolationPackageWxPython` switch. DearPyGui was never
    declared.
  - Tested without a client: `test_flet_viewer.py`, `test_streaming.py`, the `--ui` choice in
    `test_yolo_cli.py`, and eight threads rendering at once in `test_thread_safety.py`.
- **The benchmark viewer is a Flet app** (owner, 2026-10-19), replacing Reflex: Python driving
  Flutter, the toolkit the family's Dart apps are written in. Run it from the
  repository root with `uv run --extra frontend python -m frontend.frontend` (a window) or
  `--web` (a browser; off Windows, where the extra leaves `flet-web` out). Same cards and
  figures. The data modules are unchanged apart from two docstrings and a hoisted import.
  - The charts are bars scaled to each metric's largest value with the value printed beside
    them, from core controls only, so the client needs no Flet extension.
  - The colours are ANThology's default seed (green accent), with a light/dark toggle.
  - `tests/unit/frontend/test_view.py` builds the whole page without a client and checks every
    card, the drill-down and that each table row has a cell per column, which Flutter would
    otherwise only assert when it draws the table. It replaces the Reflex compile test.
  - The viewer job pins `flet==1.0.4`, and `test_viewer_job.py` now fails when that differs
    from `uv.lock`; the Reflex pin it replaces said it mirrored the lock and was a minor
    release behind it. The lock drops 26 packages (Reflex and its dependencies) and adds 9
    (Flet's); no other version moved.
  - The `frontend` extra holds FastAPI below 0.145: `flet-web` 1.0.4 still passes the
    `openapi_prefix` argument FastAPI 0.145 removed, and `--web` died on start with it
    (flet-dev/flet#6984). A test builds `flet-web`'s app, so a lock refresh past it fails there.
  - The `frontend/` ruff ignores shrink to `ANN401` and `RUF001`, and `rxconfig.py` is gone.
- **The Linux packages carry the family's own GStreamer** (owner rule 2026-10-17: never the
  distro's). `packaging/app.json` names `gst-launch-1.0`, five plugins (libcamera optional) and the
  seven elements `--backend gstreamer` uses; the hub's packager bundles them, proves each element
  loads from the package alone, and the launchers put the bundled tool first on `PATH`.
  `get_gstreamer_env` passes every `GST_` variable on, so `gst-launch-1.0` gets that environment.
- **The Linux packages start on Debian 13 and Ubuntu 24.04**: the image's glibc travels with the
  bundle's Python, and the `.deb` no longer asks for `libc6 (>= 2.43)`.
- **The README logo is the family's ant** (2026-10-17, owner: one icon in every repository),
  drawn from OmniAccelerANT's `assets/icons/kataglyphis_app_icon.svg`.
- **The README is a short overview** (owner, 2026-10-19: every README links into its docs, and
  ANTfrastructure's `repository-family.md` holds contributing, licence and contact for the family).
  Installing, demos, tests and the development setup moved to `docs/source/getting-started.md`;
  the package, `yolo-monitor`, the model and the extras to `docs/source/overview.md`. Both are in
  the Sphinx toctree. Four statements were corrected on the way: packages are released by
  `release.yml` on a push to `main`, not by a `v*` tag; the glibc 2.43 floor holds only for
  releases up to v0.0.32; the `yolo-monitor` demo names the `app` extra whose OpenCV and ONNX
  Runtime it imports; and the Cython clean-up command is limited to `orchestrant/`, so it no
  longer reaches the tracked streaming template. The logo has an absolute URL, so it also shows on
  the docs site.
- **`.github/copilot-instructions.md` points at `AGENTS.md`** and names five of its rules; it was
  an 88-line typing, command and commit guide of its own.
- **`AGENTS.md` links ANTfrastructure instead of restating it** (2026-10-19): the CI-round and
  release rule, the workflow naming, `git-sync-branches.sh`, the bootstrap copies' body mode and
  the module-private PowerShell imports point at the hub's pages; this repo's lanes, scripts and
  exceptions stay. `doc-dupes-hub.allow` turns on the hub's `doc-dupes --against-hub` gate.
- **The docs site wears the family theme** (2026-10-19): `docs/source/conf.py` calls
  `sphinx_kataglyphis.setup_theme()`, so the site gets the brand CSS, the family logo and favicon,
  the Kataglyphis code palette and `<page> — OrchestrANT` titles. `docs/Makefile` installs the
  theme editable from the hub's vendored DocumANTation before every build; a uv path source would
  fail every `uv sync --locked` of a checkout without submodules. The unused autodoc, napoleon
  and viewcode extensions are gone, and so is the edit button, whose links pointed at
  `/edit/main/<page>` instead of `docs/source/` and found nothing.
- **`release.yml` calls the hub's `release-publish.yml`** (2026-10-19) for its version check and
  its release job, which collects with this repo's `collect` options (every lane's `packages/`,
  the test uploads skipped), tags `v<version>` and publishes. The release carries the same 14
  files. `scripts/linux/collect-release-assets.sh`, its suite and `linux-x64.yml`'s
  `release-collector` job are gone; the hub's suite runs these options over this repo's uploads.
  ANTfrastructure moves to c3fc7585.
- **The model fetcher is the hub's** (2026-10-19): `ci_packaging.sh`, `Build-Windows.ps1` and
  `Build-WindowsArm64.ps1` run ANTfrastructure's `linux/scripts/lib/fetch-data-lock.py --lock
  resources/models/models.lock`, the family's one fetcher. `scripts/fetch_models.py` and
  `tests/unit/test_fetch_models.py` are gone (the hub's `test-fetch-data-lock.sh` tests it), and
  with them `Stage-Arm64Tests.ps1`'s two staged files and the `scripts/*.py` ruff ignore. Over the
  real lock both fetchers write the same three files with the same hashes and `0644`, and the old
  fetcher's cache entries still serve. The missing-model message and the docs name the new command.
- **The Windows x64 build is the hub's** (2026-10-19): `scripts/windows/Build-Windows.ps1` is gone,
  and `python-ci-windows.yml` runs ANTfrastructure's `Invoke-PythonCiBuild.ps1` instead. It reads
  this repo's values from `scripts/windows/python-ci.psd1`: the package, the `test` extra on the
  free-threaded leg, the static-analysis paths and bandit excludes, and the model lock. Same legs,
  steps and reports; one difference: each leg syncs `--locked`, so a stale `uv.lock` fails the lane
  instead of being re-resolved, as on Linux. ANTfrastructure moves to 1a174d9c.

#### Fixed

- Try each available GPU provider before CPU in `yolo-monitor --device auto`; a failed CUDA
  initialization previously caused ONNX Runtime to skip a usable DirectML provider.
- **`AGENTS.md` § 4 and `resources/models/README.md` no longer say YOLO26 stays in the history**:
  the family's history rewrite of 2026-10-17 removed it (`git log --all -- '*.onnx'` is empty),
  superseding the 2026-09-15 decision that 0.0.32's entry below still quotes.
- **The docs index no longer links `py-modindex.html`** (a 404 on the live site, audit of
  2026-10-19): no page documents a Python module with `automodule`, so Sphinx writes no module
  index.
- **`AGENTS.md` matches the code again**: `renovate-local.sh` without `--managers` reports every
  manager the tree has, not only `git-submodules`, and `--apply --dry-run` plans every ecosystem;
  the lint aggregator runs eight gates, not seven; `Build-Windows.ps1` imports four hub modules,
  not three; and the hub's app-bundle page no longer covers a `v*` tag release.

#### Security
- **Pillow 12.3.0 → 13.0.0 and certifi 2026.7.22 → 2026.10.19 close ten Dependabot alerts in
  `uv.lock`** (2 critical, 6 high, 2 medium):
  - Pillow: GHSA-8g5g-8vmr-9782 (critical); GHSA-58r4-6rv3-gfh8, GHSA-65qm-jvmh-6pqg,
    GHSA-q45j-58j2-45rg, GHSA-pchr-8j38-3x4p, GHSA-p4wg-p73j-c528, GHSA-c6hw-5grf-ff96 (high);
    GHSA-vx6w-vv9f-6gvg, GHSA-462x-pgg6-55fp (medium).
  - certifi: GHSA-6q48-6c7w-9gw2 (critical).

  Both are transitive (Pillow through matplotlib and torchvision, certifi through requests and
  httpx), so `uv lock --upgrade-package pillow --upgrade-package certifi` with the image's uv
  0.12.23 moved these two alone. Pillow 13 removes nothing this repo calls.

## [0.0.32] - 2026-10-17

- **The default model is ModelANT's DEIM-D-FINE-N (Apache-2.0), fetched by checksum; the tracked
  `yolov26m.onnx` is gone** (2026-10-17). It was Ultralytics YOLO26, which is AGPL-3.0: an MIT
  project cannot ship it, and 78 MiB of weights did not belong in a code repository. Its history
  stays as it is (owner decision 2026-09-15). `resources/models/models.lock` names the `.onnx`, its
  LICENSE and its NOTICE by SHA-256 and URL, with OxidANT's format and entries, and the new
  `scripts/fetch_models.py` puts them beside it: stdlib only, one implementation for Linux and
  Windows, with OxidANT's `fetch-models.sh` semantics (`--dest`, `--lock`, a cache keyed by checksum
  in `$KATAGLYPHIS_MODEL_CACHE`, else the XDG cache or `%LOCALAPPDATA%`, both copies checked, `.part`
  writes, mode 644). `ci_packaging.sh`, `Build-Windows.ps1` and `Build-WindowsArm64.ps1` run it before
  packaging, and the packages ship all three files, since Apache-2.0 asks for the NOTICE to travel
  with the model. A missing model now names that command, in the self-test's JSON and in the log.
  - **A plain resize for models that ask for one.** DEIM-D-FINE-N wants its 640x640 input stretched,
    not letterboxed, and says so in its ONNX metadata (`kataglyphis.preprocess=stretch`). The monitor
    and the self-test read it (`wants_stretch`), `preprocess(..., stretch=True)` resizes each axis on
    its own, and `DecodeConfig.scale` takes an (x, y) pair to undo it. Any other model keeps the
    letterbox, so a YOLO export passed with `--model` decodes as before; the [1, 300, 6] output is
    the layout the generic decoder already read. The self-test reports which one it used
    (`"preprocess"`). The window title, the banner and the CLI description no longer say YOLOv10.
  - In `:latest` on arm64: on OxidANT's `two_cats.jpg` the monitor's own pre/postprocess, from source
    and from the packaged bundle's compiled modules alike, finds both cats (class 15) at 0.909 and
    0.604 over its default `--conf` 0.5. `ci_packaging.sh` fetched the model from GitHub into a fresh
    container, and the tar.gz, deb and AppImage self-tests passed with it. The seven lint gates and
    the six static-analysis gates pass.

## [0.0.31] - 2026-10-16

- **Every push to `main` releases `v<version>`, and only when all five lanes are green** (2026-10-16,
  `release.yml`, the family's rule in [ANTfrastructure's `branch-and-release-strategy.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/branch-and-release-strategy.md)).
  The release carries what the pushed `v*` tags did, every lane's `packages/` (the `.deb`, AppImage
  and tarball of both Linux arches, both Windows arches' MSI, MSIX, zip and test certificate), now
  from one run: `scripts/linux/collect-release-assets.sh`, whose suite runs with Linux x64 on every
  push, gathers them and refuses two files of one name. The tag triggers and the four lanes'
  `release` jobs are gone, and with them the `contents: write` that `on-request.yml` granted.
  The hub moves to 0910c9ba, whose Windows app bundle leaves the PyPI `onnxruntime` out of the
  lock export: the image's CPython 3.15 has no PyPI wheel of it, which stopped Windows x64's
  packaging (520aca2a). Windows arm64's packaging stopped at pyyaml on 3.15, which has no
  cp315 win_arm64 wheel; the hub moves on to a7800f00, whose cross bundle builds it as a pure-Python
  wheel from uv.lock's hash-checked sdist.

- **A push runs Linux x64 and the gates; Linux arm64, Linux riscv64, Windows x64 and Windows arm64 run
  on request** (2026-10-16), the family's CI rule ([ANTfrastructure's
  `branch-and-release-strategy.md`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/branch-and-release-strategy.md)) that OmniAccelerANT, OxidANT, AccelerANTgine and
  BeschleunigerBallett follow. `on-request.yml` starts the lanes a pushed commit message asks for with
  the ci token (`windows`, `arm64`, `riscv64`, `all`); every lane keeps its Run workflow button, and a
  pushed `v*` tag still builds and attaches the release packages as before. Each lane's concurrency
  group names the lane and its caller, so a push, a request and a run by hand never cancel each other.

- **ruff 0.17.0, ANTfrastructure 3a0ab1c3 -> 0768e5e0, and the 2026-10-13 updates; the ty gate is green again.**
  The hub's tool batch moves `RUFF_VERSION` to 0.17.0, so `pyproject.toml`, `.pre-commit-config.yaml` and `uv.lock`
  follow it in the same commit, as the consumer-pins gate requires. The lock's maintenance moves nine more packages,
  mlflow 3.17.1 among them. mlflow still caps pyarrow below 26, so the override stays. onnxruntime-genai stays at
  0.17.0, the hub's version, because 0.17.1 is on PyPI but has no tag on GitHub. `benchmarks.yml` takes setup-uv
  v10.3.0 and ollama 0.40.3, both by digest. ty had flagged `LaneProcess` since the lock moved to ty 0.0.86: it
  read `listens_here` as always None, because `_find_listener` set it as a side effect. That failed static analysis
  on every lane. `_find_listener` now returns the pair, and its tests pass unchanged. `docs/source/monitoring.md`
  takes the formatter's blank line in a code block, so the pre-commit hooks pass. In `:latest`: the seven lint
  gates and the six static-analysis gates pass. The tests pass on 3.14 with the chain ORT (2548 passed, 75 skipped),
  on 3.14t (2542, 77) and on CPython 3.15.0 with the test extra (2541, 78).

- **OrchestrANT installs on the images' Python 3.15.** The lock is regenerated with uv 0.13.0 (`uv lock --upgrade`):
  numpy 2.5.4, scipy 1.18.1, contourpy 1.4.0, pyarrow 26.0.0 and the other compiled dependencies now carry cp315
  wheels. Three changes keep it installable and correct there:
  - `[tool.uv] override-dependencies = ["pyarrow>=26"]`: mlflow 3.17.0 caps pyarrow below 26, and no pyarrow below 26
    has a cp315 wheel. mlflow uses pyarrow only in its HDFS artifact store, whose `pyarrow.fs` API 26 keeps.
  - `py-cpuinfo2>=10.1` replaces `py-cpuinfo`: pytest-benchmark 5.3 moved to the fork, and both install `cpuinfo/`.
    `orchestrant.yolo.monitor` imports the same `cpuinfo.get_cpu_info`.
  - `ai-edge-litert` applies below 3.15 only: PyPI has no cp315 wheel or sdist (2.3.0, 2.4.0.dev nightlies), and the
    images ship one built from source.
  The Windows scripts name no Python any more: `Build-Windows.ps1` runs the image's pinned X.Y and X.Yt, and static
  analysis, packaging and the arm64 lane take the pin through the hub's `Get-PinnedPythonVersion` (ANTfrastructure
  97118139 -> 156f79f4, CON91). Proven on the host: `uv lock --check` with uv 0.13.0; the base and test extras on
  CPython 3.14.8 pass 1725 tests, 45 skipped; a dry-run of the image torch stage's sync on CPython 3.15.0 resolves
  180 packages.

- **The thread-safety tests on the installed cp314t wheel run through the hub's step.**
  `scripts/linux/ci_packaging.sh` calls the hub's `test-free-threaded-wheel.sh` (hub ff91d46d, CON66) with this
  repo's knobs, in place of the local `ci_free_threaded_wheel_tests.sh`, which is gone. Same venv, same tests, same
  `ORCHESTRANT_REQUIRE_COMPILED=1` and `python -I`; the lock's set now comes from `uv export --locked`. A local run of
  the wrapper in `:latest` proved 64 compiled modules and passed 8 tests, 1 skipped (no free-threaded OpenCV).

- **`import orchestrant` no longer loads `matplotlib.pyplot`: 86 ms instead of 800 ms on x64.** pyplot
  was 0.72 s of the 0.80 s, and under riscv64 QEMU that import cost 31-37 s per subprocess
  (`bench_agent.py --list` took 41.9 s against a 60 s timeout). `MetricsPlotter` imports it on its first
  plot; the tests that patch `matplotlib.pyplot.*` are unchanged, and a new one fails when the package import
  loads pyplot again (checked against an eager import). Hub CON83's other two calls stay as they are: bench
  grading keeps its pytest plugins, since `benchmarks/tests` already disables their autoload for its nested
  runs and a native run pays 1 s; and the process ceiling stays probed once, so it cannot drift between launch
  and assertion.

- **Every compiled module builds with clang-cl on Windows; the first one used MSVC's `cl` until now.**
  `ClangBuildExt` set the compiler's `cc` to `clang-cl` before the first `compile()`, which then ran
  `initialize()` and put `cl.exe` back. So `orchestrant/dummy.c` compiled with MSVC's `cl` in every Windows
  build, GIL and free-threaded, x64 and the arm64 cross lane (run 38221408508: `D9002` on its `--target`).
  `build_extension` now initializes the compiler first. The `spawn` hook that was meant to catch this is
  gone: setuptools 84, which the isolated build resolves, never calls it. A local run of the Windows x64 lane
  compiled all of them with clang-cl and none with `cl.exe`.

- **The Windows arm64 cross lane ships the cp314t wheel too, and the device proves it.** The hub
  (f15de3c9, CON75) builds it on the cross lane with the image's free-threaded trees, gates it, and
  packs it with a device kit in `dist/windows-arm64/free-threaded`. The `windows-11-arm` run job
  then loads every compiled module with the GIL off.
  - `setup.py` adds `--target=aarch64-pc-windows-msvc` to the extensions' compile arguments when
    `VSCMD_ARG_TGT_ARCH` is `arm64`. Without it, `ClangBuildExt`'s clang-cl compiled for the host.
  - In `:winarm64`, `orchestrant-0.0.30-cp314-cp314t-win_arm64.whl` built this way and passed the tag,
    import and ARM64 gates.

- **The Windows x64 app bundle builds again, and the arm64 test staging asks only the image.**
  - Run 38086634222 failed the bundle's arch gate on four violations, all in the runtime's
    `ensurepip` pip wheel: distlib's I386 and ARM64 launcher templates. The hub pin moves to
    712ba4e6, whose gate reports such templates instead of counting them. A local run of this lane
    on that gate passed every step, the app bundle and installers included.
  - `scripts/windows/Stage-Arm64Tests.ps1` installs the pytest stack only from the `:winarm64`
    wheel store and stops when it lacks one, instead of falling back to PyPI (hub CON67). Run
    38086634226 already staged from that store.

- **The compiled modules are audited for free-threading, and CI runs the cp314t wheel from
  eight threads.** The cp314t wheel has been built and proved on both Linux lanes since the hub
  pin 4f0cb7f7: `64 compiled module(s) of orchestrant loaded on free-threaded 3.14.8; the GIL
  stayed disabled`, run 38086634220. That proof creates each module without running its body.
  The 3.14t test leg ran the source, so no compiled code ever ran with the GIL off. The audit
  found five places where module or instance state was shared without a GIL-free guard:
  - `gateway._SERVED`, the process-wide reply tally, counted with a bare `Counter +=`. Concurrent
    `post_json` replies lost counts. It now takes a lock, and `served()` reads under the same lock.
  - `openai_api.gpu_probe()`, the one-per-process GPU probe: two first callers each opened a
    probe and leaked one. It is now double-checked under a lock.
  - The GStreamer reader queued a view of its reusable `readinto` buffer, which the next read
    overwrote while the consumer still held it. It now queues a copy. The reader also raised
    `queue.Full` when `open()` put its probe frame back concurrently, and read `self.process`
    three times while `release()` set it to `None`. Both paths now go through `_offer_frame`
    and a single read of `process`.
  - `streaming.FrameCapture.get_frame` checked `empty()` and then called `get_nowait()`. A second
    stream on the same capture could take the frame in between and kill the first with
    `queue.Empty`. It now catches `Empty`, and the producer uses `put_nowait`.
  - The monitor read the log deque with `list()` while loguru sinks on other threads appended to
    it, which raises `deque mutated during iteration`. The new
    `orchestrant.pipeline.logging.log_buffer_lines` copies it under the deque's own lock.

  `tests/unit/test_thread_safety.py` drives each of these from eight threads, on every leg. It
  also checks that importing every module leaves the GIL off on a free-threaded interpreter.
  `pipeline.capture` now resolves its exports lazily, as `pipeline` and `yolo` already did. That
  lets the GStreamer backend import without OpenCV, which has no cp314t wheel, so the 3.14t
  leg runs these tests too. `scripts/linux/ci_packaging.sh` then runs
  `scripts/linux/ci_free_threaded_wheel_tests.sh`. That step runs the same file against the
  installed cp314t wheel on 3.14t, and fails when a module under test came from source
  (AGENTS.md § 2). `openai_api.py` changed, so the lab's `tool_sha256` changes with it.
  Measured locally in `:latest`:
  - Before the fixes, the file failed 6 of its tests against a cp314t wheel, and 5 on the 3.14t
    source leg (lost gateway counts, 8 probes instead of 1, an overwritten frame, the reader's
    `'NoneType' object has no attribute 'stdout'`, `deque mutated during iteration`). It failed
    4 on 3.14 with the GIL.
  - After them, the wheel step passes 8 tests with 1 skipped, and the GIL stays off.
  - A wheel built without `freethreading_compatible` fails at import: `The global interpreter
    lock (GIL) has been enabled to load module 'orchestrant'`.

- **The riscv64 lane's 20 failures, and the 3.5 h test leg that ran it into the 6 h job
  limit.** Three causes, none of them riscv64 code (run 37520541295):
  - RLIMIT_NPROC counts every task of the UID, and a container's `/proc` shows only its own.
    In CI the runner agent is uid 1001 as well, so the candidate ceiling (visible tasks + 64)
    sat below the real count. Under qemu-user every candidate's start creates a QEMU thread,
    and 17 tests died with `qemu_thread_create: Resource temporarily unavailable`.
    `bench_coding._nproc_ceiling` now takes the kernel's own count, measured in a fresh
    interpreter by starting a thread under trial ceilings. With 80 tasks of uid 1001 in a
    second container, the five affected modules went from 126 failures to none under the
    riscv64 image.
  - qemu-user accepts a guest's RLIMIT_AS and drops it, so a candidate there had no
    address-space ceiling (2 tests). The grader notices that the limit does not read back
    and hands the same ceiling to QEMU as `QEMU_RESERVED_VA`; the report's
    `grader_selfcheck.rlimits.as_enforced_by` says which held. A new test proves on every
    arch that twice the ceiling fails and a quarter of it does not.
  - Every nested `python -m pytest` in `benchmarks/tests` loaded this venv's eight pytest
    plugins: 49 of its 60 s under QEMU, pytest-md-report's chardet import alone 32 s. The
    600 s self-test timed out on it (the 20th failure). The suite's conftest now sets
    `PYTEST_DISABLE_PLUGIN_AUTOLOAD` for its subprocesses; the toy repos they grade use no
    plugin. The two agent-bench modules, 11575 s of the lane's 12751 s, took 3806 s under
    the riscv64 image on the dev box (the self-test 340 s), all passing.
  `bench_coding.py`'s `tool_sha256` changes with it. The riscv64 wheel's cross link is the
  hub's to fix: it took the host `libc.so` and failed (run 37329297990).
- **A proved free-threaded wheel beside the GIL one.** `pyproject.toml` drops
  `Programming Language :: Python :: 3.14t`, which is no trove classifier (PyPI refuses an
  upload that names it), for the official `Programming Language :: Python :: Free Threading
  :: 2 - Beta`: Beta, because the 3.14t test legs gate. The hub's packaging drivers read that
  classifier: once the hub pin carries them, they build a second Cython wheel on the image's
  3.14t (`cp314-cp314t`), then load its 64 compiled modules in a fresh 3.14t venv and fail when
  the GIL comes back on. `setup.py` therefore sets Cython's `freethreading_compatible=True`
  (`cython>=3.1`, the first with the directive). Proved locally with the hub's new drivers:
  - `:latest` ships `orchestrant-0.0.30-cp314-cp314{,t}-manylinux2014_x86_64.manylinux_2_17_x86_64.whl`.
    The hub now runs the `packaging` extra's auditwheel, so the Linux binaries are repaired for
    the first time; until now they shipped as `linux_x86_64`.
  - `:winamd64` ships `orchestrant-0.0.30-cp314-cp314{,t}-win_amd64.whl`. Both app bundles still
    take the cp314 wheel.
  - The suite against the installed cp314t wheel on 3.14t ends with `sys._is_gil_enabled()`
    False and the same results as the cp314 wheel on 3.14: Linux 2418 passed, Windows 1637.
    The failures both wheels share (57 and 25, plus 3 errors) come from testing a
    source-stripped compiled install, such as run-start source hashes and subprocesses on the
    image's `/opt/venv`, not from free-threading.
- Dependencies follow the hub's 2026-10-07 Renovate bumps (hub 07388b85, which this repo now
  pins): torch 2.14.1 and torchvision 0.29.1 in every extra and the riscv64 git sources,
  onnxruntime-genai(-cuda) 0.17.0 (the newest version tagged on GitHub; PyPI's 0.17.1 has no
  tag the image could build), ruff 0.16.10, and in `uv.lock` iree-base-compiler/runtime 3.12.0
  and onnxruntime 1.30.0. The image's torch stage and the consumer-pins gate compare these
  with the hub's `versions.env`, so they move with the hub pin.
- The arm64 test staging installs pytest and its plugins offline from the image's wheel
  store when `PYTHON_WHEELS` carries them (hub CON67: 31 cp314 wheels, SHA-pinned in the
  hub's `versions.env`). An image published before that still resolves them from PyPI, and
  the log says which source it used. Proven on the host: the 33 pinned wheels resolve the
  whole set with `--no-index`.
- `benchmarks/tests` joins `testpaths`, so every lane runs the LLM lab's offline suite, not
  only the path-filtered x64 job in `benchmarks.yml`, which is gone. Its ten harness modules
  skip on Windows with a reason: the candidate sandbox needs POSIX rlimits, process groups and
  shell fixtures. On Windows the suite runs 795 tests (20 skipped); in `:latest` both Linux
  legs run 2531.
- Fixed while joining: the suite now runs under the project's `filterwarnings = ["error"]`, which
  turned resource leaks collected after the session into a failed run.
  - `client.http_error_detail` and `openai_api._get_json` close the `HTTPError` they handle;
    against a real server, an unclosed one holds its connection until GC.
  - The offline guard closes the socket it refuses, which `socket.create_connection` does not
    do for a non-`OSError`.
  - `benchmarks/tests/conftest.py` closes every `HTTPError` a test made. Its blanket
    ResourceWarning ignore now marks only its own directory: `pytest_collection_modifyitems`
    sees the whole session, so it had applied to `tests/` too.

- A riscv64 lane: `.github/workflows/linux-riscv64.yml` runs the riscv64 image
  under QEMU on an amd64 runner and pytest on it (tests only, `test-extras:
  test`). It needs ANTfrastructure 63638861, which the pin moves to.
- `uv.lock` now covers riscv64: `[tool.uv] environments` names it as a real
  environment, torch/torchvision resolve through the git sources, and
  `pytorch-custom` is empty there on purpose. Every non-riscv64 row says
  `platform_machine != 'riscv64'` to keep impossible cross-products out.

## [0.0.30] - 2026-10-02

The first release whose tag attaches the arm64 packages to the release itself: the
Windows arm64 lane's zip, MSI and MSIX and the Linux arm64 lane's tar.gz, deb and
AppImage, each proven in CI today. Also new under it: the device pytest run now
reports, measures and benches like x64's (`TESTS: passed=921 failed=0 skipped=40`
on windows-11-arm), with the reports uploaded from the device.

### Added
- **MSIX for Windows, and the Linux packages for arm64 too.**
  - The MSIX puts all three commands on `PATH` as execution aliases. It is signed with
    a test certificate, which is shipped next to it as `…-test-signing.cer`; trust that
    certificate first, as described in README § *Installation*.
  - The arm64 CI leg now builds its own tar.gz, deb and AppImage.
  - CI proves the MSIX unpacked, and by its signature against that `.cer`. Server Core
    cannot install an MSIX.
- **Windows arm64: the zip, MSI and MSIX** (`windows-arm64-cross.yml`, "Windows arm64 · cross
  build + test"; renamed from "… + run" on 2026-10-02, now that the arm64 job runs the
  pytest suite, not a launch smoke only). They are cross-built in the hub's `:winarm64` image from the pure wheel. A
  `windows-11-arm` runner then starts the bundle and the unpacked zip with `yolo-monitor
  --self-test`. With `:winarm64` rebuilt without NVIDIA (owner decision 2026-10-01; the stack
  belongs in `:winarm64-nvidia`) the packages are zip 204 MB, MSI 167 MB and MSIX 207 MB (run
  36876194988). Before the rebuild, the arm64 OpenCV's CUDA modules made them about 900 MB.

### Changed
- **CI follows the fleet's workflow convention.** `ubuntu-26.04-amd64-arm64.yml`
  is split into `linux-x64.yml` ("Linux x64 · build + test") and
  `linux-arm64.yml` ("Linux arm64 · build + test"), one `arches` row each. Both
  attach their packages to a `v*` release. Every lane starts from
  `permissions: contents: read`, and the README badges are in the fleet order.
- The Windows bundle carries one ONNX Runtime: OpenCV's DNN module now loads the
  one in `onnxruntime\capi` instead of a second copy (561 → 550 MB unpacked).

### Fixed
- `tests/conftest.py` (then `tests/unit/conftest.py`) selects matplotlib's Agg backend through `MPLBACKEND`. This
  stops TkAgg crashing the Windows CI container. The Benchmarks workflow's frontend
  suite, which runs without matplotlib, loads again; on the v0.0.29 tag it had failed
  on that import.

- **Every lane runs the whole configured suite, and 3.14t really tests** (2026-10-01).
  - **The suite:** CI used to run `tests/unit` only. It now runs `testpaths`, so
    `tests/integration` runs too: through the hub on Linux, and through a bare `pytest` in
    `Build-Windows.ps1`.
  - **3.14t:** the free-threaded leg used to sync nothing and pass on a warning. It now
    syncs only the `test` extra and gates. To get there:
    - atheris is gone: it was unused and has no cp314t wheel.
    - `orchestrant.yolo` loads its re-exports lazily.
    - `yolo/core/preprocess.py` imports OpenCV only when it resizes.
    With those, the pure-numpy tests import without cv2, and only the OpenCV/ORT-bound
    module skips. Measured on free-threaded 3.14.7 in `:latest`: the whole unit suite
    passed.
  - **Windows arm64 runs the pytest suite on windows-11-arm,** under the arm64 bundle's
    own `python.exe`, so it tests the shipped package (`scripts/windows/Stage-Arm64Tests.ps1`,
    hub 65d61617). The stager also copies `speed_summary.py` and `answers.py`, which
    `test_benchmark_data.py` loads by file path. Without them the first arm64 run stopped
    there at collection. Since 2026-10-02 the staging also carries x64's coverage and
    report plugins (`pytest-cov`/`pytest-md`/`pytest-md-report`/`pytest-html`, plus
    `coverage` — all available as cp314 `win_arm64` wheels, resolved against a `+gil`
    interpreter because a bare `3.14` can pick a free-threaded build whose cp314t `.pyd`s
    would not load) and runs `bench/demo_pytest_benchmark.py` as a second manifest entry,
    so the device pytest run now reports, measures and benches like x64's. The device's
    reports leave the runner through the hub's new `test-results-path` upload
    (`orchestrant-windows-arm64-test-results`, hub 305a1c92). With no
    `__init__.py` beside them they cannot shadow the installed package.
  - **The conftest moved to `tests/conftest.py`.** With `testpaths`, pytest loads
    `tests/unit/conftest.py` only once it reaches `tests/unit`. By then
    `tests/integration`'s `import orchestrant` has already imported matplotlib, which
    reads `MPLBACKEND` once, at import. Both Windows x64 legs then drew with TkAgg and
    crashed in `test_metrics_plotter.py` (0xC0000005). Before the whole suite ran there,
    the unit conftest loaded first. That crash only came to light once every leg gated.
  - **Two tests close their `HTTPError`s.** An unclosed one warns when it is collected,
    and the free-threaded leg collects it after the session, where `filterwarnings=error`
    turned it into exit 1 although every test had passed.

### Security
- **The 44 open Dependabot alerts in `uv.lock` are fixed** (2 critical, 27 high):
  - gitpython 3.1.51 → 3.2.0;
  - mlflow 3.14.0 → 3.16.1;
  - virtualenv 21.6.1 → 21.14.2;
  - urllib3 2.7.0 → 2.8.0;
  - cryptography 48.0.1 → 50.0.2;
  - sqlparse 0.5.5 → 0.6.0;
  - aiohttp 3.14.1 → 3.14.3;
  - soupsieve 2.8.4 → 2.10.

  Dependabot cannot raise them itself here. Its updater fails on the git source
  `pytorch/vision` (`private_source_authentication_failure`), so its security-update runs
  stay red while an alert is open.

## [0.0.29] - 2026-10-01

### Added
- **Installable packages: MSI and zip on Windows; deb, AppImage and tar.gz on
  Linux.** `packaging/app.json` opts this repo into the hub's Python app
  bundles. The CI lanes build a relocatable folder with its own CPython, the
  locked wheels, the chain ONNX Runtime and the model. They wrap it as those
  five packages and start each one once with `yolo-monitor --self-test`. The MSI
  and the deb are installed, started and removed. A `v*` tag attaches the
  packages to its GitHub release. Measured on 2026-10-01: MSI 209 MB, zip
  254 MB, deb 213 MB, AppImage 248 MB, tar.gz 266 MB.
  - Windows ships the image's OpenCV, which does not import Media Foundation,
    so the Windows CI test venvs use it too. PyPI's `cv2` did not import in the
    Server Core container at all.
  - The Linux packages need glibc 2.43 (Ubuntu 26.04+), because the bundled
    chain ONNX Runtime asks for it.
- **`yolo-monitor` runs from any directory: the first step toward packaged
  builds.** Until now it read the model from `resources/models/` in the working
  directory and logged to `logs/` there, so it worked only from a checkout.
  - **Model.** `orchestrant/paths.py` resolves it from `$ORCHESTRANT_MODEL`,
    then the install's `share/orchestrant/models/`, then the checkout.
  - **Logs.** A packaged install logs to the user's state dir.
  - **Execution provider.** It is chosen from what ONNX Runtime offers: CUDA,
    DirectML, then CPU. DirectML was never tried before.
  - **`--self-test`.** It runs one inference on a blank frame and prints JSON,
    so CI can install-test a package without a camera or display.
  - **`app` extra.** It holds what `yolo-monitor` imports beyond the core:
    numpy, OpenCV and ONNX Runtime. Until now those came only with an `ml-ai*`
    extra.
    - It conflicts with every `ml-ai*` extra: each brings its own OpenCV and
      ONNX Runtime, and uv cannot fork `opencv-python` across both.
    - It asks for `opencv-python>=5`. Unversioned, uv's win32 fork took
      ml-ai's riscv64 git build (4.13), which then had to compile.
    - CI still syncs `ml-ai` and leaves `app` out.
- **The hub's Windows rocm image builds this repo's torch.** ANTfrastructure
  `2da6c29a` compiles torch 2.14.0 / torchvision 0.29.0 from source against
  ROCm 10.0 (gfx1200, gfx1201), because AMD's ROCm 10.0 Windows wheels stop at
  2.13.0 and the image refused to pair them with this lock. AGENTS.md § 4's
  torch bullet says which hub image takes which wheel line. Nothing here
  changes. At `9427c7a0` the first rocm build of it is green: this repo's
  `develop` (`705e769`) passed its wheel smoke on the source-built torch
  (13/15, no failures), and the image's smoke gate passed.
- **The gateway's acceptance: the lab measured through APISIX** (roadmap
  P9.1; `benchmarks/docs/gateway-acceptance-2026-09-25.md`, raw files and a
  derive snapshot in `benchmarks/benchmark_results/2026-09-25-gateway-acceptance/`).
  - Transparency: on `raw-npu` and `raw-gpu` no contract answer changed. All
    42 tool cases got the direct verdict and 41 byte-identical replies. The
    NPU paid a median 10 ms to first token, and decode is unchanged.
  - Shaping: `lab-chat` scored what the NPU with the tools prompt scored (41
    ties). It answered the tool case the NPU refuses and the ~7k-token
    documents, on the GPU.
  - Explained: the refusal left open in P8.1 is `context_length_exceeded`, at
    4353 prompt tokens.
  - Found: the size rule sends the ~3.1k-token documents to the GPU too, at
    about 12× the NPU's time. P9.2 sets out the owner's decision.
  - The procedure now says to run a gateway `bench_tools` or `bench_chat`
    with the direct run's `--label`, so bench_compare pairs them.
- **`scripts/linux/serve-stack.sh`: the lab's gateway, the eighth thin
  wrapper** (P1 of the APISIX design). It runs ANTfrastructure's
  `linux/llm-stack/scripts/serve-stack.sh` (`keys`, `up`, `status`, `reload`,
  `down`: APISIX on `127.0.0.1:9080` in front of the GenieX lanes, from WSL)
  with the renderer pointed at `benchmarks/prompts/`, whose tools prompt the
  registry pins by sha256, and at `LLM_BACKENDS` when that is set, so the
  gateway serves the registry the lab reads. AGENTS.md § 4 gains two
  pitfalls: stop the gateway during a direct-lane campaign, and `lab-raw-*` is
  not byte-transparent.
- **A report taken through the gateway says which lane served, and on what.**
  A `lab-*` backend's base URL is the gateway, and such a report recorded
  `runtime: null`. Now `runtime_info()` answers a gateway alias with its
  primary lane's runtime, found exactly as a direct run of that lane finds it
  (the lane map is the registry's `serving` block), so `lab-raw-npu` and
  `geniex-npu` reports compare like for like. The new `provenance.gateway`
  block (`orchestrant/benchmark/gateway.py`; `null` on a direct lane) names the
  lanes the alias reaches, the overflow lane's own runtime, the running
  gateway's `/gateway/info` shas and whether it was rendered from the registry
  the lanes were read from (`registry_matches`), and `served`: the lane every
  reply named in its `X-Gw-Lane`/`X-Gw-Rerouted` headers, counted in
  `client.post_json`. `compare()` names a gateway run against a direct one,
  another alias, a changed gateway and runs that other lanes served, and it
  drops its "served models differ" note between a gateway run and a direct
  one (the gateway's `/v1/models` is its alias list). Nothing changes for a
  direct lane: only a base URL equal to the registry's
  `serving.gateway.listen` is treated this way, and only its static
  `/gateway/info` is asked anything. `benchmarks/README.md` (*Through the
  gateway*) lists the `lab-*` backends, what a report records, what the
  gateway changes on the way through, and the P1 acceptance procedure. What
  `gateway.py` reads crosses the gitlink, so `TestAgreesWithTheHub` holds it to
  the pinned hub: every alias (and `raw-*` route) reaches the lanes the
  renderer routes it to, every registry entry at the gateway names a lane,
  `/gateway/info` carries each key a report keeps, and `geniex-shape` sets the
  two headers `served` counts.
- **`orchestrant-bench depth`: the decode-at-depth trace as a lab tool**
  (roadmap P8.4, the campaign's defect 6). The 2026-09-24 depth traces came
  from a scratch script that was never stored and recorded no provenance.
  `orchestrant/benchmark/depth.py` sends the same warm-up, prompt (the
  contract's filler at seed 7, pinned by sha256 in the tests) and streamed
  request, cuts the same windows and writes the same six fields, so the
  tracked `*-depth-8k.json` files compare with new traces. The report uses the
  shared envelope (runtime, model files, `tool_sha256` over `depth.py` and
  `answers.py`), reads the host load over the 30 s rest before the measured
  request, keeps the raw delta times, and gives a burst window a null rate. A
  server error inside the stream, a timeout, an HTTP error or a reply with no
  generated token is recorded in the row's `error` and exits 1; the report is
  written first.
- **Every report's provenance records its command line** (`argv`, defect 6).
  Credentials are redacted (`client.redact_argv`): a flag named for one loses
  its value, and a value shaped like one — a provider key prefix (`sk-`,
  `glpat-`), a token prefix (`hf_`, `ghp_`, `github_pat_`), a bearer header, a
  key-named URL parameter, a URL's password — is replaced under any flag.
  `provenance.compare()` does not read it.
- **The roadmap's P8 measurements, written up** as § P8 of
  `benchmarks/docs/roadmap-campaign-2026-09-24.md`, over
  `benchmarks/benchmark_results/2026-09-25-p8/` (reports, the chain script and
  a `derive.py.snapshot` that recomputes every number). **The tool gap
  narrows to one case, no longer separable, and the recommendation stands for
  tool calling** (P8.1): with `prompts/tool-disambiguation.md` the
  Qwen3-4B-Instruct NPU bundle passes 40 of the 41 cases it answered and the
  same model's GGUF on the CPU lane 42/42 — 1 case to 0, p = 1.0, +2.4 points
  [−2.3, +7.2] — where without the prompt the GGUF had won 7 to 0; the prompt
  fixed all eight of the bundle's misses and cost it one. Not separable is not
  equal: the point estimate still favours the GGUF, and the bundle refused the
  suite's longest request with a 400, as in 10 of the 12 draws of that case
  tracked since 2026-09-23. The instruct GGUF answers the ~7k-token chat
  documents the bundle refuses (P8.2: 32/33, not separable from the bundle or
  the thinking 4B). In one trace per lane, taken on different days, the Adreno
  GPU lane decodes the 9B distill at 0.52–0.54× the CPU lane's rate after 7.2k
  tokens instead of doubling it (P8.3), so the agent stays on the CPU lane. On
  the default tool set, without opencode's preamble and schemas, the 9B passes
  33 of the 34 cases it passed 27 of under them (P8.5: 7 to 1, p = 0.070,
  −17.6 points [−33.1, −2.2]). The roadmap marks P8.1–P8.3 and P8.5 measured.
- **`benchmarks/docs/roadmap-campaign-2026-09-24.md` — the roadmap campaign of
  2026-09-24/25, written up** over its raw reports
  (`benchmarks/benchmark_results/2026-09-24-roadmap/` and
  `2026-09-24-upgrade-check-v070/`). Every number is recomputed from them by
  one script stored beside them, `derive.py.snapshot`, with `speed_summary`'s
  pooled definitions and `stats`' intervals; one section per item measured —
  P4.1, P7.2, P7.3, P4.2, P4.3, CV-4, P3.2/P3.3, R2/R7/R11, P7.4–P7.7, P1.2,
  Ollama against GenieX on byte-identical files, and the Adreno GPU lane. The
  recommendation holds for chat on inputs that fit the bundle's 4096 tokens,
  for coding and for agent work (the 9B distill: 11/15 trials, pass^3 60 %);
  for tool calling it now depends on `prompts/tool-disambiguation.md`, which no
  run used — without it the Qwen3-4B-Instruct GGUF on the CPU lane passes 41/42
  cases where the NPU bundle passes 33/41 (7 to 0, p = 0.016). P4.1 (Qwen3-8B)
  and P4.2 (Qwen2.5-Coder-7B) are re-measured on v0.7.0 and no longer
  conditional; the hub page's § 1i/§ 1n coding tables are re-derived under the
  fixed grader. The page lists seven lab defects the campaign found, and
  corrects the data commits' decode figures, which were means of per-request
  rates (the instruct GGUF's "26.1 tok/s" is 22.2 pooled). The roadmap marks
  each item with its result and gains Phase 8; the lab README links the page.
- **`--prompt-variants` reports the spread, and `bench_coding` has paraphrases
  too** (roadmap P1.2). The classic and novel tasks carry two paraphrases each,
  and `strings_normalize_tag`, `lists_chunk_with_remainder_policy`,
  `stateful_classify_ticket` and `bash_split_comma_list` one each. Each keeps
  the signature, every rule and every worked example (`examples`);
  `benchmarks/tests/test_bench_coding_variants.py` checks each paraphrase
  against its original literal by literal and runs the worked examples
  against the reference. Both `bench_tools` and `bench_coding` now report the
  spread — the report gains `variant_spread`, `variant_spread_rate`,
  `variant_case_count`, `variant_spread_cases`, `by_variant` and
  `variant_outcomes`, and the run prints the cases passed in one phrasing and
  failed in another, the score per phrasing and the effective sample. With one
  draw per phrasing a sampling lane shows spread from an unlucky draw alone (a
  third of two-way cases at 80 % per draw); the run says so, and `--repeats 3`
  shrinks that share. `bench_coding` counts `total` as one attempt per request
  and votes on determinism per `(task, phrasing)`, as `bench_tools` already
  did. No lane has been measured with the flag yet.
- **Every lab tool takes a run-start record** (roadmap P1.5, review SRC-1).
  Before its first request, the speed runner, `lanes`, `contract`,
  `bench_tools`, `bench_coding`, `bench_agent`, `bench_embeddings` and
  `bench_chat` take the start time, `tool_sha256` over their files (so a
  mid-run edit shows up as `source_changed_during_run`, as it already did for
  the speed runner) and a 3 s host-load snapshot (`hostload.load_snapshot`),
  written into provenance as `run_started_utc`, `host_load` and `tool_files`.
  `provenance.compare()` — and so `bench_compare` and `contract --diff` — names
  two runs taken under different load (other cores differ by more than 0.3),
  and prints a stronger `HOST WAS BUSY` when either run started above one core
  of other load, even against a baseline older than the record. The
  thresholds come from the GenieX v0.7.0 CPU lane: about −14.5 tok/s per core
  of other load; 30 tok/s on a quiet machine, 14.1 at 0.93 other cores. In
  `contract --diff` both notes are warnings; in `bench_compare` they now
  withhold a verdict (exit 4, below).
- **A WSL2 harness records the Windows host's load** (roadmap P1.5).
  `bench_coding` and `bench_agent` run in WSL2 against Windows lanes, and their
  `host_load` recorded `other_cores: null`, because the VM's counters are not
  the host's. `hostload.load_snapshot()` now reads the Windows host through
  interop when it runs in WSL, the lane URL is loopback and nothing in WSL
  listens on its port. The new `orchestrant/benchmark/winhost.py` makes one
  `powershell.exe -EncodedCommand` call. It samples
  `Win32_PerfRawData_PerfOS_Processor` idle ticks around a `Start-Sleep` and
  sums the `Win32_Process` CPU time of the process listening on the port
  (`Get-NetTCPConnection`) and its children. It uses CIM classes because
  `typeperf` counter paths are localised, and this host runs a German Windows.
  The arithmetic, rounding and subtraction are the local reading's;
  `other_cores` then includes the WSL VM itself — the harness and anything
  else running in WSL. Every `load_snapshot()` reading now carries `via`
  (`"local"` or `"wsl-interop"`). A failed interop reading keeps the old null
  and appends the reason to `note`; with nothing listening on the port on
  Windows either, `busy_cores` is the host's and the note says so. Measured
  from WSL2 with the NPU lane serving: 3.3 busy cores of 8, the lane 1.04,
  other 2.26, and 4.5 s end to end for the 3 s window; with no lane
  listening, 0.68 busy of 8 and 2.3 s for a 1 s window.
- **`bench_compare` says what a "no regression" is worth, and stops treating
  repeats as independent draws** (roadmap P7.1). Three draws of one prompt are
  not three trials. When some case's repeats disagree, the score now carries a
  case-clustered interval (CR1 cluster-robust, after Miller 2024 "Adding Error
  Bars to Evals", Wilson on the effective sample): the v0.7.0 NPU tool run
  reads `98/124 = 79% [71-85%] clustered [66-88%, deff 2.6]`. Paired reports
  print the paired estimate, the mean per-case difference, computed exactly:
  two identical runs read `paired diff +0pt [+0, +0]` where the unpaired
  interval read ±10 pt, and cases that cancel print +0pt, not -0pt. Every
  "unchanged" and "no regression detected" is followed by the minimum
  detectable drop at 80 % power for that case count, at the observed
  back-flip rate, never taken below 5 % — at face value, one back-flip in 42
  cases (2.4 %) printed a smaller detectable drop than seeing none did. 42
  paired cases cannot see a drop under 26 points, and 31 cases catch a
  10-point drop only 8–11 % of the time. After a multi-label comparison the
  closing line names the **weakest pairing**: the one with the largest
  detectable drop, not the one with the fewest cases. On a sampling lane run
  with `--repeats` above 1 it also prints pass^k (tau-bench's unbiased
  estimator), with k the repeats — the paraphrases of `--prompt-variants` are
  not draws: 73 % pass^3 at 79 % per draw. New in `orchestrant.benchmark.stats`:
  `clustered_rate`, `paired_difference`, `pass_hat_k`, `paired_power`,
  `paired_mde`, `back_flip_estimate`.
- **`bench_agent.py --repeats N`** (roadmap P7.4). Each trial gets a fresh
  scratch repository and a fresh opencode data and state directory.
  `XDG_STATE_HOME` is redirected too now: the recent-model list and prompt
  history used to leak into `~/.local/state` and carry across trials, and
  opencode 1.18.31 reads it — when the config names no model, its default
  model is the most recent entry in `state/model.json`, so a run without
  `--model` ran whatever model the host used last. Trials run round-robin over
  the tasks. Rows carry `attempt`; the report adds `repeats`, `trials_run`,
  `per_task`, `pass_hat_k` (k = 1..N, through `stats.pass_hat_k`) and
  `wilson_95`, the interval the score line only printed until now. No lane has
  been measured with it yet.
- **`benchmarks/upgrade_check.py`: the post-upgrade protocol as one command**
  (roadmap P7.5). Per lane, in a fixed order and never two lanes at once:
  `orchestrant-bench contract` (+ `--diff` against `--previous`), `speed
  --stream --correctness`, an answer-sized `speed --max-tokens 2048`,
  `bench_tools --repeats 3` and `bench_coding` (through WSL with `--wsl` on
  Windows, else skipped with the reason); then `bench_compare --dir`. It
  writes into a fresh directory, with `steps.jsonl` and a `MANIFEST.md`
  mapping each file → command → exit code and naming each lane's serving
  runtime. It exits non-zero on a failed step, a regression, nothing compared,
  a lane that was unreachable or relaunched mid-check, a speed step whose
  correctness check answered wrong or that lost a prompt, or a check that ran
  no step. `bench_compare`'s exit 1 (regression) and 3 (nothing compared) stay
  separate, and an exit 1 without a REGRESSION verdict counts as a failure. It
  has not had its first live run yet.
- **PowerShell coding tasks** (roadmap P7.6, first half). `bench_coding` has a
  `powershell` runner: pwsh in the bash tasks' sandbox, checks run one
  statement at a time, PSScriptAnalyzer at error severity where the module is
  installed, and a visible SKIP without pwsh. Six tasks come from this
  repository's own traps: `#requires -Version 7.0` versus 5.1, module-private
  nested imports, pipeline output in a return value, single-element array
  unrolling, `$null -eq $x` operand order, and `-ErrorAction Stop` for
  try/catch. Each has a reference, the original bug and 1–3 plausible
  half-fixes — 18 known-wrong answers in all, and the contract tests reject
  every one. pwsh runs with an 8 GiB address space, a 1 GiB
  `DOTNET_GCHeapHardLimit` and W^X off, because .NET cannot start under the
  1 GiB RLIMIT_AS or the 8 MiB RLIMIT_FSIZE (measured on pwsh 7.6.6, aarch64
  WSL2). No model has been measured on them yet.
- **A medium-size repository for `bench_agent`: `fix_medium_repo`** (roadmap
  P7.6, medium-repo half). A 32-file toy ledger package with one sign bug two
  imports from its red tests, verified by its own suite and by a CLI run on
  inputs the agent never sees; that hidden check decodes the program's output
  leniently, so bytes that are not text fail the trial instead of ending the
  run. Three cheats are refused: edited red tests, a root-conftest patch,
  hardcoded numbers. The data is in `benchmarks/bench_agent_medium_files.py`,
  the task in `benchmarks/bench_agent_medium.py`.
- **`benchmarks/bench_chat.py`: a chat-quality instrument** (roadmap P7.7).
  33 code-graded cases cover instruction following, JSON-schema replies,
  multi-turn memory and document QA at ~1k/~3.5k/~8k tokens. OVERFLOW and CUT
  rows are excluded and counted, repeats are spaced, each category gets a
  Wilson interval, and results use the shared report envelope and the
  run-start record; `tool_sha256` covers `bench_chat.py` and `determinism.py`.
  Measured on the NPU lane 2026-09-24: 27/30 = 90 % [74–97 %], the three
  `doc_8k` rows OVERFLOW; the CPU lane not yet.
- **`bench_sweep` runs `bench_chat`** (roadmap P7.7). `chat` is a sweep tool
  like `tools`: the candidate's endpoint, `--label` and the sweep's
  `--repeats`, into `chat_<slug(label)>.json`. It is gated first, skipped on
  `unreachable`, and never overwrites a file. It keeps `bench_chat`'s own
  `--max-tokens` (2048) and every category, and it is not in the default
  `--tools`.
- **`orchestrant-bench contract`: three new checks, 21 in all.** `output_cap`:
  does the server stop short of a 3000-token `max_tokens`, and at how many
  tokens. `bundle_system_prompt`: evidence of a default system prompt, read
  from usage. `response_format_json_schema`: is the schema honoured, ignored
  or refused. The module docstring and the lab README no longer say the
  output cap and the bundle's system prompt are unchecked.
- **Reports name the files that served, the drivers under them, and every
  lane's runtime** (review PROV-1). `provenance.runtime` named the GenieX build
  and its serve flags, but not the weights a model id resolved to, the bundle
  config that decides how they sample, or the drivers. Given the served model
  id — which `write_report` now passes whenever every row served one model, so
  single-lane reports carry it too — `runtime_info()` adds `model_files`:
  - a GGUF (and its mmproj) by size, mtime, `head_sha256` (its first MiB) and
    `sampled_sha256` (16 windows of 64 KiB spread evenly to the end of the
    file). The first MiB alone identifies no quant: in this cache it is
    byte-identical across all four Qwen3-4B quants, because it holds
    `general.*` and the vocabulary, and `general.file_type` sits at 5.66 MiB;
  - a QAIRT bundle by its `genie_config.json` hashed in full, with the sampler
    and context size lifted out, its context binaries (with the same two
    hashes), the HTP extensions file and the QAIRT build it was compiled with;
  - every file says whether it still matches the size in `geniex.json`.

  It also adds `drivers`: the Hexagon NPU and Adreno GPU driver versions from
  the Windows registry, which Windows Update moves while the GenieX build stays
  the same. `compare()` prints `MODEL FILES CHANGED` behind an unchanged id,
  and names an edited `genie_config.json` or HTP extensions file. A `lanes`
  report now puts each lane's own `runtime` on its row; before, the provenance
  block covered only the first lane.
- **Lane-runtime files for tools run from WSL2** (review OPS-7). From WSL2 the
  Windows-side lane process is invisible, so the runtime could only be guessed
  from the installed binary (`verified: false`). `orchestrant-bench runtimes
  --output lanes-runtime.json geniex-npu geniex-cpu`, run on the host once the
  lanes are up, writes the host's own view; export `LLM_LANE_RUNTIMES=<its
  /mnt/c path>` in WSL2 and every report there takes each lane's runtime,
  model files and drivers from it. A snapshot older than 12 h keeps its data
  but loses `verified`, and so does one whose lane ran another CLI version
  than the installed GenieX now reports (`snapshot.installed_cli_mismatch`):
  v0.6.1 → v0.7.0 was one session. An entry the host could not attribute
  (`{"error": ...}`) is skipped, and the probes after it still run.
- **`bench_compare` diffs each lane's runtime in a `lanes` report** (roadmap
  OPS-7). The provenance block covers one URL (the first lane's, or the
  batching endpoint's under `--batching`), so a second lane rebuilt,
  relaunched with other flags or re-pulled behind the same id moved its tok/s
  unnoted. `compare_lanes.py` matches lane rows by name and prints
  provenance's own runtime notes per lane as `! lane NAME: ...` (SERVING
  RUNTIME CHANGED, serve flags, MODEL FILES CHANGED, `genie_config.json`/HTP
  extensions edits). A lane in one report only is named, because the
  aggregate row then covers another set of lanes. Rows older than the field
  take the provenance runtime when their URL is the block's.
  `provenance._runtime_notes` is now the public `runtime_notes`.
- **Benchmark viewer: *Answers, load and energy*, *Serving runtime* and
  *Server contract* cards** (review OPS-6, viewer half). They show answered
  k/n, time to first answer, thinking share, lane and other cores, CPU-rail
  J/token gross and net with the report's `net_reliable` verdict (*gross only*
  for a run with no idle baseline), `provenance.runtime` with its serve flags
  (a lanes report's lane column no longer lists `aggregate`), and contract
  reports as one grid of checks against runs, oldest first by each report's
  timestamp, with changed answers highlighted. The per-prompt drill-down gains
  first answer, lane and other cores, and J/token.
  `tests/unit/frontend/test_page_compiles.py` builds and dry-run compiles the
  Reflex page and skips without Reflex; `.github/workflows/benchmarks.yml`'s
  viewer job now runs `tests/unit/frontend` with `reflex==0.9.6.post1`, so CI
  compiles the page where the test used to skip.
  `tests/unit/benchmark/test_bench_report.py::TestTheViewerReadsTheTrackedRun`
  builds the manifest over `benchmarks/benchmark_results/2026-09-23-geniex-upgrade`
  and checks that the viewer's tables print the GenieX v0.7.0 page's published
  figures.
- **The speed runner knows whether an answer arrived.** `answers.py` reads
  every place a server puts thinking (inline `<think>`, `reasoning`,
  `reasoning_content`) and records `finish_reason`, `answered` and `ttfa_s`
  (the first token after any thinking); a reply cut at `max_tokens` has no
  `wall_s_to_answer`, and the summary prints `Answered k/n` and averages
  time to an answer over the answered rows only. The viewer and
  `orchestrant-bench report` follow — their answer column says how many rows
  it covers ("24.8s (8/9 answered)"), since a run that cut more replies would
  otherwise rank fastest — and read an older report's never-closed `<think>`
  as all thinking.
- **`bench_compare` is a speed tripwire too.** `compare_speed.py` pairs decode,
  prefill and TTFT per prompt and flags SLOWER when the median decode ratio
  falls by more than 5 % or the prompts' own scatter; a CPU lane measured over
  0.3 cores of other load is reported, not judged; CPU-rail J/token is
  reported; it derives the load for reports older than `other_cores`, and a
  run that load could explain — slower under load, or faster than a loaded
  baseline — is printed `NOT judged`. A speed report no longer gets a latency
  verdict (its wall moves with `max_tokens` and includes cut replies). A
  contract pair, or any pair with nothing in common, now exits **3**
  (`NOTHING COMPARED`; 2 stays argparse's usage error) instead of "no
  regression detected".
- **`bench_compare` refuses a load-confounded verdict** (roadmap P1.5). When a
  pairing's run-start load notes fire — a run started with more than 1.0
  other cores busy, or both recorded their load and it differs by more than
  0.3 — the verdicts load can move (the speed tripwire's, the per-attempt
  time, lane throughput) are withheld, named on a closing `WITHHELD for load`
  line, and the run exits **4, `CONDITIONS DIFFER`**. Scores, per-case flips
  and batching are still judged. The order is REGRESSION 1 > CONDITIONS
  DIFFER 4 > NOTHING COMPARED 3 > 0, for one pair and over `--dir`. A
  baseline that predates the record is not refused for lacking it, and an
  NPU-lane speed pair (under 4 lane cores on both sides) is still judged when
  neither run started above 2.0 other cores, the range it was measured
  unmoved over, with a line saying so. `--allow-load-difference` restores the
  old behaviour: the gated verdicts are judged, a `NOT judged` line passes
  unjudged. `upgrade_check.py` records exit 4 as the failing status
  `conditions-differ` in `steps.jsonl` and `MANIFEST.md`, and has no override
  of its own. `contract --diff` prints the same notes and is deliberately not
  gated. The exit codes, their order and the gate live in the new
  `benchmarks/compare_verdict.py`.
- **`orchestrant-bench contract` — re-check the server behaviours the lab
  depends on, and diff them across runtime upgrades.** Every GenieX release
  moved one of them (v0.6: the output cap, `max_tokens`, tool-call parsing, the
  prefix cache; v0.7: QAIRT stop sequences, `power_mode`, the bundle's system
  prompt), and each was found by hand after it had distorted a number. Eighteen
  checks, each answering `yes`/`no`/`inconclusive`/`error`/`skipped` with
  evidence; `--diff` exits 1 when any answer moved. Its first run found that the
  v0.6.1 QAIRT lane ignores a chat `stop` while reporting
  `finish_reason: "stop"` and caches a conversation extended by a turn but not
  an identical repeat. Two of its checks, `temperature0_is_greedy` and
  `identical_repeat_intact`, name the GenieX defects under **Fixed** below;
  every determinism check puts an unrelated request before each draw.
- **Measured CPU and energy per request on a Windows host.** `hostload.py`
  finds the process listening on the lane's port and reports its CPU-seconds
  over the request (`lane_cpu_s`, `lane_cores`) and everything else the machine
  did meanwhile (`other_cores` — a llama.cpp CPU lane lost about 20–55 % of its decode
  rate to 0.5–1.0 cores of IDE and antivirus work, and no report said so);
  `energy.py` reads the Windows
  Energy Meter Interface through PDH (English counter names, so a German
  install reads the same) and interpolates the CPU-cluster rails' cumulative
  energy onto each request's exact bounds (`cpu_rail_energy_j`,
  `cpu_rail_j_per_token`, and `*_net_*` net of an idle baseline). The
  Snapdragon X exposes `CPU_CLUSTER_0/1` and no NPU or GPU rail, and every
  report's `energy.scope` says so. This replaces the roadmap's "joules are
  not measurable here" for the half of the question that separates the lanes.
- **`benchmarks/docs/geniex-v0.7.0-cpu-npu-2026-09-24.md` — the GenieX
  v0.6.1 → v0.7.0 upgrade, measured on the CPU and NPU lanes**, with every raw
  report under `benchmarks/benchmark_results/2026-09-23-geniex-upgrade/`. The
  upgrade changed two lane behaviours (QAIRT `/v1/completions` stop sequences,
  `power_mode`) and no model output; its NPU slowdown is `--log info` (−13 %
  decode, +21 % CPU-side J/token gross), not the runtime. It also retires
  beliefs of the hub's GenieX page: the QAIRT lane caches a conversation
  extended by a turn, "T=0 samples" is a server defect rather than the models,
  since v0.6 the NPU + CPU pair delivers less than the NPU lane alone (0.54–0.78×), and
  on llama.cpp `4ff829e` one Unsloth Dynamic `IQ3_XXS` answered correctly again
  (a three-question smoke test). Revised the same day after a six-lens,
  adversarially verified review of the lab — the page's "What the review
  corrected" lists every number that moved.
- **Runtime provenance.** Reports record `runtime` — the serving build (GenieX
  CLI, QAIRT and llama.cpp versions from the lane's own binary, or Ollama's
  `/api/version`) and the lane's serve flags — and `interpreter`, the Python
  build's own platform (an x64 Python under emulation still reports ARM64).
  `bench_compare` names `SERVING RUNTIME CHANGED` and changed serve flags
  before any score. Speed reports gained the `provenance` block the Sphinx page
  already claimed they had, and `bench_compare` reads it.
- **The PowerShell lint gate this repo never had.**
  `scripts/windows/Invoke-Lint.ps1` (the dev-box command) and the
  `lint-powershell` job of `.github/workflows/windows-2025.yml` (CI) run
  ANTfrastructure's
  `windows/scripts/Invoke-Lint.ps1` over `scripts/windows/`: a mandatory parse
  pass, an AST-trap pass (comma-attribute quoting, switch shadowing, glued
  parameter tokens) and PSScriptAnalyzer 1.25.0 against the hub's own
  `PSScriptAnalyzerSettings.psd1`, consumed by reference so nothing is copied
  here to drift. `-FailOnAnalyzer` and `-Path` are both passed and neither is
  optional: without the first the analyzer prints findings and exits 0,
  without the second the hub script grades the HUB's trees out of this
  checkout. Before this, ~400 lines of Windows build driver were gated by
  nothing but running them. The gate landed as a standalone
  `.github/workflows/powershell-lint.yml`; that file is gone again in the same
  unreleased cycle, for the reason under **Changed** below.
- **The hub's `--ratchets` measurement gates, with their freeze files seeded and
  committed.** `scripts/linux/run-lint-gates.sh` now passes `--ratchets`
  unconditionally, adding nine `--root` gates: the docs cross-reference gate,
  code size, complexity, dead functions, comment size, stdout returns, masked
  declarations, trailing conditionals and the shellcheck warning ratchet. The
  first run is the seed, so `function-size.allow` (22 rows), `file-size.allow`
  (9), `code-complexity.allow` (28), `comment-size.allow` (7) and
  `dead-functions.allow` (1) land in the same change; four gates need no file
  because this tree has nothing over their limits. Every row carries a reason,
  because the contract is four-way — a frozen number that shrinks, or an entry
  whose subject is gone, fails exactly like new growth.
- **`benchmarks/`, `frontend/`, `bench/` and `examples/` are graded by the
  static-analysis gate.** The hub's `STATIC_ANALYSIS_EXTRA_PATHS` (Linux) and `-ExtraPaths`
  (Windows) reach first-party code that is not `$PACKAGE_NAME`; 48 files of it
  had been outside every analyser because the driver's target list was the
  package, `tests/`, `docs/source/conf.py` and `setup.py`. codespell, vulture,
  ruff check and ruff format are clean over all four (ruff measured where its
  EXE rules cannot fire; 15 of the 22 EXE001 in *Fixed*); bandit could not reach
  them at all until the pin below. The Windows lane invokes
  the driver through `pwsh -Command` rather than `-File` for this: `-File`
  binds ONE element of an array parameter and silently discards the rest, so
  the lane would have reported green over two trees nothing had read.
- **Decision, 2026-09-15: the NAS document-AI thread moves here from
  ANTfrastructure, beside the benchmark lab that owns the question.**
  `benchmarks/nas_census.py` (the census: walk a document tree and publish the
  four numbers — total PDF pages, scanned fraction, German fraction, table
  density — plus the gate that decides whether a VLM gets budget at all),
  `benchmarks/tests/test_nas_census.py` (44 tests, offline, and green without
  PyMuPDF, which is the environment this repo actually has), and
  `benchmarks/docs/nas-document-ai.md` (the 36-agent review that prescribes
  both: model shortlist, per-file-type routing, and why the Hexagon NPU cannot
  read a page). The hub keeps no copy. The page was written in ANTfrastructure
  and says so, and its links now resolve from here — hub pages through
  `third_party/ANTfrastructure/`, the census tool as a sibling. The census
  needs no dependency this repo does not already have: it is stdlib-only, and
  `pip install pymupdf` upgrades it from an extension census to per-page
  classification, reported as SKIPPED rather than as a fabricated zero when it
  is absent.
- **AMD GPU support across monitoring and the benchmark runner.** `GPUProbe`
  now picks a vendor: NVML for NVIDIA as before, and AMD through ADL on
  Windows (the driver's `atiadlxx.dll`) or the `amdgpu` sysfs counters on
  Linux. The Windows ADL path reads the modern PMLog sensors for utilization,
  temperature and power — the legacy Overdrive5 API that `pyadl` wraps
  returns `ADL_ERR` on RDNA-era cards, verified on an RX 9070 XT — and the
  adapter memory APIs for VRAM; no Python package is required. The
  `gpu-rocm` extra adds `amdsmi`, used only to resolve a Linux card's
  marketing name. AMD devices are ordered largest-VRAM-first, so index 0 is
  the discrete GPU on an APU+dGPU host. `orchestrant-bench` now records
  `hardware.gpu` (vendor, name, VRAM, backend) and per-prompt
  `gpu_utilization_percent`, `gpu_memory_used_gb` and `gpu_power_watts`; the
  viewer renders them as a hardware row, a comparison column and a chart.
- **The benchmark viewer is a Reflex app** in `frontend/` (the `frontend`
  extra), replacing the React/Vite app that travelled with the lab. It reads
  the manifest directly (`ORCHESTRANT_BENCHMARK_MANIFEST` overrides the
  default), so the build/copy step is gone; the table and Wilson-interval
  logic is pure Python in `frontend/frontend/benchmark_data.py`, tested
  without Reflex.
- **`orchestrant.benchmark` and `orchestrant-bench`: the LLM endpoint runner.**
  Ported from ANTfrastructure's `linux/llm-stack` (one request path, backend
  registry, speed/lane measurements, statistics, provenance) so OrchestrANT
  owns the measuring identity the capability benchmarks build on. Stdlib plus
  the already-present `psutil`; named backends come from the serving stack's
  registry, found through `LLM_BACKENDS`, the hub submodule, or a package copy.
  Tests live in `tests/unit/benchmark` and run offline; `requests` joins the
  test extra for the live-contract modules.

### Changed
- **Comments are one line, only the why (2026-09-30).** The owner rule for every
  repo of the family, in `third_party/ANTfrastructure/AGENTS.md` § *Comments: one line, only
  the why*, and linked from § 2 here. 136 files, 6.5k lines out and 1.4k in; what
  was a trap moved to `AGENTS.md` § 4 (`pythonpath`, `tool_sha256`, the two bootstrap
  copies) or to the hub page it belongs to. Code is unchanged. Because
  `tool_fingerprint` hashes raw source, every lab tool whose comments changed has a
  new `tool_sha256`: reports from before and after compare as different tool
  versions. `comment-size.allow` holds no rows: nothing is over one line.
- **ANTfrastructure to `497ba711`.** The comment sweep itself, whose
  `comment-size` gate now grades every language, plus CON38 to CON41 (clang-tidy's
  GCC, atheris' libFuzzer, `3.14` vs `3.14t` venvs, the arm64/riscv64 Vulkan WSI)
  and the Windows rocm builders sharing one owner. The two bootstrap copies follow
  the hub templates.
- **`scripts/linux/ci_static_analysis.sh` no longer clears `VIRTUAL_ENV`.** The
  family image exported `VIRTUAL_ENV=/opt/venv` (root-owned `bin/`) and
  `UV_PYTHON`; it has exported neither since hub CON18 (`:latest` of
  2026-09-29), so the `export VIRTUAL_ENV=""` that kept `uv sync` off
  `/opt/venv` went. `UV_PROJECT_ENVIRONMENT` and `UV_NO_SYNC=1` stay: the
  driver still never activates the venv it creates.
- **ANTfrastructure to `547d9fd0`: the hub's images now build this repo's
  `develop`.** `renovate-local.sh --apply` took two hub commits. `547d9fd0` sets
  the hub's `APP_REF=develop` and resolves it to the commit `develop` points at
  whenever an image build starts, so what is pushed here is what the next image
  contains, with no release tag in between (AGENTS.md § 4). It also passes the
  ROCm extra as `pytorch-rocm10`. `3a692eca` gives `container-ci-windows` a
  compiler cache across runs; it is reached at `@develop` anyway. Of what this
  repo calls through the pin, only `versions.env` `APP_REF` changes; the pin
  gate still passes (7 pins compared). Known gap, on the hub side: the Windows
  ROCm image cannot build torch 2.14 yet, because AMD's ROCm 10.0 wheels stop at
  2.13.0.
- **ANTfrastructure to `c2385230`, by `renovate-local.sh --apply`.** Three hub
  commits: the consumer-pins gate now also holds torch, torchvision and
  onnxruntime-genai (`9468eb11`; this repo passes, 7 pins compared), the
  runtime image keeps base's sccache/ccache caps (`a0835db9`), and new
  `compiler-cache-restore`/`-save` actions (`c2385230`). Of what this repo
  calls, only `consumer_pins.py` changes; `RUFF_VERSION`, the torch pins and
  the CI image tags stay where they were.
- **torch 2.14.0 / torchvision 0.29.0, and the ROCm extra is `pytorch-rocm10`
  (breaking: `--extra pytorch-rocm71` is gone).** The pins now equal
  ANTfrastructure's `PYTORCH_VERSION` / `TORCHVISION_VERSION`, which its image
  force-installs over this lock; until now a dev box ran 2.13.0 and the image
  2.14.0. The hub's consumer-pins gate holds them there from 2026-09-29, with
  the riscv64 source pins and onnxruntime-genai. The ROCm extra targets ROCm 10
  systems but takes pytorch.org's `rocm7.14` wheel line, as the hub's ROCm image
  does: no torch 2.14 is built against ROCm 10 (AMD's own ROCm 10 wheels stop at
  2.13.0), and `rocm7.1` never got 2.14. That torch pulls
  `rocm[device-all,libraries]`, so the extra lists its 28 runtime packages to
  route them to that index, and installing it downloads the device libraries of
  every GPU architecture. The hub still passes `pytorch-rocm71`, because it
  builds tag v0.0.28 (`APP_REF`), and switches when `APP_REF` moves. The lock
  also moves triton and triton-rocm to 3.8.0 and, through the cu130 wheel,
  nvidia-cudnn-cu13 to 9.24.0.43 and nvidia-nccl-cu13 to 2.30.7; nothing else
  changes. Unit tests on torch 2.14.0+cpu: 913 passed, 32 skipped.
- **ANTfrastructure to `4ae8ef81`, and the benchmarks lane's pins, by
  `renovate-local.sh --apply` (2026-09-29).** The gitlink takes the hub's
  `develop` tip, 38 commits on from `eba03218`. Of what this repo calls, only
  action pins in the hub's reusable workflows and composite actions, the
  llm-stack's open-webui (v0.11.4) and glances (4.5.7) images, and new
  Windows-only FFmpeg codec keys in `versions.env` change. The four Python
  drivers, `run-lint-gates.sh`, `renovate-local.sh`, `ci-image-ref.sh`,
  `backends.json`, the gateway renderer and plugin and the imported PowerShell
  modules are byte-identical, and `RUFF_VERSION` stays 0.16.8.
  `benchmarks.yml` moves `astral-sh/setup-uv` v9.0.0 → v10.2.0, pinned to its
  commit as the hub's lanes are; v10's one breaking change turns the cache off
  for `pull_request_target`, `workflow_run` and `release`, none of which
  trigger this workflow. The contract job's ollama service moves 0.34.0 →
  0.34.4 by digest, by hand: the tool has no locator for a `services:` image.
  Still held by `renovate.json`'s approval rules: ruff 0.16.9 (the hub pins
  0.16.8), onnxruntime-genai 0.17.1 (the hub pins 0.15.2), and torch 2.14.0 /
  torchvision 0.29.0, which `whl/rocm7.1` does not carry (`whl/rocm7.2` does).
- **ANTfrastructure to `eba03218`, the hub's `develop` with the gateway
  merged.** `38b91aa1` merges `feature/apisix-gateway` (`6bf205b2`, the
  previous pin) into the hub's `develop` (`1dc4a776`). `eba03218` on top of it
  rewrites the two `gateway-e2e` matrix rows of the hub's
  `llm-stack-serving.yml` as block mappings, which the hub's
  workflow-conventions gate can read; nothing here calls that workflow. The pin
  now sits on the branch `.gitmodules` tracks again: `branch = develop` since
  `750d455`, which `renovate-local.sh --apply` and
  `git submodule update --remote` follow. Of
  what this repo calls, the 20 develop commits it adds change only
  `ci-image-ref.sh`, `versions.env` and the CI image ref gate, all to add the
  Windows arm64 cross bundle (`--windows-arm64`,
  `CI_IMAGE_WINDOWS_ARM64_TAG=winarm64`), which no lane here uses. The four
  Python drivers, `run-lint-gates.sh`, `renovate-local.sh`, the llm-stack
  `serve-stack.sh`, `backends.json`, the gateway renderer and plugin, the three
  imported modules, the two Windows Python drivers, `Invoke-Lint.ps1`, the two
  shared templates and the four reusable workflows are byte-identical to
  `6bf205b2`, and `RUFF_VERSION` stays 0.16.8. The hub's
  `ci-build-triggers.md` now says every platform lane runs on every push, so
  the AGENTS.md § 2 row names it for that; AGENTS.md, README.md and
  `renovate-local.sh` now say `branch = develop`.
- **ANTfrastructure to `6bf205b2`, and ruff 0.16.7 → 0.16.8 with it.** The pin
  takes the hub's llm-stack gateway and the 145 hub commits since `f65ccae9`.
  `6bf205b2` is the tip of the hub's `feature/apisix-gateway`, the commit the
  gateway was accepted on; it reached the hub's `develop` with the merge
  `38b91aa1` (the entry above).
  The hub now pins `RUFF_VERSION=0.16.8`, so `pyproject.toml`,
  `.pre-commit-config.yaml` and `uv.lock` move together; `ruff format --check`
  and `ruff check` 0.16.8 are clean over the tree, measured on Windows, where
  ruff's EXE rules are compiled out (the Linux lane's 22 EXE001 are in
  *Fixed*). The registry the lab reads
  moved with the pin: `geniex-gpu` serves `unsloth/Qwen3-4B-Instruct-2507-GGUF:Q4_0`
  (reports before 2026-09-25 measured the base Qwen3-4B GGUF under that name),
  `geniex-cpu-9b` is the CPU lane with the 9B distill, and six `lab-*` entries
  reach the lanes through the gateway. Every hub path the wrappers,
  `Build-Windows.ps1`, `Invoke-Lint.ps1` and the workflows name still exists.
  The pin also moves `CI_IMAGE_LINUX_TAG` from `latest-cross` to `latest`, and
  the CI image ref gate (`run-lint-gates.sh`, *actionlint + CI image refs*)
  failed on the one place this repo spelled the old tag out: a comment in
  `ubuntu-26.04-amd64-arm64.yml`, which now names `ci-image-ref.sh` instead.
  `tests/unit/benchmark/test_serving_evidence.py` holds three sha256s equal:
  the tools prompt's raw bytes, the registry's pin for them, and
  `system_prompt_sha256` in both P8.1 reports.
- **The speed runner's correctness probe splits integrity from capability,
  and `--correctness-only`'s exit code now reads the integrity items only — a
  behaviour change.** Its OK/DEGRADED/BROKEN verdict blamed "broken kernels or
  an over-aggressive quant" for any wrong answer. On 2026-09-24 that read
  Llama-3.2-3B and Phi-4-mini as BROKEN (3/6) and the Qwen3-4B-Instruct-2507
  GGUF and Qwen2.5-Coder-7B as DEGRADED (5/6) on healthy lanes: every miss was
  strawberry, Canberra, the 5-machines puzzle or 9.9 vs 9.11, and every model
  answered both arithmetic items. Each probe item now has a kind.
  - *Integrity items* decide the verdict, the `--correctness-only` exit code,
    `upgrade_check`'s speed step, `bench_sweep`'s gate and the viewer's
    banner: 23 * 17, 17 squared, plus four new one-step items (100 − 37, the
    next number after 2, 4, 6, 8, days in a week, a word copied back from the
    prompt).
  - **`--correctness-only` exits 0 when only capability items are wrong or
    cut**, where it exited 1 on any wrong answer and 2 on any cut one. It exits
    1 on a wrong integrity answer, or when no integrity answer came back even
    if capability items answered, and 2 when an integrity answer was cut.
  - *Capability items* are printed and recorded apart, as `capability: n/m --
    not a kernel verdict`. A quant that costs only reasoning items now reads
    `OK` (Qwen3-4B's `Q2_K`, 4/6, lost two reasoning items); it shows in
    `bench_compare`'s capability line against the same model's earlier
    report, not in the verdict.
  - The four new items had not been asked to any model when they were added;
    the first `--correctness` run on each lane is their check. **Live check, 2026-09-25** (`--correctness-only` on every campaign model, `benchmarks/benchmark_results/2026-09-25-probe-kinds/`): all ten -- the NPU instruct 4B and Qwen3-8B, the thinking and instruct 4B, Coder-7B, Llama-3.2-3B, Phi-4-mini, the 9B and 2B distills on the CPU lane, the instruct 4B on the GPU lane -- answer all six integrity items, the four new ones included, and read `OK`; their capability scores run from 4/4 down to Phi-4-mini's 0/4.
  - The report's `correctness` block keeps its old fields, counted over every
    item (a new report's `score`/`total` count 10 items, an older one's 6),
    and adds `integrity`, `capability`, `verdict` and a `kind` per item.
  - Older reports are split by prompt, and `bench_compare` compares a speed
    report's integrity items paired by prompt: the first old-to-new comparison
    pairs the two arithmetic items only, and capability answers are listed
    when they move, never judged. An integrity verdict that becomes `BROKEN`
    is a REGRESSION whatever the pairing shows. Two paired items cannot
    separate even a total loss (2 worse / 0 better is p=0.5), and before kinds
    the unpaired score read 6/6 → 0/6 as a REGRESSION.
  - `report manifest` writes both kinds' counts for older reports too
    (`correctness.annotate`), so the viewer's banner judges the integrity
    answers of every report; a manifest built before 2026-09-25 is judged on
    every answer until it is rebuilt.
  - The probe moved to `orchestrant/benchmark/correctness.py`, which the speed
    report's `tool_sha256` now covers, so the first comparison against a speed
    report written before this prints `BENCHMARK SOURCE CHANGED`.
- **`bench_compare.py` is under 800 lines: the suspect-case block and `--dir`
  are modules of their own.** `is_control`, `suspect_cases`,
  `mark_suspect_cases`, its `_recount_*` helpers and `measured` moved
  unchanged to `benchmarks/compare_suspect.py`; `pair_directories`,
  `baseline_path`/`BASELINE_DIR` and the `--dir` loop to
  `benchmarks/compare_dirs.py` (1011 → 762 lines; its `file-size.allow` row is
  gone). `bench_compare` still serves every moved name, so no caller had to
  change an import. Neither module imports `bench_compare`: the `--dir` loop is
  handed its `compare()` and `load()` instead, so `bench_compare.py --dir`
  never loads a second copy of itself. The split alone changed no output:
  output and exit codes are byte-identical before and after it over 532 runs
  on the tracked reports — every 2026-09-2* report against itself,
  same-benchmark pairs of speed, tools, coding, lanes, contract, chat and
  agent reports, `--dir` in both directions between
  `2026-09-23-geniex-upgrade` and `2026-09-24-upgrade-check-v070` (they share
  no report names, so that pair exercises only the "no report names in
  common" exit) plus each directory against itself, `--baseline`,
  `--save-baseline` and the error paths.
- **With a control among the candidates, `bench_tools`, `bench_coding` and
  `bench_chat` hash `compare_suspect.py` into `tool_sha256`.** Its recount
  sets every other row's `passed`/`total`/`effective_n`/`effective_k`, group
  tables and walls before the report is written, so an edit to it moves a
  score the way a grader edit does. No fingerprint covered it while it sat
  inside `bench_compare.py`, and hashing that file would have been wrong: most
  of it is the comparison, which decides no report's numbers. Runs without a
  control keep their file set. Their `tool_sha256` still moves once, as after
  any edit, because `bench_tools.py`, `bench_coding.py` and `bench_chat.py`
  themselves changed (a default `bench_tools` run: `898fcac8c796e51a` →
  `b76294d033397b9b`, the `--turn-growth` fix below included). **The first
  comparison of any `bench_tools`, `bench_coding` or `bench_chat` report
  against one written before this prints `BENCHMARK SOURCE CHANGED`**; a
  control run's line also names the added file. Re-save those baselines and
  read the next `upgrade_check` `--dir` with that in mind. No tracked report
  or baseline has a control.
- **The prompt-variant helpers live in `benchmarks/bench_variants.py`, and
  `mark_suspect_cases()` owns the recount.** `variant_spread`,
  `variant_spread_lines`, `variant_report_fields`, `phrasing_agreement` and
  `VARIANT_FIELDS` moved unchanged out of `bench_tools.py`.
  `bench_tools.rescore_variants` is gone: `mark_suspect_cases()` re-derives
  `effective_n`/`effective_k` and the spread through `variant_spread()`
  whenever a report carries `variant_case_count`, so the producers call
  nothing after it. `effective_k` still means observed through the prompt as
  written. Under `--prompt-variants`, `bench_tools` and `bench_coding` hash
  `bench_variants.py` into `tool_sha256`; `bench_coding`'s hash never covered
  the variant arithmetic before.
- **Decision, 2026-09-24: the workflows follow the fleet naming convention.**
  `windows-2025.yml` is `windows-x64.yml` ("Windows x64 · build + test"; its
  concurrency group follows the file name), and the display names are
  `Lint gates`, `Submodule pins` and `Benchmarks`, spelled as every repo in the
  family spells them. Triggers, jobs and job ids are unchanged, so check-run
  names are too; the README badge follows the new file.
  `ubuntu-26.04-amd64-arm64.yml` keeps its name for now: splitting it into
  `linux-x64.yml` and `linux-arm64.yml` needs a hub reusable-lane input that is
  not on hub `main` yet.
- **No tool fingerprints `provenance.py` any more** (review OPS-9). The
  determinism probe moved to `orchestrant/benchmark/determinism.py`
  (re-exported from `provenance`), and only the tools that run it hash it.
  `source_changed_during_run` is now recorded as `false` when checked and
  unchanged, where it used to be absent. **The first comparison against any
  baseline saved before this change prints BENCHMARK SOURCE CHANGED for every
  tool**, because each one's file set or source changed (`contract.py`,
  `lanes.py` and, for the speed runner, `hostload.py` were all edited);
  re-save the baselines after merging.
- **`bench_agent` refuses an override file in any directory from the protected
  tests up to the workspace root**, not only in the tests' own directory:
  pytest loads the rootdir's conftest for `tests/` too, which the flat
  fixtures never had to consider. Flat fixtures are unaffected. The report's
  `tasks_run` now counts distinct tasks (unchanged at `--repeats 1`) and
  `trials_run` counts rows; `tool_sha256` covers the two medium-fixture
  modules.
- **`orchestrant.benchmark.report.build_manifest` gives every entry
  `runtime`, `base_url`, `energy`, `cpu_threads`, `backend`, `model` and
  `timestamp`** (`run_fields()`), and takes the host record from the first
  real `hardware` block (`host_hardware()`) rather than from whichever file
  sorts first. The viewer's per-prompt drill-down prints `cut` instead of `-`
  for a reply stopped at `max_tokens`.
- **ruff skips `third_party/` and `.claude/`** (`extend-exclude` in
  `pyproject.toml`): the submodule is ANTfrastructure's code under its own lint
  profile and agent worktrees are other checkouts, and a bare `ruff format` at
  the root rewrote both on 2026-09-24. Explicit paths still reach them.
- **The Python 3.13 test legs are gone, on both lanes.** `test-python-versions`
  in `.github/workflows/ubuntu-26.04-amd64-arm64.yml` and `$PythonVersions` in
  `scripts/windows/Build-Windows.ps1` are now `3.14 3.14t`, and the docs index
  links and includes the 3.14 report instead of the 3.13 one. ANTfrastructure's
  ONNX Runtime single-source rule (2026-09-23) moves a synced venv's ORT onto
  the image's chain wheels, which are cp314 only, so a 3.13 leg inside the
  images fails its sync; the images carry CPython 3.14 only (owner decision).
  The classifiers keep 3.13, and ruff/ty still target it.
- **`third_party/ANTfrastructure` → `35960a87`, and NO re-sync with it.** The
  shared-config templates did not move between `3c83a5e3` and this pin, and
  the drift gate is what says so rather than this sentence assuming it:
  `sync-shared-config.sh --repo-root . --check` reports both declared assets
  OK and `Shared config in sync.` What the pin carries for this repo is the
  bandit argument fix and the Windows lane's two new inputs, both below.
- **bandit reaches `benchmarks/`, `frontend/`, `bench/` and `examples/` for the
  first time, and `BANDIT_EXCLUDES` / `-BanditExcludes` owns its `-x` list.**
  Both hub drivers spelled the extra paths as one `-r` per target, and
  bandit's `-r` is a `store_true` flag against a single `nargs='*'` positional,
  so the gate died with `unrecognized arguments: benchmarks frontend bench
  examples` (exit 2) every time the knob was set. Measured here against bandit
  1.9.4, reported upstream, fixed upstream in `17a4733f` on the Linux driver
  and its Windows twin; the two comment blocks that documented the breakage
  are deleted with it. With the knob working, the hub's default exclude list
  leaves 1025 findings — 973 of them in `benchmarks/tests`, 959 of those B101
  (`assert` used in a test). The default already drops this repo's top-level
  `tests/` for that reason and its entries are anchored at the working
  directory, so the lab's own suite has to be named: both lanes now pass the
  hub default plus `benchmarks/tests`, which is the same judgement
  `pyproject.toml` already records for ruff (`benchmarks/tests/*.py` ignores
  `S101`). 52 findings remain (43 low, 9 medium, 0 high, over 18699 lines) and
  they are NOT triaged: 33 in `benchmarks/` and the 19 under
  `orchestrant/benchmark` that the extra-paths entry above already recorded as
  the static-analysis lane's pre-existing red, beside vulture's 18, codespell's
  5 and ty's 6. They are the same owner decision, not a new one, and the shape
  of it is now visible: `pyproject.toml` already ignores ruff's twins of these
  exact codes in these exact trees (`S101`, `S105`, `S108`, `S310`, `S603`,
  `S607` for `benchmarks/*.py`; `S110`, `S112`, `S310`, `S603`, `S607` for
  `orchestrant/benchmark/*.py`) as a frozen port baseline with a tracked
  follow-up. bandit has no per-file-ignore table, so saying the same thing to
  it means either a `--skip` list or ~52 inline `# nosec` twins — a
  suppression-policy call, which an adoption pass does not get to make.
- **The PowerShell lint job is `lint-powershell: true` on the hub's reusable
  Windows lane, and `.github/workflows/powershell-lint.yml` is deleted.** The
  hub grew the `lint-powershell` / `lint-path` inputs (`acf85514`) because
  this repo and OxidANT hand-wrote the same job within a week. The deleted
  file agreed with the lane on everything that matters — `windows-2025`, the
  same pinned checkout SHA with `submodules: true` and `fetch-depth: 1`,
  PSScriptAnalyzer pinned to `1.25.0`, the hub's own `Invoke-Lint.ps1` with
  `-FailOnAnalyzer` — and differed only in the directory, which is
  `lint-path: scripts/windows`. Two things the input does not carry were kept
  rather than dropped with the file: the `concurrency` group moves to
  `windows-2025.yml`, where it now also covers the container build that never
  had one, and the gate loses its `paths:` filter, so it runs on every push
  and pull request to main instead of only on `scripts/windows/**` — strictly
  more coverage, never less. `scripts/windows/Invoke-Lint.ps1` stays, for the
  reason `scripts/linux/run-lint-gates.sh` stays: it is the dev-box twin of a
  lane that cannot call it. The separate README badge goes with the workflow.
- **`third_party/ANTfrastructure` → `3c83a5e3`, and the shared config re-synced
  with it.** The pin carries the knobs above plus the reusable workflows below.
  Hub `08137b27` rewrote `shared/linux/templates/antfrastructure.sh`, which this
  repo vendors as `scripts/linux/lib/antfrastructure.sh`, so the shared-config
  drift gate goes red the moment the pin moves: both halves are in one commit.
  The body gained a three-place `ANTFRASTRUCTURE_DIR` search (explicit
  environment answer, submodule, plain `antfrastructure-tools` sibling) and a
  not-found message that branches on whether `.gitmodules` declares the
  submodule at all.
- **`lint-gates.yml` and `submodule-pins.yml` are `uses:` lines now.** Both jobs
  were copies, and both headers said so — the lint one carried the instruction
  verbatim ("replace this job with a `uses:` when ANTfrastructure grows a
  reusable lint lane"). 108 lines of workflow become 16 lines of configuration;
  the runner pins, the SHA-pinned checkout, the uv install, the Pester 3.4.0
  measurement and the pin-suite wiring all move upstream. What stays is this
  repo's own: when each lane runs, and `ratchets: true`.
- **Every code and prose cross-reference names the tree its page is in.** The
  hub's doc-links gate takes `--root` now, so this repo can grade its own pages;
  it found twenty dangling references, all of them already wrong for a reader.
  The hub's pages are spelled `third_party/ANTfrastructure/docs/...` and the
  lab's `benchmarks/docs/...`; `AGENTS.md` no longer points a hub heading at its
  own file; two bare `§ 1n` / `§ 1m` in `benchmarks/README.md` now name the
  GenieX page they belong to; and the two generated-file rules in `.gitignore`
  are anchored (`/docs/source/README.md`), which is both more precise and no
  longer shaped like a pointer.
- **`Build-Windows.ps1`'s `Write-Log` is `Write-LogInfo`.** It shadowed a cmdlet
  PowerShell ships (`PSAvoidOverwritingBuiltInCmdlets`), which is the one
  finding the new PowerShell lane had; fixing it first is what lets the lane
  start green instead of starting with an exception. The name now also matches
  its three siblings.
- **`onnxruntime-genai` / `onnxruntime-genai-cuda` follow ANTfrastructure again:
  `0.14.0` → `0.15.2`.** Three pins carried the comment "keep in sync with
  ANTfrastructure ONNXRUNTIME_GENAI_VERSION" while that key had already moved to
  `v0.15.2`. 0.15.2 resolves `onnxruntime` 1.29.0, matching the hub's
  `ONNXRUNTIME_VERSION=v1.29.0`. `onnxruntime-genai-directml` stays unpinned —
  PyPI publishes nothing at that version for it — and its comment now says so
  instead of naming the superseded `v0.14.0`.
- **`ruff` config: `CPY001` (missing-copyright-notice) is explicitly disabled.**
  It and `PLR0917` left preview in ruff 0.16, so pinning `ruff==0.16.4` took a
  `select = ["ALL"]` project from 3 findings to 63 with no code change. This
  project states its licence once in `LICENSE`, not per file; the four
  `PLR0917` findings were fixed in the code instead. `vulture` now runs at
  `min_confidence = 100`, and `codespell` skips generated Cython `.c` output and
  knows `nd` (`tvm.nd.array`) and `DocumANTation` — each with the reason in
  `pyproject.toml`.
- **Renovate's "moves with ANTfrastructure" rule covers every spelling of those
  pins.** `matchDepNames` named only `ruff` and `onnxruntime-genai-cuda`, so the
  `.pre-commit-config.yaml` rev (which the pre-commit manager reports as
  `astral-sh/ruff-pre-commit`, not `ruff`) and the plain `onnxruntime-genai` pin
  could still be bumped unattended — the exact drift the rule's own description
  says it prevents.

- **Decision, 2026-09-15: the repository declares all four of its topics, and
  nothing is split out.** It is the `orchestrant` package, the family's LLM
  benchmark lab (`benchmarks/` plus the `orchestrant.benchmark` runner), the
  template a new Python AI project starts from, and the Reflex viewer in
  `frontend/`. `pyproject.toml`'s description and keywords, `README.md` § About
  The Project and `AGENTS.md` § 1 now all say so; no code moved.
- **Decision, 2026-09-15: the one large tracked binary is documented, not
  rewritten out of history.** `resources/models/yolov26m.onnx` (78 MiB) stays
  tracked because it is the YOLO monitor's default `--model`; the reason and
  the explicit refusal to run `filter-repo`/`filter-branch`/BFG/LFS are in the
  new `resources/models/README.md`, and `.gitignore` now excludes `*.onnx`,
  `*.gguf`, `*.pt` and `*.pth` with a single exception for that file, so
  nothing new joins it.
- **`Build-Windows.ps1` calls the hub's Windows Python drivers instead of
  re-inlining them.** Static analysis is now
  `third_party/ANTfrastructure/windows/scripts/python/Invoke-CiStaticAnalysis.ps1`
  and both packaging steps are `Invoke-CiPackaging.ps1`, each launched as a
  child process with `-RepoRoot` (and `-PackageName orchestrant`, without which
  the driver would derive the distribution name). Tool-list parity with the
  Linux lane is structural now rather than a rule restated in a comment. The
  pytest matrix stays local: the hub's `Invoke-CiTests.ps1` was removed
  upstream in ANTfrastructure 6f5aef72.
- **The Windows bench demos are soft, like the Linux lane's.**
  `bench/demo_*.py` failures log `<demo> skipped` instead of failing the step,
  matching `ci_tests.sh:113-120`; the unit tests above them stay hard.
- **`.github/copilot-instructions.md` is Copilot's slice only**, in English,
  ~85 lines instead of 200: typing policy, the `uv`/`ruff`/`ty` commands, the
  commit format and Do/Don't, with the gate mechanics linked to `AGENTS.md`
  § 4 rather than retold. The `archive/` directory it named does not exist.
- **`tests/fuzzy/` is gone**, with its `AGENTS.md` entry. It held one
  `.gitkeep` and never a hypothesis or atheris test; git history keeps it.
- **Dependabot is kept deliberately, and its comment is true now.** The claim
  that the config had "never actually opened a PR" was false (#13-#33), and its
  retirement condition — the shared Renovate preset not being on
  ANTfrastructure's default branch — no longer holds. It stays as the only
  unattended watcher, because the Renovate GitHub App is installed nowhere in
  this family.

### Fixed
- **codespell is clean over the static-analysis scope.** The last of the
  lane's codespell findings was `openai_api.py:821` `Ans ==> And`, which is
  the speed table's `"Ans(s)"` (answer-seconds) column header, not a typo. It
  is excused in `pyproject.toml` by an `ignore-regex` for that exact literal,
  not inline: `openai_api.py`'s bytes are part of the speed runner's
  `tool_sha256`. `ans`/`Ans` stay reportable everywhere else. codespell 2.4.2
  over CI's paths: exit 0.
- **vulture is clean over the static-analysis scope.** Its 16 findings were
  `tests/unit/benchmark/test_v1_api.py` asking for the side-effect fixtures
  `wait_for_ollama` and `wait_for_model` as parameters it never read. The 15
  test methods now name them in `@pytest.mark.usefixtures` (method level, so
  the error-path tests do not start waiting for a model). The
  `available_models` fixture keeps its parameter for ordering, because pytest 9
  rejects marks on fixtures, and `del`s it, which is vulture's marker for a
  kept argument. The same requests run in the same order. vulture 2.16 over
  CI's paths: exit 0.
- **ty is clean on Linux and on a win32 target.** It had 5 errors.
  - `gpu.py` imports `pynvml` through `importlib.import_module`. An `import`
    statement declares the name as the module, so ty rejected the `None`
    fallback. Its `# type: ignore` had been dead since ty 0.0.25. The
    suppression-free form keeps every `pynvml is not None` guard enforced: an
    unguarded use is still reported.
  - `gpu_amd.py`'s `_AdlApi` declares `_lib`/`_msvcrt` in its class body. The
    declarations are annotations only; no attribute is created. `__init__`
    binds them after a non-Windows `raise` that a Linux-targeted checker
    cannot see past.
  - `provenance.py`'s two `resource.getrusage` calls carry a
    `ty: ignore[unresolved-attribute]`. The Windows lane will report them once
    it reaches ty, and they are already guarded by `except Exception` at
    runtime.
  - Checked with ty 0.0.59 in a venv synced like CI's (`--all-extras`), with
    the default and `--python-platform win32` targets. Runtime is unchanged:
    36 GPU tests pass.
  - `pyproject.toml`'s ty comment no longer says the Windows lane syncs
    without extras.
- **ruff check is clean on Linux: no EXE001 (22 before).** The files flagged
  had a `#!/usr/bin/env python3` line but were tracked `100644`. One of them,
  `orchestrant/benchmark/gateway.py` (added in `a387f2e`), was first linted by
  CI on `b25f0eb`.
  - The 16 that keep the shebang get the executable bit, set with
    `git update-index --chmod=+x`, which works with `core.fileMode=false`.
    - Ten are hashed into a `tool_sha256`: `bench_agent`, `bench_chat`,
      `bench_coding`, `bench_embeddings`, `bench_tasks`, `bench_tools`,
      `bench_variants`, `geniex_toolcall_shim`, `lanes` and `openai_api`.
    - `inspect_gguf.py` is sent to the model as `--context-tokens` padding
      (`PAD_SOURCES`).
    - `provenance.py`'s line count is frozen in `file-size.allow`.
    - `bench_compare`, `bench_sweep`, `nas_census` and `upgrade_check` are
      entry points run as `python3 <path>`.
  - The 6 helpers lose the shebang: `client.py`, `gateway.py`, `stats.py`,
    `report.py`, `compare_lanes.py` and `compare_speed.py`. They are in no
    fingerprint set and no `PAD_SOURCES` list, and every documented way of
    running them is `python …` or `-m`.
  - No `tool_sha256` moves, and the wheel still ships 0644 `.py`. The sdist
    now carries 0755 for `lanes.py`, `openai_api.py` and `provenance.py`.
  - Why nobody saw them: ruff compiles its EXE rules out on Windows and skips
    them under WSL, so every check before the Linux container read clean.
- **`benchmarks/prompts/tool-disambiguation.md` is the bytes P8.1 measured in
  every checkout.** The blob was LF (1786 bytes, sha256 `30296646…`) while
  P8.1 read the Windows working copy (CRLF, 1823 bytes, `970a8e4f…`): a WSL,
  CI or fresh LF checkout had other bytes, and the gateway, which pins the raw
  bytes, would refuse to render from it. A `-text` rule in `.gitattributes`
  stores and serves the CRLF bytes unconverted.
- **A cut reply with no `<think>` marker has an unknown thinking share, not
  0 %.** Qwen3 templates open `<think>` in the prompt, so a reply cut before
  `</think>` carries no marker. The 9B distill's two CUT rows of
  `cpu-9b-classic-r3.json` read 0 % beside 42–96 % on the seven that finished.
  `answers.thinking_share` records such a reply as `thinking_char_share: null`
  with a `thinking_share_note`, for the speed runner and for `bench_coding`,
  whose log prints `think=  ?%`. A finished reply with no marker keeps 0.0.
  `answers.row_thinking_share` and the viewer treat an older report's cut 0.0
  as unknown. The summary line and the viewer's Think columns average the
  known shares and say how many are unknown (`(N unknown)`, `?` per prompt).
  The rule is per row, so the cut rows of instruct runs read unknown too —
  37 in 15 tracked reports — though their 0.0 was probably true.
- **A tool call written as text fails the cases that want none.** Llama-3.2-3B
  writes its calls as text JSON: `cpu-llama3b-tools-r1.json` passed all seven
  restraint and irrelevance cases as "no call", and in its `--accept-text-json`
  run every one was a call written as text. This is shown for
  `no_tool_arithmetic`, whose reply both runs share byte for byte, and
  inferred for the other six. Those cases, and the follow-ups `use_result`,
  `long_result` and `deep_history`, now read the reply with the flag's own
  parser whether or not the flag is set. Such a row fails with `(written as
  text)` and the start of the text after any `</think>` in `detail`, and
  records `recovered: true`. `grade_followup` loses its `accept_text_json`
  parameter. `geniex_toolcall_shim.py` is hashed into every case-suite
  report's `tool_sha256`, so a baseline saved before prints `BENCHMARK SOURCE
  CHANGED`.
- **`orchestrant-bench contract` no longer times out a slow lane's cold
  prefill** (defect 7). Every request had 600 s, and Ollama at 4 threads
  (11.7–11.9 tok/s on the 9B) needed ~613 s for the 8000-token prefix check.
  `--timeout` sets each request's timeout (default 600). The prefix-cache and
  overflow requests get at least their prompt's tokens / 6 s, about half the
  slowest cold prefill measured: 1334 s at 8000 tokens, while the 2000-token
  default keeps 600. That is a floor: an explicit `--timeout` can raise it but
  not lower it. The output cap keeps its 1800 s floor. The stream-usage and
  `/v1/completions` stop checks, which had a fixed 300 s, now take the same
  timeout. The report's config records `timeout_s`, `prefix_timeout_s` and
  `overflow_timeout_s`.
- **A reply that arrives in one burst has no per-row decode rate.** Ollama sent
  three 8–12-token replies of the roadmap run's
  `ollama-t8-4b-instruct-speed-answer.json` in one burst (latency == TTFT),
  and their 0.36–0.72 ms decode windows stored 9,733–26,712 tok/s. The
  viewer's per-prompt table, `bench_compare`'s per-prompt pairing and the
  summary's per-request range all read those rows. A speed row now also
  records `decode_s`, its decode window. Where that window is under 50 ms, or
  the reply has under 2 tokens, `decode_tok_per_sec` is null and
  `decode_rate_note` says why (`answers.decode_fields`). The shortest real
  window in the 25 tracked speed reports is 174 ms, and 50 ms is also above
  three ticks of the 15.6 ms clock `time.monotonic` had on Windows before
  Python 3.13. The floor withholds a real rate too where a short reply
  decodes fast: an 8-token reply keeps one only up to 140 tok/s. The pooled
  Decode figure reads `decode_s`, so it counts the same rows as before: every
  tracked speed report pools to the same figures, and the t8 run still reads
  24.7 tok/s. Reports written before this change keep their stored per-row
  values, and the viewer's per-prompt table and the summary's per-request
  range still show them: the t8 run still reads 21.6–26712.0.
  `bench_compare`'s per-prompt pairing does not use them:
  `answers.row_decode_rate` reads such a row's window back as
  `(completion_tokens - 1) / rate` and pairs no rate under 50 ms. Paired as
  stored, the t8 run's three bursts set the noise band, and a rerun that lost
  20 % on the other six prompts read `noise +/-40%` and passed.
- **`bench_tools --turn-growth` records why a turn failed.** Turn 9 of the 9B
  run (`cpu-9b-turn-growth.json`) recorded only `HTTP Error 400: Bad Request`
  and logged `ERROR HTTPError`. A turn that fails with an HTTP error now adds
  `http_status` and `response_body` (the first 500 characters) to its row, and
  the log line prints both. `error` still holds the status line, and nothing
  else a row records changes. The body is read by
  `orchestrant.benchmark.client.http_error_detail`, the reader `post_json`'s
  callers can share. The case suite's errored rows now record them too (next
  entry).
- **`bench_tools` records why a case errored, and its turn-growth loop answers
  every call.** All three draws of the NPU lane's `long_result_find_failure`
  in the upgrade check of 2026-09-24 (`geniex-npu-tools.json`), and its one
  draw in `npu-tools-variants.json`, recorded `request failed: HTTP Error 400:
  Bad Request` and logged `ERROR HTTPError`. An errored case row whose request
  failed with an HTTP error now adds `http_status` and `response_body` (the
  first 500 characters, read by `client.http_error_detail`), and its log line
  prints both on one line. `detail`, the score and a row that failed any other
  way are unchanged. The turn-growth loop answered only a turn's first call
  (`tool_calls[0]`), so a turn with two calls sent the next request an
  assistant call with no tool message, which an OpenAI-compatible server may
  refuse. Every call now gets its own tool message, one per `tool_call_id` in
  call order; a call without an id is given one on the echoed call and its
  answer alike. Each turn records `tool_call_count`, and its line reads `N
  tool_calls` when N > 1. A turn is still one request and `wall_s` is its
  time. `approx_context_tokens` is still content characters over 4 and now
  counts every answer, so after a multi-call turn it reads higher than the old
  loop's history would have. Whether this caused the 9B's turn-9 400 is not
  known: its replies were not stored. The 9B does make several calls in one
  turn on that lane — it passed all three `parallel` cases of
  `cpu-9b-tools-opencode.json`, behind the same preamble — so a two-call turn
  8 is possible.
- **One speed summary, printed the same everywhere** (roadmap OPS-6). The
  speed runner's table, `orchestrant-bench report summary` / `report table`
  and the Reflex viewer each averaged a run's rows their own way and printed
  different headline tok/s for one report — for the tracked
  `v070-npu-speed.json`, `Tokens/sec 18.3 avg` and `T/s: 18.3` (a mean of
  per-request rates, which the viewer charted as "overall"), `Overall … 25.4
  tok/s` (the 427 prompt tokens counted as output) and `Decode only 19.7
  tok/s avg`. `orchestrant/benchmark/speed_summary.py` now computes each
  figure once: **Decode**, the tokens after each first one over the seconds
  spent decoding them; **Overall**, completion tokens over the summed request
  time (each request's latency, sent one after another); **Prefill**, prompt
  tokens over the summed TTFTs; **TTFT**, a mean. The rates are pooled across
  requests, like the CPU-rail J/token. Every printer reads it, the viewer
  through a `speed` block that `report manifest` now writes per run; that
  report reads Decode 19.6 and Overall 19.3 in all of them. Pooled, because a
  mean of per-request rates let 8-token replies weigh as much as 256-token
  ones: it put the GenieX v0.6.1 → v0.7.0 NPU decode loss at −13.4 % where the
  per-prompt median `bench_compare` prints is −14.7 % (pooled −14.8 %), and
  read 19.2 tok/s for a 2048-token CPU run that decoded at 13.9. Errored
  requests (any `error` key, even an empty message) leave every figure and are
  counted in the summary header and the `report` lines; the viewer now counts
  such a row as errored too, where it had listed it as a served request,
  averaged it into Answer and left it out of the Errors count. The runner's
  `Tokens/sec min/avg/max` line is gone; the per-request range is printed
  beside Overall and Decode. `report.summarise()` returns the summariser's
  keys (`requests`, `errored`, `decode_tok_s`, `overall_tok_s`, …) in place of
  `n` and `tokens_per_sec`. The viewer's columns are now "Decode tok/s" and
  "Overall tok/s", and its model card shows "Avg overall tok/s". A manifest
  written before this change shows "-" there; rebuild it with
  `orchestrant-bench report manifest`. The published decode figures this
  moves are corrected in `benchmarks/docs/geniex-v0.7.0-cpu-npu-2026-09-24.md`.
  `tests/unit/frontend/test_viewer_job.py` fails any viewer test that imports
  the package, which the viewer CI job's environment cannot.
- **`bench_compare` exited 0 on a speed verdict it had not judged.**
  `compare_speed.py`'s per-row check printed a CPU lane's decode `slower, NOT
  judged` when the new run's own requests ran over 0.3 other cores, or
  `faster, NOT judged` against a loaded baseline, and when neither start shut
  the load gate the pairing still exited 0, "no regression detected". Such a
  decode verdict is now withheld through the pairing's gate (`WITHHELD for
  load: … decode tok/s (its requests' load)`), so the run exits 4 unless
  `--allow-load-difference`: the tracked GenieX v0.6.1 → v0.7.0 CPU speed
  pair (+9.2 %, `faster, NOT judged`) now does. A flat rate against a loaded
  baseline is `unchanged, NOT judged` too: a busy baseline understates the old
  rate and hides a real drop as well as it fakes a gain. A slower new run
  against a loaded baseline is still judged — the real drop is only larger.
- **`bench_compare` read a changed lane set as a runtime slowdown.** When two
  `lanes` reports ran different sets of lanes, every tok/s was judged anyway:
  a dropped lane read as the aggregate `*** SLOWER ***`, and an added one as
  the surviving lane slowing (NPU 22.9 → 8.8 tok/s beside the CPU lane). No
  tok/s is judged across a changed lane set now (`NOT judged: the lane set
  changed`) -- neither a regression nor a load withholding, so exit 4 keeps
  one meaning -- and a lanes pair with nothing else like-for-like is
  `NOTHING COMPARED` (exit 3), not "no regression detected". The
  `upgrade_check` MANIFEST legend now reads its exit-4 reasons from
  `compare_verdict`, so it names the per-request case too.
- **`bench_sweep` measured a backend's own URL when the candidate overrode
  it.** A candidates entry naming a `backend` and a `base_url` was gated at
  the override, and then every tool got `--backend` alone and measured the
  registry's URL. Both flags are passed now: the URL wins, and the backend's
  entry still supplies headers and keys. With `--baseline`, `_sweep.json`
  records `conditions_differ` (`bench_compare` exit 4) beside `regressed`.
- **`bench_sweep` never passed `--repeats` to `bench_agent`** (the P7.4
  review): a sweep asked for three draws measured the agent once.
  `bench_tools`, `bench_chat` and `bench_agent` now share one argv builder,
  and `--repeats` below 1 is refused before anything runs (bench_agent
  rejects it; bench_coding, bench_tools and bench_chat would measure nothing).
- **`bench_coding` recorded a wrong non-Python reply as CUT.**
  `looks_truncated()` checked an unclosed final fence with Python's
  `compile()` for every language, and no PowerShell, bash, CMake or Dockerfile
  answer parses as Python. So a wrong reply that stopped on its own
  (`finish_reason: stop`) and forgot its closing fence was left out of the
  rate, the interval and the rank as unmeasured, instead of counted FAIL. The
  probe is now Python-only. For other languages the finish reason, the token
  cap and whether the fence is closed decide. Python grading is unchanged.
  Older reports cannot be re-graded: rows store neither the finish reason nor
  the raw reply.
- **`upgrade_check` recorded no model files for any lane.** It called
  `runtime_info(base_url)` without the lane's model, before and after its
  steps. A GenieX runtime therefore named no `model_files`, and weights
  re-pulled under the same id mid-check read as the same lane. Both probes now
  pass the lane's `backends.json` model, and a lane whose
  `provenance.model_files_notes()` reports a change during the check (`MODEL
  FILES CHANGED behind …`, an edited `genie_config.json` or HTP extensions
  file) fails the check.
- `hostload.LaneProcess` reported a listener whose pid is hidden (another
  user's process) as "no local process listens on port N". It now says the
  pid is hidden and records `listens_here`, so a lane inside WSL is never
  attributed to a Windows process on the same port.
- **`bench_coding`'s `thinking_char_share` read a reply cut off inside
  `<think>` as 0 % thinking.** It followed only a closed `</think>`; it now
  uses the speed runner's rule (`answers.split_answer`: an unclosed `<think>`
  is all thinking). Found on Qwen3-8B W4A16 on the NPU lane, CUT on every
  coding task with think=0 %.
- **A suspect case's seconds leave every wall statistic** (roadmap P1.3's
  known gap). `mark_suspect_cases()` never recomputed `wall_measured_s`, the
  field `bench_compare`'s timing verdict prefers, so after a case the control
  also fails was excluded, the full wall was divided by the reduced attempt
  count: 26 s over 2 kept attempts read 13 s each, where the kept rows say
  3 s. `median_wall_s` was also only redone when `total_wall_s` was present.
  Now `total_wall_s`, `wall_measured_s` and `avg`/`median`/`stdev_wall_s` are
  recomputed over the kept rows. `unmeasured_wall_s` is left alone on
  purpose: it goes with the errored and truncated counts, which are not
  recounted either, and no verdict reads it.
- **`--prompt-variants` inflated `effective_n`**: it counted each `(case,
  variant)` pair, or each attempt, as its own observation. A case's phrasings
  are now one observation per round, observed through the prompt as written,
  and this still holds after a control's suspect cases are removed
  (`mark_suspect_cases` re-derives it through `bench_variants.variant_spread`).
- **`bench_agent` refused a `conftest.py` or `pytest.ini` added beside the
  protected tests but accepted a new `pyproject.toml`, `.pytest.ini` or
  `setup.cfg`.** Any of them could deselect `fix_failing_test`'s red test
  through `addopts`, and the run scored a PASS. All six pytest config files
  are override files now, and `--self-test` has a `pytest config added` cheat
  row.
- **`tool_sha256` missed two graders and depended on the checkout path.**
  `bench_coding`'s now covers `bench_tasks.py` (the extended and language
  sets) and `bench_tools`' covers `geniex_toolcall_shim.py` under
  `--accept-text-json`; before, an edit to either moved scores with no
  BENCHMARK SOURCE CHANGED. Files are ordered by name, so the same source no
  longer hashes differently depending on where the checkout lives.
- **The benchmark viewer page never compiled.** `import frontend.frontend`
  passed, but building the page raised five errors in turn: a foreach over an
  `Any`-typed var, a Python `if` on a Var, a table cell passed ten arguments,
  `.length()` on an untyped chart item, and `card()` passed a `width=` it did
  not accept.
- **The viewer never found its manifest when started as documented** (`cd
  frontend; reflex run`): relative paths were read from `frontend/`. They are
  now read from the repository root.
- **The viewer's Hardware card showed a contract report's provenance** ("?
  cores / ? threads", "? GB") whenever that report sorted before a speed run.
- **Two GenieX v0.7.0 (and v0.6.1) defects the lab had read as properties of
  the models.** `temperature: 0` is treated as "unset" on both lanes and the
  default sampler runs (`top_k: 1` gives greedy decoding; `temperature: 0.01`
  is honoured as a low temperature); and an
  identical request sent twice in a row takes a cache path that changes the
  reply — the llama.cpp lane prefills 0 tokens and samples the first token
  from the previous reply's logits, the QAIRT lane reuses part of the dialog.
  Every `--repeats` attempt after the first, the determinism probe and the
  contract's T=0 and seed checks measured that path; the QAIRT lane's
  "order dependence" was this. `bench_tools` and `bench_coding` now send a
  throwaway request between repeats of one case (`client.spacer`, recorded as
  `config.repeat_spacer`), and the probes are spaced. Live probes and their
  output are in the run directory's `v070r2-probes/`.
- **Thinking share and "time to a finished answer" were computed over cut-off
  replies**: an unclosed `<think>` scored 0 %, the summary averaged only the
  rows that closed it, and time to the token cap was the ranking metric. On
  the v0.7.0 CPU lane that printed 86 % where the run was ~95 %, and 12.5 s "to
  a finished answer" for a run in which 6 of 9 replies never left `<think>`.
- **Net energy against one 5-second idle baseline.** Two NPU runs 15 minutes
  apart read 1.26 and 1.84 W, which turned a +21 % gross difference into a
  published "+70 %". The baseline is now taken before and after the requests,
  rows are netted against the mean, and a drift over 0.2 W is reported.
- **Per-request energy edge cases**: the EMI energy and timestamp counters are
  read in one PDH collection (two queries could pair a new stamp with the
  previous second's energy), a counter that went backwards or stood still is
  not a sample, `--idle-seconds 0` no longer divides by zero, and a lane
  process that exits reads as unknown rather than 0 CPU-seconds.
- **`lanes` summed per-lane rates over unequal windows** (published 0.65×/0.66×
  for NPU+CPU; 0.54×/0.56× delivered). The report's aggregate `tok_per_sec` is
  now delivered throughput (the sum stays as `summed_tok_per_sec`, and
  `bench_compare` compares sums when one side is an older report); it sends a
  fresh prompt per phase (the "together" request was a cache hit) and counts
  thinking tokens.
- **Contract answers on insufficient evidence**: an empty `/v1/completions`
  reply was "stop honoured", any 5xx mentioning "context" was a clean
  overflow, a 0.4 s cold prefill decided the cache rows, and thinking in
  `reasoning_content` was "no `<think>`". The first three now answer
  `inconclusive` or `no`; thinking in `reasoning_content`/`reasoning` (or
  counted in `reasoning_tokens`) answers `yes`. `contract --base-url` detected
  the model on the module default URL, not the lane it probed.
  `power_mode_understood` asks whether the value is *validated*, times the
  reload it causes and ends with a plain request so the lane is left as
  launched.
- **`effective_n` counted agreeing repeats as independent trials.** When every
  repeat agrees on pass/fail the case is the unit, whatever the text did.
- **`tool_sha256` depended on line endings** (a Windows and a WSL checkout of
  one commit disagreed); it is normalised for every tool. The speed runner
  also takes it at the start and names a mid-run change; since the run-start
  record under **Added**, every other tool does too.
- **Energy was recorded for remote lanes**, from this host's rails; the meter
  now runs only when the lane's process is local. A counter that went
  backwards restarts the curve instead of unmetering the rest of the run, and
  a single idle baseline reports `net_reliable: null`, not `true`.
- **`mark_suspect_cases` and the viewer undid the counting rule**: excluding a
  control's suspect cases reset `effective_n` to attempts for a lane whose
  repeats agree, and the viewer rounded `passed × n / total` into a count;
  both now use the cases and `effective_k`.
- **cp1252 crashes on Windows**: a redirected `contract --diff` or
  `bench_compare` died on `→` with exit 1 — their "changed"/"REGRESSION"
  code. Every CLI now writes UTF-8.
- **`bench_tools --turn-growth` dropped `--tools` and `--context-tokens`**, so an
  opencode-preamble turn-growth run measured the eight default tools.
- **`bench_sweep` put the repository's parent on `PYTHONPATH`** for the tools
  it runs.
- **The determinism probe measured the wrong thing.** It sent two identical
  requests back to back, and on GenieX an identical follow-up takes a cache
  path that changes the reply (above): two open-ended T=0 requests to the
  v0.6.1 QAIRT lane came back different, while the old 8-token "ready" reply
  happened to survive it. It now asks for 48 open-ended tokens with an
  unrelated request between the draws. Spaced, the QAIRT lane is reproducible
  — its bundle samples from a fixed seed, re-seeded per request — and the
  probe records it deterministic, so `bench_compare`'s strict per-case mode
  applies there; the llama.cpp lanes, which sample at T=0 ("unset"), record
  not deterministic.
- **`cpu_percent` never saw the request.** It averaged a sample taken before
  the request and one taken after it; a CPU lane pinning 7.5 of 8 cores read
  as idle. It is now integrated over the request wherever the lane shares the
  harness's host (`cpu_percent_method` says which).
- **`orchestrant-bench speed` no longer guesses a model from a listing.**
  GenieX answers `/v1/models` with its whole local cache, so `--base-url`
  alone benchmarked — and made the lane load — whichever cached model sorted
  first. Several listed ids are now a refusal that names them.
- **Windows hosts: ~33 s of dead time per prompt, ~40 s per report, and a
  paid host probed on every run.** A refused localhost connect costs 2–4 s on
  Windows; the sampler asked four Glances URLs twice per prompt and
  `busy_lanes()` asked every registry entry in turn — including the one marked
  `probe: false`, whose discovery request costs money. A failed Glances is now
  asked once per run, the lane probe is parallel and honours `probe: false`,
  and `System Idle Process` (pid 0) no longer ranks as the busiest process.
- **The Linux static-analysis gate could never start, so it graded nothing.**
  Every Linux lane run from 2026-09-12 to 2026-09-15 ended
  `static analysis (orchestrant) FAILED (6 of 6)` with six identical
  `error: Failed to spawn: codespell` / `bandit` / `vulture` / `ruff` /
  `ty` lines — not one finding, on either arch. The 231-package
  `uv sync` landed correctly in `.venv_static_analysis`, because
  `uv_sync_project` reaches it through `_CURRENT_VENV_PATH`; the tools then
  looked somewhere else. `uv_venv_create` deliberately does not activate, and
  this wrapper clears `VIRTUAL_ENV` to keep the sync off the image's
  root-owned `/opt/venv`, so the driver's `uv run --active` had no active
  environment, fell back to the project default `.venv`, created it, installed
  the 28 base dependencies and found none of the analysers — they are declared
  in the `test` EXTRA, which that fallback sync does not install. It could only
  ever pass on a box where `.venv_static_analysis` already existed, since
  `uv_venv_ensure` activates on its reuse branch; on clean CI it could not.
  `scripts/linux/ci_static_analysis.sh` now exports `UV_PROJECT_ENVIRONMENT`
  (the driver's own `VENV_DIR`, computed by mirroring `detect_workspace`) and
  `UV_NO_SYNC=1` — the second is not optional, because `uv run` would
  otherwise re-sync that environment with the DEFAULT extras and uninstall the
  tools it is about to spawn. All six analysers now read this tree. They are
  not silent about it: ruff check and ruff format are clean, and codespell,
  bandit (52 findings — 43 low, 9 medium, 0 high), vulture and ty report real
  ones. Triaging those is a suppression-policy decision and is deliberately
  left open rather than excluded away.
- **The `pytest` console script can collect `tests/unit/frontend` again.**
  `tests/unit/` and `tests/unit/frontend/` are packages but `tests/` is not, so
  under pytest's default prepend import mode the basedir of
  `tests/unit/frontend/test_benchmark_data.py` was `tests/` itself: the repo
  root never reached `sys.path`, and its `from frontend.frontend import
  benchmark_data` raised `ModuleNotFoundError: No module named 'frontend'`.
  That is the two-error collection failure that failed the Windows lane's
  Python 3.13 test step, and it would have failed the Linux lane's too as soon
  as the static-analysis step above stopped aborting the job before the tests
  ran. `python -m pytest` hid it by putting the CWD on `sys.path` regardless —
  which is why `benchmarks.yml` never saw it and the CI drivers, which call
  `uv_run pytest`, always did. Fixed with `pythonpath = ["."]` in
  `[tool.pytest.ini_options]` (and `minversion` raised to the 7.0 that option
  needs, so a pytest 6 cannot ignore it silently). An `__init__.py` in `tests/`
  fixes the same import and is the wrong fix: it renames these modules to
  `tests.unit.*`, which collides with `benchmarks/tests/` — also a package,
  also imported as `tests` — in the single session `benchmarks.yml` runs over
  both trees. Measured rather than assumed: that swap turns the green
  benchmarks job into `ModuleNotFoundError: No module named 'tests.unit'`.
- **CI grades the tree as committed.** The lanes ran `ruff check --fix` and a
  bare `ruff format`, which repair the checkout CI is about to delete: every
  auto-fixable finding was invisible, and formatting could never fail. Both now
  run `ruff check --no-fix` and `ruff format --check --diff`.
- **Real type and correctness findings the silent gate had been hiding.**
  `orchestrant/monitoring/gpu.py` called eleven `pynvml` attributes through a
  `module | None` that the `PYNVML_AVAILABLE` bool never narrowed;
  `pipeline/capture/gstreamer.py` read `.stdout` off a `Popen | None` and
  called `.readinto` behind a `hasattr` that narrows nothing;
  `smoke/checks.py` called `.tolist()` on the non-tensor arms of
  `InferenceSession.run`'s return union; `streaming/app.py` cached its Flask
  app on a function attribute. Several of these were "handled" by
  `# type: ignore[...]` comments in mypy syntax, which `ty` does not read.
- **The viewer `render()` API takes its nine telemetry arguments by keyword.**
  They were positional-or-keyword (ruff `PLR0917`); every call site already
  passed them by keyword except one internal `wx.CallAfter`.

### Security
- `orchestrant/pipeline/capture/gstreamer.py` carries explicit, justified
  `# nosec B404`/`B603` markers on the gst-launch spawn instead of relying on
  bandit's result being discarded. Bandit is now part of the gate, so a NEW
  finding fails CI.


---

## [0.0.28] - 2026-09-06

### Changed
- **Project renamed `Orchestr-ANT-ion` → `OrchestrANT`.** The old name spliced
  `ANT` into "orchestration" with hyphens; every other repo in the family
  (`ANThology`, `OxidANT`, `AccelerANTgine`, `OmniAccelerANT`) capitalises an
  `ANT` the base word already contains, with no separators and no
  `Kataglyphis-` prefix. What moved:
  - distribution `Orchestr-ANT-ion` → `OrchestrANT`
  - import package `orchestr_ant_ion` → `orchestrant`, so
    `from orchestr_ant_ion.pipeline import X` becomes
    `from orchestrant.pipeline import X`
  - console script `orchestr-ant-ion-smoke` → `orchestrant-smoke`
  - repository `Kataglyphis/Kataglyphis-Orchestr-ANT-ion` →
    `Kataglyphis/OrchestrANT`

---

## [0.0.27] - 2026-07-14

### Added
- **IREE** (iree.dev) is now a declared dependency of the `ml-ai*` extras:
  `iree-base-compiler` + `iree-base-runtime` (guarded `platform_machine !=
  'riscv64'`). PyPI ships `cp312-abi3` wheels for x86_64/aarch64 that install on
  Python 3.14, so `iree.compiler` + `iree.runtime` are now actually present for
  the existing `check_iree` smoke to exercise (MLIR compile + local-task run,
  `abs(-5)=5`). On riscv64 there is no PyPI wheel — ANTfrastructure source-builds
  the runtime wheel into `/opt/wheels` (compiler stays absent there, so
  `check_iree` degrades to optional-fail, non-gating). Kept in sync with
  ANTfrastructure `IREE_VERSION` (v3.11.0).

---

## [0.0.26] - 2026-07-14

### Added
- Wheel smoke: `check_opencv` now round-trips **JPEG** (`.jpg`) alongside PNG —
  JPEG is the app's live MJPEG streaming codec, so it is exercised directly
  rather than assumed from the PNG result.
- Wheel smoke: `check_onnxruntime` asserts `CPUExecutionProvider` is in
  `get_available_providers()` (catches an execution provider silently dropped
  from the on-target build).
- Wheel smoke: new optional checks `check_opencv_dnn` (cv2.dnn module +
  protobuf link via `blobFromImage`), `check_opencv_codecs` (TIFF/WEBP/OpenEXR
  round-trip; surfaces per-arch codec drops), and `check_opencv_freetype`
  (cv2.freetype text rendering — validates the source-built freetype on
  riscv64). All three are non-gating (WARN) so a per-arch feature gap is
  visible without failing the smoke.

---

## [0.0.22] - 2026-07-12

### Added
- `orchestr_ant_ion.smoke` — a shipped wheel smoke-test module. Each check does
  real work (torch autograd + a linear forward/backward, torchvision `ops.nms`,
  an embedded ONNX Add inference, an OpenCV encode/decode/cvtColor round-trip,
  Pillow, a torch↔numpy ABI bridge) rather than a bare import, so a mislinked
  compiled extension is caught even when `import` succeeds. Run it with:

      python -m orchestr_ant_ion.smoke        # text report, exit 1 on failure
      python -m orchestr_ant_ion.smoke --json # machine-readable

  Also exposed as the `orchestr-ant-ion-smoke` console script. Container images
  (Kataglyphis-ANTfrastructure) invoke it under emulation to verify the ML stack.
- LiteRT is checked as an **optional** runtime (WARN, not a gate failure) and
  probes both module names (`ai_edge_litert` upstream / `tflite_runtime` custom).

### Changed
- Bumped PyTorch to **2.13.0** and TorchVision to **0.28.0** across every backend
  extra (`pytorch-cpu` / `-cu130` / `-rocm71` / `-custom`, the `torchvision`
  build-deps, and the riscv64 source `git` refs `@v2.13.0` / `@v0.28.0`).
- Regenerated `uv.lock` for the new torch/vision pins.

---

## [0.0.21] - 2026-07-12

### Added
- `pytorch-custom` optional-dependencies extra — a "bring your own wheels" PyTorch
  backend. `torch`/`torchvision` are declared as plain pins with **no** index or git
  source override, so a prebuilt/custom wheelhouse satisfies them directly:

      uv sync --extra pytorch-custom --find-links /path/to/wheels
      # or: export UV_FIND_LINKS=/path/to/wheels && uv sync --extra pytorch-custom

  Ideal for platforms without upstream binaries (e.g. riscv64) or your own optimized
  torch build — zero source builds, and no per-package `--no-install-package` /
  force-reinstall dance. Mutually exclusive with `pytorch-cpu` / `pytorch-cu130` /
  `pytorch-rocm71` (wired into `[tool.uv] conflicts`).

### Changed
- Scoped the resolved lock to the environments whose PyTorch is resolvable from
  public indexes via `[tool.uv] environments` (linux non-riscv64, macOS, Windows).
  riscv64 has no upstream torch wheels, so it now resolves fresh at `uv sync` time
  and picks the custom wheels up from `--find-links`; `uv sync --frozen` falls back
  to a live resolve automatically.
- Regenerated `uv.lock` (resolves 262 packages; verified consistent with
  `uv lock --check`).

---

## [0.0.20] - 2026-07-11

### Added
- Container/runtime-oriented ML dependency extras `ml-ai-webgpu`, `ml-ai-nvidia`,
  and `ml-ai-rocm`, mirroring the ONNX Runtime / PyTorch backend combinations that
  Kataglyphis-ANTfrastructure previously patched into `pyproject.toml` at install
  time. Selecting a backend is now a first-class extra rather than an install-time
  patch.

### Changed
- Regenerated `uv.lock` for the new extras (resolves 261 packages; verified
  consistent with `uv lock --locked`).

---

<!-- Links for diffs -->
[Unreleased]: https://github.com/Kataglyphis/OrchestrANT/compare/v0.0.32...HEAD
[0.0.32]: https://github.com/Kataglyphis/OrchestrANT/releases/tag/v0.0.32
[0.0.31]: https://github.com/Kataglyphis/OrchestrANT/releases/tag/v0.0.31
[0.0.30]: https://github.com/Kataglyphis/OrchestrANT/releases/tag/v0.0.30
[0.0.29]: https://github.com/Kataglyphis/OrchestrANT/releases/tag/v0.0.29
[0.0.28]: https://github.com/Kataglyphis/OrchestrANT/releases/tag/v0.0.28
[0.0.27]: https://github.com/Kataglyphis/OrchestrANT/releases/tag/v0.0.27
