"""The assistant's page as OmniAccelerANT has it: a chat and an agent over a model of this disk or a server."""

from __future__ import annotations

import sys
from dataclasses import replace
from typing import TYPE_CHECKING, Any

import flet

from orchestrant import oxidant
from orchestrant.genai.assistant import (
    ENDPOINT,
    LOCAL,
    Agent,
    Chat,
    Settings,
    agent_source,
    chat_source,
)
from orchestrant.pipeline.ui import anthology
from orchestrant.pipeline.ui.pages import Page, small
from orchestrant.pipeline.ui.words import DOWNLOAD_PROBLEMS, RUN_PROBLEMS, problem


if TYPE_CHECKING:
    from collections.abc import Callable

    from orchestrant.genai.assistant import Source
    from orchestrant.pipeline.ui.pages import Host, Parts

CHAT, AGENT = 0, 1
# English, since the small models answer in English whatever the window's language.
CHAT_EXAMPLES = (
    "What is the capital of France?",
    "Write a haiku about a cat watching the snow.",
    "Explain in two sentences what a neural network is.",
)
AGENT_EXAMPLES = ("Is the camera running?", "What did the detector see last?")
MEGABYTE = 1_000_000
# GenAI's seeds are signed 32-bit numbers.
SEED_MAX = 2**31 - 1


def providers() -> list[str]:
    """The providers GenAI has a route to on this platform; only Windows has DirectML."""
    known = oxidant.load().genai_providers()
    return [name for name in known if name != "dml" or sys.platform == "win32"]


class ModelList:
    """The lock's models: download one, follow it, and pick the one that answers."""

    def __init__(
        self, host: Host, parts: Parts, use: Callable[[str], None], *, heading: bool
    ) -> None:
        """Rows for every model; `use` makes one the chat's."""
        self.host = host
        self.models = parts.engines.models
        self.use = use
        self.heading = heading
        self.control = flet.Column(
            spacing=12, horizontal_alignment=flet.CrossAxisAlignment.CENTER
        )
        self.bar = flet.ProgressBar()
        self.line = small("")
        self._drawn: object = None

    def refresh(self, used: str) -> None:
        """Move the bar; build the rows again only when one of them changed."""
        models, word = self.models, self.host.word
        running = models.download
        if running is not None:
            total = running.total
            self.bar.value = running.done / total if total else None
            self.line.value = word(
                "Downloading and checking: {done} of {total} MB",
                done=round(running.done / MEGABYTE),
                total=round(total / MEGABYTE) if total else "?",
            )
        shape = (
            used,
            running and running.name,
            tuple(models.installed),
            tuple(models.sizes.items()),
            models.problem,
        )
        if shape == self._drawn:
            return
        self._drawn = shape
        note = (
            "Downloaded from the release OxidANT's model lock names and checked by SHA-256 "
            "before it is unpacked."
        )
        rows: list[flet.Control] = []
        if self.heading:
            rows.append(flet.Text(word("Language models on this device"), size=20))
        rows.append(flet.Text(word(note), text_align=flet.TextAlign.CENTER))
        for name in models.names:
            rows.append(self._row(name, used))
            if running is not None and running.name == name:
                rows += [self.bar, self.line]
        if models.problem is not None:
            rows.append(
                anthology.StatusNotice(
                    lines=[word(problem(DOWNLOAD_PROBLEMS, models.problem.kind))],
                    tone="error",
                    icon=flet.Icons.ERROR_OUTLINE,
                    detail=models.problem.detail,
                )
            )
        self.control.controls = rows

    def _row(self, name: str, used: str) -> flet.Control:
        models, word = self.models, self.host.word
        size = models.sizes.get(name)
        if name in models.installed:
            told = name
        elif size is None:
            told = word("{name}: size not known yet", name=name)
        else:
            told = f"{name}: {round(size / MEGABYTE)} MB"
        return flet.Row([flet.Text(told, expand=True), self._step(name, used)])

    def _step(self, name: str, used: str) -> flet.Control:
        models, word = self.models, self.host.word
        running = models.download
        if running is not None and running.name == name:
            return flet.TextButton(
                word("Cancel download"), on_click=lambda _event: models.cancel()
            )
        if name not in models.installed:
            return flet.FilledButton(
                word("Download"),
                icon=flet.Icons.DOWNLOAD,
                disabled=running is not None,
                on_click=lambda _event: models.fetch(name),
            )
        if name == used:
            return flet.Chip(
                label=flet.Text(word("In use")), leading=flet.Icon(flet.Icons.CHECK)
            )
        return flet.OutlinedButton(word("Use"), on_click=lambda _event: self.use(name))


def _whole(text: str, top: int = SEED_MAX) -> int | None:
    """A whole number from 0 to `top`, or None."""
    text = text.strip()
    number = int(text) if text.isascii() and text.isdigit() else -1
    return number if 0 <= number <= top else None


class AssistantPage(Page):
    """A conversation, or an agent's run, and under it the model and the settings."""

    def __init__(self, host: Host, parts: Parts) -> None:
        """Each window has its own conversation and its own runs; the loaded model is shared."""
        super().__init__(host, parts)
        self.models = parts.engines.models
        self.mode = CHAT
        self.chat = Chat(parts.engines)
        self.agent = Agent(parts.engines, parts.tools)
        self.settings = Settings.read(parts.settings) if parts.settings else Settings()
        if not parts.endpoint:
            self.settings = replace(self.settings, source=LOCAL)
        self._leave = [
            changes.listen(host.redraw)
            for changes in (self.models.changes, self.chat.changes, self.agent.changes)
        ]
        # What the controls were arranged for last.
        self._arranged: tuple[bool, bool, Source, bool] | None = None

    def close(self) -> None:
        """End what runs for this window only."""
        for leave in self._leave:
            leave()
        self.chat.stop()
        self.agent.stop()

    def set_mode(self, mode: int) -> None:
        """Show the chat or the agent; :meth:`controls` builds it."""
        self.mode = mode

    def _change(self, **changed: Any) -> None:  # noqa: ANN401 -- the settings' own types
        self.settings = replace(self.settings, **changed)

    def _keep(self) -> None:
        if self.parts.settings is not None:
            self.settings.write(self.parts.settings)

    def _use(self, name: str) -> None:
        provider = self.settings.provider
        if name.endswith("-dml"):
            provider = "dml"
        elif provider == "dml":
            provider = "cpu"
        self._change(model=name, provider=provider, source=LOCAL)
        self._keep()
        self.host.redraw()

    def controls(self) -> list[flet.Control]:
        """The chip that says who answers, the notice, the conversation's card, and the settings."""
        word = self.host.word
        if not oxidant.available():
            lacking = "This install has no assistant: it lacks OxidANT's bridge."
            return [
                anthology.StatusNotice(
                    lines=[word(lacking)], icon=flet.Icons.SMART_TOY_OUTLINED
                )
            ]
        self.models.load()
        self._arranged = None
        self.list = ModelList(
            self.host, self.parts, self._use, heading=self.mode == CHAT
        )
        self.who = flet.Text("")
        self.chip = flet.Row(
            [flet.Chip(label=self.who, leading=flet.Icon(flet.Icons.MEMORY))]
        )
        self.notice = anthology.StatusNotice(
            tone="error", icon=flet.Icons.ERROR_OUTLINE, visible=False
        )
        self.panel: anthology.AgentPanel | anthology.ChatPanel = (
            self._agent_panel() if self.mode == AGENT else self._chat_panel()
        )
        self.again = flet.Row(
            [
                flet.TextButton(
                    word("New conversation"),
                    icon=flet.Icons.RESTART_ALT,
                    on_click=lambda _event: self._runs.clear(),
                )
            ],
            alignment=flet.MainAxisAlignment.END,
        )
        self.form = self._form()
        self.tile = anthology.DetailsTile(title=word("Model and settings"))
        self.refresh()
        return [self.chip, self.notice, self.panel, self.again, self.tile]

    @property
    def _runs(self) -> Chat | Agent:
        return self.agent if self.mode == AGENT else self.chat

    def _chat_panel(self) -> anthology.ChatPanel:
        return anthology.ChatPanel(
            on_send=lambda event: self.send(event.data),
            on_stop=lambda _event: self.chat.stop(),
        )

    def _agent_panel(self) -> anthology.AgentPanel:
        return anthology.AgentPanel(
            on_send=lambda event: self.send(event.data),
            on_stop=lambda _event: self.agent.stop(),
            on_approve=lambda event: self.agent.approve(event.data),
            on_deny=lambda event: self.agent.deny(event.data),
        )

    def send(self, text: str) -> None:
        """Ask the open mode's model."""
        self._keep()
        if self.mode == AGENT:
            self.agent.ask(text, self.settings)
        else:
            self.chat.send(text, self.settings)
        self.refresh()

    def refresh(self) -> None:
        """The conversation or the run, who answers, and what is in the way."""
        if not oxidant.available():
            return
        models = self.models
        if models.installed and self.settings.model not in models.installed:
            self._change(model=next(iter(models.installed)))
        source = self._source()
        closed = self._closed(source)
        self.who.value = self._answers(source, chip=True)
        self.chip.visible = bool(self.who.value)
        self.list.refresh(self.settings.model)
        self._tell_failure()
        panel = self.panel
        if isinstance(panel, anthology.AgentPanel):
            started = self.agent.run > 0
            panel.run = self.agent.run
            panel.question = self.agent.question
            panel.answered_by = self.host.word(
                "Answered by {source}", source=self._answers(self.agent.source)
            )
            panel.events = self.agent.shown()
        else:
            panel.messages = self.chat.shown()
            started = bool(panel.messages)
        panel.busy = self._runs.busy
        panel.closed = closed
        self.again.visible = started
        self._arrange(source, started=started, closed=closed is not None)

    def _arrange(self, source: Source, *, started: bool, closed: bool) -> None:
        """Put the models where they belong: in the empty conversation's place, later into the settings."""
        lists: list[flet.Control] = []
        if self.models.runs_here:
            lists.append(self.list.control)
        shape = started, closed, source, bool(lists)
        if shape == self._arranged:
            return
        self._arranged = shape
        self.tile.controls = [*(lists if started else []), self.form]
        self.panel.start = (
            None if started else self._start(source, lists, closed=closed)
        )

    def _start(
        self, source: Source, lists: list[flet.Control], *, closed: bool
    ) -> flet.Control:
        word = self.host.word
        shown: list[flet.Control] = []
        if self.mode == AGENT:
            shown += [
                flet.Text(word("Ask the agent"), size=20),
                flet.Text(
                    word(
                        "The agent reads the status of the camera, the detection and the board. "
                        "It asks before every change."
                    ),
                    text_align=flet.TextAlign.CENTER,
                ),
            ]
        shown += lists
        if not closed:
            examples = AGENT_EXAMPLES if self.mode == AGENT else CHAT_EXAMPLES
            shown += [
                small(
                    word("Answers come from {source}.", source=self._answers(source))
                ),
                flet.Text(word("Try one:")),
                flet.Row(
                    [
                        flet.Chip(
                            label=flet.Text(text),
                            on_click=lambda _event, text=text: self.send(text),
                        )
                        for text in examples
                    ],
                    wrap=True,
                    alignment=flet.MainAxisAlignment.CENTER,
                ),
            ]
        return flet.Column(
            shown,
            spacing=16,
            tight=True,
            horizontal_alignment=flet.CrossAxisAlignment.CENTER,
        )

    def _source(self) -> Source:
        if self.mode == AGENT:
            return agent_source(self.settings, self.models)
        return chat_source(self.settings)

    def _closed(self, source: Source) -> str | None:
        """Why nobody can answer yet."""
        word = self.host.word
        if source.base_url:
            return None if self.parts.endpoint else word("Download a model first")
        if self.models.runs_here is False:
            return word(
                "This install runs no local model: it has no ONNX Runtime GenAI of the chain."
            )
        ready = source.model in self.models.installed
        return None if ready else word("Download a model first")

    def _answers(self, source: Source, *, chip: bool = False) -> str:
        """`source` in words, or for the chip GenAI's own way to say it."""
        word = self.host.word
        if source.base_url:
            return (
                ""
                if chip
                else word(
                    "the endpoint {url} ({model})",
                    url=source.base_url,
                    model=source.server_model,
                )
            )
        if chip:
            named = f"genai on {source.provider}"
            return f"{named} · {source.model}" if source.model else named
        return word("{name} on this device", name=source.model)

    def _tell_failure(self) -> None:
        failure = self._runs.failure
        self.notice.visible = failure is not None
        if failure is not None:
            self.notice.lines = [self.host.word(problem(RUN_PROBLEMS, failure.kind))]
            self.notice.detail = failure.detail

    def _field(
        self,
        label: str,
        value: str,
        changed: Callable[[str], None],
        *,
        lines: int = 1,
        secret: bool = False,
    ) -> flet.TextField:
        return flet.TextField(
            label=self.host.word(label),
            value=value,
            password=secret,
            multiline=lines > 1,
            min_lines=lines,
            max_lines=lines,
            on_change=lambda event: changed(event.control.value or ""),
        )

    def _form(self) -> flet.Column:
        """The settings; each change counts from the next message on."""
        word, now = self.host.word, self.settings
        self.source_fields = flet.Column(spacing=12)
        self._source_fields()
        fields: list[flet.Control] = []
        if self.parts.endpoint:
            fields.append(
                flet.SegmentedButton(
                    segments=[
                        flet.Segment(value=ENDPOINT, label=flet.Text(word("Endpoint"))),
                        flet.Segment(value=LOCAL, label=flet.Text(word("Local model"))),
                    ],
                    selected={now.source},
                    on_change=self._chose_source,
                )
            )
        fields += [
            self.source_fields,
            self._field("System prompt", now.system, lambda v: self._change(system=v)),
            anthology.DetailsTile(title=word("Advanced"), controls=self._advanced()),
            self._field(
                "JSON schema for the answer (empty: free text)",
                now.json_schema,
                lambda v: self._change(json_schema=v.strip()),
                lines=4,
            ),
            self._field(
                "Stop strings, one per line",
                "\n".join(now.stop),
                lambda v: self._change(stop=tuple(filter(None, v.split("\n")))),
                lines=2,
            ),
        ]
        return flet.Column(fields, spacing=12)

    def _chose_source(self, event: Any) -> None:  # noqa: ANN401 -- a flet.Event
        chosen = next(iter(event.control.selected), self.settings.source)
        self._change(source=chosen)
        self._source_fields()
        self.refresh()

    def _source_fields(self) -> None:
        now = self.settings
        if now.source == LOCAL:
            offered = [flet.DropdownOption(key=p, text=p) for p in providers()]
            self.source_fields.controls = [
                flet.Dropdown(
                    label=self.host.word("Execution provider"),
                    value=now.provider,
                    options=offered,
                    on_select=self._chose_provider,
                )
            ]
            return
        self.source_fields.controls = [
            self._field(
                "Base URL (without /v1)",
                now.base_url,
                lambda v: self._change(base_url=v.strip()),
            ),
            self._field(
                "Model",
                now.server_model,
                lambda v: self._change(server_model=v.strip()),
            ),
            self._field(
                "API key", now.api_key, lambda v: self._change(api_key=v), secret=True
            ),
        ]

    def _chose_provider(self, event: Any) -> None:  # noqa: ANN401 -- a flet.Event
        self._change(provider=event.control.value)
        self.refresh()

    def _advanced(self) -> list[flet.Control]:
        now = self.settings

        def number(name: str, *, least: int = 0) -> Callable[[str], None]:
            def changed(text: str) -> None:
                value = _whole(text)
                # Anything else keeps the last valid number.
                if value is not None and value >= least:
                    self._change(**{name: value})

            return changed

        def seed(text: str) -> None:
            if not text.strip():
                self._change(seed=None)
            else:
                number("seed")(text)

        return [
            self._field(
                "Maximum new tokens",
                str(now.max_new_tokens),
                number("max_new_tokens", least=1),
            ),
            *self._slider("Temperature", "temperature", 0.0, 1.5, 30),
            self._field("Top-k (0 keeps every token)", str(now.top_k), number("top_k")),
            *self._slider("Top-p", "top_p", 0.05, 1.0, 19),
            self._field(
                "Seed (empty: a fresh answer each time)",
                "" if now.seed is None else str(now.seed),
                seed,
            ),
        ]

    def _slider(
        self, label: str, name: str, least: float, most: float, steps: int
    ) -> list[flet.Control]:
        def told(value: float) -> str:
            return f"{self.host.word(label)}: {self.host.figure(f'{value:.2f}')}"

        line = flet.Text(told(getattr(self.settings, name)))

        def moved(event: Any) -> None:  # noqa: ANN401 -- a flet.Event
            self._change(**{name: round(event.control.value, 2)})
            line.value = told(event.control.value)

        return [
            line,
            flet.Slider(
                min=least,
                max=most,
                divisions=steps,
                value=getattr(self.settings, name),
                on_change=moved,
            ),
        ]
