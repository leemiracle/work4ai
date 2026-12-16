<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 5 C++ Runtime Engine · fetched 2026-11-18 -->

# C++ Runtime Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_ffi/json_ffi_engine.cc](cpp/json_ffi/json_ffi_engine.cc)
- [cpp/multi_gpu/builtin.cc](cpp/multi_gpu/builtin.cc)
- [cpp/multi_gpu/multi_gpu_loader.cc](cpp/multi_gpu/multi_gpu_loader.cc)
- [cpp/serve/config.cc](cpp/serve/config.cc)
- [cpp/serve/config.h](cpp/serve/config.h)
- [cpp/serve/data.cc](cpp/serve/data.cc)
- [cpp/serve/data.h](cpp/serve/data.h)
- [cpp/serve/engine.cc](cpp/serve/engine.cc)
- [cpp/serve/engine.h](cpp/serve/engine.h)
- [cpp/serve/engine_actions/action.h](cpp/serve/engine_actions/action.h)
- [cpp/serve/engine_state.cc](cpp/serve/engine_state.cc)
- [cpp/serve/engine_state.h](cpp/serve/engine_state.h)
- [cpp/serve/event_trace_recorder.cc](cpp/serve/event_trace_recorder.cc)
- [cpp/serve/event_trace_recorder.h](cpp/serve/event_trace_recorder.h)
- [cpp/serve/function_table.cc](cpp/serve/function_table.cc)
- [cpp/serve/function_table.h](cpp/serve/function_table.h)
- [cpp/serve/logit_processor.h](cpp/serve/logit_processor.h)
- [cpp/serve/model.cc](cpp/serve/model.cc)
- [cpp/serve/model.h](cpp/serve/model.h)
- [cpp/serve/prefix_cache.cc](cpp/serve/prefix_cache.cc)
- [cpp/serve/prefix_cache.h](cpp/serve/prefix_cache.h)
- [cpp/serve/radix_tree.cc](cpp/serve/radix_tree.cc)
- [cpp/serve/radix_tree.h](cpp/serve/radix_tree.h)
- [cpp/serve/request.cc](cpp/serve/request.cc)
- [cpp/serve/request.h](cpp/serve/request.h)
- [cpp/serve/request_state.cc](cpp/serve/request_state.cc)
- [cpp/serve/request_state.h](cpp/serve/request_state.h)
- [cpp/serve/threaded_engine.cc](cpp/serve/threaded_engine.cc)
- [cpp/serve/threaded_engine.h](cpp/serve/threaded_engine.h)
- [cpp/tokenizers/streamer.cc](cpp/tokenizers/streamer.cc)
- [cpp/tokenizers/tokenizers.cc](cpp/tokenizers/tokenizers.cc)

</details>



The C++ runtime engine is the core inference execution system in MLC LLM. Implemented primarily in [cpp/serve/](), it provides a high-performance, multi-threaded request serving infrastructure that runs compiled models across various hardware backends. This engine handles request queuing, batching, memory management through paged KV cache, and coordinates distributed multi-GPU execution.

The engine operates on a step-based execution model where each step runs an `EngineAction` (prefill, decode, draft, verify, etc.) on a batch of requests, advancing their generation state and streaming tokens back to callers via a background thread.

## Engine Core Architecture

### Core Component Overview

The engine architecture consists of tightly integrated C++ classes that manage the complete inference lifecycle:

**Title: Core Engine Component Relationships**

```mermaid
graph TB
    JSONFFIEngine["JSONFFIEngine<br/>(cpp/json_ffi/json_ffi_engine.cc)"]
    ThreadedEngine["ThreadedEngine<br/>(cpp/serve/threaded_engine.cc)"]
    EngineImpl["EngineImpl<br/>(cpp/serve/engine.cc)"]
    EngineState["EngineState<br/>(cpp/serve/engine_state.h)"]
    Model["Model / ModelImpl<br/>(cpp/serve/model.h/cc)"]
    FunctionTable["FunctionTable<br/>(cpp/serve/function_table.h/cc)"]
    RequestState["RequestState<br/>(cpp/serve/request_state.h)"]
    EngineAction["EngineAction<br/>(cpp/serve/engine_actions/)"]
    
    JSONFFIEngine --> |"wraps"| ThreadedEngine
    ThreadedEngine --> |"manages thread for"| EngineImpl
    EngineImpl --> |"owns"| EngineState
    EngineImpl --> |"owns Array<Model>"| Model
    EngineImpl --> |"owns Array<EngineAction>"| EngineAction
    EngineState --> |"Map<String, RequestState>"| RequestState
    Model --> |"owns"| FunctionTable
    Model --> |"manages"| KVCache["ObjectRef kv_cache_"]
    FunctionTable --> |"Session sess"| DiscoSession["Disco Session<br/>(multi-GPU)"]
    FunctionTable --> |"Module local_vm"| LocalVM["Local VM<br/>(single GPU)"]
    EngineAction --> |"calls"| Model
    EngineAction --> |"updates"| EngineState
```

Sources: [cpp/serve/engine.cc:343-502](), [cpp/serve/engine_state.h:20-100](), [cpp/serve/model.h:92-220](), [cpp/serve/function_table.h:48-143](), [cpp/json_ffi/json_ffi_engine.cc:21-25]()

### EngineImpl and ThreadedEngine

`EngineImpl` is the primary implementation of the `Engine` interface in [cpp/serve/engine.cc:343](). It is designed to be synchronous per `Step()`, while `ThreadedEngine` [cpp/serve/threaded_engine.cc:40]() wraps it to provide an asynchronous background loop.

| Class | Role |
|-------|------|
| `EngineImpl` | Logic for `AddRequest`, `Step` (one iteration of inference), and `AbortRequest`. |
| `ThreadedEngine` | Manages a background thread that continuously calls `EngineImpl::Step()` and handles an instruction queue for thread-safe request management. |
| `JSONFFIEngine` | Provides a JSON-based FFI layer [cpp/json_ffi/json_ffi_engine.cc:21](), translating OpenAI-style JSON requests into internal `Request` objects. |

For details on model loading and internal request lifecycle, see [Engine Core Architecture](#5.1).

Sources: [cpp/serve/engine.cc:343-502](), [cpp/serve/threaded_engine.cc:40-188](), [cpp/json_ffi/json_ffi_engine.cc:21-137]()

### EngineState and Prefix Cache

`EngineState` [cpp/serve/engine_state.h:20]() tracks all active requests and manages queues. It holds the `PrefixCache`, which enables KV cache reuse across requests with shared prefixes (e.g., system prompts).

```cpp
class EngineStateNode {
  Array<Request> waiting_queue;        // Requests waiting for prefill
  Array<Request> running_queue;        // Requests actively generating
  Map<String, RequestState> request_states;  // ID → state mapping
  PrefixCache prefix_cache;            // Shared prefix caching
  IdManager id_manager;                // Internal sequence ID allocation
};
```

For details on queue management and radix-tree based prefix caching, see [Engine State and Prefix Cache](#5.4).

Sources: [cpp/serve/engine_state.h:20-100](), [cpp/serve/engine.cc:104-147]()

### RequestState Hierarchy

Requests are tracked through a hierarchical state structure to support parallel generation (`n > 1`) and speculative decoding:

**Title: RequestState Hierarchy**

```mermaid
graph TB
    RequestState["RequestState<br/>(request_state.h:276)"]
    RequestStateEntry["RequestStateEntry<br/>(request_state.h:196)"]
    RequestModelState["RequestModelState<br/>(request_state.h:36)"]
    
    RequestState --> |"vector<RequestStateEntry> entries"| RequestStateEntry
    RequestStateEntry --> |"Array<RequestModelState> mstates"| RequestModelState
    RequestModelState --> |"int64_t internal_id"| KVCacheID["KV cache sequence ID"]
```

- **RequestState**: Container for one user request.
- **RequestStateEntry**: Represents one generation path (a single sequence).
- **RequestModelState**: Tracks the state of a sequence on a specific model (e.g., main model vs. draft model).

Sources: [cpp/serve/request_state.h:36-142](), [cpp/serve/request_state.h:196-263](), [cpp/serve/request_state.h:276-294](), [cpp/serve/request_state.cc:22-38]()

## Engine Actions and Request Processing

The engine advances inference through `EngineAction` objects. In each `Step()`, the engine iterates through its actions (e.g., `NewRequestPrefillActionObj`, `BatchDecodeActionObj`) to process the `waiting_queue` and `running_queue`.

| Action | Description |
|--------|-------------|
| `NewRequestPrefill` | Handles initial prompt processing and KV cache allocation. |
| `BatchDecode` | Performs standard incremental decoding for all running requests. |
| `BatchVerify` | Validates proposed tokens in speculative decoding modes. |

For details on the `Step()` lifecycle and preemption logic, see [Engine Actions and Request Processing](#5.2).

Sources: [cpp/serve/engine.cc:745-765](), [cpp/serve/engine_actions/action.h:32-49]()

## Token Sampling and Logit Processing

After a model forward pass (prefill or decode), the engine produces logits. The `LogitProcessor` applies penalties (repetition, frequency) and biases, while the `Sampler` (CPU or GPU-based) selects the next token.

- **LogitProcessor**: Applies `InplaceUpdateLogits` based on `GenerationConfig` [cpp/serve/config.h:117]().
- **GPUSampler**: Uses highly optimized kernels (e.g., FlashInfer) to perform top-p/top-k sampling directly on the GPU.

For details on sampling algorithms and speculative verification, see [Token Sampling and Logit Processing](#5.3).

Sources: [cpp/serve/logit_processor.h](), [cpp/serve/sampler/sampler.h](), [cpp/serve/config.h:117-147]()

## Multi-GPU and Distributed Execution

MLC LLM leverages TVM **Disco** to support multi-GPU execution via Tensor Parallelism (TP) and Pipeline Parallelism (PP).

- **FunctionTable**: Orchestrates calls to either a local TVM VM or a distributed Disco session [cpp/serve/function_table.cc:67]().
- **DRef**: Distributed references allow the engine to manage tensors that are sharded across multiple GPUs.

For details on Disco sessions and multi-GPU loading strategies, see [Multi-GPU and Distributed Execution](#5.5).

Sources: [cpp/serve/function_table.cc:67-153](), [cpp/serve/function_table.h:48-143](), [cpp/serve/model.cc:31-37]()

---

