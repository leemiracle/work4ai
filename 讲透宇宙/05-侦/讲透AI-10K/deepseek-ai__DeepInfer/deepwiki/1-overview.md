<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepInfer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [deepinfer/__init__.py](deepinfer/__init__.py)

</details>



## Purpose and Scope

`DeepInfer` is the high-performance inference framework powering DeepSeek's large-scale production services [README.md:1-3](). It provides optimized offline inference and serving capabilities designed for advanced decoder architectures and heterogeneous hardware clusters [README.md:1-3](). 

This page outlines the top-level architecture, entry points, repository layout, and core execution pipeline of DeepInfer, linking to more detailed child pages for configuration and implementation specifics.

Sources: [`README.md:1-3`](), [`deepinfer/__init__.py:1-35`]()

---

## Supported Models and Hardware

### Supported Models
- **DeepSeek-V4.1-Flash** (including multi-head latent attention, mixture-of-experts routing, and multi-token prediction components) [README.md:5-8]()

### Supported Hardware
- **NVIDIA SM100 GPUs** [README.md:33-35]()
- **Huawei Ascend 950 NPUs** [README.md:33-36]()

Sources: [`README.md:5-37`](), [`deepinfer/environ.py:1-40`]()

---

## Top-Level Architecture

DeepInfer coordinates requests from user-facing entrypoints down to low-level hardware accelerators via an iterative scheduling engine, worker abstraction, model runners, and custom TileLang kernels.

```mermaid
graph TD
    User["User Entrypoint \n deepinfer/entrypoints/llm.py"] --> Engine["LLM Engine \n deepinfer/engine/llm_engine.py"]
    Engine --> Scheduler["C++ Engine Core Scheduler \n csrc/engine/scheduler.cpp"]
    Scheduler --> Worker["Worker Runtime \n deepinfer/worker/worker.py"]
    Worker --> Runner["Model Runner & CUDA Graph \n deepinfer/worker/model_runner.py"]
    Runner --> Exec["Model Executor & Layers \n deepinfer/model_executor/models/deepseek.py"]
    Exec --> Kernels["TileLang Kernels & Ops \n deepinfer/model_executor/layers/tilelang_ops"]

    subgraph "Child Pages"
        CP1["Getting Started and Examples \n #1.1"]
        CP2["Configuration and Environment Variables \n #1.2"]
    end
```

Sources: [`README.md:1-30`](), [`deepinfer/__init__.py:1-44`]()

---

## Repository Layout

```text
DeepInfer/
├── deepinfer/             # Python core library package
│   ├── engine/            # Request lifecycle, LLMEngine, and scheduling
│   ├── entrypoints/       # High-level user APIs (LLM)
│   ├── model_executor/    # Model definitions, layers, attention, and TileLang ops
│   ├── worker/            # Worker processes, runners, KV cache management, CUDA graph
│   └── ve/                # Vision encoder and multimodal processors
├── csrc/                  # Native C++ engine, sequence management, and pybind stubs
├── examples/              # Offline inference, benchmarking, and example sweeps
├── eval/                  # Evaluation benchmarks (AIME, GPQA, HLE)
└── tests/                 # Correctness, sampler, and batch-invariance tests
```

Sources: [`README.md:1-50`](), [`deepinfer/__init__.py:1-40`]()

---

## Child Pages

- **[Getting Started and Examples](#1.1)** — Installation, build scripts (`setup.py`, `Makefile`, `build.sh`), external vendor dependencies (`DeepEP`, `DeepGEMM`, `FlashMLA`, `DeepSelect`), requirement specs, and `examples/` scripts for offline inference, benchmarking, and parameter sweeps.
- **[Configuration and Environment Variables](#1.2)** — Environment variable descriptors (`deepinfer/environ.py`), argument utilities (`arg_utils.py`), configuration loader (`config.py`), and platform selection.

Sources: [`README.md:30-85`](), [`deepinfer/environ.py:1-40`]()

---

