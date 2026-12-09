<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 6 vLLM Integration · fetched 2026-11-28 -->

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/vllm-integration.md](docs/developing/vllm-integration.md)
- [docs/models/vllm.md](docs/models/vllm.md)
- [src/nnsight/modeling/vllm/__init__.py](src/nnsight/modeling/vllm/__init__.py)
- [src/nnsight/modeling/vllm/batching.py](src/nnsight/modeling/vllm/batching.py)
- [src/nnsight/modeling/vllm/model_runners/__init__.py](src/nnsight/modeling/vllm/model_runners/__init__.py)
- [src/nnsight/modeling/vllm/workers/__init__.py](src/nnsight/modeling/vllm/workers/__init__.py)

</details>



This page covers the vLLM runtime integration in NNsight, enabling high-performance inference with tensor parallelism, distributed execution, and continuous batching through the `VLLM` wrapper class [src/nnsight/modeling/vllm/vllm.py:1-3]().

As a PARENT page, this section provides a high-level architectural overview of how NNsight interacts with vLLM worker processes. For detailed implementation mechanics, refer to the child pages linked below.

- **Using the VLLM Model** ([Using the VLLM Model](#6.1)) — VLLM class usage: sync/async modes, trace/generate, logits and samples eproperties, taps=, edits=, chunked prefill restrictions.
- **vLLM Internals: Workers, Runners, and Engines** ([vLLM Internals: Workers, Runners, and Engines](#6.2)) — NNsightGPUWorker, NNsightGPUModelRunner, Requests bookkeeping, NNsightLLMEngine collect_nnsight via collective RPC, VLLMBatcher token-span narrowing, CLONE_READS, and the vLLM interleaver.
- **vLLM Parallelism, MoE, and Fragments** ([vLLM Parallelism, MoE, and Fragments](#6.3)) — Tensor parallel and expert parallel execution in vLLM: VLLMFragments gather/scatter, MoE batching, Ray distribution, CUDA stream handling.
- **nnsight-serve: HTTP Serving** ([nnsight-serve: HTTP Serving](#6.4)) — Running a persistent vLLM-backed HTTP server: nnsight-serve CLI, FastAPI server, serve backend/client kwarg, async backend streaming, auth, and limitations.

---

## Overview

Because vLLM executes model forwards inside separate worker processes, an NNsight trace cannot run alongside the engine as it does for a local `nn.Module`. Instead, the intervention travels to the model [docs/models/vllm.md:13-14](). Each invoke packages its serialized mediator via `SamplingParams.extra_args`, riding vLLM's request pipeline directly into the GPU worker [docs/developing/vllm-integration.md:13-19]().

Title: vLLM Client-Worker Intervention Architecture
```mermaid
graph TD
    subgraph "Client Process"
        A["model.trace()"] --> B["Serialize Mediator"]
        B --> C["SamplingParams.extra_args"]
    end
    
    C --> D["vLLM Engine Pipeline"]
    
    subgraph "Worker Process"
        D --> E["NNsightGPUWorker"]
        E --> F["NNsightGPUModelRunner"]
        F --> G["Deserialization via loads()"]
        G --> H["Interleaver & Execution"]
    end
```
Sources: [docs/models/vllm.md:13-14](), [docs/developing/vllm-integration.md:13-19]()

### Key Subsystems

- **Client/Worker Split**: The client process builds a lightweight meta-tensor representation for writing and compiling traces [docs/developing/vllm-integration.md:24-29](). The worker process instantiates `NNsightGPUModelRunner` to execute interventions against live GPU weights [docs/developing/vllm-integration.md:80-81]().
- **Serialized Mediators**: Interventions are pickled and transmitted across process boundaries using `SamplingParams.extra_args`, relying on source-based serialization to reconstruct python scope and globals in the worker [docs/developing/vllm-integration.md:56-70]().
- **Token-Span Narrowing**: vLLM aggregates all in-flight tokens into one `[total_tokens, hidden]` slab. `VLLMBatcher` dynamically maps each request worker to its specific token span per step [src/nnsight/modeling/vllm/batching.py:1-16]().
- **HTTP Serving**: `nnsight-serve` provides a persistent, FastAPI-powered HTTP service wrapper around the vLLM engine, allowing remote clients to execute traces without local GPU resources.

Sources: [docs/models/vllm.md:13-14](), [docs/developing/vllm-integration.md:24-29](), [docs/developing/vllm-integration.md:56-70](), [src/nnsight/modeling/vllm/batching.py:1-16]()

---

## Child Pages Summary

- For usage patterns, synchronous and asynchronous execution modes, and direct property access, see [Using the VLLM Model](#6.1).
- For lower-level execution details including `NNsightGPUWorker`, `NNsightGPUModelRunner`, request bookkeeping, and token-span management, see [vLLM Internals: Workers, Runners, and Engines](#6.2).
- For distributed execution models, tensor/expert parallelism, and fragment gather/scatter operations, see [vLLM Parallelism, MoE, and Fragments](#6.3).
- For hosting persistent inference endpoints, CLI usage, and FastAPI streaming integration, see [nnsight-serve: HTTP Serving](#6.4).

Sources: [docs/models/vllm.md:17-21]()

---

