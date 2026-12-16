<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT.md](AGENT.md)
- [QA_BEFORE_RELEASES.md](QA_BEFORE_RELEASES.md)
- [README.md](README.md)
- [ds4.c](ds4.c)
- [ds4_metal.m](ds4_metal.m)
- [tests/dspark_acceptance_fixture.sh](tests/dspark_acceptance_fixture.sh)

</details>



## Purpose and scope

DwarfStar (`ds4`) is a small, native inference system aimed at running a deliberately selected set of large language models on hardware people can own. It is specialized rather than a general-purpose GGUF runner: it expects GGUF files produced for the project and optimizes the model-loading, prompt-rendering, and inference paths around its supported models [README.md:5-19](). This page introduces the project’s design, model and backend coverage, and major executable components; follow the child pages for implementation and setup details.

Sources: [README.md:5-19]()

## Design philosophy

The project prioritizes a narrow, readable implementation, correctness, and performance on its intended hardware. Its production path is designed around whole-model Metal graph inference; CUDA, distributed inference, and SSD streaming are important paths to preserve, while CPU inference is intended for reference and debugging. Model loading is mmap-backed for the default Metal path, and SSD streaming can make larger models practical when RAM is limited [AGENT.md:9-14](). The project also keeps public APIs narrow, avoids C++, and tests integration across model loading, prompt rendering, tool calls, KV state, the HTTP server, and the coding agent [AGENT.md:16-24](), [README.md:17-19]().

Model support is intentionally opportunistic: the focus is on useful open-weight models for personal machines and workstations, rather than comprehensive compatibility with arbitrary GGUF files [README.md:12-15](), [README.md:31-33](). For build prerequisites, hardware guidance, and a first inference, see [Getting Started](#1.1). For repository structure and design constraints, see [Project Layout and Design Principles](#1.2).

Sources: [AGENT.md:9-24](), [README.md:12-19](), [README.md:31-33]()

## Major components

DwarfStar combines a model-focused inference engine with hardware backends and user-facing programs. The engine owns model loading, tokenization, reference CPU code, Metal graph scheduling, sessions, and disk-cache payload serialization; the CLI, server, and agent provide distinct ways to use it [AGENT.md:31-40](). The repository also includes tools and data for GGUF, imatrix, quality, and speed [README.md:17-19]().

### Natural language concepts mapped to code entities

This map connects user-facing roles to the named source files and engine concepts described in the repository guidance.

**Frontend and engine mapping**

```mermaid
graph TD
    subgraph "User-facing programs"
        User["Local inference user"] --> CLI["ds4_cli.c"]
        APIUser["HTTP API client"] --> Server["ds4_server.c"]
        AgentUser["Coding-agent user"] --> Agent["ds4_agent.c"]
    end
    subgraph "Engine"
        CLI --> Public["ds4.h public API"]
        Server --> Public
        Agent --> Public
        Public --> Model["ds4.c model loading and tokenizer"]
        Public --> Session["ds4.c sessions and KV state"]
    end
```

Sources: [AGENT.md:31-40]()

### Natural language concepts mapped to backends

The engine’s hardware paths map to the runtime files and kernel directory named in the project guidance. The README identifies Metal, NVIDIA CUDA, and ROCm as supported hardware backends [AGENT.md:38-40](), [README.md:21-25]().

**Hardware backend mapping**

```mermaid
graph LR
    Engine["ds4.c inference engine"] --> Metal["ds4_metal.m"]
    Engine --> CUDA["ds4_cuda.cu"]
    Engine --> ROCm["ds4_rocm.cu"]
    Metal --> Kernels["metal/*.metal"]
    CUDA --> NVIDIA["NVIDIA CUDA hardware"]
    ROCm --> AMD["ROCm hardware"]
    Metal --> Apple["Apple Metal hardware"]
```

Sources: [AGENT.md:33-40](), [README.md:21-25]()

### Engine and backends

| Component | Role |
|---|---|
| `ds4.c` | Model loading, tokenizer, CPU reference code, Metal graph scheduling, sessions, and disk-cache payload serialization [AGENT.md:33-34](). |
| `ds4_metal.m` and `metal/*.metal` | Objective-C Metal runtime and compute kernels [AGENT.md:38-39](). |
| `ds4_cuda.cu` | CUDA backend; the README highlights NVIDIA systems, including DGX Spark and multi-GPU setups [AGENT.md:10](), [README.md:24-25](). |
| `ds4_rocm.cu` | ROCm backend, including Strix Halo systems [AGENT.md:10](), [README.md:25-25](). |

Metal is the primary target. CUDA and ROCm extend the hardware range to NVIDIA and AMD systems, while SSD streaming provides an option for machines with less RAM than a model requires [README.md:21-25](), [AGENT.md:11-11](). The [GPU Backends](#3) section of the wiki covers backend capabilities and implementation details.

Sources: [AGENT.md:9-12](), [AGENT.md:33-40](), [README.md:21-25]()

### User-facing binaries and tools

The primary user-facing runtime programs include `ds4` for interactive or one-shot local inference, `ds4-server` for HTTP inference, and `ds4-agent` for coding-agent use [README.md:109-120](). The repository’s stated integration coverage includes model loading, prompt rendering, tool calls, KV state, the HTTP server, and the coding agent [README.md:17-19](). The project also includes tools and data for GGUF, imatrix, quality, and speed [README.md:17-19]().

| Program or tool | High-level purpose |
|---|---|
| `ds4` | CLI and local inference entry point [README.md:109-120](). |
| `ds4-server` | HTTP server entry point [README.md:115-118](). |
| `ds4-agent` | Coding-agent entry point [README.md:115-117](). |
| `ds4-bench`, `ds4-eval`, `ds4_test` | Refer to the wiki’s [Offline Tooling](#6) and [Testing and Validation](#5) sections for these project utilities. |

Sources: [README.md:17-19](), [README.md:109-120]()

## Supported models and hardware

DwarfStar targets DeepSeek V4 Flash, DeepSeek V4.1 Flash, DeepSeek V4 PRO, GLM 5.2 and 5.3, GLM 5.3 Flash, and Qwen3.8 Flash Next [README.md:8-12](). The README describes model support as selective and subject to change as better replacements become available [README.md:31-33](). For the model-family overview and architecture-specific notes, see [Supported Models and Architectures](#1.3).

| Model family | High-level coverage |
|---|---|
| DeepSeek V4 Flash | A primary optimization target; the README also identifies an experimental vision model [README.md:8-10](). |
| DeepSeek V4.1 Flash | Supported on Metal and for text inference on CUDA [README.md:9-11](). |
| DeepSeek V4 PRO | Listed among the additionally supported model families [README.md:11-12](). |
| GLM 5.2, GLM 5.3, and GLM 5.3 Flash | Listed among the supported model families [README.md:11-12](). |
| Qwen3.8 Flash Next | Supported on Metal and CUDA [README.md:12-12](). |

The three GPU backend families are Metal, CUDA, and ROCm. The README calls Metal the primary target, identifies NVIDIA CUDA—including DGX Spark and multi-GPU systems—and notes ROCm support for Strix Halo systems [README.md:21-25](). For platform setup and build targets, see [Getting Started](#1.1); for backend design, see [GPU Backends](#3).

Sources: [README.md:8-12](), [README.md:21-25](), [README.md:31-33]()

## How the pieces fit together

A client uses one of the frontends to submit a prompt; the engine manages model and session state, then relies on a hardware backend for accelerated inference. This is a high-level relationship: the project’s design guidance assigns model and session responsibilities to `ds4.c`, frontend responsibilities to the CLI, server, and agent files, and runtime responsibilities to the backend files [AGENT.md:31-40]().

**Request path from interface to backend**

```mermaid
sequenceDiagram
    participant User as "User or client"
    participant Frontend as "ds4_cli.c or ds4_server.c or ds4_agent.c"
    participant API as "ds4.h public API"
    participant Engine as "ds4.c model and session logic"
    participant Backend as "ds4_metal.m or ds4_cuda.cu or ds4_rocm.cu"
    User->>Frontend: "Submit prompt"
    Frontend->>API: "Use inference API"
    API->>Engine: "Manage model and session state"
    Engine->>Backend: "Run hardware inference"
    Backend-->>Frontend: "Return inference results"
    Frontend-->>User: "Display or stream response"
```

Sources: [AGENT.md:31-40]()

The broader project workflow extends beyond runtime inference: it includes model and GGUF preparation, quality and speed tooling, and integration testing [README.md:17-19](). The wiki’s child pages separate these topics so this overview can stay focused on component boundaries.

Sources: [README.md:17-19]()

## Next steps

- **[Getting Started](#1.1)** — Build targets, model downloads, hardware requirements, and first inference.
- **[Project Layout and Design Principles](#1.2)** — Repository organization and implementation constraints.
- **[Supported Models and Architectures](#1.3)** — Model-family and architecture details.
- **[Core Engine](#2)** — Engine, sessions, loading, persistence, and inference subsystems.
- **[GPU Backends](#3)** — Metal, CUDA, and ROCm implementation overviews.
- **[Interfaces: CLI, HTTP Server, and Agent](#4)** — User-facing runtime programs.
- **[Testing and Validation](#5)** — Test infrastructure and release validation.
- **[Offline Tooling](#6)** — Model preparation, quality scoring, benchmarking, and evaluation.

Sources: [README.md:17-19](), [AGENT.md:31-49]()

---

