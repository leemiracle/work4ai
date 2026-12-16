<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 3 Core Server Architecture · fetched 2026-11-19 -->

# Core Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/entrypoints/http_server.py](python/sglang/srt/entrypoints/http_server.py)
- [python/sglang/srt/managers/detokenizer_manager.py](python/sglang/srt/managers/detokenizer_manager.py)
- [python/sglang/srt/managers/io_struct.py](python/sglang/srt/managers/io_struct.py)
- [python/sglang/srt/managers/multi_tokenizer_mixin.py](python/sglang/srt/managers/multi_tokenizer_mixin.py)
- [python/sglang/srt/managers/scheduler_components/logprob_result_processor.py](python/sglang/srt/managers/scheduler_components/logprob_result_processor.py)
- [python/sglang/srt/managers/scheduler_components/output_streamer.py](python/sglang/srt/managers/scheduler_components/output_streamer.py)
- [python/sglang/srt/managers/tokenizer_control_mixin.py](python/sglang/srt/managers/tokenizer_control_mixin.py)
- [python/sglang/srt/managers/tokenizer_manager.py](python/sglang/srt/managers/tokenizer_manager.py)
- [python/sglang/srt/multimodal/transport/cuda_vmm.py](python/sglang/srt/multimodal/transport/cuda_vmm.py)
- [python/sglang/srt/multimodal/transport/receive_budget.py](python/sglang/srt/multimodal/transport/receive_budget.py)
- [test/registered/unit/managers/test_flat_raw_top_logprobs.py](test/registered/unit/managers/test_flat_raw_top_logprobs.py)
- [test/registered/unit/managers/test_io_struct.py](test/registered/unit/managers/test_io_struct.py)
- [test/registered/unit/managers/test_msgpack_ipc_roundtrip.py](test/registered/unit/managers/test_msgpack_ipc_roundtrip.py)
- [test/registered/unit/managers/test_multi_tokenizer_mixin.py](test/registered/unit/managers/test_multi_tokenizer_mixin.py)
- [test/registered/unit/managers/test_output_streamer_customized_info.py](test/registered/unit/managers/test_output_streamer_customized_info.py)
- [test/registered/unit/managers/test_output_streamer_logprobs.py](test/registered/unit/managers/test_output_streamer_logprobs.py)
- [test/registered/unit/managers/test_tokenizer_manager_rid_cleanup.py](test/registered/unit/managers/test_tokenizer_manager_rid_cleanup.py)
- [test/registered/unit/multimodal/test_cuda_vmm_transport.py](test/registered/unit/multimodal/test_cuda_vmm_transport.py)
- [test/registered/unit/multimodal/test_gpu_feature_transport.py](test/registered/unit/multimodal/test_gpu_feature_transport.py)

</details>



This page describes SGLang's multi-process server architecture, covering key processes, inter-process communication (IPC) mechanisms, and core configuration systems. It provides a high-level view to orient developers on how components interact and collaborate to serve inference requests efficiently.

## Purpose and Scope

SGLang employs a **multi-process architecture** separating tokenization, scheduling, model execution, and detokenization into dedicated processes. This design supports:

- **Avoiding Python GIL contention:** Each major task runs in its own process, allowing independent CPU and GPU utilization [python/sglang/srt/managers/tokenizer_manager.py:14-58]().
- **Asynchronous pipelining:** Tokenization, scheduling, and detokenization proceed concurrently, enabling high throughput [python/sglang/srt/managers/tokenizer_manager.py:14-58]().
- **Fault isolation:** Subprocess watchdogs monitor critical processes to increase resilience [python/sglang/srt/entrypoints/http_server.py:197-200]() [python/sglang/srt/managers/detokenizer_manager.py:137-143]().

The core architecture centers around four primary process types:
1. **HTTP Server + Engine (Main Process):** Handles API requests and manages child process lifecycles [python/sglang/srt/entrypoints/http_server.py:15-18]().
2. **TokenizerManager (Subprocess):** Responsible for tokenizing requests and multimodal input encoding [python/sglang/srt/managers/tokenizer_manager.py:14-14]().
3. **Scheduler (Subprocess):** Manages batching, KV cache memory, and forwards execution to the model runner [python/sglang/srt/managers/scheduler_components/output_streamer.py:88-106]().
4. **DetokenizerManager (Subprocess):** Handles incremental detokenization of model outputs and returns text [python/sglang/srt/managers/detokenizer_manager.py:14-14]().

For detailed architectural explanation of processes and IPC, server configuration, and tokenizer internals, see these child pages:
- [Multi-Process Architecture and IPC](#3.1) — Document the process model, ZMQ IPC channels, and inter-process communication patterns.
- [Server Configuration (ServerArgs)](#3.2) — Document ServerArgs parameters, the arg_groups resolution pipeline, runtime context, and their effects.
- [TokenizerManager and DetokenizerManager](#3.3) — Explain tokenization/detokenization processes, multi-tokenizer support, and template handling.

Sources:
- [python/sglang/srt/managers/tokenizer_manager.py:14-58]()
- [python/sglang/srt/entrypoints/http_server.py:197-200]()
- [python/sglang/srt/managers/detokenizer_manager.py:137-143]()
- [python/sglang/srt/entrypoints/http_server.py:15-18]()
- [python/sglang/srt/managers/scheduler_components/output_streamer.py:88-106]()
- [python/sglang/srt/managers/detokenizer_manager.py:14-14]()

---

## Multi-Process Design Overview

SGLang uses a multiprocess design with asynchronous ZeroMQ (ZMQ) communication channels connecting its core components. Payloads transferred between processes (such as `BaseReq`, `TokenizedGenerateReqInput`, and `BatchStrOutput`) are defined in `io_struct.py` using `msgspec` for high-performance serialization [python/sglang/srt/managers/io_struct.py:14-48]().

### System Components and IPC
Title: "System Components and IPC"
```mermaid
graph TB
    subgraph Main_Process
        HTTP["FastAPI_Server<br/>(http_server.py)"]
        Engine["Engine<br/>(engine.py)"]
    end
    
    subgraph Tokenizer_Process
        TokMgr["TokenizerManager<br/>(tokenizer_manager.py)"]
    end
    
    subgraph Scheduler_Process
        Scheduler["SchedulerOutputStreamer<br/>(output_streamer.py)"]
    end
    
    subgraph Detokenizer_Process
        DetokMgr["DetokenizerManager<br/>(detokenizer_manager.py)"]
    end
    
    subgraph IPC_Channels_ZMQ
        IPC1["scheduler_input_ipc"]
        IPC2["tokenizer_ipc"]
        IPC3["detokenizer_ipc"]
    end
    
    HTTP --> Engine
    Engine --> TokMgr
    TokMgr -- "TokenizedGenerateReqInput" --> IPC1
    IPC1 --> Scheduler
    Scheduler -- "BatchTokenIDOutput" --> IPC3
    IPC3 --> DetokMgr
    DetokMgr --> IPC2
    IPC2 -- "BatchStrOutput" --> TokMgr
```

This diagram bridges natural language roles to code entities:
- `http_server.py` implements API routes and server entrypoints [python/sglang/srt/entrypoints/http_server.py:15-18]().
- `TokenizerManager` (`tokenizer_manager.py`) coordinates request ingestion and tokenization [python/sglang/srt/managers/tokenizer_manager.py:14-14]().
- `SchedulerOutputStreamer` (`output_streamer.py`) pushes batch outputs to IPC sockets [python/sglang/srt/managers/scheduler_components/output_streamer.py:88-106]().
- `DetokenizerManager` (`detokenizer_manager.py`) decodes token IDs back to strings [python/sglang/srt/managers/detokenizer_manager.py:14-14]().

Sources:
- [python/sglang/srt/entrypoints/http_server.py:15-18]()
- [python/sglang/srt/managers/tokenizer_manager.py:14-14]()
- [python/sglang/srt/managers/scheduler_components/output_streamer.py:88-106]()
- [python/sglang/srt/managers/detokenizer_manager.py:14-14]()

### Request Data Structures and IPC Flow
Title: "Request Data Structures and IPC Flow"
```mermaid
graph LR
    subgraph Data_Flow_And_Serialization
        ReqInput["GenerateReqInput<br/>(io_struct.py)"] --> TokMgr["TokenizerManager<br/>(tokenizer_manager.py)"]
        TokMgr --> TokenizedReq["TokenizedGenerateReqInput<br/>(io_struct.py)"]
        TokenizedReq --> Streamer["SchedulerOutputStreamer<br/>(output_streamer.py)"]
        Streamer --> BatchOut["BatchTokenIDOutput<br/>(io_struct.py)"]
        BatchOut --> DetokMgr["DetokenizerManager<br/>(detokenizer_manager.py)"]
    end
```

This diagram associates request data structures defined in `io_struct.py` with the execution managers handling them:
- `GenerateReqInput` represents incoming client requests [python/sglang/srt/managers/io_struct.py:152-152]().
- `TokenizedGenerateReqInput` represents preprocessed inputs sent to the scheduler [python/sglang/srt/managers/io_struct.py:104-104]().
- `BatchTokenIDOutput` represents model generation outputs passed to the detokenizer [python/sglang/srt/managers/io_struct.py:46-46]().

For complete coverage of process lifecycles, ZMQ patterns, and IPC details, see [Multi-Process Architecture and IPC](#3.1).

Sources:
- [python/sglang/srt/managers/io_struct.py:46-46]()
- [python/sglang/srt/managers/io_struct.py:104-104]()
- [python/sglang/srt/managers/io_struct.py:152-152]()

---

## Server Configuration (`ServerArgs`)

SGLang's runtime configuration is centralized in the `ServerArgs` class, which governs parameters controlling scheduling, parallelism, hardware assignment, and IPC port allocations. It coordinates argument parsing and feeds published runtime contexts across processes [python/sglang/srt/server_args.py:207-210]().

For detailed parameter descriptions, resolution logic, and usage in runtime, see [Server Configuration (ServerArgs)](#3.2).

Sources:
- [python/sglang/srt/server_args.py:207-210]()

---

## `TokenizerManager` and `DetokenizerManager`

Tokenization and detokenization are handled by dedicated subprocesses to eliminate GIL bottlenecks and maintain high throughput.

- **TokenizerManager** (`tokenizer_manager.py`) handles text tokenization, multimodal feature extraction, and request state bookkeeping (`rid_to_state`) [python/sglang/srt/managers/tokenizer_manager.py:14-58]().
- **DetokenizerManager** (`detokenizer_manager.py`) manages incremental token decoding, stop-string trimming, and tool call parsing [python/sglang/srt/managers/detokenizer_manager.py:75-136]().
- **Multi-Tokenizer Routing** (`multi_tokenizer_mixin.py`) supports multi-process HTTP workers and socket mapping for distributed frontends [python/sglang/srt/managers/multi_tokenizer_mixin.py:17-40]().

For in-depth coverage of tokenization/detokenization mechanics, multi-tokenizer routing, and template management, please refer to [TokenizerManager and DetokenizerManager](#3.3).

Sources:
- [python/sglang/srt/managers/tokenizer_manager.py:14-58]()
- [python/sglang/srt/managers/detokenizer_manager.py:75-136]()
- [python/sglang/srt/managers/multi_tokenizer_mixin.py:17-40]()

---

# References and Further Reading

- [Multi-Process Architecture and IPC](#3.1)
- [Server Configuration (ServerArgs)](#3.2)
- [TokenizerManager and DetokenizerManager](#3.3)

---

