# Overview

## Four things in one repository

They stay together, with no split and no code moving between them:

- **The package.** AI workload orchestration: camera pipelines, YOLO
  monitoring, and system/GPU metrics.
- **The family's LLM benchmark lab.** [`benchmarks/`](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/README.md) plus
  the `orchestrant.benchmark` runner behind `orchestrant-bench`: the suite the
  rest of the family points at when it asks which model to run. The serving stack it
  measures is ANTfrastructure's
  [`linux/llm-stack/`](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/linux/llm-stack/README.md).
- **The template.** What the repository description advertises, *"Lets
  bootstrap your Python AI project"*: the `uv`/`ruff`/`ty` setup, the Cython
  wheel build, the Sphinx docs and the ANTfrastructure CI wiring are meant to be
  copied into a new project.
- **The Flet viewer.** `frontend/`, which reads the lab's result manifest
  directly.

## The package

The distribution is `OrchestrANT`; the importable package is `orchestrant`. The history
behind each part is in [CHANGELOG.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/CHANGELOG.md).

| Subpackage | What lives there |
| --- | --- |
| `orchestrant.pipeline` | The camera pipeline building blocks: capture (OpenCV, GStreamer), tracking, metrics, monitoring, UI |
| `orchestrant.yolo` | The YOLO monitor — pre/post-processing, drawing, the CLI behind `yolo-monitor` |
| `orchestrant.monitoring` | CPU, memory and GPU snapshots through one `GPUProbe` (NVIDIA via NVML, AMD via ADL on Windows / amdgpu sysfs on Linux, no `pyadl` needed) and plotting — see [monitoring.md](monitoring.md) |
| `orchestrant.smoke` | Wheel smoke test: every compiled dependency (torch, torchvision, ONNX Runtime, OpenCV, IREE, LiteRT, …) does real work, not a bare import |
| `orchestrant.benchmark` | The LLM endpoint runner: throughput, time-to-first-token, decode rate and a verifiable-answer correctness probe against any OpenAI-compatible endpoint, with the host GPU recorded in every result — see [benchmark.rst](benchmark.rst) |
| `orchestrant.genai` | Language models on the chain's ONNX Runtime GenAI: in process, `orchestrant-chat`, `orchestrant-text`, and the OpenAI-compatible `orchestrant-serve` — see [language-models.md](language-models.md) |
| `orchestrant.documents` | `orchestrant-docs`: text from documents without a model, a local index, answers through GenAI — see [language-models.md](language-models.md#the-nas-document-ai) |

Console scripts (`pyproject.toml` `[project.scripts]`): `orchestrant` and its older name `yolo-monitor`,
`orchestrant-smoke`, `orchestrant-bench`, `orchestrant-chat`, `orchestrant-serve`,
`orchestrant-text` and `orchestrant-docs`.

## yolo-monitor

`yolo-monitor` is the older name of the app `orchestrant`. CI still calls it.
It needs no working directory of its own:

- **Model.** Without `--model`, it takes the first of these that exists:
  1. `$ORCHESTRANT_MODEL`
  2. the install's `share/orchestrant/models/` (`$ORCHESTRANT_DATA_DIR`, or
     beside the interpreter of a packaged install)
  3. `resources/models/` in the working directory
  4. `resources/models/` in the checkout of an editable install

  A checkout has none until the fetcher runs ([The model](#the-model)).
- **Logs.** A packaged install writes them to `%LOCALAPPDATA%\OrchestrANT\logs`
  or `$XDG_STATE_HOME/orchestrant/logs`; `$ORCHESTRANT_LOG_DIR` overrides.
  Anything else writes to `logs/`.
- **Engine.** `--engine auto` (the default) runs OxidANT's Rust detector wherever this build
  carries `orchestrant._oxidant`, and Python's ONNX Runtime elsewhere (the Windows arm64 cross
  wheel, riscv64, an sdist). The monitor's start log then says why, and `--self-test` reports it as
  `engine_fallback`. `--engine python` or `oxidant` forces one. The devices `xnnpack`, `dnnl` and `tract` need oxidant; there `--device auto`
  tries ONNX Runtime, then falls back to tract.
- **Execution provider (`--engine python`).** `--device auto` prefers CUDA, AMD MIGraphX, DirectML, then CPU.
  If a GPU provider cannot initialize, auto mode tries the next provider before CPU.
  Use `--device cpu` to force CPU, or `--device cuda`, `migraphx` or `directml` to require
  that provider. An explicit GPU request fails if the provider cannot initialize; `--gpu`
  chooses the device index. ONNX Runtime may still place unsupported operators on CPU.
  MIGraphX is AMD's plugin module `libmigraphx-ep.so` on Linux, not a provider built into ONNX
  Runtime. `auto` tries it only where that file is on disk, and it has not run on a card yet:
  [getting-started.md](getting-started.md#amds-migraphx-plugin).
- **Threads.** `--threads N` sets ONNX Runtime's intra-op thread count; without it,
  `--config <file.toml>` can set it as `[onnxruntime] intra_op_threads = N`. The default is
  the CPUs this process may use but one, at most 8, because ORT's own count ignores the affinity mask
  and is slower on this small model. The CPUs it may use are the affinity mask capped by the smallest
  cgroup v2 `cpu.max` quota from its own cgroup up to the root (the hub's
  `third_party/ANTfrastructure/shared/python/usable_cpus.py`); the describe engine's text rule counts the same CPUs. `0` keeps ORT's choice; a negative or non-integer value is
  refused before any session is created. `quality-report.sh --perf-host` measures both.
- **`yolo-monitor --self-test`** loads the model, runs one inference on a blank
  frame and prints a JSON report with the runtime's available providers and the
  session's active providers. Session activation alone does not prove that an
  operator ran on a GPU; check an inference profile for that. It needs no camera or display, and it is the
  install check for packaged builds. In a package it fails when the Rust module is missing or does not
  load ([development.md](development.md#packages-and-their-texts)).
- **UI.** `--ui auto` (the default) opens the Flet viewer where Flet is installed. That is the `frontend` or
  `app` extra, and the packages for Linux and Windows x64, which carry its desktop client. Elsewhere it
  opens OpenCV's window, as in the Windows arm64 package. `--web` serves the Flet viewer to browsers
  instead (`--host`, `--port`, default `127.0.0.1:8550`); `--ui opencv` forces the
  OpenCV window. From a checkout the first window downloads Flet's desktop client into `~/.flet`. On
  Linux it needs `libsecret-1-0`, `libegl1` and `libgles2`; without them the monitor says so and
  exits. The `.deb` installs the last two and carries the first.
- **A lost camera ends the run.** Failed reads are retried for 5 s, then the monitor
  exits 1; so does an error inside the detection loop. With `--backend gstreamer` the
  message names gst-launch's exit code and the end of what it wrote to stderr.
- **`--backend gstreamer` asks the platform's own sources, and nothing in their place.**
  Windows: `mfvideosrc`, `ksvideosrc`, `dshowvideosrc`. Linux: `v4l2src device=/dev/video<N>`
  for `--camera N`, then `libcamerasrc` where this GStreamer has it. macOS:
  `avfvideosrc` (not run on a Mac). When none of them delivers, the monitor ends with
  `Failed to open camera`: it neither falls back to OpenCV nor takes `autovideosrc`, whose
  answer without a camera is a test picture.
- **Frame Budget Used** is the inference time against the frame period of the rate the
  camera reports (the loop's own rate where the driver names none). Over 100 % means
  frames are dropped.

## The model

`yolo-monitor`'s default model is **DEIM-D-FINE-N**, a COCO detector (80
classes) under **Apache-2.0**, exported to ONNX and released by
[ModelANT](https://github.com/Kataglyphis/ModelANT). It is fetched, never
tracked: `resources/models/models.lock` names the `.onnx`, its `LICENSE` and its
`NOTICE` with their URLs and SHA-256, and

```bash
python third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py --lock resources/models/models.lock
```

puts them beside the lock, checking each checksum ([its options](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/data-repositories.md#the-hubs-fetcher)).
Downloads are kept by checksum in `$KATAGLYPHIS_MODEL_CACHE`, else `~/.cache/kataglyphis-models`
(shared with OxidANT's `fetch-models.sh`) or, on Windows,
`%LOCALAPPDATA%\kataglyphis-models`. The packages ship all three files in
`share/orchestrant/models/`, because Apache-2.0 asks for the NOTICE to travel
with the model. The files, their shapes, and why it replaced Ultralytics YOLO26:
[`resources/models/README.md`](https://github.com/Kataglyphis/OrchestrANT/blob/develop/resources/models/README.md).

The model's metadata asks for a plain resize to 640x640 (`kataglyphis.preprocess=stretch`),
which `yolo-monitor` follows; any other model passed with `--model` (a YOLO export of your
own, say) keeps the letterbox.

The metadata also names the output layout (`kataglyphis.output=xyxy_score_class`). `yolo-monitor`
reads the name once, when it opens the model, and decodes every frame by column position, never
by looking at the values:

| `kataglyphis.output` | The output | Overlap suppression |
| --- | --- | --- |
| `xyxy_score_class` | `[1, rows, 6]`: x1, y1, x2, y2, score, class | none: one row is one object |
| `cxcywh_objectness_scores` | `[1, rows, 5 + classes]`: cx, cy, w, h, objectness, a score per class | 0.45 IoU within a class |
| `cxcywh_scores_by_anchor` | `[1, 4 + classes, anchors]`: per column cx, cy, w, h, a score per class | 0.45 IoU within a class |

Boxes are in input pixels. These are the three names AccelerANTgine's detector takes. Any other
value is an error that names it, at the start and in `--self-test`; an output too small for its
named layout is an error too. A model without the key is decoded as before: the layout is guessed
from each frame's shapes and values, and the log says so once at start.

The resize and the letterbox both follow ModelANT's `inference-v1` contract: nearest-pixel
sampling (`nearest_floor`), and a letterbox whose content size rounds half up, with the pad split
as `(input - content) // 2`.
`tests/unit/detector/` replays its four cases against `preprocess()`, its nine decode cases
against `postprocess()` (the five rules for end-to-end rows: a finite score at least the threshold,
a class inside the range, finite corners in order, no overlap suppression, boxes cut to the frame).
The detector then drops a box that shares more than half with a better one of its class, as OxidANT
does. The suite checks `two_cats.jpg`
against `tests/unit/detector/two_cats_golden.json` with the hub's `compare_detector_parity.py`
(same count, IoU at least 0.90, score within 0.05), on the CPU provider. Both inputs come from
ModelANT at one commit, pinned with their SHA-256 in `scripts/linux/ai-regression.lock`; the
model comes from `models.lock`. The Linux test legs set `ORCHESTRANT_REQUIRE_MODEL=1` in
`scripts/linux/ci_tests.sh`, so a failed fetch or a missing ORT or OpenCV fails a GIL leg off
riscv64 instead of skipping. Re-record the golden after a deliberate model or preprocessing
change with `python scripts/linux/ai_regression_run.py detector --model <onnx> --fixture
<two_cats.jpg> --out <dir>` and copy `detection-1.json`.

## Extras

The heavy dependencies are extras, chosen at install time:

- `app` — exactly what `yolo-monitor` imports beyond the core (numpy, OpenCV,
  ONNX Runtime); the packaged app's lean set, so it excludes every `ml-ai*`
  extra, which brings its own OpenCV and ONNX Runtime
- `pytorch-cpu` / `pytorch-cu134` / `pytorch-rocm10` / `pytorch-custom` — one
  torch backend, mutually exclusive (`pytorch-custom` takes your own wheelhouse
  via `--find-links`)
- `ml-ai` / `ml-ai-webgpu` / `ml-ai-nvidia` / `ml-ai-rocm` — ONNX Runtime for
  that backend plus OpenCV, scikit-learn, mlflow, optuna, IREE and LiteRT
- `gpu` / `gpu-nvidia` / `gpu-directml` / `gpu-rocm` — the GPU execution
  provider and the vendor's monitoring library
- `frontend` — Flet, for the YOLO viewer (window and `--web`) and the benchmark viewer
- `backend` — psycopg, the PostgreSQL driver; no module imports it yet
- `test`, `docs`, `packaging`

## Repository layout

| Path | What lives there |
| --- | --- |
| `orchestrant/yolo/` | `yolo-monitor`: `monitor.py` the entry point, `cli.py` its flags, `startup.py` the model, camera and viewer, `loop.py` the detection loop, `self_test.py` the install check, `orchestrant/yolo/core/detector.py` the one wiring of preprocess, run and decode |
| `orchestrant/benchmark/` | The LLM endpoint runner behind `orchestrant-bench` |
| `orchestrant/genai/`, `orchestrant/documents/` | The GenAI engine behind `orchestrant-chat`, `-serve` and `-text`; `orchestrant-docs` |
| `orchestrant/engines.py` | What `--engine auto` means in this build, from `find_spec` alone, and the text engine it opens. The CLI imports it, and suites that fake numpy import the CLI |
| `orchestrant/oxidant.py` | `RustDetector` behind the monitor's `Detector`, `RustGenaiEngine` behind `GenaiEngine`. `--engine auto`, the default of `yolo-monitor`, `orchestrant-chat` and `orchestrant-serve`, is oxidant where the build carries the module, else python; the monitor's self-test gives the reason as `engine_fallback`. The two text commands also take python where the chain's GenAI is missing, and say so on stderr |
| `native/` | `orchestrant._oxidant`, the PyO3 module over OxidANT's `kataglyphis_py_bridge`, with its own `Cargo.lock`. Wheels build it when the submodule and cargo exist, except the arm64 cross wheel (`setup.py`). An editable sync builds it only with `ORCHESTRANT_OXIDANT=1`, which `ci_tests.sh` sets with `ORCHESTRANT_REQUIRE_OXIDANT=1` (off riscv64); `0` skips it |
| `tests/` | `unit/` |
| `benchmarks/` | The LLM benchmark lab: `bench_*.py`, `nas_census.py`, prompts, tracked results, `docs/` ([README](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/README.md)) |
| `frontend/` | The Flet benchmark viewer (the `frontend` extra): `python -m frontend.frontend [--web]` from the root |
| `bench/` | The hot-path timings, not the lab |
| `examples/` | Example scripts, run as [getting started § Demos](getting-started.md#demos) shows |
| `scripts/linux/` | The hub wrappers ([ci.md § The wrappers](ci.md#the-wrappers)), and this repo's `ai-regression.sh`, `perf-host.sh`, `check-package-licenses.sh`, `profile-gpu-candidate.sh`, `pre-push-checks.sh` and `quality-report.sh` |
| `scripts/windows/` | `python-ci.psd1` (read by the hub's Windows driver), `Build-WindowsArm64.ps1`, `Stage-Arm64Tests.ps1`, the DirectML candidate scripts, `Invoke-Lint.ps1` and `Initialize-HubScript.ps1`, the dot-sourced prologue (callers set `$ErrorActionPreference = 'Stop'` first) |
| `build_support/kataglyphis_wheel.py` | The hub's manifest-checked Cython wheel build; `MANIFEST.in` keeps it in the sdist, so an isolated source build needs no submodule |
| `resources/models/` | `models.lock` (ModelANT's DEIM-D-FINE-N with its LICENSE and NOTICE) and `llm.lock` (SmolLM2-135M), by SHA-256 and URL |
| `*.allow` | The ratchets' freeze files. `doc-dupes-hub.allow` lists the passages a page must share with a hub page |
| `third_party/OxidANT` | The Rust engine; its `crates/py_bridge` holds OmniAccelerANT's devices and tasks as plain Rust |
| `third_party/ANThology` | The Flutter widgets that each package build puts into the Flet client |
| `third_party/Kataglyphis` | The owner's profile for [the window](window.md) |

## References

* [yolov12](https://github.com/sunsmarterjie/yolov12)
* [DEIM](https://github.com/ShihuaHuang95/DEIM) and [D-FINE](https://github.com/Peterande/D-FINE), the default model's upstream
