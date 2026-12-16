<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 4 Request Processing Pipeline · fetched 2026-11-22 -->

# Request Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/kernels/ops/kvcache/pd_dcp_gather.py](python/sglang/kernels/ops/kvcache/pd_dcp_gather.py)
- [python/sglang/srt/arg_groups/fields/disagg.py](python/sglang/srt/arg_groups/fields/disagg.py)
- [python/sglang/srt/disaggregation/base/conn.py](python/sglang/srt/disaggregation/base/conn.py)
- [python/sglang/srt/disaggregation/common/conn.py](python/sglang/srt/disaggregation/common/conn.py)
- [python/sglang/srt/disaggregation/common/dcp_pack.py](python/sglang/srt/disaggregation/common/dcp_pack.py)
- [python/sglang/srt/disaggregation/common/utils.py](python/sglang/srt/disaggregation/common/utils.py)
- [python/sglang/srt/disaggregation/decode.py](python/sglang/srt/disaggregation/decode.py)
- [python/sglang/srt/disaggregation/fake/conn.py](python/sglang/srt/disaggregation/fake/conn.py)
- [python/sglang/srt/disaggregation/mooncake/conn.py](python/sglang/srt/disaggregation/mooncake/conn.py)
- [python/sglang/srt/disaggregation/mori/conn.py](python/sglang/srt/disaggregation/mori/conn.py)
- [python/sglang/srt/disaggregation/nixl/conn.py](python/sglang/srt/disaggregation/nixl/conn.py)
- [python/sglang/srt/disaggregation/prefill.py](python/sglang/srt/disaggregation/prefill.py)
- [python/sglang/srt/disaggregation/utils.py](python/sglang/srt/disaggregation/utils.py)
- [python/sglang/srt/hardware_backend/mlx/scheduler_mixin.py](python/sglang/srt/hardware_backend/mlx/scheduler_mixin.py)
- [python/sglang/srt/managers/schedule_batch.py](python/sglang/srt/managers/schedule_batch.py)
- [python/sglang/srt/managers/scheduler.py](python/sglang/srt/managers/scheduler.py)
- [python/sglang/srt/managers/scheduler_pp_mixin.py](python/sglang/srt/managers/scheduler_pp_mixin.py)
- [python/sglang/srt/mem_cache/common.py](python/sglang/srt/mem_cache/common.py)
- [python/sglang/srt/mem_cache/pool_host/group.py](python/sglang/srt/mem_cache/pool_host/group.py)
- [test/manual/mem_cache/unified_transfer_compare.py](test/manual/mem_cache/unified_transfer_compare.py)
- [test/registered/amd/disaggregation/test_mori_backend_basic.py](test/registered/amd/disaggregation/test_mori_backend_basic.py)
- [test/registered/kernels/ops/kvcache/test_pd_dcp_gather.py](test/registered/kernels/ops/kvcache/test_pd_dcp_gather.py)
- [test/registered/unit/disaggregation/test_dcp_pack.py](test/registered/unit/disaggregation/test_dcp_pack.py)
- [test/registered/unit/disaggregation/test_decode_queue_cleanup.py](test/registered/unit/disaggregation/test_decode_queue_cleanup.py)
- [test/registered/unit/disaggregation/test_deferred_decode_kv_release.py](test/registered/unit/disaggregation/test_deferred_decode_kv_release.py)
- [test/registered/unit/disaggregation/test_disaggregation_wire.py](test/registered/unit/disaggregation/test_disaggregation_wire.py)
- [test/registered/unit/disaggregation/test_fake_kv_sender.py](test/registered/unit/disaggregation/test_fake_kv_sender.py)
- [test/registered/unit/disaggregation/test_mooncake_deferred_kv_release.py](test/registered/unit/disaggregation/test_mooncake_deferred_kv_release.py)
- [test/registered/unit/disaggregation/test_mooncake_transfer_batching.py](test/registered/unit/disaggregation/test_mooncake_transfer_batching.py)
- [test/registered/unit/disaggregation/test_mori_deferred_kv_release.py](test/registered/unit/disaggregation/test_mori_deferred_kv_release.py)
- [test/registered/unit/disaggregation/test_nixl_backend_basic.py](test/registered/unit/disaggregation/test_nixl_backend_basic.py)
- [test/registered/unit/disaggregation/test_nixl_deferred_kv_release.py](test/registered/unit/disaggregation/test_nixl_deferred_kv_release.py)
- [test/registered/unit/disaggregation/test_prefill_send_protection.py](test/registered/unit/disaggregation/test_prefill_send_protection.py)
- [test/registered/unit/disaggregation/test_receiver_connection_pool.py](test/registered/unit/disaggregation/test_receiver_connection_pool.py)
- [test/registered/unit/hardware_backend/mlx/test_attention_patching.py](test/registered/unit/hardware_backend/mlx/test_attention_patching.py)
- [test/registered/unit/hardware_backend/mlx/test_scheduler_mixin.py](test/registered/unit/hardware_backend/mlx/test_scheduler_mixin.py)
- [test/registered/unit/managers/test_priority_scheduling_disaggregation.py](test/registered/unit/managers/test_priority_scheduling_disaggregation.py)
- [test/registered/unit/mem_cache/test_decode_radix_lock_ref.py](test/registered/unit/mem_cache/test_decode_radix_lock_ref.py)
- [test/registered/unit/mem_cache/test_decode_retraction_backup.py](test/registered/unit/mem_cache/test_decode_retraction_backup.py)
- [test/registered/unit/mem_cache/test_minimax_m31_cache_transfer.py](test/registered/unit/mem_cache/test_minimax_m31_cache_transfer.py)

</details>



## Purpose and Scope

This document describes the end-to-end lifecycle of a request in SGLang, tracing its flow from arrival at the HTTP server, through tokenization, scheduling, model execution, and finally detokenization back to text output. The discussion focuses on core data structure transformations, process responsibilities, and interaction protocols across the multi-process architecture [python/sglang/srt/managers/schedule_batch.py:36-48]().

As a parent page, this section provides a high-level overview. Technical details such as request state management, scheduling algorithms, forward pass modes, and CUDA graph optimizations are covered in child pages for depth and clarity:

- [Request Lifecycle and Data Structures](#4.1) — Document request data structures (`Req`, `ScheduleBatch`, `ForwardBatch`), state transitions, and batch result processing [python/sglang/srt/managers/schedule_batch.py:40-48]().
- [Scheduler and Batch Formation](#4.2) — Explain scheduling policies (LPM, FCFS, HRRN), batch formation, memory budgeting, prefill delayer, and the DLLM scheduler mixin [python/sglang/srt/managers/scheduler.py:13-15]().
- [Model Execution and Forward Pass](#4.3) — Document `ModelRunner`, forward pass modes (prefill/decode/extend/mixed), runner backends, and output processing [python/sglang/srt/managers/schedule_batch.py:45-46]().
- [CUDA Graphs and Performance Optimizations](#4.4) — Explain CUDA Graph capture/replay, piecewise and breakable CUDA graphs, batch size selection, and decode optimizations [python/sglang/srt/managers/scheduler.py:13-15]().

Sources: [python/sglang/srt/managers/scheduler.py:13-15](), [python/sglang/srt/managers/schedule_batch.py:36-48]()

---

## Overview

SGLang implements a **multi-process request pipeline** to maximize throughput and resource utilization by separating concerns across specialized subprocesses communicating predominantly via ZMQ IPC. Each request advances through multiple data representation layers optimized for each functional stage of the pipeline [python/sglang/srt/managers/scheduler.py:13-22]().

### Code Entity Space Bridge: Core Processes

Title: "CoreProcessesAndIPC"
```mermaid
graph LR
    Client["Client"]
    HTTPServer["HTTPServerProcess"]
    TokenizerMgr["TokenizerManager"]
    Scheduler["Scheduler"]
    DetokenizerMgr["DetokenizerManager"]

    Client -->|"POST /v1/chat/completions"| HTTPServer
    HTTPServer -->|"async send_to_tokenizer"| TokenizerMgr
    TokenizerMgr -->|"ZMQ PUSH"| Scheduler
    Scheduler -->|"ZMQ PUSH"| DetokenizerMgr
    DetokenizerMgr -->|"ZMQ PUSH"| TokenizerMgr
    TokenizerMgr -->|"asyncio Event"| HTTPServer
    HTTPServer -->|"SSE/JSON"| Client
```

- **HTTP Server**: Receives client-facing API requests and initiates processing [python/sglang/srt/server_args.py:178-179]().
- **TokenizerManager**: Applies chat templates, performs tokenization and multimodal feature extraction, producing tokenized requests for scheduling [python/sglang/srt/managers/scheduler.py:13-15]().
- **Scheduler**: Manages request queuing, scheduling policies, batching, allocating memory, and dispatching GPU execution batches via `Scheduler` [python/sglang/srt/managers/scheduler.py:13-15]().
- **DetokenizerManager**: Processes token output batches asynchronously for text detokenization and streaming [python/sglang/srt/managers/scheduler.py:13-15]().

Sources: [python/sglang/srt/managers/scheduler.py:13-15](), [python/sglang/srt/server_args.py:178-179]()

---

## Request Data Structure Transformations

A request undergoes multiple transformations, represented by distinct data structures tailored to each pipeline stage [python/sglang/srt/managers/schedule_batch.py:36-48]().

Title: "RequestDataStructureFlow"
```mermaid
graph TB
    subgraph "HTTPLayer"
        GenReq["GenerateReqInput"]
    end

    subgraph "TokenizerLayer"
        TokReq["TokenizedGenerateReqInput"]
    end

    subgraph "SchedulerLayer"
        Req["Req"]
        ScheduleBatch["ScheduleBatch"]
    end

    subgraph "ModelRunnerLayer"
        ForwardBatch["ForwardBatch"]
    end

    GenReq -->|"TokenizerManager"| TokReq
    TokReq -->|"Scheduler"| Req
    Req -->|"Scheduler"| ScheduleBatch
    ScheduleBatch -->|"ForwardBatch.init_new"| ForwardBatch
```

| Data Structure | Location | Role |
|---|---|---|
| `GenerateReqInput` | `python/sglang/srt/managers/io_struct.py` | Raw client API request input including text, multimodal content, sampling parameters. |
| `TokenizedGenerateReqInput` | `python/sglang/srt/managers/io_struct.py` | Tokenized input with input IDs, embeddings, multimodal features. |
| `Req` | `python/sglang/srt/managers/schedule_batch.py:40` | Scheduler-internal request tracking scheduling state, batching, memory handles, and runtime metadata. |
| `ScheduleBatch` | `python/sglang/srt/managers/schedule_batch.py:43` | Group of `Req` forming a single execution batch for a model forward pass with aligned memory layouts managed by `Scheduler` [python/sglang/srt/managers/scheduler.py:13-15](). |
| `ForwardBatch` | `python/sglang/srt/managers/schedule_batch.py:45` | GPU-optimized batch input to `ModelRunner`, including input tensors and space for output buffers. |

Sources: [python/sglang/srt/managers/scheduler.py:13-15](), [python/sglang/srt/managers/schedule_batch.py:36-48]()

---

## Process-Level Pipeline Details

### 1. HTTP Server Process

- Exposes OpenAI-compatible endpoints using FastAPI.
- Parses incoming HTTP requests into API-specific request objects.
- Dispatches requests asynchronously to `TokenizerManager`.
- Coordinates streaming outputs back to clients [python/sglang/srt/server_args.py:178-179]().

Sources: [python/sglang/srt/server_args.py:178-179]()

---

### 2. TokenizerManager Process

- Applies chat templates and prompt formatting.
- Tokenizes text inputs and encodes multimodal features into embeddings.
- Generates `TokenizedGenerateReqInput` objects.
- Sends tokenized requests asynchronously via ZMQ to the `Scheduler` process [python/sglang/srt/managers/scheduler.py:13-15]().

Sources: [python/sglang/srt/managers/scheduler.py:13-15]()

---

### 3. Scheduler Process

- Core component managing request queues and batch formation via `Scheduler` [python/sglang/srt/managers/scheduler.py:13-15]().
- Implements scheduling policies like LPM, FCFS, and HRRN.
- Forms `ScheduleBatch` groups from `Req` objects [python/sglang/srt/managers/schedule_batch.py:40-48]().
- Manages memory budgeting within `ReqToTokenPool` and related cache structures, including radix caches [python/sglang/srt/mem_cache/common.py:21-25]().
- Interfaces with `ModelRunner` by creating `ForwardBatch` instances [python/sglang/srt/managers/schedule_batch.py:45-48]().
- Supports disaggregated prefill and decode execution flows [python/sglang/srt/disaggregation/decode.py:1-20](), [python/sglang/srt/disaggregation/prefill.py:1-18]().

For scheduling policies, batch formation, and memory management, see [Scheduler and Batch Formation](#4.2).

Sources: [python/sglang/srt/managers/scheduler.py:13-15](), [python/sglang/srt/managers/schedule_batch.py:36-48](), [python/sglang/srt/disaggregation/decode.py:1-20](), [python/sglang/srt/disaggregation/prefill.py:1-18](), [python/sglang/srt/mem_cache/common.py:21-25]()

---

### 4. DetokenizerManager Process

- Converts output token ID sequences back into strings asynchronously.
- Supports incremental UTF-8 decoding to enable streaming output chunks.
- Manages output buffering, stop token checks, length limit enforcement, and output retraction.
- Sends streaming events and signals completion to upper layers [python/sglang/srt/managers/scheduler.py:13-17]().

Sources: [python/sglang/srt/managers/scheduler.py:13-17]()

---

## Execution Phases Overview

Requests undergo several well-defined phases within the inference pipeline:

| Phase | Description |
|---|---|
| **Tokenization** | Raw input text and multimodal data is tokenized with chat template application. |
| **Prefill Phase** | Handles input context extension, populating KV caches, overlapping with disaggregation and memory management [python/sglang/srt/disaggregation/prefill.py:1-18](). |
| **Decode Phase** | Incremental token generation in the decoder, emitting tokens incrementally with support for batching and CUDA graph acceleration [python/sglang/srt/disaggregation/decode.py:1-20](). |
| **Detokenization** | Converts token IDs asynchronously back to text strings for streaming or complete responses. |

Sources: [python/sglang/srt/disaggregation/decode.py:1-20](), [python/sglang/srt/disaggregation/prefill.py:1-18]()

---

## Streaming vs Non-Streaming Modes

- **Streaming Mode**: Output tokens are delivered incrementally via an async push-based generator interfacing with `DetokenizerManager`.
- **Non-Streaming Mode**: Outputs are buffered in memory and returned upon completion or meeting stopping conditions.

For streaming session management and request lifecycle states, see [Request Lifecycle and Data Structures](#4.1).

Sources: [python/sglang/srt/managers/schedule_batch.py:36-48]()

---

## Natural Language Space to Code Entity Bridge: Scheduling and Forward Execution

Title: "SchedulingToModelExecution"
```mermaid
graph LR
    subgraph "SchedulerLayer"
        Req["Req"]
        Scheduler["Scheduler"]
        ScheduleBatch["ScheduleBatch"]
        UnifiedRadixCache["UnifiedRadixCache"]
    end

    subgraph "ModelRunnerLayer"
        ForwardBatch["ForwardBatch"]
        ModelRunner["ModelRunner"]
    end

    Req --> Scheduler
    Scheduler --> UnifiedRadixCache
    Scheduler --> ScheduleBatch
    ScheduleBatch -->|init_new| ForwardBatch
    ForwardBatch --> ModelRunner
```

This diagram illustrates how scheduler requests (`Req`) managed by `Scheduler` are grouped into `ScheduleBatch` and transformed via `ForwardBatch.init_new` into `ForwardBatch` objects consumed by `ModelRunner` [python/sglang/srt/managers/scheduler.py:13-15](), [python/sglang/srt/managers/schedule_batch.py:36-48]().

Sources: [python/sglang/srt/managers/scheduler.py:13-15](), [python/sglang/srt/managers/schedule_batch.py:36-48]()

---

## Summary

The SGLang request processing pipeline orchestrates requests across multiple isolated processes with well-defined data structure transformations [python/sglang/srt/managers/scheduler.py:13-17]():

- Requests arrive and are tokenized with template application in `TokenizerManager`.
- Scheduled by `Scheduler` which forms `ScheduleBatch` execution batches [python/sglang/srt/managers/schedule_batch.py:36-48]().
- GPU execution is performed by `ModelRunner` via `ForwardBatch` [python/sglang/srt/managers/schedule_batch.py:45-48]().
- Generated tokens are asynchronously detokenized and streamed back via `DetokenizerManager` [python/sglang/srt/managers/scheduler.py:13-17]().

For in-depth explanations, consult the child pages:
- [Request Lifecycle and Data Structures](#4.1)
- [Scheduler and Batch Formation](#4.2)
- [Model Execution and Forward Pass](#4.3)
- [CUDA Graphs and Performance Optimizations](#4.4)

Sources: [python/sglang/srt/managers/scheduler.py:13-17](), [python/sglang/srt/managers/schedule_batch.py:36-48]()

---

