# Page: FreeToken Overview

# FreeToken Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/desktop-console.png](assets/desktop-console.png)
- [assets/freetoken-icon.svg](assets/freetoken-icon.svg)
- [assets/freetoken-logo-dark.svg](assets/freetoken-logo-dark.svg)
- [assets/freetoken-logo-light.svg](assets/freetoken-logo-light.svg)
- [assets/freetoken-logo.svg](assets/freetoken-logo.svg)
- [docs/ftw-hotfix.md](docs/ftw-hotfix.md)
- [docs/models.md](docs/models.md)
- [docs/quickstart.md](docs/quickstart.md)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [scripts/ftw_hotfix.py](scripts/ftw_hotfix.py)

</details>



FreeToken is an edge-native Mixture-of-Experts (MoE) serving engine designed to run frontier-scale models (290B+ parameters) on consumer and edge hardware, such as gaming PCs, desktops, and workstations [README.md:14-18](). It treats heterogeneous resources—including GPUs, CPUs, host memory, and interconnects—as a unified, elastic inference platform through bandwidth-adaptive execution strategies [README.md:18-20]().

For installation instructions, running your first model, and JIT versus AOT compilation details, see [Getting Started: Installation and Quickstart](#1.1). For a complete catalog of supported model families, multimodal checkpoints, the model registry, and quantization formats, see [Supported Models and Quantization Formats](#1.2). For contribution workflows, agent instructions, and versioning conventions, see [Contributing and Project Conventions](#1.3).

---

## Core Value Proposition

FreeToken addresses the VRAM limitations of consumer hardware by implementing a sophisticated MoE offloading and co-execution subsystem. Instead of requiring the entire multi-billion-parameter model to fit simultaneously in GPU memory, FreeToken dynamically manages expert weights across the host-GPU boundary [README.md:20-22]().

- **Bandwidth-Adaptive Execution ($q^\star$ policy)**: Optimizes inference by balancing expert execution between GPU (via PCIe fetching) and CPU computation based on system bandwidth profiles [README.md:20-20]().
- **Semantic-Aware Caching**: Utilizes semantic anchor checkpoints for recurrent states and KV caches to avoid redundant context recomputation during agentic workflows (e.g., tool calls or thinking blocks) [README.md:21-21]().
- **Elastic Memory Management**: Allows dynamic runtime reallocation of VRAM between expert caches and KV memory pools without engine restarts or weight reloading [README.md:22-22]().
- **Broad Ecosystem & Agent Support**: Native support for frontier open-weight MoE and dense models, with OpenAI- and Anthropic-compatible APIs for seamless integration with real-world coding agents like Claude Code, Codex, and OpenCode [README.md:23-23](), [docs/quickstart.md:37-40]().

---

## System Architecture & Code Mapping

The following diagram illustrates the relationship between high-level user interfaces, engine coordination classes, and their corresponding code entities within the FreeToken repository.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Interface & CLI"
        CLI["ft CLI Tool"] --- CLI_CMD["pyproject.toml:70"]
        API_SERVER["HTTP API Server"] --- PROTOCOL["python/freetoken/server/protocol/"]
    end

    subgraph "Engine & Core"
        ENG["Inference Engine"] --- ENG_CLASS["python/freetoken/engine/engine.py:Engine"]
        SCHED["Scheduler Core"] --- SCHED_CLASS["python/freetoken/engine/scheduler.py:Scheduler"]
    end

    subgraph "Model & Memory Subsystems"
        REG["Model Registry"] --- MODEL_SPEC["python/freetoken/models/register.py:ModelSpec"]
        MOE["MoE Backend"] --- MOE_EXEC["python/freetoken/models/moe_backends/"]
        CACHE["KV Cache System"] --- CACHE_MGR["python/freetoken/engine/cache_manager.py:CacheManager"]
    end

    CLI --> ENG
    API_SERVER --> ENG
    ENG --> SCHED
    ENG --> MOE
    ENG --> CACHE
    ENG --> REG
```
Sources: [pyproject.toml:70-70](), [python/freetoken/engine/engine.py:1-10](), [python/freetoken/models/register.py:19-35](), [docs/quickstart.md:5-14]()

---

## MoE Execution Strategies

A key innovation in FreeToken is its pluggable Mixture-of-Experts (MoE) execution subsystem. Controlled via `--moe-strategy` (or `--moe-backend`), FreeToken determines how routed expert layers are computed across available hardware [docs/models.md:37-50]().

**MoE Backend Data Flow and Execution**
```mermaid
graph LR
    subgraph "Host Space (RAM / CPU)"
        EB["ExpertBanks"]
        CPU_EXEC["CpuMoeExecutor"]
    end

    subgraph "Interconnect"
        PCIE["PCIe Bus"]
    end

    subgraph "Device Space (GPU VRAM)"
        OC["OffloadMoeCache"]
        FUSED["Fused Kernels"]
    end

    EB -- "Fetch Misses" --> PCIE --> OC
    EB -- "CPU Compute" --> CPU_EXEC
    OC --> FUSED
```
Sources: [README.md:18-20](), [docs/models.md:37-50]()

- **`fused`**: All experts reside permanently in VRAM (requires sufficient GPU memory) [docs/models.md:41-41]().
- **`offload`**: Experts remain in host RAM, and an LRU cache (`OffloadMoeCache`) fetches missing expert slots over PCIe on demand [docs/models.md:42-43]().
- **`cpu`**: Expert misses are computed directly on the CPU instead of being fetched over PCIe [docs/models.md:44-44]().
- **`hybrid`**: Co-executes expert computation by fetching a subset of misses over PCIe while computing the remainder on the CPU concurrently, guided by bandwidth profiling from `ft bench bw` [docs/models.md:45-46]().
- **`auto`**: Automatically resolves dense models to `fused`, and MoE models to `offload` (upgraded to `hybrid` if a calibration profile is present) [docs/models.md:47-49]().

---

## Major Subsections

For detailed technical breakdowns, proceed to the child pages:

- **1.1 Getting Started: Installation and Quickstart**: [Getting Started: Installation and Quickstart](#1.1) — Installation procedures (`install.sh`, `uv`, wheel packages), running your first server, verification, and JIT vs. AOT kernel compilation.
- **1.2 Supported Models and Quantization Formats**: [Supported Models and Quantization Formats](#1.2) — Comprehensive catalog of supported model families (DeepSeek-V4, Qwen3/3.5/3.6/3.8, GLM, Gemma-4, MiniMax, Muse-Glimmer), multimodal vision towers, the model registry (`ModelSpec`/`EncoderSpec`), and quantization formats (MXFP4, NVFP4, MXFP8, FP8, BF16, GGUF) [README.md:23-23](), [docs/models.md:1-22](), [python/freetoken/models/register.py:11-35]().
- **1.3 Contributing and Project Conventions**: [Contributing and Project Conventions](#1.3) — Contribution workflow guidelines, agent developer instructions (`AGENTS.md` / `CLAUDE.md`), security policies, and release versioning.

Sources: [README.md:18-25](), [docs/models.md:1-50](), [python/freetoken/models/register.py:11-35]()

---

# Page: Getting Started: Installation and Quickstart

# Getting Started: Installation and Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly-wheels.yml](.github/workflows/nightly-wheels.yml)
- [.github/workflows/promote-beta.yml](.github/workflows/promote-beta.yml)
- [README.md](README.md)
- [assets/desktop-console.png](assets/desktop-console.png)
- [docs/ftw-hotfix.md](docs/ftw-hotfix.md)
- [docs/install.md](docs/install.md)
- [docs/quickstart.md](docs/quickstart.md)
- [freetoken-kernel-cache/pyproject.toml](freetoken-kernel-cache/pyproject.toml)
- [install.sh](install.sh)
- [python/freetoken/attention/fa.py](python/freetoken/attention/fa.py)
- [scripts/ci/fetch-nightly-pair.sh](scripts/ci/fetch-nightly-pair.sh)
- [scripts/ci/retag-manylinux.py](scripts/ci/retag-manylinux.py)
- [scripts/ftw_hotfix.py](scripts/ftw_hotfix.py)
- [scripts/publish-wheels.sh](scripts/publish-wheels.sh)

</details>



This page provides a technical guide for installing the FreeToken Mixture-of-Experts (MoE) inference engine, managing kernel compilation, and executing the first verification workloads. FreeToken is designed for edge-native serving, utilizing heterogeneous resources like consumer GPUs and host memory through a unified runtime [README.md:18-18]().

## Installation Methods and Packaging Architecture

FreeToken requires **Linux x86_64**, an **NVIDIA GPU** (RTX 30/40/50 series), and **driver r580+** (CUDA 13) [docs/install.md:5-5](). Python 3.10+ is required, with `uv` recommended for dependency management [docs/install.md:6-7]().

### 1. PyPI and Source Installation
The primary engine package can be installed with optimized acceleration dependencies (`flashinfer` and `sglang-kernel`) via the `accel` extra [pyproject.toml:80-80](). Source installations compile C++ extensions and Triton kernels locally:
```bash
git clone https://github.com/FlashML-org/FreeToken.git && cd FreeToken
uv venv && source .venv/bin/activate
uv pip install -e ".[accel]"
```
*Sources: [README.md:47-50](), [docs/install.md:21-24]()*

### 2. Nightly Wheels and Release Pipeline
Nightly builds are automatically constructed on self-hosted runners via `.github/workflows/nightly-wheels.yml` [0-91](). The workflow triggers `scripts/ci/manylinux-build.sh` and publishes wheel pairs (runtime + `freetoken-kernel-cache`) to the rolling `nightly` release using `scripts/publish-wheels.sh` [101-139](). Nightly wheels carry a `+g<sha>` build stamp and can be fetched via `scripts/ci/fetch-nightly-pair.sh` [scripts/publish-wheels.sh:107-111](), [scripts/ci/fetch-nightly-pair.sh:1-108](). Promotion to curated channels like `beta` is orchestrated via `.github/workflows/promote-beta.yml` [1-100]().

*Sources: [.github/workflows/nightly-wheels.yml:24-139](), [scripts/publish-wheels.sh:1-147](), [scripts/ci/fetch-nightly-pair.sh:1-108](), [.github/workflows/promote-beta.yml:1-99]()*

### 3. Automated Installer (`install.sh`)
For automated bootstrap scenarios (such as desktop applications), `install.sh` manages environment creation at `~/.freetoken/venv`, bootstraps `uv`, resolves local or remote wheel packages, and installs the prebuilt kernel cache [install.sh:1-230]().

**Installation to Execution Architecture**
```mermaid
graph TD
    subgraph "Filesystem_Space"
        WH["freetoken-*.whl"]
        KC["freetoken_kernel_cache-*.whl"]
        ENV["~/.freetoken/venv"]
    end

    subgraph "Code_Entity_Space"
        CLI["freetoken.cli:main"]
        ENG["freetoken.engine:Engine"]
        KMAN["freetoken.kernel.utils"]
    end

    WH -- "installs_into" --> ENV
    ENV -- "executes" --> CLI
    KC -- "provides_.so_to" --> KMAN
    CLI -- "initializes" --> ENG
    ENG -- "requests_kernels" --> KMAN
    KMAN -- "loads_via_tvm-ffi" --> KC
```
*Sources: [install.sh:5-230](), [freetoken-kernel-cache/pyproject.toml:45-45]()*

---

## Kernel Compilation: JIT vs. AOT

FreeToken employs a dual-path kernel execution model combining ahead-of-time (AOT) compiled binaries with just-in-time (JIT) Triton compilation.

| Feature | JIT (Just-In-Time) | AOT (Ahead-Of-Time) |
| :--- | :--- | :--- |
| **Source Module** | `freetoken.kernel.triton` | `freetoken-kernel-cache` package |
| **Prerequisite** | CUDA Toolkit (`nvcc`) on `PATH` | Prebuilt `.so` binaries in wheel |
| **Execution Trigger** | First invocation of shape/dtype signature | Engine startup / Package load via `apache-tvm-ffi` |
| **Mechanism** | Triton compiler / `torch.utils.cpp_extension` | `apache-tvm-ffi==0.1.13.post3` loader |

### The Kernel Cache Wheel
The companion package `freetoken-kernel-cache` provides precompiled TVM FFI libraries (`jit_cache/**/*.so`) targeting the `cu130` (CUDA 13) ecosystem [freetoken-kernel-cache/pyproject.toml:18-45](). If a specific kernel variant is absent, the runtime falls back to Triton JIT compilation [install.sh:28-30]().

*Sources: [freetoken-kernel-cache/pyproject.toml:1-45](), [docs/install.md:16-38]()*

---

## Quickstart: Running a Model

Once installed, the `ft` CLI serves as the primary entry point [pyproject.toml:70-70]().

### 1. Launching the Server
Start the inference server specifying a model path or Hugging Face repository ID [docs/quickstart.md:8-13](). The engine automatically resolves dtypes, attention backends, and MoE routing configurations [docs/quickstart.md:11-13]().
```bash
ft serve --model Qwen/Qwen3.6-35B-A3B
```
The server is ready when the log emits: `API server is ready to serve on 127.0.0.1:1919` [docs/quickstart.md:14-14]().

### 2. Verifying the Setup
Query the OpenAI-compatible `/v1/models` endpoint to confirm server availability and loaded checkpoints [docs/quickstart.md:21-22]():
```bash
curl http://127.0.0.1:1919/v1/models
```

### 3. Interactive Shell & Coding Agent Integration
Interact directly using the built-in TUI shell or launch third-party coding agents against the local server instance [docs/quickstart.md:44-61]():
```bash
ft shell --model Qwen/Qwen3.6-35B-A3B
ft launch claude
```

*Sources: [docs/quickstart.md:1-61]()*

---

## Data Flow: Request to Token Generation

The following sequence details the translation of an external HTTP request into scheduled engine execution steps and token streams.

**First Request Data Flow**
```mermaid
sequenceDiagram
    participant User as "User (CURL/TUI)"
    participant API as "freetoken.protocol.openai_func"
    participant FM as "FrontendManager"
    participant ENG as "Engine"
    participant SCHED as "Scheduler"

    User->>API: POST /v1/chat/completions
    API->>FM: generate_events(GenSpec)
    FM->>ENG: add_request(Request)
    ENG->>SCHED: step()
    SCHED->>ENG: execute_model()
    ENG-->>User: SSE Token Stream
```
*Sources: [docs/quickstart.md:27-35](), [README.md:18-23]()*

---

## Verification Checklist and Maintenance

1. **CLI Version Check**: Execute `ft --version` to verify that entry points are correctly bound [docs/install.md:30-30]().
2. **Driver Verification**: Confirm `nvidia-smi` reports a driver supporting CUDA 13 (`r580+`) [docs/install.md:5-5]().
3. **Checkpoint Repair**: If loading older FTW checkpoints (e.g., missing scale factors or vision towers), run the repair utility `scripts/ftw_hotfix.py` [scripts/ftw_hotfix.py:1-40](), [docs/ftw-hotfix.md:1-36]():
   ```bash
   python scripts/ftw_hotfix.py --ftw ~/models/Qwen3.6-27B-NVFP4-FTW --repo nvidia/Qwen3.6-27B-NVFP4
   ```

*Sources: [docs/install.md:5-30](), [docs/ftw-hotfix.md:1-36](), [scripts/ftw_hotfix.py:1-40]*

---

# Page: Supported Models and Quantization Formats

# Supported Models and Quantization Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [python/freetoken/layers/quantization/configs/base.py](python/freetoken/layers/quantization/configs/base.py)
- [python/freetoken/layers/quantization/configs/compressed_tensors.py](python/freetoken/layers/quantization/configs/compressed_tensors.py)
- [python/freetoken/layers/quantization/configs/fp8.py](python/freetoken/layers/quantization/configs/fp8.py)
- [python/freetoken/layers/quantization/configs/modelopt.py](python/freetoken/layers/quantization/configs/modelopt.py)
- [python/freetoken/layers/quantization/configs/mxfp4.py](python/freetoken/layers/quantization/configs/mxfp4.py)
- [python/freetoken/layers/quantization/linear/nvfp4.py](python/freetoken/layers/quantization/linear/nvfp4.py)
- [python/freetoken/layers/quantization/names.py](python/freetoken/layers/quantization/names.py)
- [python/freetoken/models/glm4_moe/weight.py](python/freetoken/models/glm4_moe/weight.py)
- [python/freetoken/models/loader.py](python/freetoken/models/loader.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/utils/hf.py](python/freetoken/utils/hf.py)
- [tests/models/test_quant_config.py](tests/models/test_quant_config.py)
- [tests/models/test_qwen3_5_moe_weight.py](tests/models/test_qwen3_5_moe_weight.py)

</details>



This page provides a comprehensive catalog of supported model families, multimodal checkpoints, the model registry mechanics (`ModelSpec` and `EncoderSpec`), and supported quantization formats (`MXFP4`, `NVFP4`, `MXFP8`, `FP8`, `BF16`, `GGUF`) within FreeToken.

---

## Model Registry and `ModelSpec` / `EncoderSpec`

FreeToken resolves HuggingFace model architectures to internal implementations using a centralized registry defined in `python/freetoken/models/register.py` [python/freetoken/models/register.py:19-133](). The registry structures model metadata using two core dataclasses:

*   `ModelSpec`: Specifies the target module, model class, config parsing routine, weight iteration function, checkpoint structural roots (e.g. for split language/vision towers), packed module mappings, and multimodal processor bindings [python/freetoken/models/register.py:19-35]().
*   `EncoderSpec`: Defines auxiliary encoder towers (such as vision or audio components), including their configuration section and supported input modalities [python/freetoken/models/register.py:11-16]().

### Diagram: Model Registry Mapping to Implementation
This diagram bridges the natural language specification of a checkpoint to the internal code entities in the model registry.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HF_ARCH["HF architecture string e.g. Qwen3VLForConditionalGeneration"]
    end

    subgraph "Code Entity Space"
        REG["_MODEL_REGISTRY python/freetoken/models/register.py"]
        SPEC["ModelSpec dataclass python/freetoken/models/register.py"]
        ESPEC["EncoderSpec dataclass python/freetoken/models/register.py"]
        MOD["create_model() python/freetoken/models/__init__.py"]
    end

    HF_ARCH -->|looked up by key| REG
    REG -->|resolves to| SPEC
    SPEC -->|contains| ESPEC
    SPEC -->|points to module & class| MOD
```
**Sources:** [python/freetoken/models/register.py:11-35](), [python/freetoken/models/register.py:88-133]()

---

## Supported Model Families and Checkpoints

FreeToken loads HuggingFace safetensors checkpoints directly. The following table catalogs the known-good model architectures and reference checkpoints.

| Model Family | Reference HF Checkpoints | Implementation Module |
| :--- | :--- | :--- |
| **DeepSeek-V4** | `deepseek-ai/DeepSeek-V4-Flash-0731` [docs/models.md:8-8]() | `freetoken.models.deepseek_v4` |
| **GLM-5.3-Flash** | `RedHatAI/GLM-5.3-Flash-NVFP4` [docs/models.md:9-9]() | `freetoken.models.glm5_next` |
| **GLM-5.2 / GLM-4.7** | `nvidia/GLM-5.2-NVFP4`, `nvidia/GLM-4.7-NVFP4` [docs/models.md:10-11]() | `freetoken.models.glm_moe_dsa` |
| **Qwen3.8-Flash-Next** | `Qwen/Qwen3.8-Flash-Next-FP8`, `RadixArk/Qwen3.8-Flash-Next-NVFP4` [docs/models.md:12-12]() | `freetoken.models.qwen4_exp` |
| **Qwen3.5 / Qwen3.6 MoE** | `Qwen/Qwen3.6-35B-A3B-FP8`, `nvidia/Qwen3.6-35B-A3B-NVFP4` [docs/models.md:13-13]() | `freetoken.models.qwen3_5_moe` |
| **Qwen3.8 / Qwen3.6 Dense** | `Qwen/Qwen3.8-27B`, `RadixArk/Qwen3.8-27B-NVFP4` [docs/models.md:14-14]() | `freetoken.models.qwen3` |
| **Qwen3-VL** | `Qwen/Qwen3-VL-8B-Instruct`, `Qwen/Qwen3-VL-30B-A3B-Instruct` [docs/models.md:16-16]() | `freetoken.models.qwen3_vl` |
| **gpt-oss** | `openai/gpt-oss-120b`, `openai/gpt-oss-20b` [docs/models.md:17-17]() | `freetoken.models.gpt_oss` |
| **Gemma-4** | `google/gemma-4-26B-A4B-it`, `nvidia/Gemma-4-26B-A4B-NVFP4` [docs/models.md:18-18]() | `freetoken.models.gemma4` |
| **MiniMax-M2.5 / M3** | `nvidia/MiniMax-M2.5-NVFP4`, `nvidia/MiniMax-M3-NVFP4` [docs/models.md:19-20]() | `freetoken.models.minimax_m3` |
| **Muse-Glimmer** | `meta-models/Muse-Glimmer-30B` [docs/models.md:21-21]() | `freetoken.models.muse_glimmer` |

**Sources:** [docs/models.md:6-21](), [python/freetoken/models/register.py:88-133]()

---

## Supported Quantization Formats and Dialects

FreeToken manages weight quantization through a flexible dialect configuration system located in `python/freetoken/layers/quantization/configs/` [python/freetoken/layers/quantization/configs/base.py:1-111](). The engine inspects the checkpoint's `quantization_config` to instantiate the appropriate `QuantConfig` subclass (`ModelOptConfig`, `CompressedTensorsConfig`, `Fp8BlockConfig`, or `NoQuantConfig`) [python/freetoken/layers/quantization/configs/base.py:96-111]().

### Quantization Types and Schemes
| Format | Description | Scheme Implementation |
| :--- | :--- | :--- |
| **NVFP4** | NVIDIA 4-bit Floating Point (e2m1 weights, e4m3 block scales) | `ModelOptConfig` / `CompressedTensorsConfig` [python/freetoken/layers/quantization/configs/modelopt.py:20-21](), [python/freetoken/layers/quantization/configs/compressed_tensors.py:19-20]() |
| **MXFP4** | Microscaling 4-bit FP | `Fp8BlockConfig` (Expert MXFP4) [python/freetoken/layers/quantization/configs/fp8.py:23-23]() |
| **MXFP8** | Microscaling 8-bit FP | `ModelOptConfig` [python/freetoken/layers/quantization/configs/modelopt.py:25-25]() |
| **FP8 (Block)** | 128x128 block-scaled FP8-E4M3 with `weight_scale_inv` | `Fp8BlockConfig` [python/freetoken/layers/quantization/configs/fp8.py:18-20]() |
| **FP8 (Tensor)** | Per-tensor or per-channel W8A16/W8A8 scaling | `ModelOptConfig` / `CompressedTensorsConfig` [python/freetoken/layers/quantization/configs/modelopt.py:22-23]() |
| **GGUF Q4_0** | GGML 4-bit quantization | Native GGUF reader & tokenizer support [python/freetoken/utils/hf.py:32-38]() |
| **BF16 / FP16** | Unquantized standard precision | `NoQuantConfig` [python/freetoken/layers/quantization/configs/base.py:114-126]() |

### Diagram: Quantization Configuration Resolution
This diagram illustrates the flow from configuration ingestion to quantization method resolution in code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CONFIG_JSON["HF quantization_config block"]
    end

    subgraph "Code Entity Space"
        Q_OF["quantization_config_of() python/freetoken/layers/quantization/configs/base.py"]
        QC_FROM["QuantConfig.from_hf() python/freetoken/layers/quantization/configs/base.py"]
        MOD_OPT["ModelOptConfig python/freetoken/layers/quantization/configs/modelopt.py"]
        CT_CONF["CompressedTensorsConfig python/freetoken/layers/quantization/configs/compressed_tensors.py"]
        FP8_CONF["Fp8BlockConfig python/freetoken/layers/quantization/configs/fp8.py"]
        METHOD["get_quant_method() python/freetoken/layers/quantization/configs/base.py"]
    end

    CONFIG_JSON --> Q_OF
    Q_OF --> QC_FROM
    QC_FROM -->|claims: modelopt| MOD_OPT
    QC_FROM -->|claims: compressed-tensors| CT_CONF
    QC_FROM -->|claims: fp8| FP8_CONF
    MOD_OPT --> METHOD
    CT_CONF --> METHOD
    FP8_CONF --> METHOD
```
**Sources:** [python/freetoken/layers/quantization/configs/base.py:27-111](), [python/freetoken/layers/quantization/configs/modelopt.py:35-38](), [python/freetoken/layers/quantization/configs/fp8.py:13-16]()

---

## Multimodal Processors and Vision Towers

Families supporting multimodal inputs utilize specialized multimodal processors and vision encoder specs. By default, these families accept image inputs unless `--text-model-only` is supplied [docs/models.md:25-26]().

*   **Qwen3-VL / Qwen3.6**: Dynamic resolution, one token per 32x32 pixels, using `QwenVLMMProcessor` [docs/models.md:30-30](), [python/freetoken/models/register.py:40-42]().
*   **Gemma-4**: Soft-token budgets (70 to 1120 tokens), utilizing `Gemma4MMProcessor` or `Gemma4UnifiedMMProcessor` [docs/models.md:31-32](), [python/freetoken/models/register.py:77-78]().
*   **GLM-5.3-Flash (`glm5_next`)**: One token per 28x28 pixels on a zero-padded canvas, using `Glm5NextMMProcessor` [docs/models.md:33-33](), [python/freetoken/models/register.py:68-68]().
*   **Muse-Glimmer-30B**: Windowed ViT tower managed by `MuseGlimmerMMProcessor` [docs/models.md:34-34](), [python/freetoken/models/register.py:80-80]().
*   **MiniMax-M3**: CLIP-style ViT tower managed by `MiniMaxM3MMProcessor` [docs/models.md:35-35](), [python/freetoken/models/register.py:85-85]().

**Sources:** [docs/models.md:28-35](), [python/freetoken/models/register.py:37-86]()

---

## Mixture-of-Experts (MoE) Strategies

For Mixture-of-Experts models, FreeToken provides configurable execution backends via `ft serve --moe-strategy {auto,fused,offload,cpu,hybrid}` [docs/models.md:37-39]():

*   **fused**: Experts reside entirely in GPU VRAM [docs/models.md:41-41]().
*   **offload**: Experts reside in host RAM with an LRU cache of expert slots on the GPU; cache misses stream over PCIe [docs/models.md:42-43]().
*   **cpu**: Expert cache misses are computed on the host CPU instead of being fetched [docs/models.md:44-44]().
*   **hybrid**: Dynamically splits expert computation between PCIe fetches and CPU execution, calibrated using `ft bench bw` benchmarks [docs/models.md:45-46]().
*   **auto**: Automatically selects `fused` for dense models, and `offload` (upgraded to `hybrid` if a calibration profile exists) for MoE models [docs/models.md:47-49]().

**Sources:** [docs/models.md:37-50]()

---

# Page: Contributing and Project Conventions

# Contributing and Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_desktop.yml](.github/ISSUE_TEMPLATE/bug_desktop.yml)
- [.github/ISSUE_TEMPLATE/bug_engine.yml](.github/ISSUE_TEMPLATE/bug_engine.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/model_checkpoint.yml](.github/ISSUE_TEMPLATE/model_checkpoint.yml)
- [.github/issue-labeler.yml](.github/issue-labeler.yml)
- [.github/workflows/issue-labels.yml](.github/workflows/issue-labels.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [python/freetoken/version.py](python/freetoken/version.py)

</details>



## Purpose and Scope

This section defines the project conventions, contribution workflows, security policies, versioning schemes, and agent instructions for the FreeToken codebase. It establishes rules for submitting code, managing issues through structured templates and automated labelers, adhering to AI assistance policies, and maintaining repository hygiene.

Sources: [CONTRIBUTING.md:1-79](), [AGENTS.md:1-71](), [SECURITY.md:1-7]()

---

## Contribution Workflow and Development Setup

Contributions to FreeToken follow a strict review and verification protocol outlined in `CONTRIBUTING.md`. Developers must set up their environment using `uv` to manage python dependencies and build acceleration components [CONTRIBUTING.md:42-52]().

The local development environment is initialized with:
```bash
git clone https://github.com/FlashML-org/FreeToken.git && cd FreeToken
uv pip install -e ".[accel]"
```
[CONTRIBUTING.md:44-47]()

### Pull Request Requirements
* **Single Responsibility**: Each pull request (`PR`) must contain a single change; unrelated fixes must be isolated into separate PRs [CONTRIBUTING.md:36]().
* **Issue Linkage**: Features not listed on the project roadmap must be introduced via an initial issue before opening a PR [CONTRIBUTING.md:37]().
* **Environment Verification**: Contributors must state the hardware, OS, NVIDIA driver version, checkpoint ID, and exact command used for testing [CONTRIBUTING.md:38]().
* **Performance Validation**: Performance enhancements require A/B end-to-end benchmarking results comparing `main` against the feature branch, specifying throughput in tokens/sec and Time to First Token (`TTFT`) [CONTRIBUTING.md:39]().
* **Test Coverage**: Bug fixes require a regression test added to the `tests/` hierarchy that fails prior to the patch and passes after [CONTRIBUTING.md:40]().

### Commit Message Conventions
Commit messages and PR titles must comply with [Conventional Commits](https://www.conventionalcommits.org/) specification:
```
<type>(<scope>): <subject>
```
Supported types include `feat`, `fix`, `perf`, `refactor`, `build`, `ci`, `docs`, `test`, and `chore` [CONTRIBUTING.md:55-65](). Scopes correspond to codebase modules such as `server`, `engine`, `moe`, `kvcache`, `kernel`, or `launch` [CONTRIBUTING.md:61](). Because pull requests are squash-merged, the PR title serves directly as the commit subject [CONTRIBUTING.md:75]().

```mermaid
graph TD
    A[StartContribution] --> B[CheckRoadmapAndFAQ]
    B --> C["LocalDevSetup: uv pip install -e .[accel]"]
    C --> D[RunPytestTests]
    D --> E[ImplementChangeWithTest]
    E --> F["Commit: Conventional Commits spec"]
    F --> G[OpenPullRequest]
    G --> H[MaintainerReviewAndSquashMerge]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [CONTRIBUTING.md:1-80]*

---

## Agent Instructions and Repository Layout

AI-assisted development follows strict guidelines documented in `AGENTS.md` and referenced by `CLAUDE.md` [AGENTS.md:1-3](), [CLAUDE.md:1](). 

### AI Policy and Guardrails
* **Human Accountability**: Pure agent PRs are strictly rejected. The human contributor assumes complete ownership of every line of code, must execute it on physical hardware, and must be able to explain the logic without AI assistance [CONTRIBUTING.md:26](), [AGENTS.md:5-8]().
* **Restricted Commands**: Autonomous agents are prohibited from executing `git push`, `gh pr create`, `gh pr comment`, or `gh issue create` [AGENTS.md:9-11]().
* **Attribution**: When human-agent collaboration requires credit, the commit trailer must use `Assisted-by: <agent name>` rather than `Co-authored-by` [AGENTS.md:71]().

### Repository Layout
The source tree under `python/freetoken/` and supporting directories are structured as follows:

```mermaid
graph TD
    Root[FreeTokenRoot] --> PFT[python/freetoken/]
    Root --> Tests[tests/]
    Root --> Bench[benchmarks/]
    Root --> Docs[docs/]
    Root --> Scripts[scripts/]

    PFT --> Server[server/: HTTP APIs and parsers]
    PFT --> Scheduler[scheduler/: Chunked prefill & batching]
    PFT --> KVCache[kvcache/: Paged KV & radix prefix pools]
    PFT --> MoE[moe/: Expert offload & hybrid backends]
    PFT --> Models[models/: Model registry & loaders]
    PFT --> Kernel[kernel/: Triton/CUDA ops & csrc/]
    PFT --> Engine[engine/: Cache budget & config resolution]
    PFT --> Checkpoint[checkpoint/: HF to FTW conversion]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [AGENTS.md:17-37]*

### Code Comments and Formatting
Comments must explain the non-obvious "why" rather than restating code logic [AGENTS.md:59-60](). They must be restricted to one or two lines, avoid configuration file annotations, and use ASCII symbols (`-` instead of em-dashes, `->` instead of unicode arrows) [AGENTS.md:60-61]().

Sources: [AGENTS.md:1-72], [CLAUDE.md:1-2]

---

## Issue Templates and Automated Labeling

FreeToken enforces structured issue intake using templates under `.github/ISSUE_TEMPLATE/` and configuration rules in `.github/ISSUE_TEMPLATE/config.yml` [file: .github/ISSUE_TEMPLATE/config.yml:1-18].

### Issue Templates
* **Bug Report (Engine)**: Used for issues related to the `ft` command-line interface, pip wheels, or source installations (`.github/ISSUE_TEMPLATE/bug_engine.yml:1-106`). Requires environment details, GPU model, VRAM, driver version, checkpoint ID, and full execution logs.
* **Bug Report (Desktop app)**: Targets desktop GUI anomalies (`.github/ISSUE_TEMPLATE/bug_desktop.yml:1-94`).
* **Support Model Checkpoint**: Managed by `.github/ISSUE_TEMPLATE/model_checkpoint.yml:1-67` for missing architectures or quantization layouts.
* **Feature Request**: Tracked via `.github/ISSUE_TEMPLATE/feature_request.yml:1-47`.

### Automated Issue Labeling
The workflow `.github/workflows/issue-labels.yml` triggers on issue events, utilizing configuration rules defined in `.github/issue-labeler.yml` [file: .github/workflows/issue-labels.yml:1-31](), [file: .github/issue-labeler.yml:1-15]().

```mermaid
graph TD
    IssueOpened[GitHubIssueOpenedOrEdited] --> Workflow[.github/workflows/issue-labels.yml]
    Workflow --> LabelerEngine[github/issue-labeler v3.4]
    LabelerEngine --> ConfigMatch[.github/issue-labeler.yml Rules]
    ConfigMatch --> ApplyLabels[Apply Labels: windows, WSL, linux, amd, Desktop, gguf, quant]
    ApplyLabels --> CheckGGUF{GGUF Quantization Match?}
    CheckGGUF -->|Yes| PostComment[github-script creates Roadmap & safetensors reference comment]
    CheckGGUF -->|No| End[Complete]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [.github/workflows/issue-labels.yml:1-30](), [.github/issue-labeler.yml:1-14]()*

---

## Security Policy

Security vulnerabilities are managed via `SECURITY.md`. Reporters must disclose issues privately through the GitHub Security Advisory [Report a Vulnerability](https://github.com/FlashML-org/FreeToken/security/advisories/new) interface rather than public issues or pull requests [SECURITY.md:1-3](). Maintainers acknowledge reports, coordinate remediation progress, and oversee public disclosure [SECURITY.md:5](). Third-party dependency security bugs must be reported upstream to the respective maintainers [SECURITY.md:7]().

Sources: [SECURITY.md:1-7]

---

## Versioning

The FreeToken package version is centrally defined in `python/freetoken/version.py` via the `__version__` string constant [python/freetoken/version.py:1]().

```python
__version__ = "0.1.3"
```
[python/freetoken/version.py:1]()

Sources: [python/freetoken/version.py:1-2]

---

# Page: CLI Reference (`ft`)

# CLI Reference (`ft`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [python/freetoken/launch.py](python/freetoken/launch.py)

</details>



The `ft` command-line interface is the primary entry point for interacting with the FreeToken ecosystem. It provides a unified toolset for serving models, managing runtime resources, integrating with coding agents, and calibrating hardware performance.

## Command Overview

The `ft` binary follows a subcommand pattern: `ft <command> [args]`. All commands support the `--help` flag for inline documentation [docs/cli.md:1-18]().

| Command | Purpose |
| :--- | :--- |
| `ft serve` | Starts the inference engine and API server (OpenAI/Anthropic compatible) |
| `ft shell` | Interactive TUI for chatting with a local or remote server |
| `ft ctl` | Control-plane utility for live status queries and pool resizing |
| `ft daemon` | Torch-free supervisor for persistent engine management |
| `ft launch` | Automated configuration and launching of third-party coding agents |
| `ft checkpoint` | Conversion utility for HuggingFace to FTW (FreeToken Weight) format |
| `ft bench bw` | Hardware calibration for hybrid MoE execution |

### System Mapping: CLI to Code Entities

The following diagram maps CLI subcommands to their respective implementation entry points and core configuration classes.

**CLI Entry Point Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["ft CLI"]
        SERVE["Server Subcommand"]
        CTL["Control Subcommand"]
        LAUNCH["Agent Launcher"]
    end

    subgraph "Code Entity Space"
        FT_MAIN["freetoken.main:main"]
        S_ARGS["ServerArgs class"]
        E_ARGS["EngineConfig class"]
        F_MGR["FrontendManager class"]
        L_CTX["LaunchContext class"]
    end

    CLI --> FT_MAIN
    FT_MAIN -->|"ft serve"| S_ARGS
    S_ARGS -->|"Inherits"| E_ARGS
    FT_MAIN -->|"ft ctl"| F_MGR
    FT_MAIN -->|"ft launch"| L_CTX
```
Sources: [python/freetoken/server/args.py:14-15](), [python/freetoken/launch.py:66-72](), [docs/cli.md:7-14]()

---

## Core Subcommands

### `ft serve` and Server Configuration
`ft serve` initializes the `Engine` and starts the HTTP frontend. While it requires only the `--model` flag, it offers extensive tuning for memory ratios, attention backends, and Mixture-of-Experts (MoE) execution strategies [docs/cli.md:20-28]().

For detailed flag references, automatic backend resolution, memory sizing, and multimodal flags, see [`ft serve` and Server Configuration](#2.1).

### `ft shell`, `ft ctl`, and `ft daemon`
These tools manage the operational lifecycle of the server:
*   **`ft shell`**: An interactive terminal interface that connects to a running server or launches an inline session [docs/cli.md:10]().
*   **`ft ctl`**: A control-plane tool that communicates with the server via HTTP to query stats or trigger live resource adjustments [docs/cli.md:11]().
*   **`ft daemon`**: A torch-free supervisor designed for long-running deployments.

For usage patterns, control-plane APIs, and daemon supervision details, see [`ft shell`, `ft ctl`, and `ft daemon`](#2.2).

### `ft launch`: Coding Agent Integration
`ft launch` simplifies the use of local LLMs with coding agents like **Claude Code**, **Codex**, and **OpenCode**. It handles environment sanitization by clearing cloud API keys (e.g., `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) to prevent accidental billing, configuration patching, and context-window synchronization [python/freetoken/launch.py:37-47](), [docs/cli.md:12]().

For a complete guide on how agent integrations are configured, see [`ft launch`: Coding Agent Integration](#2.3).

### `ft checkpoint` and `ft bench bw`
These utilities optimize the data path between storage, RAM, and GPU:
*   **`ft checkpoint`**: Converts HuggingFace `safetensors` into the `FTW` format, which supports `O_DIRECT` aligned loading for near-line-speed model initialization [docs/cli.md:13]().
*   **`ft bench bw`**: Profiles PCIe and host-RAM bandwidth to calibrate the `hybrid` MoE backend [docs/cli.md:14]().

For conversion guides and benchmarking procedures, see [`ft checkpoint` and `ft bench bw`](#2.4).

---

## System Integration Diagram

This diagram illustrates how the various CLI tools interact with the core FreeToken Engine and the underlying hardware.

**CLI to Engine Interaction**
```mermaid
graph LR
    subgraph "User Interface"
        USER_CMD["ft serve/ctl"]
    end

    subgraph "FreeToken Engine"
        SCHED["Scheduler class"]
        C_MGR["CacheManager class"]
        MOE_EXEC["CpuMoeExecutor / Fused Kernels"]
    end

    subgraph "Hardware"
        GPU["VRAM / GPU"]
        CPU["Host RAM / CPU"]
    end

    USER_CMD -->|"Configures"| SCHED
    USER_CMD -->|"Resizes via /v1/cache/rebuild"| C_MGR
    USER_CMD -->|"Profiles (bench bw)"| MOE_EXEC
    MOE_EXEC -->|"Offload Weights"| CPU
    MOE_EXEC -->|"Compute"| GPU
```
Sources: [python/freetoken/scheduler/cache.py:32-63](), [docs/cli.md:70-90](), [python/freetoken/server/args.py:80-93]()

---

# Page: `ft serve` and Server Configuration

# `ft serve` and Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp](python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp)
- [python/freetoken/launch.py](python/freetoken/launch.py)
- [python/freetoken/models/blocks.py](python/freetoken/models/blocks.py)
- [python/freetoken/models/qwen4_exp/model.py](python/freetoken/models/qwen4_exp/model.py)
- [python/freetoken/models/qwen4_exp/ple_disk.py](python/freetoken/models/qwen4_exp/ple_disk.py)
- [python/freetoken/server/args.py](python/freetoken/server/args.py)
- [python/freetoken/server/launch.py](python/freetoken/server/launch.py)
- [setup.py](setup.py)
- [tests/models/qwen4_exp/test_ple_disk.py](tests/models/qwen4_exp/test_ple_disk.py)

</details>



The `ft serve` command is the primary entry point for starting the FreeToken inference engine and API server. It manages the lifecycle of the model, KV cache pools, and MoE backends, exposing OpenAI and Anthropic compatible endpoints. A key design principle of `ft serve` is **automatic resolution**: most performance-critical parameters (attention backends, MoE cache sizes, and parser types) are automatically inferred from the model checkpoint and available GPU hardware.

### Automatic Backend and Parser Resolution

When a model is loaded via `ft serve --model <path>`, the server performs a multi-step discovery process to configure the runtime without manual intervention.

1.  **Tool-Call & Reasoning Parsers**: The server inspects the model's `config.json` and architecture strings to select the appropriate protocol parser [`python/freetoken/server/args.py:167-180`]().
2.  **Attention Backend**: The `--attn` flag defaults to `auto`, which selects the optimal kernel (e.g., `trtllm`, `fi`, `fa`, `dsv4_sparse`, or `dsa`) based on the model architecture and GPU compute capability [`docs/cli.md:74-74`]().
3.  **MoE Backend**: If not specified, the engine defaults to `auto`, which typically resolves to `offload`. If a local profile exists (generated by `ft bench bw`), it may automatically promote to `hybrid` if CPU bandwidth is significantly higher than PCIe bandwidth [`docs/cli.md:82-82`]().

#### System Architecture and Data Flow

**Figure 1: `ft serve` Configuration to Engine Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["ft_serve_command"]
        FLAGS["CLI_Flags"]
    end

    subgraph "CodeEntitySpace"
        SA["class ServerArgs"]
        EC["class EngineConfig"]
        SC["class SchedulerConfig"]
        
        SA -- "inherits" --> SC
        EC -- "contains" --> SC
    end

    subgraph "EngineRuntime"
        ENG["class Engine"]
        KVC["class CacheManager"]
        MOE["class OffloadMoeCache"]
        ATTN["Attention_Backends"]
    end

    CLI --> SA
    FLAGS --> SA
    SA --> ENG
    ENG --> KVC
    ENG --> MOE
    ENG --> ATTN
    
    style SA stroke-width:2px
    style ENG stroke-width:2px
```
Sources: [`python/freetoken/server/args.py:37-73`](), [`docs/cli.md:20-83`]().

---

### Memory and KV Cache Configuration

FreeToken uses a sophisticated memory management strategy to maximize the utilization of VRAM for the KV cache and MoE expert cache.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--memory-ratio` | `0.9` | The fraction of total free VRAM the engine is allowed to allocate for weights, MoE cache, and KV cache [`docs/cli.md:70-70`](). |
| `--num-pages` / `--num-tokens` | `auto` | Manually sets KV capacity override in pages or tokens; if `auto`, sizes from VRAM left after weights and MoE cache [`docs/cli.md:71-71`](). |
| `--page-size` | `1` | KV page size. Note: DeepSeek-V4 forces `128`, TRT-LLM backends require `16`/`32`/`64`, and SWA models require `1` [`docs/cli.md:72-72`](). |
| `--cache-type` | `radix` | Prefix reuse strategy (`radix` or `naive`) [`docs/cli.md:73-73`](). |
| `--kv-reserve-tokens` | `8192` | The minimum number of KV tokens to reserve before the MoE expert cache claims remaining VRAM [`docs/cli.md:86-86`](). |

Sources: [`docs/cli.md:67-75`](), [`python/freetoken/server/args.py:37-73`]().

---

### MoE Backend and Offloading

The MoE (Mixture-of-Experts) subsystem supports several execution strategies to handle models that exceed GPU VRAM.

1.  **`fused`**: All experts reside in GPU VRAM [`docs/cli.md:82-82`]().
2.  **`offload`**: Experts are stored in host RAM (pinned) and streamed to the GPU on demand via an LRU-based `OffloadMoeCache` [`docs/cli.md:82-83`]().
3.  **`cpu`**: Expert layers are computed entirely on the CPU using the `CpuMoeExecutor` thread pool [`docs/cli.md:87-87`]().
4.  **`hybrid`**: Splits expert execution between GPU (PCIe streaming) and CPU based on `ft bench bw` profiling profiles [`docs/cli.md:82-82`]().

**Figure 2: MoE Cache and Execution Flow**
```mermaid
graph LR
    subgraph "HostRAM"
        EB["class ExpertBank"]
    end

    subgraph "GPUVRAM"
        OMC["class OffloadMoeCache"]
        KERN["MoE_Triton_Kernels"]
    end

    subgraph "CPUExecution"
        CME["class CpuMoeExecutor"]
    end

    EB -- "PCIe H2D" --> OMC
    OMC --> KERN
    EB -- "Direct Compute" --> CME
    
    style EB stroke-dasharray: 5 5
    style OMC stroke-width:2px
```
Sources: [`docs/cli.md:80-92`](), [`setup.py:57-66`]().

---

### Chunked-Prefill and Scheduling

To maintain high throughput and prevent request starvation, FreeToken implements **chunked-prefill**.

*   **`--max-prefill-length`**: Controls the maximum number of tokens processed in a single prefill chunk (default `8192`) [`docs/cli.md:47-47`]().
*   **`--max-running-requests`**: Limits the number of concurrent requests in the `Scheduler` [`docs/cli.md:44-44`]().
*   **`--cuda-graph-max-bs`** / `--graph`: Determines the maximum batch size captured as CUDA graphs [`docs/cli.md:48-48`]().

The `Scheduler` coordinates execution phases across dual CUDA streams. The scheduler lifecycle in `_run_scheduler` handles worker process initialization, GPU assignment via `set_assigned_gpu`, and ready acknowledgments [`python/freetoken/server/launch.py:58-106`]().

**Figure 3: Scheduler and Request Lifecycle**
```mermaid
graph TD
    subgraph "SchedulerProcess"
        SCHED["class Scheduler"]
        PM["class PrefillManager"]
        DM["class DecodeManager"]
        CM["class CacheManager"]
    end

    subgraph "RequestHandling"
        REQS["class Req"]
        ABORT["class AbortBackendMsg"]
    end

    REQS --> PM
    PM -- "chunked prefill" --> CM
    PM --> DM
    ABORT -- "process_one_msg" --> SCHED
    SCHED -- "free_req_resources" --> CM
```
Sources: [`python/freetoken/server/launch.py:58-124`](), [`docs/cli.md:44-50`]().

---

### Multimodal Configuration

For checkpoints with registered vision encoders, `ft serve` accepts image inputs across OpenAI, Anthropic, and Responses protocols.

*   **`--text-model-only`**: Disables encoder tower construction entirely, dedicating VRAM to KV and expert pools [`docs/cli.md:115-115`]().
*   **`--mm-disable`**: Specifies encoder towers to leave unbuilt (`vision`, `audio`) [`docs/cli.md:116-116`]().
*   **`--mm-encoder-weights`**: Configures whether encoder weights live in `host` memory (streamed two blocks at a time behind compute) or are kept `gpu` resident [`docs/cli.md:117-117`]().

Sources: [`docs/cli.md:102-117`]().

---

### Thinking and Reasoning Configuration

For models supporting chain-of-thought:

*   **`--reasoning-parser`**: Splits chain-of-thought into `reasoning_content` for OpenAI responses [`python/freetoken/server/args.py:49-51`]().
*   **`--sampling-defaults`**: Fills unspecified request sampling parameters from `generation_config.json` [`python/freetoken/server/args.py:52-54`]().
*   **`--tool-call-parser`**: Inferred automatically from the model family [`python/freetoken/server/args.py:48-48`]().

Sources: [`python/freetoken/server/args.py:37-61`](), [`docs/cli.md:93-101`]().

---

# Page: `ft shell`, `ft ctl`, and `ft daemon`

# `ft shell`, `ft ctl`, and `ft daemon`

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_decode_moe.py](benchmarks/bench_decode_moe.py)
- [benchmarks/bench_load_weight_generic.py](benchmarks/bench_load_weight_generic.py)
- [benchmarks/bench_offload_cache_copy.py](benchmarks/bench_offload_cache_copy.py)
- [docs/cli.md](docs/cli.md)
- [python/freetoken/checkpoint/__main__.py](python/freetoken/checkpoint/__main__.py)
- [python/freetoken/control_cli.py](python/freetoken/control_cli.py)
- [python/freetoken/daemon/app.py](python/freetoken/daemon/app.py)
- [python/freetoken/daemon/serve_manager.py](python/freetoken/daemon/serve_manager.py)
- [python/freetoken/gpu_select.py](python/freetoken/gpu_select.py)
- [python/freetoken/kernel/triton/e4m3_compat.py](python/freetoken/kernel/triton/e4m3_compat.py)
- [python/freetoken/launch.py](python/freetoken/launch.py)
- [python/freetoken/server/api_server.py](python/freetoken/server/api_server.py)
- [python/freetoken/server/control_api.py](python/freetoken/server/control_api.py)
- [python/freetoken/server/request_ring.py](python/freetoken/server/request_ring.py)
- [python/freetoken/server/stats.py](python/freetoken/server/stats.py)
- [tests/server/test_generation_accounting.py](tests/server/test_generation_accounting.py)

</details>



This page covers the interactive and management tools provided by the FreeToken CLI (`ft shell`, `ft ctl`, and `ft daemon`). These tools allow users to interact with a running engine, query its internal state, dynamically resize memory pools over the control plane, and manage persistent background processes via a torch-free supervisor.

---

## Interactive TUI: `ft shell`

The `ft shell` command provides a terminal-based interface for chatting with a FreeToken server. It can either attach to an existing server or launch a transient one in-process [docs/cli.md:10-10]().

### Operation Modes
*   **Attach Mode**: Connects to a running server via HTTP (default `http://127.0.0.1:1919`) [docs/cli.md:107-107]().
*   **Serve-and-Chat Mode**: If a `--model` path is provided, it initializes a local engine and server instance before opening the TUI [docs/cli.md:104-104]().

### Implementation & Slash-Commands
The shell supports several slash-commands for debugging and session management:
*   `/think`: Toggles reasoning display for models supporting chain-of-thought [docs/cli.md:108-108]().
*   `/cache`: Displays the current status of the KV and MoE caches [docs/cli.md:108-108]().
*   `/reset`: Clears the current chat session context [docs/cli.md:108-108]().

Sources: [docs/cli.md:10-18](), [docs/cli.md:100-109]()

---

## Control-Plane CLI: `ft ctl`

`ft ctl` is the primary interface for administrative tasks. It communicates with the server's control-plane endpoints, which are registered by `register_control_routes` and served via `FrontendManager` [python/freetoken/server/control_api.py:1-6](), [python/freetoken/server/control_api.py:52-80]().

### Key Subcommands and Endpoints

| Subcommand | Endpoint | Data Entity | Purpose |
| :--- | :--- | :--- | :--- |
| `health` | `GET /health` | `build_health` | Lifecycle status (`loading`, `ok`, `error`) [python/freetoken/server/control_api.py:16-59]() |
| `stats` | `GET /v1/stats` | `StatsTracker` / `build_stats` | Throughput (TPS), VRAM, and Latency [python/freetoken/server/control_api.py:71-80](), [python/freetoken/server/stats.py:13-40]() |
| `cache` | `GET /v1/cache/status` | Cache status dict | Occupancy of KV, MoE, and Mamba pools [docs/cli.md:11-11](), [python/freetoken/control_cli.py:18-23]() |
| `requests` | `GET /v1/requests` | `RequestRing` | Recent request history and performance [python/freetoken/server/control_api.py:63-67](), [python/freetoken/server/request_ring.py:29-71]() |

### Live Pool Resizing
One of the most powerful features of `ft ctl` is the ability to resize memory pools without restarting the server. This is handled by the `POST /v1/cache/rebuild` endpoint. The CLI parses user-friendly units (such as `k` for kilo and `m` for mega via `parse_count`) to raw integers before transmission [python/freetoken/control_cli.py:32-40](), [python/freetoken/control_cli.py:69-97]().

### Control Flow: CLI to Engine
The following diagram bridges natural language control-plane commands to the exact code entities responsible for executing cache rebuild operations.

Title: "Control-Plane Cache Rebuild Data Flow"
```mermaid
graph TD
    subgraph "CLI_Space [control_cli.py]"
        A["ft_ctl_cache_command"] --> B["parse_count(\"16k\")"]
        B --> C["CACHE_TARGETS_mapping"]
    end

    subgraph "Server_Space [control_api.py]"
        C -- "POST /v1/cache/rebuild" --> D["register_control_routes"]
        D --> E["FrontendManager.rebuild_cache"]
    end

    subgraph "Engine_Space [api_server.py]"
        E --> F["CacheManager.reallocate"]
        F --> G["CUDA_Memory_Update"]
    end
```

Sources: [python/freetoken/control_cli.py:14-40](), [python/freetoken/server/control_api.py:52-80](), [docs/cli.md:11-14]()

---

## Persistent Supervisor: `ft daemon`

The `ft daemon` command manages the lifecycle of the FreeToken engine as a background process. It is a torch-free supervisor that communicates with its child via signals and HTTP [python/freetoken/daemon/serve_manager.py:1-6]().

### Lifecycle Management
The `ServeManager` class owns the lifecycle of exactly one `ft serve` child process [python/freetoken/daemon/serve_manager.py:155-183](). It provides:
1.  **Process Supervision**: Uses `PopenChild` for new spawned processes or `AdoptedChild` to track processes from a previous daemon instance [python/freetoken/daemon/serve_manager.py:52-116]().
2.  **Health Monitoring**: The daemon exposes its own `/health` endpoint and monitors the engine's status [python/freetoken/daemon/app.py:181-190]().
3.  **Accounting Integration**: Before stopping an engine, the daemon can trigger accounting flush routines via `stable_receipt_id` and related outbox tasks [python/freetoken/daemon/serve_manager.py:30-36]().

### Data Flow for Health Monitoring
The server maintains state via `FrontendManager`. The supervisor and CLI consume this state through `build_health`.

Title: "Daemon Health Monitoring Sequence"
```mermaid
sequenceDiagram
    participant D as ServeManager [serve_manager.py]
    participant C as ControlCli [control_cli.py]
    participant S as FrontendManager [api_server.py]
    participant E as Scheduler [scheduler.py]

    E->>S: Update load_progress (bytes)
    D->>S: GET /health
    S-->>D: status="loading", progress=X
    Note over D: Wait for status="ok"
    E->>S: Set ready_at = timestamp
    C->>S: GET /health
    S-->>C: status="ok", uptime_s=Y
```

Sources: [python/freetoken/daemon/serve_manager.py:1-36](), [python/freetoken/daemon/serve_manager.py:155-192](), [python/freetoken/daemon/app.py:116-190](), [python/freetoken/server/control_api.py:16-50]()

---

## Telemetry and Request Accounting

FreeToken tracks every generation event to provide real-time metrics and a persistent request log.

### Request Ring
The `RequestRing` class is an in-memory bounded deque that stores `RequestRecord` instances [python/freetoken/server/request_ring.py:14-32]().
*   **Pagination**: The `since()` method allows clients to poll incrementally using a monotonic cursor [python/freetoken/server/request_ring.py:38-54]().
*   **Accounting**: The test suite (`test_generation_accounting.py`) ensures that even if a client disconnects mid-stream, the request is still correctly recorded in the request ring [tests/server/test_generation_accounting.py:125-139]().

### Stats Tracking
The `StatsTracker` class maintains sliding-window metrics for throughput [python/freetoken/server/stats.py:13-40]().
*   **Throughput**: `decode_tps` and `prefill_tps` are calculated over a sliding window [python/freetoken/server/stats.py:86-102]().
*   **Latency**: P95 duration and mean TTFT are derived from the `RequestRing` [python/freetoken/server/request_ring.py:56-68]().
*   **Pool Occupancy**: Reports `used_pages` vs `total_pages` for KV, Mamba, and SWA memory pools [python/freetoken/server/stats.py:33-40](), [python/freetoken/server/stats.py:141-155]().

Sources: [python/freetoken/server/request_ring.py:7-73](), [python/freetoken/server/stats.py:13-102](), [tests/server/test_generation_accounting.py:93-139]()

---

# Page: `ft launch`: Coding Agent Integration

# `ft launch`: Coding Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [python/freetoken/launch.py](python/freetoken/launch.py)

</details>



The `ft launch` subcommand is an orchestration utility implemented in `python/freetoken/launch.py` designed to bridge local FreeToken model serving with third-party autonomous coding agents. It automates server discovery, environment sanitization, configuration patching, and dependency installation for agents such as Claude Code, Codex, OpenCode, OpenClaw, Hermes, and DeepSeek Harness (DSH).

Sources: [python/freetoken/launch.py:1-127](), [docs/cli.md:12-14]()

## Purpose and Scope

Coding agents typically rely on hardcoded cloud provider configurations or proprietary API endpoints. `ft launch` provides a unified workflow to point these agents at a local FreeToken server instance:
1. **Server Discovery**: Queries local HTTP endpoints (`/v1/models` and `/v1/stats`) to extract served model identifiers, input modalities, and context window lengths [python/freetoken/launch.py:180-220]().
2. **Environment Sanitization**: Strips conflicting cloud provider API keys (such as `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and `CODEX_API_KEY`) to prevent fallback to remote services [python/freetoken/launch.py:37-48]().
3. **Config Patching**: Dynamically alters agent configuration files (YAML, JSON, or SQLite databases) to inject local base URLs and model specs [python/freetoken/launch.py:34-36]().
4. **Lifecycle Management**: Inspects local agent installations, verifies binary dependencies, and provides automated installer invocation via `AgentInstaller` definitions [python/freetoken/launch.py:84-127]().

Sources: [python/freetoken/launch.py:19-127](), [docs/cli.md:12-14]()

---

## Technical Architecture

The integration follows a structured execution pipeline managed by `LaunchContext`, `CommandSpec`, and `AgentInstaller` dataclasses.

### Title: Agent Launch and Discovery Pipeline
```mermaid
graph TD
    A["ft_launch_CLI"] --> B["resolve_server_url(server: str)"]
    B --> C["discover_server_model(server: ServerURL)"]
    C --> D["_stats_model(server: ServerURL)"]
    D --> E["_prepare_agent_command(ctx: LaunchContext)"]
    E --> F["CommandSpec(argv, env, unset_env)"]
    F --> G["subprocess.run(spec.argv)"]
```
Sources: [python/freetoken/launch.py:51-81](), [python/freetoken/launch.py:146-206]()

---

## Server Discovery, Modality, and Context-Window Checks

`ft launch` queries the local server to inspect capabilities before invoking any agent subprocess.

- **`resolve_server_url`**: Normalizes the server URL input, falling back to `FREETOKEN_HOST` environment variables or `DEFAULT_SERVER` (`http://127.0.0.1:1919`) [python/freetoken/launch.py:19](), [python/freetoken/launch.py:146-167]().
- **`discover_server_model`**: Sends an HTTP GET request to `openai_base_url/models` to retrieve served model identifiers and limits [python/freetoken/launch.py:196-206]().
- **`_stats_model` and `_input_modalities`**: Queries `server.origin/v1/stats` to verify supported input modalities (e.g., `["text", "image"]`) [python/freetoken/launch.py:180-194]().
- **Context Length Fallback**: If the server metadata omits context length limits, `FALLBACK_CONTEXT_WINDOW` (`128_000`) is assigned to prevent premature compaction or startup failure [python/freetoken/launch.py:24-25]().

Sources: [python/freetoken/launch.py:19-25](), [python/freetoken/launch.py:146-206]()

---

## Environment Cleaning and Config Patching

To force agents to utilize the local FreeToken server instead of commercial APIs, `ft launch` manages environment variables and config files via explicit sanitization sets.

### Title: Agent Configuration and Environment Patching Architecture
```mermaid
graph TD
    subgraph "Config_Patching_Entities"
        H["LaunchContext"] --> I["patch_claosed_config()"]
        H --> J["patch_codex_config()"]
        H --> K["patch_dsh_config()"]
    end
    subgraph "Environment_Sanitization_Lists"
        L["CODEX_CLEAR_ENV"] --> M["_prepare_agent_command()"]
        N["OPENCLAW_CLEAR_ENV"] --> M
        O["CLOUD_PROVIDER_API_KEY_ENV"] --> M
    end
    M --> P["CommandSpec"]
```
Sources: [python/freetoken/launch.py:37-48](), [python/freetoken/launch.py:68-81]()

- **`CLOUD_PROVIDER_API_KEY_ENV`**: Defines commercial API keys (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, etc.) that are purged from the subprocess environment [python/freetoken/launch.py:37-46]().
- **Agent-Specific Clear Lists**: `CODEX_CLEAR_ENV` and `OPENCLAW_CLEAR_ENV` extend base cloud keys with agent-specific tokens [python/freetoken/launch.py:47-48]().
- **DSH Patching**: For DeepSeek Harness (`dsh`), `DSH_LAUNCH_SETTINGS_NAME` and `DSH_LAUNCH_PATCH_NAME` handle YAML-based configuration patching [python/freetoken/launch.py:35-36]().

Sources: [python/freetoken/launch.py:37-48](), [python/freetoken/launch.py:68-81]()

---

## Agent Installers and Lifecycle Management

`AGENT_INSTALLERS` maps agent identifiers to `AgentInstaller` instances, defining display names, install scripts, required shell dependencies, and default environment flags [python/freetoken/launch.py:84-127]().

- **Codex**: Configured with `CODEX_PROFILE = "freetoken-launch"` and `CODEX_PROVIDER_NAME = "FreeToken"`, writing to `CODEX_CATALOG_NAME` [python/freetoken/launch.py:20-23]().
- **Hermes**: Enforces `HERMES_MIN_CONTEXT_LENGTH = 64_000` and configures `HERMES_API_KEY = "freetoken-local"` [python/freetoken/launch.py:31-32]().
- **DeepSeek Harness (DSH)**: Verifies node engine requirements against `DSH_MIN_NODE = (22, 19)` [python/freetoken/launch.py:33-34]().

Sources: [python/freetoken/launch.py:19-48](), [python/freetoken/launch.py:84-127]()

---

## Error Handling and Validation

- **Connectivity Failures**: Connection errors against `ServerURL` raise a `RuntimeError` through `discover_server_model` if the local server is unreachable [python/freetoken/launch.py:196-202]().
- **Dry Run Support**: `LaunchContext.dry_run` allows users to print resolved command arguments and environment variables without modifying configuration files or spawning subprocesses [python/freetoken/launch.py:68-74]().

Sources: [python/freetoken/launch.py:68-74](), [python/freetoken/launch.py:196-202]()

---

# Page: `ft checkpoint` and `ft bench bw`

# `ft checkpoint` and `ft bench bw`

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [python/freetoken/checkpoint/convert.py](python/freetoken/checkpoint/convert.py)
- [python/freetoken/kernel/fla/utils.py](python/freetoken/kernel/fla/utils.py)
- [python/freetoken/launch.py](python/freetoken/launch.py)
- [python/freetoken/models/qwen4_exp/__init__.py](python/freetoken/models/qwen4_exp/__init__.py)
- [python/freetoken/models/qwen4_exp/weight.py](python/freetoken/models/qwen4_exp/weight.py)
- [python/freetoken/moe/benchbw.py](python/freetoken/moe/benchbw.py)

</details>



This section details the utilities used to prepare models for high-performance inference and calibrate the hybrid execution engine. The `ft checkpoint` command handles the conversion of HuggingFace safetensors into the optimized FreeToken Weight (FTW) format, while `ft bench bw` profiles hardware performance to automate the selection of Mixture-of-Experts (MoE) backends.

## 1. `ft checkpoint`: FTW Format Conversion

The `ft checkpoint` command converts standard HuggingFace model directories into the **FTW (FreeToken Weight)** format [docs/cli.md:13-14](). FTW is FreeToken's self-contained fast-load format designed to bypass standard `safetensors` overhead, enabling the engine to load weights via an optimized path [python/freetoken/checkpoint/convert.py:1-14]().

### Conversion Workflow and Data Flow

The conversion process, implemented in `freetoken.checkpoint`, involves resolving the target GPU, determining shard limits, copying non-weight metadata, and executing the repack logic.

**Key Implementation Details:**
*   **Metadata Preservation**: Non-weight files (configuration, tokenizers, custom code) are recursively preserved and copied to the output directory, ensuring the FTW directory is a fully self-contained checkpoint [python/freetoken/checkpoint/convert.py:69-103]().
*   **Streamable Sinks**: Expert banks can be streamed through a completion sink (`_ConvertSink`) which writes completed layers immediately and releases them, capping peak conversion RAM to in-flight layers [python/freetoken/checkpoint/convert.py:106-148]().
*   **Fingerprinting**: Source fingerprints combining quantization settings, architectures, and file stats are stored in the FTW index to track provenance [python/freetoken/checkpoint/convert.py:40-56]().

### Diagram: Checkpoint Conversion Pipeline
This diagram maps the natural language "Conversion" process to the code entities in the `checkpoint` module.

```mermaid
graph TD
    subgraph "Source Space (HuggingFace)"
        HF["HFSafetensorsDir"]
    end

    subgraph "Code Entity Space (python/freetoken/checkpoint/)"
        CONV["convert_checkpoint() in convert.py"]
        SINK["_ConvertSink"]
        META["_copy_metadata()"]
    end

    subgraph "Destination Space (FTW)"
        FTW["FTWShardFiles"]
        IDX["index.json"]
    end

    HF --> CONV
    CONV --> META
    CONV --> SINK
    SINK -- "StreamedWrite" --> FTW
    META -- "CopyMetadata" --> IDX
```
Sources: [python/freetoken/checkpoint/convert.py:1-148](), [docs/cli.md:13-14]()

---

## 2. `ft bench bw`: Bandwidth Calibration

The `ft bench bw` command measures host RAM vs. PCIe bandwidth to calibrate the MoE backend selection for a specific machine [python/freetoken/moe/benchbw.py:1-3](). This profiling is essential for the `hybrid` backend, which overlaps PCIe transfers with CPU computation.

### Benchmarking Methodology
*   **Hardware Ceilings**: Measures raw STREAM-style CPU DRAM reads and linear pinned-to-device PCIe copies [python/freetoken/moe/benchbw.py:6-7]().
*   **Kernel Profiling**: Runs the actual `CpuMoeExecutor` (CPU GEMV) and PCIe gather routines to determine real-world performance for specific expert formats [python/freetoken/moe/benchbw.py:8-11]().
*   **Contention Measurement**: Measures both CPU and PCIe paths concurrently to account for host DRAM contention, setting the fetch split for the hybrid backend [python/freetoken/moe/benchbw.py:12-14]().
*   **Workload Presets**: Predefined workloads for popular architectures (e.g., `qwen3.6-moe`, `dsv4`, `glm5.3-flash-nvfp4`) and canonical per-dtype tuning workloads drive the benchmarking suite [python/freetoken/moe/benchbw.py:115-146]().

### Profile Resolution
Profiles are stored as JSON files per GPU (e.g., `$XDG_CACHE_HOME/freetoken/benchbw/<gpu-uuid>.json`), allowing multi-GPU systems to maintain independent hardware profiles [python/freetoken/moe/benchbw.py:24-26](). The runtime engine consults these profiles to automatically select between `offload` and `hybrid` based on measured bandwidth ratios [python/freetoken/moe/benchbw.py:16-19]().

### Diagram: Bandwidth Profiling to Engine Configuration
This diagram illustrates how `ft bench bw` bridges hardware profiling code to engine configuration logic.

```mermaid
graph LR
    subgraph "Profiling Space (python/freetoken/moe/)"
        BBW["benchbw.py"]
        PROF["benchbw/<uuid>.json"]
    end

    subgraph "Resolution Space"
        LBR["load_backend_recommendation()"]
        LHF["load_hybrid_fetch_fraction()"]
    end

    subgraph "Runtime Initialization"
        AUTO["MoEStrategyAuto"]
        FETCH["FetchFractionCalculation"]
    end

    BBW --> PROF
    PROF --> LBR
    PROF --> LHF
    LBR --> AUTO
    LHF --> FETCH
```
Sources: [python/freetoken/moe/benchbw.py:1-33](), [python/freetoken/moe/benchbw.py:115-146]()

---

## 3. CLI Command Reference

### `ft checkpoint` Flags
| Flag | Default | Purpose |
| :--- | :--- | :--- |
| `--model` | Required | Source HF safetensors directory |
| `--out` | Required | Output FTW checkpoint directory |
| `--dtype` | `bfloat16` | Weights data type (`bfloat16`, `float16`, `float32`) |
| `--moe-backend` | `offload` | Target layout: `offload` (for host banks) or `triton` (dense) |
| `--shard-gib` | `8.0` | Max shard size in GiB (aligned to 4096 bytes) |

### `ft bench bw` Flags
| Flag | Default | Purpose |
| :--- | :--- | :--- |
| `--dtype` | `all` | Specific expert formats to bench (e.g., `nvfp4`, `bf16`, `mxfp4`) [python/freetoken/moe/benchbw.py:28-29, 68]() |
| `--model` | `none` | Bench specific model geometries (e.g., `qwen3.6-moe`, `dsv4`) [python/freetoken/moe/benchbw.py:30, 115-126]() |
| `--gpu` | First visible | GPU to bench (UUID or index) [python/freetoken/moe/benchbw.py:32, 52-57]() |
| `--isa` | `auto` | Force CPU ISA tier: `scalar`, `avx2`, `avx512`, `avx512bf16` [python/freetoken/moe/benchbw.py:79-88]() |

Sources: [docs/cli.md:13-14](), [python/freetoken/checkpoint/convert.py:1-148](), [python/freetoken/moe/benchbw.py:1-149]()

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/control_cli.py](python/freetoken/control_cli.py)
- [python/freetoken/message/__init__.py](python/freetoken/message/__init__.py)
- [python/freetoken/message/backend.py](python/freetoken/message/backend.py)
- [python/freetoken/server/api_server.py](python/freetoken/server/api_server.py)
- [python/freetoken/server/control_api.py](python/freetoken/server/control_api.py)
- [python/freetoken/server/request_ring.py](python/freetoken/server/request_ring.py)
- [python/freetoken/server/stats.py](python/freetoken/server/stats.py)
- [tests/server/test_generation_accounting.py](tests/server/test_generation_accounting.py)

</details>



The FreeToken API Server (implemented in `python/freetoken/server/api_server.py`) [python/freetoken/server/api_server.py:1-171]() is a high-performance, multi-process HTTP gateway that provides compatibility with major LLM provider protocols. It acts as the frontend coordinator, translating external HTTP requests into internal ZeroMQ (ZMQ) messages for the inference engine while managing request lifecycle, telemetry, and protocol-specific formatting.

## Architecture and FrontendManager

FreeToken utilizes a decoupled multi-process architecture to ensure that the Python Global Interpreter Lock (GIL) and HTTP overhead do not interfere with high-throughput inference. The system is divided into a Frontend API process and one or more Backend Engine processes. The `FrontendManager` class `[python/freetoken/server/api_server.py:132-171]()` orchestrates this flow using asynchronous ZMQ push/pull queues (`ZmqAsyncPushQueue` `[python/freetoken/server/api_server.py:134]()`, `ZmqAsyncPullQueue` `[python/freetoken/server/api_server.py:135]()`).

The server manages request correlation through internal mapping structures (`ack_map` and `event_map` `[python/freetoken/server/api_server.py:138-139]()`) and transitions through explicit maintenance states (`loading`, `serving`, `rebuilding`, `failed`) tracked by `FrontendManager.maintenance_state` `[python/freetoken/server/api_server.py:149-157]()`.

Title: FrontendManager and ZMQ IPC Architecture
```mermaid
graph TD
    subgraph "python/freetoken/server/api_server.py"
    FM["FrontendManager"]
    PushQ["ZmqAsyncPushQueue[BaseTokenizerMsg]"]
    PullQ["ZmqAsyncPullQueue[BaseFrontendMsg]"]
    AckMap["ack_map: Dict[int, List[UserReply]]"]
    EventMap["event_map: Dict[int, asyncio.Event]"]
    end

    subgraph "Internal Messaging"
    TokenizeMsg["TokenizeMsg / UserMsg"]
    UserReply["UserReply"]
    end

    FM -- "Push Request" --> PushQ
    PushQ -- "ZMQ Socket" --> TokenizeMsg
    UserReply -- "ZMQ Socket" --> PullQ
    PullQ -- "Dispatch" --> AckMap
    PullQ -- "Notify" --> EventMap
```
**Sources:** [python/freetoken/server/api_server.py:132-171](), [python/freetoken/message/__init__.py:1-44]()

## Protocol Adapters and Endpoints

FreeToken supports multiple API protocol standards, registering modular routers during server initialization (`register_openai_routes`, `register_anthropic_routes`, `register_control_routes`, `register_accounting_routes`) `[python/freetoken/server/api_server.py:39-46]()`.

- **OpenAI-Compatible API**: Implements `/v1/chat/completions`, `/v1/models`, and `/v1/responses` endpoints with SSE streaming and tool calling. For details, see [OpenAI-Compatible API](#3.1).
- **Anthropic-Compatible API**: Implements the Anthropic Messages API adapter (`/v1/messages`) with block management and XML tool parsing. For details, see [Anthropic-Compatible API](#3.2).
- **Control API**: Provides read-only control-plane and maintenance endpoints such as `/health`, `/v1/requests`, and `/v1/stats` (`python/freetoken/server/control_api.py`) `[python/freetoken/server/control_api.py:52-80]()`.

**Sources:** [python/freetoken/server/api_server.py:38-46](), [python/freetoken/server/control_api.py:52-80]()

## Generation Core and Tool-Call Parsing

The protocol-neutral generation layer coordinates event streams (`generate_events`, `generate_full`, `GenSpec`, `GenEvent`) `[tests/server/test_generation_accounting.py:22-27]()`, parsing tool calls and reasoning segments from raw token outputs.

- For details on generation loops, `FunctionCallParser`, `ReasoningParser`, and model-specific parsing, see [Generation Core and Tool-Call Parsing](#3.3).

**Sources:** [tests/server/test_generation_accounting.py:20-27]()

## Telemetry, Stats, and Request Accounting

Runtime metrics and request auditing are managed via the `StatsTracker` class (`python/freetoken/server/stats.py`) `[python/freetoken/server/stats.py:13-102]()` and the `RequestRing` buffer (`python/freetoken/server/request_ring.py`) `[python/freetoken/server/request_ring.py:29-71]()`. Every `UserReply` observed by `FrontendManager` updates sliding-window throughput, token counters, and VRAM utilization metrics.

Title: StatsTracker and RequestRing Telemetry Architecture
```mermaid
graph TD
    subgraph "python/freetoken/server/stats.py"
    ST["StatsTracker"]
    ObserveMethod["observe(reply, now)"]
    DecodeRate["decode_tps()"]
    PrefillRate["prefill_tps()"]
    end

    subgraph "python/freetoken/server/request_ring.py"
    Ring["RequestRing"]
    RecordAdd["add(rec: RequestRecord)"]
    P95["p95_ms()"]
    end

    subgraph "Endpoints"
    StatsRoute["/v1/stats"]
    ReqRoute["/v1/requests"]
    end

    ObserveMethod --> ST
    ST --> DecodeRate
    ST --> PrefillRate
    RecordAdd --> Ring
    Ring --> P95
    DecodeRate --> StatsRoute
    P95 --> StatsRoute
    Ring --> ReqRoute
```
**Sources:** [python/freetoken/server/stats.py:13-102](), [python/freetoken/server/request_ring.py:29-71](), [python/freetoken/server/control_api.py:52-80]()

- For details on request accounting middleware and sliding-window metrics, see [Telemetry, Stats, and Request Accounting](#3.4).

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/server/api_models.py](python/freetoken/server/api_models.py)
- [python/freetoken/server/generation.py](python/freetoken/server/generation.py)
- [python/freetoken/server/model_meta.py](python/freetoken/server/model_meta.py)
- [python/freetoken/server/openai_api.py](python/freetoken/server/openai_api.py)
- [python/freetoken/server/responses_api.py](python/freetoken/server/responses_api.py)
- [python/freetoken/tokenizer/effort.py](python/freetoken/tokenizer/effort.py)
- [tests/server/test_anthropic_api.py](tests/server/test_anthropic_api.py)
- [tests/server/test_openai_api.py](tests/server/test_openai_api.py)
- [tests/server/test_responses_api.py](tests/server/test_responses_api.py)

</details>



The FreeToken API server provides a high-performance, multi-protocol interface for Large Language Models. The OpenAI-compatible layer implements the standard `/v1/chat/completions`, `/v1/completions`, and `/v1/models` endpoints, alongside a specialized `/v1/responses` adapter for coding agents like Codex.

## Architecture and Data Flow

The API server acts as a frontend adapter that translates external HTTP requests into internal `GenSpec` objects (`python/freetoken/server/generation.py`). These objects are then submitted to the `FrontendManager` (referred to as `state` in the API layer) for execution by the inference engine.

### Request Translation Flow
The following diagram illustrates how an incoming OpenAI request is transformed and routed through system code entities.

**OpenAI Request to Engine Flow**
```mermaid
graph TD
    subgraph "HTTP Interface"
        APIClient["Client"] -- "POST /v1/chat/completions" --> FastAPIApp["FastAPI app (openai_api.py)"]
        RespClient["Codex Client"] -- "POST /v1/responses" --> ResponsesApp["register_responses_routes (responses_api.py)"]
    end

    subgraph "Code Entity Space"
        FastAPIApp -- "calls chat_request_to_genspec" --> GenSpecBuilder["chat_request_to_genspec (openai_api.py)"]
        ResponsesApp -- "calls convert_responses_to_genspec" --> RespSpecBuilder["convert_responses_to_genspec (responses_api.py)"]
        
        GenSpecBuilder -- "renders messages via render_messages" --> NeutralSpec["GenSpec (generation.py)"]
        RespSpecBuilder -- "builds neutral spec" --> NeutralSpec
        
        NeutralSpec -- "submitted via submit_generation" --> SubmitGen["submit_generation (generation.py)"]
        SubmitGen -- "invokes state.new_user" --> EngineState["FrontendManager (state)"]
    end

    EngineState -- "IPC / ZMQ" --> InferenceEngine["Engine Scheduler"]

    style APIClient stroke-width:2px
    style RespClient stroke-width:2px
    style InferenceEngine stroke-width:2px
```
Sources: [python/freetoken/server/openai_api.py:59-86](), [python/freetoken/server/openai_api.py:115-125](), [python/freetoken/server/responses_api.py:111-133](), [python/freetoken/server/generation.py:135-150]()

## Endpoints and Schemas

### Chat Completions (`/v1/chat/completions`)
This endpoint supports both synchronous and streaming (SSE) responses using the `ChatCompletionRequest` schema [python/freetoken/server/api_models.py:63-93](). It handles standard OpenAI fields while adding support for DeepSeek-style reasoning toggles.

*   **Tool Handling:** Supports `tools` and `tool_choice`. If `tool_choice` is "none", parsing is disabled even if tools are provided [python/freetoken/server/openai_api.py:82]().
*   **Reasoning Effort:** Maps `reasoning_effort` (low, medium, high) to template-specific toggles like `enable_thinking` and `thinking_mode` via `effort_toggle_kwargs` [python/freetoken/server/openai_api.py:69-70](), [python/freetoken/server/openai_api.py:169-175]().
*   **DeepSeek Thinking:** Supports the `thinking` toggle object (e.g., `{"type": "enabled"}`) to explicitly control Chain-of-Thought generation [python/freetoken/server/openai_api.py:48-55]().

Sources: [python/freetoken/server/openai_api.py:118-125](), [python/freetoken/server/api_models.py:63-93]()

### Models (`/v1/models`)
Returns a `ModelList` containing `ModelCard` objects [python/freetoken/server/api_models.py:131-149](). FreeToken-specific metadata published through this route includes:
*   `max_model_len` / `context_length`: The model's native limit derived from `state.config` [python/freetoken/server/openai_api.py:138-144]().
*   `supported_reasoning_efforts`: Probed effort levels available for the current model, allowing clients to discover valid values for the `reasoning_effort` parameter [python/freetoken/server/openai_api.py:139-147]().

Sources: [python/freetoken/server/openai_api.py:134-148](), [python/freetoken/server/api_models.py:131-149]()

### Responses API (`/v1/responses`)
A specialized adapter designed for the `codex` backend implemented in `python/freetoken/server/responses_api.py`. It implements a stateless subset of the OpenAI Responses API [python/freetoken/server/responses_api.py:1-16]().
*   **Statelessness:** Ignores `store`, `previous_response_id`, and `background`. Clients must resend full context in the `input` field [python/freetoken/server/responses_api.py:104-132]().
*   **Keep-Alive:** Emits periodic keep-alive SSE frames (default 15s interval via `KEEPALIVE_INTERVAL_S`) to prevent proxy timeouts during long prefill or reasoning phases, as `codex` has a 300s stream-idle timeout [python/freetoken/server/responses_api.py:82-85]().
*   **Reasoning Folding:** Reasoning items replayed as `input` are folded back into their assistant turn as `reasoning_content` to maintain context across turns [python/freetoken/server/responses_api.py:14-15]().

Sources: [python/freetoken/server/responses_api.py:1-16](), [python/freetoken/server/responses_api.py:82-142]()

## Implementation Details

### Reasoning and Tool Call Extraction
FreeToken performs real-time parsing of the token stream to separate reasoning (Chain-of-Thought) from content and tool calls.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `GenSpec` | Unified internal representation of a generation request. | [python/freetoken/server/generation.py:135-150]() |
| `ReasoningDelta` | Event emitted when new reasoning tokens are generated. | [python/freetoken/server/generation.py:68-70]() |
| `ToolCallsDelta` | Event emitted when a tool call is identified and parsed. | [python/freetoken/server/generation.py:102-108]() |
| `render_messages` | Converts message lists into template-ready formats. | [python/freetoken/server/generation.py:38]() |
| `resolve_sampling` | Merges request-level sampling parameters with model defaults. | [python/freetoken/server/generation.py:160-170]() |

The API layer uses `ReasoningParser` and `FunctionCallParser` (configured in the model's engine state) to detect tags like `<thought>` or `[THINK]` [python/freetoken/server/generation.py:37-43](). These are stripped from the `content` field and moved to `reasoning_content` in the OpenAI response. The `ChatCompletionRequest` also supports field aliases like `reasoning` and `thinking` when replaying prior assistant turns [tests/server/test_openai_api.py:149-163]().

Sources: [python/freetoken/server/generation.py:37-43](), [python/freetoken/server/generation.py:68-150](), [tests/server/test_openai_api.py:149-163]()

### Maintenance Gating
The server implements `_maintenance_gate` to protect the engine during lifecycle transitions [python/freetoken/server/openai_api.py:93-107](). It returns a `503 Service Unavailable` with specific error messages if the engine is:
*   `loading`: Initializing weights and CUDA kernels [python/freetoken/server/openai_api.py:97-101]().
*   `rebuild`: Dynamically resizing KV or MoE pools [python/freetoken/server/openai_api.py:104-105]().
*   `failed`: Encountered an unrecoverable runtime error requiring restart [python/freetoken/server/openai_api.py:102-103]().

Sources: [python/freetoken/server/openai_api.py:93-107](), [python/freetoken/server/responses_api.py:120-123]()

## Streaming Format (SSE)

FreeToken follows the OpenAI Server-Sent Events (SSE) standard. Each chunk is a JSON object prefixed with `data: `.

**Chat Completion Stream Sequence**
```mermaid
sequenceDiagram
    participant Client as Client
    participant OpenAIAdapter as register_openai_routes (openai_api.py)
    participant GenCore as generate_events (generation.py)

    Client->>OpenAIAdapter: "POST /v1/chat/completions (stream=true)"
    OpenAIAdapter->>GenCore: "generate_events(uid, spec, state)"
    
    GenCore-->>OpenAIAdapter: "ReasoningDelta(text='Thinking...')"
    OpenAIAdapter-->>Client: "data: {\"choices\": [{\"delta\": {\"reasoning_content\": \"Thinking...\"}}]}"
    
    GenCore-->>OpenAIAdapter: "ContentDelta(text='Hello')"
    OpenAIAdapter-->>Client: "data: {\"choices\": [{\"delta\": {\"content\": \"Hello\"}}]}"
    
    GenCore-->>OpenAIAdapter: "GenDone(finish_reason='stop')"
    OpenAIAdapter-->>Client: "data: {\"choices\": [{\"finish_reason\": \"stop\", \"delta\": {}}]}"
    OpenAIAdapter-->>Client: "data: [DONE]"
```
Sources: [python/freetoken/server/openai_api.py:118-125](), [python/freetoken/server/generation.py:35](), [python/freetoken/server/generation.py:68-120]()

### Token Accounting and Usage
Usage statistics are included in the final stream chunk if `stream_options.include_usage` is set, or in the standard JSON response for non-streaming calls [python/freetoken/server/api_models.py:36-37](). For the Responses API, `ResponseUsage` includes `InputTokensDetails` and `OutputTokensDetails` to provide granular performance tracking [python/freetoken/server/responses_api.py:53-57]().

Sources: [python/freetoken/server/api_models.py:36-37](), [python/freetoken/server/responses_api.py:53-57]()

---

# Page: Anthropic-Compatible API

# Anthropic-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/server/anthropic_api.py](python/freetoken/server/anthropic_api.py)
- [python/freetoken/server/responses_api.py](python/freetoken/server/responses_api.py)
- [tests/server/test_anthropic_api.py](tests/server/test_anthropic_api.py)
- [tests/server/test_responses_api.py](tests/server/test_responses_api.py)

</details>



The Anthropic-Compatible API provides a translation layer that allows clients designed for the Anthropic Messages API (such as Claude Code) to interact with FreeToken. It implements the `/v1/messages` and `/v1/messages/count_tokens` endpoints by adapting FreeToken's protocol-neutral generation primitives into the Anthropic wire format [python/freetoken/server/anthropic_api.py:1-9]().

## Overview and Data Flow

The adapter operates by converting incoming `AnthropicMessagesRequest` objects into internal `GenSpec` specifications. These are processed by the core engine, and the resulting stream of semantic events (`GenEvent`) is formatted back into Anthropic's block-based SSE (Server-Sent Events) stream.

### Request Transformation Flow

The following diagram illustrates how an Anthropic request is decomposed and routed through the FreeToken server entities.

**Diagram: Anthropic Request to Code Entity Mapping**
```mermaid
graph TD
    Client["AnthropicClient"] -- "POST /v1/messages" --> R["register_anthropic_routes"]
    R -- "Schema Validation" --> AMR["AnthropicMessagesRequest"]
    AMR -- "convert_anthropic_to_genspec" --> GS["GenSpec"]
    GS -- "submit_generation" --> FM["submit_generation"]
    FM -- "ZMQ/IPC" --> Engine["InferenceEngine"]
    
    subgraph "freetoken.server.anthropic_api"
        R
        AMR
        GS
    end
    
    subgraph "freetoken.server.generation"
        FM
    end
```
Sources: [python/freetoken/server/anthropic_api.py:77-90](), [python/freetoken/server/anthropic_api.py:109-120](), [python/freetoken/server/generation.py:52]()

## Message Conversion Logic

FreeToken performs deep inspection of the Anthropic message list to handle multi-modal block types and specialized roles.

### Role Mapping
*   **System Messages**: Anthropic's top-level `system` field or `role: "system"` blocks within the message array are extracted and prepended to the internal message list [python/freetoken/server/anthropic_api.py:228-237]().
*   **Tool Results**: `role: "user"` messages containing `tool_result` blocks are converted to the internal `role: "tool"` format, ensuring compatibility with standard chat templates [python/freetoken/server/anthropic_api.py:330-340]().
*   **Thinking/Reasoning**: Anthropic `thinking` blocks are mapped to internal `reasoning_content` [python/freetoken/server/anthropic_api.py:314-325]().

### Tool Call Handling
Anthropic `tool_use` blocks are converted into standard `tool_calls` within the `assistant` message. The adapter handles the conversion of JSON input schemas and tool choice configurations (`auto`, `any`, `tool`) [python/freetoken/server/anthropic_api.py:240-266]().

Sources: [python/freetoken/server/anthropic_api.py:214-350](), [tests/server/test_anthropic_api.py:66-130]()

## Streaming Block Management

The streaming implementation (`anthropic_event_stream`) translates FreeToken's `GenEvent` stream into the specific sequence of events required by the Anthropic protocol: `message_start`, `content_block_start`, `content_block_delta`, `content_block_stop`, and `message_stop` [python/freetoken/server/anthropic_api.py:424-430](). It also supports protocol-native `ping` keepalive events to bridge long queue or prefill gaps (`KEEPALIVE_INTERVAL_S = 15.0`) [python/freetoken/server/anthropic_api.py:58-60]().

### Block Transitions
The adapter maintains state to detect when the model switches between different output types (e.g., from reasoning to text, or text to tool call).

| Internal Event | Anthropic Action |
| :--- | :--- |
| `ReasoningDelta` | Emits `content_block_delta` for a `thinking` block [python/freetoken/server/anthropic_api.py:469-478](). |
| `ContentDelta` | Emits `content_block_delta` for a `text` block [python/freetoken/server/anthropic_api.py:480-488](). |
| `ToolCallStart` | Opens a new `tool_use` block with `id` and `name` [python/freetoken/server/anthropic_api.py:490-501](). |
| `ToolCallArgsDelta` | Streams partial JSON into the `input` field of the active tool block [python/freetoken/server/anthropic_api.py:503-512](). |

**Diagram: Streaming Event Transformation**
```mermaid
sequenceDiagram
    participant E as InferenceEngine
    participant G as generate_events
    participant A as anthropic_event_stream
    participant C as AnthropicClient

    E->>G: TokenGenerated
    G->>A: ReasoningDelta("thinking...")
    A->>C: event: content_block_delta (type: thinking_delta)
    
    E->>G: TokenGenerated
    G->>A: ContentDelta("Hello")
    A->>C: event: content_block_delta (type: text_delta)
    
    G->>A: GenDone(finish_reason="stop")
    A->>C: event: message_delta (stop_reason: end_turn)
    A->>C: event: message_stop
```
Sources: [python/freetoken/server/anthropic_api.py:424-540](), [tests/server/test_anthropic_api.py:43-60]()

## Model-Specific Parsing & XML Tool-Call Parsing

The Anthropic adapter relies on specialized parsers and detectors to extract structured data from raw token streams for models utilizing custom markup or XML structures.

*   **Reasoning Extraction**: Parsed via specialized reasoning blocks and mapped into the Anthropic streaming block structure.
*   **Tool Calls**: XML and model-specific tool call formats are parsed into structured JSON arguments matching the Anthropic `tool_use` expectations [python/freetoken/server/anthropic_api.py:240-266]().

Sources: [python/freetoken/server/anthropic_api.py:214-266]()

## Stop Reason Mapping

FreeToken maps internal generation finish reasons to Anthropic's `stop_reason` values using the `STOP_REASON_MAP` [python/freetoken/server/anthropic_api.py:62-66]().

| FreeToken `finish_reason` | Anthropic `stop_reason` |
| :--- | :--- |
| `stop` | `end_turn` |
| `length` | `max_tokens` |
| `tool_calls` | `tool_use` |

If a specific stop sequence was matched, the `stop_reason` is set to `stop_sequence` and the matched string is returned in the `stop_sequence` field via the `_anthropic_stop` helper [python/freetoken/server/anthropic_api.py:69-74]().

Sources: [python/freetoken/server/anthropic_api.py:62-74]()

---

# Page: Generation Core and Tool-Call Parsing

# Generation Core and Tool-Call Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/kvcache/hybrid_swa_pool.py](python/freetoken/kvcache/hybrid_swa_pool.py)
- [python/freetoken/scheduler/cache.py](python/freetoken/scheduler/cache.py)
- [python/freetoken/scheduler/config.py](python/freetoken/scheduler/config.py)
- [python/freetoken/server/function_call_parser.py](python/freetoken/server/function_call_parser.py)
- [python/freetoken/server/generation.py](python/freetoken/server/generation.py)
- [python/freetoken/server/openai_api.py](python/freetoken/server/openai_api.py)
- [python/freetoken/server/reasoning_parser.py](python/freetoken/server/reasoning_parser.py)
- [python/freetoken/utils/__init__.py](python/freetoken/utils/__init__.py)
- [tests/scheduler/test_abort_inflight_prefill.py](tests/scheduler/test_abort_inflight_prefill.py)
- [tests/server/test_minimax_m3_parsers.py](tests/server/test_minimax_m3_parsers.py)
- [tests/server/test_openai_api.py](tests/server/test_openai_api.py)
- [tests/server/test_streaming_model_matrix.py](tests/server/test_streaming_model_matrix.py)

</details>



The generation layer in FreeToken provides a protocol-neutral interface that bridges high-level API requests (OpenAI, Anthropic, Responses) with the low-level inference engine. It is responsible for managing the generation lifecycle, extracting structured reasoning (chain-of-thought), and parsing tool calls from raw token streams in real-time.

## Protocol-Neutral Architecture

FreeToken utilizes a unified internal representation for generation requests called `GenSpec` `[python/freetoken/server/generation.py:135-150]()`. Every supported protocol adapter (OpenAI, Anthropic, or the internal Responses API) converts its specific wire format into a `GenSpec` before submission to the engine `[python/freetoken/server/generation.py:3-12]()`.

### Data Flow and Event System
The generation process produces a stream of `GenEvent` objects. These events allow the server to handle partial updates for reasoning, content, and tool calls without adapters needing to re-parse raw strings `[python/freetoken/server/generation.py:61-67]()`.

| Event Type | Purpose |
| :--- | :--- |
| `ReasoningDelta` | Incremental fragments of the model's chain-of-thought/reasoning `[python/freetoken/server/generation.py:68-71]()`. |
| `ContentDelta` | Standard message content fragments `[python/freetoken/server/generation.py:73-77]()`. |
| `ToolCallStart` | Signal that a tool call has been detected; contains the tool name `[python/freetoken/server/generation.py:78-90]()`. |
| `ToolCallArgsDelta` | Incremental JSON fragments for tool arguments `[python/freetoken/server/generation.py:91-100]()`. |
| `ToolCallsDelta` | The finalized, complete tool call(s) `[python/freetoken/server/generation.py:101-109]()`. |
| `GenDone` | Termination signal with usage statistics and finish reason `[python/freetoken/server/generation.py:110-118]()`. |

Sources: `[python/freetoken/server/generation.py:1-150]()`

## Natural Language to Code Mapping: Generation Lifecycle

This diagram illustrates how a user request flows from the API boundary into the core generation logic, transforming from natural language structures into code entities.

```mermaid
graph TD
    subgraph "Natural Language Space (API)"
        A["UserChatRequest"] --> B["OpenAIOrAnthropicProtocol"]
    end

    subgraph "Code Entity Space (Generation Core)"
        B --> C["GenSpec[python/freetoken/server/generation.py:135-150]"]
        C --> D["generate_events[python/freetoken/server/generation.py]"]
        
        D --> E["ReasoningParser[python/freetoken/server/reasoning_parser.py]"]
        D --> F["FunctionCallParser[python/freetoken/server/function_call_parser.py]"]
        
        E --> G["GenEventStream"]
        F --> G
        
        G --> H["GenResult[python/freetoken/server/generation.py:123-133]"]
    end
    
    subgraph "Inference Engine"
        D <--> I["EngineGenerate[python/freetoken/engine.py]"]
    end
```
Sources: `[python/freetoken/server/generation.py:1-150]`, `[python/freetoken/server/reasoning_parser.py:90-124]`, `[python/freetoken/server/function_call_parser.py:67-82]()`

## Reasoning and Chain-of-Thought Extraction

FreeToken uses a dedicated `BaseReasoningParser` to isolate chain-of-thought text from the final response. This is critical for models like DeepSeek-V4 or Qwen-2.5-Coder that emit reasoning inside specific tags.

### Reasoning Dialects
The `ReasoningParser` supports multiple strategies for identifying reasoning blocks:
1.  **Tag-based:** Detects tokens like ``, or special DeepSeek tokens `[python/freetoken/server/reasoning_parser.py:32-41]()`.
2.  **Harmony/Atem-based:** Supports specialized channel protocols for structured reasoning blocks `[python/freetoken/server/reasoning_parser.py:55-66]()`.
3.  **DeepSeek-V4 Convention:** Handles models that inject the opening `<think>` at the prompt, meaning the output starts inside reasoning and only emits the closing marker `[python/freetoken/server/reasoning_parser.py:9-17]()`.

### Implementation
The `BaseReasoningParser` handles both one-shot parsing via `detect_and_parse` `[python/freetoken/server/reasoning_parser.py:128-154]()` and incremental streaming via `parse_streaming_increment` `[python/freetoken/server/reasoning_parser.py:156-170]()`. It includes logic to hold back partial markers to prevent them from leaking into the visible text stream `[python/freetoken/server/reasoning_parser.py:69-80]()`.

Sources: `[python/freetoken/server/reasoning_parser.py:1-170]()`

## Tool-Call Parsing

The `FunctionCallParser` is responsible for extracting structured function calls from the model's raw output stream. It supports a wide variety of model-specific tags defined in `TOOLS_TAG_LIST`, including `<|plugin|>`, `<|tool_call|>`, and `<｜DSML｜function_calls>` `[python/freetoken/server/function_call_parser.py:67-82]()`.

### Parsing Mechanism
*   **Incremental Parsing:** Uses `partial_json_parser` to decode JSON arguments as they are being generated `[python/freetoken/server/function_call_parser.py:117-144]()`.
*   **Loose JSON Handling:** Employs `_parse_loose_json_value` to handle common model hallucinations or non-standard JSON formatting `[python/freetoken/server/function_call_parser.py:154-165]()`.
*   **Recursive Structures:** For models like Gemma, it uses `_split_top_level` and `_parse_gemma_value` to handle nested or custom-delimited tool call formats `[python/freetoken/server/function_call_parser.py:180-209]()`.
*   **Model-Specific Detectors:** The system dispatches to specific logic for detector implementations to handle diverse serialization formats `[python/freetoken/server/function_call_parser.py:1-3735]()`.

Sources: `[python/freetoken/server/function_call_parser.py:67-209]()`

## Code Entity Interaction: Tool Call Flow

This diagram shows the relationship between the raw token stream and the structured tool call entities.

```mermaid
graph TD
    subgraph "Token Stream"
        T1["RawTokensStream"]
    end

    subgraph "Parsing Logic"
        T1 --> P["FunctionCallParser[python/freetoken/server/function_call_parser.py]"]
        P --> PJ["_partial_json_loads[python/freetoken/server/function_call_parser.py:117-144]"]
        P --> GT["TOOLS_TAG_LIST[python/freetoken/server/function_call_parser.py:67-82]"]
    end

    subgraph "Structured Output"
        PJ --> TC["ToolCallItem[python/freetoken/server/function_call_parser.py:85-91]"]
        TC --> TS["ToolCallStart[python/freetoken/server/generation.py:78-90]"]
        TC --> TA["ToolCallArgsDelta[python/freetoken/server/generation.py:91-100]"]
        TC --> TD["ToolCallsDelta[python/freetoken/server/generation.py:101-109]"]
    end
```
Sources: `[python/freetoken/server/function_call_parser.py:67-144]`, `[python/freetoken/server/generation.py:78-109]()`

## Key Functions and Implementation Details

### `generate_events`
This is the core asynchronous generator that coordinates parsing. It consumes `UserReply` updates from the `FrontendManager` and feeds them into both the `ReasoningParser` and `FunctionCallParser`. It ensures that reasoning is stripped from the main content stream and that tool calls are emitted as structured events `[python/freetoken/server/generation.py:1-818]()`.

### `resolve_sampling`
Maps protocol-specific sampling parameters (temperature, top_k, etc.) to the internal `SamplingParams` object. It handles default values from the model checkpoint and clamps `max_tokens` based on the model's context window `[python/freetoken/server/generation.py:160-180]()`.

### `resolve_thinking_mode`
Determines if a request should trigger reasoning based on the request parameters and the model's capabilities, resolving whether to force the parser into reasoning mode `[python/freetoken/tokenizer/tokenize.py:1-1]()`.

Sources: `[python/freetoken/server/generation.py:160-819]`, `[python/freetoken/utils/hf.py:9-15]()`

---

# Page: Telemetry, Stats, and Request Accounting

# Telemetry, Stats, and Request Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/control_cli.py](python/freetoken/control_cli.py)
- [python/freetoken/server/api_server.py](python/freetoken/server/api_server.py)
- [python/freetoken/server/control_api.py](python/freetoken/server/control_api.py)
- [python/freetoken/server/request_ring.py](python/freetoken/server/request_ring.py)
- [python/freetoken/server/stats.py](python/freetoken/server/stats.py)
- [tests/server/test_generation_accounting.py](tests/server/test_generation_accounting.py)

</details>



FreeToken provides a comprehensive telemetry and accounting system designed to monitor server health, track real-time throughput, and maintain a historical log of API interactions. The system is built around three core components: the `RequestRing` for in-memory logging, the `StatsTracker` for sliding-window metrics, and a unified generation accounting layer.

## RequestRing: In-Memory Log Buffer

The `RequestRing` is a bounded, in-memory buffer that stores recent API request metadata. It facilitates the "Logs" view in the FreeToken desktop application and provides the data source for p95 latency and mean TTFT calculations [python/freetoken/server/request_ring.py:1-5]().

### Implementation Details
*   **Data Structure**: Uses a `collections.deque` with a default capacity of 512 records [python/freetoken/server/request_ring.py:30-31]().
*   **Monotonic Cursor**: Maintains an all-time monotonic `_next` cursor that survives record eviction, allowing clients to poll incrementally using a `since` parameter via the `/v1/requests` endpoint [python/freetoken/server/request_ring.py:32-54](), [python/freetoken/server/control_api.py:63-67]().
*   **Metrics Derivation**:
    *   **p95 Latency**: Calculated by sorting the `duration_ms` of all records currently in the buffer and selecting the 95th percentile [python/freetoken/server/request_ring.py:56-61]().
    *   **Mean TTFT**: Calculated specifically from records that include a Time-To-First-Token measurement, ensuring non-streaming or health-check requests (which have `null` TTFT) do not skew the average [python/freetoken/server/request_ring.py:63-69](), [tests/server/test_generation_accounting.py:181-188]().

### RequestRecord Schema
Each entry in the ring is a `RequestRecord` dataclass containing:
*   `ts`: ISO timestamp.
*   `method`/`path`/`status`: HTTP metadata.
*   `duration_ms`: Total request wall-clock time.
*   `ttft_ms`: Time to first token (null for non-streaming).
*   `prompt_tokens`/`completion_tokens`: Token usage.
*   `model`: The specific model ID served.
*   `stream`: Boolean indicating if the request was streaming.
*   `error`: Captured error string if the request failed.

Sources: [python/freetoken/server/request_ring.py:14-26](), [python/freetoken/server/request_ring.py:29-72](), [python/freetoken/server/control_api.py:63-67]()

## StatsTracker: Real-Time Throughput

The `StatsTracker` manages high-frequency runtime metrics. Unlike standard cumulative averages, it utilizes a sliding window to ensure that metrics like Tokens Per Second (TPS) decay to zero when the server is idle [python/freetoken/server/stats.py:1-4]().

### Metric Categories
1.  **Throughput (Sliding Window)**: Tracks `decode_tps` and `prefill_tps` using a 5.0-second window [python/freetoken/server/stats.py:14-15](). Stale samples are evicted from the `_decode` and `_prefill` deques during poll-driven calls to `_rate()` [python/freetoken/server/stats.py:86-95]().
2.  **Resource Utilization (Last-Known-Value)**:
    *   **KV Cache**: `kv_used_pages` vs `kv_total_pages` [python/freetoken/server/stats.py:33-34]().
    *   **Mamba/GDN State**: `mamba_used_slots` vs `mamba_total_slots` [python/freetoken/server/stats.py:35-36]().
    *   **SWA (Sliding Window Attention)**: `swa_used_tokens` vs `swa_total_tokens` [python/freetoken/server/stats.py:37-38]().
    *   **VRAM**: Total GPU memory bytes currently consumed [python/freetoken/server/stats.py:39]().
3.  **Request Accounting**: Tracks `active` (inflight) requests, `completed` counts, and handles `_aborting` states for requests where an abort was dispatched but the scheduler has not yet acknowledged termination [python/freetoken/server/stats.py:22-27]().

### Data Flow: Generation to Stats
The `FrontendManager` owns the `StatsTracker` and feeds it every `UserReply` received from the engine.

| Code Entity | Role |
| :--- | :--- |
| `StatsTracker.observe()` | Primary entry point for updating metrics from engine replies [python/freetoken/server/stats.py:58](). |
| `StatsTracker.on_new_user()` | Increments inflight count when a request is admitted [python/freetoken/server/stats.py:50](). |
| `StatsTracker.on_abort()` | Marks a UID as aborting to track pending scheduler barriers [python/freetoken/server/stats.py:54](). |

Sources: [python/freetoken/server/stats.py:13-101]()

## Request Accounting Middleware

Accounting in FreeToken is performed at the generation layer (within `generation.py`) rather than via standard HTTP middleware. This ensures that streaming requests—where the final token count is unknown until the stream ends—are recorded accurately even if the client disconnects prematurely.

### Logical Flow of Request Recording
The following diagram illustrates how the generation helpers bridge the gap between the Engine's raw `UserReply` messages and the `RequestRing` logs.

**Diagram: Generation Accounting Data Flow**
```mermaid
graph TD
    subgraph "EngineSpace"
        A["UserReply"]
    end

    subgraph "GenerationLayer"
        B["generate_events / generate_full"]
        C["_record_generation"]
    end

    subgraph "TelemetrySpace"
        D["RequestRecord"]
        E["RequestRing"]
    end

    A -- "yielded to" --> B
    B -- "on finally / GenDone" --> C
    C -- "instantiates" --> D
    D -- "record_request" --> E
```
Sources: [python/freetoken/server/request_ring.py:78-80](), [tests/server/test_generation_accounting.py:93-104](), [tests/server/test_generation_accounting.py:124-139](), [python/freetoken/message.py:20]()

### Key Accounting Behaviors
*   **Stream Termination**: If a client disconnects mid-stream, the `finally` block in the generation generator ensures a record is still written to the `RequestRing`. Token counts are 0 if the `GenDone` event was never reached [tests/server/test_generation_accounting.py:124-139]().
*   **Error Handling**: If the engine returns an error in a `UserReply`, the accounting layer records the request with a `500` status and captures the error string [tests/server/test_generation_accounting.py:141-149]().
*   **Source Attribution**: The `source` parameter in generation functions (e.g., `/v1/chat/completions`) is used to label the path in the `RequestRing`. Requests without a source are opted out of recording [tests/server/test_generation_accounting.py:152-157]().

Sources: [tests/server/test_generation_accounting.py:93-180]()

## The /v1/stats Endpoint

The `/v1/stats` endpoint provides a JSON representation of the current server state, combining data from the `StatsTracker` and `RequestRing`.

### Response Structure
The response is constructed by `build_stats` [python/freetoken/server/stats.py:130-156]().

| Field | Source | Description |
| :--- | :--- | :--- |
| `model` | `derive_model_card` | Details on `attn` type (mha/hybrid_linear/hybrid_swa), `moe` status, and `ctx` window [python/freetoken/server/stats.py:104-118](). |
| `throughput` | `StatsTracker` | Real-time `decode_tps` and `prefill_tps` [python/freetoken/server/stats.py:164-167](). |
| `kv` / `swa` / `mamba` | `StatsTracker` | Cache utilization including `page_size` for token calculation [python/freetoken/server/stats.py:140-154](). |
| `requests` | `RequestRing` | Global `p95_ms` and `ttft_mean_ms` [python/freetoken/server/stats.py:168-169](). |

Sources: [python/freetoken/server/stats.py:130-172](), [python/freetoken/server/control_api.py:72-80]()

### Entity Mapping: Stats to Code
This diagram maps the natural language concepts of "System Health" to the specific classes and functions responsible for calculating them.

**Diagram: Stats Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageConcept"
        T1["TokenThroughput"]
        T2["MemoryUsage"]
        T3["LatencyPercentiles"]
    end

    subgraph "CodeEntitySpace"
        C1["StatsTracker_rate"]
        C2["StatsTracker_vram_bytes"]
        C3["RequestRing_p95_ms"]
        C4["derive_model_card"]
        C5["StatsTracker_kv_used_pages"]
    end

    T1 --- C1
    T2 --- C2
    T2 --- C4
    T2 --- C5
    T3 --- C3
```
Sources: [python/freetoken/server/stats.py:86](), [python/freetoken/server/stats.py:39](), [python/freetoken/server/request_ring.py:56](), [python/freetoken/server/stats.py:104](), [python/freetoken/server/stats.py:33]()

---

# Page: Inference Engine

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/engine/config.py](python/freetoken/engine/config.py)
- [python/freetoken/engine/engine.py](python/freetoken/engine/engine.py)
- [python/freetoken/layers/quantization/__init__.py](python/freetoken/layers/quantization/__init__.py)
- [python/freetoken/layers/quantization/configs/__init__.py](python/freetoken/layers/quantization/configs/__init__.py)
- [python/freetoken/llm/llm.py](python/freetoken/llm/llm.py)
- [python/freetoken/models/qwen3_5_moe/weight.py](python/freetoken/models/qwen3_5_moe/weight.py)

</details>



The `Engine` class is the central orchestrator of the FreeToken inference pipeline. It manages the lifecycle of a model, coordinating between the [Mixture-of-Experts (MoE) Subsystem](#5), the [KV Cache System](#4.2), the [Attention Backends](#4.3), and multimodal encoders [python/freetoken/engine/engine.py:1-35](). The engine is responsible for memory reconciliation, CUDA graph management, and providing a unified execution interface.

### Engine Architecture

The engine initializes the hardware environment, loads model weights via configuration specifications, and configures specialized memory pools based on `EngineConfig` [python/freetoken/engine/config.py:21-135](). It bridges high-level request handling with low-level kernel execution.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Engine["class Engine <python/freetoken/engine/engine.py>"]
        Config["class EngineConfig <python/freetoken/engine/config.py>"]
        Graph["class GraphRunner <python/freetoken/engine/graph.py>"]
    end

    subgraph "Natural Language Space"
        KV["KV Cache Pool"]
        MoE["MoE Backend"]
        Attn["Attention Backend"]
        MM["Multimodal Encoders"]
    end

    Engine -->|reconciles| Config
    Engine -->|manages| Graph
    Engine -->|coordinates| KV
    Engine -->|dispatches to| MoE
    Engine -->|configures| Attn
    Engine -->|initializes| MM

    style Engine stroke-width:2px
```
**Sources:** [python/freetoken/engine/engine.py:1-35](), [python/freetoken/engine/config.py:21-135]()

### Engine Configuration and Reconciliation

FreeToken uses `EngineConfig` to drive the setup of all subsystems. During `Engine.__init__`, the engine performs memory reconciliation—calculating the remaining VRAM after model weights are loaded to determine the maximum possible size for KV cache pages and MoE offload buffers [python/freetoken/engine/engine.py:33-75]().

*   **Attention Backend Selection**: The engine automatically resolves the best attention backend (e.g., `dsv4_sparse`, `fa,fi`, `trtllm`, `dsa`, `qsa_sparse`) via `_resolve_auto_attention_backend` based on the model's required attention types and the GPU architecture [python/freetoken/engine/engine.py:121-152]().
*   **Memory Budgeting**: The engine calculates the startup KV budget by measuring free memory before and after model loading, scaling by `memory_ratio` [python/freetoken/engine/engine.py:70-75]().
*   **MoE Cache Sizing**: For offload or hybrid MoE backends, `_require_offload_cache_size` ensures the `moe_cache_size` is sufficient to hold at least one expert per layer [python/freetoken/engine/engine.py:38-49]().
*   **Multimodal Encoders**: `EngineConfig` inspects the model specification and active encoders (`active_encoders`) to determine which vision towers or multi-modal modules must be loaded [python/freetoken/engine/config.py:113-125]().

**Sources:** [python/freetoken/engine/engine.py:33-152](), [python/freetoken/engine/config.py:113-125]()

### CUDA Graph Capture and Replay

To minimize CPU overhead during the decode phase, the `Engine` utilizes the `GraphRunner` class to capture and replay CUDA graphs [python/freetoken/engine/graph.py:20-80]().

*   **Capture**: The engine performs warmup passes with fixed batch sizes to record sequences of kernel launches [python/freetoken/engine/graph.py:20-80]().
*   **Replay**: During inference, matching batch sizes bypass Python-to-CUDA dispatch overhead by replaying the compiled graph.
*   **Metadata Preparation**: The engine maps `AttnMetadata` (page tables, sequence lengths) directly into the graph memory surface for dynamic updates during replay. The page table column width is aligned using `_page_table_width` to ensure safety across wide block formats [python/freetoken/engine/engine.py:77-83]().

**Sources:** [python/freetoken/engine/graph.py:20-80](), [python/freetoken/engine/engine.py:77-83]()

### Execution Flow and Subsystem Coordination

The engine coordinates several specialized subsystems. For detailed technical implementations, refer to the dedicated child pages below:

*   **Scheduler and Request Lifecycle**: Manages prefill/decode phases, overlap scheduling with dual CUDA streams, chunked prefill, and multimodal encoder scheduling. For details, see [Scheduler and Request Lifecycle](#4.1).
*   **KV Cache System**: Manages paged MHA, DSV4 paged, hybrid SWA, QSA compressed blocks, radix prefix caching, and linear state pools for Mamba/GDN/KDA. For details, see [KV Cache System](#4.2).
*   **Attention Backends**: Pluggable attention backends including FlashAttention, FlashInfer, TRT-LLM, sparse variants, and linear/KDA execution. For details, see [Attention Backends](#4.3).

```mermaid
graph TD
    subgraph "Code Entity Space"
        EngineRun["Engine.step() <python/freetoken/engine/engine.py>"]
        Sched["Scheduler <python/freetoken/scheduler/scheduler.py>"]
        KVPool["KV Pool <python/freetoken/kvcache/>"]
        Attn["Attention Backend <python/freetoken/attention/>"]
        MoE["MoE Backend <python/freetoken/moe/>"]
    end

    Sched -->|provides Batch| EngineRun
    EngineRun -->|queries metadata| KVPool
    EngineRun -->|invokes forward| Attn
    EngineRun -->|routes experts| MoE

    style EngineRun stroke-width:2px
```
**Sources:** [python/freetoken/engine/engine.py:1-50](), [python/freetoken/llm/llm.py:30-40]()

### Key Entities in Code

*   `Engine`: Main orchestrator defined in `python/freetoken/engine/engine.py`.
*   `EngineConfig`: Configuration data class defined in `python/freetoken/engine/config.py`.
*   `GraphRunner`: CUDA graph execution manager in `python/freetoken/engine/graph.py`.
*   `Sampler`: Sampling logic in `python/freetoken/engine/sample.py`.
*   `OffloadMoeCache`: Expert weight cache manager in `python/freetoken/moe/offload_cache.py`.

**Sources:** [python/freetoken/engine/engine.py:1-35](), [python/freetoken/engine/config.py:21-30](), [python/freetoken/engine/graph.py:20-30](), [python/freetoken/moe/offload_cache.py:20-25]()

---

# Page: Scheduler and Request Lifecycle

# Scheduler and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/core.py](python/freetoken/core.py)
- [python/freetoken/kvcache/hybrid_swa_pool.py](python/freetoken/kvcache/hybrid_swa_pool.py)
- [python/freetoken/models/config.py](python/freetoken/models/config.py)
- [python/freetoken/models/gemma4/config.py](python/freetoken/models/gemma4/config.py)
- [python/freetoken/models/gemma4/model.py](python/freetoken/models/gemma4/model.py)
- [python/freetoken/scheduler/cache.py](python/freetoken/scheduler/cache.py)
- [python/freetoken/scheduler/config.py](python/freetoken/scheduler/config.py)
- [python/freetoken/scheduler/mm.py](python/freetoken/scheduler/mm.py)
- [python/freetoken/scheduler/prefill.py](python/freetoken/scheduler/prefill.py)
- [python/freetoken/scheduler/scheduler.py](python/freetoken/scheduler/scheduler.py)
- [python/freetoken/scheduler/utils.py](python/freetoken/scheduler/utils.py)
- [python/freetoken/server/function_call_parser.py](python/freetoken/server/function_call_parser.py)
- [python/freetoken/utils/__init__.py](python/freetoken/utils/__init__.py)
- [tests/scheduler/test_abort_inflight_prefill.py](tests/scheduler/test_abort_inflight_prefill.py)
- [tests/scheduler/test_scheduler_chunked_prefill.py](tests/scheduler/test_scheduler_chunked_prefill.py)

</details>



The `Scheduler` is the central orchestration component of the FreeToken inference engine. It manages the lifecycle of inference requests, coordinates memory allocation via the `CacheManager`, handles request state transitions in the `TableManager`, and implements overlap scheduling to maximize hardware utilization.

## 1. Architectural Overview

The `Scheduler` (`python/freetoken/scheduler/scheduler.py`) operates by dispatching work to the `Engine` and managing the metadata required for both prefill and decode phases. It utilizes a dual-stream approach where metadata processing on the CPU/GPU overlaps with the actual model computation on the `Engine` stream.

### Key Components
*   `TableManager`: Manages the `page_table` and mapping between request IDs and physical memory indices `[python/freetoken/scheduler/table.py:11-13]()`.
*   `CacheManager`: Orchestrates KV cache allocation, prefix matching, and eviction policies for various cache types (Radix, Hybrid, SWA) `[python/freetoken/scheduler/cache.py:32-34]()`.
*   `PrefillManager`: Handles the initial prompt processing phase, including chunked prefill for long sequences `[python/freetoken/scheduler/prefill.py:20-22]()`.
*   `DecodeManager`: Manages requests currently in the token-generation phase `[python/freetoken/scheduler/decode.py:12-14]()`.

### Scheduler Entity Mapping
The following diagram bridges natural language scheduler concepts to their exact class implementations and file locations.

**Diagram: Scheduler Entity Mapping**
```mermaid
graph TD
    Scheduler["Scheduler (scheduler.py)"] --> PM["PrefillManager (prefill.py)"]
    Scheduler --> DM["DecodeManager (decode.py)"]
    Scheduler --> CM["CacheManager (cache.py)"]
    Scheduler --> TM["TableManager (table.py)"]
    CM --> PT["page_table (torch.Tensor)"]
    CM --> LSP["LinearStatePool (linear_state_pool.py)"]
    CM --> KVP["BaseKVCachePool (base.py)"]
    TM --> PT
```
Sources: `[python/freetoken/scheduler/scheduler.py:76-93]()`, `[python/freetoken/scheduler/cache.py:32-63]()`, `[python/freetoken/scheduler/table.py:11-30]()`

---

## 2. Request Lifecycle and State Transitions

A request (`Req`) progresses through several stages, managed by different sub-managers.

1.  **Admission**: New `UserMsg` requests are received via ZMQ and converted into `PendingReq` objects `[python/freetoken/scheduler/io.py:108-112]()`.
2.  **Prefill Phase**: The `PrefillManager` matches the request against the `PrefixCache`. If a partial match is found, only the remaining tokens are processed `[python/freetoken/scheduler/cache.py:93-109]()`.
3.  **Chunking**: If a prompt exceeds the `prefill_budget`, it is split into `ChunkedReq` segments `[python/freetoken/scheduler/prefill.py:125-148]()`. The `prefill_budget` is floored by the cache manager's cap (e.g., for DSV4) to prevent OOM `[python/freetoken/scheduler/scheduler.py:131-134]()`.
4.  **Decoding Phase**: Once prefill completes, the request moves to the `DecodeManager.running_reqs` set `[python/freetoken/scheduler/decode.py:14-16]()`.
5.  **Termination**: A request finishes if it generates an EOS token, reaches `max_tokens`, or is explicitly aborted `[python/freetoken/scheduler/scheduler.py:96-105]()`.

**Diagram: Request State Flow**
```mermaid
stateDiagram-v2
    [*] --> PendingReq: UserMsgReceived
    PendingReq --> ChunkedReq: ifPromptOverBudget
    ChunkedReq --> ChunkedReq: _add_one_reqContinuation
    ChunkedReq --> Req: FinalChunkDone
    PendingReq --> Req: PrefillStart
    Req --> Running: MoveToDecodeManager
    Running --> Running: GenerateToken
    Running --> Finished: EOSOrMaxTokens
    Running --> Aborted: AbortBackendMsg
    Finished --> [*]: _free_req_resources()
```
Sources: `[python/freetoken/scheduler/prefill.py:125-150]()`, `[python/freetoken/scheduler/decode.py:39]`, `[python/freetoken/scheduler/scheduler.py:540-560]()`

---

## 3. Overlap Scheduling Implementation

FreeToken implements "Overlap Scheduling" in the scheduler loop `[python/freetoken/scheduler/scheduler.py:440-445]()`. This mechanism allows the scheduler to prepare the *next* batch of work while the *current* batch is still executing on the GPU.

### Dual Stream Execution
The `Scheduler` maintains its own CUDA stream (`self.stream`) separate from the `Engine` stream (`self.engine.stream`) `[python/freetoken/scheduler/scheduler.py:69-71]()`.

*   **Step N**: Scheduler prepares `Batch N+1` (metadata, page allocation) on `self.stream`.
*   **Step N**: Engine executes `Batch N` kernels on `self.engine.stream`.
*   **Synchronization**: The scheduler uses `_process_last_data` to synchronize with the completion of the previous batch before finalizing the new results `[python/freetoken/scheduler/scheduler.py:535-540]()`.

### Abort Handling in Overlap Mode
Handling `AbortBackendMsg` is complex during overlap because a request's resources cannot be freed while a kernel is still reading its KV cache.
*   If a request is in `self._last_data` (in-flight), the scheduler marks it as `req.aborted = True` and defers resource cleanup `[tests/scheduler/test_abort_inflight_prefill.py:9-12]`.
*   A `table_idx != -1` sentinel is maintained until the drain point `[tests/scheduler/test_abort_inflight_prefill.py:12-13]`.
*   The cleanup is performed only after `copy_done.synchronize()` in the next iteration `[tests/scheduler/test_abort_inflight_prefill.py:121-126]`.

Sources: `[python/freetoken/scheduler/scheduler.py:69-71]()`, `[python/freetoken/scheduler/scheduler.py:460-480]()`, `[tests/scheduler/test_abort_inflight_prefill.py:1-16]()`

---

## 4. Cache Management and Runtime Rebuilding

The `CacheManager` abstracts the complexities of different model architectures, including Mamba-hybrid (GDN) and Sliding Window Attention (SWA).

### Cache Types and Multi-Currency
The system manages three "currencies" for admission:
1.  **KV Pages**: Managed via `TableManager` and `free_slots` `[python/freetoken/scheduler/cache.py:38]()`.
2.  **GDN State Slots**: (Hybrid models) Reserve live and ping-pong slots from `LinearStatePool` `[python/freetoken/scheduler/prefill.py:69-76]()`.
3.  **SWA Slots**: (SWA models) Refuse admission unless the `swa_pool` can seat the first chunk `[python/freetoken/scheduler/prefill.py:78-90]()`.

| Type | Description | Class Reference |
| :--- | :--- | :--- |
| `radix` | Standard LRU prefix cache for MHA/MLA models. | `create_prefix_cache` `[python/freetoken/scheduler/cache.py:91]()` |
| `hybrid_radix` | Supports GDN state snapshots for Mamba-hybrid models. | `HybridRadixCache` `[python/freetoken/scheduler/cache.py:85-87]()` |
| `swa_radix` | Manages global-paged sliding window attention. | `SWARadixCache` `[python/freetoken/scheduler/cache.py:88-90]()` |

### Runtime Rebuilding
The `rebuild_cache` function allows the engine to resize pools (KV, MoE, Mamba, or SWA) without a full restart `[python/freetoken/scheduler/scheduler.py:150-157]()`.
*   **Requirement**: The scheduler must be idle (no pending prefills or running decodes) `[python/freetoken/scheduler/scheduler.py:161-162]()`.
*   **Process**: It flushes the prefix cache, updates pool sizes, and re-captures CUDA graphs to reflect the new memory layout `[python/freetoken/scheduler/scheduler.py:163-180]()`.

Sources: `[python/freetoken/scheduler/cache.py:33-58]()`, `[python/freetoken/scheduler/scheduler.py:150-165]()`, `[python/freetoken/scheduler/prefill.py:69-90]()`

---

## 5. Prefill and Decode Management

### PrefillManager
The `PrefillManager` handles request admission and chunking.
*   **Budgeting**: It respects `max_extend_tokens` and model-specific constraints like the SWA window size `[python/freetoken/scheduler/prefill.py:126-130]()`.
*   **Prefix Matching**: Before allocating new pages, it calls `cache_manager.match_req` to reuse existing KV tensors `[python/freetoken/scheduler/prefill.py:56-60]()`.
*   **Alignment**: For hybrid models, non-final chunks end on page-aligned boundaries to preserve reuse points `[python/freetoken/scheduler/cache.py:70-74]()`.

### DecodeManager
The `DecodeManager` handles the high-concurrency phase of generation.
*   **Step Logic**: Every `forward` call in the decode phase processes exactly one new token for every request in the batch `[python/freetoken/scheduler/decode.py:39]()`.
*   **Metadata**: It generates `token_mapping` and `rev_index` tensors used by attention kernels to locate KV pages in the global pool `[python/freetoken/scheduler/decode.py:39]()`.

Sources: `[python/freetoken/scheduler/prefill.py:20-40]()`, `[python/freetoken/scheduler/decode.py:12-30]()`, `[python/freetoken/scheduler/cache.py:93-109]()`

---

# Page: KV Cache System

# KV Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/attention/__init__.py](python/freetoken/attention/__init__.py)
- [python/freetoken/kvcache/__init__.py](python/freetoken/kvcache/__init__.py)
- [python/freetoken/moe/fused_nvfp4.py](python/freetoken/moe/fused_nvfp4.py)
- [tests/engine/test_attention_backend_matrix.py](tests/engine/test_attention_backend_matrix.py)
- [tests/kvcache/test_qsa_pool.py](tests/kvcache/test_qsa_pool.py)
- [tests/scheduler/test_hybrid_cache_manager.py](tests/scheduler/test_hybrid_cache_manager.py)

</details>



The KV Cache system in FreeToken is a multi-tier, pluggable storage architecture designed to handle diverse attention mechanisms, including Multi-Head Attention (MHA), DeepSeek-V4 (DSV4) sparse attention, Multi-Head Latent Attention (MLA), QSA compressed-block attention, and recurrent linear attention states (GDN/Mamba/KDA). It manages memory allocation, physical-to-logical mapping, and runtime pool resizing to maximize VRAM utilization while supporting complex features like Radix Prefix Caching and Sliding Window Attention (SWA).

### System Architecture Overview

The system is centered around the `BaseKVCachePool` interface [python/freetoken/kvcache/base.py:38-42](), which provides a unified abstraction for the engine to interact with different hardware-optimized storage layouts. The `resolve_pool_class` function resolves the appropriate pool class based on the model's `AttnType` and `KVCacheGroupSpec` [python/freetoken/kvcache/__init__.py:27-76]().

#### Entity Mapping: Logical to Code Space

The following diagram maps high-level KV cache concepts to their specific class implementations and file locations within the codebase.

**KV Cache Entity Mapping**
```mermaid
graph TD
    subgraph "Logical Layer"
        KV_Cache_Pool["KV Cache Pool"]
        Recurrent_State["Recurrent State"]
        Prefix_Cache["Prefix Cache"]
    end

    subgraph "Code Entity Space"
        A1["MHAKVCache"]
        A2["DSV4PagedKVCache"]
        A3["HybridSWAKVCache"]
        A4["QSAKVCache"]
        A5["MLAKVCache / DSAKVCache"]
        
        B1["LinearStatePool"]
        
        C1["CacheManager"]
        C2["TableManager"]
    end

    KV_Cache_Pool --> A1 & A2 & A3 & A4 & A5
    Recurrent_State --> B1
    Prefix_Cache --> C1 & C2

    style A1 stroke-dasharray: 5 5
    style A2 stroke-dasharray: 5 5
    style A3 stroke-dasharray: 5 5
    style A4 stroke-dasharray: 5 5
    style A5 stroke-dasharray: 5 5
```
Sources: [python/freetoken/kvcache/__init__.py:27-76](), [python/freetoken/kvcache/base.py:38-42](), [python/freetoken/kvcache/linear_state_pool.py:34-45]()

---

### KV Cache Pool Families

FreeToken implements specialized pools for different architectural requirements through a centralized factory dispatcher `create_kv_pool` and `create_kvcache_pool` [python/freetoken/kvcache/__init__.py:79-183]().

| Pool Class | Supported Models | Key Features |
| :--- | :--- | :--- |
| `MHAKVCache` | Llama, Mistral, Qwen2 | Standard paged GQA/MHA storage [python/freetoken/kvcache/mha_pool.py:11-20](). |
| `DSV4PagedKVCache` | DeepSeek-V4 | Managed window tier + index/state shadows for sparse attention [python/freetoken/kvcache/dsv4_paged_pool.py:23-35](). |
| `HybridSWAKVCache` | Models with SWA | Dual "full" and "swa" groups with global-paged SWA allocation [python/freetoken/kvcache/hybrid_swa_pool.py:28-56](). |
| `QSAKVCache` | Qwen3.8-Flash-Next | MHA pages + compressed index slab + per-request pending ring [python/freetoken/kvcache/qsa_pool.py:36-44](). |
| `MLAKVCache` | DeepSeek-V2/V3 | Latent KV pool where V aliases K to save memory [python/freetoken/kvcache/dsa_pool.py:15-30](). |
| `DSAKVCache` | GLM-5.2 | Latent KV + index-key slab for Decoupled Sparse Attention [python/freetoken/kvcache/dsa_pool.py:101-115](). |

#### QSA Compressed-Block Pool
For Qwen3.8-Flash-Next, the `QSAKVCache` manages compressed index keys. Instead of one key per token, it stores one row per `index_ratio` tokens [python/freetoken/kvcache/qsa_pool.py:3-9]().
- **Pending Ring**: A `pending_ring` buffer stores the last few pre-RoPE index keys for each request, allowing groups straddling forwards to be completed [python/freetoken/kvcache/qsa_pool.py:11-14]().
- **Scratch Space**: A `cmp_scratch_base` provides one row per request slot as a write target for groups that do not close in the current forward [python/freetoken/kvcache/qsa_pool.py:15-17]().

Sources: [python/freetoken/kvcache/qsa_pool.py:3-44](), [tests/kvcache/test_qsa_pool.py:88-114]()

#### Hybrid SWA Pool Implementation
The `HybridSWAKVCache` manages two distinct storage groups. The "full" group uses standard paging, while the "swa" group uses a global-paged mapping where each full slot maps to a sliding window slot.
- **Translation**: `translate_loc_from_full_to_swa` uses a dense `full_to_swa_index_mapping` tensor to resolve SWA physical locations [python/freetoken/kvcache/hybrid_swa_pool.py:132-136]().

Sources: [python/freetoken/kvcache/hybrid_swa_pool.py:28-136]()

---

### Linear State Pool (Mamba/GDN/KDA)

For hybrid models like Qwen3.8-Flash-Next or Muse-Glimmer, the `LinearStatePool` manages per-request recurrent states (conv + SSM) [python/freetoken/kvcache/linear_state_pool.py:34-45]().
- **Allocation**: Unlike the paged KV cache, the state pool uses fixed slots indexed by `Req.table_idx`. It includes a `padding_slot` (slot 0) as a sink [python/freetoken/kvcache/linear_state_pool.py:91-96]().
- **Slot States**: Models can declare extra per-request tensors (e.g., `ple_conv` for Per-Layer Embeddings) via `SlotStateSpec`, which are managed alongside the GDN states [python/freetoken/kvcache/linear_state_pool.py:41-45]().
- **COW and Snapshots**: Supports `copy_from` for Radix tree snapshots, ensuring state is preserved during prefix sharing [python/freetoken/kvcache/linear_state_pool.py:192-200]().

Sources: [python/freetoken/kvcache/linear_state_pool.py:34-200](), [tests/scheduler/test_hybrid_cache_manager.py:31-64]()

---

### Cache Rebuild Mechanism

The `rebuild` mechanism allows the engine to resize pools at runtime without dropping the server process.

**KV Rebuild and Budget Validation**
```mermaid
sequenceDiagram
    participant E as Engine
    participant P as KVCachePool
    participant L as LinearStatePool

    E->>P: validate_rebuild(targets)
    Note over P: "inspects kv_cost signature"
    P-->>E: "OK / CacheRebuildRejected"
    
    E->>P: rebuild_from_config(num_pages)
    P->>P: _kv_buffer = None
    P->>P: torch.cuda.empty_cache()
    P->>P: _alloc_index_tiers(num_pages)
    
    E->>L: rebuild(num_slots)
    Note over L: "Preserves object identity"
```
Sources: [python/freetoken/kvcache/base.py:86-101](), [python/freetoken/kvcache/qsa_pool.py:132-148](), [python/freetoken/kvcache/linear_state_pool.py:140-155]()

#### Memory Budgeting
- **kv_cost**: Each pool family implements `kv_cost` to provide `(cache_per_page, fixed_cache_size, ...)` [python/freetoken/kvcache/base.py:54-62]().
- **Validation**: `validate_rebuild` performs a budget fit-check BEFORE any destructive free [python/freetoken/kvcache/base.py:86-93]().
- **Safety**: Pools typically zero-initialize new slabs (`_zero_kv_slabs`) to prevent model poisoning from recycled VRAM bit patterns [python/freetoken/kvcache/qsa_pool.py:105-109]().

Sources: [python/freetoken/kvcache/base.py:54-101](), [python/freetoken/kvcache/qsa_pool.py:132-158](), [python/freetoken/kvcache/linear_state_pool.py:140-170]()

---

# Page: Attention Backends

# Attention Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/attention/base.py](python/freetoken/attention/base.py)
- [python/freetoken/attention/dsa.py](python/freetoken/attention/dsa.py)
- [python/freetoken/attention/dsa_indexer_kpool.py](python/freetoken/attention/dsa_indexer_kpool.py)
- [python/freetoken/attention/m3_sparse.py](python/freetoken/attention/m3_sparse.py)
- [python/freetoken/attention/qsa_sparse.py](python/freetoken/attention/qsa_sparse.py)
- [python/freetoken/attention/triton.py](python/freetoken/attention/triton.py)
- [python/freetoken/kernel/fla/__init__.py](python/freetoken/kernel/fla/__init__.py)
- [python/freetoken/kernel/fla/fused_recurrent.py](python/freetoken/kernel/fla/fused_recurrent.py)
- [python/freetoken/kernel/fla/kda.py](python/freetoken/kernel/fla/kda.py)
- [python/freetoken/kernel/fla/kda_chunk_delta_h.py](python/freetoken/kernel/fla/kda_chunk_delta_h.py)
- [python/freetoken/kernel/triton/attention.py](python/freetoken/kernel/triton/attention.py)
- [python/freetoken/kvcache/qsa_pool.py](python/freetoken/kvcache/qsa_pool.py)
- [python/freetoken/layers/__init__.py](python/freetoken/layers/__init__.py)
- [python/freetoken/layers/norm.py](python/freetoken/layers/norm.py)
- [python/freetoken/mm/processors/gemma4.py](python/freetoken/mm/processors/gemma4.py)
- [python/freetoken/mm/processors/minimax_m3.py](python/freetoken/mm/processors/minimax_m3.py)
- [python/freetoken/models/minimax_m3/__init__.py](python/freetoken/models/minimax_m3/__init__.py)
- [python/freetoken/models/minimax_m3/config.py](python/freetoken/models/minimax_m3/config.py)
- [python/freetoken/models/minimax_m3/model.py](python/freetoken/models/minimax_m3/model.py)
- [python/freetoken/models/minimax_m3/vision.py](python/freetoken/models/minimax_m3/vision.py)
- [python/freetoken/models/minimax_m3/weight.py](python/freetoken/models/minimax_m3/weight.py)
- [python/freetoken/models/qwen4_exp/attention.py](python/freetoken/models/qwen4_exp/attention.py)
- [tests/models/qwen4_exp/test_qsa_backend.py](tests/models/qwen4_exp/test_qsa_backend.py)
- [tests/models/test_minimax_m3.py](tests/models/test_minimax_m3.py)

</details>



The FreeToken engine employs a pluggable attention backend system designed to decouple high-level model logic from hardware-specific kernel implementations. This architecture allows the engine to select optimal kernels based on the model's attention taxonomy (e.g., MHA, MLA, Sliding Window, Block-Sparse, Recurrent Linear) and the underlying hardware capabilities (e.g., NVIDIA H100 vs. B200).

## Backend Architecture and Registry

Attention backends are defined as implementations of the `BaseAttnBackend` abstract base class [python/freetoken/attention/base.py:54-71](). Each backend is registered in the engine's backend registry with a `BackendInfo` metadata object that declares its capabilities, including supported attention types, required software packages, and hardware constraints [python/freetoken/attention/__init__.py:20-42]().

### Core Taxonomy (`AttnType`)

The system classifies attention mechanisms into several types, which dictate the KV cache pool and backend compatibility:

| Type | Description | Target KV Pool |
| :--- | :--- | :--- |
| `FULL` | Standard uniform causal MHA/GQA | `MHAKVCache` |
| `SWA` | Sliding-Window Attention hybrid | `HybridSWAKVCache` |
| `MLA` | Latent KV (DeepSeek-V2/V3) | `MLAKVCache` |
| `DSA` | MLA + Sparse Indexer | `DSAKVCache` |
| `DSV4` | DeepSeek-V4 Sparse | `DSV4PagedKVCache` |
| `QSA` | Compressed-Block Sparse (Qwen3.8-Flash-Next) | `QSAKVCache` |
| `BSA` | Block-Sparse GQA (MiniMax-M3) | `BSAKVCache` |
| `LINEAR` | Recurrent State (Mamba/GDN/KDA) | `LinearStatePool` |

Sources: [python/freetoken/attention/base.py:13-36]()

### The Attention Backend Registry

The following diagram illustrates the relationship between natural language architectural concepts and their corresponding code entities in the attention backend registry.

**Backend Registry Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        FA["FlashAttention(FA3/FA4)"]
        FI["FlashInfer"]
        TRT["TRT-LLM"]
        TRITON["Triton_Fallback"]
        QSA["QSA_Sparse_Attention"]
        M3S["M3_Block_Sparse_Attention"]
    end

    subgraph "Code_Entity_Space"
        REG["SUPPORTED_ATTENTION_BACKENDS"]
        
        REG -- "fa" --> FAB["FlashAttentionBackend"]
        REG -- "fi" --> FIB["FlashInferBackend"]
        REG -- "trtllm" --> TRTB["TensorRTLLMBackend"]
        REG -- "triton" --> TRIB["TritonAttentionBackend"]
        REG -- "qsa_sparse" --> QSAB["QSASparseAttnBackend"]
        REG -- "m3_sparse" --> M3B["M3SparseAttnBackend"]
        
        FAB -.-> FA_FUNC["_fa_sgl_impl"]
        QSAB -.-> QSA_TRITON["qsa_sparse_paged_attention"]
        M3B -.-> M3_TRITON["M3SparseAttnBackend.forward"]
    end
```
Sources: [python/freetoken/attention/__init__.py:20-143](), [python/freetoken/attention/fa.py:36-52](), [python/freetoken/attention/qsa_sparse.py:97-137](), [python/freetoken/attention/m3_sparse.py:150-165]()

## Auto-Selection, Hybrid Backends, and Page Size Coercion

The engine resolves the `--attention-backend` flag during configuration. If set to `auto`, the engine traverses a capability tree to pick the best available backend for the model's `AttnType` [python/freetoken/attention/__init__.py:150-163]().

*   **Hybrid Backends:** The system supports split backends for prefill and decode via the `HybridBackend` wrapper, which dispatches forward passes based on the `batch.is_prefill` flag [python/freetoken/attention/base.py:91-127]().
*   **Page Size Coercion:** Certain backends enforce strict KV page sizes. For example, `m3_sparse` pins `page_size=128` to align with its sparse block geometry [python/freetoken/attention/m3_sparse.py:16-18](), while `qsa_sparse` requires `page_size=64` to prevent group boundary straddling [python/freetoken/attention/__init__.py:137-138]().

Sources: [python/freetoken/attention/__init__.py:166-181](), [python/freetoken/attention/base.py:91-127]()

## Metadata and Data Flow

Every attention forward pass requires backend-specific metadata (such as cumulative sequence lengths, page tables, or index tensors). This is initialized via `prepare_metadata` and attached to the `Batch` object.

**Attention Forward Data Flow**
```mermaid
sequenceDiagram
    participant S as Scheduler
    participant B as Batch
    participant BE as BaseAttnBackend
    participant K as KVCache

    S->>BE: prepare_metadata(batch)
    Note over BE: Computes cu_seqlens, page_table, scatter plans
    BE->>B: batch.attn_metadata = MetadataObj
    
    S->>BE: forward(q, k, v, layer_id, batch)
    BE->>K: store_kv(k, v, batch.out_loc, layer_id)
    BE->>BE: Extract MetadataObj from batch
    BE->>BE: Launch Kernel (FA/FI/Triton/QSA/M3)
    BE-->>S: return output_tensor
```
Sources: [python/freetoken/attention/fa.py:54-81](), [python/freetoken/attention/qsa_sparse.py:73-91](), [python/freetoken/attention/base.py:54-64]()

## CUDA Graph Capture and Replay

To minimize CPU dispatch overhead during the decode phase, attention backends support CUDA graph capture and replay. This lifecycle is managed across four primary functions:

1.  **Initialization (`init_capture_graph`):** Allocates static scratch buffers for maximum batch size and sequence length configurations [python/freetoken/attention/base.py:70]().
2.  **Capture Preparation (`prepare_for_capture`):** Populates capture scratch data structures (`BaseCaptureData`) [python/freetoken/attention/base.py:73]().
3.  **Replay Preparation (`prepare_for_replay`):** Copies dynamic batch metadata (e.g., active page tables, sequence lengths) into pre-allocated static tensors prior to graph replay [python/freetoken/attention/base.py:76]().
4.  **Reset (`reset_capture`):** Clears graph scratch pointers when runtime cache rebuilding or dynamic resizing occurs [python/freetoken/attention/base.py:78-89]().

Sources: [python/freetoken/attention/base.py:70-89](), [python/freetoken/attention/triton.py:16-60]()

## Pluggable Backend Implementations

*   **FlashAttention (`fa`):** Uses `sgl-kernel` bindings for optimized prefill and decode execution, supporting FlashAttention-3 on NVIDIA Hopper (`sm90`) and FlashAttention-4 on newer architectures [python/freetoken/attention/fa.py:36-52]().
*   **FlashInfer (`fi`):** Leverages FlashInfer batch decode and prefill kernels with paged KV cache support.
*   **TensorRT-LLM (`trtllm`):** Integrates TRT-LLM custom attention plugins for high-throughput serving on supported hardware profiles, subject to page size constraints (16/32/64 tokens).
*   **M3 Block-Sparse (`m3_sparse`):** Implements MiniMax-M3 Block-Sparse GQA (`AttnType.BSA`). Dense leading layers are delegated to an inner `FULL` backend via `_pick_inner_backend()`, while sparse layers execute `bsa_forward()` with dynamic 128-token block scoring and top-k block selection [python/freetoken/attention/m3_sparse.py:1-125]().
*   **QSA Compressed-Sparse (`qsa_sparse`):** Serves Qwen3.8-Flash-Next (`AttnType.QSA`), managing compressed index-key slabs and per-request pending groups via specialized Triton kernels [python/freetoken/attention/qsa_sparse.py:1-30]().
*   **DSA Sparse (`dsa`):** Handles MLA latent KV caches combined with a sparse indexer (`kpool` indexer) for selective token retrieval.
*   **DSV4 Sparse (`dsv4`):** Implements DeepSeek-V4 paged sliding window and compressed sparse attention.
*   **Linear / KDA (`linear`):** Recurrent state layers (Mamba, GDN, KDA) bypass traditional attention backends entirely, dispatching directly to FLA recurrent kernels using `FLAMetadata` and `LinearStatePool` [python/freetoken/attention/base.py:33-36]().
*   **Triton Fallback (`triton`):** General-purpose Triton attention implementation used when hardware-specific compiled backends are unavailable or bypassed [python/freetoken/attention/triton.py:82-98]().

Sources: [python/freetoken/attention/fa.py:36-52](), [python/freetoken/attention/m3_sparse.py:1-125](), [python/freetoken/attention/qsa_sparse.py:1-30](), [python/freetoken/attention/base.py:13-36](), [python/freetoken/attention/triton.py:82-98]()

---

# Page: Mixture-of-Experts (MoE) Subsystem

# Mixture-of-Experts (MoE) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [python/freetoken/kernel/backend.py](python/freetoken/kernel/backend.py)
- [python/freetoken/layers/moe.py](python/freetoken/layers/moe.py)
- [python/freetoken/models/glm4_moe/moe.py](python/freetoken/models/glm4_moe/moe.py)
- [python/freetoken/models/glm5_next/moe.py](python/freetoken/models/glm5_next/moe.py)
- [python/freetoken/models/glm_moe_dsa/moe.py](python/freetoken/models/glm_moe_dsa/moe.py)
- [python/freetoken/models/minimax_m3/moe.py](python/freetoken/models/minimax_m3/moe.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/moe/fused.py](python/freetoken/moe/fused.py)
- [tests/moe/test_fused_moe.py](tests/moe/test_fused_moe.py)

</details>



The Mixture-of-Experts (MoE) subsystem manages the lifecycle, routing layers, and execution strategies for sparse expert models. It supports various hardware residency configurations and quantization formats (such as FP8, NVFP4, and MXFP4), abstracting execution complexity behind unified operator interfaces [docs/models.md:37-50]().

---

## Execution Strategies and Routing Layers

FreeToken provides multiple MoE execution strategies configurable via `--moe-strategy` (with `--moe-backend` accepted as an alias) [docs/models.md:37-50]():

| Strategy | Description | Code Reference |
| :--- | :--- | :--- |
| `fused` | All expert weights are fully resident in GPU VRAM, utilizing optimized Triton grouped GEMM kernels. | [python/freetoken/moe/fused.py:192-381]() |
| `offload` | Expert weights reside in pinned host RAM, managed via a GPU-resident LRU cache (`OffloadMoeCache`) with PCIe streaming on cache misses. | [docs/models.md:41-43]() |
| `cpu` | Expert computations for cache misses are offloaded entirely to a multi-threaded host CPU executor. | [docs/models.md:44]() |
| `hybrid` | A bandwidth-adaptive backend that overlaps PCIe weight transfers to the GPU with simultaneous CPU compute for a calculated fraction of experts. | [docs/models.md:45-46]() |
| `auto` | Automatically resolves to `fused` for dense architectures and `offload` (upgraded to `hybrid` when a benchmark profile recommends it) for sparse MoE models. | [docs/models.md:47-50]() |

Routing is handled by model-specific blocks—such as `Glm5NextSparseBlock` [python/freetoken/models/glm5_next/moe.py:29-50]() and `MiniMaxM3SparseMoeBlock` [python/freetoken/models/minimax_m3/moe.py:31-62]()—which compute top-$k$ routing scores, biases, and group-limited selections before dispatching tokens to `MoELayer` or `OffloadMoELayer` [python/freetoken/layers/moe.py:29-185]().

### System Entity Map: MoE Execution Strategies

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLStrategy["MoE Execution Strategy"]
        NLRouter["Router and Top-K Selection"]
        NLExecution["Expert GEMM Computation"]
    end

    subgraph "Code Entity Space"
        EngineConfig["EngineConfig (--moe-strategy) (python/freetoken/engine/engine.py:16)"]
        TopKRouter["fused_topk (python/freetoken/moe/fused.py:33-45)"]
        ResidentLayer["MoELayer (python/freetoken/layers/moe.py:29-146)"]
        OffloadLayer["OffloadMoELayer (python/freetoken/layers/moe.py:148-185)"]
        FusedImpl["fused_experts_impl (python/freetoken/moe/fused.py:192-382)"]
    end

    NLStrategy --> EngineConfig
    NLRouter --> TopKRouter
    NLExecution --> ResidentLayer
    NLExecution --> OffloadLayer
    EngineConfig -- "dispatches" --> ResidentLayer
    EngineConfig -- "dispatches" --> OffloadLayer
    TopKRouter -- "routes" --> ResidentLayer
    ResidentLayer -- "executes" --> FusedImpl
```
**Sources:** [docs/models.md:37-50](), [python/freetoken/layers/moe.py:29-185](), [python/freetoken/moe/fused.py:33-45]()

---

## Expert Bank Lifecycle and Residency

Expert weights are organized into sharded host memory allocations known as expert banks. The cache infrastructure supports both standard HuggingFace `safetensors` checkpoints and pre-converted FreeToken Weight (`FTW`) formats [docs/models.md:53-56](). 

Weights are pinned in host RAM (`ExpertBank`/`HostBank`) and transferred asynchronously via batched memory operations into the GPU-resident cache (`OffloadMoeCache`) [docs/models.md:41-43](). 

For full technical details on cache residency, parallel `O_DIRECT` loading, LRU eviction policies, and format repacking, see [Expert Banks and Offload Cache](#5.1).

### System Entity Map: Expert Storage and Residency

```mermaid
graph LR
    subgraph "Natural Language Space"
        DiskStorage["Disk Checkpoint Storage"]
        HostResidency["Host RAM Residency"]
        GPUCache["GPU LRU Cache"]
    end

    subgraph "Code Entity Space"
        FTWReader["FTWReader (python/freetoken/checkpoint/reader.py)"]
        HostBank["ExpertBank (python/freetoken/moe/offload_cache.py)"]
        OffloadCache["OffloadMoeCache (python/freetoken/moe/offload_cache.py)"]
    end

    DiskStorage --> FTWReader
    FTWReader -- "loads into" --> HostBank
    HostBank -- "pins in RAM" --> OffloadCache
    OffloadCache -- "caches via PCIe" --> GPUCache
```
**Sources:** [docs/models.md:53-56](), [python/freetoken/moe/offload_cache.py:17-78]()

---

## The $q^*$ Bandwidth-Adaptive Policy

When running under the `hybrid` execution strategy, FreeToken calculates an optimal `fetch_fraction` to balance work between PCIe transfers and host CPU compute [docs/models.md:45-46](). This policy is calibrated using system profiling data collected via `ft bench bw` [docs/models.md:46]().

For detailed coverage of the `CpuMoeExecutor` thread pool, PCIe-compute overlap mechanics, and the bandwidth-adaptive policy, see [CPU MoE Executor and Hybrid Backend](#5.2).

Sources: [docs/models.md:37-50]()

---

## Child Pages

- **[Expert Banks and Offload Cache](#5.1)** — Loading expert weights from disk (FTW fast path vs safetensors), pinned host RAM ExpertBanks/HostBank residency, GPU OffloadMoeCache with LRU eviction, parallel O_DIRECT loading, NVFP4 repacking.
- **[CPU MoE Executor and Hybrid Backend](#5.2)** — CpuMoeExecutor thread pool, hybrid fetch-fraction calculation from benchbw profiles, overlap of PCIe transfers with CPU compute.

---

# Page: Expert Banks and Offload Cache

# Expert Banks and Offload Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/kernel/aot_models.py](python/freetoken/kernel/aot_models.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/nvfp4_banks.py](python/freetoken/models/nvfp4_banks.py)
- [python/freetoken/models/qwen3_5_moe/config.py](python/freetoken/models/qwen3_5_moe/config.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [python/freetoken/moe/offload_cache.py](python/freetoken/moe/offload_cache.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



FreeToken employs a hybrid Mixture-of-Experts (MoE) execution strategy that balances high-speed GPU residency with the vast capacity of host RAM. Central to this architecture are **Expert Banks**—pinned host memory regions containing expert weights—and the **OffloadMoeCache**, a GPU-resident LRU cache that dynamically gathers expert weights for computation.

This system supports multiple quantization formats, including **NVFP4** (ModelOpt), **MXFP4**, **DS-FP4**, and **FP8**, while utilizing high-performance backends like **Marlin** (vLLM) and **b12x** (FlashInfer) for execution.

## Architectural Overview and Data Flow

The offload system bridges the gap between disk storage and GPU execution through a three-stage pipeline:
1. **Loading & Repacking**: Experts are loaded from disk (`FTW` or `safetensors`) into pinned host memory. If necessary, they are repacked into backend-specific layouts [python/freetoken/moe/expert_banks.py:79-149]().
2. **Host Residency (`ExpertBanks`)**: Weights are held in `ExpertBanks` [python/freetoken/moe/expert_banks.py:30-51](), which manage the lifecycle of pinned CPU tensors utilizing `HostBank` primitives [python/freetoken/moe/host_banks.py:78-126]().
3. **GPU Cache (`OffloadMoeCache`)**: During inference, the engine identifies required experts. Missing experts are gathered from the banks into the GPU cache via high-speed PCIe transfers, managed by an LRU eviction policy [python/freetoken/moe/offload_cache.py:103-137]().

**Weight Migration and Repacking Pipeline (`ftw.py` & `offload_cache.py`)**
```mermaid
graph TD
    subgraph "Disk_Space"
        FTW["ftw.py: FTWWriter / O_DIRECT"]
        ST["Safetensors Shards"]
    end

    subgraph "Host_RAM_ExpertBanks"
        direction TB
        PB_GU["HostBank: gate_up_packed"]
        PB_D["HostBank: down_packed"]
        PB_S["HostBank: scales / alphas"]
    end

    subgraph "GPU_VRAM_OffloadMoeCache"
        CacheSlots["OffloadMoeCache: bank_caches"]
        Alphas["gpu_alphas: gate_up_alpha / down_alpha"]
    end

    FTW -->|iter_expert_tensors_parallel| PB_GU
    ST -->|iter_nvfp4_expert_pieces| PB_GU
    
    PB_GU -->|build_expert_banks| PB_GU
    PB_GU -->|copy_missing| CacheSlots
    
    PB_S -.->|fold into| Alphas
```
Sources: [python/freetoken/checkpoint/ftw.py:1-31](), [python/freetoken/moe/expert_banks.py:70-149](), [python/freetoken/moe/offload_cache.py:103-137]()

---

## Loading Expert Weights: FTW Fast Path vs Safetensors

FreeToken supports two primary mechanisms for loading expert weights from disk into host residency:

### 1. The FTW (FreeToken Weight) Fast Path
The `FTW` checkpoint format [python/freetoken/checkpoint/ftw.py:1-31]() is a single logical contiguous byte region sliced physically into shard files of up to `DEFAULT_SHARD_LIMIT` (8 GiB) [python/freetoken/checkpoint/ftw.py:54](). 
* **O_DIRECT Alignment**: Every tensor starts at a 4096-byte aligned region offset and is padded to `ALIGN` [python/freetoken/checkpoint/ftw.py:13-17](). This allows high-performance parallel `preadv` operations (`_pread_into`) that bypass the OS page cache [python/freetoken/checkpoint/ftw.py:70-87]().
* **Unified Layout**: An FTW index (`freetoken_weight.json`) unifies dense weights (`kind="weight"`) and expert weights (`kind="experts_bank"`) into a single index file, avoiding thousands of tiny file reads [python/freetoken/checkpoint/ftw.py:25-31]().

### 2. Safetensors Slow Path
For standard HuggingFace checkpoints lacking an FTW index, files are read sequentially or via parallel chunked readers (`iter_expert_tensors_parallel`) directly from `safetensors` files [python/freetoken/models/nvfp4_banks.py:66-135]().

Sources: [python/freetoken/checkpoint/ftw.py:1-124](), [python/freetoken/models/nvfp4_banks.py:66-135]()

---

## Pinned Host RAM Residency (`ExpertBanks` and `HostBank`)

Host memory residency is handled by `ExpertBanks` [python/freetoken/moe/expert_banks.py:30-51]() and individual `HostBank` instances [python/freetoken/moe/host_banks.py:78-126]().

### Pin-After-Fill Optimization
To optimize startup times for large models (e.g., DeepSeek-V4), FreeToken implements **pin-after-fill**:
1. Buffers are initially allocated as *lazy* anonymous `mmap` regions, which incur no physical page residency or zero-fill overhead at allocation time [python/freetoken/moe/host_banks.py:87-115]().
2. Data is read directly into the unpinned mmap via parallel `preadv` [python/freetoken/moe/expert_banks.py:26-28]().
3. Once fully populated, `HostBank.pin()` invokes `cudaHostRegister` on the populated buffer [python/freetoken/moe/host_banks.py:130-144](). This avoids the redundant zero-fill pass normally caused by registering empty anonymous memory.

### Host Residency Tiers
`HostResidency` manages system memory limitations (e.g., WSL/WDDM pinning quotas) via an explicit enum [python/freetoken/moe/host_banks.py:43-52]():
* `PINNED`: Registered via CUDA host registration; feeds direct device movement paths [python/freetoken/moe/host_banks.py:50]().
* `LOCKED`: OS-locked via `mlock` without device addresses; served by the CPU MoE executor [python/freetoken/moe/host_banks.py:51]().
* `PAGEABLE`: Standard swappable host RAM fallback [python/freetoken/moe/host_banks.py:52]().

Sources: [python/freetoken/moe/expert_banks.py:30-51](), [python/freetoken/moe/host_banks.py:1-157]()

---

## GPU Offload MoE Cache (`OffloadMoeCache`)

The `OffloadMoeCache` class manages GPU VRAM slots for dynamic expert gathering [python/freetoken/moe/offload_cache.py:103-137]().

### Configuration and Bank Schemas
The cache layout is governed by `_BANK_SCHEMAS`, mapping quantization formats to their constituent bank roles [python/freetoken/moe/offload_cache.py:36-78](). Supported formats include `bf16`, `fp8_block`, `q4_0`, `nvfp4`, `nvfp4_marlin`, `nvfp4_b12x`, `mxfp4_triton`, and `ds_fp4` [python/freetoken/moe/offload_cache.py:36-78]().

### Transfer Optimizations
* **Fused Copy (`_FUSED_COPY`)**: Combines per-bank expert copy operations into a single multi-bank launch to saturate PCIe bandwidth [python/freetoken/moe/offload_cache.py:11-15]().
* **Small Bank Threshold (`_SMALL_BANK_FEAT_BYTES`)**: Banks smaller than `256 * 1024` bytes are excluded from individual hit-gather batches to prevent `cudaMemcpyBatchAsync` from degrading to synchronous host-blocking calls [python/freetoken/moe/offload_cache.py:17-26]().

**Cache and Schema Dispatch Map (`offload_cache.py`)**
```mermaid
graph LR
    subgraph "OffloadMoeCache_Class"
        Config["quant_format: str<br/>cache_size: int"]
        Schema["_BANK_SCHEMAS[quant_format]"]
        State["bank_caches: dict[str, Tensor]<br/>slot_table: Tensor"]
        
        Method1["materialize_layer(layer_id)"]
        Method2["ensure_experts(layer_id, topk_ids)"]
        Method3["copy_missing()"]
    end

    subgraph "Execution_Dispatch"
        FusedCopy["cudaMemcpyBatchAsync (Fused)"]
        Gemm["_expert_gemm / Grouped GEMV"]
    end

    Schema --> State
    Config --> Method1
    Method1 --> Method2
    Method2 --> Method3
    Method3 --> FusedCopy
    FusedCopy --> Gemm
```
Sources: [python/freetoken/moe/offload_cache.py:11-78](), [python/freetoken/moe/offload_cache.py:103-137]()

---

## Quantization Repacking and NVFP4 Integration

When loading compressed models like NVFP4, weights undergo structure validation and transformation via `Nvfp4ExpertSourceSpec` [python/freetoken/models/nvfp4_banks.py:18-31]().

* **Piece Iteration**: `iter_nvfp4_expert_pieces` extracts codebook indices, per-block scales (`_scale`), and global scales (`_global`) from safetensors or parallel O_DIRECT readers [python/freetoken/models/nvfp4_banks.py:66-135]().
* **Alpha Folding & Residency**: Global scales are inverted or adjusted (`_ingest_global`) and kept resident as GPU tensors (`gate_up_alpha`, `down_alpha`), while block dimensions are padded to 16-byte alignment (`expert_bank_row_bytes`) to satisfy fused kernel requirements [python/freetoken/kernel/aot_models.py:66-120](), [python/freetoken/models/nvfp4_banks.py:36-39]().

Sources: [python/freetoken/kernel/aot_models.py:66-130](), [python/freetoken/models/nvfp4_banks.py:1-138]()

---

# Page: CPU MoE Executor and Hybrid Backend

# CPU MoE Executor and Hybrid Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp](python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp)
- [python/freetoken/kernel/fla/utils.py](python/freetoken/kernel/fla/utils.py)
- [python/freetoken/kernel/triton/activation.py](python/freetoken/kernel/triton/activation.py)
- [python/freetoken/layers/activation.py](python/freetoken/layers/activation.py)
- [python/freetoken/moe/benchbw.py](python/freetoken/moe/benchbw.py)
- [python/freetoken/moe/cpu_executor.py](python/freetoken/moe/cpu_executor.py)

</details>



The CPU Mixture-of-Experts (MoE) subsystem provides a high-performance path for executing MoE layers in host RAM (`--moe-strategy cpu` or hybrid configurations). This architecture is primarily used when model sizes exceed available VRAM, allowing a hybrid execution mode where a fraction of experts are cached on the GPU while the remainder are computed on the CPU, overlapping PCIe transfers with host-side computation [python/freetoken/moe/cpu_executor.py:1-16]().

## CpuMoeExecutor Architecture

The `CpuMoeExecutor` class manages a persistent pool of CPU worker threads and pinned IO buffers to facilitate low-latency expert computation during the decode phase [python/freetoken/moe/cpu_executor.py:144-158](). It supports multiple weight formats including `bf16`, `nvfp4`, `mxfp4_triton`, `ds_fp4`, and `q4_0` [python/freetoken/moe/cpu_executor.py:71-73]().

### Threading and Affinity
To maximize memory bandwidth—the primary bottleneck for MoE decode GEMVs—`CpuMoeExecutor` pins one logical CPU per physical core via `resolve_threads_and_affinity`. This avoids Simultaneous Multithreading (SMT) contention for load ports. The `physical_core_cpus` function parses `/sys/devices/system/cpu/cpu*/topology/thread_siblings_list` to isolate physical core representations before utilizing logical siblings [python/freetoken/moe/cpu_executor.py:92-116]().

### C++ Extension and ISA Tiers
The core compute logic resides in `cpu_moe_ext.cpp`, which implements FP32-accumulate GEMV kernels across various hardware instruction set architecture (ISA) tiers [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:1-16](). The implementation selects an ISA tier at construction time, ranging from `scalar`, `avx2`, `avx512f` [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:103-140](), to `avx512bf16` [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:153-171](). The `avx512bf16` path leverages the `_mm512_dpbf16_ps` intrinsic for high-throughput dot products [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:153-171]().

### Data Flow and Handshake
The execution flow relies on a specialized GPU-CPU synchronization handshake governed by `_FLAG_SYNC` to bypass the latency overhead of `cudaLaunchHostFunc` [python/freetoken/moe/cpu_executor.py:37-51]():
1. **D2H Transfer**: Hidden states, `topk_ids`, and `topk_weights` are moved to pinned host buffers [python/freetoken/moe/cpu_executor.py:5-9]().
2. **Flag Sync**: The GPU raises a "ready" flag in mapped-pinned memory using `cuStreamWriteValue64`. A persistent CPU coordinator thread in `cpu_moe_ext.cpp` polls this flag [python/freetoken/moe/cpu_executor.py:37-51]().
3. **CPU Compute**: The worker pool executes the expert layers (GEMV + Activation) in host RAM. The activation epilogue supports `ACT_SILU`, `ACT_GELU`, `ACT_GELU_TANH`, `ACT_SWIGLUOAI`, and `ACT_SWIGLU_CLAMP` [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:76-82]().
4. **H2D Transfer**: The CPU sets a "done" flag, and the GPU (waiting via `cuStreamWaitValue64`) resumes its stream to fetch results back to VRAM [python/freetoken/moe/cpu_executor.py:37-51]().

### System Mapping: `CpuMoeExecutor` to C++ Extension & Hardware
This diagram maps Python control classes to C++ extension functions and driver-level stream memory operations.

```mermaid
graph TD
    subgraph "Python Code Space"
        A["CpuMoeExecutor.decode()"] --> B["physical_core_cpus()"]
        B --> C["resolve_threads_and_affinity()"]
        C --> D["_cpu_moe.submit_task()"]
    end

    subgraph "C++ Extension Space (cpu_moe_ext.cpp)"
        D --> E["CoordinatorThread (Polling _FLAG_SYNC)"]
        E --> F["WorkerPool::enqueue()"]
        F --> G["dot_avx512bf16 / dot_avx512f / dot_scalar"]
        G --> H["act_apply (ACT_SILU / ACT_SWIGLUOAI)"]
        H --> I["Set Done Flag"]
    end

    subgraph "Driver and Hardware Space"
        D -- "cuStreamWriteValue64" --> J["Mapped Pinned RAM"]
        I -- "Atomic Write" --> J
        J -- "cuStreamWaitValue64" --> K["GPU Stream Resume"]
    end
```
Sources: [python/freetoken/moe/cpu_executor.py:92-158](), [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:1-171]()

---

## Hybrid Backend and Fetch Fraction

The hybrid MoE backend dynamically divides expert compute tasks between the GPU (via `OffloadMoeCache`) and the CPU (`CpuMoeExecutor`) [python/freetoken/moe/benchbw.py:1-19](). The objective is to match the execution time of CPU expert computation with the combined time of cached GPU execution and PCIe weight transfers.

### Bandwidth Calibration (`ft bench bw`)
The `ft bench bw` CLI utility measures host DRAM read bandwidth against PCIe transfer speeds using real kernels [python/freetoken/moe/benchbw.py:1-19]():
* **CPU MoE GEMV**: Benchmarked via `CpuMoeExecutor` across supported formats (`_CPU_MOE_FORMATS`: `bf16`, `nvfp4`, `mxfp4_triton`, `ds_fp4`) [python/freetoken/moe/benchbw.py:8-9]().
* **PCIe Gather**: Measured via `OffloadMoeCache.copy_missing` [python/freetoken/moe/benchbw.py:9-11]().

The benchmark profiles these workloads both in isolation and concurrently (overlapped) to account for host DRAM contention [python/freetoken/moe/benchbw.py:12-14](). Results are cached per GPU UUID under `$XDG_CACHE_HOME/freetoken/benchbw/` [python/freetoken/moe/benchbw.py:24-26]().

### System Mapping: Hybrid Workload Execution Flow
This diagram maps scheduler routing decisions to hybrid execution components and storage tiers.

```mermaid
graph LR
    subgraph "Scheduler & Engine"
        T["Input Tokens"] --> R["Router (Top-K Selection)"]
        R --> ID["Expert IDs / Weights"]
    end

    subgraph "Hybrid Dispatcher Code Space"
        ID --> HIT{"Is Expert in OffloadMoeCache?"}
        HIT -- "Yes" --> G_EXEC["fused_experts_decode_impl (GPU)"]
        HIT -- "No" --> SPLIT{"Hybrid Fetch Split Ratio"}
        SPLIT -- "Fetch Fraction" --> FETCH["OffloadMoeCache.copy_missing (PCIe)"]
        SPLIT -- "1 - Fetch Fraction" --> C_EXEC["CpuMoeExecutor.decode (CPU Host RAM)"]
    end

    subgraph "Storage Tiers"
        VRAM["GPU VRAM Cache"]
        RAM["Pinned Host RAM ExpertBanks"]
    end

    G_EXEC --> VRAM
    FETCH --> RAM
    C_EXEC --> RAM
    
    G_EXEC --> SUM["Weighted Sum Reduction"]
    FETCH -- "PCIe Transfer" --> SUM
    C_EXEC -- "Result Copy" --> SUM
```
Sources: [python/freetoken/moe/benchbw.py:1-33](), [python/freetoken/moe/cpu_executor.py:144-158]()

---

## Numerical Alignment and Activation Parity

To prevent divergence between CPU and GPU execution paths, the `CpuMoeExecutor` mirrors the activation functions and weight formats implemented in Triton GPU kernels (`python/freetoken/kernel/triton/activation.py`) [python/freetoken/kernel/triton/activation.py:1-36]().

### Activation Mapping Table
The following table details the activation functions shared between the CPU executor (`_ACT_IDS`) [python/freetoken/moe/cpu_executor.py:60-69]() and the Triton activation layer (`GATED_ACTIVATIONS`) [python/freetoken/layers/activation.py:68-68]():

| Activation Name | ID (`_ACT_IDS`) | Mathematical Formula | Code Implementation |
| :--- | :--- | :--- | :--- |
| `silu` / `swish` | `0` | $x \cdot \text{sigmoid}(x)$ | `python/freetoken/kernel/triton/activation.py:98-100` [python/freetoken/kernel/triton/activation.py:98-100]() |
| `gelu` | `1` | $\frac{1}{2} x \left(1 + \text{erf}\left(\frac{x}{\sqrt{2}}\right)\right)$ | `python/freetoken/kernel/triton/activation.py:115-117` [python/freetoken/kernel/triton/activation.py:115-117]() |
| `gelu_tanh` | `2` | $\frac{1}{2} x \left(1 + \tanh\left(\sqrt{\frac{2}{\pi}}(x + 0.044715 x^3)\right)\right)$ | `python/freetoken/kernel/triton/activation.py:101-104` [python/freetoken/kernel/triton/activation.py:101-104]() |
| `swigluoai` | `3` | $\text{clamp}(g, \text{max}=l) \cdot \text{sigmoid}(\alpha g) \cdot (\text{clamp}(u, \pm l) + 1)$ | `python/freetoken/kernel/triton/activation.py:105-109` [python/freetoken/kernel/triton/activation.py:105-109]() |
| `swiglu_clamp` | `4` | $\text{clamp}(g, \text{max}=l) \cdot \text{sigmoid}(\alpha g) \cdot \text{clamp}(u, \pm l)$ | `python/freetoken/kernel/triton/activation.py:110-114` [python/freetoken/kernel/triton/activation.py:110-114]() |

Before executing hybrid or CPU MoE layers, `compiled_extension_supports` verifies whether the compiled C++ shared object supports the required activation version, gracefully falling back if necessary [python/freetoken/moe/cpu_executor.py:75-90]().

Sources: [python/freetoken/moe/cpu_executor.py:60-90](), [python/freetoken/kernel/triton/activation.py:26-117](), [python/freetoken/layers/activation.py:68-94]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [python/freetoken/layers/quantization/configs/compressed_tensors.py](python/freetoken/layers/quantization/configs/compressed_tensors.py)
- [python/freetoken/layers/quantization/configs/fp8.py](python/freetoken/layers/quantization/configs/fp8.py)
- [python/freetoken/layers/quantization/configs/mxfp4.py](python/freetoken/layers/quantization/configs/mxfp4.py)
- [python/freetoken/layers/quantization/linear/nvfp4.py](python/freetoken/layers/quantization/linear/nvfp4.py)
- [python/freetoken/layers/quantization/names.py](python/freetoken/layers/quantization/names.py)
- [python/freetoken/models/gemma4/__init__.py](python/freetoken/models/gemma4/__init__.py)
- [python/freetoken/models/gemma4/weight.py](python/freetoken/models/gemma4/weight.py)
- [python/freetoken/models/glm4_moe/weight.py](python/freetoken/models/glm4_moe/weight.py)
- [python/freetoken/models/loader.py](python/freetoken/models/loader.py)
- [python/freetoken/models/qwen3_5_moe/__init__.py](python/freetoken/models/qwen3_5_moe/__init__.py)
- [python/freetoken/models/qwen3_vl/__init__.py](python/freetoken/models/qwen3_vl/__init__.py)
- [python/freetoken/models/qwen3_vl/weight.py](python/freetoken/models/qwen3_vl/weight.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/models/weight.py](python/freetoken/models/weight.py)
- [python/freetoken/models/weight_stream.py](python/freetoken/models/weight_stream.py)

</details>



The Model Implementation layer in FreeToken provides a unified interface for diverse LLM architectures, ranging from dense models like Llama to complex hybrid architectures like DeepSeek-V4, Qwen3.8-Flash-Next, and Muse-Glimmer. This layer abstracts the hardware-specific details of quantization and weight loading, allowing the inference engine to interact with a consistent `BaseLLMModel` interface across all supported model families `[python/freetoken/models/register.py:1-35]()`.

### Model Registry and Architecture Mapping

FreeToken uses a centralized registry to map HuggingFace `architecture` strings to internal model implementations. This registry enables the engine to resolve the correct class and loading logic based on the checkpoint's configuration `[python/freetoken/models/register.py:19-133]`.

The registry tracks model specifications via `ModelSpec` and multimodal encoder specifications via `EncoderSpec`, handling complex variants such as routed Mixture-of-Experts (MoE) architectures, multimodal wrappers, and GGUF-format checkpoints `[python/freetoken/models/register.py:11-35]`, `[python/freetoken/models/register.py:88-145]()`.

**Architecture Resolution and Initialization**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["config.json architecture"]
    end

    subgraph "Code Entity Space (Registry)"
        B["_MODEL_REGISTRY"]
        C["ModelSpec"]
        D["get_model_class()"]
        F["_load_attr()"]
    end

    subgraph "Model Implementation"
        E["BaseLLMModel Instance"]
    end

    A -->|"Lookup"| B
    B -->|"Retrieves"| C
    C -->|"Import"| F
    F -->|"Instantiate"| `D`
    `D` -->|"Returns"| E
```
Sources: `[python/freetoken/models/register.py:19-145]()`

### Shared Weight Loading Infrastructure

FreeToken provides a robust loading infrastructure to handle various checkpoint formats and sharding strategies. The `ShardReader` class serves as the primary interface for accessing tensors across multiple `.safetensors` files, handling lazy file opening, device placement, and O_DIRECT parallel reads `[python/freetoken/models/loader.py:155-190]`, `[python/freetoken/models/weight.py:39-65]()`.

Key components of the loading pipeline include:
*   **Tensor Sharding**: `shard_tensor` handles tensor-parallel (TP) splitting of projections across `dim=0` (Q/K/V/Gate/Up) or `dim=1` (O/Down), as well as KV-head partitioning `[python/freetoken/models/loader.py:25-48]()`.
*   **Tensor Merging**: `iter_merged_tensors` fuses separate weights (e.g., Q, K, and V projections) into a single contiguous tensor during loading according to model-specific `MergeRule` definitions `[python/freetoken/models/loader.py:119-151]()`.
*   **Compressed Tensors**: Integration with `CompressedTensorsConfig` to parse quantization schemes like NVFP4 and FP8 block/tensor quantization from model configuration metadata `[python/freetoken/layers/quantization/configs/compressed_tensors.py:13-51]()`.

**Weight Loading and Quantization Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Checkpoint)"
        A["safetensors files & config.json"]
    end

    subgraph "Code Entity Space (Loader)"
        B["ShardReader"]
        C["iter_merged_tensors()"]
        D["shard_tensor()"]
        E["CompressedTensorsConfig"]
    end

    subgraph "Runtime Representation"
        F["Quantized Linear Buffers"]
    end

    A -->|"Read shards"| B
    B -->|"Stream tensors"| C
    C -->|"Apply merge rules"| D
    D -->|"Partition TP"| E
    E -->|"Configure scales"| F
```
Sources: `[python/freetoken/models/loader.py:25-190]`, `[python/freetoken/layers/quantization/configs/compressed_tensors.py:13-51]()`

### Model Family Child Pages

To explore architecture-specific implementations, weight loading routines, and multimodal integrations, refer to the following child pages:

*   **[DeepSeek-V4, GLM, and gpt-oss Models](#6.1)** — Architecture and weight loading for DeepSeek-V4 (MLA, DSV4-sparse, FP8/NVFP4), GLM-4.7/GLM-MoE-DSA, and gpt-oss dense MoE (NVFP4/MXFP4).
*   **[GLM-5.3-Flash (glm5_next) Model](#6.2)** — The glm5_next architecture: 34 KDA linear-attention layers + 11 DSA sparse layers, MLA with NoPE, mHC residual streams, 288 routed experts with clamped SwiGLU, NVFP4/compressed-tensors weight loading, and the integrated vision tower.
*   **[Qwen Family Models (Qwen2/3, Qwen3-MoE, Qwen3.5-MoE, Qwen3-VL)](#6.3)** — Architecture and weight-loading details for Qwen2/Qwen3 dense, Qwen3-MoE, Qwen3.5-MoE (compressed-tensors, modelopt mixed precision, FP8 per-tensor kernels) and the Qwen3-VL multimodal variant.
*   **[Qwen3.8-Flash-Next (qwen4_exp) Model](#6.4)** — Hyper-connection residual blocks, GDN linear-attention layers, QSA compressed-sparse attention layers, Per-Layer Embedding (PLE) n-gram table and its disk store, NVFP4 routed experts, and the FP8/NVFP4 weight-loading pipeline.
*   **[MiniMax-M3, MiniMax-M2.5, Muse-Glimmer, and Gemma4 Models](#6.5)** — MiniMax-M3 (hybrid dense/sparse MoE, MXFP8 dense + NVFP4 experts, BSA attention, vision tower), MiniMax-M2.5, Muse-Glimmer (SWA/NoPE, GemmaPlusOneRMSNorm, vision tower), and Gemma4 (attention, vision, config).

Sources: `[docs/models.md:1-37]`, `[python/freetoken/models/register.py:1-145]()`

---

# Page: DeepSeek-V4, GLM, and gpt-oss Models

# DeepSeek-V4, GLM, and gpt-oss Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/layers/moe.py](python/freetoken/layers/moe.py)
- [python/freetoken/layers/quantization/configs/compressed_tensors.py](python/freetoken/layers/quantization/configs/compressed_tensors.py)
- [python/freetoken/layers/quantization/configs/fp8.py](python/freetoken/layers/quantization/configs/fp8.py)
- [python/freetoken/layers/quantization/configs/mxfp4.py](python/freetoken/layers/quantization/configs/mxfp4.py)
- [python/freetoken/layers/quantization/linear/nvfp4.py](python/freetoken/layers/quantization/linear/nvfp4.py)
- [python/freetoken/layers/quantization/names.py](python/freetoken/layers/quantization/names.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/glm4_moe/moe.py](python/freetoken/models/glm4_moe/moe.py)
- [python/freetoken/models/glm4_moe/weight.py](python/freetoken/models/glm4_moe/weight.py)
- [python/freetoken/models/glm5_next/moe.py](python/freetoken/models/glm5_next/moe.py)
- [python/freetoken/models/glm_moe_dsa/moe.py](python/freetoken/models/glm_moe_dsa/moe.py)
- [python/freetoken/models/loader.py](python/freetoken/models/loader.py)
- [python/freetoken/models/minimax_m3/moe.py](python/freetoken/models/minimax_m3/moe.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



This leaf page details the architectural implementation, weight-loading pipelines, and mixture-of-experts (MoE) execution strategies for DeepSeek-V4, GLM variants (GLM-4.7, GLM-MoE-DSA, GLM-5.2), and gpt-oss dense/MoE models within FreeToken. These models utilize advanced quantization formats (NVFP4, MXFP4, per-tensor/block FP8) and specialized attention and routing mechanisms like Multi-head Latent Attention (MLA), hash routing, and Decoupled Sparse Attention (DSA).

---

## Architecture Overview

DeepSeek-V4, GLM, and gpt-oss share a reliance on Mixture-of-Experts (MoE) architectures but differ significantly in their dense layer quantization, shared-expert setups, and attention patterns. FreeToken provides specialized operators and execution layers to handle these variations while minimizing memory bandwidth overhead.

### DeepSeek-V4 Specifics
DeepSeek-V4 leverages Multi-head Latent Attention (MLA) and hash-based routing:
*   **MLA Attention**: Compresses KV heads into a latent space to reduce the KV cache footprint.
*   **Hash Routing**: The first `n_hash_layers` use a `tid2eid` (Token ID to Expert ID) mapping for routing instead of learned scores `[python/freetoken/models/deepseek_v4/moe.py:16-30]()`.
*   **Offloaded MXFP4/FP4 Experts**: Routed experts are stored in compressed formats and executed via `DSV4OffloadMoELayer`, supporting hybrid GPU/CPU decode paths `[python/freetoken/models/deepseek_v4/moe.py:67-88]()`.
*   **Shared Expert**: A dense SwiGLU expert processed in parallel with routed experts `[python/freetoken/models/deepseek_v4/moe.py:53-65]()`.

### GLM and gpt-oss Specifics
These models utilize mixed-precision checkpoints, often exported via `llm-compressor` (`compressed-tensors`) `[python/freetoken/layers/quantization/configs/compressed_tensors.py:12-25]()`:
*   **Routed Experts**: Quantized to NVFP4 (W4A16) or similar block float formats `[python/freetoken/layers/quantization/configs/compressed_tensors.py:60-63]()`.
*   **Dense Projections**: Attention (`qkv_proj`) and MLP layers use per-tensor or block FP8 (W8A16) `[python/freetoken/layers/quantization/configs/compressed_tensors.py:64-73]()`.
*   **DSA Attention**: GLM variants employ Decoupled Sparse Attention (DSA) and shared-expert routing with `e_score_correction_bias` `[python/freetoken/models/glm_moe_dsa/moe.py:27-40]()`.

**Diagram: Natural Language to Code Entity Space — Model Architecture Components**
```mermaid
graph TD
    subgraph "Model Families (Natural Language Space)"
        DS["DeepSeek-V4"]
        GLM["GLM-MoE / GLM-5"]
        GPT["gpt-oss / MiniMax"]
    end

    subgraph "Core Code Entities (Code Entity Space)"
        DS_MOE["python/freetoken/models/deepseek_v4/moe.py: DSV4OffloadMoELayer"]
        GLM_MOE["python/freetoken/models/glm_moe_dsa/moe.py: GlmMoeDsaSparseBlock"]
        GLM5_MOE["python/freetoken/models/glm5_next/moe.py: Glm5NextSparseBlock"]
        M3_MOE["python/freetoken/models/minimax_m3/moe.py: MiniMaxM3SparseMoeBlock"]
        BASE_MOE["python/freetoken/layers/moe.py: MoELayer / OffloadMoELayer"]
    end

    DS --> DS_MOE
    GLM --> GLM_MOE
    GLM --> GLM5_MOE
    GPT --> M3_MOE
    DS_MOE --> BASE_MOE
    GLM_MOE --> BASE_MOE
    GLM5_MOE --> BASE_MOE
    M3_MOE --> BASE_MOE
```
Sources: `[python/freetoken/models/deepseek_v4/moe.py:67-88]()`, `[python/freetoken/models/glm_moe_dsa/moe.py:27-49]()`, `[python/freetoken/models/glm5_next/moe.py:29-50]()`, `[python/freetoken/models/minimax_m3/moe.py:31-62]()`, `[python/freetoken/layers/moe.py:29-185]()`.

---

## Weight Loading and Checkpoint Formats

FreeToken supports both standard HuggingFace safetensors (with on-the-fly or loader-side dequantization) and the optimized FreeToken Weight (`FTW`) format `[python/freetoken/checkpoint/ftw.py:1-31]()`.

### The FTW Format
The `FTW` format solves alignment and I/O bottlenecks by bundling all dense tensors (`kind="weight"`) and offloaded expert banks (`kind="experts_bank"`) into a single logical contiguous byte region, sliced into O_DIRECT-aligned shard files (`<= 8 GiB` by default) `[python/freetoken/checkpoint/ftw.py:1-31]`, `[python/freetoken/checkpoint/ftw.py:50-62]()`.
*   **Aligned**: Every tensor starts at a 4096-byte boundary (`ALIGN`) and is padded accordingly, enabling direct O_DIRECT reads `[python/freetoken/checkpoint/ftw.py:12-17]()`.
*   **Unified**: Manages expert banks and global scale vectors alongside model weights `[python/freetoken/checkpoint/ftw.py:18-23]()`.

### Compressed Tensors and Quantization Schemes
Checkpoints using `compressed-tensors` (such as those from `llm-compressor`) specify config groups with target matchers and schemes like `NVFP4`, `FP8_TENSOR_STATIC`, and `FP8_BLOCK` `[python/freetoken/layers/quantization/configs/compressed_tensors.py:12-35]()`. The loader extracts packed weights and sibling scales (`weight_scale`, `weight_global_scale`, `input_global_scale`) to feed specialized execution kernels `[python/freetoken/models/loader.py:155-179]`, `[python/freetoken/layers/quantization/configs/compressed_tensors.py:26-35]()`.

**Diagram: Natural Language to Code Entity Space — Weight Loading Pipeline**
```mermaid
graph TD
    subgraph "Checkpoint & Ingestion (Natural Language Space)"
        HF["HuggingFace Safetensors"]
        FTW["FTW Fast-Load Checkpoint"]
    end

    subgraph "Loader Code Entities (Code Entity Space)"
        SR["python/freetoken/models/loader.py: ShardReader"]
        FW["python/freetoken/checkpoint/ftw.py: FTWWriter"]
        EB["python/freetoken/moe/expert_banks.py: build_expert_banks"]
        HB["python/freetoken/moe/host_banks.py: HostBank"]
    end

    HF --> SR
    FTW --> FW
    SR --> EB
    FW --> EB
    EB --> HB
```
Sources: `[python/freetoken/checkpoint/ftw.py:1-31]`, `[python/freetoken/models/loader.py:168-179]`, `[python/freetoken/moe/expert_banks.py:70-88]`, `[python/freetoken/moe/host_banks.py:78-118]()`.

---

## Expert Weight Management and Pinned Host Banks

Routed experts for DeepSeek-V4, GLM, and gpt-oss are managed via `ExpertBanks` and pinned host-bank primitives `[python/freetoken/moe/expert_banks.py:30-51]`, `[python/freetoken/moe/host_banks.py:1-16]()`.

### Pin-After-Fill and Host Residency
To maximize memory throughput and avoid OOM or slow page faults during large model loading, FreeToken utilizes two core mechanisms:
1.  **Pin-After-Fill**: Allocates host banks as lazy anonymous `mmap` regions (zero resident pages initially), fills them with data streamed from disk, and then registers them via `cudaHostRegister` (`host_register`) `[python/freetoken/moe/host_banks.py:1-14]`, `[python/freetoken/moe/host_banks.py:130-145]()`.
2.  **Chunked Multi-Threaded O_DIRECT**: Performs parallel `preadv` calls straight into page-aligned host buffers, bypassing the OS page cache `[python/freetoken/moe/host_banks.py:1-14]()`.
3.  **Host Residency Classes**: Managed via `HostResidency` (`PINNED`, `LOCKED`, `PAGEABLE`) to handle systems with restricted CUDA pin quotas `[python/freetoken/moe/host_banks.py:43-53]()`.

**Diagram: Expert Bank Loading & Pinning Workflow**
```mermaid
graph LR
    DISK["Disk Checkpoint / FTW Shards"] -->|"Parallel preadv"| MMAP["HostBank mmap (Lazy Alloc)"]
    MMAP -->|"Fill Data"| FILL["Populate Rows [e0:e1]"]
    FILL -->|"cudaHostRegister"| PIN["Pinned Host Residency"]
    PIN -->|"Offload Cache / PCIe"| GPU["GPU MoeCache"]
```
Sources: `[python/freetoken/moe/expert_banks.py:70-149]`, `[python/freetoken/moe/host_banks.py:78-145]()`.

---

## MoE Block Implementations

Each model family implements its own sparse MoE block coordinator, routing logic, and shared expert integration while delegating the underlying dense/sparse expert execution to `MoELayer` or `OffloadMoELayer` `[python/freetoken/layers/moe.py:29-185]()`.

### DeepSeek-V4 MoE (`DSV4OffloadMoELayer`)
Coordinates the hash/score router (`Gate`), the shared SwiGLU expert (`Expert`), and offloaded MXFP4 routed experts (`DSV4OffloadMoELayer`) `[python/freetoken/models/deepseek_v4/moe.py:16-147]()`.
*   **Gate Routing**: Supports `softmax`, `sigmoid`, and `sqrtsoftplus` scoring with optional hash routing (`tid2eid`) for early layers `[python/freetoken/models/deepseek_v4/moe.py:16-51]()`.
*   **Prefill vs. Decode Crossover**: Automatically switches between whole-layer streaming prefill and slot-cache/CPU execution based on token volume and expert activation counts `[python/freetoken/models/deepseek_v4/moe.py:67-123]()`.

### GLM-4.7 / GLM-MoE-DSA / GLM-5.3 MoE
GLM variants implement sigmoid router scores with selection-only `e_score_correction_bias`, optional group-limited top-k routing (`n_group`, `topk_group`), and scaled probability renormalization `[python/freetoken/models/glm4_moe/moe.py:17-56]`, `[python/freetoken/models/glm_moe_dsa/moe.py:27-55]`, `[python/freetoken/models/glm5_next/moe.py:29-58]()`. GLM-5.3 additionally supports clamped SwiGLU activations (`swiglu_limit` = 10) for 288 routed experts `[python/freetoken/models/glm5_next/moe.py:1-11]`.

### MiniMax-M3 Sparse MoE
Combines fp32 router gates, `e_score_correction_bias`, MXFP8 shared experts, and NVFP4 routed experts with custom activation limits `[python/freetoken/models/minimax_m3/moe.py:31-70]()`.

Sources: `[python/freetoken/models/deepseek_v4/moe.py:1-148]`, `[python/freetoken/models/glm4_moe/moe.py:17-92]`, `[python/freetoken/models/glm_moe_dsa/moe.py:1-92]`, `[python/freetoken/models/glm5_next/moe.py:1-95]`, `[python/freetoken/models/minimax_m3/moe.py:1-95]`, `[python/freetoken/layers/moe.py:29-185]()`.

---

# Page: GLM-5.3-Flash (glm5_next) Model

# GLM-5.3-Flash (glm5_next) Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/layers/moe.py](python/freetoken/layers/moe.py)
- [python/freetoken/mm/processors/glm5_next.py](python/freetoken/mm/processors/glm5_next.py)
- [python/freetoken/models/glm4_moe/moe.py](python/freetoken/models/glm4_moe/moe.py)
- [python/freetoken/models/glm5_next/__init__.py](python/freetoken/models/glm5_next/__init__.py)
- [python/freetoken/models/glm5_next/config.py](python/freetoken/models/glm5_next/config.py)
- [python/freetoken/models/glm5_next/mlp.py](python/freetoken/models/glm5_next/mlp.py)
- [python/freetoken/models/glm5_next/model.py](python/freetoken/models/glm5_next/model.py)
- [python/freetoken/models/glm5_next/moe.py](python/freetoken/models/glm5_next/moe.py)
- [python/freetoken/models/glm5_next/vision.py](python/freetoken/models/glm5_next/vision.py)
- [python/freetoken/models/glm5_next/weight.py](python/freetoken/models/glm5_next/weight.py)
- [python/freetoken/models/glm_moe_dsa/moe.py](python/freetoken/models/glm_moe_dsa/moe.py)
- [python/freetoken/models/minimax_m3/moe.py](python/freetoken/models/minimax_m3/moe.py)
- [tests/models/test_glm5_next_config.py](tests/models/test_glm5_next_config.py)
- [tests/models/test_glm5_next_vision.py](tests/models/test_glm5_next_vision.py)

</details>



The GLM-5.3-Flash model architecture (`glm5_next`) is supported in FreeToken via a hybrid design combining 34 KDA linear-attention layers and 11 DSA sparse-attention layers [python/freetoken/models/glm5_next/config.py:3-13](), Multi-head Latent Attention (MLA) with NoPE [python/freetoken/models/glm5_next/config.py:10-13](), mHC (Multi-Head Connection) residual streams [python/freetoken/models/glm5_next/model.py:6-16](), 288 routed experts with clamped SwiGLU [python/freetoken/models/glm5_next/config.py:15-17](), compressed-tensors / NVFP4 weight loading [python/freetoken/models/glm5_next/weight.py:3-12](), and an integrated vision tower [python/freetoken/models/glm5_next/vision.py:1-3]().

---

## Architectural Summary and Layer Topology

The model consists of 45 transformer layers [tests/models/test_glm5_next_config.py:21-23](). Layers are split into two attention groups based on checkpoint configurations:
- **KDA Linear Attention Layers**: 34 layers using Linear Gated Delta Attention (`LinearGatedDeltaGroupConfig`) [python/freetoken/models/glm5_next/config.py:3-8]().
- **DSA Sparse Attention Layers**: 11 layers using DeepSeek Sparse Attention with NoPE MLA (`FullAttentionGroupConfig`) [python/freetoken/models/glm5_next/config.py:9-13](). Every 4th layer (indices 3, 7, ..., 43) is a DSA layer [tests/models/test_glm5_next_config.py:22](), and the remaining 34 are KDA layers.
- **MLP Topology**: The first 3 layers use dense gated MLPs (`Glm5NextGatedMLP`), while the subsequent 42 layers use sparse MoE blocks (`Glm5NextSparseBlock`) [python/freetoken/models/glm5_next/config.py:74-75](), [python/freetoken/models/glm5_next/model.py:62-68]().

### Natural Language to Code Mapping: Architecture Pipeline

```mermaid
graph TD
    Input["Input Tokens / Vision Pixel Values"] --> Embed["VocabParallelEmbedding / Glm5NextVisionModel<br/>[python/freetoken/models/glm5_next/model.py:142](), [python/freetoken/models/glm5_next/vision.py:90]()"]
    Embed --> Decoder["Glm5NextDecoderLayer (45 Layers)<br/>[python/freetoken/models/glm5_next/model.py:46]()"]
    
    subgraph DecoderLayer ["Glm5NextDecoderLayer Execution"]
        HCPre["mHC Pre-Mix / Fused Post-Pre<br/>[python/freetoken/models/glm5_next/model.py:83]()"] --> AttnCheck{"Is KDA Layer?"}
        AttnCheck -->|Yes| KDA["Glm5NextKDA<br/>[python/freetoken/models/glm5_next/kda.py]()"]
        AttnCheck -->|No| DSA["Glm5NextAttention (DSA + MLA)<br/>[python/freetoken/models/glm5_next/attention.py]()"]
        KDA --> FFNCheck{"Layer ID >= 3?"}
        DSA --> FFNCheck
        FFNCheck -->|Yes| MOE["Glm5NextSparseBlock<br/>[python/freetoken/models/glm5_next/moe.py:29]()"]
        FFNCheck -->|No| Dense["Glm5NextGatedMLP<br/>[python/freetoken/models/glm5_next/mlp.py:18]()"]
        MOE --> HCPost["mHC Post-Mix / Contract<br/>[python/freetoken/models/glm5_next/model.py:134]()"]
        Dense --> HCPost
    end

    Decoder --> DecoderLayer
    DecoderLayer --> Norm["RMSNorm<br/>[python/freetoken/models/glm5_next/model.py:149]()"]
    Norm --> Head["ParallelLMHead / Output<br/>[python/freetoken/models/glm5_next/model.py:160]()"]
```
*Sources: `python/freetoken/models/glm5_next/model.py:46-160`, `python/freetoken/models/glm5_next/config.py:3-13`*

---

## Configuration Parsing (`parse_config`)

The configuration parser reads the HF config and populates `ModelConfig` alongside `Glm5NextArgs` [python/freetoken/models/glm5_next/config.py:120-121](). It detects quantization formats (such as DeepSeek-style block-fp8 or compressed-tensors NVFP4) [python/freetoken/models/glm5_next/config.py:101-118]() and sets up the attention groups [python/freetoken/models/glm5_next/config.py:158-180]().

| Group Name | Group Class | Target Layers | Key Parameters |
| :--- | :--- | :--- | :--- |
| `linear` | `LinearGatedDeltaGroupConfig` | 34 KDA layers (`kda_ids`) | `num_key_heads=64`, `key_head_dim=128`, `conv_kernel_dim=4`, `variant="kda"` [python/freetoken/models/glm5_next/config.py:158-171]() |
| `full` | `FullAttentionGroupConfig` | 11 DSA layers (`dsa_ids`) | `mla=True`, `head_dim=512`, `num_kv_heads=1`, `index_head_dim=128`, `index_ratio=4` [python/freetoken/models/glm5_next/config.py:172-180]() |

*Sources: `python/freetoken/models/glm5_next/config.py:1-255`, `tests/models/test_glm5_next_config.py:1-189`*

---

## Decoder Layer and mHC Residual Streams (`Glm5NextDecoderLayer`)

GLM-5.3-Flash widens the residual stream using mHC (Multi-Head Connection) with `hc_mult = 4` parallel streams [python/freetoken/models/glm5_next/model.py:6-16](). 

### Key Functions and Data Flow

- `hc_expand`: Expands hidden states into multi-stream residual tensors [python/freetoken/models/glm5_next/model.py:115]() using `freetoken.layers.mhc.hc_expand` [python/freetoken/models/glm5_next/model.py:31]()
- `mhc_pre` / `mhc_fused_post_pre`: Mixes residual streams prior to attention or FFN sublayers [python/freetoken/models/glm5_next/model.py:83-103]()
- `mhc_post` / `hc_contract`: Contracts the multi-stream residual back down to `hidden_size` at the final layer [python/freetoken/models/glm5_next/model.py:134-136]()

```mermaid
sequenceDiagram
    participant Model as Glm5NextModel
    participant Layer as Glm5NextDecoderLayer
    participant HC as mHC Engine
    participant Attn as SelfAttention/KDA
    participant MLP as MLP/SparseBlock

    Model->>Layer: forward(x, residual, post, comb)
    alt First Layer & No Residual
        Layer->>HC: hc_expand(x, n=4)
    end
    Layer->>HC: mhc_fused_post_pre(...) -> (post, comb, x)
    Layer->>Layer: RMSNorm (input_layernorm)
    Layer->>Attn: forward(x)
    Attn-->>Layer: attn_out
    Layer->>HC: mhc_fused_post_pre(attn_out, residual, ...)
    Layer->>Layer: RMSNorm (post_attention_layernorm)
    Layer->>MLP: forward(x)
    MLP-->>Layer: mlp_out
    alt Last Layer
        Layer->>HC: mhc_post(...) & hc_contract(x)
    end
    Layer-->>Model: (x, residual, post, comb)
```
*Sources: `python/freetoken/models/glm5_next/model.py:46-138`*

---

## Attention Subsystems: KDA and DSA

### KDA Linear Attention (`Glm5NextKDA`)
- Features 64 heads with `head_dim = 128` [python/freetoken/models/glm5_next/config.py:164-167]().
- Uses a fused input GEMM combining `q`, `k`, `v`, `b`, `f_a`, and `g_a` projections [python/freetoken/models/glm5_next/weight.py:94-125]().
- Performs a depthwise 1D convolution over `q`, `k`, and `v` with kernel size 4 [python/freetoken/models/glm5_next/config.py:168](), [python/freetoken/models/glm5_next/weight.py:126-131]().
- Retains recurrence parameters `A_log` and `dt_bias` in `fp32` [python/freetoken/models/glm5_next/weight.py:134-136]().

### DSA Sparse Attention (`Glm5NextAttention`)
- Implements Multi-head Latent Attention with NoPE (`qk_rope_head_dim = 0`) [python/freetoken/models/glm5_next/config.py:10-13](), [python/freetoken/models/glm5_next/config.py:136-142]().
- Utilizes bare `ckv` latent dimension of 512 [python/freetoken/models/glm5_next/config.py:143]().
- Equipped with a kpool indexer (`index_kpool = 4`, `index_kpool_compress = True`) for sparse token selection [tests/models/test_glm5_next_config.py:54-62]().

*Sources: `python/freetoken/models/glm5_next/config.py:120-180`, `python/freetoken/models/glm5_next/weight.py:118-153`*

---

## Mixture-of-Experts (MoE) Subsystem (`Glm5NextSparseBlock`)

Layers 3 through 44 utilize sparse MoE blocks [python/freetoken/models/glm5_next/config.py:74-75]().

### Routing and Execution
- **Router**: Computes router logits in `fp32` via `F.linear`, applies `sigmoid` scoring with an `e_score_correction_bias` [python/freetoken/models/glm5_next/moe.py:71-73]().
- **Top-K Selection**: Selects top-8 experts (`num_experts_per_tok = 8`) out of 288 routed experts (`n_routed_experts = 288`) [tests/models/test_glm5_next_config.py:82-83](), [python/freetoken/models/glm5_next/moe.py:76](). Supports group-limited top-k routing (`n_group`, `topk_group`) [python/freetoken/models/glm5_next/moe.py:74-75]().
- **Normalization & Scaling**: Normalizes top-k probabilities (`norm_topk_prob = True`) and scales by `routed_scaling_factor = 2.5` [tests/models/test_glm5_next_config.py:86-88](), [python/freetoken/models/glm5_next/moe.py:78-80]().
- **Shared Expert**: Includes 1 shared expert (`n_shared_experts = 1`) with `moe_intermediate_size = 2048` [tests/models/test_glm5_next_config.py:84-85](), [python/freetoken/models/glm5_next/moe.py:51-57]().
- **Clamped SwiGLU**: Applies `swiglu_limit = 10.0` activation limits via `swiglu_clamp_and_mul` [tests/models/test_glm5_next_config.py:92](), [python/freetoken/models/glm5_next/mlp.py:43-46](), [python/freetoken/models/glm5_next/moe.py:45]().

*Sources: `python/freetoken/models/glm5_next/moe.py:29-94`, `python/freetoken/models/glm5_next/mlp.py:18-47`*

---

## Vision Tower and Multimodal Processing

The integrated vision encoder processes multimodal inputs and maps them into the language model's latent width [python/freetoken/models/glm5_next/vision.py:1-3]().

### Key Components
- **Processor (`Glm5NextMMProcessor`)**: Extracts token counts, validates grid dimensions (`image_grid_thw`), handles token budget clamping, and produces `MMItem` objects [python/freetoken/mm/processors/glm5_next.py:16-58]().
- **Patch Embedding (`Glm5NextVisionPatchEmbed`)**: Uses a 3D convolution (`Conv3d`) with kernel matching stride to embed video/image patches [python/freetoken/models/glm5_next/vision.py:26-36]().
- **Vision Attention & Blocks**: Applies pre-RMSNorm attention layers with `q`/`k` normalization and 2D rotary position embeddings (RoPE), followed by clamped-SwiGLU MLPs [python/freetoken/models/glm5_next/vision.py:38-75]().
- **Downsample & Merger (`Glm5NextVisionPatchMerger`)**: Downsamples with a 2x2 `Conv2d` (`spatial_merge_size = 2`) and merges via LayerNorm, GELU, and clamped SwiGLU to match the text hidden size [python/freetoken/models/glm5_next/vision.py:77-99]().
- **Host Weight Streaming**: Supports offloading/streaming vision block weights via `BlockWeightStreamer` when `mode == "host"` [python/freetoken/models/glm5_next/vision.py:104-117]().

*Sources: `python/freetoken/models/glm5_next/vision.py:1-137`, `python/freetoken/mm/processors/glm5_next.py:1-76`, `tests/models/test_glm5_next_vision.py:1-57`*

---

## Weight Loading and Quantization Pipeline

Weights are loaded under the multimodal wrapper layout (`model.language_model.*` -> `model.*`) [python/freetoken/models/glm5_next/weight.py:3-47]().

### Quantization Formats
- **NVFP4 ModelOpt**: Supported via `_NVFP4_SOURCE_SPEC`, loading expert weights, scale factors, and global scale factors [python/freetoken/models/glm5_next/weight.py:58-68]().
- **Compressed-Tensors NVFP4**: Supported via `_NVFP4_CT_SOURCE_SPEC`, handling packed weights (`weight_packed`) and reciprocal global scales [python/freetoken/models/glm5_next/weight.py:74-85]().
- **Block-FP8**: Supports DeepSeek-style 128x128 block-fp8 weights with `weight_scale_inv` tensors [python/freetoken/models/glm5_next/config.py:101-118](), [python/freetoken/models/glm5_next/weight.py:97-112]().
- **FP32 Exemptions**: Tensors such as `A_log`, `dt_bias`, mHC weights (`hc_*`), indexer absolute position embeddings (APE), and router correction biases are kept in `fp32` [python/freetoken/models/glm5_next/weight.py:19-21](), [python/freetoken/models/glm5_next/weight.py:134-136]().

### Natural Language to Code Mapping: Weight Ingest & Quantization

```mermaid
graph TD
    CKPT["Hugging Face Checkpoint<br/>(safetensors / model.language_model.*)"] --> Loader["freetoken.models.glm5_next.weight<br/>[python/freetoken/models/glm5_next/weight.py:1]()"]
    
    Loader --> DetectQuant{"Detect Quantization Config<br/>[python/freetoken/models/glm5_next/weight.py:88]()"}
    
    DetectQuant -->|ModelOpt NVFP4| OptSpec["_NVFP4_SOURCE_SPEC<br/>[python/freetoken/models/glm5_next/weight.py:60]()"]
    DetectQuant -->|Compressed-Tensors| CTSpec["_NVFP4_CT_SOURCE_SPEC<br/>[python/freetoken/models/glm5_next/weight.py:74]()"]
    DetectQuant -->|Block-FP8 / BF16| DefaultSpec["_proj / _iter_kda_layer<br/>[python/freetoken/models/glm5_next/weight.py:104,118]()"]

    OptSpec --> Bank["OffloadMoeCache / ExpertBank"]
    CTSpec --> Bank
    DefaultSpec --> ModelSpace["Model Tensors (model.layers.*)<br/>[python/freetoken/models/glm5_next/weight.py:9]()"]
    Bank --> ModelSpace
```
*Sources: `python/freetoken/models/glm5_next/weight.py:1-153`, `python/freetoken/models/glm5_next/config.py:101-118`*

---

# Page: Qwen Family Models (Qwen2/3, Qwen3-MoE, Qwen3.5-MoE, Qwen3-VL)

# Qwen Family Models (Qwen2/3, Qwen3-MoE, Qwen3.5-MoE, Qwen3-VL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/engine/engine.py](python/freetoken/engine/engine.py)
- [python/freetoken/layers/quantization/configs/base.py](python/freetoken/layers/quantization/configs/base.py)
- [python/freetoken/layers/quantization/configs/modelopt.py](python/freetoken/layers/quantization/configs/modelopt.py)
- [python/freetoken/models/qwen3/model.py](python/freetoken/models/qwen3/model.py)
- [python/freetoken/models/qwen3_5_moe/model.py](python/freetoken/models/qwen3_5_moe/model.py)
- [python/freetoken/models/qwen3_5_moe/weight.py](python/freetoken/models/qwen3_5_moe/weight.py)
- [python/freetoken/models/qwen3_moe/model.py](python/freetoken/models/qwen3_moe/model.py)
- [python/freetoken/models/qwen3_vl/model.py](python/freetoken/models/qwen3_vl/model.py)
- [python/freetoken/utils/hf.py](python/freetoken/utils/hf.py)
- [tests/models/test_quant_config.py](tests/models/test_quant_config.py)
- [tests/models/test_qwen3_5_moe_weight.py](tests/models/test_qwen3_5_moe_weight.py)

</details>



This page details the architectural implementation, quantization support, and weight-loading strategies for the Qwen family of models within FreeToken. This includes dense Qwen2/Qwen3 variants, Qwen3-MoE, hybrid Qwen3.5-MoE (utilizing compressed-tensors, modelopt mixed precision, and FP8 per-tensor kernels), and the Qwen3-VL multimodal variant.

---

## 1. Qwen2 and Qwen3 Dense and MoE Architectures

The dense and MoE variants of Qwen2 and Qwen3 share a standard decoder-only transformer blueprint implemented across `python/freetoken/models/qwen3/model.py` and `python/freetoken/models/qwen3_moe/model.py`.

### Core Classes and Data Flow
*   `Qwen3ForCausalLM`: Entry point for standard dense models, wrapping `Qwen3Model` and `ParallelLMHead` [python/freetoken/models/qwen3/model.py:69-82]().
*   `Qwen3DecoderLayer`: Implements pre-norm transformer blocks combining `Qwen3Attention` (with QK-normalization) and `Qwen3MLP` separated by `RMSNormFused` layers [python/freetoken/models/qwen3/model.py:18-41]().
*   `Qwen3MoeForCausalLM`: Entry point for sparse mixture-of-experts variants, replacing standard MLPs with `Qwen3MoeMLP` inside `Qwen3DecoderLayer` [python/freetoken/models/qwen3_moe/model.py:19-42,70-83]().

**Diagram: Qwen3 Dense and MoE Layer Execution**
```mermaid
graph TD
    Input["input_ids"] --> Embed["VocabParallelEmbedding"]
    Embed --> LayerLoop["Qwen3Model.layers (OPList)"]
    
    subgraph Qwen3DecoderLayer["Qwen3DecoderLayer"]
        LayerLoop --> Norm1["RMSNormFused.forward"]
        Norm1 --> Attn["Qwen3Attention / Qwen3MoeAttention"]
        Attn --> Norm2["RMSNormFused.forward"]
        Norm2 --> MLP["Qwen3MLP / Qwen3MoeMLP"]
        MLP --> Residual["Add Residual"]
    end
    
    Residual --> FinalNorm["RMSNormFused.forward"]
    FinalNorm --> Head["ParallelLMHead.forward"]
    Head --> Logits["Logits Output"]
```
*Sources: [python/freetoken/models/qwen3/model.py:18-67](), [python/freetoken/models/qwen3_moe/model.py:19-42]*

---

## 2. Qwen3.5-MoE and Hybrid Dense/MoE Architecture

Qwen3.5-MoE and related 3.6/3.8 iterations incorporate hybrid architectures mixing linear attention (`Qwen3_5GatedDeltaNet`) with standard full attention, paired with Gemma-style normalization (`GemmaRMSNorm`) [python/freetoken/models/qwen3_5_moe/model.py:27-75]().

### Subsystem Components
*   `Qwen3_5DecoderLayer`: Manages conditional routing between `Qwen3_5GatedDeltaNet` (for linear attention layers) and `Qwen3_5Attention` (for full attention layers) [python/freetoken/models/qwen3_5_moe/model.py:34-51]().
*   `Qwen3_5MoE` / `Qwen3_5DenseMLP`: Dynamically resolves whether a layer contains routed experts or standard SwiGLU dense activations based on `config.moe_enabled` [python/freetoken/models/qwen3_5_moe/model.py:54-58]().
*   `GemmaRMSNorm`: Implements RMS normalization with `(1 + weight)` scaling factors [python/freetoken/models/qwen3_5_moe/model.py:59-60]().

**Diagram: Qwen3.5 Hybrid Block Execution**
```mermaid
graph TD
    Hidden["hidden_states"] --> InputNorm["GemmaRMSNorm.forward_add_residual"]
    InputNorm --> IsLinear{"config.is_linear_layer(layer_id)"}
    
    IsLinear -- "True" --> GDN["Qwen3_5GatedDeltaNet.forward"]
    IsLinear -- "False" --> Attn["Qwen3_5Attention.forward"]
    
    GDN --> PostNorm["GemmaRMSNorm.forward_add_residual"]
    Attn --> PostNorm
    
    PostNorm --> MoECheck{"config.moe_enabled"}
    MoECheck -- "True" --> MoE["Qwen3_5MoE.forward"]
    MoECheck -- "False" --> Dense["Qwen3_5DenseMLP.forward"]
    
    MoE --> Out["Layer Output"]
    Dense --> Out
```
*Sources: [python/freetoken/models/qwen3_5_moe/model.py:27-75]*

---

## 3. Multimodal Qwen3-VL and Qwen3.5-VL Variant

Multimodal integration for the Qwen family is handled via vision mixer mixins and dedicated vision transformer towers [python/freetoken/models/qwen3_vl/model.py:1-74]().

### Multimodal Pipeline Elements
*   `Qwen3VLForConditionalGeneration` / `Qwen3VLMoeForConditionalGeneration`: Subclass `QwenVLVisionMixin` alongside causal language model backbones, instantiating `Qwen3VLVisionModel` when `config.is_multimodal` is active [python/freetoken/models/qwen3_vl/model.py:58-74]().
*   `Qwen3VLTextModel` / `Qwen3VLMoeTextModel`: Override standard text generation passes to invoke `deepstack_add` when `batch.mm_embeds` is populated [python/freetoken/models/qwen3_vl/model.py:26-55]().
*   `deepstack_add`: In-place function appending DeepStack visual representations onto specified column segments of token embedding rows [python/freetoken/models/qwen3_vl/model.py:18-24]().

**Diagram: Qwen3-VL Multimodal Text-Vision Flow**
```mermaid
graph TD
    InputIDs["input_ids"] --> Embed["VocabParallelEmbedding"]
    BatchData["Batch.mm_embeds / mm_rows"] --> DeepStack["deepstack_add()"]
    
    Embed --> LayerIter["Decoder Layers Loop"]
    LayerIter --> LayerForward["Qwen3DecoderLayer.forward"]
    LayerForward --> LevelCheck{"level < _deepstack_levels"}
    
    LevelCheck -- "True" --> DeepStack
    LevelCheck -- "False" --> NextLayer["Next Layer / Final Norm"]
    DeepStack --> NextLayer
    
    NextLayer --> Head["ParallelLMHead.forward"]
```
*Sources: [python/freetoken/models/qwen3_vl/model.py:18-40]*

---

## 4. Weight Loading, Quantization Formats, and Dequantization

FreeToken supports flexible quantization schemes including ModelOpt mixed precision, compressed-tensors, and NVFP4/FP8 per-tensor kernels.

### Quantization Config Resolution
*   `ModelOptConfig`: Inherits from `QuantConfig`, extracting quantization algorithms (`quant_algo`, `MIXED_PRECISION`) and module exclusions from checkpoint configurations [python/freetoken/layers/quantization/configs/modelopt.py:13-55]().
*   `_DenseReader`: Orchestrates tensor mapping for dense layers, collecting scales and weights to target specific module schemes [python/freetoken/models/qwen3_5_moe/weight.py:110-137]().
*   `_dequant_nvfp4`: Converts packed NVFP4 tensors on CUDA back to `torch.bfloat16` when native kernels are bypassed or target execution requires materialization [python/freetoken/models/qwen3_5_moe/weight.py:83-93]().

**Diagram: Weight Loading and Quantization Resolution**
```mermaid
graph TD
    Config["HuggingFace Config & Quantization Config"] --> Detect{"QuantConfig.from_hf()"}
    
    Detect -->|ModelOpt / Compressed-Tensors| ModelOptClass["ModelOptConfig"]
    Detect -->|No Quantization| NoQuant["NoQuantConfig"]
    
    ModelOptClass --> Reader["_DenseReader"]
    Reader --> SchemeCheck{"scheme.kind"}
    
    SchemeCheck -->|NVFP4| NVFP4Dequant["_dequant_nvfp4()"]
    SchemeCheck -->|FP8 Tensors| FP8Dequant["FP8 Scaling & Conversion"]
    SchemeCheck -->|BF16 / Unquantized| DirectLoad["Direct State Loading"]
    
    NVFP4Dequant --> StateDict["Model State Dict"]
    FP8Dequant --> StateDict
    DirectLoad --> StateDict
```
*Sources: [python/freetoken/layers/quantization/configs/base.py:96-112](), [python/freetoken/layers/quantization/configs/modelopt.py:13-38](), [python/freetoken/models/qwen3_5_moe/weight.py:83-137]*

---
*Sources: [python/freetoken/models/qwen3/model.py:1-90](), [python/freetoken/models/qwen3_moe/model.py:1-91](), [python/freetoken/models/qwen3_5_moe/model.py:1-139](), [python/freetoken/models/qwen3_vl/model.py:1-80](), [python/freetoken/layers/quantization/configs/modelopt.py:1-80](), [python/freetoken/models/qwen3_5_moe/weight.py:1-137]*

---

# Page: Qwen3.8-Flash-Next (qwen4_exp) Model

# Qwen3.8-Flash-Next (qwen4_exp) Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/checkpoint/convert.py](python/freetoken/checkpoint/convert.py)
- [python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp](python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp)
- [python/freetoken/models/blocks.py](python/freetoken/models/blocks.py)
- [python/freetoken/models/qwen4_exp/__init__.py](python/freetoken/models/qwen4_exp/__init__.py)
- [python/freetoken/models/qwen4_exp/config.py](python/freetoken/models/qwen4_exp/config.py)
- [python/freetoken/models/qwen4_exp/model.py](python/freetoken/models/qwen4_exp/model.py)
- [python/freetoken/models/qwen4_exp/ple.py](python/freetoken/models/qwen4_exp/ple.py)
- [python/freetoken/models/qwen4_exp/ple_disk.py](python/freetoken/models/qwen4_exp/ple_disk.py)
- [python/freetoken/models/qwen4_exp/weight.py](python/freetoken/models/qwen4_exp/weight.py)
- [python/freetoken/server/args.py](python/freetoken/server/args.py)
- [setup.py](setup.py)
- [tests/models/qwen4_exp/common.py](tests/models/qwen4_exp/common.py)
- [tests/models/qwen4_exp/test_config.py](tests/models/qwen4_exp/test_config.py)
- [tests/models/qwen4_exp/test_ple_disk.py](tests/models/qwen4_exp/test_ple_disk.py)
- [tests/models/qwen4_exp/test_skeleton.py](tests/models/qwen4_exp/test_skeleton.py)
- [tests/models/qwen4_exp/test_weight.py](tests/models/qwen4_exp/test_weight.py)
- [tests/models/qwen4_exp/test_weight_ckpt.py](tests/models/qwen4_exp/test_weight_ckpt.py)

</details>



The `qwen4_exp` model family, representing Qwen3.8-Flash-Next, introduces a high-throughput architecture optimized for long-context reasoning. It utilizes a 4-stream hyper-connection residual backbone, a Per-Layer Embedding (PLE) n-gram system with an optional disk-backed store, and a hybrid attention mechanism combining GatedDeltaNet (GDN) and Qwen Sparse Attention (QSA) `[python/freetoken/models/qwen4_exp/__init__.py:1-10]()`.

## 1. Architecture Overview and Scope

Qwen3.8-Flash-Next consists of 48 decoder layers organized into 4-stream residual blocks. The model alternates between linear attention (GDN) and compressed-sparse attention (QSA) `[python/freetoken/models/qwen4_exp/config.py:107-120]`, while incorporating specialized modules for n-gram embedding lookups and NVFP4 routed experts.

| Component | Specification | Sources |
| :--- | :--- | :--- |
| **Residual Streams** | 4 parallel streams (`hc_count=4`) | `[python/freetoken/models/qwen4_exp/config.py:24-25]()` |
| **GDN Layers** | 36 layers (Linear Gated Delta Net) | `[python/freetoken/models/qwen4_exp/config.py:184-184]()` |
| **QSA Layers** | 12 layers (Qwen Sparse Attention) | `[python/freetoken/models/qwen4_exp/config.py:183-183]()` |
| **PLE Table** | 47.7 GiB FP8 UVA / Disk-backed store | `[python/freetoken/models/qwen4_exp/weight.py:55-61]`, `[python/freetoken/models/qwen4_exp/ple_disk.py:1-4]()` |
| **MoE Experts** | 512 Routed (NVFP4/FP8) + 1 Gated Shared Expert | `[python/freetoken/models/qwen4_exp/config.py:39-42]`, `[python/freetoken/models/qwen4_exp/moe.py]()` |

### Natural Language Space to Code Entity Space: Residual Block
The following diagram maps the mathematical flow of the 4-stream residual block to the `Qwen4ExpDecoderLayer` implementation.

```mermaid
graph TD
    subgraph "Qwen4ExpDecoderLayer [python/freetoken/models/qwen4_exp/model.py]"
        R_in["Residual Streams R [T, 4*hidden]"] --> PleCheck["PLELayer Check (layer_id == 1)"]
        PleCheck --> Mix1["attn_hc.mix (GatedResidual)"]
        Mix1 --> Attn["GDN (Qwen4ExpGatedDeltaNet) OR QSA (Qwen4ExpAttention)"]
        Attn --> Comb1["attn_hc.combine (GatedResidual)"]
        Comb1 --> Mix2["mlp_hc.mix (GatedResidual)"]
        Mix2 --> MoE["Qwen4ExpMoE (512 routed + shared experts)"]
        MoE --> Comb2["mlp_hc.combine (GatedResidual)"]
        Comb2 --> R_out["Updated Streams R'"]
    end
```
**Sources:** `[python/freetoken/models/qwen4_exp/__init__.py:3-5]`, `[python/freetoken/models/qwen4_exp/model.py:58-87]()`.

---

## 2. Hyper-Connection (HC) & Residuals

The "Hyper-Connection" architecture replaces standard additive residuals with a gated mixing and combination strategy across 4 parallel hidden-state streams (`hc_count=4`) `[python/freetoken/models/qwen4_exp/config.py:24-26]`.

*   **`GatedResidual` Mix**: Fuses the streams into a block input and generates low-rank projection weights along with optional block-injection features (`input_mix_weight_down_block_inject`) `[python/freetoken/models/qwen4_exp/weight.py:78-81]()`.
*   **Combine**: Injects the block output back into the 4 residual streams using learnable weights and normalization (`hc_norm`) `[python/freetoken/models/qwen4_exp/model.py:58-87]()`.

**Sources:** `[python/freetoken/models/qwen4_exp/hc.py]`, `[python/freetoken/models/qwen4_exp/model.py:58-87]`, `[python/freetoken/models/qwen4_exp/weight.py:78-84]()`.

---

## 3. Per-Layer Embedding (PLE) and Disk Store

The Per-Layer Embedding (PLE) system enhances token representations using an n-gram table (up to 3-gram) that can be pinned in host UVA memory or streamed dynamically via a disk-backed store `[python/freetoken/models/qwen4_exp/ple_disk.py:1-4]()`.

*   **PLE State Spec**: The n-gram state relies on per-request slot states managed in the `LinearStatePool`:
    *   `ple_conv`: Dilated depthwise convolution left context (`ple_conv_state_len`) `[python/freetoken/models/qwen4_exp/config.py:78-88]()`.
    *   `ple_ngram_ctx`: Last `ngram_size-1` token IDs, tracking sequence boundaries (`ngram_boundary_token_id`) `[python/freetoken/models/qwen4_exp/config.py:89-96]()`.
*   **Disk Store (`DiskRowTable`)**: When configured with `--ple-backend disk`, `DiskRowTable` hashes n-gram windows on-the-fly and batch-reads rows from the checkpoint's FP8 shard tensors (`ngram_embedding.shard_<i>.weight`) into pinned staging buffers `[python/freetoken/models/qwen4_exp/ple_disk.py:1-4, 59-143]()`.

**Sources:** `[python/freetoken/models/qwen4_exp/ple.py]`, `[python/freetoken/models/qwen4_exp/ple_disk.py:1-143]`, `[python/freetoken/models/qwen4_exp/config.py:78-96]()`.

---

## 4. QSA (Qwen Sparse Attention)

QSA is a compressed-block sparse attention mechanism applied in selected layers (e.g., 12 out of 48 layers) `[python/freetoken/models/qwen4_exp/config.py:172-181]()`.

*   **Indexer Geometry**: The indexer projects queries and keys (`index_qk_proj`) using `index_head_dim` and `indexer_compress_ratio` (`index_ratio=4`) to score token blocks `[python/freetoken/models/qwen4_exp/config.py:172-181]()`.
*   **`QSAKVCache`**: Manages compressed index keys (`cmp_k_cache`) and a pending ring buffer for uncommitted token windows `[python/freetoken/models/qwen4_exp/__init__.py:9]()`.

### Code Entity Space: QSA Data Flow
```mermaid
graph LR
    subgraph "QSA Backend [python/freetoken/attention/qsa_sparse.py]"
        Input["QSAIndexerInputs (q, k, weights)"] --> Norm["indexer.q_layernorm & k_layernorm"]
        Norm --> Pool["Compressed Group Pooling"]
        Pool --> Slab["QSAKVCache.cmp_k_cache"]
        Slab --> Score["Block Scoring & Top-K Selection"]
        Score --> Attend["Sparse Paged Attention Execution"]
    end
```
**Sources:** `[python/freetoken/models/qwen4_exp/attention.py]`, `[python/freetoken/models/qwen4_exp/__init__.py:9]`, `[python/freetoken/models/qwen4_exp/config.py:172-181]()`.

---

## 5. GatedDeltaNet (GDN) Linear Attention

GDN provides linear-complexity recurrent attention across 36 layers of the decoder stack `[python/freetoken/models/qwen4_exp/config.py:184-184]()`.

*   **Mixer Construction**: Built via `build_linear_mixer`, instantiating `Qwen4ExpGatedDeltaNet` with configurable key/value head counts, convolution kernel dimensions, and output gating (`output_gate="sigmoid"` or `"silu"`) `[python/freetoken/models/qwen4_exp/model.py:38-55]()`.
*   **State Integration**: Integrates with the engine's recurrent and convolutional state pools (`LinearStatePool`) for prefix-caching and state restoration.

**Sources:** `[python/freetoken/models/qwen4_exp/model.py:38-55]`, `[python/freetoken/models/qwen4_exp/gdn.py]()`.

---

## 6. NVFP4 Routed Experts and MoE Subsystem

The MoE subsystem consists of 512 routed experts and one gated shared expert per layer `[python/freetoken/models/qwen4_exp/config.py:39-42]()`.

*   **NVFP4 Expert Spec**: Routed experts utilize the NVIDIA modelopt layout (`_EXPERT_KEY_RE`), mapping `gate_proj`, `up_proj`, and `down_proj` along with their respective weight scales (`weight_scale`, `weight_scale_2`, `input_scale`) `[python/freetoken/models/qwen4_exp/weight.py:38-51]()`.
*   **Shared Expert**: Controlled by a per-token gating mechanism (`shared_expert_gate`) running alongside the sparse routing block `[python/freetoken/tests/models/qwen4_exp/test_weight.py:82-86]()`.

**Sources:** `[python/freetoken/models/qwen4_exp/moe.py]`, `[python/freetoken/models/qwen4_exp/weight.py:38-54]`, `[python/freetoken/models/qwen4_exp/config.py:39-42]()`.

---

## 7. FP8/NVFP4 Weight-Loading Pipeline

The model checkpoint loading pipeline (`python/freetoken/models/qwen4_exp/weight.py`) handles dense weights, NVFP4 expert sources, and the large PLE n-gram table.

*   **`_DenseFuser`**: Concatenates checkpoint projection parts into merged engine buffers (e.g., GDN `in_proj_qkv` / `in_proj_z`, attention `qkv_proj`) while handling block-scale quantization suffixes (`_KIND_SUFFIXES`) `[python/freetoken/models/qwen4_exp/weight.py:108-146]()`.
*   **Zero-Centered Norms**: Certain normalization weights (such as `.hc_norm.weight`, `.self_attn.q_norm.weight`, etc.) are loaded raw (`_ZERO_CENTERED_NORM_SUFFIXES`) because models like GroupedPlusOneRMSNorm apply `(1+w)` dynamically in FP32 at runtime `[python/freetoken/models/qwen4_exp/weight.py:63-76]()`.
*   **PLE Table Loading**: `load_ple_table` concatenates the 128 checkpoint shards into a single pinned `HostBank` structure `[python/freetoken/models/qwen4_exp/weight.py:1-10]()`.

**Sources:** `[python/freetoken/models/qwen4_exp/weight.py:1-146]()`.

---

# Page: MiniMax-M3, MiniMax-M2.5, Muse-Glimmer, and Gemma4 Models

# MiniMax-M3, MiniMax-M2.5, Muse-Glimmer, and Gemma4 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/attention/m3_sparse.py](python/freetoken/attention/m3_sparse.py)
- [python/freetoken/mm/processors/minimax_m3.py](python/freetoken/mm/processors/minimax_m3.py)
- [python/freetoken/mm/processors/muse_glimmer.py](python/freetoken/mm/processors/muse_glimmer.py)
- [python/freetoken/models/config.py](python/freetoken/models/config.py)
- [python/freetoken/models/gemma4/attention.py](python/freetoken/models/gemma4/attention.py)
- [python/freetoken/models/gemma4/config.py](python/freetoken/models/gemma4/config.py)
- [python/freetoken/models/gemma4/model.py](python/freetoken/models/gemma4/model.py)
- [python/freetoken/models/gemma4/vision.py](python/freetoken/models/gemma4/vision.py)
- [python/freetoken/models/minimax_m3/__init__.py](python/freetoken/models/minimax_m3/__init__.py)
- [python/freetoken/models/minimax_m3/config.py](python/freetoken/models/minimax_m3/config.py)
- [python/freetoken/models/minimax_m3/model.py](python/freetoken/models/minimax_m3/model.py)
- [python/freetoken/models/minimax_m3/vision.py](python/freetoken/models/minimax_m3/vision.py)
- [python/freetoken/models/minimax_m3/weight.py](python/freetoken/models/minimax_m3/weight.py)
- [python/freetoken/models/muse_glimmer/__init__.py](python/freetoken/models/muse_glimmer/__init__.py)
- [python/freetoken/models/muse_glimmer/config.py](python/freetoken/models/muse_glimmer/config.py)
- [python/freetoken/models/muse_glimmer/model.py](python/freetoken/models/muse_glimmer/model.py)
- [python/freetoken/models/muse_glimmer/vision.py](python/freetoken/models/muse_glimmer/vision.py)
- [python/freetoken/models/muse_glimmer/weight.py](python/freetoken/models/muse_glimmer/weight.py)
- [python/freetoken/scheduler/mm.py](python/freetoken/scheduler/mm.py)
- [python/freetoken/scheduler/prefill.py](python/freetoken/scheduler/prefill.py)
- [tests/models/test_minimax_m3.py](tests/models/test_minimax_m3.py)
- [tests/models/test_muse_glimmer.py](tests/models/test_muse_glimmer.py)

</details>



This section details the architecture and implementation of the **MiniMax-M3**, **MiniMax-M2.5**, **Muse-Glimmer**, and **Gemma4** model families within FreeToken.

## 1. MiniMax-M3 and M2.5 Architecture

MiniMax-M3 is a hybrid dense/sparse Mixture-of-Experts (MoE) model characterized by block-sparse attention (BSA) in its trailing layers and a combination of MXFP8 and NVFP4 quantization schemes. MiniMax-M2.5 utilizes a similar MoE structure but is primarily served in NVFP4 dense MoE format.

### 1.1 Attention Mechanism: Block-Sparse (BSA)

MiniMax-M3 uses Grouped-Query Attention (GQA) across all layers, but introduces block-sparse selection for the sparse layers [tests/models/test_minimax_m3.py:65-76]().
*   **Dense Layers**: Leading layers (typically the first 3) attend to the full history [tests/models/test_minimax_m3.py:28-29]().
*   **Sparse Layers**: Trailing layers utilize a sparse indexer to select the top-K blocks of keys/values to attend to [tests/models/test_minimax_m3.py:65-70]().
*   **Implementation**: FreeToken declares an attention group of type `AttnType.BSA` [python/freetoken/models/minimax_m3/config.py:158](). This resolves to the `BSAKVCache`, which maintains standard paged GQA K/V pools alongside an index-key slab [python/freetoken/attention/m3_sparse.py:6-7](). The `M3SparseAttnBackend` handles both dense and sparse layers, delegating dense layers to a wrapped `FULL` backend [python/freetoken/attention/m3_sparse.py:6-12]().

### 1.2 Quantization and MoE Backends

MiniMax-M3 and M2.5 utilize multi-format quantization strategies:
*   **Resident Weights**: Dense projections (QKV, MLP) in MiniMax-M3 are natively **MXFP8** (W8A16) in the checkpoint [python/freetoken/models/minimax_m3/weight.py:9-12](). The `_read_proj` function handles loading MXFP8 weights and their `weight_scale_inv` [python/freetoken/models/minimax_m3/weight.py:92-112]().
*   **Routed Experts**: Experts are typically **NVFP4** (W4A16) [python/freetoken/models/minimax_m3/weight.py:14-16](). The `Nvfp4ExpertSourceSpec` defines how to extract expert weights from the checkpoint [python/freetoken/models/minimax_m3/weight.py:44-55]().
*   **Activation**: The models use `swigluoai` activation, which carries per-model `act_alpha` and `act_limit` scalars (e.g., alpha=1.702, limit=7.0) [tests/models/test_minimax_m3.py:52-54]().

### 1.3 MiniMax-M3 Vision Tower

MiniMax-M3 includes a vision tower for multimodal capabilities. The vision tower weights are loaded separately by `_iter_vision` [python/freetoken/models/minimax_m3/weight.py:6-7](). The vision tower itself is a `MiniMaxM3VisionModel` [python/freetoken/models/minimax_m3/model.py:123](), and its configuration is parsed by `parse_vision_config` [python/freetoken/models/minimax_m3/config.py:66-89](). The vision tower's attention QKV projections are fused during loading [python/freetoken/models/minimax_m3/weight.py:151-153]().

### 1.4 MiniMax-M3 Component Mapping

The following diagram bridges the high-level MiniMax-M3 concepts to the specific code entities.

```mermaid
graph TD
    subgraph "Natural Language / Concept Space"
        A["Block-Sparse Attention (BSA)"]
        B["MXFP8 Resident Weights"]
        C["NVFP4 Routed Experts"]
        D["swigluoai Activation"]
        E["Vision Tower"]
    end

    subgraph "Code Entity Space"
        A --> A1["AttnType.BSA (freetoken.models.minimax_m3.config)"]
        A --> A2["M3SparseAttnBackend (freetoken.attention.m3_sparse)"]
        A --> A3["BSAKVCache (freetoken.attention.m3_sparse)"]
        B --> B1["_read_proj (freetoken.models.minimax_m3.weight)"]
        B --> B2["mxfp8_dequant (freetoken.kernel.triton.mxfp8_linear)"]
        C --> C1["Nvfp4ExpertSourceSpec (freetoken.models.minimax_m3.weight)"]
        C --> C2["MoEConfig (freetoken.layers.quantization)"]
        D --> D1["swigluoai (freetoken.models.minimax_m3.config)"]
        E --> E1["MiniMaxM3VisionModel (freetoken.models.minimax_m3.vision)"]
        E --> E2["_iter_vision (freetoken.models.minimax_m3.weight)"]
        E --> E3["parse_vision_config (freetoken.models.minimax_m3.config)"]
    end
```
**Sources:**
*   [python/freetoken/models/minimax_m3/config.py:158]()
*   [python/freetoken/attention/m3_sparse.py:6-12]()
*   [python/freetoken/models/minimax_m3/weight.py:9-12]()
*   [python/freetoken/models/minimax_m3/weight.py:92-112]()
*   [python/freetoken/models/minimax_m3/weight.py:14-16]()
*   [python/freetoken/models/minimax_m3/weight.py:44-55]()
*   [tests/models/test_minimax_m3.py:52-54]()
*   [python/freetoken/models/minimax_m3/model.py:123]()
*   [python/freetoken/models/minimax_m3/weight.py:6-7]()
*   [python/freetoken/models/minimax_m3/config.py:66-89]()
*   [python/freetoken/models/minimax_m3/weight.py:151-153]()

## 2. Muse-Glimmer Architecture

Muse-Glimmer is a 30B parameter model featuring a hybrid attention structure that alternates between Sliding Window Attention (SWA) and Full Attention, often deployed in NVFP4 via `compressed-tensors` [python/freetoken/models/muse_glimmer/weight.py:85-86]().

### 2.1 Hybrid Attention Structure

Muse-Glimmer layers alternate between SWA and Full Attention [python/freetoken/models/muse_glimmer/config.py:112-114]().
*   **SWA Layers**: Use a sliding window and standard RoPE [python/freetoken/models/muse_glimmer/config.py:119-125]().
*   **Full Attention Layers**: These are "NoPE" (No Positional Embeddings) layers where the RoPE base is set to `0.0`, signaling the attention module to skip RoPE application [python/freetoken/models/muse_glimmer/config.py:126-135]().
*   **Cache Management**: The model utilizes `HybridSWAKVCache` to manage the mixed requirements of sliding window and full history layers [python/freetoken/models/muse_glimmer/config.py:134-135]().

### 2.2 Normalization and Sandwich Blocks

*   **Gemma-style Norms**: The model uses "centered" (1+w) RMSNorms. The `GemmaPlusOneRMSNorm` class implements this by adding 1.0 to the weights in FP32 to maintain precision [python/freetoken/models/muse_glimmer/model.py:70-73]().
*   **Sandwich Block**: The decoder layer is a sandwich configuration: `residual = x + post_attn_norm(attn(pre_attn_norm(x)))` followed by a similar MLP block [python/freetoken/models/muse_glimmer/model.py:77-85]().
*   **QK Norm**: Per-head weightless RMSNorm is applied to Q and K. The `qk_scale_factor` is folded into the attention softmax scale (`attn_sm_scale`) [python/freetoken/models/muse_glimmer/config.py:139-142]().

### 2.3 Muse-Glimmer Vision Tower

Muse-Glimmer also supports a vision tower, implemented by `MuseGlimmerVisionModel` [python/freetoken/models/muse_glimmer/model.py:164](). The vision configuration is parsed by `parse_vision_config` [python/freetoken/models/muse_glimmer/config.py:45-79](). Similar to MiniMax-M3, vision QKV projections are fused during weight loading [python/freetoken/models/muse_glimmer/weight.py:57-68]().

### 2.4 Muse-Glimmer Component Mapping

The following diagram maps Muse-Glimmer architectural features to their implementation classes.

```mermaid
graph TD
    subgraph "Natural Language / Concept Space"
        F["Sliding Window Attention (SWA)"]
        G["NoPE Full Attention"]
        H["(1+w) Centered RMSNorm"]
        I["NVFP4 (W4A16) Compressed-Tensors"]
        J["Vision Tower"]
    end

    subgraph "Code Entity Space"
        F --> F1["SWAAttentionGroupConfig (freetoken.models.muse_glimmer.config)"]
        F --> F2["HybridSWAKVCache (freetoken.models.muse_glimmer.config)"]
        G --> G1["FullAttentionGroupConfig (freetoken.models.muse_glimmer.config)"]
        G --> G2["base=0.0 (freetoken.models.muse_glimmer.config)"]
        H --> H1["GemmaPlusOneRMSNorm (freetoken.models.muse_glimmer.model)"]
        I --> I1["_iter_weights_compressed_tensors (freetoken.models.muse_glimmer.weight)"]
        I --> I2["nvfp4_parts_ct (freetoken.models.loader)"]
        J --> J1["MuseGlimmerVisionModel (freetoken.models.muse_glimmer.vision)"]
        J --> J2["_vision_tensors (freetoken.models.muse_glimmer.weight)"]
        J --> J3["parse_vision_config (freetoken.models.muse_glimmer.config)"]
    end
```
**Sources:**
*   [python/freetoken/models/muse_glimmer/config.py:112-114]()
*   [python/freetoken/models/muse_glimmer/config.py:119-125]()
*   [python/freetoken/models/muse_glimmer/config.py:126-135]()
*   [python/freetoken/models/muse_glimmer/config.py:134-135]()
*   [python/freetoken/models/muse_glimmer/model.py:70-73]()
*   [python/freetoken/models/muse_glimmer/model.py:77-85]()
*   [python/freetoken/models/muse_glimmer/config.py:139-142]()
*   [python/freetoken/models/muse_glimmer/model.py:164]()
*   [python/freetoken/models/muse_glimmer/config.py:45-79]()
*   [python/freetoken/models/muse_glimmer/weight.py:57-68]()
*   [python/freetoken/models/muse_glimmer/weight.py:85-86]()

## 3. Gemma4 Architecture

Gemma4 is a model family with specific attention, vision, and configuration details.

### 3.1 Attention and KV Cache

Gemma4 uses a standard `FullAttentionGroupConfig` [python/freetoken/models/gemma4/config.py:100](). It supports a `sliding_window` parameter, which can be configured in the `ModelConfig` [python/freetoken/models/gemma4/config.py:101](). The `Gemma4Attention` class implements the attention mechanism [python/freetoken/models/gemma4/attention.py:1-10]().

### 3.2 Vision Tower

Gemma4 includes a vision tower, `Gemma4VisionModel` [python/freetoken/models/gemma4/model.py:148](). The vision configuration is parsed by `parse_vision_config` [python/freetoken/models/gemma4/config.py:45-79](). The `MMProcessor` for Gemma4 handles image placeholder expansion and grid computation [python/freetoken/mm/processors/gemma4.py:1-10]().

### 3.3 Configuration

The `parse_config` function in `freetoken.models.gemma4.config` handles the model's specific configuration, including `num_qo_heads`, `num_kv_heads`, `head_dim`, `hidden_size`, `vocab_size`, `intermediate_size`, `hidden_act`, `rms_norm_eps`, and `tie_word_embeddings` [python/freetoken/models/gemma4/config.py:82-115]().

### 3.4 Gemma4 Component Mapping

```mermaid
graph TD
    subgraph "Natural Language / Concept Space"
        K["Full Attention"]
        L["Vision Tower"]
        M["Model Configuration"]
    end

    subgraph "Code Entity Space"
        K --> K1["FullAttentionGroupConfig (freetoken.models.gemma4.config)"]
        K --> K2["Gemma4Attention (freetoken.models.gemma4.attention)"]
        L --> L1["Gemma4VisionModel (freetoken.models.gemma4.vision)"]
        L --> L2["parse_vision_config (freetoken.models.gemma4.config)"]
        L --> L3["Gemma4MMProcessor (freetoken.mm.processors.gemma4)"]
        M --> M1["parse_config (freetoken.models.gemma4.config)"]
        M --> M2["ModelConfig (freetoken.models.config)"]
    end
```
**Sources:**
*   [python/freetoken/models/gemma4/config.py:100]()
*   [python/freetoken/models/gemma4/config.py:101]()
*   [python/freetoken/models/gemma4/attention.py:1-10]()
*   [python/freetoken/models/gemma4/model.py:148]()
*   [python/freetoken/models/gemma4/config.py:45-79]()
*   [python/freetoken/mm/processors/gemma4.py:1-10]()
*   [python/freetoken/models/gemma4/config.py:82-115]()

## 4. Implementation Details

### 4.1 Configuration and Weight Loading

Both models implement a `parse_config` function and specific weight loaders to handle their unique quantization and fusion requirements.

| Feature | MiniMax-M3 / M2.5 | Muse-Glimmer | Gemma4 |
| :--- | :--- | :--- | :--- |
| **Attention Groups** | Single `BSA` group [tests/models/test_minimax_m3.py:158]() | Mixed `SWA` and `Full` groups [python/freetoken/models/muse_glimmer/config.py:112-114]() | Single `Full` group [python/freetoken/models/gemma4/config.py:100]() |
| **Quantization** | MXFP8/NVFP4 [python/freetoken/models/minimax_m3/weight.py:9-16]() | NVFP4 `compressed-tensors` [python/freetoken/models/muse_glimmer/weight.py:85-86]() | BF16 (default) [python/freetoken/models/gemma4/config.py:112-113]() |
| **Fused Layers** | `_emit_fused` for MXFP8 [python/freetoken/models/minimax_m3/weight.py:114-136]() | `MuseGlimmerMLP` with `LinearColParallelMerged` [python/freetoken/models/muse_glimmer/model.py:35-41]() | `Gemma4MLP` with `LinearColParallelMerged` [python/freetoken/models/gemma4/model.py:35-41]() |
| **Vision Tower** | `MiniMaxM3VisionModel` [python/freetoken/models/minimax_m3/model.py:123]() | `MuseGlimmerVisionModel` [python/freetoken/models/muse_glimmer/model.py:164]() | `Gemma4VisionModel` [python/freetoken/models/gemma4/model.py:148]() |

### 4.2 NVFP4 Dense Linear Kernels

For Muse-Glimmer and other dense models using NVFP4, FreeToken provides specialized Triton linear layers:
*   `Nvfp4DenseColMerged`: Handles fused projections (e.g., QKVG) by reading packed uint8 weights and block scales [python/freetoken/models/muse_glimmer/weight.py:160-161]().
*   `Nvfp4DenseLinear`: Used for replicated layers like `o_proj` and `down_proj` [python/freetoken/models/muse_glimmer/weight.py:170-171]().
*   **ShardReader**: Manages loading `weight_packed`, `weight_scale`, and `weight_global_scale` across multiple safetensors shards, which is critical when scales and weights are split across files [python/freetoken/models/muse_glimmer/weight.py:144-145]().

**Sources:**
*   [python/freetoken/models/minimax_m3/weight.py:9-16]()
*   [python/freetoken/models/muse_glimmer/weight.py:85-86]()
*   [python/freetoken/models/gemma4/config.py:112-113]()
*   [python/freetoken/models/minimax_m3/weight.py:114-136]()
*   [python/freetoken/models/muse_glimmer/model.py:35-41]()
*   [python/freetoken/models/gemma4/model.py:35-41]()
*   [python/freetoken/models/minimax_m3/model.py:123]()
*   [python/freetoken/models/muse_glimmer/model.py:164]()
*   [python/freetoken/models/gemma4/model.py:148]()
*   [python/freetoken/models/muse_glimmer/weight.py:160-161]()
*   [python/freetoken/models/muse_glimmer/weight.py:170-171]()
*   [python/freetoken/models/muse_glimmer/weight.py:144-145]()

---

# Page: Multimodal (Vision) Support

# Multimodal (Vision) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [python/freetoken/mm/__init__.py](python/freetoken/mm/__init__.py)
- [python/freetoken/mm/config.py](python/freetoken/mm/config.py)
- [tests/README.md](tests/README.md)
- [tests/mm/test_processor.py](tests/mm/test_processor.py)
- [tests/tokenizer/test_mm_tokenize.py](tests/tokenizer/test_mm_tokenize.py)

</details>



FreeToken provides comprehensive support for multimodal models, specifically focusing on vision capabilities. This page offers a high-level overview of how FreeToken handles image ingestion, processes visual data, integrates vision towers, manages an encoder cache, and schedules encoder jobs. For detailed information on each component, please refer to the linked child pages.

## Multimodal Processors and Placeholder Expansion

FreeToken employs a flexible `MMProcessor` architecture to handle the model-specific nuances of multimodal input. Each supported multimodal model family (e.g., Qwen-VL, GLM-5.3, Gemma4, Muse-Glimmer, MiniMax-M3) has its own `MMProcessor` implementation, responsible for converting raw image data into a format suitable for the language model. This involves tasks such as computing `grid_thw` (grid dimensions for image patches), clamping image token budgets, generating M-RoPE positions, and loading media. The `get_mm_processor` factory function [python/freetoken/mm/processor.py:215]() is used to instantiate the correct processor for a given model.

During tokenization, image placeholders in the input prompt are expanded into a sequence of special tokens. These tokens include a unique `pad_value` derived from the image's hash, which helps the system identify and manage image-related tokens [python/freetoken/mm/__init__.py:17-18](). The `MM_PAD_SHIFT_VALUE` [python/freetoken/mm/__init__.py:9]() ensures these pseudo-IDs do not conflict with regular vocabulary tokens.

For details, see [Multimodal Processors and Placeholder Expansion](#7.1).

## Vision Towers and Encoder Cache

Vision towers are the neural network components responsible for extracting features from images. FreeToken integrates various vision encoder implementations, which can differ in their use of patch embeddings, 2D/3D RoPE (Rotary Position Embeddings), and pixel-shuffle/merger techniques.

To optimize performance and avoid redundant computations, FreeToken utilizes an encoder cache. This cache stores the encoded features of images that have been processed previously, allowing for quick retrieval if the same image is encountered again [tests/tokenizer/test_mm_tokenize.py:76-80](). The system also supports engine-side encoder warmup and execution, ensuring that vision encoders are ready and efficient when needed.

For details, see [Vision Towers and Encoder Cache](#7.2).

## Multimodal Pipeline Overview

The following diagram illustrates the high-level flow of multimodal data within FreeToken, from image ingestion to its integration into the language model's input.

```mermaid
graph TD
    subgraph "User Input"
        A[Raw Image Data] --> B{Prompt with Image Placeholder};
    end

    subgraph "Tokenization & Preprocessing"
        B --> C[TokenizeManager.tokenize()];
        C --> D{MMProcessor.process()};
        D -- "MMItem (hash, grid_thw, num_tokens)" --> E[MMProcessor.prompt_replacement()];
        E -- "Expanded Input IDs" --> F[TokenizeMsg.input_ids];
        F -- "MMItem.offsets, mrope_positions" --> G[TokenizeMsg.mm_items, TokenizeMsg.mrope_positions];
    end

    subgraph "Encoder Execution & Cache"
        G --> H{Encoder Cache};
        H -- "Cache Hit" --> I[Cached Image Features];
        H -- "Cache Miss" --> J[Vision Tower (e.g., QwenVLVisionModel)];
        J -- "Encoded Features" --> K[Engine-side Encoder Warmup/Execution];
        K --> I;
    end

    subgraph "Language Model Input"
        I --> L[Embeddings Layer];
        L --> M[LLM Inference];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#bfb,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
    style L fill:#ffb,stroke:#333,stroke-width:2px
    style M fill:#ffb,stroke:#333,stroke-width:2px
```
Sources: [tests/tokenizer/test_mm_tokenize.py:61-74](), [tests/mm/test_processor.py:64-71](), [python/freetoken/mm/__init__.py:9-18]()

## Multimodal Configuration

FreeToken's multimodal behavior is controlled by `MultimodalConfig` [python/freetoken/mm/config.py:14-28](). This configuration allows users to disable specific encoders, specify the device for the embedding cache (`embed_cache_device`), control where encoder weights reside (`encoder_weights`), and set token budgets for images (`image_min_tokens`, `image_max_tokens`) [python/freetoken/mm/config.py:21-24](). Additional processor-specific arguments can be passed via `processor_kwargs` [python/freetoken/mm/config.py:26]().

```mermaid
graph TD
    subgraph "MultimodalConfig"
        A[disabled_encoders: frozenset[str]] --> B(e.g., "vision", "audio");
        C[embed_cache_device: "cpu" | "cuda"] --> D(Location for encoded items);
        E[encoder_weights: "gpu" | "host"] --> F(Location for encoder block weights);
        G[image_min_tokens: int | None] --> H(Minimum image token budget);
        I[image_max_tokens: int | None] --> J(Maximum image token budget);
        K[processor_kwargs: dict[str, Any]] --> L(Extra args for image processor);
    end

    subgraph "Derived Properties"
        M[text_model_only: bool] --> N(True if all encoders are disabled);
    end

    A --- M;
    B --- M;
    C --- M;
    D --- M;
    E --- M;
    F --- M;
    G --- M;
    H --- M;
    I --- M;
    J --- M;
    K --- M;
    L --- M;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [python/freetoken/mm/config.py:14-32]()

## Testing Multimodal Support

FreeToken's multimodal capabilities are rigorously tested using real model checkpoints. Tests for image tokenization and processor functionality are located in `tests/tokenizer/test_mm_tokenize.py` [tests/tokenizer/test_mm_tokenize.py:1](). These tests are marked with `pytest.mark.needs_weights` and require specific environment variables to be set, pointing to local checkpoints for models like Qwen-VL, Gemma-4, GLM-5.3, Muse-Glimmer, and MiniMax-M3 [tests/tokenizer/test_mm_tokenize.py:13-22](). This ensures that the multimodal pipeline functions correctly with actual model configurations and weights.

Sources: [tests/tokenizer/test_mm_tokenize.py:1-30](), [tests/README.md:51-57]()

---

# Page: Multimodal Processors and Placeholder Expansion

# Multimodal Processors and Placeholder Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [python/freetoken/mm/media.py](python/freetoken/mm/media.py)
- [python/freetoken/mm/processor.py](python/freetoken/mm/processor.py)
- [python/freetoken/mm/processors/qwen_vl.py](python/freetoken/mm/processors/qwen_vl.py)
- [tests/README.md](tests/README.md)
- [tests/kernels/test_mrope.py](tests/kernels/test_mrope.py)
- [tests/mm/test_processor.py](tests/mm/test_processor.py)
- [tests/tokenizer/test_mm_tokenize.py](tests/tokenizer/test_mm_tokenize.py)

</details>



This page details FreeToken's architecture for handling multimodal inputs, specifically images, and how these inputs are integrated into the language model's token stream. It covers the `MMProcessor` base class, the factory function for obtaining model-specific processors, and the implementation details for various models like Qwen-VL, GLM-5.3, Gemma4, Muse-Glimmer, and MiniMax-M3. Key aspects include `grid_thw` computation, token budget clamping, M-RoPE position generation, and the loading of media content.

## MMProcessor Base Class and Factory

The `MMProcessor` is an abstract base class [python/freetoken/mm/processor.py:67-75]() that defines the interface for handling multimodal inputs. Its primary role is to convert raw image data into `MMItem` objects and to manage the replacement of image placeholders within the prompt's token sequence.

The `MMProcessor` class provides the following abstract methods that must be implemented by concrete subclasses:
*   `process(self, images: list[Any]) -> list[MMItem]`: Takes a list of raw images (PIL Image objects) and returns a list of `MMItem` objects. Each `MMItem` encapsulates the processed image features, a content hash, and other model-specific data [python/freetoken/mm/processor.py:96-98]().
*   `prompt_replacement(self, item: MMItem) -> PromptReplacement`: Given an `MMItem`, this method returns a `PromptReplacement` object, which specifies the token sequence that will replace the image placeholder in the prompt [python/freetoken/mm/processor.py:101-103]().
*   `dummy_items(self, dtype: torch.dtype, device: torch.device) -> list[MMItem]`: Returns a list of minimal `MMItem` objects for warming up encoders, used by the engine [python/freetoken/mm/processor.py:108-110]().

It also provides a concrete `apply` method [python/freetoken/mm/processor.py:112-147]() that orchestrates the placeholder expansion:
1.  It identifies all image placeholders in the input `input_ids` [python/freetoken/mm/processor.py:117-118]().
2.  It decodes raw image bytes into PIL Image objects [python/freetoken/mm/processor.py:125]().
3.  It calls the subclass's `process` method to get `MMItem`s [python/freetoken/mm/processor.py:126]().
4.  For each `MMItem`, it calls `prompt_replacement` to get the token sequence for expansion [python/freetoken/mm/processor.py:130]().
5.  It replaces the placeholder tokens with the generated token sequence, filling embedding slots with `item.pad_value` [python/freetoken/mm/processor.py:136-137]().
6.  It computes M-RoPE positions if applicable [python/freetoken/mm/processor.py:145]().

The `get_mm_processor` factory function (not explicitly shown in the provided code, but implied by its usage in `tests/tokenizer/test_mm_tokenize.py:47-48` and `tests/mm/test_processor.py:127`) is responsible for instantiating the correct `MMProcessor` subclass based on the model's configuration. This factory typically inspects the `hf_config.architectures` to determine the model family and return the appropriate processor.

```mermaid
graph TD
    A[Raw Image Bytes] --> B{PIL Image.open};
    B --> C[MMProcessor.process(images)];
    C --> D[List of MMItem];
    D --> E{MMProcessor.prompt_replacement(item)};
    E --> F[PromptReplacement];
    F --> G[MMProcessor.apply(input_ids, images)];
    G --> H[Expanded input_ids];
    G --> I[MMResult];
    I --> J[M-RoPE Positions];

    subgraph MMProcessor
        C; E; G;
    end
```
**Diagram: Multimodal Processing Flow**

Sources:
*   [python/freetoken/mm/processor.py:67-75]()
*   [python/freetoken/mm/processor.py:96-98]()
*   [python/freetoken/mm/processor.py:101-103]()
*   [python/freetoken/mm/processor.py:108-110]()
*   [python/freetoken/mm/processor.py:112-147]()
*   [python/freetoken/mm/processor.py:117-118]()
*   [python/freetoken/mm/processor.py:125]()
*   [python/freetoken/mm/processor.py:126]()
*   [python/freetoken/mm/processor.py:130]()
*   [python/freetoken/mm/processor.py:136-137]()
*   [python/freetoken/mm/processor.py:145]()
*   [tests/tokenizer/test_mm_tokenize.py:47-48]()
*   [tests/mm/test_processor.py:127]()

## Per-Model Processors

FreeToken implements specific `MMProcessor` subclasses for different multimodal model families. These subclasses handle the unique requirements of each model's vision tower and tokenization scheme.

### Qwen-VL Processor (`QwenVLMMProcessor`)

The `QwenVLMMProcessor` [python/freetoken/mm/processors/qwen_vl.py:16-95]() is used for Qwen-VL family models (e.g., Qwen2-VL, Qwen3.8).
*   **Initialization**: It reads `image_token_id`, `spatial_merge_size`, `patch_size`, `temporal_patch_size`, and `in_channels` from the HuggingFace configuration [python/freetoken/mm/processors/qwen_vl.py:19-25](). It also checks for M-RoPE support [python/freetoken/mm/processors/qwen_vl.py:26]().
*   **`get_mm_processor_kwargs`**: This method translates `MultimodalConfig`'s `image_min_tokens` and `image_max_tokens` into `size.shortest_edge` and `size.longest_edge` for the underlying `AutoImageProcessor`, effectively clamping the image resolution based on the token budget [python/freetoken/mm/processors/qwen_vl.py:28-37]().
*   **`process`**: It uses `AutoImageProcessor` to process PIL images, extracts `pixel_values` and `image_grid_thw`, and computes a content hash for the `MMItem` [python/freetoken/mm/processors/qwen_vl.py:39-62]().
*   **`prompt_replacement`**: The number of tokens for an image is derived from its `grid_thw` and `spatial_merge_size` [python/freetoken/mm/processors/qwen_vl.py:64-67](). The replacement consists of `image_token_id` repeated `n_tokens` times.
*   **`positions`**: If M-RoPE is enabled (`is_mrope`), it generates 3-axis RoPE positions using `image_positions` [python/freetoken/mm/processors/qwen_vl.py:73-81]().

### GLM-5.3 Processor (`Glm5NextMMProcessor`)

The `Glm5NextMMProcessor` (implied by `tests/mm/test_processor.py:16` and `tests/tokenizer/test_mm_tokenize.py:148`) handles GLM-5.3-Flash models. It expands the image token between template wrappers [tests/tokenizer/test_mm_tokenize.py:148]().

### Gemma4 Processor (`Gemma4MMProcessor`, `Gemma4UnifiedMMProcessor`)

The `Gemma4MMProcessor` and `Gemma4UnifiedMMProcessor` (implied by `tests/mm/test_processor.py:15` and `tests/tokenizer/test_mm_tokenize.py:118`) are used for Gemma4 models. Gemma4 wraps the image pad span in `boi_token_id` and `eoi_token_id` [tests/tokenizer/test_mm_tokenize.py:128-129](). It also supports clamping the image token budget, which results in a smaller number of soft tokens [tests/tokenizer/test_mm_tokenize.py:142-145]().

### Muse-Glimmer Processor (`MuseGlimmerMMProcessor`)

The `MuseGlimmerMMProcessor` (implied by `tests/mm/test_processor.py:17`) handles Muse-Glimmer models. It uses `image_start_id` and `image_end_id` for expansion [tests/tokenizer/test_mm_tokenize.py:180-181]().

### MiniMax-M3 Processor (`MiniMaxM3MMProcessor`)

The `MiniMaxM3MMProcessor` (implied by `tests/mm/test_processor.py:18`) handles MiniMax-M3 models. It uses `IMAGE_START_ID` and `IMAGE_END_ID` for expansion [tests/mm/test_processor.py:18]().

Sources:
*   [python/freetoken/mm/processors/qwen_vl.py:16-95]()
*   [python/freetoken/mm/processors/qwen_vl.py:19-25]()
*   [python/freetoken/mm/processors/qwen_vl.py:26]()
*   [python/freetoken/mm/processors/qwen_vl.py:28-37]()
*   [python/freetoken/mm/processors/qwen_vl.py:39-62]()
*   [python/freetoken/mm/processors/qwen_vl.py:64-67]()
*   [python/freetoken/mm/processors/qwen_vl.py:73-81]()
*   [tests/mm/test_processor.py:15]()
*   [tests/mm/test_processor.py:16]()
*   [tests/mm/test_processor.py:17]()
*   [tests/mm/test_processor.py:18]()
*   [tests/tokenizer/test_mm_tokenize.py:118]()
*   [tests/tokenizer/test_mm_tokenize.py:128-129]()
*   [tests/tokenizer/test_mm_tokenize.py:142-145]()
*   [tests/tokenizer/test_mm_tokenize.py:148]()
*   [tests/tokenizer/test_mm_tokenize.py:180-181]()

## `grid_thw` Computation

The `grid_thw` (temporal, height, width) represents the grid dimensions of the image patches after processing by the vision tower. This information is stored in the `model_specific_data` field of the `MMItem` [python/freetoken/mm/processors/qwen_vl.py:58-60]().

For Qwen-VL, the `image_grid` method [python/freetoken/mm/processors/qwen_vl.py:69-71]() calculates the effective grid dimensions (`rows`, `cols`) by dividing the `grid_thw` height and width by the `spatial_merge_size`. This `rows` and `cols` information is then used in M-RoPE position generation.

Sources:
*   [python/freetoken/mm/processors/qwen_vl.py:58-60]()
*   [python/freetoken/mm/processors/qwen_vl.py:69-71]()

## Token Budget Clamping

Multimodal processors can clamp the number of tokens an image consumes to stay within a specified budget. This is configured via `MultimodalConfig`'s `image_min_tokens` and `image_max_tokens` [python/freetoken/mm/config.py]().

For Qwen-VL, these token budgets are translated into `shortest_edge` and `longest_edge` parameters for the `AutoImageProcessor` [python/freetoken/mm/processors/qwen_vl.py:30-37](). The `pixels_per_token` attribute helps in this conversion, ensuring that the image is resized such that its processed patch grid fits within the token limits.

Gemma4 also demonstrates this clamping behavior, where a specified `image_max_tokens` leads to a smaller number of soft tokens being generated for the image [tests/tokenizer/test_mm_tokenize.py:142-145]().

Sources:
*   [python/freetoken/mm/config.py]()
*   [python/freetoken/mm/processors/qwen_vl.py:30-37]()
*   [tests/tokenizer/test_mm_tokenize.py:142-145]()

## M-RoPE Position Generation

M-RoPE (Multimodal Rotary Position Embedding) is a mechanism to generate 3-axis (temporal, height, width) positional embeddings for multimodal inputs. This is crucial for models that use a 3D-aware RoPE.

The `image_positions` function [python/freetoken/mm/processor.py:149-170]() calculates these positions.
*   It takes the total sequence length and a list of `blocks`, where each block represents an image's span in the token sequence along with its `grid_h` and `grid_w` [python/freetoken/mm/processor.py:158]().
*   For text tokens, all three position axes (`t`, `h`, `w`) advance linearly [python/freetoken/mm/processor.py:161-163]().
*   For image tokens, the `t` axis freezes, and `h` and `w` axes spread over the image's grid [python/freetoken/mm/processor.165-168]().
*   The running position then jumps by `max(h, w)` after an image block [python/freetoken/mm/processor.py:169]().

The `MMResult` object returned by `MMProcessor.apply` contains `mrope_positions` and `mrope_delta` [python/freetoken/mm/processor.py:47-50](). `mrope_delta` is used to shift decode positions.

Tests confirm that M-RoPE positions for text degenerate to 1D RoPE [tests/kernels/test_mrope.py:54-64]() and that the kernel implementation matches a PyTorch reference implementation [tests/kernels/test_mrope.py:83-93]().

```mermaid
graph TD
    A[Input Token Sequence] --> B{Identify Text and Image Spans};
    B --> C{For Text Spans};
    C --> C1[Advance t, h, w linearly];
    B --> D{For Image Spans (MMItem)};
    D --> D1[Freeze t-axis];
    D1 --> D2[Spread h, w over image grid_thw];
    D2 --> D3[Advance running position by max(h, w)];
    C1 & D3 --> E[Combine into 3xL M-RoPE Tensor];
    E --> F[MMResult.mrope_positions];
```
**Diagram: M-RoPE Position Generation**

Sources:
*   [python/freetoken/mm/processor.py:149-170]()
*   [python/freetoken/mm/processor.py:158]()
*   [python/freetoken/mm/processor.py:161-163]()
*   [python/freetoken/mm/processor.py:165-168]()
*   [python/freetoken/mm/processor.py:169]()
*   [python/freetoken/mm/processor.py:47-50]()
*   [tests/kernels/test_mrope.py:54-64]()
*   [tests/kernels/test_mrope.py:83-93]()

## Media Loading

The `freetoken.mm.media` module handles the loading of client-supplied image data [python/freetoken/mm/media.py:1-4]().

*   `collect_image_refs(messages)`: Extracts image references (e.g., base64 data, URLs) from the input messages [python/freetoken/mm/media.py:16-29]().
*   `image_reject_reason(config)`: Determines if the server can accept image inputs based on `ServerArgs` and returns a reason if not (e.g., `--text-model-only` or disabled encoders) [python/freetoken/mm/media.py:33-40]().
*   `fetch_image_bytes(refs, config)`: Resolves the collected image references into raw byte data [python/freetoken/mm/media.py:80-109]().
    *   It supports base64 encoded images [python/freetoken/mm/media.py:86-89]().
    *   It supports HTTP/HTTPS URLs, with domain validation against `allowed_media_domains` [python/freetoken/mm/media.py:90-100]().
    *   It supports `file://` URLs, with path validation against `allowed_local_media_path` to prevent directory traversal [python/freetoken/mm/media.py:101-102]() and [python/freetoken/mm/media.py:60-77]().
    *   It enforces a maximum image size of 32MB (`_MAX_IMAGE_BYTES`) [python/freetoken/mm/media.py:14]() and [python/freetoken/mm/media.py:98-99]().

Sources:
*   [python/freetoken/mm/media.py:1-4]()
*   [python/freetoken/mm/media.py:16-29]()
*   [python/freetoken/mm/media.py:33-40]()
*   [python/freetoken/mm/media.py:80-109]()
*   [python/freetoken/mm/media.py:86-89]()
*   [python/freetoken/mm/media.py:90-100]()
*   [python/freetoken/mm/media.py:101-102]()
*   [python/freetoken/mm/media.py:60-77]()
*   [python/freetoken/mm/media.py:14]()
*   [python/freetoken/mm/media.py:98-99]()

---

# Page: Vision Towers and Encoder Cache

# Vision Towers and Encoder Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/mm/encoder_cache.py](python/freetoken/mm/encoder_cache.py)
- [python/freetoken/models/qwen3_vl/vision.py](python/freetoken/models/qwen3_vl/vision.py)
- [tests/engine/test_mm_encoder.py](tests/engine/test_mm_encoder.py)
- [tests/engine/test_mm_repeated_image.py](tests/engine/test_mm_repeated_image.py)
- [tests/models/test_minimax_m3_vision.py](tests/models/test_minimax_m3_vision.py)
- [tests/models/test_muse_glimmer_vision.py](tests/models/test_muse_glimmer_vision.py)
- [tests/scheduler/test_mm.py](tests/scheduler/test_mm.py)

</details>



This page details the implementation of vision encoders (vision towers) within FreeToken, covering various model-specific architectures, their integration with the multimodal processing pipeline, and the `EncoderCache` mechanism for efficient handling of repeated image inputs. It also describes how the engine warms up and executes these encoders.

## Vision Tower Implementations

FreeToken supports several vision tower architectures, each tailored to specific model families. These towers are responsible for converting raw image data into a sequence of embeddings that can be consumed by the language model.

### Qwen-VL Vision Tower

The Qwen-VL vision tower, implemented in `freetoken.models.qwen3_vl.vision`[], features full-attention Vision Transformer (ViT) blocks and a 2x2 patch merger. It also incorporates DeepStack taps, which ride along as extra output columns.

Key components include:
- `VisionLayerNorm`: A standard Layer Normalization implementation [python/freetoken/models/qwen3_vl/vision.py:29-38]().
- `_rotate_half` and `_apply_vision_rope`: Functions for applying 2D Rotary Positional Embeddings (RoPE) to query and key tensors. The `_apply_vision_rope` function attempts to use a Triton kernel for performance, falling back to an eager PyTorch implementation if the kernel is unavailable [python/freetoken/models/qwen3_vl/vision.py:40-73]().
- `VisionAttention`: Handles the self-attention mechanism within the vision blocks. It applies RoPE and performs bidirectional attention within each image, ensuring images do not attend across each other [python/freetoken/models/qwen3_vl/vision.py:75-109]().
- `VisionMLP`: Implements the feed-forward network within the vision blocks, with an optional chunking mechanism for large inputs to manage memory usage [python/freetoken/models/qwen3_vl/vision.py:111-128]().
- `VisionBlock`: Combines the layer normalization, attention, and MLP components to form a complete vision transformer block [python/freetoken/models/qwen3_vl/vision.py:138-157]().

The `VisionAttention`'s `attend` method takes `qkv` (fused query, key, value), a `cache` (for RoPE cos/sin values), `positions`, and `lengths` (for splitting images) as input. It applies RoPE, then performs scaled dot-product attention, ensuring that attention is computed independently for each image within a batch [python/freetoken/models/qwen3_vl/vision.py:88-109]().

### MiniMax-M3 Vision Tower

The MiniMax-M3 vision tower, defined by `MiniMaxM3VisionModel` and `VisionConfig` [tests/models/test_minimax_m3_vision.py:8](), processes image features and outputs embeddings. It uses a patch embedding layer and a patch merge MLP [tests/models/test_minimax_m3_vision.py:42-43](). The `test_tiny_tower_merges_four_patches_per_token` test demonstrates that it merges four patches per token, indicating a spatial merging strategy [tests/models/test_minimax_m3_vision.py:40-50]().

### Muse-Glimmer Vision Tower

The Muse-Glimmer vision tower, implemented by `MuseGlimmerVisionModel` and `VisionConfig` [tests/models/test_muse_glimmer_vision.py:12](), utilizes a combination of window attention and full attention layers. It includes a pixel-shuffle mechanism and a 2D RoPE implementation. The `_tiny_vc` fixture in the test suite defines a `VisionConfig` with parameters like `pos_emb_side` which influences the windowing strategy [tests/models/test_muse_glimmer_vision.py:28-35](). The `test_tiny_tower_matches_the_reference_layout` test verifies the layout of RoPE, window permutation, pixel shuffle, adapter, and normalization against a reference implementation [tests/models/test_muse_glimmer_vision.py:88-106]().

Sources:
- [python/freetoken/models/qwen3_vl/vision.py:29-38]()
- [python/freetoken/models/qwen3_vl/vision.py:40-73]()
- [python/freetoken/models/qwen3_vl/vision.py:75-109]()
- [python/freetoken/models/qwen3_vl/vision.py:88-109]()
- [python/freetoken/models/qwen3_vl/vision.py:111-128]()
- [python/freetoken/models/qwen3_vl/vision.py:138-157]()
- [tests/models/test_minimax_m3_vision.py:8]()
- [tests/models/test_minimax_m3_vision.py:40-50]()
- [tests/models/test_minimax_m3_vision.py:42-43]()
- [tests/models/test_muse_glimmer_vision.py:12]()
- [tests/models/test_muse_glimmer_vision.py:28-35]()
- [tests/models/test_muse_glimmer_vision.py:88-106]()

## Encoder Cache

The `EncoderCache` [python/freetoken/mm/encoder_cache.py:22-87]() is a crucial component for optimizing multimodal inference, especially when dealing with repeated image inputs. It stores encoded image embeddings, keyed by their content hash, preventing redundant computation.

### Architecture and Data Flow

The `EncoderCache` maintains a dictionary `_entries` where keys are image hashes and values are `_Entry` objects [python/freetoken/mm/encoder_cache.py:26](). Each `_Entry` contains the `torch.Tensor` of the encoded embedding and a dictionary `remaining` that tracks how many rows of the embedding each request (identified by `uid`) still needs to gather [python/freetoken/mm/encoder_cache.py:15-19]().

When an image is first encountered and needs encoding:
1. The `register` method is called to claim rows for a given `uid` [python/freetoken/mm/encoder_cache.py:28-34]().
2. After encoding, the `put` method stores the `embedding` in the cache. If `storage` is "cpu", the tensor is moved to pinned host memory for faster transfer to CUDA [python/freetoken/mm/encoder_cache.py:39-52]().
3. Subsequent requests for the same image hash will find it in the cache via `has` [python/freetoken/mm/encoder_cache.py:36-37]().

When a request consumes part of an image embedding:
1. The `get_slice` method retrieves a specific range of rows from the cached tensor, moving it to the target device if necessary [python/freetoken/mm/encoder_cache.py:54-58]().
2. The `consume` method updates the `remaining` count for the `uid`. If a `uid` has gathered all its required rows, its entry is removed from `remaining`. If no `uid` holds claims on an image, the entire entry is removed from the cache [python/freetoken/mm/encoder_cache.py:60-70]().
3. In case of an abort or early termination, `release` can be called to drop a `uid`'s claims, potentially freeing up cache entries [python/freetoken/mm/encoder_cache.py:72-81]().

The `EncoderCache` can be configured to store embeddings on "cpu" (pinned memory) or "cuda" [python/freetoken/mm/encoder_cache.py:23]().

```mermaid
graph TD
    A[Image Input] --> B{Compute Hash};
    B --> C{EncoderCache.has(hash)?};
    C -- No --> D[Vision Tower.encode(image)];
    D --> E[EncoderCache.put(hash, embedding)];
    C -- Yes --> F[Retrieve embedding from cache];
    E --> G[EncoderCache.register(hash, uid, rows)];
    F --> G;
    G --> H{Scheduler plans chunks};
    H --> I[Engine._run_mm_encoder];
    I --> J[EncoderCache.get_slice(hash, lo, hi, device)];
    J --> K[Embeddings for LLM];
    K --> L[EncoderCache.consume(hash, uid, rows)];
    L -- All rows consumed by all UIDs --> M[Remove entry from cache];
    L -- Request aborted --> N[EncoderCache.release(uid, hashes)];
    N -- No other UIDs claim image --> M;

    subgraph "EncoderCache"
        C; E; F; G; J; L; M; N;
    end
    subgraph "Engine"
        I;
    end
    subgraph "Vision Tower"
        D;
    end
```
**Diagram: Encoder Cache Data Flow**

Sources:
- [python/freetoken/mm/encoder_cache.py:15-19]()
- [python/freetoken/mm/encoder_cache.py:22-87]()
- [python/freetoken/mm/encoder_cache.py:23]()
- [python/freetoken/mm/encoder_cache.py:26]()
- [python/freetoken/mm/encoder_cache.py:28-34]()
- [python/freetoken/mm/encoder_cache.py:36-37]()
- [python/freetoken/mm/encoder_cache.py:39-52]()
- [python/freetoken/mm/encoder_cache.py:54-58]()
- [python/freetoken/mm/encoder_cache.py:60-70]()
- [python/freetoken/mm/encoder_cache.py:72-81]()

## Engine-Side Encoder Warmup and Execution

The FreeToken `Engine` orchestrates the execution of multimodal encoders. The `Engine._run_mm_encoder` method is responsible for processing image encoding jobs and gathering embeddings for the language model [tests/engine/test_mm_encoder.py:45-56]().

### Encoder Execution Flow

1. **Job Planning**: The scheduler (e.g., `plan_mm_chunk`, `plan_mm_batch`) determines which image items need to be encoded (`mm_encoder_jobs`) and how their embeddings should be gathered (`mm_gather_plan`) [tests/scheduler/test_mm.py:9](). The `mm_gather_plan` specifies for each segment of an image embedding: the request UID, image hash, start and end rows in the encoded embedding, total rows, and the offset within the request's token sequence [tests/scheduler/test_mm.py:29]().
2. **Encoding**: For each `MMItem` in `mm_encoder_jobs` that is not already in the `EncoderCache`, the `Engine.model.encode` method (which delegates to the appropriate vision tower) is called to generate the embeddings [tests/engine/test_mm_encoder.py:17-20](). These embeddings are then stored in the `EncoderCache` using `cache.put` [tests/engine/test_mm_encoder.py:51]().
3. **Precomputed Embeddings**: If an `MMItem` already contains `precomputed_embeddings`, the encoder is bypassed, and these embeddings are used directly [tests/engine/test_mm_encoder.py:75-89]().
4. **Gathering**: Based on the `mm_gather_plan`, the `Engine` retrieves slices of embeddings from the `EncoderCache` using `cache.get_slice` [tests/engine/test_mm_encoder.py:55](). These slices are concatenated to form the `mm_embeds` tensor, which is then passed to the language model.
5. **Cache Consumption**: After gathering, `cache.consume` is called to update the `EncoderCache`'s tracking of remaining rows for each request [tests/engine/test_mm_encoder.py:55]().

### Handling Repeated Images

The `EncoderCache` ensures that an image is encoded only once, even if it appears multiple times within the same request or across different requests. The `test_shared_image_is_encoded_once_and_sliced_per_request` test demonstrates this: a shared image is encoded once, and its embeddings are sliced and provided to two different requests [tests/engine/test_mm_encoder.py:60-73](). The `test_repeated_image_survives_the_chunk_boundary` test further illustrates how a single image appearing twice in a prompt, with a chunk boundary in between, is handled efficiently by the cache [tests/engine/test_mm_repeated_image.py:40-48]().

```mermaid
graph TD
    A[Request Admission] --> B{MMProcessor.process_images};
    B --> C[MMItem(hash, offsets, feature)];
    C --> D[EncoderCache.register(hash, uid, rows)];
    D --> E[Scheduler.plan_mm_batch];
    E --> F[Engine._run_mm_encoder(jobs, plan)];

    subgraph "Engine._run_mm_encoder"
        F --> G{For each job in jobs:};
        G -- If not cache.has(job.hash) --> H[Vision Tower.encode(job.feature)];
        H --> I[EncoderCache.put(job.hash, embedding)];
        G -- If job.precomputed_embeddings --> J[Use precomputed embeddings];
        I --> K[Collect embeddings for batch];
        J --> K;
        K --> L{For each entry in plan:};
        L --> M[EncoderCache.get_slice(hash, lo, hi, device)];
        M --> N[Concatenate slices into mm_embeds];
        N --> O[EncoderCache.consume(hash, uid, rows)];
    end

    O --> P[mm_embeds passed to LLM];
```
**Diagram: Engine Multimodal Encoder Execution**

Sources:
- [tests/engine/test_mm_encoder.py:17-20]()
- [tests/engine/test_mm_encoder.py:29]()
- [tests/engine/test_mm_encoder.py:45-56]()
- [tests/engine/test_mm_encoder.py:51]()
- [tests/engine/test_mm_encoder.py:55]()
- [tests/engine/test_mm_encoder.py:60-73]()
- [tests/engine/test_mm_encoder.py:75-89]()
- [tests/engine/test_mm_repeated_image.py:40-48]()
- [tests/scheduler/test_mm.py:9]()

---

# Page: Kernel Layer

# Kernel Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [freetoken-kernel-cache/pyproject.toml](freetoken-kernel-cache/pyproject.toml)
- [install.sh](install.sh)
- [python/freetoken/attention/fa.py](python/freetoken/attention/fa.py)
- [python/freetoken/kernel/aot_models.py](python/freetoken/kernel/aot_models.py)
- [python/freetoken/kernel/backend.py](python/freetoken/kernel/backend.py)
- [python/freetoken/models/qwen3_5_moe/config.py](python/freetoken/models/qwen3_5_moe/config.py)
- [python/freetoken/moe/fused.py](python/freetoken/moe/fused.py)
- [python/freetoken/moe/offload_cache.py](python/freetoken/moe/offload_cache.py)
- [scripts/ci/retag-manylinux.py](scripts/ci/retag-manylinux.py)
- [tests/moe/test_fused_moe.py](tests/moe/test_fused_moe.py)

</details>



The Kernel Layer in FreeToken provides the high-performance primitives required for low-latency inference, particularly for quantized Mixture-of-Experts (MoE) and sparse attention architectures. It utilizes a multi-tiered execution strategy combining **Triton** for flexible GPU kernels, **C++/CUDA extensions** for CPU-side MoE, and a specialized **Kernel Cache** system to eliminate JIT compilation overhead during production deployments.

## Architecture Overview

FreeToken's kernel infrastructure is designed to bridge the gap between high-level Python logic and low-level hardware capabilities. A critical component is the **AOT (Ahead-of-Time) Support Table**, which explicitly declares the kernel shapes required for every supported model family to ensure cache hits [python/freetoken/kernel/aot_models.py:1-9]().

### System to Code Entity Mapping

The following diagram maps high-level kernel responsibilities to their primary code entities and file locations.

**Kernel Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Python Dispatch"
        A[Engine] --> B[AotModel]
        B --> C[TritonKernels]
        A --> D[CpuMoeExecutor]
    end

    subgraph "Kernel Implementation"
        C -- "Compiles" --> E[JIT_Cache]
        C -- "Specializes" --> F[E4M3_Compat]
        
        subgraph "Triton Space"
            C --> G[LinearKernels]
            C --> H[ActivationKernels]
            C --> I[IndexKernels]
            C --> J[MoE_Router_Kernels]
            C --> K[MoE_Align_Kernels]
        end

        subgraph "C++/CUDA Space"
            D --> L[CPU_MoE_Extension]
            M[SGL_Kernel] --> J
            M --> K
            M --> N[FlashAttention_Kernels]
        end
    end

    B --- "python/freetoken/kernel/aot_models.py"
    F --- "python/freetoken/kernel/triton/e4m3_compat.py"
    H --- "python/freetoken/kernel/triton/activation.py"
    I --- "python/freetoken/kernel/index.py"
    J --- "python/freetoken/kernel/triton/moe_router.py"
    K --- "python/freetoken/kernel/triton/moe_align.py"
    L --- "freetoken.moe.fused"
    M --- "sgl_kernel"
    N --- "freetoken.attention.fa"
```
Sources: [python/freetoken/kernel/aot_models.py:1-9](), [python/freetoken/kernel/triton/e4m3_compat.py:1-24](), [python/freetoken/kernel/triton/activation.py:1-12](), [python/freetoken/moe/fused.py:42-44](), [python/freetoken/moe/fused.py:90-94](), [python/freetoken/attention/fa.py:173-174]()

## Kernel Execution Modes

FreeToken kernels operate in three distinct modes depending on the deployment environment and hardware:

1.  **Just-In-Time (JIT):** Standard Triton behavior where kernels are compiled upon first invocation. This is used during development or when the prebuilt cache is unavailable. A working CUDA toolkit (nvcc) is required for JIT compilation [install.sh:28-30]().
2.  **Ahead-Of-Time (AOT):** Kernels for critical paths (like KV store and MoE decode) are pre-compiled. The `AotModel` class tracks `kv_groups` and `expert_formats` to generate the exact spec lists needed for pre-compilation [python/freetoken/kernel/aot_models.py:41-59]().
3.  **Hardware-Specialized:** Certain kernels utilize SM90+ (Hopper) features. For pre-SM90 GPUs, the `e4m3_compat` layer provides bit-exact emulation of FP8 (e4m3) primitives, allowing newer quantized models to run on older hardware (e.g., A100) via `torch.uint8` views.

## Key Kernel Families

### Quantized Linear Kernels
FreeToken implements a suite of Triton kernels for low-bitwidth linear operations.
*   **FP8 (W8A16/W8A8):** Per-tensor and per-block scaled GEMM/GEMV. The `fp8_block` format for experts uses FP8 weights and BF16 per-block scales [python/freetoken/moe/offload_cache.py:40-44](). The `fp8_block_scale_pad` function ensures 16-byte alignment for fused copies [python/freetoken/kernel/aot_models.py:66-70]().
*   **NVFP4 & MXFP8:** Specialized kernels for NVIDIA's 4-bit and Microscaling 8-bit formats. `nvfp4` uses packed e2m1 codes with fp8-e4m3 per-16 block scales and fp16 per-row globals [python/freetoken/moe/offload_cache.py:51-57](). `mxfp4_triton` uses transposed split-K blocks/scales with bf16 bias [python/freetoken/moe/offload_cache.py:65-74]().
*   **Compatibility:** `e4m3_native_cx` determines at compile-time whether to use hardware FP8 or software emulation.

For technical details, see [Quantized Linear Kernels (FP8, NVFP4, MXFP8)](#8.1).

Sources: [python/freetoken/moe/offload_cache.py:40-44](), [python/freetoken/moe/offload_cache.py:51-57](), [python/freetoken/moe/offload_cache.py:65-74](), [python/freetoken/kernel/aot_models.py:66-70]()

### MoE Decode and Sparse Attention
These kernels handle the high-fanout nature of MoE models and unique sparse patterns:
*   **Fused MoE Decode:** Combines routing, expert loading, and computation for NVFP4, MXFP4, and FP8-block formats. The `fused_experts_decode_impl` and `fused_experts_impl` functions handle the core logic [tests/moe/test_fused_moe.py:65-66](). These kernels are CUDA graph capturable [tests/moe/test_fused_moe.py:160-161]().
*   **MoE Alignment:** The `moe_align_block_size` function aligns token distribution across experts for block matrix multiplication, optionally using `sgl_kernel` if installed, otherwise falling back to Triton [python/freetoken/moe/fused.py:87-94]().
*   **Fused Top-K:** The `fused_topk` function performs softmax routing and selects top-k experts, using a Triton kernel `fused_topk_softmax` [python/freetoken/moe/fused.py:42-44]().
*   **Sparse Attention:** Implementations for **MiniMax-M3** and **DeepSeek-V4** sparse tiers.
*   **QSA Kernels:** Compressed-sparse attention for **Qwen3.8-Flash-Next**, including `attend`, `compress`, and `expand` operations.
*   **FlashAttention Backend:** The `FlashAttentionBackend` uses `sgl_kernel.flash_attn.flash_attn_with_kvcache` for attention operations, with a fallback to Triton if `sgl_kernel` is not installed or for unsupported architectures [python/freetoken/attention/fa.py:173-174](). It explicitly checks for SM12+ support [python/freetoken/attention/fa.py:38-43]().

For details, see [Attention, MoE, and Utility Kernels](#8.2).

Sources: [tests/moe/test_fused_moe.py:65-66](), [tests/moe/test_fused_moe.py:160-161](), [python/freetoken/moe/fused.py:87-94](), [python/freetoken/moe/fused.py:42-44](), [python/freetoken/attention/fa.py:173-174](), [python/freetoken/attention/fa.py:38-43]()

### Activation and Elementwise Kernels
FreeToken provides optimized Triton implementations for activation functions, often fused with multiplication (e.g., `SiLU-and-Mul`).
*   **Performance:** Uses PTX intrinsics for maximum throughput.
*   **Hardware Acceleration:** Utilizes **Program Descriptor List (PDL)** / `griddepcontrol` on SM90+ to minimize launch overhead.

Sources: `python/freetoken/kernel/triton/activation.py:1-12`()

## Kernel Cache Infrastructure

The `freetoken-kernel-cache` is a companion package providing pre-built binaries. It is version-synced with `torch` and `apache-tvm-ffi` to ensure ABI stability [freetoken-kernel-cache/pyproject.toml:10-12](). The build process reads `torch.version.cuda` for the wheel's local version and `torch.utils.cpp_extension.CUDA_HOME` to find `nvcc` [freetoken-kernel-cache/pyproject.toml:3-6]().

| Component | Role | Logic Reference |
| :--- | :--- | :--- |
| **AOT Registry** | Maps models to kernel shapes (e.g., `hidden_size`, `top_k`). | `[python/freetoken/kernel/aot_models.py:132-161]()` |
| **Bank Geometry** | Calculates per-expert row bytes for offload bank copies, ensuring 16-byte alignment for fused multi-bank copies. | `[python/freetoken/kernel/aot_models.py:73-128]()` |
| **Backend Dispatch** | Probes for optional native kernel packages like `flashinfer` or `sgl_kernel` and falls back to Triton if not installed [python/freetoken/kernel/backend.py:1-5](). | `[python/freetoken/kernel/backend.py:28-33]()` |
| **GPU Selection** | Binds processes to specific GPU UUIDs for stable kernel dispatch. | `[python/freetoken/gpu_select.py:8-12]()` |
| **Wheel Retagging** | The `retag-manylinux.py` script ensures that C-extension wheels are correctly tagged with their `manylinux` policy for PyPI upload, using `auditwheel` [scripts/ci/retag-manylinux.py:1-16](). | `[scripts/ci/retag-manylinux.py:39-66]()` |

Sources: [freetoken-kernel-cache/pyproject.toml:10-12](), [freetoken-kernel-cache/pyproject.toml:3-6](), [python/freetoken/kernel/aot_models.py:132-161](), [python/freetoken/kernel/aot_models.py:73-128](), [python/freetoken/kernel/backend.py:1-5](), [python/freetoken/kernel/backend.py:28-33](), [scripts/ci/retag-manylinux.py:1-16](), [scripts/ci/retag-manylinux.py:39-66]()

## Data Flow: FP8 Emulation Example

The following diagram illustrates how the kernel layer handles FP8 data on hardware that does not natively support it (pre-SM90).

**FP8 Emulation Logic Flow**
```mermaid
graph TD
    A[Input_FP8_Tensor] --> B[e4m3_kernel_view]
    B -- "Native (SM90+)" --> C[Native_FP8_Ops]
    B -- "Emulated (< SM90)" --> D[Uint8_View]
    
    subgraph "Emulation Kernel"
        D --> E[e4m3_u8_to_f32]
        E --> F[Compute_F32]
        F --> G[round_e4m3]
        G --> H[Output_Uint8]
    end
    
    C --> I[Output_FP8]
```
Sources: `python/freetoken/kernel/triton/e4m3_compat.py:70-80`(), `python/freetoken/kernel/triton/e4m3_compat.py:92-96`(), `python/freetoken/kernel/triton/e4m3_compat.py:109-125`()

---

# Page: Quantized Linear Kernels (FP8, NVFP4, MXFP8)

# Quantized Linear Kernels (FP8, NVFP4, MXFP8)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/attention/fi.py](python/freetoken/attention/fi.py)
- [python/freetoken/engine/config.py](python/freetoken/engine/config.py)
- [python/freetoken/kernel/triton/fp8_pertensor_linear.py](python/freetoken/kernel/triton/fp8_pertensor_linear.py)
- [python/freetoken/kernel/triton/minimax_m3_sparse.py](python/freetoken/kernel/triton/minimax_m3_sparse.py)
- [python/freetoken/kernel/triton/mxfp8_linear.py](python/freetoken/kernel/triton/mxfp8_linear.py)
- [python/freetoken/kernel/triton/norm.py](python/freetoken/kernel/triton/norm.py)
- [python/freetoken/layers/quantization/__init__.py](python/freetoken/layers/quantization/__init__.py)
- [python/freetoken/layers/quantization/configs/__init__.py](python/freetoken/layers/quantization/configs/__init__.py)
- [python/freetoken/layers/quantization/configs/compressed_tensors.py](python/freetoken/layers/quantization/configs/compressed_tensors.py)
- [python/freetoken/layers/quantization/configs/fp8.py](python/freetoken/layers/quantization/configs/fp8.py)
- [python/freetoken/layers/quantization/configs/mxfp4.py](python/freetoken/layers/quantization/configs/mxfp4.py)
- [python/freetoken/layers/quantization/linear/nvfp4.py](python/freetoken/layers/quantization/linear/nvfp4.py)
- [python/freetoken/layers/quantization/names.py](python/freetoken/layers/quantization/names.py)
- [python/freetoken/models/glm4_moe/weight.py](python/freetoken/models/glm4_moe/weight.py)
- [python/freetoken/models/loader.py](python/freetoken/models/loader.py)
- [tests/kernels/test_fp8_pertensor_linear.py](tests/kernels/test_fp8_pertensor_linear.py)

</details>



This page details the Triton-based linear kernel implementations in FreeToken. These kernels are designed to optimize inference by maintaining weights in low-precision formats (FP8, NVFP4, MXFP8) and executing high-throughput matmuls that minimize memory bandwidth usage during the decode phase.

## Overview and Hardware Dispatch

FreeToken implements a pluggable system for quantized linear layers. The engine selects between different Triton kernels based on the quantization format of the checkpoint and the current batch size ($M$).

For small batch sizes (decode), kernels typically use a **split-K GEMV** strategy to maximize GPU utilization when the operation is memory-bandwidth bound [python/freetoken/kernel/triton/fp8_pertensor_linear.py:108-113](). For larger batch sizes (prefill), the system dispatches to **W8A16 GEMM** kernels or hardware-accelerated `torch._scaled_mm` when available (e.g., on NVIDIA Hopper/Ada architectures) [python/freetoken/kernel/triton/fp8_pertensor_linear.py:192-205]().

### Data Flow: Checkpoint to Kernel

The following diagram illustrates how weights are transformed from HuggingFace/ModelOpt checkpoints into the formats required by the Triton kernels.

**Weight Loading and Dequantization Logic**
```mermaid
graph TD
    subgraph "Checkpoint Space (CPU/Disk)"
        A["safetensors Shard"] -- "_load_maybe_quantized" --> B{"Quant Type?"}
        B -- "NVFP4 (W4A16)" --> C["_dequant_nvfp4_weight"]
        B -- "FP8 (W8A16)" --> D["_dequant_fp8_weight"]
        B -- "BF16" --> E["Identity"]
    end

    subgraph "Kernel Execution Space (GPU)"
        F["Fp8PerTensorLinear"] --> G["_gemv_splitk_kernel (M=1)"]
        F --> H["_gemm_kernel (M>1)"]
        I["Mxfp8Linear"] --> J["_mxfp8_gemv_m1_splitk_kernel"]
    end

    C -.-> F
    D -.-> F
    E -.-> F
```
Sources: [python/freetoken/models/loader.py:154-160](), [python/freetoken/kernel/triton/fp8_pertensor_linear.py:108-113](), [python/freetoken/kernel/triton/mxfp8_linear.py:73-81]()

---

## FP8 Per-Tensor Linear (W8A16 / W8A8)

Used primarily by **Qwen3.5** and **DeepSeek-V4** dense projections, these kernels handle `float8_e4m3fn` weights with per-tensor or piecewise-constant scales.

### Implementation Details
- **W8A16 Decode (GEMV):** Activations remain in `bfloat16`. The kernel reads FP8 weights, upcasts to `float32` in-register (via `e4m3_u8_to_f32` or native cast), and accumulates in `float32` [python/freetoken/kernel/triton/fp8_pertensor_linear.py:16-18](), [python/freetoken/kernel/triton/fp8_pertensor_linear.py:128-139](). The per-row scale is applied during the final reduction step in `_splitk_reduce_kernel` [python/freetoken/kernel/triton/fp8_pertensor_linear.py:144-154]().
- **Fused Projections:** For layers like `qkv_proj`, multiple scalars are concatenated into a single `weight_scale` vector. The kernel treats this as a piecewise-constant per-row scale [python/freetoken/kernel/triton/fp8_pertensor_linear.py:11-14]().
- **W8A8 (torch._scaled_mm):** If an `input_scale` is provided and the hardware supports `sm_89+`, the kernel dispatches to the native NVIDIA scaled matmul for maximum prefill performance [python/freetoken/kernel/triton/fp8_pertensor_linear.py:192-205]().

### Key Entities
| Class/Function | Role |
| :--- | :--- |
| `Fp8PerTensorLinear` | Standard linear layer wrapper for FP8 weights [python/freetoken/kernel/triton/fp8_pertensor_linear.py:218]() |
| `Fp8PerTensorColMerged` | Handles fused projections (e.g., QKV) with multiple scales [python/freetoken/kernel/triton/fp8_pertensor_linear.py:254]() |
| `_gemv_splitk_kernel` | Triton JIT function for split-K GEMV reduction [python/freetoken/kernel/triton/fp8_pertensor_linear.py:108]() |

Sources: [python/freetoken/kernel/triton/fp8_pertensor_linear.py:1-40](), [tests/kernels/test_fp8_pertensor_linear.py:1-8]()

---

## MXFP8 Linear (Microscaling)

The MXFP8 implementation supports the **MiniMax-M3** model family. It uses a block-scaled format where weights are `fp8-e4m3` and scales are `e8m0` exponent codes shared across blocks of 32 elements [python/freetoken/kernel/triton/mxfp8_linear.py:3-6]().

### Kernel Architecture
1. **GEMV Strategy:** For $M \le 256$, custom Triton GEMV kernels are used (`_mxfp8_gemv_m1_splitk_kernel` for $M=1$ and `_mxfp8_gemv_splitk_kernel` for small batches) [python/freetoken/kernel/triton/mxfp8_linear.py:69-72](). It loads the `e8m0` codes, computes `tl.exp2(codes - 127.0)`, and applies this scale to the 32-wide inner axis [python/freetoken/kernel/triton/mxfp8_linear.py:112-114]().
2. **Memory Efficiency:** Small batches read the FP8 weight directly, halving the memory traffic compared to `bfloat16` weights [python/freetoken/kernel/triton/mxfp8_linear.py:7-9]().
3. **Prefill Fallback:** For $M > 256$, the weight is dequantized to `bfloat16` via `mxfp8_dequant` and processed via `cuBLAS` to take advantage of optimized matrix-matrix multiplication routines [python/freetoken/kernel/triton/mxfp8_linear.py:10-12](), [python/freetoken/kernel/triton/mxfp8_linear.py:45-60]().

**MXFP8 Dequantization and GEMV Dispatch**
```mermaid
graph LR
    subgraph "Mxfp8Linear.forward"
        Input["x (M, K)"] --> CheckM{"M <= 256?"}
        CheckM -- "Yes" --> GEMV["_mxfp8_gemv_splitk_kernel"]
        CheckM -- "No" --> Dequant["mxfp8_dequant (to BF16)"]
        Dequant --> CUBLAS["torch.matmul (cuBLAS)"]
    end

    subgraph "Triton Kernel"
        GEMV --> LoadW["Load FP8 Weight"]
        GEMV --> LoadS["Load E8M0 Scales"]
        LoadS --> Exp2["tl.exp2(codes - 127)"]
        Exp2 --> Dot["tl.dot (Lossless in BF16)"]
    end
```
Sources: [python/freetoken/kernel/triton/mxfp8_linear.py:45-61](), [python/freetoken/kernel/triton/mxfp8_linear.py:69-72](), [python/freetoken/kernel/triton/mxfp8_linear.py:119-130]()

---

## NVFP4 Linear (Dense and Expert)

NVFP4 is utilized for high-compression layers in **DeepSeek-V4** and **Qwen3.5-MoE**. It employs a two-level scaling approach: a block-wise scale (`weight_scale`) and a global per-tensor scale (`weight_scale_2`) [python/freetoken/models/glm4_moe/weight.py:86-86]().

### Implementation Features
- **W4A16 Dequantization:** Weights are stored as `uint8` (packing two 4-bit elements). The `dequant_nvfp4` kernel expands these to `bfloat16` using the formula `fp4 * block_scale * global_scale` [python/freetoken/layers/quantization/linear/nvfp4.py:100-107]().
- **Expert Banks:** Routed experts in MoE models are stored in NVFP4 format to maximize the number of experts that can be cached in GPU VRAM [python/freetoken/models/glm4_moe/weight.py:28-37]().
- **Hardware Requirement:** The NVFP4 dequantization kernel is GPU-only; checkpoint conversion paths that load on CPU must move tensors to CUDA to perform the dequantization [python/freetoken/layers/quantization/linear/nvfp4.py:100-107]().

Sources: [python/freetoken/models/glm4_moe/weight.py:28-37](), [python/freetoken/layers/quantization/linear/nvfp4.py:100-107]()

### Quantization Configurations and Names

FreeToken uses a flexible system for defining and applying quantization schemes. The `freetoken.layers.quantization` module provides the core infrastructure.

**Quantization Configuration Flow**
```mermaid
graph TD
    A[EngineConfig] --> B{set_quant_config(QuantConfig)}
    B --> C[get_quant_config()]
    C --> D[ModelSpec.model_config]
    D --> E[QuantConfig.scheme_for_name(name)]
    E --> F[QuantMethod.select_kernel()]
    F --> G[LinearKernel / MoEKernel]

    subgraph "Quantization Configs"
        QC_Base[QuantConfig]
        QC_No[NoQuantConfig]
        QC_ModelOpt[ModelOptConfig]
        QC_CT[CompressedTensorsConfig]
        QC_FP8[Fp8BlockConfig]
        QC_MXFP4[Mxfp4Config]
    end

    subgraph "Quantization Schemes"
        QS_NVFP4[NVFP4_scheme]
        QS_FP8_Tensor[FP8_tensor_scheme]
        QS_FP8_Block[FP8_block_scheme]
        QS_MXFP4[MXFP4_scheme]
    end

    QC_Base --> QC_No
    QC_Base --> QC_ModelOpt
    QC_Base --> QC_CT
    QC_Base --> QC_FP8
    QC_Base --> QC_MXFP4

    QC_CT --> QS_NVFP4
    QC_CT --> QS_FP8_Tensor
    QC_CT --> QS_FP8_Block

    QC_FP8 --> QS_FP8_Block
    QC_FP8 --> QS_FP8_Tensor
    QC_FP8 --> QS_MXFP4

    QC_MXFP4 --> QS_MXFP4
```
Sources: [python/freetoken/engine/config.py:10](), [python/freetoken/layers/quantization/configs/__init__.py:22-32](), [python/freetoken/layers/quantization/configs/compressed_tensors.py:13-24](), [python/freetoken/layers/quantization/configs/fp8.py:18-24](), [python/freetoken/layers/quantization/configs/mxfp4.py:18-18]()

- **`QuantConfig`**: An abstract base class for quantization configurations [python/freetoken/layers/quantization/configs/base.py:10]().
- **`set_quant_config` / `get_quant_config`**: Global functions to set and retrieve the active `QuantConfig` for the current model [python/freetoken/layers/quantization/configs/__init__.py:22-32](). This is typically set once by `EngineConfig` during model loading [python/freetoken/engine/config.py:10]().
- **`quant_method_for`**: Determines the appropriate `QuantMethod` for a given layer based on the active `QuantConfig` [python/freetoken/layers/quantization/configs/__init__.py:13-15]().
- **`QuantKind`**: An enum representing the type of quantization (e.g., `NVFP4`, `FP8_TENSOR`, `FP8_BLOCK`, `MXFP4`) [python/freetoken/layers/quantization/scheme.py:10]().
- **`QuantScheme`**: Defines the properties of a quantization scheme, including the `QuantKind`, input/output precision, and whether it uses per-row or per-tensor scaling [python/freetoken/layers/quantization/scheme.py:20]().
- **`NameMap`**: Used to map FreeToken's internal attribute paths to checkpoint module names, handling root renames, segment renames, and packed (fused) layers [python/freetoken/layers/quantization/names.py:63-87]().

### Specific Quantization Configs

- **`ModelOptConfig`**: Handles `MIXED_PRECISION` checkpoints from NVIDIA ModelOpt, which typically use FP8 for dense layers and NVFP4 for experts.
- **`CompressedTensorsConfig`**: Supports `llm-compressor` exports, defining schemes for `NVFP4`, `FP8_TENSOR`, and `FP8_BLOCK` based on `config_groups` [python/freetoken/layers/quantization/configs/compressed_tensors.py:13-24]().
- **`Fp8BlockConfig`**: Specifically for DeepSeek-V3/V4 style FP8 block quantization (128x128 blocks) and its `e8m0` variant, as well as MXFP4 experts [python/freetoken/layers/quantization/configs/fp8.py:18-24]().
- **`Mxfp4Config`**: Used for `gpt-oss` models where stacked expert containers are MXFP4 [python/freetoken/layers/quantization/configs/mxfp4.py:18-18]().

Sources: [python/freetoken/layers/quantization/__init__.py:29-34](), [python/freetoken/layers/quantization/configs/compressed_tensors.py:13-24](), [python/freetoken/layers/quantization/configs/fp8.py:18-24](), [python/freetoken/layers/quantization/configs/mxfp4.py:18-18]()

---

## Auxiliary Normalization and Activation Kernels

Quantized linear layers are often preceded by normalization or followed by gated activations. FreeToken provides optimized Triton implementations for these element-wise operations.

- **RMSNorm:** A single-pass Triton implementation that covers the entire hidden row with one block to minimize memory reads [python/freetoken/kernel/triton/norm.py:4-6](). It supports standard and Gemma-style `(1 + w)` scaling [python/freetoken/kernel/triton/norm.py:69-72]().
- **Gated Activations:** Implementations for `silu_and_mul`, `gelu_and_mul`, and `swigluoai_and_mul` [python/freetoken/kernel/triton/activation.py:143-166](). These use Hopper PDL (Grid Dependency Control) to hide launch latency during decode [python/freetoken/kernel/triton/activation.py:8-11]().

Sources: [python/freetoken/kernel/triton/norm.py:1-25](), [python/freetoken/kernel/triton/activation.py:1-33]()

---

## Testing and Verification

Quantized kernels are verified against high-precision reference implementations to ensure numeric parity.

- **Numeric Tolerance:** FP8 kernels are held to a relative error of $< 2e-2$ compared to a `float32` dequantized reference [tests/kernels/test_fp8_pertensor_linear.py:66]().
- **Consistency:** Tests ensure that the numeric scheme remains identical regardless of batch size (e.g., $M=1$ vs $M=8$), ensuring that generated text is reproducible [tests/kernels/test_fp8_pertensor_linear.py:92-106]().
- **Layer Loading:** `Fp8PerTensorLinear` and `Fp8PerTensorColMerged` are tested for correct state-dict loading, specifically verifying the detection of uniform vs. piecewise-constant scales [tests/kernels/test_fp8_pertensor_linear.py:108-132]().

Sources: [tests/kernels/test_fp8_pertensor_linear.py:57-67](), [tests/kernels/test_fp8_pertensor_linear.py:92-106]()

---

# Page: Attention, MoE, and Utility Kernels

# Attention, MoE, and Utility Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/attention/linear.py](python/freetoken/attention/linear.py)
- [python/freetoken/engine/graph.py](python/freetoken/engine/graph.py)
- [python/freetoken/kernel/fla/l2norm.py](python/freetoken/kernel/fla/l2norm.py)
- [python/freetoken/kernel/triton/hc.py](python/freetoken/kernel/triton/hc.py)
- [python/freetoken/kernel/triton/moe_router.py](python/freetoken/kernel/triton/moe_router.py)
- [python/freetoken/kernel/triton/moe_shared_gate.py](python/freetoken/kernel/triton/moe_shared_gate.py)
- [python/freetoken/kernel/triton/ple.py](python/freetoken/kernel/triton/ple.py)
- [python/freetoken/kernel/triton/qsa/__init__.py](python/freetoken/kernel/triton/qsa/__init__.py)
- [python/freetoken/kernel/triton/rope.py](python/freetoken/kernel/triton/rope.py)
- [python/freetoken/kernel/triton/sampling.py](python/freetoken/kernel/triton/sampling.py)
- [python/freetoken/layers/rotary.py](python/freetoken/layers/rotary.py)
- [tests/kernels/test_triton_attention.py](tests/kernels/test_triton_attention.py)

</details>



This page details the specialized Triton and C++ kernels used for high-performance Mixture-of-Experts (MoE) decoding, sparse attention mechanisms, and the QSA compressed-sparse attention system. FreeToken implements a hybrid execution model where MoE layers can be dispatched to GPU Triton kernels (supporting **NVFP4**, **MXFP4**, and **FP8-block** formats) or a high-bandwidth CPU C++ extension.

## MoE Decode Kernels

The MoE decode path is optimized for low-latency inference where activations are routed to a subset of experts. FreeToken uses fused kernels to minimize memory overhead and maximize throughput across various quantization formats.

### Fused MoE Execution
The `FusedMoeTriton` backend handles the execution of MoE layers by grouping tokens by their routed experts. For formats like **NVFP4** and **MXFP4**, the kernels perform on-the-fly dequantization and accumulation.

*   **NVFP4/MXFP4 Support**: These kernels are designed for Blackwell and newer architectures, but provide software fallbacks for older hardware. They utilize block-based scaling to maintain precision.
*   **FP8 Block-Scale**: Implements the DeepSeek-V3/V4 style MoE where weights are stored in FP8 with block-level scaling factors.
*   **Fused Router**: The `fused_topk_softmax` kernel [python/freetoken/kernel/triton/moe_router.py:109-114]() performs a fused softmax over all experts followed by a top-k selection. It uses a single warp per program for small expert counts to stay occupancy-bound [python/freetoken/kernel/triton/moe_router.py:126-130]().
*   **Shared Expert Epilogue**: For models with shared experts (like Qwen3.8-Flash-Next), `shared_gate_sigmoid` [python/freetoken/kernel/triton/moe_shared_gate.py:59-60]() computes the gating factor, and `shared_gate_mul_add` [python/freetoken/kernel/triton/moe_shared_gate.py:110-112]() fuses the routed and shared expert outputs.

### CPU MoE C++ Extension
For models that exceed GPU VRAM, FreeToken offloads expert computation to the CPU. The `cpu_moe_ext.cpp` extension provides a high-performance GEMV implementation utilizing **AVX-512** and **AVX2** instructions.

| Feature | Implementation Detail |
| :--- | :--- |
| **Threading** | Persistent worker pool to avoid thread creation overhead during the decode loop [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:9-11](). |
| **ISA Dispatch** | Runtime selection between `dot_avx512bf16`, `dot_avx512f`, and `dot_avx2` based on CPU capabilities [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:15-16](). |
| **Memory Access** | Uses software prefetching (`_mm_prefetch`) to maximize sustained RAM bandwidth [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:98-101](). |
| **CUDA Integration** | Exposed via `cudaLaunchHostFunc` to remain compatible with CUDA Graph capture [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:5-7](). |

**Sources:** [python/freetoken/kernel/triton/moe_router.py:1-160](), [python/freetoken/kernel/triton/moe_shared_gate.py:1-137](), [python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp:1-163]()

---

## QSA Compressed-Sparse Attention

Qwen3.8-Flash-Next uses **QSA (Query-Sparse Attention)**, which attends to a subset of blocks selected by an indexer. This is implemented via a multi-stage Triton pipeline in `freetoken/kernel/triton/qsa/`.

### QSA Implementation Pipeline
1.  **Compression**: `qsa_compress_groups` [python/freetoken/kernel/triton/qsa/compress.py:205-207]() pools keys into a compressed slab. Older group members are fetched from a "pending ring" while new ones come from raw index keys [python/freetoken/kernel/triton/qsa/compress.py:64-66]().
2.  **Indexing**: `qsa_index_norm_rope` [python/freetoken/kernel/triton/qsa/compress.py:107-113]() applies RMSNorm and Rotary Positional Embeddings (RoPE) to the index keys/queries.
3.  **Scoring**: `qsa_mqa_paged` [python/freetoken/kernel/triton/qsa/score.py:118-129]() computes block-level importance scores by performing MQA between the index query and the compressed slab.
4.  **Top-K**: `qsa_block_topk` [python/freetoken/kernel/triton/qsa/topk.py:129-142]() performs an exact radix-select on scores to find the best blocks. For wide rows, it uses a two-phase split-radix approach [python/freetoken/kernel/triton/qsa/topk.py:13-19]().
5.  **Expansion**: `expand_qsa_block_indices` [python/freetoken/kernel/triton/qsa/expand.py:85-93]() converts block IDs back to token indices and includes the causal tail of the current open group.
6.  **Sparse Attend**: `qsa_sparse_paged_attention` [python/freetoken/kernel/triton/qsa/qsa_sparse.py:22-23]() performs the final GQA over the selected sparse tokens.

**Data Flow: QSA Sparse Attention Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Logic)"
        Tokens["Input Tokens"]
        Slab["Compressed Index Slab"]
        Selected["Sparse Token Subset"]
    end

    subgraph "Code Entity Space (Implementation)"
        compress["qsa_compress_groups"]
        score["qsa_mqa_paged"]
        topk["qsa_block_topk"]
        expand["expand_qsa_block_indices"]
        attend["qsa_sparse_paged_attention"]
    end

    Tokens --> compress
    compress --> Slab
    Slab --> score
    score --> topk
    topk --> expand
    expand --> Selected
    Selected --> attend
    attend --> Output["Final Hidden States"]
```
**Sources:** [python/freetoken/attention/qsa_sparse.py:1-30](), [python/freetoken/kernel/triton/qsa/compress.py:1-210](), [python/freetoken/kernel/triton/qsa/score.py:1-191](), [python/freetoken/kernel/triton/qsa/topk.py:1-142](), [python/freetoken/kernel/triton/qsa/expand.py:1-131]()

---

## Hyper-Connection (HC) and PLE Kernels

Qwen3.8-Flash-Next introduces Hyper-Connection (HC) residual blocks and Per-Layer Embedding (PLE) n-gram tables, requiring specialized Triton kernels.

### Hyper-Connection Kernels
*   **Grouped Gemma RMSNorm**: `grouped_gemma_rmsnorm` [python/freetoken/kernel/triton/hc.py:66-67]() applies RMSNorm to grouped hidden states, supporting both shared and grouped affine weights [python/freetoken/kernel/triton/hc.py:44-48]().
*   **HC Gate Mix**: `hc_gate_mix` [python/freetoken/kernel/triton/hc.py:174-175]() unrolls a constexpr loop to mix streams, avoiding latency penalties at large sequence lengths [python/freetoken/kernel/triton/hc.py:159-162]().
*   **HC Combine**: `hc_combine` [python/freetoken/kernel/triton/hc.py:243-248]() fuses the residual connection with the block output using injection logits.

### PLE UVA Gather
The PLE n-gram table is a massive ~47.7 GiB FP8 allocation residing in pinned host memory [python/freetoken/kernel/triton/ple.py:6-9](). The `ple_gather_rows` [python/freetoken/kernel/triton/ple.py:63-71]() kernel allows the GPU to dereference this table directly over PCIe using Unified Virtual Addressing (UVA). It includes software decoding for `e4m3` FP8 formats on hardware that lacks native support [python/freetoken/kernel/triton/ple.py:49-51]().

**System Mapping: HC and PLE Infrastructure**
```mermaid
graph LR
    subgraph "System Concepts"
        HC_Block["Hyper-Connection Block"]
        UVA_Table["Host-Resident PLE Table"]
    end

    subgraph "Code Entities"
        hc_combine_fn["hc_combine()"]
        hc_gate_mix_fn["hc_gate_mix()"]
        ple_gather_fn["ple_gather_rows()"]
        e4m3_decode["e4m3_u8_to_f32()"]
    end

    HC_Block --- hc_combine_fn
    HC_Block --- hc_gate_mix_fn
    UVA_Table --- ple_gather_fn
    ple_gather_fn --> e4m3_decode
```
**Sources:** [python/freetoken/kernel/triton/hc.py:1-255](), [python/freetoken/kernel/triton/ple.py:1-95]()

---

## MiniMax-M3 and DSV4 Sparse Attention

### MiniMax-M3 Sparse Attention
MiniMax-M3 utilizes a block-sparse GQA mechanism.
1.  **Block Scores**: `score[h, q, blk] = max(dot(iq, ik))` over 128-token blocks [python/freetoken/kernel/triton/minimax_m3_sparse.py:24-26]().
2.  **Top-K Selection**: Uses a bitonic sort helper to select the highest-scoring blocks for the attention phase [python/freetoken/kernel/triton/minimax_m3_sparse.py:57-97]().

### DeepSeek-V4 Sparse Attention (DSV4)
DSV4 kernels handle sparsity masks and compressed KV layouts.
*   **Page-Aligned Access**: DSV4 kernels address FLAT slabs using a `block_rows` table [python/freetoken/kernel/triton/minimax_m3_sparse.py:7-14]().
*   **Split-K Decoding**: For long sequences, the decode kernel uses split-K work partitioning across blocks with a final Log-Sum-Exp (LSE) merge [python/freetoken/kernel/triton/minimax_m3_sparse.py:33-34]().

**Sources:** [python/freetoken/kernel/triton/minimax_m3_sparse.py:1-160]()

---

## FLA/KDA Recurrent Kernels

FreeToken supports Flash Linear Attention (FLA) and Kernelized Deep Attention (KDA) through specialized kernels, primarily for models like GLM-5.3-Flash and Qwen3.8-Flash-Next. These kernels manage recurrent states efficiently.

The `FLAMetadata` structure [python/freetoken/attention/linear.py:13-29]() and its builder `build_fla_metadata` [python/freetoken/attention/linear.py:47-57]() optimize GatedDeltaNet (GDN) kernels by replacing synchronous H2D copies with pinned host staging and non-blocking transfers. For decode, `cu_seqlens` is a simple `arange(bs+1)` and `cache_indices` are directly from `batch.linear_table_idx` [python/freetoken/attention/linear.py:67-71](). During prefill, `cu_seqlens` is a cumsum of query lengths, and `has_initial_state` flags indicate if a request continues a cached prefix [python/freetoken/attention/linear.py:75-77]().

Hybrid-radix tracking for FLA/KDA states is managed by `_build_track_metadata` [python/freetoken/attention/linear.py:94-137](). This function snapshots GDN states at mid-chunk boundaries for requests crossing `CHUNK_SIZE` aligned boundaries, storing them in a ping-pong slot.

**Sources:** [python/freetoken/attention/linear.py:1-140]()

---

## RoPE, Norm, Activation, and Sampling Kernels

FreeToken includes a suite of optimized utility kernels for common operations.

### Rotary Positional Embeddings (RoPE)
The `_rope_tiled` Triton kernel [python/freetoken/kernel/triton/rope.py:28-91]() applies RoPE to query and key tensors in place. It supports both NeoX (half-rotation) and interleaved (GPT-J) layouts [python/freetoken/kernel/triton/rope.py:134](). The kernel gathers `cos` and `sin` values from a pre-computed cache based on token positions [python/freetoken/kernel/triton/rope.py:51-55]().

For multimodal RoPE (M-RoPE), the `_mrope_tiled` kernel [python/freetoken/kernel/triton/rope.py:146-184]() handles 3-axis positions (t/h/w) where a `section_table` determines which axis's position to use for each frequency slot [python/freetoken/kernel/triton/rope.py:168-171]().

### Normalization and Activation
*   **L2Norm**: The `l2norm_fwd_kernel` [python/freetoken/kernel/fla/l2norm.py:56-71]() and `l2norm_fwd_kernel1` [python/freetoken/kernel/fla/l2norm.py:23-44]() kernels provide L2 normalization, used in some linear attention variants.
*   **HC SiLU**: `_hc_silu_kernel` [python/freetoken/kernel/triton/hc.py:93-117]() implements the SiLU activation function scaled by the hyper-connection count.

### Sampling Kernels
The `freetoken.kernel.triton.sampling` module provides multi-CTA (split-vocab) Triton sampling operations, including softmax, top-k, top-p, and combined draw.
*   **Multi-CTA Softmax**: `_sm_partial` [python/freetoken/kernel/triton/sampling.py:71-99]() and `_sm_finalize` [python/freetoken/kernel/triton/sampling.py:103-131]() implement an online softmax where each row is split across multiple CTAs to utilize the entire GPU [python/freetoken/kernel/triton/sampling.py:7-8]().
*   **Top-K/Top-P**: These kernels use a binning approach over the FP32 bit pattern to find thresholds without candidate buffers or host synchronization [python/freetoken/kernel/triton/sampling.py:10-17]().
*   **Inverse-CDF Draw**: `_draw_part` [python/freetoken/kernel/triton/sampling.py:173-184]() performs a multi-CTA inverse-CDF draw for token selection.

**Sources:** [python/freetoken/kernel/triton/rope.py:1-270](), [python/freetoken/layers/rotary.py:1-362](), [python/freetoken/kernel/fla/l2norm.py:1-147](), [python/freetoken/kernel/triton/hc.py:93-134](), [python/freetoken/kernel/triton/sampling.py:1-650]()

---

## Kernel Compilation and Loading

FreeToken employs two strategies for kernel management:

1.  **AOT (Ahead-of-Time) Compilation**: Critical kernels are pre-compiled and packaged into the `freetoken-kernels` wheel to eliminate first-token latency.
2.  **JIT (Just-in-Time) Cache**: Triton kernels that are not pre-compiled are cached in `~/.cache/freetoken/triton`.

CUDA graph capture is used to optimize decode performance for various batch sizes. The `GraphCaptureBuffer` [python/freetoken/engine/graph.py:22-48]() stores persistent tensors for inputs like `input_ids`, `out_loc`, `positions`, and `mrope_positions`. During graph capture, `set_batch` [python/freetoken/engine/graph.py:50-65]() points batch tensors to these persistent buffers, ensuring stable addresses for captured kernels. This is particularly important for `FLAMetadata` [python/freetoken/engine/graph.py:60-64]() where `cu_seqlens` and `cache_indices` are persistent.

**Sources:** [python/freetoken/attention/linear.py:1-140](), [python/freetoken/engine/graph.py:1-232]()

---

# Page: Tokenizer, Prompt Rendering, and Reasoning Effort

# Tokenizer, Prompt Rendering, and Reasoning Effort

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/message/tokenizer.py](python/freetoken/message/tokenizer.py)
- [python/freetoken/message/utils.py](python/freetoken/message/utils.py)
- [python/freetoken/server/api_models.py](python/freetoken/server/api_models.py)
- [python/freetoken/server/model_meta.py](python/freetoken/server/model_meta.py)
- [python/freetoken/tokenizer/effort.py](python/freetoken/tokenizer/effort.py)
- [python/freetoken/tokenizer/server.py](python/freetoken/tokenizer/server.py)
- [python/freetoken/tokenizer/tokenize.py](python/freetoken/tokenizer/tokenize.py)
- [tests/server/test_effort_dialect.py](tests/server/test_effort_dialect.py)
- [tests/server/test_think_gears.py](tests/server/test_think_gears.py)
- [tests/tokenizer/test_effort.py](tests/tokenizer/test_effort.py)
- [tests/tokenizer/test_resolve_thinking_mode.py](tests/tokenizer/test_resolve_thinking_mode.py)
- [tests/tokenizer/test_tokenize.py](tests/tokenizer/test_tokenize.py)

</details>



This page describes FreeToken's tokenizer and prompt rendering subsystem, which is responsible for transforming high-level chat messages and tool definitions into the raw token sequences consumed by the inference engine. It covers the `TokenizeManager`, chat template rendering (including Jinja and the specialized DSV4 encoder paths), message backends, and the dynamic discovery and quantization of reasoning effort and thinking modes.

This is a PARENT page. For detailed information on specific topics, please refer to the child pages:
- [Chat Templates and Message Backends](#9.1) — Detail of the message module: role/content normalization, template dialects, tool schema rendering, and DSV4 native encoder.
- [Reasoning Effort and Thinking Modes](#9.2) — EffortProfile/ThinkingProfile discovery, effort dialects per model, think-gear probing and how effort maps to generation parameters.

## TokenizeManager

The `TokenizeManager` is the central component for prompt construction. It encapsulates the tokenizer instance and manages the discovery of model-specific capabilities such as thinking modes and reasoning effort levels.

### Key Responsibilities
- **Prompt Rendering**: Converting message lists (OpenAI/Anthropic format) into strings using Jinja templates or the DSV4 encoder [python/freetoken/tokenizer/tokenize.py:77-86]().
- **Tokenization**: Converting rendered strings into `torch.Tensor` input IDs [python/freetoken/tokenizer/tokenize.py:58-75]().
- **Special Token Handling**: Ensuring that special tokens (like BOS) are not doubled when using templates that already include them. For templated prompts, `add_special_tokens` is set to `False` [python/freetoken/tokenizer/tokenize.py:63-73]().
- **Profile Discovery**: Dynamically probing the model's chat template to determine supported reasoning gears and thinking controls [python/freetoken/tokenizer/tokenize.py:120-141]().

### Data Flow: Message to Tokens

The following diagram traces the flow from a `TokenizeMsg` to the final `input_ids`.

| System Concept | Code Entity |
| :--- | :--- |
| Message Container | `freetoken.message.TokenizeMsg` [python/freetoken/message/tokenizer.py:69]() |
| Orchestrator | `freetoken.tokenizer.tokenize.TokenizeManager` [python/freetoken/tokenizer/tokenize.py:49]() |
| Template Engine | `transformers.PreTrainedTokenizerBase.apply_chat_template` |
| DSV4 Path | `freetoken.tokenizer.tokenize._apply_dsv4_chat_encoder` [python/freetoken/tokenizer/tokenize.py:119]() |

```mermaid
graph TD
    A["TokenizeMsg (text, tools, params)"] --> B["TokenizeManager.render_prompt"]
    B --> C{"Has DSV4 Encoder?"}
    C -- "Yes" --> D["_apply_dsv4_chat_encoder"]
    C -- "No" --> E["tokenizer.apply_chat_template (Jinja)"]
    D --> F["Rendered Prompt String"]
    E --> F
    F --> G["tokenizer.encode"]
    G --> H["torch.Tensor (int32)"]
    
    subgraph "Sanitization Layer"
    B -.-> I["_sanitize_effort"]
    I -.-> J["quantize_effort"]
    end
```
**Sources:** [python/freetoken/tokenizer/tokenize.py:49-75](), [python/freetoken/tokenizer/tokenize.py:77-119](), [python/freetoken/tokenizer/effort.py:121](), [python/freetoken/message/tokenizer.py:69]()

## Chat Template Rendering

FreeToken supports two primary rendering paths to ensure compatibility with diverse model families. For details, see [Chat Templates and Message Backends](#9.1).

### Jinja Template Path
For models like Qwen, Llama, and Gemma, FreeToken uses the standard HuggingFace Jinja2 templates. The `TokenizeManager` broadcasts reasoning effort parameters across multiple common keys (e.g., `reasoning_effort`, `reasoning_strength`) to ensure the template catches the intended value [python/freetoken/tokenizer/tokenize.py:100-108]().

### DSV4 Encoder Path
DeepSeek-V4 models often require a specialized Python-based encoder (`encoding_dsv4.py`) rather than a Jinja template.
- **Dynamic Loading**: The manager looks for an `encoding` directory in the model path and loads `encoding_dsv4.py` using `importlib` if present [python/freetoken/tokenizer/tokenize.py:173-196]() (not shown in provided snippet, but implied by `_load_dsv4_encoder_if_needed`).
- **Argument Normalization**: Tool call arguments are normalized to JSON strings via `_dsv4_arguments_str` before being passed to the DSV4 encoder to prevent template errors [tests/tokenizer/test_tokenize.py:178-187]().
- **Thinking Mode**: Thinking mode is automatically resolved based on the presence of tools or explicit flags [python/freetoken/tokenizer/tokenize.py:26-43]().

**Sources:** [python/freetoken/tokenizer/tokenize.py:96-118](), [tests/tokenizer/test_tokenize.py:92-127](), [tests/tokenizer/test_tokenize.py:178-187](), [tests/tokenizer/test_resolve_thinking_mode.py:12-20]()

## Reasoning Effort and Thinking Profiles

FreeToken uses a dynamic discovery system to handle the "Reasoning Effort" (or "Reasoning Strength") dialect of different models. Instead of hardcoding a list of supported models, it probes the tokenizer's template at runtime. For details, see [Reasoning Effort and Thinking Modes](#9.2).

### Effort Quantization
Clients provide effort levels (e.g., "low", "medium", "high"). FreeToken maps these onto the model's specific vocabulary using `EFFORT_SCALE` [python/freetoken/tokenizer/effort.py:20-28]().
- **Distance Threshold**: If a requested level is further than `_MAX_QUANTIZE_DISTANCE` (0.15) on the scale from any supported gear, it drops to the model's default to avoid unintended escalation [python/freetoken/tokenizer/effort.py:118-145]().
- **"Max" Protection**: The "max" gear is treated as an extreme opt-in and is never reached via rounding from other levels [python/freetoken/tokenizer/effort.py:121-130]().

### Dynamic Probing
The `EffortProfile` and `ThinkingProfile` are populated by `probe_effort_profile` and `probe_thinking_profile`. Probing involves rendering small "ping" messages through the template with different keyword arguments [python/freetoken/tokenizer/effort.py:171]().

| Class | Purpose |
| :--- | :--- |
| `EffortProfile` | Stores supported gears, the default gear, and whether the model validates input or uses the `strength_dialect` [python/freetoken/tokenizer/effort.py:76-95](). |
| `ThinkingProfile` | Tracks if thinking is toggleable, if an "adaptive" mode exists, and the `default_state` [python/freetoken/tokenizer/effort.py:98-111](). |

```mermaid
sequenceDiagram
    participant TM as TokenizeManager
    participant P as Probe Logic
    participant T as Tokenizer/Template
    
    TM->>P: effort_profile()
    P->>T: Render with "low"
    T-->>P: Output A
    P->>T: Render with "high"
    T-->>P: Output B
    Note over P: If Output A != Output B,<br/>model consumes effort.
    P->>T: Render with invalid gear
    T-->>P: Exception / No Change
    Note over P: If Exception,<br/>model validates effort.
    P-->>TM: Return EffortProfile
```
**Sources:** [python/freetoken/tokenizer/effort.py:171-210](), [python/freetoken/tokenizer/tokenize.py:120-141](), [tests/tokenizer/test_effort.py:33-45]()

## Thinking Mode Resolution

The `resolve_thinking_mode` function serves as the single source of truth for determining if a request should trigger reasoning behaviors.

- **Forced Thinking**: If `tools` are provided, thinking mode is forced to `thinking` because models like DSV4 only emit well-formed tool calls in this mode [python/freetoken/tokenizer/tokenize.py:34-40]().
- **Explicit Flags**: Supports `enable_thinking`, `thinking`, and `thinking_mode` keys in `chat_template_kwargs` [python/freetoken/tokenizer/tokenize.py:37-40]().
- **Fallback**: Defaults to `chat` mode if no indicators are present or if an invalid mode is requested [python/freetoken/tokenizer/tokenize.py:41-43]().

**Sources:** [python/freetoken/tokenizer/tokenize.py:26-43](), [tests/tokenizer/test_resolve_thinking_mode.py:7-28]()

---

# Page: Chat Templates and Message Backends

# Chat Templates and Message Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/message/__init__.py](python/freetoken/message/__init__.py)
- [python/freetoken/message/backend.py](python/freetoken/message/backend.py)
- [python/freetoken/message/tokenizer.py](python/freetoken/message/tokenizer.py)

</details>



This page provides a detailed look into FreeToken's message module, focusing on how chat templates are rendered, messages are normalized, and the underlying message passing system. It covers role/content normalization, various template dialects, tool schema rendering, and the DeepSeek-V4 native encoder.

## Message Module Overview

The `freetoken.message` module defines the communication protocols between different components of the FreeToken system, such as the API server, tokenizer worker, and the inference engine. It uses a set of dataclasses to represent various message types, ensuring structured and type-safe communication. These messages are serialized and deserialized using `serialize_type` and `deserialize_type` utilities [python/freetoken/message/utils.py]().

The module is divided into three main sub-modules:
*   `freetoken.message.backend`: Defines messages sent from the tokenizer worker to the inference engine (backend).
*   `freetoken.message.frontend`: Defines messages sent from the inference engine to the API server (frontend).
*   `freetoken.message.tokenizer`: Defines messages primarily handled by the tokenizer worker, including those from the API server to the tokenizer and from the tokenizer to the detokenizer.

### Message Flow Diagram

```mermaid
graph TD
    subgraph "API Server"
        A[User Request] --> B(TokenizeMsg)
        B --> C(CacheRebuildMsg)
    end

    subgraph "Tokenizer Worker"
        B --> D{Tokenizer Logic}
        C --> D
        D -- Tokenized Prompt --> E(UserMsg)
        D -- Cache Rebuild Request --> F(CacheRebuildBackendMsg)
        G(DetokenizeMsg) --> H{Detokenizer Logic}
        I(PromptAdmittedMsg) --> H
        J(ErrorReplyMsg) --> H
        K(CacheRebuildResultMsg) --> H
    end

    subgraph "Inference Engine (Backend)"
        E --> L[Scheduler]
        F --> L
        L -- Generation Output --> G
        L -- Prompt Admitted --> I
        L -- Error --> J
        L -- Cache Rebuild Result --> K
    end

    H -- UserReply --> A
    H -- CacheRebuildReply --> A

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#fcf,stroke:#333,stroke-width:2px
```
**Diagram: Core Message Flow**
Sources: [python/freetoken/message/__init__.py:1-44](), [python/freetoken/message/backend.py:1-97](), [python/freetoken/message/tokenizer.py:1-117]()

### Key Message Types

#### `freetoken.message.tokenizer` Messages

These messages are primarily used for communication involving the tokenizer worker.

*   `TokenizeMsg` [python/freetoken/message/tokenizer.py:69-77](): Sent from the API server to the tokenizer worker to request tokenization of a prompt. It includes the `uid`, `text` (which can be a string or a list of dictionaries for chat messages), `sampling_params`, `chat_template_kwargs`, `tools` (for tool schema rendering), and `images` (for multimodal inputs).
*   `DetokenizeMsg` [python/freetoken/message/tokenizer.py:28-51](): Sent from the inference engine to the detokenizer worker, containing the `next_token`, `finished` status, `finish_reason`, and various KV cache usage statistics.
*   `PromptAdmittedMsg` [python/freetoken/message/tokenizer.py:55-67](): Signals from the scheduler to the tokenizer that a prompt has been successfully admitted, including `prompt_tokens` and `cached_tokens`.
*   `AbortMsg` [python/freetoken/message/tokenizer.py:78-81](): Requests abortion of a generation for a given `uid`.
*   `CacheRebuildMsg` [python/freetoken/message/tokenizer.py:84-92](): A passthrough message from the API server to the tokenizer worker, which then forwards it as `CacheRebuildBackendMsg` to the scheduler.
*   `CacheRebuildResultMsg` [python/freetoken/message/tokenizer.py:95-104](): Sent from the scheduler to the detokenizer worker, indicating the result of a cache rebuild request.
*   `ErrorReplyMsg` [python/freetoken/message/tokenizer.py:107-117](): Sent from the scheduler to the tokenizer/detokenizer worker when a request cannot be served (e.g., prompt exceeds KV budget).

#### `freetoken.message.backend` Messages

These messages are sent from the tokenizer worker to the inference engine.

*   `UserMsg` [python/freetoken/message/backend.py:74-82](): Contains the tokenized input (`input_ids`), `sampling_params`, `mm_items` (for multimodal inputs), and `mrope_positions` for models using M-RoPE.
*   `MMItem` [python/freetoken/message/backend.py:32-71](): Represents a single multimodal input (image, video, audio). It includes `modality`, `hash`, `pad_value`, `offsets` (token spans), and either `feature` (raw processor output) or `precomputed_embeddings` (final encoder output). Model-specific data can be stored in `model_specific_data`.
*   `AbortBackendMsg` [python/freetoken/message/backend.py:85-87](): Requests abortion of a generation for a given `uid`.
*   `CacheRebuildBackendMsg` [python/freetoken/message/backend.py:90-97](): Requests a runtime KV/MoE/GDN cache resize from the scheduler.

Sources: [python/freetoken/message/__init__.py:1-44](), [python/freetoken/message/backend.py:1-97](), [python/freetoken/message/tokenizer.py:1-117]()

## Chat Templates and Message Normalization

FreeToken supports various chat template dialects to ensure compatibility with different models and API standards (e.g., OpenAI, Anthropic). The core idea is to normalize incoming messages into a consistent internal representation before applying a model-specific chat template.

### Role and Content Normalization

When a `TokenizeMsg` is received, its `text` field can be a raw string or a list of message dictionaries. For chat completions, the `text` is typically a list of dictionaries, each representing a message with a `role` and `content`.

The `freetoken.message.tokenizer.TokenizeMsg.text` field can accept:
*   A `str`: A simple text prompt.
*   `List[Dict[str, Any]]`: A list of chat messages, where each dictionary typically has `role` and `content` keys. The `content` can be a string or a list of content parts (e.g., for multimodal inputs).

The tokenizer worker is responsible for normalizing these messages. This involves:
1.  **Role Mapping**: Standardizing roles like "user", "assistant", "system", "tool" across different API conventions.
2.  **Content Handling**: Processing multimodal content (e.g., image URLs, base64 encoded images) and integrating them into the message structure.
3.  **Tool Call Integration**: If `tools` are provided in the `TokenizeMsg`, their schemas are rendered and integrated into the prompt according to the model's specific template.

### Template Dialects

FreeToken uses Jinja2 templates for flexible chat template rendering. Each model can specify its own chat template, allowing for variations in system prompts, role prefixes, and turn separators.

The `chat_template_kwargs` in `TokenizeMsg` [python/freetoken/message/tokenizer.py:73]() allows for passing additional arguments to the Jinja2 template, enabling dynamic template customization.

### Tool Schema Rendering

When `tools` are provided in a `TokenizeMsg` [python/freetoken/message/tokenizer.py:74](), the tokenizer worker is responsible for rendering these tool schemas into a format understandable by the model. This typically involves converting the tool definitions (e.g., OpenAPI-like JSON schemas) into a string representation that the model can parse to understand available functions and their parameters.

The `FunctionCallParser` and `ReasoningParser` [python/freetoken/api_server/generation_core.py]() are used on the generation side to extract tool calls and reasoning from the model's output, completing the tool-use cycle.

### DeepSeek-V4 Native Encoder

For models like DeepSeek-V4, FreeToken might leverage a native encoder path. This means that instead of relying solely on Jinja2 templates for prompt construction, the model might have a specialized, more efficient way to encode messages, potentially bypassing some of the generic template rendering steps. This native encoder would handle the specific tokenization and formatting requirements of the DeepSeek-V4 architecture, including its unique multimodal attention (MLA) and sparse attention mechanisms.

The `MMItem` dataclass [python/freetoken/message/backend.py:32-71]() plays a crucial role in multimodal inputs, carrying the processed image features and their token `offsets` for integration into the prompt. The `mrope_positions` and `mrope_delta` in `UserMsg` [python/freetoken/message/backend.py:79-80]() are specifically for models that use M-RoPE, indicating a specialized encoding path for positional embeddings.

### Chat Template Rendering Process

```mermaid
graph TD
    A[API Server] --> B(TokenizeMsg)
    B -- text: List[Dict], tools: List[Dict], images: List[bytes] --> C{Tokenizer Worker}
    C -- Normalize Roles/Content --> D{Apply Chat Template (Jinja2)}
    D -- Render Tool Schemas --> E{DeepSeek-V4 Native Encoder (if applicable)}
    E -- Multimodal Integration (MMItem, mrope_positions) --> F(UserMsg)
    F --> G[Inference Engine]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#fcf,stroke:#333,stroke-width:2px
```
**Diagram: Chat Template and Encoding Pipeline**
Sources: [python/freetoken/message/tokenizer.py:69-77](), [python/freetoken/message/backend.py:32-82]()

---

# Page: Reasoning Effort and Thinking Modes

# Reasoning Effort and Thinking Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/server/test_think_gears.py](tests/server/test_think_gears.py)
- [tests/tokenizer/test_effort.py](tests/tokenizer/test_effort.py)
- [tests/tokenizer/test_resolve_thinking_mode.py](tests/tokenizer/test_resolve_thinking_mode.py)

</details>



This page details FreeToken's approach to understanding and managing the "reasoning effort" and "thinking modes" of various language models. It covers the discovery of `EffortProfile` and `ThinkingProfile` for each model, how different models interpret and respond to effort parameters, the process of probing these "think-gears," and how these discovered profiles map to generation parameters.

## EffortProfile and ThinkingProfile Discovery

FreeToken dynamically discovers the reasoning capabilities and preferred "thinking modes" of each model rather than relying on a static registry. This discovery process involves probing the model's chat template or encoder with various parameters and observing its behavior.

The core components for this discovery are:
*   `EffortProfile`: Describes how a model handles `reasoning_effort` parameters. It captures the set of supported effort levels, the default level, whether the model consumes effort parameters, and if it validates them [tests/tokenizer/test_effort.py:12-17]().
*   `ThinkingProfile`: Encapsulates the overall thinking mode behavior, including how `enable_thinking` or `thinking_mode` parameters are interpreted.

The `probe_effort_profile` function [freetoken/tokenizer/effort.py:13]() is central to discovering a model's `EffortProfile`. It works by calling the model's `render` function (which simulates the chat template or encoder) with different `reasoning_effort` values and observing the output or any raised `ValueError` exceptions.

Similarly, `probe_thinking_profile` [freetoken/tokenizer/effort.py:14]() builds upon `probe_effort_profile` to understand the broader thinking mode.

### Probing Process

The probing process involves several steps to determine the `EffortProfile` and `ThinkingProfile`:

1.  **Baseline Render**: The `probe_effort_profile` function first calls the `render` function with no specific `reasoning_effort` to establish a baseline output [tests/tokenizer/test_effort.py:111-112]().
2.  **Effort Consumption Check**: It then calls `render` with various known effort levels (e.g., "low", "medium", "high", "xhigh", "max") and compares the output to the baseline. If the output changes, the model is considered to `consume_effort` [tests/tokenizer/test_effort.py:110-115]().
3.  **Vocabulary Discovery**: If the model consumes effort, the probe attempts to discover the exact vocabulary of supported effort levels. This is done by trying each known effort level and checking if the `render` function raises a `ValueError` (indicating an unsupported level) [tests/tokenizer/test_effort.py:77-78]().
4.  **Default Effort**: The default effort is determined by observing the output when no `reasoning_effort` is explicitly provided [tests/tokenizer/test_effort.py:85-86]().
5.  **Validation Check**: If the `render` function raises `ValueError` for unsupported effort levels, the profile is marked as `validates` [tests/tokenizer/test_effort.py:88](). If it consumes effort but doesn't validate (i.e., accepts any string), it's marked as not validating [tests/tokenizer/test_effort.py:117-121]().
6.  **Tools Round**: The probing also includes a round where `tools` are provided to the `render` function, as some models only grade effort when tools are present [tests/tokenizer/test_effort.py:95-96]().

The `derive_think_gears` function [freetoken/server/model_meta.py:8]() uses the `ThinkingProfile` to determine the available "think gears" (e.g., "off", "on", "low", "medium", "high") for a given model, their default, and the `kwargs` required to activate each gear.

```mermaid
graph TD
    subgraph "Effort and Thinking Mode Discovery"
        A["Model's render function (simulated chat template/encoder)"]
        B[probe_effort_profile(render)]
        C[probe_thinking_profile(render, effort_profile)]
        D[derive_think_gears(thinking_profile, parser_configured)]
    end

    subgraph "EffortProfile"
        EP_S[supported: frozenset[str]]
        EP_D[default: Optional[str]]
        EP_C[consumes_effort: bool]
        EP_V[validates: bool]
    end

    subgraph "ThinkingProfile"
        TP_EP[effort_profile: EffortProfile]
        TP_ET[enable_thinking_kwarg: Optional[str]]
        TP_TM[thinking_mode_kwarg: Optional[str]]
        TP_T[tools_force_thinking: bool]
    end

    subgraph "Output of derive_think_gears"
        Gears[gears: tuple[str]]
        DefaultGear[default: str]
        KwargsMap[kwargs: dict[str, dict]]
    end

    A --> B
    B --> C
    C --> D
    D --> Gears
    D --> DefaultGear
    D --> KwargsMap
    B --> EP_S
    B --> EP_D
    B --> EP_C
    B --> EP_V
    C --> TP_EP
    C --> TP_ET
    C --> TP_TM
    C --> TP_T
```
**Diagram 1: Effort and Thinking Mode Discovery Flow**
Sources: [freetoken/server/model_meta.py:8](), [freetoken/tokenizer/effort.py:12-17](), [freetoken/tokenizer/effort.py:13](), [freetoken/tokenizer/effort.py:14](), [tests/tokenizer/test_effort.py:111-112](), [tests/tokenizer/test_effort.py:110-115](), [tests/tokenizer/test_effort.py:77-78](), [tests/tokenizer/test_effort.py:85-86](), [tests/tokenizer/test_effort.py:88](), [tests/tokenizer/test_effort.py:117-121](), [tests/tokenizer/test_effort.py:95-96]()

## Effort Dialects Per Model

Different model families have distinct "dialects" for expressing reasoning effort and thinking modes. The probing mechanism adapts to these variations.

### Examples of Model Dialects

*   **Qwen3-style**: Uses a simple `enable_thinking` boolean flag, resulting in "off" and "on" gears [tests/server/test_think_gears.py:20-29]().
*   **Qwen3.8-style**: Supports graded efforts like "xhigh", "medium", "low" and an `enable_thinking` flag for "off". The default is "xhigh" [tests/server/test_think_gears.py:32-47]().
*   **Gemma4-style**: Similar to Qwen3, but with a default of "off" [tests/server/test_think_gears.py:49-56]().
*   **GPT-OSS-style**: Grades effort ("low", "medium", "high") but always considers thinking "on" (no explicit toggle). The template might not validate the effort string, leading to a fallback to known OpenAI triples [tests/server/test_think_gears.py:58-67]().
*   **MiniMax-style**: No explicit knobs for thinking or effort; it's always "on" with no configurable parameters [tests/server/test_think_gears.py:70-77]().
*   **DSV4-style**: Combines an "off" toggle with graded efforts ("low", "high", "max"). The default is "off" [tests/server/test_think_gears.py:89-107]().

The `derive_think_gears` function [freetoken/server/model_meta.py:8]() is responsible for translating these model-specific behaviors into a standardized set of `gears`, a `default` gear, and the `kwargs` dictionary needed to activate each gear.

```mermaid
graph TD
    subgraph "Model-Specific Effort Dialects"
        Qwen3["Qwen3-style: 'enable_thinking' (bool)"]
        Qwen38["Qwen3.8-style: 'enable_thinking' (bool), 'reasoning_effort' ('xhigh', 'medium', 'low')"]
        Gemma4["Gemma4-style: 'enable_thinking' (bool), default 'off'"]
        GPTOss["GPT-OSS-style: 'reasoning_effort' ('low', 'medium', 'high'), always 'on'"]
        MiniMax["MiniMax-style: No knobs, always 'on'"]
        DSV4["DSV4-style: 'enable_thinking' (bool), 'thinking_mode' ('enabled'), 'reasoning_effort' ('low', 'high', 'max')"]
    end

    subgraph "Probing and Standardization"
        ProbeEffort[probe_effort_profile]
        ProbeThinking[probe_thinking_profile]
        DeriveGears[derive_think_gears]
    end

    subgraph "Standardized Output"
        GearsTuple["gears: ('off', 'on', 'low', 'medium', 'high', 'xhigh', 'max')"]
        DefaultGearStr["default: 'on' | 'off' | 'medium' | 'xhigh' | 'low'"]
        KwargsDict["kwargs: {'on': {'enable_thinking': True}, 'low': {'reasoning_effort': 'low'}, ...}"]
    end

    Qwen3 --> ProbeEffort
    Qwen38 --> ProbeEffort
    Gemma4 --> ProbeEffort
    GPTOss --> ProbeEffort
    MiniMax --> ProbeEffort
    DSV4 --> ProbeEffort

    ProbeEffort --> ProbeThinking
    ProbeThinking --> DeriveGears

    DeriveGears --> GearsTuple
    DeriveGears --> DefaultGearStr
    DeriveGears --> KwargsDict
```
**Diagram 2: Model-Specific Effort Dialects and Standardization**
Sources: [tests/server/test_think_gears.py:20-29](), [tests/server/test_think_gears.py:32-47](), [tests/server/test_think_gears.py:49-56](), [tests/server/test_think_gears.py:58-67](), [tests/server/test_think_gears.py:70-77](), [tests/server/test_think_gears.py:89-107](), [freetoken/server/model_meta.py:8]()

## Think-Gear Probing and Generation Parameters

The `derive_think_gears` function [freetoken/server/model_meta.py:8]() is the primary mechanism for "think-gear probing." It takes the `ThinkingProfile` (derived from probing the model's `render` function) and a `parser_configured` flag.

If `parser_configured` is `False`, meaning no reasoning parser is available for the model, `derive_think_gears` returns `None`, indicating that no reasoning block should be offered [tests/server/test_think_gears.py:80-87]().

Otherwise, it returns a tuple of `gears`, the `default` gear, and a dictionary `kwargs` mapping each gear name to the specific generation parameters (e.g., `enable_thinking`, `reasoning_effort`) required to activate that gear.

### Mapping Effort to Generation Parameters

The `quantize_effort` function [freetoken/tokenizer/effort.py:9]() plays a crucial role in mapping a requested effort level (e.g., from an API call) to the specific effort level supported by a model's `EffortProfile`.

This function handles:
*   **In-vocabulary values**: If the requested effort is directly supported by the model, it's passed through [tests/tokenizer/test_effort.py:21-26]().
*   **Rounding**: If the requested effort is not directly supported but is numerically close to a supported effort (based on `EFFORT_SCALE` [freetoken/tokenizer/effort.py:5]()), it will be rounded to the nearest supported value [tests/tokenizer/test_effort.py:29-31]().
*   **Dropping values**: If the requested effort is too far from any supported value, or if the model does not consume effort, it will be dropped (returned as `None`), allowing the model's default behavior to apply [tests/tokenizer/test_effort.py:34-39](), [tests/tokenizer/test_effort.py:51-55](), [tests/tokenizer/test_effort.py:58-62](), [tests/tokenizer/test_effort.py:65-68]().
*   **Special cases**: Some models, like DSV4, treat "max" as an extreme opt-in gear, only reachable by its exact name, preventing rounding from accidentally activating it [tests/tokenizer/test_effort.py:41-45]().

The `resolve_thinking_mode` function [freetoken/tokenizer/tokenize.py:4]() determines the overall thinking mode ("chat" or "thinking") based on the presence of `tools` or explicit `thinking` flags in the generation parameters. Tools always force "thinking" mode [tests/tokenizer/test_resolve_thinking_mode.py:12-14]().

```mermaid
graph TD
    subgraph "Client Request"
        A[API Request with Generation Parameters]
        A -- "e.g., 'reasoning_effort': 'high', 'enable_thinking': True" --> B{resolve_thinking_mode(params, tools)}
    end

    subgraph "Tokenizer Layer"
        B -- "Determines overall mode" --> C{Thinking Mode: "chat" or "thinking"}
        C -- "If 'thinking' and effort specified" --> D[quantize_effort(requested_effort, model_effort_profile)]
        D -- "Returns model-specific effort or None" --> E[Final Effort Parameter]
    end

    subgraph "Model Template/Encoder"
        E -- "Passed to render function" --> F[Model's Chat Template / Encoder]
        F -- "Generates prompt preamble" --> G[Final Prompt]
    end

    subgraph "Model Inference"
        G --> H[Inference Engine]
        H --> I[Generated Response]
    end

    subgraph "EffortProfile Details"
        EP_S[EffortProfile.supported]
        EP_D[EffortProfile.default]
        EP_C[EffortProfile.consumes_effort]
        EP_V[EffortProfile.validates]
    end

    D -- "Uses" --> EP_S
    D -- "Uses" --> EP_D
    D -- "Uses" --> EP_C
    D -- "Uses" --> EP_V
```
**Diagram 3: Mapping Effort to Generation Parameters**
Sources: [freetoken/server/model_meta.py:8](), [tests/server/test_think_gears.py:80-87](), [freetoken/tokenizer/effort.py:9](), [tests/tokenizer/test_effort.py:21-26](), [freetoken/tokenizer/effort.py:5](), [tests/tokenizer/test_effort.py:29-31](), [tests/tokenizer/test_effort.py:34-39](), [tests/tokenizer/test_effort.py:51-55](), [tests/tokenizer/test_effort.py:58-62](), [tests/tokenizer/test_effort.py:65-68](), [tests/tokenizer/test_effort.py:41-45](), [freetoken/tokenizer/tokenize.py:4](), [tests/tokenizer/test_resolve_thinking_mode.py:12-14]()

---

# Page: FTW Checkpoint Format and Maintenance

# FTW Checkpoint Format and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/checkpoint/convert.py](python/freetoken/checkpoint/convert.py)
- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/qwen4_exp/__init__.py](python/freetoken/models/qwen4_exp/__init__.py)
- [python/freetoken/models/qwen4_exp/weight.py](python/freetoken/models/qwen4_exp/weight.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



This page provides a high-level overview of the FreeToken Weight (FTW) on-disk format and the tooling used for its creation and maintenance. FTW is a specialized checkpoint format designed for high-performance inference, particularly for large language models with Mixture-of-Experts (MoE) layers. It optimizes for fast, direct I/O operations to efficiently load model weights.

## Purpose and Scope

The FTW format addresses limitations of general-purpose checkpoint formats like HuggingFace `safetensors` by providing an `O_DIRECT`-aligned layout, enabling direct streaming of weights from storage to GPU memory. This page introduces the core concepts of the FTW format and its associated utilities. Detailed technical specifications and usage instructions are delegated to child pages.

## FTW Layout, Writer, Reader, and Conversion

The FTW format is structured to facilitate efficient loading of model weights. It consists of an index JSON file and one or more shard files containing the actual tensor data. This design allows for `O_DIRECT`-aligned reads, which are crucial for high-throughput weight loading. The `FTWWriter` and `FTWReader` classes handle the creation and consumption of this format, respectively. Conversion from HuggingFace `safetensors` to FTW is a key part of the workflow, often involving quantization-specific repacking.

For details on the FTW layout, the `FTWWriter` and `FTWReader` implementations, the conversion process from HuggingFace `safetensors`, and how the engine loads FTW checkpoints, see [FTW Layout, Writer, Reader, and Conversion](#10.1).

Sources: [python/freetoken/checkpoint/ftw.py:1-31](), [python/freetoken/checkpoint/convert.py:1-14]()

## `ftw_hotfix`: Repairing Legacy Checkpoints

Over time, model architectures and quantization schemes evolve, leading to legacy checkpoints that may not be directly compatible with the latest FreeToken engine. The `ftw_hotfix` utility is designed to address these incompatibilities by performing various repair operations on existing FTW checkpoints. These operations can include renaming tensors, dequantizing weights, injecting new components like vision towers or Per-Layer Embedding (PLE) tables, and optimizing shard layouts.

For a comprehensive guide on using the `ftw_hotfix` utility, including planning renames and dequantization, fetching tensors via HTTP byte-range, injecting vision tower and PLE tables, shard compaction, and atomic index swaps, see [ftw_hotfix: Repairing Legacy Checkpoints](#10.2).

Sources: [python/freetoken/models/qwen4_exp/weight.py:1-10](), [python/freetoken/models/qwen4_exp/__init__.py:18-19]()

## FTW Checkpoint Structure

An FTW checkpoint is a directory containing several components that together form a self-contained model.

### Diagram: FTW Checkpoint Directory Structure

```mermaid
graph TD
    A[Checkpoint Directory] --> B[freetoken_weight.json]
    A --> C[freetoken-00000.ftw]
    A --> D[freetoken-00001.ftw]
    A --> E[config.json]
    A --> F[tokenizer.json]
    A --> G[generation_config.json]
    A --> H[...]

    B -- "Index for tensors and shards" --> C
    B -- "Index for tensors and shards" --> D
    H -- "Other model-specific files" --> A
```
Sources: [python/freetoken/checkpoint/ftw.py:27-31]()

### Key Components

1.  **`freetoken_weight.json`**: This JSON file acts as the manifest for the FTW checkpoint. It contains metadata about the model, including the format version, quantization scheme, and a detailed list of all tensors. Each tensor entry specifies its name, kind (e.g., `"weight"`, `"experts_bank"`), data type, shape, and its physical offset and size within the shard files [python/freetoken/checkpoint/ftw.py:169-175](). It also lists the shard files themselves, with their global offsets and sizes [python/freetoken/checkpoint/ftw.py:134-135]().
2.  **`freetoken-XXXXX.ftw`**: These are the binary shard files that store the actual tensor data. Tensors are laid out contiguously within these files, with each tensor padded to a 4096-byte boundary to ensure `O_DIRECT` compatibility. Shards are also cut at 4096-byte aligned boundaries [python/freetoken/checkpoint/ftw.py:13-17](). The default shard limit is 8 GiB [python/freetoken/checkpoint/ftw.py:54]().
3.  **Configuration and Tokenizer Files**: The FTW conversion process copies essential configuration files (e.g., `config.json`, `tokenizer.json`, `generation_config.json`) from the original HuggingFace checkpoint into the FTW directory. This makes the FTW directory a self-contained, loadable checkpoint [python/freetoken/checkpoint/ftw.py:30-31](), [python/freetoken/checkpoint/convert.py:69-103]().

## Tensor Kinds and Expert Banks

The FTW format distinguishes between different "kinds" of tensors to optimize their loading and usage.

### Diagram: FTW Tensor Kinds

```mermaid
graph TD
    FTWTensor[FTW Tensor Entry] --> Name[Name]
    FTWTensor --> Kind[Kind]
    FTWTensor --> Dtype[Dtype]
    FTWTensor --> Shape[Shape]
    FTWTensor --> GlobalOff[Global Offset]
    FTWTensor --> Nbytes[Number of Bytes]

    Kind --> Weight["weight (dense model parameters)"]
    Kind --> ExpertsBank["experts_bank (MoE expert weights)"]
    Kind --> AlphaScales["gate_up_alpha / down_alpha (MoE global scales)"]
    Kind --> PLETable["ple_table (Per-Layer Embedding n-gram table)"]
```
Sources: [python/freetoken/checkpoint/ftw.py:171-175](), [python/freetoken/checkpoint/ftw.py:58-60](), [python/freetoken/models/qwen4_exp/weight.py:56-61]()

-   **`kind="weight"`**: This category includes all dense (non-expert) model parameters. These are typically loaded directly into the model's `state_dict` after potential fusion or tensor-parallel sharding [python/freetoken/checkpoint/convert.py:6-7]().
-   **`kind="experts_bank"`**: This is specifically for Mixture-of-Experts (MoE) expert weights. These weights are often repacked into a layout optimized for the inference kernels and stored as pinned host banks. The `FTWWriter` can stream these banks as individual layer entries (e.g., `bank_name#L00000`) to reduce memory footprint during conversion [python/freetoken/checkpoint/ftw.py:64-67](), [python/freetoken/checkpoint/convert.py:107-110]().
-   **Alpha Scales**: For certain quantization formats like NVFP4, global scales (e.g., `gate_up_alpha`, `down_alpha`) are extracted and stored as separate, contiguous tensors within the FTW. These are critical for the correct dequantization of expert weights [python/freetoken/checkpoint/ftw.py:58-60](), [python/freetoken/moe/expert_banks.py:38-40]().
-   **Per-Layer Embedding (PLE) Table**: For models like Qwen3.8-Flash-Next, a large n-gram table for Per-Layer Embedding (PLE) is stored separately. This table can be substantial (e.g., 47.7 GiB) and is loaded into a pinned `HostBank` [python/freetoken/models/qwen4_exp/weight.py:56-61]().

## Maintenance and Hotfixing

The `ftw_hotfix` utility (`scripts/ftw_hotfix.py`) is a powerful tool for adapting existing FTW checkpoints to new requirements or fixing issues in legacy formats. It can perform various transformations without requiring a full re-conversion from the original HuggingFace `safetensors`.

### Diagram: `ftw_hotfix` Capabilities

```mermaid
graph TD
    A[Legacy FTW Checkpoint] --> B{ftw_hotfix.py}
    B --> C[Tensor Renaming]
    B --> D[Dequantization]
    B --> E[Vision Tower Injection]
    B --> F[PLE Table Injection]
    B --> G[Shard Compaction]
    B --> H[Atomic Index Swaps]
    B --> I[New FTW Checkpoint]

    C -- "Adjusts tensor names for new model versions" --> I
    D -- "Converts quantized weights to higher precision" --> I
    E -- "Adds or updates vision tower weights" --> I
    F -- "Injects or updates Per-Layer Embedding tables" --> I
    G -- "Optimizes shard layout and size" --> I
    H -- "Ensures safe updates to the index file" --> I
```
Sources: [python/freetoken/models/qwen4_exp/weight.py:1-10](), [python/freetoken/models/qwen4_exp/__init__.py:18-19]()

This utility is essential for maintaining compatibility and performance as the FreeToken codebase and supported models evolve. For example, it can be used to inject a vision tower into a text-only model or update the format of a PLE table.

---

# Page: FTW Layout, Writer, Reader, and Conversion

# FTW Layout, Writer, Reader, and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/weight_stream.py](python/freetoken/models/weight_stream.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [tests/checkpoint/test_ftw_weights.py](tests/checkpoint/test_ftw_weights.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



This page details the FreeToken Weight (FTW) checkpoint format, its on-disk layout, the `FTWWriter` and `FTWReader` classes for creating and consuming FTW files, the process of converting HuggingFace safetensors to FTW, and how the FreeToken engine loads these weights. The FTW format is designed for efficient, O_DIRECT-aligned tensor loading, particularly for large models and Mixture-of-Experts (MoE) layers.

## FTW On-Disk Layout

The FTW format organizes all model tensors into a single logical contiguous byte region. This region is then physically sliced into multiple shard files, each with a maximum size (`shard_limit`, defaulting to 8 GiB) to ensure compatibility with various filesystems and tools. A key feature of FTW is its O_DIRECT alignment: every tensor starts at a 4096-byte aligned offset and is padded to 4096 bytes. Shard boundaries are also 4096-byte aligned. This guarantees that any tensor, or any slice of a tensor within a shard, can be read with block-aligned offsets and lengths, which is a requirement for O_DIRECT I/O.

The FTW format unifies the storage of dense weights (which are typically loaded into `load_state_dict`) and offload expert state (which are repacked for the MoE backend). The conversion process handles the model-specific loading and repacking, while the `FTWReader` is model-agnostic.

The directory structure of an FTW checkpoint is as follows:
*   `<dir>/freetoken_weight.json`: This JSON file serves as the index, containing metadata about all tensors and shards.
*   `<dir>/freetoken-00000.ftw`, `<dir>/freetoken-00001.ftw`, ...: These are the actual shard files containing the tensor data.
*   `<dir>/config.json`, `tokenizer*`, ...: Other model-related files are copied into the directory to make it a self-contained checkpoint.

The `INDEX_NAME` constant is `freetoken_weight.json` [python/freetoken/checkpoint/ftw.py:50-50](), and the `_SHARD_FMT` for shard files is `freetoken-{:05d}.ftw` [python/freetoken/checkpoint/ftw.py:55-55](). The `ALIGN` constant, representing the O_DIRECT block alignment, is 4096 bytes [python/freetoken/checkpoint/ftw.py:53-53]().

```mermaid
graph TD
    subgraph "FTW Checkpoint Directory"
        A["<dir>/freetoken_weight.json (Index)"] --> B["Metadata: tensors[], shards[], meta"]
        C["<dir>/freetoken-00000.ftw (Shard 0)"] --> D["Aligned Tensor Data (Logical Contiguous Region)"]
        E["<dir>/freetoken-00001.ftw (Shard 1)"] --> D
        F["..."] --> D
        G["<dir>/config.json"]
        H["<dir>/tokenizer.json"]
        I["... (Other Model Files)"]
    end

    subgraph "Logical Tensor Layout"
        J["Tensor 1 (Aligned)"] --> K["Padding (to ALIGN)"]
        K --> L["Tensor 2 (Aligned)"]
        L --> M["Padding (to ALIGN)"]
        M --> N["Shard Boundary (Aligned)"]
        N --> O["Tensor 3 (Aligned, spans shards)"]
    end

    B -- "Describes" --> J
    D -- "Contains" --> J
```
Sources:
*   [python/freetoken/checkpoint/ftw.py:1-31]()
*   [python/freetoken/checkpoint/ftw.py:50-50]()
*   [python/freetoken/checkpoint/ftw.py:53-53]()
*   [python/freetoken/checkpoint/ftw.py:55-55]()

## FTWWriter: Creating FTW Checkpoints

The `FTWWriter` class [python/freetoken/checkpoint/ftw.py:126-126]() is responsible for streaming tensors into the FTW format. It manages the creation of shard files and ensures that all tensors are written with the correct alignment and padding.

When a `FTWWriter` is initialized, it creates the output directory and sets up internal state for tracking tensors, shards, and the current global offset [python/freetoken/checkpoint/ftw.py:134-146](). The `_roll` method [python/freetoken/checkpoint/ftw.py:148-157]() handles closing the current shard file, recording its metadata, and opening a new one when the `shard_limit` is reached or a new shard is explicitly requested.

The core method is `add_tensor(name, tensor, kind="weight")` [python/freetoken/checkpoint/ftw.py:160-209](). This method takes a tensor, calculates its padded size, and writes its data to the current shard file. If the tensor exceeds the remaining space in the current shard, it is split across multiple shards. The `_tensors` list [python/freetoken/checkpoint/ftw.py:140-140]() accumulates metadata for each tensor, including its name, kind, dtype, shape, and its offset and size within the logical FTW byte stream.

After all tensors are added, `finalize(meta)` [python/freetoken/checkpoint/ftw.py:211-222]() writes the `freetoken_weight.json` index file, which includes the collected tensor and shard metadata, along with any additional `meta` information.

```mermaid
classDiagram
    class FTWWriter {
        +out_dir: str
        +shard_limit: int
        -_tensors: list[dict]
        -_shards: list[dict]
        -_global: int
        -_f: file
        -_shard_idx: int
        -_shard_start: int
        -_cur: int
        +__init__(out_dir: str, shard_limit: int)
        -_roll()
        -_write_raw(data: memoryview)
        +add_tensor(name: str, tensor: torch.Tensor, kind: str)
        +finalize(meta: dict)
    }
```
Sources:
*   [python/freetoken/checkpoint/ftw.py:126-126]()
*   [python/freetoken/checkpoint/ftw.py:134-146]()
*   [python/freetoken/checkpoint/ftw.py:148-157]()
*   [python/freetoken/checkpoint/ftw.py:160-209]()
*   [python/freetoken/checkpoint/ftw.py:211-222]()

## FTWReader: Reading FTW Checkpoints

The `FTWReader` class [python/freetoken/checkpoint/ftw.py:225-225]() provides methods for reading tensors from an FTW checkpoint. It parses the `freetoken_weight.json` index and manages file descriptors for the shard files.

Upon initialization, `FTWReader` loads the index file and opens all shard files, storing their file descriptors for later use [python/freetoken/checkpoint/ftw.py:234-250](). The `read_into(dest, entry)` method [python/freetoken/checkpoint/ftw.py:252-277]() is crucial for loading tensor data. It takes a destination `torch.Tensor` (`dest`) and a tensor `entry` (from the index) and reads the tensor's data directly into `dest`. This method handles reading across shard boundaries and uses `os.preadv` for efficient positional reads, looping to handle short reads [python/freetoken/checkpoint/ftw.py:70-85]().

The `iter_ftw_weights(path, device, keep=None, kinds=None)` function [python/freetoken/checkpoint/ftw.py:300-326]() provides a generator to iterate over tensors in an FTW checkpoint. It uses `FTWReader` internally and allows filtering tensors by `kind` and a custom `keep` predicate. This is used, for example, to skip vision tower weights when `include_vision=False` is passed to `load_weight` [tests/checkpoint/test_ftw_weights.py:46-47]().

```mermaid
classDiagram
    class FTWReader {
        +path: str
        +index: dict
        -_fds: list[int]
        +__init__(path: str)
        +read_into(dest: torch.Tensor, entry: dict, offset: int, nbytes: int)
        +close()
    }

    function iter_ftw_weights(path, device, keep, kinds)
    function ftw_tensor_names(path, kinds)
    function ftw_quant_format(path)

    FTWReader --|> iter_ftw_weights
    FTWReader --|> ftw_tensor_names
    FTWReader --|> ftw_quant_format
```
Sources:
*   [python/freetoken/checkpoint/ftw.py:70-85]()
*   [python/freetoken/checkpoint/ftw.py:110-115]()
*   [python/freetoken/checkpoint/ftw.py:117-123]()
*   [python/freetoken/checkpoint/ftw.py:225-225]()
*   [python/freetoken/checkpoint/ftw.py:234-250]()
*   [python/freetoken/checkpoint/ftw.py:252-277]()
*   [python/freetoken/checkpoint/ftw.py:300-326]()
*   [tests/checkpoint/test_ftw_weights.py:46-47]()

## Conversion from HuggingFace Safetensors

The `ft checkpoint` CLI command is used to convert HuggingFace safetensors into the FTW format. This process involves:
1.  **Loading Safetensors**: The original model weights are loaded from safetensor files.
2.  **Repacking Experts**: For MoE models, expert weights are repacked according to the target quantization format (e.g., NVFP4, MXFP4). This repacking is kernel-specific and determines the layout of the expert banks. The `build_expert_banks` function [python/freetoken/moe/expert_banks.py:70-78]() is central to this, filling host banks in the kernel's layout from a stream of expert pieces.
3.  **O_DIRECT Alignment**: During writing, `FTWWriter` ensures all tensors are aligned to 4096-byte boundaries, making them suitable for O_DIRECT I/O.
4.  **Shard Creation**: The repacked and aligned tensors are written into FTW shard files, with the `shard_limit` controlling the maximum size of each file.
5.  **Index Generation**: A `freetoken_weight.json` index is generated, mapping tensor names to their physical locations within the FTW shards.

The conversion process can also handle "pin-after-fill" and "chunked multi-threaded O_DIRECT" strategies for efficient loading of expert banks [python/freetoken/moe/host_banks.py:1-14](). `pin-after-fill` allocates lazy anonymous `mmap` regions, fills them with data, and then `cudaHostRegister`s them, avoiding redundant zero-fills [python/freetoken/moe/host_banks.py:7-11]().

```mermaid
graph TD
    A["HuggingFace Safetensors"] --> B["ft checkpoint convert"]
    B --> C["Model-Specific Loader (e.g., DeepSeekV4, Qwen)"]
    C --> D["Expert Repacking (e.g., NVFP4, MXFP4)"]
    D --> E["FTWWriter.add_tensor()"]
    E --> F["O_DIRECT Aligned Tensor Data"]
    F --> G["FTW Shard Files (freetoken-*.ftw)"]
    E --> H["Tensor Metadata"]
    H --> I["FTWWriter.finalize()"]
    I --> J["freetoken_weight.json (Index)"]
    J -- "References" --> G
    G -- "Contains" --> F
```
Sources:
*   [python/freetoken/checkpoint/ftw.py:1-31]()
*   [python/freetoken/moe/expert_banks.py:70-78]()
*   [python/freetoken/moe/host_banks.py:1-14]()
*   [python/freetoken/moe/host_banks.py:7-11]()

## Engine Load Path

When the FreeToken engine loads a model from an FTW checkpoint, it follows an optimized path designed for speed and memory efficiency.

1.  **FTW Checkpoint Detection**: The engine first checks if the provided path is an FTW checkpoint using `is_ftw_checkpoint(path)` [python/freetoken/checkpoint/ftw.py:105-107]().
2.  **Tensor Iteration**: It then uses `iter_ftw_weights` [python/freetoken/checkpoint/ftw.py:300-326]() to iterate over the tensors defined in the `freetoken_weight.json` index. This iterator can filter tensors, for example, to exclude vision tower weights if multimodal support is not needed [tests/checkpoint/test_ftw_weights.py:46-47]().
3.  **Direct Loading into Host Banks**: For MoE expert weights, the `FTWReader` directly reads the O_DIRECT-aligned data into pinned host memory banks. These banks are allocated using `HostBank` [python/freetoken/moe/host_banks.py:85-118]() which supports "pin-after-fill" to optimize CUDA host memory registration.
4.  **GPU Staging (BlockWeightStreamer)**: For dense weights or when streaming is enabled, the `BlockWeightStreamer` [python/freetoken/models/weight_stream.py:49-50]() manages the transfer of weights from pinned host memory to GPU device memory. It uses two staging buffers and a dedicated CUDA copy stream to overlap computation with data transfer. Block `i` computes from one buffer while block `i+1` is being copied into the other [python/freetoken/models/weight_stream.py:50-50]().
5.  **MoE Offload Cache**: The `OffloadMoeCache` [tests/moe/test_offload.py:31-36]() utilizes these host banks. During prefill, it can either stream whole layers or fetch individual experts on demand, depending on the batch size and whether the layer is unpinned [python/freetoken/models/deepseek_v4/moe.py:101-108](). The `copy_missing` method [tests/moe/test_offload.py:93-93]() ensures that required experts are copied to the GPU.

```mermaid
graph TD
    A["Engine Load Request (Model Path)"] --> B{is_ftw_checkpoint(path)?}
    B -- Yes --> C["FTWReader.__init__(path)"]
    C --> D["Load freetoken_weight.json"]
    D --> E["Open FTW Shard Files"]
    E --> F["iter_ftw_weights(path, device, keep)"]
    F -- "Tensor Entry" --> G{Tensor Kind?}
    G -- "kind='experts_bank'" --> H["HostBank Allocation (Pinned Host RAM)"]
    H --> I["FTWReader.read_into(dest=HostBank.tensor)"]
    I --> J["OffloadMoeCache.set_bank_sources()"]
    J --> K["MoE Layer (e.g., DSV4OffloadMoELayer)"]
    K -- "Prefill/Decode" --> L["OffloadMoeCache.ensure_experts()"]
    L --> M["OffloadMoeCache.copy_missing()"]
    M --> N["GPU Compute (Fused Kernels)"]

    G -- "kind='weight'" --> O["BlockWeightStreamer (if streaming)"]
    O --> P["Pinned Host Bank (for block)"]
    P --> Q["GPU Staging Buffer (Overlap Copy/Compute)"]
    Q --> R["GPU Compute (Model Layers)"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#afa,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style N fill:#fcc,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#afa,stroke:#333,stroke-width:2px
    style Q fill:#afa,stroke:#333,stroke-width:2px
    style R fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
*   [python/freetoken/checkpoint/ftw.py:105-107]()
*   [python/freetoken/checkpoint/ftw.py:300-326]()
*   [python/freetoken/moe/host_banks.py:85-118]()
*   [python/freetoken/models/weight_stream.py:49-50]()
*   [python/freetoken/models/weight_stream.py:50-50]()
*   [python/freetoken/models/deepseek_v4/moe.py:101-108]()
*   [tests/checkpoint/test_ftw_weights.py:46-47]()
*   [tests/moe/test_offload.py:31-36]()
*   [tests/moe/test_offload.py:93-93]()

---

# Page: ftw_hotfix: Repairing Legacy Checkpoints

# ftw_hotfix: Repairing Legacy Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/desktop-console.png](assets/desktop-console.png)
- [docs/ftw-hotfix.md](docs/ftw-hotfix.md)
- [docs/quickstart.md](docs/quickstart.md)
- [scripts/ftw_hotfix.py](scripts/ftw_hotfix.py)
- [tests/checkpoint/test_ftw_hotfix_vision.py](tests/checkpoint/test_ftw_hotfix_vision.py)

</details>



The `scripts/ftw_hotfix.py` utility is designed to repair FreeToken Weight (FTW) checkpoints that were created by older versions of FreeToken and may no longer be compatible with the current codebase. This tool addresses common issues such as tensor renames, dequantization of legacy FP8 weights, fetching missing tensors from Hugging Face repositories, injecting vision tower checkpoints, and adding Per-Layer Embedding (PLE) tables. It also includes features for shard compaction and atomic index swaps to ensure data integrity and recoverability during the repair process.

The script operates by first building the current model on a meta device using the FTW's `config.json` [scripts/ftw_hotfix.py:41-49](). It then compares the existing FTW index against the tensors declared by the model and identifies discrepancies that need repair [scripts/ftw_hotfix.py:1-22]().

Sources:
* [scripts/ftw_hotfix.py:1-22]()
* [scripts/ftw_hotfix.py:41-49]()

## Common Repair Scenarios

The `ftw_hotfix.py` script handles several specific types of incompatibilities that can arise between older FTW checkpoints and newer FreeToken builds. The tool automatically detects which repairs are necessary by comparing the FTW's `config.json` with the current model's tensor requirements [docs/ftw-hotfix.md:37-38]().

The following table summarizes common issues and how `ftw_hotfix` addresses them:

| Error at load | Checkpoints | Repair | Download |
|---|---|---|---|
| `KeyError: '...input_scale'` | ModelOpt NVFP4 exports with FP8 attention: nvidia/Qwen3.6-27B-NVFP4, RadixArk/Qwen3.8-27B-NVFP4, nvidia/Qwen3.6-35B-A3B-NVFP4 | Add the missing `input_scale` scalars | A few KiB |
| `KeyError: 'model.embed.weight'` | deepseek-ai/DeepSeek-V4-Flash-0731 | Rename the index entries | None |
| `RuntimeError: Unexpected keys ... .weight_scale` | nvidia/GLM-5.2-NVFP4 | Dequantize the old runtime-fp8 weights back to bf16 | None |
| `PLE shard indices are not contiguous 0..N-1: []` | Qwen3.8-Flash-Next (FTWs converted before #420) | Write the PLE table as `ple-table-*.safetensors` | 47.7 GiB |
| `ValueError: ... holds no vision encoder tensors` | Image-input families (Qwen3-VL, Qwen3.6, Qwen3.8-Flash-Next, Gemma-4, GLM-5.3-Flash, Muse-Glimmer, MiniMax-M3) converted before the family served images | Add the vision encoder: the tower's checkpoint tensors are fetched and the family's own weight reader emits them as the converter would | 1 to 4 GiB |

Before any modifications are made, the script performs a validation check to ensure the FTW's shapes, dtypes, byte counts, and shard files are consistent with the model's expectations [docs/ftw-hotfix.md:39-40](). If an FTW is already loadable, it is left untouched [docs/ftw-hotfix.md:40-41]().

Sources:
* [docs/ftw-hotfix.md:28-35]()
* [docs/ftw-hotfix.md:37-38]()
* [docs/ftw-hotfix.md:39-40]()
* [docs/ftw-hotfix.md:40-41]()

## Usage and Command-Line Arguments

The `ftw_hotfix.py` script is executed from the command line. It requires specifying the FTW directory to be repaired and optionally a source for missing tensors.

```bash
# old Qwen3.6-27B-NVFP4 FTW: fetch the missing input_scale values from the Hub, patch in place
python scripts/ftw_hotfix.py --ftw ~/models/Qwen3.6-27B-NVFP4-FTW --repo nvidia/Qwen3.6-27B-NVFP4

# old DeepSeek-V4 FTW: only renames, nothing to download
python scripts/ftw_hotfix.py --ftw ~/models/DeepSeek-V4-Flash-0731-FTW

# old Qwen3.8-Flash-Next FTW: add the 47.7 GiB PLE table from a local copy of the checkpoint, into a new dir
python scripts/ftw_hotfix.py --ftw ~/models/Qwen3.8-Flash-Next-NVFP4-FTW --source ~/models/Qwen3.8-Flash-Next-NVFP4 --out ~/models/Qwen3.8-Flash-Next-NVFP4-FTW-fixed

# Qwen3-VL FTW converted before image input: add the vision encoder (about 1 GiB) from the Hub, in place
python scripts/ftw_hotfix.py --ftw ~/models/Qwen3-VL-8B-Instruct-FTW --repo Qwen/Qwen3-VL-8B-Instruct

# just show what would change
python scripts/ftw_hotfix.py --ftw ~/models/GLM-5.2-NVFP4-FTW --dry-run
```

Key command-line arguments include:
*   `--ftw <ftw_dir>`: Specifies the path to the FTW directory to be repaired [scripts/ftw_hotfix.py:3]().
*   `--out <new_dir>`: (Optional) If provided, the repaired FTW will be written to a new, compact directory, leaving the original untouched [scripts/ftw_hotfix.py:3]().
*   `--repo <hf_repo_id>`: (Optional) Specifies a Hugging Face repository ID to fetch missing tensors via HTTP byte-range requests [scripts/ftw_hotfix.py:4]().
*   `--source <local_hf_dir>`: (Optional) Specifies a local directory containing Hugging Face safetensors to fetch missing tensors [scripts/ftw_hotfix.py:4]().
*   `--revision <rev>`: (Optional) Pins the Hugging Face Hub revision to read from when using `--repo` [scripts/ftw_hotfix.py:4]().
*   `--dry-run`: (Optional) Shows what changes would be made without actually modifying the FTW [scripts/ftw_hotfix.py:4]().

The script requires the `freetoken` package to be installed [docs/ftw-hotfix.md:24](). It downloads only the necessary tensors using byte-range requests, avoiding full checkpoint downloads [docs/ftw-hotfix.md:25]().

Sources:
* [docs/ftw-hotfix.md:6-22]()
* [docs/ftw-hotfix.md:24-25]()
* [scripts/ftw_hotfix.py:3-4]()

## Implementation Details

The `ftw_hotfix.py` script orchestrates a series of operations to repair FTW checkpoints. The core logic involves identifying discrepancies between the model's declared tensors and the FTW's current index, then applying specific fixes.

### Data Flow and Key Functions

The overall data flow can be visualized as follows:

```mermaid
graph TD
    A[Start ftw_hotfix.py] --> B{Parse Arguments};
    B --> C[Load FTW config.json];
    C --> D[Build Model on Meta Device];
    D --> E[Compare Model Tensors vs. FTW Index];
    E --> F{Identify Required Repairs};
    F -- Renames --> G[Apply Renames];
    F -- Dequantization --> H[Dequantize Tensors];
    F -- Missing Tensors --> I[Fetch Tensors from HF/Local];
    F -- Vision Tower Injection --> J[Inject Vision Tower];
    F -- PLE Table Injection --> K[Inject PLE Table];
    G --> L[Update FTW Index];
    H --> L;
    I --> L;
    J --> L;
    K --> L;
    L --> M{Compaction and Atomic Swap};
    M --> N[End];

    subgraph "Tensor Source (TensorSource class)"
        I -- HTTP Byte-Range GET --> I_HF[Hugging Face Hub];
        I -- Local File Read --> I_Local[Local Safetensors];
    end

    subgraph "FTW Operations"
        L -- Append Shard --> L_Append[New Shard File];
        M -- Compact Shards --> M_Compact[Optimized Shard Files];
        M -- Atomic Index Swap --> M_Index[freetoken_weight.json];
    end
```
**Diagram: ftw_hotfix Data Flow**

Sources:
* [scripts/ftw_hotfix.py:96-158]()
* [scripts/ftw_hotfix.py:1-22]()

### TensorSource Class

The `TensorSource` class [scripts/ftw_hotfix.py:96-98]() is responsible for fetching individual tensors from either a Hugging Face repository (using HTTP byte-range requests) or a local directory of safetensors.

```mermaid
classDiagram
    class TensorSource {
        +repo: str | None
        +local: str | None
        +revision: str | None
        -weight_map: dict
        -headers: dict
        +__init__(repo, local, revision)
        +has(name: str) bool
        -range(shard: str, start: int, end: int) bytes
        -header(shard: str) tuple[dict, int]
        +meta(name: str) dict
        +nbytes(name: str) int
        +get(name: str) torch.Tensor
    }
```
**Diagram: TensorSource Class**

*   `__init__(self, repo: str | None, local: str | None, revision: str | None = None)`: Initializes the `TensorSource`. It requires either a `repo` ID or a `local` path. It constructs a `weight_map` by parsing `model.safetensors.index.json` or by inspecting individual safetensor files [scripts/ftw_hotfix.py:99-118]().
*   `_range(self, shard: str, start: int, end: int) -> bytes`: Fetches a byte range from a specified shard. If `self.local` is set, it reads from a local file; otherwise, it uses `requests` to perform an HTTP GET request with a `Range` header to the Hugging Face Hub [scripts/ftw_hotfix.py:122-138]().
*   `_header(self, shard: str) -> tuple[dict, int]`: Reads and caches the safetensors header for a given shard, which contains metadata about the tensors within [scripts/ftw_hotfix.py:140-144]().
*   `meta(self, name: str) -> dict`: Returns the metadata (shape, dtype, data offsets) for a specific tensor by name [scripts/ftw_hotfix.py:147-148]().
*   `get(self, name: str) -> torch.Tensor`: Retrieves the raw bytes for a tensor and converts it into a `torch.Tensor` [scripts/ftw_hotfix.py:153-158]().

Sources:
* [scripts/ftw_hotfix.py:96-158]()

### Vision Tower and PLE Table Injection

For models that gain multimodal capabilities or new components like the PLE table, `ftw_hotfix` can inject the necessary tensors.

*   **Vision Tower Injection**: If an FTW was converted before its model family supported images, the script fetches the vision tower's checkpoint tensors. The model's specific weight reader then emits these tensors under the names the FTW expects [scripts/ftw_hotfix.py:12-13](). The `is_checkpoint_tower_name` function [tests/checkpoint/test_ftw_hotfix_vision.py:42]() helps identify vision-related tensor names. The `read_tower` function [tests/checkpoint/test_ftw_hotfix_vision.py:68]() in the hotfix module handles the actual reading and processing of these tensors.
*   **PLE Table Injection**: For Qwen3.8-Flash-Next FTWs missing the Per-Layer Embedding (PLE) n-gram table, the script writes it as `ple-table-*.safetensors` [scripts/ftw_hotfix.py:13-14](). The PLE table is identified by specific infixes and suffixes in tensor names, such as `_PLE_INFIX` and `_PLE_SCALE_SUFFIX` [scripts/ftw_hotfix.py:61-63]().

Sources:
* [scripts/ftw_hotfix.py:12-14]()
* [scripts/ftw_hotfix.py:61-63]()
* [tests/checkpoint/test_ftw_hotfix_vision.py:42]()
* [tests/checkpoint/test_ftw_hotfix_vision.py:68]()

### Shard Compaction and Atomic Index Swaps

To maintain data integrity and allow for interrupted runs, `ftw_hotfix` employs a robust writing strategy:

*   **In-place updates**: By default, new tensors are appended to a new shard. The `freetoken_weight.json` index is then atomically swapped [docs/ftw-hotfix.md:44-45]().
*   **Compaction**: If shards are left with unreferenced bytes (e.g., after dequantization or renames), they are compacted one at a time into new shard files. Each compaction step concludes with another atomic index swap [docs/ftw-hotfix.md:45-47](). This ensures that the FTW remains loadable at all times, and an interrupted run can be resumed by simply re-executing the command [docs/ftw-hotfix.md:47-48]().
*   **Atomic Index Swap**: Every shard and index write is synced to disk before the index is replaced, guaranteeing that a power loss results in either the old or the new consistent state [docs/ftw-hotfix.md:54-55]().
*   **`--out` option**: If `--out <dir>` is specified, a completely new, compact FTW directory is created, leaving the original untouched [docs/ftw-hotfix.md:48-50]().

Sources:
* [docs/ftw-hotfix.md:44-50]()
* [docs/ftw-hotfix.md:54-55]()

### Progress and Verbosity

The script provides progress bars for long operations. The `--verbose` (`-v`) flag can be used to print per-step lines instead of a progress bar [scripts/ftw_hotfix.py:68-73](), [docs/ftw-hotfix.md:56]().

Sources:
* [docs/ftw-hotfix.md:56]()
* [scripts/ftw_hotfix.py:68-73]()

---

# Page: Build, Release, and CI

# Build, Release, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly-wheels.yml](.github/workflows/nightly-wheels.yml)
- [.github/workflows/promote-beta.yml](.github/workflows/promote-beta.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/install.md](docs/install.md)
- [freetoken-kernel-cache/build_backend.py](freetoken-kernel-cache/build_backend.py)
- [scripts/build-release-wheels.sh](scripts/build-release-wheels.sh)
- [scripts/ci/fetch-nightly-pair.sh](scripts/ci/fetch-nightly-pair.sh)
- [scripts/ci/manylinux-build.sh](scripts/ci/manylinux-build.sh)
- [scripts/publish-wheels.sh](scripts/publish-wheels.sh)

</details>



FreeToken utilizes a sophisticated build pipeline to produce high-performance Python wheels for the inference engine and its pre-compiled kernels. The system is designed to provide `manylinux_2_28` compatible binaries that integrate seamlessly with the PyTorch ecosystem while maintaining strict version provenance.

## Wheel Architecture

FreeToken is distributed as two distinct wheel packages:

1.  **Runtime Wheel (`freetoken`)**: Contains the Python inference engine, CLI tools, and compiled C++/CUDA extension modules for core logic (e.g., CPU MoE, O_DIRECT loading).
2.  **Kernel-Cache Wheel (`freetoken-kernel-cache`)**: A companion wheel containing pre-compiled kernels for specific GPU architectures (e.g., `8.0`, `8.6`, `8.9`, `9.0`, `10.0`, `12.0`) [freetoken-kernel-cache/build_backend.py:115](). This wheel is marked as `py3-none-any` because it contains no Python-version-specific extensions, only architecture-specific binary blobs [scripts/build-release-wheels.sh:21-23]().

### Version Stamping and Provenance
To ensure traceability, wheels are stamped during the build process:
*   **Nightly/Dev Builds**: Versioned as `<version>+g<sha>` or `<version>.dev<run_id>` [scripts/build-release-wheels.sh:18-20](), [scripts/build-release-wheels.sh:122-128]().
*   **Release Builds**: Versioned as a bare PEP 440 version (e.g., `0.1.0`) to satisfy PyPI requirements [scripts/build-release-wheels.sh:146-152]().
*   **Kernel Cache**: Appends the CUDA version (e.g., `+cu130`) to the base version. If the runtime version already has a local segment like `+g<sha>`, it merges them into `0.1.1+cu130.g<sha>` [freetoken-kernel-cache/build_backend.py:55-66]().

**Sources:** [freetoken-kernel-cache/build_backend.py:32-67](), [scripts/build-release-wheels.sh:1-40](), [scripts/build-release-wheels.sh:122-152]()

---

## Build Pipeline Implementation

The build process is centered around `scripts/build-release-wheels.sh`, which orchestrates the compilation and packaging logic.

### Manylinux Docker Environment
To ensure a `glibc 2.28` floor (matching PyTorch's `cu130` wheels), all production wheels are built inside the `pytorch/manylinux2_28-builder:cuda13.0` container [scripts/ci/manylinux-build.sh:3-5]().

### Build Workflow Logic
The `manylinux-build.sh` script re-execs itself inside the container, setting up a persistent `uv` cache to accelerate builds [scripts/ci/manylinux-build.sh:33-58](). It iterates through the `FT_PYTHON_MATRIX` (e.g., `cp310 cp311 cp312 cp313`) to generate ABI-specific runtime wheels [scripts/ci/manylinux-build.sh:82-94]().

### Binary Optimization: `strip_wheel`
The runtime wheels contain large C++ extensions. To reduce distribution size, the build script implements `strip_wheel`, which:
1.  Unpacks the generated `.whl` using `wheel_cli unpack` [scripts/build-release-wheels.sh:95]().
2.  Runs `strip --strip-unneeded` on all `.so` files to remove debug symbols while preserving `.dynsym` for CPython resolution [scripts/build-release-wheels.sh:96-98]().
3.  Repacks the wheel using `wheel_cli pack` and updates the `RECORD` file [scripts/build-release-wheels.sh:100-104]().

### Platform Retagging
Because `setuptools` often tags wheels generically as `linux_x86_64`, the `scripts/ci/retag-manylinux.py` utility is used to upgrade these tags to the specific `manylinux` policy detected by `auditwheel` [scripts/ci/manylinux-build.sh:118-121](). It specifically checks `sym_policy` (glibc symbols) and `machine_policy` (ISA extensions) [scripts/ci/retag-manylinux.py:60-65]().

### Build System Entity Mapping

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Orchestrator** | `scripts/build-release-wheels.sh` | Main entry point for local and CI builds. |
| **Container Driver** | `scripts/ci/manylinux-build.sh` | Manages Docker lifecycle and Python matrix iterations. |
| **Custom Backend** | `freetoken-kernel-cache/build_backend.py` | Handles kernel compilation and version merging for the cache wheel. |
| **Tagging Utility** | `scripts/ci/retag-manylinux.py` | Uses `auditwheel` to safely upgrade `linux_x86_64` tags. |

**Sources:** [scripts/build-release-wheels.sh:1-120](), [scripts/ci/manylinux-build.sh:1-129](), [scripts/ci/retag-manylinux.py:1-107](), [freetoken-kernel-cache/build_backend.py:126-140]()

---

## Continuous Integration (GitHub Actions)

FreeToken uses two primary GitHub Action workflows to manage the lifecycle of the software. Both utilize a self-hosted EC2 runner (labeled `engine-build`) for GPU-accelerated kernel compilation and large-scale binary processing.

### Nightly Wheels Workflow
Triggered daily or manually via `workflow_dispatch` [.github/workflows/nightly-wheels.yml:24-27]().
1.  **Check Phase**: Compares the current `HEAD` SHA against the last published asset in the `nightly` release. If identical, the build is skipped [.github/workflows/nightly-wheels.yml:62-76]().
2.  **Build Phase**: Runs `manylinux-build.sh` on the self-hosted node [.github/workflows/nightly-wheels.yml:81-92]().
3.  **Publish Phase**: Uploads wheels to the `nightly` tag of the `FlashML-org/FreeToken` repository using `scripts/publish-wheels.sh` [.github/workflows/nightly-wheels.yml:133-139]().

### Release Wheels Workflow
Triggered by `v*` tags [.github/workflows/release.yml:35-36]().
1.  **Rehearsal Mode**: Supports `testpypi_rehearsal` via manual dispatch, which stamps wheels with `.dev<run_id>` and uploads to TestPyPI [.github/workflows/release.yml:81-89]().
2.  **Production Release**: Builds the full matrix (cp310-cp313), retags to `manylinux`, and prepares artifacts for PyPI and GitHub Releases [.github/workflows/release.yml:90-92]().
3.  **Security**: Deployment to PyPI is gated by a `pypi` environment with required reviewers [.github/workflows/release.yml:147-150]().

### CI Data Flow and Entity Mapping

FreeToken CI Data Flow:
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        NW[".github/workflows/nightly-wheels.yml"]
        RW[".github/workflows/release.yml"]
        CHECK["check job"]
        PROMOTE[".github/workflows/promote-beta.yml"]
        FETCH_NIGHTLY["scripts/ci/fetch-nightly-pair.sh"]
    end

    subgraph "Runner Space (Self-Hosted)"
        MLB["scripts/ci/manylinux-build.sh"]
        BRW["scripts/build-release-wheels.sh"]
        DOCKER["pytorch/manylinux2_28-builder"]
    end

    subgraph "Distribution Space"
        PYPI["PyPI (Runtime Wheels)"]
        GHR_NIGHTLY["GitHub Releases (FlashML-org/FreeToken:nightly)"]
        GHR_RELEASE["GitHub Releases (FlashML-org/FreeToken:v*)"]
        GHR_BETA["GitHub Releases (FlashML-org/FreeToken-Web:beta)"]
    end

    NW -- "schedule / workflow_dispatch" --> CHECK
    CHECK -- "build required" --> MLB
    RW -- "push: tags v* / workflow_dispatch" --> MLB
    MLB -- "exec" --> DOCKER
    DOCKER -- "runs" --> BRW
    BRW -- "output" --> WHL[".whl files"]

    WHL -- "publish" --> GHR_NIGHTLY
    WHL -- "publish (runtime)" --> PYPI
    WHL -- "publish (kernel-cache + runtime)" --> GHR_RELEASE

    PROMOTE -- "workflow_dispatch" --> FETCH_NIGHTLY
    FETCH_NIGHTLY -- "fetches from" --> GHR_NIGHTLY
    FETCH_NIGHTLY -- "output" --> PROMO_WHL["fetched .whl files"]
    PROMO_WHL -- "publish" --> GHR_BETA

    style GHR_NIGHTLY fill:#f9f,stroke:#333,stroke-width:2px
    style GHR_RELEASE fill:#f9f,stroke:#333,stroke-width:2px
    style GHR_BETA fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [.github/workflows/nightly-wheels.yml:1-119](), [.github/workflows/release.yml:1-153](), [.github/workflows/promote-beta.yml:1-99](), [scripts/ci/fetch-nightly-pair.sh:1-108]()

---

## The Kernel-Cache Companion Wheel

The `freetoken-kernel-cache` package is a critical component for providing an "out-of-the-box" fast experience without requiring users to have a full CUDA toolkit for JIT compilation.

### Build Backend
The wheel uses a custom build backend `freetoken-kernel-cache/build_backend.py`. During the build, it:
1.  Verifies the toolchain via `_check_toolchain()` which calls `module.check_nvcc_matches_torch()` [freetoken-kernel-cache/build_backend.py:22-30]().
2.  Compiles Triton/CUDA kernels for target architectures using `compile_and_package_kernels` from the `freetoken.kernel.aot` module [freetoken-kernel-cache/build_backend.py:77-123]().
3.  Packages the resulting cubins/ptx into the `jit_cache` directory within the wheel [freetoken-kernel-cache/build_backend.py:80]().

### Architecture Support
The backend defaults to a multi-arch fatbin including Ampere (8.0, 8.6), Ada (8.9), Hopper (9.0), and Blackwell (10.0, 12.0) [freetoken-kernel-cache/build_backend.py:103-116](). This can be narrowed via the `FREETOKEN_KERNEL_CACHE_ARCHES` environment variable [freetoken-kernel-cache/build_backend.py:115]().

**Sources:** [freetoken-kernel-cache/build_backend.py:1-143](), [scripts/build-release-wheels.sh:57-70]()

---

## Promotion and Publishing Pipeline

The FreeToken project employs a structured promotion and publishing pipeline to manage the distribution of its wheels across different channels.

### `scripts/publish-wheels.sh`
This script is central to publishing wheels to GitHub Releases. It handles:
*   **Targeting**: Publishes to either a rolling `nightly` prerelease (on `FlashML-org/FreeToken`) or a curated channel like `beta` (on `FlashML-org/FreeToken-Web`) [scripts/publish-wheels.sh:9-10]().
*   **Atomicity**: Deletes previous wheels for a given platform before uploading new ones to prevent serving stale assets [scripts/publish-wheels.sh:15-19]().
*   **Manifests**: After upload, it writes an `engine-<platform>.json` manifest containing URLs, SHA256, and sizes for the wheel pair, allowing consumers to resolve assets with a single static download [scripts/publish-wheels.sh:22-26]().
*   **Validation**: Ensures a complete and consistent wheel pair (runtime + kernel-cache) with matching build stamps before any assets are deleted [scripts/publish-wheels.sh:81-113]().

### `scripts/ci/fetch-nightly-pair.sh`
This script is used to fetch a specific nightly wheel pair, either from the latest `nightly` release or from a `nightly-wheels` workflow run artifact. It performs critical verification steps:
*   **Source Verification**: Checks the `engine-linux_x86_64.json` manifest for the commit SHA and asset details [scripts/ci/fetch-nightly-pair.sh:68-71]().
*   **Integrity Checks**: Verifies downloaded wheels against SHA256 hashes and sizes specified in the manifest [scripts/ci/fetch-nightly-pair.sh:89-93]().
*   **Stamp Agreement**: Confirms that the filename build stamp (`+g<sha>`) matches the source commit, regardless of how the wheels were fetched [scripts/ci/fetch-nightly-pair.sh:101-105]().

### `promote-beta.yml` Workflow
This GitHub Actions workflow is responsible for promoting a selected nightly build to the `FlashML-org/FreeToken-Web` `beta` release.
*   **No Rebuild**: Crucially, this workflow does not rebuild anything. It copies wheels byte-for-byte from the `nightly` release or a specific `nightly-wheels` run artifact [promote-beta.yml:3-5]().
*   **Trigger**: It is `workflow_dispatch` only, requiring explicit manual triggering [promote-beta.yml:21-22]().
*   **Security**: The `release` environment holds the `FREETOKEN_WEB_TOKEN` for cross-repository publishing, and this job runs on a hosted runner, not the self-hosted build node [promote-beta.yml:78-80]().

### Publishing Pipeline Diagram

```mermaid
graph TD
    subgraph "Build & Nightly Release"
        A[".github/workflows/nightly-wheels.yml"] --> B{Build Wheels}
        B --> C[Upload to FlashML-org/FreeToken:nightly]
        C -- "Creates/Updates" --> D[engine-linux_x86_64.json Manifest]
    end

    subgraph "Promotion to Beta"
        E[".github/workflows/promote-beta.yml"] --> F{Fetch Nightly Pair}
        F -- "Uses" --> D
        F -- "Uses (optional)" --> G[Nightly-wheels Run Artifact]
        F --> H{Verify Wheels}
        H --> I[Upload to FlashML-org/FreeToken-Web:beta]
    end

    subgraph "Release to PyPI & GitHub"
        J[".github/workflows/release.yml"] --> K{Build Release Wheels}
        K --> L[Publish Runtime to PyPI]
        K --> M[Publish Kernel-Cache + Runtime to FlashML-org/FreeToken:v*]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [scripts/publish-wheels.sh:1-147](), [scripts/ci/fetch-nightly-pair.sh:1-108](), [.github/workflows/promote-beta.yml:1-99]()

---

For detailed information on the wheel build process, including `build-release-wheels.sh`, `manylinux-build.sh`, `retag-manylinux.py`, `setup.py` C++ extensions, and the `freetoken-kernel-cache` package build backend, see [Wheel Build Pipeline and Kernel Cache](#11.1).

For an in-depth look at the `nightly-wheels.yml` check/build/publish jobs, `publish-wheels.sh` gating and manifests, `fetch-nightly-pair.sh` verification, and the `promote-beta.yml` workflow, refer to [Nightly, Release, and Promotion Workflows](#11.2).

---

# Page: Wheel Build Pipeline and Kernel Cache

# 11.1. Wheel Build Pipeline and Kernel Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [freetoken-kernel-cache/build_backend.py](freetoken-kernel-cache/build_backend.py)
- [freetoken-kernel-cache/pyproject.toml](freetoken-kernel-cache/pyproject.toml)
- [install.sh](install.sh)
- [python/freetoken/attention/fa.py](python/freetoken/attention/fa.py)
- [python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp](python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp)
- [python/freetoken/models/blocks.py](python/freetoken/models/blocks.py)
- [python/freetoken/models/qwen4_exp/model.py](python/freetoken/models/qwen4_exp/model.py)
- [python/freetoken/models/qwen4_exp/ple_disk.py](python/freetoken/models/qwen4_exp/ple_disk.py)
- [python/freetoken/server/args.py](python/freetoken/server/args.py)
- [scripts/build-release-wheels.sh](scripts/build-release-wheels.sh)
- [scripts/ci/manylinux-build.sh](scripts/ci/manylinux-build.sh)
- [scripts/ci/retag-manylinux.py](scripts/ci/retag-manylinux.py)
- [setup.py](setup.py)
- [tests/models/qwen4_exp/test_ple_disk.py](tests/models/qwen4_exp/test_ple_disk.py)

</details>



This page details the FreeToken wheel build pipeline, focusing on the creation of the main `freetoken` runtime wheel and its companion `freetoken-kernel-cache` wheel. It covers the scripts involved, the build environment, the role of C++ extensions, and the custom build backend for the kernel cache.

## Overview of the Build Process

The FreeToken project uses a multi-stage build process to produce Python wheels for distribution. This involves:
1.  **`build-release-wheels.sh`**: The primary script that orchestrates the build of both the `freetoken` runtime wheel and the `freetoken-kernel-cache` wheel. [scripts/build-release-wheels.sh:1-253]()
2.  **`manylinux-build.sh`**: A wrapper script that executes `build-release-wheels.sh` inside a Docker container based on `pytorch/manylinux2_28-builder:cuda13.0`. This ensures compatibility with a wide range of Linux distributions by targeting `glibc 2.28`. [scripts/ci/manylinux-build.sh:1-129]()
3.  **`retag-manylinux.py`**: A Python script used to re-tag the `freetoken` runtime wheels with the appropriate `manylinux` policy detected by `auditwheel`. [scripts/ci/retag-manylinux.py:1-30]()
4.  **`setup.py`**: Defines the C++ extensions for the `freetoken` package, which are compiled during the build process. [setup.py:1-79]()
5.  **`freetoken-kernel-cache/build_backend.py`**: A custom `setuptools` build backend for the `freetoken-kernel-cache` package, responsible for compiling and packaging prebuilt TVM FFI kernels. [freetoken-kernel-cache/build_backend.py:1-143]()

The overall goal is to produce highly optimized wheels that include precompiled CUDA kernels and C++ extensions, ensuring performance and broad compatibility.

### Wheel Build Pipeline Diagram

```mermaid
graph TD
    A[Host Machine] --> B{scripts/ci/manylinux-build.sh};
    B --> C[Docker Container: pytorch/manylinux2_28-builder:cuda13.0];
    C --> D{scripts/build-release-wheels.sh};
    D --> E[Build freetoken runtime wheel];
    D --> F[Build freetoken-kernel-cache wheel];
    E --> G[setup.py: C++ Extensions];
    F --> H[freetoken-kernel-cache/build_backend.py];
    H --> I[freetoken.kernel.aot.compile_and_package_kernels];
    G --> J[Compiled C++ Extensions (.so)];
    I --> K[Prebuilt TVM FFI Kernels (.so)];
    E --> L[freetoken-*.whl (linux_x86_64)];
    F --> M[freetoken_kernel_cache-*.whl (py3-none)];
    L --> N{scripts/ci/retag-manylinux.py};
    N --> O[freetoken-*-manylinux*.whl];
    O --> P[Output: dist/ directory];
    M --> P;
    P --> Q[PyPI / GitHub Releases];

    subgraph "FreeToken Runtime Wheel Build"
        E
        G
        J
        L
        N
        O
    end

    subgraph "FreeToken Kernel Cache Wheel Build"
        F
        H
        I
        K
        M
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [scripts/build-release-wheels.sh:1-253](), [scripts/ci/manylinux-build.sh:1-129](), [scripts/ci/retag-manylinux.py:1-30](), [setup.py:1-79](), [freetoken-kernel-cache/build_backend.py:1-143]()

## `build-release-wheels.sh`

This script is the entry point for building FreeToken wheels. It handles version stamping, cleanup, and orchestrates the build of both the main `freetoken` package and the `freetoken-kernel-cache` package.

Key functionalities:
*   **Environment Variable Configuration**: It reads various environment variables like `FREETOKEN_BUILD_OUT_DIR`, `FREETOKEN_BUILD_PYTHON`, `FREETOKEN_BUILD_NO_ISOLATION`, `FREETOKEN_BUILD_CLEAN`, `FREETOKEN_BUILD_KEEP_TEMP`, `FREETOKEN_BUILD_STRIP`, `FREETOKEN_BUILD_NO_STAMP`, `FREETOKEN_BUILD_RELEASE`, `FREETOKEN_BUILD_DEV_STAMP`, and `FREETOKEN_BUILD_SKIP_KERNEL_CACHE` to control the build process. [scripts/build-release-wheels.sh:9-40]()
*   **Architecture Override Warning**: It warns if `TVM_FFI_CUDA_ARCH_LIST` or `FREETOKEN_KERNEL_CACHE_ARCHES` are set, as these can narrow the kernel-cache fatbin to specific CUDA architectures, potentially leading to compatibility issues. [scripts/build-release-wheels.sh:58-70]()
*   **Wheel Stripping**: The `strip_wheel` function uses `strip --strip-unneeded` to remove debug symbols from the compiled C++ extension modules (`.so` files) within the `freetoken` runtime wheel. This significantly reduces the wheel size while retaining necessary dynamic symbols for CPython. [scripts/build-release-wheels.sh:88-106]()
*   **Cleanup**: The `cleanup_generated` function removes temporary build artifacts from `build/`, `*.egg-info`, and `__pycache__` directories. [scripts/build-release-wheels.sh:109-120]()
*   **Version Stamping**: It dynamically stamps the `python/freetoken/version.py` file with a Git SHA (`+g<sha>`) for development builds or a `.dev<N>` suffix for TestPyPI rehearsals. For release builds, it ensures the version matches the Git tag exactly. This stamping is crucial for unique wheel filenames and traceability. [scripts/build-release-wheels.sh:129-143]()
*   **Build Execution**: It uses `uv build` to build the `freetoken` wheel and then `uv build` again for the `freetoken-kernel-cache` wheel, respecting the `FREETOKEN_BUILD_SKIP_KERNEL_CACHE` flag. [scripts/build-release-wheels.sh:200-201]()

Sources: [scripts/build-release-wheels.sh:1-253]()

## `manylinux-build.sh`

This script is designed to build FreeToken wheels within a `manylinux` Docker container. This approach ensures that the resulting wheels have a `glibc` dependency compatible with a broad range of Linux systems, matching the `glibc 2.28` floor used by PyTorch's CUDA wheels.

Key functionalities:
*   **Docker Container Execution**: The script re-executes itself inside a `pytorch/manylinux2_28-builder:cuda13.0` Docker container. It mounts the FreeToken repository, a persistent cache directory, and an output directory into the container. [scripts/ci/manylinux-build.sh:33-57]()
*   **Ownership Restoration**: It includes a `trap` to restore file ownership to the host user (`FT_HOST_UID`, `FT_HOST_GID`) upon script exit, preventing root-owned files from being left behind in the mounted volumes. [scripts/ci/manylinux-build.sh:68-72]()
*   **`uv` Installation**: Installs `uv` (a fast Python package installer and resolver) into a persistent cache directory within the container. [scripts/ci/manylinux-build.sh:75-79]()
*   **Python Matrix Build**: It iterates through a matrix of Python versions (e.g., `cp310 cp311 cp312 cp313`) specified by `FT_PYTHON_MATRIX`. For each Python version:
    *   It creates a dedicated `uv` virtual environment. [scripts/ci/manylinux-build.sh:94-99]()
    *   Installs `torch` (pinned to `cu130` via a specific index URL), `setuptools`, `wheel`, `ninja`, and `apache-tvm-ffi`. [scripts/ci/manylinux-build.sh:103-106]()
    *   Calls `scripts/build-release-wheels.sh` to build the wheels for the current Python interpreter. The `FREETOKEN_BUILD_SKIP_KERNEL_CACHE` flag ensures the kernel cache wheel is built only once (as it's `py3-none`). [scripts/ci/manylinux-build.sh:108-113]()
*   **Manylinux Retagging**: If `FT_MANYLINUX_RETAG` is enabled (typically for PyPI releases), it installs `auditwheel` and uses `scripts/ci/retag-manylinux.py` to re-tag the `freetoken` runtime wheels from `linux_x86_64` to their detected `manylinux` policy. [scripts/ci/manylinux-build.sh:118-127]()

Sources: [scripts/ci/manylinux-build.sh:1-129]()

## `retag-manylinux.py`

This Python script is used to update the platform tag of a Python wheel to a more specific `manylinux` tag. This is typically done for wheels intended for PyPI distribution, as `manylinux` tags indicate compatibility with a broader range of Linux systems than a generic `linux_x86_64` tag.

Key functionalities:
*   **`auditwheel` Integration**: The script leverages the `auditwheel` tool to inspect and modify the wheel. It uses `auditwheel repair` to analyze the shared library dependencies of the wheel and determine the most appropriate `manylinux` tag. [scripts/ci/retag-manylinux.py:1-30]()
*   **Wheel Renaming**: After `auditwheel` repairs the wheel, it renames the original wheel to the new `manylinux`-compliant filename. [scripts/ci/retag-manylinux.py:25-26]()

Sources: [scripts/ci/retag-manylinux.py:1-30]()

## `setup.py` C++ Extensions

The `setup.py` file defines and builds several C++ extensions for the `freetoken` package using `setuptools` and `torch.utils.cpp_extension.BuildExtension`. These extensions provide performance-critical functionalities.

The C++ extensions include:
1.  **`freetoken.kernel._pinned_tensor`**:
    *   **Purpose**: Provides CUDA runtime API functionalities, specifically for pinned memory operations.
    *   **Source**: `python/freetoken/kernel/csrc/pinned_tensor.cpp`
    *   **Dependencies**: Links against `cudart` (CUDA Runtime Library).
    *   **Build Requirements**: Requires `CUDA_HOME` to be set to locate CUDA headers and libraries. [setup.py:23-28]()
2.  **`freetoken.kernel._cpu_moe`**:
    *   **Purpose**: Implements a CPU-compute Mixture-of-Experts (MoE) executor, used when `--moe-backend cpu` is specified. It includes BF16 GEMV microkernels.
    *   **Source**: `python/freetoken/kernel/csrc/cpu_moe/cpu_moe_ext.cpp`
    *   **Dependencies**: Links against `cudart` for `cudaLaunchHostFunc` (used for submitting/synchronizing graph nodes).
    *   **Portability**: Uses per-function target attributes (e.g., `avx512bf16/avx512f`) and runtime `__builtin_cpu_supports` dispatch, allowing a single binary to be portable with scalar fallbacks. [setup.py:57-66]()
3.  **`freetoken.kernel._ple_store`**:
    *   **Purpose**: Implements a disk-backed PLE (Per-Layer Embedding) row store, used when `--ple-backend disk` is specified. It reads rows directly from checkpoint FP8 shard tensors.
    *   **Source**: `python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp`
    *   **Platform Specificity**: Currently Linux-only, as its `TableFile` and `BatchReader` interfaces rely on Linux-specific I/O mechanisms like `O_DIRECT` and `io_uring`. [setup.py:68-76]()
    *   **Implementation Details**: The C++ implementation handles page-aligned allocations, `pread` operations, and can optionally use `io_uring` for asynchronous I/O. It also includes CUDA stream memory operations (`cuStreamWriteValue64`, `cuStreamWaitValue64`) for flag-based synchronization with the GPU. [python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp:41-99]()

All C++ extensions are compiled with `-O3` optimization and C++17 standard. [setup.py:50](), [setup.py:65](), [setup.py:74]()

Sources: [setup.py:1-79](), [python/freetoken/kernel/csrc/ple_store/ple_store_ext.cpp:1-621]()

## `freetoken-kernel-cache` Package Build Backend

The `freetoken-kernel-cache` package is a crucial component that provides prebuilt TVM FFI kernels. It uses a custom `setuptools` build backend (`build_backend.py`) to manage its compilation and packaging.

### `freetoken-kernel-cache/pyproject.toml`

This file defines the build system and project metadata for the `freetoken-kernel-cache` package.
*   **Build System**: Specifies `setuptools>=77`, `wheel`, `torch>=2.11,<2.12`, and `apache-tvm-ffi==0.1.13.post3` as build requirements. It explicitly sets `build-backend = "build_backend"` and `backend-path = ["."]` to use the custom build logic. [freetoken-kernel-cache/pyproject.toml:1-15]()
*   **Project Metadata**: Defines the package name (`freetoken-kernel-cache`), description, Python requirements (`>=3.10`), license (`Apache-2.0`), and runtime dependencies (`apache-tvm-ffi`). [freetoken-kernel-cache/pyproject.toml:17-23]()
*   **`uv` Source Pinning**: Crucially, it includes `tool.uv.sources` and `tool.uv.index` configurations to pin `torch` to the `pytorch-cu130` index. This ensures that during isolated builds, the correct CUDA-enabled `torch` version is used, which is vital for stamping the kernel cache wheel with the correct `+cuNNN` suffix. [freetoken-kernel-cache/pyproject.toml:29-35]()
*   **Dynamic Versioning**: The package version is dynamically determined using `setuptools.dynamic.version` from `freetoken_kernel_cache.__version__`. [freetoken-kernel-cache/pyproject.toml:42]()
*   **Package Data**: Includes `jit_cache/**/*.so` (the compiled kernels) and `_build_meta.py` in the package data. [freetoken-kernel-cache/pyproject.toml:45]()

Sources: [freetoken-kernel-cache/pyproject.toml:1-45]()

### `freetoken-kernel-cache/build_backend.py`

This custom build backend orchestrates the compilation of TVM FFI kernels and manages the package versioning.

Key functions and their roles:
*   **`_ensure_freetoken_importable()`**: Adds the main `freetoken` Python source directory to `sys.path` to make `freetoken` modules importable during the build process. This is necessary to access `freetoken.version` and `freetoken.kernel.aot`. [freetoken-kernel-cache/build_backend.py:14-20]()
*   **`_check_toolchain()`**: Imports and calls `freetoken.kernel._toolchain.check_nvcc_matches_torch()` to verify that the `nvcc` compiler found in the environment matches the CUDA version reported by `torch`. This prevents mismatches that could lead to runtime errors or incorrect CUDA version stamping. [freetoken-kernel-cache/build_backend.py:23-30]()
*   **`_cuda_version_suffix()`**: Determines the CUDA version suffix (e.g., `+cu130`) for the kernel cache wheel. It reads `torch.version.cuda` and ensures `nvcc` compatibility. An environment variable `FREETOKEN_KERNEL_CACHE_VERSION_SUFFIX` can override this. [freetoken-kernel-cache/build_backend.py:33-48]()
*   **`_write_build_meta()`**: Generates a `_build_meta.py` file containing the `__version__` string for the `freetoken-kernel-cache` package. It merges the `freetoken` runtime version with the CUDA version suffix, ensuring a PEP 440-compliant version string (e.g., `0.1.1+cu130.g<sha>`). [freetoken-kernel-cache/build_backend.py:51-67]()
*   **`_selected_specs()`**: Reads the `FREETOKEN_KERNEL_CACHE_SPECS` environment variable to allow building a subset of kernel specifications. [freetoken-kernel-cache/build_backend.py:69-74]()
*   **`_build_jit_cache()`**: This is the core function for compiling kernels.
    *   It imports `freetoken.kernel.aot.compile_and_package_kernels`. [freetoken-kernel-cache/build_backend.py:77-79]()
    *   It sets the `TVM_FFI_CUDA_ARCH_LIST` environment variable to define the target CUDA architectures for the fatbin (e.g., `8.0 8.6 8.9 9.0 10.0 12.0`). This ensures the compiled kernels support a wide range of NVIDIA GPUs. This list can be overridden by `FREETOKEN_KERNEL_CACHE_ARCHES`. [freetoken-kernel-cache/build_backend.py:103-116]()
    *   It calls `compile_and_package_kernels` with the output directory, build directory, selected specs, and verbosity settings. The `clean` flag (defaulting to `1`) ensures a fresh build, preventing stale kernels from being packaged. [freetoken-kernel-cache/build_backend.py:117-123]()
*   **`prepare_metadata_for_build_wheel()`, `build_wheel()`, `build_sdist()`**: These are standard `setuptools` build backend hooks. They call `_write_build_meta()` to set the version and `build_wheel()` additionally calls `_build_jit_cache()` to compile the kernels. [freetoken-kernel-cache/build_backend.py:126-136]()

Sources: [freetoken-kernel-cache/build_backend.py:1-143]()

### Kernel Compilation Process

The `freetoken-kernel-cache` package relies on `freetoken.kernel.aot.compile_and_package_kernels` to compile TVM FFI kernels. This process involves:
1.  **Kernel Specification**: Kernels are defined in Python, often using Triton or TVM.
2.  **AOT Compilation**: The `compile_and_package_kernels` function performs Ahead-of-Time (AOT) compilation of these kernels. This means the kernels are compiled to machine code (SASS for specific CUDA architectures and PTX for the highest supported architecture) during the wheel build, rather than at runtime (JIT).
3.  **Fatbin Generation**: The compilation targets multiple CUDA architectures (e.g., `sm_80`, `sm_86`, `sm_89`, `sm_90`, `sm_100`, `sm_120`). The resulting `.so` files are "fatbins" containing code for all specified architectures. This allows the same kernel cache wheel to run efficiently on different NVIDIA GPUs without recompilation.
4.  **Packaging**: The compiled `.so` files are then packaged into the `jit_cache` directory within the `freetoken-kernel-cache` wheel.

This AOT compilation strategy significantly reduces model load times and ensures optimal performance by avoiding JIT compilation overhead at runtime.

Sources: [freetoken-kernel-cache/build_backend.py:77-79](), [freetoken-kernel-cache/build_backend.py:103-116]()

## Data Flow for Kernel Cache

```mermaid
graph TD
    A[freetoken-kernel-cache/pyproject.toml] --> B{setuptools build backend};
    B --> C[freetoken-kernel-cache/build_backend.py];
    C --> D[freetoken.version.__version__];
    C --> E[torch.version.cuda];
    C --> F[freetoken.kernel._toolchain.check_nvcc_matches_torch];
    C --> G[freetoken.kernel.aot.compile_and_package_kernels];
    G --> H[Kernel Definitions (Triton/TVM)];
    G --> I[CUDA Toolchain (nvcc)];
    G --> J[TVM FFI Compiler];
    J --> K[Compiled Kernels (.so fatbins)];
    K --> L[freetoken_kernel_cache/jit_cache/];
    C --> M[freetoken_kernel_cache/_build_meta.py (version stamp)];
    L --> N[freetoken_kernel_cache-*.whl];
    M --> N;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [freetoken-kernel-cache/pyproject.toml:1-45](), [freetoken-kernel-cache/build_backend.py:1-143]()

---

# Page: Nightly, Release, and Promotion Workflows

# Nightly, Release, and Promotion Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly-wheels.yml](.github/workflows/nightly-wheels.yml)
- [.github/workflows/promote-beta.yml](.github/workflows/promote-beta.yml)
- [docs/install.md](docs/install.md)
- [scripts/ci/fetch-nightly-pair.sh](scripts/ci/fetch-nightly-pair.sh)
- [scripts/publish-wheels.sh](scripts/publish-wheels.sh)

</details>



This page details the automated workflows for building, publishing, and promoting FreeToken wheel packages. It covers the `nightly-wheels.yml` GitHub Actions workflow, the `publish-wheels.sh` script responsible for gating and creating release manifests, the `fetch-nightly-pair.sh` script used for verifying and fetching wheel pairs, and the `promote-beta.yml` workflow for promoting nightly builds to a curated beta channel.

## Nightly Wheels Workflow (`nightly-wheels.yml`)

The `nightly-wheels.yml` workflow [nightly-wheels.yml:1-2]() is responsible for building and publishing nightly FreeToken engine wheels. These wheels are built from the `main` branch and published to a rolling `nightly` prerelease on the `FlashML-org/FreeToken` GitHub repository [nightly-wheels.yml:1-2]().

### Trigger Policy

The workflow is triggered by:
*   A daily schedule (`cron: "0 11 * * *"`) [nightly-wheels.yml:28]().
*   Manual `workflow_dispatch` with an optional `force` input to rebuild even if the commit is already published [nightly-wheels.yml:29-35]().
*   There is no `pull_request` trigger to prevent untrusted fork code from running on the self-hosted runner [nightly-wheels.yml:15-16]().

### Workflow Jobs

The `nightly-wheels.yml` workflow consists of three main jobs: `check`, `build`, and `publish`.

#### 1. `check` Job

The `check` job runs on a GitHub-hosted `ubuntu-latest` runner [nightly-wheels.yml:54]() and determines if a new build is necessary.

**Purpose**: To avoid unnecessary builds if the `HEAD` commit of the `main` branch has already been published as a nightly wheel [nightly-wheels.yml:48-50]().

**Logic**:
1.  It retrieves the SHA of the current `HEAD` commit (`head_stamp`) [nightly-wheels.yml:65]().
2.  It attempts to read the `engine-linux_x86_64.json` manifest from the `nightly` release to get the `published_stamp` [nightly-wheels.yml:68-71](). If the manifest doesn't exist, it falls back to extracting the stamp from the runtime wheel's name in the release assets [nightly-wheels.yml:71-74]().
3.  It verifies that the `nightly` tag's SHA matches the `published_stamp`. If not, it indicates a previous publish failed, and a rebuild is needed [nightly-wheels.yml:75-79]().
4.  The job outputs a `build` boolean, which is `true` if a build is required (either `FORCE` is `true` or `head_stamp` differs from `published_stamp`) [nightly-wheels.yml:81-86]().

**Diagram: `nightly-wheels.yml` Check Job Data Flow**
```mermaid
graph TD
    A[Trigger: Schedule/Dispatch] --> B{github.repository == 'FlashML-org/FreeToken' && github.ref == 'refs/heads/main'};
    B -- True --> C[Job: check];
    C --> D[Step: "Compare HEAD against the published nightly stamp"];
    D -- GH_TOKEN, FORCE, GITHUB_SHA --> E[Read current HEAD SHA];
    E --> F[Attempt to fetch engine-linux_x86_64.json from nightly release];
    F -- Success --> G[Extract "commit" from manifest (published_stamp)];
    F -- Failure/No manifest --> H[Extract stamp from freetoken-*.whl asset name];
    G --> I{Compare published_stamp with nightly tag SHA};
    H --> I;
    I -- Mismatch --> J[published_stamp = ""];
    J --> K{FORCE is true OR head_stamp != published_stamp};
    K -- True --> L[Output: build=true];
    K -- False --> M[Output: build=false];
    L --> N[Job: build];
    M --> O[Skip Job: build];
```
Sources:
*   `.github/workflows/nightly-wheels.yml:1-86`

#### 2. `build` Job

The `build` job runs on a `self-hosted, linux, engine-build` runner [nightly-wheels.yml:91]() and is conditional on the `check` job outputting `build: true` [nightly-wheels.yml:90]().

**Purpose**: To compile FreeToken and `freetoken-kernel-cache` wheels.

**Steps**:
1.  **Clean workspace**: A `docker run` command is used to clean the workspace, ensuring no root-owned files from previous interrupted builds remain [nightly-wheels.yml:97-99]().
2.  **Checkout code**: The repository is checked out [nightly-wheels.yml:100]().
3.  **Build wheels**: The `scripts/ci/manylinux-build.sh` script is executed to build the wheels within a `manylinux` container [nightly-wheels.yml:101-102](). This script is responsible for creating the `freetoken` and `freetoken-kernel-cache` wheel files.
4.  **Upload artifact**: The built `.whl` files from the `dist/` directory are uploaded as a `wheels` artifact, retained for 7 days [nightly-wheels.yml:103-108]().

Sources:
*   `.github/workflows/nightly-wheels.yml:89-108`
*   `scripts/ci/manylinux-build.sh` (implied by call, not provided)

#### 3. `publish` Job

The `publish` job runs on a GitHub-hosted `ubuntu-latest` runner [nightly-wheels.yml:118]() and is conditional on the `check` job outputting `build: true` [nightly-wheels.yml:117]().

**Purpose**: To publish the built wheels to the `nightly` GitHub release.

**Security**: This job runs on a hosted runner and uses a job-scoped `GITHUB_TOKEN` with `write` permissions for `contents` [nightly-wheels.yml:123-124](). This prevents a compromised self-hosted build node from directly writing to releases [nightly-wheels.yml:110-112]().

**Steps**:
1.  **Checkout code**: The repository is checked out [nightly-wheels.yml:125-128]().
2.  **Download artifact**: The `wheels` artifact from the `build` job is downloaded into the `dist` directory [nightly-wheels.yml:129-132]().
3.  **Publish wheels**: The `scripts/publish-wheels.sh` script is executed to publish the wheels. This script handles deleting old assets, uploading new ones, and updating the release manifest [nightly-wheels.yml:133-139]().
    *   `GH_TOKEN`: Provided by GitHub Actions for authentication [nightly-wheels.yml:134]().
    *   `FREETOKEN_RELEASE_REPO`: Set to `github.repository` (e.g., `FlashML-org/FreeToken`) [nightly-wheels.yml:135]().
    *   `FREETOKEN_RELEASE_TAG`: Set to `nightly` [nightly-wheels.yml:136]().
    *   `FREETOKEN_RELEASE_ROLLING`: Set to `1` to enable rolling release behavior [nightly-wheels.yml:137]().
    *   `FREETOKEN_RELEASE_COMMIT`: Set to `github.sha` to indicate the commit the rolling tag should move to [nightly-wheels.yml:138]().

Sources:
*   `.github/workflows/nightly-wheels.yml:115-139`
*   `scripts/publish-wheels.sh:1-147`

## Wheel Publishing (`scripts/publish-wheels.sh`)

The `scripts/publish-wheels.sh` script is a critical component for managing GitHub releases of FreeToken wheels [publish-wheels.sh:1-2](). It handles publishing a pair of wheels (runtime and kernel-cache) to a specified GitHub release.

### Usage and Modes

The script takes a `dist-dir` as an argument, defaulting to `./dist` [publish-wheels.sh:6,40](). It operates in two main modes:

1.  **Rolling `nightly` prerelease**: This mode is used by the `nightly-wheels.yml` workflow.
    *   The release is created on first use [publish-wheels.sh:9]().
    *   After each publish, its notes are rewritten from the manifest, and its tag is moved to `FREETOKEN_RELEASE_COMMIT` [publish-wheels.sh:10-11]().
    *   It is designed for Linux-only wheels [publish-wheels.sh:11]().
2.  **Curated channel (e.g., `beta`)**: Used by `promote-beta.yml`.
    *   The release must already exist [publish-wheels.sh:12]().
    *   Only the wheels and the manifest are replaced; notes and tag are left untouched [publish-wheels.sh:13-14]().

### Key Functionality

*   **Prune-then-upload strategy**: The script first deletes the release's previous wheels for the platforms being published, then uploads the new ones [publish-wheels.sh:15-19](). This ensures that consumers always get the latest pair and avoids issues with old and new wheels coexisting [publish-wheels.sh:17-19]().
*   **Manifest generation**: After uploading, it writes an `engine-<platform>.json` manifest to the release. This JSON file contains the URLs, SHA256 hashes, and sizes of the wheel pair, allowing consumers to resolve the pair with a single static download [publish-wheels.sh:22-26]().
*   **Gating and validation**:
    *   It requires `gh` and `jq` to be installed [publish-wheels.sh:46-47]().
    *   It validates the presence of `FREETOKEN_RELEASE_REPO` and `FREETOKEN_RELEASE_TAG` environment variables [publish-wheels.sh:50]().
    *   In rolling mode, it strictly checks for `FREETOKEN_RELEASE_COMMIT` and prevents running against release tags (e.g., `vX.Y.Z`) [publish-wheels.sh:56-61]().
    *   It ensures that exactly one runtime wheel and one kernel-cache wheel are present for each platform, and that their `+g<sha>` stamps match if present [publish-wheels.sh:86-105]().
    *   For rolling releases, it enforces that wheels must be stamped and the `FREETOKEN_RELEASE_COMMIT` matches the wheel's stamp [publish-wheels.sh:106-110]().

### Environment Variables

*   `FREETOKEN_RELEASE_REPO`: Target GitHub repository (e.g., `FlashML-org/FreeToken`) [publish-wheels.sh:29]().
*   `FREETOKEN_RELEASE_TAG`: Release tag (e.g., `nightly`, `beta`) [publish-wheels.sh:30]().
*   `FREETOKEN_RELEASE_ROLLING`: Set to `1` for rolling nightly mode [publish-wheels.sh:31]().
*   `FREETOKEN_RELEASE_COMMIT`: Full SHA for the rolling tag to move to [publish-wheels.sh:32]().

**Diagram: `scripts/publish-wheels.sh` Workflow**
```mermaid
graph TD
    A[Start: scripts/publish-wheels.sh dist-dir] --> B{Validate Environment Variables};
    B -- Missing/Invalid --> C[Error: Die];
    B -- Valid --> D{Check for gh, jq, dist-dir};
    D -- Missing --> C;
    D -- Present --> E{Determine Platforms from Wheels};
    E --> F{Validate Wheel Pairs: 1 runtime + 1 kernel-cache per platform, matching stamps};
    F -- Invalid --> C;
    F -- Valid --> G{Handle Rolling Release Creation/Update};
    G -- Rolling Mode, Release Not Found --> H[Create New Release];
    G -- Release Found/Curated Mode --> I[Get Existing Release ID and Assets];
    H --> J[Delete Old Assets for Target Platforms];
    I --> J;
    J --> K[Upload New Wheels to Release];
    K --> L[Generate and Upload engine-<platform>.json Manifest];
    L --> M[End: Wheels Published];
```
Sources:
*   `scripts/publish-wheels.sh:1-147`

## Nightly Pair Fetching (`scripts/ci/fetch-nightly-pair.sh`)

The `scripts/ci/fetch-nightly-pair.sh` script is used to download a nightly wheel pair (runtime and kernel-cache) into a local directory [fetch-nightly-pair.sh:1-2](). This script is crucial for promotion workflows, as it ensures that the wheels being promoted are correctly identified and verified.

### Usage and Modes

The script takes an optional `dist-dir` argument, defaulting to `./dist` [fetch-nightly-pair.sh:5,24](). It can fetch wheels from two sources:

1.  **Rolling `nightly` release**: By default, it fetches the latest pair from the `nightly` release on `FlashML-org/FreeToken` [fetch-nightly-pair.sh:8,21-22](). It uses the `engine-linux_x86_64.json` manifest to identify and verify the wheels [fetch-nightly-pair.sh:8,68-70]().
2.  **GitHub Actions `wheels` artifact**: If `RUN_ID` is provided, it downloads the `wheels` artifact from a specific `nightly-wheels` workflow run [fetch-nightly-pair.sh:9-10,23,42-66](). This is useful for promoting an earlier night's build.

### Verification and Gating

The script performs extensive verification:
*   **Tool availability**: Checks for `gh`, `jq`, `curl`, and `sha256sum` [fetch-nightly-pair.sh:30-32]().
*   **Commit validation**:
    *   If `EXPECT_COMMIT` is provided, it ensures the fetched wheels were built from that specific commit SHA [fetch-nightly-pair.sh:11,33-35,53-54,73-74]().
    *   It verifies that the filename stamp (`+g<sha>`) on each wheel matches the source commit [fetch-nightly-pair.sh:96-104]().
*   **Manifest integrity (when fetching from release)**:
    *   Downloads `engine-linux_x86_64.json` [fetch-nightly-pair.sh:68-70]().
    *   Validates the `name`, `url`, `sha256`, and `size` fields within the manifest [fetch-nightly-pair.sh:78-86]().
    *   Compares downloaded file size and SHA256 hash against the manifest values [fetch-nightly-pair.sh:89-92]().
*   **Artifact validation (when fetching from `RUN_ID`)**:
    *   Verifies the `RUN_ID` corresponds to a successful `Nightly wheels` workflow run on the `main` branch [fetch-nightly-pair.sh:49-52]().
    *   Checks if the `wheels` artifact exists and has not expired [fetch-nightly-pair.sh:57-62]().

**Diagram: `scripts/ci/fetch-nightly-pair.sh` Data Flow**
```mermaid
graph TD
    A[Start: fetch-nightly-pair.sh] --> B{Check for RUN_ID};
    B -- RUN_ID Present --> C[Fetch from GitHub Actions Artifact];
    C --> D[Get Run Details (workflow, branch, SHA, conclusion)];
    D --> E{Validate Run Details (Nightly wheels, main, success)};
    E -- Invalid --> F[Error];
    E -- Valid --> G{Check for 'wheels' artifact existence and expiry};
    G -- Invalid/Expired --> F;
    G -- Valid --> H[Download 'wheels' artifact into dist-dir];
    H --> I[Set source_commit from run SHA];

    B -- RUN_ID Absent --> J[Fetch from Nightly Release];
    J --> K[Download engine-linux_x86_64.json manifest];
    K --> L{Validate Manifest Content (commit, URLs, SHAs, sizes)};
    L -- Invalid --> F;
    L -- Valid --> M[Set source_commit from manifest];
    M --> N[Download wheels based on manifest URLs];
    N --> O{Verify downloaded wheel SHA256 and size against manifest};
    O -- Mismatch --> F;

    I --> P[Validate Filename Stamps of Downloaded Wheels];
    O --> P;
    P --> Q{Compare wheel stamps with source_commit and EXPECT_COMMIT};
    Q -- Mismatch --> F;
    Q -- Match --> R[End: Wheels fetched and verified in dist-dir];
```
Sources:
*   `scripts/ci/fetch-nightly-pair.sh:1-109`

## Promotion Workflow (`promote-beta.yml`)

The `promote-beta.yml` workflow is responsible for promoting a nightly wheel pair to FreeToken-Web's curated `beta` release [promote-beta.yml:1-2](). This workflow does not build anything; it copies an existing, verified wheel pair.

### Trigger Policy

This workflow is triggered exclusively by `workflow_dispatch` [promote-beta.yml:22](). It requires write permissions to dispatch, and the `release` environment holds the cross-repo `FREETOKEN_WEB_TOKEN` secret [promote-beta.yml:10-11]().

### Workflow Jobs

The `promote-beta.yml` workflow consists of two main jobs: `fetch` and `publish`.

#### 1. `fetch` Job

The `fetch` job runs on a GitHub-hosted `ubuntu-latest` runner [promote-beta.yml:47]().

**Purpose**: To retrieve a specific nightly wheel pair for promotion.

**Steps**:
1.  **Checkout code**: The repository is checked out [promote-beta.yml:56-59]().
2.  **Fetch nightly pair**: The `scripts/ci/fetch-nightly-pair.sh` script is executed [promote-beta.yml:60-66]().
    *   `GH_TOKEN`: Provided by GitHub Actions for authentication [promote-beta.yml:61]().
    *   `NIGHTLY_REPO`: Set to `github.repository` (e.g., `FlashML-org/FreeToken`) [promote-beta.yml:62]().
    *   `NIGHTLY_TAG`: Set to `nightly` [promote-beta.yml:63]().
    *   `EXPECT_COMMIT`: Passed from `workflow_dispatch` input, allowing to specify a required commit SHA [promote-beta.yml:25-27,64]().
    *   `RUN_ID`: Passed from `workflow_dispatch` input, allowing to fetch from a specific `nightly-wheels` run artifact [promote-beta.yml:28-30,65]().
3.  **Upload artifact**: The fetched `.whl` files are uploaded as a `promote-wheels` artifact, retained for 1 day [promote-beta.yml:67-72]().

Sources:
*   `.github/workflows/promote-beta.yml:44-72`
*   `scripts/ci/fetch-nightly-pair.sh:1-109`

#### 2. `publish` Job

The `publish` job runs on a GitHub-hosted `ubuntu-latest` runner [promote-beta.yml:76]() and is dependent on the `fetch` job [promote-beta.yml:75](). It runs within the `release` environment, which provides access to the `FREETOKEN_WEB_TOKEN` secret [promote-beta.yml:78,89]().

**Purpose**: To publish the fetched wheels to the `beta` release of the `FlashML-org/FreeToken-Web` repository.

**Steps**:
1.  **Checkout code**: The repository is checked out [promote-beta.yml:80-83]().
2.  **Download artifact**: The `promote-wheels` artifact from the `fetch` job is downloaded into the `dist` directory [promote-beta.yml:84-87]().
3.  **Publish to beta release**: The `scripts/publish-wheels.sh` script is executed [promote-beta.yml:88-92]().
    *   `GH_TOKEN`: Set to `secrets.FREETOKEN_WEB_TOKEN` for cross-repo publishing [promote-beta.yml:89]().
    *   `FREETOKEN_RELEASE_REPO`: Set to `env.WEB_REPO` (`FlashML-org/FreeToken-Web`) [promote-beta.yml:90]().
    *   `FREETOKEN_RELEASE_TAG`: Set to `env.WEB_TAG` (`beta`) [promote-beta.yml:91]().
    *   Note that `FREETOKEN_RELEASE_ROLLING` is not set, so `publish-wheels.sh` operates in curated channel mode, preserving existing release notes and tags [publish-wheels.sh:12-14]().
4.  **Summary**: A summary of the promoted wheels is added to the GitHub Actions step summary [promote-beta.yml:93-99]().

Sources:
*   `.github/workflows/promote-beta.yml:75-99`
*   `scripts/publish-wheels.sh:1-147`

### Installation of Nightly Wheels

Users can install nightly wheels directly from the GitHub releases page. The `docs/install.md` documentation provides instructions for installing from nightly wheels [docs/install.md:27-38](). It emphasizes that the filenames carry a `+g<sha>` build stamp and change nightly, so users should pin a specific wheel URL rather than relying on the `nightly` tag directly [docs/install.md:40-42](). The `engine-linux_x86_64.json` manifest is mentioned as a way for scripts to find the current pair [docs/install.md:43]().

Sources:
*   `docs/install.md:27-43`

---

# Page: Testing and Benchmarks

# Testing and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_decode_moe.py](benchmarks/bench_decode_moe.py)
- [benchmarks/bench_load_weight_generic.py](benchmarks/bench_load_weight_generic.py)
- [benchmarks/bench_offload_cache_copy.py](benchmarks/bench_offload_cache_copy.py)
- [pyproject.toml](pyproject.toml)
- [python/freetoken/checkpoint/__main__.py](python/freetoken/checkpoint/__main__.py)
- [python/freetoken/daemon/app.py](python/freetoken/daemon/app.py)
- [python/freetoken/daemon/serve_manager.py](python/freetoken/daemon/serve_manager.py)
- [python/freetoken/gpu_select.py](python/freetoken/gpu_select.py)
- [python/freetoken/kernel/triton/e4m3_compat.py](python/freetoken/kernel/triton/e4m3_compat.py)
- [tests/README.md](tests/README.md)
- [tests/mm/test_processor.py](tests/mm/test_processor.py)
- [tests/tokenizer/test_mm_tokenize.py](tests/tokenizer/test_mm_tokenize.py)

</details>



This page provides an overview of FreeToken's testing infrastructure and benchmark harnesses. The test suite ensures the correctness and robustness of the codebase, covering everything from low-level kernel functionality to high-level API behavior. The benchmark suite focuses on performance measurement and profiling of key components.

This is a PARENT page. For detailed information on specific testing aspects, refer to the child pages:
- [Testing Guide](#12.1) — Covers the test suite structure, how to run tests (pytest, GPU requirements, `needs_weights` markers), end-to-end benchmark tests, multimodal/model configuration tests, and guidelines for writing new tests.
- [Benchmarks](#12.2) — Details the `benchmarks/` directory, including `bench_decode_moe.py`, `bench_load_weight_generic.py`, `bench_offload_cache_copy.py`, and the `ft bench bw` utility for PCIe/CPU profiling.

## Testing Guide

FreeToken utilizes a comprehensive test suite based on `pytest` to ensure functional correctness across its distributed components, inference engine, and specialized CUDA kernels. The suite covers unit tests for individual modules, integration tests for the ZMQ-based server architecture, and end-to-end (e2e) benchmarks for model performance and accuracy.

### Test Suite Structure

The tests are organized to mirror the codebase structure, separating core logic from server-side protocol handling and hardware-specific kernel verification.

| Directory | Scope | Key Components Tested |
|:---|:---|:---|
| `daemon/` | `freetoken.daemon` | Torch-free supervisor (import safety, serve manager) [tests/README.md:10-10]() |
| `server/` | `freetoken.server` | OpenAI/Anthropic/Responses APIs, streaming, parsers, accounting, maintenance state [tests/README.md:11-11]() |
| `scheduler/` | `freetoken.scheduler` | Chunked prefill, cache manager, commit/window locking, status reporting, KV usage, cost accounting [tests/README.md:12-12]() |
| `kvcache/` | `freetoken.kvcache` | Paged pools (incl. DSV4's), rebuild, cache-cost accounting; the three prefix caches live in `kvcache/radix/` behind a shared reference model [tests/README.md:13-13]() |
| `tokenizer/` | `freetoken.tokenizer` | Tokenize/detokenize request plumbing, thinking-mode resolution [tests/README.md:14-14]() |
| `engine/` | `freetoken.engine` | Cache budget planning, config resolution, backend gating [tests/README.md:15-15]() |
| `kernels/` | `freetoken.kernel` / `freetoken.layers` | Attention, rope, fused ops, JIT cache, pinned memory [tests/README.md:16-16]() |
| `moe/` | `freetoken.moe` | Offload cache, CPU/GPU expert kernels, quantized backends (fp8/nvfp4/mxfp4/q4_0) [tests/README.md:17-17]() |
| `models/` | `freetoken.models` | The registry, and the loading machinery every model shares (sharding, qkv/expert merge, streaming layers into banks) [tests/README.md:18-18]() |
| `e2e/` | Real-server gates | AIME 24/25/26 generation, runtime cache rebuild [tests/README.md:19-19]() |

### Code-to-Entity Mapping: Server Testing
The following diagram illustrates how the `FakeState` and `TestClient` entities in `tests/server/test_openai_api.py` simulate the production `FrontendManager` and network stack.

"Server Testing Environment"
```mermaid
graph TD
    subgraph "Test Space (test_openai_api.py)"
        TC["TestClient (FastAPI)"]
        FS["FakeState (Mock Frontend)"]
        replies["replies: list[UserReply]"]
    end

    subgraph "Production Entities (freetoken.server)"
        OR["register_openai_routes"]
        HCR["handle_chat_completion"]
        GS["GenSpec"]
    end

    TC -- "POST /v1/chat/completions" --> OR
    OR -- "Calls" --> HCR
    HCR -- "Request -> GenSpec" --> GS
    HCR -- "State Interaction" --> FS
    FS -- "Pops Mocks" --> replies
```
Sources: [tests/server/test_openai_api.py:7-40](), [tests/server/test_openai_api.py:120-140]()

### Running Tests

For detailed instructions on running tests, including GPU requirements and `needs_weights` markers, see [Testing Guide](#12.1).

### Multimodal and Model Configuration Tests

Multimodal tests, such as those in `tests/tokenizer/test_mm_tokenize.py` [tests/tokenizer/test_mm_tokenize.py:1-1](), verify image tokenization and placeholder expansion for various models like Qwen-VL, Gemma-4, GLM-5.3, Muse-Glimmer, and MiniMax-M3. These tests often require specific model checkpoints to be present, indicated by environment variables like `FREETOKEN_QWEN36_MODEL` or `FREETOKEN_GEMMA4_MODEL` [tests/tokenizer/test_mm_tokenize.py:13-29](). They check aspects like `mrope_positions` generation, `grid_thw` calculations, and correct handling of `image_max_tokens` [tests/tokenizer/test_mm_tokenize.py:61-95]().

### Engine and Resource Planning

The `tests/engine/test_cache_budget.py` suite validates the complex arithmetic used to partition VRAM between the KV cache and MoE expert cache.

*   **Priority Logic**: Tests verify that `plan_cache_budget` correctly prioritizes MoE expert residency while respecting the `kv_reserve_pages` floor [tests/engine/test_cache_budget.py:14-25](), [tests/engine/test_cache_budget.py:27-38]().
*   **Hardware Caps**: Ensures that for `nvfp4_marlin` kernels, the cache size is clamped to the hardware-supported 992 slots [tests/engine/test_cache_budget.py:40-49](), [tests/engine/test_cache_budget.py:115-123]().
*   **Config Reconciliation**: Validates `_adjust_config` logic for specific models like DeepSeek-V4, ensuring `page_size` is overridden to match the P-token window [tests/engine/test_cache_budget.py:162-171]().

Sources: [tests/engine/test_cache_budget.py:10-123](), [tests/engine/test_cache_budget.py:162-182]()

### Scheduler and Cache Management

Tests in `tests/scheduler/` validate the request lifecycle and the "hybrid" cache management required for recurrent architectures (Mamba/GDN).

#### Hybrid Cache Lifecycle
The `tests/scheduler/test_hybrid_cache_manager.py` file exercises the dual-currency wiring (KV pages + GDN slots) without requiring a full engine.

"Hybrid Cache Management"
```mermaid
graph LR
    subgraph "CacheManager (hybrid_radix)"
        TR["Radix Tree"]
        PT["Page Table (KV)"]
        LSP["LinearStatePool (GDN)"]
    end

    subgraph "Request Entities (fretoken.core)"
        Req["Req Object"]
        LS["linear_slot_idx (Live)"]
        PP["mamba_ping_pong (Snapshots)"]
    end

    Req -- "donate snapshot" --> TR
    TR -- "owns" --> PP
    Req -- "reclaims" --> LSP
```
Sources: [tests/scheduler/test_hybrid_cache_manager.py:31-63](), [tests/scheduler/test_hybrid_cache_manager.py:101-117]()

*   **Idempotency**: `test_free_req_slots_idempotent` ensures that racing abort/finish calls do not double-free GDN slots back to the `LinearStatePool` [tests/scheduler/test_hybrid_cache_manager.py:85-98]().
*   **Alignment**: `test_prefill_chunk_ends_on_a_page_boundary` verifies that hybrid models align prefill chunks to the `page_size` to ensure snapshot consistency [tests/scheduler/test_hybrid_cache_manager.py:119-135]().

### KV Cache Verification and Rebuilds

Tests in `tests/kvcache/test_kv_cache_rebuild.py` ensure that VRAM pools can be resized at runtime (e.g., during `ft ctl` operations) without losing object identity.

*   **Identity Preservation**: Resizing a pool (e.g., `MHAKVCache.rebuild`) refreshes the underlying `_kv_buffer` and views while maintaining the same Python object ID to keep engine references valid [tests/kvcache/test_kv_cache_rebuild.py:23-38]().
*   **Multi-Slab Pools**: Validates that `DSAKVCache` and `MLAKVCache` correctly calculate `unit_bytes()` by summing across latent and index slabs [tests/kvcache/test_kv_cache_rebuild.py:49-66]().
*   **Linear State Rebuild**: Ensures that `LinearStatePool` (GDN) preserves `dtype` (e.g., FP32 for recurrent states, BF16 for convolution states) across resizes [tests/kvcache/test_kv_cache_rebuild.py:146-171]().

Sources: [tests/kvcache/test_kv_cache_rebuild.py:23-47](), [tests/kvcache/test_kv_cache_rebuild.py:146-173]()

### Numerical Alignment Tests

The `tests/moe/test_cpu_moe.py` suite ensures that the `CpuMoeExecutor` (C++ extension) produces results identical to the GPU-based Triton kernels (`fused_experts_decode_impl`) [tests/moe/test_cpu_moe.py:3-10]().

*   **Supported Formats**: BF16, NVFP4, and MXFP4 [tests/moe/test_cpu_moe.py:31-31](), [tests/moe/test_cpu_moe.py:101-101]().
*   **Validation**: Tests compare output tensors across different batch sizes (1, 2, 5, 16) using a tight relative tolerance (typically `< 2e-2`) [tests/moe/test_cpu_moe.py:40-40](), [tests/moe/test_cpu_moe.py:75-75]().
*   **CUDA Graphs**: Replay tests verify that `cudaLaunchHostFunc` nodes correctly track new routing data through pinned buffers rather than baking in stale pointers [tests/moe/test_cpu_moe.py:7-10]().

### Guidelines for New Tests

For guidelines on writing new tests, see [Testing Guide](#12.1).

Sources:
- [tests/server/test_openai_api.py:1-211]()
- [tests/scheduler/test_abort_inflight_prefill.py:1-170]()
- [tests/scheduler/test_hybrid_cache_manager.py:1-155]()
- [tests/kvcache/test_kv_cache_rebuild.py:1-180]()
- [tests/moe/test_cpu_moe.py:1-194]()
- [tests/engine/test_cache_budget.py:1-182]()
- [tests/tokenizer/test_mm_tokenize.py:1-216]()
- [tests/mm/test_processor.py:1-417]()
- [tests/README.md:1-107]()

## Benchmarks

The `benchmarks/` directory contains specialized harnesses for profiling FreeToken's performance-critical components. These benchmarks are distinct from the functional tests and focus on measuring speed, throughput, and resource utilization. For detailed information on each benchmark, see [Benchmarks](#12.2).

### MoE Decode Performance (`bench_decode_moe.py`)

The `bench_decode_moe.py` script measures single-stream (batch size 1) decode performance for MoE models across different offload backends (offload, CPU, hybrid). It operates through the real `ft serve` path, capturing client-side metrics like time-to-first-token (TTFT) and decode tokens per second (tok/s) [benchmarks/bench_decode_moe.py:1-13](). It uses AIME-25 problems as a realistic reasoning workload to ensure representative expert routing [benchmarks/bench_decode_moe.py:20-22]().

"MoE Decode Benchmark Flow"
```mermaid
graph TD
    A[bench_decode_moe.py] --> B{Spawn ft serve};
    B --> C[Send Chat Request (stream=true)];
    C --> D[Receive SSE Events];
    D --> E[Timestamp Events];
    E --> F[Calculate decode_tok_s and TTFT];
    F --> G[Report Metrics];

    subgraph "ft serve process"
        H[Model Loading]
        I[Scheduler]
        J[MoE Backend (offload/cpu/hybrid)]
        K[Detokenizer]
        L[HTTP/SSE Server]
    end

    B -- "configures" --> H;
    C -- "requests generation" --> I;
    I -- "uses" --> J;
    J -- "outputs tokens" --> K;
    K -- "sends deltas" --> L;
    L -- "streams to client" --> D;
```
Sources: [benchmarks/bench_decode_moe.py:1-42]()

### Expert Bank Loading (`bench_load_weight_generic.py`)

The `bench_load_weight_generic.py` benchmark profiles the startup cost associated with loading MoE expert banks. It compares three loading modes: serial (baseline), parallel (multi-threaded `O_DIRECT` read), and FTW (reading from the optimized FreeToken Weight format) [benchmarks/bench_load_weight_generic.py:1-18](). Each mode runs in a separate subprocess to prevent memory interference and measures real disk I/O by evicting the page cache [benchmarks/bench_load_weight_generic.py:20-24](). Checksums are used to verify data integrity across different loading methods [benchmarks/bench_load_weight_generic.py:103-133]().

Sources: [benchmarks/bench_load_weight_generic.py:1-134]()

### Offload Cache Copy Performance (`bench_offload_cache_copy.py`)

The `bench_offload_cache_copy.py` script measures the performance of the MoE offload cache's copy path, specifically the `ensure_experts` and `copy_missing` operations. It sweeps across batch sizes and miss rates to simulate various workload conditions and extrapolates the copy cost per decode token across all MoE layers [benchmarks/bench_offload_cache_copy.py:1-6](). This benchmark uses `OffloadMoeCache` directly, bypassing the full engine to isolate the cache copy overhead [benchmarks/bench_offload_cache_copy.py:100-119]().

Sources: [benchmarks/bench_offload_cache_copy.py:1-119]()

### PCIe/CPU Bandwidth Profiling (`ft bench bw`)

The `ft bench bw` command (exposed via the daemon's `/bench` endpoint [python/freetoken/daemon/app.py:56-59]()) is used to profile PCIe and CPU bandwidth. This profiling is crucial for calibrating the hybrid MoE backend, which dynamically adjusts the fetch-fraction based on the relative speeds of PCIe transfers and CPU compute. The results of this benchmark inform the `hybrid-fetch` parameter in `bench_decode_moe.py` [benchmarks/bench_decode_moe.py:98-101](). The `e4m3_compat.py` module also uses `freetoken.gpu_select.assigned_visible_gpu()` to determine if native FP8 (sm_89+) is available, which can impact benchmark results [python/freetoken/kernel/triton/e4m3_compat.py:61-67]().

Sources: [python/freetoken/daemon/app.py:56-59](), [benchmarks/bench_decode_moe.py:98-101](), [python/freetoken/kernel/triton/e4m3_compat.py:61-67]()

---

# Page: Testing Guide

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [python/freetoken/mm/processors/glm5_next.py](python/freetoken/mm/processors/glm5_next.py)
- [python/freetoken/models/glm5_next/__init__.py](python/freetoken/models/glm5_next/__init__.py)
- [python/freetoken/models/glm5_next/config.py](python/freetoken/models/glm5_next/config.py)
- [python/freetoken/models/glm5_next/mlp.py](python/freetoken/models/glm5_next/mlp.py)
- [python/freetoken/models/glm5_next/model.py](python/freetoken/models/glm5_next/model.py)
- [python/freetoken/models/glm5_next/vision.py](python/freetoken/models/glm5_next/vision.py)
- [python/freetoken/models/glm5_next/weight.py](python/freetoken/models/glm5_next/weight.py)
- [python/freetoken/models/qwen4_exp/config.py](python/freetoken/models/qwen4_exp/config.py)
- [tests/README.md](tests/README.md)
- [tests/mm/test_processor.py](tests/mm/test_processor.py)
- [tests/models/qwen4_exp/common.py](tests/models/qwen4_exp/common.py)
- [tests/models/qwen4_exp/test_config.py](tests/models/qwen4_exp/test_config.py)
- [tests/models/qwen4_exp/test_weight.py](tests/models/qwen4_exp/test_weight.py)
- [tests/models/qwen4_exp/test_weight_ckpt.py](tests/models/qwen4_exp/test_weight_ckpt.py)
- [tests/models/test_glm5_next_config.py](tests/models/test_glm5_next_config.py)
- [tests/tokenizer/test_mm_tokenize.py](tests/tokenizer/test_mm_tokenize.py)

</details>



FreeToken utilizes a comprehensive test suite based on `pytest` to ensure functional correctness across its distributed components, inference engine, and specialized CUDA kernels. The suite covers unit tests for individual modules, integration tests for the ZMQ-based server architecture, end-to-end (e2e) benchmarks for model performance and accuracy, and multimodal/model configuration tests.

This page details the structure of the test suite, how to run tests (including GPU and weights requirements), key e2e benchmark tests, multimodal processor and model config tests, alongside guidelines for writing new tests.

---

## Test Suite Structure

The `tests/` directory mirrors the `freetoken` Python package's modular structure, grouping tests by subsystem to ensure close proximity of tests to the code they protect. There are no separate per-model directories; model-specific tests reside within the subsystem directories they primarily exercise.

| Directory           | Subsystem Tested                                           | Example Components / Features Tested                                                  |
|---------------------|-----------------------------------------------------------|-------------------------------------------------------------------------------------|
| `tests/server/`     | API server protocols and adapters                          | OpenAI and Anthropic API compatibility, streaming, request parsing [tests/server/test_openai_api.py:7-40]() |
| `tests/scheduler/`  | Scheduler, request lifecycle, chunked prefill, Abort logic| Abort/inflight prefill correctness, hybrid cache manager logic [tests/scheduler/test_abort_inflight_prefill.py:1-170](), [tests/scheduler/test_hybrid_cache_manager.py:1-155]() |
| `tests/kvcache/`    | KV cache memory pools and rebuild                          | Pool resize and identity preservation, multi-slab pools, dtype stability [tests/kvcache/test_kv_cache_rebuild.py:1-180]() |
| `tests/moe/`        | Mixture-of-Experts numerical alignment, CPU executor     | CpuMoeExecutor correctness, GPU vs CPU results, cuda graph replay [tests/moe/test_cpu_moe.py:1-194]() |
| `tests/engine/`     | Engine configuration and resource planning                 | Cache budget arithmetic, config reconciliation [tests/engine/test_cache_budget.py:1-182]() |
| `tests/models/`     | Model-specific config parses and weight loading            | GLM-5.3-Flash config, Qwen4Exp config, weight parsing [tests/models/test_glm5_next_config.py:1-189](), [tests/models/qwen4_exp/test_config.py:1-187]() |
| `tests/tokenizer/`  | Tokenization, multimodal image token expansions            | TokenizeManager, MMProcessor integration, mRoPE positions [tests/tokenizer/test_mm_tokenize.py:1-216]() |
| `tests/mm/`         | Multimodal processors, placeholder expansion, and registry | Processor correctness without checkpoints, Qwen VL processor [tests/mm/test_processor.py:1-166]() |
| `tests/e2e/`        | End-to-end server and benchmark tests                      | Real server generation protocol tests, runtime cache rebuild [tests/e2e/test_aime.py:1-110]() |

### Key Marker Usage in Tests

- `@pytest.mark.needs_weights` — Marks tests needing a real local model checkpoint set via environment variables (e.g., `FREETOKEN_GEMMA4_MODEL` or `FREETOKEN_QWEN36_MODEL`) to run.
- `@pytest.mark.slow` — Lengthy tests (tens of seconds) for big kernel sweeps or large checkpoint reads; can be skipped with `-m "not slow"`.

---

## Running Tests

### Prerequisites

- **Pytest** installed (see `pyproject.toml` extra `dev` dependencies).
- **GPU Setup:** Tests requiring CUDA will skip if no compatible GPU is present.
- **Model Weights:** Tests marked with `needs_weights` require real checkpoints locally available and environment variables pointing to them. For example:

```bash
export FREETOKEN_GEMMA4_MODEL=/path/to/gemma4_ckpt
export FREETOKEN_QWEN36_MODEL=/path/to/qwen3.6_ckpt
# etc.
```

### Common Commands

Run all tests:

```bash
pytest tests/
```

Run without slow tests:

```bash
pytest tests/ -m "not slow"
```

Run a specific subsystem:

```bash
pytest tests/kvcache/
pytest tests/moe/
```

### GPU Dependent Tests

Tests involving CUDA memory or GPU kernels automatically skip if GPU is unavailable, e.g.,

```bash
pytest tests/moe/test_cpu_moe.py
```

will run CPU and GPU tests if possible, skipping GPU-dependent ones gracefully otherwise.

---

## End-to-End Benchmarks and Real-Server Tests

The `tests/e2e/` directory hosts production-quality server simulation tests that reproduce OpenAI-compatible and Anthropic-compatible API calls. These tests:

- Use real local checkpoints specified by `FREETOKEN_TEST_MODEL`.
- Support different problem series via `FREETOKEN_AIME_SERIES`.
- Run sampling, greedy, and offload MoE backend modes.
- Require GPU with sufficient free memory or fallback to CPU if configured.

These tests provide strong regression coverage on runtime cache rebuild logic, generation correctness, and MoE backend interplay.

---

## Multimodal and Model Config Tests

### Multimodal Tokenization and Expansion Tests

`tests/tokenizer/test_mm_tokenize.py` exercises FreeToken’s MMProcessor and TokenizeManager to validate:

- Image token expansion producing correct token counts and grid shapes.
- mRoPE position tensors and radix cache pad tokens.
- Model-specific image token wrapping (e.g., Gemma-4 wraps image tokens with BOI/EOI).
- Image max token budget clamping respecting `MultimodalConfig`.
- Consistency of hashing for identical images.
- Counting prompt tokens accounting for multimodal expansions.

Tests skip unless valid multimodal checkpoints are configured (via environment variables like `FREETOKEN_QWEN36_MODEL`) [tests/tokenizer/test_mm_tokenize.py:1-216]()

### MMProcessor and Registry Tests

The `tests/mm/test_processor.py` file verifies placeholder expansions and synthetic multimodal processor implementations:

- Custom implementations of `MMProcessor` simulating fixed-sized image embeddings.
- Placeholder and prompt token replacement logic.
- Tests for image positions used for mRoPE embeddings.
- Qwen VL processor construction, position computations, and dummy tensor generation.
- Passing image budget and processor kwargs down to vision encoder pipelines.

These synthetic tests run without weights but validate key multimodal processor contracts [tests/mm/test_processor.py:1-166]().

### Model Config Parsing Tests

Model-specific config tests, such as in:

- `tests/models/test_glm5_next_config.py` — Verify GLM-5.3-Flash attention groups, layer types, MoE parameters, and quant config parsing.
- `tests/models/qwen4_exp/test_config.py` — Validate qwen4_exp configs including attention splits, rotary embedding parameters, PLE slot states, and quantization schemes.

They often run against trimmed real checkpoint config JSON via `RawConfigShim` and source code parsers, ensuring the engine config matches the expected architecture and hardware features [tests/models/test_glm5_next_config.py:1-189](), [tests/models/qwen4_exp/test_config.py:1-187]().

---

## Guidelines for Writing New Tests

1. **Locate Tests Next to Code:** Add new tests next to the subsystem they cover. For example, add model config tests in `tests/models/`, tokenizer behavior tests in `tests/tokenizer/`.

2. **Mark Slow or Weighted Tests Properly:**
   - Use `@pytest.mark.slow` for expensive tests.
   - Use `@pytest.mark.needs_weights` for tests requiring actual model checkpoints, gated via environment variables.

3. **GPU Checks Are Automatic:**
   - GPU-using tests should skip automatically if no CUDA device is detected.
   - Allocate pinned CUDA memory via `alloc_pinned_tensor` for CPU MoE executor tests [tests/moe/test_cpu_moe.py:24-30]().

4. **Use Parametrization for Coverage:**
   - Parameterize tests over batch sizes, quantization formats, or model variants to catch regressions in different code paths [tests/moe/test_cpu_moe.py:40-40](), [tests/moe/test_cpu_moe.py:114-114]().

5. **Mock Server Environment Where Appropriate:**
   - For server logic tests, leverage `FakeState` and `TokenizeMsg` mocks to avoid network and ZMQ dependencies [tests/server/test_openai_api.py:25-51]().

6. **Validate Cache & State After Changes:**
   - After manipulations to cache or scheduler state, call integrity checks, e.g., `cm.check_integrity()` to catch consistency errors early [tests/scheduler/test_abort_inflight_prefill.py:126-126]().

---

## Code Entity Associations for Multimodal and Model Tests

### Multimodal Processing Test Context

```mermaid
graph TD
    subgraph "Multimodal Tokenization (tests/tokenizer/test_mm_tokenize.py)"
        TM[TokenizeManager]
        MMP[get_mm_processor(model_path)]
        TM --> MMP
        image_data["Image (PNG bytes)"] --> TM
        TM -- "Outputs" --> tokenized["TokenizeMsg with input_ids, mm_items, mrope_positions"]
    end

    subgraph "Multimodal Processor (freetoken.mm.processor)"
        MMProc[MMProcessor Base Class]
        QwenVL[QwenVLMMProcessor]
        Gemma4[Gemma4MMProcessor]
        GLM53[Glm5NextMMProcessor]
        MMP -- "Returns instance of" --> MMProc
        MMProc -.-> QwenVL
        MMProc -.-> Gemma4
        MMProc -.-> GLM53
    end
```
* TokenizeManager relies on MMProcessor subclasses for image embedding expansion during tokenization [tests/tokenizer/test_mm_tokenize.py:10-80](), [tests/mm/test_processor.py:1-166]().

---

### Model Config Parsing Test Context

```mermaid
graph LR
    subgraph "Model Config Parsing Tests"
        test_glm5[test_glm5_next_config.py]
        test_qwen4[test_qwen4_exp/test_config.py]
    end

    subgraph "Config Classes and Parsers (freetoken.models)"
        glm5_config[parse_config in glm5_next/config.py]
        qwen4_config[parse_config in qwen4_exp/config.py]
    end

    test_glm5 --> glm5_config
    test_qwen4 --> qwen4_config
```

* These tests instantiate and verify the correctness of `ModelConfig` generated by model config parsers like `parse_config` for GLM-5.3-Flash and Qwen4Exp models, using trimmed real checkpoint config data for fidelity [tests/models/test_glm5_next_config.py:1-189](), [tests/models/qwen4_exp/test_config.py:1-187]().

---

### Summary Table: Core Test Types and Examples

| Test Type                  | Examples & Location                         | Purpose / Coverage                         |
|----------------------------|--------------------------------------------|--------------------------------------------|
| Server API Logic           | `tests/server/test_openai_api.py`          | Protocol compliance, mock frontend state   |
| Scheduler Lifecycle        | `tests/scheduler/test_abort_inflight_prefill.py` | Pre-/post-abort correctness, cache states|
| KV Cache Pools             | `tests/kvcache/test_kv_cache_rebuild.py`   | VRAM pool resize, CUDA buffer management   |
| MoE CPU/GPU Numerical      | `tests/moe/test_cpu_moe.py`                  | Numerical parity, cuda graph replay        |
| Engine Cache Budget        | `tests/engine/test_cache_budget.py`         | Budget arithmetic, hardware limits         |
| Multimodal Processing      | `tests/tokenizer/test_mm_tokenize.py`       | Image token expansion, hashing, mRoPE      |
| Multimodal Processor Logic | `tests/mm/test_processor.py`                  | Placeholder expansion, position generation |
| Model Config Parsing       | `tests/models/test_glm5_next_config.py`     | Layer group assertions, quant schemes      |
| Model Config Parsing       | `tests/models/qwen4_exp/test_config.py`     | Attention groups, PLE, rotary embeddings   |

---

# Summary

The FreeToken test suite employs precise, subsystem-aligned tests combined with realistic end-to-end scenarios for robust verification. Tests incorporate GPU fallback and model weight gating to balance runtime speed and depth of coverage.

Writing tests adjacent to implementation, marking tests clearly by expense and dependencies, and exercising model-specific and multimodal contracts ensures ongoing correctness for this complex, performance-sensitive LLM inference runtime.

---

# Sources

- [tests/README.md:1-101]()
- [tests/tokenizer/test_mm_tokenize.py:1-216]()
- [tests/mm/test_processor.py:1-166]()
- [tests/models/test_glm5_next_config.py:1-189]()
- [tests/models/qwen4_exp/test_config.py:1-187]()
- [tests/server/test_openai_api.py:7-40]()
- [tests/scheduler/test_abort_inflight_prefill.py:1-170]()
- [tests/scheduler/test_hybrid_cache_manager.py:1-155]()
- [tests/kvcache/test_kv_cache_rebuild.py:1-180]()
- [tests/moe/test_cpu_moe.py:1-194]()
- [tests/engine/test_cache_budget.py:1-182]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_decode_moe.py](benchmarks/bench_decode_moe.py)
- [benchmarks/bench_load_weight_generic.py](benchmarks/bench_load_weight_generic.py)
- [benchmarks/bench_offload_cache_copy.py](benchmarks/bench_offload_cache_copy.py)
- [python/freetoken/checkpoint/__main__.py](python/freetoken/checkpoint/__main__.py)
- [python/freetoken/daemon/app.py](python/freetoken/daemon/app.py)
- [python/freetoken/daemon/serve_manager.py](python/freetoken/daemon/serve_manager.py)
- [python/freetoken/gpu_select.py](python/freetoken/gpu_select.py)
- [python/freetoken/kernel/fla/utils.py](python/freetoken/kernel/fla/utils.py)
- [python/freetoken/kernel/triton/e4m3_compat.py](python/freetoken/kernel/triton/e4m3_compat.py)
- [python/freetoken/moe/benchbw.py](python/freetoken/moe/benchbw.py)

</details>



FreeToken includes a suite of benchmarking tools designed to profile system capabilities, measure expert offloading overhead, and calibrate the hybrid MoE execution engine. These benchmarks are critical for determining the optimal balance between GPU and CPU execution for large Mixture-of-Experts (MoE) models like DeepSeek-V4 and Qwen3.8-Flash-Next.

## Overview of Benchmark Tools

The `benchmarks/` directory contains specialized scripts for isolation testing of the engine's subsystems:

| Tool | Purpose | Key Metric |
|---|---|---|
| `ft bench bw` | Measures PCIe vs. Host-RAM bandwidth | MB/s per dtype |
| `bench_decode_moe.py` | End-to-end MoE decode throughput via API | Tokens/sec |
| `bench_load_weight_generic.py` | Expert bank loading performance | GB/s (O_DIRECT vs. Standard) |
| `bench_offload_cache_copy.py` | Synthetic D2H/H2D copy and gather cost | Latency (ms) per layer |

**Sources:** [benchmarks/bench_decode_moe.py:1-18](), [benchmarks/bench_load_weight_generic.py:1-18](), [benchmarks/bench_offload_cache_copy.py:1-9]()

---

## End-to-End Decode Throughput (`bench_decode_moe.py`)

This benchmark measures the full serving path by spawning an `ft serve` instance and sending requests over the OpenAI-compatible `/v1/chat/completions` endpoint [benchmarks/bench_decode_moe.py:3-6]().

### Implementation Details
- **Metrics:** It calculates `decode_tok_s` by anchoring the time between the first and last SSE event [benchmarks/bench_decode_moe.py:8-14]().
- **Workload:** Uses AIME-25 problems to provide representative expert routing for reasoning models [benchmarks/bench_decode_moe.py:20-24]().
- **Sampling:** Automatically resolves sampling parameters from the model's `generation_config.json` to ensure the routing workload is realistic [benchmarks/bench_decode_moe.py:26-34]().

### Decode Benchmarking Data Flow
```mermaid
graph TD
    subgraph "Benchmark Script"
        A["bench_decode_moe.py"] --> B["Spawn 'ft serve' Process"]
        B --> C["HTTP POST /v1/chat/completions"]
    end

    subgraph "Server Process"
        C --> D["Engine.step()"]
        D --> E["Scheduler / MoE Backend"]
        E --> F["SSE Stream Events"]
    end

    subgraph "Analysis"
        F --> G["Timestamp SSE Events"]
        G --> H["Calculate Tokens/Sec"]
    end
```
**Sources:** [benchmarks/bench_decode_moe.py:1-42](), [benchmarks/bench_decode_moe.py:143-157]()

---

## Expert Bank Load Benchmarks (`bench_load_weight_generic.py`)

This tool measures the dominant startup cost of MoE models: loading offloaded expert weights into pinned host RAM [benchmarks/bench_load_weight_generic.py:3-6]().

### Loading Strategies Compared
1.  **Baseline:** Serial loader using standard `mmap` or scattered reads [benchmarks/bench_load_weight_generic.py:6]().
2.  **Parallel:** Chunked multi-threaded `O_DIRECT` reads of the original checkpoint [benchmarks/bench_load_weight_generic.py:7-8]().
3.  **FTW:** Loading from the unified FreeToken Weight format, which uses optimized disk layouts for parallel I/O [benchmarks/bench_load_weight_generic.py:9-11]().

To ensure accuracy, the benchmark can evict the Linux page cache using `posix_fadvise(POSIX_FADV_DONTNEED)` before each run to measure raw disk performance [benchmarks/bench_load_weight_generic.py:152-166]().

**Sources:** [benchmarks/bench_load_weight_generic.py:1-29](), [benchmarks/bench_load_weight_generic.py:152-166]()

---

## Offload Cache Copy Benchmarking (`bench_offload_cache_copy.py`)

This script profiles the `OffloadMoeCache` to measure the overhead of managing expert slots and performing GPU-to-CPU/CPU-to-GPU copies [benchmarks/bench_offload_cache_copy.py:1-6]().

### Key Measurements
-   **`ensure_experts`:** Measures the time to calculate LRU slot remapping and identify which experts must be fetched from host RAM [benchmarks/bench_offload_cache_copy.py:167-170]().
-   **`copy_missing`:** Measures the execution time of the `fast_index_copy_jit` kernels, which gather expert weights from the pinned `ExpertBank` into the `OffloadMoeCache` on the GPU [benchmarks/bench_offload_cache_copy.py:3-5]().
-   **Variable Scaling:** Sweeps across batch sizes (1, 4, 16, 32) and miss rates (0% to 100%) to simulate different traffic and cache pressure scenarios [benchmarks/bench_offload_cache_copy.py:95-96]().

### Cache Copy Implementation Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        OMC["OffloadMoeCache"]
        EE["ensure_experts()"]
        CM["copy_missing()"]
        JIT["fast_index_copy_jit"]
    end

    subgraph "Physical Action"
        EE -- "LRU Logic" --> SlotMap["Slot Indexing"]
        CM -- "Triggers" --> JIT
        JIT -- "PCIe H2D" --> GPU_VRAM["GPU Expert Cache"]
    end

    OMC --> EE
    OMC --> CM
```
**Sources:** [benchmarks/bench_offload_cache_copy.py:1-9](), [benchmarks/bench_offload_cache_copy.py:100-119](), [benchmarks/bench_offload_cache_copy.py:167-171]()

---

## Bandwidth Profiling (`ft bench bw`)

The `ft bench bw` command (implemented via the `CpuMoeExecutor` infrastructure) is the primary calibration tool for the `hybrid` MoE backend. It measures host RAM vs PCIe bandwidth to determine the optimal offload-family MoE backend for a given model on the current machine [python/freetoken/moe/benchbw.py:1-3]().

### Implementation and Logic

The benchmark performs two layers of measurement:
1.  **Ceilings (hardware-only, model-agnostic):** Measures a STREAM-style CPU DRAM read and a linear pinned-to-device copy to establish quick upper bounds [python/freetoken/moe/benchbw.py:6-7]().
2.  **Real kernels per selected workload + expert dtype:** Measures the actual CPU MoE GEMV (what `CpuMoeExecutor` computes on the CPU) and the actual PCIe gather (`OffloadMoeCache.copy_missing` / `fast_index_copy`, what offload streams over PCIe on a decode miss) [python/freetoken/moe/benchbw.py:8-11]().

When both CPU MoE and PCIe gather are measured, they are also measured *overlapped* (running concurrently, contending for host DRAM). The achieved bandwidths from this overlapped measurement set the hybrid backend's per-step fetch split (`load_hybrid_fetch_fraction`) [python/freetoken/moe/benchbw.py:11-14]().

The rule for recommending `hybrid` vs. `offload` is based on a threshold (default 2x). If the CPU MoE kernel bandwidth exceeds `threshold` times the PCIe gather bandwidth, `hybrid` is recommended; otherwise, `offload` is recommended [python/freetoken/moe/benchbw.py:16-18](). Formats without a CPU MoE weight path (e.g., block-fp8) always resolve to `offload` [python/freetoken/moe/benchbw.py:18-19]().

The benchmark supports per-dtype tuning (`--dtype`) and per-model detail (`--model`) [python/freetoken/moe/benchbw.py:22-26](). Results are written to a JSON file per GPU (e.g., `$XDG_CACHE_HOME/freetoken/benchbw/<gpu-uuid>.json`) to ensure reproducibility and support multi-GPU setups [python/freetoken/moe/benchbw.py:26-28]().

The `_forced_isa` context manager [python/freetoken/moe/benchbw.py:82-98]() allows forcing specific CPU MoE ISA tiers (e.g., "scalar", "avx2", "avx512", "avx512bf16") for executors constructed within its block.

### `ft bench bw` Workflow
```mermaid
graph TD
    A[Start `ft bench bw`] --> B{GPU Selected?};
    B -- Yes --> C[Assign GPU: `assign_gpu`];
    B -- No --> D[Default GPU Selection];
    C --> E[Bind GPU: `bind_assigned_gpu`];
    D --> E;
    E --> F[Measure Hardware Ceilings];
    F --> G[Iterate Workloads and Formats];
    G --> H{Is CPU MoE Format?};
    H -- Yes --> I[Measure CPU MoE Kernel Bandwidth];
    H -- No --> J[Skip CPU MoE Measurement];
    I --> K[Measure PCIe Gather Bandwidth];
    J --> K;
    K --> L{Both CPU and PCIe Measured?};
    L -- Yes --> M[Measure Overlapped Bandwidth];
    M --> N[Calculate Hybrid Fetch Fraction];
    L -- No --> N;
    N --> O[Compare CPU vs PCIe Bandwidth];
    O --> P{CPU > Threshold * PCIe?};
    P -- Yes --> Q[Recommend `hybrid`];
    P -- No --> R[Recommend `offload`];
    Q --> S[Store Results to JSON];
    R --> S;
    S --> T[End Benchmark];

    subgraph "Key Functions"
        C -- `freetoken.gpu_select.assign_gpu` --> C;
        E -- `freetoken.gpu_select.bind_assigned_gpu` --> E;
        I -- `freetoken.moe.cpu_executor` --> I;
        K -- `freetoken.moe.offload_cache.copy_missing` --> K;
    end
```
**Sources:** [python/freetoken/moe/benchbw.py:1-149](), [python/freetoken/moe/benchbw.py:82-98](), [python/freetoken/gpu_select.py:53-68]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/desktop-console.png](assets/desktop-console.png)
- [docs/ftw-hotfix.md](docs/ftw-hotfix.md)
- [docs/models.md](docs/models.md)
- [docs/quickstart.md](docs/quickstart.md)
- [python/freetoken/checkpoint/ftw.py](python/freetoken/checkpoint/ftw.py)
- [python/freetoken/mm/processor.py](python/freetoken/mm/processor.py)
- [python/freetoken/mm/processors/glm5_next.py](python/freetoken/mm/processors/glm5_next.py)
- [python/freetoken/models/deepseek_v4/moe.py](python/freetoken/models/deepseek_v4/moe.py)
- [python/freetoken/models/glm5_next/__init__.py](python/freetoken/models/glm5_next/__init__.py)
- [python/freetoken/models/glm5_next/config.py](python/freetoken/models/glm5_next/config.py)
- [python/freetoken/models/glm5_next/mlp.py](python/freetoken/models/glm5_next/mlp.py)
- [python/freetoken/models/glm5_next/model.py](python/freetoken/models/glm5_next/model.py)
- [python/freetoken/models/glm5_next/vision.py](python/freetoken/models/glm5_next/vision.py)
- [python/freetoken/models/glm5_next/weight.py](python/freetoken/models/glm5_next/weight.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/moe/expert_banks.py](python/freetoken/moe/expert_banks.py)
- [python/freetoken/moe/host_banks.py](python/freetoken/moe/host_banks.py)
- [scripts/ftw_hotfix.py](scripts/ftw_hotfix.py)
- [tests/models/test_glm5_next_config.py](tests/models/test_glm5_next_config.py)
- [tests/moe/test_offload.py](tests/moe/test_offload.py)

</details>



This glossary provides technical definitions and codebase pointers for terms, abbreviations, and architectural concepts specific to the **FreeToken** engine, including the latest Qwen3.8-Flash-Next (qwen4_exp) architecture.

---

## System Architecture Overview

The following diagram maps high-level system concepts to their primary implementing entities in the codebase.

### Natural Language Space to Code Entity Space: Core Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["API Request"]
        B["Engine Startup"]
        C["Weight Loading"]
        D["Token Generation"]
    end

    subgraph "Code Entity Space"
        A -->|"api_server.py"| E["FrontendManager"]
        B -->|"engine.py"| F["Engine"]
        C -->|"ftw.py"| G["FTWReader"]
        G -->|"expert_banks.py"| H["ExpertBanks"]
        D -->|"scheduler.py"| I["Scheduler"]
        I -->|"generation.py"| J["GenEvent"]
    end

    E -.->|"ZMQ Message"| I
    F -->|"owns"| I
    F -->|"init"| G
```
Sources: [python/freetoken/server/api_server.py:132-170](), [python/freetoken/engine/engine.py:15-18](), [python/freetoken/checkpoint/ftw.py:1-31](), [python/freetoken/moe/expert_banks.py:35-53]()

---

## Definitions

### A
*   **Admission Control**: The mechanism in `api_server.py` that limits the number of concurrent active requests via `--max-running-requests`. It prevents KV cache exhaustion and OOMs.
    *   *Implementation*: [python/freetoken/server/accounting.py:40-41](), [python/freetoken/server/api_server.py:180-185]()
*   **Attention Backend**: Pluggable implementations for computing MHA/MLA/QSA attention. Examples include `fa` (FlashAttention), `fi` (FlashInfer), and `qsa_sparse`.
    *   *Selection Logic*: [python/freetoken/engine/engine.py:117-151]()

### B
*   **Bandwidth-Adaptive Policy ($q^\star$)**: An execution strategy that dynamically decides whether to fetch MoE experts from host RAM over PCIe or compute them on the CPU based on measured hardware bandwidth. This policy is a core feature of FreeToken's edge-native runtime.
    *   *Profiling*: Calibrated via `ft bench bw`. [README.md:20-20](), [python/freetoken/moe/offload_cache.py:136-137]()
*   **BSA (Block-Sparse Attention)**: A type of sparse attention used in models like MiniMax-M3, which processes attention in blocks rather than individual tokens.
    *   *Model Example*: MiniMax-M3 uses BSA. [python/freetoken/models/register.py:134-137]()

### C
*   **Chunked Prefill**: Dividing long input prompts into smaller "chunks" (default 8192 tokens) to prevent long GPU stalls and allow interleaving with decode steps of other requests.
    *   *Configuration*: `--max-prefill-length`. [python/freetoken/engine/engine.py:73-79]()
*   **CUDA Graph**: Pre-recorded sequences of CUDA kernels that reduce CPU-side overhead during the decode phase.
    *   *Control*: `GraphRunner` manages capture and replay. [python/freetoken/engine/graph.py:1-22]()

### D
*   **Decode Phase**: The autoregressive generation phase where the model produces one token at a time.
*   **DSA (DeepSeek-V4 Sparse Attention)**: A sparse attention mechanism used in DeepSeek-V4-Flash and GLM-5.3-Flash models. It often involves an indexer and kpool for efficient key-value retrieval.
    *   *Model Example*: GLM-5.3-Flash uses 11 DSA layers. [tests/models/test_glm5_next_config.py:22-23]()
*   **DSV4 (DeepSeek-V4)**: A frontier MoE model family supported with specific optimizations like MLA (Multi-Head Latent Attention) and sparse MoE kernels.
    *   *Parser*: [python/freetoken/server/generation.py:38-42]()

### E
*   **EncoderSpec**: A dataclass used in `ModelSpec` to define the properties of a multimodal encoder (e.g., vision, audio). It specifies the kind of encoder, the configuration key in the checkpoint, and the modalities it handles.
    *   *Definition*: [python/freetoken/models/register.py:12-15]()
*   **Expert Bank**: A host-RAM resident collection of MoE expert weights, often pinned for fast PCIe transfers.
    *   *Loading*: Managed by `ExpertBanks` class and `build_expert_banks`. [python/freetoken/moe/expert_banks.py:35-53](), [python/freetoken/moe/host_banks.py:74-82]()

### F
*   **FrontendManager**: The FastAPI-based state machine that coordinates protocol adapters (OpenAI/Anthropic) and communicates with the engine via ZMQ.
    *   *Definition*: [python/freetoken/server/api_server.py:132-170]()
*   **FTW (FreeToken Weight)**: A custom, self-contained fast-load checkpoint format that supports `O_DIRECT` for high-speed loading from NVMe. It aligns tensors to 4096-byte boundaries for efficient direct I/O.
    *   *Specification*: [python/freetoken/checkpoint/ftw.py:1-31]()

### G
*   **GDN (Gated Delta Network)**: A linear-attention mechanism used in hybrid models like Qwen3.8-Flash-Next and Muse-Glimmer for efficient long-context processing. Its state geometry is similar to KDA.
    *   *Usage*: 36 layers in Qwen4_exp. [python/freetoken/attention/qsa_sparse.py:5-7]()
*   **GenEvent**: A protocol-neutral semantic event (e.g., `ContentDelta`, `ToolCallStart`) produced by the generation core.
    *   *Definition*: [python/freetoken/server/generation.py:65-116]()
*   **`grid_thw`**: A tuple `(T, H, W)` representing the temporal, height, and width dimensions of an image grid after processing by a multimodal encoder. This is used for M-RoPE position generation.
    *   *Usage*: Used in multimodal processors like `QwenVLMMProcessor`. [python/freetoken/mm/processor.py:100-101]()

### H
*   **HC (Hyper-Connection)**: A 4-stream residual architecture used in Qwen3.8-Flash-Next (`qwen4_exp`). It uses gated mixtures and injections to combine streams.
    *   *Kernels*: `hc_gate_mix`, `hc_combine`, `hc_silu`. [python/freetoken/kernel/triton/hc.py:4-7](), [python/freetoken/kernel/triton/hc.py:174-196]()
*   **HostResidency**: A concept related to where expert weights reside. It refers to experts being loaded into pinned host RAM, ready for transfer to the GPU or computation on the CPU.
    *   *Usage*: `build_expert_banks` uses `HostResidency` values. [python/freetoken/moe/expert_banks.py:42-42]()

### K
*   **KDA (Kernelized Dynamic Attention)**: A linear attention mechanism used in GLM-5.3-Flash. It features fused input projections and a merged depthwise convolution.
    *   *Model Example*: GLM-5.3-Flash uses 34 KDA layers. [tests/models/test_glm5_next_config.py:22-23]()
    *   *Weight Loading*: KDA `in_proj` fuses six input projections. [python/freetoken/models/glm5_next/weight.py:95-96]()
*   **KV Cache**: Paged memory storage for Key and Value tensors. FreeToken supports `radix` caching for prefix reuse and specialized pools like `QSAPool`.
    *   *Stats*: [python/freetoken/server/stats.py:33-34](), [python/freetoken/server/stats.py:138-142]()

### M
*   **mHC (Multi-Head Hyper-Connection)**: A variant of Hyper-Connection used in GLM-5.3-Flash, referring to its residual streams.
    *   *Configuration*: `mhc` flag in GLM-5.3-Flash config. [tests/models/test_glm5_next_config.py:77-77]()
*   **ModelSpec**: A dataclass that registers model architectures with FreeToken. It defines the module and class names, weight iteration methods, checkpoint root mappings, and multimodal processor details.
    *   *Definition*: [python/freetoken/models/register.py:18-34]()
*   **MoE Strategies**: Different execution strategies for Mixture-of-Experts layers:
    *   **`fused`**: Experts resident on GPU (requires sufficient VRAM).
    *   **`offload`**: Experts live in host RAM, with an LRU cache of expert slots on GPU; misses stream over PCIe.
    *   **`cpu`**: Misses are computed on the CPU instead of fetched.
    *   **`hybrid`**: Per step, fetches some misses over PCIe and computes the rest on CPU, overlapped. This strategy uses the $q^\star$ policy.
    *   **`auto`**: Automatically selects the best strategy based on model type and `ft bench bw` profiles.
    *   *Configuration*: `ft serve --moe-strategy {auto,fused,offload,cpu,hybrid}`. [docs/models.md:39-49]()
*   **M-RoPE (Multimodal Rotary Position Embedding)**: A mechanism for generating positional embeddings for multimodal inputs, often used in conjunction with `grid_thw` for vision inputs.
    *   *Usage*: Used in `QwenVLMMProcessor` for position generation. [python/freetoken/mm/processors/qwen_vl.py:95]()
*   **MXFP8**: A quantization format for 8-bit floating point numbers, often used for dense layers or shared experts in hybrid MoE models.
    *   *Model Example*: MiniMax-M3 uses MXFP8 for dense layers. [python/freetoken/models/register.py:134-137]()

### N
*   **NoPE (No Positional Embedding)**: An attention mechanism where the main attention layers do not carry rotary dimensions, relying on other parts of the model (e.g., indexer geometry) for positional information.
    *   *Model Example*: GLM-5.3-Flash uses NoPE. [tests/models/test_glm5_next_config.py:46-50]()
*   **NVFP4**: A 4-bit floating point quantization format, specifically optimized for NVIDIA hardware, commonly used for MoE experts due to its efficiency.
    *   *Model Example*: GLM-5.3-Flash uses NVFP4 for routed experts. [python/freetoken/models/glm5_next/weight.py:60-61]()

### P
*   **PLE (Per-Layer Embedding)**: An n-gram embedding table used in Qwen3.8-Flash-Next to improve small-model performance. This table can be quite large (e.g., 47.7 GiB).
    *   *Implementation*: [python/freetoken/kernel/triton/ple.py:1-10]()
    *   *Disk Storage*: Qwen3.8-Flash-Next keeps the PLE table pinned in host RAM. [docs/models.md:62-62]()
*   **`pin-after-fill`**: A strategy for managing host memory where buffers are filled with data first and then pinned to prevent them from being swapped out, ensuring faster access for GPU transfers.
    *   *Implementation*: `PinPipeline` in `freetoken.moe.host_banks`. [python/freetoken/moe/host_banks.py:100-101]()
*   **Prefill Phase**: The initial phase where the model processes the input prompt and populates the KV cache.

### Q
*   **QSA (Quick-Sparse Attention)**: A compressed-block sparse attention mechanism. It uses a compressed index-key slab and a pending ring buffer.
    *   *Implementation*: `QSASparseAttnBackend`. [python/freetoken/attention/qsa_sparse.py:1-30]()

### R
*   **Radix Cache**: A type of KV cache that stores common prefixes of sequences, allowing for efficient reuse and reduced recomputation for requests sharing initial tokens.
    *   *Usage*: Mentioned as a KV cache pool type. [python/freetoken/engine/engine.py:104-114]()
*   **RequestRing**: An in-memory bounded buffer of recent API requests used for telemetry and the `/v1/requests` endpoint.
    *   *Implementation*: [python/freetoken/server/request_ring.py:29-54]()

### S
*   **Scheduler**: The core logic that determines which requests to process in the next step, managing transitions between prefill and decode.
*   **StatsTracker**: A sliding-window metrics collector for system throughput (TPS), VRAM usage, and request latencies.
    *   *Implementation*: [python/freetoken/server/stats.py:13-84]()
*   **SWA (Sliding Window Attention)**: An attention mechanism that restricts attention to a fixed-size window of preceding tokens, improving efficiency for long sequences.
    *   *Model Example*: Muse-Glimmer uses SWA. [python/freetoken/models/register.py:290-293]()

---

## Memory & Inference Flow

### Natural Language Space to Code Entity Space: Memory Pools
```mermaid
graph LR
    subgraph "Memory Concepts"
        M1["GPU VRAM"]
        M2["Host RAM"]
    end

    subgraph "Code Implementation"
        M1 -->|"Engine._startup_kv_budget"| P1["KV Cache Pool"]
        M1 -->|"OffloadMoeCache"| P2["Expert GPU Cache"]
        M2 -->|"HostBank"| P3["Pinned Host Memory"]
    end

    subgraph "Usage Stats"
        P1 -->|"StatsTracker"| S1["kv_used_pages"]
        P2 -->|"StatsTracker"| S2["vram_bytes"]
    end
```
Sources: [python/freetoken/engine/engine.py:66-70](), [python/freetoken/moe/offload_cache.py:107-137](), [python/freetoken/moe/host_banks.py:74-82]()

### Quantization Reference Table

| Format | Description | Target Layers | Hardware Support |
| :--- | :--- | :--- | :--- |
| **FP8 (e4m3)** | 8-bit per-tensor scale | Dense projections (QKV, MLP) | SM 89+ (RTX 40/50) |
| **NVFP4** | 4-bit NVIDIA Microscaling | MoE Experts | SM 100+ (Blackwell) |
| **DS_FP4** | DeepSeek-V4 FP4 | DSV4 Experts | SM 90+ |
| **BF16** | 16-bit Brain Float | Activations, Model Norms | Most Modern GPUs |

Sources: [python/freetoken/moe/offload_cache.py:51-78](), [python/freetoken/moe/expert_banks.py:97-106](), [python/freetoken/engine/engine.py:104-114]()

### Qwen3.8-Flash-Next (qwen4_exp) Specific Terms

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **index_ratio** | `QSASparseAttnBackend.ratio` | Compression factor for the QSA index slab (tokens per block). |
| **ring_capacity** | `QSASparseAttnBackend.ring_capacity` | Size of the per-request pending ring for open QSA groups. |
| **hc_count** | `hc_gate_mix` parameter | Number of parallel streams in the Hyper-Connection block. |
| **PLE** | `ple_lookup` kernel | Per-Layer Embedding table used to augment token representations. |

Sources: [python/freetoken/attention/qsa_sparse.py:113-114](), [python/freetoken/kernel/triton/hc.py:174-177](), [python/freetoken/kernel/triton/ple.py:1-10]()