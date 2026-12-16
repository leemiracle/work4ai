<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · page 4 Architecture · fetched 2026-11-22 -->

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

