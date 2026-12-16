<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · page 2 Core System Architecture · fetched 2026-11-22 -->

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

