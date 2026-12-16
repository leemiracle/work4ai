<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · page 1 Home · fetched 2026-11-22 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



**Purpose and Scope**: This page introduces TensorRT-Edge-LLM, a high-performance C++ inference runtime for deploying Large Language Models (LLMs), Vision-Language Models (VLMs), audio, speech, and action models on NVIDIA edge platforms like Jetson, DRIVE, and DGX Spark [README.md:28-31](). It provides an architectural overview of the system and guides users to relevant documentation sections based on their needs.

For step-by-step instructions on building and running your first inference, see [Getting Started](#2). For detailed architectural documentation, see [Architecture](#4). For advanced features like speculative decoding and multimodal support, see [Advanced Features](#7).

Sources: [README.md:28-31]()

---

## What is TensorRT-Edge-LLM

TensorRT-Edge-LLM is NVIDIA's production-grade inference framework designed specifically for resource-constrained edge devices such as NVIDIA Jetson Thor, Jetson Orin, and NVIDIA DRIVE platforms [README.md:28-31](). The system provides a complete pipeline from Hugging Face model checkpoints to optimized on-device inference, combining Python-based model preparation tools with a highly optimized C++ runtime [README.md:28-31]().

### Key Features

| Feature Category | Capabilities |
|-----------------|--------------|
| **Target Platforms** | Jetson Thor (SM 110), Jetson Orin (SM 87), NVIDIA DRIVE GB10 (SM 120/121), NVIDIA DGX Spark, Windows x64 with TensorRT RTX [README.md:18-21](), [CHANGELOG.md:15-17](), [CHANGELOG.md:44-44]() |
| **Model Support** | Qwen 3.x/3.5/3.8, Gemma 4 (E2B-31B), NVIDIA Nemotron-3.5 Lightning / Bolt E4B, Cosmos3-Edge, DiffusionGemma, Muse-Glimmer [README.md:18-24](), [CHANGELOG.md:7-11]() |
| **Precision Options** | FP16, FP8, NVFP4 (4-bit float), INT4/INT4_GPTQ/INT4_AWQ [CHANGELOG.md:16-17](), [CHANGELOG.md:38-40]() |
| **Decoding Strategies** | Vanilla, EAGLE3, MTP, DFlash / DFlash2 with DDTree, DSpark, BlockDiffusion [CHANGELOG.md:7-11](), [CHANGELOG.md:40-42]() |
| **Runtime Optimizations** | CUDA Graph, Paged KV-cache reuse (multi-turn/media-aware), Vocabulary reduction, Dynamic LoRA, FP8 KV Cache, TRT RTX JIT-kernel caching [CHANGELOG.md:17-17](), [CHANGELOG.md:53-54]() |
| **Multimodal Processing** | Unified image/audio inference, Video input support, Whisper-based audio preprocessing, FP8 ViT, native Jinja chat templates [README.md:20-24](), [CHANGELOG.md:34-35]() |

Sources: [README.md:18-24](), [CHANGELOG.md:7-17](), [CHANGELOG.md:34-54]()

---

## System Architecture

TensorRT-Edge-LLM follows a two-stage deployment architecture: offline model preparation and engine building, followed by on-device inference execution [README.md:28-31]().

### Deployment Pipeline

```mermaid
graph LR
    subgraph "Stage 1: Model Preparation (Python)"
        HF["HuggingFace<br/>Model Checkpoint"]
        LLM_LOADER["llm_loader<br/>(tensorrt_edgellm)"]
        QUANT["tensorrt-edgellm-quantize-llm<br/>(Python CLI)"]
        EXPORT["tensorrt-edgellm-export-llm<br/>(Python CLI)"]
        ONNX["ONNX Files<br/>(*.onnx)"]
    end
    
    subgraph "Stage 2: Engine Building (C++ / Experimental Python)"
        BUILD_EXE["llm_build<br/>(Executable)"]
        DIRECT_BUILD["tensorrt-edgellm-build<br/>(Experimental ONNX-less)"]
        BUILDER_LIB["edgellmBuilder<br/>(cpp/builder/)"]
        ENGINE["TensorRT Engine<br/>(*.trt)"]
    end
    
    subgraph "Stage 3: Inference Execution (C++)"
        INFER_EXE["llm_inference<br/>(Executable)"]
        CORE_LIB["edgellmCore<br/>(cpp/runtime/)"]
        PLUGIN["NvInfer_edgellm_plugin<br/>(cpp/plugins/)"]
        OUTPUT["JSON Output<br/>(Responses)"]
    end
    
    HF --> LLM_LOADER
    LLM_LOADER --> QUANT
    QUANT -->|"quantized weights"| EXPORT
    EXPORT --> ONNX
    ONNX --> BUILD_EXE
    LLM_LOADER -->|"direct path"| DIRECT_BUILD
    DIRECT_BUILD --> ENGINE
    BUILD_EXE --> BUILDER_LIB
    BUILDER_LIB --> ENGINE
    ENGINE --> INFER_EXE
    INFER_EXE --> CORE_LIB
    INFER_EXE --> PLUGIN
    CORE_LIB --> OUTPUT
```

**Stage Descriptions**:

1. **Model Preparation**: Python tools handle model quantization and conversion. The `llm_loader` workflow supports architectures using `AutoModel.from_pretrained`. Commands like `tensorrt-edgellm-quantize-llm` and `tensorrt-edgellm-export-llm` orchestrate this flow.
2. **Engine Building**: The `llm_build` executable or `edgellmBuilder` library consumes ONNX files and produces optimized TensorRT engine files (`.trt`). The experimental `tensorrt-edgellm-build` CLI provides direct checkpoint-to-engine conversion without intermediate ONNX files.
3. **Inference Execution**: The `llm_inference` executable loads TensorRT engines and executes inference with JSON-formatted input/output, linking against `edgellmCore` and `NvInfer_edgellm_plugin`.

Sources: [README.md:28-31](), [CHANGELOG.md:6-10]()

---

### C++ Component Architecture

The C++ codebase is organized into modular static libraries and specialized runtimes:

```mermaid
graph TD
    subgraph "Foundational Layer"
        KERNELS["edgellmKernels<br/>cpp/kernels/<br/>CUDA kernels & utilities"]
        TOKENIZER["edgellmTokenizer<br/>cpp/tokenizer/<br/>Llama/Qwen tokenizers"]
    end
    
    subgraph "Build-Time Components"
        BUILDER["edgellmBuilder<br/>cpp/builder/<br/>LLMBuilder, VisualBuilder"]
    end
    
    subgraph "Runtime Components"
        CORE["edgellmCore<br/>cpp/runtime/<br/>LLMInferenceRuntime, Decoder"]
        MULTIMODAL["edgellmMultimodal<br/>cpp/multimodal/<br/>VLM Runners"]
        CACHE["ContextCacheManager<br/>cpp/runtime/contextCacheManager.cpp"]
    end
    
    subgraph "TensorRT Integration"
        PLUGIN["NvInfer_edgellm_plugin<br/>cpp/plugins/<br/>AttentionPlugin, MambaPlugin"]
    end
    
    subgraph "Experimental Runtimes"
        COSMOS["Cosmos3-Edge Policy<br/>experimental_models/cosmos3/"]
        ASR["Nemotron-3.5-ASR<br/>experimental_models/nemotron_asr/"]
    end
    
    KERNELS --> CORE
    KERNELS --> PLUGIN
    TOKENIZER --> CORE
    CACHE --> CORE
    
    BUILDER --> CORE
    CORE --> INFER_APP["llm_inference"]
    MULTIMODAL --> CORE
    PLUGIN --> INFER_APP
```

**Component Details**:

- **`edgellmKernels`** (`cpp/kernels/`): Contains CUDA kernel implementations including CuTe DSL FMHA-v2, XQA, MoE, and specialized inference kernels.
- **`edgellmTokenizer`** (`cpp/tokenizer/`): Text tokenization support for Llama and Qwen model families.
- **`edgellmBuilder`** (`cpp/builder/`): Library for building TensorRT engines.
- **`edgellmCore`** (`cpp/runtime/`): Primary runtime library containing `LLMInferenceRuntime`, `Decoder` strategies, and `ContextCacheManager` for paged KV-cache reuse.
- **`NvInfer_edgellm_plugin`** (`cpp/plugins/`): Shared library containing custom TensorRT plugins like `AttentionPlugin` and `Gemma4AudioAttentionPlugin`.
- **`Experimental Runtimes`**: Dedicated runtimes for Cosmos3-Edge multimodal reasoning and Nemotron-3.5-ASR transcription.

Sources: [CHANGELOG.md:14-25](), [CHANGELOG.md:47-56]()

---

## Runtime Execution Flow

The runtime utilizes a composable execution architecture where `LLMInferenceRuntime` manages request lifecycles.

```mermaid
sequenceDiagram
    participant JSON as "Input JSON"
    participant INFER as "LLMInferenceRuntime"
    participant CACHE as "ContextCacheManager"
    participant CORE as "DecodingStrategy"
    participant TRT as "EngineExecutor"
    participant SAMPLER as "Sampling (GPU)"
    participant TOK as "Tokenizer"
    
    JSON->>INFER: "handleRequest(json_input)"
    INFER->>CACHE: "Check cached KV blocks (--enableContextReuse)"
    CACHE-->>INFER: "Cached block IDs"
    INFER->>TOK: "Tokenize prompt"
    INFER->>CORE: "Step-by-step decoding"
    
    loop "Generation Cycle"
        CORE->>TRT: "Execute TRT Context / CUDA Graph"
        TRT-->>CORE: "logits"
        CORE->>SAMPLER: "GPU Sampling kernels"
        SAMPLER-->>CORE: "next_token"
        CORE->>CORE: "Check stop strings / EOS"
    end
    
    CORE->>TOK: "Detokenize output"
    TOK-->>INFER: "text_output"
    INFER->>JSON: "handleRequest(json_output)"
```

**Key Classes**:

- **`ContextCacheManager`**: Manages paged KV-cache reuse for multi-turn LLM requests and media-aware reuse for VLM requests using block hashing.
- **`EngineExecutor`**: Handles TensorRT execution context, supporting CUDA Graph capture and execution for latency reduction.
- **`DecodingStrategy`**: Pluggable interface for generation modes including `VanillaDecoder`, `EagleDecoder`, `MTPDecoder`, `DFlashDecoder`, `DSparkDecoder`, and `BlockDiffusionDecoder`.

Sources: [CHANGELOG.md:10-11](), [CHANGELOG.md:53-54](), [CHANGELOG.md:70-71]()

---

## Supported Models and Precisions

| Model Family | Supported Models | Multimodal | Precisions |
|--------------|------------------|------------|------------|
| **Qwen** | Qwen 3.8-27B, 3.x, 3.5, 3.8, Qwen3-Omni | ✓ | FP16, FP8, NVFP4, INT4 AWQ/GPTQ [README.md:24-24](), [CHANGELOG.md:7-10]() |
| **Nemotron** | Nemotron-3.5 Lightning, Bolt E4B, 3.5-ASR, Omni | ✓ | NVFP4, FP16 [README.md:18-24](), [CHANGELOG.md:7-9]() |
| **Gemma** | Gemma 4 (12B, 26B-A4B, 31B), DiffusionGemma | ✓ | FP16, FP8, INT4 AWQ [README.md:24-24](), [CHANGELOG.md:11-11]() |
| **Cosmos** | Cosmos3-Edge | ✓ | Multimodal Reasoning [README.md:23-23]() |
| **Muse** | Muse-Glimmer-30B | ✓ | FP16, NVFP4 [README.md:20-20](), [CHANGELOG.md:35-35]() |
| **Llama** | Llama 3.x | ✗ | FP16, FP8, NVFP4, INT4 |

Sources: [README.md:18-24](), [CHANGELOG.md:7-35]()

---

## Advanced Decoding: Speculative and Non-Autoregressive

```mermaid
graph TD
    subgraph "Execution Layer"
        BASE["Base Engine<br/>LLMEngineRunner"]
        DRAFT["Draft/MTP Engine<br/>LLMEngineRunner"]
    end
    
    subgraph "Decoding Strategy"
        VANILLA["VanillaDecoder<br/>Autoregressive"]
        EAGLE["EagleDecoder<br/>EAGLE3 Speculative"]
        MTP["MTPDecoder<br/>Multi-Token Prediction"]
        DFLASH["DFlashDecoder<br/>DDTree Speculative"]
        DSPARK["DSparkDecoder<br/>DDTree Drafting"]
        DIFFUSION["BlockDiffusionDecoder<br/>Non-Autoregressive"]
    end
    
    INPUT["Request"] --> VANILLA
    INPUT --> EAGLE
    INPUT --> MTP
    INPUT --> DFLASH
    INPUT --> DSPARK
    INPUT --> DIFFUSION
    
    VANILLA --> BASE
    EAGLE --> DRAFT
    EAGLE --> BASE
    MTP --> DRAFT
    MTP --> BASE
    DFLASH --> BASE
    DSPARK --> BASE
    DIFFUSION --> BASE
```

**Implementation Details**:
- **DSpark**: Speculative decoding strategy using DDTree drafting for enhanced performance.
- **BlockDiffusion**: Non-autoregressive decoding supported for diffusion-based backbone models.
- **MTP (Multi-Token Prediction)**: Native support for paired-checkpoints.
- **DFlash / DFlash2**: Optimized speculative decoding using DDTree for hybrid models.

Sources: [CHANGELOG.md:7-11](), [CHANGELOG.md:40-42]()

---

## Build System and Cross-Compilation

The project uses a CMake-based build system supporting target platforms such as Jetson Thor, Orin, DRIVE GB10, and Windows x64 with TensorRT RTX [README.md:18-18](), [CHANGELOG.md:15-17](). High-performance kernels are generated via CuTe DSL (`build_cutedsl.py`), and experimental runtimes are enabled via `BUILD_EXPERIMENTAL_MODELS`.

Sources: [README.md:18-18](), [CHANGELOG.md:15-17](), [CHANGELOG.md:43-43]()

---

