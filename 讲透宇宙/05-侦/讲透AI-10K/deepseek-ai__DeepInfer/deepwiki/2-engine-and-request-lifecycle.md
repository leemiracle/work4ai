<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 2 Engine and Request Lifecycle · fetched 2026-11-19 -->

# Engine and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/scheduler.hpp](csrc/engine/scheduler.hpp)
- [deepinfer/engine/__init__.py](deepinfer/engine/__init__.py)
- [deepinfer/engine/llm_engine.py](deepinfer/engine/llm_engine.py)

</details>



This page provides an architectural overview of the DeepInfer serving engine, covering the end-to-end lifecycle of a request from user entrypoints to iteration-level scheduling, paged KV block management, model execution, and output sampling. 

As a PARENT page, this document outlines high-level abstractions and control flows. For deep technical details, implementation specifics, and code-level walkthroughs, please refer to the child pages listed below:
- [LLMEngine and Entrypoints](#2.1)
- [C++ Engine Core: Scheduler, Sequence, Block Manager](#2.2)
- [Input Metadata Preparation](#2.3)
- [Sampling and Output Processing](#2.4)
- [Structured Output (Grammar-Constrained Decoding)](#2.5)

---

## Overview of Request Execution and Lifecycle

Requests originate from user-facing entrypoints (such as the offline batched inference wrapper `LLM`), are admitted and managed by `LLMEngine` [deepinfer/engine/llm_engine.py:130-170](), scheduled via the C++ `Scheduler` [csrc/engine/scheduler.hpp:79-133](), mapped to GPU memory via paged block managers, executed iteratively through workers and CUDA graph runners, and finally sampled into token outputs.

Title: Request Lifecycle and Engine Architecture Flow

```mermaid
graph TD
    UserPrompt["User Prompt"] -->|"_add_request()"| LLMClass["LLM (deepinfer/entrypoints/llm.py)"]
    LLMClass -->|"add_request()"| Engine["LLMEngine (deepinfer/engine/llm_engine.py)"]
    Engine -->|"step()"| CppScheduler["Scheduler (csrc/engine/scheduler.hpp)"]
    CppScheduler -->|"schedule()"| BlockMgr["BlockManager (csrc/engine/block_manager.hpp)"]
    BlockMgr -->|"allocation & tables"| Worker["Worker (deepinfer/worker/worker.py)"]
    Worker -->|"forward()"| ModelRunner["ModelRunner (deepinfer/worker/model_runner.py)"]
    ModelRunner -->|"replay()"| GraphRunner["CudaGraphRunner (deepinfer/worker/cuda_graph_runner.py)"]
    GraphRunner -->|"outputs"| Sampler["Sampler Layer"]
    Sampler -->|"RequestOutput"| UserPrompt
```
Sources: `deepinfer/entrypoints/llm.py:23-142` [deepinfer/entrypoints/llm.py:23-142](), `deepinfer/engine/llm_engine.py:130-170` [deepinfer/engine/llm_engine.py:130-170](), `csrc/engine/scheduler.hpp:79-133` [csrc/engine/scheduler.hpp:79-133](), `deepinfer/worker/cuda_graph_runner.py:69-155` [deepinfer/worker/cuda_graph_runner.py:69-155]()

---

## 2.1 LLMEngine and Entrypoints

The high-level control plane centers around `LLM` [deepinfer/entrypoints/llm.py:23-142]() for offline inference and `LLMEngine` [deepinfer/engine/llm_engine.py:130-170]() for core orchestration. `LLMEngine` manages the iteration loop (`step()`), coordinates multi-process worker synchronization, handles deferred resource reclamation via `DeferredRelease` [deepinfer/engine/llm_engine.py:67-121](), and records telemetry via stats loggers and profile servers.

For comprehensive details on offline entrypoints, request injection, state aborts, `DeferredRelease`, and profiling infrastructure, see [LLMEngine and Entrypoints](#2.1).

Sources: `deepinfer/entrypoints/llm.py:23-142` [deepinfer/entrypoints/llm.py:23-142](), `deepinfer/engine/llm_engine.py:67-170` [deepinfer/engine/llm_engine.py:67-170]()

---

## 2.2 C++ Engine Core: Scheduler, Sequence, Block Manager

Core scheduling and memory tracking are implemented in C++ under `csrc/engine/` for maximal throughput and minimal overhead. The `Scheduler` [csrc/engine/scheduler.hpp:79-133]() manages waiting, running, and pre-empted request queues, enforcing token budgets (`max_num_batched_tokens`), sequence limits (`max_num_seqs`), and chunked prefill policies. Associated `Sequence` objects track token histories, sampling parameters, and block tables, while `BlockManager` handles physical KV cache allocation.

Title: Engine Scheduling and State Transition Flow

```mermaid
graph TD
    EngineStep["LLMEngine.step()"] -->|"pybind call"| CppSched["Scheduler::schedule() (csrc/engine/scheduler.hpp)"]
    CppSched -->|"inspects"| WaitQ["waiting deque"]
    CppSched -->|"inspects"| RunQ["running deque"]
    WaitQ -->|"checks tokens/blocks"| BlockM["BlockManager (csrc/engine/block_manager.hpp)"]
    RunQ -->|"triggers preemption if OOM"| Preempt["preempt_sequence()"]
    CppSched -->|"returns"| OutStruct["SchedulerOutputs (csrc/engine/scheduler.hpp)"]
```
Sources: `csrc/engine/scheduler.hpp:35-133` [csrc/engine/scheduler.hpp:35-133](), `deepinfer/engine/llm_engine.py:130-170` [deepinfer/engine/llm_engine.py:130-170]()

For details on sequence states, block tables, flops estimators, and pybind stubs, see [C++ Engine Core: Scheduler, Sequence, Block Manager](#2.2).

Sources: `csrc/engine/scheduler.hpp:1-133` [csrc/engine/scheduler.hpp:1-133]()

---

## 2.3 Input Metadata Preparation

Once sequences are scheduled for a given iteration, their token IDs, block tables, slot mappings, and positional encodings must be packed into structured inputs for the GPU model runner. The input metadata preparation phase constructs tensor inputs (supporting base, v4, and ZOS execution modes), builds block load plans, handles YoCo metadata, and manages variable-length multi-token prediction (`mtp_varlen`) structures.

For details on tensor preparation, block load plans, and input metadata structures, see [Input Metadata Preparation](#2.3).

Sources: `deepinfer/worker/cuda_graph_runner.py:82-96` [deepinfer/worker/cuda_graph_runner.py:82-96]()

---

## 2.4 Sampling and Output Processing

After the model forward pass executes logits are produced for each active sequence, generation requires sampling token IDs from the vocabulary distribution. The sampling subsystem handles input tensor formatting, temperature/top-k/top-p filtering, token blacklists, KL divergence verification, and output post-processing.

For details on the sampler layer, sampling inputs, `prepare_sample.cpp`, and correctness testing, see [Sampling and Output Processing](#2.4).

Sources: `deepinfer/worker/dflash_cuda_graph_runner.py:31-76` [deepinfer/worker/dflash_cuda_graph_runner.py:31-76]()

---

## 2.5 Structured Output (Grammar-Constrained Decoding)

To restrict model generations to specific syntaxes or schemas (e.g., JSON, regular expressions), DeepInfer integrates grammar-constrained decoding capabilities. This includes finite-state automata matchers, bitmask generators, xgrammar integration, and specialized TileLang kernels for structured output masking.

For details on structure output matchers, xgrammar, and TileLang kernels, see [Structured Output (Grammar-Constrained Decoding)](#2.5).

Sources: `deepinfer/engine/llm_engine.py:58-61` [deepinfer/engine/llm_engine.py:58-61]()

---

