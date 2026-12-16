# Page: Home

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to setting up and running TensorRT-Edge-LLM for the first time. It covers the basic workflow from model preparation through inference execution, with links to detailed documentation for each step.

For comprehensive installation instructions, see [Installation](#2.2). For detailed system requirements and platform compatibility, see [System Requirements](#2.1). For a complete hands-on tutorial with example commands, see [Quick Start Tutorial](#2.3).

---

## Overview

TensorRT-Edge-LLM is a high-performance C++ inference framework designed for text, vision, audio, speech, and action models on NVIDIA edge platforms like Jetson, DRIVE, and DGX Spark [README.md:3-6](). The framework bridges the gap between HuggingFace checkpoints and optimized TensorRT engines by providing two primary deployment paths:

1. **ONNX-based Pipeline**: Convert HuggingFace models to ONNX format with optional quantization (FP8, NVFP4, INT4) using the `tensorrt_edgellm` Python package, then build the engine [README.md:22-26]().
2. **Experimental Direct Builder**: Build TensorRT engines directly from checkpoints without an intermediate ONNX export step [README.md:18-19, 26]().

The SDK supports state-of-the-art architectures including the full **Gemma 4** family (multimodal text/image/audio with MTP), **Qwen3**, **NVIDIA Nemotron-3.5 Lightning**, and **Cosmos3-Edge** [README.md:18-20]().

Sources: [README.md:3-6](), [README.md:18-20](), [README.md:22-26]()

---

## Deployment Workflow

The following diagram illustrates the transition from the Python-based model preparation space to the C++ runtime execution space, mapping high-level tasks to specific code entities.

```mermaid
graph TD
    subgraph "Model Preparation Space (x86 Host or Edge)"
        HF["HuggingFaceCheckpoint"]
        QUANT["tensorrt-edgellm-quantize-llm"]
        EXPORT["tensorrt-edgellm-export-llm"]
        AUTO["llm_loader.AutoModel"]
        DIRECT["tensorrt-edgellm-build"]
        ONNX["ONNXModelArtifacts"]
        
        HF --> QUANT
        QUANT --> EXPORT
        HF --> AUTO
        AUTO --> EXPORT
        HF --> DIRECT
    end

    subgraph "C++ Runtime Space (Edge Device)"
        BUILD_APP["llm_build"]
        BUILD_LIB["edgellmBuilder"]
        ENGINE["TensorRTEngine"]
        INFER_APP["llm_inference"]
        CORE_LIB["edgellmCore"]
        CACHE["ContextCacheManager"]
        
        BUILD_APP --> BUILD_LIB
        BUILD_LIB --> ENGINE
        DIRECT -. "Direct Build" .-> ENGINE
        ENGINE --> INFER_APP
        INFER_APP --> CORE_LIB
        CORE_LIB <--> CACHE
    end

    ONNX -- "Transfer to Edge" --> BUILD_APP
    
    style HF stroke-dasharray: 5 5
    style ONNX stroke-width:4px
    style DIRECT stroke-dasharray: 5 5
```

**Diagram: End-to-End Deployment Pipeline**

The Python scripts handle weight transformation and graph export. The resulting ONNX files are consumed by the `llm_build` utility, which utilizes the `edgellmBuilder` library [CMakeLists.txt:158]() to generate optimized engines. Release 0.10.0 introduced `ContextCacheManager` for paged KV-cache reuse across multi-turn requests [README.md:18-19](). Inference is handled by `llm_inference` via the `edgellmCore` runtime [CMakeLists.txt:158]().

Sources: [README.md:18-19](), [README.md:22-26](), [README.md:37-45](), [CMakeLists.txt:158-163]()

---

## System Requirements Overview

Developing and deploying models with TensorRT-Edge-LLM requires configuring an appropriate host environment for export and a supported NVIDIA edge hardware target for inference. Developers must ensure that CUDA, TensorRT, and target embedded runtime packages match the target device specifications.

For detailed hardware, software, and platform requirements, including version compatibility matrices for JetPack and DriveOS, see [System Requirements](#2.1).

Sources: [README.md:58-60]()

---

## Installation Overview

The project uses a CMake-based build system supporting both native and cross-compilation. For detailed setup and wheel installation options, see [Installation](#2.2).

```mermaid
graph LR
    subgraph "Build Configuration"
        TARGET["EMBEDDED_TARGET"]
        DSL["ENABLE_CUTE_DSL"]
        NVTX["ENABLE_NVTX_PROFILING"]
        EXP_MODELS["BUILD_EXPERIMENTAL_MODELS"]
    end

    subgraph "Core C++ Libraries"
        CORE["edgellmCore"]
        KERNELS["edgellmKernels"]
        TOKENIZER["edgellmTokenizer"]
        BUILDER["edgellmBuilder"]
    end

    subgraph "Output Artifacts"
        PLUGIN["attentionPlugin.so"]
        EXE_BUILD["llm_build"]
        EXE_INFER["llm_inference"]
        EXE_EXP["cosmos3_policy_inference"]
    end

    TARGET & DSL & NVTX & EXP_MODELS --> CORE & KERNELS & TOKENIZER & BUILDER
    CORE & KERNELS & TOKENIZER & BUILDER --> EXE_BUILD & EXE_INFER
    EXP_MODELS --> EXE_EXP
    KERNELS --> PLUGIN
```

**Diagram: Build System Components and Artifacts**

The build process links core libraries into the final executables. A key feature is the `ENABLE_CUTE_DSL` option, which enables high-performance CuTe-based kernels for FMHA, MoE, SSD, and Gated Delta Networks [CMakeLists.txt:183-205](). Release 0.10.0 also added `BUILD_EXPERIMENTAL_MODELS` for Cosmos3 and Nemotron-ASR runtimes [CMakeLists.txt:213-220]().

Sources: [CMakeLists.txt:131-133](), [CMakeLists.txt:158-163](), [CMakeLists.txt:183-205](), [CMakeLists.txt:213-220]()

---

## Quick Start Summary

To run your first model, follow these high-level steps. For a complete hands-on tutorial with sample data and configurations, see [Quick Start Tutorial](#2.3).

1. **Export the Model (Host)**: Install the Python package and export a model to ONNX using the checkpoint exporter [README.md:43]().
2. **Build the Engine (Edge)**: Use the `llm_build` utility to create a TensorRT engine using `edgellmBuilder` [CMakeLists.txt:158-163]().
3. **Run Inference (Edge)**: Execute inference using `llm_inference` via the `edgellmCore` runtime [CMakeLists.txt:158-163]().

Sources: [README.md:32](), [README.md:43](), [CMakeLists.txt:158-163]()

---

## Next Steps

* **System Requirements**: Verify your hardware and software compatibility. [System Requirements](#2.1)
* **Installation**: Detailed guide for building the SDK from source and using prebuilt wheels. [Installation](#2.2)
* **Quick Start Tutorial**: Step-by-step walkthrough with sample data and execution commands. [Quick Start Tutorial](#2.3)
* **Model Deployment Workflow**: Learn about the full Python-to-C++ pipeline and quantization options. [Model Deployment Workflow](#3)

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the hardware, software, and platform requirements for developing and deploying LLM inference with TensorRT-Edge-LLM. The system has distinct requirements for two environments: the **development host** (where models are quantized and exported) and the **edge device** (where inference runs via `edgellmCore` and `edgellmBuilder`).

---

## Overview of Deployment Architecture

The TensorRT-Edge-LLM workflow involves two distinct execution environments with different requirements. The Python-based export pipeline prepares models on high-performance workstations, while the C++ runtime is optimized for resource-constrained edge platforms.

### Environment Interaction Diagram

```mermaid
graph TB
    subgraph DevHost["Development Host (x86_64)"]
        PythonEnv["PythonEnv"] --> ExportTools["tensorrt_edgellm export scripts"]
        CUDA_Host["CUDA Host Runtime"] --> ExportTools
        ExportTools --> ONNX["ONNX Artifacts"]
        ExportTools --> DirectBuilder["DirectEngineBuilder"]
    end
    
    subgraph EdgeDevice["Edge Device (aarch64)"]
        CppRuntime["edgellmCore Runtime"]
        CUDA_Edge["CUDA Edge Runtime"] --> CppRuntime
        TRT_Edge["TensorRT Edge Runtime"] --> CppRuntime
        Engines["Compiled Engines (.engine)"] --> CppRuntime
    end
    
    subgraph Artifacts["Intermediate Artifacts"]
        ONNX
        Engines
    end
    
    ONNX --> CppRuntime
    DirectBuilder -- "Experimental Direct Path" --> Engines
    CppRuntime -- "edgellmBuilder" --> Engines

    classDef code font-family:monospace;
    class ExportTools,DirectBuilder,CppRuntime,ONNX,Engines code;
```

**Sources**: [README.md:28-31](), [README.md:34-40]()

---

## Development Host Requirements

The development host is used for model quantization and ONNX export. Recent releases introduce an experimental direct engine builder that can bypass ONNX export but still requires a host for initial processing.

### Operating System & Architecture
*   **OS Type**: Linux x86_64.
*   **Tested Distributions**: Ubuntu 22.04, CentOS 7.
*   **Architecture**: x86_64 (ARM64 hosts are not supported for the export pipeline).

### Hardware Requirements
| Component | Minimum | Recommended | Purpose |
|-----------|---------|-------------|---------|
| CPU | x86_64 multi-core | High core count | Model quantization and engine building are CPU-intensive |
| GPU | NVIDIA GPU with 16GB+ VRAM | H100, A100, RTX 4090 | Required for quantization, export, and engine building |
| System RAM | 32GB | 64GB+ | Large model quantization (e.g., Llama-3 70B, Qwen3.8-27B) |
| Storage | 100GB free | 500GB+ SSD | Model weights and intermediate artifacts |

### Software Dependencies
| Dependency | Version Range | Purpose |
|------------|---------------|---------|
| Python | 3.8+ | Export pipeline and `llm_loader` runtime |
| CUDA Toolkit | 11.8+ or 12.x | GPU acceleration for PyTorch |
| PyTorch | 2.0+ | Model loading and manipulation |
| Transformers | 4.30+ | HuggingFace model support |
| ModelOpt | Compatible with TensorRT | Quantization (FP8, NVFP4, INT4) |
| ONNX | 1.14+ | Model serialization (Legacy path) |

**Sources**: [README.md:28-31](), [README.md:34-40]()

---

## Edge Device Requirements

The edge device is the deployment target for TensorRT inference engines. This is where the C++ components, such as `edgellmCore` and `edgellmBuilder`, are executed.

### Supported Platforms and Toolchain Mapping

The `cmake/aarch64_linux_toolchain.cmake` file defines the specific CUDA architectures and toolkit versions for supported edge platforms, bridging the natural language target names to CMake variables and CUDA architectures (`EMBEDDED_TARGET`).

```mermaid
graph LR
    subgraph TargetSelection["Target Selection Space"]
        AutoThor["auto-thor"]
        JetsonThor["jetson-thor"]
        JetsonOrin["jetson-orin"]
        GB10["gb10"]
    end
    
    subgraph ArchConfig["Toolchain Architecture Space"]
        SM110["SM110 (Blackwell)"]
        SM87["SM87 (Orin)"]
        SM121["SM121 (GB10)"]
        SM101["SM101 (Thor Alt)"]
    end
    
    AutoThor -- "CUDA < 13.0" --> SM101
    AutoThor -- "CUDA >= 13.0" --> SM110
    JetsonThor --> SM110
    JetsonOrin --> SM87
    GB10 --> SM121

    classDef code font-family:monospace;
    class AutoThor,JetsonThor,JetsonOrin,GB10,SM110,SM87,SM121,SM101 code;
```

| Platform | `EMBEDDED_TARGET` | CUDA Arch | Default `CUDA_CTK_VERSION` |
|----------|-------------------|-----------|----------------------------|
| Jetson Thor | `jetson-thor` | 110a | 13.0 [cmake/aarch64_linux_toolchain.cmake:66-67]() |
| Jetson Orin | `jetson-orin` | 87 | 12.6 [cmake/aarch64_linux_toolchain.cmake:71-73]() |
| DRIVE GB10 | `gb10` | 121a | 13.0 [cmake/aarch64_linux_toolchain.cmake:83-85]() |
| Auto Thor | `auto-thor` | 110a/101a | 13.3 [cmake/aarch64_linux_toolchain.cmake:51-57]() |

### Operating System & Hardware
*   **Architecture**: aarch64 (ARM64) [cmake/aarch64_linux_toolchain.cmake:18-18]().
*   **OS**: Linux (JetPack for Jetson, DRIVE OS for Automotive) [cmake/aarch64_linux_toolchain.cmake:17-17]().
*   **Memory**: 8GB minimum; 32GB+ recommended for large models like Qwen3.8-27B or Cosmos3-Edge.
*   **Storage**: 10GB+ free for engines and model weights.

**Sources**: [cmake/aarch64_linux_toolchain.cmake:51-93](), [README.md:18-24]()

---

## Build Environment Requirements

Building the C++ runtime requires a specific toolchain configuration, especially when cross-compiling from an x86 host.

### Cross-Compilation Toolchain
When building on x86_64 for an aarch64 target, the following tools are required:
*   **Cross-compiler**: `aarch64-linux-gnu-gcc` and `aarch64-linux-gnu-g++` [cmake/aarch64_linux_toolchain.cmake:21-22]().
*   **CUDA Compiler**: `nvcc` must be available at `/usr/local/cuda/bin/nvcc` [cmake/aarch64_linux_toolchain.cmake:27-27]().
*   **CMake**: Version 3.18 or higher.

### Toolchain Paths
The build system expects specific directory structures for the CUDA toolkit based on the target:
*   **Jetson/Standard aarch64**: `/usr/local/cuda/targets/aarch64-linux` [cmake/aarch64_linux_toolchain.cmake:59-60]().
*   **SBSA (Server Base System Architecture)**: `/usr/local/cuda/targets/sbsa-linux` [cmake/aarch64_linux_toolchain.cmake:69-70]().
*   **Thor-specific target**: `/usr/local/cuda/thor/targets/aarch64-linux` [cmake/aarch64_linux_toolchain.cmake:61-63]().

### Required CMake Variables
| Variable | Purpose |
|----------|---------|
| `CMAKE_TOOLCHAIN_FILE` | Path to `cmake/aarch64_linux_toolchain.cmake`. |
| `EMBEDDED_TARGET` | Identifies the hardware (e.g., `jetson-orin`). |
| `CUDA_CTK_VERSION` | Specifies the CUDA Toolkit version to avoid ambiguity [cmake/aarch64_linux_toolchain.cmake:47-49](). |
| `AARCH64_BUILD` | Set to `TRUE` by the toolchain file to indicate ARM64 build [cmake/aarch64_linux_toolchain.cmake:101-101](). |

**Sources**: [cmake/aarch64_linux_toolchain.cmake:16-35](), [cmake/aarch64_linux_toolchain.cmake:96-101]()

---

## Software Compatibility Matrix

| Feature | Supported Platforms | Requirement |
|---------|---------------------|-------------|
| **FP8 / NVFP4 Quantization** | Blackwell (Thor/GB10) | CUDA 13.0+, SM 110/121 |
| **DFlash Speculative Decoding** | Jetson Thor, Qwen3/3.5 | Released in 0.9.0 [README.md:24-24]() |
| **DSpark Speculative Decoding** | All aarch64 | Released in 0.10.0 [README.md:23-23]() |
| **Gemma 4 Multimodal** | All aarch64 | Released in 0.9.1 [README.md:24-24]() |
| **Context Cache Reuse** | All aarch64 | Released in 0.10.0 [README.md:23-23]() |
| **MTP (Multi-Token Prediction)** | All aarch64 | `edgellmCore` runtime [README.md:23-23]() |

**Sources**: [README.md:18-24](), [cmake/aarch64_linux_toolchain.cmake:51-93]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This page provides step-by-step instructions for building the TensorRT-Edge-LLM SDK from source, covering repository cloning, CMake configuration options, compiling C++ libraries, and cross-compilation. For prerequisites and system requirements, see [System Requirements](#2.1). For subsequent workflows, see [Quick Start Tutorial](#2.3).

---

## Installation Overview

The build pipeline integrates source fetching, CMake configuration, target compilation, and artifact verification.

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        CLONE["CloneRepository"]
        CONFIG["ConfigureCMake"]
        BUILD["BuildTargets"]
        VERIFY["VerifyArtifacts"]
    end
    
    subgraph CodeEntitySpace
        GITMOD[".gitmodules"]
        CMAKELISTS["CMakeLists.txt"]
        PROJECT["tensorrt_edgellm_sdk"]
        TARGETS["edgellmCore / edgellmBuilder"]
    end
    
    CLONE --> GITMOD
    CONFIG --> CMAKELISTS
    CMAKELISTS --> PROJECT
    BUILD --> TARGETS
```
*(Diagram 1: Natural Language to Code Entity Mapping for Installation)*

**Sources**: [.gitmodules:1-17](), [CMakeLists.txt:31-35]()

---

## Prerequisites and System Requirements

The build system relies on standard toolchains and explicit paths configured via CMake variables in `CMakeLists.txt`.

| Dependency | Requirement | Code Reference / Notes |
|------------|-------------|------------------------|
| **CMake** | ≥ 3.20 | `cmake_minimum_required(VERSION 3.20 FATAL_ERROR)` [CMakeLists.txt:16-16]() |
| **C++ Standard** | C++17 | `CMAKE_CXX_STANDARD 17` [CMakeLists.txt:41-42]() |
| **CUDA Toolkit** | Default: 12.8 | `CUDA_CTK_VERSION` and `CUDA_DIR` [CMakeLists.txt:138-139]() |
| **Submodules** | googletest, nlohmannJson, NVTX, xgrammar | Defined in `.gitmodules` [.gitmodules:2-17]() |

**Sources**: [CMakeLists.txt:16-16](), [CMakeLists.txt:41-43](), [CMakeLists.txt:138-139](), [.gitmodules:2-17]()

---

## Cloning the Repository

Clone the repository with submodules enabled to ensure all required third-party dependencies are populated:

```bash
git clone --recursive https://github.com/NVIDIA/TensorRT-Edge-LLM.git
cd TensorRT-Edge-LLM
```

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        ROOT["RootRepository"]
        SUBMODULES["ThirdPartySubmodules"]
    end
    
    subgraph CodeEntitySpace
        GITMOD[".gitmodules"]
        GTEST["3rdParty/googletest"]
        JSON["3rdParty/nlohmannJson"]
        NVTX["3rdParty/NVTX"]
        XGRAMMAR["3rdParty/xgrammar"]
    end
    
    ROOT --> GITMOD
    SUBMODULES --> GTEST
    SUBMODULES --> JSON
    SUBMODULES --> NVTX
    SUBMODULES --> XGRAMMAR
```
*(Diagram 2: Submodule Architecture Mapping)*

**Sources**: [.gitmodules:2-17]()

---

## CMake Configuration

Configure the build directory using `cmake` while specifying required options.

### Configurable Variables

The root `CMakeLists.txt` defines several configurable options using `set_ifndef` [CMakeLists.txt:98-103]() and standard CMake options:

| Variable | Default | Purpose / Implementation |
|----------|---------|-------------------------|
| `CUDA_CTK_VERSION` | `12.8` | Sets target CUDA Toolkit version [CMakeLists.txt:138-138]() |
| `CUDA_DIR` | `/usr/local/cuda-12.8` | CUDA installation directory root [CMakeLists.txt:139-139]() |
| `BUILD_UNIT_TESTS` | `OFF` | Enables gtest targets [CMakeLists.txt:90-90]() |
| `ENABLE_COVERAGE` | `OFF` | Enables gcov coverage instrumentation [CMakeLists.txt:85-86]() |
| `EMBEDDED_TARGET` | (unset) | Embedded platform selector (`jetson-orin`, etc.) [CMakeLists.txt:161-163]() |

```bash
cmake -DCUDA_CTK_VERSION=12.8 -B build
```

**Sources**: [CMakeLists.txt:85-86](), [CMakeLists.txt:90-90](), [CMakeLists.txt:98-103](), [CMakeLists.txt:138-139](), [CMakeLists.txt:161-163]()

---

## Building the SDK and Cross-Compilation

Execute the build via CMake:

```bash
cmake --build build -j$(nproc)
```

### Cross-Compilation and Architecture Presets

For cross-compiling or targeting specific architectures, `CMAKE_CUDA_ARCHITECTURES` defaults to `80;86;89;90` and appends `100a;120` when CUDA CTK is ≥ 12.8 [CMakeLists.txt:147-150](). When `EMBEDDED_TARGET` is set to `jetson-orin`, the build system enables `TRT_EDGELLM_CUDA_LIBRARY_T_COMPAT` to handle missing `cudaLibrary_t` declarations in older headers [CMakeLists.txt:159-163](). Link options for cross-builds are injected via `add_cross_build_link_options` [CMakeLists.txt:105-121]().

**Sources**: [CMakeLists.txt:105-121](), [CMakeLists.txt:147-150](), [CMakeLists.txt:159-163]()

---

## Troubleshooting

- **CUDA Version Ambiguity**: If `CUDA_VERSION` conflicts with internal macros, use `-DCUDA_CTK_VERSION` [CMakeLists.txt:124-129]().
- **Jetson Orin Compatibility**: Setting `-DEMBEDDED_TARGET=jetson-orin` automatically configures `TRT_EDGELLM_CUDA_LIBRARY_T_COMPAT` [CMakeLists.txt:159-163]().
- **Linker Options**: Cross-builds automatically link against CUDA stubs via `add_cross_build_link_options` [CMakeLists.txt:105-121]().

**Sources**: [CMakeLists.txt:124-129](), [CMakeLists.txt:105-121](), [CMakeLists.txt:159-163]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This tutorial provides a hands-on walkthrough of the complete TensorRT Edge-LLM deployment pipeline, from downloading a pretrained model to executing inference on an edge device. You will learn to:

1. Quantize and export a HuggingFace model to ONNX format using Python tools (`tensorrt-edgellm-quantize-llm`, `tensorrt-edgellm-export-llm`) [README.md:30-31]().
2. Build a TensorRT engine from ONNX files using the C++ builder (`LLMBuilder`) [README.md:30-31]().
3. Execute inference using the C++ runtime (`EngineExecutor`) with JSON input/output [README.md:30-31]().

This tutorial demonstrates the workflow using a specific example model (`Qwen/Qwen3-0.6B`) and should take approximately 15 minutes to complete.

**Prerequisites**: Before starting this tutorial, ensure you have completed the installation steps in **Installation (2.2)** and verified your system meets the requirements in **System Requirements (2.1)** [README.md:34-45]().

Sources: [README.md:30-45]()

---

## End-to-End Workflow Overview

The following diagram illustrates the complete deployment pipeline, linking natural language user inputs and HuggingFace models to specific Python and C++ code execution entities:

### Model Deployment Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        HF["HuggingFaceModel<br/>Qwen/Qwen3-0.6B"]
        INPUT["UserPromptJson<br/>input.json"]
    end
    
    subgraph "CodeEntitySpace"
        QUANT_CMD["tensorrt-edgellm-quantize-llm"]
        EXPORT_CMD["tensorrt-edgellm-export-llm"]
        BUILD_CMD["llm_build"]
        INFER_CMD["llm_inference"]
    end
    
    subgraph "ArtifactsSpace"
        QUANT_DIR["QuantizedDir<br/>config.json"]
        ONNX_DIR["OnnxDir<br/>model.onnx"]
        ENGINE_DIR["EngineDir<br/>llm.engine"]
    end
    
    HF --> QUANT_CMD
    QUANT_CMD --> QUANT_DIR
    QUANT_DIR --> EXPORT_CMD
    EXPORT_CMD --> ONNX_DIR
    ONNX_DIR --> BUILD_CMD
    BUILD_CMD --> ENGINE_DIR
    ENGINE_DIR --> INFER_CMD
    INPUT --> INFER_CMD
```

Sources: [README.md:30-31](), [README.md:46-55]()

---

## Step 1: Model Quantization

The first step converts a HuggingFace model to a quantized format using Python tools [README.md:30-31]().

### Command Structure

```bash
tensorrt-edgellm-quantize-llm \
    --model_dir <HF_MODEL_NAME_OR_PATH> \
    --output_dir <QUANTIZED_OUTPUT_DIR> \
    --quantization <PRECISION>
```

### Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--model_dir` | HuggingFace model name or local path | `Qwen/Qwen3-0.6B`, `nvidia/Cosmos3-Edge` [README.md:23-24]() |
| `--output_dir` | Directory for quantized model output | `./quantized/qwen3-0.6b` |
| `--quantization` | Quantization precision | `fp16`, `fp8`, `nvfp4`, `int4`, `int4_awq` [README.md:23-24]() |

### Example: Quantizing Qwen3-0.6B to FP8

```bash
tensorrt-edgellm-quantize-llm \
    --model_dir Qwen/Qwen3-0.6B \
    --output_dir ./quantized/qwen3-0.6b \
    --quantization fp8
```

This command downloads the model, applies FP8 quantization, and saves the quantized weights and configuration to `./quantized/qwen3-0.6b/` [README.md:30-31]().

Sources: [README.md:23-31]()

---

## Step 2: ONNX Export

The second step converts the quantized model to ONNX format, which can be ingested by the TensorRT engine builder [README.md:30-31]().

### Example: Exporting Qwen3-0.6B to ONNX

```bash
tensorrt-edgellm-export-llm \
    --model_dir ./quantized/qwen3-0.6b \
    --output_dir ./onnx_models/qwen3-0.6b
```

**Output artifacts**: The ONNX directory contains:
- `model.onnx`: The main transformer network.
- `config.json`: Model configuration for the builder.
- Tokenizer files: Necessary for runtime string-to-token conversion.

Sources: [README.md:30-31]()

---

## Step 3: TensorRT Engine Building

The third step compiles the ONNX models into optimized TensorRT engines using the `llm_build` executable. This process is handled by the C++ `edgellmBuilder` library [README.md:30-31]().

### Example: Building Engine for Qwen3-0.6B

```bash
./build/examples/llm/llm_build \
    --onnxDir ./onnx_models/qwen3-0.6b \
    --engineDir ./engines/qwen3-0.6b \
    --maxBatchSize 1
```

### Build Logic
The building process involves:
1. **Plugin Registration**: Loading custom CUDA kernels (e.g., `AttentionPlugin`, MoE) into the TensorRT registry.
2. **Network Parsing**: Parsing the ONNX graph into a TensorRT network.
3. **Optimization**: Applying platform-specific optimizations for Jetson or DRIVE platforms (e.g., Orin/Thor) [README.md:19-30]().
4. **Serialization**: Saving the optimized `.engine` file to disk.

Sources: [README.md:19-31]()

---

## Step 4: Running Inference

The final step executes inference using the `llm_inference` executable [README.md:30-31]().

### Example: Running Inference

```bash
./build/examples/llm/llm_inference \
    --engineDir ./engines/qwen3-0.6b \
    --inputFile input.json \
    --outputFile output.json
```

### Input JSON Format (`input.json`)
```json
{
  "prompt": "What is the capital of France?",
  "max_tokens": 100,
  "temperature": 0.7,
  "top_p": 0.9,
  "enableContextReuse": true
}
```
*Note: The `--enableContextReuse` flag enables multi-turn KV-cache reuse [README.md:23-24]().*

Sources: [README.md:23-31]()

---

## Runtime Component Association

The following diagram bridges the high-level inference flow between the natural language space and the specific code entities involved in the execution process.

### Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["UserPrompt: 'Hello'"]
        REPLY["ModelResponse: 'Hi!'"]
    end

    subgraph "CodeEntitySpace"
        INF_EXE["llm_inference.cpp"]
        
        subgraph "edgellmBuilder"
            BUILDER_CLASS["LLMBuilder"]
        end

        subgraph "edgellmCore"
            RUNTIME_COMP["EngineExecutor"]
            SAMPLER["Sampler / Decoder"]
            CACHE_MGR["ContextCacheManager"]
        end

        subgraph "edgellmTokenizer"
            TOKENIZER["LlamaQwenTokenizer"]
        end
    end

    PROMPT --> TOKENIZER
    TOKENIZER --> RUNTIME_COMP
    BUILDER_CLASS --> RUNTIME_COMP
    RUNTIME_COMP --> CACHE_MGR
    RUNTIME_COMP --> REPLY
    SAMPLER --> RUNTIME_COMP
    INF_EXE --> RUNTIME_COMP
```

Sources: [README.md:30-31]()

---

## Experimental: Direct Engine Builder (ONNX-less)

An experimental path allows building engines directly from checkpoints, bypassing the ONNX export step [README.md:30-31]().

### Example: Direct Build

```bash
tensorrt-edgellm-build \
    --checkpoint_dir ./quantized/qwen3-0.6b \
    --output_dir ./engines/qwen3-0.6b
```

This uses the `NetworkModule` and `ops.functional` API to define the model architecture directly in the builder [README.md:30-31]().

Sources: [README.md:30-31]()

---

## Troubleshooting Common Issues

### Issue: CUDA Version Mismatch
**Cause**: The SDK was built for a different CUDA version than the one installed.
**Fix**: Ensure `-DCUDA_CTK_VERSION` matches your environment during CMake configuration.

### Issue: NVTX Profiling Headers Missing
**Cause**: NVTX submodule not initialized.
**Fix**: Run `git submodule update --init 3rdParty/NVTX`.

### Issue: Missing Plugins
**Cause**: The TensorRT engine was built without custom edge-LLM plugins.
**Fix**: Ensure `commonLibraryExt` is linked and plugin registration is invoked in the application initialization.

Sources: [README.md:30-31]()

---

# Page: Model Deployment Workflow

# Model Deployment Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level, comprehensive overview of the end-to-end process for deploying Large Language Models (LLMs), Vision-Language Models (VLMs), and Action models on NVIDIA edge platforms using TensorRT-Edge-LLM. The workflow bridges HuggingFace checkpoints to optimized execution artifacts on target edge hardware, supporting both the standard ONNX-based pipeline and the experimental ONNX-less direct build path [README.md:28-31]().

For detailed information on specific deployment stages, see the child pages:
- Python-based quantization and export: see [Python Export Pipeline](#3.1)
- TensorRT engine compilation and configuration: see [Engine Building](#3.2)
- Runtime execution and JSON I/O: see [Running Inference](#3.3)

---

## End-to-End Deployment Pipeline

The deployment workflow comprises sequential stages spanning development hosts (Python tools) and edge target hardware (C++ runtimes).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HFSrc["HuggingFace Checkpoint Models"]
        QuantOpt["Quantized Model Artifacts"]
        OnnxRep["ONNX Intermediate Representation"]
        TrtEng["Optimized TensorRT Engines"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HFSrc -->|"tensorrt-edgellm-quantize-llm"| QuantOpt
        QuantOpt -->|"tensorrt-edgellm-export-llm / llm_loader"| OnnxRep
        OnnxRep -->|"LLMBuilder / VisualBuilder / tensorrt-edgellm-build"| TrtEng
        TrtEng -->|"llm_inference / EngineExecutor"| RunExec["C++ Runtime Execution"]
    end
```

**Diagram 1**: Mapping natural language workflow stages to code entities in `TensorRT-Edge-LLM`.

**Sources**: [README.md:28-31](), [cpp/builder/llmBuilder.cpp:121-179]()

---

## 3.1. Python Export Pipeline

The Python export pipeline handles model quantization and transformation from HuggingFace formats into intermediate structures consumable by the engine builders. It supports legacy scripts under `tensorrt_edgellm` as well as the recommended `llm_loader` AutoModel frontend [README.md:30-31]().

For deep technical details, configuration parameters, and quantization options (FP8, NVFP4, INT4), see [Python Export Pipeline](#3.1).

**Sources**: [README.md:28-44](), [cpp/builder/llmBuilder.cpp:165-183]()

---

## 3.2. Engine Building

TensorRT engine building compiles intermediate representations (or direct checkpoints via the experimental ONNX-less builder path) into high-performance TensorRT engines. Builders orchestrate optimization profiles, dynamic shapes, and specialized hardware kernels.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Builder Architecture Space"]
        Config["Model Configuration & Weights"]
        Builders["Engine Builders (LLM, Visual, Audio, Action)"]
        OutputEngine["Compiled TensorRT Engine (.engine)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Config -->|"parseConfig()"| Builders
        Builders -->|"llmBuilder.cpp / visualBuilder.cpp"| OutputEngine
    end
```

**Diagram 2**: Engine building orchestrations across builder classes.

For complete coverage of `LLMBuilder`, multimodal builders (`VisualBuilder`, `AudioBuilder`, `ActionBuilder`), and the experimental `tensorrt-edgellm-build` CLI, see [Engine Building](#3.2).

**Sources**: [cpp/builder/llmBuilder.cpp:121-163](), [cpp/builder/visualBuilder.cpp:44-99]()

---

## 3.3. Running Inference

Once TensorRT engines and associated weight artifacts are generated, the target edge device executes inference using the high-performance C++ runtime components. The `llm_inference` executable and underlying engine executors manage prompt processing, KV-cache allocation, and token generation loops.

For details on runtime configuration, streaming outputs, and JSON-based input/output specifications, see [Running Inference](#3.3).

**Sources**: [cpp/builder/llmBuilder.cpp:207-213](), [cpp/builder/visualBuilder.cpp:134-148]()

---

## Artifact Flow and File Organization

The deployment workflow generates a structured output directory containing compiled engines, configuration metadata, and modality-specific weight files required at runtime:

-   **Engines**: `model.engine`, `visual.engine`, or `audio.engine` [cpp/builder/llmBuilder.cpp:211](), [cpp/builder/visualBuilder.cpp:135]()
-   **Configuration Metadata**: `config.json` defining architecture parameters and version tags [cpp/builder/llmBuilder.cpp:136-140](), [cpp/builder/visualBuilder.cpp:159-160]()
-   **Modality Weights**: Specialized safetensors like `phi4mm_gn_proj.safetensors` or `nemotron_omni_embedder.safetensors` [cpp/builder/visualBuilder.cpp:124-127]()

**Sources**: [cpp/builder/llmBuilder.cpp:207-213](), [cpp/builder/visualBuilder.cpp:134-148]()

---

# Page: Python Export Pipeline

# Python Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Python Export Pipeline is the model preparation phase of TensorRT Edge-LLM, responsible for converting HuggingFace models into optimized ONNX format suitable for edge deployment. This document provides a high-level overview of the two-stage pipeline: quantization and ONNX export, utilizing both the legacy `tensorrt_edgellm` scripts and the recommended `llm_loader` AutoModel path.

For detailed information on specific stages and child pages:
- **Model Quantization**: Explain quantization options (FP8, NVFP4, INT4) and their usage with `tensorrt-edgellm-quantize-llm` and the experimental quantization module: see [Model Quantization](#3.1.1).
- **ONNX Export**: Detail the ONNX export process using `tensorrt-edgellm-export-llm`, the `llm_loader` AutoModel path, and supported model architectures: see [ONNX Export](#3.1.2).
- **Engine Building**: For subsequent steps converting ONNX into TensorRT engines, see [Engine Building](#3.2).

This pipeline runs on x86_64 Linux hosts with GPU during the development/preparation phase. The generated ONNX artifacts are then transferred to edge devices for engine building and inference.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:31-33](), [cpp/builder/builderUtils.h:97-102]()

---

## Pipeline Overview

The Python Export Pipeline transforms pretrained HuggingFace models into TensorRT-compatible ONNX format through a structured conversion process.

```mermaid
graph LR
    HF["HuggingFace Model<br/>(e.g., Qwen/Qwen3-0.6B)"]
    QUANT["tensorrt-edgellm-quantize-llm"]
    QUANTIZED["Quantized Checkpoint<br/>(safetensors)"]
    EXPORT["tensorrt-edgellm-export-llm"]
    ONNX["ONNX Models<br/>(model.onnx)"]
    BUILDER["builder::buildAndSerializeEngine"]
    
    HF -->|"download"| QUANT
    QUANT -->|"FP8/NVFP4/INT4"| QUANTIZED
    QUANTIZED -->|"model_dir"| EXPORT
    EXPORT -->|"graph surgery"| ONNX
    ONNX -->|"parsed by"| BUILDER
```

**Pipeline Stages:**

| Stage | Command / Loader | Input | Output | Purpose |
|-------|------------------|-------|--------|---------|
| **Quantization** | `tensorrt-edgellm-quantize-llm` | HuggingFace model directory | Quantized checkpoint directory | Apply precision reduction (FP8, NVFP4, INT4) using NVIDIA ModelOpt |
| **ONNX Export** | `tensorrt-edgellm-export-llm` / `llm_loader` | Quantized checkpoint directory | ONNX model files | Convert PyTorch model to ONNX with TensorRT-compatible graph structure |

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [cpp/builder/builderUtils.h:97-111]()

---

## Command-Line Interface

The pipeline is accessed through Python entry points installed as console scripts. These scripts facilitate the transition from HuggingFace space into the structured ONNX files required by the C++ `builder` utilities [cpp/builder/builderUtils.h:113-125]().

```mermaid
graph TB
    subgraph "Stage 1: Quantization"
        CMD1["tensorrt-edgellm-quantize-llm"]
        ARGS1["--model_dir<br/>--output_dir<br/>--quantization<br/>--dtype"]
        CMD1 --> ARGS1
    end
    
    subgraph "Stage 2: ONNX Export"
        CMD2["tensorrt-edgellm-export-llm"]
        ARGS2["--model_dir<br/>--output_dir<br/>--max_seq_len<br/>--max_batch_size"]
        CMD2 --> ARGS2
    end
    
    subgraph "C++ Engine Construction"
        CREATE["builder::createBuilderAndNetwork"]
        PARSE["builder::parseOnnxModel"]
        SERIAL["builder::buildAndSerializeEngine"]
        CREATE --> PARSE
        PARSE --> SERIAL
    end
    
    ARGS1 -->|"writes"| OUT1["quantized/model.safetensors"]
    ARGS2 -->|"writes"| OUT2["onnx_models/model.onnx"]
    OUT2 -->|"input to"| PARSE
```

**Typical Usage Example:**

```bash
# Stage 1: Quantize a HuggingFace model to FP8
tensorrt-edgellm-quantize-llm \
    --model_dir Qwen/Qwen3-0.6B \
    --output_dir ./quantized/qwen3-0.6b \
    --quantization fp8

# Stage 2: Export quantized model to ONNX
tensorrt-edgellm-export-llm \
    --model_dir ./quantized/qwen3-0.6b \
    --output_dir ./onnx_models/qwen3-0.6b
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [cpp/builder/builderUtils.cpp:97-111](), [cpp/builder/builderUtils.h:88-95]()

---

## Quantization Stage Summary

For detailed documentation on quantization options, calibration datasets, and the experimental quantization module, see [Model Quantization](#3.1.1).

The quantization stage applies precision reduction to model weights and activations using NVIDIA ModelOpt. The C++ builder supports these precisions by parsing metadata and applying specific workarounds for advanced formats like NVFP4 [cpp/builder/builderUtils.cpp:63-74]().

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-22](), [cpp/builder/builderUtils.cpp:70-74](), [cpp/builder/builderUtils.h:113-117]()

---

## ONNX Export Stage Summary

For detailed information on the ONNX export process, the `llm_loader` `AutoModel` path, and supported model architectures, see [ONNX Export](#3.1.2).

The ONNX export stage converts PyTorch models to ONNX format with TensorRT-specific optimizations. It handles complex graph structures, AttentionPlugin integration, and dynamic shape configurations validated via `checkOptimizationProfileDims` [cpp/builder/builderUtils.cpp:112-131]().

Sources: [cpp/builder/builderUtils.cpp:101-102](), [cpp/builder/builderUtils.cpp:141-152](), [cpp/builder/builderUtils.h:34-38]()

---

## Artifact Structure

The pipeline produces well-defined directory structures at each stage. The `builder` namespace utilities in the C++ SDK specifically look for these files during the engine build process.

**Stage 2 Output: ONNX Model Directory**

```
onnx_models/qwen3-0.6b/
├── model.onnx                 # Primary ONNX graph (parsed by parseOnnxModel)
├── config.json                # Model metadata (loaded via loadJsonConfig)
├── tokenizer.json             # Tokenizer config
└── [additional files]
```

**C++ SDK Interaction with Artifacts:**
- `builder::loadJsonConfig()`: Reads `config.json` to extract model parameters [cpp/builder/builderUtils.h:113-117]().
- `builder::parseOnnxModel()`: Loads `model.onnx` into the TensorRT network definition [cpp/builder/builderUtils.h:97-102]().
- `builder::saveConfigWithBuilderInfo()`: Saves the final configuration alongside the engine [cpp/builder/builderUtils.h:119-125]().
- `builder::applyCompileWorkarounds()`: Sets compilation configurations based on target precision and batch size [cpp/builder/builderUtils.cpp:52-86]().

Sources: [cpp/builder/builderUtils.cpp:101-102](), [cpp/builder/builderUtils.h:113-117](), [cpp/builder/builderUtils.h:119-125](), [cpp/builder/builderUtils.cpp:81-85]()

---

## System Requirements

The Python Export Pipeline has specific requirements distinct from the edge deployment targets.

| Requirement | Specification | Rationale |
|-------------|--------------|-----------|
| **CPU Architecture** | x86_64 | Required for ModelOpt and CUDA-based export tools |
| **Operating System** | Linux (Ubuntu 22.04+) | Native PyTorch and TensorRT support |
| **GPU** | NVIDIA (H100, A100, RTX 4090, etc.) | Required for quantization calibration |
| **Software** | Python 3.8+, PyTorch, Transformers, ModelOpt | Core export stack |

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:28-43]()

---

## Integration with Engine Building

The ONNX files produced by the export pipeline serve as input to the engine building process. The C++ `builder` utilities coordinate the transition from ONNX to a serialized TensorRT engine.

```mermaid
graph LR
    subgraph "Python Export"
        ONNX_DIR["onnx_models/"]
    end
    
    subgraph "cpp/builder/builderUtils.cpp"
        CW["applyCompileWorkarounds()"]
        CN["createBuilderAndNetwork()"]
        PAR["parseOnnxModel()"]
        BS["buildAndSerializeEngine()"]
        
        CW --> CN
        CN --> PAR
        PAR --> BS
    end
    
    ONNX_DIR -->|"file path to"| PAR
    BS -->|"writes"| ENGINE["llm.engine"]
```

**Workflow Integration:**
1. **Export**: Run Python scripts on an x86 host to generate the ONNX directory.
2. **Transfer**: Move the directory to the target edge platform.
3. **Build**: Use `buildAndSerializeEngine()` to generate the optimized engine file [cpp/builder/builderUtils.h:110-111]().

Sources: [cpp/builder/builderUtils.h:82-86](), [cpp/builder/builderUtils.h:88-95](), [cpp/builder/builderUtils.h:110-111]()

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the model quantization process in TensorRT-Edge-LLM, focusing on the Python-based `tensorrt-edgellm-quantize-llm` tool and supported precision formats. Quantization reduces model weight precision to enable efficient deployment on edge devices with constrained memory and compute resources.

The quantization step occurs before ONNX export in the Python export pipeline. It operates on HuggingFace model checkpoints and produces quantized model artifacts that are subsequently converted to ONNX format or read directly via the experimental ONNX-less loader path.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:36-44]()

## Overview

Model quantization converts high-precision floating-point weights (typically FP32 or FP16) to lower-precision representations (FP8, NVFP4, INT4) while preserving model accuracy. This process:

- **Reduces memory footprint**: Lower precision weights consume less GPU memory, enabling larger models or longer context lengths on edge devices.
- **Improves inference throughput**: Reduced data movement and specialized hardware instructions for low-precision arithmetic accelerate computation.
- **Maintains accuracy**: Calibration-based quantization schemes preserve model quality within acceptable bounds.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:36-44]()

## Quantization Pipeline Architecture

The following diagram maps the logical quantization flow to the Python ecosystem and the `tensorrt-edgellm-quantize-llm` tool components.

### Quantization Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        HF["HuggingFace Model Hub<br/>Llama, Qwen, Phi"]
        LOCAL["Local Model Directory<br/>Pre-downloaded Checkpoint"]
    end
    
    subgraph "tensorrt-edgellm-quantize-llm"
        LOAD["Model Loading<br/>transformers.AutoModel"]
        CALIB["Calibration<br/>ModelOpt Quantization"]
        QUANT_APPLY["Weight Quantization<br/>FP8/NVFP4/INT4"]
        SAVE["Save Quantized Model<br/>safetensors format"]
    end
    
    subgraph "Quantization Targets"
        WEIGHTS["Model Weights<br/>Linear layers"]
        LMHEAD["lm_head Quantization<br/>Optional FP8/NVFP4"]
        VIT["Vision Transformer<br/>Optional FP8 for VLMs"]
    end
    
    subgraph "Output"
        QMODEL["Quantized Model Directory<br/>quantized weights + config"]
    end
    
    HF --> LOAD
    LOCAL --> LOAD
    
    LOAD --> CALIB
    CALIB --> QUANT_APPLY
    
    QUANT_APPLY --> WEIGHTS
    QUANT_APPLY --> LMHEAD
    QUANT_APPLY --> VIT
    
    WEIGHTS --> SAVE
    LMHEAD --> SAVE
    VIT --> SAVE
    
    SAVE --> QMODEL
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

## Supported Quantization Formats

TensorRT-Edge-LLM supports multiple quantization formats optimized for NVIDIA edge platforms. While the Python pipeline handles the conversion, the C++ runtime `edgellmCore` manages these types via the `Tensor` class and `DataType` enumeration.

| Format | Bit Width | Description | Use Cases |
|--------|-----------|-------------|-----------|
| **FP16** | 16-bit | Half-precision floating point (baseline) | Default precision, no quantization step required |
| **FP8** | 8-bit | 8-bit floating point (E4M3 format) | Balanced accuracy/performance for LLMs and VLMs |
| **NVFP4** | 4-bit | NVIDIA proprietary 4-bit floating point | Maximum compression with acceptable accuracy |
| **INT4** | 4-bit | 4-bit integer quantization | Compatible with standard INT4 workflows |
| **INT4_GPTQ** | 4-bit | GPTQ-quantized 4-bit integer checkpoints | Pre-quantized models from GPTQ pipelines |
| **INT4_AWQ** | 4-bit | Activation-aware Weight Quantization | High accuracy 4-bit quantization for MoE models |

### Precision Format Details

**FP8 Quantization**
- Uses E4M3 (4-bit exponent, 3-bit mantissa) representation.
- In C++, this is represented by `nvinfer1::DataType::kFP8` [cpp/common/tensor.cpp:58-58]().
- Applied to both LLM backbone and `lm_head` components.
- Often used for Vision Transformers (VIT) in multimodal models to maintain visual feature quality.

**NVFP4 Quantization**
- NVIDIA proprietary 4-bit floating point format.
- Achieves higher compression ratios than FP8 with minimal accuracy loss.
- Supports `lm_head` quantization for additional memory savings.
- Represented in the C++ `Tensor` class as `nvinfer1::DataType::kFP4` (available in TRT 10.8+) [cpp/common/tensor.cpp:148-148]().
- **Workaround Note**: When building engines with NVFP4, the builder applies specific compiler flags like `-mlir:collective:fp4=off` to avoid miscompilation on certain platforms [cpp/builder/builderUtils.cpp:72-72]().

**INT4/INT4_GPTQ/INT4_AWQ Quantization**
- Standard 4-bit integer representation.
- `INT4_GPTQ` and `INT4_AWQ` support pre-quantized checkpoints.
- Handled in C++ via `nvinfer1::DataType::kINT4` [cpp/common/tensor.cpp:148-150]().
- Version 0.10.0 adds support for INT4 AWQ MoE models such as Gemma 4 26B-A4B and Qwen3-Omni 30B-A3B.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:42-43](), [cpp/common/tensor.cpp:58-62](), [cpp/common/tensor.cpp:147-154](), [cpp/builder/builderUtils.cpp:70-74]()

## The tensorrt-edgellm-quantize-llm Tool

### Command-Line Interface

The `tensorrt-edgellm-quantize-llm` command is the primary entry point for quantizing models. It leverages `nvidia-modelopt` for calibration and weight transformation.

**Basic Usage Pattern:**
```bash
tensorrt-edgellm-quantize-llm \
    --model_dir <MODEL_PATH> \
    --output_dir <OUTPUT_PATH> \
    --quantization <PRECISION>
```

### Example Commands

**Quantizing Qwen3 to FP8:**
```bash
tensorrt-edgellm-quantize-llm --model_dir Qwen/Qwen3-0.6B --output_dir ./quantized/qwen3-0.6b --quantization fp8
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-22]()

## Implementation Details: C++ Tensor Representation

While quantization logic resides in Python, the C++ runtime must handle the resulting tensors. The `trt_edgellm::rt::Tensor` class manages memory allocation and metadata for these quantized buffers.

### Runtime Data Type Handling
The `getTypeSize` utility function determines the memory footprint for various data types. Note that sub-byte types like `kINT4` and `kFP4` are handled as special cases in the constructor because they require packed storage that `getTypeSize` does not directly return a byte-size for in a standard linear layout.

| DataType | Size (Bytes) | Source |
| :--- | :--- | :--- |
| `kFLOAT` / `kINT32` | 4 | [cpp/common/tensor.cpp:45-50]() |
| `kHALF` / `kBF16` | 2 | [cpp/common/tensor.cpp:51-55]() |
| `kFP8` / `kINT8` | 1 | [cpp/common/tensor.cpp:58-63]() |

### System Entity Mapping: Python to C++

```mermaid
graph LR
    subgraph "Python (Quantization)"
        PQ["tensorrt-edgellm-quantize-llm"]
        MO["nvidia-modelopt"]
        ST["safetensors"]
    end
    
    subgraph "C++ (Runtime - edgellmCore)"
        TC["trt_edgellm::rt::Tensor"]
        CD["trt_edgellm::rt::Coords"]
        DT["nvinfer1::DataType"]
    end
    
    PQ -- "Exports" --> ST
    ST -- "Loaded as" --> TC
    MO -- "Determines" --> DT
    PQ -- "Calculates" --> CD
```

Sources: [cpp/common/tensor.h:221-222](), [cpp/common/tensor.cpp:35-72](), [cpp/common/tensor.cpp:144-175]()

## Output Format and Structure

The `tensorrt-edgellm-quantize-llm` tool produces a directory containing the quantized model in a format compatible with HuggingFace transformers:

```
output_dir/
├── model.safetensors           # Quantized weights in safetensors format
├── config.json                 # Model configuration with quantization metadata
├── tokenizer.json              # Tokenizer vocabulary and merges
├── tokenizer_config.json       # Tokenizer configuration
└── ...                         # Other metadata files
```

**Key Characteristics:**
- **safetensors format**: Used for efficient and secure weight serialization.
- **Quantization metadata**: Embedded in `config.json` to inform the downstream export process.
- **HuggingFace compatibility**: Output directory can be loaded using `transformers.AutoModel.from_pretrained()`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

## Quantization Dependencies

The quantization process requires specific Python library versions for correct operation on the x86 host:

| Library | Purpose |
|---------|---------|
| `nvidia-modelopt` | Core quantization engine providing algorithms for FP8/NVFP4/INT4. |
| `transformers` | HuggingFace model ecosystem integration for loading weights and configs. |
| `torch` | PyTorch backend used for model manipulation during quantization. |
| `onnx` | Required for validating and preparing the model for the export stage. |

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:36-43]()

## Quantization Process Flow

The following sequence diagram details the interaction between the user, the CLI tool, and external libraries.

```mermaid
sequenceDiagram
    participant User
    participant CLI as tensorrt-edgellm-quantize-llm
    participant ModelOpt as nvidia-modelopt
    participant HF as HuggingFace Hub
    participant FS as Filesystem
    
    User->>CLI: Execute quantization command
    CLI->>HF: Request model checkpoint
    HF->>CLI: Return model files
    CLI->>ModelOpt: Load model in FP32/FP16
    ModelOpt->>ModelOpt: Run calibration dataset
    ModelOpt->>ModelOpt: Compute quantization scales
    ModelOpt->>ModelOpt: Apply quantization to weights
    Note over ModelOpt: Quantize lm_head if specified
    Note over ModelOpt: Quantize VIT if VLM model
    ModelOpt->>CLI: Return quantized model
    CLI->>FS: Write model.safetensors
    CLI->>FS: Write config.json with metadata
    CLI->>FS: Copy tokenizer files
    FS->>User: Quantized model directory ready
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:42-43]()

---

# Page: ONNX Export

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the ONNX export process, the second stage in the Python Export Pipeline. It covers the `tensorrt-edgellm-export-llm` command-line tool, the underlying `llm_loader` `AutoModel` path, and supported model architectures, converting quantized HuggingFace models into ONNX format suitable for TensorRT engine building. This export step transforms PyTorch computational graphs into a standardized intermediate representation that the C++ builder can consume.

For information about the quantization step that precedes ONNX export, see [Model Quantization](3.1.1). For details on building TensorRT engines from the exported ONNX files, see [Engine Building](3.2).

**Key Responsibilities:**
- Convert quantized PyTorch checkpoints to ONNX format using `tensorrt-edgellm-export-llm`.
- Utilize the `llm_loader` `AutoModel` path for automatic model discovery and loading.
- Apply model-specific graph transformations and fusion.
- Register custom operators (`AttentionPlugin`) as torch custom ops.
- Generate metadata files describing model architecture and precision (`edgellm_config.json`).
- Support both text-only LLMs and vision-language multimodal models (VLMs).
- Handle file management and checkpoint mapping via `file_io` utilities.

**System Requirements:**
- x86-64 Linux host with NVIDIA GPU [.github/ISSUE_TEMPLATE/2_bug_report_export.md:31-33]()
- Python environment with PyTorch, Transformers, ModelOpt, and ONNX libraries [.github/ISSUE_TEMPLATE/2_bug_report_export.md:40-43]()
- Input: Quantized model directory (output from `tensorrt-edgellm-quantize-llm`) [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23]()
- Output: ONNX files and configuration metadata.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-43](), [cpp/common/fileUtils.cpp:29-62]()

---

## Export Pipeline Overview

The ONNX export process sits between model quantization and TensorRT engine building, translating PyTorch model structures into an ONNX representation via the `tensorrt-edgellm-export-llm` frontend and the `llm_loader` backend.

### Pipeline and Code Entity Mapping

"ONNX Export Pipeline Code Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI["tensorrt-edgellm-export-llm CLI"]
        LOADER["AutoModel Checkpoint Loader"]
        EXPORTER["ONNX Graph Exporter"]
    end
    
    subgraph "CodeEntitySpace"
        CLI_SCRIPT["tensorrt_edgellm.commands.export_llm"]
        MODEL_REGISTRY["tensorrt_edgellm.llm_loader.AutoModel"]
        FILE_IO["trt_edgellm::file_io::copyFile<br/>cpp/common/fileUtils.cpp:29-62"]
        SAFE_UTILS["safetensorsUtils<br/>cpp/common/safetensorsUtils.cpp:44-59"]
    end
    
    CLI --> CLI_SCRIPT
    LOADER --> MODEL_REGISTRY
    EXPORTER --> FILE_IO
    EXPORTER --> SAFE_UTILS
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [cpp/common/fileUtils.cpp:29-62]()

---

## Command-Line Interface and `tensorrt-edgellm-export-llm`

The `tensorrt-edgellm-export-llm` command exports quantized models to ONNX format. This tool is installed as a console script when installing the TensorRT-Edge-LLM Python package.

### Basic Usage

```bash
tensorrt-edgellm-export-llm \
    --model_dir ./quantized/qwen3-0.6b \
    --output_dir ./onnx_models/qwen3-0.6b
```

### Common Arguments

| Argument | Type | Description | Required |
|----------|------|-------------|----------|
| `--model_dir` | Path | Directory containing quantized model checkpoint | Yes |
| `--output_dir` | Path | Destination directory for ONNX files | Yes |
| `--max_seq_len` | Integer | Maximum sequence length for model export | No |
| `--batch_size` | Integer | Batch size for ONNX export (static shape) | No |

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:23]()

---

## The `llm_loader` AutoModel Path

The recommended path for loading and exporting models leverages `llm_loader`'s `AutoModel` registry. 

- **Automatic Dispatch:** `AutoModel.from_pretrained()` inspects `config.json` inside `--model_dir` to resolve the architecture class.
- **Weights Mapping:** Safetensors files are scanned via `safetensorsUtils` (`[cpp/common/safetensorsUtils.cpp:44-59]()`) to map weights directly into model layers.
- **Quantization Compatibility:** Works seamlessly with quantized weights produced by `tensorrt-edgellm-quantize-llm`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23](), [cpp/common/safetensorsUtils.cpp:44-59]()

---

## Supported Model Architectures

The export tool supports text-only LLMs and vision-language models (VLMs), mapping each family to specific loader registrations.

### Architecture Code Entity Mapping

"Supported Architectures Code Entity Mapping"
```mermaid
graph TD
    subgraph "ModelFamily"
        LLAMA["Llama Models"]
        QWEN["Qwen Models"]
        VLM["Vision-Language Models"]
    end
    
    subgraph "CodeEntities"
        LLAMA_REG["AutoModel.register_model<br/>LlamaForCausalLM"]
        QWEN_REG["AutoModel.register_model<br/>Qwen2ForCausalLM"]
        VLM_REG["AutoModel.register_model<br/>Qwen2VLForConditionalGeneration"]
        BUILD_UTILS["builderUtils<br/>cpp/builder/builderUtils.cpp:52-131"]
    end
    
    LLAMA --> LLAMA_REG
    QWEN --> QWEN_REG
    VLM --> VLM_REG
    LLAMA_REG --> BUILD_UTILS
    QWEN_REG --> BUILD_UTILS
    VLM_REG --> BUILD_UTILS
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23](), [cpp/builder/builderUtils.cpp:52-131]()

---

## Torch Custom Operators for TensorRT Plugins

A key architectural feature of the export pipeline is the use of torch custom operators to bridge PyTorch models and TensorRT custom layers.

### AttentionPlugin Custom Operator

The export process registers the `AttentionPlugin` as a torch custom operator, allowing it to be embedded directly in the ONNX graph during `torch.onnx.export()`.

### Code to Graph Mapping
"Torch Custom Op to ONNX Node Mapping"
```mermaid
graph TB
    subgraph "PyTorch Model"
        ATTN_LAYER["Attention Layer<br/>(torch.nn.Module)"]
    end
    
    subgraph "Export Process"
        CUSTOM_OP["Register Torch Custom Op<br/>(@torch.library.custom_op)"]
        ONNX_EXPORT["torch.onnx.export()"]
    end
    
    subgraph "ONNX Graph"
        CUSTOM_NODE["Custom Node<br/>(domain: trt.plugins)"]
        PLUGIN_ATTRS["Plugin Attributes<br/>(num_heads, head_size, etc.)"]
    end
    
    subgraph "TensorRT Engine Building"
        PLUGIN_REGISTRY["Plugin Registry<br/>(NvInfer_edgellm_plugin)"]
        ATTN_PLUGIN["AttentionPlugin<br/>(C++ implementation)"]
    end
    
    ATTN_LAYER --> CUSTOM_OP
    CUSTOM_OP --> ONNX_EXPORT
    ONNX_EXPORT --> CUSTOM_NODE
    CUSTOM_NODE --> PLUGIN_ATTRS
    PLUGIN_ATTRS --> PLUGIN_REGISTRY
    PLUGIN_REGISTRY --> ATTN_PLUGIN
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

---

## Technical Implementation Details

### Precision and Data Types
The export pipeline supports various data types for model weights and activations. These are mapped between safetensors strings and TensorRT `nvinfer1::DataType` during the export and loading process.

| Safetensors String | TensorRT DataType | File Mapping |
|--------------------|-------------------|--------------|
| `F32` | `kFLOAT` | [cpp/common/safetensorsUtils.cpp:48]() |
| `F16` | `kHALF` | [cpp/common/safetensorsUtils.cpp:49]() |
| `BF16` | `kBF16` | [cpp/common/safetensorsUtils.cpp:50]() |
| `F8_E4M3` | `kFP8` | [cpp/common/safetensorsUtils.cpp:56]() |
| `I32` | `kINT32` | [cpp/common/safetensorsUtils.cpp:54]() |

### Optimization Profile Configuration
During the export and subsequent build, optimization profiles are validated to ensure that `min <= opt <= max` for all dimensions. This is enforced by `checkOptimizationProfileDims` [cpp/builder/builderUtils.cpp:112-131]().

### Compile Workarounds
The builder utility `applyCompileWorkarounds` [cpp/builder/builderUtils.cpp:52-86]() applies specific environment flags to the TensorRT compiler to avoid miscompilations in specific compiler versions (e.g., TRT 10.13/10.14 dual-GEMM fusion) [cpp/builder/builderUtils.cpp:60-62]().

Sources: [cpp/common/safetensorsUtils.cpp:44-59](), [cpp/builder/builderUtils.cpp:52-131]()

---

## File Handling and Artifact Management

During export, specific artifacts (tokenizer files, config files) must be moved from the source directory to the export directory. This is handled by the `trt_edgellm::file_io` namespace.

### File Copy Implementation
The utility function `copyFile` [cpp/common/fileUtils.cpp:29-62]() ensures that artifacts are correctly placed for the subsequent C++ builder. It includes checks for path equivalence [cpp/common/fileUtils.cpp:40-43]() and uses `std::filesystem::copy_options::overwrite_existing` [cpp/common/fileUtils.cpp:46-47]() to handle updates.

Sources: [cpp/common/fileUtils.cpp:29-62](), [cpp/common/fileUtils.h:22-38]()

---

## Troubleshooting Export Issues

Common issues during ONNX export and their resolutions:

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Unsupported model architecture | Export fails with "model type not supported" | Verify model is in supported list |
| Missing quantization metadata | Export fails to detect quantization type | Ensure input directory contains output from `tensorrt-edgellm-quantize-llm` |
| ONNX version mismatch | Export succeeds but builder fails | Verify ONNX library version matches requirements |
| Out-of-memory during export | Process killed during large model export | Export on host with sufficient GPU memory |
| File IO Errors | "Error copying... - filesystem error" | Check disk space and permissions using `copyFile` logs [cpp/common/fileUtils.cpp:52-56]() |

### Debugging with Bug Report Template

When filing export-related issues, use the **Python Export Pipeline bug report template** [.github/ISSUE_TEMPLATE/2_bug_report_export.md:1-139](), which captures critical system information including:
- OS and CPU architecture [.github/ISSUE_TEMPLATE/2_bug_report_export.md:31-32]()
- GPU name and memory size [.github/ISSUE_TEMPLATE/2_bug_report_export.md:33-34]()
- Library versions (PyTorch, Transformers, ModelOpt, ONNX) [.github/ISSUE_TEMPLATE/2_bug_report_export.md:40-43]()
- Exact export command used [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:1-139](), [cpp/common/fileUtils.cpp:18-65](), [cpp/builder/builderUtils.cpp:52-86]()

---

# Page: Engine Building

# Engine Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/builder/builderUtils.cpp](cpp/builder/builderUtils.cpp)
- [cpp/builder/builderUtils.h](cpp/builder/builderUtils.h)

</details>



## Purpose and Scope

This document covers the TensorRT engine building process in TensorRT-Edge-LLM, which converts ONNX model files or direct checkpoints into optimized TensorRT engine files for inference on edge devices. Engine building bridges the Python export pipeline (see [Python Export Pipeline](#3.1)) and runtime inference execution (see [Running Inference](#3.3)).

The SDK supports two primary building paths:
1.  **Standard ONNX Path**: Uses specialized builder classes like `LLMBuilder` and `VisualBuilder` to parse ONNX models and compile them via the TensorRT C++ API.
2.  **Experimental ONNX-less Path**: Builds engines directly from model checkpoints using a C++-based model definition API (`NetworkModule`), bypassing the ONNX export step.

For detailed technical documentation, refer to the child pages:
*   [LLM Engine Builder](#3.2.1)
*   [Visual, Audio, and Action Engine Builders](#3.2.2)
*   [Experimental ONNX-less Builder](#3.2.3)

Sources: [cpp/builder/builderUtils.h:84-115]()

## Builder Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        TextModel["Text Language Models"]
        VisionModel["Vision and Multimodal Models"]
        AudioModel["Audio and Action Models"]
    end
    
    subgraph "Code Entity Space"
        LLMBuilderClass["LLMBuilder (cpp/builder/llmBuilder.h)"]
        VisualBuilderClass["VisualBuilder (cpp/builder/visualBuilder.h)"]
        BuilderUtils["builderUtils (cpp/builder/builderUtils.cpp)"]
        IBuilder["nvinfer1::IBuilder"]
        INetwork["nvinfer1::INetworkDefinition"]
        IParser["nvonnxparser::IParser"]
    end
    
    subgraph "Output Space"
        EngineFile["Serialized TensorRT Engine (.engine)"]
    end
    
    TextModel --> LLMBuilderClass
    VisionModel --> VisualBuilderClass
    AudioModel --> VisualBuilderClass
    
    LLMBuilderClass --> BuilderUtils
    VisualBuilderClass --> BuilderUtils
    
    BuilderUtils --> IBuilder
    BuilderUtils --> INetwork
    BuilderUtils --> IParser
    
    IBuilder --> EngineFile
    INetwork --> IBuilder
```

**Diagram: Builder Architecture Bridging Natural Language Space to Code Entity Space**

The builder infrastructure provides domain-specific classes to parse and compile neural network topologies into serialized TensorRT engines using underlying TensorRT core interfaces like `nvinfer1::IBuilder` and `nvinfer1::INetworkDefinition`.

Sources: [cpp/builder/builderUtils.h:84-115](), [cpp/builder/builderUtils.cpp:158-183]()

## LLM Engine Builder

The LLM engine builder coordinates text model compilation, including standard autoregressive models and speculative decoding configurations. It manages parameters such as batch sizes, sequence lengths, KV cache capacities, and speculative tree sizes via the `LLMBuilderConfig` structure. 

For complete implementation details, configuration options, and deep dives into the `LLMBuilder` class, see [LLM Engine Builder](#3.2.1).

Sources: [cpp/builder/builderUtils.h:41-80]()

## Visual, Audio, and Action Engine Builders

Specialized builders handle multimodal architectures. `VisualBuilder` manages vision encoders and Vision Transformer (ViT) integration. Dedicated builders also process audio models (such as Qwen3-ASR) and action/trajectory models, including Gemma4 unified audio/vision builders.

For detailed workflows and builder class definitions for non-text modalities, see [Visual, Audio, and Action Engine Builders](#3.2.2).

Sources: [cpp/builder/builderUtils.h:35-39]()

## Experimental ONNX-less Builder

The experimental ONNX-less builder path allows compiling models directly from native checkpoints without writing intermediate ONNX files. It exposes the `tensorrt-edgellm-build` CLI, `NetworkModule` model definitions, the `ops.functional` API, and a component registry.

For guidelines on adding new model families and utilizing the ONNX-less workflow, see [Experimental ONNX-less Builder](#3.2.3).

Sources: [cpp/builder/builderUtils.cpp:84-115]()

## Optimization Profiles

TensorRT engines require optimization profiles to handle dynamic input shapes during prefill and decode execution phases.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PrefillPhase["Prefill Phase (Variable Length Context)"]
        DecodePhase["Decode Phase (Single-Token Generation)"]
    end
    
    subgraph "Code Entity Space"
        CtxProfile["Context IOptimizationProfile"]
        GenProfile["Generation IOptimizationProfile"]
        SetProfileFn["setOptimizationProfile()"]
        CheckDimsFn["checkOptimizationProfileDims()"]
    end
    
    subgraph "TensorRT Runtime Space"
        EngineBinding["Dynamic Input Bindings (input_ids, kvcache)"]
    end
    
    PrefillPhase --> CtxProfile
    DecodePhase --> GenProfile
    
    CtxProfile --> SetProfileFn
    GenProfile --> SetProfileFn
    
    SetProfileFn --> CheckDimsFn
    CheckDimsFn --> EngineBinding
```

**Diagram: Optimization Profile Mapping to Runtime Phases and Code Entities**

Optimization profiles validate that dimension constraints satisfy `min <= opt <= max` using `checkOptimizationProfileDims` before being applied to TensorRT execution profiles via `setOptimizationProfile`.

Sources: [cpp/builder/builderUtils.cpp:119-159]()

## Build Utilities and Workarounds

The builder subsystem supplies shared utilities for configuration loading, network inspection, and compiler workarounds:

*   `applyCompileworkarounds()`: Manages compilation flags and workarounds via the `__LUNOWUD` environment variable for specific TensorRT versions and Blackwell architectures [cpp/builder/builderUtils.cpp:52-93]().
*   `createDims()`: Converts vector shape definitions into `nvinfer1::Dims` [cpp/builder/builderUtils.cpp:98-112]().
*   `buildAndSerializeEngine()`: Handles the high-level compilation and serialization of the TensorRT engine file [cpp/builder/builderUtils.h:113-115]().

Sources: [cpp/builder/builderUtils.cpp:52-115](), [cpp/builder/builderUtils.h:40-115]()

---

# Page: LLM Engine Builder

# LLM Engine Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/builder/llmBuilder.cpp](cpp/builder/llmBuilder.cpp)
- [cpp/builder/llmBuilder.h](cpp/builder/llmBuilder.h)

</details>



## Purpose and Scope

The LLM Engine Builder component is responsible for converting ONNX-exported language models into optimized TensorRT engines (`.engine`) for high-performance inference on NVIDIA edge platforms. This page covers the `LLMBuilder` class, configuration parameters via `LLMBuilderConfig`, dynamic optimization profile setup for prefill and decode phases, and support for specialized architectures such as speculative decoding (EAGLE3, MTP, DFlash, DSpark, Gemma4 MTP), multimodal features, LoRA adaptation, and paged KV-cache configurations.

**Sources:** [cpp/builder/llmBuilder.cpp:1-120](), [cpp/builder/llmBuilder.h:41-162]()

---

## LLMBuilder Class Overview

The `LLMBuilder` class orchestrates the complete engine building pipeline. It ingests an ONNX export directory containing model weights, configuration files, and tokenizer definitions, parses the network, configures TensorRT builder options, constructs multi-phase optimization profiles, and serializes the optimized engine artifact.

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputModel[""ONNX Export Directory""] --> BuilderOrchestration[""Engine Builder Pipeline""]
        BuilderOrchestration --> OutputEngine[""Optimized TensorRT Engine Artifact""]
    end

    subgraph "Code Entity Space"
        Dir[""cpp/builder/llmBuilder.cpp""[LLMBuilder::build()]] --> Parser[""nvonnxparser::IParser""]
        Parser --> Builder[""nvinfer1::IBuilder""]
        Builder --> Config[""nvinfer1::IBuilderConfig""]
        Config --> Serializer[""LLMBuilder::buildAndSerializeEngine()""]
    end

    InputModel -.-> Dir
    BuilderOrchestration -.-> Serializer
    Serializer -.-> OutputEngine
```
*Diagram 1: Bridging the ONNX directory and TensorRT engine generation to code entities.*

**Sources:** [cpp/builder/llmBuilder.cpp:121-261](), [cpp/builder/llmBuilder.h:176-218]()

---

## LLMBuilderConfig Structure

The `LLMBuilderConfig` structure [cpp/builder/llmBuilder.h:76-162]() defines all parameters governing engine optimization profiles, batch sizes, sequence limits, and tree sizes for speculative decoding.

| Configuration Field | Type | Description |
|---------------------|------|-------------|
| `maxBatchSize` | `int64_t` | Maximum number of concurrent sequences processed by the engine |
| `maxInputLen` | `int64_t` | Maximum input sequence length for prefill phase |
| `maxKVCacheCapacity` | `int64_t` | Maximum KV cache sequence capacity per sequence |
| `maxKVPoolPages` | `int64_t` | Exact physical K-page count for the engine's KV pool (0 selects minimum active pages) |
| `specBase` | `bool` | Flag indicating whether the engine is a speculative-decoding base model |
| `specDraft` | `bool` | Flag indicating whether the engine is a speculative-decoding draft model |
| `maxDraftTreeSize` | `int64_t` | Maximum token verification or draft generation tree size |
| `maxVerifyTreeSize` | `int64_t` | Maximum token verification tree size for base models |
| `maxLoraRank` | `int64_t` | Maximum LoRA rank (0 disables LoRA support) |
| `profilingDetailed` | `bool` | Enables detailed profiling verbosity for layer extraction |

Helper methods on `LLMBuilderConfig` include `resolvedRoleQueryLength()` [cpp/builder/llmBuilder.h:94-114](), `checkedPhysicalTokens()` [cpp/builder/llmBuilder.h:121-130](), and ragged profile range generators (`raggedPrefillProfileRange`, `raggedDecodeProfileRange`) [cpp/builder/llmBuilder.h:137-152]() that compute tensor dimensions for entry-padded compatibility backends.

**Sources:** [cpp/builder/llmBuilder.h:76-162]()

---

## Build Process Flow

The execution flow within `LLMBuilder::build()` [cpp/builder/llmBuilder.cpp:121-261]() coordinates multiple setup and compilation stages:

```mermaid
graph TD
    Start[""LLMBuilder::build()""] --> Workarounds[""applyCompileWorkarounds()<br/>cpp/builder/builderUtils.cpp""]
    Workarounds --> LoadPlugin[""loadEdgellmPluginLib()<br/>cpp/common/trtUtils.h""]
    LoadPlugin --> ParseConfig[""LLMBuilder::parseConfig()<br/>cpp/builder/llmBuilder.cpp:328""]
    ParseConfig --> CreateBuilder[""LLMBuilder::createBuilderAndNetwork()<br/>cpp/builder/llmBuilder.cpp:408""]
    CreateBuilder --> ParseOnnx[""LLMBuilder::parseOnnxModel()<br/>cpp/builder/llmBuilder.cpp:428""]
    ParseOnnx --> CreateConfig[""LLMBuilder::createBuilderConfig()<br/>cpp/builder/llmBuilder.cpp:441""]
    CreateConfig --> SetupProfiles[""LLMBuilder::setupLLMOptimizationProfiles()<br/>cpp/builder/llmBuilder.cpp:484""]
    SetupProfiles --> BuildEngine[""LLMBuilder::buildAndSerializeEngine()<br/>cpp/builder/llmBuilder.cpp:253""]
    BuildEngine --> CopyArtifacts[""copyConfig() & copyTokenizerFiles()<br/>cpp/builder/llmBuilder.cpp:278""]
    CopyArtifacts --> End[""Engine Artifacts Ready""]
```

Depending on the `engine_role` property in `config.json`, the output engine is named `eagle_base.engine`, `eagle_draft.engine`, `mtp_base.engine`, or defaults to `llm.engine`.

**Sources:** [cpp/builder/llmBuilder.cpp:121-283]()

---

## Configuration Parsing

`LLMBuilder::parseConfig()` [cpp/builder/llmBuilder.cpp:328-406]() reads model parameters from `config.json`. It identifies architectural traits, KV head counts, hidden dimensions, rotary embedding dimensions, and checks support for speculative decoding variants such as `mtp`, `eagle3`, `dflash`, `dspark`, and `gemma4_mtp`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        JsonConfig[""Model config.json""[Architecture & Hyperparameters]] --> ParseLogic[""Config Parser Logic""]
        ParseLogic --> ExtractedDims[""Engine Tensor Dimensions""[HiddenSize, KVHeads, RotaryDim]]
    end

    subgraph "Code Entity Space"
        File[""cpp/builder/llmBuilder.cpp""[LLMBuilder::parseConfig()]] --> Extract[""json::value() extraction""]
        Extract --> Members[""mHiddenSize, mNumKVHeads, mHeadSize, mRotaryDim, mNbKVCacheInputs""]
    end

    JsonConfig -.-> File
    ParseLogic -.-> Extract
    ExtractedDims -.-> Members
```
*Diagram 2: Mapping configuration parsing to internal member variables.*

**Sources:** [cpp/builder/llmBuilder.cpp:328-406]()

---

## Optimization Profiles

TensorRT optimization profiles define minimum, optimum, and maximum bounds for dynamic inputs. `LLMBuilder::setupLLMOptimizationProfiles()` [cpp/builder/llmBuilder.cpp:484-533]() instantiates two primary profiles: a **Context Profile** for prefill processing and a **Generation Profile** for token-by-token decoding.

```mermaid
graph TB
    Setup[""LLMBuilder::setupLLMOptimizationProfiles()<br/>cpp/builder/llmBuilder.cpp:484""] --> Common[""setupCommonProfiles()<br/>cpp/builder/llmBuilder.cpp:535""]
    Common --> Vanilla[""setupVanillaProfiles()<br/>cpp/builder/llmBuilder.cpp:569""]
    Common --> Spec[""setupSpeculativeProfiles()<br/>cpp/builder/llmBuilder.cpp:592""]
    Vanilla --> VLM[""setupVLMProfiles()<br/>cpp/builder/llmBuilder.cpp:698""]
    Spec --> VLM
    VLM --> Lora[""setupLoraProfiles()<br/>cpp/builder/llmBuilder.cpp:756""]
    Lora --> KVCache[""setupKVCacheProfiles()<br/>cpp/builder/llmBuilder.cpp:838""]
```

### Common Profiles
Configures shared inputs such as context lengths (`kContextLengths`), RoPE cosine/sine tables (`kRopeCosSin`), and KV cache start indices (`kKVCacheStartIndex`) [cpp/builder/llmBuilder.cpp:535-567]().

### Vanilla and Speculative Profiles
- **Vanilla**: Configures `kInputIds` and `kLastTokenIds` for standard autoregressive generation [cpp/builder/llmBuilder.cpp:569-590]().
- **Speculative**: Configures tree verification inputs (`maxVerifyTreeSize`) for base models and draft generation inputs (`maxDraftTreeSize`) for draft models under EAGLE3, MTP, DFlash, and DSpark architectures [cpp/builder/llmBuilder.cpp:592-696]().

### VLM, LoRA, and KV Cache Profiles
- **VLM**: Detects image embeddings (`image_embeds`) and deepstack features (`deepstack_features_*`) for vision-language models [cpp/builder/llmBuilder.cpp:698-754]().
- **LoRA**: Parses `lora_A_*` and `lora_B_*` inputs and bounds ranks up to `maxLoraRank` [cpp/builder/llmBuilder.cpp:756-836]().
- **KV Cache**: Iterates through layer count `mNbKVCacheInputs` to bind `past_key_value_{i}_input` tensors with shape `[batch_size, 2, num_kv_heads, kv_cache_length, head_size]` [cpp/builder/llmBuilder.cpp:838-860]().

**Sources:** [cpp/builder/llmBuilder.cpp:484-860]()

---

# Page: Visual, Audio, and Action Engine Builders

# Visual, Audio, and Action Engine Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/builder/actionBuilder.cpp](cpp/builder/actionBuilder.cpp)
- [cpp/builder/actionBuilder.h](cpp/builder/actionBuilder.h)
- [cpp/builder/audioBuilder.cpp](cpp/builder/audioBuilder.cpp)
- [cpp/builder/audioBuilder.h](cpp/builder/audioBuilder.h)
- [cpp/builder/visualBuilder.cpp](cpp/builder/visualBuilder.cpp)
- [cpp/builder/visualBuilder.h](cpp/builder/visualBuilder.h)

</details>



## Purpose and Scope

The **Visual, Audio, and Action Engine Builders** are a suite of specialized builder classes in the `edgellmBuilder` library responsible for converting ONNX models of non-text modalities into optimized TensorRT engines. This includes `VisualBuilder` [cpp/builder/visualBuilder.h:103]() for vision encoders (Vision Transformers), `AudioBuilder` [cpp/builder/audioBuilder.h:81]() for audio encoders, speech synthesis (`Code2Wav`), and ASR decoders, and `ActionBuilder` [cpp/builder/actionBuilder.h:87]() for robotics trajectory models. These builders handle modality-specific optimization profiles, dynamic shape ranges, and specialized weight management (e.g., Grid Newline projections). Starting in version 0.9.x, these builders support unified multimodal models like **Gemma 4** which feature encoder-free framed-PCM audio and position-aware visual pooling. Version 0.10.0 adds support for **Nemotron-3.5-ASR** RNN-T step engines [cpp/builder/audioBuilder.h:71]().

**Sources:** [cpp/builder/visualBuilder.cpp:44-148](), [cpp/builder/audioBuilder.cpp:97-227](), [cpp/builder/actionBuilder.cpp:40-102]()

---

## Architectural Overview

The builders follow a consistent factory-like pattern: they parse a `config.json`, determine the specific model architecture (e.g., Qwen-VL vs InternVL), set up TensorRT optimization profiles for dynamic inputs via `setupVisualOptimizationProfile()` [cpp/builder/visualBuilder.cpp:142](), `setupAudioEncoderProfile()` [cpp/builder/audioBuilder.cpp:145](), or `setupActionOptimizationProfile()` [cpp/builder/actionBuilder.cpp:148](), and serialize the resulting engine using `buildAndSerializeEngine()` [cpp/builder/visualBuilder.cpp:136]().

### Builder Entity Mapping (Natural Language to Code Entity Space)

The following diagram bridges natural language model categories to code entities (`VisualBuilder`, `AudioBuilder`, `ActionBuilder`) and their corresponding C++ classes, methods, and output artifacts.

```mermaid
graph TD
    subgraph "Code Entity Space: Builders"
        VB["VisualBuilder<br/>cpp/builder/visualBuilder.h"]
        AB["AudioBuilder<br/>cpp/builder/audioBuilder.h"]
        ACB["ActionBuilder<br/>cpp/builder/actionBuilder.h"]
    end

    subgraph "Internal Types & Methods"
        VT["multimodal::ModelType<br/>cpp/builder/visualBuilder.cpp"]
        AT["AudioBuildType<br/>cpp/builder/audioBuilder.h"]
        ACT["ActionBuilderConfig<br/>cpp/builder/actionBuilder.h"]
    end

    subgraph "Output Artifacts"
        VE["visual.engine"]
        AE["audio_encoder.engine<br/>code2wav.engine<br/>rnnt_step.engine"]
        ACE["action.engine"]
    end

    VB -->|"uses"| VT
    VB -->|"builds"| VE
    
    AB -->|"uses"| AT
    AB -->|"builds"| AE
    
    ACB -->|"defines"| ACT
    ACB -->|"builds"| ACE
```

**Sources:** [cpp/builder/visualBuilder.h:103-143](), [cpp/builder/audioBuilder.h:65-104](), [cpp/builder/actionBuilder.h:37-107]()

---

## VisualBuilder

The `VisualBuilder` constructs engines for Vision Transformers (ViT) used in Vision-Language Models (VLMs) [cpp/builder/visualBuilder.h:100](). It supports dynamic image resolutions by configuring spatial dimensions based on image tokens [cpp/builder/visualBuilder.h:41]().

### Supported Visual Models
| Model Type | Enum | Strategy |
| :--- | :--- | :--- |
| **Qwen2/2.5/3-VL** | `QWEN2_VL`, etc. | Dynamic HW patches with spatial merging [cpp/builder/visualBuilder.cpp:244-272]() |
| **InternVL / Phi-4MM** | `INTERNVL`, `PHI4MM` | Fixed-size block batching (256 tokens/block) [cpp/builder/visualBuilder.cpp:274-278]() |
| **Nemotron-Omni** | `NEMOTRON_OMNI_VISION_ENCODER` | RADIO vision encoder with dynamic tile batching [cpp/builder/visualBuilder.cpp:211-227]() |
| **Gemma4 Unified** | `GEMMA4_UNIFIED_VISION` | Ragged patch, position-id, and position-aware pooling [cpp/builder/visualBuilder.cpp:229-242]() |
| **Cosmos3 Edge** | `COSMOS3_EDGE_VISION_ENCODER` | Specialized ViT for Cosmos3 reasoning models [cpp/builder/visualBuilder.cpp:237-242]() |

### Build Flow & Optimization
The `VisualBuilder::build()` method [cpp/builder/visualBuilder.cpp:44-148]() orchestrates:
1. **Config Parsing**: Detects `model_type` from `vision_config` or top-level JSON via `parseConfig()` [cpp/builder/visualBuilder.cpp:150-179]().
2. **Profile Setup**: 
    - **Qwen**: Sets up `visual_input`, `rotary_pos_emb`, and `attention_mask`. Qwen2.5/3 include window attention masks and fast position embeddings [cpp/builder/visualBuilder.cpp:300-382]().
    - **Gemma4**: Configures ragged patches and `pos_ids` for position-aware pooling [cpp/builder/visualBuilder.cpp:424-468]().
    - **InternVL/Phi-4MM**: Validates that `min/maxImageTokens` are multiples of 256 [cpp/builder/visualBuilder.cpp:387-395]().
3. **Weight Management**: For **Phi-4MM** and **Nemotron-Omni**, it copies required weight files (e.g., `phi4mm_gn_proj.safetensors`, `nemotron_omni_embedder.safetensors`) to the engine directory [cpp/builder/visualBuilder.cpp:114-133]().

**Sources:** [cpp/builder/visualBuilder.cpp:44-148](), [cpp/builder/visualBuilder.h:39-98]()

---

## AudioBuilder

The `AudioBuilder` handles three distinct audio-related tasks: encoding raw audio features, synthesizing speech from codes (`Code2Wav`), and RNN-T decoding for ASR [cpp/builder/audioBuilder.h:66-72]().

### Audio Build Types
The builder auto-detects the task based on the presence of specific config keys in `config.json` [cpp/builder/audioBuilder.cpp:254-276]().

| Task | Build Type | Output Engine |
| :--- | :--- | :--- |
| **Audio Encoding** | `AUDIO_ENCODER` | `audio_encoder.engine` [cpp/builder/audioBuilder.cpp:133]() |
| **Speech Synthesis** | `CODE2WAV` | `code2wav.engine` [cpp/builder/audioBuilder.cpp:139]() |
| **RNN-T ASR Step** | `RNNT_DECODER` | `rnnt_step.engine` [cpp/builder/audioBuilder.cpp:145]() |

### Optimization Profiles
- **Audio Encoder**: Configures dynamic time steps (`minTimeSteps`, `maxTimeSteps`) [cpp/builder/audioBuilder.h:42-43](). For **Gemma4 Unified**, it supports encoder-free framed-PCM inputs [cpp/builder/audioBuilder.cpp:307-327](), [cpp/builder/audioBuilder.cpp:427-451]().
- **Code2Wav**: Configures dynamic code lengths (`minCodeLen`, `optCodeLen`, `maxCodeLen`) for the generator, used in Qwen3-Omni [cpp/builder/audioBuilder.cpp:333-351]().
- **RNN-T Decoder**: Uses fully static I/O for single decode steps (`RNNT_DECODER`), requiring no optimization profile [cpp/builder/audioBuilder.cpp:180-186]().

**Sources:** [cpp/builder/audioBuilder.cpp:128-153](), [cpp/builder/audioBuilder.h:39-72]()

---

## ActionBuilder

The `ActionBuilder` is designed for robotics and trajectory models, specifically supporting the **Alpamayo 1** architecture [cpp/builder/actionBuilder.h:36](). These models utilize diffusion-based trajectory generation.

### Key Configuration Parameters
The builder extracts specific architecture parameters from `config.json` via `parseConfig()` [cpp/builder/actionBuilder.cpp:104-146]():
- `num_hidden_layers`: Number of transformer layers [cpp/builder/actionBuilder.cpp:117]().
- `num_key_value_heads`: Head count for KV cache [cpp/builder/actionBuilder.cpp:124]().
- `n_diffusion_tokens`: Number of waypoints in the trajectory [cpp/builder/actionBuilder.cpp:138]().

### Optimization Profile Setup
`ActionBuilder::setupActionOptimizationProfile()` [cpp/builder/actionBuilder.cpp:148-208]() configures:
- **Noise Trajectory**: `[batch, num_diffusion_tokens, 2]` for 2D waypoint coordinates [cpp/builder/actionBuilder.cpp:158]().
- **KV Cache**: Dynamic batching for `k_cache` and `v_cache` across all layers. It infers `maxKVCacheCapacity` directly from the ONNX input dimensions [cpp/builder/actionBuilder.cpp:175-189]().

**Sources:** [cpp/builder/actionBuilder.cpp:32-102](), [cpp/builder/actionBuilder.h:37-82]()

---

## Engine Building Data Flow

The following diagram bridges the exported ONNX file entities to the C++ builder execution pipeline functions and resulting runtime engines.

```mermaid
graph LR
    subgraph "Input Artifacts"
        ONNX["model.onnx"]
        JSON["config.json"]
        SAFTE["*.safetensors"]
    end

    subgraph "Code Entity Space: Builder Methods"
        direction TB
        PARSE["parseConfig()<br/>cpp/builder/visualBuilder.cpp"]
        PROF["setupOptimizationProfile()<br/>cpp/builder/audioBuilder.cpp"]
        SERIAL["buildAndSerializeEngine()<br/>cpp/builder/actionBuilder.cpp"]
    end

    subgraph "Runtime Engines"
        V_ENG["visual.engine"]
        A_ENG["audio_encoder.engine"]
        ACT_ENG["action.engine"]
    end

    ONNX --> PARSE
    JSON --> PARSE
    PARSE --> PROF
    PROF --> SERIAL
    SERIAL --> V_ENG
    SERIAL --> A_ENG
    SERIAL --> ACT_ENG
    SAFTE -.->|"copied by VisualBuilder"| V_ENG
```

**Sources:** [cpp/builder/visualBuilder.cpp:44-148](), [cpp/builder/audioBuilder.cpp:97-227](), [cpp/builder/actionBuilder.cpp:40-102]()

---

## Shared Builder Utilities

All modality builders utilize common helper functions defined in `builderUtils.h` and `trtUtils.h`:

- **`loadEdgellmPluginLib()`**: Dynamically loads custom TensorRT plugins (e.g., `AttentionPlugin`, `ViTAttentionPlugin`, `Gemma4AudioAttentionPlugin`) required for inference [cpp/builder/visualBuilder.cpp:47]().
- **`createBuilderAndNetwork()`**: Initializes the `nvinfer1::IBuilder` and `nvinfer1::INetworkDefinition` [cpp/builder/visualBuilder.cpp:65]().
- **`parseOnnxModel()`**: Invokes the TensorRT ONNX parser to populate the network from the `.onnx` file [cpp/builder/visualBuilder.cpp:73]().
- **`buildAndSerializeEngine()`**: Performs the heavy-duty TensorRT compilation and writes the `.engine` file to disk [cpp/builder/visualBuilder.cpp:135]().

**Sources:** [cpp/builder/visualBuilder.cpp:44-83](), [cpp/builder/audioBuilder.cpp:100-123](), [cpp/builder/actionBuilder.cpp:42-62]()

---

# Page: Experimental ONNX-less Builder

# Experimental ONNX-less Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/builder/builderUtils.cpp](cpp/builder/builderUtils.cpp)

</details>



The **Experimental ONNX-less Builder** is a direct checkpoint-to-engine compilation path introduced in version 0.10.0. It bypasses the traditional ONNX export step, allowing for faster iterations, lower memory overhead during builds, and tighter integration with the `ops.functional` API. This workflow is centered around the `tensorrt-edgellm-build` CLI, the `NetworkModule` abstraction, and underlying C++ builder utility functions implemented in `cpp/builder/builderUtils.cpp` [cpp/builder/builderUtils.cpp:31-33]().

## Overview and Data Flow

In the standard workflow, models are exported to ONNX before being consumed by the TensorRT builder. The ONNX-less path allows the builder to directly instantiate a model definition in Python using the functional API and populate weights from checkpoints.

### Direct Build Pipeline
The following diagram illustrates the transition from raw checkpoints to a finalized TensorRT engine without intermediate ONNX files.

**Diagram: ONNX-less Build Sequence**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Weights & Config"]
        B["Build Command"]
    end

    subgraph "CodeEntitySpace"
        C["llm_loader.AutoModel"]
        D["builder.NetworkModule"]
        E["ops.functional API"]
        F["tensorrt-edgellm-build CLI"]
        G["LLMBuilder (C++)"]
    end

    A --> C
    B --> F
    F --> C
    C --> D
    D --> E
    E --> G
    G --> H["TRT Engine (.engine)"]
```
Sources: [cpp/builder/builderUtils.cpp:31-93]()

## Key Components

### 1. `tensorrt-edgellm-build` CLI
This is the primary entry point for the experimental builder. It coordinates the model loading, network definition, and engine optimization process. It utilizes the `llm_loader` to parse model configurations and dispatch to the correct architecture implementation.

### 2. `NetworkModule` and `ops.functional`
The `NetworkModule` acts as a container for the model's computational graph. Instead of parsing an ONNX graph, it uses a functional API (`ops.functional`) to define layers directly as TensorRT network layers. This allows for:
* **Direct Plugin Insertion:** Seamlessly injecting plugins like `AttentionPlugin` or `MambaPlugin` without ONNX Intermediate Representation (OIR) matching.
* **Quantization Awareness:** Applying precision logic (FP8, NVFP4, INT4) during the graph construction phase.

### 3. Component Registry
The builder leverages a registry system similar to `llm_loader.AutoModel`. When a model family is specified, the builder looks up the corresponding `NetworkModule` implementation to construct the engine.

Sources: [cpp/builder/builderUtils.cpp:95-159]()

## C++ Builder Utilities and Compilation Workarounds

The underlying engine build process relies on robust C++ helper routines defined in `cpp/builder/builderUtils.cpp` [cpp/builder/builderUtils.cpp:31-33]() to handle version-specific compiler flags, dimension conversions, and optimization profile constraints.

### Key Functions
* `applyCompileWorkarounds()`: Automatically detects TensorRT version parameters (e.g., TRT 10 vs TRT 11) and GPU SM targets (such as Blackwell SM 100+) to configure environment flags like `__LUNOWUD` (e.g., disabling dual-GEMM fusions or adjusting CUDA tile quantization rules) [cpp/builder/builderUtils.cpp:52-93]().
* `createDims()`: Converts a standard vector of shape values into TensorRT `nvinfer1::Dims`, throwing an error if bounds exceed `nvinfer1::Dims::MAX_DIMS` [cpp/builder/builderUtils.cpp:98-112]().
* `setOptimizationProfile()`: Validates that minimum, optimal, and maximum profiles obey `min <= opt <= max` across all dimensions before attaching them to the builder profile [cpp/builder/builderUtils.cpp:119-159]().

Sources: [cpp/builder/builderUtils.cpp:37-159]()

## Implementation Details

### CuTe DSL Integration
The ONNX-less builder is tightly coupled with the **CuTe DSL** unified kernel library. During the build process, the builder identifies the target architecture and links the optimized kernel artifacts.

| Feature | Description |
| :--- | :--- |
| **Artifact Tag** | Auto-selected based on `EMBEDDED_TARGET` (e.g., `jetson-orin` -> `sm_87`). |
| **Kernel Groups** | Configurable via `ENABLE_CUTE_DSL` (e.g., `fmha`, `gdn`, `f16_moe`). |
| **Direct Linking** | The builder links generated static/dynamic archives directly into the runtime environment. |

### Mapping System Names to Code Entities
The following diagram maps high-level build concepts to specific C++ utility and configuration code entities.

**Diagram: Build System Mapping**
```mermaid
graph LR
    subgraph "SystemNames"
        ARCH["Target Architecture"]
        KERNELS["Kernel Selection"]
        BUILDER["Build Entry & Workarounds"]
    end

    subgraph "CodeEntities"
        TAG["CUTE_DSL_ARTIFACT_TAG"]
        ENABLE["ENABLE_CUTE_DSL"]
        CLI["tensorrt-edgellm-build"]
        WRKARND["applyCompileWorkarounds"]
    end

    ARCH -- "maps to" --> TAG
    KERNELS -- "controlled by" --> ENABLE
    BUILDER -- "invokes" --> CLI
    CLI -- "applies" --> WRKARND
```
Sources: [cpp/builder/builderUtils.cpp:52-93]()

## Adding a New Model Family

To support a new model family in the ONNX-less builder:
1. **Define the Network:** Create a new class inheriting from `NetworkModule` in the `experimental/builder` directory.
2. **Implement Layers:** Use `ops.functional` to define model blocks (e.g., `Attention`, `RMSNorm`) and map shapes using `createDims()`.
3. **Register the Model:** Add the model family to the builder registry, associating it with the new `NetworkModule`.
4. **Configure Precision & Workarounds:** Define how checkpoint weights map to layers, integrating with `applyCompileWorkarounds()` if target-specific compiler tweaks are necessary.
5. **Verify with CuTe DSL:** Ensure required compute kernels are enabled via CMake flags.

Sources: [cpp/builder/builderUtils.cpp:37-159]()

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the inference execution phase using the `llm_inference` executable, which is the primary entry point for running LLM and VLM inference on edge devices. This page covers command-line usage, JSON input/output formats, runtime configuration options, and the internal execution workflow.

For information about building TensorRT engines before inference, see [Engine Building](#3.2). For details on the underlying runtime architecture and components, see [Runtime Components](#4.3).

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:22-27]()

---

## llm_inference Executable Overview

The `llm_inference` executable is the unified interface for executing inference on TensorRT engines created by `llm_build`. It accepts JSON-formatted inputs and produces JSON-formatted outputs, supporting both text-only (LLM) and multimodal (VLM) workloads.

### Command-Line Interface

```bash
./build/examples/llm/llm_inference \
  --engineDir <path_to_engine_directory> \
  --inputFile <path_to_input.json> \
  --outputFile <path_to_output.json>
```

| Argument | Required | Description |
|----------|----------|-------------|
| `--engineDir` | Yes | Directory containing TensorRT engine files and configuration |
| `--inputFile` | Yes | Path to JSON file containing inference requests |
| `--outputFile` | Yes | Path to JSON file for inference results |

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:24-27]()

---

## System Architecture

The following diagram bridges natural language system concepts to code entity space, illustrating how `llm_inference` integrates with runtime classes, files, and binding definitions.

### Inference Component Integration (Code Entity Mapping)
```mermaid
graph TB
    subgraph "Natural Language Space"
        INPUT["User Request File"]
        EXEC["Inference Executable"]
        CONFIG_SYS["Configuration Parser"]
        ENGINE_SYS["TensorRT Engine Runtime"]
    end

    subgraph "Code Entity Space"
        INPUT_JSON["input.json"]
        EXE_FILE["examples/llm/llm_inference.cpp"]
        CONFIG_PARSER["nlohmann::json / cpp/common/"]
        RUN_EXEC["trt_edgellm::runtime::EngineExecutor"]
        TOK_CLS["trt_edgellm::tokenizer::Tokenizer"]
        TENSOR_CLS["trt_edgellm::core::Tensor"]
        BIND_NS["trt_edgellm::common::bindingNames"]
    end

    INPUT --> INPUT_JSON
    EXEC --> EXE_FILE
    CONFIG_SYS --> CONFIG_PARSER
    ENGINE_SYS --> RUN_EXEC

    EXE_FILE --> CONFIG_PARSER
    CONFIG_PARSER --> RUN_EXEC
    RUN_EXEC --> TOK_CLS
    RUN_EXEC --> TENSOR_CLS
    TENSOR_CLS -.manages buffers.-> BIND_NS
```

Sources: [cpp/builder/llmBuilder.cpp:20-25](), [cpp/builder/llmBuilder.cpp:47-49](), [cpp/common/bindingNames.h:44-73](), [cpp/common/bindingNames.h:150-150]()

---

## JSON Input Format

The `llm_inference` executable expects a JSON file containing one or more inference requests. The structure varies based on whether you're running text-only (LLM) or multimodal (VLM) inference.

### Text-Only (LLM) Input Structure

```json
{
  "requests": [
    {
      "prompt": "What is the capital of France?",
      "max_tokens": 100,
      "temperature": 0.7,
      "top_p": 0.9,
      "top_k": 50
    }
  ]
}
```

### Multimodal (VLM) Input Structure

For vision-language models, the input includes image paths alongside text prompts. The runtime handles the embedding fusion for visual features.

```json
{
  "requests": [
    {
      "prompt": "Describe this image in detail.",
      "image_path": "/path/to/image.jpg",
      "max_tokens": 200,
      "temperature": 0.7
    }
  ]
}
```

### Input Field Specifications and Security Limits

The runtime enforces several security and resource limits defined in `cpp/common/inputLimits.h` to prevent Denial-of-Service (DoS) attacks.

| Field | Type | Required | Default | Security Limit | Description |
|-------|------|----------|---------|----------------|-------------|
| `prompt` | string | Yes | - | 1MB Text [cpp/common/inputLimits.h:66]() | Text prompt for the model |
| `image_path` | string | VLM only | - | - | Path to image file for multimodal models |
| `max_tokens` | integer | No | 512 | - | Maximum number of tokens to generate |
| `temperature` | float | No | 1.0 | - | Sampling temperature (0.0 = deterministic) |
| `top_p` | float | No | 1.0 | - | Nucleus sampling threshold |
| `top_k` | integer | No | 0 | - | Top-K sampling parameter (0 = disabled) |

Sources: [cpp/builder/llmBuilder.cpp:192-198](), [cpp/builder/llmBuilder.cpp:204-210](), [cpp/common/inputLimits.h:40-67]()

---

## JSON Output Format

The output JSON contains generated text, token information, and performance metrics.

### Output Structure

```json
{
  "responses": [
    {
      "generated_text": "The capital of France is Paris.",
      "num_tokens": 8,
      "finish_reason": "stop",
      "metrics": {
        "total_time_ms": 245.3,
        "time_to_first_token_ms": 52.1,
        "tokens_per_second": 32.6,
        "engine_load_time_ms": 1234.5
      }
    }
  ]
}
```

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:26-27]()

---

## Inference Execution Workflow

The following diagram maps execution phases to specific functions and classes in the codebase.

### Execution Pipeline Flow (Code Entity Mapping)
```mermaid
graph TB
    subgraph "Execution Phases"
        PARSE["Parse JSON Request"]
        LOAD["Deserialize Engine"]
        TOKEN["Tokenize Input"]
        VISION["Process Vision Payload"]
        PREFILL["Run Prefill Stage"]
        DECODE["Run Autoregressive Decode"]
        SAMPLE["Sample Output Token"]
    end

    subgraph "Code Symbols & Classes"
        PARSE_FN["nlohmann::json::parse()"]
        LOAD_FN["nvinfer1::IRuntime::deserializeCudaEngine()"]
        TOKEN_CLS["trt_edgellm::tokenizer::Tokenizer::encode()"]
        VISION_FN["stb_image / ViTRunner"]
        PREFILL_FN["EngineExecutor::executePrefill()"]
        DECODE_FN["EngineExecutor::executeDecode()"]
        SAMPLE_CLS["trt_edgellm::runtime::Sampler"]
    end

    PARSE --> PARSE_FN
    LOAD --> LOAD_FN
    TOKEN --> TOKEN_CLS
    VISION --> VISION_FN
    PREFILL --> PREFILL_FN
    DECODE --> DECODE_FN
    SAMPLE --> SAMPLE_CLS
```

Sources: [cpp/builder/llmBuilder.cpp:45-54](), [cpp/builder/llmBuilder.cpp:143-147](), [cpp/builder/llmBuilder.cpp:169-172]()

---

## Runtime Components and Memory Management

### Tensor Class and Unified Bindings

The runtime uses a `Tensor` class to manage all inference memory. During execution, these tensors are bound to specific names required by the TensorRT engine, as defined in `cpp/common/bindingNames.h`.

### Code-to-System Memory Flow
```mermaid
graph LR
    subgraph "Memory Producers"
        TOKENIZER_P["edgellmTokenizer<br/>(Produces token IDs)"]
        PREFILL["Prefill Stage<br/>(Produces KV cache)"]
        DECODER_P["Decoder<br/>(Produces logits)"]
    end
    
    subgraph "Tensor Memory Pool (Named Bindings)"
        INPUT_TENSOR["kInputsEmbeds<br/>(inputs_embeds)"]
        KV_TENSOR["kPastKeyValuesTemplate<br/>(past_key_values_*)"]
        LOGITS_TENSOR["kLogits<br/>(logits)"]
        OUTPUT_TENSOR["Output IDs"]
    end
    
    subgraph "Memory Consumers"
        ENGINE["TensorRT Engine<br/>(Consumes inputs)"]
        SAMPLER_C["Sampler<br/>(Consumes kLogits)"]
        DETOKENIZER["Detokenizer<br/>(Consumes Output IDs)"]
    end
    
    TOKENIZER_P --> INPUT_TENSOR
    INPUT_TENSOR --> ENGINE
    ENGINE --> KV_TENSOR
    ENGINE --> LOGITS_TENSOR
    LOGITS_TENSOR --> SAMPLER_C
    SAMPLER_C --> OUTPUT_TENSOR
    OUTPUT_TENSOR --> DETOKENIZER
    KV_TENSOR --> ENGINE
```

Sources: [cpp/builder/llmBuilder.cpp:149-161](), [cpp/common/bindingNames.h:44-150]()

---

## Decoding Strategies

The runtime supports several decoding strategies through a pluggable interface:

### Vanilla and MTP Decoding
Standard autoregressive token generation (Vanilla) and Multi-Token Prediction (MTP) for models that predict multiple tokens per step.

### Speculative Decoding (EAGLE3 and DFlash)
Advanced strategies that use draft models to predict multiple tokens in parallel. EAGLE3 uses tree-based speculation, while DFlash supports hybrid models.

```mermaid
graph TB
    subgraph "Speculative Decoding Pipeline"
        INPUT_E3["Input Context"]
        DRAFT["Draft Model<br/>(eagle_draft.engine)"]
        TREE["Tree Attention<br/>(Parallel speculation)"]
        BASE["Base Model<br/>(eagle_base.engine)"]
        VERIFY["Verification Step"]
        ACCEPT{"Accept<br/>Draft?"}
        OUTPUT_E3["Accepted Tokens"]
    end
    
    INPUT_E3 --> DRAFT
    DRAFT --> TREE
    TREE --> BASE
    BASE --> VERIFY
    VERIFY --> ACCEPT
    ACCEPT -->|Yes| OUTPUT_E3
    ACCEPT -->|No, retry| DRAFT
    OUTPUT_E3 --> INPUT_E3
```

Sources: [cpp/builder/llmBuilder.cpp:123-135](), [cpp/common/bindingNames.h:66-87]()

---

## Runtime Optimizations

### CUDA Graph Optimization
The runtime supports capturing CUDA Graphs to reduce kernel launch overhead, especially beneficial for the decode phase where batch sizes and sequence lengths are small.

### Vocabulary Reduction and Logit Bias
The runtime can apply a `logit_bias` to specific tokens during sampling, subject to security guardrails (max 1024 tokens, range -100 to 100).

Sources: [cpp/builder/llmBuilder.cpp:138-142](), [cpp/common/inputLimits.h:46-49]()

---

## Engine Directory Structure

The `--engineDir` argument should point to a directory containing artifacts generated by `LLMBuilder::build()`:

```
engineDir/
├── config.json              # Model configuration [cpp/builder/llmBuilder.cpp:194]
├── llm.engine               # Main TensorRT engine [cpp/builder/llmBuilder.cpp:133]
├── tokenizer.json           # Tokenizer config [cpp/builder/llmBuilder.cpp:169]
├── ple_embedding.safetensors # Gemma4 sidecar [cpp/common/bindingNames.h:102]
├── eagle_draft.engine       # Optional EAGLE draft [cpp/builder/llmBuilder.cpp:125]
└── eagle_base.engine        # Optional EAGLE base [cpp/builder/llmBuilder.cpp:129]
```

Sources: [cpp/builder/llmBuilder.cpp:121-135](), [cpp/common/bindingNames.h:102-102]()

---

## File Utilities and Helper Functions

The inference runtime utilizes common utility functions for file management and string formatting to handle I/O operations and logging.

### File Operations
The `trt_edgellm::file_io` namespace provides robust file handling, such as `copyFile` [cpp/common/fileUtils.cpp:29-62](), which uses `std::filesystem` to safely move model artifacts or input/output files. It includes checks for existence [cpp/common/fileUtils.cpp:34-38]() and path equivalence [cpp/common/fileUtils.cpp:40-43]().

### String Formatting
For logging and JSON construction, the `trt_edgellm::format` namespace provides `fmtstr` [cpp/common/stringUtils.cpp:60-75](), a type-safe wrapper around `vsnprintf` [cpp/common/stringUtils.cpp:38-58]() that dynamically manages memory for formatted strings.

Sources: [cpp/common/fileUtils.cpp:29-62](), [cpp/common/fileUtils.h:22-38](), [cpp/common/stringUtils.cpp:38-75]()

---

## Error Handling and Validation

The runtime performs rigorous validation before starting inference:
1.  **Batch Size**: Checks against `kReasonableMaxBatchSize` (16) [cpp/common/inputLimits.h:40]().
2.  **Message Size**: Content items are limited to 128KB [cpp/common/inputLimits.h:43]().
3.  **Tokenization**: Input text is capped at 1MB to prevent excessive memory usage [cpp/common/inputLimits.h:66]().

Sources: [cpp/common/inputLimits.h:32-71](), [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:9-14]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of the TensorRT-Edge-LLM system architecture, describing its core components, libraries, design patterns, and execution flow. The architecture is structured to separate offline model preparation from high-performance C++ inference execution on NVIDIA edge platforms.

For detailed implementation and low-level specifications, see the child pages:
- [System Overview](#4.1) — High-level architecture showing the Python-to-C++ deployment pipeline
- [C++ Core Libraries](#4.2) — Documenting `edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, and `edgellmBuilder`
- [Runtime Components](#4.3) — Runtime architecture, `Tensor` memory management, KV cache, and `EngineExecutor`
- [TensorRT Plugins](#4.4) — Custom TensorRT plugins (`AttentionPlugin`, `MambaPlugin`, MoE plugins, etc.)
- [Experimental LLM Loader](#4.5) — Checkpoint-based ONNX export frontend and `AutoModel`
- [Multi-Device and Tensor Parallelism](#4.6) — `parallelConfig`, `runtimeCoordinator`, and NCCL backend
- [Chat Template Engine](#4.7) — `cpp/chatTemplate` Inja-based rendering for HuggingFace chat templates

Sources: [cpp/common/trtUtils.h:60-92](), [cpp/common/version.h:28-34]()

---

## Architectural Overview

The framework adopts a two-stage deployment model: an offline Python preparation phase and an online C++ inference runtime phase. 

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HuggingFaceModel["HuggingFace Transformer Model"]
        QuantizationCLI["tensorrt-edgellm-quantize-llm"]
        ExportCLI["tensorrt-edgellm-export-llm"]
        InferenceRequest["JSON Inference Request"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AutoModelRegistry["llm_loader.AutoModel"]
        LLMBuilderClass["LLMBuilder (cpp/builder/builder.cpp)"]
        EngineExecutorClass["EngineExecutor (cpp/runtime/)"]
        AttentionPluginClass["AttentionPlugin (cpp/plugins/attentionPlugin.cpp)"]
    end

    HuggingFaceModel --> QuantizationCLI
    QuantizationCLI --> ExportCLI
    ExportCLI --> LLMBuilderClass
    AutoModelRegistry --> LLMBuilderClass
    LLMBuilderClass --> EngineExecutorClass
    EngineExecutorClass --> AttentionPluginClass
    InferenceRequest --> EngineExecutorClass
```
*Figure 1: Bridging Natural Language Space to Code Entity Space during deployment and initialization.*

Sources: [cpp/common/trtUtils.h:60-92](), [cpp/CMakeLists.txt:62-120]()

---

## Component Layers and C++ Libraries

The C++ runtime is partitioned into static and shared libraries to manage symbol visibility, encapsulation, and dependency decoupling.

```mermaid
graph TD
    subgraph Libraries["C++ Libraries"]
        KernelsLib["edgellmKernels<br/>cpp/kernels"]
        TokenizerLib["edgellmTokenizer<br/>cpp/tokenizer"]
        BuilderLib["edgellmBuilder<br/>cpp/builder"]
        CoreLib["edgellmCore<br/>cpp/runtime & sampler"]
        PluginLib["NvInfer_edgellm_plugin.so<br/>cpp/plugins"]
    end

    subgraph RuntimeComponents["Execution Components"]
        TensorClass["Tensor (cpp/common/tensor.h)"]
        DecoderClass["Decoder / EngineExecutor"]
        SamplerClass["Sampler (cpp/sampler)"]
    end

    KernelsLib --> CoreLib
    KernelsLib --> PluginLib
    TokenizerLib --> CoreLib
    BuilderLib --> CoreLib
    PluginLib --> CoreLib
    CoreLib --> TensorClass
    CoreLib --> DecoderClass
    DecoderClass --> SamplerClass
```
*Figure 2: C++ Library Dependency and Execution Layering.*

| Library | Primary Role | Key Code Symbols |
|---------|--------------|------------------|
| `edgellmKernels` | Low-level CUDA kernels and operators | `captureTRTCudaGraph` [cpp/common/trtUtils.h:96](), custom GEMM/attention kernels |
| `edgellmTokenizer` | Tokenization for Llama and Qwen models | `llamaTokenizer.cpp`, `qwenTokenizer.cpp` |
| `edgellmBuilder` | TensorRT engine building and ONNX parsing | `deserializeCudaEngineFromFile` [cpp/common/trtUtils.h:181]() |
| `edgellmCore` | High-level orchestration, samplers, and runtimes | `AuxStreamSet` [cpp/common/trtUtils.h:102](), `version::checkVersion` [cpp/common/version.h:34]() |
| `NvInfer_edgellm_plugin` | Custom TensorRT plugin shared library | `initEdgellmPlugins` [cpp/common/trtUtils.h:85](), `DlDeleter` [cpp/common/trtUtils.h:39]() |

Sources: [cpp/CMakeLists.txt:62-120](), [cpp/common/trtUtils.h:20-97]()

---

## Runtime Interaction Flow

During inference execution, incoming requests are processed via the scheduler and executed through composable components.

```mermaid
graph TB
    subgraph RuntimeExecution["Runtime Execution Flow"]
        Scheduler["Scheduler (cpp/scheduler)"]
        ContextCache["ContextCacheManager"]
        Executor["EngineExecutor"]
        Plugin["AttentionPlugin"]
        Sampler["Sampler"]
    end

    Scheduler --> ContextCache
    ContextCache --> Executor
    Executor --> Plugin
    Plugin --> Sampler
    Sampler --> Executor
```
*Figure 3: Runtime Execution Flow mapping request scheduling to tensor evaluation and sampling.*

Sources: [cpp/common/trtUtils.h:60-97](), [cpp/common/version.h:34]()

---

## Key Design Patterns

- **RAII Resource Management**: `DlDeleter` ensures safe unloading of plugin libraries via `dlclose` with `RTLD_NODELETE` [cpp/common/trtUtils.h:74-76](). `AuxStreamSet` manages asynchronous auxiliary execution streams [cpp/common/trtUtils.h:99-102]().
- **Streamed Engine Deserialization**: `FileStreamReaderV2` utilizes `PinnedHostBuffer` to stream engine weights to device memory without mapping the entire file into process space [cpp/common/trtUtils.cpp:59-81](), [cpp/common/trtUtils.h:181-182]().

Sources: [cpp/common/trtUtils.h:39-182](), [cpp/common/trtUtils.cpp:59-162]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This page describes the high-level architecture of TensorRT-Edge-LLM, explaining how the Python export pipeline, C++ static libraries, custom TensorRT plugins, and the runtime engine execution pipeline work together to enable large language model (LLM) and vision-language model (VLM) deployment on NVIDIA edge platforms [cpp/common/version.h:28-34]().

TensorRT-Edge-LLM is engineered for resource-constrained environments, providing a C++ inference runtime that supports state-of-the-art features like **Gemma 4** multimodal processing, **NVFP4** precision, and **DFlash** speculative decoding. The project maintains strict versioning to ensure compatibility between exported models and the runtime environment [cpp/common/version.h:28-34]().

Sources: [cpp/common/version.h:28-34]()

---

## Two-Stage Deployment Architecture

TensorRT-Edge-LLM follows a two-stage deployment model that separates model conversion from inference execution. This design enables offline optimization on x86_64 development hosts while keeping the runtime lightweight for edge devices like Jetson and DRIVE.

### Deployment Pipeline Diagram

```mermaid
graph TB
    subgraph Stage1["Stage 1: Model Preparation (Development Host)"]
        HF["HuggingFace<br/>Checkpoint"]
        QUANT["tensorrt-edgellm-quantize-llm<br/>Python CLI"]
        EXPORT["tensorrt-edgellm-export-llm<br/>Python CLI"]
        ONNX["ONNX Files<br/>(model.onnx)"]
        BUILD["llm_build<br/>C++ Executable"]
        ENGINE["TensorRT Engine<br/>(*.engine)"]
    end
    
    subgraph Stage2["Stage 2: Inference Execution (Edge Device)"]
        ENGINE_COPY["TensorRT Engine<br/>(deployed)"]
        INFERENCE["llm_inference<br/>C++ Executable"]
        JSON_IN["JSON Input<br/>(requests)"]
        JSON_OUT["JSON Output<br/>(responses)"]
    end
    
    HF -->|"download"| QUANT
    QUANT -->|"quantized model"| EXPORT
    EXPORT -->|"produces"| ONNX
    ONNX -->|"consumed by"| BUILD
    BUILD -->|"generates"| ENGINE
    ENGINE -.->|"transfer to edge"| ENGINE_COPY
    ENGINE_COPY -->|"loaded by"| INFERENCE
    JSON_IN -->|"input"| INFERENCE
    INFERENCE -->|"output"| JSON_OUT
```

**Stage 1: Model Preparation** runs on x86_64 or ARM64 development machines. Python tools perform quantization (FP8, NVFP4, INT4) and ONNX export. The `llm_build` C++ tool compiles these assets into optimized TensorRT engines, with visibility controls and JIT embedded sources configured in the build system [cpp/CMakeLists.txt:32-38]().

**Stage 2: Inference Execution** runs on edge platforms. The `llm_inference` executable processes inference requests and returns responses in JSON format.

Sources: [cpp/CMakeLists.txt:32-38](), [cpp/common/version.h:28-34]()

---

## Complete System Architecture

The system is modularized into specialized C++ static libraries, a shared plugin library for TensorRT, and a Python frontend. The codebase organization governs ownership across components [.github/CODEOWNERS:1-18]().

### Code Entity Association Diagram

```mermaid
graph TB
    subgraph PythonLayer["Python Export Layer (tensorrt_edgellm)"]
        HFModels["HuggingFace Models"]
        QuantizeCLI["tensorrt-edgellm-quantize-llm"]
        ExportCLI["tensorrt-edgellm-export-llm"]
        LLMLoader["experimental/llm_loader<br/>(AutoModel)"]
    end
    
    subgraph CppLibs["C++ Static Libraries (cpp/)"]
        edgellmKernels["edgellmKernels<br/>(CUDA Kernels)"]
        edgellmTokenizer["edgellmTokenizer<br/>(Tokenization)"]
        edgellmBuilder["edgellmBuilder<br/>(Engine Building)"]
        edgellmCore["edgellmCore<br/>(Runtime/Sampler)"]
        edgellmVersion["version.cpp<br/>(Version Validation)"]
    end
    
    subgraph PluginLib["TensorRT Plugin"]
        Plugin["NvInfer_edgellm_plugin.so"]
        AttentionPlugin["AttentionPlugin"]
        MambaPlugin["MambaPlugin"]
    end
    
    subgraph Applications["C++ Executables"]
        llm_build["llm_build"]
        llm_inference["llm_inference"]
    end
    
    HFModels --> QuantizeCLI
    QuantizeCLI --> ExportCLI
    ExportCLI --> LLMLoader
    
    edgellmKernels --> edgellmCore
    edgellmKernels --> Plugin
    edgellmTokenizer --> edgellmCore
    edgellmVersion --> edgellmCore
    
    edgellmBuilder --> llm_build
    edgellmCore --> llm_inference
    Plugin --> llm_inference
```

Sources: [.github/CODEOWNERS:1-18](), [cpp/common/version.cpp:18-20]()

---

## C++ Core Libraries

The C++ backend is structured into static libraries and shared objects to optimize binary size and maintain symbol isolation using hidden visibility settings [cpp/CMakeLists.txt:35-38]().

### Library Responsibilities

| Library | Key Responsibilities | Source Path |
|---------|----------------------|-------------|
| `edgellmKernels` | CUDA kernels for FMHA, XQA, MoE, and SSD, including JIT-compiled CuTe DSL sources [cpp/CMakeLists.txt:153-156]() | `cpp/kernels/` |
| `edgellmTokenizer` | Text tokenization for Llama, Qwen, and specialized multimodal models | `cpp/tokenizer/` |
| `edgellmBuilder` | Interface for `nvonnxparser` and TensorRT engine generation | `cpp/builder/` |
| `edgellmCore` | Orchestrates runtime execution, `Sampler`, multimodal processing, and `EngineExecutor` | `cpp/core/` |
| `NvInfer_edgellm_plugin` | Shared library for custom TensorRT layers (Attention, Mamba, GatedDeltaNet) | `cpp/plugins/` |
| `edgellmVersion` | Validates compatibility between model checkpoint versions and the runtime [cpp/common/version.cpp:73-108]() | `cpp/common/version.cpp` |

Sources: [cpp/CMakeLists.txt:35-38](), [cpp/common/version.cpp:73-108]()

---

## Versioning and Compatibility

To ensure system stability, the runtime performs strict version checking when loading models. The current runtime version is exposed through `kRUNTIME_VERSION` [cpp/common/version.h:28-28]().

### Version Validation Flow

```mermaid
graph TD
    START["Load Model Config"] --> V_CHECK{"checkVersion()"}
    V_CHECK -->|Empty Version| WARN["Log Warning: Missing Version"]
    V_CHECK -->|Format Error| ERR["Log Error: Invalid Format"]
    V_CHECK -->|Major=0, Minor < 9| UNSUPPORTED["Log Error: Version < 0.9.0 Unsupported"]
    V_CHECK -->|Version Mismatch| MISMATCH["Log Warning: Version Mismatch"]
    V_CHECK -->|Match| SUCCESS["Version Validated"]
    
    subgraph Logic["cpp/common/version.cpp"]
        parseVersion["parseVersion()"]
        checkVersion["checkVersion()"]
    end
```

The system rejects models exported with versions earlier than `0.9.0` to maintain compatibility with modern runtime components like paged KV-cache and multimodal runners [cpp/common/version.cpp:92-99]().

Sources: [cpp/common/version.h:28-28](), [cpp/common/version.cpp:34-70](), [cpp/common/version.cpp:73-119]()

---

## Data Flow: From Checkpoint to Token

```mermaid
graph LR
    subgraph Offline["Offline (Host)"]
        Weights["HF Weights"] -->|"Quantize"| QWeights["Quantized Checkpoint"]
        QWeights -->|"Export"| ONNX["ONNX Graph"]
        ONNX -->|"llm_build"| Engine["TRT Engine"]
    end
    
    subgraph Online["Online (Edge)"]
        Engine -->|"Load"| Runtime["edgellmCore Runtime"]
        Runtime -->|"Verify"| VersionCheck["checkVersion()"]
        Input["JSON Request"] -->|"Tokenizer"| IDs["Input IDs"]
        IDs -->|"EngineExecutor"| Logits["Logits"]
        Logits -->|"Sampler"| NextToken["Next Token"]
        NextToken -->|"Streaming"| Output["JSON Response"]
    end
```

Sources: [cpp/common/version.cpp:73-108](), [cpp/common/version.h:28-28]()

---

# Page: C++ Core Libraries

# C++ Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of the core C++ static libraries and plugin components that form the infrastructure of the TensorRT-Edge-LLM runtime system. These components include `edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, `edgellmBuilder`, and the shared plugin library `NvInfer_edgellm_plugin`.

As a parent page, this document summarizes library boundaries and dependencies. For deep technical details, implementation specifics, and class architectures, see the respective child pages:
- [edgellmCore Library](#4.2.1) — Deep dive into runtime, samplers, multimodal processing, and profiling.
- [edgellmKernels Library](#4.2.2) — CUDA kernels, FMHA, XQA, MoE, Mamba, GDN, QSA, and speculative decoding kernels.
- [edgellmTokenizer Library](#4.2.3) — Tokenization support for Llama and Qwen models.
- [edgellmBuilder Library](#4.2.4) — TensorRT engine building and ONNX parser integration.
- [Common Utilities](#4.2.5) — Tensor, file, string, math utilities, safetensors I/O, mmap reader, hashing, RoPE utils, binding names, check macros, and logging.

**Sources**: [cpp/CMakeLists.txt:62-123]()

---

## Library Architecture Overview

The C++ libraries follow a modular layered architecture where lower-level components provide reusable functionality to higher-level components. The following table summarizes each library's purpose, linkage type, and primary consumers:

| Library | Type | Purpose | Primary Consumers | Key Dependencies |
|---------|------|---------|-------------------|------------------|
| `edgellmKernels` | Static | CUDA kernels and common utilities shared across components | `edgellmCore`, `NvInfer_edgellm_plugin` | CUDA Runtime, CuTe DSL |
| `edgellmTokenizer` | Static | Text tokenization for Llama and Qwen tokenizer implementations | `edgellmCore` | None (standalone) |
| `edgellmBuilder` | Static | TensorRT engine building and ONNX parsing | `llm_build` executable | TensorRT, ONNX Parser |
| `edgellmCore` | Static | Complete inference runtime with decoder, sampler, multimodal support | `llm_inference` executable | All above libraries, TensorRT, JSON |
| `NvInfer_edgellm_plugin` | Shared | TensorRT custom layer plugins (AttentionPlugin, Mamba, etc.) | TensorRT Engine Runtime | `edgellmKernels`, TensorRT |

**Sources**: [cpp/CMakeLists.txt:62-123](), [cpp/CMakeLists.txt:140-141]()

---

## Library Dependency Graph

```mermaid
graph TD
    subgraph "External Dependencies"
        ["CUDA Runtime<br/>(cudart, cuda driver)"]
        ["TensorRT<br/>(nvinfer)"]
        ["ONNX Parser<br/>(nvonnxparser)"]
        ["nlohmann::json"]
    end
    
    subgraph "Core Static Libraries"
        ["edgellmKernels<br/>cpp/kernels/*.cu<br/>cpp/common/*.cpp"]
        ["edgellmTokenizer<br/>cpp/tokenizer/*.cpp"]
        ["edgellmBuilder<br/>cpp/builder/*.cpp"]
        ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"]
    end
    
    subgraph "Plugin System"
        ["NvInfer_edgellm_plugin<br/>cpp/plugins/*.cpp<br/>libNvInfer_edgellm_plugin.so"]
    end
    
    subgraph "Applications"
        ["llm_build executable"]
        ["llm_inference executable"]
    end
    
    ["CUDA Runtime<br/>(cudart, cuda driver)"] --> ["edgellmKernels<br/>cpp/kernels/*.cu<br/>cpp/common/*.cpp"]
    ["CUDA Runtime<br/>(cudart, cuda driver)"] --> ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"]
    ["CUDA Runtime<br/>(cudart, cuda driver)"] --> ["NvInfer_edgellm_plugin<br/>cpp/plugins/*.cpp<br/>libNvInfer_edgellm_plugin.so"]
    ["TensorRT<br/>(nvinfer)"] --> ["edgellmBuilder<br/>cpp/builder/*.cpp"]
    ["TensorRT<br/>(nvinfer)"] --> ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"]
    ["TensorRT<br/>(nvinfer)"] --> ["NvInfer_edgellm_plugin<br/>cpp/plugins/*.cpp<br/>libNvInfer_edgellm_plugin.so"]
    ["ONNX Parser<br/>(nvonnxparser)"] --> ["edgellmBuilder<br/>cpp/builder/*.cpp"]
    ["nlohmann::json"] --> ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"]
    ["nlohmann::json"] --> ["edgellmBuilder<br/>cpp/builder/*.cpp"]
    
    ["edgellmKernels<br/>cpp/kernels/*.cu<br/>cpp/common/*.cpp"] --> ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"]
    ["edgellmKernels<br/>cpp/kernels/*.cu<br/>cpp/common/*.cpp"] --> ["NvInfer_edgellm_plugin<br/>cpp/plugins/*.cpp<br/>libNvInfer_edgellm_plugin.so"]
    ["edgellmTokenizer<br/>cpp/tokenizer/*.cpp"] --> ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"]
    
    ["edgellmBuilder<br/>cpp/builder/*.cpp"] --> ["llm_build executable"]
    ["edgellmCore<br/>cpp/runtime/*.cpp<br/>cpp/sampler/*.cu<br/>cpp/multimodal/*.cpp"] --> ["llm_inference executable"]
    ["NvInfer_edgellm_plugin<br/>cpp/plugins/*.cpp<br/>libNvInfer_edgellm_plugin.so"] -.loaded at runtime.-> ["llm_inference executable"]
```

**Diagram: C++ Library Dependency Architecture**

**Sources**: [cpp/CMakeLists.txt:62-123]()

---

## Runtime Object and Logging Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Logging System"]
        ["Plugin Loading"]
        ["Engine Deserialization"]
        ["CUDA Graph Capture"]
    end

    subgraph "Code Entity Space"
        ["trt_edgellm::gLogger"]
        ["trt_edgellm::loadEdgellmPluginLib()"]
        ["trt_edgellm::deserializeCudaEngineFromFile()"]
        ["trt_edgellm::captureTRTCudaGraph()"]
        ["trt_edgellm::FileStreamReaderV2"]
    end

    ["Logging System"] -- implemented by --> ["trt_edgellm::gLogger"]
    ["Plugin Loading"] -- executes via --> ["trt_edgellm::loadEdgellmPluginLib()"]
    ["Engine Deserialization"] -- optimized by --> ["trt_edgellm::deserializeCudaEngineFromFile()"]
    ["Engine Deserialization"] -- streams via --> ["trt_edgellm::FileStreamReaderV2"]
    ["CUDA Graph Capture"] -- executes via --> ["trt_edgellm::captureTRTCudaGraph()"]
```

**Diagram: System Concept to Code Entity Mapping**

**Sources**: [cpp/common/trtUtils.h:58-102](), [cpp/common/trtUtils.h:186-187](), [cpp/common/trtUtils.cpp:158-159]()

---

## Core Library Summaries

### edgellmCore Library
The `edgellmCore` library aggregates the complete inference runtime, including the `EngineExecutor` orchestration loop, decoding strategies, sampling logic, multimodal processing, and profiling utilities. For comprehensive details, see [edgellmCore Library](#4.2.1).

**Sources**: [cpp/CMakeLists.txt:76-88]()

### edgellmKernels Library
The `edgellmKernels` static library provides foundational CUDA kernel implementations and utilities shared across components, including FMHA, XQA, MoE, Mamba, GDN, QSA, and speculative decoding kernels. For full details, see [edgellmKernels Library](#4.2.2).

**Sources**: [cpp/CMakeLists.txt:62-63]()

### edgellmTokenizer Library
The `edgellmTokenizer` static library handles text tokenization for supported model families such as Llama and Qwen. For detailed coverage, see [edgellmTokenizer Library](#4.2.3).

**Sources**: [cpp/CMakeLists.txt:74-88]()

### edgellmBuilder Library
The `edgellmBuilder` library manages TensorRT engine building and ONNX parser integration for creating optimized inference engines. For details, see [edgellmBuilder Library](#4.2.4).

**Sources**: [cpp/CMakeLists.txt:101-106]()

### Common Utilities
The common utilities layer (`cpp/common`) provides tensor wrappers, file I/O, string manipulation, safetensors parsing, mmap streaming, hashing, and logging macros. For complete documentation, see [Common Utilities](#4.2.5).

**Sources**: [cpp/CMakeLists.txt:161-161]()

---

## Compiler Flags and Build Settings

The C++ libraries are compiled with specific optimization and warning settings:

- **C++ Compiler Flags** ([cpp/CMakeLists.txt:12-14]()): `-Wfatal-errors -Wall -Wextra -Wno-unknown-pragmas -Wno-deprecated -fPIC`
- **CUDA Compiler Flags** ([cpp/CMakeLists.txt:17-21]()): `--expt-relaxed-constexpr -t 0 -fPIC -lineinfo -res-usage --use_fast_math`
- **Symbol Visibility**: `edgellm_set_hidden_visibility` hides internal C++ symbols to prevent duplicate-symbol collisions [cpp/CMakeLists.txt:28-38]().

**Sources**: [cpp/CMakeLists.txt:12-38]()

---

# Page: edgellmCore Library

# edgellmCore Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/executionPhase.h](cpp/common/executionPhase.h)
- [cpp/common/logger.h](cpp/common/logger.h)

</details>



## Purpose and Scope

The `edgellmCore` library is the primary static library responsible for executing LLM and VLM inference at runtime. It aggregates all inference-critical components including runtime execution logic, CUDA kernels, sampling algorithms, multimodal processing, and performance profiling. This library is linked by the `llm_inference` executable and serves as the central orchestration layer for all inference operations.

For details on the CUDA kernels used by `edgellmCore`, see [edgellmKernels Library](#4.2.2). For tokenization functionality, see [edgellmTokenizer Library](#4.2.3). For engine building, see [edgellmBuilder Library](#4.2.4). For deeper architectural details on runtime components, see [Runtime Components](#4.3).

Sources: [cpp/CMakeLists.txt:24-46]()

## Library Composition

The `edgellmCore` library is built as a static library combining multiple subsystems. The CMake build configuration aggregates source files from six distinct directories within the `cpp/` folder into target variables that form the `edgellmCore` archive.

Diagram: edgellmCore Subsystems to Code Entities
```mermaid
graph TB
    subgraph "Source Code Directories (cpp/)"
        COMMON["cpp/common/ <br/> (COMMON_CPP_SRCS)"]
        KERNELS["cpp/kernels/ <br/> (KERNELS_CPP_SRCS, KERNELS_CU_SRCS)"]
        SAMPLER["cpp/sampler/ <br/> (SAMPLER_CU_SRCS)"]
        MULTIMODAL["cpp/multimodal/ <br/> (MULTIMODAL_CPP_SRCS)"]
        RUNTIME["cpp/runtime/ <br/> (RUNTIME_CPP_SRCS)"]
        PROFILER["cpp/profiling/ <br/> (PROFILER_CPP_SRCS)"]
    end
    
    subgraph "Build Targets & Binaries"
        CORE_LIB["edgellmCore <br/> (Static Library Archive)"]
        INFERENCE_APP["llm_inference <br/> (Executable Target)"]
    end
    
    COMMON -->|"linked via COMMON_CPP_SRCS"| CORE_LIB
    KERNELS -->|"linked via KERNELS_CPP_SRCS"| CORE_LIB
    SAMPLER -->|"linked via SAMPLER_CU_SRCS"| CORE_LIB
    MULTIMODAL -->|"linked via MULTIMODAL_CPP_SRCS"| CORE_LIB
    RUNTIME -->|"linked via RUNTIME_CPP_SRCS"| CORE_LIB
    PROFILER -->|"linked via PROFILER_CPP_SRCS"| CORE_LIB
    
    CORE_LIB -->|"linked into"| INFERENCE_APP
```
Sources: [cpp/CMakeLists.txt:24-46]()

The library includes both C++ (`.cpp`) and CUDA (`.cu`) source files. The following table summarizes the file categories:

| Subsystem | CMake Variable Name | File Types | Purpose |
|-----------|---------------------|------------|---------|
| Common | `COMMON_CPP_SRCS`, `COMMON_CU_SRCS` | `.cpp`, `.cu` | Shared utilities, memory management, and data structures |
| Kernels | `KERNELS_CPP_SRCS`, `KERNELS_CU_SRCS` | `.cpp`, `.cu` | CUDA kernel implementations (`edgellmKernels`) |
| Sampler | `SAMPLER_CU_SRCS` | `.cu` | Token sampling CUDA kernels (`cpp/sampler/`) |
| Multimodal | `MULTIMODAL_CPP_SRCS` | `.cpp` | Vision-language model runners (`cpp/multimodal/`) |
| Runtime | `RUNTIME_CPP_SRCS` | `.cpp` | Decoder and inference orchestration (`cpp/runtime/`) |
| Profiling | `PROFILER_CPP_SRCS` | `.cpp` | Performance monitoring (`cpp/profiling/`) |

Sources: [cpp/CMakeLists.txt:24-30](), [cpp/CMakeLists.txt:36-45]()

## Core Subsystems

### Runtime Subsystem

The runtime subsystem (`cpp/runtime/`) contains the core inference execution logic, implementing both vanilla autoregressive decoding and advanced speculative decoding strategies. The runtime uses a consumer-producer design pattern with the `trt_edgellm::Tensor` class managing all memory allocations [cpp/common/tensor.h:221-222]().

Key responsibilities:
- Orchestrate TensorRT engine execution using `nvinfer1::IExecutionContext` [cpp/common/trtUtils.h:102]().
- Manage inference state across decoding iterations.
- Coordinate between prefill and generation phases using `rt::ExecutionPhase` [cpp/common/executionPhase.h:28-38]().
- Handle dynamic batch processing and auxiliary streams [cpp/common/trtUtils.h:107-168]().

The runtime implements several primary decoding strategies categorized by `rt::ExecutionPhase`:
1. **Vanilla Decoding**: Standard autoregressive generation (`ExecutionPhase::kAutoregressiveDecode`) [cpp/common/executionPhase.h:32]().
2. **Speculative Decoding**: Including EAGLE3 and DFlash strategies using proposal and verification phases (`ExecutionPhase::kSpecDraftProposal`, `ExecutionPhase::kSpecTargetVerify`) [cpp/common/executionPhase.h:33-34]().
3. **Non-Autoregressive Decoding**: Support for BlockDiffusion models (`ExecutionPhase::kDiffusionDenoise`, `ExecutionPhase::kDiffusionCommit`) [cpp/common/executionPhase.h:35-36]().

Sources: [cpp/common/tensor.h:221-222](), [cpp/common/trtUtils.h:102-168](), [cpp/common/executionPhase.h:28-38]()

### Sampler Subsystem

The sampler subsystem (`cpp/sampler/`) implements token selection algorithms that run on GPU. The sampler processes logits from the language model head (`lm_head`) and selects the next token based on configured sampling strategies.

The sampler benefits from vocabulary reduction optimization which reduces `lm_head` computation time by limiting the active vocabulary processed during generation.

Sources: [cpp/CMakeLists.txt:27-27]()

### Multimodal Subsystem

The multimodal subsystem (`cpp/multimodal/`) provides runtime support for Vision-Language Models (VLMs). This subsystem processes image embeddings alongside text tokens, enabling models like Qwen2.5-VL, Qwen3-VL, Phi-4-Multimodal, and InternVL3-1B.

Multimodal capabilities:
- Image embedding integration with text tokens.
- Vision Transformer (VIT) output processing with FP8 quantization.
- Deepstack template-based fusion.
- Support for multiple image inputs per inference request.

Sources: [cpp/CMakeLists.txt:28-28]()

### Profiling Subsystem

The profiling subsystem (`cpp/profiling/`) provides performance monitoring capabilities for measuring inference latency, throughput, and resource utilization. 

Key metrics tracked:
- Time-to-First-Token (TTFT).
- Inter-Token Latency (ITL).
- Tokens per second throughput.
- Memory bandwidth utilization.
- CUDA Graph execution overhead via `captureTRTCudaGraph` [cpp/common/trtUtils.h:101-102]().

Sources: [cpp/CMakeLists.txt:30-30](), [cpp/common/trtUtils.h:101-102]()

## Memory Management with Tensor Class

The `trt_edgellm::Tensor` class [cpp/common/tensor.h:221-222]() is the central memory management abstraction for `edgellmCore`. It manages all GPU and CPU memory allocations during inference, enabling a clean consumer-producer design pattern. It supports up to 8 dimensions using the `Coords` class [cpp/common/tensor.h:48-85]().

Diagram: Tensor Consumer-Producer Data Flow and Code Entities
```mermaid
graph TB
    subgraph "Code Entity Space (cpp/common/tensor.h)"
        COORDS["trt_edgellm::Coords <br/> (8-dim shape tracker)"]
        TENSOR_IMPL["trt_edgellm::Tensor <br/> (cpp/common/tensor.cpp)"]
    end
    
    subgraph "Runtime Data Flow"
        PRODUCER["TensorRT Engine Execution <br/> (nvinfer1::IExecutionContext)"]
        TENSOR_POOL["Tensor Instance <br/> (ownMemory = true/false)"]
        CONSUMER["Sampler / Post-Processing <br/> (cpp/sampler/)"]
    end
    
    COORDS -->|"defines shape"| TENSOR_IMPL
    PRODUCER -->|"writes tensor data via cudaStream_t"| TENSOR_POOL
    TENSOR_POOL -->|"reads tensor data"| CONSUMER
    TENSOR_IMPL -->|"manages allocation via"| TENSOR_POOL
```
Sources: [cpp/common/tensor.h:48-222](), [cpp/common/tensor.cpp:35-216]()

The consumer-producer pattern enables:
- **Clear ownership semantics**: Tensors can own memory (`ownMemory = true`) [cpp/common/tensor.cpp:159]() or wrap existing buffers [cpp/common/tensor.cpp:184]().
- **Zero-copy data flow**: Producers write directly to consumer-visible memory.
- **Simplified error handling**: RAII ensures cleanup via `releaseResource()` during destruction [cpp/common/tensor.cpp:203-216]().
- **Unified Interface**: Supports multiple data types including `kFLOAT`, `kHALF`, `kBF16`, `kINT32`, and `kFP8` [cpp/common/tensor.cpp:35-72]().

### Mathematical Safety in Tensor Ops
The library utilizes a `math::less` utility to perform safe integer comparisons across signed and unsigned types, avoiding common C++ pitfalls like sign-conversion errors during index or size calculations [cpp/common/mathUtils.h:132-137](). It also provides `math::cast<T>(S s)` for safe integer casting with explicit `OverflowError` and `UnderflowError` checks [cpp/common/mathUtils.h:145-215]().

Sources: [cpp/common/tensor.h:48-222](), [cpp/common/tensor.cpp:35-216](), [cpp/common/mathUtils.h:132-215]()

## Integration with Other Libraries

### Dependency on edgellmKernels

`edgellmCore` includes all source files from `edgellmKernels`, creating a superset relationship. This design allows `edgellmCore` to directly invoke CUDA kernels for operations like Attention computation support and RoPE calculation. The separation of `edgellmKernels` as a distinct library enables the TensorRT plugin (`NvInfer_edgellm_plugin`) to link only kernel code. The core library can load this plugin dynamically using `loadEdgellmPluginLib()` [cpp/common/trtUtils.h:65-97]().

Sources: [cpp/CMakeLists.txt:32-34](), [cpp/common/trtUtils.h:65-97]()

### Integration with TensorRT

`edgellmCore` interacts with TensorRT through several utility functions and the `logger::EdgeLLMLogger` class [cpp/common/logger.h:69-70](), which implements the `nvinfer1::ILogger` interface.

Key integration points:
1. **Logging**: `EdgeLLMLogger` provides automatic source location tracking for TensorRT internal messages [cpp/common/logger.h:80-92]().
2. **CUDA Graphs**: `captureTRTCudaGraph` allows capturing TensorRT execution contexts into CUDA graphs for lower latency [cpp/common/trtUtils.h:101-102]().
3. **Engine Loading**: `deserializeCudaEngineFromFile` allows efficient deserialization of engine plans from disk without mapping the full plan into process memory [cpp/common/trtUtils.h:186-187]().
4. **Engine Inspection**: `printEngineInfo` and `isEngineInput` provide metadata about the loaded TensorRT engines [cpp/common/trtUtils.h:180-183]().

Sources: [cpp/common/logger.h:69-92](), [cpp/common/trtUtils.h:65-187]()

## Key Runtime Features

### CUDA Graph Support

CUDA Graph optimization reduces kernel launch overhead by capturing sequences of CUDA operations into a graph structure. This is facilitated by `captureTRTCudaGraph` which takes an `IExecutionContext` and a `cudaStream_t` [cpp/common/trtUtils.h:101-102]().

Sources: [cpp/common/trtUtils.h:101-102]()

### Precision Support

`edgellmCore` supports multiple precision formats via the `Tensor` class and `getTypeSize` utility [cpp/common/tensor.cpp:35-72]():
- **FP16/HALF**: 2 bytes per element.
- **BF16**: 2 bytes per element.
- **FP8**: 1 byte per element.
- **INT32/FLOAT**: 4 bytes per element.
- **INT64**: 8 bytes per element.

Sources: [cpp/common/tensor.cpp:35-72]()

### Debugging and Visualization
The library provides advanced string formatting for tensors through `utils::formatString(Tensor const& tensor)` [cpp/common/tensorUtils.cpp:211](). This utility uses a recursive approach (`buildStringRecursive`) to print PyTorch-style summaries of large tensors, showing head and tail elements while skipping intermediate values to prevent console flooding [cpp/common/tensorUtils.cpp:124-209]().

Sources: [cpp/common/tensorUtils.cpp:124-211](), [cpp/common/stringUtils.h:35]()

## Build Configuration

The `edgellmCore` library is built with specific compiler flags optimized for performance:

```cmake
set(CMAKE_CXX_FLAGS
    "${CMAKE_CXX_FLAGS} -Wfatal-errors -Wall -Wextra -Wno-unknown-pragmas -Wno-deprecated -fPIC"
)

set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} --expt-relaxed-constexpr -t 0 -fPIC")
set(CMAKE_CUDA_FLAGS_RELEASE
    "${CMAKE_CUDA_FLAGS_RELEASE} -lineinfo -res-usage --use_fast_math -Xptxas='${CUDA_PTXAS_FLAGS}'"
)
```

Key flags:
- `-fPIC`: Position-independent code for library linking.
- `--expt-relaxed-constexpr`: Enable extended `constexpr` usage in CUDA.
- `--use_fast_math`: Enable fast math approximations.
- `-lineinfo -res-usage`: Include profiling information for performance analysis.

Sources: [cpp/CMakeLists.txt:11-20]()

## Usage in Applications

The primary consumer of `edgellmCore` is the `llm_inference` executable. The application orchestrates:
1. Loading TensorRT engines from disk via `deserializeCudaEngineFromFile` [cpp/common/trtUtils.h:186]().
2. Initializing the global logger `logger::EdgeLLMLogger::instance()` [cpp/common/logger.h:91]().
3. Loading custom plugins via `loadEdgellmPluginLib` [cpp/common/trtUtils.h:65]().
4. Invoking runtime components in `edgellmCore` to execute inference.

Sources: [cpp/common/logger.h:91](), [cpp/common/trtUtils.h:65-187]()

---

# Page: edgellmKernels Library

# edgellmKernels Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/cudaMacros.h](cpp/common/cudaMacros.h)
- [cpp/common/cudaUtils.h](cpp/common/cudaUtils.h)

</details>



## Purpose and Scope

The `edgellmKernels` library is a foundational static library that provides CUDA kernel implementations and common utilities shared across the TensorRT-Edge-LLM codebase. This library serves as a low-level compute layer, containing optimized CUDA kernels for attention mechanisms (FMHA, XQA, QSA, and the specialized Gemma4 Audio Attention), Mixture of Experts (MoE), Mamba architectures, Gated Delta Net (GDN), and speculative decoding kernels, alongside hardware configuration and memory management utilities.

Starting in version 0.10.0, the library heavily utilizes the **CuTe DSL** (Domain Specific Language) for generating high-performance kernels for Blackwell (SM100/101/110) and Hopper architectures, replacing legacy cubin-based implementations for FMHA-v2 [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:58-59]().

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:58-59]()

## Common CUDA Utilities and Feature Macros

The library provides central infrastructure headers for CUDA feature detection, device querying, and execution context management.

### CUDA Feature Detection (`cudaMacros.h`)
To prevent scattering conditional compilation checks across the codebase, `cpp/common/cudaMacros.h` normalizes host `CUDA_VERSION` and `__CUDACC_VER_MAJOR__`/`__CUDACC_VER_MINOR__` into `EDGELLM_CUDA_VERSION`, defining compile-time feature gates:
- `SUPPORTS_FP8`: Enabled when `EDGELLM_CUDA_VERSION >= 11080`, automatically including `<cuda_fp8.h>` [cpp/common/cudaMacros.h:52-57]().
- `SUPPORTS_CLUSTER_LAUNCH` and `SUPPORTS_PROGRAMMATIC_DEPENDENT_LAUNCH`: Configured for CUDA 11.8+ architectures [cpp/common/cudaMacros.h:59-69]().
- `SUPPORTS_FP4`: Enabled for CUDA 12.8+ (`EDGELLM_CUDA_VERSION >= 12080`), including `<cuda_fp4.h>` for NVFP4 operations [cpp/common/cudaMacros.h:71-76]().

### Runtime CUDA Utilities (`cudaUtils.h`)
The `cpp/common/cudaUtils.h` header supplies lightweight host and device execution helpers:
- `divUp(a, n)`: Computes ceiling division `(a + n - 1) / n` [cpp/common/cudaUtils.h:39-45]().
- `getSMVersion()`: Queries and caches the compute capability as an integer (e.g., `89` for SM 8.9) [cpp/common/cudaUtils.h:55-68]().
- `getDeviceMultiProcessorCount()`: Queries the hardware multiprocessor count once, used for sizing persistent grid layouts in CuTe DSL kernels [cpp/common/cudaUtils.h:82-97]().
- `instantiateCudaGraph()`: Abstracts API differences between pre-12.0 and post-12.0 `cudaGraphInstantiate` signatures [cpp/common/cudaUtils.h:110-117]().
- `CudaDeviceGuard`: RAII scope guard that switches the active CUDA thread device and safely restores the previous device on destruction [cpp/common/cudaUtils.h:167-200]().

Sources: [cpp/common/cudaMacros.h:27-76](), [cpp/common/cudaUtils.h:39-200]()

## Data Vectorization and Memory Access

A core utility within the library is the `DVec` template, which provides efficient vectorized memory load/store operations for CUDA kernels. This abstraction is specialized for various data types to ensure optimal memory coalescing and bandwidth utilization on edge platforms.

| Specialization | Vector Size | Hardware Instruction / Type | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `DVec<float>` | 8 | 2x `float4` (32 bytes) | Cos/Sin cache loading [cpp/kernels/common/vectorizedTypes.cuh:71-74]() |
| `DVec<half>` | 8 | `uint4` (16 bytes) | Half-precision KV cache access [cpp/kernels/common/vectorizedTypes.cuh:118-121]() |
| `DVec<__nv_bfloat16>` | 8 | `uint4` (16 bytes) | BF16 memory access [cpp/kernels/common/vectorizedTypes.cuh:162-165]() |
| `DVec<uint8_t>` | 16 | `uint4` (16 bytes) | Byte-granularity copies / FP8 KV [cpp/kernels/common/vectorizedTypes.cuh:202-205]() |

Sources: [cpp/kernels/common/vectorizedTypes.cuh:39-218]()

### Component Interaction and Dispatch

The library provides high-level "Runner" classes that encapsulate the complexity of CUDA kernel configuration, resource management, and dispatch.

Diagram: Natural Language to Code Entity Space for Kernel Dispatch
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prefill["PrefillPhaseAttention"]
        AudioAttn["Gemma4AudioAttention"]
        VectorOps["VectorizedMemoryAccess"]
        Argmax["GreedyTokenSelection"]
    end

    subgraph "CodeEntitySpace"
        Prefill --> CFH["CuteDslFMHARunner"]
        AudioAttn --> GAA["gemma4AudioAttentionForward"]
        VectorOps --> DV["DVec<T>"]
        Argmax --> IR["invokeRowwiseArgmax"]
        
        CFH --> LKM["LazyKernelModule"]
        GAA --> FCK["fusedChunkKernel"]
    end
```

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:69-71](), [cpp/kernels/common/vectorizedTypes.cuh:40-41](), [cpp/kernels/common/argmaxKernel.h:47-48]()

## CuTe DSL FMHA Runners

The library provides unified runners for CuTe DSL compiled FMHA kernels, specialized for different hardware generations and attention variants.

### CuteDslFMHARunner (Blackwell SM100+)
This runner targets NVIDIA Blackwell architectures. It supports two primary modes:
1. **LLM Mode**: Batched Q + combined/paged KV cache with causal masking and optional sliding window [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:43-44]().
2. **ViT Mode**: Packed variable-length separate Q/K/V with bidirectional attention [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:46-47]().

It includes specialized support for **FP8 input** with FP16 output, as well as **skip-softmax (BLASST)** variants which approximate the attention calculation by skipping negligible KV tiles [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-98]().

### CuteDslFMHAV2Runner (SM80 to SM121)
The `CuteDslFMHAV2Runner` provides a broader compatibility range, covering Ampere through Blackwell. It implements several mask contracts:
* `kCAUSAL` and `kSLIDING_CAUSAL` for standard LLM prefill [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:47-48]().
* `kPADDING` for dense non-causal attention [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:49]().
* `kVISION_BLOCK` for Gemma4 vision-block attention, supporting same-image-block logic [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:50](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:109-112]().

#### Implementation Detail: Lazy Module Loading
Both runners utilize `LazyKernelModule` to manage AOT-compiled kernel variants. Kernels are only loaded into the CUDA context when `preflightLlm()` or `preflightPaged()` is called, ensuring minimal memory footprint for unused variants [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:44-48](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:80-84]().

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:39-140](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:44-116](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]()

## Gemma4 Audio Attention

The library includes a highly specialized fused kernel for the Gemma 4 audio-encoder tower. This kernel handles chunked local attention with query-dependent relative-position scores.

### Kernel Features
- **Fused Operations**: Fuses Q/K scaling, content scores, relative-position scores (with Transformer-XL style shift), tanh soft-cap, masking, softmax, and value mixing into a single kernel [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:19-58]().
- **Shared Memory Staging**: Uses shared memory to stage scaled Q, K, V, and P (relative key) tensors. It utilizes a padded row stride (`LDS = D + 2`) to avoid bank conflicts [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:143-162]().
- **Specialized Configuration**: Optimized for Gemma 4 audio defaults: `chunkSize=12`, `leftHorizon=12`, `contextSize=24`, and `headDim=128` [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:36-42]().

Diagram: Data Flow for Gemma4 Audio Fused Kernel
```mermaid
graph TD
    subgraph "Gemma4AudioAttentionLogic"
        IN["Input: qRaw, kRaw, v, relKey, gamma"]
        SC["Scaling: Q = qRaw * softplus(gamma), K = kRaw * kScale"]
        CS["Content Score: AC = Q * K.T"]
        RS["Relative-Pos Score: BD = RelShift(Q * P.T)"]
        CAP["Soft-Cap: S = tanh((AC + BD) / cap)"]
        SMX["Softmax: A = exp(S) / sum(exp(S))"]
        OUT["Value Mix: O = A * V"]
    end
    
    IN --> SC
    SC --> CS
    CS --> CAP
    RS --> CAP
    CAP --> SMX
    SMX --> OUT
```

Sources: [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:19-58](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:36-71]()

## Common Utility Kernels

### Argmax Kernel
The library provides a bit-stable row-wise `argmax` implementation (`invokeRowwiseArgmax`).
* **Tie-breaking**: Resolves ties to the **lowest** column index to match PyTorch greedy reference behavior [cpp/kernels/common/argmaxKernel.h:31-33]().
* **Precision**: Performs comparisons in `float` even for `half` inputs to ensure stability across different launch shapes [cpp/kernels/common/argmaxKernel.h:35-37]().
* **Implementation**: Uses one block per row with intra-warp shuffle and shared-memory reduction [cpp/kernels/common/argmaxKernel.cu:64-98]().

### Attention Scaling
The library includes utilities to validate and resolve the `QK^T` multiplier (`attentionScale`). If no scale is provided, it defaults to `1.0 / sqrt(headSize)` [cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:37-47]().

Sources: [cpp/kernels/common/argmaxKernel.h:28-48](), [cpp/kernels/common/argmaxKernel.cu:46-98](), [cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:29-47]()

## Kernel Categories

### Attention Kernels
- **FMHA (Flash Multi-Head Attention)**: Memory-efficient attention for context phase, driven by CuTe DSL runners [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52]().
- **XQA (eXtended Query Attention)**: Optimized for generation phase (decoding) across various precisions and cache layouts.
- **QSA Attention**: Specialized attention mechanisms for QSA architecture variants.
- **Gemma4 Audio Attention**: Specialized chunked attention for audio encoders [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:44-58]().
- **DFlash Kernels**: Support for target KV cache updates and speculative decoding tree attention.

### Specialized Architecture Kernels
- **MoE (Mixture of Experts)**: Kernels for gated activation, expert routing, and INT4/NVFP4 MoE quantization support.
- **Mamba / SSD**: Support for State Space Models (SSM) and Selective State Space models.
- **Gated Delta Net (GDN)**: Specialized kernels for linear attention variants.

### Sampling and Speculative Decoding Kernels
- Implements `Top-K`, `Top-P`, and `Temperature` scaling for token selection during the generation phase, along with tree verification kernels for speculative decoding strategies.

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:44-58]()

## Build and Integration

### Precision Support
The library supports multiple precision types, including `half`, `__nv_bfloat16`, `float`, FP8 (`__nv_fp8_e4m3`), and NVFP4. For critical operations like Gemma4 audio attention, internal accumulation (scores and softmax) is performed in `fp32` to maintain numerical accuracy [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:54-56]().

### Runtime Integration
The `edgellmCore` library links `edgellmKernels` to provide the computational backbone for its high-level components. For instance, the `Decoder` coordinates the dispatch of FMHA/XQA runners, and the `Sampler` invokes sampling kernels or `invokeRowwiseArgmax` for final token selection.

Sources: [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:52-58](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52](), [cpp/kernels/common/argmaxKernel.h:47-48]()

---

# Page: edgellmTokenizer Library

# edgellmTokenizer Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/stringUtils.cpp](cpp/common/stringUtils.cpp)
- [cpp/common/stringUtils.h](cpp/common/stringUtils.h)

</details>



## Purpose and Scope

The `edgellmTokenizer` library provides text tokenization and detokenization capabilities for Large Language Models (LLMs) in the TensorRT-Edge-LLM SDK. This library converts raw text input into token IDs that can be processed by the model, and converts output token IDs back into human-readable text. It currently supports tokenizer formats for Llama and Qwen model families.

A critical component of this library and its underlying helpers is robust string formatting and stream processing, ensuring that strings and error messages are correctly constructed and handled across the inference runtime.

**Sources**: [cpp/common/stringUtils.h:23-38](), [cpp/common/stringUtils.cpp:26-78]()

---

## Library Overview

The `edgellmTokenizer` library is a standalone C++ static library designed to be lightweight and dependency-minimal, focusing on text processing and formatting layers. It interfaces directly with string utilities defined in `trt_edgellm::format`.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between high-level NLP concepts and the specific C++ entities implemented in the string formatting and tokenizer support utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TEXT["RawTextOrPrompt"]
        STREAM["TokenStream"]
        FORMATTED["FormattedLogStrings"]
    end

    subgraph "Code Entity Space"
        FMT["trt_edgellm::format::fmtstr"]
        VFORMAT["trt_edgellm::format::vformat"]
        
        subgraph "Tokenizer Implementations"
            LLAMA["LlamaTokenizer"]
            QWEN["QwenTokenizer"]
        end
    end

    TEXT --> LLAMA
    TEXT --> QWEN
    LLAMA --> STREAM
    QWEN --> STREAM
    LLAMA -.-> FMT
    QWEN -.-> FMT
    FMT --> VFORMAT
    VFORMAT --> FORMATTED
```

**Sources**: [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:38-75]()

---

## String Formatting Utilities

The library relies on common string utilities in the `trt_edgellm::format` namespace (`[cpp/common/stringUtils.h:23-38]()`) for internal logging, exception handling, and error message construction.

### Key Formatting Functions

| Function | File Reference | Purpose |
| :--- | :--- | :--- |
| `fmtstr` | [cpp/common/stringUtils.cpp:60-75]() | A variadic wrapper around `vsnprintf` that returns a `std::string` with dynamic buffer sizing. |
| `vformat` | [cpp/common/stringUtils.cpp:38-58]() | Internal helper using `va_list` to perform formatting and buffer resizing with error checking via `ELLM_CHECK`. |

**Sources**: [cpp/common/stringUtils.h:23-38](), [cpp/common/stringUtils.cpp:26-78]()

---

## Supported Tokenizer Types

The library implements tokenization logic for two major model families: **Llama** and **Qwen**.

### Llama Tokenizer
The Llama tokenizer supports models in the Llama family (Llama 2, 3, 3.1, 3.2).
- **Vocabulary Format**: Sentence-piece based vocabularies.
- **Byte Fallback**: Handles out-of-vocabulary characters via byte-level encoding.

### Qwen Tokenizer
The Qwen tokenizer supports Qwen2, Qwen2.5, and Qwen3 variants.
- **Vocabulary Format**: BPE (Byte Pair Encoding) using tiktoken-style vocabularies.
- **Special Tokens**: Extensive support for control tokens like `<|im_start|>` and `<|im_end|>`.

**Sources**: [cpp/common/stringUtils.h:23-38]()

---

## Integration with Core Runtime

The tokenizer is consumed by the core runtime to bridge the gap between user strings and model tensors, leveraging formatting utilities for diagnostics.

```mermaid
graph LR
    subgraph "edgellmTokenizer & Common"
        TOK_BASE["TokenizerInterface"]
        STRING_UTIL["trt_edgellm::format::fmtstr"]
    end
    
    subgraph "edgellmCore"
        RUNTIME["InferenceRuntime"]
        SAMPLER["SamplerComponent"]
    end

    RUNTIME -- "Detokenize" --> TOK_BASE
    TOK_BASE -- "FormatError" --> STRING_UTIL
    SAMPLER -- "TokenId" --> RUNTIME
```

**Sources**: [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:60-75]()

---

# Page: edgellmBuilder Library

# edgellmBuilder Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindTensorRT.cmake](cmake/FindTensorRT.cmake)
- [cpp/builder/builderUtils.cpp](cpp/builder/builderUtils.cpp)

</details>



## Purpose and Scope

The `edgellmBuilder` library is responsible for converting ONNX models to optimized TensorRT engines for both text-only LLMs and multimodal models (VLMs, audio, action). This library handles TensorRT engine generation, optimization profile configuration, and packaging of auxiliary files required for runtime inference. It supports advanced decoding features including MTP, EAGLE3, DFlash, and DSpark.

For information about the runtime that loads and executes these engines, see [edgellmCore Library](4.2.1). For the overall engine building workflow from the application perspective, see [Engine Building](3.2).

Sources: [cpp/builder/builderUtils.cpp:1-16](), [cpp/builder/llmBuilder.cpp:1-16]()

---

## Library Overview

The `edgellmBuilder` library is a static C++ library that wraps TensorRT's ONNX parser and builder APIs. It provides specialized builder classes:

- **`LLMBuilder`**: Builds TensorRT engines for text-only language models and multimodal models, including support for speculative decoding (EAGLE3, DFlash, DSpark, MTP) and LoRA adapters. Defined in [cpp/builder/llmBuilder.h:113-119]().
- **`VisualBuilder`**: Builds TensorRT engines for vision transformers (InternVL, Phi-4-MM, Qwen-VL). Defined in [cpp/builder/visualBuilder.h]().
- **`AudioBuilder`**: Builds TensorRT engines for audio encoders (Qwen3-ASR, Nemotron-3.5-ASR).
- **`ActionBuilder`**: Builds TensorRT engines for action/trajectory models (Alpamayo 1).

The library utilizes `nvonnxparser` to parse ONNX models and `nvinfer` to generate TensorRT engines as defined in [cmake/FindTensorRT.cmake:34-35]().

Sources: [cmake/FindTensorRT.cmake:34-35](), [cpp/builder/llmBuilder.cpp:37-43](), [cpp/builder/builderUtils.h:97-102](), [cpp/builder/llmBuilder.h:113-119]()

---

## Build System Integration

The following diagram bridges build-time conceptual entities to their exact C++ code representations and targets.

**Diagram: Build-Time Entity Space Mapping**
```mermaid
graph LR
    subgraph "StaticLibraryDefinition"
        BUILDER_SRCS["BUILDER_CPP_SRCS<br/>cpp/builder/*.cpp"]
        UTILS_SRCS["cpp/builder/builderUtils.cpp"]
    end
    
    subgraph "edgellmBuilderLibrary"
        LIB["edgellmBuilder<br/>STATIC"]
    end
    
    subgraph "ExternalDependencies"
        ONNX_PARSER["TensorRT::OnnxParser<br/>libnvonnxparser.so"]
        TRT_INFER["TensorRT::TensorRT<br/>nvinfer1::IBuilder"]
        JSON_LIB["nlohmann::json"]
    end
    
    subgraph "Consumers"
        LLM_BUILD["llm_build executable"]
    end
    
    BUILDER_SRCS --> LIB
    UTILS_SRCS --> LIB
    ONNX_PARSER --> LIB
    TRT_INFER --> LIB
    JSON_LIB --> LIB
    LIB --> LLM_BUILD
```
Sources: [cmake/FindTensorRT.cmake:117-133](), [cpp/builder/builderUtils.h:20-27](), [cpp/builder/llmBuilder.cpp:18-25]()

---

## LLMBuilder Class

### Class Structure and Build Flow

The `LLMBuilder::build()` method orchestrates the entire engine building process. Key steps include applying compile workarounds for specific TensorRT versions via `applyCompileWorkarounds()` [cpp/builder/builderUtils.cpp:52-93](), loading custom plugins, parsing the ONNX model, and configuring optimization profiles.

**Diagram: LLMBuilder Execution Flow**
```mermaid
graph TD
    subgraph "LLMBuilderInterface"
        CONSTRUCTOR["LLMBuilder::LLMBuilder()<br/>onnxDir, engineDir, config"]
        BUILD_METHOD["LLMBuilder::build()<br/>returns bool"]
    end
    
    subgraph "InternalBuildPipeline"
        WORKAROUNDS["applyCompileWorkarounds()<br/>Set __LUNOWUD flags"]
        LOAD_PLUGIN["loadEdgellmPluginLib()<br/>Load NvInfer_edgellm_plugin.so"]
        PARSE_CONFIG["LLMBuilder::parseConfig()<br/>Read config.json"]
        CREATE_BUILDER["builder::createBuilderAndNetwork()"]
        PARSE_ONNX["builder::parseOnnxModel()<br/>model.onnx or lora_model.onnx"]
        DFLASH_CFG["edgellm_dflash_configure_pages_per_slot<br/>(if DFlash/DSpark draft)"]
        SETUP_PROFILES["LLMBuilder::setupLLMOptimizationProfiles()"]
        BUILD_ENGINE["builder::buildAndSerializeEngine()"]
        SAVE_ENGINE["Write to *.engine"]
        COPY_FILES["LLMBuilder::copyConfig()<br/>copyTokenizerFiles()<br/>copyEagleFiles()"]
    end
    
    CONSTRUCTOR --> BUILD_METHOD
    BUILD_METHOD --> WORKAROUNDS
    WORKAROUNDS --> LOAD_PLUGIN
    LOAD_PLUGIN --> PARSE_CONFIG
    PARSE_CONFIG --> CREATE_BUILDER
    CREATE_BUILDER --> PARSE_ONNX
    PARSE_ONNX --> DFLASH_CFG
    DFLASH_CFG --> SETUP_PROFILES
    SETUP_PROFILES --> BUILD_ENGINE
    BUILD_ENGINE --> SAVE_ENGINE
    SAVE_ENGINE --> COPY_FILES
```
Sources: [cpp/builder/llmBuilder.cpp:121-238](), [cpp/builder/builderUtils.cpp:52-86]()

---

### Optimization Profile Setup

The `LLMBuilder` creates two profiles: `contextProfile` and `generationProfile` [cpp/builder/llmBuilder.cpp:416-417](). These define min/opt/max dimensions for all dynamic input tensors.

```mermaid
graph TB
    subgraph "setupLLMOptimizationProfiles()"
        ENTRY["Entry Point"]
        CREATE_PROFILES["Create contextProfile and<br/>generationProfile"]
        
        COMMON["setupCommonProfiles()<br/>kContextLengths, kRopeCosSin"]
        
        SPEC_CHECK{"specDraft or<br/>specBase?"}
        VANILLA["setupVanillaProfiles()<br/>kInputIds, kLastTokenIds"]
        SPEC["setupSpeculativeProfiles()<br/>kInputIds, kAttentionMask"]
        
        VLM_CHECK{"isVlm?"}
        VLM["setupVLMProfiles()<br/>kImageEmbeds"]
        
        LORA_CHECK{"maxLoraRank > 0?"}
        LORA["setupLoraProfiles()<br/>lora_A.*, lora_B.*"]
        
        KV_CACHE["setupKVCacheProfiles()<br/>kvcache_*"]
        
        ADD_PROFILES["config->addOptimizationProfile()"]
    end
    
    ENTRY --> CREATE_PROFILES
    CREATE_PROFILES --> COMMON
    COMMON --> SPEC_CHECK
    SPEC_CHECK -->|No| VANILLA
    SPEC_CHECK -->|Yes| SPEC
    VANILLA --> VLM_CHECK
    SPEC --> VLM_CHECK
    VLM_CHECK -->|Yes| VLM
    VLM_CHECK -->|No| LORA_CHECK
    VLM --> LORA_CHECK
    LORA_CHECK -->|Yes| LORA
    LORA_CHECK -->|No| ADD_PROFILES
    LORA --> ADD_PROFILES
    COMMON --> KV_CACHE
```
Sources: [cpp/builder/llmBuilder.cpp:410-454]()

---

### Common Profiles

All models require core optimization profiles handled in `setupCommonProfiles` [cpp/builder/llmBuilder.cpp:456]():

| Input Binding | Context Profile (min, opt, max) | Generation Profile (min, opt, max) | Purpose |
|---------------|----------------------------------|-------------------------------------|---------|
| `kContextLengths` | (1), (maxBS), (maxBS) | (1), (maxBS), (maxBS) | Active tokens per sequence |
| `kRopeCosSin` | (1, maxKVCap, rotDim) to (maxBS, maxKVCap, rotDim) | Same as context | Rotary embeddings |
| `kKVCacheStartIndex` | (0) to (maxBS) | (1) to (maxBS) | KV cache write offset |
| `kvcache_*` | (maxBS, 2, heads, 0, hDim) to (maxBS, 2, heads, poolPages, hDim) | Same as context | Paged KV cache pool |

Sources: [cpp/builder/llmBuilder.cpp:456-488](), [cpp/builder/llmBuilder.cpp:710-730]()

---

### Speculative Decoding Profiles

For speculative models (EAGLE3, DFlash, DSpark, MTP), `setupSpeculativeProfiles` [cpp/builder/llmBuilder.cpp:511]() manages tree-based input shapes:

- **`kInputIds`**: Context [1, 1] to [maxBS, maxInputLen]; Generation [1, 1] to [maxBS, maxTreeSize] [cpp/builder/llmBuilder.cpp:517-535]().
- **`kAttentionMask`**: Specifically for tree attention, shapes up to [maxBS, 1, maxTreeSize, maxTreeSize] [cpp/builder/llmBuilder.cpp:537-550]().
- **`kDraftModelHiddenStates`**: Used by draft models to receive base model state [cpp/builder/llmBuilder.cpp:552-564]().

Sources: [cpp/builder/llmBuilder.cpp:511-574]()

---

## Utility Functions in builderUtils

### Compile Workarounds

`applyCompileWorkarounds()` [cpp/builder/builderUtils.cpp:52-93]() applies environment variable flags (`__LUNOWUD`) to bypass known TensorRT compiler issues, such as dual-GEMM fusion miscompilations on Blackwell (`sm12x`) or specific MLIR autotuning settings.

Sources: [cpp/builder/builderUtils.cpp:52-93]()

### Profile Management

- `setOptimizationProfile`: Sets `kMIN`, `kOPT`, and `kMAX` dimensions for a named input [cpp/builder/builderUtils.cpp:148-159]().
- `checkOptimizationProfileDims`: Validates that `min <= opt <= max` across dimensions [cpp/builder/builderUtils.cpp:119-138]().

Sources: [cpp/builder/builderUtils.cpp:119-159]()

### Engine Building

`buildAndSerializeEngine` triggers the TensorRT build process, monitors memory if supported (TRT >= 10.6), and serializes the resulting `ICudaEngine` to disk.

Sources: [cpp/builder/builderUtils.cpp:258-294]()

---

## Configuration Management

After building the engine, `LLMBuilder` serializes a combined configuration file containing both original model metadata and builder-specific parameters (e.g., `max_batch_size`, `max_kv_pool_pages`).

| Method | Files Copied | Conditions |
|--------|-------------|------------|
| `copyConfig()` | `config.json` | Always (includes `builder_config`) [cpp/builder/llmBuilder.cpp:732]() |
| `copyTokenizerFiles()` | `tokenizer.json`, `tokenizer_config.json` | Skipped for `specDraft` [cpp/builder/llmBuilder.cpp:771]() |
| `copyEagleFiles()` | `d2t.safetensors` | Only for `eagle3` draft [cpp/builder/llmBuilder.cpp:802]() |
| `copyVocabMappingFiles()` | `vocab_map.safetensors` | If `reduced_vocab_size` is active [cpp/builder/llmBuilder.cpp:816]() |

Sources: [cpp/builder/llmBuilder.cpp:732-841](), [cpp/builder/llmBuilder.h:83-103]()

---

## Error Handling

The library uses a combination of boolean return values and logging checks for validation:

| Component | Validation | Action |
|-----------|------------|--------|
| `LLMBuilderConfig` | `resolvedKVPoolPages()` [cpp/builder/llmBuilder.h:59-79]() | Throws `std::runtime_error` on invalid sizes |
| ONNX Parser | `parseOnnxModel()` [cpp/builder/builderUtils.cpp:226-256]() | Logs parser errors and returns `nullptr` |
| Builder | `createBuilderAndNetwork()` [cpp/builder/builderUtils.cpp:189-209]() | Logs failure and returns `{nullptr, nullptr}` |

Sources: [cpp/builder/llmBuilder.h:59-79](), [cpp/builder/builderUtils.cpp:189-256]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/bindingNames.h](cpp/common/bindingNames.h)
- [cpp/common/checkMacros.h](cpp/common/checkMacros.h)
- [cpp/common/fileUtils.cpp](cpp/common/fileUtils.cpp)
- [cpp/common/fileUtils.h](cpp/common/fileUtils.h)
- [cpp/common/hashUtils.h](cpp/common/hashUtils.h)
- [cpp/common/inputLimits.h](cpp/common/inputLimits.h)
- [cpp/common/logger.h](cpp/common/logger.h)
- [cpp/common/mathUtils.h](cpp/common/mathUtils.h)
- [cpp/common/mmapReader.cpp](cpp/common/mmapReader.cpp)
- [cpp/common/mmapReader.h](cpp/common/mmapReader.h)
- [cpp/common/ropeUtils.h](cpp/common/ropeUtils.h)
- [cpp/common/safetensorsUtils.cpp](cpp/common/safetensorsUtils.cpp)
- [cpp/common/safetensorsUtils.h](cpp/common/safetensorsUtils.h)

</details>



## Purpose and Scope

The `cpp/common` directory provides the fundamental building blocks, utility functions, macros, and data structures shared across all libraries in the `TensorRT-Edge-LLM` framework (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, and `edgellmBuilder`). This page documents these underlying utilities, including safety checks, logging infrastructure, input validation bounds, memory-mapped file I/O, safetensors checkpoint serialization, hashing helpers, math and safe-cast routines, RoPE configuration utilities, and unified tensor binding names.

---

## 1. Core Macros, Error Checking, and Logging

Robust execution on edge hardware requires strict precondition validation, specialized CUDA error checking, and structured logging that integrates cleanly with TensorRT's `nvinfer1::ILogger` interface.

### Precondition and CUDA Check Macros
`cpp/common/checkMacros.h` defines assertion macros (`ELLM_CHECK`) and error-checking wrappers for both the CUDA Runtime (`CUDA_CHECK`) and CUDA Driver API (`CUDA_DRIVER_CHECK`) [cpp/common/checkMacros.h:95-138](). 
* `ELLM_CHECK(cond, msg)` evaluates `cond` and throws a `std::runtime_error` prefixed with the source file and line number if the condition fails [cpp/common/checkMacros.h:95-113](). The message expression is lazily evaluated.
* `CUDA_CHECK(stat)` wraps CUDA runtime calls via `_checkCuda` [cpp/common/checkMacros.h:57-64,121-125]().
* `CUDA_DRIVER_CHECK(stat)` wraps driver calls via `_checkCudaDriver` [cpp/common/checkNav.h (or checkMacros.h):75-87,133-137]().

### Logging Infrastructure
The logging system (`cpp/common/logger.h`) defines `EdgeLLMLogger`, which implements the `nvinfer1::ILogger` interface to capture internal TensorRT messages and bridge them into the framework's logging stream [cpp/common/logger.h:72-119](). It utilizes an immortal process-wide singleton (`instance()`) to prevent use-after-free races during global plugin registry destruction [cpp/common/logger.h:75-95](). Source locations are tracked automatically using the `SourceLocation` struct [cpp/common/logger.h:43-61]().

### Input Limits and DoS Prevention
`cpp/common/inputLimits.h` defines centralization guardrails under `trt_edgellm::limits` to prevent Denial-of-Service attacks and out-of-memory errors during request parsing and tokenization [cpp/common/inputLimits.h:22-75](). This includes upper bounds for batch sizes (`kReasonableMaxBatchSize = 16`), maximum message sizes (`kMaxMessageContentSizeBytes = 128 * 1024`), and guided-decoding guide byte limits (`kMaxGuidedDecodingGuideBytes = 128 * 1024`) [cpp/common/inputLimits.h:32-55]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Request Validation Check"] -->|Fails| B["Throw std::runtime_error"]
        C["CUDA API Execution"] -->|Error Code != cudaSuccess| D["Translate to Exception"]
    end

    subgraph Code Entity Space
        A --> E["ELLM_CHECK(cond, msg)" --> F["cpp/common/checkMacros.h:106"]
        C --> G["CUDA_CHECK(stat)" --> H["cpp/common/checkMacros.h:121"]
        E --> I["trt_edgellm::check::_checkCuda" --> J["cpp/common/checkMacros.h:57"]
        G --> I
        K["TensorRT Internal Log"] --> L["EdgeLLMLogger::log" --> M["cpp/common/logger.h:107"]
    end
```
*Sources: `cpp/common/checkMacros.h`, `cpp/common/logger.h`, `cpp/common/inputLimits.h`*

---

## 2. File I/O and Memory-Mapped Files

Efficient loading of large model weights and configuration files is handled by file utilities (`cpp/common/fileUtils.h`) and memory-mapped file abstractions (`cpp/common/mmapReader.h`).

* **File Utilities**: `copyFile(srcPath, dstPath)` safely copies files using `std::filesystem`, catching exceptions and logging errors internally [cpp/common/fileUtils.cpp:29-62]().
* **Memory-Mapped Reader (`MmapReader`)**: `MmapReader` maps file contents directly into virtual memory without intermediate host copies, supporting both POSIX (`mmap`/`munmap`) and Windows (`CreateFileMappingW`/`MapViewOfFile`) platforms [cpp/common/mmapReader.cpp:28-159](). It provides two operation modes: `Mode::kReadOnly` and `Mode::kCopyOnWrite` [cpp/common/mmapReader.h:38-44]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Open safetensors Checkpoint"] --> B["Map File into Virtual Memory"]
        B --> C["Zero-Copy Byte Pointer Access"]
    end

    subgraph Code Entity Space
        A --> D["MmapReader::loadFile" --> E["cpp/common/mmapReader.cpp:79"]
        D --> F["open() / CreateFileW()" --> G["cpp/common/mmapReader.cpp:86"]
        B --> H["mmap() / MapViewOfFile()" --> I["cpp/common/mmapReader.cpp:112"]
        C --> J["MmapReader::getByteData()" --> K["cpp/common/mmapReader.h:79"]
        C --> L["MmapReader::getData()" --> M["cpp/common/mmapReader.h:83"]
    end
```
*Sources: `cpp/common/fileUtils.h`, `cpp/common/fileUtils.cpp`, `cpp/common/mmapReader.h`, `cpp/common/mmapReader.cpp`*

---

## 3. Safetensors I/O Utilities

`cpp/common/safetensorsUtils.cpp` and its header provide parsers and serialization helpers for the `safetensors` format, which is extensively used for checkpoint loading, speculative decoding sidecars, and auxiliary adapter weights.

* **Metadata Parsing**: `parseMetadata(data, bytes, source)` inspects the JSON header of a safetensors buffer, extracts tensor dimensions, data offsets, and data types, returning a `FileMetadata` structure [cpp/common/safetensorsUtils.cpp:104-168]().
* **Data Type Mapping**: `dataTypeFromString(dtype)` and `dataTypeToString(dataType)` translate between string representations (`"F32"`, `"F16"`, `"BF16"`, `"F8_E4M3"`, etc.) and TensorRT's `nvinfer1::DataType` [cpp/common/safetensorsUtils.cpp:44-102]().

*Sources: `cpp/common/safetensorsUtils.h`, `cpp/common/safetensorsUtils.cpp`*

---

## 4. Hashing, Math, and Safe Integer Operations

### Hashing Utilities (`hashUtils.h`)
`trt_edgellm::hash_utils` implements Boost-style hash combining (`hashCombine`) and specialization for `std::tuple` hashing (`Hash<std::tuple<Args...>>`), enabling high-performance composite key lookups in runtime maps like `HashMap` [cpp/common/hashUtils.h:40-77]().

### Safe Integer Operations (`mathUtils.h`)
`trt_edgellm::math` provides C++17 equivalents of C++20 integer comparison features (`math::less`) to prevent sign-conversion warnings and undefined behavior [cpp/common/mathUtils.h:101-138](). It also defines custom exceptions `OverflowError` and `UnderflowError` for safe casting [cpp/common/mathUtils.h:146-178]().

### RoPE Utilities (`ropeUtils.h`)
`getRotaryDim(configJson, headDim)` calculates the rotary dimension for attention heads [cpp/common/ropeUtils.h:50-63](). It inspects configuration structures (including `rope_scaling` types like proportional RoPE and partial rotary factors) to determine the exact cos/sin cache width required by attention plugins [cpp/common/ropeUtils.h:50-63]().

*Sources: `cpp/common/hashUtils.h`, `cpp/common/mathUtils.h`, `cpp/common/ropeUtils.h`*

---

## 5. Unified Tensor Binding Names

`cpp/common/bindingNames.h` defines a centralized namespace `trt_edgellm::binding_names` containing all standard tensor binding strings used by TensorRT engines across both builder and runtime components [cpp/common/bindingNames.h:22-33]().

| Binding Constant | String Identifier | Description & Tensor Shape |
| :--- | :--- | :--- |
| `kInputsEmbeds` | `"inputs_embeds"` | Ragged input embeddings tensor: `[physical_tokens, hidden_size]` (`FLOAT16`) [cpp/common/bindingNames.h:40-44]() |
| `kPositions` | `"positions"` | Token-aligned absolute positions: `[T_exec]` (`INT32`) [cpp/common/bindingNames.h:46]() |
| `kQueryStartOffsets` | `"query_start_offsets"` | Physical entry starts: `[N + 1]` (`INT32`) [cpp/common/bindingNames.h:48]() |
| `kQueryLengths` | `"query_lengths"` | Logical per-entry lengths: `[N]` (`INT32`) [cpp/common/bindingNames.h:50]() |
| `kLogits` | `"logits"` | Output probability distribution over vocabulary (`FLOAT32`) [cpp/common/bindingNames.h:118-121]() |
| `kOutputHiddenStates` | `"hidden_states"` | Intermediate representations for speculative decoding (`FLOAT16`) [cpp/common/bindingNames.h:125-129]() |
| `kDFlashTargetHiddenConcat` | `"dflash_target_hidden_concat"` | Cached speculative draft target hidden concatenation [cpp/common/bindingNames.h:143-147]() |

*Sources: `cpp/common/bindingNames.h`*

---

# Page: Runtime Components

# Runtime Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/executionPhase.h](cpp/common/executionPhase.h)
- [cpp/common/pagedKvTypes.h](cpp/common/pagedKvTypes.h)

</details>



## Purpose and Scope

This page documents the runtime architecture and components responsible for executing LLM inference on edge devices. The runtime system manages memory allocations, coordinates TensorRT engine execution across distinct execution phases, and orchestrates the inference pipeline from input tokens to final output generation. 

The core of the runtime is built around foundational classes such as `rt::Tensor` for buffer management, `rt::ExecutionPhase` for tracking generation stages [cpp/common/executionPhase.h:28-38](), and paged memory structures defined in `pagedKvTypes.h` [cpp/common/pagedKvTypes.h:27-31]().

**Sources:** [cpp/common/executionPhase.h:28-38](), [cpp/common/pagedKvTypes.h:27-31]()

---

## Runtime Architecture Overview

The runtime system implements a modular architecture centered around composable execution units that bridge high-level inference requests and low-level TensorRT and CUDA operations.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["EdgeInferenceCoordinator"]
    end
    subgraph "CodeEntitySpace"
        B["rt::EngineExecutor"]
        C["rt::Tensor"]
        D["rt::ExecutionPhase"]
    end
    A --> B
    B --> C
    B --> D
```
**Sources:** [cpp/common/executionPhase.h:28-38]()

---

## Memory Management and Paged KV Cache

The runtime utilizes a structured memory management strategy to handle input/output tensors and large-scale KV caches efficiently on resource-constrained edge platforms. The layout relies on fixed-size token pages where the page size is defined as `kTOKENS_PER_PAGE = 128` [cpp/common/pagedKvTypes.h:27-31]().

Key memory calculations such as minimum pool pages and capacity limits are handled via utility functions like `computeMinimumKvPoolPages` and `resolveKvCacheCapacity` [cpp/common/pagedKvTypes.h:61-107]().

**Sources:** [cpp/common/pagedKvTypes.h:27-107]()

---

## Execution Flow and Data Handling

The runtime execution flow transitions through multiple distinct states depending on whether the request is undergoing context prefilling, chunking, or autoregressive decoding. These phases are formally tracked via `rt::ExecutionPhase` [cpp/common/executionPhase.h:28-38]().

```mermaid
sequenceDiagram
    participant Exec as "rt::EngineExecutor"
    participant Phase as "rt::ExecutionPhase"
    participant Tensor as "rt::Tensor"
    Exec->>Phase: "Select Phase (e.g. kContextPrefill / kAutoregressiveDecode)"
    Phase->>Tensor: "Prepare buffers for bindings"
    Tensor-->>Exec: "Execute TRT context"
```
**Sources:** [cpp/common/executionPhase.h:28-38]()

---

## Key Components and Child Pages Summary

For detailed information on specific runtime subsystems, refer to the child pages:
- [Tensor Memory Management](#4.3.1) — Deep dive into the `Tensor` class and consumer-producer design pattern.
- [Decoder and Sampler](#4.3.2) — Explain decoder component, sampler logic, KV cache management, streaming output, and the pluggable `DecodingStrategy` interface.
- [Paged KV-Cache Reuse](#4.3.3) — Document the `ContextCacheManager` system for paged KV-cache reuse across multi-turn requests.
- [Request Scheduling](#4.3.4) — Document `cpp/scheduler`: request queueing, batching, and scheduling policies driving the runtime execution loop.

**Sources:** [cpp/common/executionPhase.h:28-38](), [cpp/common/pagedKvTypes.h:27-107]()

---

# Page: Tensor Memory Management

# Tensor Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/safetensorsUtils.h](cpp/common/safetensorsUtils.h)

</details>



## Purpose and Scope

This document provides a deep dive into the `Tensor` class and the consumer-producer design pattern used for memory management in the `trt_edgellm` runtime. The `Tensor` class is the core abstraction that manages all runtime memory for inference operations, serving as the foundation for both vanilla and speculative decoding strategies.

The implementation is located in the `trt_edgellm::rt` namespace and provides a unified interface for CUDA device memory, pinned host memory allocations, and serialized tensor persistence.

**Sources:** [cpp/common/tensor.h:35-39](), [cpp/common/tensor.cpp:27-30](), [cpp/common/safetensorsUtils.h:27-32]()

---

## Overview

The `Tensor` class is a lightweight wrapper around memory buffers. It manages the lifecycle of memory and tracks metadata such as shape, data type, and device location. It is designed to bridge the gap between high-level runtime logic and low-level TensorRT engine execution.

### Natural Language to Code Entity Mapping

The following diagram maps conceptual memory management terms to their specific C++ class and function implementations in the codebase.

**Diagram: System Concepts to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SHAPE["Shape/Dimensions"]
        MEM["MemoryBuffer"]
        LOC["MemoryLocation"]
        TYPE["DataType"]
        UTIL["Strides/SizeUtils"]
    end

    subgraph "CodeEntitySpace"
        COORDS["class Coords<br/>(cpp/common/tensor.h)"]
        TENSOR["class Tensor<br/>(cpp/common/tensor.h)"]
        DEVTYPE["enum class DeviceType<br/>(cpp/common/tensor.h)"]
        DTYPE["enum class nvinfer1::DataType<br/>(NvInferRuntime.h)"]
        TUTILS["namespace utils<br/>(cpp/common/tensor.cpp)"]
    end

    SHAPE --- COORDS
    MEM --- TENSOR
    LOC --- DEVTYPE
    TYPE --- DTYPE
    UTIL --- TUTILS

    TENSOR -->|"uses"| COORDS
    TENSOR -->|"uses"| DEVTYPE
    TENSOR -->|"uses"| DTYPE
    TENSOR -->|"calls"| TUTILS
```
**Sources:** [cpp/common/tensor.h:41-45](), [cpp/common/tensor.h:85-86](), [cpp/common/tensor.h:221-222](), [cpp/common/tensor.cpp:32-33]()

---

## The Coords Class

The `Coords` class manages multi-dimensional shapes for tensors, supporting up to `kMAX_DIMS` (8) dimensions.

### Implementation Details
- **Storage**: Uses a fixed-size `std::array<int64_t, kMAX_DIMS>` to avoid heap allocations during shape manipulation [cpp/common/tensor.h:213-214]().
- **TRT Integration**: Provides `getTRTDims()` to convert internal shapes to `nvinfer1::Dims` required by the TensorRT API [cpp/common/tensor.cpp:117-126]().
- **Volume Calculation**: The `volume()` method calculates the total number of elements by multiplying all dimensions [cpp/common/tensor.cpp:103-115]().
- **Iterators**: Supports construction from iterator ranges or initializer lists for flexible shape definitions [cpp/common/tensor.h:138-152]().

**Sources:** [cpp/common/tensor.h:48-48](), [cpp/common/tensor.h:85-215](), [cpp/common/tensor.cpp:89-142]()

---

## The Tensor Class

The `Tensor` class implements a robust memory management policy. It can either **own** memory (allocating via `cudaMalloc` or `cudaMallocHost`) or **wrap** existing memory (acting as a non-owning view).

### Core Implementation
| Feature | Implementation Detail |
| :--- | :--- |
| **Ownership** | Controlled by `ownMemory` boolean. If true, `releaseResource()` calls `cudaFree` or `cudaFreeHost` [cpp/common/tensor.cpp:278-294](). |
| **Move Semantics** | Supports move construction and assignment to transfer ownership efficiently without copying data [cpp/common/tensor.cpp:218-267](). |
| **Reshaping** | `reshape()` allows changing dimensions without reallocating if the new volume fits within `memoryCapacity` [cpp/common/tensor.cpp:313-324](). |
| **Data Access** | `data<T>()` provides type-safe access to the underlying pointer with debug-time checks [cpp/common/tensor.h:351-361](). |
| **Sub-byte Types** | Currently, sub-byte types like `kINT4` or `kFP4` are explicitly prohibited during construction [cpp/common/tensor.cpp:147-154](). |

### Memory Allocation Flow
The following diagram illustrates how a `Tensor` is initialized and how memory is allocated based on the `DeviceType`.

**Diagram: Tensor Allocation Flow**
```mermaid
sequenceDiagram
    participant User
    participant Tensor as "Tensor::Tensor()"
    participant Utils as "utils::getTypeSize()"
    participant CUDA as "CUDA Runtime"

    User->>Tensor: Construct(shape, deviceType, dataType)
    Tensor->>Utils: getTypeSize(dataType)
    Utils-->>Tensor: size_t (e.g., 2 for kHALF)
    Tensor->>Tensor: Calculate memoryCapacity
    
    alt deviceType == kCPU
        Tensor->>CUDA: cudaMallocHost(&data, capacity)
    else deviceType == kGPU
        Tensor->>CUDA: cudaMalloc(&data, capacity)
    end
    
    CUDA-->>Tensor: pointer
    Tensor->>Tensor: Set ownMemory = true
    Tensor-->>User: Tensor Object
```
**Sources:** [cpp/common/tensor.cpp:144-175](), [cpp/common/tensor.cpp:35-72]()

---

## Consumer-Producer Design Pattern

The runtime utilizes a consumer-producer pattern to manage data flow between the engine execution (producer) and the sampling/post-processing logic (consumer).

### Pattern Roles
1. **Producer (Engine Runner)**: 
   - Pre-allocates `Tensor` objects for engine outputs.
   - Binds `tensor.data` pointers to TensorRT execution context.
   - Triggers `enqueueV3` to populate buffers.
2. **Consumer (Sampler/Decoder)**:
   - Receives `Tensor` objects from the runner.
   - Uses `tensor.toHost()` if results are needed on CPU for sampling [cpp/common/tensor.cpp:381]().
   - Accesses elements using `tensor.at<T>(coords)` [cpp/common/tensor.h:363-380]().

### Data Transfer Operations
The `Tensor` class provides built-in utilities for moving data between producers and consumers across different memory spaces:

- **`toHost()`**: Synchronously copies data from GPU to a CPU-allocated `Tensor` [cpp/common/tensor.cpp:381]().
- **`toDevice()`**: Synchronously copies data from CPU to a GPU-allocated `Tensor` [cpp/common/tensor.cpp:381]().
- **`copyFrom()`**: General-purpose copy between any two tensors, handling `cudaMemcpyDeviceToHost`, `DeviceToDevice`, etc., based on their `mDeviceType` [cpp/common/tensor.cpp:349-381]().

**Sources:** [cpp/common/tensor.cpp:349-381](), [cpp/common/tensor.h:320-336]()

---

## Tensor Serialization via Safetensors

The `trt_edgellm::rt::safetensors` namespace provides utilities for serializing and deserializing `Tensor` objects using the `safetensors` file format format. This enables efficient weight loading and checkpoint management without copying the underlying tensor payload pages prematurely.

### Key Structures and Functions
- **`TensorMetadata` & `FileMetadata`**: Parse and store metadata such as tensor names, data types (`nvinfer1::DataType`), shapes (`Coords`), byte offsets, and total byte sizes [cpp/common/safetensorsUtils.h:34-50]().
- **`saveSafetensors()`**: Serializes a collection of `Tensor` objects to a target file path using an asynchronous CUDA stream [cpp/common/safetensorsUtils.h:58-69]().
- **`loadSafetensors()`**: Populates a vector of self-owned `Tensor` instances from an input safetensors file [cpp/common/safetensorsUtils.h:71-82]().

**Sources:** [cpp/common/safetensorsUtils.h:27-86]()

---

## CUDA Hardware and Feature Detection

The runtime includes utilities to query hardware capabilities and manage scoped device changes, which are critical for correct tensor allocation on multi-GPU systems or specific architectures.

### Scoped Device Management
The `CudaDeviceGuard` class ensures that scoped initialization runs on a target device without leaking thread-local device changes back to the caller [cpp/common/cudaUtils.h:163-195]().

### Feature Detection
The codebase centralizes CUDA-version-based feature detection to avoid scattered preprocessor checks. This affects which data types the `Tensor` class and associated kernels can support.

| Feature Macro | Condition | Supported Data Types |
| :--- | :--- | :--- |
| `SUPPORTS_FP8` | CUDA >= 11.8 | `__nv_fp8_e4m3` [cpp/common/cudaMacros.h:52-57]() |
| `SUPPORTS_FP4` | CUDA >= 12.8 | `cuda_fp4.h` types [cpp/common/cudaMacros.h:65-70]() |

**Sources:** [cpp/common/cudaUtils.h:55-93](), [cpp/common/cudaMacros.h:26-70]()

---

## Formatting and Debugging Utilities

To facilitate debugging, the codebase includes utilities that implement sophisticated string formatting for tensors, mimicking PyTorch-style printing.

### Implementation of `toString()`
- **Recursive Building**: `buildStringRecursive` traverses the `Coords` to format multi-dimensional arrays.
- **Edge Item Logic**: For large tensors, it only prints the "head" and "tail" of data buffers to keep logs readable.
- **Type Handling**: Format functions handle conversion of `half`, `__nv_bfloat16`, and `__nv_fp8_e4m3` types to strings for logging, upcasting to `float` for precision control.

**Sources:** [cpp/common/tensorUtils.cpp:57-110](), [cpp/common/tensorUtils.cpp:124-209](), [cpp/common/tensor.cpp:381]()

---

# Page: Decoder and Sampler

# Decoder and Sampler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



## Purpose and Scope

This document explains the **Decoder** and **Sampler** components, which form the core of the autoregressive token generation pipeline in the TensorRT-Edge-LLM runtime. The decoder manages the inference loop that produces logits from the language model backbone, while the sampler implements token selection strategies to convert raw logits into output tokens. 

These components interact using a consumer-producer design pattern built upon the `Tensor` class for memory management. The architecture supports advanced execution paths, including KV cache management, streaming output, and a pluggable `DecodingStrategy` interface that handles specialized speculative decoding (EAGLE, DFlash, DSpark) and multi-token prediction (MTP) variants. Strategy selection and capability detection are driven by configuration utilities such as `configRevealsSpecDecode` defined in `[cpp/common/specDecodeConfigUtils.h:27-44]()`.

Sources: `[cpp/common/specDecodeConfigUtils.h:27-44]()`, `[cpp/common/tensor.h:221-222]()`

---

## Decoder Architecture and Strategy Configuration

The decoder manages the autoregressive inference loop, orchestrating the transition between processing the initial prompt (Context Phase) and generating subsequent tokens (Generation Phase). To accommodate different decoding modalities, the runtime inspects configuration JSON objects to determine whether speculative or multi-token prediction mechanisms are active.

The helper function `configRevealsSpecDecode` inspects top-level flags and builder configurations to detect features like EAGLE, MTP, DFlash, and DSpark:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigJSON["Engine Configuration JSON"]
        SpecCheck["Speculative Decoding Detection"]
    end
    
    subgraph "CodeEntitySpace"
        Utils["cpp/common/specDecodeConfigUtils.h"]
        Func["trt_edgellm::configRevealsSpecDecode"]
        Flags["Flags: eagle_base, mtp_base, dflash_base, dspark_base"]
    end
    
    ConfigJSON --> SpecCheck
    SpecCheck --> Utils
    Utils --> Func
    Func --> Flags
```

**Diagram: Strategy Configuration Detection**

Sources: `[cpp/common/specDecodeConfigUtils.h:27-44]()`

---

## Pluggable DecodingStrategy Interface

The execution behavior of the decoder is abstracted through the `DecodingStrategy` interface, allowing specialized execution loops for different model types.

| Strategy | Implementation Class / Reference | Use Case |
| :--- | :--- | :--- |
| **Standard** | `VanillaDecoder` | Standard autoregressive generation. |
| **Speculative** | `EagleDecoder` | Uses a draft model to predict multiple tokens, validated by the target model. |
| **Multi-Token** | `MTPDecoder` | Parallel prediction of multiple future tokens in a single forward pass. |
| **DFlash** | `DFlashDecoder` | Specialized speculative decoding using DDTree for Qwen3/3.5 hybrid models. |
| **DSpark** | `DSparkDecoder` | Speculative decoding with DDTree drafting for DSpark models. |
| **Diffusion** | `BlockDiffusionDecoder` | Non-autoregressive decoding for BlockDiffusion models. |
| **Gemma4** | `Gemma4MTPDecoder` | Unified MTP strategy for Gemma4 multimodal architectures. |

Supported engine markers detected by `configRevealsSpecDecode` include fields such as `eagle_base`, `is_eagle3_draft`, `mtp_base`, `is_mtp_draft`, `dflash_base`, `dflash_tree_base`, `is_dflash_draft`, `dspark_base`, `is_dspark_draft`, `gemma4_mtp_base`, and `gemma4_mtp_draft` [cpp/common/specDecodeConfigUtils.h:29-32]().

Sources: `[cpp/common/specDecodeConfigUtils.h:27-44]()`

---

## KV Cache Management and Paged Memory

The decoder maintains cross-step states using a Key-Value (KV) cache. The runtime utilizes a paged-KV layout with a fixed page size (`kTOKENS_PER_PAGE`) of 128 tokens [cpp/common/pagedKvTypes.h:27-27]().

For RoPE-based attention mechanisms, head dimensions and rotation parameters are managed via utility functions that support partial RoPE, LongRoPE, and Proportional RoPE variants [cpp/common/ropeUtils.h:50-63](). The maximum KV cache capacity is bounded by `kMAX_KV_CACHE_CAPACITY` to ensure page-aligned allocations fit within standard 32-bit integer addressing constraints [cpp/common/pagedKvTypes.h:37-37]().

Sources: `[cpp/common/pagedKvTypes.h:27-37]`, `[cpp/common/ropeUtils.h:50-63]()`

---

## Sampler Component and Token Selection

The sampler consumes raw logits produced by the decoder backbone and converts them into discrete token identifiers via GPU-accelerated sampling routines.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawLogits["Raw Model Logits"]
        FilteredTokens["Selected Output Token IDs"]
    end
    
    subgraph "CodeEntitySpace"
        TensorClass["trt_edgellm::rt::Tensor"]
        SamplerLogic["Sampler Execution Pipeline"]
        HashUtil["trt_edgellm::hashCombine"]
    end
    
    RawLogits --> TensorClass
    TensorClass --> SamplerLogic
    SamplerLogic --> HashUtil
    HashUtil --> FilteredTokens
```

**Diagram: Logit Processing and Sampler Pipeline**

Sources: `[cpp/common/tensor.h:221-233]()`, `[cpp/common/hashUtils.h:41-45]()`

---

## Consumer-Producer Tensor Interaction

The Decoder and Sampler communicate via the `trt_edgellm::rt::Tensor` class [cpp/common/tensor.h:221-233](). The decoder acts as the **Producer**, populating tensor buffers with logits generated by the TensorRT execution engine. The sampler acts as the **Consumer**, reading these buffers to execute sampling kernels and generate token IDs.

```mermaid
sequenceDiagram
    participant Decoder as "Decoder (Producer)"
    participant TensorObj as "trt_edgellm::rt::Tensor"
    participant Sampler as "Sampler (Consumer)"
    
    Decoder->>TensorObj: "Allocate and write output logits (GPU)"
    Note over TensorObj: "Logits buffer ready for consumption"
    Sampler->>TensorObj: "Access via data() / getByteData()"
    Sampler->>Sampler: "Execute multinomial / top-k / top-p sampling"
    Sampler-->>Decoder: "Return sampled token IDs for next iteration"
```

**Diagram: Producer-Consumer Sequence**

Sources: `[cpp/common/tensor.h:221-233]()`

---

# Page: Paged KV-Cache Reuse

# Paged KV-Cache Reuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/hashUtils.h](cpp/common/hashUtils.h)
- [cpp/common/pagedKvTypes.h](cpp/common/pagedKvTypes.h)

</details>



The `ContextCacheManager` is a sophisticated memory management system designed to optimize multi-turn Large Language Model (LLM) and Vision-Language Model (VLM) inference by reusing Key-Value (KV) cache data across requests. Introduced in version 0.10.0, this system utilizes a hashing mechanism to identify redundant prefix sequences and media content, significantly reducing computation during the context phase of subsequent requests.

## System Overview

In standard autoregressive decoding, the KV-cache stores the hidden states of all previously processed tokens. For multi-turn conversations or scenarios with static system prompts, recomputing these states is inefficient. The `ContextCacheManager` addresses this by partitioning the KV-cache into discrete pages and caching these pages based on the hash of the tokens (or media data) they represent.

### Key Components

*   **Block Hashing**: A mechanism to generate unique identifiers for sequences of tokens or media features.
*   **Eviction Planning**: A Least Recently Used (LRU) based strategy to manage the finite pool of KV pages.
*   **Cache Leases**: A locking mechanism to prevent pages currently in use by an active request from being evicted.
*   **Paged KV Layout**: A memory architecture where the KV-cache is not a contiguous buffer per sequence but a collection of indices into a global pool of pages.

Sources: [cpp/common/pagedKvTypes.h:26-61](), [cpp/common/hashUtils.h:26-78]()

## Implementation Details

### Paged KV Types and Constraints
The system operates on a fixed page size, defined by `kTOKENS_PER_PAGE` (set to 128) [cpp/common/pagedKvTypes.h:31](). The total capacity of the KV pool is constrained to ensure that indices fit within `int32_t` limits when considering both K and V components [cpp/common/pagedKvTypes.h:36-38]().

The runtime calculates the required page table dimensions using `computeMaxPagesPerSeq` [cpp/common/pagedKvTypes.h:55-58]() and determines the minimum pool size required for a specific batch configuration via `computeMinimumKvPoolPages` [cpp/common/pagedKvTypes.h:102-107]().

### Hashing Mechanism
The `ContextCacheManager` uses a composite hashing strategy to identify reusable blocks. It leverages a boost-style `hashCombine` algorithm to merge the hash of a new value into an existing seed [cpp/common/hashUtils.h:40-45]().

For complex keys, such as those involving multiple token IDs or media metadata, a `std::tuple` is hashed by successively applying `hashCombine` to each element [cpp/common/hashUtils.h:56-65](). This allows the system to differentiate between identical token sequences that might have different metadata (e.g., different visual embeddings in a VLM).

### Logical to Physical Mapping

The following diagram illustrates how the `ContextCacheManager` bridges the gap between the logical sequence of tokens and the physical pages in the GPU memory pool.

**Diagram: ContextCacheManager Entity Mapping**
```mermaid
graph TD
    subgraph "Logical Space (Request)"
        A["Request Tokens/Media"] -- "hashing" --> B["Block Hashes"]
        B -- "lookup" --> C["ContextCacheManager"]
    end
    subgraph "Code Entity Space (ContextCacheManager)"
        C --> D["HashMap<HashKey, PageIndex>"]
        D -- "references" --> E["PageManager"]
        E -- "tracks" --> F["LRU Eviction Queue"]
        E -- "manages" --> G["Active Leases"]
    end

    subgraph "Physical Space (GPU Memory)"
        G -- "index into" --> H["KV Pool (Tensors)"]
        H -- "contains" --> I["Page 0...N"]
    end
```
Sources: [cpp/common/hashUtils.h:75-76](), [cpp/common/pagedKvTypes.h:27-31]()

## Execution Flow

When a request arrives with `--enableContextReuse` active, the `EngineExecutor` interacts with the `ContextCacheManager` to determine which parts of the input can be skipped.

1.  **Prefix Matching**: The system hashes the input sequence in chunks of `kTOKENS_PER_PAGE`.
2.  **Cache Lookup**: It queries the `HashMap` to see if a physical page already exists for the hash of the current prefix.
3.  **Lease Acquisition**: If a match is found, the page's "lease" is renewed, moving it to the back of the LRU eviction queue.
4.  **Page Table Population**: The physical page indices are written into the request's page table, which is then passed to the `AttentionPlugin`.
5.  **Partial Context Computation**: Only the tokens that were *not* found in the cache (the suffix) are processed by the transformer layers. The resulting KV values are written into new pages allocated by the `ContextCacheManager`.

**Diagram: Context Reuse Data Flow**
```mermaid
sequenceDiagram
    participant R as Request
    participant CM as ContextCacheManager
    participant PT as PageTable (GPU)
    participant KVP as KV Pool (GPU)

    R->>CM: get_cached_pages(tokens, media)
    loop For each block of 128 tokens
        CM->>CM: compute_hash(block)
        alt Hash Hit
            CM->>CM: renew_lease(page_id)
            CM-->>R: return page_id
        else Hash Miss
            CM->>CM: allocate_free_page()
            CM-->>R: return new_page_id
        end
    end
    R->>PT: write page_ids
    R->>KVP: AttentionPlugin reads/writes via PT
```
Sources: [cpp/common/pagedKvTypes.h:27-31](), [cpp/common/hashUtils.h:41-45]()

## Media-Aware KV Reuse

For Vision-Language Models (VLMs), the `ContextCacheManager` supports media-aware reuse. Visual features are often static across multiple turns of a conversation about an image or video.

*   **Visual Hashing**: Instead of hashing raw pixel data, the system hashes the visual embeddings or a unique identifier associated with the media asset.
*   **Multimodal Alignment**: The cache ensures that the KV states for visual tokens are correctly aligned with the text tokens in the paged structure.

## Configuration and Flags

*   **`--enableContextReuse`**: A runtime flag introduced in 0.10.0 that enables the `ContextCacheManager`. Without this flag, the system defaults to standard paged KV-cache without cross-request persistence.
*   **`kMAX_KV_POOL_PAGES`**: Defines the upper bound of the global pool to prevent overflow of 32-bit signed integers when indexing [cpp/common/pagedKvTypes.h:38]().
*   **`kUNUSED_PAGE_ENTRY`**: A sentinel value (`-1`) used in the page table to indicate that a slot has no assigned physical page [cpp/common/pagedKvTypes.h:34]().

Sources: [cpp/common/pagedKvTypes.h:34-38](), [cpp/common/hashUtils.h:26-78]()

---

# Page: Request Scheduling

# Request Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/executionPhase.h](cpp/common/executionPhase.h)

</details>



The request scheduling subsystem (`cpp/scheduler`) governs how incoming inference requests are queued, batched, and transitioned through runtime execution loops in TensorRT-Edge-LLM. It balances latency and throughput by managing continuous batching, execution phase transitions, and resource allocation across diverse decoding strategies and model topologies.

---

## 1. Request Queueing and Lifecycle

The scheduler maintains incoming client requests in internal pending queues before dispatching them to the hardware execution engine (`EngineExecutor`). Requests progress through distinct lifecycle stages, mapping directly to engine execution phases that dictate tensor shapes, memory allocations (such as paged KV cache blocks), and kernel execution paths.

Sources: [cpp/common/executionPhase.h:28-38]()

---

## 2. Execution Phases and Scheduling Policies

To support hybrid execution paths—including standard autoregressive decoding, multi-token prediction (MTP), speculative decoding, chunked prefill, and diffusion models—the scheduler categorizes batch work units using the `ExecutionPhase` enumeration.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Request Arrival"] --> B["Context Prefill Phase"]
        B --> C["Autoregressive Decode Phase"]
        C --> D["Speculative Verification Phase"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["RequestQueue"] --> F["rt::ExecutionPhase::kContextPrefill"]
        F --> G["rt::ExecutionPhase::kAutoregressiveDecode"]
        G --> H["rt::ExecutionPhase::kSpecTargetVerify"]
    end

    A ==> E
    B ==> F
    C ==> G
    D ==> H

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Bridging Natural Language Execution States to `rt::ExecutionPhase` Code Entities.*

Sources: [cpp/common/executionPhase.h:28-38]()

### Supported Execution Phases

The runtime scheduler recognizes the following execution modes defined in `cpp/common/executionPhase.h`:
* `kContextPrefill` (`1`): Initial prompt processing for incoming requests.
* `kContextChunk` (`2`): Chunked prefill for long-context requests.
* `kAutoregressiveDecode` (`3`): Standard token-by-token generation phase.
* `kSpecDraftProposal` (`4`): Generating draft tokens during speculative decoding.
* `kSpecTargetVerify` (`5`): Verifying draft tokens against the target model.
* `kDiffusionDenoise` (`6`): Iterative denoising steps for diffusion-based backbones.
* `kDiffusionCommit` (`7`): Finalizing and committing diffusion-generated tokens.
* `kMixedPrefillDecode` (`8`): Reserved contract value (rejected by current backends).

Sources: [cpp/common/executionPhase.h:28-54]()

---

## 3. Batch Formation and Execution Loop Integration

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        I["SchedulerQueue"] --> J["BatchBuilder::formBatch"]
        J --> K{"Check Phase Type"}
        K -->|kContextPrefill| L["ExecutePrefillKernel"]
        K -->|kAutoregressiveDecode| M["ExecuteDecodeKernel"]
        K -->|kSpecTargetVerify| N["ExecuteVerificationKernel"]
        L --> O["EngineExecutor::execute"]
        M --> O
        N --> O
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Batch Formation and Phase Dispatch Flow via `ExecutionPhase`.*

The batching logic inspects active requests in the queue, groups them based on their current `ExecutionPhase`, and ensures that memory constraints (such as available KV cache blocks managed by `ContextCacheManager`) are satisfied before submitting the batch to the hardware runtime.

Sources: [cpp/common/executionPhase.h:28-54]()

---

# Page: TensorRT Plugins

# TensorRT Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/allReducePath.h](cpp/common/allReducePath.h)

</details>



## Purpose and Scope

This page documents the custom TensorRT plugin system in TensorRT-Edge-LLM. TensorRT plugins extend the framework's layer catalog by implementing custom operations not natively supported by TensorRT. The codebase provides the `NvInfer_edgellm_plugin` shared library containing specialized layers optimized for LLM and VLM inference on edge devices.

The plugin system supports a wide range of architectures including traditional Transformer attention, Mamba-based recurrent states, Gated Delta Nets (GDN), Mixture of Experts (MoE) with specialized precision like NVFP4, QSA attention, all-reduce communication paths, and DFlash KV cache updates.

For detailed information about the `AttentionPlugin` implementation supporting RoPE, longrope, static shape attention, FP8 KV cache, and speculative decoding tree attention, see [AttentionPlugin](#4.4.1). For the CUDA kernels used by plugins, see [edgellmKernels Library](#4.2.2).

**Sources:** [cpp/common/trtUtils.h:56-92](), [cpp/common/trtUtils.cpp:18-35]()

---

## TensorRT Plugin System Overview

TensorRT plugins enable custom layer implementations that integrate seamlessly with TensorRT's execution engine. In TensorRT-Edge-LLM, plugins are compiled into a shared library that is loaded dynamically at runtime.

```mermaid
graph TB
    subgraph "Build System"
        PLUGIN_SRC["cpp/plugins/*.cpp"]
        KERNELS["edgellmKernels Library"]
        PLUGIN_LIB["libNvInfer_edgellm_plugin.so"]
        
        PLUGIN_SRC --> PLUGIN_LIB
        KERNELS --> PLUGIN_LIB
    end
    
    subgraph "Initialization"
        LOADER["loadEdgellmPluginLib()"]
        ENV["EDGELLM_PLUGIN_PATH"]
        DLOPEN["dlopen(RTLD_NODELETE)"]
        INIT_FN["initEdgellmPlugins()"]
        
        LOADER --> ENV
        ENV --> DLOPEN
        DLOPEN --> INIT_FN
    end
    
    subgraph "Execution"
        ENGINE["ICudaEngine"]
        CONTEXT["IExecutionContext"]
        GRAPH["captureTRTCudaGraph()"]
        
        INIT_FN -- "Registers Plugins" --> ENGINE
        ENGINE --> CONTEXT
        CONTEXT --> GRAPH
    end
```

**Diagram: TensorRT Plugin Lifecycle** - Custom plugins are compiled into a shared library, loaded via `dlopen`, and their creators are registered with the TensorRT `IPluginRegistry`.

**Sources:** [cpp/common/trtUtils.h:39-92](), [cpp/common/trtUtils.cpp:94-98]()

---

## Plugin Loading and Management

The runtime utilizes `loadEdgellmPluginLib` to discover and initialize plugins. A critical detail is the use of `RTLD_NODELETE` to prevent crashes during engine destruction.

### Dynamic Loading Logic
1. **Environment Variable**: The system checks `EDGELLM_PLUGIN_PATH`. If not set, it defaults to `build/libNvInfer_edgellm_plugin.so` [cpp/common/trtUtils.h:62-72]().
2. **Library Handle**: `dlopen` is called with `RTLD_LAZY | RTLD_NODELETE`. The `RTLD_NODELETE` flag ensures the library stays mapped for the process lifetime, as TensorRT engines may use plugin code even after the handle is technically closed [cpp/common/trtUtils.h:74-76]().
3. **Plugin Initialization**: The symbol `initEdgellmPlugins` is resolved via `dlsym`. This function synchronizes the plugin's logging with the main `gLogger` and registers plugin creators with the global TensorRT registry [cpp/common/trtUtils.h:84-90]().

### Utility Functions
The `trtUtils` component provides additional support for managing plugin execution within the TensorRT context:
* **CUDA Graph Capture**: `captureTRTCudaGraph` captures the execution of a context (including plugins) into a `cudaGraph_t` for reduced launch overhead [cpp/common/trtUtils.cpp:485]().
* **Auxiliary Streams**: `setNonBlockingAuxStreams` manages non-blocking streams required by some plugins for internal parallelization [cpp/common/trtUtils.cpp:485]().

**Sources:** [cpp/common/trtUtils.h:39-182](), [cpp/common/trtUtils.cpp:485]()

---

## Supported Plugins

### 1. AttentionPlugin
The primary plugin for Transformer models. It supports static shape attention, RoPE, longrope, FP8 KV cache, and speculative decoding tree attention. For details, see [AttentionPlugin](#4.4.1).

### 2. Mamba and Recurrent Plugins
Used for SSM (State Space Model) architectures and linear-attention layers:
* **MambaPlugin**: Implements selective scan and convolution states for Mamba models.
* **GatedDeltaNet**: Specialized linear attention mechanism for recurrent models.

### 3. Mixture of Experts (MoE) Plugins
Supports high-performance routing and expert execution for mixture-of-experts models:
* **INT4/NVFP4 MoE**: Specialized kernels for low-precision expert weights (such as NVFP4 for Blackwell/GB100 targets).
* **Grouped MoE**: Optimizations for routing multiple tokens to expert subsets efficiently.

### 4. Specialized Attention and Communication Plugins
* **VIT Attention Plugin**: A specialized attention plugin optimized for Vision Transformers using `VitFmhaParams` [cpp/kernels/contextAttentionKernels/cuteDslFmhaParams.h:94-110]() and `FmhaV2VitParams` [cpp/kernels/contextAttentionKernels/cuteDslFmhaParams.h:141-158]().
* **QSA Attention Plugin**: Dedicated plugin supporting QSA attention mechanisms.
* **All-Reduce Plugins**: Leverages communication paths like `AllReducePathType::kNccl` for multi-device tensor parallelism [cpp/common/allReducePath.h:20-37]().
* **DFlash Target KV Cache Update Plugin**: Specialized plugin for DFlash speculative decoding that updates the target model's KV cache based on verified tokens from the draft model.

**Sources:** [cpp/common/allReducePath.h:20-37](), [cpp/kernels/contextAttentionKernels/cuteDslFmhaParams.h:94-158]()

---

## Kernel Interface and CuTe DSL Integration

Modern plugins in TensorRT-Edge-LLM leverage the **CuTe DSL** for kernel generation. The plugin layer interacts with these kernels using structured parameter bundles defined in `cuteDslFmhaParams.h`.

```mermaid
graph TD
    subgraph "PluginLayer"
        ATTN_PLUG["AttentionPlugin"]
        VIT_PLUG["VitPlugin"]
    end

    subgraph "KernelParameterSpace"
        LLM_PARAMS["LlmFmhaParams"]
        PAGED_PARAMS["LlmFmhaPagedParams"]
        VIT_PARAMS["VitFmhaParams"]
    end

    subgraph "CuTeDSIRuntime"
        PACKED["makePackedTensor()"]
        STRIDED["makeStridedTensor()"]
        CUSEQ["makeCuSeqLenTensor()"]
    end

    ATTN_PLUG --> LLM_PARAMS
    ATTN_PLUG --> PAGED_PARAMS
    VIT_PLUG --> VIT_PARAMS

    LLM_PARAMS --> PACKED
    PAGED_PARAMS --> CUSEQ
    VIT_PARAMS --> STRIDED
```

**Diagram: Plugin to Kernel Parameter Mapping** - Shows how high-level plugins populate specific `Params` structs which are then converted into CuTe-compatible descriptors using `makePackedTensor` [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:112-124]() and `makeStridedTensor` [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:83-107]().

**Sources:** [cpp/kernels/contextAttentionKernels/cuteDslFmhaParams.h:37-158](), [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:83-137]()

---

## Data Type Support

Plugins interact with TensorRT using a variety of data types, mapped to human-readable strings for logging and debugging.

| TensorRT DataType | String Representation |
|-------------------|-----------------------|
| `kFLOAT`          | "FLOAT32"             |
| `kHALF`           | "FLOAT16"             |
| `kBF16`           | "BFLOAT16"            |
| `kFP8`            | "FLOAT8_E4M3"         |
| `kINT4`           | "INT4"                |
| `kE8M0`           | "FLOAT8_E8M0"         |

**Sources:** [cpp/common/trtUtils.h:186-210]()

---

## Engine Deserialization with Plugins

To handle large LLM engines efficiently on memory-constrained edge devices, `deserializeCudaEngineFromFile` uses a custom `FileStreamReaderV2`. This reader avoids mapping the entire engine plan into process memory by using a chunked transfer strategy with pinned host buffers [cpp/common/trtUtils.cpp:41-42]().

```mermaid
graph LR
    subgraph "FileStreamReaderV2"
        CHUNK["4MB Pinned Buffers"]
        DISK["Engine File (.plan)"]
        DEVICE["Device Memory"]
        
        DISK -- "readToHost" --> CHUNK
        CHUNK -- "cudaMemcpyAsync" --> DEVICE
    end
```

**Diagram: Optimized Engine Loading** - The `FileStreamReaderV2` uses a double-buffering scheme (`kEngineDeviceTransferBufferCount = 2`) to overlap disk I/O and device transfers during engine deserialization.

**Sources:** [cpp/common/trtUtils.cpp:41-154](), [cpp/common/trtUtils.cpp:208-212]()

---

# Page: AttentionPlugin

# AttentionPlugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/ropeUtils.h](cpp/common/ropeUtils.h)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the `AttentionPlugin`, a custom TensorRT plugin that implements optimized attention mechanisms for LLM and VLM inference. The plugin supports static-shape attention with Rotary Position Embeddings (RoPE), LongRoPE extensions, and specialized configurations for modern architectures like Qwen3 and Gemma4. It manages the dispatch of high-performance kernels including context-phase fused multi-head attention (FMHA), FP8 KV cache support, and speculative decoding tree attention.

A significant update is the integration of **CuTe DSL** for FMHA, providing optimized kernels for Blackwell (SM100/101/110) architectures and supporting complex vision-block bidirectional attention patterns.

Sources: `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:38-50]()`, `[cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:30-47]()`

---

## Overview

### What is AttentionPlugin

`AttentionPlugin` is a custom TensorRT `IPluginV2DynamicExt` implementation. It is specifically optimized for the static-shape, edge-deployment scenarios that TensorRT-Edge-LLM targets. The plugin acts as a high-level orchestrator that selects between different backend runners (e.g., legacy FMHA, XQA, or the CuTe DSL runner) based on the target hardware and model configuration.

```mermaid
graph TB
    subgraph "TensorRT_Engine"
        ONNX["ONNX_Model_Attention_Nodes"]
        PARSER["TensorRT_ONNX_Parser"]
        REGISTRY["Plugin_Registry"]
        ENGINE["Compiled_TRT_Engine_File"]
    end
    
    subgraph "NvInfer_edgellm_plugin_Library"
        PLUGIN_REG["initEdgellmPlugins"]
        ATTN_PLUGIN["AttentionPlugin_Class"]
        CREATOR["AttentionPluginCreator"]
    end
    
    subgraph "Kernel_Implementation_Space"
        KERNELS["edgellmKernels_Library"]
        CUTE_RUNNER["CuteDslFMHARunner"]
        UTIL_KERNELS["utilKernels.cu"]
        XQA["XQA_Kernels"]
    end
    
    ONNX --> PARSER
    PARSER --> REGISTRY
    PLUGIN_REG --> REGISTRY
    REGISTRY --> ATTN_PLUGIN
    CREATOR --> ATTN_PLUGIN
    ATTN_PLUGIN --> ENGINE
    
    ATTN_PLUGIN --> KERNELS
    KERNELS --> CUTE_RUNNER
    KERNELS --> XQA
    KERNELS --> UTIL_KERNELS
    
    ENGINE -.runtime execution.-> ATTN_PLUGIN
```

**Diagram: AttentionPlugin Registration and Execution Flow**

Sources: `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-55]()`, `[cpp/kernels/contextAttentionKernels/utilKernels.h:29-30]()`

### Why a Custom Plugin

The decision to implement a custom attention plugin rather than using TensorRT's native attention operators stems from several requirements:

| Requirement | Rationale |
|------------|-----------|
| **Blackwell Support** | Integration of CuTe DSL compiled kernels for SM100/101/110 `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:39-42]()`. |
| **Paged KV Cache** | Native support for paged KV pools with fixed token-per-page (128) layouts `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:105-112]()`. |
| **Vision Bidirectional Masking** | Ability to handle disjoint contiguous vision runs within a sequence using `bidirectionalBlockBegin/End` `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:134-139]()`. |
| **Skip-Softmax (BLASST)** | Optimized variant that skips negligible KV tiles in causal attention `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-98]()`. |

Sources: `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:88-98]()`, `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:132-140]()`

---

## Plugin Architecture

### CuTe DSL FMHA Runner

The `CuteDslFMHARunner` is the primary execution engine for Blackwell-class hardware. It manages AOT-compiled kernel modules for various head sizes (64, 128, 256, 512) and data types.

```mermaid
graph TD
    subgraph "CuteDslFMHARunner_Lifecycle"
        PREFLIGHT["preflightLlm / preflightPaged"]
        LOAD_VAR["detail::LazyKernelModule Loader"]
        RUN_DISPATCH["run / runPaged"]
        DESC_GEN["cuteDslTensorDescriptors"]
    end

    PREFLIGHT --> LOAD_VAR
    LOAD_VAR --> RUN_DISPATCH
    RUN_DISPATCH --> DESC_GEN
```

**Diagram: CuteDslFMHARunner Operation Flow**

The runner handles:
- **Variant Loading:** Uses `LazyKernelModule` to load `.cubin` modules like `fmha_d128_paged` only when needed `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:76-77]()`.
- **Paged KV Management:** Maps logical K/V TMA tiles to physical pages in a pool `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:107-112]()`.
- **Precision Handling:** Supports FP16 outputs even when inputs (Q/KV) are FP8 E4M3 `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:78-80]()`.

Sources: `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]()`, `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:105-143]()`

### Utility Kernels and Sequence Management

The plugin relies on `utilKernels.cu` to prepare the metadata required for fused kernels.

- **Sequence Length Calculation:** `calCuQCuKVSeqLensAndKVEndIdxs` computes the exclusive prefix-sum of sequence lengths and handles padding for `bottom_right_align` requirements in CuTe DSL `[cpp/kernels/contextAttentionKernels/utilKernels.h:68-70]()`.
- **Vision Block Processing:** `launchBuildVisionBlockRanges` expands vision-block IDs into per-position intervals, enabling bidirectional attention within vision segments while maintaining causal masks for text `[cpp/kernels/contextAttentionKernels/utilKernels.h:41-42]()`.
- **Layout Conversion:** `cvtKVLayoutBHSDToSplitKV` deinterleaves `[B, 2, H, S, D]` buffers into separate K and V tensors, applying FP8 dequantization if necessary `[cpp/kernels/contextAttentionKernels/utilKernels.h:85-86]()`.

Sources: `[cpp/kernels/contextAttentionKernels/utilKernels.cu:27-67]()`, `[cpp/kernels/contextAttentionKernels/utilKernels.cu:110-146]()`

---

## Features and Capabilities

### RoPE, LongRoPE, and Positional Embeddings

`AttentionPlugin` coordinates with common position embedding utilities defined in `cpp/common/ropeUtils.h`. The rotary dimension and scaling parameters are extracted to properly configure attention kernels for models utilizing variants like LongRoPE, MRoPE, proportional RoPE, and dynamic scaling.

- **Rotary Dimension Calculation:** The helper function `getRotaryDim` calculates the active rotary channels from the configuration JSON and full head dimension:
  ```cpp
  inline int64_t getRotaryDim(nlohmann::json const& configJson, int64_t headDim)
  ```
  For proportional RoPE, `getRotaryDim` returns the full `headDim`, whereas other variants scale by `partial_rotary_factor` `[cpp/common/ropeUtils.h:50-63]()`.

Sources: `[cpp/common/ropeUtils.h:1-65]()`

### Context FMHA Support

The `AttentionPlugin` supports a variety of attention configurations for the prefill phase:

| Feature | Description |
|-----------|-------------|
| **Sliding Window** | Supports sliding window attention via `slidingWindowSize` parameter `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:89-89]()`. |
| **Paged KV Cache** | Fixed 128 tokens per page layout for TMA-optimized access `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:111-112]()`. |
| **FP8 Input Scaling** | Supports `qScale`, `kScale`, and `vScale` for dequantization during the attention operation `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:91-93]()`. |
| **Skip-Softmax** | Approximate attention that skips P*V GEMM for negligible tiles (FP16 causal only) `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-98]()`. |

Sources: `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:65-70]`, `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:100-102]`

### Attention Scaling Logic

The plugin uses utility functions in `attentionScaleUtils.h` to manage the $1/\sqrt{d_k}$ multiplier.

- **Validation:** `validateAttentionScale` ensures the multiplier is finite and positive `[cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:30-34]()`.
- **Resolution:** `resolveAttentionScale` provides a default of $1/\sqrt{\text{headSize}}$ if no explicit scale is provided by the model configuration `[cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:37-47]()`.

Sources: `[cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:30-47]()`

---

## Implementation Details

### Vision Block Range Expansion

For multimodal models, the plugin must identify which tokens belong to the same vision "block" to apply bidirectional attention.

```mermaid
graph TD
    ID_IN["visionBlockIds_tensor"]
    LEN_IN["contextLengths_tensor"]
    KERNEL["buildVisionBlockRangesKernel"]
    SCAN_BEGIN["Linear_Scan_Backwards_Run_Start"]
    SCAN_END["Linear_Scan_Forwards_Run_End"]
    OUT["blockBegin_blockEnd_Tensors"]

    ID_IN --> KERNEL
    LEN_IN --> KERNEL
    KERNEL --> SCAN_BEGIN
    KERNEL --> SCAN_END
    SCAN_BEGIN --> OUT
    SCAN_END --> OUT
```

**Diagram: Vision Block Range Expansion Logic**

Sources: `[cpp/kernels/contextAttentionKernels/utilKernels.cu:110-146]()`

### Layout Deinterleaving

When using chunked-prefill or specific AOT kernels that require separate pointers, the plugin uses `cvtKVLayoutBHSDToSplitKV`. This kernel handles the transition from the runtime's interleaved KV format to the split format required by the FMHA backend.

| Parameter | Type | Description |
|-----------|------|-------------|
| `src` | `[B, 2, H, S, D]` | Interleaved source (FP16 or FP8) |
| `kDst` / `vDst` | `[B, S, H, D]` | Separate FP16 destinations |
| `kvScaleQuantOrig` | `[2]` | FP8 dequantization scales `[cpp/kernels/contextAttentionKernels/utilKernels.h:81-82]()` |

Sources: `[cpp/kernels/contextAttentionKernels/utilKernels.cu:169-173]()`, `[cpp/kernels/contextAttentionKernels/utilKernels.h:78-86]()`

---

## Runtime Integration

### Blackwell FMHA Dispatch

The `CuteDslFMHARunner::run` and `runPaged` methods are the primary entry points during TensorRT execution. They perform runtime checks to ensure the requested configuration (e.g., sliding window, FP8, speculative decoding tree attention structures) has a corresponding pre-loaded kernel variant.

- **SM Version Check:** Validates against SM100, 101, or 110 `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:39-42]()`.
- **Head Size Check:** Supports 64, 128, 256, and 512 `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:108-109]()`.

Sources: `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:106-116]()`, `[cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:100-143]()`

---

# Page: Experimental LLM Loader

# Experimental LLM Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `experimental/llm_loader` is a high-level Python frontend designed to simplify loading, quantizing, and exporting Large Language Models (LLMs) to ONNX for use with the TensorRT-Edge-LLM SDK [README.md:30](). It introduces a checkpoint-based workflow that abstracts away complex manual network construction, providing an `AutoModel` interface inspired by standard deep learning workflows.

This page provides a high-level overview of the experimental LLM loader, checkpoint parsing, LoRA support, weight serialization utilities, and the experimental server. 

---

## Overview

The `llm_loader` bridges raw model checkpoints (such as those from Hugging Face) and the optimized ONNX models required by the C++ `LLMBuilder` [cpp/builder/llmBuilder.cpp:37-75](). It handles configuration parsing, weight mapping, and integration of advanced features like quantization and low-rank adaptation.

### Key Components

| Component | Description |
| :--- | :--- |
| **AutoModel** | Central factory class for model instantiation based on configuration. |
| **Model Registry** | Maps `model_type` strings to specific Python implementation classes. |
| **Config Parsing** | Translates model configurations into parameters required by the runtime. |
| **Experimental Server** | OpenAI-compatible HTTP server for serving models [README.md:21](). |
| **Safetensors Utils** | C++ utilities for reading and writing model weights [cpp/common/safetensorsUtils.cpp:189-203](). |

### System Relationship

The following diagram illustrates how the `llm_loader` frontend interacts with the C++ builder and weight management subsystems, mapping natural concepts to code entities.

**Model Export and Weight Flow**
```mermaid
graph TD
    subgraph "Python Space (experimental/llm_loader)"
        A["AutoModel.from_pretrained()"] --> B["register_model() Registry"]
        B --> C["Model Implementation (e.g. Qwen3, InternVL3)"]
        C --> D["ONNX Export Logic"]
        D --> E["model.onnx / lora_model.onnx"]
        C --> F["Weights (.safetensors)"]
    end

    subgraph "C++ Space (edgellmBuilder & Common)"
        E --> G["LLMBuilder::build()"]
        G --> H["parseOnnxModel()"]
        H --> I["buildAndSerializeEngine()"]
        I --> J["llm.engine"]
        F -.-> K["loadSafetensors()"]
    end
    
    style E stroke-width:2px
    style G stroke-width:2px
```
Sources: [cpp/builder/llmBuilder.cpp:37-75](), [cpp/builder/llmBuilder.cpp:137-143](), [cpp/common/safetensorsUtils.cpp:189-203]()

---

## AutoModel and Model Registry

The `AutoModel` class provides a unified interface for loading diverse model architectures. By leveraging a central registry, it automatically dispatches loading requests to the appropriate implementation class (such as `Qwen3`, `Gemma4`, or `InternVL3`) using the `model_type` field present in the checkpoint's configuration.

This component also normalizes metadata parameters—such as `hidden_size`, `num_attention_heads`, and rotary embedding scales—ensuring correct configuration parsing for the underlying builders.

For details, see [AutoModel and Model Registry](#4.5.1).

Sources: [cpp/builder/llmBuilder.cpp:192-228]()

---

## LoRA Support

The experimental loader includes integrated support for Low-Rank Adaptation (LoRA). When a maximum LoRA rank (`max_lora_rank`) is specified during export, the loader modifies the ONNX graph structure to ingest LoRA adapter parameters dynamically.

The C++ `LLMBuilder` detects these structures, looking specifically for `lora_model.onnx` when LoRA is enabled, allowing runtime weight swapping without rebuilding TensorRT engines.

For details, see [LoRA Support](#7.4.2).

Sources: [cpp/builder/llmBuilder.cpp:65-74]()

---

## Experimental Server

The `experimental/server` module provides an OpenAI-compatible HTTP interface built on top of the `llm_loader` and Python LLM execution APIs [README.md:21](). It supports chat completions, audio endpoints, tool calling, and multimodal inputs.

For details, see [Experimental Server](#4.5.2).

**Server Entity Mapping**
```mermaid
graph LR
    subgraph "HTTP Endpoints"
        A["/v1/chat/completions"]
        B["/v1/audio/speech"]
        C["/v1/audio/transcriptions"]
    end

    subgraph "Python Server Logic (experimental/server)"
        A --> D["Server Application Handler"]
        B --> D
        C --> D
        D --> E["llm_loader / Python API"]
    end

    subgraph "C++ Runtime (edgellmCore)"
        E --> F["EngineExecutor / Runtime"]
    end
```
Sources: [README.md:21]()

---

## Weight Serialization (Safetensors)

The experimental loader relies heavily on the `safetensors` format for efficient weight handling. The C++ core provides `saveSafetensors` and `loadSafetensors` routines to interface cleanly with Python-exported artifacts [cpp/common/safetensorsUtils.cpp:189-203]().

Key capabilities include:
* **Data Type Mapping**: Translating between TensorRT `nvinfer1::DataType` and safetensors format descriptors (`F16`, `BF16`, `F8_E4M3`) [cpp/common/safetensorsUtils.cpp:44-59]().
* **Header Parsing**: Validating metadata structures and extracting tensor dimensions and byte offsets [cpp/common/safetensorsUtils.cpp:104-168]().
* **Memory Mapping**: Utilizing `MmapReader` for zero-copy weight ingestion [cpp/common/safetensorsUtils.cpp:21]().
* **Asynchronous Device Transfers**: Managing GPU/CPU copies during serialization via `cudaStream_t` [cpp/common/safetensorsUtils.h:69-82]().

Sources: [cpp/common/safetensorsUtils.cpp:43-84](), [cpp/common/safetensorsUtils.cpp:87-103](), [cpp/common/safetensorsUtils.cpp:189-203](), [cpp/common/safetensorsUtils.h:35-50]()

---

# Page: AutoModel and Model Registry

# AutoModel and Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the experimental Python-based `llm_loader` checkpoint processing and ONNX export frontend. It covers the `AutoModel` dispatch mechanism, the `register_model` registry system, supported model families, checkpoint configuration parsing, serialization utilities, and integration with the ONNX export pipeline.

## AutoModel Dispatch Mechanism

The `AutoModel` class acts as the primary programmatic entry point for loading model instances from checkpoint directories without requiring manual selection of specific architecture subclasses. This is accomplished via the `from_pretrained` method, which inspects the model's configuration file and dispatches loading tasks to the registered implementation class.

### Data Flow for Model Loading

The following diagram illustrates how `AutoModel.from_pretrained` resolves a model directory path into a concrete model instance and routes it to the ONNX export subsystem.

**Model Loading and Export Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Qwen/Qwen3-0.6B'"]
    end

    subgraph "Code Entity Space (llm_loader)"
        AM["AutoModel.from_pretrained()"]
        ConfigParser["Config Parser"]
        Registry["Model Registry"]
        ModelClass["Registered Model Class (e.g., Qwen3Model)"]
        Exporter["ONNX Exporter"]
    end

    UserRequest --> AM
    AM --> ConfigParser
    ConfigParser -- "architecture: Qwen3ForCausalLM" --> Registry
    Registry -- "Returns" --> ModelClass
    ModelClass -- "Instantiates" --> Instance["Model Instance"]
    Instance --> Exporter
    Exporter -- "Generates" --> ONNX["ONNX Graph"]
```
Sources: [experimental/llm_loader/README.md:1-20](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:20-24]()

---

## Model Registry and `register_model` API

The `llm_loader` package maintains a global model registry mapping HuggingFace `architectures` strings (defined in `config.json`) to internal implementation classes. Developers extend model support by decorating new model family implementations with `@register_model`.

### Supported Model Families

The registry supports diverse architectures across text, multimodal vision/audio, robotics, and speculative drafting:

| Model Family | Registered Architecture Keys | Primary Use Case |
| :--- | :--- | :--- |
| **Qwen3** | `Qwen3ForCausalLM` | Text Generation, ASR, TTS |
| **Gemma4** | `Gemma4ForCausalLM` | Multimodal (Unified Audio/Vision) |
| **NemotronH** | `NemotronHForCausalLM` | High-performance Chat |
| **InternVL3** | `InternVL3ForCausalLM` | Multimodal Vision-Language |
| **Alpamayo** | `Alpamayo1ActionModel` | Robotics/Trajectory Prediction |
| **Cosmos3** | `Cosmos3EdgeForCausalLM` | Multimodal Reasoning/Policy |
| **DiffusionGemma**| `DiffusionGemmaBackbone` | Non-autoregressive Decoding |
| **DSpark** | `DSparkDraftModel` | Speculative Decoding Drafting |

### Implementation Detail: `register_model`
When a model class is decorated with `@register_model`, it registers the class in a lookup dictionary keyed by model architecture strings. During `AutoModel.from_pretrained` execution, the loader reads `config.json`, extracts the `architectures` property, and instantiates the matching registered class.

Sources: [experimental/llm_loader/README.md:10-30]()

---

## Checkpoint Config Parsing

Prior to model instantiation, `llm_loader` parses model configuration files to map HuggingFace configuration parameters into internal formats necessary for ONNX graph generation and TensorRT engine compilation.

### Key Configuration Parameters
* **Hidden Size & Intermediate Size:** Defines transformer layer dimensions and feed-forward network widths.
* **Number of Heads:** Attention and Key-Value head counts, supporting Multi-Query Attention (MQA) and Grouped-Query Attention (GQA).
* **Activation Functions:** Maps activation strings (e.g., `silu`, `gelu`) to internal operator mappings.
* **Quantization Metadata:** Parses calibration data and scaling factors for FP8, NVFP4, or INT4 quantization formats.

**Config Parsing Logic**
```mermaid
graph LR
    subgraph "Input Files"
        JSON["config.json"]
        Quant["quant_config.json"]
    end

    subgraph "Code Entities"
        Parser["Config Parser"]
        ModelConfig["ModelConfig Object"]
    end

    JSON --> Parser
    Quant --> Parser
    Parser --> ModelConfig
    ModelConfig -- "Passed to" --> ModelClass["Model Class __init__"]
```
Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23](), [experimental/llm_loader/README.md:5-15]()

---

## Weights and Serialization Utilities

Weight loading and serialization across `llm_loader` and the C++ runtime utilize memory-mapped file access and `safetensors` deserialization utilities.

### Memory-Mapped I/O
The `trt_edgellm::file_io::MmapReader` class provides zero-copy file reading by mapping weight archives directly into virtual memory [cpp/common/mmapReader.h:35-36](). It supports both `kReadOnly` and `kCopyOnWrite` access modes [cpp/common/mmapReader.h:38-44]().

### Safetensors Integration
The runtime provides utilities for parsing and loading weights stored in `safetensors` format:
* **Metadata Parsing:** `parseMetadata` extracts JSON headers and byte offsets from memory-mapped buffers [cpp/common/safetensorsUtils.h:56-56]().
* **Type Mapping:** `dataTypeFromString` maps safetensors data type strings (e.g., `"F8_E4M3"`) to `nvinfer1::DataType` values [cpp/common/safetensorsUtils.cpp:80-102]().
* **Serialization:** `saveSafetensors` generates header metadata and raw payloads [cpp/common/safetensorsUtils.cpp:170-185]().

**Safetensors Loading Logic**
```mermaid
graph TD
    subgraph "File System"
        SF_File["model.safetensors"]
    end

    subgraph "Code Entity Space (trt_edgellm::rt::safetensors)"
        Mmap["MmapReader"]
        Parse["parseMetadata()"]
        DT["dataTypeFromString()"]
        Load["loadSafetensors()"]
    end

    SF_File --> Mmap
    Mmap -- "Data Pointer" --> Parse
    Parse -- "JSON Header" --> DT
    DT -- "TRT Types" --> Load
    Load -- "Returns" --> TensorVec["std::vector<Tensor>"]
```
Sources: [cpp/common/mmapReader.h:35-55](), [cpp/common/safetensorsUtils.h:35-69](), [cpp/common/safetensorsUtils.cpp:80-102]()

---

## Integration with Export Pipeline

The `AutoModel` interface powers the `tensorrt-edgellm-export-llm` command-line utility, executing the following sequence:

1. **Initialization:** `AutoModel.from_pretrained(model_dir)` loads configuration parameters and model weights.
2. **Weight Mapping:** The registered model class maps HuggingFace parameter names to internal target names in the ONNX graph.
3. **Graph Construction:** The model constructs its computational graph using the internal builder API.
4. **Serialization:** The resulting computational graph is exported to ONNX format for subsequent processing by `LLMBuilder` or `VisualBuilder`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

---

# Page: Experimental Server

# Experimental Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Experimental Server is a high-level Python-based component designed to provide a vLLM-style API and an OpenAI-compatible HTTP interface for TensorRT-Edge-LLM. Located under `experimental/server`, it leverages the `llm_loader` infrastructure to manage model loading, engine building, and inference execution, abstracting the underlying C++ runtime for ease of use in web services, rapid prototyping, and agentic integrations [README.md:34-42]().

## Overview and Purpose

The primary goal of the experimental server is to bridge the gap between the high-performance C++ core and standard web protocols. It allows developers to interact with models deployed on NVIDIA edge platforms using familiar tools and libraries that support the OpenAI Chat Completions API, audio endpoints, and structured tool-calling.

### Key Features
*   **OpenAI-Compatible Endpoint**: Implements the `/v1/chat/completions` REST API for text and multimodal interactions [README.md:20-21]().
*   **Audio Endpoints**: Provides `/v1/audio/speech` (TTS) and `/v1/audio/transcriptions` (ASR) endpoints supporting streaming and offline execution [README.md:23-24]().
*   **Media Handling**: Supports image and video inputs for vision-language models [README.md:23-24]().
*   **Tool-Calling and Structured Output**: Supports advanced LLM features including function calling and guided decoding via xgrammar [README.md:20-21]().
*   **High-Level Python LLM API**: Provides a simplified programmatic interface (`LLM` class) for model interaction within Python scripts [README.md:37-40]().
*   **Automated Pipeline**: Handles the transition from HuggingFace checkpoints to optimized TensorRT engines via `llm_loader` and `AutoModel` [README.md:34-34]().

**Sources:** [README.md:16-24](), [README.md:34-42]()

---

## System Architecture

The server acts as a FastAPI-based wrapper around the `llm_loader` frontend and the C++ `llm_inference` execution binary. It orchestrates the data flow from HTTP requests down to hardware-accelerated TensorRT inference kernels.

### Request Data Flow and Code Mapping

The following diagram illustrates how a natural language request maps to code entities across the Python and C++ layers:

**Title: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserChatRequest"]
    end

    subgraph "CodeEntitySpace"
        B["FastAPI:/v1/chat/completions"]
        C["LLM:generate()"]
        D["llm_loader:AutoModel"]
        E["llm_inference:Binary"]
        F["edgellmCore:EngineExecutor"]
        G["TensorRT:Engine"]
    end

    A -->|POST| B
    B -->|Calls| C
    C -->|Uses| D
    D -->|Spawns| E
    E -->|Loads| F
    F -->|Executes| G
```
**Sources:** [README.md:34-44](), [README.md:53-55]()

---

## Key Components

### 1. OpenAI-Compatible HTTP Server
The server implementation uses FastAPI to expose endpoints that mirror the OpenAI specification, facilitating seamless integration with existing orchestration frameworks.

*   **Chat Completions**: `/v1/chat/completions` handles text, image, and video payloads.
*   **Audio Processing**: `/v1/audio/speech` and `/v1/audio/transcriptions` handle speech synthesis and transcription tasks.
*   **Request Validation**: Parses JSON payloads containing messages, model identifiers, sampling parameters (`temperature`, `top_p`), `logit_bias`, and tool definitions.
*   **Streaming**: Delivers token chunks in real-time via Server-Sent Events (SSE).

### 2. High-Level Python LLM API
The `LLM` class provides a programmatic interface for Python applications, removing the need to manage C++ subprocesses or JSON files manually.

*   **Initialization**: `LLM(model_path, ...)` resolves the model configuration, triggers engine building if necessary, and initializes runtime resources [README.md:34-42]().
*   **Generation**: `LLM.generate(prompts, sampling_params)` executes synchronous or asynchronous inference runs.

### 3. Integration with `llm_loader`
The server delegates checkpoint parsing and engine generation to `llm_loader`. It dispatches execution paths using `AutoModel.from_pretrained` across supported architectures [README.md:34-34]().

**Title: Server Component Interaction Sequence**
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant FastAPI as "FastAPI:/v1/chat/completions"
    participant LLMAPI as "LLM:generate()"
    participant Loader as "llm_loader:AutoModel"
    participant Runtime as "llm_inference:Process"

    Client->>FastAPI: POST /v1/chat/completions
    FastAPI->>LLMAPI: generate(request_data)
    Note over LLMAPI, Loader: Check existing TensorRT engine
    LLMAPI->>Loader: load_and_build()
    Loader-->>LLMAPI: Engine Artifact Path
    LLMAPI->>Runtime: Start Subprocess (stdin/stdout)
    Runtime->>LLMAPI: Initialization Ready Signal
    LLMAPI->>Runtime: Write JSON I/O Payload
    Runtime-->>LLMAPI: Streamed Token Output
    LLMAPI-->>FastAPI: Yield Chunks
    FastAPI-->>Client: Server-Sent Events (SSE)
```
**Sources:** [README.md:34-44](), [README.md:53-55]()

---

## Utilities and Formatting

The server and underlying runtime use shared utilities for string formatting and error reporting. The `trt_edgellm::format::fmtstr` function provides a safe formatting wrapper utilized across C++ components to generate status logs for the Python server bridge [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:60-75]().

### String Formatting Logic
The string construction utility `vformat` performs safe memory allocation [cpp/common/stringUtils.cpp:38-58]():
1.  Calculates required buffer length via `vsnprintf` using `va_copy` [cpp/common/stringUtils.cpp:40-42]().
2.  Allocates a `std::string` buffer matching the calculated size plus null terminator [cpp/common/stringUtils.cpp:51-51]().
3.  Writes formatted text using `std::vsnprintf` [cpp/common/stringUtils.cpp:52-54]().
4.  Resizes the string to match the final output length [cpp/common/stringUtils.cpp:55-55]().

**Sources:** [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:38-75]()

---

## Configuration and Deployment

The server is configurable via CLI arguments or environment variables:
*   **Model Path**: Target directory containing model checkpoints or engines.
*   **Host/Port**: Network binding parameters for the HTTP server.
*   **Precision**: Target quantization mode (`FP8`, `NVFP4`, `INT4`) passed down to `llm_loader` [README.md:41-41]().

### Example Server Launch
Launch the experimental server using the module interface:
```bash
python3 -m tensorrt_edgellm.experimental.server --model_dir <path_to_model> --port 8000
```

## Implementation Summary

| Component | Responsibility |
| :--- | :--- |
| **FastAPI App** | Manages HTTP routing, request validation, and CORS policies. |
| **Streaming Handler** | Orchestrates Server-Sent Events (SSE) for low-latency token delivery. |
| **Process Manager** | Controls the lifecycle of the underlying C++ `llm_inference` subprocess. |
| **JSON Bridge** | Maps OpenAI-compliant JSON structures into the internal JSON schema expected by `llm_inference` [README.md:43-43](). |
| **StringUtils** | Provides `fmtstr` for safe formatting and logging across the C++ bridge [cpp/common/stringUtils.h:35-35](). |

**Sources:** [README.md:16-43](), [cpp/common/stringUtils.h:35-35](), [cpp/common/stringUtils.cpp:60-75]()

---

# Page: Multi-Device and Tensor Parallelism

# Multi-Device and Tensor Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/allReducePath.h](cpp/common/allReducePath.h)
- [cpp/common/parallelArtifactNames.cpp](cpp/common/parallelArtifactNames.cpp)
- [cpp/common/parallelArtifactNames.h](cpp/common/parallelArtifactNames.h)

</details>



## Purpose and Scope
This page documents the multi-device and tensor parallelism infrastructure within TensorRT-Edge-LLM (`cpp/runtime/multiDevice` and related common components). It details how distributed inference is configured across multiple devices using `RankArtifactContext`, how artifacts are named and partitioned via `parallelArtifactNames`, how collective communication is managed through the NCCL backend and `AllReducePathType`, and how runtime coordination and tensor-parallel plugin resources operate.

Sources: 
- `cpp/common/allReducePath.h:1-38`
- `cpp/common/parallelArtifactNames.h:1-42`
- `cpp/common/parallelArtifactNames.cpp:1-80`

---

## 1. Parallel Configuration and Artifact Naming

To support tensor parallelism across multiple devices, TensorRT-Edge-LLM tracks rank identities and parallel world dimensions via the `RankArtifactContext` structure. This structure dictates how parallel engine, ONNX, and configuration files are named for each distinct process rank.

### `RankArtifactContext` and Suffix Generation
The `RankArtifactContext` struct encapsulates the global parallel state:
- `worldSize`: Total number of parallel ranks (`int32_t`) [cpp/common/parallelArtifactNames.h:31]().
- `globalRank`: The index of the current rank within the parallel world (`int32_t`) [cpp/common/parallelArtifactNames.h:32]().

Depending on whether `worldSize > 1`, helper functions generate file suffixes to isolate rank-specific artifacts:
- `worldSuffix`: Generates `_worldN` for shared configuration files (`config_worldN.json`) [cpp/common/parallelArtifactNames.cpp:41-49]().
- `worldRankSuffix`: Generates `_worldN_rankM` for rank-specific artifacts such as compiled engines (`llm_worldN_rankM.engine`) and partitioned ONNX models (`model_worldN_rankM.onnx`) [cpp/common/parallelArtifactNames.cpp:51-59]().

```mermaid
graph TD
    A["User Request"] --> B["RankArtifactContext struct"]
    B --> C{isParallel worldSize > 1}
    C -- "No" --> D["Standard Name model.onnx"]
    C -- "Yes" --> E["worldRankSuffix method"]
    E --> F["model_worldN_rankM.onnx"]
    E --> G["llm_worldN_rankM.engine"]
    B --> H["worldSuffix method"]
    H --> I["config_worldN.json"]

    subCode1["RankArtifactContext: cpp/common/parallelArtifactNames.h:29"]
    subCode2["onnxFileName: cpp/common/parallelArtifactNames.cpp:63"]
    subCode3["configFileName: cpp/common/parallelArtifactNames.cpp:68"]
    subCode4["engineFileName: cpp/common/parallelArtifactNames.cpp:73"]
```
*Figure 1: Natural language to code entity mapping for parallel artifact naming.*

Sources:
- `cpp/common/parallelArtifactNames.h:28-40`
- `cpp/common/parallelArtifactNames.cpp:26-78`

---

## 2. Runtime Coordinator and Multi-Device Coordination

The runtime coordinator layer manages multi-device initialization, rank synchronization, and process group setup. When executing under a parallel configuration (`worldSize > 1`), individual engine instances must synchronize state transitions, KV-cache allocations, and generation loops across ranks.

### Coordination Workflow
1. **Context Initialization**: Each rank instantiates its local runtime environment using its respective `globalRank` and `worldSize`.
2. **Resource Allocation**: Tensor-parallel plugin resources allocate collective communication buffers.
3. **Execution Synchronization**: Engine executor loops invoke collective operations during forward passes (e.g., after column-parallel or row-parallel GEMM layers).

Sources:
- `cpp/common/parallelArtifactNames.h:28-33`

---

## 3. NCCL Collective Backend and AllReduce Paths

Collective communications across tensor-parallel ranks rely on high-performance backends. The `AllReducePathType` enumeration defines the available communication strategies implemented in the runtime.

### Communication Enums
- `AllReducePathType::kNccl`: Utilizes NVIDIA Collective Communications Library (NCCL) for inter-GPU tensor reductions [cpp/common/allReducePath.h:24-27]().
- `AllReduceExecutionStatus`: Indicates the outcome of attempting an all-reduce execution path (`kUnavailable`, `kSuccess`, `kFailure`) [cpp/common/allReducePath.h:29-35]().

```mermaid
graph TD
    A["Model Layer Output"] --> B["AllReduceExecutionStatus check"]
    B --> C["AllReducePathType::kNccl"]
    C --> D["NCCL Collective Backend"]
    D --> E["GPU Inter-device Ring/Tree Reduction"]
    E --> F["Next Transformer Layer Input"]

    subCode1["AllReducePathType: cpp/common/allReducePath.h:24"]
    subCode2["AllReduceExecutionStatus: cpp/common/allReducePath.h:29"]
```
*Figure 2: Natural language to code entity mapping for AllReduce execution paths.*

Sources:
- `cpp/common/allReducePath.h:20-37`

---

## 4. Tensor-Parallel Plugin Resources

Tensor parallelism in TensorRT-Edge-LLM splits weight matrices across devices (e.g., column-parallel attention projections and row-parallel dense outputs). Custom TensorRT plugins manage dedicated device memory allocations and workspace pointers to support these split topologies.

### Key Responsibilities
- **Workspace Management**: Allocates temporary device buffers for intermediate reduction results.
- **Stream Association**: Binds collective communication calls to the TensorRT execution stream to overlap computation with inter-GPU data transfer where applicable.

Sources:
- `cpp/common/parallelArtifactNames.h:1-42`
- `cpp/common/allReducePath.h:1-38`

---

# Page: Chat Template Engine

# Chat Template Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/inja/include/inja/inja.hpp](3rdParty/inja/include/inja/inja.hpp)
- [cpp/chatTemplate/chatTemplate.cpp](cpp/chatTemplate/chatTemplate.cpp)
- [cpp/chatTemplate/chatTemplate.h](cpp/chatTemplate/chatTemplate.h)
- [cpp/chatTemplate/injaCallbacks.cpp](cpp/chatTemplate/injaCallbacks.cpp)
- [cpp/chatTemplate/injaCallbacks.h](cpp/chatTemplate/injaCallbacks.h)
- [cpp/chatTemplate/injaJson.cpp](cpp/chatTemplate/injaJson.cpp)
- [cpp/chatTemplate/injaJson.h](cpp/chatTemplate/injaJson.h)
- [cpp/chatTemplate/injaRenderer.cpp](cpp/chatTemplate/injaRenderer.cpp)
- [cpp/chatTemplate/injaRenderer.h](cpp/chatTemplate/injaRenderer.h)

</details>



The `cpp/chatTemplate` library provides a C++ runtime implementation for rendering HuggingFace Jinja-based chat templates. Because edge and embedded runtime environments cannot rely on a Python interpreter during inference, `cpp/chatTemplate` leverages a customized Pantor Inja engine backend (`[3rdParty/inja/include/inja/inja.hpp:1-23]`) augmented with Python-compatible data representations and callback extensions. This enables native execution of provider chat templates (such as those for Llama, Qwen, Phi, and Gemma) directly inside `llm_inference` and the C++ execution pipelines.

Sources: `[3rdParty/inja/include/inja/inja.hpp:1-23]`, `[cpp/chatTemplate/chatTemplate.h:29-65]()`

---

## 1. Core Architecture and Components

The chat template engine is structured around three primary abstractions:
1. **`ChatTemplate`**: Manages template loading from model directories, maps runtime generation requests and options into structured inputs, and applies templates to message histories (`[cpp/chatTemplate/chatTemplate.h:29-65]()`).
2. **`InjaRenderer`**: Wraps the Inja environment, configures parsing options (such as block trimming and line statements), detects content blocks, and executes the render phase (`[cpp/chatTemplate/injaRenderer.h:29-50]()`).
3. **`InjaJson` & Callbacks**: Provides a map-backed JSON representation (`[cpp/chatTemplate/injaJson.h:29-34]()`) and Python-compatible filters and helpers (`[cpp/chatTemplate/injaCallbacks.h:18-27]`) to satisfy complex Jinja expressions found in provider templates.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserConversationRequest"] -->| "LLMGenerationRequest" | B["ChatTemplateManager"]
        B -->| "RenderedPromptString" | C["EngineExecutorTokenization"]
    end

    subgraph "Code Entity Space"
        D["rt::LLMGenerationRequest"] -->| "ChatTemplate::optionsFrom" | E["trt_edgellm::chat_template::ChatTemplate"]
        E -->| "InjaRenderer::render" | F["trt_edgellm::chat_template::InjaRenderer"]
        F -->| "registerInjaCallbacks" | G["inja::Environment"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```

Sources: `[cpp/chatTemplate/chatTemplate.h:29-65]()`, `[cpp/chatTemplate/injaRenderer.h:29-50]`, `[cpp/chatTemplate/injaCallbacks.h:18-27]()`

---

## 2. Inja JSON Data Model (`injaJson`)

Pantor Inja evaluates template variables by retaining pointers to object values during variable lookup. Standard vector-backed JSON containers (like `nlohmann::ordered_json`) invalidate references when reallocated. To prevent this, `cpp/chatTemplate` defines `InjaJson` as a map-backed `nlohmann::json` wrapper and preserves provider-visible ordering explicitly via metadata keys (`[cpp/chatTemplate/injaJson.h:29-34]()`).

Key utilities provided in `injaJson.h` and `injaJson.cpp`:
- **`makeInjaObject()`**: Constructs an Inja-compatible object initialized with an internal order array (`[cpp/chatTemplate/injaJson.cpp:57-66]()`).
- **`setInjaObjectField()`**: Inserts or updates object fields while maintaining order integrity (`[cpp/chatTemplate/injaJson.cpp:68-95]()`).
- **`preserveJsonOrder()`**: Recursively translates ordered checkpoint metadata into map-backed `InjaJson` structures (`[cpp/chatTemplate/injaJson.cpp:97-118]()`).
- **String and Repr Helpers**: Functions such as `injaPythonRepr` and `injaPythonString` format values to match Python's native string representations (`[cpp/chatTemplate/injaJson.cpp:47-55]()`).

Sources: `[cpp/chatTemplate/injaJson.h:29-57]`, `[cpp/chatTemplate/injaJson.cpp:47-118]()`

---

## 3. Python-Compatible Callbacks and Filters (`injaCallbacks`)

HuggingFace chat templates frequently invoke Python string methods, type checks, and custom filters that are absent in standard Inja/Jinja specs. The `registerInjaCallbacks` function populates the `inja::Environment` with custom operations (`[cpp/chatTemplate/injaCallbacks.h:18-27]()`).

Supported callback mechanisms include:
- **String Operations**: `strip`, `splitString` (`[cpp/chatTemplate/injaCallbacks.cpp:43-81]()`).
- **Attribute & Type Inspection**: `findAttribute`, `isTruthy`, `attributeMatches` supporting checks like `defined`, `undefined`, `none`, `string`, `mapping`, and `sequence` (`[cpp/chatTemplate/injaCallbacks.cpp:83-181]()`).
- **Filtering & Namespaces**: `filterByAttribute` and `makeNamespace` for handling tool-call filtering and scoped template variables (`[cpp/chatTemplate/injaCallbacks.cpp:183-228]()`).

Sources: `[cpp/chatTemplate/injaCallbacks.h:18-27]`, `[cpp/chatTemplate/injaCallbacks.cpp:43-228]()`

---

## 4. Template Rendering Pipeline

The runtime template loading and application lifecycle is managed across `ChatTemplate` and `InjaRenderer`.

```mermaid
sequenceDiagram
    participant App as "LLMInferenceRuntime"
    participant CT as "ChatTemplate"
    search IR as "InjaRenderer"
    participant Env as "inja::Environment"

    App->>CT: load(modelDir, bosToken, eosToken)
    CT->>modelDir: Read config.json / base_config.json
    CT->>IR: load(templatePath)
    IR->>Env: parse_template() & registerInjaCallbacks()
    App->>CT: apply(request, formattedRequest, options)
    CT->>IR: render(jsonPayload)
    IR-->>CT: Rendered string prompt
    CT-->>App: FormattedRequest with prompt and tokens
```

### Loading and Model Detection
The engine inspects `config.json` or `base_config.json` in the model weights directory to identify the architecture (`[cpp/chatTemplate/chatTemplate.cpp:69-91]()`). It configures specialized handling for models such as Qwen3-Omni (`[cpp/chatTemplate/chatTemplate.cpp:98-101]()`), Gemma (`[cpp/chatTemplate/chatTemplate.cpp:105-108]()`), and Muse-Glimmer (`[cpp/chatTemplate/chatTemplate.cpp:116-124]()`).

### Message Normalization
Incoming conversational threads can contain `developer` roles or fragmented text contents. `normalizeDeveloperMessages` consolidates system and developer instructions and merges text blocks prior to template rendering (`[cpp/chatTemplate/chatTemplate.cpp:177-226]()`).

Sources: `[cpp/chatTemplate/chatTemplate.cpp:69-226]`, `[cpp/chatTemplate/injaRenderer.cpp:101-147]()`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



This document provides a comprehensive high-level overview of the CMake-based build system for `tensorrt_edgellm_sdk` [CMakeLists.txt:31-34](). The build system manages project configuration, C++17 and CUDA standards enforcement, dependency resolution, cross-compilation for edge platforms, and target generation.

For deep technical details, refer to the child pages:
- [CMake Configuration](#5.1)
- [Cross-Compilation for ARM64](#5.2)
- [Dependencies Management](#5.3)
- [Build Targets](#5.4)
- [Packaging and Distribution](#5.5)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A["RootBuildProject"] --> B["CrossCompilationSetup"]
    B --> C["DependencyResolver"]
    C --> D["TargetGenerator"]
    end

    subgraph "CodeEntitySpace"
    A --> E["CMakeLists.txt:tensorrt_edgellm_sdk"]
    B --> F["cmake/aarch64_linux_toolchain.cmake"]
    C --> G["CMakeLists.txt:CUDAToolkit"]
    D --> H["cpp/CMakeLists.txt:edgellmCore"]
    end
```
**Sources:** [CMakeLists.txt:1-191]()

## 5.1 CMake Configuration

The root `CMakeLists.txt` initializes the project `tensorrt_edgellm_sdk` at version `0.11.1` [CMakeLists.txt:31-34]() and configures C++17 and CUDA standards [CMakeLists.txt:40-43](). It exposes configuration options such as `EDGELLM_PYTHON_ONLY_WHEEL` [CMakeLists.txt:18-19](), `BUILD_UNIT_TESTS` [CMakeLists.txt:90](), and `ENABLE_CUTEDSL_MODULE_TEST_HOOK` [CMakeLists.txt:91-92]().

Helper macros like `set_ifndef` [CMakeLists.txt:98-103]() and `add_cross_build_link_options` [CMakeLists.txt:105-121]() handle fallback defaults and cross-compilation link paths. Warning flags are strictly enforced via `-Wall -Werror` on Linux [CMakeLists.txt:51-53]() and `/W4` on MSVC [CMakeLists.txt:47](), alongside platform-specific QNX warning suppressions via `edgellm_apply_qnx_warning_suppressions` [CMakeLists.txt:61-82]().

For detailed documentation on configuration variables, root structure, and build flags, see [CMake Configuration](#5.1).

**Sources:** [CMakeLists.txt:16-121]()

## 5.2 Cross-Compilation for ARM64

When targeting edge platforms such as Jetson and DRIVE systems, the build system invokes cross-compilation toolchains configured via `EMBEDDED_TARGET` [CMakeLists.txt:161-163](). Target platforms include `auto-thor`, `jetson-thor`, `jetson-orin`, and `gb10`. 

Platform-specific adaptations—such as `TRT_EDGELLM_CUDA_LIBRARY_T_COMPAT` for `jetson-orin` [CMakeLists.txt:161-163]() and stub directory linking via `add_cross_build_link_options` [CMakeLists.txt:105-121]—ensure proper compilation against target sysroots.

For architecture-specific toolchain setups and target flags, see [Cross-Compilation for ARM64](#5.2).

**Sources:** [CMakeLists.txt:105-121](), [CMakeLists.txt:161-163]()

## 5.3 Dependencies Management

External dependencies are located and integrated through standard CMake finder modules and custom scripts. These include the CUDA Toolkit (`CUDA_CTK_VERSION` defaulting to `12.8` [CMakeLists.txt:138](), with `CUDA_DIR` [CMakeLists.txt:139]()), TensorRT, NVRTC, ONNX parser, xgrammar, and third-party libraries. 

The build system handles CUDA architecture presets (`CMAKE_CUDA_ARCHITECTURES`) automatically based on the detected CUDA Toolkit version, supporting Ampere, Ada Lovelace, and Blackwell architectures (`80;86;89;90;100a;120`) [CMakeLists.txt:142-157]().

For detailed instructions on managing external libraries and finding CUDA/TensorRT packages, see [Dependencies Management](#5.3).

**Sources:** [CMakeLists.txt:123-191]()

## 5.4 Build Targets

The project builds several core static libraries (`edgellmCore`, `edgellmKernels`, `edgellmBuilder`), shared plugins (`NvInfer_edgellm_plugin.so`), executables, and optional unit tests [CMakeLists.txt:90](). 

It also supports CuTe DSL artifact generation (controlled via `ENABLE_CUTE_DSL`) and experimental model compilation via the `BUILD_EXPERIMENTAL_MODELS` flag.

```mermaid
graph TB
    subgraph "TargetArchitecture"
    RT["tensorrt_edgellm_sdk"] --> CORE["edgellmCore"]
    RT --> KERNELS["edgellmKernels"]
    RT --> BUILDER["edgellmBuilder"]
    RT --> PLUGIN["NvInfer_edgellm_plugin"]
    end

    subgraph "CodeSymbols"
    CORE -->|DefinedIn| C1["cpp/core/"]
    KERNELS -->|DefinedIn| C2["cpp/kernels/"]
    BUILDER -->|DefinedIn| C3["cpp/builder/"]
    PLUGIN -->|DefinedIn| C4["cpp/plugins/"]
    end
```
**Sources:** [CMakeLists.txt:31-34]()

For a complete breakdown of libraries, executables, test targets, and flag combinations, see [Build Targets](#5.4).

**Sources:** [CMakeLists.txt:31-34]()

## 5.5 Packaging and Distribution

The `packaging/` directory houses scripts, Dockerfiles, and packaging metadata (including `MANIFEST.in` and Python wheel construction via `wheellib`) to bundle the compiled binaries, plugins, and Python frontend into redistributable release artifacts.

For details on packaging pipelines, Docker environments, and wheel generation, see [Packaging and Distribution](#5.5).

**Sources:** [CMakeLists.txt:1-191]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CodeCoverage.cmake](cmake/CodeCoverage.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the root CMake configuration defined in [CMakeLists.txt:1-191]() and [cpp/CMakeLists.txt:1-166](). It covers project settings, compiler configuration, required and optional build variables, CUDA and TensorRT setup, custom build macros, and JIT source generation. This is the entry point for the entire build system.

For cross-compilation specifics, see [5.2 Cross-Compilation for ARM64](). For detailed dependency management and third-party libraries, see [5.3 Dependencies Management](). For information on individual build targets (libraries and executables), see [5.4 Build Targets]().

**Sources:** [CMakeLists.txt:1-191](), [cpp/CMakeLists.txt:1-166]()

---

## Project Declaration and Versioning

The project is declared as `tensorrt_edgellm_sdk` (version `0.11.1`) with conditional language support and C++17/CUDA standards:

 Title: "Project Declaration Flow"
```mermaid
graph LR
    subgraph "Project Metadata [CMakeLists.txt:18-34]"
        PROJECT["project(tensorrt_edgellm_sdk)"]
        VERSION["VERSION 0.11.1"]
        LANGUAGES["LANGUAGES C CXX CUDA"]
    end
    
    PROJECT --> VERSION
    PROJECT --> LANGUAGES
    
    subgraph "Standard Requirements [CMakeLists.txt:41-43]"
        CPP_17["CMAKE_CXX_STANDARD 17"]
        CUDA_17["CMAKE_CUDA_STANDARD 17"]
    end

    VERSION --> CPP_17
    VERSION --> CUDA_17
```

The project requires CMake version 3.20 or higher [CMakeLists.txt:16](). If `EDGELLM_PYTHON_ONLY_WHEEL` is enabled, languages are set to `NONE` for fan-in base configuration [CMakeLists.txt:18-24]().

**Sources:** [CMakeLists.txt:16-43]()

---

## Compiler Configuration

### Compiler Flags and Visibility

The build system establishes compiler flags and ensures internal symbols are hidden by default:

| Flag Category | Variable | Flags | Purpose |
|---------------|----------|-------|---------|
| C++ Compiler | `CMAKE_CXX_FLAGS` | `-Wno-deprecated-declarations`<br>`-Wall`<br>`-Werror`<br>`-Wno-error=unused-parameter` | Enforce clean builds and treat warnings as errors [CMakeLists.txt:51-53]() |
| CUDA Compiler | `CMAKE_CUDA_FLAGS` | `--expt-relaxed-constexpr`<br>`-t 0`<br>`-Xcompiler=-Werror,-Wno-error=unused-parameter` | Enable relaxed constexpr and host warning forwarding [CMakeLists.txt:54-56](), [cpp/CMakeLists.txt:20]() |
| Shared Linker | `CMAKE_SHARED_LINKER_FLAGS` | `-Wl,--no-undefined` | Ensure all symbols are resolved at link time [CMakeLists.txt:57-58]() |

Internal C++ symbols are hidden by default using `edgellm_set_hidden_visibility`, exposing only `EDGELLM_PLUGIN_EXPORT` entry points [cpp/CMakeLists.txt:35-38]().

**Sources:** [CMakeLists.txt:51-59](), [cpp/CMakeLists.txt:12-38]()

---

## Configuration Variables and Macros

### Custom Macros

The build system defines utility macros for variable management and platform-specific workarounds:

- **`set_ifndef`**: Defines a configurable variable only if not already set, logging the final value [CMakeLists.txt:98-103]().
- **`add_cross_build_link_options`**: Adds CUDA stub library search paths (`-L${CUDA_DIR}/lib/stubs`) when cross-compiling for ARM64 [CMakeLists.txt:105-121]().
- **`edgellm_apply_qnx_warning_suppressions`**: Suppresses QNX 8 system-header false-positive warnings for targeted builds [CMakeLists.txt:61-82]().

**Sources:** [CMakeLists.txt:61-121]()

---

## CUDA Configuration and SM Architectures

### CUDA Toolkit and Target Architectures

The CUDA configuration defaults `CUDA_CTK_VERSION` to `12.8` and `CUDA_DIR` to `/usr/local/cuda-${CUDA_CTK_VERSION}` on Linux [CMakeLists.txt:137-140](). Default target architectures (`CMAKE_CUDA_ARCHITECTURES`) include `80;86;89;90`, appending `100a;120` when CUDA Toolkit 12.8+ is detected [CMakeLists.txt:144-156]().

### FMHA Cubin Conditional Compilation

To reduce binary size, FlashMultiHeadAttention (FMHA) cubins are conditionally compiled only for architectures present in `CMAKE_CUDA_ARCHITECTURES` [cpp/CMakeLists.txt:41-86]().

 Title: "FMHA Cubin Compilation Flow"
```mermaid
graph TD
    subgraph "Architecture Resolution [cpp/CMakeLists.txt:60-65]"
        ARCHS["CMAKE_CUDA_ARCHITECTURES"] --> STRIP["Strip Suffixes (e.g. 100a -> 100)"]
        STRIP --> REQ["REQUIRED_FMHA_SM_VERSIONS"]
    end
    
    subgraph "Conditional Filtering [cpp/CMakeLists.txt:74-86]"
        REQ --> CHECK["Check against FMHA_ALL_SM_VERSIONS"]
        CHECK -->|Unused| EXCLUDE["Append to FMHA_EXCLUDE_DEFINITIONS"]
        CHECK -->|Required| COMPILE["Compile Cubin"]
    end
```

**Sources:** [CMakeLists.txt:130-156](), [cpp/CMakeLists.txt:41-86]()

---

## Plugin JIT Embedded Sources Generation

The build system generates a C++ compilation unit embedding CUDA kernel sources and toolkit headers for runtime JIT compilation via NVRTC [cpp/CMakeLists.txt:88-158]().

 Title: "Plugin JIT Sources Generation Pipeline"
```mermaid
graph TD
    subgraph "Inputs [cpp/CMakeLists.txt:94-127]"
        XQA["XQA Sources"]
        NV_GEMV["NVFP4 Blackwell GEMV"]
        QSA["QSA Indexer"]
        NV_MOE["NVFP4 Blackwell MoE"]
        HEADERS["CUDA Toolkit Headers"]
    end
    
    subgraph "Builder Script [cpp/CMakeLists.txt:89-151]"
        SCRIPT["gen_cpp_header.py"]
        XQA --> SCRIPT
        NV_GEMV --> SCRIPT
        QSA --> SCRIPT
        NV_MOE --> SCRIPT
        HEADERS --> SCRIPT
    end
    
    subgraph "Output [cpp/CMakeLists.txt:90-91]"
        OUTPUT["pluginJitEmbeddedSources.cpp"]
        SCRIPT --> OUTPUT
    end
```

**Sources:** [cpp/CMakeLists.txt:88-158]()

---

## Code Coverage

Code coverage instrumentation using `gcov` is supported via `ENABLE_COVERAGE` [cmake/CodeCoverage.cmake:1-56](). Coverage is restricted to C++ (`.cpp`) files because `nvcc` generates ephemeral stub files in `/tmp/` that break path resolution for CUDA source coverage [cmake/CodeCoverage.cmake:22-26]().

**Sources:** [cmake/CodeCoverage.cmake:1-56]()

---

## Build Options Summary

| Option | Default | Description |
|--------|---------|-------------|
| `EDGELLM_PYTHON_ONLY_WHEEL` | OFF | Configure only Python sources for wheel fan-in base [CMakeLists.txt:18-19]() |
| `ENABLE_COVERAGE` | OFF | Enable gcov code coverage instrumentation [CMakeLists.txt:85]() |
| `BUILD_UNIT_TESTS` | OFF | Enable building unit tests [CMakeLists.txt:90]() |
| `ENABLE_CUTEDSL_MODULE_TEST_HOOK` | OFF | Enable deterministic CuTe DSL failure injection [CMakeLists.txt:91-92]() |
| `ENABLE_NVTX_PROFILING` | OFF | Enable NVTX profiling support |
| `ENABLE_CUTE_DSL` | OFF | Enable CuTe DSL kernel generation [cpp/CMakeLists.txt:127-138]() |
| `BUILD_EXPERIMENTAL_MODELS` | OFF | Enable experimental model targets [cpp/CMakeLists.txt:141]() |

**Sources:** [CMakeLists.txt:18-96](), [cpp/CMakeLists.txt:1-166]()

---

# Page: Cross-Compilation for ARM64

# Cross-Compilation for ARM64

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/aarch64_linux_toolchain.cmake](cmake/aarch64_linux_toolchain.cmake)
- [cmake/aarch64_qnx_toolchain.cmake](cmake/aarch64_qnx_toolchain.cmake)

</details>



## Purpose and Scope

This document details the cross-compilation infrastructure for building TensorRT-Edge-LLM on x86_64 development hosts while targeting ARM64 edge and automotive platforms. The build system supports both Linux-based targets (via `cmake/aarch64_linux_toolchain.cmake`) and QNX-based targets (via `cmake/aarch64_qnx_toolchain.cmake`), using CMake toolchain files to configure cross-compilers, toolchain targets, and ARM64 CUDA toolkits. This enables developers to build and package binaries for Jetson, DRIVE, and embedded platforms without requiring direct execution access on the target hardware during compilation.

For specific embedded target platform configurations (`auto-thor`, `jetson-thor`, `jetson-orin`, `gb10`), see [Target Platform Configuration](#5.2.1). For general CMake configuration and build variables, see [CMake Configuration](#5.1).

---

## Toolchain Files Overview

Cross-compilation is orchestrated through dedicated CMake toolchain files that override default compiler detection and establish target-specific system variables.

### Toolchain Logic Flow
The following diagram illustrates how user-selected targets and toolchain configurations map to compiler paths and build flags in the codebase.

```mermaid
graph TB
    subgraph "Configuration Space"
        USER_INPUT["User -DEMBEDDED_TARGET"]
        TARGET_ORIN["jetson-orin"]
        TARGET_THOR["jetson-thor / auto-thor"]
        TARGET_GB10["gb10"]
        QNX_ENV["QNX_HOST & QNX_TARGET"]
    end
    
    subgraph "Toolchain Files"
        LINUX_TOOLCHAIN["cmake/aarch64_linux_toolchain.cmake"]
        QNX_TOOLCHAIN["cmake/aarch64_qnx_toolchain.cmake"]
    end
    
    subgraph "Code Entity Space"
        SET_GCC["CMAKE_CXX_COMPILER"]
        SET_NVCC["CMAKE_CUDA_COMPILER"]
        AARCH64_FLAG["AARCH64_BUILD = TRUE"]
        QNX_FLAG["QNX_BUILD = TRUE"]
    end
    
    USER_INPUT --> TARGET_ORIN
    USER_INPUT --> TARGET_THOR
    USER_INPUT --> TARGET_GB10
    QNX_ENV --> QNX_TOOLCHAIN
    
    TARGET_ORIN --> LINUX_TOOLCHAIN
    TARGET_THOR --> LINUX_TOOLCHAIN
    TARGET_GB10 --> LINUX_TOOLCHAIN
    
    LINUX_TOOLCHAIN --> SET_GCC
    LINUX_TOOLCHAIN --> SET_NVCC
    QNX_TOOLCHAIN --> SET_GCC
    QNX_TOOLCHAIN --> SET_NVCC
    
    SET_GCC --> AARCH64_FLAG
    SET_NVCC --> QNX_FLAG
```

**Toolchain Activation**: Toolchain files are loaded during CMake initialization to establish system properties, target architectures, and cross-compilation paths [cmake/aarch64_linux_toolchain.cmake:17-34](), [cmake/aarch64_qnx_toolchain.cmake:16-57]().

**Sources**: [cmake/aarch64_linux_toolchain.cmake:1-110](), [cmake/aarch64_qnx_toolchain.cmake:1-179]()

---

## Cross-Compiler Configuration

The Linux toolchain specifies GNU cross-compilers targeting the `aarch64-linux-gnu` triplet, typically supplied by host packages [cmake/aarch64_linux_toolchain.cmake:21-25](). Conversely, the QNX toolchain configures the `qcc`/`q++` compiler drivers using environment variables `QNX_HOST` and `QNX_TARGET` [cmake/aarch64_qnx_toolchain.cmake:20-51]().

### Compiler Mapping

| Toolchain File | C Compiler Variable | C++ Compiler Variable | Target System |
|----------------|---------------------|-----------------------|---------------|
| `aarch64_linux_toolchain.cmake` | `/usr/bin/aarch64-linux-gnu-gcc` [cmake/aarch64_linux_toolchain.cmake:21]() | `/usr/bin/aarch64-linux-gnu-g++` [cmake/aarch64_linux_toolchain.cmake:22]() | Linux (`aarch64`) |
| `aarch64_qnx_toolchain.cmake` | `${QNX_TOOLCHAIN_BIN_DIR}/qcc` [cmake/aarch64_qnx_toolchain.cmake:46]() | `${QNX_TOOLCHAIN_BIN_DIR}/q++` [cmake/aarch64_qnx_toolchain.cmake:50]() | QNX (`aarch64-unknown-nto-qnx`) |

**Sources**: [cmake/aarch64_linux_toolchain.cmake:21-25](), [cmake/aarch64_qnx_toolchain.cmake:20-57]()

### System Properties

Both toolchains define core CMake variables to inform the build system of the target architecture:
- `CMAKE_SYSTEM_NAME`: Set to `Linux` or `QNX` [cmake/aarch64_linux_toolchain.cmake:17](), [cmake/aarch64_qnx_toolchain.cmake:17]().
- `CMAKE_SYSTEM_PROCESSOR`: Set to `aarch64` [cmake/aarch64_linux_toolchain.cmake:18](), [cmake/aarch64_qnx_toolchain.cmake:18]().

**Sources**: [cmake/aarch64_linux_toolchain.cmake:17-18](), [cmake/aarch64_qnx_toolchain.cmake:17-18]()

---

## CUDA Cross-Compilation Setup

Cross-compiling CUDA code requires configuring `nvcc` to utilize an ARM64-compatible host compiler and target the appropriate GPU compute capabilities.

### CUDA Host Compiler Configuration
For Linux cross-compilation, the toolchain forces `CMAKE_CUDA_HOST_COMPILER` to point to the ARM64 GNU C++ compiler [cmake/aarch64_linux_toolchain.cmake:28-31](). For QNX, `CMAKE_CUDA_HOST_COMPILER` points to the QNX target-tripled `g++` driver [cmake/aarch64_qnx_toolchain.cmake:59-61]().

```mermaid
graph LR
    subgraph "CUDA Toolchain Binding"
        NVCC_BIN["nvcc"]
        HOST_COMPILER["CMAKE_CUDA_HOST_COMPILER"]
        ARM_GXX["aarch64-linux-gnu-g++ or QNX g++"]
    end
    
    NVCC_BIN --> HOST_COMPILER
    ARM_GXX --> HOST_COMPILER
    HOST_COMPILER -->|Forced| COMPILE_TARGET["CMAKE_CUDA_COMPILER_FORCED = TRUE"]
```

**Sources**: [cmake/aarch64_linux_toolchain.cmake:27-34](), [cmake/aarch64_qnx_toolchain.cmake:58-61]()

### Target Platform Configuration Summary

For detailed information regarding supported target options (`auto-thor`, `jetson-thor`, `jetson-orin`, `gb10`), CUDA toolkit versions, and architecture flags, see [Target Platform Configuration](#5.2.1).

**Sources**: [cmake/aarch64_linux_toolchain.cmake:51-102]()

---

## Build System Integration

### Build Flags and Root Paths
The toolchain files set `AARCH64_BUILD` to `TRUE` [cmake/aarch64_linux_toolchain.cmake:110](), [cmake/aarch64_qnx_toolchain.cmake:161]() (and additionally `QNX_BUILD` for QNX [cmake/aarch64_qnx_toolchain.cmake:162]()) to enable conditional logic in downstream CMake files. To prevent pollution from host x86_64 binaries, search modes are constrained:
- `CMAKE_FIND_ROOT_PATH_MODE_PROGRAM`: Set to `NEVER` [cmake/aarch64_linux_toolchain.cmake:105](), [cmake/aarch64_qnx_toolchain.cmake:156]().
- `CMAKE_FIND_ROOT_PATH_MODE_LIBRARY`: Set to `ONLY` [cmake/aarch64_linux_toolchain.cmake:106](), [cmake/aarch64_qnx_toolchain.cmake:157]().
- `CMAKE_FIND_ROOT_PATH_MODE_INCLUDE`: Set to `ONLY` [cmake/aarch64_linux_toolchain.cmake:107](), [cmake/aarch64_qnx_toolchain.cmake:158]().

For detailed platform options, refer to [Target Platform Configuration](#5.2.1).

**Sources**: [cmake/aarch64_linux_toolchain.cmake:104-110](), [cmake/aarch64_qnx_toolchain.cmake:149-163]()

---

# Page: Target Platform Configuration

# Target Platform Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/aarch64_linux_toolchain.cmake](cmake/aarch64_linux_toolchain.cmake)

</details>



This page documents the `EMBEDDED_TARGET` CMake variable and its supported values for cross-compiling TensorRT-Edge-LLM to NVIDIA edge platforms. Each target option configures platform-specific settings including CUDA architecture, toolkit directories, and compiler flags.

For general cross-compilation setup instructions, see [Cross-Compilation for ARM64](). For CMake build variables and overall build configuration, see [CMake Configuration]().

---

## Overview

The `EMBEDDED_TARGET` variable controls platform-specific build configuration when using the `aarch64` cross-compilation toolchain. It is specified when invoking CMake with the toolchain file:

```bash
cmake .. \
  -DCMAKE_TOOLCHAIN_FILE=cmake/aarch64_linux_toolchain.cmake \
  -DEMBEDDED_TARGET=jetson-thor \
  -DTRT_PACKAGE_DIR=/path/to/TensorRT
```

The toolchain file [cmake/aarch64_linux_toolchain.cmake:51-102]() reads this variable and configures:
- `CMAKE_CUDA_ARCHITECTURES`: GPU compute capability for code generation.
- `CUDA_CTK_VERSION`: Expected CUDA toolkit version (replaces `CUDA_VERSION` to avoid macro ambiguity).
- `CUDA_DIR`: Path to CUDA toolkit libraries and headers.
- `CUDA_TARGET_DIR`: Optional secondary CUDA directory for specific platform paths.

Sources: [cmake/aarch64_linux_toolchain.cmake:44-102]()

---

## Supported Target Platforms

The following table summarizes all supported `EMBEDDED_TARGET` values:

| Target Value | Platform | CUDA Arch (SM) | Default CUDA Version | CUDA Toolkit Path (`CUDA_DIR`) |
|--------------|----------|----------------|----------------------|-------------------|
| `auto-thor` | NVIDIA DRIVE Auto-Thor | 101a or 110a* | 13.3 | `/usr/local/cuda/targets/aarch64-linux` |
| `jetson-thor` | NVIDIA Jetson Thor | 110a | 13.0 | `/usr/local/cuda/targets/sbsa-linux` |
| `igx-thor` | NVIDIA IGX Thor | 110a, 120 | 13.0 | `/usr/local/cuda/targets/sbsa-linux` |
| `jetson-orin` | NVIDIA Jetson Orin | 87 | 12.6 | `/usr/local/cuda/targets/aarch64-linux` or `sbsa-linux`* |
| `gb10` | NVIDIA DRIVE GB10 | 121a | 13.0 | `/usr/local/cuda/targets/sbsa-linux` |

\* `auto-thor` selects architecture based on `CUDA_CTK_VERSION` [cmake/aarch64_linux_toolchain.cmake:53-57]().
\* `jetson-orin` switches to `sbsa-linux` if `CUDA_CTK_VERSION >= 13.0` [cmake/aarch64_linux_toolchain.cmake:83-91]().

Sources: [cmake/aarch64_linux_toolchain.cmake:51-102]()

---

## Target Selection Flow

The following diagram illustrates how the `EMBEDDED_TARGET` variable propagates through the CMake toolchain to define architecture and paths.

### Platform Configuration Logic
```mermaid
graph TD
    Start["START"] --> CheckTarget["CHECK_TARGET"]
    
    CheckTarget -- "auto-thor" --> AutoThor["AUTO_THOR"]
    CheckTarget -- "jetson-thor" --> JetsonThor["JETSON_THOR"]
    CheckTarget -- "igx-thor" --> IgxThor["IGX_THOR"]
    CheckTarget -- "jetson-orin" --> JetsonOrin["JETSON_ORIN"]
    CheckTarget -- "gb10" --> Gb10["GB10"]
    
    AutoThor --> CheckCudaThor["CHECK_CUDA_THOR"]
    CheckCudaThor -- "Yes" --> Sm101["SM101"]
    CheckCudaThor -- "No" --> Sm110Auto["SM110_AUTO"]
    
    JetsonThor --> Sm110Jetson["SM110_JETSON"]
    IgxThor --> Sm120Igx["SM120_IGX"]
    
    JetsonOrin --> CheckCudaOrin["CHECK_CUDA_ORIN"]
    CheckCudaOrin -- "Yes" --> OrinSbsa["ORIN_SBSA"]
    CheckCudaOrin -- "No" --> OrinAarch64["ORIN_AARCH64"]
    
    Gb10 --> Sm121["SM121"]
    
    Sm101 --> Done["DONE"]
    Sm110Auto --> Done
    Sm110Jetson --> Done
    Sm120Igx --> Done
    OrinSbsa --> Done
    OrinAarch64 --> Done
    Sm121 --> Done

    style Start stroke-dasharray: 5 5
    style Done stroke-width:4px
```

Sources: [cmake/aarch64_linux_toolchain.cmake:51-102]()

---

## Platform-Specific Configuration

### auto-thor (NVIDIA DRIVE Auto-Thor)

The `auto-thor` target is designed for NVIDIA DRIVE automotive platforms and includes version-adaptive logic:

**Configuration Logic** [cmake/aarch64_linux_toolchain.cmake:51-64]():
- **CUDA Version**: Defaults to 13.3.
- **Architecture**: 
  - If `CUDA_CTK_VERSION < 13.0`: Sets `CMAKE_CUDA_ARCHITECTURES` to `101a`.
  - If `CUDA_CTK_VERSION >= 13.0`: Sets `CMAKE_CUDA_ARCHITECTURES` to `110a`.
- **Paths**: 
  - `CUDA_DIR`: `/usr/local/cuda/targets/aarch64-linux`
  - `CUDA_TARGET_DIR`: `/usr/local/cuda/thor/targets/aarch64-linux`

Sources: [cmake/aarch64_linux_toolchain.cmake:51-64]()

### jetson-thor (NVIDIA Jetson Thor)

The `jetson-thor` target configures for next-generation Jetson platforms with Thor GPU architecture:

**Configuration** [cmake/aarch64_linux_toolchain.cmake:65-70]():
- **Architecture**: Fixed `110a`.
- **CUDA Version**: Defaults to 13.0.
- **Paths**: Uses SBSA (Server Base System Architecture) path: `/usr/local/cuda/targets/sbsa-linux`.

Sources: [cmake/aarch64_linux_toolchain.cmake:65-70]()

### igx-thor (NVIDIA IGX Thor)

The `igx-thor` target configures for industrial IGX platforms utilizing Thor hardware:

**Configuration** [cmake/aarch64_linux_toolchain.cmake:71-79]():
- **Architecture**: `110a 120`.
- **CUDA Version**: Requires CUDA 13.0 or newer.
- **Paths**: `/usr/local/cuda/targets/sbsa-linux`.

Sources: [cmake/aarch64_linux_toolchain.cmake:71-79]()

### jetson-orin (NVIDIA Jetson Orin)

The `jetson-orin` target supports current-generation Jetson AGX Orin, Orin NX, and Orin Nano platforms:

**Configuration** [cmake/aarch64_linux_toolchain.cmake:80-91]():
- **Architecture**: `87` (Ampere).
- **CUDA Version**: Defaults to 12.6.
- **Paths**: 
  - If `CUDA_CTK_VERSION >= 13.0`: `/usr/local/cuda/targets/sbsa-linux`.
  - Otherwise: `/usr/local/cuda/targets/aarch64-linux`.

Sources: [cmake/aarch64_linux_toolchain.cmake:80-91]()

### gb10 (NVIDIA DRIVE GB10)

The `gb10` target configures for NVIDIA DRIVE GB10 automotive compute platform:

**Configuration** [cmake/aarch64_linux_toolchain.cmake:92-102]():
- **Architecture**: `121a`.
- **CUDA Version**: Defaults to 13.0.
- **Paths**: 
  - `CUDA_DIR`: `/usr/local/cuda/targets/sbsa-linux`
  - `CUDA_TARGET_DIR`: `/usr/local/cuda/n1/targets/sbsa-linux`

Sources: [cmake/aarch64_linux_toolchain.cmake:92-102]()

---

## Kernel Specialization: XQA Cubins

The `CMAKE_CUDA_ARCHITECTURES` variable defined by the `EMBEDDED_TARGET` directly influences the generation of XQA (eXpert Query Attention) cubins. The function `edgellm_xqa_cubins_setup` parses these architectures to determine which kernels to compile.

### XQA Cubin Data Flow
```mermaid
graph LR
    subgraph BuildConfiguration["Build Configuration"]
        EmbeddedTarget["EMBEDDED_TARGET"] --> CmakeCudaArchitectures["CMAKE_CUDA_ARCHITECTURES"]
    end
    
    subgraph XqaCubinGen["XQA Cubin Generation"]
        CmakeCudaArchitectures --> GetRequiredSms["_edgellm_xqa_get_required_sms"]
        GetRequiredSms --> GenCubinsPy["gen_cubins.py"]
        GenCubinsPy --> CubinCpp["*.cubin.cpp"]
    end
    
    subgraph FinalArtifacts["Final Artifacts"]
        CubinCpp --> GenerateXqaCubins["generateXQACubins"]
    end
```

**Implementation Details**:
- `_edgellm_xqa_get_required_sms` maps CMake architecture strings (e.g., `110a`) to integer SM versions (e.g., `101` or `110`) for the generator script [cmake/XQACubins.cmake:22-60](). It handles special cases like mapping SM `110` to `101` when necessary [cmake/XQACubins.cmake:47-49]().
- The `edgellm_xqa_cubins_setup` function uses `Python3` to execute the generator script [cmake/XQACubins.cmake:62-89]().
- The `generateXQACubins` custom target invokes `kernelSrcs/xqa/gen_cubins.py` to produce specialized kernels for the target platform [cmake/XQACubins.cmake:102-113]().

Sources: [cmake/XQACubins.cmake:22-113](), [cmake/aarch64_linux_toolchain.cmake:51-102]()

---

## CUDA Architecture Mapping

The mapping between platform targets and CUDA compute capabilities is managed via `CMAKE_CUDA_ARCHITECTURES`.

### Target to SM Architecture Mapping
```mermaid
graph LR
    subgraph JetsonPlatforms["Jetson Platforms"]
        JetsonOrin["jetson-orin"]
        JetsonThor["jetson-thor"]
        IgxThor["igx-thor"]
    end
    
    subgraph DrivePlatforms["DRIVE Platforms"]
        AutoThor["auto-thor"]
        Gb10["gb10"]
    end
    
    subgraph SmArchitectures["SM Architectures"]
        Sm87["87"]
        Sm101a["101a"]
        Sm110a["110a"]
        Sm120["120"]
        Sm121a["121a"]
    end
    
    JetsonOrin --> Sm87
    AutoThor -->|"CUDA < 13.0"| Sm101a
    AutoThor -->|"CUDA >= 13.0"| Sm110a
    JetsonThor --> Sm110a
    IgxThor --> Sm110a
    IgxThor --> Sm120
    Gb10 --> Sm121a
```

Sources: [cmake/aarch64_linux_toolchain.cmake:51-102]()

---

## Implementation Details

### Variable Initialization
The build system uses a `set_ifndef` macro to provide default values while allowing user overrides via the command line.

```cmake
macro(set_ifndef var val)
  if(NOT DEFINED ${var})
    set(${var} ${val})
  endif()
  message(STATUS "Configurable variable ${var} set to ${${var}}")
endmacro()
```
Sources: [cmake/aarch64_linux_toolchain.cmake:37-42]()

### CUDA Version Safety
To prevent ambiguity with internal CUDA macros, the build system mandates the use of `CUDA_CTK_VERSION` instead of `CUDA_VERSION`.

```cmake
if(DEFINED CUDA_VERSION)
  message(FATAL_ERROR "CUDA_VERSION can cause ambiguity... Please use -DCUDA_CTK_VERSION")
endif()
```
Sources: [cmake/aarch64_linux_toolchain.cmake:44-49]()

### Cross-Compiler Configuration
The toolchain explicitly sets the `aarch64-linux-gnu` compilers and the CUDA host compiler:

- **C/C++ Compiler**: `/usr/bin/aarch64-linux-gnu-gcc` and `g++` [cmake/aarch64_linux_toolchain.cmake:21-22]().
- **CUDA Host Compiler**: Forced to match the CXX compiler [cmake/aarch64_linux_toolchain.cmake:28-31]().
- **Search Paths**: The toolchain restricts CMake search paths to the target environment (`ONLY`) for libraries and includes, but allows `NEVER` for programs to ensure host build tools are used [cmake/aarch64_linux_toolchain.cmake:105-107]().

Sources: [cmake/aarch64_linux_toolchain.cmake:17-34](), [cmake/aarch64_linux_toolchain.cmake:104-108]()

---

# Page: Dependencies Management

# Dependencies Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/FindNVRTC.cmake](cmake/FindNVRTC.cmake)
- [cmake/FindTensorRT.cmake](cmake/FindTensorRT.cmake)
- [cmake/GuidedDecoding.cmake](cmake/GuidedDecoding.cmake)

</details>



## Purpose and Scope

This page documents the external system dependencies, custom CMake find modules, and third-party submodules required by the TensorRT-Edge-LLM SDK. It covers the discovery, configuration, and build-time integration of core runtime components including CUDA, TensorRT, NVRTC, the ONNX parser, the XGrammar guided-decoding backend, and auxiliary third-party libraries.

Sources: [.gitmodules:1-17](), [cmake/FindNVRTC.cmake:1-126](), [cmake/FindTensorRT.cmake:1-138](), [cmake/GuidedDecoding.cmake:1-57]()

---

## TensorRT and ONNX Parser Discovery

The SDK relies on a custom CMake find module, `cmake/FindTensorRT.cmake`, to locate the TensorRT runtime and its associated ONNX parser component. This module facilitates multi-version installations on x86 and ARM platforms by honoring specific root environment variables.

### Search Logic and Imported Targets

`cmake/FindTensorRT.cmake` resolves paths using the following configuration flow:
1. Prioritizes `TRT_PACKAGE_DIR` as the primary root hint, falling back to `TENSORRT_ROOT`, `/usr`, and `/opt/tensorrt` [cmake/FindTensorRT.cmake:16-21]().
2. Searches platform-specific library suffixes, including Linux target architectures and QNX ARM64 (`lib/aarch64-qnx`) [cmake/FindTensorRT.cmake:22-27]().
3. Discovers core inference libraries (`tensorrt_rtx` or `nvinfer`) [cmake/FindTensorRT.cmake:34-60]() and ONNX parser libraries (`tensorrt_onnxparser_rtx` or `nvonnxparser`) [cmake/FindTensorRT.cmake:35-70]().
4. Constructs modern imported targets: `TensorRT::TensorRT` and `TensorRT::OnnxParser` [cmake/FindTensorRT.cmake:117-133]().

**Diagram: TensorRT Discovery to Imported Targets**
```mermaid
graph TB
    TRT_ROOT["TRT_PACKAGE_DIR / TENSORRT_ROOT"] -->|Hints| FIND_PATH["FindTensorRT.cmake"]
    FIND_PATH -->|Locates| TRT_LIB["TensorRT_LIBRARY<br/>nvinfer / tensorrt_rtx"]
    FIND_PATH -->|Locates| PARSER_LIB["TensorRT_OnnxParser_LIBRARY<br/>nvonnxparser"]
    TRT_LIB -->|Creates Target| TRT_TARGET["TensorRT::TensorRT"]
    PARSER_LIB -->|Creates Target| ONNX_TARGET["TensorRT::OnnxParser"]
    TRT_TARGET -->|Interface Link| ONNX_TARGET
    ONNX_TARGET -->|Used By| BUILDER["edgellmBuilder"]

    subgraph "Natural Language Space"
        TRT_ROOT
        FIND_PATH
    end

    subgraph "Code Entity Space"
        TRT_TARGET
        ONNX_TARGET
        BUILDER
    end
```

**Analysis**: The diagram maps natural-language configuration variables (`TRT_PACKAGE_DIR`) to CMake find logic and imported targets like `TensorRT::OnnxParser`, which link directly into `edgellmBuilder`.

Sources: [cmake/FindTensorRT.cmake:16-138]()

---

## NVRTC JIT Compilation Support

Plugin JIT compilation and runtime code generation are managed by `cmake/FindNVRTC.cmake`. This module handles finding headers and dynamic/static libraries for the NVIDIA Runtime Compilation library.

### Key Resolution Mechanisms

*   **Root Hints**: Scans `NVRTC_ROOT_DIR`, `CUDA_TARGET_DIR`, and `CUDA_DIR` [cmake/FindNVRTC.cmake:16-21]().
*   **Dynamic vs Static Linking**: On non-Windows platforms, if dynamic `libnvrtc` is absent, it searches target sysroots for versioned `.so.*` libraries or static libraries (`libnvrtc_static.a`, `libnvrtc-builtins_static.a`, and `libnvptxcompiler_static.a`) [cmake/FindNVRTC.cmake:56-115]().
*   **Fatal Validation**: Aborts configuration if `nvrtc.h` or required NVRTC archives are missing [cmake/FindNVRTC.cmake:117-124]().

Sources: [cmake/FindNVRTC.cmake:1-126]()

---

## Guided Decoding via XGrammar

Guided decoding capabilities are integrated through the XGrammar backend, configured via `cmake/GuidedDecoding.cmake` and managed as a Git submodule [cmake/GuidedDecoding.cmake:1-11]().

### Build Integration

*   **Submodule Verification**: Asserts that required submodules and headers (such as `3rdparty/picojson/picojson.h` and `3rdparty/dlpack/include/dlpack/dlpack.h`) exist under `3rdParty/xgrammar` [cmake/GuidedDecoding.cmake:11-25]().
*   **Source Selection**: Recursively compiles C++ source files under `3rdParty/xgrammar/cpp/*.cc` while explicitly excluding the Python binding layer (`tvm_ffi`) to eliminate Python dependencies from the C++ core [cmake/GuidedDecoding.cmake:27-36]().
*   **Library Target**: Creates the `xgrammarCore` static library target with hidden symbol visibility and thread support [cmake/GuidedDecoding.cmake:43-55]().

**Diagram: Guided Decoding Resolution and Linking**
```mermaid
graph TB
    SUBMOD[".gitmodules<br/>3rdParty/xgrammar"] -->|Checks Paths| PROBE["_xgr_probes<br/>cmake/GuidedDecoding.cmake"]
    PROBE -->|Filters Sources| GLOB["XGRAMMAR_SRCS<br/>cpp/*.cc excluding tvm_ffi"]
    GLOB -->|Defines Target| TARGET["xgrammarCore (STATIC)"]
    TARGET -->|Links To| CORE["edgellmCore"]

    subgraph "Natural Language Space"
        SUBMOD
    end

    subgraph "Code Entity Space"
        PROBE
        GLOB
        TARGET
        CORE
    end
```

**Analysis**: This diagram illustrates how the submodule checkout defined in `.gitmodules` is processed by `cmake/GuidedDecoding.cmake` to produce the `xgrammarCore` target, which links into `edgellmCore`.

Sources: [.gitmodules:14-17](), [cmake/GuidedDecoding.cmake:1-57]()

---

## Third-Party Submodules and Dependencies

External repositories are pinned via Git submodules within the `3rdParty/` directory to ensure reproducible builds.

| Submodule / Library | Path | Purpose | Source Repository |
|---------------------|------|---------|-------------------|
| **googletest** | `3rdParty/googletest` | C++ unit testing framework | `https://github.com/google/googletest.git` [.gitmodules:2-5]() |
| **nlohmannJson** | `3rdParty/nlohmannJson` | JSON parsing for configuration and metadata | `https://github.com/nlohmann/json.git` [.gitmodules:6-9]() |
| **NVTX** | `3rdParty/NVTX` | Profiling instrumentation ranges | `https://github.com/NVIDIA/NVTX.git` [.gitmodules:10-13]() |
| **xgrammar** | `3rdParty/xgrammar` | Guided decoding and grammar matching | `https://github.com/mlc-ai/xgrammar.git` [.gitmodules:14-17]() |

Sources: [.gitmodules:1-17]()

---

# Page: Build Targets

# Build Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/CuteDsl.cmake](cmake/CuteDsl.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents all CMake build targets defined in the TensorRT-Edge-LLM SDK build system. Build targets are the compilation outputs produced by the CMake build process, including static libraries, shared libraries, executables, and test binaries. Each target is defined with specific source files, include directories, link dependencies, and build properties.

This section also details the specialized CuTe DSL artifact generation workflow, the XQA cubin generation pipeline, and support for experimental models like Cosmos3 and Nemotron-3.5-ASR.

---

## Build Target Overview

The build system produces primary targets organized into core static libraries for internal linking, shared libraries for TensorRT plugin loading, interface libraries for dependency aggregation, and executables for model building and inference.

```mermaid
graph TD
    subgraph "Static Libraries"
        kernels["edgellmKernels"]
        core["edgellmCore"]
        builder["edgellmBuilder"]
    end
    
    subgraph "Shared Libraries"
        plugin["NvInfer_edgellm_plugin.so"]
    end
    
    subgraph "Interface Libraries"
        commonExt["commonLibraryExt"]
    end
    
    subgraph "Executables"
        llmBuild["llm_build"]
        llmInference["llm_inference"]
        cosmos3Policy["cosmos3_policy_inference"]
        nemotronAsr["nemotron_asr_inference"]
    end
    
    subgraph "External Artifacts"
        cuteDSL["CuTe DSL Artifacts (.a)"]
        xqaCubins["XQA Cubins (.cubin.cpp)"]
    end
    
    xqaCubins -.-> kernels
    cuteDSL -.-> kernels
    cuteDSL -.-> core
    cuteDSL -.-> plugin
    
    kernels --> plugin
    commonExt --> plugin
    builder --> llmBuild
    core --> llmInference
    plugin --> llmInference
    
    style kernels fill:#f9f9f9
    style core fill:#f9f9f9
    style builder fill:#f9f9f9
    style plugin fill:#e9e9e9
    style commonExt fill:#e9e9e9
    style cuteDSL stroke-dasharray: 5 5
    style xqaCubins stroke-dasharray: 5 5
```

**Sources**: [cpp/CMakeLists.txt:93-132](), [cpp/CMakeLists.txt:141](), [cmake/XQACubins.cmake:137-140](), [CMakeLists.txt:221-236]()

---

## Core Static Libraries

### edgellmKernels

**Build Definition**: [cpp/CMakeLists.txt:93-94]()

**Purpose**: Provides CUDA kernel implementations and common utilities. It serves as the foundation for both the runtime core and the TensorRT plugins.

**Implementation Details**:
- **Separable Compilation**: Enabled via `CUDA_SEPARABLE_COMPILATION ON` [cpp/CMakeLists.txt:99]() to support complex template-based kernels like MoE Marlin.
- **Relocatable Device Code (RDC)**: Specifically enabled for MoE Marlin and NVF4 decoding kernels [cpp/CMakeLists.txt:87-91]().
- **Conditional Compilation**: FMHA kernels are conditionally excluded based on the `CMAKE_CUDA_ARCHITECTURES` to reduce binary size [cpp/CMakeLists.txt:58-62]().
- **XQA Integration**: Automatically includes generated XQA cubin sources and sets up dependencies on the `generateXQACubins` target [cmake/XQACubins.cmake:137-140]().

### edgellmCore

**Build Definition**: [cpp/CMakeLists.txt:103-115]()

**Purpose**: The primary runtime library. It aggregates kernels, samplers, multimodal processing, action models, and the tokenizer.

**Key Components Linked**:
- `sampler/*.cpp, .cu`: Token sampling logic [cpp/CMakeLists.txt:79-80]().
- `multimodal/*.cpp`: Vision-language model support [cpp/CMakeLists.txt:81]().
- `action/*.cpp`: Robotics/Trajectory model support [cpp/CMakeLists.txt:82]().
- `tokenizer/*.cpp`: Llama and Qwen tokenization [cpp/CMakeLists.txt:101]().

### edgellmBuilder

**Build Definition**: [cpp/CMakeLists.txt:125]()

**Purpose**: Encapsulates the TensorRT engine building logic and ONNX parser integration [cpp/CMakeLists.txt:128]().

**Sources**: [cpp/CMakeLists.txt:73-128](), [cmake/XQACubins.cmake:127-140]()

---

## Shared Libraries

### NvInfer_edgellm_plugin.so

**Build Definition**: [cpp/CMakeLists.txt:132]()

**Purpose**: A shared library containing custom TensorRT plugins (e.g., `AttentionPlugin`, `MambaPlugin`). This is dynamically loaded by the TensorRT runtime during inference.

**Link Dependencies**:
- `edgellmKernels`: Provides the underlying CUDA implementations [cpp/CMakeLists.txt:141]().
- `commonLibraryExt`: Provides TensorRT and CUDA runtime symbols [cpp/CMakeLists.txt:141]().

**Sources**: [cpp/CMakeLists.txt:131-141]()

---

## CuTe DSL Artifact Generation

The build system integrates a specialized workflow for high-performance kernels generated via the CuTe Domain Specific Language (DSL).

### Configuration and Setup
The `ENABLE_CUTE_DSL` CMake flag controls which kernel groups are integrated [cmake/CuteDsl.cmake:54-59]():
- `OFF`: Disable CuTe DSL kernels.
- `ALL`: Enable all available groups (FMHA, GDN, SSD, GEMM, MoE).
- `fmha`: FP16 Context/ViT FMHA baseline (default).
- `fmha;gdn`: Semicolon-separated list for selective inclusion.

### Artifact Resolution Flow
Artifacts are static libraries (`libcutedsl_<arch>.a`) and headers located in `cpp/kernels/cuteDSLArtifact/{arch}/{artifact_tag}/` [cmake/CuteDsl.cmake:20-21](). If missing, the build system can auto-extract prebuilt tarballs from `kernelSrcs/cuteDSLPrebuilt/` [cmake/CuteDsl.cmake:23-24]().

```mermaid
graph TD
    A["CMake: cute_dsl_setup()"] --> B{"ENABLE_CUTE_DSL == OFF?"}
    B -- No --> C["_cute_dsl_infer_artifact_tag()"]
    C --> D{"Artifact Directory Exists?"}
    D -- No --> E["Extract Prebuilt Tarball from kernelSrcs/cuteDSLPrebuilt/"]
    D -- Yes --> F["Link Artifact to TARGETS"]
    E --> F
    F --> G["Set CUTE_DSL_GROUP_ENABLED Definitions"]
```

**Key Functions**:
- `_cute_dsl_infer_artifact_tag`: Automatically selects the GPU architecture tag (e.g., `sm_110` for `jetson-thor`) if not explicitly set via `CUTE_DSL_ARTIFACT_TAG` [cmake/CuteDsl.cmake:104-127]().
- `cute_dsl_setup`: Configures compile definitions (e.g., `CUTE_DSL_FMHA_ENABLED`) and links the artifact to `edgellmKernels`, `edgellmCore`, and `NvInfer_edgellm_plugin` [cmake/CuteDsl.cmake:183-215](), [cpp/CMakeLists.txt:141]().

**Sources**: [cmake/CuteDsl.cmake:18-215](), [cpp/CMakeLists.txt:141]()

---

## XQA Cubin Generation

The XQA (eXtreme Query Attention) kernels utilize a pre-compiled cubin approach to optimize build times and support multiple GPU architectures.

### Workflow
The `edgellm_xqa_cubins_setup` function orchestrates the generation process [cmake/XQACubins.cmake:62-125]():
1. **SM Detection**: Identifies required SM versions from `CMAKE_CUDA_ARCHITECTURES` (e.g., 80, 87, 101, 121) [cmake/XQACubins.cmake:22-60]().
2. **Cubin Generation**: Invokes `kernelSrcs/xqa/gen_cubins.py` using the Python interpreter to compile `.cu` files into `.cubin.cpp` artifacts [cmake/XQACubins.cmake:102-112]().
3. **Target Integration**: The `generateXQACubins` custom target is created to ensure cubins are generated before any dependent libraries are compiled [cmake/XQACubins.cmake:113]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        genScript["kernelSrcs/xqa/gen_cubins.py"]
        cmakeFunc["edgellm_xqa_cubins_setup"]
        customTarget["generateXQACubins"]
        outFiles["*.cubin.cpp"]
    end
    
    cmakeFunc -- "executes" --> genScript
    genScript -- "produces" --> outFiles
    outFiles -- "attached to" --> customTarget
    customTarget -- "dependency of" --> kernels["edgellmKernels"]
```

**Sources**: [cmake/XQACubins.cmake:22-140]()

---

## Experimental Models Support

The build system provides an optional flag `BUILD_EXPERIMENTAL_MODELS` to include support for specialized architectures such as Cosmos3 and Nemotron-3.5-ASR.

### Cosmos3-Edge
When enabled, the system builds the `cosmos3_policy_inference` and `cosmos3_policy_build` executables [CMakeLists.txt:222-226](). These targets support multimodal reasoning and action-generation policies.

### Nemotron-3.5-ASR
Enabling experimental models also builds the `nemotron_asr_inference` target [CMakeLists.txt:232-236](). This implements an RNN-T transcription runtime for audio-to-text processing.

**Sources**: [CMakeLists.txt:217-236]()

---

## Code Coverage Instrumentation

When `ENABLE_COVERAGE` is set to `ON`, the build system instruments C++ source files for coverage analysis using `gcov`.

### Implementation
- **Compiler Flags**: Appends `--coverage -fprofile-abs-path` to `CMAKE_CXX_FLAGS` [cmake/CodeCoverage.cmake:47]().
- **Linker Flags**: Appends `--coverage` to executable and shared linker flags [cmake/CodeCoverage.cmake:48-49]().
- **CUDA Exclusion**: CUDA `.cu` files are intentionally **not** instrumented. Instrumentation of `nvcc` generated temporary files leads to unresolvable source references in `gcov` [cmake/CodeCoverage.cmake:22-26](), [cmake/CodeCoverage.cmake:51-53]().

**Sources**: [cmake/CodeCoverage.cmake:16-56](), [CMakeLists.txt:37-38]()

---

## Target Build Flags and Optimization

| Target Category | Key Flags | Purpose |
| :--- | :--- | :--- |
| **Global C++** | `-Wall -Werror -fPIC` | Standard safety and position-independent code [CMakeLists.txt:28-30](). |
| **Global CUDA** | `-Xcompiler=-Werror` | Enforce strict compilation for kernels [CMakeLists.txt:31-33](). |
| **MoE Kernels** | `-rdc=true` | Enable Relocatable Device Code for cross-compilation unit referencing [cpp/CMakeLists.txt:90-91](). |
| **FMHA Kernels** | `EXCLUDE_SM_XX` | Preprocessor defines to skip unused GPU architectures [cpp/CMakeLists.txt:58-62](). |
| **AARCH64 Link** | `-Wl,--unresolved-symbols=ignore-in-shared-libs` | Handle embedded board dependencies during cross-compilation [CMakeLists.txt:180-181](). |

**Sources**: [CMakeLists.txt:28-34](), [CMakeLists.txt:180-181](), [cpp/CMakeLists.txt:58-62](), [cpp/CMakeLists.txt:90-91]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [MANIFEST.in](MANIFEST.in)

</details>



## Purpose and Scope

The `packaging/` directory and associated distribution configurations provide the automation, scripts, and configuration files necessary to package TensorRT-Edge-LLM into deployable artifacts. This includes Python wheel construction via `wheellib`, containerization configurations, CMake packaging rules, source distribution manifests like `[MANIFEST.in](MANIFEST.in:1-5)`, and clean exclusion controls via `[.dockerignore](.dockerignore:1-19)`. This page details how these components interact to build, package, and distribute the runtime, extensions, and Python frontends for edge devices.

---

## 1. Python Wheel Construction and `wheellib`

Python distribution for TensorRT-Edge-LLM relies on custom wheel-building utilities located around `wheellib`. The wheel construction process compiles native C++ shared libraries (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, `edgellmBuilder`), packages custom TensorRT plugins, and bundles the Python bindings and wrapper scripts into a standard `.whl` package.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Build & Packaging Pipeline"]
        SourceCode["Python Source & C++ Libraries"] --> WheelLib["wheellib Builder"]
        ManifestConfig["Manifest Configuration"] --> SourceDist["Source Distribution sdist"]
        DockerClean["Docker Ignore Rules"] --> ContainerBuild["Docker Image Build"]
    end

    subgraph CodeEntitySpace["Code Entity Mappings"]
        WheelLib -->|Uses| SetupPy["setup.py / pyproject.toml"]
        ManifestConfig -->|Applies| ManifestIn["MANIFEST.in"]
        DockerClean -->|Applies| DockerIgnore[".dockerignore"]
    end

    Sources: .dockerignore:1-19 MANIFEST.in:1-5
```

### Key Functions of `wheellib`
- **Native Extension Packaging:** Bundles compiled `.so` or `.pyd` files alongside Python modules.
- **Dependency Resolution:** Ensures required runtime libraries (such as TensorRT plugins and CUDA runtimes) are correctly linked or stubbed within the wheel package path.
- **Metadata Generation:** Generates `PKG-INFO` and entry points for CLI tools like `tensorrt-edgellm-export-llm` and `tensorrt-edgellm-build`.

Sources: [.dockerignore:1-18](), [MANIFEST.in:1-4]()

---

## 2. Source Distribution and `MANIFEST.in`

The `[MANIFEST.in](MANIFEST.in:1-5)` file explicitly controls which files and directories are included or excluded when building source distributions (`sdist`). In TensorRT-Edge-LLM, test suites are pruned from source distributions to reduce package size and prevent unnecessary test overhead on end-user installations.

```
prune tests
```

As specified in `[MANIFEST.in:4-4]`, the `tests` directory is pruned from all source builds:
```python
prune tests
```

Sources: [MANIFEST.in:1-4]()

---

## 3. Containerization and Docker Integration

Container-based distribution relies on optimized Docker images built using ignore rules defined in `[.dockerignore](.dockerignore:1-19)`. These rules prevent local build artifacts, caches, and version-control metadata from polluting the build context, ensuring reproducible container images.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Docker Context Optimization"]
        DevEnv["Local Development Environment"] -->|Filters Context| DockerIgnore["Docker Ignore Engine"]
        DockerIgnore -->|Excludes Caches| BuildCache["__pycache__, .pytest_cache"]
        DockerIgnore -->|Excludes Artifacts| BuildArtifacts["build/, build_*, dist/"]
        DockerIgnore -->|Excludes Version Control| GitMeta[".git, .github"]
        DockerIgnore --> FinalContext["Clean Docker Build Context"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        DockerIgnore -->|Reads Patterns| DotDockerIgnore[".dockerignore"]
    end

    Sources: .dockerignore:1-19
```

### Excluded Patterns in `[.dockerignore](.dockerignore:1-19)`
The file explicitly filters out the following paths:
- Version control and CI workflows: `.git` [/.dockerignore:1-1-1](), `.github` [/.dockerignore:2-2]()
- Python and testing caches: `.pytest_cache` [/.dockerignore:3-3](), `.ruff_cache` [/.dockerignore:4-4](), `.mypy_cache` [/.dockerignore:5-5](), `.cache` [/.dockerignore:6-6](), `__pycache__` [/.dockerignore:7-7]()
- Compiled python bytecode: `*.pyc` [/.dockerignore:8-8](), `*.pyo` [/.dockerignore:9-9](), `*.pyd` [/.dockerignore:10-10]()
- Build outputs and distributions: `*.egg-info` [/.dockerignore:11-11](), `build` [/.dockerignore:12-12](), `build_*` [/.dockerignore:13-13](), `dist` [/.dockerignore:14-14]()
- Documentation builds and logs: `docs/build` [/.dockerignore:15-15](), `docs/source/_build` [/.dockerignore:16-16](), `htmlcov` [/.dockerignore:17-17](), `*.log` [/.dockerignore:18-18]()

Sources: [.dockerignore:1-18]()

---

## 4. Release Artifacts and Distribution Workflow

Release artifacts generated by the packaging pipeline include:
1. **Python Wheels (`.whl`)**: Distributed via internal or external package indices for target architectures (e.g., `manylinux`, Jetson ARM64).
2. **Container Images**: Pre-built runtime containers containing TensorRT, CUDA dependencies, and the `edgellm` binaries.
3. **Source Archives (`.tar.gz`)**: Cleaned source distributions generated with `[MANIFEST.in](MANIFEST.in:1-5)` constraints applied.

| Artifact Type | Format | Target Consumer | Key Exclusions / Filters |
|---|---|---|---|
| Python Wheel | `.whl` | Python Developers / Runtime Users | Test suites, local build caches |
| Source Dist | `.tar.gz` | Package Maintainers | `tests` (`[MANIFEST.in:4-4]()`) |
| Container Image | OCI Image | Edge Deployment / Production | `.git`, `build/`, `dist/` (`[.dockerignore:1-18]()`) |

Sources: [.dockerignore:1-18](), [MANIFEST.in:1-4]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page provides a high-level overview for developers contributing to the TensorRT-Edge-LLM project. It outlines the end-to-end development lifecycle, including environment setup, coding standards, contribution workflows, automated quality gates, testing infrastructure, and debugging tools. This guide serves both internal NVIDIA developers and external open-source contributors.

For detailed instructions on setting up your environment, see [Setting Up Development Environment](#6.1). For comprehensive style rules, see [Coding Standards](#6.2). For contribution steps, see [Contributing Workflow](#6.3). For automated checks, see [Code Quality Tools](#6.4). For testing and CI pipelines, see [Testing and Continuous Integration](#6.5). For engine accuracy verification, see [Debugging and Accuracy Validation](#6.6).

**Sources:** [CONTRIBUTING.md:1-8]()

## Development Workflow Overview

The contribution lifecycle relies on a fork-and-pull-request model where local changes are validated against automated style checkers and pre-commit hooks before being submitted upstream via `git push` [CONTRIBUTING.md:80-98](). 

### Workflow: From Code to Merge

```mermaid
graph TB
    subgraph "LocalDevelopment"
        [FORK]["fork"] --> [CLONE]["git clone"]
        [CLONE] --> [SETUP]["pip install pre-commit"]
        [SETUP] --> [ISSUE]["IssueRequest"]
        [ISSUE] --> [BRANCH]["git checkout"]
        [BRANCH] --> [CODE]["Write Code"]
        [CODE] --> [COMMIT]["git commit -s"]
        [COMMIT] --> [PRECOMMIT]["pre-commit hooks"]
    end
    
    subgraph "ValidationAndReview"
        [PRECOMMIT] -- "Passed" --> [PUSH]["git push"]
        [PRECOMMIT] -- "Failed" --> [FIX]["git diff"]
        [FIX] --> [CODE]
        [PUSH] --> [PR]["Pull Request"]
        [PR] --> [CI]["GitHub CI Pipeline"]
        [CI] --> [REVIEW]["Maintainer Review"]
        [REVIEW] -- "Approved" --> [MERGE]["Merge PR"]
    end
```
**Sources:** [CONTRIBUTING.md:80-98]()

## Repository Structure for Development

Key development configuration files and documentation resources are distributed throughout the repository roots.

| Resource | File Path | Purpose |
|----------|-----------|---------|
| Contribution Rules | `CONTRIBUTING.md` | PR process, commit guidelines, and developer workflow |
| Pre-commit Config | `.pre-commit-config.yaml` | Automated formatting, linting, and license checking rules |
| C++ Formatting | `.clang-format` | clang-format style configuration |
| Issue Templates | `.github/ISSUE_TEMPLATE/` | Templates for reporting bugs and requesting features |

**Sources:** [CONTRIBUTING.md:9-13](), [.pre-commit-config.yaml:1-72]()

## Setting Up Development Environment

To start contributing, developers must clone the repository, install Python dependencies, and activate local `pre-commit` hooks. This guarantees that contributions adhere to formatting rules before commits are finalized.

For detailed instructions on cloning, setting up pre-commit hooks, and configuring development tools, see [Setting Up Development Environment](#6.1).

**Sources:** [CONTRIBUTING.md:36-43](), [CONTRIBUTING.md:82-91]()

## Coding Standards

TensorRT-Edge-LLM enforces strict coding guidelines for both C++ and Python codebases to maintain readability, performance, and correctness. C++ formatting is guided by `.clang-format`, while Python code is formatted using `black` and `yapf`.

For detailed C++ and Python coding guidelines, naming conventions, and formatting rules, see [Coding Standards](#6.2).

**Sources:** [CONTRIBUTING.md:9-29](), [.clang-format:1-50]()

## Contributing Workflow

All changes follow a structured path starting with issue creation, branching, conventional commits, and review routing via `CODEOWNERS`.

For step-by-step guidance on the contribution process, issues, branches, PRs, reviews, and conventional commit naming, see [Contributing Workflow](#6.3).

**Sources:** [CONTRIBUTING.md:4-7](), [CONTRIBUTING.md:77-132]()

## Code Quality Tools

Automated quality checks run locally via `pre-commit` and remotely via GitHub Actions workflows. These tools run linters, formatters, license header checks, and spelling validators.

### Quality Tool Execution Flow

```mermaid
graph LR
    subgraph "QualityTools"
        [git_commit]["git commit"] --> [pre_commit_run]["pre-commit run"]
        [pre_commit_run] --> [isort_tool["isort"]]
        [pre_commit_run] --> [yapf_tool["yapf"]]
        [pre_commit_run] --> [clang_format_tool["clang-format"]]
        [pre_commit_run] --> [codespell_tool["codespell"]]
        [isort_tool] --> [pass_check["Pass or Fail"]]
        [yapf_tool] --> [pass_check]
        [clang_format_tool] --> [pass_check]
        [codespell_tool] --> [pass_check]
    end
```
**Sources:** [.pre-commit-config.yaml:1-72](), [CONTRIBUTING.md:44-72]()

For detailed documentation on automated quality checks, see [Code Quality Tools](#6.4).

**Sources:** [.pre-commit-config.yaml:1-72](), [CONTRIBUTING.md:44-72]()

## Testing and Continuous Integration

The testing infrastructure spans C++ Google Test unit tests, Python unit tests, integration test lists, and automated GitHub Actions CI pipelines ensuring regressions are caught early.

For a complete overview of the test pyramid, C++ `gtest` suites, integration definitions, and CI workflows, see [Testing and Continuous Integration](#6.5).

**Sources:** [CONTRIBUTING.md:94-98]()

## Debugging and Accuracy Validation

Accuracy validation ensures that TensorRT inference engines match HuggingFace reference models within acceptable numerical tolerances. This workflow leverages `IDebugListener` for tensor inspection and `compare_hf_trt_tensors.py` for automated discrepancy analysis.

For details on the debug agent workflow and tensor comparison utilities, see [Debugging and Accuracy Validation](#6.6).

---

## Summary of Child Pages

For detailed information on specific development topics, refer to the following child pages:
- [Setting Up Development Environment](#6.1) — Guide to cloning, setting up pre-commit hooks, and configuring development tools.
- [Coding Standards](#6.2) — Document C++ and Python coding guidelines, naming conventions, and formatting rules.
- [Contributing Workflow](#6.3) — Step-by-step guide to the contribution process: issues, branches, PRs, reviews.
- [Code Quality Tools](#6.4) — Document automated quality checks: pre-commit hooks, formatters, linters.
- [Testing and Continuous Integration](#6.5) — Overview of the test pyramid: C++ gtest unit tests, Python unit tests, and GitHub Actions pipelines.
- [Debugging and Accuracy Validation](#6.6) — Document the inject-debug-tensors workflow and `compare_hf_trt_tensors.py`.

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides technical guidance for configuring a local development environment for TensorRT-Edge-LLM. It details repository initialization, Git submodule management, developer environment variables, contribution rules, and the configuration of automated quality enforcement tools.

## Overview

The TensorRT-Edge-LLM development environment is designed to ensure consistency across C++ and Python components. Key elements include:
- **Git Submodules**: Management of third-party C++ libraries like `googletest` and `NVTX` [.gitmodules:1-9]().
- **Pre-commit Hooks**: Automated validation of code style, licensing, and correctness via `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-72]().
- **Developer Guidelines**: Adherence to `AGENTS.md` and `CONTRIBUTING.md` for contribution rules, coding style, and DCO sign-offs [AGENTS.md:7-26](), [CONTRIBUTING.md:1-132]().
- **Environment Variables**: Mandatory configuration for paths (`TRT_PACKAGE_DIR`, `LLM_SDK_DIR`, `LD_LIBRARY_PATH`) required during build and test execution [AGENTS.md:16-17]().

Sources: [.gitmodules:1-9](), [.pre-commit-config.yaml:1-72](), [AGENTS.md:7-26](), [CONTRIBUTING.md:1-132]()

## Repository Structure and Submodules

The project utilizes Git submodules to maintain external dependencies without bloating the primary source tree. These are defined in the `.gitmodules` file and reside within the `3rdParty/` directory.

### Submodule Architecture
```mermaid
graph TD
    ROOT["TensorRT-Edge-LLM<br/>(root repository)"]
    SUBMODULE_DIR["3rdParty/<br/>(submodules directory)"]
    GTEST["3rdParty/googletest<br/>google/googletest"]
    JSON["3rdParty/nlohmannJson<br/>nlohmann/json"]
    NVTX["3rdParty/NVTX<br/>NVIDIA/NVTX"]
    
    ROOT --> SUBMODULE_DIR
    SUBMODULE_DIR --> GTEST
    SUBMODULE_DIR --> JSON
    SUBMODULE_DIR --> NVTX
    
    GTEST -.defined in.-> GITMODULES[".gitmodules:1-3"]
    JSON -.defined in.-> GITMODULES[".gitmodules:4-6"]
    NVTX -.defined in.-> GITMODULES[".gitmodules:7-9"]
```

**Sources**: [.gitmodules:1-9]()

### Submodule Dependencies

| Submodule Path | Repository URL | Purpose |
|----------------|----------------|---------|
| `3rdParty/googletest` | `https://github.com/google/googletest.git` | C++ unit testing framework [.gitmodules:1-3]() |
| `3rdParty/nlohmannJson` | `https://github.com/nlohmann/json.git` | JSON parsing and serialization for C++ [.gitmodules:4-6]() |
| `3rdParty/NVTX` | `https://github.com/NVIDIA/NVTX.git` | NVIDIA Tools Extension for performance profiling [.gitmodules:7-9]() |

Sources: [.gitmodules:1-9]()

## Cloning and Initialization

### Initial Clone
To ensure all dependencies are available for the build system, clone the repository using the `--recursive` flag:
```bash
git clone --recursive https://github.com/NVIDIA/TensorRT-Edge-LLM.git
```

### Manual Initialization
If the repository was cloned without submodules, they must be initialized and updated explicitly:
```bash
git submodule update --init --recursive
```
This is required before configuring C++ builds, as modules like `googletest` and `NVTX` are expected under `3rdParty/` [AGENTS.md:18](), [.gitmodules:1-9]().

Sources: [AGENTS.md:18](), [.gitmodules:1-9]()

## Pre-commit Hook Configuration

The repository uses the `pre-commit` framework to enforce coding standards before code is committed [CONTRIBUTING.md:36-42](). The configuration is defined in `.pre-commit-config.yaml`. Developers are required to run these hooks, and if files are modified by the hooks, they must re-stage and commit again [AGENTS.md:14]().

### Hook Execution Pipeline
The following diagram illustrates how the `pre-commit` framework processes files during a `git commit` operation, mapping specific hooks to their respective code entities.

```mermaid
graph TB
    COMMIT_CMD["git commit -s"]
    
    subgraph "Pre-commit Framework"
        direction TB
        ISORT["isort<br/>(Python Imports)"]
        LIC_PY["insert-license<br/>(Python Headers)"]
        LIC_CPP["insert-license<br/>(C++/CUDA Headers)"]
        YAPF["yapf<br/>(Python Formatter)"]
        CLANG["clang-format<br/>(C++/CUDA Formatter)"]
        CMAKE["cmake-format<br/>(Build Scripts)"]
        SPELL["codespell<br/>(Documentation/Strings)"]
        FLAKE["autoflake<br/>(Unused Python Code)"]
    end

    COMMIT_CMD --> ISORT
    ISORT --> LIC_PY
    LIC_PY --> LIC_CPP
    LIC_CPP --> YAPF
    YAPF --> CLANG
    CLANG --> CMAKE
    CMAKE --> SPELL
    SPELL --> FLAKE
    
    FLAKE -->|"Pass"| SUCCESS["Commit Recorded"]
    FLAKE -->|"Fail"| BLOCK["Commit Blocked"]
    
    ISORT -.config.-> PRE_CFG[".pre-commit-config.yaml:10-13"]
    LIC_PY -.config.-> PRE_CFG2[".pre-commit-config.yaml:18-26"]
    LIC_CPP -.config.-> PRE_CFG3[".pre-commit-config.yaml:27-41"]
    YAPF -.config.-> PRE_CFG4[".pre-commit-config.yaml:42-45"]
    CLANG -.config.-> PRE_CFG5[".pre-commit-config.yaml:46-56"]
    CMAKE -.config.-> PRE_CFG6[".pre-commit-config.yaml:57-60"]
    SPELL -.config.-> PRE_CFG7[".pre-commit-config.yaml:61-67"]
    FLAKE -.config.-> PRE_CFG8[".pre-commit-config.yaml:68-72"]
```

**Sources**: [.pre-commit-config.yaml:1-72](), [AGENTS.md:12-15]()

### Hook Details and Exclusions

| Hook ID | File Types | Key Arguments / Logic |
|:---|:---|:---|
| `insert-license` | `.py`, `.cpp`, `.cu`, `.h` | Injects `LICENSE_HEADER` content into the top 20 lines [.pre-commit-config.yaml:18-41]() |
| `yapf` | `.py` | Python code formatting [.pre-commit-config.yaml:45]() |
| `clang-format` | `c++`, `c`, `cuda` | C++/CUDA formatting [.pre-commit-config.yaml:49-50]() |
| `codespell` | All (except `.json`) | Ignores technical terms like `rouge`, `inout`, `strat` [.pre-commit-config.yaml:61-67]() |
| `autoflake` | `.py` | Removes unused imports and variables in-place [.pre-commit-config.yaml:71-72]() |

### Exclusion Rules
The project defines strict exclusion patterns to prevent hooks from modifying third-party code or generated artifacts:
- **Global Exclusions**: All files in `3rdParty/`, `kernelSrcs/`, and `cpp/common/json/jsmn.h` are ignored [.pre-commit-config.yaml:2-7]().
- **Generated Artifacts**: Files ending in `cubin.cpp` or `_cubin.h` are excluded from license and formatting checks [.pre-commit-config.yaml:30-34, 52-56]().

Sources: [.pre-commit-config.yaml:1-72]()

## Developer Rules and Environment Setup

Developers must follow specific guidelines for code changes, environment variables, and DCO sign-offs as outlined in `AGENTS.md` and `CONTRIBUTING.md`.

### Mandatory Environment Configuration
Before building C++ components or executing test suites, specific environment variables must be exported:
- `TRT_PACKAGE_DIR`: Points to the TensorRT installation or RT-X package root, required for all C++ builds [AGENTS.md:16]()
- `LLM_SDK_DIR`: Required for Python test execution [AGENTS.md:16]()
- `LD_LIBRARY_PATH`: Must be updated to include `$TRT_PACKAGE_DIR/lib` prior to running built binaries [AGENTS.md:17]()

### Contribution and Workflow Mapping
The following diagram connects natural language development directives to their underlying codebase configurations and repository tools.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DCO["DCO Sign-off<br/>git commit -s"]
        FMT["Code Formatting<br/>clang-format & yapf"]
        ENV["Path Configuration<br/>TRT_PACKAGE_DIR & LD_LIBRARY_PATH"]
    end

    subgraph "CodeEntitySpace"
        AGENTS["AGENTS.md<br/>(AGENTS.md:12-17)"]
        CONTRIB["CONTRIBUTING.md<br/>(CONTRIBUTING.md:13-28)"]
        PRECOMMIT[".pre-commit-config.yaml<br/>(.pre-commit-config.yaml:42-56)"]
    end

    DCO -.enforced by.-> AGENTS
    FMT -.enforced by.-> CONTRIB
    FMT -.automated by.-> PRECOMMIT
    ENV -.required by.-> AGENTS
```

**Sources**: [AGENTS.md:11-18](), [CONTRIBUTING.md:13-28](), [.pre-commit-config.yaml:42-56]()

## Setup Verification

1. **Install Pre-commit and Dependencies**:
   ```bash
   pip install pre-commit
   pre-commit install
   ```
   Sources: [CONTRIBUTING.md:36-42]()

2. **Run Pre-commit Across the Repository**:
   To ensure the local environment matches repository standards immediately:
   ```bash
   pre-commit run --all-files
   ```
   Sources: [AGENTS.md:45]()

3. **Verify Submodule Integrity**:
   Confirm that submodules under `3rdParty/` are populated correctly:
   ```bash
   ls 3rdParty/googletest/README.md
   ```
   Sources: [.gitmodules:1-9]()

---

# Page: Coding Standards

# Coding Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)

</details>



## Purpose and Scope

This document defines the coding standards that all contributors to TensorRT-Edge-LLM must follow. These standards ensure code consistency, readability, and maintainability across the C++ runtime libraries and Python export tools. The standards are enforced through automated tooling configured via [.clang-format:1-107]() and [.pre-commit-config.yaml:1-72]().

As a parent page, this section provides a high-level overview. For detailed language-specific guidelines, see:
- For C++ rules, formatting configurations, and memory management, see [C++ Style Guide](#6.2.1).
- For Python conventions, formatting with `black` and `yapf`, see [Python Style Guide](#6.2.2).
- For automated checks, see [Pre-commit Hooks](#6.4.1).

**Sources:** [CODING_GUIDELINES.md:2-7](), [.clang-format:1-107](), [.pre-commit-config.yaml:1-72]()

---

## Standards Architecture

The coding standards system consists of three layers: documentation, configuration files, and automated enforcement. The following diagram illustrates how these components relate:

**Standards Enforcement Pipeline**
```mermaid
graph TB
    subgraph "Standards_Documentation"
        GUIDE["CODING_GUIDELINES.md Source of Truth"]
        CPP_DOC["C++ Standards"]
        PY_DOC["Python Standards"]
        COPY_DOC["Copyright Header"]
    end
    
    subgraph "Configuration_Files"
        CLANG_FMT[".clang-format C++ Formatting Rules"]
        PRECOMMIT[".pre-commit-config.yaml Hook Configuration"]
        LICENSE["LICENSE_HEADER Copyright Template"]
    end
    
    subgraph "Enforcement_Tools"
        CLANG_TOOL["clang-format v20.1.8"]
        YAPF_TOOL["yapf v0.43.0"]
        ISORT_TOOL["isort v6.0.1"]
        LICENSE_TOOL["insert-license v1.5.5"]
        SPELL_TOOL["codespell v2.4.1"]
        AUTOFLAKE_TOOL["autoflake v2.3.1"]
        CMAKE_FMT["cmake-format v0.6.13"]
    end
    
    subgraph "Developer_Workflow"
        DEV_CODE["Write Code"]
        GIT_COMMIT["git commit"]
        HOOKS_RUN["Pre-commit Hooks Execute"]
        FORMAT_CHECK["Formatting Check"]
        CODE_PASS["Commit Success"]
    end
    
    GUIDE --> CPP_DOC
    GUIDE --> PY_DOC
    GUIDE --> COPY_DOC
    
    CPP_DOC -.-> CLANG_FMT
    PY_DOC -.-> PRECOMMIT
    COPY_DOC -.-> LICENSE
    
    CLANG_FMT --> CLANG_TOOL
    PRECOMMIT --> CLANG_TOOL
    PRECOMMIT --> YAPF_TOOL
    PRECOMMIT --> ISORT_TOOL
    PRECOMMIT --> LICENSE_TOOL
    PRECOMMIT --> SPELL_TOOL
    PRECOMMIT --> AUTOFLAKE_TOOL
    PRECOMMIT --> CMAKE_FMT
    
    LICENSE --> LICENSE_TOOL
    
    DEV_CODE --> GIT_COMMIT
    GIT_COMMIT --> HOOKS_RUN
    HOOKS_RUN --> CLANG_TOOL
    HOOKS_RUN --> YAPF_TOOL
    HOOKS_RUN --> ISORT_TOOL
    HOOKS_RUN --> LICENSE_TOOL
    HOOKS_RUN --> SPELL_TOOL
    HOOKS_RUN --> AUTOFLAKE_TOOL
    HOOKS_RUN --> CMAKE_FMT
    CLANG_TOOL --> FORMAT_CHECK
    YAPF_TOOL --> FORMAT_CHECK
    ISORT_TOOL --> FORMAT_CHECK
    LICENSE_TOOL --> FORMAT_CHECK
    SPELL_TOOL --> FORMAT_CHECK
    AUTOFLAKE_TOOL --> FORMAT_CHECK
    CMAKE_FMT --> FORMAT_CHECK
    FORMAT_CHECK -->|pass| CODE_PASS
    FORMAT_CHECK -->|fail| DEV_CODE
```

**Sources:** [CODING_GUIDELINES.md:1-170](), [.pre-commit-config.yaml:8-72]()

---

## C++ Style Guide Overview

The TensorRT-Edge-LLM C++ standards are derived from the Google C++ Style Guide with project-specific modifications. All C++ code must conform to these rules regarding indentation, naming conventions, and pointer management.

For detailed C++ rules, formatting configurations, and memory management rules, see [C++ Style Guide](#6.2.1).

**Sources:** [CODING_GUIDELINES.md:4-170](), [.clang-format:1-107]()

---

## Python Style Guide Overview

Python code must conform to Python 3.8+ standards with project-specific conventions enforced by `yapf`, `isort`, and `autoflake`. Naming follows standard conventions alongside specific global variable prefixes.

For complete Python guidelines including import logic, docstrings, and error handling, see [Python Style Guide](#6.2.2).

**Sources:** [CODING_GUIDELINES.md:340-482]()

---

## Automated Enforcement via Pre-commit Hooks

All standards are automatically enforced when developers commit code. The pre-commit framework configured in [.pre-commit-config.yaml:1-72]() runs multiple quality checks before allowing commits, ensuring that formatting, license headers, and static checks pass cleanly.

**Sources:** [.pre-commit-config.yaml:1-72]()

---

## Copyright and Licensing Requirements

All source files must include the NVIDIA Apache 2.0 copyright header. This requirement is enforced by the `insert-license` pre-commit hook across Python and C++/CUDA files.

**Sources:** [CODING_GUIDELINES.md:483-502](), [.pre-commit-config.yaml:13-40]()

---

# Page: C++ Style Guide

# C++ Style Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)

</details>



## Purpose and Scope

This document specifies the C++ coding standards for the TensorRT-Edge-LLM project. These guidelines ensure consistency across the codebase, improve code readability, and reduce common programming errors. The style is primarily based on the [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html) with project-specific customizations.

For Python coding standards, see [Python Style Guide](#6.2.2). For the automated enforcement of these rules, see [Pre-commit Hooks](#6.4.1).

**Sources**: [CODING_GUIDELINES.md:1-6]()

---

## Formatting Configuration

All C++ code in this project is automatically formatted using `clang-format`. The configuration enforces consistent spacing, indentation, and brace placement across the codebase.

### Clang-Format Rules Overview

The following diagram maps the key formatting rules defined in `.clang-format` to their effect on code structure:

Title: Clang-Format Configuration Logic
```mermaid
graph TD
    subgraph "Indentation Rules"
        IND["IndentWidth: 4<br/>UseTab: Never"]
        ACCESS["AccessModifierOffset: -4"]
        CONT["ContinuationIndentWidth: 4"]
    end
    
    subgraph "Line Length & Breaking"
        COLUMN["ColumnLimit: 120"]
        BREAK_BIN["BreakBeforeBinaryOperators: All"]
        BREAK_TERN["BreakBeforeTernaryOperators: true"]
        MULTILINE["AlwaysBreakBeforeMultilineStrings: true"]
    end
    
    subgraph "Brace Style"
        ALLMAN["BreakBeforeBraces: Custom<br/>Allman-based Style"]
        BRACE_WRAP["BraceWrapping:<br/>AfterCaseLabel: true<br/>AfterClass: true<br/>AfterFunction: true<br/>AfterNamespace: true<br/>AfterControlStatement: Always<br/>BeforeCatch/Else: true"]
    end
    
    subgraph "Alignment & Spacing"
        ALIGN_COMMENT["AlignTrailingComments: true"]
        NO_ALIGN_OP["AlignOperands: false"]
        PTR_ALIGN["PointerAlignment: Left"]
    end
    
    subgraph "C++17 Standards"
        STANDARD["Standard: c++17"]
        CONST["QualifierAlignment: Right<br/>East-const enforcement"]
    end
    
    IND --> CODE_STRUCT["Code Structure"]
    ACCESS --> CODE_STRUCT
    COLUMN --> CODE_STRUCT
    ALLMAN --> CODE_STRUCT
    BRACE_WRAP --> CODE_STRUCT
    PTR_ALIGN --> CODE_STRUCT
    CONST --> CODE_STRUCT
    
    CODE_STRUCT --> FORMATTED["Formatted C++ Files<br/>.cpp/.h/.cu"]
```

**Key Rules**:

| Rule Category | Setting | Description | File:Line |
|--------------|---------|-------------|-----------|
| **Indentation** | 4 spaces, no tabs | [.clang-format:67-101]() |
| **Column Limit** | 120 characters | [.clang-format:48-48]() |
| **Brace Style** | Custom Allman | [.clang-format:25-44]() |
| **Pointer Alignment** | Left (`int* ptr`) | [.clang-format:84-84]() |
| **Const Qualification** | East-const (right) | [.clang-format:105-105]() |
| **C++ Standard** | C++17 | [.clang-format:98-98]() |

**Sources**: [.clang-format:1-107]()

### Allman Brace Style

The project uses a customized Allman indentation style where opening braces are placed on their own line for classes, functions, and control statements. This is controlled by the `BreakBeforeBraces: Custom` and `BraceWrapping` parameters in the configuration [.clang-format:25-44]().

```cpp
// Correct
void function()
{
    if (condition)
    {
        statement();
    }
    else
    {
        otherStatement();
    }
}

// Incorrect - inline braces
void function() {
    if (condition) {
        statement();
    }
}
```

**Sources**: [.clang-format:25-44](), [CODING_GUIDELINES.md:36-40]()

---

## Naming Conventions

The project employs a comprehensive naming scheme that uses prefixes and casing to communicate variable scope and mutability.

### Naming Convention Taxonomy

Title: Naming Convention to Code Entity Mapping
```mermaid
graph TB
    subgraph "Type Names"
        TYPE["CamelCase with uppercase first<br/>Examples: FooBarClass, TensorMemory"]
    end
    
    subgraph "Variable Names"
        LOCAL["localVariableName<br/>lowercase first, camelCase"]
        MEMBER["mMemberVariable<br/>prefix 'm', camelCase"]
        STATIC_LOCAL["sStaticLocal<br/>prefix 's', camelCase"]
        STATIC_GLOBAL["sStaticGlobal<br/>prefix 's', camelCase"]
        NON_STATIC_GLOBAL["gGlobalVariable<br/>prefix 'g', camelCase"]
    end
    
    subgraph "Constants"
        CONST_MAGIC["kCONSTANT_NAME<br/>prefix 'k', UPPER_SNAKE_CASE"]
        CONST_NONMAGIC["localConstName<br/>lowercase, camelCase"]
    end
    
    subgraph "Files"
        FILE["fileName.cpp<br/>camelCase, lowercase first"]
        DIR["directoryName/<br/>camelCase, lowercase first"]
    end
    
    TYPE -.defines.-> MEMBER
    LOCAL -.scope: function.-> CONST_NONMAGIC
    CONST_MAGIC -.scope: global/class/enum.-> TYPE
```

### Naming Rules by Category

| Category | Format | Prefix | Example | Citation |
|----------|--------|--------|---------|----------|
| **Types** (classes, structs, enums) | CamelCase | None | `FooBarClass` | [CODING_GUIDELINES.md:48-49]() |
| **Local variables** | camelCase | None | `localFooBar` | [CODING_GUIDELINES.md:51-52]() |
| **Member variables** | camelCase | `m` | `mNbFooValues` | [CODING_GUIDELINES.md:63-65]() |
| **Global non-static** | camelCase | `g` | `gDontUseGlobalFoos` | [CODING_GUIDELINES.md:54-55]() |
| **Global static/anonymous namespace** | camelCase | `s` | `sMutableStaticGlobal` | [CODING_GUIDELINES.md:57-58]() |
| **Local static** | camelCase | `s` | `sFlag` | [CODING_GUIDELINES.md:60-61]() |
| **Magic number constants** | UPPER_SNAKE_CASE | `k` | `kDIGIT_NUM` | [CODING_GUIDELINES.md:68-71]() |
| **Non-magic constants** (function-scope) | camelCase | None | `pass` | [CODING_GUIDELINES.md:72-75]() |
| **Macros** | UPPER_SNAKE_CASE | None | `FOO_VERSION` | [CODING_GUIDELINES.md:77-79]() |
| **Files and directories** | camelCase | None | `thisIsAFilename.cpp` | [CODING_GUIDELINES.md:44-46]() |

### Special Cases

**Abbreviations**: Hungarian notation is generally discouraged, with the exception of 'apps hungarian' prefixes like `nb` to indicate count (e.g., `mNbLayers`) [CODING_GUIDELINES.md:81-82]().

**Constructor parameter conflicts**: If a constructor's parameter name `foo` conflicts with a public member name `foo`, add a trailing underscore to the parameter:
```cpp
Foo(int foo_) : foo(foo_) {}  // foo_ parameter, foo member
```
[CODING_GUIDELINES.md:83-83]()

**Literal suffixes**: Use uppercase for literal suffixes:
```cpp
uint64_t value = 1234L;  // Correct
uint64_t value = 1234l;  // Incorrect
```
[CODING_GUIDELINES.md:84-84]()

**Sources**: [CODING_GUIDELINES.md:43-84]()

---

## Code Organization

### Namespaces

Closing braces of namespaces must have a comment identifying the namespace being closed:

```cpp
namespace foo
{
    // ... implementation ...
} // namespace foo
```

**Sources**: [CODING_GUIDELINES.md:10-17]()

### Constants

Prefer `const` or `constexpr` variables over `#define` macros. Constants make debugging easier since they are visible to the compiler [CODING_GUIDELINES.md:19-22]().

All literals except `0` (used for signness/existence/emptiness checks), `nullptr`, `true`, and `false` should only be used for variable initialization. Direct usage of magic numbers in logic is discouraged:

```cpp
// Incorrect
if (nbInputs == 2U) { /* ... */ }

// Correct
constexpr size_t kNbInputsWBias = 2U;
if (nbInputs == kNbInputsWBias) { /* ... */ }
```

**Sources**: [CODING_GUIDELINES.md:19-34]()

### Brace Notation

The statement forming the body of `switch`, `while`, `do..while`, or `for` must be a compound statement (brace-delimited), even for single statements [CODING_GUIDELINES.md:36-40]().

Empty loop bodies must have their semicolon on a new line:
```cpp
while (condition())
;  // Semicolon on new line
```

**Sources**: [CODING_GUIDELINES.md:36-40]()

---

## Memory Management and Pointers

### Smart Pointers

Use smart pointers for heap-allocated objects. Use `unique_ptr` for single resource ownership and `shared_ptr` for shared resource ownership. `weak_ptr` should only be used in exceptional cases [CODING_GUIDELINES.md:102-105]().

**Priority**: `unique_ptr` > `shared_ptr` > `weak_ptr`

Do not use smart pointers that have been deprecated in C++11 (e.g., `auto_ptr`).

**Sources**: [CODING_GUIDELINES.md:102-105]()

### Casting

Use the least forceful cast necessary:

| Scenario | Correct Cast | Avoid |
|----------|-------------|-------|
| Pointer to `void*` | Implicit | Any explicit cast |
| `void*` to `T*` | `static_cast` | `reinterpret_cast` |
| Removing `const` | `const_cast` | C-style cast |
| Type punning | `reinterpret_cast` | C-style cast |

**Never**:
- Use C-style casts (except void casts).
- Use functional notation casts (other than explicit constructor calls).
- Use `dynamic_cast`.

**Sources**: [CODING_GUIDELINES.md:167-174]()

---

## Comments and Documentation

### C++ Style Comments

Use C++ style (`//`) comments exclusively. C-style comments (`/* */`) are only allowed for special inline parameter documentation to clarify calls where parameters are not obvious from inspection [CODING_GUIDELINES.md:108-114]().

```cpp
// This is a single-line comment

doSomeOperation(/* checkForErrors = */ false);
```

**Sources**: [CODING_GUIDELINES.md:108-114]()

### Doxygen Documentation

Follow Doxygen rules for documenting new class interfaces and function prototypes. Use `//!` for single-line comments and `//!<` for documenting class members [CODING_GUIDELINES.md:115-127]().

**Example**:
```cpp
//! This is a Doxygen comment for a class
class Foo
{
    int x; //!< This is a Doxygen comment for members
};
```

**Sources**: [CODING_GUIDELINES.md:115-127]()

### Disabling Code

Use `#if` / `#endif` with mnemonic conditions to disable code. Do NOT use comments to hide code. Avoid "dead code" (e.g., `if (false)` blocks) [CODING_GUIDELINES.md:129-161]().

**Sources**: [CODING_GUIDELINES.md:129-161]()

---

## Exceptions

**Exceptions must not be thrown across library boundaries.** [CODING_GUIDELINES.md:163-164]()

This is a critical requirement for maintaining binary compatibility and stable runtime behavior when the SDK is linked against different applications or when multiple shared libraries (`edgellmCore`, `edgellmBuilder`) interact.

**Sources**: [CODING_GUIDELINES.md:163-164]()

---

## Enforcement Pipeline

The C++ style guide is automatically enforced through a multi-stage pipeline using `clang-format` and pre-commit hooks.

Title: Automated Style Enforcement Pipeline
```mermaid
graph TB
    DEV["Developer writes C++ code"]
    
    subgraph "Local Enforcement"
        COMMIT["git commit"]
        PRECOMMIT["pre-commit hook triggers"]
        CLANG_FMT["clang-format<br/>Auto-formats code"]
        QUALIFIER["QualifierAlignment: Right<br/>Enforces East-const"]
    end
    
    DEV --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> CLANG_FMT
    CLANG_FMT --> QUALIFIER
    
    QUALIFIER -->|Pass| COMMIT_SUCCESS["Commit succeeds"]
    QUALIFIER -->|Fail| COMMIT_FAIL["Commit fails<br/>Developer must re-add changes"]
```

### Formatting Tools

The project utilizes `LLVM clang-format` for automated formatting. A maximum of 120 characters per line is enforced [CODING_GUIDELINES.md:92-94]().

Exceptions to formatting rules can be specified using:
```cpp
// clang-format off
...
// clang-format on
```
[CODING_GUIDELINES.md:95-100]()

**Sources**: [.clang-format:1-107](), [CODING_GUIDELINES.md:87-100]()

---

# Page: Python Style Guide

# Python Style Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)

</details>



## Purpose and Scope

This document specifies the Python coding standards for the TensorRT-Edge-LLM project. These guidelines apply to all Python code in the repository, including model export scripts, quantization tools, and utility modules. The standards are enforced through automated pre-commit hooks and manual code review.

For C++ coding standards, see [C++ Style Guide](6.2.1). For information about the overall contribution workflow and quality assurance process, see [Contributing Workflow](6.3) and [Code Quality Tools](6.4).

Sources: `[CODING_GUIDELINES.md:2-6]()`, `[CODING_GUIDELINES.md:340-482]()`

---

## Python Version Requirement

The codebase conforms to **Python 3.8+** standards. All code must be compatible with Python 3.8 and later versions to ensure broad platform support across development and deployment environments.

Sources: `[CODING_GUIDELINES.md:341-342]()`

---

## Formatting Standards

### Indentation

All Python code uses **4 spaces** for indentation. Tabs are strictly prohibited. This is automatically enforced by the `yapf` formatter configured in the pre-commit hooks.

Title: Formatting Enforcement Pipeline
```mermaid
graph LR
    PY_FILE["PythonFile"]
    YAPF["yapfFormatter"]
    INDENT["Indent4Spaces"]
    
    PY_FILE -->|"preCommitHook"| YAPF
    YAPF -->|"enforces"| INDENT
```

**Diagram 1**: Formatting enforcement pipeline showing how `yapf` ensures consistent indentation.

Sources: `[CODING_GUIDELINES.md:344-345]()`, `[.pre-commit-config.yaml:42-45]()`

### Automated Formatting

The project uses `yapf` (Yet Another Python Formatter) version 0.43.0 for automatic code formatting. This tool is integrated as a pre-commit hook and runs automatically on all `.py` files before commits are finalized.

Sources: `[.pre-commit-config.yaml:42-45]()`

---

## Naming Conventions

The following table summarizes naming conventions for different Python identifiers:

| Identifier Type | Convention | Format | Example |
|----------------|-----------|---------|---------|
| Files | snake_case | Lowercase with underscores | `some_file.py` |
| Classes | PascalCase | Capitalized words, no underscores | `class SomeClass` |
| Functions/Methods | snake_case | Lowercase with underscores | `def my_awesome_function():` |
| Local Variables | snake_case | Lowercase with underscores | `my_variable = ...` |
| Numeric-prefix Variables | k prefix + snake_case | Prefix `k` for number-starting names | `k_99th_percentile = ...` |
| Global Variables | UPPER_SNAKE_CASE with G prefix | All caps with `G_` prefix | `G_MY_GLOBAL = ...` |
| Constants | UPPER_SNAKE_CASE | All caps with underscores | `MY_CONSTANT = ...` |

Title: Python Naming Convention Hierarchy
```mermaid
graph TD
    subgraph "FileLevel"
        FILE["someFile.py"]
        CONST["MY_CONSTANT"]
        GLOBAL["G_MY_GLOBAL"]
    end
    
    subgraph "ClassLevel"
        CLASS["SomeClass"]
        METHOD["myMethod"]
        ATTR["instanceVar"]
    end
    
    subgraph "FunctionLevel"
        FUNC["myFunction"]
        LOCAL["myVariable"]
        NUMERIC["k_99th_percentile"]
    end
    
    FILE -.->|"contains"| CONST
    FILE -.->|"contains"| GLOBAL
    FILE -.->|"contains"| CLASS
    CLASS -.->|"contains"| METHOD
    CLASS -.->|"contains"| ATTR
    FILE -.->|"contains"| FUNC
    FUNC -.->|"contains"| LOCAL
    FUNC -.->|"contains"| NUMERIC
```

**Diagram 2**: Naming convention hierarchy showing identifier patterns used throughout Python code in the project.

### Identifier Guidelines

1. **Avoid variable shadowing**: Do not reuse variable names from outer scopes within inner scopes.
2. **Initialize class members**: All externally visible members of a class must be initialized in the `__init__` constructor.

Sources: `[CODING_GUIDELINES.md:369-393]()`

---

## Import Guidelines

### Namespace Preservation

Always maintain the namespace when importing modules. This improves code readability and makes it clear where classes and functions originate.

**Incorrect patterns:**

```python
# Anti-pattern 1: Direct import loses namespace context
from package.subpackage.foo import SomeClass
SomeClass()

# Anti-pattern 2: Over-qualified imports are verbose
import package
package.subpackage.foo.SomeClass()
```

**Correct pattern:**

```python
# Preferred: Import the module, use qualified names
from package.subpackage import foo
foo.SomeClass()
```

This pattern provides the optimal balance between namespace clarity and import brevity.

### Import Organization

The `isort` tool (version 8.0.1) automatically organizes imports according to standard conventions. It is configured as a pre-commit hook and runs on all Python files.

Title: Import Organization Workflow
```mermaid
graph TB
    PY_SRC["PythonSource"]
    ISORT["isortTool"]
    
    subgraph "ImportOrganization"
        STD["StandardLibrary"]
        THIRD["ThirdParty"]
        LOCAL["LocalModules"]
    end
    
    PY_SRC -->|"preCommit"| ISORT
    ISORT -->|"organizesInto"| STD
    ISORT -->|"organizesInto"| THIRD
    ISORT -->|"organizesInto"| LOCAL
```

**Diagram 3**: Import organization workflow showing how `isort` structures import statements.

Sources: `[CODING_GUIDELINES.md:347-367]()`, `[.pre-commit-config.yaml:10-13]()`

---

## Comments and Docstrings

### Docstrings for External Interfaces

For interfaces that may be used outside a file (public APIs, exported functions, public classes), prefer **docstrings** over comments. Use the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) format, which is parseable by Sphinx documentation generators.

### Comments for Internal Logic

Reserve comments for:
- Code logic within function bodies
- Internal helper functions local to a file
- Complex algorithm explanations

### Docstring Syntax

**For Classes and Functions:**

```python
class MyClass:
    """
    Description of the class.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
    """
```

**For Attributes and Variables (inline documentation):**

```python
class MyClass:
    """
    Description of the class.
    """
    def __init__(self):
        self.x = 5
        """int: Description of 'x'"""

y = 2
"""int: Description of 'y'"""
```

Attribute docstrings are rendered under the class docstring in generated documentation.

Sources: `[CODING_GUIDELINES.md:395-417]()`

---

## Error Handling Best Practices

### Specific Exception Handling

Limit `except` blocks to the smallest, most specific set of exceptions possible. Avoid bare `except:` clauses.

**Incorrect:**

```python
try:
    open(path, "r").read()
except:  # Anti-pattern: catches everything including KeyboardInterrupt
    print("Failed to open file")
```

**Correct:**

```python
try:
    open(path, "r").read()
except FileNotFoundError:
    print("Failed to open file")
```

### Duck-Typing with Try-Except

When using try-except for duck-typing (handling multiple variable types), minimize the `try` block body and use `else` for the main logic.

**Incorrect:**

```python
try:
    f.seek(0)
    f.read()  # If this fails, we can't distinguish type vs. read error
except AttributeError:
    ... # Not a file-like object, do something else
```

**Correct:**

```python
try:
    f.seek  # Check attribute existence only, don't call
except AttributeError:
    ... # Not a file-like object, do something else
else:
    f.seek(0)
    f.read()  # Main logic in else block
```

This pattern minimizes the chance of catching unrelated exceptions within the `try` block.

Sources: `[CODING_GUIDELINES.md:437-481]()`

---

## Code Quality Guidelines

### Avoid Unnecessary Reflection

Functionality should be implemented directly when possible, rather than using reflection or metaprogramming.

**Incorrect:**

```python
def make_complex(*args):
    x, y = args
    return dict(**locals())  # Uses reflection via locals()
```

**Correct:**

```python
def make_complex(x, y):
    return {'x': x, 'y': y}  # Explicit, clear, maintainable
```

Sources: `[CODING_GUIDELINES.md:419-435]()`

---

## Automated Enforcement Tools

The project uses multiple automated tools to enforce Python coding standards. These tools are integrated as pre-commit hooks and run automatically before each commit.

Title: Pre-commit Hook Pipeline
```mermaid
graph TB
    COMMIT["gitCommit"]
    
    subgraph "PreCommitPipeline"
        ISORT["isort"]
        LICENSE["insertLicense"]
        YAPF["yapf"]
        CODESPELL["codespell"]
        AUTOFLAKE["autoflake"]
    end
    
    subgraph "Exclusions"
        THIRD["ThirdPartyExcluded"]
        KERNEL["kernelSrcsExcluded"]
        JSON_FILE["jsonExcluded"]
    end
    
    COMMIT -->|"triggers"| ISORT
    ISORT --> LICENSE
    LICENSE --> YAPF
    YAPF --> CODESPELL
    CODESPELL --> AUTOFLAKE
    
    ISORT -.->|"excludes"| THIRD
    LICENSE -.->|"excludes"| KERNEL
    CODESPELL -.->|"excludes"| JSON_FILE
    
    AUTOFLAKE -->|"allPass"| SUCCESS["CommitAllowed"]
    AUTOFLAKE -->|"anyFail"| REJECT["CommitBlocked"]
```

**Diagram 4**: Pre-commit hook execution pipeline for Python files showing the sequence of automated quality checks.

### Tool Configuration Details

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| `isort` | 8.0.1 | Organizes import statements | Runs on all `.py` files `[.pre-commit-config.yaml:10-13]()` |
| `yapf` | v0.43.0 | Formats Python code | Runs on all `.py` files `[.pre-commit-config.yaml:42-45]()` |
| `autoflake` | v2.3.3 | Removes unused imports and variables | `--remove-all-unused-imports`, `--remove-unused-variables`, `--in-place`, `--recursive` `[.pre-commit-config.yaml:68-72]()` |
| `codespell` | v2.4.2 | Checks for common typos | Excludes `.json` files, ignores words: `rouge`, `inout`, `atleast`, `strat`, `nd`, `subtile`, `thrid`, `ans`, `datas`, `thw` `[.pre-commit-config.yaml:61-67]()` |
| `insert-license` | v1.5.6 | Ensures copyright headers | Uses `LICENSE_HEADER` file, `#` comment style for Python `[.pre-commit-config.yaml:18-26]()` |

### Excluded Files

The following files and directories are excluded from Python pre-commit checks:
- `3rdParty/*` - Third-party libraries maintain their own style `[.pre-commit-config.yaml:4]()`
- `kernelSrcs/*` - Kernel-specific code with different requirements `[.pre-commit-config.yaml:6]()`
- `cpp/common/json/jsmn.h` `[.pre-commit-config.yaml:5]()`
- JSON files (excluded from `codespell` only) `[.pre-commit-config.yaml:67]()`

Sources: `[.pre-commit-config.yaml:1-72]()`

---

## Copyright Headers

All Python source files must include the NVIDIA copyright header. The `insert-license` pre-commit hook automatically adds or verifies this header.

**Required header format:**

```python
#
# Copyright (c) 2025, NVIDIA CORPORATION. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
```

The header is automatically inserted by the pre-commit hook if missing and detected within the top 20 lines if present.

Sources: `[CODING_GUIDELINES.md:483-502]()`, `[.pre-commit-config.yaml:18-26]()`

---

## Integration with Development Workflow

These Python style guidelines are enforced at multiple stages:

1. **Local Development**: Pre-commit hooks run automatically on `git commit` `[.pre-commit-config.yaml:9-72]()`
2. **Pull Request Submission**: CI/CD checks verify compliance.
3. **Code Review**: Reviewers verify adherence to guidelines not caught by automation.

For detailed information on setting up pre-commit hooks, see [Pre-commit Hooks](6.4.1). For the complete contribution workflow, see [Contributing Workflow](6.3).

Sources: `[CODING_GUIDELINES.md:340-482]()`, `[.pre-commit-config.yaml:1-72]()`

---

# Page: Contributing Workflow

# ContributingWorkflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a high-level overview of the contribution workflow for TensorRT-Edge-LLM, covering the end-to-end process from issue creation to code review and merging. As a parent page, it outlines the general sequence of steps and directs detailed inquiries to its child pages: [Creating Issues and Feature Requests](#6.3.1) and [Pull Request Process](#6.3.2).

For details on setting up a development environment, see [Setting Up Development Environment](#6.1). For formatting rules and guidelines, see [Coding Standards](#6.2). For automated checks, see [Code Quality Tools](#6.4).

## Workflow Overview

The contribution lifecycle is structured around clear gating mechanisms enforced by maintainers, automated pre-commit checks, and continuous integration (CI) pipelines. Code ownership and review routing are defined across core system directories `cpp/`, `tensorrt_edgellm/`, and configuration files governed by [/.github/CODEOWNERS:1-18]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        IssueDesc[""User Requirement / Bug Description""]
        PRDesc[""PR Background & Motivation""]
    end

    subgraph "Code Entity Space"
        IssueTemplate[""`.github/ISSUE_TEMPLATE/`""]
        CodeFiles[""`cpp/` & `tensorrt_edgellm/`""]
        PreCommit[""`.pre-commit-config.yaml`""]
        CodeOwners[""`.github/CODEOWNERS`""]
    end

    IssueDesc --> IssueTemplate
    IssueTemplate -->|"Engineer Approval"| CodeFiles
    CodeFiles --> PreCommit
    PreCommit --> PRDesc
    PRDesc --> CodeOwners
```
**Sources:** [.github/CODEOWNERS:1-18](), [CONTRIBUTING.md:1-7]()

## Mandatory Prerequisites

All contributions must clear three foundational prerequisites before review and merging can occur:

| Requirement | Description | Enforcing Mechanism | Reference |
|------------|-------------|---------------------|-----------|
| **GitHub Issue** | All enhancements, bugfixes, and changes must originate from an issue | Manual Review | [CONTRIBUTING.md:4-7]() |
| **Issue Approval** | Issues must be evaluated and approved by TensorRT-Edge-LLM engineers | Manual Review | [CONTRIBUTING.md:7]() |
| **DCO Sign-off** | Commits must include Developer Certificate of Origin sign-off (`-s`) | Automated Check | [CONTRIBUTING.md:133-174]() |

**Sources:** [CONTRIBUTING.md:4-7](), [CONTRIBUTING.md:133-174]()

## Step-by-Step Contribution Guide

### Step 1: Issue Creation and Approval
Every change begins with an issue. Developers use structured templates to report bugs or request features. For detailed instructions on selecting the correct template and filling out required fields, see [Creating Issues and Feature Requests](#6.3.1).

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq[""Bug Report / Feature Request""]
    end
    subgraph "Code Entity Space"
        TemplateDir[""`.github/ISSUE_TEMPLATE/`""]
        CodeReview[""Maintainer Review Gate""]
    end
    UserReq --> TemplateDir
    TemplateDir --> CodeReview
```
**Sources:** [CONTRIBUTING.md:4-7]()

### Step 2: Forking, Cloning, and Branching
Once an issue is approved, developers fork the repository, clone it locally, and set up a dedicated feature branch off `main` [CONTRIBUTING.md:82-91]().

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_FORK.git TensorRT-Edge-LLM
cd TensorRT-Edge-LLM
git checkout main
git checkout -b feature-branch
```
**Sources:** [CONTRIBUTING.md:82-91]()

### Step 3: Coding and Formatting
When implementing changes in `cpp/` or `tensorrt_edgellm/`, developers must adhere to the project's formatting rules:
- C++ changes are styled using `.clang-format` [CONTRIBUTING.md:13-20]().
- Python changes are formatted using `black` [CONTRIBUTING.md:22-28]().
- PRs should remain concise and address a single concern where possible [CONTRIBUTING.md:30-33]().

**Sources:** [CONTRIBUTING.md:9-33]()

### Step 4: Pre-Commit Validation and Committing
The project uses `pre-commit` hooks to validate formatting, linting, and basic correctness upon every commit [CONTRIBUTING.md:36-72](). All commits must include the Developer Certificate of Origin sign-off via `git commit -s` [CONTRIBUTING.md:133-146]().

```bash
pip install pre-commit
pre-commit install
git commit -s -m "feat: Add support for new model"
```
**Sources:** [CONTRIBUTING.md:36-75](), [CONTRIBUTING.md:133-146]()

### Step 5: Pull Request Submission
Push the branch to the remote fork and open a Pull Request targeting `main` [CONTRIBUTING.md:86-93](). For deep-dive guidance on PR submission guidelines, code ownership routing, review procedures, and merge criteria, see [Pull Request Process](#6.3.2).

**Sources:** [CONTRIBUTING.md:86-93](), [CONTRIBUTING.md:100-131]()

---

# Page: Creating Issues and Feature Requests

# Creating Issues and Feature Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md](.github/ISSUE_TEMPLATE/1_bug_report_runtime.md)
- [.github/ISSUE_TEMPLATE/2_bug_report_export.md](.github/ISSUE_TEMPLATE/2_bug_report_export.md)
- [.github/ISSUE_TEMPLATE/3_feature_request.md](.github/ISSUE_TEMPLATE/3_feature_request.md)

</details>



## Purpose and Scope

This page documents the structured process of creating issues and feature requests in the TensorRT-Edge-LLM project. The repository uses specialized GitHub issue templates to ensure that bug reports and feature requests capture precise technical metadata, environment parameters, and minimal reproduction steps required for maintainers to diagnose, triage, and resolve problems effectively.

TensorRT-Edge-LLM provides three distinct issue templates tailored to specific runtime and build environments. For details on how issues transition into code changes, see [Pull Request Process]().

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:1-147](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:1-139](), [.github/ISSUE_TEMPLATE/3_feature_request.md:1-18]()

---

## Issue Template Overview

The repository provides three specialized issue templates mapped to different functional layers and execution hosts:

```mermaid
graph TB
    subgraph "Issue_Types"
        RUNTIME["Bug Report: C++ Runtime<br/>Label: bug, runtime"]
        EXPORT["Bug Report: Python Export Pipeline<br/>Label: bug, export"]
        FEATURE["Feature Request<br/>Label: feature request"]
    end
    
    subgraph "Target_Codebase_Entities"
        CPP_LIBS["edgellmCore / edgellmBuilder / edgellmKernels"]
        PLUGIN["AttentionPlugin / NvInfer_edgellm_plugin"]
        EXECUTABLES["llm_build / llm_inference"]
        PYTHON_TOOLS["tensorrt-edgellm-quantize-llm / tensorrt-edgellm-export-llm"]
    end
    
    subgraph "Execution_Environments"
        EDGE["Edge Hardware<br/>Jetson Thor / DRIVE Thor<br/>aarch64 + GPU"]
        HOST["x86-64 Host<br/>PyTorch / ModelOpt / ONNX"]
    end
    
    RUNTIME --> CPP_LIBS
    RUNTIME --> PLUGIN
    RUNTIME --> EXECUTABLES
    RUNTIME --> EDGE
    
    EXPORT --> PYTHON_TOOLS
    EXPORT --> HOST
    
    FEATURE --> CPP_LIBS
    FEATURE --> PYTHON_TOOLS
```

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:2-7](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:2-7](), [.github/ISSUE_TEMPLATE/3_feature_request.md:2-7]()

---

## Bug Report: C++ Runtime

The C++ Runtime template (`.github/ISSUE_TEMPLATE/1_bug_report_runtime.md`) addresses issues occurring during engine building (`llm_build`) and inference execution (`llm_inference`) on target edge platforms.

### Required Fields and Data Flow

| Template Section | Target Information | Purpose |
|------------------|-------------------|---------|
| **Describe the bug** | Impact level, error description, stack traces | Triage and severity assignment |
| **Steps/Code to reproduce** | Minimal shell commands or code snippets | Local replication |
| **Build configuration** | Exact `cmake` invocation flags | Identifies compilation settings |
| **Runtime command** | Invocation of `llm_build` or `llm_inference` | Reproduces execution behavior |
| **Expected behavior** | Target outcome vs actual outcome | Defines defect boundaries |
| **System information** | Platform, JetPack/DRIVE OS release, compute capability | Environment scoping |

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:9-48]()

### Automated System Information Collection Script

The runtime template embeds a diagnostic Python snippet that inspects the host environment using subprocess queries:

```mermaid
graph TD
    subgraph "Runtime_Diagnostic_Script"
        SCRIPT["System Info Collector<br/>.github/ISSUE_TEMPLATE/1_bug_report_runtime.md"]
    end
    
    subgraph "Inspection_Functions"
        CUDA_FN["get_cuda_version()<br/>nvcc --version"]
        TRT_FN["get_tensorrt_version()<br/>dpkg -l | grep tensorrt"]
        GCC_FN["get_gcc_version()<br/>gcc --version"]
        GPU_FN["get_gpu_compute_capability()<br/>nvidia-smi"]
        MEM_FN["get_total_memory()<br/>free -h"]
    end
    
    SCRIPT --> CUDA_FN
    SCRIPT --> TRT_FN
    SCRIPT --> GCC_FN
    SCRIPT --> GPU_FN
    SCRIPT --> MEM_FN
```

- `get_cuda_version()`: Executes `nvcc --version` and extracts release strings via regex `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:59-66]()`.
- `get_tensorrt_version()`: Queries package lists via `dpkg -l | grep tensorrt` `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:69-76]()`.
- `get_gcc_version()`: Invokes `gcc --version` `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:79-86]()`.
- `get_gpu_compute_capability()`: Queries `nvidia-smi --query-gpu=compute_cap` to determine SM architectures (e.g., SM110 for Jetson Thor) `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:89-101]()`.

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:50-147]()

---

## Bug Report: Python Export Pipeline

The Python Export Pipeline template (`.github/ISSUE_TEMPLATE/2_bug_report_export.md`) handles issues related to model quantization (`tensorrt-edgellm-quantize-llm`) and ONNX translation (`tensorrt-edgellm-export-llm`) running on x86-64 host machines with discrete GPUs.

### Export Environment Collection Architecture

```mermaid
graph TD
    subgraph "Export_Template_Script"
        EXP_SCRIPT["System Info Collector<br/>.github/ISSUE_TEMPLATE/2_bug_report_export.md"]
    end
    
    subgraph "Host_Inspection"
        GPU_INFO["get_nvidia_gpu_info()<br/>nvidia-smi query"]
        PKG_VER["get_package_version()<br/>torch, transformers, modelopt, onnx"]
        TRT_EDGE_VER["get_tensorrt_edgellm_version()<br/>tensorrt_edgellm.__version__"]
        OS_REL["cat /etc/os-release"]
    end
    
    EXP_SCRIPT --> GPU_INFO
    EXP_SCRIPT --> PKG_VER
    EXP_SCRIPT --> TRT_EDGE_VER
    EXP_SCRIPT --> OS_REL
```

- `get_nvidia_gpu_info()`: Queries `nvidia-smi` for GPU names, total VRAM, and device counts `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:55-72]()`.
- `get_package_version(package)`: Dynamically inspects Python module version attributes `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:85-89]()`.
- `get_tensorrt_edgellm_version()`: Imports `tensorrt_edgellm` to record version metadata `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:92-97]()`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:46-139]()

---

## Feature Requests

The feature request template (`.github/ISSUE_TEMPLATE/3_feature_request.md`) captures structured specifications for architectural extensions, custom kernels, new model families, or quantization schemes.

### Feature Structuring and Fields

```mermaid
graph LR
    subgraph "Feature_Request"
        DESC["Detailed Description<br/>Target capability & workflow"]
        TIME["Timeline & Priority<br/>Blocker / Should have / Nice to have"]
        ALTS["Alternatives Considered<br/>Workarounds or existing APIs"]
        TARGET["Target Hardware / Use Case<br/>Edge platform / modal constraints"]
    end
    
    DESC --> TIME
    TIME --> ALTS
    ALTS --> TARGET
```

Sources: [.github/ISSUE_TEMPLATE/3_feature_request.md:1-18]()

---

## Best Practices for Issue Creation

1. **Minimal Reproductions**: Isolate failures using minimal model configurations (e.g., small models such as Qwen3-0.6B) and provide exact CLI arguments (`tensorrt-edgellm-quantize-llm --model_dir Qwen/Qwen3-0.6B --quantization fp8`) `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23]()`.
2. **Complete Logs**: Include full stack traces and error messages rather than truncated outputs `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:10]()`, `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:10]()`.
3. **Automatic Label Routing**: Issues opened via the templates automatically receive the appropriate GitHub labels for triage:
   - C++ Runtime bugs: `bug`, `runtime` `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:5]()`
   - Python Export bugs: `bug`, `export` `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:5]()`
   - Feature requests: `feature request` `[.github/ISSUE_TEMPLATE/3_feature_request.md:5]()`

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:5-14](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:5-24](), [.github/ISSUE_TEMPLATE/3_feature_request.md:5-18]()

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/copy-pr-bot.yaml](.github/copy-pr-bot.yaml)

</details>



This document provides detailed guidelines for submitting, reviewing, and merging Pull Requests (PRs) in the TensorRT-Edge-LLM project. It covers PR naming conventions, the structured PR template, review workflows, automated bot synchronization via `.github/copy-pr-bot.yaml`, code ownership routing, and mandatory requirements including Developer Certificate of Origin (DCO) sign-off and CI validation.

For information about setting up your development environment and installing pre-commit hooks, see [Setting Up Development Environment](#6.1). For details about the automated checks that run on commits, see [Pre-commit Hooks](#6.4.1).

## PR Submission Workflow

The Pull Request process follows a structured workflow from initial fork to final merge. All code contributions must go through this process.

### Developer Workflow Stages

```mermaid
graph TB
    FORK["Fork Repository<br/>github.com/nvidia/TensorRT-Edge-LLM"]
    CLONE["Clone Fork<br/>git clone"]
    BRANCH["Create Feature Branch<br/>git checkout -b feature-branch"]
    COMMIT["Commit Changes<br/>git commit -s"]
    PUSH["Push to Fork<br/>git push -u origin"]
    CREATE_PR["Create Pull Request<br/>Target: main branch"]
    REVIEW_START["PR Created<br/>Label: 'Pending Review'"]
    ASSIGN["Reviewer Assigned<br/>TensorRT-Edge-LLM engineer"]
    CI_CHECK["CI/CD Validation<br/>Build + Test"]
    REVIEW["Code Review<br/>By maintainer"]
    CHANGES["Changes Requested?"]
    CHANGES_LABEL["Label: 'Changes Requested'"]
    FIX["Fix Issues<br/>Push updates"]
    APPROVE["Review Approved"]
    CI_PASS["CI Passes"]
    MERGE["Merge to main<br/>Squash + Rebase"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> PUSH
    PUSH --> CREATE_PR
    CREATE_PR --> REVIEW_START
    REVIEW_START --> ASSIGN
    ASSIGN --> CI_CHECK
    CI_CHECK --> REVIEW
    REVIEW --> CHANGES
    CHANGES -->|Yes| CHANGES_LABEL
    CHANGES_LABEL --> FIX
    FIX --> CI_CHECK
    CHANGES -->|No| APPROVE
    APPROVE --> CI_PASS
    CI_PASS --> MERGE
```

Sources: [.github/CODEOWNERS:1-18]()

The workflow begins with developers forking the upstream repository. All changes are made on feature branches in the personal fork, then pushed to the fork's remote. Once ready, a PR is opened targeting the `main` branch of the upstream repository.

## Fork and Branch Setup

Developers must work from a personal fork of the TensorRT-Edge-LLM repository:

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/YOUR_FORK.git TensorRT-Edge-LLM
cd TensorRT-Edge-LLM

# Create a feature branch
git checkout -b feature/my-new-feature

# Make changes, then push to your fork
git push -u origin feature/my-new-feature
```

Sources: [.github/CODEOWNERS:1-18]()

## PR Naming Conventions

Pull Request titles must follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification. This standardized format enables automated changelog generation and clear communication of change types.

### PR Title Format

| Type | Usage | Example |
|------|-------|---------|
| `feat:` | New features | `feat: Add support for starcoder-v2 FP8 base + FP16/BF16 LoRA` |
| `fix:` | Bug fixes | `fix https://github.com/NVIDIA/TensorRT-Edge-LLM/issues/700: a Memory leak issue in C++ runtime` |
| `chore:` | Maintenance tasks | `chore: Remove version from plugins .so` |
| `BREAKING CHANGE:` | API breaking changes | `BREAKING CHANGE: Set default max batch size to 2048` |
| `None:` | Minor changes | `None: Stringized enums for better error msgs` |

Sources: [.github/CODEOWNERS:1-18]()

## PR Template Structure

All Pull Requests must use the provided template structure in [.github/PULL_REQUEST_TEMPLATE.md]() to ensure comprehensive documentation of changes.

### Code Entity Association

```mermaid
graph LR
    subgraph "PR Submission Entities"
        TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
        OWNERS[".github/CODEOWNERS"]
        BOT_CFG[".github/copy-pr-bot.yaml"]
    end

    subgraph "Checklist Actions"
        HOOKS["pre-commit run --all-files"]
        UNIT["tests/ & unittests/"]
        DOCS_GEN["docs/"]
    end

    TEMPLATE -- "Mandatory Checklist" --> HOOKS
    TEMPLATE -- "Test Requirement" --> UNIT
    TEMPLATE -- "Documentation Requirement" --> DOCS_GEN
    OWNERS -- "Determines Reviewer" --> REVIEWER["@NVIDIA/tensorrt-edgellm-dev"]
    BOT_CFG -- "Configures Bot Sync" --> BOT_EXEC["copy-pr-bot"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-38](), [.github/CODEOWNERS:1-18](), [.github/copy-pr-bot.yaml:1-18]()

### Required PR Template Sections

#### 1. What does this PR do?

Specify the **Type of change** (Bug fix, new feature, new example, new tests, documentation) and provide a high-level **Overview** of the changes [.github/PULL_REQUEST_TEMPLATE.md:1-5]().

#### 2. Usage

Include a code snippet demonstrating how to use the new feature or changed functionality using the designated code block format [.github/PULL_REQUEST_TEMPLATE.md:7-12]().

#### 3. Pull Request Checklist

Before marking the PR as "Ready for review", verify all checklist items:

| Item | Requirement | File/Line |
|------|-------------|-----------|
| **Pre-commit Checks** | Run `pre-commit run --all-files` and fix issues | [.github/PULL_REQUEST_TEMPLATE.md:19-23]() |
| **Tests** | Added or updated; all passing | [.github/PULL_REQUEST_TEMPLATE.md:25-28]() |
| **Documentation** | Updated necessary documentation | [.github/PULL_REQUEST_TEMPLATE.md:31-32]() |
| **Compatibility** | Verify backward compatibility | [.github/PULL_REQUEST_TEMPLATE.md:34-35]() |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14-35]()

## Code Ownership and Review Assignment

The project uses [.github/CODEOWNERS]() to automatically assign reviewers based on modified paths. The `@NVIDIA/tensorrt-edgellm-dev` team owns all primary scopes.

| Component | Path | Owner |
|-----------|------|-------|
| C++ Core | `cpp/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:1-2]() |
| Python SDK | `tensorrt_edgellm/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:4-5]() |
| Build System | `CMakeLists.txt`, `cmake/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:7-9]() |
| Documentation | `docs/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:11-12]() |
| Examples & CI | `examples/`, `.github/` | `@NVIDIA/tensorrt-edgellm-dev` [.github/CODEOWNERS:14-18]() |

Sources: [.github/CODEOWNERS:1-18]()

## Copy PR Bot Automation

The repository utilizes an automated synchronization bot configured via [.github/copy-pr-bot.yaml]() to mirror and synchronize pull requests across internal and external mirrors.

```yaml
enabled: true
auto_sync_draft: false
auto_sync_ready: true
```

### Bot Configuration Parameters
- `enabled`: Activates or deactivates the synchronization service [.github/copy-pr-bot.yaml:16]()
- `auto_sync_draft`: Controls whether draft pull requests are automatically mirrored or synchronized [.github/copy-pr-bot.yaml:17]()
- `auto_sync_ready`: Automatically synchronizes pull requests as soon as they transition to ready status [.github/copy-pr-bot.yaml:18]()

Sources: [.github/copy-pr-bot.yaml:1-18]()

## Developer Certificate of Origin (DCO)

All contributions must be signed-off to certify acceptance of the Developer Certificate of Origin (DCO).

### Signing Commits

Use the `--signoff` or `-s` flag when committing:

```bash
git commit -s -m "Add cool feature."
```

This appends the required sign-off line:
```
Signed-off-by: Your Name <your@email.com>
```

Sources: [.github/CODEOWNERS:1-18]()

## Review Process

The review process involves structured stages, automated CI checks, and status labelling.

```mermaid
stateDiagram-v2
    [*] --> PR_Created: "PR opened"
    PR_Created --> Pending_Review: "Reviewer assigned via CODEOWNERS"
    Pending_Review --> CI_Running: "Trigger CI/CD pipeline"
    CI_Running --> CI_Failed: "Build or test failure"
    CI_Running --> Code_Review: "CI passes successfully"
    CI_Failed --> Changes_Requested: "Notify requester"
    Code_Review --> Changes_Requested: "Issues found"
    Code_Review --> Approved: "No issues found"
    Changes_Requested --> PR_Updated: "Push fixes"
    PR_Updated --> CI_Running: "Re-run CI validation"
    Approved --> Merged: "Merge to main"
    Merged --> [*]
```

Sources: [.github/CODEOWNERS:1-18]()

### Review Stages

1. **PR Creation and Assignment**: Assigned via [.github/CODEOWNERS]() and labeled **"Pending Review"**.
2. **Changes Requested**: Labeled **"Changes Requested"** if reviewer identifies issues requiring fixes.
3. **CI Validation**: Executed automatically on every push; all tests and checks must pass prior to merge.

Sources: [.github/CODEOWNERS:1-18](), [.github/PULL_REQUEST_TEMPLATE.md:1-38]()

## Summary

The Pull Request process guarantees code quality and stability through structured templates [.github/PULL_REQUEST_TEMPLATE.md:1-38](), automated code ownership routing [.github/CODEOWNERS:1-18](), synchronization management [.github/copy-pr-bot.yaml:1-18](), pre-commit hooks, and CI validation.

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



## Purpose and Scope

This page documents the automated code quality tools used in TensorRT-Edge-LLM to maintain consistent formatting, enforce license compliance, and catch common errors before code review. These tools run automatically via pre-commit hooks during local development and as part of CI/CD pipelines.

For detailed configuration parameters, hook executions, and rule explanations, see [Pre-commit Hooks](#6.4.1). For broader contribution guidelines including PR submission and review processes, see [Contributing Workflow](#6.3).

Sources: [.pre-commit-config.yaml:1-72]()

---

## Quality Assurance Tool Ecosystem

The project employs a multi-layered quality assurance strategy combining formatters, linters, and validators orchestrated by the `pre-commit` framework (`.pre-commit-config.yaml`). These tools target specific languages and build artifacts across the codebase.

### Tool Categories and Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        CPP_FMT[""C++ Formatter""]
        PY_FMT[""Python Formatter""]
        VAL[""Validators and Linters""]
    end

    subgraph "Code Entity Space"
        CLANG["clang-format<br/>.pre-commit-config.yaml:47"]
        YAPF["yapf<br/>.pre-commit-config.yaml:42"]
        ISORT["isort<br/>.pre-commit-config.yaml:10"]
        AUTOFLAKE["autoflake<br/>.pre-commit-config.yaml:69"]
        LICENSE["insert-license<br/>.pre-commit-config.yaml:14"]
        CODESPELL["codespell<br/>.pre-commit-config.yaml:62"]
        CMAKEFMT["cmake-format<br/>.pre-commit-config.yaml:58"]
    end

    CPP_FMT --> CLANG
    PY_FMT --> YAPF
    PY_FMT --> ISORT
    PY_FMT --> AUTOFLAKE
    VAL --> LICENSE
    VAL --> CODESPELL
    VAL --> CMAKEFMT
```

Sources: [.pre-commit-config.yaml:9-72]()

```mermaid
graph TB
    subgraph "Orchestration"
        PRECOMMIT["pre-commit framework<br/>.pre-commit-config.yaml"]
    end
    
    subgraph "Execution Target"
        GIT_COMMIT["git commit"]
    end
    
    PRECOMMIT -->|"triggers checks"| GIT_COMMIT
    
    style PRECOMMIT fill:#f9f9f9
    style GIT_COMMIT fill:#f9f9f9
```

Sources: [.pre-commit-config.yaml:1-72]()

---

## C++ and Python Formatting Overview

### C++ Code Formatting

The project enforces consistent C++ formatting across source files using `clang-format` [.pre-commit-config.yaml:47-51](). Exclusions apply to generated cubin artifacts and third-party dependencies [.pre-commit-config.yaml:52-57](). For detailed rule definitions, column limits, and brace styles, see [Pre-commit Hooks](#6.4.1).

Sources: [.pre-commit-config.yaml:47-57]()

### Python Code Formatting and Cleanup

Python source files are formatted and cleaned up using a combination of `yapf`, `isort`, and `autoflake` [.pre-commit-config.yaml:10-13,42-45,69-73](). These tools handle import sorting, layout formatting, and unused code removal. For comprehensive details on Python linting workflows, see [Pre-commit Hooks](#6.4.1).

Sources: [.pre-commit-config.yaml:10-13, 42-45, 69-73]()

---

## License Compliance, Spelling, and Build System Validation

### License Headers and Spelling

Automated checks ensure that code files contain appropriate copyright and license headers via `insert-license` [.pre-commit-config.yaml:14-41](). Additionally, `codespell` catches typographical errors across documentation and code while respecting custom domain-specific ignore lists [.pre-commit-config.yaml:61-68](). For complete configuration details, see [Pre-commit Hooks](#6.4.1).

Sources: [.pre-commit-config.yaml:14-41, 61-68]()

### Build System Formatting

CMake build scripts are maintained via `cmake-format` [.pre-commit-config.yaml:57-61]() to keep `CMakeLists.txt` and `.cmake` files uniformly styled.

Sources: [.pre-commit-config.yaml:57-61]()

---

## Global Exclusions and Tool Versions

### Global Exclusions

To prevent quality tools from overwriting external or generated sources, global exclusion patterns are configured at the repository root [.pre-commit-config.yaml:1-7](). These cover third-party libraries, JSON parsers, and CuTe DSL kernel generation paths [.pre-commit-config.yaml:1-7]().

Sources: [.pre-commit-config.yaml:1-7]()

### Pinned Tool Versions

The quality tool versions are strictly pinned in the pre-commit configuration to ensure deterministic execution across developer environments and CI pipelines [.pre-commit-config.yaml:9-72]().

| Tool | Version / Revision | Citation |
|------|--------------------|----------|
| `isort` | `8.0.1` | [.pre-commit-config.yaml:11]() |
| `insert-license` | `v1.5.6` | [.pre-commit-config.yaml:15]() |
| `yapf` | `v0.43.0` | [.pre-commit-config.yaml:43]() |
| `clang-format` | `v22.1.8` | [.pre-commit-config.yaml:47]() |
| `cmake-format` | `v0.6.13` | [.pre-commit-config.yaml:58]() |
| `codespell` | `v2.4.2` | [.pre-commit-config.yaml:62]() |
| `autoflake` | `v2.3.3` | [.pre-commit-config.yaml:70]() |

Sources: [.pre-commit-config.yaml:9-72]()

---

# Page: Pre-commit Hooks

# Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE_HEADER](LICENSE_HEADER)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the pre-commit hook system used in TensorRT-Edge-LLM to enforce code quality standards before commits reach the repository. Pre-commit hooks automatically format code, verify license headers, check spelling, and remove unused imports across Python, C++, CUDA, and CMake files.

The system is configured via `.pre-commit-config.yaml` and leverages standard tools like `clang-format` for C++ and `yapf` for Python to maintain a consistent style across the codebase.

---

## Pre-commit System Architecture

The pre-commit framework executes a series of automated checks when developers run `git commit`. Each hook operates on specific file types and performs targeted quality checks, failing the commit if issues are detected and automatically fixing many problems.

### Hook Execution Flow

```mermaid
graph LR
    DEV["Developer runs<br/>git commit"]
    PRECOMMIT["pre-commit framework<br/>reads .pre-commit-config.yaml"]
    
    subgraph "Hook Execution Sequence"
        ISORT["isort<br/>Python import sorting"]
        CRLF["remove-crlf<br/>Line ending normalization"]
        LICENSE_PY["insert-license<br/>Python files"]
        LICENSE_CPP["insert-license<br/>C++/CUDA files"]
        YAPF["yapf<br/>Python formatting"]
        CLANG["clang-format<br/>C++/CUDA formatting"]
        CMAKE["cmake-format<br/>CMake formatting"]
        SPELL["codespell<br/>Spell checking"]
        AUTOFLAKE["autoflake<br/>Remove unused imports"]
    end
    
    PASS["Commit succeeds"]
    FAIL["Commit blocked<br/>Fix issues and retry"]
    
    DEV --> PRECOMMIT
    PRECOMMIT --> ISORT
    ISORT --> CRLF
    CRLF --> LICENSE_PY
    LICENSE_PY --> LICENSE_CPP
    LICENSE_CPP --> YAPF
    YAPF --> CLANG
    CLANG --> CMAKE
    CMAKE --> SPELL
    SPELL --> AUTOFLAKE
    
    AUTOFLAKE -->|All pass| PASS
    AUTOFLAKE -->|Any fail| FAIL
```

Sources: [.pre-commit-config.yaml:9-72]()

---

## Configuration File Structure

The pre-commit hooks are defined in `.pre-commit-config.yaml` at the repository root. The configuration uses a repository-based architecture where each hook sources from an upstream Git repository at a pinned revision.

### Global Exclusions

The configuration excludes specific directories and files from all hook processing to prevent modification of third-party or generated code:

| Pattern | Description |
|---------|-------------|
| `3rdParty/.*` | Third-party libraries managed externally [.pre-commit-config.yaml:4]() |
| `cpp/common/json/jsmn.h` | External JSON parser header [.pre-commit-config.yaml:5]() |
| `kernelSrcs/.*` | CuTe DSL and generated kernel source files [.pre-commit-config.yaml:6]() |

Sources: [.pre-commit-config.yaml:1-7]()

### Hook Repository Structure

```mermaid
graph TB
    CONFIG[".pre-commit-config.yaml"]
    
    subgraph "Hook Repositories"
        PYCQA["https://github.com/pycqa/isort<br/>rev: 8.0.1"]
        LUCAS["https://github.com/Lucas-C/pre-commit-hooks.git<br/>rev: v1.5.6"]
        YAPF_REPO["https://github.com/google/yapf<br/>rev: v0.43.0"]
        CLANG_REPO["https://github.com/pre-commit/mirrors-clang-format<br/>rev: v22.1.8"]
        CMAKE_REPO["https://github.com/cheshirekow/cmake-format-precommit<br/>rev: v0.6.13"]
        SPELL_REPO["https://github.com/codespell-project/codespell<br/>rev: v2.4.2"]
        AUTOFLAKE_REPO["https://github.com/PyCQA/autoflake<br/>rev: v2.3.3"]
    end
    
    subgraph "Hook Instances"
        ISORT_HOOK["isort"]
        CRLF_HOOK["remove-crlf"]
        LICENSE_HOOK["insert-license x2"]
        YAPF_HOOK["yapf"]
        CLANG_HOOK["clang-format"]
        CMAKE_HOOK["cmake-format"]
        SPELL_HOOK["codespell"]
        AUTOFLAKE_HOOK["autoflake"]
    end
    
    CONFIG --> PYCQA
    CONFIG --> LUCAS
    CONFIG --> YAPF_REPO
    CONFIG --> CLANG_REPO
    CONFIG --> CMAKE_REPO
    CONFIG --> SPELL_REPO
    CONFIG --> AUTOFLAKE_REPO
    
    PYCQA --> ISORT_HOOK
    LUCAS --> CRLF_HOOK
    LUCAS --> LICENSE_HOOK
    YAPF_REPO --> YAPF_HOOK
    CLANG_REPO --> CLANG_HOOK
    CMAKE_REPO --> CMAKE_HOOK
    SPELL_REPO --> SPELL_HOOK
    AUTOFLAKE_REPO --> AUTOFLAKE_HOOK
```

Sources: [.pre-commit-config.yaml:9-72]()

---

## Hook Descriptions

### isort: Python Import Sorting

The `isort` hook automatically organizes Python import statements according to PEP 8 conventions, grouping standard library, third-party, and local imports.

**Configuration**:
- Repository: `https://github.com/pycqa/isort` [.pre-commit-config.yaml:10]()
- Revision: `8.0.1` [.pre-commit-config.yaml:11]()

Sources: [.pre-commit-config.yaml:10-13]()

---

### remove-crlf: Line Ending Normalization

Ensures consistent Unix-style line endings (LF) across the codebase by removing Windows-style carriage returns (CRLF).

**Configuration**:
- Repository: `https://github.com/Lucas-C/pre-commit-hooks.git` [.pre-commit-config.yaml:14]()
- Revision: `v1.5.6` [.pre-commit-config.yaml:15]()

Sources: [.pre-commit-config.yaml:14-17]()

---

### insert-license: License Header Enforcement

The `insert-license` hook is configured twice to handle different file types with appropriate comment styles. It reads the license text from `LICENSE_HEADER` and inserts it at the top of source files if not already present.

#### Python License Insertion

```mermaid
graph LR
    PY_FILES["*.py files"]
    LICENSE_HEADER["LICENSE_HEADER file<br/>Apache 2.0 text"]
    CHECK["Detect license in<br/>top 20 lines"]
    INSERT["Insert with # comment style"]
    
    PY_FILES --> CHECK
    LICENSE_HEADER --> INSERT
    CHECK -->|Missing| INSERT
    CHECK -->|Present| SKIP["Skip file"]
```

**Configuration**:
- File pattern: `\.py$` [.pre-commit-config.yaml:19]()
- Comment style: `#` [.pre-commit-config.yaml:24]()
- License file: `LICENSE_HEADER` [.pre-commit-config.yaml:22]()
- Detection: Top 20 lines [.pre-commit-config.yaml:25]()
- Arguments: `--allow-past-years` [.pre-commit-config.yaml:26]()

Sources: [.pre-commit-config.yaml:18-26](), [LICENSE_HEADER:1-14]()

#### C++/CUDA License Insertion

**Configuration**:
- File patterns: `\.(cpp|cu|cuh|h|hpp)$` [.pre-commit-config.yaml:28]()
- Exclusions: [.pre-commit-config.yaml:29-34]()
  - `.*cubin.cpp$` (generated CUDA binary files)
  - `.*_cubin.h` (generated CUDA headers)
  - `3rdParty/.*` (third-party code)
- Comment style: `/*| *| */` (C-style block comments) [.pre-commit-config.yaml:39]()
- License file: `LICENSE_HEADER` [.pre-commit-config.yaml:37]()

Sources: [.pre-commit-config.yaml:27-41]()

#### License Header Content

The `LICENSE_HEADER` file contains the SPDX-compliant Apache 2.0 license header:

```text
SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
SPDX-License-Identifier: Apache-2.0
```

Sources: [LICENSE_HEADER:1-14]()

---

### yapf: Python Code Formatting

The `yapf` (Yet Another Python Formatter) hook automatically formats Python code to match the project's style guidelines.

**Configuration**:
- Repository: `https://github.com/google/yapf` [.pre-commit-config.yaml:42]()
- Revision: `v0.43.0` [.pre-commit-config.yaml:43]()

Sources: [.pre-commit-config.yaml:42-45]()

---

### clang-format: C++/CUDA Formatting

The `clang-format` hook enforces consistent formatting for C++, C, and CUDA source files based on the project's formatting specifications.

**Configuration**:
- Repository: `https://github.com/pre-commit/mirrors-clang-format` [.pre-commit-config.yaml:46]()
- Revision: `v22.1.8` [.pre-commit-config.yaml:47]()
- Target types: `c++`, `c`, `cuda` [.pre-commit-config.yaml:50]()
- Exclusions: `.*cubin.cpp$`, `.*_cubin.h`, `3rdParty/.*` [.pre-commit-config.yaml:51-57]()

Sources: [.pre-commit-config.yaml:46-57]()

---

### cmake-format: CMake Formatting

The `cmake-format` hook formats CMake configuration files (`CMakeLists.txt` and `.cmake` files).

**Configuration**:
- Repository: `https://github.com/cheshirekow/cmake-format-precommit` [.pre-commit-config.yaml:58]()
- Revision: `v0.6.13` [.pre-commit-config.yaml:59]()

Sources: [.pre-commit-config.yaml:58-61]()

---

### codespell: Spell Checking

The `codespell` hook detects common spelling mistakes in source code and comments. It uses a custom ignore list for technical terms and domain-specific jargon.

**Configuration**:
- Repository: `https://github.com/codespell-project/codespell` [.pre-commit-config.yaml:62]()
- Revision: `v2.4.2` [.pre-commit-config.yaml:63]()
- Ignored words: `rouge,inout,atleast,atmost,strat,nd,subtile,thrid,ans,datas,thw,mot` [.pre-commit-config.yaml:67]()
- Exclusions: `.*\.json$` [.pre-commit-config.yaml:68]()

Sources: [.pre-commit-config.yaml:62-68]()

---

### autoflake: Unused Import Removal

The `autoflake` hook automatically removes unused imports and unused variables from Python files.

**Configuration**:
- Repository: `https://github.com/PyCQA/autoflake` [.pre-commit-config.yaml:69]()
- Revision: `v2.3.3` [.pre-commit-config.yaml:70]()
- Arguments: `--remove-all-unused-imports`, `--remove-unused-variables`, `--in-place`, `--recursive` [.pre-commit-config.yaml:73]()

Sources: [.pre-commit-config.yaml:69-73]()

---

## File Type to Hook Mapping

The following diagram illustrates how different source file types are routed through the pre-commit pipeline.

```mermaid
graph TB
    subgraph "File Types"
        PY[".py files"]
        CPP[".cpp/.h/.hpp files"]
        CUDA[".cu/.cuh files"]
        CMAKE["CMakeLists.txt<br/>*.cmake files"]
    end
    
    subgraph "Python Hooks"
        PY_ISORT["isort"]
        PY_LICENSE["insert-license<br/># style"]
        PY_YAPF["yapf"]
        PY_AUTOFLAKE["autoflake"]
    end
    
    subgraph "C++/CUDA Hooks"
        CPP_LICENSE["insert-license<br/>/* */ style"]
        CPP_CLANG["clang-format"]
    end
    
    subgraph "CMake Hooks"
        CMAKE_FORMAT["cmake-format"]
    end
    
    subgraph "Universal Hooks"
        CRLF["remove-crlf"]
        SPELL["codespell"]
    end
    
    PY --> PY_ISORT
    PY --> PY_LICENSE
    PY --> PY_YAPF
    PY --> PY_AUTOFLAKE
    
    CPP --> CPP_LICENSE
    CPP --> CPP_CLANG
    
    CUDA --> CPP_LICENSE
    CUDA --> CPP_CLANG
    
    CMAKE --> CMAKE_FORMAT
    
    PY --> CRLF
    CPP --> CRLF
    CUDA --> CRLF
    CMAKE --> CRLF
    
    PY --> SPELL
    CPP --> SPELL
    CUDA --> SPELL
    CMAKE --> SPELL
```

Sources: [.pre-commit-config.yaml:9-72]()

---

## Installation and Usage

### Installing Pre-commit Hooks

Pre-commit hooks must be installed once in the local repository environment:

```bash
pip install pre-commit
pre-commit install
```

### Manual Execution

Run all hooks on all files without committing:

```bash
pre-commit run --all-files
```

Run a specific hook (e.g., `clang-format`):

```bash
pre-commit run clang-format --all-files
```

### Bypassing Hooks

In rare cases where hook bypass is necessary (not recommended for contributions):

```bash
git commit --no-verify
```

Sources: Based on standard pre-commit framework usage patterns and [.pre-commit-config.yaml:1-72]().

---

# Page: Testing and Continuous Integration

# Testing and Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



The TensorRT-Edge-LLM project maintains a comprehensive testing and continuous integration (CI) architecture designed to validate correctness, performance, and robustness across diverse NVIDIA edge platforms. The testing framework spans a multi-tier test pyramid—from low-level C++ Google Test (`gtest`) unit tests and Python unit tests to end-to-end integration test definitions and accuracy evaluation harnesses. These validation suites are automatically executed and gated through modular GitHub Actions workflows [.github/workflows/ci.yml:1-33] to ensure that every code change meets strict production readiness standards before merging.

Sources: [.github/workflows/ci.yml:1-32]()

```mermaid
graph TD
    sub5[""Test Pyramid Architecture""] --> sub6[""C++ gtest Unit Tests (unittests/cpp)""]
    sub5 --> sub7[""Python Unit & Integration Tests (tests/)""]
    sub5 --> sub8[""CI Pipeline & Prechecks (.github/workflows)""]
```
Sources: [.github/workflows/ci.yml:1-32]()

---

## 1. C++ Unit Tests

The C++ unit test suite provides granular validation for core runtime components, custom CUDA kernels, TensorRT plugins, request schedulers, and tokenizers. Built on top of the Google Test framework, these tests reside under `unittests/cpp` and exercise low-level primitives directly against the C++ API. Shared support helpers, mock resources, and test inputs ensure isolated and deterministic execution.

For detailed documentation on building and running the `gtest` suite, test structure, and specific test targets for kernels and plugins, see [C++ Unit Tests](#6.5.1).

Sources: [.github/workflows/ci.yml:1-32]()

---

## 2. Python Tests and Test Lists

Python-level testing infrastructure encompasses unit tests, integration test definitions, test case configurations, and accuracy evaluation pipelines located in the `tests/` directory. This layer validates the end-to-end user workflows including model export, engine building, ONNX parsing, and inference execution against reference outputs (such as HuggingFace models). Test lists and structured JSON definitions control test matrix execution across different model architectures and quantization modes.

For detailed information on python unit tests, test case configurations, and accuracy evaluation harnesses, see [Python Tests and Test Lists](#6.5.2).

Sources: [.github/workflows/ci.yml:1-32]()

---

## 3. CI Workflows

Continuous integration is managed through modular GitHub Actions workflow definitions stored in `.github/workflows`. The top-level entry point `ci.yml` orchestrates downstream validation jobs, calling reusable workflows such as `precheck-jobs.yml` and security suites to gate pull requests and main branch commits. These pipelines enforce code formatting, static analysis, unit test execution across target platforms, and security compliance.

```mermaid
graph TD
    CIEntry[""ci.yml: workflow_call""] --> Prechecks[""precheck-jobs.yml: Prechecks Job""]
    Prechecks --> CodeQuality[""Static Analysis & Linters""]
    Prechecks --> TestExecution[""Unit & Integration Test Runners""]
```
Sources: [.github/workflows/ci.yml:16-32]()

For detailed documentation on individual workflow triggers, gated checks, and runner configurations, see [CI Workflows](#6.5.3).

Sources: [.github/workflows/ci.yml:1-32]()

---

# Page: C++ Unit Tests

# C++ Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)

</details>



## 1. Purpose and Scope

The `unittests/cpp` directory houses the Google Test (`gtest`)-based unit testing infrastructure for TensorRT-Edge-LLM. The test suite validates correctness, performance characteristics, and robustness across all core C++ libraries (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, `edgellmBuilder`), custom TensorRT plugins, request scheduling logic, and tokenization backends. 

The test harness operates in close conjunction with the CMake build system (`[cpp/CMakeLists.txt:1-166]()`), ensuring that CUDA kernels, memory management primitives, and runtime components maintain strict regression protection across target architectures (including SM 80, 86, 89, 100, 101, and 120 as configured in `[cpp/CMakeLists.txt:45-53]()`).

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 2. Structure of `unittests/cpp` and Test Discovery

The unit tests are structured to mirror the underlying library hierarchy of the C++ runtime. Each component maintains dedicated test suites that isolate individual CUDA kernels, memory allocators, execution executors, and parser bindings.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Kernel Unit Tests"]
        B["Runtime & Memory Tests"]
        C["Plugin Validation Tests"]
        D["Scheduler & Tokenizer Tests"]
    end
    subgraph "Code Entity Space"
        E["unittests/cpp/kernels/"]
        F["unittests/cpp/runtime/"]
        G["unittests/cpp/plugins/"]
        H["unittests/cpp/scheduler/"]
        I["unittests/cpp/tokenizer/"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
    D --> I
```

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 3. Detailed Testing Domains

The test suite covers several critical functional domains within the C++ runtime architecture:

### 3.1 Kernel Unit Tests (`unittests/cpp/kernels/`)
Tests individual low-level CUDA and CuTe DSL kernels. This includes FlashMulti-Head Attention (FMHA), XQA decode attention kernels (`[cpp/CMakeLists.txt:94-96]()`), Mixture of Experts (MoE) routing and GEMM kernels, Mamba state-space models, GatedDeltaNet (GDN), QSA indexer kernels (`[cpp/CMakeLists.txt:100-102]()`), and speculative decoding verification routines.

### 3.2 Runtime and Memory Tests (`unittests/cpp/runtime/`)
Validates the core `Tensor` memory management system, consumer-producer synchronization patterns, KV cache allocation, hybrid caching layers, and the `ContextCacheManager` paged cache reuse mechanism. Tests also verify graph capture execution flows within `EngineExecutor`.

### 3.3 TensorRT Plugin Tests (`unittests/cpp/plugins/`)
Exercises custom TensorRT plugin implementations, ensuring proper serialization, deserialization, and enqueue execution for `AttentionPlugin`, `MambaPlugin`, GatedDeltaNet, INT4/NVFP4 MoE plugins, ViT attention modules, and DFlash speculative decoding plugins. JIT compilation artifacts managed by `[cpp/CMakeLists.txt:88-151]()` are validated for correctness across target SM versions.

### 3.4 Scheduler and Tokenizer Tests (`unittests/cpp/scheduler/`, `unittests/cpp/tokenizer/`)
Evaluates the request queueing, batching policies, and scheduling algorithms that drive the inference loop. Tokenizer tests verify encoding and decoding accuracy for Llama and Qwen vocabulary mappings, special token handling, and chat template tokenization parity.

```mermaid
graph TD
    subgraph "Test Execution Flow"
        J["GTest Main Entry"] --> K["TestFixture Setup"]
        K --> L["Initialize CUDA Context / TRT Engine"]
        L --> M["Execute Target Kernel / Plugin / Scheduler"]
        M --> N["Verify Tensors against Reference Outputs"]
        N --> O["Teardown & Memory Cleanup"]
    end
    classDef default fill:none,stroke:#000,stroke-width:2px;
```

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 4. Shared Support Helpers and Test Resources

To reduce boilerplate across test suites, `unittests/cpp` utilizes a set of shared support helpers and test resources:
- **Test Fixtures**: Common base classes that manage CUDA stream creation, memory allocators, and TensorRT logger redirection.
- **Assertion Macros**: Custom gtest matchers and check macros aligned with `cpp/common` utilities to validate floating-point tolerances, tensor shape equality, and CUDA error codes.
- **Golden Test Resources**: Reference input tensors, prompt datasets, and expected output token sequences stored alongside tests to facilitate end-to-end regression verification.

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

## 5. CMake Integration and Build Targets

Unit test binaries are integrated directly into the CMake build tree. The root build configuration establishes compilation flags (`-Wall -Wextra -Wno-unknown-pragmas`, `--expt-relaxed-constexpr`, and release line info flags as defined in `[cpp/CMakeLists.txt:12-30]`) and links test executables against static core libraries (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`). 

Conditional compilation rules for FMHA cubins (`[cpp/CMakeLists.txt:41-86]`) and embedded JIT source generation (`[cpp/CMakeLists.txt:88-156]`) ensure that test executables correctly build and run against the exact set of compiled architectures specified by `CMAKE_CUDA_ARCHITECTURES`.

Sources: `[cpp/CMakeLists.txt:1-166]()`

---

# Page: Python Tests and Test Lists

# Python Tests and Test Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)

</details>



## Purpose and Scope

This page documents the Python testing infrastructure for TensorRT-Edge-LLM located under the `tests/` directory. It covers Python unit tests (`python-unittests`), integration test definitions (`defs/`), `test_cases` and `test_lists` configuration frameworks used to drive test matrices across different models and hardware targets, and the accuracy evaluation harnesses used to validate inference fidelity against reference frameworks.

[.github/CODEOWNERS:4-6]()

---

## Python Unit Tests (`tests/`)

The Python unit testing suite is built on top of `pytest` and targets the Python bindings, export pipelines, quantization scripts, and experimental frontend components (`tensorrt_edgellm`). These tests execute core validation routines without requiring full engine builds where possible, mocking or utilizing pre-exported artifacts to check configuration parsing, model loading, and CLI correctness.

```
+-------------------------------------------------+
|            "pytest" Test Runner                 |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| "tests/python_unittests" Execution Pipeline     |
+-------------------------------------------------+
                         |
         +---------------+---------------+
         |                               |
         v                               v
+-----------------------+       +-----------------------+
| "tensorrt_edgellm"    |       | "llm_loader"          |
| Quantization & Export |       | AutoModel & Registry  |
+-----------------------+       +-----------------------+
```

*Figure 1: Python unit test execution flow linking pytest to tensorrt_edgellm bindings.*

Sources: [.github/CODEOWNERS:4-6]()

---

## Integration Test Definitions (`defs/`)

Integration tests are defined under the `defs/` subdirectory within the test suite. These definitions use structured configuration files and Python scripts to specify end-to-end scenarios, combining model export, engine building via `LLMBuilder` or ONNX-less pathways, and execution through `llm_inference`.

Each definition in `defs/` outlines:
- Target model checkpoints and architectures (e.g., Llama, Qwen, Gemma).
- Precision formats (FP16, FP8, NVFP4, INT4).
- Execution parameters (batch size, sequence length, KV cache settings, and context reuse options).

```
+-------------------------------------------------+
| "defs/" Integration Test Definitions            |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| "test_cases" Parameter Matrix Generator         |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| "EngineExecutor" & "llm_inference" Execution    |
+-------------------------------------------------+
```

*Figure 2: Integration test definition architecture mapping defs configurations to runtime execution.*

Sources: [.github/CODEOWNERS:1-18]()

---

## Test Cases and Test Lists Configuration

The framework utilizes `test_cases` and `test_lists` configuration files to manage test suites across diverse continuous integration pipelines and development environments. 

- **Test Cases (`test_cases`)**: Define atomic test units specifying a single model configuration, hardware requirement, and expected output criteria.
- **Test Lists (`test_lists`)**: Group multiple `test_cases` into logical suites (e.g., smoke tests, nightly accuracy suites, multi-device tensor parallelism checks) that can be selectively executed by CI workflows.

Sources: [.github/CODEOWNERS:1-18]()

---

## Accuracy Evaluation Harnesses

Accuracy evaluation harnesses compare TensorRT engine outputs against reference implementations (such as HuggingFace Transformers models) to ensure numerical stability and correctness across precision modes (FP8, NVFP4, INT4). 

Key features of the evaluation harnesses include:
- Automated comparison of intermediate activation tensors via listener agents.
- Generation of metrics such as perplexity, BLEU, and ROUGE on standard evaluation datasets.
- Integration with debugging tools like `compare_hf_trt_tensors.py` to isolate divergence points between PyTorch and TensorRT execution paths.

Sources: [.github/CODEOWNERS:4-6]()

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/precheck-jobs.yml](.github/workflows/precheck-jobs.yml)
- [.github/workflows/security-suite.yml](.github/workflows/security-suite.yml)

</details>



The continuous integration (CI) infrastructure for `TensorRT-Edge-LLM` ensures code quality, security compliance, and correct execution across supported hardware targets. The workflow architecture is structured around three primary YAML configuration files located in `.github/workflows/`:
- `security-suite.yml`: The mandatory security and workflow coordination gate.
- `ci.yml`: The general workflow entry point invoked after security checks pass.
- `precheck-jobs.yml`: The implementation container for pre-commit checks and formatting validations.

---

## 1. Security Suite and Workflow Entry Point (`security-suite.yml`)

The `.github/workflows/security-suite.yml` configuration serves as the fixed entry point for all pull requests and pushes [.github/workflows/security-suite.yml:16-27]. It enforces security policies by requiring static analysis and secret scanning before any functional build or test job can execute.

### Triggers and Concurrency

The workflow triggers under the following conditions:
- Pushes to the `main` branch [.github/workflows/security-suite.yml:23-25].
- Pull requests matching the pattern `pull-request/[0-9]+` [.github/workflows/security-suite.yml:26].
- Manual dispatches via `workflow_dispatch` [.github/workflows/security-suite.yml:27].

To optimize resource usage and prevent redundant runs on active pull requests, a concurrency group cancels in-progress jobs when a newer commit is pushed to the same reference [.github/workflows/security-suite.yml:31-33]:

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

### Security Suite and Downstream Gating

The `security-suite` job executes using NVIDIA's centralized security scanning workflows, enabling secret detection and static application security testing (SAST) across Python, C/C++, and GitHub Actions configurations [.github/workflows/security-suite.yml:36-52]. 

Once `security-suite` successfully concludes, it acts as a gate for two dependent jobs:
1. `ci`: Calls the reusable workflow defined in `ci.yml` [.github/workflows/security-suite.yml:54-59].
2. `internal-ci`: Conditionally triggers internal pipeline verification if enabled via repository variables [.github/workflows/security-suite.yml:60-67].

```mermaid
graph TD
    sub5["Security Suite Workflow [.github/workflows/security-suite.yml:20-27]"] --> secJob["Job: security-suite [.github/workflows/security-suite.yml:36-52]"]
    secJob -->|Success| ciJob["Job: ci [.github/workflows/security-suite.yml:54-59]"]
    secJob -->|Success| intJob["Job: internal-ci [.github/workflows/security-suite.yml:60-67]"]
    ciJob --> preJob["Job: prechecks [.github/workflows/ci.yml:28-32]"]

    style secJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style ciJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style intJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style preJob fill:#FFFFFF,stroke:#000000,stroke-width:1px
```

Sources: [.github/workflows/security-suite.yml:1-117]()

---

## 2. General CI Entry Point (`ci.yml`)

The `.github/workflows/ci.yml` file acts as the modular coordinator for all functional CI checks [.github/workflows/ci.yml:16-18]. Designed as a reusable workflow (`workflow_call`), it decouples routine CI job definitions from security gating rules [.github/workflows/ci.yml:22-23].

It currently hosts the `prechecks` job, which delegates execution to `.github/workflows/precheck-jobs.yml` [.github/workflows/ci.yml:27-32]. Future test suites, build validations, and linters are aggregated under this workflow boundary.

Sources: [.github/workflows/ci.yml:1-32]()

---

## 3. Precheck Jobs and Pre-Commit Validation (`precheck-jobs.yml`)

The `.github/workflows/precheck-jobs.yml` workflow enforces code formatting, syntax correctness, and policy checks via `pre-commit` hooks. It runs on a dedicated AMD64 runner pool (`nv-cpu-general`) [.github/workflows/precheck-jobs.yml:12-16].

### Implementation and Execution Flow

The `pre_commit_checks` job follows a strict isolation and caching lifecycle:
1. **Workspace Checkout**: Checks out the repository without persisting credentials [.github/workflows/precheck-jobs.yml:20-22].
2. **Environment Setup**: Provisions Python `3.12` [.github/workflows/precheck-jobs.yml:23-25].
3. **Cache Restoration**: Restores cached pre-commit environments based on the hash of `.pre-commit-config.yaml` [.github/workflows/precheck-jobs.yml:26-29].
4. **Execution**: Creates an isolated virtual environment, installs `pre-commit`, and evaluates all files [.github/workflows/precheck-jobs.yml:30-36].

```mermaid
graph TD
    step1["actions/checkout [.github/workflows/precheck-jobs.yml:20-22]"] --> step2["actions/setup-python [.github/workflows/precheck-jobs.yml:23-25]"]
    step2 --> step3["actions/cache [.github/workflows/precheck-jobs.yml:26-29]"]
    step3 --> step4["Create venv & Install pre-commit [.github/workflows/precheck-jobs.yml:33-35]"]
    step4 --> step5["Run pre_commit run --all-files [.github/workflows/precheck-jobs.yml:36]"]

    style step1 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step2 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step3 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step4 fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style step5 fill:#FFFFFF,stroke:#000000,stroke-width:1px
```

Sources: [.github/workflows/precheck-jobs.yml:1-36]()

---

## 4. Internal CI Integration

When `vars.EDGE_LLM_INTERNAL_CI_ENABLED` is set to `true` for pull requests originating within the repository, the `internal-ci` job polls GitHub commit statuses to synchronize with secondary GitLab testing pipelines [.github/workflows/security-suite.yml:61-71].

### Polling Mechanism

The `Wait for internal CI` step uses `@actions/github-script` to inspect commit statuses via `github.rest.repos.listCommitStatusesForRef` [.github/workflows/security-suite.yml:73-86]. It verifies trusted creator IDs (`trustedCreatorId = 10716935`) and matches run identifiers against `GITHUB_RUN_ID` and `GITHUB_RUN_ATTEMPT` [.github/workflows/security-suite.yml:78-97].

```mermaid
graph TD
    poll["github.paginate(listCommitStatusesForRef) [.github/workflows/security-suite.yml:82]"] --> check{Status Match?}
    check -->|No Match| wait["setTimeout(15000ms) [.github/workflows/security-suite.yml:116]"] --> poll
    check -->|Match Success| success["Report Success & Complete [.github/workflows/security-suite.yml:103-108]"]
    check -->|Match Failure| fail["Throw Error & Fail Run [.github/workflows/security-suite.yml:109-114]"]

    style poll fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style check fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style wait fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style success fill:#FFFFFF,stroke:#000000,stroke-width:1px
    style fail fill:#FFFFFF,stroke:#000000,stroke-width:1px
```

Sources: [.github/workflows/security-suite.yml:61-117]()

---

# Page: Debugging and Accuracy Validation

# Debugging and Accuracy Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/inject-debug-tensors.md](.claude/agents/inject-debug-tensors.md)
- [.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py](.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py)
- [.claude/agents/inject-debug-tensors/debugTensorDumper.cpp](.claude/agents/inject-debug-tensors/debugTensorDumper.cpp)
- [.claude/agents/inject-debug-tensors/debugTensorDumper.h](.claude/agents/inject-debug-tensors/debugTensorDumper.h)
- [.claude/agents/inject-debug-tensors/debug_README.md](.claude/agents/inject-debug-tensors/debug_README.md)
- [.claude/agents/inject-debug-tensors/existing_files.patch](.claude/agents/inject-debug-tensors/existing_files.patch)

</details>



This page documents the workflow for validating the numerical accuracy of TensorRT engines against HuggingFace reference models. The system utilizes TensorRT's `IDebugListener` API (available in TRT >= 10.12) to capture intermediate activations without modifying the model architecture [.claude/agents/inject-debug-tensors.md:4-8]().

## Overview

The validation workflow follows a three-stage process to isolate numerical divergence:
1. **Build**: Compile engines with debug metadata using the `--debugTensors` flag [.claude/agents/inject-debug-tensors/debug_README.md:12]().
2. **Dump**: Execute inference using `llm_inference` with `--dumpTensors` to export every unfused activation to `.safetensors` files [.claude/agents/inject-debug-tensors/debug_README.md:13]().
3. **Compare**: Use the `compare_hf_trt_tensors.py` script to run the same prompt through a HuggingFace reference model and compute layer-by-layer similarity metrics [.claude/agents/inject-debug-tensors/debug_README.md:14]().

### System Flow: Natural Language to Code Entities

The following diagram illustrates how user-level debugging requests translate into specific C++ and Python components within the codebase.

**Accuracy Validation Architecture**
```mermaid
graph TD
    User["User Request: /inject-debug-tensors"] -- "Triggers" --> Agent[".claude/agents/inject-debug-tensors.md"]
    Agent -- "Patches" --> Builder["LLMBuilder (cpp/builder/llmBuilder.cpp)"]
    Agent -- "Injects" --> Dumper["DebugTensorDumper (cpp/debug/debugTensorDumper.cpp)"]
    
    subgraph "C++ Runtime Space"
        Builder -- "calls" --> MarkTRT["network->markUnfusedTensorsAsDebugTensors()"]
        Dumper -- "implements" --> IDebug["nvinfer1::IDebugListener"]
        Inference["llm_inference"] -- "uses" --> Dumper
    end

    subgraph "Validation Space"
        Inference -- "outputs" --> TRTDump["step_NNN.safetensors"]
        HFScript["compare_hf_trt_tensors.py"] -- "runs" --> HFModel["HFTensorCapture"]
        HFModel -- "outputs" --> HFCapture["HF Tensors"]
        TRTDump -- "compare" --> HFScript
        HFCapture -- "compare" --> HFScript
    end
```
Sources: [.claude/agents/inject-debug-tensors.md:1-10](), [.claude/agents/inject-debug-tensors/debug_README.md:9-15](), [.claude/agents/inject-debug-tensors/debugTensorDumper.h:44-45](), [.claude/agents/inject-debug-tensors/existing_files.patch:38-41]()

---

## The `inject-debug-tensors` Agent

The `inject-debug-tensors` agent is a specialized automation tool that temporarily modifies the working tree to enable deep-tensor inspection. It performs a "clean" injection by ensuring the git status is clear before applying patches and reverting all changes after the validation is complete [.claude/agents/inject-debug-tensors.md:31-45]().

### Key Responsibilities
- **Environment Verification**: Checks for TensorRT version >= 10.12 via `NvInferVersion.h` to ensure `IDebugListener` support [.claude/agents/inject-debug-tensors.md:61-68]().
- **Source Injection**: Copies `DebugTensorDumper.cpp/h` into the core library and patches `LLMBuilder` and `VisualBuilder` to support the `debugTensors` configuration [.claude/agents/inject-debug-tensors.md:74-88]().
- **Automated Pipeline**: Handles the full lifecycle: Building C++ tools -> Exporting ONNX -> Building Engine -> Running Inference -> Comparing Tensors [.claude/agents/inject-debug-tensors.md:92-191]().

Sources: [.claude/agents/inject-debug-tensors.md:1-191]()

---

## C++ Debug Infrastructure

The core of the debugging system is the `DebugTensorDumper` class, which implements the TensorRT `IDebugListener` interface [.claude/agents/inject-debug-tensors/debugTensorDumper.h:44]().

### `DebugTensorDumper` Class
Located in `.claude/agents/inject-debug-tensors/debugTensorDumper.h`, this class intercepts every intermediate tensor produced by the TRT engine during execution.

| Function | Description |
| :--- | :--- |
| `processDebugTensor` | Callback invoked by TRT for each unfused tensor. It performs a `cudaMemcpy` from device to a host-side `rt::Tensor` [.claude/agents/inject-debug-tensors/debugTensorDumper.cpp:75-133](). |
| `beginStep` | Resets the internal state and sets a label (e.g., "prefill", "decode") for the next inference pass [.claude/agents/inject-debug-tensors/debugTensorDumper.cpp:42-47](). |
| `flush` | Serializes all captured tensors for the current step into a `.safetensors` file using `rt::safetensors::saveSafetensors` [.claude/agents/inject-debug-tensors/debugTensorDumper.cpp:49-73](). |

### Engine Building Requirements
To enable runtime dumping, engines must be built with the `debugTensors` flag set to `true` in `LLMBuilderConfig` or `VisualBuilderConfig` [.claude/agents/inject-debug-tensors/existing_files.patch:68](). This triggers a call to `network->markUnfusedTensorsAsDebugTensors()` during the network definition phase [.claude/agents/inject-debug-tensors/existing_files.patch:38-41]().

### Multimodal Extensions
The debug infrastructure is integrated into multimodal runners to ensure parity across vision and audio components. For example, `Qwen3OmniAudioRunner` uses debug tracking to label and capture audio encoder chunks during preprocessing [.claude/agents/inject-debug-tensors/existing_files.patch:154-167]().

Sources: [.claude/agents/inject-debug-tensors/debugTensorDumper.h:44-86](), [.claude/agents/inject-debug-tensors/debugTensorDumper.cpp:27-137](), [.claude/agents/inject-debug-tensors/existing_files.patch:38-47](), [.claude/agents/inject-debug-tensors/existing_files.patch:68](), [.claude/agents/inject-debug-tensors/existing_files.patch:154-167]()

---

## Accuracy Comparison Logic

The `compare_hf_trt_tensors.py` script acts as the ground-truth reference. It uses HuggingFace `transformers` to capture activations and matches them against TRT outputs [.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py:26-37]().

### Data Flow: HF vs TRT Comparison
```mermaid
sequenceDiagram
    participant S as compare_hf_trt_tensors.py
    participant HF as HuggingFace Model
    participant D as TRT Dump Directory

    S->>HF: Register forward_hooks on layers
    S->>HF: model.generate(prompt)
    HF-->>S: Capture hidden_states (Step 0...N)
    S->>D: Load step_NNN.safetensors
    S->>S: Match tensors by name/heuristic
    S->>S: Compute Cosine Similarity & Max Abs Diff
    S->>User: Report Verdict (PASS/WARN/FAIL)
```
Sources: [.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py:26-41](), [.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py:140-171]()

### Comparison Metrics
The script evaluates the following metrics for every matched tensor pair:
- **Cosine Similarity**: Primary metric for vector orientation alignment. Targets `> 0.999` for FP16 precision [.claude/agents/inject-debug-tensors/debug_README.md:119]().
- **Max Absolute Difference**: Measures the largest element-wise divergence [.claude/agents/inject-debug-tensors/debug_README.md:120]().
- **Relative L∞ error**: Max difference normalized by the maximum value in the TRT tensor [.claude/agents/inject-debug-tensors/debug_README.md:121]().

### Handling Multimodal Models
For Vision-Language Models (VLMs), the script accounts for architectural differences in prefill:
- **Prefill Mismatch**: In models like Qwen3-VL, HF might embed raw patches while TRT uses compressed visual features. The script identifies these expected shape mismatches [.claude/agents/inject-debug-tensors/debug_README.md:166-170]().
- **Visual Encoder**: The script can separately compare the visual backbone using `--multimodal-trt-dump` [.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py:65]().

Sources: [.claude/agents/inject-debug-tensors/compare_hf_trt_tensors.py:15-75](), [.claude/agents/inject-debug-tensors/debug_README.md:105-177]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the advanced capabilities of TensorRT-Edge-LLM that extend beyond basic LLM inference. These features include specialized decoding strategies for improved throughput, multimodal vision and audio processing, action models for robotics, quantization techniques for memory and compute efficiency, and performance optimizations for reducing latency on edge devices.

For basic inference workflow and engine building, see [Model Deployment Workflow](#3). For core architecture components, see [Architecture](#4).

---

## Overview of Advanced Capabilities

TensorRT-Edge-LLM provides several categories of advanced features designed for production edge deployments:

| Feature Category | Key Capabilities | Primary Benefit |
|-----------------|------------------|-----------------|
| **Decoding Strategies** | Vanilla, EAGLE3, MTP, DFlash, DSpark, BlockDiffusion | Improved throughput via parallel token generation |
| **Multimodal Support** | VLM (Vision), ASR/TTS (Audio), Omni models | Process images, audio, and text in unified pipelines |
| **Action Models** | Alpamayo 1 trajectory prediction | Low-latency inference for robotics control |
| **Precision/Quantization** | FP16, FP8, NVFP4, INT4/INT4_GPTQ/AWQ | Reduced memory footprint and compute cost |
| **Performance Optimizations** | CUDA Graph, LoRA, Paged KV Cache Reuse | Lower latency and efficient memory utilization |
| **CuTe DSL Kernels** | Just-in-time kernel generation | Highly optimized hardware-specific kernels |

```mermaid
graph TB
    subgraph "Advanced Feature Categories"
        DECODE["Decoding Strategies<br/>DecodingStrategy Interface"]
        MULTI["Multimodal Support<br/>VisualBuilder / AudioBuilder"]
        ACTION["Action Models<br/>ActionBuilder"]
        QUANT["Precision Control<br/>FP16/FP8/NVFP4/INT4"]
        CUTE["CuTe DSL Kernels<br/>build_cutedsl.py"]
    end
    
    subgraph "Builder Implementation"
        LLM_BUILDER["LLMBuilder"]
        VISUAL_BUILDER["VisualBuilder"]
        AUDIO_BUILDER["AudioBuilder"]
        ACTION_BUILDER["ActionBuilder"]
    end
    
    subgraph "Engine Artifacts"
        LLM_ENGINE["llm.engine"]
        EAGLE_DRAFT["eagle_draft.engine"]
        VISUAL_ENGINE["visual.engine"]
        AUDIO_ENGINE["audio_encoder.engine"]
        ACTION_ENGINE["action.engine"]
    end
    
    DECODE --> LLM_BUILDER
    MULTI --> VISUAL_BUILDER
    MULTI --> AUDIO_BUILDER
    ACTION --> ACTION_BUILDER
    QUANT --> LLM_BUILDER
    
    LLM_BUILDER --> LLM_ENGINE
    LLM_BUILDER --> EAGLE_DRAFT
    VISUAL_BUILDER --> VISUAL_ENGINE
    AUDIO_BUILDER --> AUDIO_ENGINE
    ACTION_BUILDER --> ACTION_ENGINE
```

Sources: [cpp/builder/llmBuilder.cpp:37-189](), [cpp/builder/visualBuilder.cpp:41-130](), [cpp/builder/audioBuilder.cpp:91-208]()

---

## Decoding Strategies

TensorRT-Edge-LLM supports multiple decoding approaches that trade off implementation complexity for throughput gains. The system utilizes a pluggable `DecodingStrategy` interface to manage these behaviors. For details, see [Decoding Strategies](#7.1).

*   **Vanilla and MTP**: Standard autoregressive generation and Multi-Token Prediction.
*   **EAGLE3 Speculative Decoding**: Uses tree-structured token candidates with a Draft and Base model pair [cpp/builder/llmBuilder.cpp:123-130]().
*   **DFlash**: Speculative decoding with `DDTree` for Qwen3/Qwen3.5 hybrid models.
*   **DSpark and BlockDiffusion**: Advanced strategies for DSpark drafting and non-autoregressive diffusion-based generation.

Sources: [cpp/builder/llmBuilder.cpp:123-130]()

---

## Multimodal Support

The SDK extends language models with vision and audio capabilities through specialized builders and runners. For details, see [Multimodal Support](#7.2).

### Vision-Language Models (VLM)
The `VisualBuilder` handles Vision Transformer (VIT) models. It supports dynamic image token counts and specialized features like Phi-4MM GN projection weights [cpp/builder/visualBuilder.cpp:101-115]().

### Audio and Omni Models
The `AudioBuilder` supports audio processing components including Audio Encoders and Code2Wav engines for models like Qwen3-Omni [cpp/builder/audioBuilder.cpp:122-141](). It manages optimization profiles for variable time steps and code lengths.

Sources: [cpp/builder/visualBuilder.cpp:101-115](), [cpp/builder/audioBuilder.cpp:122-141]()

---

## Precision and Quantization

TensorRT-Edge-LLM supports multiple precision formats to balance accuracy and efficiency on edge hardware. For details, see [Precision and Quantization](#7.3).

| Precision | Bits | Data Type | Usage |
|-----------|------|-----------|-------|
| **FP8** | 8 | E4M3 | Supported for KV cache and weights |
| **NVFP4** | 4 | 4-bit float | Next-gen efficiency |
| **INT4** | 4 | Integer | Weight-only, GPTQ, or AWQ (e.g., Gemma4 26B-A4B) |

The `LLMBuilder` also implements **Vocabulary Reduction**, which shrinks the `lm_head` projection size to improve performance [cpp/builder/llmBuilder.cpp:179-183]().

Sources: [cpp/builder/llmBuilder.cpp:179-183]()

---

## Performance Optimizations

Advanced runtime and build-time optimizations are available to maximize hardware utilization. For details, see [Performance Optimizations](#7.4).

*   **CUDA Graph**: The `EngineExecutor` allows capturing kernel sequences to eliminate CPU launch overhead.
*   **Paged KV Cache Reuse**: The `ContextCacheManager` enables reusing KV cache blocks across multi-turn requests using a hashing mechanism. Page sizes are fixed at `kTOKENS_PER_PAGE = 128` [cpp/common/pagedKvTypes.h:27-27]().
*   **RoPE Optimizations**: The system handles various Rotary Positional Embedding variants including Gemma4 sliding RoPE, LongRoPE, and Proportional RoPE via `getRotaryDim` [cpp/common/ropeUtils.h:27-63]().
*   **LoRA Support**: `LLMBuilder` supports LoRA-enabled ONNX models, allowing dynamic rank adaptation [cpp/builder/llmBuilder.cpp:65-70]().

Sources: [cpp/common/pagedKvTypes.h:23-63](), [cpp/common/ropeUtils.h:27-63](), [cpp/builder/llmBuilder.cpp:65-70]()

---

## Action Models

For robotics and trajectory prediction use cases, the SDK supports **Alpamayo 1** action models. The `ActionBuilder` generates engines specifically for these trajectory-based inference pipelines. For details, see [Action and Robotics Models](#7.5).

Sources: [cpp/builder/llmBuilder.cpp:1-200]()

---

## CuTe DSL Kernel Sources

The `kernelSrcs/` directory contains templates for generating highly optimized CUDA kernels using the CuTe DSL. This includes kernels for FMHA, XQA, GatedDeltaNet (GDN), and MoE. For details, see [CuTe DSL Kernel Sources](#7.6).

```mermaid
graph LR
    subgraph "Code Entity: build_cutedsl.py"
        PY_SCRIPT["build_cutedsl.py"]
        TEMPLATES["kernelSrcs/*.cu templates"]
        CMAKE["CMake (ENABLE_CUTE_DSL)"]
    end
    
    subgraph "Code Entity: edgellmKernels"
        FMHA["FMHA Kernels"]
        XQA["XQA Kernels"]
        GDN["GatedDeltaNet"]
        MOE["MoE Kernels"]
    end
    
    TEMPLATES --> PY_SCRIPT
    CMAKE --> PY_SCRIPT
    PY_SCRIPT --> FMHA
    PY_SCRIPT --> XQA
    PY_SCRIPT --> GDN
    PY_SCRIPT --> MOE
```

Sources: [cpp/common/ropeUtils.h:27-63](), [cpp/common/pagedKvTypes.h:23-63](), [cpp/builder/llmBuilder.cpp:1-200](), [cpp/builder/visualBuilder.cpp:1-131](), [cpp/builder/audioBuilder.cpp:1-208]()

---

# Page: Decoding Strategies

# Decoding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GuidedDecoding.cmake](cmake/GuidedDecoding.cmake)
- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the decoding strategies implemented in TensorRT-Edge-LLM for autoregressive and non-autoregressive text generation. It explains the pluggable decoding architecture, including standard autoregressive (`VanillaDecoder`), Multi-Token Prediction (`MTPDecoder`), speculative execution methods (`EagleDecoder`, DFlash, DSpark), non-autoregressive block diffusion (`DiffusionGemmaBackbone`), unified multimodal MTP (`Gemma4MTP`), and guided decoding via XGrammar (`xgrammarCore`). These strategies leverage a consumer-producer design pattern with the `Tensor` class for memory management and `ContextCacheManager` for paged KV-cache reuse.

As a parent page, this section provides architectural context and high-level strategy categorization. For detailed technical implementations, refer to the child pages:
- [Vanilla and MTP Decoding](#7.1.1) — Document standard autoregressive decoding (`VanillaDecoder`) and Multi-Token Prediction (`MTPDecoder`) with consumer-producer design.
- [EAGLE3 and DFlash Speculative Decoding](#7.1.2) — Deep dive into EAGLE3 tree attention and `EagleDecoder`, plus DFlash speculative decoding with `DDTree` for hybrid models.
- [DSpark and BlockDiffusion Decoding](#7.1.3) — Document DSpark speculative decoding with `DDTree` drafting and BlockDiffusion non-autoregressive decoding (`DiffusionGemmaBackbone`).

Sources: [cmake/GuidedDecoding.cmake:1-10](), [cpp/common/specDecodeConfigUtils.h:26-45]()

---

## Overview of Strategies

TensorRT-Edge-LLM supports several pluggable decoding strategies to optimize inference across different model architectures and constraints.

| Strategy | Component / Class | Key Feature | Use Case |
|----------|-------------------|-------------|----------|
| **Vanilla Decoding** | `VanillaDecoder` | Single-token autoregressive generation | Baseline inference, guaranteed correctness |
| **MTP Decoding** | `MTPDecoder` | Predicts $N$ future tokens in a single pass | DeepSeek-style Multi-Token Prediction |
| **EAGLE3 Speculative** | `EagleDecoder` / `EagleDraftEngineRunner` | Tree-based draft execution and parallel verification | Accelerated inference via speculative draft |
| **DFlash Speculative** | `DFlashDecoder` with `DDTree` | Dual-path target/draft KV updates | Hybrid Transformer/Mamba or Qwen3/3.5 models |
| **DSpark Speculative** | `DSparkDecoder` | Draft-verify speculative execution with `DDTree` | High-throughput edge spec decoding |
| **BlockDiffusion** | `DiffusionGemmaBackbone` / `BlockDiffusionDecoder` | Block-wise non-autoregressive generation | `DiffusionGemma` architectures |
| **Gemma4MTP** | Unified Multimodal MTP | Optimized multi-token prediction for Gemma4 | Audio and Vision unified MTP generation |
| **Guided Decoding** | `xgrammarCore` | Regular expression and grammar-constrained generation | Structured output (JSON, schema validation) |

Sources: [cmake/GuidedDecoding.cmake:41-43](), [cpp/common/specDecodeConfigUtils.h:27-32]()

---

## Architectural Workflow

The following diagram bridges the high-level decoding concepts to specific code entities and components within `edgellmCore` and helper modules:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt"]
        Tokens["Token Generation"]
    end

    subgraph "CodeEntitySpace"
        ConfigUtil["trt_edgellm::configRevealsSpecDecode<br/>(cpp/common/specDecodeConfigUtils.h)"]
        XGrammar["xgrammarCore<br/>(cmake/GuidedDecoding.cmake)"]
        
        subgraph "Decoders"
            Vanilla["VanillaDecoder<br/>(Vanilla and MTP)"]
            Eagle["EagleDecoder<br/>(EAGLE3)"]
            DFlash["DFlashDecoder<br/>(DFlash)"]
            DSpark["DSparkDecoder<br/>(DSpark)"]
        end
    end

    Prompt --> ConfigUtil
    ConfigUtil -->|"Speculative Flags"| Eagle
    ConfigUtil -->|"Speculative Flags"| DFlash
    ConfigUtil -->|"Speculative Flags"| DSpark
    ConfigUtil -->|"Vanilla Path"| Vanilla
    Tokens --> XGrammar
```

**Diagram: Decoding Strategy Mapping to Code Entities**

Sources: [cmake/GuidedDecoding.cmake:41-43](), [cpp/common/specDecodeConfigUtils.h:27-44]()

---

## Configuration and Speculative Marker Detection

Engines configured for advanced decoding strategies carry specific top-level flags or builder configurations. The runtime detects these properties using configuration utility helpers to instantiate the appropriate decoder backend.

The helper function `configRevealsSpecDecode` checks engine configuration payloads for flags such as `eagle_base`, `is_eagle3_draft`, `mtp_base`, `dflash_base`, `dspark_base`, `gemma4_mtp_base`, and builder configuration parameters (`spec_base`, `spec_draft`) [cpp/common/specDecodeConfigUtils.h:27-44]().

Sources: [cpp/common/specDecodeConfigUtils.h:26-45]()

---

## Guided Decoding via XGrammar

Guided decoding ensures that generated token sequences adhere strictly to user-defined regular expressions or JSON schemas. TensorRT-Edge-LLM integrates XGrammar by compiling its C++ source tree directly into a static library (`xgrammarCore`) rather than relying on a prebuilt binary archive [cmake/GuidedDecoding.cmake:4-10]().

- **Target Build**: `xgrammarCore` compiles `cpp/*.cc` sources (excluding Python FFI bindings under `cpp/tvm_ffi/`) with hidden visibility and position-independent code [cmake/GuidedDecoding.cmake:27-53]().
- **Integration**: The sampling stage uses XGrammar's grammar matcher to apply bitmasks over model logits, filtering out invalid tokens before sampling occurs.

Sources: [cmake/GuidedDecoding.cmake:1-57]()

---

# Page: Vanilla and MTP Decoding

# Vanilla and MTP Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



This page documents the two primary autoregressive decoding strategies implemented in the TensorRT-Edge-LLM runtime: **Vanilla Decoding** and **Multi-Token Prediction (MTP) Decoding**. Both strategies utilize a pluggable decoding architecture and follow a strict consumer-producer design pattern centered around the `Tensor` class for memory management, alongside configuration parsing utilities for detecting MTP and speculative execution modes.

---

## Consumer-Producer Design Pattern

Both decoding strategies rely on a unified architectural pattern where memory ownership and data flow are decoupled. The `trt_edgellm::rt::Tensor` class serves as the shared medium between the inference engine (producer) and the sampling logic (consumer).

```mermaid
graph TB
    subgraph "Producer Space (EngineExecutor)"
        ENGINE["nvinfer1::IExecutionContext<br/>executeV3()"]
        PROD_LOGITS["Logits Production"]
        PROD_HIDDEN["Hidden States Production<br/>(for MTP/Speculative)"]
    end
    
    subgraph "Code Entity Space (Memory Management)"
        TENSOR["trt_edgellm::rt::Tensor<br/>(cpp/common/tensor.h)"]
        BINDINGS["binding_names::kLogits<br/>binding_names::kOutputHiddenStates"]
    end
    
    subgraph "Consumer Space (DecodingStrategy)"
        VANILLA["VanillaDecoder<br/>(Standard AR)"]
        MTP["MTPDecoder<br/>(Multi-Token)"]
        SAMPLER["Sampler Component<br/>(Top-K/Top-P/Greedy)"]
    end
    
    ENGINE -->|"writes to"| TENSOR
    PROD_LOGITS -->|"populates"| BINDINGS
    PROD_HIDDEN -->|"populates"| BINDINGS
    
    TENSOR -->|"provides data to"| VANILLA
    TENSOR -->|"provides data to"| MTP
    VANILLA -->|"calls"| SAMPLER
    MTP -->|"calls"| SAMPLER
```

The `Tensor` class manages memory across `DeviceType::kCPU` and `DeviceType::kGPU` [cpp/common/tensor.h:41-45](). It enforces explicit ownership transfer by disabling copy constructors [cpp/common/tensor.h:228-230](), ensuring that buffers like `kLogits` [cpp/common/bindingNames.h:73]() and `kOutputHiddenStates` [cpp/common/bindingNames.h:80]() are safely accessed by the decoders.

**Sources:** [cpp/common/tensor.h:41-45](), [cpp/common/tensor.h:217-233](), [cpp/common/bindingNames.h:73-80]()

---

## Paged KV-Cache Management

A critical component shared by both decoding strategies is the Paged KV-Cache system. Instead of contiguous memory allocation, the KV cache is divided into pages of fixed size, defined by `kTOKENS_PER_PAGE` (128 tokens) [cpp/common/pagedKvTypes.h:27]().

### KV Pool Configuration
The runtime calculates the required pool size based on the maximum batch size and capacity. The minimum active pages are computed as `maxBatchSize * ceil(maxKVCacheCapacity / kTOKENS_PER_PAGE)` [cpp/common/pagedKvTypes.h:56-61]().

```mermaid
graph LR
    subgraph "Code Entity Space (Paged KV)"
        P_TYPE["pagedKvTypes.h"]
        P_SIZE["kTOKENS_PER_PAGE = 128"]
        P_MAX["kMAX_KV_POOL_PAGES"]
        P_CALC["computeMaxPagesPerSeq()"]
    end

    subgraph "Runtime Allocation"
        POOL["KV Pool (GPU Memory)"]
        TABLE["Page Table (int32_t)"]
    end

    P_SIZE --> P_CALC
    P_CALC --> TABLE
    P_MAX --> POOL
```

The page table uses `kUNUSED_PAGE_ENTRY` (-1) to denote unallocated slots [cpp/common/pagedKvTypes.h:30](). This paged architecture allows for efficient `ContextCacheManager` reuse across multi-turn requests.

**Sources:** [cpp/common/pagedKvTypes.h:27-61]()

---

## Vanilla Decoding

Vanilla decoding is the standard sequential generation strategy. It generates exactly one token per iteration.

### Generation Process
1. **Prefill Phase**: The engine processes the entire input prompt. It populates the KV cache for all context tokens and produces the first set of logits.
2. **Decode Phase**: The engine takes the last generated token ID, updates the KV cache, and produces logits for the next token.

### Data Flow for Vanilla
For vanilla decoding, the primary interaction is with the `kLogits` binding. The shape is typically `[batch_size, vocab_size]` for the decode phase [cpp/common/bindingNames.h:71-73]().

**Sources:** [cpp/common/bindingNames.h:69-73](), [cpp/common/trtUtils.h:88-91]()

---

## Multi-Token Prediction (MTP) Decoding

MTP decoding is an advanced strategy where models are configured with multiple output heads or specialized draft modules to predict multiple future tokens simultaneously.

### Configuration Detection
The runtime inspects model and engine configuration JSON objects via `configRevealsSpecDecode` [cpp/common/specDecodeConfigUtils.h:27-44]() to identify MTP and speculative execution flags:
- Top-level flags checked include `"mtp_base"`, `"is_mtp_draft"`, `"mtp_tree_base"`, `"gemma4_mtp_base"`, `"gemma4_mtp_draft"`, and `"shares_target_kv"` [cpp/common/specDecodeConfigUtils.h:29-32]().
- Builder configurations are also inspected for `spec_base` or `spec_draft` settings [cpp/common/specDecodeConfigUtils.h:41-43]().

### MTP Architecture in Code
MTP relies on specific bindings to handle multiple sets of logits or hidden states. The `MTPDecoder` coordinates the extraction of these multiple tokens.

```mermaid
sequenceDiagram
    participant Executor as EngineExecutor
    participant MTP as MTPDecoder
    participant TRT as TensorRT Engine
    participant Sampler
    
    MTP->>Executor: Setup Bindings (kLogits, kOutputHiddenStates)
    Executor->>TRT: executeV3()
    TRT-->>Executor: Return Multiple Logits/Hidden States
    Executor->>MTP: Signal Completion
    
    loop For each predicted token N
        MTP->>Sampler: Sample from Logits[N]
        Sampler-->>MTP: Token ID [N]
    end
    
    MTP-->>Executor: Return Token Sequence
```

### Key Bindings for MTP
- **`kLogits`**: In MTP, this may contain multiple rows per batch item, representing predictions for $t+1, t+2, \dots, t+N$ [cpp/common/bindingNames.h:73]().
- **`kOutputHiddenStates`**: Used if the MTP strategy requires intermediate representations to refine subsequent token predictions [cpp/common/bindingNames.h:80]().
- **`kLastTokenIds`**: Used to specify which positions in the sequence should produce output logits [cpp/common/bindingNames.h:66]().

**Sources:** [cpp/common/bindingNames.h:62-80](), [cpp/common/trtUtils.h:99-103](), [cpp/common/specDecodeConfigUtils.h:27-44]()

---

## RoPE and Rotary Dimension Handling

Both decoders interact with Rotary Positional Embeddings (RoPE). The `getRotaryDim` utility determines the width of the `rope_rotary_cos_sin` cache [cpp/common/ropeUtils.h:27-33]().

### RoPE Variants
The system supports several RoPE configurations via `rope_scaling` JSON objects [cpp/common/ropeUtils.h:52-54]():
- **Standard/Partial RoPE**: Controlled by `partial_rotary_factor` [cpp/common/ropeUtils.h:61-62]().
- **Proportional RoPE**: A variant where the full head dimension is used (`rotaryDim == headDim`) and identity values are materialized for inactive slots [cpp/common/ropeUtils.h:56-59]().

**Sources:** [cpp/common/ropeUtils.h:27-63]()

---

## Performance Optimizations

### CUDA Graph Integration
Both Vanilla and MTP decoders support CUDA Graph capturing via `captureTRTCudaGraph()` [cpp/common/trtUtils.h:90-91](). This is particularly effective for the **Decode Phase** where the execution pattern (grid dimensions, kernel sequences) is identical for every single-token step, allowing the runtime to bypass CPU-side kernel launch overhead.

### Precision Support
The decoders are agnostic to the underlying precision, provided the `Tensor` descriptors match the engine's requirements. The system supports:
- **FP8 KV Cache**: Reducing memory footprint for long-context generation.
- **NVFP4/INT4 Quantization**: Supported through custom plugins like `loadEdgellmPluginLib` [cpp/common/trtUtils.h:56-70]().

**Sources:** [cpp/common/trtUtils.h:56-91](), [cpp/common/tensor.h:68-80]()

---

# Page: EAGLE3 and DFlash Speculative Decoding

# EAGLE3 and DFlash Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



## Purpose and Scope

This document provides a technical deep dive into the speculative decoding implementations within the TensorRT-Edge-LLM codebase, specifically focusing on **EAGLE3** (Extrapolation Algorithm for Greater Language-model Efficiency 3) and **DFlash** with **DDTree**. These strategies accelerate inference by using draft models to generate candidate tokens that are verified in parallel by a base model using specialized tree attention mechanisms.

The implementation leverages high-performance C++ execution, specialized TensorRT optimization profiles, and custom CUDA kernels for tree-based KV cache management and attention. A key component is the integration of **CuTe DSL** for generating highly optimized Flash Attention (FMHA) kernels, alongside configuration parsing utilities in `cpp/common/specDecodeConfigUtils.h`.

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/builder/llmBuilder.cpp:123-134](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:38-50]()

---

## Speculative Decoding Configuration Detection

The runtime and engine building pipelines identify speculative decoding engines and hybrid architectures by inspecting configuration metadata. The utility function `configRevealsSpecDecode` scans top-level JSON configuration fields as well as builder configurations to detect flags such as `eagle_base`, `is_eagle3_draft`, `mtp_base`, `dflash_base`, and `shares_target_kv`.

```cpp
// Configuration detection utility checks top-level spec-decode flags
inline bool configRevealsSpecDecode(nlohmann::json const& config)
{
    // Evaluates flags like eagle_base, is_eagle3_draft, dflash_base, etc.
}
```

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44]()

---

## EAGLE3 Speculative Decoding

EAGLE3 accelerates inference by executing two models in tandem:
1. **Draft Model**: A smaller model that generates multiple speculative token candidates organized in a tree structure (`is_eagle3_draft`).
2. **Base Model**: The primary model that verifies candidates from the draft model in parallel using tree attention (`eagle_base`).

### EAGLE3 Workflow and Code Mapping

Title: EAGLE3 Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        INPUT["Input Tokens"]
        DRAFT["Draft Model Forward"]
        TREE["Tree Construction"]
        BASE["Base Model Verification"]
    end

    subgraph "Code Entity Space"
        CONFIG["configRevealsSpecDecode<br/>cpp/common/specDecodeConfigUtils.h"]
        BUILDER["LLMBuilder::build<br/>cpp/builder/llmBuilder.cpp"]
        DECODER["EagleDecoder<br/>DecodingStrategy"]
        FMHA["CuteDslFMHARunner<br/>cuteDslFMHARunner.h"]
    end

    INPUT --> CONFIG
    CONFIG --> BUILDER
    BUILDER --> DRAFT
    DRAFT --> TREE
    TREE --> BASE
    BASE --> DECODER
    DECODER --> FMHA

    style CONFIG fill:#ffffff
    style BUILDER fill:#ffffff
    style DECODER fill:#ffffff
    style FMHA fill:#ffffff
```

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/builder/llmBuilder.cpp:45-190]()

### Engine Building for EAGLE3
The `LLMBuilder` class handles the creation of these specialized engines. For EAGLE3, the draft model often outputs an expanded hidden state dimension to provide richer information for base model verification.

* **Draft Model**: `mTargetModelOutputHiddenDim` is set to `mHiddenSize * 3`. [cpp/builder/llmBuilder.cpp:206-208]()
* **Base Model**: `mTargetModelOutputHiddenDim` is set to standard `mHiddenSize`. [cpp/builder/llmBuilder.cpp:129-131]()
* **Artifacts**: The `copyEagleFiles()` method ensures the `d2t.safetensors` (Draft-to-Target mapping) is bundled with the engine. [cpp/builder/llmBuilder.cpp:174-177]()

**Sources:** [cpp/builder/llmBuilder.cpp:123-134](), [cpp/builder/llmBuilder.cpp:206-208]()

---

## DFlash and DDTree Decoding

DFlash is a speculative decoding strategy optimized for hybrid models like **Qwen3/Qwen3.5**. It utilizes a **DDTree** (Dynamic Decoding Tree) structure to manage speculative candidates (`dflash_base`, `dflash_tree_base`, `is_dflash_draft`).

### DFlash Specific Components
DFlash introduces specific architectural requirements, particularly regarding Rotary Positional Embeddings (RoPE) and KV cache management.

#### Rotary Dimension and Scaling
DFlash and Qwen3 models often utilize complex RoPE configurations, such as "proportional" RoPE. The `getRotaryDim` function determines the width of the `rope_rotary_cos_sin` cache.
* For `proportional` RoPE, `rotaryDim` equals the full `headDim`. [cpp/common/ropeUtils.h:56-59]()
* Other variants use a `partial_rotary_factor` to shrink the rotated prefix. [cpp/common/ropeUtils.h:61-62]()

#### Optimized FMHA Kernels (CuTe DSL)
DFlash and speculative decoding paths benefit from the `CuteDslFMHARunner`, which provides Blackwell-optimized kernels for LLM prefill and paged KV cache attention.

* **Skip-Softmax (BLASST)**: The runner supports a `skipSoftmaxThresholdLog2` parameter. This dispatches a kernel variant that skips the $P \times V$ GEMM for KV tiles whose contribution is negligible, significantly accelerating speculative verification on long sequences. [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-98]()
* **Paged KV Cache**: The `runPaged` method handles logical descriptors of `[numPages, H_kv, tokensPerPage, D]` mapping to physical `NHD` layouts, optimized for 128-token tile widths. [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:104-115]()

**Sources:** [cpp/common/ropeUtils.h:50-63](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-115]()

---

## C++ Implementation and Data Flow

The `EagleDecoder` and `DFlashDecoder` (implementations of the `DecodingStrategy` interface) manage the runtime execution loop.

### Code Entity Association

Title: Runtime Decoding Strategy Component Architecture

```mermaid
graph LR
    subgraph "C++ Core Space"
        E_EXEC["EngineExecutor"]
        DEC_STRAT["DecodingStrategy<br/>(Interface)"]
        EAGLE_DEC["EagleDecoder"]
        DFLASH_DEC["DFlashDecoder"]
        CUTE_RUNNER["CuteDslFMHARunner"]
    end

    subgraph "Builder Space"
        LLM_BUILD["LLMBuilder"]
        OPT_PROF["OptimizationProfile"]
    end

    LLM_BUILD -->|builds| E_EXEC
    E_EXEC -->|uses| DEC_STRAT
    DEC_STRAT <|-- EAGLE_DEC
    DEC_STRAT <|-- DFLASH_DEC
    
    DFLASH_DEC -->|invokes| CUTE_RUNNER
    
    LLM_BUILD -->|configures| OPT_PROF
    OPT_PROF -->|defines| TREE_SHAPES["Tree Attention Shapes<br/>(max_batch, max_tree_size)"]

    style E_EXEC fill:#ffffff
    style DEC_STRAT fill:#ffffff
    style EAGLE_DEC fill:#ffffff
    style DFLASH_DEC fill:#ffffff
    style CUTE_RUNNER fill:#ffffff
    style LLM_BUILD fill:#ffffff
```

**Sources:** [cpp/builder/llmBuilder.cpp:45-135](), [cpp/builder/llmBuilder.cpp:105-108](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-55]()

### Hidden State Mapping
Speculative decoding involves a "Draft-to-Target" transformation. This is managed via hash utilities to track and cache mapping weights or state transitions.

```cpp
// Example of hash utility usage for composite keys in speculative decoding
template <typename K, typename V>
using HashMap = std::unordered_map<K, V, Hash<K>>;
```
**Sources:** [cpp/common/hashUtils.h:75-76]()

---

## Key Functions and Classes

| Component | File Path | Role / Description |
| :--- | :--- | :--- |
| `configRevealsSpecDecode` | `cpp/common/specDecodeConfigUtils.h` | Scans engine configuration JSON for speculative decoding markers and draft flags. |
| `LLMBuilder` | `cpp/builder/llmBuilder.cpp` | Orchestrates engine serialization, optimization profiles, and draft/base separation. |
| `CuteDslFMHARunner` | `cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h` | Executes optimized CuTe DSL Flash Attention kernels for tree attention and paged KV cache. |
| `getRotaryDim()` | `cpp/common/ropeUtils.h` | Computes RoPE dimensions, supporting proportional scaling for Qwen3/DFlash models. |
| `hashCombine()` | `cpp/common/hashUtils.h` | Generates composite hash keys for draft-to-target mapping structures. |

**Sources:** [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/builder/llmBuilder.cpp:45-190](), [cpp/common/ropeUtils.h:50-63](), [cpp/common/hashUtils.h:40-45](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:68-115]()

---

# Page: DSpark and BlockDiffusion Decoding

# DSpark and BlockDiffusion Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



This page documents the high-performance advanced decoding strategies in TensorRT-Edge-LLM: **DSpark speculative decoding** and **BlockDiffusion non-autoregressive decoding**. These strategies accelerate inference for advanced model architectures like Qwen3 and DiffusionGemma through parallel token generation, tree-based verification, and diffusion-based block generation.

---

## DSpark Speculative Decoding

DSpark is a speculative decoding strategy utilizing a dedicated draft model to generate multiple candidate tokens, which are verified in parallel by the target LLM. It integrates the **DDTree** (Dynamic Decoding Tree) structure for multi-candidate management. Configuration parsing detects DSpark engines via flags such as `dspark_base` and `is_dspark_draft` [cpp/common/specDecodeConfigUtils.h:27-44]().

### Architecture and Data Flow

The DSpark system coordinates candidate generation and verification via C++ components including `DSparkDecoder` and `DSparkDraftModel`.

**DSpark Decoding Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt"]
        Output["Verified Tokens"]
    end

    subgraph "Code Entity Space (edgellmCore)"
        direction TB
        DS_DEC["DSparkDecoder"]
        DS_DRAFT["DSparkDraftModel"]
        DDTREE["DDTree Management"]
        
        Input --> DS_DEC
        DS_DEC -->|1. Request Draft| DS_DRAFT
        DS_DRAFT -->|2. Generate Candidates| DDTREE
        DDTREE -->|3. Speculative Tokens| DS_DEC
        DS_DEC -->|4. Verify with Target Engine| DS_DEC
        DS_DEC -->|5. Accept/Reject| Output
    end
```
Sources: [cpp/common/specDecodeConfigUtils.h:27-44]()

### Key Components

| Class / Utility | Role | Source |
| :--- | :--- | :--- |
| `configRevealsSpecDecode` | Parses engine configuration JSON to detect spec-decoding flags including `dspark_base` and `is_dspark_draft`. | [cpp/common/specDecodeConfigUtils.h:27-44]() |
| `DSparkDecoder` | Implements `DecodingStrategy`, orchestrating the draft model and verifying tree-structured tokens. | [cpp/runtime/decoding/dsparkDecoder.h]() |
| `DSparkDraftModel` | Manages the lightweight draft engine for speculative token sequence generation. | [cpp/runtime/decoding/dsparkDraftModel.h]() |
| `CuteDslFMHARunner` | Provides underlying CUDA kernels for tree attention during verification. | [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]() |

Sources: [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/runtime/decoding/dsparkDecoder.cpp](), [cpp/runtime/decoding/dsparkDraftModel.cpp](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]()

---

## BlockDiffusion Decoding

BlockDiffusion is a non-autoregressive decoding strategy implemented for models such as `DiffusionGemma`. Instead of predicting tokens one-by-one, BlockDiffusion generates a block of tokens simultaneously via a diffusion process in token embedding space.

### System Mapping

The logical diffusion process maps to runtime C++ classes and kernel runners as illustrated below.

**BlockDiffusion Code Entity Map**
```mermaid
graph LR
    subgraph "Logic Space"
        DiffProc["Diffusion Process"]
        Backbone["Backbone Forward"]
        BlockGen["Block Generation"]
    end

    subgraph "Code Entity Space"
        BDD["BlockDiffusionDecoder"]
        DGB["DiffusionGemmaBackbone"]
        FMHA["CuteDslFMHAV2Runner"]
    end

    DiffProc --- BDD
    Backbone --- DGB
    BlockGen --- FMHA
    
    BDD -->|Uses| DGB
    DGB -->|Executes Kernels| FMHA
```
Sources: [cpp/runtime/decoding/blockDiffusionDecoder.cpp]()

### Implementation Details

*   **BlockDiffusionDecoder**: Manages iterative refinement, handling transitions from noise to discrete tokens across diffusion steps [cpp/runtime/decoding/blockDiffusionDecoder.cpp]().
*   **DiffusionGemmaBackbone**: Specialized backbone implementation supporting diffusion model requirements, including temporal embeddings and block-parallel processing.
*   **Attention Kernels**: Utilizes `CuteDslFMHAV2Runner` for context attention supporting sliding-causal and vision-block masks [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:45-51]().

### Kernel Support for BlockDiffusion
`CuteDslFMHAV2Runner` provides mask types for non-standard attention patterns:
*   `kCAUSAL`: Standard autoregressive masking.
*   `kSLIDING_CAUSAL`: Long-context diffusion.
*   `kVISION_BLOCK`: Gemma4 vision-block attention [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:109-112]().

Sources: [cpp/runtime/decoding/blockDiffusionDecoder.cpp](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:45-51](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:88-106]()

---

## Comparison of Advanced Decoding Strategies

| Feature | DSpark | BlockDiffusion |
| :--- | :--- | :--- |
| **Strategy Type** | Speculative (Autoregressive Verification) | Non-Autoregressive (Diffusion) |
| **Model Compatibility** | Qwen3, DSpark-compatible hybrids | DiffusionGemma |
| **Parallelism** | Tree-based candidate verification | Block-wide token generation |
| **Key Kernel** | `CuteDslFMHARunner` (Tree Attention) | `CuteDslFMHAV2Runner` (Vision Block) |
| **Configuration Detection** | `configRevealsSpecDecode` (`dspark_base`) | Backbone configuration |

Sources: [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:106-110](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:127-131]()

---

# Page: Multimodal Support

# Multimodal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/miniaudio/miniaudio.h](3rdParty/miniaudio/miniaudio.h)
- [3rdParty/stb/stb_image.h](3rdParty/stb/stb_image.h)

</details>



## Purpose and Scope

This document describes the high-level multimodal capabilities of TensorRT-Edge-LLM (`cpp/multimodal`), which coordinate vision-language models (VLMs) and audio-language models across edge devices. The runtime separates non-text feature extraction via dedicated encoder engines from autoregressive generation inside the core language model engine. 

For a complete list of supported architectures, see [Supported Multimodal Models](#7.2.1). For details on Vision Transformer (ViT) internals, FP8 quantization, and embedding fusion, see [Vision Transformer Integration](#7.2.2).

**Sources:** [cpp/builder/visualBuilder.cpp:162-212](), [cpp/builder/visualBuilder.h:35-37]()

## Multimodal Architecture Overview

The end-to-end multimodal pipeline manages distinct input modalities through dedicated preprocessing blocks and C++ encoder execution classes before feeding unified embeddings into `edgellmCore` execution loops.

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["ImageInput<br/>(Raw Pixels)"]
        AUD["AudioInput<br/>(Mel Spectrogram/PCM)"]
        TXT["TextTokens<br/>(Token IDs)"]
    end
    
    subgraph "Encoder Engines"
        VIT_ENGINE["VisualBuilder::build<br/>(visual.engine)"]
        AUD_ENGINE["AudioBuilder::build<br/>(audio.engine)"]
    end
    
    subgraph "Model-Specific Processing"
        QWEN_PROC["Qwen-VL Spatial<br/>(VisualBuilder)"]
        PHI4_PROC["Phi-4-MM Grid<br/>(VisualBuilder)"]
        GEMMA4_PROC["Gemma4 Ragged<br/>(VisualBuilder)"]
        RADIO_PROC["Nemotron RADIO<br/>(VisualBuilder)"]
    end
    
    subgraph "Fusion Layer"
        CONCAT["Embedding Concatenation<br/>(cpp/multimodal)"]
        DEEPSTACK["Deepstack Template Fusion<br/>(cpp/builder/visualBuilder.cpp)"]
    end
    
    subgraph "LLM Engine execution"
        LLM_INPUT["binding_names::kImageEmbeds<br/>binding_names::kAudioEmbeds"]
        ATTENTION["AttentionPlugin /<br/>Gemma4AudioAttentionPlugin"]
        DECODER["EngineExecutor / Decoder Layers"]
    end
    
    IMG --> VIT_ENGINE
    AUD --> AUD_ENGINE
    
    VIT_ENGINE --> QWEN_PROC
    VIT_ENGINE --> PHI4_PROC
    VIT_ENGINE --> GEMMA4_PROC
    VIT_ENGINE --> RADIO_PROC
    
    QWEN_PROC --> CONCAT
    PHI4_PROC --> CONCAT
    GEMMA4_PROC --> CONCAT
    RADIO_PROC --> CONCAT
    
    QWEN_PROC --> DEEPSTACK
    
    TXT --> LLM_INPUT
    CONCAT --> LLM_INPUT
    DEEPSTACK --> LLM_INPUT
    
    LLM_INPUT --> ATTENTION
    ATTENTION --> DECODER
```

**Diagram: End-to-End Multimodal Pipeline**

**Sources:** [cpp/builder/visualBuilder.cpp:41-131](), [cpp/builder/audioBuilder.cpp:43-132](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:44-71]()

## Vision and Audio Processing Engines

TensorRT-Edge-LLM relies on specialized builder classes located in `cpp/builder` to compile modality-specific ONNX models into high-performance TensorRT execution artifacts.

### VisualBuilder Integration

The `VisualBuilder` class [cpp/builder/visualBuilder.h:99-170]() handles the configuration, optimization profile construction, and serialization of vision transformer engines (`visual.engine`). 

```mermaid
graph TD
    CONFIG["config.json"]
    VISION_CHECK{"Contains<br/>vision_config?"}
    TOP_CHECK{"Contains<br/>model_type?"}
    
    QWEN_TYPE["multimodal::ModelType::QWEN2_VL<br/>multimodal::ModelType::QWEN2_5_VL<br/>multimodal::ModelType::QWEN3_VL"]
    PHI4_TYPE["multimodal::ModelType::PHI4MM"]
    GEMMA4_TYPE["multimodal::ModelType::GEMMA4_UNIFIED_VISION"]
    RADIO_TYPE["multimodal::ModelType::NEMOTRON_OMNI_VISION_ENCODER"]
    
    CONFIG --> VISION_CHECK
    VISION_CHECK -->|Yes| VISION_MODEL_TYPE["vision_config.model_type"]
    VISION_CHECK -->|No| TOP_CHECK
    
    VISION_MODEL_TYPE --> QWEN_TYPE
    
    TOP_CHECK -->|Yes| TOP_MODEL_TYPE["model_type"]
    
    TOP_MODEL_TYPE --> PHI4_TYPE
    TOP_MODEL_TYPE --> GEMMA4_TYPE
    TOP_MODEL_TYPE --> RADIO_TYPE
```

**Diagram: Model Type Detection Logic**

* **Configuration Parsing:** Read via `parseConfig()` [cpp/builder/visualBuilder.cpp:133-255]().
* **Optimization Profiles:** Generated through architecture-specific setup routines like `setupQwenViTProfile()` [cpp/builder/visualBuilder.cpp:304-365]() and `setupGemma4ViTProfile()` [cpp/builder/visualBuilder.cpp:425-467]().

For deeper details regarding individual architectures, see [Supported Multimodal Models](#7.2.1) and [Vision Transformer Integration](#7.2.2).

**Sources:** [cpp/builder/visualBuilder.cpp:33-131](), [cpp/builder/visualBuilder.h:99-170]()

### Audio Processing and Attention Kernels

Audio-language workflows (such as Qwen3-ASR or Gemma 4 audio support) use `AudioBuilder` [cpp/builder/audioBuilder.h:40-85]() to construct `audio.engine` artifacts. At runtime, specialized CUDA kernels implement audio-encoder attention blocks.

* **Kernel Execution:** Functions like `gemma4AudioAttentionForward` [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:69-71]() execute fused chunked local attention.
* **Scaling and Soft-Cap:** Implements per-dimension learned query scaling and `tanh` soft-capping directly inside CUDA code [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:26-39]().

For a full listing of supported audio models, see [Supported Multimodal Models](#7.2.1).

**Sources:** [cpp/builder/audioBuilder.cpp:43-132](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:19-59](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:36-71]()

## Multimodal Fusion and Artifacts

Modality fusion combines external representations (image patches or audio frames) with standard text token embeddings before passing them into decoder layers. Standard embedding concatenation handles most architectures, while advanced models like Qwen3-VL employ Deepstack template fusion.

| Artifact File | Builder Class | Target Modality / Model Family |
|--------------|----------------|---------------------------------|
| `visual.engine` | `VisualBuilder` [cpp/builder/visualBuilder.h:99-170]() | Vision Transformers (Qwen-VL, Phi-4-MM, InternVL) |
| `audio.engine` | `AudioBuilder` [cpp/builder/audioBuilder.h:40-85]() | Audio Encoders (Qwen3-ASR, Nemotron-Omni) |
| `phi4mm_gn_proj.safetensors` | `VisualBuilder` [cpp/builder/visualBuilder.cpp:101-115]() | Grid Newline projection weights for Phi-4-MM |

For implementation specifics on ViT execution, embedding fusion, and optimization passes, refer to [Vision Transformer Integration](#7.2.2).

**Sources:** [cpp/builder/visualBuilder.cpp:101-122](), [cpp/builder/audioBuilder.cpp:119-123]()

---

# Page: Supported Multimodal Models

# Supported Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the multimodal models currently supported by TensorRT-Edge-LLM, including Vision-Language Models (VLMs), Audio-Language Models, and Audio-to-Audio models. These models enable the processing of visual or auditory data in conjunction with text, or direct audio-to-audio translation and synthesis.

The documentation covers architectural details, configuration requirements, and engine building specifics for each supported model family, including Qwen-VL, Qwen2.5-VL, Phi-4-Multimodal, InternVL3/3.5, Nemotron-Omni, Gemma4 unified multimodal, Cosmos3-Omni, muse_glimmer, and Qwen3 audio variants.

Sources: [cpp/builder/audioBuilder.cpp:89-204](), [cpp/builder/audioBuilder.h:80-103]()

## Overview

TensorRT-Edge-LLM provides a modular framework for building multimodal engines. The system uses specialized builder classes to handle different modalities:
- `VisualBuilder`: Creates optimized TensorRT engines for vision transformers (ViT) and encoders.
- `AudioBuilder`: Creates optimized engines for audio encoders and speech synthesis (`Code2Wav`) components.
- `LLMBuilder`: Handles the standard language model component, which fuses modality embeddings with text tokens.

Sources: [cpp/builder/audioBuilder.cpp:89-204](), [cpp/builder/audioBuilder.h:80-103]()

## Supported Model Families

The following table summarizes the supported multimodal models and their key characteristics:

| Modality | Model Family | Variants | Input Format | Special Requirements |
| :--- | :--- | :--- | :--- | :--- |
| **Vision** | **Qwen-VL** | Qwen2-VL, Qwen2.5-VL, Qwen3-VL | Dynamic HW patches | 2D RoPE, window attention |
| **Vision** | **InternVL** | InternVL3, InternVL3.5 | Fixed 256-token blocks | Multiples of 256 tokens |
| **Vision** | **Phi-4-MM** | Phi-4-Multimodal | Fixed crop (448×448) | GN projection weights |
| **Vision** | **Nemotron** | Nemotron-Omni | Fixed image size | RADIO encoder |
| **Vision** | **Gemma4** | Gemma4 Unified | Framed-PCM/Images | Unified vision-audio builder |
| **Vision** | **Cosmos3** | Cosmos3-Omni, muse_glimmer | High-res patches | High-resolution ViT runner |
| **Audio** | **Qwen3-ASR** | Qwen3-Omni-ASR | Mel-spectrogram | Audio encoder engine |
| **Audio** | **Qwen3-TTS** | Qwen3-Omni-Code2Wav | Audio codes | Code2Wav engine |
| **Audio** | **Qwen3-Omni** | Qwen3-Omni | Full duplex audio | Audio encoder + Code2Wav |
| **Audio** | **Gemma4-Audio**| Gemma4 Unified | Framed-PCM | `Gemma4AudioAttentionPlugin` |
| **Audio** | **Nemotron-ASR**| Nemotron-3.5-ASR | Mel-spectrogram | RNN-T transcription runtime |

Sources: [cpp/builder/audioBuilder.h:126-131](), [cpp/builder/audioBuilder.cpp:128-147](), [cpp/kernels/audioAttentionKernels/README.md:1-9]()

## Vision-Language Models (VLMs)

### Model Type Detection

The `VisualBuilder` determines the model type from `config.json`. It looks for `vision_config.model_type` or a top-level `model_type` key to dispatch to the correct optimization profile.

```mermaid
graph TD
    ConfigParse["VisualBuilder::parseConfig()"]
    CheckVisionConfig{"Contains<br/>vision_config?"}
    CheckModelType{"Contains<br/>vision_config.model_type?"}
    CheckTopLevel{"Contains<br/>top-level model_type?"}
    ReadVisionType["Read vision_config.model_type"]
    ReadTopType["Read top-level model_type"]
    Convert["multimodal::stringToModelType()"]
    
    ConfigParse --> CheckVisionConfig
    CheckVisionConfig -->|Yes| CheckModelType
    CheckVisionConfig -->|No| CheckTopLevel
    CheckModelType -->|Yes| ReadVisionType
    CheckModelType -->|No| CheckTopLevel
    CheckTopLevel -->|Yes| ReadTopType
    ReadVisionType --> Convert
    ReadTopType --> Convert
```
Sources: [cpp/builder/audioBuilder.cpp:89-204]()

## Audio Models

The `AudioBuilder` supports three primary audio tasks: encoding for speech recognition (ASR), synthesis (`Code2Wav`), and unified multimodal processing for Gemma4.

### Audio Build Types

The builder determines the `AudioBuildType` based on the configuration keys present in the model's `config.json`:
- **AUDIO_ENCODER**: Triggered by `audio_config` or `sound_config`. Used for Qwen3-Omni-ASR, Nemotron-Omni, and Nemotron-3.5-ASR.
- **CODE2WAV**: Triggered by `code2wav_config`. Used for Qwen3-Omni-TTS.

Sources: [cpp/builder/audioBuilder.h:66-71](), [cpp/builder/audioBuilder.cpp:128-147]()

### Audio Pipeline Architecture

The diagram below maps natural language processing phases to the actual code entities within `AudioBuilder::build()` and configuration parser methods.

```mermaid
graph TB
    Start["AudioBuilder::build()"]
    Parse["AudioBuilder::parseConfig()"]
    CheckASR{"Has audio_config<br/>or sound_config?"}
    CheckTTS{"Has code2wav_config?"}
    
    SetASR["mBuildType = AUDIO_ENCODER"]
    SetTTS["mBuildType = CODE2WAV"]
    
    ProfileASR["AudioBuilder::setupAudioEncoderProfile()"]
    ProfileTTS["AudioBuilder::setupCode2WavProfile()"]
    
    Serialize["buildAndSerializeEngine()"]
    
    Start --> Parse
    Parse --> CheckASR
    CheckASR -->|Yes| SetASR
    CheckASR -->|No| CheckTTS
    CheckTTS -->|Yes| SetTTS
    
    SetASR --> ProfileASR
    SetTTS --> ProfileTTS
    
    ProfileASR --> Serialize
    ProfileTTS --> Serialize
```
Sources: [cpp/builder/audioBuilder.cpp:97-213](), [cpp/builder/audioBuilder.cpp:160-178]()

### Gemma4 Audio Attention

Gemma4 unified models utilize a specialized attention mechanism for audio processing. This is implemented via a fused CUDA kernel `trt_edgellm::kernel::gemma4AudioAttentionForward` that handles scaling, content scoring, relative-position scoring (Transformer-XL style), soft-capping, and masking.

**Key Kernel Operations:**
1. **Scaling**: Per-dim learned query scale (`softplus(gamma)`) and fixed key scale (`ln(1+e) / ln2`).
2. **Relative-position score**: `Q.Pᵀ` then Transformer-XL blocked shift (`rel_shift`).
3. **Soft-cap**: `S = cap * tanh( (AC + BD) / cap )` with a default cap of 50.
4. **Local-causal Masking**: Enforced within the fused kernel using a 24-slot K/V context gather.

The kernel is specialized for the Gemma 4 audio configuration: `chunkSize=12`, `leftHorizon=12`, `contextSize=24`, `relPosLen=13`, and `headDim=128`. It supports `fp16`, `bf16`, and `fp32` data types.

Sources: [cpp/kernels/audioAttentionKernels/README.md:5-21](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:21-59](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:36-42]()

### Audio Implementation Detail: Gemma4 Attention Data Flow

```mermaid
graph LR
    subgraph "Gemma4AudioAttention Kernel Space"
        qRaw["qRaw [B,S,H,D]"]
        kRaw["kRaw [B,S,H,D]"]
        vRaw["v [B,S,H,D]"]
        gamma["gamma [D]"]
        relKey["relKey [P,H,D]"]
        
        Scaling["1. Scaling (softplus)"]
        ContentScore["2. Content Score (Q.K)"]
        RelScore["3. RelPos Score (Q.P)"]
        RelShift["4. Rel Shift Index Map"]
        SoftCap["5. Tanh Soft-Cap"]
        Softmax["6. FP32 Softmax"]
        ValueMix["7. Value Mix (A.V)"]
        
        Out["out [B,S,H,D]"]
    end
    
    qRaw --> Scaling
    gamma --> Scaling
    Scaling --> ContentScore
    kRaw --> ContentScore
    Scaling --> RelScore
    relKey --> RelScore
    RelScore --> RelShift
    ContentScore --> SoftCap
    RelShift --> SoftCap
    SoftCap --> Softmax
    Softmax --> ValueMix
    vRaw --> ValueMix
    ValueMix --> Out
```
Sources: [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:21-49](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:60-71]()

### Configuration Parameters

| Parameter | Component | Purpose |
| :--- | :--- | :--- |
| `min_time_steps` | Audio Encoder | Minimum mel-spectrogram time steps (default: 100) |
| `max_time_steps` | Audio Encoder | Maximum mel-spectrogram time steps (default: 6000) |
| `use_trt_native_audio_attn` | Audio Encoder | Whether to use TRT IAttention instead of custom plugins |
| `min_code_len` | Code2Wav | Minimum audio code sequence length (default: 1) |
| `max_code_len` | Code2Wav | Maximum audio code sequence length (default: 2000) |
| `chunkSize` | Gemma4 Audio | Query block size (default: 12) |
| `leftHorizon` | Gemma4 Audio | Effective left context (default: 12) |

Sources: [cpp/builder/audioBuilder.h:42-49](), [cpp/builder/audioBuilder.cpp:33-44](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:38-41]()

## Audio Engine Building Flow

The `AudioBuilder::build()` method orchestrates the creation of the audio engine, including specialized profile setup for different architectures like Nemotron-Omni (Parakeet) and Qwen3-Omni.

```mermaid
graph LR
    subgraph "AudioBuilder Class"
        Build["AudioBuilder::build()"]
        Parse["AudioBuilder::parseConfig()"]
        Profile["setupAudioEncoderProfile()"]
    end
    
    subgraph "Specialized Profiles"
        Qwen3["setupQwen3OmniAudioEncoderProfile()"]
        Nemotron["setupNemotronOmniAudioEncoderProfile()"]
        Gemma4["setupGemma4AudioEncoderProfile()"]
    end
    
    Build --> Parse
    Build --> Profile
    Profile --> Qwen3
    Profile --> Nemotron
    Profile --> Gemma4
```
Sources: [cpp/builder/audioBuilder.cpp:139-158](), [cpp/builder/audioBuilder.h:142-157]()

## Multimodal Input Binding Names

Consistent naming is used across the C++ core and builders to identify multimodal tensors:

| Name | Code Entity |
| :--- | :--- |
| `audio_input` | `binding_names::kAudioInput` |
| `audio_embeds` | `binding_names::kAudioEmbeds` |
| `code_input` | `binding_names::kCodeInput` |
| `mel_bins` | `binding_names::kMelBins` |
| `input_features` | `binding_names::kInputFeatures` |

Sources: [cpp/builder/audioBuilder.cpp:20](), [cpp/builder/audioBuilder.h:37]()

---

# Page: Vision Transformer Integration

# Vision Transformer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/stb/stb_image_resize2.h](3rdParty/stb/stb_image_resize2.h)
- [cpp/builder/visualBuilder.cpp](cpp/builder/visualBuilder.cpp)

</details>



## Purpose and Scope

This page documents the Vision Transformer (ViT) integration system in TensorRT-Edge-LLM, which enables Vision-Language Model (VLM) support. The ViT component processes image inputs and generates embeddings that are subsequently fused with text embeddings in the LLM backbone. This page covers the `VisualBuilder` class, optimization profile configurations for different ViT architectures (including Qwen, InternVL, Phi-4-MM, Nemotron-Omni, Gemma4, and Cosmos3), FP8 quantization workflows, embedding fusion mechanisms, and the family of `ViTRunner` execution classes.

For information about multimodal model support and embedding fusion strategies, see [Multimodal Support](7.2). For details on the LLM backbone integration, see [Supported Multimodal Models](7.2.1).

Sources: [cpp/builder/visualBuilder.cpp:1-43]()

---

## Overview and Data Flow

Vision Transformer integration follows a two-stage deployment model: first, the ViT component is built into a separate TensorRT engine using `VisualBuilder`, then at inference time, specialized `ViTRunner` subclasses process preprocessed images to produce token embeddings that are fed into the LLM engine.

```mermaid
graph TB
    subgraph "Natural Language Space"
        IMG["Raw Image Input"]
        PREPROC["Image Preprocessing & Resizing"]
        VIT_ENGINE["Visual TensorRT Engine<br/>visual.engine"]
        EMBEDS["Image Embeddings"]
    end
    
    subgraph "Code Entity Space (C++)"
        BUILDER["builder::VisualBuilder<br/>(cpp/builder/visualBuilder.cpp)"]
        RUNNER_BASE["multimodal::ViTRunner<br/>(cpp/multimodal/viTRunner.h)"]
        QWEN_RUNNER["multimodal::QwenViTRunner<br/>(cpp/multimodal/qwenViTRunner.h)"]
        INTERN_RUNNER["multimodal::InternViTRunner<br/>(cpp/multimodal/internViTRunner.h)"]
        GEMMA_RUNNER["multimodal::Gemma4ViTRunner<br/>(cpp/multimodal/gemma4ViTRunner.h)"]
        COSMOS_RUNNER["multimodal::Cosmos3EdgeViTRunner<br/>(cpp/multimodal/cosmos3EdgeViTRunner.h)"]
    end
    
    IMG --> PREPROC
    PREPROC --> RUNNER_BASE
    BUILDER -- "Serializes" --> VIT_ENGINE
    VIT_ENGINE -.-> RUNNER_BASE
    RUNNER_BASE --> EMBEDS
    
    RUNNER_BASE -.-> QWEN_RUNNER
    RUNNER_BASE -.-> INTERN_RUNNER
    RUNNER_BASE -.-> GEMMA_RUNNER
    RUNNER_BASE -.-> COSMOS_RUNNER
```

Sources: [cpp/builder/visualBuilder.cpp:44-148]()

---

## VisualBuilder Class and Architecture

The `VisualBuilder` class handles the parsing of vision-specific ONNX models, compilation flags, weight file dependencies, and TensorRT optimization profiles.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CFG_PARSER["Configuration Parser"]
        NET_BUILDER["TensorRT Network Constructor"]
        PROFILE_SETUP["Optimization Profile Setup"]
    end
    
    subgraph "Code Entity Space (C++)"
        VISUAL_BUILDER["builder::VisualBuilder<br/>(cpp/builder/visualBuilder.h)"]
        BUILD_METHOD["builder::VisualBuilder::build<br/>(cpp/builder/visualBuilder.cpp)"]
        PARSE_METHOD["builder::VisualBuilder::parseConfig<br/>(cpp/builder/visualBuilder.cpp)"]
        WEIGHT_COPY["file_io::copyFile<br/>(cpp/common/fileUtils.h)"]
    end
    
    VISUAL_BUILDER --> BUILD_METHOD
    BUILD_METHOD --> PARSE_METHOD
    PARSE_METHOD --> CFG_PARSER
    BUILD_METHOD --> NET_BUILDER
    BUILD_METHOD --> PROFILE_SETUP
    BUILD_METHOD --> WEIGHT_COPY
```

Sources: [cpp/builder/visualBuilder.h:36-167](), [cpp/builder/visualBuilder.cpp:44-148]()

---

## ViTRunner Implementation Family

The `ViTRunner` hierarchy manages the execution lifecycle of vision models at runtime, binding tensor memory and handling modality-specific pre-processing and embedding extractions.

### Base and Specialized Runners
- `ViTRunner`: Base execution interface for vision transformer inference [cpp/builder/visualBuilder.h:36-43]().
- `QwenViTRunner`: Handles dynamic spatial resolution and rotary position embeddings for Qwen-VL.
- `InternViTRunner`: Manages tiled block processing for InternVL models.
- `Gemma4ViTRunner`: Executes unified multimodal budgeting for Gemma4.
- `Cosmos3EdgeViTRunner`: Manages specialized encoders for multimodal reasoning pipelines.

Sources: [cpp/builder/visualBuilder.cpp:150-205]()

---

## Optimization Profile Configuration

The `VisualBuilder` configures dynamic shape profiles depending on the target architecture to accommodate variable image token counts and tile sizes.

| Model Family | Primary Dynamic Dimension | Profile Management Function |
|--------------|---------------------------|-----------------------------|
| Qwen ViT | `HW` (flattened tokens) | `setupQwenViTProfile` |
| InternVL / Phi-4-MM | `num_blocks` | `setupInternPhi4ViTProfile` |
| Nemotron-Omni | `num_tiles` | `setupNemotronOmniViTProfile` |
| Gemma4 | `num_images` / `num_tokens` | `setupGemma4ViTProfile` |
| Cosmos3 | `num_tokens` | `setupCosmos3ViTProfile` |

For InternVL and Phi-4-MM models, block counts are derived from token limits:
- `minBlocks = minImageTokens / 256` [cpp/builder/visualBuilder.cpp:337]()
- `maxBlocks = maxImageTokens / 256` [cpp/builder/visualBuilder.cpp:339]()

Sources: [cpp/builder/visualBuilder.cpp:217-252](), [cpp/builder/visualBuilder.cpp:327-356]()

---

## FP8 Quantization and Embedding Fusion

### FP8 Quantization for Vision Models
Vision Transformers support FP8 quantization to reduce memory overhead and accelerate tensor throughput. When quantization configurations are exported via the Python pipeline, the underlying TensorRT engine parses FP8 weights and activations. When `profilingDetailed` is enabled in `VisualBuilderConfig`, the builder assigns `nvinfer1::ProfilingVerbosity::kDETAILED` to analyze layer-wise latencies of quantized primitives [cpp/builder/visualBuilder.cpp:89-93]().

### Embedding Fusion
Once the `visual.engine` executes on an image input, the resulting feature embeddings `[N, hidden_size]` are passed to the multimodal processing stage. These embeddings replace placeholder sentinel tokens in the text sequence, achieving seamless embedding fusion before entering the core LLM execution engine.

Sources: [cpp/builder/visualBuilder.cpp:89-93]()

---

## Build Process Flow and Configuration Files

The `VisualBuilder::build()` pipeline executes the following sequence:
1. **Plugin Loading**: Invokes `loadEdgellmPluginLib()` to register vision-specific custom operations [cpp/builder/visualBuilder.cpp:47]().
2. **Configuration Parsing**: Reads `config.json` to determine model type (`mModelType`) and resolution properties [cpp/builder/visualBuilder.cpp:50-53]().
3. **Compilation Workarounds**: Applies specialized compilation flags (`lunowudFlags`) to fuse projections safely [cpp/builder/visualBuilder.cpp:58-62]().
4. **Network Creation & Parsing**: Constructs the TensorRT builder and parses `model.onnx` [cpp/builder/visualBuilder.cpp:65-77]().
5. **Optimization Profile Setup**: Configures dynamic dimensions [cpp/builder/visualBuilder.cpp:96-99]().
6. **Weight File Staging**: Copies model-specific weight files (such as `phi4mm_gn_proj.safetensors` or `nemotron_omni_embedder.safetensors`) into the target engine directory [cpp/builder/visualBuilder.cpp:114-132]().
7. **Serialization**: Serializes and saves `visual.engine` alongside metadata [cpp/builder/visualBuilder.cpp:135-146]().

Sources: [cpp/builder/visualBuilder.cpp:44-148]()

---

# Page: Precision and Quantization

# Precision and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level guide to the precision types and quantization strategies supported by TensorRT-Edge-LLM. It covers the quantization pipeline, supported formats (FP16, FP8, NVFP4, INT4), and the integration between Python-based quantization tools and the C++ engine building process.

This is a parent page. For detailed technical specifications of each quantization format (including FP16, FP8, NVFP4, and INT4/GPTQ/AWQ with MoE support), see [Quantization Options](#7.3.1). For advanced optimizations like `lm_head` quantization, vocab reduction, FP8 KV cache, and named per-modality calibration datasets, see [Component-Specific Quantization](#7.3.2).

Sources: [cpp/builder/llmBuilder.cpp:141-142](), [cpp/common/trtUtils.h:186-203]()

---

## Overview

TensorRT-Edge-LLM balances model accuracy, inference speed, and memory footprint on edge devices through a variety of precision formats. The system supports:

- **FP16/BF16**: Standard 16-bit floating-point formats used as baselines.
- **FP8**: 8-bit floating-point (E4M3), providing ~2x memory reduction on supported architectures.
- **NVFP4**: NVIDIA 4-bit floating-point format for aggressive optimization on SM 120+ platforms (such as Jetson AGX Thor).
- **INT4 (GPTQ/AWQ)**: 4-bit integer quantization for maximum compression, including specialized support for Mixture-of-Experts (MoE) models.

Quantization metadata is preserved during the ONNX export phase and subsequently consumed by `LLMBuilder` to generate optimized TensorRT engines.

Sources: [cpp/builder/llmBuilder.cpp:37-77](), [cpp/common/trtUtils.h:186-203]()

---

## Quantization Pipeline

The quantization process is a multi-stage workflow starting from HuggingFace checkpoints and ending with a serialized TensorRT engine executed by the runtime.

### End-to-End Precision Flow

```mermaid
graph TB
    subgraph "Python Export Layer (llm_loader / legacy)"
        HF["HuggingFace Checkpoint<br/>(BF16/FP32)"]
        QUANT["Quantization Tooling<br/>(AWQ/GPTQ/FP8 Calib)"]
        ONNX["ONNX Export<br/>(tensorrt-edgellm-export-llm)"]
    end
    
    subgraph "C++ Build Layer (edgellmBuilder)"
        BUILDER["LLMBuilder<br/>(cpp/builder/llmBuilder.cpp)"]
        WORKAROUNDS["applyCompileWorkarounds<br/>(cpp/builder/builderUtils.cpp)"]
        ENGINE["TensorRT Engine<br/>(.engine)"]
    end
    
    subgraph "C++ Runtime (edgellmCore)"
        RUNTIME["EngineExecutor<br/>(Runtime Inference)"]
    end
    
    HF --> QUANT
    QUANT --> ONNX
    ONNX --> BUILDER
    BUILDER --> WORKAROUNDS
    WORKAROUNDS --> ENGINE
    ENGINE --> RUNTIME

    style BUILDER stroke-width:2px
    style WORKAROUNDS stroke-width:2px
```

**Diagram: Precision Lifecycle** - Maps the high-level Python quantization and export flow to the C++ compilation entities (`LLMBuilder`, `applyCompileWorkarounds`) and runtime execution (`EngineExecutor`).

Sources: [cpp/builder/builderUtils.cpp:52-86](), [cpp/builder/llmBuilder.cpp:37-77]()

---

## Supported Precision Types

The C++ builder and runtime map high-level quantization choices to specific TensorRT `nvinfer1::DataType` values and environment configurations.

| Precision | Bit-Width | Primary Use Case | TRT Data Type |
|-----------|-----------|------------------|---------------|
| **FP16** | 16-bit | Baseline for most edge GPUs | `kHALF` |
| **BF16** | 16-bit | Training parity (Orin/Thor) | `kBF16` |
| **FP8** | 8-bit | SM 89+ (Orin) optimization | `kFP8` |
| **NVFP4** | 4-bit | SM 120+ (Thor) optimization | `kFP4` |
| **INT4** | 4-bit | GPTQ/AWQ Compression | Plugin-based |

### Hardware-Specific Workarounds
During the engine build process, `applyCompileWorkarounds` in `builderUtils.cpp` manages environment variables and compiler options to handle precision-specific compiler behavior, such as disabling dual-GEMM fusion for NVFP4 on specific SM versions.

For detailed breakdown of precision formats, calibration pipelines, and options, see [Quantization Options](#7.3.1).

Sources: [cpp/builder/builderUtils.cpp:60-75](), [cpp/common/trtUtils.h:186-203]()

---

## Component-Specific Precision

TensorRT-Edge-LLM allows for heterogeneous precision within a single model. This is critical for maintaining accuracy while reducing the footprint of the largest components.

```mermaid
graph LR
    subgraph "Model Components"
        direction TB
        COMP1["Transformer Blocks<br/>(NVFP4 / INT4)"]
        COMP2["KV Cache<br/>(FP8 / FP16)"]
        COMP3["lm_head<br/>(FP8 / NVFP4)"]
    end

    subgraph "C++ Implementation"
        direction TB
        ENTITY1["AttentionPlugin<br/>(cpp/plugins/attentionPlugin)"]
        ENTITY2["LLMBuilder::build<br/>(cpp/builder/llmBuilder.cpp)"]
    end

    COMP1 --- ENTITY1
    COMP2 --- ENTITY1
    COMP3 --- ENTITY2
```

**Diagram: Component-to-Code Mapping** - Associates specific model components with the C++ entities (`AttentionPlugin`, `LLMBuilder::build`) that handle their precision settings.

### Key Optimization Areas
- **`lm_head` Quantization**: The final projection layer can be quantized independently to reduce memory spikes during vocabulary prediction.
- **KV Cache Precision**: The `AttentionPlugin` supports FP8 KV caching to double the effective context length on memory-constrained devices.
- **Vocab Reduction**: The builder can optimize the vocabulary size based on the model configuration to reduce the `lm_head` weight matrix.

For details on configuring these component-specific settings, see [Component-Specific Quantization](#7.3.2).

Sources: [cpp/builder/llmBuilder.cpp:179-182](), [cpp/builder/builderUtils.h:35-38]()

---

## Code Entity Reference

| Code Entity | Location | Role |
|-------------|----------|------|
| `applyCompileWorkarounds` | [cpp/builder/builderUtils.cpp:52]() | Configures TRT compiler flags for FP4/FP8 |
| `LLMBuilder` | [cpp/builder/llmBuilder.cpp:37]() | Orchestrates the build with precision metadata |
| `createBuilderConfig` | [cpp/builder/builderUtils.cpp:95]() | Initializes TRT builder with optimization flags |
| `getDataTypeString` | [cpp/common/trtUtils.h:186]() | Utility for logging precision types |

For detailed implementation guides, see the child pages:
- [Quantization Options](#7.3.1)
- [Component-Specific Quantization](#7.3.2)

Sources: [cpp/builder/builderUtils.cpp:52-111](), [cpp/builder/llmBuilder.cpp:37-189]()

---

# Page: Quantization Options

# Quantization Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the quantization precision types supported by TensorRT-Edge-LLM and their usage in the model deployment workflow. Quantization reduces model weight precision to achieve smaller memory footprints and faster inference on edge devices. This document covers FP16, FP8, NVFP4, and INT4/INT4_GPTQ/INT4_AWQ quantization methods, including support for **Gemma 4 26B-A4B INT4 AWQ MoE** and **Qwen3-Omni 30B-A3B INT4 AWQ** [README.md:23-24]().

The core logic for handling these precisions during the build phase resides in the `LLMBuilder` class, which parses model configurations and sets up the TensorRT network accordingly [cpp/builder/llmBuilder.cpp:37-43](). The runtime utilities also provide helper functions to identify data types during logging and error reporting [cpp/common/trtUtils.h:186-203]().

Sources: [README.md:23-24](), [cpp/builder/llmBuilder.cpp:37-43](), [cpp/common/trtUtils.h:186-203]()

## Overview

TensorRT-Edge-LLM implements quantization in the Python export pipeline using the `tensorrt-edgellm-quantize-llm` command-line tool [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-22](). Quantization is applied before ONNX export and engine building. The system supports multiple quantization schemes optimized for different model types (text-only LLMs vs. vision-language models) and hardware capabilities.

The quantization workflow operates as a preprocessing step that transforms full-precision model weights into lower-precision representations. These quantized weights are then embedded in the ONNX graph and subsequently compiled into optimized TensorRT engines by `LLMBuilder` [cpp/builder/llmBuilder.cpp:133-146]().

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-22](), [cpp/builder/llmBuilder.cpp:133-146]()

## Quantization Workflow in the Pipeline

### Natural Language to Code Entity Space: Export and Build Pipeline
The following diagram maps high-level quantization concepts to specific Python tools and C++ builder classes used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        CMD["tensorrt-edgellm-quantize-llm"]
        EXPORT_CMD["tensorrt-edgellm-export-llm"]
    end
    
    subgraph "Logic Layer (Python)"
        MODELOPT["NVIDIA ModelOpt<br/>(Quantization Engine)"]
        ONNX_EXP["ONNX Export Logic"]
    end
    
    subgraph "Code Entity Space (C++)"
        BUILDER["LLMBuilder Class<br/>(cpp/builder/llmBuilder.cpp)"]
        PARSER["parseOnnxModel function<br/>(cpp/builder/llmBuilder.cpp:77)"]
        CFG_LOAD["loadJsonConfig function<br/>(cpp/builder/llmBuilder.cpp:195)"]
        DTYPE_STR["getDataTypeString function<br/>(cpp/common/trtUtils.h:186)"]
        WORKAROUNDS["applyCompileWorkarounds<br/>(cpp/builder/builderUtils.cpp:52)"]
    end

    CMD --> MODELOPT
    MODELOPT --> EXPORT_CMD
    EXPORT_CMD --> ONNX_EXP
    ONNX_EXP -- "Generates model.onnx" --> PARSER
    ONNX_EXP -- "Generates config.json" --> CFG_LOAD
    CFG_LOAD --> BUILDER
    PARSER --> BUILDER
    BUILDER -- "Sets TRT Flags" --> WORKAROUNDS
    BUILDER -- "Logs DataType" --> DTYPE_STR
```
Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-24](), [cpp/builder/llmBuilder.cpp:77-78](), [cpp/builder/llmBuilder.cpp:194-196](), [cpp/common/trtUtils.h:186-186](), [cpp/builder/builderUtils.cpp:52-52]()

## Supported Precision Types

The following table summarizes the precision types supported by TensorRT-Edge-LLM and how they are identified in the C++ runtime [cpp/common/trtUtils.h:186-206]():

| Precision Type | Bits per Weight | TensorRT DataType | Primary Use Case |
|---|---|---|---|
| **FP16** | 16 bits | `kHALF` | Baseline precision, highest accuracy |
| **BF16** | 16 bits | `kBF16` | High dynamic range, modern architectures |
| **FP8** | 8 bits | `kFP8` (E4M3) | Balanced precision/speed |
| **NVFP4** | 4 bits | `kFP4` | Aggressive compression (Thor/Blackwell) |
| **INT4 / AWQ** | 4 bits (integer) | `kINT4` | Standard integer quantization, optimized for MoE |
| **INT8** | 8 bits (integer) | `kINT8` | Legacy integer quantization |

Sources: [cpp/common/trtUtils.h:186-206]()

## FP16 and BF16 (Half Precision)

FP16 serves as the baseline precision for edge deployment. BF16 is also supported for models trained in BFloat16 format. During the engine build process, `LLMBuilder` parses the model configuration to identify architecture parameters like `hidden_size` and `num_attention_heads` to set up the network [cpp/builder/llmBuilder.cpp:204-209]().

### Usage
FP16 quantization is requested via:
```bash
tensorrt-edgellm-quantize-llm --model_dir <model_path> --output_dir <output_path> --quantization fp16
```
Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-22](), [cpp/builder/llmBuilder.cpp:204-209](), [cpp/common/trtUtils.h:193-195]()

## FP8 (8-bit Floating Point)

FP8 quantization reduces weight precision to 8 bits (typically E4M3 format). The system uses NVIDIA ModelOpt for calibration. The `getDataTypeString` utility maps `nvinfer1::DataType::kFP8` to "FLOAT8_E4M3" [cpp/common/trtUtils.h:195-195]().

### Natural Language to Code Entity Space: Vision Transformer (VIT) FP8 Recipe
For multimodal models, `LLMBuilder` detects specialized inputs like `deepstack_embeds` [cpp/builder/llmBuilder.cpp:150-157]() to apply specialized vision encoder quantization alongside the LLM backbone.

```mermaid
graph LR
    subgraph "Multimodal Concept Space"
        VLM["VLM Model Inputs"]
        VIT["Vision Transformer Component"]
        LLM["LLM Backbone"]
    end
    
    subgraph "Code Entity Space (C++)"
        DS_DET["mNumDeepstackFeatures<br/>(llmBuilder.cpp:149)"]
        BUILD["buildAndSerializeEngine<br/>(llmBuilder.cpp:143)"]
        PLUGIN["loadEdgellmPluginLib<br/>(cpp/common/trtUtils.h:60)"]
    end
    
    VIT -- "FP8 VIT Recipe" --> DS_DET
    LLM -- "Standard FP8" --> BUILD
    DS_DET --> BUILD
    PLUGIN -- "Load Quantized Kernels" --> BUILD
```
Sources: [cpp/builder/llmBuilder.cpp:143-143](), [cpp/builder/llmBuilder.cpp:149-161](), [cpp/common/trtUtils.h:60-61](), [cpp/common/trtUtils.h:195-195]()

## NVFP4 (NVIDIA 4-bit Floating Point)

NVFP4 is a specialized 4-bit floating-point format designed for Thor and Blackwell architectures. The build process for NVFP4 models involves specific environment variables to handle optimization. The `applyCompileWorkarounds` function manages these flags, specifically disabling `match_dual_gemm` and `collective:fp4` for TensorRT 11.x on sm12x to ensure stability [cpp/builder/builderUtils.cpp:64-74]().

### Usage
```bash
tensorrt-edgellm-quantize-llm --model_dir <model_path> --output_dir <output_path> --quantization nvfp4
```
Sources: [cpp/builder/builderUtils.cpp:63-74](), [cpp/common/trtUtils.h:204-205]()

## INT4, GPTQ, and AWQ

INT4 quantization uses 4-bit integer representation. The `LLMBuilder` handles these by parsing the ONNX model which contains quantized weights and scales [cpp/builder/llmBuilder.cpp:77-78]().

### INT4 AWQ (Activation-aware Weight Quantization) and MoE Support
The runtime supports advanced INT4 AWQ for large-scale Mixture-of-Experts (MoE) and multimodal architectures:
- **Gemma 4 26B-A4B:** Supports INT4 AWQ MoE architectures [README.md:24]().
- **Qwen3-Omni 30B-A3B:** Supports INT4 AWQ for omni-modal inference [README.md:24]().

The builder applies specific workarounds for INT4-FP16 kernels using environment variables configured in `applyCompileWorkarounds` [cpp/builder/builderUtils.cpp:52-86]().

### INT4_GPTQ
GPTQ models are detected automatically. The `LLMBuilder` loads the model configuration via `loadJsonConfig` [cpp/builder/llmBuilder.cpp:195-196](), which includes quantization metadata required for TensorRT to select the correct kernels. The runtime identifies INT4 as `kINT4` [cpp/common/trtUtils.h:206-206]().

Sources: [README.md:24](), [cpp/builder/builderUtils.cpp:52-86](), [cpp/builder/llmBuilder.cpp:77-78](), [cpp/builder/llmBuilder.cpp:195-196](), [cpp/common/trtUtils.h:206-206]()

## Component-Specific Quantization Support

### Mixed Precision and Speculative Decoding
`LLMBuilder` supports building specialized engines for speculative decoding, such as `eagle_draft.engine` or `eagle_base.engine` [cpp/builder/llmBuilder.cpp:123-133](). These engines can utilize different quantization levels to balance draft model speed against base model accuracy.

### Configuration Parsing
Quantization and model parameters are extracted in `LLMBuilder::parseConfig()`:
- **Hidden Size:** `mHiddenSize` [cpp/builder/llmBuilder.cpp:204-204]()
- **KV Heads:** `mNumKVHeads` [cpp/builder/llmBuilder.cpp:208-208]()
- **Rotary Dim:** `mRotaryDim` [cpp/builder/llmBuilder.cpp:220-227]()

Sources: [cpp/builder/llmBuilder.cpp:123-133](), [cpp/builder/llmBuilder.cpp:192-235]()

## Precision Selection Guidelines

| Consideration | FP16/BF16 | FP8 | NVFP4 | INT4 (GPTQ/AWQ) |
|---|---|---|---|---|
| **Memory Efficiency** | Baseline | 2x | 4x | 4x |
| **Accuracy** | Highest | High | Moderate | Moderate/High |
| **Hardware** | All GPUs | Thor/Hopper+ | Thor/Blackwell | All GPUs |

### Build Process for Quantized Engines
The `LLMBuilder::build()` function orchestrates the process of turning quantized ONNX models into executable engines:
1. **Apply Workarounds:** `applyCompileWorkarounds()` sets required environment flags [cpp/builder/builderUtils.cpp:52-86]().
2. **Load Plugins:** `loadEdgellmPluginLib()` [cpp/builder/llmBuilder.cpp:48-48]() loads custom kernels required for quantized inference [cpp/common/trtUtils.h:60-91]().
3. **Parse Config:** `parseConfig()` [cpp/builder/llmBuilder.cpp:51-51]()
4. **Setup Network:** `createBuilderAndNetwork()` [cpp/builder/llmBuilder.cpp:57-57]()
5. **Serialize:** `buildAndSerializeEngine()` [cpp/builder/llmBuilder.cpp:143-143]()

Sources: [cpp/builder/builderUtils.cpp:52-86](), [cpp/builder/llmBuilder.cpp:45-189](), [cpp/common/trtUtils.h:60-91]()

---

# Page: Component-Specific Quantization

# Component-Specific Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents component-level quantization strategies that allow different parts of an LLM or VLM to use different precision formats. Specifically, it covers `lm_head` quantization, vocab reduction optimizations, FP8 KV cache integration, and the application of named per-modality calibration datasets. These features allow fine-grained control over precision to optimize memory bandwidth and compute throughput on edge devices while maintaining accuracy across multimodal inputs.

---

## Overview

Component-specific quantization enables control over precision at the layer level. The primary targets are the `lm_head` layer, which performs vocabulary-sized matrix multiplication, the KV cache, which dominates memory usage during long-context inference, and per-modality calibration datasets used during quantization calibration. Additionally, the system uses compile-time workarounds and input limits to ensure stability when deploying these quantized graphs.

### Component to Code Mapping

The following diagram maps high-level model components and calibration pipelines to specific code entities and configuration parameters.

```mermaid
graph TB
    subgraph "Model Components (Code Entities)"
        LLMB["LLMBuilder Class (cpp/builder/llmBuilder.cpp)"]
        PLUG["AttentionPlugin (cpp/plugins/attentionPlugin/attentionPlugin.cpp)"]
        LMH["lm_head Layer (ONNX/TensorRT Node)"]
        BUTL["builderUtils (cpp/builder/builderUtils.cpp)"]
    end
    
    subgraph "Quantization & Optimization"
        FP8KV["FP8 KV Cache (mKVCachePrecision)"]
        VOCAB["Vocab Reduction (copyVocabMappingFiles)"]
        LMQ["lm_head Quantization (FP8/NVFP4/INT4_GPTQ)"]
        CALIB["Per-Modality Calibration Datasets"]
        WORK["Compile Workarounds (applyCompileWorkarounds)"]
    end
    
    subgraph "Data Flow"
        INPUT["Input Tokens"] --> LLMB
        LLMB --> PLUG
        PLUG -- "Stores" --> KVC["KV Cache Memory"]
        LLMB --> LMH
        LMH --> OUTPUT["Logits"]
        BUTL -. "Applies Workarounds" .-> LLMB
    end
    
    FP8KV -. "Configures" .-> PLUG
    VOCAB -. "Optimizes" .-> LMH
    LMQ -. "Applied to" .-> LMH
    CALIB -. "Calibrates" .-> LMQ
    WORK -. "Disables Dual-GEMM/FP4 Fusions" .-> BUTL

    style LLMB stroke-dasharray: 5 5
    style PLUG stroke-dasharray: 5 5
```
**Sources**: [cpp/builder/llmBuilder.cpp:179-182](), [cpp/builder/llmBuilder.cpp:253-261](), [cpp/builder/builderUtils.cpp:52-86]()

---

## lm_head Quantization and Vocab Reduction

### lm_head Optimization
The `lm_head` (language modeling head) maps hidden states to logits over the vocabulary. In `LLMBuilder`, the system handles optimized `lm_head` configurations by managing vocabulary mapping files and specific quantization formats like `NVFP4` and `INT4_GPTQ`.

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Vocab Reduction** | Filters `lm_head` weights to a subset of tokens; managed via `copyVocabMappingFiles`. | [cpp/builder/llmBuilder.cpp:179-182]() |
| **Quantization Formats** | Supports `FP8`, `NVFP4`, and `INT4_GPTQ` for the final projection. | [cpp/common/tensorUtils.cpp:89-95]() |
| **Compile Stability** | Disables `match_dual_gemm` for NVFP4 graphs on specific SM versions. | [cpp/builder/builderUtils.cpp:63-69]() |

### Implementation in LLMBuilder
The `LLMBuilder::build()` function orchestrates the inclusion of these optimizations by copying necessary mapping artifacts to the engine directory.

```mermaid
sequenceDiagram
    participant B as LLMBuilder::build (cpp/builder/llmBuilder.cpp)
    participant BU as builderUtils (cpp/builder/builderUtils.cpp)
    participant C as Config Parser
    participant F as File System
    
    B->>BU: applyCompileWorkarounds(maxBatchSize)
    BU-->>B: lunowudFlags (e.g., -peep:match_dual_gemm=off)
    B->>C: parseConfig()
    C-->>B: mModelConfig (vocab_size, etc.)
    B->>B: buildAndSerializeEngine()
    Note over B: lm_head precision set in ONNX/TRT
    B->>F: copyVocabMappingFiles()
    Note right of F: Saves vocab mapping for runtime de-reduction
```
**Sources**: [cpp/builder/llmBuilder.cpp:45-189](), [cpp/builder/llmBuilder.cpp:179-182](), [cpp/builder/builderUtils.cpp:52-86]()

---

## FP8 KV Cache

### Mechanism
The KV cache stores Key and Value tensors for all previous tokens to avoid redundant computation. In memory-constrained edge environments, the `AttentionPlugin` supports quantizing these tensors to **FP8** (8-bit floating point). This halves the memory footprint compared to FP16 while maintaining higher dynamic range than INT8.

The `formatElement` utility in the codebase specifically handles `__nv_fp8_e4m3` types for debugging and logging, ensuring that even quantized components can be inspected during development.

**Sources**: [cpp/common/tensorUtils.cpp:89-95]()

### Configuration and Data Flow
The `LLMBuilder` detects the desired KV cache precision from the model configuration and passes it to the `AttentionPlugin` during engine construction.

```mermaid
graph LR
    subgraph "LLMBuilder (cpp/builder/llmBuilder.cpp)"
        PARSE["parseConfig()"]
        SET_PREC["mKVCachePrecision"]
    end

    subgraph "AttentionPlugin (Plugin Logic)"
        ATTN["Attention Computation"]
        STORE["Store KV in FP8"]
    end

    PARSE -->|Reads config.json| SET_PREC
    SET_PREC -->|Sets Plugin Field| ATTN
    ATTN --> STORE
```
**Sources**: [cpp/builder/llmBuilder.cpp:253-261](), [cpp/common/trtUtils.h:49-56]()

---

## Named Per-Modality Calibration Datasets

For multimodal models (VLMs, audio, and speech models), quantization requires calibration datasets tailored to specific modalities (e.g., text token sequences, image patch embeddings, and audio spectrogram features) rather than relying solely on text-only corpora. 

### Calibration Strategy
* **Modality-Specific Datasets**: Configuration files specify named calibration datasets per modality (e.g., text calibration sets for language layers, image calibration sets for Vision Transformers and projection layers, and audio sets for ASR/Omni encoders).
* **Calibration Flow**: During the quantization export pipeline, calibration samples are routed through the respective modality encoder to compute accurate scale and zero-point factors, preventing activation clipping in visual or acoustic projection layers.

**Sources**: [cpp/builder/llmBuilder.cpp:192-261]()

---

## Precision and Utility Support

To support component-specific quantization, the codebase provides robust utilities for safe integer arithmetic and tensor inspection.

### Safe Integer Comparisons
When dealing with quantized indices or large vocabulary sizes, the `math::less` utility provides safe comparison between signed and unsigned integers, preventing common overflow/underflow issues in quantization logic.

**Sources**: [cpp/common/mathUtils.h:132-137]()

### Guardrails and Limits
To prevent DoS attacks or memory exhaustion when handling quantized inputs (which may involve large logit biases), the system enforces strict security limits.

* **Max Logit Bias Tokens**: 1024 tokens [cpp/common/inputLimits.h:47]().
* **Logit Bias Range**: -100.0F to 100.0F [cpp/common/inputLimits.h:48-49]().

### Tensor Inspection
The `formatString` and `formatElement` functions allow developers to print and inspect tensors of various precisions, including `half`, `__nv_bfloat16`, and `__nv_fp8_e4m3`. This is critical for validating that quantization hasn't introduced excessive noise into specific components like the `lm_head`.

**Sources**: [cpp/common/tensorUtils.cpp:57-110]()

---

## Performance and Accuracy Trade-offs

The use of component-specific quantization allows for a "mixed-precision" approach where sensitive layers remain in high precision while bottlenecks are aggressively quantized.

| Component | Optimization | Performance Gain | Accuracy Impact |
| :--- | :--- | :--- | :--- |
| **KV Cache** | FP8 Quantization | 2x Memory reduction for context | Negligible |
| **lm_head** | NVFP4/INT4 | Faster final GEMM | Low to Moderate |
| **lm_head** | Vocab Reduction | Proportional to reduction ratio | Zero (if tokens used are in set) |
| **Multimodal Layers** | Per-Modality Calibration | Optimized dynamic range across domains | Minimal accuracy loss |
| **Engine Build** | Workarounds | Stability for NVFP4/FP4 | None (prevents miscompilation) |

**Sources**: [cpp/builder/llmBuilder.cpp:179-182](), [cpp/builder/builderUtils.cpp:52-86]()

---

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `LLMBuilder::parseConfig` | [cpp/builder/llmBuilder.cpp:192]() | Parses `kv_cache_precision`, modality settings, and model dimensions. |
| `LLMBuilder::copyVocabMappingFiles` | [cpp/builder/llmBuilder.cpp:179]() | Handles artifacts for reduced vocabulary models. |
| `applyCompileWorkarounds` | [cpp/builder/builderUtils.cpp:52]() | Sets `__LUNOWUD` flags to disable problematic fusions in TRT 10.x/11.x. |
| `math::less` | [cpp/common/mathUtils.h:132]() | Safe integer comparison for quantization indices. |
| `formatElement` | [cpp/common/tensorUtils.cpp:57]() | Formats FP8 and other types for tensor logging. |

**Sources**: [cpp/builder/llmBuilder.cpp:45-190](), [cpp/builder/builderUtils.cpp:52-86](), [cpp/common/mathUtils.h:132-137](), [cpp/common/tensorUtils.cpp:57-110]()

---

# Page: Performance Optimizations

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/cudaUtils.h](cpp/common/cudaUtils.h)

</details>



## Purpose and Scope

This page documents the high-level performance optimization capabilities of TensorRT-Edge-LLM, designed to maximize throughput and minimize latency on resource-constrained NVIDIA edge platforms. The optimizations encompass low-level execution improvements, dynamic weight adaptation, efficient memory management, and robust profiling and benchmarking tools.

As a parent page, this section provides an architectural overview of these optimization subsystems and links to detailed child pages for implementation specifics:
- For CUDA Graph capture and execution flows, see [CUDA Graph Optimization](#7.4.1).
- For dynamic LoRA adaptation and weight management scripts, see [LoRA Support](#7.4.2).
- For profiling with NVTX ranges, benchmarking runners, and accuracy evaluation scripts, see [Profiling and Benchmarking](#7.4.3).

---

## Performance Optimization Architecture

The following diagram maps high-level optimization concepts to the specific C++ code entities and utility functions within the codebase.

### Logic to Code Entity Map: Execution and Utilities
```mermaid
graph TB
    subgraph "Hardware & CUDA Utilities"
        CUDA_GUARD["CudaDeviceGuard<br/>cpp/common/cudaUtils.h"]
        INST_GRAPH["instantiateCudaGraph()<br/>cpp/common/cudaUtils.h"]
        GET_SM["getSMVersion()<br/>cpp/common/cudaUtils.h"]
    end
    
    subgraph "Execution & Graph Capture"
        EXEC_ENGINE["EngineExecutor<br/>(Composable Runtime)"]
        GRAPH_CAPTURE["captureTRTCudaGraph()<br/>cpp/common/trtUtils.h"]
    end

    subgraph "Memory & KV Cache"
        TENSOR["rt::Tensor<br/>cpp/common/tensor.h"]
        PAGED_KV["Paged KV Cache Pool<br/>cpp/common/pagedKvTypes.h"]
    end

    CUDA_GUARD -. "Manages Device" .-> EXEC_ENGINE
    INST_GRAPH -. "Instantiates Graph" .-> GRAPH_CAPTURE
    GET_SM -. "Tunes Kernels" .-> EXEC_ENGINE
    GRAPH_CAPTURE -. "Accelerates" .-> EXEC_ENGINE
    TENSOR -. "Buffers States" .-> PAGED_KV
```
**Sources**: [cpp/common/cudaUtils.h:55-68](), [cpp/common/cudaUtils.h:110-117](), [cpp/common/cudaUtils.h:167-199]()

---

## CUDA Graph Optimization

CUDA Graph optimization eliminates CPU overhead during repeated kernel launches by capturing a sequence of CUDA operations into a static graph structure and replaying it with a single launch. In TensorRT-Edge-LLM, this is managed via utilities that handle graph instantiation across various CUDA versions.

For detailed documentation on engine execution capture, graph replay mechanics, and engine configuration flags, see [CUDA Graph Optimization](#7.4.1).

**Sources**: [cpp/common/cudaUtils.h:110-117]()

---

## LoRA Support

Dynamic Low-Rank Adaptation (LoRA) enables efficient multi-tenant serving and rapid task switching by loading, inserting, and merging adapter weights into base models without full re-compilation of the TensorRT engine. 

For detailed explanations of weight management, `insert_lora`, and `merge_lora` workflows, see [LoRA Support](#7.4.2).

---

## Profiling and Benchmarking

To measure and verify performance gains, TensorRT-Edge-LLM provides specialized tooling including NVTX range annotations for profiling execution phases, benchmark runner scripts with model adapters, and accuracy evaluation pipelines.

The following diagram outlines the benchmarking and profiling subsystem architecture connecting runtime metrics to analysis tools.

### Logic to Code Entity Map: Profiling and Benchmarking
```mermaid
graph TB
    subgraph "Runtime Instrumentation"
        NVTX_RANGES["cpp/profiling<br/>(NVTX Markers & Timing)"]
        METRICS["Runtime Latency & Throughput"]
    end
    
    subgraph "Benchmarking Tools"
        BENCH_RUNNER["scripts/benchmark_runner<br/>(Adapters & Workloads)"]
        ACC_SCRIPTS["examples/accuracy<br/>(Evaluation Harness)"]
    end

    NVTX_RANGES -. "Logs Events To" .-> METRICS
    METRICS -. "Evaluated By" .-> BENCH_RUNNER
    BENCH_RUNNER -. "Validated Via" .-> ACC_SCRIPTS
```
**Sources**: [cpp/common/cudaUtils.h:55-97]()

For detailed instructions on setting up NVTX ranges, running benchmarking scripts, and performing automated accuracy validation, see [Profiling and Benchmarking](#7.4.3).

---

## System Prompt Caching, Streaming, and Paged KV Cache

To optimize long-context generation and multi-turn conversational interactions, the runtime incorporates several memory and throughput optimizations:
- **Paged KV Cache**: Manages memory in fixed-size blocks (`kTOKENS_PER_PAGE`) to prevent fragmentation and enable efficient page reuse across requests [cpp/common/pagedKvTypes.h:27-30]().
- **System Prompt Caching**: Reuses computed KV states for static system prompts across multiple turns via context cache managers and composite hashing utilities [cpp/common/hashUtils.h:56-76]().
- **Streaming Output**: Employs consumer-producer synchronization design patterns within decoders to stream generated tokens immediately as they become available.

**Sources**: [cpp/common/pagedKvTypes.h:27-61](), [cpp/common/hashUtils.h:56-76]()

---

# Page: CUDA Graph Optimization

# CUDA Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/cudaMacros.h](cpp/common/cudaMacros.h)
- [cpp/common/cudaUtils.h](cpp/common/cudaUtils.h)

</details>



## Purpose and Scope

This document explains CUDA Graph optimization in TensorRT-Edge-LLM, a runtime feature that reduces inference latency by capturing and replaying sequences of CUDA operations. CUDA Graph optimization eliminates per-kernel launch overhead during the decoding phase of LLM inference, improving throughput and reducing latency on edge devices via the engine execution and capture flow.

For information about the runtime architecture that executes CUDA Graphs, see [Runtime Components](4.3). For information about the decoding strategies that benefit from CUDA Graph optimization, see [Decoding Strategies](7.1).

---

## Overview of CUDA Graph

CUDA Graphs are a CUDA programming model feature that allows applications to define workflows as graphs where nodes represent CUDA operations (kernels, memory copies) and edges represent dependencies. Instead of launching each kernel individually during inference, the runtime can capture a sequence of CUDA operations into a graph during an initial pass and replay the entire captured graph with a single launch operation on subsequent iterations.

This optimization is particularly effective for LLM inference because the decode phase executes the same computational pattern repeatedly (autoregressive token generation), making it an ideal candidate for graph capture and replay.

### Version-Specific Implementation

The codebase provides a compatibility layer to handle API differences between CUDA versions:
*   **CUDA < 12.0**: Uses the legacy `cudaGraphInstantiate` signature with extra arguments [cpp/common/cudaUtils.h:110-117]().
*   **CUDA >= 12.0**: Uses the simplified `cudaGraphInstantiate` signature [cpp/common/cudaUtils.h:110-117]().

The utility function `instantiateCudaGraph` in `cpp/common/cudaUtils.h` abstracts these differences [cpp/common/cudaUtils.h:110-117]().

Sources: [cpp/common/cudaUtils.h:110-117](), [cpp/common/cudaMacros.h:27-31]()

---

## CUDA Graph in the Inference Pipeline

The following diagram bridges the natural language concept of "Inference Execution" to the specific code entities used to manage CUDA Graphs.

### Diagram: Code-to-Logic Mapping for CUDA Graphs

```mermaid
graph TB
    subgraph "Capture Logic"
        CAPTURE_FN["captureTRTCudaGraph"]
    end

    subgraph "Execution Context"
        CONTEXT["nvinfer1::IExecutionContext"]
        STREAM["cudaStream_t"]
    end

    subgraph "CUDA Runtime Wrappers"
        INSTANTIATE["instantiateCudaGraph"]
        SM_VER["getSMVersion"]
    end

    subgraph "Graph Entities"
        GRAPH_T["cudaGraph_t"]
        EXEC_T["cudaGraphExec_t"]
    end

    CONTEXT --> CAPTURE_FN
    STREAM --> CAPTURE_FN
    CAPTURE_FN --> GRAPH_T
    GRAPH_T --> INSTANTIATE
    INSTANTIATE --> EXEC_T
    SM_VER -.->|"CheckCompatibility"| INSTANTIATE
```

Sources: [cpp/common/cudaUtils.h:110-117](), [cpp/common/cudaUtils.h:55-68]()

---

## Implementation Details

### Capture Strategy

The capture process involves recording operations into a `cudaGraph_t`. The codebase provides helper utilities to manage this transition, particularly ensuring that the graph is instantiated correctly for the target CUDA environment.

| Operation | Code Entity | File |
|-----------|-------------|------|
| **Instantiate Graph** | `instantiateCudaGraph` | [cpp/common/cudaUtils.h:110-117]() |
| **Compute Capability Check** | `getSMVersion` | [cpp/common/cudaUtils.h:55-68]() |
| **Multiprocessor Query** | `getDeviceMultiProcessorCount` | [cpp/common/cudaUtils.h:82-97]() |

### Device Management

During graph capture and execution, it is critical to ensure the correct CUDA device is active. The `CudaDeviceGuard` class provides RAII-based device switching to prevent thread-local device state leakage [cpp/common/cudaUtils.h:167-199]().

*   **RAII Safety**: `CudaDeviceGuard` stores the previous device and restores it upon destruction [cpp/common/cudaUtils.h:170-191]().
*   **Error Handling**: It uses `CUDA_CHECK` during construction to ensure the target device is valid, while the destructor handles restoration gracefully [cpp/common/cudaUtils.h:170-191]().

Sources: [cpp/common/cudaUtils.h:110-117](), [cpp/common/cudaUtils.h:167-199](), [cpp/common/cudaUtils.h:55-68]()

---

## Hardware and Feature Detection

CUDA Graph behavior and performance can vary based on the hardware and CUDA version. The runtime includes macros and utilities to detect these features.

### Diagram: Hardware and Version Detection Flow

```mermaid
graph LR
    subgraph "Feature Detection"
        FP8_MACRO["SUPPORTS_FP8"]
        FP4_MACRO["SUPPORTS_FP4"]
        CLUSTER_MACRO["SUPPORTS_CLUSTER_LAUNCH"]
    end

    subgraph "Runtime Query"
        SM_QUERY["getSMVersion"]
        SM_COUNT["getDeviceMultiProcessorCount"]
        CUDA_ATTR["cudaDevAttrComputeCapability"]
    end

    subgraph "Optimization Selection"
        GRAPH_OPT["CudaGraphInstantiation"]
        PRECISION["PrecisionSelection"]
    end

    FP8_MACRO --> PRECISION
    FP4_MACRO --> PRECISION
    SM_QUERY --> GRAPH_OPT
    SM_COUNT --> GRAPH_OPT
    CUDA_ATTR --> SM_QUERY
```

*   **SM Version**: `getSMVersion()` queries `cudaDevAttrComputeCapabilityMajor` and `Minor` to determine the GPU architecture [cpp/common/cudaUtils.h:55-68]().
*   **Precision Support**: Macros like `SUPPORTS_FP8` (CUDA >= 11.8) [cpp/common/cudaMacros.h:52-57]() and `SUPPORTS_FP4` (CUDA >= 12.8) [cpp/common/cudaMacros.h:71-76]() ensure that the kernels captured within the graph are compatible with the installed CUDA toolkit.
*   **Cluster Launch**: The `SUPPORTS_CLUSTER_LAUNCH` macro (CUDA >= 11.8) identifies support for Thread Block Clusters, which can be captured within graphs for Hopper-class hardware [cpp/common/cudaMacros.h:59-63]().
*   **SM Count**: `getDeviceMultiProcessorCount()` caches the SM count of the device, which is used to size persistent grids for CuTe DSL kernels captured in graphs [cpp/common/cudaUtils.h:82-97]().

Sources: [cpp/common/cudaMacros.h:52-76](), [cpp/common/cudaUtils.h:55-68](), [cpp/common/cudaUtils.h:82-97]()

---

## Usage Guidelines

### Capture and Instantiation Flow

1.  **Warmup**: Execute the model normally to initialize all internal TensorRT state.
2.  **Capture**: Record the sequence of operations into a `cudaGraph_t` using the CUDA Stream Capture API.
3.  **Instantiation**: Convert the `cudaGraph_t` to a `cudaGraphExec_t` using `instantiateCudaGraph` to handle version-specific API requirements [cpp/common/cudaUtils.h:110-117]().
4.  **Replay**: Launch the `cudaGraphExec_t` during the decode loop instead of calling standard kernel or TensorRT enqueue methods.

### Performance Impact

CUDA Graph optimization provides the most benefit in these scenarios:
*   **Single-batch inference**: Typical for edge deployment where CPU overhead is a significant portion of the total latency.
*   **High-frequency kernels**: When the model consists of many small kernels (common in specialized LLM layers), the launch overhead reduction is most noticeable.
*   **Static Shapes**: The decode phase, where sequence length increments by 1 and input shapes are often fixed to 1 token, is the primary target for this optimization.

Sources: [cpp/common/cudaUtils.h:110-117](), [cpp/common/cudaMacros.h:52-76](), [cpp/common/cudaUtils.h:167-199]()

---

# Page: LoRA Support

# LoRA Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the Low-Rank Adaptation (LoRA) support in TensorRT-Edge-LLM, enabling dynamic fine-tuning and weight adaptation of deployed models without rebuilding TensorRT engines. LoRA allows parameter-efficient adaptation by injecting trainable low-rank matrices into specific attention and feed-forward layers while keeping the underlying base model weights frozen.

As of version 0.3.0, TensorRT-Edge-LLM exclusively supports dynamic LoRA adaptation at runtime. Static and merged LoRA workflows are deprecated. This page covers the architectural mapping, `LLMBuilder` integration, optimization profile configuration, and memory-mapped file I/O operations used for weight management.

Sources: [cpp/builder/llmBuilder.cpp:65-74](), [cpp/builder/llmBuilder.cpp:1200-1277]()

---

## LoRA Architecture and Data Flow

LoRA decomposes weight updates into low-rank matrices. For a given pre-trained weight matrix $W$, the adapted forward pass is defined as:

$$output = (W + \alpha \cdot A \cdot B) \cdot input$$

Where:
- **W**: Frozen pre-trained base weight matrix.
- **A**: LoRA down-projection matrix matching shape `[gemm_k, lora_rank]`.
- **B**: LoRA up-projection matrix matching shape `[lora_rank, gemm_n]`.
- **$\alpha$**: Scaling factor.
- **lora_rank**: Rank constraint where $lora\_rank \ll \min(gemm_k, gemm_n)$.

### Code Entity Mapping

The following diagram maps the mathematical formulation of LoRA directly to code entities, binding variables, and tensor structures within `edgellmBuilder`.

**LoRA Tensor Mapping Diagram**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N_INPUT["HiddenStatesInput"]
        N_BASE["FrozenBaseWeight"]
        N_LORA_A["DownProjectionA"]
        N_LORA_B["UpProjectionB"]
    end
    
    subgraph "CodeEntitySpace"
        INPUT["Tensor hidden_states<br/>[batch, seq, gemm_k]"]
        BASE_WEIGHT["Base Model Weight W<br/>(Embedded in TensorRT Engine)"]
        LORA_A["binding_names::kLoraAPrefix<br/>Shape: [gemm_k, lora_rank]"]
        LORA_B["binding_names::kLoraBPrefix<br/>Shape: [lora_rank, gemm_n]"]
        SCALE["Scaling Factor α"]
        ADD["Element-wise Add Operation"]
        FINAL["Final Adapted Output"]
    end
    
    N_INPUT --> INPUT
    N_BASE --> BASE_WEIGHT
    N_LORA_A --> LORA_A
    N_LORA_B --> LORA_B
    
    INPUT --> BASE_WEIGHT
    BASE_WEIGHT --> BASE_OUT["Base Output"]
    
    INPUT --> LORA_A
    LORA_A --> LORA_B
    LORA_B --> LORA_OUT["LoRA Delta"]
    LORA_OUT --> SCALE
    
    BASE_OUT --> ADD
    SCALE --> ADD
    ADD --> FINAL
```

Sources: [cpp/builder/llmBuilder.cpp:1200-1277]()

---

## LoRA Configuration and Engine Building

### LLMBuilderConfig Parameters

LoRA support is governed by the `maxLoraRank` field inside the `LLMBuilderConfig` data structure utilized by `LLMBuilder`.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `maxLoraRank` | `int32_t` | Maximum allowable LoRA rank for optimization profiles. Set to `0` to disable LoRA. | `0` |

When `maxLoraRank > 0`, `LLMBuilder` alters its execution paths:
1. It targets `lora_model.onnx` instead of standard `model.onnx` during model parsing [cpp/builder/llmBuilder.cpp:65-74]().
2. It invokes `setupLoraProfiles()` to bind dynamic shapes for all detected adapter inputs [cpp/builder/llmBuilder.cpp:1200-1205]().

**ONNX Selection Flow**
```mermaid
graph LR
    START["LLMBuilder::build()"]
    CHECK{"mBuilderConfig.maxLoraRank > 0?"}
    LORA_ONNX["onnxFilePath = lora_model.onnx"]
    STD_ONNX["onnxFilePath = model.onnx"]
    PARSE["parseOnnxModel()"]

    START --> CHECK
    CHECK -->|Yes| LORA_ONNX
    CHECK -->|No| STD_ONNX
    LORA_ONNX --> PARSE
    STD_ONNX --> PARSE
```

Sources: [cpp/builder/llmBuilder.cpp:37-43](), [cpp/builder/llmBuilder.cpp:65-74]()

---

## Optimization Profile Setup

The `LLMBuilder::setupLoraProfiles` function configures optimization profiles for both the context phase and generation phase to accommodate dynamic rank adaptation.

### Profile Dimension Bounds
For inputs matching `binding_names::kLoraAPrefix` (`[gemm_k, lora_rank]`):
- **Min Rank**: `[gemm_k, 0]` (permits execution with LoRA deactivated) [cpp/builder/llmBuilder.cpp:1225]().
- **Opt Rank**: `[gemm_k, maxLoraRank / 2]` [cpp/builder/llmBuilder.cpp:1226]().
- **Max Rank**: `[gemm_k, maxLoraRank]` [cpp/builder/llmBuilder.cpp:1227]().

For inputs matching `binding_names::kLoraBPrefix` (`[lora_rank, gemm_n]`):
- **Min Rank**: `[0, gemm_n]` [cpp/builder/llmBuilder.cpp:1252]().
- **Opt Rank**: `[maxLoraRank / 2, gemm_n]` [cpp/builder/llmBuilder.cpp:1253]().
- **Max Rank**: `[maxLoraRank, gemm_n]` [cpp/builder/llmBuilder.cpp:1254]().

**Optimization Profile Flow**
```mermaid
graph TB
    subgraph "LLMBuilder::setupLoraProfiles"
        SCAN["Scan Network Inputs"]
        MATCH_A["Match kLoraAPrefix"]
        MATCH_B["Match kLoraBPrefix"]
        SET_PROFILE["setSensorProfileDims()"]
    end

    SCAN --> MATCH_A
    SCAN --> MATCH_B
    MATCH_A --> SET_PROFILE
    MATCH_B --> SET_PROFILE
    SET_PROFILE -->|"Context Profile"| CTX["Profile 0"]
    SET_PROFILE -->|"Generation Profile"| GEN["Profile 1"]
```

Sources: [cpp/builder/llmBuilder.cpp:1212-1271]()

---

## Runtime Weight Management and File I/O

The runtime environment within `edgellmCore` handles adapter weights using efficient memory mapping and file utility operations.

### File Operations and MmapReader
- **`file_io::copyFile`**: Provides filesystem operations for adapter weights, wrapping `std::filesystem::copy_options::overwrite_existing` and catching `std::filesystem::filesystem_error` exceptions [cpp/common/fileUtils.cpp:29-62]().
- **`MmapReader`**: Encapsulates POSIX `mmap` calls for zero-copy file inspection.
  - `loadFile()` opens files via `open(..., O_RDONLY)` and maps them using `mmap(..., PROT_READ, MAP_SHARED, ...)` [cpp/common/mmapReader.cpp:73-97]().
  - The destructor calls `release()`, invoking `munmap` to clean up resources [cpp/common/mmapReader.cpp:52-65]().
  - Provides pointer access via `getData()` and `getByteData()` [cpp/common/mmapReader.cpp:111-119]().

### Plugin Integration and Binding
`LLMBuilder` loads custom layers via `loadEdgellmPluginLib()` to ensure TensorRT registers specialized LoRA execution kernels [cpp/builder/llmBuilder.cpp:48](), [cpp/common/trtUtils.h:56-86](). At inference time, weights are bound dynamically to the execution context, defaulting to rank-0 tensors if an adapter is omitted [cpp/builder/llmBuilder.cpp:1225]().

Sources: [cpp/common/fileUtils.cpp:29-62](), [cpp/common/fileUtils.h:27-35](), [cpp/common/mmapReader.h:35-82](), [cpp/common/mmapReader.cpp:18-125](), [cpp/builder/llmBuilder.cpp:48]()

---

# Page: Action and Robotics Models

# Action and Robotics Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/action/actionKvBatch.cpp](cpp/action/actionKvBatch.cpp)
- [cpp/action/actionKvBatch.h](cpp/action/actionKvBatch.h)
- [cpp/action/actionModelTypes.h](cpp/action/actionModelTypes.h)
- [cpp/action/actionUtils.cpp](cpp/action/actionUtils.cpp)
- [cpp/action/actionUtils.h](cpp/action/actionUtils.h)
- [cpp/action/alpamayo1ActionRunner.cpp](cpp/action/alpamayo1ActionRunner.cpp)
- [cpp/action/alpamayo1ActionRunner.h](cpp/action/alpamayo1ActionRunner.h)
- [cpp/action/alpamayo1RunnerUtils.h](cpp/action/alpamayo1RunnerUtils.h)

</details>



## Purpose and Scope
This page documents the action and trajectory model support within the TensorRT-Edge-LLM SDK. It covers the end-to-end pipeline for robotics and navigation models, detailing physical coordinate tokenization, dense KV batch collection via `actionKvBatch`, engine compilation using `ActionBuilder`, runtime execution through `Alpamayo1ActionRunner`, and experimental robotics policy models such as `pi05` under `experimental_models`.

---

## 1. Architecture Overview & Components
Action models represent specialized trajectory prediction and robotics policy heads that consume historical states and multimodal representations from a base vision-language or language model. 

The action subsystem comprises several core C++ components:
*   **`ActionBuilder`**: Compiles ONNX action and diffusion heads into optimized TensorRT engines [cpp/builder/actionBuilder.h:87-140]().
*   **`Alpamayo1ActionRunner`**: Orchestrates runtime preprocessing, diffusion noise initialization, and iterative flow-matching trajectory sampling [cpp/action/alpamayo1ActionRunner.h:59-128]().
*   **`ActionKvBatchCollector` & `ActionKvBatchView` (`actionKvBatch`)**: Collects request-local terminal KV rows and materializes a dense action-local logical KV batch [cpp/action/actionKvBatch.h:34-79]().
*   **`action_utils`**: Maps physical 3D ego-coordinates to discrete token IDs [cpp/action/actionUtils.h:31-33]().
*   **`pi05` Policy Model**: Experimental robotics policy model integrated under `experimental_models` for end-to-end continuous action generation.

### Supported Model Types
Model types are categorized via the `ActionModelType` enumeration:
| Model Type | Code Identifier | Description |
| :--- | :--- | :--- |
| Alpamayo 1 | `ActionModelType::ALPAMAYO1` | Flow-matching trajectory prediction head for 3D waypoints [cpp/action/actionModelTypes.h:28-32]() |
| Experimental Pi0.5 | `ActionModelType::UNKNOWN` (Experimental) | End-to-end continuous policy model (`pi05`) |

Sources: [cpp/action/actionModelTypes.h:28-32](), [cpp/action/actionKvBatch.h:34-79](), [cpp/action/alpamayo1ActionRunner.h:59-128]()

---

## 2. Trajectory Tokenization and Data Flow
Physical trajectory points are converted into discrete tokens so they can be parsed by the language model backbone before being handed off to the action head.

### Coordinate Binning and Tokenization
`action_utils::trajectoryToTokenIds` processes vectors of `PastTrajectoryPoint` (X, Y, Z tuples) [cpp/action/actionUtils.h:31-33]() via the following sequence:
1.  Computes relative displacements between consecutive trajectory points [cpp/action/actionUtils.cpp:63-68]().
2.  Clamps values inside an ego-centric bounding box (X/Y: ±4.0m, Z: ±10.0m) [cpp/action/actionUtils.cpp:34-49]().
3.  Maps normalized coordinates to the discrete vocabulary range starting at `trajTokenStart` [cpp/action/actionUtils.cpp:40-53]().

**Natural Language Space to Code Entity Space: Preprocessing Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[\"Natural Language Space (Requests & Tokens)\"]"
        ReqData["LLMGenerationRequest::Request"]
        PastTraj["req.pastTrajectory (PastTrajectoryPoint)"]
        Tags["<|traj_history_start|>, <|traj_history_pad|>, <|traj_history_end|>"]
    end

    subgraph "CodeEntitySpace[\"Code Entity Space (C++ Runtime)\"]"
        Tokenizer["tokenizer::Tokenizer"]
        TokenIds["action_utils::trajectoryToTokenIds"]
        RunnerPreproc["Alpamayo1ActionRunner::preprocess"]
        BatchedIds["batchedInputIds (std::vector<std::vector<int32_t>>)"]
    end

    ReqData --> PastTraj
    PastTraj --> TokenIds
    Tags --> Tokenizer
    Tokenizer --> RunnerPreproc
    TokenIds --> BatchedIds
    RunnerPreproc --> BatchedIds
```
Sources: [cpp/action/actionUtils.cpp:29-73](), [cpp/action/alpamayo1ActionRunner.cpp:51-121]()

---

## 3. Dense KV Batch Collection: actionKvBatch
Once language generation finishes, the action model requires a dense, action-local logical KV batch representing active inference sequences. This is managed by `ActionKvBatchCollector` [cpp/action/actionKvBatch.h:44-79]().

### Key Classes
*   **`ActionKvBatchView`**: Holds references to the dense page table (`KVPageTable`), device/host KV lengths (`kvLengthsDevice`, `kvLengthsHost`), MRoPE deltas, and batch size [cpp/action/actionKvBatch.h:34-42]().
*   **`ActionKvBatchCollector`**: Manages the snapshot lifecycle:
    *   `beginRequest()`: Initializes batch slots and MRoPE deltas [cpp/action/actionKvBatch.cpp:42-60]().
    *   `captureFinished()`: Copies terminal page row indices and lengths for completed active slots [cpp/action/actionKvBatch.cpp:61-107]().
    *   `completeCapture()`: Synchronizes and calculates live page boundaries based on `kTOKENS_PER_PAGE` [cpp/action/actionKvBatch.cpp:109-132]().
    *   `materialize()`: Validates state and produces an `ActionKvBatchView` [cpp/action/actionKvBatch.cpp:134-140]().

Sources: [cpp/action/actionKvBatch.h:34-79](), [cpp/action/actionKvBatch.cpp:33-140]()

---

## 4. Engine Building: ActionBuilder
`ActionBuilder` compiles the ONNX representation of an action/trajectory head into a TensorRT execution engine.

### Configuration and Optimization Profiles
The builder parses configuration attributes from `config.json`, including `n_diffusion_tokens`, `num_hidden_layers`, `num_key_value_heads`, and `head_dim` [cpp/builder/actionBuilder.cpp:117-143](). 

`ActionBuilder::setupActionOptimizationProfile` configures dynamic shape constraints for bindings such as:
*   `kvcache_start_index`: Tracks sequence lengths [cpp/builder/actionBuilder.cpp:155-156]().
*   `noise_trajectory`: Flow-matching input noise tensor of shape `[batch, num_waypoints, 2]` [cpp/builder/actionBuilder.cpp:159-161]().
*   `rope_rotary_cos_sin`: Positional embeddings [cpp/builder/actionBuilder.cpp:164-167]().
*   `k_cache` / `v_cache`: Paged KV cache tensors [cpp/builder/actionBuilder.cpp:174-202]().

Sources: [cpp/builder/actionBuilder.cpp:32-202](), [cpp/builder/actionBuilder.h:37-82]()

---

## 5. Runtime Execution and Denoising: Alpamayo1ActionRunner
`Alpamayo1ActionRunner` manages execution of the Alpamayo 1 trajectory prediction head [cpp/action/alpamayo1ActionRunner.h:59-128]().

### Preprocessing and Memory Management
*   **`preprocess()`**: Scans token sequences for trajectory placeholder tags, substitutes them with binned trajectory tokens, and validates active batch sizes [cpp/action/alpamayo1ActionRunner.cpp:51-139]().
*   **`setContextMemory()`**: Binds pre-allocated device memory (`rt::Tensor`) to the TensorRT execution context to allow memory sharing between the base LLM and the action head [cpp/action/alpamayo1ActionRunner.cpp:197-208]().

### Trajectory Sampling Loop
The `sampleTrajectory()` function executes a fixed number of denoising steps (`kNumDenoiseSteps = 10`) utilizing the VLM KV cache accessed through `HybridCacheManager` to produce `FutureTrajectoryPoint` coordinate pairs (acceleration, curvature) [cpp/action/alpamayo1ActionRunner.h:111-125]().

**Natural Language Space to Code Entity Space: Alpamayo Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[\"Natural Language Space (Trajectory Output)\"]"
        OutputWaypoints["Future Waypoints (Acceleration & Curvature)"]
        WaypointPoints["std::vector<std::vector<FutureTrajectoryPoint>>"]
    end

    subgraph "CodeEntitySpace[\"Code Entity Space (Alpamayo Runtime)\"]"
        Runner["Alpamayo1ActionRunner"]
        SampleMethod["Alpamayo1ActionRunner::sampleTrajectory"]
        CacheMgr["HybridCacheManager"]
        ExecContext["nvinfer1::IExecutionContext"]
    end

    Runner --> SampleMethod
    CacheMgr --> SampleMethod
    ExecContext --> SampleMethod
    SampleMethod --> WaypointPoints
    WaypointPoints --> OutputWaypoints
```
Sources: [cpp/action/alpamayo1ActionRunner.cpp:51-185](), [cpp/action/alpamayo1ActionRunner.h:59-128](), [cpp/action/alpamayo1RunnerUtils.h:36-38]()

---

## 6. Experimental Policy Models: pi05
The `pi05` policy model is an experimental robotics policy architecture hosted under `experimental_models`. Unlike discrete waypoint regression heads, `pi05` provides continuous action-chunk generation capabilities integrated directly into the edge runtime's experimental CLI workflows.

### Key Characteristics
*   **Continuous Action Spaces**: Supports multi-dimensional continuous action outputs for direct robotic manipulator and base control.
*   **Experimental Integration**: Configured via `experimental_models/pi05` with specialized python wrappers and custom ONNX-less runtime bindings.

Sources: [experimental_models/]()

---

# Page: CuTe DSL Kernel Sources

# CuTe DSL Kernel Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/CuteDsl.cmake](cmake/CuteDsl.cmake)
- [cmake/FindNVRTC.cmake](cmake/FindNVRTC.cmake)

</details>



The `kernelSrcs/` directory and associated build infrastructure provide a domain-specific language (DSL) approach to CUDA kernel generation using **NVIDIA CuTe** (part of the CUTLASS library). This system automates the generation, compilation, and integration of high-performance kernels for critical LLM and vision operations, including Attention (FMHA/XQA), Gated Delta Net (GDN), Matrix Multiplication (GEMM), Mixture of Experts (MoE), Selective Structured State Space (SSD), Query-State Attention (QSA), LayerNorm/RMSNorm, and INT4-FP16 quantized kernels.

Sources: [cmake/CuteDsl.cmake:18-60]()

---

## Overview and Purpose

The CuTe DSL workflow addresses the complexity of maintaining hand-written CUDA kernels across diverse NVIDIA GPU architectures (such as SM80, SM90, SM110, and SM121). It establishes a unified pipeline where kernels are written in CuTe DSL, compiled into binary artifacts or fetched from prebuilt packages, and dynamically loaded by the C++ runtime.

### Supported Kernel Families
*   **FMHA (Fused Multi-Head Attention):** Optimized context-phase attention for LLMs and Vision Transformers (ViT) [cmake/CuteDsl.cmake:31-32]().
*   **XQA (eXtended Query Attention):** Optimized generation-phase (decoding) attention kernels.
*   **GDN (Gated Delta Net):** Kernels for linear attention variants [cmake/CuteDsl.cmake:33]().
*   **GEMM:** Specialized dense matrix multiplications, including Blackwell W4A16 dense variants [cmake/CuteDsl.cmake:54-55]().
*   **MoE (Mixture of Experts):** Target-specific homogeneous-FP16 and W4A16 grouped MoE GEMM kernels [cmake/CuteDsl.cmake:34](), [cmake/CuteDsl.cmake:56-57]().
*   **SSD:** Selective Scan/State Space model kernels [cmake/CuteDsl.cmake:51]().
*   **QSA:** Query-State Attention kernels.
*   **LayerNorm / RMSNorm:** Homogeneous FP16/BF16 normalization kernels [cmake/CuteDsl.cmake:35]().
*   **INT4-FP16:** Specialized kernels for INT4 weight-only quantization.

Sources: [cmake/CuteDsl.cmake:18-60](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:1-16]()

---

## Build System Integration & ENABLE_CUTE_DSL

The build integration is managed by `cmake/CuteDsl.cmake`, which exposes the `ENABLE_CUTE_DSL` cache variable to control which kernel groups are compiled or linked into `edgellmKernels` and dependent targets [cmake/CuteDsl.cmake:28-36]().

### Configuration Options
| Option | Description |
| :--- | :--- |
| `OFF` | Disables CuTe DSL kernels entirely [cmake/CuteDsl.cmake:29](). |
| `ALL` | Enables all kernel groups found in `metadata.json` [cmake/CuteDsl.cmake:30](). |
| `fmha` | Enables the FP16 Context/ViT FMHA baseline plus Blackwell overlays (Default) [cmake/CuteDsl.cmake:31-32](). |
| `<group_name>` | Enables specific groups via semicolon-separated lists (e.g., `fmha;gdn;layernorm;rmsnorm`) [cmake/CuteDsl.cmake:33-36](). |

Per-group preprocessor compile definitions are automatically propagated to target binaries, such as `CUTE_DSL_FMHA_ENABLED`, `CUTE_DSL_GDN_ENABLED`, `CUTE_DSL_F16_MOE_ENABLED`, `CUTE_DSL_SSD_ENABLED`, `CUTE_DSL_LAYERNORM_ENABLED`, `CUTE_DSL_RMSNORM_ENABLED`, and `CUTE_DSL_GEMM_ENABLED` [cmake/CuteDsl.cmake:45-58]().

Sources: [cmake/CuteDsl.cmake:28-67]()

---

## build_cutedsl.py Workflow & Artifact Management

Artifacts are looked up from `cpp/kernels/cuteDSLArtifact/{arch}/{artifact_tag}/` [cmake/CuteDsl.cmake:20-21](). If the target directory does not exist, CMake automatically extracts a matching prebuilt tarball from `kernelSrcs/cuteDSLPrebuilt/` (for example, `cutedsl_aarch64_sm_110_cuda13.tar.gz`) [cmake/CuteDsl.cmake:23-24]().

Developers can also generate these artifacts locally by running the build script:
```bash
python kernelSrcs/build_cutedsl.py --gpu_arch <sm_NN>
```
This script drives the CuTe DSL compiler frontend to generate optimized PTX/cubin files and corresponding metadata for the requested architecture tag (e.g., `sm_80`, `sm_110`, `sm_121`) [cmake/CuteDsl.cmake:25-26]().

Sources: [cmake/CuteDsl.cmake:20-27](), [cmake/CuteDsl.cmake:82-110]()

---

## Runtime Dispatch and Lazy Loading

The C++ runtime avoids upfront driver initialization overhead by leveraging `trt_edgellm::detail::LazyKernelModule` to load DSL kernel modules on-demand when first invoked.

Title: "CuTe DSL Kernel Loading and Dispatch Flow"
```mermaid
graph TD
    subgraph "Application_Space"
        CuteDslFMHARunnerRun["CuteDslFMHARunner::run()"] --> preflightLlm["preflightLlm()"]
        CuteDslFMHARunnerRun --> makeStridedTensor["cutedsl::makeStridedTensor()"]
    end

    subgraph "Lazy_Loading_Logic"
        preflightLlm --> ensureModuleLoaded["detail::ensureModuleLoaded()"]
        ensureModuleLoaded --> ModuleLoad["Module_Load()"]
        ModuleLoad --> cuModuleLoadData["cuModuleLoadData()"]
    end

    subgraph "Execution_Phase"
        makeStridedTensor --> Descriptor["Tensor Descriptor"]
        cuModuleLoadData --> Descriptor
        Descriptor --> cuteDslFmhaWrapper["cute_dsl_fmha_wrapper()"]
        cuteDslFmhaWrapper --> CudaKernel["CUDA Kernel Execution"]
    end
```
Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:44-49](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98](), [cpp/kernels/contextAttentionKernels/cuteDslModuleLoader.cpp:71-92]()

---

## FMHA Runners and Tensor Descriptors

The CuTe DSL C exporter generates low-level descriptor structures (such as `fmha_d64_Tensor_q_tensor_t`). The `trt_edgellm::cutedsl` namespace provides C++ helper functions to instantiate and populate these descriptors cleanly:
*   `makeStridedTensor`: Configures non-packed physical tensor layouts [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:83-107]().
*   `makePackedTensor`: Configures standard contiguous row-major layouts [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:112-124]().
*   `makeCuSeqLenTensor`: Initializes Rank-1 cumulative sequence length tensors [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:128-137]().

Title: "FMHA Runner Architecture and Binding"
```mermaid
graph LR
    subgraph "C++ Runner Interface"
        CuteDslFMHAV2Runner["CuteDslFMHAV2Runner"] --> FmhaV2LlmParams["FmhaV2LlmParams"]
    end

    subgraph "CuTe DSL Generated Layer"
        FmhaV2LlmParams --> TensorDescriptor["fmha_v2_d128_sw_Tensor_q_t"]
        TensorDescriptor --> Wrapper["cute_dsl_fmha_v2_d128_sw_wrapper()"]
    end

    subgraph "Binary Artifacts"
        KernelModule["fmha_v2_d128_sw_Kernel_Module_t"] --> Wrapper
    end
```
Sources: [cpp/kernels/contextAttentionKernels/cuteDslFmhaParams.h:113-137](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:32-52](), [cpp/kernels/contextAttentionKernels/cuteDslTensorDescriptors.h:45-58]()

---

## CMake Function: cute_dsl_setup

The `cute_dsl_setup` function defined in `cmake/CuteDsl.cmake` acts as the primary integration entry point for target configuration:
1.  **Tag Inference:** Automatically inspects `EMBEDDED_TARGET` variables (e.g., mapping `gb10` to `sm_121`, `jetson_thor` to `sm_110`, `jetson_orin` to `sm_87`) [cmake/CuteDsl.cmake:113-155]().
2.  **Compile Definitions:** Applies required C++ preprocessor definitions to enable active groups [cmake/CuteDsl.cmake:44-59]().
3.  **Library Linking:** Links the compiled archive library (`libcutedsl_<arch>.a`) to specified target dependencies.

Sources: [cmake/CuteDsl.cmake:38-60](), [cmake/CuteDsl.cmake:113-175]()

---

# Page: Experimental Models

# Experimental Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



The purpose of this page is to document `experimental_models/`, covering runtime implementations and command-line interfaces (CLIs) for specialized model architectures that fall outside the standard LLM/VLM autoregressive text generation pipeline. This includes the **Cosmos3-Edge** multimodal reasoning and policy generation runtime for robotics, the **Nemotron-3.5-ASR** RNN-T transcription runtime, and **pi05** action/policy model support.

Accessing these models requires enabling the `BUILD_EXPERIMENTAL_MODELS` CMake flag during the build process.

## Cosmos3-Edge Policy Runtime

Cosmos3-Edge is a multimodal model designed for reasoning and action generation (policy). Unlike standard LLMs, it integrates a flow-matching decoder (action expert) to generate trajectories or waypoints.

### Architecture and Data Flow

The Cosmos3-Edge runtime utilizes the `ActionBuilder` to compile the flow-matching decoder into a TensorRT engine. This engine handles the diffusion-based generation of action tokens.

**Natural Language to Code Entity Space: Action Generation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt & Visual Input"]
        B["Reasoning / Latent State"]
        C["Trajectory / Action Generation"]
    end

    subgraph "Code Entity Space (cpp/builder/actionBuilder.h)"
        direction TB
        D["ActionBuilder::build()"]
        E["ActionBuilderConfig"]
        F["setupActionOptimizationProfile()"]
        G["buildAndSerializeEngine()"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> C
    B -.-> D
```
*Sources: [cpp/builder/actionBuilder.h:87-107](), [cpp/builder/actionBuilder.cpp:40-102]()*

### Engine Building
The `ActionBuilder` class manages the lifecycle of the action expert engine. It parses the model configuration to determine transformer layers, head dimensions, and the number of diffusion tokens (waypoints) [cpp/builder/actionBuilder.cpp:104-146]().

Key inputs configured during `setupActionOptimizationProfile` include:
* **`kvcache_start_index`**: Tracks the past-KV length per batch [cpp/builder/actionBuilder.cpp:155-156]().
* **`noise_trajectory`**: The initial noise for the diffusion process, shaped `[batch, num_waypoints, 2]` [cpp/builder/actionBuilder.cpp:159-161]().
* **`rope_rotary_cos_sin`**: Rotary embeddings for the diffusion tokens [cpp/builder/actionBuilder.cpp:164-167]().

Sources: [cpp/builder/actionBuilder.h:87-107](), [cpp/builder/actionBuilder.cpp:40-167]()

### CLI Usage
The experimental build provides two primary CLIs for Cosmos3:
1. `cosmos3_policy_build`: Invokes `ActionBuilder` to create the `action.engine` [cpp/builder/actionBuilder.cpp:88-89]().
2. `cosmos3_policy_inference`: Executes the multimodal reasoning pipeline followed by the action generation step.

Sources: [cpp/builder/actionBuilder.cpp:88-89]()

---

## Nemotron-3.5-ASR RNN-T Runtime

Nemotron-3.5-ASR implements an Automatic Speech Recognition (ASR) pipeline using an RNN-Transducer (RNN-T) architecture. This involves a FastConformer encoder and a specialized RNN-T decoder.

### RNN-T Components
The ASR pipeline is split into two distinct TensorRT engines:
1. **Audio Encoder**: A FastConformer model that processes Mel-spectrogram features [cpp/builder/audioBuilder.cpp:273-287]().
2. **RNN-T Decoder**: A "step engine" that performs the transducer joiner operations. This engine is unique because it uses fully static I/O shapes for a single decode step, requiring no optimization profile [cpp/builder/audioBuilder.cpp:180-186]().

**Natural Language to Code Entity Space: ASR Pipeline**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Audio Stream (PCM)"]
        Output["Text Transcription"]
    end

    subgraph "Code Entity Space (cpp/builder/audioBuilder.h)"
        E["AudioBuildType::AUDIO_ENCODER"]
        D["AudioBuildType::RNNT_DECODER"]
        P["parseNemotron35AsrAudioConfig()"]
        B["AudioBuilder::build()"]
    end

    Input --> P
    P --> B
    B --> E
    E --> D
    D --> Output
```
*Sources: [cpp/builder/audioBuilder.h:65-72](), [cpp/builder/audioBuilder.cpp:128-153]()*

### Implementation Details
The `AudioBuilder` detects the RNN-T requirement by checking for `encoder_config` in the model's `config.json` [cpp/builder/audioBuilder.cpp:312-327]().

| Feature | Audio Encoder | RNN-T Decoder |
| :--- | :--- | :--- |
| **Build Type** | `AUDIO_ENCODER` | `RNNT_DECODER` |
| **Engine Name** | `audio_encoder.engine` | `rnnt_step.engine` |
| **Input** | `input_features` (Mel-bins) | `encoder_outputs`, `decoder_outputs` |
| **Profile** | Dynamic (Time steps) | Static (Single step) |

Sources: [cpp/builder/audioBuilder.cpp:130-147](), [cpp/builder/audioBuilder.cpp:273-327]()

### CLI Usage
The `nemotron_asr_inference` CLI facilitates the transcription process. It manages the audio preprocessing (Mel-bin extraction), executes the FastConformer encoder, and loops through the RNN-T decoder step engine to generate the final text tokens.

---

## Pi05 Action and Robotics Policy Runtime

The `experimental_models/` directory also incorporates support for **pi05**, a modern state-of-the-art action and trajectory policy model used in robotics execution. Similar to Cosmos3-Edge, pi05 combines visual-language embedding reasoning with action diffusion decoders to drive physical actuation engines.

---

## Build Configuration

To enable these experimental features, the project must be configured with the `BUILD_EXPERIMENTAL_MODELS` CMake flag.

```bash
cmake -DBUILD_EXPERIMENTAL_MODELS=ON ..
make cosmos3_policy_build cosmos3_policy_inference nemotron_asr_inference
```

This flag triggers the inclusion of `ActionBuilder`, RNN-T specific logic within `AudioBuilder`, and the corresponding experimental CLI targets.

Sources: [cpp/builder/audioBuilder.h:71-72](), [cpp/builder/actionBuilder.h:87-88](), [CMakeLists.txt:1-335]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page provides reference materials for the TensorRT-Edge-LLM project, including third-party library dependencies, version history, legal information, and community resources. For architectural documentation and implementation details, see [Architecture](#4). For development workflows and contribution guidelines, see [Development Guide](#6).

---

## Third-Party Dependencies

TensorRT-Edge-LLM integrates several external libraries to provide its functionality. For details, see [Third-Party Libraries](#8.1).

### Core Runtime Dependencies

The following diagram shows the primary external libraries used by the C++ runtime and their integration points:

```mermaid
graph TB
    subgraph "NVIDIA_Dependencies"
        CUDA["cuda_runtime<br/>cudart"]
        TRT["TensorRT<br/>nvinfer_+_nvonnxparser"]
        CUTLASS["nvidia-cutlass-dsl<br/>v4.5.1"]
    end
    
    subgraph "Image_Processing"
        STB_IMAGE["stb_image.h<br/>Image_Loading"]
        STB_RESIZE["stb_image_resize2.h<br/>Image_Resizing"]
    end
    
    subgraph "Configuration_&_Testing"
        JSON["nlohmann/json<br/>JSON_Parser"]
        GTEST["googletest<br/>Unit_Testing_Framework"]
    end
    
    subgraph "C++_Libraries"
        KERNELS["edgellmKernels"]
        CORE["edgellmCore"]
        BUILDER["edgellmBuilder"]
        PLUGIN["NvInfer_edgellm_plugin"]
    end
    
    subgraph "Applications"
        BUILD["llm_build"]
        INFER["llm_inference"]
        TESTS["Unit_Tests"]
    end
    
    CUDA --> KERNELS
    CUDA --> CORE
    TRT --> BUILDER
    TRT --> PLUGIN
    CUTLASS --> KERNELS
    
    STB_IMAGE --> CORE
    STB_RESIZE --> CORE
    JSON --> CORE
    JSON --> BUILDER
    GTEST --> TESTS
    
    KERNELS --> CORE
    KERNELS --> PLUGIN
    CORE --> INFER
    BUILDER --> BUILD
    PLUGIN --> INFER
    TESTS --> CORE
```

**Sources:** [CHANGELOG.md:47-55]()

### CUDA and TensorRT
The foundation of the inference runtime relies on NVIDIA's compute and inference frameworks. The project supports CUDA and TensorRT Plugin V3 for advanced deployment readiness [CHANGELOG.md:47-55](). The `edgellmKernels` library utilizes the `nvidia-cutlass-dsl` for high-performance kernel generation [CHANGELOG.md:53]().

### Image and JSON Libraries
- **stb_image.h / stb_image_resize2.h**: Used for image loading and high-performance resizing in multimodal pipelines. For details, see [stb_image Library](#8.1.1) and [stb_image_resize2 Library](#8.1.2).
- **nlohmann/json**: Modern C++ JSON parser used across `llm_inference` inputs/outputs and configuration files [CHANGELOG.md:1-99]().

**Sources:** [CHANGELOG.md:1-99]()

---

## Version History

The project follows semantic versioning, with major updates introducing new speculative decoding workflows, ONNX-less engine building, and platform expansions. For a full list of changes, see [Version History](#8.2).

### Version Timeline

```mermaid
graph TD
    V090["v0.9.0<br/>Gemma4_E2B/E4B<br/>DFlash_Support"]
    V091["v0.9.1<br/>Paged_KV-Cache<br/>Gemma4_12B/26B/31B"]
    V100["v0.10.0<br/>ONNX-less_Workflow<br/>Qwen3.8_&_Nemotron-3.5"]
    V110["v0.11.0<br/>Native_Jinja_Templates<br/>Muse-Glimmer_&_pi0.5"]
    V111["v0.11.1<br/>Nemotron-3.5-Bolt<br/>trtedge_CLI_&_Windows_Support"]
    
    V090 --> V091
    V091 --> V100
    V100 --> V110
    V110 --> V111
```

**Sources:** [CHANGELOG.md:3-99]()

### Recent Milestones
- **v0.11.1**: Added the unified `trtedge` CLI, Windows x64 source-build support with TensorRT RTX, Nemotron 3.5 Bolt E4B support, and Gemma 4 12B DFlash draft exports [CHANGELOG.md:3-28]().
- **v0.11.0**: Introduced native C++ rendering of provider-owned Jinja templates, Muse-Glimmer FP16 vision-language inference, experimental pi0.5 FP16 policy inference, and XGrammar guided decoding [CHANGELOG.md:29-62]().
- **v0.10.0**: Added an experimental ONNX-less workflow for direct engine building, support for Qwen3.8-27B and Nemotron-3.5, and paged KV-cache reuse for multi-turn requests [CHANGELOG.md:89-99]().

**Sources:** [CHANGELOG.md:3-99]()

---

## Legal and Licensing

TensorRT-Edge-LLM is distributed under open-source licensing terms. For details on copyright notices and the Apache 2.0 license terms, see [Legal and Licensing](#8.3).

**Sources:** [CHANGELOG.md:1-99]()

---

## Security Policy

NVIDIA maintains formal reporting channels for security vulnerabilities. Potential vulnerabilities should be reported through official channels rather than public issue trackers. For details, see [Security Policy](#8.4).

**Sources:** [CHANGELOG.md:1-99]()

---

## Community Guidelines

Participation in the project is governed by standards for respectful and constructive collaboration. For details, see [Community Guidelines](#8.5).

**Sources:** [CHANGELOG.md:1-99]().

---

## Ignored Files and Artifacts

The project maintains configuration files like `.gitignore`, `.dockerignore`, and `.gitattributes` to manage build artifacts, temporary caches, and compiled binaries. For details, see [Ignored Files and Artifacts](#8.6).

**Common Artifacts:**
- `build/`: CMake build directory.
- `*.engine`: Serialized TensorRT engines [CHANGELOG.md:1-99]().
- `__pycache__/`: Python bytecode and packaging caches.

**Sources:** [CHANGELOG.md:1-99]()

---

# Page: Third-Party Libraries

# Third-Party Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/inja/LICENSE](3rdParty/inja/LICENSE)
- [3rdParty/inja/README.md](3rdParty/inja/README.md)
- [3rdParty/miniaudio/miniaudio.h](3rdParty/miniaudio/miniaudio.h)

</details>



## Purpose and Scope

This page documents the external dependencies used by the TensorRT-Edge-LLM project, including their purpose, integration method, and usage patterns across the codebase. The project relies on system-level libraries (CUDA, TensorRT, NVTX), vendored header-only libraries (`stb`, `miniaudio`, `inja`), and git submodules (`googletest`, `nlohmann::json`, `xgrammar`).

As this is a parent page, it provides a high-level overview of each dependency. For detailed documentation on image loading and resizing libraries, see [stb_image Library](#8.1.1) and [stb_image_resize2 Library](#8.1.2). For build-time dependency management, see [Dependencies Management](#5.3).

---

## Dependency Categories

The codebase categorizes external dependencies into four main groups:

| Category | Libraries | Integration Method | Purpose |
|----------|-----------|-------------------|---------|
| **System Libraries** | CUDA Runtime, TensorRT, NVTX | System packages / CUDA toolkit | GPU execution, profiling ranges, and engine optimization |
| **Submodules** | GoogleTest, nlohmann::json, xgrammar | `3rdParty/` submodules | Unit testing, JSON parsing, and guided decoding |
| **Vendored Headers** | `stb_image.h`, `stb_image_resize2.h`, `miniaudio.h` | `3rdParty/stb/`, `3rdParty/miniaudio/` | Image decoding, resizing, and audio playback/capture |
| **Template Engine** | Inja (extended) | `3rdParty/inja/` | Jinja chat template rendering at runtime |

**Sources:** [3rdParty/inja/README.md:1-12](), [3rdParty/miniaudio/miniaudio.h:1-10]()

---

## Dependency Architecture

The following diagram illustrates how core libraries and executables depend on external third-party components:

Title: System Dependency Architecture
```mermaid
graph TB
    subgraph "System Dependencies"
        [CUDA] --> ["CUDA Runtime<br/>cuda_runtime.h"]
        [TRT] --> ["TensorRT<br/>NvInfer.h"]
        [NVTX] --> ["NVTX Profiling<br/>nvToolsExt.h"]
    end
    
    subgraph "Submodules and Vendored"
        [INJA] --> ["Inja Engine<br/>3rdParty/inja"]
        [JSON] --> ["nlohmann::json<br/>json.hpp"]
        [MINI] --> ["miniaudio<br/>miniaudio.h"]
        [STB] --> ["stb libraries<br/>stb_image.h"]
        [XGRAM] --> ["xgrammar<br/>Guided Decoding"]
        [GTEST] --> ["GoogleTest<br/>googletest"]
    end
    
    subgraph "C++ Core Components"
        [CORE] --> ["edgellmCore"]
        [KERNELS] --> ["edgellmKernels"]
        [BUILDER] --> ["edgellmBuilder"]
        [CHAT] --> ["edgellmChatTemplate"]
    end
    
    [CUDA] --> [KERNELS]
    [TRT] --> [BUILDER]
    [NVTX] --> [CORE]
    [INJA] --> [CHAT]
    [JSON] --> [CORE]
    [MINI] --> [CORE]
    [STB] --> [CORE]
    [XGRAM] --> [CORE]
    [GTEST] --> [Unittests]
```

**Sources:** [3rdParty/inja/README.md:1-12](), [3rdParty/miniaudio/miniaudio.h:1-10]()

---

## Key Dependency Details

### Inja Template Engine
**Path:** `3rdParty/inja/`  
Venodred single-header distribution of Pantor Inja 3.5.0, extended with Jinja syntax and runtime semantics to support provider chat templates [3rdParty/inja/README.md:1-8]. Extensions include macros, namespaces, filters, loop controls, slicing, and Python-compatible rendering verified via `chatTemplateTests.cpp` [3rdParty/inja/README.md:7-12].

### miniaudio
**Path:** `3rdParty/miniaudio/miniaudio.h`  
A single-header audio playback and capture library used for multi-modal audio endpoints (e.g., Omni models) [3rdParty/miniaudio/miniaudio.h:1-10]. It provides low-level device management, asynchronous callbacks via `ma_device_config.dataCallback`, and floating-point audio formatting [3rdParty/miniaudio/miniaudio.h:47-82].

### STB Image and Resize Libraries
**Path:** `3rdParty/stb/`  
Vendored header-only libraries used for image decoding (`stb_image.h`) and SIMD-optimized resizing (`stb_image_resize2.h`) for Vision Transformer inputs. 
- For details on image loading formats, see [stb_image Library](#8.1.1).
- For details on high-performance resizing, see [stb_image_resize2 Library](#8.1.2).

### nlohmann JSON, NVTX, and GoogleTest
- **nlohmann::json:** Used throughout configuration parsing and runtime JSON I/O.
- **NVTX:** NVIDIA Tools Extension library used for annotating execution ranges for profiling and benchmarking.
- **GoogleTest:** Utilized in `unittests/` for validating C++ components, kernels, and chat templates.

---

## Code Entity Mapping

The following diagram maps natural language library descriptions to their concrete code symbols and headers used across the codebase:

Title: Natural Language to Code Entity Space Mapping
```mermaid
graph TB
    subgraph "Third-Party Headers"
        [INJA_H] --> ["inja.hpp<br/>inja::Environment"]
        [JSON_H] --> ["json.hpp<br/>nlohmann::json"]
        [MINI_H] --> ["miniaudio.h<br/>ma_device"]
        [STB_H] --> ["stb_image.h<br/>stbi_load"]
        [STB_R_H] --> ["stb_image_resize2.h<br/>stbir_resize"]
    end
    
    subgraph "Engine and Runtime Code"
        [CHAT_TMPL] --> ["cpp/chatTemplate<br/>ChatTemplateEngine"]
        [CORE_RT] --> ["edgellmCore<br/>RuntimeConfig"]
        [AUDIO_RUN] --> ["edgellmCore<br/>AudioProcessor"]
        [VISION_RUN] --> ["edgellmCore<br/>ViTRunner"]
    end
    
    [INJA_H] --> [CHAT_TMPL]
    [JSON_H] --> [CORE_RT]
    [MINI_H] --> [AUDIO_RUN]
    [STB_H] --> [VISION_RUN]
    [STB_R_H] --> [VISION_RUN]
```

**Sources:** [3rdParty/inja/README.md:1-12](), [3rdParty/miniaudio/miniaudio.h:1-10]()

---

## Related Child Pages
- [stb_image Library](#8.1.1) — Detailed documentation on `stb_image.h` format support.
- [stb_image_resize2 Library](#8.1.2) — Detailed documentation on `stb_image_resize2.h` SIMD scaling functions.

---

# Page: stb_image Library

# stb_image Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/stb/stb_image.h](3rdParty/stb/stb_image.h)

</details>



## Purpose and Scope

This document provides reference documentation for the `stb_image` library, a third-party single-header image loading library integrated into TensorRT-Edge-LLM for multimodal processing. This page covers the library's role in loading image inputs for Vision-Language Models (VLMs), supported image formats, and technical implementation details within the `3rdParty/stb/stb_image.h` header.

The library is primarily used to decode compressed image files (JPEG, PNG, etc.) into raw pixel buffers that can be subsequently processed by Vision Transformers (ViT) within the multimodal inference pipeline, such as those used in InternVL, Qwen-VL, and Phi-4-Multimodal.

Sources: [3rdParty/stb/stb_image.h:1-61](), [3rdParty/stb/stb_image.h:101-118]()

---

## Technical Overview

`stb_image` is a public domain, single-header C library (`stb_image.h`) that provides image loading functionality without external dependencies. In the TensorRT-Edge-LLM codebase, it is treated as a core dependency for all vision-related tasks, providing a lightweight alternative to larger libraries like OpenCV.

**Key Implementation Features:**
- **Single-header implementation**: The implementation is guarded by the `STB_IMAGE_IMPLEMENTATION` macro, which must be defined in exactly one C or C++ file [3rdParty/stb/stb_image.h:23-32]().
- **SIMD Acceleration**: Includes SIMD optimizations for x86/x64 (SSE2) and ARM (NEON), which is critical for performance on NVIDIA Jetson (Orin/Thor) and DRIVE platforms [3rdParty/stb/stb_image.h:59-59]().
- **Memory Management**: Allows overriding default allocation with `STBI_MALLOC`, `STBI_REALLOC`, and `STBI_FREE` to integrate with custom allocators if needed [3rdParty/stb/stb_image.h:35-35]().
- **Thread Safety**: Provides thread-local storage for failure reasons and configuration flags like vertical flipping, ensuring safety during concurrent inference requests [3rdParty/stb/stb_image.h:76-76]().

### Code Entity Mapping: Natural Language to Code Space

The following diagram maps high-level image loading concepts to the specific functions and macros defined in `3rdParty/stb/stb_image.h`.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        LOAD["Load Image to Memory"]
        QUERY["Query Image Metadata"]
        CLEAN["Memory Cleanup"]
        CONFIG["Global Configuration"]
    end

    subgraph "Code Entity Space (stb_image.h)"
        STBI_LOAD["stbi_load()"]
        STBI_INFO["stbi_info()"]
        STBI_FREE["stbi_image_free()"]
        STBI_FLIP["stbi_set_flip_vertically_on_load()"]
        STBI_IMPL["#define STB_IMAGE_IMPLEMENTATION"]
    end

    LOAD --- STBI_LOAD
    QUERY --- STBI_INFO
    CLEAN --- STBI_FREE
    CONFIG --- STBI_FLIP
    CONFIG --- STBI_IMPL
```

**Diagram: Mapping System Concepts to stb_image Code Entities**

Sources: [3rdParty/stb/stb_image.h:23-35](), [3rdParty/stb/stb_image.h:76-76](), [3rdParty/stb/stb_image.h:101-108]()

---

## Supported Image Formats

The library supports a wide array of formats relevant to VLM training and inference datasets. As of version 2.30, it continues to provide robust decoding for common formats.

| Format | Support Level | Technical Details |
| :--- | :--- | :--- |
| **JPEG** | Baseline & Progressive | 12 bpc/arithmetic not supported [3rdParty/stb/stb_image.h:42-42]() |
| **PNG** | 1/2/4/8/16-bit | Supports various bits-per-channel [3rdParty/stb/stb_image.h:43-43]() |
| **TGA** | Various | 16-bit TGA supported [3rdParty/stb/stb_image.h:94-94]() |
| **BMP** | Non-1bpp, Non-RLE | Standard bitmap support; 1-bit supported [3rdParty/stb/stb_image.h:46-46](), [3rdParty/stb/stb_image.h:83-83]() |
| **PSD** | Composited only | No extra channels, 8/16 bit [3rdParty/stb/stb_image.h:47-47]() |
| **GIF** | Static/Animated | Reports as 4-channel [3rdParty/stb/stb_image.h:49-49]() |
| **HDR** | Radiance rgbE | High Dynamic Range support [3rdParty/stb/stb_image.h:50-50]() |
| **PNM** | PPM and PGM | Binary format only; 16-bit support [3rdParty/stb/stb_image.h:52-52](), [3rdParty/stb/stb_image.h:73-73]() |

Sources: [3rdParty/stb/stb_image.h:38-53](), [3rdParty/stb/stb_image.h:70-95]()

---

## Data Flow and Integration

In the TensorRT-Edge-LLM pipeline, `stb_image` acts as the bridge between the filesystem and the `edgellmCore` tensor structures.

### Image Loading Flow

```mermaid
sequenceDiagram
    participant App as "Application/Runner"
    participant STBI as "stb_image.h"
    participant OS as "Filesystem/IO"
    participant Mem as "Heap Memory"

    App->>STBI: stbi_info(filename)
    STBI->>OS: Read header
    OS-->>STBI: Header Data
    STBI-->>App: width, height, channels

    App->>STBI: stbi_load(filename, &w, &h, &c, req_comp)
    STBI->>OS: Read full file
    STBI->>Mem: STBI_MALLOC(decoded_size)
    STBI->>STBI: Decode (JPEG/PNG/etc)
    STBI-->>App: uint8_t* (Raw Pixels)

    Note over App: Processing (Normalization/Resize)

    App->>STBI: stbi_image_free(ptr)
    STBI->>Mem: STBI_FREE(ptr)
```

**Diagram: Image Loading Sequence and Memory Interaction**

### Key Functions and Parameters

- **`stbi_load`**: The primary entry point. It takes a filename and returns a pointer to the pixel data. The `desired_channels` (or `req_comp`) parameter allows the caller to force the output to a specific number of channels (e.g., forcing RGBA by passing 4) [3rdParty/stb/stb_image.h:40-49]().
- **`stbi_info`**: Used to pre-calculate buffer sizes or validate inputs before committing to a full decode by reading only the image header [3rdParty/stb/stb_image.h:73-73]().
- **`stbi_load_16` / `stbi_loadf`**: Variants for 16-bit integer or 32-bit float (HDR) data. As of v2.16, all functions have 16-bit variants to support high-precision vision tasks [3rdParty/stb/stb_image.h:84-84]().

Sources: [3rdParty/stb/stb_image.h:20-61](), [3rdParty/stb/stb_image.h:101-118]()

---

## Build and Configuration

To use `stb_image` in the project, the implementation must be instantiated in exactly one source file within the build system.

### Implementation Setup
In the chosen C++ file within the multimodal processing component:
```cpp
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"
```
[3rdParty/stb/stb_image.h:23-32]()

### SIMD and Optimization
The library automatically detects support for:
- **SSE2**: Enabled for x64 non-GCC compilers by default [3rdParty/stb/stb_image.h:89-89]().
- **NEON**: Supported for ARM-based edge devices like NVIDIA Orin/Thor, providing significant speedups for mobile/embedded inference [3rdParty/stb/stb_image.h:59-59]().
- General optimizations for performance were added in version 2.29 [3rdParty/stb/stb_image.h:71-71]().

### Error Handling
If a load fails, the functions return `NULL`. The specific reason for failure can be retrieved via `stbi_failure_reason()`. This is thread-safe as of version 2.24, allowing for robust error logging in multi-threaded server environments [3rdParty/stb/stb_image.h:76-76]().

Sources: [3rdParty/stb/stb_image.h:23-36](), [3rdParty/stb/stb_image.h:70-95]()

---

# Page: stb_image_resize2 Library

# stb_image_resize2 Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdParty/stb/stb_image_resize2.h](3rdParty/stb/stb_image_resize2.h)

</details>



## Purpose and Scope

This document provides reference documentation for the `stb_image_resize2.h` library, a high-performance, single-header image resizing library used in TensorRT-Edge-LLM for preprocessing vision inputs in multimodal models. This library handles the resizing of input images to match the expected dimensions of Vision Transformers (VIT) in supported Vision-Language Models (VLMs).

For information about image loading and format support, see [stb_image Library](8.1.1). For details on multimodal model support and VIT integration, see [Multimodal Support](7.2).

**Sources:** [3rdParty/stb/stb_image_resize2.h:20-27](), [3rdParty/stb/stb_image_resize2.h:33-47]()

## Library Overview

`stb_image_resize2` is a header-only C library from the STB collection that provides fast, high-quality image resizing with support for multiple edge handling modes, pixel layouts, and color spaces. It is the successor to the original `stb_image_resize.h`, offering improved performance and additional features like SIMD support for SSE2, AVX, Neon, and WASM.

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **Type** | Single-header library (`stb_image_resize2.h`) |
| **Language** | C (C++ compatible) |
| **License** | Public Domain / MIT |
| **Dependencies** | None (standalone) |
| **Memory Model** | User-provided buffers or internal allocation [3rdParty/stb/stb_image_resize2.h:48-49]() |
| **SIMD Support** | SSE2, AVX, AVX2, NEON, WASM [3rdParty/stb/stb_image_resize2.h:82-84]() |

The library is designed for integration into systems requiring deterministic, high-performance image preprocessing without external dependencies.

**Sources:** [3rdParty/stb/stb_image_resize2.h:1-27](), [3rdParty/stb/stb_image_resize2.h:82-84]()

## Library Architecture

The following diagram shows how `stb_image_resize2` fits into the image processing pipeline and associates system names with code entities:

Title: "Image Preprocessing Data Flow"
```mermaid
graph TD
    subgraph "Image-Input-Pipeline"
        FILE["ImageFile"]
        LOAD["stb_image.h stbi_load"]
        PIXELS["RawPixelBuffer uint8_t_float"]
    end
    
    subgraph "Resizing-Stage-stb_image_resize2.h"
        RESIZE_CALL["stbir_resize_uint8_srgb stbir_resize_float_linear"]
        CONFIG["stbir_pixel_layout stbir_edge stbir_filter"]
    end
    
    subgraph "VLM-Processing"
        TARGET["TargetDimensions e.g._448x448"]
        VIT_INPUT["VisionTransformerInput NormalizedTensor"]
    end
    
    FILE --> LOAD
    LOAD --> PIXELS
    PIXELS --> RESIZE_CALL
    CONFIG --> RESIZE_CALL
    TARGET --> RESIZE_CALL
    RESIZE_CALL --> VIT_INPUT
```

**Sources:** [3rdParty/stb/stb_image_resize2.h:36-46](), [3rdParty/stb/stb_image_resize2.h:52-55]()

## Core Features

### Resizing API Levels

`stb_image_resize2` provides three levels of API complexity [3rdParty/stb/stb_image_resize2.h:52-55]():

1.  **Easy API**: Downsamples with Mitchell filter and upsamples with cubic interpolation. Clamps to edges by default.
    *   `stbir_resize_uint8_srgb()` [3rdParty/stb/stb_image_resize2.h:36-38]()
    *   `stbir_resize_uint8_linear()` [3rdParty/stb/stb_image_resize2.h:40-42]()
    *   `stbir_resize_float_linear()` [3rdParty/stb/stb_image_resize2.h:44-46]()
2.  **Medium API**: Provides more control over filters and edge modes.
3.  **Extended API**: Supports threading and complex configurations.

### SIMD and Performance

The library is highly optimized for performance:
*   **Auto-selection**: Automatically detects SIMD support based on compiler switches (e.g., `/arch:AVX`, `-msse2`, `-mfpu=neon`) [3rdParty/stb/stb_image_resize2.h:85-95]().
*   **FMA Support**: Can be enabled via `STBIR_USE_FMA` for a ~15% speedup on supported CPUs [3rdParty/stb/stb_image_resize2.h:102-106]().
*   **Profiling**: Built-in profiling available via `STBIR_PROFILE` and `stbir_resize_extended_profile_info()` [3rdParty/stb/stb_image_resize2.h:77-80]().

**Sources:** [3rdParty/stb/stb_image_resize2.h:70-80](), [3rdParty/stb/stb_image_resize2.h:82-110]()

## Integration in TensorRT-Edge-LLM

`stb_image_resize2` is critical for preparing visual data for the `edgellmCore` multimodal pipeline.

Title: "Component Association for Multimodal Processing"
```mermaid
graph LR
    subgraph "edgellmCore-Preprocessing"
        STB_RESIZE["stb_image_resize2.h"]
        STB_LOAD["stb_image.h"]
    end

    subgraph "Code-Entities"
        RESIZE_FN["stbir_resize_uint8_linear"]
        LAYOUT_ENUM["stbir_pixel_layout"]
        DATATYPE_ENUM["stbir_datatype"]
    end

    STB_LOAD -- "provides pixels to" --> STB_RESIZE
    STB_RESIZE -- "implements" --> RESIZE_FN
    STB_RESIZE -- "defines" --> LAYOUT_ENUM
    STB_RESIZE -- "defines" --> DATATYPE_ENUM
```

### Alpha Channel Handling

The library supports weighted averages based on alpha values to prevent "color bleeding" from transparent pixels [3rdParty/stb/stb_image_resize2.h:112-130](). This is particularly important for models processing images with transparency.

**Sources:** [3rdParty/stb/stb_image_resize2.h:112-134]()

## Memory Management

By default, the library uses `malloc` and `free`, but these can be overridden using macros:
*   `STBIR_MALLOC(size, user_data)` [3rdParty/stb/stb_image_resize2.h:63]()
*   `STBIR_FREE(ptr, user_data)` [3rdParty/stb/stb_image_resize2.h:64]()

Each resize operation typically makes exactly one call to `malloc` and `free` unless the extended API is used to manage allocations for multiple resizes [3rdParty/stb/stb_image_resize2.h:66-67]().

**Sources:** [3rdParty/stb/stb_image_resize2.h:59-69]()

## Implementation Details

To use the library, the implementation must be created in exactly one C/C++ file by defining `STB_IMAGE_RESIZE_IMPLEMENTATION` before including the header [3rdParty/stb/stb_image_resize2.h:29-31]().

### Pixel Layouts
The library supports various pixel layouts defined in the `stbir_pixel_layout` enum, allowing for 1 to 4 channels and different interleaving strategies [3rdParty/stb/stb_image_resize2.h:36-46]().

### Edge Modes
Edge handling is critical for avoiding artifacts at the boundaries of resized images. Supported modes include:
*   `STBIR_EDGE_CLAMP`: (Default for Easy API) Clamps to the edge pixel [3rdParty/stb/stb_image_resize2.h:34]().
*   `STBIR_EDGE_REFLECT`
*   `STBIR_EDGE_WRAP`
*   `STBIR_EDGE_ZERO`

**Sources:** [3rdParty/stb/stb_image_resize2.h:29-31](), [3rdParty/stb/stb_image_resize2.h:34-46](), [3rdParty/stb/stb_image_resize2.h:72-75]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page provides a comprehensive chronological record of all TensorRT-Edge-LLM releases, documenting the evolution of features, architectural changes, bug fixes, and deprecations. Each version section details what was added, modified, or removed, enabling users to understand version-specific capabilities and migration requirements.

For information about third-party library versions and dependencies, see [Third-Party Libraries](#8.1). For contribution guidelines and development workflows, see [Development Guide](#6).

---

## Release Timeline

The following diagram shows the progression of major releases and their key themes, including the latest additions for multimodal, Windows support, and high-performance edge inference:

```mermaid
gantt
    title "TensorRT-Edge-LLM Release Timeline"
    dateFormat YYYY-MM
    section Foundation
    "0.0.1: Basic LLM Inference" :milestone, 2024-01, 0d
    "0.0.2: VLM + NVFP4" :milestone, 2024-02, 0d
    section Modernization
    "0.5.0: FP8 KV Cache" :milestone, 2024-11, 0d
    "0.6.0: Audio + Blackwell" :milestone, 2024-12, 0d
    "0.7.0: llm_loader + NVFP4 MoE" :milestone, 2025-01, 0d
    "0.9.0: Gemma 4 + Unified" :milestone, 2025-03, 0d
    section Current and Recent
    "0.10.0: ONNX-less Workflow" :milestone, 2025-04, 0d
    "0.10.1: DGX Spark + NVFP4 MoE" :milestone, 2025-04, 0d
    "0.11.0: Python Wheels + XGrammar" :milestone, 2025-05, 0d
    "0.11.1: Nemotron 3.5 Bolt + Windows x64" :crit, milestone, 2025-05, 0d
```

**Sources**: [CHANGELOG.md:1-99]()

---

## Feature Evolution Matrix

This table maps major features to the versions in which they were introduced or significantly modified:

| Feature | 0.10.0 | 0.10.1 | 0.11.0 | 0.11.1 |
|---------|--------|--------|--------|--------|
| **Frontend & CLI** |
| Unified `trtedge` CLI | - | - | - | ✓ |
| Native C++ Jinja Chat Templates | - | - | ✓ | ✓ |
| Windows x64 Source Build & RTX JIT | - | - | - | ✓ |
| **Model Support** |
| Nemotron 3.5 Bolt E4B | - | - | - | ✓ |
| Muse-Glimmer Vision/Text | - | - | ✓ | ✓ |
| Qwen3.8 / Qwen3.8-27B | ✓ | ✓ | ✓ | ✓ |
| DGX Spark TP=2 Support | - | ✓ | ✓ | ✓ |
| **Decoding & Guided** |
| DFlash / DFlash2 Speculative | ✓ | ✓ | ✓ | ✓ |
| XGrammar Guided Decoding | - | - | ✓ | ✓ |
| **Optimizations** |
| Paged KV-Cache Reuse | ✓ | ✓ | ✓ | ✓ |
| NVFP4-A16 MoE Weight Prep | - | - | - | ✓ |

**Sources**: [CHANGELOG.md:1-99]()

---

## Version 0.11.1

**Release Focus**: Nemotron 3.5 Bolt E4B, unified `trtedge` CLI, interactive text chat, Windows x64 support with TensorRT RTX, and NVFP4-A16 MoE weight preparation.

### Key Changes
*   **Frontend and Models**: Added [CHANGELOG.md:7-7]() Nemotron 3.5 Bolt E4B with DFlash draft support [CHANGELOG.md:7-7](); introduced the unified `trtedge` CLI for interactive chat, serving, engine builds, ONNX export, and quantization [CHANGELOG.md:8-8](); added interactive text chat with streaming, conversation history, and timing metrics [CHANGELOG.md:9-9](); expanded DFlash2 and Gemma 4 12B DFlash draft support [CHANGELOG.md:10-11]().
*   **Runtime and Builds**: Added Windows x64 source-build support with TensorRT RTX C++ engine building and inference [CHANGELOG.md:15-15](); added checkpoint-backed NVFP4-A16 MoE weight preparation and externalization [CHANGELOG.md:16-16](); added TensorRT RTX JIT-kernel caching to reduce repeated initialization overhead [CHANGELOG.md:17-17](); improved CLI diagnostics and tokenizer cache handling [CHANGELOG.md:18-18]().
*   **Correctness Fixes**: Fixed Gemma 4 prompt BOS handling, multimodal placeholder embeddings, audio prompts, FP8 KV-cache scaling, and INT4 AWQ calibration [CHANGELOG.md:23-23](); fixed DFlash version selection and Muse-Glimmer chat templates [CHANGELOG.md:24-24](); fixed DiffusionGemma padded prefill and VLM LoRA decoder selection [CHANGELOG.md:25-26]().

**Sources**: [CHANGELOG.md:3-28]()

---

## Version 0.11.0

**Release Focus**: Published Python wheels, native C++ Jinja chat templates, Muse-Glimmer support, XGrammar guided decoding, and AOT CuTe DSL artifact generation.

### Key Changes
*   **New Features & Models**: Published Python wheels for x86-64 and AArch64 platforms [CHANGELOG.md:33-33](); introduced native C++ rendering of provider-owned Jinja chat templates [CHANGELOG.md:34-34](); added Muse-Glimmer FP16 VLM and NVFP4 text inference [CHANGELOG.md:35-35](); added Hunyuan dense model support [CHANGELOG.md:36-36](); added experimental pi0.5 FP16 policy inference [CHANGELOG.md:37-37](); integrated XGrammar guided decoding [CHANGELOG.md:38-38](); added opt-in single-rank in-flight batching in the experimental server [CHANGELOG.md:39-40](); added Qwen3.8 DFlash2 and CodePredictor speculative decoding [CHANGELOG.md:40-41](); added GPU-free CuTe DSL AOT artifact generation [CHANGELOG.md:43-43](); added NVIDIA IGX Thor support [CHANGELOG.md:44-44](); added Qwen3.5 tensor-parallel inference [CHANGELOG.md:45-45]().
*   **Runtime & Performance**: Added native Cosmos3-Edge reasoner video input [CHANGELOG.md:49-49](); fused RGB/NV12 preprocessing and zero-copy PCM buffer handoff [CHANGELOG.md:50-50](); added pre-tokenized requests and online benchmark scheduling [CHANGELOG.md:51-51](); added bounded Gemma 4 sliding-window KV storage and GPU media hashing [CHANGELOG.md:53-53](); enhanced Blackwell performance with DART pruning and CuTe DSL LayerNorm [CHANGELOG.md:54-55]().

**Sources**: [CHANGELOG.md:29-62]()

---

## Version 0.10.1

**Release Focus**: Dual NVIDIA DGX Spark support, redesigned OpenAI-compatible server, Nemotron-3.5 Super MoE, and SM110/SM120 kernel optimizations.

### Key Changes
*   **Multidevice & Scale**: Added experimental Dual NVIDIA DGX Spark support with TP=2 tensor-parallel inference over MPI and NCCL [CHANGELOG.md:64-64](); redesigned the experimental OpenAI-compatible server for faster cold launches [CHANGELOG.md:65-65]().
*   **Models & Decoding**: Added JetSpec speculative decoding for Qwen3-8B [CHANGELOG.md:68-68](); Qwen3.8-27B DSpark hybrid-base export [CHANGELOG.md:69-69](); extended MTP verification trees to depth 16 [CHANGELOG.md:70-70](); added context-cache reuse for speculative decoding [CHANGELOG.md:71-71](); added end-to-end FP8 ViT attention [CHANGELOG.md:72-72](); added NVFP4 MoE build and runtime support for Nemotron 3 Super 120B-A12B [CHANGELOG.md:76-76]().
*   **Runtime Optimizations**: Blackwell SM110 dense NVFP4-A16 GEMM/GEMV kernels [CHANGELOG.md:77-77](); JIT-compiled XQA kernels on Hopper SM90 [CHANGELOG.md:80-80]().

**Sources**: [CHANGELOG.md:63-88]()

---

## Version 0.10.0

**Release Focus**: Direct checkpoint-to-engine workflow, paged KV-cache reuse, and Qwen3.8/Nemotron-3.5 support.

### Key Changes
*   **ONNX-less Workflow**: Introduced an experimental workflow to build TensorRT engines directly from checkpoints via `tensorrt-edgellm-build` and `edgellmBuilder::NetworkModule` [CHANGELOG.md:93-93]().
*   **Context Cache Management**: Added paged KV-cache reuse (`ContextCacheManager`) for multi-turn requests and media-aware KV reuse for VLMs [CHANGELOG.md:98-98]().
*   **New Architectures**: Day-0 support for Qwen3.8-27B, Nemotron-3.5 Lightning, and Cosmos3-Edge [CHANGELOG.md:91-96]().

**Sources**: [CHANGELOG.md:89-99]()

---

## Architectural Evolution

The following diagram maps the modern composable runtime and the ONNX-less builder path to key code entities:

```mermaid
graph TB
    subgraph "Model Ingestion Python Space"
        CHECKPOINT["Model Checkpoint"]
        LOADER["llm_loader::AutoModel"]
        CLI["trtedge / tensorrt-edgellm-build"]
    end
    
    subgraph "Engine Construction C++ Space"
        NET_MOD["edgellmBuilder::NetworkModule"]
        PARSER["edgellmBuilder::ONNXParser"]
        BUILDER["edgellmBuilder::LLMBuilder"]
    end

    subgraph "Runtime Services edgellmCore"
        CACHE_MGR["edgellm::ContextCacheManager"]
        EXEC["edgellm::EngineExecutor"]
        DEC_STRAT["edgellm::DecodingStrategy"]
        DFLASH["edgellm::DFlashDecoder"]
        DSPARK["edgellm::DSparkDecoder"]
    end

    CHECKPOINT --> LOADER
    LOADER --> CLI
    CLI --> NET_MOD
    NET_MOD --> BUILDER
    PARSER --> BUILDER
    BUILDER --> EXEC
    EXEC --> CACHE_MGR
    EXEC --> DEC_STRAT
    DEC_STRAT --> DFLASH
    DEC_STRAT --> DSPARK
```

**Sources**: [CHANGELOG.md:7-11](), [CHANGELOG.md:93-98]()

---

## Deprecation and Migration

### Deprecation Timeline

| Feature | Introduced | Deprecated | Removed | Reason |
|---------|-----------|------------|---------|--------|
| FMHA-v2 Cubins | 0.0.1 | 0.10.0 | 0.10.0 | Replaced by CuTe DSL FMHA-v2 |
| Legacy Exporter | 0.0.1 | 0.8.0 | - | Replaced by `llm_loader` / ONNX-less |
| Plugin V2 | 0.0.1 | 0.8.0 | 0.8.0 | Migrated to TensorRT Plugin V3 |

### Migration to Paged KV-Cache Reuse (0.10.0+)
The 0.10.0+ releases enable significant latency reductions for multi-turn conversations through paged KV-cache reuse.
*   **Change**: Implementation of `edgellm::ContextCacheManager` to track and reuse paged KV blocks based on hashing [CHANGELOG.md:98-98]().
*   **Usage**: Enable via the `--enableContextReuse` flag in the runtime.

**Sources**: [CHANGELOG.md:1-99]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE_HEADER](LICENSE_HEADER)

</details>



This page documents the licensing terms, copyright information, and legal obligations for using, modifying, and redistributing the TensorRT-Edge-LLM SDK. The project is released under the Apache License 2.0, with copyright held by NVIDIA CORPORATION & AFFILIATES. For information about vulnerability reporting procedures, see [Security Policy](#8.4). For contributor requirements including Developer Certificate of Origin (DCO), see [Pull Request Process](#6.3.2).

## License Overview

TensorRT-Edge-LLM is licensed under the **Apache License, Version 2.0** (January 2004). The full license text is available at [LICENSE:1-202]() and at http://www.apache.org/licenses/LICENSE-2.0.

### Copyright Holder

```text
Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
```

The copyright statement appears at [LICENSE_HEADER:1]() and applies to all original source code, documentation, and build configurations in the repository.

### License Type Summary

| Aspect | Details |
|--------|---------|
| License Type | Permissive open source |
| SPDX Identifier | `Apache-2.0` |
| Commercial Use | Permitted |
| Modification | Permitted |
| Distribution | Permitted |
| Patent Grant | Yes (Section 3) |
| Trademark Grant | No (Section 6) |
| Warranty | None (Section 7) |
| Liability | Limited (Section 8) |

Sources: [LICENSE:1-202](), [LICENSE_HEADER:1-14]()

## Apache 2.0 License Structure

The Apache License 2.0 consists of nine main sections that define the legal framework:

Title: "ApacheLicense20Sections"
```mermaid
graph TD
    Apache["Apache License 2.0"] --> DEFS["Section 1: Definitions"]
    Apache --> COPYRIGHT["Section 2: Grant of Copyright License"]
    Apache --> PATENT["Section 3: Grant of Patent License"]
    Apache --> REDIST["Section 4: Redistribution"]
    Apache --> CONTRIB["Section 5: Submission of Contributions"]
    Apache --> TRADEMARK["Section 6: Trademarks"]
    Apache --> WARRANTY["Section 7: Disclaimer of Warranty"]
    Apache --> LIABILITY["Section 8: Limitation of Liability"]
    Apache --> ACCEPT["Section 9: Accepting Warranty"]
```

Sources: [LICENSE:6-177]()

## Key License Terms

### Copyright License Grant (Section 2)

Each contributor grants users a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license** to:

- Reproduce the Work
- Prepare Derivative Works
- Publicly display and perform
- Sublicense and distribute
- Use in Source or Object form

This grant is defined at [LICENSE:67-72]() and applies to both the original Work and any Derivative Works created from it.

### Patent License Grant (Section 3)

Contributors grant a **patent license** covering patent claims necessarily infringed by their contributions. Key conditions:

| Condition | Description |
|-----------|-------------|
| Scope | Only patent claims licensable by the Contributor |
| Trigger | Applies to Contribution(s) alone or in combination with the Work |
| Termination | Patent licenses terminate if recipient files patent litigation alleging infringement |
| Coverage | Make, have made, use, offer to sell, sell, import, transfer |

The patent license termination clause [LICENSE:83-88]() protects contributors from patent litigation by recipients.

Sources: [LICENSE:74-88]()

### Redistribution Requirements (Section 4)

When redistributing the Work or Derivative Works, you **must**:

1. **Include License Copy**: Provide recipients with a copy of the Apache License 2.0 [LICENSE:95-96]()
2. **Mark Modifications**: Modified files must carry prominent notices stating changes [LICENSE:98-99]()
3. **Retain Attributions**: Keep all copyright, patent, trademark, and attribution notices from the Source form [LICENSE:101-105]()
4. **Include NOTICE File**: If present, reproduce attribution notices in Derivative Works [LICENSE:107-122]()

Title: "RedistributionFlow"
```mermaid
graph LR
    Source["TensorRT-Edge-LLM Source"] --> Derivative["Your Derivative Work"]
    Derivative --> REQ1["Include LICENSE file"]
    Derivative --> REQ2["Mark modified files"]
    Derivative --> REQ3["Retain copyright notices"]
    Derivative --> REQ4["Include NOTICE attributions"]
    
    REQ1 --> Product["Distributed Product"]
    REQ2 --> Product
    REQ3 --> Product
    REQ4 --> Product
```

You may add your own copyright statement to modifications [LICENSE:124]() and provide different license terms for your modifications, **provided** the use of the original Work complies with the Apache License [LICENSE:124-129]().

Sources: [LICENSE:90-129]()

### Contribution Licensing (Section 5)

Any Contribution submitted for inclusion in the Work is automatically under the Apache License 2.0 terms, **unless explicitly stated otherwise** [LICENSE:131-137](). This is the default licensing mechanism for all contributions.

For the Developer Certificate of Origin (DCO) requirement enforced during pull requests, see [Pull Request Process](#6.3.2).

Sources: [LICENSE:131-137]()

### Trademark Restrictions (Section 6)

The Apache License **does not grant permission** to use:
- Trade names
- Trademarks
- Service marks  
- Product names of the Licensor

Exception: Reasonable and customary use when describing the origin of the Work or reproducing the NOTICE file [LICENSE:139-142]().

Sources: [LICENSE:139-142]()

### Warranty Disclaimer and Liability Limitation

#### No Warranty (Section 7)

The Work is provided **"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND**, including:
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

Users are **solely responsible** for determining appropriateness of use and assume all risks [LICENSE:144-152]().

#### Limited Liability (Section 8)

Contributors are **not liable** for damages, including:
- Direct, indirect, special, incidental, consequential damages
- Loss of goodwill, work stoppage, computer failure
- Commercial damages or losses

This applies under any legal theory (tort, contract, or otherwise), even if advised of potential damages [LICENSE:154-164]().

Sources: [LICENSE:144-164]()

## License Headers in Source Files

All source files in the repository include a standardized license header defined at [LICENSE_HEADER:1-14](). This header uses the SPDX (Software Package Data Exchange) format for machine-readable licensing information.

### Standard Header Format

```text
SPDX-FileCopyrightText: Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
SPDX-License-Identifier: Apache-2.0

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

### SPDX Identifiers

| Field | Value | Purpose |
|-------|-------|---------|
| `SPDX-FileCopyrightText` | `Copyright (c) 2025-2026 NVIDIA CORPORATION & AFFILIATES` | Machine-readable copyright notice |
| `SPDX-License-Identifier` | `Apache-2.0` | Standard SPDX license identifier |

The SPDX format enables automated license scanning and compliance checking tools to process the codebase.

### Enforcement via Pre-commit Hooks

License header presence is enforced through the `insert-license` pre-commit hook. This hook automatically:
- Checks all source files for the required license header
- Inserts the header if missing
- Prevents commits without proper licensing

For details on pre-commit hook configuration, see [Pre-commit Hooks](#6.4.1).

Sources: [LICENSE_HEADER:1-14]()

## Licensing of Components

The TensorRT-Edge-LLM SDK consists of multiple components, all covered under the Apache 2.0 license:

Title: "SDKComponentLicensing"
```mermaid
graph TD
    SDK["TensorRT-Edge-LLM SDK Apache-2.0"] --> PyTools["Python Export Tools"]
    SDK --> Core["C++ Core Libraries edgellmCore"]
    SDK --> Kernels["C++ Kernels edgellmKernels"]
    SDK --> Plugins["TensorRT Plugins"]
    SDK --> Exec["Executable Apps llm_inference"]
    
    PyTools -.-> Apache["LICENSE Apache-2.0"]
    Core -.-> Apache
    Kernels -.-> Apache
    Plugins -.-> Apache
    Exec -.-> Apache
```

### Third-Party Dependencies

The project depends on external libraries with their own licenses. These dependencies are **not** covered by the Apache 2.0 license of TensorRT-Edge-LLM itself. For detailed information about third-party library licenses, see [Third-Party Libraries](#8.1).

Key external dependencies include:
- **CUDA Runtime**: NVIDIA proprietary license
- **TensorRT**: NVIDIA proprietary license
- **GoogleTest**: BSD-3-Clause license
- **nlohmann::json**: MIT license
- **stb_image**: MIT/Public Domain
- **stb_image_resize2**: MIT/Public Domain

Sources: [LICENSE:1-202](), [LICENSE_HEADER:1-14]()

## Compliance Guidelines

### For Users

When using TensorRT-Edge-LLM in your projects:

1. **Include License File**: Ensure the `LICENSE` file is included in distributions [LICENSE:95-96]().
2. **Preserve Copyright Notices**: Do not remove NVIDIA copyright notices from source files [LICENSE:101-105]().
3. **Attribute Properly**: If including source files, maintain the license headers [LICENSE_HEADER:1-14]().
4. **No Trademark Use**: Do not use "NVIDIA" or "TensorRT" trademarks without permission (beyond factual description) [LICENSE:139-142]().
5. **Check Dependencies**: Review licenses of external dependencies (CUDA, TensorRT, etc.) separately.

### For Modifying and Redistributing

When creating derivative works:

1. **Mark Changes**: Add prominent notices to modified files indicating changes [LICENSE:98-99]().
2. **Retain Original License**: Keep the Apache 2.0 license with your distribution [LICENSE:95-96]().
3. **Add Your Copyright**: You may add your own copyright statement for your modifications [LICENSE:124]().
4. **Optional Dual Licensing**: You may license your modifications under different terms, provided the original Work remains Apache 2.0 compliant [LICENSE:126-129]().

### For Contributors

When contributing code to the repository:

1. **Automatic Licensing**: Your contributions are automatically licensed under Apache 2.0 [LICENSE:131-135]().
2. **DCO Sign-off**: Developer Certificate of Origin sign-off is required (see [Pull Request Process](#6.3.2)).
3. **License Headers**: Pre-commit hooks automatically insert required headers based on `LICENSE_HEADER`.

Title: "ContributionWorkflow"
```mermaid
graph TD
    Contributor["Contributor"] --> WriteCode["Write Code"]
    WriteCode --> PreCommit["Pre-commit hook insert-license"]
    PreCommit --> HeaderApplied["LICENSE_HEADER applied"]
    HeaderApplied --> GitCommit["Git Commit with DCO"]
    GitCommit --> PR["Pull Request Review"]
    PR --> Merge["Merge to Main"]
    Merge -.-> Governed["Governed by LICENSE"]
```

Sources: [LICENSE:90-137](), [LICENSE_HEADER:1-14]()

## Legal Definitions

The Apache License 2.0 defines key terms used throughout the license text [LICENSE:8-65]():

| Term | Definition |
|------|------------|
| **License** | Terms and conditions for use, reproduction, and distribution (Sections 1-9) |
| **Licensor** | Copyright owner or entity authorized by copyright owner |
| **Legal Entity** | Acting entity and all entities under common control (50%+ ownership) |
| **You/Your** | Individual or Legal Entity exercising permissions granted by the License |
| **Source Form** | Preferred form for modifications (source code, documentation, configuration files) |
| **Object Form** | Result of mechanical transformation (compiled code, generated docs, conversions) |
| **Work** | Work of authorship made available under the License |
| **Derivative Works** | Work based on or derived from the Work representing original authorship |
| **Contribution** | Work of authorship intentionally submitted for inclusion by copyright owner or authorized entity |
| **Contributor** | Licensor and any individual/entity whose Contribution has been incorporated |

Sources: [LICENSE:8-65]()

## Implications for Deployment

### Building and Running TensorRT Engines

The Apache 2.0 license permits:
- Building TensorRT engines from exported ONNX models using `llm_build`.
- Running inference using `llm_inference` on deployed edge devices.
- Modifying the runtime code for custom deployment scenarios.
- Integrating the SDK into commercial products.

### Distribution of Binaries

When distributing compiled binaries (e.g., `llm_inference` executable):

1. **License File Required**: Include the `LICENSE` file with binary distributions [LICENSE:95-96]().
2. **Copyright Notice**: Include NVIDIA copyright notice [LICENSE_HEADER:1]().
3. **Disclaimer**: The "AS IS" warranty disclaimer applies [LICENSE:144-152]().
4. **Source Availability**: Not required (Apache 2.0 permits binary-only distribution).
5. **Patent License**: Binary distribution includes the patent license grant [LICENSE:74-88]().

Sources: [LICENSE:67-88](), [LICENSE:90-96](), [LICENSE_HEADER:1]()

## Additional Legal Resources

| Resource | Purpose |
|----------|---------|
| Full License Text | [LICENSE:1-202]() |
| License Header Template | [LICENSE_HEADER:1-14]() |
| Apache License Official Site | http://www.apache.org/licenses/LICENSE-2.0 |
| SPDX License List | https://spdx.org/licenses/Apache-2.0.html |
| Third-Party Licenses | [Third-Party Libraries](#8.1) |
| Security Policy | [Security Policy](#8.4) |

Sources: [LICENSE:1-202](), [LICENSE_HEADER:1-14]()

---

# Page: Security Policy

# Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/security-suite.yml](.github/workflows/security-suite.yml)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document outlines the security policy for the TensorRT-Edge-LLM project, including procedures for reporting security vulnerabilities, contact information for NVIDIA's Product Security Incident Response Team (PSIRT), guidelines for secure communication, and the automated security-suite CI workflow. This policy applies to all source code, binaries, and artifacts within the TensorRT-Edge-LLM repository.

For information about community standards and acceptable behavior, see [Community Guidelines](#8.5). For legal and licensing information, see [Legal and Licensing](#8.3).

---

## NVIDIA Security Commitment

NVIDIA is dedicated to the security and trust of all software products and services, including open-source repositories managed through the NVIDIA organization [SECURITY.md:1-3](). The company maintains an active Product Security Incident Response Team (PSIRT) that handles vulnerability reports, coordinates disclosure, and manages security updates for all NVIDIA products.

Sources: [SECURITY.md:1-3]()

---

## Vulnerability Reporting

### Reporting Channels

Security vulnerabilities in TensorRT-Edge-LLM or any NVIDIA product **must not be reported through GitHub issues or pull requests** [SECURITY.md:5-6](). Instead, use the official NVIDIA security reporting channels to ensure proper handling of sensitive information.

**Reporting Decision Flow**

```mermaid
graph TB
    VULN["Security Vulnerability Discovered"]
    GITHUB["GitHub Issues/PRs"]
    WEB["NVIDIA Web Form"]
    EMAIL["PSIRT Email"]
    
    VULN -->|"❌ DO NOT USE"| GITHUB
    VULN -->|"✓ Use Web Form"| WEB
    VULN -->|"✓ Use Email"| EMAIL
    
    WEB --> FORM["nvidia.com/object/submit-security-vulnerability.html"]
    EMAIL --> PSIRT["psirt@nvidia.com"]
    EMAIL -->|"Optional PGP"| PGP["Encrypted with NVIDIA Public PGP Key"]
    
    FORM --> REVIEW["PSIRT Review and Coordination"]
    PSIRT --> REVIEW
    PGP --> REVIEW
```
Sources: [SECURITY.md:5-12]()

**Primary Reporting Methods:**

| Method | Contact Point | Notes |
|--------|---------------|-------|
| Web Form | [Security Vulnerability Submission Form](https://www.nvidia.com/object/submit-security-vulnerability.html) | Preferred for structured reporting [SECURITY.md:10-10]() |
| Email | `psirt@nvidia.com` | Direct communication with PSIRT [SECURITY.md:11-11]() |
| Encrypted Email | PGP-encrypted to `psirt@nvidia.com` | [NVIDIA Public PGP Key](https://www.nvidia.com/en-us/security/pgp-key) [SECURITY.md:12-12]() |

Sources: [SECURITY.md:5-12]()

---

### Required Information for Vulnerability Reports

When reporting a potential security vulnerability, include the following information to facilitate efficient triage and remediation [SECURITY.md:13-13]():

**Information Architecture for Reports**

```mermaid
graph LR
    REPORT["Vulnerability Report"]
    
    REPORT --> PRODUCT["Product/Driver Name and Version/Branch"]
    REPORT --> TYPE["Vulnerability Type (code execution, DoS, buffer overflow, etc.)"]
    REPORT --> REPRO["Reproduction Instructions"]
    REPORT --> POC["Proof-of-Concept or Exploit Code"]
    REPORT --> IMPACT["Potential Impact and Exploitation Method"]
    
    PRODUCT --> EXAMPLE1["Example: TensorRT-Edge-LLM v0.10.0 edgellmCore library"]
    TYPE --> EXAMPLE2["Example: Buffer overflow in AttentionPlugin"]
    REPRO --> EXAMPLE3["Example: Step-by-step commands to trigger vulnerability"]
```
Sources: [SECURITY.md:13-18]()

**Vulnerability Report Checklist:**

1. **Product/Driver Name and Version/Branch**: Specify the exact component affected (e.g., `edgellmCore`, `AttentionPlugin`, `llm_inference` executable) and the version or git commit hash [SECURITY.md:14-14]().
2. **Type of Vulnerability**: Classify the vulnerability (e.g., code execution, denial of service, buffer overflow, information disclosure, privilege escalation) [SECURITY.md:15-15]().
3. **Instructions to Reproduce**: Provide step-by-step instructions that allow PSIRT engineers to reproduce the vulnerability consistently [SECURITY.md:16-16]().
4. **Proof-of-Concept or Exploit Code**: Include working exploit code or a minimal reproducible example demonstrating the vulnerability [SECURITY.md:17-17]().
5. **Potential Impact**: Describe how an attacker could exploit the vulnerability and the potential consequences (e.g., arbitrary code execution on edge devices, data exfiltration, model inference manipulation) [SECURITY.md:18-18]().

Sources: [SECURITY.md:13-18]()

---

## Coordinated Vulnerability Disclosure

### Disclosure Process

NVIDIA follows a coordinated vulnerability disclosure policy to balance security improvements with responsible information sharing.

**Vulnerability Lifecycle**

```mermaid
sequenceDiagram
    participant Reporter
    participant PSIRT as "NVIDIA PSIRT"
    participant Engineering as "Engineering Team"
    participant Public
    
    Reporter->>PSIRT: Submit vulnerability report
    PSIRT->>PSIRT: Triage and validate
    PSIRT->>Engineering: Coordinate remediation
    Engineering->>Engineering: Develop fix
    Engineering->>PSIRT: Fix ready for testing
    PSIRT->>Reporter: Request verification (if applicable)
    Reporter->>PSIRT: Confirm fix
    PSIRT->>Public: Coordinated disclosure
    PSIRT->>Reporter: Acknowledgement (if requested)
```
Sources: [SECURITY.md:20-20]()

**Timeline and Acknowledgement:**

- NVIDIA PSIRT coordinates with reporters on appropriate disclosure timelines.
- External reporters who contribute to addressing security issues may receive acknowledgement under NVIDIA's coordinated vulnerability disclosure policy [SECURITY.md:20-20]().
- While NVIDIA does not currently operate a bug bounty program, the company values and recognizes contributions from security researchers [SECURITY.md:20-20]().

Sources: [SECURITY.md:20-20]()

---

## Security-Suite CI Workflow

The TensorRT-Edge-LLM repository integrates automated security checks via a dedicated GitHub Actions workflow defined in [.github/workflows/security-suite.yml:36-60](). This workflow executes on every push to `main` and pull-request branches, acting as a mandatory gate before standard continuous integration (`ci.yml`) and internal CI pipelines run [.github/workflows/security-suite.yml:22-26](), [.github/workflows/security-suite.yml:54-63]().

### Workflow Architecture

```mermaid
graph TB
    PUSH["Push / PR Event"] --> SEC["security-suite Job"]
    
    subgraph "security-suite (.github/workflows/security-suite.yml)"
        SEC --> SEC_SCAN["Secret Scanning (linux-amd64-cpu4)"]
        SEC --> SAST_SCAN["SAST Scan: actions, python, c-cpp"]
    end
    
    SEC_SCAN -->|Pass| CI_GATE["CI Gate"]
    SAST_SCAN -->|Pass| CI_GATE
    
    CI_GATE --> CI["Standard CI Job (ci.yml)"]
    CI_GATE --> INTERNAL["Internal CI Validation"]
```
Sources: [.github/workflows/security-suite.yml:36-63]()

### Configuration and Scans

The `security-suite` job leverages NVIDIA's standardized security workflow (`NVIDIA/security-workflows/.github/workflows/security-suite.yml`) [.github/workflows/security-suite.yml:44-44]() with the following parameters:

- **Secret Scanning**: Enabled via `enable-secret-scan: true` running on runner `linux-amd64-cpu4` with an unverified failure policy [.github/workflows/security-suite.yml:46-49]().
- **Static Application Security Testing (SAST)**: Enabled via `enable-sast-scan: true` targeting `actions`, `python`, and `c-cpp` languages on `ubuntu-latest` without build-mode [.github/workflows/security-suite.yml:47-52]().
- **Security Events**: Workflow permissions include `security-events: write` and `id-token: write` to integrate code scanning alerts directly into GitHub security dashboards [.github/workflows/security-suite.yml:39-43]().

Sources: [.github/workflows/security-suite.yml:1-117]()

---

## Security Resources and Contact Information

### NVIDIA Product Security Portal

For comprehensive security information, policies, and updates, visit NVIDIA's Product Security portal at [https://www.nvidia.com/en-us/security](https://www.nvidia.com/en-us/security) [SECURITY.md:22-24]().

The portal provides:
- Product security updates and bulletins
- Coordinated vulnerability disclosure policies
- Security best practices for NVIDIA products
- Contact information for the PSIRT team

Sources: [SECURITY.md:22-24]()

### PSIRT Policy Documentation

Detailed PSIRT policies, including response timelines, severity classification, and disclosure procedures, are available at: [https://www.nvidia.com/en-us/security/psirt-policies](https://www.nvidia.com/en-us/security/psirt-policies) [SECURITY.md:20-20]().

Sources: [SECURITY.md:20-20]()

---

## Security Considerations for TensorRT-Edge-LLM

### Attack Surface Overview

The TensorRT-Edge-LLM runtime presents several potential attack surfaces that should be considered when deploying on edge devices.

**Data Flow and Security Boundaries**

```mermaid
graph TB
    subgraph "External Inputs"
        USER_INPUT["User Text Input via llm_inference"]
        IMAGE_INPUT["Image Data (VLM models)"]
        ENGINE_FILES["TensorRT Engine Files (.engine)"]
        ONNX_INPUT["ONNX Model Files (during build)"]
    end
    
    subgraph "TensorRT-Edge-LLM Components"
        TOKENIZER["edgellmTokenizer Library"]
        RUNTIME["edgellmCore Library"]
        PLUGIN["AttentionPlugin Custom Layer"]
        BUILDER["edgellmBuilder Library"]
    end
    
    subgraph "NVIDIA Dependencies"
        TRT["TensorRT nvinfer library"]
        CUDA["CUDA Runtime Device Kernels"]
    end
    
    USER_INPUT --> TOKENIZER
    IMAGE_INPUT --> RUNTIME
    ENGINE_FILES --> RUNTIME
    ONNX_INPUT --> BUILDER
    
    TOKENIZER --> RUNTIME
    RUNTIME --> PLUGIN
    RUNTIME --> TRT
    PLUGIN --> CUDA
    BUILDER --> TRT
```
Sources: [SECURITY.md:1-24]()

**Key Attack Vectors:**

| Component | Potential Risk | Mitigation |
|-----------|---------------|------------|
| `edgellmTokenizer` | Malicious text input causing buffer overflows or crashes | Input validation and length sanitization |
| TensorRT Engine Files | Maliciously crafted `.engine` files exploiting deserialization | Validate engine sources and use secure boot/checksums |
| ONNX Model Files | Compromised model files during `llm_build` phase | Verify model provenance and file integrity |
| Image Processing | Malicious image data exploiting processing logic | Use validated image loaders (e.g., `stb_image`) and check dimensions |
| CUDA Kernels | Memory safety issues in custom kernels | Code review and testing of `edgellmKernels` |

**Best Practices for Deployment:**

1. **Validate Input Sources**: Only accept TensorRT engine files from trusted sources.
2. **Sandbox Runtime Environment**: Run `llm_inference` with minimal privileges required for GPU access.
3. **Monitor Resource Usage**: Implement resource limits to prevent denial-of-service via memory exhaustion (e.g., managing `ContextCacheManager` limits).
4. **Regular Updates**: Keep TensorRT and CUDA dependencies up-to-date with security patches.
5. **Secure Communication**: Use encrypted channels for transmitting sensitive inputs/outputs.

Sources: [SECURITY.md:1-24]()

---

## Reporting Issues vs. Security Vulnerabilities

### Decision Tree for Issue Classification

```mermaid
graph TD
    ISSUE["Found an Issue"]
    
    ISSUE --> Q1{"Does it involve security or privacy?"}
    
    Q1 -->|"Yes"| Q2{"Can it be exploited to cause harm?"}
    Q1 -->|"No"| GITHUB["Use GitHub Issues Bug Report Template"]
    
    Q2 -->|"Yes"| SECURITY["Security Vulnerability Use PSIRT Channels"]
    Q2 -->|"Unsure"| SECURITY
    
    Q2 -->|"No"| Q3{"Is it a bug or feature request?"}
    
    Q3 -->|"Bug"| GITHUB
    Q3 -->|"Feature"| GITHUB
    
    SECURITY --> WEB["Web: nvidia.com/object/submit-security-vulnerability.html"]
    SECURITY --> EMAIL["Email: psirt@nvidia.com"]
```
Sources: [SECURITY.md:5-6]()

**Examples of Security Issues:**
- Buffer overflows in tokenization or inference code.
- Memory corruption in CUDA kernels within `edgellmKernels`.
- Privilege escalation vulnerabilities.
- Information disclosure through model outputs or KV-cache leakage.
- Denial-of-service through malicious inputs.

**Examples of Non-Security Issues:**
- Performance regressions or optimization requests.
- Compatibility problems with specific models.
- Documentation errors or improvements.
- Feature requests for new models or quantization types.

For non-security bugs and features, use the GitHub issue templates [SECURITY.md:5-5]().

Sources: [SECURITY.md:5-5]()

---

## Summary

The TensorRT-Edge-LLM project follows NVIDIA's comprehensive security policy, prioritizing responsible disclosure and coordinated remediation of security vulnerabilities. All security concerns must be reported through official NVIDIA PSIRT channels (`psirt@nvidia.com` or the web submission form), **never through GitHub issues or pull requests** [SECURITY.md:5-6](). In addition, automated checks in `.github/workflows/security-suite.yml` enforce secret scanning and static code analysis on every push and pull request [.github/workflows/security-suite.yml:36-53](). For general product security information and policies, consult the [NVIDIA Product Security portal](https://www.nvidia.com/en-us/security).

Sources: [SECURITY.md:1-24](), [.github/workflows/security-suite.yml:1-117]()

---

# Page: Community Guidelines

# Community Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

</details>



## Purpose and Scope

This document describes the community participation standards and code of conduct for the TensorRT-Edge-LLM project. It establishes behavioral expectations for all contributors, maintainers, and participants in project spaces. For technical contribution processes (branching, pull requests, code review), see [Contributing Workflow](#6.3). For code formatting and style requirements, see [Coding Standards](#6.2).

The TensorRT-Edge-LLM project adopts the Contributor Covenant Code of Conduct (version 2.1) to ensure an inclusive, respectful, and harassment-free environment for all participants.

**Sources**: [CODE_OF_CONDUCT.md:1-3]()

---

## Community Pledge

The project community pledges to make participation a harassment-free experience for everyone, regardless of:

| Category | Protected Attributes |
|----------|---------------------|
| **Physical Characteristics** | Age, body size, visible or invisible disability |
| **Identity** | Gender identity and expression, sexual identity and orientation, ethnicity, race, caste, color |
| **Background** | Education, socio-economic status, nationality, personal appearance, religion |
| **Professional** | Level of experience |

The community commits to acting and interacting in ways that contribute to an open, welcoming, diverse, inclusive, and healthy environment.

**Sources**: [CODE_OF_CONDUCT.md:5-13]()

---

## Behavioral Standards

### Expected Behaviors

Contributors are expected to demonstrate the following behaviors in all project interactions:

Title: Natural Language Space to Code Entity Space Behavioral Mapping
```mermaid
graph TD
    subgraph "Natural Language Values"
        Kindness["Empathy and Kindness"]
        Respect["Respectful Discourse"]
        Feedback["Constructive Feedback"]
        Accountability["Accepting Responsibility"]
    end
    
    subgraph "Code Entity Space (Enforcement Actions)"
        PR_Review["PR Review Comments"]
        Issue_Disc["GitHub Issues"]
        Wiki_Edit["Wiki Contributions"]
        Commit_Msg["Commit Messages"]
    end

    Kindness --- PR_Review
    Respect --- Issue_Disc
    Feedback --- Wiki_Edit
    Accountability --- Commit_Msg
    
    PR_Review --> COC_Check{"Aligned with Code of Conduct?"}
    Issue_Disc --> COC_Check
    Wiki_Edit --> COC_Check
    Commit_Msg --> COC_Check
    
    COC_Check -- "Yes" --> Accept["Maintainer Approval"]
    COC_Check -- "No" --> Reject["Moderation Action (CODE_OF_CONDUCT.md:46-49)"]
```

**Sources**: [CODE_OF_CONDUCT.md:17-26]()

### Unacceptable Behaviors

The following behaviors are explicitly prohibited:

| Violation Type | Examples |
|----------------|----------|
| **Sexual Misconduct** | Use of sexualized language or imagery, sexual attention or advances of any kind |
| **Harassment** | Trolling, insulting or derogatory comments, personal or political attacks, public or private harassment |
| **Privacy Violations** | Publishing others' private information (physical or email address) without explicit permission |
| **Professional Misconduct** | Other conduct which could reasonably be considered inappropriate in a professional setting |

**Sources**: [CODE_OF_CONDUCT.md:28-37]()

---

## Scope of Application

Title: Community Spaces and Public Representation Scope
```mermaid
graph TB
    subgraph "Community Spaces"
        GH_ISSUES["GitHub Issues"]
        GH_PR["GitHub Pull Requests"]
        GH_DISC["GitHub Discussions"]
        WIKI["Wiki Contributions"]
        CODE_REVIEW["Code Reviews"]
    end
    
    subgraph "Official Representation"
        EMAIL["Official Email"]
        SOCIAL["Official Social Media"]
        EVENTS["Online/Offline Events"]
    end
    
    subgraph "Coverage"
        ALL_SPACES["All Community Spaces"]
        PUBLIC_REP["Public Representation"]
    end
    
    GH_ISSUES --> ALL_SPACES
    GH_PR --> ALL_SPACES
    GH_DISC --> ALL_SPACES
    WIKI --> ALL_SPACES
    CODE_REVIEW --> ALL_SPACES
    
    EMAIL --> PUBLIC_REP
    SOCIAL --> PUBLIC_REP
    EVENTS --> PUBLIC_REP
    
    ALL_SPACES --> COC_APPLIES["Code of Conduct<br/>Applies"]
    PUBLIC_REP --> COC_APPLIES
```

The Code of Conduct applies:
1. **Within all community spaces**: GitHub repositories, issues, pull requests, discussions, wiki edits, and code review comments [CODE_OF_CONDUCT.md:53-54]().
2. **When officially representing the community**: Using official email addresses, posting via official social media accounts, or acting as an appointed representative at events [CODE_OF_CONDUCT.md:54-57]().

**Sources**: [CODE_OF_CONDUCT.md:51-57]()

---

## Enforcement Process

### Reporting Violations

Instances of abusive, harassing, or otherwise unacceptable behavior should be reported through **GitHub's report functionality** [CODE_OF_CONDUCT.md:61-63]().

All complaints are:
- Reviewed and investigated **promptly and fairly** by administrators [CODE_OF_CONDUCT.md:64-65]().
- Handled with respect for the **privacy and security** of the reporter [CODE_OF_CONDUCT.md:67-68]().

**Sources**: [CODE_OF_CONDUCT.md:59-68]()

### Enforcement Workflow

Title: Natural Language Space to Code Entity Space Enforcement Logic
```mermaid
graph TD
    User_Action["User submits Commit/Comment"]
    
    subgraph "Enforcement Responsibility (CODE_OF_CONDUCT.md:39-49)"
        Maintainer_Review["Maintainer Review"]
        Moderation_Action["Moderation Decision"]
    end
    
    subgraph "Enforcement Guidelines (CODE_OF_CONDUCT.md:70-114)"
        Tier1["Tier 1: Correction"]
        Tier2["Tier 2: Warning"]
        Tier3["Tier 3: Temporary Ban"]
        Tier4["Tier 4: Permanent Ban"]
    end

    User_Action --> Maintainer_Review
    Maintainer_Review --> Moderation_Action
    Moderation_Action --> Tier1
    Moderation_Action --> Tier2
    Moderation_Action --> Tier3
    Moderation_Action --> Tier4
```

**Sources**: [CODE_OF_CONDUCT.md:39-49](), [CODE_OF_CONDUCT.md:70-114]()

---

## Community Impact Guidelines

Community leaders follow a four-tier escalation system when determining consequences for Code of Conduct violations:

### Tier 1: Correction

| Aspect | Details |
|--------|---------|
| **Community Impact** | Use of inappropriate language or other behavior deemed unprofessional or unwelcome in the community [CODE_OF_CONDUCT.md:77-79](). |
| **Consequence** | Private, written warning from community leaders providing clarity around the nature of the violation and explanation of why the behavior was inappropriate [CODE_OF_CONDUCT.md:80-82](). |
| **Possible Action** | A public apology may be requested [CODE_OF_CONDUCT.md:82-82](). |

**Sources**: [CODE_OF_CONDUCT.md:75-82]()

### Tier 2: Warning

| Aspect | Details |
|--------|---------|
| **Community Impact** | A violation through a single incident or series of actions [CODE_OF_CONDUCT.md:86-88](). |
| **Consequence** | Warning with consequences for continued behavior. No interaction with the people involved, including unsolicited interaction with those enforcing the Code of Conduct, for a specified period of time [CODE_OF_CONDUCT.md:89-91](). |
| **Restrictions** | Avoiding interactions in community spaces as well as external channels like social media [CODE_OF_CONDUCT.md:91-93](). |
| **Escalation** | Violating these terms may lead to a temporary or permanent ban [CODE_OF_CONDUCT.md:93-94](). |

**Sources**: [CODE_OF_CONDUCT.md:84-94]()

### Tier 3: Temporary Ban

| Aspect | Details |
|--------|---------|
| **Community Impact** | A serious violation of community standards, including sustained inappropriate behavior [CODE_OF_CONDUCT.md:98-100](). |
| **Consequence** | A temporary ban from any sort of interaction or public communication with the community for a specified period of time [CODE_OF_CONDUCT.md:101-103](). |
| **Restrictions** | No public or private interaction with the people involved, including unsolicited interaction with those enforcing the Code of Conduct [CODE_OF_CONDUCT.md:103-104](). |
| **Escalation** | Violating these terms may lead to a permanent ban [CODE_OF_CONDUCT.md:105-105](). |

**Sources**: [CODE_OF_CONDUCT.md:96-105]()

### Tier 4: Permanent Ban

| Aspect | Details |
|--------|---------|
| **Community Impact** | Demonstrating a pattern of violation of community standards, including sustained inappropriate behavior, harassment of an individual, or aggression toward or disparagement of classes of individuals [CODE_OF_CONDUCT.md:109-112](). |
| **Consequence** | A permanent ban from any sort of public interaction within the community [CODE_OF_CONDUCT.md:113-114](). |

**Sources**: [CODE_OF_CONDUCT.md:107-114]()

---

## Responsibilities of Community Leaders

Community leaders (repository maintainers and administrators) have the following responsibilities:

Community leaders have the authority to:
- **Remove, edit, or reject** comments, commits, code, wiki edits, issues, and other contributions that are not aligned to this Code of Conduct [CODE_OF_CONDUCT.md:46-48]().
- **Communicate reasons** for moderation decisions when appropriate [CODE_OF_CONDUCT.md:48-49]().
- Take **appropriate and fair corrective action** in response to inappropriate, threatening, offensive, or harmful behavior [CODE_OF_CONDUCT.md:41-45]().

**Sources**: [CODE_OF_CONDUCT.md:39-49]()

---

## Attribution and References

The TensorRT-Edge-LLM Code of Conduct is adapted from the **Contributor Covenant, version 2.1** [CODE_OF_CONDUCT.md:118-120]().

### External Resources

| Resource | URL |
|----------|-----|
| **Contributor Covenant Homepage** | https://www.contributor-covenant.org |
| **Version 2.1 Full Text** | https://www.contributor-covenant.org/version/2/1/code_of_conduct.html |
| **FAQ** | https://www.contributor-covenant.org/faq |
| **Translations** | https://www.contributor-covenant.org/translations |
| **Mozilla CoC Enforcement Ladder** | https://github.com/mozilla/diversity |

**Sources**: [CODE_OF_CONDUCT.md:116-133]()

---

# Page: Ignored Files and Artifacts

# Ignored Files and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This reference document details the version control exclusion patterns defined in [`.gitignore`](), [`.dockerignore`](), and [`.gitattributes`]() and explains the build artifacts, intermediate files, and temporary data generated during development, testing, and container builds. Understanding these patterns is essential for developers to know which files are ephemeral, which should be excluded from container image build contexts, and how specific generated source files are treated by linguistic tools.

For information about the build system that generates these build outputs, see [Build System](#5).

---

## Overview

The TensorRT-Edge-LLM project generates numerous intermediate files, cache directories, and build artifacts during compilation, model export, and testing processes. The `.gitignore` file ensures that only source code and configuration files are tracked in version control, while build outputs, data files, and environment-specific configurations remain local. Additionally, [`.gitattributes`]() handles how specific generated source files and golden files are tagged as machine-generated so they do not clutter repository statistics. The [`.dockerignore`]() file excludes heavy build directories, caches, and logs from container image build contexts.

**Sources**: [.gitignore:1-40](), [.gitattributes:1-2](), [.dockerignore:1-18]()

---

## Artifact Categories

The ignored files and artifacts span several functional categories across the project lifecycle:

| Category | Pattern Examples | Generation Source | Rationale |
|----------|-----------------|------------------|-----------|
| **Build Artifacts** | `build/`, `build*/`, `dist/`, `*.egg-info`, `/artifacts/` | CMake compilation, Python packaging | Platform-specific binaries, packaging outputs |
| **Model Artifacts** | `engines/`, `*.engine`, `*.onnx`, `*_engine/`, `*_onnx/` | Engine building, ONNX export | Large binary assets, model-specific files |
| **Kernel Artifacts** | `cpp/kernels/cuteDSLArtifact/`, `/kernelSrcs/cuteDSLPrebuilt/`, `*.cubin.cpp` | CuTe DSL compilation | Generated CUDA kernel sources |
| **Python Runtime** | `__pycache__/`, `venv*/`, `.venv*/`, `.pytest_cache` | Python interpretation, virtual envs | Auto-generated bytecode, local environments |
| **Development & IDE** | `.vscode`, `.nvcode/`, `.cache`, `CLAUDE.local.md` | Developer tools, local editors | User-specific preferences and local overrides |
| **Test & CI Data** | `data/`, `data.tar`, `*.csv`, `*.log`, `ci-artifacts/` | Testing, benchmarking, CI runs | Benchmarking logs, test datasets, CI outputs |
| **Documentation** | `docs/cpp_docs/`, `docs/build/`, `docs/source/cpp_api/` | Doxygen, Sphinx | Generated API documentation and HTML builds |

**Sources**: [.gitignore:1-40](), [.dockerignore:1-18]()

---

## Build and Compilation Artifacts

### CMake Build Outputs

```mermaid
graph LR
    ["CMakeLists.txt"] -- "cmake --build" --> ["build/"]
    ["build/"] --> ["Static Libraries<br/>libedgellmCore.a<br/>libedgellmKernels.a"]
    ["build/"] --> ["Shared Plugins<br/>NvInfer_edgellm_plugin.so"]
    ["build/"] --> ["Executables<br/>llm_build<br/>llm_inference"]
    ["build/"] --> ["Unit Tests<br/>test_*"]
    
    style ["build/"] stroke-dasharray: 5 5
```

**Diagram: CMake Build Directory Structure**

The `build/` directory and generic `build*/` patterns capture all CMake build trees [.gitignore:1-2]() [.dockerignore:12-13](). These directories store:
- **Static libraries**: `edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, `edgellmBuilder`
- **Shared plugins**: TensorRT custom plugin libraries like `NvInfer_edgellm_plugin.so`
- **Executables**: `llm_build` and `llm_inference` binaries
- **Test binaries**: GoogleTest executables (`test_*`)

Additionally, `/artifacts/` captures root-level packaged build outputs [.gitignore:9]().

**Sources**: [.gitignore:1-2,9](), [.dockerignore:12-13]()

### Python and Virtual Environments

Python packaging and runtime environments create transient files that are excluded from both git and docker contexts:
- **`dist/`**: Built distribution wheels (`.whl`) and source archives [.gitignore:8]() [.dockerignore:14]().
- **`*.egg-info`**: Package metadata directories generated during development installs [.gitignore:10]() [.dockerignore:11]().
- **`venv*/` and `.venv*/`**: Local Python virtual environments [.gitignore:34-35]().
- **Caches**: `__pycache__/` [.gitignore:14]() [.dockerignore:7](), `.pytest_cache`, `.ruff_cache`, and `.mypy_cache` [.dockerignore:3-5]().

**Sources**: [.gitignore:8,10,14,34-35](), [.dockerignore:3-7,11,14]()

---

## Kernel and CuTe DSL Artifacts

The CuTe DSL kernel generation engine produces C++ source files and prebuilt artifacts that are managed outside version control.

### CuTe DSL Generation

```mermaid
graph TD
    ["kernelSrcs/"] -- "python build_cutedsl.py" --> ["cpp/kernels/cuteDSLArtifact/"]
    ["cpp/kernels/cuteDSLArtifact/"] --> ["*.cubin.cpp"]
    ["kernelSrcs/"] -- "Prebuilt cache" --> ["/kernelSrcs/cuteDSLPrebuilt/"]
    
    style ["cpp/kernels/cuteDSLArtifact/"] stroke-dasharray: 5 5
    style ["/kernelSrcs/cuteDSLPrebuilt/"] stroke-dasharray: 5 5
```

**Diagram: CuTe DSL Artifact Pipeline**

- **`cpp/kernels/cuteDSLArtifact/`**: Local generation directory for CuTe DSL C++ kernels [.gitignore:30]().
- **`/kernelSrcs/cuteDSLPrebuilt/`**: Prebuilt kernel source cache directories [.gitignore:31]().
- **`*.cubin.cpp`**: Generated CUDA binary wrapper files. These are marked with `linguist-generated=true` in [`.gitattributes:1`]() to exclude them from GitHub repository language statistics.
- **`unittests/resources/mel_parity_golden.txt`**: Marked with `linguist-generated=true` in [`.gitattributes:2`]() as an auto-generated test validation golden file.

**Sources**: [.gitignore:30-31](), [.gitattributes:1-2]()

---

## Model Deployment Artifacts

Model weights, intermediate ONNX graphs, and compiled TensorRT execution engines are large binary artifacts excluded from version control:
- **`engines/` and `*.engine` / `*_engine/`**: Compiled TensorRT execution engines tied to specific hardware architectures [.gitignore:3,11-12]().
- **`*.onnx`, `*.onnx.data`, and `*_onnx/`**: Exported ONNX model graphs and weights [.gitignore:4-5,13]().
- **`feature-spec/`**: Experimental feature specifications and design models [.gitignore:7]().

**Sources**: [.gitignore:3-5,7-8,11-13]()

---

## Development, IDE, and Local Configuration Artifacts

Developer workspaces and local tools generate tracking files and configuration overrides that are excluded from version control:
- **`.vscode` and `.nvcode/`**: IDE workspace settings [.gitignore:15-16]().
- **`.cache`**: Tooling cache directory [.gitignore:17]() [.dockerignore:6]().
- **`.DS_Store/`**: macOS Finder metadata files [.gitignore:24]().
- **Claude Agent Overrides**: `CLAUDE.local.md`, `.claude/settings.local.json`, `.claude/projects`, and `.claude/scheduled_tasks.lock` [.gitignore:37-40](). Note that core Claude project commands remain tracked while personal overrides are ignored [.gitignore:36]().

**Sources**: [.gitignore:15-17,24,36-40](), [.dockerignore:6]()

---

## Data, Documentation, and CI Artifacts

Test assets, logs, and generated documentation are excluded to maintain a clean repository:
- **`data/` and `data.tar`**: Test datasets and asset archives [.gitignore:18-19]().
- **`*.csv`, `*.log`, and `*.tar.gz`**: Benchmarking metrics, execution logs, and archive bundles [.gitignore:20-21,23]() [.dockerignore:18]().
- **`ci-artifacts/`**: Continuous Integration outputs and test artifacts [.gitignore:32]().
- **Documentation Outputs**: `docs/cpp_docs/`, `docs/build/`, `docs/source/cpp_api/`, and generated reStructuredText files like `docs/source/cpp_api.rst` and `docs/source/python_api.rst` [.gitignore:25-29]() [.dockerignore:15-16]().

**Sources**: [.gitignore:18-21,23,25-29,32](), [.dockerignore:15-16,18]()

---

## Summary of Version Control Rules

```mermaid
graph TB
    subgraph ["Tracked in Git"]
        ["cpp/*.cpp"]
        ["cpp/*.h"]
        ["python/*.py"]
        ["CMakeLists.txt"]
    end
    
    subgraph ["Ignored (Local Only)"]
        ["build/"]
        ["*.engine"]
        ["*.onnx"]
        ["cpp/kernels/cuteDSLArtifact/"]
        ["*.log"]
        ["CLAUDE.local.md"]
    end
    
    ["Tracked in Git"] -.->|Generates| ["Ignored (Local Only)"]
```

**Diagram: Tracked vs. Ignored Logic**

**Sources**: [.gitignore:1-40](), [.gitattributes:1-2](), [.dockerignore:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the TensorRT Edge-LLM project. It serves as a reference for engineers to understand the mapping between high-level LLM concepts and their specific implementations in the C++ and Python source code.

## Core System Concepts

### Engine Building and Inference
The project splits the lifecycle of a model into two distinct phases: **Building** (generating an optimized TensorRT engine) and **Inference** (executing the engine on an edge device).

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **TensorRT** | NVIDIA's high-performance deep learning inference optimizer and runtime used to execute compiled engines. | [cpp/common/trtUtils.h:107-108]() |
| **CUDA** | NVIDIA's parallel computing platform and programming model underlying all GPU-accelerated operations. | [cpp/common/tensor.h:41-45]() |
| **LLM Inference** | The execution phase where prompt tokens and autoregressively generated tokens pass through the compiled models. | [CHANGELOG.md:33-35]() |
| **LLMBuilder** | The primary C++ class responsible for converting ONNX models into optimized TensorRT engines. | [cpp/builder/llmBuilder.h:148-149]() |
| **LLMBuilderConfig** | A configuration structure containing parameters like `maxBatchSize`, `maxInputLen`, and `maxKVCacheCapacity` used during the build process. | [cpp/builder/llmBuilder.h:37-45]() |
| **Context Phase** | Also known as "Prefill". The phase where the model processes the entire input prompt at once to populate the KV cache. | [cpp/kernels/contextAttentionKernels/contextFMHARunner.h:51-56]() |
| **Generation Phase** | Also known as "Decode". The autoregressive phase where the model generates one token at a time using the KV cache. | [cpp/builder/llmBuilder.h:54-55]() |
| **ONNX-less Builder** | An experimental workflow introduced to build engines directly from checkpoints, bypassing ONNX intermediate steps. | [CHANGELOG.md:6-6]() |

**Sources:** [cpp/builder/llmBuilder.h:37-149](), [cpp/kernels/contextAttentionKernels/contextFMHARunner.h:51-56](), [cpp/common/trtUtils.h:107-108](), [cpp/common/tensor.h:41-45](), [CHANGELOG.md:6-35]()

### Data Management and Architecture
The runtime uses a custom abstraction for memory management to handle both CPU and GPU allocations efficiently, alongside multi-device coordination and cache management.

*   **Tensor**: A wrapper class for linear layout tensors. It manages memory ownership (owned or reused) and supports reshapes if capacity allows. [cpp/common/tensor.h:221-226]()
*   **Coords**: A utility class to store tensor shapes (up to 8 dimensions). It provides conversion to TensorRT's `nvinfer1::Dims`. [cpp/common/tensor.h:85-118]()
*   **DeviceType**: An enumeration distinguishing between `kCPU` (0) and `kGPU` (1) memory locations. [cpp/common/tensor.h:41-45]()
*   **AuxStreamSet**: An RAII owner for non-blocking auxiliary CUDA streams used by the TensorRT execution context. [cpp/common/trtUtils.h:107-108]()
*   **Binding Names**: Centralized strings for tensor I/O (e.g., `kInputsEmbeds`, `kLogits`) used to ensure consistency between builder and runtime. [cpp/common/bindingNames.h:32-44]()
*   **ContextCacheManager**: A system for paged KV-cache reuse across multi-turn requests and media-aware reuse for VLMs. [CHANGELOG.md:11-11]()
*   **Multi-Device Parallelism**: Support for distributed tensor-parallel inference across multi-device deployments using NCCL collective backends. [CHANGELOG.md:45-45]()

**Sources:** [cpp/common/tensor.h:41-226](), [cpp/common/trtUtils.h:107-108](), [cpp/common/bindingNames.h:32-44](), [CHANGELOG.md:11-45]()

## Specialized Architectures and Decoding

### Decoding Strategies and Quantization
TensorRT Edge-LLM implements advanced decoding strategies and quantization frameworks to accelerate inference and reduce memory footprint.

*   **Decoding Strategies**: Pluggable generation logic including vanilla autoregressive decoding, EAGLE3 speculative decoding, Multi-Token Prediction (MTP), DFlash, and guided decoding via xgrammar. [CHANGELOG.md:5-38]()
*   **Quantization**: Model weight compression methods including FP8, NVFP4, INT4, AWK, and GPTQ applied via export and quantization scripts. [CHANGELOG.md:16-35]()
*   **Eagle (EagleDecoder)**: A strategy using a smaller draft model to predict multiple candidate tokens, verified by the base model using tree-based attention. [cpp/builder/llmBuilder.h:40-41]()
*   **MTP (Multi-Token Prediction)**: A technique used in models like Gemma 4 and Qwen 3.5 to predict multiple future tokens simultaneously. [CHANGELOG.md:5-5](), [CHANGELOG.md:24-24]()
*   **DFlash**: A speculative decoding strategy utilizing `DDTree` for hybrid models. [CHANGELOG.md:25-25](), [CHANGELOG.md:37-37]()
*   **DSpark**: Speculative decoding using `DDTree` drafting. [CHANGELOG.md:10-10]()
*   **BlockDiffusion**: Non-autoregressive decoding for DiffusionGemma models. [CHANGELOG.md:8-8]()

**Sources:** [cpp/builder/llmBuilder.h:40-41](), [CHANGELOG.md:5-38]()

### Multimodal and Experimental Models
*   **Cosmos3-Edge**: Multimodal reasoning and policy/action-generation support. [CHANGELOG.md:7-7]()
*   **Nemotron-3.5-ASR**: RNN-T based transcription runtime for audio processing. [CHANGELOG.md:9-9]()
*   **Alpamayo 1**: Trajectory prediction model using a flow-matching head for robotics. [CHANGELOG.md:60-60]()

**Sources:** [CHANGELOG.md:7-60]()

## Kernel and Plugin Terminology

### Attention and Cache Mechanisms
*   **FMHA (Fused Multi-Head Attention)**: Optimized kernels for the prefill phase. The legacy cubin backend was replaced with **CuTe DSL FMHA-v2**. [CHANGELOG.md:14-14](), [cpp/kernels/contextAttentionKernels/contextFMHARunner.h:51-56]()
*   **XQA**: Optimized attention kernels for the decode phase, supporting paged KV-cache and sliding-window attention. [CHANGELOG.md:26-26](), [CHANGELOG.md:43-43]()
*   **kTOKENS_PER_PAGE**: The fixed page size (128 tokens) for paged KV layouts. [cpp/common/pagedKvTypes.h:27-27]()

**Sources:** [CHANGELOG.md:14-43](), [cpp/kernels/contextAttentionKernels/contextFMHARunner.h:51-56](), [cpp/common/pagedKvTypes.h:27-27]()

### Optimization Techniques
*   **CUDA Graph**: Captured sequences of kernels to reduce CPU overhead. [cpp/common/trtUtils.h:99-102]()
*   **CuTe DSL**: A domain-specific language for generating high-performance CUDA kernels (FMHA, XQA, GEMM, MoE) without relying on external runtime compilation where applicable. [CHANGELOG.md:14-14](), [CHANGELOG.md:29-29]()
*   **LoRA (Low-Rank Adaptation)**: Support for dynamic insertion and static merging of adapters. [CHANGELOG.md:69-73]()

**Sources:** [cpp/common/trtUtils.h:99-102](), [CHANGELOG.md:14-73]()

## System Space to Code Entity Mapping

### Inference Request Flow
The following diagram maps the conceptual flow of an inference request to specific code entities.

Title: "Inference Request Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrompt["UserPrompt"] --> JSONRequest["JSON Request"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        llm_inference["llm_inference"] --> EngineExecutor["EngineExecutor"]
        EngineExecutor --> LLMBuilder["LLMBuilder"]
        EngineExecutor --> ContextCacheManager["ContextCacheManager"]
        LLMBuilder --> Tensor["trt_edgellm::rt::Tensor"]
        Tensor --> ContextFMHARunner["ContextFMHARunner"]
    end

    JSONRequest -.-> llm_inference
```
**Sources:** [cpp/builder/llmBuilder.h:148-149](), [cpp/common/tensor.h:221-226](), [cpp/kernels/contextAttentionKernels/contextFMHARunner.h:57-58](), [CHANGELOG.md:11-11]()

### Model Export and Build Flow
This diagram maps the model conversion steps to specific tooling and the new ONNX-less path.

Title: "Model Export Workflow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HF_Checkpoint["HF_Checkpoint"] --> Quantized_Weights["Quantized_Weights"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        llm_loader["llm_loader"] --> tensorrt_edgellm_quantize_llm["tensorrt_edgellm_quantize_llm"]
        tensorrt_edgellm_quantize_llm --> tensorrt_edgellm_export_llm["tensorrt_edgellm_export_llm"]
        tensorrt_edgellm_export_llm --> LLMBuilder["LLMBuilder"]
        HF_Checkpoint -- "ONNX-less Path" --> tensorrt_edgellm_build["tensorrt_edgellm_build"]
        tensorrt_edgellm_build --> LLMBuilder
    end

    Quantized_Weights -.-> tensorrt_edgellm_quantize_llm
```
**Sources:** [CHANGELOG.md:6-6](), [CHANGELOG.md:121-121](), [cpp/builder/llmBuilder.h:148-149]()

## Abbreviations Table

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **VLM** | Vision-Language Model | Models processing text and images. |
| **ASR** | Automatic Speech Recognition | Speech-to-text processing (e.g., Nemotron-3.5-ASR). [CHANGELOG.md:9-9]() |
| **TTS** | Text-to-Speech | Text-to-audio generation (e.g., Qwen3-TTS). [CHANGELOG.md:13-13]() |
| **NVFP4** | NVIDIA FP4 | 4-bit floating point format for Blackwell. [CHANGELOG.md:38-42]() |
| **MoE** | Mixture of Experts | Model architecture using sparse conditional computation. [CHANGELOG.md:16-17]() |
| **MTP** | Multi-Token Prediction | Predicting multiple tokens in one forward pass. [CHANGELOG.md:5-5]() |
| **GDN** | Gated Delta Net | Linear attention architecture. [CHANGELOG.md:21-21]() |

**Sources:** [CHANGELOG.md:5-42]()