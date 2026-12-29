# OrchestrANT 0.1.0: the earlier changes

The first half of the work on 0.1.0, moved out of [CHANGELOG.md](../CHANGELOG.md) because GitHub limits the length of a
release's text.

## Security (2026-12-01)
- The README shows the newest release in its Release row, by the
  [family's versioning rule](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/versioning.md).
- Close Dependabot #147-#151: oauthlib 4.0.1, opentelemetry-api/-sdk 1.45.2, soupsieve 4.1.3. soupsieve 3.0.2+ needs
  Python 3.11.5, so `requires-python` rises to `>=3.12` (owner 2026-12-01); the lanes test only the hub's pinned 3.15,
  and the lock drops its 3.11-only forks (numpy, scipy, networkx, sphinx). No shipped package changes, so the notice stays.

## Changed (2026-11-27, fewer Ruff findings behind the frozen benchmark codes: ANTfrastructure #364)

- `orchestrant/benchmark/answers.py` is fully annotated and raises each error through a named message, and
  `thinking_share` takes `cut` by keyword only; its two positional callers pass `cut=`. No message or result changes;
  the `bench.stream-error-line-unchecked` recipe finds the new text and still fails its test.
- The four `test_stream_lines_contract.py` tests carry docstrings, `test_lab_import_without_rlimits.py` is annotated
  and reads its path through `pathlib`, and `sandbox.py`'s import block is sorted.
- `ruff_hidden_by_frozen_codes` falls from 14428 to 14335; the 2026-11-16 record was 14394.

## Fixed (2026-11-24, the docs match the tree again)

- The docs drop what the tree no longer has: `streaming/` and its stream page, the FastAPI cap, a pin that blocks
  the GPU workflows, a notice without DirectML labels, `.c` files in a fresh checkout and a count of eight lint gates.
- They name `genai/`, `documents/`, the seven console scripts, `llm.lock`, `doc-dupes-hub.allow`, this repo's own
  `scripts/linux/` scripts and the 400 `context_length_exceeded` answer. AGENTS.md adds the arm64 build command and
  the two variables `ci_tests.sh` sets.
- The host name is gone from the tracked files.

## Changed (2026-11-20, the riscv64 free-threaded leg)

- `linux-riscv64.yml` tests `pinned pinnedt`: the free-threaded leg runs beside the GIL one from the hub's seeded
  cache (ANTfrastructure CON110).

## Changed (2026-11-20, the genai suite replays the hub's fixture cases)

- `tests/unit/genai/test_engine.py` replays every case of the hub tiny model's `fixture.json` (pin `14ea0aaf`,
  ANTfrastructure CON237), the list OxidANT and AccelerANTgine replay too.
- `GenaiEngine` names a schema object llguidance cannot build a grammar from `generation_failed`, as C++ and Rust do
  (owner decision 2026-11-13); a GenAI without guidance still answers `json_schema_unsupported`.

## Changed (2026-11-19, stream lines read as the hub's shared cases say)

- `benchmark/answers.stream_chunks` fails on a stream chunk that is no JSON; it skipped it, and the chunk's text was
  lost in silence (owner decision 2026-11-19, ANTfrastructure CON237). `test_stream_lines_contract.py` replays every
  case of the hub's `shared/contracts/openai-stream-lines.json` (pin `7e45cff3`), which OxidANT's reader replays too.
  3422 passed in the image.

## Changed (2026-11-19, the golden tests read ModelANT's lossless photo)

- `tests/unit/detector`'s two golden cases read ModelANT's `contracts/fixtures/two_cats.png`, the lossless decode of
  `two_cats.jpg`, so this detector, OxidANT's and AccelerANTgine's get the same pixels (ANTfrastructure CON234).
  `scripts/linux/ai-regression.lock` pins ModelANT `bd4094a` and gains the PNG's row. `two_cats_golden.json` stays:
  OpenCV's JPEG decode already matched the PNG, and AccelerANTgine's re-recorded run now matches it too.

## Changed (2026-11-19, the local test step runs through the hub's run-in-ci-image.sh)

- AGENTS.md gave the CI image by hand as a commented `nerdctl run`. It names
  `run-in-ci-image.sh . --volume orchestrant-uv-cache:/root/.cache/uv -- bash scripts/linux/ci_tests.sh` now
  (ANTfrastructure CON242), so uv's cache survives between runs. Run once on 2026-11-19 on a Raspberry Pi 5 in the
  same image and volume: 3410 passed, 37 skipped, package coverage 85.18 %, 579 s.

## Added (2026-11-18, a perf-host baseline for the Raspberry Pi 5)

- `perf/baseline-cortex-a76.json`: the perf-host latency baseline of a Raspberry Pi 5 (Cortex-A76, all four CPUs),
  recorded at night on a quiet host with the text thread rule; every collected metric's spread was under 5 %.
  DNNL is not collected there, as the aarch64 chain ONNX Runtime does not carry it.

## Changed (2026-11-17, perf-host's text model takes the text thread rule)

- `scripts/linux/perf-host.sh setup` copies the text model with `genai-model-threads.py --threads text` (half the
  ORT pool, 1 to 4) instead of a fixed 7, so a baseline times what ships and a 4-CPU host is not oversubscribed.
  The hub pin moves to 47eac65c for that flag. Text figures in an older baseline are not comparable until it is
  re-recorded.

## Changed (2026-11-17, the document index commits in batches and says how far it is)
- `DocumentIndex.update` commits every 200 files or 5 seconds instead of once per file, each file whole inside a
  savepoint, and commits what it stored when interrupted, so the next walk skips those files as unchanged. A
  `progress` hook hears each batch; `orchestrant-docs index` prints `<n> files, <n> read, <n> unchanged` on stderr
  while stdout keeps the JSON report. Tests: a batch is visible to a second connection when progress hears it, and
  a Ctrl-C mid-walk keeps the finished files.

## Changed (2026-11-17, a GenAI decoder without a cap takes the text thread rule)
- `GenaiEngine` without `threads` lays half the detector's pool, 1 to 4 intra-op threads, over the decoder
  (`text_threads`), where GenAI's own default ignored the affinity mask (hub CON218, owner decision on a Pi 5
  measurement: one text thread slowed a DEIM detector beside it by 36-44 % and answered fastest, three by 87 %).
  A model whose `genai_config.json` names its own count keeps it; the describe engine keeps its one thread.

## Changed (2026-11-17, one determinism_extra for the three benches)
- `bench_tools.py` and `bench_coding.py` each held the same `_determinism_extra`; it is now
  `orchestrant/benchmark/determinism.py`'s `determinism_extra`, which both import under the old name (so does
  `bench_chat`, through `bench_tools`). `determinism.py` is in every lane's `tool_sha256`, so the lab baselines
  re-record at the next lab session, as already owed. Package tests cover the empty run, the first candidate and a
  missing key; the bench tests patch `determinism.determinism_probe`.

## Changed (2026-11-16, the agent lane's verify() runs in the coding lane's sandbox)
- The sandbox (resource limits, the bounded read, the process-group kill, `unshare -rn`) moved from `bench_coding.py`
  to `benchmarks/sandbox.py` (`launch(cmd, cwd, timeout, ..., tmp=None)`), and `bench_agent.verify()` runs the
  repository a model edited through it: only `PATH`, the locale and its own `TMPDIR`, no network, 1 MiB of output, the
  whole tree killed at 120 s or a task's `verify_timeout`. `--self-test` proves a marker variable not arriving, a
  forked child gone after the timeout and endless output cut; `benchmarks/tests/test_bench_agent_sandbox.py` holds the
  same and more, and the recipes `bench.verify-env-scrubbed` and `bench.verify-kills-the-tree` are caught. Both lanes
  hash `sandbox.py`, so their `tool_sha256` changes (re-record with the lab baselines).

## Added (2026-11-16, the graders in benchmarks/ have their own coverage floor)
- Hub pin 3c39fac6 -> 090ce458, whose `ci_tests.sh` measures `PYTHON_COVERAGE_EXTRA` trees with their own report and
  floor. `linux-x64.yml` passes `coverage-extra: 'benchmarks=88'`; `pyproject.toml` leaves `benchmarks/tests/` out of
  the measurement. Measured with the hub driver: the package alone 85.14 % (floor 60), `benchmarks/` 91.19 % (floor
  88); the package's floor no longer reads a number that `benchmarks/` could hold up.

## Added (2026-11-15, a recipe that proves the in-image lane reaps, hub CON274)
- `bench.agent-tree-survives-timeout` drops the timed-out agent's process-group kill, and its test runs with
  `ORCHESTRANT_REQUIRE_REAPED=1`, under which `_gone` counts a zombie as alive. Its unmutated run therefore passes
  only where PID 1 reaps: in the hub's in-image lane, which starts the container with `docker run --init` since
  2026-11-15. Checked here: it bites in `pi-ci`, and the strict test fails under a Python PID 1 without an init.

## Added (2026-11-15, the monitor reports frame age and dropped frames)
- The GStreamer capture counts the frames it delivers and the ones its two-frame queue drops unread, and stamps each
  frame (`frame_stats()`, also on `CameraCapture`); the start's first frame is not counted twice. `yolo-monitor`
  records each frame's age at read and its session summary prints `Frame age at read: p50 ..., p95 ...` and
  `Dropped frames: N of M the camera delivered`, or `not counted by this backend` for OpenCV. Tests: numbered frames
  offered faster than read give the newest last and dropped = produced - consumed; the summary lines for both
  backends; the tracker's age percentiles.

## Fixed (2026-11-15, the rlimit tests in a rootless container)
- `TestCandidateRlimits` takes root as exempt from `RLIMIT_NPROC` only in the initial user namespace
  (`/proc/self/uid_map` is `0 0 4294967295`): the kernel checks `CAP_SYS_RESOURCE` there, so a rootless container's
  root is charged, and the probe read 160 tasks where the test expected 0. `CapEff` cannot tell, since a user
  namespace shows every capability. The whole suite passes in the Pi's `pi-ci` without a deselect.

## Changed (2026-11-15, one context-overflow rule for the lab's lanes)
- `orchestrant/benchmark/failures.py`'s `classify_failure` decides whether a raised request is an `overflow` (a 4xx
  whose body says the prompt did not fit; never a 429, a 5xx or a rate limit, quota or billing body) or `errored`,
  reading an HTTP body once and keeping it. `bench_coding` and `bench_chat` drop their two copies of the rule;
  `bench_tools` had none, so such a 400 was `errored` there: it is now an overflow row, outside the denominator and
  counted as `overflow` in the summary, as in the other two lanes. `failures.py` joins the three lanes'
  fingerprints, so the lab baselines are re-recorded at the next lab session (owner decision). Tests in
  `tests/unit/benchmark/test_failures.py` and two tools cases; the coding tests read the shared rule.

## Changed (2026-11-15, one frame slot for the camera and the Flet viewer)
- `orchestrant/pipeline/latest.py`'s `LatestSlot` is the "newest value, number, Condition" slot `FrameCapture` and
  `FletViewer` each wrote themselves. It needs no cv2, so `test_thread_safety.py` drives it from eight threads on the
  free-threaded leg too (the two classes' own tests still skip without cv2 and Flet), and a closed slot wakes its
  reader at once. `AGENTS.md` § 4 says so.

## Added (2026-11-15, the scored lanes run over HTTP every week)
- `ai-regression.sh` runs `bench_chat`, `bench_tools` and `bench_coding --task-set classic` against the SmolLM2
  `orchestrant-serve` it already starts, and compares each report with itself; the tiny model's 512-token context
  overflowed every case. `ai_regression_verdicts.py --lab-dir` writes one verdict line per lane and turns the run
  red on a crash, a missing or empty report, a row in two states at once or an unclean self-comparison; no score
  is read. Tests and recipes `ai-regression.lab-double-state-accepted` and `ai-regression.lab-exit-code-unread`.

## Fixed (2026-11-15, the agent timeout test in a container without an init)
- `test_partial_output_survives_a_timeout_and_the_tree_dies` counts a zombie as killed: the mutation lane's container
  runs Python as PID 1, which never reaps the killed grandchild, so `os.kill(pid, 0)` still found it (run
  43657675126). `bench.agent-edited-test-accepted` runs only the protected-test classes (28 s instead of 397 s).

## Added (2026-11-15, recipes for the lab's verdict rules)
- Eight `bench.*` mutation recipes, each on an existing test: an errored attempt leaves the denominator, a call
  written as text fails a no-call case, agreeing repeats count once, a cut coding attempt is not wrong, the 50 ms
  decode floor, an edited protected test refuses the agent, the Wilson interval and the two-sided sign test.
  `AGENTS.md` § 5 asks a test and a recipe for each new verdict rule.

## Added (2026-11-14, the shipped path benched; stage timers in the loop)
- **Two bench rows for the shipped model**: `detector_preprocess_stretch_1080p` (a 1920x1080 frame stretched to
  the RGB input) and `detector_decode_e2e_300x6` (the `[1, 300, 6]` rows decoded by the named layout), beside the
  letterbox and YOLOv8 rows; bench-history records them ungated like the others. First numbers on the Pi 5 in the
  CI image: 4.7 ms and 1.7 ms p50.
- **Stage timers in `yolo-monitor`**: `Detector.detect` returns `preprocess_ms` and `decode_ms` beside
  `inference_ms`, the loop times capture wait, draw and present, and `PerformanceTracker` keeps the last 10,000
  of each; the session summary prints p50 and p95 per stage. A ticking-clock test proves each stage gets one
  sample per frame; recipes `loop.decode-stage-untimed` and `tracker.stage-p95-is-median`.

## Changed (2026-11-14, the describe engine leaves the cores to detection; two perf measurements)
- **`yolo-monitor --describe` decodes on one thread** unless `--describe-threads` says otherwise (owner decision).
  `GenaiEngine(..., threads=N)` lays `intra_op_num_threads` over the model's `genai_config.json` (GenAI's
  `Config.overlay`). Measured on the Pi 5 in the CI image: the detector took 238 ms per frame alone, 1157 ms beside a
  description on seven threads and 570 ms beside one capped at one thread.
- **`perf_host_run.py`**: the text run records `load_s` and `peak_rss_mb`, and `detector-describing` times the
  detector while a description decodes in the same process, as the monitor runs them; `quality-report.toml`
  declares both (a metric the Ryzen baseline lacks is not graded).
- Tests and recipes `genai.thread-cap-dropped` and `describe.threads-not-passed`.

## Changed (2026-11-14, defaults written once; no power guess on a Pi)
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

## Changed (2026-11-14, one set of telemetry strings; a detection has a type)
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

## Changed (2026-11-14, preprocess, run and decode are wired once)
- `orchestrant/yolo/core/detector.py`: `Detector.load(session)` reads the input name, input size, stretch flag and
  output layout once (an unknown layout raises there, before any frame), and `detect()` preprocesses, runs and
  decodes one frame. The loop's `MonitorContext` holds a `Detector` in place of its five loose session fields, and
  `run_self_test` and the two-cats golden use it too; before, each assembled the sequence itself and a wrong stretch
  flag in one of them went unseen. `scripts/diagnostics/detector_parity.py` runs a bundle's `Detector` when it has
  one and keeps its own wiring for older bundles, command line and JSON unchanged.
- `tests/unit/test_detector_wiring.py` holds `preprocess(` and `postprocess(` to `core/detector.py`. Recipes
  `cv.detector-stretch-forced-off` (the golden fails) and `cv.postprocess-wired-twice`; `cv.layout-dropped-in-the-loop`
  and `selftest.image-stretch-flipped` now point at the `Detector`.

## Added (2026-11-14, the detection loop as users run it is tested on every push)
- `tests/unit/detector/test_monitor_runs_two_cats.py` runs `run_yolo_monitor` with the shipped model on ModelANT's
  `two_cats.jpg` for four frames, once with `--no-display` and once with a viewer that has its own event loop (the
  two-thread arrangement Flet gets). It asserts both cats in every frame, four reads, four renders that carry each
  frame's detections, the camera released and exit 0; the Linux legs run it, as they need the model. Recipe
  `cv.viewer-told-no-detections`.
- `orchestrant/pipeline/capture/still.py`: `StillCamera` plays one picture as a camera and ends the run like Ctrl+C;
  the weekly `scripts/linux/language_e2e.py` loop check uses it instead of its own copy. `--source`, `--max-frames`
  and `--report` wait until the Pi baseline needs a user-facing command.

## Changed (2026-11-14, `yolo-monitor` in five modules instead of one at its limit)
- `orchestrant/yolo/monitor.py` had 791 of 800 lines, `parse_args` 80 of 80 and `_run_detection_loop` 80 of 80, so the
  next flag or loop feature tripped a ratchet. Now `monitor.py` (150) holds the entry point and `resolve_ui`,
  `startup.py` the banner, model, camera, viewer and `build_context`, `loop.py` the context and the loop, whose body
  is `_process_frame` (46 lines; the loop 37), and `self_test.py` gains `run_self_test`. `parse_args` (25) calls
  `_add_camera_args`, `_add_model_args` and `_validate`; the flags and their order are unchanged. Every test patch
  and `scripts/linux/language_e2e.py`'s stand-in camera point at the module that now holds the name, and the
  recipes `cv.layout-dropped-in-the-loop` and `selftest.image-stretch-flipped` at theirs. `AGENTS.md` § 1 names the
  modules. Checked by hand once: a stand-in camera through `run_yolo_monitor` reaches the loop and ends clean.

## Checked (2026-11-14, the uv lower bound stands)
- `uv.lock` is lock version 1, revision 5. uv's source sets `REVISION` to 3 up to 0.12.21 and to 5 from 0.12.22
  (`crates/uv-lock/src/lock/mod.rs` at those tags), and its lock format promises that a uv reading version 1 reads a
  higher revision. uv 0.11.3 syncs this lock with `--locked` on the Pi host, so `required-version = ">=0.11.3"`
  stays; the comment beside it says why. A relock to lock version 2 raises it in the same commit.

## Fixed (2026-11-14, the Flet viewer forgets a closed tab)
- **A session leaves `FletViewer._sessions` when its pump ends**, so a long `yolo-monitor --web` run no longer keeps a
  page and about 30 controls per page load or reconnect. The desktop's "never opened" error reads its own flag,
  not the list.
- **The trend history adds one sample per stats refresh** (new readings from the monitor), not one per frame, so its
  120 samples span 120 readings instead of about 12.
- `tests/unit/test_flet_viewer.py` waits on each draw and on the event loop instead of fixed sleeps (17 tests in
  1.3 s in the arm64 image); an AST test keeps `time.sleep` out of it. Recipes `flet.closed-session-kept`,
  `flet.trend-sample-per-frame` and `flet.opened-window-reads-as-never`.

## Fixed (2026-11-14, the Python detector samples like the contract on full-size frames)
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

## Changed (2026-11-14, a stream's 200 goes out with its first token; owner decision)
- **`orchestrant-serve` sends a stream's 200, headers and role chunk with the first token**, not before
  `generate` starts. A failure before it (a GenAI error, a missing library, a native `RuntimeError`) now answers
  with its own status and JSON error, as a whole answer does (500 `generation_failed`, 503
  `library_unavailable`, ...); after the first token it stays an `error` event, then `[DONE]`. An answer without a
  piece still streams its role, finish and `[DONE]`. `failure_of` maps a failure the same way for both paths.
  Tests in `tests/unit/genai/test_server.py`; recipes `genai.serve-stream-status-sent-early` and
  `genai.serve-stream-error-after-token-unsent`.

## Added (2026-11-14, the lab's report format has a number)
- **`result_format` (1) at the top of every lab report and the speed runner's**, from `RESULT_FORMAT` in
  `orchestrant/benchmark/client.py`. `bench_compare` and `contract --diff` refuse a number they do not know with
  both numbers named; a report without it predates the key and still compares. `schema_version` stays the
  provenance block's own number. The `--seed` half of the backlog entry needed nothing: no lane sends a seed (each
  records `seed: None`). Tests `test_result_format.py`; recipes `bench.result-format-unchecked` and
  `bench.result-format-unwritten`.

## Fixed (2026-11-14, two CI legs the pytest-timeout and `answers.py` changes broke)
- **pytest runs without the project now carry `pytest-timeout` too.** Since `addopts` passes `--timeout=900`, a
  pytest without the plugin refuses with exit 4: the viewer job's two legs (`benchmarks.yml`) and 18 mutation
  recipes on `uv run --no-project --with pytest`. The viewer legs pin `pytest-timeout==2.4.0`, the lock's, and
  `test_viewer_job.py` holds every pytest there to it; the 18 recipes run through the hub's `recipe-pytest.sh`
  like the other 160.
- `test_bench_chat.py` expects `answers.py` in chat's `TOOL_FILES`.

## Fixed (2026-11-14, a Ctrl-C or a raising grader no longer loses a lab run; owner decision)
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

## Fixed (2026-11-14, one odd reply no longer ends a tools run, and the lanes hash what grades them; owner decision)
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

## Added (2026-11-14, a hung test fails by its name; owner decision)
- **pytest-timeout joins the `test` extra**, and `addopts` carries `--timeout=900`: a test that hangs fails after 15
  minutes under its own name instead of running into the lane's time limit. `--timeout`, not a `timeout` ini key,
  because the windows-11-arm run overrides `addopts` and its offline wheel store has no pytest-timeout yet (hub
  CON238). The limit is generous for the riscv64 lane's QEMU.
- **The lock was made in the image, on 3.15**: `uv lock` builds the riscv64 git source of torchvision for its
  metadata, and only against the image's own torch 2.14.1+cpu (PyPI has no cp315 wheel), so the lock ran with
  `--no-build-isolation-package torchvision` and the image venv; it moved by pytest-timeout alone. What the image and
  the hub lack for that is hub CON272.
- Test: a nested pytest whose test sleeps past `--timeout=1` fails and names it; the suite's `addopts` hold a limit.

## Changed (2026-11-14, the recipes and ty use the hub's Python; owner decision)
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

## Added (2026-11-14, the installed tarball must find the golden's two cats)
- **`--self-test --self-test-image` reports what it found**: `detections_on_image` and `detected`, in the shape of
  `tests/unit/detector/two_cats_golden.json` (class, score, box per detection). It used to print only a count named
  `detections_on_blank_frame`, also for an image; a blank frame keeps that key.
- **The clean-host job holds the installed Linux tarball to the golden**: it fetches `two_cats.jpg` over
  `scripts/linux/ai-regression.lock`, runs the tarball's own `yolo-monitor --self-test --self-test-image` on the bare
  runner and compares `detected` with the golden through the hub's `compare_detector_parity.py` (IoU >= 0.90, score
  within 0.05, nothing added or lost). A black frame proved only that a session runs.
- Tests: the image self-test against the golden in `tests/unit/detector`; recipe `selftest.image-stretch-flipped`.

## Changed (2026-11-14, the OpenCV backend says what the camera agreed to)
- The open logs the negotiated FOURCC beside size and rate, and names the backend OpenCV chose
  (`getBackendName()`, for example "OpenCV V4L2"); `get_info` carries `fourcc` and no longer says "OpenCV
  DirectShow" on every OS. A build that cannot name its backend says "OpenCV". Nothing is asked for yet: whether
  MJPG must be requested waits for a measurement on a free camera (`BACKLOG.md`). Test with a fake
  `cv2.VideoCapture`; recipe `capture.opencv-says-directshow`.

## Fixed (2026-11-14, a pipeline that ends before its first frame fails at once)
- `_start_pipeline` waited `GST_FRAME_QUEUE_TIMEOUT` (five seconds) for a first frame even after the reader thread
  had seen the pipe end. `_first_frame` now asks the queue every 50 ms and stops as soon as the reader has stopped,
  with a last look for the one frame it may have queued on its way out. Test with a gst-launch that is still there
  after the start-up wait and then closes its pipe without a byte; recipe
  `capture.first-frame-waits-out-a-dead-reader`.

## Fixed (2026-11-14, a failed suspect recount no longer costs a finished lab run)
- **`compare_suspect.mark_or_keep`** runs the recount of the cases a control also fails; on any error it puts every
  row back as measured (the recount rewrites `passed` and `total` in place), prints the reason, and hands the writer
  `provenance.incomplete: ["suspect_cases"]` with `suspect_cases_error`. `bench_tools`, `bench_coding` and
  `bench_chat` write the report either way and then exit 1. Before, an exception there ended the run between the
  measurement and the write, and the rows were lost.
- Tests: `benchmarks/tests/test_bench_suspect_guard.py` (a raising recount in `bench_tools` and `bench_chat` still
  writes the rows and exits 1; a recount that fails half-way leaves the rows as measured); recipes
  `bench.suspect-recount-unguarded` and `bench.suspect-recount-half-applied`.

## Fixed (2026-11-14, the GenAI commands name a native error and exit 2)
- **GenAI's config, tokenizer and prompt-size calls carry a kind too.** `og.Config` and `clear_providers` ran outside
  the load's error mapping, `og.Tokenizer` and `prompt_tokens`' `encode` outside any; a broken model directory left
  `orchestrant-chat`, `orchestrant-text` and `orchestrant-docs ask` with a traceback. Loading now fails as
  `model_load_failed` and counting the prompt as `generation_failed`, so every command prints
  `<command>: <kind>: <detail>` and exits 2.
- Tests: the fake GenAI fails at each load call, and each command meets a load, an encode and a decode failure.

## Fixed (2026-11-14, every stream reader of the lab sees an error sent inside the stream)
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

## Fixed (2026-11-13, a native GenAI error no longer ends the scene describer)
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

## Changed (2026-11-13, `orchestrant-serve` answers busy and cancels a whole answer whose client left; owner decision)
- **503 `busy` with `Retry-After: 30`.** Up to 8 requests were admitted and 7 waited on the engine lock with no
  deadline. The server now owns the turn lock: a request waits for the model up to 300 s (`TURN_WAIT`), then gets
  503 `busy`. One request at a time reaches the engine, as before.
- **A whole answer stops when its client leaves.** Only a stream noticed a client that went away; a non-streamed
  request decoded its whole budget for nobody. After each token it now checks the socket (`client_left`: readable
  with nothing to read; bytes the client sent early are no close) and cancels its own run.
- Tests in `tests/unit/genai/test_server.py`, recipes `genai.serve-*`, two rows in `docs/source/language-models.md`.
  Sending a stream's 200 only with its first token waits for the owner (BACKLOG).

## Changed (2026-11-13, the agent lane's environment is an allow-list; owner decision)
- **The agent no longer inherits every variable.** `opencode_env` started from `dict(os.environ)`, so a sweep that
  ran keyed backends handed each API key to an agent a small local model steers. It now starts from
  `AGENT_ENV_ALLOWED` (path, home, locale, temp, proxy and certificate variables, and the Windows basics) plus each
  variable the opencode config names as `{env:NAME}`. Test and recipe `bench.agent-env-inherits-everything`.
- **The agent lane's `tool_sha256` moves** with `bench_agent.py`; its baseline is re-recorded at the next run.
  `verify()` without limits stays in `BACKLOG.md`.

## Changed (2026-11-13, the default score threshold is 0.25; owner decision, hub CON235)
- **`yolo-monitor --conf` defaults to 0.25.** It was 0.5 while the cameras, the app's bridge and the C++ detector
  used 0.25, the value measured at the cameras, so one picture gave different results per product. **A caller that
  relied on 0.5 passes `--conf 0.5`.** The shared contract replay and the golden comparison set their own
  thresholds and do not move.

## Changed (2026-11-13, a named GStreamer backend is not replaced; owner decision)
- **`--backend gstreamer` no longer falls back to OpenCV.** When GStreamer cannot open the camera, the monitor ends
  with `Failed to open camera` and says that OpenCV was not tried, because the backend was asked for by name. Before,
  OpenCV took over behind a warning.
- **A test picture is no camera.** `autovideosrc` is gone from every platform's source table: without a camera it
  shows colour bars, and the monitor ran on those (seen in the CI image on 2026-11-13). macOS gets
  `avfvideosrc device-index=<N>` in its place, which was not run on a Mac.
- Tests: `tests/unit/test_capture_core.py` (new) and the table tests; recipes
  `capture.named-gstreamer-falls-back-to-opencv` and `capture.gst-test-picture-counts-as-a-camera`.

## Fixed (2026-11-13, the GStreamer backend's start on Linux)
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

## Fixed (2026-11-13, a lab report outlives a failed provenance block)
- **A finished lab run is written even when collecting provenance raises.** `write_report` in
  `orchestrant/benchmark/client.py` called `provenance.collect()` unguarded after the measurement, so an exception
  there lost every row. It now goes through `collect_or_error`, as the speed runner does: the report is written with
  its rows and `provenance {"error": "<type>: <message>", "incomplete": ["provenance"]}`, then the tool prints the
  reason and exits 1. This holds for every tool that writes through it: `bench_tools`, `bench_coding`, `bench_chat`,
  `bench_agent`, `bench_embeddings`, `orchestrant-bench lanes`, `depth` and `contract`, and
  `scripts/linux/ai_regression_run.py`. One unit test makes `collect` raise, and the recipe
  `bench.provenance-failure-loses-the-report` proves it. `mark_suspect_cases` still runs before the write in
  `bench_tools` and `bench_coding`; that part stays in `BACKLOG.md`.

## Changed (2026-11-13, a lower bound on uv)
- **`pyproject.toml` asks for uv 0.11.3 or newer.** `[tool.uv] required-version = ">=0.11.3"`: an older uv stops
  with `Required uv version ... does not match the running version` before it reads `uv.lock`. It is a lower bound,
  not the hub's pin, so a newer local uv keeps working. 0.11.3 is the oldest release seen reading the revision-5
  lock (`uv sync --locked` on the Pi host); the first release that reads it was not looked up. `uv.lock` is
  unchanged, and uv 0.13.7 in the CI image accepts it (`uv lock --check --offline`).

## Changed (2026-11-13, the hub's hook pair)
- **A push runs the lint gates and the shell suites.** The hub pin moves from da9b23a to ed3d170, which holds the
  consumer hook pair: `git config core.hooksPath third_party/ANTfrastructure/shared/linux/templates/git-hooks`
  once per clone. A commit then checks what is staged in seconds; a push runs `scripts/linux/run-lint-gates.sh`
  and the new `scripts/linux/pre-push-checks.sh`. The wrapper loses its own stale-recipe loop, which the hub's
  gates do now. Owner, 2026-11-13: the hub pair is this repo's hook, and `.pre-commit-config.yaml` stays as the
  configuration for a run by hand, because the pre-commit framework cannot install beside `core.hooksPath`.

## Changed (2026-11-13, MIGraphX is AMD's plugin module)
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

## Added (2026-11-12, ModelANT's decode cases are replayed)
- **The detector replays the nine decode cases of ModelANT's `inference-v1.json`.** The contract held four cases, all
  for preprocessing; since ModelANT a6eaca1 it also holds the five rules for end-to-end rows (a finite score at least
  the threshold, a class inside the range, finite corners in order, no overlap suppression, boxes cut to the frame) as
  raw rows with their expected detections. `tests/unit/detector/test_modelant_contracts.py` runs each through the
  production `postprocess`, in row order, and fails when ModelANT adds a case this file does not replay.
  `scripts/linux/ai-regression.lock` pins the five files at that commit; only the contract's checksum changed. Three
  recipes (`cv.contract-*`) hold the replay to suppression, to the row rule and to the cut.

## Changed (2026-11-12, rows no detector of the family keeps)
- **An end-to-end row with no such class or with its corners swapped is dropped (owner, 2026-11-12).** AccelerANTgine
  dropped such rows, this decoder and OxidANT's kept them: a class past the name table got its number as a label, and
  swapped corners became a box of negative width. A row whose corners are equal, a point, stays, as it does in C++.
  A class that is no number, or a fraction under zero, is no class either: the bare cast made NaN class 0 on ARM and
  a negative number on x86, and -0.5 class 0 everywhere.

## Changed (2026-11-12, hub pin, ruff 0.17.3 and ONNX Runtime GenAI 0.19.0)
- **The hub moves from 1f63914 to d66d390 (153 commits)** (owner, 2026-11-12: move all pins). CI already builds in the
  image and with the actions of the hub's `develop`; the pin decides which copy of the hub's scripts and gates this
  checkout runs.
- **Two pins follow, because the hub's `versions.env` is their source of truth:** `ruff` 0.17.3 (`pyproject.toml` and
  `.pre-commit-config.yaml`) and `onnxruntime-genai` and `onnxruntime-genai-cuda` 0.19.0, the release the image's wheel
  already is. `uv lock --upgrade-package` for those three with the hub's uv 0.13.7 under Python 3.14 moved exactly these
  three of the lock's 271 packages; that uv also writes the dependency markers in a shorter form, which is most of the
  lock's diff. On this host a sync from the new lock changes one installed package, ruff. The tree passes ruff 0.17.3
  unchanged.

## Changed (2026-11-12, the detector takes its output layout from the model, once)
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

## Changed (2026-11-12, the local gates see stale mutation recipes)
- **`scripts/linux/run-lint-gates.sh` checks the mutation recipes first.** The preprocessing rewrite of c36b10a moved the
  line two recipes named; the local gates passed and CI's mutation gate failed after the push. The hub's
  `verify_mutations.py --stale-check` takes a tenth of a second per manifest and runs before the gates now. `core.<pid>`
  and `vgcore.*` files are ignored.

## Fixed (2026-11-12, the notice after the image's ONNX Runtime 1.31.1, and a test's Windows file)
- **The third-party notice names `onnxruntime-dnnl` 1.31.1 on `linux-x86_64`.** The hub's image ships that wheel since its
  November round, so the package check failed on every push. 1.31.0 and 1.31.1 carry byte-identical `LICENSE` and
  `ThirdPartyNotices.txt` (sha256 `2f07c727...` and `143764b9...` at both upstream tags and in the built package) and the
  same licence metadata, so the row moves by hand; the built `linux-x86_64` tar.gz passes the check against it.
  The `linux-aarch64` (`onnxruntime-webgpu`) and the `windows-x64` and `windows-arm64` (`onnxruntime`) rows follow, as
  run 43202366785's packages name 1.31.1 too. The two DirectML rows stay at 1.31.0 until their candidate packages say
  otherwise.
- **The capture test for gst-launch's stderr file passes on Windows.** It asked for an `io.IOBase`; a `TemporaryFile`
  there is a wrapper around one. The code under test was right on both.

## Changed (2026-11-12, the Flet viewer's numbers)
- **`yolo-monitor --ui flet` updates its labels and trends five times a second, not once per frame.** Each update set
  every label, rebuilt five trend lines and had Flet diff and send the page, 30 times a second for numbers nobody reads
  that fast. The picture is still drawn for every frame.

## Fixed (2026-11-12, one box per object, and thinking nobody streamed)
- **A raw YOLO head gives one box per object.** `[1, 4 + classes, anchors]` outputs (a YOLOv8 export without its
  end-to-end head) were decoded without non-maximum suppression, so one cat came back once per anchor that saw it. The
  boxes of one class that overlap by more than 0.45 IoU are one object now; an end-to-end model's six-column rows are
  left as they are.
- **Reasoning a server counts and never streams no longer inflates the decode rate.** `reasoning_tokens` in the usage
  without a reasoning delta or a `<think>` were decoded before the first token the client saw, yet counted into the
  window after it: 400 hidden tokens and a 20-token answer in half a second read as 838 tok/s. The row keeps them as
  `hidden_reasoning_tokens`, its decode rate and the pooled one leave them out, and its wait for the first token is no
  prefill rate.

## Fixed (2026-11-12, a document search count below one)
- **`orchestrant-docs search` and `ask` refuse `--top-k` below 1** with exit code 2. SQLite reads a negative `LIMIT` as
  none, so `--top-k -1` returned every matching chunk, and `--top-k 0` returned none, which read like an index without
  the answer; both ended with exit code 0.

## Fixed (2026-11-12, stopping a scene description)
- **`yolo-monitor --describe` ends at once when a description is running.** The worker cleared its wake event after the
  cancelled description returned, which erased the wake `stop()` had just set: it parked for ever, and every exit waited
  the whole 5 s join. A failed description is also asked again at the next interval; it counted as described, so an
  unchanged scene was never asked about again.

## Fixed (2026-11-12, lanes behind a key)
- **`orchestrant-bench lanes` sends what a lane's registry entry asks for.** Its probes built their own request with only a
  `Content-Type`, so a backend with `api_key_env` (every `lab-*` entry) answered 401, and `request_extra` such as
  `enable_thinking: false` reached `speed` but not `lanes`. `--lanes <backend name>` and `--batching --backend` now send
  the entry's key, headers and extras; a full `name=URL,model=MODEL` spec sends none, as before. A missing key stops the
  run and names its variable.

## Fixed (2026-11-11, camera capture, yolo-monitor, bench failures)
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

## Changed (2026-11-11, input blob)
- The detector's input blob is built with one lookup per pixel into its final layout: 3.3 ms
  instead of 10 ms for 640x640 on a Pi 5 (6.3 ms plus the copy ONNX Runtime made of the transposed
  view), with the same floats.

## Fixed (2026-11-04)
- riscv64: the document test accepts the real wheel honouring the schema on a leg that does not require it, and the
  preprocess timing skips where OpenCV has no wheel.
- The Windows arm64 test stage carries `orchestrant/documents/extract.py`, which `nas_census.py` loads by path; without it
  `test_nas_census.py` could not be collected on `windows-11-arm`.

## Security (2026-11-04)
- Move hydra-core to 1.3.8 (Dependabot #146: unsafe PyYAML loading through the legacy target blacklist). Only its lock
  entry moves. The third-party notice's rows follow by hand: the wheel's license text and metadata are unchanged, and each
  package lane checks the notice against its bytes. GPU packages stay unproven until their next owner-dispatched round.

## Added (2026-11-04, embedding candidates measured)
- **`bench_embeddings.py` grades ten German document triples apart from the English five**, and reports `throughput` in
  texts per second; `--query-prefix` and `--passage-prefix` serve models that ask for them. The English keys and lines are
  unchanged. The candidates' first figures, and what fifteen triples cannot show, are in
  [`nas-document-ai.md` § 10](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/docs/nas-document-ai.md#10-embedding-candidates-measured-2026-11-04). The default
  model is unchanged, and the choice stays the owner's.

## Changed (2026-11-04, a too-small runner)
- **A job the hub's `prepare-linux-ci-host` refused for runner disk re-runs alone** (`retry-disk-refusal.yml`, hub CON216). Any other
  failure stays failed. `On request`, `release.yml` and GPU candidate lanes are not named, so they never re-run.

## Added (2026-11-04, language tasks, documents and scenes)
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

## Changed (2026-11-04, the census's extractors)
- **`benchmarks/nas_census.py` loads its extractors from `orchestrant/documents/extract.py`**, by path, so it still runs on a
  bare Python; a test runs it under `-I -S`. Office members are now read with a 256 MiB bound. `yolo/monitor.py` hands its
  resource log to `yolo/resource_log.py` and stays under the file-size limit.

## Fixed (2026-11-03, a card without a CUDA kernel)
- **A card the NVIDIA packages have no kernel for gets a message, or the CPU.** `yolo/cuda_probe.py` runs a one-`Relu`
  model on CUDA before the real session. On `cudaErrorNoKernelImageForDevice`, `--device cuda` fails naming the card
  and its compute capability, and `auto` moves on. Both used to create the session and stop on its first node. Every
  other probe failure stays for the real session to report. Seen on an RTX 2080 (compute capability 7.5) with the
  images' `86;87;89;120`.

## Changed (2026-11-03, allow debt)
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

## Added (2026-11-03, DirectML parity)
- **`scripts/diagnostics/detector_parity.py --device directml`** is the documented check for the DirectML packages.
  Without `--gpu` it uses the package vendor's adapter, through the monitor's new `yolo.cli.default_gpu`.

## Fixed (2026-11-03, MIGraphX hang)
- **MIGraphX no longer waits without end on an AMD GPU that does not answer.** `yolo/hip_probe.py` copies four bytes
  to the selected GPU in a child process first. After 30 seconds `--device migraphx` fails with a message naming
  `--device cpu`, and `auto` moves on to the next provider. Seen under WSL on the RX 9070 XT, hub CON202.

## Changed (2026-11-03, quality regressions)
- **`host_info.py` carries no `# nosec`.** Its probes catch only what a missing or malformed `/proc` file,
  `platform` or psutil raises, so an unexpected error now surfaces; `top_cpu_processes` also survives an
  unlistable `/proc`. `tests/unit/benchmark/test_bench_host_info.py` proves both.
- **The benchmark helpers split out of oversized functions are annotated**, and `stream` and `has_gpu` became
  keyword-only there; `speed_cli.py` takes the speed parser, which keeps `openai_api.py` under 800 lines.
  The `serve` fixture types its engine as `Engine` and drops its `noqa`.

## Changed (2026-11-03, detector model)
- **The detector model is `deim_dfine_n_coco-v2`.** v1 finds nothing on DirectML, where MatMul of a matrix by a
  1-D vector computes wrongly (hub CON220).

## Changed (2026-11-02, perf-host)
- **The detector's default thread count is the usable CPUs but one, at most 8**, not ORT's own count, which
  ignores the affinity mask. `--threads 0` or `intra_op_threads = 0` keeps ORT's default.

## Added (2026-11-02, perf-host)
- **`quality-report.sh --perf-host` latencies** in `quality-report.toml`, with
  `scripts/linux/perf-host.sh` and `perf_host_run.py`, and a tracked `perf/baseline-<cpu>.json`.

## Changed (2026-11-02, AGENTS.md matches the tree)
- **The lint gates hold it there.** `run-lint-gates.sh` and `lint-gates.yml` run the hub's
  `verify_agents_drift.py`.
- **`AGENTS.md` section 5 names every console script, every workflow and `--perf-host`.**
  `BACKLOG.md` lists LAI-P3, LAI-P4 and LAI-P5.

## Fixed (2026-11-02, Windows arm64)
- **The staged arm64 tests carry the detector suites' inputs.** `Stage-Arm64Tests.ps1` now stages the
  hub's data fetcher and detector comparator and `models.lock`; `tests/unit/detector/` errored at setup
  without them on `windows-11-arm`.

## Changed (2026-11-02, duplication)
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

## Changed (2026-11-02, one owner per fact)
- **The COCO names and the default model's file name have one owner each.**
  `orchestrant/yolo/core/coco-classes.txt` is the hub's `coco-classes` copy, held by the
  shared-config check, and `constants.py` loads it. `orchestrant.paths.default_model_name()`
  reads the `.onnx` row of `models.lock` (`MODEL_NAME` is gone), `packaging/app.json` ships the
  lock and everything it names through the hub's `lock` data row, and the package checks and
  CI read the same rows. An install with neither a lock nor `ORCHESTRANT_MODEL` now says so.
  New suite `tests/unit/test_model_lock_name.py` and three `model-name.*` recipes.

## Added (2026-11-01, CV)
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

## Fixed (2026-11-01, CV)
- **Preprocessing matches ModelANT's inference-v1.** The letterbox rounds its content size half
  up instead of truncating (`letterbox_rounded_content` failed), both modes sample the nearest
  pixel as the contract does instead of OpenCV's bilinear default, and a letterbox whose rounded
  axes differ returns an (x, y) scale.

## Added (2026-11-01, language models)
- **`seed`, `json_schema` and `stop` in `GenerationOptions`**, forwarded by `orchestrant-chat`
  (`--seed`, `--json-schema`, `--stop`) and `orchestrant-serve` (OpenAI `seed`, `response_format`,
  `stop`). A GenAI without llguidance answers `json_schema_unsupported`. Tests on the tiny model
  (GenAI required on Linux), a fake GenAI module on every leg, and four `genai.*` mutation recipes; five existing ones follow the refactored engine.
- **Real-model contract test.** `ci_tests.sh` fetches SmolLM2-135M from `llm.lock` and ModelANT's
  text-generation-v1; `tests/unit/genai/test_contract.py` asserts its exact ids and `Paris`.
- **`orchestrant-serve --cors-origin` and `--api-key-env`.** OPTIONS answers 204 with CORS headers
  for the named origin; a wrong or missing Bearer token answers 401.

## Changed (2026-11-01, language models)
- **`orchestrant-serve` hardening.** An unknown model answers 404 `model_not_found`;
  `max_tokens: Infinity` 400 `invalid_options`; a budget over the context 400
  `context_length_exceeded` (was `invalid_options`); a GenAI `RuntimeError` 500 `generation_failed`;
  a failed stream ends with an error event and `[DONE]`. A client that leaves cancels only its own
  run, at most 8 requests are handled at once and the socket timeout is 30 s.
- **The `onnxruntime-genai` smoke check decodes.** It compares greedy token ids with the
  `fixture.json` of the model `ORCHESTRANT_SMOKE_GENAI_MODEL` names, instead of checking attributes.

## Added (2026-11-01)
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

## Fixed (2026-11-01)
- **A prompt plus budget over the model's context answers 400.** `GenaiEngine` turns GenAI's
  refusal into `GenaiError` `invalid_options`; before, the `RuntimeError` escaped and
  `orchestrant-serve` closed the connection without a response.

## Changed (2026-11-01)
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

## Fixed (2026-11-01)
- **The arm64 device run stages what the new GPU-profile tests read.** `Stage-Arm64Tests.ps1` copies
  every `.github/workflows/*.yml` and `orchestrant/yolo/providers.py` into the test tree; the
  workflow and ORT-profile tests added on 2026-10-31 failed 34 cases on windows-11-arm without them.

## Fixed (2026-11-01)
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

## Added (2026-10-31)
- **`scripts/linux/quality-report.sh`** runs the hub's `quality-report.sh` on this checkout; the
  tracked `quality-report.toml` declares the docs build list, lane outputs and repo metrics it reads.
  The code-quality-report workflow sets `quality-report: true`, so every push and PR is graded against
  the newest successful develop record and uploads `code-quality-measurements`.
- **Security audit lane and enforced `sha-pin`.** `security-audit.yml` calls the hub's lockfile audit on push, PR, Mondays and dispatch; the lint gates arm the hub's `sha-pin` workflow convention.
- **`pytest bench/` gates the Linux x64 test legs** through the hub's `bench-gate: true`, which
  replaces the best-effort `bench/demo_pytest_benchmark.py` run.

## Changed (2026-10-31)
- **`bench/` drops pytest-benchmark for plain pytest timings.** pytest-benchmark 5.3.0 fails with
  `AttributeError: _nodeid` under the locked pytest 9.2.0; it leaves `pyproject.toml`'s `test`
  extra and `uv.lock`. `bench/demo_pytest_benchmark.py` now times the detector preprocess, the
  YOLO decode and `orchestrant-serve`'s request check, asserts their outputs, and writes an
  `orchestrant-bench` report to `ORCHESTRANT_BENCH_JSON` (default
  `logs/bench/orchestrant-hot-paths.json`). `uv run pytest bench/` collects it through
  `python_files`. `orchestrant.genai.server.parse_request` is the handler's body check, now
  callable on its own. See `docs/source/getting-started.md` § Hot-path timings.

## Added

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

## Fixed

- Profile the Linux GPU candidate's DEB and AppImage as well as its TAR, so a
  provider failure in a finished format fails the hardware check.
- Linux GPU hardware checks now profile the normal YOLO provider selection as well as
  explicit selection, and reject a default that falls back to CPU or another provider.

- The riscv64 lane's packaging finds the cross Python headers again: the hub pin moves to
  `2129ce53`, which looks under the sysroot's `usr/local/include`, where the image's Python 3.15 lives.
- The riscv64 lane's packaging venvs sync for the host again: the hub pin moves to `e19c24df`,
  which sets the riscv64 cross environment only around the target wheel build, so line-profiler's
  sdist no longer compiles for riscv64 and links with the host `g++`.

## Changed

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

## Fixed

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

## Security
- **Pillow 12.3.0 → 13.0.0 and certifi 2026.7.22 → 2026.10.19 close ten Dependabot alerts in
  `uv.lock`** (2 critical, 6 high, 2 medium):
  - Pillow: GHSA-8g5g-8vmr-9782 (critical); GHSA-58r4-6rv3-gfh8, GHSA-65qm-jvmh-6pqg,
    GHSA-q45j-58j2-45rg, GHSA-pchr-8j38-3x4p, GHSA-p4wg-p73j-c528, GHSA-c6hw-5grf-ff96 (high);
    GHSA-vx6w-vv9f-6gvg, GHSA-462x-pgg6-55fp (medium).
  - certifi: GHSA-6q48-6c7w-9gw2 (critical).

  Both are transitive (Pillow through matplotlib and torchvision, certifi through requests and
  httpx), so `uv lock --upgrade-package pillow --upgrade-package certifi` with the image's uv
  0.12.23 moved these two alone. Pillow 13 removes nothing this repo calls.
