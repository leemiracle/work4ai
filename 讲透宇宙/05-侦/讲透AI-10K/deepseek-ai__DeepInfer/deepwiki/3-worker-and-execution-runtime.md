<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 3 Worker and Execution Runtime · fetched 2026-11-19 -->

# Worker and Execution Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/__init__.py](deepinfer/model_executor/__init__.py)
- [deepinfer/model_executor/layer_utils.py](deepinfer/model_executor/layer_utils.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the DeepInfer worker and execution runtime layer. This subsystem manages GPU worker processes, coordinates the execution loop (forward, post-processing, and sampling), handles zero-overhead scheduling (ZOS) state transitions, drives CUDA graph capture and replay for low-latency token generation, and manages the lifecycle of KV cache storage and block allocation.

For deep technical details, consult the child pages linked below:
- [WorkerBase, Worker and Model Runner](#3.1)
- [CUDA Graph Runners and Decode Perf Cache](#3.2)
- [KV Cache Engine and State Cache](#3.3)

---

## Architecture Overview

The execution runtime bridges the engine scheduler and the GPU hardware. The primary classes involved are `Worker` (which inherits from `WorkerBase`), `ModelRunner`, and `CacheEngine`. Together, they execute batched prefill and decode requests, applying optimizations like ZOS asynchronous pipelining and CUDA graphs.

### Execution Runtime Architecture

```mermaid
graph TD
    sub0["SchedulerOutput"] -->|"execute_model"| sub1["deepinfer/worker/worker.py:Worker"]
    sub1 -->|"execute_main_model"| sub2["deepinfer/worker/model_runner.py:ModelRunner"]
    sub1 -->|"gpu_cache"| sub3["deepinfer/worker/cache_engine.py:CacheEngine"]
    sub2 -->|"ForwardPass"| sub4["deepinfer/model_executor/models/deepseek.py:DeepseekForCausalLM"]
    sub2 -->|"Sampling"| sub5["SamplerLayer"]
    sub1 -->|"ZOSStatus"| sub6["deepinfer/worker/zos_status.py:MetadataZOS"]
```
Sources: [deepinfer/worker/worker.py:51-86](), [deepinfer/worker/model_runner.py:53-95](), [deepinfer/worker/zos_status.py:24-40]()

---

## 3.1 WorkerBase, Worker and Model Runner

The `Worker` class coordinates per-step GPU execution via `execute_model_step`, implementing a unified round of forward calculation, previous-step post-processing, current-step sampling, and deferred post-processing under zero-overhead scheduling (ZOS) [deepinfer/worker/worker.py:51-95](). 

`ModelRunner` is responsible for model loading (`load_model`), preparing input tensors (`_prepare_input_tensors`), and dispatching execution to the underlying causal language model [deepinfer/worker/model_runner.py:53-154](). Under ZOS, sequence length adjustments and remap tensors are computed via optimized TileLang kernels like `compute_seqlens_k_zos` to overlap CPU scheduling overhead with GPU compute [deepinfer/model_executor/layers/tilelang_ops/compute_seqlens_k_zos.py:10-33]().

For details, see [WorkerBase, Worker and Model Runner](#3.1).

Sources: [deepinfer/worker/worker.py:51-173](), [deepinfer/worker/model_runner.py:53-154](), [deepinfer/model_executor/layers/tilelang_ops/compute_seqlens_k_zos.py:10-33]()

---

## 3.2 CUDA Graph Runners and Decode Perf Cache

To minimize CPU dispatch overhead during token generation, DeepInfer incorporates CUDA graph capture and replay mechanisms through `CudaGraphRunner` and `DFlashCudaGraphRunner` [deepinfer/worker/model_runner.py:74-91](). These classes record static execution graphs across discrete batch-size buckets.

The runtime utilizes `DecodePerfCache` to track timing and performance profiles for graph execution, ensuring that dynamic batch variations or speculative decoding paths (such as DFlash and multi-token prediction) select optimal execution configurations.

For details, see [CUDA Graph Runners and Decode Perf Cache](#3.2).

Sources: [deepinfer/worker/model_runner.py:73-92]()

---

## 3.3 KV Cache Engine and State Cache

The `CacheEngine` and `GPUCacheInterface` manage physical GPU memory blocks allocated for attention key-value caches and state caches [deepinfer/worker/model_runner.py:33-33](). This component handles paged block layouts, sliding window attention (SWA) structures, and compressed or quantized KV formats (such as FP4 and MXFP8) [deepinfer/model_executor/model_metadata_utils.py:37-40]().

It interfaces directly with input metadata preparation routines to map logical sequence blocks to physical GPU memory slots during both prefill and decode phases.

For details, see [KV Cache Engine and State Cache](#3.3).

Sources: [deepinfer/worker/model_runner.py:33-33](), [deepinfer/model_executor/model_metadata_utils.py:37-40]()

---

