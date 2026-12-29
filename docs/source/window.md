# The window

OrchestrANT's Flet window follows [OmniAccelerANT](https://github.com/Kataglyphis/OmniAccelerANT) page by page.
ANThology's Flutter widgets draw it and OxidANT's Rust code does the work. Python joins the two.

It needs a client built with ANThology's widgets ([how the packages get it](development.md#flet)). Any other client shows
the plain window with the camera alone.

## The pages

| Page | What it does | What works behind it |
| --- | --- | --- |
| Camera, *Live* | The camera's picture; the client draws the detector's boxes over it | The app's detection loop |
| Camera, *Photo* | Detects on an image file or on the two cats that come with the app | The monitor's own detector |
| Assistant, *Chat* | Talks to a language model on this device or on a server | OxidANT's text engine |
| Assistant, *Agent* | Answers with tools: camera, detections, board | OxidANT's agent loop |
| Devices | An ESP32-S3 board: connect, detections, its LED and its sensor | OxidANT's companion |
| Profiling | Frame rate, time per picture and per step, and the machine's load | `orchestrant/monitoring/` |
| About me | The owner's profile, skills and projects | The submodule `third_party/Kataglyphis` |

OmniAccelerANT's dictation and its settings for a network camera are not here.

## Its languages

The window speaks German, English and French and starts in the system's language. The legal texts are German and English:
with French the English ones open.

The code holds the English sentences. What OmniAccelerANT says too is translated in ANThology's catalogues
(`third_party/ANThology/lib/l10n`), the window's own sentences in `orchestrant/pipeline/ui/words.py`. The packages carry the
catalogues. A plain wheel has none, so there the shared sentences stay English.

The benchmark viewer speaks the same languages, and a button beside the brightness picks one. Its words are in
`frontend/frontend/words.py`, because it runs without this package. Its figures keep the decimal point of the reports.

## Its name and icon

Every window and tab of this repository is called OrchestrANT and shows `images/logo.png`. That holds for the benchmark
viewer in `frontend/` too. `scripts/app_icons.py` writes the picture for a browser tab and the `.ico` for a window on
Windows from that file, into `orchestrant/pipeline/ui/assets/`.

Linux takes both from the client. The packages' client gets them from `packaging/app.json`
([how](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/python-app-flet.md)). A client that Flet
downloads for a run from the checkout shows Flet's icon there.

## The language models

The assistant offers OxidANT's catalogue of models. A download runs in the app, is checked by SHA-256 and lands in
`$XDG_DATA_HOME/orchestrant/language-models`, on Windows in `%LOCALAPPDATA%\OrchestrANT\language-models`.
`$ORCHESTRANT_LANGUAGE_MODELS` names another folder. The packages carry the engine and no model.
`orchestrant --self-test` reports the engine as `language_models` and fails a package that lacks it.

A server is any address that speaks the OpenAI chat format, such as `orchestrant-serve`. The page asks for it only in the
desktop window and behind `--web` on this computer's own address. With `--web` on the network a stranger could otherwise
point the app at servers inside it. Settings are kept only for the desktop window, in `assistant.json` beside the models'
folder.

## The agent

The agent has five tools: `webcam_status`, `detection_history`, `clear_detection_history`, `image_detection_status` and
`esp32_status`. OxidANT defines them, runs the loop and caps it at 8 steps, 2048 tokens and 120 seconds.
`clear_detection_history` changes something, so the page asks before it runs.

A small model needs two things to use the tools. Measured once each on 2026-12-29 with Qwen3 0.6B on the CPU and three questions
about the camera, the detector and the board:

| Thinking | The rule to call a tool first | Questions with a tool call |
| --- | --- | --- |
| off | no | 0 of 3 |
| off | yes | 1 of 3 |
| on | no | 2 of 3 |
| on | yes | 3 of 3 |

Without a call the model made its answer up, such as a running camera that was off. So OrchestrANT's agent always
thinks and always gets the rule. An answer can still be wrong: with both, the model misread one of the three results.

## Where it lives

| Path | What it is |
| --- | --- |
| `orchestrant/pipeline/ui/app_view.py` | The frame, the rail and the camera and profiling pages |
| `orchestrant/pipeline/ui/pages.py`, `assistant_page.py` | The other pages |
| `orchestrant/pipeline/ui/anthology.py` | ANThology's widgets as Flet controls |
| `orchestrant/genai/assistant.py`, `models.py` | Chat, agent, settings and model downloads, without Flet |
| `orchestrant/pipeline/board.py` | The board's connection |
| `orchestrant/yolo/memory.py` | What the detector saw, for the agent and the board |
| `native/src/agent.rs`, `models.rs`, `text.rs` | The bridge to OxidANT |

`tests/unit/test_app_pages.py` presses the pages' buttons on fakes. No test talks to a real board.
