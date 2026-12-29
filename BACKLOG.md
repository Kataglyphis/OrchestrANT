# Backlog

- [ ] **The Python detector still boxes one animal twice** (S, ★★). DEIM-D-FINE-N often gives two rows for one animal. OxidANT
  drops a box since 2026-12-29 when it overlaps a better one of its class by more than half
  ([how it was chosen](https://github.com/Kataglyphis/OxidANT/blob/develop/docs/running.md#one-box-per-object)), and the Rust
  engine here gets that with the next OxidANT pin. The Python path draws every row. Do it after the decode, since ModelANT's
  contract keeps all rows. Done when both paths draw two boxes on ModelANT's `two_cats.png` at score 0.25.

- [ ] **LAI-P3: the rest of the NAS document AI** (L, ★★). Hub language-AI milestone 2. `orchestrant-docs` indexes, searches
  and answers from a tree's text with no network (`docs/source/language-models.md` § The NAS document AI).
  - Open:
    - A run on a real share (only a synthetic tree has run). First record files per second and peak memory on a synthetic
      tree (10,000 small files, a 200 MB text file, a spreadsheet with a 200 MB sheet, a 2,000-page PDF), and decide about
      `iterparse` and a child process from the numbers.
    - OCR and the VLM lane for `needs_ocr` pages, images, tables and layout.
    - Chunked summaries of long documents.
    - Semantic search. The owner chooses only after recall@k and MRR on real German chunks for `bge-m3` and
      `multilingual-e5-large-instruct`, before the re-crawl (`benchmarks/docs/nas-document-ai.md` § 10; no real chunks on
      the build host). It needs a released model with `hidden_states` for hub LAI-O5's `embed`, or an endpoint.
    - Answer quality: none measured; the tiny model proves plumbing.
  - Done: the index commits in batches (200 files or 5 s, each file whole in a savepoint) and `orchestrant-docs index`
    prints a progress line on stderr (2026-11-17); it takes `--max-file-mb` (2026-11-28). Lowering its 256 MiB default
    changes a documented status and is the owner's call.

- **Recorded probe, llguidance on the hub's tiny GenAI model (ai-fleet clause 12).** GenAI 0.17.0 in
  `:latest` (index `7d4d4129`) ACCEPTS the tiny model's byte-level tokenizer: `set_guidance("json_schema", ...)`
  then greedy decoding of `abc` under
  `{"type":"object","properties":{"a":{"type":"string","maxLength":3}},"required":["a"],"additionalProperties":false,"x-guidance":{"whitespace_flexible":false}}`
  yields `{"a":"#$%"}`, ids `[123, 34, 97, 34, 58, 34, 35, 36, 37, 34, 125]`, then end token 256.
  So the schema tests use the tiny model and need no SmolLM2-135M fallback; SmolLM2 accepts the same
  schema too (`{"a":"par"}`). A schema without `maxLength` and with flexible whitespace makes the tiny
  model loop on `\t\n` until the budget, which is why the tests pin the tight one. Seeds 1 to 4 at
  temperature 1.0 give two distinct 24-token sequences on the tiny model (seed 1 differs). On Windows,
  PyPI's GenAI 0.19.0 gives the same text and ids (2026-12-25), and the hub builds its own with llguidance.

- [ ] **Prove the CPU and GPU release inventories on the installers.** The tracked
  `packaging/THIRD-PARTY-NOTICES.txt` carries the GPU labels since 6f37d0d, one per vendor on
  Windows (`windows-x64-directml-amd`, `-nvidia`). Release dry run 41491524238 passed the
  licence jobs of the Windows CPU and both DirectML builds. Left: confirm the original model and
  native license texts in the DEB, AppImage, MSI and MSIX of a real release round, and regenerate
  the notice for that round when an inventory moves. The `inventory-only` workflow input produces
  separately labelled, unverified ZIPs for this without exposing a candidate as an installer.

- [ ] **The NVIDIA packages have not run on a GPU they support** (S, ★★★). The Linux and Windows packages are built and
  passed on the CPU, and hosted runners have no GPU. Done when the hub's `gpu_hand_run.py` files the receipts of
  `linux-nvidia-x64` and `windows-nvidia-x64`: the detections match the CPU's, and the profile shows the provider
  (`docs/source/getting-started.md` § Check a candidate on your GPU). DirectML on an NVIDIA card is unproven too. The
  owner runs this on a card that the images have kernels for; an RTX 2080 is one. A release waits for these receipts
  and the two AMD ones.

- [ ] **AMD's MIGraphX plugin has not run on a card** (S, ★★★). Hub CON231 step 2. Since hub `ffdbcf1c` the ROCm image
  has no in-tree MIGraphX provider, and `--device migraphx` registers AMD's module `libmigraphx-ep.so`
  (`docs/source/getting-started.md` § AMD's MIGraphX plugin). The hosted `gpu-lin` inventory builds an unverified AMD
  candidate of that form and its self-test passes without a card (it accepts AMD's HIP error 100 where `/dev/kfd` is
  missing, hub c9e6e8574; green on ea00cd3), but nothing has run inference with AMD's module: the build host is arm64
  without an AMD GPU and hosted runners have none. Under WSL
  on the RX 9070 XT even a plain HIP copy does not return (hub CON202), so this takes native Linux: the owner runs it
  under Ubuntu on that machine, with the hub's `gpu_hand_run.py RUN_ID linux-amd-x64` on the packages of a new run. Done
  when it files the receipt: the detections match the CPU's, and `orchestrant-smoke --ort-profile migraphx
  --verify-default` counts model operators on `MIGraphX`. What is most likely to stop the first run:
  - Three things read in AMD's source and never observed: the session and the profile say `MIGraphX`, `device_id` is
    the only option needed, and the N-th device offered is HIP device N.
  - The hub's `shared/python/verify_ort_profile.py` expects `MIGraphX` for `--device migraphx` since hub 366b8259,
    and the pin here is past it; no trace from a card has been checked with it.
  - `packaging/THIRD-PARTY-NOTICES.txt` still lists `onnxruntime-migraphx==1.30.0` for `linux-x86_64-amd`; generate
    it again from that round's packages. The hub catalogue's `onnxruntime-ep-amdgpu` texts come from the archives the hub
    pins and were never compared with the image's `${ORT_AMDGPU_EP_ROOT}/licenses`; compare them once.

- [ ] **CUDA still loads by provider name; check it on the hub's new NVIDIA image** (S, ★). Blocked on the hub
  publishing that image, the one whose CUDA provider is ONNX Runtime's plugin build. Owner, 2026-11-12: only AMD
  moves now. The hub's contract (`docs/consumer-image-contract.md` § The CUDA plugin EP) says Python is unchanged
  there: the `onnxruntime-gpu` wheel registers the module on import, and `providers=["CUDAExecutionProvider"]` keeps
  working.
  When the image is out, run the NVIDIA candidate's self-test and `cuda_probe` on it. If the name no longer loads in
  a bundle, CUDA becomes one more row of `PLUGINS` in `orchestrant/yolo/plugin_ep.py` (the name
  `CUDAExecutionProvider`, a root variable, `libonnxruntime_providers_cuda.so`) and takes the path MIGraphX takes.

- [ ] **Stale frames are reported but not yet measured on a camera** (M, ★★). Steps 1 and 2 are done (2026-11-15):
  a `LatestSlot` behind the Flet viewer's frames, and the GStreamer backend counts delivered and dropped
  frames and stamps each one, so `yolo-monitor`'s session summary prints `Frame age at read: p50, p95` and `Dropped
  frames: N of M the camera delivered` (OpenCV: `not counted by this backend`, as it has no reader thread). Left,
  only if the numbers show stale frames: run `yolo-monitor --no-display` for 10 s on a camera no service holds
  (the Pi's belongs to `omni-observant`) with each backend at `--fps 30`; then for OpenCV a reader that calls
  `grab()` while the loop calls `retrieve()` under a lock, for GStreamer the CPU of `gst-launch` against a lower rate
  before any `videorate`. Picamera2 as a backend and one shared frame pump are separate, optional work.

- [ ] **The OpenCV backend never asks for a pixel format** (S, ★★). Seen by one reviewer only, not double-checked.
  `orchestrant/pipeline/capture/opencv.py` opens `VideoCapture(index)` with no API choice and sets size, rate and
  buffer but no `CAP_PROP_FOURCC`. OpenCV is the default backend and the default request is 1920x1080 at 30. Many
  USB cameras give that only as MJPEG and about 5 fps as raw YUYV; whether the monitor then runs at a fraction of the
  rate is not measured (no camera was used). Since 2026-11-14 the open logs the negotiated FOURCC, size and rate and
  names the backend with `getBackendName()`, and `get_info` carries `fourcc`. Next: measure on a real camera that no
  service holds (the Pi's belongs to `omni-observant`): `v4l2-ctl --list-formats-ext -d /dev/videoN`, then
  `yolo-monitor --no-display` for 10 s with and without MJPG. If it shows, ask for MJPG first above 720p
  (`--pixel-format auto|mjpg|raw`) and warn when the measured rate is under half the reported one. Done when a unit
  test with a fake `cv2.VideoCapture` records the FOURCC asked for before the size, and the session summary names the
  FOURCC and the measured camera FPS.

- [ ] **The rest of the lab's copied wire logic** (M, ★★). Every lane reads its stream through `answers.stream_chunks`,
  which a source test holds, and takes the overflow rule from `failures.classify_failure`. Shared flags and one ranking
  table are left out: cosmetic. Left:
  - `bench_coding` took `answers.read_stream` on 2026-12-25 without a live run. Run it on one model server from the last
    commit that has `benchmarks/bench_coding_stream.py` and from the current one, then `bench_compare.py` on the two.
  - Re-record the coding, chat and tools baselines at the next lab session (owner decision): their fingerprints moved.
  - `lanes.stream_once` opens its request itself. Done when it goes through `client.post_json` and a source test holds
    `urlopen` to `client.py`, with a short allow-list (`provenance.py`, `gateway.py`, `openai_api.py`'s `_get_json`).

- [ ] **OxidANT's Rust engine: what is not yet proven** (M, ★★★; owner 2026-11-30). `--engine auto`, the default,
  runs `orchestrant._oxidant` wherever the wheel carries it and Python's ONNX Runtime elsewhere, with
  `engine_fallback` in the self-test. Open:
  - The cp315t legs have never loaded the module (it declares `gil_used = false`; no free-threaded build has run).
  - riscv64 (QEMU, D10) and the Windows arm64 cross wheel build no module and run Python; a native arm64 or
    riscv64 build of it is untried.
  - No real release round has built packages with the notices of the Rust crates yet. Done when `check-package-licenses.sh`
    and `Test-PackageLicenses.ps1` pass on one.
  - The Windows x64 packages carry the module once the hub pin has `BinaryWheelSource`. A green `windows-x64.yml` whose
    self-tests say `"engine": "oxidant"` and `"backend": "ort"` proves it.
  - Linux carries the module because the test sync leaves it in the tree. A cp315t wheel has none where no test leg
    built that one, as in an x64 push or pull request run; a release runs both legs. Done when the Linux lane builds its binary wheels from the checkout, which needs the
    twin of `BinaryWheelSource` in the hub's `ci_packaging.sh`, and the sdist leaves the library out.
  - The GPU devices (`cuda`, `migraphx`, `directml`) have run on no card through the Rust engine; `xnnpack` and
    `dnnl` skip in both images (hub CON319 for Windows, CON191's `libdnnl.so.3` for Linux).
  - Android: the app runs on the emulator ([docs](docs/source/android.md)). Left: a CI lane that builds the APK, once
    `:latest-android` has Python 3.15; ONNX Runtime and a language model on a real phone; a release key; the live camera; and
    the button "Detect on my camera", which does nothing there. The page gives it no action any more; ANThology's Flet
    control has to leave the button out when `on_camera` is unset.
  - `orchestrant-text`, `orchestrant-docs ask` and `yolo-monitor --describe` still run the Python engine. They call
    `prompt_tokens(messages)`, and `--describe` caps the threads; OxidANT's `crates/py_bridge` and `native/` offer
    neither. Done when both do and the three open their engine through `engines.open_text_engine`.
  - Where a chat template opens `<think>` in the prompt, a stream of the Rust engine shows the thinking as answer text.
    OxidANT could start inside the block when the templated prompt ends with the tag.

## Quality queue

The top 5 of `logs/code-quality/queue.md` (`bash scripts/linux/quality-report.sh`), leaving out `doc-dupes-hub.allow`, which the owner keeps in every AGENTS.md; re-sync when it moves.

- [ ] `file-size.allow:16` budget 2794, `benchmarks/bench_coding.py` (allow_budget_total)
- [ ] `file-size.allow:17` budget 2490, `benchmarks/bench_tasks.py` (allow_budget_total)
- [ ] `file-size.allow:18` budget 1746, `benchmarks/bench_tools.py` (allow_budget_total)
- [ ] `file-size.allow:15` budget 1444, `benchmarks/bench_agent.py` (allow_budget_total)
- [ ] `file-size.allow:19` budget 1207, `benchmarks/tests/test_bench_agent.py` (allow_budget_total)
