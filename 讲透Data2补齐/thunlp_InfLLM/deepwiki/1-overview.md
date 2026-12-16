<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive introduction to InfLLM, a training-free memory-based system that enables Large Language Models (LLMs) to process infinite-length sequences while maintaining long-distance dependencies. This overview covers the system's purpose, core architecture, and key components.

For detailed information about specific components, see [Core System Architecture](#2), [Attention Mechanisms](#3), [Model Integration](#4), and [User Interfaces](#5). For evaluation and benchmarking details, see [Benchmarking and Evaluation](#6).

## Purpose and Problem Statement

InfLLM addresses a fundamental limitation in current Large Language Models: their inability to process extremely long sequences due to pre-training on sequences with restricted maximum length. Traditional approaches use sliding attention windows that discard distant tokens, failing to capture long-distance dependencies essential for deep semantic understanding.

InfLLM provides a **training-free solution** that stores distant contexts in additional memory units and employs an efficient lookup mechanism for attention computation. This enables LLMs to process sequences up to 1,024K tokens while maintaining the ability to capture long-distance dependencies.

Sources: [README.md:21-21]()

## System Architecture Overview

The following diagram illustrates InfLLM's high-level architecture and how its core components interact:

### InfLLM System Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        input["Long Input Sequence"]
        tokenizer["HuggingFace Tokenizer"]
        embeddings["Token Embeddings"]
    end
    
    subgraph "Core InfLLM Engine"
        context_manager["ContextManager"]
        attention_forward["inf_llm_forward"]
        memory_units["Memory Units"]
        cache_system["LRU/FIFO Cache"]
    end
    
    subgraph "Attention Mechanisms"
        inf_llm["inf-llm Attention"]
        infinite_lm["infinite-lm Attention"] 
        stream_llm["stream-llm Attention"]
        origin["origin Attention"]
    end
    
    subgraph "Model Integration"
        patch_system["HuggingFace Patching"]
        rope_embedding["Custom RoPE"]
        model_types["Mistral/Qwen/LLaMA/MiniCPM"]
    end
    
    subgraph "User Interfaces"
        chat_interface["Chat CLI"]
        benchmark_system["Evaluation Pipeline"]
        config_system["YAML Configs"]
    end
    
    input --> tokenizer
    tokenizer --> embeddings
    embeddings --> context_manager
    
    context_manager --> memory_units
    context_manager --> cache_system
    context_manager --> attention_forward
    
    attention_forward --> inf_llm
    attention_forward --> infinite_lm
    attention_forward --> stream_llm
    attention_forward --> origin
    
    patch_system --> context_manager
    rope_embedding --> attention_forward
    model_types --> patch_system
    
    config_system --> chat_interface
    config_system --> benchmark_system
    context_manager --> chat_interface
    context_manager --> benchmark_system
```

Sources: [README.md:17-21](), [README.md:46-116]()

## Core Components

### ContextManager
The central orchestrator that manages memory units, caching strategies, and coordinates attention computation across different mechanisms. For detailed information, see [Context Manager](#2.1).

### Attention Mechanisms
InfLLM supports four attention types configurable via the `type` parameter:

| Attention Type | Purpose | Key Features |
|---------------|---------|--------------|
| `inf-llm` | Full infinite context | Memory unit retrieval with topk selection |
| `infinite-lm` | Sliding window + cache | Multi-stage attention with local/global/init |
| `stream-lm` | Streaming processing | Efficient key-value caching |
| `origin` | Standard attention | Full attention without modifications |

For detailed implementations, see [Attention Mechanisms](#3).

### Model Integration System
InfLLM integrates with existing HuggingFace models through a patching system that modifies attention layers without requiring model retraining. Supported models include:

- Mistral (`mistralai/Mistral-7B-Instruct-v0.2`)
- Qwen models
- LLaMA 3 models  
- MiniCPM models

For integration details, see [Model Integration](#4).

Sources: [README.md:47-50](), [README.md:52-53](), [README.md:114-115]()

## Memory Management Architecture

The following diagram shows how InfLLM manages memory and performs efficient retrieval:

### Memory and Retrieval System

```mermaid
graph LR
    subgraph "Input Tokens"
        tokens["Input Token Sequence"]
        chunking["Token Chunking"]
    end
    
    subgraph "Memory Organization"
        init_tokens["n_init Initial Tokens"]
        local_window["n_local Sliding Window"] 
        memory_units["Distant Memory Units"]
        representative["repr_topk Representatives"]
    end
    
    subgraph "Retrieval Mechanism"
        query_tokens["Query Tokens"]
        similarity_search["Similarity Search"]
        topk_retrieval["topk Memory Retrieval"]
        faiss_index["FAISS Index (Optional)"]
    end
    
    subgraph "Cache Management"
        gpu_cache["max_cached_block GPU Cache"]
        lru_strategy["LRU/FIFO/LRU-S Strategy"]
        score_decay["score_decay (LRU-S)"]
    end
    
    tokens --> chunking
    chunking --> init_tokens
    chunking --> local_window
    chunking --> memory_units
    
    memory_units --> representative
    representative --> similarity_search
    
    query_tokens --> similarity_search
    similarity_search --> topk_retrieval
    similarity_search --> faiss_index
    
    topk_retrieval --> gpu_cache
    gpu_cache --> lru_strategy
    lru_strategy --> score_decay
```

Sources: [README.md:65-89]()

## Configuration and Flexibility

InfLLM uses YAML configuration files to control behavior. Key configuration parameters include:

### Memory Configuration
- `n_init`: Initial tokens as attention sinks (default: 128)
- `n_local`: Local sliding window size (default: 4096)
- `topk`: Number of memory units to retrieve (default: 16)
- `max_cached_block`: Maximum GPU-cached memory units (default: 32)

### Performance Options  
- `fattn`: Enable Triton-based flash attention
- `faiss`: Use FAISS for topk retrieval
- `async_global_stream`: Overlap local/global computation
- `chunk_size`: Chunked decoding for memory efficiency (default: 8192)

### Cache Strategies
- `cache_strategy`: LRU, FIFO, or LRU-S replacement policies
- `score_decay`: Decay factor for LRU-S strategy

For complete configuration details, see [Configuration and Setup](#7).

Sources: [README.md:46-116]()

## Usage Scenarios

### Interactive Chat
InfLLM provides a FastChat-integrated CLI for interactive conversations:

```bash
python -m inf_llm.chat \
    --model-path mistralai/Mistral-7B-Instruct-v0.2 \
    --inf-llm-config-path config/mistral-inf-llm.yaml
```

For chat interface details, see [Chat Interface](#5.1).

### Benchmarking and Evaluation
InfLLM supports comprehensive evaluation on LongBench and InfiniteBench datasets with multi-GPU acceleration capabilities. For evaluation details, see [Benchmarking and Evaluation](#6).

Sources: [README.md:132-140](), [README.md:118-130]()

## Performance Characteristics

InfLLM achieves superior performance compared to models continuously trained on long sequences, even when processing sequences up to 1,024K tokens. The system maintains constant GPU memory usage when using FAISS indexing and provides multiple optimization backends including Triton kernels for high-performance attention computation.

Key performance features:
- Training-free operation on existing pre-trained models
- Constant memory usage with FAISS indexing
- Multi-GPU evaluation support
- Triton-optimized attention kernels
- Configurable memory and compute trade-offs

Sources: [README.md:21-21](), [README.md:94-96]()

---

