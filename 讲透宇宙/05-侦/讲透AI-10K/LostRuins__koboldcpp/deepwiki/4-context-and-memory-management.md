<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 4 Context and Memory Management · fetched 2026-11-19 -->

# Context and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



This document provides an overview of how context and memory are managed in KoboldCpp, focusing on the `llama_context` orchestration layer [src/llama-context.cpp:87-172]() and the various memory subsystems that support model inference [src/llama-memory.h:44-67](). The memory management system coordinates resource allocation across hardware backends using GGML abstractions.

## Purpose and Scope

Context and memory management in KoboldCpp encompasses:
1. **Context Management**: The `llama_context` class orchestrates model inference, batch processing, and context parameters (`llama_cparams`) [src/llama-context.cpp:87-172]().
2. **Memory Subsystems**: KV cache (`llama_kv_cache`), recurrent memory, and hybrid memory implementations for different architectures [src/llama-kv-cache.h:20-118]().
3. **Batch Processing**: Splitting input batches into micro-batches (`llama_ubatch`) via `llama_batch_allocr` [src/llama-context.cpp:93]().
4. **Backend Integration**: Coordinating memory allocation across CPU and GPU backends using the backend scheduler [src/llama-context.h:64]().
5. **State Persistence**: Saving and loading context state for branching narratives and slot management [src/llama-context.h:150-183]().

This is a PARENT page. For detailed technical information, refer to the child pages:
- [KV Cache Architecture](#4.1)
- [Context Optimization Strategies](#4.2)
- [Batch Processing and Splitting](#4.3)
- [State Serialization](#4.4)

## Context and Memory Architecture Overview

The context and memory architecture centers around `llama_context`, which links model definitions (`llama_model`), context parameters (`llama_cparams`), memory structures (`llama_memory_i`), and batch allocators (`llama_batch_allocr`) [src/llama-context.cpp:87-93]().

```mermaid
graph TD
    subgraph "Context Management Layer"
        llama_context["llama_context<br/>(src/llama-context.cpp)"]
        llama_model["llama_model<br/>(src/llama-model.h)"]
        llama_cparams["llama_cparams<br/>(src/llama-cparams.h)"]
    end
    
    subgraph "Memory Subsystem"
        llama_memory_i["llama_memory_i<br/>(src/llama-memory.h)"]
        llama_kv_cache["llama_kv_cache<br/>(src/llama-kv-cache.h)"]
        llama_kv_cells["llama_kv_cells<br/>(src/llama-kv-cells.h)"]
    end
    
    subgraph "Batch Processing"
        llama_batch_allocr["llama_batch_allocr<br/>(src/llama-batch.h)"]
        llama_ubatch["llama_ubatch<br/>(src/llama-batch.h)"]
        llama_memory_context_i["llama_memory_context_i<br/>(src/llama-memory.h)"]
    end
    
    llama_context --> llama_model
    llama_context --> llama_cparams
    llama_context --> llama_memory_i
    llama_context --> llama_batch_allocr
    
    llama_memory_i --> llama_kv_cache
    llama_kv_cache --> llama_kv_cells
    
    llama_batch_allocr --> llama_ubatch
    llama_memory_i --> llama_memory_context_i
```

Sources:
- [src/llama-context.cpp:87-172]()
- [src/llama-context.h:43-76]()
- [src/llama-memory.h:51-127]()
- [src/llama-kv-cache.h:20-118]()
- [src/llama-kv-cells.h:36-76]()

## Context Management with llama_context

The `llama_context` orchestrates the execution graph and maintains runtime state [src/llama-context.cpp:87-172](). It handles configurations such as thread counts (`n_threads`, `n_threads_batch`), sequence limits (`n_seq_max`), and RoPE scaling parameters [src/llama-context.cpp:103-146]().

### Core Context Components

```mermaid
graph TD
    subgraph "Entity Space: llama_context"
        llama_context["llama_context<br/>(src/llama-context.h:43)"]
        cvec["cvec: unique_ptr&lt;llama_adapter_cvec&gt;<br/>(src/llama-context.cpp:91)"]
        loras["loras: unique_ptr&lt;llama_adapter_loras&gt;<br/>(src/llama-context.cpp:92)"]
        balloc["balloc: unique_ptr&lt;llama_batch_allocr&gt;<br/>(src/llama-context.cpp:93)"]
        cparams["cparams: llama_cparams<br/>(src/llama-context.cpp:103)"]
        
        process_ubatch["process_ubatch()<br/>(src/llama-context.cpp:138)"]
        state_get_size["state_get_size()<br/>(src/llama-context.cpp:151)"]
    end
    
    llama_context --> cvec
    llama_context --> loras
    llama_context --> balloc
    llama_context --> cparams
    llama_context --> process_ubatch
    llama_context --> state_get_size
```

Sources:
- [src/llama-context.h:43-183]()
- [src/llama-context.cpp:87-166]()

## Memory Subsystems

Model memory in KoboldCpp is abstracted via `llama_memory_i`, enabling polymorphic handling of KV caches, recurrent states, and hybrid models [src/llama-memory.h:73-127]().

### KV Cache Architecture
Standard transformer models utilize `llama_kv_cache`, which manages key and value tensor allocations across layers and sequences [src/llama-kv-cache.h:20-118](). Cell metadata is tracked via `llama_kv_cells` to support sequence updates and slicing [src/llama-kv-cells.h:36-76]().

For details on unified vs. per-sequence caching, recurrent memory for Mamba/RWKV, and hybrid variants, see [KV Cache Architecture](#4.1).

Sources:
- [src/llama-kv-cache.h:20-199]()
- [src/llama-kv-cells.h:36-76]()
- [src/llama-memory.h:73-127]()

## Context Optimization Strategies

KoboldCpp implements optimization techniques to handle long contexts efficiently, including sliding window attention, context shifting (`seq_add`), and KV cache pruning (`seq_rm`) [src/llama-memory.h:110-114](). These routines are managed through `llama_memory_i::init_update()` and related interface methods [src/llama-memory.h:96-114]().

For details on SmartContext, ContextShift, FastForward, and branching mechanisms, see [Context Optimization Strategies](#4.2).

Sources:
- [src/llama-memory.h:96-114]()

## Batch Processing and Splitting

Input batches are processed by splitting them into micro-batches (`llama_ubatch`) managed by `llama_batch_allocr` [src/llama-context.cpp:93](). The memory context interface (`llama_memory_context_i`) coordinates iteration over these micro-batches during evaluation [src/llama-memory.h:51-67]().

For details on batch validation, splitting strategies, and micro-batch processing, see [Batch Processing and Splitting](#4.3).

Sources:
- [src/llama-batch.h:15-69]()
- [src/llama-memory.h:51-67]()

## State Serialization

KoboldCpp supports full state serialization, allowing KV cache snapshots and session states to be saved to disk or loaded into memory [src/llama-context.h:150-183](). The `llama_context` exposes methods like `state_save_file()`, `state_load_file()`, and sequence-specific counterparts for slot management [src/llama-context.h:160-183]().

For details on KV cache snapshots, slot APIs, and multiuser state management, see [State Serialization](#4.4).

Sources:
- [src/llama-context.h:150-183]()
- [src/llama-kv-cache.h:149-153]()

---

