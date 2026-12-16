<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 1 ZML Overview · fetched 2026-11-17 -->

# ZML Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [docs/howtos/deploy_on_server.md](docs/howtos/deploy_on_server.md)
- [docs/howtos/dockerize_models.md](docs/howtos/dockerize_models.md)
- [docs/howtos/huggingface_access_token.md](docs/howtos/huggingface_access_token.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



## Purpose and Scope

This document provides a high-level introduction to ZML's architecture, core technologies, and system design. It covers the fundamental components that enable ZML to compile and execute machine learning models across multiple hardware accelerators. ZML is designed to provide a production-ready inference stack that decouples AI workloads from proprietary hardware by leveraging a unified compilation and runtime pipeline [README.md:16-22]().

As a parent overview page, this document outlines the big picture and points to detailed child pages:
- For setup, prerequisites, and tutorials, see [Getting Started](#1.1).
- For a structural map of the codebase, see [Repository Layout](#1.2).

Sources: [README.md:16-22]()

---

## What is ZML?

ZML is a high-performance AI inference stack purpose-built to decouple AI workloads from proprietary hardware [README.md:16-18](). It allows developers to write model code once in Zig and execute it at peak performance on NVIDIA, AMD, Intel, TPU, and AWS Trainium/Inferentia accelerators [README.md:20-22]().

**Core Technologies:**
- **Zig**: The primary language for the high-level API, providing systems-level control and comptime safety [zml/zml.zig:1-50]().
- **MLIR**: The compiler infrastructure used to represent and optimize computations, specifically leveraging dialects for hardware-independent operation sets [zml/zml.zig:30-31]().
- **Bazel**: A hermetic build system that manages the complex dependency graph, including LLVM, XLA, and hardware-specific SDKs [README.md:31-33]().
- **PJRT**: The "Portable JAX Runtime" C API, acting as the hardware abstraction layer for various accelerators [zml/zml.zig:11-11]().

Sources: [README.md:16-25](), [zml/zml.zig:1-50]()

---

## Technology Stack

The following diagram maps high-level ZML conceptual layers to specific code entities and files in the repository.

Title: "ZML Architecture: From Zig to Hardware"

```mermaid
graph TB
    subgraph "User & Framework Layer (Zig)"
        UserCode["Mnist model<br/>examples/mnist/mnist.zig"]
        Tensor["Tensor abstraction<br/>zml/tensor.zig"]
        NN["Neural Network Layers<br/>zml/nn.zig"]
    end
    
    subgraph "Compilation Layer (MLIR)"
        Compiler["zml.Compiler<br/>zml/Compiler.zig"]
        StableHLO["StableHLO Dialect"]
        Mosaic["Mosaic TPU Dialect<br/>zml/kernel.zig"]
    end
    
    subgraph "Runtime & Abstraction (PJRT)"
        Platform["zml.Platform<br/>zml/platform.zig"]
        Exe["zml.Exe<br/>zml/exe.zig"]
        PJRT_API["PJRT C API bindings<br/>zml/zml.zig"]
    end
    
    subgraph "Hardware Backends"
        CUDA["CUDA Runtime<br/>platforms/cuda"]
        ROCM["ROCm Runtime<br/>platforms/rocm"]
        TPU["TPU Runtime<br/>platforms/tpu"]
        CPU["CPU Runtime<br/>platforms/cpu"]
        Neuron["AWS Neuron<br/>platforms/neuron"]
    end
    
    UserCode --> Tensor
    UserCode --> NN
    NN --> Compiler
    Tensor --> Compiler
    Compiler --> StableHLO
    Compiler --> Mosaic
    StableHLO --> PJRT_API
    Platform --> PJRT_API
    PJRT_API --> Exe
    Exe --> CUDA
    Exe --> ROCM
    Exe --> TPU
    Exe --> CPU
    Exe --> Neuron
```

Sources: [zml/zml.zig:16-50](), [zml/tensor.zig:50-51](), [zml/Compiler.zig:1-30](), [zml/platform.zig:1-50](), [examples/mnist/mnist.zig:12-30]()

---

## Core Architecture

### Tensor Abstraction (`zml.Tensor`)
The `zml.Tensor` is the primary handle for developers during model definition [zml/zml.zig:51-52](). During compilation, a `Tensor` represents a node in a computational graph, carrying a `Shape` [zml/shape.zig:46-50]() and a `DataType` [zml/dtype.zig:19-21](). ZML uses tagged dimensions to allow axis-based operations instead of positional indices [README.md:148-154]().

### Compilation Pipeline
The transformation from Zig code to an executable follows a multi-step pipeline managed by `zml.Platform` and `zml.Compiler`:
1. **Tracing**: The user's forward function is executed with symbolic `zml.Tensor` objects [README.md:189-196]().
2. **MLIR Emission**: Tensor operations emit operations into an MLIR module [zml/zml.zig:33-33]().
3. **Partitioning & Sharding**: Sharding constraints are applied via `zml.Sharding` to manage multi-device execution [zml/exe.zig:22-26]().
4. **PJRT Compilation**: The MLIR module is compiled by the hardware-specific PJRT client into a `zml.Exe` [zml/exe.zig:16-19](), [zml/platform.zig:41-43]().

Sources: [zml/zml.zig:33-52](), [zml/exe.zig:16-26](), [zml/platform.zig:41-43](), [README.md:189-196]()

---

## System Components Mapping

The following table and diagram map concepts to code entities within the ZML codebase.

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Execution Handle** | `zml.Exe` | [zml/exe.zig:16]() |
| **Hardware Instance** | `zml.Platform` | [zml/platform.zig:41]() |
| **Model Weight Store** | `zml.io.TensorStore` | [zml/io.zig:26]() |
| **Tensor Metadata** | `zml.Shape` | [zml/shape.zig:46]() |
| **On-Device Memory** | `zml.Buffer` | [zml/buffer.zig:17]() |
| **Host Memory** | `zml.Slice` | [zml/slice.zig:21]() |

Title: "Code Entity Space: Model Execution Flow"

```mermaid
graph LR
    subgraph "Initialization"
        PlatformInit["zml.Platform.auto()<br/>zml/platform.zig"]
        Store["zml.io.TensorStore<br/>zml/io.zig"]
    end

    subgraph "Compilation"
        Compile["zml.Compiler.compile()<br/>zml/zml.zig"]
        ExeInit["zml.Exe.init()<br/>zml/exe.zig"]
    end

    subgraph "Execution"
        Load["zml.io.TensorStore.View<br/>zml/io.zig"]
        Bufferized["zml.Bufferized<br/>zml/zml.zig"]
        Args["zml.Exe.Arguments<br/>zml/exe.zig"]
        Results["zml.Exe.Results<br/>zml/exe.zig"]
    end

    PlatformInit --> Compile
    Store --> Load
    Load --> Bufferized
    Compile --> ExeInit
    ExeInit --> Args
    Bufferized --> Args
    Args --> Results
```

Sources: [zml/platform.zig:41-43](), [zml/exe.zig:16-80](), [zml/io.zig:26-37](), [zml/zml.zig:31-52]()

---

## Design Philosophy

- **Performance First**: By using Zig and MLIR, ZML avoids Python runtime overhead during inference, compiling directly to accelerator machine code [README.md:18-22]().
- **Hardware Agnostic**: The use of PJRT and StableHLO ensures that models are portable across hardware vendors [README.md:18-22](), [zml/platform.zig:1-42]().
- **Separation of Concerns**: ZML explicitly separates shapes (`zml.Shape`), host data (`zml.Slice`), device data (`zml.Buffer`), and graph nodes (`zml.Tensor`) [zml/zml.zig:17-52]().
- **Parallelism by Design**: Weight loading and execution support multi-chunk DMA and parallel loading to minimize startup latency [README.md:173-178]().

Sources: [README.md:18-22](), [zml/zml.zig:17-52]()

---

## Roadmap and Child Pages

For detailed deep-dives into specific subsystems of ZML, refer to the following child pages and documentation sections:
- **[Getting Started](#1.1)** — Setup, prerequisites, running the first example, bazel invocations, and tutorials.
- **[Repository Layout](#1.2)** — Map of top-level directories (`zml/`, `pjrt/`, `mlir/`, `kernels/`, `platforms/`, `examples/`, etc.).

Sources: [README.md:200-214]()

---

