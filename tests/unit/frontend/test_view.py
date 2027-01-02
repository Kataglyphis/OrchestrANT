"""The Flet page, built without a client: what each card shows, and when it is left out.

Flet controls are plain Python objects, so the whole page is built and read here;
the Reflex page could only be checked by compiling it. Skipped where Flet is not
installed (the free-threaded and riscv64 legs sync only the `test` extra).
"""

from __future__ import annotations

import dataclasses
import json
import re
import types
from pathlib import Path
from typing import Any

import pytest


ft = pytest.importorskip("flet")

from frontend.frontend import __main__ as entry  # noqa: E402
from frontend.frontend import benchmark_data, lab_cards, lab_data, words  # noqa: E402
from frontend.frontend import benchmarks as page  # noqa: E402


def walk(node: Any) -> list[Any]:
    """Every control under `node`, depth first, through content, controls, rows, cells."""
    found: list[Any] = []
    if isinstance(node, (list, tuple)):
        for item in node:
            found += walk(item)
    elif isinstance(node, ft.BaseControl):
        found.append(node)
        for field in dataclasses.fields(node):
            if not field.name.startswith("_") and field.name != "parent":
                found += walk(getattr(node, field.name))
    return found


def texts(node: Any) -> list[str]:
    return [c.value for c in walk(node) if isinstance(c, ft.Text)]


def result(**fields):
    row = {
        "prompt_index": 0,
        "prompt_preview": "Explain a mutex",
        "prompt_tokens": 20,
        "completion_tokens": 100,
        "tokens_per_sec": 50.0,
        "latency_s": 2.0,
        "answered": True,
        "wall_s_to_answer": 2.0,
        "ttft_s": 0.2,
        "cpu_percent": 40.0,
        "ram_used_gb": 4.0,
        "lane_cores": 1.5,
    }
    row.update(fields)
    return row


def speed_run(label, overall, **fields):
    config = {
        "label": label,
        "kind": "throughput",
        "backend": "geniex-cpu",
        "config": {"max_tokens": 256, "extra_params": {"num_ctx": 8192}},
        "results": [result(), result(prompt_index=1, error="HTTP 500")],
        "speed": {"overall_tok_s": overall, "ttft_s": 0.2, "decode_tok_s": 55.0},
        "runtime": {"server": "ollama", "version": "0.12.3", "verified": True},
    }
    config.update(fields)
    return config


def full_manifest():
    """One of everything the page draws: hardware, a failed check, a score, a contract."""
    correctness = {
        "integrity": {"score": 1, "total": 2},
        "items": [
            {
                "kind": "integrity",
                "expected": "4",
                "answer_preview": "4",
                "correct": True,
            },
            {
                "kind": "integrity",
                "expected": "9",
                "answer_preview": "7",
                "correct": False,
            },
        ],
    }
    contract = {
        "label": "v070-cpu",
        "kind": "bench_contract",
        "unscored": [
            {
                "label": "geniex-cpu",
                "model": "m",
                "checks": [{"id": "t0", "answer": "yes"}],
            }
        ],
    }
    coding = {
        "label": "coding",
        "kind": "bench_coding",
        "scored": [{"label": "qwen", "passed": 8, "total": 10, "effective_k": 8}],
    }
    return {
        "title": "GenieX lanes",
        "model": "qwen3",
        "generated": "2026-10-19",
        "host_hardware": {"os": "Linux", "cpu_model": "x", "incomplete": ["gpu"]},
        "configs": [
            speed_run("ctx8192_tok256", 20.0, correctness=correctness),
            speed_run("ctx4096_tok256", 10.0),
            coding,
            contract,
        ],
    }


def test_every_card_renders_from_a_full_manifest():
    shown = texts(page.Viewer(full_manifest()).controls())
    for title in (
        "Hardware",
        "Correctness: Degraded — 1/2 integrity answers",
        "Scored runs — coding and tool calling",
        "Config Comparison",
        "Answers, load and energy",
        "Serving runtime",
        "Server contract",
        "Overall tok/s (whole request)",
        "Drill Down",
    ):
        assert title in shown
    assert "FAIL" in shown
    assert "8/10 = 80% [49–94%]" in shown
    assert any(t.startswith("Incomplete host record — missing: gpu") for t in shown)


def test_cards_without_data_are_left_out():
    shown = texts(page.Viewer({"configs": [speed_run("only", 5.0)]}).controls())
    assert "Correctness: not checked" in shown
    for absent in (
        "Hardware",
        "Scored runs — coding and tool calling",
        "Server contract",
    ):
        assert absent not in shown


def test_every_table_row_has_a_cell_per_column():
    # Flutter asserts this when it lays a DataTable out, long after Python built it.
    viewer = page.Viewer(full_manifest())
    viewer.select(0)
    tables = [c for c in walk(viewer.controls()) if isinstance(c, ft.DataTable)]
    assert len(tables) >= 8
    for grid in tables:
        assert all(len(row.cells) == len(grid.columns) for row in grid.rows)


def test_bars_scale_to_the_largest_value():
    spec = next(s for s in page.CHARTS if s[1] == "tokens_per_sec")
    card = page.chart_card(full_manifest()["configs"], spec)
    bars = [c.value for c in walk(card) if isinstance(c, ft.ProgressBar)]
    assert bars == [1.0, 0.5]
    assert "20.0 tok/s" in texts(card)


def test_a_metric_no_run_recorded_says_so_rather_than_drawing_zero():
    spec = next(s for s in page.CHARTS if s[1] == "gpu_utilization_percent")
    card = page.chart_card(full_manifest()["configs"], spec)
    assert not [c for c in walk(card) if isinstance(c, ft.ProgressBar)]
    assert any(
        t.startswith("No run recorded gpu_utilization_percent") for t in texts(card)
    )


def test_selecting_a_run_opens_and_closes_its_drill_down():
    viewer = page.Viewer(full_manifest())
    redraws = []
    viewer.on_change = lambda: redraws.append(viewer.selected)
    assert "Per-Prompt Results" not in texts(viewer.drill)
    viewer.select(0)
    shown = texts(viewer.drill)
    assert {"Per-Prompt Results", "Errors", "#1: HTTP 500", "num_ctx"} <= set(shown)
    viewer.select(0)
    assert "Per-Prompt Results" not in texts(viewer.drill)
    assert redraws == [0, -1]


def test_the_open_runs_button_is_the_filled_one():
    viewer = page.Viewer(full_manifest())
    viewer.select(1)
    buttons = [
        c
        for c in walk(viewer.drill)
        if isinstance(c, (ft.FilledButton, ft.OutlinedButton))
    ]
    assert [type(b) is ft.FilledButton for b in buttons] == [False, True, False, False]


def test_a_missing_manifest_is_a_state_not_a_crash(tmp_path):
    manifest, error = page.load_manifest(tmp_path / "absent.json")
    assert manifest == {}
    assert error.startswith(str(tmp_path / "absent.json"))
    shown = texts(page.error_view(error))
    assert "Failed to load benchmark data" in shown
    assert any(page.MANIFEST_ENV in t for t in shown)


def test_a_manifest_that_is_not_an_object_is_an_error(tmp_path):
    path = tmp_path / "list.json"
    path.write_text(json.dumps([1, 2]), encoding="utf-8")
    assert page.load_manifest(path) == ({}, f"{path}: not a manifest (a JSON object)")


def test_the_web_server_builds_its_app():
    # flet-web before 1.0.5 passes openapi_prefix, which FastAPI 0.145 removed; --web then dies on start.
    fastapi_app = pytest.importorskip("flet_web.fastapi")
    fastapi_app.FastAPI()


@pytest.mark.parametrize(
    ("argv", "view", "port"),
    [([], "FLET_APP", 0), (["--web", "--port", "8550"], "WEB_BROWSER", 8550)],
)
def test_the_command_line_picks_window_or_browser(monkeypatch, argv, view, port):
    calls = []
    monkeypatch.setattr(
        entry.ft, "run", lambda target, **kw: calls.append((target, kw))
    )
    entry.cli(argv)
    assert calls == [
        (
            page.main,
            {
                "view": getattr(ft.AppView, view),
                "port": port,
                "assets_dir": str(page.ASSETS),
                "no_cdn": True,
            },
        )
    ]
    assert (page.ASSETS / "favicon.png").is_file()


class FakePage(types.SimpleNamespace):
    """What `main` touches of a page, without a client."""

    def __init__(self, *, web: bool = True) -> None:
        """No control yet."""
        super().__init__(web=web, window=types.SimpleNamespace(), controls=[], drawn=0)

    def update(self) -> None:
        self.drawn += 1


@pytest.mark.parametrize("web", [False, True])
def test_the_viewer_carries_the_repositorys_name(monkeypatch, web):
    """The window has the ant's icon too; a tab takes favicon.png from the assets."""
    fake = FakePage(web=web)
    monkeypatch.setattr(page, "load_manifest", lambda _path: ({}, "no manifest"))
    monkeypatch.setattr(page, "system_language", lambda: "en")
    page.main(fake)
    assert fake.title == "OrchestrANT – LLM benchmarks"
    assert vars(fake.window) == ({} if web else {"icon": "orchestrant.ico"})
    assert texts(fake.controls)[:2] == ["OrchestrANT", "LLM benchmarks"]


def test_a_reader_picks_the_language_and_the_open_run_stays(monkeypatch):
    fake = FakePage()
    monkeypatch.setattr(page, "load_manifest", lambda _path: (full_manifest(), ""))
    monkeypatch.setattr(page, "system_language", lambda: "de")
    page.main(fake)
    assert fake.title == "OrchestrANT – LLM-Benchmarks"
    assert "Vergleich der Konfigurationen" in texts(fake.controls)
    first = next(c for c in walk(fake.controls) if isinstance(c, ft.OutlinedButton))
    first.on_click(None)
    assert "Ergebnisse je Prompt" in texts(fake.controls)
    choices = {
        c.content: c for c in walk(fake.controls) if isinstance(c, ft.PopupMenuItem)
    }
    assert list(choices) == ["Deutsch", "English", "Français"]
    choices["Français"].on_click(None)
    assert fake.title == "OrchestrANT – Benchmarks de LLM"
    assert {"Résultats par prompt", "GenieX lanes"} <= set(texts(fake.controls))
    assert fake.drawn == 3


def said(node):
    """Every text and tooltip under `node`."""
    tips = [getattr(c, "tooltip", None) for c in walk(node)]
    return {str(value) for value in [*texts(node), *tips] if value}


# Names, units and abbreviations that read the same in every language.
SAME = {
    "#", "PT", "CT", "T/s", "OK", "ok", "W", "J/tok", "J/tok net", "TTFT (s)", "RAM (GB)",
    "CPU %", "CPU%", "GPU %", "GPU%", "CPU", "RAM", "OS", "num_ctx", "max_tokens", "Prefill",
    "Prompt", "Hardware", "Benchmark", "Lane", "Score", "Decode", "Decode tok/s", "Total (s)",
    "det.", "Architecture", "Container", "Net",
}  # fmt: skip


@pytest.mark.parametrize("language", ["de", "fr"])
def test_nothing_of_the_page_stays_english(language):
    """What is left unchanged comes from the manifest or reads the same everywhere."""
    manifest = full_manifest()
    manifest["configs"][0]["results"][0].update(
        {"answered": False, "thinking_char_share": 0.0, "completion_tokens": 9}
    )

    def shown(code):
        viewer = page.Viewer(manifest, code)
        viewer.select(0)
        with words.speaking(code):
            return said([viewer.controls(), page.error_view("x: not found")])

    kept = shown("en") & shown(language) - SAME
    data = json.dumps(manifest, ensure_ascii=False)
    # A figure, or a word the manifest holds.
    left = {
        text for text in kept if re.search(r"[A-Za-z]{2}", text) and text not in data
    }
    assert left <= {
        "x: not found",
        "#1: HTTP 500",
        "ollama 0.12.3",
        "? GB",
        "4.0 GB",
        *(f"{rate} tok/s" for rate in ("55.0", "20.0", "10.0")),
    }


def test_every_header_and_chart_has_a_translation():
    """The constants stay English in the code; the table and the chart translate them."""
    headers = [
        value
        for module in (page, lab_cards)
        for name, value in vars(module).items()
        if name.endswith("_HEADERS")
    ]
    assert len(headers) == 6
    named = {part for table in headers for pair in table for part in pair if part}
    named |= {title for title, *_ in page.CHARTS}
    assert named - words.SAID.keys() <= SAME


def test_each_translation_keeps_the_figures():
    for table in (words.SAID, words.TOLD):
        for english, (german, french) in table.items():
            names = sorted(re.findall(r"{(\w+)}", english))
            for text in (german, french):
                assert sorted(re.findall(r"{(\w+)}", text)) == names, english


def test_two_readers_do_not_share_a_language():
    with words.speaking("de"):
        with words.speaking("fr"):
            assert words.word("Value") == "Valeur"
        assert words.word("Value") == "Wert"
    assert words.word("Value") == "Value"


@pytest.mark.parametrize(
    ("system", "language"),
    [
        ("de_AT", "de"),
        ("German_Germany", "de"),
        ("fr_FR", "fr"),
        ("French_Canada", "fr"),
        ("en_US", "en"),
        (None, "en"),
    ],
)
def test_the_viewer_starts_in_the_systems_language(monkeypatch, system, language):
    monkeypatch.setattr(words.locale, "getlocale", lambda: (system, "UTF-8"))
    assert words.system_language() == language


def _data_sentences():
    """What the data modules themselves say, from their own functions."""
    drift = {"available": True, "idle_drift_w": 0.42}
    energies = [
        None,
        {"available": False},
        {"available": True},
        drift | {"net_reliable": None},
        drift | {"net_reliable": True},
        drift | {"net_reliable": False},
    ]
    for energy in energies:
        for netted in (True, False):
            state = lab_data.net_reliability(energy, netted=netted)
            yield from (state["net_text"], state["net_note"])
    yield lab_data.runtime_label(None)
    contract = {
        "label": "c",
        "kind": "bench_contract",
        "unscored": [
            {"label": "npu", "checks": [{"id": "a", "answer": "yes"}]},
            {"label": "cpu", "checks": [{"id": "b", "answer": "no"}]},
        ],
    }
    grid = lab_data.contract_table([contract])
    yield from (text for col in grid["columns"] for text in (col["title"], col["tip"]))
    yield from (cell["tip"] for row in grid["rows"] for cell in row[1:])
    for verified in (True, False):
        config = {"label": "r", "runtime": {"server": "x", "verified": verified}}
        yield lab_data.runtime_rows([config])[0]["seen"]
    for score in (2, 1, 0):
        gate = {"score": score, "total": 2}
        config = {"correctness": {"integrity": gate, "capability": gate, "items": []}}
        summary = benchmark_data.correctness_summary([config])
        yield from (summary["headline"], summary["capability"])
    for row in benchmark_data.hardware_rows({"gpu": {"vendor": "amd"}}):
        yield row["label"]
        yield row["value"]
    yield page.load_manifest(Path(__file__).parent / "none.json")[1]


@pytest.mark.parametrize("language", ["de", "fr"])
def test_the_data_modules_sentences_are_known(language):
    """Reworded there, a sentence would show English here."""
    with words.speaking(language):
        english = {text for text in _data_sentences() if words.told(text) == text}
    figures = {"-", "?", "AMD", "OS", "CPU", "RAM", "GPU", "? GB", "Correct"}
    assert {t for t in english - figures - SAME if t and "none.json" not in t} == set()
