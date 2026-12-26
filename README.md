<div align="center">
  <a href="https://jonasheinle.de">
    <img src="https://raw.githubusercontent.com/Kataglyphis/OrchestrANT/develop/images/logo.svg" alt="An ant conducting with a baton" width="200" />
  </a>

  <h1>OrchestrANT</h1>

  <h4>Fast Python AI prototyping: cameras, language models, benchmarks.</h4>
</div>

<!-- readme-badges:start -->
<table align="center">
<tr><td align="right"><b>Build</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-x64.yml"><img alt="Linux x64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-x64.yml?branch=develop&amp;label=Linux%20x64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-arm64.yml"><img alt="Linux arm64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-arm64.yml?branch=develop&amp;label=Linux%20arm64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-gpu-inventory.yml"><img alt="Linux GPU" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-gpu-inventory.yml?branch=develop&amp;label=Linux%20GPU&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-riscv64.yml"><img alt="Linux riscv64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-riscv64.yml?branch=develop&amp;label=Linux%20riscv64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-directml.yml"><img alt="Windows DirectML" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/windows-directml.yml?branch=develop&amp;label=Windows%20DirectML&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-x64.yml"><img alt="Windows x64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/windows-x64.yml?branch=develop&amp;label=Windows%20x64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-arm64-cross.yml"><img alt="Windows arm64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/windows-arm64-cross.yml?branch=develop&amp;label=Windows%20arm64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/nightly.yml"><img alt="Nightly" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/nightly.yml?branch=develop&amp;label=Nightly&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Release</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/Kataglyphis/OrchestrANT?label=Latest%20release&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/on-request.yml"><img alt="On request" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/on-request.yml?branch=develop&amp;label=On%20request&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/release.yml"><img alt="Release" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/release.yml?branch=main&amp;label=Release&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/gpu-receipt.yml"><img alt="GPU receipt" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/gpu-receipt.yml?branch=develop&amp;label=GPU%20receipt&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Quality</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/lint-gates.yml"><img alt="Lint gates" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/lint-gates.yml?branch=develop&amp;label=Lint%20gates&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/submodule-pins.yml"><img alt="Submodule pins" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/submodule-pins.yml?branch=develop&amp;label=Submodule%20pins&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/code-quality-report.yml"><img alt="Code quality" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/code-quality-report.yml?branch=develop&amp;label=Code%20quality&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/package-license-mutations.yml"><img alt="License mutations" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/package-license-mutations.yml?branch=develop&amp;label=License%20mutations&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/quality-ratchet-mutations.yml"><img alt="Ratchet mutations" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/quality-ratchet-mutations.yml?branch=develop&amp;label=Ratchet%20mutations&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/python-static.yml"><img alt="Python static" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/python-static.yml?branch=develop&amp;label=Python%20static&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/powershell-quality.yml"><img alt="PowerShell" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/powershell-quality.yml?branch=develop&amp;label=PowerShell&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Security</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/security-audit.yml"><img alt="Security audit" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/security-audit.yml?branch=develop&amp;label=Security%20audit&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/codeql.yml?branch=main&amp;label=CodeQL&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/renovate-entrypoint.yml"><img alt="Renovate" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/renovate-entrypoint.yml?branch=develop&amp;label=Renovate&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Tools</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/ai-regression.yml"><img alt="AI regression" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/ai-regression.yml?branch=develop&amp;label=AI%20regression&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/benchmarks.yml"><img alt="Benchmarks" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/benchmarks.yml?branch=develop&amp;label=Benchmarks&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/python-refactor.yml"><img alt="Refactor preview" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/python-refactor.yml?branch=develop&amp;label=Refactor%20preview&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/retry-disk-refusal.yml"><img alt="Disk retry" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/retry-disk-refusal.yml?branch=develop&amp;label=Disk%20retry&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Community</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT"><img alt="Top language" src="https://img.shields.io/github/languages/top/Kataglyphis/OrchestrANT?style=flat-square"></a> <a href="https://www.youtube.com/channel/UC3LZiH4sZzzaVBCUV8knYeg"><img alt="YouTube" src="https://img.shields.io/badge/YouTube-Kataglyphis-FF0000?logo=youtube&amp;logoColor=white&amp;style=flat-square"></a> <a href="https://twitter.com/Cataglyphis_"><img alt="X" src="https://img.shields.io/badge/X-@Cataglyphis__-000000?logo=x&amp;logoColor=white&amp;style=flat-square"></a> <a href="https://www.paypal.com/donate/?hosted_button_id=BX9AVVES2P9LN"><img alt="Donate" src="https://img.shields.io/badge/Donate-PayPal-00457C?logo=paypal&amp;logoColor=white&amp;style=flat-square"></a></td></tr>
</table>
<!-- readme-badges:end -->

[**Docs site**](https://orchestr-ant-ion.jonasheinle.de/)

OrchestrANT is the family's Python AI package and its LLM benchmark lab. The `orchestrant`
package runs camera pipelines, detection with `yolo-monitor`,
and system and GPU metrics. Beside it live the lab (`benchmarks/` and the `orchestrant-bench`
runner) and the Flet viewer for its results. It is also the template for a new Python AI project.
Copy its `uv`/`ruff`/`ty` setup, Cython wheel build, Sphinx docs and CI wiring.

## Highlights

- **Installable packages with their own Python**: MSI, MSIX and zip for Windows x64/arm64; `.deb`, AppImage and
  tarball for Linux x86_64/arm64. Each carries the model's licence and a checked notice for every bundled component.
- **`yolo-monitor`** runs ModelANT's DEIM-D-FINE-N (Apache-2.0) on the CPU, CUDA, DirectML or AMD's MIGraphX, through
  OxidANT's Rust engine or Python's; `--self-test` needs no camera.
- **`orchestrant-bench`** measures throughput, time-to-first-token, decode rate and correctness of any OpenAI-compatible endpoint.
- **GPU monitoring for two vendors** through one `GPUProbe`: NVML for NVIDIA, ADL or amdgpu sysfs for AMD.
- **The shipped wheels compile every module with Cython**; the free-threaded wheel runs them with the GIL off.
- **Static analysis is a gate**: ruff, ty, bandit, vulture and codespell fail CI on any finding.

## Quick start

```bash
git clone --recurse-submodules --branch develop https://github.com/Kataglyphis/OrchestrANT.git
cd OrchestrANT
python third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py --lock resources/models/models.lock   # once: the model
uv run --extra app yolo-monitor --self-test    # one inference on a blank frame, a JSON report
```

The packages, the library install, a camera, the tests and the development setup:
[docs/source/getting-started.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/getting-started.md).

## Documentation

| Topic | Read |
| --- | --- |
| Packages, library, demos, tests, development | [getting-started.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/getting-started.md) |
| The package, `yolo-monitor`, the model | [overview.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/overview.md#yolo-monitor) |
| GPU package candidates | [Getting started](https://orchestr-ant-ion.jonasheinle.de/getting-started.html#windows-directml-candidate) |
| Renovate | [getting-started.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/getting-started.md#development-setup) |
| Language models: the `orchestrant-*` CLIs | [language-models.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/language-models.md) |
| `orchestrant-bench`, the LLM endpoint runner | [benchmark.rst](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/benchmark.rst) |
| System and GPU monitoring | [monitoring.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/monitoring.md) |
| The LLM benchmark lab: tools, results, the gateway | [benchmarks/README.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/README.md) |
| The lab's roadmap | [llm-benchmark-roadmap.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/docs/llm-benchmark-roadmap.md) |
| Connecting a model to the NAS | [nas-document-ai.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/docs/nas-document-ai.md) |
| The model weights and their lock | [resources/models/README.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/resources/models/README.md) |
| Quality reports, Ruff, ty, PowerShell checks | [quality tooling](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/code-quality-tooling.md) |
| Measurements, traps, the lab's sandbox | [development.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/development.md) |
| CI lanes, wrappers and the Windows lanes | [ci.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/ci.md) |
| Rules and commands for agents and contributors | [AGENTS.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/AGENTS.md) |
| Known work | [BACKLOG.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/BACKLOG.md) |
| Changes | [CHANGELOG.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/CHANGELOG.md) |

## Contributing and contact

OrchestrANT is one of the [Kataglyphis repositories](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/repository-family.md),
which share one way to contribute and one contact. Licence: MIT, see [LICENSE](https://github.com/Kataglyphis/OrchestrANT/blob/develop/LICENSE).
