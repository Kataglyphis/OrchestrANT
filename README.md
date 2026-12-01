<div align="center">
  <a href="https://jonasheinle.de">
    <img src="https://raw.githubusercontent.com/Kataglyphis/OrchestrANT/develop/images/logo.svg" alt="OrchestrANT logo: an ant conducting with a baton" width="200" />
  </a>

# OrchestrANT

  <h4>👨🏻‍💻 Fast python AI prototyping 🐍 </h4>
</div>

<!-- readme-badges:start -->
<table align="center">
<tr><td align="right"><b>Build</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-x64.yml"><img alt="Linux x64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-x64.yml?branch=develop&amp;label=Linux%20x64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-arm64.yml"><img alt="Linux arm64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-arm64.yml?branch=develop&amp;label=Linux%20arm64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-gpu-inventory.yml"><img alt="Linux GPU" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-gpu-inventory.yml?branch=develop&amp;label=Linux%20GPU&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-riscv64.yml"><img alt="Linux riscv64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/linux-riscv64.yml?branch=develop&amp;label=Linux%20riscv64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-directml.yml"><img alt="Windows DirectML" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/windows-directml.yml?branch=develop&amp;label=Windows%20DirectML&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-x64.yml"><img alt="Windows x64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/windows-x64.yml?branch=develop&amp;label=Windows%20x64&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-arm64-cross.yml"><img alt="Windows arm64" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/windows-arm64-cross.yml?branch=develop&amp;label=Windows%20arm64&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Release</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/on-request.yml"><img alt="On request" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/on-request.yml?branch=develop&amp;label=On%20request&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/release.yml"><img alt="Release" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/release.yml?branch=main&amp;label=Release&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Quality</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/lint-gates.yml"><img alt="Lint gates" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/lint-gates.yml?branch=develop&amp;label=Lint%20gates&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/submodule-pins.yml"><img alt="Submodule pins" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/submodule-pins.yml?branch=develop&amp;label=Submodule%20pins&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/code-quality-report.yml"><img alt="Code quality" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/code-quality-report.yml?branch=develop&amp;label=Code%20quality&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/package-license-mutations.yml"><img alt="License mutations" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/package-license-mutations.yml?branch=develop&amp;label=License%20mutations&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/quality-ratchet-mutations.yml"><img alt="Ratchet mutations" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/quality-ratchet-mutations.yml?branch=develop&amp;label=Ratchet%20mutations&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/python-static.yml"><img alt="Python static" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/python-static.yml?branch=develop&amp;label=Python%20static&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/powershell-quality.yml"><img alt="PowerShell" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/powershell-quality.yml?branch=develop&amp;label=PowerShell&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Security</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/security-audit.yml"><img alt="Security audit" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/security-audit.yml?branch=develop&amp;label=Security%20audit&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/github-code-scanning/codeql"><img alt="CodeQL" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/github-code-scanning/codeql?label=CodeQL&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/renovate-entrypoint.yml"><img alt="Renovate" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/renovate-entrypoint.yml?branch=develop&amp;label=Renovate&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Tools</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/ai-regression.yml"><img alt="AI regression" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/ai-regression.yml?branch=develop&amp;label=AI%20regression&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/benchmarks.yml"><img alt="Benchmarks" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/benchmarks.yml?branch=develop&amp;label=Benchmarks&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/python-refactor.yml"><img alt="Refactor preview" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/python-refactor.yml?branch=develop&amp;label=Refactor%20preview&amp;style=flat-square"></a> <a href="https://github.com/Kataglyphis/OrchestrANT/actions/workflows/retry-disk-refusal.yml"><img alt="Disk retry" src="https://img.shields.io/github/actions/workflow/status/Kataglyphis/OrchestrANT/retry-disk-refusal.yml?branch=develop&amp;label=Disk%20retry&amp;style=flat-square"></a></td></tr>
<tr><td align="right"><b>Community</b></td><td><a href="https://github.com/Kataglyphis/OrchestrANT"><img alt="Top language" src="https://img.shields.io/github/languages/top/Kataglyphis/OrchestrANT?style=flat-square"></a> <a href="https://www.youtube.com/channel/UC3LZiH4sZzzaVBCUV8knYeg"><img alt="YouTube" src="https://img.shields.io/badge/YouTube-Kataglyphis-FF0000?logo=youtube&amp;logoColor=white&amp;style=flat-square"></a> <a href="https://twitter.com/Cataglyphis_"><img alt="X" src="https://img.shields.io/badge/X-@Cataglyphis__-000000?logo=x&amp;logoColor=white&amp;style=flat-square"></a> <a href="https://www.paypal.com/donate/?hosted_button_id=BX9AVVES2P9LN"><img alt="Donate" src="https://img.shields.io/badge/Donate-PayPal-00457C?logo=paypal&amp;logoColor=white&amp;style=flat-square"></a></td></tr>
</table>
<!-- readme-badges:end -->

[**Docs site**](https://orchestr-ant-ion.jonasheinle.de/)

OrchestrANT is the family's Python AI package and its LLM benchmark lab. The `orchestrant`
package orchestrates AI workloads: camera pipelines, detection with `yolo-monitor`,
and system and GPU metrics. Beside it live the lab (`benchmarks/` and the `orchestrant-bench`
runner), the Flet viewer for its results, and the template a new Python AI project copies its
`uv`/`ruff`/`ty` setup, Cython wheel build, Sphinx docs and CI wiring from. The four stay in one
repository by owner decision (2026-09-15).

Dependency updates: run `bash scripts/linux/renovate-local.sh` to report, `--apply --dry-run` to plan,
and `--apply` to update. A real apply initializes a missing pinned hub and follows each direct
submodule's remote default branch. CI checks the wrapper and config; see
[the shared Renovate guide](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/dependency-updates.md).
Torch/vision updates require the accepted hub pair to be pinned and committed first.

## Highlights

- **Installable packages with their own Python**: MSI, MSIX and zip for Windows x64/arm64; `.deb`, AppImage and tarball for Linux x86_64/arm64, with the model's locked licence and notice, and a third-party notice for every bundled component, checked in each package.
- **`yolo-monitor`** runs ModelANT's DEIM-D-FINE-N (Apache-2.0) on the CPU, and on CUDA or DirectML where ONNX Runtime provides them; `--device migraphx` goes through AMD's plugin provider on Linux, which has not run on a card yet; `--self-test` needs no camera; `--engine` picks OxidANT's Rust engine or Python's ([overview](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/overview.md#yolo-monitor)).
- **`orchestrant-bench`** measures throughput, time-to-first-token, decode rate and correctness of any OpenAI-compatible endpoint.
- **GPU monitoring for two vendors** through one `GPUProbe`: NVML for NVIDIA, ADL or amdgpu sysfs for AMD.
- **Windows DirectML candidate**: run the on-request `Windows x64 DirectML candidate` workflow for packages built with the registry's NVIDIA and AMD images. The optional GPU profiles need self-hosted Windows runners labelled `directml-gpu-nvidia` and `directml-gpu-amd`; a candidate built without them has not been hardware-tested.
- **The shipped wheels compile every module with Cython**; the free-threaded wheel runs them with the GIL off.
- **Static analysis is a gate**: ruff, ty, bandit, vulture and codespell fail CI on any finding.

## GPU package candidates

The on-demand [Linux GPU inventory](https://github.com/Kataglyphis/OrchestrANT/actions/workflows/linux-gpu-inventory.yml) and [Windows DirectML](https://github.com/Kataglyphis/OrchestrANT/actions/workflows/windows-directml.yml) workflows build unverified NVIDIA and AMD candidates, not release packages; download them from a run's **Artifacts** (sign-in required).
They need matching host GPU drivers; formats, inputs and the checks still open: [getting started](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/getting-started.md#windows-directml-candidate).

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
| Getting started: packages, the library, demos, tests, development | [docs/source/getting-started.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/getting-started.md) |
| The package, `yolo-monitor`, the model and the extras | [docs/source/overview.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/overview.md) |
| Language models on the chain GenAI: `orchestrant-chat`, `orchestrant-serve`, `orchestrant-text`, `orchestrant-docs`, `yolo-monitor --describe` | [docs/source/language-models.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/language-models.md) |
| `orchestrant-bench`, the LLM endpoint runner | [docs/source/benchmark.rst](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/benchmark.rst) |
| System and GPU monitoring | [docs/source/monitoring.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/monitoring.md) |
| The LLM benchmark lab: tools, results, the gateway | [benchmarks/README.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/README.md) |
| The lab's roadmap | [benchmarks/docs/llm-benchmark-roadmap.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/docs/llm-benchmark-roadmap.md) |
| Connecting a model to the NAS | [benchmarks/docs/nas-document-ai.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/benchmarks/docs/nas-document-ai.md) |
| The model weights and their lock | [resources/models/README.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/resources/models/README.md) |
| CI quality reports, Ruff/ty, PowerShell checks and refactor previews | [Shared quality tooling](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/code-quality-tooling.md) |
| Windows stage reuse test and direct-submodule checkout | [Getting started: Tests](https://github.com/Kataglyphis/OrchestrANT/blob/develop/docs/source/getting-started.md#tests) |
| Rules for agents and contributors | [AGENTS.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/AGENTS.md) |
| Changes | [CHANGELOG.md](https://github.com/Kataglyphis/OrchestrANT/blob/develop/CHANGELOG.md) |

## Contributing and contact

OrchestrANT is one of the [Kataglyphis repositories](https://github.com/Kataglyphis/ANTfrastructure/blob/develop/docs/repository-family.md),
which share one way to contribute and one contact. Licence: MIT, see [LICENSE](https://github.com/Kataglyphis/OrchestrANT/blob/develop/LICENSE).
