<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 1 Overview · fetched 2026-11-28 -->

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

