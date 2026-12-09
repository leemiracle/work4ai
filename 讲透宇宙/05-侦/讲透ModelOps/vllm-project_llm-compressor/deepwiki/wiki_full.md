# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/faq/faq.md](docs/faq/faq.md)
- [docs/guides/big_models_and_distributed/DDP_AWQ.png](docs/guides/big_models_and_distributed/DDP_AWQ.png)
- [docs/guides/big_models_and_distributed/DDP_Autoround.png](docs/guides/big_models_and_distributed/DDP_Autoround.png)
- [docs/guides/big_models_and_distributed/DDP_GPTQ.png](docs/guides/big_models_and_distributed/DDP_GPTQ.png)
- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/index.md](docs/guides/entrypoints/index.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-algo.md](docs/steps/choosing-algo.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [src/llmcompressor/__init__.py](src/llmcompressor/__init__.py)
- [src/llmcompressor/entrypoints/README.md](src/llmcompressor/entrypoints/README.md)
- [src/llmcompressor/entrypoints/__init__.py](src/llmcompressor/entrypoints/__init__.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)

</details>



## Purpose and Scope

This document provides an overview of **llm-compressor**, a library for optimizing large language models (LLMs) for deployment with **vLLM**. It provides a comprehensive toolkit for applying state-of-the-art compression algorithms to reduce model size, lower hardware requirements, and improve inference performance. The library is designed to be flexible and easy to use on top of PyTorch and HuggingFace Transformers, allowing for quick experimentation [setup.py:91-97]().

Key subsystems detailed in this wiki include:
- **Core Architecture**: The lifecycle management, state handling, and execution strategies for compression sessions and modifiers.
- **Compression Techniques**: Detailed implementations of quantization algorithms (GPTQ, AWQ, AutoRound, SpinQuant, HIGGS mixed-precision, QAD), sparsification, and expert pruning (REAP, MoNe).
- **Integration**: How compressed models are saved in the `compressed-tensors` format and served via vLLM and Hugging Face.

**Sources:** [README.md:23-29](), [docs/index.md:1-4](), [setup.py:91-97]()

## What is llm-compressor

`llmcompressor` is an efficient post-training optimization library designed to prepare models for deployment with `vLLM` [README.md:23](). It bridges the gap between research-grade compression algorithms and production-ready inference engines.

**Core Characteristics:**
- **Target Runtime**: Specifically optimized for high-throughput serving in the `vLLM` inference engine [README.md:23](), [docs/index.md:3]().
- **Output Format**: Saves models using the `compressed-tensors` format (safetensors combined with structured quantization metadata), ensuring seamless compatibility with vLLM [README.md:27](), [setup.py:140-143]().
- **Algorithm Breadth**: Supports weight, activation, KV cache, and attention quantization, along with advanced techniques like HIGGS mixed-precision selection, block-wise quantization-aware distillation (`QADModifier`), and expert pruning [README.md:52-64](), [docs/index.md:34-46]().
- **Hardware Support**: Targets modern NVIDIA architectures (Turing, Ampere, Hopper, and Blackwell), including native FP8, NVFP4, MXFP4, MXFP6, and MXFP8 schemes [docs/index.md:69-81]().
- **Large Model Support**: Leverages sequential layerwise compression, disk offloading, and distributed strategies (DDP) to handle models that exceed single-node memory [README.md:32](), [README.md:56]().

**Sources:** [README.md:23-95](), [docs/index.md:1-63](), [setup.py:140-143]()

## Core Features and Supported Techniques

### Supported Quantization Schemes

LLM Compressor supports applying multiple uniform and mixed-precision formats tailored to hardware capabilities [docs/index.md:47-52]():

| Format | Targets | Compute Capability | Use Case |
| :--- | :--- | :--- | :--- |
| **W8A8-FP8** | Weights and activations | 8.9 (Ada Lovelace+) | High throughput on modern GPUs [docs/index.md:57]() |
| **W8A8-INT8** | Weights and activations | 7.5 (Turing+) | Balanced performance and compatibility [docs/index.md:56]() |
| **W4A16 / W8A16** | Weights | 7.5 (Turing+) | Optimize for latency on older hardware [docs/index.md:55]() |
| **NVFP4 / MXFP4** | Weights and activations | 10.0 (Blackwell) | Maximum compression on latest hardware [docs/index.md:59-60]() |
| **W4AFP8** | Weights and activations | 9.0 (Hopper+) | Low-bit weights with dynamic FP8 activations [docs/index.md:61]() |
| **MXFP8** | Weights and activations | 10.0 (Blackwell) | Microscale FP8 [docs/index.md:58]() |
| **MXFP6** | Weights and activations | 9.0+ / Blackwell | Intermediate microscale precision |

**Sources:** [docs/index.md:52-63](), [README.md:87-91](), [docs/guides/compression_schemes.md:17-88]()

### Supported Algorithms and Techniques

| Algorithm | Description | Use Case |
| :--- | :--- | :--- |
| **GPTQ** | Hessian-based weighted quantization with calibration [docs/index.md:41](). | High-accuracy 4 and 8 bit weight quantization |
| **AWQ** | Activation-aware weight quantization [docs/index.md:42](). | Preserves accuracy for important weights |
| **AutoRound** | Optimizes rounding and clipping via sign-gradient descent [docs/index.md:47](). | Broad compatibility and high precision |
| **SmoothQuant** | Outlier handling for W8A8 via activation smoothing [docs/index.md:43](). | Improved activation quantization |
| **SpinQuant / QuIP** | Rotation-based transforms to reduce outliers [docs/index.md:44-45](). | Improved low-bit accuracy |
| **HIGGS** | Layer-wise MSE sensitivity collection and ILP bitwidth solver [README.md:54](). | Automated mixed-precision configuration |
| **QAD** | Quantization-aware distillation using cached unquantized subgraphs [README.md:55](). | Post-quantization accuracy recovery |
| **REAP / MoNe** | Router-weighted expert pruning and novice vector collapse [README.md:57-58](). | Structural MoE expert optimization |

**Sources:** [README.md:52-101](), [docs/index.md:38-48]()

## System Architecture

The following diagram bridges the high-level functional architecture to the underlying code entities in the codebase.

**Component Interaction and Code Mapping**

```mermaid
graph TD
    subgraph "User Entrypoints"
        ONES["oneshot() <br/> src/llmcompressor/entrypoints/oneshot.py"]
        MFPTQ["model_free_ptq() <br/> src/llmcompressor/entrypoints/model_free.py"]
    end

    subgraph "Core Engine"
        SESSION["CompressionSession <br/> src/llmcompressor/core/session.py"]
        STATE["ModifiedState <br/> src/llmcompressor/core/state.py"]
    end

    subgraph "Modifier System"
        MOD_BASE["ModifierBase <br/> src/llmcompressor/modifiers/modifier.py"]
        GPTQ["GPTQModifier <br/> src/llmcompressor/modifiers/quantization/gptq/"]
        QAD["QADModifier <br/> src/llmcompressor/modifiers/quantization/qad/"]
        REAP["REAPPruningModifier <br/> src/llmcompressor/modifiers/pruning/reap/"]
    end

    subgraph "Observers & Quantization"
        OBS_REG["Observer Registry <br/> src/llmcompressor/observers/base.py"]
        Q_SCHEME["QuantizationScheme <br/> compressed_tensors.quantization"]
    end

    ONES --> SESSION
    MFPTQ --> SESSION
    SESSION --> STATE
    STATE --> MOD_BASE
    MOD_BASE --> GPTQ
    MOD_BASE --> QAD
    MOD_BASE --> REAP
    MOD_BASE --> OBS_REG
    GPTQ --> Q_SCHEME
```

**Sources:** [src/llmcompressor/entrypoints/__init__.py:10-12](), [src/llmcompressor/core/session.py:1-40](), [src/llmcompressor/core/state.py:1-30](), [src/llmcompressor/modifiers/modifier.py:1-50]()

## Data Flow: From Model to vLLM

The library transforms a standard Hugging Face model or safetensors checkpoint into a compressed format ready for high-throughput serving.

**Compression and Deployment Execution Flow**

```mermaid
sequenceDiagram
    participant HF as "PreTrainedModel <br/> transformers.PreTrainedModel"
    participant SES as "CompressionSession <br/> src/llmcompressor/core/session.py"
    participant MOD as "ModifierBase <br/> src/llmcompressor/modifiers/modifier.py"
    participant OBS as "BaseObserver <br/> src/llmcompressor/observers/base.py"
    participant CT as "ModelCompressor <br/> compressed_tensors"
    participant VLLM as "vLLM Runtime <br/> vllm.model_executor"

    HF->>SES: "oneshot() or model_free_ptq()"
    SES->>MOD: "on_initialize() / on_start()"
    MOD->>OBS: "forward(observed_tensors)"
    loop Calibration Batches
        HF->>OBS: "Update Statistics"
    end
    OBS->>MOD: "get_qparams()"
    MOD->>HF: "Apply Quantization / Pruning / Distillation"
    HF->>CT: "ModelCompressor.save_checkpoint()"
    CT->>VLLM: "Load compressed-tensors checkpoint"
```

**Sources:** [src/llmcompressor/entrypoints/oneshot.py:1-80](), [src/llmcompressor/core/session.py:1-50](), [src/llmcompressor/modifiers/modifier.py:1-60](), [src/llmcompressor/observers/base.py:1-40]()

## Key Implementation Details

### Observer and Calibration System
Observers analyze weight and activation tensors during calibration to compute statistics needed for quantization [docs/guides/observers.md:3](). They operate in two phases: **Observe** (accumulating statistics via `forward`) and **Compute** (converting statistics into quantization parameters via `get_qparams`) [docs/guides/observers.md:5-9](). The library supports distributed synchronization for activation statistics using `sync_activation_stats()` and the `_act_sync_dict` mapping [docs/guides/observers.md:24-25]().

**Sources:** [docs/guides/observers.md:1-115](), [docs/developer-tutorials/add-observer.md:1-120]()

### Session and Lifecycle Management
The `CompressionSession` manages the global state and execution lifecycle of compression [src/llmcompressor/core/session_functions.py:31-60](). Lifecycle hooks handle events such as initialization, batch processing, and finalization, dispatching them to active modifiers [src/llmcompressor/core/session_functions.py:71-178]().

**Sources:** [src/llmcompressor/core/session_functions.py:1-178]()

### Build and Versioning
The project uses `setuptools_scm` for versioning, supporting `release`, `nightly`, and `dev` build types [setup.py:9-14](). Nightly builds use alpha versions (e.g., `*.aYYYYMMDD`) to ensure pre-release status on PyPI [setup.py:27-33](). The build type is controlled via the `BUILD_TYPE` environment variable [setup.py:10]().

**Sources:** [setup.py:1-88]()

## Next Steps

- **Installation & Setup** — Guide for environment setup and installation options.
- **Core Architecture** — Deep dive into the `CompressionSession` and `Modifier` systems.
- **Compression Techniques** — Details on algorithms like GPTQ, AWQ, HIGGS, and REAP.
- **vLLM Integration** — How to serve optimized models.

**Sources:** [README.md:102-106]()

---

# Page: Installation & Setup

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

# Page: Install Options & Build Types

# Install Options & Build Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [src/llmcompressor/py.typed](src/llmcompressor/py.typed)

</details>



This section details the installation options, build configurations, and dependency management strategies for `llm-compressor`. It covers environment variable configuration via `BUILD_TYPE`, version resolution through `setuptools_scm`, conditional package dependencies, optional feature extras, and source-based development installations.

---

## 1. Build Types & Version Resolution (`setup.py`)

The `llm-compressor` build and packaging system uses `setuptools` alongside `setuptools_scm` to dynamically compute package versions from Git metadata. The build behavior and version string formatting are controlled by the `BUILD_TYPE` environment variable.

Three build types are supported:
- **`dev`** (default): Used for local development and unreleased code. Appends git distance and commit SHA as a local version tag.
- **`nightly`**: Used for automated nightly pre-release builds. Appends an alpha date tag (`.aYYYYMMDD`) without local version metadata so it satisfies PyPI pre-release formatting rules.
- **`release`**: Used for official tagged releases. Enforces clean repository state and exact version matching against git tags.

### Version Computation Flow

```mermaid
graph TD
    subgraph "Environment Setup"
    A["os.environ.get('BUILD_TYPE')"] --> B{"BUILD_TYPE Value"}
    end

    subgraph "setup.py Execution"
    B -->|"release"| C["version_func() (Exact Tag / Clean)"]
    B -->|"nightly"| D["version_func() (Alpha Date .aYYYYMMDD)"]
    B -->|"dev" (default)| E["version_func() (Guessed Next + .dev)"]
    
    C --> F["localversion_func() (Empty for clean tag)"]
    D --> G["localversion_func() (Empty for PyPI pre-release)"]
    E --> H["localversion_func() (Git SHA + Date)"]
    
    F --> I["setup() configuration"]
    G --> I
    H --> I
    end

    style I fill:none,stroke:#000,stroke-width:2px
```
*Sources: [setup.py:7-80]()*

---

## 2. Conditional Dependencies & `install_requires`

Depending on the active `BUILD_TYPE`, `setup.py` adjusts core package constraints in `install_requires`. Release builds strictly pin dependencies to verified compatible ranges, whereas development and nightly builds use flexible lower bounds to capture recent upstream updates.

Core requirements managed in `setup.py` include:
- **Core Utilities**: `loguru`, `pyyaml`, `numpy`, `requests`, `tqdm` [setup.py:112-119]()
- **ML Frameworks**: `torch`, `transformers`, `accelerate`, `datasets` [setup.py:120-128]()
- **Compression & Quantization Backends**: `auto-round`, `compressed-tensors` [setup.py:127-139]()

```mermaid
graph TD
    subgraph "Dependency Resolution"
    J["setup.py install_requires"] --> K{"BUILD_TYPE == 'release'?"}
    K -->|"Yes"| L["Strict Pinned Ranges\n(e.g., torch>=2.10.0,<=2.14.1\ntransformers>=5.15.0,<=5.21.0\ncompressed-tensors==0.20.1)"]
    K -->|"No (dev/nightly)"| M["Flexible Lower Bounds\n(e.g., torch>=2.10.0\ntransformers>=5.15.0\ncompressed-tensors>=0.20.2a2)"]
    end

    style J fill:none,stroke:#000,stroke-width:2px
```
*Sources: [setup.py:112-140]()*

---

## 3. Optional Dependencies (`extras_require`)

Additional feature sets and developer toolchains are encapsulated within `extras_require` definitions in `setup.py`:

| Extra Name | Target Use Case | Included Packages / Tools |
| :--- | :--- | :--- |
| **`higgs`** | Integer Linear Programming (ILP) mixed-precision solver | `pulp>=2.7.0` (with upper bound constraints for release builds) [setup.py:141-144]() |
| **`dev`** | Complete developer and testing environment | `pytest`, `pytest-mock`, `ruff`, `mypy`, `pre-commit`, `zensical`, `trl`, `fla-core`, `einops`, `tiktoken`, `pulp` [setup.py:145-175]() |
| **`qwen`** | Multimodal utilities for Qwen family models | `qwen_vl_utils` [setup.py:176-179]() |

---

## 4. Source Installs & Development Setup

For developers contributing to `llm-compressor` or requiring bleeding-edge features, installing in editable mode with development extras is recommended.

### Installation Workflow

```mermaid
graph TD
    subgraph "Developer Environment Setup"
    N["Clone llm-compressor repo"] --> O["pip install -e ./[dev]"]
    P["Clone compressed-tensors repo"] --> Q["pip install -e ./compressed-tensors"]
    O --> R["pre-commit install"]
    Q --> R
    end

    style N fill:none,stroke:#000,stroke-width:2px
```
*Sources: [CONTRIBUTING.md:68-79](), [.pre-commit-config.yaml:1-15]*

To install the library from source along with its development toolchain, execute the following commands [CONTRIBUTING.md:68-79]():

```bash
# Install llm-compressor in editable mode with development dependencies
pip install -e ./[dev]

# (Recommended) Install compressed-tensors from source for local modifications
git clone https://github.com/vllm-project/compressed-tensors.git
pip install -e ./compressed-tensors
```

Once installed, initialize the pre-commit hooks to mirror continuous integration linting and formatting checks locally [CONTRIBUTING.md:88-94]():
```bash
pre-commit install
```

Sources:
- [setup.py:1-183]()
- [CONTRIBUTING.md:68-115]()
- [.pre-commit-config.yaml:1-52]()

---

# Page: Environment, Hardware & Troubleshooting

# Environment, Hardware & Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.buildkite/xpu-tests/docker/Dockerfile.xpu](.buildkite/xpu-tests/docker/Dockerfile.xpu)
- [.buildkite/xpu-tests/scripts/image-build-xpu.sh](.buildkite/xpu-tests/scripts/image-build-xpu.sh)
- [.buildkite/xpu-tests/scripts/run-tests-xpu.sh](.buildkite/xpu-tests/scripts/run-tests-xpu.sh)
- [.buildkite/xpu-tests/xpu-tests-B60.yml](.buildkite/xpu-tests/xpu-tests-B60.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [docs/faq/faq.md](docs/faq/faq.md)
- [docs/guides/big_models_and_distributed/DDP_AWQ.png](docs/guides/big_models_and_distributed/DDP_AWQ.png)
- [docs/guides/big_models_and_distributed/DDP_Autoround.png](docs/guides/big_models_and_distributed/DDP_Autoround.png)
- [docs/guides/big_models_and_distributed/DDP_GPTQ.png](docs/guides/big_models_and_distributed/DDP_GPTQ.png)
- [docs/guides/entrypoints/index.md](docs/guides/entrypoints/index.md)
- [docs/steps/choosing-algo.md](docs/steps/choosing-algo.md)
- [pytest-xpu.ini](pytest-xpu.ini)
- [src/llmcompressor/__init__.py](src/llmcompressor/__init__.py)
- [src/llmcompressor/entrypoints/README.md](src/llmcompressor/entrypoints/README.md)
- [src/llmcompressor/entrypoints/__init__.py](src/llmcompressor/entrypoints/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/llmcompressor/modifiers/quantization/test_handling_shared_embeddings.py](tests/llmcompressor/modifiers/quantization/test_handling_shared_embeddings.py)
- [tools/collect_env.py](tools/collect_env.py)

</details>



## Purpose and Scope
This page details the system requirements, hardware backends (GPU, XPU, MPS), diagnostic workflows using `tools/collect_env.py`, common installation and setup issues, and references to frequently asked questions (FAQs) for `llm-compressor`.

Sources: `tools/collect_env.py:1-68`, `docs/faq/faq.md:1-48`

---

## System Requirements & Hardware Support
`llm-compressor` relies on PyTorch and integrates tightly with Hugging Face `transformers` and `compressed-tensors`. 

### Supported Hardware Backends
- **NVIDIA CUDA**: Primary platform for high-performance post-training quantization (PTQ) such as `GPTQModifier`, `AWQModifier`, and `SmoothQuantModifier`. Supports multi-GPU compression via Distributed Data Parallel (DDP).
- **Intel XPU**: Supported via specialized runtime configurations and test suites (`pytest-xpu.ini`). Integration is validated via containerized Buildkite pipelines (`.buildkite/xpu-tests/scripts/run-tests-xpu.sh`).
- **Apple Silicon (MPS)**: Supported for lightweight or debugging workloads where `torch.mps` is available.
- **CPU**: Supported for data-free quantization or checkpoint conversion (`model_free_ptq`), though intensive algorithms require accelerator backends.

Sources: `tools/collect_env.py:18-42`, `pytest-xpu.ini:1-15`, `.buildkite/xpu-tests/scripts/run-tests-xpu.sh:1-53`, `docs/faq/faq.md:35-40`

---

## Diagnostics with `tools/collect_env.py`
When filing bug reports or diagnosing dependency mismatches, the codebase provides `tools/collect_env.py` to inspect the host environment, installed package versions, and PyTorch accelerator availability.

### Diagnostic Data Flow
```mermaid
graph TD
    subcode [Environment Diagnostic Flow]
        A["User Execution"] -->|Runs| B["tools/collect_env.py"]
        B -->|Calls| C["get_torch_hardware_info()"]
        C -->|Invokes| D["torch.accelerator.is_available()"]
        D -->|Inspects Device Module| E["torch.get_device_module()"]
        E -->|Classifies Hardware| F["CUDA / AMD / NPU / MPS Devices"]
        B -->|Queries Package Versions| G["get_version() using importlib.metadata"]
        G -->|Extracts| H["llmcompressor, compressed_tensors, transformers, torch"]
        B -->|Prints Report| I["System, Python & Package Versions"]
    end
```
Sources: `tools/collect_env.py:1-68`

---

## Common Setup Issues & Troubleshooting

### 1. Environment Isolation (`llm-compressor` vs `vLLM`)
A frequent setup pitfall is installing `llm-compressor` and `vLLM` in the exact same Python environment. Due to conflicting upstream dependencies (especially regarding `torch`, `transformers`, and custom kernels), it is recommended to maintain **separate virtual environments**:
- One environment dedicated to model compression using `llm-compressor`.
- A separate environment dedicated to serving the compressed models using `vLLM`.

Sources: `docs/faq/faq.md:31-33`

### 2. Runtime Acceleration and Inference Performance
If a model does not run faster after compression when loaded via standard `transformers`, it is because standard forward passes execute with weights decompressed in memory. Optimized runtime inference requires loading the saved `compressed-tensors` artifact inside an inference server like `vLLM`.

Sources: `docs/faq/faq.md:5-8`

### 3. Shared Input/Output Embeddings
Models where input and output embeddings share weight tensors (tied weights) can cause issues during quantization or transformation modifiers like `SpinQuantModifier` or `QuIPModifier`. The library handles this via automated untie logic during calibration startup (`_untie_if_target_shared`), ensuring weights can be safely quantized independently.

```mermaid
graph TD
    subcode [Shared Embedding Resolution Flow]
        A["QuantizationModifier.on_calibration_start"] -->|Evaluates Targets| B["Check if embeddings are in target list"]
        B -->|Tied and Targeted| C["Automatically untie input/output embeddings"]
        B -->|Not Targeted| D["Preserve tied embedding state"]
        C -->|Proceeds to Calibration| E["Safe Weight Quantization"]
    end
```
Sources: `tests/llmcompressor/modifiers/quantization/test_handling_shared_embeddings.py:18-67`, `tests/llmcompressor/modifiers/quantization/test_handling_shared_embeddings.py:118-165`

---

## Frequently Asked Questions (FAQ) Summary

| Issue / Question | Root Cause / Resolution | Code / Guide Reference |
| :--- | :--- | :--- |
| **No inference speedup in transformers** | Standard `transformers` loads weights in a decompressed state. Use `vLLM` for accelerated runtime inference. | `docs/faq/faq.md:5-8` |
| **Dependency conflicts** | `vLLM` and `llm-compressor` have divergent package requirements. Use isolated virtual environments. | `docs/faq/faq.md:31-33` |
| **Quantization accuracy degradation on `lm_head`** | The output projection head is highly sensitive. Exclude `lm_head` from aggressive quantization schemes. | `docs/faq/faq.md:21-24` |
| **MoE routing layer sensitivity** | Mixture of Experts routing and gate layers are sensitive to bit-width reductions and should be ignored or kept at higher precision. | `docs/faq/faq.md:25-26` |
| **Multi-GPU compression overhead** | Large models default to sequential onloading, but multi-GPU Distributed Data Parallel (DDP) is supported for `GPTQModifier`, `QuantizationModifier`, `AutoRoundModifier`, and `REAPPruningModifier`. | `docs/faq/faq.md:35-40` |

Sources: `docs/faq/faq.md:1-48`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/developer-tutorials/add-modifier.md](docs/developer-tutorials/add-modifier.md)
- [src/llmcompressor/core/__init__.py](src/llmcompressor/core/__init__.py)
- [src/llmcompressor/core/events/event.py](src/llmcompressor/core/events/event.py)
- [src/llmcompressor/core/lifecycle.py](src/llmcompressor/core/lifecycle.py)
- [src/llmcompressor/core/session.py](src/llmcompressor/core/session.py)
- [src/llmcompressor/core/session_functions.py](src/llmcompressor/core/session_functions.py)
- [src/llmcompressor/pytorch/__init__.py](src/llmcompressor/pytorch/__init__.py)
- [src/llmcompressor/pytorch/utils/__init__.py](src/llmcompressor/pytorch/utils/__init__.py)
- [src/llmcompressor/pytorch/utils/helpers.py](src/llmcompressor/pytorch/utils/helpers.py)
- [src/llmcompressor/recipe/__init__.py](src/llmcompressor/recipe/__init__.py)
- [src/llmcompressor/recipe/recipe.py](src/llmcompressor/recipe/recipe.py)
- [src/llmcompressor/utils/pytorch/module.py](src/llmcompressor/utils/pytorch/module.py)
- [tests/llmcompressor/core/test_session_functions.py](tests/llmcompressor/core/test_session_functions.py)
- [tests/llmcompressor/recipe/test_recipe.py](tests/llmcompressor/recipe/test_recipe.py)

</details>



## Purpose and Scope

This document provides an architectural overview of `llm-compressor`'s core compression engine, explaining how the major subsystems work together to orchestrate model compression. It covers the fundamental components, design patterns, and data flows that enable calibration-based compression algorithms like GPTQ, AWQ, and SmoothQuant.

For specific implementation details:
- Compression session lifecycle and state management: see [Compression Session & State Management](#3.1)
- Modifier base classes, lifecycle hooks, and registration: see [Modifier System](#3.2)
- Observer framework and scale/zero-point computation: see [Calibration & Observer System](#3.3)
- Pipeline selection and execution patterns: see [Pipeline Processing Strategies](#3.4)
- Sequential tracing and memory optimization: see [Sequential Tracing & Subgraph Execution](#3.5)

For complete end-to-end workflows: see [Compression Workflows](#5)

Sources:
- [src/llmcompressor/core/session.py:43-213]()
- [src/llmcompressor/core/lifecycle.py:20-230]()
- [src/llmcompressor/recipe/recipe.py:28-292]()

---

## Architectural Overview

The `llm-compressor` architecture follows a plugin-based design where **modifiers** define compression algorithms, **pipelines** orchestrate data flow, and a **session** manages the overall lifecycle. The system decouples algorithm specification from execution strategy, enabling flexible composition of multiple compression techniques via **recipes**.

### Core Component Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        ONESHOT["oneshot()"]
        MODEL_FREE["model_free_ptq()"]
    end
    
    subgraph "Session Management"
        SESSION["CompressionSession\nsrc/llmcompressor/core/session.py"]
        LIFECYCLE["CompressionLifecycle\nsrc/llmcompressor/core/lifecycle.py"]
        STATE["State\nsrc/llmcompressor/core/state.py"]
        CALLBACKS["LifecycleCallbacks\nsrc/llmcompressor/core/session_functions.py"]
    end
    
    subgraph "Modifier Framework"
        MODIFIER_BASE["Modifier\nsrc/llmcompressor/modifiers/modifier.py"]
    end
    
    subgraph "Recipe System"
        RECIPE["Recipe\nsrc/llmcompressor/recipe/recipe.py"]
    end
    
    subgraph "Pipeline System"
        PIPELINE_BASE["CalibrationPipeline"]
        BASIC["BasicPipeline"]
        SEQUENTIAL["SequentialPipeline"]
    end
    
    ONESHOT --> CALLBACKS
    MODEL_FREE --> CALLBACKS
    CALLBACKS --> SESSION
    SESSION --> LIFECYCLE
    LIFECYCLE --> STATE
    LIFECYCLE --> RECIPE
    RECIPE --> MODIFIER_BASE
    
    SESSION --> PIPELINE_BASE
    PIPELINE_BASE --> BASIC
    PIPELINE_BASE --> SEQUENTIAL
```

Sources:
- [src/llmcompressor/core/session.py:43-50]()
- [src/llmcompressor/core/lifecycle.py:21-35]()
- [src/llmcompressor/core/state.py:74-108]()
- [src/llmcompressor/recipe/recipe.py:27-42]()
- [src/llmcompressor/core/session_functions.py:71-178]()

---

## Core Components

### Compression Session & State

The `CompressionSession` [src/llmcompressor/core/session.py:43-50]() is the primary manager for compression workflows. It is typically accessed via the `active_session()` singleton [src/llmcompressor/core/session_functions.py:55-60](). It encapsulates the `CompressionLifecycle` [src/llmcompressor/core/lifecycle.py:21-35](), which tracks the progression of the compression process and validates event ordering [src/llmcompressor/core/lifecycle.py:41-49]().

The `State` class acts as the central data repository, holding references to the `model`, `teacher_model`, and `optimizer` [src/llmcompressor/core/session.py:103-128](). It also contains data management structures for calibration [src/llmcompressor/core/session.py:111-112]().

For details, see [Compression Session & State Management](#3.1).

Sources:
- [src/llmcompressor/core/session.py:43-146]()
- [src/llmcompressor/core/lifecycle.py:20-50]()
- [src/llmcompressor/core/session_functions.py:55-60]()

### Modifier System

Modifiers are the functional units that implement specific compression logic. They inherit from the `Modifier` base class and use lifecycle hooks like `on_initialize`, `on_start`, `on_update`, and `on_finalize` to execute logic at specific events [docs/developer-tutorials/add-modifier.md:24-118]().

Modifiers are registered and instantiated via recipes and factory patterns [src/llmcompressor/recipe/recipe.py:169-181]().

For details, see [Modifier System](#3.2).

Sources:
- [docs/developer-tutorials/add-modifier.md:24-118]()
- [src/llmcompressor/recipe/recipe.py:169-181]()

### Calibration & Pipeline System

Pipelines orchestrate how data is fed through the model to trigger modifier logic. The library supports standard forward passes via `BasicPipeline` and more advanced topological processing via `SequentialPipeline`.

During execution, modifiers use the observer system to collect statistics. These are triggered by events such as `CALIBRATION_START`, `CALIBRATION_END`, or `SEQUENTIAL_EPOCH_END` invoked via `LifecycleCallbacks` [src/llmcompressor/core/session_functions.py:147-175](). For example, `sequential_epoch_end` is specifically designed for sequential layer calibration [src/llmcompressor/core/session_functions.py:157-165]().

For details, see [Calibration & Observer System](#3.3) and [Pipeline Processing Strategies](#3.4).

Sources:
- [src/llmcompressor/core/session_functions.py:147-175]()

---

## Execution Flow

### Modifier Lifecycle State Machine

Modifiers transition through states driven by `CompressionLifecycle`. The lifecycle enforces a strict event order to ensure consistency across different compression algorithms [src/llmcompressor/core/lifecycle.py:41-49]().

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED: "initialize()"
    INITIALIZED --> STARTED: "on_start()"
    STARTED --> UPDATING: "update_event()"
    UPDATING --> ENDED: "on_end()"
    ENDED --> FINALIZED: "finalize()"
    FINALIZED --> [*]
    
    note right of INITIALIZED
        Modifier.initialize()
        State update via state.update()
    end note
    
    note right of UPDATING
        Calibration data collection
        via EventType.CALIBRATION_START
        or SEQUENTIAL_EPOCH_END
    end note
    
    note right of FINALIZED
        Modifier.finalize()
        Cleanup of hooks/buffers
    end note
```

Sources:
- [src/llmcompressor/core/lifecycle.py:73-115]()
- [src/llmcompressor/core/lifecycle.py:151-196]()

---

## Recipe Orchestration

Recipes define the sequence and configuration of modifiers. The `Recipe` class [src/llmcompressor/recipe/recipe.py:28-42]() parses instructions and organizes modifiers into stages. `CompressionLifecycle` uses these recipes to initialize the session [src/llmcompressor/core/lifecycle.py:93-101](). 

Recipes can be created from YAML/JSON strings, local files, or directly from `Modifier` instances [src/llmcompressor/recipe/recipe.py:88-124](). The system ensures that all modifier entries are instantiated as `Modifier` objects during parsing [src/llmcompressor/recipe/recipe.py:169-181]().

Sources:
- [src/llmcompressor/core/lifecycle.py:93-115]()
- [src/llmcompressor/recipe/recipe.py:28-42]()
- [src/llmcompressor/recipe/recipe.py:88-165]()

---

## Distributed Calibration

In distributed environments, `llm-compressor` ensures consistency across ranks using the underlying `State` and hardware metadata structures. Lifecycle events and modifiers use this information to synchronize statistics and parameters across distributed workers during session execution.

Sources:
- [src/llmcompressor/core/lifecycle.py:88-115]()
- [src/llmcompressor/core/session.py:121-138]()

---

# Page: Compression Session & State Management

# Compression Session & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/args/dataset_arguments.py](src/llmcompressor/args/dataset_arguments.py)
- [src/llmcompressor/core/events/event.py](src/llmcompressor/core/events/event.py)
- [src/llmcompressor/core/lifecycle.py](src/llmcompressor/core/lifecycle.py)
- [src/llmcompressor/core/session.py](src/llmcompressor/core/session.py)
- [src/llmcompressor/core/session_functions.py](src/llmcompressor/core/session_functions.py)
- [src/llmcompressor/core/state.py](src/llmcompressor/core/state.py)
- [src/llmcompressor/datasets/__init__.py](src/llmcompressor/datasets/__init__.py)
- [src/llmcompressor/datasets/utils.py](src/llmcompressor/datasets/utils.py)
- [src/llmcompressor/entrypoints/oneshot.py](src/llmcompressor/entrypoints/oneshot.py)
- [src/llmcompressor/modeling/offset_norm.py](src/llmcompressor/modeling/offset_norm.py)
- [src/llmcompressor/modifiers/awq/__init__.py](src/llmcompressor/modifiers/awq/__init__.py)
- [src/llmcompressor/pipelines/cache.py](src/llmcompressor/pipelines/cache.py)
- [src/llmcompressor/pipelines/sequential/pipeline.py](src/llmcompressor/pipelines/sequential/pipeline.py)
- [src/llmcompressor/recipe/__init__.py](src/llmcompressor/recipe/__init__.py)
- [src/llmcompressor/recipe/recipe.py](src/llmcompressor/recipe/recipe.py)
- [tests/llmcompressor/core/test_session_functions.py](tests/llmcompressor/core/test_session_functions.py)
- [tests/llmcompressor/pipelines/test_cache.py](tests/llmcompressor/pipelines/test_cache.py)
- [tests/llmcompressor/recipe/test_recipe.py](tests/llmcompressor/recipe/test_recipe.py)

</details>



## Purpose and Scope
This document details the `CompressionSession` singleton [src/llmcompressor/core/session.py:43-48](), `State` dataclass [src/llmcompressor/core/state.py:74-109](), lifecycle management [src/llmcompressor/core/lifecycle.py:21-31](), and the event-driven coordination system [src/llmcompressor/core/session_functions.py:71-178]() that form the core orchestration layer for LLM compression workflows in `llm-compressor`.

Sources: [src/llmcompressor/core/session.py:43-48](), [src/llmcompressor/core/state.py:74-109](), [src/llmcompressor/core/lifecycle.py:21-31](), [src/llmcompressor/core/session_functions.py:71-178]()

---

## CompressionSession Architecture

The `CompressionSession` acts as the primary interface for users and pipelines to interact with the compression engine. It delegates the heavy lifting of modifier management to the `CompressionLifecycle`.

### Core Entities Diagram
This diagram bridges natural language concepts to the specific code entities used for session management.

Title: Core Compression Session Entities

```mermaid
classDiagram
    class CompressionSession["CompressionSession"] {
        -_lifecycle: CompressionLifecycle
        +state: State
        +initialize() ModifiedState
        +finalize() ModifiedState
        +event() ModifiedState
        +reset() void
    }
    
    class CompressionLifecycle["CompressionLifecycle"] {
        +state: State
        +recipe: Recipe
        +initialized_: bool
        +finalized: bool
        -_event_order: List
        +initialize() List
        +finalize() List
        +event() List
        +reset() void
    }
    
    class State["State"] {
        +model: Any
        +teacher_model: Any
        +optimizer: Any
        +data: Data
        +hardware: Hardware
        +loss_masks: List
        +current_batch_idx: int
        +update() Dict
    }
    
    class Data["Data"] {
        +train: Any
        +val: Any
        +test: Any
        +calib: Any
    }
    
    class Hardware["Hardware"] {
        +device: str
        +rank: int
        +world_size: int
        +distributed: bool
    }
    
    CompressionSession "1" *-- "1" CompressionLifecycle : "manages"
    CompressionLifecycle "1" *-- "1" State : "owns"
    State "1" *-- "1" Data : "contains"
    State "1" *-- "1" Hardware : "contains"
```

**Session Components:**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `CompressionSession` | Global singleton coordinating compression | `initialize()`, `finalize()`, `event()`, `reset()` [src/llmcompressor/core/session.py:74-195]() |
| `CompressionLifecycle` | Manages modifier execution order and lifecycle | Invokes modifier hooks like `initialize` and `finalize` [src/llmcompressor/core/lifecycle.py:73-149]() |
| `State` | Holds all runtime state (model, data, hardware) | `update()`, `compression_ready` [src/llmcompressor/core/state.py:110-234]() |
| `ModifiedState` | Return value from session operations | Contains updated model, optimizer, loss, and modifier data [src/llmcompressor/core/state.py:237-248]() |

Sources: [src/llmcompressor/core/session.py:43-195](), [src/llmcompressor/core/state.py:74-248](), [src/llmcompressor/core/lifecycle.py:21-53]()

---

## Global Session Access Pattern

The compression session uses a thread-local singleton pattern accessed via `active_session()`. This ensures that even in multi-threaded environments, the correct session context is maintained.

Title: Global Session Access Flow

```mermaid
flowchart TB
    ActiveSession["active_session()"] --> Session["CompressionSession"]
    LifecycleCallbacks["LifecycleCallbacks"] --> ActiveSession
    Session --> State["State"]
    Session --> Lifecycle["CompressionLifecycle"]
```

**Session Access Points:**

1. **Global Singleton**: A default `_global_session` is initialized and stored in thread-local storage [src/llmcompressor/core/session_functions.py:31-33]().
2. **Context Management**: `create_session()` allows for temporary session isolation by swapping the thread-local instance using a context manager [src/llmcompressor/core/session_functions.py:37-52]().
3. **Callbacks**: The `LifecycleCallbacks` class (aliased as `callbacks`) provides a static interface to trigger events on the currently active session without needing a direct reference to the session object [src/llmcompressor/core/session_functions.py:71-178]().

Sources: [src/llmcompressor/core/session_functions.py:31-68](), [src/llmcompressor/core/session_functions.py:178]()

---

## State Dataclass Structure

The `State` object is the central repository for all data required by modifiers during the compression process. It includes support for hardware configuration, multiple data splits, and model components.

**State Fields by Category:**

| Category | Fields | Purpose |
|----------|--------|---------|
| **Model** | `model`, `teacher_model`, `optimizer`, `loss` | Holds PyTorch model objects and training components [src/llmcompressor/core/state.py:97-101]() |
| **Data** | `data.train`, `data.calib`, `batch_data` | Dataset and dataloader references for workflows [src/llmcompressor/core/state.py:103]() |
| **Hardware** | `hardware.device`, `hardware.rank`, `hardware.distributed` | Device placement and distributed configuration [src/llmcompressor/core/state.py:104]() |
| **Optimization** | `loss_masks`, `current_batch_idx`, `enable_compile` | Specialized fields for algorithms and `torch.compile` integration [src/llmcompressor/core/state.py:105-108]() |

**Updating State:**
The `State.update()` method provides a flexible interface for updating state fields while handling data deepcopying via `deepcopy` if `copy_data=True` is requested [src/llmcompressor/core/state.py:121-234](). It also manages the `optim_wrapped` flag when attaching optimizer callbacks [src/llmcompressor/core/state.py:192-193]().

Sources: [src/llmcompressor/core/state.py:18-109](), [src/llmcompressor/core/state.py:121-234]()

---

## Session Lifecycle & Event System

The session provides an event-driven coordination mechanism. Modifiers subscribe to these events to perform actions at specific points in the calibration or training loop.

### Lifecycle Flow Diagram

Title: Lifecycle Event Sequence

```mermaid
sequenceDiagram
    participant User as "Oneshot"
    participant Session as "CompressionSession"
    participant Lifecycle as "CompressionLifecycle"
    participant Mod as "Modifier"
    
    User->>Session: "initialize(model, recipe)"
    Session->>Lifecycle: "initialize()"
    Lifecycle->>Mod: "initialize(state)"
    loop "Calibration / Training"
        User->>Session: "event(BATCH_START)"
        Session->>Lifecycle: "event(BATCH_START)"
        Lifecycle->>Mod: "update_event(state, event)"
    end
    User->>Session: "finalize()"
    Session->>Lifecycle: "finalize()"
    Lifecycle->>Mod: "finalize(state)"
```

### Event Types
Events are triggered via `LifecycleCallbacks` (aliased as `callbacks`) [src/llmcompressor/core/session_functions.py:71-178]():

- **`batch_start`**: Triggered before a model forward pass [src/llmcompressor/core/session_functions.py:94-102]().
- **`loss_calculated`**: Triggered after loss computation; requires `loss` to be passed in `kwargs` [src/llmcompressor/core/session_functions.py:105-114](), [src/llmcompressor/core/lifecycle.py:189-193]().
- **`batch_end`**: Triggered at the end of a batch processing step [src/llmcompressor/core/session_functions.py:140-145]().
- **`calibration_start`**: Triggered before calibration begins [src/llmcompressor/core/session_functions.py:147-155]().
- **`calibration_end`**: Triggered after a full pass of calibration data [src/llmcompressor/core/session_functions.py:168-175]().
- **`sequential_epoch_end`**: Specialized event for `SequentialPipeline` after a layer or subgraph is processed, passing the relevant `modules` [src/llmcompressor/core/session_functions.py:157-166]().
- **`optim_pre_step` / `optim_post_step`**: Events triggered around the optimizer step [src/llmcompressor/core/session_functions.py:117-134]().

The `CompressionLifecycle` validates the order of events to ensure standard sequences (e.g., `BATCH_START` -> `LOSS_CALCULATED` -> `OPTIM_PRE_STEP` -> `OPTIM_POST_STEP` -> `BATCH_END`) [src/llmcompressor/core/lifecycle.py:40-49](), [src/llmcompressor/core/lifecycle.py:183-187]().

Sources: [src/llmcompressor/core/session.py:165-189](), [src/llmcompressor/core/lifecycle.py:151-213](), [src/llmcompressor/core/session_functions.py:71-178](), [src/llmcompressor/core/events/event.py:23-60]()

---

## Session Reset and Lifecycle Management

To prevent state leakage between consecutive runs or stages, the session provides mechanisms to clear or transition its state.

- **`reset_session()`**: Resets the currently active session's lifecycle [src/llmcompressor/core/session_functions.py:63-69]().
- **`CompressionLifecycle.reset()`**: Iterates through all modifiers in the current recipe and calls `finalize()` on those that are initialized but not yet finalized before re-initializing the lifecycle object [src/llmcompressor/core/lifecycle.py:54-72]().
- **`reset_stage()`**: A convenience method in `CompressionSession` to reset the lifecycle initialization flags while maintaining current model state [src/llmcompressor/core/session.py:191-195]().

Sources: [src/llmcompressor/core/session_functions.py:63-69](), [src/llmcompressor/core/session.py:191-195](), [src/llmcompressor/core/lifecycle.py:54-72]()

---

# Page: Modifier System

# Modifier System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/quantization_w4a4_fp4/llama3_example.py](examples/quantization_w4a4_fp4/llama3_example.py)
- [src/llmcompressor/modifiers/README.md](src/llmcompressor/modifiers/README.md)
- [src/llmcompressor/modifiers/factory.py](src/llmcompressor/modifiers/factory.py)
- [src/llmcompressor/modifiers/logarithmic_equalization/base.py](src/llmcompressor/modifiers/logarithmic_equalization/base.py)
- [src/llmcompressor/modifiers/smoothquant/base.py](src/llmcompressor/modifiers/smoothquant/base.py)
- [src/llmcompressor/modifiers/smoothquant/utils.py](src/llmcompressor/modifiers/smoothquant/utils.py)
- [src/llmcompressor/modifiers/utils/__init__.py](src/llmcompressor/modifiers/utils/__init__.py)
- [src/llmcompressor/modifiers/utils/constants.py](src/llmcompressor/modifiers/utils/constants.py)
- [src/llmcompressor/modifiers/utils/helpers.py](src/llmcompressor/modifiers/utils/helpers.py)
- [src/llmcompressor/modifiers/utils/hooks.py](src/llmcompressor/modifiers/utils/hooks.py)
- [src/llmcompressor/modifiers/utils/pytorch_helpers.py](src/llmcompressor/modifiers/utils/pytorch_helpers.py)
- [src/llmcompressor/pipelines/sequential/README.md](src/llmcompressor/pipelines/sequential/README.md)
- [tests/llmcompressor/modifiers/utils/test_hooks.py](tests/llmcompressor/modifiers/utils/test_hooks.py)

</details>



This document describes the **Modifier System**, which provides the core abstraction for implementing compression techniques in `llm-compressor`. A modifier encapsulates a single compression algorithm (quantization, pruning, or transformation) and exposes a standardized lifecycle interface that integrates with the `CompressionSession` and calibration pipelines.

For information about the calibration pipelines that execute modifiers, see **3.4 Pipeline Processing Strategies**. For details on the session management layer that coordinates modifiers, see **3.1 Compression Session & State Management**.

---

## Modifier Base Class & Lifecycle Hooks

All compression techniques inherit from the `Modifier` base class, which defines a lifecycle contract consisting of methods invoked by the `CompressionSession`. The `Modifier` class inherits from `ModifierInterface` and `HooksMixin` [src/llmcompressor/modifiers/modifier.py:14-14](). It uses Pydantic for configuration validation and forbids extra parameters [src/llmcompressor/modifiers/modifier.py:42-42]().

### Lifecycle Hooks

The modifier lifecycle is governed by key methods triggered by events during the compression process [src/llmcompressor/modifiers/modifier.py:20-28]():

| Lifecycle Method | Purpose | Implementation Detail |
|-----------------|---------|-----------------------|
| `on_initialize` | Prepare modifier state and validate configuration. | Abstract method; must be implemented by subclasses [src/llmcompressor/modifiers/modifier.py:201-211](). |
| `on_start` | Triggered when the modifier's `start` step is reached. | Called during `initialize` if start is 0, or during `update_event` [src/llmcompressor/modifiers/modifier.py:92-96](), [src/llmcompressor/modifiers/modifier.py:159-162](). |
| `on_event` | Respond to specific calibration or training events. | Dispatched via `update_event` on every event unconditionally [src/llmcompressor/modifiers/modifier.py:134-134](). |
| `on_calibration_start` | Initialize state for a calibration epoch. | Triggered by `EventType.CALIBRATION_START` [src/llmcompressor/modifiers/modifier.py:138-141](). |
| `on_sequential_epoch_end` | Compute parameters after a layer group or model pass. | Triggered by `EventType.SEQUENTIAL_EPOCH_END` [src/llmcompressor/modifiers/modifier.py:143-145](). |
| `on_calibration_end` | Finalize calibration and enable quantization. | Triggered by `EventType.CALIBRATION_END` [src/llmcompressor/modifiers/modifier.py:148-150](). |
| `on_end` | Triggered when the modifier's `end` step is reached. | Handles cleanup of active logic [src/llmcompressor/modifiers/modifier.py:169-172](). |
| `on_finalize` | Final cleanup after all events are processed. | Called via `finalize` [src/llmcompressor/modifiers/modifier.py:112-112](). |

### Lifecycle State Machine

The `Modifier` class tracks its progress through the lifecycle using internal boolean flags: `initialized_`, `started_`, `ended_`, and `finalized_` [src/llmcompressor/modifiers/modifier.py:52-55]().

Title: "Modifier Lifecycle Transitions"
```mermaid
stateDiagram-v2
    state "Uninitialized" as Uninit
    state "Initialized" as Init
    state "Started" as Started
    state "Active" as Active
    state "Ended" as Ended
    state "Finalized" as Finalized

    Uninit --> Init: "Modifier.initialize(state)"
    Init --> Started: "Modifier.update_event() [start step reached]"
    Started --> Active: "Calibration Events"
    Active --> Ended: "Modifier.update_event() [end step reached]"
    Ended --> Finalized: "Modifier.finalize(state)"
    Finalized --> [*]
```
Sources: [src/llmcompressor/modifiers/modifier.py:52-176]()

---

## Modifier Factory

The `ModifierFactory` class (`src/llmcompressor/modifiers/factory.py`) is responsible for discovering, loading, and instantiating modifiers across the library [src/llmcompressor/modifiers/factory.py:11-14]()].

### Key Responsibilities
- **Package Walking & Filtering**: Uses `_walk_packages_filtered` to traverse package hierarchies while explicitly skipping deprecated or legacy module prefixes (such as old awq or smoothquant paths) to prevent redundant warnings [src/llmcompressor/modifiers/factory.py:40-78](), [src/llmcompressor/modifiers/factory.py:89-95]().
- **Dynamic Registration**: Loads submodules dynamically, ensuring discovered attributes end with `Modifier` and inherit from the base `Modifier` class [src/llmcompressor/modifiers/factory.py:100-123]().
- **Instantiation**: The `create` static method handles registry lookups across main, experimental, and user-registered registries, raising errors if an invalid modifier type is requested [src/llmcompressor/modifiers/factory.py:135-175]().

Title: "Modifier Factory Data Flow"
```mermaid
graph TD
    subgraph "ModifierFactory"
        REFRESH["ModifierFactory.refresh()"]
        WALK["ModifierFactory._walk_packages_filtered()"]
        LOAD["ModifierFactory.load_from_package()"]
        CREATE["ModifierFactory.create()"]
    end

    subgraph "Registries"
        MAIN_REG["_main_registry"]
        EXP_REG["_experimental_registry"]
        USER_REG["_registered_registry"]
    end

    REFRESH --> WALK
    WALK --> LOAD
    LOAD --> MAIN_REG
    LOAD --> EXP_REG
    CREATE --> MAIN_REG
    CREATE --> EXP_REG
    CREATE --> USER_REG
```
Sources: [src/llmcompressor/modifiers/factory.py:11-175]()

---

## Hook Management and Hook Utilities

The `HooksMixin` class (`src/llmcompressor/modifiers/utils/hooks.py`) provides a centralized system for managing PyTorch hooks across different modifiers. This is critical for calibration (collecting statistics) and dynamic weight adjustment.

### Key Functionality
- **`register_hook`**: Wraps standard PyTorch hook registration to support management of `RemovableHandle` objects [src/llmcompressor/modifiers/utils/hooks.py:69-106](). It allows disabling hooks globally via `disable_hooks()` [src/llmcompressor/modifiers/utils/hooks.py:54-68]().
- **Specialized Hooks**: Integrates with `compressed_tensors.modeling` to support query, key, and value hook registration [src/llmcompressor/modifiers/utils/hooks.py:7-11](), [src/llmcompressor/modifiers/utils/hooks.py:127-135]().
- **PyTorch Helpers**: Utility modules like `src/llmcompressor/modifiers/utils/pytorch_helpers.py` provide helper functions such as `apply_pad_mask_to_batch` (zeroing out padding tokens for Hessian calculations) and `is_moe_model` for Mixture-of-Experts architecture detection [src/llmcompressor/modifiers/utils/pytorch_helpers.py:19-63]().

Sources: [src/llmcompressor/modifiers/utils/hooks.py:19-137](), [src/llmcompressor/modifiers/utils/pytorch_helpers.py:10-63]()

---

## Integration into Pipelines

Modifiers are managed by the `CompressionSession`, which dispatches events that the modifiers respond to during a `oneshot` run.

### Pipeline to Modifier Data Flow
The `SEQUENTIAL_EPOCH_END` event is the primary synchronization point. It is fired by all pipelines (sequential, basic, and data-free). For the sequential pipeline, it fires after each layer group with a list of modules scoped to that group [src/llmcompressor/modifiers/quantization/quantization/base.py:83-85]().

Title: "Pipeline to Modifier Event Flow"
```mermaid
graph TD
    subgraph "Pipeline Space"
        PIPE["Basic/Sequential Pipeline"]
        EVENT_CAL_START["EventType.CALIBRATION_START"]
        EVENT_SEQ_END["EventType.SEQUENTIAL_EPOCH_END"]
        EVENT_CAL_END["EventType.CALIBRATION_END"]
    end

    subgraph "Modifier System (Modifier.update_event)"
        MOD_CAL_START["on_calibration_start()"]
        MOD_SEQ_END["on_sequential_epoch_end()"]
        MOD_CAL_END["on_calibration_end()"]
    end

    PIPE --> EVENT_CAL_START
    PIPE --> EVENT_SEQ_END
    PIPE --> EVENT_CAL_END

    EVENT_CAL_START -- "dispatches" --> MOD_CAL_START
    EVENT_SEQ_END -- "dispatches" --> MOD_SEQ_END
    EVENT_CAL_END -- "dispatches" --> MOD_CAL_END

    MOD_SEQ_END -- "DDP Sync" --> DDP["sync_obs_act_stats()"]
    MOD_SEQ_END -- "Weight Cal" --> OBS["observe('weight')"]
    MOD_SEQ_END -- "QParam Update" --> UP_QP["update_qparams()"]
```
Sources: [src/llmcompressor/modifiers/modifier.py:132-150](), [src/llmcompressor/modifiers/quantization/quantization/base.py:83-110]()

---

## Quantization and Practical Implementation

Modifiers span quantization, pruning, and transform categories, leveraging the lifecycle hooks and utilities outlined above.

### Quantization Modifiers
Quantization modifiers reduce the precision of weights and/or activations:
- **`QuantizationModifier`**: The standard modifier for post-training quantization (PTQ). It attaches quantization schemes, adds observers, and updates quantization parameters at sequential boundaries [src/llmcompressor/modifiers/quantization/quantization/base.py:24-114]().
- **`GPTQModifier`**: Uses activations to calibrate a Hessian matrix, determining optimal quantization values and weight orderings [src/llmcompressor/modifiers/gptq/base.py:47-128]().

### Transform & Pruning Modifiers
- **`AWQModifier` & `SmoothQuantModifier`**: Transform-based helpers that scale weights and activations to protect salient channels prior to quantization [src/llmcompressor/modifiers/transform/awq/base.py:55-150](), [src/llmcompressor/modifiers/transform/smoothquant/base.py:63-113]().
- **`REAP` & Sparsity Modifiers**: Pruning algorithms that use activation saliency or router weights to structurally remove redundant parameters or experts in MoE architectures [src/llmcompressor/modifiers/README.md:11-15](), [src/llmcompressor/modifiers/pruning/sparsegpt/sgpt_base.py:21-181]().

Sources: [src/llmcompressor/modifiers/quantization/quantization/base.py:24-114](), [src/llmcompressor/modifiers/gptq/base.py:47-128](), [src/llmcompressor/modifiers/transform/awq/base.py:55-150](), [src/llmcompressor/modifiers/pruning/sparsegpt/sgpt_base.py:21-181]()

---

# Page: Calibration & Observer System

# Calibration & Observer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/observers.md](docs/guides/observers.md)
- [examples/imatrix/qwen3_30b_a3b_nvfp4_expanded_imatrix_example.py](examples/imatrix/qwen3_30b_a3b_nvfp4_expanded_imatrix_example.py)
- [examples/quantization_w4a16_fp4/nvfp4/llama3_nvfp4_expanded_mse_example.py](examples/quantization_w4a16_fp4/nvfp4/llama3_nvfp4_expanded_mse_example.py)
- [src/llmcompressor/modifiers/quantization/calibration.py](src/llmcompressor/modifiers/quantization/calibration.py)
- [src/llmcompressor/modifiers/quantization/quantization/base.py](src/llmcompressor/modifiers/quantization/quantization/base.py)
- [src/llmcompressor/modifiers/quantization/quantization/mixin.py](src/llmcompressor/modifiers/quantization/quantization/mixin.py)
- [src/llmcompressor/observers/__init__.py](src/llmcompressor/observers/__init__.py)
- [src/llmcompressor/observers/base.py](src/llmcompressor/observers/base.py)
- [src/llmcompressor/observers/fused_mappings.py](src/llmcompressor/observers/fused_mappings.py)
- [src/llmcompressor/observers/grid_search.py](src/llmcompressor/observers/grid_search.py)
- [src/llmcompressor/observers/helpers.py](src/llmcompressor/observers/helpers.py)
- [src/llmcompressor/observers/imatrix.py](src/llmcompressor/observers/imatrix.py)
- [src/llmcompressor/observers/min_max.py](src/llmcompressor/observers/min_max.py)
- [src/llmcompressor/observers/mse.py](src/llmcompressor/observers/mse.py)
- [src/llmcompressor/utils/triton_utils.py](src/llmcompressor/utils/triton_utils.py)
- [tests/llmcompressor/entrypoints/model_free/test_fused_names.py](tests/llmcompressor/entrypoints/model_free/test_fused_names.py)
- [tests/llmcompressor/modifiers/calibration/test_lifecycle.py](tests/llmcompressor/modifiers/calibration/test_lifecycle.py)
- [tests/llmcompressor/modifiers/calibration/test_observers.py](tests/llmcompressor/modifiers/calibration/test_observers.py)
- [tests/llmcompressor/modifiers/quantization/test_observer_defaults.py](tests/llmcompressor/modifiers/quantization/test_observer_defaults.py)
- [tests/llmcompressor/modifiers/quantization/test_sequential_observation.py](tests/llmcompressor/modifiers/quantization/test_sequential_observation.py)
- [tests/llmcompressor/modifiers/utils/test_update_fused_layer_weights.py](tests/llmcompressor/modifiers/utils/test_update_fused_layer_weights.py)
- [tests/llmcompressor/observers/test_fused_mappings.py](tests/llmcompressor/observers/test_fused_mappings.py)
- [tests/llmcompressor/observers/test_helpers.py](tests/llmcompressor/observers/test_helpers.py)
- [tests/llmcompressor/observers/test_imatrix.py](tests/llmcompressor/observers/test_imatrix.py)
- [tests/llmcompressor/observers/test_min_max.py](tests/llmcompressor/observers/test_min_max.py)
- [tests/llmcompressor/observers/test_mse.py](tests/llmcompressor/observers/test_mse.py)

</details>



## Purpose and Scope

This document describes the calibration and observer system responsible for collecting statistics from weights and activations to compute quantization parameters (`scale` and `zero_point`). The observer system is a core component that enables Post-Training Quantization (PTQ) algorithms to determine optimal quantization ranges. It supports various statistical methods including MinMax, Mean Squared Error (MSE) minimization, and Importance Matrix (IMatrix) weighting, integrated via a flexible registry and hook-based system.

**Sources:** [src/llmcompressor/observers/base.py:29-200](), [src/llmcompressor/modifiers/quantization/calibration.py:1-33]()

---

## Observer Architecture

Observers are utility classes that analyze tensors and produce quantization parameters. They implement a registry pattern for flexible instantiation and support multiple quantization strategies (Tensor, Channel, Group, Block, etc.).

### Class Hierarchy

```mermaid
classDiagram
    class "InternalModule" {
        <<compressed_tensors.InternalModule>>
    }
    class "RegistryMixin" {
        +load_from_registry(name, **kwargs) Observer
    }
    class "Observer" {
        <<abstract>>
        +base_name: str
        +args: QuantizationArgs
        +fusion_handler: FusionHandler
        +has_statistics: bool
        +update_statistics_from_observed(observed)*
        +get_qparams() QParamsDict
        +forward(observed) Observer
        +sync_activation_stats() List[dist.Work]
    }
    
    class "MemorylessMinMaxObserver" {
        +update_statistics_from_observed(observed)
    }
    
    class "StaticMinMaxObserver" {
        +update_statistics_from_observed(observed)
    }
    
    class "MinMaxObserver" {
        +avg_constant: float
        +update_statistics_from_observed(observed)
    }
    
    class "MemorylessMSEObserver" {
        +maxshrink: float
        +patience: int
        +grid: float
        +norm: float
        +update_statistics_from_observed(observed)
    }
    
    class "MovingAverageMSEObserver" {
        +avg_constant: float
        +update_statistics_from_observed(observed)
    }

    class "IMatrixMSEObserver" {
        +_imatrix_sum: Tensor
        +_imatrix_count: Tensor
        +attach(module)
        +update_statistics_from_observed(observed)
    }

    "InternalModule" <|-- "Observer"
    "RegistryMixin" <|-- "Observer"
    "Observer" <|-- "MemorylessMinMaxObserver"
    "MemorylessMinMaxObserver" <|-- "StaticMinMaxObserver"
    "Observer" <|-- "MinMaxObserver"
    "Observer" <|-- "MemorylessMSEObserver"
    "MemorylessMSEObserver" <|-- "MovingAverageMSEObserver"
    "Observer" <|-- "IMatrixMSEObserver"
```

### Registry Names

| Registry Name | Class | Description |
|---------------|-------|-------------|
| `"memoryless_minmax"` | `MemorylessMinMaxObserver` | Computes min/max from current observation only [src/llmcompressor/observers/min_max.py:10-20]() |
| `"static_minmax"` | `StaticMinMaxObserver` | Tracks absolute min/max across all observations [src/llmcompressor/observers/min_max.py:22-42]() |
| `"minmax"` | `MinMaxObserver` | Moving average of min/max values [src/llmcompressor/observers/min_max.py:44-68]() |
| `"memoryless_mse"` | `MemorylessMSEObserver` | Grid search to minimize MSE per observation [src/llmcompressor/observers/mse.py:20-112]() |
| `"mse"` | `MovingAverageMSEObserver` | Moving average MSE minimization [src/llmcompressor/observers/mse.py:114-149]() |
| `"imatrix_mse"` | `IMatrixMSEObserver` | MSE weighted by per-input-channel importance (E[x²]) [src/llmcompressor/observers/imatrix.py:28-74]() |
| `"nvfp4_expanded_mse"` | `NVFP4ExpandedMSEObserver` | MSE tuned for NVFP4 range expansion [docs/guides/observers.md:96-101]() |

**Sources:** [src/llmcompressor/observers/base.py:29-200](), [src/llmcompressor/observers/min_max.py:1-74](), [src/llmcompressor/observers/mse.py:1-149](), [src/llmcompressor/observers/imatrix.py:28-119]()

---

## Observer Lifecycle and Integration

Observers are attached to quantized modules as submodules during calibration. They interact with the model via PyTorch forward hooks and are managed by `QuantizationModifier` instances and `QuantizationMixin`.

```mermaid
graph TB
    subgraph "Module Initialization"
        MOD["torch.nn.Module"] -- "getattr_chain" --> SCH["QuantizationScheme"]
    end
    
    subgraph "Observer Attachment"
        INIT["initialize_observer"] -- "register_module" --> WOBS["WeightObs"]
        INIT -- "register_module" --> IOBS["InputObs"]
    end
    
    subgraph "Calibration Hooks"
        CAL_IN["calibrate_input_hook"]
        CAL_OUT["calibrate_output_hook"]
        UP_QP["update_qparams"]
    end
    
    subgraph "Execution Logic"
        OBS_FUNC["observe"]
        GET_QP["Observer.get_qparams"]
    end

    SCH -- "QuantizationArgs.observer" --> INIT
    INIT -- "Observer.load_from_registry" --> WOBS
    
    MOD -- "register_forward_pre_hook" --> CAL_IN
    MOD -- "register_forward_hook" --> CAL_OUT
    
    CAL_IN -.-> IOBS
    UP_QP --> OBS_FUNC
    OBS_FUNC -- "observer(getattr(module, base_name))" --> WOBS
    WOBS -- "calculate_qparams" --> GET_QP
    GET_QP -- "QParamsDict" --> UP_QP
```

**Sources:** [src/llmcompressor/modifiers/quantization/calibration.py:36-90](), [src/llmcompressor/modifiers/quantization/calibration.py:104-126](), [src/llmcompressor/modifiers/quantization/calibration.py:127-183](), [src/llmcompressor/observers/base.py:99-124]()

---

## Calibration Process

The calibration process involves three phases: initialization, statistics collection (observation), and parameter update.

### Calibration Workflow

```mermaid
sequenceDiagram
    participant Modifier as "QuantizationModifier"
    participant Model as "model: Module"
    participant Layer as "Linear Layer"
    participant Observer as "weight_observer"
    participant CalibData as "Calibration Dataset"
    
    Note over Modifier,Observer: Phase 1: Initialization
    Modifier->>Model: apply_calibration_status()
    Model->>Layer: quantization_status = CALIBRATION
    Modifier->>Layer: initialize_observer(module, "weight")
    Layer->>Observer: Observer.load_from_registry("minmax")
    Layer->>Layer: register_module("weight_observer", observer)
    
    Note over Modifier,Observer: Phase 2: Observation (Activations)
    loop For each batch in CalibData
        CalibData->>Model: forward(batch)
        Model->>Layer: calibrate_input_hook triggered
        Layer->>Observer: input_observer(input)
        Observer->>Observer: update_statistics_from_observed(input)
    end
    
    Note over Modifier,Observer: Phase 3: Parameter Update (Weights & Activations)
    Modifier->>Layer: observe(module, "weight")
    Layer->>Observer: observer(module.weight)
    Observer->>Observer: update_statistics_from_observed(weight)
    
    Modifier->>Layer: update_qparams(module, ["weight", "input"])
    Layer->>Observer: get_qparams()
    Observer-->>Layer: {scale, zero_point, global_scale}
    Layer->>Layer: update_offload_parameter(weight_scale, ...)
    
    Note over Modifier,Observer: Phase 4: Freezing
    Modifier->>Model: freeze_module_quantization()
    Model->>Layer: delete weight_observer
    Layer->>Layer: quantization_status = FROZEN
```

**Sources:** [src/llmcompressor/modifiers/quantization/quantization/base.py:60-141](), [src/llmcompressor/modifiers/quantization/calibration.py:36-183](), [src/llmcompressor/observers/base.py:126-146]()

---

## Observer Types & Grid Search

### MinMax Observers
MinMax observers compute quantization parameters by tracking minimum and maximum values. 

*   **`memoryless_minmax`**: Treats each batch in isolation. Default for weights to save memory [src/llmcompressor/modifiers/quantization/calibration.py:66-71]().
*   **`static_minmax`**: Tracks absolute min/max across all observations via `dist.ReduceOp.MIN/MAX` [src/llmcompressor/observers/min_max.py:28-31]().
*   **`minmax`**: Uses an exponential moving average (EMA) controlled by `averaging_constant` (default `0.01`) [src/llmcompressor/observers/min_max.py:55-58]().

**Sources:** [src/llmcompressor/observers/min_max.py:1-74](), [src/llmcompressor/modifiers/quantization/calibration.py:66-83]()

### MSE Observers & Grid Search
MSE observers find ranges that minimize mean squared error through a grid search over candidate shrink factors.

*   **`memoryless_mse`**: Independent grid search per observation [src/llmcompressor/observers/mse.py:20-112]().
*   **`mse`**: Moving average of the resulting min/max values [src/llmcompressor/observers/mse.py:114-149]().

**Grid Search parameters:** `maxshrink` (default `0.20`), `patience` (default `5`), `grid` (default `100.0`), `norm` (default `2.4`), and `expand` (default `1.0`) [src/llmcompressor/observers/mse.py:36-68]().

**Sources:** [src/llmcompressor/observers/mse.py:1-149]()

### IMatrix Observer
The **`imatrix_mse`** observer weights quantization error by per-input-channel importance (E[x²]). 

1.  **Collection**: Importance is collected via a `forward_pre_hook` attached to the module [src/llmcompressor/observers/imatrix.py:124-160](). This hook accumulates `_imatrix_sum` (sum of squared activations) and `_imatrix_count` (total tokens) [src/llmcompressor/observers/imatrix.py:136-139]().
2.  **Synchronization**: Statistics are synced across DDP ranks via `_act_sync_dict` (`dist.ReduceOp.SUM`) [src/llmcompressor/observers/imatrix.py:76-79]().
3.  **Optimization**: The grid search minimizes importance-weighted quantization error [src/llmcompressor/observers/imatrix.py:28-74]().

**Sources:** [src/llmcompressor/observers/imatrix.py:28-187]()

---

## Quantization Strategies and Tensor Reshaping

Observers support multiple strategies by reshaping tensors into a canonical form: `(num_observations, *qparam_shape, group_size)`.

### Strategy Mapping

| Strategy | Target | Shape Transformation |
|----------|--------|----------------------|
| `TENSOR` | Weight | `(1, 1, -1)` [src/llmcompressor/observers/helpers.py:67-69]() |
| `CHANNEL` | Weight | `(1, num_rows, 1, num_cols)` [src/llmcompressor/observers/helpers.py:74-76]() |
| `GROUP` | Weight | `(1, num_rows, num_groups, group_size)` [src/llmcompressor/observers/helpers.py:78-80]() |
| `BLOCK` | Weight | `(1, block_rows, block_cols, block_width * block_height)` [src/llmcompressor/observers/helpers.py:82-98]() |
| `TOKEN` | Activation | `(batch, seq, hidden)` [src/llmcompressor/observers/helpers.py:113-116]() |
| `ATTN_HEAD`| Attention| `(batch * seq, num_heads, 1, 1, head_dim)` [src/llmcompressor/observers/helpers.py:154-156]() |

**Key Function:** `flatten_for_calibration()` at [src/llmcompressor/observers/helpers.py:29-62]().

**Sources:** [src/llmcompressor/observers/helpers.py:29-158]()

---

## Global Scale and Observer Fusion (`FusionHandler`)

For `TENSOR_GROUP` strategy (e.g., NVFP4), multiple observers can be fused to share a `global_scale`.

*   **`FusionHandler`**: Manages shared statistics across a group of fused observers [src/llmcompressor/observers/base.py:58]() and [src/llmcompressor/observers/fusion.py]().
*   **`get_global_scale()`**: Computes `global_absmax` as the maximum across the current observer and all fused observers via the `FusionHandler` [src/llmcompressor/observers/base.py:78-96]().
*   **`fuse_weight_observers()`**: Automatically links observers for layers that are typically fused in vLLM (e.g., `q_proj`, `k_proj`, `v_proj`, `gate_proj`, `up_proj`) [src/llmcompressor/observers/helpers.py:161-168]().

**Sources:** [src/llmcompressor/observers/base.py:58-96](), [src/llmcompressor/observers/helpers.py:161-214]()

---

# Page: Pipeline Processing Strategies

# Pipeline Processing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/big_models_and_distributed/sequential_onloading.md](docs/guides/big_models_and_distributed/sequential_onloading.md)
- [examples/big_models_with_sequential_onloading/README.md](examples/big_models_with_sequential_onloading/README.md)
- [src/llmcompressor/args/dataset_arguments.py](src/llmcompressor/args/dataset_arguments.py)
- [src/llmcompressor/core/state.py](src/llmcompressor/core/state.py)
- [src/llmcompressor/datasets/__init__.py](src/llmcompressor/datasets/__init__.py)
- [src/llmcompressor/datasets/utils.py](src/llmcompressor/datasets/utils.py)
- [src/llmcompressor/entrypoints/oneshot.py](src/llmcompressor/entrypoints/oneshot.py)
- [src/llmcompressor/modeling/offset_norm.py](src/llmcompressor/modeling/offset_norm.py)
- [src/llmcompressor/modifiers/awq/__init__.py](src/llmcompressor/modifiers/awq/__init__.py)
- [src/llmcompressor/pipelines/basic/pipeline.py](src/llmcompressor/pipelines/basic/pipeline.py)
- [src/llmcompressor/pipelines/cache.py](src/llmcompressor/pipelines/cache.py)
- [src/llmcompressor/pipelines/registry.py](src/llmcompressor/pipelines/registry.py)
- [src/llmcompressor/pipelines/sequential/pipeline.py](src/llmcompressor/pipelines/sequential/pipeline.py)
- [tests/llmcompressor/pipelines/test_basic.py](tests/llmcompressor/pipelines/test_basic.py)
- [tests/llmcompressor/pipelines/test_cache.py](tests/llmcompressor/pipelines/test_cache.py)
- [tests/llmcompressor/pipelines/test_registry.py](tests/llmcompressor/pipelines/test_registry.py)

</details>



The pipeline processing system provides modular execution strategies for calibrating and compressing large language models (LLMs) with varying architectural constraints, memory budgets, and accuracy requirements. It coordinates data flow through models, manages activation caching, handles distributed or single-device execution, and ensures proper propagation of compression errors (quantization noise) across layers.

Sources: [src/llmcompressor/pipelines/registry.py:1-60](), [src/llmcompressor/pipelines/sequential/pipeline.py:80-111]()

---

## 1. Pipeline Architecture & Registry

The pipeline framework is anchored by the `CalibrationPipeline` abstract base class, which inherits from `RegistryMixin` to implement a dynamic factory pattern [src/llmcompressor/pipelines/registry.py:17-18](). Pipelines are registered via decorators (e.g., `@CalibrationPipeline.register("sequential")`) and can be explicitly specified or automatically inferred from the active compression modifiers [src/llmcompressor/pipelines/registry.py:28-60]().

Title: Pipeline Selection and Code Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["UserPipelineSelection"]
        ModifierConfig["CompressionModifiers"]
    end

    subgraph "CodeEntitySpace"
        Registry["CalibrationPipeline.from_modifiers()<br/>src/llmcompressor/pipelines/registry.py"]
        Infer["CalibrationPipeline._infer_pipeline()<br/>src/llmcompressor/pipelines/registry.py"]
        Basic["BasicPipeline<br/>src/llmcompressor/pipelines/basic/pipeline.py"]
        Seq["SequentialPipeline<br/>src/llmcompressor/pipelines/sequential/pipeline.py"]
        DataFree["DataFreePipeline<br/>src/llmcompressor/pipelines/registry.py"]
    end

    UserRequest -->|"User Argument"| Registry
    ModifierConfig -->|"Requires Calibration?"| Infer
    Infer --> Registry
    Registry -->|"Register: basic"| Basic
    Registry -->|"Register: sequential"| Seq
    Registry -->|"Register: datafree"| DataFree
```

**Pipeline Selection and Code Mapping**  
Sources: [src/llmcompressor/pipelines/registry.py:17-60](), [src/llmcompressor/pipelines/basic/pipeline.py:13-39]()

---

## 2. Comparison of Pipeline Strategies

LLM Compressor implements four core strategies tailored to different algorithm requirements and hardware limits:

| Pipeline Strategy | Class Name | Primary Use Case | Memory Impact | Accuracy Trade-off |
| :--- | :--- | :--- | :--- | :--- |
| **Basic** | `BasicPipeline` | Standard calibration without graph tracing or error propagation [src/llmcompressor/pipelines/basic/pipeline.py:22-25](). | Moderate (Entire model in VRAM) | Baseline quantization accuracy. |
| **Sequential** | `SequentialPipeline` | GPTQ, AWQ, or AutoRound workflows requiring block-wise error propagation [src/llmcompressor/pipelines/sequential/pipeline.py:80-97](). | Low-to-Moderate (CPU offloading via `IntermediatesCache`) [src/llmcompressor/pipelines/cache.py:69-75](). | Highest accuracy (preserves inter-layer dependencies). |
| **Independent** | `IndependentPipeline` | Isolated layer-by-layer optimization without downstream chaining. | Moderate | Lower than sequential, faster execution. |
| **Data-Free** | `DataFreePipeline` | Weight-only or weight-and-bias rotation methods (e.g., `SpinQuantModifier`, `QuIPModifier`) [src/llmcompressor/pipelines/registry.py:58-60](). | Minimal (No activation dataloader iteration). | Algorithm-dependent. |

Sources: [src/llmcompressor/pipelines/registry.py:28-60](), [src/llmcompressor/pipelines/basic/pipeline.py:22-38](), [src/llmcompressor/pipelines/cache.py:69-75]()

---

## 3. Sequential Pipeline & Subgraph Partitioning

`SequentialPipeline` is the default execution strategy for calibration-heavy techniques (e.g., GPTQ and AWQ) [src/llmcompressor/pipelines/sequential/pipeline.py:80-88](). It uses PyTorch FX tracing to divide the model into disjoint subgraphs [docs/guides/big_models_and_distributed/sequential_onloading.md:23-26]().

### Graph Tracing and Execution Flow

1. **Subgraph Partitioning**: The model is parsed into executable blocks using `infer_sequential_targets()` and `trace_graph()` [src/llmcompressor/pipelines/sequential/pipeline.py:129-136]().
2. **Dual-Pass Execution**: For each batch and subgraph, data passes through twice:
   - *Pass 1 (Calibration)*: Triggers observation hooks (e.g., Hessian accumulation in `GPTQModifier`) [src/llmcompressor/pipelines/sequential/pipeline.py:90-95]().
   - *Pass 2 (Propagation)*: Disables hooks (`DisableQuantization`), executes the compressed subgraph, and captures outputs to update the intermediate activation cache [src/llmcompressor/pipelines/sequential/pipeline.py:90-97]().

Title: Sequential Dual-Pass Execution & Activation Management
```mermaid
sequenceDiagram
    participant Pipeline as "SequentialPipeline<br/>src/llmcompressor/pipelines/sequential/pipeline.py"
    participant Cache as "IntermediatesCache<br/>src/llmcompressor/pipelines/cache.py"
    participant Subgraph as "Subgraph.forward()"
    participant Modifiers as "Compression Modifiers"

    Note over Pipeline: "Iterate through partitioned subgraphs"
    Pipeline->>Cache: "fetch(batch_idx, input_names)"
    Cache-->>Pipeline: "Onloaded input tensors"

    Note over Pipeline,Modifiers: "Pass 1: Calibration (Hooks Enabled)"
    Pipeline->>Subgraph: "subgraph.forward(model, **inputs)"
    Subgraph->>Modifiers: "Accumulate statistics / Hessians"

    Pipeline->>Pipeline: "LifecycleCallbacks.sequential_epoch_end()"

    Note over Pipeline,Modifiers: "Pass 2: Propagation (Hooks Disabled)"
    Pipeline->>Pipeline: "DisableQuantization.enter()"
    Pipeline->>Subgraph: "subgraph.forward(model, **inputs)"
    Subgraph-->>Pipeline: "Compressed activations"
    Pipeline->>Cache: "update(batch_idx, outputs)"
    Pipeline->>Cache: "delete(batch_idx, consumed_names)"
```

**Sequential Execution Flow and Activation Management**  
Sources: [src/llmcompressor/pipelines/sequential/pipeline.py:90-175](), [src/llmcompressor/pipelines/cache.py:141-190]()

---

## 4. Intermediate Caching System (`IntermediatesCache`)

To prevent Out-Of-Memory (OOM) errors on large language models (such as 70B+ parameter models), `IntermediatesCache` manages the offloading and onloading of intermediate activation tensors [src/llmcompressor/pipelines/cache.py:69-79]().

- **CPU Offloading**: Intermediates are automatically moved from GPU VRAM to CPU memory (`offload_device`) upon storage [src/llmcompressor/pipelines/cache.py:69-75]().
- **Non-Blocking Onloading**: Supports `pin_memory()` to optimize Host-to-Device (H2D) tensor transfers during subgraph execution [src/llmcompressor/pipelines/cache.py:163-179]().
- **Background Prefetching**: `iter_prefetch()` overlaps I/O operations by fetching upcoming batches in a background worker thread [src/llmcompressor/pipelines/cache.py:69-78]().
- **Memory Reclamation**: `delete()` aggressively purges consumed tensors to keep peak memory usage minimal [src/llmcompressor/pipelines/cache.py:189-202]().

Sources: [src/llmcompressor/pipelines/cache.py:69-235](), [docs/guides/big_models_and_distributed/sequential_onloading.md:1-22]()

---

## 5. Basic and Data-Free Pipelines

### BasicPipeline
The `BasicPipeline` executes calibration across the entire model as a single monolithic block without tracing or inter-layer error propagation [src/llmcompressor/pipelines/basic/pipeline.py:22-25](). It is invoked by delegating to `SequentialPipeline` with root-level targets (`sequential_targets=[""]`) [src/llmcompressor/pipelines/basic/pipeline.py:31-38]().

### DataFreePipeline
When compression recipes rely entirely on weight-only formats (e.g., `W4A16`) or algebraic transformations (`SpinQuantModifier`, `QuIPModifier`) that do not require calibration datasets [src/llmcompressor/pipelines/registry.py:56-60](), the `DataFreePipeline` is selected. It bypasses dataloader iteration, keeping execution lightweight and rapid.

Sources: [src/llmcompressor/pipelines/basic/pipeline.py:13-38](), [src/llmcompressor/pipelines/registry.py:56-60]()

---

# Page: Sequential Tracing & Subgraph Execution

# Sequential Tracing & Subgraph Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/bench_trace_subgraphs.py](benchmarks/bench_trace_subgraphs.py)
- [benchmarks/trace_subgraphs/README.md](benchmarks/trace_subgraphs/README.md)
- [benchmarks/trace_subgraphs/benchmark.py](benchmarks/trace_subgraphs/benchmark.py)
- [examples/quantizing_moe/kimi_k3_example.py](examples/quantizing_moe/kimi_k3_example.py)
- [src/llmcompressor/modeling/kimi_k3/modeling_kimi_linear.py](src/llmcompressor/modeling/kimi_k3/modeling_kimi_linear.py)
- [src/llmcompressor/modeling/patch/kimi_k3_patch.py](src/llmcompressor/modeling/patch/kimi_k3_patch.py)
- [src/llmcompressor/pipelines/sequential/ast_helpers.py](src/llmcompressor/pipelines/sequential/ast_helpers.py)
- [src/llmcompressor/pipelines/sequential/ast_utils/__init__.py](src/llmcompressor/pipelines/sequential/ast_utils/__init__.py)
- [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py](src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py)
- [src/llmcompressor/pipelines/sequential/ast_utils/control_flow_analyzer.py](src/llmcompressor/pipelines/sequential/ast_utils/control_flow_analyzer.py)
- [src/llmcompressor/pipelines/sequential/ast_utils/name_analyzer.py](src/llmcompressor/pipelines/sequential/ast_utils/name_analyzer.py)
- [src/llmcompressor/pipelines/sequential/helpers.py](src/llmcompressor/pipelines/sequential/helpers.py)
- [src/llmcompressor/pipelines/sequential/transformers_helpers.py](src/llmcompressor/pipelines/sequential/transformers_helpers.py)
- [src/llmcompressor/transformers/tracing/debug.py](src/llmcompressor/transformers/tracing/debug.py)
- [tests/llmcompressor/pipelines/sequential/ast_utils.py/test_auto_wrapper.py](tests/llmcompressor/pipelines/sequential/ast_utils.py/test_auto_wrapper.py)
- [tests/llmcompressor/pipelines/sequential/test_ast_helpers.py](tests/llmcompressor/pipelines/sequential/test_ast_helpers.py)
- [tests/llmcompressor/pipelines/sequential/test_cache_tracing.py](tests/llmcompressor/pipelines/sequential/test_cache_tracing.py)
- [tests/llmcompressor/pipelines/sequential/test_helpers.py](tests/llmcompressor/pipelines/sequential/test_helpers.py)
- [tests/llmcompressor/pipelines/sequential/test_layerwise_pipeline.py](tests/llmcompressor/pipelines/sequential/test_layerwise_pipeline.py)
- [tests/llmcompressor/pipelines/sequential/test_transformers_helpers.py](tests/llmcompressor/pipelines/sequential/test_transformers_helpers.py)
- [tests/llmcompressor/transformers/tracing/test_debug_args.py](tests/llmcompressor/transformers/tracing/test_debug_args.py)
- [tests/llmcompressor/transformers/tracing/test_models.py](tests/llmcompressor/transformers/tracing/test_models.py)

</details>



## Purpose and Scope

This document explains the symbolic tracing and subgraph execution system used by `SequentialPipeline` for memory-efficient calibration of large language models. The system traces a model's computation graph, partitions it into executable subgraphs aligned with sequential targets (e.g., decoder layers), and executes them sequentially while managing intermediate activations via an `IntermediatesCache`. [src/llmcompressor/pipelines/sequential/helpers.py:34-49](), [src/llmcompressor/pipelines/sequential/helpers.py:52-65](), [src/llmcompressor/pipelines/sequential/pipeline.py:52-81]()

The sequential tracing system is critical for applying post-training compression techniques like GPTQ, AWQ, and AutoRound to models that exceed available GPU memory by processing the model layer-by-layer. [src/llmcompressor/pipelines/sequential/pipeline.py:61-68]()

Sources: [src/llmcompressor/pipelines/sequential/helpers.py:34-49](), [src/llmcompressor/pipelines/sequential/helpers.py:52-65](), [src/llmcompressor/pipelines/sequential/pipeline.py:52-81]()

---

## System Overview

The sequential tracing system enables calibration of models that are too large to fit in GPU memory by:

1.  **Symbolic Tracing**: Capturing the model's computation graph using `HFTracer` with extensions for transformer models. [src/llmcompressor/pipelines/sequential/helpers.py:31-31](), [src/llmcompressor/pipelines/sequential/transformers_helpers.py:33-33]()
2.  **AST Autowrapping**: Automatically wrapping untraceable code patterns (like dynamic `if` statements or starred unpacking) using Abstract Syntax Tree (AST) transformations so they can be included in the trace via `AutoWrapper`. [src/llmcompressor/pipelines/sequential/ast_helpers.py:14-14](), [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py:12-23]()
3.  **Subgraph Partitioning**: Dividing the graph into executable segments aligned with `sequential_targets` using topological sorting via `topological_partition`. [src/llmcompressor/pipelines/sequential/helpers.py:27-30](), [src/llmcompressor/pipelines/sequential/transformers_helpers.py:33-33]()
4.  **Sequential Execution**: Running `Subgraph` objects one at a time, managing intermediate activations to minimize memory footprint. [src/llmcompressor/pipelines/sequential/helpers.py:52-65](), [src/llmcompressor/pipelines/sequential/pipeline.py:136-160]()

### Tracing and Partitioning Flow

```mermaid
graph TB
    subgraph TracingPhase["Tracing Phase (trace_subgraphs)"]
        Input["sample_input"]
        Targets["sequential_targets"]
        Ancestors["get_sequential_ancestors"]
        AST["autowrap_forwards"]
        Trace["SequentialTracer.trace"]
        Graph["GraphModule"]
    end
    
    subgraph PartitioningPhase["Partitioning Phase"]
        Topo["topological_partition"]
        CreateSubs["partition_graph"]
        TraceCons["trace_consumed_names"]
        Subgraphs["list_Subgraph"]
    end
    
    Input --> Trace
    Targets --> Ancestors
    Ancestors --> AST
    AST --> Trace
    Trace --> Graph
    
    Graph --> Topo
    Targets --> Topo
    Topo --> CreateSubs
    CreateSubs --> TraceCons
    TraceCons --> Subgraphs
```

**Diagram: Sequential Tracing and Partitioning Logic**

Sources: [src/llmcompressor/pipelines/sequential/helpers.py:34-168]()

---

## HFTracer and SequentialTracer

### HFTracer
`HFTracer` is a specialized tracer defined in `src/llmcompressor/pipelines/sequential/transformers_helpers.py` that extends `torch.fx.Tracer`. It is designed to handle Hugging Face transformer models, ensuring that metadata, parameter/buffer name caches, and specific transformer-specific attributes (like `DynamicCache`) are handled correctly during symbolic tracing. [src/llmcompressor/pipelines/sequential/transformers_helpers.py:33-33](), [tests/llmcompressor/pipelines/sequential/test_transformers_helpers.py:107-127]()

### SequentialTracer
`SequentialTracer` extends `HFTracer` to avoid tracing inside sequential targets. This prevents the generation of excessively large graphs and ensures that modules identified as targets are treated as leaf modules during the trace. [src/llmcompressor/pipelines/sequential/transformers_helpers.py:33-33]()

```mermaid
classDiagram
    class Tracer {
        <<torch.fx>>
    }
    class HFTracer {
        +trace(model, dummy_inputs)
        +_parameter_to_name
        +_buffer_to_name
    }
    
    class SequentialTracer {
        +ancestors: set[Module]
        +is_leaf_module(module, name)
        +create_arg(a)
    }
    
    class Subgraph {
        +graph: Graph
        +input_names: set[str]
        +consumed_names: set[str]
        +forward(*args, **kwargs)
        +submodules(model, recurse)
    }
    
    Tracer <|-- HFTracer
    HFTracer <|-- SequentialTracer
    SequentialTracer ..> Subgraph : "Generated by trace_subgraphs"
```

**Diagram: Tracer Class Hierarchy and Subgraph Relationship**

Sources: [src/llmcompressor/pipelines/sequential/transformers_helpers.py:33-33](), [src/llmcompressor/pipelines/sequential/helpers.py:52-126](), [tests/llmcompressor/pipelines/sequential/test_transformers_helpers.py:107-192]()

---

## AST Autowrapping for Untraceable Code

PyTorch's symbolic tracing cannot handle certain Python constructs, such as data-dependent control flow, starred unpacking, or custom ignored callables. The `AutoWrapper` class (`src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py`) and helper utilities (`src/llmcompressor/pipelines/sequential/ast_helpers.py`) use AST transformations to identify these patterns and wrap them in `torch.fx.wrap` decorated functions. [src/llmcompressor/pipelines/sequential/ast_helpers.py:60-136](), [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py:12-23]()

### Untraceable Patterns
The system identifies and wraps code that contains:
- **If statements & IfExp**: Conditions that cannot be statically evaluated or contain assignments/walrus operators. [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py:100-146]()
- **Starred unpacking**: Starred tuple or argument unpacking (e.g., `*args`, `**kwargs`). [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py:148-163]()
- **Ignored functions & methods**: Specific functions or class methods that match the ignore list or are known to cause tracing issues. [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py:165-177]()

### NameAnalyzer & Autowrap Process
`NameAnalyzer` (`src/llmcompressor/pipelines/sequential/ast_utils/name_analyzer.py`) determines unbound, assigned, and conditionally assigned names in code segments to construct valid function signatures for wrapper functions. [src/llmcompressor/pipelines/sequential/ast_utils/name_analyzer.py:7-30]()

The `autowrap_forwards` context manager extracts the source code of a module's `forward` method using `get_unwrapped_forward`, applies `AutoWrapper`, and recompiles the function into the module's namespace. [src/llmcompressor/pipelines/sequential/ast_helpers.py:18-136]()

Sources: [src/llmcompressor/pipelines/sequential/ast_helpers.py:18-136](), [src/llmcompressor/pipelines/sequential/ast_utils/auto_wrapper.py:12-44](), [src/llmcompressor/pipelines/sequential/ast_utils/name_analyzer.py:7-52]()

---

## Subgraph Objects and Memory Management

### The Subgraph Class
A `Subgraph` (`src/llmcompressor/pipelines/sequential/helpers.py`) represents an executable partition of the model's graph. [src/llmcompressor/pipelines/sequential/helpers.py:51-65]()

| Attribute | Description |
| :--- | :--- |
| `graph` | The `torch.fx.Graph` containing the operations for this segment. [src/llmcompressor/pipelines/sequential/helpers.py:62-62]() |
| `input_names` | Set of argument names required as input for the subgraph. [src/llmcompressor/pipelines/sequential/helpers.py:63-63]() |
| `consumed_names` | Set of argument names no longer needed after this subgraph. [src/llmcompressor/pipelines/sequential/helpers.py:64-64]() |
| `_code` | Compiled PythonCode object used for fast dynamic execution. [src/llmcompressor/pipelines/sequential/helpers.py:65-65]() |

The `forward` method dynamically compiles and executes the subgraph's code. It uses `append_autowrap_source_on_fail` to provide detailed error messages and annotated source code snippets if execution fails. [src/llmcompressor/pipelines/sequential/helpers.py:96-112](), [src/llmcompressor/pipelines/sequential/ast_helpers.py:138-162]()

### Topological Partitioning & IntermediatesCache
The system uses `topological_partition` to divide the `GraphModule` into segments based on `sequential_targets`. It tracks tensor lifetimes with `trace_consumed_names` to identify which intermediate activations can be dropped immediately after use. The `IntermediatesCache` manages these activations across subgraph boundaries. [src/llmcompressor/pipelines/sequential/helpers.py:27-30](), [tests/llmcompressor/pipelines/sequential/test_helpers.py:161-204]()

```mermaid
sequenceDiagram
    participant SequentialPipeline as "SequentialPipeline"
    participant IntermediatesCache as "IntermediatesCache"
    participant Subgraph as "Subgraph"
    
    SequentialPipeline->>Subgraph: forward(model, **inputs)
    Subgraph-->>SequentialPipeline: outputs (dict)
    SequentialPipeline->>IntermediatesCache: update(batch_idx, outputs)
    Note over IntermediatesCache: Store non-consumed intermediates
    SequentialPipeline->>IntermediatesCache: delete(batch_idx, Subgraph.consumed_names)
    Note over IntermediatesCache: Free memory from consumed tensors
```

**Diagram: Subgraph Execution and Memory Cleanup**

Sources: [src/llmcompressor/pipelines/sequential/helpers.py:51-125](), [tests/llmcompressor/pipelines/sequential/test_helpers.py:161-204](), [tests/llmcompressor/pipelines/sequential/test_layerwise_pipeline.py:1-158]()

---

## Tracing Debug Tooling & Diagnostics

Developers can verify model traceability and debug partitioning issues using the `trace` utility in `llmcompressor.transformers.tracing.debug` (`src/llmcompressor/transformers/tracing/debug.py`). [src/llmcompressor/transformers/tracing/debug.py:34-44]()

### CLI and API Usage
The `trace` function loads a model (with dummy weights by default via `skip_weights_download`), constructs sample data using `TextGenerationDataset`, infers sequential targets via `get_no_split_params`, and executes `trace_subgraphs`. [src/llmcompressor/transformers/tracing/debug.py:67-122]()

### OOM Handling & Diagnostics
During execution, `handle_sequential_oom` catches GPU out-of-memory errors and logs guidance for tuning `targets_per_subgraph` or adjusting `tracing_ignore`. [src/llmcompressor/pipelines/sequential/helpers.py:30-43](), [src/llmcompressor/pipelines/sequential/pipeline.py:52-81]()

Sources: [src/llmcompressor/transformers/tracing/debug.py:34-122](), [src/llmcompressor/pipelines/sequential/helpers.py:30-49]()

---

# Page: Compression Techniques

# Compression Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)

</details>



This page provides a high-level overview of the model compression techniques, formats, and algorithms supported in `llm-compressor`. The library provides modular components to optimize models for deployment with vLLM [README.md:27-31](). 

For detailed technical specifications, algorithms, and implementation deep-dives, see the child pages: [Quantization Overview](#4.1), [GPTQ Quantization](#4.2), [AWQ Quantization](#4.3), [SmoothQuant & Activation Smoothing](#4.4), [AutoRound Quantization](#4.5), [Sparsification & Expert Pruning](#4.6), [Transform Modifiers](#4.7), [Compression Formats & Model Saving](#4.8), and [HIGGS Mixed-Precision & QAD](#4.9).

## Compression Technique Categories

`llm-compressor` organizes optimization workflows into modular phases executed through the modifier system and compression formats.

| Category | Approach | Typical Compression Ratio | Accuracy Impact |
|----------|----------|---------------------------|-----------------|
| **Quantization** | Reduce numerical precision of weights and activations | 2x–8x | Low to moderate |
| **Sparsification & Pruning** | Remove redundant weights or collapse low-saliency mixture-of-experts (MoE) | 1.5x–4x | Low to moderate |
| **Transformations** | Rotations (SpinQuant) and channel smoothing (SmoothQuant) | N/A (Pre-processing) | Improves recovery |

Sources: [docs/guides/compression_schemes.md:1-12](), [docs/steps/choosing-scheme.md:11-20]()

## Quantization and Modifier Code Mapping

The following diagram bridges conceptual quantization algorithms to their underlying Python class implementations in the codebase.

```mermaid
graph TD
    subgraph "Conceptual Quantization"
        AlgGPTQ["GPTQ Algorithm"]
        AlgAWQ["AWQ Algorithm"]
        AlgSmooth["SmoothQuant Smoothing"]
        AlgRound["AutoRound Optimization"]
        AlgQAD["Quantization-Aware Distillation"]
    end

    subgraph "Code Entity Space"
        GPTQMod["GPTQModifier<br/>llmcompressor.modifiers.gptq.base"]
        AWQMod["AWQModifier<br/>llmcompressor.modifiers.transform.awq.base"]
        SmoothMod["SmoothQuantModifier<br/>llmcompressor.modifiers.transform.smoothquant.base"]
        RoundMod["AutoRoundModifier<br/>llmcompressor.modifiers.autoround.base"]
        QADMod["QADModifier<br/>llmcompressor.modifiers.quantization.qad"]
    end

    AlgGPTQ --> GPTQMod
    AlgAWQ --> AWQMod
    AlgSmooth --> SmoothMod
    AlgRound --> RoundMod
    AlgQAD --> QADMod
```

Sources: [src/llmcompressor/modifiers/gptq/base.py:47-52](), [src/llmcompressor/modifiers/transform/awq/base.py:55-67](), [src/llmcompressor/modifiers/transform/smoothquant/base.py:63-69]()

## Transform, Pruning, and Saving Code Mapping

The following diagram associates transform, expert pruning, and serialization features with their corresponding codebase entities.

```mermaid
graph TD
    subgraph "Transform & Pruning Concepts"
        ConceptSpin["Offline Hadamard Rotations"]
        ConceptREAP["Router-weighted Expert Pruning"]
        ConceptMoNe["MoNe Expert Novice Collapsing"]
        ConceptSave["Model Serialization"]
    end

    subgraph "Code Entity Space"
        SpinConv["SpinQuantConverter<br/>llmcompressor.transformers.tracing"]
        REAPMod["REAPModifier<br/>llmcompressor.modifiers.pruning.reap"]
        MoNeMod["MoNeModifier<br/>llmcompressor.modifiers.pruning.mone"]
        Compressor["ModelCompressor<br/>compressed_tensors.compressors"]
    end

    ConceptSpin --> SpinConv
    ConceptREAP --> REAPMod
    ConceptMoNe --> MoNeMod
    ConceptSave --> Compressor
```

Sources: [README.md:52-64](), [docs/index.md:26-36]()

## Overview of Supported Techniques

### 4.1 Quantization Overview
Introduces foundational quantization concepts, including `QuantizationScheme`, `QuantizationArgs`, and granularities (`TENSOR`, `GROUP`, `CHANNEL`, `TOKEN`, `BLOCK`). Supports formats ranging from standard W8A8 and W4A16 to microscale formats like FP8, NVFP4, MXFP4, MXFP6, and MXFP8 [docs/guides/compression_schemes.md:1-14]().
- For details, see [Quantization Overview](#4.1).

### 4.2 GPTQ Quantization
Implements second-order Hessian-based weight quantization via `GPTQModifier`. Features block-wise error propagation, activation ordering, batched MoE compression, dampening, and Triton kernel acceleration [README.md:62]().
- For details, see [GPTQ Quantization](#4.2).

### 4.3 AWQ Quantization
Details `AWQModifier` for activation-aware weight quantization. Utilizes grid search optimization, `duo_scaling`, static/dynamic `AWQMapping` resolution, and loss masking to preserve salient weight channels.
- For details, see [AWQ Quantization](#4.3).

### 4.4 SmoothQuant & Activation Smoothing
Describes `SmoothQuantModifier` and `LogarithmicEqualizationModifier`. Performs channel-wise smoothing to migrate outlier activation scales into weights, preparing models for quantization without accuracy degradation.
- For details, see [SmoothQuant & Activation Smoothing](#4.4).

### 4.5 AutoRound Quantization
Covers `AutoRoundModifier`, which applies signed gradient descent optimization to fine-tune rounding and clipping ranges. Integrates with the external `auto_round` library, supporting DDP and block-wise tuning.
- For details, see [AutoRound Quantization](#4.5).

### 4.6 Sparsification & Expert Pruning
Covers legacy pruning methods, alongside advanced MoE pruning techniques like REAP (Router-weighted Expert Activation Pruning) and MoNe (which collapses low-saliency experts into novice vectors instead of removing them). Includes saliency report generation [README.md:57-58]().
- For details, see [Sparsification & Expert Pruning](#4.6).

### 4.7 Transform Modifiers
Explains `SpinQuantModifier` (R1-R4 Hadamard rotations, norm fusion), `QuIPModifier`, offline `SpinQuantConverter` checkpoint manipulation, and `imatrix` importance score gathering [README.md:59]().
- For details, see [Transform Modifiers](#4.7).

### 4.8 Compression Formats & Model Saving
Describes the `compressed-tensors` format and `ModelCompressor` integrations. Covers format selection, `save_checkpoint`, config resaving, run-compressed paths, and checkpoint conversion utilities [docs/steps/choosing-scheme.md:75-83]().
- For details, see [Compression Formats & Model Saving](#4.8).

### 4.9 HIGGS Mixed-Precision & QAD
Documents the HIGGS entrypoint for layer MSE sensitivity analysis and integer linear programming (ILP) bitwidth solving, alongside `QADModifier` for block-wise quantization-aware distillation [README.md:54-55]().
- For details, see [HIGGS Mixed-Precision & QAD](#4.9).

Sources: [README.md:52-64](), [docs/guides/compression_schemes.md:1-14](), [docs/steps/choosing-scheme.md:75-83]()

---

# Page: Quantization Overview

# Quantization Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py](examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py)
- [examples/quantization_non_uniform/quantization_int4_int8.py](examples/quantization_non_uniform/quantization_int4_int8.py)
- [examples/quantization_non_uniform/quantization_nvfp4_fp8.py](examples/quantization_non_uniform/quantization_nvfp4_fp8.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [src/llmcompressor/modifiers/quantization/calibration.py](src/llmcompressor/modifiers/quantization/calibration.py)
- [src/llmcompressor/modifiers/quantization/quantization/base.py](src/llmcompressor/modifiers/quantization/quantization/base.py)
- [src/llmcompressor/modifiers/quantization/quantization/mixin.py](src/llmcompressor/modifiers/quantization/quantization/mixin.py)
- [src/llmcompressor/observers/__init__.py](src/llmcompressor/observers/__init__.py)
- [src/llmcompressor/observers/base.py](src/llmcompressor/observers/base.py)
- [src/llmcompressor/observers/helpers.py](src/llmcompressor/observers/helpers.py)
- [src/llmcompressor/observers/min_max.py](src/llmcompressor/observers/min_max.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)
- [tests/llmcompressor/modifiers/calibration/test_lifecycle.py](tests/llmcompressor/modifiers/calibration/test_lifecycle.py)
- [tests/llmcompressor/modifiers/quantization/test_sequential_observation.py](tests/llmcompressor/modifiers/quantization/test_sequential_observation.py)
- [tests/llmcompressor/observers/test_helpers.py](tests/llmcompressor/observers/test_helpers.py)
- [tests/llmcompressor/observers/test_min_max.py](tests/llmcompressor/observers/test_min_max.py)

</details>



## Purpose and Scope

This page introduces the foundational concepts, data structures, and APIs for post-training quantization (PTQ) and quantization-aware training (QAT) in `llm-compressor` [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31](). It covers core configuration abstractions (`QuantizationScheme`, `QuantizationArgs`), granularity strategies (`TENSOR`, `GROUP`, `CHANNEL`, `TOKEN`, `BLOCK`, `TENSOR_GROUP`) [src/llmcompressor/observers/helpers.py:28-158](), group-size divisibility validation [src/llmcompressor/modifiers/quantization/group_size_validation.py](), the observer and calibration system [src/llmcompressor/modifiers/quantization/calibration.py:36-187](), and supported numerical formats (`W8A8`, `W4A16`, `W4A4`, `FP8`, `NVFP4`, `MXFP4/6/8`) [docs/guides/compression_schemes.md:1-90]().

For specific optimization algorithms such as GPTQ, AWQ, and SmoothQuant, see sections 4.2, 4.3, and 4.4. For checkpoint conversion and saving, see section 4.8.

Sources: [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31](), [src/llmcompressor/observers/helpers.py:28-158](), [src/llmcompressor/modifiers/quantization/calibration.py:36-187](), [docs/guides/compression_schemes.md:1-90]()

---

## Core Data Structures & Configuration

Quantization in `llm-compressor` is defined by structured Pydantic models provided via `compressed-tensors` and wrapped by `QuantizationMixin` and `QuantizationModifier` [src/llmcompressor/modifiers/quantization/quantization/mixin.py:59-142]().

### QuantizationScheme

A `QuantizationScheme` specifies the rules for targeting modules and configuring their weights, input activations, output activations, and attention states [src/llmcompressor/modifiers/quantization/quantization/mixin.py:82-125]().

*   `targets`: List of module names or regex selectors (e.g., `["Linear"]`) [src/llmcompressor/modifiers/quantization/quantization/mixin.py:131]()
*   `weights`: `QuantizationArgs` governing weight tensor compression [src/llmcompressor/modifiers/quantization/quantization/mixin.py:15-18]()
*   `input_activations`: `QuantizationArgs` governing input activation quantization [src/llmcompressor/modifiers/quantization/quantization/mixin.py:15-18]()
*   `output_activations`: `QuantizationArgs` governing output activation quantization [src/llmcompressor/modifiers/quantization/quantization/mixin.py:15-18]()

### QuantizationArgs

`QuantizationArgs` defines the precise numerical attributes of a quantization target [src/llmcompressor/modifiers/quantization/quantization/mixin.py:13-18]()`:
*   `num_bits`: Bit-width (e.g., `4`, `8`)
*   `type`: Data type representation (`"int"` or `"float"`)
*   `symmetric`: Boolean indicating symmetric vs. asymmetric quantization bounds
*   `strategy`: Granularity strategy (`QuantizationStrategy`)
*   `group_size`: Sub-vector size when using `GROUP` or `TENSOR_GROUP` strategies
*   `observer`: Registered observer identifier string (e.g., `"minmax"`, `"mse"`, `"memoryless_minmax"`) [src/llmcompressor/modifiers/quantization/calibration.py:65-83]()
*   `dynamic`: Flag indicating whether activation scales are computed dynamically at runtime (`True`/`False` or `DynamicType.LOCAL`) [src/llmcompressor/modifiers/quantization/calibration.py:167-168]()
*   `bypass_divisibility_checks`: Skips weight column divisibility validation against `group_size` when set to `True` [src/llmcompressor/modifiers/quantization/quantization/mixin.py:125-127]()

```mermaid
graph TB
    subgraph "CodeEntitySpace"
    QM[QuantizationModifier] --> QMX[QuantizationMixin]
    QMX --> QC[QuantizationConfig]
    QC --> QS[QuantizationScheme]
    QS --> QA[QuantizationArgs]
    end
    
    subgraph "NaturalLanguageSpace"
    NL_Mod["Modifier Entrypoints"] -.-> QM
    NL_Mix["Configuration Mixin"] -.-> QMX
    NL_Conf["Config Groups Dict"] -.-> QC
    NL_Scheme["Target Schemes"] -.-> QS
    NL_Args["Bitwidth Strategy & Observers"] -.-> QA
    end
```
Sources: [src/llmcompressor/modifiers/quantization/quantization/mixin.py:59-142](), [src/llmcompressor/modifiers/quantization/quantization/base.py:26-58]()

---

## Quantization Strategies & Tensor Reshaping

Strategies dictate the dimensions across which scales and zero points are calculated [src/llmcompressor/observers/helpers.py:28-33](). The observer system reshapes tensors via `flatten_for_calibration` before computing statistics [src/llmcompressor/observers/helpers.py:34-62]().

| Strategy Enum | Target Tensor | Shape Transformation (`num_observations, *qparam_shape, group_size`) |
| :--- | :--- | :--- |
| `QuantizationStrategy.TENSOR` | Weights / Activations | Global reduction across entire tensor [src/llmcompressor/observers/helpers.py:66-68](), [src/llmcompressor/observers/helpers.py:109-111]() |
| `QuantizationStrategy.GROUP` / `TENSOR_GROUP` | Weights / Activations | Sub-vector partitioning along columns by `group_size` [src/llmcompressor/observers/helpers.py:78-80](), [src/llmcompressor/observers/helpers.py:121-124]() |
| `QuantizationStrategy.CHANNEL` | Weights | Per-output-channel scaling [src/llmcompressor/observers/helpers.py:74-76]() |
| `QuantizationStrategy.TOKEN` | Activations | Per-token scaling along sequence dimensions [src/llmcompressor/observers/helpers.py:113-116]() |
| `QuantizationStrategy.BLOCK` | Weights | Two-dimensional block structures (e.g., `[height, width]` tiles with zero padding) [src/llmcompressor/observers/helpers.py:82-98]() |
| `QuantizationStrategy.ATTN_HEAD` | Attention States | Head-wise tensor slicing for KV caches [src/llmcompressor/observers/helpers.py:154-157]() |

Sources: [src/llmcompressor/observers/helpers.py:28-158](), [src/llmcompressor/modifiers/quantization/group_size_validation.py:1-46]()

---

## Observer System & Calibration Data Flow

Observers accumulate tensor statistics (`min_vals`, `max_vals`, histograms) during calibration forward passes [src/llmcompressor/observers/base.py:29-76]() and convert them into quantization parameters via `get_qparams()` [src/llmcompressor/observers/base.py:99-124]().

### Observer Types
*   **MinMax Observers**: `memoryless_minmax`, `static_minmax`, and moving-average `minmax` [src/llmcompressor/observers/min_max.py:10-68]()
*   **MSE Observers**: `mse`, `memoryless_mse`, and `nvfp4_expanded_mse` which optimize quantization error bounds via grid search [src/llmcompressor/modifiers/quantization/calibration.py:65-83](), [src/llmcompressor/observers/mse.py:13-157]()
*   **FusionHandler**: Manages shared `global_scale` calculations across fused module groups (e.g., Q/K/V attention projections, Gate/Up MLP projections) [src/llmcompressor/observers/base.py:58-97](), [src/llmcompressor/observers/helpers.py:161-168]()

```mermaid
sequenceDiagram
    participant Pipeline as "Pipeline/DataLoop"
    participant Modifier as "QuantizationModifier"
    participant Hook as "calibrate_input_hook"
    participant Obs as "Observer"
    
    Pipeline->>Modifier: on_calibration_start()
    Modifier->>Hook: Register forward pre-hooks on modules
    Pipeline->>Hook: Model forward pass with calibration batch
    Hook->>Obs: forward(observed_tensor)
    Note over Obs: update_statistics_from_observed()<br/>(min_vals, max_vals updated)
    Pipeline->>Modifier: on_sequential_epoch_end()
    Modifier->>Obs: get_qparams()
    Obs-->>Modifier: QParamsDict (scale, zero_point, global_scale)
    Modifier->>Module: update_qparams() stores parameters
```
Sources: [src/llmcompressor/modifiers/quantization/quantization/base.py:60-141](), [src/llmcompressor/modifiers/quantization/calibration.py:36-187](), [src/llmcompressor/observers/base.py:29-124]()

---

## Supported Formats & Quantization Schemes

`llm-compressor` and `compressed-tensors` support a wide spectrum of precisions and hardware-accelerated quantization layouts [docs/guides/compression_schemes.md:1-90](), [docs/index.md:65-81]():

| Format Scheme | Target Precisions | Weight Strategy | Activation Strategy | Minimum GPU Architecture |
| :--- | :--- | :--- | :--- | :--- |
| `W8A8-FP8` | Weights & Activations (FP8) | Channel / Tensor | Dynamic Token / Static | Hopper (SM89) [docs/index.md:73]() |
| `W8A8-INT8` | Weights & Activations (INT8) | Channel / Group | Dynamic / Static | Turing (SM75) [docs/index.md:72]() |
| `W4A16` | Weights (INT4/W4), Activations (FP16) | Group (e.g. 128) | Unquantized (16-bit) | Turing (SM75) [docs/index.md:78]() |
| `NVFP4` | Weights & Activations (NVFP4) | Group (16) + Global | Dynamic Group (16) | Blackwell (SM100) [docs/index.md:75]() |
| `MXFP4` | Weights & Activations (MXFP4) | Group (32) + E8M0 | Dynamic Group (32) | Blackwell (SM100) [docs/index.md:76]() |
| `MXFP6` | Weights & Activations (MXFP6) | Group (32) | Dynamic Group (32) | Blackwell (SM100) [docs/guides/compression_schemes.md:13-14]() |
| `MXFP8` | Weights & Activations (MXFP8) | Group (32) | Dynamic Group (32) | Blackwell (SM100) [docs/index.md:74]() |
| `MXFP4xFP8`| Weights (MXFP4), Activations (FP8) | Group (32) | Dynamic FP8 (128) | Hopper (SM90) [docs/index.md:77]() |

Sources: [docs/guides/compression_schemes.md:1-90](), [docs/index.md:65-81]()

---

## Quantization Lifecycle & Distributed Management

The lifecycle of model quantization is orchestrated through `QuantizationModifier` inheriting from `QuantizationMixin` [src/llmcompressor/modifiers/quantization/quantization/base.py:26](), [src/llmcompressor/modifiers/quantization/quantization/mixin.py:59]()`:
1.  **Initialization (`on_initialize`)**: Attaches quantization schemes and observer modules to matching layers [src/llmcompressor/modifiers/quantization/quantization/base.py:60-81](), [src/llmcompressor/modifiers/quantization/quantization/mixin.py:66-69]().
2.  **Calibration (`on_calibration_start` / `on_sequential_epoch_end`)**: Registers activation and weight hooks, runs calibration batches, and invokes `observe()` followed by `update_qparams()` [src/llmcompressor/modifiers/quantization/quantization/base.py:83-131]().
3.  **DDP Synchronization**: In Distributed Data Parallel execution, activation statistics are all-reduced across ranks via `sync_obs_act_stats()`, and weight modules are bin-packed (`greedy_bin_packing`) before parameter broadcast (`broadcast_qparams_and_cleanup`) [src/llmcompressor/modifiers/quantization/quantization/base.py:33-34](), [src/llmcompressor/modifiers/quantization/quantization/base.py:93-125]().
4.  **Freezing (`on_calibration_end`)**: Removes calibration hooks, freezes module quantization states (`freeze_module_quantization`), and enables simulated or compressed forward execution [src/llmcompressor/modifiers/quantization/quantization/base.py:126-141](), [src/llmcompressor/modifiers/quantization/calibration.py:27]().

Sources: [src/llmcompressor/modifiers/quantization/quantization/base.py:26-141](), [src/llmcompressor/modifiers/quantization/quantization/mixin.py:59-78](), [src/llmcompressor/modifiers/quantization/calibration.py:27-28]()

---

# Page: GPTQ Quantization

# GPTQ Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/modifiers/gptq/base.py](src/llmcompressor/modifiers/gptq/base.py)
- [src/llmcompressor/modifiers/gptq/gptq_quantize.py](src/llmcompressor/modifiers/gptq/gptq_quantize.py)
- [src/llmcompressor/utils/dist.py](src/llmcompressor/utils/dist.py)
- [tests/llmcompressor/modifiers/gptq/test_base.py](tests/llmcompressor/modifiers/gptq/test_base.py)
- [tests/llmcompressor/modifiers/gptq/test_gptq_quantize.py](tests/llmcompressor/modifiers/gptq/test_gptq_quantize.py)
- [tests/llmcompressor/observers/test_fusion_handler.py](tests/llmcompressor/observers/test_fusion_handler.py)
- [tests/llmcompressor/transformers/gptq/test_gptq_oneshot.py](tests/llmcompressor/transformers/gptq/test_gptq_oneshot.py)

</details>



## Purpose and Scope

This page documents the GPTQ (Generalized Post-Training Quantization) algorithm implementation in `llm-compressor`, covering the `GPTQModifier` class, Hessian accumulation, block-wise quantization with error propagation, activation ordering (`actorder`), dampening, batched/MoE compression, and Triton acceleration backends. 

GPTQ is a second-order weight quantization technique that uses activation statistics to determine optimal quantization parameters while compensating for rounding errors across unquantized weights. For general quantization concepts, see **Section 4.1 Quantization Overview** [src/llmcompressor/modifiers/gptq/base.py:53-56](). For activation-aware weight quantization alternatives, see **Section 4.3 AWQ Quantization**.

Sources: `[src/llmcompressor/modifiers/gptq/base.py:53-56]()`

---

## Algorithm Architecture & Core Concepts

GPTQ implements the layer-wise second-order quantization algorithm from [arXiv:2210.17323](https://arxiv.org/abs/2210.17323). The process proceeds through calibration, Hessian accumulation, dampening, Cholesky factorization, block-wise quantization, and error propagation.

### Algorithm Flow Diagram

The following diagram maps the logical steps of the GPTQ algorithm to code entities in `llmcompressor`.

**GPTQ Algorithm Mapping to Code Entities**
```mermaid
graph TB
    subgraph "Calibration Phase [src/llmcompressor/modifiers/gptq/helpers.py]"
        Input["Forward Pass Activation"] --> Accumulate["accumulate_hessian(H, inp)<br/>H = H + inp @ inp.T"]
    end
    
    subgraph "Initialization & Dampening [src/llmcompressor/modifiers/gptq/gptq_quantize.py]"
        Accumulate --> Factorize["factorize_hessian(W, H, percdamp)<br/>Adds dampening & Cholesky inverse"]
        Factorize --> ActOrder["apply_activation_ordering(W, H, actorder)<br/>Sorts columns by Hessian diagonal"]
    end
    
    subgraph "Quantization & Error Propagation [src/llmcompressor/modifiers/gptq/gptq_quantize.py]"
        ActOrder --> Loop["For each block i1 to i2"]
        Loop --> BlockUp["gptq_block_update()<br/>Eager or Triton Backend"]
        BlockUp --> Prop["w_err = Err1 @ Hinv[:, i1:i2, i2:]<br/>W[:, :, i2:] -= w_err"]
    end
    
    subgraph "Output Parameters"
        Prop --> QuantW["Quantized Weight Tensor"]
        Prop --> Scales["weight_scale & weight_zero_point"]
        Prop --> GIdx["weight_g_idx (if actorder=WEIGHT)"]
    end
```
Sources: `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:34-139]()`, `[src/llmcompressor/modifiers/gptq/helpers.py:1-40]()`

### Hessian Accumulation & Dampening
During the calibration phase, input activations are captured across calibration batches. The `accumulate_hessian` helper function updates the running Hessian matrix `H` for each module:

$$H \leftarrow H + X^T X$$

To ensure numerical stability and invertibility, a dampening fraction (`dampening_frac`, corresponding to `percdamp`) is applied to the diagonal of the Hessian:

$$\text{damp} = \text{percdamp} \times \text{mean}(\text{diag}(H))$$
$$H_{ii} += \text{damp}$$

If the Hessian remains singular or Cholesky decomposition fails, `llm-compressor` automatically falls back to Round-To-Nearest (RTN) quantization for the affected module.

Sources: `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:98-99]`, `[src/llmcompressor/modifiers/gptq/helpers.py:28-36]()`

### Block-Wise Quantization & Error Propagation
Instead of quantizing all weights simultaneously (which is memory-prohibitive and ignores cross-column correlations), GPTQ processes weight columns in blocks of size `block_size` (default `128`):
1. **Block Selection**: Extract weight block $W_1$ and inverse Hessian block $H_{inv1} = H_{inv}[i_1:i_2, i_1:i_2]$.
2. **Column Quantization**: Iterate through columns in the block, applying `fake_quantize` using `column_scale_window`.
3. **Local Error Calculation**: Compute column quantization error $error = \frac{w - q}{H_{inv}[i, i]}$.
4. **Error Propagation**: Update remaining unquantized weights in the layer using the off-diagonal inverse Hessian partition:
   $$W[:, :, i_2:] -= Err_1 \times H_{inv}[:, i_1:i_2, i_2:]$$

Sources: `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:100-130]`, `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:141-190]()`

### Activation Ordering (`actorder`)
Activation ordering sorts the weight columns by the magnitude of their Hessian diagonal elements, ensuring that columns with higher variance or sensitivity are quantized first. 
- `actorder="static"`: Static reordering based on calibration data with no runtime inference overhead.
- `actorder="weight"`: Produces a column permutation index tensor (`weight_g_idx` or `g_idx`) that is saved alongside the quantized model weights so that kernels can reorder inputs correctly during inference.

Sources: `[src/llmcompressor/modifiers/gptq/base.py:134]`, `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:78-96]()`

---

## GPTQModifier Class & Configuration

The `GPTQModifier` class manages the lifecycle of calibration hooks and orchestrates weight quantization. It inherits from `Modifier` and `QuantizationMixin`.

### Core Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `block_size` | `int` | `128` | Number of weight columns compressed in one pass. |
| `dampening_frac` | `float` | `0.01` | Dampening fraction applied to the Hessian diagonal (`percdamp`). |
| `actorder` | `ActivationOrdering \| Sentinel` | `"static"` | Column quantization ordering (`"static"`, `"weight"`, or `None`). |
| `batched_quantization` | `Literal["auto"] \| int \| None` | `"auto"` | Controls batching of same-shape modules (e.g., MoE experts). |
| `config_groups` | `dict` | `None` | Dictionary specifying quantization schemes per target module. |

Sources: `[src/llmcompressor/modifiers/gptq/base.py:52-145]()`

---

## Lifecycle and Execution Flow

### Sequence Diagram: GPTQ Execution Lifecycle

**GPTQ Modifier Lifecycle and Execution Sequence**
```mermaid
sequenceDiagram
    participant Session as "CompressionSession"
    participant Mod as "GPTQModifier"
    participant Hook as "Calibration Hooks"
    participant QEngine as "gptq_quantize.py"
    
    Session->>Mod: "on_initialize(state)"
    Mod->>Mod: "resolve_quantization_config()"
    
    Session->>Mod: "on_calibration_start(state)"
    Mod->>Hook: "Register forward & weight observation hooks"
    
    loop Calibration Batches
        Session->>Hook: "Forward Pass (Calibration Data)"
        Hook->>QEngine: "accumulate_hessian(H, inp)"
    end
    
    Session->>Mod: "on_sequential_epoch_end(state)"
    Mod->>Mod: "sync_obs_act_stats() & update_qparams()"
    
    loop For Each Targeted Module
        Mod->>QEngine: "quantize_weight(weights, hessians, scale, ...)"
        QEngine->>QEngine: "factorize_hessian() & gptq_block_update()"
        QEngine-->>Mod: "quantized weights, scales, zero_points"
    end
    
    Session->>Mod: "on_calibration_end(state)"
    Mod->>Mod: "Remove hooks & freeze module quantization"
```
Sources: `[src/llmcompressor/modifiers/gptq/base.py:77-93]`, `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:34-139]()`

---

## Advanced Features: Batched/MoE Compression & Triton Backends

### Batched & Mixture-of-Experts (MoE) Compression
To accelerate compression on models with numerous homogeneous submodules (such as Mixture-of-Experts transformer blocks with dozens of parallel expert Linear layers), `GPTQModifier` supports `batched_quantization`.
- When set to `"auto"`, `llm-compressor` utilizes greedy bin-packing (`greedy_bin_packing`) to group same-shape modules into batches occupying up to 75% of available CUDA memory.
- Batched tensors are stacked into 3D tensors `[batch, rows, columns]` and processed concurrently in `quantize_weight`.

Sources: `[src/llmcompressor/modifiers/gptq/base.py:100-104]`, `[src/llmcompressor/modifiers/gptq/base.py:135]`, `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:57-62]()`

### Triton Acceleration Backends
`llm-compressor` integrates Triton GPU kernels for high-performance block updates via the `ImplBackend` registry. 
- Functions decorated with `@ImplBackend.entrypoint("gptq_block_update")` dynamically switch between native PyTorch eager implementations and optimized Triton kernels (`_gptq_block_update_triton_req`) depending on hardware capability and configuration.
- Triton backends accelerate the inner loop of error propagation across columns (`W1[:, :, i:] -= error.unsqueeze(-1) * Hinv1[:, i, i:].unsqueeze(1)`).

Sources: `[src/llmcompressor/modifiers/gptq/gptq_quantize.py:141-210]()`

---

## Example Usage

```python
from llmcompressor import oneshot
from llmcompressor.modifiers.gptq import GPTQModifier

recipe = GPTQModifier(
    block_size=128,
    dampening_frac=0.01,
    actorder="static",
    config_groups={
        "group_0": {
            "targets": ["Linear"],
            "weights": {
                "num_bits": 4,
                "type": "int",
                "symmetric": True,
                "strategy": "group",
                "group_size": 128,
            },
        }
    },
)

oneshot(
    model="meta-llama/Meta-Llama-3-8B-Instruct",
    dataset="HuggingFaceH4/ultrachat_200k",
    recipe=recipe,
    num_calibration_samples=512,
)
```
Sources: `[src/llmcompressor/modifiers/gptq/base.py:58-79]`, `[tests/llmcompressor/transformers/gptq/test_gptq_oneshot.py:14-27]()`

---

# Page: AWQ Quantization

# AWQ Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/awq/README.md](examples/awq/README.md)
- [examples/awq/llama_example.py](examples/awq/llama_example.py)
- [examples/awq/qwen3_moe_example.py](examples/awq/qwen3_moe_example.py)
- [examples/awq/step3p5_example.py](examples/awq/step3p5_example.py)
- [examples/quantization_kv_cache/README.md](examples/quantization_kv_cache/README.md)
- [examples/quantization_kv_cache/gemma2_fp8_kv_example.py](examples/quantization_kv_cache/gemma2_fp8_kv_example.py)
- [examples/quantization_kv_cache/llama3_fp8_kv_example.py](examples/quantization_kv_cache/llama3_fp8_kv_example.py)
- [examples/quantization_kv_cache/phi3.5_fp8_kv_example.py](examples/quantization_kv_cache/phi3.5_fp8_kv_example.py)
- [src/llmcompressor/modifiers/gptq/helpers.py](src/llmcompressor/modifiers/gptq/helpers.py)
- [src/llmcompressor/modifiers/modifier.py](src/llmcompressor/modifiers/modifier.py)
- [src/llmcompressor/modifiers/transform/awq/base.py](src/llmcompressor/modifiers/transform/awq/base.py)
- [src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py](src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py)
- [src/llmcompressor/modifiers/transform/awq/mappings.py](src/llmcompressor/modifiers/transform/awq/mappings.py)
- [src/llmcompressor/modifiers/transform/smoothquant/base.py](src/llmcompressor/modifiers/transform/smoothquant/base.py)
- [src/llmcompressor/modifiers/transform/smoothquant/dynamic_mappings.py](src/llmcompressor/modifiers/transform/smoothquant/dynamic_mappings.py)
- [src/llmcompressor/modifiers/transform/smoothquant/utils.py](src/llmcompressor/modifiers/transform/smoothquant/utils.py)
- [src/llmcompressor/modifiers/transform/utils/__init__.py](src/llmcompressor/modifiers/transform/utils/__init__.py)
- [src/llmcompressor/modifiers/transform/utils/hybrid_attention.py](src/llmcompressor/modifiers/transform/utils/hybrid_attention.py)
- [src/llmcompressor/pipelines/sequential/grouping.py](src/llmcompressor/pipelines/sequential/grouping.py)
- [tests/llmcompressor/modifiers/transform/awq/test_base.py](tests/llmcompressor/modifiers/transform/awq/test_base.py)
- [tests/llmcompressor/modifiers/transform/awq/test_dynamic_mappings.py](tests/llmcompressor/modifiers/transform/awq/test_dynamic_mappings.py)
- [tests/llmcompressor/modifiers/transform/smoothquant/test_base.py](tests/llmcompressor/modifiers/transform/smoothquant/test_base.py)
- [tests/llmcompressor/modifiers/transform/smoothquant/test_utils.py](tests/llmcompressor/modifiers/transform/smoothquant/test_utils.py)

</details>



This document provides a technical reference for the AWQ (Activation-aware Weight Quantization) algorithm implementation in `llmcompressor`. AWQ is a weight-only quantization technique that uses activation statistics to identify and protect salient weight channels, significantly reducing quantization error without requiring full gradient-based weight updates [src/llmcompressor/modifiers/transform/awq/base.py:57-67](). For general quantization concepts and schemes, see [4.1 Quantization Overview](). For alternative transformation and quantization algorithms, see [4.2 GPTQ Quantization](), [4.4 SmoothQuant & Activation Smoothing](), or [4.5 AutoRound Quantization]().

---

## 1. Overview and Mathematical Foundations

Unlike round-to-nearest (RTN) quantization, which treats all weight channels with equal importance, AWQ observes that only a small fraction (~1%) of weight channels—those corresponding to large activation magnitudes—are critical for preserving model accuracy [src/llmcompressor/modifiers/transform/awq/base.py:57-61](). 

AWQ applies a mathematically equivalent scale transformation to protect these salient channels before quantization:

$$Y = (X \cdot \text{diag}(s^{-1})) \cdot (\text{diag}(s) \cdot W)$$

Where:
- $X$ represents the input activations [src/llmcompressor/modifiers/transform/awq/base.py:63-67]().
- $W$ represents the weight matrix of the target linear layer [src/llmcompressor/modifiers/transform/awq/base.py:65-67]().
- $s$ is a channel-wise scaling vector optimized to minimize quantization error [src/llmcompressor/modifiers/transform/awq/base.py:65-67]().

The smoothing operation ($\text{diag}(s^{-1})$) is absorbed upstream into preceding normalization layers or activations, while the balancing operation ($\text{diag}(s)$) is folded directly into the weights $W$ of the downstream linear layers [src/llmcompressor/modifiers/transform/awq/base.py:73-76]().

**Sources:** [src/llmcompressor/modifiers/transform/awq/base.py:57-76](), [src/llmcompressor/modifiers/transform/awq/mappings.py:12-32]()

---

## 2. AWQModifier Configuration and Parameters

The `AWQModifier` class coordinates the activation calibration, grid search, and weight scaling lifecycle [src/llmcompressor/modifiers/transform/awq/base.py:56]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_MOD["AWQ Compression Modifier"]
        NS_MAPPINGS["Layer Mappings"]
        NS_SCALING["Duo Scaling Strategy"]
        NS_GRID["Grid Search Resolution"]
    end

    subgraph "CodeEntitySpace"
        CE_MOD["AWQModifier<br/>(src/llmcompressor/modifiers/transform/awq/base.py:56)"]
        CE_BASE["Modifier<br/>(src/llmcompressor/modifiers/modifier.py:14)"]
        CE_MAPPING["AWQMapping<br/>(src/llmcompressor/modifiers/transform/awq/mappings.py:13)"]
        CE_HOOKS["HooksMixin<br/>(src/llmcompressor/modifiers/utils/hooks.py)"]

        CE_MOD -->|Inherits| CE_BASE
        CE_MOD -->|Inherits| CE_HOOKS
        CE_MOD -->|Consumes| CE_MAPPING
    end

    NS_MOD --> CE_MOD
    NS_MAPPINGS --> CE_MAPPING
    NS_SCALING --> CE_MOD
    NS_GRID --> CE_MOD
```
*Figure 1: Mapping natural language AWQ configuration concepts to concrete code entities.*

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mappings` | `list[AWQMapping] \| None` | `None` | Defines activation layers to smooth and weight layers to balance [src/llmcompressor/modifiers/transform/awq/base.py:149](). |
| `offload_device` | `torch.device \| Sentinel` | `Sentinel("not_provided")` | Device to offload cached activation tensors (e.g., `torch.device("cpu")`) to prevent GPU OOM [src/llmcompressor/modifiers/transform/awq/base.py:127-130](). |
| `duo_scaling` | `bool \| Literal["both"]` | `True` | Controls whether scaling factors consider activations only (`False`), both activations and weights (`True`), or a hybrid split (`"both"`) [src/llmcompressor/modifiers/transform/awq/base.py:131-136](). |
| `n_grid` | `int` | `20` | Number of grid points evaluated during the scale search [src/llmcompressor/modifiers/transform/awq/base.py:137-140](). |

**Sources:** [src/llmcompressor/modifiers/transform/awq/base.py:126-150](), [src/llmcompressor/modifiers/transform/awq/mappings.py:12-38]()

---

## 3. AWQMapping Resolution: Static and Dynamic

The mapping system links upstream activation sources (`smooth_layer`) with downstream weight consumer groups (`balance_layers`) [src/llmcompressor/modifiers/transform/awq/mappings.py:13-37]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        MODEL["torch.nn.Module (Model Instance)"]
        REGISTRY["AWQ_MAPPING_REGISTRY / AWQ_DYNAMIC_MAPPING_REGISTRY"]
        RESOLVER["AWQModifier._set_resolved_mappings<br/>(src/llmcompressor/modifiers/transform/awq/base.py)"]
        DYNAMIC_RESOLVER["get_layer_mappings_from_model<br/>(src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py)"]
        MAPPING_CLASS["AWQMapping<br/>(src/llmcompressor/modifiers/transform/awq/mappings.py:13)"]
        RESOLVED_MAPPING["ResolvedMapping"]

        MODEL --> RESOLVER
        REGISTRY --> RESOLVER
        DYNAMIC_RESOLVER --> RESOLVER
        MAPPING_CLASS --> RESOLVER
        RESOLVER -->|Produces| RESOLVED_MAPPING
    end
```
*Figure 2: Architecture of static and dynamic mapping resolution.*

### Static Mappings and Registries
Default mappings for common architectures (Llama, Mistral, Gemma, Phi, Cohere, MoE variants) are defined as `AWQMapping` instances [src/llmcompressor/modifiers/transform/awq/mappings.py:39-209](). For example, standard decoder layers map input layer norms to query, key, and value projections:
```python
AWQMapping(
    smooth_layer="re:.*input_layernorm$",
    balance_layers=["re:.*q_proj$", "re:.*k_proj$", "re:.*v_proj$"],
)
```
[src/llmcompressor/modifiers/transform/awq/mappings.py:39-43]()

### Dynamic Mappings and Specialized Architectures
For complex or hybrid architectures (such as Qwen3.5 hybrid attention models or Step 3.5 models mixing dense and MoE FFN blocks), dynamic mapping builders inspect model configuration parameters (`layer_types`, `num_local_experts`) at runtime to construct precise regex patterns [src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py:29-211](). Additionally, `activation_hook_target` can be specified within an `AWQMapping` to handle parallel transformer blocks (e.g., in Cohere or Gemma 3) where activations must be captured from a submodule other than `balance_layers[0]` [src/llmcompressor/modifiers/transform/awq/mappings.py:26-31]().

**Sources:** [src/llmcompressor/modifiers/transform/awq/mappings.py:12-210](), [src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py:29-211]()

---

## 4. Grid Search Optimization and Duo Scaling

To determine the optimal scaling vector $s$, AWQ performs a grid search over candidate scaling factors for each mapping [src/llmcompressor/modifiers/transform/awq/base.py:105-107]().

### The Grid Search Procedure
1. **Activation Caching**: During the calibration forward pass, input activations $X$ to the balance layers are captured using hooks [src/llmcompressor/modifiers/transform/awq/base.py:99-101]().
2. **Search Space**: The algorithm tests scaling factors derived from activation channel magnitudes $X$ and weight ranges $W$. The search range is parameterized across `n_grid` discrete steps (default 20) [src/llmcompressor/modifiers/transform/awq/base.py:137-140]().
3. **Duo Scaling Modes**:
   - `duo_scaling=False`: Scaling factors are derived solely from input activation statistics ($\text{max}(|X|)$) [src/llmcompressor/modifiers/transform/awq/base.py:133-134]().
   - `duo_scaling=True`: Scaling factors combine both activation magnitudes and weight distribution bounds ($\text{max}(|X|)^p \times \text{max}(|W|)^{1-p}$) [src/llmcompressor/modifiers/transform/awq/base.py:131-133]().
   - `duo_scaling="both"`: Executes half the grid search with activation-only scaling and the other half with duo scaling, selecting the configuration yielding lower quantization error [src/llmcompressor/modifiers/transform/awq/base.py:135-136]().

**Sources:** [src/llmcompressor/modifiers/transform/awq/base.py:97-108](), [src/llmcompressor/modifiers/transform/awq/base.py:131-140]()

---

## 5. Modifier Lifecycle and Execution Flow

`AWQModifier` executes during the calibration phase of a `oneshot` workflow [src/llmcompressor/modifiers/transform/awq/base.py:68-71]().

```mermaid
graph TD
    INIT["on_initialize<br/>(Resolve AWQMapping instances)"] --> CAL_START["on_calibration_start<br/>(Attach activation cache hooks)"]
    CAL_START --> FORWARD["Calibration Forward Passes<br/>(Capture input activations X)"]
    FORWARD --> SEQ_END["on_sequential_epoch_end<br/>(Grid search & weight transformation)"]
    SEQ_END --> CAL_END["on_calibration_end<br/>(Remove activation hooks)"]
    CAL_END --> FINALIZE["on_finalize<br/>(Clear cached tensors & memory)"]
```
*Figure 3: Lifecycle event flow for `AWQModifier`.*

1. **Initialization (`on_initialize`)**: Validates that the modifier is used in a one-shot context and resolves unresolved architecture mappings [src/llmcompressor/modifiers/transform/awq/base.py:94-96]().
2. **Calibration Start (`on_calibration_start`)**: Registers forward hooks on balance layer inputs to cache calibration activations [src/llmcompressor/modifiers/transform/awq/base.py:97-101]().
3. **Sequential Epoch End (`on_sequential_epoch_end`)**: Evaluates the grid search across cached activations, computes optimal scaling factors $s$, and applies the inverse transform to weights in place [src/llmcompressor/modifiers/transform/awq/base.py:102-108]().
4. **Calibration End (`on_calibration_end`)**: Cleans up active forward hooks [src/llmcompressor/modifiers/transform/awq/base.py:109-111]().
5. **Finalization (`on_finalize`)**: Releases cached intermediate tensors and resolved mapping references [src/llmcompressor/modifiers/transform/awq/base.py:112-114]().

**Sources:** [src/llmcompressor/modifiers/transform/awq/base.py:92-114](), [src/llmcompressor/modifiers/modifier.py:132-151]()

---

## 6. Loss Masking and Error Minimization

To prevent irrelevant padding tokens or prompt headers from dominating activation statistics, calibration contexts support loss and token masking. During activation collection (`IntermediatesCache`), input tensors can be masked to exclude padding or special tokens from the channel maximum and variance calculations. This ensures that scaling factors $s$ prioritize task-relevant generation sequences rather than zero-padded regions, directly improving downstream perplexity recovery.

**Sources:** [src/llmcompressor/modifiers/transform/awq/base.py:97-108](), [src/llmcompressor/pipelines/cache.py]()

---

## 7. Example Usage

AWQ must precede a `QuantizationModifier` in a compression recipe so that weights are smoothed prior to quantization [examples/awq/llama_example.py:15-22]().

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from llmcompressor import oneshot
from llmcompressor.modifiers.transform.awq import AWQModifier
from llmcompressor.modifiers.quantization import QuantizationModifier

MODEL_ID = "meta-llama/Meta-Llama-3-8B-Instruct"

model = AutoModelForCausalLM.from_pretrained(MODEL_ID)
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

recipe = [
    AWQModifier(duo_scaling="both"),
    QuantizationModifier(
        ignore=["lm_head"],
        scheme="W4A16_ASYM",
        targets=["Linear"],
    ),
]

oneshot(
    model=model,
    dataset="perfectblend",
    splits="train[:512]",
    recipe=recipe,
    max_seq_length=512,
    num_calibration_samples=256,
)

model.save_pretrained("Meta-Llama-3-8B-Instruct-awq-asym", save_compressed=True)
tokenizer.save_pretrained("Meta-Llama-3-8B-Instruct-awq-asym")
```
[examples/awq/llama_example.py:10-49]()

**Sources:** [examples/awq/llama_example.py:1-49](), [src/llmcompressor/modifiers/transform/awq/base.py:78-90]()

---

# Page: SmoothQuant & Activation Smoothing

# SmoothQuant & Activation Smoothing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/awq/step3p5_example.py](examples/awq/step3p5_example.py)
- [src/llmcompressor/modifiers/README.md](src/llmcompressor/modifiers/README.md)
- [src/llmcompressor/modifiers/factory.py](src/llmcompressor/modifiers/factory.py)
- [src/llmcompressor/modifiers/logarithmic_equalization/base.py](src/llmcompressor/modifiers/logarithmic_equalization/base.py)
- [src/llmcompressor/modifiers/smoothquant/base.py](src/llmcompressor/modifiers/smoothquant/base.py)
- [src/llmcompressor/modifiers/smoothquant/utils.py](src/llmcompressor/modifiers/smoothquant/utils.py)
- [src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py](src/llmcompressor/modifiers/transform/awq/dynamic_mappings.py)
- [src/llmcompressor/modifiers/transform/awq/mappings.py](src/llmcompressor/modifiers/transform/awq/mappings.py)
- [src/llmcompressor/modifiers/transform/smoothquant/dynamic_mappings.py](src/llmcompressor/modifiers/transform/smoothquant/dynamic_mappings.py)
- [src/llmcompressor/modifiers/transform/smoothquant/utils.py](src/llmcompressor/modifiers/transform/smoothquant/utils.py)
- [src/llmcompressor/modifiers/transform/utils/__init__.py](src/llmcompressor/modifiers/transform/utils/__init__.py)
- [src/llmcompressor/modifiers/transform/utils/hybrid_attention.py](src/llmcompressor/modifiers/transform/utils/hybrid_attention.py)
- [src/llmcompressor/modifiers/utils/hooks.py](src/llmcompressor/modifiers/utils/hooks.py)
- [src/llmcompressor/pipelines/sequential/README.md](src/llmcompressor/pipelines/sequential/README.md)
- [tests/llmcompressor/modifiers/transform/awq/test_dynamic_mappings.py](tests/llmcompressor/modifiers/transform/awq/test_dynamic_mappings.py)
- [tests/llmcompressor/modifiers/transform/smoothquant/test_utils.py](tests/llmcompressor/modifiers/transform/smoothquant/test_utils.py)
- [tests/llmcompressor/modifiers/utils/test_hooks.py](tests/llmcompressor/modifiers/utils/test_hooks.py)

</details>



This page documents the SmoothQuant and Logarithmic Equalization modifiers, which perform channel-wise activation smoothing to reduce quantization error. These techniques prepare models for activation quantization (e.g., W8A8) by reducing the dynamic range of outlier activation channels.

For weight-only quantization algorithms, see [GPTQ Quantization](#4.2), [AWQ Quantization](#4.3), and [AutoRound Quantization](#4.5). For general quantization concepts, see [Quantization Overview](#4.1).

---

## Purpose and Scope

SmoothQuant addresses the challenge that activations often have outlier channels with much larger magnitudes than others, making them difficult to quantize accurately. The algorithm smooths these outliers by scaling activations down and compensating by scaling the subsequent layer's weights up, preserving mathematical equivalence while making both easier to quantize.

This document covers:
- `SmoothQuantModifier`: Implements the SmoothQuant algorithm from [arXiv:2211.10438](https://arxiv.org/abs/2211.10438) [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]()
- `LogarithmicEqualizationModifier`: Variant using logarithmic scaling from [arXiv:2308.15987](https://arxiv.org/abs/2308.15987). This is implemented as a configuration of the `SmoothQuantModifier` with `algorithm="log_equalization"` [src/llmcompressor/modifiers/logarithmic_equalization/base.py:8-34]()
- Mapping system for specifying which layers to smooth, including architecture-specific defaults and dynamic detection for hybrid attention models [src/llmcompressor/modifiers/transform/smoothquant/utils.py:140-175]()
- Support for Mixture of Experts (MoE) architectures, where smoothing is typically restricted to specific blocks to avoid inter-expert imbalance [src/llmcompressor/modifiers/transform/smoothquant/utils.py:71-80]()

Sources: [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20](), [src/llmcompressor/modifiers/transform/smoothquant/utils.py:71-80](), [src/llmcompressor/modifiers/transform/smoothquant/utils.py:140-175](), [src/llmcompressor/modifiers/logarithmic_equalization/base.py:8-34]()

---

## Core Concept: Channel-Wise Smoothing

**Channel-Wise Smoothing Logic**
The transformation $Y = (W \cdot s) \cdot (X / s)$ is mathematically equivalent to $Y = W \cdot X$, where:
- $s$ is a per-channel scaling vector.
- $X$ is the input activations.
- $W$ is the weight matrix.
- Division of activations by $s$ reduces outlier magnitudes.
- Multiplication of weights by $s$ compensates.

The implementation handles both 1D (LayerNorm) and 2D weight tensors during this transformation.

Title: "Smoothing Transformation Equivalence"
```mermaid
graph LR
    subgraph "Before_Smoothing"
        A1["ActivationLayer<br/>LayerNorm/ReLU"] --> A2["ActivationsX<br/>outlierchannels"]
        A2 --> A3["WeightLayer<br/>Linear"]
    end
    
    subgraph "After_Smoothing"
        B1["ActivationLayer<br/>scaledby1/s"] --> B2["ActivationsX/s<br/>reducedoutliers"]
        B2 --> B3["WeightLayer<br/>scaledbys"]
    end
    
    subgraph "Mathematical_Equivalence"
        C1["Y = W * X"]
        C2["Y = (W * s) * (X / s)"]
    end
    
    A3 -. "transforms to" .-> B3
    C1 -. "equals" .-> C2
```

Sources: [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]()

---

## Architecture Overview

The `SmoothQuantModifier` manages the resolution of model layers and the collection of activation statistics via internal helper classes.

Title: "SmoothQuant Class Structure and Logic"
```mermaid
graph TB
    Modifier["Modifier"]
    SQ["SmoothQuantModifier"]
    
    SQMapping["LayerMap"]
    SQScale["SmoothQuantScale"]
    
    Modifier --> SQ
    SQ -- "creates" --> SQMapping
    SQ -- "tracks" --> SQScale
    
    subgraph "Key_Internal_Methods"
        M1["_resolve_mappings()"]
        M2["_setup_scale_hooks()"]
        M3["_apply_smoothing()"]
        M4["_calculate_smoothing_scales()"]
    end
    
    SQ -.- M1
    SQ -.- M2
    SQ -.- M3
    SQ -.- M4
```

**Class Hierarchy**

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `SmoothQuantModifier` | Main smoothing implementation | `smoothing_strength`, `algorithm`, `mappings` [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]() |
| `LayerMap` | Resolved layer mapping | `balance_layers`, `smooth_layers` [src/llmcompressor/modifiers/transform/smoothquant/utils.py:14-15]() |

Sources: [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20](), [src/llmcompressor/modifiers/transform/smoothquant/utils.py:14-15]()

---

## Lifecycle and Event Flow

The modifier follows the standard `llm-compressor` lifecycle, utilizing forward hooks during calibration to determine the optimal smoothing scales.

Title: "SmoothQuant Calibration and Smoothing Flow"
```mermaid
sequenceDiagram
    participant User
    participant Session as CompressionSession
    participant SQ as SmoothQuantModifier
    participant Model as torch.nn.Module
    participant Hooks as ForwardHooks
    
    User->>Session: oneshot(model, dataset, recipe)
    Session->>SQ: on_initialize(state)
    SQ->>SQ: _infer_mappings_from_model()
    SQ->>SQ: _resolve_mappings()
    Note over SQ: Uses MAPPINGS_REGISTRY for defaults
    
    Session->>SQ: on_calibration_start(state, event)
    SQ->>SQ: _setup_scale_hooks()
    SQ->>Model: register_hook(smooth_layer, hook_fn)
    
    loop Calibration Batches
        Session->>Model: forward(batch)
        Model->>Hooks: activation output
        Hooks->>SQ: update scales_[layer_name]
    end
    
    Session->>SQ: on_sequential_epoch_end(state, event)
    SQ->>SQ: _apply_smoothing()
    SQ->>SQ: _calculate_smoothing_scales()
    Note over SQ: Updates weights via update_offload_parameter
    
    Session->>SQ: on_calibration_end(state, event)
    SQ->>SQ: remove_hooks()
```

**Lifecycle Phases**

1. **Initialization** (`on_initialize`): Validates that the modifier is used in one-shot mode. It infers mappings based on the model architecture if not provided [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]().
2. **Calibration Setup** (`on_calibration_start`): Registers forward hooks on the "smooth" layers (e.g., LayerNorm) to capture output statistics [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]().
3. **Calibration** (`on_sequential_epoch_end`): Applies the transformation once statistics are collected [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]().
4. **Smoothing Application** (`_apply_smoothing`): Iterates through resolved mappings, computes the scaling vector $s$, and updates parameters using offload helpers [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]().

Sources: [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]()

---

## Mapping Resolution & Defaults

The `SmoothQuantModifier` uses `MAPPINGS_REGISTRY` and a dynamic registry for complex models to provide sensible defaults [src/llmcompressor/modifiers/transform/smoothquant/utils.py:140-175]().

**Registry and Inference**
If no `mappings` are provided in the recipe, the modifier calls mapping resolution functions [src/llmcompressor/modifiers/transform/smoothquant/utils.py:140-175]().

| Architecture | Mappings Used | Note |
|--------------|---------------|------|
| `LlamaForCausalLM` | `DEFAULT_SMOOTHQUANT_MAPPINGS` | Includes Attention (q,k,v) and MLP (gate,up) [src/llmcompressor/modifiers/transform/smoothquant/utils.py:17-26]() |
| `MixtralForCausalLM` | `MIXTRAL_SMOOTHQUANT_MAPPINGS` | Only smooths Attention; MLP experts are omitted [src/llmcompressor/modifiers/transform/smoothquant/utils.py:27-32]() |
| `CohereForCausalLM` | `COHERE_SMOOTHQUANT_MAPPINGS` | Single layernorm smooths both Attn and MLP [src/llmcompressor/modifiers/transform/smoothquant/utils.py:83-94]() |
| `Qwen3_5Moe` | `SMOOTHQUANT_DYNAMIC_MAPPING_REGISTRY` | Detects `layer_types` to target full-attention layers [src/llmcompressor/modifiers/transform/smoothquant/utils.py:140-175]() |

**MoE Considerations**
For Mixture of Experts (e.g., Qwen2Moe), MLP smoothing is often restricted to avoid inter-expert imbalance. A single smoothing scale across all experts can degrade perplexity even with balanced router gates [src/llmcompressor/modifiers/transform/smoothquant/utils.py:71-80]().

Sources: [src/llmcompressor/modifiers/transform/smoothquant/utils.py:17-175]()

---

## Smoothing Algorithms

### 1. SmoothQuant (Standard)
Computes the scale $s$ based on the magnitude of activations and weights. $\alpha$ is the `smoothing_strength` (default 0.5).

### 2. Logarithmic Equalization
An alternative algorithm selected by setting `algorithm: log_equalization`. This is accessed via the `LogarithmicEqualizationModifier` shim for backward compatibility [src/llmcompressor/modifiers/logarithmic_equalization/base.py:8-34]().

Sources: [src/llmcompressor/modifiers/logarithmic_equalization/base.py:8-34]()

---

## Parameter Updates

The implementation updates weights and biases to preserve mathematical equivalence during offloading and distributed model processing [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]().

Title: "Parameter Update Data Flow"
```mermaid
graph TD
    Scales["CalculatedScales(s)"]
    SmoothLayer["SmoothLayer(LayerNorm)"]
    BalanceLayer["BalanceLayer(Linear)"]
    
    Scales --> SL_W["W_smooth = W_smooth / s"]
    Scales --> SL_B["B_smooth = B_smooth / s"]
    Scales --> BL_W["W_balance = W_balance * s"]
    
    SL_W --> SmoothLayer
    SL_B --> SmoothLayer
    BL_W --> BalanceLayer
```

**Implementation Details**:
- **Clamping**: Scales are clamped to prevent division by zero or extreme values.
- **Distributed Support**: In distributed environments, communication synchronization is handled prior to applying updates [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]().

Sources: [src/llmcompressor/modifiers/transform/smoothquant/base.py:1-20]()

---

## Recipe Example

```yaml
SmoothQuantModifier:
  smoothing_strength: 0.5
  algorithm: "smoothquant"
  mappings: [
    [["re:.*q_proj", "re:.*k_proj", "re:.*v_proj"], "re:.*input_layernorm"],
    [["re:.*gate_proj", "re:.*up_proj"], "re:.*post_attention_layernorm"]
  ]
  ignore: ["re:.*lm_head"]
```

Sources: [src/llmcompressor/modifiers/transform/smoothquant/utils.py:17-26]()

---

# Page: AutoRound Quantization

# AutoRound Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/autoround/README.md](examples/autoround/README.md)
- [examples/autoround/quantization_attention/llama3_3_quantize_example.py](examples/autoround/quantization_attention/llama3_3_quantize_example.py)
- [examples/autoround/quantization_kv_cache/llama3_example.py](examples/autoround/quantization_kv_cache/llama3_example.py)
- [examples/autoround/quantization_w4a4_fp4/README.md](examples/autoround/quantization_w4a4_fp4/README.md)
- [examples/autoround/quantization_w4a4_fp4/llama3.1_example.py](examples/autoround/quantization_w4a4_fp4/llama3.1_example.py)
- [examples/autoround/quantization_w4a4_fp4/qwen3_vl_example.py](examples/autoround/quantization_w4a4_fp4/qwen3_vl_example.py)
- [examples/autoround/quantization_w4a4_mxfp4/autoround_example.py](examples/autoround/quantization_w4a4_mxfp4/autoround_example.py)
- [examples/autoround/quantization_w8a8_fp8/llama4_dynamic_quant_example.py](examples/autoround/quantization_w8a8_fp8/llama4_dynamic_quant_example.py)
- [examples/autoround/quantization_w8a8_fp8/llama4_static_quant_example.py](examples/autoround/quantization_w8a8_fp8/llama4_static_quant_example.py)
- [examples/autoround/quantization_w8a8_mxfp8/autoround_example.py](examples/autoround/quantization_w8a8_mxfp8/autoround_example.py)
- [examples/awq/qwen3_coder_moe_example.py](examples/awq/qwen3_coder_moe_example.py)
- [examples/multimodal_vision/qwen3_omni_example.py](examples/multimodal_vision/qwen3_omni_example.py)
- [src/llmcompressor/modeling/deepseekv32/model.py](src/llmcompressor/modeling/deepseekv32/model.py)
- [src/llmcompressor/modeling/patch/qwen3_omni_patch.py](src/llmcompressor/modeling/patch/qwen3_omni_patch.py)
- [src/llmcompressor/modifiers/autoround/base.py](src/llmcompressor/modifiers/autoround/base.py)
- [src/llmcompressor/modifiers/quantization/group_size_validation.py](src/llmcompressor/modifiers/quantization/group_size_validation.py)
- [src/llmcompressor/utils/transformers.py](src/llmcompressor/utils/transformers.py)
- [tests/llmcompressor/modifiers/autoround/__init__.py](tests/llmcompressor/modifiers/autoround/__init__.py)
- [tests/llmcompressor/modifiers/autoround/test_base.py](tests/llmcompressor/modifiers/autoround/test_base.py)
- [tests/llmcompressor/modifiers/gptq/test_inference_mode_writeback.py](tests/llmcompressor/modifiers/gptq/test_inference_mode_writeback.py)
- [tests/llmcompressor/modifiers/quantization/test_group_size_validation.py](tests/llmcompressor/modifiers/quantization/test_group_size_validation.py)
- [tests/llmcompressor/transformers/autoround/test_autoround_oneshot.py](tests/llmcompressor/transformers/autoround/test_autoround_oneshot.py)

</details>



## Purpose and Scope

This page documents the `AutoRoundModifier` class and the AutoRound quantization algorithm implementation in `llm-compressor` [src/llmcompressor/modifiers/autoround/base.py:106](). AutoRound uses signed gradient descent (SignSGD) to optimize rounding values and weight clipping parameters for improved quantization accuracy, particularly at low bit-widths (INT2/INT3/INT4) and emerging formats (NVFP4, MXFP4) [src/llmcompressor/modifiers/autoround/base.py:107-110]().

For general quantization concepts and configuration, see [Quantization Overview](#4.1). For other weight quantization algorithms, see [GPTQ Quantization](#4.2) and [AWQ Quantization](#4.3).

Sources: `[examples/autoround/README.md:1-32](), [src/llmcompressor/modifiers/autoround/base.py:104-165]()`

## Algorithm Overview

AutoRound introduces three trainable parameters ($V$, $\alpha$, and $\beta$) to optimize rounding values and clipping ranges during quantization [examples/autoround/README.md:1-6](). Unlike traditional post-training quantization (PTQ) methods that use fixed rounding rules, AutoRound iteratively refines quantization parameters by minimizing block-wise reconstruction error between quantized and original layer outputs [examples/autoround/README.md:1-6]().

The algorithm operates in three phases per decoder layer:
1. **Capture Phase**: Record calibration inputs for the target layer [src/llmcompressor/modifiers/autoround/base.py:137-138]().
2. **Tuning Phase**: Optimize rounding/clipping parameters via gradient descent (SignSGD) [src/llmcompressor/modifiers/autoround/base.py:107-110]().
3. **Finalization Phase**: Apply optimized quantization and update model parameters [src/llmcompressor/modifiers/autoround/base.py:140-145]().

This approach delivers accuracy comparable to quantization-aware training (QAT) at 1-2 orders of magnitude lower computational cost, while significantly outperforming PTQ methods at sub-4-bit precisions [examples/autoround/README.md:27-29]().

Sources: `[src/llmcompressor/modifiers/autoround/base.py:104-165](), [examples/autoround/README.md:17-32](), [examples/autoround/README.md:1-6]()`

## AutoRoundModifier Class Structure

The following diagram bridges the high-level compression concepts to the concrete code entities defined in `src/llmcompressor/modifiers/autoround/base.py` and external dependencies.

```mermaid
graph TB
    subgraph "Natural Language & Class Architecture Space"
        BaseModifier["Modifier Base Class"]
        QuantMixin["Quantization Mixin"]
        ARModifier["AutoRoundModifier Class"]
        Wrappers["Decoding Layer Wrappers"]
    end

    subgraph "Code Entity Space [src/llmcompressor/modifiers/autoround/base.py]"
        Modifier["Modifier [src/llmcompressor/modifiers/modifier.py]"]
        QuantMixinImpl["QuantizationMixin [src/llmcompressor/modifiers/quantization/quantization.py]"]
        AutoRoundModifierClass["AutoRoundModifier [src/llmcompressor/modifiers/autoround/base.py:106]"]
        PretrainWrapper["_PretrainModelWrapper [src/llmcompressor/modifiers/autoround/base.py:52]"]
        LLModelWrapper["_LLModelWrapper [src/llmcompressor/modifiers/autoround/base.py:41]"]
        ApplyAR["apply_autoround() [src/llmcompressor/modifiers/autoround/base.py]"]
        Cleanup["post_autoround_cleanup() [src/llmcompressor/modifiers/autoround/base.py]"]
    end

    BaseModifier --> Modifier
    QuantMixin --> QuantMixinImpl
    ARModifier --> AutoRoundModifierClass
    Wrappers --> PretrainWrapper
    PretrainWrapper --> LLModelWrapper
    AutoRoundModifierClass --> ApplyAR
    AutoRoundModifierClass --> Cleanup
```

Sources: `[src/llmcompressor/modifiers/autoround/base.py:26-182](), [src/llmcompressor/modifiers/autoround/base.py:41-66]()`

## Lifecycle and Event Flow

The `AutoRoundModifier` follows the standard modifier lifecycle with specific event handling for sequential pipeline execution [src/llmcompressor/modifiers/autoround/base.py:133-145]():

```mermaid
sequenceDiagram
    participant Pipeline as "SequentialPipeline [src/llmcompressor/pipelines/sequential/pipeline.py]"
    participant Modifier as "AutoRoundModifier [src/llmcompressor/modifiers/autoround/base.py]"
    participant Model as "PreTrainedModel"
    participant AutoRound as "auto_round.AutoRound"
    participant Cache as "_all_module_input [src/llmcompressor/modifiers/autoround/base.py]"

    Pipeline->>Modifier: on_initialize(state)
    Modifier->>Model: initialize_quantization()

    Pipeline->>Modifier: on_calibration_start(state)
    Modifier->>Model: Register input_capture_hook on decoding layers

    loop For each calibration batch
        Pipeline->>Model: Forward pass
        Model->>Modifier: input_capture_hook()
        Modifier->>Cache: Store (args, kwargs)
    end

    Pipeline->>Modifier: on_sequential_epoch_end(state, event, modules)
    Note over Modifier: Per-layer tuning begins
    Modifier->>Modifier: apply_autoround(state, modules)
    Modifier->>Modifier: _preprocess_qparams() (Remove LLMC params)
    Modifier->>Modifier: Wrap layer in _PretrainModelWrapper
    Modifier->>AutoRound: AutoRound(wrapped_model, scheme, iters)
    AutoRound->>AutoRound: quantize_block() (SignSGD optimization)
    AutoRound-->>Modifier: Return q_input for next layer
    Modifier->>Modifier: _postprocess_qparams() (Map AutoRound -> LLMC params)
    Modifier->>Modifier: post_autoround_cleanup()

    Pipeline->>Modifier: on_calibration_end(state)
    Modifier->>Model: remove_hooks()
    Modifier->>Model: model.apply(freeze_module_quantization)
```

Sources: `[src/llmcompressor/modifiers/autoround/base.py:133-145](), [src/llmcompressor/modifiers/autoround/base.py:184-345](), [src/llmcompressor/modifiers/autoround/base.py:609-620]()`

## Integration with auto_round Library

`AutoRoundModifier` wraps the external `auto_round` library while managing state within `llm-compressor`'s framework [src/llmcompressor/modifiers/autoround/base.py:7-11]().

### Wrapper Classes for Compatibility

The wrapper structure allows AutoRound to operate on individual decoder layers as if they were complete models, enabling block-wise optimization [src/llmcompressor/modifiers/autoround/base.py:41-66]().

```mermaid
graph LR
    subgraph "LLM-Compressor Model Space"
        DecLayer["decoding_layer [torch.nn.Module]"]
    end

    subgraph "AutoRound Wrapper Space [src/llmcompressor/modifiers/autoround/base.py]"
        PTWrapper["_PretrainModelWrapper [src/llmcompressor/modifiers/autoround/base.py:52]"]
        LLWrapper["_LLModelWrapper [src/llmcompressor/modifiers/autoround/base.py:41]"]
    end

    subgraph "External Library Space"
        AR["AutoRound [auto_round.AutoRound]"]
    end

    DecLayer -->|Wrapped by| PTWrapper
    PTWrapper -->|Contains| LLWrapper
    LLWrapper -->|Passed to| AR
    PTWrapper -.Exposes.-> Attrs["dtype, model.layers"]
```

Sources: `[src/llmcompressor/modifiers/autoround/base.py:41-66](), [src/llmcompressor/modifiers/autoround/base.py:7-9]()`

### Offloading Suspension

The `suspend_offloading` context manager removes `compressed-tensors` device management, allowing `AutoRound` to take over device movement when `device_ids` is specified [src/llmcompressor/modifiers/autoround/base.py:83-105]() [src/llmcompressor/modifiers/autoround/base.py:284-288]().

Sources: `[src/llmcompressor/modifiers/autoround/base.py:83-105](), [src/llmcompressor/modifiers/autoround/base.py:284-288]()`

## Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config_groups` | Dict | - | Quantization schemes to apply to target modules [src/llmcompressor/modifiers/autoround/base.py:146-147]() |
| `targets` | List[str] | - | Layer names to quantize [src/llmcompressor/modifiers/autoround/base.py:148-149]() |
| `ignore` | List[str] | [] | Modules to exclude from quantization [src/llmcompressor/modifiers/autoround/base.py:150-151]() |
| `scheme` | str/Dict | - | Single quantization scheme to apply (e.g., `"W4A16"`, `"NVFP4"`) [src/llmcompressor/modifiers/autoround/base.py:152-155]() |
| `iters` | int | 200 | Number of tuning iterations per block [src/llmcompressor/modifiers/autoround/base.py:156-157]() |
| `enable_torch_compile` | bool | True | Enable `torch.compile` for tuning acceleration [src/llmcompressor/modifiers/autoround/base.py:158-160]() |
| `batch_size` | int | 8 | Calibration batch size for AutoRound [src/llmcompressor/modifiers/autoround/base.py:161-163]() |
| `lr` | float/None | None | Learning rate for tuning [src/llmcompressor/modifiers/autoround/base.py:175]() |
| `device_ids` | str/None | None | Device map for layer dispatch (e.g., `"0,1"`) [src/llmcompressor/modifiers/autoround/base.py:164-167]() |

### Recommended Accuracy Configurations
AutoRound provides recommended configurations to balance speed and accuracy [examples/autoround/README.md:46-52]():

| Mode | Batch Size | Iterations | Samples | Sequence Length |
|------|------------|------------|---------|-----------------|
| `default` | 8 | 200 | 128 | 2048 |
| `best` | 8 | 1000 | 512 | 2048 |
| `light` | 8 | 50 | 128 | 2048 |
| `fast` | 4 | 200 | 128 | 512 |

Sources: `[src/llmcompressor/modifiers/autoround/base.py:106-178](), [examples/autoround/README.md:46-52](), [examples/autoround/README.md:33-40]()`

## Calibration Data Handling

AutoRound is sensitive to the structure of calibration data, particularly attention masks. 

### Attention Mask Normalization
The `fix_attention_mask` function collapses high-rank causal masks (e.g., `[batch, 1, 1, seq]`) to a 2D token validity mask (`[batch, seq]`) and ensures at least one position is masked if the mask is otherwise fully dense [src/llmcompressor/modifiers/autoround/utils.py:107-146]().

### Batch Processing
The `fix_batch_if_needed` utility normalizes custom calibration batches during dataset preparation [src/llmcompressor/modifiers/autoround/base.py:69-80]().

Sources: `[src/llmcompressor/modifiers/autoround/utils.py:107-146](), [src/llmcompressor/modifiers/autoround/base.py:69-80]()`

## Supported Quantization Schemes

AutoRound supports multiple quantization formats through internal scheme mapping [examples/autoround/README.md:63-76]():
- **Weight-only**: `W2A16` through `W7A16`, `W8A16` [examples/autoround/README.md:34]()
- **Floating Point / Microscaling**: `NVFP4`, `MXFP4`, `MXFP8` [examples/autoround/README.md:76-78]()
- **FP8**: Static and dynamic `W8A8-FP8` configurations [examples/autoround/README.md:73-75]()

### Scheme Mapping Logic

```mermaid
graph TB
    subgraph "Configuration Input"
        ConfigGroups["config_groups [src/llmcompressor/modifiers/autoround/base.py:146]"]
        PresetStr["scheme: str [src/llmcompressor/modifiers/autoround/base.py:152]"]
    end

    subgraph "Mapping Process"
        Check{"Is preset scheme?"}
        Extract["Extract from config_groups"]
        Map["_mapping_config_to_autoround [src/llmcompressor/modifiers/autoround/base.py:479]"]
    end

    subgraph "AutoRound Scheme"
        ARScheme["ARQuantizationScheme [auto_round.schemes.QuantizationScheme]"]
    end

    ConfigGroups --> Check
    PresetStr --> Check
    Check -->|Yes| ARScheme
    Check -->|No| Extract
    Extract --> Map
    Map --> ARScheme
```

Sources: `[src/llmcompressor/modifiers/autoround/base.py:479-568](), [src/llmcompressor/modifiers/autoround/base.py:8-10](), [tests/llmcompressor/transformers/autoround/test_autoround_oneshot.py:31-71]()`

## Block-wise Tuning Process

AutoRound processes decoder layers sequentially, with each layer undergoing optimization before moving to the next [examples/autoround/README.md:1-6]():

```mermaid
graph TB
    subgraph "Per-Layer Workflow [src/llmcompressor/modifiers/autoround/base.py]"
        Inputs["Cached Inputs: _all_module_input"]
        Wrap["Wrap Layer: _wrap_decoding_layer"]
        Preprocess["Preprocess: _preprocess_qparams"]
        Context["Context Managers: torch.enable_grad(), suspend_offloading"]
        Init["AutoRound Init: scheme, iters, lr, batch_size"]
        Quantize["quantize_block: SignSGD optimization loop"]
        Unwrap["Unwrap Layer"]
        Postprocess["Postprocess: _postprocess_qparams"]
        PropagateQ["Propagate q_input to next layer"]
    end

    Inputs --> Wrap
    Wrap --> Preprocess
    Preprocess --> Context
    Context --> Init
    Init --> Quantize
    Quantize --> Unwrap
    Unwrap --> Postprocess
    Postprocess --> PropagateQ
```

Sources: `[src/llmcompressor/modifiers/autoround/base.py:235-345](), [src/llmcompressor/modifiers/autoround/base.py:61-67](), [examples/autoround/README.md:42-51]()`

## Parameter Mapping and State Management

AutoRound uses different parameter naming conventions than `llm-compressor`. The modifier handles bidirectional mapping:
- **Preprocessing (LLMC -> AutoRound)**: Removes `compressed-tensors` quantization parameters (e.g., `weight_scale`) to avoid conflicts during tuning [src/llmcompressor/modifiers/autoround/base.py:378-403]().
- **Postprocessing (AutoRound -> LLMC)**: Maps optimized parameters back to `QuantizationArgs` [src/llmcompressor/modifiers/autoround/base.py:405-477]().

Sources: `[src/llmcompressor/modifiers/autoround/base.py:378-477]()`

## Device Management and Distributed Support

- **Single GPU Mode (`device_ids=None`)**: Layers remain on their current device and internal offloading is disabled [src/llmcompressor/modifiers/autoround/base.py:299-314]().
- **Multi-GPU Dispatch (`device_ids="0,1"`)**: AutoRound manages layer placement across specified GPUs [src/llmcompressor/modifiers/autoround/base.py:302-314]().
- **Distributed Data Parallel (DDP)**: Rank-local GPU groups tune decoding blocks concurrently, governed by `LLMCOMPRESSOR_GPUS_PER_GROUP` [src/llmcompressor/modifiers/autoround/utils.py:18-76]().

Sources: `[src/llmcompressor/modifiers/autoround/base.py:164-167](), [src/llmcompressor/modifiers/autoround/base.py:299-314](), [src/llmcompressor/modifiers/autoround/utils.py:18-76]()`

## Known Limitations

1. **Output Activation Quantization**: Not supported (`output_activations` must be `None`) [src/llmcompressor/modifiers/autoround/base.py:544-546]().
2. **Group-wise Input Activation**: Not supported (only TENSOR, CHANNEL, TOKEN strategies allowed) [src/llmcompressor/modifiers/autoround/base.py:548-552]().

Sources: `[src/llmcompressor/modifiers/autoround/base.py:544-552]()`

---

# Page: Sparsification & Expert Pruning

# Sparsification & Expert Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/entrypoints/oneshot.md](docs/guides/entrypoints/oneshot.md)
- [examples/reap_expert_pruning/README.md](examples/reap_expert_pruning/README.md)
- [examples/reap_expert_pruning/qwen3_example.py](examples/reap_expert_pruning/qwen3_example.py)
- [examples/reap_expert_pruning/qwen3_prune_from_report.py](examples/reap_expert_pruning/qwen3_prune_from_report.py)
- [experimental/mone_expert_pruning/qwen3_example.py](experimental/mone_expert_pruning/qwen3_example.py)
- [src/llmcompressor/entrypoints/converter/__init__.py](src/llmcompressor/entrypoints/converter/__init__.py)
- [src/llmcompressor/entrypoints/converter/expert_pruner.py](src/llmcompressor/entrypoints/converter/expert_pruner.py)
- [src/llmcompressor/modifiers/pruning/__init__.py](src/llmcompressor/modifiers/pruning/__init__.py)
- [src/llmcompressor/modifiers/pruning/mone/__init__.py](src/llmcompressor/modifiers/pruning/mone/__init__.py)
- [src/llmcompressor/modifiers/pruning/mone/base.py](src/llmcompressor/modifiers/pruning/mone/base.py)
- [src/llmcompressor/modifiers/pruning/mone/utils.py](src/llmcompressor/modifiers/pruning/mone/utils.py)
- [src/llmcompressor/modifiers/pruning/reap/base.py](src/llmcompressor/modifiers/pruning/reap/base.py)
- [src/llmcompressor/modifiers/pruning/reap/utils.py](src/llmcompressor/modifiers/pruning/reap/utils.py)
- [tests/llmcompressor/entrypoints/converter/__init__.py](tests/llmcompressor/entrypoints/converter/__init__.py)
- [tests/llmcompressor/entrypoints/converter/test_expert_pruner.py](tests/llmcompressor/entrypoints/converter/test_expert_pruner.py)
- [tests/llmcompressor/modifiers/pruning/mone/__init__.py](tests/llmcompressor/modifiers/pruning/mone/__init__.py)
- [tests/llmcompressor/modifiers/pruning/mone/test_base.py](tests/llmcompressor/modifiers/pruning/mone/test_base.py)
- [tests/llmcompressor/modifiers/pruning/mone/test_e2e.py](tests/llmcompressor/modifiers/pruning/mone/test_e2e.py)
- [tests/llmcompressor/modifiers/pruning/mone/test_tracker.py](tests/llmcompressor/modifiers/pruning/mone/test_tracker.py)
- [tests/llmcompressor/modifiers/pruning/reap/test_base.py](tests/llmcompressor/modifiers/pruning/reap/test_base.py)
- [tests/llmcompressor/modifiers/pruning/reap/test_ddp.py](tests/llmcompressor/modifiers/pruning/reap/test_ddp.py)
- [tests/llmcompressor/modifiers/pruning/reap/test_tracker.py](tests/llmcompressor/modifiers/pruning/reap/test_tracker.py)

</details>



This page documents the sparsification and expert pruning techniques supported by `llm-compressor`, covering classical weight pruning algorithms (SparseGPT, WANDA, magnitude pruning), their deprecation status for inference deployment, and modern Mixture-of-Experts (MoE) pruning frameworks including REAP (Router-weighted Expert Activation Pruning), MoNE (Mixture of Novices), saliency reports, and the `ExpertPruner` checkpoint converter [src/llmcompressor/modifiers/pruning/sparsegpt/base.py:24-72](), [src/llmcompressor/modifiers/pruning/reap/base.py:38-43](), [src/llmcompressor/modifiers/pruning/mone/base.py:52-69]().

## Overview & Deprecation Status

Sparsification reduces model size and computational requirements by setting a portion of model weights or structural elements (such as MoE experts) to zero or collapsing them. 

**Important Note on Classical Pruning Deprecation:**
While `llm-compressor` provides utilities for classical weight pruning (SparseGPT, WANDA, and magnitude pruning with 2:4 semi-structured or unstructured sparsity), **these classical sparsity structures are deprecated for deployment** due to the lack of optimized hardware and kernel support in primary inference engines like vLLM. They remain in the codebase primarily for research purposes, ablation studies, and historical compatibility. Conversely, **expert pruning (REAP and MoNE)** is fully supported and actively used to reduce the VRAM footprint of MoE models by structurally eliminating or collapsing entire expert blocks.

**Sources:** [src/llmcompressor/modifiers/pruning/sparsegpt/base.py:24-72](), [src/llmcompressor/modifiers/pruning/wanda/base.py:22-62](), [src/llmcompressor/modifiers/pruning/reap/base.py:38-43]()

---

## Classical Sparsity Structures & Pruning Modifiers

`llm-compressor` supports classical sparsity structures via the `mask_structure` parameter, parsed using internal validation logic [src/llmcompressor/modifiers/pruning/sparsegpt/sgpt_base.py:30-41]().

| Structure | Description | Pattern | Status |
|-----------|-------------|---------|--------|
| `N:M` (e.g., `2:4`) | Semi-structured sparsity | N zeros in every contiguous group of M elements | Deprecated for Deployment |
| `0:0` | Unstructured sparsity | Zeros can appear anywhere globally | Deprecated for Deployment |

### Sparsity Configuration Logic

```mermaid
graph TD
    subgraph "Sparsity Configuration Flow"
        INPUT["mask_structure (str)"] --> VALIDATE["_validate_model_after"]
        VALIDATE --> SPLIT["_split_mask_structure"]
        SPLIT --> P_N["_prune_n (int)"]
        SPLIT --> P_M["_prune_m (int)"]
    end

    subgraph "Code Entity Space"
        S_BASE["SparsityModifierBase"]
        M_VAL["model_validator"]
    end

    S_BASE -- "inherits / uses" --> M_VAL
    M_VAL -- "calls" --> VALIDATE
    P_N -- "stored in" --> S_BASE
    P_M -- "stored in" --> S_BASE
```

**Sources:** [src/llmcompressor/modifiers/pruning/sparsegpt/sgpt_base.py:30-41](), [src/llmcompressor/modifiers/pruning/sparsegpt/sgpt_base.py:70-88]()

### Classical Pruning Modifiers Overview
- **SparseGPT (`SparseGPTModifier`)**: Implements one-shot second-order pruning using Hessian approximation matrices accumulated during calibration via `accumulate_hessian` [src/llmcompressor/modifiers/pruning/sparsegpt/base.py:24-114]().
- **WANDA (`WandaPruningModifier`)**: Combines weight magnitude with input activation norms (`_row_scalars`) to identify unimportant weights without computing inverse Hessians [src/llmcompressor/modifiers/pruning/wanda/base.py:22-99]().
- **Magnitude Pruning (`MagnitudePruningModifier`)**: Evaluates weights strictly by absolute value, supporting dynamic pruning schedules (e.g., cubic scheduling) during fine-tuning [src/llmcompressor/modifiers/pruning/magnitude/base.py:24-73]().
- **Constant Pruning (`ConstantPruningModifier`)**: Preserves pre-existing sparsity masks during subsequent fine-tuning or distillation stages [src/llmcompressor/modifiers/pruning/constant/base.py:14-73]().

**Sources:** [src/llmcompressor/modifiers/pruning/sparsegpt/base.py:24-173](), [src/llmcompressor/modifiers/pruning/wanda/base.py:22-142](), [src/llmcompressor/modifiers/pruning/magnitude/base.py:24-144](), [src/llmcompressor/modifiers/pruning/constant/base.py:14-76]()

---

## Expert Pruning Modifiers: REAP & MoNE

For Mixture-of-Experts (MoE) architectures, structural pruning targets entire expert MLPs rather than individual weights. `llm-compressor` implements two leading expert pruning/collapsing modifiers: **REAP** and **MoNe**.

### REAP (Router-weighted Expert Activation Pruning)
`REAPPruningModifier` structurally removes low-saliency experts from MoE layers [src/llmcompressor/modifiers/pruning/reap/base.py:38-43](). For each expert $j$, the saliency score is defined as:

$$S_j = \frac{1}{N_j} \sum_{t} g_j(t) \cdot \|f_j(t)\|_2$$

where:
- $g_j(t)$ is the router gate weight assigned to expert $j$ for token $t$.
- $f_j(t)$ is expert $j$'s output activation vector, with L2 norm $\|f_j(t)\|_2$.
- $N_j$ is the total number of tokens routed to expert $j$ during calibration.

### MoNe (Mixture of Novices)
`MoNePruningModifier` shares REAP's sequential collapse workflow but utilizes an alternative "fusion" saliency metric [src/llmcompressor/modifiers/pruning/mone/base.py:52-69](). Instead of completely deleting expert weights, MoNe *collapses* low-saliency experts into constant "novice" vectors (their mean output over calibration tokens), leaving the router width untouched so novices continue to receive their routing weights [src/llmcompressor/modifiers/pruning/mone/base.py:52-69](). The MoNe saliency metric is:

$$S_j = \|\text{std}(f_j)\|_2 \cdot \mathbb{E}_t \left[ g_j(t) \cdot \mathbb{I}(j \in \text{top-k}) \right]$$

### Expert Pruning Execution Flow

```mermaid
graph TD
    subgraph "Natural Language & Configuration Space"
        REC["Recipe YAML / REAPPruningModifier"] --> INIT["on_initialize (get_moe_attrs)"]
    end

    subgraph "Code Entity Space"
        INIT --> CALIB["Calibration Forward Pass"]
        CALIB --> TRACK["REAPSaliencyTracker / MoNeSaliencyTracker Hooks"]
        TRACK --> REDUCE["reduce_saliency_stats (Distributed All-Reduce)"]
        REDUCE --> END_EPOCH["on_sequential_epoch_end"]
        END_EPOCH --> PRUNE["prune_moe_layer / collapse_moe_layer"]
        PRUNE --> UPDATE["update_model_config / Save Checkpoint"]
    end
```

**Sources:** [src/llmcompressor/modifiers/pruning/reap/base.py:38-176](), [src/llmcompressor/modifiers/pruning/reap/utils.py:58-392](), [src/llmcompressor/modifiers/pruning/mone/base.py:52-159](), [src/llmcompressor/modifiers/pruning/mone/utils.py:52-166]()

---

## Saliency Reports & Checkpoint-Space Pruning

Both REAP and MoNe support **report-only mode** (`sparsity=0.0` with a specified `report_path`), which computes and serializes per-expert statistics (`count` and `saliency`) to a JSON file without altering model weights [src/llmcompressor/modifiers/pruning/reap/base.py:64-70](), [src/llmcompressor/modifiers/pruning/mone/base.py:80-84]().

### Saliency Visualization and `ExpertPruner`
1. **Visualization:** Saliency reports can be plotted as layer-wise heatmaps using `tools/plot_reap_report.py` [examples/reap_expert_pruning/README.md:38-43]().
2. **Direct Checkpoint Pruning:** The `ExpertPruner` utility (`src/llmcompressor/entrypoints/converter/expert_pruner.py`) reads saliency JSON reports and prunes safetensors checkpoints shard-by-shard on disk *without* loading the full model into memory [examples/reap_expert_pruning/README.md:45-56]().
3. **Scoring Modes:** `ExpertPruner` supports scoring by REAP `saliency`, `layerwise_saliency` (normalized per layer), routed token `count`, or router-weight `magnitude` [examples/reap_expert_pruning/README.md:49-50]().
4. **Uniform vs. Non-Uniform & Group-Limited Routers:** With `uniform=True`, an identical fraction of experts is pruned from every layer. With `uniform=False`, lowest-scoring experts are pruned globally across layers. For models with group-limited routers (such as DeepSeek-V3), experts are partitioned into groups, and `ExpertPruner` enforces strict group-balanced uniform pruning [examples/reap_expert_pruning/README.md:52-62]().

### Checkpoint-Space Pruning Architecture

```mermaid
graph TD
    subgraph "Report and Converter Workflow"
        MOD["REAPPruningModifier (sparsity=0.0)"] -->|Writes JSON| REP["report_path (saliency.json)"]
        REP --> PLOT["tools/plot_reap_report.py"]
        REP --> PRUNER["ExpertPruner (src/llmcompressor/entrypoints/converter/expert_pruner.py)"]
        PRUNER -->|Shard-by-Shard Safetensors Update| OUT["Pruned Checkpoint on Disk"]
    end
```

**Sources:** [examples/reap_expert_pruning/README.md:27-63](), [src/llmcompressor/modifiers/pruning/reap/base.py:64-70](), [src/llmcompressor/modifiers/pruning/mone/base.py:80-84]()

---

## Sources
- [src/llmcompressor/modifiers/pruning/sparsegpt/base.py:24-173]()
- [src/llmcompressor/modifiers/pruning/wanda/base.py:22-142]()
- [src/llmcompressor/modifiers/pruning/magnitude/base.py:24-144]()
- [src/llmcompressor/modifiers/pruning/constant/base.py:14-76]()
- [src/llmcompressor/modifiers/pruning/reap/base.py:38-176]()
- [src/llmcompressor/modifiers/pruning/reap/utils.py:58-392]()
- [src/llmcompressor/modifiers/pruning/mone/base.py:52-159]()
- [src/llmcompressor/modifiers/pruning/mone/utils.py:52-166]()
- [examples/reap_expert_pruning/README.md:27-63]()

---

# Page: Transform Modifiers

# Transform Modifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/scripts/zensical_gen_files.py](docs/scripts/zensical_gen_files.py)
- [examples/imatrix/README.md](examples/imatrix/README.md)
- [examples/imatrix/llama3_imatrix_example.py](examples/imatrix/llama3_imatrix_example.py)
- [examples/imatrix/llama3_nvfp4_imatrix_example.py](examples/imatrix/llama3_nvfp4_imatrix_example.py)
- [examples/imatrix/llama3_nvfp4_imatrix_example_ddp.py](examples/imatrix/llama3_nvfp4_imatrix_example_ddp.py)
- [examples/quantization_attention/README.md](examples/quantization_attention/README.md)
- [examples/quantization_attention/llama3_attention.py](examples/quantization_attention/llama3_attention.py)
- [examples/quantization_kv_cache/llama3_fp8_head_kv_example.py](examples/quantization_kv_cache/llama3_fp8_head_kv_example.py)
- [examples/transform/README.md](examples/transform/README.md)
- [examples/transform/quip_example.py](examples/transform/quip_example.py)
- [examples/transform/spinquant_cohere2_moe_example.py](examples/transform/spinquant_cohere2_moe_example.py)
- [examples/transform/spinquant_example.py](examples/transform/spinquant_example.py)
- [experimental/attention/README.md](experimental/attention/README.md)
- [experimental/attention/llama3_attention_r3_nvfp4.py](experimental/attention/llama3_attention_r3_nvfp4.py)
- [src/llmcompressor/entrypoints/model_free/README.md](src/llmcompressor/entrypoints/model_free/README.md)
- [src/llmcompressor/entrypoints/model_free/spinquant.py](src/llmcompressor/entrypoints/model_free/spinquant.py)
- [src/llmcompressor/modeling/fuse.py](src/llmcompressor/modeling/fuse.py)
- [src/llmcompressor/modeling/moe/cohere2_moe.py](src/llmcompressor/modeling/moe/cohere2_moe.py)
- [src/llmcompressor/modifiers/transform/__init__.py](src/llmcompressor/modifiers/transform/__init__.py)
- [src/llmcompressor/modifiers/transform/quip/__init__.py](src/llmcompressor/modifiers/transform/quip/__init__.py)
- [src/llmcompressor/modifiers/transform/quip/base.py](src/llmcompressor/modifiers/transform/quip/base.py)
- [src/llmcompressor/modifiers/transform/spinquant/__init__.py](src/llmcompressor/modifiers/transform/spinquant/__init__.py)
- [src/llmcompressor/modifiers/transform/spinquant/base.py](src/llmcompressor/modifiers/transform/spinquant/base.py)
- [src/llmcompressor/modifiers/transform/spinquant/mappings.py](src/llmcompressor/modifiers/transform/spinquant/mappings.py)
- [src/llmcompressor/modifiers/transform/spinquant/norm_mappings.py](src/llmcompressor/modifiers/transform/spinquant/norm_mappings.py)
- [src/llmcompressor/pipelines/data_free/pipeline.py](src/llmcompressor/pipelines/data_free/pipeline.py)
- [tests/llmcompressor/entrypoints/model_free/test_spinquant_converter.py](tests/llmcompressor/entrypoints/model_free/test_spinquant_converter.py)
- [tests/llmcompressor/modifiers/transform/imatrix/test_e2e_integration.py](tests/llmcompressor/modifiers/transform/imatrix/test_e2e_integration.py)
- [tests/llmcompressor/modifiers/transform/test_correctness.py](tests/llmcompressor/modifiers/transform/test_correctness.py)
- [tests/llmcompressor/modifiers/transform/test_serialization.py](tests/llmcompressor/modifiers/transform/test_serialization.py)
- [tests/llmcompressor/pipelines/sequential/test_pipeline.py](tests/llmcompressor/pipelines/sequential/test_pipeline.py)

</details>



Transform modifiers apply mathematical transformations (rotations) to model weights and activations to reduce quantization error. By rotating tensors into a space with a smaller dynamic range, quantization becomes more effective without accuracy loss. This document covers `SpinQuantModifier` and `QuIPModifier`, the two transform modifier implementations in `llm-compressor`, offline SpinQuant checkpoint conversion, experimental attention quantization, and importance-weighted calibration using the `imatrix_mse` observer.

---

## 1. Overview

Transform modifiers inject rotation matrices into neural networks to improve quantization accuracy. The key insight is that quantization error depends on the dynamic range of values being quantized. By applying carefully chosen rotations, the effective dynamic range is reduced, allowing lower-bit quantization with minimal accuracy degradation.

**Core Benefits:**
- Reduced quantization error without additional training.
- Compatible with any quantization scheme (W4A16, W8A8, etc.).
- Can be applied data-free (no calibration required).
- Some transforms are "offline" (fused into weights) with zero runtime cost.
- Online transforms can leverage specialized kernels (e.g., `hadacore` in vLLM).

**Available Implementations:**
- `SpinQuantModifier`: Architecture-aware rotations (R1, R2, R3, R4) targeting specific layer types [src/llmcompressor/modifiers/transform/spinquant/base.py:35-35]().
- `QuIPModifier`: Uniform rotations (V, U) applied to all linear layers [src/llmcompressor/modifiers/transform/quip/base.py:25-25]().
- `imatrix_mse` Observer: A specialized observer that weights quantization error by per-input-channel activation importance ($E[x^2]$) [examples/imatrix/README.md:1-5]().

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:35-85]()`, `[src/llmcompressor/modifiers/transform/quip/base.py:25-73]()`, `[examples/imatrix/README.md:1-5]()`

---

## 2. Transform Types and Properties

### Transform Type Options

`llm-compressor` supports three transform construction methods, specified via the `transform_type` parameter:

| Transform Type | Description | Size Constraints | Performance Cost |
|---|---|---|---|
| `hadamard` | Sylvester construction of Hadamard matrices. | Dimensions must be powers of 2. | Lowest (uses `hadacore` kernels). |
| `random-hadamard` | Randomized Hadamard with padding. | Supports most sizes. | Medium. |
| `random-matrix` | Random orthogonal matrices. | Any size. | Highest. |

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:88-90]()`, `[src/llmcompressor/modifiers/transform/quip/base.py:76-78]()`, `[examples/transform/README.md:45-47]()`

### Offline vs Online Rotations

"Offline" rotations are mathematically fused into the weights of the model during the initialization or calibration phase. "Online" rotations are inserted as new layers (via hooks) and must be computed during every forward pass.

Title: Rotation Lifecycle and Fusion
```mermaid
graph LR
    subgraph "Offline_Rotations"
        OR["Fused into weights"]
        OR1["Zero runtime cost"]
        OR2["Applied via weight_input or weight_output"]
        OR3["Merged during apply_transform_config"]
        OR --- OR1
        OR --- OR2
        OR --- OR3
    end
    
    subgraph "Online_Rotations"
        ONL["Applied at runtime"]
        ONL1["Requires forward hooks"]
        ONL2["Applied via input or output locations"]
        ONL3["Can use specialized kernels"]
        ONL --- ONL1
        ONL --- ONL2
        ONL --- ONL3
    end
    
    OFFLINE["Offline: R1, R2, U_weight, V_weight"] --> OR
    ONLINE["Online: R3, R4, U_output, V_input"] --> ONL
```

**Transform Locations:**
- `weight_input`: Fused into weight matrix on input dimension (offline) [src/llmcompressor/modifiers/transform/quip/base.py:146-146]().
- `weight_output`: Fused into weight matrix on output dimension (offline) [src/llmcompressor/modifiers/transform/quip/base.py:163-163]().
- `input`: Applied to activations before layer (online) [src/llmcompressor/modifiers/transform/quip/base.py:141-141]().
- `output`: Applied to activations after layer (online) [src/llmcompressor/modifiers/transform/quip/base.py:168-168]().

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:45-48]()`, `[src/llmcompressor/modifiers/transform/quip/base.py:31-38]()`

---

## 3. SpinQuantModifier Architecture

`SpinQuantModifier` implements the SpinQuant algorithm with architecture-specific rotation schemes (R1, R2, R3, R4) [src/llmcompressor/modifiers/transform/spinquant/base.py:35-38]().

### Class Hierarchy and Lifecycle

Title: SpinQuantModifier Entity Association
```mermaid
graph TB
    Modifier["llmcompressor.modifiers.Modifier"]
    SpinQuantModifier["llmcompressor.modifiers.transform.SpinQuantModifier"]
    Modifier --> SpinQuantModifier
    
    subgraph "Configuration_Entities"
        TC["compressed_tensors.transform.TransformConfig"]
        TS["compressed_tensors.transform.TransformScheme"]
        TA["compressed_tensors.transform.TransformArgs"]
        SM["llmcompressor.modifiers.transform.spinquant.mappings.SpinQuantMapping"]
        NM["llmcompressor.modifiers.transform.spinquant.norm_mappings.NormMapping"]
        
        TC --> TS
        TS --> TA
        SpinQuantModifier --> SM
        SpinQuantModifier --> NM
    end
    
    subgraph "Lifecycle_Methods"
        INIT["on_initialize() infer_mapping_from_model and create R1/R2/R3/R4 schemes"]
        START["on_calibration_start() untie_word_embeddings, _center_embeddings, _fuse_norms, apply_transform_config"]
    end
    
    SpinQuantModifier --> INIT
    INIT --> START
```

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:125-162]()`

### Rotation Schemes

Each rotation scheme targets different layers and dimensions based on the SpinQuant paper:

| Rotation | Target Layers | Location | Block Size | Mergeable | Purpose |
|---|---|---|---|---|---|
| **R1** | Hidden state paths | weight_output, weight_input | `hidden_size` | Yes | Reduce outliers in hidden states. |
| **R2** | Attention V/O paths | weight_output, weight_input | `head_dim` | Yes | Reduce attention output outliers. |
| **R3** | Attention Q/K paths | input, output | `head_dim` | No | Rotate attention computation. |
| **R4** | MLP paths | input, weight_input | `hidden_size` | No | Reduce MLP activation outliers. |

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:45-48]`, `[src/llmcompressor/modifiers/transform/spinquant/base.py:134-144]()`

### SpinQuantMapping — Architecture-Specific Targeting

`SpinQuantMapping` defines which layers to target for each rotation scheme. Mappings are architecture-specific and inferred automatically via `infer_mapping_from_model` [src/llmcompressor/modifiers/transform/spinquant/mappings.py:87-95]().

Title: Model Architecture to SpinQuantMapping Association
```mermaid
graph TB
    Model["transformers.PreTrainedModel"]
    
    subgraph "SpinQuantMapping_Fields"
        EMB["embedding re:.*embed_tokens$"]
        ATTN["attn re:.*self_attn$"]
        ATTN_Q["attn_q re:.*q_proj$"]
        ATTN_K["attn_k re:.*k_proj$"]
        ATTN_V["attn_v re:.*v_proj$"]
        ATTN_O["attn_o re:.*o_proj$"]
        MLP_IN["mlp_in up_proj, gate_proj"]
        MLP_OUT["mlp_out down_proj"]
        LM_HEAD["lm_head lm_head"]
    end
    
    subgraph "Mapping_Registry"
        REG["SPINQUANT_MAPPING_REGISTRY"]
        DEFAULT["_default_mappings"]
        LLAMA["LlamaForCausalLM"]
        COHERE["Cohere2MoeForCausalLM"]
    end
    
    Model --> infer_mapping_from_model
    infer_mapping_from_model --> REG
    REG --> LLAMA
    REG --> COHERE
    REG --> DEFAULT
    
    LLAMA --> EMB
    LLAMA --> ATTN
    LLAMA --> ATTN_Q
    LLAMA --> ATTN_K
    LLAMA --> ATTN_V
    LLAMA --> ATTN_O
    LLAMA --> MLP_IN
    LLAMA --> MLP_OUT
    LLAMA --> LM_HEAD
```

Sources: `[src/llmcompressor/modifiers/transform/spinquant/mappings.py:8-84]()`

### Norm Layer Fusing and Embedding Centering

Before applying transforms, `SpinQuantModifier` performs structural modifications to the model:
1. **Untie Embeddings**: Prevents unintended side effects when centering embeddings [src/llmcompressor/modifiers/transform/spinquant/base.py:155]().
2. **Embedding Centering**: `_center_embeddings` normalizes embedding weights to zero mean [src/llmcompressor/modifiers/transform/spinquant/base.py:159]().
3. **Norm Fusing**: `_fuse_norms` absorbs norm layer weights (e.g., LayerNorm/RMSNorm) into subsequent linear layers based on `NormMapping` [src/llmcompressor/modifiers/transform/spinquant/base.py:160]().

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:151-161]()`, `[src/llmcompressor/modifiers/transform/spinquant/norm_mappings.py:8-28]()`

---

## 4. QuIPModifier Architecture

`QuIPModifier` applies uniform V (input side) and U (output side) rotations to all linear layers as described in the QuIP and QuIP# papers [src/llmcompressor/modifiers/transform/quip/base.py:25-38]().

### V and U Rotation Schemes

| Rotation | Location | Mergeable | Purpose |
|---|---|---|---|
| **V** | `input` (online), `weight_input` (offline, inverse) | Partially | Rotate input activations to spread outliers. |
| **U** | `weight_output` (offline), `output` (online, inverse) | Partially | Rotate output activations. |

**Note:** Output rotations (`"u"`) are often not performant and may not increase accuracy in practice. The library recommends using only input rotations (`["v"]`) by default [src/llmcompressor/modifiers/transform/quip/base.py:54-55]().

Sources: `[src/llmcompressor/modifiers/transform/quip/base.py:134-173]()`

---

## 5. Offline SpinQuant Checkpoint Converter

`llm-compressor` provides model-free utilities to convert pre-existing or external SpinQuant checkpoints and apply weight rotations offline via `src/llmcompressor/entrypoints/model_free/spinquant.py`. This utility allows users to fuse R1/R2 rotations directly into model weights without running a full calibration session through `oneshot()`.

Sources: `[src/llmcompressor/entrypoints/model_free/spinquant.py:1-20]()`

---

## 6. Importance Matrix (IMatrix) Gathering

The `imatrix_mse` observer weights quantization error by per-input-channel activation importance, defined as the expectation of the squared input $E[x^2]$. This ensures that channels carrying more signal get more careful range optimization during MSE grid search [examples/imatrix/README.md:1-5]().

### IMatrix Collection Lifecycle

Importance statistics are collected via forward pre-hooks attached to target `nn.Linear` modules during calibration [examples/imatrix/README.md:3-5]().

Title: IMatrix Data Flow
```mermaid
graph TB
    subgraph "IMatrixMSEObserver_Flow"
        ATTACH["attach module"]
        HOOK["_hook mod, args: 1. Detach input x, 2. Compute x^2, 3. Sum over tokens"]
        ACCUM["Accumulate in _imatrix_sum and _imatrix_count"]
        CALIB["update_statistics_from_observed: 1. Normalize importance, 2. Weighted Grid Search"]
        DETACH["detach module"]
        
        ATTACH --> HOOK
        HOOK --> ACCUM
        ACCUM --> CALIB
        CALIB --> DETACH
    end
```

**Key Implementation Details:**
- **DDP Support**: Statistics are synchronized across ranks via distributed reduction operators for both sum and count buffers.
- **Fallback**: If importance data is unavailable, the observer falls back to standard uniform MSE behavior.
- **Weight-Only**: Primarily supports CHANNEL, GROUP, and TENSOR_GROUP strategies for weight-only Linear modules.

Sources: `[examples/imatrix/README.md:1-48]()`

---

## 7. Experimental: Attention Quantization

Experimental support exists for quantizing the attention mechanism itself. By using `SpinQuantModifier` with **R3** rotations, the model can perform attention computation in a rotated space. This is critical for low-precision formats like **NVFP4** where outliers in Q/K projections can lead to significant accuracy loss [experimental/attention/llama3_attention_r3_nvfp4.py:56-66]().

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:140-142]()`, `[experimental/attention/llama3_attention_r3_nvfp4.py:9-66]()`

---

## 8. Precision and Numerical Stability

Transforms should be applied at high precision (e.g., `float32` or `float64`) to minimize error accumulation during weight fusing. The `precision` parameter in modifiers defaults to `get_high_precision()` [src/llmcompressor/modifiers/transform/spinquant/base.py:93](), [src/llmcompressor/modifiers/transform/quip/base.py:82]().

Correctness is verified by ensuring the Mean Squared Error (MSE) between original model logits and transformed (unquantized) model logits remains below a tight threshold (e.g., $9e-6$ for BFloat16) [tests/llmcompressor/modifiers/transform/test_correctness.py:14-47]().

Sources: `[src/llmcompressor/modifiers/transform/spinquant/base.py:91-97]()`, `[src/llmcompressor/modifiers/transform/quip/base.py:73-82]()`, `[tests/llmcompressor/modifiers/transform/test_correctness.py:14-47]()`

---

# Page: Compression Formats & Model Saving

# Compression Formats & Model Saving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/entrypoints/convert.md](docs/guides/entrypoints/convert.md)
- [docs/key-models/kimi-k2/fp8-nvfp4-example.md](docs/key-models/kimi-k2/fp8-nvfp4-example.md)
- [docs/key-models/llama4/fp8-example.md](docs/key-models/llama4/fp8-example.md)
- [docs/key-models/mistral-large-3/fp8-example.md](docs/key-models/mistral-large-3/fp8-example.md)
- [docs/key-models/mistral-large-3/index.md](docs/key-models/mistral-large-3/index.md)
- [src/llmcompressor/entrypoints/utils.py](src/llmcompressor/entrypoints/utils.py)
- [src/llmcompressor/transformers/compression/compressed_tensors_utils.py](src/llmcompressor/transformers/compression/compressed_tensors_utils.py)
- [src/llmcompressor/utils/helpers.py](src/llmcompressor/utils/helpers.py)
- [tests/llmcompressor/entrypoints/oneshot/test_oneshot_pre_quantized.py](tests/llmcompressor/entrypoints/oneshot/test_oneshot_pre_quantized.py)
- [tests/llmcompressor/transformers/compression/decompression_configs/fp8_dynamic.yaml](tests/llmcompressor/transformers/compression/decompression_configs/fp8_dynamic.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/w4a16.yaml](tests/llmcompressor/transformers/compression/decompression_configs/w4a16.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/w8a16_dense.yaml](tests/llmcompressor/transformers/compression/decompression_configs/w8a16_dense.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/w8a8.yaml](tests/llmcompressor/transformers/compression/decompression_configs/w8a8.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/fp8_dynamic.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/fp8_dynamic.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/w4a16.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/w4a16.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/w8a16.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/w8a16.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/w8a8.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/w8a8.yaml)
- [tests/llmcompressor/transformers/compression/test_compress_tensor_utils.py](tests/llmcompressor/transformers/compression/test_compress_tensor_utils.py)
- [tests/llmcompressor/transformers/compression/test_decompress.py](tests/llmcompressor/transformers/compression/test_decompress.py)
- [tests/llmcompressor/transformers/compression/test_resave_config.py](tests/llmcompressor/transformers/compression/test_resave_config.py)
- [tests/llmcompressor/transformers/compression/test_run_compressed.py](tests/llmcompressor/transformers/compression/test_run_compressed.py)
- [tests/llmcompressor/utils/test_helpers.py](tests/llmcompressor/utils/test_helpers.py)

</details>



## Purpose and Scope

This page documents the model saving workflow in `llm-compressor`, detailing the integration with the `compressed-tensors` library for on-disk compression. It covers format selection, the `modify_save_pretrained` monkey-patching mechanism, the `ModelCompressor` abstraction, metadata persistence and config resaving via `resave_config`, and the runtime execution paths for compressed models (`run-compressed` and decompression via `CompressedTensorsConfig(dequantize=True)`).

---

## Model Saving Workflow & `ModelCompressor` Integration

When a model is compressed using `llm-compressor`, the persistence phase coordinates weight packaging, configuration updates, embedding re-tying, and recipe logging. This workflow is orchestrated by wrapping the standard Hugging Face `PreTrainedModel.save_pretrained()` method during the pre-processing phase of execution [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:94-104]().

### Code-Entity Architecture: Saving Flow

The following diagram bridges natural language operations to the underlying code entities invoked during model saving:

Title: "ModelSavingCodeFlow"
```mermaid
flowchart TD
    UserCall["User calls PreTrainedModel.save_pretrained()"] --> Wrapper["save_pretrained_wrapper @compressed_tensors_utils.py"]
    Wrapper --> CheckCompress["Check save_compressed flag"]
    CheckCompress -->|True| Compressor["ModelCompressor.compress_model() @ModelCompressor"]
    CheckCompress -->|False| Frozen["Weights remain FROZEN"]
    Compressor --> Retie["_retie_embeddings() @compressed_tensors_utils.py"]
    Frozen --> Retie
    Retie --> Accelerate["to_accelerate() / from_accelerate() @compressed_tensors_utils.py"]
    Accelerate --> DiskWrite["original_save_fn() writes safetensors"]
    DiskWrite --> ConfigUpdate["resave_config() / ModelCompressor.update_config()"]
    ConfigUpdate --> RecipeSave["Recipe YAML & Python Files saved"]
```

The steps executed during `save_pretrained_wrapper`:
1. **Model Compression**: `ModelCompressor.from_pretrained_model` inspects the model structure and constructs the appropriate quantization configuration [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:150-151](). If `save_compressed=True`, weights are packed into their quantized representation [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:118-135]().
2. **Embedding Re-tying**: `_retie_embeddings()` verifies if input and output embeddings (`embed_tokens` and `lm_head`) share identical tensor values, re-linking their references to prevent duplicate storage on disk [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:49-93]().
3. **Safetensors Serialization**: The model is dispatched via Accelerate helpers and written to disk using Hugging Face safetensors [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:139-160]().

**Sources:**
- `modify_save_pretrained` definition: [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:94-104]()
- `save_pretrained_wrapper` implementation: [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:118-161]()
- Embedding re-tying logic: [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:49-93]()

---

## Compression Formats

`llm-compressor` delegates format handling to the `compressed-tensors` library via the `CompressionFormat` enum [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:10-11](). Format selection is inferred automatically based on the active quantization scheme or overridden explicitly via the `quantization_format` argument in `save_pretrained()` [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:108-120]().

### Supported Format Types

| Format Enum / String | Description | Target Algorithms / Use Cases |
|----------------------|-------------|-------------------------------|
| `int-quantized` | Standard uniform integer quantization with scales and zero-points | W8A8 INT8, per-channel or per-tensor quantization |
| `pack-quantized` | Packed bit-width integer weights packed into wider integer buffers | W4A16, W8A16 (GPTQ, AWQ, RTN) |
| `float-quantized` | Floating-point low-precision quantization formats | FP8 (`torch.float8_e4m3fn`), NVFP4, MXFP4/6/8 |
| `marlin-24` | 2:4 structured sparsity combined with INT quantization | Sparse-quantized deployment backends |
| `sparse-bitmask` | Unstructured sparsity represented via compressed bitmasks | Wanda, SparseGPT magnitude pruning outputs |

**Sources:**
- `CompressionFormat` imports: [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:10-11]()
- Format parameter handling: [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:108-135]()

---

## Config Resaving (`resave_config`) & Metadata Management

When saving compressed or modified models, transformers-serialized configurations might drop or alter architectural attributes (such as pruned expert counts, untied embeddings, or custom dtypes). `llm-compressor` provides `resave_config` to patch and correctly persist metadata [tests/llmcompressor/transformers/compression/test_resave_config.py:6-9]().

### Code-Entity Architecture: Config Resaving & Patching

Title: "ConfigResavingCodeFlow"
```mermaid
flowchart TD
    CallResave["resave_config(config, save_dir) @compressed_tensors_utils.py"] --> LoadOriginal["Load original config.json from config._name_or_path"]
    LoadOriginal --> ExtractAttrs["Extract dict via config.to_dict()"]
    ExtractAttrs --> PatchCheck{Check modifications}
    PatchCheck -->|Expert Counts| PatchExperts["Patch num_experts / num_local_experts"]
    PatchCheck -->|Embedding Ties| PatchTie["Patch tie_word_embeddings"]
    PatchCheck -->|Data Types| PatchDtype["Patch torch_dtype / dtype"]
    PatchExperts --> AtomicWrite["Atomically write sorted, indented JSON to save_dir/config.json"]
    PatchTie --> AtomicWrite
    PatchDtype --> AtomicWrite
```

`resave_config` loads the pristine configuration from `config._name_or_path`, updates modified keys (handling fallback keys like `torch_dtype` vs `dtype` or `num_experts` vs `num_local_experts`), and performs atomic writes with deterministic sorting and indentation [tests/llmcompressor/transformers/compression/test_resave_config.py:65-88]().

**Sources:**
- `resave_config` reference: [tests/llmcompressor/transformers/compression/test_resave_config.py:6-9]()
- Config patching tests: [tests/llmcompressor/transformers/compression/test_resave_config.py:51-200]()

---

## Run-Compressed & Decompression Paths

Models saved in `compressed-tensors` format can be executed directly by vLLM or loaded back into PyTorch via Hugging Face abstractions. 

### Loading and Decompression Data Flow

When loading a compressed model through `initialize_model_from_path`, the loader checks whether the checkpoint uses `compressed-tensors`. If detected, it wraps the configuration in `CompressedTensorsConfig(dequantize=True)` to dynamically decompress weights into full precision for further calibration or fine-tuning workflows [src/llmcompressor/entrypoints/utils.py:131-174]().

```mermaid
flowchart LR
    ModelPath["Model Path"] --> CheckCT{"is_model_ct_quantized_from_path()"}
    CheckCT -->|Yes| DequantCfg["CompressedTensorsConfig(dequantize=True)"]
    CheckCT -->|No| StandardLoad["Standard PreTrainedModel Load"]
    DequantCfg --> AutoLoad["AutoModelForCausalLM.from_pretrained()"]
    StandardLoad --> AutoLoad
    AutoLoad -->|Manual Decompression| ModelCompressorDequant["ModelCompressor().decompress_model(model)"]
```

Alternatively, models can be manually decompressed using `ModelCompressor().decompress_model()` to expand packed integer or float weights back into standard floating-point tensors for testing or verification [tests/llmcompressor/transformers/compression/test_decompress.py:36-43](). Tests such as `test_decompressed_linear_uncompressed_linear` validate that generations from decompressed models match uncompressed baselines identically [tests/llmcompressor/transformers/compression/test_run_compressed.py:51-85]().

**Sources:**
- `initialize_model_from_path` implementation: [src/llmcompressor/entrypoints/utils.py:131-174]()
- Decompression tests: [tests/llmcompressor/transformers/compression/test_decompress.py:12-50]()
- Run-compressed tests: [tests/llmcompressor/transformers/compression/test_run_compressed.py:51-85]()

---

# Page: HIGGS Mixed-Precision & QAD

# HIGGS Mixed-Precision & QAD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/qad/README.md](examples/qad/README.md)
- [examples/qad/llama3_example.py](examples/qad/llama3_example.py)
- [examples/qad/modelopt_mix.py](examples/qad/modelopt_mix.py)
- [examples/quantization_higgs/higgs_nvfp4a16_fp8_model_free.py](examples/quantization_higgs/higgs_nvfp4a16_fp8_model_free.py)
- [examples/quantization_higgs/higgs_w4a16_fp8_oneshot.py](examples/quantization_higgs/higgs_w4a16_fp8_oneshot.py)
- [src/llmcompressor/entrypoints/higgs/README.md](src/llmcompressor/entrypoints/higgs/README.md)
- [src/llmcompressor/entrypoints/higgs/__init__.py](src/llmcompressor/entrypoints/higgs/__init__.py)
- [src/llmcompressor/entrypoints/higgs/base.py](src/llmcompressor/entrypoints/higgs/base.py)
- [src/llmcompressor/entrypoints/higgs/ilp_solver.py](src/llmcompressor/entrypoints/higgs/ilp_solver.py)
- [src/llmcompressor/entrypoints/higgs/utils.py](src/llmcompressor/entrypoints/higgs/utils.py)
- [src/llmcompressor/modifiers/qad/__init__.py](src/llmcompressor/modifiers/qad/__init__.py)
- [src/llmcompressor/modifiers/qad/base.py](src/llmcompressor/modifiers/qad/base.py)
- [tests/examples/test_qad_data.py](tests/examples/test_qad_data.py)
- [tests/llmcompressor/entrypoints/higgs/conftest.py](tests/llmcompressor/entrypoints/higgs/conftest.py)
- [tests/llmcompressor/entrypoints/higgs/test_ilp_solver.py](tests/llmcompressor/entrypoints/higgs/test_ilp_solver.py)
- [tests/llmcompressor/entrypoints/higgs/test_integration.py](tests/llmcompressor/entrypoints/higgs/test_integration.py)
- [tests/llmcompressor/modifiers/qad/__init__.py](tests/llmcompressor/modifiers/qad/__init__.py)
- [tests/llmcompressor/modifiers/qad/test_precision.py](tests/llmcompressor/modifiers/qad/test_precision.py)
- [tests/llmcompressor/modifiers/qad/test_reobserve.py](tests/llmcompressor/modifiers/qad/test_reobserve.py)

</details>



This document details the technical implementation, data flow, and usage of the **HIGGS** mixed-precision entrypoint (combining layer MSE sensitivity collection with an Integer Linear Programming bitwidth solver) and the **QADModifier** (block-wise quantization-aware distillation). Both mechanisms enable fine-grained, high-accuracy model compression within `llm-compressor`.

---

## 1. HIGGS Architecture & Sensitivity Collection

The HIGGS entrypoint automates mixed-precision quantization by evaluating the Mean Squared Error (MSE) sensitivity of individual layers across multiple candidate quantization schemes (e.g., W4A16, W8A8, or unquantized) and solving a constrained optimization problem via Integer Linear Programming (ILP).

### Layer MSE Collection and Fused Layers
The sensitivity collection process is driven by `HiggsMSECollectorConverter` (`[src/llmcompressor/entrypoints/higgs/base.py]()`), which inspects model shards, validates tensor shapes, and computes error metrics. For layers sharing global scales (such as NVFP4 paired linear projections), `compute_fused_layer_mse` (`[src/llmcompressor/entrypoints/higgs/utils.py:52-96]()`) initializes temporary meta-device modules, registers weight observers, applies the `FusionHandler` framework, and calculates coupled quantization errors:

```mermaid
graph TD
    subg1["HiggsMSECollectorConverter"]
    subg2["compute_fused_layer_mse"]
    subg3["FusionHandler.fuse"]
    subg4["fake_quantize"]

    subg1 -->|"Validates tensors & shapes"| subg2
    subg2 -->|"Builds meta-modules"| subg3
    subg3 -->|"Applies global scale"| subg4
    subg4 -->|"Computes layer MSE"| subg1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: HIGGS Sensitivity Collection Data Flow.*

Sources: `[src/llmcompressor/entrypoints/higgs/base.py](), [src/llmcompressor/entrypoints/higgs/utils.py:52-96]()`

### Heuristic Importance Alphas
To weight the relative importance of different layers during ILP optimization, HIGGS computes heuristic importance alphas using `compute_heuristic_alphas` (`[src/llmcompressor/entrypoints/higgs/utils.py:110-140]()`). The formula accounts for parameter count, depth in the model graph, and layer type (attention, embedding, or MLP):

$$\alpha = \ln(\text{size} + 1) \times (1 + \text{depth} \times 0.05) \times \text{type\_multiplier}$$

Sources: `[src/llmcompressor/entrypoints/higgs/utils.py:110-140]()`

---

## 2. Integer Linear Programming (ILP) Bitwidth Solver

Once the MSE sensitivity matrix and layer importance alphas are collected, `solve_ilp_mixed_precision` (`[src/llmcompressor/entrypoints/higgs/ilp_solver.py]()`) assigns an optimal quantization scheme to each layer. 

### Optimization Constraints
The solver operates under the following rules:
1. **Target Average Bitwidth**: Enforces a global budget limit across all parameterized layers.
2. **Fused Group Uniformity**: Guarantees that layers belonging to a fused group (e.g., `gate_proj` and `up_proj`) are assigned identical quantization schemes (`[tests/llmcompressor/entrypoints/higgs/test_ilp_solver.py:72-93]()`).
3. **Unquantized Budget Handling**: Supports `UNQUANTIZED_SCHEME` (`[src/llmcompressor/entrypoints/higgs/utils.py:39]()`), treating unquantized layers at 16-bit parameter cost against the bitwidth target.

Sources: `[src/llmcompressor/entrypoints/higgs/ilp_solver.py](), [src/llmcompressor/entrypoints/higgs/utils.py:39]()`

---

## 3. QADModifier: Block-Wise Quantization-Aware Distillation

`QADModifier` (`[src/llmcompressor/modifiers/qad/base.py:33-114]()`) refines quantized weights by reconstructing decoder blocks' unquantized outputs without loading a separate teacher model. It operates directly within the sequential pipeline immediately following a weight quantization modifier (such as RTN or GPTQ).

### Execution Flow & Caching
During calibration, execution hooks cache block inputs and the final block's unquantized outputs (`IntermediatesCache`). During training, subgraphs containing one or more consecutive decoder layers (`sequential_targets_per_subgraph`) execute a local distillation loop:

```mermaid
graph TD
    subq1["Calibration Phase"]
    subq2["IntermediatesCache"]
    subq3["QADModifier._train_epoch"]
    subq4["_reobserve_weights"]
    subq5["Validation & Best Weight Restoration"]

    subq1 -->|"Caches inputs & teacher outputs"| subq2
    subq2 -->|"Splits train/val batches"| subq3
    subq3 -->|"Updates fake-quantized weights"| subq4
    subq4 -->|"Re-observes qparams per epoch"| subq5
    subq5 -->|"Restores lowest MSE state"| subq1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: QADModifier Training and Re-observation Lifecycle.*

### Error Propagation
- **`propagate_error=True`** (Default): Each subgraph trains on the quantized outputs of preceding subgraphs, ensuring the module receives realistic inputs matching inference conditions (`[src/llmcompressor/modifiers/qad/base.py:54-56]()`).
- **`propagate_error=False`**: Subgraphs train on original model activations, performing standard block-wise reconstruction (`[src/llmcompressor/modifiers/qad/base.py:56-58]()`).

Sources: `[src/llmcompressor/modifiers/qad/base.py:33-114]()`

---

## 4. Examples & ModelOpt Data Integration

The codebase provides end-to-end examples for block-wise QAD and mixed-precision pipelines.

### ModelOpt Seven-Source Blend (`modelopt_qad_mix`)
`examples/qad/modelopt_mix.py` implements a data loader mirroring NVIDIA Model Optimizer's QAT/QAD mixture (`[examples/qad/modelopt_mix.py:30-75]()`). It allocates exact sample counts across datasets (`modelopt_qad_sample_counts`), normalizes conversation structures (`_normalize_messages`), and streams pinned Parquet or JSON splits safely (`[examples/qad/modelopt_mix.py:78-137]()`).

```python
from llmcompressor import oneshot
from llmcompressor.modifiers.gptq import GPTQModifier
from llmcompressor.modifiers.qad import QADModifier

oneshot(
    model=model,
    dataset=dataset,
    recipe=[
        GPTQModifier(targets="Linear", scheme="NVFP4A16", ignore=["lm_head"]),
        QADModifier(num_epochs=3, lr=2e-6, gradient_accumulation_steps=4),
    ],
    pipeline="sequential",
    sequential_targets=["LlamaDecoderLayer"],
    sequential_targets_per_subgraph=1,
    propagate_error=True,
)
```
*(Reference: `[examples/qad/README.md:14-44]()`)*

Sources: `[examples/qad/README.md](), [examples/qad/modelopt_mix.py:30-137](), [examples/qad/llama3_example.py]()`

---

# Page: Compression Workflows

# Compression Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq/faq.md](docs/faq/faq.md)
- [docs/guides/big_models_and_distributed/DDP_AWQ.png](docs/guides/big_models_and_distributed/DDP_AWQ.png)
- [docs/guides/big_models_and_distributed/DDP_Autoround.png](docs/guides/big_models_and_distributed/DDP_Autoround.png)
- [docs/guides/big_models_and_distributed/DDP_GPTQ.png](docs/guides/big_models_and_distributed/DDP_GPTQ.png)
- [docs/guides/entrypoints/index.md](docs/guides/entrypoints/index.md)
- [docs/guides/entrypoints/oneshot.md](docs/guides/entrypoints/oneshot.md)
- [docs/steps/choosing-algo.md](docs/steps/choosing-algo.md)
- [examples/reap_expert_pruning/README.md](examples/reap_expert_pruning/README.md)
- [examples/reap_expert_pruning/qwen3_example.py](examples/reap_expert_pruning/qwen3_example.py)
- [examples/reap_expert_pruning/qwen3_prune_from_report.py](examples/reap_expert_pruning/qwen3_prune_from_report.py)
- [src/llmcompressor/__init__.py](src/llmcompressor/__init__.py)
- [src/llmcompressor/entrypoints/README.md](src/llmcompressor/entrypoints/README.md)
- [src/llmcompressor/entrypoints/__init__.py](src/llmcompressor/entrypoints/__init__.py)
- [src/llmcompressor/entrypoints/converter/__init__.py](src/llmcompressor/entrypoints/converter/__init__.py)
- [src/llmcompressor/entrypoints/converter/expert_pruner.py](src/llmcompressor/entrypoints/converter/expert_pruner.py)
- [tests/llmcompressor/entrypoints/converter/__init__.py](tests/llmcompressor/entrypoints/converter/__init__.py)
- [tests/llmcompressor/entrypoints/converter/test_expert_pruner.py](tests/llmcompressor/entrypoints/converter/test_expert_pruner.py)

</details>



Compression workflows define how quantization, sparsification, and transform techniques are applied to large language models. `llm-compressor` provides distinct entry points depending on whether calibration data and model definitions (`transformers.PreTrainedModel`) are available, or whether checkpoint-space conversion and multi-stage recipe composition are required [docs/guides/entrypoints/index.md:3-15]().

For comprehensive details on each workflow type, refer to the child pages:
- **[One-shot Compression](#5.1)** — Detailed guide on the `oneshot()` API [src/llmcompressor/entrypoints/oneshot.py:10-10](), dataset preparation [src/llmcompressor/args/dataset_arguments.py:97-160](), recipe specification, and output handling.
- **[Model-Free PTQ & Checkpoint Conversion](#5.2)** — Documenting `model_free_ptq()` [src/llmcompressor/entrypoints/__init__.py:11-11](), `ModelFreePtqConverter`, safetensors weight maps, and format converters (`convert_checkpoint`) [src/llmcompressor/entrypoints/converter/expert_pruner.py:42-47]().
- **[Multi-Stage & Non-Uniform Recipes](#5.3)** — Applying sequential or independent modifiers, heterogeneous quantization schemes (e.g. GPTQ for attention, AWQ for MLP), and recipe composition [docs/steps/choosing-algo.md:93-110]().

## Overview of Workflow Entry Points

The library routes compression tasks through specialized execution entry points [src/llmcompressor/entrypoints/__init__.py:10-12]() that manage session lifecycles and backend processing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["CalibrationPostTrainingQuantization"]
        B["DataFreeQuantization"]
        C["CheckpointFormatConversion"]
    end

    subgraph "CodeEntitySpace"
        D["oneshot()"]
        E["model_free_ptq()"]
        F["convert_checkpoint()"]
    end

    A --> D
    B --> E
    C --> F

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [src/llmcompressor/entrypoints/__init__.py:10-12](), [src/llmcompressor/entrypoints/oneshot.py:10-10](), [docs/guides/entrypoints/index.md:3-15]()

## 5.1 One-shot Compression

The `oneshot()` function is the primary post-training quantization (PTQ) and sparsification entry point when algorithms require calibration data (such as GPTQ, AWQ, SmoothQuant, or REAP) [docs/guides/entrypoints/oneshot.md:3-9](). It loads models via Hugging Face `transformers`, initializes a global `CompressionSession`, runs calibration forward passes through a selected pipeline, and saves compressed weights [docs/guides/entrypoints/oneshot.md:3-49]().

For parameters, dataset preparation, recipe specification, and when to choose `oneshot` over `model_free_ptq`, see [One-shot Compression](#5.1).

Sources: [docs/guides/entrypoints/oneshot.md:3-49](), [src/llmcompressor/entrypoints/oneshot.py:10-10]()

## 5.2 Model-Free PTQ & Checkpoint Conversion

When models exceed available VRAM or when working with data-free quantization schemes (such as dynamic FP8, block quantization, or NVFP4), `model_free_ptq()` operates directly on `safetensors` weight shards without loading the full model through `transformers` [docs/guides/entrypoints/index.md:22-26](). Additionally, `convert_checkpoint` utilities (including `ExpertPruner`) convert checkpoints between formats like AutoAWQ, ModelOpt NVFP4, and compressed-tensors [docs/guides/entrypoints/index.md:28-32](), [src/llmcompressor/entrypoints/converter/expert_pruner.py:46-65]().

For details on `ModelFreePtqConverter`, microscale/fused-group handling, and safetensors weight maps, see [Model-Free PTQ & Checkpoint Conversion](#5.2).

Sources: [docs/guides/entrypoints/index.md:22-32](), [src/llmcompressor/entrypoints/converter/expert_pruner.py:46-65]()

## 5.3 Multi-Stage & Non-Uniform Recipes

Complex compression requirements often demand sequential application of multiple modifiers or heterogeneous quantization schemes across different model components (e.g., applying GPTQ to attention layers while using AWQ or lower-bit precision for MLPs, or combining NVFP4 with FP8) [docs/steps/choosing-algo.md:93-110](). Recipe composition allows defining multi-stage pipelines that execute these transformations orderly.

For detailed examples on sequential modifier chaining, heterogeneous quantization, and recipe composition, see [Multi-Stage & Non-Uniform Recipes](#5.3).

```mermaid
graph TD
    subgraph "RecipeComposition"
        G["RecipeDefinition"] --> H["QuantizationModifier"]
        G --> I["REAPPruningModifier"]
        H --> J["SequentialPipeline"]
        I --> K["ExpertPruner"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [docs/steps/choosing-algo.md:93-110](), [src/llmcompressor/entrypoints/converter/expert_pruner.py:46-65]()

---

# Page: One-shot Compression

# One-shot Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/entrypoints/oneshot.md](docs/guides/entrypoints/oneshot.md)
- [examples/reap_expert_pruning/README.md](examples/reap_expert_pruning/README.md)
- [examples/reap_expert_pruning/qwen3_example.py](examples/reap_expert_pruning/qwen3_example.py)
- [examples/reap_expert_pruning/qwen3_prune_from_report.py](examples/reap_expert_pruning/qwen3_prune_from_report.py)
- [src/llmcompressor/args/__init__.py](src/llmcompressor/args/__init__.py)
- [src/llmcompressor/args/dataset_arguments.py](src/llmcompressor/args/dataset_arguments.py)
- [src/llmcompressor/args/model_arguments.py](src/llmcompressor/args/model_arguments.py)
- [src/llmcompressor/args/recipe_arguments.py](src/llmcompressor/args/recipe_arguments.py)
- [src/llmcompressor/args/utils.py](src/llmcompressor/args/utils.py)
- [src/llmcompressor/core/state.py](src/llmcompressor/core/state.py)
- [src/llmcompressor/datasets/__init__.py](src/llmcompressor/datasets/__init__.py)
- [src/llmcompressor/datasets/utils.py](src/llmcompressor/datasets/utils.py)
- [src/llmcompressor/entrypoints/converter/__init__.py](src/llmcompressor/entrypoints/converter/__init__.py)
- [src/llmcompressor/entrypoints/converter/expert_pruner.py](src/llmcompressor/entrypoints/converter/expert_pruner.py)
- [src/llmcompressor/entrypoints/oneshot.py](src/llmcompressor/entrypoints/oneshot.py)
- [src/llmcompressor/modeling/offset_norm.py](src/llmcompressor/modeling/offset_norm.py)
- [src/llmcompressor/modifiers/awq/__init__.py](src/llmcompressor/modifiers/awq/__init__.py)
- [src/llmcompressor/pipelines/cache.py](src/llmcompressor/pipelines/cache.py)
- [src/llmcompressor/pipelines/sequential/pipeline.py](src/llmcompressor/pipelines/sequential/pipeline.py)
- [src/llmcompressor/pytorch/model_load/helpers.py](src/llmcompressor/pytorch/model_load/helpers.py)
- [src/llmcompressor/recipe/metadata.py](src/llmcompressor/recipe/metadata.py)
- [src/llmcompressor/transformers/utils/helpers.py](src/llmcompressor/transformers/utils/helpers.py)
- [tests/llmcompressor/entrypoints/converter/__init__.py](tests/llmcompressor/entrypoints/converter/__init__.py)
- [tests/llmcompressor/entrypoints/converter/test_expert_pruner.py](tests/llmcompressor/entrypoints/converter/test_expert_pruner.py)
- [tests/llmcompressor/pipelines/test_cache.py](tests/llmcompressor/pipelines/test_cache.py)

</details>



## Purpose and Scope

This page provides a detailed technical guide on the **one-shot compression workflow**, implemented via the `Oneshot` class and `oneshot()` entrypoint [src/llmcompressor/entrypoints/oneshot.py:61-127](). It is the primary API for applying post-training quantization (PTQ), sparsity, and expert pruning to pre-trained large language models using calibration data without additional training [src/llmcompressor/entrypoints/oneshot.py:1-8].

This page covers:
- The `Oneshot` lifecycle and `oneshot()` API parameters [src/llmcompressor/entrypoints/oneshot.py:61-127]().
- Dataset preparation, tokenization, and `DatasetArguments` configuration [src/llmcompressor/args/dataset_arguments.py:117-197]().
- Calibration execution pipelines (such as `SequentialPipeline` and `IntermediatesCache`) [src/llmcompressor/pipelines/sequential/pipeline.py:80-111](), [src/llmcompressor/pipelines/cache.py:69-83]().
- Specialized calibration contexts (e.g., `norm_calibration_context` and `moe_calibration_context`) [src/llmcompressor/modeling/offset_norm.py:98-118](), [src/llmcompressor/entrypoints/oneshot.py:38-40]().
- Output handling, checkpoint serialization, and when to choose `oneshot` versus `model_free_ptq` [docs/guides/entrypoints/oneshot.md:1-14]().

Sources: [src/llmcompressor/entrypoints/oneshot.py:1-127](), [src/llmcompressor/args/dataset_arguments.py:117-197](), [src/llmcompressor/pipelines/sequential/pipeline.py:80-111](), [src/llmcompressor/pipelines/cache.py:69-83](), [src/llmcompressor/modeling/offset_norm.py:98-118](), [docs/guides/entrypoints/oneshot.md:1-14]()

---

## Overview of the Oneshot Architecture

One-shot compression coordinates model initialization, calibration data preparation, recipe-driven modifier application, and compressed checkpoint serialization [src/llmcompressor/entrypoints/oneshot.py:61-127](). 

### System Architecture to Code Entity Mapping

```mermaid
graph TB
    UserCall["User Entrypoint<br/>oneshot()"] --> OneshotClass["Oneshot<br/>[src/llmcompressor/entrypoints/oneshot.py:61]"]
    OneshotClass --> ParseArgs["parse_args()<br/>[src/llmcompressor/args/utils.py]"]
    OneshotClass --> GetDataloader["get_calibration_dataloader()<br/>[src/llmcompressor/datasets/utils.py:125]"]
    OneshotClass --> ActiveSession["active_session()<br/>[src/llmcompressor/core/session_functions.py]"]
    
    GetDataloader --> TextDataset["TextGenerationDataset<br/>[src/llmcompressor/transformers/data]"]
    GetDataloader --> FormatData["format_calibration_data()<br/>[src/llmcompressor/datasets/utils.py:158]"]
    
    ActiveSession --> NormContext["norm_calibration_context()<br/>[src/llmcompressor/modeling/offset_norm.py:98]"]
    ActiveSession --> MoeContext["moe_calibration_context<br/>[src/llmcompressor/modeling/moe/context.py]"]
    ActiveSession --> Pipeline["CalibrationPipeline<br/>[src/llmcompressor/pipelines/registry.py]"]
    
    Pipeline --> SeqPipeline["SequentialPipeline<br/>[src/llmcompressor/pipelines/sequential/pipeline.py:80]"]
    SeqPipeline --> IntermediatesCache["IntermediatesCache<br/>[src/llmcompressor/pipelines/cache.py:69]"]
```

Sources: [src/llmcompressor/entrypoints/oneshot.py:34-48](), [src/llmcompressor/args/dataset_arguments.py:117-197](), [src/llmcompressor/pipelines/sequential/pipeline.py:80-111](), [src/llmcompressor/pipelines/cache.py:69-83](), [src/llmcompressor/modeling/offset_norm.py:98-118]()

---

## The Oneshot Class and API Parameters

The `Oneshot` class manages the end-to-end lifecycle of calibration and weight optimization [src/llmcompressor/entrypoints/oneshot.py:61-127](). Instantiating `Oneshot` parses configuration arguments, initializes the model and tokenizer/processor, and prepares session states [src/llmcompressor/entrypoints/oneshot.py:129-150]().

### Lifecycle Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant OS as "Oneshot [src/llmcompressor/entrypoints/oneshot.py:61]"
    participant Sess as "CompressionSession [src/llmcompressor/core/session.py]"
    participant Pipe as "SequentialPipeline [src/llmcompressor/pipelines/sequential/pipeline.py:80]"
    participant Save as "post_process [src/llmcompressor/entrypoints/utils.py]"

    User->>OS: __init__(**kwargs) & __call__()
    OS->>Sess: reset_session() & initialize(model, recipe)
    OS->>Pipe: CalibrationPipeline.from_modifiers()
    Pipe->>Sess: LifecycleCallbacks.calibration_start()
    Note over Pipe,Sess: Forward passes & modifier hooks execute
    Pipe->>Sess: LifecycleCallbacks.calibration_end()
    OS->>Save: post_process() (Save compressed weights)
    Save->>User: Return compressed PreTrainedModel
```

### Parameter Categories

| Parameter Group | Key Arguments | Description |
|-----------------|---------------|-------------|
| **Model Arguments** | `model`, `tokenizer`, `processor`, `precision`, `save_compressed` | Controls base model loading, precision casting (`"float16"`, `"bfloat16"`, `"auto"`), and compressed-tensors checkpoint serialization [src/llmcompressor/args/model_arguments.py:14-80](). |
| **Dataset Arguments** | `dataset`, `dataset_path`, `num_calibration_samples`, `batch_size`, `max_seq_length` | Configures calibration inputs, sampling counts, sequence truncation/padding, and dataloader collation [src/llmcompressor/args/dataset_arguments.py:117-197](). |
| **Recipe Arguments** | `recipe`, `recipe_args`, `stage` | Specifies YAML recipe paths, modifier lists, or runtime overrides [docs/guides/entrypoints/oneshot.md:66-73](). |
| **Pipeline Arguments** | `pipeline`, `sequential_targets`, `sequential_offload_device`, `quantization_aware_calibration` | Controls execution strategy (`"sequential"`, `"basic"`, `"independent"`), offload targets, and memory optimization [docs/guides/entrypoints/oneshot.md:100-110](). |

Sources: [src/llmcompressor/entrypoints/oneshot.py:61-127](), [src/llmcompressor/args/model_arguments.py:14-80](), [src/llmcompressor/args/dataset_arguments.py:117-197](), [docs/guides/entrypoints/oneshot.md:51-112]()

---

## Dataset Preparation and Calibration Dataloader

One-shot compression algorithms (such as GPTQ, AWQ, SmoothQuant, and REAP) rely on calibration data to evaluate activation scales and Hessian matrices. The dataset pipeline resolves raw data sources into a PyTorch `DataLoader` [src/llmcompressor/datasets/utils.py:125-155]().

### Dataset Loading and Formatting Flow

```mermaid
graph TB
    InputArgs["DatasetArguments<br/>[src/llmcompressor/args/dataset_arguments.py:117]"] --> GetProc["get_processed_dataset()<br/>[src/llmcompressor/datasets/utils.py:29]"]
    GetProc --> CheckTokenized{"Already Tokenized?"}
    CheckTokenized -- Yes --> ReturnDataset["Return Dataset"]
    CheckTokenized -- No --> LoadRegistry["TextGenerationDataset.load_from_registry()<br/>[src/llmcompressor/transformers/data]"]
    LoadRegistry --> Tokenize["Tokenize & Process"]
    Tokenize --> ReturnDataset
    
    ReturnDataset --> FormatData["format_calibration_data()<br/>[src/llmcompressor/datasets/utils.py:158]"]
    FormatData --> MakeSampler["_make_sampler()<br/>(LengthAwareSampler/RandomSampler)"]
    FormatData --> MakeCollate["_make_collate_fn()<br/>(truncation/padding)"]
    MakeSampler --> Dataloader["DataLoader<br/>Ready for calibration pipeline"]
    MakeCollate --> Dataloader
```

### Key Dataset Configuration Parameters
- `dataset`: Supports HuggingFace dataset names (`str`), pre-loaded `Dataset` / `DatasetDict` objects, or custom PyTorch `DataLoader` instances [src/llmcompressor/args/dataset_arguments.py:126-135]().
- `num_calibration_samples`: Number of samples extracted from the dataset split for calibration (defaults to `512`) [src/llmcompressor/args/dataset_arguments.py:172-175]().
- `max_seq_length`: Maximum token sequence length; sequences exceeding this limit are truncated [src/llmcompressor/args/dataset_arguments.py:142-150]().
- `data_collator`: Batch formation strategy. Accepts `"truncation"`, `"padding"`, or a custom callable [src/llmcompressor/args/dataset_arguments.py:85-94]().

Sources: [src/llmcompressor/args/dataset_arguments.py:117-197](), [src/llmcompressor/datasets/utils.py:29-180]()

---

## Calibration Pipelines and Execution

Calibration is executed via pluggable pipeline strategies registered under `CalibrationPipeline` [src/llmcompressor/pipelines/registry.py](). For large models, the `SequentialPipeline` processes the model layer-by-layer to maintain low memory overhead [src/llmcompressor/pipelines/sequential/pipeline.py:80-111]().

### Sequential Pipeline and Intermediates Cache

The `SequentialPipeline` partitions a model into subgraphs based on `sequential_targets` (typically decoder layer boundaries). Intermediate activation tensors are cached and offloaded to CPU memory between batches [src/llmcompressor/pipelines/sequential/pipeline.py:90-98]().

```mermaid
graph TB
    Start["Initialize SequentialPipeline<br/>[src/llmcompressor/pipelines/sequential/pipeline.py:80]"] --> Trace["trace_graph()<br/>Identify sequential subgraphs"]
    Trace --> Partition["partition_subgraphs()<br/>Build Subgraph objects"]
    Partition --> CacheInit["IntermediatesCache.from_dataloader()<br/>[src/llmcompressor/pipelines/cache.py:109]"]
    
    CacheInit --> SubgraphLoop["For each Subgraph"]
    SubgraphLoop --> FetchAct["Fetch & Onload Activations<br/>IntermediatesCache.fetch()"]
    FetchAct --> PassOne["Pass 1: Collect Calibration Stats / Hessian"]
    PassOne --> PassTwo["Pass 2: Quantize & Propagate Activations"]
    PassTwo --> UpdateCache["IntermediatesCache.update()<br/>Store subgraph output activations"]
    UpdateCache --> NextSubgraph{"More Subgraphs?"}
    NextSubgraph -- Yes --> SubgraphLoop
    NextSubgraph -- No --> Finish["Pipeline Complete"]
```

### Specialized Calibration Contexts
- **Norm Calibration Context (`norm_calibration_context`)**: Models utilizing offset normalization patterns (such as Gemma or Qwen3Next where scaling computes `output * (1 + weight)`) are temporarily converted to standard `output * weight` semantics during calibration so that smoothing modifiers (AWQ, SmoothQuant, SpinQuant) operate correctly [src/llmcompressor/modeling/offset_norm.py:1-118]().
- **MoE Calibration Context (`moe_calibration_context`)**: Ensures all mixture-of-experts routes receive sufficient token counts during calibration when `moe_calibrate_all_experts=True` [src/llmcompressor/args/dataset_arguments.py:194-202]().

Sources: [src/llmcompressor/pipelines/sequential/pipeline.py:80-175](), [src/llmcompressor/pipelines/cache.py:69-140](), [src/llmcompressor/modeling/offset_norm.py:1-118]()

---

## Output Handling and Post-Processing

Once modifiers finalize their calibration steps, `post_process()` executes the post-processing phase [src/llmcompressor/entrypoints/utils.py:99-132]().

- **Compressed Checkpoints**: Weights are serialized in the `compressed-tensors` SafeTensors format [docs/guides/entrypoints/oneshot.md:47-50]().
- **Embedding Re-Tying**: Input and output embedding layers that share weight tensors are re-tied if required by configuration [src/llmcompressor/args/model_arguments.py:52-60]().
- **Recipe Serialization**: The active compression recipe (`recipe.yaml`) is saved alongside the model checkpoint to preserve reproducibility [src/llmcompressor/transformers/utils/helpers.py:28-76]().

Sources: [src/llmcompressor/entrypoints/utils.py:99-132](), [src/llmcompressor/transformers/utils/helpers.py:28-76](), [docs/guides/entrypoints/oneshot.md:32-50]()

---

## Choosing Oneshot vs Model-Free PTQ

| Feature / Consideration | `oneshot()` | `model_free_ptq` |
|-------------------------|-------------|------------------|
| **Memory Model** | Loads model into memory during preprocessing [src/llmcompressor/entrypoints/utils.py:41-97](). | Designed for massive models requiring disk offloading or distributed partitioning. |
| **Primary Use Case** | Standard post-training compression for models that fit within local or multi-GPU memory. | Model-free checkpoint conversion or quantization without full activation caching. |
| **Calibration Support** | Fully supports calibration-based algorithms (GPTQ, AWQ, SmoothQuant, REAP) [docs/guides/entrypoints/oneshot.md:7-10](). | Bypasses data calibration pipelines or handles direct checkpoint mapping. |
| **Pipeline Strategy** | Uses `CalibrationPipeline` variants (`sequential`, `basic`, `independent`) [docs/guides/entrypoints/oneshot.md:100-104](). | Operates directly on model weight files or uncalibrated structures. |

Sources: [src/llmcompressor/entrypoints/oneshot.py:61-127](), [docs/guides/entrypoints/oneshot.md:1-14]()

---

# Page: Model-Free PTQ & Checkpoint Conversion

# Model-Free PTQ & Checkpoint Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/README.md](examples/model_free_ptq/README.md)
- [examples/model_free_ptq/deepseek_r1_nvfp4_fp8_block.py](examples/model_free_ptq/deepseek_r1_nvfp4_fp8_block.py)
- [examples/model_free_ptq/kimi_k26_fp8_block.py](examples/model_free_ptq/kimi_k26_fp8_block.py)
- [examples/model_free_ptq/kimi_k2_thinking_fp8_block.py](examples/model_free_ptq/kimi_k2_thinking_fp8_block.py)
- [examples/model_free_ptq/kimi_k2_thinking_nvfp4a16.py](examples/model_free_ptq/kimi_k2_thinking_nvfp4a16.py)
- [examples/model_free_ptq/qwen3.5_int8.py](examples/model_free_ptq/qwen3.5_int8.py)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [experimental/model_free_ptq/glm_52_mixed.py](experimental/model_free_ptq/glm_52_mixed.py)
- [src/llmcompressor/entrypoints/model_free/__init__.py](src/llmcompressor/entrypoints/model_free/__init__.py)
- [src/llmcompressor/entrypoints/model_free/converter.py](src/llmcompressor/entrypoints/model_free/converter.py)
- [src/llmcompressor/entrypoints/model_free/helpers.py](src/llmcompressor/entrypoints/model_free/helpers.py)
- [src/llmcompressor/entrypoints/model_free/microscale.py](src/llmcompressor/entrypoints/model_free/microscale.py)
- [src/llmcompressor/entrypoints/model_free/reindex_fused_weights.py](src/llmcompressor/entrypoints/model_free/reindex_fused_weights.py)
- [src/llmcompressor/entrypoints/model_free/validate.py](src/llmcompressor/entrypoints/model_free/validate.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)
- [tests/llmcompressor/entrypoints/__init__.py](tests/llmcompressor/entrypoints/__init__.py)
- [tests/llmcompressor/entrypoints/model_free/__init__.py](tests/llmcompressor/entrypoints/model_free/__init__.py)
- [tests/llmcompressor/entrypoints/model_free/test_convert_checkpoint.py](tests/llmcompressor/entrypoints/model_free/test_convert_checkpoint.py)
- [tests/llmcompressor/entrypoints/model_free/test_model_free_ptq.py](tests/llmcompressor/entrypoints/model_free/test_model_free_ptq.py)
- [tests/llmcompressor/entrypoints/model_free/test_model_free_validation.py](tests/llmcompressor/entrypoints/model_free/test_model_free_validation.py)
- [tests/llmcompressor/entrypoints/model_free/test_reindexing_elimination.py](tests/llmcompressor/entrypoints/model_free/test_reindexing_elimination.py)
- [tests/llmcompressor/entrypoints/model_free/test_split_fused_moe_experts.py](tests/llmcompressor/entrypoints/model_free/test_split_fused_moe_experts.py)

</details>



This document details the architecture and implementation of `model_free_ptq`, the `ModelFreePtqConverter`, microscale and fused-group handling, safetensors weight maps, and checkpoint conversion workflows in `llm-compressor`.

## 1. Overview & Scope

The `model_free_ptq` entrypoint provides a lightweight post-training quantization workflow designed for **data-free quantization schemes** (such as `FP8_BLOCK`, `FP8_DYNAMIC`, `NVFP4A16`, `MXFP4`, and `MXFP8`) [docs/guides/entrypoints/model-free-ptq.md:1-9](). Unlike the `oneshot()` pipeline [src/llmcompressor/entrypoints/oneshot.py](), which loads the full model into a PyTorch `nn.Module` and passes calibration data through activation observers, `model_free_ptq` operates directly on raw `.safetensors` checkpoint files [docs/guides/entrypoints/model-free-ptq.md:83-84]().

Key characteristics and benefits include:
* **No Transformers Dependency**: Does not require a Hugging Face model definition or `transformers` model class [docs/guides/entrypoints/model-free-ptq.md:3-4]().
* **Shard-Parallel Execution**: Processes safetensors shards independently across multi-GPU or multi-worker threads [docs/guides/entrypoints/model-free-ptq.md:83-94]().
* **Microscale Fusion**: Correctly calculates global scales across fused weight sets (e.g., `q_proj`/`k_proj`/`v_proj` or `gate_up_proj`) using inverse weight maps without requiring whole-model reindexing preprocessing steps [src/llmcompressor/entrypoints/model_free/__init__.py:41-45](), [tests/llmcompressor/entrypoints/model_free/test_reindexing_elimination.py:1-4]().
* **Converter Chaining**: Supports flexible converter pipelines (e.g., applying an FP8 dequantizer followed by `SpinQuantConverter` and `ModelFreePtqConverter`) [src/llmcompressor/entrypoints/model_free/__init__.py:65-70]().

Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:26-70](), [docs/guides/entrypoints/model-free-ptq.md:1-14]()

---

## 2. The `model_free_ptq` Entrypoint

The main entrypoint function `model_free_ptq` orchestrates validation, weight mapping, converter construction, and checkpoint transformation [src/llmcompressor/entrypoints/model_free/__init__.py:26-91]().

Title: "Model-Free PTQ Execution Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelStub["Model Stub or Local Shards"]
        SchemeOrConfig["Quantization Scheme / Config"]
    end

    subgraph "Code Entity Space"
        GetFiles["get_checkpoint_files()"]
        Validate["validate_config() & validate_safetensors_index()"]
        GetMap["get_weight_map()"]
        Converter["ModelFreePtqConverter"]
        RunConvert["convert_checkpoint()"]
    end

    ModelStub -->|"input path"| GetFiles
    SchemeOrConfig -->|"quant args"| Validate
    GetFiles -->|"shard paths"| GetMap
    GetMap -->|"tensor names"| Converter
    Converter -->|"chained converters"| RunConvert
    GetFiles -->|"file list"| RunConvert
```
Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:71-91]()

### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model_stub` | `str \| os.PathLike` | Hugging Face model Hub ID or path to local safetensors directory [src/llmcompressor/entrypoints/model_free/__init__.py:27](). |
| `save_directory` | `str \| os.PathLike` | Target output directory for quantized weights [src/llmcompressor/entrypoints/model_free/__init__.py:28](). |
| `scheme` | `QuantizationScheme \| str \| None` | Single weight quantization scheme or preset name (mutually exclusive with `config`) [src/llmcompressor/entrypoints/model_free/__init__.py:29-50](). |
| `config` | `QuantizationConfig \| None` | Quantization config containing multiple groups and optional KV cache settings (mutually exclusive with `scheme`) [src/llmcompressor/entrypoints/model_free/__init__.py:30-52](). |
| `ignore` | `Iterable[str]` | Modules to ignore. Modules ending with `"norm"` are ignored automatically [src/llmcompressor/entrypoints/model_free/__init__.py:31-54](). |
| `max_workers` | `int \| Literal["auto"]` | Maximum worker threads for shard processing [src/llmcompressor/entrypoints/model_free/__init__.py:32](). |
| `device` | `Optional[str \| torch.device \| list]` | Target device(s) for quantization; lists enable dynamic multi-GPU shard assignment [src/llmcompressor/entrypoints/model_free/__init__.py:33-64](). |
| `converter` | `Converter \| list[Converter] \| tuple[Converter, ...] \| None` | Optional preceding converter(s) to apply before running model-free PTQ [src/llmcompressor/entrypoints/model_free/__init__.py:34-70](). |

Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:26-70](), [docs/guides/entrypoints/model-free-ptq.md:96-108]()

---

## 3. `ModelFreePtqConverter` & Protocol Integration

The `ModelFreePtqConverter` class implements the `compressed-tensors` `Converter` protocol, allowing it to integrate directly into checkpoint conversion utilities [src/llmcompressor/entrypoints/model_free/converter.py:57-64]().

### Core Methods

*   `__init__(config, weight_names)`: Stores the quantization configuration and builds a mapping of primary weight names to their fused partner sets when `weight_names` is provided [src/llmcompressor/entrypoints/model_free/converter.py:66-88]().
*   `get_dependencies(weight_name)`: Returns dependent tensor names (e.g., fused attention or MLP projections) that must be loaded together to compute shared microscale global scales [src/llmcompressor/entrypoints/model_free/converter.py:89-108]().
*   `process(tensors)`: Splits fused MoE experts, checks whether microscale or standard processing applies, calibrates weights, and compresses them [src/llmcompressor/entrypoints/model_free/converter.py:109-115]().
*   `validate(tensors)`: Runs meta-device validation, initializing quantized linear modules and compressing them without calibration to verify shape compatibility and output state-dict layouts [src/llmcompressor/entrypoints/model_free/converter.py:116-143]().
*   `update_config(config)`: Merges or builds the final `QuantizationConfig` with `QuantizationStatus.COMPRESSED` [src/llmcompressor/entrypoints/model_free/converter.py:145-172]().

Sources: [src/llmcompressor/entrypoints/model_free/converter.py:57-172]()

---

## 4. Microscale & Fused-Group Handling

Microscale quantization schemes (such as `NVFP4` and `MXFP4`) employ the `tensor_group` strategy where multiple weight tensors share global scaling factors [docs/guides/entrypoints/model-free-ptq.md:132-138](). 

### Fused Weight Resolution

Because related projections (such as query, key, and value matrices, or gate and up projections) are often fused or require joint scaling statistics, `ModelFreePtqConverter` relies on `get_fused_names` [src/llmcompressor/entrypoints/model_free/microscale.py:31-72]() and `FUSED_MODULE_NAMES_BY_LEAF` [src/llmcompressor/observers/fused_mappings.py]() to identify sibling tensors within the same parent module [src/llmcompressor/entrypoints/model_free/converter.py:83-88]().

```python
from llmcompressor.entrypoints.model_free import model_free_ptq
from compressed_tensors.quantization import preset_name_to_scheme

nvfp4_scheme = preset_name_to_scheme("NVFP4A16", targets=["Linear"])
nvfp4_scheme.weights.observer = "nvfp4_expanded_mse"

model_free_ptq(
    model_stub="meta-llama/Meta-Llama-3-8B-Instruct",
    save_directory="Meta-Llama-3-8B-Instruct-NVFP4A16",
    scheme=nvfp4_scheme,
    ignore=["lm_head"],
    device="cuda:0",
)
```
Sources: [docs/guides/entrypoints/model-free-ptq.md:140-159]()

---

## 5. Safetensors Weight Maps & Distributed Shard Scheduling

When dealing with sharded checkpoints, `model_free_ptq` utilizes `compressed_tensors` utilities to map tensors across file shards [src/llmcompressor/entrypoints/model_free/__init__.py:71-76]().

### Inverse Weight Maps & Elimination of Pre-Reindexing

Rather than executing a separate preprocessing reindexing pass over entire checkpoints, `build_inverse_weight_maps` builds an inverse mapping [tests/llmcompressor/entrypoints/model_free/test_reindexing_elimination.py:1-8](). Each shard worker receives a precomputed instruction set specifying exactly which primary and partner tensors to load from which specific files [src/llmcompressor/entrypoints/model_free/__init__.py:41-45](). This enables true partial reads with zero redundant tensor loading across shards [src/llmcompressor/entrypoints/model_free/__init__.py:41-45]().

Title: "Inverse Weight Map and Shard Processing Architecture"
```mermaid
graph TD
    subgraph "Safetensors Checkpoint Files"
        Shard1["shard-00001.safetensors"]
        Shard2["shard-00002.safetensors"]
    end

    subgraph "Code Entity Space"
        Index["get_checkpoint_files() & get_weight_map()"]
        InvMap["build_inverse_weight_maps()"]
        Converter["ModelFreePtqConverter.get_dependencies()"]
        Process["convert_file()"]
    end

    Shard1 --> Index
    Shard2 --> Index
    Index --> InvMap
    InvMap -->|"informs"| Converter
    Converter -->|"fused group resolution"| Process
    Shard1 --> Process
    Shard2 --> Process
```
Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:71-91](), [tests/llmcompressor/entrypoints/model_free/test_reindexing_elimination.py:1-68]()

---

## 6. Checkpoint Converters & Chaining

The `converter` parameter in `model_free_ptq` accepts a single converter, a list, or a tuple of `Converter` instances [src/llmcompressor/entrypoints/model_free/__init__.py:34-69](). These converters execute sequentially in the specified order, with `ModelFreePtqConverter` appended as the final step [src/llmcompressor/entrypoints/model_free/__init__.py:77-83]().

This chaining mechanism supports advanced workflows such as:
1. Dequantizing an FP8 checkpoint or converting ModelOpt-format checkpoints [docs/guides/entrypoints/model-free-ptq.md:107]().
2. Applying offline Hadamard rotations via `SpinQuantConverter` [src/llmcompressor/entrypoints/model_free/__init__.py:14-17]().
3. Finalizing model-free PTQ compression via `ModelFreePtqConverter` [src/llmcompressor/entrypoints/model_free/__init__.py:83]().

Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:34-84](), [docs/guides/entrypoints/model-free-ptq.md:107]()

---

# Page: Multi-Stage & Non-Uniform Recipes

# Multi-Stage & Non-Uniform Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/awq/fp8_block_llama_example.py](examples/awq/fp8_block_llama_example.py)
- [examples/awq/fp8_dynamic_llama_example.py](examples/awq/fp8_dynamic_llama_example.py)
- [examples/awq/w4a8_fp8_llama_example.py](examples/awq/w4a8_fp8_llama_example.py)
- [examples/quantization_non_uniform/README.md](examples/quantization_non_uniform/README.md)
- [examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py](examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py)
- [examples/quantization_non_uniform/quantization_int4_int8.py](examples/quantization_non_uniform/quantization_int4_int8.py)
- [examples/quantization_non_uniform/quantization_multiple_modifiers.py](examples/quantization_non_uniform/quantization_multiple_modifiers.py)
- [examples/quantization_non_uniform/quantization_nvfp4_fp8.py](examples/quantization_non_uniform/quantization_nvfp4_fp8.py)
- [tests/llmcompressor/modifiers/calibration/test_frozen.py](tests/llmcompressor/modifiers/calibration/test_frozen.py)
- [tests/llmcompressor/observers/__init__.py](tests/llmcompressor/observers/__init__.py)
- [tests/llmcompressor/transformers/compression/recipes/smoothquant_gptq_w8a8.yaml](tests/llmcompressor/transformers/compression/recipes/smoothquant_gptq_w8a8.yaml)
- [tests/llmcompressor/transformers/compression/test_recipe_parsing.py](tests/llmcompressor/transformers/compression/test_recipe_parsing.py)

</details>



## Purpose and Scope

This page explains how to apply multiple compression modifiers to a model, either sequentially within a single calibration pass or independently with separate calibration passes per modifier. It covers recipe composition, pipeline execution strategies, and heterogeneous quantization patterns where different layers receive different compression schemes (e.g., GPTQ for attention, AWQ for MLP, mixed NVFP4+FP8 schemes).

For information about individual compression techniques, see [Compression Techniques](). For details on pipeline strategies themselves, see [Pipeline Processing Strategies](). For basic one-shot compression workflows, see [One-shot Compression]().

---

## Overview

Multi-stage compression allows you to apply multiple `Modifier` instances to a model in a single workflow. Common use cases include:

- **Heterogeneous Quantization**: Applying different quantization schemes or algorithms to different layer types (e.g., GPTQ for attention, AWQ/QuantizationModifier for MLPs). [examples/quantization_non_uniform/quantization_multiple_modifiers.py:33-51]()
- **Mixed Precision**: Using `config_groups` or multiple modifiers to assign higher precision to sensitive layers (like `down_proj`) while using lower precision for others. [examples/quantization_non_uniform/quantization_nvfp4_fp8.py:15-38](), [examples/quantization_non_uniform/quantization_int4_int8.py:19-45]()
- **Multiple Strategies**: Mixing quantization strategies, such as per-channel for attention and per-tensor for MLP. [examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py:18-52]()

The system provides execution modes managed via the `oneshot` entry point and the underlying pipeline strategies. [examples/quantization_non_uniform/quantization_multiple_modifiers.py:57-64]()

| Mode | Description | Calibration Passes |
|------|-------------|-------------------|
| `"sequential"` | All modifiers run in a single pipeline with shared calibration data. [examples/quantization_non_uniform/quantization_multiple_modifiers.py:63-63]() | 1 |
| `"independent"` | Each modifier runs in its own pipeline with separate calibration when invoked with `--independent`. [examples/quantization_non_uniform/quantization_multiple_modifiers.py:16-20]() | N (one per modifier) |

Sources: [examples/quantization_non_uniform/quantization_multiple_modifiers.py:13-21](), [examples/quantization_non_uniform/README.md:13-20]()

---

## Recipe Composition & Parsing

### Defining Multiple Modifiers in Python

Recipes with multiple modifiers can be specified as a Python list passed to the `recipe` parameter of `oneshot()`. The `Recipe` class uses `from_modifiers` to wrap these into a default stage, ensuring all elements are valid `Modifier` instances. [src/llmcompressor/recipe/recipe.py:45-85]()

Python modifier objects can mix different algorithms such as `GPTQModifier`, `AWQModifier`, and `QuantizationModifier` into a unified list. [examples/quantization_non_uniform/quantization_multiple_modifiers.py:33-51]()

Sources: [src/llmcompressor/recipe/recipe.py:45-85](), [examples/quantization_non_uniform/quantization_multiple_modifiers.py:33-51]()

### YAML Recipe Format and Variants

Multi-stage recipes can also be defined in YAML strings or files. The `Recipe.create_instance` method handles parsing these into `Modifier` objects by looking for keys ending in `_stage` and `_modifiers`. [src/llmcompressor/recipe/recipe.py:88-165](), [src/llmcompressor/recipe/recipe.py:183-187]()

Users can provide recipes via Python modifier lists, inline YAML strings, or external YAML files (e.g., `smoothquant_gptq_w8a8.yaml`), which are uniformly parsed during execution. [tests/llmcompressor/transformers/compression/test_recipe_parsing.py:36-74]()

Sources: [src/llmcompressor/recipe/recipe.py:88-187](), [examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py:18-53](), [tests/llmcompressor/transformers/compression/test_recipe_parsing.py:36-74]()

---

## Pipeline Execution Strategies

### Sequential Pipeline Mode

In `"sequential"` mode (the default), all modifiers are initialized and updated within the same calibration loop. The `Recipe` class facilitates this by flattening nested modifier lists into a single execution sequence. [src/llmcompressor/recipe/recipe.py:71-74]()

**Natural Language to Code Entity Space: Sequential Execution Flow**

Title: "SequentialModifierExecution"
```mermaid
sequenceDiagram
    participant oneshot as "oneshot(pipeline='sequential')"
    participant GPTQ as "GPTQModifier"
    participant AWQ as "AWQModifier"
    participant Quant as "QuantizationModifier"
    
    oneshot->>GPTQ: "on_initialize(state)"
    oneshot->>AWQ: "on_initialize(state)"
    oneshot->>Quant: "on_initialize(state)"
    
    loop Calibration Batches
        oneshot->>GPTQ: "on_update(state, event)"
        oneshot->>AWQ: "on_update(state, event)"
        oneshot->>Quant: "on_update(state, event)"
    end
    
    oneshot->>GPTQ: "on_finalize(state)"
    oneshot->>AWQ: "on_finalize(state)"
    oneshot->>Quant: "on_finalize(state)"
```

Sources: [src/llmcompressor/recipe/recipe.py:45-85](), [examples/quantization_non_uniform/quantization_multiple_modifiers.py:57-64]()

### Independent Pipeline Mode

In `"independent"` mode (triggered via `--independent`), modifiers are executed in distinct, sequential phases where each modifier performs its own complete calibration run. This is useful when one modifier's preprocessing (e.g., AWQ weight scaling) must be fully concluded before the next modifier (e.g., GPTQ Hessian accumulation) begins. [examples/quantization_non_uniform/README.md:15-19](), [examples/quantization_non_uniform/quantization_multiple_modifiers.py:57-64]()

**Natural Language to Code Entity Space: Independent Pipeline Orchestration**

Title: "IndependentPipelineOrchestration"
```mermaid
graph TB
    oneshot["oneshot(pipeline='independent')"]
    subgraph Phase1 ["Phase 1: GPTQModifier Calibration"]
        Init1["on_initialize()"]
        Update1["on_update() / Hessian Accumulation"]
        Final1["on_finalize()"]
    end
    subgraph Phase2 ["Phase 2: AWQModifier Calibration"]
        Init2["on_initialize()"]
        Update2["on_update() / Grid Search"]
        Final2["on_finalize()"]
    end

    oneshot --> Phase1
    Phase1 -->|"Model State Finalized"| Phase2
    Init1 --> Update1 --> Final1
    Init2 --> Update2 --> Final2
```

Sources: [examples/quantization_non_uniform/quantization_multiple_modifiers.py:13-21,57-64](), [examples/quantization_non_uniform/README.md:15-19]()

---

## Heterogeneous Quantization Patterns

### Mixed-Precision and Multi-Format Models (NVFP4 + FP8)

When combining multiple formats such as `NVFP4` and `FP8_DYNAMIC`, different layer patterns are assigned distinct configuration schemes using `config_groups`. For example, attention projections and MLP gate/up projections can target NVFP4 while `down_proj` targets FP8 dynamic per-token activations. [examples/quantization_non_uniform/quantization_nvfp4_fp8.py:24-38]()

The resulting model is saved with a `mixed-precision` format in `config.json`, indicating multiple compressors (`nvfp4-pack-quantized` and `float-quantized`) are active across the model graph. [examples/quantization_non_uniform/quantization_nvfp4_fp8.py:60-68](), [examples/quantization_non_uniform/README.md:5-8]()

Sources: [examples/quantization_non_uniform/quantization_nvfp4_fp8.py:15-68](), [examples/quantization_non_uniform/README.md:5-8]()

### Mixed Precision Int4 + Int8

Using `GPTQModifier`, users can define separate `config_groups` to apply 4-bit quantization (group size 128) to most linear layers while allocating 8-bit precision to sensitive layers like `down_proj`. [examples/quantization_non_uniform/quantization_int4_int8.py:19-45]()

Sources: [examples/quantization_non_uniform/quantization_int4_int8.py:19-45]()

### Multiple Quantization Strategies

Recipes can mix quantization strategies within the same numeric type (e.g., per-channel for attention weights and per-tensor for MLP weights, paired with per-token dynamic activation quantization). [examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py:18-53]()

Sources: [examples/quantization_non_uniform/quantization_fp8_multiple_strategies.py:18-53]()

---

## Recipe Management Utilities

The `Recipe` class and associated factories provide parsing and validation utilities for multi-stage configurations. [src/llmcompressor/recipe/recipe.py:27-187]()

| Function / Class | Role in Multi-Stage Recipes | Source |
| :--- | :--- | :--- |
| `Recipe.from_modifiers` | Wraps a list of `Modifier` instances into a single-stage `Recipe`. | [src/llmcompressor/recipe/recipe.py:45-85]() |
| `Recipe.create_instance` | Parses files, strings, or object lists into active recipe pipelines. | [src/llmcompressor/recipe/recipe.py:88-124]() |
| `Recipe.from_dict` | Parses dictionary specifications into instantiated Modifier objects. | [src/llmcompressor/recipe/recipe.py:168-187]() |
| `ModifierFactory` | Dynamically registers and instantiates modifier classes during parsing. | [src/llmcompressor/modifiers/factory.py:9-35]() |

Sources: [src/llmcompressor/recipe/recipe.py:27-187](), [src/llmcompressor/modifiers/factory.py:9-35]()

---

# Page: Integration & Deployment

# Integration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.nav.yml](docs/.nav.yml)
- [docs/key-models/deepseek-v4/fp8-nvfp4-example.md](docs/key-models/deepseek-v4/fp8-nvfp4-example.md)
- [docs/key-models/deepseek-v4/index.md](docs/key-models/deepseek-v4/index.md)
- [docs/key-models/glm-5.3-flash/index.md](docs/key-models/glm-5.3-flash/index.md)
- [docs/key-models/hy-v3/nvfp4-fp8-example.md](docs/key-models/hy-v3/nvfp4-fp8-example.md)
- [docs/key-models/index.md](docs/key-models/index.md)
- [examples/model_free_ptq/decompress_glm53_flash.py](examples/model_free_ptq/decompress_glm53_flash.py)
- [examples/quantizing_moe/glm53_flash_example.py](examples/quantizing_moe/glm53_flash_example.py)
- [src/llmcompressor/transformers/__init__.py](src/llmcompressor/transformers/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level overview of how `llm-compressor` integrates with external frameworks, model repositories, datasets, and high-performance serving runtimes. It bridges post-training compression workflows with practical deployment engines like vLLM, Hugging Face `transformers`, and distributed orchestration utilities.

For comprehensive technical details, consult the respective child pages:
- **vLLM Integration** → See [vLLM Integration](#6.1) for format compatibility, serving performance, and execution runtimes.
- **Hugging Face Integration** → See [Hugging Face Integration](#6.2) for `PreTrainedModel` compatibility, `modify_save_pretrained`, tokenizer handling, and Hub uploads.
- **Dataset Loading & Processing** → See [Dataset Loading & Processing](#6.3) for `DatasetArguments`, `TextGenerationDataset`, calibration data pipelines, and collation strategies [src/llmcompressor/transformers/__init__.py:1-9]().
- **Mixture of Experts (MoE) Models** → See [Mixture of Experts (MoE) Models](#6.4) for expert linearization, conversion mappings, `moe_calibration_context`, and REAP pruning [docs/key-models/index.md:27-29]().
- **Multimodal Models** → See [Multimodal Models](#6.5) for vision-language and audio-language support, multimodal input tracing, and model-specific recipes [docs/key-models/index.md:19-22]().
- **Large Model Handling & Distributed Compression** → See [Large Model Handling & Distributed Compression](#6.6) for sequential onloading, disk offloading, `init_dist`, and distributed oneshot execution [docs/key-models/hy-v3/nvfp4-fp8-example.md:15-37]().
- **Multi-Token Prediction (MTP) Support** → See [Multi-Token Prediction (MTP) Support](#6.7) for MTP layer handling during compression, `mtp_compat` wrappers, and checkpoint conversion flows [examples/quantizing_moe/glm53_flash_example.py:47-48]().

---

## Integration Architecture

The integration layer connects core compression modifiers (`QuantizationModifier`) and execution pipelines (`oneshot`) with external dataset providers, tokenizer registries, and deployment targets like `vllm`.

Diagram: Integration System Mapping to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HFHub["HuggingFace Hub"]
        CalibrationData["Calibration Dataset"]
        InferenceEngine["vLLM Inference Engine"]
    end

    subgraph "CodeEntitySpace"
        AutoModel["AutoModelForCausalLM.from_pretrained"]
        DatasetClass["TextGenerationDataset / datasets.load_dataset"]
        OneshotAPI["llmcompressor.oneshot"]
        ModelCompressor["compressed_tensors.ModelCompressor"]
        SavePretrained["PreTrainedModel.save_pretrained"]
        VllmLLM["vllm.LLM"]
    end

    HFHub --> AutoModel
    CalibrationData --> DatasetClass
    DatasetClass --> OneshotAPI
    AutoModel --> OneshotAPI
    OneshotAPI --> ModelCompressor
    ModelCompressor --> SavePretrained
    SavePretrained --> InferenceEngine
    InferenceEngine --> VllmLLM
```
Sources: [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:19-32](), [docs/key-models/hy-v3/nvfp4-fp8-example.md:70-121](), [src/llmcompressor/transformers/__init__.py:1-9]()

---

## 6.1 vLLM Integration

Compressed models generated by `llm-compressor` are built for direct consumption by vLLM. The library relies on the `compressed-tensors` serialization specification to store quantization parameters, group sizes, scales, and zero-points in standard checkpoint files (`model.safetensors` and `config.json`). 

For details on vLLM kernel execution, supported quantization formats (such as W8A8, W4A16, FP8, and NVFP4), and serving performance expectations, see [vLLM Integration](#6.1).

Sources: [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:131-137]()

---

## 6.2 Hugging Face Integration

`llm-compressor` integrates seamlessly with the Hugging Face `transformers` library. It operates directly on instances of `PreTrainedModel`, wrapping or modifying serialization methods (`modify_save_pretrained`) to embed compression configuration metadata into `config.json`. Tokenizers and processors are preserved alongside model weights to ensure unified Hub uploads and downstream compatibility.

For detailed guides on transformer compatibility, resaving configurations, and publishing models to the Hugging Face Hub, see [Hugging Face Integration](#6.2).

Sources: [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:19-32]()

---

## 6.3 Dataset Loading & Processing

Calibration requires representative text or multimodal samples. The framework provides utilities via `TextGenerationDataset` and the dataset registry supporting common datasets like `ultrachat_200k`, `perfectblend`, and `peoples_speech`. Data preparation handles tokenization, padding removal, length-aware sampling, and rank partitioning for distributed environments.

For details on `DatasetArguments`, custom preprocessing, and dataset collation, see [Dataset Loading & Processing](#6.3).

Sources: [src/llmcompressor/transformers/__init__.py:1-9](), [docs/key-models/hy-v3/nvfp4-fp8-example.md:70-106]()

---

## 6.4 Mixture of Experts (MoE) Models

Mixture of Experts models present unique memory and computational challenges during post-training quantization and pruning due to their vast parameter counts and sparse routing. `llm-compressor` supports specialized conversion mappings, expert linearization, `moe_calibration_context` scoping, and REAP (Router-weighted Expert Activation Pruning) to optimize MoE architectures like Qwen3.8 and DeepSeek V4.

For architectural breakdowns, MoE calibration contexts, and pruning interplays, see [Mixture of Experts (MoE) Models](#6.4).

Sources: [docs/key-models/index.md:27-29](), [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:36-62]()

---

## 6.5 Multimodal Models

Multimodal models combine language decoders with vision or audio encoders (e.g., Kimi-K3, Gemma 4, GLM-5.3-Flash). Compressing these architectures requires selective targeting (e.g., preserving vision towers or indexers in full precision while applying NVFP4 or FP8-Block to language MLPs and attention layers).

For multimodal input handling, tracing considerations, and model-specific guides, see [Multimodal Models](#6.5).

Sources: [docs/key-models/glm-5.3-flash/index.md:1-11](), [examples/quantizing_moe/glm53_flash_example.py:25-34]()

---

## 6.6 Large Model Handling & Distributed Compression

Massive models exceed the VRAM capacity of single accelerators. `llm-compressor` addresses this via sequential onloading, disk offloading (`device_map="auto_offload"`), and multi-GPU Distributed Data Parallel (`init_dist()`) calibration sessions.

For memory guidelines, distributed oneshot workflows, and `model_free_ptq` pipelines, see [Large Model Handling & Distributed Compression](#6.6).

Sources: [docs/key-models/hy-v3/nvfp4-fp8-example.md:15-37]()

---

## 6.7 Multi-Token Prediction (MTP) Support

Some modern architectures include Multi-Token Prediction heads (such as DeepSeek, GLM, and Qwen variants) that are not natively constructed by standard transformer modules. `llm-compressor` provides specialized handling to ensure MTP tensors and heads are correctly traversed, quantized, and copied over during checkpoint serialization.

For MTP layer handling, `mtp_compat` wrappers, and test suites, see [Multi-Token Prediction (MTP) Support](#6.7).

Sources: [examples/quantizing_moe/glm53_flash_example.py:47-48]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gpu-tests/gpu-tests-H100.yml](.buildkite/gpu-tests/gpu-tests-H100.yml)
- [.buildkite/gpu-tests/gpu-tests-L4.yml](.buildkite/gpu-tests/gpu-tests-L4.yml)
- [.github/workflows/quality-check.yaml](.github/workflows/quality-check.yaml)
- [docs/getting-started/install.md](docs/getting-started/install.md)
- [docs/guides/saving_a_model.md](docs/guides/saving_a_model.md)
- [docs/steps/compress.md](docs/steps/compress.md)
- [docs/steps/deploy.md](docs/steps/deploy.md)
- [tests/e2e/e2e_utils.py](tests/e2e/e2e_utils.py)
- [tests/e2e/moe_configs/fp8_dynamic_moe.yaml](tests/e2e/moe_configs/fp8_dynamic_moe.yaml)
- [tests/e2e/test_vllm.py](tests/e2e/test_vllm.py)
- [tests/llmcompressor/modifiers/qad/test_base.py](tests/llmcompressor/modifiers/qad/test_base.py)
- [tests/lmeval/run_lmeval.py](tests/lmeval/run_lmeval.py)
- [tests/lmeval/test_lmeval.py](tests/lmeval/test_lmeval.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Purpose and Scope

This page explains how models compressed with `llm-compressor` integrate with the vLLM inference engine. It covers the `compressed-tensors` format specification, loading mechanisms, inference execution, and performance characteristics. This page focuses on deployment and serving; for model compression workflows, see [One-shot Compression (5.1)](). For compression format details, see [Compression Formats & Model Saving (4.8)]().

Sources: [docs/guides/saving_a_model.md:1-92](), [docs/steps/compress.md:1-65]()

---

## Overview

`llm-compressor` produces models in the `compressed-tensors` format, which vLLM natively supports for efficient inference. The integration is zero-conversion: models saved with `save_compressed=True` are directly loadable by vLLM's `LLM` class. The format encodes quantization/sparsity metadata in `config.json` and stores compressed weights in `safetensors` files.

### Integration Architecture

The following diagram bridges natural language concepts to specific code entities within the codebase and vLLM integration pipeline:

```mermaid
graph TB
    subgraph "llm_compressor_domain[\"llm-compressor Domain\"]"
        oneshot["oneshot()"]
        ModelCompressor["ModelCompressor.save_checkpoint()"]
    end
    
    subgraph "format_domain[\"Compressed-Tensors Format\"]"
        config["config.json<br/>quantization_config field"]
        weights["model*.safetensors<br/>compressed weights"]
    end
    
    subgraph "vllm_domain[\"vLLM Domain\"]"
        llm_init["vllm.LLM(**llm_kwargs)"]
        SamplingParams["SamplingParams(temperature=0.0)"]
        inference["llm.generate(prompts, sampling_params)"]
    end
    
    oneshot --> ModelCompressor
    ModelCompressor --> config
    ModelCompressor --> weights
    
    config --> llm_init
    weights --> llm_init
    llm_init --> SamplingParams
    SamplingParams --> inference
```

**Key Technical Components:**

| Component | Location | Role |
|-----------|----------|------|
| `ModelCompressor` | [tests/llmcompressor/transformers/compression/test_decompress.py:3]() | Logic for compressing/decompressing models and saving checkpoints |
| `run_vllm` | [tests/e2e/test_vllm.py:174-182]() | Logic for initializing vLLM and running inference tests |
| `LLM` | [tests/lmeval/run_lmeval.py:4-8]() | The main vLLM entry point for serving models |
| `CompressedTensorsConfig` | [tests/llmcompressor/transformers/compression/test_decompress.py:5]() | HF configuration for handling compressed-tensors |

Sources: [tests/e2e/test_vllm.py:174-182](), [tests/lmeval/run_lmeval.py:4-8]()

---

## Compressed-Tensors Format Compatibility

The `compressed-tensors` format is the bridge between `llm-compressor` and vLLM. It defines how quantization and sparsity metadata are encoded in `config.json`. vLLM reads this format to select appropriate CUDA kernels.

### Decompression and Serving Logic

While vLLM serves models in their compressed state, `llm-compressor` provides utilities to verify that the compressed representation matches the original model's intent. The `AutoModelForCausalLM` can be used to decompress models for validation using `CompressedTensorsConfig(dequantize=True)`.

### Data Flow: Compressed Model to Inference

```mermaid
graph LR
    subgraph "Storage"
        CompressedModel["Compressed Model Stubs<br/>(e.g., W8A8, W4A16, FP8)"]
    end

    subgraph "Verification Path"
        HFQuantizer["HFQuantizer<br/>(dequantize=True)"]
        ManualDecompress["ModelCompressor().decompress_model()"]
    end

    subgraph "vLLM Serving Path"
        VLLM_LLM["vllm.LLM()"]
        Kernels["Quantized Kernels<br/>(Marlin, FP8, etc.)"]
    end

    CompressedModel --> HFQuantizer
    CompressedModel --> ManualDecompress
    CompressedModel --> VLLM_LLM
    VLLM_LLM --> Kernels
```

Sources: [tests/e2e/test_vllm.py:174-182](), [tests/llmcompressor/transformers/compression/test_decompress.py:30-42]()

### Supported Schemes

vLLM supports a variety of schemes produced by `llm-compressor`. The specific kernel selected depends on the `scheme` and `format` metadata in the model's configuration.

| Scheme | Weight | Activation | Configuration Example |
|--------|--------|------------|-------------|
| **W8A8** | 8-bit int | 8-bit int (Dynamic) | [tests/e2e/test_vllm.py:25-27]() |
| **W4A16** | 4-bit int | 16-bit float | [docs/guides/saving_a_model.md:35-43]() |
| **FP8** | 8-bit float | 8-bit float (Dynamic) | [docs/steps/compress.md:37-41]() |
| **W8A16** | 8-bit int | 16-bit float | [docs/guides/saving_a_model.md:39-42]() |

Sources: [tests/e2e/test_vllm.py:25-27](), [docs/steps/compress.md:37-41]()

---

## Serving Compressed Models

Models compressed by `llm-compressor` are loaded in vLLM using the standard `LLM` class. vLLM automatically detects the compression format from the `config.json` metadata.

### Loading via vLLM API

The integration pattern utilizes the vLLM engine initialization and sampling configuration:

```python
from vllm import LLM, SamplingParams

# Configuration dictionary passed to vLLM
llm_kwargs = {"model": "nm-testing/TinyLlama-1.1B-Chat-v1.0-W8A8-Dynamic-Per-Token-compressed"}

# vLLM detects compressed-tensors format automatically
llm = LLM(**llm_kwargs)

# Inference (Greedy decoding for deterministic output)
sampling_params = SamplingParams(temperature=0.0)
outputs = llm.generate(prompts, sampling_params)
```

Sources: [tests/e2e/test_vllm.py:174-182](), [tests/lmeval/run_lmeval.py:32-61]()

### Memory Management during Integration

Before serving in vLLM or comparing outputs, it is standard practice to clear the accelerator cache to prevent Out-of-Memory (OOM) errors, especially when multiple model instances (compressed vs. uncompressed) are being compared.

```python
import gc
import torch

# Clear memory before starting vLLM or next test
gc.collect()
torch.accelerator.empty_cache()
torch.accelerator.synchronize()
```

Sources: [tests/e2e/test_vllm.py:148-150](), [tests/lmeval/test_lmeval.py:1-7]()

---

## Performance Expectations

1. **Deterministic Output**: vLLM integration is typically tested using greedy decoding (`temperature=0.0`) to ensure that the serving output matches expected baseline results for compressed models [tests/lmeval/run_lmeval.py:51-61]().
2. **Kernel Efficiency**: By using formats like `W4A16` (often using Marlin kernels) or `FP8`, vLLM can significantly reduce memory bandwidth requirements and increase throughput compared to standard FP16/BF16 models [docs/steps/compress.md:35-41]().
3. **Accuracy Parity**: The integration ensures that the `AutoModelForCausalLM` decompression matches manual decompression pathways, guaranteeing that the mathematical representation stored in the `compressed-tensors` format is consistent across different loading engines [tests/llmcompressor/transformers/compression/test_decompress.py:46-50]().

Sources: [tests/lmeval/run_lmeval.py:51-61](), [docs/steps/compress.md:35-41]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/args/__init__.py](src/llmcompressor/args/__init__.py)
- [src/llmcompressor/args/model_arguments.py](src/llmcompressor/args/model_arguments.py)
- [src/llmcompressor/args/recipe_arguments.py](src/llmcompressor/args/recipe_arguments.py)
- [src/llmcompressor/args/utils.py](src/llmcompressor/args/utils.py)
- [src/llmcompressor/entrypoints/utils.py](src/llmcompressor/entrypoints/utils.py)
- [src/llmcompressor/pytorch/model_load/helpers.py](src/llmcompressor/pytorch/model_load/helpers.py)
- [src/llmcompressor/recipe/metadata.py](src/llmcompressor/recipe/metadata.py)
- [src/llmcompressor/transformers/compression/compressed_tensors_utils.py](src/llmcompressor/transformers/compression/compressed_tensors_utils.py)
- [src/llmcompressor/transformers/utils/helpers.py](src/llmcompressor/transformers/utils/helpers.py)
- [src/llmcompressor/utils/helpers.py](src/llmcompressor/utils/helpers.py)
- [tests/llmcompressor/entrypoints/oneshot/test_oneshot_pre_quantized.py](tests/llmcompressor/entrypoints/oneshot/test_oneshot_pre_quantized.py)
- [tests/llmcompressor/transformers/compression/test_compress_tensor_utils.py](tests/llmcompressor/transformers/compression/test_compress_tensor_utils.py)
- [tests/llmcompressor/transformers/compression/test_resave_config.py](tests/llmcompressor/transformers/compression/test_resave_config.py)
- [tests/llmcompressor/utils/test_helpers.py](tests/llmcompressor/utils/test_helpers.py)

</details>



## Purpose and Scope

This document details how `llmcompressor` integrates with the Hugging Face ecosystem (`transformers`, `huggingface_hub`, and `compressed_tensors`). It covers model loading, automatic recipe inference, tokenizer and processor handling, calibration memory protections, and the mechanics of saving compressed models back to the Hugging Face Hub using custom hooks like `modify_save_pretrained` and `resave_config`.

---

## Model Loading and Pre-Processing

When initiating compression workflows, `llmcompressor` wraps standard Hugging Face `PreTrainedModel` loading routines via `pre_process` [src/llmcompressor/entrypoints/utils.py:38-94]() and `initialize_model_from_path` [src/llmcompressor/entrypoints/utils.py:131-174](). If a model has already been quantized with the `compressed-tensors` format, the loader automatically detects it via `is_model_ct_quantized_from_path` [src/llmcompressor/transformers/utils/helpers.py:31-47]() and applies `CompressedTensorsConfig(dequantize=True)` to decompress weights for post-training compression [src/llmcompressor/entrypoints/utils.py:165-168]().

Diagram: Natural Language Space to Code Entity Space for Model Loading & Pre-Processing
```mermaid
graph TD
    UserRequest["User Model Request"] --> PreProcess["pre_process() \n [src/llmcompressor/entrypoints/utils.py:38-94]"]
    PreProcess --> InitModel["initialize_model_from_path() \n [src/llmcompressor/entrypoints/utils.py:131-174]"]
    InitModel --> CheckQuant["is_model_ct_quantized_from_path() \n [src/llmcompressor/transformers/utils/helpers.py:31-47]"]
    CheckQuant -->|Compressed| Decompress["CompressedTensorsConfig(dequantize=True) \n [src/llmcompressor/entrypoints/utils.py:168]"]
    CheckQuant -->|Uncompressed| LoadStandard["AutoModelForCausalLM.from_pretrained() \n [src/llmcompressor/entrypoints/utils.py:170]"]
    PreProcess --> ModifySave["modify_save_pretrained() \n [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:94]"]

    subgraph "Code Entity Space"
        PreProcess
        InitModel
        CheckQuant
        Decompress
        LoadStandard
        ModifySave
    end
```

**Sources:** [src/llmcompressor/entrypoints/utils.py:38-174](), [src/llmcompressor/transformers/utils/helpers.py:31-47]()

---

## Recipe Inference and Discovery

LLM Compressor can automatically discover compression recipes (`recipe.yaml`) stored alongside models on disk or in the Hugging Face Hub cache.

### Recipe Discovery Flow

The function `infer_recipe_from_model_path` evaluates local paths, local Hub cache snapshots (`try_to_load_from_cache`), and remote Hub lookups (`hf_hub_download`) [src/llmcompressor/transformers/utils/helpers.py:50-98]().

```mermaid
graph TD
    Start["infer_recipe_from_model_path() \n [src/llmcompressor/transformers/utils/helpers.py:50]"] --> IsLocal{"Is local path or file?"}
    IsLocal -->|Yes| CheckDir["Check directory for RECIPE_FILE_NAME \n [src/llmcompressor/transformers/utils/helpers.py:67-78]"]
    IsLocal -->|No| TryCache["try_to_load_from_cache() \n [src/llmcompressor/transformers/utils/helpers.py:81]"]
    TryCache --> CacheFound{"Found in Cache?"}
    CacheFound -->|Yes| ReturnPath["Return cached recipe path"]
    CacheFound -->|No| CheckOffline{"HF_HUB_OFFLINE == '1'?"}
    CheckOffline -->|Yes| ReturnNone["Return None"]
    CheckOffline -->|No| HFDownload["hf_hub_download() \n [src/llmcompressor/transformers/utils/helpers.py:134]"]
    HFDownload --> ReturnPath
    CheckDir --> ReturnPath

    subgraph "Code Entity Space"
        Start
        CheckDir
        TryCache
        HFDownload
    end
```

**Sources:** [src/llmcompressor/transformers/utils/helpers.py:28-147]()

---

## Tokenizer and Processor Handling

Multimodal and text models require careful handling of text tokenizers versus generic processors. The helper `resolve_processor_from_model_args` checks `ModelArguments` and silently assigns standalone tokenizers to the processor attribute if no processor is defined [src/llmcompressor/transformers/utils/helpers.py:149-155](). During initialization, `initialize_processor_from_path` loads the corresponding `AutoProcessor` [src/llmcompressor/entrypoints/utils.py:177-181]().

**Sources:** [src/llmcompressor/transformers/utils/helpers.py:149-155](), [src/llmcompressor/entrypoints/utils.py:177-181]()

---

## Model Saving and Hub Compatibility

LLM Compressor overrides `PreTrainedModel.save_pretrained()` via `modify_save_pretrained` to serialize models into the `compressed-tensors` format [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:94-151]().

Diagram: Natural Language Space to Code Entity Space for Model Saving & Serialization
```mermaid
graph TD
    Call["Model.save_pretrained()"] --> Wrapper["save_pretrained_wrapper() \n [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:118]"]
    Wrapper --> Compressor["ModelCompressor.from_pretrained_model() \n [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:150]"]
    Wrapper --> Retie["_retie_embeddings() \n [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:49]"]
    Wrapper --> CopyFiles["copy_python_files_from_model_cache() \n [src/llmcompressor/pytorch/model_load/helpers.py:46]"]
    Wrapper --> Resave["resave_config()"]

    subgraph "Code Entity Space"
        Wrapper
        Compressor
        Retie
        CopyFiles
        Resave
    end
```

### Key Saving Subroutines
1. **Embedding Re-tying (`_retie_embeddings`)**: Before saving, parameter tensors for input embeddings and `lm_head` are compared. If identical, storage is shared and `tie_word_embeddings` is restored in the config [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:49-92]().
2. **Python File Persistence (`copy_python_files_from_model_cache`)**: For custom architectures, `.py` modeling files are copied directly from the Hugging Face cache directory to the local output path [src/llmcompressor/pytorch/model_load/helpers.py:46-74]().

**Sources:** [src/llmcompressor/transformers/compression/compressed_tensors_utils.py:38-151](), [src/llmcompressor/pytorch/model_load/helpers.py:46-74]()

---

## Calibration Forward Context & Memory Protections

During one-shot calibration and forward passes, memory usage is heavily optimized using context managers defined in `src/llmcompressor/utils/helpers.py` [src/llmcompressor/utils/helpers.py:61-203]():
* **`disable_cache`**: Temporarily sets `use_cache = False` on transformer configurations to prevent key-value cache bloat during prefill [src/llmcompressor/utils/helpers.py:61-83]().
* **`DisableQuantization`**: Context manager to temporarily disable weight quantization layers during evaluation or forward passes [src/llmcompressor/utils/helpers.py:86-95]().
* **`disable_hf_kernels`**: Forces `disable_custom_kernels = True` in transformers to prevent Hub-optimized custom kernels from bypassing LLM Compressor hooks [src/llmcompressor/utils/helpers.py:112-124]().
* **`disable_lm_head`**: Offloads or moves `lm_head` weights to the `meta` device with a dummy forward implementation, preventing out-of-memory (OOM) errors during large-scale calibration [src/llmcompressor/utils/helpers.py:166-203]().
* **`calibration_forward_context`**: Combines gradient disabling (`torch.no_grad()`), cache disabling, eval mode enforcement, and LM head offloading into a single managed block [src/llmcompressor/utils/helpers.py:127-147]().

**Sources:** [src/llmcompressor/utils/helpers.py:61-203]()

---

# Page: Dataset Loading & Processing

# Dataset Loading & Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/args/dataset_arguments.py](src/llmcompressor/args/dataset_arguments.py)
- [src/llmcompressor/core/state.py](src/llmcompressor/core/state.py)
- [src/llmcompressor/datasets/__init__.py](src/llmcompressor/datasets/__init__.py)
- [src/llmcompressor/datasets/utils.py](src/llmcompressor/datasets/utils.py)
- [src/llmcompressor/entrypoints/oneshot.py](src/llmcompressor/entrypoints/oneshot.py)
- [src/llmcompressor/modeling/offset_norm.py](src/llmcompressor/modeling/offset_norm.py)
- [src/llmcompressor/modifiers/awq/__init__.py](src/llmcompressor/modifiers/awq/__init__.py)
- [src/llmcompressor/pipelines/cache.py](src/llmcompressor/pipelines/cache.py)
- [src/llmcompressor/pipelines/sequential/pipeline.py](src/llmcompressor/pipelines/sequential/pipeline.py)
- [src/llmcompressor/transformers/data/__init__.py](src/llmcompressor/transformers/data/__init__.py)
- [src/llmcompressor/transformers/data/base.py](src/llmcompressor/transformers/data/base.py)
- [src/llmcompressor/transformers/data/data_helpers.py](src/llmcompressor/transformers/data/data_helpers.py)
- [src/llmcompressor/transformers/data/peoples_speech.py](src/llmcompressor/transformers/data/peoples_speech.py)
- [src/llmcompressor/transformers/data/perfectblend.py](src/llmcompressor/transformers/data/perfectblend.py)
- [src/llmcompressor/transformers/data/ultrachat_200k.py](src/llmcompressor/transformers/data/ultrachat_200k.py)
- [tests/llmcompressor/datasets/test_max_seq_length.py](tests/llmcompressor/datasets/test_max_seq_length.py)
- [tests/llmcompressor/pipelines/test_cache.py](tests/llmcompressor/pipelines/test_cache.py)
- [tests/llmcompressor/transformers/data/test_dataset_loading.py](tests/llmcompressor/transformers/data/test_dataset_loading.py)
- [tests/llmcompressor/transformers/data/test_registry.py](tests/llmcompressor/transformers/data/test_registry.py)

</details>



## Purpose and Scope

The dataset loading and processing infrastructure in `llm-compressor` prepares calibration and training data for model compression workflows. This pipeline bridges raw text, structured chat data, and multimodal sources into tensor-ready batches consumed by quantization and sparsification modifiers. It manages argument parsing through `DatasetArguments`, tokenization and formatting via the `TextGenerationDataset` registry, custom dataloader construction, and specialized sampling strategies such as `LengthAwareSampler`.

---

## Core Architecture & Dataset Arguments

Dataset configuration is managed through a hierarchy of dataclasses defined in `src/llmcompressor/args/dataset_arguments.py`. These classes translate command-line flags or programmatic parameters into structured settings for dataset retrieval and processing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_DVC[""DVC Dataset String<br/>(dvc://repo/path)""]
        NS_CUST[""Custom JSON/CSV Path<br/>(file.json)""]
        NS_HF[""HuggingFace Dataset ID<br/>(ultrachat_200k)""]
    end

    subgraph "CodeEntitySpace"
        CE_DVC[""DVCDatasetArguments<br/>src/llmcompressor/args/dataset_arguments.py:19-29""]
        CE_CUST[""CustomDatasetArguments<br/>src/llmcompressor/args/dataset_arguments.py:31-115""]
        CE_ARG[""DatasetArguments<br/>src/llmcompressor/args/dataset_arguments.py:117-197""]
    end

    NS_DVC --> CE_DVC
    NS_CUST --> CE_CUST
    NS_HF --> CE_ARG
    CE_DVC --> CE_CUST
    CE_CUST --> CE_ARG

    style CE_DVC font-family:monospace
    style CE_CUST font-family:monospace
    style CE_ARG font-family:monospace
```

**Sources:** [src/llmcompressor/args/dataset_arguments.py:18-197]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset` | `str \| Dataset \| DatasetDict \| DataLoader` | `None` | The dataset to use for calibration (HF name, Dataset object, or direct DataLoader) |
| `dataset_path` | `str` | `None` | Path to local json/csv files or `dvc://` repositories |
| `max_seq_length` | `int` | `None` | Maximum total input sequence length after tokenization. Falls back to `tokenizer.model_max_length` |
| `concatenate_data` | `bool` | `False` | Whether to concatenate adjacent samples to fully fill `max_seq_length` |
| `num_calibration_samples` | `int` | `512` | Number of samples to use for one-shot calibration |
| `shuffle_calibration_samples` | `bool` | `True` | Whether to shuffle the dataset before selecting calibration data |
| `data_collator` | `str \| Callable` | `"truncation"` | Strategy to form batches (`"truncation"`, `"padding"`, or a custom callable) |
| `batch_size` | `int` | `1` | Calibration batch size |
| `dataloader_num_workers` | `int` | `0` | Number of subprocesses to use for data loading |

**Sources:** [src/llmcompressor/args/dataset_arguments.py:30-197]()

---

## TextGenerationDataset Registry & Implementations

The `TextGenerationDataset` base class implements a registry pattern (`RegistryMixin`) to support model- and dataset-specific text formatting, chat template application, and tokenization.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_UC[""UltraChat Conversations""]
        NL_PB[""Open-PerfectBlend Dialogues""]
        NL_PS[""Peoples Speech Audio/Text""]
    end

    subgraph "CodeEntitySpace"
        TG[""TextGenerationDataset<br/>src/llmcompressor/transformers/data/base.py:66-79""]
        UC[""UltraChatDataset<br/>src/llmcompressor/transformers/data/ultrachat_200k.py:14-72""]
        PB[""PerfectBlendDataset<br/>src/llmcompressor/transformers/data/perfectblend.py:15-72""]
        PS[""PeoplesSpeechDataset<br/>src/llmcompressor/transformers/data/peoples_speech.py""]
    end

    NL_UC --> UC
    NL_PB --> PB
    NL_PS --> PS
    UC --> TG
    PB --> TG
    PS --> TG

    style TG font-family:monospace
    style UC font-family:monospace
    style PB font-family:monospace
    style PS font-family:monospace
```

**Sources:** [src/llmcompressor/transformers/data/base.py:66-79](), [src/llmcompressor/transformers/data/ultrachat_200k.py:13-71](), [src/llmcompressor/transformers/data/perfectblend.py:15-72]()

### Key Registry Implementations

- **`ultrachat_200k` (`UltraChatDataset`)**: Registers under name `ultrachat_200k` with alias `ultrachat`. Automatically injects a default chat template if none is present on the tokenizer and formats message roles into system, user, and assistant turns [src/llmcompressor/transformers/data/ultrachat_200k.py:13-71]().
- **`perfectblend` (`PerfectBlendDataset`)**: Handles `mlabonne/open-perfectblend` datasets, mapping human/gpt roles to user/assistant and applying a structured chat template [src/llmcompressor/transformers/data/perfectblend.py:15-72]().
- **`peoples_speech` (`PeoplesSpeechDataset`)**: Manages audio-text transcription datasets for multimodal and audio language model calibration workflows [src/llmcompressor/transformers/data/peoples_speech.py]().

### Tokenizer State Preservation
During tokenization, `_preserve_tokenizer_state` snapshots and restores fast tokenizer backend configurations (`truncation` and `padding`). This prevents calibration runs from leaking temporary sequence length constraints into serialized `tokenizer.json` files, avoiding inference failures in downstream frameworks like vLLM [src/llmcompressor/transformers/data/base.py:32-64]().

**Sources:** [src/llmcompressor/transformers/data/base.py:32-64](), [src/llmcompressor/transformers/data/ultrachat_200k.py:13-71](), [src/llmcompressor/transformers/data/perfectblend.py:15-72]()

---

## Calibration Data Preparation & Collation

Calibration pipelines transform tokenized datasets into PyTorch `DataLoader` instances via `get_calibration_dataloader()` and `format_calibration_data()` [src/llmcompressor/datasets/utils.py:125-180]().

```mermaid
graph TB
    subgraph "Dataset Loading (datasets/utils.py)"
        GPD["get_processed_dataset()"]
        GCD["get_calibration_dataloader()"]
        FCD["format_calibration_data()"]
    end

    subgraph "Sampler & Collation"
        MS["_make_sampler()<br/>RandomSampler / LengthAwareSampler"]
        MC["_make_collate_fn()<br/>Padding / Truncation Collator"]
    end

    subgraph "PyTorch Runtime"
        DL["torch.utils.data.DataLoader"]
    end

    GPD --> GCD
    GCD --> FCD
    FCD --> MS
    FCD --> MC
    MS --> DL
    MC --> DL

    style GPD font-family:monospace
    style GCD font-family:monospace
    style FCD font-family:monospace
    style MS font-family:monospace
    style MC font-family:monospace
    style DL font-family:monospace
```

**Sources:** [src/llmcompressor/datasets/utils.py:29-180]()

### Samplers and Collation Logic
- **Samplers**: `_make_sampler` configures shuffling or sequential sampling. For multimodal or variable-length inputs, specialized samplers like `LengthAwareSampler` group samples by length to minimize padding overhead [src/llmcompressor/datasets/utils.py:218-245]().
- **Collation**: `_make_collate_fn` evaluates `dataset_args.data_collator`. It supports `"padding"` via `DataCollatorWithPadding`, `"truncation"` via custom truncation handlers, or a user-provided callable [src/llmcompressor/datasets/utils.py:183-216]().
- **Pin Memory**: When `dataloader_num_workers > 0`, `format_calibration_data` enables `pin_memory=True` and `persistent_workers=True` to accelerate host-to-device transfers during calibration forward passes [src/llmcompressor/datasets/utils.py:158-180]().

**Sources:** [src/llmcompressor/datasets/utils.py:125-245]()

---

## Mixture of Experts (MoE) Calibration

For Mixture of Experts models, standard calibration routines may under-route tokens through specific experts. `llmcompressor` addresses this by integrating `moe_calibration_context` during dataset iteration, which forces token distribution or tracks expert activation frequencies to ensure robust weight statistics across all expert modules [src/llmcompressor/entrypoints/oneshot.py:38]().

**Sources:** [src/llmcompressor/entrypoints/oneshot.py:37-39]()

---

# Page: Mixture of Experts (MoE) Models

# Mixture of Experts (MoE) Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-tutorials/add-moe-support.md](docs/developer-tutorials/add-moe-support.md)
- [examples/compressed_inference/fp8_compressed_inference.py](examples/compressed_inference/fp8_compressed_inference.py)
- [examples/disk_offloading/deepseek_v32_example.py](examples/disk_offloading/deepseek_v32_example.py)
- [examples/disk_offloading/kimi_k26_example.py](examples/disk_offloading/kimi_k26_example.py)
- [examples/disk_offloading/kimi_k2_example.py](examples/disk_offloading/kimi_k2_example.py)
- [examples/disk_offloading/qwen3_example.py](examples/disk_offloading/qwen3_example.py)
- [examples/layerwise_decompression/glm_5_3_layerwise_example.py](examples/layerwise_decompression/glm_5_3_layerwise_example.py)
- [examples/layerwise_decompression/kimi_k3_layerwise_example.py](examples/layerwise_decompression/kimi_k3_layerwise_example.py)
- [examples/multimodal_vision/qwen3_vl_example.py](examples/multimodal_vision/qwen3_vl_example.py)
- [examples/quantization_w4a4_fp4/hy3_example.py](examples/quantization_w4a4_fp4/hy3_example.py)
- [examples/quantizing_moe/README.md](examples/quantizing_moe/README.md)
- [examples/quantizing_moe/deepseek_v4_pro_example.py](examples/quantizing_moe/deepseek_v4_pro_example.py)
- [examples/quantizing_moe/glm5_example.py](examples/quantizing_moe/glm5_example.py)
- [src/llmcompressor/modeling/__init__.py](src/llmcompressor/modeling/__init__.py)
- [src/llmcompressor/modeling/moe/conversion_mappings.py](src/llmcompressor/modeling/moe/conversion_mappings.py)
- [src/llmcompressor/modeling/moe/gpt_oss.py](src/llmcompressor/modeling/moe/gpt_oss.py)
- [src/llmcompressor/modeling/moe/helpers.py](src/llmcompressor/modeling/moe/helpers.py)
- [src/llmcompressor/modeling/moe/linear_experts.py](src/llmcompressor/modeling/moe/linear_experts.py)
- [src/llmcompressor/modeling/moe/linearize.py](src/llmcompressor/modeling/moe/linearize.py)
- [src/llmcompressor/modeling/moe/llama4.py](src/llmcompressor/modeling/moe/llama4.py)
- [src/llmcompressor/modeling/moe/pack_helpers.py](src/llmcompressor/modeling/moe/pack_helpers.py)
- [tests/examples/test_readmes.py](tests/examples/test_readmes.py)
- [tests/llmcompressor/modeling/test_conversion_mappings.py](tests/llmcompressor/modeling/test_conversion_mappings.py)
- [tests/llmcompressor/modeling/test_linearize.py](tests/llmcompressor/modeling/test_linearize.py)
- [tests/llmcompressor/modeling/test_moe_repack.py](tests/llmcompressor/modeling/test_moe_repack.py)

</details>



This document describes `llm-compressor`'s technical infrastructure for compressing Mixture of Experts (MoE) models. MoE architectures route each token to a subset of expert networks, presenting unique challenges during calibration and quantization [docs/developer-tutorials/add-moe-support.md:3-6](). This page details the calibration infrastructure, linearization of fused experts, repacking workflows, conversion mappings, supported architectures, and the interplay with REAP (Router-weighted Expert Activation Pruning).

For general compression workflows using the `oneshot` function, see [One-shot Compression](5.1).

## 1. The MoE Calibration Problem & Solution

In standard transformer layers, all parameter weights participate in every forward pass. In contrast, MoE models route each token to a small subset of experts (typically $k=1$ or $2$ out of $8$ to $256$ total experts). 

### The Calibration Challenge
During normal forward passes over a calibration dataset, unselected experts never receive input data. Consequently, standard activation observers fail to gather statistics, leading to invalid quantization parameters, numerical instability, or `NaN` values during quantization [docs/developer-tutorials/add-moe-support.md:3-6]().

### The Calibration-Friendly Solution
To resolve this, `llm-compressor` intercepts MoE module execution during calibration. Through `moe_calibration_context()` and `get_calibrate_all_experts_flag()`, the system forces all tokens to be routed through all experts during calibration passes, ensuring robust statistic collection across every expert before reverting to sparse routing for final outputs [docs/developer-tutorials/add-moe-support.md:7-8](), [src/llmcompressor/modeling/moe/context.py:1-18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_IN[""CalibrationTokensInput""] --> NS_ROUTER[""SparseRouterRouting""]
        NS_ROUTER --> NS_SEL[""SelectedExpertsOnly""]
        NS_SEL --> NS_STAT[""MissingStatisticsFailure""]
    end
    
    subgraph "CodeEntitySpace"
        CE_CTX[""moe_calibration_context()""] --> CE_FLAG[""get_calibrate_all_experts_flag() == True""]
        CE_FLAG --> CE_LIN[""LinearExperts2D.forward()""]
        CE_LIN --> CE_ALL[""RouteTokensToAllExperts()""]
        CE_ALL --> CE_OBS[""ValidQuantizationObservers""]
    end
    
    NS_IN -. "Problem" .-> CE_CTX
    NS_STAT -. "Solved by" .-> CE_OBS
```
Sources: [docs/developer-tutorials/add-moe-support.md:3-8](), [src/llmcompressor/modeling/moe/context.py:1-18](), [src/llmcompressor/modeling/moe/linear_experts.py:1-136]()

---

## 2. Linearization & Repacking Infrastructure

Transformers v5 introduces fused expert representations stored as 3D weights to accelerate inference via efficient group-matrix multiplication (`group_mm`) [docs/developer-tutorials/add-moe-support.md:26-32](). However, post-training quantization algorithms (such as GPTQ and AWQ) operate on 2D linear weights [docs/developer-tutorials/add-moe-support.md:9-10]().

### Linearization (`linearize_moe` & `load_quantizable_moe`)
The library converts 3D stacked expert tensors into a Python `ModuleList` of 2D `torch.nn.Linear` layers via `linearize_moe()` or `load_quantizable_moe()` [src/llmcompressor/modeling/moe/linearize.py:53-157](). 

- **Direct Loading Pathway**: If conversion mappings exist for the model architecture, weights are loaded directly in linearized 2D format [src/llmcompressor/modeling/moe/linearize.py:63-69]().
- **Post-Load Conversion Pathway**: If no conversion mappings are registered, the model loads normally in 3D fused format and is subsequently converted via `linearize_moe()` [src/llmcompressor/modeling/moe/linearize.py:63-69]().

### Repacking (`repack_moe`)
Once compression and calibration complete, quantized 2D expert weights and quantization parameters (scales/zero-points) must be re-fused back into 3D tensors for checkpoint saving and vLLM compatibility [tests/llmcompressor/modeling/test_moe_repack.py:1-23](). The `repack_moe()` function performs this inverse transformation, reshaping 2D expert layers into fused 3D parameters (`gate_up_proj` and `down_proj`) alongside their corresponding 2D quantization scale tensors (`gate_up_proj_scale` and `down_proj_scale`) [tests/llmcompressor/modeling/test_moe_repack.py:103-135]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        LD[""AutoModelForCausalLM.from_pretrained()""] --> LQM[""load_quantizable_moe()""]
        LQM --> L3D[""FusedExperts3D (Checkpoints)""]
        L3D --> LIN[""linearize_moe() / LinearExperts2D""]
        LIN --> CAL[""Calibration & Quantization (GPTQ/AWQ)""]
        CAL --> REP[""repack_moe()""]
        REP --> F3D[""Fused 3D Checkpoint (save_pretrained)""]
    end
```
Sources: [src/llmcompressor/modeling/moe/linearize.py:53-157](), [tests/llmcompressor/modeling/test_moe_repack.py:1-135](), [src/llmcompressor/modeling/moe/linear_experts.py:1-193]()

---

## 3. Conversion Mappings & Supported Architectures

`llm-compressor` maintains explicit configuration import paths and checkpoint conversion mappings in `ARCH_TO_IMPORT_PATHS` [src/llmcompressor/modeling/moe/conversion_mappings.py:23-163]().

### Supported Architectures
* **DeepSeek**: `deepseek_v3`, `deepseek_v4`, `deepseek_ocr2` [src/llmcompressor/modeling/moe/conversion_mappings.py:32-46]()
* **Qwen**: `qwen2_moe`, `qwen3_moe`, `qwen3_5_moe`, `qwen3_next` [src/llmcompressor/modeling/moe/conversion_mappings.py:147-162]()
* **GLM**: `glm4_moe`, `glm4_moe_lite`, `glm5_next`, `glm_moe_dsa` [src/llmcompressor/modeling/moe/conversion_mappings.py:59-83]()
* **Others**: `mixtral`, `jamba`, `cohere2_moe`, `llama4`, `olmoe`, `granitemoe` [src/llmcompressor/modeling/moe/conversion_mappings.py:24-134]()

### Checkpoint-Specific Overrides (`patch_moe_mappings`)
If a specific checkpoint deviates from standard architecture layouts (e.g. shipping as unfused 2D tensors when the architecture expects 3D), users can register runtime weight renamings using `patch_moe_mappings()` within a context manager [docs/developer-tutorials/add-moe-support.md:42-69]().

```python
from transformers import AutoModelForCausalLM
from transformers.core_model_loading import WeightRenaming
from llmcompressor.modeling import patch_moe_mappings
from llmcompressor.utils import load_context

with patch_moe_mappings(
    "qwen3_5_moe",
    [
        WeightRenaming(
            source_patterns=r"\.experts\.(\d+)\.gate_proj\.",
            target_patterns=r".experts.\1.gate_proj.",
        ),
    ],
):
    with load_context():
        model = AutoModelForCausalLM.from_pretrained(model_id)
```
Sources: [docs/developer-tutorials/add-moe-support.md:42-69](), [src/llmcompressor/modeling/moe/conversion_mappings.py:23-163]()

---

## 4. REAP Expert Pruning Interplay

REAP (Router-weighted Expert Activation Pruning) is a specialized pruning modifier designed to reduce the active expert footprint of MoE models by evaluating expert importance [src/llmcompressor/modifiers/pruning/reap/base.py:2-5]().

### Saliency Formulation
REAP computes an expert saliency score $S_j$ for expert $j$ by combining router gate weights $g_j$ with the L2 norm of the expert's output activations $f_j$ [src/llmcompressor/modifiers/pruning/reap/base.py:38-67]():

$$S_j = \text{mean}(g_j \cdot ||f_j||_2)$$

### Pruning and Linearization Interplay
During calibration, `REAPPruningModifier` hooks into the linearized `LinearExperts2D` modules to track activation norms across all experts [src/llmcompressor/modifiers/pruning/reap/base.py:38-67](). Once saliency scores are accumulated, the lowest-ranked experts are pruned, and model configuration metadata is updated before repacking and saving [src/llmcompressor/modifiers/pruning/reap/utils.py:206-210]().

```mermaid
graph TD
    subgraph "Execution Pipeline"
        CAL["Calibration Dataset"] --> LIN["Linearize MoE (LinearExperts2D)"]
        LIN --> HOOK["REAPSaliencyTracker Hooks"]
        HOOK --> COMP["Compute Saliency S_j = mean(g_j * ||f_j||_2)"]
        COMP --> RANK["Rank & Prune Bottom K Experts"]
        RANK --> REP["repack_moe()"]
        REP --> SAVE["save_pretrained(save_compressed=True)"]
    end
```
Sources: [src/llmcompressor/modifiers/pruning/reap/base.py:38-67](), [src/llmcompressor/modifiers/pruning/reap/utils.py:206-210](), [tests/llmcompressor/modifiers/pruning/test_reap.py:1-50]()

---

## 5. Practical Usage Patterns

### Loading and Calibration Workflow
When initializing MoE models for quantization or pruning, always wrap loading inside `load_context()` to ensure proper linearization and calibration flag propagation [docs/developer-tutorials/add-moe-support.md:15-24]().

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from llmcompressor.utils import load_context

model_id = "zai-org/GLM-4.7"
with load_context():
    model = AutoModelForCausalLM.from_pretrained(model_id, device_map="auto")
tokenizer = AutoTokenizer.from_pretrained(model_id)
```
Sources: [examples/quantizing_moe/README.md:29-37](), [docs/developer-tutorials/add-moe-support.md:15-24]()

### Recipe Specification with Ignores
Dense layers at the model's ingress (e.g. layers 0-2), gate projections, and output heads (`lm_head`) should typically be ignored or kept at higher precision to preserve semantic accuracy [examples/quantizing_moe/README.md:89-103](), [examples/quantizing_moe/glm5_example.py:30-47]().

```python
from llmcompressor.modifiers.transform.awq import AWQModifier
from llmcompressor.modifiers.quantization import QuantizationModifier

moe_ignores = [
    "model.layers.0.*",
    "model.layers.1.*",
    "model.layers.2.*",
    "lm_head",
]

recipe = [
    AWQModifier(),
    QuantizationModifier(targets="Linear", scheme="W4A16", ignore=moe_ignores)
]
```
Sources: [examples/quantizing_moe/README.md:89-103](), [examples/quantizing_moe/glm5_example.py:30-47]()

---

# Page: Multimodal Models

# Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.nav.yml](docs/.nav.yml)
- [docs/key-models/deepseek-v4/fp8-nvfp4-example.md](docs/key-models/deepseek-v4/fp8-nvfp4-example.md)
- [docs/key-models/deepseek-v4/index.md](docs/key-models/deepseek-v4/index.md)
- [docs/key-models/glm-5.3-flash/index.md](docs/key-models/glm-5.3-flash/index.md)
- [docs/key-models/hy-v3/nvfp4-fp8-example.md](docs/key-models/hy-v3/nvfp4-fp8-example.md)
- [docs/key-models/index.md](docs/key-models/index.md)
- [examples/model_free_ptq/decompress_glm53_flash.py](examples/model_free_ptq/decompress_glm53_flash.py)
- [examples/multimodal_audio/README.md](examples/multimodal_audio/README.md)
- [examples/multimodal_audio/whisper_example.py](examples/multimodal_audio/whisper_example.py)
- [examples/multimodal_vision/README.md](examples/multimodal_vision/README.md)
- [examples/multimodal_vision/README_internvl3.md](examples/multimodal_vision/README_internvl3.md)
- [examples/multimodal_vision/gemma3_example.py](examples/multimodal_vision/gemma3_example.py)
- [examples/multimodal_vision/idefics3_example.py](examples/multimodal_vision/idefics3_example.py)
- [examples/multimodal_vision/internvl3_example.py](examples/multimodal_vision/internvl3_example.py)
- [examples/multimodal_vision/llava_example.py](examples/multimodal_vision/llava_example.py)
- [examples/multimodal_vision/mistral3_chat_template.json](examples/multimodal_vision/mistral3_chat_template.json)
- [examples/multimodal_vision/mistral3_example.py](examples/multimodal_vision/mistral3_example.py)
- [examples/multimodal_vision/mllama_example.py](examples/multimodal_vision/mllama_example.py)
- [examples/multimodal_vision/phi3_vision_example.py](examples/multimodal_vision/phi3_vision_example.py)
- [examples/multimodal_vision/pixtral_example.py](examples/multimodal_vision/pixtral_example.py)
- [examples/multimodal_vision/qwen2_vl_example.py](examples/multimodal_vision/qwen2_vl_example.py)
- [examples/multimodal_vision/qwen_2_5_vl_example.py](examples/multimodal_vision/qwen_2_5_vl_example.py)
- [examples/quantization_w8a8_fp8/fp8_block_example.py](examples/quantization_w8a8_fp8/fp8_block_example.py)
- [examples/quantizing_moe/glm53_flash_example.py](examples/quantizing_moe/glm53_flash_example.py)
- [src/llmcompressor/transformers/tracing/__init__.py](src/llmcompressor/transformers/tracing/__init__.py)

</details>



## Purpose and Scope

This document covers `llm-compressor`'s support for compressing multimodal models that process multiple input modalities (vision, audio, video) in addition to text. This includes vision-language models (VLMs), audio-text models, and models with multiple encoder architectures. 

Compression of multimodal models typically involves quantizing the large language model (LLM) backbone while preserving the modality-specific encoders (vision/audio towers) and projectors at higher precision to maintain perception quality. `llm-compressor` provides specialized handling for:
- **Vision-Language Models**: Llama 4, Qwen2-VL, Qwen2.5-VL, Qwen3.5-VL, Gemma 3, Gemma 4, Phi-3 Vision, Pixtral, Idefics3, and Mllama (Llama 3.2 Vision) [examples/multimodal_vision/gemma3_example.py:10-12](), [examples/multimodal_vision/qwen_2_5_vl_example.py:18-19](), [docs/key-models/index.md:1-80]().
- **Audio-Language Models**: Whisper [examples/multimodal_audio/whisper_example.py:14-18]().
- **MoE Multimodal Models**: Qwen3.5 MoE, Qwen3.6 MoE, Kimi-K2.6, Llama 4, DeepSeek V4, GLM-5.2, and HY-V3 [docs/key-models/index.md:16-50]().
- **Modality-Specific Layer Exclusion**: Automated patterns to ignore encoders and projectors [examples/multimodal_vision/gemma3_example.py:26-30](), [examples/multimodal_vision/mllama_example.py:22-28]().
- **Custom Data Collation**: Handling heterogeneous batches containing images, audio, and text [examples/multimodal_vision/qwen_2_5_vl_example.py:69-71](), [examples/multimodal_audio/whisper_example.py:76-82]().

Sources: [examples/multimodal_vision/gemma3_example.py:10-32](), [examples/multimodal_audio/whisper_example.py:14-82](), [docs/key-models/index.md:1-80]()

---

## Multimodal Architecture Support

`llm-compressor` supports compressing the text/language components of multimodal models while preserving modality-specific encoders at full precision. The system architecture manages the flow from multimodal processors to the compression session.

### System Architecture and Entity Mapping

The following diagram bridges the natural language concepts of multimodal processing to the specific code entities used in `llm-compressor`.

Title: Multimodal Compression Data Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RAW["RawMultimodalData"]
        PROC["AutoProcessor"]
        COLLATOR["data_collator"]
    end

    subgraph "CodeEntitySpace"
        subgraph "ExcludedModules"
            ENCODER["vision_tower<br/>(re:model.vision_tower.*)"]
            PROJ["multi_modal_projector<br/>(re:.*multi_modal_projector.*)"]
        end
        subgraph "TargetedModules"
            BACKBONE["LLMDecoderLayers<br/>(Qwen2_5_VLDecoderLayer)"]
            LINEAR["LinearWeights<br/>(targets='Linear')"]
        end
    end

    subgraph "CompressionEngine"
        ONESHOT["oneshot()"]
        GPTQ["GPTQModifier"]
        QUANT["QuantizationModifier"]
    end

    RAW --> PROC
    PROC --> COLLATOR
    COLLATOR --> ONESHOT
    ONESHOT --> GPTQ
    ONESHOT --> QUANT
    GPTQ -.-> BACKBONE
    QUANT -.-> BACKBONE
    
    ENCODER -- "Matched by ignore" --> GPTQ
    PROJ -- "Matched by ignore" --> GPTQ
```

Sources: [examples/multimodal_vision/gemma3_example.py:12-32](), [examples/multimodal_vision/qwen_2_5_vl_example.py:69-93]()

### Key Implementation Patterns
1. **Processor Integration**: Unlike text-only models that use a `tokenizer`, multimodal models require an `AutoProcessor` to handle non-text features [examples/multimodal_vision/gemma3_example.py:12-12](), [examples/multimodal_audio/whisper_example.py:18-18]().
2. **Layer Exclusion**: Use regex patterns in the `recipe` to prevent the quantization of sensitive encoders. Common targets for exclusion include `vision_tower`, `multi_modal_projector`, `visual`, and `linear_attn` [examples/multimodal_vision/mllama_example.py:22-28](), [examples/multimodal_vision/gemma3_example.py:26-30](), [examples/multimodal_vision/qwen_2_5_vl_example.py:79-79]().
3. **Sequential Targeting**: For large multimodal models, specifying `sequential_targets` ensures the model is processed block-by-block to save memory. Examples include `Qwen2_5_VLDecoderLayer`, `Phi3DecoderLayer`, `DeepseekV4DecoderLayer`, or `MistralDecoderLayer` [examples/multimodal_vision/qwen_2_5_vl_example.py:92-92](), [examples/multimodal_vision/phi3_vision_example.py:88-88](), [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:126-126](), [examples/multimodal_vision/pixtral_example.py:54-54]().

Sources: [examples/multimodal_vision/phi3_vision_example.py:81-90](), [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:113-129](), [examples/multimodal_vision/qwen_2_5_vl_example.py:74-93]()

---

## Data Preprocessing and Collation

Multimodal models require specialized data preparation because the inputs are not just `input_ids`. They include `pixel_values`, `image_grid_thw`, or `input_features`.

### Vision-Language Preprocessing
For models like Qwen2.5-VL or Mllama, preprocessing involves applying the chat template through the processor which handles image tokens [examples/multimodal_vision/qwen_2_5_vl_example.py:33-62](), [examples/multimodal_vision/phi3_vision_example.py:34-45]().

**Implementation Detail**: A custom `data_collator` is often required to ensure all keys from the processor (like `images` or `videos`) are correctly converted to tensors [examples/multimodal_vision/qwen_2_5_vl_example.py:69-71](). In some cases, a manual dtype patch is needed in the collator to match the model's expected precision [examples/multimodal_vision/pixtral_example.py:27-32]().

Sources: [examples/multimodal_vision/phi3_vision_example.py:68-70](), [examples/multimodal_vision/pixtral_example.py:27-32](), [examples/multimodal_vision/qwen_2_5_vl_example.py:69-71]()

### Audio-Language Preprocessing (Whisper)
Whisper models treat the audio as the primary input. For calibration, the labels are often treated as `decoder_input_ids`.

**Whisper Data Flow**:
- Audio is sampled and processed into `input_features` [examples/multimodal_audio/whisper_example.py:54-60]().
- `labels` are mapped to `decoder_input_ids` to simulate the prefill stage during calibration [examples/multimodal_audio/whisper_example.py:63-63]().
- The `data_collator` must ensure the `input_features` match the model's `dtype` to avoid precision mismatches [examples/multimodal_audio/whisper_example.py:76-82]().

Sources: [examples/multimodal_audio/whisper_example.py:53-72]()

---

## Model-Specific Guides

### Frontier Multimodal & MoE Models
These models frequently combine multimodal inputs with Mixture of Experts (MoE) backbones.
- **DeepSeek V4**: Features HCA, CSA, and mHC projections. Quantized to a mixed format: `FP8-Block` for attention projections and `NVFP4` for MoE expert weights [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:34-62]().
- **GLM-5.2**: A mixed dense/MoE model. It uses `FP8_BLOCK` for shared attention experts and `NVFP4` for the MLP/MoE components [docs/key-models/index.md:72-78]().
- **HY-V3**: Tencent's sparse MoE model, quantized to `NVFP4` + `FP8` [docs/key-models/index.md:64-70]().
- **Llama 4**: Supports `FP8` quantization via `QuantizationModifier` [docs/key-models/index.md:55-62]().
- **Qwen3.5/3.6**: Supports both dense vision-language and sparse MoE variants. Quantization formats include `NVFP4A16` for VL and `NVFP4` for MoE [docs/key-models/index.md:16-30](), [examples/quantization_w8a8_fp8/fp8_block_example.py:7-21]().
- **Kimi-K3**: Moonshot AI's multimodal model supports `NVFP4` quantization [docs/key-models/index.md:39-45]().
- **Gemma 4**: Google's latest multimodal model supports `NVFP4`, `FP8 Block`, and `NVFP4 MoE` configurations [docs/key-models/index.md:47-53]().

### Qwen Series (Qwen2-VL, Qwen2.5-VL, Qwen3.5)
The Qwen series uses specialized conditional generation classes like `Qwen2_5_VLForConditionalGeneration` [examples/multimodal_vision/qwen_2_5_vl_example.py:18-18]().
- **Targets**: `Linear` layers in the decoder [examples/multimodal_vision/qwen_2_5_vl_example.py:76-78]().
- **Ignore**: `re:visual.*`, `re:model.visual.*`, and `re:.*mlp.gate$` for MoE variants [examples/multimodal_vision/qwen_2_5_vl_example.py:79-79](), [examples/quantization_w8a8_fp8/fp8_block_example.py:20-20]().
- **Sequential Targets**: For VL models, use `Qwen2_5_VLDecoderLayer` or `Qwen2VLDecoderLayer` [examples/multimodal_vision/qwen_2_5_vl_example.py:92-92](), [examples/multimodal_vision/qwen2_vl_example.py:98-98]().

### Mistral Large 3 & Pixtral
- **Pixtral**: Uses `MistralDecoderLayer` as sequential targets [examples/multimodal_vision/pixtral_example.py:54-54]().
- **Mistral Large 3**: Supports `FP8` quantization for high-performance serving [docs/key-models/index.md:63-70]().

Sources: [examples/multimodal_vision/gemma3_example.py:22-32](), [examples/multimodal_vision/qwen_2_5_vl_example.py:74-93](), [docs/key-models/index.md:1-80](), [examples/multimodal_vision/pixtral_example.py:36-55]()

---

## Mixture of Experts (MoE) in Multimodal Models

Quantizing multimodal MoE models (like DeepSeek V4 or Qwen3.6) requires specialized calibration to ensure all experts are updated and sensitive routing components are preserved.

Title: MoE Multimodal Calibration Entity Map
```mermaid
graph LR
subgraph "CodeEntities"
    OS["oneshot()"]
    QM["QuantizationModifier"]
    GM["GPTQModifier"]
    DC["data_collator"]
end

subgraph "MoESpecifics"
    TARGETS["targets='Linear'"]
    IGNORE["ignore=['re:.*mlp.gate$']"]
    SCHEME["scheme='NVFP4'"]
end

OS --> QM
OS --> GM
QM --> TARGETS
QM --> IGNORE
QM --> SCHEME
GM --> DC
```

Sources: [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:45-62](), [examples/quantization_w8a8_fp8/fp8_block_example.py:17-21]()

**Implementation Details**:
- **Expert Gating**: For MoE models, it is essential to ignore the `gate` layers to maintain routing accuracy. For example, Qwen3 (MoE) ignores `re:.*mlp.gate$` [examples/quantization_w8a8_fp8/fp8_block_example.py:20-20]().
- **Mixed Precision**: Combining `FP8_BLOCK` for attention and `NVFP4` for experts is a standard pattern for frontier MoE models like DeepSeek V4 [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:45-62]().

Sources: [docs/key-models/deepseek-v4/fp8-nvfp4-example.md:45-62](), [examples/quantization_w8a8_fp8/fp8_block_example.py:17-21]()

---

## Best Practices for Multimodal Compression

| Practice | Recommendation | Rationale |
|:---|:---|:---|
| **Encoder Precision** | Keep Encoders at FP16/BF16 | Vision/Audio encoders are sensitive and relatively small compared to the LLM backbone. |
| **Projector Precision** | Always Ignore Projectors | Projectors bridge modalities; quantizing them often leads to significant "hallucination" increases [examples/multimodal_vision/gemma3_example.py:29-29](). |
| **Calibration Data** | Use Modality-Specific Data | Use `flickr30k` for vision or `peoples_speech` for audio to ensure realistic multimodal embeddings [examples/multimodal_audio/whisper_example.py:24-24](). |
| **Sequential Processing** | Use `sequential_targets` | Multimodal models have high activation memory due to image tokens; block-by-block processing is essential [examples/multimodal_vision/mllama_example.py:39-39](). |
| **Processor Usage** | Pass `processor` to `oneshot` | For models like Gemma 3, passing the `processor` allows `oneshot` to handle dataset tokenization automatically [examples/multimodal_vision/gemma3_example.py:37-37](). |

Sources: [examples/multimodal_vision/gemma3_example.py:22-37](), [examples/multimodal_audio/whisper_example.py:24-30](), [examples/multimodal_vision/mllama_example.py:31-40](), [examples/multimodal_vision/qwen_2_5_vl_example.py:84-93]()

---

# Page: Large Model Handling & Distributed Compression

# Large Model Handling & Distributed Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/model_graph.jpg](docs/assets/model_graph.jpg)
- [docs/assets/seq_targets.jpg](docs/assets/seq_targets.jpg)
- [docs/assets/sequential_decoder_layers.jpg](docs/assets/sequential_decoder_layers.jpg)
- [docs/assets/sequential_onloading.jpg](docs/assets/sequential_onloading.jpg)
- [docs/guides/big_models_and_distributed/distributed_oneshot.md](docs/guides/big_models_and_distributed/distributed_oneshot.md)
- [docs/guides/big_models_and_distributed/model_loading.md](docs/guides/big_models_and_distributed/model_loading.md)
- [docs/guides/memory.md](docs/guides/memory.md)
- [docs/key-models/gemma4/fp8-block-example.md](docs/key-models/gemma4/fp8-block-example.md)
- [docs/key-models/gemma4/nvfp4-example.md](docs/key-models/gemma4/nvfp4-example.md)
- [docs/key-models/gemma4/nvfp4-moe-example.md](docs/key-models/gemma4/nvfp4-moe-example.md)
- [docs/key-models/glm-5.3-flash/nvfp4-example.md](docs/key-models/glm-5.3-flash/nvfp4-example.md)
- [docs/key-models/kimi-k3/fp8-block-example.md](docs/key-models/kimi-k3/fp8-block-example.md)
- [docs/key-models/kimi-k3/nvfp4-example.md](docs/key-models/kimi-k3/nvfp4-example.md)
- [examples/autoround/ddp/ddp_qwen3_example.py](examples/autoround/ddp/ddp_qwen3_example.py)
- [examples/autoround/ddp/ddp_qwen3_moe_example.py](examples/autoround/ddp/ddp_qwen3_moe_example.py)
- [examples/awq/llama_example_ddp.py](examples/awq/llama_example_ddp.py)
- [examples/awq/qwen3-vl-30b-a3b-Instruct-example.py](examples/awq/qwen3-vl-30b-a3b-Instruct-example.py)
- [examples/awq/qwen3_moe_example_ddp.py](examples/awq/qwen3_moe_example_ddp.py)
- [examples/awq/qwen3_next_example.py](examples/awq/qwen3_next_example.py)
- [examples/big_models_with_sequential_onloading/llama3.3_70b.py](examples/big_models_with_sequential_onloading/llama3.3_70b.py)
- [examples/big_models_with_sequential_onloading/llama3_8b_w8a8_distributed.py](examples/big_models_with_sequential_onloading/llama3_8b_w8a8_distributed.py)
- [examples/disk_offloading/README.md](examples/disk_offloading/README.md)
- [examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py](examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py)
- [examples/mtp/qwen3_8_mtp.py](examples/mtp/qwen3_8_mtp.py)
- [examples/quantization_w4a16/llama3_ddp_example.py](examples/quantization_w4a16/llama3_ddp_example.py)
- [examples/quantization_w4a4_fp4/qwen3_next_example.py](examples/quantization_w4a4_fp4/qwen3_next_example.py)
- [examples/quantization_w4a4_fp4/qwen3_vl_moe_w4a4_fp4.py](examples/quantization_w4a4_fp4/qwen3_vl_moe_w4a4_fp4.py)
- [examples/quantization_w8a8_fp8/qwen3_next_example.py](examples/quantization_w8a8_fp8/qwen3_next_example.py)
- [examples/quantization_w8a8_fp8/qwen3_vl_moe_fp8_example.py](examples/quantization_w8a8_fp8/qwen3_vl_moe_fp8_example.py)
- [examples/quantization_w8a8_int8/benchmark_smoothquant_ddp.py](examples/quantization_w8a8_int8/benchmark_smoothquant_ddp.py)
- [examples/quantization_w8a8_int8/smoothquant_ddp_example.py](examples/quantization_w8a8_int8/smoothquant_ddp_example.py)
- [examples/quantizing_moe/glm4_7_example.py](examples/quantizing_moe/glm4_7_example.py)
- [examples/quantizing_moe/mixtral_example.py](examples/quantizing_moe/mixtral_example.py)
- [examples/quantizing_moe/qwen_example.py](examples/quantizing_moe/qwen_example.py)
- [src/llmcompressor/modifiers/autoround/__init__.py](src/llmcompressor/modifiers/autoround/__init__.py)
- [src/llmcompressor/modifiers/autoround/utils.py](src/llmcompressor/modifiers/autoround/utils.py)
- [src/llmcompressor/transformers/compression/mtp.py](src/llmcompressor/transformers/compression/mtp.py)
- [src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py](src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py)
- [tests/e2e/run_vllm.py](tests/e2e/run_vllm.py)
- [tests/e2e/test_mtp.py](tests/e2e/test_mtp.py)
- [tests/llmcompressor/transformers/test_disk_offload.py](tests/llmcompressor/transformers/test_disk_offload.py)
- [tests/llmcompressor/transformers/test_dist_disk_offload.py](tests/llmcompressor/transformers/test_dist_disk_offload.py)

</details>



The `llm-compressor` library provides specialized execution pathways for optimizing Large Language Models (LLMs) that exceed the memory capacity of a single GPU or even a single CPU node. This page details memory management strategies including sequential onloading, disk offloading, data-parallel and weight-parallel distributed compression (DDP), model-free PTQ, and multi-token prediction (MTP) layer handling.

## Model Loading & Memory Management

LLM Compressor leverages the `compressed-tensors` library to handle large model offloading and memory constraints [docs/guides/big_models_and_distributed/model_loading.md:1-2](). For large models, loading via `transformers` can cause out-of-memory (OOM) errors unless proper offloading contexts are established [docs/guides/big_models_and_distributed/model_loading.md:7-19]().

### Sequential Onloading
During the `oneshot()` process, sequential onloading loads layers onto the accelerator one at a time rather than holding the entire model graph in VRAM. This is typically paired with `device_map="auto_offload"` [docs/guides/big_models_and_distributed/model_loading.md:28-29]().

### Disk Offloading
When model weights exceed available CPU RAM, disk offloading routes inactive parameters to persistent storage. This is managed using the `load_context()` context manager from `llmcompressor.utils` combined with `device_map="auto_offload"` and an explicit `offload_folder` [docs/guides/big_models_and_distributed/model_loading.md:28-42]():

```python
from llmcompressor.utils import load_context
from transformers import AutoModelForCausalLM

with load_context():
    model = AutoModelForCausalLM.from_pretrained(
        "Qwen/Qwen3-0.6B",
        device_map="auto_offload",
        max_memory={"cpu": 6e8},
        offload_folder="./offload_folder",
    )
```

Sources: [docs/guides/big_models_and_distributed/model_loading.md:1-42]()

## Distributed Oneshot & Multi-GPU Execution

To speed up calibration and compression for massive models, `llm-compressor` supports distributed oneshot execution across multiple GPUs using `torch.distributed` [docs/guides/big_models_and_distributed/distributed_oneshot.md:1-3]().

### Data-Parallel Calibration & Weight-Parallel Optimization
1. **Data-Parallel Calibration:** Each rank processes a disjoint partition of the calibration dataset. Modifiers synchronize activation statistics across ranks at layer boundaries [docs/guides/big_models_and_distributed/distributed_oneshot.md:2-90]().
2. **Weight-Parallel GPTQ Compression:** For compute-heavy algorithms like GPTQ, partial Hessians are accumulated across ranks during the forward pass. A greedy bin-packing algorithm assigns each module to a designated "owner" rank. Owner ranks compute the compressed weights and broadcast them back to all other ranks [docs/guides/big_models_and_distributed/distributed_oneshot.md:109-121]().

**Distributed GPTQ and Oneshot Architecture**
```mermaid
graph TD
    A["init_dist()"] --> B["load_context()"]
    B --> C["AutoModelForCausalLM.from_pretrained()"]
    C --> D["oneshot()"]
    
    subgraph "Data-Parallel Calibration"
        D --> E["get_rank_partition()"]
        E --> F["Forward pass on rank partition"]
        F --> G["All-reduce activation stats"]
    end

    subgraph "Weight-Parallel GPTQ Optimization"
        G --> H["Accumulate partial Hessians"]
        H --> I["Greedy bin-packing module assignment"]
        I --> J["dist.reduce(SUM) full Hessian"]
        J --> K["Owner rank compresses module"]
        K --> L["dist.broadcast compressed weights"]
    end
```
Sources: [docs/guides/big_models_and_distributed/distributed_oneshot.md:1-121]()

Sources: [docs/guides/big_models_and_distributed/distributed_oneshot.md:1-122]()

## Model-Free PTQ Pathway

The `model_free_ptq` entrypoint provides a memory-efficient pathway for quantizing models directly from `safetensors` files without instantiating the full model graph in memory [src/llmcompressor/entrypoints/model_free/__init__.py:43-56]().

### Data Flow and Implementation
- **Job Scheduling:** Shards are validated and scheduled across available devices using `estimate_job_memory()` to prevent OOMs [src/llmcompressor/entrypoints/model_free/__init__.py:80-91]().
- **Microscale Partner Resolution:** Formats like `NVFP4` or `MXFP4` require companion tensors (such as `k_proj`/`v_proj` for a `q_proj` primary) to compute global scales across shards. The `build_microscale_inverse_weight_maps()` function precomputes tensor dependencies [src/llmcompressor/entrypoints/model_free/microscale.py:72]().

**Model-Free PTQ Execution Flow**
```mermaid
graph TD
    A["model_free_ptq()"] --> B["get_checkpoint_files()"]
    B --> C["validate_safetensors_index()"]
    C --> D["_build_jobs()"]
    D --> E["exec_jobs(validate_file)"]
    E --> F["exec_jobs_dynamic(process_file)"]
    
    subgraph "Shard Processing (process_file)"
        F --> G["load_tensors_from_inverse_weight_map()"]
        G --> H["initialize_quantized_linear()"]
        H --> I["calibrate_weight()"]
        I --> J["compress_module()"]
        J --> K["save_file(compressed_shard)"]
    end
    
    K --> L["update_config()"]
    L --> M["update_safetensors_index()"]
```
Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:80-91](), [src/llmcompressor/entrypoints/model_free/process.py:107-133](), [src/llmcompressor/entrypoints/model_free/microscale.py:72]()

Sources: [src/llmcompressor/entrypoints/model_free/__init__.py:43-91](), [src/llmcompressor/entrypoints/model_free/microscale.py:72]()

## Multi-Token Prediction (MTP) Support for Large Models

Many advanced architectures (such as DeepSeek-V3, GLM-4.5/5.3, and Qwen3.5) include Multi-Token Prediction (MTP) heads or trailing prediction layers. 

### MTP Handling Workflow
1. **Config Detection:** `has_mtp_in_checkpoint(model)` checks whether the model configuration declares MTP layers [src/llmcompressor/transformers/compression/mtp.py:124-135]().
2. **Context Loading:** `load_with_mtp_model()` intercepts `from_pretrained()` calls to load supported MTP layers via Transformers' `MtpModel` and attaches them to the model instance before offloading [src/llmcompressor/transformers/compression/mtp.py:175-190]().
3. **Targeting & Saving:** Recipe targets can select MTP modules using regex patterns (e.g., `re:^mtp\.layers\.`), while `_finalize_mtp_weight_conversions()` preserves original checkpoint tensor mappings for round-trip serialization [docs/guides/big_models_and_distributed/model_loading.md:60-81]().

Sources: [docs/guides/big_models_and_distributed/model_loading.md:60-81](), [src/llmcompressor/transformers/compression/mtp.py:124-190]()

---

# Page: Multi-Token Prediction (MTP) Support

# Multi-Token Prediction (MTP) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/big_models_and_distributed/model_loading.md](docs/guides/big_models_and_distributed/model_loading.md)
- [examples/model_free_ptq/glm_5_3_mxfp4.py](examples/model_free_ptq/glm_5_3_mxfp4.py)
- [examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py](examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py)
- [examples/mtp/glm4_5_air_mtp.py](examples/mtp/glm4_5_air_mtp.py)
- [examples/mtp/glm4_7_flash_copy_mtp.py](examples/mtp/glm4_7_flash_copy_mtp.py)
- [examples/mtp/glm5_3_w4a16_fp8_mtp.py](examples/mtp/glm5_3_w4a16_fp8_mtp.py)
- [examples/mtp/qwen3_8_mtp.py](examples/mtp/qwen3_8_mtp.py)
- [src/llmcompressor/transformers/compression/mtp.py](src/llmcompressor/transformers/compression/mtp.py)
- [src/llmcompressor/transformers/compression/mtp_compat/__init__.py](src/llmcompressor/transformers/compression/mtp_compat/__init__.py)
- [src/llmcompressor/transformers/compression/mtp_compat/glm_moe_dsa_for_causal_lm.py](src/llmcompressor/transformers/compression/mtp_compat/glm_moe_dsa_for_causal_lm.py)
- [src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py](src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py)
- [tests/e2e/run_vllm.py](tests/e2e/run_vllm.py)
- [tests/e2e/test_mtp.py](tests/e2e/test_mtp.py)
- [tests/llmcompressor/transformers/compression/test_mtp_upstream.py](tests/llmcompressor/transformers/compression/test_mtp_upstream.py)

</details>



## Purpose and Scope

Multi-Token Prediction (MTP) enables speculative decoding and efficient draft-token generation by attaching secondary prediction decoder layers (such as `MtpModel`) to the model backbone. The `llm-compressor` library provides dedicated support for detecting, loading, quantizing, and round-trip saving MTP weights across architectures like DeepSeek, GLM, and Qwen.

Sources: `docs/guides/big_models_and_distributed/model_loading.md:60-81` [docs/guides/big_models_and_distributed/model_loading.md:60-81]()

---

## MTP Layer Handling During Loading and Saving

The core checkpoint and tensor handling for MTP layers resides in `src/llmcompressor/transformers/compression/mtp.py`. 

### Detection and Loading Flow
- **`has_mtp_in_checkpoint(model)`**: Inspects the text configuration for fields such as `num_mtp_layers`, `mtp_num_hidden_layers`, or `num_nextn_predict_layers` [src/llmcompressor/transformers/compression/mtp.py:124-134]().
- **`load_with_mtp_model()`**: A context manager wrapping `from_pretrained()` that intercepts model loading, identifies supported MTP layers using Transformers' `MtpModel`, and attaches them as `model.mtp` before MoE linearization and device offloading [src/llmcompressor/transformers/compression/mtp.py:175-190]().
- **`validate_mtp_copy_source()`**: Validates unquantized MTP tensors before performing naive copies, raising errors if source-quantized weights are encountered without a defined serving scheme [src/llmcompressor/transformers/compression/mtp.py:137-173]().

### Mermaid Diagram: MTP Loading & Saving Data Flow

```mermaid
graph TD
    A["AutoModelForCausalLM.from_pretrained"] --> B{"has_mtp_in_checkpoint"}
    B -- Yes --> C["load_with_mtp_model"]
    C --> D["get_mtp_config & load_mtp_model"]
    D --> E["Attach MtpModel to model.mtp"]
    B -- No --> F["Standard Backbone Load"]
    E --> G["oneshot() with QuantizationModifier"]
    G --> H["model.save_pretrained()"]
    H --> I["save_mtp_tensors_to_checkpoint"]
```
Sources: `src/llmcompressor/transformers/compression/mtp.py:1-190` [src/llmcompressor/transformers/compression/mtp.py:1-190]()

---

## Architecture Adapters: `mtp_compat` Model Wrappers

When upstream Transformers versions do not natively support specialized config layouts or round-trip weight mappings for specific MTP architectures, `llm-compressor` uses architecture adapters located under `src/llmcompressor/transformers/compression/mtp_compat/`.

### Key Components
- **`get_mtp_config(model)`**: Inspects `model.config.get_text_config().model_type` and resolves the correct adapter class from `_MTP_ADAPTERS` [src/llmcompressor/transformers/compression/mtp_compat/__init__.py:17-28]().
- **`load_mtp_model()`**: Temporarily patches the model configuration and layer conversion mappings to instantiate specialized subclasses like `GlmMoeDsaMtpModel` or `Qwen3_5MtpModel` [src/llmcompressor/transformers/compression/mtp_compat/__init__.py:30-56]().
- **`GlmMoeDsaMtpModel`**: Implements MTP configuration parsing and explicit weight renaming rules (`PrefixChange`, `WeightRenaming`) for `GlmMoeDsaForCausalLM` [src/llmcompressor/transformers/compression/mtp_compat/glm_moe_dsa_for_causal_lm.py:10-49]().
- **`Qwen3_5MtpModel`**: Manages single-layer full-attention MTP configurations and weight conversions for `Qwen3_5ForConditionalGeneration` [src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py:10-40]().

### Mermaid Diagram: MTP Compatibility Adapter Resolution

```mermaid
graph TD
    A["PreTrainedModel"] --> B["get_mtp_config"]
    B --> C{"_MTP_ADAPTERS lookup"}
    C -- "glm_moe_dsa" --> D["GlmMoeDsaMtpModel"]
    C -- "qwen3_5_text" --> E["Qwen3_5MtpModel"]
    C -- "Default" --> F["MtpModel.from_pretrained"]
    D --> G["load_mtp_model"]
    E --> G
    F --> G
```
Sources: `src/llmcompressor/transformers/compression/mtp_compat/__init__.py:1-56` [src/llmcompressor/transformers/compression/mtp_compat/__init__.py:1-56](), `src/llmcompressor/transformers/compression/mtp_compat/glm_moe_dsa_for_causal_lm.py:1-50` [src/llmcompressor/transformers/compression/mtp_compat/glm_moe_dsa_for_causal_lm.py:1-49](), `src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py:1-40` [src/llmcompressor/transformers/compression/mtp_compat/qwen3_5_for_conditional_generation.py:1-40]()

---

## MTP Workflows, Examples, and Tests

Quantizing models with MTP requires coordinating distinct quantization schemes between the backbone and the MTP decoder modules. Because MTP layers often require data-free dynamic quantization (e.g., `FP8_DYNAMIC`) while the backbone undergoes calibration-based compression (e.g., `NVFP4` or `W4A16`), `llm-compressor` uses multi-modifier recipes and independent execution pipelines.

### Example Workflows

1. **DeepSeek V3 (NVFP4 Backbone + FP8 MTP)**:
   - Uses `DeepseekV3ForCausalLM` with `load_mtp=True` [examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py:21-28]().
   - Applies separate `QuantizationModifier` instances for `backbone` (`NVFP4`) and `mtp` (`FP8_DYNAMIC`) using the `independent` pipeline [examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py:33-64]().
   - Remaps saved target names in `config.json` to correctly align `mtp.layers.` with the terminal checkpoint layer index [examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py:68-80]().

2. **GLM-5.3 (W4A16 Backbone + FP8 MTP)**:
   - Loads `GlmMoeDsaForCausalLM` with `load_mtp=True` [examples/mtp/glm5_3_w4a16_fp8_mtp.py:20-28]().
   - Targets backbone layers with `W4A16` and MTP layers with `FP8_DYNAMIC`, executing via the `independent` pipeline [examples/mtp/glm5_3_w4a16_fp8_mtp.py:35-64]().

3. **Qwen3.8 (FP8 Backbone + FP8 MTP)**:
   - Loads `Qwen3_5ForConditionalGeneration` with `load_mtp=True` [examples/mtp/qwen3_8_mtp.py:16-20]().
   - Applies a unified `FP8_DYNAMIC` scheme across language model and MTP layers [examples/mtp/qwen3_8_mtp.py:23-27]().

### End-to-End Testing (`tests/e2e/test_mtp.py`)
End-to-end tests validate that quantized MTP models successfully run inference under `vLLM` with speculative decoding enabled (`speculative_config: {"method": "mtp"}`) [tests/e2e/test_mtp.py:83-107](). Tests assert that draft tokens are successfully generated and accepted by the engine [tests/e2e/run_vllm.py:30-41]().

Sources: `examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py:1-81` [examples/mtp/deepseek_v3_nvfp4_fp8_mtp.py:1-80](), `examples/mtp/glm5_3_w4a16_fp8_mtp.py:1-86` [examples/mtp/glm5_3_w4a16_fp8_mtp.py:1-85](), `examples/mtp/qwen3_8_mtp.py:1-41` [examples/mtp/qwen3_8_mtp.py:1-40](), `tests/e2e/test_mtp.py:1-151` [tests/e2e/test_mtp.py:1-150]()

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w4a16/README.md](examples/quantization_w4a16/README.md)
- [examples/quantization_w4a16/llama3_example.py](examples/quantization_w4a16/llama3_example.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [examples/quantization_w8a8_fp8/README.md](examples/quantization_w8a8_fp8/README.md)
- [examples/quantization_w8a8_fp8/llama3_example.py](examples/quantization_w8a8_fp8/llama3_example.py)
- [examples/quantization_w8a8_int8/README.md](examples/quantization_w8a8_int8/README.md)
- [examples/quantization_w8a8_int8/llama3_example.py](examples/quantization_w8a8_int8/llama3_example.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)

</details>



The `examples/` directory in `llm-compressor` provides complete, executable scripts and guides demonstrating how to apply post-training quantization, activation smoothing, data-free conversion, and sparsification to various language and multimodal models. These examples serve as practical references for setting up recipes, preparing calibration datasets, running the `oneshot` or `model_free_ptq` entry points, and validating outputs with `vllm` and `lm_eval`.

For details, see [Examples by Quantization Format](#7.1) and [Examples by Model Family](#7.2).

Sources: [tests/examples/test_example_scripts.py:61-202](), [docs/index.md:46-83]()

---

## The Examples Directory Structure

The `examples/` tree is organized logically by quantization format, target hardware, specific model architectures, and advanced optimization workflows. The test suite (`tests/examples/test_example_scripts.py`) automatically validates these examples against expected output formats and compression flags across supported GPU backends.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLRequest["User requests quantization example<br/>for specific hardware or format"]
    end
    
    subgraph "Code Entity Space"
        Tree["examples/ directory structure"]
        TestCase["tests/examples/test_example_scripts.py<br/>TestCase namedtuple"]
        Verifier["tests.examples.test_example_scripts:<br/>verify_quantization_config()"]
    end
    
    NLRequest --> Tree
    Tree --> TestCase
    TestCase --> Verifier
```

**Sources:** [tests/examples/test_example_scripts.py:16-38](), [docs/guides/compression_schemes.md:1-90]()

### Natural Language Space to Code Entity Space: Example Execution

This diagram bridges natural language compression intent to the specific python modules and test hooks executed in the example scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserGoal["User wants to compress and validate model"]
    end
    
    subgraph "Code Entity Space"
        Loader["transformers.AutoModelForCausalLM<br/>transformers.AutoTokenizer"]
        Modifier["llmcompressor.modifiers.gptq.GPTQModifier<br/>llmcompressor.modifiers.quantization.QuantizationModifier"]
        Runner["llmcompressor.oneshot()<br/>llmcompressor.model_free_ptq()"]
        Saver["transformers.PreTrainedModel.save_pretrained()"]
    end
    
    UserGoal --> Loader
    Loader --> Modifier
    Modifier --> Runner
    Runner --> Saver
```

**Sources:** [examples/quantization_w8a8_int8/llama3_example.py:5-31](), [examples/quantization_w8a8_fp8/llama3_example.py:4-23]()

---

## 7.1. Examples by Quantization Format

Different hardware targets and performance constraints require distinct numerical formats and precision combinations. The repository provides dedicated subdirectories for integer, floating-point, microscale, and KV cache quantization schemes.

For comprehensive walk-throughs covering W8A8 INT8/FP8, W4A16, NVFP4, MXFP4/MXFP6/MXFP8, KV-cache quantization, and embedding/attention quantization examples, see [Examples by Quantization Format](#7.1).

Sources: [docs/index.md:65-81](), [docs/guides/compression_schemes.md:1-90](), [tests/examples/test_example_scripts.py:61-180]()

---

## 7.2. Examples by Model Family

Modern language models incorporate architectural variations such as Mixture of Experts (MoE), Multi-Token Prediction (MTP), multimodal vision encoders, and custom attention mechanisms (e.g., Llama, Qwen3, Gemma, DeepSeek, Kimi, and Mistral). The examples directory includes specialized scripts tailored to these architectures.

For model-specific guides covering Llama/Llama4, Qwen3 family, Gemma2/4, GLM, DeepSeek, Kimi, Mistral, Granite, InternVL, and key model reference guides, see [Examples by Model Family](#7.2).

Sources: [docs/index.md:22-45](), [tests/examples/test_example_scripts.py:81-202]()

---

# Page: Examples by Quantization Format

# Examples by Quantization Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multimodal_vision/llama4_example.py](examples/multimodal_vision/llama4_example.py)
- [examples/quantization_w4a16/README.md](examples/quantization_w4a16/README.md)
- [examples/quantization_w4a16/llama3_example.py](examples/quantization_w4a16/llama3_example.py)
- [examples/quantization_w4a16_fp4/mxfp4/llama3_example.py](examples/quantization_w4a16_fp4/mxfp4/llama3_example.py)
- [examples/quantization_w4a16_fp4/mxfp4/qwen3_example.py](examples/quantization_w4a16_fp4/mxfp4/qwen3_example.py)
- [examples/quantization_w4a16_fp4/nvfp4/llama3_example.py](examples/quantization_w4a16_fp4/nvfp4/llama3_example.py)
- [examples/quantization_w4a16_fp4/nvfp4/qwen3_example.py](examples/quantization_w4a16_fp4/nvfp4/qwen3_example.py)
- [examples/quantization_w4a4_fp4/README.md](examples/quantization_w4a4_fp4/README.md)
- [examples/quantization_w4a4_fp4/llama3_gptq_example.py](examples/quantization_w4a4_fp4/llama3_gptq_example.py)
- [examples/quantization_w4a4_fp4/llama4_example.py](examples/quantization_w4a4_fp4/llama4_example.py)
- [examples/quantization_w4a4_fp4/qwen_30b_a3b.py](examples/quantization_w4a4_fp4/qwen_30b_a3b.py)
- [examples/quantization_w4a8_fp8/llama3_example.py](examples/quantization_w4a8_fp8/llama3_example.py)
- [examples/quantization_w8a8_fp8/README.md](examples/quantization_w8a8_fp8/README.md)
- [examples/quantization_w8a8_fp8/llama3_example.py](examples/quantization_w8a8_fp8/llama3_example.py)
- [examples/quantization_w8a8_fp8/llama4_fp8_block_example.py](examples/quantization_w8a8_fp8/llama4_fp8_block_example.py)
- [examples/quantization_w8a8_int8/README.md](examples/quantization_w8a8_int8/README.md)
- [examples/quantization_w8a8_int8/llama3_example.py](examples/quantization_w8a8_int8/llama3_example.py)
- [examples/quantizing_moe/deepseek_r1_example.py](examples/quantizing_moe/deepseek_r1_example.py)
- [tests/llmcompressor/modifiers/quantization/test_kv_cache_calibration.py](tests/llmcompressor/modifiers/quantization/test_kv_cache_calibration.py)
- [tests/llmcompressor/transformers/compression/configs/weights_only_smoke_nightly.yaml](tests/llmcompressor/transformers/compression/configs/weights_only_smoke_nightly.yaml)
- [tests/llmcompressor/transformers/kv_cache/test_kv_cache.py](tests/llmcompressor/transformers/kv_cache/test_kv_cache.py)

</details>



## Purpose and Scope

This page provides concrete technical walkthroughs and code examples for applying various quantization formats supported by `llm-compressor`. It covers weight-and-activation quantization (`W8A8` INT8/FP8), weight-only quantization (`W4A16`), microscale formats (`NVFP4`, `MXFP4`, `MXFP6`, `MXFP8`), KV-cache quantization, and selective embedding/attention quantization patterns. Each subsection details the required modifier configurations, calibration pipelines, and integration patterns with `vLLM`.

---

## 1. W8A8 Quantization (INT8 & FP8)

W8A8 quantization quantizes both weights and activations to 8 bits, balancing memory reduction and compute throughput. `llm-compressor` provides two primary paths for W8A8:
1. **INT8 W8A8**: Combines activation smoothing (`SmoothQuantModifier`) with weight quantization (`GPTQModifier`) and dynamic per-token activation quantization. Supported on NVIDIA GPUs with compute capability ≥ 7.5 [examples/quantization_w8a8_int8/README.md:1-6]().
2. **FP8 W8A8**: Uses static per-channel weight quantization and dynamic per-token activation quantization (`FP8_DYNAMIC`) or block-wise FP8 scaling (`FP8_BLOCK`), typically requiring no calibration data for simple PTQ. Supported on NVIDIA GPUs with compute capability ≥ 8.9 [examples/quantization_w8a8_fp8/README.md:1-6]().

### INT8 W8A8 Pipeline Implementation

```python
from llmcompressor import oneshot
from llmcompressor.modifiers.gptq import GPTQModifier
from llmcompressor.modifiers.transform.smoothquant import SmoothQuantModifier

recipe = [
    SmoothQuantModifier(smoothing_strength=0.8),
    GPTQModifier(targets="Linear", scheme="W8A8", ignore=["lm_head"]),
]

oneshot(
    model=model,
    dataset="perfectblend",
    splits="train[:512]",
    recipe=recipe,
    max_seq_length=2048,
    num_calibration_samples=512,
)
```
*Sources: [examples/quantization_w8a8_int8/llama3_example.py:18-31]()*

### FP8 W8A8 Pipeline Implementation

```python
from llmcompressor import oneshot
from llmcompressor.modifiers.quantization import QuantizationModifier

recipe = QuantizationModifier(
    targets="Linear", scheme="FP8_DYNAMIC", ignore=["lm_head"]
)

oneshot(model=model, recipe=recipe)
```
*Sources: [examples/quantization_w8a8_fp8/llama3_example.py:17-22]()*

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["INT8SmoothQuantPipeline"] --> B["FP8DynamicPTQPipeline"]
    end
    subgraph "CodeEntitySpace"
        C["SmoothQuantModifier"] --> D["GPTQModifier"]
        E["QuantizationModifier"] --> F["oneshot"]
    end
    A --> C
    A --> D
    B --> E
    B --> F
```
*Sources: [examples/quantization_w8a8_int8/llama3_example.py:18-31](), [examples/quantization_w8a8_fp8/llama3_example.py:17-22]()*

---

## 2. W4A16 Weight Quantization

W4A16 quantization reduces model memory footprint by quantizing linear layer weights to 4-bit integers while keeping activations in high precision (`float16` or `bfloat16`). This relies on second-order error compensation via `GPTQModifier` with group-wise scaling (e.g., `group_size=128`) [examples/quantization_w4a16/README.md:1-83]().

### W4A16 Implementation Example

```python
from llmcompressor import oneshot
from llmcompressor.modifiers.gptq import GPTQModifier

recipe = GPTQModifier(targets="Linear", scheme="W4A16", ignore=["lm_head"])

oneshot(
    model=model,
    dataset="perfectblend",
    splits="train[:512]",
    recipe=recipe,
    max_seq_length=2048,
    num_calibration_samples=512,
)
```
*Sources: [examples/quantization_w4a16/llama3_example.py:15-25]()*

*Sources: [examples/quantization_w4a16/README.md:1-110](), [examples/quantization_w4a16/llama3_example.py:1-40]()*

---

## 3. NVFP4, MXFP4, MXFP6, and MXFP8 Quantization Formats

Microscale formats (`NVFP4`, `MXFP4`, `MXFP6`, `MXFP8`) utilize ultra-low bit widths with block-level or group-level scaling factors. For Mixture of Experts (MoE) architectures, `llm-compressor` handles expert calibration automatically during `oneshot()` execution by swapping standard MoE blocks with calibration wrappers [examples/quantization_w4a4_fp4/qwen_30b_a3b.py:26-32]().

### NVFP4 MoE Quantization Example

```python
from llmcompressor import oneshot
from llmcompressor.modifiers.quantization import QuantizationModifier

recipe = QuantizationModifier(
    targets="Linear", scheme="NVFP4", ignore=["lm_head", "re:.*mlp.gate$"]
)

oneshot(
    model=model,
    dataset="perfectblend",
    splits="train[:512]",
    recipe=recipe,
    max_seq_length=2048,
    num_calibration_samples=20,
    moe_calibrate_all_experts=True,
)
```
*Sources: [examples/quantization_w4a4_fp4/qwen_30b_a3b.py:21-44]()*

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MicroscaleMoEQuantization"] --> B["GlobalScaleCalibration"]
    end
    subgraph "CodeEntitySpace"
        C["QuantizationModifier"] --> D["oneshot"]
        D --> E["CalibrationQwen3MoeSparseMoeBlock"]
    end
    A --> C
    A --> D
    B --> E
```
*Sources: [examples/quantization_w4a4_fp4/qwen_30b_a3b.py:21-44]()`

---

## 4. KV-Cache Quantization

KV-cache quantization reduces memory overhead during generation by compressing keys and values stored in attention modules. This is configured by passing a `kv_cache_scheme` argument inside `QuantizationModifier` or `GPTQModifier` [tests/llmcompressor/transformers/kv_cache/test_kv_cache.py:30-40]().

### KV-Cache Configuration Schema

```python
recipe = """
quant_stage:
    quant_modifiers:
        QuantizationModifier:
            kv_cache_scheme:
                num_bits: 8
                type: "float"
                strategy: "tensor"
                dynamic: false
                symmetric: true
"""
```
*Sources: [tests/llmcompressor/transformers/kv_cache/test_kv_cache.py:30-40]()*

During model serialization or initialization, attention submodules are inspected using `is_cached_attention_module()`, which provisions `k_scale` and `v_scale` scaling attributes [tests/llmcompressor/transformers/kv_cache/test_kv_cache.py:133-140]().

*Sources: [tests/llmcompressor/transformers/kv_cache/test_kv_cache.py:1-202](), [tests/llmcompressor/modifiers/quantization/test_kv_cache_calibration.py:1-128]()*

---

## 5. Embedding and Attention Quantization Control

Certain layers—such as embedding matrices, output heads (`lm_head`), routers, and self-attention projections—are highly sensitive to quantization loss. Recipes utilize regular expressions in the `ignore` list to exclude these modules from quantization schemes [examples/multimodal_vision/llama4_example.py:61-72]().

### Selective Layer Ignoring Example

```python
recipe = GPTQModifier(
    targets="Linear",
    scheme="W4A16",
    ignore=[
        "re:.*lm_head",
        "re:.*self_attn",
        "re:.*router",
        "re:.*vision_model.*",
        "re:.*multi_modal_projector.*",
        "Llama4TextAttention",
    ],
)
```
*Sources: [examples/multimodal_vision/llama4_example.py:61-72]()*

*Sources: [examples/multimodal_vision/llama4_example.py:1-90](), [examples/quantizing_moe/deepseek_r1_example.py:1-49]()*

---

# Page: Examples by Model Family

# Examples by Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/entrypoints/convert.md](docs/guides/entrypoints/convert.md)
- [docs/key-models/gemma4/index.md](docs/key-models/gemma4/index.md)
- [docs/key-models/kimi-k2/fp8-nvfp4-example.md](docs/key-models/kimi-k2/fp8-nvfp4-example.md)
- [docs/key-models/llama4/fp8-example.md](docs/key-models/llama4/fp8-example.md)
- [docs/key-models/mistral-large-3/fp8-example.md](docs/key-models/mistral-large-3/fp8-example.md)
- [docs/key-models/mistral-large-3/index.md](docs/key-models/mistral-large-3/index.md)
- [examples/model_free_ptq/gemma4_fp8_block.py](examples/model_free_ptq/gemma4_fp8_block.py)
- [examples/multimodal_vision/gemma4_example.py](examples/multimodal_vision/gemma4_example.py)
- [examples/quantization_w4a16/qwen3_8_gptq_awq_example.py](examples/quantization_w4a16/qwen3_8_gptq_awq_example.py)
- [examples/quantization_w4a16_fp4/mxfp4/qwen3.5_example.py](examples/quantization_w4a16_fp4/mxfp4/qwen3.5_example.py)
- [examples/quantization_w4a16_fp4/nvfp4/gemma4_example.py](examples/quantization_w4a16_fp4/nvfp4/gemma4_example.py)
- [examples/quantization_w4a16_fp4/nvfp4/qwen3.5_example.py](examples/quantization_w4a16_fp4/nvfp4/qwen3.5_example.py)
- [examples/quantization_w4a4_fp4/gemma4_example.py](examples/quantization_w4a4_fp4/gemma4_example.py)
- [examples/quantization_w4a4_fp4/mellum2_example.py](examples/quantization_w4a4_fp4/mellum2_example.py)
- [examples/quantization_w4a4_fp4/qwen3_5_example.py](examples/quantization_w4a4_fp4/qwen3_5_example.py)
- [examples/quantization_w4a4_fp4/qwen3_6_example.py](examples/quantization_w4a4_fp4/qwen3_6_example.py)
- [examples/quantization_w4a4_fp4/qwen3_8_gptq_awq_example.py](examples/quantization_w4a4_fp4/qwen3_8_gptq_awq_example.py)
- [examples/quantization_w8a8_fp8/README_granite4.md](examples/quantization_w8a8_fp8/README_granite4.md)
- [examples/quantization_w8a8_fp8/gemma2_example.py](examples/quantization_w8a8_fp8/gemma2_example.py)
- [examples/quantization_w8a8_fp8/gemma4_example.py](examples/quantization_w8a8_fp8/gemma4_example.py)
- [examples/quantization_w8a8_fp8/granite4_example.py](examples/quantization_w8a8_fp8/granite4_example.py)
- [examples/quantization_w8a8_fp8/llama3.2_vision_example.py](examples/quantization_w8a8_fp8/llama3.2_vision_example.py)
- [examples/quantization_w8a8_fp8/llava1.5_example.py](examples/quantization_w8a8_fp8/llava1.5_example.py)
- [examples/quantization_w8a8_fp8/mellum2_example.py](examples/quantization_w8a8_fp8/mellum2_example.py)
- [examples/quantization_w8a8_fp8/qwen2vl_example.py](examples/quantization_w8a8_fp8/qwen2vl_example.py)
- [examples/quantization_w8a8_int8/gemma2_example.py](examples/quantization_w8a8_int8/gemma2_example.py)
- [examples/quantizing_moe/qwen_3_8_example.py](examples/quantizing_moe/qwen_3_8_example.py)
- [examples/reap_expert_pruning/hy3_25_example.py](examples/reap_expert_pruning/hy3_25_example.py)
- [experimental/mistral/README.md](experimental/mistral/README.md)

</details>



## Purpose and Scope

This page provides model-specific implementation guides and recipes for applying post-training compression using `llm-compressor`. Different model families introduce unique architectural features—such as Mixture of Experts (MoE) layouts, embedded vision encoders, gated delta-networks, custom normalization layers, or non-standard Hugging Face definitions—that require specialized targeting patterns, context managers, and preprocessing flows.

---

## 1. Qwen3, Qwen3.5, and Qwen3.6 Family

The Qwen3 family includes standard causal language models, multimodal variants (`Qwen2VLForConditionalGeneration`, `Qwen3_5ForConditionalGeneration`), and MoE variants (`Qwen3_5MoeForConditionalGeneration`) that require precise regex ignore patterns to preserve specialized components like visual encoders, `lm_head`, embedding tokens, and gated linear attention layers from microscale or low-bit quantization [examples/quantization_w4a16_fp4/nvfp4/qwen3.5_example.py:1-28] [examples/quantization_w4a4_fp4/qwen3_6_example.py:1-29].

### Key Implementation Patterns

* **MoE Linearization Context**: For MoE variants like Qwen3.6-35B or Qwen3.5-122B, model loading must be wrapped in `load_context(Qwen3_5MoeForConditionalGeneration)` to transform 3D expert weights into standard `nn.Linear` modules [examples/quantization_w4a4_fp4/qwen3_6_example.py:10-12].
* **Ignore Patterns**: Microscale formats (such as `NVFP4A16` or `NVFP4`) are incompatible with Gated DeltaNet fused projections or shared expert gates. These must be excluded via the `ignore` list [examples/quantization_w4a16_fp4/nvfp4/qwen3.5_example.py:20-28] [examples/quantization_w4a4_fp4/qwen3_6_example.py:17-29].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Model Family: Qwen3 / Qwen3.5 / Qwen3.6"]
        A["Qwen3.5-27B Conditional Generation"] --> B["Qwen3.6 MoE Variants"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["load_context(Qwen3_5MoeForConditionalGeneration)"] --> D["oneshot(...)"]
        D --> E["QuantizationModifier(targets='Linear', scheme='NVFP4')"]
        E --> F["model.save_pretrained(SAVE_DIR)"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `examples/quantization_w4a16_fp4/nvfp4/qwen3.5_example.py:1-48`
- `examples/quantization_w4a4_fp4/qwen3_6_example.py:1-47`

---

## 2. Gemma 2 and Gemma 4 Family

Gemma models utilize specific configurations for weight and activation quantization, supporting static per-channel weight quantization paired with dynamic per-token activation quantization (`FP8_DYNAMIC`, `W8A8`, or `NVFP4`) [examples/quantization_w8a8_int8/gemma2_example.py:13-16] [examples/quantization_w8a8_fp8/gemma4_example.py:20-33].

### Key Implementation Patterns

* **Gemma 2 INT8/FP8**: Standard linear layers are targeted using `GPTQModifier` or `QuantizationModifier`, while omitting `lm_head` [examples/quantization_w8a8_int8/gemma2_example.py:16-17].
* **Gemma 4 Multimodal MoE**: Gemma 4 models (e.g., `google/gemma-4-26B-A4B-it`) require `transformers>=5.5.0` and `load_context(Gemma4ForConditionalGeneration)` [examples/quantization_w4a4_fp4/gemma4_example.py:1-17]. Custom text expert modules (`SequentialGemma4TextExperts`) handle expert repacking automatically during the oneshot calibration phase [examples/quantization_w4a4_fp4/gemma4_example.py:16-23].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Model Family: Gemma 2 & Gemma 4"]
        A["google/gemma-2-2b-it"] --> B["google/gemma-4-26B-A4B-it"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["load_context(Gemma4ForConditionalGeneration)"] --> D["QuantizationModifier(scheme='NVFP4')"]
        D --> E["oneshot(model=model, dataset=ds, data_collator=data_collator)"]
        E --> F["model.save_pretrained(SAVE_DIR, save_compressed=True)"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `examples/quantization_w8a8_int8/gemma2_example.py:1-46`
- `examples/quantization_w8a8_fp8/gemma4_example.py:1-42`
- `examples/quantization_w4a4_fp4/gemma4_example.py:1-96`

---

## 3. Granite Family (Granite 4)

Granite 4 models introduce hybrid architectures combining `mamba`, standard `mlp`, and specialized MoE hybrid modules (`GraniteMoeHybridMoe`) [experimental/mistral/README.md:1-5, examples/quantization_w8a8_fp8/README_granite4.md:1-10].

### Key Implementation Patterns

* **MoE Hybrid Layer Targeting**: In `GraniteMoeHybridMoe`, the `router` must be preserved in high precision (unquantized), whereas `input_linear` and `output_linear` can be targeted for compression [examples/quantization_w8a8_fp8/README_granite4.md:1-8].
* **Linearization**: Using `load_context()` linearizes 3D expert weight tensors into standard `nn.Linear` layers at load time and restores them upon saving [examples/quantization_w8a8_fp8/README_granite4.md:7-58].

Sources:
- `examples/quantization_w8a8_fp8/README_granite4.md:1-100`

---

## 4. Mistral and Experimental Model Formats

Certain models lack standard Hugging Face definitions or use custom upstream code structures (e.g., `mistralai/Devstral-Small-2505`, `mistralai/Magistral-Small-2506`, and `mistralai/mistral-large-3`) [experimental/mistral/README.md:1-5].

### Key Implementation Patterns

* **Model-Free PTQ**: For models lacking native Hugging Face causal LM class mappings, users must rely on the `model_free_ptq` entrypoint [experimental/mistral/README.md:1-5]. This bypasses standard `AutoModelForCausalLM` tracing limitations by performing weight-only and microscale quantization directly on serialized parameter files.

Sources:
- `experimental/mistral/README.md:1-5`

---

## 5. DeepSeek, Kimi, and GLM Families

Large-scale MoE and multi-token prediction (MTP) architectures like DeepSeek and Kimi require specific handling for auxiliary routers, shared experts, and MTP verification heads.

### Key Implementation Patterns

* **Expert Pruning & Quantization Interplay**: When applying expert pruning modifiers (such as `REAPPruningModifier`) alongside quantization schemes like `NVFP4` on MoE models (e.g., Tencent Hy3), calibration must be configured with `moe_calibrate_all_experts=True` or executed via distributed ranks using `init_dist()` [examples/reap_expert_pruning/hy3_25_example.py:1-54].
* **MTP Layer Preservation**: Multi-token prediction layers must be explicitly ignored or handled through dedicated `mtp_compat` model wrappers to prevent shape mismatches during one-shot calibration and checkpoint serialization.

Sources:
- `examples/reap_expert_pruning/hy3_25_example.py:1-59`

---

## 6. InternVL and Multimodal Architectures

Multimodal vision-language models combine language backbones with vision towers (e.g., Qwen2-VL, LLaVA).

### Key Implementation Patterns

* **Vision Tower Isolation**: Vision encoders and projection layers are incompatible with standard weight-activation quantization schemes. Recipes must include ignore expressions targeting visual subsystems (e.g., `re:.*visual.*`, `re:.*vision_tower.*`) [examples/quantization_w8a8_fp8/qwen2vl_example.py:17-21] [examples/quantization_w8a8_fp8/gemma4_example.py:24-33].

Sources:
- `examples/quantization_w8a8_fp8/qwen2vl_example.py:1-40`
- `examples/quantization_w8a8_fp8/gemma4_example.py:1-42`

---

# Page: Creating Compression Recipes

# Creating Compression Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/core/events/event.py](src/llmcompressor/core/events/event.py)
- [src/llmcompressor/core/lifecycle.py](src/llmcompressor/core/lifecycle.py)
- [src/llmcompressor/core/session.py](src/llmcompressor/core/session.py)
- [src/llmcompressor/core/session_functions.py](src/llmcompressor/core/session_functions.py)
- [src/llmcompressor/recipe/__init__.py](src/llmcompressor/recipe/__init__.py)
- [src/llmcompressor/recipe/recipe.py](src/llmcompressor/recipe/recipe.py)
- [tests/llmcompressor/core/test_session_functions.py](tests/llmcompressor/core/test_session_functions.py)
- [tests/llmcompressor/recipe/test_recipe.py](tests/llmcompressor/recipe/test_recipe.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how compression recipes are defined, structured, and applied to model optimization workflows in `llm-compressor`. Compression recipes act as declarative blueprints that specify which optimization techniques, modifiers, targeting rules, and hyperparameters to apply to a model. They integrate directly with `CompressionSession` [src/llmcompressor/core/session.py:43-49]() and `CompressionLifecycle` [src/llmcompressor/core/lifecycle.py:20-31]() to orchestrate execution.

As a PARENT page, this document summarizes core recipe concepts and points to detailed child pages for technical deep-dives:
- **Recipe Format & Parsing**: See [Recipe Format & Parsing](#8.1) for details on `Recipe` [src/llmcompressor/recipe/recipe.py:28-42]`, YAML/JSON parsing, stages, metadata, and serialization.
- **Targeting Modules & Ignore Patterns**: See [Targeting Modules & Ignore Patterns](#8.2) for regex resolution, module helper utilities, sequential targets, and edge cases like MoE experts.

---

## Recipe Structure & Lifecycle Overview

Recipes are specified in YAML, JSON, or Python code (via `Recipe` and `Modifier` objects) and mapped to execution stages [src/llmcompressor/recipe/recipe.py:28-86](). The `CompressionLifecycle` class manages the initialization, event handling, and finalization of these recipe-defined modifiers [src/llmcompressor/core/lifecycle.py:20-31]().

### Recipe Architecture Mapping

The following diagram bridges natural language configuration concepts to the underlying code entities in `llmcompressor`.

```mermaid
graph TB
    subgraph "Natural Language Space"
    YAMLDoc[""YAML/JSON Recipe File""]
    StageConfig[""Stage Definition""]
    ModifierConfig[""Modifier Parameters""]
    end

    subgraph "Code Entity Space"
    RecipeCls[""Recipe (src/llmcompressor/recipe/recipe.py)""]
    ModFactory[""ModifierFactory""]
    ModBase[""Modifier Base Class""]
    Lifecycle[""CompressionLifecycle (src/llmcompressor/core/lifecycle.py)""]
    end

    YAMLDoc -->|"Recipe.create_instance()"| RecipeCls
    StageConfig -->|"Parses stages"| RecipeCls
    ModifierConfig -->|"Instantiates via"| ModFactory
    ModFactory -->|"Produces"| ModBase
    RecipeCls -->|"Holds modifiers"| Lifecycle
```

Sources:
- [src/llmcompressor/recipe/recipe.py:28-166]()
- [src/llmcompressor/core/lifecycle.py:20-115]()

---

## Recipe Formats & Parsing (Section 8.1 Linkage)

Recipes encode instructions for model modification as lists of stage-scoped modifiers [src/llmcompressor/recipe/recipe.py:28-42](). They support multiple input formats, including file paths, raw strings, Markdown code blocks, and direct lists of `Modifier` instances [src/llmcompressor/recipe/recipe.py:89-166](). 

For full details on Pydantic validation (`Recipe`), stage handling, argument overrides (`RecipeArgsInput`), and checkpoint metadata serialization, refer to [Recipe Format & Parsing](#8.1).

Sources:
- [src/llmcompressor/recipe/recipe.py:28-181]()
- [src/llmcompressor/recipe/__init__.py:10-22]()

---

## Targeting Modules & Ignore Patterns (Section 8.2 Linkage)

Modifiers use targeting rules (`targets` and `ignore`) to determine which submodules of a PyTorch model receive compression operations. Patterns support exact class names, fully-qualified module paths, and regular expressions prefixed with `re:` [tests/llmcompressor/recipe/test_recipe.py:48-71]().

### Target Resolution Architecture

The following diagram maps targeting concepts to code entity resolution paths.

```mermaid
graph TB
    subgraph "Targeting Rules"
    TargetParam[""targets (Regex / Class / Path)""]
    IgnoreParam[""ignore (Exclusions)""]
    end

    subgraph "Resolution & Matching Code Space"
    ModuleScanner[""Model Named Modules Iteration""]
    RegexMatcher[""re.match() Pattern Resolver""]
    ClassMatcher[""Module Class Name Inspection""]
    FilterCheck[""Exclusion Filter (ignore)""]
    end

    TargetParam -->|"Evaluated against"| ModuleScanner
    ModuleScanner --> RegexMatcher
    ModuleScanner --> ClassMatcher
    RegexMatcher --> FilterCheck
    ClassMatcher --> FilterCheck
    IgnoreParam -->|"Filters out"| FilterCheck
```

For detailed explanations of module helper functions, sequential target resolution, and common pitfalls such as shared embeddings or Mixture of Experts (MoE) expert targeting, see [Targeting Modules & Ignore Patterns](#8.2).

Sources:
- [src/llmcompressor/recipe/recipe.py:103-110]()
- [tests/llmcompressor/recipe/test_recipe.py:48-71]()

---

## Composition Patterns

Recipes can be combined, serialized, or dynamically generated using several built-in composition mechanisms:
- **Programmatic Modifiers**: Create recipes directly from instantiated modifiers using `Recipe.from_modifiers()` [src/llmcompressor/recipe/recipe.py:46-86]().
- **Stage Merging**: Merge multiple recipe dicts using `append_recipe_dict()` to handle sequential multi-stage execution [tests/llmcompressor/recipe/test_recipe.py:73-90]().
- **Validation**: Recipes validate modifier order dependencies (e.g., ensuring transform modifiers precede quantization modifiers) upon instantiation [tests/llmcompressor/recipe/test_recipe.py:128-211]().

Sources:
- [src/llmcompressor/recipe/recipe.py:46-86]()
- [tests/llmcompressor/recipe/test_recipe.py:73-211]()

---

# Page: Recipe Format & Parsing

# Recipe Format & Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/args/__init__.py](src/llmcompressor/args/__init__.py)
- [src/llmcompressor/args/model_arguments.py](src/llmcompressor/args/model_arguments.py)
- [src/llmcompressor/args/recipe_arguments.py](src/llmcompressor/args/recipe_arguments.py)
- [src/llmcompressor/args/utils.py](src/llmcompressor/args/utils.py)
- [src/llmcompressor/core/events/event.py](src/llmcompressor/core/events/event.py)
- [src/llmcompressor/core/lifecycle.py](src/llmcompressor/core/lifecycle.py)
- [src/llmcompressor/core/session.py](src/llmcompressor/core/session.py)
- [src/llmcompressor/core/session_functions.py](src/llmcompressor/core/session_functions.py)
- [src/llmcompressor/pytorch/model_load/helpers.py](src/llmcompressor/pytorch/model_load/helpers.py)
- [src/llmcompressor/recipe/__init__.py](src/llmcompressor/recipe/__init__.py)
- [src/llmcompressor/recipe/metadata.py](src/llmcompressor/recipe/metadata.py)
- [src/llmcompressor/recipe/recipe.py](src/llmcompressor/recipe/recipe.py)
- [src/llmcompressor/transformers/utils/helpers.py](src/llmcompressor/transformers/utils/helpers.py)
- [tests/llmcompressor/core/test_session_functions.py](tests/llmcompressor/core/test_session_functions.py)
- [tests/llmcompressor/recipe/test_recipe.py](tests/llmcompressor/recipe/test_recipe.py)
- [tests/llmcompressor/transformers/compression/recipes/smoothquant_gptq_w8a8.yaml](tests/llmcompressor/transformers/compression/recipes/smoothquant_gptq_w8a8.yaml)
- [tests/llmcompressor/transformers/compression/test_recipe_parsing.py](tests/llmcompressor/transformers/compression/test_recipe_parsing.py)

</details>



## Purpose & Scope

The recipe framework in `llm-compressor` provides a declarative and programmatic mechanism to encode instructions for modifying model weights, applying compression algorithms (such as GPTQ, AWQ, and SmoothQuant), and managing multi-stage optimization flows. This page details the core `Recipe` class, YAML and dictionary parsing mechanics, argument injection via `RecipeArguments`, metadata tracking, and serialization alongside checkpoints for downstream inference engines like vLLM.

Sources: `[src/llmcompressor/recipe/recipe.py:28-43]`, `[src/llmcompressor/recipe/__init__.py:1-22]()`

---

## 1. The `Recipe` Class & Data Model

The primary data structure for defining compression tasks is the `Recipe` class, implemented as a Pydantic `BaseModel` inside `[src/llmcompressor/recipe/recipe.py:28-43]`. Recipes encapsulate three main attributes:
- `args`: A dictionary of global arguments and hyperparameters accessible across recipe execution `[src/llmcompressor/recipe/recipe.py:39]`.
- `stage`: A string identifier representing the active execution stage name (defaulting to `"default"`) `[src/llmcompressor/recipe/recipe.py:40]`.
- `modifiers`: A list of instantiated `Modifier` objects parsed from the recipe definition `[src/llmcompressor/recipe/recipe.py:41]`.

### Core Data Structures
| Class / Type | File Location | Role |
| :--- | :--- | :--- |
| `Recipe` | `[src/llmcompressor/recipe/recipe.py:28]()` | Main Pydantic container holding `args`, `stage`, and `modifiers`. |
| `RecipeInput` | `[src/llmcompressor/recipe/__init__.py:11]()` | Union type supporting files, strings, lists of modifiers, or `Recipe` objects. |
| `RecipeStageInput` | `[src/llmcompressor/recipe/__init__.py:11]()` | Optional target stage name selector when loading multi-stage recipes. |
| `RecipeArgsInput` | `[src/llmcompressor/recipe/__init__.py:11]()` | Dictionary mapping argument overrides for template substitution. |

Sources: `[src/llmcompressor/recipe/recipe.py:28-43]`, `[src/llmcompressor/recipe/__init__.py:1-22]()`

---

## 2. Recipe Parsing & Multi-Format Support

`llm-compressor` supports multiple ways of instantiating a recipe: raw Python `Modifier` objects, YAML strings, Markdown-embedded code blocks, and paths to `.yaml`, `.yml`, `.json`, or `.md` files.

### Instantiation via `create_instance`
The `Recipe.create_instance()` method acts as the unified entry point for parsing recipe inputs `[src/llmcompressor/recipe/recipe.py:88-96]`. It inspects the input type:
1. **`Recipe` Object**: Returned directly without modification `[src/llmcompressor/recipe/recipe.py:126-128]`.
2. **`Modifier` or List of Modifiers**: Wrapped into a single `Recipe` instance via `Recipe.from_modifiers()` (`[src/llmcompressor/recipe/recipe.py:46-86]`, `[src/llmcompressor/recipe/recipe.py:130-133]`).
3. **String / File Path**: Evaluated to determine whether it is a local file path or raw text. Files ending in `.md` are parsed via `_parse_recipe_from_md`, `.json` via `json.loads()`, and YAML formats via `yaml.safe_load()` (`[src/llmcompressor/recipe/recipe.py:148-166]`).

```mermaid
graph TD
    A["Recipe.create_instance(path_or_modifiers)"] --> B{"Input Type?"}
    B -->|"Recipe instance"| C["Return direct object"]
    B -->|"Modifier or list"| D["Recipe.from_modifiers()"]
    B -->|"String or File Path"| E{"Is file path?"}
    E -->|Yes| F["Read file (.yaml/.json/.md)"]
    E -->|No| G["Treat as raw YAML/JSON string"]
    F --> H["_load_json_or_yaml_string / yaml.safe_load"]
    G --> H
    H --> I["filter_dict(obj, target_stage)"]
    I --> J["Recipe.from_dict()"]
    D --> K["Return Recipe"]
    J --> K
```
Sources: `[src/llmcompressor/recipe/recipe.py:46-181]`, `[tests/llmcompressor/recipe/test_recipe.py:21-46]()`

### Multi-Stage Parsing & Numbered Stages
Recipes can define multiple sequential or independent stages. When parsing dictionaries that contain numbered or suffixed stage keys (e.g., generated via `append_recipe_dict`), `Recipe.from_dict()` normalizes stages and instantiates the corresponding subclasses through the `ModifierFactory` `[src/llmcompressor/recipe/recipe.py:169-181]`, `[tests/llmcompressor/recipe/test_recipe.py:73-90]()`.

Sources: `[src/llmcompressor/recipe/recipe.py:169-181]`, `[tests/llmcompressor/recipe/test_recipe.py:73-90]()`

---

## 3. Recipe Arguments & CLI Integration (`RecipeArguments`)

Command-line execution and Python API entrypoints (`oneshot()`) accept argument overrides via `RecipeArguments`. These arguments support template substitution and runtime parameter configuration.

```python
# Example recipe with arguments and stage definitions
test_stage:
    quantization_modifiers:
        GPTQModifier:
            start: 0.0
            end: 2.0
            targets: ['re:.*weight']
```

The `parse_args()` utility parses command-line flags or keyword arguments, extracting `ModelArguments`, `DatasetArguments`, and `RecipeArguments` using `HfArgumentParser` (`[src/llmcompressor/args/utils.py:21-77]()`).

Sources: `[src/llmcompressor/args/utils.py:21-77]`, `[src/llmcompressor/args/recipe_arguments.py:1-1]()`

---

## 4. Metadata and State Tracking

The recipe framework maintains structured metadata classes in `[src/llmcompressor/recipe/metadata.py:1-1]()` (re-exported in `[src/llmcompressor/recipe/__init__.py:10]()`):
- `ModelMetaData`: Tracks base model architecture, revision, and source identifiers.
- `DatasetMetaData`: Encapsulates calibration dataset configuration, splits, and tokenization lengths.
- `LayerMetaData`: Records target layer paths, ignore patterns, and structural transformations.
- `ParamMetaData`: Tracks parameter-level quantization scales, zero-points, and group sizes.

Sources: `[src/llmcompressor/recipe/__init__.py:1-22]`, `[src/llmcompressor/recipe/metadata.py:1-1]()`

---

## 5. Serialization, Checkpointing, & Hugging Face Resolution

When models are compressed and saved via `model.save_pretrained()` or `ModelCompressor`, the active recipe is serialized into the output directory as `recipe.yaml` (defined by `RECIPE_FILE_NAME` in `[src/llmcompressor/transformers/utils/helpers.py:28]()`).

### Recipe Resolution Flow from Model Paths
When loading or evaluating compressed models, `llm-compressor` automatically attempts to locate and infer the recipe from local directories or Hugging Face Hub repositories using `infer_recipe_from_model_path()` (`[src/llmcompressor/transformers/utils/helpers.py:50-98]()`).

```mermaid
graph TD
    A["infer_recipe_from_model_path(model_path)"] --> B{"Is local directory or file?"}
    B -->|Yes| C["Check path for recipe.yaml"]
    C -->|Found| D["Return local recipe path"]
    C -->|NotFound| E["Return None"]
    B -->|No| F["try_to_load_from_cache(repo_id, recipe.yaml)"]
    F -->|Cached| G["Return cached recipe path"]
    F -->|Not Cached| H{"HF_HUB_OFFLINE enabled?"}
    H -->|Yes| E
    H -->|No| I["recipe_from_huggingface_model_id(hf_stub)"]
    I --> J["hf_hub_download(repo_id, recipe.yaml)"]
    J --> K["Return downloaded recipe path"]
```
Sources: `[src/llmcompressor/transformers/utils/helpers.py:28-146]`, `[src/llmcompressor/recipe/recipe.py:35-37]()`

---

# Page: Targeting Modules & Ignore Patterns

# Targeting Modules & Ignore Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/developer-tutorials/add-modifier.md](docs/developer-tutorials/add-modifier.md)
- [examples/quantization_w4a4_fp4/llama3_example.py](examples/quantization_w4a4_fp4/llama3_example.py)
- [examples/quantizing_moe/glm5_gptq_example.py](examples/quantizing_moe/glm5_gptq_example.py)
- [src/llmcompressor/core/__init__.py](src/llmcompressor/core/__init__.py)
- [src/llmcompressor/modifiers/utils/__init__.py](src/llmcompressor/modifiers/utils/__init__.py)
- [src/llmcompressor/modifiers/utils/constants.py](src/llmcompressor/modifiers/utils/constants.py)
- [src/llmcompressor/modifiers/utils/helpers.py](src/llmcompressor/modifiers/utils/helpers.py)
- [src/llmcompressor/pytorch/__init__.py](src/llmcompressor/pytorch/__init__.py)
- [src/llmcompressor/pytorch/utils/__init__.py](src/llmcompressor/pytorch/utils/__init__.py)
- [src/llmcompressor/pytorch/utils/helpers.py](src/llmcompressor/pytorch/utils/helpers.py)
- [src/llmcompressor/utils/pytorch/module.py](src/llmcompressor/utils/pytorch/module.py)
- [tests/llmcompressor/modifiers/quantization/test_sequential_targets_activation_qparams.py](tests/llmcompressor/modifiers/quantization/test_sequential_targets_activation_qparams.py)
- [tests/llmcompressor/pipelines/sequential/test_attention_trace_mask.py](tests/llmcompressor/pipelines/sequential/test_attention_trace_mask.py)
- [tests/llmcompressor/pipelines/sequential/test_glm_moe_dsa_trace.py](tests/llmcompressor/pipelines/sequential/test_glm_moe_dsa_trace.py)

</details>



## Overview and Scope

In `llm-compressor`, compression recipes (such as quantization, sparsity, or transformations) target specific subsets of a model's modules while bypassing others via ignore patterns. The targeting engine resolves user-supplied strings, class names, and regular expressions into concrete PyTorch `torch.nn.Module` instances and fully qualified module path names. 

This page details the resolution mechanics, the utility helpers in `src/llmcompressor/utils/pytorch/module.py`, how `sequential_targets` dictate layer-wise execution boundaries, and common pitfalls such as shared weight matrices (e.g., `lm_head`) and Mixture of Experts (MoE) expert routing.

Sources: [src/llmcompressor/utils/pytorch/module.py:1-93]()

---

## Module Resolution and Regex Matching

Compression modifiers like `QuantizationModifier` accept `targets` (specifying which modules to compress) and `ignore` (specifying regex patterns or class names to exclude). 

When a recipe is applied, the framework inspects the model hierarchy using `named_modules()` to match target criteria. A target can be:
1. A literal PyTorch class name (e.g., `"Linear"`).
2. A substring or regular expression matching fully qualified module names (e.g., `".*self_attn.*"`).
3. A global wildcard (`"__ALL__"` or `"*"`).

```mermaid
graph TD
    A["RecipeTargetsAndIgnore"] --> B["ModelNamedModulesExplorer"]
    B --> C{MatchClassOrRegex}
    C -->|Yes| D["TargetModuleSelected"]
    C -->|No| E{MatchIgnorePattern}
    E -->|Yes| F["ModuleIgnored"]
    E -->|No| G["ModuleSkipped"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Recipe Target Resolution Flow across Model Modules.*

Sources: [examples/quantization_w4a4_fp4/llama3_example.py:19-19](), [src/llmcompressor/utils/pytorch/module.py:84-93]()

---

## PyTorch Module Utility Helpers (`src/llmcompressor/utils/pytorch/module.py`)

The primary programmatic interface for inspecting and inferring targets resides in `src/llmcompressor/utils/pytorch/module.py`. Key functions include:

### `infer_sequential_targets`
Handles layer-wise processing boundaries by normalizing user-provided sequential targets or falling back to model-specific non-split modules [src/llmcompressor/utils/pytorch/module.py:57-79]():
- If `sequential_targets` is `None`, it calls `get_no_split_params(model)`.
- If supplied as a `str`, it wraps the string in a `list`.
- If supplied as a `list`, it returns the list as-is.

### `get_no_split_params`
Extracts decoder layer class names from Hugging Face `PreTrainedModel` configurations (`_get_no_split_modules` for Transformers < v5 or `_no_split_modules` for v5+) to prevent sharding or splitting atomic transformer blocks [src/llmcompressor/utils/pytorch/module.py:37-54](). If no split modules are defined, it returns `ALL_TARGET` (`"__ALL__"`) [src/llmcompressor/utils/pytorch/module.py:17-17]().

### `qat_active`
Iterates through `named_modules()` to determine if quantization (`torch.quantization.FakeQuantize` or `is_module_quantized`) is active anywhere within the model graph [src/llmcompressor/utils/pytorch/module.py:20-34]().

### `get_module_to_name_dict`
Constructs a reverse mapping from `torch.nn.Module` instances to their hierarchical string names, emitting a warning if shared module instances are detected [src/llmcompressor/utils/pytorch/module.py:84-93]().

Sources: [src/llmcompressor/utils/pytorch/module.py:1-93]()

---

## Sequential Targets & Subgraph Boundaries

When executing layer-wise PTQ algorithms (like GPTQ or AWQ), the pipeline partitions the model into subgraphs based on `sequential_targets`. 

```mermaid
graph TD
    A["PreTrainedModel"] --> B["infer_sequential_targets"]
    B -->|DecoderLayer| C["SubgraphPartitioning"]
    B -->|LinearTargets| D["AttentionAsBoundary"]
    C --> E["SequentialPipelineExecution"]
    D --> E

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Sequential Target Resolution and Subgraph Execution Mapping.*

Depending on whether `sequential_targets` targets high-level decoder blocks (e.g., `"LlamaDecoderLayer"`) or fine-grained primitives (e.g., `"Linear"`), attention mechanisms and non-linear blocks act as boundary markers [tests/llmcompressor/modifiers/quantization/test_sequential_targets_activation_qparams.py:49-61](). 

Sources: [tests/llmcompressor/modifiers/quantization/test_sequential_targets_activation_qparams.py:28-61](), [src/llmcompressor/utils/pytorch/module.py:57-79]()

---

## Common Pitfalls: Shared Embeddings and MoE Experts

### Shared Embeddings (`lm_head`)
A frequent pitfall in quantization recipes involves tying input and output embeddings or leaving `lm_head` unquantized while targeting all linear layers. For instance, recipes typically ignore `lm_head` to prevent output degradation [examples/quantization_w4a4_fp4/llama3_example.py:19-19]() when weights are tied (`model.lm_head.weight` shares memory with `model.model.embed_tokens.weight`). Failing to exclude tied heads can cause conflicting quantization states or runtime dtype mismatch exceptions during forward passes.

### Mixture of Experts (MoE) Models
In MoE architectures (such as DeepSeek or GLM-MoE-DSA), standard linear targeting will inadvertently miss or incorrectly group routed and shared experts unless the model has been linearized. MoE layers must be pre-processed via `linearize_moe` to expose expert MLP blocks as standard traversable modules [tests/llmcompressor/pipelines/sequential/test_glm_moe_dsa_trace.py:36-42]() so that target regexes can correctly resolve `"ExpertMLP"` or individual expert linear layers during sequential tracing [tests/llmcompressor/pipelines/sequential/test_glm_moe_dsa_trace.py:63-73]().

Sources: [examples/quantization_w4a4_fp4/llama3_example.py:19-19](), [tests/llmcompressor/pipelines/sequential/test_glm_moe_dsa_trace.py:36-73]()

---

# Page: Evaluation, Logging & Observability

# Evaluation, Logging & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/logger.py](src/llmcompressor/logger.py)
- [src/llmcompressor/utils/metric_logging.py](src/llmcompressor/utils/metric_logging.py)
- [tests/lmeval/configs/awq_nvfp4.yaml](tests/lmeval/configs/awq_nvfp4.yaml)
- [tests/lmeval/configs/int8_w8a8_dynamic_per_token.yaml](tests/lmeval/configs/int8_w8a8_dynamic_per_token.yaml)
- [tests/lmeval/configs/w4a16_actorder_weight.yaml](tests/lmeval/configs/w4a16_actorder_weight.yaml)
- [tests/lmeval/configs/w4a16_awq_sym.yaml](tests/lmeval/configs/w4a16_awq_sym.yaml)
- [tests/lmeval/configs/w4a16_gptq.yaml](tests/lmeval/configs/w4a16_gptq.yaml)
- [tests/lmeval/configs/w4a4_nvfp4.yaml](tests/lmeval/configs/w4a4_nvfp4.yaml)
- [tests/lmeval/vl_configs/vl_fp8_dynamic_per_token.yaml](tests/lmeval/vl_configs/vl_fp8_dynamic_per_token.yaml)
- [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml](tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml)
- [tests/lmeval/vl_configs/vl_nvfp4_fp8.yaml](tests/lmeval/vl_configs/vl_nvfp4_fp8.yaml)
- [tests/lmeval/vl_configs/vl_w4a16_actorder_weight.yaml](tests/lmeval/vl_configs/vl_w4a16_actorder_weight.yaml)
- [tests/unit/test_logger.py](tests/unit/test_logger.py)

</details>



## Purpose and Scope

This parent page provides a high-level overview of how `llm-compressor` measures compressed model accuracy, monitors runtime resource usage during optimization, and tracks performance across benchmarks. The observability and evaluation subsystem ensures that compressed models retain high fidelity against their base counterparts while providing rich telemetry for debugging and profiling.

For detailed information on each sub-topic, refer to the child pages:
- [Model Evaluation & Metrics](#9.1) — Accuracy assessment using `lm_eval`, recovery thresholds, caching, and vLLM-backed validation.
- [Logging & Monitoring](#9.2) — Loguru configuration, `CompressionLogger` telemetry, GPU memory tracking, and performance measurement.
- [Benchmarks & Research Notes](#9.3) — Performance profiling benchmarks and research accuracy sweep artifacts.

---

## Model Evaluation & Metrics

Validating model quality post-compression is critical to ensure that techniques like quantization or sparsity do not degrade downstream task accuracy. The evaluation framework automates comparison against uncompressed base models using `lm-evaluation-harness` and enforces strict recovery thresholds.

### Evaluation & Recovery Workflow

The following diagram bridges the natural language concepts of accuracy validation to their corresponding code entities in the test suite:

**Evaluation Code Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A[""Base Model Evaluation""] --> B[""Compressed Model Evaluation""]
        B --> C[""Recovery Ratio Check""]
    end

    subgraph "CodeEntitySpace"
        D[""TestLmmEval.test_lm_eval()""] --> E[""_eval_base_model()""]
        E --> F[""_eval_compressed_model()""]
        F --> G[""_validate_recovery()""]
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
**Sources:** [tests/lmeval/test_lmeval.py:153-187](), [tests/lmeval/test_lmeval.py:221-308]()

For a comprehensive guide on setting up evaluation configs, using cached results, and running multimodal evaluations, see [Model Evaluation & Metrics](#9.1).

---

## Logging & Monitoring

During the compression and optimization loop (such as GPTQ or AWQ calibration), tracking resource consumption, layer-wise error (SQNR), and execution time is essential for diagnosing bottlenecks and memory pressure.

### Telemetry & Logging Architecture

The following diagram maps logging and monitoring concepts to their implementation in the codebase:

**Logging Code Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        H[""Console Logging""] --> I[""Metrics Telemetry""]
        I --> J[""GPU Memory Tracking""]
    end

    subgraph "CodeEntitySpace"
        K[""configure_logger()""] --> L[""LoggerConfig""]
        L --> M[""CompressionLogger""]
        M --> N[""_get_visible_devices()""]
    end

    H -.-> K
    I -.-> M
    J -.-> N
```
**Sources:** [src/llmcompressor/logger.py:65-76](), [src/llmcompressor/utils/metric_logging.py:18-37]()

For detailed documentation on configuring `loguru`, parsing structured logs, tracking device memory, and measuring optimization runtimes, see [Logging & Monitoring](#9.2).

---

## Benchmarks & Research Notes

The codebase includes specialized benchmarking scripts and research artifacts to measure subgraph execution overhead, tracing efficiency, and experimental accuracy sweeps across model families.

For details on the `benchmarks/` directory (such as subgraph tracing benchmarks) and research sweep documentation, see [Benchmarks & Research Notes](#9.3).

---

# Page: Model Evaluation & Metrics

# Model Evaluation & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/e2e_utils.py](tests/e2e/e2e_utils.py)
- [tests/e2e/moe_configs/fp8_dynamic_moe.yaml](tests/e2e/moe_configs/fp8_dynamic_moe.yaml)
- [tests/e2e/recipes/NVFP4_FP8/recipe_moe_nvfp4_fp8_rtn.yaml](tests/e2e/recipes/NVFP4_FP8/recipe_moe_nvfp4_fp8_rtn.yaml)
- [tests/e2e/test_vllm.py](tests/e2e/test_vllm.py)
- [tests/lmeval/configs/awq_nvfp4.yaml](tests/lmeval/configs/awq_nvfp4.yaml)
- [tests/lmeval/configs/fp8_block.yaml](tests/lmeval/configs/fp8_block.yaml)
- [tests/lmeval/configs/fp8_dynamic_per_token.yaml](tests/lmeval/configs/fp8_dynamic_per_token.yaml)
- [tests/lmeval/configs/fp8_static_per_tensor.yaml](tests/lmeval/configs/fp8_static_per_tensor.yaml)
- [tests/lmeval/configs/int8_w8a8_dynamic_per_token.yaml](tests/lmeval/configs/int8_w8a8_dynamic_per_token.yaml)
- [tests/lmeval/configs/qwen36_nvfp4_fp8.yaml](tests/lmeval/configs/qwen36_nvfp4_fp8.yaml)
- [tests/lmeval/configs/w4a16_actorder_weight.yaml](tests/lmeval/configs/w4a16_actorder_weight.yaml)
- [tests/lmeval/configs/w4a16_awq_sym.yaml](tests/lmeval/configs/w4a16_awq_sym.yaml)
- [tests/lmeval/configs/w4a16_gptq.yaml](tests/lmeval/configs/w4a16_gptq.yaml)
- [tests/lmeval/configs/w4a4_nvfp4.yaml](tests/lmeval/configs/w4a4_nvfp4.yaml)
- [tests/lmeval/distributed_configs/model_free_ptq_fp8_dynamic.yaml](tests/lmeval/distributed_configs/model_free_ptq_fp8_dynamic.yaml)
- [tests/lmeval/distributed_configs/nvfp4_qmod.yaml](tests/lmeval/distributed_configs/nvfp4_qmod.yaml)
- [tests/lmeval/distributed_configs/qwen36_nvfp4_fp8.yaml](tests/lmeval/distributed_configs/qwen36_nvfp4_fp8.yaml)
- [tests/lmeval/distributed_configs/w4a16_awq.yaml](tests/lmeval/distributed_configs/w4a16_awq.yaml)
- [tests/lmeval/distributed_configs/w4a16_gptq.yaml](tests/lmeval/distributed_configs/w4a16_gptq.yaml)
- [tests/lmeval/run_lmeval.py](tests/lmeval/run_lmeval.py)
- [tests/lmeval/test_lmeval.py](tests/lmeval/test_lmeval.py)
- [tests/lmeval/vl_configs/vl_fp8_dynamic_per_token.yaml](tests/lmeval/vl_configs/vl_fp8_dynamic_per_token.yaml)
- [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml](tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml)
- [tests/lmeval/vl_configs/vl_nvfp4_fp8.yaml](tests/lmeval/vl_configs/vl_nvfp4_fp8.yaml)
- [tests/lmeval/vl_configs/vl_w4a16_actorder_weight.yaml](tests/lmeval/vl_configs/vl_w4a16_actorder_weight.yaml)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Purpose and Scope

This document covers the model evaluation infrastructure in `llm-compressor`, which validates the accuracy and quality of compressed models through multiple measurement approaches. The evaluation system provides:

1. **LM Eval Integration** - Automated accuracy testing using the `lm-evaluation-harness` library with recovery-based validation [tests/lmeval/test_lmeval.py:77-102]().
2. **Recovery Thresholds** - Validation logic that ensures compressed models maintain a specified percentage of the base model's performance [tests/lmeval/test_lmeval.py:25-46]().
3. **vLLM Integration Testing** - End-to-end testing that validates compressed models work correctly with the vLLM inference engine by running them in isolated Python environments [tests/e2e/test_vllm.py:62-77]().
4. **LM Eval Caching** - CSV-based caching system to avoid redundant base model evaluations across test runs [tests/testing_utils.py:20-27]().
5. **Multimodal Evaluation** - Support for vision-language model assessment using specialized tasks like `chartqa` and specific model classes like `Qwen3VLForConditionalGeneration` [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:1-19]().
6. **Distributed Validation** - DDP smoke tests that verify cross-rank synchronization of statistics (observers, Hessians, activation scales) produces weights identical to single-GPU runs [tests/e2e/e2e_utils.py:184-202]().

Sources: [tests/lmeval/test_lmeval.py:25-102](), [tests/e2e/test_vllm.py:62-77](), [tests/testing_utils.py:20-27](), [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:1-19]()

---

## LM Eval Integration

### Overview

The `TestLMEval` class provides automated accuracy testing using the `lm_eval` library. Tests compare compressed model performance against the base (uncompressed) model using **recovery-based validation**, which ensures compressed models retain a minimum percentage of the original model's accuracy [tests/lmeval/test_lmeval.py:77-102]().

### Evaluation Workflow

The following diagram bridges the natural language evaluation concepts to the concrete code entities in `tests/lmeval/test_lmeval.py`, `tests/lmeval/run_lmeval.py`, and `tests/e2e/e2e_utils.py`.

**Evaluation Data Flow**
```mermaid
graph TB
    subgraph "Test Orchestration"
        CONFIG["TestConfig (BaseTestConfig)"]
        TEST_CLASS["TestLMEval (Class)"]
        SETUP["set_up()"]
        MAIN_TEST["test_lm_eval()"]
        
        CONFIG --> SETUP
        SETUP --> MAIN_TEST
    end
    
    subgraph "Execution Pipeline"
        BASE_EVAL["_eval_base_model()"]
        COMPRESS["run_oneshot_for_e2e_testing()"]
        SAVE["save_model_and_processor()"]
        COMP_EVAL["_eval_compressed_model()"]
        VALIDATE["_validate_recovery()"]
        
        MAIN_TEST --> BASE_EVAL
        BASE_EVAL --> COMPRESS
        COMPRESS --> SAVE
        SAVE --> COMP_EVAL
        COMP_EVAL --> VALIDATE
    end
    
    subgraph "External Integration"
        LM_SIMPLE["lm_eval.simple_evaluate()"]
        HF_LOAD["load_model()"]
        ONESHOT["llmcompressor.oneshot()"]
        
        BASE_EVAL --> LM_SIMPLE
        COMP_EVAL --> LM_SIMPLE
        COMPRESS --> HF_LOAD
        COMPRESS --> ONESHOT
    end
```
Sources: [tests/lmeval/test_lmeval.py:104-187](), [tests/lmeval/run_lmeval.py:27-68](), [tests/e2e/e2e_utils.py:78-181]()

### TestLMEval Class Structure

The `TestLMEval` class is the core evaluation driver, implemented as a pytest parameterized test that reads configuration from YAML files [tests/lmeval/test_lmeval.py:73-102]().

| Method | Purpose | Key Operations |
| :--- | :--- | :--- |
| `set_up()` | Initialize test configuration | Parse YAML, set seeds, validate `VLLM_PYTHON_ENV` [tests/lmeval/test_lmeval.py:104-152]() |
| `test_lm_eval()` | Main test orchestration | Evaluate base → compress → evaluate compressed → validate recovery [tests/lmeval/test_lmeval.py:162-187]() |
| `_eval_base_model()` | Evaluate uncompressed model | Call `_eval_model` with `@cached_lm_eval_run` [tests/lmeval/test_lmeval.py:158-160]() |
| `_eval_compressed_model()` | Evaluate compressed model | Call `_eval_model` on the saved directory [tests/lmeval/test_lmeval.py:214-219]() |
| `_validate_recovery()` | Recovery threshold validation | Compare compressed vs base, enforce thresholds [tests/lmeval/test_lmeval.py:221-308]() |
| `_check_absolute_warnings()` | Optional absolute metric check | Log warnings if metrics are below specific targets [tests/lmeval/test_lmeval.py:309-342]() |

Sources: [tests/lmeval/test_lmeval.py:73-342]()

### Configuration Format

Evaluation tests are configured via YAML files following the `TestConfig` pydantic model, which extends `BaseTestConfig` [tests/lmeval/test_lmeval.py:48-63]().

```yaml
cadence: ["nightly", "weekly"]       # Test frequency [tests/lmeval/configs/w4a16_awq_sym.yaml:1]
model: meta-llama/Meta-Llama-3-8B-Instruct
recipe: tests/e2e/recipes/WNA16/recipe_w4a16_awq_sym.yaml
dataset_id: perfectblend
dataset_split: "train[:512]"
seed: 100

lmeval:
  model: "vllm"                      # Backend for evaluation [tests/lmeval/test_lmeval.py:26]
  task: "gsm8k"                      # Evaluation task [tests/lmeval/test_lmeval.py:29]
  num_fewshot: 5
  limit: 1000
  # Recovery testing thresholds [tests/lmeval/configs/w4a16_awq_sym.yaml:8-11]
  recovery_threshold:
    exact_match,strict-match: 0.91
  # Optional absolute metrics for warnings [tests/lmeval/configs/w4a16_awq_sym.yaml:12-14]
  metrics:
    exact_match,flexible-extract: 0.69
```
Sources: [tests/lmeval/test_lmeval.py:25-63](), [tests/lmeval/configs/w4a16_awq_sym.yaml:1-14]()

---

## Recovery Threshold Testing

Recovery testing is the default validation mode. It ensures the compressed model retains a minimum percentage of the original accuracy [tests/lmeval/test_lmeval.py:34-36]().

### Recovery Logic

The recovery calculation logic in `_validate_recovery` handles "higher is better" metrics by default [tests/lmeval/test_lmeval.py:42-42]().

```python
# Logic from tests/lmeval/test_lmeval.py:270-273
# Standard accuracy recovery: higher_is_better must be True
recovery = compressed_val / base_val
```

Sources: [tests/lmeval/test_lmeval.py:42-46](), [tests/lmeval/test_lmeval.py:270-273]()

### Validation Flow

**Metric Validation Logic**
```mermaid
graph LR
    subgraph "Metric Inputs"
        BASE["Base Metric Value"]
        COMP["Compressed Metric Value"]
        HIB["higher_is_better (Bool)"]
    end
    
    subgraph "Recovery Calculation"
        CALC_RECOVERY["_validate_recovery()"]
        RATIO["Ratio Calculation"]
        
        BASE --> RATIO
        COMP --> RATIO
        HIB --> RATIO
    end
    
    subgraph "Decision"
        THRESH["recovery_threshold"]
        CHECK["recovery >= threshold"]
        RESULT["Pass / Fail"]
        
        RATIO --> CHECK
        THRESH --> CHECK
        CHECK --> RESULT
    end
```
Sources: [tests/lmeval/test_lmeval.py:42-46](), [tests/lmeval/test_lmeval.py:221-308]()

---

## LM Eval Caching

### Overview

To avoid redundant evaluations of base models, `llm-compressor` implements a CSV-based caching system [tests/testing_utils.py:20-27](). Since base model performance is static for a given model ID and task, caching enables significantly faster CI/CD cycles.

### Cache Implementation Details

* **LMEVAL_CACHE_DIR**: Directory where evaluation results are stored (default: `.lmeval_cache`) [tests/testing_utils.py:25]().
* **LMEVAL_CACHE_FILE**: The specific CSV file (`cache.csv`) containing historical results [tests/testing_utils.py:26]().
* **Environment Controls**: Caching can be disabled by setting `DISABLE_LMEVAL_CACHE=1` [tests/testing_utils.py:20-24]().

Sources: [tests/testing_utils.py:20-27]()

---

## End-to-End vLLM Validation

The library validates that compressed models are compatible with vLLM by executing a separate inference process.

### vLLM Test Orchestration

This diagram bridges the high-level test workflow of model saving and execution to the code entities in `tests/e2e/test_vllm.py` and `tests/e2e/e2e_utils.py`.

**vLLM Test Orchestration Flow**
```mermaid
graph TD
    subgraph "Preparation"
        VLLM_TEST["TestvLLM (Class)"]
        COMP_MOD["compress_model()"]
        SAVE_MOD["run_oneshot_for_e2e_testing()"]
        
        VLLM_TEST --> COMP_MOD
        COMP_MOD --> SAVE_MOD
    end

    subgraph "Environment Handoff"
        RUN_VLLM["_run_vllm()"]
        ENV_VAR["VLLM_PYTHON_ENV"]
        SUBPROC["subprocess.run()"]
        
        SAVE_MOD --> RUN_VLLM
        RUN_VLLM --> ENV_VAR
        ENV_VAR --> SUBPROC
    end

    subgraph "Verification"
        PROMPTS["SANITY_PROMPTS"]
        VLLM_OUTPUT["vLLM Generated Text"]
        
        SUBPROC --> PROMPTS
        PROMPTS --> VLLM_OUTPUT
    end
```
Sources: [tests/e2e/test_vllm.py:37-46](), [tests/e2e/test_vllm.py:62-145](), [tests/e2e/e2e_utils.py:78-181]()

### Key vLLM Test Entities

| Entity | Purpose | Logic |
| :--- | :--- | :--- |
| `TestvLLM` | Main E2E test suite | Orchestrates oneshot compression followed by vLLM serving check [tests/e2e/test_vllm.py:62-77]() |
| `VLLM_PYTHON_ENV` | Environment Isolation | Points to a Python binary with vLLM installed to avoid dependency conflicts [tests/e2e/test_vllm.py:30-33]() |
| `_run_vllm` | Inference execution | Spawns vLLM in a subprocess to verify the model loads and generates text [tests/e2e/test_vllm.py:174-182]() |
| `SANITY_PROMPTS` | Functional Check | A list of simple prompts and expected lowercase keywords to verify generation quality [tests/e2e/test_vllm.py:37-46]() |

Sources: [tests/e2e/test_vllm.py:25-182]()

---

## Multimodal Evaluation

Evaluation extends to Vision-Language Models (VLMs) by utilizing specialized `model_class` settings and VLM-specific evaluation tasks [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:1-19]().

### VLM Configuration Features
* **Model Class**: Use specific VLM classes like `Qwen3VLForConditionalGeneration` [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:3]().
* **Calibration Datasets**: Specialized datasets like `neuralmagic/calibration` with the `LLM` config [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:5-6]().
* **Tasks**: Visual QA tasks such as `chartqa` [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:12]().
* **Context Length**: Large `max_model_len` (e.g., 128,000) to accommodate visual embeddings [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:8]().

Sources: [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml:1-19]()

---

## Configuration-Driven Testing

### Cadence and Markers

Tests are filtered by a `cadence` field in the YAML configuration to manage computational resources [tests/testing_utils.py:39-44]().
* **commit**: Run on every PR/push [tests/testing_utils.py:39-41]().
* **nightly**: Standard regression suite [tests/testing_utils.py:39-41]().
* **weekly**: Extensive evaluations (e.g., large model conversions).
* **release**: Runs all tests regardless of individual cadence [tests/testing_utils.py:42-44]().

Sources: [tests/testing_utils.py:39-44]()

### GPU Requirements

Evaluation tests use the `@requires_gpu` decorator to ensure hardware availability before execution, typically requiring at least 1 GPU [tests/lmeval/test_lmeval.py:73]().

```python
# From tests/lmeval/test_lmeval.py
@requires_gpu(1)
@pytest.mark.parametrize(...)
class TestLMEval:
    # Logic for LM evaluation
```

Sources: [tests/lmeval/test_lmeval.py:73-77]()

---

# Page: Logging & Monitoring

# Logging & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/logger.py](src/llmcompressor/logger.py)
- [src/llmcompressor/utils/metric_logging.py](src/llmcompressor/utils/metric_logging.py)
- [tests/llmcompressor/pipelines/sequential/test_log_sequential_error.py](tests/llmcompressor/pipelines/sequential/test_log_sequential_error.py)
- [tests/unit/test_logger.py](tests/unit/test_logger.py)

</details>



Configure logging with `loguru`, `CompressionLogger` metrics, GPU memory tracking, SQNR sequential error logging, and performance measurement.

LLM Compressor provides a comprehensive logging and monitoring system built on the `loguru` library, enabling detailed tracking of compression workflows, accelerator resource usage, sequential quantization error, and performance metrics. This system supports both console and file-based logging with configurable levels and formats, as well as specialized metrics collection for compression operations.

---

## Logging Architecture

The logging system is built around three core components: a centralized logger configuration system, a metrics logging subsystem, and hardware monitoring utilities that support both NVIDIA and AMD GPUs via `torch.accelerator`.

```mermaid
graph TB
    subgraph "Logging_Configuration"
        ENV["Environment Variables<br/>LLM_COMPRESSOR_LOG_*"]
        CONFIG["LoggerConfig<br/>dataclass"]
        CONFIGURE["configure_logger()<br/>function"]
    end
    
    subgraph "Core_Logger"
        LOGURU["loguru.logger<br/>singleton"]
        CONSOLE["Console Handler<br/>stdout"]
        FILE["File Handler<br/>JSON serialized"]
    end
    
    subgraph "Log_Levels"
        DEBUG["DEBUG"]
        INFO["INFO"]
        WARNING["WARNING"]
        ERROR["ERROR"]
        METRIC["METRIC (custom)<br/>level 38"]
    end
    
    subgraph "Metrics_Collection"
        COMP_LOGGER["CompressionLogger<br/>context manager"]
        ACC_MON["Accelerator Monitor<br/>_get_visible_devices()"]
    end
    
    subgraph "Consumers"
        ONESHOT["oneshot() Entrypoint"]
        MODIFIERS["Modifiers<br/>GPTQ/AWQ/SparseGPT"]
        PIPELINE["Calibration Pipeline"]
    end
    
    ENV --> CONFIGURE
    CONFIG --> CONFIGURE
    CONFIGURE --> LOGURU
    
    LOGURU --> CONSOLE
    LOGURU --> FILE
    
    LOGURU --> DEBUG
    LOGURU --> INFO
    LOGURU --> WARNING
    LOGURU --> ERROR
    LOGURU --> METRIC
    
    METRIC --> COMP_LOGGER
    COMP_LOGGER --> ACC_MON
    
    ONESHOT --> LOGURU
    MODIFIERS --> COMP_LOGGER
    PIPELINE --> LOGURU
```

**Diagram: Logging System Architecture**

Sources: [src/llmcompressor/logger.py:1-44](), [src/llmcompressor/utils/metric_logging.py:1-15]()

The system uses a singleton `loguru.logger` instance configured through `configure_logger()` [src/llmcompressor/logger.py:65-130](), which accepts programmatic configuration via `LoggerConfig` [src/llmcompressor/logger.py:52-59]() and environment variable overrides. The logger supports standard log levels plus a custom `METRIC` level for structured metrics output [src/llmcompressor/logger.py:98-100]().

---

## Logger Configuration

### LoggerConfig Dataclass

The `LoggerConfig` dataclass defines all configuration parameters for the logging system:

```mermaid
classDiagram
    class LoggerConfig {
        +bool disabled
        +Optional[str] console_log_level
        +Optional[str] log_file
        +Optional[str] log_file_level
        +bool metrics_disabled
        +Optional[int] rank
    }
    
    class configure_logger {
        +LoggerConfig logger_config
        +void return
    }
    
    class logger {
        <<singleton>>
        +debug(message)
        +info(message)
        +warning(message)
        +error(message)
        +log(level, message)
        +bind(log_once)
    }
    
    configure_logger --> LoggerConfig : "uses"
    configure_logger --> logger : "configures"
```

**Diagram: Logger Configuration Classes**

Sources: [src/llmcompressor/logger.py:52-59]()

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `disabled` | `bool` | `False` | Completely disable logging |
| `console_log_level` | `str \| None` | `"INFO"` | Log level for console output |
| `log_file` | `str \| None` | `None` | Path to log file |
| `log_file_level` | `str \| None` | `None` | Log level for file output |
| `metrics_disabled` | `bool` | `False` | Disable metrics logging |
| `rank` | `int \| None` | `None` | Distributed rank for multi-GPU logging |

Sources: [src/llmcompressor/logger.py:52-59]()

### Environment Variables

Environment variables take precedence over programmatic configuration passed to `configure_logger` [src/llmcompressor/logger.py:78-87]():

| Environment Variable | Type | Description |
|---------------------|------|-------------|
| `LLM_COMPRESSOR_LOG_DISABLED` | `bool` | Disable all logging (default: `False`) |
| `LLM_COMPRESSOR_LOG_LEVEL` | `str` | Console log level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) |
| `LLM_COMPRESSOR_LOG_FILE` | `str` | Path to log file (default: `None`) |
| `LLM_COMPRESSOR_LOG_FILE_LEVEL` | `str` | File log level (default: `INFO` if file set) |

Sources: [src/llmcompressor/logger.py:78-87]()

---

## Console and File Logging

### Console Logging

Console logs are output to `sys.stdout` with a human-readable format [src/llmcompressor/logger.py:109-114](). If the `rank` is provided (e.g., in distributed settings), the format is prefixed with the device rank using `dist.get_rank()` [src/llmcompressor/logger.py:104-106]().

```python
# Default Format
format = "{time:YYYY-MM-DDTHH:mm:ss.SSSS} | {function} | {level} - {message}"

# Distributed Format
if logger_config.rank is not None:
    logger.configure(extra={"rank": dist.get_rank()})
    format = "[Rank {extra[rank]}] " + format
```

Sources: [src/llmcompressor/logger.py:103-114]()

### File Logging

File logs are serialized as JSON for easier parsing and structured querying [src/llmcompressor/logger.py:123](). This is enabled by setting `serialize=True` in the loguru handler. If no file is specified but a file level is, it defaults to `llm-compressor.log` [src/llmcompressor/logger.py:117]().

Sources: [src/llmcompressor/logger.py:116-125]()

### Log Once Support

The system supports logging messages only once using the `log_once` binding via the `support_log_once` filter [src/llmcompressor/logger.py:132-153](). This prevents spamming the console with identical warnings or info messages during iterative processes like calibration.

```python
logger.bind(log_once=True).info("This will only log once")
logger.bind(log_once=True).info("This will only log once")  # Skipped
```

Sources: [src/llmcompressor/logger.py:132-153]()

---

## Metrics Logging & Performance Measurement

### Custom METRIC Log Level

The system defines a custom `METRIC` log level (level 38) for structured metrics output, allowing users to filter for performance and accuracy data specifically [src/llmcompressor/logger.py:98-100]().

```python
logger.level("METRIC", no=38, color="<yellow>", icon="📈")
```

Sources: [src/llmcompressor/logger.py:98-100]()

### CompressionLogger Context Manager

The `CompressionLogger` class tracks runtime, error/loss, and accelerator memory usage during compression operations [src/llmcompressor/utils/metric_logging.py:18-64](). It uses `torch.accelerator` to remain hardware-agnostic, supporting both NVIDIA and AMD GPUs [src/llmcompressor/utils/metric_logging.py:51-64]().

```mermaid
sequenceDiagram
    participant Mod as "Modifier (e.g. GPTQ)"
    participant CL as "CompressionLogger"
    participant Acc as "torch.accelerator"
    participant Logger as "loguru.logger"
    
    Mod->>CL: "__enter__()"
    CL->>CL: "start_tick = time.time()"
    
    Note over Mod: "Compression algorithm execution"
    
    Mod->>CL: "set_results(name='GPTQ', loss=0.05)"
    
    Mod->>CL: "__exit__()"
    CL->>CL: "stop_tick = time.time()"
    CL->>Logger: "METRIC: time 12.34s"
    CL->>Logger: "METRIC: error 0.05"
    
    CL->>Acc: "max_memory_allocated(device_id)"
    CL->>Acc: "get_memory_info(device_id)"
    CL->>Logger: "METRIC: Accelerator device_id | usage: % | total memory: Gb"
```

**Diagram: CompressionLogger Execution Flow**

Sources: [src/llmcompressor/utils/metric_logging.py:18-64]()

#### Usage Example

```python
from llmcompressor.utils.metric_logging import CompressionLogger

with CompressionLogger(module) as comp_logger:
    # Algorithm implementation
    # ...
    comp_logger.set_results(name="GPTQ", loss=0.05)
```

Sources: [src/llmcompressor/utils/metric_logging.py:18-64]()

---

## Accelerator & GPU Memory Tracking

The system monitors memory usage for all visible devices via `_get_visible_devices()` [src/llmcompressor/utils/metric_logging.py:67-72](). It uses `torch.accelerator` APIs to support cross-platform monitoring (NVIDIA/AMD) [src/llmcompressor/utils/metric_logging.py:51-64]().

| Metric | Source |
|--------|--------|
| Used Memory | `torch.accelerator.max_memory_allocated(device_id) / 1e9` |
| Total Memory | `torch.accelerator.get_memory_info(device_id)[1] / 1e9` |

Sources: [src/llmcompressor/utils/metric_logging.py:51-65]()

### Distributed Awareness

In distributed environments, the logger identifies if the process is part of a distributed group via `is_distributed()` [src/llmcompressor/utils/metric_logging.py:68]() and limits monitoring to the `current_device_index()` [src/llmcompressor/utils/metric_logging.py:69]() to avoid redundant logs from multiple processes on the same node.

Sources: [src/llmcompressor/utils/metric_logging.py:68-72]()

---

## SQNR Sequential Error Logging

During sequential compression workflows using `SequentialPipeline`, the system can log the Signal-to-Quantization-Noise Ratio (SQNR) between subgraphs to monitor quantization error accumulation. Controlled via `DatasetArguments.log_sequential_error` and `DatasetArguments.propagate_error`, SQNR is calculated in decibels (dB) using the formula:

$$\text{SQNR} = 10 \cdot \log_{10}\left(\frac{\text{signal\_power}}{\text{noise\_power}}\right)$$

and logged under the custom `METRIC` level as `(SQNR dB): ...` [tests/llmcompressor/pipelines/sequential/test_log_sequential_error.py:60-66]().

When enabled, the pipeline evaluates baseline outputs against compressed/quantized outputs per subgraph pass and records the signal-to-noise metrics for debugging and sensitivity analysis.

Sources: [tests/llmcompressor/pipelines/sequential/test_log_sequential_error.py:1-186]()

---

## Summary of Logging Components

| Class/Function | Purpose | File |
|----------------|---------|------|
| `LoggerConfig` | Dataclass for logging settings | [src/llmcompressor/logger.py:52-59]() |
| `configure_logger` | Main entry point for setup | [src/llmcompressor/logger.py:65-130]() |
| `CompressionLogger` | Metrics context manager for algorithm blocks | [src/llmcompressor/utils/metric_logging.py:18-64]() |
| `support_log_once` | Filter for deduplicating logs | [src/llmcompressor/logger.py:132-153]() |
| `configure_distributed_logger` | Setup for multi-GPU rank tagging | [src/llmcompressor/logger.py:156-159]() |

Sources: [src/llmcompressor/logger.py:1-163](), [src/llmcompressor/utils/metric_logging.py:1-72]()

---

# Page: Benchmarks & Research Notes

# Benchmarks & Research Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contribute-research/SKILL.md](.agents/skills/contribute-research/SKILL.md)
- [.agents/skills/contribute-research/templates/research-entry.md](.agents/skills/contribute-research/templates/research-entry.md)
- [.github/workflows/linkcheck.yml](.github/workflows/linkcheck.yml)
- [.github/workflows/linkspector/linkspector.yml](.github/workflows/linkspector/linkspector.yml)
- [.github/workflows/set-comment.yaml](.github/workflows/set-comment.yaml)
- [benchmarks/trace_subgraphs/README.md](benchmarks/trace_subgraphs/README.md)
- [benchmarks/trace_subgraphs/benchmark.py](benchmarks/trace_subgraphs/benchmark.py)
- [docs/research/index.md](docs/research/index.md)
- [docs/research/nvfp4-llama31-8b-sweep-dsikka.md](docs/research/nvfp4-llama31-8b-sweep-dsikka.md)
- [docs/research/nvfp4-moe-baseline-sweep-dsikka.md](docs/research/nvfp4-moe-baseline-sweep-dsikka.md)
- [docs/research/reap-moe-sparsity-ablations-soyr-redhat.md](docs/research/reap-moe-sparsity-ablations-soyr-redhat.md)
- [docs/stylesheets/research.css](docs/stylesheets/research.css)
- [src/llmcompressor/args/README.md](src/llmcompressor/args/README.md)
- [tests/llmcompressor/transformers/data/test_preprocessing_func_deprecation.py](tests/llmcompressor/transformers/data/test_preprocessing_func_deprecation.py)
- [zensical.toml](zensical.toml)

</details>



## Purpose and Scope

This section covers the performance benchmarking infrastructure and experimental research notes maintained within `llm-compressor`. Specifically, it details the synthetic tracing performance benchmark located in `benchmarks/trace_subgraphs/` [benchmarks/trace_subgraphs/README.md:1-3](), the community-driven Open Research Hub located in `docs/research/` [docs/research/index.md:1-13](), and the coding agent skill template defined in `.agents/skills/contribute-research/` [.agents/skills/contribute-research/SKILL.md:1-6](). These components measure foundational tracing scalability and document empirical accuracy sweeps across diverse quantization schemes (such as NVFP4, GPTQ, AWQ, and SmoothQuant) and model families.

Sources: `[benchmarks/trace_subgraphs/README.md:1-3]`, `[docs/research/index.md:1-13]`, `[.agents/skills/contribute-research/SKILL.md:1-6]`

---

## 1. Tracing Performance Benchmarking (`benchmarks/trace_subgraphs`)

The `benchmarks/trace_subgraphs` directory provides a synthetic performance harness designed to measure the execution time and memory footprint of the FX graph tracing and topological partitioning infrastructure when dealing with large sequential target counts [benchmarks/trace_subgraphs/README.md:1-6]().

### Implementation & Workload Design

The benchmark exercises large-scale target matching (defaulting to 100,000 matched targets) using a local, config-only `PreTrainedModel` instantiation that avoids external Hugging Face Hub downloads [benchmarks/trace_subgraphs/README.md:3-5](). 

To ensure measurement fidelity, accelerators are disabled (`CUDA_VISIBLE_DEVICES=""`) so that execution profiles reflect the CPU-bound nature of PyTorch FX graph tracing, traversal, and partition list lookups [benchmarks/trace_subgraphs/README.md:9-11]().

```mermaid
graph TD
    A["UserCommand"] -->| "--num-targets 100000" | B["benchmarks/trace_subgraphs/benchmark.py"]
    B --> C["PreTrainedModel (Config-Only)"]
    C --> D["SequentialTracer & Subgraph Partitioning"]
    D --> E["TRACE_BENCHMARK Metrics Output"]

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```

Sources: `[benchmarks/trace_subgraphs/README.md:1-21]`

### Performance Optimizations & Algorithmic Impact

Historical performance bottlenecks in subgraph tracing stemmed from repeated linear scans through partition node lists during topological graph building. Refactoring these routines to utilize $O(1)$ average-time set membership checks eliminated quadratic scaling overhead while preserving ordered node lists for deterministic, topologically valid FX graph construction [benchmarks/trace_subgraphs/README.md:54-57]().

Empirical validation on a 12th Gen Intel Core i5-12450H under WSL2 (Python 3.13.4, PyTorch 2.12.1 CPU) with 100,000 targets partitioned across 335 subgraphs demonstrates a substantial speedup [benchmarks/trace_subgraphs/README.md:37-45]():

| Revision | Run 1 (s) | Run 2 (s) | Run 3 (s) | Median (s) |
| --- | ---: | ---: | ---: | ---: |
| Baseline (`2d7a7ea0`) [benchmarks/trace_subgraphs/README.md:49]() | 587.682 | 574.621 | 543.853 | 574.621 |
| Optimized (This PR) [benchmarks/trace_subgraphs/README.md:50]() | 37.253 | 34.790 | 33.020 | 34.790 |

Sources: `[benchmarks/trace_subgraphs/README.md:37-58]`

---

## 2. Open Research Hub & Empirical Sweeps (`docs/research`)

The `docs/research/` directory serves as an append-only community log for experimental compression results, field reports, and hyperparameter sweeps that fall outside standard library guarantees [docs/research/index.md:7-13]().

### Sweep Structure & Configuration Matrices

Research entries document rigorous parameter sweeps across model architectures. For instance, the Qwen3-30B-A3B NVFP4 evaluation sweep evaluates 20 distinct W4A4 quantization variants across reasoning tasks to isolate the impact of algorithms (GPTQ, AWQ, SmoothQuant), calibration datasets (UltraChat vs. default perfect-blend), and weight observers (`nvfp4_expanded_imatrix` vs. `nvfp4_expanded_mse`) [docs/research/nvfp4-moe-baseline-sweep-dsikka.md:21-38](). Similarly, Llama-3.1-8B-Instruct sweeps assess damping factors (`damp05`), activation ordering, and AutoRound integration [docs/research/nvfp4-llama31-8b-sweep-dsikka.md:21-48]().

```mermaid
graph TD
    A["NaturalLanguageSpace:ResearchSweep"] --> B["CodeEntitySpace:llmcompressor.modifiers"]
    B --> C["GPTQModifier"]
    B --> D["AWQModifier"]
    B --> E["SmoothQuantModifier"]
    B --> F["AutoRoundModifier"]
    
    C --> G["CodeEntitySpace:Observers"]
    D --> G
    E --> G
    F --> G
    
    G --> H["nvfp4_expanded_imatrix"]
    G --> I["nvfp4_expanded_mse"]

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
    style H fill:#none,stroke:#000,stroke-width:1px
    style I fill:#none,stroke:#000,stroke-width:1px
```

Sources: `[docs/research/index.md:7-20]`, `[docs/research/nvfp4-moe-baseline-sweep-dsikka.md:21-38]`, `[docs/research/nvfp4-llama31-8b-sweep-dsikka.md:21-48]`

---

## 3. Research Contribution Workflow & Skill Template (`.agents/skills/contribute-research`)

To streamline the ingestion of community field reports, `llm-compressor` provides an automated agent skill and markdown template (`.agents/skills/contribute-research/SKILL.md` and `templates/research-entry.md`) [docs/research/index.md:36-38](), [.agents/skills/contribute-research/SKILL.md:1-6]().

### Submission Workflow & Frontmatter Conventions

Contributors draft field reports using a structured YAML frontmatter block that defines metadata tags for site-wide search indexing [docs/research/index.md:15-18](), [.agents/skills/contribute-research/templates/research-entry.md:9-15]():

```yaml
---
title: "Short description of what you tried"
tags:
  - AWQ
  - NVFP4
  - Qwen3.5
---
```

Filenames must adhere to `<algorithm-or-scheme>-<username>.md` conventions to group related research notes together in documentation sidebars [docs/research/index.md:22-31](). Furthermore, `linkspector` configuration excludes the `docs/research` directory from strict automated link rot checking to prevent historical external links from blocking unrelated pull requests [.github/workflows/linkspector/linkspector.yml:15-22]().

```mermaid
graph TD
    A["NaturalLanguageSpace:ResearchSubmission"] --> B["CodeEntitySpace:contribute-researchSkill"]
    B --> C[".agents/skills/contribute-research/SKILL.md"]
    C --> D[".agents/skills/contribute-research/templates/research-entry.md"]
    D --> E["docs/research/short-title-username.md"]
    E --> F["ZensicalBuildPipeline"]

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
```

Sources: `[docs/research/index.md:15-38]`, `[.agents/skills/contribute-research/SKILL.md:1-30]`, `[.agents/skills/contribute-research/templates/research-entry.md:1-88]`, `[.github/workflows/linkspector/linkspector.yml:15-22]`

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/mergify.yml](.github/mergify.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/Makefile](docs/Makefile)
- [docs/developer/governance.md](docs/developer/governance.md)
- [docs/developer/index.md](docs/developer/index.md)
- [pyproject.toml](pyproject.toml)
- [tests/examples/__init__.py](tests/examples/__init__.py)

</details>



This page provides a high-level overview of the development environment, build processes, code quality standards, contribution workflows, and documentation generation for contributors working on the `llm-compressor` codebase. 

As a parent guide, this page outlines the overall developer ecosystem and links to dedicated child pages for deep technical details.

For detailed information on specific developer topics, see:
- [Build System & Versioning](#10.1) — setup.py, setuptools_scm versioning, BUILD_TYPE, Makefile targets, MANIFEST.in, and dependency management.
- [Code Quality & Style](#10.2) — ruff configuration, make quality/style, CUDA lint tool, pre-commit hooks, CodeRabbit and mergify automation, CODEOWNERS and governance.
- [Contributing & Developer Tutorials](#10.3) — Contribution process, issue templates, and developer tutorials for adding a modifier, observer, or MoE support; the .agents skills (create-tiny-model, style, test) used for assisted contributions.
- [Documentation Site](#10.4) — docs/ structure, .nav.yml, Zensical build pipeline, zensical_gen_files.py, readthedocs config, and link checking.

---

## 1. Development Ecosystem & Architecture

The `llm-compressor` development lifecycle integrates package building, automated code styling, rigorous testing, and documentation generation. The following diagrams bridge natural language concepts to the underlying code entities.

**Diagram: Mapping System Concepts to Code Entities**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Build_Configuration"
        "Code_Quality_Checks"
        "Documentation_Pipeline"
        "Governance_Management"
    end

    subgraph "Code_Entity_Space"
        ["setup.py"]
        ["Makefile"]
        ["docs/scripts/zensical_gen_files.py"]
        ["docs/developer/governance.md"]
    end

    "Build_Configuration" -- "managed_by" --> ["setup.py"]
    "Code_Quality_Checks" -- "executed_via" --> ["Makefile"]
    "Documentation_Pipeline" -- "generated_by" --> ["docs/scripts/zensical_gen_files.py"]
    "Governance_Management" -- "defined_in" --> ["docs/developer/governance.md"]
```
Sources: [Makefile:1-58](), [docs/developer/governance.md:1-25](), [pyproject.toml:1-27]()

**Diagram: Development Workflow Pipeline**
```mermaid
graph TD
    subgraph "Build_System"
        ["setup.py"] --> ["setuptools_scm"]
        ["Makefile"] --> ["build"]
    end
    
    subgraph "Validation"
        ["Makefile"] --> ["quality"]
        ["Makefile"] --> ["style"]
        ["Makefile"] --> ["test"]
    end

    subgraph "Automation"
        [".github/mergify.yml"] --> ["quality-failed"]
        [".coderabbit.yaml"] --> ["path_instructions"]
    end

    subgraph "Documentation"
        ["docs/Makefile"] --> ["gen"]
        ["docs/Makefile"] --> ["serve"]
    end
```
Sources: [Makefile:1-58](), [.github/mergify.yml:1-97](), [.coderabbit.yaml:1-35](), [docs/Makefile:1-32]()

---

## 2. Build System & Versioning

The build system relies on standard Python packaging conventions augmented by `setuptools_scm` to derive semantic versions dynamically from Git tags [pyproject.toml:1-3](). The environment variable `BUILD_TYPE` controls whether packaging targets release, nightly, or development builds [Makefile:8-9](). 

Common build and test actions are standardized via the root `Makefile`, including targets for creating distribution wheels and executing suite tests [Makefile:1-58]().

For detailed information on packaging configurations, versioning functions, and dependency definitions, see [Build System & Versioning](#10.1).
Sources: [Makefile:1-58](), [pyproject.toml:1-3]()

---

## 3. Code Quality & Style

Code correctness and consistency are strictly enforced across all modules (`src`, `tests`, `examples`, `setup.py`) [Makefile:2](). The project utilizes `ruff` for linting and formatting, alongside custom CUDA lint tools (`tools/lint_cuda.py`) [Makefile:24-26](). 

Code style and quality checks can be executed directly via Makefile commands:
```bash
make quality
make style
```
Additionally, automated PR reviews are augmented by configuration rules in `.coderabbit.yaml` and merge protections managed by Mergify [ .coderabbit.yaml:1-35](), [.github/mergify.yml:1-97]().

For detailed information on style rules, pre-commit integration, governance, and area ownership, see [Code Quality & Style](#10.2).
Sources: [Makefile:22-37](), [.coderabbit.yaml:1-35](), [.github/mergify.yml:1-97](), [pyproject.toml:5-16]()

---

## 4. Contributing & Developer Tutorials

Contributions to `llm-compressor` follow a structured process involving issue triage, feature proposals (RFCs), code implementation, and peer review. Contributors collaborate under the governance model defined by project committers and area owners [docs/developer/governance.md:1-25]().

Developer workflows include helper skills under `.agents/` for tasks such as model creation, styling, and testing, as well as guidelines for implementing new quantization modifiers, observers, and Mixture of Experts (MoE) support.

For detailed information on the contribution process, issue templates, and developer tutorials, see [Contributing & Developer Tutorials](#10.3).
Sources: [docs/developer/index.md:1-35](), [docs/developer/governance.md:1-25]()

---

## 5. Documentation Site

The documentation site is built using Zensical and structured via `.nav.yml` files [docs/Makefile:1-32](). Pre-build scripts such as `docs/scripts/zensical_gen_files.py` dynamically generate API documentation and navigation links before compiling static HTML sites [docs/Makefile:19-27]().

Developers can build and preview documentation locally by navigating to the `docs/` directory and executing Makefile targets:
```bash
cd docs
make install
make serve
```
Continuous integration via ReadTheDocs handles automated publishing and link checking [ [.readthedocs.yaml:1-16]()].

For detailed information on the documentation structure, build pipeline, and generation scripts, see [Documentation Site](#10.4).
Sources: [docs/Makefile:1-32](), [.readthedocs.yaml:1-16](), [docs/DEVELOPMENT.md:1-43]()

---

# Page: Build System & Versioning

# Build System & Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/Makefile](docs/Makefile)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/llmcompressor/py.typed](src/llmcompressor/py.typed)
- [tests/examples/__init__.py](tests/examples/__init__.py)

</details>



## Purpose and Scope

This document details the build system, versioning logic, package manifest, dependency management, and developer workflow automation for `llm-compressor`. It covers how `setuptools` and `setuptools_scm` integrate via `setup.py` and `pyproject.toml` to dynamically generate version strings (`src/llmcompressor/version.py`), how the `BUILD_TYPE` environment variable alters dependency constraints, and how `Makefile` targets facilitate code quality checks, testing, and distribution builds.

---

## Build Configuration & setuptools_scm Versioning

The project uses `setuptools` alongside `setuptools_scm` [pyproject.toml:1-3]() to automatically derive version numbers from Git repository metadata at build time, eliminating the need to hardcode version strings in source files.

### Build Architecture & Code Entity Mapping

The diagram below bridges the natural language description of the build system to its concrete code entities in `setup.py`, `pyproject.toml`, and `setuptools_scm`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Config["Build Configuration"]
        Environment["Environment Variables"]
        VersionGen["Dynamic Versioning"]
        Artifacts["Distribution Outputs"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PyProject["pyproject.toml: [build-system]"]
        SetupPy["setup.py: setup() & use_scm_version"]
        BuildTypeVar["setup.py: BUILD_TYPE (env var)"]
        ScmFuncs["setup.py: version_func() & localversion_func()"]
        VersionPy["src/llmcompressor/version.py"]
        WheelTarget["Makefile: build (bdist_wheel)"]
    end

    Config --> PyProject
    Environment --> BuildTypeVar
    VersionGen --> ScmFuncs
    Artifacts --> WheelTarget

    PyProject -.->|"Specifies"| SetupPy
    BuildTypeVar -->|"Determines mode"| ScmFuncs
    ScmFuncs -->|"Writes"| VersionPy
    SetupPy -->|"Executes"| WheelTarget

    classDef ns fill:none,stroke:#333,stroke-width:2px;
    class NaturalLanguageSpace,CodeEntitySpace ns;
```

**Sources:** [setup.py:1-88](), [pyproject.toml:1-3](), [Makefile:48-52]()

---

## Build Types and Version String Computation

The build system inspects the `BUILD_TYPE` environment variable [setup.py:7-10]() to dictate version formatting and dependency pinning strategies. Valid build types are restricted to `release`, `nightly`, and `dev` [setup.py:9-10]().

### Version Computation Pipeline

```mermaid
flowchart TD
    Start["start_build"] --> ReadEnv["os.environ.get('BUILD_TYPE')"]
    ReadEnv --> Validate{"BUILD_TYPE in VALID_BUILD_TYPES?"}
    Validate -->|No| RaiseErr["raise ValueError('Unsupported build type')"]
    Validate -->|Yes| CheckType{"BUILD_TYPE value?"}

    CheckType -->|nightly| NightlyBranch["version_func() -> .aYYYYMMDD"]
    CheckType -->|release| ReleaseBranch["version_func() -> exact tag or .dev"]
    CheckType -->|dev| DevBranch["version_func() -> .devN + local metadata"]

    NightlyBranch --> WriteVersion["Write src/llmcompressor/version.py"]
    ReleaseBranch --> WriteVersion
    DevBranch --> WriteVersion

    classDef process fill:none,stroke:#333,stroke-width:1px;
    class Start,ReadEnv,Validate,CheckType,NightlyBranch,ReleaseBranch,DevBranch,WriteVersion process;
```

**Sources:** [setup.py:7-81]()

### Version & Local Version Function Details

*   **`version_func(version: ScmVersion) -> str`**: Defined in [setup.py:17-48](). For `nightly` builds, it appends an alpha pre-release tag (`.a{node_date:%Y%m%d}`) to satisfy PyPI pre-release conventions [setup.py:27-33](). For clean `release` tags, it preserves the exact Git tag [setup.py:35-41](); otherwise, it falls back to a development version string (`.dev{distance}`) [setup.py:45-48]().
*   **`localversion_func(version: ScmVersion) -> str`**: Defined in [setup.py:51-79](). It returns an empty string for `nightly` and clean `release` builds [setup.py:64-74](), while appending local commit hashes and dates via `get_local_node_and_date` for `dev` or dirty workspaces [setup.py:76-79]().

**Sources:** [setup.py:17-81]()

---

## Dependency Management & Optional Extras

Dependencies are declared in `setup.py` within `install_requires` [setup.py:112-140]() and `extras_require` [setup.py:141-179](). Release builds apply stricter version boundaries, whereas development and nightly builds rely on lower-bound constraints (`>=`).

### Dependency Constraint Table

| Package / Extra | Dev / Nightly Constraint | Release Constraint | Purpose / Context |
|-----------------|--------------------------|--------------------|-------------------|
| `torch` | `torch>=2.10.0` [setup.py:120]() | `torch>=2.10.0,<=2.14.1` [setup.py:120]() | Core tensor computation backend |
| `transformers` | `transformers>=5.15.0` [setup.py:124]() | `transformers>=5.15.0,<=5.21.0` [setup.py:122]() | Hugging Face integration |
| `compressed-tensors` | `compressed-tensors>=0.20.2a2` [setup.py:138]() | `compressed-tensors==0.20.1` [setup.py:136]() | Quantization format storage |
| `numpy` | `numpy>=2.0.0` [setup.py:117]() | `numpy>=2.0.0` [setup.py:117]() | Numerical array processing |
| `higgs` (extra) | `pulp>=2.7.0` [setup.py:174]() | `pulp>=2.7.0,<=2.10.0` [setup.py:143]() | Mixed-precision ILP bitwidth solver |
| `dev` (extra) | `pytest`, `ruff`, `mypy`, `zensical` [setup.py:146-175]() | Same | Developer tooling, linting, docs |

**Sources:** [setup.py:112-179]()

---

## Makefile Targets & Developer Workflows

The top-level `Makefile` exposes standardized targets for linting, testing, formatting, and package distribution [Makefile:1-58]().

### Makefile Workflow Integration

```mermaid
graph LR
    subgraph "Makefile Targets"
        quality["make quality"]
        style["make style"]
        test["make test"]
        build["make build"]
        clean["make clean"]
    end

    subgraph "Tools Invoked"
        ruff["ruff check / format"]
        cuda["tools/lint_cuda.py"]
        pytest["pytest"]
        scm["python3 setup.py sdist bdist_wheel"]
    end

    quality --> ruff
    quality --> cuda
    style --> ruff
    style --> cuda
    test --> pytest
    build --> scm

    classDef target fill:none,stroke:#333,stroke-width:1px;
    class quality,style,test,build,clean target;
```

**Sources:** [Makefile:22-52]()

*   **`make quality`**: Executes `ruff check`, `ruff format --check`, and CUDA linting (`tools/lint_cuda.py`) to enforce coding standards across `src`, `tests`, and `examples` [Makefile:22-26]().
*   **`make style`**: Automatically formats Python code with `ruff format`, applies lint fixes via `ruff check --fix`, and refactors CUDA code [Makefile:31-36]().
*   **`make test`**: Runs unit and regression test suites using `pytest` [Makefile:39-41]().
*   **`make build`**: Invokes `python3 setup.py sdist bdist_wheel` to construct source distributions and binary wheels [Makefile:48-51]().

**Sources:** [Makefile:22-52]()

---

## Package Manifest & Distribution

The `MANIFEST.in` file dictates which supplementary assets are bundled into source distributions (`sdist`) [MANIFEST.in:1-3]().

*   Includes license files (`include LICENSE`) [MANIFEST.in:1]().
*   Bundles typing metadata (`recursive-include src/llmcompressor py.typed`) [MANIFEST.in:2]().
*   Excludes extraneous image assets from the source distribution package (`recursive-exclude src *.png *.jpg ...`) [MANIFEST.in:3]().

**Sources:** [MANIFEST.in:1-3]()

---

# Page: Code Quality & Style

# Code Quality & Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/mergify.yml](.github/mergify.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/Makefile](docs/Makefile)
- [docs/developer-tutorials/add-modifier.md](docs/developer-tutorials/add-modifier.md)
- [docs/developer/governance.md](docs/developer/governance.md)
- [docs/developer/index.md](docs/developer/index.md)
- [pyproject.toml](pyproject.toml)
- [src/llmcompressor/core/__init__.py](src/llmcompressor/core/__init__.py)
- [src/llmcompressor/pytorch/__init__.py](src/llmcompressor/pytorch/__init__.py)
- [src/llmcompressor/pytorch/utils/__init__.py](src/llmcompressor/pytorch/utils/__init__.py)
- [src/llmcompressor/pytorch/utils/helpers.py](src/llmcompressor/pytorch/utils/helpers.py)
- [src/llmcompressor/utils/pytorch/module.py](src/llmcompressor/utils/pytorch/module.py)
- [tests/examples/__init__.py](tests/examples/__init__.py)

</details>



This page details the code quality standards, formatting conventions, linting pipelines, automated review systems, and repository governance frameworks enforced in `llm-compressor`.

## Purpose and Scope

Maintaining strict code quality across `llm-compressor` ensures numerical stability in quantization algorithms, cross-architecture compatibility, and robust test coverage. Quality enforcement relies on a combination of local development commands, static analysis configuration (`pyproject.toml`), custom CUDA linting scripts, automated pull request reviews (CodeRabbit, Mergify), and explicit repository governance (`CODEOWNERS`).

Sources: [Makefile:1-37](), [pyproject.toml:1-16](), [.coderabbit.yaml:1-33](), [.github/CODEOWNERS:1-50]()

---

## 1. Ruff & Static Analysis Configuration

Project-wide static analysis and code formatting rules are centralized in `pyproject.toml`. The repository uses `ruff` for both linting and formatting alongside `mypy` for static type checking.

*   **Ruff Configuration**: Configured with a maximum line length of 88 characters [pyproject.toml:10](). It activates standard linting rule sets: `E` (Pycodestyle errors), `F` (Pyflakes), `W` (Pycodestyle warnings), and `I` (Isort import sorting) [pyproject.toml:11](). Specific paths are excluded from linting, including temporary environments, tracing internals (`src/llmcompressor/transformers/tracing/`), experimental model implementations (`src/llmcompressor/modeling/kimi_k3/`), and auto-generated version artifacts (`src/llmcompressor/version.py`) [pyproject.toml:9]().
*   **Mypy Configuration**: Static type analysis targets the core package under `src/llmcompressor` [pyproject.toml:5-6]().

Sources: [pyproject.toml:1-16]()

---

## 2. Makefile Quality & Style Targets

Local development quality checks and formatting operations are orchestrated via the root `Makefile`. The scope of checks encompasses source code, tests, examples, and setup scripts defined under `CHECKDIRS := src tests examples setup.py` [Makefile:2]().

```mermaid
graph TB
    subgraph "LocalDevelopmentEnvironment"
        Dev["Developer"]
        MakeQuality["make quality target"]
        MakeStyle["make style target"]
    end

    subgraph "CodeEntitySpace"
        RuffCheck["ruff check CHECKDIRS"]
        RuffFormatCheck["ruff format --check CHECKDIRS"]
        RuffFormat["ruff format CHECKDIRS"]
        LintCuda["python tools/lint_cuda.py CHECKDIRS"]
    end

    Dev --> MakeQuality
    Dev --> MakeStyle

    MakeQuality --> RuffCheck
    MakeQuality --> RuffFormatCheck
    MakeQuality --> LintCuda

    MakeStyle --> RuffFormat
    MakeStyle --> RuffCheck
    MakeStyle --> LintCuda

    RuffCheck --> CheckDirs["CHECKDIRS: src, tests, examples, setup.py"]
    RuffFormatCheck --> CheckDirs
    RuffFormat --> CheckDirs
    LintCuda --> CheckDirs
```

**Diagram: Code Quality Tool Chain**

The `Makefile` exposes two primary workflow targets [Makefile:22-36]():
1.  `quality`: Runs `ruff check`, checks formatting via `ruff format --check`, and invokes the CUDA linter with `--fail-on-issues` [Makefile:22-26]().
2.  `style`: Automatically formats code via `ruff format`, fixes auto-resolvable lint issues via `ruff check --fix`, runs a silent second pass of `ruff format`, and fixes CUDA lint infractions via `tools/lint_cuda.py --fix` [Makefile:31-36]().

Sources: [Makefile:1-37]()

---

## 3. CUDA Lint Tool

In addition to Python linting, `llm-compressor` includes a custom CUDA and hardware-operation linting utility (`tools/lint_cuda.py`) integrated directly into the `Makefile` quality gates [Makefile:26](). This tool inspects files across `CHECKDIRS` to catch performance anti-patterns, incorrect device placements, or unoptimized tensor operations specific to GPU and XPU backend execution.

Sources: [Makefile:2-36]()

---

## 4. Automated Review & Automation

Automated pull request validation and AI-assisted code reviews are managed via CodeRabbit and Mergify.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PRDescription["Pull Request Description & Code Changes"]
        ModelQuantRequirements["Quantization Algorithm Rules & AWQ Mapping Integrity"]
    end

    subgraph "CodeEntitySpace"
        CodeRabbitConfig[".coderabbit.yaml path_instructions"]
        MergifyConfig[".github/mergify.yml pull_request_rules"]
        AWQRegistry["AWQ_MAPPING_REGISTRY"]
    end

    PRDescription --> CodeRabbitConfig
    PRDescription --> MergifyConfig
    ModelQuantRequirements --> AWQRegistry
    CodeRabbitConfig --> AWQRegistry
```

**Diagram: Natural Language Space to Code Entity Space - Review Automation**

*   **CodeRabbit AI Code Reviews (`.coderabbit.yaml`)**: Enforces path-specific instructions. For instance, changes under `src/llmcompressor/modifiers/transform/awq/**/*.py` are audited to verify that regex patterns in `AWQMapping` entries correctly target smoothing sources and balance targets, confirm MoE router/gate layer inclusion, and check for suppressed warnings [.coderabbit.yaml:28-29]().
*   **Mergify Automation (`.github/mergify.yml`)**: Automatically monitors CI status. If the `quality-check` action fails, Mergify attaches the `quality-failed` label and comments instructions prompting developers to execute `make style` and `make quality` [._github/mergify.yml:59-74](). It also manages automated rebasing for approved PRs that fall 5 or more commits behind `main` [.github/mergify.yml:21-32]().

Sources: [.coderabbit.yaml:1-33](), [.github/mergify.yml:1-74]()

---

## 5. Governance & Code Ownership

Repository ownership and code review routing are governed by path-level rules in the `CODEOWNERS` file and the project governance model.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DomainExpertise["Area Ownership & Component Maintainers"]
    end

    subgraph "CodeEntitySpace"
        CodeOwners[".github/CODEOWNERS"]
        CoreModule["/src/llmcompressor/core/"]
        ModifiersModule["/src/llmcompressor/modifiers/"]
        PipelinesModule["/src/llmcompressor/pipelines/"]
    end

    DomainExpertise --> CodeOwners
    CodeOwners --> CoreModule
    CodeOwners --> ModifiersModule
    CodeOwners --> PipelinesModule
```

**Diagram: Natural Language Space to Code Entity Space - Code Ownership**

*   **Area Ownership (`.github/CODEOWNERS`)**: Maps specific repository subpaths to designated area owners who are automatically assigned as reviewers [.github/CODEOWNERS:1-50](). For example, core state management (`/src/llmcompressor/core/`) is owned by `@kylesayrs` and `@dsikka` [.github/CODEOWNERS:6](), while quantization and transform modifiers (`/src/llmcompressor/modifiers/`) are co-owned by `@kylesayrs`, `@dsikka`, `@HDCharles`, and `@Roderick-Wu` [.github/CODEOWNERS:23]().
*   **Committers & Governance (`docs/developer/governance.md`)**: The core team guides technical direction, triages issues, and oversees project health in alignment with the broader vLLM organization [docs/developer/governance.md:1-25]().

Sources: [.github/CODEOWNERS:1-50](), [docs/developer/governance.md:1-25]()

---

# Page: Contributing & Developer Tutorials

# Contributing & Developer Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/create-tiny-model/SKILL.md](.agents/skills/create-tiny-model/SKILL.md)
- [.agents/skills/create-tiny-model/scripts/README.md](.agents/skills/create-tiny-model/scripts/README.md)
- [.agents/skills/create-tiny-model/scripts/finetune.py](.agents/skills/create-tiny-model/scripts/finetune.py)
- [.agents/skills/create-tiny-model/scripts/inspect_config.py](.agents/skills/create-tiny-model/scripts/inspect_config.py)
- [.agents/skills/create-tiny-model/scripts/inspect_tensors.py](.agents/skills/create-tiny-model/scripts/inspect_tensors.py)
- [.agents/skills/create-tiny-model/scripts/save_tiny_model.py](.agents/skills/create-tiny-model/scripts/save_tiny_model.py)
- [.agents/skills/create-tiny-model/scripts/validate_tiny_model.py](.agents/skills/create-tiny-model/scripts/validate_tiny_model.py)
- [.agents/skills/create-tiny-model/templates/README_TEMPLATE.md](.agents/skills/create-tiny-model/templates/README_TEMPLATE.md)
- [.agents/skills/style.md](.agents/skills/style.md)
- [.agents/skills/test.md](.agents/skills/test.md)
- [.github/ISSUE_TEMPLATE/doc-edit.md](.github/ISSUE_TEMPLATE/doc-edit.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [docs/developer-tutorials/add-observer.md](docs/developer-tutorials/add-observer.md)
- [docs/developer-tutorials/index.md](docs/developer-tutorials/index.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/guides/README.md](docs/guides/README.md)
- [docs/guides/runtime.md](docs/guides/runtime.md)
- [docs/steps/choosing-dataset.md](docs/steps/choosing-dataset.md)
- [docs/steps/why-llmcompressor.md](docs/steps/why-llmcompressor.md)
- [examples/.agents/skills/fp8/SKILL.md](examples/.agents/skills/fp8/SKILL.md)
- [src/llmcompressor/utils/dev.py](src/llmcompressor/utils/dev.py)
- [tests/llmcompressor/transformers/compression/test_mtp_ddp.py](tests/llmcompressor/transformers/compression/test_mtp_ddp.py)

</details>



## Purpose and Scope

This page provides the technical guidelines, contribution processes, and developer tutorials for contributing to `llm-compressor`. It covers environment setup, code quality enforcement, core extension tutorials (adding modifiers, observers, and MoE support), agent-assisted contribution skills (`.agents`), and automated workflow integrations.

---

## Development Environment & Build System

To set up a local development environment, install the package in editable mode with development dependencies. Using `compressed-tensors` from source is recommended for synchronized development [CONTRIBUTING.md:68-79]().

### Build System and Versioning
The project uses `setuptools_scm` for dynamic versioning governed by the `BUILD_TYPE` environment variable [setup.py:7-79]().

| `BUILD_TYPE` | Versioning Behavior | Resulting Version Example |
| :--- | :--- | :--- |
| `release` | Uses exact git tag if clean. | `0.1.0` |
| `nightly` | Guesses next version with `.aYYYYMMDD`. | `0.1.1.a20240520` |
| `dev` (default) | Appends `.dev{distance}` and local git SHA. | `0.1.1.dev5+gabc123` |

Sources: [setup.py:7-79](), [CONTRIBUTING.md:68-79]()

### Code Quality and Formatting
Code formatting and linting are strictly enforced via `ruff`, `mypy`, and custom cuda linters [Makefile:25-49](), [pyproject.toml:5-16]().

| Command | Action Performed |
| :--- | :--- |
| `make style` | Formats code using `ruff` and `lint_cuda.py` [Makefile:34-39](). |
| `make quality` | Executes static analysis and linting checks [Makefile:25-29](). |
| `make test` | Runs the test suite via `pytest` [Makefile:42-44](). |
| `make test-xpu` | Runs Intel XPU accelerator tests [Makefile:47-49](). |

Sources: [Makefile:25-49](), [pyproject.toml:5-16]()

---

## Developer Tutorial: Adding a New Modifier

Modifiers implement compression algorithms (e.g., `GPTQModifier`, `AWQModifier`, `SmoothQuantModifier`) and subclass `llmcompressor.modifiers.Modifier`. They hook into the lifecycle of a `CompressionSession`.

### Modifier Lifecycle and Hooks
Modifiers override lifecycle hooks to inject behavior during calibration and finalization:

Title: Modifier Execution Flow
```mermaid
graph TD
    subgraph "Initialization Phase"
    INIT["Modifier.on_initialize(state)"]
    end

    subgraph "Calibration Pipeline"
    CAL_START["Modifier.on_calibration_start(state, event)"]
    FWD["Forward Pass (Quantization Disabled)"]
    SEQ_END["Modifier.on_sequential_epoch_end(state, event, modules)"]
    CAL_END["Modifier.on_calibration_end(state, event)"]
    end

    subgraph "Finalization Phase"
    FIN["Modifier.on_finalize(state)"]
    end

    INIT --> CAL_START
    CAL_START --> FWD
    FWD --> SEQ_END
    SEQ_END --> CAL_END
    CAL_END --> FIN
```

| Lifecycle Hook | Role |
| :--- | :--- |
| `on_initialize` | Called once before calibration to attach hooks or state to `state.model` [CONTRIBUTING.md:18](). |
| `on_calibration_start` | Triggered at calibration start to reset statistics or prepare observers [CONTRIBUTING.md:18](). |
| `on_sequential_epoch_end` | Triggered at sequential epoch boundaries for qparam calculation and DDP synchronization [CONTRIBUTING.md:18](). |
| `on_calibration_end` | Triggered when calibration completes to enable quantization or apply final weight updates [CONTRIBUTING.md:18](). |
| `on_finalize` | Called after all pipelines finish for cleanup and final model transformations [CONTRIBUTING.md:18](). |

Sources: [CONTRIBUTING.md:18](), [.coderabbit.yaml:26-27]()

---

## Developer Tutorial: Adding a New Observer

Observers characterize weight and activation tensors during calibration to compute quantization parameters (`scale`, `zero_point`, and optional `global_scale`) [docs/developer-tutorials/add-observer.md:1-7]().

### The Observer Contract
Observers subclass `llmcompressor.observers.Observer` [docs/developer-tutorials/add-observer.md:18-20]() and operate in two phases:
1. **Observe**: `forward()` reshapes the tensor and calls `update_statistics_from_observed()` to accumulate statistics [docs/developer-tutorials/add-observer.md:9-11]().
2. **Compute**: `get_qparams()` converts accumulated statistics into a `QParamsDict` [docs/developer-tutorials/add-observer.md:9-11]().

Title: Natural Language to Code Mapping: Observer Architecture
```mermaid
graph LR
    subgraph "Natural Language Space"
    NL_STATS["Tensor Statistics Accumulation"]
    NL_SYNC["Multi-GPU DDP Sync"]
    NL_PARAMS["Quantization Parameters"]
    end

    subgraph "Code Entity Space"
    USFO["Observer.update_statistics_from_observed()"]
    ASD["Observer._act_sync_dict"]
    GQP["Observer.get_qparams()"]
    CQ["calculate_qparams()"]
    end

    NL_STATS --> USFO
    NL_SYNC --> ASD
    NL_PARAMS --> GQP
    GQP --> CQ
```

| Method / Attribute | Implementation Requirement |
| :--- | :--- |
| `update_statistics_from_observed()` | Subclass method to accumulate custom statistics from pre-reshaped tensors [docs/developer-tutorials/add-observer.md:20-22](). |
| `get_qparams()` | Converts statistics into `scale`, `zero_point`, and `global_scale` [docs/developer-tutorials/add-observer.md:20-22](). |
| `_act_sync_dict` | Class-level dictionary mapping statistic attribute names to `torch.distributed.ReduceOp` for DDP reduction [docs/developer-tutorials/add-observer.md:103-119](). |

Sources: [docs/developer-tutorials/add-observer.md:1-147]()

---

## Developer Tutorial: MoE Support

When contributing support for Mixture-of-Experts (MoE) architectures, developers must integrate linearisation, mapping, and pruning utilities:
* **Linearization**: Use `load_quantizable_moe` in `src/llmcompressor/utils/dev.py` to linearize MoE expert weights for quantization [src/llmcompressor/utils/dev.py:44-54]().
* **AWQ Mapping**: Register model-specific mapping configurations in the AWQ mapping registry [.coderabbit.yaml:29]().
* **Expert Pruning**: Implement or test saliency-based pruning algorithms such as REAP [README.md:80-83]().

Sources: [src/llmcompressor/utils/dev.py:35-68](), [.coderabbit.yaml:20-29]()

---

## Assisted Contributions & Agent Skills

The codebase includes `.agents` automation skills to assist developers with model creation, code styling, and test execution.

Title: Natural Language to Code Mapping: Agent Skill Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
    NL_TINY["Create Tiny Test Model"]
    NL_STYLE["Style and Format Code"]
    NL_TEST["Run GPU-accelerated Tests"]
    end

    subgraph "Code Entity Space"
    STM["save_tiny_model.py"]
    SWD["skip_weights_download()"]
    MAKE["make style / make quality"]
    CHG["canhazgpu --gpus 1 -- pytest"]
    end

    NL_TINY --> STM
    STM --> SWD
    NL_STYLE --> MAKE
    NL_TEST --> CHG
```

* **`create-tiny-model`**: Uses `save_tiny_model.py` and `skip_weights_download()` to instantiate stripped-down architectures (e.g., 3 hidden layers) for rapid offline testing [.agents/skills/create-tiny-model/scripts/save_tiny_model.py:5-16](). Includes pre-flight NaN checks in `finetune.py` [.agents/skills/create-tiny-model/scripts/finetune.py:127-141]().
* **`style`**: Executes `make style` and `make quality` to enforce line-length limits and ruff compliance [.agents/skills/style.md:1-9]().
* **`test`**: Enforces the use of `canhazgpu` for GPU resource allocation during `pytest` runs [.agents/skills/test.md:1-18]().

Sources: [.agents/skills/create-tiny-model/scripts/save_tiny_model.py:1-44](), [.agents/skills/create-tiny-model/scripts/finetune.py:127-141](), [.agents/skills/style.md:1-9](), [.agents/skills/test.md:1-18]()

---

## Contributing Workflows & Automation

### Pull Request Lifecycle
Contributions follow a structured path from local implementation to automated review and merging.

Title: Pull Request Automation Flow
```mermaid
flowchart TD
    FORK["Fork & Branch"] --> DEV["Implement Code Changes"]
    DEV --> STYLE["make style & quality"]
    STYLE --> TEST["make test"]
    TEST --> PUSH["Push & Open PR"]
    PUSH --> CR["CodeRabbit Review"]
    CR --> CI_AUTO["CI: Quality and Tests"]
    CI_AUTO --> MERGIFY["Mergify: Auto-rebase"]
    MERGIFY --> READY["Label: ready"]
    READY --> MERGE["Maintainer Review & Merge"]

    subgraph "Automation Configuration"
    CR_INST[".coderabbit.yaml"]
    MG_RULES[".github/mergify.yml"]
    OWNERS[".github/CODEOWNERS"]
    end

    CR -- "Uses" --> CR_INST
    MERGIFY -- "Uses" --> MG_RULES
    MERGE -- "Requires" --> OWNERS
```

* **CodeRabbit**: Evaluates PR correctness, numerical stability, and memory efficiency using settings in `.coderabbit.yaml` [.coderabbit.yaml:20-29]().
* **Mergify**: Manages automatic rebasing and labeling for ready PRs via `.github/mergify.yml` [.github/mergify.yml:21-57]().
* **Code Owners**: Assigns mandatory reviewers based on `.github/CODEOWNERS` [.github/CODEOWNERS:1-103]().

Sources: [.coderabbit.yaml:1-93](), [.github/mergify.yml:1-97](), [.github/CODEOWNERS:1-103]()

---

## Development Utilities (`llmcompressor.utils.dev`)

The `llmcompressor.utils.dev` module supplies helper contexts and device utilities to streamline development and testing:

* `load_context`: Context manager combining offloading and MoE linearization support [src/llmcompressor/utils/dev.py:35-68]().
* `skip_weights_download`: Mocks `from_pretrained` to initialize model weights with random values locally without downloading full checkpoints [src/llmcompressor/utils/dev.py:70-129]().
* `skip_weights_initialize`: Patches `torch.nn.init` to bypass expensive initialization logic [src/llmcompressor/utils/dev.py:131-149]().
* `get_main_device`: Detects the primary available hardware accelerator (CUDA, XPU, MPS, CPU) [src/llmcompressor/utils/dev.py:172-188]().
* `get_high_precision`: Returns `float64` (or `float32` on MPS) for numerically sensitive operations [src/llmcompressor/utils/dev.py:190-193]().

Sources: [src/llmcompressor/utils/dev.py:1-216]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contribute-research/SKILL.md](.agents/skills/contribute-research/SKILL.md)
- [.agents/skills/contribute-research/templates/research-entry.md](.agents/skills/contribute-research/templates/research-entry.md)
- [.github/workflows/linkcheck.yml](.github/workflows/linkcheck.yml)
- [.github/workflows/linkspector/linkspector.yml](.github/workflows/linkspector/linkspector.yml)
- [.github/workflows/set-comment.yaml](.github/workflows/set-comment.yaml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [docs/.nav.yml](docs/.nav.yml)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/Makefile](docs/Makefile)
- [docs/key-models/deepseek-v4/fp8-nvfp4-example.md](docs/key-models/deepseek-v4/fp8-nvfp4-example.md)
- [docs/key-models/deepseek-v4/index.md](docs/key-models/deepseek-v4/index.md)
- [docs/key-models/glm-5.3-flash/index.md](docs/key-models/glm-5.3-flash/index.md)
- [docs/key-models/hy-v3/nvfp4-fp8-example.md](docs/key-models/hy-v3/nvfp4-fp8-example.md)
- [docs/key-models/index.md](docs/key-models/index.md)
- [docs/research/index.md](docs/research/index.md)
- [docs/research/reap-moe-sparsity-ablations-soyr-redhat.md](docs/research/reap-moe-sparsity-ablations-soyr-redhat.md)
- [docs/stylesheets/research.css](docs/stylesheets/research.css)
- [examples/model_free_ptq/decompress_glm53_flash.py](examples/model_free_ptq/decompress_glm53_flash.py)
- [examples/quantizing_moe/glm53_flash_example.py](examples/quantizing_moe/glm53_flash_example.py)
- [pyproject.toml](pyproject.toml)
- [src/llmcompressor/args/README.md](src/llmcompressor/args/README.md)
- [tests/examples/__init__.py](tests/examples/__init__.py)
- [tests/llmcompressor/transformers/data/test_preprocessing_func_deprecation.py](tests/llmcompressor/transformers/data/test_preprocessing_func_deprecation.py)
- [zensical.toml](zensical.toml)

</details>



## Purpose and Scope
This section details the documentation infrastructure of `llm-compressor`. The documentation site is built using Zensical (an MkDocs-based pipeline), hosted on ReadTheDocs, automatically populated via pre-build generation scripts, and continuously validated for broken links using Linkspector in GitHub Actions.

---

## 1. Documentation Directory Structure and Navigation (`.nav.yml`)

The documentation source files reside in the `docs/` directory. The sidebar hierarchy and navigation structure are strictly defined in `docs/.nav.yml`. The navigation layout is organized into primary functional pillars: conceptual guides, step-by-step compression walkthroughs, hardware/model-specific key guides, entrypoint references, developer tutorials, open research logs, and API references.

```yaml
nav:
  - Home: index.md
  - Why use LLM Compressor?: steps/why-llmcompressor.md
  - Compressing your model, step-by-step:
    - Choosing your model: steps/choosing-model.md
    - Choosing the right compression scheme: steps/choosing-scheme.md
    - Choosing the right compression algorithm: steps/choosing-algo.md
    - Choosing a dataset: steps/choosing-dataset.md
    - Compressing your model: steps/compress.md
  - Key Models:
    - key-models/index.md
    ...
```

Wildcard patterns (e.g., `research/*`, `examples/*`) are used in `.nav.yml` to automatically incorporate community contributions and code examples without requiring manual updates to the navigation tree.

### Diagram: Documentation Directory to Navigation Mapping
This diagram bridges the natural language conceptual view of the documentation hierarchy to the concrete files and navigation configuration entities in the codebase.

```mermaid
graph TD
    Root["Documentation Root: docs/"] --> NavConfig["Navigation Config: docs/.nav.yml"]
    
    NavConfig --> HomeSec["Home & Steps: index.md, steps/"]
    NavConfig --> KeyModels["Key Models: key-models/index.md"]
    NavConfig --> UserGuides["User Guides: guides/"]
    NavConfig --> ResearchHub["Open Research Hub: research/"]
    NavConfig --> ApiRef["API Reference: api/"]

    HomeSec --> FilesHome["docs/index.md\ndocs/steps/why-llmcompressor.md"]
    KeyModels --> FilesModels["docs/key-models/deepseek-v4/\ndocs/key-models/qwen3.8/"]
    UserGuides --> FilesGuides["docs/guides/entrypoints/\ndocs/guides/compression_schemes.md"]
    ResearchHub --> FilesResearch["docs/research/index.md\ndocs/research/*"]
    ApiRef --> FilesApi["docs/api/*"]

    subgraph "Code Entity Space"
        NavConfig
        FilesHome
        FilesModels
        FilesGuides
        FilesResearch
        FilesApi
    end

    subgraph "Natural Language Space"
        Root
    end

    style Root fill:#none,stroke:#333,stroke-width:2px
    style NavConfig fill:#none,stroke:#333,stroke-width:1px
```

Sources: `docs/.nav.yml:1-91`

---

## 2. Zensical Build Pipeline & Dynamic File Generation

The documentation site relies on the Zensical build engine (`zensical.toml`). Prior to rendering the site, pre-build generation scripts (such as `zensical_gen_files.py`) programmatically assemble API reference stubs, copy example scripts into the documentation space, and generate experimental sections. 

Because these files are dynamically created during the build phase, they are explicitly ignored in version control via `.gitignore`:

```text
# zensical docs build (generated by pre-build scripts)
docs/api/llmcompressor/
docs/examples/
docs/experimental/
docs/developer/code-of-conduct.md
docs/developer/contributing.md
```

### Diagram: Zensical Build Pipeline Data Flow
This diagram illustrates the data flow from source code and markdown documents through the Zensical build engine to the final static site output.

```mermaid
graph LR
    MarkdownFiles["Markdown Files: docs/**/*.md"] --> ZensicalEngine["Build Engine: zensical.toml"]
    CodeFiles["Source Code: src/llmcompressor/"] --> GenScript["Generation Script: zensical_gen_files.py"]
    GenScript --> DynamicStubs["Generated Stubs: docs/api/llmcompressor/"]
    DynamicStubs --> ZensicalEngine
    ZensicalEngine --> StaticSite["Static Output: site/"]

    subgraph "Code Entity Space"
        ZensicalEngine
        GenScript
        DynamicStubs
        StaticSite
    end

    subgraph "Natural Language Space"
        MarkdownFiles
    end

    style ZensicalEngine fill:#none,stroke:#333,stroke-width:1px
    style GenScript fill:#none,stroke:#333,stroke-width:1px
```

Sources: `.gitignore:127-137`, `zensical.toml`

---

## 3. ReadTheDocs Configuration (`.readthedocs.yaml`)

Continuous documentation hosting is managed via ReadTheDocs using the root-level configuration file `.readthedocs.yaml`. This configuration specifies:
- The Python version and build environment.
- System package dependencies required for rendering extensions.
- The installation of `llm-compressor` in editable or documentation mode.
- Execution of the Zensical build command to compile markdown and docstrings into HTML.

Sources: `.readthedocs.yaml`

---

## 4. Continuous Integration & Link Checking (`linkspector`)

To prevent broken links across the expanding documentation base, the repository employs a dedicated CI workflow using [Linkspector](https://github.com/umbrelladocs/linkspector). The workflow is triggered on pull requests and pushes affecting Markdown files.

### Workflow Configuration
The workflow file `.github/workflows/linkcheck.yml` checks out the repository, determines if Markdown files have changed, installs Chrome for Puppeteer-based rendering checks, and runs Linkspector using its configuration file:

```yaml
    - name: Run linkspector
      if: steps.changes.outputs.markdown == 'true'
      uses: umbrelladocs/action-linkspector@v1
      with:
        github_token: ${{ secrets.github_token }}
        reporter: github-pr-review
        fail_on_error: true
        filter_mode: nofilter
        config_file: '.github/workflows/linkspector/linkspector.yml'
        show_stats: true
        level: info
```

Sources: `.github/workflows/linkcheck.yml:1-57`

### Linkspector Settings (`linkspector.yml`)
The behavior of the link validator is tuned via `.github/workflows/linkspector/linkspector.yml`:
- **Alive Status Codes**: Accepts status codes `0`, `200`, and `429` (to handle rate-limiting gracefully).
- **Ignore Patterns**: Ignores local network stubs (`localhost`, `127.0.0.1`, `0.0.0.0`).
- **Excluded Files**: Skips files that resolve relative links only when fully built by MkDocs (e.g., `docs/developer/index.md`).
- **Excluded Directories**: Excludes community research archives (`docs/research`) from strict global link scans on every PR to prevent historical link rot from blocking unrelated code changes.

```yaml
aliveStatusCodes:
  - 0
  - 200
  - 429 #include 429 in case we are being rate-limited

ignorePatterns:
  - pattern: '.*localhost.*'
  - pattern: '.*127\\.0\\.0\\.1.*'
  - pattern: '.*0\\.0\\.0\\.0.*'

excludedFiles:
  - 'docs/developer/index.md'

excludedDirs:
  - 'docs/research'
```

Sources: `.github/workflows/linkspector/linkspector.yml:1-25`

---

# Page: Testing & Quality Assurance

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/e2e_utils.py](tests/e2e/e2e_utils.py)
- [tests/e2e/moe_configs/fp8_dynamic_moe.yaml](tests/e2e/moe_configs/fp8_dynamic_moe.yaml)
- [tests/e2e/test_vllm.py](tests/e2e/test_vllm.py)
- [tests/lmeval/run_lmeval.py](tests/lmeval/run_lmeval.py)
- [tests/lmeval/test_lmeval.py](tests/lmeval/test_lmeval.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure and quality assurance practices used in `llm-compressor`, including test organization, pytest markers, CI/CD workflows, end-to-end validation, and performance recovery guarantees. The testing suite validates compression algorithms across diverse hardware platforms, ensuring that post-training quantization and sparsity maintain model accuracy and seamless vLLM integration.

For detailed information, refer to the child pages:
- [Test Structure & Markers](#11.1)
- [End-to-End Testing](#11.2)
- [CI/CD Workflows](#11.3)

---

## Test Organization & Markers

The testing infrastructure relies on `pytest` and custom decorators defined in `tests/testing_utils.py` to gate test execution based on hardware availability and testing cadences. Tests are structured around unit validations, integration tests, and end-to-end evaluation harnesses [tests/testing_utils.py:29-158]().

The `BaseTestConfig` and `TestConfig` classes (defined in `tests/testing_utils.py` and `tests/lmeval/test_lmeval.py`) manage metadata such as model identifiers, quantization schemes, recipes, and test cadences (`commit`, `nightly`, `weekly`, `release`) [tests/testing_utils.py:29-44](), [tests/lmeval/test_lmeval.py:48-63]().

**Natural Language to Code: Test Gating Logic (`BaseTestConfig`, `TestLMEval`, `requires_gpu`)**
```mermaid
graph TB
    TestExec["Test Execution Request"]
    CheckGPU["requires_gpu decorator tests/testing_utils.py"]
    GPUAvail{"torch.accelerator.device_count() >= n?"}
    CheckCadence["Cadence Check TestLMEval.set_up()"]
    CadenceMatch{"CADENCE env == config.cadence?"}
    RunTest["Run Test Body"]
    SkipTest["pytest.skip()"]
    
    TestExec --> CheckGPU
    CheckGPU --> GPUAvail
    GPUAvail -->|Yes| CheckCadence
    GPUAvail -->|No| SkipTest
    
    CheckCadence --> CadenceMatch
    CadenceMatch -->|Yes| RunTest
    CadenceMatch -->|No| SkipTest
```

For details, see [Test Structure & Markers](#11.1).

Sources: [tests/testing_utils.py:29-158](), [tests/lmeval/test_lmeval.py:48-63]()

---

## End-to-End Testing

End-to-end tests validate the complete workflow from raw uncompressed models to compressed checkpoints and serving execution. The `TestvLLM` class (`tests/e2e/test_vllm.py`) exercises the `oneshot`, `model_free_ptq`, and `convert_checkpoint` pathways, validating output via sanity prompts and uploading verified artifacts to the Hugging Face Hub [tests/e2e/test_vllm.py:62-145]().

Concurrently, the `TestLMEval` class (`tests/lmeval/test_lmeval.py`) performs recovery testing using `lm-evaluation-harness`. It compares compressed model accuracy against base model metrics cached via `LMEVAL_CACHE_FILE` to ensure accuracy retention thresholds are met [tests/testing_utils.py:20-27](), [tests/lmeval/test_lmeval.py:77-101]().

**Natural Language to Code: Recovery Validation Flow (`TestLMEval`, `run_oneshot_for_e2e_testing`, `LMEVAL_CACHE_FILE`)**
```mermaid
sequenceDiagram
    participant T as TestLMEval tests/lmeval/test_lmeval.py
    participant C as LMEVAL_CACHE_FILE tests/testing_utils.py
    participant L as lm_eval_subprocess tests/lmeval/run_lmeval.py
    participant O as oneshot tests/e2e/e2e_utils.py

    T->>C: Check for cached base results
    alt Cache Miss
        T->>L: Evaluate Base Model
        L-->>T: Base Metrics
        T->>C: Store Base Metrics
    else Cache Hit
        C-->>T: Load Base Metrics
    end
    T->>O: Apply Compression run_oneshot_for_e2e_testing
    O-->>T: Compressed Model
    T->>L: Evaluate Compressed Model
    L-->>T: Compressed Metrics
    T->>T: Validate Recovery recovery_threshold
```

For details, see [End-to-End Testing](#11.2).

Sources: [tests/e2e/test_vllm.py:62-145](), [tests/lmeval/test_lmeval.py:77-101](), [tests/testing_utils.py:20-27]()

---

## CI/CD Workflows

Automated testing runs through GitHub Actions and Buildkite pipelines. These pipelines orchestrate execution across high-performance GPU nodes (such as H100 and L4) and Intel XPU runners, gating runs using PR labels, change detection filters, and cadence configurations.

For details, see [CI/CD Workflows](#11.3).

Sources: [.buildkite/pipeline.yml:1-30]()

---

# Page: Test Structure & Markers

# Test Structure & Markers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/Makefile](docs/Makefile)
- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [pyproject.toml](pyproject.toml)
- [tests/e2e/e2e_utils.py](tests/e2e/e2e_utils.py)
- [tests/e2e/moe_configs/fp8_dynamic_moe.yaml](tests/e2e/moe_configs/fp8_dynamic_moe.yaml)
- [tests/e2e/test_vllm.py](tests/e2e/test_vllm.py)
- [tests/examples/__init__.py](tests/examples/__init__.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)
- [tests/llmcompressor/conftest.py](tests/llmcompressor/conftest.py)
- [tests/llmcompressor/modifiers/quantization/test_quantization_ddp.py](tests/llmcompressor/modifiers/quantization/test_quantization_ddp.py)
- [tests/llmcompressor/transformers/smoothquant/__init__.py](tests/llmcompressor/transformers/smoothquant/__init__.py)
- [tests/llmcompressor/transformers/smoothquant/test_smoothquant_distributed.py](tests/llmcompressor/transformers/smoothquant/test_smoothquant_distributed.py)
- [tests/lmeval/run_lmeval.py](tests/lmeval/run_lmeval.py)
- [tests/lmeval/test_lmeval.py](tests/lmeval/test_lmeval.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



This page documents the pytest marker system, configuration classes, test organization structure, and example-script testing infrastructure used in `llm-compressor`. It covers how tests are categorized using markers, the use of `BaseTestConfig` and `TestConfig` for execution control, cadence-based filtering, and the validation of end-to-end example scripts.

## Purpose & Scope

The `llm-compressor` test suite uses a structured system of pytest markers, Pydantic configuration models, and specialized test drivers to manage everything from fast unit tests to multi-hour GPU-intensive end-to-end evaluations and example script validations. This page explains how tests are organized, categorized, and executed across different CI cadences and hardware environments.

**Sources:** [tests/testing_utils.py:29-91](), [tests/lmeval/test_lmeval.py:73-97](), [tests/examples/test_example_scripts.py:16-39]()

## 1. Test Organization & Suites

The test codebase is organized into distinct subdirectories under `tests/`, each targeting a specific tier of the testing pyramid:

- **`tests/e2e/`**: End-to-end integration tests (`TestvLLM`) that execute complete compression workflows (`oneshot`, `model_free_ptq`, `convert_checkpoint`) and validate deployment compatibility by spawning vLLM servers [tests/e2e/test_vllm.py:62-77]().
- **`tests/lmeval/`**: Model evaluation tests (`TestLMEval`) that run accuracy and recovery assessments using the `lm-evaluation-harness` across benchmark tasks like `gsm8k` [tests/lmeval/test_lmeval.py:29-77]().
- **`tests/examples/`**: Example validation tests that execute scripts from the `examples/` directory in isolated subprocesses and verify generated checkpoints against expected `CompressionFormat` standards [tests/examples/test_example_scripts.py:16-39]().
- **Root test utilities (`tests/testing_utils.py`)**: Shared infrastructure providing Pydantic base configurations (`BaseTestConfig`), dataset processing helpers, and hardware gating decorators [tests/testing_utils.py:1-27]().

**Sources:** [tests/e2e/test_vllm.py:62-77](), [tests/lmeval/test_lmeval.py:29-77](), [tests/examples/test_example_scripts.py:16-39](), [tests/testing_utils.py:1-27]()

## 2. Pytest Markers & Hardware Decorators

Pytest behavior and test selection are governed by custom markers registered in `pyproject.toml` and custom hardware requirement decorators in `tests/testing_utils.py`.

### Registered Markers
The test suite defines standard markers in `[tool.pytest.ini_options]` to allow selective execution:
- `smoke`: quick tests checking basic functionality [pyproject.toml:19-19]().
- `sanity`: ensures new changes do not break existing features [pyproject.toml:20-20]().
- `regression`: regression tests for major functions [pyproject.toml:21-21]().
- `integration`: third-party service integration tests [pyproject.toml:22-22]().
- `unit`: code correctness and unit regression tests [pyproject.toml:23-23]().
- `example`: tests targeting code within the `examples/` directory [pyproject.toml:24-24]().
- `multi_gpu`: tests requiring multiple accelerators [pyproject.toml:25-25]().

### Hardware Decorators
- **`requires_gpu(n)`**: A custom decorator that inspects accelerator availability via `torch.accelerator.device_count()` and skips tests if fewer than `n` GPUs are present [tests/testing_utils.py:255-274]().

Title: Pytest Execution and Gating Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Requirement: Run multi-GPU W4A16 Llama test"]
    end

    subgraph "Code Entity Space"
        PYPROJECT["pyproject.toml: tool.pytest.ini_options"]
        MARKER["@pytest.mark.multi_gpu"]
        DECORATOR["requires_gpu(2)"]
        CHECK["torch.accelerator.device_count() >= 2"]
        SKIP["pytest.skip()"]
        RUN["Execute Test Routine"]

        REQ --> MARKER
        MARKER --> DECORATOR
        DECORATOR --> CHECK
        CHECK -->|False| SKIP
        CHECK -->|True| RUN
    end
```

**Sources:** [pyproject.toml:17-26](), [tests/testing_utils.py:255-274]()

## 3. Test Configuration System & Cadence

Configuration-driven testing relies on Pydantic models to parse YAML test manifests and coordinate execution frequency via cadences.

### Configuration Hierarchy
- **`BaseTestConfig`**: Defines foundational test attributes including `cadence`, `model`, `scheme`, `recipe`, `entrypoint`, `dataset_id`, `quant_type`, and `num_gpus` [tests/testing_utils.py:29-130]().
- **`LmEvalConfig`**: Specifies evaluation parameters like `task`, `num_fewshot`, `limit`, and `recovery_threshold` [tests/lmeval/test_lmeval.py:25-46]().
- **`TestConfig` (LmEval)**: Extends `BaseTestConfig` with an embedded `lmeval` instance of type `LmEvalConfig` [tests/lmeval/test_lmeval.py:48-63]().

### Cadence Filtering Logic
Tests evaluate their execution eligibility by comparing the `CADENCE` environment variable against the `cadence` field defined in the test YAML file (`commit`, `nightly`, `weekly`, or `release`). Setting `CADENCE=release` forces all tests to execute regardless of individual configuration settings [tests/lmeval/test_lmeval.py:107-113]().

Title: Cadence Filtering Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Check if nightly test should run"]
    end

    subgraph "Code Entity Space"
        ENV_VAR["os.environ.get('CADENCE')"]
        YAML_CONFIG["TestConfig.cadence"]
        SETUP_FN["TestLMEval.set_up()"]
        SKIP_LOGIC["pytest.skip('cadence mismatch')"]
        EXEC_TEST["TestLMEval.test_lm_eval()"]

        REQ --> ENV_VAR
        ENV_VAR --> SETUP_FN
        YAML_CONFIG --> SETUP_FN
        SETUP_FN --> COND{"cadence == 'release' or cadence in expected_cadence"}
        COND -->|False| SKIP_LOGIC
        COND -->|True| EXEC_TEST
    end
```

**Sources:** [tests/testing_utils.py:39-44](), [tests/lmeval/test_lmeval.py:25-63](), [tests/lmeval/test_lmeval.py:107-113]()

## 4. Example Script Tests

The `tests/examples/test_example_scripts.py` module validates end-to-end example scripts located in the root `examples/` directory [tests/examples/test_example_scripts.py:1-39]().

### TestCase Dataclass & Verification
Example tests use the `TestCase` namedtuple to define target script paths, command-line flags, preprocessing hooks, expected compression formats, and output directory prefixes [tests/examples/test_example_scripts.py:29-59](). 
The default verification function, `verify_quantization_config`, asserts that exactly one output directory matching the expected prefix is generated and inspects the resulting `config.json` to confirm that `quantization_config.format` matches the expected `CompressionFormat` enum [tests/examples/test_example_scripts.py:16-27]().

**Sources:** [tests/examples/test_example_scripts.py:1-39]()

## 5. Execution Infrastructure & Conftest Fixtures

Test execution is coordinated through `Makefile` targets and pytest configuration hooks.

### Makefile Test Targets
- `make test`: Runs standard pytest routines while ignoring lmeval and tools directories (`pytest -ra tests --ignore tests/lmeval --ignore tests/tools`) [Makefile:38-42]().
- `make test-xpu`: Executes Intel XPU-specific tests using `pytest-xpu.ini` [Makefile:43-47]().

**Sources:** [Makefile:38-47](), [pyproject.toml:17-26]()

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/configs/fp4_nvfp4a16.yaml](tests/e2e/configs/fp4_nvfp4a16.yaml)
- [tests/e2e/configs/fp8_block.yaml](tests/e2e/configs/fp8_block.yaml)
- [tests/e2e/configs/fp8_dynamic_per_token.yaml](tests/e2e/configs/fp8_dynamic_per_token.yaml)
- [tests/e2e/configs/fp8_weight_only_channel.yaml](tests/e2e/configs/fp8_weight_only_channel.yaml)
- [tests/e2e/configs/fp8_weight_only_tensor.yaml](tests/e2e/configs/fp8_weight_only_tensor.yaml)
- [tests/e2e/configs/int8_channel_weight_static_per_tensor_act.yaml](tests/e2e/configs/int8_channel_weight_static_per_tensor_act.yaml)
- [tests/e2e/configs/w8a8_static_asym.yaml](tests/e2e/configs/w8a8_static_asym.yaml)
- [tests/e2e/e2e_utils.py](tests/e2e/e2e_utils.py)
- [tests/e2e/moe_configs/fp8_dynamic_moe.yaml](tests/e2e/moe_configs/fp8_dynamic_moe.yaml)
- [tests/e2e/test_vllm.py](tests/e2e/test_vllm.py)
- [tests/llmcompressor/modeling/test_moe_context.py](tests/llmcompressor/modeling/test_moe_context.py)
- [tests/llmcompressor/transformers/compression/configs/actorder_weight_1.1b.yaml](tests/llmcompressor/transformers/compression/configs/actorder_weight_1.1b.yaml)
- [tests/llmcompressor/transformers/compression/configs/channelwise_1.1b.yaml](tests/llmcompressor/transformers/compression/configs/channelwise_1.1b.yaml)
- [tests/llmcompressor/transformers/compression/configs/fp8_1.1b.yaml](tests/llmcompressor/transformers/compression/configs/fp8_1.1b.yaml)
- [tests/llmcompressor/transformers/compression/configs/group_1.1b.yaml](tests/llmcompressor/transformers/compression/configs/group_1.1b.yaml)
- [tests/llmcompressor/transformers/compression/configs/inputs_1.1b.yaml](tests/llmcompressor/transformers/compression/configs/inputs_1.1b.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/fp8_dynamic.yaml](tests/llmcompressor/transformers/compression/decompression_configs/fp8_dynamic.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/w4a16.yaml](tests/llmcompressor/transformers/compression/decompression_configs/w4a16.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/w8a16_dense.yaml](tests/llmcompressor/transformers/compression/decompression_configs/w8a16_dense.yaml)
- [tests/llmcompressor/transformers/compression/decompression_configs/w8a8.yaml](tests/llmcompressor/transformers/compression/decompression_configs/w8a8.yaml)
- [tests/llmcompressor/transformers/compression/recipes/new_quant_fp8.yaml](tests/llmcompressor/transformers/compression/recipes/new_quant_fp8.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/fp8_dynamic.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/fp8_dynamic.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/w4a16.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/w4a16.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/w8a16.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/w8a16.yaml)
- [tests/llmcompressor/transformers/compression/run_compressed_configs/w8a8.yaml](tests/llmcompressor/transformers/compression/run_compressed_configs/w8a8.yaml)
- [tests/llmcompressor/transformers/compression/test_compression_ddp.py](tests/llmcompressor/transformers/compression/test_compression_ddp.py)
- [tests/llmcompressor/transformers/compression/test_decompress.py](tests/llmcompressor/transformers/compression/test_decompress.py)
- [tests/llmcompressor/transformers/compression/test_quantization.py](tests/llmcompressor/transformers/compression/test_quantization.py)
- [tests/llmcompressor/transformers/compression/test_run_compressed.py](tests/llmcompressor/transformers/compression/test_run_compressed.py)
- [tests/lmeval/run_lmeval.py](tests/lmeval/run_lmeval.py)
- [tests/lmeval/test_lmeval.py](tests/lmeval/test_lmeval.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



This page provides full technical documentation for the end-to-end (E2E) testing infrastructure in `llm-compressor`. The E2E test suite validates that compressed models maintain numerical correctness, functional stability under the vLLM serving engine, and accuracy retention against baseline models using the `lm-evaluation-harness`.

---

## 1. Core Test Classes: TestvLLM and TestLMEval

The testing infrastructure relies on two primary test orchestrators: `TestvLLM` [tests/e2e/test_vllm.py:62]() and `TestLMEval` [tests/lmeval/test_lmeval.py:77](). These classes execute in isolated Python environments to emulate CI conditions and verify deployment compatibility.

### TestvLLM
`TestvLLM` handles functional validation by executing three pathways via `compress_model` [tests/e2e/test_vllm.py:107]():
- `oneshot`: Executes `run_oneshot_for_e2e_testing` [tests/e2e/e2e_utils.py:78]() using active calibration datasets and compression recipes.
- `model_free_ptq`: Executes `run_model_free_ptq_for_e2e_testing` [tests/e2e/e2e_utils.py:18]() for layer-wise weight quantization without activation collection.
- `convert_checkpoint`: Executes `run_convert_checkpoint_for_e2e_testing` [tests/e2e/e2e_utils.py:17]() for pre-baked recipe conversions.

Once saved, `TestvLLM` spins up a vLLM engine instance (`tests/e2e/run_vllm.py`) to run sanity prompts [tests/e2e/test_vllm.py:37-46]() and optionally uploads artifacts to the Hugging Face Hub [tests/e2e/test_vllm.py:147-173]().

### TestLMEval
`TestLMEval` performs quantitative accuracy regression testing. It evaluates both the base model and the quantized artifact through `lm_eval.simple_evaluate` [tests/lmeval/run_lmeval.py:51]() executed in a subprocess using `VLLM_PYTHON_ENV` [tests/lmeval/test_lmeval.py:143]().

### Code Entity Execution Flow Diagram
```mermaid
graph TB
    subgraph "tests/e2e/test_vllm.py"
        TestvLLM["TestvLLM.test_vllm"] --> Compress["TestvLLM.compress_model"]
        Compress --> RunOneshot["run_oneshot_for_e2e_testing"]
        Compress --> RunPTQ["run_model_free_ptq_for_e2e_testing"]
        Compress --> RunConvert["run_convert_checkpoint_for_e2e_testing"]
        Compress --> Upload["TestvLLM.maybe_upload_to_hub"]
    end

    subgraph "tests/lmeval/test_lmeval.py"
        TestLMEval["TestLMEval.test_lm_eval"] --> EvalBase["_eval_base_model"]
        TestLMEval --> EvalComp["_eval_compressed_model"]
        EvalComp --> RunLMEvalScript["tests/lmeval/run_lmeval.py"]
        TestLMEval --> ValidateRec["_validate_recovery"]
    end

    RunOneshot --> Save["save_model_and_processor"]
    Save --> EvalBase
    Save --> EvalComp
```
Sources: [tests/e2e/test_vllm.py:62-174](), [tests/lmeval/test_lmeval.py:77-162](), [tests/lmeval/run_lmeval.py:27-70]()

---

## 2. E2E Config and Recipe YAMLs

Test cases are parameterized through configuration YAML files located in `tests/e2e/configs/` and `tests/lmeval/configs/`. These configurations are parsed into Pydantic models to enforce strict schema validation.

### Configuration Classes
- `BaseTestConfig` [tests/testing_utils.py:29](): Defines shared execution parameters such as `cadence`, `model`, `scheme`, `recipe`, `entrypoint`, `dataset_id`, `num_calibration_samples`, `save_dir`, and hardware requirements (`num_gpus`, `gpu_memory_utilization`).
- `TestConfig` [tests/lmeval/test_lmeval.py:48](): Extends `BaseTestConfig` by injecting an `LmEvalConfig` [tests/lmeval/test_lmeval.py:25]() sub-model that governs evaluation tasks, fewshot counts, limit samples, and `recovery_threshold` definitions.

```yaml
# Example Configuration Schema Structure
cadence: "nightly"
model: "meta-llama/Meta-Llama-3-8B-Instruct"
scheme: "FP8_DYNAMIC"
dataset_id: "perfectblend"
num_calibration_samples: 512
entrypoint: "oneshot"
num_gpus: 1
```

Sources: [tests/testing_utils.py:29-157](), [tests/lmeval/test_lmeval.py:25-64]()

---

## 3. Compression DDP and Run-Compressed Tests

Distributed Data Parallel (DDP) compression and model run-compressed tests verify that multi-rank execution and quantized tensor loaders yield identical arithmetic behavior to single-gpu references.

### Compression DDP Testing
Multi-gpu smoke tests (`tests/llmcompressor/transformers/compression/test_compression_ddp.py`) verify that cross-rank synchronization of statistics (such as observers, Hessians, and activation scales) computes identical weights across ranks [tests/llmcompressor/transformers/compression/test_compression_ddp.py:1-6]. 

When `num_gpus > 1`, `run_oneshot_for_e2e_testing` invokes `launch_ddp` [tests/e2e/e2e_utils.py:114](), which spawns torchrun execution over `run_oneshot_ddp` [tests/e2e/e2e_utils.py:184](). Each rank receives a partitioned data loader via `get_rank_partition` [tests/llmcompressor/transformers/compression/test_compression_ddp.py:33]().

### DDP Execution Architecture
```mermaid
graph TB
    subgraph "tests/e2e/e2e_utils.py"
        RunOneshot["run_oneshot_for_e2e_testing<br/>(num_gpus > 1)"] --> LaunchDDP["launch_ddp()"]
    end

    subgraph "tests/e2e/run_oneshot_ddp.py"
        LaunchDDP --> TorchRun["torchrun subprocess"]
        TorchRun --> InitDist["init_dist()"]
        InitDist --> RankPartition["get_rank_partition()"]
        RankPartition --> OneshotExec["oneshot() with DDP Hook Sync"]
        OneshotExec --> SaveRankZero["Save checkpoint on Rank 0"]
    end
```
Sources: [tests/llmcompressor/transformers/compression/test_compression_ddp.py:1-113](), [tests/e2e/e2e_utils.py:114-137](), [tests/e2e/e2e_utils.py:184-215]()

### Run-Compressed & Decompression Tests
The `test_run_compressed.py` suite compares generation outputs between models loaded via `CompressedTensorsConfig(dequantize=True)` and uncompressed base model references [tests/llmcompressor/transformers/compression/test_run_compressed.py:15-50](). Similarly, `test_decompress.py` validates `ModelCompressor().decompress_model()` matches Hugging Face's `HFQuantizer` integration [tests/llmcompressor/transformers/compression/test_decompress.py:12-50]().

Sources: [tests/llmcompressor/transformers/compression/test_compression_ddp.py:1-199](), [tests/llmcompressor/transformers/compression/test_run_compressed.py:1-50](), [tests/llmcompressor/transformers/compression/test_decompress.py:1-50]()

---

## 4. LM Eval Caching System

To prevent redundant evaluations of uncompressed base models across CI runs, `llm-compressor` implements a persistent CSV-backed caching mechanism.

### Cache Implementation Details
- `LMEvalCacheKey` [tests/testing_utils.py:325-381](): Constructs a unique signature based on model weights, task name, few-shot parameters, batch size, and execution seeds.
- `cached_lm_eval_run` [tests/testing_utils.py:431-462](): A decorator wrapping base model evaluation. It checks `.lmeval_cache/cache.csv` [tests/testing_utils.py:25-26](); on a cache hit, the precomputed metric dictionaries are returned immediately without launching a subprocess evaluation. Setting `DISABLE_LMEVAL_CACHE=1` bypasses this mechanism [tests/testing_utils.py:20-24].

Sources: [tests/testing_utils.py:20-27](), [tests/testing_utils.py:325-462]()

---

## 5. Recovery Validation

`TestLMEval` enforces quality control by validating that compressed model accuracy satisfies a configurable retention fraction of the base model.

### Validation Algorithm
The recovery validation logic computes whether the degradation ratio between the compressed model metric and the base model metric stays above `recovery_threshold` (default: 0.95) [tests/lmeval/test_lmeval.py:34-36]:

$$\text{Recovery} = \frac{\text{Metric}_{\text{compressed}}}{\text{Metric}_{\text{base}}}$$

If $\text{Recovery} \geq \text{threshold}$, the test passes; otherwise, pytest raises an assertion error [tests/lmeval/test_lmeval.py:257-288].

Sources: [tests/lmeval/test_lmeval.py:34-36](), [tests/lmeval/test_lmeval.py:257-288]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contribute-research/SKILL.md](.agents/skills/contribute-research/SKILL.md)
- [.agents/skills/contribute-research/templates/research-entry.md](.agents/skills/contribute-research/templates/research-entry.md)
- [.buildkite/gpu-tests/gpu-tests-H100.yml](.buildkite/gpu-tests/gpu-tests-H100.yml)
- [.buildkite/gpu-tests/gpu-tests-L4.yml](.buildkite/gpu-tests/gpu-tests-L4.yml)
- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.buildkite/xpu-tests/docker/Dockerfile.xpu](.buildkite/xpu-tests/docker/Dockerfile.xpu)
- [.buildkite/xpu-tests/scripts/image-build-xpu.sh](.buildkite/xpu-tests/scripts/image-build-xpu.sh)
- [.buildkite/xpu-tests/scripts/run-tests-xpu.sh](.buildkite/xpu-tests/scripts/run-tests-xpu.sh)
- [.buildkite/xpu-tests/xpu-tests-B60.yml](.buildkite/xpu-tests/xpu-tests-B60.yml)
- [.github/workflows/linkcheck.yml](.github/workflows/linkcheck.yml)
- [.github/workflows/linkspector/linkspector.yml](.github/workflows/linkspector/linkspector.yml)
- [.github/workflows/quality-check.yaml](.github/workflows/quality-check.yaml)
- [.github/workflows/set-comment.yaml](.github/workflows/set-comment.yaml)
- [docs/getting-started/install.md](docs/getting-started/install.md)
- [docs/guides/saving_a_model.md](docs/guides/saving_a_model.md)
- [docs/research/index.md](docs/research/index.md)
- [docs/research/reap-moe-sparsity-ablations-soyr-redhat.md](docs/research/reap-moe-sparsity-ablations-soyr-redhat.md)
- [docs/steps/compress.md](docs/steps/compress.md)
- [docs/steps/deploy.md](docs/steps/deploy.md)
- [docs/stylesheets/research.css](docs/stylesheets/research.css)
- [pytest-xpu.ini](pytest-xpu.ini)
- [src/llmcompressor/args/README.md](src/llmcompressor/args/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/llmcompressor/modifiers/qad/test_base.py](tests/llmcompressor/modifiers/qad/test_base.py)
- [tests/llmcompressor/modifiers/quantization/test_handling_shared_embeddings.py](tests/llmcompressor/modifiers/quantization/test_handling_shared_embeddings.py)
- [tests/llmcompressor/transformers/data/test_preprocessing_func_deprecation.py](tests/llmcompressor/transformers/data/test_preprocessing_func_deprecation.py)
- [zensical.toml](zensical.toml)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) infrastructure for `llm-compressor`. The project utilizes GitHub Actions for static analysis, documentation integrity, and basic orchestration, alongside Buildkite for high-performance GPU testing on H100, L4, and Intel XPU hardware.

## Overview

The `llm-compressor` project utilizes specialized workflows to maintain stability across heterogeneous hardware and diverse compression algorithms.

| Workflow System | Primary Purpose | Runner Type | Key Features |
|---------------|-----------------|-------------|--------------|
| **GitHub Actions** | Static analysis, linting, docs | `ubuntu-latest` | `ruff`, `linkspector`, `stale` management |
| **Buildkite (L4)** | Base unit & regression tests | `RedHat-L4-GCP` | Multi-Python support, Coverage merge |
| **Buildkite (H100)** | Algorithm & E2E GPU tests | `RedHat-H100-WDC` | High-memory/High-compute tests |
| **Buildkite (XPU)** | Intel B60 acceleration tests | `RedHat-XPU-B60` | Docker-based XPU environment |

Sources: [.github/workflows/quality-check.yaml:1-33](), [.github/workflows/linkcheck.yml:1-56](), [.github/workflows/set-comment.yaml:1-22](), [.buildkite/gpu-tests/gpu-tests-H100.yml:1-114](), [.buildkite/gpu-tests/gpu-tests-L4.yml:1-103]()

## Workflow Architecture & Data Flow

The following diagram illustrates how GitHub events trigger specific workflows and how Buildkite handles specialized hardware pipelines.

### Workflow Trigger Logic
Title: "GitHub Event to Pipeline Mapping"
```mermaid
graph TD
    subgraph "GitHub_Event_Space"
        PR_Open["PR Opened/Sync"]
        PR_Label["PR Labeled 'ready'"]
        Push_Main["Push to main/release/*"]
    end

    subgraph "GitHub_Actions"
        QualCheck["quality-check.yaml"]
        LinkCheck["linkcheck.yml"]
        CommentBot["set-comment.yaml"]
    end

    subgraph "Buildkite_Orchestrator"
        MainPipe["pipeline.yml"]
        DetectXPU["if_changed: XPU Paths"]
    end

    subgraph "Buildkite_Hardware_Pipelines"
        L4_Base["gpu-tests-L4.yml"]
        H100_Tests["gpu-tests-H100.yml"]
        XPU_Tests["xpu-tests-B60.yml"]
    end

    PR_Open --> QualCheck
    PR_Open --> CommentBot
    PR_Open --> MainPipe
    
    MainPipe -- "meta-data get test-runner" --> H100_Tests
    MainPipe -- "meta-data get test-runner" --> L4_Base
    MainPipe --> DetectXPU
    DetectXPU -- "matches" --> XPU_Tests
    
    Push_Main --> QualCheck
    Push_Main --> LinkCheck
    Push_Main --> MainPipe
```

Sources: [.github/workflows/quality-check.yaml:2-6](), [.github/workflows/set-comment.yaml:2-5](), [.github/workflows/linkcheck.yml:3-7]()

## Runner Allocation and Hardware Strategy

The project utilizes a tiered runner strategy to balance cost and performance.

*   **GPU Runners**: Buildkite agents select between `H100` and `L4` queues. H100 runners use the `RedHat-H100-WDC` queue [.buildkite/gpu-tests/gpu-tests-H100.yml:12](), while L4 runners use `RedHat-L4-GCP` [.buildkite/gpu-tests/gpu-tests-L4.yml:12]() with Python versions `3.11` and `3.14` [.buildkite/gpu-tests/gpu-tests-H100.yml:71-72](), [.buildkite/gpu-tests/gpu-tests-L4.yml:60-61]().
*   **Intel XPU Runners**: A dedicated pipeline handles tests for Intel accelerators running inside Docker containers using `.buildkite/xpu-tests/scripts/run-tests-xpu.sh` [.buildkite/xpu-tests/scripts/run-tests-xpu.sh:18-37]().
*   **GitHub Runners**: `ubuntu-latest` is used for non-accelerated tasks like `Quality Checks` [.github/workflows/quality-check.yaml:18]() and `Check Markdown links` [.github/workflows/linkcheck.yml:18]().

Sources: [.buildkite/gpu-tests/gpu-tests-H100.yml:10-72](), [.buildkite/gpu-tests/gpu-tests-L4.yml:10-61](), [.buildkite/xpu-tests/scripts/run-tests-xpu.sh:18-37](), [.github/workflows/quality-check.yaml:18](), [.github/workflows/linkcheck.yml:18]()

## Change Detection and Ready Label Gating

To optimize resource usage, expensive tests and specialized hardware suites are gated.

### Change Detection Logic
The XPU and Transformers pipelines trigger conditionally based on file modifications. For instance, pull requests evaluate changed paths via `if_changed` blocks to include or exclude documentation, examples, and non-relevant directories [.buildkite/gpu-tests/gpu-tests-H100.yml:101-112](), [.buildkite/gpu-tests/gpu-tests-L4.yml:86-101]().

### Ready Label Gating
The `PR Reminder Comment Bot` triggers on `pull_request_target` when a PR is opened. It posts a comment reminding contributors to add the `ready` label only once code is complete and local testing has been performed [.github/workflows/set-comment.yaml:1-22]().

Sources: [.buildkite/gpu-tests/gpu-tests-H100.yml:97-114](), [.buildkite/gpu-tests/gpu-tests-L4.yml:85-103](), [.github/workflows/set-comment.yaml:1-22]()

## Test Configuration and Coverage

### Pytest and Hardware Integration
*   **XPU Test Configuration**: XPU testing uses `pytest-xpu.ini` to explicitly select validated test modules and paths such as `tests/llmcompressor/modifiers/quantization/test_group_size_validation.py` and `tests/llmcompressor/transformers/autoround/test_autoround_oneshot.py` [pytest-xpu.ini:1-10]().
*   **Coverage Reporting**: Buildkite pipelines include a "Combine Coverage" step that depends on the completion of base tests and executes `.buildkite/gpu-tests/scripts/combine-coverage.sh` when `code-coverage` metadata is enabled [.buildkite/gpu-tests/gpu-tests-H100.yml:74-86](), [.buildkite/gpu-tests/gpu-tests-L4.yml:63-75]().

Sources: [pytest-xpu.ini:1-10](), [.buildkite/gpu-tests/gpu-tests-H100.yml:74-86](), [.buildkite/gpu-tests/gpu-tests-L4.yml:63-75]()

## Code Entity Association

This diagram maps CI/CD configuration files to the specific tools, make targets, and scripts they invoke.

Title: "CI/CD Configuration to Code Entity Mapping"
```mermaid
graph LR
    subgraph "CI_Config_Files"
        QualYAML[".github/workflows/quality-check.yaml"]
        H100Pipe[".buildkite/gpu-tests/gpu-tests-H100.yml"]
        XPUExec[".buildkite/xpu-tests/scripts/run-tests-xpu.sh"]
        PytestIni["pytest-xpu.ini"]
    end

    subgraph "Code_Entities"
        MakeQual["make quality"]
        RunTests["run-tests.sh"]
        CombineCov["combine-coverage.sh"]
        MakeXPU["make test-xpu"]
    end

    subgraph "Tools"
        Ruff["ruff"]
        Pytest["pytest"]
        Uv["uv"]
        Docker["docker"]
    end

    QualYAML -- "installs" --> Uv
    QualYAML -- "executes" --> MakeQual
    MakeQual -- "triggers" --> Ruff
    H100Pipe -- "triggers" --> RunTests
    H100Pipe -- "triggers" --> CombineCov
    XPUExec -- "invokes" --> Docker
    XPUExec -- "runs" --> MakeXPU
    MakeXPU -- "uses" --> PytestIni
    PytestIni -- "configures" --> Pytest
```

Sources: [.github/workflows/quality-check.yaml:31-33](), [.buildkite/gpu-tests/gpu-tests-H100.yml:38-39](), [.buildkite/gpu-tests/gpu-tests-H100.yml:85-86](), [.buildkite/xpu-tests/scripts/run-tests-xpu.sh:18-36](), [pytest-xpu.ini:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [src/llmcompressor/modifiers/quantization/calibration.py](src/llmcompressor/modifiers/quantization/calibration.py)
- [src/llmcompressor/modifiers/quantization/quantization/base.py](src/llmcompressor/modifiers/quantization/quantization/base.py)
- [src/llmcompressor/modifiers/quantization/quantization/mixin.py](src/llmcompressor/modifiers/quantization/quantization/mixin.py)
- [src/llmcompressor/observers/__init__.py](src/llmcompressor/observers/__init__.py)
- [src/llmcompressor/observers/base.py](src/llmcompressor/observers/base.py)
- [src/llmcompressor/observers/helpers.py](src/llmcompressor/observers/helpers.py)
- [src/llmcompressor/observers/min_max.py](src/llmcompressor/observers/min_max.py)
- [src/llmcompressor/sentinel.py](src/llmcompressor/sentinel.py)
- [tests/llmcompressor/modifiers/calibration/test_lifecycle.py](tests/llmcompressor/modifiers/calibration/test_lifecycle.py)
- [tests/llmcompressor/modifiers/quantization/test_sequential_observation.py](tests/llmcompressor/modifiers/quantization/test_sequential_observation.py)
- [tests/llmcompressor/observers/test_helpers.py](tests/llmcompressor/observers/test_helpers.py)
- [tests/llmcompressor/observers/test_min_max.py](tests/llmcompressor/observers/test_min_max.py)
- [tests/llmcompressor/test_sentinel.py](tests/llmcompressor/test_sentinel.py)

</details>



This page provides definitions and technical details for codebase-specific terms, domain concepts, abbreviations, and architectural components within `llm-compressor`.

## Purpose and Scope
The glossary serves as the central reference for technical vocabulary used across the `llm-compressor` codebase, documentation, and research notes. It bridges high-level compression concepts (such as Post-Training Quantization, Expert Pruning, and Mixed-Precision Solvers) with their concrete implementations in Python classes, entry points, and pipelines.

Sources: [setup.py:82-97](), [README.md:27-33]()

---

## Core Architectural Entities

### CompressionSession
A singleton object that manages the lifecycle and state of a compression run. It acts as the central hub for coordinating `Modifier` execution and maintaining the `State` of the model being optimized.
*   **Implementation**: Defined in `CompressionSession` class [src/llmcompressor/core/session.py:24-110]().
*   **Access**: Retrieved via the `active_session()` function [src/llmcompressor/core/session.py:20-22]().

### State
A dataclass that holds the current status of the compression process, including the model, recipe, and any intermediate data like loss masks or calibration indices.
*   **Implementation**: `State` class [src/llmcompressor/core/state.py:21-45]().
*   **Key Fields**: `model`, `recipe`, `current_batch_idx`, and `loss_masks` [src/llmcompressor/core/state.py:30-45]().

### Modifier & Modifier Lifecycle
The base unit of compression logic. Modifiers implement specific algorithms (e.g., GPTQ, AWQ, AutoRound) and hook into the session lifecycle.
*   **Lifecycle Hooks**: `on_initialize`, `on_start`, `on_event`, `on_end`, `on_finalize` [src/llmcompressor/modifiers/modifier.py:25-80]().
*   **Implementation**: `Modifier` base class [src/llmcompressor/modifiers/modifier.py:25-80]().

### Recipe YAML
A YAML-based configuration that defines which `Modifier`s to apply, their parameters, and the order of execution.
*   **Implementation**: `Recipe` class [src/llmcompressor/recipe/recipe.py:27-42]().
*   **Creation**: Can be instantiated from strings, files, or lists of modifiers [src/llmcompressor/recipe/recipe.py:88-165]().

### Observer
A module attached to a `torch.nn.Module` to collect statistics (min, max, MSE) about weights or activations during a forward pass. These statistics are used to calculate quantization parameters (scale and zero point).
*   **Types**: `MinMaxObserver`, `MSEObserver`, and memoryless variants like `memoryless_minmax` and `memoryless_mse` [src/llmcompressor/modifiers/quantization/calibration.py:64-78]().
*   **Registry**: Observers are loaded via `Observer.load_from_registry` [src/llmcompressor/modifiers/quantization/calibration.py:80-82]().
*   **Base Class**: `Observer` base class [src/llmcompressor/observers/base.py:29-190]().

### Pipeline Components (`SequentialTracer`, `Subgraph`, `IntermediatesCache`)
*   **SequentialTracer**: A specialized tracer that partitions a model into subgraphs based on sequential targets without tracing inside atomic modules [src/llmcompressor/pipelines/sequential/helpers.py:171-180]().
*   **Subgraph**: A portion of the model's computational graph identified during tracing [src/llmcompressor/pipelines/sequential/helpers.py:34-47]().
*   **IntermediatesCache**: A specialized cache used by the `SequentialPipeline` to store intermediate activations between subgraphs, handling data movement between GPU and CPU [src/llmcompressor/pipelines/cache.py:33-56]().

Sources: [src/llmcompressor/core/session.py:20-110](), [src/llmcompressor/core/state.py:21-45](), [src/llmcompressor/modifiers/modifier.py:25-80](), [src/llmcompressor/recipe/recipe.py:27-165](), [src/llmcompressor/modifiers/quantization/calibration.py:36-82](), [src/llmcompressor/observers/base.py:29-190](), [src/llmcompressor/pipelines/cache.py:33-102](), [src/llmcompressor/pipelines/sequential/helpers.py:34-180]()

---

## Quantization Strategies & Formats

### PTQ & RTN
*   **PTQ (Post-Training Quantization)**: Applying quantization to a pre-trained model using calibration data without full retraining [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31]().
*   **RTN (Round-To-Nearest)**: A basic quantization strategy that maps floating-point values to the nearest integer grid points without error compensation.

### Quantization Strategies
Defines the granularity of the quantization parameters:
*   **TENSOR**: One scale/zero-point for the entire tensor [src/llmcompressor/observers/helpers.py:66-68]().
*   **CHANNEL**: One scale/zero-point per output channel (weights only) [src/llmcompressor/observers/helpers.py:73-75]().
*   **GROUP / TENSOR_GROUP**: Scales/zero-points shared across a block of values (e.g., `group_size=128`) [src/llmcompressor/observers/helpers.py:77-79]().
*   **BLOCK**: 2D block-wise quantization (e.g. for MXFP4/NVFP4) [src/llmcompressor/observers/helpers.py:81-97]().
*   **TOKEN**: Dynamic quantization per token (activations only) [src/llmcompressor/observers/helpers.py:112-115]().
*   **ATTN_HEAD**: Quantization per attention head [src/llmcompressor/observers/helpers.py:153-155]().

### Quantization Schemes & Formats
*   **W8A8 / W4A16 / W4A4**: Bit-width configurations denoting weight and activation precisions (e.g., 8-bit weights and 8-bit activations).
*   **FP8 / NVFP4 / MXFP4 / MXFP8**: Floating-point quantization formats, including NVIDIA FP4 (NVFP4) and Microscaling Formats (MXFP) supported by modern hardware acceleration [README.md:61-75]().
*   **compressed-tensors**: The native serialization format for saved models, fully compatible with vLLM [src/setup.py:136-139](), [README.md:31]().
*   **KV Cache Quantization**: Quantizing Key and Value tensors stored during inference to save memory [src/llmcompressor/modifiers/quantization/quantization/mixin.py:97-107]().

Sources: [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31](), [src/llmcompressor/observers/helpers.py:63-157](), [src/setup.py:136-139](), [README.md:31-69]()

---

## Advanced Algorithms & Modifiers

### GPTQ
A layer-wise post-training quantization algorithm that uses second-order Hessian information to compensate for quantization error [src/llmcompressor/modifiers/gptq/base.py:47-122]().
*   **dampening_frac**: A fraction added to the diagonal of the Hessian matrix to ensure numerical stability during inversion [src/llmcompressor/modifiers/gptq/base.py:127]().
*   **actorder**: Activation ordering in GPTQ that sorts columns by activation magnitude to prioritize sensitive weights [src/llmcompressor/modifiers/gptq/base.py:128]().

### AWQ & SmoothQuant & AutoRound
*   **AWQ (Activation-Aware Weight Quantization)**: Protects salient weights by scaling them based on activation magnitudes using grid search optimization.
*   **SmoothQuant**: Migrates quantization difficulty from activations to weights via channel-wise smoothing scales [src/llmcompressor/modifiers/transform/smoothquant/base.py:34-75]().
*   **AutoRound**: Uses signed gradient descent (SignSGD) and block-wise loss to optimize rounding values and weight clipping [src/llmcompressor/modifiers/autoround/base.py:104-165]().

### SpinQuant & QuIP
Rotation-based quantization techniques that apply random or Hadamard rotations to suppress activation outliers before quantization [src/llmcompressor/modifiers/transform/spinquant/base.py:35-85](), [src/llmcompressor/modifiers/transform/quip/base.py:25-73]().

### HIGGS & QAD
*   **HIGGS**: Collects layer-wise MSE sensitivity data and formulates an integer linear program (ILP) to select an optimal mixed-precision configuration for a target average bitwidth [README.md:54]().
*   **QAD (Quantization-Aware Distillation)**: Runs distillation after weight quantization within the same recipe using cached calibration outputs as the teacher [README.md:55]().

### REAP, MoNE & MoE Linearization
*   **REAP**: Router-weighted Expert Activation Pruning for structural removal of less-relevant MoE experts based on calibration saliency [README.md:57]().
*   **MoNE**: Collapses low-saliency experts into constant "novice" vectors while keeping the router at full width [README.md:58]().
*   **MoE Linearization**: Converting sparse Mixture of Experts structures into uniform execution layouts for compression compatibility.

### MTP (Multi-Token Prediction)
Layer handling for models featuring multi-token prediction heads, ensuring compatibility during compression and checkpoint saving [README.md:62]().

Sources: [src/llmcompressor/modifiers/gptq/base.py:47-175](), [src/llmcompressor/modifiers/transform/smoothquant/base.py:34-75](), [src/llmcompressor/modifiers/autoround/base.py:104-165](), [README.md:52-62]()

---

## Pipeline, Execution & Operational Terms

### Onloading & Offloading
*   **Sequential Onloading**: Decompressing and loading one layer or subgraph at a time into GPU memory during sequential pipeline execution [README.md:56]().
*   **Disk Offloading**: Streaming model weights from disk storage to execution hardware to support extremely large models under memory constraints [README.md:32]().

### Model-Free PTQ & Checkpoint Conversion
*   **Model-Free PTQ**: Quantizing weights directly from safetensors checkpoints without instantiating the full PyTorch model class [src/llmcompressor/entrypoints/model_free/process.py:74-126]().
*   **convert_checkpoint**: Entrypoint utilities for converting external checkpoints (AutoAWQ, ModelOpt NVFP4, etc.) into compatible `compressed-tensors` layouts [README.md:52-60]().

### Operational Metrics & Parameters
*   **imatrix**: Importance matrix gathered during calibration to weight quantization error calculations [README.md:59]().
*   **propagate_error**: A strategy in sequential pipelines where quantization error from one layer is passed to subsequent layers [src/llmcompressor/pipelines/sequential/pipeline.py:162-171]().
*   **Recovery Threshold**: A performance accuracy target used in end-to-end evaluations to verify that compressed models retain a required percentage of baseline accuracy [tests/llmcompressor/transformers/test_e2e.py:45-55]().
*   **Cadence**: A test marker classification indicating how frequently a test runs (e.g., commit, daily) [src/llmcompressor/utils/test/helpers.py:25-35]().

Sources: [README.md:32-59](), [src/llmcompressor/entrypoints/model_free/process.py:74-126](), [src/llmcompressor/pipelines/sequential/pipeline.py:162-171](), [tests/llmcompressor/transformers/test_e2e.py:45-55](), [src/llmcompressor/utils/test/helpers.py:25-35]()

---

## Mapping "Natural Language Space" to "Code Entity Space"

### Diagram 1: Calibration and Quantization Flow
This diagram maps high-level calibration and observation concepts to their underlying code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Model Calibration and Quantization]"
        A["Configure Quantization Scheme"] --> B["Initialize Observers"]
        B --> C["Accumulate Calibration Statistics"]
        C --> D["Update Quantization Parameters"]
    end

    subgraph "CodeEntitySpace[src/llmcompressor/modifiers/quantization/]"
        direction TB
        Mixin["QuantizationMixin"] --> Init["initialize_quantization()"]
        Init --> Obs["Observer.load_from_registry()"]
        Obs --> RunObs["observe()"]
        RunObs --> UpQ["update_qparams()"]
    end

    A -.-> Mixin
    B -.-> Obs
    C -.-> RunObs
    D -.-> UpQ
```
Sources: [src/llmcompressor/modifiers/quantization/quantization/mixin.py:59-128](), [src/llmcompressor/modifiers/quantization/calibration.py:36-183]()

### Diagram 2: Sequential Execution and Subgraph Caching
This diagram bridges memory-efficient layerwise pipeline execution to its code implementations.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace[Sequential Offloading and Subgraphs]"
        Concept1["Partition Large Model"]
        Concept2["Execute Subgraph Sequentially"]
        Concept3["Cache Intermediates on CPU"]
    end

    subgraph "CodeEntitySpace[src/llmcompressor/pipelines/]"
        direction TB
        Pipe["SequentialPipeline"] --> Trace["trace_subgraphs()"]
        Trace --> ST["SequentialTracer"]
        ST --> SG["list[Subgraph]"]
        Pipe --> Cache["IntermediatesCache"]
        SG --> FWD["Subgraph.forward()"]
        FWD --> Store["Cache.store()"]
        Store --> CPU["torch.device('cpu')"]
    end

    Concept1 -.-> Trace
    Concept2 -.-> FWD
    Concept3 -.-> Cache
```
Sources: [src/llmcompressor/pipelines/sequential/pipeline.py:52-174](), [src/llmcompressor/pipelines/cache.py:33-102](), [src/llmcompressor/pipelines/sequential/helpers.py:34-180]()

---

## Comprehensive Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **PTQ** | Post-Training Quantization of weights and activations using calibration data. | [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31]() |
| **RTN** | Round-To-Nearest quantization without advanced error compensation. | [src/llmcompressor/modifiers/quantization/quantization/base.py:26-58]() |
| **GPTQ** | Second-order Hessian layer-wise post-training quantization. | [src/llmcompressor/modifiers/gptq/base.py:47-122]() |
| **AWQ** | Activation-Aware Weight Quantization using grid search. | [src/llmcompressor/modifiers/transform/awq/base.py:23-50]() |
| **AutoRound** | Signed gradient descent rounding optimization. | [src/llmcompressor/modifiers/autoround/base.py:104-165]() |
| **HIGGS** | ILP-based mixed-precision solver using MSE sensitivity. | [README.md:54]() |
| **QAD** | Quantization-Aware Distillation flow after weight quantization. | [README.md:55]() |
| **SmoothQuant** | Activation smoothing migration for W8A8 quantization. | [src/llmcompressor/modifiers/transform/smoothquant/base.py:34-75]() |
| **SpinQuant / QuIP** | Rotation-based outlier suppression techniques. | [src/llmcompressor/modifiers/transform/spinquant/base.py:35-85]() |
| **REAP** | Router-weighted Expert Activation Pruning for MoE models. | [src/llmcompressor/modifiers/pruning/reap/base.py:24-40]() |
| **MoNE** | Collapsing low-saliency experts into constant novice vectors. | [README.md:58]() |
| **compressed-tensors** | Native checkpoint save format compatible with vLLM. | [setup.py:136-139]() |
| **FP8 / NVFP4 / MXFP4** | Modern hardware-accelerated floating-point formats. | [README.md:61-75]() |
| **W8A8 / W4A16 / W4A4** | Precision assignment schemes for weights and activations. | [src/llmcompressor/modifiers/quantization/quantization/mixin.py:85-120]() |
| **KV Cache Quantization** | Quantizing attention keys and values to reduce inference memory. | [src/llmcompressor/modifiers/quantization/quantization/mixin.py:97-107]() |
| **MoE Linearization** | Flattening sparse expert networks for uniform compression. | [README.md:57-64]() |
| **MTP** | Multi-Token Prediction layer management. | [README.md:62]() |
| **Sequential Onloading** | Decompressing and loading layers sequentially during execution. | [README.md:56]() |
| **Disk Offloading** | Streaming model weights from disk to reduce peak host memory. | [README.md:32]() |
| **Model-Free PTQ** | Quantizing weights directly from safetensors without full model loading. | [src/llmcompressor/entrypoints/model_free/process.py:74-126]() |
| **convert_checkpoint** | Entrypoint converters for external checkpoint formats. | [README.md:52-60]() |
| **IntermediatesCache** | Cache for storing intermediate activations between pipeline subgraphs. | [src/llmcompressor/pipelines/cache.py:33-56]() |
| **Subgraph** | Partitioned computational graph unit for sequential execution. | [src/llmcompressor/pipelines/sequential/helpers.py:34-47]() |
| **SequentialTracer** | Tracer utility dividing models into subgraphs at target modules. | [src/llmcompressor/pipelines/sequential/helpers.py:171-180]() |
| **CompressionSession** | Singleton hub managing compression state and modifiers. | [src/llmcompressor/core/session.py:24-110]() |
| **Recipe YAML** | Declarative configuration specifying modifiers and execution stages. | [src/llmcompressor/recipe/recipe.py:27-42]() |
| **Modifier Lifecycle** | Hook sequence (`on_initialize`, `on_start`, etc.) executed by modifiers. | [src/llmcompressor/modifiers/modifier.py:25-80]() |
| **Observer** | Module attached to layers to accumulate calibration statistics. | [src/llmcompressor/observers/base.py:29-190]() |
| **imatrix** | Importance matrix utilized for error weighting. | [README.md:59]() |
| **propagate_error** | Sequential pipeline propagation of quantization error across layers. | [src/llmcompressor/pipelines/sequential/pipeline.py:162-171]() |
| **actorder** | Activation-based column sorting for GPTQ calibration accuracy. | [src/llmcompressor/modifiers/gptq/base.py:128]() |
| **dampening_frac** | Hessian diagonal regularization fraction for stability. | [src/llmcompressor/modifiers/gptq/base.py:127]() |
| **Recovery Threshold** | Minimum accuracy retention percentage required in E2E validation. | [tests/llmcompressor/transformers/test_e2e.py:45-55]() |
| **Cadence** | Test suite execution frequency classification marker. | [src/llmcompressor/utils/test/helpers.py:25-35]() |

Sources: [README.md:27-75](), [src/llmcompressor/core/session.py:24-110](), [src/llmcompressor/core/state.py:21-45](), [src/llmcompressor/modifiers/modifier.py:25-80](), [src/llmcompressor/recipe/recipe.py:27-165](), [src/llmcompressor/observers/base.py:29-190](), [src/llmcompressor/pipelines/sequential/pipeline.py:52-174](), [src/llmcompressor/pipelines/cache.py:33-102](), [src/llmcompressor/pipelines/sequential/helpers.py:34-180](), [src/llmcompressor/modifiers/gptq/base.py:47-175](), [src/llmcompressor/entrypoints/model_free/process.py:74-126](), [tests/llmcompressor/transformers/test_e2e.py:45-55](), [src/llmcompressor/utils/test/helpers.py:25-35]()