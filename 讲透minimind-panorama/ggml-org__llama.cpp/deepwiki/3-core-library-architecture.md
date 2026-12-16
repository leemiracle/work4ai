<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 3 Core Library Architecture · fetched 2026-11-26 -->

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-kv-cache.cpp](tests/test-kv-cache.cpp)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)

</details>



This document describes the internal architecture of the `libllama` core library, focusing on how major components are organized and interact during model inference. It covers the foundational GGML tensor library, the inference context lifecycle, memory management, batch processing, and computation graph construction.

For information about specific subsystems, see: [libllama Public API](#3.1), [Model Loading and Representation](#3.2), [Tokenization and Vocabulary](#3.3), [Inference Context and Orchestration](#3.4), [Batch Processing Pipeline](#3.5), [Memory Management and KV Cache](#3.6), [Computation Graph Building](#3.7), [Token Sampling and Generation](#3.8), [Chat Templates and Message Parsing](#3.9), [Adapters and Fine-tuning](#3.10), and [Supported Model Architectures](#3.11).

---

## Architectural Overview

The `libllama` library is structured into a layered architecture designed for high-performance LLM inference. At the base, the GGML tensor library offers hardware-agnostic tensor representations (`ggml_tensor`) and efficient compute backends (`ggml_backend_t`). Above this layer, model loading parses GGUF files and maps weights using `llama_model` [src/llama-model.h:20-20]() and architecture registries [src/llama-arch.h:13-186](). The inference layer orchestrates input batching, memory management (`llama_memory_i`), and computation graph execution (`ggml_cgraph`) to produce outputs.

### Core Component Relationships

Title: Component Relationships and Code Entities

```mermaid
graph TB
    subgraph PublicAPI ["Public API Layer"]
        API["include/llama.h"]
    end

    subgraph ContextLayer ["Inference Context Layer"]
        LCTX["struct llama_context src/llama-context.cpp"]
        BALLOC["struct llama_batch_allocr src/llama-batch.h"]
        GRAPH_BUILDER["struct llm_graph_context src/models/models.h"]
    end

    subgraph MemoryLayer ["Memory Management Layer"]
        MEMORY_I["struct llama_memory_i src/llama-memory.h"]
        KV_CACHE["struct llama_kv_cache src/llama-kv-cache.h"]
    end

    subgraph ModelLayer ["Model Representation Layer"]
        LMODEL["struct llama_model src/llama-model.h"]
        VOCAB["struct llama_vocab src/llama-vocab.h"]
    end

    subgraph GGMLayer ["GGML Foundation Layer"]
        CGRAPH["struct ggml_cgraph ggml.h"]
        BACKEND["ggml_backend_t ggml-backend.h"]
        TENSOR["struct ggml_tensor ggml.h"]
    end

    API --> LCTX
    LCTX --> BALLOC
    LCTX --> GRAPH_BUILDER
    LCTX --> MEMORY_I
    LCTX --> LMODEL
    MEMORY_I --> KV_CACHE
    LMODEL --> VOCAB
    GRAPH_BUILDER --> CGRAPH
    CGRAPH --> BACKEND
    BACKEND --> TENSOR
    BALLOC --> MEMORY_I
    KV_CACHE --> TENSOR
```

Sources: [src/llama-context.cpp:169-186](), [src/llama-model.h:20-20](), [src/models/models.h:20-35]()

---

### Data Flow During Inference

Title: Inference Data Flow and Pipeline

```mermaid
flowchart LR
    subgraph Input ["Input Processing"]
        BATCH["struct llama_batch include/llama.h"]
        BALLOC["struct llama_batch_allocr src/llama-batch.h"]
        UBATCH["struct llama_ubatch src/llama-batch.h"]
    end

    subgraph Management ["Memory & Slot Allocation"]
        MCTX["struct llama_memory_context_i src/llama-memory.h"]
        KV["struct llama_kv_cache src/llama-kv-cache.h"]
    end

    subgraph Execution ["Graph Building & Compute"]
        BUILD["llm_build_graph src/llama-graph.cpp"]
        SET["struct llm_graph_input_embd src/llama-graph.h"]
        GRAPH["struct ggml_cgraph ggml.h"]
        COMP["ggml_backend_graph_compute ggml-backend.h"]
    end

    BATCH --> BALLOC
    BALLOC --> UBATCH
    UBATCH --> MCTX
    MCTX --> KV
    KV --> BUILD
    BUILD --> SET
    SET --> GRAPH
    GRAPH --> COMP
```

Sources: [src/llama-context.cpp:169-186](), [src/llama-graph.cpp:30-47](), [src/llama-graph.h:106-128]()

---

## 3.1. libllama Public API

The public C interface for `libllama` is defined in `include/llama.h` and `include/llama-cpp.h`. It provides stable entry points for model loading, inference context configuration, tokenization, batch decoding, and state management. Functions like `llama_backend_init` initialize runtime environments and deserialize GGUF models into `llama_model` handles [src/llama.cpp:122-135]().

For details, see [libllama Public API](#3.1).

Sources: [include/llama.h:1-163](), [src/llama.cpp:122-135]()

---

## 3.2. Model Loading and Representation

Model loading is handled via GGUF parsing utilities, mapping weight tensors into memory using memory-mapping (`mmap`) and memory-locking (`mlock`) facilities [src/llama-cpp.h:20-60](). The `llama_model` structure encapsulates hyperparameters (`llama_hparams`), vocabulary (`llama_vocab`), and model tensors across over 100 supported architectures [src/llama-arch.h:13-186]().

For details, see [Model Loading and Representation](#3.2).

Sources: [src/llama-cpp.h:20-60](), [src/llama-arch.h:13-186]()

---

## 3.3. Tokenization and Vocabulary

The vocabulary and tokenization system supports multiple tokenizer types such as SentencePiece (SPM), byte-level BPE, WordPiece (WPM), and Unigram (UGM), implemented in `src/llama-vocab.cpp` [src/llama-vocab.cpp:1-50](). It handles Unicode normalization, special token attributes, and pre-tokenizer hashes to convert raw text strings into `llama_token` sequences.

For details, see [Tokenization and Vocabulary](#3.3).

Sources: [src/llama-vocab.cpp:1-50]()

---

## 3.4. Inference Context and Orchestration

The `llama_context` structure manages active inference state, thread parameters, and context memory allocations [src/llama-context.cpp:169-186](). It orchestrates the decode and encode pipelines via methods like `llama_context::decode` and `llama_context::encode`, mapping input tokens and positions to computation graphs [src/llama-context.h:163-168]().

For details, see [Inference Context and Orchestration](#3.4).

Sources: [src/llama-context.cpp:169-186](), [src/llama-context.h:163-168]()

---

## 3.5. Batch Processing Pipeline

Batch processing utilizes `llama_batch` for logical grouping of tokens and `llama_ubatch` for physical micro-batches executed by hardware backends [src/llama-batch.h:1-50](). The batch allocator (`llama_batch_allocr`) manages sequence IDs and token positions to support continuous batching and parallel decoding [src/llama-context.cpp:176-177]().

For details, see [Batch Processing Pipeline](#3.5).

Sources: [src/llama-batch.h:1-50](), [src/llama-context.cpp:176-177]()

---

## 3.6. Memory Management and KV Cache

Memory management centers around memory context implementations in `src/llama-memory.h` and related headers, powering standard Transformer KV caches (`llama_kv_cache`) as well as recurrent and hybrid state configurations [src/models/delta-net-base.cpp:53-77](). It supports compressed KV caches, SWA (Sliding Window Attention), and state save/restore operations.

For details, see [Memory Management and KV Cache](#3.6).

Sources: [src/llama-memory.h:1-50](), [src/models/delta-net-base.cpp:53-77]()

---

## 3.7. Computation Graph Building

Computational graphs (`ggml_cgraph`) are constructed dynamically in model graph classes (such as `llm_build_delta_net_base`) based on model architecture and batch parameters [src/models/delta-net-base.cpp:8-14](). Input binding classes map tokens and positions, while graph reuse and fused operations optimize throughput [src/llama-context.cpp:121-167]().

For details, see [Computation Graph Building](#3.7).

Sources: [src/models/delta-net-base.cpp:8-14](), [src/llama-context.cpp:121-167]()

---

## 3.8. Token Sampling and Generation

Token sampling transforms raw output logits into predicted tokens through configurable sampler chains (`llama_sampler`). Sampling strategies, penalty application, and structured output constraints are orchestrated in the generation loop [src/llama-context.h:99-110]().

For details, see [Token Sampling and Generation](#3.8).

Sources: [src/llama-context.h:99-110]()

---

## 3.9. Chat Templates and Message Parsing

The chat template system parses conversation histories using built-in engines, PEG parsers, and Jinja-based templates. It handles system prompts, user/assistant turns, and automated function calling / tool use bindings.

For details, see [Chat Templates and Message Parsing](#3.9).

Sources: [src/llama-chat.h:1-30]()

---

## 3.10. Adapters and Fine-tuning

Runtime modifications to model behavior are supported via LoRA adapters (`llama_adapter_loras`) and control vectors (`llama_adapter_cvec`) [src/llama-context.cpp:173-174](). Utilities such as conversion scripts enable exporting and applying fine-tuned parameters.

For details, see [Adapters and Fine-tuning](#3.10).

Sources: [src/llama-context.cpp:173-174]()

---

## 3.11. Supported Model Architectures

The library supports over 100 model architectures (including standard transformers, Mamba/RWKV, MoE, and diffusion LLMs) defined in `src/models/` and registered via architecture identifiers [src/models/models.h:24-70](). Each architecture defines specific parameter mappings and graph construction logic.

For details, see [Supported Model Architectures](#3.11).

Sources: [src/models/models.h:24-70]()

---

