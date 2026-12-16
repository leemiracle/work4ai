# Page: Overview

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

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/context_manager.py](inf_llm/attention/context_manager.py)
- [inf_llm/attention/inf_llm.py](inf_llm/attention/inf_llm.py)

</details>



This document provides a comprehensive overview of InfLLM's core architectural components that enable infinite-length context processing in Large Language Models. It covers the fundamental classes, data structures, and control flow that orchestrate memory management, attention computation, and caching strategies.

For specific attention mechanism implementations, see [Attention Mechanisms](#3). For model integration details, see [Model Integration](#4). For user-facing interfaces, see [User Interfaces](#5).

## System Overview

InfLLM's architecture centers around the `ContextManager` class, which orchestrates all aspects of infinite context processing. The system integrates seamlessly with existing HuggingFace models through the `inf_llm_forward` function interface.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Main Interface Layer"
        ILF["inf_llm_forward()"]
        FWD["forward()"]
    end
    
    subgraph "Core Management Layer"
        CM["ContextManager"]
        INIT["ContextManager.init()"]
        APPEND["ContextManager.append()"]
    end
    
    subgraph "Memory Management Layer"
        CC["CudaCache"]
        MU["MemoryUnit"]
        VT["VectorTensor"]
        FAISS["Faiss"]
    end
    
    subgraph "Computation Layer"
        MSA["get_multi_stage_dot_production_attention()"]
        PE["position_embedding"]
        BUFFER["global_buffer"]
    end
    
    subgraph "Configuration Layer"
        PARAMS["n_init, n_local, topk, block_size"]
        STRATEGY["cache_strategy: lru, lru-s"]
        STREAM["async_global_stream"]
    end
    
    ILF --> FWD
    FWD --> CM
    CM --> INIT
    CM --> APPEND
    
    INIT --> CC
    INIT --> VT
    INIT --> FAISS
    
    APPEND --> MU
    APPEND --> MSA
    APPEND --> PE
    APPEND --> BUFFER
    
    PARAMS --> CM
    STRATEGY --> CM
    STREAM --> CM
    
    CC --> MU
```

**Sources:** [inf_llm/attention/inf_llm.py:1-81](), [inf_llm/attention/context_manager.py:1-816]()

## ContextManager Architecture

The `ContextManager` class serves as the central orchestrator for infinite context processing. It manages three types of context: initial context (`n_init` tokens), local context (`n_local` recent tokens), and global context (compressed historical information stored in blocks).

### ContextManager Component Structure

```mermaid
graph TB
    subgraph "ContextManager Core Data"
        GLOBAL_BLOCKS["global_blocks: List[List[MemoryUnit]]"]
        CACHED_BLOCKS["cached_blocks: List[Dict[int, float]]"]
        LOCAL_KV["local_k, local_v: torch.Tensor"]
        INIT_KV["init_k, init_v: torch.Tensor"]
        GLOBAL_RMD["global_remainder: Tuple[torch.Tensor]"]
    end
    
    subgraph "Memory Management"
        CUDA_CACHE["cuda_cache: CudaCache"]
        BLOCK_K["block_k: List[VectorTensor|Faiss]"]
        GLOBAL_BUFFER["global_buffer: torch.Tensor"]
    end
    
    subgraph "Configuration"
        PARAMS["n_init, n_local, block_size"]
        TOPK["topk, max_cached_block"]
        CACHE_STRAT["cache_strategy, score_decay"]
    end
    
    subgraph "Key Methods"
        CALC_TOPK["calc_block_topk()"]
        GET_GLOBAL["get_global_hidden_and_mask()"]
        UPDATE_SCORE["update_block_score()"]
        APPEND_GLOBAL["append_global()"]
        REMOVE_LRU["remove_lru_blocks()"]
    end
    
    GLOBAL_BLOCKS --> CACHED_BLOCKS
    CACHED_BLOCKS --> REMOVE_LRU
    
    CUDA_CACHE --> GLOBAL_BLOCKS
    BLOCK_K --> CALC_TOPK
    GLOBAL_BUFFER --> GET_GLOBAL
    
    CALC_TOPK --> GET_GLOBAL
    GET_GLOBAL --> UPDATE_SCORE
    UPDATE_SCORE --> APPEND_GLOBAL
    
    PARAMS --> CALC_TOPK
    TOPK --> CALC_TOPK
    CACHE_STRAT --> REMOVE_LRU
```

**Sources:** [inf_llm/attention/context_manager.py:196-244](), [inf_llm/attention/context_manager.py:292-363]()

## Memory Management System

The memory management system implements a sophisticated multi-tier caching strategy that moves data between CPU memory, GPU cache, and disk storage as needed.

### Memory Hierarchy and Data Movement

```mermaid
graph LR
    subgraph "Storage Tiers"
        CPU["CPU Memory<br/>MemoryUnit.cpu_data"]
        GPU_CACHE["GPU Cache<br/>CudaCache.data"]
        GPU_BUFFER["GPU Buffer<br/>global_buffer"]
    end
    
    subgraph "Management Classes"
        MU["MemoryUnit"]
        CC["CudaCache"]
        VT["VectorTensor"]
    end
    
    subgraph "Operations"
        LOAD["MemoryUnit.load()"]
        OFFLOAD["MemoryUnit.offload()"]
        ALLOC["CudaCache.alloc()"]
        DELETE["CudaCache.delete()"]
    end
    
    CPU -->|"load()"| GPU_CACHE
    GPU_CACHE -->|"offload()"| CPU
    GPU_CACHE -->|"copy_"| GPU_BUFFER
    
    MU --> LOAD
    MU --> OFFLOAD
    CC --> ALLOC
    CC --> DELETE
    
    VT -->|"append()"| GPU_BUFFER
    VT -->|"get_topk()"| CPU
```

**Sources:** [inf_llm/attention/context_manager.py:6-27](), [inf_llm/attention/context_manager.py:29-110](), [inf_llm/attention/context_manager.py:112-167]()

### CudaCache and MemoryUnit Details

| Component | Purpose | Key Methods | Data Location |
|-----------|---------|-------------|---------------|
| `CudaCache` | GPU memory pool management | `alloc()`, `delete()` | GPU (`cuda`) |
| `MemoryUnit` | Individual block storage | `load()`, `offload()`, `get()` | CPU + GPU cache |
| `VectorTensor` | Dynamic vector storage | `append()`, `get_topk()` | GPU (`cuda`) |
| `Faiss` | Similarity search index | `append()`, `get_topk()` | CPU (faiss index) |

**Sources:** [inf_llm/attention/context_manager.py:6-110](), [inf_llm/attention/context_manager.py:169-191]()

## Data Flow Architecture

The system processes input through a multi-stage pipeline that handles local attention, global block retrieval, and cache management in parallel streams.

### Processing Pipeline Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        INPUT["query, key_value tensors"]
        PROJECT["project_q(), project_k(), project_v()"]
        RESHAPE["reshape to (batch, num_heads, len, dim_head)"]
    end
    
    subgraph "ContextManager.append()"
        SPLIT["Split into local_q/k/v, global_q/k/v"]
        POS_EMB["position_embedding()"]
        MAIN_STREAM["Main CUDA Stream"]
        GLOBAL_STREAM["GLOBAL_STREAM (async)"]
    end
    
    subgraph "Parallel Processing"
        LOCAL_ATTN["Local Attention<br/>Attn.append()"]
        CALC_TOPK["calc_block_topk()"]
        LOAD_CACHE["MemoryUnit.load()"]
        GET_GLOBAL["get_global_hidden_and_mask()"]
    end
    
    subgraph "Attention Computation"
        MULTI_STAGE["Multi-stage Attention"]
        COMBINE["Combine Results"]
        UPDATE_CACHE["update_block_score()"]
    end
    
    subgraph "Output Processing"
        RESHAPE_OUT["Reshape Output"]
        ATTENTION_OUT["attention_out()"]
        RETURN["Return (output, past_key_value)"]
    end
    
    INPUT --> PROJECT
    PROJECT --> RESHAPE
    RESHAPE --> SPLIT
    
    SPLIT --> POS_EMB
    POS_EMB --> MAIN_STREAM
    POS_EMB --> GLOBAL_STREAM
    
    MAIN_STREAM --> LOCAL_ATTN
    GLOBAL_STREAM --> CALC_TOPK
    CALC_TOPK --> LOAD_CACHE
    LOAD_CACHE --> GET_GLOBAL
    
    LOCAL_ATTN --> MULTI_STAGE
    GET_GLOBAL --> MULTI_STAGE
    MULTI_STAGE --> COMBINE
    COMBINE --> UPDATE_CACHE
    
    UPDATE_CACHE --> RESHAPE_OUT
    RESHAPE_OUT --> ATTENTION_OUT
    ATTENTION_OUT --> RETURN
```

**Sources:** [inf_llm/attention/inf_llm.py:20-78](), [inf_llm/attention/context_manager.py:682-813](), [inf_llm/attention/context_manager.py:474-546]()

## Cache Management Strategy

The system implements two cache strategies (`lru` and `lru-s`) to determine which global blocks to keep in GPU memory versus offload to CPU memory.

### LRU Cache Strategy Implementation

```mermaid
graph TD
    subgraph "Cache Strategy Types"
        LRU["LRU Strategy<br/>cache_strategy='lru'"]
        LRUS["LRU-S Strategy<br/>cache_strategy='lru-s'"]
    end
    
    subgraph "Cache Operations"
        CALC_SCORE["calc_block_score = True/False"]
        REMOVE_LRU["remove_lru_blocks()"]
        UPDATE_SCORE["update_block_score()"]
        LOAD_COUNT["load_count increment"]
    end
    
    subgraph "Data Structures"
        CACHED_BLOCKS["cached_blocks[u][block_id] = score"]
        SCORE_DECAY["score_decay factor"]
        MAX_CACHED["max_cached_block limit"]
    end
    
    LRU --> LOAD_COUNT
    LRUS --> CALC_SCORE
    LRUS --> SCORE_DECAY
    
    LOAD_COUNT --> CACHED_BLOCKS
    CALC_SCORE --> UPDATE_SCORE
    UPDATE_SCORE --> CACHED_BLOCKS
    
    CACHED_BLOCKS --> REMOVE_LRU
    MAX_CACHED --> REMOVE_LRU
    SCORE_DECAY --> UPDATE_SCORE
```

**Sources:** [inf_llm/attention/context_manager.py:238-244](), [inf_llm/attention/context_manager.py:246-265](), [inf_llm/attention/context_manager.py:504-515]()

## Asynchronous Stream Management

The system uses CUDA streams to overlap computation and memory transfers, particularly for global context processing.

### Stream Synchronization Pattern

```mermaid
graph LR
    subgraph "Stream Types"
        MAIN["torch.cuda.current_stream()"]
        GLOBAL["GLOBAL_STREAM"]
    end
    
    subgraph "Async Operations"
        TOPK_CALC["calc_block_topk()"]
        CACHE_LOAD["MemoryUnit.load()"]
        SCORE_UPDATE["update_block_score()"]
        GLOBAL_APPEND["append_global()"]
    end
    
    subgraph "Synchronization Points"
        WAIT_GLOBAL["current_stream().wait_stream(GLOBAL_STREAM)"]
        WAIT_CURRENT["GLOBAL_STREAM.wait_stream(current_stream())"]
    end
    
    MAIN -->|"async_global_stream=True"| WAIT_GLOBAL
    GLOBAL --> TOPK_CALC
    GLOBAL --> CACHE_LOAD
    GLOBAL --> SCORE_UPDATE
    GLOBAL --> GLOBAL_APPEND
    
    TOPK_CALC --> WAIT_GLOBAL
    CACHE_LOAD --> WAIT_GLOBAL
    WAIT_GLOBAL --> WAIT_CURRENT
```

**Sources:** [inf_llm/attention/context_manager.py:233-235](), [inf_llm/attention/context_manager.py:492-523](), [inf_llm/attention/context_manager.py:714-715](), [inf_llm/attention/context_manager.py:787-788]()

---

# Page: Context Manager

# Context Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/context_manager.py](inf_llm/attention/context_manager.py)

</details>



The Context Manager is the central orchestration component of InfLLM that enables infinite-length context processing in Large Language Models. It manages memory hierarchies, caches key-value blocks, and coordinates retrieval of relevant context for attention computation. This system allows LLMs to process sequences of arbitrary length while maintaining computational efficiency through intelligent memory management and top-k block retrieval.

For information about the attention mechanisms that work with the Context Manager, see [Attention Mechanisms](#3). For details on how models are patched to use the Context Manager, see [HuggingFace Model Patching](#4.1).

## Architecture Overview

The Context Manager implements a sophisticated multi-tier memory system that separates context into three categories: local (recent tokens), global (cached blocks from distant past), and initial (first tokens of the sequence). It manages GPU memory allocation, CPU-GPU transfers, and similarity-based retrieval to enable efficient processing of infinite-length contexts.

### Core Context Manager Architecture

```mermaid
graph TB
    subgraph "ContextManager Class"
        CM[ContextManager]
        CM --> LOCAL["Local Context Management<br/>Recent n_local tokens"]
        CM --> GLOBAL["Global Context Management<br/>Block-based storage"]
        CM --> INIT["Initial Context<br/>First n_init tokens"]
    end
    
    subgraph "Memory Management Layer"
        CACHE[CudaCache<br/>GPU memory pool]
        MEMORY[MemoryUnit<br/>CPU-GPU transfers]
        VECTOR[VectorTensor<br/>Similarity search]
        FAISS[Faiss<br/>External indexing]
    end
    
    subgraph "Storage Backends"
        GPU["GPU Memory<br/>Active blocks"]
        CPU["CPU Memory<br/>Cached blocks"]
        STREAM["CUDA Streams<br/>Async operations"]
    end
    
    LOCAL --> CACHE
    GLOBAL --> MEMORY
    GLOBAL --> VECTOR
    GLOBAL --> FAISS
    
    CACHE --> GPU
    MEMORY --> CPU
    MEMORY --> GPU
    VECTOR --> GPU
    
    STREAM --> GPU
    STREAM --> CPU
```

Sources: [inf_llm/attention/context_manager.py:196-245]()

### Memory Hierarchy and Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Input Tokens<br/>local_q, local_k, local_v<br/>global_q, global_k, global_v"]
    end
    
    subgraph "Context Categorization"
        LOCAL_CTX["local_k, local_v<br/>Size: n_local"]
        GLOBAL_CTX["global_remainder<br/>Buffered tokens"]
        INIT_CTX["init_k, init_v<br/>Size: n_init"]
    end
    
    subgraph "Block Management"
        BLOCKS["global_blocks<br/>List[MemoryUnit]"]
        BLOCK_K["block_k<br/>VectorTensor/Faiss"]
        CACHED["cached_blocks<br/>Dict[block_id: score]"]
    end
    
    subgraph "GPU Memory Pool"
        CUDA_CACHE["CudaCache<br/>GPU allocation"]
        BUFFER["global_buffer<br/>Attention computation"]
    end
    
    INPUT --> LOCAL_CTX
    INPUT --> GLOBAL_CTX
    INPUT --> INIT_CTX
    
    GLOBAL_CTX --> BLOCKS
    BLOCKS --> BLOCK_K
    BLOCKS --> CACHED
    
    CACHED --> CUDA_CACHE
    CUDA_CACHE --> BUFFER
    
    LOCAL_CTX --> BUFFER
    INIT_CTX --> BUFFER
```

Sources: [inf_llm/attention/context_manager.py:292-363](), [inf_llm/attention/context_manager.py:682-813]()

## Memory Management Components

### CudaCache - GPU Memory Pool

The `CudaCache` class manages a pre-allocated pool of GPU memory for storing key-value blocks. It uses a simple allocation strategy with an idle set to track available memory slots.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `num_units` | Total memory slots available | Fixed at initialization |
| `unit_size` | Size of each memory slot | Based on block dimensions |
| `data` | Pre-allocated GPU tensor | `torch.empty()` on CUDA |
| `idle_set` | Available slot tracker | Python set of indices |

Key operations:
- `alloc()` - Returns available GPU memory slot and its index
- `delete(idx)` - Marks memory slot as available for reuse

Sources: [inf_llm/attention/context_manager.py:6-27]()

### MemoryUnit - Block Storage and Transfer

The `MemoryUnit` class encapsulates individual memory blocks and handles CPU-GPU data transfers with optional pinned memory for faster transfers.

```mermaid
graph TB
    subgraph "MemoryUnit Lifecycle"
        CREATE["MemoryUnit Creation<br/>Store KV pair"]
        CPU_STORE["CPU Storage<br/>cpu_data (pinned)"]
        GPU_LOAD["GPU Loading<br/>load() method"]
        GPU_CACHE["GPU Cache<br/>gpu_data via CudaCache"]
        OFFLOAD["Offload<br/>Free GPU memory"]
    end
    
    CREATE --> CPU_STORE
    CPU_STORE --> GPU_LOAD
    GPU_LOAD --> GPU_CACHE
    GPU_CACHE --> OFFLOAD
    OFFLOAD --> CPU_STORE
    
    subgraph "Async Operations"
        EVENTS["CUDA Events<br/>Synchronization"]
        STREAMS["Non-blocking transfers"]
    end
    
    GPU_LOAD --> EVENTS
    GPU_CACHE --> STREAMS
```

Key methods:
- `load(target)` - Transfers data from CPU to GPU, optionally to specific target tensor
- `get()` - Returns GPU data after ensuring transfer completion
- `offload()` - Frees GPU memory and returns slot to cache

Sources: [inf_llm/attention/context_manager.py:29-110]()

## Context Storage and Retrieval

### VectorTensor - Dynamic Similarity Search

The `VectorTensor` class provides efficient similarity search for block retrieval using inner product computation. It dynamically expands storage as needed.

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `append(tensor)` | Add new block representation | Dynamic cache expansion |
| `get_topk(tensor, topk)` | Find similar blocks | Matrix multiplication + topk |
| `append_cache()` | Expand storage capacity | Double current size |

Sources: [inf_llm/attention/context_manager.py:112-167]()

### Faiss Integration

Alternative similarity search backend using the FAISS library for potentially better performance with large numbers of blocks.

```python
# Faiss index creation
self.index = faiss.IndexFlatIP(hidden_size)  # Inner product index
```

Sources: [inf_llm/attention/context_manager.py:169-191]()

## Cache Management Strategy

The Context Manager implements two caching strategies for managing which blocks remain in GPU memory:

### LRU (Least Recently Used)

```mermaid
graph LR
    subgraph "LRU Strategy"
        ACCESS["Block Access"]
        UPDATE["Update load_count"]
        EVICT["Evict oldest blocks<br/>when cache full"]
    end
    
    ACCESS --> UPDATE
    UPDATE --> EVICT
    
    subgraph "LRU-S (LRU with Scoring)"
        SCORE["Track attention scores"]
        DECAY["Apply score_decay"]
        SMART_EVICT["Evict low-scoring blocks"]
    end
    
    ACCESS --> SCORE
    SCORE --> DECAY
    DECAY --> SMART_EVICT
```

### Cache Strategy Implementation

| Strategy | Tracking | Eviction Criteria |
|----------|----------|------------------|
| `lru` | `load_count` increments | Oldest access time |
| `lru-s` | Attention scores with decay | Lowest cumulative score |

The `remove_lru_blocks()` method handles eviction by sorting cached blocks and removing the least valuable ones when GPU memory is full.

Sources: [inf_llm/attention/context_manager.py:238-244](), [inf_llm/attention/context_manager.py:246-266](), [inf_llm/attention/context_manager.py:504-515]()

## Integration with Attention Mechanisms

### Top-K Block Retrieval

The Context Manager calculates which global blocks are most relevant for current attention computation:

```mermaid
graph TB
    subgraph "Block Selection Process"
        QUERY["Global Query<br/>global_h_q"]
        SIMILARITY["Similarity Calculation<br/>calc_block_topk()"]
        TOPK["Top-K Selection<br/>Most relevant blocks"]
        LOAD["Load Selected Blocks<br/>to GPU buffer"]
    end
    
    subgraph "Attention Computation"
        LOCAL["Local Attention<br/>Recent tokens"]
        GLOBAL["Global Attention<br/>Retrieved blocks"]
        INIT["Initial Attention<br/>First tokens"]
        COMBINE["Multi-stage Combination"]
    end
    
    QUERY --> SIMILARITY
    SIMILARITY --> TOPK
    TOPK --> LOAD
    
    LOAD --> GLOBAL
    LOCAL --> COMBINE
    GLOBAL --> COMBINE
    INIT --> COMBINE
```

### Chunked Processing

For long input sequences, the Context Manager processes input in chunks of `exc_block_size` to maintain memory efficiency:

1. **Chunk Processing**: Input divided into manageable chunks
2. **Per-chunk Top-K**: Calculate relevant blocks for each chunk
3. **Batched Retrieval**: `get_batched_topk()` optimizes multiple chunk processing
4. **Asynchronous Operations**: Use `GLOBAL_STREAM` for overlapped computation

Sources: [inf_llm/attention/context_manager.py:366-383](), [inf_llm/attention/context_manager.py:548-612](), [inf_llm/attention/context_manager.py:762-791]()

### Global Buffer Management

The `global_buffer` serves as the staging area for attention computation, containing:
- Top-K retrieved blocks
- Initial context tokens  
- Global remainder tokens
- Sliding window information for local attention

Buffer layout:
```
[Block 0][Block 1]...[Block K-1][Initial Context][Global Remainder]
```

Sources: [inf_llm/attention/context_manager.py:349-361](), [inf_llm/attention/context_manager.py:386-451]()

## Asynchronous Operations

The Context Manager uses CUDA streams to overlap computation and memory transfers:

- `GLOBAL_STREAM`: Dedicated stream for global context operations
- Non-blocking transfers between CPU and GPU
- Stream synchronization at critical points
- `async_global_stream` parameter controls this behavior

This allows local attention computation to proceed while global blocks are being loaded from CPU memory.

Sources: [inf_llm/attention/context_manager.py:193-195](), [inf_llm/attention/context_manager.py:233-235](), [inf_llm/attention/context_manager.py:492-523](), [inf_llm/attention/context_manager.py:714-715](), [inf_llm/attention/context_manager.py:724-747]()

---

# Page: Attention Forward Interface

# Attention Forward Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/inf_llm.py](inf_llm/attention/inf_llm.py)

</details>



## Purpose and Scope

The Attention Forward Interface provides the primary integration layer between pre-trained language models and InfLLM's infinite context processing capabilities. This interface wraps existing attention mechanisms by intercepting forward passes and routing them through the `ContextManager` for infinite-length context handling.

The core component is the `inf_llm_forward` function, which acts as a factory that creates customized attention forward functions. For information about the underlying context management system that this interface uses, see [Context Manager](#2.1). For details about specific attention mechanism implementations, see [Attention Mechanisms](#3).

## System Integration Architecture

The attention forward interface serves as the bridge between model attention layers and InfLLM's context management system:

```mermaid
graph TB
    subgraph "Pre-trained Model Layer"
        ATT_LAYER["Attention Layer"]
        PROJ_Q["project_q"]
        PROJ_K["project_k"] 
        PROJ_V["project_v"]
        ATT_OUT["attention_out"]
    end
    
    subgraph "InfLLM Forward Interface"
        INF_LLM_FORWARD["inf_llm_forward()"]
        FORWARD_FUNC["forward()"]
        TENSOR_PREP["Tensor Preparation"]
        CONTEXT_INIT["ContextManager Initialization"]
    end
    
    subgraph "Core InfLLM System"
        CONTEXT_MGR["ContextManager"]
        APPEND_METHOD["append()"]
        CACHE_SYS["Caching System"]
        TOPK_RETRIEVAL["Top-K Retrieval"]
    end
    
    ATT_LAYER --> INF_LLM_FORWARD
    INF_LLM_FORWARD --> FORWARD_FUNC
    
    FORWARD_FUNC --> PROJ_Q
    FORWARD_FUNC --> PROJ_K
    FORWARD_FUNC --> PROJ_V
    FORWARD_FUNC --> ATT_OUT
    
    FORWARD_FUNC --> TENSOR_PREP
    TENSOR_PREP --> CONTEXT_INIT
    CONTEXT_INIT --> CONTEXT_MGR
    
    CONTEXT_MGR --> APPEND_METHOD
    APPEND_METHOD --> CACHE_SYS
    APPEND_METHOD --> TOPK_RETRIEVAL
    
    APPEND_METHOD --> FORWARD_FUNC
    FORWARD_FUNC --> ATT_LAYER
```

*Sources: [inf_llm/attention/inf_llm.py:5-81]()*

## Function Factory Pattern

The `inf_llm_forward` function implements a factory pattern that configures and returns a specialized attention forward function:

### Configuration Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `n_local` | int | Number of recent tokens for local attention | Required |
| `n_init` | int | Number of initial tokens to always keep | Required |
| `topk` | int | Number of top-k blocks to retrieve from cache | Required |
| `block_size` | int | Size of memory blocks for caching | Required |
| `max_cached_block` | int | Maximum number of blocks in cache | Required |
| `exc_block_size` | int | Execution block size for processing | Required |
| `fattn` | function | Attention computation function | Required |
| `repr_topk` | int | Representative tokens per block | 1 |
| `cache_strategy` | str | Cache eviction strategy | "lru" |
| `score_decay` | float | Score decay factor for attention | None |
| `chunk_topk_calc` | function | Chunk-based top-k calculation | None |
| `async_global_stream` | bool | Enable async global stream processing | True |
| `pin_memory` | bool | Pin memory for GPU transfers | False |
| `faiss` | bool | Use FAISS for similarity search | False |
| `perhead` | bool | Per-head attention processing | False |

*Sources: [inf_llm/attention/inf_llm.py:5-18]()*

## Forward Function Interface

The returned `forward` function provides a standardized interface for attention computation:

```mermaid
graph LR
    subgraph "Input Tensors"
        QUERY["query<br/>(batch, len_q, dim)"]
        KEY_VALUE["key_value<br/>(batch, len_k, dim)"]
        POS_BIAS["position_bias<br/>Optional"]
    end
    
    subgraph "Model Components"
        PROJECT_Q["project_q()"]
        PROJECT_K["project_k()"]
        PROJECT_V["project_v()"]
        ATTENTION_OUT["attention_out()"]
    end
    
    subgraph "Tensor Processing"
        RESHAPE_Q["Reshape Q<br/>(batch, heads, len_q, dim_head)"]
        RESHAPE_K["Reshape K<br/>(batch, heads_kv, len_k, dim_head)"]
        RESHAPE_V["Reshape V<br/>(batch, heads_kv, len_k, dim_head)"]
    end
    
    subgraph "Context Management"
        CONTEXT_MANAGER["ContextManager.append()"]
        OUTPUT_O["Output O<br/>(batch, heads, len_q, dim_head)"]
    end
    
    subgraph "Output Processing"
        FINAL_RESHAPE["Final Reshape<br/>(batch, len_q, heads*dim_head)"]
        FINAL_OUTPUT["Final Output"]
    end
    
    QUERY --> PROJECT_Q
    KEY_VALUE --> PROJECT_K
    KEY_VALUE --> PROJECT_V
    
    PROJECT_Q --> RESHAPE_Q
    PROJECT_K --> RESHAPE_K
    PROJECT_V --> RESHAPE_V
    
    RESHAPE_Q --> CONTEXT_MANAGER
    RESHAPE_K --> CONTEXT_MANAGER
    RESHAPE_V --> CONTEXT_MANAGER
    
    CONTEXT_MANAGER --> OUTPUT_O
    OUTPUT_O --> FINAL_RESHAPE
    FINAL_RESHAPE --> ATTENTION_OUT
    ATTENTION_OUT --> FINAL_OUTPUT
```

*Sources: [inf_llm/attention/inf_llm.py:20-77]()*

## ContextManager Initialization

The forward function handles `ContextManager` initialization when no cached state exists:

```mermaid
graph TD
    PAST_KV_CHECK{{"past_key_value == None?"}}
    
    subgraph "ContextManager Creation"
        CREATE_CONTEXT["ContextManager()"]
        POSITION_BIAS_PARAM["position_bias"]
        N_INIT_PARAM["n_init"]
        N_LOCAL_PARAM["n_local"] 
        BLOCK_SIZE_PARAM["block_size"]
        MAX_CACHED_PARAM["max_cached_block"]
        TOPK_PARAM["topk"]
        EXC_BLOCK_PARAM["exc_block_size"]
        SCORE_DECAY_PARAM["score_decay"]
        FATTN_PARAM["fattn"]
        REPR_TOPK_PARAM["repr_topk"]
        CACHE_STRATEGY_PARAM["cache_strategy"]
        CHUNK_TOPK_PARAM["chunk_topk_calc"]
        ASYNC_PARAM["async_global_stream"]
        PIN_MEMORY_PARAM["pin_memory"]
        FAISS_PARAM["faiss"]
        PERHEAD_PARAM["perhead"]
    end
    
    USE_EXISTING["Use Existing ContextManager"]
    PROCEED_COMPUTATION["Proceed with Attention Computation"]
    
    PAST_KV_CHECK -->|"Yes"| CREATE_CONTEXT
    PAST_KV_CHECK -->|"No"| USE_EXISTING
    
    POSITION_BIAS_PARAM --> CREATE_CONTEXT
    N_INIT_PARAM --> CREATE_CONTEXT
    N_LOCAL_PARAM --> CREATE_CONTEXT
    BLOCK_SIZE_PARAM --> CREATE_CONTEXT
    MAX_CACHED_PARAM --> CREATE_CONTEXT
    TOPK_PARAM --> CREATE_CONTEXT
    EXC_BLOCK_PARAM --> CREATE_CONTEXT
    SCORE_DECAY_PARAM --> CREATE_CONTEXT
    FATTN_PARAM --> CREATE_CONTEXT
    REPR_TOPK_PARAM --> CREATE_CONTEXT
    CACHE_STRATEGY_PARAM --> CREATE_CONTEXT
    CHUNK_TOPK_PARAM --> CREATE_CONTEXT
    ASYNC_PARAM --> CREATE_CONTEXT
    PIN_MEMORY_PARAM --> CREATE_CONTEXT
    FAISS_PARAM --> CREATE_CONTEXT
    PERHEAD_PARAM --> CREATE_CONTEXT
    
    CREATE_CONTEXT --> PROCEED_COMPUTATION
    USE_EXISTING --> PROCEED_COMPUTATION
```

*Sources: [inf_llm/attention/inf_llm.py:45-58]()*

## Tensor Flow and Transformations

The interface performs several critical tensor transformations to prepare data for the `ContextManager`:

### Input Processing

1. **Projection Application**: Query and key-value tensors are processed through model-specific projection layers
2. **Tensor Reshaping**: Tensors are reshaped from `(batch, seq_len, hidden_dim)` to `(batch, num_heads, seq_len, head_dim)` format
3. **Head Dimension Handling**: Supports both multi-head attention (MHA) and grouped query attention (GQA) with different numbers of key-value heads

### Core Attention Computation

```mermaid
graph LR
    subgraph "Prepared Tensors"
        LOCAL_Q["local_q<br/>(batch, heads, len_q, dim_head)"]
        LOCAL_K["local_k<br/>(batch, heads_kv, len_k, dim_head)"]
        LOCAL_V["local_v<br/>(batch, heads_kv, len_k, dim_head)"]
        GLOBAL_Q["global_q<br/>(batch, heads, len_q, dim_head)"]
        GLOBAL_K["global_k<br/>(batch, heads_kv, len_k, dim_head)"]
        GLOBAL_V["global_v<br/>(batch, heads_kv, len_k, dim_head)"]
    end
    
    subgraph "ContextManager Processing"
        APPEND_METHOD["past_key_value.append()"]
        ATTENTION_OUTPUT["o<br/>(batch, heads, len_q, dim_head)"]
    end
    
    subgraph "Output Processing"
        PERMUTE_OUTPUT["Permute to<br/>(batch, len_q, heads, dim_head)"]
        RESHAPE_OUTPUT["Reshape to<br/>(batch, len_q, heads*dim_head)"]
        FINAL_PROJECTION["attention_out()"]
    end
    
    LOCAL_Q --> APPEND_METHOD
    LOCAL_K --> APPEND_METHOD
    LOCAL_V --> APPEND_METHOD
    GLOBAL_Q --> APPEND_METHOD
    GLOBAL_K --> APPEND_METHOD
    GLOBAL_V --> APPEND_METHOD
    
    APPEND_METHOD --> ATTENTION_OUTPUT
    ATTENTION_OUTPUT --> PERMUTE_OUTPUT
    PERMUTE_OUTPUT --> RESHAPE_OUTPUT
    RESHAPE_OUTPUT --> FINAL_PROJECTION
```

*Sources: [inf_llm/attention/inf_llm.py:61-77]()*

## Integration Patterns

The attention forward interface supports standard transformer attention patterns:

### Cache Management
- Enforces `use_cache=True` requirement for infinite context processing
- Returns both attention output and updated `past_key_value` state
- Maintains compatibility with HuggingFace transformer caching conventions

### Multi-Head Attention Support
- Handles both standard multi-head attention (`num_heads == num_heads_kv`) 
- Supports grouped query attention with fewer key-value heads
- Properly reshapes tensors for head-parallel processing

### Position Encoding Integration
- Accepts optional `position_bias` parameter for custom position encodings
- Passes position information to `ContextManager` for RoPE-style embeddings
- Maintains compatibility with various positional encoding schemes

*Sources: [inf_llm/attention/inf_llm.py:22-33,74-77]()*

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/__init__.py](inf_llm/attention/dot_production_attention/__init__.py)
- [inf_llm/attention/infinite_lm.py](inf_llm/attention/infinite_lm.py)
- [inf_llm/attention/stream_llm.py](inf_llm/attention/stream_llm.py)

</details>



This document provides an overview of the attention mechanisms available in InfLLM for processing infinite-length contexts. These mechanisms implement multi-stage attention patterns that combine local context, initial context, and efficient caching strategies to enable processing of arbitrarily long sequences without retraining existing models.

For details on the underlying attention computation implementations, see [Dot Product Attention Implementations](#3.3). For information on how these attention mechanisms integrate with pre-trained models, see [Model Integration](#4).

## Architecture Overview

InfLLM implements multiple attention variants that share a common multi-stage attention architecture. Each variant optimizes different aspects of long-context processing while maintaining compatibility with standard transformer attention interfaces.

```mermaid
graph TD
    subgraph "Attention Variant Factory"
        factory["get_multi_stage_dot_production_attention()"]
        triton_check{"fattn parameter"}
        triton_impl["TritonMultiStageDotProductionAttention"]
        torch_impl["TorchMultiStageDotProductionAttention"]
    end
    
    subgraph "Attention Variants"
        infinite_lm["infinite_lm_forward()"]
        stream_lm["stream_llm_forward()"]
    end
    
    subgraph "Multi-Stage Attention Pattern"
        local_stage["Local Attention Stage"]
        init_stage["Initial Context Stage"]
        combine["attn.append() operations"]
        result["attn.get_result()"]
    end
    
    factory --> triton_check
    triton_check -->|"True"| triton_impl
    triton_check -->|"False or error"| torch_impl
    
    infinite_lm --> factory
    stream_lm --> factory
    
    triton_impl --> local_stage
    torch_impl --> local_stage
    
    local_stage --> combine
    init_stage --> combine
    combine --> result
```

Sources: [inf_llm/attention/dot_production_attention/__init__.py:4-26](), [inf_llm/attention/infinite_lm.py:6-7](), [inf_llm/attention/stream_llm.py:6-7]()

## Attention Variant Implementations

InfLLM provides two primary attention variants, each optimized for different use cases while sharing the same underlying multi-stage attention framework.

### Function Signatures and Parameters

| Variant | Function | Key Parameters | Use Case |
|---------|----------|----------------|----------|
| Infinite LM | `infinite_lm_forward` | `n_local`, `n_init`, `fattn` | Infinite context with sliding window |
| Stream LM | `stream_llm_forward` | `n_local`, `n_init`, `fattn` | Streaming processing with enhanced position encoding |

**Common Parameters:**
- `n_local`: Number of recent tokens to keep in local attention window
- `n_init`: Number of initial tokens to preserve from sequence start  
- `fattn`: Whether to use Triton flash attention implementation

Sources: [inf_llm/attention/infinite_lm.py:6](), [inf_llm/attention/stream_llm.py:6]()

## Multi-Stage Attention Computation Flow

Both attention variants implement a consistent multi-stage computation pattern that processes different context regions separately before combining results.

```mermaid
graph LR
    subgraph "Input Processing"
        query["query tensor"]
        key_value["key_value tensor"]
        past_kv["past_key_value cache"]
    end
    
    subgraph "Projection & Reshaping"
        project_q["project_q()"]
        project_k["project_k()"]
        project_v["project_v()"]
        reshape["view() & permute()"]
    end
    
    subgraph "Context Partitioning"
        local_ctx["Local Context (n_local)"]
        init_ctx["Initial Context (n_init)"]
        pos_bias["position_bias application"]
    end
    
    subgraph "Multi-Stage Attention"
        attn_obj["Attn object creation"]
        append_local["attn.append() local"]
        append_init["attn.append() init"]
        get_result["attn.get_result()"]
    end
    
    subgraph "Output Processing"
        attention_out["attention_out()"]
        cache_update["Cache update"]
    end
    
    query --> project_q
    key_value --> project_k
    key_value --> project_v
    past_kv --> reshape
    
    project_q --> reshape
    project_k --> reshape
    project_v --> reshape
    
    reshape --> local_ctx
    reshape --> init_ctx
    pos_bias --> local_ctx
    pos_bias --> init_ctx
    
    local_ctx --> attn_obj
    init_ctx --> attn_obj
    attn_obj --> append_local
    append_local --> append_init
    append_init --> get_result
    
    get_result --> attention_out
    attention_out --> cache_update
```

Sources: [inf_llm/attention/infinite_lm.py:17-94](), [inf_llm/attention/stream_llm.py:17-104]()

## Key-Value Caching Strategy

Both attention variants implement efficient caching that maintains only essential tokens while discarding intermediate context to bound memory usage.

### Cache Management Logic

```mermaid
graph TD
    subgraph "Cache Decision Logic"
        len_check{"len_k <= n_local + n_init?"}
        full_cache["Store full h_k, h_v"]
        selective_cache["Selective caching"]
    end
    
    subgraph "Selective Cache Construction"
        init_tokens["h_k[:, :, :n_init, :]"]
        recent_tokens["h_k[:, :, max(0, len_k - n_local):, :]"]
        concat_cache["torch.cat([init_tokens, recent_tokens])"]
    end
    
    subgraph "Cache Tuple"
        cache_tuple["(h_k_cache, h_v_cache, len_k)"]
    end
    
    len_check -->|"True"| full_cache
    len_check -->|"False"| selective_cache
    
    selective_cache --> init_tokens
    selective_cache --> recent_tokens
    init_tokens --> concat_cache
    recent_tokens --> concat_cache
    concat_cache --> cache_tuple
    full_cache --> cache_tuple
```

**Cache Structure:**
- **Initial Context**: First `n_init` tokens preserved throughout sequence
- **Local Context**: Most recent `n_local` tokens maintained in sliding window
- **Discarded Context**: Intermediate tokens between initial and local windows

Sources: [inf_llm/attention/infinite_lm.py:40-49](), [inf_llm/attention/stream_llm.py:42-50]()

## Position Encoding Differences

The key difference between `infinite_lm_forward` and `stream_llm_forward` lies in their position encoding strategies:

### Infinite LM Position Encoding
```python
# Single angle application for initial context
init_h_q = position_bias.apply_rotary_pos_emb_one_angle(h_q, n_local)
init_h_k = h_k[:, :, :n_init, :].contiguous()
```

### Stream LM Position Encoding  
```python
# Offset angle for query, explicit encoding for keys
init_h_q = position_bias.apply_rotary_pos_emb_one_angle(h_q, n_local + n_init)
init_h_k = position_bias.apply_rotary_pos_emb(
    h_k[:, :, :n_init, :].contiguous(), 
    n_init, n_init, position_bias._cos_cached, position_bias._sin_cached
)
```

The `stream_llm_forward` variant applies more sophisticated position encoding that accounts for the streaming nature of input processing.

Sources: [inf_llm/attention/infinite_lm.py:64-69](), [inf_llm/attention/stream_llm.py:69-76]()

## Implementation Backend Selection

InfLLM automatically selects the optimal attention implementation backend based on availability and configuration:

```mermaid
graph TD
    subgraph "Backend Selection Flow"
        fattn_param{"fattn parameter"}
        triton_attempt["Attempt Triton import"]
        triton_success{"Import successful?"}
        use_triton["Use TritonMultiStageDotProductionAttention"]
        use_torch["Use TorchMultiStageDotProductionAttention"]
        warn_fallback["Emit warning about fallback"]
    end
    
    fattn_param -->|"True"| triton_attempt
    fattn_param -->|"False"| use_torch
    triton_attempt --> triton_success
    triton_success -->|"Yes"| use_triton
    triton_success -->|"No"| warn_fallback
    warn_fallback --> use_torch
```

**Backend Characteristics:**
- **Triton Implementation**: High-performance GPU kernels with fused operations
- **PyTorch Implementation**: Standard PyTorch operations as reliable fallback
- **Automatic Fallback**: Graceful degradation when Triton unavailable

Sources: [inf_llm/attention/dot_production_attention/__init__.py:8-24]()

---

# Page: Infinite LM Attention

# Infinite LM Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/infinite_lm.py](inf_llm/attention/infinite_lm.py)

</details>



This page documents the infinite LM attention mechanism, which provides multi-stage attention computation for truly infinite context length processing. This mechanism combines local attention for recent tokens with initial attention for sequence beginning tokens, enabling efficient processing of arbitrarily long sequences without degradation.

For information about the underlying dot product attention implementations, see [Dot Product Attention Implementations](#3.3). For details about the context management system that coordinates with this attention mechanism, see [Context Manager](#2.1).

## Purpose and Architecture

The infinite LM attention mechanism implements a sliding window approach that maintains two critical attention components:

- **Local attention**: Focuses on the most recent `n_local` tokens
- **Initial attention**: Preserves attention to the first `n_init` tokens of the sequence

This design ensures that models can maintain coherence across infinite-length contexts by preserving both recent context and foundational sequence information.

### Core Algorithm Flow

```mermaid
graph TD
    input["Input Query/Key-Value"] --> projection["Q/K/V Projection"]
    projection --> cache_check{"Cache Available?"}
    cache_check -->|Yes| concat["Concatenate with Past K/V"]
    cache_check -->|No| continue["Continue with Current K/V"]
    concat --> continue
    continue --> length_check{"len_k > n_local + n_init?"}
    length_check -->|Yes| create_cache["Create Sliding Window Cache"]
    length_check -->|No| full_cache["Cache Full K/V"]
    create_cache --> local_attn["Compute Local Attention"]
    full_cache --> local_attn
    local_attn --> init_check{"len_k > n_local?"}
    init_check -->|Yes| init_attn["Compute Initial Attention"]
    init_check -->|No| skip_init["Skip Initial Attention"]
    init_attn --> multi_stage["Multi-Stage Attention Computation"]
    skip_init --> multi_stage
    multi_stage --> output["Attention Output"]
```

Sources: [inf_llm/attention/infinite_lm.py:6-100]()

## Function Interface

The `infinite_lm_forward` function creates a forward pass implementation with configurable parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `n_local` | int | Number of recent tokens to maintain in local attention |
| `n_init` | int | Number of initial tokens to preserve for context foundation |
| `fattn` | bool | Whether to use Flash Attention optimization |

The returned forward function accepts standard attention parameters including query, key-value tensors, position bias, and caching controls.

Sources: [inf_llm/attention/infinite_lm.py:6-15]()

## Cache Management Strategy

The caching mechanism implements a sophisticated sliding window approach:

```mermaid
graph LR
    subgraph "Sequence Tokens"
        init_tokens["Initial Tokens<br/>(0 to n_init)"]
        middle_tokens["Middle Tokens<br/>(Discarded)"]
        local_tokens["Local Tokens<br/>(last n_local)"]
    end
    
    subgraph "Cache Structure"
        cached_init["Cached Initial<br/>h_k_cache[:,:,:n_init,:]"]
        cached_local["Cached Local<br/>h_k_cache[:,:,-n_local:,:]"]
    end
    
    init_tokens --> cached_init
    local_tokens --> cached_local
    
    subgraph "Attention Computation"
        local_attention["Local Attention<br/>Recent Context"]
        init_attention["Initial Attention<br/>Foundational Context"]
    end
    
    cached_local --> local_attention
    cached_init --> init_attention
```

When sequence length exceeds `n_local + n_init`, the cache maintains only the initial and local portions:

```python
h_k_cache = torch.cat([h_k[:,:, :n_init, :], h_k[:, :, max(0, h_k.size(-2) - n_local):, :]], dim=2)
```

Sources: [inf_llm/attention/infinite_lm.py:40-49]()

## Multi-Stage Attention Computation

The attention computation occurs in two distinct stages coordinated through the `Attn` class:

### Local Attention Stage

Processes recent tokens with position-aware attention:

```mermaid
graph TD
    local_query["local_h_q<br/>(Current Query)"] --> position_bias["Position Bias Application"]
    local_keys["local_h_k<br/>(Recent Keys)"] --> position_bias
    position_bias --> local_computation["Local Attention Computation"]
    local_values["local_h_v<br/>(Recent Values)"] --> local_computation
    local_computation --> local_result["Local Attention Result"]
```

The local attention applies position bias to both query and key tensors and operates on a sliding window of recent tokens.

Sources: [inf_llm/attention/infinite_lm.py:54-62]()

### Initial Attention Stage

Handles foundational context from sequence beginning:

```mermaid
graph TD
    init_query["init_h_q<br/>(Query with Fixed Position)"] --> init_computation["Initial Attention Computation"]
    init_keys["init_h_k<br/>(First n_init Keys)"] --> init_computation
    init_values["init_h_v<br/>(First n_init Values)"] --> init_computation
    init_computation --> init_result["Initial Attention Result"]
    
    position_fix["apply_rotary_pos_emb_one_angle<br/>(Fixed at n_local position)"] --> init_query
```

The initial attention uses a fixed rotary position embedding at the `n_local` position to maintain consistent positional relationships.

Sources: [inf_llm/attention/infinite_lm.py:63-84]()

## Integration with Multi-Stage Dot Product Attention

The infinite LM attention leverages the multi-stage dot product attention backend through the `Attn` class:

```mermaid
graph LR
    subgraph "Attention Setup"
        attn_init["Attn(shape, dtype, device)"]
    end
    
    subgraph "Stage Appending"
        append_local["attn.append(local_h_q, local_h_k, local_h_v,<br/>sliding_window=n_local)"]
        append_init["attn.append(init_h_q, init_h_k, init_h_v,<br/>end=True, complement_sliding_window=True)"]
    end
    
    subgraph "Result Computation"
        get_result["attn.get_result()"]
        final_output["Attention Score Output"]
    end
    
    attn_init --> append_local
    append_local --> append_init
    append_init --> get_result
    get_result --> final_output
```

The two attention stages are configured with different sliding window parameters:
- Local stage: `sliding_window=n_local`
- Initial stage: `sliding_window=(len_k - len_q, n_local)` with `complement_sliding_window=True`

Sources: [inf_llm/attention/infinite_lm.py:85-89]()

## Output Processing and Tensor Reshaping

The final attention scores undergo dimensional transformations to match expected output format:

| Operation | Input Shape | Output Shape |
|-----------|-------------|--------------|
| View | `(batch*num_heads, len_q, dim_head)` | `(batch, num_heads, len_q, dim_head)` |
| Permute | `(batch, num_heads, len_q, dim_head)` | `(batch, len_q, num_heads, dim_head)` |
| Reshape | `(batch, len_q, num_heads, dim_head)` | `(batch, len_q, num_heads*dim_head)` |

The final output passes through the attention output projection layer before returning either the score alone or a tuple including the updated cache.

Sources: [inf_llm/attention/infinite_lm.py:90-98]()

---

# Page: Stream LM Attention

# Stream LM Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/stream_llm.py](inf_llm/attention/stream_llm.py)

</details>



## Purpose and Scope

Stream LM Attention implements a streaming attention mechanism designed for efficient processing of long sequences with bounded memory usage. This mechanism maintains a sliding window of recent tokens (`n_local`) combined with a fixed set of initial tokens (`n_init`) to approximate full attention while using constant memory.

This document covers the `stream_llm_forward` function and its key-value caching strategy. For the underlying attention computation backend, see [Dot Product Attention Implementations](#3.3). For an alternative infinite context approach, see [Infinite LM Attention](#3.1).

## Architecture Overview

The Stream LM attention mechanism combines local sliding window attention with initial token attention to process arbitrarily long sequences while maintaining constant memory usage.

```mermaid
graph TD
    Input["query, key_value tensors"] --> Projection["Linear Projections"]
    Projection --> Cache["Key-Value Cache Management"]
    
    subgraph CacheStrategy["Caching Strategy"]
        PastKV["past_key_value"] --> Concat["Concatenate with new KV"]
        Concat --> Window["Sliding Window Logic"]
        Window --> LocalCache["Local: last n_local tokens"]
        Window --> InitCache["Initial: first n_init tokens"]
    end
    
    Cache --> CacheStrategy
    
    subgraph AttentionComp["Attention Computation"]
        LocalAttn["Local Attention<br/>(recent tokens)"]
        InitAttn["Initial Attention<br/>(first tokens)"]
        MultiStage["Multi-Stage Attention"]
    end
    
    LocalCache --> LocalAttn
    InitCache --> InitAttn
    LocalAttn --> MultiStage
    InitAttn --> MultiStage
    
    subgraph PositionEmb["Position Embeddings"]
        LocalRoPE["Local RoPE<br/>(relative positions)"]
        InitRoPE["Initial RoPE<br/>(absolute positions)"]
    end
    
    LocalAttn --> LocalRoPE
    InitAttn --> InitRoPE
    
    MultiStage --> Output["Attention Output"]
    Output --> ProjectOut["Output Projection"]
    ProjectOut --> Result["Final Result"]
```

Sources: [inf_llm/attention/stream_llm.py:6-111]()

## Key-Value Cache Management

The Stream LM attention implements a sophisticated caching strategy that maintains both recent tokens and initial context tokens while discarding middle tokens to achieve constant memory usage.

### Cache Structure

| Component | Size | Purpose |
|-----------|------|---------|
| Initial tokens | `n_init` | Preserve important early context |
| Local tokens | `n_local` | Maintain recent conversation state |
| Discarded tokens | `len_k - n_init - n_local` | Tokens beyond memory limits |

### Caching Logic

The caching logic varies based on the total sequence length:

**Short sequences** (`len_k <= n_local + n_init`):
- Cache all key-value pairs
- No tokens are discarded

**Long sequences** (`len_k > n_local + n_init`):
- Cache first `n_init` tokens
- Cache last `n_local` tokens  
- Discard middle tokens

```mermaid
graph LR
    subgraph ShortSeq["Short Sequence (≤ n_local + n_init)"]
        AllTokens["Cache All Tokens"]
    end
    
    subgraph LongSeq["Long Sequence (> n_local + n_init)"]
        InitTokens["First n_init tokens"]
        DiscardedTokens["Discarded middle tokens"]
        LocalTokens["Last n_local tokens"]
        
        InitTokens --> DiscardedTokens
        DiscardedTokens --> LocalTokens
    end
    
    Input["Input Sequence"] --> Decision{len_k <= n_local + n_init?}
    Decision -->|Yes| ShortSeq
    Decision -->|No| LongSeq
```

Sources: [inf_llm/attention/stream_llm.py:42-50]()

## Attention Computation Process

The Stream LM attention uses a multi-stage approach that separately computes attention for local and initial token segments, then combines them using the multi-stage dot production attention backend.

### Computation Stages

1. **Tensor Preparation**: Project input queries and key-values through linear layers
2. **Cache Integration**: Concatenate new tokens with cached key-values  
3. **Windowing**: Apply sliding window logic to limit attention scope
4. **Multi-Stage Attention**: Compute separate attention for local and initial segments
5. **Result Combination**: Merge attention outputs from both segments

### Implementation Flow

```mermaid
graph TD
    QueryKV["Query & Key-Value Tensors"] --> LinearProj["project_q, project_k, project_v"]
    LinearProj --> Reshape["Reshape to (batch, num_heads, seq_len, dim_head)"]
    
    Reshape --> CacheConcat["Concatenate with past_key_value"]
    CacheConcat --> WindowFilter["Apply Sliding Window Filter"]
    
    subgraph LocalPath["Local Attention Path"]
        LocalQKV["local_h_q, local_h_k, local_h_v"]
        LocalRoPE["Apply RoPE (relative positions)"]
        LocalQKV --> LocalRoPE
    end
    
    subgraph InitPath["Initial Attention Path"]
        InitQKV["init_h_q, init_h_k, init_h_v"]
        InitRoPE["Apply RoPE (absolute positions)"]
        InitQKV --> InitRoPE
    end
    
    WindowFilter --> LocalPath
    WindowFilter --> InitPath
    
    LocalRoPE --> MultiStageAttn["Multi-Stage Dot Production Attention"]
    InitRoPE --> MultiStageAttn
    
    MultiStageAttn --> AttentionOut["attention_out projection"]
    AttentionOut --> FinalResult["Final Attention Result"]
```

Sources: [inf_llm/attention/stream_llm.py:22-109]()

## Position Embedding Integration

Stream LM attention implements specialized rotary position embedding (RoPE) handling for both local and initial token segments, ensuring consistent positional encoding across the cached tokens.

### Position Embedding Strategy

**Local tokens**: Use relative positions through standard RoPE application via `position_bias(h_q_, h_k_)`

**Initial tokens**: Use absolute positions by applying RoPE with specific position indices:
- Query: Apply `apply_rotary_pos_emb_one_angle` at position `n_local + n_init`
- Key: Apply `apply_rotary_pos_emb` with cached cosine/sine values for positions 0 to `n_init`

### Edge Case Handling

When the sequence length is shorter than the local window (`len_k <= n_local`), the initial attention components are set to empty tensors to avoid computation overhead.

Sources: [inf_llm/attention/stream_llm.py:64-89]()

## Multi-Stage Attention Backend Integration

The Stream LM attention leverages the multi-stage dot production attention backend to efficiently compute attention across the local and initial token segments.

### Backend Configuration

The attention backend is configured through `get_multi_stage_dot_production_attention(fattn)`, where `fattn` determines whether to use Flash Attention optimizations.

### Attention Segment Scheduling

1. **Local segment**: Added with `sliding_window=n_local` parameter
2. **Initial segment**: Added with `end=True` and complementary sliding window configuration

The multi-stage backend handles the efficient computation and combination of attention across these segments.

Sources: [inf_llm/attention/stream_llm.py:92-99]()

---

# Page: Dot Product Attention Implementations

# Dot Product Attention Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/base.py](inf_llm/attention/dot_production_attention/base.py)
- [inf_llm/attention/dot_production_attention/torch_impl.py](inf_llm/attention/dot_production_attention/torch_impl.py)
- [inf_llm/attention/dot_production_attention/triton_impl.py](inf_llm/attention/dot_production_attention/triton_impl.py)

</details>



This document covers the low-level dot product attention computation implementations in InfLLM. These implementations provide the core mathematical operations for multi-stage attention mechanisms that enable infinite context processing. The implementations include both a PyTorch-based fallback and a high-performance Triton GPU kernel implementation.

For information about the higher-level attention mechanisms that use these implementations, see [Infinite LM Attention](#3.1) and [Stream LM Attention](#3.2). For details about the attention forward interface that orchestrates these implementations, see [Attention Forward Interface](#2.2).

## Implementation Architecture

The dot product attention system uses a multi-stage computation model where attention is computed incrementally across different memory segments (local, global, initial context). This allows for memory-efficient processing of very long sequences.

### Class Hierarchy

```mermaid
classDiagram
    class MultiStageDotProductionAttention {
        +q_shape: tuple
        +dtype: torch.dtype
        +device: torch.device
        +ret: torch.Tensor
        +score_list: list
        +append(q, k, v, **kwargs)
        +get_result()
    }
    
    class TorchMultiStageDotProductionAttention {
        +logits_list: list
        +v_list: list
        +mask_list: list
        +get_score_list: list
        +kv_len_list: list
        +finalize()
        +append(q, k, v, **kwargs)
    }
    
    class TritonMultiStageDotProductionAttention {
        +o: torch.Tensor
        +m: torch.Tensor
        +l: torch.Tensor
        +q_list: list
        +k_list: list
        +sliding_window_list: list
        +finalize()
        +append(q, k, v, **kwargs)
    }
    
    MultiStageDotProductionAttention <|-- TorchMultiStageDotProductionAttention
    MultiStageDotProductionAttention <|-- TritonMultiStageDotProductionAttention
```

**Sources:** [inf_llm/attention/dot_production_attention/base.py:3-31](), [inf_llm/attention/dot_production_attention/torch_impl.py:6-97](), [inf_llm/attention/dot_production_attention/triton_impl.py:488-557]()

### Multi-Stage Computation Flow

```mermaid
graph TB
    subgraph "Stage Processing"
        INIT["MultiStageDotProductionAttention.__init__()"]
        APPEND1["append(q1, k1, v1)"]
        APPEND2["append(q2, k2, v2)"]
        APPENDN["append(qN, kN, vN, end=True)"]
        FINALIZE["finalize()"]
        RESULT["get_result()"]
    end
    
    subgraph "PyTorch Implementation"
        TORCH_COLLECT["Collect logits_list, v_list, mask_list"]
        TORCH_SOFTMAX["torch.softmax(cat(logits_list))"]
        TORCH_MATMUL["torch.matmul(p, v) for each stage"]
    end
    
    subgraph "Triton Implementation"
        TRITON_FWD["_attn_fwd kernel execution"]
        TRITON_ACCUMULATE["Accumulate o, m, l tensors"]
        TRITON_SCORE["get_score() via _score_kernel"]
    end
    
    INIT --> APPEND1
    APPEND1 --> APPEND2
    APPEND2 --> APPENDN
    APPENDN --> FINALIZE
    FINALIZE --> RESULT
    
    APPEND1 --> TORCH_COLLECT
    APPEND1 --> TRITON_FWD
    
    TORCH_COLLECT --> TORCH_SOFTMAX
    TORCH_SOFTMAX --> TORCH_MATMUL
    
    TRITON_FWD --> TRITON_ACCUMULATE
    TRITON_ACCUMULATE --> TRITON_SCORE
```

**Sources:** [inf_llm/attention/dot_production_attention/base.py:19-31](), [inf_llm/attention/dot_production_attention/torch_impl.py:15-96](), [inf_llm/attention/dot_production_attention/triton_impl.py:521-557]()

## PyTorch Implementation

The `TorchMultiStageDotProductionAttention` class provides a standard PyTorch-based implementation that serves as a reliable fallback when Triton kernels are not available or suitable.

### Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Multi-head Group Support** | [torch_impl.py:52-58]() | Handles grouped-query attention by expanding key-value heads |
| **Sliding Window Masking** | [torch_impl.py:60-78]() | Supports both normal and complement sliding window attention |
| **Deferred Computation** | [torch_impl.py:15-36]() | Collects all stages before computing final softmax |
| **Memory Efficiency** | [torch_impl.py:86-93]() | Uses masked operations to avoid unnecessary computations |

### Computation Process

```mermaid
sequenceDiagram
    participant Client
    participant TorchImpl as "TorchMultiStageDotProductionAttention"
    participant Storage as "Internal Lists"
    
    Client->>TorchImpl: append(q1, k1, v1)
    TorchImpl->>TorchImpl: Expand k,v for GQA
    TorchImpl->>TorchImpl: Create sliding window mask
    TorchImpl->>TorchImpl: Compute logits = q @ k.T
    TorchImpl->>Storage: Store logits, v, mask
    
    Client->>TorchImpl: append(q2, k2, v2)
    TorchImpl->>Storage: Store logits, v, mask
    
    Client->>TorchImpl: append(qN, kN, vN, end=True)
    TorchImpl->>Storage: Store logits, v, mask
    TorchImpl->>TorchImpl: finalize()
    TorchImpl->>TorchImpl: p = softmax(cat(logits_list))
    TorchImpl->>TorchImpl: ret += matmul(p_masked, v) for each stage
    TorchImpl->>Client: Return final result
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:39-96]()

## Triton Implementation

The `TritonMultiStageDotProductionAttention` class provides a high-performance GPU kernel implementation based on Flash Attention v2 algorithm, optimized for memory efficiency and computational speed.

### Core Kernels

The implementation includes two main Triton kernels:

| Kernel | Purpose | Key Parameters |
|--------|---------|----------------|
| `_attn_fwd` | Forward attention computation | `BLOCK_M=64, BLOCK_N=64, BLOCK_DMODEL` |
| `_score_kernel` | Attention score extraction | Used for retrieving attention weights |

### Memory Management

```mermaid
graph LR
    subgraph "Triton Memory Layout"
        Q_BLOCK["Q blocks (BLOCK_M × BLOCK_DMODEL)"]
        K_BLOCK["K blocks (BLOCK_DMODEL × BLOCK_N)"]
        V_BLOCK["V blocks (BLOCK_N × BLOCK_DMODEL)"]
        O_TENSOR["Output tensor (o)"]
        M_TENSOR["Max values (m)"]
        L_TENSOR["Sum values (l)"]
    end
    
    subgraph "Block Processing"
        INNER_LOOP["_attn_fwd_inner loop"]
        QK_COMPUTE["qk = q @ k"]
        SOFTMAX_ONLINE["Online softmax update"]
        ACCUMULATE["acc += p @ v"]
    end
    
    Q_BLOCK --> QK_COMPUTE
    K_BLOCK --> QK_COMPUTE
    V_BLOCK --> ACCUMULATE
    QK_COMPUTE --> SOFTMAX_ONLINE
    SOFTMAX_ONLINE --> ACCUMULATE
    ACCUMULATE --> O_TENSOR
    SOFTMAX_ONLINE --> M_TENSOR
    SOFTMAX_ONLINE --> L_TENSOR
```

**Sources:** [inf_llm/attention/dot_production_attention/triton_impl.py:24-111](), [inf_llm/attention/dot_production_attention/triton_impl.py:488-557]()

### Sliding Window Support

The Triton implementation supports sophisticated sliding window patterns for efficient local attention:

```python
# Sliding window distance calculation
dist = tl.arange(0, BLOCK_M)[:, None] - tl.arange(0, BLOCK_N)[None, :] \
       + start_m * BLOCK_M - start_n + sliding_window_offset

# Normal sliding window
mask = (dist >= 0) & (dist < sliding_window_size)

# Complement sliding window  
mask = (dist >= sliding_window_size)
```

**Sources:** [inf_llm/attention/dot_production_attention/triton_impl.py:66-75](), [inf_llm/attention/dot_production_attention/triton_impl.py:303-318]()

### Error Handling and Fallbacks

The implementation includes robust error handling for GPU resource limitations:

```mermaid
graph TD
    EXECUTE["Execute Triton kernel"]
    CHECK_ERROR{"triton.OutOfResources?"}
    REDUCE_BLOCKS["_BLOCK_N //= 2<br/>_BLOCK_M //= 2"]
    WARN["Issue warning"]
    RETRY["Retry with smaller blocks"]
    SUCCESS["Return result"]
    
    EXECUTE --> CHECK_ERROR
    CHECK_ERROR -->|Yes| REDUCE_BLOCKS
    CHECK_ERROR -->|No| SUCCESS
    REDUCE_BLOCKS --> WARN
    WARN --> RETRY
    RETRY --> SUCCESS
```

**Sources:** [inf_llm/attention/dot_production_attention/triton_impl.py:380-399](), [inf_llm/attention/dot_production_attention/triton_impl.py:452-478]()

## Performance Characteristics

| Implementation | Memory Usage | Compute Speed | Flexibility |
|----------------|--------------|---------------|-------------|
| **PyTorch** | Higher (stores all logits) | Moderate | High (works everywhere) |
| **Triton** | Lower (online computation) | High (fused kernels) | GPU-dependent |

The system automatically selects the appropriate implementation based on available hardware and memory constraints, with the PyTorch implementation serving as a universal fallback.

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:1-97](), [inf_llm/attention/dot_production_attention/triton_impl.py:1-557]()

---

# Page: Triton Implementation

# Triton Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/triton_impl.py](inf_llm/attention/dot_production_attention/triton_impl.py)

</details>



This document covers the high-performance GPU kernel implementation of multi-stage attention using Triton. The `TritonMultiStageDotProductionAttention` class provides a fused, memory-efficient implementation of the Flash Attention v2 algorithm optimized for infinite context scenarios with sliding window support.

For the standard PyTorch fallback implementation, see [PyTorch Implementation](#3.3.2). For the broader attention mechanism overview, see [Dot Product Attention Implementations](#3.3).

## Overview

The Triton implementation provides GPU-optimized kernels for computing multi-stage attention with support for sliding windows, complement sliding windows, and incremental processing. It implements the Flash Attention v2 algorithm using Triton's JIT compilation for maximum performance on modern GPUs.

**Core Components:**
- **Attention Kernels**: `_attn_fwd` and `_attn_fwd_inner` for fused attention computation
- **Score Kernels**: `_score_kernel` for computing attention scores separately  
- **Main Class**: `TritonMultiStageDotProductionAttention` for orchestrating multi-stage processing
- **Resource Management**: Automatic block size reduction when GPU memory is limited

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:1-557]()

## Kernel Architecture

### Attention Forward Kernels

```mermaid
graph TB
    subgraph "Triton Attention Kernels"
        ATTN_FWD["_attn_fwd"]
        ATTN_INNER["_attn_fwd_inner"] 
        SCORE_KERNEL["_score_kernel"]
    end
    
    subgraph "Memory Management"
        Q_PTR["Q_block_ptr<br/>Query Pointers"]
        K_PTR["K_block_ptr<br/>Key Pointers"] 
        V_PTR["V_block_ptr<br/>Value Pointers"]
        O_PTR["O_block_ptr<br/>Output Pointers"]
    end
    
    subgraph "Sliding Window Logic"
        WINDOW_OFFSET["sliding_window_offset"]
        WINDOW_SIZE["sliding_window_size"]
        COMPLEMENT["COMPLEMENT_SLIDING_WINDOW"]
        MASK["Attention Mask Computation"]
    end
    
    subgraph "Block Processing"
        BLOCK_M["BLOCK_M=64<br/>Query Block Size"]
        BLOCK_N["BLOCK_N=64<br/>Key/Value Block Size"] 
        BLOCK_DMODEL["BLOCK_DMODEL<br/>Feature Dimension"]
    end
    
    ATTN_FWD --> ATTN_INNER
    ATTN_FWD --> Q_PTR
    ATTN_FWD --> K_PTR
    ATTN_FWD --> V_PTR
    ATTN_FWD --> O_PTR
    
    ATTN_INNER --> WINDOW_OFFSET
    ATTN_INNER --> WINDOW_SIZE
    ATTN_INNER --> COMPLEMENT
    ATTN_INNER --> MASK
    
    ATTN_INNER --> BLOCK_M
    ATTN_INNER --> BLOCK_N
    ATTN_INNER --> BLOCK_DMODEL
    
    SCORE_KERNEL --> Q_PTR
    SCORE_KERNEL --> K_PTR
    SCORE_KERNEL --> MASK
```

The `_attn_fwd` kernel [inf_llm/attention/dot_production_attention/triton_impl.py:121-223]() orchestrates the main attention computation, while `_attn_fwd_inner` [inf_llm/attention/dot_production_attention/triton_impl.py:25-111]() handles the core matrix multiplication and softmax operations in a fused manner.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:24-223]()

### Sliding Window Implementation

```mermaid
graph LR
    subgraph "Sliding Window Processing"
        INPUT_DIST["dist = query_pos - key_pos + offset"]
        NORMAL_MASK["mask = (dist >= 0) & (dist < window_size)"]
        COMPLEMENT_MASK["mask = (dist >= window_size)"]
        APPLY_MASK["qk = where(mask, qk, -inf)"]
    end
    
    subgraph "Window Parameters"
        OFFSET["sliding_window_offset<br/>Position adjustment"]
        SIZE["sliding_window_size<br/>Window span"]
        COMP_FLAG["COMPLEMENT_SLIDING_WINDOW<br/>Boolean flag"]
    end
    
    OFFSET --> INPUT_DIST
    SIZE --> NORMAL_MASK
    SIZE --> COMPLEMENT_MASK
    COMP_FLAG --> NORMAL_MASK
    COMP_FLAG --> COMPLEMENT_MASK
    
    INPUT_DIST --> NORMAL_MASK
    INPUT_DIST --> COMPLEMENT_MASK
    NORMAL_MASK --> APPLY_MASK
    COMPLEMENT_MASK --> APPLY_MASK
```

The sliding window logic [inf_llm/attention/dot_production_attention/triton_impl.py:66-75]() computes relative distances between query and key positions and applies masks to restrict attention to specific ranges. The `COMPLEMENT_SLIDING_WINDOW` flag allows attending to tokens outside the normal sliding window.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:66-88](), [inf_llm/attention/dot_production_attention/triton_impl.py:303-318]()

## Multi-Stage Attention Class

### TritonMultiStageDotProductionAttention Interface

```mermaid
graph TB
    subgraph "Class State Management"
        INIT_STATE["__init__<br/>Initialize buffers and state"]
        O_BUFFER["self.o<br/>Output accumulator"]
        M_BUFFER["self.m<br/>Max values buffer"]
        L_BUFFER["self.l<br/>Sum values buffer"]
    end
    
    subgraph "Processing Pipeline"
        APPEND["append()<br/>Process Q,K,V chunk"]
        FORWARD_CALL["_forward()<br/>Call Triton kernel"]
        UPDATE_STATE["Update o, m, l buffers"]
    end
    
    subgraph "Score Tracking"
        Q_LIST["self.q_list<br/>Query tensors"]
        K_LIST["self.k_list<br/>Key tensors"]
        WINDOW_LIST["self.sliding_window_list<br/>Window parameters"]
        GET_SCORE_FUNC["get_score()<br/>Compute attention scores"]
    end
    
    subgraph "Finalization"
        FINALIZE["finalize()<br/>Complete processing"]
        SCORE_COMPUTE["Compute final scores"]
        RETURN_RESULT["self.ret<br/>Final output"]
    end
    
    INIT_STATE --> O_BUFFER
    INIT_STATE --> M_BUFFER  
    INIT_STATE --> L_BUFFER
    
    APPEND --> FORWARD_CALL
    FORWARD_CALL --> UPDATE_STATE
    UPDATE_STATE --> O_BUFFER
    UPDATE_STATE --> M_BUFFER
    UPDATE_STATE --> L_BUFFER
    
    APPEND --> Q_LIST
    APPEND --> K_LIST
    APPEND --> WINDOW_LIST
    
    FINALIZE --> GET_SCORE_FUNC
    GET_SCORE_FUNC --> SCORE_COMPUTE
    SCORE_COMPUTE --> RETURN_RESULT
```

The `TritonMultiStageDotProductionAttention` class [inf_llm/attention/dot_production_attention/triton_impl.py:488-557]() manages incremental attention computation across multiple stages, maintaining running statistics in the `o`, `m`, and `l` buffers for efficient Flash Attention-style processing.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:488-557]()

## Resource Management and Error Handling

The implementation includes automatic resource management that handles GPU memory limitations:

| Component | Behavior | Fallback Strategy |
|-----------|----------|-------------------|
| `_BLOCK_N` | Initial: 64 | Halve on `triton.OutOfResources` |
| `_BLOCK_M` | Initial: 64 | Halve on `triton.OutOfResources` |
| Kernel Launch | Primary attempt | Retry with smaller blocks |
| Memory Allocation | Round query length to 64 multiples | Ensures aligned access |

The error handling logic [inf_llm/attention/dot_production_attention/triton_impl.py:380-399]() and [inf_llm/attention/dot_production_attention/triton_impl.py:452-478]() automatically reduces block sizes when GPU resources are insufficient, ensuring the kernels can run on various hardware configurations.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:21-22](), [inf_llm/attention/dot_production_attention/triton_impl.py:380-399](), [inf_llm/attention/dot_production_attention/triton_impl.py:452-478]()

## Key Functions and Parameters

### Core Forward Function

The `_forward` function [inf_llm/attention/dot_production_attention/triton_impl.py:403-484]() serves as the main entry point for kernel execution:

**Parameters:**
- `q`, `k`, `v`: Query, key, value tensors
- `sm_scale`: Scaling factor (1/√d_k)
- `o`, `m`, `l`: Output, max, and sum buffers for incremental processing
- `sliding_window`: Tuple of (offset, size) for windowed attention
- `init`: Boolean indicating first stage initialization
- `end`: Boolean indicating final stage processing
- `complement_sliding_window`: Boolean for attending outside window

**Kernel Constraints:**
- Supports feature dimensions: 16, 32, 64, 128
- Query length rounded to 64-byte boundaries for alignment
- Block sizes adapt automatically based on GPU memory

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:403-484]()

### Score Computation

The `get_score` function [inf_llm/attention/dot_production_attention/triton_impl.py:337-401]() computes attention scores separately from value aggregation, useful for analyzing attention patterns:

**Returns:** Tensor of shape `(batch_size, num_heads, key_length)` containing attention scores for each key position.

Sources: [inf_llm/attention/dot_production_attention/triton_impl.py:337-401]()

---

# Page: PyTorch Implementation

# PyTorch Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/torch_impl.py](inf_llm/attention/dot_production_attention/torch_impl.py)

</details>



This document covers the PyTorch-based implementation of multi-stage dot product attention in InfLLM. This implementation serves as the standard fallback backend for attention computation when Triton kernels are not available or preferred. For the high-performance Triton GPU kernel implementation, see [3.3.1](#3.3.1).

The PyTorch implementation provides the same multi-stage attention functionality as the Triton version but uses standard PyTorch operations for broader compatibility across different hardware configurations.

## TorchMultiStageDotProductionAttention Class

The core PyTorch implementation is contained in the `TorchMultiStageDotProductionAttention` class, which inherits from `MultiStageDotProductionAttention` and implements the multi-stage attention pattern using PyTorch tensors and operations.

```mermaid
graph TD
    Base["MultiStageDotProductionAttention<br/>(base.py)"]
    Torch["TorchMultiStageDotProductionAttention<br/>(torch_impl.py)"]
    
    Base --> Torch
    
    subgraph "Instance Variables"
        logits_list["logits_list[]<br/>Accumulated logits"]
        v_list["v_list[]<br/>Value tensors"]
        mask_list["mask_list[]<br/>Attention masks"]
        get_score_list["get_score_list[]<br/>Score tracking flags"]
        kv_len_list["kv_len_list[]<br/>Key-value lengths"]
    end
    
    Torch --> logits_list
    Torch --> v_list
    Torch --> mask_list
    Torch --> get_score_list
    Torch --> kv_len_list
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:6-14]()

## Multi-Stage Processing Workflow

The PyTorch implementation follows a two-phase approach: accumulation during `append()` calls and final computation during `finalize()`.

### Stage Accumulation Process

```mermaid
graph TB
    subgraph "append() Method Flow"
        Input["q, k, v tensors<br/>sliding_window params"]
        GQA["Group Query Attention<br/>Head Expansion"]
        Mask["Sliding Window<br/>Mask Generation"]
        Logits["Attention Logits<br/>q @ k.T / √d"]
        Store["Store in Lists<br/>logits_list, v_list, etc."]
    end
    
    Input --> GQA
    GQA --> Mask
    Mask --> Logits
    Logits --> Store
    
    subgraph "Mask Types"
        Standard["Standard: ones mask"]
        Window["Sliding Window: dist < window_size"]
        Complement["Complement: dist >= window_size"]
    end
    
    Mask --> Standard
    Mask --> Window
    Mask --> Complement
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:39-97]()

### Final Computation Process

```mermaid
graph TB
    subgraph "finalize() Method Flow"
        Concat["Concatenate Logits<br/>torch.cat(logits_list, dim=-1)"]
        Softmax["Global Softmax<br/>torch.softmax(logits, dim=-1)"]
        Split["Split Probabilities<br/>by kv_len_list"]
        MaskApply["Apply Masks<br/>torch.masked_fill"]
        MatMul["Weighted Sum<br/>p @ v for each stage"]
        Accumulate["Accumulate Results<br/>self.ret.add_()"]
    end
    
    Concat --> Softmax
    Softmax --> Split
    Split --> MaskApply
    MaskApply --> MatMul
    MatMul --> Accumulate
    
    subgraph "Score Tracking"
        ScoreCheck["get_score flag check"]
        ScoreSum["tmp.sum(dim=-2)"]
        ScoreStore["score_list.append()"]
    end
    
    MaskApply --> ScoreCheck
    ScoreCheck --> ScoreSum
    ScoreSum --> ScoreStore
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:15-37]()

## Grouped Query Attention Support

The implementation supports Grouped Query Attention (GQA) where the number of key-value heads differs from the number of query heads. This is handled by expanding the key and value tensors to match the query head dimension.

| Feature | Implementation | Code Location |
|---------|---------------|---------------|
| Head Count Check | `num_heads != num_heads_kv` | [torch_impl.py:52]() |
| Group Calculation | `num_group = num_heads // num_heads_kv` | [torch_impl.py:54]() |
| Tensor Expansion | `k[:, :, None, :, :].expand()` | [torch_impl.py:55-56]() |
| Reshaping | `k.reshape(shape[0], num_heads, ...)` | [torch_impl.py:56]() |

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:50-58]()

## Sliding Window Attention Mechanisms

The PyTorch implementation supports multiple sliding window attention patterns through configurable masking:

```mermaid
graph LR
    subgraph "Window Types"
        NoWindow["sliding_window=None<br/>Full Attention"]
        IntWindow["sliding_window=int<br/>Fixed Window Size"]
        TupleWindow["sliding_window=(offset, size)<br/>Custom Window"]
    end
    
    subgraph "Distance Calculation"
        QPos["Query Positions<br/>arange(len_q)"]
        KPos["Key Positions<br/>arange(len_k)"]
        Dist["Distance Matrix<br/>q_idx - k_idx + offset"]
    end
    
    subgraph "Mask Generation"
        Standard["Standard Window<br/>(dist < size) & (dist >= 0)"]
        Complement["Complement Window<br/>dist >= size"]
    end
    
    NoWindow --> QPos
    IntWindow --> QPos
    TupleWindow --> QPos
    
    QPos --> Dist
    KPos --> Dist
    
    Dist --> Standard
    Dist --> Complement
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:60-79]()

## Integration with InfLLM Attention System

The `TorchMultiStageDotProductionAttention` class integrates with the broader InfLLM attention mechanisms by providing the computational backend for multi-stage attention operations:

```mermaid
graph TB
    subgraph "Attention Layer Selection"
        AttentionType["inf_llm_forward<br/>attention_type parameter"]
        Backend["Backend Selection<br/>torch vs triton"]
    end
    
    subgraph "PyTorch Implementation"
        TorchClass["TorchMultiStageDotProductionAttention"]
        Methods["append() → finalize()"]
    end
    
    subgraph "Usage Patterns"
        LocalAttn["Local Attention<br/>Recent tokens"]
        InitAttn["Initial Attention<br/>First tokens"]
        GlobalAttn["Global Attention<br/>Memory units"]
    end
    
    AttentionType --> Backend
    Backend --> TorchClass
    TorchClass --> Methods
    
    Methods --> LocalAttn
    Methods --> InitAttn
    Methods --> GlobalAttn
```

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:6]()

## Performance Characteristics

The PyTorch implementation provides several advantages for compatibility and debugging:

| Aspect | PyTorch Implementation | Notes |
|--------|----------------------|-------|
| **Hardware Support** | All PyTorch-compatible devices | CPU, GPU, TPU support |
| **Memory Management** | Standard PyTorch operations | Automatic gradient tracking |
| **Debugging** | Full PyTorch debugging tools | Tensor inspection, profiling |
| **Precision** | Standard PyTorch dtypes | fp16, fp32, bf16 support |
| **Overhead** | Higher than Triton | Multiple tensor operations |

The implementation trades some performance for compatibility, making it suitable for development, debugging, and deployment scenarios where Triton kernels are not available.

**Sources:** [inf_llm/attention/dot_production_attention/torch_impl.py:1-97]()

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/rope.py](inf_llm/attention/rope.py)
- [inf_llm/attention/utils.py](inf_llm/attention/utils.py)
- [inf_llm/utils/patch.py](inf_llm/utils/patch.py)

</details>



This section describes how InfLLM integrates with existing pre-trained models without requiring retraining. The model integration system enables seamless compatibility with HuggingFace transformers by dynamically patching attention mechanisms and position embeddings. This allows InfLLM's infinite context capabilities to be applied to models like LLaMA, Mistral, Qwen2, and MiniCPM.

For details about the specific attention mechanisms that get integrated, see [Attention Mechanisms](#3). For information about the core context management that these integrations enable, see [Context Manager](#2.1).

## Integration Architecture Overview

The model integration system consists of three main components that work together to transform standard transformer models into infinite-context capable models:

**Model Patching System**
```mermaid
flowchart TD
    HF_MODEL["HuggingFace Model"] --> DETECT["Model Type Detection"]
    DETECT --> EXTRACT["Extract Attention Classes"]
    EXTRACT --> WRAP["Wrap with huggingface_forward"]
    WRAP --> REPLACE["Replace attention.forward"]
    REPLACE --> PATCHED["InfLLM-Enabled Model"]
    
    ATTN_TYPES["ATTN_FORWRAD[attn_type]"] --> WRAP
    ROPE["RotaryEmbeddingESM"] --> PATCHED
    
    subgraph "Supported Models"
        LLAMA["LlamaForCausalLM"]
        MISTRAL["MistralForCausalLM"] 
        QWEN["Qwen2ForCausalLM"]
        MINICPM["MiniCPMForCausalLM"]
    end
    
    LLAMA --> DETECT
    MISTRAL --> DETECT
    QWEN --> DETECT
    MINICPM --> DETECT
```

Sources: [inf_llm/utils/patch.py:33-172]()

## Core Patching Process

The `patch_hf()` function serves as the main entry point for integrating InfLLM capabilities with HuggingFace models. The process involves several key steps:

**HuggingFace Forward Wrapper**
```mermaid
flowchart LR
    ORIGINAL["Original HF Attention"] --> WRAPPER["huggingface_forward"]
    WRAPPER --> INFLLM["InfLLM Attention Forward"]
    
    subgraph "Function Parameters"
        HIDDEN["hidden_states"]
        MASK["attention_mask"] 
        POS["position_ids"]
        CACHE["past_key_value"]
        FLAGS["use_cache, output_attentions"]
    end
    
    HIDDEN --> WRAPPER
    MASK --> WRAPPER
    POS --> WRAPPER
    CACHE --> WRAPPER
    FLAGS --> WRAPPER
    
    subgraph "Projection Layers"
        Q_PROJ["self.q_proj"]
        K_PROJ["self.k_proj"]
        V_PROJ["self.v_proj"]
        O_PROJ["self.o_proj"]
    end
    
    WRAPPER --> Q_PROJ
    WRAPPER --> K_PROJ
    WRAPPER --> V_PROJ
    WRAPPER --> O_PROJ
```

The `huggingface_forward()` function [inf_llm/utils/patch.py:4-30]() creates a wrapper that adapts HuggingFace's attention interface to InfLLM's internal attention mechanisms. It extracts the necessary projection layers (`q_proj`, `k_proj`, `v_proj`, `o_proj`) and forwards them to the selected attention implementation.

Sources: [inf_llm/utils/patch.py:4-30]()

## Model-Specific Integration

The patching system supports multiple model architectures through a unified interface. Each model type is detected and handled appropriately:

| Model Type | HuggingFace Class | Attention Class | Model Class |
|------------|-------------------|-----------------|-------------|
| LLaMA | `LlamaForCausalLM` | `LlamaAttention` | `LlamaModel` |
| Mistral | `MistralForCausalLM` | `MistralAttention` | `MistralModel` |
| Qwen2 | `Qwen2ForCausalLM` | `Qwen2Attention` | `Qwen2Model` |
| MiniCPM | `MiniCPMForCausalLM` | Extracted dynamically | Extracted dynamically |

**Model Detection and Patching Flow**
```mermaid
flowchart TD
    INPUT_MODEL["Input Model"] --> CHECK_LLAMA{"isinstance(model, LlamaForCausalLM)"}
    CHECK_LLAMA -->|Yes| LLAMA_CLASSES["Attention = LlamaAttention<br/>Model = LlamaModel"]
    CHECK_LLAMA -->|No| CHECK_MISTRAL{"isinstance(model, MistralForCausalLM)"}
    
    CHECK_MISTRAL -->|Yes| MISTRAL_CLASSES["Attention = MistralAttention<br/>Model = MistralModel"]
    CHECK_MISTRAL -->|No| CHECK_QWEN{"isinstance(model, Qwen2ForCausalLM)"}
    
    CHECK_QWEN -->|Yes| QWEN_CLASSES["Attention = Qwen2Attention<br/>Model = Qwen2Model"]
    CHECK_QWEN -->|No| CHECK_MINICPM{"model.__class__.__name__ == 'MiniCPMForCausalLM'"}
    
    CHECK_MINICPM -->|Yes| MINICPM_CLASSES["Attention = self_attn.__class__<br/>Model = model.__class__"]
    CHECK_MINICPM -->|No| ERROR["ValueError: Unsupported model"]
    
    LLAMA_CLASSES --> EXTRACT_ROPE["Extract hf_rope from layers[0].self_attn.rotary_emb"]
    MISTRAL_CLASSES --> EXTRACT_ROPE
    QWEN_CLASSES --> EXTRACT_ROPE
    MINICPM_CLASSES --> EXTRACT_ROPE
    
    EXTRACT_ROPE --> CREATE_ROPE["Create RotaryEmbeddingESM"]
    CREATE_ROPE --> APPLY_PATCHES["Apply set_forward to all attention layers"]
```

The model detection process [inf_llm/utils/patch.py:137-150]() identifies the model type and extracts the appropriate attention and model classes. This enables the patching system to work across different transformer architectures.

Sources: [inf_llm/utils/patch.py:137-150]()

## Custom Model Forward Implementation

The patching system replaces the model's forward method with a custom implementation that integrates with InfLLM's position bias system:

**Custom Model Forward Key Features**
- Replaces standard position handling with `self.position_bias` (RotaryEmbeddingESM)
- Maintains compatibility with HuggingFace's interface
- Supports all standard parameters: `input_ids`, `attention_mask`, `position_ids`, `past_key_values`, etc.
- Handles caching and output formatting consistently with original models

The custom forward method [inf_llm/utils/patch.py:48-133]() processes input embeddings through all transformer layers while using the custom position bias instead of the original positional encoding.

Sources: [inf_llm/utils/patch.py:48-133]()

## Rotary Position Embeddings Integration

InfLLM includes a custom rotary position embedding implementation optimized for infinite context scenarios. The `RotaryEmbeddingESM` class provides enhanced functionality over standard implementations:

**RotaryEmbeddingESM Architecture**
```mermaid
classDiagram
    class RotaryEmbeddingESM {
        +int base
        +float distance_scale
        +Tensor inv_freq
        +int _seq_len_cached
        +Tensor _cos_cached
        +Tensor _sin_cached
        
        +__init__(dim, base, distance_scale)
        +rotate_half(x)
        +apply_rotary_pos_emb(x, length, right, cos, sin)
        +_update_cos_sin_tables(x, seq_dim)
        +_update_cos_sin_tables_len(seq_len, device, dim)
        +apply_rotary_pos_emb_one_angle(x, index)
        +forward(q, k, seq_dim)
    }
```

**Key Features of Custom RoPE Implementation:**
- **Distance Scaling**: Supports `distance_scale` parameter for extending context length [inf_llm/attention/rope.py:15-19]()
- **Efficient Caching**: Caches cos/sin tables to avoid recomputation [inf_llm/attention/rope.py:27-29]()
- **Dynamic Tensor Dimensions**: Handles 2D, 3D, and 4D tensors automatically [inf_llm/attention/rope.py:56-64]()
- **Single Position Application**: `apply_rotary_pos_emb_one_angle()` for specific position indices [inf_llm/attention/rope.py:89-104]()

Sources: [inf_llm/attention/rope.py:4-112]()

## Attention Utilities

The integration system includes utility functions that support the attention computation process:

**Key-Value Head Repetition**
The `repeat_kv()` function [inf_llm/attention/utils.py:4-13]() handles the expansion of key-value heads for multi-head attention when the number of key-value heads differs from the number of query heads. This is essential for models using grouped-query attention.

```python
# Function signature from utils.py
def repeat_kv(hidden_states: torch.Tensor, n_rep: int) -> torch.Tensor
```

The function transforms tensors from `(batch, num_key_value_heads, seqlen, head_dim)` to `(batch, num_attention_heads, seqlen, head_dim)` by repeating key-value heads as needed.

Sources: [inf_llm/attention/utils.py:4-13]()

## Integration Workflow Summary

The complete integration process follows this sequence:

1. **Model Detection**: Identify the HuggingFace model type and extract attention/model classes
2. **Attention Wrapper Creation**: Create `huggingface_forward` wrapper using specified attention type from `ATTN_FORWRAD`
3. **RoPE Replacement**: Replace original rotary embeddings with `RotaryEmbeddingESM` configured with custom base and distance_scale
4. **Forward Method Patching**: Apply the wrapper to all attention layers using `set_forward`
5. **Model Forward Replacement**: Replace the model's forward method with custom implementation that uses `position_bias`

This seamless integration allows existing pre-trained models to leverage InfLLM's infinite context capabilities without any retraining or architectural modifications.

Sources: [inf_llm/utils/patch.py:33-172](), [inf_llm/attention/rope.py:4-112](), [inf_llm/attention/utils.py:4-13]()

---

# Page: HuggingFace Model Patching

# HuggingFace Model Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/utils/patch.py](inf_llm/utils/patch.py)

</details>



## Purpose and Scope

The HuggingFace Model Patching system enables seamless integration of InfLLM's infinite-length attention mechanisms with existing pre-trained transformer models from HuggingFace Hub. This patching approach allows InfLLM to work with models without requiring retraining or model architecture modifications.

This document covers the model patching mechanism that replaces standard attention forward methods with InfLLM variants. For details about the specific attention mechanisms being patched in, see [Attention Mechanisms](#3). For information about the custom rotary embeddings used during patching, see [Rotary Position Embeddings](#4.2).

## Patching Process Overview

The patching system operates by dynamically replacing key components of HuggingFace transformer models at runtime. The main entry point is the `patch_hf` function which orchestrates the entire patching process.

### High-Level Patching Flow

```mermaid
graph TD
    input["HuggingFace Model"] --> detect["Model Type Detection"]
    detect --> extract["Extract Attention & Model Classes"]
    extract --> rope["Replace Rotary Embeddings"]
    rope --> attention["Patch Attention Forward Methods"]
    attention --> model["Patch Model Forward Method"]
    model --> output["InfLLM-Enhanced Model"]
    
    style input fill:#f9f9f9
    style output fill:#f9f9f9
```

**Sources:** [inf_llm/utils/patch.py:33-172]()

## Supported Model Types

The patching system supports four major transformer model families through explicit type detection and class mapping:

| Model Family | HuggingFace Class | Attention Class | Model Class |
|--------------|-------------------|-----------------|-------------|
| LLaMA | `LlamaForCausalLM` | `LlamaAttention` | `LlamaModel` |
| Mistral | `MistralForCausalLM` | `MistralAttention` | `MistralModel` |
| Qwen2 | `Qwen2ForCausalLM` | `Qwen2Attention` | `Qwen2Model` |
| MiniCPM | `MiniCPMForCausalLM` | Dynamic | Dynamic |

### Model Detection Logic

```mermaid
graph TD
    model["Input Model"] --> llama_check{"isinstance(model, LlamaForCausalLM)?"}
    llama_check -->|Yes| llama["Extract LlamaAttention & LlamaModel"]
    llama_check -->|No| mistral_check{"isinstance(model, MistralForCausalLM)?"}
    mistral_check -->|Yes| mistral["Extract MistralAttention & MistralModel"]
    mistral_check -->|No| qwen_check{"isinstance(model, Qwen2ForCausalLM)?"}
    qwen_check -->|Yes| qwen["Extract Qwen2Attention & Qwen2Model"]
    qwen_check -->|No| minicpm_check{"model.__class__.__name__ == 'MiniCPMForCausalLM'?"}
    minicpm_check -->|Yes| minicpm["Extract Dynamic Classes"]
    minicpm_check -->|No| error["Raise ValueError"]
    
    style error fill:#ffcccc
```

**Sources:** [inf_llm/utils/patch.py:137-150]()

## Core Patching Components

### HuggingFace Forward Wrapper

The `huggingface_forward` function creates a compatibility layer between HuggingFace's attention interface and InfLLM's attention forward functions:

```mermaid
graph LR
    hf_args["HuggingFace Args:<br/>hidden_states<br/>attention_mask<br/>position_ids<br/>past_key_value<br/>output_attentions<br/>use_cache"] --> wrapper["huggingface_forward"]
    wrapper --> infllm_args["InfLLM Args:<br/>query, key<br/>position_ids<br/>use_cache<br/>past_key_value<br/>q_proj, k_proj, v_proj, o_proj<br/>head_dim, num_heads, num_key_value_heads"]
    infllm_args --> forward["ATTN_FORWRAD[attn_type]"]
    forward --> output["(output, None, past_key_value)"]
```

The wrapper performs several key transformations:
- Asserts that `output_attentions` is False (line 15)
- Maps `hidden_states` to both query and key inputs 
- Extracts projection layers and head dimensions from the attention module
- Handles optional past key-value cache returns

**Sources:** [inf_llm/utils/patch.py:4-30]()

### Model Forward Replacement

The patching system also replaces the entire model forward method to integrate with InfLLM's position handling:

```mermaid
graph TD
    input_processing["Input Processing:<br/>input_ids → inputs_embeds"] --> initialization["Cache Initialization:<br/>pkv = tuple() if use_cache"]
    initialization --> layer_loop["Layer-by-Layer Processing"]
    layer_loop --> attention_call["Attention Forward Call<br/>position_ids=self.position_bias"]
    attention_call --> cache_update["Cache Update:<br/>pkv = pkv + (_cache,)"]
    cache_update --> next_layer{"More Layers?"}
    next_layer -->|Yes| layer_loop
    next_layer -->|No| normalization["Final Normalization"]
    normalization --> output["BaseModelOutputWithPast"]
```

Key modifications include:
- Using `self.position_bias` instead of standard position IDs [line 105]()
- Custom cache accumulation logic [lines 113-115]()
- Maintaining compatibility with HuggingFace's output format

**Sources:** [inf_llm/utils/patch.py:48-133]()

## Implementation Details

### Rotary Embedding Replacement

During patching, the system replaces standard rotary embeddings with `RotaryEmbeddingESM`:

```python
# Extract original rotary embedding parameters
hf_rope = model.model.layers[0].self_attn.rotary_emb 
base = base if base is not None else hf_rope.base
distance_scale = distance_scale if distance_scale is not None else 1.0

# Create and assign custom rotary embedding
rope = RotaryEmbeddingESM(hf_rope.dim, base, distance_scale)
model.model.position_bias = rope
```

**Sources:** [inf_llm/utils/patch.py:152-160]()

### Method Replacement Process

The patching applies transformations using PyTorch's `apply` method:

```mermaid
graph TD
    model["Original Model"] --> apply_fn["model.apply(set_forward)"]
    apply_fn --> check["For each module:<br/>isinstance(m, Attention)?"]
    check -->|Yes| replace_attn["m._old_forward = m.forward<br/>m.forward = forward.__get__(m, Attention)"]
    check -->|No| skip["Skip module"]
    replace_attn --> continue["Continue to next module"]
    skip --> continue
    continue --> model_forward["Replace model.forward"]
    model_forward --> patched["Patched Model"]
```

This process:
1. Preserves original forward methods in `_old_forward` attributes
2. Uses `__get__` to properly bind the new forward method to instances
3. Applies the same pattern to both attention modules and the top-level model

**Sources:** [inf_llm/utils/patch.py:162-170]()

### Function Signature and Parameters

The main `patch_hf` function accepts:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | HuggingFace Model | Required | Model to patch |
| `attn_type` | `str` | `"inf_llm"` | Attention mechanism type |
| `attn_kwargs` | `dict` | `{}` | Arguments for attention function |
| `base` | Optional | `None` | RoPE base frequency |
| `distance_scale` | Optional | `None` | RoPE distance scaling |

**Sources:** [inf_llm/utils/patch.py:33-40]()

---

# Page: Rotary Position Embeddings

# Rotary Position Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/rope.py](inf_llm/attention/rope.py)

</details>



This document covers InfLLM's custom implementation of Rotary Position Embeddings (RoPE), which provides position-aware representations optimized for infinite-length context processing. The implementation enhances standard RoPE with caching mechanisms and multi-dimensional support specifically designed for InfLLM's attention mechanisms.

For information about the broader attention computation pipeline, see [Attention Mechanisms](#3). For details on how models are patched to use this RoPE implementation, see [HuggingFace Model Patching](#4.1).

## Overview

InfLLM implements a specialized version of Rotary Position Embeddings through the `RotaryEmbeddingESM` class. This implementation extends the standard RoFormer approach with optimizations for processing extremely long sequences, including intelligent caching of trigonometric tables and support for variable sequence lengths that can exceed millions of tokens.

The following diagram shows how RoPE integrates into InfLLM's attention computation pipeline:

```mermaid
graph TB
    subgraph "Attention Input Processing"
        Q["Query Tensors (q)"]
        K["Key Tensors (k)"]
        SeqLen["Sequence Length"]
    end
    
    subgraph "RotaryEmbeddingESM"
        InvFreq["inv_freq Buffer<br/>(Base Frequencies)"]
        CosCache["_cos_cached<br/>(Cosine Table)"]
        SinCache["_sin_cached<br/>(Sine Table)"]
        UpdateTables["_update_cos_sin_tables()"]
        ApplyEmb["apply_rotary_pos_emb()"]
    end
    
    subgraph "Position Processing"
        RotateHalf["rotate_half()<br/>(Complex Rotation)"]
        CosEmb["Cosine Embedding"]
        SinEmb["Sine Embedding"]
    end
    
    subgraph "Output"
        QOut["Rotated Query"]
        KOut["Rotated Key"]
    end
    
    Q --> UpdateTables
    K --> UpdateTables
    SeqLen --> UpdateTables
    
    InvFreq --> UpdateTables
    UpdateTables --> CosCache
    UpdateTables --> SinCache
    
    Q --> ApplyEmb
    K --> ApplyEmb
    CosCache --> ApplyEmb
    SinCache --> ApplyEmb
    
    ApplyEmb --> RotateHalf
    ApplyEmb --> CosEmb
    ApplyEmb --> SinEmb
    
    RotateHalf --> QOut
    CosEmb --> QOut
    SinEmb --> QOut
    RotateHalf --> KOut
    CosEmb --> KOut
    SinEmb --> KOut
```

Sources: [inf_llm/attention/rope.py:1-113]()

## Core Implementation

The `RotaryEmbeddingESM` class provides the foundation for position-aware embeddings in InfLLM. The implementation focuses on efficiency and scalability for infinite-length contexts.

### Initialization and Configuration

```mermaid
graph LR
    subgraph "Constructor Parameters"
        Dim["dim<br/>(Embedding Dimension)"]
        Base["base<br/>(Frequency Base, default 10000)"]
        DistScale["distance_scale<br/>(Position Scaling, default 1)"]
    end
    
    subgraph "Internal State"
        InvFreq["inv_freq Buffer<br/>(1/base^(i/dim))"]
        SeqCache["_seq_len_cached<br/>(Cached Length)"]
        CosCache["_cos_cached<br/>(Cosine Table)"]
        SinCache["_sin_cached<br/>(Sine Table)"]
    end
    
    Dim --> InvFreq
    Base --> InvFreq
    DistScale --> InvFreq
    
    InvFreq --> SeqCache
    SeqCache --> CosCache
    SeqCache --> SinCache
```

The class initializes with configurable parameters that control the frequency spectrum and position scaling behavior. The `inv_freq` buffer contains the inverse frequencies computed as `1.0 / (base ** (torch.arange(0, dim, 2) / dim))`, which are registered as non-trainable parameters.

Sources: [inf_llm/attention/rope.py:11-29]()

### Caching Mechanism

A key optimization in InfLLM's RoPE implementation is the intelligent caching of trigonometric tables. The system maintains cached cosine and sine tables that expand dynamically as longer sequences are encountered:

| Method | Purpose | Trigger Condition |
|--------|---------|-------------------|
| `_update_cos_sin_tables` | Updates cache based on input tensor dimensions | `seq_len > _seq_len_cached` |
| `_update_cos_sin_tables_len` | Updates cache for specific sequence length | Manual length specification |
| `_seq_len_cached` | Tracks maximum cached length | Updated on cache expansion |

The caching mechanism supports tensors with 2, 3, or 4 dimensions, automatically adjusting the cache shape to match the input tensor dimensionality.

Sources: [inf_llm/attention/rope.py:49-87]()

### Rotary Embedding Application

The core rotation operation applies position embeddings through complex number rotation in the embedding space:

```mermaid
graph TB
    subgraph "Input Processing"
        Input["Input Tensor x"]
        Length["Sequence Length"]
        Right["Right Boundary"]
        Cos["Cosine Values"]
        Sin["Sine Values"]
    end
    
    subgraph "Rotation Computation"
        RotateHalf["rotate_half(x)<br/>Swap and negate half dimensions"]
        CosMultiply["x * cos"]
        SinMultiply["rotate_half(x) * sin"]
        Combine["cos_part + sin_part"]
    end
    
    subgraph "Output"
        Result["Rotated Tensor"]
    end
    
    Input --> RotateHalf
    Input --> CosMultiply
    RotateHalf --> SinMultiply
    
    Cos --> CosMultiply
    Sin --> SinMultiply
    
    CosMultiply --> Combine
    SinMultiply --> Combine
    Combine --> Result
```

The `apply_rotary_pos_emb` method handles variable sequence lengths by slicing the cached trigonometric tables to match the required range `[right-length:right]`. This enables efficient processing of different sequence segments within the infinite context framework.

Sources: [inf_llm/attention/rope.py:35-47]()

## Integration with Infinite Context

InfLLM's RoPE implementation includes several features specifically designed for infinite-length context processing:

### Multi-Dimensional Support

The implementation automatically adapts to different tensor dimensionalities (2D, 3D, 4D) which correspond to different attention computation patterns in InfLLM:

- **2D tensors**: Basic sequence-to-sequence operations
- **3D tensors**: Batch processing with sequence dimension
- **4D tensors**: Multi-head attention with batch and head dimensions

### Position-Specific Embedding

The `apply_rotary_pos_emb_one_angle` method enables applying embeddings for specific positions, which is crucial for InfLLM's context management where different memory units may require position embeddings at arbitrary indices.

### Distance Scaling

The `distance_scale` parameter allows fine-tuning position sensitivity, which can be adjusted based on the specific requirements of infinite context scenarios where relative position importance may vary across different context ranges.

Sources: [inf_llm/attention/rope.py:89-104]()

## Forward Pass Integration

The `forward` method provides the main interface for integrating RoPE with attention mechanisms:

```mermaid
graph LR
    subgraph "Input"
        QueryTensor["q: Query Tensor"]
        KeyTensor["k: Key Tensor"]
        SeqDim["seq_dim: Sequence Dimension"]
    end
    
    subgraph "Processing"
        UpdateCache["Update cos/sin tables<br/>based on key tensor size"]
        ApplyQ["Apply RoPE to queries<br/>using full sequence length"]
        ApplyK["Apply RoPE to keys<br/>using full sequence length"]
    end
    
    subgraph "Output"
        RotatedQ["Rotated Query Tensor"]
        RotatedK["Rotated Key Tensor"]
    end
    
    QueryTensor --> UpdateCache
    KeyTensor --> UpdateCache
    SeqDim --> UpdateCache
    
    UpdateCache --> ApplyQ
    UpdateCache --> ApplyK
    
    QueryTensor --> ApplyQ
    KeyTensor --> ApplyK
    
    ApplyQ --> RotatedQ
    ApplyK --> RotatedK
```

The forward pass ensures that both query and key tensors receive consistent position embeddings based on their sequence positions, maintaining the relative position relationships that are crucial for attention computation in infinite context scenarios.

Sources: [inf_llm/attention/rope.py:107-112]()

---

# Page: Attention Utilities

# Attention Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/utils.py](inf_llm/attention/utils.py)

</details>



This page documents the utility functions that support attention computations within the InfLLM system. These utilities provide essential helper functionality for tensor manipulation and optimization in attention mechanisms.

The primary utility covered here is key-value head repetition for grouped query attention (GQA). For the main attention computation implementations, see [Dot Product Attention Implementations](#3.3). For higher-level attention mechanisms that use these utilities, see [Infinite LM Attention](#3.1) and [Stream LM Attention](#3.2).

## Key-Value Head Repetition

The core utility function in InfLLM's attention system is `repeat_kv`, which handles the expansion of key-value heads to match the number of query heads in grouped query attention patterns. This is essential for models that use fewer key-value heads than query heads for memory efficiency.

### Function Implementation

The `repeat_kv` function transforms tensor dimensions from `(batch, num_key_value_heads, seqlen, head_dim)` to `(batch, num_attention_heads, seqlen, head_dim)` by repeating each key-value head across multiple query heads.

**Key-Value Head Repetition Flow**
```mermaid
graph LR
    INPUT["Input Tensor<br/>(batch, num_kv_heads, seqlen, head_dim)"]
    CHECK["Check n_rep == 1"]
    EXPAND["Expand Dimensions<br/>Add repetition axis"]
    RESHAPE["Reshape to Target<br/>(batch, num_attn_heads, seqlen, head_dim)"]
    OUTPUT["Output Tensor<br/>Ready for Attention"]
    
    INPUT --> CHECK
    CHECK -->|"n_rep > 1"| EXPAND
    CHECK -->|"n_rep == 1"| OUTPUT
    EXPAND --> RESHAPE
    RESHAPE --> OUTPUT
```

The implementation uses tensor expansion and reshaping operations to efficiently replicate key-value heads without copying data when possible.

Sources: [inf_llm/attention/utils.py:4-13]()

### Tensor Transformation Details

The function operates through the following transformation steps:

1. **Input Validation**: Checks if repetition is needed (`n_rep > 1`)
2. **Dimension Expansion**: Adds a new axis using `None` indexing
3. **Tensor Expansion**: Uses `expand()` to repeat along the new dimension
4. **Reshaping**: Flattens the repeated dimension back into the head dimension

**Tensor Shape Transformation**
```mermaid
graph TD
    ORIGINAL["Original Shape<br/>[batch, num_kv_heads, seqlen, head_dim]"]
    EXPANDED["Expanded Shape<br/>[batch, num_kv_heads, n_rep, seqlen, head_dim]"]
    FINAL["Final Shape<br/>[batch, num_kv_heads * n_rep, seqlen, head_dim]"]
    
    ORIGINAL --> EXPANDED
    EXPANDED --> FINAL
    
    ORIGINAL -.->|"n_rep == 1"| FINAL
```

This approach is memory-efficient because `expand()` creates a view of the original tensor rather than copying data, and only the final `reshape()` operation may require memory reallocation.

Sources: [inf_llm/attention/utils.py:9-13]()

## Integration with Attention System

The `repeat_kv` utility integrates with InfLLM's broader attention architecture to support models with grouped query attention patterns. This is particularly important for efficient inference in memory-constrained environments.

**Attention System Integration**
```mermaid
graph TB
    subgraph "Model Types"
        GQA["Grouped Query Attention<br/>Models (e.g., Mistral)"]
        MQA["Multi-Query Attention<br/>Models"]
        MHA["Multi-Head Attention<br/>Models"]
    end
    
    subgraph "Attention Processing"
        KV_INPUT["Key/Value Tensors<br/>num_kv_heads"]
        REPEAT_KV["repeat_kv Function<br/>inf_llm/attention/utils.py"]
        KV_OUTPUT["Expanded Tensors<br/>num_attention_heads"]
    end
    
    subgraph "Attention Mechanisms"
        INFINITE_LM["infinite_lm<br/>Multi-stage Attention"]
        STREAM_LM["stream_llm<br/>Streaming Attention"]
        DOT_PRODUCT["Dot Product Attention<br/>Core Computation"]
    end
    
    GQA --> KV_INPUT
    MQA --> KV_INPUT
    MHA --> KV_INPUT
    
    KV_INPUT --> REPEAT_KV
    REPEAT_KV --> KV_OUTPUT
    
    KV_OUTPUT --> INFINITE_LM
    KV_OUTPUT --> STREAM_LM
    KV_OUTPUT --> DOT_PRODUCT
```

The utility ensures that all attention mechanisms in InfLLM can work with models that have different numbers of key-value heads versus query heads, maintaining compatibility across different model architectures.

Sources: [inf_llm/attention/utils.py:1-14]()

## Performance Characteristics

The `repeat_kv` function is designed for efficiency in both memory usage and computational performance:

| Aspect | Implementation Detail |
|--------|----------------------|
| **Memory Efficiency** | Uses tensor views via `expand()` when possible |
| **Computational Cost** | O(1) for expansion, O(n) only for final reshape |
| **GPU Compatibility** | Works with CUDA tensors without device transfers |
| **Batching Support** | Handles arbitrary batch dimensions |

The function includes an early return optimization when `n_rep == 1`, avoiding unnecessary tensor operations for models where key-value and query heads are already aligned.

Sources: [inf_llm/attention/utils.py:10-11]()

## Code Entity Mapping

**Utility Function Code Structure**
```mermaid
graph LR
    subgraph "inf_llm.attention.utils"
        REPEAT_KV["repeat_kv()<br/>Line 4-13"]
    end
    
    subgraph "Input Parameters"
        HIDDEN_STATES["hidden_states: torch.Tensor<br/>Shape: (batch, num_kv_heads, seqlen, head_dim)"]
        N_REP["n_rep: int<br/>Repetition factor"]
    end
    
    subgraph "Tensor Operations"
        EXPAND_OP["tensor.expand()<br/>Line 12"]
        RESHAPE_OP["tensor.reshape()<br/>Line 13"]
        INDEXING_OP["tensor[:, :, None, :, :]<br/>Line 12"]
    end
    
    HIDDEN_STATES --> REPEAT_KV
    N_REP --> REPEAT_KV
    
    REPEAT_KV --> INDEXING_OP
    INDEXING_OP --> EXPAND_OP
    EXPAND_OP --> RESHAPE_OP
```

This utility function serves as a foundational component that enables InfLLM's attention mechanisms to work seamlessly with models using grouped query attention architectures.

Sources: [inf_llm/attention/utils.py:4-13]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/chat.py](inf_llm/chat.py)

</details>



## Purpose and Scope

This document covers the interactive user interfaces provided by InfLLM for end-users to interact with infinite-context language models. The primary interface is a command-line chat system that enables real-time conversations with InfLLM-enhanced models. This page focuses on the user-facing components and their integration with the core InfLLM system.

For detailed information about the underlying attention mechanisms, see [Attention Mechanisms](#3). For model integration and patching details, see [Model Integration](#4).

## Interface Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Entry Point<br/>main()"]
        ARGS["Argument Parser<br/>argparse"]
        STYLES["Chat Styles<br/>SimpleChatIO, RichChatIO, ProgrammaticChatIO"]
    end
    
    subgraph "Chat System Core"
        LOOP["chat_loop()<br/>Main Interactive Loop"]
        STREAM["generate_stream()<br/>Token Generation"]
        CONV["Conversation Management<br/>get_conv_template()"]
    end
    
    subgraph "InfLLM Integration"
        PATCH["patch_hf()<br/>Model Enhancement"]
        CONFIG["inf_llm_config<br/>OmegaConf Configuration"]
        CONTEXT["Infinite Context<br/>context_len = 2147483647"]
    end
    
    subgraph "Model Backend"
        LOAD["load_model()<br/>HuggingFace Model Loading"]
        TOKENIZER["Tokenizer<br/>Text Processing"]
        CACHE["past_key_values<br/>KV Cache Management"]
    end
    
    CLI --> ARGS
    ARGS --> LOOP
    ARGS --> STYLES
    LOOP --> STREAM
    LOOP --> CONV
    LOOP --> PATCH
    CONFIG --> PATCH
    PATCH --> LOAD
    STREAM --> TOKENIZER
    STREAM --> CACHE
    
    style LOOP fill:#ffcccc,stroke:#333,stroke-width:2px
    style PATCH fill:#ccffcc,stroke:#333,stroke-width:2px
    style STREAM fill:#ccccff,stroke:#333,stroke-width:2px
```

Sources: [inf_llm/chat.py:1-727]()

## Chat Interface System

The chat interface is implemented as an enhanced version of FastChat's CLI system, modified to support InfLLM's infinite context capabilities. The main entry point is the `chat_loop` function which orchestrates user interaction, model inference, and conversation management.

### Stream Generation Process

```mermaid
graph LR
    subgraph "Input Processing"
        USER["User Input<br/>inp"]
        CONV["conv.append_message()"]
        PROMPT["conv.get_prompt()"]
    end
    
    subgraph "Generation Parameters"
        PARAMS["gen_params<br/>{temperature, max_new_tokens, etc}"]
        CONTEXT["context_len<br/>2147483647 for InfLLM"]
        TOKENIZE["tokenizer(prompt).input_ids"]
    end
    
    subgraph "Streaming Generation"
        PREFILL["Prefill Phase<br/>model(input_ids, use_cache=True)"]
        DECODE["Decode Loop<br/>i in range(max_new_tokens)"]
        LOGITS["logits_processor<br/>Temperature, Top-p, Top-k"]
        SAMPLE["Token Sampling<br/>torch.multinomial()"]
    end
    
    subgraph "Output Management"
        YIELD["Stream Yield<br/>yield {text, logprobs, usage}"]
        STOP["Stop Conditions<br/>stop_str, stop_token_ids"]
        CACHE_UPD["Cache Update<br/>model._fschat_pkv = past_key_values"]
    end
    
    USER --> CONV
    CONV --> PROMPT
    PROMPT --> PARAMS
    PARAMS --> TOKENIZE
    TOKENIZE --> PREFILL
    PREFILL --> DECODE
    DECODE --> LOGITS
    LOGITS --> SAMPLE
    SAMPLE --> YIELD
    YIELD --> STOP
    STOP --> CACHE_UPD
    
    style PREFILL fill:#ffcccc,stroke:#333,stroke-width:2px
    style DECODE fill:#ccffcc,stroke:#333,stroke-width:2px
    style CACHE_UPD fill:#ccccff,stroke:#333,stroke-width:2px
```

Sources: [inf_llm/chat.py:47-301]()

### Interactive Command System

The chat interface supports a comprehensive set of interactive commands for conversation management:

| Command | Function | Implementation |
|---------|----------|----------------|
| `!!exit` | Exit the chat session | [inf_llm/chat.py:398-400]() |
| `!!reset` | Reset conversation and clear cache | [inf_llm/chat.py:401-405]() |
| `!!remove` | Remove last message pair | [inf_llm/chat.py:406-419]() |
| `!!regen` | Regenerate last assistant response | [inf_llm/chat.py:420-438]() |
| `!!save <filename>` | Save conversation to JSON file | [inf_llm/chat.py:439-455]() |
| `!!load <filename>` | Load conversation from JSON file | [inf_llm/chat.py:456-484]() |

The command processing logic is integrated into the main chat loop, with each command triggering specific conversation state changes and potential cache clearing operations.

Sources: [inf_llm/chat.py:389-484]()

### InfLLM Integration Points

The chat interface integrates with InfLLM through several key mechanisms:

```mermaid
graph TD
    subgraph "Configuration Loading"
        YAML["YAML Config File<br/>args.inf_llm_config_path"]
        OMEGA["OmegaConf.load()<br/>Configuration Parser"]
        MODEL_CONFIG["inf_llm_config['model']<br/>Model Parameters"]
    end
    
    subgraph "Model Patching"
        LOAD_MODEL["load_model()<br/>Standard HuggingFace Loading"]
        PATCH_CALL["patch_hf(model, inf_llm_config.type, **inf_llm_config)"]
        ENHANCED["Enhanced Model<br/>with InfLLM Attention"]
    end
    
    subgraph "Context Management"
        DETECT["if inf_llm_config is not None"]
        SET_CONTEXT["context_len = 2147483647<br/>Infinite Context Length"]
        CONV_TEMPLATE["args.conv_template = 'llama-3-inst'<br/>for llama-3-inst conv_type"]
    end
    
    YAML --> OMEGA
    OMEGA --> MODEL_CONFIG
    MODEL_CONFIG --> PATCH_CALL
    LOAD_MODEL --> PATCH_CALL
    PATCH_CALL --> ENHANCED
    MODEL_CONFIG --> DETECT
    DETECT --> SET_CONTEXT
    OMEGA --> CONV_TEMPLATE
    
    style PATCH_CALL fill:#ffcccc,stroke:#333,stroke-width:2px
    style SET_CONTEXT fill:#ccffcc,stroke:#333,stroke-width:2px
```

Sources: [inf_llm/chat.py:346-347](), [inf_llm/chat.py:562-571](), [inf_llm/chat.py:362-364]()

## Chat Interface Styles

The system supports three different chat interface styles, each optimized for different use cases:

| Style | Class | Use Case | Features |
|-------|-------|----------|----------|
| `simple` | `SimpleChatIO` | Basic terminal interaction | Plain text input/output |
| `rich` | `RichChatIO` | Enhanced terminal experience | Rich formatting, mouse support |
| `programmatic` | `ProgrammaticChatIO` | API/scripted usage | Programmatic access to chat |

The style selection is handled through command-line arguments and instantiated in the main function:

Sources: [inf_llm/chat.py:582-589]()

## Conversation Template System

InfLLM extends FastChat's conversation system with support for LLaMA-3 instruction format through a custom `Llama3Conv` class:

```mermaid
graph LR
    subgraph "Base Conversation"
        CONV_BASE["Conversation<br/>Base Class"]
        ROLES["roles: (user, assistant)"]
        MESSAGES["messages: [[role, content], ...]"]
    end
    
    subgraph "LLaMA-3 Extension"
        LLAMA3["Llama3Conv<br/>Custom Implementation"]
        ROLE_FORMAT["role_format: '<|start_header_id|>{role}<|end_header_id|>'"]
        SYSTEM_TEMPLATE["system_template: '<|begin_of_text|>...'"]
        STOP_TOKENS["stop_token_ids: [128009, 128001]"]
    end
    
    subgraph "Template Registration"
        REGISTER["register_conv_template()"]
        TEMPLATE_NAME["'llama-3-inst'"]
        GET_TEMPLATE["get_conv_template()"]
    end
    
    CONV_BASE --> LLAMA3
    LLAMA3 --> ROLE_FORMAT
    LLAMA3 --> SYSTEM_TEMPLATE
    LLAMA3 --> STOP_TOKENS
    LLAMA3 --> REGISTER
    REGISTER --> TEMPLATE_NAME
    TEMPLATE_NAME --> GET_TEMPLATE
    
    style LLAMA3 fill:#ffcccc,stroke:#333,stroke-width:2px
    style REGISTER fill:#ccffcc,stroke:#333,stroke-width:2px
```

Sources: [inf_llm/chat.py:631-672]()

## Usage Configuration

The chat interface is configured through command-line arguments that control both the underlying model and the InfLLM enhancements:

### Key Arguments

| Argument | Type | Purpose | Default |
|----------|------|---------|---------|
| `--inf-llm-config-path` | str | Path to InfLLM YAML configuration | None |
| `--conv-template` | str | Conversation prompt template | None |
| `--temperature` | float | Sampling temperature | 0.7 |
| `--max-new-tokens` | int | Maximum tokens to generate | 512 |
| `--clear-kv-cache` | bool | Clear KV cache between turns | False |
| `--no-history` | bool | Disable conversation history | False |
| `--style` | str | Chat interface style | "simple" |

The argument parsing and configuration loading logic ensures that InfLLM-specific settings are properly integrated with the base FastChat functionality.

Sources: [inf_llm/chat.py:675-726]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/chat.py](inf_llm/chat.py)

</details>



## Purpose and Scope

The Chat Interface provides an interactive command-line interface for conversing with InfLLM-enhanced language models. This interface enables users to have multi-turn conversations with models that support infinite-length context through InfLLM's patching system. The interface supports conversation management, history persistence, and various interaction modes.

For information about the underlying attention mechanisms that enable infinite context, see [Attention Mechanisms](#3). For details about model patching and integration, see [HuggingFace Model Patching](#4.1).

## System Architecture Overview

The chat interface is built on top of FastChat's inference system with modifications to support InfLLM's infinite context capabilities.

### Chat System Data Flow

```mermaid
graph TD
    USER["User Input"] --> PARSE["Command Parser"]
    PARSE --> CMD_CHECK{"Special Command?"}
    
    CMD_CHECK -->|Yes| SPECIAL["Special Command Handler<br/>!!exit, !!reset, !!save, etc."]
    CMD_CHECK -->|No| CONV["Conversation Manager<br/>conv.append_message()"]
    
    CONV --> PROMPT["Prompt Generation<br/>conv.get_prompt()"]
    PROMPT --> GEN_PARAMS["Generation Parameters<br/>temperature, max_tokens, etc."]
    
    GEN_PARAMS --> GENERATE["generate_stream()<br/>Token Generation"]
    GENERATE --> MODEL["Patched Model<br/>with InfLLM attention"]
    
    MODEL --> STREAM["Streaming Output<br/>chatio.stream_output()"]
    STREAM --> UPDATE["Update Conversation<br/>conv.update_last_message()"]
    
    SPECIAL --> USER
    UPDATE --> USER
    
    subgraph "Model Integration"
        PATCH["patch_hf()<br/>Apply InfLLM patches"]
        CONFIG["inf_llm_config<br/>Configuration"]
        PATCH --> MODEL
        CONFIG --> PATCH
    end
```

Sources: [inf_llm/chat.py:303-544]()

### Core Components Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        MAIN["main()<br/>Argument parsing & setup"]
        ARGS["Command Line Arguments<br/>model_path, device, etc."]
    end
    
    subgraph "Chat Loop System"
        CHAT_LOOP["chat_loop()<br/>Main interaction loop"]
        LOAD_MODEL["load_model()<br/>FastChat model loading"]
        PATCH_MODEL["patch_hf()<br/>Apply InfLLM patches"]
    end
    
    subgraph "Generation System"
        GEN_STREAM["generate_stream()<br/>Token generation with streaming"]
        TOKENIZER["Tokenizer<br/>Input/output processing"]
        LOGITS_PROC["logits_processor<br/>Temperature, top_p, top_k"]
    end
    
    subgraph "I/O System"
        CHATIO["ChatIO Interface<br/>SimpleChatIO, RichChatIO, ProgrammaticChatIO"]
        CONV_TEMPLATE["Conversation Template<br/>Model-specific formatting"]
    end
    
    MAIN --> ARGS
    ARGS --> CHAT_LOOP
    CHAT_LOOP --> LOAD_MODEL
    CHAT_LOOP --> PATCH_MODEL
    CHAT_LOOP --> GEN_STREAM
    
    GEN_STREAM --> TOKENIZER
    GEN_STREAM --> LOGITS_PROC
    CHAT_LOOP --> CHATIO
    CHAT_LOOP --> CONV_TEMPLATE
```

Sources: [inf_llm/chat.py:545-626](), [inf_llm/chat.py:303-329]()

## Core Generation Function

The `generate_stream()` function handles token generation with streaming output and key-value cache management for infinite context scenarios.

### Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Streaming Generation | Outputs tokens as they are generated | `yield` statements at [inf_llm/chat.py:259-268]() |
| KV Cache Management | Maintains conversation history efficiently | Cache handling at [inf_llm/chat.py:92-113]() |
| Context Length Handling | Supports infinite context via InfLLM | Context length override at [inf_llm/chat.py:362-364]() |
| Stop Sequence Detection | Handles conversation termination | Stop logic at [inf_llm/chat.py:234-256]() |

### Generation Pipeline

```mermaid
graph LR
    INPUT["Prompt Text"] --> TOKENIZE["tokenizer(prompt)<br/>Convert to input_ids"]
    TOKENIZE --> CONTEXT_CHECK{"Context Length<br/>Limit Check"}
    
    CONTEXT_CHECK --> TRUNCATE["Truncate if needed<br/>input_ids[-max_src_len:]"]
    TRUNCATE --> PREFILL["Prefill Phase<br/>model(input_ids, use_cache=True)"]
    
    PREFILL --> DECODE_LOOP["Decoding Loop<br/>Generate tokens one by one"]
    DECODE_LOOP --> LOGITS["Apply logits_processor<br/>temperature, top_p, top_k"]
    
    LOGITS --> SAMPLE["Sample Next Token<br/>greedy or multinomial"]
    SAMPLE --> STOP_CHECK{"Stop Token<br/>or Sequence?"}
    
    STOP_CHECK -->|No| STREAM_OUT["Stream Output<br/>Every stream_interval tokens"]
    STOP_CHECK -->|Yes| FINAL_OUT["Final Output<br/>With finish_reason"]
    
    STREAM_OUT --> DECODE_LOOP
    FINAL_OUT --> CLEANUP["Cleanup<br/>Cache management & GC"]
```

Sources: [inf_llm/chat.py:47-301]()

## Chat Loop and Interaction Management

The `chat_loop()` function manages the interactive conversation session, handling user input, special commands, and conversation state.

### Special Commands

| Command | Function | Description |
|---------|----------|-------------|
| `!!exit` | Exit chat | Terminates the chat session |
| `!!reset` | Reset conversation | Clears conversation history and starts fresh |
| `!!remove` | Remove last message | Removes last user/assistant message pair |
| `!!regen` | Regenerate response | Regenerates the last assistant response |
| `!!save <filename>` | Save conversation | Saves conversation to JSON file |
| `!!load <filename>` | Load conversation | Loads conversation from JSON file |

### Conversation State Management

```mermaid
stateDiagram-v2
    [*] --> NewConversation
    
    NewConversation --> WaitingForInput : "Start chat loop"
    
    WaitingForInput --> ProcessSpecialCommand : "!!command detected"
    WaitingForInput --> ProcessUserInput : "Regular input"
    
    ProcessSpecialCommand --> Exit : "!!exit"
    ProcessSpecialCommand --> NewConversation : "!!reset"
    ProcessSpecialCommand --> RemoveMessage : "!!remove"
    ProcessSpecialCommand --> RegenerateResponse : "!!regen"
    ProcessSpecialCommand --> SaveConversation : "!!save"
    ProcessSpecialCommand --> LoadConversation : "!!load"
    
    ProcessUserInput --> GenerateResponse : "Add to conversation"
    GenerateResponse --> StreamOutput : "Call generate_stream()"
    StreamOutput --> UpdateConversation : "Update conv.messages"
    
    RemoveMessage --> WaitingForInput
    RegenerateResponse --> GenerateResponse
    SaveConversation --> WaitingForInput
    LoadConversation --> WaitingForInput
    UpdateConversation --> WaitingForInput
    
    Exit --> [*]
```

Sources: [inf_llm/chat.py:383-543]()

## InfLLM Integration

The chat interface seamlessly integrates with InfLLM through configuration-based model patching.

### Configuration Loading

The system loads InfLLM configuration from YAML files using OmegaConf:

```mermaid
graph TB
    CONFIG_PATH["--inf-llm-config-path<br/>Command line argument"] --> LOAD_CONFIG["OmegaConf.load()<br/>Load YAML configuration"]
    
    LOAD_CONFIG --> CHECK_CONV["Check conv_type<br/>Set conversation template"]
    CHECK_CONV --> EXTRACT_MODEL["Extract model config<br/>inf_llm_config['model']"]
    
    EXTRACT_MODEL --> PATCH_CALL["patch_hf(model, config.type, **config)<br/>Apply InfLLM patches"]
    PATCH_CALL --> CONTEXT_OVERRIDE["Set context_len = 2147483647<br/>Enable infinite context"]
    
    CONTEXT_OVERRIDE --> PATCHED_MODEL["Patched Model<br/>Ready for infinite context"]
```

Sources: [inf_llm/chat.py:562-570](), [inf_llm/chat.py:346-347](), [inf_llm/chat.py:362-364]()

### Model Patching Process

| Step | Function | Purpose |
|------|----------|---------|
| 1. Load Base Model | `load_model()` | Load HuggingFace model using FastChat |
| 2. Apply InfLLM Patch | `patch_hf()` | Replace attention mechanisms with InfLLM variants |
| 3. Override Context Length | Set to max int | Enable infinite context processing |
| 4. Configure Templates | Auto-detect from config | Set appropriate conversation format |

## Display Styles and I/O

The interface supports three different display modes for various use cases:

### I/O Styles

```mermaid
graph TB
    STYLE_ARG["--style argument"] --> STYLE_CHECK{"Style Type"}
    
    STYLE_CHECK -->|"simple"| SIMPLE["SimpleChatIO<br/>Basic text interface"]
    STYLE_CHECK -->|"rich"| RICH["RichChatIO<br/>Enhanced formatting & mouse support"]
    STYLE_CHECK -->|"programmatic"| PROG["ProgrammaticChatIO<br/>API-style interface"]
    
    SIMPLE --> FEATURES1["• Multiline input support<br/>• Basic text output<br/>• Minimal formatting"]
    RICH --> FEATURES2["• Rich text formatting<br/>• Mouse cursor support<br/>• Enhanced visual elements"]
    PROG --> FEATURES3["• Structured output<br/>• Machine-readable format<br/>• API integration"]
```

Sources: [inf_llm/chat.py:582-589]()

## Conversation Templates

The system includes support for custom conversation templates, including a specialized LLaMA-3 template:

### LLaMA-3 Conversation Template

```mermaid
graph LR
    LLAMA3_CONV["Llama3Conv Class<br/>Custom conversation format"] --> SYSTEM_TEMPLATE["System Template<br/><|begin_of_text|><|start_header_id|>system<|end_header_id|>"]
    
    SYSTEM_TEMPLATE --> ROLE_FORMAT["Role Format<br/><|start_header_id|>{role}<|end_header_id|>"]
    ROLE_FORMAT --> SEPARATOR["Separator<br/><|eot_id|>"]
    
    SEPARATOR --> STOP_TOKENS["Stop Tokens<br/>[128009, 128001]"]
    STOP_TOKENS --> REGISTER["register_conv_template()<br/>Register with FastChat"]
```

Sources: [inf_llm/chat.py:631-672]()

## Usage and Command Line Interface

### Key Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--inf-llm-config-path` | str | None | Path to InfLLM configuration file |
| `--style` | str | "simple" | Display style (simple/rich/programmatic) |
| `--temperature` | float | 0.7 | Sampling temperature |
| `--max-new-tokens` | int | 512 | Maximum tokens to generate |
| `--no-history` | flag | False | Disable conversation history |
| `--clear-kv-cache` | flag | False | Clear key-value cache between turns |
| `--debug` | flag | False | Enable debug output |

Sources: [inf_llm/chat.py:674-726]()

---

# Page: Benchmarking and Evaluation

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/eval.py](benchmark/eval.py)
- [benchmark/infinitebench_eval.py](benchmark/infinitebench_eval.py)
- [benchmark/merge.py](benchmark/merge.py)
- [benchmark/pred.py](benchmark/pred.py)
- [scripts/multiprocessing-benchmark.sh](scripts/multiprocessing-benchmark.sh)

</details>



This document covers InfLLM's comprehensive evaluation system for testing model performance on long-context tasks. The benchmarking pipeline supports both LongBench and InfiniteBench datasets, provides distributed evaluation capabilities, and implements specialized scoring metrics for infinite-context scenarios.

For information about the core prediction interface and model integration, see [Model Integration](#4). For details about chat-based evaluation, see [Chat Interface](#5.1).

## Overview

The benchmarking system consists of three main components: a prediction pipeline that generates model outputs, a distributed evaluation system for multi-GPU processing, and comprehensive scoring functions for both standard and infinite-context tasks.

**Prediction Pipeline Architecture**

```mermaid
graph TB
    subgraph "pred.py"
        parse_args["parse_args()"]
        get_model_and_tokenizer["get_model_and_tokenizer()"]
        load_infinite_bench["load_infinite_bench()"]
        get_pred["get_pred()"]
        post_process["post_process()"]
        build_chat["build_chat()"]
    end
    
    subgraph "Configuration"
        config_path["config_path"]
        dataset2prompt["dataset2prompt.json"]
        dataset2maxlen["dataset2maxlen.json"]
    end
    
    subgraph "Data Loading"
        longbench_data["LongBench datasets"]
        infinitebench_data["InfiniteBench datasets"]
        load_from_disk["load_from_disk()"]
    end
    
    subgraph "Model Integration"
        patch_hf["patch_hf()"]
        patch_model_center["patch_model_center()"]
        GreedySearch["GreedySearch"]
    end
    
    config_path --> parse_args
    parse_args --> get_model_and_tokenizer
    get_model_and_tokenizer --> patch_hf
    get_model_and_tokenizer --> patch_model_center
    
    dataset2prompt --> get_pred
    dataset2maxlen --> get_pred
    
    longbench_data --> load_from_disk
    infinitebench_data --> load_infinite_bench
    load_from_disk --> get_pred
    load_infinite_bench --> get_pred
    
    patch_hf --> GreedySearch
    patch_model_center --> GreedySearch
    GreedySearch --> get_pred
    
    get_pred --> build_chat
    build_chat --> post_process
```

Sources: [benchmark/pred.py:1-341]()

**Distributed Evaluation Workflow**

```mermaid
graph LR
    subgraph "multiprocessing-benchmark.sh"
        world_size["world_size"]
        rank_loop["for rank in 0..world_size"]
        cuda_devices["CUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "Parallel Workers"
        worker0["Worker 0<br/>pred.py --rank 0"]
        worker1["Worker 1<br/>pred.py --rank 1"]
        workerN["Worker N<br/>pred.py --rank N"]
    end
    
    subgraph "Result Processing"
        partial_results["dataset.jsonl_0<br/>dataset.jsonl_1<br/>dataset.jsonl_N"]
        merge_py["merge.py"]
        eval_py["eval.py"]
        final_result["result.json"]
    end
    
    world_size --> rank_loop
    rank_loop --> cuda_devices
    cuda_devices --> worker0
    cuda_devices --> worker1
    cuda_devices --> workerN
    
    worker0 --> partial_results
    worker1 --> partial_results
    workerN --> partial_results
    
    partial_results --> merge_py
    merge_py --> eval_py
    eval_py --> final_result
```

Sources: [scripts/multiprocessing-benchmark.sh:55-73](), [benchmark/merge.py:16-41]()

## Prediction Pipeline

The core prediction pipeline is implemented in `pred.py` and handles model loading, data processing, and output generation for both LongBench and InfiniteBench datasets.

### Configuration Management

The system uses YAML configuration files and JSON mappings to define model parameters and dataset-specific settings:

| Configuration File | Purpose |
|-------------------|---------|
| `config_path` | Model configuration (YAML) |
| `dataset2prompt.json` | Prompt templates for each dataset |
| `dataset2maxlen.json` | Maximum generation length per dataset |

The `parse_args()` function [benchmark/pred.py:12-40]() merges command-line arguments with configuration files using OmegaConf, supporting both standard arguments and CLI overrides.

### Model Loading and Patching

The `get_model_and_tokenizer()` function [benchmark/pred.py:43-57]() supports two model loading paths:

- **HuggingFace Models**: Uses `AutoModelForCausalLM` and applies `patch_hf()` for InfLLM integration
- **ModelCenter Models**: Uses BMTrain for distributed loading and applies `patch_model_center()`

Both paths integrate with InfLLM's attention mechanisms through the patching system documented in [HuggingFace Model Patching](#4.1).

### Dataset Loading

The system handles two benchmark suites with different loading mechanisms:

**LongBench Datasets**: Loaded using `load_from_disk()` from the HuggingFace datasets library [benchmark/pred.py:314-316]()

**InfiniteBench Datasets**: Loaded through `load_infinite_bench()` [benchmark/pred.py:81-185]() which processes JSONL files and creates task-specific data structures:

```mermaid
graph TB
    subgraph "InfiniteBench Tasks"
        code_tasks["Code Tasks<br/>code_run, code_debug"]
        longbook_tasks["LongBook Tasks<br/>longbook_qa_eng, longbook_choice_eng"]
        math_tasks["Math Tasks<br/>math_find, math_calc"]
        retrieval_tasks["Retrieval Tasks<br/>kv_retrieval, passkey"]
        dialogue_tasks["Dialogue Tasks<br/>longdialogue_qa_eng"]
    end
    
    subgraph "Data Processing"
        jsonl_files["*.jsonl files"]
        get_answer["get_answer()"]
        task_instances["Task instances with context"]
    end
    
    jsonl_files --> code_tasks
    jsonl_files --> longbook_tasks
    jsonl_files --> math_tasks
    jsonl_files --> retrieval_tasks
    jsonl_files --> dialogue_tasks
    
    code_tasks --> get_answer
    longbook_tasks --> get_answer
    math_tasks --> get_answer
    retrieval_tasks --> get_answer
    dialogue_tasks --> get_answer
    
    get_answer --> task_instances
```

Sources: [benchmark/pred.py:81-185]()

### Text Generation

The `get_pred()` function [benchmark/pred.py:196-280]() orchestrates the prediction process:

1. **Prompt Building**: Uses `build_chat()` [benchmark/pred.py:60-79]() for chat models or direct prompts
2. **Tokenization**: Handles special tokens and truncation strategies
3. **Generation**: Uses `GreedySearch` class for consistent generation
4. **Post-processing**: Applies model-specific and dataset-specific cleaning via `post_process()` [benchmark/pred.py:187-194]()

The function supports distributed processing by slicing data based on `rank` and `world_size` parameters [benchmark/pred.py:206-207]().

Sources: [benchmark/pred.py:196-280]()

## Distributed Evaluation

The distributed evaluation system enables efficient processing across multiple GPUs using a coordinator script and result merging.

### Multi-GPU Coordination

The `multiprocessing-benchmark.sh` script [scripts/multiprocessing-benchmark.sh:55-65]() spawns parallel workers:

```bash
for ((rank=0; rank < $world_size; ++rank))
do
    CUDA_VISIBLE_DEVICES=${rank} python benchmark/pred.py \
    --world_size ${world_size} \
    --rank ${rank} &
done
```

Each worker processes a subset of the data and outputs results to `dataset.jsonl_{rank}` files.

### Result Merging

The `merge.py` script [benchmark/merge.py:16-41]() consolidates distributed results:

1. **File Collection**: Reads all `dataset.jsonl_{rank}` files for each dataset
2. **Concatenation**: Combines lines from all worker files
3. **Cleanup**: Removes individual rank files after merging

This ensures seamless transition from distributed prediction to centralized evaluation.

Sources: [scripts/multiprocessing-benchmark.sh:55-73](), [benchmark/merge.py:16-41]()

## Evaluation Metrics

The evaluation system implements comprehensive scoring functions for both standard and infinite-context benchmarks through two main modules.

### LongBench Metrics

The `eval.py` module [benchmark/eval.py:36-79]() maps datasets to appropriate scoring functions:

| Dataset Category | Metric Function | Purpose |
|-----------------|----------------|---------|
| QA Tasks | `qa_f1_score`, `qa_f1_zh_score` | F1 score for question answering |
| Summarization | `rouge_score`, `rouge_zh_score` | ROUGE scores for summaries |
| Classification | `classification_score` | Accuracy for classification |
| Retrieval | `retrieval_score`, `retrieval_zh_score` | Retrieval accuracy |
| Code | `code_sim_score` | Code similarity metrics |

### InfiniteBench Metrics

The `infinitebench_eval.py` module [benchmark/infinitebench_eval.py:373-401]() provides specialized scoring for infinite-context tasks:

**Task-Specific Scoring Functions**

```mermaid
graph TB
    subgraph "Retrieval Tasks"
        kv_retrieval["get_score_one_kv_retrieval()"]
        passkey["get_score_one_passkey()"] 
        number_string["get_score_one_number_string()"]
    end
    
    subgraph "Code Tasks"
        code_run["get_score_one_code_run()"]
        code_debug["get_score_one_code_debug()"]
    end
    
    subgraph "LongBook Tasks"
        longbook_qa["get_score_one_longbook_qa_eng()"]
        longbook_choice["get_score_one_longbook_choice_eng()"]
        longbook_sum["get_score_one_longbook_sum_eng()"]
        longbook_qa_chn["get_score_one_longbook_qa_chn()"]
    end
    
    subgraph "Math Tasks"
        math_find["get_score_one_math_find()"]
        math_calc["get_score_one_math_calc()"]
    end
    
    subgraph "Dialogue Tasks"
        longdialogue["get_score_one_longdialogue_qa_eng()"]
    end
    
    subgraph "Core Scoring"
        get_score_one["get_score_one()"]
        NAME_TO_SCORE_GETTER["NAME_TO_SCORE_GETTER mapping"]
    end
    
    kv_retrieval --> get_score_one
    passkey --> get_score_one
    number_string --> get_score_one
    code_run --> get_score_one
    code_debug --> get_score_one
    longbook_qa --> get_score_one
    longbook_choice --> get_score_one
    longbook_sum --> get_score_one
    longbook_qa_chn --> get_score_one
    math_find --> get_score_one
    math_calc --> get_score_one
    longdialogue --> get_score_one
    
    get_score_one --> NAME_TO_SCORE_GETTER
```

Sources: [benchmark/infinitebench_eval.py:373-401]()

### Scoring Pipeline

The main evaluation process in `eval.py` [benchmark/eval.py:113-122]() follows this workflow:

1. **File Processing**: Iterates through all `.jsonl` files in the output directory
2. **Data Extraction**: Extracts predictions, answers, and metadata from each line
3. **Score Calculation**: Applies appropriate metric function via `calc_score()` [benchmark/eval.py:105-111]()
4. **Aggregation**: Computes average scores and handles special cases for specific datasets

The `scorer()` function [benchmark/eval.py:113-122]() handles dataset-specific preprocessing, such as extracting the first line for certain task types.

Sources: [benchmark/eval.py:113-161]()

## Configuration and Setup

The benchmarking system uses structured configuration files to manage dataset-specific parameters and model settings.

### Dataset Configuration Files

Two key JSON files define dataset-specific parameters:

**dataset2prompt.json** [benchmark/pred.py:296](): Contains prompt templates with placeholders for dataset fields
**dataset2maxlen.json** [benchmark/pred.py:297](): Specifies maximum generation length for each dataset

These files enable consistent evaluation across different models and ensure appropriate prompt formatting for each task type.

### Model Configuration

Model configurations are loaded via YAML files specified by `--config_path`. The system supports:

- **Standard HuggingFace Models**: Configuration for path, tokenizer, and InfLLM-specific parameters
- **ModelCenter Models**: Additional BMTrain distributed loading configuration
- **Chat Models**: Special handling for conversational model templates via `build_chat()` [benchmark/pred.py:60-79]()

### Command Line Interface

The system provides flexible command-line options for evaluation:

```bash
python benchmark/pred.py \
  --config_path configs/mistral.yaml \
  --output_dir_path results/ \
  --datasets "passkey,kv_retrieval,longbook_qa_eng" \
  --rank 0 \
  --world_size 4 \
  --verbose
```

Sources: [benchmark/pred.py:12-40](), [benchmark/pred.py:296-297]()

## Usage Workflow

The complete benchmarking workflow combines prediction generation, distributed processing, and comprehensive evaluation.

**End-to-End Benchmarking Process**

```mermaid
graph TD
    subgraph "Setup Phase"
        config_files["Configuration Files<br/>YAML + JSON"]
        datasets_prep["Dataset Preparation<br/>LongBench + InfiniteBench"]
        model_setup["Model Setup<br/>patch_hf() or patch_model_center()"]
    end
    
    subgraph "Prediction Phase"
        distributed_pred["Distributed Prediction<br/>multiprocessing-benchmark.sh"]
        rank_workers["Multiple pred.py Workers<br/>--rank 0,1,2...N"]
        partial_outputs["Partial Results<br/>dataset.jsonl_rank"]
    end
    
    subgraph "Consolidation Phase"
        merge_results["Result Merging<br/>merge.py"]
        combined_outputs["Combined Results<br/>dataset.jsonl"]
    end
    
    subgraph "Evaluation Phase"
        eval_script["Evaluation<br/>eval.py"]
        metric_computation["Metric Computation<br/>scorer() + calc_score()"]
        final_scores["Final Scores<br/>result.json"]
    end
    
    config_files --> model_setup
    datasets_prep --> distributed_pred
    model_setup --> distributed_pred
    
    distributed_pred --> rank_workers
    rank_workers --> partial_outputs
    
    partial_outputs --> merge_results
    merge_results --> combined_outputs
    
    combined_outputs --> eval_script
    eval_script --> metric_computation
    metric_computation --> final_scores
```

**Single Command Execution**

For simple evaluation, the multiprocessing script handles the entire pipeline:

```bash
bash scripts/multiprocessing-benchmark.sh \
  --world_size 4 \
  --config_path configs/mistral.yaml \
  --datasets "passkey,kv_retrieval,code_debug" \
  --output_dir_path benchmark/results
```

This automatically executes prediction, merging, and evaluation phases, producing final scores in `result.json`.

Sources: [scripts/multiprocessing-benchmark.sh:1-73](), [benchmark/eval.py:123-161]()

---

# Page: Prediction Pipeline

# Prediction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pred.py](benchmark/pred.py)

</details>



The prediction pipeline is the core benchmarking component that runs InfLLM-enhanced models on evaluation datasets to generate predictions. This system handles the end-to-end process from loading configurations and datasets to generating model outputs for performance evaluation.

For information about distributed evaluation across multiple GPUs, see [Distributed Evaluation](#6.2). For details about scoring and metrics computation, see [Evaluation Metrics](#6.3). For dataset-specific configurations, see [Dataset Configurations](#7.2).

## Purpose and Architecture

The prediction pipeline serves as the primary interface for running benchmark evaluations with InfLLM. It coordinates model loading, dataset processing, prompt formatting, and prediction generation across both LongBench and InfiniteBench evaluation suites.

### System Overview

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONFIG["OmegaConf Configuration"]
        YAML["YAML Config Files"]
        CLI["CLI Arguments"]
    end
    
    subgraph "Model Setup"
        TOKENIZER["AutoTokenizer"]
        MODEL["AutoModelForCausalLM"]
        PATCH["patch_hf / patch_model_center"]
    end
    
    subgraph "Dataset Processing"
        LONGBENCH["LongBench Datasets<br/>load_from_disk"]
        INFINITEBENCH["InfiniteBench Datasets<br/>load_infinite_bench"]
        PROMPT["dataset2prompt.json"]
        MAXLEN["dataset2maxlen.json"]
    end
    
    subgraph "Generation Pipeline"
        FORMAT["Prompt Formatting"]
        CHAT["build_chat"]
        SEARCH["GreedySearch"]
        POSTPROCESS["post_process"]
    end
    
    CONFIG --> MODEL
    YAML --> CONFIG
    CLI --> CONFIG
    CONFIG --> TOKENIZER
    MODEL --> PATCH
    
    LONGBENCH --> FORMAT
    INFINITEBENCH --> FORMAT
    PROMPT --> FORMAT
    MAXLEN --> FORMAT
    
    FORMAT --> CHAT
    CHAT --> SEARCH
    SEARCH --> POSTPROCESS
    
    TOKENIZER --> SEARCH
    PATCH --> SEARCH
```

Sources: [benchmark/pred.py:1-341]()

## Configuration Management

The pipeline uses a hierarchical configuration system that combines YAML files, command-line arguments, and default values to control model behavior and dataset processing.

### Configuration Parsing

The `parse_args` function creates a unified configuration object from multiple sources:

| Configuration Source | Purpose | Example |
|---------------------|---------|---------|
| YAML Config File | Model and attention parameters | `configs/mistral.yaml` |
| CLI Arguments | Runtime parameters | `--datasets narrativeqa,qasper` |
| Default Values | Fallback settings | `truncation=None` |

Key configuration parameters include:

- `model.path`: HuggingFace model identifier or local path
- `model.type`: InfLLM attention type (`inf-llm`, `infinite-lm`, `stream-llm`, `origin`)
- `max_len`: Maximum sequence length for processing
- `conv_type`: Conversation format for chat models
- `chunk_size`: Generation chunk size for memory management

Sources: [benchmark/pred.py:12-40]()

### Model Initialization

The `get_model_and_tokenizer` function loads and patches models for InfLLM compatibility:

```mermaid
graph LR
    subgraph "Model Loading Options"
        HF["HuggingFace Models<br/>AutoModelForCausalLM"]
        MC["Model Center<br/>BMTrain Integration"]
    end
    
    subgraph "Patching Process"
        PATCH_HF["patch_hf"]
        PATCH_MC["patch_model_center"]
        CONFIG_TYPE["config.type"]
    end
    
    subgraph "Attention Types"
        INF_LLM["inf-llm"]
        INFINITE_LM["infinite-lm"]
        STREAM_LLM["stream-llm"]
        ORIGIN["origin"]
    end
    
    HF --> PATCH_HF
    MC --> PATCH_MC
    CONFIG_TYPE --> PATCH_HF
    CONFIG_TYPE --> PATCH_MC
    
    PATCH_HF --> INF_LLM
    PATCH_HF --> INFINITE_LM
    PATCH_HF --> STREAM_LM
    PATCH_HF --> ORIGIN
```

Sources: [benchmark/pred.py:43-57]()

## Dataset Processing

The pipeline supports two major benchmark suites with different loading mechanisms and data formats.

### LongBench Dataset Loading

LongBench datasets are loaded using the `datasets` library from pre-processed disk storage:

```python
data = load_from_disk(f"benchmark/data/longbench/{dataset}")
```

### InfiniteBench Dataset Loading

InfiniteBench datasets require specialized loading through the `load_infinite_bench` function, which handles task-specific data processing:

| Task Category | Datasets | Processing |
|---------------|----------|------------|
| Code Tasks | `code_run`, `code_debug`, `code_debug_qa` | Function extraction, option formatting |
| Dialogue Tasks | `longdialogue_qa_eng` | Context preservation |
| Book Tasks | `longbook_qa_eng`, `longbook_sum_eng`, `longbook_choice_eng` | Question-answer formatting |
| Math Tasks | `math_calc`, `math_find` | Number extraction, calculation setup |
| Retrieval Tasks | `kv_retrieval`, `passkey` | Key-value pair handling |

Sources: [benchmark/pred.py:81-185](), [benchmark/pred.py:307-316]()

### Prompt Formatting System

The pipeline applies dataset-specific prompt templates loaded from configuration files:

```mermaid
graph LR
    subgraph "Prompt Configuration"
        DATASET2PROMPT["dataset2prompt.json"]
        DATASET2MAXLEN["dataset2maxlen.json"]
    end
    
    subgraph "Prompt Processing"
        TEMPLATE["Template Format String"]
        INSTANCE["Dataset Instance"]
        FORMATTED["Formatted Prompt"]
    end
    
    subgraph "Chat Integration"
        BUILD_CHAT["build_chat"]
        CONV_TEMPLATE["Conversation Template"]
        FINAL_PROMPT["Final Chat Prompt"]
    end
    
    DATASET2PROMPT --> TEMPLATE
    INSTANCE --> FORMATTED
    TEMPLATE --> FORMATTED
    
    FORMATTED --> BUILD_CHAT
    BUILD_CHAT --> CONV_TEMPLATE
    CONV_TEMPLATE --> FINAL_PROMPT
```

Sources: [benchmark/pred.py:296-297](), [benchmark/pred.py:324-325]()

## Generation Pipeline

The core prediction generation is handled by the `get_pred` function, which orchestrates the entire prediction workflow.

### Chat Model Integration

The `build_chat` function formats prompts for different chat model types:

| Model Type | Integration Method | Template Source |
|------------|-------------------|-----------------|
| `vicuna` | FastChat conversation template | `get_conv_template("vicuna_v1.1")` |
| `mistral-inst`, `qwen`, `minicpm`, `llama-3-inst` | HuggingFace chat template | `tokenizer.apply_chat_template` |

Sources: [benchmark/pred.py:60-79]()

### Text Generation Process

The generation process uses the `GreedySearch` class for controlled text generation:

```mermaid
graph TB
    subgraph "Input Processing"
        PROMPT["Raw Prompt"]
        TOKENIZE["Tokenization"]
        TRUNCATE["Truncation Handling"]
    end
    
    subgraph "Generation Control"
        SEARCHER["GreedySearch Instance"]
        MAX_GEN["max_gen Limit"]
        CHUNK_SIZE["Generation Chunk Size"]
        END_TOKENS["Extra End Token IDs"]
    end
    
    subgraph "Output Processing"
        GENERATE["searcher.generate()"]
        POST_PROCESS["post_process()"]
        RESULT["Final Prediction"]
    end
    
    PROMPT --> TOKENIZE
    TOKENIZE --> TRUNCATE
    TRUNCATE --> GENERATE
    
    SEARCHER --> GENERATE
    MAX_GEN --> GENERATE
    CHUNK_SIZE --> GENERATE
    END_TOKENS --> GENERATE
    
    GENERATE --> POST_PROCESS
    POST_PROCESS --> RESULT
```

Sources: [benchmark/pred.py:209-270]()

### Generation Parameters

Key generation parameters control output quality and resource usage:

- `max_gen`: Maximum number of tokens to generate per prediction
- `chunk_size`: Memory-efficient generation chunk size for long contexts
- `extra_end_token_ids`: Model-specific stop tokens (e.g., `<|im_end|>` for Qwen)

### Truncation Strategies

When input sequences exceed model limits, the pipeline supports truncation strategies:

| Strategy | Behavior | Implementation |
|----------|----------|----------------|
| `None` | Skip long sequences | Continue to next example |
| `suffix` | Keep initial + final tokens | Preserve 128 initial tokens + remaining context |

Sources: [benchmark/pred.py:240-256]()

## Output Processing

### Post-Processing Rules

The `post_process` function applies model and dataset-specific output cleaning:

| Model/Dataset | Processing Rule | Purpose |
|---------------|----------------|---------|
| `qwen` | Split on `<|im_end|>` | Remove chat template artifacts |
| `samsum` | Take first line only | Extract summary from multi-line output |

Sources: [benchmark/pred.py:187-194]()

### Output Format

Each prediction is stored as a JSON object containing:

```json
{
  "pred": "Generated prediction text",
  "answers": ["Ground truth answer(s)"],
  "all_classes": "Classification labels (if applicable)",
  "length": "Word count of input context",
  "token_length": "Total token count including generation"
}
```

Sources: [benchmark/pred.py:268]()

## Distributed Processing Support

The pipeline supports multi-GPU distributed evaluation through data sharding:

```python
if world_size is not None:
    data = data[rank::world_size]
```

Each rank processes a subset of the data, with results saved to rank-specific output files for later merging.

Sources: [benchmark/pred.py:206-207](), [benchmark/pred.py:336-337]()

## Error Handling and Validation

### Length Validation

The pipeline validates input lengths against model capacity and provides detailed logging when sequences are skipped or truncated.

### Memory Management

The `GreedySearch.clear()` method is called after each prediction to manage GPU memory and prevent accumulation of cached states.

Sources: [benchmark/pred.py:269]()

---

# Page: Distributed Evaluation

# Distributed Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/merge.py](benchmark/merge.py)
- [scripts/multiprocessing-benchmark.sh](scripts/multiprocessing-benchmark.sh)

</details>



This document covers InfLLM's distributed evaluation system that enables efficient benchmarking across multiple GPUs. The system splits evaluation workloads across multiple processes and merges results for final scoring. For information about the core prediction pipeline that each worker executes, see [Prediction Pipeline](#6.1). For details on the evaluation metrics and scoring logic applied to the merged results, see [Evaluation Metrics](#6.3).

## System Overview

The distributed evaluation system consists of three main phases: workload distribution, parallel processing, and result aggregation. This approach enables InfLLM to efficiently evaluate large datasets by utilizing multiple GPUs simultaneously.

### Distributed Evaluation Workflow

```mermaid
graph TD
    START["Benchmark Script Started"] --> PARSE["Parse Arguments<br/>(world_size, config_path, datasets)"]
    PARSE --> MKDIR["Create Output Directory"]
    MKDIR --> LAUNCH["Launch Worker Processes"]
    
    subgraph "Parallel Processing Phase"
        LAUNCH --> W0["Worker 0<br/>CUDA_VISIBLE_DEVICES=0<br/>pred.py --rank=0"]
        LAUNCH --> W1["Worker 1<br/>CUDA_VISIBLE_DEVICES=1<br/>pred.py --rank=1"]
        LAUNCH --> WN["Worker N<br/>CUDA_VISIBLE_DEVICES=N<br/>pred.py --rank=N"]
    end
    
    subgraph "Result Files"
        W0 --> F0["dataset.jsonl_0"]
        W1 --> F1["dataset.jsonl_1"] 
        WN --> FN["dataset.jsonl_N"]
    end
    
    subgraph "Aggregation Phase"
        F0 --> MERGE["merge.py<br/>Combine Results"]
        F1 --> MERGE
        FN --> MERGE
        MERGE --> COMBINED["dataset.jsonl<br/>Unified Results"]
        COMBINED --> EVAL["eval.py<br/>Final Scoring"]
    end
    
    EVAL --> SCORES["Performance Metrics"]
```

Sources: [scripts/multiprocessing-benchmark.sh:55-66](), [benchmark/merge.py:18-41]()

## Workload Distribution Script

The `multiprocessing-benchmark.sh` script orchestrates the entire distributed evaluation process. It accepts several command-line parameters to configure the distributed execution:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `world_size` | Number of worker processes/GPUs | 1 |
| `config_path` | Path to model configuration file | Required |
| `datasets` | Comma-separated list of datasets | `passkey,number_string,code_debug,math_find,longbook_choice_eng` |
| `output_dir_path` | Directory for output files | `benchmark/benchmark-result` |

### Worker Process Execution

Each worker process is launched with a specific GPU assignment and rank identifier:

```mermaid
graph LR
    subgraph "Process Launch Loop"
        RANK0["rank=0<br/>CUDA_VISIBLE_DEVICES=0"] --> PRED0["python benchmark/pred.py<br/>--rank 0"]
        RANK1["rank=1<br/>CUDA_VISIBLE_DEVICES=1"] --> PRED1["python benchmark/pred.py<br/>--rank 1"]
        RANKN["rank=N<br/>CUDA_VISIBLE_DEVICES=N"] --> PREDN["python benchmark/pred.py<br/>--rank N"]
    end
    
    subgraph "Output Files"
        PRED0 --> OUT0["dataset.jsonl_0"]
        PRED1 --> OUT1["dataset.jsonl_1"]
        PREDN --> OUTN["dataset.jsonl_N"]
    end
```

Sources: [scripts/multiprocessing-benchmark.sh:55-64]()

The script includes signal handling to ensure all worker processes are terminated if the main script is interrupted, preventing orphaned GPU processes:

```bash
trap 'kill $(jobs -p)' SIGINT
```

Sources: [scripts/multiprocessing-benchmark.sh:53]()

## Result Merging System

The `merge.py` script consolidates results from all worker processes into unified output files. The merging process operates on each dataset independently.

### Merge Process Flow

```mermaid
graph TD
    START["merge.py Started"] --> ARGS["Parse Arguments<br/>(output_dir_path, datasets, world_size)"]
    ARGS --> LOOP["For Each Dataset"]
    
    subgraph "Per Dataset Processing"
        LOOP --> COLLECT["Collect Worker Files<br/>(dataset.jsonl_0, dataset.jsonl_1, ...)"]
        COLLECT --> READ["Read All Lines<br/>from Worker Files"]
        READ --> COMBINE["Combine into Single List"]
        COMBINE --> WRITE["Write Unified File<br/>(dataset.jsonl)"]
        WRITE --> CLEANUP["Remove Worker Files"]
    end
    
    CLEANUP --> NEXT["Next Dataset"]
    NEXT --> LOOP
    LOOP --> COMPLETE["All Datasets Merged"]
```

Sources: [benchmark/merge.py:16-41]()

### File Naming Convention

The system uses a consistent naming pattern for tracking partial and merged results:

- **Worker files**: `{dataset}.jsonl_{rank}` (e.g., `passkey.jsonl_0`, `passkey.jsonl_1`)
- **Merged files**: `{dataset}.jsonl` (e.g., `passkey.jsonl`)

This convention allows the merge script to systematically locate and process all worker outputs while avoiding naming conflicts.

Sources: [benchmark/merge.py:20-28](), [benchmark/merge.py:39-41]()

## Integration with Evaluation Pipeline

After the merge phase completes, the distributed evaluation system automatically triggers the final evaluation phase using the unified result files:

```mermaid
graph LR
    subgraph "Distributed Execution"
        WORKERS["Multiple Workers<br/>Generate Predictions"] --> PARTIAL["Partial Result Files<br/>dataset.jsonl_rank"]
    end
    
    subgraph "Result Consolidation"
        PARTIAL --> MERGE_PROC["merge.py<br/>Consolidate Results"]
        MERGE_PROC --> UNIFIED["Unified Result Files<br/>dataset.jsonl"]
    end
    
    subgraph "Final Evaluation"
        UNIFIED --> EVAL_PROC["eval.py<br/>Calculate Metrics"]
        EVAL_PROC --> METRICS["Performance Scores<br/>F1, ROUGE, etc."]
    end
```

Sources: [scripts/multiprocessing-benchmark.sh:68-73]()

## Error Handling and Process Management

The distributed system includes several mechanisms to ensure robust execution:

- **Signal handling**: Interruption signals are propagated to all worker processes
- **Automatic cleanup**: Temporary worker files are removed after successful merging
- **Sequential execution**: The merge phase waits for all workers to complete before proceeding

The `wait` command ensures that the merge phase only begins after all worker processes have finished their predictions, preventing data corruption from incomplete results.

Sources: [scripts/multiprocessing-benchmark.sh:53](), [scripts/multiprocessing-benchmark.sh:66](), [benchmark/merge.py:39-41]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/eval.py](benchmark/eval.py)
- [benchmark/infinitebench_eval.py](benchmark/infinitebench_eval.py)

</details>



This document describes the evaluation metrics and scoring functions used to assess InfLLM's performance on long-context tasks. The evaluation system supports two major benchmark suites: LongBench and InfiniteBench, each with specialized metrics for different task types.

For information about running evaluations, see [Prediction Pipeline](#6.1). For distributed evaluation setup, see [Distributed Evaluation](#6.2).

## Overview

The evaluation system in InfLLM implements task-specific scoring functions that handle various types of long-context understanding tasks. The metrics range from exact match scoring for retrieval tasks to F1 scores for question answering and ROUGE scores for summarization.

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        PRED["Prediction Files<br/>(JSONL format)"]
        EVAL["eval.py<br/>Main Evaluation Script"]
        METRICS["Metric Functions<br/>Task-specific scoring"]
        SCORES["Score Results<br/>(JSON output)"]
    end
    
    subgraph "Metric Types"
        F1["F1 Score<br/>QA tasks"]
        ROUGE["ROUGE Score<br/>Summarization"]
        EXACT["Exact Match<br/>Retrieval tasks"]
        CLASS["Classification<br/>Multiple choice"]
    end
    
    subgraph "Benchmark Suites"
        LONGBENCH["LongBench<br/>20+ datasets"]
        INFINITEBENCH["InfiniteBench<br/>12 tasks"]
    end
    
    PRED --> EVAL
    EVAL --> METRICS
    METRICS --> SCORES
    
    LONGBENCH --> METRICS
    INFINITEBENCH --> METRICS
    
    METRICS --> F1
    METRICS --> ROUGE
    METRICS --> EXACT
    METRICS --> CLASS
```

Sources: [benchmark/eval.py:1-161](), [benchmark/infinitebench_eval.py:1-466]()

## Core Metric Functions

### Text Normalization

The evaluation system includes robust text normalization functions to ensure fair comparison between predictions and ground truth answers.

```mermaid
graph LR
    subgraph "English Normalization"
        EN_INPUT["Raw Text"]
        EN_LOWER["lowercase"]
        EN_ARTICLES["Remove Articles<br/>(a, an, the)"]
        EN_PUNCT["Remove Punctuation"]
        EN_SPACE["Fix Whitespace"]
        EN_OUTPUT["Normalized Text"]
    end
    
    subgraph "Chinese Normalization"
        ZH_INPUT["Raw Chinese Text"]
        ZH_LOWER["lowercase"]
        ZH_PUNCT["Remove CN Punctuation"]
        ZH_SPACE["Remove Whitespace"]
        ZH_OUTPUT["Normalized Text"]
    end
    
    EN_INPUT --> EN_LOWER --> EN_ARTICLES --> EN_PUNCT --> EN_SPACE --> EN_OUTPUT
    ZH_INPUT --> ZH_LOWER --> ZH_PUNCT --> ZH_SPACE --> ZH_OUTPUT
```

The `normalize_answer` function [benchmark/infinitebench_eval.py:17-33]() handles English text normalization, while `normalize_zh_answer` [benchmark/infinitebench_eval.py:36-50]() processes Chinese text with appropriate punctuation sets.

Sources: [benchmark/infinitebench_eval.py:17-50]()

### F1 Score Computation

F1 scores are computed using token-level overlap between predictions and ground truth answers:

| Function | Purpose | Token Unit |
|----------|---------|------------|
| `qa_f1_score` | English QA evaluation | Word tokens |
| `qa_f1_score_zh` | Chinese QA evaluation | Character tokens |
| `f1_score` | Core F1 computation | Generic tokens |

The F1 calculation follows the standard formula: `F1 = 2 * (precision * recall) / (precision + recall)` where precision and recall are computed based on token overlap [benchmark/infinitebench_eval.py:53-81]().

Sources: [benchmark/infinitebench_eval.py:53-102]()

## InfiniteBench Task Metrics

### Retrieval Tasks

```mermaid
graph TB
    subgraph "Key-Value Retrieval"
        KV_PRED["Prediction Text"]
        KV_SPLIT["Split on Delimiters<br/>(:, \", ', ., ,, ?, !, {, })"]
        KV_WORDS["Extract Words"]
        KV_CHECK["Check Label in Words"]
        KV_SCORE["Boolean Score"]
    end
    
    subgraph "Passkey Retrieval"
        PK_PRED["Prediction Text"]
        PK_EXTRACT["Extract First Integer"]
        PK_COMPARE["Compare with Label"]
        PK_SCORE["Boolean Score"]
    end
    
    KV_PRED --> KV_SPLIT --> KV_WORDS --> KV_CHECK --> KV_SCORE
    PK_PRED --> PK_EXTRACT --> PK_COMPARE --> PK_SCORE
```

- `get_score_one_kv_retrieval` [benchmark/infinitebench_eval.py:140-144]() - Checks if the target value appears in the prediction after text splitting
- `get_score_one_passkey` [benchmark/infinitebench_eval.py:147-148]() - Extracts the first integer and compares with the expected passkey
- `get_score_one_number_string` [benchmark/infinitebench_eval.py:151-152]() - Similar to passkey but for number string tasks

Sources: [benchmark/infinitebench_eval.py:140-152]()

### Code Tasks

The code evaluation tasks use specialized parsing to extract answers from code-related predictions:

| Task | Function | Scoring Method |
|------|----------|----------------|
| Code Run | `get_score_one_code_run` | Extract last integer from prediction |
| Code Debug | `get_score_one_code_debug` | Pattern matching with fallback to random choice |

The code debug scoring [benchmark/infinitebench_eval.py:172-262]() includes sophisticated answer extraction with multiple prefix patterns and fallback logic when no clear answer is found.

Sources: [benchmark/infinitebench_eval.py:155-262]()

### Mathematical Tasks

```mermaid
graph LR
    subgraph "Math Find"
        MF_PRED["Prediction"]
        MF_REGEX["Regex Extract<br/>First Number"]
        MF_TYPE["Check Type<br/>(int/float)"]
        MF_COMPARE["Compare Values"]
        MF_SCORE["Boolean Score"]
    end
    
    subgraph "Math Calc"
        MC_PRED["Prediction"]
        MC_SPLIT["Split Non-digits"]
        MC_EXTRACT["Extract Numbers"]
        MC_SEQUENCE["Compare Sequence"]
        MC_SCORE["Partial Credit Score"]
    end
    
    MF_PRED --> MF_REGEX --> MF_TYPE --> MF_COMPARE --> MF_SCORE
    MC_PRED --> MC_SPLIT --> MC_EXTRACT --> MC_SEQUENCE --> MC_SCORE
```

- `get_score_one_math_find` [benchmark/infinitebench_eval.py:265-284]() - Extracts first number and compares with expected value
- `get_score_one_math_calc` [benchmark/infinitebench_eval.py:348-370]() - Provides partial credit based on sequence matching accuracy

Sources: [benchmark/infinitebench_eval.py:265-284](), [benchmark/infinitebench_eval.py:348-370]()

### Long Book Tasks

These tasks evaluate understanding of long documents:

| Task Type | Metric | Implementation |
|-----------|--------|----------------|
| Long Dialogue QA | Exact match | Word-based lookup after text processing |
| Long Book Choice | Exact match | Multiple choice answer extraction |
| Long Book QA (English) | F1 Score | Token overlap scoring |
| Long Book QA (Chinese) | F1 Score | Character-level overlap |
| Long Book Summary | ROUGE-L | ROUGE scorer (external dependency) |

Sources: [benchmark/infinitebench_eval.py:287-345]()

## LongBench Metrics

The LongBench evaluation uses the `dataset2metric` mapping [benchmark/eval.py:36-79]() to associate datasets with appropriate metric functions:

```mermaid
graph TB
    subgraph "LongBench Dataset Categories"
        QA["QA Datasets<br/>narrativeqa, qasper,<br/>multifieldqa, hotpotqa,<br/>2wikimqa, musique"]
        SUM["Summarization<br/>gov_report, qmsum,<br/>multi_news, samsum"]
        CLASS["Classification<br/>trec, lsht"]
        RETRIEVAL["Retrieval<br/>passage_retrieval_en,<br/>passage_retrieval_zh"]
        CODE["Code<br/>lcc, repobench-p"]
    end
    
    subgraph "Metric Assignment"
        QA --> F1_METRIC["qa_f1_score<br/>qa_f1_zh_score"]
        SUM --> ROUGE_METRIC["rouge_score<br/>rouge_zh_score"]
        CLASS --> CLASS_METRIC["classification_score"]
        RETRIEVAL --> RETRIEVAL_METRIC["retrieval_score<br/>retrieval_zh_score"]
        CODE --> CODE_METRIC["code_sim_score"]
    end
```

Sources: [benchmark/eval.py:36-79]()

## Evaluation Modes

### Standard Evaluation

The `scorer` function [benchmark/eval.py:113-121]() computes average scores across all test examples:

1. For each prediction-answer pair, compute the maximum score across all ground truth answers
2. Apply special preprocessing for certain datasets (`trec`, `triviaqa`, `samsum`, `lsht`)
3. Return the average score multiplied by 100 for percentage representation

### Length-Based Evaluation (LongBench-E)

The `scorer_e` function [benchmark/eval.py:87-103]() provides length-stratified evaluation:

| Length Range | Category |
|--------------|----------|
| 0-4k tokens | "0-4k" |
| 4-8k tokens | "4-8k" |
| 8k+ tokens | "8k+" |

This allows analysis of model performance degradation as context length increases.

Sources: [benchmark/eval.py:87-121]()

## Score Aggregation Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        JSONL["JSONL Files<br/>Prediction Results"]
        PARSE["Parse Predictions<br/>get_preds()"]
        LABELS["Extract Labels<br/>get_labels()"]
    end
    
    subgraph "Score Computation"
        INDIVIDUAL["Individual Scores<br/>get_score_one()"]
        AGGREGATE["Aggregate Scores<br/>get_score()"]
        FORMAT["Format Results<br/>Percentage * 100"]
    end
    
    subgraph "Output"
        RESULTS["result.json<br/>Final Scores"]
        DISPLAY["Console Output<br/>Score Summary"]
    end
    
    JSONL --> PARSE
    JSONL --> LABELS
    PARSE --> INDIVIDUAL
    LABELS --> INDIVIDUAL
    INDIVIDUAL --> AGGREGATE
    AGGREGATE --> FORMAT
    FORMAT --> RESULTS
    FORMAT --> DISPLAY
```

The central scoring function `get_score_one` [benchmark/infinitebench_eval.py:373-401]() dispatches to appropriate task-specific metrics based on the task name, ensuring consistent evaluation across all supported benchmarks.

Sources: [benchmark/infinitebench_eval.py:373-439](), [benchmark/eval.py:105-161]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/llama-3-inf-llm.yaml](config/llama-3-inf-llm.yaml)
- [config/minicpm-inf-llm.yaml](config/minicpm-inf-llm.yaml)
- [config/mistral-inf-llm.yaml](config/mistral-inf-llm.yaml)
- [config/qwen-inf-llm.yaml](config/qwen-inf-llm.yaml)

</details>



This document covers the configuration system for InfLLM, including model-specific settings, parameter definitions, and setup procedures for different pre-trained models. The configuration system enables InfLLM to work with various model architectures while maintaining optimal performance for infinite-length context processing.

For model integration details and patching mechanisms, see [Model Integration](#4). For benchmarking configurations, see [Dataset Configurations](#7.2).

## Configuration Architecture

InfLLM uses YAML configuration files to specify model parameters, attention mechanisms, and system settings. Each supported model has a dedicated configuration file that defines the optimal parameters for that specific architecture.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration File Structure"
        CONFIG["YAML Config File"]
        MODEL["model: {...}"]
        GLOBAL["Global Settings"]
    end
    
    subgraph "Model Section Parameters"
        TYPE["type: inf-llm"]
        PATH["path: HuggingFace Model"]
        MEMORY["Memory Parameters"]
        ATTN["Attention Parameters"]
        ROPE["RoPE Parameters"]
    end
    
    subgraph "Global Parameters"
        MAXLEN["max_len: 2147483647"]
        CHUNK["chunk_size: varies"]
        CONV["conv_type: model-specific"]
    end
    
    subgraph "Code Integration Points"
        CONTEXTMGR["ContextManager.__init__()"]
        PATCHER["patch_hf.py"]
        CHATSCRIPT["chat.py --config"]
    end
    
    CONFIG --> MODEL
    CONFIG --> GLOBAL
    
    MODEL --> TYPE
    MODEL --> PATH
    MODEL --> MEMORY
    MODEL --> ATTN
    MODEL --> ROPE
    
    GLOBAL --> MAXLEN
    GLOBAL --> CHUNK
    GLOBAL --> CONV
    
    TYPE --> CONTEXTMGR
    PATH --> PATCHER
    CONV --> CHATSCRIPT
```

Sources: [config/minicpm-inf-llm.yaml:1-18](), [config/qwen-inf-llm.yaml:1-17](), [config/mistral-inf-llm.yaml:1-17](), [config/llama-3-inf-llm.yaml:1-17]()

## Model Configuration Parameters

### Core Model Settings

| Parameter | Purpose | Values |
|-----------|---------|---------|
| `type` | Attention mechanism type | `inf-llm`, `infinite-lm`, `stream-llm`, `origin` |
| `path` | HuggingFace model identifier | Model repository path |
| `block_size` | Memory unit size for context blocks | 128 (standard) |
| `fattn` | Enable flash attention optimization | `true`/`false` |

### Memory Management Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `n_init` | 128 | Initial context tokens to always keep |
| `n_local` | 2048-4096 | Local sliding window size |
| `max_cached_block` | 32 | Maximum blocks in GPU cache |
| `exc_block_size` | 512 | Exclusive block size for memory units |

### Attention Retrieval Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `topk` | 16 | Top-K memory units to retrieve |
| `repr_topk` | 4 | Representative top-K for efficient search |

### RoPE (Rotary Position Embedding) Parameters

| Parameter | Model-Specific Values | Purpose |
|-----------|---------------------|---------|
| `base` | 10000 (MiniCPM), 500000 (LLaMA-3), 1000000 (Qwen/Mistral) | RoPE frequency base |
| `distance_scale` | 1.0 | Distance scaling factor |

Sources: [config/minicpm-inf-llm.yaml:1-13](), [config/qwen-inf-llm.yaml:1-13](), [config/mistral-inf-llm.yaml:1-13](), [config/llama-3-inf-llm.yaml:1-13]()

## Global System Settings

### Length and Processing Settings

```mermaid
graph LR
    subgraph "Global Configuration Parameters"
        MAXLEN["max_len: 2147483647<br/>(Effectively Infinite)"]
        CHUNK["chunk_size<br/>Model-Specific"]
        CONV["conv_type<br/>Conversation Format"]
    end
    
    subgraph "Model-Specific Values"
        MINICPM["MiniCPM: 8192"]
        QWEN["Qwen: 2048"] 
        MISTRAL["Mistral: 8192"]
        LLAMA3["LLaMA-3: 8192"]
    end
    
    subgraph "Conversation Types"
        MINICPMCONV["minicpm"]
        QWENCONV["qwen"]
        MISTRALCONV["mistral-inst"]
        LLAMA3CONV["llama-3-inst"]
    end
    
    CHUNK --> MINICPM
    CHUNK --> QWEN
    CHUNK --> MISTRAL
    CHUNK --> LLAMA3
    
    CONV --> MINICPMCONV
    CONV --> QWENCONV
    CONV --> MISTRALCONV
    CONV --> LLAMA3CONV
```

Sources: [config/minicpm-inf-llm.yaml:15-17](), [config/qwen-inf-llm.yaml:15-17](), [config/mistral-inf-llm.yaml:15-17](), [config/llama-3-inf-llm.yaml:15-17]()

## Configuration Loading and Validation

### Parameter Flow in Code

```mermaid
graph TD
    subgraph "Configuration Loading Process"
        YAMLFILE["YAML Config File"]
        LOADER["yaml.load()"]
        VALIDATOR["Parameter Validation"]
        MODELCONFIG["Model Config Object"]
    end
    
    subgraph "System Component Integration"
        CONTEXTMGR["ContextManager<br/>Memory Parameters"]
        PATCHER["HF Model Patcher<br/>Model Path & Type"]
        ATTENTION["Attention Forward<br/>Attention Parameters"]
        ROPE["RoPE Implementation<br/>base, distance_scale"]
    end
    
    subgraph "Runtime Usage"
        CHATINTERFACE["chat.py --config"]
        BENCHMARK["Benchmark Scripts"]
        INFERENCE["Model Inference"]
    end
    
    YAMLFILE --> LOADER
    LOADER --> VALIDATOR
    VALIDATOR --> MODELCONFIG
    
    MODELCONFIG --> CONTEXTMGR
    MODELCONFIG --> PATCHER
    MODELCONFIG --> ATTENTION
    MODELCONFIG --> ROPE
    
    CONTEXTMGR --> CHATINTERFACE
    PATCHER --> BENCHMARK
    ATTENTION --> INFERENCE
```

Sources: Configuration files referenced throughout the codebase for model initialization and parameter passing

## Model-Specific Configuration Examples

### High-Performance Models (Qwen, Mistral, LLaMA-3)

```yaml
model:
  type: inf-llm
  n_local: 4096        # Larger local context
  base: 1000000        # Higher RoPE base frequency
chunk_size: 8192       # Larger processing chunks
```

### Resource-Constrained Models (MiniCPM)

```yaml
model:
  type: inf-llm  
  n_local: 2048        # Smaller local context
  base: 10000          # Lower RoPE base frequency
chunk_size: 8192       # Standard chunk size
```

Sources: [config/minicpm-inf-llm.yaml:6-16](), [config/qwen-inf-llm.yaml:6-16]()

## Configuration Validation Rules

### Required Parameters

All model configurations must specify:
- `type`: Attention mechanism type
- `path`: Valid HuggingFace model path  
- `block_size`: Memory block size
- `n_init`, `n_local`: Context window parameters
- `topk`, `repr_topk`: Retrieval parameters

### Parameter Constraints

- `block_size` must be power of 2 (typically 128)
- `n_local` should be multiple of `block_size`
- `topk` ≤ `max_cached_block` for efficient retrieval
- `max_len` set to `2147483647` (maximum 32-bit integer) for infinite context

### Conversation Type Mapping

| Model Family | `conv_type` Value | Description |
|--------------|------------------|-------------|
| MiniCPM | `minicpm` | MiniCPM conversation format |
| Qwen | `qwen` | Qwen chat template |
| Mistral | `mistral-inst` | Mistral instruction format |
| LLaMA-3 | `llama-3-inst` | LLaMA-3 instruction format |

Sources: [config/minicpm-inf-llm.yaml:17](), [config/qwen-inf-llm.yaml:17](), [config/mistral-inf-llm.yaml:17](), [config/llama-3-inf-llm.yaml:17]()

---

# Page: Model Configurations

# Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/llama-3-inf-llm.yaml](config/llama-3-inf-llm.yaml)
- [config/minicpm-inf-llm.yaml](config/minicpm-inf-llm.yaml)
- [config/mistral-inf-llm-fattn.yaml](config/mistral-inf-llm-fattn.yaml)
- [config/mistral-inf-llm.yaml](config/mistral-inf-llm.yaml)
- [config/qwen-inf-llm.yaml](config/qwen-inf-llm.yaml)

</details>



This document covers the YAML configuration files that define model-specific parameters for InfLLM's infinite context processing. These configurations specify how different pre-trained models (Mistral, Qwen, LLaMA-3, MiniCPM) are integrated with InfLLM's attention mechanisms and memory management system.

For information about dataset configurations including prompts and length limits, see [Dataset Configurations](#7.2). For details about the underlying attention mechanisms these configurations control, see [Attention Mechanisms](#3).

## Configuration Architecture Overview

```mermaid
graph TB
    subgraph "Configuration Files"
        MINICPM["minicpm-inf-llm.yaml"]
        QWEN["qwen-inf-llm.yaml"] 
        MISTRAL["mistral-inf-llm.yaml"]
        LLAMA3["llama-3-inf-llm.yaml"]
        FATTN["mistral-inf-llm-fattn.yaml"]
    end
    
    subgraph "Configuration Structure"
        MODEL["model: section"]
        GLOBAL["Global settings"]
        CONV["conv_type"]
    end
    
    subgraph "InfLLM Components"
        CM["ContextManager"]
        ATT["inf_llm_forward"]
        PATCH["patch_hf"]
    end
    
    subgraph "HuggingFace Models"
        HF_MINICPM["openbmb/MiniCPM-2B-sft-bf16"]
        HF_QWEN["Qwen/Qwen1.5-7B-Chat"]
        HF_MISTRAL["mistralai/Mistral-7B-Instruct-v0.2"] 
        HF_LLAMA3["meta-llama/Meta-Llama-3-8B-Instruct"]
    end
    
    MINICPM --> MODEL
    QWEN --> MODEL
    MISTRAL --> MODEL
    LLAMA3 --> MODEL
    FATTN --> MODEL
    
    MODEL --> CM
    GLOBAL --> ATT
    CONV --> PATCH
    
    PATCH --> HF_MINICPM
    PATCH --> HF_QWEN
    PATCH --> HF_MISTRAL
    PATCH --> HF_LLAMA3
```

**Sources:** [config/minicpm-inf-llm.yaml:1-18](), [config/qwen-inf-llm.yaml:1-17](), [config/mistral-inf-llm.yaml:1-17](), [config/llama-3-inf-llm.yaml:1-17](), [config/mistral-inf-llm-fattn.yaml:1-19]()

## Configuration Parameter Mapping

```mermaid
graph LR
    subgraph "YAML Parameters"
        TYPE["type: inf-llm"]
        PATH["path: model_path"]
        BLOCK["block_size: 128"]
        NINIT["n_init: 128"]
        NLOCAL["n_local: 4096"]
        TOPK["topk: 16"]
        RTOPK["repr_topk: 4"]
        CACHE["max_cached_block: 32"]
        EXC["exc_block_size: 512"]
        FATTN["fattn: false"]
        BASE["base: 1000000"]
        SCALE["distance_scale: 1.0"]
    end
    
    subgraph "ContextManager Parameters"
        CM_BLOCK["self.block_size"]
        CM_INIT["self.n_init"]
        CM_LOCAL["self.n_local"] 
        CM_TOPK["self.topk"]
        CM_CACHE["self.max_cached_block"]
        CM_EXC["self.exc_block_size"]
    end
    
    subgraph "Attention Parameters"
        ATT_TYPE["attention_type"]
        ATT_FATTN["use_flash_attn"]
        ATT_BASE["rope_base"]
        ATT_SCALE["distance_scale"]
    end
    
    TYPE --> ATT_TYPE
    PATH --> "AutoModel.from_pretrained"
    BLOCK --> CM_BLOCK
    NINIT --> CM_INIT
    NLOCAL --> CM_LOCAL
    TOPK --> CM_TOPK
    CACHE --> CM_CACHE
    EXC --> CM_EXC
    FATTN --> ATT_FATTN
    BASE --> ATT_BASE
    SCALE --> ATT_SCALE
```

**Sources:** [config/mistral-inf-llm.yaml:1-17](), [config/mistral-inf-llm-fattn.yaml:11-15]()

## Model-Specific Configuration Parameters

### Core Model Parameters

| Parameter | Type | Purpose | Default Range |
|-----------|------|---------|---------------|
| `type` | string | Attention mechanism type (`inf-llm`, `infinite-lm`, `stream-llm`, `origin`) | `inf-llm` |
| `path` | string | HuggingFace model identifier or local path | Model-specific |
| `block_size` | int | Size of memory blocks for context management | `128` |
| `n_init` | int | Number of initial tokens to always keep in memory | `128` |
| `n_local` | int | Size of local sliding window context | `2048-4096` |
| `topk` | int | Number of top-k global blocks to retrieve | `16` |
| `repr_topk` | int | Number of representative blocks for similarity search | `4` |
| `max_cached_block` | int | Maximum number of blocks to cache on GPU | `32` |
| `exc_block_size` | int | Size of blocks for exclusion mechanism | `512` |

**Sources:** [config/minicpm-inf-llm.yaml:1-13](), [config/qwen-inf-llm.yaml:1-13](), [config/mistral-inf-llm.yaml:1-13](), [config/llama-3-inf-llm.yaml:1-13]()

### Optimization Parameters

| Parameter | Type | Purpose | Values |
|-----------|------|---------|--------|
| `fattn` | bool | Enable Triton flash attention implementation | `true`/`false` |
| `base` | int | Base frequency for rotary position embeddings | `10000`, `500000`, `1000000` |
| `distance_scale` | float | Scaling factor for attention distance computation | `1.0` |
| `pin_memory` | bool | Pin memory for faster GPU transfers | `true`/`false` |
| `async_global_stream` | bool | Enable asynchronous global attention computation | `true`/`false` |

**Sources:** [config/mistral-inf-llm-fattn.yaml:11-15](), [config/llama-3-inf-llm.yaml:12-13]()

### Global Processing Parameters

| Parameter | Type | Purpose | Values |
|-----------|------|---------|--------|
| `max_len` | int | Maximum input length to process | `2147483647` (max int32) |
| `chunk_size` | int | Size of chunks for processing long inputs | `2048`, `8192` |
| `conv_type` | string | Conversation format for chat interface | `minicpm`, `qwen`, `mistral-inst`, `llama-3-inst` |

**Sources:** [config/minicpm-inf-llm.yaml:15-17](), [config/qwen-inf-llm.yaml:15-17](), [config/mistral-inf-llm.yaml:15-17](), [config/llama-3-inf-llm.yaml:15-17]()

## Model-Specific Configuration Differences

### Memory and Context Settings

```mermaid
graph TB
    subgraph "MiniCPM Configuration"
        MINI_LOCAL["n_local: 2048"]
        MINI_CHUNK["chunk_size: 8192"]
        MINI_BASE["base: 10000"]
        MINI_CONV["conv_type: minicpm"]
    end
    
    subgraph "Qwen Configuration"  
        QWEN_LOCAL["n_local: 4096"]
        QWEN_CHUNK["chunk_size: 2048"]
        QWEN_BASE["base: 1000000"]
        QWEN_CONV["conv_type: qwen"]
    end
    
    subgraph "Mistral Configuration"
        MISTRAL_LOCAL["n_local: 4096"] 
        MISTRAL_CHUNK["chunk_size: 8192"]
        MISTRAL_BASE["base: 1000000"]
        MISTRAL_CONV["conv_type: mistral-inst"]
    end
    
    subgraph "LLaMA-3 Configuration"
        LLAMA_LOCAL["n_local: 4096"]
        LLAMA_CHUNK["chunk_size: 8192"] 
        LLAMA_BASE["base: 500000"]
        LLAMA_CONV["conv_type: llama-3-inst"]
    end
    
    subgraph "Design Rationale"
        MEMORY["Memory Efficiency"]
        ROPE["RoPE Compatibility"]
        FORMAT["Chat Format"]
    end
    
    MINI_LOCAL --> MEMORY
    QWEN_CHUNK --> MEMORY
    MINI_BASE --> ROPE
    QWEN_BASE --> ROPE
    LLAMA_BASE --> ROPE
    MINI_CONV --> FORMAT
    QWEN_CONV --> FORMAT
```

**Sources:** [config/minicpm-inf-llm.yaml:6,16-17](), [config/qwen-inf-llm.yaml:6,16-17](), [config/mistral-inf-llm.yaml:6,16-17](), [config/llama-3-inf-llm.yaml:7,16-17]()

### Key Configuration Differences

| Model | Local Context | Chunk Size | RoPE Base | Reasoning |
|-------|---------------|------------|-----------|-----------|
| MiniCPM | 2048 | 8192 | 10000 | Smaller model, conservative memory usage |
| Qwen | 4096 | 2048 | 1000000 | Balanced performance, smaller processing chunks |
| Mistral | 4096 | 8192 | 1000000 | Standard configuration for 7B models |
| LLaMA-3 | 4096 | 8192 | 500000 | Optimized for LLaMA-3's architecture |

**Sources:** [config/minicpm-inf-llm.yaml:6,12,16](), [config/qwen-inf-llm.yaml:6,12,16](), [config/mistral-inf-llm.yaml:6,12,16](), [config/llama-3-inf-llm.yaml:7,12,16]()

## Flash Attention Configuration

The `mistral-inf-llm-fattn.yaml` configuration demonstrates advanced optimization settings:

```yaml
fattn: true
pin_memory: true  
async_global_stream: true
```

These parameters enable:
- **`fattn: true`**: Activates Triton-based flash attention kernels for improved performance
- **`pin_memory: true`**: Pins memory allocations for faster CPU-GPU transfers
- **`async_global_stream: true`**: Enables asynchronous computation of global attention streams

**Sources:** [config/mistral-inf-llm-fattn.yaml:11,14-15]()

## Configuration Usage Patterns

### Loading Configurations

Configurations are typically loaded and used in the following components:

1. **Chat Interface**: Loads model configurations to initialize InfLLM-enhanced models
2. **Benchmark Pipeline**: Uses configurations to ensure consistent model setup across evaluations  
3. **Model Patching**: Applies configuration parameters when patching HuggingFace models

### Parameter Validation

The configuration system validates:
- Model path accessibility and compatibility
- Memory parameter feasibility given hardware constraints
- RoPE base compatibility with model architecture
- Chunk size alignment with model's maximum context length

**Sources:** All configuration files demonstrate these usage patterns through their consistent structure and parameter ranges.

---

# Page: Dataset Configurations

# Dataset Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/config/dataset2maxlen.json](benchmark/config/dataset2maxlen.json)
- [benchmark/config/dataset2prompt.json](benchmark/config/dataset2prompt.json)
- [benchmark/download.py](benchmark/download.py)

</details>



This document covers the configuration files that define how benchmark datasets are processed and evaluated within the InfLLM benchmarking system. These configurations specify prompt templates, output length limits, and evaluation parameters for different long-context tasks across LongBench and InfiniteBench datasets.

For information about model-specific configurations, see [Model Configurations](#7.1). For details about the evaluation pipeline that uses these configurations, see [Prediction Pipeline](#6.1).

## Configuration System Overview

The dataset configuration system provides standardized interfaces for evaluating models across diverse long-context tasks. The system uses two primary configuration files that work together to control evaluation behavior:

```mermaid
graph TD
    subgraph "Configuration Files"
        PROMPT["dataset2prompt.json<br/>Prompt Templates"]
        MAXLEN["dataset2maxlen.json<br/>Output Length Limits"]
    end
    
    subgraph "Dataset Categories"
        QA["Question Answering<br/>narrativeqa, qasper, hotpotqa"]
        SUMM["Summarization<br/>gov_report, qmsum, multi_news"]
        CODE["Code Tasks<br/>lcc, repobench-p, code_run"]
        NEEDLE["Needle in Haystack<br/>passkey, kv_retrieval"]
        MATH["Mathematical Tasks<br/>math_find, math_calc"]
    end
    
    subgraph "Evaluation Pipeline"
        PRED["pred.py<br/>Prediction Generation"]
        EVAL["eval.py<br/>Score Calculation"]
    end
    
    PROMPT --> PRED
    MAXLEN --> PRED
    
    QA --> PROMPT
    SUMM --> PROMPT
    CODE --> PROMPT
    NEEDLE --> PROMPT
    MATH --> PROMPT
    
    QA --> MAXLEN
    SUMM --> MAXLEN
    CODE --> MAXLEN
    NEEDLE --> MAXLEN
    MATH --> MAXLEN
    
    PRED --> EVAL
```

**Sources**: [benchmark/config/dataset2prompt.json:1-38](), [benchmark/config/dataset2maxlen.json:1-36](), [benchmark/download.py:3-5]()

## Prompt Template Configuration

The `dataset2prompt.json` file defines task-specific prompt templates that format input context and questions for each dataset. These templates ensure consistent evaluation across different models and implement dataset-specific instructions.

### Prompt Template Structure

Each prompt template contains placeholders that are dynamically replaced during evaluation:

| Placeholder | Purpose | Example Usage |
|-------------|---------|---------------|
| `{context}` | Long input document or passage | Article text, code repository, conversation history |
| `{input}` | Task-specific question or instruction | "What is the main theme?", "Summarize this text" |
| `{question}` | Alternative question placeholder | Used in longbook tasks |
| `{key}` | Key for key-value retrieval tasks | JSON key to extract |
| `{func}`, `{func_call}` | Function names for code execution | Python function references |

```mermaid
graph LR
    subgraph "Template Processing"
        RAW["Raw Template<br/>with Placeholders"]
        REPLACE["String Replacement<br/>format() operation"]
        FINAL["Final Prompt<br/>Ready for Model"]
    end
    
    subgraph "Data Sources"
        DATASET["Dataset Instance<br/>context + input"]
        SPECIAL["Special Fields<br/>question, key, func"]
    end
    
    RAW --> REPLACE
    DATASET --> REPLACE
    SPECIAL --> REPLACE
    REPLACE --> FINAL
    
    subgraph "Example Templates"
        QA_TEMPLATE["narrativeqa:<br/>Story: {context}<br/>Question: {input}"]
        CODE_TEMPLATE["code_run:<br/>Functions: {context}<br/>Return value of {func_call}"]
        NEEDLE_TEMPLATE["passkey:<br/>Hidden info in text<br/>{context}<br/>{input}"]
    end
    
    FINAL --> QA_TEMPLATE
    FINAL --> CODE_TEMPLATE
    FINAL --> NEEDLE_TEMPLATE
```

**Sources**: [benchmark/config/dataset2prompt.json:1-38]()

### Multilingual Support

The configuration system supports both English and Chinese evaluation through language-specific prompt templates:

| Dataset | Language | Key Characteristics |
|---------|----------|-------------------|
| `multifieldqa_en` | English | "Read the following text and answer briefly" |
| `multifieldqa_zh` | Chinese | "阅读以下文字并用中文简短回答" |
| `passage_retrieval_en` | English | "Here are 30 paragraphs from Wikipedia" |
| `passage_retrieval_zh` | Chinese | "以下是若干段落文字" |
| `longbook_qa_chn` | Chinese | "请根据以下书籍回答我的问题" |

**Sources**: [benchmark/config/dataset2prompt.json:4-5](), [benchmark/config/dataset2prompt.json:19-20](), [benchmark/config/dataset2prompt.json:32]()

## Output Length Configuration

The `dataset2maxlen.json` file specifies maximum output token limits for each dataset, ensuring appropriate response lengths for different task types while preventing excessive generation costs.

### Length Categories

```mermaid
graph TD
    subgraph "Short Responses (32-64 tokens)"
        SHORT["hotpotqa: 32<br/>2wikimqa: 32<br/>musique: 32<br/>triviaqa: 32"]
    end
    
    subgraph "Medium Responses (100-128 tokens)"
        MEDIUM["narrativeqa: 128<br/>qasper: 128<br/>samsum: 128<br/>kv_retrieval: 100"]
    end
    
    subgraph "Long Responses (512+ tokens)"
        LONG["gov_report: 512<br/>qmsum: 512<br/>multi_news: 512<br/>longbook_sum_eng: 1536"]
    end
    
    subgraph "Special Cases"
        EXTREME["math_calc: 64000<br/>Very long mathematical<br/>computations"]
    end
    
    SHORT --> MEDIUM
    MEDIUM --> LONG
    LONG --> EXTREME
```

**Sources**: [benchmark/config/dataset2maxlen.json:1-36]()

### Task-Specific Length Rationale

| Task Type | Typical Length | Reasoning |
|-----------|----------------|-----------|
| Factual QA | 32 tokens | Single phrase or short sentence answers |
| Reading Comprehension | 64-128 tokens | Detailed but concise explanations |
| Summarization | 512-1536 tokens | Comprehensive summaries of long documents |
| Mathematical Computation | 64000 tokens | Step-by-step calculation processes |
| Code Completion | 64 tokens | Single line or small code block |

**Sources**: [benchmark/config/dataset2maxlen.json:10-12](), [benchmark/config/dataset2maxlen.json:32](), [benchmark/config/dataset2maxlen.json:21-22]()

## Dataset Categories and Applications

The configuration system supports multiple categories of long-context evaluation tasks, each with specialized prompt templates and length requirements.

### LongBench Datasets

```mermaid
graph TB
    subgraph "Reading Comprehension"
        NARRATIVE["narrativeqa<br/>Story understanding"]
        QASPER["qasper<br/>Scientific papers"]
        MULTIQA["multifieldqa_*<br/>Multi-domain QA"]
    end
    
    subgraph "Multi-hop Reasoning"
        HOTPOT["hotpotqa<br/>Multi-hop questions"]
        WIKI2["2wikimqa<br/>Wikipedia reasoning"]
        MUSIQUE["musique<br/>Complex reasoning"]
    end
    
    subgraph "Summarization Tasks"
        GOVREPORT["gov_report<br/>Government documents"]
        QMSUM["qmsum<br/>Meeting transcripts"]
        MULTINEWS["multi_news<br/>News articles"]
        VCSUM["vcsum<br/>Chinese meetings"]
    end
    
    subgraph "Classification and Retrieval"
        TREC["trec<br/>Question classification"]
        PASSAGE["passage_*<br/>Passage retrieval"]
        LCC["lcc<br/>Code completion"]
    end
```

**Sources**: [benchmark/download.py:3-5](), [benchmark/config/dataset2prompt.json:2-22]()

### InfiniteBench Datasets

InfiniteBench introduces more challenging tasks that test specific capabilities at extreme lengths:

| Dataset | Challenge Type | Prompt Strategy |
|---------|----------------|-----------------|
| `passkey` | Information retrieval | "Important info hidden inside irrelevant text" |
| `number_string` | Pattern recognition | Find specific patterns in noise |
| `kv_retrieval` | Key-value lookup | Extract JSON values by key |
| `longbook_*` | Book comprehension | Multi-format book understanding |
| `math_calc` | Mathematical reasoning | Step-by-step calculations |
| `code_run` | Code execution | Trace program execution |
| `longdialogue_qa_eng` | Dialogue understanding | Character identification |

**Sources**: [benchmark/config/dataset2prompt.json:24-37](), [benchmark/config/dataset2maxlen.json:24-35]()

## Integration with Evaluation Pipeline

The dataset configurations are consumed by the evaluation pipeline to ensure consistent and standardized benchmarking across all supported models and datasets.

```mermaid
graph LR
    subgraph "Configuration Loading"
        LOAD_PROMPT["Load dataset2prompt.json<br/>Parse templates"]
        LOAD_MAXLEN["Load dataset2maxlen.json<br/>Parse length limits"]
    end
    
    subgraph "Runtime Processing"
        FORMAT["Template Formatting<br/>Replace placeholders"]
        GENERATE["Model Generation<br/>Apply max_length limit"]
        TRUNCATE["Output Truncation<br/>Enforce length bounds"]
    end
    
    subgraph "Evaluation Components"
        PRED_PY["pred.py<br/>Uses both configs"]
        EVAL_PY["eval.py<br/>Task-specific scoring"]
    end
    
    LOAD_PROMPT --> FORMAT
    LOAD_MAXLEN --> GENERATE
    FORMAT --> GENERATE
    GENERATE --> TRUNCATE
    
    FORMAT --> PRED_PY
    TRUNCATE --> PRED_PY
    PRED_PY --> EVAL_PY
```

**Sources**: [benchmark/config/dataset2prompt.json:1-38](), [benchmark/config/dataset2maxlen.json:1-36]()

The configuration system ensures that InfLLM models are evaluated consistently across diverse long-context tasks, enabling fair comparison with baseline models and comprehensive assessment of infinite-length context capabilities.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [inf_llm/attention/dot_production_attention/base.py](inf_llm/attention/dot_production_attention/base.py)

</details>



This document provides technical guidance for developers who want to understand, extend, or contribute to the InfLLM codebase. It covers the internal architecture, key extension points, and development patterns used throughout the system.

For detailed information about specific components, see [Core System Architecture](#2). For user-facing interfaces and configuration, see [User Interfaces](#5) and [Configuration and Setup](#7).

## Code Organization and Architecture

InfLLM follows a modular architecture with clear separation of concerns. The codebase is organized around three main subsystems: attention mechanisms, model integration, and evaluation infrastructure.

### Core Module Structure

```mermaid
graph TB
    subgraph "inf_llm/"
        subgraph "attention/"
            ATT_BASE["dot_production_attention/base.py<br/>MultiStageDotProductionAttention"]
            ATT_TORCH["dot_production_attention/pytorch.py<br/>PyTorchDotProductionAttention"]
            ATT_TRITON["dot_production_attention/triton_fused.py<br/>TritonDotProductionAttention"]
            ATT_INF["infinite_lm.py<br/>infinite_lm_forward"]
            ATT_STREAM["stream_llm.py<br/>stream_llm_forward"]
            ATT_MAIN["inf_llm.py<br/>inf_llm_forward"]
        end
        
        subgraph "core/"
            CONTEXT["context_manager.py<br/>ContextManager"]
            PATCH["patch.py<br/>patch_hf"]
            ROPE["rope.py<br/>yarn_get_mscale"]
            UTILS["attention_utils.py<br/>repeat_kv"]
        end
        
        subgraph "utils/"
            CHAT["chat.py<br/>main"]
        end
    end
    
    subgraph "benchmark/"
        PRED["pred.py<br/>main"]
        EVAL["eval.py<br/>get_score"]
        MERGE["merge.py<br/>main"]
    end
    
    subgraph "configs/"
        MODEL_CONFIGS["*.yaml<br/>Model Configurations"]
        DATA_CONFIGS["dataset2*.json<br/>Dataset Configurations"]
    end
    
    ATT_BASE --> ATT_TORCH
    ATT_BASE --> ATT_TRITON
    CONTEXT --> ATT_INF
    CONTEXT --> ATT_STREAM
    CONTEXT --> ATT_MAIN
    PATCH --> CONTEXT
    ROPE --> PATCH
    UTILS --> ATT_INF
```

Sources: [inf_llm/attention/dot_production_attention/base.py:1-31]()

### Key Interfaces and Base Classes

The system defines several key interfaces that enable extensibility and modularity. Understanding these base classes is crucial for extending InfLLM functionality.

```mermaid
graph TB
    subgraph "Base Classes"
        MULTI_STAGE["MultiStageDotProductionAttention<br/>base.py:3-31"]
        MULTI_STAGE_METHODS["Methods:<br/>append()<br/>get_result()"]
    end
    
    subgraph "Concrete Implementations"
        PYTORCH_IMPL["PyTorchDotProductionAttention<br/>pytorch.py"]
        TRITON_IMPL["TritonDotProductionAttention<br/>triton_fused.py"]
    end
    
    subgraph "High-Level Attention Functions"
        INF_LLM_FORWARD["inf_llm_forward()<br/>inf_llm.py"]
        INFINITE_LM_FORWARD["infinite_lm_forward()<br/>infinite_lm.py"]
        STREAM_LLM_FORWARD["stream_llm_forward()<br/>stream_llm.py"]
    end
    
    subgraph "Core Services"
        CONTEXT_MANAGER["ContextManager<br/>context_manager.py"]
        PATCH_FUNCTION["patch_hf()<br/>patch.py"]
    end
    
    MULTI_STAGE --> PYTORCH_IMPL
    MULTI_STAGE --> TRITON_IMPL
    
    PYTORCH_IMPL --> INF_LLM_FORWARD
    TRITON_IMPL --> INF_LLM_FORWARD
    
    CONTEXT_MANAGER --> INF_LLM_FORWARD
    CONTEXT_MANAGER --> INFINITE_LM_FORWARD
    CONTEXT_MANAGER --> STREAM_LLM_FORWARD
    
    PATCH_FUNCTION --> CONTEXT_MANAGER
```

Sources: [inf_llm/attention/dot_production_attention/base.py:3-31]()

## Core Extension Points

### Adding New Attention Mechanisms

To implement a new attention mechanism, you need to understand the `MultiStageDotProductionAttention` base class interface:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize attention state | `q_shape`, `dtype`, `device` |
| `append` | Process attention stage | `q`, `k`, `v`, `sliding_window`, `complement_sliding_window`, `end`, `get_score` |
| `get_result` | Return final attention output | None |

The base class provides the following state management:

- `self.ret`: Accumulated attention results tensor initialized to zeros [inf_llm/attention/dot_production_attention/base.py:14-16]()
- `self.score_list`: List for storing attention scores [inf_llm/attention/dot_production_attention/base.py:17]()
- `self.end`: Boolean flag for processing completion [inf_llm/attention/dot_production_attention/base.py:13]()

#### Implementation Pattern

```mermaid
graph LR
    subgraph "Attention Implementation Flow"
        INIT["Initialize<br/>MultiStageDotProductionAttention"]
        APPEND_LOOP["Loop: append()<br/>for each stage"]
        ACCUMULATE["Accumulate results<br/>in self.ret"]
        GET_RESULT["get_result()<br/>return final output"]
    end
    
    INIT --> APPEND_LOOP
    APPEND_LOOP --> ACCUMULATE
    ACCUMULATE --> APPEND_LOOP
    APPEND_LOOP --> GET_RESULT
```

Sources: [inf_llm/attention/dot_production_attention/base.py:19-26](), [inf_llm/attention/dot_production_attention/base.py:29-30]()

### Model Integration Points

InfLLM uses a patching system to integrate with existing HuggingFace models. The key integration points are:

1. **Model Detection**: Identify model type and architecture
2. **Attention Layer Replacement**: Replace forward methods with InfLLM variants
3. **RoPE Integration**: Custom rotary position embeddings for infinite context
4. **Context Manager Setup**: Initialize memory management for the model

### Benchmarking Extension Points

The evaluation system supports extension through several mechanisms:

| Component | Extension Point | Purpose |
|-----------|----------------|---------|
| Dataset Support | `dataset2prompt.json` | Add new prompt templates |
| Length Limits | `dataset2maxlen.json` | Configure maximum sequence lengths |
| Evaluation Metrics | `eval.py` scoring functions | Add custom scoring logic |
| Model Configurations | YAML config files | Add support for new models |

## Development Workflow

### Setting Up Development Environment

1. **Repository Structure**: The codebase follows Python package conventions with `inf_llm/` as the main package
2. **Dependencies**: Core dependencies include PyTorch, HuggingFace Transformers, and optional Triton for GPU acceleration
3. **Ignored Files**: The `.gitignore` excludes Python cache files, JSONL data files, and benchmark data [.gitignore:1-3]()

### Testing and Validation

Development should follow these validation patterns:

```mermaid
graph TD
    subgraph "Validation Pipeline"
        UNIT_TESTS["Unit Tests<br/>Individual Components"]
        INTEGRATION_TESTS["Integration Tests<br/>Attention Mechanisms"]
        BENCHMARK_TESTS["Benchmark Tests<br/>LongBench/InfiniteBench"]
        PERFORMANCE_TESTS["Performance Tests<br/>Memory and Speed"]
    end
    
    subgraph "Test Targets"
        ATTENTION_IMPL["Attention Implementations<br/>PyTorch vs Triton"]
        CONTEXT_MGMT["Context Management<br/>Memory Efficiency"]
        MODEL_PATCH["Model Patching<br/>HuggingFace Compatibility"]
        EVAL_METRICS["Evaluation Metrics<br/>Score Accuracy"]
    end
    
    UNIT_TESTS --> ATTENTION_IMPL
    UNIT_TESTS --> CONTEXT_MGMT
    INTEGRATION_TESTS --> MODEL_PATCH
    BENCHMARK_TESTS --> EVAL_METRICS
    PERFORMANCE_TESTS --> ATTENTION_IMPL
    PERFORMANCE_TESTS --> CONTEXT_MGMT
```

### Code Style and Patterns

1. **Base Classes**: Use abstract base classes for extensible components like attention mechanisms
2. **Configuration**: Use YAML files for model configurations and JSON for dataset parameters
3. **Error Handling**: Implement proper exception handling for memory management and GPU operations
4. **Documentation**: Include docstrings for public APIs and complex algorithms

Sources: [inf_llm/attention/dot_production_attention/base.py:1-31](), [.gitignore:1-3]()

## Best Practices for Extension

### Memory Management

When extending InfLLM, pay special attention to memory management patterns:

- Use the `ContextManager` for all memory-intensive operations
- Implement proper cleanup in attention mechanisms
- Consider GPU memory constraints when adding new features

### Performance Considerations

- Prefer Triton implementations for GPU-intensive operations
- Use PyTorch fallbacks for compatibility
- Profile memory usage with long sequences during development
- Test with multiple GPU configurations

### Integration Testing

Always test extensions with:

- Multiple model architectures (LLaMA, Mistral, Qwen, MiniCPM)
- Various sequence lengths including edge cases
- Both single and multi-GPU configurations
- Standard benchmark datasets for regression testing

Sources: [inf_llm/attention/dot_production_attention/base.py:3-31]()

---

# Page: Architecture Internals

# Architecture Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/__init__.py](inf_llm/attention/dot_production_attention/__init__.py)
- [inf_llm/attention/dot_production_attention/base.py](inf_llm/attention/dot_production_attention/base.py)

</details>



This page covers the low-level implementation details of InfLLM's core base classes and internal APIs. It focuses on the foundational architecture that underlies the attention mechanisms, including abstract base classes, factory patterns, and extension interfaces.

For information about the specific attention implementations that build on these base classes, see [Dot Product Attention Implementations](#3.3). For details about the higher-level attention mechanisms, see [Infinite LM Attention](#3.1) and [Stream LM Attention](#3.2).

## Base Class Architecture

The foundation of InfLLM's attention system is built around an abstract base class design that enables pluggable implementations while maintaining a consistent interface.

### MultiStageDotProductionAttention Base Class

The core abstraction is the `MultiStageDotProductionAttention` class, which defines the interface for all multi-stage attention computations in InfLLM.

#### Base Class Structure Diagram

```mermaid
classDiagram
    class MultiStageDotProductionAttention {
        +q_shape: torch.Size
        +dtype: torch.dtype
        +device: torch.device
        +end: bool
        +ret: torch.Tensor
        +score_list: list
        
        +__init__(q_shape, dtype, device)
        +append(q, k, v, sliding_window, complement_sliding_window, end, get_score) NotImplementedError
        +get_result() tuple[torch.Tensor, list]
    }
    
    class TritonMultiStageDotProductionAttention {
        +append(q, k, v, sliding_window, complement_sliding_window, end, get_score)
    }
    
    class TorchMultiStageDotProductionAttention {
        +append(q, k, v, sliding_window, complement_sliding_window, end, get_score)
    }
    
    MultiStageDotProductionAttention <|-- TritonMultiStageDotProductionAttention
    MultiStageDotProductionAttention <|-- TorchMultiStageDotProductionAttention
```

The base class establishes several key components:

| Component | Purpose | Type |
|-----------|---------|------|
| `q_shape` | Query tensor shape for result allocation | `torch.Size` |
| `dtype` | Data type for computations | `torch.dtype` |
| `device` | Target device for tensors | `torch.device` |
| `ret` | Accumulated attention result | `torch.Tensor` |
| `score_list` | Optional attention scores storage | `list` |
| `end` | Computation completion flag | `bool` |

The initialization pattern [inf_llm/attention/dot_production_attention/base.py:4-17]() pre-allocates the result tensor `ret` with zeros, ensuring memory efficiency and consistent output shapes across all implementations.

**Sources:** [inf_llm/attention/dot_production_attention/base.py:1-31]()

## Implementation Selection Pattern

InfLLM uses a factory pattern to dynamically select between different attention implementations based on availability and performance requirements.

### Factory Function Architecture

```mermaid
flowchart TD
    Start["get_multi_stage_dot_production_attention(flash_attn)"] --> CheckFlash{"flash_attn == True?"}
    
    CheckFlash -->|Yes| TryTriton["Try import TritonMultiStageDotProductionAttention"]
    CheckFlash -->|No| UseTorc["Raise UseTorch Exception"]
    
    TryTriton --> TritonSuccess{"Import Success?"}
    UseTorc --> TorchFallback["Import TorchMultiStageDotProductionAttention"]
    
    TritonSuccess -->|Yes| ReturnTriton["Return (TritonMultiStageDotProductionAttention, True)"]
    TritonSuccess -->|No| HandleError["Handle ImportError"]
    
    HandleError --> WarnOnce["Warn once about triton failure"]
    WarnOnce --> TorchFallback
    
    TorchFallback --> ReturnTorch["Return (TorchMultiStageDotProductionAttention, False)"]
```

The factory function `get_multi_stage_dot_production_attention` [inf_llm/attention/dot_production_attention/__init__.py:4-26]() implements a sophisticated fallback mechanism:

1. **Triton Path**: When `flash_attn=True`, attempts to import the high-performance Triton implementation
2. **Fallback Logic**: On import failure, automatically falls back to PyTorch implementation with a one-time warning
3. **Return Values**: Returns both the selected class and a boolean indicating whether flash attention was successfully enabled

### Exception Handling Strategy

The implementation uses a custom exception class `UseTorch` [inf_llm/attention/dot_production_attention/__init__.py:5-6]() to distinguish between intentional fallback and import errors. This allows the system to:

- Provide informative warnings only for genuine import failures
- Suppress redundant warnings through the `warn` flag mechanism [inf_llm/attention/dot_production_attention/__init__.py:18-21]()
- Maintain consistent behavior regardless of the underlying cause

**Sources:** [inf_llm/attention/dot_production_attention/__init__.py:1-30]()

## Interface Design

The abstract interface defined by `MultiStageDotProductionAttention` provides a streaming API for incremental attention computation.

### Method Interface Specification

#### append Method Signature

The core method `append` [inf_llm/attention/dot_production_attention/base.py:19-26]() accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `q` | `torch.Tensor` | Query tensor for current computation |
| `k` | `torch.Tensor` | Key tensor for current computation |
| `v` | `torch.Tensor` | Value tensor for current computation |
| `sliding_window` | `Optional[int]` | Window size for local attention |
| `complement_sliding_window` | `bool` | Whether to complement the sliding window |
| `end` | `bool` | Signals final computation stage |
| `get_score` | `bool` | Whether to collect attention scores |

#### Result Retrieval Pattern

The `get_result` method [inf_llm/attention/dot_production_attention/base.py:29-30]() returns a tuple containing:
1. The accumulated attention result tensor
2. A list of attention scores (if requested)

This design enables:
- **Incremental Processing**: Attention can be computed in multiple stages
- **Memory Efficiency**: Results accumulate in pre-allocated tensors
- **Optional Diagnostics**: Attention scores can be collected when needed

### State Management

The base class maintains computation state through:

- **Accumulator Tensor**: `self.ret` stores the running attention result
- **Score Collection**: `self.score_list` optionally captures intermediate scores
- **Completion Tracking**: `self.end` flag indicates computation status

**Sources:** [inf_llm/attention/dot_production_attention/base.py:14-17](), [inf_llm/attention/dot_production_attention/base.py:19-30]()

## Extension Points

The architecture provides clear extension points for implementing custom attention mechanisms while maintaining compatibility with the InfLLM system.

### Implementation Requirements

Custom attention implementations must:

1. **Inherit from Base**: Extend `MultiStageDotProductionAttention`
2. **Implement append**: Provide concrete implementation of the abstract `append` method
3. **Maintain State**: Properly update `self.ret` and optionally `self.score_list`
4. **Handle Parameters**: Support all interface parameters, even if unused

### Integration with Factory

New implementations can be integrated into the selection mechanism by:

1. Adding import logic to the factory function
2. Implementing appropriate exception handling
3. Providing capability detection for automatic selection

This extensible design allows InfLLM to support additional optimized implementations (e.g., specialized hardware accelerators) without modifying existing code.

**Sources:** [inf_llm/attention/dot_production_attention/base.py:26](), [inf_llm/attention/dot_production_attention/__init__.py:8-24]()