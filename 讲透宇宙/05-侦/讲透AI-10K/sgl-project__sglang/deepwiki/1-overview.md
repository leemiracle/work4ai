<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-docker-npu-nightly.yml](.github/workflows/release-docker-npu-nightly.yml)
- [.github/workflows/release-docker-npu.yml](.github/workflows/release-docker-npu.yml)
- [3rdparty/amd/wheel/sglang/pyproject.toml](3rdparty/amd/wheel/sglang/pyproject.toml)
- [README.md](README.md)
- [assets/sglang-diffusion/.gitignore](assets/sglang-diffusion/.gitignore)
- [assets/sglang-diffusion/README.md](assets/sglang-diffusion/README.md)
- [assets/sglang-diffusion/adoption.html](assets/sglang-diffusion/adoption.html)
- [assets/sglang-diffusion/adoption.png](assets/sglang-diffusion/adoption.png)
- [assets/sglang-diffusion/logo-dark.svg](assets/sglang-diffusion/logo-dark.svg)
- [assets/sglang-diffusion/logo.svg](assets/sglang-diffusion/logo.svg)
- [assets/sglang-diffusion/logos/ant-group.png](assets/sglang-diffusion/logos/ant-group.png)
- [assets/sglang-diffusion/logos/baseten.png](assets/sglang-diffusion/logos/baseten.png)
- [assets/sglang-diffusion/logos/black-forest-labs.svg](assets/sglang-diffusion/logos/black-forest-labs.svg)
- [assets/sglang-diffusion/logos/boson-ai.svg](assets/sglang-diffusion/logos/boson-ai.svg)
- [assets/sglang-diffusion/logos/fal.svg](assets/sglang-diffusion/logos/fal.svg)
- [assets/sglang-diffusion/logos/google.png](assets/sglang-diffusion/logos/google.png)
- [assets/sglang-diffusion/logos/infinigence.svg](assets/sglang-diffusion/logos/infinigence.svg)
- [assets/sglang-diffusion/logos/krea.svg](assets/sglang-diffusion/logos/krea.svg)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.cu134](docker/Dockerfile.cu134)
- [docker/npu.Dockerfile](docker/npu.Dockerfile)
- [docs/cookbook/diffusion/intro.mdx](docs/cookbook/diffusion/intro.mdx)
- [docs/cookbook/intro.mdx](docs/cookbook/intro.mdx)
- [docs/cookbook/vla/intro.mdx](docs/cookbook/vla/intro.mdx)
- [docs/docs/sglang-diffusion/compatibility_matrix.mdx](docs/docs/sglang-diffusion/compatibility_matrix.mdx)
- [docs/docs/sglang-diffusion/index.mdx](docs/docs/sglang-diffusion/index.mdx)
- [docs/docs/sglang-diffusion/installation.mdx](docs/docs/sglang-diffusion/installation.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/src/snippets/diffusion/logo.jsx](docs/src/snippets/diffusion/logo.jsx)
- [python/pyproject.toml](python/pyproject.toml)
- [python/pyproject_cpu.toml](python/pyproject_cpu.toml)
- [python/pyproject_npu.toml](python/pyproject_npu.toml)
- [python/pyproject_other.toml](python/pyproject_other.toml)
- [python/pyproject_xpu.toml](python/pyproject_xpu.toml)
- [python/sglang/README.md](python/sglang/README.md)
- [python/sglang/multimodal_gen/README.md](python/sglang/multimodal_gen/README.md)
- [python/sglang/srt/entrypoints/engine.py](python/sglang/srt/entrypoints/engine.py)
- [python/sglang/srt/utils/common.py](python/sglang/srt/utils/common.py)
- [scripts/ci/npu/npu_ci_install_dependency.sh](scripts/ci/npu/npu_ci_install_dependency.sh)
- [test/registered/unit/utils/test_common.py](test/registered/unit/utils/test_common.py)

</details>



## Purpose and Scope

SGLang is a high-performance serving framework for large language models (LLMs) and vision-language models (VLMs), optimized for low-latency and high-throughput inference [python/pyproject.toml:11-16](). It provides a complete runtime environment featuring automatic prefix caching via `RadixAttention`, multi-tier memory management, speculative decoding, and multi-dimensional parallelism across tensor, pipeline, expert, and data dimensions [python/pyproject.toml:14-14]().

This page serves as a high-level parent overview of the SGLang architecture, components, and design principles. Detailed explorations of repository layout, entry points, and low-level dataflow are delegated to child pages.

Sources: [python/pyproject.toml:11-16]()

---

## Architectural Overview and Process Model

SGLang utilizes a multi-process architecture to isolate resource profiles, bypass Python's Global Interpreter Lock (GIL), and maximize concurrency. CPU-bound tasks such as tokenization, request parsing, and scheduling run in separate processes from GPU-bound model execution [python/sglang/srt/entrypoints/engine.py:64-110]().

Title: SGLang Process Architecture Mapping to Code Entities

```mermaid
graph TB
    subgraph "Main Orchestrator Process"
        Engine["Engine\n(python/sglang/srt/entrypoints/engine.py)"]
    end

    subgraph "Tokenization Process"
        TokenizerMgr["TokenizerManager\n(python/sglang/srt/managers/tokenizer_manager.py)"]
    end

    subgraph "Scheduler and Execution Group"
        SchedulerProc["Scheduler\n(python/sglang/srt/managers/scheduler.py)"]
        ModelRunner["ModelRunner\n(python/sglang/srt/model_executor/model_runner.py)"]
    end

    subgraph "Detokenization Process"
        DetokenizerMgr["DetokenizerManager\n(python/sglang/srt/managers/detokenizer_manager.py)"]
    end

    subgraph "Distributed Control Plane"
        DpController["DataParallelController\n(python/sglang/srt/managers/data_parallel_controller.py)"]
    end

    Engine -->|"spawns"| TokenizerMgr
    Engine -->|"spawns"| SchedulerProc
    SchedulerProc -->|"invokes"| ModelRunner
    TokenizerMgr -->|"ZMQ IPC"| SchedulerProc
    SchedulerProc -->|"ZMQ IPC"| DetokenizerMgr
    DetokenizerMgr -->|"ZMQ IPC"| TokenizerMgr
    DpController -.->|"control signals"| SchedulerProc
```

Sources: [python/sglang/srt/entrypoints/engine.py:64-110](), [python/sglang/srt/managers/scheduler.py:109-110]()

---

## Request Lifecycle and Dataflow

Incoming requests flow from client APIs through the asynchronous engine stack, getting tokenized, matched against prefix caches, scheduled into batches, executed on hardware accelerators, and finally detokenized back into text streams [python/sglang/srt/entrypoints/engine.py:73-100]().

Title: Request Lifecycle and Dataflow Mapping to Code Entities

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Engine as "Engine\n(python/sglang/srt/entrypoints/engine.py)"
    participant TokenizerMgr as "TokenizerManager\n(python/sglang/srt/managers/tokenizer_manager.py)"
    participant Scheduler as "Scheduler\n(python/sglang/srt/managers/scheduler.py)"
    participant ModelRunner as "ModelRunner\n(python/sglang/srt/model_executor/model_runner.py)"
    participant DetokenizerMgr as "DetokenizerManager\n(python/sglang/srt/managers/detokenizer_manager.py)"

    Client->>Engine: generate(GenerateReqInput)
    Engine->>TokenizerMgr: submit request
    Note over TokenizerMgr: Tokenize text & multimodal inputs
    TokenizerMgr->>Scheduler: tokenized batch (ZMQ IPC)
    Note over Scheduler: Match prefix cache & form batch
    loop Inference Iteration
        Scheduler->>ModelRunner: ForwardBatch execution
        ModelRunner-->>Scheduler: logits & KV cache states
        Scheduler->>DetokenizerMgr: token IDs output
        DetokenizerMgr->>TokenizerMgr: decoded text chunks
        TokenizerMgr->>Engine: partial response
        Engine->>Client: streamed stream / final JSON
    end
```

Sources: [python/sglang/srt/entrypoints/engine.py:73-100](), [python/sglang/srt/managers/scheduler.py:109-110]()

---

## Core Runtime Components

- **Engine**: Orchestrates subprocesses and exposes Python generation APIs (`python/sglang/srt/entrypoints/engine.py`) [python/sglang/srt/entrypoints/engine.py:64-64]().
- **TokenizerManager**: Handles asynchronous text and multimodal tokenization (`python/sglang/srt/managers/tokenizer_manager.py`) [python/sglang/srt/entrypoints/engine.py:110-110]().
- **Scheduler**: Manages GPU memory allocation, prefix caching, batch formation, and execution scheduling (`python/sglang/srt/managers/scheduler.py`) [python/sglang/srt/entrypoints/engine.py:109-109]().
- **ModelRunner**: Executes forward passes, CUDA graphs, and tensor operations (`python/sglang/srt/model_executor/model_runner.py`).
- **DetokenizerManager**: Translates output token sequences back into strings (`python/sglang/srt/managers/detokenizer_manager.py`) [python/sglang/srt/entrypoints/engine.py:71-71]().

Sources: [python/sglang/srt/entrypoints/engine.py:64-110](), [python/sglang/srt/managers/tokenizer_manager.py:1-1]()

---

## Memory Management and Caching

SGLang manages KV cache efficiently via pooled allocators (`ReqToTokenPool`, `TokenToKVPool`) and tree-structured prefix sharing (`RadixCache`) to minimize redundant computations across requests [python/pyproject.toml:14-16]().

Sources: [python/pyproject.toml:14-16]()

---

## Child Pages & Further Reading

For deep technical details and specific implementation guides, refer to the child pages:
- [Repository Layout, Major Packages, and Entry Points](#1.1) — Orient new contributors to the monorepo layout (`python/`, `sgl-router/`, `rust/`, `tools/`, `docs/`, `examples/`, `scripts/`, `.agents/`) and primary user entry points.
- [Core Concepts and Dataflow (Tokenizer → Scheduler → ModelRunner → Detokenizer)](#1.2) — Detailed conceptual request lifecycle, IPC boundaries, and runtime manager roles.

Sources: [python/pyproject.toml:11-16]()

---

