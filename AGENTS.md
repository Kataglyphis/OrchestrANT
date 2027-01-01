# AGENTS.md

Rules and commands for agents and contributors in OrchestrANT. The linked pages hold the why.

## 1. What this project is

Four things in one repository, never split: an AI orchestration package, the family's LLM benchmark
lab, the template for new Python AI projects, and the lab's Flet viewer. It is Python, managed with `uv`. The lanes test only the hub's `PYTHON_VERSION`
(`third_party/ANTfrastructure/linux/scripts/01-core/versions.env`). The distribution is `OrchestrANT`;
the importable package is `orchestrant`, and nothing may derive one from the other.

| Path | What lives there |
| --- | --- |
| `orchestrant/` | The package: `pipeline/`, `yolo/` (the app `orchestrant`, also `yolo-monitor`), `monitoring/`, `smoke/`, `benchmark/`, `genai/`, `documents/`, `engines.py`, `oxidant.py` |
| `native/` | `orchestrant_oxidant`, the PyO3 module `orchestrant._oxidant` over OxidANT |
| `bench/`, `build_support/` | Hot-path timings; the hub's wheel build |
| `benchmarks/`, `frontend/` | The LLM benchmark lab and its Flet viewer |
| `tests/`, `examples/`, `resources/models/` | Tests; example scripts; the model locks |
| `scripts/linux/`, `scripts/windows/` | Thin wrappers over hub drivers, and this repo's own scripts |
| `*.allow` | The ratchets' freeze files: retire a row by splitting the code, never by raising it |
| `third_party/` | `ANTfrastructure/` the hub, `OxidANT/` the Rust engine, `ANThology/` the window's widgets, `Kataglyphis/` the owner's profile |

Every path: [overview § Repository layout](docs/source/overview.md#repository-layout).

## 2. What ANTfrastructure owns — links only

Start at the hub's [INDEX](third_party/ANTfrastructure/docs/INDEX.md): it maps each topic to its page.
Follow the [rules for every family repository](third_party/ANTfrastructure/AGENTS.md#rules-for-every-family-repository):
reuse the hub first, one-line why-comments, `rg`, PRs against `develop`, Renovate, local runs in the image.

| Topic | Where |
| --- | --- |
| Wiring this repo to the hub; the bootstrap copies | [adopting-in-a-new-project](third_party/ANTfrastructure/docs/adopting-in-a-new-project.md), [shared config](third_party/ANTfrastructure/shared/config/README.md) |
| Python CI lanes, the uv traps, the Windows build driver | [python-ci](third_party/ANTfrastructure/docs/python-ci.md) |
| The installable packages and `packaging/app.json` | [python-app-bundles](third_party/ANTfrastructure/docs/python-app-bundles.md) |
| Container builds | [Linux](third_party/ANTfrastructure/docs/linux-build-basics.md), [Linux on Windows](third_party/ANTfrastructure/docs/linux-containers-on-windows.md), [Windows](third_party/ANTfrastructure/docs/windows-builds.md) |
| Branches, CI rounds, releases | [branch-and-release-strategy](third_party/ANTfrastructure/docs/branch-and-release-strategy.md), [ci-build-triggers](third_party/ANTfrastructure/docs/ci-build-triggers.md) |
| Dependency upgrades | [dependency-updates](third_party/ANTfrastructure/docs/dependency-updates.md) |

- `scripts/linux/` holds wrappers: change behaviour in the hub driver ([`ci.md` § The wrappers](docs/source/ci.md#the-wrappers)).
- `build_support/kataglyphis_wheel.py`, `scripts/windows/Resolve-BuildModule.ps1` and `scripts/linux/lib/antfrastructure.sh` are hub copies: change the hub, then copy.
- Add no local PowerShell module and no local x64 build script.
- Launch the Windows scripts with `pwsh`, never `powershell`: every hub module needs PowerShell 7.
- Push a hub change a workflow needs before the consumer change: workflows use the hub's actions at `@develop`.

## 3. Critical invariant: submodule pins

Builds are supported only against the recorded gitlinks; `git submodule update --checkout --recursive` restores them. If you want a drifted submodule, update
the gitlink and fix the fallout in the same change. `lint-gates.yml` checks the pins.

What crosses the hub pin, each with its gate:

- The `ruff`, torch, torchvision and onnxruntime-genai versions: the consumer-pins gate compares them with `versions.env`. Commit a new hub gitlink before Renovate moves torch.
- The tools prompt `benchmarks/prompts/tool-disambiguation.md` (CRLF, `-text`): the hub's gateway registry pins its sha256; `tests/unit/benchmark/test_serving_evidence.py` holds it.
- What `orchestrant/benchmark/gateway.py` reads from the gateway: `tests/unit/benchmark/test_bench_gateway.py` (`TestAgreesWithTheHub`).
- The CI image tag: the CI image ref gate holds every workflow literal to it.
- The hub's `backends.json`: a bump can move what a `--backend` name measures.

## 4. Pitfalls specific to this project

Each rule's why: [`development.md`](docs/source/development.md), unless another page is named.

- CI proves every package with `yolo-monitor --self-test`. Its JSON report stays last, between bare `{` and `}` lines, with `"ok": true`.
- The self-test names `onnxruntime_module` (inside the package) and `registered_plugin_eps`. It finds files through `orchestrant/paths.py`, never the checkout.
- Every user interface is Flet and is called OrchestrANT. Its icon is `images/logo.png`.
- After a new logo, run `scripts/app_icons.py`.
- Keep the `app` extra's conflicts with the `ml-ai*` extras.
- The model's file name lives only in `models.lock`; code calls `orchestrant.paths.default_model_name()`.
- Edit the COCO names in the hub, never the synced copy here.
- Fetch the model only with the hub's `fetch-data-lock.py`; never track it. A new model goes into ModelANT.
- Never edit `packaging/THIRD-PARTY-NOTICES.txt`; generate or `refresh` it. A new native binary needs a row in `packaging/third-party-native.toml`.
- Move the inference contract pin only in `scripts/linux/ai-regression.lock`; re-record the golden only on purpose ([overview § The model](docs/source/overview.md#the-model)).
- Keep value checks out of the named-layout decode path.
- Change the MIGraphX policy in the hub, never in `orchestrant/_hub/` ([getting started](docs/source/getting-started.md#amds-migraphx-plugin)).
- Register MIGraphX once, never unregister it, never fall back from a set `$ORT_AMDGPU_EP_ROOT`. A new branch gets a test and an `amd.*` recipe.
- `ci_tests.sh` and `ci_static_analysis.sh` export `PACKAGE_NAME=orchestrant`; without it they check nothing.
- Keep `STATIC_ANALYSIS_EXTRA_PATHS` and `BANDIT_EXCLUDES` equal to `ExtraPaths` and `BanditExcludes` in `scripts/windows/python-ci.psd1`.
- Call hub drivers through `antfrastructure_exec`; it exports `WORKSPACE_ROOT`.
- Add `platform_machine != 'riscv64'` to every non-riscv64 environment row.
- A fix the hub's image build needs goes to `develop`, which the image builds.
- Change a lab lane's model in the hub's `backends.json`; compare reports by recorded `model`.
- Take the gateway `down` before a direct lab campaign and `up` after it.
- `lab-raw-*` is not byte-transparent: the gateway re-encodes bodies ([benchmarks](benchmarks/README.md)).
- A comment edit in a lab tool changes `tool_sha256`. `bench_coding._nproc_ceiling` never trusts a `/proc` census alone.
- A nested `python -m pytest` in `benchmarks/tests` loads no plugins; name one with `-p`.
- Module-level mutable state needs a lock or atomic, and a case in `tests/unit/test_thread_safety.py`.
- Every test must pass on the compiled wheel; hide a wheel with a finder that raises.
- Compiled Flet handlers take one argument; the viewer draws from a `page.run_thread` pump.
- Tooling that globs `orchestrant/` skips the Cython `.c` files.
- Keep `pythonpath = ["."]` in `pyproject.toml`; add no `__init__.py` directly under `tests/`.
- Bump the viewer's Flet pin in the `frontend` extra, `uv.lock` and `benchmarks.yml` together.
- GPU monitoring adds no `pyadl`.
- `seed`, `json_schema` and `stop` must reach GenAI. Schema tests assert `json_schema_unsupported`, never skip ([language models](docs/source/language-models.md)).
- `orchestrant-serve` binds loopback; keep its 8-handler bound, 30 s socket timeout and per-request cancel.
- Untrusted text reaches a model only through `orchestrant/genai/untrusted.py`. Answers trigger no action.
- The document commands open no connection and write nothing. Keep `orchestrant/documents/extract.py` free of third-party imports.
- A new branch in `orchestrant/genai/` or `orchestrant/yolo/core/`, or a new lab verdict rule, gets a test and a mutation recipe.
- GPU workflows: profiling stays off by default, uploads are never overwritten, a failed row skips no other row's checks.

## 5. Build, run, test

"CI image" means `bash scripts/linux/run-in-container.sh <command>` ([sccache](third_party/ANTfrastructure/docs/sccache-standard.md)).

| Task | Command | Runs in |
| --- | --- | --- |
| Environment | `uv sync --extra pytorch-cpu --extra test` | host |
| Tests, coverage (needs GenAI, model) | `bash scripts/linux/ci_tests.sh` | CI image |
| Static analysis | `bash scripts/linux/ci_static_analysis.sh` | CI image |
| Docs | `bash scripts/linux/ci_build_docs.sh` | CI image |
| Wheel and sdist | `bash scripts/linux/ci_packaging.sh` | CI image |
| Lint gates | `bash scripts/linux/run-lint-gates.sh` | CI image |
| Quality report | `bash scripts/linux/quality-report.sh --compare previous-develop` | host |
| Dependency report | `bash scripts/linux/renovate-local.sh` | host |
| CI image tag | `bash scripts/linux/ci-image-ref.sh` (`--windows`, `--windows-arm64`) | host |
| Lab gateway | `bash scripts/linux/serve-stack.sh up` (or `keys`, `status`, `reload`, `down`) | WSL |
| Windows x64 build | `pwsh -NoProfile -File .\third_party\ANTfrastructure\windows\scripts\python\Invoke-PythonCiBuild.ps1` | `:winamd64` image |
| Windows arm64 build | `pwsh -NoProfile -File .\scripts\windows\Build-WindowsArm64.ps1` | `:winarm64` image |
| PowerShell lint | `pwsh -NoProfile -File .\scripts\windows\Invoke-Lint.ps1` | Windows host |

- Set the hooks once per clone: `git config core.hooksPath "$PWD/third_party/ANTfrastructure/shared/linux/templates/git-hooks"`.
- Run `pre-commit run --all-files` by hand; pre-commit cannot install beside `core.hooksPath`.
- Fix a regressed quality verdict on `develop`, or record it in `BACKLOG.md`, before feature work.
- Run `quality-report.sh --perf-host` as a `systemd-run --user` unit; it refuses a busy host.
- Bump the version in `VERSION.txt`, never in `pyproject.toml`.
- Push and PR run the gates and one Linux leg; `nightly.yml` the rest.
- `[ci arm64]`, `[ci riscv64]`, `[ci windows]` or `[ci all]` add lanes. `main` releases.
- A change adds a file to `changelog.d/` and leaves `CHANGELOG.md` alone ([how](third_party/ANTfrastructure/docs/changelog-entries.md)).

Console scripts: `orchestrant` (older name `yolo-monitor`), `orchestrant-smoke`, `orchestrant-bench`, `orchestrant-chat`,
`orchestrant-serve`, `orchestrant-text`, `orchestrant-docs`. Workflows, each described in
[`ci.md`](docs/source/ci.md): `linux-x64.yml`, `linux-arm64.yml`, `linux-riscv64.yml`,
`windows-x64.yml`, `windows-arm64-cross.yml`, `lint-gates.yml`,
`benchmarks.yml`, `ai-regression.yml`, `package-license-mutations.yml`,
`quality-ratchet-mutations.yml`, `code-quality-report.yml`,
`security-audit.yml`, `python-refactor.yml`,
`on-request.yml`, `release.yml`, `retry-disk-refusal.yml`, `linux-gpu-inventory.yml`,
`windows-directml.yml`. Also `gpu-receipt.yml`, `nightly.yml`, `release-rehearsal.yml`, `codeql.yml`.

## 6. Docs owned by this repo

`run-lint-gates.sh` holds this file to the tree: fix a finding by naming the thing.
Update the docs in the same PR as the behaviour. The site is <https://orchestr-ant-ion.jonasheinle.de/>.

| Page | Topic |
| --- | --- |
| [`README.md`](README.md) | The front page and the package's long description: absolute links only |
| [`getting-started.md`](docs/source/getting-started.md) | Packages, the library, demos, tests, the development setup |
| [`overview.md`](docs/source/overview.md) | The package, `yolo-monitor`, the model, the extras, the layout |
| [`window.md`](docs/source/window.md) | The Flet window's pages, the assistant, its agent |
| [`language-models.md`](docs/source/language-models.md) | GenAI, the `orchestrant-*` commands, documents |
| [`benchmark.rst`](docs/source/benchmark.rst), [`benchmarks/README.md`](benchmarks/README.md), [`monitoring.md`](docs/source/monitoring.md) | The endpoint runner; the lab; system and GPU metrics |
| [`development.md`](docs/source/development.md) | The why behind § 4 |
| [`ci.md`](docs/source/ci.md) | Workflows, wrappers, Windows lanes |

A new page gets a row in the README's table. The site's sidebar follows it. Keep the theme out of uv's path sources:
`docs/Makefile` installs it, so a checkout without DocumANTation still syncs.
