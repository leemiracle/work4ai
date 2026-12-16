<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/BitNet · page 1 BitNet.cpp Overview · fetched 2026-11-22 -->

# BitNet.cpp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



## Purpose

BitNet.cpp is the official inference framework for 1-bit LLMs such as BitNet b1.58. It provides optimized kernels for fast, lossless inference on CPU and GPU; NPU support is described as planned. This page gives a high-level overview. For model and hardware compatibility, see [Supported Models and Hardware](#1.1); for performance comparisons, see [Performance Benchmarks](#1.2).

Sources: [README.md:50-56]()

## Key Capabilities

BitNet.cpp focuses on efficient inference for 1-bit models, with CPU and GPU support and optimized kernels. The project also reports CPU performance and energy-efficiency gains; detailed comparisons belong on [Performance Benchmarks](#1.2). Model families, embedding models, CPU architectures, and kernel types are covered in [Supported Models and Hardware](#1.1).

| Capability | High-level description |
|---|---|
| 1-bit LLM inference | Framework for models such as BitNet b1.58 |
| CPU and GPU inference | Optimized kernels are available for both; NPU support is planned |
| Embedding models | The README announces BitNet-embedding-0.6B and BitNet-embedding-270M, including I2_S conversion support on x86 CPUs |

Sources: [README.md:20-26](), [README.md:50-56]()

## Architecture Overview

At a high level, the repository describes BitNet.cpp as an inference framework and points to separate materials for CPU optimization, GPU inference, and embedding conversion. The diagram connects these user-facing areas to the named documentation and repository paths; it does not imply a detailed internal call sequence.

### System Component Architecture

```mermaid
flowchart LR
    User["Inference user"] --> Framework["BitNet.cpp inference framework"]
    Framework --> CPU["CPU inference"]
    Framework --> GPU["GPU inference"]
    Framework --> Embedding["Embedding models"]
    CPU --> CPU_README["src/README.md"]
    GPU --> GPU_README["gpu/README.md"]
    Embedding --> EMB_GUIDE["docs/bitnet-embeddings-i2s-guide.md"]
```

Sources: [README.md:26-30](), [README.md:50-54]()

### Documentation and Code-Entity Map

```mermaid
flowchart TB
    OVERVIEW["BitNet.cpp Overview"] --> README["README.md"]
    README --> CPU["CPU inference optimization"]
    README --> GPU["GPU inference kernel"]
    README --> EMB["Embedding conversion and inference"]
    CPU --> SRC["src/README.md"]
    GPU --> GPU_PATH["gpu/README.md"]
    EMB --> GUIDE["docs/bitnet-embeddings-i2s-guide.md"]
```

Sources: [README.md:26-30](), [README.md:50-54]()

## Core Components

### Inference Framework

The README characterizes BitNet.cpp as the official inference framework for 1-bit LLMs and highlights CPU and GPU inference. Details of the implementation are outside the scope of this overview; see [Technical Architecture](#4) in the wiki for the deeper system description.

Sources: [README.md:50-56]()

### Model and Embedding Support

The README highlights BitNet-b1.58-2B-4T as an official language model and announces the BitNet-embedding-0.6B and BitNet-embedding-270M models. For the supported model list, CPU architectures, and kernel types, see [Supported Models and Hardware](#1.1).

Sources: [README.md:20-24](), [README.md:32-34](), [README.md:60-68](), [README.md:75-88]()

### CPU and GPU Optimization

The project describes optimized inference kernels for CPU and GPU. It also points to CPU inference optimization work and an official GPU inference kernel. This overview does not detail kernel internals; see [Technical Architecture](#4). For reported performance results, see [Performance Benchmarks](#1.2).

Sources: [README.md:28-30](), [README.md:50-56]()

## Supported Models

The README identifies BitNet-b1.58-2B-4T as an official BitNet b1.58 model and lists two embedding models. The child page [Supported Models and Hardware](#1.1) covers model coverage, compatible CPU architectures, and kernel types in more detail.

Sources: [README.md:32-34](), [README.md:60-68](), [README.md:75-88]()

## Typical Workflow

At a high level, users select a supported model and run it with BitNet.cpp on a supported CPU or GPU. Model preparation and inference steps are documented in the wiki’s [Getting Started](#2) and [Running Inference](#3) sections.

Sources: [README.md:50-54]()

## Key Design Principles

The README emphasizes fast, lossless inference for 1-bit models and optimized kernels for CPU and GPU. It also reports energy reductions alongside CPU speedups. The implementation details and benchmark methodology are left to the relevant child pages.

Sources: [README.md:50-56]()

## Related Documentation

- For supported models, CPU architectures, and kernel types: [Supported Models and Hardware](#1.1)
- For CPU performance and energy comparisons: [Performance Benchmarks](#1.2)
- For installation and model setup: [Getting Started](#2)
- For inference modes and deployment: [Running Inference](#3)
- For implementation details: [Technical Architecture](#4)

Sources: [README.md:50-56]()

---

