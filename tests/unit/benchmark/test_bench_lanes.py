"""Concurrency probes (LB4 + LB5) against an in-process server: is a lane serialised or overlapping."""

import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import override

import pytest

from orchestrant.benchmark.lanes import parse_lane, probe_batching, stream_once


def make_server(*, serialise, tokens=5, delay=0.02):
    """A tiny SSE endpoint; serialise=True holds a lock for the whole response."""
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        # HTTP/1.0 delimits the body by EOF: no chunk framing, no Content-Length.
        protocol_version = "HTTP/1.0"

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            self.rfile.read(length)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Connection", "close")
            self.end_headers()

            def emit():
                for _ in range(tokens):
                    time.sleep(delay)
                    # No space after "data:" on purpose: the spec allows it and GenieX omits it.
                    chunk = json.dumps({"choices": [{"delta": {"content": "x"}}]})
                    self.wfile.write(f"data:{chunk}\n\n".encode())
                    self.wfile.flush()
                self.wfile.write(b"data:[DONE]\n\n")
                self.wfile.flush()

            try:
                if serialise:
                    with lock:
                        emit()
                else:
                    emit()
            except BrokenPipeError:
                pass  # client hung up early; nothing to do

        @override
        def log_message(self, format: str, *args: object) -> None:
            pass

    # Threading, or the server itself serialises and "overlapping" cannot be expressed.
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"


class TestStreamOnce:
    def test_parses_sse_without_space_after_data(self):
        srv, url = make_server(serialise=False, tokens=4)
        try:
            r = stream_once(url, "m", "hi", max_tokens=16)
        finally:
            srv.shutdown()
        assert r["tokens"] == 4
        assert r["ttft_s"] is not None and r["ttft_s"] > 0

    def test_unreachable_endpoint_reports_error_not_raise(self):
        # A dead lane must not kill a multi-lane run.
        r = stream_once("http://127.0.0.1:1", "m", "hi", timeout=2)
        assert "error" in r
        assert "wall_s" in r


class TestBatchingVerdict:
    def test_detects_serialised_server(self):
        srv, url = make_server(serialise=True, tokens=8, delay=0.05)
        try:
            report = probe_batching(url, "m", "hi", 16)
        finally:
            srv.shutdown()
        assert report["serialised"] is True
        assert "SERIALISED" in report["verdict"]

    def test_detects_overlapping_server(self):
        srv, url = make_server(serialise=False, tokens=8, delay=0.05)
        try:
            report = probe_batching(url, "m", "hi", 16)
        finally:
            srv.shutdown()
        assert report["serialised"] is False
        assert "OVERLAPPED" in report["verdict"]


class TestLaneSpecParsing:
    def test_parses_name_url_model(self):
        name, url, model = parse_lane("npu=http://127.0.0.1:18181,model=org/Model:Q4")
        assert (name, url, model) == ("npu", "http://127.0.0.1:18181", "org/Model:Q4")

    def test_strips_trailing_slash(self):
        _, url, _ = parse_lane("cpu=http://h:1/,model=m")
        assert url == "http://h:1"

    def test_model_name_may_contain_commas_after_the_marker(self):
        _, _, model = parse_lane("a=http://h:1,model=some,weird:name")
        assert model == "some,weird:name"

    def test_rejects_malformed_spec(self):
        with pytest.raises(Exception):
            parse_lane("this-is-not-a-lane")


class TestLaneResolution:
    """A bare backend name works as a lane, and a typo is never turned into something plausible."""

    def test_bare_backend_name_resolves_from_registry(self):
        from orchestrant.benchmark.lanes import resolve_lane

        name, url, model = resolve_lane("geniex-npu")
        assert name == "geniex-npu"
        assert url.startswith("http://")
        assert model  # the registry supplies the default model

    def test_full_spec_still_works(self):
        from orchestrant.benchmark.lanes import resolve_lane

        assert resolve_lane("x=http://h:1,model=m") == ("x", "http://h:1", "m")

    def test_unknown_name_is_rejected_with_the_known_list(self):
        import argparse

        from orchestrant.benchmark.lanes import resolve_lane

        with pytest.raises(argparse.ArgumentTypeError) as e:
            resolve_lane("not-a-backend")
        assert "not-a-backend" in str(e.value)
        assert "geniex-npu" in str(e.value) or "ollama" in str(e.value)

    def test_backend_without_a_default_model_explains_itself(self):
        # 'ollama' pins no model: the error must say how to supply one, not KeyError deep in the run.
        import argparse

        from orchestrant.benchmark.lanes import resolve_lane

        with pytest.raises(argparse.ArgumentTypeError) as e:
            resolve_lane("ollama")
        assert "model=" in str(e.value)


class TestEmptyReplyHandling:
    """A request can succeed with nothing (QAIRT past its context: 200, zero tokens), and no print may raise."""

    def test_seconds_formatter_tolerates_none(self):
        from orchestrant.benchmark.lanes import _secs

        assert "n/a" in _secs(None)
        assert "1.50" in _secs(1.5)

    def test_batching_probe_is_inconclusive_rather_than_crashing(self):
        from orchestrant.benchmark.lanes import probe_batching

        srv, url = make_server(serialise=False, tokens=0)
        try:
            report = probe_batching(url, "m", "hi", 16)
        finally:
            srv.shutdown()
        assert report["verdict"] == "inconclusive"
        assert report["serialised"] is None


class TestRegistrySeam:
    """resolve_lane takes a registry path, so these tests do not break on edits to the shipped backends.json."""

    def test_resolves_against_a_supplied_registry(self, tmp_path):
        import json as _json

        from orchestrant.benchmark.lanes import resolve_lane

        reg = tmp_path / "b.json"
        reg.write_text(
            _json.dumps(
                {
                    "default": "x",
                    "backends": {"x": {"base_url": "http://h:1/", "model": "org/M"}},
                }
            )
        )
        assert resolve_lane("x", path=str(reg)) == ("x", "http://h:1", "org/M")

    def test_unknown_name_lists_the_supplied_registry_not_the_shipped_one(
        self, tmp_path
    ):
        import argparse
        import json as _json

        import pytest as _pytest

        from orchestrant.benchmark.lanes import resolve_lane

        reg = tmp_path / "b.json"
        reg.write_text(
            _json.dumps({"backends": {"only-this": {"base_url": "http://h:1"}}})
        )
        with _pytest.raises(argparse.ArgumentTypeError) as e:
            resolve_lane("nope", path=str(reg))
        assert "only-this" in str(e.value)


class TestReportEnvelope:
    """D29: the lane report goes through write_report like every other --output."""

    LANE_RUN = {
        "lanes": {
            "npu": {"decode_tok_per_sec": 19.25, "ttft_s": 0.4},
            "gpu": {"error": "dead"},
        },
        "baseline": {"npu": {"decode_tok_per_sec": 20.0}},
        "aggregate_tok_per_sec": 19.25,
        "wall_s": 9.0,
    }
    LANES = {"npu": ("http://h:1", "m1"), "gpu": ("http://h:2", "m2")}

    def test_one_row_per_lane_plus_the_aggregate(self):
        from orchestrant.benchmark.lanes import build_reports

        rows = build_reports(lane_run=self.LANE_RUN, lanes=self.LANES)
        assert [r["label"] for r in rows] == ["npu", "gpu", "aggregate"]
        assert (
            rows[0]["tok_per_sec"] == 19.25
            and rows[0]["alone"]["decode_tok_per_sec"] == 20.0
        )
        assert rows[1]["tok_per_sec"] is None  # a dead lane is a row, not a crash
        assert rows[2]["tok_per_sec"] == 19.25 and rows[2]["lanes"] == ["gpu", "npu"]

    def test_batching_row_carries_the_verdict(self):
        from orchestrant.benchmark.lanes import build_reports

        rows = build_reports(
            batching={
                "verdict": "OVERLAPPED (batching)",
                "serialised": False,
                "wall_s": 1.0,
                "requests": {},
            },
            batching_endpoint=("http://h:1", "m"),
        )
        assert rows[0]["label"] == "batching" and rows[0]["serialised"] is False

    def test_a_failed_batching_probe_is_still_a_row(self):
        from orchestrant.benchmark.lanes import build_reports

        rows = build_reports(batching=None, batching_endpoint=("http://h:1", "m"))
        assert rows[0]["serialised"] is None and rows[0]["verdict"] == "error"

    def test_no_rows_are_scores(self):
        from orchestrant.benchmark.lanes import build_reports
        from orchestrant.benchmark.report import is_scored

        rows = build_reports(lane_run=self.LANE_RUN, lanes=self.LANES)
        assert not any(is_scored(r) for r in rows)

    def test_main_writes_the_shared_envelope(self, tmp_path, monkeypatch):
        # End to end against the loopback server, with provenance probes of other hosts stubbed.
        from orchestrant.benchmark import (
            lanes as bench_lanes,
            provenance as bench_provenance,
        )
        from orchestrant.benchmark.report import build_manifest

        monkeypatch.setattr(bench_provenance, "busy_lanes", lambda *a, **k: [])
        monkeypatch.setattr(bench_provenance, "_server_models", lambda *a, **k: None)
        # The runtime is looked up per lane and again for provenance; neither may read this machine's lanes.
        asked = []

        def runtime(url, model=None):
            asked.append((url, model))
            return {"server": "geniex", "cli": "v0.7.0", "serve_args": ["serve"]}

        monkeypatch.setattr(bench_provenance, "runtime_info", runtime)
        srv, url = make_server(serialise=False, tokens=4)
        out = tmp_path / "lanes.json"
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "bench_lanes.py",
                "--lanes",
                f"x={url},model=m",
                "--no-baseline",
                "--output",
                str(out),
            ],
        )
        try:
            code = bench_lanes.main()
        finally:
            srv.shutdown()
        assert code == 0
        doc = json.loads(out.read_text())
        assert doc["benchmark"] == "bench_lanes"
        assert doc["provenance"]["base_url"] == url and doc["provenance"]["tool_sha256"]
        assert doc["config"] == {
            "prompt": bench_lanes.DEFAULT_PROMPT,
            "max_tokens": 256,
            "baseline": False,
        }
        assert [r["label"] for r in doc["reports"]] == ["x", "aggregate"]
        assert (url, "m") in asked  # the lane's own model, not the cache listing
        assert doc["reports"][0]["runtime"]["cli"] == "v0.7.0"

        entry = build_manifest(str(tmp_path), "T", "m", "now")["configs"][0]
        assert entry["kind"] == "bench_lanes" and "scored" not in entry

        # The normalisation half is bench_compare's, which still lives in the hub.
        hub = os.path.join(
            os.path.dirname(
                os.path.dirname(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                )
            ),
            "benchmarks",
        )
        if not os.path.isfile(os.path.join(hub, "bench_compare.py")):
            pytest.skip("bench_compare is lab code; the load() assertions move with it")
        sys.path.insert(0, hub)
        try:
            from bench_compare import load

            norm = load(str(out))
        finally:
            sys.path.remove(hub)
        assert norm["benchmark"] == "bench_lanes"
        assert {e["label"]: e["tok_per_sec"] for e in norm["entries"]}["x"] is not None


class TestEachLaneNamesItsRuntime:
    """OPS-7: provenance covers one URL, so each lane row carries its own runtime."""

    NPU = {"server": "geniex", "cli": "v0.7.0", "serve_args": ["--compute", "npu"]}
    CPU = {"server": "geniex", "cli": "v0.7.0", "serve_args": ["--compute", "cpu"]}

    def test_every_lane_row_carries_its_own_runtime(self):
        from orchestrant.benchmark.lanes import build_reports

        run = {
            **TestReportEnvelope.LANE_RUN,
            "runtimes": {"npu": self.NPU, "gpu": None},
        }
        rows = build_reports(lane_run=run, lanes=TestReportEnvelope.LANES)
        assert rows[0]["runtime"] == self.NPU
        assert rows[1]["runtime"] is None  # a lane nobody could attribute
        assert "runtime" not in rows[2]  # the aggregate is no one lane's

    def test_a_run_from_before_the_field_has_null_runtimes(self):
        from orchestrant.benchmark.lanes import build_reports

        rows = build_reports(
            lane_run=TestReportEnvelope.LANE_RUN, lanes=TestReportEnvelope.LANES
        )
        assert [r.get("runtime") for r in rows[:2]] == [None, None]

    def test_runtimes_are_taken_before_anything_is_measured(self, monkeypatch, capsys):
        from orchestrant.benchmark import (
            lanes as bench_lanes,
            provenance as bench_provenance,
        )

        events = []

        def runtime(url, model=None):
            events.append(("runtime", url, model))
            return self.NPU if url.endswith("1") else self.CPU

        def stream(url, model, prompt, max_tokens, entry=None):
            events.append(("request", url, model))
            return {
                "decode_tok_per_sec": 1.0,
                "tokens": 2,
                "ttft_s": 0.1,
                "wall_s": 1.0,
            }

        monkeypatch.setattr(bench_provenance, "runtime_info", runtime)
        monkeypatch.setattr(bench_lanes, "stream_once", stream)
        lanes = {"npu": ("http://h:1", "m1"), "cpu": ("http://h:4", "m4")}
        run = bench_lanes.run_lanes(lanes, "p", 8)
        assert [e[0] for e in events[:2]] == ["runtime", "runtime"]
        assert ("runtime", "http://h:4", "m4") in events
        assert run["runtimes"] == {"npu": self.NPU, "cpu": self.CPU}
        rows = bench_lanes.build_reports(lane_run=run, lanes=lanes)
        assert [r["runtime"]["serve_args"][-1] for r in rows[:2]] == ["npu", "cpu"]
        out = capsys.readouterr().out
        assert "Serving:" in out and "geniex v0.7.0" in out


class TestPhasesAreCold:
    def test_every_request_gets_its_own_prompt(self):
        # A "together" prompt equal to the "alone" one is served from the lane's cache.
        from orchestrant.benchmark.lanes import _fresh

        assert _fresh("p") != _fresh("p") and _fresh("p").startswith("p ")


class TestAggregateIsDelivered:
    def test_the_report_judges_delivered_and_keeps_the_sum(self):
        from orchestrant.benchmark.lanes import build_reports

        run = {
            "lanes": {
                "npu": {"decode_tok_per_sec": 8.9},
                "cpu": {"decode_tok_per_sec": 6.7},
            },
            "baseline": {},
            "aggregate_tok_per_sec": 15.6,
            "delivered_tok_per_sec": 13.3,
            "wall_s": 38.4,
        }
        agg = build_reports(lane_run=run, lanes={"npu": ("u", "m"), "cpu": ("v", "n")})[
            -1
        ]
        assert agg["tok_per_sec"] == 13.3 and agg["summed_tok_per_sec"] == 15.6


class _Recorder(BaseHTTPRequestHandler):
    """Answers one token and keeps what it was sent."""

    seen: list = []
    protocol_version = "HTTP/1.0"

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        self.seen.append((dict(self.headers), body))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        chunk = json.dumps({"choices": [{"delta": {"content": "x"}}]})
        self.wfile.write(f"data:{chunk}\n\ndata:[DONE]\n\n".encode())

    @override
    def log_message(self, format: str, *args: object) -> None:
        pass


@pytest.fixture
def recorder():
    _Recorder.seen = []
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Recorder)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}", _Recorder.seen
    srv.shutdown()
    srv.server_close()


class TestALaneSendsWhatItsEntryAsksFor:
    """`speed` and `lanes` must measure the same request for the same backend name."""

    ENTRY = {
        "api_key_env": "BENCH_LANES_TEST_KEY",
        "headers": {"X-Lab": "lanes"},
        "request_extra": {"enable_thinking": False, "max_tokens": 1},
    }

    def test_the_key_the_headers_and_the_extras_go_out(self, recorder, monkeypatch):
        from orchestrant.benchmark.lanes import run_lanes

        url, seen = recorder
        monkeypatch.setenv("BENCH_LANES_TEST_KEY", "s3cret")
        monkeypatch.setattr("orchestrant.benchmark.lanes._serving", lambda lanes: {})
        lanes = {"keyed": (url, "m"), "bare": (url, "m")}
        report = run_lanes(lanes, "hi", 16, entries={"keyed": self.ENTRY, "bare": None})
        assert all("error" not in row for row in report["lanes"].values())

        keyed = [(h, b) for h, b in seen if h.get("Authorization")]
        bare = [(h, b) for h, b in seen if not h.get("Authorization")]
        # Each lane ran alone and together: two requests each.
        assert (len(keyed), len(bare)) == (2, 2)
        for headers, body in keyed:
            assert headers["Authorization"] == "Bearer s3cret"
            assert headers["X-Lab"] == "lanes"
            assert body["enable_thinking"] is False
            # The probe's own keys win over the entry's.
            assert body["max_tokens"] == 16
        for _headers, body in bare:
            assert list(body) == [
                "model",
                "stream",
                "max_tokens",
                "temperature",
                "messages",
            ]

    def test_the_batching_probe_sends_them_too(self, recorder, monkeypatch):
        url, seen = recorder
        monkeypatch.setenv("BENCH_LANES_TEST_KEY", "s3cret")
        probe_batching(url, "m", "hi", 16, entry=self.ENTRY)
        assert [h["Authorization"] for h, _ in seen] == ["Bearer s3cret"] * 2

    def test_a_missing_key_stops_the_run_and_names_the_variable(
        self, recorder, monkeypatch
    ):
        url, seen = recorder
        monkeypatch.delenv("BENCH_LANES_TEST_KEY", raising=False)
        with pytest.raises(SystemExit, match="BENCH_LANES_TEST_KEY"):
            stream_once(url, "m", "hi", entry=self.ENTRY)
        assert seen == []

    def test_a_backend_name_resolves_to_its_entry_and_a_full_spec_to_none(self):
        from orchestrant.benchmark.lanes import lane_entry

        assert lane_entry("x=http://h:1,model=m") is None
        entry = lane_entry("geniex-npu")
        assert entry is not None and entry["base_url"].startswith("http")
        assert lane_entry("not-a-backend") is None


REFUSED = {
    "error": "URLError: <urlopen error [Errno 111] Connection refused>",
    "wall_s": 0.0,
}
MEASURED = {"decode_tok_per_sec": 1.0, "tokens": 2, "ttft_s": 0.1, "wall_s": 1.0}


class TestExitStatus:
    """A probe that measured nothing exited 0, so a driver read it as a pass."""

    @pytest.fixture
    def offline(self, monkeypatch):
        from orchestrant.benchmark import client, lanes as bench_lanes

        monkeypatch.setattr(client, "run_start", lambda *a, **k: {})
        monkeypatch.setattr(bench_lanes, "_serving", lambda lanes: {})
        return bench_lanes

    @pytest.mark.parametrize(
        "argv",
        [
            ["--lanes", "x=http://127.0.0.1:9,model=m", "--no-baseline"],
            ["--batching", "--base-url", "http://127.0.0.1:9", "--model", "m"],
        ],
        ids=["lanes", "batching"],
    )
    def test_a_probe_whose_every_request_failed_exits_1(
        self, offline, monkeypatch, argv
    ):
        from orchestrant.benchmark.__main__ import main as bench_main

        monkeypatch.setattr(offline, "stream_once", lambda *a, **k: dict(REFUSED))
        monkeypatch.setattr(sys, "argv", ["orchestrant-bench"])
        assert bench_main(["lanes", *argv]) == 1

    def test_one_lane_that_answered_is_a_measurement_and_exits_0(
        self, offline, monkeypatch
    ):
        def stream(url, *a, **k):
            return dict(REFUSED if url.endswith(":9") else MEASURED)

        monkeypatch.setattr(offline, "stream_once", stream)
        lanes = ["x=http://127.0.0.1:9,model=m", "y=http://127.0.0.1:8,model=m"]
        monkeypatch.setattr(sys, "argv", ["bench_lanes.py", "--lanes", *lanes])
        assert offline.main() == 0

    def test_the_script_guard_exits_with_the_status_of_main(self, offline):
        import ast
        import pathlib

        # The .py beside the module: a compiled lanes' __file__ is its .pyd.
        path = pathlib.Path(offline.__file__).with_name("lanes.py")
        guard = ast.parse(path.read_text(encoding="utf-8")).body[-1]
        assert isinstance(guard, ast.If)
        assert [ast.unparse(s) for s in guard.body] == ["raise SystemExit(main())"]
