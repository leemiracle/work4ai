<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page Context Management for LLMs · fetched 2026-11-16 -->

# Context Management for LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aios/__init__.py](aios/__init__.py)
- [aios/context/__init__.py](aios/context/__init__.py)
- [aios/context/base.py](aios/context/base.py)
- [aios/context/simple_context.py](aios/context/simple_context.py)

</details>



## Overview

The Context Management system in AIOS enables **interruption and resumption** of LLM generation requests. This is critical for implementing fair scheduling policies (particularly Round Robin) where multiple agents share LLM resources and each request is given a fixed time slice.

The `SimpleContextManager` allows LLM generations to be paused mid-stream when a time limit is reached, with their state saved for later resumption. This ensures responsive multi-agent execution without requiring requests to fully complete before the next agent gets access.

**Scope**: This page covers the context management subsystem for LLM requests. For general LLM configuration and backend setup, see [LLM Backends](#3.1.1). For routing strategies, see [Routing Strategies](#3.1.2). For scheduler implementation details, see [Scheduler](#2.3).

**Sources**: [aios/context/simple_context.py:1-44]() | [aios/context/base.py:1-23]()

## Architecture Overview

The context management system bridges the gap between the scheduler's time-slicing logic and the LLM's generation loop.

```mermaid
graph TB
    subgraph "Natural Language Space (Input)"
        UserQuery["Agent Request<br/>'messages': List[Dict]"]
    end

    subgraph "Code Entity Space (Kernel)"
        RRScheduler["RRScheduler<br/>(aios/scheduler/rr_scheduler.py)"]
        LLMAdapter["LLMAdapter<br/>(aios/llm_core/adapter.py)"]
        
        subgraph "Context Management Core"
            BaseCM["BaseContextManager<br/>(aios/context/base.py)"]
            SimpleCM["SimpleContextManager<br/>(aios/context/simple_context.py)"]
            CtxDict["context_dict: Dict[pid, Any]"]
        end
        
        subgraph "LLM Backend (HF)"
            HFBackend["HfLocalBackend"]
            Tokenizer["model.tokenizer"]
            KV_Cache["past_key_values"]
        end
    end

    UserQuery --> RRScheduler
    RRScheduler -- "set_time_limit()" --> LLMAdapter
    LLMAdapter -- "generate_response_with_interruption()" --> SimpleCM
    SimpleCM -- "load_context(pid)" --> CtxDict
    SimpleCM -- "generate_with_time_limit_hf()" --> HFBackend
    HFBackend -- "yield tokens" --> SimpleCM
    SimpleCM -- "if time_limit exceeded" --> CtxDict
    SimpleCM -- "save KV_Cache" --> CtxDict

    SimpleCM -- "inherits" --> BaseCM
```

**Sources**: [aios/context/simple_context.py:16-50]() | [aios/context/base.py:6-23]() | [aios/scheduler/rr_scheduler.py:134-143]()

## Core Components

### BaseContextManager
The base class defines the interface and initializes the filesystem path for context persistence (though `SimpleContextManager` currently uses in-memory storage).

*   **`context_dir`**: Defaults to `aios/context/context_restoration` [aios/context/base.py:8-10]().
*   **Stubs**: Defines `start()`, `gen_snapshot()`, `gen_recover()`, and `stop()` [aios/context/base.py:12-23]().

### SimpleContextManager
The primary implementation used by the AIOS kernel. It maintains a `context_dict` to track the state of ongoing generations keyed by process ID (`pid`) [aios/context/simple_context.py:50]().

| Method | Role | Source |
| :--- | :--- | :--- |
| `get_streaming_completion_response` | Wraps LiteLLM/OpenAI calls to enable `stream=True` | [aios/context/simple_context.py:52-114]() |
| `process_completion_streaming_response` | Iterates through stream chunks until `time_limit` is hit | [aios/context/simple_context.py:116-146]() |
| `generate_with_time_limit_hf` | Manages the token loop and KV cache for local HF models | [aios/context/simple_context.py:163-285]() |
| `generate_response_with_interruption` | High-level dispatcher based on model type | [aios/context/simple_context.py:288-407]() |

**Sources**: [aios/context/simple_context.py:16-443]()

## Context Snapshot and Recovery

The system handles two distinct types of context depending on the LLM backend.

### 1. Local HuggingFace Models (Deep State)
For models running via `HfLocalBackend`, the manager performs a "deep" snapshot of the model's internal state.

```mermaid
graph LR
    subgraph "Context Snapshot Data Structure"
        tokens["generated_tokens<br/>(torch.Tensor)"]
        kv["past_key_values<br/>(tuple)"]
        idx["start_idx<br/>(int)"]
        ilen["input_length<br/>(int)"]
    end

    SimpleCM["SimpleContextManager"] -- "Saves to context_dict[pid]" --> tokens
    SimpleCM -- "Saves to context_dict[pid]" --> kv
    
    tokens -- "Restored in" --> HF_Loop["generate_with_time_limit_hf"]
    kv -- "Restored in" --> HF_Loop
```

*   **Recovery**: When a request is resumed, the manager checks `load_context(pid)`. If data exists, it restores the `past_key_values` (KV Cache) and `generated_tokens` to the model [aios/context/simple_context.py:186-194]().
*   **Snapshot**: If `time.time() - start_time > time_limit`, the loop breaks. The current `past_key_values` and generated tokens are stored back into `context_dict` [aios/context/simple_context.py:224-281]().

**Sources**: [aios/context/simple_context.py:163-285]()

### 2. API-Based Models (Shallow State)
For remote models (OpenAI, Anthropic via LiteLLM), the state is "shallow" because the kernel does not have access to the remote KV cache.

*   **Mechanism**: The manager uses streaming responses. It accumulates the string content in `completed_response` [aios/context/simple_context.py:134-140]().
*   **Interruption**: If the time limit is reached before the stream ends, `finished` is set to `False` [aios/context/simple_context.py:143-144]().
*   **Storage**: The accumulated string is stored in `context_dict[str(pid)]` [aios/context/simple_context.py:402-406]().

**Sources**: [aios/context/simple_context.py:116-146]() | [aios/context/simple_context.py:380-407]()

## Data Flow: Time-Sliced Generation

The following diagram illustrates how the `RRScheduler` and `SimpleContextManager` interact during a single time slice.

```mermaid
sequenceDiagram
    participant S as RRScheduler
    participant A as LLMAdapter
    participant CM as SimpleContextManager
    participant M as LLM Backend

    S->>A: execute_llm_syscalls(syscall, time_limit=1.0s)
    A->>CM: generate_response_with_interruption(pid, time_limit)
    CM->>CM: load_context(pid)
    
    alt is HuggingFace Model
        CM->>M: generate_with_time_limit_hf()
        loop Token Generation
            M->>CM: next_token
            CM->>CM: check time_limit
            Note over CM: If exceeded, break loop
        end
        CM->>CM: save_context(pid, KV_cache, tokens)
    else is API Model
        CM->>M: get_streaming_completion_response()
        loop Stream Processing
            M->>CM: delta_content
            CM->>CM: check time_limit
        end
        CM->>CM: save_context(pid, partial_string)
    end
    
    CM-->>A: (response, finished=False)
    A-->>S: return status
    S->>S: Re-queue syscall for next slice
```

**Sources**: [aios/context/simple_context.py:288-407]() | [aios/scheduler/rr_scheduler.py:134-143]() | [aios/llm_core/adapter.py:712-734]()

## Implementation Details

### Model Detection
The manager identifies HuggingFace models by checking for the presence of `model` and `tokenizer` attributes on the model object [aios/context/simple_context.py:159-160]().

### Tool Call Handling
Tool calls are currently treated as atomic operations. If `tools` are present in the request, the system disables streaming and ignores the time-slicing interruption mechanism, returning `finished=True` once the tool call is generated [aios/context/simple_context.py:360-378]().

### Context Cleanup
Once a generation is complete (either by reaching `max_tokens` or receiving an EOS token), the `clear_context(pid)` method is called to purge the stored state and free memory [aios/context/simple_context.py:431-443]().

**Sources**: [aios/context/simple_context.py:148-161]() | [aios/context/simple_context.py:360-378]() | [aios/context/simple_context.py:431-443]()

---

