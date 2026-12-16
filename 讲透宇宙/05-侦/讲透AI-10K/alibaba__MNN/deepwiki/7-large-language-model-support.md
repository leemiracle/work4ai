<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 7 Large Language Model Support · fetched 2026-11-19 -->

# Large Language Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/llm.md](docs/transformers/llm.md)
- [docs/transformers/tokenizer.md](docs/transformers/tokenizer.md)
- [pymnn/examples/MNNLlm/llm_example.py](pymnn/examples/MNNLlm/llm_example.py)
- [pymnn/pip_package/MNN/__init__.py](pymnn/pip_package/MNN/__init__.py)
- [pymnn/pip_package/MNN/llm/__init__.py](pymnn/pip_package/MNN/llm/__init__.py)
- [pymnn/src/llm.h](pymnn/src/llm.h)
- [pymnn/test/unit_test.py](pymnn/test/unit_test.py)
- [pymnn/update_mnn_wrapper_assets.sh](pymnn/update_mnn_wrapper_assets.sh)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [tools/script/gen_unicode_data.py](tools/script/gen_unicode_data.py)
- [transformers/llm/.gitignore](transformers/llm/.gitignore)
- [transformers/llm/engine/CMakeLists.txt](transformers/llm/engine/CMakeLists.txt)
- [transformers/llm/engine/demo/apply_template.cpp](transformers/llm/engine/demo/apply_template.cpp)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/demo/tokenizer_demo.cpp](transformers/llm/engine/demo/tokenizer_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/sampler.cpp](transformers/llm/engine/src/sampler.cpp)
- [transformers/llm/engine/src/sampler.hpp](transformers/llm/engine/src/sampler.hpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/src/tokenizer/jinja.hpp](transformers/llm/engine/src/tokenizer/jinja.hpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)

</details>



MNN provides comprehensive Large Language Model (LLM) inference capabilities optimized for mobile and edge devices. This system enables efficient execution of transformer-based language models with support for quantization, speculative decoding, multimodal inputs, and KV cache management.

**Scope**: This page covers the LLM inference engine architecture, model loading, generation strategies, and export pipeline. For details on specific sub-topics, see the following child pages:
- [LLM Engine Architecture](#7.1) — Detail the `Llm` class design, backend integration, and execution flow.
- [Model Loading and Configuration](#7.2) — Explain `LlmConfig`, disk embeddings, and runtime setup.
- [KV Cache Management](#7.3) — Detail KV cache lifecycle and prefix caching.
- [Speculative Decoding Strategies](#7.4) — Explain autoregressive, lookahead, MTP, and EAGLE tree drafting.
- [Multimodal Capabilities](#7.5) — Cover vision/audio input processing and embedding injection.
- [Diffusion Model Runtime](#7.6) — Document Stable Diffusion and Sana Diffusion support.

---

## System Architecture

The LLM system is built around the `Llm` class which orchestrates model execution, token generation, and memory management.

### Architecture Overview

```mermaid
graph TB
    subgraph "Core LLM Engine"
        Llm["Llm Class<br/>(llm.hpp:132)"]
        LlmConfig["LlmConfig<br/>(llmconfig.hpp:48)"]
        LlmContext["LlmContext<br/>(llm.hpp:104)"]
    end
    
    subgraph "Input Processing"
        Tokenizer["Tokenizer<br/>(tokenizer.hpp)"]
        DiskEmbedding["DiskEmbedding<br/>(diskembedding.hpp)"]
    end
    
    subgraph "Execution Layer"
        Module["Module<br/>(MNN/expr/Module.hpp)"]
        ModulePool["mModulesPool<br/>(llm.cpp:310)"]
        RuntimeManager["RuntimeManager<br/>(MNN/expr/Executor.hpp)"]
    end
    
    subgraph "Generation Strategies"
        Generation["Generation<br/>(generate.hpp)"]
        ArGeneration["ArGeneration<br/>(Autoregressive)"]
        MtpGeneration["MtpGeneration<br/>(MTP)"]
        EagleGeneration["EagleGeneration<br/>(EAGLE)"]
    end
    
    subgraph "Memory & Cache"
        KVMeta["KVMeta<br/>(kvmeta.hpp)"]
        Sampler["Sampler<br/>(sampler.hpp)"]
    end
    
    Llm --> LlmConfig
    Llm --> LlmContext
    Llm --> Tokenizer
    Llm --> DiskEmbedding
    Llm --> Module
    Llm --> RuntimeManager
    Llm --> Generation
    Llm --> KVMeta
    Llm --> Sampler
    
    Generation --> ArGeneration
    Generation --> MtpGeneration
    Generation --> EagleGeneration
```
**Sources**: [transformers/llm/engine/include/llm/llm.hpp:132-204](), [transformers/llm/engine/src/llm.cpp:33-85](), [transformers/llm/engine/src/llm.cpp:310-323]()

---

## Core Components

### Llm Class
The `Llm` class is the primary interface for LLM inference, providing methods for model loading, configuration, and text generation [transformers/llm/engine/include/llm/llm.hpp:132-204](). It serves as the base for multimodal extensions like `Omni` [transformers/llm/engine/src/llm.cpp:87-96]().

### LlmContext
Maintains generation state and performance metrics such as `prefill_us`, `decode_us`, and `status` (e.g., `RUNNING`, `TIMEOUT`, `INTERNAL_ERROR`) [transformers/llm/engine/include/llm/llm.hpp:92-128](). It also holds the `log_buffer` for capturing framework output [transformers/llm/engine/include/llm/llm.hpp:129-130]().

### Module Pool System
The engine optimizes inference by maintaining a `mModulesPool` of `Module` instances for different sequence lengths and output modes to avoid costly reshapes during prefill and decode stages [transformers/llm/engine/src/llm.cpp:310-323]().

---

## Model Loading and Configuration

The `LlmConfig` class reads parameters from `config.json` and `llm_config.json`, defining hardware backends, thread counts, and memory modes [transformers/llm/engine/src/llmconfig.hpp:48-150]().

**Loading Sequence**:
1. **Runtime Initialization**: Create `RuntimeManager` and set hints for memory allocators (`MEM_ALLOCATOR_TYPE`), attention modes (`ATTENTION_OPTION`), and thread counts [transformers/llm/engine/src/llm.cpp:158-188]().
2. **Tokenizer**: Load vocabulary and apply chat templates using `jinja` configurations [transformers/llm/engine/src/llm.cpp:110-123]().
3. **Module Loading**: Load `llm.mnn` and external weights [transformers/llm/engine/src/llm.cpp:296-308]().
4. **Module Pool**: Populate `mModulesPool` with cloned modules for specific sequence lengths [transformers/llm/engine/src/llm.cpp:310-323]().

For details, see [Model Loading and Configuration](#7.2).

---

## Generation Strategies

MNN supports multiple generation strategies for speed-accuracy tradeoffs.

| Strategy | Logic | Code Entity |
| :--- | :--- | :--- |
| **Autoregressive** | Predicts one token at a time. | `ArGeneration` [transformers/llm/engine/src/speculative_decoding/generate.cpp:41-116]() |
| **MTP** | Multi-Token Prediction using a secondary module. | `MtpGeneration` [transformers/llm/engine/src/speculative_decoding/mtp.cpp:14-121]() |
| **EAGLE** | Tree-based speculation with parallel verification. | `EagleGeneration` [transformers/llm/engine/src/speculative_decoding/eagle.cpp:24-45]() |
| **Lookahead** | N-gram cache matching and verification. | `LookaheadGeneration` [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:17-44]() |

For details, see [Speculative Decoding Strategies](#7.4).

---

## KV Cache Management

The Key-Value (KV) cache stores attention states. `KVMeta` tracks `previous`, `add`, and `remove` operations to manage cache lifecycle [transformers/llm/engine/src/llm.cpp:158-188]().

**Key Features**:
- **Prefix Caching**: Saves and reuses KV cache for system prompts and conversation history [transformers/llm/engine/src/llm.cpp:746-857]().
- **KV Cache Mmap**: Allows the cache to overflow to disk using memory-mapped files via `EXTERNAL_PATH_KVCACHE_DIR` [transformers/llm/engine/src/llm.cpp:176-178]().

For details, see [KV Cache Management](#7.3).

---

## Multimodal and Diffusion Support

### Omni Class
The `Omni` class extends `Llm` to support vision and audio. It manages additional modules like `mVisionModule` and `mAudioModule` [transformers/llm/engine/src/omni.cpp:79-151]().
- **Vision**: Processes images into embeddings via specialized routines like `defaultVisionProcess` or `qwen2VisionProcess` [transformers/llm/engine/src/omni.cpp:172-191]().
- **Audio/Talker**: Integrates TTS and audio processing via the `Talker` class, supporting asynchronous generation pipelines [transformers/llm/engine/src/omni.hpp:73-144]().

### Diffusion Runtime
MNN supports high-performance diffusion models including Stable Diffusion, SD3.5, Sana, and Wan (text-to-video). These runtimes are optimized for low-memory mobile execution with specific memory modes [docs/transformers/llm.md:52-57]().

For details, see [Multimodal Capabilities](#7.5) and [Diffusion Model Runtime](#7.6).

---

## Performance Optimization

### Sampling
The `Sampler` class implements `greedy`, `topK`, `topP`, and `minP` strategies. It can also combine multiple samplers into a `mixed` pipeline [transformers/llm/engine/src/sampler.cpp:52-155]().

### Tuning
The `tuning()` method finds optimal runtime parameters (e.g., `OP_ENCODER_NUMBER`) for specific hardware by testing different candidate values [transformers/llm/engine/src/llm.cpp:369-417]().

### Benchmarking
Tools like `llm_bench` and `llm_demo` allow for performance profiling and TTFA (Time to First Answer) measurements [transformers/llm/engine/demo/llm_demo.cpp:71-164]().

---

## Export Pipeline

The `llmexport.py` tool converts PyTorch models to optimized MNN format.

```mermaid
graph LR
    PT["PyTorch Model"] --> EXP["llmexport.py<br/>(Export Tool)"]
    EXP --> QNT["Quantization<br/>(AWQ/HQQ/Omni)"]
    QNT --> MNN["MNNConvert<br/>(Optimization)"]
    MNN --> OUT["Output Directory<br/>(llm.mnn, weights, config)"]
```
**Sources**: [docs/transformers/llm.md:9-42](), [transformers/llm/export/llmexport.py:25-300]()

For details, see [Model Conversion and Optimization](#5).

---

