<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 2 Installation & Setup · fetched 2026-11-28 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gpu-tests/gpu-tests-H100.yml](.buildkite/gpu-tests/gpu-tests-H100.yml)
- [.buildkite/gpu-tests/gpu-tests-L4.yml](.buildkite/gpu-tests/gpu-tests-L4.yml)
- [.github/workflows/quality-check.yaml](.github/workflows/quality-check.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/getting-started/install.md](docs/getting-started/install.md)
- [docs/guides/saving_a_model.md](docs/guides/saving_a_model.md)
- [docs/steps/compress.md](docs/steps/compress.md)
- [docs/steps/deploy.md](docs/steps/deploy.md)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [tests/llmcompressor/modifiers/qad/test_base.py](tests/llmcompressor/modifiers/qad/test_base.py)

</details>



This page provides a high-level overview of installing `llmcompressor` and preparing the runtime environment. For detailed installation pathways, build configurations, and troubleshooting, please refer to the child pages:
- [Install Options & Build Types](#2.1) — Covers `pip` installation methods, nightly and development builds, `BUILD_TYPE` environment variables, source installations, and extras.
- [Environment, Hardware & Troubleshooting](#2.2) — Covers system requirements, GPU/XPU hardware support, diagnostic tooling via `tools/collect_env.py`, and common setup troubleshooting.

Sources: [setup.py:7-14](), [CONTRIBUTING.md:68-79]()

---

## Installation Overview & Architecture

Installing `llmcompressor` involves configuring the appropriate build type (`release`, `nightly`, or `dev`) in `setup.py`, which governs how versioning and pinned core dependencies are resolved via `setuptools_scm` [setup.py:7-48](). The library integrates closely with PyTorch, Hugging Face Transformers, and the `compressed-tensors` serialization backend to support post-training compression workflows [setup.py:112-140]().

### Build Configuration and Setup Flow

The diagram below maps the natural language concepts of build types and installation commands to the underlying Python code entities in `setup.py`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        "ReleaseInstall"["Stable Release Install"]
        "NightlyBuild"["Nightly / Dev Build"]
        "SourceInstall"["Editable Source Install"]
    end

    subgraph "Code Entity Space"
        "BUILD_TYPE_VAR"["os.environ.get('BUILD_TYPE')<br/>setup.py:10"]
        "VALID_TYPES"["VALID_BUILD_TYPES<br/>setup.py:9"]
        "VersionFunc"["version_func() & localversion_func()<br/>setup.py:17-51"]
        "SetupCall"["setup()<br/>setup.py:82"]
    end

    "ReleaseInstall" --> "BUILD_TYPE_VAR"
    "NightlyBuild" --> "BUILD_TYPE_VAR"
    "SourceInstall" --> "SetupCall"
    
    "BUILD_TYPE_VAR" --> "VALID_TYPES"
    "VALID_TYPES" --> "VersionFunc"
    "VersionFunc" --> "SetupCall"
```

Sources: [setup.py:7-88](), [CONTRIBUTING.md:68-79]()

### Environment and Dependency Mapping

The following diagram associates the functional components of the installation environment with their corresponding code requirements defined in `setup.py`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        "CoreDeps"["Core Runtime Dependencies"]
        "DevTools"["Developer & Testing Tools"]
        "HardwareAccel"["Hardware & GPU Accelerators"]
    end

    subgraph "Code Entity Space"
        "InstallRequires"["install_requires<br/>setup.py:112"]
        "DevExtras"["extras_require['dev']<br/>setup.py:145"]
        "HiggsExtras"["extras_require['higgs']<br/>setup.py:142"]
    end

    "CoreDeps" --> "InstallRequires"
    "DevTools" --> "DevExtras"
    "HardwareAccel" --> "HiggsExtras"
```

Sources: [setup.py:112-179]()

---

## 2.1. Install Options & Build Types

`llmcompressor` supports multiple installation channels, including stable releases from PyPI, automated nightly builds, and local editable source installs for development [README.md:19](), [docs/getting-started/install.md:19-61](), [CONTRIBUTING.md:68-72](). The build behavior is controlled by the `BUILD_TYPE` environment variable (`release`, `nightly`, or `dev`), which determines version tagging strings and dependency version boundaries in `setup.py` [setup.py:7-14](). 

For full details on command-line flags, requirement extras (`dev`, `higgs`), and source checkouts, see [Install Options & Build Types](#2.1).

Sources: [setup.py:7-179](), [docs/getting-started/install.md:1-63](), [CONTRIBUTING.md:68-72]()

---

## 2.2. Environment, Hardware & Troubleshooting

Successful model compression requires compatible hardware accelerators (such as NVIDIA CUDA GPUs or Intel XPUs), PyTorch runtimes, and sufficient memory headroom [README.md:27-32](). Diagnostic utilities like `tools/collect_env.py` assist in gathering system information for bug reports and troubleshooting environment discrepancies [setup.py:112-140]().

For detailed system prerequisites, GPU/XPU acceleration setups, diagnostic instructions, and troubleshooting common installation issues, see [Environment, Hardware & Troubleshooting](#2.2).

Sources: [setup.py:112-140](), [README.md:27-32]()

---

