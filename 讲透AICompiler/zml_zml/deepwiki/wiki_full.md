# Page: ZML Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/howtos/deploy_on_server.md](docs/howtos/deploy_on_server.md)
- [docs/howtos/dockerize_models.md](docs/howtos/dockerize_models.md)
- [docs/howtos/howto_torch2zml.md](docs/howtos/howto_torch2zml.md)
- [docs/howtos/huggingface_access_token.md](docs/howtos/huggingface_access_token.md)
- [docs/learn/concepts.md](docs/learn/concepts.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [docs/tutorials/write_first_model.md](docs/tutorials/write_first_model.md)

</details>



## Purpose and Scope

This page covers the prerequisites, setup instructions, Bazel build configurations, and initial execution workflows for ZML applications. It bridges high-level user intentions with concrete code entities in the ZML codebase, detailing how user commands translate into Bazel invocations, platform resolutions, model compilations, and execution loops.

Sources: `README.md:27-125` [README.md](), `docs/tutorials/getting_started.md:1-139` [docs/tutorials/getting_started.md]()

---

## Prerequisites and Environment Setup

ZML relies on [Bazel](https://bazel.build) as its build system and package manager. To ensure reproducible builds across development and production environments, the use of `bazelisk` (the official Bazel version manager) is required.

### System-Specific Installation

* **macOS**:
  ```bash
  brew install bazelisk
  ```
* **Linux**:
  ```bash
  curl -L -o /usr/local/bin/bazel 'https://github.com/bazelbuild/bazelisk/releases/download/v1.28.0/bazelisk-linux-amd64'
  chmod +x /usr/local/bin/bazel
  ```

After installing Bazel, clone the ZML repository to your local workspace:
```bash
git clone https://github.com/zml/zml.git
cd zml/
```

Sources: `README.md:29-46` [README.md](), `docs/tutorials/getting_started.md:6-18` [docs/tutorials/getting_started.md]()

---

## Running the First Smoke Test: MNIST

The quickest way to verify a correct installation is running the MNIST digit classification example (`//examples/mnist`). This target downloads a pretrained model, compiles it, initializes the runtime weights, and executes inference on a test sample.

```bash
bazel run //examples/mnist
```

### Architectural Data Flow: MNIST Smoke Test
The following diagram connects the natural language intent of running MNIST to the underlying system components and code entities within the repository.

```mermaid
graph TD
    UserCmd["User Invocation: bazel run //examples/mnist"] --> BazelBuild["Bazel Build Engine"]
    BazelBuild --> MainEntry["Entrypoint: examples/mnist/main.zig"]
    MainEntry --> PlatformInit["Platform Setup: zml.Platform.auto()"]
    PlatformInit --> TensorStore["Load Weights: zml.io.TensorStore"]
    TensorStore --> ModelComp["Compile Model: platform.compile()"]
    ModelComp --> ExecRun["Execute Inference: zml.Executable.call()"]
    ExecRun --> Output["Console Classification Result"]

    sub-graph "Code Entity Space"
        MainEntry
        PlatformInit
        TensorStore
        ModelComp
        ExecRun
    end
```
Sources: `README.md:47-57` [README.md](), `docs/tutorials/getting_started.md:40-54` [docs/tutorials/getting_started.md]()

---

## Large Language Model (LLM) Quickstart

For testing larger workloads, ZML provides a unified LLM inference CLI at [`//examples/llm`](README.md), supporting models such as Llama 3.1/3.2, Qwen 3.5, and LFM 2.5.

### Authenticating with Hugging Face (Gated Models)
Models like Meta Llama require access approval on Hugging Face and token authentication:
```bash
bazel run //tools/hf -- auth login
```
Alternatively, store the token via the `HF_TOKEN` environment variable or write it directly to the standard credential location (`$HOME/.cache/huggingface/token`) [docs/howtos/huggingface_access_token.md:1-25]().

### Executing LLM Inference
* **Run with a single prompt**:
  ```bash
  bazel run //examples/llm -- --model=hf://meta-llama/Llama-3.2-1B-Instruct --prompt="What is the capital of France?"
  ```
* **Open the interactive chat loop**:
  ```bash
  bazel run //examples/llm -- --model=hf://meta-llama/Llama-3.2-1B-Instruct
  ```

Sources: `README.md:58-91` [README.md](), `docs/tutorials/getting_started.md:55-94` [docs/tutorials/getting_started.md]()

---

## Bazel Invocations and Hardware Acceleration Flags

ZML abstracts hardware targets through compile-time configuration flags passed to Bazel. By default, ZML targets the host CPU, but accelerators can be enabled using custom flags under the `@zml//platforms` package.

### Available Platform Flags
* **NVIDIA CUDA**: `--@zml//platforms:cuda=true`
* **AMD RoCM**: `--@zml//platforms:rocm=true`
* **Intel OneAPI**: `--@zml//platforms:oneapi=true`
* **Google TPU**: `--@zml//platforms:tpu=true`
* **AWS Trainium / Inferentia 2**: `--@zml//platforms:neuron=true`
* **Disable Host CPU Compilation**: `--@zml//platforms:cpu=false` (reduces compilation times when targeting accelerators exclusively).

### Example: Running LLMs on NVIDIA CUDA
```bash
bazel run --config=release //examples/llm \
          --@zml//platforms:cuda=true \
          -- \
          --model=hf://meta-llama/Llama-3.2-1B-Instruct \
          --prompt="Write a haiku about Zig"
```

Sources: `README.md:92-120` [README.md](), `docs/tutorials/getting_started.md:101-125` [docs/tutorials/getting_started.md]()

---

## Model Lifecycle & Execution Flow

Understanding how a ZML program transitions from metadata structures to active hardware buffers is critical for debugging and writing custom models.

### Architectural Data Flow: Model Lifecycle
The diagram below bridges the conceptual phases of model execution to their concrete code counterparts in ZML.

```mermaid
graph TD
    Step1["1. Read Weights Shape"] --> TensorMeta["Code Entity: zml.Shape"]
    TensorMeta --> Step2["2. Instantiate Model Struct"]
    Step2 --> ModelStruct["Code Entity: struct with zml.Tensor fields"]
    ModelStruct --> Step3["3. Compile forward() Function"]
    ModelStruct --> CompileFn["Code Entity: zml.Platform.compile()"]
    CompileFn --> Exec["Code Entity: zml.Executable"]
    Exec --> Step4["4. Bufferize Weights & Inputs"]
    Step4 --> Buffers["Code Entity: zml.Buffer / zml.Bufferized()"]
    Buffers --> Step5["5. Invoke Execution"]
    Step5 --> CallFn["Code Entity: zml.Executable.call()"]
    CallFn --> Step6["6. Fetch Results to Host"]
    Step6 --> Slice["Code Entity: zml.Slice"]

    sub-graph "Code Entity Space"
        TensorMeta
        ModelStruct
        CompileFn
        Exec
        Buffers
        CallFn
        Slice
    end
```
Sources: `docs/learn/concepts.md:4-146` [docs/learn/concepts.md]()

---

## Pointers to Tutorials and Further Documentation

To continue learning ZML development, consult the core tutorial set located in the `docs/` directory:

* **Writing Your First Model**: Step-by-step guide to constructing custom neural network layers and integrating them with Bazel [docs/tutorials/write_first_model.md:1-45]().
* **Simplifying Dimension Handling**: Working with tagged dimensions (`zml.Shape`, axis resolution) [docs/tutorials/working_with_tensors.md:1-7]().
* **ZML Concepts**: Deep dive into the relationship between `zml.Tensor`, `zml.Buffer`, `zml.Slice`, and `zml.Executable` [docs/learn/concepts.md:1-50]().
* **Deploying on a Server**: Instructions on cross-compiling models and generating compressed TAR artifacts for remote accelerators [docs/howtos/deploy_on_server.md:1-50]().

Sources: `README.md:200-214` [README.md](), `docs/README.md:1-31` [docs/README.md]()

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [bazel/zig_options.bzl](bazel/zig_options.bzl)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [examples/llm/models/qwen3_5_moe/model.zig](examples/llm/models/qwen3_5_moe/model.zig)
- [platforms/BUILD.bazel](platforms/BUILD.bazel)
- [platforms/cpu/cpu.zig](platforms/cpu/cpu.zig)
- [platforms/cuda/cuda.zig](platforms/cuda/cuda.zig)
- [platforms/metal/metal.zig](platforms/metal/metal.zig)
- [platforms/neuron/neuron.zig](platforms/neuron/neuron.zig)
- [platforms/platforms.zig](platforms/platforms.zig)
- [platforms/rocm/rocm.zig](platforms/rocm/rocm.zig)
- [platforms/tpu/tpu.zig](platforms/tpu/tpu.zig)
- [third_party/arocc/arocc.bazel](third_party/arocc/arocc.bazel)
- [tools/zls.sh](tools/zls.sh)
- [zml/BUILD.bazel](zml/BUILD.bazel)
- [zml/moe/moe.zig](zml/moe/moe.zig)
- [zml/moe/triton.zig](zml/moe/triton.zig)
- [zml/moe/triton_kernels/triton_kernels.zig](zml/moe/triton_kernels/triton_kernels.zig)
- [zml/safetensors.zig](zml/safetensors.zig)

</details>



This page provides a comprehensive technical map of the top-level directories in the ZML repository (`https://github.com/zml/zml`). It details what lives in each directory, how the components interact during compilation and execution, and where key code entities are defined within the codebase architecture.

---

## Top-Level Directory Map

The ZML codebase is structured into modular top-level directories separating the core tensor engine, compilation logic, device runtimes, kernel Domain Specific Languages (DSLs), standard library extensions, and example applications.

| Directory | Primary Role & Contents |
| :--- | :--- |
| `zml/` | Core inference engine: tensors (`tensor.zig`), compilation (`Compiler.zig`), neural network layers (`nn.zig`), operations (`ops.zig`), and quantization (`quantization.zig`). |
| `pjrt/` | PJRT (Plugin-based JIT Runtime) C API bindings and client/device abstraction headers. |
| `mlir/` | Zig bindings for the MLIR C-API, StableHLO dialect wrappers, and custom dialect definitions. |
| `kernels/` | Embedded kernel DSLs and builders for hardware-accelerated code generation (`triton`, `cute`, `cuda_tile`, `mosaic_tpu`, `fly`). |
| `platforms/` | Hardware acceleration runtime plugins and detection routines (`cpu`, `cuda`, `rocm`, `tpu`, `neuron`, `oneapi`, `metal`). |
| `examples/` | Working reference applications and playground utilities, including large language model inference (`examples/llm`) and MNIST. |
| `bin/` | System binaries and monitoring tools, notably `zml-smi`. |
| `stdx/` | Extended Zig standard library providing CLI parsing (`stdx.flags`), process utilities, formatting, and protobuf bindings. |
| `vfs/` | Virtual File System layer supporting local files, HTTP(S), Hugging Face (`hf`), Amazon S3 (`s3`), and Google Cloud Storage (`gs`). |
| `third_party/` | External dependency checkouts, build rules, and patches (XLA, IREE, CUTLASS, FlashAttention, etc.). |
| `tools/` | Developer utilities, Hub download scripts (`tools/hf`), and trace converters (`tools/xspace_to_perfetto`). |

Sources: `zml/BUILD.bazel:76-192`, `platforms/BUILD.bazel:5-13`, `examples/io/main.zig:32-55`

---

## Architectural Layout and Component Flow

The following diagram maps high-level system responsibilities to specific code directories and modules within ZML:

```mermaid
graph TD
    subgraph CoreEngine ["zml/ (Core Inference Engine)"]
        Tensor["tensor.zig"]
        Compiler["Compiler.zig"]
        NN["nn.zig"]
        MoE["moe/moe.zig"]
    end

    subgraph Runtimes ["platforms/ & pjrt/"]
        CPU["platforms/cpu/cpu.zig"]
        CUDA["platforms/cuda/cuda.zig"]
        ROCm["platforms/rocm/rocm.zig"]
        PJRTAPI["pjrt/ (C API Bindings)"]
    end

    subgraph Compilation ["mlir/ & kernels/"]
        MLIRBindings["mlir/ (MLIR C-API)"]
        TritonDSL["kernels/triton/"]
        CuTeDSL["kernels/cute/"]
    end

    subgraph IOAndTools ["vfs/ & tools/"]
        VFSLayer["vfs/ (Remote Streamers)"]
        Safetensors["zml/safetensors.zig"]
    end

    Tensor --> Compiler
    Compiler --> MLIRBindings
    MLIRBindings --> TritonDSL
    MLIRBindings --> CuTeDSL
    MoE --> TritonDSL
    Compiler --> PJRTAPI
    PJRTAPI --> CUDA
    PJRTAPI --> ROCm
    PJRTAPI --> CPU
    VFSLayer --> Safetensors
    Safetensors --> Tensor
```

Sources: `zml/BUILD.bazel:76-192`, `platforms/cuda/cuda.zig:81-132`, `platforms/rocm/rocm.zig:37-73`, `zml/safetensors.zig:22-65`

---

## Detailed Directory Breakdown

### 1. `zml/` — Core Library
The `zml/` directory houses the primary Zig API for tensor computations, model training, and inference. Key files include:
* `tensor.zig`: Defines `zml.Tensor`, the fundamental multi-dimensional array abstraction [zml/BUILD.bazel:133]().
* `Compiler.zig`: Manages function tracing and MLIR graph lowering [zml/BUILD.bazel:79]().
* `nn.zig`: Neural network primitives such as `Linear`, `LayerNorm`, and token embedding [zml/BUILD.bazel:123]().
* `moe/`: Mixture of Experts subsystems, expert routing, and backend dispatch via `zml.moe.Backend.auto` [zml/moe/moe.zig:46-100].
* `safetensors.zig`: SafeTensors format parsing and weight registry indexing [zml/safetensors.zig:22-65].

Sources: `zml/BUILD.bazel:76-192`, `zml/moe/moe.zig:46-100`, `zml/safetensors.zig:22-65`

### 2. `pjrt/` and `mlir/` — Runtimes and Compilers
* `pjrt/`: Contains Zig bindings to the PJRT C API, handling API discovery, client initialization, buffer allocation across devices, and execution context management.
* `mlir/`: Implements Zig wrappers around MLIR C-API types and registers dialects such as StableHLO, `func`, `arith`, `scf`, and hardware-specific dialects (`nvvm`, `mosaic_tpu`, `cuda_tile`).

Sources: `zml/BUILD.bazel:164-169`, `platforms/BUILD.bazel:84-96`

### 3. `kernels/` — Embedded DSLs
The `kernels/` directory contains domain-specific languages embedded in Zig that emit MLIR or lower-level kernel IR for GPU/TPU execution:
* `kernels/triton/`: Triton compiler bindings and Python-to-Zig kernel ports [zml/moe/triton_kernels/triton_kernels.zig:1-12].
* `kernels/cute/`: CuTe DSL builder for NVIDIA tensor-core layouts [zml/BUILD.bazel:160]().
* `kernels/cuda_tile/`: CUDA Tile DSL bindings [zml/BUILD.bazel:159]().
* `kernels/mosaic_tpu/`: Google TPU Mosaic Pallas pipeline definitions [zml/BUILD.bazel:162]().
* `kernels/fly/`: Fly DSL targeting AMD ROCm GPUs [zml/BUILD.bazel:161]().

Sources: `zml/BUILD.bazel:159-163`, `zml/moe/triton_kernels/triton_kernels.zig:1-12`

### 4. `platforms/` — Hardware Acceleration
The `platforms/` directory abstracts heterogeneous hardware backends. Each subdirectory provides sandbox assembly, driver compatibility probes, and dynamic loading shins for PJRT plugins:
* `platforms/cpu/`: CPU execution plugin via XLA [platforms/cpu/cpu.zig:17-43].
* `platforms/cuda/`: NVIDIA CUDA integration, NVTX tracing, compatibility probe execution, and sandbox environment configuration [platforms/cuda/cuda.zig:81-132].
* `platforms/rocm/`: AMD ROCm/HIP integration, environment setup (`DEBUG_HIP_FORCE_GRAPH_QUEUES`), and library loading [platforms/rocm/rocm.zig:37-73].
* `platforms/tpu/`, `platforms/neuron/`, `platforms/oneapi/`, `platforms/metal/`: Specialized backends for Google TPU, AWS Trainium/Inferentia, Intel Level-Zero, and Apple Silicon.

Sources: `platforms/BUILD.bazel:5-13`, `platforms/cuda/cuda.zig:81-132`, `platforms/rocm/rocm.zig:37-73`, `platforms/cpu/cpu.zig:17-43`

### 5. `examples/`, `bin/`, and `tools/`
* `examples/`: Full applications demonstrating ZML usage, including `examples/llm` (large language model inference runner), `examples/mnist`, and `examples/io` (VFS playground CLI) [BUILD.bazel:34-47, examples/io/main.zig:12-25].
* `bin/`: System executables, notably `bin/zml-smi` for GPU/accelerator monitoring and diagnostics [BUILD.bazel:38]().
* `tools/`: Hub download scripts (`tools/hf`) and profiling converters (`tools/xspace_to_perfetto`).

Sources: `BUILD.bazel:34-47`, `examples/io/main.zig:12-25`

### 6. `stdx/`, `vfs/`, and `third_party/`
* `stdx/`: Extended standard library providing TigerBeetle-style CLI parsing (`stdx.flags`), process utilities, and `upb` protobuf integration [zml/BUILD.bazel:1-15, 172].
* `vfs/`: Virtual File System supporting scheme registration (`file`, `https`, `hf`, `s3`, `gs`) for streaming weights directly into model loaders [examples/io/main.zig:50-54].
* `third_party/`: External repositories, upstream dependencies, and patch sets (XLA, IREE, CUTLASS, FlashAttention) managed via Bazel.

Sources: `zml/BUILD.bazel:1-15, 172`, `examples/io/main.zig:50-54`

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



This page provides an overview of the fundamental building blocks that make up ZML's architecture. These components form the foundation for representing tensors, executing neural network layers, compiling code via MLIR, managing shapes, and applying advanced quantization schemes.

For detailed information, refer to the child pages linked throughout this document.

## Tensor System

The `Tensor` struct defined in `zml/tensor.zig` is the cornerstone of ZML's computation abstraction. Tensors represent nodes in a computation graph during compilation rather than immediate concrete memory buffers. 

A `Tensor` encapsulates:
*   `id`: A unique identifier (`Tensor.Id`) generated via atomic increments [zml/tensor.zig:26-42]().
*   `_shape`: Comprehensive metadata wrapping a `Shape` instance [zml/tensor.zig:31]().
*   `_value`: An optional pointer to an `mlir.Value` representing the tensor within the MLIR IR [zml/tensor.zig:32]().

Operations on tensors allow shape inspection (`shape`, `dtype`, `rank`, `count`, `byteSize`) [zml/tensor.zig:53-75](), axis tagging, and sharding specification through methods like `withPartitioning` [zml/tensor.zig:156-187]().

For details, see [Tensor System](#2.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TensorAbstraction[""Tensor Abstraction""]
        ShapeMetadata[""Shape and Dtype Metadata""]
    end
    
    subgraph "Code Entity Space"
        TensorStruct[""Tensor struct<br/>zml/tensor.zig:25""]
        InitFn[""Tensor.init / fromShape<br/>zml/tensor.zig:36-44""]
        ResultFn[""Tensor._result / fromMlirValue<br/>zml/tensor.zig:80-97""]
        ShapeObj[""Shape struct<br/>zml/shape.zig:13""]
    end
    
    TensorAbstraction --> TensorStruct
    TensorStruct --> InitFn
    TensorStruct --> ResultFn
    TensorStruct --> ShapeObj
    ShapeMetadata --> ShapeObj
```
Sources: [zml/tensor.zig:25-112](), [zml/shape.zig:13-162]()

## Neural Network Layers

The neural network subsystem in `zml/nn.zig` defines common building blocks such as `Linear`, token embeddings, normalization layers, and attention mechanisms. Layers are typically implemented as structs that hold weights and biases as `Tensor` instances and provide a `forward` method [zml/nn.zig:20-73]().

For example, the `Linear` layer supports standard matrix multiplication with bias addition, as well as specialized quantized forward passes (`forwardQuantized` and `scaledDot`) which interface directly with hardware-accelerated instructions [zml/nn.zig:46-72]().

For details, see [Neural Network Layers](#2.2).

Sources: [zml/nn.zig:20-73]()

## Compilation System

ZML's compilation system translates high-level Zig tensor operations into optimized executables using MLIR and PJRT. The compilation context traces operations, builds MLIR blocks, and applies transformations via stable dialects (such as StableHLO and Shardy/GSPMD partitioners).

Functions are compiled using compiler entry points that capture typed arguments, lower them into MLIR IR modules, and compile them down to backend-specific executables (`zml.Exe`).

For details, see [Compilation System](#2.3).

Sources: [zml/tensor.zig:156-187](), [zml/ops.zig:25-174]()

## Operations and Control Flow

ZML provides a comprehensive suite of mathematical operations, reductions, and multi-device collectives in `zml/ops.zig`. 

For instance, `zml.ops.allReduce` handles distributed reduction across multiple compute replicas by building a custom reduction block and emitting a StableHLO collective operation [zml/ops.zig:25-174](). Control flow primitives (such as conditional execution and loops) and custom FFI integrations are managed through similar MLIR-lowering mechanisms.

For details, see [Operations and Control Flow](#2.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        DistributedReduction[""Distributed All-Reduce Operation""]
        CustomReductionLogic[""Reducer Block Logic""]
    end
    
    subgraph "Code Entity Space"
        AllReduceFn[""zml.ops.allReduce<br/>zml/ops.zig:25""]
        StablehloAllReduce[""dialects.stablehlo.allReduce<br/>zml/ops.zig:143""]
        ReducerBlock[""MLIR Block for Reducer<br/>zml/ops.zig:87""]
    end
    
    DistributedReduction --> AllReduceFn
    AllReduceFn --> ReducerBlock
    AllReduceFn --> StablehloAllReduce
    CustomReductionLogic --> ReducerBlock
```
Sources: [zml/ops.zig:25-174]()

## Shape System and Metadata

The shape system (`zml/shape.zig`) manages tensor dimensions, ranks, data types, and semantic axis tags (`Shape.Tag`) [zml/shape.zig:13-155](). It enables compile-time safety and automatic broadcasting during tracing.

Additionally, `zml/meta.zig` provides metaprogramming utilities like `MapType`, which enables recursive type transformation (e.g., mapping model structures from `Tensor` to `Buffer` definitions during compilation stages) [zml/meta.zig:9-110]().

For details, see [Shape System and Metadata](#2.5).

Sources: [zml/shape.zig:13-162](), [zml/meta.zig:9-110]()

## Quantization

ZML includes a quantization framework (`zml/quantization.zig`) supporting advanced low-precision schemes such as `nvfp4`, `mxfp4`, `mxfp8`, and block-scaled FP8 variants (`fp8_block32`, `fp8_block128`) [zml/quantization.zig:15-106](). 

The `Quantization` struct tracks weight scaling factors and global scales, while helper functions like `quantizeInput` prepare activation tensors for mixed-precision hardware kernels like `scaledDot` [zml/quantization.zig:15-136]().

For details, see [Quantization](#2.6).

Sources: [zml/quantization.zig:15-136](), [zml/nn.zig:64-72]()

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zml/dtype.zig](zml/dtype.zig)
- [zml/floats.zig](zml/floats.zig)
- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/slice.zig](zml/slice.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



**Purpose**: Deep dive into `zml.Tensor` as the fundamental abstraction, covering tensor creation, operations, shapes, data types, and the relationship between `Tensor`, `Buffer`, and `HostBuffer` (`Slice`).

## Overview

The `Tensor` struct in `[zml/tensor.zig:25-31]()` is ZML's core symbolic abstraction representing computations rather than concrete data. Unlike eager-execution frameworks where tensors hold actual allocated host or device memory, ZML tensors act as symbolic placeholders that record graph operations during tracing. These operations are compiled into optimized machine learning intermediate representation (MLIR) via `[zml/Compiler.zig]()` and executed via PJRT.

**Key Characteristics**:
- **Symbolic Representation**: Tensors represent computation graph nodes, deferring execution until compilation and dispatch `[zml/tensor.zig:31-32]()`.
- **Immutable Operations**: Tensor transformations produce new `Tensor` instances wrapping newly emitted MLIR values `[zml/tensor.zig:80-92]()`.
- **Richer Metadata**: Each tensor embeds a `Shape` struct tracking dimensions, datatypes (`DataType`), axis tags, and partitioning information `[zml/tensor.zig:31]()`, `[zml/shape.zig:13-162]()`.

**Diagram: Tensor Abstraction and Tracing Architecture**

```mermaid
graph TB
    subgraph "UserSpace"
        UserFn["fn forward(x: Tensor) Tensor"]
        TensorOps["x.add(y).dot(w, .tag)"]
    end
    
    subgraph "zml/tensor.zig"
        TensorStruct["Tensor struct id: Tensor.Id, _shape: Shape, _value: *const mlir.Value"]
        ShapeRef["Shape [zml/shape.zig:13]"]
    end
    
    subgraph "zml/Compiler.zig"
        CompilerContext["Compiler.current()"]
        MLIRGen["mlir.Operation.make"]
    end
    
    UserFn --> TensorOps
    TensorOps --> TensorStruct
    TensorStruct --> ShapeRef
    TensorStruct --> CompilerContext
    CompilerContext --> MLIRGen
```

Sources: [zml/tensor.zig:25-33](), [zml/shape.zig:13-162]()

## Tensor, Buffer, and HostBuffer Relationship

ZML decouples symbolic tensor representation during compilation from concrete memory allocation at runtime. Three primary types manage these phases:

| Type | Location | Mutability | Primary Role |
|------|----------|------------|--------------|
| `Slice` (`HostBuffer`) | CPU memory | Mutable / Immutable | Preprocessing, CPU-side loading, result inspection `[zml/slice.zig:20-22]()` |
| `Buffer` | Device memory | Immutable after creation | Persistent weights, intermediate runtime activations |
| `Tensor` | Abstract / Trace | Symbolic | Compile-time computation graph definition `[zml/tensor.zig:25-31]()` |

**Diagram: Memory and Compilation Data Flow**

```mermaid
graph LR
    subgraph "HostMemory"
        RawData["Raw Bytes / Slices"]
        SliceObj["Slice struct [zml/slice.zig:20]"]
    end
    
    subgraph "DeviceMemory"
        BufferObj["Buffer struct [zml/buffer.zig:10]"]
    end
    
    subgraph "TracingPhase"
        TensorObj["Tensor struct [zml/tensor.zig:25]"]
        OpEmission["mlir.Value generation"]
    end
    
    RawData --> SliceObj
    SliceObj -->|"DMA Upload"| BufferObj
    BufferObj -->|"Runtime Argument"| TensorObj
    TensorObj --> OpEmission
```

Sources: [zml/tensor.zig:25-35](), [zml/slice.zig:20-39]()

## Tensor Structure and Lifecycle

The `Tensor` struct `[zml/tensor.zig:25-31]()` contains the following fields:
- `id`: A unique `Tensor.Id` generated sequentially via atomic increments `[zml/tensor.zig:26-29]`, `[zml/tensor.zig:40-42]()`.
- `auto_broadcast`: A boolean flag determining implicit broadcast behavior during binary operations `[zml/tensor.zig:30]()`.
- `_shape`: The underlying `Shape` specifying dimension sizes, dtypes, and tags `[zml/tensor.zig:31]()`.
- `_value`: An optional pointer to the underlying `mlir.Value` representing the node in the MLIR graph `[zml/tensor.zig:32]()`.

### Tensor Lifecycle
1. **Creation**: Initialized either via `Tensor.init(shape_like, dt)` or `Tensor.fromShape(shape_)` `[zml/tensor.zig:36-46]()`.
2. **Value Wrapping**: When linked to an active MLIR context, `Tensor._result(sh, val)` wraps an MLIR operation result and performs debug-mode assertions comparing ranks and dtypes `[zml/tensor.zig:80-92]`.
3. **From MLIR Value**: `Tensor.fromMlirValue(val)` inspects an incoming `mlir.RankedTensorType` to rebuild the corresponding ZML `Shape` and `Tensor` handle `[zml/tensor.zig:97-112]()`.

Sources: [zml/tensor.zig:25-112]()

## Tensor Creation

Tensors can be constructed through several APIs depending on context:

```zig
// Create a symbolic tensor from shape dimensions and DataType
const t = Tensor.init(.{ 128, 64 }, .f32); // [zml/tensor.zig:36-38]()

// Create directly from an existing shape
const t2 = Tensor.fromShape(my_shape); // [zml/tensor.zig:44-46]()
```

For scalar constants or specific neural network initialization, layers invoke helper wrappers like `Tensor.scalar` or combine weights through quantized structures `[zml/nn.zig:20-73]()`.

Sources: [zml/tensor.zig:36-46](), [zml/nn.zig:20-73]()

## Core Tensor Operations

Tensors expose a rich set of methods mirroring mathematical operations and shape manipulation:

- **Dimensions and Metadata**: `tensor.shape()`, `tensor.dtype()`, `tensor.rank()`, `tensor.count()`, and `tensor.byteSize()` extract metadata directly from `_shape` `[zml/tensor.zig:53-75]()`.
- **Axis Resolution**: `tensor.dim(axis_)`, `tensor.axis(axis_)`, and `tensor.axes(axes_)` resolve integer indices or symbolic axis tags `[zml/tensor.zig:117-138]()`.
- **Tagging and Partitioning**: `tensor.withTags(tagz)` and `tensor.withPartitioning(axes_)` attach layout and distribution semantics to the tensor `[zml/tensor.zig:141-172]()`.

### Linear Algebra and Quantized Operations
Higher-level operations are provided in `zml.nn` and `zml.ops`, such as `Linear.forward` `[zml/nn.zig:46-55]()`, `unpackFp4` `[zml/nn.zig:81-88]()`, and `scaledDot` `[zml/nn.zig:125-133]()` which handles hardware-accelerated scaled dot-product routines for formats like NVFP4, MXFP4, MXFP8, and Block FP8 `[zml/nn.zig:105-133]()`.

Sources: [zml/tensor.zig:53-172](), [zml/nn.zig:46-133]()

## Shape and Data Type System

### Shape Metadata (`zml.Shape`)
The `Shape` type `[zml/shape.zig:13]` manages multi-dimensional structures:
- `_dims`: A bounded array of dimension sizes (`DimsArray`) `[zml/shape.zig:159]()`.
- `_tags`: Symbolic identifiers for axes (`TagsArray`) `[zml/shape.zig:160]()`.
- `_partitioning`: Parallel mesh partitioning configuration (`PartitionArray`) `[zml/shape.zig:161]()`.

### Data Types (`zml.DataType`)
The `DataType` enum `[zml/dtype.zig:8]` covers booleans, quantized sub-byte types (`f4e2m1`, `u2`, `u4`), floating-point variations (`bf16`, `f16`, `f32`, `f64`, and various `f8` types like `e4m3fn`, `e5m2`), integers, and complex numbers `[zml/dtype.zig:9-37]()`. It provides utility methods for classification (`dtype.isInteger()`, `dtype.isFloat()`) and size calculations (`dtype.sizeOf()`, `dtype.alignOf()`, `dtype.bitSizeOf()`) `[zml/dtype.zig:74-84]`, `[zml/dtype.zig:159-176]()`.

Sources: [zml/shape.zig:13-162](), [zml/dtype.zig:8-176]()

---

# Page: Neural Network Layers

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



This page documents the neural network building blocks and layers provided in `zml.nn`, including fully connected transformations (`Linear`), token embeddings, normalization routines, attention abstractions, quantization schemes, and activation functions. These components build directly upon the [Tensor System](2.1) and [Shape System](2.5) to trace operations into StableHLO or lower to high-performance platform kernels.

## Overview and Code-to-System Mapping

The `zml.nn` module defines foundational deep learning components as pure Zig structs and functions that construct compilation graphs. The following diagram maps natural language layer concepts to their exact code entities within the codebase.

```mermaid
graph TD
    subgraph "zml/nn.zig"
        Linear["Linear (struct)"]
        UnpackFp4["unpackFp4 (fn)"]
        ScaledDot["scaledDot (fn)"]
        NormUtils["normalizeL2 (fn)"]
    end

    subgraph "zml/quantization.zig"
        Quant["Quantization (struct)"]
        Scheme["Quantization.Scheme (enum)"]
        QuantInput["quantizeInput (fn)"]
    end

    subgraph "zml/tensor.zig"
        Tensor["Tensor (struct)"]
        Dot["dot (method)"]
        Partitioning["withPartitioning (method)"]
    end

    subgraph "zml/ops.zig"
        AllReduce["allReduce (fn)"]
    end

    Linear -- "invokes" --> Dot
    Linear -- "uses" --> Quant
    Quant -- "classified by" --> Scheme
    QuantInput -- "prepares" --> ScaledDot
    ScaledDot -- "executes via" --> Tensor
    AllReduce -- "lowers via" --> Partitioning
```

Sources: [zml/nn.zig:20-133](), [zml/quantization.zig:15-106](), [zml/tensor.zig:156-187](), [zml/ops.zig:25-174]()

## Basic Layers

### Linear Layer
The `Linear` struct represents a fully connected linear projection layer with optional bias and built-in quantization capabilities [zml/nn.zig:20-25]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `weight` | `Tensor` | The weight matrix for the linear projection. |
| `bias` | `?Tensor` | Optional bias vector added post-multiplication. |
| `tag` | `Shape.Tag` | The contracting dimension tag for the dot product. |
| `quantization` | `?Quantization` | Optional quantization metadata for scaled matrix multiplication. |

**Implementation Details:**
- **Standard Forward Path:** In `Linear.forward`, if no quantization is attached, it computes `x.dot(self.weight.convert(x.dtype()), self.tag).convert(out_dtype)`, adding the broadcasted bias if present [zml/nn.zig:46-55]().
- **Quantized Forward Path:** When quantization metadata is present, it invokes `quantization.quantizeInput` or falls back to scaled paths via `forwardScaled` / `scaledDot` [zml/nn.zig:47-72]().

Sources: [zml/nn.zig:20-73]()

### TokenEmbedding
Maps discrete integer token identifiers to continuous dense embedding vectors via lookup.

**Data Flow:**
1. Input indices (Rank $N$) are passed to `forward` [zml/nn.zig:39]().
2. Embedding weights are tagged with vocabulary (`.voc`) and hidden/embedding dimension (`.d`) tags [zml/nn.zig:42]().
3. `Tensor.gather` extracts the corresponding rows: `self.weight.withTags(.{ .voc, .d }).gather(.{ .voc = idx }, .{})` [zml/nn.zig:42]().

Sources: [zml/nn.zig:36-44]()

## Quantization and Scaled Dot Product

ZML supports advanced weight and activation quantization schemes through `zml.quantization` and `zml.nn.scaledDot` [zml/nn.zig:125-133](), [zml/quantization.zig:1-106]().

### Quantization Schemes
The `Quantization.Scheme` enum categorizes how weights and scales are packed and aligned:
- **`nvfp4`**: `f4e2m1` values (`u8`-packed or native) with `f8e4m3fn` scales per 16 contracted values [zml/quantization.zig:43-45]().
- **`mxfp4` / `mxfp8`**: Microscaling formats with block size 32, using `e8m0` or `f8e8m0fnu` scales [zml/quantization.zig:46-50]().
- **`fp8_block128` / `fp8_block32`**: Block-scaled FP8 variants (such as DeepSeek-style block FP8) utilizing tile dimensions like $128 \times 128$ or $32 \times 32$ [zml/quantization.zig:54-58]().
- **`fp8_per_channel` / `fp8_per_tensor`**: Granular scale factors per output channel or across the entire tensor [zml/quantization.zig:51-61]().

### Scaled Dot Product (`scaledDot`)
The `scaledDot` function emits an XLA `scaled_dot` operation (`acc = (lhs * lhs_scale) @ (rhs * rhs_scale)`):
- Handles packed FP4 weight unpacking via `unpackFp4` (expanding two `f4e2m1` values per byte along contracting axes) [zml/nn.zig:67](), [zml/nn.zig:79-88]().
- Supports Blackwell block-scaled MMA layouts and swizzled scales [zml/nn.zig:69](), [zml/quantization.zig:22]().

Sources: [zml/nn.zig:64-133](), [zml/quantization.zig:15-106]()

## Activation Functions

ZML represents activation functions via an `Activation` union or direct functional helpers on tensors (`x.sigmoid()`, `x.tanh()`, `x.relu()`, `x.silu()`, `x.gelu()`, `x.quickGelu()`, `x.leakyReLU()`) [zml/nn.zig:46-75]().

- **Complex Activation Construction:** Non-linearities like ELU are implemented using conditional selection masks: `x.cmp(.GE, Tensor.scalar(0, x.dtype())).select(x, x.exp().addConstant(-1).scale(alpha))` [zml/nn.zig:70-75]().

Sources: [zml/nn.zig:46-75]()

## Normalization

### LayerNorm and RMSNorm
Normalization layers stabilize training and inference in deep transformer blocks:
- **RMSNorm:** Computed as `x.powByConst(2).mean(ax).addConstant(eps).rsqrt()` [zml/nn.zig:97-98]().
- **LayerNorm / Variance Normalization:** `normalizeVariance` evaluates `(x - mean(x)) / sqrt(var(x) + eps)` across designated axes [zml/nn.zig:105-116]().
- **Precision Upcasting:** Both routines upcast internal accumulation steps to `f32` via `x.convert(.f32)` to prevent underflow before casting back to target dtypes [zml/nn.zig:96](), [zml/nn.zig:109-115]().

Sources: [zml/nn.zig:78-116]()

## Attention Mechanisms and Distributed Execution

Attention operations and sharding constraints integrate through compiler-level graph transformations.

### Attention Backend Routing
```mermaid
sequenceDiagram
    participant Model as Model Code
    participant Attn as Attention Dispatch
    participant CUDA as FlashAttention / FFI
    participant XLA as StableHLO Fallback

    Model->>Attn: attention(q, k, v, config)
    Attn->>Attn: Inspect platform target
    alt Target is CUDA / GPU
        Attn->>CUDA: Dispatch custom_call (e.g. fa2_mha_fwd)
    else Target is CPU / TPU / Neuron
        Attn->>XLA: Emit stablehlo.dot_general + softmax
    end
    CUDA-->>Model: Return output Tensor
    XLA-->>Model: Return output Tensor
```

Sources: [zml/tensor.zig:150-187](), [zml/ops.zig:25-149]()

### Sharding and Collectives
- **`withPartitioning`:** Injects parallelization constraints into the MLIR lowering phase, supporting Shardy (`sdy.sharding_constraint`) and GSPMD partitioners [zml/tensor.zig:156-187]().
- **`allReduce`:** Implements multi-device synchronization by generating `stablehlo.allReduce` operations with custom reduction blocks [zml/ops.zig:25-174]().

Sources: [zml/tensor.zig:156-187](), [zml/ops.zig:25-174]()

## Rotary Positional Embeddings (RoPE)

RoPE modules in `zml.nn` support variant layouts and context window scaling strategies:
- **Layouts:** Supports `real_im_pass`, `real_pass_im_pass`, and `interleaved` structures [zml/nn.zig:155]().
- **Scaling Extensions:** Implements `llama3`, `yarn`, and `linear` frequency scaling methods for long-context windows [zml/nn.zig:169-192]().
- **Configuration Parsing:** Automatically extracts RoPE parameters from Hugging Face `config.json` structures [zml/nn.zig:203]().

Sources: [zml/nn.zig:143-203]()

## Summary Table of Layer Operations

| Operation | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| Linear Projection | `Linear.forward` | Matrix dot product with optional bias addition [zml/nn.zig:46-55]() |
| Scaled Dot Product | `scaledDot` | Fused scale-quantized matrix multiplication (`xla.scaled_dot`) [zml/nn.zig:125-133]() |
| Unpack FP4 Weights | `unpackFp4` | Reshapes and bitcasts packed 8-bit weights to `f4e2m1` [zml/nn.zig:79-88]() |
| Embedding Lookup | `TokenEmbedding.forward` | Gathers embedding vectors along the vocabulary tag [zml/nn.zig:39-44]() |
| RMS Normalization | `zml.nn.rmsNorm` | Root-mean-square normalization with `f32` precision upcast [zml/nn.zig:96-98]() |
| Collective Reduction | `zml.ops.allReduce` | Lowers to `stablehlo.allReduce` across device meshes [zml/ops.zig:25-174]() |

Sources: [zml/nn.zig:20-133](), [zml/ops.zig:25-174]()

---

# Page: Compilation System

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [mlir/dialects/stablehlo/stablehlo.zig](mlir/dialects/stablehlo/stablehlo.zig)
- [mlir/mlir.zig](mlir/mlir.zig)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [stdx/meta.zig](stdx/meta.zig)
- [zml/Compiler.zig](zml/Compiler.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



## Purpose and Scope

The Compilation System is responsible for transforming user-defined Zig functions operating on `zml.Tensor` objects into executable code that runs on hardware accelerators. This transformation involves tracing Zig execution to generate MLIR (Multi-Level Intermediate Representation), specifically targeting the **StableHLO**, **func**, and **sdy** dialects, and finally compiling that MLIR into a **PJRT** executable.

The system is centered around `zml.Compiler` (historically known as `CompilationContext`) [zml/zml.zig:56-57](), which manages the MLIR state, dialect registries, and optimization passes [zml/Compiler.zig:33-36]().

For details on the underlying MLIR Zig bindings and registered dialects, see [MLIR Bindings and Dialects](#2.3.1).

---

## Compilation Pipeline Overview

The compilation process follows a multi-stage pipeline from high-level Zig code to a hardware-specific `Exe`.

### Logic Flow: Zig to Executable
```mermaid
flowchart TB
    USER["UserFunction<br/>(zml.Tensor ops in Zig)"]
    SHAPES["Input Shapes<br/>(zml.Shape)"]
    
    subgraph "Tracing Phase"
        CTX_INIT["Compiler.init<br/>[zml/Compiler.zig:134]"]
        ACTIVATE["Compiler context<br/>[zml/Compiler.zig:50]"]
        TRACE["Execute Zig Function<br/>(Symbolic Tracing)"]
    end
    
    subgraph "MLIR Generation"
        EMIT["Emit MLIR Operations<br/>[mlir/dialects/stablehlo/stablehlo.zig:58]"]
        BLOCKS["Block Stack<br/>(Compiler.scopes)<br/>[zml/Compiler.zig:42]"]
        VALUES["Extract mlir.Value<br/>from zml.Tensor"]
        FUNC["mlir.Operation (func.func)"]
    end
    
    subgraph "Partitioning & Optimization"
        PART["Sharding.Partitioning<br/>[zml/Compiler.zig:173]"]
        PASS_MGR["mlir.PassManager<br/>(canonicalize, cse)<br/>[zml/Compiler.zig:144]"]
        MODULE["mlir.Module<br/>[zml/Compiler.zig:36]"]
    end
    
    subgraph "Backend Compilation"
        PJRT_COMPILE["Platform.compileFn / compile<br/>(PJRT Compile)"]
    end
    
    EXE["zml.Exe<br/>(pjrt.LoadedExecutable)<br/>[zml/exe.zig:18]"]
    
    USER --> SHAPES
    SHAPES --> CTX_INIT
    CTX_INIT --> ACTIVATE
    ACTIVATE --> TRACE
    TRACE --> EMIT
    EMIT --> BLOCKS
    BLOCKS --> VALUES
    VALUES --> FUNC
    FUNC --> PART
    PART --> PASS_MGR
    PASS_MGR --> MODULE
    MODULE --> PJRT_COMPILE
    PJRT_COMPILE --> EXE
```

**Key Stages:**
1. **Tracing**: The Zig function is executed symbolically. `zml.Tensor` operations record their intent by creating MLIR operations in the active `zml.Compiler` instance.
2. **MLIR Generation**: The operations are converted into a structured module containing `func.func` operations [zml/Compiler.zig:134-188]().
3. **Partitioning**: Sharding constraints are applied via `Sharding.Partitioning` [zml/Compiler.zig:173]().
4. **Optimization**: An `mlir.PassManager` executes optimization passes such as `canonicalize` and `cse` [zml/Compiler.zig:144-155]().
5. **Backend Compilation**: The module is compiled via the PJRT client to target specific hardware accelerators [zml/Compiler.zig:89-94]().

Sources: [zml/Compiler.zig:134-188](), [zml/exe.zig:16-65]()

---

## zml.Compiler

The `zml.Compiler` struct (aliased as `CompilationContext`) manages state during compilation, including the MLIR context, dialect registries, pass managers, and active execution scopes [zml/Compiler.zig:29-49]().

### Data Structure and Entity Mapping
```mermaid
classDiagram
    class Compiler {
        +Allocator allocator
        +std.Io io
        +ArenaAllocator arena
        +mlir.DialectRegistry mlir_registry
        +mlir.Context mlir_ctx
        +mlir.PassManager mlir_pass_manager
        +mlir.Module module
        +Platform platform
        +Partitioning partitioning
        +BoundedArray scopes
        +init() Compiler
        +deinit()
    }
    class Scope {
        +Compiler compiler
        +mlir.Block block
        +AutoArrayHashMap id_to_argument
        +AutoArrayHashMap id_to_donation
        +AutoArrayHashMap id_to_memory
        +ArenaAllocator arena
        +initFromBlock() Scope
        +pop()
    }
    Compiler *-- Scope : "manages stack of"
```

**Key Fields:**
* **`mlir_ctx`**: The global MLIR context holding loaded dialects (`func`, `stablehlo`, `sdy`) [zml/Compiler.zig:34](), [zml/Compiler.zig:63]().
* **`scopes`**: A bounded array stack of `Scope` objects tracking block arguments and tensor mappings during control-flow or nested block tracing [zml/Compiler.zig:42](), [zml/Compiler.zig:101-132]().
* **`partitioning`**: Determines device placement and mesh sharding topologies [zml/Compiler.zig:38](), [zml/Compiler.zig:173]().

Sources: [zml/Compiler.zig:29-132]()

---

## Tensor Tracing and MLIR Conversion

Tracing associates every `zml.Tensor` with an underlying `mlir.Value`. When compiling user functions (via helper entry points like `compileFn` or model loading workflows), argument tensors are registered as block arguments within the initial MLIR function block.

### Mapping Zig Operations to MLIR Dialects

| Zig Operation | MLIR Dialect / Op | Implementation File |
| :--- | :--- | :--- |
| `tensor.add(other)` | `stablehlo.add` | [mlir/dialects/stablehlo/stablehlo.zig:34-34]() |
| `tensor.dot(...)` | `stablehlo.dot_general` | [mlir/dialects/stablehlo/stablehlo.zig:167-185]() |
| `zml.ops.allReduce(...)` | `stablehlo.all_reduce` | [zml/Compiler.zig:63-65]() |

For full details on the StableHLO wrapper and other available dialects (`func`, `arith`, `scf`, `llvm`, etc.), refer to [MLIR Bindings and Dialects](#2.3.1).

Sources: [mlir/dialects/stablehlo/stablehlo.zig:34-89](), [zml/Compiler.zig:63-65]()

---

## The MLIR-to-PJRT Pipeline

Once the MLIR `mlir.Module` is fully constructed and optimized via `mlir.PassManager`, it is lowered into executable kernels through the PJRT interface [zml/Compiler.zig:35-36]().

1. **Pass Execution**: Standard pipelines (`canonicalize`, `cse`) run on the module [zml/Compiler.zig:147-154]().
2. **PJRT Compilation**: The module bytecode is compiled through `pjrtx.Client.CompileError` mechanisms into backend artifacts [zml/Compiler.zig:89-94]().
3. **Executable Packaging**: The compilation output is wrapped inside a `zml.Exe` (or `zml.FnExe`) structure, which manages execution contexts, input/output shapes, shardings, and buffer allocations [zml/exe.zig:16-65]().

Sources: [zml/Compiler.zig:134-188](), [zml/exe.zig:16-65]()

---

## Key Functions Reference

| Function | File | Description |
| :--- | :--- | :--- |
| `Compiler.init` | [zml/Compiler.zig:134-189]() | Initializes the MLIR context, pass manager, and dialect registry. |
| `mlirRegistry` | [zml/Compiler.zig:55-72]() | Thread-safe registry initialization for `func`, `stablehlo`, and `sdy`. |
| `Exe.init` | [zml/exe.zig:33-65]() | Wraps a loaded PJRT executable with shape and sharding metadata. |

Sources: [zml/Compiler.zig:55-189](), [zml/exe.zig:33-65]()

---

# Page: MLIR Bindings and Dialects

# MLIR Bindings and Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/common/control_flow.zig](kernels/common/control_flow.zig)
- [kernels/mosaic_tpu/README.md](kernels/mosaic_tpu/README.md)
- [kernels/triton/README.md](kernels/triton/README.md)
- [mlir/BUILD.bazel](mlir/BUILD.bazel)
- [mlir/dialects/arith.zig](mlir/dialects/arith.zig)
- [mlir/dialects/cute_ir/BUILD.bazel](mlir/dialects/cute_ir/BUILD.bazel)
- [mlir/dialects/cute_ir/README.md](mlir/dialects/cute_ir/README.md)
- [mlir/dialects/cute_ir/cute_ir.zig](mlir/dialects/cute_ir/cute_ir.zig)
- [mlir/dialects/cute_ir/cute_nvgpu.zig](mlir/dialects/cute_ir/cute_nvgpu.zig)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/BUILD.bazel](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/BUILD.bazel)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/Cute.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/Cute.h)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPU.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPU.h)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPUTypes.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPUTypes.h)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteTypes.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteTypes.h)
- [mlir/dialects/cute_ir/include/cute_ir/Dialect/Cute/IR/BUILD.bazel](mlir/dialects/cute_ir/include/cute_ir/Dialect/Cute/IR/BUILD.bazel)
- [mlir/dialects/func.zig](mlir/dialects/func.zig)
- [mlir/dialects/math.zig](mlir/dialects/math.zig)
- [mlir/dialects/scf.zig](mlir/dialects/scf.zig)
- [mlir/dialects/stablehlo/stablehlo.zig](mlir/dialects/stablehlo/stablehlo.zig)
- [mlir/mlir.h](mlir/mlir.h)
- [mlir/mlir.zig](mlir/mlir.zig)
- [stdx/meta.zig](stdx/meta.zig)

</details>



This page documents ZML's MLIR integration layer, covering the Zig MLIR C-API bindings in `mlir/`, the StableHLO dialect wrapper, and the broad set of registered upstream and custom dialects (`func`, `arith`, `scf`, `llvm`, `nvvm`, `vector`, `memref`, `mosaic_tpu`, `cute_ir`, `cuda_tile`, and `ttir`).

---

## 1. Zig MLIR C-API Bindings (`mlir/`)

ZML interfaces with LLVM and MLIR entirely through a thin C-API wrapper layer written in Zig (`mlir/mlir.zig`) paired with a C shim (`mlir/register.cc`) and declarative build rules (`mlir/BUILD.bazel`). 

### Core Architecture and the `Methods` Mixin

Instead of writing redundant wrapper boilerplates for every MLIR entity (such as `Context`, `Operation`, `Value`, `Type`, `Attribute`, and `Location`), ZML implements a compile-time mixin pattern called `Methods(T, NativeT)` [mlir/mlir.zig:98-131](). This mixin injects standard operations—such as pointer conversion (`.ptr()`), equality comparison (`.eql()`), safe type casting (`.isA()`), and stream formatting (`.format()`)—into each opaque Zig wrapper struct [mlir/mlir.zig:98-131]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MLIR Context"]
        B["MLIR Operation"]
        C["MLIR Type / Attribute"]
    end

    subgraph "Code Entity Space"
        D["mlir.Context [mlir/mlir.zig:133-149]()"]
        E["mlir.Operation [mlir/mlir.zig:21-43]()"]
        F["mlir.Methods(T, NativeT) [mlir/mlir.zig:98-131]()"]
        G["c.MlirContext / c.MlirOperation [mlir/mlir.h:1-18]()"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
```
*Diagram 1: Mapping high-level MLIR structural concepts to their underlying Zig and C-API entities.*

Sources: `[mlir/mlir.zig:1-131]()`, `[mlir/mlir.h:1-18]()`, `[mlir/BUILD.bazel:4-35]()`

---

## 2. StableHLO Dialect Wrapper (`mlir/dialects/stablehlo/stablehlo.zig`)

ZML compiles high-level operations into **StableHLO**, ensuring hardware-portable intermediate representations that lower cleanly via XLA.

### Implementation and Operation Factories

The StableHLO wrapper exposes unary, binary, and casting operations as high-order comptime generator functions [mlir/dialects/stablehlo/stablehlo.zig:55-89](). For instance, element-wise unary operations are generated via `unaryOp`, which automatically configures result type inference and operation location [mlir/dialects/stablehlo/stablehlo.zig:67-77]().

```zig
fn unaryOp(comptime op_name: []const u8) type {
    return struct {
        pub fn call(ctx: *mlir.Context, value: *const mlir.Value, location: *const mlir.Location) *mlir.Operation {
            return mlir.Operation.make(ctx, op_name, .{
                .operands = .{ .flat = &.{value} },
                .result_type_inference = true,
                .location = location,
            });
        }
    };
}
```
*Reference implementation pattern for StableHLO unary operations [mlir/dialects/stablehlo/stablehlo.zig:67-77]().*

Advanced operations such as `composite`, `cholesky`, and fine-grained `DotPrecision` / `DotAlgorithm` control are explicitly defined to support complex tensor lowering and hardware acceleration overrides [mlir/dialects/stablehlo/stablehlo.zig:91-169]().

Sources: `[mlir/dialects/stablehlo/stablehlo.zig:1-169]()`

---

## 3. Registered Dialects Overview

ZML registers a wide variety of upstream LLVM/MLIR dialects alongside specialized domain-specific dialects for GPU/TPU kernel emission. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Standard Control Flow & Math"]
        I["GPU / TPU Custom Dialects"]
    end

    subgraph "Code Entity Space"
        J["mlir/dialects/func.zig [mlir/dialects/func.zig:1-101]()"]
        K["mlir/dialects/arith.zig [mlir/dialects/arith.zig:1-194]()"]
        L["mlir/dialects/scf.zig [mlir/dialects/scf.zig:1-179]()"]
        M["mlir/dialects/math.zig [mlir/dialects/math.zig:1-187]()"]
        N["kernels/mosaic_tpu [kernels/mosaic_tpu/README.md:1-34]()"]
        O["mlir/dialects/cute_ir/cute_nvgpu.zig [mlir/dialects/cute_ir/cute_nvgpu.zig:1-46]()"]
        P["kernels/triton/README.md [kernels/triton/README.md:1-26]()"]
    end

    H --> J
    H --> K
    H --> L
    H --> M
    I --> N
    I --> O
    I --> P
```
*Diagram 2: Dialect categorization from logical grouping to file and module namespaces.*

### Summary of Registered Dialects

| Dialect Namespace | Purpose & Role in ZML | Key Bindings File |
| :--- | :--- | :--- |
| `func` | Function definitions, external declarations, and calls. | `[mlir/dialects/func.zig:1-101]()` |
| `arith` | Integer/float scalar arithmetic, constants, and comparisons. | `[mlir/dialects/arith.zig:1-194]()` |
| `scf` | Structured control flow (`scf.for`, `scf.if`, `scf.while`, `scf.parallel`). | `[mlir/dialects/scf.zig:1-179]()` |
| `math` | Special math functions (`math.exp`, `math.sqrt`, `math.fma`, `math.powf`). | `[mlir/dialects/math.zig:1-187]()` |
| `llvm` & `nvvm` | Low-level LLVM IR constructs and NVIDIA NVVM intrinsic lowering. | `[mlir/mlir.h:1-18]()` |
| `vector` & `memref` | Vector register operations and memory reference abstractions. | `[mlir/mlir.h:1-18]()` |
| `mosaic_tpu` | TPU Pallas / Mosaic kernel IR generation for Google TPUs. | `[kernels/mosaic_tpu/README.md:1-34]()` |
| `cute_ir` / `cute_nvgpu` | NVIDIA CuTe layout and GPU atom definitions (TMA, MMA). | `[mlir/dialects/cute_ir/cute_nvgpu.zig:1-46]()` |
| `cuda_tile` | CUDA tile-based programming abstractions. | Third-party submodule bindings |
| `ttir` (Triton) | Triton GPU kernel IR emission for custom attention/MoE kernels. | `[kernels/triton/README.md:1-26]()` |

Sources: `[mlir/mlir.h:1-18]()`, `[mlir/dialects/func.zig:1-101]()`, `[mlir/dialects/arith.zig:1-194]()`, `[mlir/dialects/scf.zig:1-179]()`, `[mlir/dialects/math.zig:1-187]()`, `[kernels/mosaic_tpu/README.md:1-34]`, `[mlir/dialects/cute_ir/cute_nvgpu.zig:1-46]()`, `[kernels/triton/README.md:1-26]()`

---

# Page: Operations and Control Flow

# Operations and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlir/dialects/BUILD.bazel](mlir/dialects/BUILD.bazel)
- [mlir/dialects/dialects.zig](mlir/dialects/dialects.zig)
- [zml/kernel.zig](zml/kernel.zig)
- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



## Purpose and Scope

This page documents ZML's operations and control flow system, which provides the building blocks for constructing ML computation graphs. This includes:

- **Arithmetic and Logic**: Standard tensor operations (add, mul, cmp) compiled to StableHLO and Arith dialects.
- **Control Flow Primitives**: `while_`, `for_`, `if_`, and `case` constructs for dynamic computation.
- **Reduction Operations**: `reduce`, `reduceWindow`, and `allReduce` for aggregating tensor data across shapes or devices.
- **Scatter and Sort Operations**: Advanced indexing and ordering primitives.
- **Custom operations**: Integration of Triton kernels and user-defined callbacks via the PJRT FFI.

For basic tensor arithmetic operations like `add`, `mul`, and `matmul`, see [Tensor System](2.1). For understanding how operations are compiled to MLIR, see [Compilation System](2.3).

Sources: [zml/ops.zig:1-1700](), [zml/tensor.zig:1-189]()

---

## Control Flow Primitives

ZML provides primary control flow constructs that compile to StableHLO control flow operations. These constructs operate within the `CompilationContext` and generate MLIR blocks.

### Control Flow Operation Mapping

| ZML Primitive | MLIR Operation | File:Line |
| :--- | :--- | :--- |
| `while_` | `stablehlo.while` | [zml/ops.zig:458-518]() |
| `for_` | `stablehlo.while` (or unrolled) | [zml/ops.zig:735-854]() |
| `if_` | `stablehlo.if` | [zml/ops.zig:1001-1055]() |
| `case` | `stablehlo.case` | [zml/ops.zig:1107-1135]() |

### Code Entity Space to MLIR Space

This diagram bridges the Zig function names in `zml/ops.zig` to the underlying MLIR Dialect operations they emit.

```mermaid
graph TB
    subgraph "Zig Code (zml/ops.zig)"
        WHILE["while_(cond_fn, body_fn, ...)"]
        FOR["for_(func, blk_ctx, num_steps)"]
        IF["if_(pred, true_fn, false_fn, ...)"]
        CASE["case(index, branches, ...)"]
    end
    
    subgraph "MLIR StableHLO Dialect"
        WHILE_OP["stablehlo.while"]
        IF_OP["stablehlo.if"]
        CASE_OP["stablehlo.case"]
    end
    
    WHILE --> WHILE_OP
    FOR --> WHILE_OP
    IF --> IF_OP
    CASE --> CASE_OP
    
    subgraph "Block Construction (zml/module.zig)"
        PUSH["CompilationContext.pushBlock"]
        POP["CompilationContext.popBlock"]
    end
    
    WHILE --> PUSH
    FOR --> PUSH
    IF --> PUSH
    CASE --> PUSH
```

Sources: [zml/ops.zig:458-1135]()

---

## While Loops

The `while_` primitive creates iterative loops with a condition function and body function. Both functions receive the same arguments, and the body must return values matching the input types.

### Signature
```zig
pub fn while_(
    comptime cond_fn: anytype,
    comptime body_fn: anytype,
    blkctx: anytype,
    inputs: anytype,
) anytype
```

### Execution Flow
1. **Block Creation**: The context pushes new MLIR blocks for the condition and body using `ctx.pushBlock(cond_block)` [zml/ops.zig:480-481]().
2. **Input Extraction**: Zig `Tensor` objects are converted to `mlir.Value` operands [zml/ops.zig:471-475]().
3. **Operation Emission**: The `dialects.stablehlo.while_` operation is appended to the current block [zml/ops.zig:505-508]().
4. **Result Wrapping**: The output `mlir.Value` is wrapped back into a Zig `Tensor` structure via `Tensor._result` [zml/ops.zig:510]().

Sources: [zml/ops.zig:458-550]()

---

## For Loops

The `for_` primitive executes a function for a fixed number of steps. It optimizes differently based on the number of iterations to balance compilation time and execution performance.

### Optimization Strategy

```mermaid
graph TB
    START["for_(func, blk_ctx, num_steps)"]
    PARSE["Extract num_steps"]
    FIRST["Compute first step"]
    
    CHECK_1{"num_steps == 1?"}
    CHECK_4{"num_steps <= 4?"}
    
    WRAP["Wrap result"]
    UNROLL["Unroll loop"]
    DYNAMIC["Emit stablehlo.while"]
    
    START --> PARSE
    PARSE --> FIRST
    FIRST --> CHECK_1
    
    CHECK_1 -->|Yes| WRAP
    CHECK_1 -->|No| CHECK_4
    
    CHECK_4 -->|Yes| UNROLL
    CHECK_4 -->|No| DYNAMIC
```

For loops with many steps, ZML avoids full unrolling by using `stablehlo.while` combined with `dynamicUpdateSlice` to fill a pre-allocated result buffer [zml/ops.zig:835-852]().

Sources: [zml/ops.zig:735-895]()

---

## Reduction Operations

### Basic Reduce
The `reduce` operation aggregates tensor values along specified axes using a user-defined reduction function (e.g., addition for `sum`, maximum for `max`).

### Implementation Details
1. **Hermetic Block**: Creates a `mlir.Block` containing the reduction logic (e.g., `stablehlo.add`) [zml/ops.zig:228-232]().
2. **Operation**: Emits `stablehlo.reduce` with the specified `dimensions` attribute [zml/ops.zig:258-267]().
3. **Tag Propagation**: StableHLO reduction normally drops axes. ZML automatically performs a `broadcast_in_dim` to restore the reduced axes as size-1 dimensions, allowing axis tags to propagate correctly [zml/ops.zig:274-297]().

Sources: [zml/ops.zig:208-300]()

### AllReduce
For multi-device execution, `allReduce` performs a reduction across all partitions in the current `CompilationContext`. 

1. **Partitioning Check**: It retrieves the number of partitions from `ctx.partitioning.numPartitions()` [zml/ops.zig:67]().
2. **Replica Groups**: It constructs `replica_groups_attr` for the collective operation [zml/ops.zig:123-126]().
3. **Channel ID**: A unique channel ID is assigned via `ctx.nextChannelId()` [zml/ops.zig:128]().
4. **Operation**: Emits `dialects.stablehlo.allReduce` [zml/ops.zig:142-149]().

Sources: [zml/ops.zig:23-172]()

### Reduce Window
`reduceWindow` applies a reduction over sliding windows, used for operations like MaxPool or AveragePool. It emits `stablehlo.reduce_window` using the provided window configuration [zml/ops.zig:384-393]().

Sources: [zml/ops.zig:325-395]()

---

## Scatter and Custom Operations

### Scatter
The `scatter` operation provides generalized multi-tensor updates. ZML maps this to `stablehlo.scatter` [zml/ops.zig:1680](). For performance on GPUs, `Tensor.scatterSlices` is often preferred as it maps to simpler update patterns [zml/ops.zig:1559]().

### Triton Kernels
ZML allows embedding raw Triton IR for custom GPU kernels via `zml.ops.triton` [zml/kernel.zig:166]().

Sources: [zml/ops.zig:1442-1693](), [zml/kernel.zig:101-170]()

---

## Callback System

Callbacks allow Zig code to be executed during the model's execution on the accelerator (via PJRT's FFI).

### Callback Architecture

```mermaid
graph TD
    subgraph "Compilation (zml/ops.zig)"
        CB_CALL["zml.callback.call"]
        MLIR_CC["stablehlo.custom_call"]
    end
    subgraph "Runtime (zml/pjrtx.zig)"
        PJRT_FFI["PJRT C API FFI"]
        ZIG_CB["User Callback Implementation"]
    end
    CB_CALL --> MLIR_CC
    MLIR_CC --> PJRT_FFI
    PJRT_FFI --> ZIG_CB
```

1. **Definition**: Callbacks utilize `CustomCallBuffer` and `TensorToCustomCallBuffer` for data marshaling [zml/ops.zig:13-23]().
2. **Registration**: Custom calls are emitted using `dialects.stablehlo.custom_call` [zml/ops.zig:1500]().
3. **Execution**: When the compiled program reaches the custom call, the PJRT runtime invokes the registered handler.

Sources: [zml/ops.zig:13-23](), [zml/ops.zig:1480-1506]()

---

## Summary Table of Primitives

| Category | Functions | Key Files |
| :--- | :--- | :--- |
| **Arithmetic (Int)** | `addi`, `subi`, `muli`, `divsi` | [mlir/dialects/arith.zig:110-116]() |
| **Arithmetic (Float)** | `addf`, `subf`, `mulf`, `divf` | [mlir/dialects/arith.zig:138-142]() |
| **Logic/Bitwise** | `andi`, `ori`, `xori`, `shli` | [mlir/dialects/arith.zig:119-124]() |
| **StableHLO Math** | `abs`, `cosine`, `sine`, `exp`, `tanh` | [mlir/dialects/stablehlo/stablehlo.zig:8-19]() |
| **Control** | `while_`, `for_`, `if_`, `case` | [zml/ops.zig:458-1135]() |
| **Reduction** | `reduce`, `reduceWindow`, `allReduce` | [zml/ops.zig:23-395]() |
| **Custom** | `triton`, `customCall` | [zml/ops.zig:1442-1506]() |

Sources: [zml/ops.zig:1-1700](), [mlir/dialects/arith.zig:1-200]()

---

# Page: Shape System and Metadata

# Shape System and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zml/dtype.zig](zml/dtype.zig)
- [zml/floats.zig](zml/floats.zig)
- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/slice.zig](zml/slice.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



The Shape System provides a flexible mechanism to describe tensor dimensions with optional semantic labels called "tags". This enables dimension-aware tensor computations where axes can be referenced by name (e.g., `.batch`, `.seq`, `.heads`) rather than positional numeric indices, preventing off-by-one errors and improving code clarity. This page details `Shape`, axis resolution algorithms, rank and size transformations, data type representations (`zml.DataType`), and compile-time metaprogramming utilities in `zml.meta`.

## Shape Structure and Dimension Tagging

The `zml.Shape` struct tracks four core properties: element data type, dimension sizes, semantic dimension tags, and sharding partition specifications.

### Shape Data Layout

| Field | Type | Purpose |
|-------|------|---------|
| `_dtype` | `DataType` | Element data type (e.g., `.f32`, `.bf16`, `.i64`) |
| `_dims` | `DimsArray` | Up to 8 dimension sizes stored as `i64` (`stdx.BoundedArray(i64, 8)`) |
| `_tags` | `TagsArray` | Semantic name pointers (`[*:0]const u8`) for each dimension |
| `_partitioning` | `PartitionArray` | Sharding / distributed mesh placement per dimension |

**Diagram: Shape Data Structure Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL[""Tagged Tensor Shape<br/>[batch=32, seq=128, d=768]"""]
    end

    subgraph "Code Entity Space"
        ShapeStruct["zml.shape.Shape<br/>[zml/shape.zig:13-162]()"]
        DTypeField["_dtype: DataType<br/>[zml/dtype.zig:8-38]()"]
        DimsField["_dims: DimsArray<br/>[zml/shape.zig:151-151]()"]
        TagsField["_tags: TagsArray<br/>[zml/shape.zig:152-152]()"]
        PartField["_partitioning: PartitionArray<br/>[zml/shape.zig:154-154]()"]

        ShapeStruct --> DTypeField
        ShapeStruct --> DimsField
        ShapeStruct --> TagsField
        ShapeStruct --> PartField
    end

    NL -.-> ShapeStruct
```
Sources: [zml/shape.zig:13-162](), [zml/shape.zig:151-154](), [zml/dtype.zig:8-38]()

## Axis Resolution

To bridge named dimensions with flat index-based MLIR lowering, ZML implements robust axis resolution via `Tensor.axis()` and `Shape.axis()`. An axis reference can be passed as a positive integer index, a negative integer index (counting from the end), an enum literal matching a tag (e.g., `.batch`), or a raw tag pointer.

**Diagram: Axis Resolution Pipeline**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Arg[""Tensor.axis(axis_) / Shape.axis(axis_)<br/>[zml/tensor.zig:129-131](), [zml/shape.zig:300-348]()""]
        IntRef["Integer / Negative Index"]
        EnumRef["Enum Literal (.batch, .seq)"]
        PtrRef["Tag Pointer ([*:0]const u8)"]

        Arg --> IntRef
        Arg --> EnumRef
        Arg --> PtrRef

        IntRef --> ResolveInt["axisFromInt()"]
        EnumRef --> ToTag["Shape.toTag()"]
        PtrRef --> ToTag
        ToTag --> ResolveTag["axisFromTag()"]

        ResolveInt --> Final["ResolvedAxis (u3)<br/>[zml/tensor.zig:34-34]()"]
        ResolveTag --> Final
    end
```
Sources: [zml/tensor.zig:34-34](), [zml/tensor.zig:129-131](), [zml/shape.zig:300-348]()

## Shape Transformations

ZML supports dynamic rank manipulation and structural reshaping through a suite of methods on `Shape` and `Tensor`:
- **Inserts/Removes**: `insert()`, `insertTag()`, `remove()`, and `removeMany()` alter tensor rank at specific axis positions [zml/shape.zig:508-618]().
- **Reshaping**: `reshape()` validates total element counts (`count()`) and supports automatic dimension inference using `-1` or `.auto` [zml/shape.zig:441-482]().
- **Splits and Merges**: `splitAxis()` decomposes a single dimension into multi-axes (vital for multi-head attention heads/depth separation), while merging combines contiguous axes [zml/shape.zig:849-983]().

Sources: [zml/shape.zig:441-482](), [zml/shape.zig:508-618](), [zml/shape.zig:849-983]()

## Data Types and Float Formats (`zml.DataType`)

The `DataType` enum defines all supported scalar types across ZML, including standard integers, booleans, complex numbers, standard floating-point types (`f16`, `bf16`, `f32`, `f64`), and specialized low-precision/block-scaled formats (`f4e2m1`, `f8e4m3fn`, `f8e5m2`, `f8e8m0`, etc.).

**Diagram: DataType Classification and Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space"
        DT["zml.DataType enum<br/>[zml/dtype.zig:8-38]()"]
        Class["DataType.class()<br/>[zml/dtype.zig:52-72]()"]
        
        DT --> Class
        Class --> Bool["Class.bool"]
        Class --> Float["Class.float (.f32, .bf16, .f8e4m3fn, .f4e2m1)"]
        Class --> Integer["Class.integer (.i32, .u8, .i4, etc.)"]
        Class --> Complex["Class.complex (.c64, .c128)"]

        FloatsMod["zml.floats<br/>[zml/floats.zig:1-178]()"]
        Float --> FloatsMod
    end
```
Sources: [zml/dtype.zig:8-38](), [zml/dtype.zig:52-72](), [zml/floats.zig:1-178]()

## Metaprogramming Utilities (`zml.meta`)

The `zml.meta` module implements compile-time reflection and structural rewriting utilities, allowing high-level neural network modules to transition seamlessly between tracing placeholder types (`Tensor`) and initialized hardware memory types (`Buffer`).

### Type Mapping via `MapType`

`MapType(From, To)` recursively visits fields of structs, unions, arrays, and optional pointers, substituting instances of `From` with `To`.

**Diagram: MapType Code Entity Architecture**
```mermaid
graph TB
    subgraph "Code Entity Space"
        MapTypeFn["zml.meta.MapType(From, To)<br/>[zml/meta.zig:9-110]()"]
        StructInfo["@typeInfo(T).@"struct"""]
        UnionInfo["@typeInfo(T).@"union"""]
        MapAlloc["zml.meta.mapAlloc()<br/>[zml/meta.zig:147-240]()"]

        MapTypeFn --> StructInfo
        MapTypeFn --> UnionInfo
        MapTypeFn -.-> MapAlloc
    end
```
Sources: [zml/meta.zig:9-110](), [zml/meta.zig:147-240]()

## Partitioning and Advanced Metadata

The shape system handles multi-device layouts via the `PartitionSpec` union embedded inside `Shape._partitioning`, which informs GSPMD and Shardy partitioners how tensor axes map across mesh topologies. Additionally, `computeByteStrides()` calculates memory strides assuming row-major ordering for low-level host buffer access [zml/shape.zig:16-143](), [zml/shape.zig:789-805]().

Sources: [zml/shape.zig:16-143](), [zml/shape.zig:789-805](), [zml/tensor.zig:150-187]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zml/meta.zig](zml/meta.zig)
- [zml/moe/triton_kernels/mxfp4.zig](zml/moe/triton_kernels/mxfp4.zig)
- [zml/moe/triton_mxfp4.zig](zml/moe/triton_mxfp4.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



## Purpose and Scope
This page documents the `zml.quantization` subsystem [zml/quantization.zig:1-106](), detailing supported low-bit and block-scaled quantization schemes (`nvfp4`, `mxfp4`, `mxfp8`, and FP8 block/per-channel/per-tensor variants), scheme classification algorithms, input quantization helpers, and how quantized weights flow into fused primitives like `scaledDot` [zml/nn.zig:105-133]() and Mixture of Experts (MoE) kernels [zml/moe/triton_mxfp4.zig:31-74]().

Sources: `[zml/quantization.zig:1-106]()`, `[zml/nn.zig:20-133]()`, `[zml/moe/triton_mxfp4.zig:31-74]()`

---

## 1. Supported Quantization Schemes

ZML represents quantization metadata via the `Quantization` struct and the `Quantization.Scheme` enum [zml/quantization.zig:15-105](). These schemes target hardware acceleration features across modern architectures (such as NVIDIA Blackwell block-scaled formats and OCP Microscaling Formats).

| Scheme Enum | Weight Dtype | Scale Dtype | Block Size / Scope | Description |
| :--- | :--- | :--- | :--- | :--- |
| `.nvfp4` | `.u8` (packed) / `.f4e2m1` | `.f8e4m3fn` | 16 elements (contracting) | NVIDIA FP4 format with 16-element block scaling. |
| `.mxfp4` | `.u8` / `.i8` / `.f4e2m1` | `.f8e8m0` (E8M0) | 32 elements (contracting) | OCP MXFP4 format with power-of-two scaling. |
| `.mxfp8` | `.f8e4m3fn` | `.f8e8m0` (E8M0) | 32 elements (contracting) | OCP MXFP8 format using 8-bit float values and E8M0 scales. |
| `.fp8_block32`| `.f8e4m3fn` / `.f8e4m3fnuz` | `.f8e8m0` or BF16/F32 | 32 × 32 tile | Block-scaled FP8 with 32×32 tiles. |
| `.fp8_block128`| `.f8e4m3fn` / `.f8e4m3fnuz` / `.f8e8m0` | BF16 / F32 | 128 × 128 tile | DeepSeek-style FP8 block quantization (`weight_scale_inv`). |
| `.fp8_per_channel`| `.f8e4m3fn` | BF16 / F32 | Per output channel | One scale per output channel along the contraction axis. |
| `.fp8_per_tensor`| `.f8e4m3fn` | Tensor-wide (`[1, 1]`) | Per tensor | Single scalar scale for the entire tensor. |

Sources: `[zml/quantization.zig:12-92]()`

---

## 2. Scheme Classification and Validation

When model checkpoints are loaded, ZML automatically classifies weight tensors and their corresponding scale tensors into a `Quantization.Scheme` by validating dimensions, ranks, and data types via `Scheme.accepts` [zml/quantization.zig:63-92]() and `Scheme.classify` [zml/quantization.zig:94-100]().

```mermaid
graph TD
    WeightTensor["Weight Shape & Dtype"] --> SchemeAccepts["Quantization.Scheme.accepts"]
    ScaleTensor["Scale Shape & Dtype"] --> SchemeAccepts
    SchemeAccepts --> CheckRank{{"Rank == 2?"}}
    CheckRank -->|Yes| CheckSchemeMatch{{"Match Scheme Specifics"}}
    CheckSchemeMatch -->|NVFP4| NVFP4Rule["u8/f4e2m1 + f8e4m3fn (Block 16)"]
    CheckSchemeMatch -->|MXFP4| MXFP4Rule["u8/i8/f4e2m1 + E8M0 (Block 32)"]
    CheckSchemeMatch -->|FP8Block128| B128Rule["f8e4m3fn + BF16/F32 (128x128 Tile)"]
    CheckSchemeMatch -->|Others| OtherRules["Per-Tensor / Per-Channel / Block32"]
    SchemeAccepts --> Classify["Quantization.Scheme.classify"]
```
*Figure 1: Scheme classification flow mapping tensor metadata to supported quantization profiles.*

Sources: `[zml/quantization.zig:63-100]()`

---

## 3. Input Quantization Helpers

For layers requiring quantized activations (such as block FP8 inputs), ZML provides activation quantization routines that dynamically quantize incoming activations to match weight scales [zml/quantization.zig:114-143]().

- `quantizeInput`: Inspects platform capabilities (e.g., CUDA vs. ROCm compute capabilities) and dispatches to appropriate quantization kernels [zml/quantization.zig:114-136]().
- `quantizeBlockFp8`: Quantizes activation blocks along a specified axis, rounding E8M0 scales upward to powers of two to prevent FP8 overflow [zml/quantization.zig:138-143]().

Sources: `[zml/quantization.zig:114-143]()`

---

## 4. Execution Data Flow: `scaledDot` and Weight Unpacking

Quantized weights flow through neural network linear layers (`zml.nn.Linear`) [zml/nn.zig:20-73]() into XLA's scaled dot-product primitives [zml/nn.zig:105-133]().

```mermaid
graph TD
    LinearForward["zml.nn.Linear.forward"] --> CheckQ{has quantization?}
    CheckQ -->|Yes| QInput["zml.quantization.quantizeInput"]
    CheckQ -->|No| StdDot["Standard Tensor Dot"]
    QInput --> FwdQuant["zml.nn.Linear.forwardQuantized"]
    FwdQuant --> FwdScaled["zml.nn.Linear.forwardScaled"]
    FwdScaled --> CheckPacked{isPackedFp4?}
    CheckPacked -->|Yes| Unpack["zml.nn.unpackFp4"]
    CheckPacked -->|No| RawWeight["Use Raw Weights"]
    Unpack --> ScaledDot["zml.nn.scaledDot"]
    RawWeight --> ScaledDot
    ScaledDot --> ApplyScale["Apply Global Scales"]
    ApplyScale --> AddBias["Add Bias (Optional)"]
    AddBias --> Output["Output Tensor"]
```
*Figure 2: Data flow for quantized linear layers from activation quantization to `scaledDot` execution.*

### Key Functions in Data Flow
- `zml.nn.Linear.forward`: Determines whether to execute a quantized or standard unquantized matmul [zml/nn.zig:46-55]().
- `zml.nn.unpackFp4`: Unpacks two `f4e2m1` values per byte stored in `u8`/`i8` weights along the contracting axis [zml/nn.zig:75-88]().
- `zml.nn.scaledDot`: Wraps `xla.scaled_dot`, supporting Blackwell and MX block-scaled matrix multiplication with `F32` or `BF16` accumulation [zml/nn.zig:105-133]().

Sources: `[zml/nn.zig:20-133]()`

---

## 5. Quantized Weights in Mixture of Experts (MoE) Kernels

For quantized Mixture of Experts models (such as MXFP4 MoE architectures), quantized weights and scales are processed via specialized Triton kernels [zml/moe/triton_mxfp4.zig:31-74]() defined in the MoE subsystem.

```mermaid
graph TD
    MoEInput["zml.Tensor Input (BF16)"] --> FusedExp["zml.moe.triton_mxfp4.fusedExperts"]
    FusedExp --> Validate["Validate .mxfp4 Dtypes & Schemes"]
    Validate --> CtxBody["Context.body"]
    CtxBody --> TritonCall["zml.moe.triton_kernels.mxfp4.kernels.forward"]
    TritonCall --> GateUp["mxfp4_triton_up (Gate & Up Projections)"]
    TritonCall --> Down["mxfp4_triton_down (Down Projection)"]
    GateUp --> Combine["mxfp4_triton_combine"]
    Down --> Combine
    Combine --> Reducer{{"Expert Parallelism?"}}
    Reducer -->|Yes| AllReduce["zml.ops.allReduce"]
    Reducer -->|No| FinalOut["Output Tensor"]
    AllReduce --> FinalOut
```
*Figure 3: Execution path of MXFP4 quantized weights through Triton MoE fused expert kernels.*

### Implementation Details
- `fusedExperts`: Validates that `gate_up` and `down` linear layers use `.mxfp4` quantization schemes and packed `u8`/`i8` weight representations [zml/moe/triton_mxfp4.zig:31-51]().
- **Triton Dispatch**: Invokes persistent GEMM tiles (`mxfp4_triton_up`, `mxfp4_triton_down`, and `mxfp4_triton_combine`) that consume raw packed weights alongside their corresponding E8M0 scale tensors [zml/moe/triton_kernels/mxfp4.zig:112-134]().

Sources: `[zml/moe/triton_mxfp4.zig:31-74]`, `[zml/moe/triton_kernels/mxfp4.zig:112-134]()`

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pjrt/ffi.zig](pjrt/ffi.zig)
- [pjrt/pjrt.zig](pjrt/pjrt.zig)
- [zml/buffer.zig](zml/buffer.zig)
- [zml/pjrtx.zig](zml/pjrtx.zig)
- [zml/platform.zig](zml/platform.zig)

</details>



## Purpose and Scope

The Runtime System is the layer of ZML that manages hardware interaction, device memory, and execution of compiled programs. It provides a unified abstraction over heterogeneous accelerators (CPU, GPU, TPU, etc.) through the PJRT (Portable JAX Runtime) interface.

This document covers the overall runtime architecture, initialization, and execution model. For detailed information about:
- The PJRT C API bindings, error handling, and FFI extensions, see [PJRT Interface](#3.1)
- Platform initialization, device selection, and buffer management, see [Platform and Buffer Management](#3.2)
- Multi-accelerator support and hardware backend plugins, see [Hardware Acceleration](#3.3)
- Asynchronous compilation, synchronization, and async runtime integration, see [Asynchronous Execution](#3.4)
- Mesh topologies, partitioners, and distributed collectives, see [Sharding and Distributed Execution](#3.5)

Sources: [zml/platform.zig:1-60](), [zml/buffer.zig:25-77](), [pjrt/pjrt.zig:85-132](), [zml/pjrtx.zig:14-46](), [zml/exe.zig:13-62]()

## Runtime Architecture

ZML abstracts hardware using a layered approach, moving from low-level C FFI to high-level Zig structures that manage multi-device sharding.

**Runtime Layer Organization**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        UserCode["User Application"]
    end
    
    subgraph "ZMLRuntimeAPI"
        Platform["zml.Platform<br/>platform.zig<br/>pjrt_api, pjrt_client"]
        Buffer["zml.Buffer<br/>buffer.zig<br/>_shape, _shards"]
        Exe["zml.Exe<br/>exe.zig<br/>input/output shapes"]
    end
    
    subgraph "PJRTWrapperLayer"
        PjrtX["pjrtx.zig"]
        ClientX["Client"]
        BufferX["CustomCallBuffer"]
    end
    
    subgraph "PJRTCAPIBindings"
        PjrtCore["pjrt.zig"]
        ApiCore["Api struct"]
        ClientCore["c.PJRT_Api"]
        DeviceCore["c.PJRT_Device"]
        FFI["ffi.zig"]
    end
    
    subgraph "HardwareRuntimePlugins"
        CPU["libpjrt_cpu.so"]
        CUDA["libpjrt_cuda.so"]
        ROCM["libpjrt_rocm.so"]
        TPU["libpjrt_tpu.so"]
    end
    
    UserCode --> Platform
    UserCode --> Buffer
    UserCode --> Exe
    
    Platform --> ClientX
    Buffer --> BufferX
    Exe --> ClientX
    
    PjrtX --> ClientX
    ClientX --> ClientCore
    
    PjrtCore --> ApiCore
    ApiCore --> ClientCore
    ApiCore --> DeviceCore
    
    ApiCore --> CPU
    ApiCore --> CUDA
    ApiCore --> ROCM
    ApiCore --> TPU
    
    PjrtCore --> FFI
```

**ZML Runtime Layers**

| Layer | Components | Responsibility |
|-------|------------|----------------|
| **Application API** | `zml.Platform`, `zml.Buffer`, `zml.Exe` | High-level Zig API for device management and memory [zml/zml.zig:17-42](). |
| **PJRT Wrapper** | `zml.pjrtx` | Ergonomic wrappers for compilation and data type conversion [zml/pjrtx.zig:14-46](). |
| **PJRT C API** | `pjrt` | Low-level C FFI and struct size reflection for the PJRT spec [pjrt/pjrt.zig:85-98](). |
| **FFI Extensions** | `pjrt.ffi` | Support for custom calls, device memory allocation, and streams [pjrt/ffi.zig:81-145](). |
| **Hardware Plugins** | `.so` / `.dylib` | Vendor-specific implementations (XLA, CUDA, ROCm, etc.). |

Sources: [zml/platform.zig:117-147](), [zml/buffer.zig:25-38](), [pjrt/pjrt.zig:85-98](), [zml/pjrtx.zig:14-46](), [pjrt/ffi.zig:1-28]()

## Runtime Initialization

Initialization involves loading the hardware-specific dynamic library and creating a `pjrt.Client` which manages the physical devices.

**Initialization Workflow**

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant P as "zml.Platform"
    participant R as "platforms (pkg)"
    participant Api as "pjrt.Api"
    participant Client as "pjrt.Client"
    
    App->>P: Platform.init(allocator, io, target, opts)
    P->>R: platforms.load(allocator, io, target)
    R->>Api: Api.loadFrom(library_path)
    Note over Api: dlopen() + GetPjrtApi()
    Api-->>P: *const Api
    
    P->>Client: Client.init(api, named_values)
    Note over Client: PJRT_Client_Create
    Client-->>P: *pjrt.Client
    
    P->>P: Enumerate Devices & Memories
    P-->>App: *Platform
```

1. **API Discovery**: `pjrt.Api.loadFrom` uses `std.DynLib` to load the plugin and look up the `GetPjrtApi` symbol [pjrt/pjrt.zig:99-139]().
2. **Client Creation**: `zml.Platform` initialization calls the PJRT API to create a client, typically managed via `loadOrGetApi` [zml/platform.zig:52-61]().
3. **Hardware Enumeration**: The `zml.Platform` queries addressable devices [zml/platform.zig:124-147]() and memories [zml/platform.zig:75-84]() to build a local topology map.

For detailed information on API discovery, client creation, error codes, and FFI extensions, see [PJRT Interface](#3.1).

Sources: [zml/platform.zig:52-61](), [pjrt/pjrt.zig:99-139](), [zml/platform.zig:124-147]()

## Memory and Buffer Management

ZML distinguishes between host-side memory and accelerator `Buffer` objects. A `zml.Buffer` can be sharded across multiple physical devices.

**Buffer Entity Relationship**

```mermaid
graph LR
    subgraph "zml.Buffer (buffer.zig)"
        ZBuffer["Buffer struct"]
        ZShards["_shards: BoundedArray"]
    end
    
    subgraph "pjrt.Buffer (pjrt.zig)"
        PBuffer["*pjrt.Buffer (Opaque)"]
    end
    
    subgraph "Hardware (platform.zig)"
        Device["Device struct"]
        Memory["Memory struct"]
    end
    
    ZBuffer --> ZShards
    ZShards --> PBuffer
    PBuffer --> Device
    Device --> Memory
```

- **Sharding**: A single `zml.Buffer` can represent a tensor distributed across devices. The `_shards` array holds the underlying `pjrt.Buffer` handles [zml/buffer.zig:30-37]().
- **Memory Kinds**: ZML tracks if memory is `.device`, `.host_pinned`, or `.host_unpinned` via `Memory.Kind` to optimize DMA transfers [zml/platform.zig:64-69]().
- **Allocation**: Buffers can be created from raw bytes via `fromBytes` [zml/buffer.zig:158-160](), from existing slices, or as uninitialized placeholders.

For details on platform initialization, device selection, DMA allocators, and buffer pools, see [Platform and Buffer Management](#3.2).

Sources: [zml/buffer.zig:25-37](), [zml/platform.zig:63-69](), [zml/buffer.zig:103-154]()

## Execution Model

Execution is managed by the `zml.Exe` struct, which wraps a `pjrt.LoadedExecutable`. It handles the mapping of high-level ZML Buffers to the flat arrays of pointers required by the PJRT C API.

1. **Compilation**: An MLIR module is compiled into a `pjrt.LoadedExecutable` using `pjrtx.Client.compile` [zml/pjrtx.zig:17-46]().
2. **Argument Preparation**: `Exe.Arguments` translates structured Zig data into sharded buffer pointers for the hardware.
3. **Invocation**: The executable is launched on the hardware. This is typically asynchronous; users can call `buffer.await(io)` to synchronize.

For asynchronous compilation patterns, parallel weight loading, event synchronization, and the `zio` async runtime integration, see [Asynchronous Execution](#3.4).

Sources: [zml/exe.zig:13-62](), [zml/pjrtx.zig:17-46]()

## Supported Backends and Hardware Acceleration

ZML supports multiple hardware backends through its platform abstraction and plugin-based architecture. Availability is determined at build time via Bazel flags and runtime detection.

| Backend | Target Enum | Description |
|---------|-------------|-------------|
| **CPU** | `.cpu` | Default fallback using XLA's CPU runtime [zml/platform.zig:43](). |
| **CUDA** | `.cuda` | NVIDIA GPU support via PJRT plugins [zml/platform.zig:43](). |
| **ROCm** | `.rocm` | AMD GPU support using HIP and ROCm plugins [zml/platform.zig:43](). |
| **TPU** | `.tpu` | Google Cloud TPU acceleration [zml/platform.zig:43](). |
| **Neuron** | `.neuron` | AWS Inferentia and Trainium support [zml/platform.zig:43](). |
| **Metal** | `.metal` | Apple Silicon GPU support [zml/platform.zig:43](). |
| **OneAPI** | `.oneapi` | Intel accelerator support [zml/platform.zig:43](). |

For details on multi-accelerator support, platform preference ordering, and runtime detection, see [Hardware Acceleration](#3.3).

Sources: [zml/platform.zig:7-8](), [zml/platform.zig:37-50](), [zml/platform.zig:92-102]()

## Distributed Execution and Sharding

ZML supports multi-device and multi-node execution through explicit sharding specifications, physical/logical mesh topologies, and automated partitioners (GSPMD and Shardy).

For documentation on `zml.Sharding`, `PhysicalMesh`/`LogicalMesh`, partition specs, collectives (`allReduce`), and sharding examples, see [Sharding and Distributed Execution](#3.5).

Sources: [zml/platform.zig:14-15](), [zml/buffer.zig:15-16]()

---

# Page: PJRT Interface

# PJRT Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffi/zig_allocator.zig](ffi/zig_allocator.zig)
- [pjrt/BUILD.bazel](pjrt/BUILD.bazel)
- [pjrt/ffi.zig](pjrt/ffi.zig)
- [pjrt/pjrt.zig](pjrt/pjrt.zig)
- [zml/buffer.zig](zml/buffer.zig)
- [zml/pjrtx.zig](zml/pjrtx.zig)
- [zml/platform.zig](zml/platform.zig)

</details>



The PJRT (Portable JAX Runtime) interface is ZML's low-level abstraction layer for interacting with hardware accelerators. PJRT provides a C API that enables hardware-agnostic execution across CPUs, GPUs, TPUs, and other accelerators through dynamically-loaded plugins.

For information about higher-level platform management and device selection, see [Platform and Buffer Management](3.2). For details on specific hardware backends, see [Hardware Acceleration](3.3).

## Overview

PJRT is implemented as a thin Zig wrapper around the PJRT C API from XLA. The bindings are split across three primary modules:

- `pjrt/pjrt.zig`: Core C API bindings with direct mappings to PJRT structs and functions [pjrt/pjrt.zig:1-191]().
- `pjrt/ffi.zig`: Bindings for the XLA FFI extension, enabling custom calls and low-level device interaction [pjrt/ffi.zig:1-191]().
- `zml/pjrtx.zig`: ZML-specific extensions that add StableHLO serialization support and convenience methods for buffer handling [zml/pjrtx.zig:1-130]().

### Architecture and Data Flow

The following diagram maps the high-level system components to their respective code entities in the ZML codebase.

| System Name | Code Entity | File Location |
| :--- | :--- | :--- |
| **PJRT API Wrapper** | `pjrt.Api` | [pjrt/pjrt.zig:92-188]() |
| **PJRT Client** | `pjrt.Client` | [pjrt/pjrt.zig:1-191]() |
| **ZML Platform** | `zml.Platform` | [zml/platform.zig:1-205]() |
| **ZML Buffer** | `zml.Buffer` | [zml/buffer.zig:31-178]() |
| **FFI API** | `pjrt.ffi.Api` | [pjrt/ffi.zig:81-145]() |

```mermaid
graph TB
    User[""UserCode""]
    Platform[""zml.Platform""]
    PJRTX[""zml/pjrtx.zig::Client""]
    PJRT[""pjrt.Api""]
    CAPI[""PJRT_Api (XLA C API)""]
    Plugins[""libpjrt_*.so""]
    
    User --> Platform
    Platform --> PJRTX
    PJRTX --> PJRT
    PJRT --> CAPI
    CAPI --> Plugins
```

Sources: [pjrt/pjrt.zig:1-191](), [zml/pjrtx.zig:1-46](), [zml/platform.zig:1-73](), [zml/buffer.zig:31-47](), [pjrt/ffi.zig:81-145]()

## API Discovery and Loading

### Loading PJRT Plugins

PJRT plugins are dynamically loaded shared libraries implementing the PJRT C API.

```mermaid
graph LR
    LoadFrom[""Api.loadFrom""]
    DLOpen[""std.c.dlopen""]
    GetSymbol[""GetPjrtApi""]
    Init[""PJRT_Plugin_Initialize""]
    API[""pjrt.Api""]
    
    LoadFrom --> DLOpen
    DLOpen --> GetSymbol
    GetSymbol --> Init
    Init --> API
```

The `Api.loadFrom` function executes plugin discovery and initialization:
1. Opens the dynamic library using `std.c.dlopen` with `RTLD_GLOBAL` on Linux to ensure necessary symbols remain available [pjrt/pjrt.zig:106-131]().
2. Resolves the `GetPjrtApi` symbol, which yields the base `PJRT_Api` function table [pjrt/pjrt.zig:141-146]().
3. Invokes `PJRT_Plugin_Initialize` to initialize the plugin state [pjrt/pjrt.zig:147]().

Sources: [pjrt/pjrt.zig:106-150]()

### Struct Size Validation

PJRT uses `struct_size` fields for ABI compatibility across versions. ZML uses comptime reflection via `pjrt.meta.Struct` to construct extern structs matching the binary layout expected by the underlying C libraries, avoiding historical struct size mismatches [pjrt/pjrt.zig:14-56]().

Sources: [pjrt/pjrt.zig:14-56]()

## Core Type Hierarchy

| ZML/PJRT Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `pjrt.Api` | The main function pointer table for the plugin. | [pjrt/pjrt.zig:92-188]() |
| `pjrt.Client` | Connection handle to a hardware platform (e.g., CUDA, TPU). | [pjrt/pjrt.zig:1-191]() |
| `pjrt.Buffer` | A multi-dimensional array residing on accelerator memory. | [zml/buffer.zig:31-47]() |
| `pjrt.Device` | A physical or logical accelerator unit. | [zml/platform.zig:116-146]() |
| `pjrt.Memory` | A specific memory pool (Device, Host-Pinned, etc.). | [zml/platform.zig:62-114]() |

Sources: [pjrt/pjrt.zig:92-188](), [zml/platform.zig:62-146](), [zml/buffer.zig:31-47]()

## Device and Memory Enumeration

ZML's `zml.Platform` initializes by querying the underlying PJRT client for available devices, memories, and execution topology:
- **Device Enumeration**: Iterates over devices returned by the client and inspects addressable memories using `pjrt_device.addressableMemories` [zml/platform.zig:124-128]().
- **Memory Kinds**: Classifies memory pools into `.default`, `.device`, `.host_pinned`, or `.host_unpinned` via `Memory.kind()` [zml/platform.zig:85-102]().
- **Hardware Identification**: Queries local hardware identifiers via `Device.localHardwareId()` [zml/platform.zig:179-181]().

Sources: [zml/platform.zig:62-182]()

## Compilation and Execution Pipeline

ZML compiles high-level operations and MLIR modules down to PJRT `LoadedExecutable` objects via `zml.pjrtx.Client.compile`.

```mermaid
graph TB
    Module[""mlir.Module""]
    Serialize[""dialects.stablehlo.serializePortableArtifact2""]
    Compile[""client.compile""]
    Executable[""pjrt.LoadedExecutable""]
    
    Module --> Serialize
    Serialize --> Compile
    Compile --> Executable
```

1. **Version Negotiation**: Retrieves the supported StableHLO version via `api.stablehloCurrentVersion()` and resolves compatibility limits [zml/pjrtx.zig:17-23]().
2. **Serialization**: Serializes the cloned `mlir.Module` into portable StableHLO bytecode using `dialects.stablehlo.serializePortableArtifact2` [zml/pjrtx.zig:25-38]().
3. **Compilation**: Submits the bytecode and protocol buffer options to `client.compile` [zml/pjrtx.zig:40-45]().

Sources: [zml/pjrtx.zig:14-46]()

## Error Handling Patterns

PJRT C API calls return `*Error` pointers on failure. ZML captures these through `ApiError` [pjrt/pjrt.zig:58-75]().

The `innerCall` function orchestrates error translation:
1. Verifies that the requested method offset is within the bounds of the loaded plugin's `struct_size` [pjrt/pjrt.zig:168-171]().
2. Invokes the C function pointer and intercepts any non-null error pointer [pjrt/pjrt.zig:172-178]().
3. Translates the PJRT error code to a Zig `ApiError` via `interpretPjrtError` [pjrt/pjrt.zig:77-82, 179]().

Sources: [pjrt/pjrt.zig:58-82, 168-181]()

## FFI Extension and Custom Calls

PJRT supports extensions for low-level interaction such as the XLA FFI (Foreign Function Interface) used for custom calls.

- **FFI API**: `pjrt.ffi.Api` exposes operations like stream acquisition (`pjrt.ffi.Api.stream`) and device memory allocation (`pjrt.ffi.Api.allocateDeviceMemory`) [pjrt/ffi.zig:81-120]().
- **Execution Context**: `pjrt.ffi.ExecutionContext` allows custom kernels to retrieve execution context attributes, such as device ordinals [pjrt/ffi.zig:154-191]().
- **Zig Allocator Bridge**: `ZigAllocator` converts Zig's `std.mem.Allocator` into a C-compatible allocator struct (`c.zig_allocator`) for FFI interop [ffi/zig_allocator.zig:5-26]().

Sources: [pjrt/ffi.zig:81-191](), [ffi/zig_allocator.zig:5-26]()

---

# Page: Platform and Buffer Management

# Platform and Buffer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [pjrt/ffi.zig](pjrt/ffi.zig)
- [pjrt/pjrt.zig](pjrt/pjrt.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/buffer.zig](zml/buffer.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/pjrtx.zig](zml/pjrtx.zig)
- [zml/platform.zig](zml/platform.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



## Purpose and Scope

This document covers the runtime platform initialization, device management, and buffer lifecycle in ZML. It explains how ZML abstracts hardware accelerators through the `zml.Platform` abstraction and how data moves between host memory and device memory through `zml.Buffer` objects.

**Key responsibilities covered:**
- `zml.Platform` initialization and device discovery.
- Memory kind management (`device`, `host_pinned`, `host_unpinned`).
- DMA allocators and buffer pools in `zml.mem`.
- `zml.Buffer` allocation, sharding, and lifecycle management.
- Host-to-device and device-to-host data transfers.

Sources: [zml/platform.zig:1-115](), [zml/buffer.zig:26-178](), [zml/mem.zig:1-36]()

---

## Platform Architecture

### Platform Initialization and API Loading

ZML uses a provider-based architecture to load hardware-specific runtimes. The `zml.Platform` struct wraps a PJRT client and provides a unified interface for device management.

**Code Entity Mapping: Platform Initialization**
| System Component | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Target Enum** | `zml.Target` | [zml/platform.zig:7-7]() |
| **API Cache** | `api_map` | [zml/platform.zig:19-19]() |
| **API Loader** | `pjrt.Api.loadFrom` | [pjrt/pjrt.zig:106-106]() |
| **Plugin Init** | `PJRT_Plugin_Initialize` | [pjrt/pjrt.zig:147-147]() |

Title: Platform Initialization Flow
```mermaid
graph TB
    subgraph "Platform Initialization [zml/platform.zig]"
        Init["Platform.init(allocator, io, target, options)"]
        LoadAPI["loadOrGetApi(allocator, io, target)"]
        ApiMap["api_map: EnumArray(Target, ?*const pjrt.Api)"]
        PJRTInit["pjrt.Api.call(.PJRT_Plugin_Initialize)"]
    end

    subgraph "PJRT Loader [pjrt/pjrt.zig]"
        LoadFrom["Api.loadFrom(library_path)"]
        DlOpen["std.c.dlopen(RTLD_GLOBAL)"]
        GetApi["GetPjrtApi symbol lookup"]
    end

    subgraph "Hardware Targets [zml/platform.zig]"
        CPU["Target.cpu"]
        CUDA["Target.cuda"]
        ROCm["Target.rocm"]
        TPU["Target.tpu"]
        Neuron["Target.neuron"]
    end

    Init --> LoadAPI
    LoadAPI --> ApiMap
    LoadAPI --> LoadFrom
    LoadFrom --> DlOpen
    DlOpen --> GetApi
    GetApi --> PJRTInit
    PJRTInit --> CPU
    PJRTInit --> CUDA
    PJRTInit --> ROCm
    PJRTInit --> TPU
    PJRTInit --> Neuron
```

**API Loading Mechanism**

The loading process follows these steps:
1. **Target Selection**: The user selects a `Target` (e.g., `.cuda`, `.cpu`) or uses `Platform.auto()` [zml/platform.zig:7-7]().
2. **Dynamic Loading**: `pjrt.Api.loadFrom` uses `dlopen` with `RTLD_GLOBAL` (on Linux) to load the PJRT plugin, ensuring symbols from needed libraries are available in the global namespace [pjrt/pjrt.zig:110-131]().
3. **Symbol Retrieval**: It looks up the `GetPjrtApi` function pointer to retrieve the `pjrt.Api` struct [pjrt/pjrt.zig:141-146]().
4. **Plugin Initialization**: The `PJRT_Plugin_Initialize` method is called to prepare the backend [pjrt/pjrt.zig:147-147]().

Sources: [zml/platform.zig:51-60](), [pjrt/pjrt.zig:106-150]()

---

### Device and Memory Discovery

Once a platform is initialized, it enumerates addressable devices and their associated memory regions.

Title: Platform Device and Memory Hierarchy
```mermaid
graph LR
    subgraph "Platform Entity [zml/platform.zig]"
        Platform["Platform Struct"]
        Devices["devices: []Device"]
    end

    subgraph "Device Entity [zml/platform.zig]"
        Device["Device Struct"]
        PJRTDev["pjrt_device: *const pjrt.Device"]
        AddrMem["addressable_memories: []*const Memory"]
        MemByKind["memory_by_kind: EnumArray(Memory.Kind, ?*const Memory)"]
    end

    subgraph "Memory Entity [zml/platform.zig]"
        Memory["Memory Struct"]
        PJRTMen["pjrt_memory: *const pjrt.Memory"]
        Kind["Memory.Kind"]
    end

    Platform --> Devices
    Devices --> Device
    Device --> AddrMem
    Device --> MemByKind
    AddrMem -.-> Memory
    MemByKind -.-> Memory
    Memory --> Kind
```

**Memory Kinds**

ZML categorizes accelerator memory into four logical kinds [zml/platform.zig:62-68]():
- `default`: The primary memory associated with a device.
- `host_unpinned`: Standard host RAM.
- `host_pinned`: Page-locked host RAM for faster DMA transfers (often required by TPU/OneAPI) [zml/mem.zig:25-25]().
- `device`: On-device High Bandwidth Memory (HBM).

**DMA Allocators and Memory Pools (`zml.mem`)**

ZML provides specialized allocators for different platform needs in `zml/mem.zig`:
- **DmaMapAllocator**: Used for CUDA to map host memory for DMA (`dmaMap` / `dmaUnmap`) [zml/mem.zig:121-180]().
- **UninitializedBufferAllocator**: Used for TPU/OneAPI to allocate uninitialized buffers via PJRT for host-pinned memory [zml/mem.zig:38-119]().
- **DmaAllocator**: A union wrapper that selects the appropriate strategy based on the `Target` backend [zml/mem.zig:17-36]().
- **FixedBufferPool**: Manages block allocations using an internal queue (`std.Io.Queue`) for fixed-size buffer reuse [zml/mem.zig:182-197]().

Sources: [zml/platform.zig:62-147](), [zml/mem.zig:1-197]()

---

## Buffer Management

### Buffer Structure and Lifecycle

A `zml.Buffer` is a multi-dimensional array residing on accelerator memory. It is distinct from `zml.Tensor`, which is a symbolic representation used during compilation.

**Code Entity Mapping: Buffer Components**
| Code Entity | Role | File Reference |
| :--- | :--- | :--- |
| `zml.Buffer` | Main handle for multi-device data | [zml/buffer.zig:31-36]() |
| `zml.Buffer.Shards` | Container for per-device PJRT buffers | [zml/buffer.zig:37-38]() |
| `pjrt.Buffer` | FFI handle to hardware-specific buffer | [pjrt/pjrt.zig:286-310]() |
| `zml.Sharding` | Strategy for distributing data | [zml/buffer.zig:34-34]() |

**Buffer Sharding**

ZML supports multi-device execution by sharding buffers across multiple `pjrt.Buffer` objects [zml/buffer.zig:31-38]().
- A `zml.Buffer` contains a `Shards` collection (a `BoundedArray` of PJRT buffers) [zml/buffer.zig:37-38]().
- The number of shards is capped by `MAX_NUM_SHARDS` (defined as `Platform.MAX_NUM_DEVICES`) [zml/buffer.zig:37]().
- `Buffer.deinit()` iterates through all shards to release accelerator memory [zml/buffer.zig:74-79]().

Sources: [zml/buffer.zig:31-79](), [pjrt/pjrt.zig:286-310]()

---

### Host-to-Device Transfers

The primary way to move data to an accelerator is `Buffer.from` or `Buffer.fromBytes` / `Buffer.fromSlice`.

| Function | Input | Purpose |
| :--- | :--- | :--- |
| `fromBytes` | `[]const u8` | Copies raw bytes to device memory with specific shape [zml/buffer.zig:182-185](). |
| `fromSlice` | `zml.Slice` | Copies structured data with shape info [zml/buffer.zig:187-190](). |
| `from` | `[]const u8` + options | Low-level copy routine handling custom memory kinds [zml/buffer.zig:125-178](). |

**Transfer Semantics**

When transferring data, ZML uses `host_buffer_semantics = .ImmutableUntilTransferCompletes` [zml/buffer.zig:164](). This allows the PJRT runtime to perform the copy while the host continues. The `Buffer.await()` method blocks until the `readyEvent` of all shards is signaled.

Sources: [zml/buffer.zig:125-190]()

---

### Execution and Result Retrieval

Compiled executables (`zml.Exe`) consume and produce `zml.Buffer` objects [zml/exe.zig:16-31]().

1. **Argument Preparation**: `exe.args(allocator)` creates an `Arguments` container [zml/exe.zig:73-75]().
2. **Setting Arguments**: ZML buffers are mapped to the flat array of PJRT buffers expected by the executable [zml/exe.zig:136-171]().
3. **Execution**: `exe.call` triggers the accelerator.
4. **Result Retrieval**: Results are wrapped back into new `zml.Buffer` objects [zml/exe.zig:77-79]().

**Memory Mapping and Alignment**

For CPU and other backends, ZML ensures alignment through `CustomCallBuffer.ALIGN` (64 bytes) to mimic standard XLA alignment requirements [zml/pjrtx.zig:85-91](). The `CustomCallBuffer` struct facilitates data passing between PJRT and custom FFI handlers [zml/pjrtx.zig:56-104]().

Sources: [zml/exe.zig:16-171](), [zml/pjrtx.zig:56-104](), [pjrt/ffi.zig:101-137]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/zig_options.bzl](bazel/zig_options.bzl)
- [platforms/BUILD.bazel](platforms/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cpu/cpu.zig](platforms/cpu/cpu.zig)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/cuda.zig](platforms/cuda/cuda.zig)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/metal/metal.zig](platforms/metal/metal.zig)
- [platforms/neuron/neuron.zig](platforms/neuron/neuron.zig)
- [platforms/platforms.zig](platforms/platforms.zig)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [platforms/rocm/rocm.zig](platforms/rocm/rocm.zig)
- [platforms/tpu/tpu.zig](platforms/tpu/tpu.zig)
- [third_party/arocc/arocc.bazel](third_party/arocc/arocc.bazel)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

This page documents ZML's multi-accelerator support system, which enables applications to run on diverse hardware backends (CPU, CUDA GPUs, ROCm GPUs, Google TPUs, AWS Trainium/Inferentia, Apple Metal, and Intel OneAPI) through a unified interface. The system uses the PJRT (Portable JAX Runtime) plugin architecture to abstract hardware-specific details while providing runtime detection and automatic platform selection.

For information about buffer memory allocation and transfer between host and device, see [Platform and Buffer Management](#3.2). For details about the PJRT C API bindings, see [PJRT Interface](#3.1). For specific runtime implementations, see subsections [CPU Runtime](#3.3.1), [CUDA Runtime](#3.3.2), [ROCm Runtime](#3.3.3), [TPU and Neuron Runtimes](#3.3.4), and [Metal and OneAPI Runtimes](#3.3.5).

Sources: [platforms/BUILD.bazel:5-13]()

## Architecture Overview

ZML's hardware acceleration is built on three layers: the user-facing `Platform` abstractions, the PJRT plugin interface, and the hardware-specific runtime libraries. The entry point for platform configuration and feature flags is defined in `platforms/BUILD.bazel` and `platforms/platforms.zig`.

### System Component Mapping
The following diagram maps high-level system components to their corresponding code entities and file locations.

```mermaid
graph TB
    subgraph "Platform Abstraction [platforms/BUILD.bazel]"
        PLAT_FLAGS["bool_flag(runtime)"]
        PLAT_OPTS["platforms/options"]
    end
    
    subgraph "Runtime Implementation [platforms/]"
        CUDA_L["platforms/cuda/cuda.zig: load()"]
        ROCM_L["platforms/rocm/rocm.zig: load()"]
        NEURON_L["platforms/neuron/neuron.zig: load()"]
        TPU_L["platforms/tpu/tpu.zig: load()"]
        CPU_L["platforms/cpu/cpu.zig: load()"]
    end
    
    subgraph "PJRT Interface [pjrt/]"
        PJRT_LOAD["pjrt.Api.loadFrom(path)"]
    end
    
    subgraph "Plugin Binaries & Sandboxes"
        CPU_SO["libzml_cpu.so"]
        CUDA_SO["libzml_cuda.so"]
        ROCM_SO["libzml_rocm.so"]
        NEURON_SO["libzml_neuron.so"]
        TPU_SO["libzml_tpu.so"]
    end
    
    PLAT_FLAGS --> PLAT_OPTS
    PLAT_OPTS --> CUDA_L
    PLAT_OPTS --> ROCM_L
    PLAT_OPTS --> NEURON_L
    PLAT_OPTS --> TPU_L
    PLAT_OPTS --> CPU_L
    
    CUDA_L --> PJRT_LOAD
    ROCM_L --> PJRT_LOAD
    NEURON_L --> PJRT_LOAD
    TPU_L --> PJRT_LOAD
    CPU_L --> PJRT_LOAD
    
    PJRT_LOAD -.-> CPU_SO
    PJRT_LOAD -.-> CUDA_SO
    PJRT_LOAD -.-> ROCM_SO
    PJRT_LOAD -.-> NEURON_SO
    PJRT_LOAD -.-> TPU_SO
```

Sources: [platforms/BUILD.bazel:1-40](), [platforms/cuda/cuda.zig:81-132](), [platforms/rocm/rocm.zig:37-73](), [platforms/neuron/neuron.zig:122-150](), [platforms/tpu/tpu.zig:35-60](), [platforms/cpu/cpu.zig:17-43]()

## Platform Selection and Runtime Detection

ZML implements platform detection with preference ordering that checks build-time option flags (`platforms/options`) and active device files or cloud environments before loading the respective PJRT plugin binary via Bazel runfiles.

### Supported Platforms

| Platform Tag | Runtime Implementation | Detection Logic / Constraints |
|--------------|------------------------|-----------------------------|
| `.tpu` | `platforms/tpu` | Checks for Google Compute Engine product name (`isOnGCP`). [platforms/tpu/tpu.zig:20-33]() |
| `.neuron` | `platforms/neuron` | Checks for `/dev/neuron0` and Amazon EC2 environment (`isRunningOnEC2`). [platforms/neuron/neuron.zig:101-119]() |
| `.cuda` | `platforms/cuda` | Probes for NVIDIA device nodes (`/dev/nvidiactl`, `/dev/dxg`) and validates CUDA compatibility. [platforms/cuda/cuda.zig:33-68]() |
| `.rocm` | `platforms/rocm` | Probes for `/dev/kfd` and `/dev/dri`. [platforms/rocm/rocm.zig:18-22]() |
| `.metal` | `platforms/metal` | Restricted to macOS on aarch64 (`Apple Silicon`). [platforms/BUILD.bazel:75-82]() |
| `.cpu` | `platforms/cpu` | Universal fallback, available across Linux, macOS, and Windows. [platforms/cpu/cpu.zig:13-43]() |

Sources: [platforms/BUILD.bazel:5-82](), [platforms/tpu/tpu.zig:12-46](), [platforms/neuron/neuron.zig:97-135](), [platforms/cuda/cuda.zig:29-68](), [platforms/rocm/rocm.zig:14-23](), [platforms/cpu/cpu.zig:13-43]()

### Hardware Probing Logic
The system performs active environment probing to ensure hardware devices exist before attempting to resolve runfiles paths and load plugins.

```mermaid
graph LR
    subgraph "Runfiles Resolution"
        RUNFILES["bazel.runfiles()"]
        RLOCATION["r.rlocation()"]
    end

    subgraph "Probing Modules"
        GCP["platforms/tpu/tpu.zig: isOnGCP()"]
        EC2["platforms/neuron/neuron.zig: isRunningOnEC2()"]
        NV["platforms/cuda/cuda.zig: hasNvidiaDevice()"]
        ROC["platforms/rocm/rocm.zig: hasRocmDevices()"]
    end

    GCP --> LOAD_T["tpu.load()"]
    EC2 --> LOAD_N["neuron.load()"]
    NV --> LOAD_C["cuda.load()"]
    ROC --> LOAD_R["rocm.load()"]
    
    LOAD_T --> RLOCATION
    LOAD_N --> RLOCATION
    LOAD_C --> RLOCATION
    LOAD_R --> RLOCATION
```

Sources: [platforms/tpu/tpu.zig:20-53](), [platforms/neuron/neuron.zig:101-143](), [platforms/cuda/cuda.zig:62-104](), [platforms/rocm/rocm.zig:17-55]()

## Plugin-Based Architecture

ZML uses a modular plugin architecture where hardware backends are packaged as separate Bazel modules and loaded dynamically at runtime via `dlopen` wrappers (`pjrt.Api.loadFrom`).

### CUDA Runtime
The CUDA backend manages complex dependencies including NVIDIA redistributables (cuDNN, NCCL, NVSHMEM), compatibility probes, and library interceptors.
- For details, see [CUDA Runtime](#3.3.2).

### ROCm Runtime
The ROCm backend handles AMD GPU support. It relies on environment configuration (`ROCM_PATH`) and custom `dlopen`/`fopen` interception via `zmlxrocm`.
- For details, see [ROCm Runtime](#3.3.3).

### TPU and Neuron Runtimes
These runtimes provide support for Google Cloud TPUs and AWS Trainium/Inferentia accelerators.
- For details, see [TPU and Neuron Runtimes](#3.3.4).

### CPU Runtime
The default fallback runtime providing XLA-based execution on multi-core CPU processors.
- For details, see [CPU Runtime](#3.3.1).

### Metal and OneAPI Runtimes
Covers Apple Silicon GPU acceleration via Metal and Intel OneAPI/Level-Zero support.
- For details, see [Metal and OneAPI Runtimes](#3.3.5).

Sources: [platforms/cuda/cuda.bzl:1-202](), [platforms/rocm/rocm.bzl:1-157](), [platforms/cpu/cpu.zig:17-43](), [platforms/metal/metal.bzl:1-19]()

---

# Page: CPU Runtime

# CPU Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpu/BUILD.bazel](platforms/cpu/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cpu/packages.lock.json](platforms/cpu/packages.lock.json)
- [platforms/cpu/packages.yaml](platforms/cpu/packages.yaml)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/libzml_cuda.BUILD.bazel](platforms/cuda/libzml_cuda.BUILD.bazel)
- [platforms/cuda/packages.lock.json](platforms/cuda/packages.lock.json)
- [platforms/cuda/packages.yaml](platforms/cuda/packages.yaml)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/libzml_rocm.BUILD.bazel](platforms/rocm/libzml_rocm.BUILD.bazel)
- [platforms/rocm/packages.lock.json](platforms/rocm/packages.lock.json)
- [platforms/rocm/packages.yaml](platforms/rocm/packages.yaml)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

This document details the CPU PJRT (Portable JAX Runtime) plugin implementation in ZML. The CPU runtime serves as the universal fallback execution backend, enabling model execution on x86_64 and ARM64 processors across Linux and macOS without requiring specialized accelerator hardware.

For information about other hardware accelerators, see [CUDA Runtime](3.3.2), [ROCm Runtime](3.3.3), and [TPU and Neuron Runtimes](3.3.4).

Sources: [platforms/cpu/cpu.bzl:1-60](), [platforms/cpu/BUILD.bazel:21-60]()

---

## Overview

The CPU runtime is implemented as a pre-compiled PJRT plugin (`libzml_cpu`) integrated into the ZML build system via Bazel. It interfaces between ZML's PJRT bindings and XLA's CPU compiler backend. Unlike GPU runtimes such as CUDA, which require complex dependency management and sandboxed redistributables, the CPU plugin is designed for immediate availability across supported operating systems.

### CPU Runtime Entity Mapping

The following diagram bridges the ZML build abstractions to the specific code entities and artifacts used for CPU execution.

```mermaid
graph TB
    subgraph "ZML Build Entities (Code Space)"
        ZIG_LIB["zig_library: cpu"]
        CC_LIB["cc_library: libzml_cpu"]
        SANDBOX["copy_to_directory: sandbox"]
    end
    
    subgraph "Platform Configuration"
        DARWIN_ARM["config_setting: darwin_arm64"]
        DARWIN_AMD["config_setting: darwin_amd64"]
        LINUX_OS["@platforms//os:linux"]
    end
    
    subgraph "External Artifacts (PJRT Plugins)"
        ART_DARWIN_ARM["@libzml_cpu_darwin_arm64//:libzml_cpu"]
        ART_DARWIN_AMD["@libzml_cpu_darwin_amd64//:libzml_cpu"]
        ART_LINUX_AMD["@libzml_cpu_linux_amd64//:libzml_cpu"]
    end

    ZIG_LIB -- "enables" --> CC_LIB
    CC_LIB -- "data dependency" --> SANDBOX
    
    SANDBOX -- "selects based on platform" --> DARWIN_ARM
    SANDBOX -- "selects based on platform" --> DARWIN_AMD
    SANDBOX -- "selects based on platform" --> LINUX_OS
    
    DARWIN_ARM -.-> ART_DARWIN_ARM
    DARWIN_AMD -.-> ART_DARWIN_AMD
    LINUX_OS -.-> ART_LINUX_AMD
```

Sources: [platforms/cpu/BUILD.bazel:5-60](), [platforms/cpu/cpu.bzl:29-61]()

---

## Platform-Specific Builds

The CPU runtime supports three primary platform/architecture combinations. These are managed via the `cpu_plugin` module extension in the Bazel build configuration [platforms/cpu/cpu.bzl:42-61]().

### Supported Platforms and Constraints

| Name | OS Constraint | CPU Constraint | External Repository |
| :--- | :--- | :--- | :--- |
| `darwin_arm64` | `macos` | `aarch64` | `@libzml_cpu_darwin_arm64` [platforms/cpu/BUILD.bazel:6-11](), [platforms/cpu/cpu.bzl:56-61]() |
| `darwin_amd64` | `macos` | `x86_64` | `@libzml_cpu_darwin_amd64` [platforms/cpu/BUILD.bazel:13-19](), [platforms/cpu/cpu.bzl:49-55]() |
| `linux_amd64` | `linux` | `x86_64` | `@libzml_cpu_linux_amd64` [platforms/cpu/cpu.bzl:42-48]() |

Sources: [platforms/cpu/BUILD.bazel:5-19](), [platforms/cpu/cpu.bzl:42-61]()

### Artifact Management

The CPU runtime artifacts are fetched as compressed tarballs from the ZML mirror servers [platforms/cpu/cpu.bzl:46,53,60](). The build system distinguishes between Linux and Darwin via target configurations:
- **Linux**: Uses shared objects (`.so`) alongside `llvm-libunwind1` [platforms/cpu/cpu.bzl:9-21]().
- **Darwin**: Uses dynamic libraries (`.dylib`) [platforms/cpu/cpu.bzl:23-27]().

The `copy_to_directory` rule named `sandbox` aggregates these platform-specific binaries into a standardized directory structure at `sandbox/lib` [platforms/cpu/BUILD.bazel:21-34]().

Sources: [platforms/cpu/cpu.bzl:9-61](), [platforms/cpu/BUILD.bazel:21-34]()

---

## Runtime Implementation and Loading

The Zig interface for the CPU runtime is defined in `platforms/cpu/cpu.zig`. It provides the logic to detect availability and load the PJRT API via the Bazel runfiles system.

### Logic Flow: CPU Runtime Selection

```mermaid
sequenceDiagram
    participant Platform as "zml.Platform"
    participant CPU as "platforms/cpu/cpu.zig"
    participant Bazel as "bazel.runfiles"
    participant PJRT as "pjrt.Api"

    Platform->>CPU: isEnabled()
    Note over CPU: Checks @hasDecl(c, "ZML_RUNTIME_CPU")
    CPU-->>Platform: bool

    Platform->>CPU: load(allocator, io)
    CPU->>Bazel: rlocation("zml/platforms/cpu/sandbox/lib")
    Bazel-->>CPU: sandbox_path
    CPU->>CPU: Determine extension (.so vs .dylib)
    CPU->>PJRT: loadFrom(path_to_sandbox_plugin)
    PJRT-->>CPU: *const pjrt.Api
    CPU-->>Platform: *const pjrt.Api
```

Sources: [platforms/cpu/BUILD.bazel:42-60](), [platforms/cpu/cpu.bzl:9-27]()

### Key Functions

- **`isEnabled()`**: Returns true if the build was configured with CPU support enabled, verifying compile-time declarations in the C bindings [platforms/cpu/BUILD.bazel:48-60]().
- **`load()`**: Orchestrates the loading of the PJRT plugin utilizing Bazel runfiles to locate the library binary in the execution sandbox.

Sources: [platforms/cpu/BUILD.bazel:42-60]()

---

## Comparison with Accelerator Runtimes

The CPU runtime is distinct from accelerator runtimes (CUDA, ROCm) in its dependency management and initialization requirements. While accelerator runtimes require hardware probing and dynamic loading shims (e.g., `zmlxcuda`), the CPU runtime assumes standard host OS compatibility.

| Feature | CPU Runtime (`platforms/cpu`) | CUDA Runtime (`platforms/cuda`) |
| :--- | :--- | :--- |
| **Primary Artifact** | Pre-compiled PJRT `.so`/`.dylib` [platforms/cpu/cpu.bzl:13,25]() | `libzml_cuda.so` + Sandbox [platforms/cuda/libzml_cuda.BUILD.bazel:8-24]() |
| **Hardware Probe** | None (Host CPU fallback) | Device capability check [platforms/cuda/cuda.bzl:29-35]() |
| **Compatibility** | Cross-platform (Linux/Darwin) [platforms/cpu/BUILD.bazel:24-26]() | Linux x86_64 / SBSA [platforms/cuda/cuda.bzl:6]() |

### XLA Integration

The CPU runtime utilizes the XLA CPU backend. The PJRT plugin interfaces directly with the XLA CPU compilation pipeline, which leverages LLVM code generation to target host instructions (such as AVX or NEON) for maximum numerical execution efficiency.

Sources: [platforms/cpu/cpu.bzl:42-61](), [platforms/cpu/BUILD.bazel:21-34]()

---

# Page: CUDA Runtime

# CUDA Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/zml-smi/platforms/nvml/BUILD.bazel](bin/zml-smi/platforms/nvml/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cpu/packages.lock.json](platforms/cpu/packages.lock.json)
- [platforms/cpu/packages.yaml](platforms/cpu/packages.yaml)
- [platforms/cuda/BUILD.bazel](platforms/cuda/BUILD.bazel)
- [platforms/cuda/compat_probe.zig](platforms/cuda/compat_probe.zig)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/packages.lock.json](platforms/cuda/packages.lock.json)
- [platforms/cuda/packages.yaml](platforms/cuda/packages.yaml)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/neuron/BUILD.bazel](platforms/neuron/BUILD.bazel)
- [platforms/neuron/neuron.bzl](platforms/neuron/neuron.bzl)
- [platforms/neuron/requirements.lock.txt](platforms/neuron/requirements.lock.txt)
- [platforms/rocm/BUILD.bazel](platforms/rocm/BUILD.bazel)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [platforms/tpu/BUILD.bazel](platforms/tpu/BUILD.bazel)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

This document describes ZML's CUDA runtime support, which enables execution on NVIDIA GPUs through the PJRT (Portable JAX Runtime) plugin interface. The CUDA runtime provides hardware acceleration for tensor operations by integrating NVIDIA's CUDA Toolkit, cuDNN, NCCL, and related libraries into a self-contained sandbox environment.

For general information about ZML's multi-accelerator architecture, see [Hardware Acceleration](3.3). For details about PJRT interface abstractions, see [PJRT Interface](3.1). For ROCm/AMD GPU support, see [ROCm Runtime](3.3.3).

Sources: [platforms/cuda/cuda.bzl:1-20](), [platforms/cuda/cuda.zig:1-15]()

## Architecture Overview

The CUDA runtime follows a plugin-based architecture where all NVIDIA dependencies are isolated in a sandbox directory structure, loaded dynamically at runtime without requiring system-wide CUDA installations.

### High-Level Architecture (Code Entity Space)

```mermaid
graph TB
    subgraph "ApplicationLayer"
        APP["zml.Context.init()"]
        CUDA_ZIG["platforms/cuda/cuda.zig"]
    end
    
    subgraph "PJRTPluginLayer"
        LIBPJRT["libpjrt_cuda.so"]
        SHIM["platforms/cuda/zmlxcuda.zig::<br/>zmlxcuda_dlopen"]
    end
    
    subgraph "SandboxDirectory"
        CUDART["libcudart.so.13"]
        CUBLAS["libcublas.so.13<br/>libcublasLt.so.13"]
        CUDNN["libcudnn*.so.9"]
        NCCL["libnccl.so.2"]
        NVRTC["libnvrtc.so.13"]
        PTXAS["bin/ptxas<br/>bin/nvlink"]
    end
    
    subgraph "NVIDIAHardware"
        GPU["/dev/nvidiactl<br/>/dev/dxg"]
    end
    
    APP --> CUDA_ZIG
    CUDA_ZIG -->|"setupXlaGpuCudaDirFlag()"| ENV["XLA_FLAGS env var"]
    CUDA_ZIG -->|"pjrt.Api.loadFrom()"| LIBPJRT
    
    LIBPJRT -->|"$ORIGIN rpath"| SHIM
    LIBPJRT -->|"$ORIGIN rpath"| CUDART
    LIBPJRT --> CUBLAS
    LIBPJRT --> CUDNN
    LIBPJRT --> NCCL
    LIBPJRT --> NVRTC
    
    LIBPJRT -->|"runtime compilation"| PTXAS
    
    SHIM -->|"zmlxcuda_dlopen"| GPU
    CUDART --> GPU
```

Sources: [platforms/cuda/zmlxcuda.zig:5-28](), [platforms/cuda/cuda.zig:61-130]()

### Component Responsibilities

| Component | File/Target | Purpose |
|-----------|-------------|---------|
| **libpjrt_cuda.so** | Downloaded from GitHub releases | XLA PJRT plugin for CUDA execution |
| **libzmlxcuda.so.0** | [platforms/cuda/BUILD.bazel:10-19]() | Shim library for `dlopen` interception and path redirection |
| **Sandbox Directory** | [platforms/cuda/cuda.bzl:37-170]() | Self-contained NVIDIA dependency tree |
| **cuda.bzl** | [platforms/cuda/cuda.bzl:1-170]() | Bazel extension for dependency management and redistributable fetching |

Sources: [platforms/cuda/cuda.bzl:37-170](), [platforms/cuda/BUILD.bazel:10-19]()

## NVIDIA Dependencies

ZML downloads NVIDIA redistributable packages directly from `developer.download.nvidia.com` rather than requiring system-wide CUDA installations. This ensures reproducible builds and version consistency across different host environments.

### Version Matrix

| Library | Version | Source |
|---------|---------|--------|
| **CUDA Toolkit** | 13.3.0 | NVIDIA CUDA Redistributable [platforms/cuda/cuda.bzl:9-10]() |
| **cuDNN** | 9.24.0 | NVIDIA cuDNN Redistributable [platforms/cuda/cuda.bzl:14-15]() |
| **NVSHMEM** | 3.6.5 | NVIDIA NVSHMEM Redistributable [platforms/cuda/cuda.bzl:18-19]() |

Sources: [platforms/cuda/cuda.bzl:8-20]()

### CUDA Toolkit Components

The following CUDA packages are extracted from the redistributable archives and exposed as Bazel targets in [platforms/cuda/cuda.bzl:37-170]():

```mermaid
graph LR
    subgraph "CudaToolkitPackages"
        CUDART["cuda_cudart<br/>libcudart.so.13<br/>cuda.h"]
        CUPTI["cuda_cupti<br/>libcupti.so.13"]
        NVTX["cuda_nvtx<br/>libnvtx3interop.so"]
        NVCC["cuda_nvcc<br/>ptxas, nvlink"]
        NVVM["libnvvm<br/>cicc, libdevice.10.bc"]
        NVRTC["cuda_nvrtc<br/>libnvrtc.so.13"]
        CUBLAS["libcublas<br/>libcublas.so.13"]
        CUFFT["libcufft<br/>libcufft.so.12"]
        CUSOLVER["libcusolver<br/>libcusolver.so.12"]
        CUSPARSE["libcusparse<br/>libcusparse.so.12"]
        NVJITLINK["libnvjitlink<br/>libnvJitLink.so.13"]
    end
    
    CUDART -.->|"Device management"| GPU["NVIDIA GPU"]
    CUBLAS -.->|"Linear algebra"| GPU
    NVRTC -.->|"Runtime compilation"| NVCC
```

Sources: [platforms/cuda/cuda.bzl:37-170]()

### cuDNN and Multi-GPU Libraries

| Package | Libraries | Purpose |
|---------|-----------|---------|
| **cuDNN** | `libcudnn*.so.9` (9 libraries) | Deep learning primitives [platforms/cuda/cuda.bzl:173-188]() |
| **NVSHMEM** | `libnvshmem_host.so.3`, `nvshmem_transport_ibrc.so.5` | PGAS-style multi-GPU communication [platforms/cuda/cuda.bzl:191-202]() |

Sources: [platforms/cuda/cuda.bzl:172-202]()

## Runtime Initialization and Loading

The `platforms/cuda/cuda.zig` file handles the runtime discovery and initialization of the CUDA PJRT plugin.

### Loading Sequence

1. **Detection**: The runtime checks for NVIDIA devices via available device driver nodes [platforms/cuda/cuda.zig:1-30]().
2. **Compatibility Probe**: It runs `bin/compat_probe` ([platforms/cuda/compat_probe.zig:1-39](), [platforms/cuda/BUILD.bazel:4-8]()) to determine if CUDA compatibility libraries are required.
3. **Environment Configuration**: It sets the `XLA_FLAGS` environment variable to include `--xla_gpu_cuda_data_dir`, pointing to the sandbox.
4. **Plugin Loading**: It loads the PJRT API dynamically.

Sources: [platforms/cuda/cuda.zig:1-130](), [platforms/cuda/compat_probe.zig:1-39]()

## Sandbox Assembly and Patchelf Modifications

The sandbox directory is constructed by Bazel build rules, which use `patchelf` to modify the PJRT plugin and then aggregate all dependencies into a single directory tree.

### Patchelf and Interception Architecture (Code Entity Space)

```mermaid
graph LR
    ORIGINAL["libpjrt_cuda.so<br/>(original)"]
    PATCHELF["bazel:patchelf.bzl<br/>patchelf rule"]
    MODIFIED["libpjrt_cuda.so<br/>(modified)"]
    
    ORIGINAL --> PATCHELF
    
    PATCHELF -->|"add_needed"| NEEDED["DT_NEEDED:<br/>libzmlxcuda.so.0"]
    PATCHELF -->|"rename_dynamic_symbols"| RENAME["dlopen →<br/>platforms/cuda/zmlxcuda.zig::zmlxcuda_dlopen"]
    PATCHELF -->|"set_rpath"| RPATH["RPATH: $ORIGIN"]
    
    NEEDED --> MODIFIED
    RENAME --> MODIFIED
    RPATH --> MODIFIED
```

Sources: [platforms/cuda/cuda.bzl:76-83](), [platforms/cuda/zmlxcuda.zig:5-28]()

### Runtime Library Interception (`zmlxcuda`)

The `zmlxcuda_dlopen` function in `platforms/cuda/zmlxcuda.zig` acts as a traffic controller for library loading. It maps generic library names (e.g., `libcublas.so`) to their versioned counterparts in the sandbox (e.g., `libcublas.so.13`) using a `std.StaticStringMap` [platforms/cuda/zmlxcuda.zig:6-16](). It prepends the absolute path of the current shared object directory using `stdx.process.selfSharedObjectDirPath()` to ensure the correct library is loaded from the sandbox [platforms/cuda/zmlxcuda.zig:18-25]().

Sources: [platforms/cuda/zmlxcuda.zig:5-28]()

### Final Sandbox Structure

The redistributables are organized into a layout expected by the PJRT plugin:
- `lib/*`: Shared libraries (`libcudart.so.13`, `libcublas.so.13`, `libnccl.so.2`, etc.) [platforms/cuda/cuda.bzl:56-169]()
- `bin/*`: Tools such as `ptxas` and `nvlink` [platforms/cuda/cuda.bzl:125-133]()
- `compat/*`: Compatibility drivers (`libcuda.so.1`, etc.) patched with `$ORIGIN` rpaths [platforms/cuda/cuda.bzl:29-100]()

Sources: [platforms/cuda/cuda.bzl:29-170]()

## Linker and Build Configuration

The `libpjrt_cuda` library is linked with specific options to ensure correct behavior during lazy loading, utilizing `-Wl,-z,lazy` to defer function call resolution until invocation. This allows downstream consumers to resolve weak symbols dynamically through the sandbox mechanisms.

Sources: [platforms/cuda/BUILD.bazel:1-64]()

---

# Page: ROCm Runtime

# ROCm Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpu/BUILD.bazel](platforms/cpu/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/libzml_cuda.BUILD.bazel](platforms/cuda/libzml_cuda.BUILD.bazel)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/libzml_rocm.BUILD.bazel](platforms/rocm/libzml_rocm.BUILD.bazel)
- [platforms/rocm/merge_amdgpu_ids.zig](platforms/rocm/merge_amdgpu_ids.zig)
- [platforms/rocm/packages.lock.json](platforms/rocm/packages.lock.json)
- [platforms/rocm/packages.yaml](platforms/rocm/packages.yaml)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

The ROCm Runtime provides AMD GPU acceleration support for ZML through the PJRT interface. This document describes the ROCm PJRT plugin integration, including package management via Bazel, custom symbol interception via `zmlxrocm` to handle runtime pathing and file access, bytecode selection for specific GPU architectures (GFX), and hermetic sandbox assembly.

For information about other hardware backends, see CPU Runtime ([3.3.1]()), CUDA Runtime ([3.3.2]()), and TPU/Neuron Runtimes ([3.3.4]()). For the general PJRT abstraction layer, see [3.1]().

---

## Overview

The ROCm runtime enables ZML to execute models on AMD GPUs using the ROCm software stack. The implementation follows a plugin architecture where the PJRT plugin (`libpjrt_rocm.so`) and all ROCm dependencies are bundled in a hermetic sandbox directory. At runtime, ZML dynamically loads the plugin from this sandbox, eliminating system-level ROCm installation requirements.

**Key Features:**
- **Hermetic deployment**: Managed via Bazel-integrated APT package fetching and sandbox assembly.
- **Symbol Interception**: Uses `zmlxrocm` to override `dlopen`, `fopen64`, and `pthread_attr_setstacksize` for path redirection and compatibility.
- **Architecture Selection**: Filters GPU kernel bytecodes (GFX) at build time to reduce binary size.
- **Dynamic Loading**: Discovers and initializes the PJRT API from the local runfiles.

Sources: [platforms/rocm/rocm.zig:1-64](), [platforms/rocm/rocm.bzl:1-160]()

---

## Architecture Overview

The ROCm runtime bridges the high-level ZML `Platform` API to the AMD hardware via the PJRT C API.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| **Runtime Loader** | `pub fn load` | [platforms/rocm/rocm.zig:35-64]() |
| **Interposer Library** | `zmlxrocm` | [platforms/rocm/zmlxrocm.zig:5-67]() |
| **Sandbox Assembly** | `copy_to_directory(name = "sandbox", ...)` | [platforms/rocm/libzml_rocm.BUILD.bazel:40-116]() |
| **Package Definition** | `_UBUNTU_PACKAGES` / `_rocm_base_build_files` | [platforms/rocm/rocm.bzl:23-27](), [platforms/rocm/rocm.bzl:88-160]() |
| **Symbol Renaming** | `rename_dynamic_symbols` | [platforms/rocm/rocm.bzl:37-40](), [platforms/rocm/libzml_rocm.BUILD.bazel:13-15]() |
| **ID Merging Tool** | `zig_binary(name = "merge_amdgpu_ids", ...)` | [platforms/rocm/libzml_rocm.BUILD.bazel:19-22]() |

### Data Flow Diagram

```mermaid
graph TD
    subgraph "ZML Application Space"
        ZmlPlat["zml.Platform"]
        RocmZig["platforms/rocm/rocm.zig"]
    end

    subgraph "Hermetic Sandbox (@libpjrt_rocm//:sandbox)"
        PJRT_SO["lib/libpjrt_rocm.so"]
        ZMLX_SO["lib/libzmlxrocm.so.0"]
        ROCm_Libs["ROCm Shared Libs<br/>(hip, rocblas, rccl, etc)"]
        GFX_Files["GPU Bytecode<br/>(amdgcn/*.bc, *.co)"]
        AMDGPU_IDS["share/libdrm/amdgpu.ids"]
    end

    subgraph "Hardware / Kernel"
        KFD["/dev/kfd"]
        DRI["/dev/dri"]
    end

    ZmlPlat -->|"calls load()"| RocmZig
    RocmZig -->|"checks"| KFD
    RocmZig -->|"checks"| DRI
    RocmZig -->|"dlopen"| PJRT_SO
    
    PJRT_SO -->|"depends on"| ZMLX_SO
    PJRT_SO -->|"links"| ROCm_Libs
    ROCm_Libs -->|"loads"| GFX_Files
    
    ZMLX_SO -.->|"intercepts dlopen/fopen/pthread"| ROCm_Libs
    AMDGPU_IDS -.->|"Device Metadata"| ROCm_Libs
```

Sources: [platforms/rocm/rocm.zig:35-64](), [platforms/rocm/libzml_rocm.BUILD.bazel:40-116](), [platforms/rocm/rocm.bzl:12-15]()

---

## Symbol Interception with zmlxrocm

ROCm libraries often have hardcoded paths or rely on standard system `dlopen` behavior that doesn't respect ZML's hermetic sandbox. ZML solves this using `zmlxrocm`, a Zig-based shared library that provides interception routines.

### Interception Mechanism

ZML uses `patchelf` during the build process to rename standard library calls in the ROCm binaries to `zmlxrocm` equivalents.

1.  **`dlopen` Interception**: Renamed to `zmlxrocm_dlopen`. This allows ZML to control how secondary ROCm libraries are discovered within the sandbox by prepending the shared object directory path [platforms/rocm/zmlxrocm.zig:5-24]().
2.  **`fopen64` Interception**: Renamed to `zmlxrocm_fopen64`. This redirects file access, specifically for `amdgpu.ids`, to sandboxed resources [platforms/rocm/zmlxrocm.zig:26-41]().
3.  **`pthread_attr_setstacksize` Interception**: Renamed to `zmlxrocm_pthread_attr_setstacksize`. This ensures a minimum stack size of 1 MiB for ROCm helper threads, avoiding glibc rejections on certain systems [platforms/rocm/zmlxrocm.zig:56-67]().

**Code Configuration in `rocm.bzl`:**
The `patchelf` utility is applied to various ROCm packages to inject these redirects via the `_rocm_dlopen_patchelf` helper [platforms/rocm/rocm.bzl:29-42]():
- `rocm-core`, `rocprofiler-register`: `dlopen` -> `zmlxrocm_dlopen` [platforms/rocm/rocm.bzl:94-96]()
- `hipblas`, `rocroller`: `dlopen` -> `zmlxrocm_dlopen` [platforms/rocm/rocm.bzl:100-106]()
- `libzml_rocm.so`: `dlopen` -> `zmlxrocm_dlopen` [platforms/rocm/libzml_rocm.BUILD.bazel:13-15]()

The interposer itself is defined in `platforms/rocm/zmlxrocm.zig` and compiled as `libzmlxrocm.so.0` [platforms/rocm/BUILD.bazel:9-22]().

Sources: [platforms/rocm/zmlxrocm.zig:5-67](), [platforms/rocm/rocm.bzl:29-106](), [platforms/rocm/libzml_rocm.BUILD.bazel:7-17]()

---

## Package Management and Sandbox Assembly

ZML uses a Bazel module extension to fetch ROCm dependencies as Debian archives (`.deb`) and extract them into a usable structure.

### Dependency Specification

Dependencies are defined using ROCm version `10.1` [platforms/rocm/rocm.bzl:12](). The mapping of packages is handled in `rocm.bzl` and locked in `packages.lock.json` [platforms/rocm/packages.lock.json:1-90]().

- **Ubuntu Packages**: `llvm-libunwind1`, `libatomic1`, and `libdrm-common` [platforms/rocm/rocm.bzl:23-27]().
- **ROCm Packages**: `amdsmi`, `rocm-core`, `blas`, `dnn`, `fft`, `llvm`, `profiler`, `rccl`, `runtime`, `solver`, and `sparse` [platforms/rocm/rocm.bzl:88-160]().

### Sandbox Construction

The `copy_to_directory` rule in `libzml_rocm.BUILD.bazel` assembles the final runtime environment [platforms/rocm/libzml_rocm.BUILD.bazel:40-116](). It performs prefix replacement to flatten the complex Debian directory structure.

| Source Prefix | Target Directory | Description |
| :--- | :--- | :--- |
| `amdhip` | `lib` | HIP Runtime |
| `lib/llvm/lib` | `lib` | LLVM Libraries |
| `lib/llvm/amdgcn` | `amdgcn` | ROCm Device Libs |
| `amdgpu.ids` | `share/libdrm/amdgpu.ids` | Merged Device IDs |
| `usr/lib/x86_64-linux-gnu` | `lib` | System Shared Libs |

### Device ID Merging
ROCm requires an `amdgpu.ids` file for device identification. ZML merges the IDs from `libdrm-common` and Mesa using a custom Zig tool `merge_amdgpu_ids.zig` via a `run_binary` rule [platforms/rocm/libzml_rocm.BUILD.bazel:24-38]().

Sources: [platforms/rocm/libzml_rocm.BUILD.bazel:24-116](), [platforms/rocm/rocm.bzl:12-27](), [platforms/rocm/merge_amdgpu_ids.zig:1-73]()

---

## GPU Architecture Selection (GFX)

ROCm libraries contain compiled kernels for different GPU architectures (e.g., `gfx90a`, `gfx942`). ZML manages these via `_family_runfile_labels` and `_glob_filegroup` helpers in `rocm.bzl` [platforms/rocm/rocm.bzl:44-62]().

The build system filters these runfiles based on the package family (blas, dnn, fft, rccl) to ensure only relevant bytecodes are included in the final distribution [platforms/rocm/rocm.bzl:64-86]().

```mermaid
graph LR
    subgraph "Build Configuration"
        ROCM_Enabled["//platforms:rocm.enabled"]
    end

    subgraph "Package Selection"
        Blas_Run["@amdrocm-blas//:runfiles"]
        Dnn_Run["@amdrocm-dnn//:runfiles"]
        LLVM_Run["@amdrocm-llvm//:rocm_device_libs_runfiles"]
    end

    ROCM_Enabled -->|True| Blas_Run
    ROCM_Enabled -->|True| Dnn_Run
    ROCM_Enabled -->|True| LLVM_Run
```

Sources: [platforms/rocm/rocm.bzl:44-86](), [platforms/rocm/libzml_rocm.BUILD.bazel:49-64](), [platforms/rocm/BUILD.bazel:45-49]()

---

## Runtime Initialization

The `platforms/rocm/rocm.zig` file manages the lifecycle of the ROCm backend.

### Initialization Steps

1.  **Availability Check**: `isEnabled()` checks for the `ZML_RUNTIME_ROCM` C define, which is set via the `:libpjrt_rocm` dependency in the build graph [platforms/rocm/rocm.zig:12-14](), [platforms/rocm/BUILD.bazel:30-35]().
2.  **Device Discovery**: The runtime attempts to find AMD hardware by checking for `/dev/kfd` and `/dev/dri` [platforms/rocm/rocm.zig:16-19]().
3.  **Runfiles Resolution**: It uses the Bazel runfiles library to find the `sandbox` directory [platforms/rocm/rocm.zig:51-57]().
4.  **Plugin Loading**: It constructs the path to `libpjrt_rocm.so` and loads it using `pjrt.Api.loadFrom(path)` [platforms/rocm/rocm.zig:59-63]().

Sources: [platforms/rocm/rocm.zig:12-64](), [platforms/rocm/BUILD.bazel:30-35]()

---

# Page: TPU and Neuron Runtimes

# TPU and Neuron Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/zml-smi/platforms/nvml/BUILD.bazel](bin/zml-smi/platforms/nvml/BUILD.bazel)
- [platforms/cuda/BUILD.bazel](platforms/cuda/BUILD.bazel)
- [platforms/cuda/compat_probe.zig](platforms/cuda/compat_probe.zig)
- [platforms/neuron/BUILD.bazel](platforms/neuron/BUILD.bazel)
- [platforms/neuron/neuron.bzl](platforms/neuron/neuron.bzl)
- [platforms/neuron/nki_kernel.zig](platforms/neuron/nki_kernel.zig)
- [platforms/neuron/requirements.lock.txt](platforms/neuron/requirements.lock.txt)
- [platforms/rocm/BUILD.bazel](platforms/rocm/BUILD.bazel)
- [platforms/tpu/BUILD.bazel](platforms/tpu/BUILD.bazel)
- [platforms/tpu/tpu.bzl](platforms/tpu/tpu.bzl)
- [tools/neuron/ingest.sh](tools/neuron/ingest.sh)
- [tools/neuron/profile.sh](tools/neuron/profile.sh)
- [tools/neuron/server.sh](tools/neuron/server.sh)
- [tools/neuron/summary.sh](tools/neuron/summary.sh)
- [zml/attention/nki/BUILD.bazel](zml/attention/nki/BUILD.bazel)

</details>



## Purpose and Scope

This page documents ZML’s support for Google Cloud TPUs and AWS Neuron (Trainium/Inferentia) runtimes. These specialized AI accelerators are integrated into ZML’s runtime system as PJRT plugins, enabling efficient execution of ML models. This includes details on runtime discovery, plugin loading, platform detection, custom kernel compilation (NKI kernels for Neuron), and TPU-specific ragged paged attention support. 

---

## Runtime Plugin Architecture

ZML treats TPU and Neuron as dynamic PJRT backend plugins loaded at runtime. Each runtime maintains a sandbox environment bundling necessary shared libraries, compiler binaries, and resources. The runtime enables ZML to interface uniformly with TPU and Neuron devices through a PJRT `Api` interface.

The diagram below illustrates the plugin loading process, bridging concepts like system platform checks to the Zig loader functions and shared libraries:

```mermaid
graph TD
    subgraph "ZML Platform Discovery"
        Platform["zml.Platform.loadRuntime()"] --> NLoad["platforms/neuron/neuron.zig::load()"]
        Platform --> TLoad["platforms/tpu/tpu.zig::load()"]
    end

    subgraph "Neuron Runtime Plugin Loading"
        NLoad --> EC2Check["platforms/neuron/neuron.zig::isRunningOnEC2()"]
        EC2Check --> DevCheck["/dev/neuron0 check"]
        DevCheck --> RLoc["bazel.runfiles.rlocation()"]
        RLoc --> Dlopen["pjrt.Api.loadFrom(path)"]
        Dlopen --> LibNeuron["libpjrt_neuron.so (PJRT Neuron Plugin)"]
    end

    subgraph "TPU Runtime Plugin Loading"
        TLoad --> GCPCheck["platforms/tpu/tpu.zig::isOnGCP()"]
        GCPCheck --> RLocTPU["bazel.runfiles.rlocation()"]
        RLocTPU --> DlopenTPU["pjrt.Api.loadFrom(path)"]
        DlopenTPU --> LibTPU["libpjrt_tpu.so (PJRT TPU Plugin)"]
    end

    LibNeuron --> PJRTApi["PJRT_Api interface"]
    LibTPU --> PJRTApi
```

**Sources:** [platforms/neuron/neuron.zig:101-149](), [platforms/tpu/tpu.zig:20-60]()

---

## Google TPU Runtime

### Overview

The Google TPU runtime enables ZML to utilize TPU accelerators via a well-packaged PJRT plugin based on Google's `libtpu`. The plugin is distributed as a Python wheel, which the Bazel build extracts and repackages. At runtime, the plugin is loaded dynamically, and ZML performs environment checks to avoid hanging calls on non-GCP platforms.

### Build and Packaging

- `tpu_packages` is a Bazel module extension that fetches the TPU Python wheel containing `libtpu-*.whl` from Google Storage [platforms/tpu/tpu.bzl:3-20]().
- The wheel artifact is unpacked, and the relevant shared library `libpjrt_tpu.so` is made available in an isolated sandboxed directory.
- The `platforms/tpu/BUILD.bazel` file declares the `libzml_tpu` and `tpu` Zig library targets that depend on this.

### Platform Validation

Due to the TPU runtime querying the GCP metadata server (which can block indefinitely on non-GCP machines), a strict platform check is performed before loading:

- `isOnGCP()` reads `/sys/devices/virtual/dmi/id/product_name` and returns true if it equals `"Google Compute Engine"` [platforms/tpu/tpu.zig:20-33]().
- This prevents loading the plugin on unsupported hardware, avoiding hangs.

### Ragged Paged Attention

ZML includes a TPU-specific "ragged paged" attention implementation for efficient memory usage and kernel dispatch:

- Implemented as a Zig library `ragged_paged` in `platforms/tpu/ragged_paged.zig`.
- Depends on the `mosaic_tpu_builder` kernel builder and MLIR bindings [platforms/tpu/BUILD.bazel:29-39]().

---

## AWS Neuron Runtime (Trainium/Inferentia)

### Overview

ZML supports AWS Neuron devices (`inf1`, `inf2`, `trn1`, `trn2`) with a robust runtime integration that includes:

- Neuron runtime library management (NRT and NCFW).
- A proxy PJRT plugin that loads the Neuron PJRT implementation and exposes a uniform API.
- Integration with the Neuron compiler toolchain, exposing hermetic compiler binaries (`neuronx-cc`, `nki-cc`) sandboxed for secure compilation of NKI kernels.
- Python language shims and support libraries to run Neuron's compiler infrastructure within Bazel.

### Hardware Detection and Instance Enumeration

- `Family` (enum) defines Neuron hardware families like `inf2`, `trn1`, `trn2` [platforms/neuron/neuron.zig:21-49]().
- `Instance` struct represents local hardware instance, querying via `nrt_get_instance_info()` [platforms/neuron/neuron.zig:64-80]().
- `instance()` is the accessor function returning the current Neuron instance or error [platforms/neuron/neuron.zig:82-95]().

### Plugin Structure and Sandbox

The Neuron integration is composed of multiple components:

```mermaid
graph TB
    subgraph "Neuron PJRT Plugin Components"
        LibPJRTNeuron["libpjrt_neuron.so"] --> ZigLib["platforms/neuron/neuron.zig"]
        ZigLib --> ZmlxNeuron["libzmlxneuron.so (runtime wrapper)"]
        ZigLib --> NrtLib["libneuron_nrt.so"]
        NrtLib --> NcfwLib["libneuron_ncfw.so"]

        Compiler["neuronx-cc (Python Binary)"] --> Shim["neuronx_cc_shim.py"]
        Compiler --> LibPython["libpython.so via libpython zig_library"]
        
        NKICompiler["nki-cc (NKI Compiler)"] --> NKIKernelCompiler["nki_kernel_compiler.py"]
        NKICompiler --> LibPython
    end
```

- `libpjrt_neuron.so` is a proxy PJRT plugin implemented in Zig (`platforms/neuron/libzml_neuron.zig`) that initializes the environment and loads Neuron runtime libraries [platforms/neuron/BUILD.bazel:12-34]().
- The runtime libraries `libneuron_nrt.so` and `libneuron_ncfw.so` come from AWS Neuron Debian packages managed and patch-elfed to avoid symbol conflicts [platforms/neuron/BUILD.bazel:85-110]().
- The Neuron compiler (`neuronx-cc`) and NKI compiler (`nki-cc`) are Python binaries wrapped by Zig launchers, dependent on a Python embedding library (`libpython`) to perform compilation tasks in the sandbox [platforms/neuron/BUILD.bazel:36-47, 63-72, 106-122]().
- The NKI kernel compilation code (`nki_kernel.zig`) provides facilities to compile custom kernels via subprocess calls to `nki-cc`, managing JSON-based requests and results [platforms/neuron/nki_kernel.zig:11-160]().

### Platform Validation for Neuron

To validate that the runtime is running on a proper Neuron instance, the loader checks:

- The system vendor is `"Amazon EC2"` by reading `/sys/devices/virtual/dmi/id/sys_vendor` [platforms/neuron/neuron.zig:106-119]() to confirm execution on an EC2 Neuron instance.
- The device file `/dev/neuron0` exists to confirm hardware visibility [platforms/neuron/neuron.zig:101-104]().
- These checks guard against loading the Neuron runtime on incompatible platforms.

---

## Integration and Build Configuration

### Bazel Build Integration

- `platforms/neuron/BUILD.bazel` defines Zig shared libraries, Python binaries, and C imports that collectively compose the Neuron runtime sandbox [platforms/neuron/BUILD.bazel:12-184]().
- `platforms/tpu/BUILD.bazel` includes the TPU Zig libraries and links to the external `libzml_tpu` dependency resolved from the Python wheel [platforms/tpu/BUILD.bazel:1-39]().

### Runtime Enablement

- The Neuron runtime defines an `isEnabled()` function that returns `true` if the `ZML_RUNTIME_NEURON` C define is present [platforms/neuron/neuron.zig:97-99]().
- The TPU runtime has a similar `isEnabled()` returning true if `ZML_RUNTIME_TPU` define is present [platforms/tpu/tpu.zig:12-14]().

These flags enable runtime conditional inclusion and plugin loading by the `zml.Platform` abstraction.

---

## References Summary Diagram: Runtime System to Code Entities

```mermaid
graph LR
    subgraph RuntimeSystem["ZML Runtime System"]
        Platform["zml.Platform"]
        PJRTApi["pjrt.Api"]
    end

    subgraph TPUBackend["Google TPU Runtime"]
        TpuLib["libpjrt_tpu.so"]
        TpuLoad["platforms/tpu/tpu.zig::load()"]
        RaggedPaged["platforms/tpu/ragged_paged.zig"]
    end

    subgraph NeuronBackend["AWS Neuron Runtime"]
        NeuronLib["libpjrt_neuron.so"]
        NeuronLoad["platforms/neuron/neuron.zig::load()"]
        NkiKernel["platforms/neuron/nki_kernel.zig"]
        NeuronXCC["neuronx-cc (Python)"]
        NkiCC["nki-cc (Python)"]
        LibPython["libpython (embedding)"]
    end

    Platform -->|loads| TpuLoad --> TpuLib --> PJRTApi
    Platform -->|loads| NeuronLoad --> NeuronLib --> PJRTApi
    NeuronLoad --> NkiKernel
    NkiKernel -.-> NkiCC
    NkiCC -.-> LibPython
    NeuronXCC -.-> LibPython
```

---

## Summary

- ZML supports TPU and Neuron runtimes as PJRT plugins loaded dynamically.
- TPU runtime depends on GCP environment checks and packages Google’s `libtpu` PJRT plugin baked from wheels.
- Neuron runtime integrates AWS Neuron hardware info, runtime libraries, and a sandboxed compiler toolchain including NKI kernel compilation.
- Both runtimes include infrastructure for runtime detection, environment verification, and Bazel build system packaging.
- TPU-specific ragged paged attention kernels enable efficient memory access patterns on TPU hardware.
- The Neuron backend includes complex tooling like Python-based compilers (`neuronx-cc`, `nki-cc`), and tightly manages runtime dependencies inside Bazel sandboxes.

---

**Sources:**
- [platforms/neuron/neuron.zig:81-149]()
- [platforms/neuron/nki_kernel.zig:10-160]()
- [platforms/neuron/BUILD.bazel:12-184]()
- [platforms/tpu/tpu.zig:12-60]()
- [platforms/tpu/BUILD.bazel:1-39]()
- [platforms/tpu/tpu.bzl:3-20]()

---

# Page: Metal and OneAPI Runtimes

# 3.3.5 Metal and OneAPI Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/http_aea_archive.bzl](bazel/http_aea_archive.bzl)
- [platforms/metal/BUILD.bazel](platforms/metal/BUILD.bazel)
- [platforms/metal/metal_toolchain.BUILD.bazel](platforms/metal/metal_toolchain.BUILD.bazel)
- [platforms/oneapi/BUILD.bazel](platforms/oneapi/BUILD.bazel)
- [platforms/oneapi/libzml_oneapi.BUILD.bazel](platforms/oneapi/libzml_oneapi.BUILD.bazel)
- [platforms/oneapi/oneapi.bzl](platforms/oneapi/oneapi.bzl)
- [platforms/oneapi/oneapi.zig](platforms/oneapi/oneapi.zig)
- [platforms/oneapi/packages.lock.json](platforms/oneapi/packages.lock.json)
- [platforms/oneapi/packages.yaml](platforms/oneapi/packages.yaml)
- [platforms/oneapi/zmlxoneapi.zig](platforms/oneapi/zmlxoneapi.zig)
- [third_party/rules_distroless/accept-nospace-version-constraints.patch](third_party/rules_distroless/accept-nospace-version-constraints.patch)

</details>



This section documents the two hardware acceleration backends supported by ZML for Apple Metal and Intel OneAPI (Level-Zero) platforms. It covers the architecture, packaging, major components, runtime environment setup, and key code entities that implement these backends. Both aim to provide efficient ML model execution leveraging vendor-specific runtimes and device capabilities within ZML's extensible runtime system.

---

## Apple Metal Backend

The Metal runtime backend enables ZML to run on Apple platforms (macOS, iOS) using Apple's Metal API. This implementation involves specialized toolchains, dynamic libraries, and custom kernels for attention and mixture-of-experts (MoE) operators tailored for Metal devices.

### Key Features and Components

- **AEA toolchain archives**: Apple Encrypted Archive (AEA) format archives contain the Metal compiler toolchain assets. ZML integrates these pre-packaged archives into its build system, extracting and embedding the Metal toolchain for compiling and linking Metal shaders.
- **`libzml_metal` library**: A core dynamic library exposing Metal device management, buffer interaction, and custom kernel dispatch. This library is linked into the ZML binary on Metal-enabled builds.
- **Metal attention and MoE kernels**: Highly optimized Metal shader kernels are implemented to accelerate common ML primitives such as attention mechanisms and mixture of experts.

### Packaging and Build

In Bazel build files (`platforms/metal/BUILD.bazel`), the Metal runtime includes:

- A `copy_to_directory` rule that packages and exposes the Apple Metal toolchain binaries and libraries (e.g., the Metal compiler and runtime components) from the external `@metal_toolchain` dependency.
- A `cc_library` providing the `libzml_metal` interface, which depends on the packaged toolchain.
- A `zig_library` named `metal` that imports the Zig implementation (`metal.zig`), depending on core ZML components and the `libzml_metal` library.
- The toolchain and libraries are conditionally included based on the platform, activated on Apple macOS targets.

This arrangement bundles the compiler binaries and runtime libraries necessary for JIT-compiling and running Metal GPU kernels inside ZML.

### Build Snippet (key points):

```bazel
copy_to_directory(
    name = "metal_toolchain",
    srcs = [
        "@metal_toolchain//:metal_compile_runtime",
        "@metal_toolchain//:metal_compile_tools",
    ],
    out = "metal_toolchain",
    include_external_repositories = ["**"],
    replace_prefixes = {
        "Metal.xctoolchain/usr/metal/32023": ".",
    },
    target_compatible_with = ["@platforms//os:macos"],
)

cc_library(
    name = "libzml_metal",
    hdrs = ["metal.h"],
    data = [":metal_toolchain"],
    tags = ["manual"],
    deps = ["@libzml_metal"],
)

zig_library(
    name = "metal",
    import_name = "platforms/metal",
    main = "metal.zig",
    tags = ["manual"],
    visibility = ["//visibility:public"],
    deps = [
        "//pjrt",
        "//platforms:options",
        ":libzml_metal",
        "//bazel",
        "//stdx",
        "@rules_zig//zig/runfiles",
    ],
)
```

Sources: `platforms/metal/BUILD.bazel` [lines 1-46]()

---

## Intel OneAPI / Level-Zero Backend

ZML supports acceleration on Intel GPUs using Intel's OneAPI stack, especially leveraging the Level-Zero driver model. The OneAPI runtime encapsulates environment setup, dynamic library loading shims, and packaging of the requisite Intel OneAPI runtime ecosystem.

### Packaging and Runtime Setup

- The OneAPI runtime and dependencies are packaged as a sandboxed Bazel package (`platforms/oneapi/libzml_oneapi.BUILD.bazel`), which bundles shared libraries from the Intel OneAPI suite such as DNNL, TBB, MKL, CCL, SYCL runtimes, Level-Zero, and supporting libraries.
- Patchelf steps adjust sonames and rpaths to enable relocatable loading within the sandbox.
- Additional transitive dependencies like system libraries (libnl, libnuma) and Intel-specific drivers (libigc, libigdgmm) are included for Linux AMD64 compatibility.
- The sandbox is assembled to provide the runtime components necessary to run SYCL/DPC++ compiled ZML code and Level-Zero GPU management.

### OneAPI Loader Shim (`zmlxoneapi`)

- To avoid dynamic loader conflicts with system-installed libraries, a Zig-written loader wrapper `zmlxoneapi.zig` provides the `zmlxoneapi_dlopen` function.
- This shim intercepts dynamic library load calls, rewriting library paths to point into ZML's runtime sandbox directory, ensuring correct linkage of libraries like `libze_loader.so.1`, `libsycl.so.9`, and `libmkl_core.so.3`.
- It reduces runtime dependency issues and facilitates shipping a consistent, tested OneAPI runtime bundle with ZML.

### OneAPI Runtime Initializer (`oneapi.zig`)

- The `oneapi.zig` file contains functions that detect the presence of OneAPI capable devices on the host by checking the render nodes in `/dev/dri`.
- It also configures environment variables critical for OneAPI's runtime behavior such as `CCL_LOG_LEVEL`, `CCL_ATL_TRANSPORT`, and Level-Zero driver paths.
- The runtime loader performs runfiles resolution to locate the OneAPI sandbox directory, sets up driver symbolic links, and loads the OneAPI PJRT plugin shared library.

### Build Snippet (key points):

```bazel
zig_shared_library(
    name = "zmlxoneapi",
    main = "zmlxoneapi.zig",
    shared_lib_name = "libzmlxoneapi.so.0",
    target_compatible_with = ["@platforms//os:linux"],
    visibility = ["@libzml_oneapi//:__subpackages__"],
    zigopts = ["-fno-stack-check"],
    deps = ["//stdx"],
)

cc_library(
    name = "libzml_oneapi",
    hdrs = ["oneapi.h"],
    tags = ["manual"],
    deps = ["@libzml_oneapi"],
)

zig_library(
    name = "oneapi",
    import_name = "platforms/oneapi",
    main = "oneapi.zig",
    tags = ["manual"],
    visibility = ["//visibility:public"],
    deps = [
        "//bazel",
        "//pjrt",
        "//platforms:options",
        "//stdx",
        "@rules_zig//zig/runfiles",
        ":libzml_oneapi",
    ],
)
```

### Key environment variables set in `setupOneAPIEnv`:

| Variable                      | Value                         | Effect                                                                        |
|-------------------------------|-------------------------------|-------------------------------------------------------------------------------|
| `CCL_LOG_LEVEL`                | Default `error` or inherited | Control Collective Communication Library (CCL) logging level                 |
| `CCL_ATL_TRANSPORT`            | `"ofi"`                      | Network transport used by CCL                                                  |
| `FI_PROVIDER`                  | `"shm"`                      | Fabric interface provider                                                     |
| `XLA_ONECCL_COLLECTIVE_PERMUTE_BYPASS_SYCL_P2P` | `"1"`                  | Workaround for known SYCL peer-to-peer memcpy issue                           |
| `ONEAPI_DEVICE_SELECTOR`       | `"level_zero:*"`              | Use Level-Zero selector for devices                                           |
| `ZE_ENABLE_ALT_DRIVERS`        | Path to `libze_intel_gpu.so.1` | Enable alternate Level-Zero driver                                           |

### Dynamic Loading Shim Behavior

The loader shim `zmlxoneapi_dlopen` rewrites requested library names to sandbox paths ensuring that when the runtime or plugins call `dlopen` for `libsycl.so` or Level-Zero libraries, it loads the sandboxed version instead of the system-installed one.

Example replacement mapping:

| Requested Library         | Mapped Sandbox Path                    |
|--------------------------|---------------------------------------|
| `libOpenCL.so`           | `${sandbox_dir}/lib/libOpenCL.so.1`   |
| `libze_loader.so`        | `${sandbox_dir}/lib/libze_loader.so.1`|
| `libsycl.so`             | `${sandbox_dir}/lib/libsycl.so.9`     |
| `libmkl_core.so`         | `${sandbox_dir}/lib/libmkl_core.so.3` |

Sources:  
- `platforms/oneapi/oneapi.bzl` [lines 1-201]()  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` [lines 1-155]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  

---

## Data Flow and Runtime Interactions

### Apple Metal Backend Flow

```mermaid
flowchart LR
    A[ZML Application] -->|Link| B[libzml_metal.so]
    B -->|Uses| C[Metal Toolchain (AEA archives)]
    B --> D[Metal API Runtime]
    D -->|Dispatch| E[Metal Attention/MoE Kernels]
    E --> F[GPU Execution]

    subgraph Apple Metal Toolchain Packaging
        C
    end

    subgraph Metal Kernel Invocation
        D --> E
    end
```

- ZML loads `libzml_metal` which embeds the Apple Metal toolchain extracted from encrypted archives (AEA format).
- The Metal runtime uses Metal API to manage GPU resources and dispatch highly optimized attention and MoE kernels.
- These kernels are implemented in Metal shading language and JIT-compiled using the embedded Metal toolchain.
- The GPU executes the kernels, returning results to ZML buffers.

Sources: `platforms/metal/BUILD.bazel` [lines 1-46]()

### Intel OneAPI Backend Flow

```mermaid
flowchart LR
    A[ZML Application] -->|Load| B[OneAPI PJRT Plugin: libzml_oneapi.so]
    B -->|Uses| C[OneAPI Runtime Sandbox]
    C --> D[Intel Level-Zero & SYCL Libraries]
    D --> E[Intel GPU Device]
    B --> F[zmlxoneapi_dlopen shim]
    F --> C

    subgraph OneAPI Packaging Sandbox
        C -->|Contains| D
    end

    subgraph Dynamic Loader Shim
        F
    end
```

- The ZML runtime attempts to load the OneAPI PJRT plugin via `libzml_oneapi.so`.
- This library depends on many Intel OneAPI runtime libraries packaged inside a sandbox directory to ensure consistent environment and versioning.
- The `zmlxoneapi_dlopen` shim intercepts dynamic linker calls, adjusting library paths to mapped sandbox paths for correct library resolution.
- Level-Zero and SYCL runtimes manage the Intel GPU device and kernel dispatch.
- The PJRT API exposed by this plugin integrates with ZML runtime scheduling and execution.

Sources:  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` [lines 1-155]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  

---

## Code Entities Bridging Concepts and Implementation

### Mapping System Components to Code Symbols

```mermaid
graph TD
    ZML_App["ZML Application"]
    Metal_Lib["libzml_metal (cc_library)"]
    Metal_Zig["platforms/metal:metal (zig_library)"]
    Metal_Toolchain["Apple Metal AEA Archives"]
    Metal_Kernels["Metal Attention/MoE Kernels"]

    OneAPI_PJRT["libzml_oneapi.so"]
    Zmlx_OneAPI_Shim["zmlxoneapi_dlopen (zmlxoneapi.zig)"]
    OneAPI_Libs["Intel OneAPI Sandbox (libdnnl.so, libze_loader.so, etc)"]
    OneAPI_Env["oneapi.zig: setupOneAPIEnv, load()"]

    ZML_App --> Metal_Lib
    Metal_Lib --> Metal_Toolchain
    Metal_Lib --> Metal_Kernels
    Metal_Zig --> Metal_Lib

    ZML_App --> OneAPI_PJRT
    OneAPI_PJRT --> OneAPI_Libs
    OneAPI_PJRT --> Zmlx_OneAPI_Shim
    OneAPI_Env --> OneAPI_PJRT
```

- `libzml_metal` is the core Metal backend C library, wrapped by the Zig library `platforms/metal:metal`.
- `metal_toolchain` archives provide the compiler toolchain packaged for macOS.
- Metal-specific attention and MoE kernels operate within this backend.
- The OneAPI backend provides `libzml_oneapi.so` created via Bazel cc and Zig libraries.
- The dynamic loader shim function `zmlxoneapi_dlopen` redirects `dlopen` calls to sandboxed runtime libs.
- Environment setup and device detection are handled in `platforms/oneapi/oneapi.zig`.

Sources:  
- `platforms/metal/BUILD.bazel` [lines 1-46]()  
- `platforms/oneapi/BUILD.bazel` [lines 1-40]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  

---

## Summary

| Aspect                         | Apple Metal Backend                           | Intel OneAPI Backend                        |
|-------------------------------|----------------------------------------------|---------------------------------------------|
| Platform                      | macOS (Apple Silicon and Intel Macs)         | Linux (Intel GPUs via Level-Zero / SYCL)   |
| Packaging                    | Pre-compiled Apple Encrypted Archive (AEA) toolchain archives for Metal tooling | Sandboxed Intel OneAPI runtime libraries and dependencies, packed with Bazel |
| Core Library                 | `libzml_metal` exposing Metal API bindings  | `libzml_oneapi` with PJRT OneAPI loader    |
| Kernel Support               | Metal shaders for attention and MoE primitives | OneAPI runtime uses compiled SYCL/DPC++ kernels, leveraging Level-Zero |
| Runtime Shim                 | Not required                                 | `zmlxoneapi_dlopen` intercepts `dlopen` for sandboxed libs |
| Environment Setup            | Bundled toolchain, runtime binary embedding  | Environment variables configured in `setupOneAPIEnv()` |
| Device detection             | Conditional build for macOS only              | Linux device detection under `/dev/dri`    |
| Language & Build             | Bazel rules, Zig integration                   | Bazel, Zig, plus patchelf tooling for rpaths|

---

This detailed treatment should help developers understand how ZML implements Metal and OneAPI acceleration, the packaging of vendor runtimes, and the runtime mechanics enabling efficient ML workloads on these platforms.

Sources:  
- `platforms/metal/BUILD.bazel` [lines 1-46]()  
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` [lines 1-155]()  
- `platforms/oneapi/oneapi.bzl` [lines 1-201]()  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  
- `bazel/http_aea_archive.bzl` [lines 1-165]()

---

# Page: Asynchronous Execution

# Asynchronous Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [stdx/Io.zig](stdx/Io.zig)
- [third_party/non_module_deps.bzl](third_party/non_module_deps.bzl)
- [third_party/zio/BUILD.bazel](third_party/zio/BUILD.bazel)
- [third_party/zio/progress-parent-file.patch](third_party/zio/progress-parent-file.patch)
- [third_party/zio/repo.bzl](third_party/zio/repo.bzl)
- [third_party/zio/runtime-page-size.patch](third_party/zio/runtime-page-size.patch)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page details the asynchronous execution facilities in ZML. It covers how async compilation patterns work, parallel weight loading strategies, event-based synchronization for buffer and execution tasks, and integration with the `zio` async runtime to enable non-blocking operations that overlap computation, I/O, and device interactions effectively.

## Overview

ZML's asynchronous model improves throughput and responsiveness by decoupling CPU-bound and I/O-bound tasks and making device interactions non-blocking. The key mechanisms are:

- **Async compilation patterns:** The MLIR-to-PJRT compilation pipeline in ZML supports asynchronous workflows by serializing the MLIR IR and invoking PJRT compile calls without blocking the main thread.
- **Parallel weight loading:** Weight files (e.g., SafeTensors) are streamed and parsed independently in parallel with compilation using `stdx.Io` concurrency primitives.
- **Event synchronization:** PJRT events provide fine-grained completion tracking of buffer transfers and kernel executions, and ZML exposes these via async-aware APIs.
- **zio async runtime integration:** ZML leverages the `zio` coroutine runtime (built on `std.Io`) to await hardware events without thread blocking, improving resource utilization.

Together, these allow efficient pipelining of compilation, I/O, transfer, and execution steps across multiple devices.

Sources: [zml/io.zig:26-178](), [zml/buffer.zig:30-60, 68-188](), [zml/pjrtx.zig:12-46](), [stdx/Io.zig:25-81]()

---

## Async Compilation Patterns

Compilation in ZML involves translating high-level IR (Zig->MLIR) into StableHLO and generating PJRT artifacts. This process can be lengthy and is performed asynchronously to avoid blocking runtime tasks.

### Implementation Details

- The function `pjrtx.Client.compile` serializes the MLIR `Module` into a byte buffer, then calls the underlying PJRT API to compile it.
- This call returns a `pjrt.LoadedExecutable` handle wrapped in a future-like object.
- The compilation task is scheduled on an async runtime (zio-based), allowing the host thread to progress with other work (e.g., IO).

Example snippet:
```zig
pub fn compile(client: *const pjrt.Client, api: *const pjrt.Api, allocator: std.mem.Allocator, io: std.Io, module: *const mlir.Module, compile_options_pb: []const u8) !*pjrt.LoadedExecutable {
    // Serialize MLIR stablehlo module
    var serialized = try mlir.serializeStableHLO(allocator, module);
    defer serialized.deinit();

    // Submit bytecode to PJRT compiler asynchronously
    return try client.compile(api, io, .{
        .bytecode = serialized.buffer,
        .bytecode_format = .mlir,
        .compile_options_pb = compile_options_pb,
    });
}
```

The asynchronous operation integrates with `std.Io`, permitting `await` patterns on the compilation future.

### Data Flow Diagram

```mermaid
flowchart TB
    MLIR_Module["*mlir.Module"] --> SerializeMLIR["mlir.serializeStableHLO"]
    SerializeMLIR --> BytecodeBuffer["StableHLO Bytecode Buffer"]
    BytecodeBuffer --> PJRTCompileCall["pjrtx.Client.compile (Async)"]
    PJRTCompileCall --> LoadedExecutable["*pjrt.LoadedExecutable"]
    LoadedExecutable --> ReturnCaller["Caller awaits compilation completion"]
```

Sources: [zml/pjrtx.zig:10-46](), [mlirx.zig:all (implicit)]()

---

## Parallel Weight Loading

Loading model weights typically involves large I/O and memory transfer operations that can be overlapped with compilation.

### Strategy

- ZML's `io.TensorStore` manages storage and retrieval of tensor metadata from weight files.
- Weight data is asynchronously read and parsed using `stdx.Io` concurrency utilities, such as `LimitedGroup` to control the number of parallel I/O operations.
- The system performs DMA chunked transfers in parallel to fill accelerator memory buffers without blocking the CPU.
- During weight loading, the compilation task runs concurrently, minimizing startup latency.

### Code Entities

- `TensorStore` abstracts tensor metadata (SafeTensors format).
- Loading uses `stdx.Io.LimitedGroup` to issue parallel DMA transfers.
- The example in `examples/mnist/mnist.zig` shows compilation and loading running interleaved.

### Parallel Workflow Diagram

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Comp as Compile Task (Async)
    participant VFS as Virtual File System (Async Reads)
    participant Loader as TensorStore Loader

    Main->>Comp: Start compilation (async)
    Main->>Loader: Initiate weight loading (async)
    Comp->>Comp: Serialize MLIR, call PJRT compile
    Loader->>VFS: Read chunked weight data asynchronously
    VFS->>Loader: Return data to DMA buffers
    Loader->>Main: Signal weight loading completion
    Comp->>Main: Signal compilation completion
    Main->>Main: Combine results to create executable
```

Sources: [zml/io.zig:26-178](), [stdx/Io.zig:25-81](), [examples/mnist/mnist.zig:45-56, 109-117]()

---

## Event-Based Synchronization

### PJRT Event Model

Events represent asynchronous operation completions like buffer transfers or kernel runs.

| State Transitions                  | Description                                          |
|----------------------------------|------------------------------------------------------|
| Created -> Pending               | Operation scheduled                                  |
| Pending -> Ready                | Operation finished                                   |
| Ready -> Consumed              | Event waited on and finalized                        |

### Event Operations

| Method                  | Blocking   | Purpose                                       |
|-------------------------|------------|-----------------------------------------------|
| `Event.isReady()`       | Non-blocking | Poll the state of the event                  |
| `Event.await(std.Io)`   | Async wait | Suspend fiber until completion               |
| `Event.awaitBlocking()` | Blocking    | Block current thread until completion        |
| `Event.onReady()`       | Callback    | Attach a callback notified on event completion |

`await()` uses the `std.Io` async runtime to efficiently suspend without busy waiting.

### Lifecycle Diagram

```mermaid
graph TB
    subgraph "Event Lifecycle"
        CREATED["Created (pjrt.Buffer/pjrt.Execution)"] --> PENDING["Pending"]
        PENDING --> READY["Ready"]
        READY --> CONSUMED["Consumed"]
    end
    READY -->|isReady()/poll| READY
    READY -->|await(io)| CONSUMED
    READY -->|onReady(callback)| READY
```

Sources: [pjrt/pjrt.zig:178-181](), [zml/buffer.zig:182-188]()

---

## Non-Blocking Buffer Transfers

### Buffer Creation with Async Transfer

- `zml.Buffer.from` functions take options including `wait: bool`.
- If `wait = false`, the call returns immediately after scheduling DMA transfer.
- The buffer contains shards corresponding to device partitions, each with its own PJRT buffer and event.
- To ensure transfer completion, `Buffer.await(io)` suspends until all shards’ events signal done.

Code snippet from `Buffer.await()`:
```zig
pub fn await(self: Buffer, io: std.Io) !void {
    for (self._shards.constSlice()) |buffer| {
        const ev = buffer.readyEvent(self._platform.pjrt_api);
        defer ev.deinit(self._platform.pjrt_api);
        try ev.await(self._platform.pjrt_api, io);
    }
}
```

### Buffer Transfer Flow

```mermaid
flowchart LR
    HostSlice["Host Memory Data (zml.Slice)"] --> BufferFromHost["zml.Buffer.from (async scheduling)"]
    BufferFromHost --> PJRT_Buffer["pjrt.Buffer (per shard)"]
    PJRT_Buffer --> PJRT_Event["pjrt.Event (transfer completion)"]
    PJRT_Event --> Buffer_Await["Buffer.await(io) suspends fiber until ready"]
```

Sources: [zml/buffer.zig:68-154, 182-188]()

---

## Multi-Device Execution and Event Coordination

ZML supports execution over multiple devices (like GPUs/TPUs) via sharded buffers and events.

- The `Exe` struct manages the loaded executable, input/output shapes, shardings, and the collection of device buffers.
- Input arguments and output results are organized as arrays of buffers per device, aligned to the shardings.
- Execution calls (`pjrt.LoadedExecutable.execute`) trigger kernel execution on all devices asynchronously.
- Each call returns an event which can be awaited or scheduled callbacks on, enabling synchronization of the distributed execution.

### Entities Interaction Diagram

```mermaid
graph TB
    subgraph "zml.exe.Exe"
        ExeInstance["Exe Instance"]
        InShardings["input_shardings"]
        OutShardings["output_shardings"]
    end
    
    subgraph "Buffers"
        BufferShards["zml.Buffer._shards (pjrt.Buffer[])"]
    end
    
    subgraph "Execution"
        PJRTExec["pjrt.LoadedExecutable.execute()"]
        PJRTEvent["pjrt.Event (execution event)"]
    end

    ExeInstance --> InShardings
    BufferShards --> PJRTExec
    PJRTExec --> PJRTEvent
    PJRTEvent --> ExeInstance
```

Execution events synchronize shards and notify when execution results are ready.

Sources: [zml/exe.zig:16-90](), [zml/buffer.zig:30-46](), [zml/pjrtx.zig:17-46]()

---

## zio Async Runtime Integration

### Purpose and Benefits

ZML uses the `zio` coroutine runtime as its async foundation for:

- Non-blocking event waits (`await` on PJRT events)
- Concurrent I/O and DMA scheduling (e.g., parallel tensor IO)
- Avoiding thread-blocking during compilation, execution, and transfers

This runtime is based on `std.Io` primitives and enables high concurrency without excessive threads.

### Integration Details

- PJRT events support an async `await` signature that works with `std.Io`.
- Buffer transfers and execution return events that are awaited on using `zio`.
- The `stdx.Io.Group` and `LimitedGroup` are used to control parallel I/O concurrency, guaranteeing maximum parallelism without overload.

### Async Flow Example

```mermaid
sequenceDiagram
    participant Fiber1 as Compilation Fiber
    participant Fiber2 as Weight Loading Fiber
    participant PJRT as PJRT Backend
    
    Fiber1->>PJRT: Start compilation async
    Fiber2->>PJRT: Schedule weight IO and DMA
    PJRT-->>Fiber1: Compilation event ready (awaited with zio)
    PJRT-->>Fiber2: Buffer transfer event ready
    Fiber1->>Fiber2: Synchronized on event completion
    Fiber1->>Fiber2: Start execution after compilation & load
```

Sources: [stdx/Io.zig:25-81](), [zml/pjrtx.zig:12-47]()

---

# Summary

The asynchronous execution system in ZML:

- Employs async MLIR compilation pipelines via PJRT compile calls.
- Loads weights in parallel using fine-grained, asynchronous I/O operations.
- Synchronizes GPU/TPU buffer transfers and execution with PJRT event objects.
- Integrates tightly with the `zio` async runtime and `stdx.Io` concurrency primitives to provide fiber-based, non-blocking awaits.
- Coordinates multi-device execution efficiently with shard-aware buffers and events.

This design enables overlapped computation, transfer, and I/O, speeding up model startup and runtime performance in multi-accelerator environments.

---

# Glossary of Key Async Types

| System Name             | Code Entity                   | Description                                      |
|------------------------|------------------------------|-------------------------------------------------|
| Async Compiler Client   | `pjrtx.Client.compile`       | Submits MLIR bytecode asynchronously for compilation. |
| Buffer Transfer Options | `zml.Buffer.FromOptions`     | Controls whether buffer transfers wait or are async.  |
| Execution Representation| `zml.exe.Exe`                | Execution context managing multi-device kernel calls. |
| Async I/O Group         | `stdx.Io.LimitedGroup`       | Utility to manage limited concurrency of I/O operations. |
| Event                   | `pjrt.Event`                 | Tracks asynchronous completion of device operations.  |

---

# References and Sources

- Buffer & Event sync details: [zml/buffer.zig:30-60,68-188](), [pjrt/pjrt.zig:178-181]()
- Compilation async: [zml/pjrtx.zig:10-46]()
- TensorStore & weight loading: [zml/io.zig:26-178](), [stdx/Io.zig:25-81]()
- Example usage integrating async: [examples/mnist/mnist.zig:45-56,109-117]()
- Execution & shard management: [zml/exe.zig:16-90]()

This document serves as the primary technical explanation of asynchronous execution mechanisms in ZML 3.4.

---

# Page: Sharding and Distributed Execution

# 3.5 Sharding and Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [zml/Compiler.zig](zml/Compiler.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page documents the sharding and distributed execution capabilities of the ZML codebase. It focuses on the `zml.Sharding` namespace, the concepts of *PhysicalMesh* and *LogicalMesh* topologies, the `PartitionSpec` abstraction, and how ZML distinguishes and implements GSPMD and Shardy partitioners. The page also covers support for collective operations such as `allReduce` and references the sharding example in the `examples/sharding` folder.

---

## 1. Overview and Purpose

In large-scale machine learning workloads, efficiently distributing computation across multiple devices is essential. ZML provides an extensible sharding and distributed execution subsystem to partition tensor computations automatically or manually over device topologies. This supports scalable parallelism and memory usage optimization on multi-accelerator systems.

Core abstractions in the subsystem include:

- **Sharding options** (`zml.Sharding`): Define how tensors are partitioned across devices.
- **Topology descriptors** (`PhysicalMesh` and `LogicalMesh`): Model the physical and logical layout of devices.
- **PartitionSpecs**: Specify how tensor axes map to device mesh axes.
- **Partitioners**: Implement different distributed compilation strategies, including GSPMD and Shardy.
- **Collectives** (e.g. `allReduce`): Provide collective communication operations for distributed execution.

Together, these allow ZML to compile and run tensor programs distributedly with fine-grained control and efficiency.

---

## 2. Key Concepts and Data Flow

### 2.1 Sharding in ZML

The `zml.Sharding` module manages all aspects of tensor partitioning and distributing computation. It interacts with the compiler pipeline to insert sharding annotations, constraints, and collective operations.

Tensors carry partitioning metadata in their associated `Shape` (see `Shape.zig`), where dimension partitioning is represented via `PartitionSpec`. User code can specify partitioning using `.withPartitioning()` on tensors to assign them into sharded layouts.

Within compilation, ZML selects from registered shardings that annotate how computations and data flow across devices. The compiler represents this as a `Partitioning` instance that chooses suitable shardings and inserts the corresponding MLIR sharding attributes or custom calls.

A key design is that **shardings** are composable and implementable with different underlying partitioners.

---

### 2.2 Device Mesh Topologies: Physical vs Logical Mesh

ZML supports the abstraction of device topologies by two main mesh types:

- **PhysicalMesh**: Represents the actual hardware placement of devices in a multi-dimensional grid. This directly corresponds to the physical hardware topology, e.g., GPUs interconnected in a certain configuration.
  
- **LogicalMesh**: An abstracted dimension grid used for shaping partitions, independent from physical device ordering. It can represent remappings or virtual dimensions for partitioning tensor dimensions.

These meshes define axes by which tensors are sliced and shardings partition the workload over devices. The relationship between a tensor's `PartitionSpec` and mesh axes defines the distributed layout.

---

### 2.3 PartitionSpec: Specifying Partitioning

`PartitionSpec` describes how each logical dimension of a tensor is partitioned along mesh axes. It specifies:

- For each tensor dimension, whether it is:
  - Replicated (not partitioned),
  - Partitioned along one or multiple mesh axes (e.g., `model`, `data`, `pipeline`),
  - Or unknown/unspecified.

`PartitionSpec`s are essential to instruct the compiler on the sharding strategy for tensors and computations. They map tensor axes to mesh coordinates.

---

### 2.4 GSPMD vs Shardy Partitioners

ZML supports two major partitioning implementations:

- **GSPMD (Generalized SPMD)**:
  - Integrated directly into the compilation pipeline.
  - Uses StableHLO's `custom_call` operations for sharding constraints.
  - Suited for fine-grained or complex sharding with mesh-aware lowering.
  - Supports advanced distributed compilation with collective insertions.
  
- **Shardy**:
  - An alternative partitioner emitting `sdy.sharding_constraint` MLIR operations.
  - Provides simpler sharding constraints via dedicated dialect ops.
  - May be easier to combine or integrate with other dialects or tooling.
  
In the compiler, the choice of partitioner is configurable in `zml.Compiler.Options` when initializing the compiler (`Sharding.Partitioner`).

---

### 2.5 Collectives: `allReduce`

ZML implements key collective communication operations at the IR level. The most fundamental collective is `allReduce`, implemented in `zml.ops.allReduce`.

`allReduce` accepts one or multiple tensors and a combine function (such as addition). It generates MLIR StableHLO `allReduce` operations annotated with:

- Replica group attributes covering all participating devices.
- Communication channel handles for synchronization.
- A reducer block defining the combine operation.

If only a single device is present (no sharding), `allReduce` is a no-op returning inputs directly. On multi-device runs, it inserts the collective communication.

---

### 2.6 Data Flow Summary

The typical data and control flow related to sharding and distributed execution is:

1. **Model author** tags tensor dimensions for partitioning via `withPartitioning()` with `PartitionSpec`.
2. **Compiler** (`zml.Compiler`) initializes with a set of shardings and partitioner choice.
3. During MLIR generation, the compiler inserts sharding constraints according to the chosen partitioner:
   - For `GSPMD`, this emits StableHLO `custom_call` sharding constraints.
   - For `Shardy`, this emits `sdy.sharding_constraint` ops.
4. For distributed operations such as collectives, the compiler inserts MLIR-level `allReduce` ops with appropriate communication groups.
5. **Runtime** picks up sharding metadata and executes computations on the device mesh in parallel or via collective operations as specified.

---

## 3. Important Code Entities

The following table maps conceptual terms to key code entities and functions in the codebase.

| Concept              | Code Entity / File                   | Notes                                      |
|----------------------|------------------------------------|--------------------------------------------|
| Sharding namespace   | `zml.Sharding` (zml/Sharding.zig)  | Encapsulates sharding types and utilities.|
| PhysicalMesh          | `zml.Sharding.PhysicalMesh`          | Device physical topology mesh representation. |
| LogicalMesh           | `zml.Sharding.LogicalMesh`           | Device logical mesh for tensor partitioning. |
| PartitionSpec         | `zml.Sharding.PartitionSpec`         | Data structure for tensor dimension partitioning. |
| Compiler options      | `zml.Compiler.Options`                | Option to select partitioner and shardings. |
| Sharding partitioners | `zml.Sharding.Partitioner` enums     | Includes `.gspmd` and `.shardy`.            |
| Partitioning instance | `zml.Sharding.Partitioning`           | Core compiler partitioning logic with shardings. |
| Inserting sharding constraints | `Tensor.withPartitioning()` (zml/tensor.zig) | Annotates tensor with chosen sharding attribute. |
| Collective Ops        | `zml.ops.allReduce()` (zml/ops.zig) | MLIR generation of allReduce collective.   |
| Compiler              | `zml.Compiler` (zml/Compiler.zig)    | Maintains current partitioning and inserts attributes. |
| Sharding demo example | `examples/sharding/main.zig`          | Demonstrates sharding usage at example level. |

---

## 4. `zml.Sharding` and Related Types

The `zml.Sharding` module provides core definitions for managing shardings, meshes, partitioners, and partitions.

- Sharding types represent strategies for splitting tensors over device axes.
- Mesh topologies are described as `PhysicalMesh` or `LogicalMesh`, modeling hardware layouts or logical device groupings.
- Partition specs (`PartitionSpec`) associate tensor dimensions with mesh axes, enabling explicit partitioning descriptions.
- The partitioner enum distinguishes between supported compiler backends (`.gspmd` or `.shardy`), controlling how sharding constraints are lowered.
- `Partitioning` is the top-level compiler abstraction that manages sharding placement choices and attribute emission.

---

## 5. Tensor Partitioning and `withPartitioning`

The key API entry point for applying shardings is the `Tensor.withPartitioning()` method.

### Purpose

Attach partitioning metadata to a tensor's shape specifying how its axes are sharded.

### Implementation Summary

- Modifies the tensor's shape with partitioning information.
- Queries the compiler context's current partitioning to select a matching sharding.
- Using `ctx.partitioning.selectSharding(partitioned_shape)`, it finds the best available sharding.
- Generates MLIR attributes describing the tensor sharding via `ctx.partitioning.tensorShardingAttr(...)`.
- Based on the selected `Partitioner` (gspmd or shardy), it inserts either:
  - a `sdy.sharding_constraint` operation (for shardy),
  - or a StableHLO `custom_call` with sharding attribute (for gspmd).

This function ensures that the compiler's internal IR reflects the intended distributed layout on the mesh.

```zig
pub fn withPartitioning(self: Tensor, axes_: anytype) Tensor {
    const partitioned_shape = self._shape.withPartitioning(axes_);
    const ctx = Compiler.currentOrNull() orelse {
        var res = self;
        res._shape = partitioned_shape;
        return res;
    };

    const sharding = ctx.partitioning.selectSharding(partitioned_shape) catch |err| {
        // Error handling if no suitable sharding found
    };
    const attr = ctx.partitioning.tensorShardingAttr(ctx.allocator, ctx.mlir_ctx, partitioned_shape, sharding) catch @panic("OOM");

    const op_result = switch (ctx.partitioning.partitioner) {
        .shardy => {
            // Insert sdy.sharding_constraint op
        },
        .gspmd => {
            // Insert stablehlo.custom_call with sharding attr
        },
    };
    return Tensor._result(partitioned_shape, op_result);
}
```

---

## 6. Partitioning and Sharding Selection at Compile Time

`zml.Compiler` initializes with a `Partitioning` instance configured with:

- A list of `Shardings` available on the target platform.
- A chosen `Partitioner` backend `.gspmd` or `.shardy`.

During compilation, `Partitioning.selectSharding()` picks a sharding fitting the tensor's partitioning state. This sharding controls lowering decisions, collectives to insert, and communication patterns.

---

## 7. Distributed Collectives: `allReduce`

The `zml.ops.allReduce` function encapsulates collective reduction operations over sharded tensors.

### Behavior

- Accepts either a single tensor or a tuple/array of tensors.
- If no partitioning or a single device, returns inputs directly.
- Otherwise, builds a StableHLO `allReduce` operation:
  - Constructs reducer blocks for combining inputs.
  - Sets up device replica groups.
  - Assigns a communication channel handle.
- Returns tensor(s) mapped from the allReduce operation results.

This function integrates seamlessly with the IR builder to produce collective communication optimized for the cluster.

---

## 8. Example: Sharding Demo

The `examples/sharding/main.zig` illustrates usage of the sharding subsystem:

- Defines partitions with `PartitionSpec` on tensors.
- Sets up a compiler with selected shardings and partitioner type.
- Shows how to run distributed tensor computations.
- Serves as a practical example to explore mesh topologies and partitioning in a small demo.

---

## 9. Mermaid Diagrams

### Diagram 1: Concepts and Code Entities Bridging

```mermaid
flowchart TB
    subgraph "NL: Sharding Concepts"
        A[Sharding strategies]
        B[PhysicalMesh / LogicalMesh]
        C[PartitionSpec]
        D[GSPMD vs Shardy partitioners]
        E[Collectives: allReduce]
    end

    subgraph "Code Entities"
        A1[zml.Sharding]
        B1[zml.Sharding.PhysicalMesh/LogicalMesh]
        C1[zml.Sharding.PartitionSpec]
        D1[zml.Sharding.Partitioner]
        E1[zml.ops.allReduce()]
        F1[zml.Compiler]
        G1[Tensor.withPartitioning()]
        H1[examples/sharding]
    end

    A -->|Defines| A1
    B -->|Implemented as| B1
    C -->|Represents| C1
    D -->|Configured in| D1
    E -->|Implemented by| E1

    F1 -->|Maintains| D1
    F1 -->|Uses| A1
    G1 -->|Annotates tensor| A1
    G1 -->|Calls| F1

    H1 -->|Example using| A1
    H1 -->|Demonstrates| G1
    H1 -->|Utilizes| E1
```

### Diagram 2: Compilation Data Flow for Sharded Tensor

```mermaid
flowchart LR
    S[User Tensor] --withPartitioning()--> P[PartitionSpec applied]
    P --Compiler context--> C[Compiler.Partitioning.selectSharding()]
    C --Selects--> Sh[Sharding]
    Sh --Generate MLIR attribute--> Attr[Sharding Attribute]
    Attr --Insert sharding constraint--> IR[MLIR IR]
    IR --Backend choice--> Partition[Partitioner (.gspmd or .shardy)]
    Partition --Generates--> Ops[Sharding ops (custom_call or sdy.sharding_constraint)]
    Ops --> Execution[Distributed Execution on Device Mesh]
```

---

## 10. Summary

The ZML sharding and distributed execution system enables declarative and automatic partitioning of tensors and computations over multi-device topologies. It flexibly supports multiple partitioner backends and collective operations, aligning with the MLIR and StableHLO ecosystem.

This infrastructure is critical for scaling model training and inference efficiently across many accelerators, providing programmer control and compiler automation with clear abstractions.

---

## References / Sources

- `zml/tensor.zig` (lines 25-189): `Tensor.withPartitioning` implementation and integration with sharding constraints.
- `zml/Sharding.zig`: Core sharding types, PartitionSpec, PhysicalMesh/LogicalMesh abstractions (not shown entirely).
- `zml/ops.zig` (lines 15-175): `allReduce` collective implementation.
- `zml/Compiler.zig` (lines 23, 38, 173-174): `Partitioning` initialization, partitioner choices, and sharding selection logic.
- `examples/sharding/main.zig`: Sharding usage example.
  
Sources:  
[zml/tensor.zig:25-189]()  
[zml/ops.zig:1-175]()  
[zml/Compiler.zig:23-40,170-176]()  
[examples/sharding/main.zig:1-100]()  
[zml/Sharding.zig: (various)]()

---

# Page: Model Development

# Model Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/howtos/howto_torch2zml.md](docs/howtos/howto_torch2zml.md)
- [docs/learn/concepts.md](docs/learn/concepts.md)
- [docs/tutorials/write_first_model.md](docs/tutorials/write_first_model.md)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page provides a high-level overview of the complete model development lifecycle in ZML, guiding developers through the major stages from defining models to loading weights, compiling executables, running inference, and testing correctness. It introduces the principal abstractions and workflows, and links to child pages with detailed instructions for each phase.

## Overview

ZML separates concerns in the model development lifecycle to optimize usability and performance for large machine learning models. The process comprises stages that handle model structure definitions, metadata loading, compilation, buffer loading, and execution. This separation allows parallelization of compilation and weight loading, reducing startup latency.

The key stages are encapsulated in these child pages:

- **[Creating Models](#4.1)** — Writing model architectures as Zig structs with `zml.Tensor` fields and `forward` methods describing computation.
- **[Loading Models](#4.2)** — Loading weight metadata and tensor shapes efficiently using `zml.io.TensorStore` without loading raw data upfront.
- **[Model Compilation and Execution](#4.3)** — Compiling models via `zml.Compiler` or `platform.compile` to device-optimized executables, preparing arguments/results, and running inference calls.
- **[Testing Models](#4.4)** — Using `zml.testing` utilities to validate model implementations and compare outputs against references.
- **[Tokenization](#4.5)** — Integrating text tokenization systems like HuggingFace and SentencePiece for transformer models.

---

## End-to-End Model Development Pipeline

ZML's model lifecycle decouples *model structure* (shapes, computation graph) from the *data* (weights) to facilitate efficient compilation and loading.

```mermaid
graph TB
    subgraph Define["Define Model Structure"]
        ModelStruct["Zig struct (e.g., Mnist) [examples/mnist/mnist.zig:12-74]"]
        ForwardFn["forward() method describing computations [examples/mnist/mnist.zig:66-73]"]
    end

    subgraph LoadMetadata["Load Metadata & Shapes"]
        WeightFiles["Model weight files (.safetensors, PyTorch formats, GGUF)"]
        TensorRegistry["safetensors.TensorRegistry (index of tensors) [zml/safetensors.zig:87-88]"]
        TensorStore["io.TensorStore (view with tensor keys) [zml/io.zig:26-106]"]
        ModelInit["Model init with TensorStore view [examples/mnist/mnist.zig:90-93]"]
    end

    subgraph Compile["Compile Model to Executable"]
        CompileFunc["platform.compile or platform.compileFn [zml/platform.zig:100-110]"]
        Compiler["zml.Compiler (MLIR tracing and optimization) [zml/Compiler.zig:30-120]"]
        Exe["zml.Exe (compiled executable) [zml/exe.zig:16-80]"]
    end

    subgraph LoadBuffers["Load Buffers & Weights"]
        Loader["io.Loader (DMA chunked, parallel weight loading) [zml/io.zig:26-178]"]
        BufferizedModel["Bufferized(Model) with device buffers [examples/mnist/mnist.zig:45-63]"]
    end

    subgraph Execute["Execute Inference"]
        Args["exe.Args (input buffers) [zml/exe.zig:111-170]"]
        Results["exe.Results (output buffers) [zml/exe.zig:77-150]"]
        ExeCall["exe.call(args, results) [zml/exe.zig:145-168]"]
    end

    ModelStruct --> TensorRegistry
    ForwardFn --> CompileFunc
    WeightFiles --> TensorRegistry
    TensorRegistry --> TensorStore
    TensorStore --> ModelInit
    ModelInit --> CompileFunc
    CompileFunc --> Compiler
    Compiler --> Exe
    TensorStore --> Loader
    Loader --> BufferizedModel
    Exe --> Args
    Exe --> Results
    Args --> ExeCall
    Results --> ExeCall
    BufferizedModel --> ExeCall
```

---

## Key Abstractions and Data Types

ZML employs distinct representations at different lifecycle phases to optimize compilation and execution:

| Type | Purpose | Description | Code Reference |
|-------|---------|-------------|----------------|
| `zml.Shape` | Shape Metadata | Represents tensor dimensions and data types without holding data. Used for defining tensor layout. | [zml/shape.zig:17-100]() |
| `zml.Tensor` | Symbolic tensor | Represents compile-time tensor handles with known shape & operations; used in `forward` methods for graph tracing. | [zml/tensor.zig:20-106]() |
| `zml.io.TensorStore` | Model weight registry | Maps tensor IDs/names to their metadata and weight sources; used for lazy, parallel weight loading. | [zml/io.zig:26-178]() |
| `zml.Buffer` | Device memory buffer | Holds tensor data resident on accelerator hardware memory. Created during "bufferization" of models. | [zml/buffer.zig:1-100]() |
| `zml.Bufferized(T)` | Bufferized model struct | A mirror of a model struct `T` but with all `Tensor` fields replaced by `Buffer`s for inference execution. | [examples/mnist/mnist.zig:45-63]() |
| `zml.Exe` | Executable | Compiled model executable from MLIR tracing, ready for inference calls against device buffers. | [zml/exe.zig:16-80]() |
| `zml.Exe.Arguments` and `zml.Exe.Results` | I/O Container | Typed containers holding input and output buffers respectively for calling executables. | [zml/exe.zig:111-170]() |

---

## Stage-By-Stage Workflow

### 1. Define Model Structure

Developers author models as standard Zig structs representing neural networks with `zml.Tensor` fields for weights and parameters, and `forward` methods describing the tensor computations.

These structs closely mirror the conceptual architecture of the model (e.g., layers, submodules), making code expressive and type safe.

Example: a simple MNIST inference model composed of two linear layers with ReLU:

```zig
const Mnist = struct {
    fc1: Layer,
    fc2: Layer,

    const Layer = struct {
        weight: zml.Tensor,
        bias: zml.Tensor,

        pub fn forward(self: Layer, input: zml.Tensor) zml.Tensor {
            return self.weight.dot(input, .d).add(self.bias).relu().withTags(.{.d});
        }
    };

    pub fn forward(self: Mnist, input: zml.Tensor) zml.Tensor {
        var x = input.flatten().convert(.f32).withTags(.{.d});
        x = self.fc1.forward(x);
        x = self.fc2.forward(x);
        return x.argMax(0).indices.convert(.u8);
    }
};
```

See [Creating Models](#4.1) for hands-on tutorials on writing models in Zig.

Sources: [examples/mnist/mnist.zig:12-30](), [zml/nn.zig:16-91]()

---

### 2. Load Model Metadata and Shapes

Loading shapes is decoupled from loading actual tensor weight data. At startup, it is essential to parse model metadata that describes shapes and layout for constructing `zml.Tensor` model structs to enable compilation.

- `safetensors.TensorRegistry` parses `.safetensors` index files describing tensor keys and shapes.
- `io.TensorStore` provides a structured view into the tensor registry, allowing construction of symbolic tensor models referencing weight metadata.
- Model structs are initialized with TensorStore views to set up symbolic tensors with shape and layout.

This design allows compilation to proceed while weights are loaded asynchronously from storage or remote sources.

Example: loading metadata and initializing the MNIST model:

```zig
var registry = try zml.safetensors.TensorRegistry.fromPath(allocator, io, "model.safetensors");
defer registry.deinit();

var store = zml.io.TensorStore.fromRegistry(allocator, &registry);
defer store.deinit();

const mnist_model = Mnist.init(store.view());
```

See [Loading Models](#4.2) for detailed implementation notes covering TensorStore, format detection, and parallel chunked loading.

Sources: [examples/mnist/mnist.zig:87-93](), [zml/safetensors.zig:80-90](), [zml/io.zig:26-178]()

---

### 3. Compile Model to Executable

Once the model struct representing computation is in place, the model's `forward` function is compiled to an executor optimized for the target platform:

- `platform.compile` or `platform.compileFn` trigger compilation tracing of the model's `forward` method using symbolic `zml.Tensor`s.
- The traced computation graph is converted into MLIR via the `zml.Compiler` abstraction.
- MLIR is lowered and optimized through to platform-specific executables via PJRT.
- The result is a `zml.Exe` executable object encapsulating native code and metadata for execution with device-resident buffers.

Example compilation snippet:

```zig
const exe = try platform.compile(allocator, io, mnist_model, .forward, .{input_tensor}, .{});
defer exe.deinit();
```

See [Model Compilation and Execution](#4.3) for full workflow, compilation options, and memory management strategies.

Sources: [examples/mnist/mnist.zig:95-107](), [zml/exe.zig:13-62]()

---

### 4. Load Buffers and Weights on Device

The compiled executable requires actual data buffers representing model weights in device memory:

- `io.Loader` coordinates asynchronous loading of raw weights into accelerator memory buffers, often using DMA chunking and parallelism.
- The loader constructs `Bufferized(Model)` structs mirroring the original model but containing `zml.Buffer`s (device-resident tensors).
- Buffers are allocated on selected devices with appropriate memory kinds (device, host-pinned, etc.) for fast inference.

Example weight loading from a TensorStore into buffers:

```zig
var loader = try zml.io.Loader.init(allocator, platform, .default);
defer loader.deinit();

var buffers = try mnist_model.load(allocator, io, platform, &store);
defer Mnist.unloadBuffers(&buffers);
```

See [Loading Models](#4.2) for detailed loading mechanisms and buffer device placement.

Sources: [examples/mnist/mnist.zig:45-63](), [zml/io.zig:40-170]()

---

### 5. Execute Inference Calls

Using the `zml.Exe` and bufferized inputs:

- Create `exe.Arguments` for inputs and `exe.Results` for outputs matching the executable signatures.
- Set inputs buffers into arguments and call `exe.call` to run inference asynchronously.
- After execution, fetch outputs from `exe.Results` buffers back to host memory if needed.

Example inference call sequence:

```zig
var args = try exe.args(allocator);
defer args.deinit();

var results = try exe.results(allocator);
defer results.deinit();

args.set(.{ buffers, input_buffer });
exe.call(args, &results);

const output = results.get(zml.Buffer);
```

See [Model Compilation and Execution](#4.3) for comprehensive API usage and memory donation semantics.

Sources: [examples/mnist/mnist.zig:140-147](), [zml/exe.zig:111-170]()

---

## Common Patterns in Model Development

### Pattern 1: End-to-End Inference with a Model Struct

```mermaid
sequenceDiagram
    participant App as Application
    participant Reg as safetensors.TensorRegistry
    participant Store as io.TensorStore
    participant Plat as platform.Platform
    participant Exe as exe.Exe

    App->>Reg: Load model shapes from .safetensors [zml/safetensors.zig]
    Reg->>Store: Initialize TensorStore from registry [zml/io.zig]
    Store->>App: Provide symbolic tensors to initialize model struct
    App->>Plat: Compile model forward function [zml/platform.zig]
    Plat->>Exe: Return compiled executable
    App->>Store: Load weights into bufferized model via Loader
    App->>Exe: Prepare Arguments and Results
    App->>Exe: Call exe.call()
    Exe->>App: Return results buffers
```

This is the typical use-case in examples such as `examples/mnist/mnist.zig`.

Sources: [examples/mnist/mnist.zig:80-147](), [zml/io.zig:40-170](), [zml/exe.zig:110-170]()

---

### Pattern 2: Layer-by-Layer Porting and Testing

Porting from PyTorch or other frameworks involves:

- Exporting reference layer activations to `.safetensors`.
- Loading these tensors as a reference to compare against your ZML implementation.
- Using `zml.testing.expectClose` to validate numerical correctness of intermediate outputs.

See [Testing Models](#4.4) for utilities facilitating this process including auto-call wrappers for batch testing.

Sources: [zml/testing.zig:50-120]()

---

### Pattern 3: Functional Benchmarking of Individual Operations

Sometimes, compiling standalone functions (not full models) to measure performance or debug:

```zig
pub fn benchmark(a: zml.Tensor, b: zml.Tensor) zml.Tensor {
    return a.dot(b, .k).withPartitioning(.{ .m = .m, .n = .replicated });
}

// Compilation and execution
var exe = try platform.compileFn(allocator, io, benchmark, .{a, b}, .{ .shardings = &.{benchmark_sharding} });
```

Used in benchmarks such as `examples/benchmark/main.zig`.

Sources: [examples/benchmark/main.zig:7-60]()

---

## Summary of Child Pages

| Section | Description |
|---------|-------------|
| [Creating Models](#4.1) | Step-by-step tutorial on defining models in Zig, writing `forward` methods, and structuring code for ZML compilation. |
| [Loading Models](#4.2) | Detailed explanation of `TensorStore`, supported model weight formats, format detection, and asynchronous weight loading. |
| [Model Compilation and Execution](#4.3) | Comprehensive guide to compiling model code, managing executable arguments and results, buffer donation, and memory optimizations. |
| [Testing Models](#4.4) | Utilities and patterns for numerical correctness testing, including `expectClose`, `testLayer`, and CI integration. |
| [Tokenization](#4.5) | Documentation of tokenizer interfaces, HuggingFace Rust-backed tokenizers (IREE-based), SentencePiece bindings, and custom tokenizers. |

---

This structured approach helps ZML developers define high-performance, portable, and extensible ML models, from pure Zig code to hardware-accelerated execution with minimal latency between compilation and inference.

Sources:  
[examples/mnist/mnist.zig:12-157](), [zml/zml.zig:17-52](), [zml/io.zig:26-178](), [zml/exe.zig:16-180](), [zml/safetensors.zig:80-90](), [examples/benchmark/main.zig:1-100](), [zml/testing.zig:50-122]()

---

# Page: Creating Models

# Creating Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/howtos/howto_torch2zml.md](docs/howtos/howto_torch2zml.md)
- [docs/learn/concepts.md](docs/learn/concepts.md)
- [docs/tutorials/write_first_model.md](docs/tutorials/write_first_model.md)
- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



This page provides a detailed tutorial on how to define and implement models in ZML using Zig. It explains how to structure models as Zig structs containing `zml.Tensor` fields, how to implement `forward` methods to describe computation, compose layers by nesting structs, use `zml.call` for execution, and arrange model code for compilation.

---

## Model Architecture Pattern

In ZML, a model (also called a "Module") is represented as a Zig `struct`. This struct holds `zml.Tensor` fields representing weights, biases, and other tensors, and implements a `forward` function that defines the computation graph.

### Step-by-Step Workflow

1. **Definition**: Define a Zig struct representing the model, including layer parameters as `zml.Tensor` fields. The `forward` method implements the neural network's forward pass computation by composing tensor operations or sub-modules.  
   Example:
   ```zig
   const Layer = struct {
       weight: zml.Tensor,
       bias: ?zml.Tensor = null,

       pub fn forward(self: Layer, x: zml.Tensor) zml.Tensor {
           var y = self.weight.mul(x);
           if (self.bias) |bias| {
               y = y.add(bias);
           }
           return y;
       }
   };
   ```
   ([docs/tutorials/write_first_model.md:103-115]())

2. **Initialization**: Create an instance of your model struct with appropriately shaped tensors initialized by shape and data type metadata only. Actual data is not required yet.  
   Example:
   ```zig
   const layer: Layer = .{
       .weight = zml.Tensor.init(.{3}, .f16),
       .bias = zml.Tensor.init(.{3}, .f16),
   };
   ```
   ([docs/tutorials/write_first_model.md:153-162]())

3. **Compilation**: Use `platform.compile` or `platform.compileFn` to compile the `forward` function of your model. During this step, ZML traces the computation in the `forward` function, generates MLIR IR, and compiles it for your chosen accelerator.  
   Example:
   ```zig
   const input: zml.Tensor = .init(.{3}, .f16);
   var executable = try platform.compile(allocator, io, layer, .forward, .{input}, .{});
   defer executable.deinit();
   ```
   ([docs/tutorials/write_first_model.md:168-176]())

4. **Bufferization**: Transform the model struct from tensors to buffers that hold actual data on the device using `zml.Bufferized(Model)`. This produces a corresponding struct used during inference that contains buffers instead of placeholders.  
   ([docs/learn/concepts.md:113-121]())

### High-Level Model Concept Mapping

```mermaid
graph TB
    subgraph "Code Entity Space (Zig)"
        Struct[/"Model struct\n(e.g. Layer, Mnist, Model)/"]
        Weights["weight: zml.Tensor"]
        Bias["bias: ?zml.Tensor"]
        Forward["pub fn forward(self, x: Tensor) Tensor"]
    end

    subgraph "Natural Language Space"
        NNLayer["Neural Network Layer"]
        Parameters["Learnable Parameters: weights/biases"]
        Computation["Computation Graph definition"]
    end

    Struct --- NNLayer
    Weights --- Parameters
    Bias --- Parameters
    Forward --- Computation

    Struct --> Weights
    Struct --> Bias
    Struct --> Forward
```

**Sources:** [docs/tutorials/write_first_model.md:50-64](), [docs/learn/concepts.md:78-96](), [examples/mnist/mnist.zig:12-30]()

---

## Basic Layer Primitives

ZML provides common neural network layer primitives like `Linear`, which encapsulate typical operations such as dot products with weights and optional biases.

### Linear Layer Example

The `zml.nn.Linear` struct represents a linear transformation with weight and optional bias tensors. Its `forward` method performs dot product and adds bias if present. It handles quantization transparently if enabled.

```zig
pub const Linear = struct {
    weight: Tensor,
    bias: ?Tensor = null,
    tag: Shape.Tag,

    pub fn forward(self: Linear, x: Tensor, out_dtype: DataType) Tensor {
        const y = x.dot(self.weight.convert(x.dtype()), self.tag).convert(out_dtype);
        return if (self.bias) |bias| y.add(bias.convert(y.dtype()).broad(y.shape())) else y;
    }
};
```

Quantization-aware forward methods exist to support quantized inputs and weights.

**Sources:** [zml/nn.zig:20-73](), [docs/howtos/howto_torch2zml.md:176-182]()

### Common Operations Used in Layers

- `x.dot(w, tag)` performs a dot product along a tagged axis.  
- `x.add(bias)` adds bias tensor, supporting broadcasting.  
- Activation functions (e.g., `relu()`, `silu()`) are chainable on tensors.  

These operations emit MLIR nodes during compilation.

---

## Layer Composition and Nesting

Complex models are composed by nesting structs representing layers or submodules. ZML supports recursive struct composition, allowing building deep hierarchies of layers.

### Nested Model Example (MNIST)

```mermaid
graph TD
    subgraph "Mnist Model"
        fc1["fc1: Layer"]
        fc2["fc2: Layer"]
    end

    subgraph "Layer Definition"
        W["weight: zml.Tensor"]
        B["bias: zml.Tensor"]
    end

    Mnist --> fc1
    Mnist --> fc2
    fc1 --> W
    fc1 --> B
    fc2 --> W
    fc2 --> B
```

The parent model struct holds instances of child layer structs, building a tree of layers.

### Bufferized Model

Using `zml.Bufferized(T)` creates a mirror type where all `Tensor` fields are replaced with `Buffer` fields for holding actual device memory during inference. This recursion handles nested structs automatically.

**Sources:** [examples/mnist/mnist.zig:12-37](), [docs/learn/concepts.md:98-112](), [examples/mnist/mnist.zig:39-56]()

---

## The Forward Pass and Tracing

The `forward` function describes the network's computation. When compiling, ZML executes it symbolically with `Tensor` placeholders instead of real data, tracing tensor operations to build an MLIR IR graph.

### Compilation Tracing Flow

1. The user calls `platform.compile` or `platform.compileFn` on the model and input signature.  
2. The `forward` method executes with symbolic `Tensor` inputs; each operation returns a new symbolic `Tensor`.  
3. Each tensor operation records an MLIR operation node rather than performing actual computation.  
4. The tracer builds a computation graph reflecting the original `forward` logic, enabling backend compilation.

### Example: Model Forward Execution

```zig
pub fn forward(self: Layer, input: zml.Tensor) zml.Tensor {
    const hidden = self.weight.dot(input, .d);
    const output = hidden.add(self.bias);
    return output.relu();
}
```

During compilation, calling `.dot()`, `.add()`, and `.relu()` emits corresponding IR nodes instead of numeric math.

**Sources:** [docs/tutorials/write_first_model.md:50-59](), [examples/mnist/mnist.zig:101-106](), [docs/learn/concepts.md:17-19]()

---

## Shape and Tag Management

ZML uses **Tagged Tensors** to simplify dimensionality handling by associating semantic tags with each tensor axis, rather than relying only on numeric axis indices. This allows expressive and dimensionally agnostic code.

### Tagged Tensor Contraction Example

```mermaid
graph LR
    subgraph "Code Entity Space"
        T1["Tensor A: shape with tags {.m, .k}"]
        T2["Tensor B: shape with tags {.k, .n}"]
        DotOp["A.dot(B, .k)"]
    end

    subgraph "Natural Language Space"
        Tag["Dimension Tag (.k)"]
        Contract["Contract along common dimension"]
    end

    T1 --- Tag
    T2 --- Tag
    DotOp --- Contract
```

Using tags like `.k`, `.n`, `.m` improves readability and reduces errors in specifying axis indices.

### Key API for Shapes and Tags

- `Tensor.init(shape_like, dtype)`: Creates a symbolic tensor from shape and data type.  
- `withTags(...)`: Returns a tensor with updated axis tags for semantic clarity.  
- `withPartitioning(...)`: Specifies tensor sharding and partitioning hints for distributed compilation.

**Sources:** [examples/benchmark/main.zig:7-9](), [examples/benchmark/main.zig:35-38](), [examples/mnist/mnist.zig:22-23]()

---

## Model Compilation Workflow

To compile a model:

1. Instantiate the model struct with symbolic tensor shapes only.  
2. Define input tensors describing the shapes and dtypes of inputs.  
3. Call `platform.compile` with the model instance, `forward` method selector, and input tensors.  
4. The result is an `Executable` representing the compiled program for an accelerator.

Example:

```zig
const mnist_model: Mnist = .init(store.view());

const input: zml.Tensor = .init(.{ 28, 28 }, .u8);

var exe = try platform.compile(allocator, io, mnist_model, .forward, .{input}, .{});
defer exe.deinit();
```

**Sources:** [examples/mnist/mnist.zig:93-106](), [examples/benchmark/main.zig:43-47](), [docs/learn/concepts.md:124-145]()

---

## Using `zml.call` for Execution

For inference, after bufferizing the model (replacing all `Tensor`s with `Buffer`s), you can prepare typed argument and result structs matching the model’s forward signature.

Then, invoke the compiled executable by passing references to arguments, receiving results, and handling asynchronous execution.

This mechanism is typically handled by code in `examples` and the CLI utilities.

---

# Summary

Creating models in ZML involves:

- Defining a Zig `struct` with `Tensor` fields to represent layers and parameters.  
- Implementing a `forward` method composing tensor operations and nested layers.  
- Initializing tensors with shape and dtype metadata only before compilation.  
- Using `platform.compile` to trace the `forward` pass, generate MLIR, and compile for accelerators.  
- Creating bufferized versions (via `zml.Bufferized`) for runtime data stored on devices.  
- Composing models by nesting structs, enabling modular layer reuse.  
- Leveraging tagged tensors to improve dimension semantics and simplify code.

This approach benefits from Zig’s static typing and ZML’s runtime/compiler integration, allowing high-performance neural network definitions tightly coupled to efficient compiled backends.

---

**Sources:**  
[docs/tutorials/write_first_model.md:50-176](),  
[examples/mnist/mnist.zig:12-56](),  
[zml/nn.zig:20-73](),  
[docs/learn/concepts.md:78-145](),  
[examples/benchmark/main.zig:7-9,35-38,43-47]()

---

# Page: Loading Models

# Loading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [tools/zls.sh](tools/zls.sh)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/safetensors.zig](zml/safetensors.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page provides an overview of ZML's model loading architecture. It explains the core abstraction `zml.io.TensorStore` and the `Loader` utility, describes how ZML detects and handles various model formats, and clarifies the important distinction between model shapes/metadata and actual weight buffers. Parallel DMA-chunked transfers for efficient weight loading are introduced here, with pointers to child pages for detailed mechanisms.

---

## The TensorStore Abstraction

The fundamental class for managing model weights in ZML is `zml.io.TensorStore` [zml/io.zig:26-81](). `TensorStore` provides an indirection layer mapping tensor keys (string names) to tensor metadata (shape, dtype, file offset) and reader handles to load the data lazily.

Key characteristics of `TensorStore` include:
- It references a `safetensors.TensorRegistry` (or other format registries) that keeps all tensor metadata [zml/io.zig:33-34]().
- Maps tensor IDs to "bindings" which associate IDs with one or more `safetensors.Tensor` sources for that tensor [zml/io.zig:27-31]().
- Provides hierarchical `View` structures which allow scoping and namespacing of tensor keys, enabling compositional model struct definitions [zml/io.zig:103-160]().

The following diagram illustrates the relationship between `TensorStore`, the underlying `TensorRegistry` holding tensor metadata, and the source tensor keys:

```mermaid
graph TB
  subgraph zml.io module
    TensorStore["TensorStore (zml/io.zig:26)"]
    fromRegistry["fromRegistry(allocator, registry)<br/>zml/io.zig:38-45"]
    View["View struct for scoped prefixes<br/>zml/io.zig:103-160"]
  end

  subgraph safetensors module
    TensorRegistry["TensorRegistry (zml/safetensors.zig)"]
    Tensors["tensors: StringArrayHashMap(Tensor)"]
  end

  fromRegistry --> TensorStore
  TensorStore --> TensorRegistry
  TensorRegistry --> Tensors
  TensorStore -->|Mapping Tensor.Id→sources| "id_to_sources: HashMap"  
  TensorStore --> View
  View -.->|Scoped access via keys| Tensors
```

Sources: [zml/io.zig:26-45](), [zml/io.zig:103-160](), [zml/safetensors.zig:9-27]()

---

## Two-Phase Loading: Shapes vs Weights

ZML's loading is cleanly divided into two conceptual phases:

### Phase 1: Model Initialization (Shapes and Metadata)

In this phase, the model's shape and structure are set up. The user defines a Zig struct reflecting their model which references tensors by string keys. These tensors are created using a `TensorStore.View` to access the shape/dtype metadata but without allocating actual memory buffers.

For example, model layers initialize their tensor fields like so:
```zig
pub fn init(store: zml.io.TensorStore.View) Layer {
    return .{
        .weight = store.createTensor("weight", .{ .d_out, .d_in }, .replicated),
        .bias = store.createTensor("bias", .{ .d_out }, .replicated),
    };
}
```
This creates `zml.Tensor` objects that hold only the shape and metadata information [zml/io.zig:169-171]().

### Phase 2: Buffer Loading (Weights Transfer and DMA)

Once the model and its compilation are ready, the actual weight parameters are loaded from storage into accelerator memory. This converts the model from a shape-only representation into a `Bufferized(Model)` where the tensors hold device-resident buffers (`zml.Buffer`). 

Weight loading is done efficiently using DMA-chunked parallel transfer, orchestrated by the `Loader` API (see examples/io/main.zig and zml/io.zig for usage). The loader reads chunks of weight files asynchronously and maps them into device buffers, minimizing overhead [zml/io.zig:163-171](), [zml/mem.zig:17-36]().

Sequence Diagram of the typical loading workflow:

```mermaid
sequenceDiagram
    participant App as Application
    participant TS as TensorStore.View
    participant Model as Model Struct (shapes only)
    participant Loader as zml.io.Loader
    participant Platform as zml.Platform (DMA allocator)

    App->>TS: fromRegistry(allocator, registry)
    TS-->>App: store_view
    App->>Model: init(store_view) — create Tensors (shapes)
    Model-->>App: model (Tensor refs only)

    Note over App, Loader, Platform: Phase 2 — Buffer loading and DMA transfer

    App->>Loader: load(Model, platform, store)
    Loader->>Platform: allocate DMA buffers, initiate parallel reads
    Platform-->>Loader: returns Buffer objects
    Loader-->>App: Bufferized(Model) with loaded weights
```

Sources: [zml/io.zig:163-171](), [zml/mem.zig:17-36](), [examples/io/main.zig:164-172]()

---

## Format Detection and Model Weight Parsing

ZML supports multiple model weight formats through format detection and registry creation.

- Weight metadata files (like `.safetensors`) are parsed into a `TensorRegistry` that indexes tensors' offsets and layouts [zml/safetensors.zig:22-65]().
- Registry objects are then used to build the `TensorStore` which is the main access point for the model.
- The loader and tensor readers understand format-specific chunking and offset protocols, supporting zero-copy reads for efficient loading.

For specifics about supported formats, see the child page [SafeTensors and Other Formats](#4.2.2), which explains SafeTensors indexing and other formats like GGUF.

---

## Integration with Virtual File System (VFS)

To support loading from diverse storage backends, ZML features a Virtual File System (VFS) abstraction, which unifies access to local files, HTTP(s), Hugging Face Hub, S3, and Google Cloud Storage.

- The VFS layer registers various filesystem backends keyed by URI schemes (`file://`, `hf://`, `s3://`, `gs://`) [zml/io/vfs.zig:8-53]() and [examples/io/main.zig:32-55]().
- When creating registries and loading weights, ZML transparently fetches the required files from these backends.
- VFS supports parallel, streaming reads which are crucial for scalable weight loading over networks.

Diagram of VFS integration:

```mermaid
graph LR
  subgraph zml.io.VFS
    VFS_Core["VFS Interface<br/>zml/io/vfs.zig:8-53"]
  end

  subgraph Backends
    File["File Backend<br/>zml/io/vfs/file.zig"]
    HF["HF Backend<br/>zml/io/vfs/hf.zig"]
    S3["S3 Backend<br/>zml/io/vfs/s3.zig"]
    GCS["GCS Backend<br/>zml/io/vfs/gcs.zig"]
  end

  VFS_Core -->|register('file', ...)| File
  VFS_Core -->|register('hf', ...)| HF
  VFS_Core -->|register('s3', ...)| S3
  VFS_Core -->|register('gs', ...)| GCS

  TensorRegistry["TensorRegistry (zml/safetensors)"] -->|openFile(...)| VFS_Core
```

For a detailed description, including scheme registration and streaming reads, see the child page [Virtual File System (vfs)](#4.2.1).

Sources: [zml/io/vfs.zig:8-53](), [examples/io/main.zig:32-55]()

---

## Summary of Important Entities

| Entity               | Location             | Description                                      |
|----------------------|----------------------|------------------------------------------------|
| `TensorStore`        | zml/io.zig:26-81     | Main abstraction mapping tensor keys to metadata and readers. |
| `TensorStore.View`   | zml/io.zig:103-160   | Scoped view with hierarchical key prefixing for model layout.  |
| `safetensors.TensorRegistry` | zml/safetensors.zig:22-65 | Format-specific registry parsing tensor offsets and metadata. |
| `Loader`             | zml/io.zig (usage)   | API to load weight buffers in parallel from `TensorStore` into device memory. |
| VFS Layer            | zml/io/vfs.zig       | Abstracts file reading via various URI schemes for flexible model loading. |
| `Bufferized(T)`      | zml/mem.zig & zml/io.zig | Model `T` with weight `Tensor` fields replaced by device `Buffer`s. |

---

## Practical Loading Pattern in Example Projects

Typical model loading steps involve:

1. **Format Detection & Registry Creation**

```zig
var registry = try zml.safetensors.fetchRegistry(allocator, io, repo, model_file);
defer registry.deinit();
```

2. **Building the TensorStore**

```zig
var store = zml.io.TensorStore.fromRegistry(allocator, &registry);
defer store.deinit();
```

3. **Model Initialization with Shapes**

```zig
const model = MyModel.init(store.view());
```

4. **Loading Buffers (Weight data transfer)**

```zig
var loader: zml.io.Loader = try .init(allocator, platform, .default);
defer loader.deinit();
try loader.load(io, MyModel, &model, &buffers, &store, &.{}, .{});
try loader.await(io);
```

See `examples/mnist/mnist.zig` for a complete example of this pattern, including compilation and inference [examples/mnist/mnist.zig:32-117]().

---

For more in-depth explanations about the VFS layer and supported weight formats, consult the next child pages in this section:

- [Virtual File System (vfs)](#4.2.1) — details on scheme registration, remote streaming, and parallel reads.
- [SafeTensors and Other Formats](#4.2.2) — specifics on SafeTensors indexing, TensorReader parsing, and other format handlers.

---

# Diagrams Bridging Natural Language Concepts to Code Entities

### 1. Model Loading Workflow Linking Natural Language to Code Entities

```mermaid
graph TD
  App["Application (main, user)"]
  initFunc["Model init(store.view())\n(zml.io.TensorStore.View)"]
  TensorStore["TensorStore\n(zml/io.zig)"]
  Registry["TensorRegistry\n(zml/safetensors.zig)"]
  Loader["Loader\n(zml/io.zig)"]
  Platform["Platform\n(zml/platform.zig)"]
  BuffersModel["Bufferized(Model)\n(weight buffers on device)"]

  App -->|calls| initFunc
  initFunc -->|calls| TensorStore
  TensorStore --> Registry
  App -->|invokes| Loader
  Loader -->|alloc & DMA| Platform
  Loader -->|loads weights| BuffersModel
```

### 2. TensorStore and VFS Integration Overview

```mermaid
graph LR
  Registry["TensorRegistry\n(zml/safetensors.zig)"]
  TensorStore["TensorStore\n(zml/io.zig)"]
  VFS["Virtual File System (VFS)\n(zml/io/vfs.zig)"]

  Registry -->|Uses VFS to open files| VFS
  TensorStore -->|Built from| Registry
  TensorStore -->|Provides| TensorReaders
```

---

# Summary

ZML's model loading centers on the `TensorStore` abstraction, which separates shape metadata from actual weight buffer data. Model initialization uses `TensorStore.View` to create shape-aware tensors, and weight loading uses a parallel DMA-chunked loader to transfer the raw tensors into device memory buffers efficiently.

Format detection and parsing are handled by specialized format registries (notably SafeTensors), with a uniform interface into weights via `TensorStore`. Remote storage integration via the virtual file system (VFS) layer allows seamless loading from various cloud storage backends and protocol schemes.

Together, this design enables scalable and efficient model loading that supports large-scale AI models with complex partitioning and deployment needs.

For format details and VFS internals, proceed to the dedicated child pages in this section.

---

Sources:  
[zml/io.zig:26-81](), [zml/io.zig:103-160](), [zml/io.zig:163-171](), [zml/safetensors.zig:22-65](), [examples/mnist/mnist.zig:20-56, 87-117](), [examples/io/main.zig:31-55, 159-170](), [zml/mem.zig:17-36](), [zml/io/vfs.zig:8-53]()

---

# Page: Virtual File System (vfs)

# Virtual File System (vfs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [tools/zls.sh](tools/zls.sh)
- [vfs/BUILD.bazel](vfs/BUILD.bazel)
- [vfs/base.zig](vfs/base.zig)
- [vfs/file.zig](vfs/file.zig)
- [vfs/gcs.zig](vfs/gcs.zig)
- [vfs/hf.zig](vfs/hf.zig)
- [vfs/http.zig](vfs/http.zig)
- [vfs/parallel_read.zig](vfs/parallel_read.zig)
- [vfs/s3.zig](vfs/s3.zig)
- [vfs/vfs.zig](vfs/vfs.zig)
- [zml/safetensors.zig](zml/safetensors.zig)

</details>



The Virtual File System (vfs) layer in ZML provides a unified abstraction over diverse storage backends and protocols, enabling seamless access to local files, HTTP(S) resources, and remote object stores like Hugging Face (hf), Amazon S3 (s3), and Google Cloud Storage (gs). This abstraction enables transparent scheme-based routing, concurrent parallel reads, and efficient streaming of large model weights into the tensor loading subsystem (`TensorStore`).

This document presents a detailed technical overview of the vfs implementation, covering scheme registration, the parallel reading mechanism (`parallel_read`), and how remote model weights are streamed to `TensorStore` for efficient model loading.

---

## 1. Overview and Architecture

The primary role of the vfs layer is to abstract file-like I/O operations over multiple schemes or protocols, allowing client code to open URIs of form `<scheme>://<path>` without needing to care about the underlying transport mechanism.

Supported schemes include:
- `file` for local file system access,
- `http` and `https` for HTTP(S) GET requests,
- `hf` for Hugging Face model hosting,
- `s3` for Amazon S3 storage,
- `gs` for Google Cloud Storage.

The core vfs object holds a map of scheme strings to backend I/O implementations (`std.Io`), and dispatches open/read/etc. operations accordingly.

Typical usage steps:
1. Instantiate backend-specific vfs objects (e.g. `vfs.File`, `vfs.HTTP`, `vfs.HF`, `vfs.S3`, `vfs.GCS`).
2. Register each backend with the main `vfs.VFS` instance, associating each scheme to its backend.
3. Perform file/directory and streaming I/O operations via the unified `vfs.VFS` interface.

This is exemplified in the `examples/io/main.zig` sample, showing registration and commands like `cat`, `ls`, `stat`, and loading weights.

### Key Components

- **`vfs.VFS`**: Main VFS manager that holds mappings from scheme names to backend I/O handlers.
- **Scheme-specific backends** (`vfs.file.File`, `vfs.http.HTTP`, `vfs.hf.HF`, `vfs.s3.S3`, `vfs.gcs.GCS`): Implement the `std.Io` interface to provide remote or local file semantics.
- **`parallel_read`**: A generic concurrent worker pool mechanism for efficient downloading of file chunks.
- **`TensorStore` integration (in loader code)**: Uses VFS to stream tensor data from remote backends into memory or buffers, enabling model loading without full download first.

---

## 2. Scheme Registration and Dispatch (`vfs/vfs.zig`)

`vfs.VFS` acts as a registry and dispatcher of file system backends by scheme string.

### Initialization and Registration

- `vfs.VFS.init(allocator, base_io)` creates a new VFS instance.
- Backends are registered using `vfs.VFS.register(scheme, backend_io)`, mapping scheme strings (e.g., `"file"`, `"https"`, `"hf"`) to concrete `std.Io` implementations.
- The registry uses a thread-safe hashmap keyed on scheme strings.
- The root directory handle (for local cwd) and standard input/output handles are initialized internally.

### Path Resolution and Backend Lookup

- When performing operations, vfs parses paths: if the path contains a scheme prefix matching a registered scheme (e.g., `hf://repo/model`), it selects that backend.
- For relative paths or those without a scheme, it defaults to the base I/O (typically local `file` system).
- Example: `hf://` scheme is dispatched to Hugging Face backend.

### I/O Method Forwarding

- VFS implements the `std.Io` interface by forwarding calls (open, read, stat, etc.) to the appropriate registered backend based on scheme matching.
- Locking (`mutex`) is used in registration and handle management to ensure concurrency safety.
- File and directory handles are managed internally along with their backend association.

The following diagram illustrates the VFS scheme registration and dispatch architecture:

```mermaid
flowchart TD
    NATURAL["Natural Language Space"] -->|User requests URI| VFS["vfs.VFS"]
    VFS -->|Lookup scheme| BackendMap["scheme -> std.Io Backends"]
    BackendMap -- "file" --> FileFS["vfs.file.File"]
    BackendMap -- "http" / "https" --> HTTPFS["vfs.http.HTTP"]
    BackendMap -- "hf" --> HFFS["vfs.hf.HF"]
    BackendMap -- "s3" --> S3FS["vfs.s3.S3"]
    BackendMap -- "gs" --> GCSFS["vfs.gcs.GCS"]
    VFS -- "forward I/O" --> SelectedBackend["Selected Backend: std.Io"]

    style FileFS fill:none,stroke-width:0
    style HTTPFS fill:none,stroke-width:0
    style HFFS fill:none,stroke-width:0
    style S3FS fill:none,stroke-width:0
    style GCSFS fill:none,stroke-width:0
```

Sources: `vfs/vfs.zig:1-181`(), `examples/io/main.zig:19-60`()

---

## 3. Parallel Reading of Remote Files (`vfs/parallel_read.zig`)

Downloading large remote files efficiently is a key feature, for which the vfs layer leverages `parallel_read`.

### Design Goals

- Perform HTTP range requests concurrently over multiple chunks of a remote file.
- Handle retries with exponential backoff on transient errors.
- Aggregate downloaded chunks into pre-allocated memory buffers matching tensor offset layouts.
- Provide generic parallelism logic independent of specific backends.

### Key Concepts and Data Structures

- **`InitOpts`**: Configuration specifying chunk size, number of workers, queue capacity, retry limits, and delay timings.
- **`BatchState`**: Tracks the number of pending chunks and error state for a batch.
- **`Pool(Job)`**: A generic worker pool type parameterized with a `Job` struct describing a chunk download task.
- **`Job`**: Holds metadata about the chunk, its file offset, destination buffers, and reference back to the batch.

### Workflow

1. The client prepares a batch of jobs covering the entire file (`file_size`) split into chunks.
2. Jobs are enqueued into the pool's job queue.
3. Worker coroutines in `Pool` concurrently dequeue jobs and perform HTTP range GETs.
4. `perform()` method on `Job` issues the HTTP request with appropriate range headers and authorization.
5. On success, downloaded data is streamed directly into the provided buffers.
6. In case of recoverable failures, jobs are retried with increasing delays.
7. When all chunks complete, the batch signals completion.

This design enables high throughput when downloading large model weight files from HTTP-based backends (`hf`, `s3`, `gs`).

---

## 4. Backends Implementation Details

### 4.1 File Backend (`vfs/file.zig`)

- Implements pure local filesystem access using `std.Io.Dir` and `std.Io.File`.
- Supports optional direct I/O for aligned reads to optimize large sequential accesses.
- Maintains handle pools and synchronizes between buffered and direct I/O handles.
- Implements all standard file and directory operations.
- Optimized for large file reads with aligned buffers for zero-copy or DMA-based transfers.

### 4.2 HTTP Backend (`vfs/http.zig`)

- Implements basic HTTP/HTTPS transport using `std.http.Client`.
- Supports range GET with retries on transient network errors.
- Used as the base component for other HTTP-based backends like Hugging Face, S3, and GCS.

### 4.3 Hugging Face Backend (`vfs/hf.zig`)

- Extends HTTP backend with Hugging Face authentication and API logic.
- Supports querying Hugging Face API for model metadata, LFS (Large File Storage) pointer resolution.
- Uses `parallel_read` and a worker pool to fetch model weights in parallel HTTP requests with range headers.
- Manages authentication tokens and rate limiting gracefully.
- Provides JSON API parsing for directory tree listing.

### 4.4 Amazon S3 Backend (`vfs/s3.zig`)

- Implements S3 access with AWS Signature Version 4-based request signing.
- Supports concurrent range GET chunk downloads with retry logic via `parallel_read`.
- Uses standard HTTP client but injects auth headers per request.
- Supports automatic region and credential detection or environment-configured credentials.
- Error and retry handling includes transient network and HTTP errors.

### 4.5 Google Cloud Storage Backend (`vfs/gcs.zig`)

- Similar to S3 but uses Google OAuth credentials and token refresh.
- Detects GCP environment for metadata server usage.
- Implements signed requests for OAuth2 token-based authentication.
- Uses `parallel_read` to download file chunks concurrently.
- Handles rate limits and exponential backoff.

---

## 5. Streaming Remote Model Weights into TensorStore

`TensorStore` is responsible for model weight tensor loading from storage into memory.

### Integration with VFS and Parallel Read

- When loading tensors, `TensorStore` uses the registered vfs backend instance to open a remote file.
- To avoid monolithic downloads, large tensor parts are loaded via `parallel_read` abstraction:
  - The tensor's byte ranges are split into fixed-size chunks (e.g., 16 MiB).
  - The chunk requests are dispatched concurrently to the backend.
- Data is streamed directly into memory buffers allocated for the tensor, respecting alignment and offset requirements.
- This streaming is managed through the `TensorReader` interface, which wraps around the vfs `File.Reader` abstraction.
- `parallel_read` batch jobs call the backend's HTTP client with the appropriate range headers.
- Error handling, retries, and backoff ensure robustness during model weight streaming.

This design allows scalable, high-throughput model loading from remote sources, reducing wait times and memory footprint by streaming only requested chunks.

The diagram below illustrates this flow from user invoking weight load to concurrent parallel chunk downloads:

```mermaid
sequenceDiagram
    actor User as "Loader/TensorStore"
    participant VFS as "vfs.VFS"
    participant Backend as "Scheme Backend (HF, S3, GS, etc.)"
    participant Pool as "parallel_read.Pool"
    participant HTTP as "std.http.Client"

    User->>VFS: Request open tensor weight file URI
    VFS->>Backend: Dispatch open/read requests
    User->>Pool: Submit chunk download jobs
    Pool->>Backend: Range GET requests (parallel)
    Backend->>HTTP: HTTP GET with Range headers + Auth
    HTTP-->>Backend: HTTP Response chunk
    Backend-->>Pool: Feed chunk data to buffer
    Pool-->>User: Signals batch completion
    User->>TensorStore: Assemble tensor data from chunks
```

Sources: `vfs/parallel_read.zig:1-153`(), `vfs/hf.zig:1-156`(), `vfs/s3.zig:1-186`(), `vfs/gcs.zig:1-180`(), `zml/safetensors.zig:82-197`(), `examples/io/main.zig:32-60`()

---

## 6. Code Entities Reference

| Concept                         | Code Entity / Function                                   | File & Lines                      |
|--------------------------------|---------------------------------------------------------|----------------------------------|
| VFS core structure              | `VFS` struct                                            | `vfs/vfs.zig:16-91`              |
| Scheme backend registration    | `VFS.register()`                                        | `vfs/vfs.zig:50-55`              |
| Handle management              | `openHandle()`, `closeHandle()`                         | `vfs/vfs.zig:93-110`, `vfs/file.zig:130-145` |
| Parallel read pool             | `parallel_read.Pool(Job)`                               | `vfs/parallel_read.zig:55-153`   |
| Parallel read batch and jobs  | `BatchState`, `Job.perform()`                           | `vfs/parallel_read.zig:23-153`, `vfs/hf.zig:10-157`, `vfs/s3.zig:143-186` |
| HTTP request with Range header | `Job.perform()`                                          | `vfs/hf.zig:27-155`, `vfs/s3.zig:161-185`, `vfs/gcs.zig:136-180` |
| Tensor file streaming          | `TensorReader` struct                                    | `zml/safetensors.zig:67-197`     |
| Usage example (CLI playground) | `examples/io/main.zig:main`                              | `examples/io/main.zig:19-171`    |

---

## Summary

The ZML vfs layer presents a modular, extensible virtual file system abstraction for multiple remote/local file access schemes. Its key strengths include:

- **Scheme registration and dispatching** to route URIs transparently.
- **Robust concurrency** via the `parallel_read` worker pool to download large files efficiently.
- **Backend authentications**, such as AWS SigV4, OAuth, and Hugging Face tokens.
- **Streaming integration** with the `TensorStore` loader to incrementally fetch and assemble large model tensors remotely.
- **Consistent and thread-safe handle management** for scalable high performance in concurrent environments.

This architecture enables ZML to transparently load large pre-trained models over HTTP(S) or cloud object storage sources with minimal latency and resource overhead.

---

# Diagrams Summary

### Diagram 1: VFS Scheme Registration and Dispatch

```mermaid
flowchart TD
    NATURAL["User request: open URI"] --> VFS["vfs.VFS"]
    VFS -->|Lookup scheme| Backends["Registered backend std.Io per scheme"]
    Backends -- "file" --> FileBackend["vfs.file.File"]
    Backends -- "hf" --> HFBackend["vfs.hf.HF"]
    Backends -- "s3" --> S3Backend["vfs.s3.S3"]
    Backends -- "gs" --> GCSBackend["vfs.gcs.GCS"]
    Backends -- "https" --> HTTPBackend["vfs.http.HTTP"]
    VFS -->|Forward operations| SelectedBackend["Selected std.Io Backend"]
```

### Diagram 2: Remote Model Weight Streaming Flow

```mermaid
sequenceDiagram
    actor Loader as "TensorStore/Loader"
    participant VFS as "vfs.VFS"
    participant Backend as "Backend (hf/s3/gs)"
    participant Pool as "parallel_read.Pool"
    participant HTTP as "std.http.Client"

    Loader->>VFS: Open Remote Tensor File URI
    VFS->>Backend: Dispatch Open/Read Calls
    Loader->>Pool: Submit Parallel Chunk Jobs
    Pool->>Backend: HTTP Range GET Requests Concurrently
    Backend->>HTTP: Send HTTP Requests (with Auth)
    HTTP-->>Backend: Receive Data Chunks
    Backend-->>Pool: Write chunks to Buffers
    Pool-->>Loader: Notify Completion
    Loader->>TensorStore: Construct Tensor from Chunks
```

---

Sources summary:
- `vfs/vfs.zig:1-181`()
- `vfs/parallel_read.zig:1-153`()
- `vfs/hf.zig:1-156`()
- `vfs/s3.zig:1-186`()
- `vfs/gcs.zig:1-180`()
- `vfs/file.zig:1-194`()
- `zml/safetensors.zig:67-197`()
- `examples/io/main.zig:19-171`()

---

# Page: SafeTensors and Other Formats

# SafeTensors and Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [tools/zls.sh](tools/zls.sh)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/safetensors.zig](zml/safetensors.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



## Purpose and Scope

This document details ZML's support for loading and handling model weight formats, with emphasis on the **SafeTensors** format and the surrounding loading infrastructure. It explains the mechanisms for parsing SafeTensors indexes, reading tensor data, managing metadata, and the integration of other formats. The goal is to provide a comprehensive technical understanding of how model weights from various formats are ingested and made available as in-memory tensors, ready for use in inference or further compilation.

The section pertains to the leaf page "4.2.2" in the larger model development documentation hierarchy. For context on model creation and execution, see [Section 4.1 Creating Models](4.1) and [Section 4.3 Model Compilation and Execution](4.3).

---

## Supported File Formats in ZML

ZML currently supports several formats for model weights, each integrated via dedicated parsing and loading logic:

| Format              | Extension(s)            | Implementation Module       | Description                                   |
|---------------------|------------------------|-----------------------------|-----------------------------------------------|
| **SafeTensors**     | `.safetensors`          | `zml/safetensors.zig`       | Single-file binary format with JSON header indexing multiple tensors safely. |
| **SafeTensors Index** | `.safetensors.index.json` | `zml/safetensors.zig`       | Multi-file, sharded format with JSON index mapping multiple tensor files.     |
| **GGUF (Planned)**  | `.gguf`                  | `zml/io.zig`                 | GGML Unified Format, with partial or planned support.                        |
| **NeMo Archives**   | `.nemo`                  | `zml/io.zig`                 | NVIDIA NeMo archive format (often YAML + SafeTensors).                       |

The format detection and registry construction process centers on the `fetchRegistry` function in `zml/safetensors.zig`. It identifies the type by file extension and dispatches to the corresponding parsing routine, ultimately producing a `TensorRegistry` which catalogs all tensors in the model.

### Format Detection and Registry Construction

```mermaid
graph TB
    Input["safetensors.fetchRegistry()<br/>[zml/safetensors.zig]"]
    
    Detect["resolveFiletype()<br/>[zml/safetensors.zig]"]
    Single["parseSafetensors()<br/>[zml/safetensors.zig]"]
    Sharded["parseSafetensorsIndex()<br/>[zml/safetensors.zig]"]
    
    Input --> Detect
    Detect -->|".safetensors"| Single
    Detect -->|".index.json"| Sharded
    
    Single --> Registry["TensorRegistry<br/>[zml/safetensors.zig]"]
    Sharded --> Registry
    Registry --> Store["TensorStore<br/>[zml/io.zig]"]
```

Sources: `[zml/safetensors.zig:22-64]()`, `[zml/io.zig:26-47]()`

---

## SafeTensors Format and Implementation

SafeTensors is the primary format due to its safety guarantees, zero-copy potential, and wide adoption. ZML's implementation focuses on efficient parsing, aligned streaming from disk, and seamless integration with the system's abstract TensorStore.

### TensorRegistry

The `TensorRegistry` is a central data structure that holds metadata (name, shape, dtype, file offset, file URI) for all tensors discovered in the model files or index. It supports both single-file (classic `.safetensors`) and multi-file sharded (index-based) formats.

- Tensors are stored as `safetensors.Tensor` structures, each containing:
  - `DataType`: The datatype of tensor elements.
  - `Shape`: The shape as an array of dimensions.
  - `offset`: Byte offset inside the file for the tensor data.
  - `file_uri`: The name or path of the data file.

### TensorReader

To read tensor data efficiently, `TensorReader` handles files with mmap-like access and supports alignment-aware reading, crucial for DMA and hardware acceleration.

- `TensorReader.init` opens the data file, seeks to the tensor's byte offset, and calculates padding if alignment constraints exist.
- The reader provides an `interface` exposing two modes:
  - Unaligned streaming (`stream`, `discard`).
  - Aligned streaming (`streamAligned`, `discardAligned`), which ensures that data blocks read are correctly aligned both on disk and in memory buffers.

The alignment handling uses byte offset adjustments and writer buffer manipulation to maintain required buffer boundaries, minimizing overhead and CPU underutilization.

```mermaid
graph LR
    TensorReader_Init["TensorReader.init() Opens file, seeks offset, calculates padding<br/>[zml/safetensors.zig:82-125]"]
    StreamAligned["streamAligned() Reads with alignment<br/>[zml/safetensors.zig:159-207]"]
    Stream["stream() Reads without alignment"]

    TensorReader_Init --> StreamAligned
    TensorReader_Init --> Stream
```

Sources: `[zml/safetensors.zig:66-125]()`, `[zml/safetensors.zig:159-207]()`

---

## TensorStore: Unified Weight Access Abstraction

The `TensorStore` in `zml/io.zig` is the principal interface for users and other subsystems to access model weights by name or ID.

- It wraps a `TensorRegistry` and manages mappings from tensor IDs to sources, allowing for multiple backing tensors per logical weight.
- Uses an arena allocator to duplicate and manage tensor descriptors ensuring lifetime safety.
- Supports explicit association of tensors to memory kinds (default, host pinned, etc.).

### View and Prefixing Hierarchy

To support hierarchical model naming (e.g., `layer1.attention.weight`), the `TensorStore.View` struct provides scoped, prefix-based views:

- `withPrefix(prefix)` - narrows the tensor namespace by appending a prefix.
- `withLayer(index)` - helper to scope tensors under numeric-layered keys.
- `parent()` and `root()` - traverse view scopes upward and to the root.

### Creating Tensors in TensorStore

`View.maybeCreateTensor()` attempts to instantiate a `zml.Tensor` from the store using a subkey, plus dimension tags and sharding directives. If the tensor is found, it calls format-specific readers under the hood to load or map the tensor data.

### Flow: From Model Path and Weight Name to Live Tensor

```mermaid
graph TB
    subgraph "Natural Language Space"
        ModelPath["'path/to/model'"]
        WeightName["'layers.0.weight'"]
        DType["'F16'"]
    end

    subgraph "Code Entity Space"
        TR["safetensors.TensorRegistry<br/>[zml/safetensors.zig]"]
        TS["io.TensorStore<br/>[zml/io.zig]"]
        View["io.TensorStore.View<br/>[zml/io.zig]"]
        Tensor["zml.Tensor<br/>[zml/tensor.zig]"]
    end

    ModelPath --> TR
    TR --> TS
    TS --> View
    WeightName --> View
    View -->|"maybeCreateTensor() / createTensor()"| Tensor
    DType --> Tensor
```

Sources: `[zml/io.zig:26-40]()`, `[zml/io.zig:63-91]()`, `[zml/io.zig:169-179]()`

---

## Integration with the Virtual File System (VFS)

ZML employs a Virtual File System abstraction to uniformly handle different model storage backends:

- Allows transparent access to local files, HTTP(S), HuggingFace Hub repositories, S3 buckets, and Google Cloud Storage.
- The VFS handlers (e.g., `VFS.File`, `VFS.HTTP`, `VFS.HF`, `VFS.S3`) register themselves to handle URI schemes and provide async streaming capabilities.
- This abstraction enhances modularity and enables straightforward remote model weight streaming.

Example VFS registration and usage occurs in `examples/io/main.zig`, demonstrating protocols for:

- `file`: local filesystem.
- `https`: HTTPS remote files.
- `hf`: HuggingFace Hub model repository streaming.

### Memory and DMA Allocators

Loading weights from disk or remote sources into device-ready memory involves different DMA-capable allocators:

- `DmaMapAllocator` maps host memory for CUDA platforms, using `pjrt_client.dmaMap`.
- `UninitializedBufferAllocator` creates zero-copy PJRT buffers for TPU and OneAPI backends.

These allocators ensure the loaded tensors are optimally placed in memory suitable for the target accelerator without superfluous copies.

Sources: `[zml/io.zig:5,26-33]()`, `[examples/io/main.zig:31-55]()`, `[zml/mem.zig:17-60]()`, `[zml/mem.zig:121-180]()`

---

## Sharding and Partitioning of Weights on Load

ZML supports sharding models across multiple devices, and the TensorStore integrates with this system to apply partitioning rules at tensor creation time.

- Sharding abstractions (`Sharding`, `Partitioning`) define how tensors are split over axes and devices.
- The `TensorStore.View.maybeCreateTensorInternal` applies a `Partitioning` strategy (e.g., replicated, sharded across devices).
- This axis-based sharding ensures that tensors loaded are consistent with the compiled computation partitioning and physical mesh.

### Sharding Resolution and Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Mesh["Device Mesh (e.g. 2x4 GPU grid)"]
        Axis["Logical Axis (e.g. 'hidden')"]
    end

    subgraph "Code Entity Space"
        SD["Sharding [zml/Sharding.zig]"]
        PT["Partitioning [zml/Sharding.zig]"]
        TSV["TensorStore.View [zml/io.zig]"]
        ResTensor["zml.Tensor"]
    end

    Mesh --> SD
    Axis --> SD
    SD --> PT
    PT --> TSV
    TSV -->|"applyPartitioning()"| ResTensor
```

Sources: `[zml/Sharding.zig:57-77]()`, `[zml/io.zig:161-179]()`, `[examples/sharding/main.zig:194-197]()`

---

## Format-Specific Parsing and TensorStore Population

- SafeTensors and SafeTensors Index formats are parsed by `parseSafetensors` and `parseSafetensorsIndex` respectively, which populate the `TensorRegistry`.
- The `TensorStore` leverages this registry to map tensor keys and IDs to retrieval metadata, instantiating `TensorReader`s on-demand for reading raw data.
- Other formats such as GGUF or NeMo, while supported by the general loader framework, may have custom parsing logic integrated into loaders in `zml/io.zig` or external tools.

Loading large models involves asynchronous I/O and memory mapping, ensuring efficient parallel loading and minimal runtime overhead.

---

## Example: `examples/io/main.zig` Utility

The `examples/io/main.zig` program demonstrates the capabilities and usage of the model loading stack:

- Commands to browse VFS repositories (`ls`, `tree`, `cat`).
- Inspect SafeTensors contents (`safetensors` command) by parsing tensor metadata and printing structured trees.
- Benchmark and test full model loading (`load` command) that connects the registry, TensorStore, platform selection, and memory loading.

This example is a practical reference for the end-to-end flow of loading weights in different formats.

Sources: `[examples/io/main.zig:19-170]()`

---

# Summary

ZML provides robust support for SafeTensors and related model weight formats through a layered architecture:

- Format detection and parsing yield a `TensorRegistry` of tensor metadata.
- `TensorStore` wraps the registry, enables hierarchical namespace views, and lazily instantiates `TensorReader`s that perform aligned streaming.
- VFS abstractions enable uniform access to local and remote model weight sources.
- Memory allocators optimize for device-specific requirements (CUDA, TPU, etc.).
- Sharding integration ensures loaded weights fit distributed execution topologies.

This design enables safe, fast, zero-copy model loading, critical to high-performance AI inference workflows.

# References

- `zml/safetensors.zig` [22-64, 66-125, 159-207]()
- `zml/io.zig` [26-51, 63-93, 169-179]()
- `zml/Sharding.zig` [57-77]()
- `examples/io/main.zig` [19-170]()
- `zml/mem.zig` [17-60, 121-180]()
- `examples/sharding/main.zig` [194-197]()

---

# Page: Model Compilation and Execution

# Model Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [zml/Compiler.zig](zml/Compiler.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



## Purpose and Scope

This page provides a thorough technical explanation of the complete workflow in ZML from defining a model’s structure, compiling it into an optimized executable through the MLIR and PJRT layers, to running the executable with actual input data. It explains the key classes, data flows, and APIs used in compiling models or functions and their execution, including memory optimizations such as buffer donation.

The content is intended for developers and engineers integrating or extending ZML with end-to-end model compilation and execution knowledge.

---

## Compilation and Execution Overview

The ZML compilation and execution pipeline is designed to separate the stages of *compilation* and *execution* in order to optimize repeated inference calls on the same compiled artifact. The key stages transform a model and a forward function into a `zml.Exe` which can be executed multiple times with different inputs.

### End-to-End Workflow Diagram

```mermaid
flowchart TB
  subgraph "Model Definition"
    ModelStruct["Model Struct (e.g. Mnist)"]
    ShapeInfo["Shape information (zml.Shape)"]
  end

  subgraph "Compilation Phase"
    CompileCall["zml.module.compile()"]
    CompCtx["CompilationContext (zml.Compiler)"]
    EmitMLIR["emitMlir() - MLIR Generation"]
    MLIRModule["mlir.Module (StableHLO)"]
    PJRTCompilation["pjrt.Client.compile()"]
    LoadedExe["pjrt.LoadedExecutable"]
    ExeWrapper["zml.Exe wrapper"]
  end

  subgraph "Execution Phase"
    Inputs["Input Buffers (zml.Buffer)"]
    ArgsObj["exe.args() - Arguments binding"]
    ResultsObj["exe.results() - Prepare outputs"]
    ExecutionCall["exe.call() - Execute PJRT"]
    PJRTExec["PJRT_Executable_Execute"]
    Outputs["Output Buffers (zml.Buffer)"]
  end

  ModelStruct --> CompileCall
  ShapeInfo --> CompileCall
  CompileCall --> CompCtx
  CompCtx --> EmitMLIR
  EmitMLIR --> MLIRModule
  MLIRModule --> PJRTCompilation
  PJRTCompilation --> LoadedExe
  LoadedExe --> ExeWrapper

  ExeWrapper --> ArgsObj
  ExeWrapper --> ResultsObj

  Inputs --> ArgsObj
  ArgsObj --> ExecutionCall
  ResultsObj --> ExecutionCall
  ExecutionCall --> PJRTExec
  PJRTExec --> ResultsObj
  ResultsObj --> Outputs
```

**Sources:** [zml/zml.zig:60-71](), [zml/exe.zig:16-79](), [examples/mnist/mnist.zig:95-148]()

---

## Detailed Compilation Flow

### Compilation Entry Points

- **`zml.module.compile`**  
  *Signature:*
  ```zig
  pub fn compile(
      allocator: std.mem.Allocator,
      io: std.Io,
      comptime func: anytype,
      args: std.meta.ArgsTuple(@TypeOf(func)),
      platform: *const Platform,
      opts: Compiler.Options,
  ) !Exe
  ```
  
  This function initializes a `CompilationContext` (`zml.Compiler`), sets up MLIR dialects and passes, and traces the Zig function invoking MLIR operations. It produces an MLIR `Module` representing the computation in the StableHLO dialect. After applying optimization passes (canonicalize, common subexpression elimination, etc), the MLIR is compiled to an optimized PJRT executable targeting specified hardware via the PJRT client. The output is wrapped in a `zml.Exe` for the user to run.

- **`Platform.compile`**  
  A convenience method that calls `zml.module.compile` with platform-specific settings.  
  *Example usage:*
  ```zig
  const exe = try platform.compile(allocator, io, mnist_model, .forward, .{input}, .{});
  ```
  
**Sources:** [zml/Compiler.zig:134-189](), [examples/mnist/mnist.zig:95-106]()

---

### CompilationContext (`zml.Compiler`)

- Manages the MLIR environment and state.
- Holds the dialect registry, MLIR context, pass manager, module, platform reference, and sharding/partitioning info.
- Manages stack-allocated compilation scopes (`Scope`), each wrapping an MLIR `Block` and tracking tensor-to-argument mappings, buffer donations, and memory kind preferences.
- Provides helpers to:
  - Map ZML tensors to MLIR block arguments.
  - Register buffer donations that allow input buffers to be reused in outputs.
  - Set output tensor memory placement hints.

```mermaid
classDiagram
    class CompilationContext {
        +allocator: Allocator
        +mlir_ctx: mlir.Context
        +module: mlir.Module
        +platform: Platform
        +partitioning: Sharding.Partitioning
        +scopes: Stack<Scope>
        +compile()
    }
    class Scope {
        +block: mlir.Block
        +id_to_argument: Map<Tensor.Id, mlir.Value>
        +id_to_donation: Map<Tensor.Id, Donation>
        +id_to_memory: Map<Tensor.Id, Memory.Kind>
        +registerTensorAsBlockArgument()
    }
    CompilationContext *-- Scope
```

**Sources:** [zml/Compiler.zig:26-132]()

---

### MLIR Generation and Tracing

- The compilation process runs the user-defined function while intercepting tensor operations (`zml.Tensor` API calls).
- Each operation translates to an equivalent MLIR dialect operation; these are emitted into the current active block of the MLIR module.
- Input parameters are represented as MLIR block arguments.
- Output tensors are converted to MLIR return values.
- Uses dialects registered in `mlir.DialectRegistry`, including `stablehlo` and others relevant for the target.
- After construction, the MLIR module undergoes standard optimization passes and optional backend-specific transformations before PJRT compilation.

**Sources:** [zml/Compiler.zig:55-149](), [zml/tensor.zig:150-187](), [examples/mnist/mnist.zig:27-30]()

---

## Execution and Runtime API

Once the `zml.Exe` object exists, it can be run multiple times with different inputs.

### Preparing Arguments and Results

- **Arguments (`Exe.Arguments`):** Holds device buffers corresponding to the input tensors of the executable.
- **Results (`Exe.Results`):** Holds device buffers for output tensors; supports asynchronous data readiness.

```zig
var args = try exe.args(allocator);
var results = try exe.results(allocator);

args.set(.{ input_buffer });  // bind input buffers
exe.call(args, &results);     // launch execution

var output: zml.Buffer = results.get(zml.Buffer);  // retrieve outputs
```

### Execution

- `exe.call(args, &results)` triggers the PJRT backend to asynchronously launch the execution.
- The actual hardware computation runs on the accelerator devices.
- Results can be awaited for readiness (`buffer.await(io)`).

---

### Buffer Donation and Memory Optimization

- Buffer donation means the input buffers can be *donated* to the executable for use as output buffers, allowing in-place updates and zero-copy reuse.
- Donation is tracked per tensor ID within the compilation scope.
- Output tensors can be forced to reside in certain memory kinds (e.g., host pinned memory) by setting memory attributes during compilation.
- Memory kind placement is represented in MLIR by `_xla_buffer_placement` string attributes.

```zig
// Example: Set output buffer memory placement attribute internally during compilation
const frontend_attributes = mlir.DictAttr.create(ctx.mlir_ctx, &.{
    .named(
        ctx.mlir_ctx,
        "_xla_buffer_placement",
        mlir.StringAttr.create(ctx.mlir_ctx, ctx.platform.memoryKind(kind)),
    ),
});
```

**Sources:** [zml/Compiler.zig:101-132](), [zml/tensor.zig:189-203](), [zml/platform.zig:91-103]()

---

## Bridging High-Level Model to Execution: Code Entities

```mermaid
graph TB

UserModel["Model definition\n(ex: Mnist forward function)"]
TensorStore["io.TensorStore (weights metadata)"]

subgraph Compilation
  CompilerCtx["zml.Compiler (CompilationContext)"]
  MLIRModule["mlir.Module (StableHLO)"]
  PJRTClient["pjrt.Client"]
  LoadedExec["pjrt.LoadedExecutable"]
  ExeWrap["zml.Exe"]
end

subgraph Execution
  ExeArgs["Exe.Arguments"]
  ExeResults["Exe.Results"]
  PJRTExecute["PJRT_Executable_Execute"]
  DeviceBuffers["Device Buffers (zml.Buffer shards)"]
end

UserModel --> CompilerCtx
TensorStore --> UserModel
CompilerCtx --> MLIRModule
MLIRModule --> PJRTClient
PJRTClient --> LoadedExec
LoadedExec --> ExeWrap

ExeWrap --> ExeArgs
ExeWrap --> ExeResults

ExeArgs --> PJRTExecute
ExeResults --> PJRTExecute
PJRTExecute --> DeviceBuffers
DeviceBuffers --> ExeResults
ExeResults --> UserModel
```

**Sources:** [examples/mnist/mnist.zig:90-148](), [zml/Compiler.zig:134-189](), [zml/exe.zig:16-79](), [zml/pjrtx.zig:10-46]()

---

## Example Usage Snippet (Mnist Inference)

Illustrates the typical flow of compiling a model, loading weights, preparing buffers, and running inference.

```zig
const platform = try zml.Platform.auto(allocator, io, .{});
defer platform.deinit(allocator, io);

const mnist_model = Mnist.init(store.view());

// Compile the forward function of the model
const exe = try platform.compile(allocator, io, mnist_model, .forward, .{input}, .{});
defer exe.deinit();

// Load weight buffers asynchronously
const buffers = try mnist_model.load(allocator, io, platform, &store);
defer Mnist.unloadBuffers(&buffers);

// Prepare arguments/results for execution
var args = try exe.args(allocator);
defer args.deinit(allocator);
var results = try exe.results(allocator);
defer results.deinit(allocator);

// Bind inputs including model weights and input tensor buffer
args.set(.{ buffers, input_buffer });

// Run the executable and collect output
exe.call(args, &results);
var output = results.get(zml.Buffer);
defer output.deinit();
```

**Sources:** [examples/mnist/mnist.zig:95-148]()

---

## Performance and Concurrency Notes

- Compilation runs MLIR passes like canonicalization and CSE to optimize the intermediate representation before PJRT compilation.
- Weight loading (`zml.io.Loader`) can asynchronously stream weights during or parallel to compilation.
- Execution is asynchronous; users can overlap data transfers, kernel execution, and host processing.
  
**Sources:** [zml/Compiler.zig:114-125](), [examples/mnist/mnist.zig:49-54](), [examples/mnist/mnist.zig:105-116]()

---

# Summary

This page detailed the implementation and usage of the ZML model compilation and execution system, clarifying:

- The `CompilationContext` that emits MLIR representations of user models/functions.
- How the compiled StableHLO MLIR is lowered to a PJRT executable for a target platform.
- The `zml.Exe`, `Arguments`, and `Results` structures managing input/output buffers.
- Memory optimization strategies including buffer donation and memory placement.
- Practical usage with example code referencing the Mnist demo.

Understanding these mechanisms facilitates extending or customizing ZML for novel hardware backends or complex model compilation workflows.

---

**Sources:**

- [zml/Compiler.zig:1-194]()
- [zml/exe.zig:1-182]()
- [examples/mnist/mnist.zig:90-148]()
- [zml/zml.zig:56-72]()
- [zml/io.zig:20-178]()
- [zml/tensor.zig:140-203]()

---

# Page: Testing Models

# Testing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/runs-on.yml](.github/runs-on.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [bin/zml-smi/BUILD.bazel](bin/zml-smi/BUILD.bazel)
- [examples/benchmark/BUILD.bazel](examples/benchmark/BUILD.bazel)
- [examples/mnist/BUILD.bazel](examples/mnist/BUILD.bazel)
- [stdx/flags.zig](stdx/flags.zig)
- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



This page documents ZML's testing infrastructure designed to validate model implementations, tensor operations, and neural network layers. It explains the utilities for comparing numerical outputs, utilities for compiling and executing test functions, and verifying neural network layers against reference activations.

For instructions on model creation, see [4.1](). For model compilation and execution, see [4.3](). For loading pre-trained model weights, see [4.2]().

---

## Overview

The testing utilities reside mainly in `zml/testing.zig`. They provide foundational building blocks for model correctness verification by:

- Initializing a hardware platform for tests, automatically selecting backend accelerators.
- Comparing floating-point tensors with configurable absolute and relative tolerances.
- Utilities for invoking test functions, compiling on demand, and validating outputs.
- Integrations with the neural network layer implementations in `zml.nn` for functional correctness.

### Key Functions & Concepts

| Symbol                         | Description                                                      |
|-------------------------------|------------------------------------------------------------------|
| `zml.testing.env()`            | Initializes and returns a shared testing `Platform`.             |
| `zml.testing.expectClose()`    | Compares two tensors element-wise with approximate numeric checks.|
| `zml.testing.autoCall()`       | Helper to compile and invoke a test function with buffers.       |
| `zml.testing.approxEq()`       | Helper for approximate floating-point equality with tolerance.   |

These utilities are crucial for writing reliable tests in ZML's codebase and ensuring numerical accuracy across hardware backends.

**Sources:** [zml/testing.zig:1-35](), [zml/testing.zig:53-127](), [zml/testing.zig:38-44]()

---

## Test Workflow

The typical test workflow in ZML involves setting up a test platform, preparing inputs, compiling the test function, executing on the target device, and validating the output numerically. This process supports both CPU and accelerator backends seamlessly.

```mermaid
graph TB
  subgraph "Test Setup"
    ENV["zml.testing.env()"]
    PLATFORM["zml.Platform.auto initialization"]
    ENV --> PLATFORM
  end

  subgraph "Input Preparation"
    ARRAYS["Zig Array Literals (Host data)"]
    BUFFERS["zml.Buffer.fromBytes (Device buffer)"]
    SHAPES["zml.Shape"]
    ARRAYS --> BUFFERS
    ARRAYS --> SHAPES
  end

  subgraph "Compilation & Execution"
    AUTOCALL["zml.testing.autoCall()"]
    MODULE["zml.module.compile"]
    EXECUTE["zml.Exe.call"]
    AUTOCALL --> MODULE
    MODULE --> EXECUTE
  end

  subgraph "Validation"
    OUTPUT["Result zml.Buffer on device"]
    EXPECTED["Expected zml.slice.Slice (reference data)"]
    COMPARE["zml.testing.expectClose()"]
    OUTPUT --> COMPARE
    EXPECTED --> COMPARE
  end

  PLATFORM --> AUTOCALL
  BUFFERS --> AUTOCALL
  SHAPES --> AUTOCALL
  EXECUTE --> OUTPUT
```

This encapsulates the essential steps: acquire platform, prepare device buffers, auto-compile & call the forward function, then compare outputs to expected values.

**Sources:** [zml/testing.zig:14-31](), [zml/testing.zig:55-120](), [zml/module.zig:194-203](), [zml/nn.zig:125-141]()

---

## Test Environment Setup

### Platform Initialization

The `env()` function returns a singleton `Platform` instance suitable for tests, chosen automatically from available hardware:

```zig
pub fn env() *const Platform
```

- Restricted to test environments (`builtin.is_test`).
- Invokes `Platform.auto` with:
  - `std.heap.c_allocator` as memory backend.
  - `std.testing.io` for I/O streams.
  - Memory configuration options (e.g., CUDA memory fraction ~0.90) to stabilize GPU allocations in CI.
- Registers shardings like `"model"` with high bandwidth partitioning essential for some tests.

This provides a consistent, reusable platform for the duration of tests, avoiding redundant initialization and ensuring a well-configured hardware context.

**Sources:** [zml/testing.zig:12-35]()

---

## Comparison Utilities

### Approximate Equality

In floating-point testing, strict equality rarely works due to rounding and hardware differences. ZML defines an approximate equality predicate:

```zig
pub fn approxEq(comptime Float: type, l: Float, r: Float, tolerance: Float) bool
```

- Combines relative and absolute tolerance checks.
- Uses `std.math.approxEqRel` for relative closeness.
- Uses `std.math.approxEqAbs` with `tolerance/2` for cases close to zero.
- Returns true if either check passes, enabling a robust equivalence criterion.

**Sources:** [zml/testing.zig:36-44]()

### expectClose

The cornerstone of ZML's testing validation is `expectClose` which compares tensors or buffers:

```zig
pub fn expectClose(io: std.Io, left_: anytype, right_: anytype, opts: CompareOpts) !void
```

**Key Details:**

- Accepts either `zml.Buffer`, `zml.HostBuffer`, or a slice-like type (e.g. `zml.slice.Slice`).
- Converts device buffers to host memory for comparison transparently by `toSlice`.
- Validates shape dimensions and data types must match exactly before element-wise comparison.
- Supports detailed numeric comparison with configurable absolute & relative tolerance, using statistical measurement of errors (max, mean, root mean squared error, and error percentiles).
- Integer and boolean types use exact equality checks.
- Fails test if the fraction of sufficiently close elements is below threshold or if there are NaNs/infs.

**Configurable Comparison Options (`CompareOpts`):**

| Field                  | Default     | Description                                    |
|------------------------|-------------|------------------------------------------------|
| `absolute_tolerance`   | `1e-3`      | Max allowed absolute element difference       |
| `relative_tolerance`   | `1e-2`      | Max allowed relative element difference       |
| `minimum_close_fraction` | `0.999`   | Minimum fraction of elements meeting tolerances|

**Sources:** [zml/testing.zig:53-127](), [zml/testing.zig:130-158]()

---

## Neural Network Layer Testing

Testing neural network components in ZML leverages:

- Reference implementations of layers (e.g., `zml.nn.Linear`).
- Auto compilation of layer forward functions.
- Comparison of layer output activations to numerically expected results.

This is facilitated by a pipeline that compiles the layer's forward pass using `zml.module.compile`, executes it on the test platform, then validates outputs via `expectClose`.

```mermaid
graph LR
  subgraph "Neural Network Layers (zml.nn)"
    LIN["zml.nn.Linear"]
    TOK["zml.nn.TokenEmbedding"]
    ACT["zml.nn.Activation"]
    NORM["zml.nn.LayerNorm"]
  end

  subgraph "Compilation Pipeline"
    COMPILE["zml.module.compile"]
    EXE["zml.Exe"]
    COMPILE --> EXE
  end

  subgraph "Validation"
    CALL["zml.testing.autoCall"]
    CLOSE["zml.testing.expectClose"]
    EXE --> CALL
    CALL --> CLOSE
  end

  LIN --> COMPILE
  TOK --> COMPILE
  ACT --> COMPILE
  NORM --> COMPILE
```

This design enables highly automated tests for correctness of all layers, including quantization-aware linear layers.

**Sources:** [zml/nn.zig:20-73](), [zml/nn.zig:125-141](), [zml/module.zig:194-203]()

---

## Example: Testing a Custom Operation

Here is an example test for the `normalizeL2` function illustrating the entire flow from environment setup, compilation, input preparation, execution, to output validation:

```zig
test normalizeL2 {
    const platform = zml.testing.env();

    const input: zml.Tensor = .init(.{ 2, 2 }, .f32);

    // 1. Compile the function for the current platform
    var exe = try zml.module.compile(std.testing.allocator, std.testing.io, normalizeL2, .{ input, 1e-12 }, platform, .{});
    defer exe.deinit();

    // 2. Prepare input buffer on the device
    var input_buffer: zml.Buffer = try .fromBytes(std.testing.io, platform, input.shape(), .replicated, std.mem.sliceAsBytes(&[_]f32{ -0.9686, -1.0058, -1.7808, 0.6698 }));
    defer input_buffer.deinit();

    // 3. Execute using autoCall (helper for test execution)
    var res = try zml.testing.autoCall(std.testing.allocator, std.testing.io, &exe, normalizeL2, .{input_buffer});
    defer res.deinit();

    // 4. Validate results against host-side expectation
    const expectation: zml.slice.Slice = .init(input.shape(), std.mem.sliceAsBytes(&[_]f32{ -0.6937, -0.7203, -0.9360, 0.3520 }));
    try zml.testing.expectClose(std.testing.io, expectation, res, .{});
}
```

This test is typical for ZML, showing how the testing framework abstracts memory transfers and backend compilation/execution details.

**Sources:** [zml/nn.zig:125-141](), [zml/testing.zig:14-62]()

---

## Internal Comparison Logic

The central logic for comparing slices is encapsulated in the `compareSlices` function within `expectClose`'s implementation:

- Iterates over both left and right slices in chunks to manage memory.
- For floating-point values:
  - Converts to a common float type (`f32`) for uniform comparison.
  - Checks for NaNs and infinities, marking test failure if found.
  - Computes absolute error, mean absolute error, root mean squared error (RMSE).
  - Computes error percentiles (p50, p90, p99, p999) for detailed reporting.
  - Counts the fraction of values within the configured tolerance bounds.
- For integer types, uses exact equality checks via `std.testing.expectEqualSlices`.

This statistical error reporting allows test authors to understand the nature of floating-point discrepancies in detail, beyond a binary pass/fail.

**Sources:** [zml/testing.zig:159-198]()

---

# Summary

ZML's testing utilities in `zml.testing` provide an essential framework for robust verification of numerical computations, especially neural network layers. By integrating automated platform selection, backend compilation, device buffer management, and statistically-informed approximate equality checks, ZML ensures test reliability and developer productivity in model development.

---

# References

- `zml/testing.zig`
- `zml/nn.zig`
- `zml/module.zig`
- `.github/workflows/ci.yaml`

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/swig.bzl](bazel/swig.bzl)
- [third_party/com_google_sentencepiece/BUILD.bazel](third_party/com_google_sentencepiece/BUILD.bazel)
- [third_party/com_google_sentencepiece/repo.bzl](third_party/com_google_sentencepiece/repo.bzl)
- [third_party/com_google_sentencepiece/sentencepiece.bazel](third_party/com_google_sentencepiece/sentencepiece.bazel)
- [third_party/iree/BUILD.bazel](third_party/iree/BUILD.bazel)
- [third_party/iree/fix-added-token-matching.patch](third_party/iree/fix-added-token-matching.patch)
- [third_party/iree/fix-normalizer-lifetime-and-boundaries.patch](third_party/iree/fix-normalizer-lifetime-and-boundaries.patch)
- [third_party/iree/match-hf-tokenizer.patch](third_party/iree/match-hf-tokenizer.patch)
- [third_party/iree/repo.bzl](third_party/iree/repo.bzl)
- [third_party/iree/tokenizer-only.patch](third_party/iree/tokenizer-only.patch)
- [third_party/org_swig_swig/swig.bazel](third_party/org_swig_swig/swig.bazel)
- [third_party/xla/llvm.bzl](third_party/xla/llvm.bzl)
- [zml/tokenizer/BUILD.bazel](zml/tokenizer/BUILD.bazel)
- [zml/tokenizer/iree/BUILD.bazel](zml/tokenizer/iree/BUILD.bazel)
- [zml/tokenizer/iree/tokenizer.zig](zml/tokenizer/iree/tokenizer.zig)
- [zml/tokenizer/main.zig](zml/tokenizer/main.zig)
- [zml/tokenizer/sentencepiece/BUILD.bazel](zml/tokenizer/sentencepiece/BUILD.bazel)
- [zml/tokenizer/sentencepiece/sentencepiece.i](zml/tokenizer/sentencepiece/sentencepiece.i)
- [zml/tokenizer/sentencepiece/sentencepiece.zig](zml/tokenizer/sentencepiece/sentencepiece.zig)
- [zml/tokenizer/tokenizer.zig](zml/tokenizer/tokenizer.zig)

</details>



The ZML Tokenization subsystem provides a unified interface for converting natural language text into integer sequences (encoding) and back to human-readable text (decoding). To support various modern machine learning models, ZML integrates industry-standard tokenization libraries—specifically HuggingFace tokenizers (via IREE), SentencePiece (via SWIG bindings), and homemade Zig implementations—under a single abstraction.

---

## Unified Tokenizer Interface

ZML defines a `Tokenizer` union type that wraps multiple backend implementations, enabling model code to interact with tokenizers polymorphically without concern for the underlying library.

### Key Types and Functions

- **`Tokenizer`**: A union of backends (`iree.Tokenizer` for HuggingFace models, `sentencepiece.SentencePieceProcessor` for SentencePiece models) [zml/tokenizer/tokenizer.zig:13-185]().

- **`Encoder` and `Decoder`**: Per-backend structs encapsulating stateful encoding/decoding with common methods like:
    - `encodeAlloc`: Encodes text into token ID arrays.
    - `decodeAlloc`: Decodes token ID arrays back to text.
    - `feedOne` (Decoder): Incrementally decode token-by-token (used for streaming output).
  
- **`Normalizer`**: Text normalization per tokenizer backend, currently implemented for IREE [zml/tokenizer/tokenizer.zig:14-32]().

- **Factory Methods**:
    - `fromFile(allocator, io, model_path)`: Loads a tokenizer from disk, determining the backend by file extension (`.json` for IREE/HuggingFace, `.pb` for SentencePiece) [zml/tokenizer/tokenizer.zig:124-133]().
    - `fromBytes(allocator, bytes)`: Detects tokenizer type based on content signature (JSON or binary protobuf) and constructs the appropriate tokenizer [zml/tokenizer/tokenizer.zig:134-140]().

- **Accessor Methods**:
    - `encoder()`: Returns an `Encoder` instance for the tokenizer backend.
    - `decoder()`: Returns a `Decoder` instance for the tokenizer backend.
    - `normalizer(sequence)`: Returns a normalizer instance for a given normalization sequence (IREE backend only).
    - `tokenId(token)`: Retrieves the integer token ID associated with a string token.
    - `decode(token_id)`: Decodes a single token ID into a string token.

### Tokenizer Dispatch Diagram

```mermaid
graph TD
    U["User code calls `Tokenizer`"] -->|calls encoder()/decoder()| TokenizerType[/"zml.tokenizer.Tokenizer (union)"/]
    TokenizerType -->|.iree tag| IREE[/"iree.Tokenizer wrapper"/]
    TokenizerType -->|.sentencepiece tag| SP["sentencepiece.SentencePieceProcessor pointer"]
    TokenizerType -->|.homemade tag| HM["homemade.Tokenizer (native Zig)"]

    IREE -->|FFI calls| LibIREE["C iree_tokenizer_t API"]
    SP -->|FFI calls| LibSP["SentencePieceProcessor (C++ SWIG bindings)"]
    HM -->|Native methods| ZigHM["Zig homemade tokenizer"]
```

Sources: [zml/tokenizer/tokenizer.zig:13-185](), [zml/tokenizer/iree/tokenizer.zig:97-170](), [zml/tokenizer/sentencepiece/sentencepiece.zig:45-170]().

---

## Supported Backends

### 1. HuggingFace Tokenizers (Rust-backed via IREE)

ZML integrates HuggingFace tokenizers through the IREE tokenizer runtime, which supports tokenization models serialized as JSON files (`tokenizer.json`). This backend leverages Rust implementations compiled to a native shared library with C API bindings.

- **Loading and Initialization**:
  Constructed via `Tokenizer.fromFile()` or `Tokenizer.fromBytes()` when a `.json` file or JSON blob is detected.
  
- **Stateful Encoding**:
  `Encoder` maintains internal buffers:
  - `state_storage` for tokenizer encode state.
  - `transform_buffer` of fixed max size `IREE_TOKENIZER_TRANSFORM_BUFFER_MAX_SIZE` for intermediate text normalization transformations [zml/tokenizer/iree/tokenizer.zig:164-183]().
  
- **Normalization**:
  Supports complex normalization sequences which follow the HuggingFace specification such as NFC/NFD/NFKD Unicode normalization, regex replacement, lowercase, and strip accents [zml/tokenizer/tokenizer.zig:14-32]().

- **Error Handling**:
  Interprets IREE tokenizer status codes with a comprehensive `Error` enum [zml/tokenizer/iree/tokenizer.zig:7-24]().

- **Patching**:
  ZML patches IREE tokenizer source for improved compatibility with HuggingFace, including:
  - Matching all added tokens before segmentation (`fix-added-token-matching.patch`).
  - Increasing backtracking limits to avoid tokenization failures (`match-hf-tokenizer.patch`).
  - Supporting special token lookups for code-oriented tokenizers (`laguna-tokenizer-compat.patch`) [third_party/iree/repo.bzl:15-21](), patch summary in the source comments.

- **Vocabulary Operations**:
  Provides efficient token-to-id and id-to-token string lookups via the IREE tokenizer C API [zml/tokenizer/iree/tokenizer.zig:141-163]().

- **Encoding/Decoding Streaming**:
  Supports incremental decoding with methods like `feedOne` which is essential for streaming LLM outputs [zml/tokenizer/tokenizer.zig:104-118]().

---

### 2. SentencePiece (C++ via SWIG bindings)

For models relying on SentencePiece format (`.pb` or `.model` files), ZML binds the original C++ Google SentencePiece library using SWIG-generated C wrappers.

- **Interface**:
  Exposes the `SentencePieceProcessor` C++ class through Zig-friendly bindings, handling memory and vector conversions internally [zml/tokenizer/sentencepiece/sentencepiece.i]().

- **Encoder/Decoder**:
  - Uses `std::vector<int>` for encoded token IDs.
  - Maintains internal buffers for incremental decoding and string construction [zml/tokenizer/sentencepiece/sentencepiece.zig:50-170]().

- **Loading**:
  Supports model loading from file or serialized proto bytes transparently [zml/tokenizer/sentencepiece/sentencepiece.zig:169-184]().

- **Integration**:
  The sentencepiece module is wrapped into the unified `Tokenizer` interface, providing consistent API semantics [zml/tokenizer/tokenizer.zig:35-77]().

---

### 3. Homemade Tokenizers

ZML also includes a native Zig implementation intended primarily for testing or compatibility when standard tokenizer formats are not available. This is less featured but supports basic encoding and decoding.

---

## Data Flow in Tokenization

The following diagram illustrates the flow of calls and data translation from natural language text to token sequences and back, traversing the various layers of the tokenizer subsystem:

```mermaid
flowchart LR
    Text["Natural Language Text"]
    Normalize["Normalizer (Text normalization)"]
    Encoder["Encoder (Text -> Tokens)"]
    Decoder["Decoder (Tokens -> Text)"]
    Tokens["Token IDs (u32 array)"]

    Text --> Normalize
    Normalize --> Encoder
    Encoder --> Tokens
    Tokens --> Decoder
    Decoder --> Text

    %% Backends
    Normalize -.->|Calls| IREE_Normalizer["IREE Normalizer (C API)"]
    Encoder -.->|Calls| IREE_Encoder["IREE Tokenizer Encoder (C API)"]
    Decoder -.->|Calls| IREE_Decoder["IREE Tokenizer Decoder (C API)"]

    Normalize -.->|Calls| SP_Normalizer["SentencePiece Normalizer (limited)"]
    Encoder -.->|Calls| SP_Encoder["SentencePiece Encoder (SWIG C++)"]
    Decoder -.->|Calls| SP_Decoder["SentencePiece Decoder (SWIG C++)"]

    Normalize -.->|Calls| HM_Normalizer["Homemade Normalizer (Zig)"]
    Encoder -.->|Calls| HM_Encoder["Homemade Encoder (Zig)"]
    Decoder -.->|Calls| HM_Decoder["Homemade Decoder (Zig)"]
```

Sources: [zml/tokenizer/tokenizer.zig:13-185](), [zml/tokenizer/iree/tokenizer.zig:97-183](), [zml/tokenizer/sentencepiece/sentencepiece.zig:50-170]().

---

## Streaming and Incremental Decoding

For real-time applications such as language model chat interfaces, ZML supports incremental decoding of tokens as they are generated. This is exposed as the `Decoder.feedOne(token_id, buffer)` method:

- It appends the new token ID to the decoder's buffer.
- Decodes the partial sequence incrementally.
- Returns the newly decoded substring corresponding to the last token.
- Ensures safe UTF-8 boundary alignment in the decoded output.

This enables token-by-token streaming text reconstruction without having to decode the entire sequence each time.

### Incremental Decoding Sequence Diagram

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant TokenizerDecoder as "Tokenizer.Decoder"
    participant BackendDecoder as "IREE or SentencePiece Decoder"

    App->>TokenizerDecoder: feedOne(token_id, buffer)
    TokenizerDecoder->>BackendDecoder: feedOne(token_id, buffer)
    BackendDecoder-->>TokenizerDecoder: new decoded chars
    TokenizerDecoder-->>App: substring with new decoded text
```

Sources: [zml/tokenizer/tokenizer.zig:104-118](), [zml/tokenizer/main.zig:30-50](), [zml/tokenizer/iree/tokenizer.zig:180-210]().

---

## Tooling: Command-Line Tokenizer Utility

ZML includes a `main.zig` executable under `zml/tokenizer/`, allowing interactive testing of tokenizers via command-line prompts:

- Load a tokenizer from a given model file (JSON or PB).
- Encode a prompt string into token IDs.
- Decode tokens back to a string.
- Verify that the roundtrip matches the original input.
- Offers flag-controlled expected token sequences and verbosity.

This utility is useful for validating tokenizer accuracy and consistency with reference data.

Command usage example:

```bash
bazel run //zml/tokenizer:main -- --tokenizer path/to/tokenizer.json --prompt "Hello ZML"
```

Sources: [zml/tokenizer/main.zig:15-67]().

---

## Summary of Backend Formats and Features

| Feature                | HuggingFace (IREE)                                   | SentencePiece (Google)                      | Homemade (Zig)                  |
|------------------------|-----------------------------------------------------|---------------------------------------------|--------------------------------|
| **File Format**         | `.json` (tokenizer.json)                            | `.pb` / `.model`                            | N/A                            |
| **Implementation**     | Rust-based via C API bindings in IREE               | C++ through SWIG-generated bindings         | Native Zig                     |
| **Normalization**      | Full (Unicode NFC/NFD/NFKD, regex, strip accents)   | Basic normalization                          | Minimal                       |
| **Primary Usage**      | Qwen, Mistral, LFM2 models                           | LLaMA, ALBERT, T5, XLNet                      | Testing or fallback            |
| **Incremental Decoding**| Supported with `feedOne` method                      | Supported for partial decoding               | Not implemented                |
| **External Dependencies**| IREE tokenizer runtime (patched)                  | Google SentencePiece C++ library              | None                         |

---

# References and Sources

- `zml/tokenizer/tokenizer.zig` [lines 1-190]()
- `zml/tokenizer/iree/tokenizer.zig` [lines 1-185]()
- `zml/tokenizer/sentencepiece/sentencepiece.zig` [lines 1-184]()
- `zml/tokenizer/main.zig` [lines 1-67]()
- IREE patches and repo config [third_party/iree/repo.bzl:1-25]()
- `third_party/iree/fix-added-token-matching.patch`, `match-hf-tokenizer.patch`, `laguna-tokenizer-compat.patch`
- SWIG and SentencePiece build files [bazel/swig.bzl:1-153](), [zml/tokenizer/sentencepiece/BUILD.bazel:1-29]()

---

This completes the detailed technical documentation of ZML's Tokenization subsystem, including internal architecture, implementation details, data flow, supported backends, and usage patterns.

---

# Page: Kernel Authoring and Custom Backends

# Kernel Authoring and Custom Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/mosaic_tpu/dtype.zig](kernels/mosaic_tpu/dtype.zig)
- [kernels/triton/builder.zig](kernels/triton/builder.zig)
- [kernels/triton/dtype.zig](kernels/triton/dtype.zig)
- [mlir/dialects/BUILD.bazel](mlir/dialects/BUILD.bazel)
- [mlir/dialects/affine.zig](mlir/dialects/affine.zig)
- [mlir/dialects/cf.zig](mlir/dialects/cf.zig)
- [mlir/dialects/dialects.zig](mlir/dialects/dialects.zig)
- [mlir/dialects/memref.zig](mlir/dialects/memref.zig)
- [zml/kernel.zig](zml/kernel.zig)

</details>



This section provides a high-level overview of ZML's kernel authoring infrastructure and its integration with various custom backends for GPU and TPU code generation. ZML leverages embedded domain-specific languages (DSLs) inside Zig, coupled with MLIR dialects and custom-call integrations, to emit efficient accelerator kernels targeting diverse hardware platforms. The design centralizes kernel construction under unified abstractions while enabling specialized backends tuned for unique hardware features.

The remainder of this page introduces ZML's embedded kernel DSLs, describes how they interoperate with the compilation and runtime infrastructure, and outlines the main custom backends currently supported. Detailed technical documentation and usage instructions are available on the respective child pages.

---

## Overview

ZML supports embedded kernel authoring by providing a modular kernel DSL framework written in Zig which generates MLIR code targeting multiple dialects. These kernels are compiled just-in-time or ahead-of-time into accelerator-specific executables via the PJRT runtime system.

Key characteristics of ZML kernel authoring include:

- **Multiple Embedded Kernel DSLs:** ZML features several accelerator-specific DSL builders such as Triton, CuTe, CUDA Tile, Fly, and Mosaic TPU. Each DSL provides a custom builder API for emitting kernel IR familiar to the target device.

- **MLIR Dialect Binding:** Each kernel DSL corresponds closely to an MLIR dialect (e.g., `triton`, `cute_ir`, `cuda_tile`, `fly`, `mosaic_tpu`). ZML uses generated dialect bindings to interact with MLIR C APIs seamlessly from Zig.

- **Custom Call Backend Integration:** The kernel code is wrapped as stablehlo custom-call operations. This tightly integrates these kernels into the ZML compilation pipeline, enabling automatic invocation, shape inference, and tuning.

- **Unified Kernel Interface:** The `zml.kernel.triton.Kernel` and analogous types across DSLs provide a declarative kernel interface specifying inputs, outputs, configuration, and launch parameters exposed via Zig types.

- **Hardware Abstraction & Backend Selection:** At runtime, kernels are dispatched via a backend-agnostic interface that selects the optimum implementation based on available accelerators ( e.g. CUDA, AMD GPU, TPU, Metal). This mechanism is fundamental for subsystems like MoE and Attention.

---

## Kernel DSLs and Builders

### Triton Kernel DSL

The Triton DSL builder encapsulates GPU kernel emission using the Triton IR embedded in MLIR. It offers a rich set of tensor operations, arithmetic, and control flow constructs via its `Builder` and `Value` types. Triton kernels are heavily used for attention, MoE, and quantization workloads.

The `zml.kernel.triton` module defines types like `Builder`, `Value`, and the primitive datatype `DType`, with automatic mapping from ZML dtypes. The `Kernel` generic struct wraps a kernel specification that includes named inputs, outputs, and the kernel entry function in Zig. This specification allows emitting and exercising kernels both ahead-of-time and at runtime through the stablehlo custom call interface.

For example, launching a Triton kernel involves:

- Emitting MLIR Triton IR with the specified kernel configuration.
- Wrapping the emitted IR into a stablehlo custom call with operand aliasing support.
- Dispatching through the `ops.triton` operator at runtime.

This abstraction enables extensive reuse across complicated kernels such as attention and MoE.

For details, see [Triton Kernels](#5.1).

---

### CuTe and CUDA Tile DSLs

Two additional GPU kernel DSLs built atop MLIR dialects are CuTe and CUDA Tile:

- **CuTe DSL:** Provides a higher-level tiled GPU programming model exposing advanced cooperative operations and tensor manipulation features. The DSL is embedded in Zig and binds tightly with the `cute_ir` MLIR dialect.

- **CUDA Tile DSL:** Exposes a lower-level tile-based CUDA programming model with direct control over thread tile shapes and memory layouts, mapped to the `cuda_tile` dialect.

These DSLs come with their own kernel builders (`kernels/cute/builder.zig` and `kernels/cuda_tile/builder.zig`) and dialect bindings, enabling sophisticated kernel constructions optimized for GPUs.

They are used in ZML’s attention, MoE, and quantization kernels where fine-grained control and performance exploration are critical.

For details, see [CuTe and CUDA Tile Kernels](#5.2).

---

### Mosaic TPU and Fly (AMD) DSLs

ZML targets additional hardware via the Mosaic TPU and Fly DSLs:

- **Mosaic TPU:** Supports Google's Mosaic TPU architecture by leveraging the `mosaic_tpu` dialect and its builder API. It integrates with Pallas (ZML's TPU pipeline) for optimized attention and MoE kernels.

- **Fly DSL:** Designed for AMD GPUs, Fly is another embedded Zig DSL mapped to the `fly` dialect, targeting the unique features of AMD hardware.

Both DSLs provide kernel construction APIs that emit MLIR code specific to their hardware, feeding into ZML's compilation and runtime.

For details, see [Mosaic TPU and Fly (AMD) Kernels](#5.3).

---

### Mixture of Experts (MoE) Subsystem (`zml.moe`)

The MoE subsystem in ZML orchestrates expert routing, layout description, and backend dispatch. It abstracts kernel invocation behind a unified `forwardMoe` dispatch interface that automatically selects the best backend implementation based on hardware availability and kernel signatures.

Supported backends in MoE include:

- Triton (GPU)
- CuTe mixed precision (`cute_mxfp4`)
- FlashInfer Cutlass (NVIDIA CUDA)
- Fly DSL (AMD GPUs)
- Mosaic TPU
- Metal (Apple GPUs)

MoE kernel writers must follow layout and routing contracts tightly integrated with the backend dispatch system.

For details, see [Mixture of Experts (zml.moe)](#5.4).

---

### Attention Backends

The attention subsystem consolidates various GPU and TPU kernel implementations under a unified dispatch layer. Supported backends include:

- CUDA FlashAttention-2/3
- Triton unified attention kernel
- Sparse MLA (multi-level attention)
- TPU Mosaic kernels
- Metal GPU kernels (Apple GPU)
- NKI (Google TPU custom kernel)
- The `attnd` network backend

ZML implements a flexible paged attention dispatch mechanism that chooses from these backends dynamically, optimized per platform.

For details, see [Attention Backends](#5.5).

---

## Integration with MLIR Dialects

ZML leverages MLIR dialect bindings under `mlir/dialects` to provide low-level building blocks for each kernel DSL. Dialects provide declarative definitions for operations and types that capture the semantics of embedded DSLs such as `triton`, `cute_ir`, `cuda_tile`, `fly`, and `mosaic_tpu`.

This layered approach enables ZML to manipulate kernels efficiently at the IR level, perform verification, and integrate with downstream compilers targeting PJRT runtimes.

---

## High-Level Workflow Diagram from Natural Language Concepts to Code Entities

```mermaid
graph TD
  NL1["Kernel DSL: Triton, CuTe, Fly, Mosaic TPU"]
  NL2["Custom Call Integration"]
  NL3["Backend Dispatch & Execution"]
  NL4["Hardware Accelerators: NVIDIA GPU, AMD GPU, TPU, Metal GPU"]

  CE1["zig kernel modules\n(zml.kernel.triton,\ncute, fly, mosaic_tpu)"]
  CE2["MLIR Dialect Bindings\n(mlir/dialects/triton,\ncute_ir, fly, mosaic_tpu)"]
  CE3["stablehlo.CustomCallOps\n(zml.ops.triton,\netc.)"]
  CE4["Backend Impls\n(zml.moe, zml.attnd, Backend.auto())"]
  CE5["PJRT Runtime Devices\n(platform.zig & runtime plugins)"]

  NL1 --> CE1
  CE1 --> CE2
  CE1 --> CE3
  CE3 --> CE4
  CE4 --> CE5
  CE5 --> NL4
```

This diagram shows how natural language concepts map progressively to code entities:

- The kernel DSL names correspond directly to Zig modules under `zml/kernel.zig` and their submodules.
- Each DSL uses MLIR dialect bindings found in `mlir/dialects/` to define IR-level operations.
- StableHLO `CustomCall` ops bind these kernels into the graph and compiler system using `zml.ops.*`.
- Backend implementations for MoE and attention select kernels per device.
- The PJRT runtime (`platform.zig` and runtime plugins) handles actual device dispatch.

---

## Summary

- ZML's kernel authoring empowers Zig code to generate specialized kernels targeting GPUs and TPUs.
- Multiple kernel DSLs map closely to MLIR dialects with generated C-API Zig bindings.
- Kernels are packaged as stablehlo custom calls, enabling backend-agnostic dispatch and compilation.
- Specialized subsystems such as MoE and Attention implement multi-backend selection logic.
- The architecture cleanly separates kernel IR emission, MLIR dialect usage, and runtime backend management.

For a deep dive into each kernel DSL, data type mappings, builders, and kernel usage in key subsystems, consult the following child pages:

- [Triton Kernels](#5.1)
- [CuTe and CUDA Tile Kernels](#5.2)
- [Mosaic TPU and Fly (AMD) Kernels](#5.3)
- [Mixture of Experts (zml.moe)](#5.4)
- [Attention Backends](#5.5)

---

# Additional Diagram: Kernel DSL to Backend Dispatch Components in Code

```mermaid
flowchart LR
  A["zml/kernel.zig"] -->|Imports| B["kernels/triton/builder.zig"]
  A -->|Imports| C["kernels/cute/builder.zig"]
  A -->|Imports| D["kernels/fly/builder.zig"]
  A -->|Imports| E["kernels/mosaic_tpu/builder.zig"]
  A -->|Imports| F["kernels/cuda_tile/builder.zig"]

  B --> G["zml.ops.triton function"]
  C --> H["zml.ops.cute function"]
  D --> I["zml.ops.fly function"]
  E --> J["zml.ops.mosaic_tpu function"]
  F --> K["zml.ops.cuda_tile function"]

  G --> L["stablehlo.CustomCallOps"]
  H --> L
  I --> L
  J --> L
  K --> L

  L --> M["zml.moe and zml.attnd subsystems"]
  M --> N["Backend.auto dispatch"]
  N --> O["PJRT runtime plugins"]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style M fill:#bbf,stroke:#333,stroke-width:1px
  style N fill:#fbb,stroke:#333,stroke-width:1px
  style O fill:#bfb,stroke:#333,stroke-width:1px
```

This diagram further illustrates the direct imports and layered connection from kernel authoring DSLs to their runtime dispatch and platform execution.

---

Sources:  
- zml/kernel.zig:1-170  
- kernels/triton/builder.zig:1-200  
- kernels/triton/dtype.zig:1-75  
- kernels/mosaic_tpu/dtype.zig:1-73  
- mlir/dialects/dialects.zig:1-27  
- mlir/dialects/affine.zig:1-178  
- mlir/dialects/cf.zig:1-167  
- mlir/dialects/BUILD.bazel:1-44

---

# Page: Triton Kernels

# 5.1 Triton Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/mosaic_tpu/dtype.zig](kernels/mosaic_tpu/dtype.zig)
- [kernels/triton/builder.zig](kernels/triton/builder.zig)
- [kernels/triton/dtype.zig](kernels/triton/dtype.zig)
- [mlir/dialects/BUILD.bazel](mlir/dialects/BUILD.bazel)
- [mlir/dialects/affine.zig](mlir/dialects/affine.zig)
- [mlir/dialects/cf.zig](mlir/dialects/cf.zig)
- [mlir/dialects/dialects.zig](mlir/dialects/dialects.zig)
- [mlir/dialects/memref.zig](mlir/dialects/memref.zig)
- [zml/kernel.zig](zml/kernel.zig)
- [zml/moe/triton_kernels/mxfp4.zig](zml/moe/triton_kernels/mxfp4.zig)
- [zml/moe/triton_mxfp4.zig](zml/moe/triton_mxfp4.zig)

</details>



This page provides an in-depth technical overview of the Triton kernel infrastructure within the ZML codebase. It covers the Triton builder and data type (dtype) mapping, the `zml.ops.triton` dispatcher, and concrete Triton kernels used for key AI workloads including attention mechanisms, mixture-of-experts (MoE) models, and quantization.

---

## Overview

Triton kernels in ZML are defined and built using an embedded DSL tailored for GPU programming, particularly for NVIDIA CUDA GPUs. The kernel infrastructure is layered as follows:

- **DType mapping**: Mapping of ZML and MLIR dtypes to Triton-specific dtypes, enabling uniform low-level type handling.
- **Triton builder**: A composable API exposing IR construction and kernel emission primitives.
- **Kernel `Spec` and `Kernel` types**: Parametric kernel definitions packaging configuration, input/output metadata, and code generation routines.
- **`zml.ops.triton` custom call dispatcher**: Invokes compiled Triton kernels with given tensor inputs/outputs and runtime call options.

The codebase includes multiple Triton kernels specialized for attention, MoE, and quantization workloads. These kernels are implemented declaratively using the builder and then compiled to Triton IR at runtime.

---

## Triton Builder and DType Mapping

### Triton Builder (`kernels/triton/builder.zig`)

- The builder wraps MLIR-based Triton dialect IR operations, leveraging MLIR bindings to construct kernels programmatically.
- The core `Builder` type encapsulates state and context needed to emit instructions.
- The `Value` struct represents a computed value within a kernel, providing arithmetic, logical, and comparison operations, all mapped to Triton dialect operations.
- Supports manipulation of tensor shapes, broadcasting semantics, elementwise operations, integer and floating-point conversions, scalar-to-tensor splatting, and reductions.
- Implements comprehensive arithmetic operations (`add`, `sub`, `mul`, `div`, `minimum`, `maximum`, comparisons) with automatic type dispatching (float vs integer).
- Provides utility functions like `expandDims`, `sum`, and others to facilitate typical GPU kernel coding patterns.

The builder operates within an MLIR `Context` initialized with the Triton dialect registration.

### Triton DType Mapping (`kernels/triton/dtype.zig`)

- Defines a `DType` enum representing the data types available in Triton kernels: booleans, integers (signed/unsigned), floating points (fp16, bf16, fp32, fp64), and novel AI dtypes such as fp8 variants (`f8e4m3fn`, `f8e4m3fnuz`, `f8e5m2`).
- Provides conversion to MLIR types for kernel construction.
- Utility predicates like `isFloatDtype()` distinguish floating point types.
- Functions `dtypeBitwidth()` and `intBitwidth()` return bit sizes for types.
- Reverse mapping `mlirElemToDType()` infers Triton dtype from MLIR element types.

---

## `zml.kernel.triton` Module (`zml/kernel.zig`)

This module exposes a unified interface for defining and invoking Triton kernels.

- **`Builder`**: Aliased from `kernels/triton/builder.Builder`.
- **`DType`**: Aliased from `kernels/triton/builder.DType`.
- **`newContext()`**: Creates a new MLIR context with registered Triton dialect.
- **`from(dt: DataType)`**: Maps a ZML `DataType` to a Triton `DType`.

### Kernel Specification and Invocation

- The `Spec` struct template defines a kernel specification with:
  - `name`: kernel name string
  - `inputs`: list of input tensor field names
  - `outputs`: list of output tensor field names
  - `run` function that emits the kernel IR using the `Builder` and configuration struct.

- The `Kernel` template accepts a config type and spec to produce a concrete kernel type with:
  - `Inputs`: struct containing named input `Tensor`s
  - `Outputs`: struct containing named output `Shape`s (needed for output allocation and buffers)
  - `Results`: struct containing named output `Tensor`s (result after execution)
  - `CallOpts`: struct encapsulating launch configuration (`grid`, `num_stages`, `num_warps`), debugging flags, aliasing info, and scratch memory size.

- `emit()` compiles kernel IR to Triton IR (TTIR) string.
- `call()` triggers the `zml.ops.triton` custom call dispatcher with inputs, outputs, and options.
- Internally `call()` assembles the arrays of inputs and outputs, resolves output operand aliasing, prepares `ops.TritonOps` options, calls `ops.triton`, and assembles the typed results.

---

## `zml.ops.triton` Dispatcher

- `ops.triton()` is the low-level invocation interface that runs Triton kernels represented as TTIR strings on given inputs and outputs.
- Takes a packed struct with kernel launch parameters including grid configuration, debug flags, IR string, and global scratch memory size.
- Handles asynchronous execution and manages output aliased operands for efficient buffer reuse.

---

## Triton Kernels in ZML

Several Triton kernels are implemented for common AI workloads. These kernels are declared as `Kernel` types with specific configurations, inputs, outputs, and `run` implementations written using the Triton builder API.

### Mixture of Experts: MXFP4 MoE Kernel (`zml/moe/triton_kernels/mxfp4.zig`)

- Implements an FP4 × FP8 MoE kernel using Triton's DSL.
- Activations are BF16, scaled per-32 FP8 for inputs; weights retain block32 scales.
- Supports gated up-projection, down-projection, routing, and combination of expert outputs.
- Input config struct specifies tokens, hidden dimensions, intermediate size, expert counts, top-k routing, and scaling parameters (e.g., `swiglu_limit` for SwiGLU activation clamping).
- Defines specialized kernels for quantization, routing, scheduling, gate-up and down GEMMs, and final combination of results.
- The implementation includes validation of input tensor shapes and dtype constraints critical for kernel correctness.
- Provides static utility functions for calculating the number of tiles (`tiles()`) and alignment of dispatch parameters.

### MXFP4 MoE Integration (`zml/moe/triton_mxfp4.zig`)

- Integrates the above MXFP4 Triton kernels into the MoE forward pass.
- Validates platform compatibility (CUDA compute capability must be 10.x).
- Encapsulates kernel invocation logic in a function `fusedExperts()` which validates inputs and quantization schemes, sets up kernel configuration, and performs dispatch.
- Supports expert-parallel and non-expert-parallel execution modes.
- Employs `zml.ops.manualComputation()` utility for manual computation when expert parallelism is enabled.
- Demonstrates how Triton kernels are invoked within higher-level MoE abstractions.

---

## Natural Language Space to Code Entity Space Mapping

```mermaid
flowchart TB
  subgraph "Natural Language Concepts"
    A1[Attention]
    A2[Mixture of Experts (MoE)]
    A3[Quantization]
  end

  subgraph "ZML Code Entities"
    B1["zml.kernel.triton.Builder"]
    B2["zml.kernel.triton.DType"]
    B3["zml.ops.triton dispatcher"]
    B4["zml/moe/triton_kernels/mxfp4.zig"]
    B5["zml/moe/triton_mxfp4.zig"]
    B6["kernels/triton/builder.zig"]
    B7["kernels/triton/dtype.zig"]
  end

  A1 --> B3
  A2 --> B4
  A2 --> B5
  A3 --> B3
  B1 --> B6
  B2 --> B7
  B3 --> B1
  B3 --> B2
```

Sources:  
- `zml/kernel.zig:10-170`  
- `kernels/triton/builder.zig:1-200`  
- `kernels/triton/dtype.zig:1-75`  
- `zml/moe/triton_kernels/mxfp4.zig:1-159`  
- `zml/moe/triton_mxfp4.zig:1-128`  

---

## Detailed Data Flow in a Triton Kernel Call

1. **Configuration and Input Preparation**  
   The user creates a configuration struct that specifies kernel parameters such as tile sizes, tensor shapes, and algorithmic parameters. Inputs and outputs are provided as `zml.Tensor` objects with appropriate shapes and dtypes.

2. **Kernel Emission**  
   The `Kernel.call()` method triggers `emit()`, which uses `triton_builder.Builder` to generate Triton IR (`ttir`) for the kernel based on the configuration.

3. **Invocation via `ops.triton`**  
   The compiled Triton IR, input tensors, output buffer shapes, and other call options are passed to `ops.triton()`, which dispatches the execution on the hardware (e.g., CUDA GPU).

4. **Output Collection and Post-processing**  
   Upon completion, output tensors are returned as `zml.Tensor` objects ready for further processing or as inputs to subsequent kernels.

```mermaid
sequenceDiagram
  participant User
  participant Kernel  as zml.kernel.triton.Kernel
  participant Builder as triton_builder.Builder
  participant Ops    as zml.ops.triton

  User->>Kernel: Provide config, inputs, outputs
  Kernel->>Builder: emit(cfg) -> ttir
  Kernel->>Ops: Call ops.triton(ttir, inputs, outputs, opts)
  Ops->>Kernel: Results tensors
  Kernel->>User: Return results
```

Sources:  
- `zml/kernel.zig:100-170`  
- `kernels/triton/builder.zig:20-200`  

---

## Summary

The Triton kernel system in ZML offers a flexible and powerful embedded DSL through `kernels/triton/builder.zig` for constructing custom GPU kernels in MLIR's Triton dialect. The `zml.kernel.triton` module wraps these capabilities with high-level kernel specifications and runtime dispatch via `zml.ops.triton`. Specialized kernels are implemented for critical AI operations such as mixture-of-experts models with novel quantization formats (e.g., MXFP4).

This infrastructure enables efficient, composable, and type-safe kernel authoring directly from Zig code, facilitating advanced ML workloads on Triton-capable hardware.

---

# References

- Kernel and Triton builder definitions: `zml/kernel.zig:1-170`  
- Triton dtype mapping: `kernels/triton/dtype.zig`  
- Triton kernel builder implementation: `kernels/triton/builder.zig`  
- MXFP4 MoE kernels: `zml/moe/triton_kernels/mxfp4.zig`  
- MXFP4 MoE integration: `zml/moe/triton_mxfp4.zig`  

Sources:  
`zml/kernel.zig`  
`kernels/triton/builder.zig`  
`kernels/triton/dtype.zig`  
`zml/moe/triton_kernels/mxfp4.zig`  
`zml/moe/triton_mxfp4.zig`

---

# Page: CuTe and CUDA Tile Kernels

# 5.2 CuTe and CUDA Tile Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/cuda_tile/BUILD.bazel](kernels/cuda_tile/BUILD.bazel)
- [kernels/cuda_tile/README.md](kernels/cuda_tile/README.md)
- [kernels/cuda_tile/builder.zig](kernels/cuda_tile/builder.zig)
- [kernels/cuda_tile/control_flow.zig](kernels/cuda_tile/control_flow.zig)
- [kernels/cuda_tile/dtype.zig](kernels/cuda_tile/dtype.zig)
- [kernels/cute/README.md](kernels/cute/README.md)
- [kernels/cute/builder.zig](kernels/cute/builder.zig)
- [kernels/cute/dtype.zig](kernels/cute/dtype.zig)
- [mlir/dialects/cuda.zig](mlir/dialects/cuda.zig)
- [mlir/dialects/cuda_tile/BUILD.bazel](mlir/dialects/cuda_tile/BUILD.bazel)
- [mlir/dialects/cuda_tile/cuda_tile.zig](mlir/dialects/cuda_tile/cuda_tile.zig)
- [mlir/dialects/cuda_tile/cuda_tile_capi.cc](mlir/dialects/cuda_tile/cuda_tile_capi.cc)
- [mlir/dialects/cuda_tile/cuda_tile_capi.h](mlir/dialects/cuda_tile/cuda_tile_capi.h)
- [mlir/dialects/llvm_dialect.zig](mlir/dialects/llvm_dialect.zig)
- [mlir/dialects/nvvm.zig](mlir/dialects/nvvm.zig)
- [third_party/cuda_tile/repo.bzl](third_party/cuda_tile/repo.bzl)
- [third_party/cute_ir/repo.bzl](third_party/cute_ir/repo.bzl)
- [third_party/cute_ir/slice_tensor.patch](third_party/cute_ir/slice_tensor.patch)
- [zml/attention.zig](zml/attention.zig)
- [zml/attention/cute_kernels/flashmla_sm100.zig](zml/attention/cute_kernels/flashmla_sm100.zig)
- [zml/attention/cute_kernels/sparse_mla.zig](zml/attention/cute_kernels/sparse_mla.zig)
- [zml/attention/sparse_mla.zig](zml/attention/sparse_mla.zig)

</details>



This page provides an in-depth technical overview of the CuTe DSL builder and CUDA Tile DSL kernel frameworks within ZML. The coverage includes the MLIR dialect bindings for `cute_ir`, the Zig DSL builder interface in `kernels/cute`, and the `cuda_tile` DSL with its third-party repository integration. These systems constitute ZML’s advanced kernel authoring infrastructure that enables generating highly optimized GPU kernels, with a focus on NVIDIA hardware and integration with XLA and PJRT.

---

## 1. CuTe DSL Builder (kernels/cute)

### 1.1 Overview

The CuTe DSL builder (in the `kernels/cute` directory) offers a native Zig frontend for the NVIDIA CuTe DSL — a DSL embedded in MLIR for expressing tensor computations on NVIDIA GPUs. CuTe exposes a composable algebra of tensor layouts and operations, and the Zig builder mirrors the Python-style `cutlass.cute` API closely.

CuTe kernels are authored as MLIR modules where the entry function embodies the GPU kernel's logic. The builder provides abstractions that map directly to the MLIR `cute_ir` dialect and related dialects like `func`, `gpu`, `arith`, `math`, `vector`, and `scf`.

Notably, CuTe kernels use static layout algebra expressions encoded as strings in the MLIR custom dialect, supporting advanced indexing and tiling patterns. The builder includes types such as `Value` for SSA scalars and a fluent operator API for arithmetic on `Value`s.

ZML integrates with the CuTe compiler via a `Kernel` abstraction wrapping the kernel code into a `stablehlo.custom_call` operation with in-process compilation via `libcute_compiler.so`.

### 1.2 Core Implementation Components

- **Builder (`kernels/cute/builder.zig`)**:  
  The central type managing MLIR module creation, holding the MLIR `Context`, block stack, and emitting operations in `cute_ir`. It supports expression construction via `Value` types for scalar SSA values, enabling typed arithmetic (add, mul, div, bitwise ops, etc.) and coordinate computations.  
  The builder wraps MLIR C API calls and dialect-specific operations under a unified interface.

- **Value (`Value` struct):**  
  Represents an SSA scalar (`Int32`, `Float32`) associated with a `Builder`. Operations on `Value` produce new `Value`s by emitting MLIR arithmetic ops tailored to the operand types (integer/floating). The `Value` API includes methods like `add()`, `mul()`, `cast()`, and `shuffleXor()` for thread-level shuffle instructions.

- **Algebra and Layouts:**  
  Static tensor layouts and strides are expressed as algebraic strings (`AlgebraExpr`) passed to CuTe IR ops. The DSL builder exposes construction helpers to create tensor layouts with strides, shapes, and slice expressions.

- **Mesh and Memory Spaces:**  
  The builder supports explicit memory spaces (e.g., shared memory, tensor memory) via the `MemorySpace` enum imported from the `cute_ir` dialect binding.

- **Program & Kernel Types:**  
  CuTe kernels can be packaged as `Kernel` types (stateless kernels) or `Program` types (kernels with launch-time host functions initializing tiled MMA parameters, tiled memory access descriptors, etc.). An example is the persistent warp-specialized SM100 kernel for MXFP4 block-scaled MMA in MoE subsystems.

### 1.3 Key Features and API Notes

- Kernel authors write `run(b: *Builder, cfg: Config) !void` functions that declare tensor arguments, index them via CuTe coordinate algebra, and emit MLIR ops with explicit handling of thread indices (`threadIdx().x`), block dims, and CUDA barriers (`syncThreads()`).

- The DSL captures nuances such as thread block dimensions, coordinated memory accesses, tiling strategies, and explicit coordinate computations. This is crucial for mapping CUDA-inspired tensor computations such as MMA tile fragments, TMA atom partitions, and CPAsync loads.

- The Zig API supports both static and dynamic tensors; static shapes and strides are encoded in the algebra while dynamic values may carry runtime constraints (e.g., known divisibility).

- The module produced by `Builder.finish()` emits minimal IR suitable for the CuTe runtime compiler to produce GPU kernels.

### 1.4 Integration with `cute_ir` dialect

The `cute_ir` dialect binds the CuTe algebra and DSL kernel operations into MLIR. Its C API types and operations underpin the `kernels/cute` builder implementation, allowing Zig code to wield MLIR IR constructs corresponding to CuTe IR.

### 1.5 Source Example (Naive Elementwise Add)

From the `kernels/cute/README.md`, a concise Zig kernel example illustrates the CuTe API style by performing elementwise addition over two input tensors:

```zig
const t = try b.declareArgs(.{
    .gA = .{ .tensor = .{ .dtype = .f32, .shape = &.{ cfg.m, cfg.n } } },
    .gB = .{ .tensor = .{ .dtype = .f32, .shape = &.{ cfg.m, cfg.n } } },
    .gC = .{ .tensor = .{ .dtype = .f32, .shape = &.{ cfg.m, cfg.n } } },
});

const tidx = b.threadIdx().x;
const bidx = b.blockIdx().x;
const bdim = b.blockDim().x;
const thread_idx = bidx.mul(bdim).add(tidx);

const n = t.gA.dim(1);
const ni = thread_idx.rem(n);
const mi = thread_idx.div(n);

t.gC.set(.{ mi, ni }, t.gA.get(.{ mi, ni }).add(t.gB.get(.{ mi, ni })));
```

This snippet shows declaring kernel tensor arguments with shapes/dtypes, calculating flattened thread indices from block and thread dimensions, and performing per-element addition with coordinate-based indexing.

---

## 2. CuTe DSL Dialect Bindings (`mlir/dialects/cute_ir`)

The `cute_ir` dialect bindings provide the MLIR C API interfaces for types and operations in the CuTe IR dialect. These are consumed primarily by the Zig CuTe DSL builder.

- **Dialects & Types:**  
  The dialect includes the definition of types such as `PtrType`, layout specs, tensor coordinate algebra types, and memory spaces.

- **Operations:**  
  Operations like slicing tensors, tiled MMA, TMA atom load/store, and synchronization primitives correspond to CuTe operations emitted by the builder.

- **Patching and Integration:**  
  ZML applies patches over the CuTe dialect upstream sources for enhancements such as explicit slice return type refinement and dynamic operand divisibility annotations, ensuring compatibility and richer type semantics for ZML kernels.

- **Third-party Repository:**  
  The `cute_ir` dialect is sourced from the CUTLASS project's `cutlass_compiler` subtree (commit `098de2a652cf8f00fd70b2df54051c7eccbb855a`), with ZML patches applied for custom needs. The Bazel `repo.bzl` manifest manages fetching and patching this external source.

---

## 3. CUDA Tile DSL and Bindings (kernels/cuda_tile)

### 3.1 Purpose

The `cuda_tile` DSL (`kernels/cuda_tile`) is another embedded kernel authoring framework built on MLIR for CUDA kernels, distinct from CuTe but similarly focused on shaping CUDA GPU kernel generation.

It leverages the `cuda_tile` dialect in MLIR, capturing tiled GPU computation abstractions and control flow tailored to CUDA architecture programming patterns.

### 3.2 Dialect and API

- The `mlir/dialects/cuda_tile` subtree includes:

  - **Dialect Binding:** MLIR C-API bindings for `cuda_tile` dialect operations.

  - **Builder:** A Zig kernel builder for composing CUDA Tile DSL kernel code, managing operations, and kernel launching patterns.

- The `kernels/cuda_tile/builder.zig` provides a high-level interface to the `cuda_tile` dialect, exposing operations like tiled loops, async copy intrinsics, synchronization barriers, and memory tile allocations, paralleling CUDA hardware features.

### 3.3 Integration Points

- **MLIR Hosting**: The `cuda_tile` dialect is registered and used in the MLIR compilation pipeline within ZML, enabling frontends to emit CUDA Tile IR that can be lowered to LLVM and eventually GPU executable code.

- **Third-party repo:** The `third_party/cuda_tile/repo.bzl` manages fetching the CUDA Tile dialect sources, syncing with ZML's Bazel build system.

---

## 4. Data Flow and Compilation Pipeline

1. **Kernel Authoring**: Developers write GPU kernels in Zig using the CuTe or CUDA Tile DSL builders (`kernels/cute/builder.zig`, `kernels/cuda_tile/builder.zig`). These builders internally emit MLIR IR in the corresponding dialect (`cute_ir`, `cuda_tile`).

2. **MLIR Module Construction**: The builders construct MLIR modules representing the GPU kernel computation, with explicit control flow, tensors, and thread/block indexing encoded.

3. **Compilation**:
   - For CuTe: The MLIR module is passed to the CuTe compiler (`libcute_compiler.so`) which lower and emits compiled PTX SASS for NVIDIA GPUs.
   - For CUDA Tile: The module enters an MLIR-to-LLVM pipeline, ultimately compiling to GPU binaries.

4. **Runtime Execution**: Compiled kernel code is invoked via stablehlo custom calls or PJRT custom calls, integrating with ZML's runtime layers for buffer and device management.

---

## 5. Key Classes and Functions

| Component                      | Location                          | Role                                                         |
|-------------------------------|---------------------------------|--------------------------------------------------------------|
| `Builder` (CuTe DSL builder)  | `kernels/cute/builder.zig`      | Main builder type for assembling CuTe kernels in Zig.        |
| `Value` (SSA scalar)           | `kernels/cute/builder.zig`      | SSA value representation with fluent math/arithmetic ops.    |
| `AlgebraExpr`                  | `kernels/cute/builder.zig`      | String-encoded algebra for tensor layouts and indexing.      |
| `cute_ir` MLIR dialect         | `mlir/dialects/cute_ir`          | MLIR dialect defining CuTe IR operations and types.          |
| CuTe Program (`cute.Program`) | `kernels/cute/README.md`         | Kernel wrapping type with host launch logic.                  |
| `launch_cfg_create` (CUDA)     | `mlir/dialects/cuda.zig`        | Creates CUDA launch configuration operations for kernels.    |
| `cuda_tile` Dialect Binding    | `mlir/dialects/cuda_tile`        | Provides MLIR APIs for the CUDA Tile dialect.                 |
| CUDA Tile Builder              | `kernels/cuda_tile/builder.zig` | High-level API for emitting CUDA Tile dialect kernels.       |

---

## 6. Diagrams

### Diagram 1: CuTe DSL Kernel Authoring to MLIR to Runtime Flow

```mermaid
graph TD
  NL["Natural Language / High-Level DSL"]
  ZigDSL["kernels/cute/builder.zig<br/>(CuTe DSL Builder)"]
  MLIR_IR["MLIR Cute_IR Dialect<br/>(mlir/dialects/cute_ir)"]
  CuTeCompiler["CuTe Compiler<br/(`libcute_compiler.so`)"]
  XLA_CustomCall["stablehlo.custom_call"]
  PJRT_Runtime["ZML PJRT Runtime<br/>Kernel Execution"]

  NL --> ZigDSL
  ZigDSL --> |Emits| MLIR_IR
  MLIR_IR --> |Compiled by| CuTeCompiler
  CuTeCompiler --> |Results in| XLA_CustomCall
  XLA_CustomCall --> PJRT_Runtime
```

**Explanation:** Authors write kernels at the Zig CuTe DSL layer, which emits MLIR IR in the `cute_ir` dialect. The CuTe compiler compiles this to GPU code embedded in stablehlo custom calls. The PJRT runtime executes these calls.

---

### Diagram 2: CUDA Tile DSL Integration Overview

```mermaid
graph TD
  KernelAuthor["Zig CUDA Tile DSL Builder<br/>(kernels/cuda_tile/builder.zig)"]
  MLIR_CUDA_TILE["MLIR cuda_tile Dialect<br/>(mlir/dialects/cuda_tile)"]
  MLIR_LLVM["MLIR LLVM Dialect"]
  LLVM["LLVM IR and NVPTX Backends"]
  GPU_Exec["GPU Binary Execution<br/>(NVIDIA CUDA)"]

  KernelAuthor --> |Emits| MLIR_CUDA_TILE
  MLIR_CUDA_TILE --> |Lowered to| MLIR_LLVM
  MLIR_LLVM --> |Compiled to| LLVM
  LLVM --> GPU_Exec
```

**Explanation:** The CUDA Tile DSL authoring flows through the CUDA Tile MLIR dialect, then lowered to LLVM and compiled to GPU instructions for execution.

---

## 7. Third Party and Build Integration

- The CuTe IR dialect comes from the CUTLASS NVIDIA repository (`third_party/cute_ir/`), pinned to a specific commit with patches to adapt for ZML needs (e.g. slice tensor typing fixes).

- CUDA Tile dialect sources are managed in `third_party/cuda_tile/` with Bazel build integration, making the dialect and runtime compilable alongside ZML.

- Both DSLs integrate with MLIR's multi-dialect infrastructure and enabling multi-stage lowers to GPU code executable via PJRT.

---

## Summary

The CuTe and CUDA Tile kernel DSLs provide ZML with powerful, dialect-driven GPU kernel authoring capabilities tightly integrated with MLIR and PJRT runtime execution. CuTe's Zig-friendly builder matches NVIDIA's CuTe DSL for sophisticated tiling and MMA kernel construction. The CUDA Tile DSL offers an alternative MLIR-based kernel framework for CUDA API generation. Both systems employ dedicated MLIR dialect bindings sourced from third-party repos and complement ZML's overall strategy of kernel generation through embedded DSLs, compiler pipelining, and runtime custom calls.

---

## Sources

- `kernels/cute/builder.zig:1-189`  
- `kernels/cute/README.md:1-127`  
- `third_party/cute_ir/repo.bzl:1-23`  
- `third_party/cute_ir/slice_tensor.patch:1-44`  
- `mlir/dialects/cuda.zig:1-142`  
- `mlir/dialects/cuda_tile/cuda_tile.zig` (implied by repository layout)  
- `kernels/cuda_tile/builder.zig` (implied by repository layout)

---

# Page: Mosaic TPU and Fly (AMD) Kernels

# 5.3 Mosaic TPU and Fly (AMD) Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/fly/PORTING.md](kernels/fly/PORTING.md)
- [kernels/fly/README.md](kernels/fly/README.md)
- [kernels/fly/builder.zig](kernels/fly/builder.zig)
- [kernels/mosaic_tpu/BUILD.bazel](kernels/mosaic_tpu/BUILD.bazel)
- [kernels/mosaic_tpu/builder.zig](kernels/mosaic_tpu/builder.zig)
- [kernels/mosaic_tpu/pipeline.zig](kernels/mosaic_tpu/pipeline.zig)
- [mlir/dialects/mosaic_tpu/mosaic_tpu.zig](mlir/dialects/mosaic_tpu/mosaic_tpu.zig)
- [mlir/dialects/vector.zig](mlir/dialects/vector.zig)
- [zml/attention/fly_kernels/sparse_mla.zig](zml/attention/fly_kernels/sparse_mla.zig)
- [zml/moe/fly_kernels/moe.zig](zml/moe/fly_kernels/moe.zig)
- [zml/moe/mosaic_tpu_kernels/gmm_ep.zig](zml/moe/mosaic_tpu_kernels/gmm_ep.zig)

</details>



This section details the implementation and usage of two specialized kernel DSLs within ZML: the **Mosaic TPU/Pallas pipeline** located under `kernels/mosaic_tpu`, and the **Fly DSL targeting AMD GPUs** in `kernels/fly`. We explain the architecture, primary components, porting notes for Fly DSL, and the important kernels implemented. These kernels are integral to supporting efficient custom operations on their respective hardware accelerators within the ZML runtime.

---

## 5.3.1 Mosaic TPU Pipeline (Mosaic TPU / Pallas)

### Overview

The Mosaic TPU backend facilitates generation of efficient TPU kernels through a Zig builder that constructs MLIR code targeting the TPU-specific Mosaic dialect (`tpu` dialect). This pipeline is a Zig port and adaptation of the JAX Pallas compiler pipeline (`pltpu.emit_pipeline`).

- The pipeline builds kernels as lowered `tpu`-dialect MLIR IR, which is byte-equivalent to the expected TPU backend configuration (`pallas_call`).
- It supports advanced windowing and tiling schemes (`blocked`, `squeezed`, `bounded_slice` block dims) for pipeline operands.
- It handles synchronization semantics, DMA copying strategies, and multi-stage scheduling for pipelined execution.

The core builder is implemented in `kernels/mosaic_tpu/builder.zig` which provides abstractions such as `Builder` and `Value` to compose the MLIR `tpu` dialect instructions fluently in Zig.

### Implementation Details

**Key Concepts:**

- **Value:** Represents a typed SSA value in MLIR with optional back-pointer to its owning `Builder`. Supports shape and element-type introspection and fluent arithmetic operators. (`kernels/mosaic_tpu/builder.zig:49-185`)

- **Pipeline Management:** 
  In `kernels/mosaic_tpu/pipeline.zig`, the pipeline is emitted as a TPU region block. Inputs and outputs use `PipeSpec` describing shape, dtype, memory space, and windowing. The pipeline body is a callback `BodyFn` invoked at grid indices with reference windows to inputs/outputs.

- **Blocking & Windowing:** Operands support flexible block dim types implemented as the `BlockDim` enum with variants:
  - `.blocked`: windowed dimension with fixed size.
  - `.squeezed`: dimension removed/folded.
  - `.bounded_slice`: dimension represented by a slice with max size.
  
  The blocking scheme allocates and synchronizes operand buffers and supports refined DMA strategies tailored per operand.

- **Scheduler:** A multi-stage scheduler hides DMA latencies and overlaps buffer copies with compute stages inside the pipeline.

- **Index Maps:** Custom index mapping per operand enables sophisticated slicing and data layouts akin to multi-dimensional windowing.

- **Tracing & Debug:** Emits instrumentation spans (`trace_scopes`) for debugging and performance profiling.

### Data Flow

The pipeline function `emitPipeline` orchestrates the following:

```mermaid
flowchart TD
    subgraph Kernel Build
        B[Builder b]
        Body[BodyFn kernel body]
        RefBuffers[BufferedRefs input+output buffers]
        Grid[grid indices]
        Scratches[scratch registers/temps]
    end
    
    subgraph Pipeline Emission
        emitPipeline["emitPipeline(b, refs, scratches, opts)"]
        Scheduler["Scheduler emits pipeline steps"]
        DMA["DMA: buffer alloc & syncCopyIn/Out"]
        TPUDialect["Mosaic TPU Dialect IR"]
    end
    
    B --> emitPipeline
    emitPipeline --> RefBuffers
    emitPipeline --> Grid
    emitPipeline --> Scratches
    emitPipeline --> Scheduler
    Scheduler --> DMA
    Scheduler --> Body
    Body --> TPUDialect
```

- `Builder` drives IR emission
- `emitPipeline` builds buffering metadata, schedules asynchronous DMA and kernels
- The pipeline body executes the real computation at each step
- The output is a Mosaic TPU dialect IR representing the tiled tiled TPU kernel.

### Notable Kernels and Usage

- Example GEMM kernel in `zml/moe/mosaic_tpu_kernels/gmm_ep.zig` implements expert projections with fused activations, using the Mosaic TPU builder and pipeline abstractions for tiled matrix multiplication with windowing and indexing logic.

- The builder supports typed arithmetic operations on `Value`, dispatching to appropriate Integer/Float/Predicate ops supported by the Mosaic TPU dialect.

---

## 5.3.2 Fly DSL for AMD GPUs

### Overview

Fly DSL is a Zig-based domain-specific language builder for the AMD GPU Fly dialects (`fly` and `fly_rocdl`), providing a more direct control over AMD GPU kernels. Unlike compiling external Python kernels, ZML uses Fly DSL to build Fly IR directly in Zig.

- Fly kernels compile as MLIR GPU modules and launch via the ROCm PJRT plugin's `__gpu$xla.gpu.fly` custom calls.
- No GPU compiler dependency is linked into ZML; the Fly IR is constructed and consumed by the ROCm runtime backend.
- Fly DSL builder is in `kernels/fly/builder.zig`, with layout, tiling, MMA, and copy primitives.
- High-level kernel wrappers are exposed via `zml.kernel.fly.Kernel` supporting named inputs and outputs.

### Builder and DSL Architecture

The Fly DSL builder defines:

- `Builder` — responsible for context and IR emission.
- `Value` — typed MLIR values with DSL methods for layout transforms, loads/stores, arithmetic.
- `TiledCopy`, `TiledMma` — support for tiled tensor memory operations and matrix multiplication on AMD GPUs.
- Layout specifications (`layout.zig`) that provide static compile-time layout and tiling combinators usable both in IR construction and in host code.

Kernels are constructed by defining a `Config` struct, then declaring a `Kernel` constant with name, inputs, outputs, and `run` function implementing the kernel logic.

Example layout usage and operations are illustrated in the builder's README and tests:

```zig
const tc = b.tiledCopyTV(atom, cfg.thr, cfg.val);   // build tiled copy
const gid_x = b.blockId(.x);
const tid = b.threadId(.x);

const tile = tc.tileMN();
const gA = a.a.flatDivide(tile).slice(.{ null, null, gid_x });
...
b.copy(atom, tgA, rA, .{ .pred = pC });
```

### Porting Notes from Python FlyDSL

- The source FlyDSL Python kernels use decorators and functions (`@flyc.kernel`, `fx.*` primitives) to describe kernels.
- Zig ports convert Python kernels into Zig `Kernel` structs with a `run` method.
- Python `fx.thread_idx.x`/`fx.block_idx.x` → Zig `b.threadId(.x)` / `b.blockId(.x)`
- Python layouts and int tuples become Zig compile-time literals with combinators (`L`, `ordered`) or runtime constants (`b.static()`)
- Kernel dispatch and tiling operators in Fly DSL are mirrored to Zig builder calls (`flatDivide`, `slice`, etc).
- Scoping and control flow must use explicit Zig looping and builder-driven control constructs instead of Python's generator/yield.

### Supported Kernels in Fly DSL

- **MoE kernels:** Located in `zml/moe/fly_kernels/`, implementing fused routing and MXFP4 mixed-precision GEMV/MFMA.
- **Sparse MLA kernels:** Specialized sparse multi-head attention kernels in `zml/attention/fly_kernels/sparse_mla.zig`.
- **Model kernels** calling these Fly DSL kernels select by platform, dtype, and shape, falling back to Triton for unsupported cases.

### Fly ABI and Launch

Fly kernels compile into MLIR GPU modules with a `gpu.module` named `"zml_fly_kernels"`:

```mlir
module attributes { gpu.container_module } {
  gpu.module @zml_fly_kernels {
    gpu.func @kernel_name(%a : !fly.ptr<f32, global>, %b : ..., %c : !fly.ptr<f32, global>) kernel { ... }
  }
}
```

- Arguments are pointers in input-then-output order.
- The ROCm PJRT plugin matches based on argument count, so element types must be correct.
- Static DSL values (layouts, tiles) are built inside the kernel, never passed as args.
- Launch geometry is given by `CallOpts` struct, controlling thread/block sizes and waves per execution unit.

---

## 5.3.3 Comparative Code Entity Map

The following diagrams associate natural language concepts with the main code entities for both Mosaic TPU and Fly DSL, bridging conceptual understanding to precise locations in the codebase.

### Mosaic TPU Pipeline: Concept to Code Entities

```mermaid
graph TB
  N1["Mosaic TPU / Pallas Pipeline"]
  N2["kernels/mosaic_tpu/builder.zig"]
  N3["Builder struct"]
  N4["Value struct"]
  N5["kernels/mosaic_tpu/pipeline.zig"]
  N6["emitPipeline() function"]
  N7["PipeSpec struct (pipeline operand)")
  N8["BlockDim enum (blocking modes)"]
  N9["BufferedRef struct (buffer management)"]

  N1 --> N5
  N5 --> N6
  N6 --> N3
  N3 --> N4
  N6 --> N7
  N7 --> N8
  N6 --> N9
```

### Fly DSL for AMD GPUs: Concept to Code Entities

```mermaid
graph TB
  F1["Fly DSL Kernel Builder (AMD ROCm)"]
  F2["kernels/fly/builder.zig"]
  F3["Builder struct"]
  F4["Value struct"]
  F5["layout.zig"]
  F6["Fly kernel struct (Kernel(cfg, spec))"]
  F7["run function (kernel body)"]
  
  F1 --> F2
  F2 --> F3
  F2 --> F4
  F2 --> F5
  F6 --> F7
  F7 --> F3
  F7 --> F4
```

---

## 5.3.4 Summary of Kernel Support

| Kernel Subsystem          | Location                                          | Description                                                                                         |
|--------------------------|-------------------------------------------------|-------------------------------------------------------------------------------------------------|
| Mosaic TPU Builder        | `kernels/mosaic_tpu/builder.zig`                 | Implements Zig builder abstractions for composing TPU dialect IR, `Builder` + `Value` types.      |
| Mosaic TPU Pipeline       | `kernels/mosaic_tpu/pipeline.zig`                | Emits pipelined kernel IR with DMA buffering, scheduling, windowing, and synchronization logic.    |
| Example GMM kernel        | `zml/moe/mosaic_tpu_kernels/gmm_ep.zig`           | Expert projection GEMM with tiled matrix multiply using Mosaic TPU pipeline.                       |
| Fly DSL Kernel Builder    | `kernels/fly/builder.zig`                         | Zig builder and types for AMD Fly dialect kernels: layout, tiled copies, MMA, etc.                |
| Fly DSL Porting Guide     | `kernels/fly/PORTING.md`                          | Notes and cheat sheet for porting Python FlyDSL kernels to Zig syntax and idioms.                  |
| Fly DSL README & Example  | `kernels/fly/README.md`                           | Author's guide with sample vector add kernel; overview of layouts, tiled copies, MMA operators.    |
| MoE Fly Kernels           | `zml/moe/fly_kernels/moe.zig`                     | Native MXFP4 mixed-precision MoE kernels running on Fly DSL.                                      |
| Sparse MLA Fly Kernels    | `zml/attention/fly_kernels/sparse_mla.zig`        | Sparse multi-head attention kernels implemented in Fly DSL for AMD GPUs.                           |

---

## 5.3.5 Conclusion

The Mosaic TPU and Fly DSL kernel systems enable ZML to generate highly specialized inference kernels tailored to TPU and AMD GPU architectures, respectively. 

- Mosaic TPU kernels leverage the MLIR `tpu` dialect via the Zig builder to produce pipelined, tiled kernels compatible with TPU backends.
- Fly DSL kernels construct AMD GPU Fly dialect IR in Zig, supporting fine-grained control over layout and compute, crucial for performance on AMD hardware.
- Both DSLs provide robust abstractions that mirror model operator semantics while exposing the necessary low-level hardware details.
- Their integration into ZML's runtime and compilation pipeline enables efficient inference acceleration adapted dynamically for target hardware.

This unified kernel authoring approach, along with detailed porting guidelines and example kernels, lowers the barrier for developing custom hardware kernels within ZML.

---

### References

- `kernels/mosaic_tpu/builder.zig:1-185`  
- `kernels/mosaic_tpu/pipeline.zig:1-163`  
- `zml/moe/mosaic_tpu_kernels/gmm_ep.zig:1-194`  
- `kernels/fly/README.md:1-163`  
- `kernels/fly/builder.zig:1-190`  
- `kernels/fly/PORTING.md:1-131`  
- `zml/attention/fly_kernels/sparse_mla.zig:1-149`  
- `zml/moe/fly_kernels/moe.zig:1-131`  

Sources:  
`kernels/mosaic_tpu/builder.zig`, `kernels/mosaic_tpu/pipeline.zig`, `zml/moe/mosaic_tpu_kernels/gmm_ep.zig`,  
`kernels/fly/README.md`, `kernels/fly/builder.zig`, `kernels/fly/PORTING.md`, `zml/attention/fly_kernels/sparse_mla.zig`, `zml/moe/fly_kernels/moe.zig`

---

# Page: Mixture of Experts (zml.moe)

# Mixture of Experts (zml.moe)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llm/models/qwen3_5_moe/inference.zig](examples/llm/models/qwen3_5_moe/inference.zig)
- [examples/llm/models/qwen3_5_moe/model.zig](examples/llm/models/qwen3_5_moe/model.zig)
- [examples/llm/models/qwen3_5_moe/session.zig](examples/llm/models/qwen3_5_moe/session.zig)
- [platforms/cuda/flashinfer_cutlass_moe/BUILD.bazel](platforms/cuda/flashinfer_cutlass_moe/BUILD.bazel)
- [platforms/cuda/flashinfer_cutlass_moe/flashinfer_cutlass_moe.zig](platforms/cuda/flashinfer_cutlass_moe/flashinfer_cutlass_moe.zig)
- [third_party/flashinfer_cutlass_moe/BUILD.bazel](third_party/flashinfer_cutlass_moe/BUILD.bazel)
- [third_party/flashinfer_cutlass_moe/flashinfer_cutlass_moe.BUILD.bazel](third_party/flashinfer_cutlass_moe/flashinfer_cutlass_moe.BUILD.bazel)
- [third_party/flashinfer_cutlass_moe/repo.bzl](third_party/flashinfer_cutlass_moe/repo.bzl)
- [zml/BUILD.bazel](zml/BUILD.bazel)
- [zml/mlirx.zig](zml/mlirx.zig)
- [zml/moe/cute_kernels/moe.zig](zml/moe/cute_kernels/moe.zig)
- [zml/moe/cute_mxfp4.zig](zml/moe/cute_mxfp4.zig)
- [zml/moe/cutlass_flashinfer.zig](zml/moe/cutlass_flashinfer.zig)
- [zml/moe/fused_experts.zig](zml/moe/fused_experts.zig)
- [zml/moe/metal.zig](zml/moe/metal.zig)
- [zml/moe/moe.zig](zml/moe/moe.zig)
- [zml/moe/mosaic_tpu.zig](zml/moe/mosaic_tpu.zig)
- [zml/moe/triton.zig](zml/moe/triton.zig)
- [zml/moe/triton_kernels/triton_kernels.zig](zml/moe/triton_kernels/triton_kernels.zig)

</details>



This section documents the Mixture of Experts (MoE) subsystem within ZML (`zml.moe`). It covers the key abstractions, dispatch mechanics, backend selection logic, expert weight layout contracts, routing and alignment, and the detailed per-backend implementations that support efficient MoE inference kernels on multiple hardware targets.

---

## Overview and Purpose

The MoE subsystem in ZML enables routing-based sparse expert computation layers that dynamically select a subset of "expert" networks to process tokens. `zml.moe` provides unified abstractions to express MoE forward passes with quantization-aware expert weight layouts, routing dispatch, and efficient kernel calls across diverse hardware backends such as CUDA (via Triton or FlashInfer CUTLASS), AMD GPUs (Fly), TPU (Mosaic TPU), and Apple Metal.

At its core, the system implements `forwardMoe` computations by dispatching to specialized per-backend kernels. It manages:

- Dispatching with `forwardMoe` functions.
- Selecting backends automatically via `Backend.auto` based on platform and quantization scheme.
- Defining and enforcing weight layout contracts through `ExpertsLayout`.
- Computing routing and alignment for expert invocation.
- Implementations for each backend kernel set (Triton, CuTe MXFP4, FlashInfer CUTLASS, Fly, Mosaic TPU, Metal).

---

## Main Interfaces and Entities

### Backend Enumeration and Dispatch

`zml.moe.Backend` is a central enum representing supported MoE kernel backends:

```zig
pub const Backend = enum {
    cute_mxfp4,
    triton_mxfp4,
    flashinfer_cutlass,
    triton,
    fly,
    mosaic_tpu,
    metal,
};
```

It provides:

- `Backend.auto(platform, scheme, dtype)` to select the most suitable backend for the given platform (CUDA, ROCm, TPU, Metal, etc.) and quantization scheme (`mxfp4`, `nvfp4`, etc.).
- `Backend.isAvailable(backend, platform)` to test hardware/driver kernel availability.
- `Backend.expertsLayout(backend, scheme)` returns the storage layout contract for expert weight parameters expected by the backend.
- `Backend.register(backend, platform)` to initialize backend state or register GPU runners if needed.

The backend selection logic favors specialized kernels per platform and scheme, example:

- For CUDA + `mxfp4` scheme, prefers `cute_mxfp4`, then falls back to `triton_mxfp4`, else general `triton`.
- For AMD ROCm + `mxfp4` on gfx942, selects `fly`.
- For TPU with no quant scheme, selects `mosaic_tpu`.
- For Metal, supports `nvfp4` and `fp8` schemes.

[Sources: zml/moe/moe.zig:46-140]()

### ExpertsLayout: Weight Layout Contract

Expert weights are organized differently depending on backend and quant scheme. `ExpertsLayout` expresses this contract:

```zig
pub const ExpertsLayout = struct {
    gate_up: ProjectionLayout,    // Column order of fused gate/up projection
    packing: Packing,             // Weight and scale packing scheme

    pub const Packing = enum {
        plain,
        swizzled_scales,
        flashinfer_nvfp4,
    };
};
```

Example backend layouts:

- `cute_mxfp4` requires interleaved `gate_up` layout with swizzled scales.
- `flashinfer_cutlass` expects concatenated gate_up with FlashInfer CUTLASS NVFP4 packing.
- `mosaic_tpu` and `metal` use concatenated and plain packing.

The packer writes expert weights in this layout; the forward kernel reads them consistently.

[Sources: zml/moe/moe.zig:24-38,121-129]()

### Parameters and Initialization

Each backend exposes a `Parameters` struct encapsulating MoE kernel configuration such as `num_experts_per_tok` and activation mode (e.g., SiLU, ReLU, GELU). The generic `Parameters` union lets dispatch switch reliably per backend.

Example:

```zig
pub const Parameters = union(Backend) {
    cute_mxfp4: cute_mxfp4.Parameters,
    triton_mxfp4: triton_mxfp4.Parameters,
    flashinfer_cutlass: cutlass_flashinfer.Parameters,
    ...
};
```

Initialization is via `InitOptions` aligned per backend:

```zig
pub const InitOptions = union(Backend) {
    cute_mxfp4: cute_mxfp4.Parameters.InitOptions,
    ...
    pub fn fromBackend(backend: Backend, num_experts_per_tok: u32, activation: ActivationMode) InitOptions {
        switch(backend) { ... }
    }
};
```

[Sources: zml/moe/moe.zig:142-161]()

---

## Routing and Alignment

Routing is essential to MoE: given tokens and their top-k expert assignments, route tokens to expert submatrices for efficient computation.

### Routing and Scheduling

The routing logic defines:

- `Routing` structure encapsulating expert groups, route mappings and inverse mappings, and scheduling tensor for grouped GEMMs or direct routing modes.
- Group size and token routing granularity optimized by heuristics with tile sizes (`tileN`), grouping routes into expert groups for better memory reuse.
- For some backends, routes are grouped by expert; for others, routing is direct per token/expert pair.

Routing is computed via kernel-specific logic, e.g., in CuTe:

- `route(...)` composes routing tensors and schedules for grouped routing.

[Sources: zml/moe/cute_kernels/moe.zig:76-106]()

### Data Layout for Routing

Routing outputs:

- `route_map` – maps route rows to physical expert rows for grouped routing.
- `route_inverse` – inverse map for physical row to route.
- `schedule` – ordering and grouping schedules to guide GEMM layout.
  
Kernels consume these routing mappings for dispatching the input and weights correctly.

---

## Main Forward Dispatcher: `forwardMoe`

The generic MoE forward function (often exposed as `forwardMoe`) orchestrates:

- Preparing routing tensors and weights.
- Aligning inputs, routing weights and expert IDs.
- Converting or quantizing inputs as necessary.
- Selecting and invoking backend-specific kernels.

Each backend implements its `call` or `forward` function following common argument conventions (`input`, `weight`, `routing`, `expert_ids`, scales, biases, and configurations). Typical steps include:

- Reshaping input tensors into `[tokens, hidden]` or `[token, topk, ...]` layouts.
- Computing tiled launch configurations matched to hardware block sizes.
- Passing routing and expert ID tensors for dispatch.
- Applying per-quantization scheme transformations or scale tensors.

The dispatcher automatically selects backend by invoking `Backend.auto`, allowing seamless backend switching at runtime.

---

## Backend Implementations

Each backend subtree provides unique kernel implementations tailored for specific hardware and quantization schemes.

### Triton Backend

- Kernel definitions in `triton_kernels/triton_kernels.zig` directly port Python `@triton.jit` kernels.
- Supports MXFP4, FP8 variants.
- Implements quantization, routing, and fused experts kernels.
- `triton.zig` wraps kernel calling logic, validating tensor shapes and strides, reshaping weights on MXFP4 to logical views.
- Provides flexible launch configuration for tuning blocks by number of tokens.

[Sources: zml/moe/triton.zig, zml/moe/triton_kernels/triton_kernels.zig]()

### CuTe MXFP4 Backend

- Implements native persistent GEMM-based MoE kernels using the CuTe DSL and persistent shared memory strategy.
- Routing groups tokens into expert-groups with schedules optimized for tensor core layouts.
- Supports routing weights applied pre-down-projection (matching reference model BF16 rounding).
- Includes detailed tile size heuristics, quantization functions, and grouped GEMM for top-k routing.
- Exposes functions like `forward(tokens, hidden, intermediate, experts, topk, swiglu_limit, inputs)` driving this process.

[Sources: zml/moe/cute_kernels/moe.zig]()

### FlashInfer CUTLASS Backend

- Uses the `platforms/cuda/flashinfer_cutlass_moe` API for executing MoE with FlashInfer's CUTLASS kernels.
- Supports NVFP4 quantization along with BF16.
- Manages device runners, dynamic tactic selection, activation mode translation.
- Wraps the FlashInfer low-level API and manages scratch buffer allocation.
- Includes robust error checking and multi-variant runner cache.

[Sources: zml/moe/cutlass_flashinfer.zig, platforms/cuda/flashinfer_cutlass_moe/]()

### Fly Backend (AMD ROCm)

- Implements ROCm-optimized kernels targeting gfx942.
- Supports MXFP4 quantization scheme via fallback or native Fly DSL kernels.
- Collaborates with `fly_kernels/moe.zig` forward logic.

[Sources: zml/moe/fly_kernels/moe.zig, zml/moe/moe.zig (Backend.auto)]()

### Mosaic TPU Backend

- TPU-specialized kernels implementing efficient MoE dispatch.
- Leverages TPU hardware features with custom dispatch layouts.
- Exposes parameters and kernel forwarding via `mosaic_tpu.zig`.

[Sources: zml/moe/mosaic_tpu.zig, zml/moe/moe.zig (Backend.auto)]()

### Metal Backend (Apple Silicon)

- Metal GPU optimized MoE kernels with native support for NVFP4 and FP8.
- Implements fused experts GEMM calls with activation application.
- Provides custom call hooks in zml ops for Metal runtime.
- Supports global scale application per expert.

[Sources: zml/moe/metal.zig, zml/moe/moe.zig (Backend.auto)]()

---

## Data Flow Diagram: MoE Forward Dispatch and Backend Selection

```mermaid
flowchart TB
    subgraph Natural_Language_Space
      A["Prompt Tokens"] --> B["MoE Model Layer"]
    end

    subgraph Code_Entity_Space
      B --> C["zml.moe.forwardMoe(opts)"]
      C --> D["Backend Selection: Backend.auto(platform, scheme, dtype)"]
      D --> E["Backend Handlers"]
      E --> F1["triton"]
      E --> F2["cute_mxfp4"]
      E --> F3["flashinfer_cutlass"]
      E --> F4["fly"]
      E --> F5["mosaic_tpu"]
      E --> F6["metal"]
      subgraph Backend_Implementations
        F1 --> G1["triton.zig + triton_kernels"]
        F2 --> G2["cute_kernels/moe.zig + mxfp4.zig"]
        F3 --> G3["cutlass_flashinfer.zig + flashinfer_cutlass_moe"]
        F4 --> G4["fly_kernels/moe.zig"]
        F5 --> G5["mosaic_tpu.zig"]
        F6 --> G6["metal.zig"]
      end
    end
```

This diagram shows natural language tokens fed through MoE layers dispatched via `forwardMoe`. Backend automatic selection is made based on platform and quantization, then specialized backend implementations run the expert forward gemms and routing.

[Sources: zml/moe/moe.zig:46-140, zml/moe/triton.zig:18-105, zml/moe/cute_kernels/moe.zig:109-157, zml/moe/cutlass_flashinfer.zig:1-208]()

---

## ExpertsLayout Contracts and Routing Details

The `ExpertsLayout` defines the expected shape and packing of expert weights for each backend and scheme:

| Backend             | ProjectionLayout | Packing           |
|---------------------|------------------|-------------------|
| cute_mxfp4          | interleaved      | swizzled_scales   |
| triton_mxfp4        | interleaved      | plain             |
| flashinfer_cutlass  | concatenated     | flashinfer_nvfp4  |
| mosaic_tpu          | concatenated     | plain             |
| metal               | concatenated     | plain             |
| triton (generic)    | concatenated/interleaved | plain       |
| fly                 | concatenated/interleaved | plain       |

Routing tensors are prepared considering expert counts, top-k routing, token counts, and adjusted for backend launch tile granularity (e.g., multiples of 16 or 32).

[Sources: zml/moe/moe.zig:24-38,121-129, zml/moe/cute_kernels/moe.zig:76-106]()

---

## Per-Backend Technical Summaries

### Triton

- Implements fused MoE operators with flexible quantization support.
- Detailed stride and dimension checks ensure tensor compatibility.
- Uses launch configs tuned for SM sizes and vector widths.
- Constructs kernel argument structs with pointers and strides.
- Applies scaling factors per quantization scheme.

### CuTe MXFP4

- Implements persistent GEMM with fused SwiGLU epilogue.
- Supports expert grouping for routing optimization.
- Routing weights applied before down-projection.
- Provides custom quantization and tiling heuristics.
- Utilizes shared memory optimizations per SM.
  
### FlashInfer CUTLASS

- Wraps NVIDIA FlashInfer library on CUDA.
- Offers multiple activation modes (swiglu, geglu, relu2).
- Supports BF16 and NVFP4 weight dtypes.
- Uses tactic selection to pick best kernel variants.
- Manages device runners for multi-GPU.

### Fly (AMD ROCm)

- Provides native AMD-specific kernels optimized for gfx942.
- Supports the MXFP4 quantization scheme.
- Falls back to Triton if unsupported.

### Mosaic TPU

- Leverages TPU hardware for MoE with tiled dispatch.
- Supports unquantized weights (scheme == null).
- Uses custom dispatch parameters in TPU compilation.

### Metal

- Runs on Apple GPU via Metal API.
- Supports nvfp4 and fp8 quant types.
- Applies expert global scaling.
- Dispatches fused MoE GEMMs as Metal custom call ops.

---

## Code Entity Association: Backend, Parameters, Routing, and Kernels

```mermaid
classDiagram
    class Backend {
        <<enum>>
        +auto(platform, scheme, dtype)
        +isAvailable(backend, platform)
        +expertsLayout(backend, scheme)
        +register(backend, platform)
    }

    class Parameters {
        <<union>>
        +init(opts)
    }

    class Routing {
        +groups: i64
        +route_map: ?Tensor
        +route_inverse: Tensor
        +schedule: Tensor
    }

    class forwardMoe {
        +opts: FusedExpertsArgs
        +backend: Backend
        +parameters: Parameters
        +routing: Routing
        +call()
    }

    Backend -- Parameters : "defines"
    forwardMoe o-- Routing : "uses"
    forwardMoe --> Backend : "dispatches to"
    Parameters --> Backend : "per backend options"

    class triton {
        +call(opts)
    }
    class cute_mxfp4 {
        +forward(opts)
    }
    class cutlass_flashinfer {
        +call(opts)
    }
    class fly {
        +forward(opts)
    }
    class mosaic_tpu {
        +call(opts)
    }
    class metal {
        +fusedExpertsImpl(opts)
    }

    Backend <|-- triton
    Backend <|-- cute_mxfp4
    Backend <|-- cutlass_flashinfer
    Backend <|-- fly
    Backend <|-- mosaic_tpu
    Backend <|-- metal
```

This class diagram clarifies relationships between the abstract `Backend` enum, backend-specific `Parameters`, routing data structures, the generic `forwardMoe` dispatcher, and the concrete backend kernel implementations that perform the actual computations.

[Sources: zml/moe/moe.zig, zml/moe/fused_experts.zig, zml/moe/triton.zig, zml/moe/cute_kernels/moe.zig, zml/moe/cutlass_flashinfer.zig, zml/moe/metal.zig]()

---

## Summary

The `zml.moe` subsystem delivers a comprehensive infrastructure for running highly efficient Mixture of Experts models on diverse hardware platforms. Its modular backend design and automatic selection mechanisms allow ZML to leverage each hardware's strengths and specialized optimizations. By encoding precise layout contracts and unified routing logic, it facilitates maintainable, performant MoE kernel integration and execution.

---

# References and Sources

- `zml/moe/moe.zig` lines 1-161, 22-140  
- `zml/moe/triton.zig` lines 1-109  
- `zml/moe/triton_kernels/triton_kernels.zig` lines 1-152  
- `zml/moe/cute_kernels/moe.zig` lines 1-157  
- `zml/moe/fused_experts.zig` lines 1-138  
- `zml/moe/cutlass_flashinfer.zig` lines 1-208  
- `zml/moe/metal.zig` lines 1-189  
- `examples/llm/models/qwen3_5_moe/inference.zig` (summary usages)  
- `examples/llm/models/qwen3_5_moe/model.zig` (contextual usage of Backend.auto)  

This document references these source files for detailed implementation and API exposition.

---

# Page: Attention Backends

# Attention Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/cute/builder.zig](kernels/cute/builder.zig)
- [mlir/dialects/llvm_dialect.zig](mlir/dialects/llvm_dialect.zig)
- [mlir/dialects/nvvm.zig](mlir/dialects/nvvm.zig)
- [platforms/cuda/flashattn/BUILD.bazel](platforms/cuda/flashattn/BUILD.bazel)
- [platforms/cuda/flashattn/flashattn.zig](platforms/cuda/flashattn/flashattn.zig)
- [platforms/tpu/ragged_paged.zig](platforms/tpu/ragged_paged.zig)
- [third_party/flashattn/BUILD.bazel](third_party/flashattn/BUILD.bazel)
- [third_party/flashattn/flashattention.BUILD.bazel](third_party/flashattn/flashattention.BUILD.bazel)
- [third_party/flashattn/repo.bzl](third_party/flashattn/repo.bzl)
- [zml/attention.zig](zml/attention.zig)
- [zml/attention/attnd.zig](zml/attention/attnd.zig)
- [zml/attention/cute_kernels/flashmla_sm100.zig](zml/attention/cute_kernels/flashmla_sm100.zig)
- [zml/attention/cute_kernels/sparse_mla.zig](zml/attention/cute_kernels/sparse_mla.zig)
- [zml/attention/flashattn.zig](zml/attention/flashattn.zig)
- [zml/attention/metal_attention.zig](zml/attention/metal_attention.zig)
- [zml/attention/nki/attention.zig](zml/attention/nki/attention.zig)
- [zml/attention/paged_attention.zig](zml/attention/paged_attention.zig)
- [zml/attention/sparse_mla.zig](zml/attention/sparse_mla.zig)
- [zml/attention/tpu_attention.zig](zml/attention/tpu_attention.zig)
- [zml/attention/triton_attention.zig](zml/attention/triton_attention.zig)
- [zml/attention/triton_kernels/unified_attention.zig](zml/attention/triton_kernels/unified_attention.zig)
- [zml/attention/triton_kernels/unified_sparse_mla.zig](zml/attention/triton_kernels/unified_sparse_mla.zig)

</details>



ZML provides a multi-tiered attention subsystem designed for high-performance transformer inference. It balances hardware portability and maximal efficiency by abstracting various attention kernel backends. This subsystem covers paged attention dispatch, FlashAttention-2/3 CUDA kernels, the Triton unified attention backend, sparse MLA kernels via CuTe and Fly DSLs, TPU Mosaic ragged paged attention, Metal backends for Apple GPUs, the NKI backend for AWS Neuron accelerators, the `attnd` network backend, and automatic backend selection.

---

## Overview

The attention subsystem is divided into two primary categories:

1. **Standard Attention**  
   These are typical transformer causal attention kernels for sequence-to-sequence operations. They include:
   - Vanilla XLA-based implementations (`sdpa`)
   - FlashAttention-2 and FlashAttention-3 CUDA kernels
   - Neuron-based NKI kernels for AWS Trainium/Inferentia
   - `attnd` remote execution network backend
   - Apple Metal custom calls
   
2. **Paged Attention**  
   Specialized for LLM inference with paged KV caches, enabling efficient long-sequence processing. Supported on:
   - Triton (CUDA, ROCm, OneAPI)
   - FlashAttention-2/3 CUDA variants
   - Mosaic TPU ragged paged attention kernels
   - Apple Metal
   
---

## Attention Dispatch Flow

The following diagram connects natural language user calls down to specific backend implementations via the ZML attention system. It bridges naming used in high-level systems vs. internal code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NN_Attn["zml.nn.attention"]
        Paged_Attn["zml.nn.pagedAttention"]
    end

    subgraph "Code Entity Space: Standard Attention"
        Backend_Auto["attention.Backend.auto(platform)"]
        Fn_Attn["attention.attention(q, k, v, token_index, metadata, parameters)"]
        Params_Union["attention.Parameters (union)"]
    end

    subgraph "Code Entity Space: Paged Attention"
        Paged_Backend_Auto["paged_attention.Backend.auto(platform)"]
        Paged_Opts["paged_attention.Options"]
        Paged_Params["paged_attention.Parameters"]
        Paged_Kernel["paged_attention.pagedAttention(...)"]
    end

    subgraph "Hardware Backends: Standard"
        SDPA["zml.nn.sdpa (XLA/Vanilla)"]
        FA2["flashattn.fa2.attention (CUDA FA2)"]
        FA3["flashattn.fa3.attention (CUDA FA3)"]
        NKI["nki.attention (Neuron)"]
        Attnd["attnd.causalAttention (Network)"]
        Metal_Fa["metal (Apple Metal Custom Call)"]
    end

    subgraph "Hardware Backends: Paged"
        Triton["triton (CUDA/ROCm/OneAPI Unified Attention)"]
        FlashAttn2["flashattn.paged_fa2"]
        FlashAttn3["flashattn.paged_fa3"]
        MosaicTPU["mosaic_tpu (TPU)"]
        Metal_Paged["metal.paged"]
        StableHLO["stablehlo (CPU fallback)"]
    end

    NN_Attn --> Fn_Attn
    Fn_Attn --> Backend_Auto
    Backend_Auto --> SDPA
    Backend_Auto --> FA2
    Backend_Auto --> FA3
    Backend_Auto --> NKI
    Backend_Auto --> Attnd
    Backend_Auto --> Metal_Fa

    Paged_Attn --> Paged_Kernel
    Paged_Kernel --> Paged_Backend_Auto
    Paged_Backend_Auto --> Triton
    Paged_Backend_Auto --> FlashAttn2
    Paged_Backend_Auto --> FlashAttn3
    Paged_Backend_Auto --> MosaicTPU
    Paged_Backend_Auto --> Metal_Paged
    Paged_Backend_Auto --> StableHLO
```

---

## Backend Selection Mechanism

ZML automatically selects the appropriate backend based on the hardware platform and kernel support.

### Standard Attention Backends (`zml/attention.zig`):

| Backend     | Platform       | Notes                                                   | Code Entity                                |
|-------------|----------------|---------------------------------------------------------|--------------------------------------------|
| `vanilla`   | CPU / Others   | Default XLA-based SDPA implementation                   | `attention.Backend.vanilla` [zml/attention.zig:19-49]() |
| `cuda_fa2`  | CUDA (Ampere+) | FlashAttention-2 CUDA                                    | `flashattn.fa2.attention` [zml/attention.zig:23-34]()    |
| `cuda_fa3`  | CUDA (Hopper)  | FlashAttention-3 CUDA                                    | `flashattn.fa3.attention` [zml/attention.zig:31-32]()    |
| `nki`       | Neuron         | AWS Trainium/Inferentia via NKI kernels                  | `nki.attention` [zml/attention.zig:43]()                 |
| `attnd`     | Network        | UDP-based network execution                               | `attnd.causalAttention` [zml/attention/attnd.zig:140-186]() |
| `metal_fa`  | Apple Metal    | Metal custom calls on Apple GPUs                          | `metal` backend [zml/attention.zig:44]()                  |

### Paged Attention Backends (`zml/attention/paged_attention.zig`):

| Backend       | Platform             | Notes                                         | Code Entity                                       |
|---------------|----------------------|-----------------------------------------------|--------------------------------------------------|
| `triton`      | CUDA, ROCm, OneAPI   | Triton-based unified attention kernel         | `paged_attention.Backend.triton` [zml/attention/paged_attention.zig:22-28]() |
| `cuda_fa2`    | CUDA (Ampere+)       | FlashAttention-2 paged attention               | `flashattn.paged_fa2` [zml/attention/paged_attention.zig:22-28]()             |
| `cuda_fa3`    | CUDA (Hopper)        | FlashAttention-3 paged attention               | `flashattn.paged_fa3` [zml/attention/paged_attention.zig:22-28]()             |
| `mosaic_tpu`  | TPU                  | Mosaic TPU ragged paged KV-cache attention     | `tpu.mosaic_tpu` [zml/attention/paged_attention.zig:26]()                    |
| `metal`       | Apple Metal           | Metal paged attention kernels                   | `metal.paged` [zml/attention/paged_attention.zig:27]()                       |
| `stablehlo`   | CPU                   | CPU fallback using stablehlo kernels            | [zml/attention/paged_attention.zig:28]()                                     |

The backend auto-selection inspects the platform target and CUDA compute capability for CUDA backends ([zml/attention/paged_attention.zig:30-40]()).

---

## Detailed Backend Descriptions

### Paged Attention Subsystem

The **paged attention** mechanism supports splitting queries into pages for efficient KV cache reuse, critical in LLM inference. The dispatcher abstracts between multiple backends like FlashAttention, Triton, TPU Mosaic, Metal, and stablehlo for CPU fallback.

- The `Backend` enum consolidates all paged attention backends.
- The `Options` union provides backend-specific configuration.
- A factory method `Options.fromBackend()` converts generalized args into backend-specific options.
- Parameters are initialized per selected backend using `Parameters.init`.
- Available backends are queried per-platform with `Backend.isAvailable` [zml/attention/paged_attention.zig:20-105]().

---

### FlashAttention-2 and -3 CUDA Kernels

ZML integrates FlashAttention via PJRT custom calls. It wraps native CUDA FlashAttention shared libraries for both FA2 and FA3 variants, providing:

- Tensor wrappers to convert `zml.Tensor` to `flashattn.Tensor` [zml/attention/flashattn.zig:42-61]().
- FFI registration through `Wrapper` structs with `register` methods [zml/attention/flashattn.zig:126-143]().
- Execution handlers calling into FlashAttention CUDA functions like `fa2_mha_varlen_fwd` (FA2 varlen forward) and `fa3_mha_fwd` (FA3 forward) [zml/attention/flashattn.zig:172-207]().
- Runtime library loading handles architecture-specific shared library locations [platforms/cuda/flashattn/flashattn.zig:109-125]().

---

### Triton Unified Attention Backend

The Triton backend implements a flexible CUDA- and ROCm-capable unified attention kernel offering both:

- **2D kernel path**: for prefill or large batches with a single launch dimension.
- **3D split-K kernel path**: for decode workloads with split K-dimension partial reductions, improving occupancy and utilizing shared memory effectively.

Key details:

- Kernel selection logic in `use2dKernel` that accounts for batch size, platform, and decode/prefill mode [zml/attention/triton_attention.zig:20-31]().
- Specialized configurations tuned for different hardware (e.g., GB300 compute capability support) and head dimensions [zml/attention/triton_attention.zig:33-104]().
- Launch configuration `Config2D` and `Config3D` structures define kernel launch shapes, warp counts, and tiling [zml/attention/triton_attention.zig:33-170]().
- Function `getCuCount()` obtains CUDA core counts to balance kernel parallelism [zml/attention/triton_attention.zig:171-175]().
- The kernels are written as MLIR-based Triton DSL kernels, allowing efficient register and shared memory use [zml/attention/triton_kernels/unified_attention.zig]().
- Intel OneAPI specialization uses a modified 3D kernel variant to avoid register spills on SIMD16 hardware [zml/attention/triton_kernels/unified_attention_oneapi.zig:10-20]().

---

### Sparse Multi-Head Local Attention (MLA)

Sparse MLA kernels use approximate top-k or locality principles to accelerate large-scale attention computation by focusing on a subset of tokens.

- Backends include: Triton, Fly (AMD-specific), and CuTe DSL implementations [zml/attention/sparse_mla.zig:10-46]().
- Backend selection picks Fly for AMD gfx942 + bf16 or CuTe if supported by CUDA; otherwise defaults to Triton.
- The Triton Sparse MLA kernels operate in 2D and 3D launch modes for different workloads [zml/attention/triton_kernels/unified_sparse_mla.zig]().
- These kernels compute sparse attention efficiently over paged latent caches, handling top-k indices and active query counts.
- Extensive tuning and launch configuration heuristics adapt block sizes and tile sizes depending on GPU capabilities and workload parameters [zml/attention/sparse_mla.zig:60-153]().

---

### Mosaic TPU Attention Backend

For TPU platforms, ZML uses a specialized ragged paged attention kernel implemented using Mosaic TPU kernels with the following features:

- Maintains GPU-like KV cache paging semantics, but adapted for TPU memory architecture [zml/attention/tpu_attention.zig:19-176]().
- Requires alignment of head dimensions to 128 for efficient TPU vector memory utilization.
- Uses auxiliary `block_table`, `seq_lens`, and `query_start_len` tensors to navigate sequences and paged indices.
- Kernel invocation uses MLIR custom call operations with ragged sequence metadata passed via kernel config [platforms/tpu/ragged_paged.zig]().
- The backend supports prefill and decode modes and handles padding and reshaping of query heads before kernel call.

---

### Metal Backend (Apple Silicon)

ZML supports Apple's Metal GPU backend for FlashAttention-like operations.

- Includes Metal paged attention kernels accessible via PJRT custom calls [zml/attention/metal_attention.zig]() and registered in paged attention.
- `Backend.auto()` returns the Metal backend for `.metal` platform targets.
- Supports both standard and paged attention modes with kernel registration done during platform initialization [zml/attention/paged_attention.zig:27-28]().

---

### NKI Backend (AWS Neuron)

For AWS Trainium and Inferentia accelerators, the NKI backend implements native attention:

- Exposed as `nki.attention` with parameter struct and initialization wrapping Neuron SDK kernels [zml/attention/nki/attention.zig]().
- Integrated into the standard attention `Backend` enum.
- Optimized to run causal attention compatible with AWS Neuron runtime expectations.

---

### attnd Network Backend

The `attnd` backend provides attention via a remote server over UDP:

- Used for experimentation and scaling attention out over a network.
- Q, K, V tensor slices and metadata are packed into a network buffer minimizing host-device transfers.
- The custom call is marked as `compute_on_host`, enabling CPU-side networking [zml/attention/attnd.zig:140-186]().
- Packet splitting based on MTU is implemented to handle large attention queries [zml/attention/attnd.zig:34-46]().

---

### Backend.auto() Example Dispatch Logic

The `Backend.auto()` methods select the ideal backend given platform capabilities:

- Standard attention:

```zig
pub fn auto(platform: *const zml.Platform) Backend {
    return switch (platform.target) {
        .cuda => {
            const cc = zml.platform.cuda.computeCapability(platform) orelse return .vanilla;
            if (cc.eql(.{ .major = 9, .minor = 0 })) .cuda_fa3 else .cuda_fa2
        },
        .neuron => .nki,
        .metal => .metal_fa,
        .cpu, .rocm, .tpu, .oneapi => .vanilla,
    };
}
```

- Paged attention:

```zig
pub fn auto(platform: *const zml.Platform) Backend {
    return switch (platform.target) {
        .cuda => .triton,
        .rocm => .triton,
        .oneapi => .triton,
        .tpu => .mosaic_tpu,
        .metal => .metal,
        .cpu => .stablehlo,
        .neuron => stdx.debug.panic("Paged attention not supported"),
    };
}
```

These auto-selection routines allow ZML clients to remain platform-agnostic while using optimal implementations.

---

# Summary Table of Attention Backends

| Backend Category | Backend Enum           | Platform(s)                           | Implementation Detail                                              | Code Reference                           |
|------------------|-----------------------|-------------------------------------|-------------------------------------------------------------------|----------------------------------------|
| Standard         | `vanilla`             | CPU, ROCm, OneAPI, TPU fallback     | Pure ZML neural net SDPA using XLA                               | `attention.zig` [161-172]()            |
| Standard         | `cuda_fa2`            | CUDA Ampere+                        | FlashAttention-2 CUDA Kernels                                    | `flashattn.fa2` [10-207]()             |
| Standard         | `cuda_fa3`            | CUDA Hopper (SM90)                  | FlashAttention-3 CUDA Kernels                                    | `flashattn.fa3` [10-207]() (implied)  |
| Standard         | `nki`                 | AWS Neuron                         | Native NKI kernels for Trainium/Inferentia                       | `nki/attention.zig`                    |
| Standard         | `attnd`               | Network                           | Remote UDP-based attention server                                | `attnd.zig` [140-186]()                |
| Standard         | `metal_fa`            | Apple Metal/GPU                   | Metal GPU flash attention kernels                                | `metal_attention.zig`                  |
| Paged            | `triton`              | CUDA, ROCm, OneAPI                | Triton unified paged attention kernels                           | `triton_attention.zig`                 |
| Paged            | `cuda_fa2` / `cuda_fa3` | CUDA                          | FlashAttention paged attention variants                          | `paged_attention.zig`                  |
| Paged            | `mosaic_tpu`          | TPU                              | Mosaic TPU ragged paged attention                                | `tpu_attention.zig`                    |
| Paged            | `metal`               | Apple Metal                      | Metal paged attention kernels                                    | `metal_attention.zig`                  |
| Paged            | `stablehlo`           | CPU fallback                    | StableHLO CPU fallback for paged attention                       | `paged_attention.zig`                  |

---

## Key Files and Classes

| Purpose                            | File                                    | Key Types / Functions                          |
|----------------------------------|-----------------------------------------|-----------------------------------------------|
| Paged Attention Dispatcher       | `zml/attention/paged_attention.zig`   | `Backend`, `Options`, `Parameters`, `auto()`|
| FlashAttention CUDA Integration  | `zml/attention/flashattn.zig`          | `Wrapper`, `fa2`, `fa3`, `toFlashattnTensor`|
| Triton Unified Attention         | `zml/attention/triton_attention.zig`  | `Config2D`, `Config3D`, `use2dKernel()`      |
| TPU Mosaic Ragged Attention      | `zml/attention/tpu_attention.zig`     | `mosaic_tpu`, `PreparedInputs`                |
| Sparse MLA Kernels               | `zml/attention/sparse_mla.zig`         | `Backend`, `Options`, `pagedAttention()`     |
| Network `attnd` Backend          | `zml/attention/attnd.zig`               | `causalAttention()`, packet handling          |
| Metal Attention Backend          | `zml/attention/metal_attention.zig`    | `paged`, `Options`                             |
| Neuron NKI Backend              | `zml/attention/nki/attention.zig`      | `attention()`                                 |

---

# Diagrams Bridging System and Code Entities

### Diagram 1: Standard Attention Backends and Corresponding Code Entities

```mermaid
graph TD
    NN_Attn["zml.nn.attention()"]
    Attention_Fn["attention.attention(...)"]
    Backend_Auto["attention.Backend.auto(platform)"]

    subgraph Backends
        Vanilla["vanilla (CPU fallback)"]
        FA2["cuda_fa2 (FlashAttention-2)"]
        FA3["cuda_fa3 (FlashAttention-3)"]
        NKI["nki (AWS Neuron)"]
        Attnd["attnd (Network)"]
        Metal_Fa["metal_fa (Apple Metal)"]
    end

    NN_Attn --> Attention_Fn --> Backend_Auto
    Backend_Auto --> Vanilla
    Backend_Auto --> FA2
    Backend_Auto --> FA3
    Backend_Auto --> NKI
    Backend_Auto --> Attnd
    Backend_Auto --> Metal_Fa
```

### Diagram 2: Paged Attention Dispatcher and Backends

```mermaid
graph TD
    Paged_Attn["zml.nn.pagedAttention()"]
    Paged_Fn["paged_attention.pagedAttention(...)"]
    Paged_Backend_Auto["paged_attention.Backend.auto(platform)"]

    subgraph Paged_Backends
        Triton["triton (CUDA/ROCm/OneAPI)"]
        FA2_Paged["cuda_fa2 (FlashAttention-2 paged)"]
        FA3_Paged["cuda_fa3 (FlashAttention-3 paged)"]
        MosaicTPU["mosaic_tpu (TPU)"]
        Metal_Paged["metal (Apple Metal)"]
        StableHLO["stablehlo (CPU fallback)"]
    end

    Paged_Attn --> Paged_Fn --> Paged_Backend_Auto
    Paged_Backend_Auto --> Triton
    Paged_Backend_Auto --> FA2_Paged
    Paged_Backend_Auto --> FA3_Paged
    Paged_Backend_Auto --> MosaicTPU
    Paged_Backend_Auto --> Metal_Paged
    Paged_Backend_Auto --> StableHLO
```

---

# Conclusion

The ZML attention subsystem delivers a hardware-adaptive, extensible framework for transformer attention computation. It supports a broad spectrum of platforms—from CPU and CUDA GPUs to TPUs, Metal GPUs, and AWS Neuron accelerators—via modular backend implementations. Paged attention support enables efficient LLM inference with KV caching, optimized per hardware with native and DSL-generated kernels.

This layered design allows ZML clients to seamlessly invoke high-performance attention without manually selecting or implementing backend-specific code, promoting scalability and future extensibility with minimal overhead.

---

Sources:  
- [zml/attention/paged_attention.zig:1-186]()  
- [zml/attention/flashattn.zig:1-207]()  
- [zml/attention/triton_attention.zig:1-175]()  
- [zml/attention/tpu_attention.zig:1-176]()  
- [zml/attention/zml/attention.zig:19-176]()  
- [zml/attention/sparse_mla.zig:1-153]()  
- [zml/attention/attnd.zig:140-186]()  
- [zml/attention/metal_attention.zig]()  
- [zml/attention/nki/attention.zig]()  
- [platforms/tpu/ragged_paged.zig:6-42]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/llm/chat.zig](examples/llm/chat.zig)
- [examples/llm/main.zig](examples/llm/main.zig)
- [examples/llm/models/common.zig](examples/llm/models/common.zig)
- [examples/llm/models/lfm2_tests.zig](examples/llm/models/lfm2_tests.zig)
- [examples/llm/models/llama_tests.zig](examples/llm/models/llama_tests.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page provides a high-level overview of the example applications included in the ZML repository. These examples demonstrate practical usage patterns for defining models, loading weights from various formats, compiling for hardware acceleration, and executing inference.

For detailed implementation guides, see the child pages:
- [MNIST, Benchmark, Sharding and IO Examples](#6.1) — Walkthrough of the smaller examples: MNIST digit classifier, the benchmark harness, the sharding demo, and the examples/io playground CLI.
- [LLM Inference Framework](#6.2) — Comprehensive guide to running LLMs via examples/llm: main.zig CLI, chat interface, common model utilities, prefill vs generation, streaming, and the Session/inference pattern.
- [Hugging Face Integration](#6.3) — Explain integration with Hugging Face Hub: downloading via bazel run //tools/hf, gated models and access tokens, path conventions, and the hf VFS backend for streaming weights.

---

## Overview

ZML ships with a variety of example applications to showcase its flexibility and performance across different AI workloads. These range from classic digit classification using simple MLPs to highly optimized large language model (LLM) inference pipelines leveraging distributed execution and multiple backends.

The examples share common patterns such as:
- Loading model weight metadata via `zml.safetensors.TensorRegistry`
- Mapping weights to model structs via `zml.io.TensorStore.View`
- Compiling functions to hardware-executable modules through `zml.Platform.compile` or `compileFn`
- Bufferizing weights and inputs for accelerated inference (`zml.mem.bufferize`, `zml.Buffer`)
- Using explicit or auto-selected sharding strategies with `zml.Sharding`
- Running inference and fetching results from buffers

This parent page introduces these examples at a high level and bridges the conceptual workflow with code entities, linking down to each example’s deep dive page.

---

## Available Examples

Below is a summary of key example applications:

| Example          | Usage                             | Description                     | Key Highlights                                  |
|------------------|---------------------------------|---------------------------------|------------------------------------------------|
| **MNIST**        | `bazel run //examples/mnist`     | Handwritten digit classification | Simple MLP, Safetensors weight loading, `argMax` digit recognition [examples/mnist/mnist.zig:12-73]() |
| **Benchmark**    | `bazel run //examples/benchmark` | Matrix multiplication performance | Explicit sharding, GFLOP/s reporting [examples/benchmark/main.zig:7-97]() |
| **Sharding Demo**| `bazel run //examples/sharding`  | Sharding mesh and manual computation demo | Mesh topologies, sharding partitioners, manualComputation example [examples/sharding/main.zig:14-205]() |
| **LLM**          | `bazel run //examples/llm`       | Large Language Model chat interface | Supports LLaMA, Qwen, LFM architectures, interactive REPL, streaming, prefill vs decode [examples/llm/main.zig:16-181]() |
| **LLM Tests**    | (see child pages)                | Per-model activation tests       | LLaMA, LFM2 validation with activation safetensors [examples/llm/models/llama_tests.zig:29-86](), [examples/llm/models/lfm2_tests.zig:31-134]() |

Hardware acceleration and multi-device execution are fully supported across these examples, with options to enable CUDA, ROCm, TPU, Metal, and others via Bazel build flags.

---

## Common Workflow Pattern

Most examples follow a consistent lifecycle bridging natural language AI concepts to concrete code modules:

### Execution Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph Setup
        InitPlatform["zml.Platform.auto()"]
        LoadRegistry["zml.safetensors.TensorRegistry.fromPath()"]
        InitTensorStore["zml.io.TensorStore.fromRegistry()"]
        InitModel["Model.init(store.view())"]
    end

    subgraph Compilation
        CompileFn["platform.compile() or compileFn()"]
        LoadBuffers["zml.io.Loader.load() and await()"]
    end

    subgraph Inference
        CreateInput["zml.Buffer.fromSlice()"]
        PrepareArgs["zml.Exe.args() and set()"]
        CallExecute["zml.Exe.call()"]
        FetchOutput["zml.Buffer.getValue() or await()"]
    end

    InitPlatform --> LoadRegistry
    LoadRegistry --> InitTensorStore
    InitTensorStore --> InitModel

    InitModel --> CompileFn
    CompileFn --> LoadBuffers

    LoadBuffers --> CreateInput
    CreateInput --> PrepareArgs
    PrepareArgs --> CallExecute
    CallExecute --> FetchOutput
```

This standard flow cleanly separates:
- Platform and input/output abstraction
- Model weight loading and bufferization
- Model compilation and executable creation
- Input preparation and inference execution

Sources: [examples/mnist/mnist.zig:96-156](), [examples/llm/main.zig:86-141](), [examples/benchmark/main.zig:24-80]()

---

## Core Example Architectures

### MNIST: Simple Fully Connected Network

- **Model**: Two dense layers with ReLU activation implemented as a Zig struct containing weights/bias tensors [examples/mnist/mnist.zig:12-37]().
- **Weights**: Loaded from `.safetensors` metadata using `TensorStore.View` creating tensors with correct shape and tags.
- **Inference**: Flattens input image tensor, passes through layers, applies `argMax` to classify digit index [examples/mnist/mnist.zig:66-73]().
- **Execution**: Compiles the forward function using the platform abstraction, loads weights into accelerator buffers, then runs inference with sample input.
- **Utility**: Prints digit image and recognized output on the console [examples/mnist/mnist.zig:159-183]().

---

### LLM Inference Framework

- **Scope**: Runs Transformer LLMs such as LLaMA, Qwen 3.5, and LFM2 from a unified command-line interface supporting local and remote weight loading [examples/llm/main.zig:16-181]().
- **Model Loading**: Uses VFS for local, Hugging Face, S3 or GCS storage; metadata loaded via `safetensors` registry and buffers loaded in parallel.
- **Compilation**: Separate compilation stages for prefill (prompt processing) and decode (token generation) phases.
- **Session Pattern**: Maintains persistent KV-cache and execution state for streaming generation [examples/llm/chat.zig:25-118]().
- **Interactive REPL**: Supports interactive chat with prompt history and real-time output streaming.
- **Attention Backend**: Supports multiple backends including FlashAttention, attnd network, CUDA kernels; auto-selects based on target platform.
- **Sharding and Partitioning**: Model tensors distributed over devices using `models.Shardings` for expert and model parallelism.
- **Sampling**: Token generation with configurable strategies like top-k sampling.

**LLM Example Component Mapping**

```mermaid
graph LR
    subgraph CodeEntities
        LM[LoadedModel: models.LoadedModel]
        CM[CompiledModel: models.CompiledModel]
        Chat[Chat Session: chat.Chat / models.Session]
        Tokenizer[zml.tokenizer.Tokenizer]
    end

    subgraph FunctionalRoles
        Conf[Model Config Parsing]
        Exec[Prefill & Decode Executables]
        State[KV-Cache & Context State]
        Loop[Token Generation Loop]
    end

    LM --> Conf
    CM --> Exec
    Chat --> State
    Chat --> Loop
    Tokenizer --> Loop
```

Sources: [examples/llm/main.zig:58-141](), [examples/llm/chat.zig:25-118]()

---

### Benchmark: Performance Measurement with Explicit Sharding

- Implements a large square matrix multiplication using dot product defined over explicitly sharded tensors.
- Defines sharding strategies for matrices on a logical mesh to demonstrate distributed workload [examples/benchmark/main.zig:29-38]().
- Measures execution time and calculates GFLOP/s to report performance metrics.
- Validates tensor creation with replicated and partitioned shardings [examples/benchmark/main.zig:80-96]().

---

### Sharding Demo: Mesh and Partitioning Exploration

- Demonstrates mesh topology creation, including a mock 3D torus mesh for distributed devices [examples/sharding/main.zig:113-138]().
- Defines a minimal model and applies explicit sharding annotations to tensor dimensions.
- Uses `manualComputation` to perform custom computations across sharded tensors.
- Command line options to set partitioning strategies (`shardy` vs `gspmd`) and mesh types (`auto` vs `mock`).

---

## Summary of Key Code Entities in Examples

| Entity                         | Role                                               | Location/Example Use                            |
|-------------------------------|----------------------------------------------------|-----------------------------------------------|
| `zml.Platform`                | Hardware abstraction, platform initialization       | [examples/mnist/mnist.zig:96]()                |
| `zml.safetensors.TensorRegistry` | Loads tensor metadata from safetensors files        | [examples/mnist/mnist.zig:87-88]()             |
| `zml.io.TensorStore.View`     | Maps weights to tensors accessible by name prefixes | [examples/mnist/mnist.zig:91-93]()             |
| `ModelStruct.init()`          | Instantiates model tensors using TensorStore.View   | [examples/mnist/mnist.zig:32-37]()             |
| `zml.io.Loader`               | Asynchronous load and transfer of weights to device | [examples/mnist/mnist.zig:49-56]()             |
| `zml.Exe`                    | Executable compiled from model functions            | [examples/mnist/mnist.zig:101-106], [examples/llm/main.zig:136-139]() |
| `zml.Buffer`                  | Contains input or output data on device memory      | [examples/mnist/mnist.zig:140]()               |
| `zml.Sharding`                | Defines how tensors are partitioned across devices  | [examples/benchmark/main.zig:29-31](), [examples/sharding/main.zig:196-201]() |
| `zml.tokenizer.Tokenizer`     | Tokenizes text to model token ids                    | [examples/llm/main.zig:133-134]()              |
| `models.LoadedModel`          | Parsed, weight-mapped model abstraction for LLMs   | [examples/llm/main.zig:121]()                   |

---

For detailed explanations and step-by-step walkthroughs of each example application, please refer to the respective child pages:

- [MNIST, Benchmark, Sharding and IO Examples](#6.1)
- [LLM Inference Framework](#6.2)
- [Hugging Face Integration](#6.3)

---

Sources:  
[examples/mnist/mnist.zig:1-157](), [examples/llm/main.zig:1-181](), [examples/llm/chat.zig:1-167](), [examples/benchmark/main.zig:1-97](), [examples/sharding/main.zig:1-205]()

---

# Page: MNIST, Benchmark, Sharding and IO Examples

# MNIST, Benchmark, Sharding and IO Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [examples/benchmark/main.zig](examples/benchmark/main.zig)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [examples/mnist/mnist.zig](examples/mnist/mnist.zig)
- [examples/sharding/main.zig](examples/sharding/main.zig)
- [tools/zls.sh](tools/zls.sh)
- [zml/Sharding.zig](zml/Sharding.zig)
- [zml/exe.zig](zml/exe.zig)
- [zml/io.zig](zml/io.zig)
- [zml/mem.zig](zml/mem.zig)
- [zml/safetensors.zig](zml/safetensors.zig)
- [zml/zml.zig](zml/zml.zig)

</details>



This page walks through several smaller example applications provided in the ZML repository, demonstrating core ZML features such as model definition, compilation, execution, distributed sharding, benchmarking, and the I/O playground CLI. The examples covered are:

- MNIST digit classifier: a compact neural network example for image classification.
- Benchmark harness: a performance microbenchmark demonstrating sharding and execution.
- Sharding demo: a minimal sharding example showcasing distributed tensor partitioning.
- IO playground: a command line tool for VFS and SafeTensors file interaction.

The examples illustrate typical ZML workflows and show how key components interact in practice.

---

# 1. MNIST Digit Classifier Example

The MNIST example demonstrates a compact handwritten digit classifier using two linear layers implemented with `zml.Tensor`. This example covers model definition, loading SafeTensors metadata, weight transfer to device memory, compilation, and inference execution on a platform-selected accelerator.

Source file: `examples/mnist/mnist.zig`

---

## 1.1 Model Architecture

The MNIST model (`Mnist` struct) composes two fully connected layers (`Layer` nested struct), each with weights and biases represented as `zml.Tensor` instances.

### Structure and Forward Pass

```mermaid
graph TB
    MNIST["Mnist (examples/mnist/mnist.zig:12-74)"]
    FC1["fc1: Layer"]
    FC2["fc2: Layer"]
    LAYER["Layer (16-30)"]
    WEIGHT["weight: zml.Tensor"]
    BIAS["bias: zml.Tensor"]
    FORWARD["forward(input) -> Tensor"]

    MNIST --> FC1
    MNIST --> FC2

    FC1 --> LAYER
    FC2 --> LAYER
    LAYER --> WEIGHT
    LAYER --> BIAS
    LAYER --> FORWARD

    INPUT["Input image: 28x28 u8"]
    FLATTEN["flatten()"]
    CONVERT["convert(.f32)"]
    TAGS["withTags(.{.d})"]
    FC1_FORWARD["fc1.forward()"]
    FC2_FORWARD["fc2.forward()"]
    ARGMAX["argMax(0)"]
    OUTPUT["Output: u8 digit"]

    INPUT --> FLATTEN --> CONVERT --> TAGS --> FC1_FORWARD --> FC2_FORWARD --> ARGMAX --> OUTPUT
```

- Each `Layer` applies a matrix multiplication with `weight.dot(input, .d)`, adds `bias`, applies `relu()`, and tags the output dimensions.
- The model's `forward(input)` flattens and converts the input, then sequentially forwards through the layers, finally performing `argMax` to select the predicted digit.

---

## 1.2 Model Definition Code Highlights

- The `Layer` struct defines `weight` and `bias` tensors, initialized using a `TensorStore.View` to map SafeTensors entries by key prefix:

```zig
const Layer = struct {
    weight: zml.Tensor,
    bias: zml.Tensor,

    pub fn init(store: zml.io.TensorStore.View) Layer {
        return .{
            .weight = store.createTensor("weight", .{ .d_out, .d }, .replicated),
            .bias = store.createTensor("bias", .{ .d_out }, .replicated),
        };
    }

    pub fn forward(self: Layer, input: zml.Tensor) zml.Tensor {
        return self.weight.dot(input, .d).add(self.bias).relu().withTags(.{ .d });
    }
};
```

- The top-level `Mnist` struct nests two layers (`fc1` and `fc2`) each created from decorated views:

```zig
pub const Mnist = struct {
    fc1: Layer,
    fc2: Layer,

    pub fn init(store: zml.io.TensorStore.View) Mnist {
        return .{
            .fc1 = .init(store.withPrefix("fc1")),
            .fc2 = .init(store.withPrefix("fc2")),
        };
    }

    /// Forward pass: flatten input, convert, sequential layer forwarding, argMax prediction
    pub fn forward(self: Mnist, input: zml.Tensor) zml.Tensor {
        var x = input.flatten().convert(.f32).withTags(.{ .d });
        const layers: []const Layer = &.{ self.fc1, self.fc2 };
        for (layers) |layer| {
            x = layer.forward(x);
        }
        return x.argMax(0).indices.convert(.u8);
    }
};
```

---

## 1.3 Execution Workflow

The `main` function embodies the full execution flow:

```mermaid
flowchart TB
    MAIN["main() (examples/mnist/mnist.zig:76-157)"]
    REGISTRY["Load SafeTensors registry (safetensors.TensorRegistry.fromPath) (87)"]
    STORE["Create TensorStore (TensorStore.fromRegistry) (91)"]
    MNIST_INIT["Initialize Mnist model (Mnist.init) (93)"]
    PLATFORM["Auto-select platform (Platform.auto) (96)"]
    COMPILE["Compile model (platform.compile) (105)"]
    LOAD_WEIGHTS["Load model weights (mnist_model.load) (116)"]
    DATASET["Open dataset file (t10k-images-idx3-ubyte) (127)"]
    READ_SAMPLE["Read random digit image (138)"]
    INPUT_BUFFER["Create input zml.Buffer (140)"]
    ARGS_CREATE["Create exe arguments (120)"]
    SET_ARGS["Set exe arguments (145)"]
    EXECUTE["Execute compiled model (exe.call) (146)"]
    GET_RESULT["Get output buffer (147)"]
    PRINT["Print recognized digit (156)"]

    MAIN --> REGISTRY --> STORE --> MNIST_INIT --> PLATFORM --> COMPILE --> LOAD_WEIGHTS --> DATASET
    DATASET --> READ_SAMPLE --> INPUT_BUFFER --> ARGS_CREATE --> SET_ARGS --> EXECUTE --> GET_RESULT --> PRINT
```

- Loads model metadata via `safetensors.TensorRegistry.fromPath`
- Uses `TensorStore` to map keys for tensor creation in the model.
- Auto-detects and initializes hardware accelerator platform.
- Compiles the `forward` method JIT-style for device execution.
- Loads model weights asynchronously via `zml.io.Loader`.
- Reads a random input digit image from the MNIST test dataset file.
- Wraps input data into a sharded buffer for execution.
- Executes inference and collects the output buffer.
- Displays the recognized digit as ASCII art.

---

## 1.4 TensorStore and SafeTensors Integration

The example relies on `zml.io.TensorStore` abstraction for mapping model weight names to device buffers:

- `TensorRegistry` parses the SafeTensors header file to enumerate tensors and their metadata.
- `TensorStore` provides `View` abstractions with hierarchical prefixes to match submodules (`fc1.weight`, `fc2.bias`).
- Tensors are created with sharding strategies (`.replicated`) reflecting no splitting across devices.
- The model load phase uses `zml.io.Loader` to asynchronously transfer weight data to device memory.

---

## 1.5 Input Visualization

The example includes an ASCII visualization (`printDigit` function) that renders the 28×28 input image in the terminal. Pixel intensity is mapped visually:

- Very bright (>240): `"**"`
- Bright (>225): `"oo"`
- Medium (>210): `".."`  
- Otherwise blank `"  "`

Example:

```
|                       |     ###     |
|                       |    #   #    |
|                       |   #     #   |
|                       |   #     #   |
|                       |   #     #   |
|                       |    #   #    |
|                       |     ###     |
```

---

## 1.6 Build and Run

The example is built and run using Bazel:

```
bazel run //examples/mnist -- /path/to/model.safetensors /path/to/t10k-images-idx3-ubyte
```

Replace `/path/to/model.safetensors` and `/path/to/t10k-images-idx3-ubyte` with your local paths.

---

# 2. Benchmark Example

The benchmark example provides a microbenchmark for matrix multiplication via `zml.Tensor.dot`, illustrating performance measurement, sharding, and execution.

Source: `examples/benchmark/main.zig`

---

## 2.1 Benchmark Function

```zig
pub fn benchmark(a: zml.Tensor, b: zml.Tensor) zml.Tensor {
    return a.dot(b, .k).withPartitioning(.{ .m = .m, .n = .replicated });
}
```

- Takes two tensors `a` and `b`.
- Performs dot product along the `.k` axis.
- Applies partitioning: `.m` dimension sharded along model dimension, `.n` dimension replicated.

---

## 2.2 Execution Flow

1. Parse CLI args for matrix size and data type.
2. Auto-select platform and register a sharding mesh with logical axes `.m` and `.n`.
3. Define shapes for `a` and `b` tensors, partitioned appropriately.
4. Compile benchmark function via `platform.compileFn`.
5. Create random input buffers for `a` and `b`.
6. Prepare execution arguments and results containers.
7. Run warm-up iteration.
8. Run timed benchmark iteration.
9. Calculate GFLOP/s using FLOP count `2 * size^3`.

---

## 2.3 Diagram of Benchmark Flow

```mermaid
flowchart TB
    CLI["Parse CLI args (4096, f16) (13-18)"]
    PLATFORM["Select platform (Platform.auto) (24)"]
    SHARDING["Register sharding mesh (29-31)"]
    SHAPES["Create shapes a,b (35-38)"]
    TENSORS["Create tensors a,b (40-41)"]
    COMPILE["Compile benchmark function (47)"]
    BUFFERS["Create random buffers (54-57)"]
    ARGS["Create exe args/results (59-63)"]
    EXECUTE["Run benchmark iterations (69-81)"]
    REPORT["Log GFLOPS (89-96)"]

    CLI --> PLATFORM --> SHARDING --> SHAPES --> TENSORS --> COMPILE --> BUFFERS --> ARGS --> EXECUTE --> REPORT
```

---

# 3. Sharding Demo

The `examples/sharding` demo is a minimal example showcasing explicit tensor sharding and manual distributed computation.

Source: `examples/sharding/main.zig`

---

## 3.1 Demo Model and Forward

Model type `DemoModel` has:

- Weight tensor: `w`
- Bias tensor: `b`

Forward pass:

- Converts input to float32.
- Performs dot product with weight (`x.dot(w, .feature)`).
- Adds bias broadcasted over output shape.
- Tags output with partitioning axes `.batch = .data`, `.hidden = .model`.
- Demonstrates manual computation with `ops.manualComputation` involving a gate sigmoid.

---

## 3.2 Sharding Setup

- Supports CLI args for partitioner selection (`shardy` or `gspmd`) and mesh mode (`auto` or `mock`).
- Physical mesh can either be detected automatically or constructed as a torus mock mesh topology.
- Registers a sharding named `"demo_mesh"` with data and model axes.
- Uses sharding to slice tensors appropriately per device and print shard-local results.

---

## 3.3 Demo Usage Diagram

```mermaid
flowchart TB
    PARSE["Parse CLI args (partitioner, mesh) (73-111)"]
    PLATFORM["Initialize platform (Platform.auto with options) (171-172)"]
    PROFILER["Start profiler (180-186)"]
    PARTITIONER["Select partitioner (188-193)"]
    SHARDING["Register sharding 'demo_mesh' (196-199)"]
    MODEL["Create DemoModel (28-30)"]
    INPUT["Create input tensor with sequence buffer (140-155)"]
    EXECUTE["Run forward, print shard output (32-54)"]
```

---

# 4. IO Playground CLI

The IO example in `examples/io` demonstrates Virtual File System (VFS) operations and SafeTensors manipulation via CLI commands.

Source: `examples/io/main.zig`

---

## 4.1 Supported Commands

- `cat`: Print file contents to stdout.
- `tree`: Display directory tree with counts.
- `ls`: List directory.
- `cp`: Copy file.
- `stat`: Show file or directory statistics.
- `realpath`: Resolve and print canonical path.
- `safetensors`: Print SafeTensors tensor hierarchy.
- `load`: Load tensors from a SafeTensors file with sharding (replicated or sharded).

---

## 4.2 VFS Initialization

- Initializes multiple VFS backends: `file`, `https`, `hf` (Hugging Face), `s3`, `gs` (Google Cloud Storage).
- Registers backends with the top-level VFS dispatcher.
- Supports reading files from various remote storage and HTTP(S) protocols.

---

## 4.3 Usage

Typical commands:

```
# Print the first few lines of a remote file
cat https://example.com/file.txt

# List contents of a Hugging Face repository
ls hf://meta-llama/Llama-3.1-8B-Instruct@0e9e39f

# Show tree structure of an S3 bucket prefix
tree s3://noaa-goes19/ABI-Flood-Day-Shapefiles/2025/08

# Load tensors from SafeTensors for testing
load sharded model.safetensors
```

---

# 5. Bridging Natural Language to Code Entities

Below are diagrams mapping conceptual systems and components to key code entities and locations within the ZML codebase, reinforcing understanding and navigation.

---

## 5.1 MNIST Example: Logical Components to Code

```mermaid
graph TB
    subgraph "Conceptual Components"
        Input["Input Image (28x28 u8)"]
        Model["Model: Mnist"]
        Layers["Layers: fc1, fc2"]
        Forward["Forward pass"]
        Weights["Weights & Biases"]
        Compilation["Compilation"]
        Execution["Execution"]
        Output["Output: Recognized Digit"]
    end

    subgraph "Code Entities"
        MNIST["Mnist struct (examples/mnist/mnist.zig:12-74)"]
        LAYER["Layer struct (16-30)"]
        FORWARD_METHOD["Mnist.forward (66-73)"]
        WEIGHT_FIELD["weight: zml.Tensor (20-23)"]
        BIAS_FIELD["bias: zml.Tensor (20-23)"]
        COMPILE_CALL["platform.compile (105)"]
        LOAD_CALL["mnist_model.load (116)"]
        EXE_CALL["exe.call (146)"]
        RESULT_GET["result.getValue(u8) (156)"]
    end

    Input --> MNIST
    MNIST --> Layers
    Layers --> WEIGHT_FIELD
    Layers --> BIAS_FIELD
    MNIST --> FORWARD_METHOD
    FORWARD_METHOD --> COMPILE_CALL
    FORWARD_METHOD --> LOAD_CALL
    COMPILE_CALL --> Execution
    LOAD_CALL --> Execution
    Execution --> EXE_CALL --> RESULT_GET --> Output
```

---

## 5.2 Sharding Example: Logical to Code

```mermaid
graph TB
    subgraph "Logical Concepts"
        Partitioning["Partitioning Strategy"]
        Mesh["Physical & Logical Mesh"]
        Model["Sharded DemoModel"]
        Forward["Forward with manualComputation"]
        Profiler["Profiler Integration"]
    end

    subgraph "ZML Code Entities"
        CLI_ARGS["CliArgs (examples/sharding/main.zig:19-22)"]
        MOCK_MESH["buildMockMesh (113-138)"]
        PLATFORM_CREATE["Platform.auto (171-172)"]
        PROFILER_CREATE["platform.profiler (180-186)"]
        SHARDING_REGISTER["platform.registerSharding (196-199)"]
        DEMO_MODEL["DemoModel struct (24-55)"]
        MODEL_FORWARD["DemoModel.forward (32-53)"]

        MAIN_FUNC["main (158-205)"]
    end

    CLI_ARGS --> MAIN_FUNC
    MOCK_MESH --> MAIN_FUNC --> PLATFORM_CREATE --> PROFILER_CREATE --> SHARDING_REGISTER
    SHARDING_REGISTER --> MODEL_FORWARD
    DEMO_MODEL --> MODEL_FORWARD
    MODEL_FORWARD --> Partitioning
    MOCK_MESH --> Mesh
```

---

# Summary

This page covered four main smaller examples in ZML:

- The **MNIST** digit classifier demonstrates the full loop of model definition, weight loading, compilation, inference, and ASCII visualization.
- The **Benchmark** harness exhibits measuring matrix multiplication throughput with sharding.
- The **Sharding** demo shows explicit mesh creation, sharding registration, and manual multi-device computation.
- The **IO** playground CLI illustrates VFS operations, remote file access, SafeTensors hierarchy introspection, and tensor loading.

These examples serve as concise technical illustrations of common ZML workflows, providing a foundation for exploring larger use cases such as LLM inference.

---

# Sources

- MNIST example: [examples/mnist/mnist.zig:1-157]()
- Benchmark example: [examples/benchmark/main.zig:1-97]()
- Sharding example: [examples/sharding/main.zig:1-205]()
- IO playground: [examples/io/main.zig:1-171]()
- TensorStore & IO internals: [zml/io.zig:1-178]()
- Compilation & Execution: [zml/exe.zig:1-182]()

---

# Page: LLM Inference Framework

# LLM Inference Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llm/BUILD.bazel](examples/llm/BUILD.bazel)
- [examples/llm/chat.zig](examples/llm/chat.zig)
- [examples/llm/main.zig](examples/llm/main.zig)
- [examples/llm/models.zig](examples/llm/models.zig)
- [examples/llm/models/common.zig](examples/llm/models/common.zig)
- [examples/llm/models/lfm2/inference.zig](examples/llm/models/lfm2/inference.zig)
- [examples/llm/models/lfm2/session.zig](examples/llm/models/lfm2/session.zig)
- [examples/llm/models/lfm2_tests.zig](examples/llm/models/lfm2_tests.zig)
- [examples/llm/models/llama/inference.zig](examples/llm/models/llama/inference.zig)
- [examples/llm/models/llama/session.zig](examples/llm/models/llama/session.zig)
- [examples/llm/models/llama_tests.zig](examples/llm/models/llama_tests.zig)
- [examples/llm/models/qwen3_5/inference.zig](examples/llm/models/qwen3_5/inference.zig)
- [examples/llm/models/qwen3_5/session.zig](examples/llm/models/qwen3_5/session.zig)

</details>



The ZML LLM Inference Framework provides a high-performance, extensible system for running Large Language Models (LLMs) optimized across diverse hardware accelerators including CPUs, NVIDIA/AMD GPUs, and TPUs. It is primarily implemented in the `examples/llm/` directory, which contains a production-ready CLI executable (`main.zig`) and modular code for model loading, compilation, execution, and interactive chat.

ZML leverages Zig's powerful compile-time metaprogramming to define model layers which are then compiled through MLIR and PJRT, enabling easy support for multiple LLM architectures and sophisticated kernel backends.

---

## Framework Architecture

The inference system divides LLM execution into clear phases: model discovery and loading, weight management, model compilation, and per-session inference. A separate interactive chat interface connects to the session abstraction for conversational use.

```mermaid
graph TB
    CLI["examples/llm/main.zig"]
    VFS["zml.io.VFS"]
    Registry["zml.safetensors.TensorRegistry"]
    Store["zml.io.TensorStore"]

    subgraph "Model Management"
        Loaded["models.LoadedModel"]
        Compiled["models.CompiledModel"]
        Buffers["models.Buffers"]
    end

    subgraph "Inference and Chat"
        Session["models.Session"]
        Chat["chat.Chat"]
    end
    
    CLI --> VFS
    VFS --> Registry
    Registry --> Store
    Store --> Loaded
    Loaded --> Compiled
    Loaded --> Buffers
    Compiled --> Session
    Buffers --> Session
    Session --> Chat
```

This layered organization separates concerns clearly: filesystem and remote access are handled by the virtual file system (VFS) and tensor registry, weights are managed by the tensor store, models are loaded and compiled by architecture-specific code, and runtime sessions encapsulate inference state and per-token generation logic. The chat module provides an interactive or scripted interface.

**Sources:**  
[examples/llm/main.zig:58-142](), [examples/llm/models.zig:27-140]()

---

## Core Components Overview

| Component            | Code Entity                         | Description                                                      |
|----------------------|-----------------------------------|------------------------------------------------------------------|
| Model Registry       | `zml.safetensors.TensorRegistry`  | Maps tensor names to safe tensor file offsets                     |
| Tensor Store         | `zml.io.TensorStore`               | Read-only view into tensor registry for layer weight access      |
| Loaded Model         | `models.LoadedModel`               | Union over architectures; loads model config and weight layouts  |
| Compiled Model       | `models.CompiledModel`             | Contains compiled kernels for prefill and decode inference stages|
| Model Buffers        | `models.Buffers`                   | Holds device buffers with model weights                           |
| Session              | `models.Session`                   | Runtime inference context with KV cache, RNG, token buffers      |
| Chat Interface       | `chat.Chat`                       | Interactive or script-driven text generation loop                 |

**Sources:** [examples/llm/main.zig:104-140](), [examples/llm/models.zig:27-184]()

---

## Inference Lifecycle

### 1. Model Detection and Loading

ZML automatically detects LLM architecture by reading the `model_type` in the `config.json` within the model repository, supporting multiple architectures seamlessly in one CLI.

```mermaid
graph LR
    Config["config.json"] --> Detect["models.detectModelType"]
    Detect --> Llama["llama.LoadedModel"]
    Detect --> Qwen["qwen3_5.LoadedModel"]
    Detect --> LFM2["lfm2.LoadedModel"]
    Detect --> QwenMoE["qwen3_5_moe.LoadedModel"]
```

This strategy enables the CLI to support LLaMA, Qwen (including mixture-of-experts variants), and LFM2 models via polymorphism.

**Sources:**  
[examples/llm/models.zig:189-193](), [examples/llm/models/common.zig:78-88]()

---

### 2. Compilation: Prefill vs Decode

Execution separates into two kernel types compiled ahead of time:

- **Prefill Kernel**: Processes the entire prompt tokens in parallel, typically of sequence length `seqlen`. This compiles heavy transformer forward passes optimized for batch token input.  
- **Decode Kernel**: Runs token-by-token autoregressive generation using the KV Cache for efficiency, reducing redundant recomputation.

This two-stage approach optimizes latency and throughput for streaming text generation.

```mermaid
flowchart LR
    PromptTokens["Prefill tokens (length = seqlen)"] --> PrefillKernel
    PrefillKernel --> KVCache["KV Cache updated"]
    KVCache --> DecodeKernel["Decode kernel: single token"]
    DecodeKernel --> NextToken["Next token generated"]
```

Each model architecture has its own compilation and kernel runner abstractions tailored to its layer implementations.

**Sources:**  
[examples/llm/models/llama/inference.zig:81-102](), [examples/llm/models/lfm2/inference.zig:67-88](), [examples/llm/models/common.zig:14-43]()

---

### 3. KV Cache Management

Key and value caches are device-resident buffers crucial for efficient decoding:

- Allocated based on the model's sequence length, number of heads, and head dimension.  
- Maintained and updated in place during both prefill and decode phases, enabling incremental generation.  
- Managed within each session for isolation per chat or generation context.

```mermaid
stateDiagram-v2
    [*] --> AllocateCache: Session.init()
    AllocateCache --> UsePrefill
    UsePrefill --> UpdateCache
    UpdateCache --> UseDecode
    UseDecode --> GenerateTokens
    GenerateTokens --> UpdateCache
    GenerateTokens --> [*]
```

**Sources:**  
[examples/llm/models/llama/session.zig:33-35](), [examples/llm/models/lfm2/inference.zig:22-37](), [examples/llm/models/qwen3_5/session.zig:33-34]()

---

## Interactive Chat Interface

The interactive layer is implemented in `chat.Chat`, which:

- Manages persistent history using `linenoise`.  
- Handles tokenization for the initial prompt and subsequent turns via the session interface.  
- Streams tokens as they are decoded, flushing increments to stdout immediately.  
- Supports special tokens for model reasoning (`<think>` tags rendered as dim text).

```mermaid
sequenceDiagram
    participant U as User
    participant C as chat.Chat
    participant S as models.Session
    participant K as KernelExe (Compiled Kernels)

    U->>C: Input prompt
    C->>S: tokenizePrompt()
    S->>K: runPrefill(prompt tokens)
    loop Generate tokens
        S->>K: runDecode(current token)
        K-->>S: next token
        S->>C: stream token output
        C->>U: display response
    end
```

This module supports both interactive REPL-like usage and one-shot runs with profiling support and backend selection.

**Sources:**  
[examples/llm/chat.zig:95-118](), [examples/llm/models/qwen3_5/session.zig:113-160](), [examples/llm/main.zig:150-179]()

---

## Session and Inference Pattern

Each supported model defines a `Session` abstraction (e.g. `qwen3_5.Session`, `llama.Session`, `lfm2.Session`) responsible for:

- Initializing runtime buffers (KV cache, RNG, layer indices).  
- Tokenizing prompts and input turns according to model-specific tokenization schemes.  
- Running prefill and decode kernel runners with proper buffer management.  
- Streaming generated tokens and invoking callbacks for chat handling.

The common `models.Session` union provides a type-erased facade over architecture-specific session implementations, delegating tokenization and execution.

```mermaid
graph LR
    subgraph "Session (models.Session)"
        LlamaS["llama.Session"]
        QwenS["qwen3_5.Session"]
        Lfm2S["lfm2.Session"]
    end

    AppSession["models.Session"] --> LlamaS
    AppSession --> QwenS
    AppSession --> Lfm2S
```

These sessions internally hold a `KernelRunner` containing compiled function executables (`zml.FnExe`) managing embed, attention layers, and sampling steps.

**Sources:**  
[examples/llm/models.zig:140-184](),  
[examples/llm/models/qwen3_5/session.zig:8-149](),  
[examples/llm/models/llama/session.zig:8-151](),  
[examples/llm/models/lfm2/session.zig:8-115]() 

---

## Common Model Utilities

Utility modules define common patterns:

- `models.LoadedModel` abstracts architecture detection, model loading, buffer allocation, and compilation.  
- `models.CompiledModel` structures contain prefill and decode kernels plus constant parameters.  
- `models.Shardings` manage tensor sharding across devices for distributed execution.  
- `inference.KernelRunner` encapsulates compiled function runners for efficiency and modularity.

For example, the `LoadedModel.compile()` method compiles prefill and decode stages adapting to backend and hardware sharding configurations.

---

## Model-Specific Differences

Distinct LLM architectures have session and kernel runner implementations customized to their model designs:

| Model       | Session Highlights                                         | Compilation Model                          | Key Features                                           |
|-------------|------------------------------------------------------------|--------------------------------------------|--------------------------------------------------------|
| **LLaMA**   | Token indexing buffers, conversation ID, GQA support       | `llama.inference.CompiledModel`            | Full & linear attention, RoPE variants                  |
| **Qwen3.5** | Layer-index buffers distinct for full and linear attention | `qwen3_5.inference.CompiledModel`           | Mixture of Experts (MoE) variant available separately  |
| **LFM2**    | Separate conv cache buffer alongside KV cache              | `lfm2.inference.CompiledModel`              | Convolution layers in attention, liquid foundation model|

For complete details on architecture-specific session APIs and compilation flows, see the child page:

### [Supported Model Architectures](#6.2.1)

---

# Summary

The ZML LLM Inference Framework neatly separates model loading, compilation, and runtime execution phases while enabling efficient, hardware-accelerated token generation. The framework's modularity through unions and sessions facilitates multi-architecture support under a unified CLI. Interactive chat, streaming generation, and advanced attention backends complement the system for practical LLM deployment.

For deep dives into supported models, kernel compilation details, and advanced runtime/backend features, see the linked child pages.

---

**Sources**  
- [examples/llm/main.zig:42-181]()  
- [examples/llm/models.zig:16-194]()  
- [examples/llm/models/common.zig:1-88]()  
- [examples/llm/models/llama/session.zig:1-151]()  
- [examples/llm/models/qwen3_5/session.zig:1-149]()  
- [examples/llm/models/lfm2/session.zig:1-115]()  
- [examples/llm/models/llama/inference.zig:1-184]()  
- [examples/llm/models/qwen3_5/inference.zig:1-179]()  
- [examples/llm/models/lfm2/inference.zig:1-151]()  
- [examples/llm/chat.zig:10-169]()

---

# Page: Supported Model Architectures

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llm/models/lfm2/model.zig](examples/llm/models/lfm2/model.zig)
- [examples/llm/models/llama/model.zig](examples/llm/models/llama/model.zig)
- [examples/llm/models/qwen3_5/model.zig](examples/llm/models/qwen3_5/model.zig)
- [examples/llm/models/qwen3_5_moe/inference.zig](examples/llm/models/qwen3_5_moe/inference.zig)
- [examples/llm/models/qwen3_5_moe/model.zig](examples/llm/models/qwen3_5_moe/model.zig)
- [examples/llm/models/qwen3_5_moe/session.zig](examples/llm/models/qwen3_5_moe/session.zig)
- [zml/BUILD.bazel](zml/BUILD.bazel)
- [zml/mlirx.zig](zml/mlirx.zig)
- [zml/moe/metal.zig](zml/moe/metal.zig)
- [zml/moe/moe.zig](zml/moe/moe.zig)
- [zml/moe/mosaic_tpu.zig](zml/moe/mosaic_tpu.zig)
- [zml/moe/triton.zig](zml/moe/triton.zig)
- [zml/moe/triton_kernels/triton_kernels.zig](zml/moe/triton_kernels/triton_kernels.zig)

</details>



ZML provides a high-performance framework for Large Language Model (LLM) inference supporting a diversity of architectures. This page details the supported LLM architectures—LLaMA, Qwen3.5, Qwen3.5-MoE, and LFM2—their configuration structures, distinctive model features (e.g., GatedDeltaNet, RoPE variants, ShortConv), and how auto-detection from `config.json` drives model instantiation.

---

## Model Auto-Detection and Initialization

ZML automatically detects the model architecture by inspecting the `model_type` field in the model’s `config.json`. This selection is crucial for instantiating the appropriate model-specific loading, compilation, and execution logic.

The detection mapping is implemented via the function `detectModelType` returning a `ModelType` enum [examples/llm/models.zig:14-31]().

| `model_type` in `config.json` | ZML Architecture       | Implementation Path                      |
|-------------------------------|------------------------|----------------------------------------|
| `llama`                       | LLaMA                  | `examples/llm/models/llama/`            |
| `qwen2` / `qwen2_5`           | Qwen 3.5               | `examples/llm/models/qwen3_5/`          |
| `qwen2_moe`                   | Qwen 3.5 MoE           | `examples/llm/models/qwen3_5_moe/`      |
| `lfm`                         | LFM2                   | `examples/llm/models/lfm2/`              |

The detected model is represented as a union type `LoadedModel` for polymorphic handling. The data flow from raw model files to device buffers is:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Repo["Model Repository (HF/Local)"]
        ConfigJSON["config.json"]
    end

    subgraph "Code Entity Space"
        detect["models.detectModelType"]
        LoadedModel["models.LoadedModel (Union)"]
        TensorStore["zml.io.TensorStore"]
        LoadBuffers["LoadedModel.loadBuffers"]
        DeviceBuffers["models.Buffers (Union)"]
        Loader["zml.io.Loader"]
    end

    Repo --> ConfigJSON
    ConfigJSON --> detect
    detect --> LoadedModel
    Repo --> TensorStore
    TensorStore --> LoadBuffers
    LoadedModel --> LoadBuffers
    LoadBuffers --> Loader
    Loader --> DeviceBuffers
```

This modular design isolates architecture-specific configuration parsing and buffer loading implementations, yet feeds into common runtime execution components.

Sources:  
[examples/llm/models.zig:14-31](), [examples/llm/models/llama/model.zig:35-97](), [examples/llm/models/qwen3_5/model.zig:51-109](), [examples/llm/models/qwen3_5_moe/model.zig:73-135]()

---

## Supported Architectures

### 1. LLaMA (v2/v3/v3.1)

ZML supports LLaMA mainline architectures, including RoPE variants and optional Gated Query Attention (GQA).

- **Configuration Structure:**  
  LLaMA config is encapsulated in `llama.Config`, which includes fields such as token IDs, dimensions, RoPE parameters, RMS norm epsilon, and flags for tied embeddings and HF RoPE implementation toggling [examples/llm/models/llama/model.zig:11-35]().
  
- **Key Features:**
  - **RoPE Variants:**  
    Supports classical and HuggingFace-style RoPE. The config field `rope_theta` defines base rotary frequency, while `rope_scaling` allows custom envelope scaling [examples/llm/models/llama/model.zig:19-27]().
    
  - **Tied Embeddings Support:**  
    Optional flag `tie_word_embeddings` selects if input and output embeddings are tied [examples/llm/models/llama/model.zig:23]().
    
  - **Attention Backends:**  
    Compatible with multiple attention implementations, selectable via `zml.attention.Backend` such as XLA native SDPA, FlashAttention-2, and FlashAttention-3 [examples/llm/models/llama/inference.zig:37-60]().

- **Data Flow for LLaMA:**

```mermaid
graph TD
    Config["LLaMA Config (llama.Config)"]
    LoadedModel["LoadedModel (llama.LoadedModel)"]
    BufferizedModel["Buffers (LLaMA)"]
    Inference["inference.CompiledModel"]
    AttentionBackend["zml.attention.Backend"]
    Execution["KernelRunner"]

    Config --> LoadedModel
    LoadedModel --> BufferizedModel
    BufferizedModel --> Inference
    Inference --> AttentionBackend
    AttentionBackend --> Execution
```

Sources:  
[examples/llm/models/llama/model.zig:11-35](), [examples/llm/models/llama/inference.zig:20-60]()

---

### 2. Qwen 3.5 / Qwen 3.5 MoE

Qwen 3.5 introduces hybrid layer types mixing full self-attention and linear attention, with MoE variants deploying expert routers and fused kernels for acceleration.

- **Configuration Structure:**  
  Configuration is modeled in `qwen3_5.Config` and `qwen3_5_moe.Config` (both share `TextConfig`), describing:
  - Number of layers, hidden size, heads, maximum position embeddings
  - `layer_types` as arrays signaling if a layer uses full or linear attention
  - RoPE parameters, including multi-section RoPE arrays and partial rotary factors [examples/llm/models/qwen3_5/model.zig:11-46](), [examples/llm/models/qwen3_5_moe/model.zig:11-36]()

- **Key Features:**
  - **Layer Heterogeneity:**  
    Supports the enum `LayerType` with `full_attention` (standard transformer) and `linear_attention` (GatedDeltaNet) types [examples/llm/models/qwen3_5/model.zig:36-39]().
  
  - **GatedDeltaNet:**  
    A linear attention mechanism implemented as a variant layer to improve efficiency.
  
  - **MoE Support:**  
    Qwen 3.5 MoE extends Qwen 3.5 by adding Mixture of Experts layers with gating and routing. The system uses `zml.moe` infrastructure for fused kernels and routing operations [examples/llm/models/qwen3_5_moe/inference.zig:10-75]().
  
  - **Multi-section RoPE Parameters:**  
    Complex RoPE parameters supporting up to 3-section partitioning and partial rotary scaling factors [examples/llm/models/qwen3_5/model.zig:41-48]().

- **MoE Backend Selection:**  
  The `zml.moe.Backend.auto` function automatically picks the MoE backend implementation depending on the platform and quantization scheme (e.g., CUDA selects between `triton_mxfp4`, `cute_mxfp4`, or `flashinfer_cutlass`) [zml/moe/moe.zig:55-100]().

- **MoE Dispatch Pipeline Diagram:**

```mermaid
graph TD
    Prompt["Input Tokens"]
    TokenEmbedding["model.EmbedTokens"]
    LayerTypeCheck["LayerType (full vs linear)"]
    FullAttnLayer["TransformerLayer.forwardSelfAttn"]
    LinearAttnLayer["TransformerLayer.forwardLinearAttn (GatedDeltaNet)"]
    MoeRouter["zml.moe.forwardMoe"]
    MoeBackendAuto["zml.moe.Backend.auto"]
    MoEImpl["MoE Backend Implementation (Triton / Mosaic TPU / Metal / Fly)"]

    Prompt --> TokenEmbedding
    TokenEmbedding --> LayerTypeCheck
    LayerTypeCheck --> FullAttnLayer
    LayerTypeCheck --> LinearAttnLayer
    LinearAttnLayer --> MoeRouter
    MoeRouter --> MoeBackendAuto
    MoeBackendAuto --> MoEImpl
```

Sources:  
[examples/llm/models/qwen3_5/model.zig:11-45](), [examples/llm/models/qwen3_5_moe/model.zig:11-140](), [zml/moe/moe.zig:16-140](), [examples/llm/models/qwen3_5_moe/inference.zig:10-94]()

---

### 3. LFM2 (Liquid Foundation Model)

LFM2 is a specialized architecture notable for integrating convolutional layers alongside attention mechanisms, facilitating hybrid modeling.

- **Configuration Structure:**  
  `lfm2.Config` contains extensive layer and kernel parameters including:
  - Layer type array differentiating convolutional or full attention layers
  - Convolution-specific fields (e.g., `conv_L_cache`, kernel dimension, bias flags)
  - Position embedding parameters and RMS norm epsilon [examples/llm/models/lfm2/model.zig:11-48]()

- **Key Features:**
  - **Hybrid Layer Types:**  
    The model creates `DecoderLayer` instances dynamically, either as convolution or attention variants, based on `layer_types` specified in the config [examples/llm/models/lfm2/model.zig:145-165]().
  
  - **ShortConv Kernels:**  
    Leveraging a "short convolution" technique for efficient context fusion in conv layers.
  
  - **Selective Compilation:**  
    Layers are often compiled separately to manage complexity and kernel specialization.

- **Layer Dispatch Flow:**

```mermaid
graph TD
    Config["LFM2 Config"]
    Layers["DecoderLayer array"]
    ConvLayer["ConvLayer with ShortConv"]
    AttentionLayer["AttentionLayer"]
    Model["LFM2 Model Instance"]

    Config --> Layers
    Layers --> ConvLayer
    Layers --> AttentionLayer
    ConvLayer --> Model
    AttentionLayer --> Model
```

Sources:  
[examples/llm/models/lfm2/model.zig:11-48](), [examples/llm/models/lfm2/model.zig:145-165]()

---

## Model Configuration Structure Highlights

| Architecture | Key Configuration Struct | Notable Fields and Concepts |
|--------------|--------------------------|-----------------------------|
| LLaMA        | `llama.Config`           | `rope_theta`, `rope_scaling`, `tie_word_embeddings`, `rms_norm_eps` |
| Qwen 3.5     | `qwen3_5.Config`         | `layer_types` (full/linear), `rope_parameters`, `num_experts` (MoE) |
| Qwen 3.5 MoE | `qwen3_5_moe.Config`     | Adds MoE-specific fields like `num_experts_per_tok`, gating and routing configs |
| LFM2         | `lfm2.Config`            | Hybrid layers, conv kernel params, `conv_L_cache`, various init scales |

---

## Model-Specific Features

### GatedDeltaNet (Qwen 3.5)

- Implements a form of linear attention optimized for throughput.
- Layer type flagged as `linear_attention` in config.
- Compiles to specialized kernels and uses its own forward path distinct from traditional full attention layers [examples/llm/models/qwen3_5/model.zig:36-39]().

### RoPE Variants

- **LLaMA:** classic RoPE with optional HuggingFace HF-style implementation and scaling (online or partial) [examples/llm/models/llama/model.zig:18-27]().
- **Qwen 3.5:** sophisticated multi-section RoPE parameters (`mrope_section`, `partial_rotary_factor`, `rope_theta`) to handle complex rotary embedding schemes [examples/llm/models/qwen3_5/model.zig:44-48]().

### ShortConv (LFM2)

- Specialized convolutional kernel with configurable cache and bias options.
- Configurable `conv_L_cache` for caching state between tokens [examples/llm/models/lfm2/model.zig:24](), [examples/llm/models/lfm2/model.zig:145-157]().

---

## MoE Backend Auto-Detection

MoE backend selected by `zml.moe.Backend.auto(platform, quantization_scheme, dtype)` inspects the hardware platform and quantization scheme:

- CUDA platform selects between `cute_mxfp4`, `triton_mxfp4`, or `flashinfer_cutlass`.
- ROCm selects between `fly` or generic `triton`.
- TPU defaults to `mosaic_tpu`.
- Metal selects a Metal-specific backend.
- Throws errors for unsupported quantization schemes.

This automatic dispatch allows transparent support for diverse quantization and hardware combinations [zml/moe/moe.zig:46-100]().

---

## Summary of Key Code Entities and Their Roles

```mermaid
graph TD
    subgraph "Natural Language Entities"
        ConfigJSON["config.json"]
        ModelTypes["ModelType Enum"]
        ArchitectureNames["Architecture Names"]
    end

    subgraph "Code Entities"
        DetectModel["detectModelType() - examples/llm/models.zig"]
        LoadedModelUnion["LoadedModel union structs (per arch)"]
        ConfigStructs["Config Structs per Architecture"]
        InferenceComp["CompiledModel (inference.zig)"]
        BufferLoading["loadBuffers() via zml.io.Loader"]
        MoeBackendAuto["zml.moe.Backend.auto"]
        AttentionBackend["zml.attention.Backend"]
    end

    ConfigJSON --> DetectModel
    DetectModel --> LoadedModelUnion
    LoadedModelUnion --> ConfigStructs
    LoadedModelUnion --> BufferLoading
    BufferLoading --> InferenceComp
    InferenceComp --> MoeBackendAuto
    InferenceComp --> AttentionBackend
    ArchitectureNames --> LoadedModelUnion
```

---

## Detailed Data Flow: From Model Config to Execution

1. **Config JSON Parsing:**  
   Parsed into architecture-specific config structs (e.g., `llama.Config`, `qwen3_5.Config`) [examples/llm/models/llama/model.zig:11-35](), [examples/llm/models/qwen3_5/model.zig:11-46]().

2. **LoadedModel Init:**  
   Depending on detected `model_type`, the appropriate `LoadedModel` variant is instantiated, parsing the config and preparing layered components [examples/llm/models/llama/model.zig:35-65](), [examples/llm/models/qwen3_5_moe/model.zig:73-135]().

3. **TensorStore and Loader:**  
   Tensors are loaded in parallel and DMA-chunked by `zml.io.Loader`, filling the bufferized model structures resident on the target platform [examples/llm/models/qwen3_5/model.zig:85-110](), [examples/llm/models/llama/model.zig:72-104]().

4. **Compilation:**  
   `inferene.CompiledModel` is created, compiling kernel executables for prefill and decode functions, bound to the platform and the specific attention/MoE backend [examples/llm/models/qwen3_5_moe/inference.zig:54-74](), [examples/llm/models/llama/inference.zig:100-124]().

5. **Inference Execution:**  
   Models run inference through `KernelRunner` structures that execute embedded kernels like self-attention, linear attention, or MoE routing specialized to the selected backend.

---

## Additional Notes

- These model implementations abstract intricate hardware and quantization idiosyncrasies, offering a consistent high-level interface.
- Kernel specialization for quantized MoE layers and high-performance attention schemes ensures optimized runtime performance.
- Integration with ZML's tensor system and PJRT backends abstracts device heterogeneity.

---

# References

- `examples/llm/models.zig` [lines 14-31]  
- `examples/llm/models/llama/model.zig` [11-65], [72-105], [130-198]  
- `examples/llm/models/qwen3_5/model.zig` [11-46], [51-110], [133-185]  
- `examples/llm/models/qwen3_5_moe/model.zig` [11-140], [147-190]  
- `examples/llm/models/qwen3_5_moe/inference.zig` [10-94], [48-95]  
- `examples/llm/models/lfm2/model.zig` [11-48], [145-165]  
- `zml/moe/moe.zig` [16-140]  
- `zml/moe/triton.zig` [18-109]

Sources:  
[examples/llm/models.zig:14-31](), [examples/llm/models/llama/model.zig:11-65](), [examples/llm/models/qwen3_5/model.zig:11-46](), [examples/llm/models/qwen3_5_moe/model.zig:11-140](), [zml/moe/moe.zig:40-100](), [examples/llm/models/qwen3_5_moe/inference.zig:10-94]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bazel/huggingface.bzl](bazel/huggingface.bzl)
- [docs/howtos/deploy_on_server.md](docs/howtos/deploy_on_server.md)
- [docs/howtos/dockerize_models.md](docs/howtos/dockerize_models.md)
- [docs/howtos/huggingface_access_token.md](docs/howtos/huggingface_access_token.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [tools/hf/BUILD.bazel](tools/hf/BUILD.bazel)
- [tools/hf/requirements.in](tools/hf/requirements.in)
- [tools/hf/requirements.lock.txt](tools/hf/requirements.lock.txt)
- [vfs/BUILD.bazel](vfs/BUILD.bazel)
- [vfs/base.zig](vfs/base.zig)
- [vfs/file.zig](vfs/file.zig)
- [vfs/gcs.zig](vfs/gcs.zig)
- [vfs/hf.zig](vfs/hf.zig)
- [vfs/http.zig](vfs/http.zig)
- [vfs/parallel_read.zig](vfs/parallel_read.zig)
- [vfs/s3.zig](vfs/s3.zig)
- [vfs/vfs.zig](vfs/vfs.zig)

</details>



This page documents ZML’s integration with Hugging Face Hub for downloading and managing pre-trained models. It covers the Bazel extension for declarative model dependencies, the command-line tool for downloading and authenticating gated models, path conventions for Hugging Face repositories, and the Zig-native HF Virtual File System (VFS) backend for streaming model weights efficiently.

---

## Overview

ZML supports three primary mechanisms for interacting with Hugging Face models:

1. **Declarative Model Dependencies (Bazel Extension):**  
   ZML extends Bazel with a custom repository rule (`huggingface_repository`) to declare and download Hugging Face models at build time using `MODULE.bazel`. This enables reproducible, hermetic builds including remote HF models. It handles authentication tokens and LFS endpoints transparently.  
   (See `bazel/huggingface.bzl` lines 110–127)

2. **Command-Line Download and Authentication Tool (`//tools/hf`):**  
   ZML provides a Python-based CLI tool as a wrapper around the `huggingface_hub` package to authenticate users (`bazel run //tools/hf -- auth login`) and manually download models. This tool is crucial for gated models that require access tokens.  
   (See `tools/hf/BUILD.bazel` lines 4–8, and `tools/hf/requirements.in`)

3. **HF Virtual File System (VFS) Backend:**  
   At runtime, ZML integrates a native Zig VFS backend exposing Hugging Face repositories as read-only virtual filesystems. This allows streaming model weights over HTTP(S) with parallel ranged requests and token-based authorization, enabling on-demand lazy loading of large models directly from the Hub.  
   (See `vfs/hf.zig` lines 10–162 and related parallel read logic)

---

## Architecture and Data Flow

The diagram below depicts the flow from user commands and Bazel declarations to runtime VFS usage, bridging the high-level user actions ("Natural Language Space") and concrete code entities in ZML ("Code Entity Space").

### Hugging Face Integration Data Flow

```mermaid
graph TB
    subgraph "Build Time (Bazel)"
        MODULE["MODULE.bazel<br/>huggingface.model()"]
        HF_EXT["bazel/huggingface.bzl<br/>huggingface_repository"]
    end
    
    subgraph "CLI Tooling"
        HF_TOOL["bazel run //tools/hf"]
        HF_HUB_PY["huggingface_hub<br/>(Python)"]
        HF_TRANSFER["hf_transfer<br/>(Accelerated download)"]
    end
    
    subgraph "Runtime VFS (Zig)"
        HF_VFS["zml/io/vfs/hf.zig<br/>pub const API"]
        HF_API_TREE["API.TREE_URL_TEMPLATE"]
        HF_API_RESOLVE["API.LFS_FILE_URL_TEMPLATE"]
        P_READ["zml/io/vfs/parallel_read.zig<br/>Pool(Job)"]
    end

    subgraph "Authentication"
        ENV_TOKEN["HF_TOKEN Env Var"]
        CACHE_TOKEN["~/.cache/huggingface/token"]
        GIT_TOKEN["git credential fill (Bazel)"]
    end
    
    MODULE --> HF_EXT
    HF_TOOL --> HF_HUB_PY
    HF_HUB_PY --> HF_TRANSFER
    
    ENV_TOKEN --> HF_VFS
    CACHE_TOKEN --> HF_VFS
    GIT_TOKEN --> HF_EXT
    
    HF_VFS --> P_READ
    P_READ --> HF_API_TREE
    P_READ --> HF_API_RESOLVE
```

This integration enables:

- Bazel-based declarative retrieval of HF models with authentication support.  
- Manual command-line login and download for gated models.  
- Runtime streaming and on-demand loading of all model files using the HF VFS which supports concurrency and range requests for efficient data transfer.

Sources: [bazel/huggingface.bzl:110-127](), [tools/hf/BUILD.bazel:4-8](), [tools/hf/requirements.in:1-2](), [vfs/hf.zig:10-162]()

---

## Bazel Extension for Hugging Face Models

ZML's Bazel extension provides the `huggingface_repository` repository rule allowing models from the Hugging Face Hub to be declared as external dependencies with:

- Model name and commit SHA/tag specification.
- File include and exclude globs to filter files.
- Automatic authentication token detection for gated repositories.
- Handling Git LFS files transparently to download the correct pointer or raw content URLs.

The rule enumerates files by querying the Hub’s tree API and downloads each file asynchronously. Authentication tokens are looked up in this order:

1. Environment variables `HUGGINGFACE_TOKEN` or `HF_TOKEN`.
2. The file `~/.cache/huggingface/token`.
3. Git credentials via `git credential fill`.

This approach supports both public and gated HF model repositories.

Sources: [bazel/huggingface.bzl:29-57]()

---

## Command-Line Download Tool (`//tools/hf`)

`//tools/hf` is a Python console utility built on top of the `huggingface_hub` package and `hf_transfer` acceleration library. It provides commands for:

- Authentication login (`auth login`) which stores tokens locally.  
- Downloading models or files manually to a local directory.  
- Handling gated models requiring access tokens.

Usage example to login and download a gated gated Llama model:

```bash
bazel run //tools/hf -- auth login

bazel run //tools/hf -- download meta-llama/Llama-3.2-1B-Instruct --local-dir ./models/llama-1b
```

Or running a model from HF directly with authentication:

```bash
bazel run //tools/hf -- auth login
bazel run --config=release //examples/llm -- --model=hf://meta-llama/Llama-3.2-1B-Instruct --prompt="What is the capital of France?"
```

The token can also be set via the environment variable `HF_TOKEN` or stored in `~/.cache/huggingface/token`.

Sources: [tools/hf/BUILD.bazel:4-8](), [tools/hf/requirements.in:1-2](), [docs/howtos/huggingface_access_token.md]()

---

## Model Path Conventions

- ZML uses standard URI schemes to distinguish model sources:  
  - Local filesystem directory: `/path/to/model`  
  - Hugging Face repository: `hf://owner/model[/path/to/file]`  
  - S3 or GCS buckets: `s3://bucket/...` or `gs://bucket/...`

- The HF VFS backend translates `hf://...` URIs to Hugging Face API URLs:

  | API                                   | Template URL Pattern                                                                                      |
  |-------------------------------------|---------------------------------------------------------------------------------------------------------|
  | Repository Tree Listing              | `https://huggingface.co/api/models/{repo}/tree/{commit}/{path}`                                         |
  | Git LFS File Resolution (Large Files)| `https://huggingface.co/{repo}/resolve/{commit}/{path}`                                                 |

ZML automatically inserts authorization tokens as `Bearer` headers if available.

Sources: [bazel/huggingface.bzl:7-9](), [vfs/hf.zig:159-162]()

---

## HF Virtual File System (VFS) Implementation

The HF VFS backend allows ZML to treat models on Hugging Face repositories as remote virtual filesystems supporting random access and parallel fetching.

### Key Components

| Entity               | File Location               | Description                                       |
|----------------------|-----------------------------|-------------------------------------------------|
| `API`                | [vfs/hf.zig:159]()          | Holds Hub API URL templates and auth header keys|
| `ParallelRead`       | [vfs/hf.zig:10]()           | Manages parallel ranged HTTP requests via pools |
| `Job`                 | [vfs/hf.zig:20]()           | Represents a file chunk download with Range header|
| `TreeNode`            | [vfs/hf.zig:173]()          | Represents files/directories within HF repo tree |
| `Pool` (general)      | [vfs/parallel_read.zig:55]()| Generic worker pool used for concurrent downloads |

### Runtime Flow

- When requesting a file, the VFS fetches the repository tree JSON metadata recursively.  
- For large files, HTTP range requests break the file into chunks (`Job`s) which are downloaded in parallel using a thread pool (`Pool`).  
- Failed requests due to transient network errors (Connection reset, Timeout, etc.) are retried automatically with exponential backoff.  
- Rate limiting responses are parsed (via `retry_after` header and `t=` parameter) and enforced before retrying.

### Parallel Downloads and Resilience

The chunked ranged requests enable efficient streaming of multi-gigabyte model files without needing the entire file local beforehand.

The `Job.perform()` function executes the HTTP GET with the appropriate Range header and includes the authorization token if available.

Example snippet for setting range header for a chunk:

```zig
const range_header = std.fmt.bufPrint(
    &range_buf,
    "bytes={d}-{d}",
    .{ job.file_offset, job.file_offset + @as(u64, @intCast(job.chunk_len - 1)) },
) catch unreachable;
```

Retry status codes include handling rate-limiting with `retry_after` header parsing that can extract delay in seconds.

Sources: [vfs/hf.zig:10-157](), [vfs/parallel_read.zig:55-141]()

---

## Code Entity Space: VFS Implementation Structure

The diagram below shows the HF VFS’s interaction between its components and underlying HTTP.

### HF VFS Implementation Structure

```mermaid
graph TD
    subgraph "zml/io/vfs/hf.zig"
        HF_API["API (URL templates, Token)"]
        HF_JOB["Job (struct)"]
        HF_PERFORM["Job.perform()"]
        HF_TREE["TreeNode (repo metadata)"]
    end

    subgraph "zml/io/vfs/parallel_read.zig"
        P_POOL["Pool(Job)"]
        P_WORKER["worker()"]
        P_BATCH["BatchState (job tracker)"]
    end

    subgraph "Standard Library"
        HTTP_CLIENT["std.http.Client"]
    end

    HF_API -- provides --> HF_PERFORM
    HF_JOB -- used by --> HF_PERFORM
    P_POOL -- spawns --> P_WORKER
    P_WORKER -- calls --> HF_PERFORM
    HF_PERFORM -- executes HTTP calls --> HTTP_CLIENT
    P_BATCH -- tracks --> P_WORKER
```

This design allows robust, concurrent downloads of HF repository files.

Sources: [vfs/hf.zig:10-157](), [vfs/parallel_read.zig:23-53](), [vfs/parallel_read.zig:108-141]()

---

## Summary

ZML integrates tightly with Hugging Face Hub through:

- Declarative Bazel repository rules enabling build-time HF model fetching with token support.  
- A Python CLI tool for interactive Huggingface authentication and manual model downloads, important for gated models.  
- A native Zig-based VFS backend that transparently streams Hugging Face repository files with efficient parallel range requests and retries at runtime.

Together, these features simplify working with Hugging Face models at build and runtime, supporting large models, gated repositories, and efficient I/O streaming.

---

# References

- [bazel/huggingface.bzl:29-57]()  
- [bazel/huggingface.bzl:110-127]()  
- [tools/hf/BUILD.bazel:4-8]()  
- [tools/hf/requirements.in:1-2]()  
- [docs/howtos/huggingface_access_token.md]()  
- [vfs/hf.zig:10-162]()  
- [vfs/parallel_read.zig:55-141]()  
- [bazel/huggingface.bzl:7-9]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.vscode/settings.json](.vscode/settings.json)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)

</details>



ZML uses Bazel as its unified build system to orchestrate the compilation of a multi-language codebase (Zig, C++, Python), handle complex external dependencies, manage platform-specific runtime packages, and enable cross-platform deployment. This page serves as a high-level guide to how ZML's build system is structured and functions, linking to focused child pages for detailed topics such as Bazel configuration, runtime packages, cross-compilation, and CI tooling.

---

## Overview

The build system coordinates the transformation from source code and dependencies into deployable ZML binaries and libraries capable of running on a variety of hardware backends (CPU, CUDA, ROCm, TPU, Neuron, OneAPI) across multiple platforms (Linux x86_64/ARM64, macOS x86_64/ARM64). It uses Bazel’s module system for reproducible, version-pinned dependency management and leverages Bazel extensions for enhanced support for Zig compilation, Python integration, and more.

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        MODULE["MODULE.bazel<br/>Module & dependencies"]
        BAZELRC[".bazelrc<br/>Build configurations"]
        LOCK["MODULE.bazel.lock<br/>Version pins"]
    end
    
    subgraph "Toolchain Layer"
        ZIG_RULES["@rules_zig<br/>Zig compile/test rules"]
        CC_RULES["@rules_cc<br/>C++ compile/link rules"]
        PY_RULES["@rules_python<br/>pip & python tooling"]
        LLVM_TOOL["@llvm<br/>Bootstrapped LLVM toolchain"]
    end
    
    subgraph "Source Compilation"
        ZML_LIB["//zml:zml<br/>Zig core libraries"]
        PJRT_LIB["//pjrt:pjrt<br/>PJRT runtime libraries"]
        STDX_LIB["//stdx:stdx<br/>Zig standard extensions"]
    end
    
    subgraph "Runtime Extensions"
        CPU_EXT["cpu_pjrt_plugin<br/>CPU PJRT plugins"]
        CUDA_EXT["cuda_packages<br/>NVIDIA redistributables"]
        ROCM_EXT["rocm_packages<br/>AMD runtime libs"]
        NEURON_EXT["pip_neuron<br/>AWS Neuron deps"]
    end
    
    subgraph "Application Targets"
        MNIST["//examples/mnist<br/>zig_binary example"]
        LLM["//examples/llm<br/>zig_binary example"]
        SMI["//bin/zml-smi<br/>system management tool"]
    end
    
    MODULE --> ZIG_RULES
    MODULE --> CC_RULES
    MODULE --> PY_RULES
    MODULE --> LLVM_TOOL
    
    BAZELRC --> ZIG_RULES
    BAZELRC --> CC_RULES
    
    ZIG_RULES --> ZML_LIB
    ZIG_RULES --> PJRT_LIB
    ZIG_RULES --> STDX_LIB
    
    ZML_LIB --> MNIST
    ZML_LIB --> LLM
    STDX_LIB --> SMI
    
    CPU_EXT --> PJRT_LIB
    CUDA_EXT --> PJRT_LIB
    ROCM_EXT --> PJRT_LIB
    NEURON_EXT --> PJRT_LIB
```
*Diagram: ZML Build System Component Architecture*

Sources: [MODULE.bazel:1-120](), [.bazelrc:1-146](), [BUILD.bazel:27-39](), [platforms/BUILD.bazel:4-20]()

---

## Module System and Dependency Management

ZML’s dependencies and tooling are centrally declared in the `MODULE.bazel` file to ensure strict version control and reproducible builds.

### Key Features of `MODULE.bazel`

- Declares `module(name = "zml")` and enumerates external dependencies via `bazel_dep()`.
- Applies selective patches to upstream dependencies for bugfixes or feature backports.
- Integrates core rulesets such as `rules_zig` (Zig build rules), `rules_python` (Python packaging), and `rules_cc` (C++ compilation).
- Configures LLVM as a bootstrapped toolchain to enable MLIR support and advanced compilation flows.
- Registers all toolchains and execution platforms, often limiting Zig toolchains to local execution for performance reasons.
- Sets up Python pip extensions for managing runtime Python dependencies (e.g. AWS Neuron, HuggingFace hub).

```mermaid
flowchart TD
    subgraph "MODULE.bazel"
        MODULE_DEF["module(name='zml')"]
        BAZEL_DEPS["bazel_dep() declarations"]
        SINGLE_OVERRIDES["single_version_override() patches"]
        EXTENSIONS["use_extension() usage"]
        TOOLCHAIN_REG["register_toolchains()"]
        USE_REPO["use_repo()"]
    end
    
    MODULE_DEF --> BAZEL_DEPS
    BAZEL_DEPS --> SINGLE_OVERRIDES
    BAZEL_DEPS --> EXTENSIONS
    EXTENSIONS --> USE_REPO
    EXTENSIONS --> TOOLCHAIN_REG
    
    subgraph "Key Bazel Dependencies"
        PROTO["protobuf v35.0"]
        RULES_ZIG["rules_zig v0.15.1"]
        RULES_PY["rules_python v1.9.0"]
        RULES_CC["rules_cc v0.2.19"]
        ABSEIL["abseil-cpp v20260526.0"]
        LLVM["llvm v0.8.9"]
        GRPC["grpc v1.80.0"]
    end
    
    BAZEL_DEPS --> PROTO
    BAZEL_DEPS --> RULES_ZIG
    BAZEL_DEPS --> RULES_PY
    BAZEL_DEPS --> RULES_CC
    BAZEL_DEPS --> ABSEIL
    BAZEL_DEPS --> LLVM
    BAZEL_DEPS --> GRPC
```
*Diagram: Dependency Declaration and Module Setup*

This modular approach allows layered build extensions, reproducible third-party source versions, and integrated multi-language toolchains.

For complete details, see the child page [Bazel Configuration](#7.1).

Sources: [MODULE.bazel:1-75](), [MODULE.bazel.lock:1-58]()

---

## Compilation and Toolchain Integration

The build compiles Zig, C++, and Python code through specially registered toolchains and language rules within Bazel:

- **Zig Compilation**: Uses `rules_zig` with a pinned version 0.16.0, configured for local execution only to avoid remote build overhead.
- **C++ Compilation**: Via `rules_cc` with C++17 support enabled and LLVM as the default compiler.
- **Python Management**: `rules_python` manages pip dependencies for runtime packages and model tools.
- **LLVM Bootstrapping**: Integral to supporting MLIR and PJRT layers, registered as a bootstrapped toolchain.

Key compilation flags and toolchain features are included in `.bazelrc` to enforce consistent build modes and local execution constraints.

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        SOURCE_ZIG["Zig sources (//zml:zml)"]
        SOURCE_CC["C++ sources (profiling, PJRT)"]
        COMPILE_ZIG["Zig build via rules_zig"]
        COMPILE_CC["C++ build via rules_cc"]
        LINKING["Link via C linker (use_cc_common_link)"]
        FINAL_BIN["Executable / Shared Libraries"]
    end
    
    SOURCE_ZIG --> COMPILE_ZIG
    SOURCE_CC --> COMPILE_CC
    
    COMPILE_ZIG --> LINKING
    COMPILE_CC --> LINKING
    
    LINKING --> FINAL_BIN
```
*Diagram: Multi-stage Cross-language Compilation and Linking*

Recommended `.bazelrc` profiles include:

| Config      | Description                                  |
|-------------|----------------------------------------------|
| default     | Debug builds for development iterations     |
| debug       | Optimized backend, debug Zig frontend (safe)|
| release     | Full optimization and stripping for release |
| native      | Architecture-optimized native CPU builds     |
| remote      | Remote execution and caching enabled         |

For full `.bazelrc` options and tuning, see [Bazel Configuration](#7.1).

Sources: [.bazelrc:1-146](), [MODULE.bazel:90-135]()

---

## Runtime Packages and Hardware Backend Support

To support multiple hardware accelerators, ZML's build system manages binaries and dependencies through Bazel runtime packages and sandboxing:

| Hardware Backend | Package Mechanism                     | Key Components                         |
|------------------|-------------------------------------|--------------------------------------|
| CPU              | `cpu_pjrt_plugin` extension          | Prebuilt CPU PJRT shared libraries    |
| CUDA (NVIDIA)    | `cuda_packages` extension             | NVML, NVTX, cuDNN, NCCL, PJRT plugins |
| ROCm (AMD)       | `rocm_packages` extension             | AMD GPU drivers, rocBLAS, hipBLASLt   |
| Neuron (AWS)     | `pip_neuron` Python pip packages      | AWS Neuron runtime Python dependencies|

Bazel sandbox environments are constructed per runtime to isolate dependencies and enable clean runtime loading.

Deployment of these packages varies by platform and can handle deb packages, tarballs, or Python wheels.

For comprehensive details, see the child page [Runtime Packages](#7.2).

Sources: [MODULE.bazel:180-196](), [platforms/BUILD.bazel:4-20]()

---

## Cross-Compilation and Deployment

ZML's build system supports cross-platform compilation and deployment workflows using Bazel’s platform flags and packaging rules:

- Supports building for Linux/macOS, x86_64 and ARM64 architectures.
- Cross-compile flags --platforms and --cpu allow selecting target.
- Creates TAR or OCI (Docker) archives bundling models, runtimes, and dependencies.
- Facilitates containerization of inference deployments.
- Supports artifact transfer and remote server deployment automation.

Details on how to invoke these builds, manage target platforms, and deploy ZML models and applications are provided in the child page [Cross-Compilation and Deployment](#7.3).

Sources: [.bazelrc:117-134](), [MODULE.bazel:120-140]()

---

## Continuous Integration and Development Tooling

Integrated into the build system are development and CI tools for code quality, profiling, and debugging:

- **GitHub Actions CI**: Configured for multi-platform runs with build and test steps.
- **Zig Language Server (ZLS)**: Integrated with auto-generated targets providing IDE features for Zig code.
- **Profiling Tools**: Includes trace converters (`xspace_to_perfetto`), and native profilers (`nsys` for CUDA, `rocprofv3` for ROCm).
- **Buildifier**: Automatic Bazel file formatting configured in `.vscode/settings.json`.
- **Debug Helpers**: Integrated tracing and logging facilities across builds.

Explore the development workflow and tooling details at [CI and Development Tools](#7.4).

Sources: [BUILD.bazel:27-39](), [.bazelrc:137-146](), [.vscode/settings.json:1-32]()

---

# Summary

ZML’s Bazel-based build system forms a robust backbone enabling:

- Multi-language (Zig, C++, Python) compilation with tightly controlled versions.
- Platform and hardware abstraction through conditional runtime packaging.
- Flexible cross-compilation and deployment strategies.
- Rich developer tooling through integrated CI and profiling support.

For in-depth instructions, configuration files breakdown, and operational details, consult the linked child pages:

- [Bazel Configuration](#7.1)
- [Runtime Packages](#7.2)
- [Cross-Compilation and Deployment](#7.3)
- [CI and Development Tools](#7.4)

---

*Sources:*  
[MODULE.bazel:1-120](), [MODULE.bazel.lock:1-58](), [.bazelrc:1-146](), [BUILD.bazel:27-39](), [platforms/BUILD.bazel:4-20](), [.vscode/settings.json:1-32]()

---

# Page: Bazel Configuration

# Bazel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.editorconfig](.editorconfig)
- [.vscode/settings.json](.vscode/settings.json)
- [.zed/settings.json](.zed/settings.json)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/bazel.zig](bazel/bazel.zig)
- [bazel/cc_import.bzl](bazel/cc_import.bzl)
- [bazel/patchelf.bzl](bazel/patchelf.bzl)
- [bazel/zig_index.json](bazel/zig_index.json)
- [third_party/arocc/repo.bzl](third_party/arocc/repo.bzl)
- [third_party/translate-c/repo.bzl](third_party/translate-c/repo.bzl)
- [third_party/translate-c/translate-c.bazel](third_party/translate-c/translate-c.bazel)
- [third_party/uucode/config-storage-module.patch](third_party/uucode/config-storage-module.patch)
- [third_party/uucode/repo.bzl](third_party/uucode/repo.bzl)
- [third_party/uucode/uucode.bazel](third_party/uucode/uucode.bazel)
- [third_party/xla/repo.bzl](third_party/xla/repo.bzl)
- [third_party/xla/xla.bzl](third_party/xla/xla.bzl)
- [tools/BUILD.bazel](tools/BUILD.bazel)

</details>



This page provides a high-level overview of ZML's Bazel-based build system architecture. It explains the central `MODULE.bazel` structure, the integration of key external dependencies such as `rules_zig`, `rules_python`, XLA, and MLIR, the hermetic toolchain setup, important `.bazelrc` configuration flags, and special toolchains like `translate-c`/`arocc` used for C interoperability. For more detailed information on custom Bazel rules and third-party dependencies, see the child pages [Custom Bazel Rules and Helpers](#7.1.1) and [Third-Party Dependencies](#7.1.2).

---

## MODULE.bazel Structure and External Dependencies

At the root of the ZML workspace, the `MODULE.bazel` file serves as the central Bzlmod module descriptor. It establishes the module identity (`name = "zml"`) and enumerates pinned external dependencies, including core language rulesets and third-party libraries.

### Key Points:

- **Pinned dependencies:** Each external repository is version-locked via `bazel_dep()` rules to guarantee repeatable builds.
- **Patch overrides:** Certain dependencies have patches applied via `single_version_override()` to fix upstream issues or customize behavior (e.g., `abseil-cpp`, `grpc`, `rules_distroless`).
- **Primary imported dependencies:**
  - `rules_zig` (version 0.15.1) — Zig language rules and toolchains.
  - `rules_python` (version 1.9.0) — Hermetic Python and pip management.
  - `llvm` (version 0.8.9) — LLVM and MLIR toolchains.
  - `xla` (via third_party/xla) — XLA and related MLIR infrastructure.
  - Other core dependencies include Protobuf, Abseil C++, and GRPC.

The module also selectively uses repository extensions to wire in BSDTar toolchains, the Zig compiler distribution with mirrors defined in `bazel/zig_index.json`, Python runtime environments, and specialized pip repositories for components like AWS neuron support and Hugging Face Hub integration.

#### Diagram: High-Level External Dependency Composition in MODULE.bazel

```mermaid
graph TD
    A[MODULE.bazel] --> B[rules_zig (0.15.1)]
    A --> C[rules_python (1.9.0)]
    A --> D[LLVM/MLIR (0.8.9)]
    A --> E[XLA (third_party/xla)]
    A --> F[Abseil-cpp (v20260526.0) & GRPC (1.80.0)]
    A --> G[Threerd-party Pip deps]
    A --> H[BSDTar Toolchains]
```

Sources: [MODULE.bazel:1-130](), [MODULE.bazel:190-197](), [bazel/zig_index.json:1-151]()

---

## Toolchain Setup

ZML orchestrates a suite of hermetic toolchains managed via Bazel's toolchain registration system. These toolchains ensure consistent builds independent of the developer's environment.

### Zig Toolchain

- Configured with version `0.16.0`.
- Uses a custom Zig index (`bazel/zig_index.json`) that provides downloads and bootstrap tarballs for multiple platforms.
- Zig compilation actions are pinned to run **locally** using the `local_execution_platform` constraint due to slower remote execution times with Zig actions.
- Multiple mirrors are configured to provide fallback download locations for the Zig compiler binaries.
- Zig toolchains and the Zig Language Server (ZLS) are registered for use in the build workspace.

### LLVM and XLA

- LLVM bootstrapped toolchains are registered from `@llvm`.
- The XLA component pulls in many MLIR and compiler infrastructure dependencies, providing the backend for PJRT and XLA compilation workflows.

### Python Toolchain and Hermetic Pip

- Uses `rules_python` pinned at version 1.9.0.
- Python 3.12 is configured as the default runtime.
- The `uv` extension from `rules_python` manages Python package virtualization.
- Hermetic pip repositories are supplied:
  - `huggingface_hub` packages for model downloading.
  - `neuron_py_deps` for AWS Neuron support.
  - `xprof` for nightly profiling integration.

### translate-c / arocc Toolchain

- To facilitate C header translation and interop with Zig, ZML uses the `translate-c` toolchain, registered as `//:translate_c_toolchain`.
- The `translate-c` dependency is mirrored from the ZML organization fork, ensuring stability.
- This toolchain handles conversion of C headers to Zig and prepares `.arocc` archives for Zig consumption.

#### Diagram: Toolchain Registration and Interoperability

```mermaid
graph LR
    ZIG_TW[Zig Toolchain (0.16.0)]
    LLVM_TW[LLVM Bootstrapped Toolchain]
    PY_TW[Python 3.12 Toolchain + pip deps]
    TRANSLATE_C[translate-c / arocc Toolchain]

    MODULE[MODULE.bazel]
    MODULE --> ZIG_TW
    MODULE --> LLVM_TW
    MODULE --> PY_TW
    MODULE --> TRANSLATE_C
```

Sources: [MODULE.bazel:90-140](), [third_party/translate-c/repo.bzl:3-10](), [BUILD.bazel:1-24]()

---

## .bazelrc Configuration

The `.bazelrc` file configures global and per-profile flags that tune build behavior, enforce optimization strategies, and enable remote execution settings suitable for large-scale model compilation.

### Global Settings

- **Digest function:** Uses `blake3` (`--digest_function=blake3`) for faster hashing during builds.
- **Platform-specific config:** Enabled to support hardware-dependent optimizations.
- **Suppress LLVM warnings:** `--copt='-w'` to reduce noisy compiler warnings.
- **C++17 standard:** Explicitly enabled (`--cxxopt='-std=c++17'`) for all C++ code.
- **Zig compilation:** Uses the C linker for linking Zig-built objects (`use_cc_common_link=true`).
- **Zig mode:** Defaults to using LLVM backend flags for `-fllvm`.
- **Standalone translate_c:** Enabled to offload C-to-Zig conversions smoothly.
- **Stamping:** Enabled for reproducible build metadata.
- **Host tools built optimized:** Host compilation mode set to optimized.

### Build Profiles

| Config   | Description                                          | Key Flags                                  |
| -------- | -------------------------------------------------- | ------------------------------------------ |
| debug    | Zig frontend debug mode, backend optimized         | `--compilation_mode=opt`, `--@rules_zig//zig/settings:mode=debug`  |
| alldebug | Full debug mode for both Zig and backend            | `--compilation_mode=dbg`, `--@rules_zig//zig/settings:mode=debug`  |
| release  | Production: optimized and stripped                  | `--compilation_mode=opt`, `--copt=-Ofast`, `--strip=always`, `--@rules_zig//zig/settings:mode=release_safe` |
| native   | Target native CPU optimizations on host machine     | `--copt=-march=native`, `--@rules_zig//zig/settings:zigopt=-mcpu=native` |

### Remote Execution with BuildBuddy

- Configured with BuildBuddy URL endpoints for caching, remote execution, and logging.
- Supports caching with compression, remote download fallback, and large concurrency (`--jobs=2000`).
- Adds remote execution platforms, including an RBE ("Remote Build Execution") platform with Ubuntu 22.04 and glibc 2.28 compatibility.

### Sandbox and Filesystem

- Mounts `/tmp` and `/var/tmp` into Linux sandboxed build environments for better performance.
- Enforces worker sandboxing to isolate build actions safely.

Sources: [.bazelrc:1-146](), [BUILD.bazel:38-56]()

---

## translate-c / arocc for C Header Interop

ZML integrates `translate-c` and its companion toolchain `arocc` to handle C language interoperability with Zig code.

- The `translate-c` repository is fetched from ZML's GitHub mirror for stability and patched as needed.
- The toolchain converts C headers to Zig bindings, enabling seamless FFI usage.
- This handoff supports hermetic and reproducible cross-language builds.

The toolchain is registered explicitly in `MODULE.bazel` and wired into Bazel's toolchain registry for easy discovery during build-time translation steps.

Sources: [MODULE.bazel:118-125](), [third_party/translate-c/repo.bzl:3-10]()

---

## Summary

ZML’s Bazel build configuration leverages Bzlmod for advanced module and dependency management in a complex AI compiler and runtime stack. The system combines state-of-the-art language rulesets (`rules_zig`, `rules_python`), rich MLIR/XLA third-party components, and custom toolchains such as `translate-c` to manage cross-language interop rigorously. Configuration files like `.bazelrc` fine-tune build strategies for local development as well as remote production builds via BuildBuddy.

For comprehensive technical details on the Bazel helpers, custom rules, and third-party patches integrated in this system, see the linked child pages:

- [Custom Bazel Rules and Helpers](#7.1.1)
- [Third-Party Dependencies](#7.1.2)

---

# Appendix: Key File References

| Purpose | File and Line Range |
| -------- | ------------------- |
| Root Bazel module with dependency declarations and toolchain registration | `MODULE.bazel:1-130`, `MODULE.bazel:180-197` |
| Zig toolchain index (download URLs, versions) | `bazel/zig_index.json:1-151` |
| translate-c repository specification | `third_party/translate-c/repo.bzl:1-10` |
| Bazel build helper for Zig (runfiles initialization) | `bazel/bazel.zig:1-36` |
| `.bazelrc` configuration file | `.bazelrc:1-147` |

Sources: As above throughout the document.

---

# Page: Custom Bazel Rules and Helpers

# Custom Bazel Rules and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zed/settings.json](.zed/settings.json)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/bazel.zig](bazel/bazel.zig)
- [bazel/http_deb_archive.bzl](bazel/http_deb_archive.bzl)
- [bazel/stamp/BUILD.bazel](bazel/stamp/BUILD.bazel)
- [bazel/stamp/genstamp.c](bazel/stamp/genstamp.c)
- [bazel/stamp/stamp.zig](bazel/stamp/stamp.zig)
- [bazel/swig.bzl](bazel/swig.bzl)
- [bazel/zig_proto_library.bzl](bazel/zig_proto_library.bzl)
- [bazel/zig_srcs.bzl](bazel/zig_srcs.bzl)
- [third_party/com_google_sentencepiece/BUILD.bazel](third_party/com_google_sentencepiece/BUILD.bazel)
- [third_party/com_google_sentencepiece/repo.bzl](third_party/com_google_sentencepiece/repo.bzl)
- [third_party/com_google_sentencepiece/sentencepiece.bazel](third_party/com_google_sentencepiece/sentencepiece.bazel)
- [third_party/org_swig_swig/swig.bazel](third_party/org_swig_swig/swig.bazel)
- [third_party/xla/llvm.bzl](third_party/xla/llvm.bzl)
- [tools/workspace_status.sh](tools/workspace_status.sh)
- [zml/tokenizer/sentencepiece/BUILD.bazel](zml/tokenizer/sentencepiece/BUILD.bazel)

</details>



This page documents the custom Bazel build rules and supporting helper files housed in the `bazel/` directory of the ZML codebase. These build rules extend and tailor Bazel’s capabilities to the specific needs of ZML’s complex build pipeline, especially for Zig language support, protocol buffers integration, and third-party dependency handling.

The directory contains Starlark (.bzl) rules and Zig build entry points, covering:

- Custom rules for Zig source and proto compilation
- Helpers for package fetching, patching, and archive extraction
- Facilities for SWIG-based bindings generation
- Low-level runtime stamping and build metadata embedding
- Base Zig library for runfiles support during execution

---

## Overview of Key Files in `bazel/`

| File                    | Purpose                                                                                     |
|-------------------------|---------------------------------------------------------------------------------------------|
| `patchelf.bzl`          | (Not shown) Likely handles ELF binary patching for runtime library dependencies.            |
| `cc_import.bzl`          | (Not shown) Custom import rules for prebuilt C/C++ artifacts or libraries integration.      |
| `http_deb_archive.bzl`   | Implements a custom repository rule to fetch Debian package archives over HTTP, extract specific `data.tar.*` layers, and perform selective unpacking with patch support. |
| `http_aea_archive.bzl`   | (Not shown) Presumably similar to `http_deb_archive.bzl` but targeted to Apple Enterprise Archives (AEA) or related tooling. |
| `swig.bzl`               | Custom Bazel build rule wrapping SWIG execution, generates C++ sources and headers from SWIG interface files with fine control over compiler flags and dependencies. |
| `zig_proto_library.bzl`  | Implements a `zig_proto_library` rule for compiling Protobuf `.proto` definitions to Zig `.pb.zig` sources using a Zig protobuf plugin integration. |
| `zig_srcs.bzl`           | (Not shown) Likely a helper for assembling Zig source sets in Bazel packages.                |
| `stamping/`              | Contains build stamping utilities: generating source files embedding SCM revision/build metadata, integrating C and Zig stamping libraries for build consistency. |
| `bazel.zig`              | Zig source providing runfiles initialization code so binaries can resolve Bazel data dependencies at runtime reliably. |

---

## bazel.zig — Runfiles Initialization (Loading Bazel Data at Runtime)

The `bazel.zig` file implements initialization logic needed to support Bazel’s runfiles manifest system for Zig binaries, enabling Zig programs to locate their data dependencies at runtime regardless of how Bazel executes them.

- The file imports `bazel_runfiles` (a Zig wrapper around Bazel’s runfiles library).
- It exports a special linker-placed initialization function `_bazel_runfiles_init` that captures command-line arguments and environment variables.
- On initialization, it creates a global runfiles resolver `runfiles_global` using Bazel environment variables `RUNFILES_DIR` or `RUNFILES_MANIFEST_FILE` with standard allocator and I/O.
- The function `runfiles(source_repository: []const u8)` wraps access to the `runfiles_global` state scoped to a given repository name.
- The code supports different object formats for proper placement of the init function (Mach-O, ELF).

This allows Zig tools and binaries to resolve their runfiles (data deps) robustly in a Bazel build sandbox.

```zig
export const _bazel_runfiles_init linksection(init_array_section) = &struct {
    fn call(argc: c_int, argv: [*c][*:0]u8, envp: [*:null]?[*:0]u8) callconv(.c) void {
        ...
        runfiles_global = bazel_runfiles.Runfiles.create(...);
    }
}.call;

pub fn runfiles(source_repository: []const u8) !bazel_runfiles.Runfiles.WithSourceRepo {
    return runfiles_global.withSourceRepo(source_repository);
}
```

Sources: `bazel/bazel.zig:1-36`  
---

## swig.bzl — SWIG Rule Wrapper for C++ Bindings Generation

The `swig.bzl` file defines a sophisticated custom Bazel rule `_swig_cc_library` that automates invoking SWIG to generate C++ binding code from SWIG interface files.

### Implementation details:
- It collects compiler flags including C++17 standard, module name, defines, and features.
- It integrates with Bazel’s C++ toolchain detection to add builtin include directories and feature configurations.
- It merges compilation contexts from dependencies to correctly propagate defines and include paths.
- The rule runs SWIG executable `_swig` (defaulting to `@org_swig_swig//:swig`) to produce `.cpp` and `.h` outputs.
- It declares outputs for the generated source and header files and exposes them via Bazel's `DefaultInfo` and `OutputGroupInfo`.
- The façade function `swig_cc_library(name, deps, ...)` wraps this implementation to produce a layered target:
  - A `.swig` target running SWIG
  - Filegroups for generated headers and sources
  - A `cc_library` exposing the full library

This rule allows ZML to embed high-quality C++ bindings generated via SWIG easily and consistently.

```starlark
def _swig_cc_library_impl(ctx):
    ...
    cc_toolchain = find_cc_toolchain(ctx)
    ...
    ctx.actions.run(
        inputs = inputs,
        outputs = outputs,
        executable = ctx.executable._swig,
        arguments = [args],
        ...
    )
    ...
    
_swig_cc_library = rule(
    implementation = _swig_cc_library_impl,
    attrs = { ... },
)

def swig_cc_library(name, deps = [], **kwargs):
    _swig_cc_library(
        name = "{}.swig".format(name),
        deps = deps,
        **kwargs
    )
    native.filegroup(
        name = "{}.hdrs".format(name),
        srcs = [":{}.swig".format(name)],
        output_group = "hdrs",
    )
    native.filegroup(
        name = "{}.srcs".format(name),
        srcs = [":{}.swig".format(name)],
        output_group = "srcs",
    )
    cc_library(
        name = name,
        hdrs = [":{}.hdrs".format(name)],
        srcs = [":{}.srcs".format(name)],
        deps = deps,
    )
```

Sources: `bazel/swig.bzl:1-154`

---

## http_deb_archive.bzl — Custom HTTP Debian Archive Fetch and Extraction

The `http_deb_archive.bzl` Starlark file implements a complex repository rule to fetch Debian `.deb` archives over HTTP and extract their contents for use as Bazel dependencies.

### Key features and flow:
- Accepts either a single `url` or multiple `urls` as download sources.
- Downloads the `.deb` archive, then extracts the embedded `data.tar.*` payload from the Debian package.
- It supports different compression formats (`.gz`, `.xz`, `.zst`) dynamically by checking for presence.
- Selective inclusion and exclusion of specific file patterns inside the archive is supported via `includes` and `excludes` attributes.
- Processes `strip_prefix` to handle directory layout transformations after extraction.
- Creates placeholder marker files `.http_deb_archive.keep` in directories to avoid Bazel pruning.
- Uses a host platform BSD tar tool executable (`@bsd_tar_toolchains_...`) for extraction.
- Integrates patch application and selective file symlinking for local file overlays.
- Maintains reproducibility metadata with integrity hashes mapped for downloaded files and patches.

This rule is tailored to automatically download and unpack Debian archives as Bazel external repositories with fine control.

```starlark
def _http_deb_archive_impl(rctx):
    source_urls = _get_source_urls(rctx)
    archive = _downloaded_archive_name(rctx, source_urls)
    archive_info = rctx.download(source_urls, archive, ...)
    
    host_bsdtar = _host_bsdtar_label(rctx)
    res = rctx.execute([rctx.path(host_bsdtar), "-xf", archive, "--include=data.tar.*"])
    
    for ext in ["gz", "xz", "zst"]:
        data = "data.tar.{}".format(ext)
        if rctx.path(data).exists:
            archive = data
            break
    
    ...
    rctx.file(keep_file, "")
```

Sources: `bazel/http_deb_archive.bzl:1-191 (partial)`

---

## zig_proto_library.bzl — Zig Protobuf Compilation Rule

The `zig_proto_library.bzl` file defines a `zig_proto_library` rule to bridge protobuf `.proto` files with Zig source generation.

### Design and code flow:
- The rule expects exactly one dependency which is a `proto_library` target.
- It relies on a Zig protobuf compiler toolchain (default `@zig-protobuf//:zig_toolchain`).
- Uses an aspect `zig_proto_library_aspect` applied transitively to compile `.proto` files into corresponding `.pb.zig` files.
- Declares `ZigModuleInfo` provider modules for seamless Zig integration.
- Allows custom `import_name` to rename the generated Zig module for user convenience.
- Uses `proto_common.compile` to drive protobuf compilation, ensuring the generated Zig source is properly declared.
- The aspect also handles importing dependencies to produce a complete Zig module graph.

This rule simplifies generating and managing Zig protobuf bindings inside Bazel.

```starlark
def _zig_proto_library_impl(ctx):
    if len(ctx.attr.deps) != 1:
        fail("Requires exactly one 'deps'")

    (dep,) = ctx.attr.deps
    module = dep[ZigModuleInfo]
    import_name = ctx.attr.import_name or ctx.label.name

    if import_name:
        args = {k: getattr(module, k) for k in keys}
        args["name"] = import_name
        module = zig_module_info(**args)
    return [module]

zig_proto_library = rule(
    implementation = _zig_proto_library_impl,
    attrs = {
        "deps": attr.label_list(aspects=[zig_proto_library_aspect], ...),
        "import_name": attr.string(default=""),
    },
    provides = [ZigModuleInfo],
)
```

Sources: `bazel/zig_proto_library.bzl:1-109`

---

## Stamping Utilities — Embedding Build Metadata

In `bazel/stamp/`, a group of build targets and libraries generate source code embedding SCM revision, build timestamp, and other version data for runtime introspection.

- `stamp_cc_src` target generates a C source file `stamp.c` with build-time variables capturing version info.
- `genstamp` binary is a helper C tool to create stamping data from bazel stable/volatile status files.
- These are linked into a `zig_library` called `zig` in the stamp package.
- This stamp library is integrated as a dependency for other components to embed build info.

This stamping infrastructure ensures the generated binaries can report version and source control information for diagnostics and reproducibility.

Sources: `bazel/stamp/BUILD.bazel:1-38`

---

## bazel/BUILD.bazel — Package Build Targets and Dependencies

The root `bazel/BUILD.bazel` defines build targets for this directory:

- `retain_runfiles_init`: A C library exporting a special symbol to force linking of the runfiles init code, with platform-specific linker options.
- `bazel`: A Zig library wrapping `bazel.zig` that provides runfiles initialization support, depending on the runfiles C library and the `stdx` module.

These targets provide foundational binary and library components used throughout the ZML build system.

```starlark
cc_library(
    name = "retain_runfiles_init",
    linkopts = select({
        "@platforms//os:macos": ["-Wl,-u,__bazel_runfiles_init"],
        "//conditions:default": ["-Wl,-u,_bazel_runfiles_init"],
    }),
)

zig_library(
    name = "bazel",
    main = "bazel.zig",
    tags = ["manual"],
    visibility = ["//visibility:public"],
    deps = [
        ":retain_runfiles_init",
        "//stdx",
        "@rules_zig//zig/runfiles",
    ],
)
```

Sources: `bazel/BUILD.bazel:1-23`

---

# Integration and Data Flow Diagrams

Below are mermaid sequence and architecture diagrams illustrating the relationships among these custom Bazel rules and helpers in the ZML build pipeline.

### Diagram 1: Build System Components and Custom Rules Overview

```mermaid
graph TD
    A[Bazel Build Invocations] -->|Uses| B[Custom Bazel Rules]
    B --> C{Custom Rules}
    C --> |Runfiles Support| D[bazel.zig ↔ retain_runfiles_init]
    C --> |SWIG Bindings| E[swig.bzl Rule]
    C --> |Proto to Zig| F[zig_proto_library.bzl]
    C --> |Debian Archives| G[http_deb_archive.bzl]
    C --> |Stamping| H[stamp/]
    
    D -->|Zig Runtime Initialization| I[Zig Binary]
    E -->|Generates C++ Sources| J[C++ Libraries]
    F -->|Generates Zig Proto Sources| K[Zig Libraries]
    G -->|Downloads & Extracts| L[External Dep Data]
    H -->|Generates Build Metadata| M[Version Info Embedded]

    style B fill:#eee,stroke:#333,stroke-width:1px
```

Sources: `bazel/BUILD.bazel`, `bazel/bazel.zig`, `bazel/swig.bzl`, `bazel/zig_proto_library.bzl`, `bazel/http_deb_archive.bzl`, `bazel/stamp/BUILD.bazel`

### Diagram 2: SWIG Code Generation Flow

```mermaid
sequenceDiagram
    participant User as User Build Target
    participant Bazel as Bazel
    participant SWIGExec as SWIG Executable
    participant CppLib as cc_library Target

    User->>Bazel: Requests swig_cc_library(name, interface, srcs, ...)
    Bazel->>SWIGExec: Executes SWIG with args (module, defines, includes, features)
    SWIGExec-->>Bazel: Outputs generated .cpp and .h files
    Bazel->>CppLib: Declares cc_library with generated CPP and headers
    CppLib-->>User: Provides compiled C++ library
```

Sources: `bazel/swig.bzl:7-154`

### Diagram 3: Zig Protobuf Compilation in Bazel Pipeline

```mermaid
flowchart TD
    ProtoLib[proto_library Target]
    zig_proto_library_aspect -->|Compiles .proto to .pb.zig| ZigSrc[Zig Proto Sources]
    ZigMod[zig_proto_library Rule] --> ProtoLib
    ZigMod --> ZigSrc
    ZigSrc --> ZigBuilder[Zig Build Targets]
```

Sources: `bazel/zig_proto_library.bzl`

---

# Summary Table of Custom Rule APIs and Attributes

| Rule Name           | Type                | Key Attributes                                   | Description                                          |
|---------------------|---------------------|-------------------------------------------------|------------------------------------------------------|
| `swig_cc_library`   | `rule` (wrapper fn) | `interface`, `module`, `defines`, `deps`         | Generates C++ binding sources from SWIG interface.  |
| `zig_proto_library` | `rule`              | `deps`, `import_name`                             | Translates protobuf `.proto` files to Zig sources.   |
| `http_deb_archive`  | `repository_rule`   | `url`, `urls`, `strip_prefix`, `includes`, `excludes` | Downloads and extracts Debian package archives.     |

---

# Notes

- The `patchelf.bzl` and `cc_import.bzl` files are not shown but would typically implement binary patching and C/C++ integration helpers, useful in the cross-compilation and runtime packaging steps (likely under `7.2. Runtime Packages`).
- The `http_aea_archive.bzl` is not shown, but aligned with `http_deb_archive.bzl`, probably handles archives for Apple Enterprise Archive formats, relevant for the Metal runtime packaging.
- The stamping system is integrated into the core build to ensure binaries carry version metadata useful for runtime diagnostics and CI traceability.

---

This captures the design, implementation, and data flow of the custom Bazel rules and helpers that enable ZML's extensive build and deployment pipelines.

Sources:  
- `bazel/BUILD.bazel:1-23`  
- `bazel/bazel.zig:1-36`  
- `bazel/swig.bzl:1-154`  
- `bazel/http_deb_archive.bzl:1-191 (partial)`  
- `bazel/zig_proto_library.bzl:1-109`  
- `bazel/stamp/BUILD.bazel:1-38`

---

# Page: Third-Party Dependencies

# 7.1.2 Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [bazel/cc_import.bzl](bazel/cc_import.bzl)
- [bazel/patchelf.bzl](bazel/patchelf.bzl)
- [third_party/libvaxis/repo.bzl](third_party/libvaxis/repo.bzl)
- [third_party/linenoise/BUILD.bazel](third_party/linenoise/BUILD.bazel)
- [third_party/linenoise/linenoise.bazel](third_party/linenoise/linenoise.bazel)
- [third_party/linenoise/repo.bzl](third_party/linenoise/repo.bzl)
- [third_party/non_module_deps.bzl](third_party/non_module_deps.bzl)
- [third_party/stb/BUILD.bazel](third_party/stb/BUILD.bazel)
- [third_party/stb/repo.bzl](third_party/stb/repo.bzl)
- [third_party/stb/stb.BUILD](third_party/stb/stb.BUILD)
- [third_party/xla/BUILD.bazel](third_party/xla/BUILD.bazel)
- [third_party/xla/repo.bzl](third_party/xla/repo.bzl)
- [third_party/xla/xla.bzl](third_party/xla/xla.bzl)
- [third_party/zio/BUILD.bazel](third_party/zio/BUILD.bazel)
- [third_party/zio/progress-parent-file.patch](third_party/zio/progress-parent-file.patch)
- [third_party/zio/repo.bzl](third_party/zio/repo.bzl)
- [third_party/zio/runtime-page-size.patch](third_party/zio/runtime-page-size.patch)
- [third_party/zio/zio.bazel](third_party/zio/zio.bazel)
- [tools/BUILD.bazel](tools/BUILD.bazel)

</details>



This page surveys the third-party dependencies integrated into the ZML codebase under the `third_party/` directory. It details each major external project, the patch sets applied to them, their role in ZML, and their integration points. These dependencies primarily support compilation, runtime, kernel authoring, platform interfacing, and tooling subsystems. We emphasize technical details such as key modules, classes, functions, patch purposes, and data flow where relevant. Two detailed mermaid diagrams map system-level natural language names to their principal code entities for navigation ease.

---

## Overview

The ZML project uses a range of third-party repositories to provide baseline tooling or implement crucial performance-sensitive components. This includes foundational components like XLA for compilation, IREE for runtime execution, zio for asynchronous runtime infrastructure, and advanced GPU kernels such as cutlass, flashattn, and flashinfer cutlass MoE. Other dependencies include DSLs and dialects to author custom kernels (`cute_ir`, `cuda_tile`), hardware-specific kernel sets (`mosaic_tpu`), tokenization tools (`sentencepiece`), utility libraries for terminal UI (`libvaxis`, `linenoise`), Unicode support (`uucode`), graphics (`stb`, `zigimg`), and more.

Most of these libraries are Git repositories fetched and built with Bazel in a hermetic manner. Select dependencies are patched locally to fix bugs, enable features, or adapt to ZML's build/runtime environment.

---

## Dependency List and Description

### 1. XLA

- **Repository:** OpenXLA's XLA compiler Git repository hosted at https://github.com/openxla/xla.git.
- **Role:** Provides the core ML compiler infrastructure, interfacing with MLIR and PJRT to compile models.
- **Patches:** Includes a patch for local CUDA root path defines (`cuda-root-path-local-defines.patch`) to adapt XLA's CUDA detection.
- **Build Integration:** The repository uses the official commit `41370d1124c74d7b93a207136a636d8c631cbed9`, fetched and built via Bazel rules.
- **Nested Dependencies:** XLA itself depends on several auxiliary libraries tracked through Bazel (e.g., Eigen3, LLVM, Shardy, StableHLO, Triton).
- **Key Functions/Classes:** Compilation logic in XLA is complex; its artifacts provide compiled models to ZML's runtime via PJRT.
- **Location:** `third_party/xla/`

### 2. IREE

- **Repository:** IREE is another ML runtime and compiler framework.
- **Role:** Used to support runtime execution and embedding of MLIR-based computations.
- **Integration:** Included alongside XLA to provide alternate or complementary runtime support.
- **Location:** `third_party/iree/`

### 3. zio

- **Repository:** https://github.com/lalinsky/zio
- **Role:** Provides async runtime primitives and scheduling constructs used by ZML to implement non-blocking IO and async execution patterns.
- **Patches:** Two patches are applied:
  - `progress-parent-file.patch` - enables parent process file progress reporting.
  - `runtime-page-size.patch` - modifies memory page size handling in the coroutine stack to adjust alignment and page-size detection.
- **Key Code:** The main source is `src/zio.zig`. After patching, the runtime correctly aligns stack allocators and supports progress file IO.
- **Location:** `third_party/zio/`

### 4. cutlass

- Highly specialized CUDA kernel templates for matrix multiplications.
- Used in custom CUDA kernel implementations.
- Integrated with flashinfer cutlass MoE and other GPU backends.
- **Location:** `third_party/cutlass/` (implied but no explicit repo.bzl shown)

### 5. flashattn

- Provides FlashAttention CUDA kernel implementations for fast attention computations.
- Packed with GPU-optimized kernels utilized by ZML's attention subsystem.
- **Location:** `third_party/flashattn/`

### 6. flashinfer cutlass MoE

- A specialized variant of Cutlass used in FlashInfer MoE mixture of experts kernels.
- Critical for MoE forward kernel dispatch and GPU acceleration.
- **Location:** `third_party/flashinfer_cutlass_moe/`

### 7. cute_ir and cuda_tile

- **cute_ir:** A dialect and IR builder for CuTe (CUDA Tensor Expressions) DSL.
- **cuda_tile:** A DSL for CUDA Tile kernels to efficiently map tensor operations.
- These are vital for authoring compile-time kernels in the ZML embedded kernel DSL.
- **Locations:** `third_party/cute_ir/`, `third_party/cuda_tile/`

### 8. mosaic_tpu

- TPU-specific kernels and dialect that target the Mosaic TPU execution framework.
- Supports TPU backend acceleration.
- **Location:** `third_party/mosaic_tpu/`

### 9. sentencepiece

- Provides the SentencePiece tokenization library.
- Integrated via SWIG bindings for tokenizer support.
- Fundamental for model input processing and tokenization.
- **Location:** `third_party/com_google_sentencepiece/`

### 10. libvaxis

- Terminal UI and widgets library, especially for the system management interface `zml-smi`.
- Provides terminal page layout, widget rendering, and image display.
- **Location:** `third_party/libvaxis/`

### 11. linenoise

- Lightweight line-editing library used for CLI input handling.
- Facilitates command-line interfaces such as the ZML REPL.
- **Location:** `third_party/linenoise/`

### 12. uucode

- Provides Unicode encoding/decoding utilities.
- Supports text processing and UTF handling.
- **Location:** `third_party/uucode/`

### 13. stb

- A collection of single-file public domain libraries for graphics/image loading.
- Used within ZML where lightweight image operations are needed.
- **Location:** `third_party/stb/`

### 14. zigimg

- Zig-native image processing library.
- Used for advanced image manipulations and terminal rendering.
- **Location:** `third_party/zigimg/`

---

## Patch Management

Several dependencies have patch files applied to adapt them for integration and functionality in the ZML ecosystem. For example:

- **zio:**
  - `progress-parent-file.patch` modifies `src/io.zig` to implement the `progressParentFileImpl` function enabling progress reporting on parent process files.
  - `runtime-page-size.patch` modifies `src/coro/stack.zig` to correct and unify memory page size usage in the stack allocator, enhancing runtime stability and compatibility.

- **xla:**
  - `cuda-root-path-local-defines.patch` adjusts CUDA root path definitions to align with the build environment.

Patches are applied using Bazel's `git_repository` rule `patches` attribute, ensuring clean and reproducible builds.

---

## Data Flow and Integration Highlights

- Compilation and runtime components depend heavily on XLA and IREE as base compilers and kernels.
- Kernel generation DSLs (`cute_ir`, `cuda_tile`) are integrated into the build pipeline to produce optimized code for CUDA and TPU.
- GPU-accelerated kernels such as those from flashattn and flashinfer cutlass MoE leverage cutlass for high-throughput matrix operations and MoE routing.
- The async runtime provided by zio allows ZML to implement efficient asynchronous execution, used in aspects like non-blocking IO and event-driven kernels.
- Tokenization integration via SentencePiece and supporting tools provide preprocessing needed by LLM inference.
- Terminal UI and CLI tooling powered by libvaxis and linenoise facilitate user interfaces and tooling capabilities like `zml-smi`.

---

## Diagram 1: Natural Language Dependencies to Core Code Entities

```mermaid
graph TD
    A["XLA (openxla/xla)"] -->|provides| B["MLIR-based Compilation Pipeline"]
    A -->|provides| C["PJRT Client and Device Management"]
    C -->|used by| D["zml.RuntimeSystem"]
    
    E["IREE"] -->|provides| F["Alternate MLIR Runtime Support"]
    F --> D
    
    G["zio (async runtime)"] -->|provides| H["zio.zig: coroutine stack and async primitives"]
    H --> D
    
    I["cutlass"] -->|provides| J["CUDA Matrix Ops Kernels"]
    
    K["flashattn"] -->|provides| L["CUDA Attention Kernels"]
    J --> L
    
    M["flashinfer_cutlass_moe"] -->|provides| N["CUDA MoE Kernels"]
    J --> N
    
    O["cute_ir, cuda_tile"] -->|provide| P["Embedded Kernel DSLs"]
    P --> Q["Kernel Codegen in kernels/"]
    
    R["mosaic_tpu"] -->|provides| S["TPU Kernels & Dialect"]
    S --> D
    
    T["sentencepiece"] -->|provides| U["Tokenization Subsystem"]
    U --> V["zml.tokenize"]
    
    W["libvaxis"] -->|provides| X["Terminal UI Widgets"]
    X --> Y["zml-smi TUI System"]
    
    Z["linenoise"] --> AA["Line-editing CLI Library"]
    AA --> AB["REPL and CLI Input"]
    
    AC["uucode"] --> AD["Unicode Utilities"]
    AD --> V
    
    AE["stb"] --> AF["Image Loading & Processing"]
    AG["zigimg"] --> AF
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#fcf,stroke:#333,stroke-width:2px
    style T fill:#cfc,stroke:#333,stroke-width:2px
    style W fill:#cff,stroke:#333,stroke-width:2px
```

*This diagram maps natural language names of third-party projects to their corresponding code roles and primary code entities or directories referenced in ZML. It aids developers in quickly identifying where in the codebase to find integration points.*

Sources:  
`third_party/non_module_deps.bzl:1-50`  
`third_party/xla/repo.bzl:1-13`  
`third_party/xla/xla.bzl:1-218`  
`third_party/zio/repo.bzl:1-15`  
`third_party/zio/progress-parent-file.patch:1-18`  
`third_party/zio/runtime-page-size.patch:1-138`

---

## Diagram 2: Patch Application and Build Workflow for zio

```mermaid
flowchart LR
    GIT["Git Clone zio from https://github.com/lalinsky/zio"] --> PATCHES["Apply Patches"]
    PATCHES -->|progress-parent-file.patch| PATCH1["Modify src/io.zig for progress file"]
    PATCHES -->|runtime-page-size.patch| PATCH2["Modify src/coro/stack.zig for page alignment"]
    
    PATCH1 & PATCH2 --> BUILD["Bazel Build of zio Library"]
    BUILD --> INTEGRATION["Integration into zml via Bazel deps"]
    INTEGRATION --> RUNTIME["zio.async runtime used in zml Runtime"]
```

*This diagram traces the zio dependency lifecycle: fetching from source, patching for local fixes and enhancements, building via Bazel, and integration into ZML as the async runtime backbone.*

Sources:  
`third_party/zio/repo.bzl:3-14`  
`third_party/zio/progress-parent-file.patch:1-18`  
`third_party/zio/runtime-page-size.patch:1-138`  
`third_party/non_module_deps.bzl:1-50`

---

## Summary Table of Key Third-Party Dependencies

| Dependency                | Role                                      | Location                      | Patches Applied                      |
|---------------------------|-------------------------------------------|-------------------------------|------------------------------------|
| XLA                       | ML compiler backend                       | `third_party/xla/`             | `cuda-root-path-local-defines.patch` |
| IREE                      | ML runtime                                | `third_party/iree/`            | None noted                          |
| zio                       | Async runtime primitives                  | `third_party/zio/`             | `progress-parent-file.patch`, `runtime-page-size.patch` |
| cutlass                   | CUDA matrix multiplication kernels       | `third_party/cutlass/`         | None stated                        |
| flashattn                 | CUDA FlashAttention kernels               | `third_party/flashattn/`       | None stated                        |
| flashinfer_cutlass_moe    | CUDA Mixture-of-Experts kernels with cutlass | `third_party/flashinfer_cutlass_moe/` | None stated                        |
| cute_ir                   | CuTe DSL IR builder                       | `third_party/cute_ir/`         | None stated                        |
| cuda_tile                 | CUDA Tile DSL                             | `third_party/cuda_tile/`       | None stated                        |
| mosaic_tpu                | TPU-specific kernels and dialect          | `third_party/mosaic_tpu/`      | None stated                        |
| sentencepiece             | Tokenization library                      | `third_party/com_google_sentencepiece/` | None stated                        |
| libvaxis                  | Terminal UI rendering and widgets         | `third_party/libvaxis/`        | None stated                        |
| linenoise                 | Lightweight line-editing for CLI          | `third_party/linenoise/`       | None stated                        |
| uucode                    | Unicode utilities                         | `third_party/uucode/`          | None stated                        |
| stb                       | Single-file graphics/image libraries      | `third_party/stb/`             | None stated                        |
| zigimg                    | Zig image processing                      | `third_party/zigimg/`          | None stated                        |

---

## Additional Notes

- The `third_party/non_module_deps.bzl` file enumerates and loads all these third-party repositories as language-agnostic Bazel module extensions. It executes all repository rules together ensuring reproducibility.
- The patch sets and repository versions are pinned for consistent builds.
- The patch files target platform portability, bug fixes, or integration customization rather than adding new features.

---

This comprehensive survey should assist developers and integrators in understanding the external dependencies that ZML builds upon, the rationale for their inclusion, and their linkage to core ZML architecture components.

---

*Document Prepared by: ZML Documentation Team*  
*Date: 2024-06*

---

# Sources

- `third_party/non_module_deps.bzl:1-50`  
- `third_party/xla/repo.bzl:1-13`  
- `third_party/xla/xla.bzl:1-218`  
- `third_party/zio/repo.bzl:1-15`  
- `third_party/zio/progress-parent-file.patch:1-18`  
- `third_party/zio/runtime-page-size.patch:1-138`  
- `third_party/linenoise/repo.bzl:1-10`

---

# Page: Runtime Packages

# Runtime Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/http_deb_archive.bzl](bazel/http_deb_archive.bzl)
- [bazel/zig_srcs.bzl](bazel/zig_srcs.bzl)
- [platforms/cpu/BUILD.bazel](platforms/cpu/BUILD.bazel)
- [platforms/cpu/packages.lock.json](platforms/cpu/packages.lock.json)
- [platforms/cpu/packages.yaml](platforms/cpu/packages.yaml)
- [platforms/cuda/libzml_cuda.BUILD.bazel](platforms/cuda/libzml_cuda.BUILD.bazel)
- [platforms/cuda/packages.lock.json](platforms/cuda/packages.lock.json)
- [platforms/cuda/packages.yaml](platforms/cuda/packages.yaml)
- [platforms/oneapi/libzml_oneapi.BUILD.bazel](platforms/oneapi/libzml_oneapi.BUILD.bazel)
- [platforms/oneapi/oneapi.bzl](platforms/oneapi/oneapi.bzl)
- [platforms/oneapi/oneapi.zig](platforms/oneapi/oneapi.zig)
- [platforms/oneapi/packages.lock.json](platforms/oneapi/packages.lock.json)
- [platforms/oneapi/packages.yaml](platforms/oneapi/packages.yaml)
- [platforms/oneapi/zmlxoneapi.zig](platforms/oneapi/zmlxoneapi.zig)
- [platforms/rocm/libzml_rocm.BUILD.bazel](platforms/rocm/libzml_rocm.BUILD.bazel)
- [platforms/rocm/packages.lock.json](platforms/rocm/packages.lock.json)
- [platforms/rocm/packages.yaml](platforms/rocm/packages.yaml)
- [third_party/rules_distroless/accept-nospace-version-constraints.patch](third_party/rules_distroless/accept-nospace-version-constraints.patch)

</details>



## Purpose and Scope

This document details ZML’s runtime package management system responsible for fetching, assembling, and loading hardware-specific PJRT plugins and their dependencies. These runtime packages include NVIDIA CUDA, AMD ROCm, Intel oneAPI redistributables, CPU runtimes, and others, ensuring that ZML applications run without relying on system-installed libraries. This hermetic packaging avoids common pitfalls such as version conflicts and missing dependencies, facilitating consistent and reproducible deployments.

## Package Management Architecture

ZML employs Bazel's **module extensions** and **http_deb_archive** rules to manage runtime packages. The process entails:

- Downloading pre-built vendor libraries (e.g., NVIDIA, AMD, Intel) and relevant Debian packages from snapshots or official repos.
- Extracting metadata from DEB packages and JSON manifests.
- Defining Bazel `filegroup` and `cc_library` targets encapsulating runtime libraries.
- Assembling a self-contained "sandbox" directory with all runtime files using `copy_to_directory`.
- Applying `patchelf` modifications to adjust RPATH and intercept specific dynamic symbols.

### High-Level Package Flow and Code Entity Mapping

```mermaid
graph TB
    subgraph "Logic Space (Starlark & Zig)"
        CudaBzl["platforms/cuda/cuda.bzl"]
        RocmBzl["platforms/rocm/rocm.bzl"]
        OneApiBzl["platforms/oneapi/oneapi.bzl"]
        OneApiZig["platforms/oneapi/oneapi.zig"]
        HttpDeb["bazel/http_deb_archive.bzl"]
        PatchelfRule["bazel/patchelf.bzl"]
        ZmlxcudaZig["platforms/cuda/zmlxcuda.zig"]
    end

    subgraph "External Sources"
        NvidiaRedist["NVIDIA Redistributables (developer.download.nvidia.com)"]
        AmdRepo["AMD ROCm APT repo (repo.radeon.com)"]
        IntelApt["Intel oneAPI APT (apt.repos.intel.com)"]
        UbuntuSnap["Ubuntu Snapshots (snapshot.ubuntu.com)"]
    end

    subgraph "Bazel Targets & Packages"
        CudaSandbox["@libzml_cuda//:sandbox"]
        RocmSandbox["@libzml_rocm//:sandbox"]
        OneApiSandbox["@libzml_oneapi//:sandbox"]
        CudaPlugin["@libzml_cuda//:libzml_cuda_so"]
        RocmPlugin["@libzml_rocm//:libzml_rocm_so"]
        OneApiPlugin["@libzml_oneapi//:libzml_oneapi_so"]
    end

    NvidiaRedist --> CudaBzl
    AmdRepo --> RocmBzl
    IntelApt --> OneApiBzl
    UbuntuSnap --> HttpDeb

    CudaBzl -- defines --> CudaSandbox
    CudaBzl -- uses --> PatchelfRule
    RocmBzl -- defines --> RocmSandbox
    RocmBzl -- uses --> PatchelfRule
    OneApiBzl -- defines --> OneApiSandbox
    OneApiBzl -- uses --> PatchelfRule

    PatchelfRule -- patches --> CudaPlugin
    PatchelfRule -- patches --> RocmPlugin
    PatchelfRule -- patches --> OneApiPlugin
    
    CudaPlugin -- symbol intercept --> ZmlxcudaZig

    OneApiSandbox -- loaded by --> OneApiZig
```

**Sources:** `[platforms/cuda/cuda.bzl:1-60]()`, `[platforms/rocm/rocm.bzl:1-50]()`, `[platforms/oneapi/oneapi.bzl:1-60]()`, `[platforms/oneapi/oneapi.zig:1-73]()`, `[bazel/http_deb_archive.bzl:1-20]()`, `[bazel/patchelf.bzl:1-40]()`, `[platforms/cuda/zmlxcuda.zig:1-28]()`


## CUDA Runtime Packages

### Package Definition, Versions, and Sources

The CUDA runtime is tightly pinned to specific versions to guarantee stable runtime behavior:

| Component     | Version  | Source Variable      |
|---------------|----------|---------------------|
| CUDA Toolkit  | 13.3.0   | `CUDA_VERSION`      |
| cuDNN         | 9.22.0   | `CUDNN_VERSION`     |
| NVSHMEM       | 3.6.5    | `NVSHMEM_VERSION`   |

Versions are maintained in `cuda.bzl`, and packages are fetched from NVIDIA’s redistributables server through JSON manifests.

### Sandbox Directory Construction

The CUDA sandbox is constructed with:

- The `libzml_cuda.so` PJRT plugin patched for runtime symbol interception.
- CUDA shared libraries: `libcudart.so.13`, `libcublas.so.13`, `libcufft.so.12`, etc.
- Compiler-related binaries and bitcode: `ptxas`, `nvlink`, `libdevice.10.bc`.
- Compatibility libraries for older GPU drivers, e.g., `libcuda.so.1`.

The sandbox is assembled with `copy_to_directory` in `libzml_cuda.BUILD.bazel`, ensuring all dependencies are grouped under a single directory with normalized prefixes.

### Runtime Library Patching via `patchelf`

ZML applies the following modifications to the CUDA runtime shared library:

- RPATH is set to `$ORIGIN` to force loading dependencies from the sandbox directory.
- The dynamic symbol `dlopen` is renamed to `zmlxcuda_dlopen` to intercept and redirect library loads.
- The symbol interceptor implementation resides in `zmlxcuda.zig`, where library names are translated to the sandbox-specific versioned filenames.

This enables control over dynamic library loading to avoid system-level conflicts and is critical for maintaining sandbox isolation.

### Symbol Interception Mechanism (zmlxcuda)

`zmlxcuda_dlopen` intercepts calls to `dlopen` and maps generic CUDA library names to specific versioned files within the sandbox directory. For example, `libcublas.so` is redirected to `libcublas.so.13` found alongside `libzml_cuda.so`. This guarantees consistent linkage with the intended CUDA versions.

## ROCm Runtime Packages

### Package and Dependency Management

ROCm relies on a rich dependency set managed by a `packages.lock.json` file which enumerates debian packages necessary for ROCm runtime functionality, including:

- Core ROCm libraries (HIP, rocBLAS, MIOpen, rocFFT, etc.).
- System packages such as `libdrm-common`, `libatomic1`, and LLVM libs.

Packages URLs point to AMD’s repository as well as official Ubuntu snapshots for system dependencies.

### Sandbox Assembly and Symbol Interposition

The ROCm sandbox bundles all required runtime libraries and AMD device metadata (`amdgpu.ids`). The sandbox is built with a `copy_to_directory` rule similar to CUDA’s but includes additional system libraries.

ROCm employs an interposer library `libzmlxrocm.so` which hooks:

- `dlopen` → `zmlxrocm_dlopen`
- `pthread_attr_setstacksize` → `zmlxrocm_pthread_attr_setstacksize`

This interposition is critical to safely load ROCm libraries and control GPU resource behavior within the sandbox. The `patchelf` rule used here appends `libzmlxrocm.so.0` to DT_NEEDED and renames dynamic symbols to enable this hook.

## Intel oneAPI Runtime Packages

### Package Versions and Source Repositories

The Intel oneAPI runtime is pinned to:

| Component    | Version       |
|--------------|---------------|
| OneAPI       | 2026.1        |
| TCM          | 1.5           |
| UMF          | 1.1           |

Packages are fetched from Intel’s official APT repository (`apt.repos.intel.com`) and Ubuntu snapshots for additional dependencies.

### Sandbox and Environment Setup

The oneAPI sandbox is constructed similarly using `copy_to_directory` including:

- `libzml_oneapi.so` PJRT plugin.
- Intel CC libraries (CCL, MKL, DNNL, TBB, MPI).
- System libraries such as `libnuma1`, `libnl` and `zlib1g`.

The sandbox ensures these binaries and libraries are co-located in a reproducible directory tree with proper RPATH and dependency references.

### Runtime Loader and Environment Configuration

In Zig (`platforms/oneapi/oneapi.zig`), the `load()` function:

1. Detects the hardware presence by checking `/dev/dri` for render nodes.
2. Finds the Bazel runfiles sandbox directory for oneAPI.
3. Sets environment variables for oneAPI internals, notably `ZE_ENABLE_ALT_DRIVERS` pointing to the sandbox driver libraries.
4. Loads the PJRT API from `libzml_oneapi.so` inside the sandbox.

This runtime setup enables the plugin to find and use the sandboxed binary files rather than system-installed drivers and libraries.

```mermaid
sequenceDiagram
    participant App as ZML Application
    participant OneApiZig as platforms/oneapi/oneapi.zig
    participant BazelRunfiles as rules_zig/runfiles
    participant PJRTPlugin as libzml_oneapi.so

    App->>OneApiZig: load()
    OneApiZig->>OneApiZig: hasOneApiDevice() /dev/dri check
    OneApiZig->>BazelRunfiles: rlocation("libzml_oneapi/sandbox")
    OneApiZig->>OneApiZig: setupOneAPIEnv(driver_path)
    Note over OneApiZig: setenv("ZE_ENABLE_ALT_DRIVERS", ...)
    OneApiZig->>PJRTPlugin: pjrt.Api.loadFrom(path)
    PJRTPlugin-->>App: *const pjrt.Api
```

**Sources:** `[platforms/oneapi/oneapi.zig:11-73]()`, `[platforms/oneapi/libzml_oneapi.BUILD.bazel:20-130]()`

## Debian Package Integration with `http_deb_archive`

ZML integrates system dependencies by using a custom Bazel rule, `http_deb_archive`. This rule seamlessly imports Debian packages into the build graph as Bazel repositories by:

- Using package lock JSON files describing package versions, hashes, and URLs.
- Downloading binaries and extracting files.
- Wrapping shared libraries into `filegroup` targets.

The ROCm and oneAPI runtimes utilize this approach to include pinned versions of Ubuntu snapshots packages such as `libc6`, `libnuma1`, and `zlib1g`, ensuring system compatibility without relying on the user environment.

### Example Package Lock File Structure

```json
{
  "packages": [
    {
      "arch": "amd64",
      "key": "libc6_2.35-0ubuntu3.10_amd64",
      "name": "libc6",
      "sha256": "...",
      "urls": ["https://snapshot.ubuntu.com/.../libc6_2.35-0ubuntu3.10_amd64.deb"],
      "version": "2.35-0ubuntu3.10",
      "dependencies": [...]
    },
    ...
  ],
  "version": 1
}
```

**Sources:** `[bazel/http_deb_archive.bzl:1-20]()`, `[platforms/rocm/packages.lock.json:1-225]()`, `[platforms/oneapi/packages.lock.json:1-134]()`


## Sandbox Directory Structure Overview

ZML organizes runtime dependencies inside a sandbox directory structured by the `copy_to_directory` rule. The typical layout:

| Path      | Contents                                                         |
| --------- | ---------------------------------------------------------------- |
| `lib/`    | Shared libraries including PJRT plugin, vendor runtimes, and dependencies. |
| `bin/`    | Runtime tools and binaries (e.g., CUDA compiler tools, probes).  |
| `share/`  | Supplemental data files, e.g., `amdgpu.ids` for ROCm.             |
| `amdgcn/` | ROCm device libraries for AMD GPUs by architecture variant.      |

This layout assures isolation from host system libraries and simplifies environment setup. The file and directory prefixes are normalized so that, for example, libraries in `/usr/lib/x86_64-linux-gnu` are relocated to `lib/`.

**Sources:** `[platforms/cuda/libzml_cuda.BUILD.bazel:18-80]()`, `[platforms/rocm/libzml_rocm.BUILD.bazel:40-120]()`, `[platforms/oneapi/libzml_oneapi.BUILD.bazel:80-148]()`


## Runtime Symbol Resolution Strategy

ZML applies a lazy loading strategy for runtime dynamic symbols, especially important in CUDA. This is achieved by passing linker flags such as:

```ld
-Wl,-z,lazy
```

This deferred symbol resolution allows the program to start even if certain libraries (like CUDA toolkits) are missing on the host. If the runtime does not access the GPU functionality, the missing symbols do not cause failure, improving robustness and flexibility.

Additionally, symbol renaming and interposition (`dlopen` → `zmlxcuda_dlopen` or `zmlxrocm_dlopen`) allow ZML to intercept and correctly resolve runtime library loads within the sandbox.

**Sources:** `[platforms/cuda/libzml_cuda.BUILD.bazel:85-99]()`


## Summary Diagram: Runtime Packaging Workflow and Code Integration

```mermaid
flowchart TD
    UserApp["ZML Application"]
    BazelModules["Bazel Module Extensions"]
    HttpDebLib["http_deb_archive"]
    NvidiaRepos["NVIDIA Redistributables"]
    AmdRepos["AMD ROCm APT Repos"]
    IntelRepos["Intel oneAPI APT Repos"]
    LockFiles["packages.lock.json / packages.yaml"]
    Patchelf["patchelf Bazel Rule"]
    
    Sandboxes["Runtime Sandboxes (copy_to_directory)"]
    PJRTPlugins["PJRT Plugin Shared Libraries"]
    RuntimeLibs["Vendor Runtime Shared Libraries"]
    Tools["Runtime Tools & Device Binaries"]

    Loaders["Runtime Loaders (Zig code e.g., oneapi.zig, zmlxcuda.zig)"]

    UserApp -->|Build/Link| BazelModules
    BazelModules --> HttpDebLib
    BazelModules --> LockFiles
    LockFiles --> NvidiaRepos & AmdRepos & IntelRepos
    BazelModules --> Sandboxes
    Sandboxes --> PJRTPlugins
    Sandboxes --> RuntimeLibs
    Sandboxes --> Tools
    Sandboxes -->|Patchelf| Patchelf
    
    Loaders --> Sandboxes
    UserApp --> Loaders

    classDef code fill:#f9f,stroke:#333,stroke-width:1px;
    class BazelModules, HttpDebLib, Patchelf, Loaders code;
```

This diagram ties the natural-language concepts of runtime package management to concrete code entities and build artifacts within the ZML repository.

---

# References

- `platforms/cuda/cuda.bzl` - CUDA runtime package definition and dependency manifests.
- `platforms/cuda/libzml_cuda.BUILD.bazel` - CUDA sandbox assembly and `patchelf` patching.
- `platforms/cuda/zmlxcuda.zig` - Symbol interception implementation for CUDA runtime.
- `platforms/rocm/packages.lock.json` - Locked versions of ROCm-related Debian packages.
- `platforms/rocm/libzml_rocm.BUILD.bazel` - ROCm sandbox assembly and interposer setup.
- `platforms/rocm/rocm.bzl` - ROCm runtime fetching and patching logic.
- `platforms/oneapi/oneapi.bzl` - oneAPI package fetch and Bazel rules.
- `platforms/oneapi/oneapi.zig` - oneAPI runtime loader and environment setup.
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` - oneAPI sandbox and patchelf rules.
- `bazel/http_deb_archive.bzl` - Debian packaging Bazel integration.
- `bazel/patchelf.bzl` - `patchelf` Bazel custom rules for runtime library patching.

**Sources:** `[platforms/cuda/cuda.bzl:1-60]()`, `[platforms/cuda/libzml_cuda.BUILD.bazel:1-108]()`, `[platforms/cuda/zmlxcuda.zig:1-28]()`, `[platforms/rocm/packages.lock.json:1-225]()`, `[platforms/rocm/libzml_rocm.BUILD.bazel:1-120]()`, `[platforms/rocm/rocm.bzl:1-50]()`, `[platforms/oneapi/oneapi.bzl:1-60]()`, `[platforms/oneapi/oneapi.zig:1-73]()`, `[platforms/oneapi/libzml_oneapi.BUILD.bazel:1-150]()`, `[bazel/http_deb_archive.bzl:1-20]()`, `[bazel/patchelf.bzl:1-40]()`

---

# Page: Cross-Compilation and Deployment

# Cross-Compilation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.vscode/settings.json](.vscode/settings.json)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [README.md](README.md)
- [bazel/zig_options.bzl](bazel/zig_options.bzl)
- [docs/howtos/deploy_on_server.md](docs/howtos/deploy_on_server.md)
- [docs/howtos/dockerize_models.md](docs/howtos/dockerize_models.md)
- [docs/howtos/huggingface_access_token.md](docs/howtos/huggingface_access_token.md)
- [docs/tutorials/getting_started.md](docs/tutorials/getting_started.md)
- [platforms/BUILD.bazel](platforms/BUILD.bazel)
- [platforms/cpu/cpu.zig](platforms/cpu/cpu.zig)
- [platforms/cuda/cuda.zig](platforms/cuda/cuda.zig)
- [platforms/metal/metal.zig](platforms/metal/metal.zig)
- [platforms/neuron/neuron.zig](platforms/neuron/neuron.zig)
- [platforms/platforms.zig](platforms/platforms.zig)
- [platforms/rocm/rocm.zig](platforms/rocm/rocm.zig)
- [platforms/tpu/tpu.zig](platforms/tpu/tpu.zig)
- [third_party/arocc/arocc.bazel](third_party/arocc/arocc.bazel)

</details>



## Purpose and Scope

This document explains how to cross-compile ZML models for different target architectures and hardware accelerators, and how to deploy the resulting artifacts to production environments. ZML leverages Bazel's platform and toolchain resolution to allow developers to build executables on a development machine (e.g., macOS ARM64) that target diverse production environments (e.g., Linux x86_64 with NVIDIA GPUs or AWS Trainium).

The deployment workflow covers creating self-contained TAR archives, containerizing models as OCI images, and managing the runtime dependencies required by different hardware backends.

**Sources:** [README.md:18-26](), [README.md:92-101](), [docs/howtos/deploy_on_server.md:1-12]()

---

## Cross-Compilation Architecture

ZML uses Bazel's configuration transitions and platform constraints to decouple the build host from the execution target. A single build command can specify the target OS, CPU architecture, and one or more hardware acceleration backends via build flags.

### Mapping Build Flags to Code Entities

The following diagram bridges the natural language selection of platforms to the specific Bazel and Zig entities used in the codebase:

```mermaid
graph TD
    subgraph "CLI_Selection"
        FlagPlatform["--platforms=@zml//platforms:linux_amd64"]
        FlagCuda["--@zml//platforms:cuda=true"]
        FlagConfig["--config=release"]
    end

    subgraph "Bazel_Resolution"
        PlatformDef["platform(name='linux_amd64')\n//platforms/BUILD.bazel"]
        ZigToolchain["@rules_zig//zig/target:all"]
        CudaPlugin["libzml_cuda.so PJRT plugin\n(packaged inside sandbox)"]
    end

    subgraph "Zig_Implementation_Space"
        ZmlPlatform["zml.Platform enum\n(platforms/platforms.zig)"]
        PjrtApi["pjrt.Api interface\n(pjrt/c_api.zig)"]
        Context["zml.Context runtime state\n(zml/context.zig)"]
    end

    FlagPlatform --> PlatformDef
    FlagCuda --> CudaPlugin
    PlatformDef --> ZigToolchain
    ZigToolchain --> ZmlPlatform
    CudaPlugin --> PjrtApi
    PjrtApi --> ZmlPlatform
    ZmlPlatform --> Context
```

This covers how compiler flags map through Bazel platform definitions and runfiles to the runtime ZML entities handling hardware resource management.

**Sources:** [platforms/BUILD.bazel:70-82](), [MODULE.bazel:86-92](), [MODULE.bazel:191-192](), [platforms/BUILD.bazel:57-68]()

---

## Target Platform Selection

ZML supports cross-compilation to major server and desktop architectures. Platform definitions are located in `platforms/BUILD.bazel`. These definitions include necessary constraints such as CPU architecture, OS, and the required GLIBC version for Linux targets.

| Target Platform | Bazel Platform Flag | Constraint Values |
|-----------------|---------------------|-------------------|
| Linux x86_64    | `--platforms=@zml//platforms:linux_amd64` | `@platforms//cpu:x86_64`, `@platforms//os:linux`, `@llvm//constraints/libc:gnu.2.28` |
| Linux ARM64     | `--platforms=@zml//platforms:linux_arm64` | `@platforms//cpu:aarch64`, `@platforms//os:linux`, `@llvm//constraints/libc:gnu.2.28` |
| macOS x86_64    | `--platforms=@zml//platforms:macos_amd64` | `@platforms//cpu:x86_64`, `@platforms//os:macos` |
| macOS ARM64     | `--platforms=@zml//platforms:macos_arm64` | `@platforms//cpu:aarch64`, `@platforms//os:macos` |

### Platform Selection Example

To build a model for a Linux x86_64 server from a macOS laptop:

```bash
bazel build --config=release //examples/llm \
    --platforms=@zml//platforms:linux_amd64
```

This instructs Bazel to produce ELF files compatible with Linux x86_64, including platform-specific compiler flags and linking.

**Sources:** [platforms/BUILD.bazel:70-114](), [docs/howtos/deploy_on_server.md:37-43]()

---

## Hardware Accelerator Selection

Hardware support is enabled via boolean flags defined in `platforms/BUILD.bazel`. These flags control which hardware-specific PJRT plugins and runtimes are built and linked into the final artifacts. Each accelerator runtime provides a `load()` function in Zig that loads its PJRT plugin and runtime libs from a sandbox directory in runfiles.

| Accelerator   | Bazel Flag                 | Runtime Plugin Shared Library       |
|---------------|----------------------------|------------------------------------|
| NVIDIA CUDA   | `--@zml//platforms:cuda=true`    | `libzml_cuda.so` (platforms/cuda) |
| AMD ROCm      | `--@zml//platforms:rocm=true`    | `libzml_rocm.so` (platforms/rocm) |
| Google TPU    | `--@zml//platforms:tpu=true`     | `libzml_tpu.so` (platforms/tpu)   |
| AWS Neuron    | `--@zml//platforms:neuron=true`  | `libzml_neuron.so` (platforms/neuron) |
| Intel OneAPI  | `--@zml//platforms:oneapi=true`  | `libzml_oneapi.so` (platforms/oneapi) |
| CPU (Default) | `--@zml//platforms:cpu=true`     | `libzml_cpu.so` (platforms/cpu)   |

Disabling CPU backend (`--@zml//platforms:cpu=false`) can speed up compile time when targeting specialized accelerators.

At runtime, `zml.Platform.load()` invokes the relevant platform's `load()` function (platforms/platforms.zig), which loads the proper PJRT plugin shared library via `dlopen()` from an embedded sandbox path in runfiles, ensuring isolation and version consistency.

**Sources:** [platforms/BUILD.bazel:14-20](), [platforms/platforms.zig:15-48](), [platforms/cuda/cuda.zig:29-132](), [platforms/rocm/rocm.zig:14-73](), [platforms/tpu/tpu.zig:12-60](), [platforms/neuron/neuron.zig:98-150](), [platforms/cpu/cpu.zig:13-43]()

---

## Creating Deployment Archives with tar.bzl

To distribute ZML applications, the Bazel build can produce a self-contained archive containing the built binaries and all required runtime dependencies via the `tar.bzl` rules. This tarball is highly reproducible and suitable for transfer to production servers.

Example minimal snippet from a `BUILD.bazel`:

```python
load("@tar.bzl//tar:mtree.bzl", "mtree_spec")
load("@tar.bzl//tar:tar.bzl", "tar")

mtree_spec(
    name = "mtree",
    srcs = [":simple_layer"],  # Target executable and runfiles
)

tar(
    name = "archive",
    srcs = [":simple_layer"],
    args = ["--options", "zstd:compression-level=9"],
    compress = "zstd",
    mtree = ":mtree",
)
```

- `mtree_spec` generates a manifest of the target files and runfiles, including required `libzml_*` shared libs.
- `tar` packages these files into a `.tar.zst` archive with strong compression.

This packaged artifact can be securely transferred to deployment servers.

**Sources:** [MODULE.bazel:47](), [MODULE.bazel:73-82](), [docs/howtos/dockerize_models.md:62-90]()

---

## Deployment Workflow

The typical production deployment flow is:

```mermaid
sequenceDiagram
    participant Dev as "Developer Machine"
    participant Bazel as "Bazel Build Engine"
    participant Artifacts as "Bazel Outputs (bazel-bin/)"
    participant Server as "Remote Production Server"

    Dev->>Bazel: bazel build @ --config=release
    Bazel->>Bazel: Cross-compilation and linking for target platform
    Bazel->>Artifacts: Generate TAR archive with runfiles and PJRT libs
    Dev->>Server: scp archive.tar.zst server:/deploy/path
    Server->>Server: tar xvf archive.tar.zst -C /deploy/path
    Server->>Server: ./examples/mnist/mnist --model=./weights.safetensors
    Note over Server: zml.Platform loads appropriate PJRT plugin via dlopen()
```

- Bazel performs the configured cross-compilation using selected platforms and enabled accelerators.
- The archive includes runtime shared libraries for accelerators inside a sandbox.
- On the server, simple untar and binary execution suffices.
- The binary dynamically loads runtime plugins as needed.

**Sources:** [docs/howtos/deploy_on_server.md:89-114](), [docs/howtos/dockerize_models.md:18-30](), [platforms/BUILD.bazel:129-137]()

---

## Containerization: OCI and Docker Image Creation

ZML supports building OCI-compliant container images integrated with Bazel using `rules_oci` (declared in MODULE.bazel). This offers an alternative to tarballs, appropriate for Kubernetes, cloud environments, or container runtime management.

Example from `MODULE.bazel`:

```python
oci_image(
    name = "image_",
    base = "@distroless_cc_debian12",
    entrypoint = ["./simple_layer"],
    tars = [":archive"],
)

platform_transition_filegroup(
    name = "image",
    srcs = [":image_"],
    target_platform = "@zml//platforms:linux_amd64",
)
```

Key points:

- The `oci_image` rule bundles the previously created TAR archive into a container image with a distroless Debian 12 base.
- The `platform_transition_filegroup` ensures the image is tagged/built for the target platform (e.g., Linux x86_64).
- This supports consistent cross-architecture container builds from any host OS.

Container images contain the entire runtime, including PJRT plugins and redistributable driver libraries in their sandbox directories.

**Sources:** [MODULE.bazel:29](), [MODULE.bazel:42](), [docs/howtos/dockerize_models.md:109-131]()

---

## Build Configurations and Usage Patterns (.bazelrc)

ZML exposes several build configurations in `.bazelrc` to streamline various use cases.

| Config    | Effect                                                | Use Case                      |
|-----------|-------------------------------------------------------|-------------------------------|
| release   | `--compilation_mode=opt`, `--@rules_zig//zig/settings:mode=release_safe`, stripped binaries | Production optimized builds   |
| debug     | Debug mode for Zig code, optimized backend (`--@rules_zig//zig/settings:mode=debug`) | Development debugging          |
| alldebug  | Full debug mode even for backends (`--compilation_mode=dbg`) | Full debug for troubleshooting |
| native    | `--copt=-march=native`, CPU architecture specific optimizations | Local native performance build |

### Example Run Command with Cross-Compilation and Acceleration

```bash
bazel run --config=release //examples/llm --@zml//platforms:cuda=true -- --model=hf://meta-llama/Llama-3.2-1B-Instruct --prompt="Write a haiku about Zig"
```

This builds and runs the LLM example targeting Linux x86_64 with CUDA GPU support from any supported host platform (e.g., macOS ARM64).

**Sources:** [.bazelrc:95-114](), [README.md:103-107]()

---

# Summary

This page has detailed how to use Bazel's platform and configuration system to cross-compile ZML models and runtimes for various target architectures and accelerator platforms. We covered the declaration and mapping of platforms in `platforms/BUILD.bazel`, the role of platform-specific PJRT plugins, packaging via tar archives or OCI images, and the typical deployment workflow.

Understanding these layers empowers developers to build, distribute, and deploy ZML-powered AI inference stacks efficiently across heterogeneous hardware environments.

---

# Additional Mermaid Diagram: Mapping Natural Language Deployment Concepts to Code Entities

```mermaid
graph TD
    Client["User CLI"]
    BazelFlags["Bazel Flags (--platforms, --@zml//platforms:cuda)"]
    ModuleBazel["MODULE.bazel (dependency versioning)"]
    PlatformDefs["platforms/BUILD.bazel (platform definitions, flags)"]
    ZigOptions["bazel/zig_options.bzl (Zig build flags)"]
    PlatformZig["platforms/platforms.zig\nPlatform enum + load()"]
    PJRT["PJRT API Layer\n(pjrt/c_api.zig)"]
    Runtime["Runtime System\n(zml/context.zig)"]
    TarRules["tar.bzl rules\n(create deployment archives)"]
    OCIImage["rules_oci\n(container images)"]

    Client --> BazelFlags
    BazelFlags --> PlatformDefs
    BazelFlags --> ZigOptions
    PlatformDefs --> ModuleBazel
    ZigOptions --> ModuleBazel
    PlatformDefs --> PlatformZig
    PlatformZig --> PJRT
    PJRT --> Runtime
    Package["Packaging"] --> TarRules
    Package --> OCIImage
    BazelFlags --> Package
```

This diagram connects the user perspective through Bazel and configuration to the concrete code modules responsible for platform selection, runtime loading, and deployment packaging.

---

# Additional Mermaid Diagram: Runtime Flow for Platform Plugin Loading

```mermaid
sequenceDiagram
    participant Main as "Main CLI Executable"
    participant Context as "zml.Context"
    participant PlatformEnum as "zml.Platform enum"
    participant PlatformLoad as "platforms/platforms.zig load()"
    participant PJRTLib as "PJRT Plugin (libzml_*.so)"
    participant LinuxDeps as "Sandboxed Runtime deps"

    Main->>Context: Initialize runtime context
    Context->>PlatformEnum: Query to select target platform
    PlatformEnum->>PlatformLoad: Call load() for platform
    PlatformLoad->>PJRTLib: dlopen() platform PJRT shared library
    PJRTLib->>LinuxDeps: Run environment setup (e.g., CUDA compat)
    PJRTLib-->>PlatformLoad: Provide pjrt.Api struct
    PlatformLoad-->>Context: Return platform API for runtime use
    Context-->>Main: Ready to execute compiled model code
```

This trace clarifies how platform-specific runtime plugin loading occurs dynamically based on the configuration and environment.

---

**Sources:**  
[README.md:18-26](), [README.md:92-101](), [platforms/BUILD.bazel:5-140](), [platforms/platforms.zig:15-48](),  
[platforms/cuda/cuda.zig:17-132](), [platforms/rocm/rocm.zig:14-73](), [platforms/tpu/tpu.zig:10-60](),  
[platforms/neuron/neuron.zig:13-150](), [platforms/cpu/cpu.zig:13-43](), [MODULE.bazel:20-53](),  
[docs/howtos/deploy_on_server.md:1-114](), [docs/howtos/dockerize_models.md:18-131](), [.bazelrc:44-114]()

---

# Page: CI and Development Tools

# CI and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/runs-on.yml](.github/runs-on.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [bin/zml-smi/BUILD.bazel](bin/zml-smi/BUILD.bazel)
- [examples/benchmark/BUILD.bazel](examples/benchmark/BUILD.bazel)
- [examples/mnist/BUILD.bazel](examples/mnist/BUILD.bazel)
- [stdx/flags.zig](stdx/flags.zig)
- [third_party/abseil-cpp/bmi2intrin.patch](third_party/abseil-cpp/bmi2intrin.patch)
- [third_party/grpc/grpc++_unsecure-visibility.patch](third_party/grpc/grpc++_unsecure-visibility.patch)
- [third_party/grpc/protobuf-35-upb-load.patch](third_party/grpc/protobuf-35-upb-load.patch)
- [tools/rocprofv3.sh](tools/rocprofv3.sh)
- [tools/xprof/BUILD.bazel](tools/xprof/BUILD.bazel)
- [tools/xprof/main.py](tools/xprof/main.py)
- [tools/xprof/requirements.in](tools/xprof/requirements.in)
- [tools/xprof/requirements.lock.txt](tools/xprof/requirements.lock.txt)
- [tools/xspace_to_perfetto/BUILD.bazel](tools/xspace_to_perfetto/BUILD.bazel)
- [zml/profiling/tracer.zig](zml/profiling/tracer.zig)

</details>



This page documents the continuous integration setup using GitHub Actions, the hosting environment configuration, the internal tracing and profiling subsystem, trace conversion tooling, ZLS editor integration, and debugging helpers incorporated in the ZML project.

---

## 1. GitHub Actions CI

The ZML project uses GitHub Actions for continuous integration workflows, defined in `.github/workflows/ci.yaml`. The workflow triggers on pushes to `master`, tags, and pull requests.

### Matrix and Job Configuration

The main job named `ci` runs multiple build configurations defined in a matrix (`matrix.target`) across hardware platforms:

| Target  | Bazel Options                                               | Runs-on Labels                                              | Runs Tests?       | Self Hosted? |
|---------|-------------------------------------------------------------|-------------------------------------------------------------|-------------------|--------------|
| cpu     | `""`                                                        | Dynamic labels including `runs-on=${{ github.run_id }}-ci-cpu`, `runner=16cpu-linux-x64`, `family=c8+c7`, `image=ubuntu24-amd64`          | Yes               | No           |
| neuron  | `--@zml//platforms:neuron=true --@zml//platforms:cpu=false` | Similar to CPU but labeled as `ci-neuron`                    | No                | No           |
| tpu     | `--@zml//platforms:tpu=true --@zml//platforms:cpu=false`    | Similar to CPU but labeled as `ci-tpu`                       | No                | No           |
| cuda    | `--@zml//platforms:cuda=true --@zml//platforms:cpu=false`   | Self-hosted runners labeled with `"self-hosted"` and `"platform=cuda"` | Yes               | Yes          |
| rocm    | `--@zml//platforms:rocm=true --@zml//platforms:cpu=false`   | Self-hosted runners labeled with `"self-hosted"` and `"platform=rocm"` | Yes               | Yes          |

The runner machine specifications typically involve 16 CPU cores, Ubuntu 24 image for x86_64, 80GB volume, and extra caching via S3 for bazel disk cache and dependencies.

### Execution Steps

Every CI job performs the following steps:

- Checkout code using `actions/checkout@v6`.
- For self-hosted runners, fix permission of `/tmp/zig-cache` and `/tmp/zml` directories.
- Setup Bazel using `bazel-contrib/setup-bazel@0.19.0` with version 1.28.1, configured for remote cache if available and appropriate cleanup GC policies.
- Execute bazel commands:
  - `bazel mod graph` to print module and dependency graph.
  - `bazel query --output=graph` for dependency graph of the build targets.
  - `bazel cquery` continuous query for build graph details.
  - `bazel build` to build all targets.
  - Optionally run tests with `bazel test` if `run_tests` is true.

### Lint job

In addition to CI builds, a separate job `lint` runs on smaller machines with 4 CPUs, ubuntu24-amd64 image. It performs Zig code formatting check (`zig fmt --check`) and searches for disallowed autofix tags (`// autofix`).

#### Mermaid Diagram: GitHub Actions CI Workflow Structure

```mermaid
graph TD
    A[Trigger: push/pr/tags] --> B[CI job: matrix.target]
    B --> C{Matrix Targets}
    C -->|cpu| D[Setup Bazel, Build, Test]
    C -->|neuron| E[Setup Bazel, Build, No Tests]
    C -->|tpu| F[Setup Bazel, Build, No Tests]
    C -->|cuda| G[Setup Bazel, Build, Test on self-hosted runner]
    C -->|rocm| H[Setup Bazel, Build, Test on self-hosted runner]
    B --> I[Lint Job]
    I --> J[Zig fmt check]
    I --> K[No autofix grep]
```

Sources: [.github/workflows/ci.yaml:1-128](), [.github/runs-on.yml:1-11]()

---

## 2. Runs-On Configuration for Self-Hosted Runners

Self-hosted runs are orchestrated with custom labeling. Labels include architecture, CPU count, OS image, volume size, and special flags like `extras=s3-cache`.

This labeling allows flexible matrix job dispatching and runner filtering. For example, CUDA and ROCm runners are explicitly self-hosted and labeled with `"platform=cuda"` or `"platform=rocm"`.

The `runs-on/action@v2.1.0` action is used to resolve these labels into runner selection.

The `.github/runs-on.yml` script installs a Bazel remote cache service (`bzlcache`) on the runner machines, which helps speed up builds with a persistent remote cache backed by S3.

Sources: [.github/workflows/ci.yaml:20-64](), [.github/runs-on.yml:1-11]()

---

## 3. Profiling Subsystem: Tracer

ZML exposes a tracing API in Zig at `zml/profiling/tracer.zig`. It provides a lightweight `Span` struct allowing marking scope regions of code with Begin and End trace events.

### Span Interface and Metadata Encoding

- `Span.start(name: []const u8)` creates and starts a new trace span with a given name.
- `Span.end()` stops the span.
- A `span` function supports compile-time encoding of structured metadata into the span name for rich trace context.
- Dynamic metadata cases use `formatSpanName` for runtime allocation.

Annotations support hardware-specific trace markers:

- Linux + CUDA uses NVTX ranges.
- Linux + ROCm uses ROCtx ranges.
- macOS uses `os_signpost` intervals.

### Implementation Highlights

- The Zig code calls a C bridge interface `c.zml_traceme_start` and `c.zml_traceme_stop`.
- Metadata encoding uses Zig reflection to serialize fields into the span name string.
- Only data-safe primitives and enums are supported for metadata.
- Metadata keys disallow `#` character for safe parsing.
- For full dynamic metadata, an allocator is provided for string storage.

### Mermaid Diagram: Tracing Subsystem Data Flow

```mermaid
graph TD
    subgraph "Zig Tracer [zml/profiling/tracer.zig]"
        Span_start["Span.start(name)"]
        Span_end["Span.end()"]
        span_fn["span(comptime name, metadata)"]
        appendEncodedName["appendEncodedName()"]
        formatSpanName["formatSpanName()"]
    end

    subgraph "C Bridge [c.zml_traceme_start/stop]"
        Start_c["c.zml_traceme_start"]
        Stop_c["c.zml_traceme_stop"]
    end

    Span_start --> Start_c
    Span_end --> Stop_c
    span_fn --> appendEncodedName
    appendEncodedName --> Start_c
    formatSpanName --> Start_c
```

Sources: [zml/profiling/tracer.zig:8-59](), [zml/profiling/tracer.zig:63-74](), [zml/profiling/tracer.zig:114-150]()

---

## 4. Hardware Profiler Wrappers

ZML includes helper wrappers for common hardware profilers:

- **NVIDIA Nsight Systems (nsys)**: Wrapped with convenience Bazel targets to launch profiling tools alongside ZML binaries.
- **ROCm rocprofv3**: A Bash wrapper script (`tools/rocprofv3.sh`) which sets up a sandboxed ROCm runtime environment from Bazel’s runfiles, then executes `rocprofv3` with extensive default tracing flags.

This script sets environment variables, locates sandbox root directories, and appends flags:

```bash
    --sys-trace
    --runtime-trace
    --hip-trace
    --kernel-trace
    --memory-copy-trace
    ...
    --output-format pftrace
```

Sources: [tools/rocprofv3.sh:1-51]()

---

## 5. Trace Conversion: xprof and xspace_to_perfetto

ZML uses the `xprof` tool suite to convert XLA `XSpace` protobuf trace captures into the Perfetto trace format for visualization.

### xprof Tool

- Implemented as a Python Bazel binary (`tools/xprof/main.py`).
- Launches the `xprof_nightly` package server with configured logging directory, max concurrent worker threads (32), and serves over port 6006 by default.
- Supports command line options forwarded from the user.

### Data Flow Diagram: xprof Trace Conversion Pipeline

```mermaid
graph LR
    XSpace[XSpace Proto Trace File] --> xprof_main[tools/xprof/main.py]
    xprof_main --> xprof_cli[xprof.cli.xprof_cli.main()]
    xprof_cli --> xprof_pkg[xprof_nightly/pkg]
    xprof_cli --> Perfetto[Perfetto Trace Viewer (Port 6006)]
```

Sources: [tools/xprof/main.py:1-42](), [tools/xprof/BUILD.bazel:1-19]()

---

## 6. ZLS / Editor Integration

The ZML codebase integrates with Zig Language Server (ZLS), enabling IDEs/editors to provide language features like code completion, diagnostics, and navigation.

- ZLS connects closely to the workspace Bazel build configuration.
- Uses the robust Bazel and Zig toolchain for symbol resolution and compilation.
- The `stdx.flags` package enables CLI parsing for various internal tools, facilitating editor tooling and tooling invocation.

This infrastructure helps maintain strong developer ergonomics when working with large builds and complex source layout.

Sources: [stdx/flags.zig:1-165]()

---

## 7. Debugging Helpers

A set of helper tools augment development and debugging:

- CLI parsing helpers in `stdx.flags.zig` implement robust, deterministic, long-option-only command-line interfaces to simplify test and benchmark tooling.
- The `zml-smi` tool (build defined in `bin/zml-smi/BUILD.bazel`) is a comprehensive accelerator system management interface supporting multi-backend monitoring with outputs ranging from terminal UI to Prometheus.

The `zml-smi` binary is packaged with necessary sandboxed runtime libraries and deployed as platform-appropriate tar and OCI images supporting Linux (amd64, arm64) and macOS (arm64).

Sources: [bin/zml-smi/BUILD.bazel:1-220](), [stdx/flags.zig:1-165]()

---

# Summary Diagram: Natural Language Concepts and Key Code Entities

```mermaid
graph TD
    subgraph GitHub Actions CI
        ci_yaml[".github/workflows/ci.yaml"]
        runs_on_yaml[".github/runs-on.yml"]
    end

    subgraph Tracing and Profiling
        tracer_zig["zml/profiling/tracer.zig"]
        rocprofv3_sh["tools/rocprofv3.sh"]
    end

    subgraph Trace Conversion
        xprof_main["tools/xprof/main.py"]
        xprof_bazel["tools/xprof/BUILD.bazel"]
    end

    subgraph CLI and Debug Tools
        flags_zig["stdx/flags.zig"]
        zml_smi_build["bin/zml-smi/BUILD.bazel"]
    end

    ci_yaml --> runs_on_yaml
    tracer_zig --> rocprofv3_sh
    xprof_main --> xprof_bazel
    zml_smi_build --> flags_zig
```

This diagram maps the natural language concepts to the concrete filenames and code entities held in the ZML codebase relevant for CI, profiling, trace conversion, and tooling.

---

# References

- CI pipeline and matrix: `.github/workflows/ci.yaml` [lines 1-129]()
- Runner environment config: `.github/runs-on.yml` [lines 1-13]()
- Tracing API and Span: `zml/profiling/tracer.zig` [lines 8-59](), [lines 63-74](), [lines 114-150]()
- ROCm profiler wrapper: `tools/rocprofv3.sh` [lines 1-52]()
- xprof trace conversion: `tools/xprof/main.py` [lines 1-43](), `tools/xprof/BUILD.bazel` [lines 1-20]()
- CLI argument parsing: `stdx/flags.zig` [lines 1-165]()
- System Management Interface build: `bin/zml-smi/BUILD.bazel` [lines 1-220]()

This concludes the documentation for ZML's CI setup and development tooling.

---

# Page: zml-smi: System Management Interface

# zml-smi: System Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/runs-on.yml](.github/runs-on.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [bin/zml-smi/BUILD.bazel](bin/zml-smi/BUILD.bazel)
- [bin/zml-smi/info/device_info.zig](bin/zml-smi/info/device_info.zig)
- [bin/zml-smi/main.zig](bin/zml-smi/main.zig)
- [bin/zml-smi/prometheus/exposition.zig](bin/zml-smi/prometheus/exposition.zig)
- [bin/zml-smi/tui/pages/detail.zig](bin/zml-smi/tui/pages/detail.zig)
- [bin/zml-smi/tui/pages/detail/gpu_detail.zig](bin/zml-smi/tui/pages/detail/gpu_detail.zig)
- [bin/zml-smi/tui/top.zig](bin/zml-smi/tui/top.zig)
- [bin/zml-smi/tui/widgets/device_card.zig](bin/zml-smi/tui/widgets/device_card.zig)
- [bin/zml-smi/tui/widgets/process_table.zig](bin/zml-smi/tui/widgets/process_table.zig)
- [examples/benchmark/BUILD.bazel](examples/benchmark/BUILD.bazel)
- [examples/mnist/BUILD.bazel](examples/mnist/BUILD.bazel)
- [stdx/flags.zig](stdx/flags.zig)

</details>



`zml-smi` is a cross-platform system management utility designed for monitoring GPUs and hardware accelerators commonly used in machine learning workloads. It provides real-time monitoring of device utilization, memory usage, power consumption, and temperatures. The tool supports various hardware backends including NVIDIA (NVML), AMD (AMD SMI), AWS Neuron, Google TPU, and Intel (OneAPI), enabling broad coverage across platforms.

This page serves as a high-level overview of the `zml-smi` tool, describing its architecture, detection scheme, UI, and output formats. Detailed technical documentation of device backends and output layers are located in child pages:

- [Device Backends and Metrics Collection](#8.1)
- [Output Modes and TUI](#8.2)

---

## Architecture Overview

The primary architecture of `zml-smi` centers on a **Collector** component that orchestrates metrics gathering from various platform-specific backends. This consolidated state is then delivered to multiple output modules such as an interactive Terminal UI (TUI), Prometheus exporter, or data-format converters (CSV, JSON).

### Core Data Flow

- The CLI entrypoint is implemented in `main.zig`. This executable initializes the `Collector` which cycles through enabled device backends and collects device information on a configurable poll interval.
- The `Collector` holds device metrics in **DoubleBuffers** to allow atomic, lock-free reads by UI and API server components without blocking ongoing updates.
- Detected hardware backends each implement a platform-specific module responsible for metrics polling and data normalization.
- Output modules consume the collector's data snapshot for rendering or exposing metrics.

**ZML-SMI Entity Mapping**

```mermaid
graph TD
    MAIN["main.zig"]

    COLLECTOR["Collector (collector.zig)"]
    DOUBLE_BUF["DoubleBuffer (double_buffer.zig)"]

    NVML["platforms/nvml"]
    AMDSMI["platforms/amdsmi"]
    NEURON["platforms/neuron"]
    TPU["platforms/tpu"]
    ONEAPI["platforms/oneapi"]

    TUI["tui/top.zig"]
    PROM["prometheus/Server"]
    JSON["json.zig"]
    CSV["csv.zig"]

    MAIN --> COLLECTOR
    COLLECTOR --> NVML
    COLLECTOR --> AMDSMI
    COLLECTOR --> NEURON
    COLLECTOR --> TPU
    COLLECTOR --> ONEAPI

    COLLECTOR --> DOUBLE_BUF

    MAIN --> TUI
    MAIN --> PROM
    MAIN --> JSON
    MAIN --> CSV

    style MAIN stroke-width:2px
    style COLLECTOR stroke-width:2px
```

Sources: [bin/zml-smi/main.zig:12-133, 80-170](), [bin/zml-smi/info/device_info.zig:1-24]()

---

## Device Backends and Detection

`zml-smi` dynamically detects supported hardware accelerators at runtime by inspecting device interfaces and system nodes.

| Backend      | Target Enum   | Detection Mechanism                                    |
|--------------|---------------|--------------------------------------------------------|
| CUDA         | `.cuda`       | Presence of `/dev/nvidiactl` device file               |
| ROCm         | `.rocm`       | Presence of `/dev/kfd` device file                      |
| OneAPI       | `.oneapi`     | Scan DRM render nodes with Intel vendor ID `0x8086`    |
| Neuron       | `.neuron`     | Presence of `/dev/neuron0*` prefixed devices            |
| TPU          | `.tpu`        | Presence of `/dev/accel0` or `/dev/vfio/0` devices     |

The detection logic ensures that only available platforms are activated for data collection.

### Intel OneAPI Backend (Sysfs-based)

The OneAPI backend relies on Linux sysfs interfaces and DRM render nodes to discover and poll Intel GPU devices. It enumerates `/dev/dri` render nodes, filters by vendor ID, and reads power, temperature, and energy metrics via hwmon paths.

- Device scanning and vendor filtering are primarily implemented in `platforms/oneapi/monitor.zig`.
- The backend also reads sysfs files like `power1_average`, `temp1_input` for live telemetry.

### Unified DeviceInfo Structure

Metrics for all hardware types are unified into a tagged union `DeviceInfo` in `info/device_info.zig`. It encapsulates buffers for:

- GPUs (NVML, AMD SMI, OneAPI)
- Neuron accelerators
- TPU devices

Each backend stores its metrics in a `DoubleBuffer` to support lock-free, atomic reads and minimize read-write contention.

Sources:  
- [bin/zml-smi/main.zig:172-202]()  
- [bin/zml-smi/platforms/oneapi/monitor.zig:8-175]()  
- [bin/zml-smi/info/device_info.zig:4-24]()

---

## Terminal User Interface (TUI)

The TUI offers an interactive, terminal-based UI for live monitoring, built on top of the `vaxis` terminal UI framework.

### TUI Architecture Overview

- The main TUI entrypoint is in `tui/top.zig`, which initializes UI state and manages page navigation.
- Two major page components are:
  - **Overview**: Shows summary device cards and aggregated info.
  - **Detail**: Shows per-device expanded metrics, charts, and processes.
- Reusable widgets include `DeviceCard` (summary), `ProcessTable` (process info), `Chart` (Braille sparklines), and `MetricCard` (key-value panels).
- The TUI reads from the collector-maintained `SystemState`, which records historical metrics in ring buffers to render usage trends.

```mermaid
graph TD
    MODEL["Model (tui/top.zig)"]

    OVERVIEW["Overview Page (pages/overview.zig)"]
    DETAIL["Detail Page (pages/detail.zig)"]

    DEV_CARD["DeviceCard widget (widgets/device_card.zig)"]
    PROC_TABLE["ProcessTable widget (widgets/process_table.zig)"]
    CHART["Chart widget (widgets/chart.zig / metric_card.zig)"]

    SYS_STATE["SystemState (data.zig)"]
    HISTORY["History Buffers (RingBuffer)"]

    MODEL --> OVERVIEW
    MODEL --> DETAIL
    OVERVIEW --> DEV_CARD
    DETAIL --> CHART
    DETAIL --> PROC_TABLE
    OVERVIEW --> PROC_TABLE
    MODEL --> SYS_STATE
    SYS_STATE --> HISTORY
```

### Important UI Elements

- **Process Table** merges process lists from all monitored devices, enriched with host OS process data (user, CPU%, memory, command line).
- **DeviceCard** widget shows current utilization, memory usage, temperature, and power with optional Braille charts for higher resolution.
- Logos and vendor images are rendered as terminal images or Unicode art fallback.
- Navigation uses keyboard and mouse events; detail views focus on individual devices.

Sources:  
- [bin/zml-smi/tui/top.zig:40-151]()  
- [bin/zml-smi/tui/widgets/process_table.zig:16-64]()  
- [bin/zml-smi/tui/widgets/device_card.zig:11-148]()  
- [bin/zml-smi/tui/widgets/logo.zig:11-28]()  

---

## Exposition Formats and Output Modes

`zml-smi` supports multiple output modes for automation and integration purposes:

- **Prometheus Exporter**  
  Starting with `--prometheus-listen HOST:PORT`, a Prometheus endpoint serves live metrics in text format, handled by the `prometheus.Server` module. It runs concurrently alongside the collector.  
- **JSON Output**  
  Outputs a full snapshot of device and process metrics as JSON for ingestion in other tools or APIs.
- **CSV Output**  
  Provides a flat tabular view of device metrics suitable for external spreadsheet analysis.
- **Interactive TUI**  
  The default or optional `--top` argument launches the terminal UI.

These modes are invoked via command line flags and orchestrated from the main entrypoint.

Sources: [bin/zml-smi/main.zig:130-170]()

---

## Build and Packaging

`zml-smi` is packaged and built with Bazel, leveraging platform transitions and sandboxing:

- Platform-specific libraries (e.g., AMD SMI, Neuron runtime libraries) are included in a sandbox shipped alongside the binary on Linux x86_64.
- Stripped and patched runtime libraries for AWS Neuron (libnrt, libncfw) are part of this sandbox.
- Release archives are created for Linux (amd64, arm64) and macOS (arm64) platforms, with high compression using zstd.
- An OCI image is also built for container deployment, based on a minimal distroless Debian base.

```mermaid
graph TD
    bazel_build["Bazel Build (bin/zml-smi/BUILD.bazel)"]
    sandbox_libs["Sandboxed Libraries"]
    release_archives["Release Archives (.tar.zst)"]
    oci_image["OCI Image (distroless_cc_debian12)"]

    bazel_build --> sandbox_libs
    bazel_build --> release_archives
    release_archives --> oci_image
```

Sources:  
- [bin/zml-smi/BUILD.bazel:14-111,143-166,194-220]()

---

# Child Pages

For deeper technical details, visit the following:

### 8.1 Device Backends and Metrics Collection

Covers per-platform metric collectors such as NVML, AMD SMI, Neuron NRT, TPU subsystems, OneAPI, and Linux process info. Explains the device info and polling pipeline end-to-end.

### 8.2 Output Modes and TUI

Details the terminal UI architecture (vaxis pages, widgets, graphical images), CSV/JSON outputs, API server and Prometheus exposition endpoints, plus release packaging and remote install scripts.

---

This parent page provides the high-level view and foundational understanding of the `zml-smi` tool to help new developers and integrators navigate its codebase and capabilities effectively.

# Summary Table of Key Components and Code Locations

| Component                     | Description                        | Code Location                      |
|-------------------------------|----------------------------------|----------------------------------|
| Collector                     | Polls devices, manages state     | `bin/zml-smi/collector.zig`      |
| DeviceInfo & DoubleBuffer     | Metrics data structures           | `bin/zml-smi/info/device_info.zig` |
| Device Backends               | Platform-specific metric sources | `bin/zml-smi/platforms/*`         |
| CLI Entrypoint                | Main program launching collection and output | `bin/zml-smi/main.zig`          |
| Terminal UI (TUI)             | Interactive terminal dashboard   | `bin/zml-smi/tui/`                |
| Prometheus Server             | Prometheus metrics endpoint      | `bin/zml-smi/prometheus/`         |
| JSON/CSV Output              | Structured data formats           | `bin/zml-smi/json.zig`, `bin/zml-smi/csv.zig` |
| Build & Packaging             | Bazel build and release config   | `bin/zml-smi/BUILD.bazel`         |

---

Sources:  
[bin/zml-smi/main.zig:12-133, 62-170, 172-202]()  
[bin/zml-smi/info/device_info.zig:1-24]()  
[bin/zml-smi/platforms/oneapi/monitor.zig:8-175]()  
[bin/zml-smi/tui/top.zig:40-151]()  
[bin/zml-smi/tui/widgets/process_table.zig:16-64]()  
[bin/zml-smi/tui/widgets/device_card.zig:11-148]()  
[bin/zml-smi/tui/widgets/logo.zig:11-28]()  
[bin/zml-smi/BUILD.bazel:14-111,143-166,194-220]()

---

# Page: Device Backends and Metrics Collection

# 8.1 Device Backends and Metrics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/zml-smi/csv/csv.zig](bin/zml-smi/csv/csv.zig)
- [bin/zml-smi/info/poll_metrics.zig](bin/zml-smi/info/poll_metrics.zig)
- [bin/zml-smi/platforms/amdsmi/BUILD.bazel](bin/zml-smi/platforms/amdsmi/BUILD.bazel)
- [bin/zml-smi/platforms/amdsmi/metrics.zig](bin/zml-smi/platforms/amdsmi/metrics.zig)
- [bin/zml-smi/platforms/amdsmi/process.zig](bin/zml-smi/platforms/amdsmi/process.zig)
- [bin/zml-smi/platforms/linux/process.zig](bin/zml-smi/platforms/linux/process.zig)
- [bin/zml-smi/platforms/neuron/metrics.zig](bin/zml-smi/platforms/neuron/metrics.zig)
- [bin/zml-smi/platforms/neuron/nrt.zig](bin/zml-smi/platforms/neuron/nrt.zig)
- [bin/zml-smi/platforms/nvml/metrics.zig](bin/zml-smi/platforms/nvml/metrics.zig)
- [bin/zml-smi/platforms/nvml/nvml.zig](bin/zml-smi/platforms/nvml/nvml.zig)
- [bin/zml-smi/platforms/nvml/process.zig](bin/zml-smi/platforms/nvml/process.zig)
- [bin/zml-smi/platforms/oneapi/BUILD.bazel](bin/zml-smi/platforms/oneapi/BUILD.bazel)
- [bin/zml-smi/platforms/oneapi/metrics.zig](bin/zml-smi/platforms/oneapi/metrics.zig)
- [bin/zml-smi/platforms/oneapi/monitor.zig](bin/zml-smi/platforms/oneapi/monitor.zig)
- [bin/zml-smi/platforms/oneapi/oneapi.zig](bin/zml-smi/platforms/oneapi/oneapi.zig)
- [bin/zml-smi/platforms/oneapi/process.zig](bin/zml-smi/platforms/oneapi/process.zig)
- [bin/zml-smi/platforms/tpu/metrics.zig](bin/zml-smi/platforms/tpu/metrics.zig)
- [bin/zml-smi/tui/assets/intel.png](bin/zml-smi/tui/assets/intel.png)
- [bin/zml-smi/tui/widgets/status_line.zig](bin/zml-smi/tui/widgets/status_line.zig)
- [platforms/rocm/zmlxrocm.zig](platforms/rocm/zmlxrocm.zig)
- [third_party/libvaxis/fixes.patch](third_party/libvaxis/fixes.patch)
- [third_party/uucode/build_config.zig](third_party/uucode/build_config.zig)
- [third_party/zigimg/bump-zig.patch](third_party/zigimg/bump-zig.patch)

</details>



This page documents the architecture and implementation details of the device backend metric collectors in ZML's system management interface (`zml-smi`). It covers the per-platform collectors including NVIDIA NVML, AMD SMI, AWS Neuron NRT, Google TPU, Intel OneAPI, and Linux process info, focusing on how device metrics and process-level utilization data are collected, buffered, and integrated. The page further explains the device information and polling metrics pipeline that orchestrates periodic metric gathering across platforms.

---

## Overview and Scope

The `zml-smi` tool serves as a hardware monitoring utility supporting multiple accelerator backends. Each platform backend implements tailored collectors that interact with the underlying APIs or system interfaces to fetch device statistics such as power consumption, temperature, utilization, clock rates, memory usage, PCIe bandwidth, and process-level GPU memory and utilization.

The design uses a double-buffered data structure for safe concurrent reads and writes of metric snapshots, and a centralized polling infrastructure (`Collector`) manages spawning per-device polling loops. This documentation breaks down:

- Platform-specific metric collectors and their core data flow
- The process info collectors per backend
- The device info data structures and metrics polling machinery 
- Interactions and data flow between these components

---

## 1. Platform Metric Collectors

### 1.1 NVIDIA NVML Backend

The NVIDIA backend is implemented primarily in the `bin/zml-smi/platforms/nvml` directory, with the key modules:

- `nvml.zig`: Direct dynamic loading and binding of NVIDIA's NVML library functions, safely wrapping NVIDIA's C API for querying device properties, power, clocks, memory, PCIe throughput, utilizations, fan speed, and more.

- `metrics.zig`: High-level NVML device wrapper struct `Device` encapsulates per-device NVML handles and exposes methods to query metrics. It manages an array of `Slot`s each holding a `DoubleBuffer` for GPU info and device handle.

  On start (`start(collector: *Collector)`), NVML is initialized, devices enumerated, and initial static info fetched and stored in a double-buffered `GpuInfo` struct. Polling is spawned for each device using `pollOnce`, which updates dynamic metrics on each tick. PCIe metrics are polled less frequently (`pcie_every = 4` ticks).

- `process.zig`: Collects process-level info by querying running compute and graphics processes, GPU memory usage per PID, and per-process utilization based on timestamps. The collected data is appended to a double buffer for processes.

**Data Flow:**

- NVML is dynamically loaded on collector start.
- For each GPU device, a `Device` is opened, initial static info fetched, and polling loops started.
- On each poll tick, dynamic metrics update the back buffer; then double buffers are swapped.
- Process info is separately collected and merged based on PID and device index with utilization data.

**Key Classes/Functions:**

- `Nvml.init()`: Load NVML shared library, resolve symbols.
- `Device.open(nvml, index)`: Open NVML device handle.
- Device queries: `powerUsage()`, `temperature()`, `gpuUtil()`, `memUsed()`, `pcieTx()`, etc.
- `pollOnce(ctx *Ctx)`: Poll all devices' metrics and process info.
- `process.pollOnce()`: Query running processes and utilization.

```mermaid
flowchart TD
  A[NVML Shared Library] -->|nvmlInit_v2| B[Nvml.zig (Wrapper)]
  B --> C[Device Handles]
  C --> D[Slots * DoubleBuffer(GpuInfo)]
  D -->|pollOnce| E[Poll dynamic metrics]
  E --> F[DoubleBuffer swap]
  C --> G[Process Info Query]
  G --> H[DoubleBuffer(ProcessInfo)]
  F & H --> I[Collector Integration Point]

  style B fill:#f9f,stroke:#333,stroke-width:1px
  style C fill:#bbf,stroke:#333,stroke-width:1px
  style D fill:#dfd,stroke:#333,stroke-width:1px
  style G fill:#ddd,stroke:#333,stroke-width:1px
```

Sources: `bin/zml-smi/platforms/nvml/nvml.zig` [1-168](), `bin/zml-smi/platforms/nvml/metrics.zig` [1-197](), `bin/zml-smi/platforms/nvml/process.zig` [1-54]()

---

### 1.2 AMD SMI Backend

AMD SMI support is implemented inside the `bin/zml-smi/platforms/amdsmi` directory, with source files (`amdsmi.zig`, `process.zig`, `metrics.zig`) listed in the Bazel build file [bin/zml-smi/platforms/amdsmi/BUILD.bazel]() but source contents weren't provided here. The architecture parallels NVML, interfacing AMD's SMI libraries to collect device and process metrics.

---

### 1.3 Intel OneAPI Backend

The OneAPI backend targets Intel GPUs and is implemented across:

- `oneapi.zig`: Wraps interaction with the Intel GPU via a `Monitor` abstraction in `monitor.zig`. It encapsulates device handles, fetching PCIe IDs, device names via `lspci`, and queries power, temperature, utilization, clocks, etc.

- `monitor.zig`: Responsible for discovering Intel devices under `/dev/dri`, extracting PCI bus/device/function info, querying sysfs for hardware monitors (hwmon), and collecting energy and engine utilization samples.

- `metrics.zig`: Coordinates metric polling by opening devices, fetching initial static info, and scheduling polling tasks. It defines a `Device` struct that delegates calls to the `OneApi` instance's monitor.

- `process.zig`: Collects per-process Intel GPU usage by interfacing with the monitor's process usage snapshots, and calculates utilization deltas.

**Data Flow:**

- On initialization, Intel GPUs under `/dev/dri` are discovered (render nodes enumerated).
- Device static info is seeded (name, driver version, power limit, PCIe stats).
- Polling loops collect dynamic metrics using hardware counters and energy counters exposed via sysfs.
- Per-process usage info is aggregated with deltas between samples.

**Key Classes/Functions:**

- `Monitor.init(allocator, io)`: Device discovery and seeding.
- `OneApi.init()`: Initialize OneAPI wrapper with Monitor and IO.
- `Device.open(oneapi, index, arena)`: Create device wrapper using handle.
- `pollOnce`: Generated with `poll_metrics.poll`, applies metric table values.
- `process.init`: Initialize process polling with prior usage cache.
- `Monitor.collectDeviceUsage()`, `Monitor.collectProcessUsage()`: Collect GPU and process usage info.

```mermaid
flowchart TD
  A[/dev/dri Render Nodes] --> B[monitor.zig: Discover Devices]
  B --> C[Monitor Struct]
  C --> D[Read sysfs hwmon/Energy Counters]
  D --> E[EnergySample, EngineSample structs]
  C --> F[Process Usage Snapshots]
  F --> G[ProcessSample hashmap]
  C --> H[OneApi.zig: Device Wrappers]
  H --> I[metrics.zig: Poll Once]
  G & I --> J[Collector integration]

  style C fill:#bbf,stroke:#333,stroke-width:1px
  style F fill:#dfd,stroke:#333,stroke-width:1px
  style H fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: `bin/zml-smi/platforms/oneapi/monitor.zig` [1-183](), `bin/zml-smi/platforms/oneapi/oneapi.zig` [1-177](), `bin/zml-smi/platforms/oneapi/metrics.zig` [1-135](), `bin/zml-smi/platforms/oneapi/process.zig` [1-46]()

---

### 1.4 Other Backends

- **AWS Neuron NRT (Neuron Runtime)** and **Google TPU** support their own metric collector modules, typically implemented in `bin/zml-smi/platforms/neuron/` and `bin/zml-smi/platforms/tpu/` directories, respectively. They expose analogous interfaces to create device wrappers and spawn polling. The source code (not shown here) follows the collector pattern established by NVML and OneAPI.

- **Linux Process Info**: A generic process info collector is provided under `bin/zml-smi/platforms/linux/process.zig`, probably for gathering OS-level process metrics unassociated with GPUs, complementing device-specific process info.

- **Double Buffering**: Common across platforms, `zml-smi/double_buffer.zig` provides a double buffering structure to hold snapshots of device info or process info, allowing safe metric updates during polling without race conditions.

---

## 2. Device Info and Poll Metrics Collection Pipeline

### 2.1 Collector Abstraction

At the heart of `zml-smi` is a `Collector` abstraction (referenced in multiple platform metric files), which:

- Manages an arena allocator (`gpa`) for memory management during polling.
- Holds a list of device info objects (`device_infos`) representing all backend devices discovered.
- Provides APIs `addDevice()` to register new devices with initial info.
- Implements `spawnPoll(pollFunc, state)` to create asynchronous polling tasks that invoke a platform-specific polling function (`pollOnce`).

### 2.2 Device Info Structures

`device_info.zig` defines various structs representing collected data such as `GpuInfo`. Per platform, double-buffered instances of these structs hold two snapshots (`front` / `back`). On each polling cycle, metrics are updated into the back buffer, then swapped to the front for consumers.

### 2.3 Metrics Table and Polling

`poll_metrics.zig` exposes utility functions to apply predefined metric tables (arrays of `{field, query}` pairs) to device info structs:

- The `apply()` function iterates over the metric table, performing queries on the `src` device and assigning results to corresponding fields on the destination device info struct.
- `poll()` generates a polling function tailored to a device info double buffer, device handle, and metric table. This function clears the allocator arena each iteration to prevent memory bloat.

Platform metric sources typically define a `metrics` table with field-query mappings, e.g.:

```zig
const metrics = .{
    .{ .field = "power_mw", .query = Device.powerUsage },
    .{ .field = "temperature", .query = Device.temperature },
    .{ .field = "util_percent", .query = Device.gpuUtil },
    // ...
};
```

`pollOnce` generated from `poll_metrics.poll` applies these queries each tick.

### 2.4 Data Flow Summary

```mermaid
flowchart TD
  subgraph Collector
    A[Device Info List] --> B[Spawn Polling Tasks]
    B --> C{Platform Pollers}
  end

  subgraph Polling Tick
    C --> D[DoubleBuffer Back Access]
    D --> E[Query Device Metrics via API]
    E --> F[Assign Metric Fields in Device Info]
    F --> G[DoubleBuffer Swap]
  end

  subgraph Process Info Polling
    C --> H[Collect Process Usage]
    H --> I[DoubleBuffer Process List Update]
    I --> G
  end

  G --> J[Metrics Available for Display/Export]
```

The `Collector` acts as the orchestrator initializing platform backends, launching polling loops that periodically update double-buffered snapshots containing real-time metrics for both devices and processes.

Sources: `bin/zml-smi/info/poll_metrics.zig` [1-21](), `bin/zml-smi/platforms/nvml/metrics.zig` [1-61](), `bin/zml-smi/platforms/oneapi/metrics.zig` [1-135]()

---

## 3. Key Classes and Functions Overview

| Code Entity | Description | Location |
| ----------- | ----------- | -------- |
| `Collector` | Central polling manager, spawning per-platform poll loops and managing device info buffers. | Referenced in multiple platform metrics and process.zig files |
| `poll_metrics.apply()` | Applies metric queries to device info structs | `bin/zml-smi/info/poll_metrics.zig` [3-7]() |
| `poll_metrics.poll()` | Generates polling functions for double-buffered device info | `bin/zml-smi/info/poll_metrics.zig` [9-20]() |
| `Nvml.init()` | Load and initialize NVML shared library | `bin/zml-smi/platforms/nvml/nvml.zig` [41-52]() |
| `Device.open()` (NVML/OneAPI) | Open device handle wrapper | `bin/zml-smi/platforms/nvml/metrics.zig` [81-196](), `bin/zml-smi/platforms/oneapi/metrics.zig` [41-117]() |
| `pollOnce()` | Platform-specific polling loop function; queries metrics and updates buffers | NVML: `bin/zml-smi/platforms/nvml/metrics.zig` [63-80](), OneAPI: `bin/zml-smi/platforms/oneapi/metrics.zig` [39]() |
| `process.pollOnce()` | Collect per-process GPU utilization and memory info | NVML: `bin/zml-smi/platforms/nvml/process.zig` [7-44](), OneAPI: `bin/zml-smi/platforms/oneapi/process.zig` [22-45]() |
| `Monitor` (OneAPI) | Intel GPU device discovery and low-level sysfs interfacing | `bin/zml-smi/platforms/oneapi/monitor.zig` [55-183]() |
| `OneApi.init()` | Initialize OneAPI platform wrapper | `bin/zml-smi/platforms/oneapi/oneapi.zig` [12-17]() |

---

## 4. Integration Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NVIDIA NVML Backend"
        NVML_API["NVIDIA NVML C API"]
        NVML_Init["Nvml.init()"]
        Dev_Open["Device.open()"]
        PollOnce["pollOnce() poll loop"]
        Proc_Info["process.pollOnce()"]
        DoubleBuf["DoubleBuffer(GpuInfo & ProcessInfo)"]
        Collector["Collector (spawnPoll)"]
    end

    subgraph "Intel OneAPI Backend"
        Discovery["monitor.zig Discovered Devices"]
        OneApi_Init["OneApi.init()"]
        OneAPI_Dev["Device.open() (OneApi)"]
        OneAPI_Poll["pollOnce()"]
        OneAPI_Proc["process.init() / pollOnce()"]
        Intel_DoubleBuf["DoubleBuffer(GpuInfo & ProcessInfo)"]
        OneApi_Collector["Collector (spawnPoll)"]
    end

    Collector --> NVML_Init --> Dev_Open --> PollOnce --> DoubleBuf --> Collector
    Collector --> Proc_Info --> DoubleBuf --> Collector
    OneApi_Collector --> OneApi_Init --> OneAPI_Dev --> OneAPI_Poll --> Intel_DoubleBuf --> OneApi_Collector
    OneApi_Collector --> OneAPI_Proc --> Intel_DoubleBuf --> OneApi_Collector
```

---

## 5. Summary

- ZML-smi supports multiple hardware backends, each with tailored metric collection code to extract device and per-process statistics.
- NVML backend uses NVIDIA's API via a dynamically loaded library, managing device handles and querying rich performance metrics.
- AMD SMI and AWS Neuron backends follow similar designs but access AMD or Neuron-specific APIs.
- OneAPI backend discovers Intel GPUs via render nodes and sysfs, gathering hardware counters and energy readings.
- Metrics are stored in double-buffered shared structs that allow periodic asynchronous updates.
- The central `Collector` orchestrates polling loops, device registration, and process info collection for all active devices.
- `poll_metrics.zig` provides utilities to generate consistent polling functions mapping query functions to device info fields.
- The data flow supports modular extension and easy addition of new platform collectors.

---

This page serves as a detailed technical reference for the per-platform device backend monitoring implementations in ZML's system management interface.

---

Sources:

- `bin/zml-smi/platforms/nvml/nvml.zig` [1-168]()
- `bin/zml-smi/platforms/nvml/metrics.zig` [1-197]()
- `bin/zml-smi/platforms/nvml/process.zig` [1-54]()
- `bin/zml-smi/info/poll_metrics.zig` [1-21]()
- `bin/zml-smi/platforms/oneapi/monitor.zig` [1-183]()
- `bin/zml-smi/platforms/oneapi/oneapi.zig` [1-177]()
- `bin/zml-smi/platforms/oneapi/metrics.zig` [1-135]()
- `bin/zml-smi/platforms/oneapi/process.zig` [1-46]()
- `bin/zml-smi/platforms/amdsmi/BUILD.bazel` [1-22]()

---

# Page: Output Modes and TUI

# Output Modes and TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/zml-smi/info/device_info.zig](bin/zml-smi/info/device_info.zig)
- [bin/zml-smi/info/process_info.zig](bin/zml-smi/info/process_info.zig)
- [bin/zml-smi/main.zig](bin/zml-smi/main.zig)
- [bin/zml-smi/platforms/neuron/process.zig](bin/zml-smi/platforms/neuron/process.zig)
- [bin/zml-smi/prometheus/exposition.zig](bin/zml-smi/prometheus/exposition.zig)
- [bin/zml-smi/scripts/release.sh](bin/zml-smi/scripts/release.sh)
- [bin/zml-smi/scripts/remote-install.sh](bin/zml-smi/scripts/remote-install.sh)
- [bin/zml-smi/tui/BUILD.bazel](bin/zml-smi/tui/BUILD.bazel)
- [bin/zml-smi/tui/data.zig](bin/zml-smi/tui/data.zig)
- [bin/zml-smi/tui/lib/image.zig](bin/zml-smi/tui/lib/image.zig)
- [bin/zml-smi/tui/pages/detail.zig](bin/zml-smi/tui/pages/detail.zig)
- [bin/zml-smi/tui/pages/detail/detail_common.zig](bin/zml-smi/tui/pages/detail/detail_common.zig)
- [bin/zml-smi/tui/pages/detail/gpu_detail.zig](bin/zml-smi/tui/pages/detail/gpu_detail.zig)
- [bin/zml-smi/tui/pages/detail/tpu_detail.zig](bin/zml-smi/tui/pages/detail/tpu_detail.zig)
- [bin/zml-smi/tui/pages/overview.zig](bin/zml-smi/tui/pages/overview.zig)
- [bin/zml-smi/tui/top.zig](bin/zml-smi/tui/top.zig)
- [bin/zml-smi/tui/widgets/device_card.zig](bin/zml-smi/tui/widgets/device_card.zig)
- [bin/zml-smi/tui/widgets/logo.zig](bin/zml-smi/tui/widgets/logo.zig)
- [bin/zml-smi/tui/widgets/process_table.zig](bin/zml-smi/tui/widgets/process_table.zig)

</details>



This section documents the terminal user interface (TUI) built with the `libvaxis` framework, describing its pages, widgets, and terminal image handling, alongside the various output modes supported by the `zml-smi` utility. Additionally, the release and remote-install scripts for `zml-smi` are detailed to describe the deployment workflow. Together, these components facilitate device monitoring across supported hardware platforms with rich interactive and programmatic output options.

---

## 1. Terminal User Interface (TUI)

The `zml-smi` TUI is an interactive terminal application composed of multiple UI components leveraging the `libvaxis` terminal framework and its widgets. It provides a rich, real-time display of accelerator/host metrics, process tables, charts, and device details.

### 1.1 Architecture Overview and Data Flow

The TUI is implemented as a standalone library `bin/zml-smi/tui` composed of:

- Core TUI logic in `top.zig`
- Pages representing views/screens under `pages/` (e.g., overview, detailed GPU/process pages)
- Widgets under `widgets/` (e.g., charts, process tables, device cards, logos)
- Lib utilities such as image handling (`lib/image.zig`), layout/composition helpers (`lib/compose.zig`), UI helpers (`lib/ui.zig`), and utility functions (`lib/utils.zig`)
- Embedded assets (logos for AMD, Intel, Nvidia, TPU, Neuron) in the build via extra sources

The `SystemState` struct (defined in `data.zig`) encapsulates collected state about devices (GPUs, TPUs, Neurons), hosts, historical metric buffers, and process lists needed for rendering [bin/zml-smi/tui/data.zig:1-155]().

The TUI execution starts in the `run` function of `top.zig` (not shown explicitly here but referenced in the main CLI). It receives a reference to the global `SystemState`, and renders views based on user input and screen size.

The main overview page (`overview.zig`) shows:

- A banner containing the program logo and info lines
- A grid of `DeviceCard` widgets representing each detected device
- Optional process tables with filtering by device

Detailed pages (`pages/detail`) provide per-device in-depth metrics (e.g., GPU utilization, memory, temperature, power, clocks, PCIe stats) with historical charts and process lists.

The TUI leverages terminal graphics via libvaxis's `vxfw` widgets and `Surface` rendering. All terminal drawing is computed in memory surfaces, and then flushed to the terminal. Widgets compose hierarchically to form complex layouts (e.g., columns, rows, scroll views).

### 1.2 Key Components

#### `SystemState` (data.zig)
Encapsulates device info arrays, host info, historical utilization buffers, process double buffers, and allocators used for rendering and data management [bin/zml-smi/tui/data.zig:84-155]().

#### Pages

- `overview.zig`: The main landing page. Draws a responsive banner with logo and info lines, a device grid, and optionally process tables. It adapts layout to terminal width for narrow or wide formats and uses braille charts optionally for denser visualization [bin/zml-smi/tui/pages/overview.zig:1-119]().

- `gpu_detail.zig`: Detailed metrics for GPU-type devices. Renders utilization, memory, temperature, power charts, clocks, PCIe stats, and a process table with enriched host process info. Utilizes history buffers for charts [bin/zml-smi/tui/pages/detail/gpu_detail.zig:1-138]().

- Other detail pages for Neuron, TPU, etc are similarly structured but customized to device-specific metrics.

#### Widgets
- `DeviceCard`: Summarizes device status in grid cells with key usage stats.
- `ProcessTable`: Scrollable table showing processes using devices, with columns for PID, USER, DEV, UTIL, DEV MEM, CPU%, HOST MEM, CMD. It merges and sorts data from multiple process lists and enriches with host info [bin/zml-smi/tui/widgets/process_table.zig:1-183]().

- `Chart` and `BrailleChart`: Render historical metric charts using Unicode block characters.

- `Logo`: Renders ASCII art or embedded images of the ZML logo with color styling support [bin/zml-smi/tui/widgets/logo.zig:1-63]().

- `Image`: Widget for rendering terminal images maintaining aspect ratio, adapting to cell size and constraints [bin/zml-smi/tui/lib/image.zig:1-84]().

The widgets use rich text segments with styles, coloring, and padding to compose the terminal UI visually.

### 1.3 Rendering Process

The TUI rendering uses libvaxis's `vxfw` framework:

- The root widget is a page or layout composition.
- Widgets implement a `draw` function producing a `Surface`.
- `Surface` holds a 2D buffer of terminal cells with styling and optional images.
- `Surface` hierarchy allows nested widgets.
- Drawing context contains allocators, terminal constraints (width, height), and terminal cell pixel sizes.
- The framework manages composing the overall UI from widget surfaces, handling scrolling, resizing, and input events.

This design enables a rich terminal graphics UI with support for Unicode, color, emojis, and braille charts.

---

## 2. Output Modes

`zml-smi` supports different output modes for various use cases such as scripting, automated monitoring, or integration with external systems.

### 2.1 CSV Mode

- Enabled via `--csv` CLI flag.
- Emits periodic device metrics as CSV lines on stdout.
- Focuses on core metrics for easy ingestion into scripts or log processing.

### 2.2 JSON Mode

- Enabled via `--json` CLI flag.
- Outputs complete device metric snapshots in JSON format including process info enriched with usernames and CPU/memory stats.
- Supports offline analysis and integration with JSON-aware tools.

### 2.3 API Server Mode

- Enabled via `--api` CLI flag and optional `--api-port`.
- Exposes an HTTP server serving device and process metrics in JSON.
- Supports remote clients querying device state dynamically.
- Can add remote hosts via `--remotes` flag.

### 2.4 Prometheus Exposition Endpoint

- Enabled via `--prometheus-listen HOST:PORT`.
- Provides a Prometheus-compatible metrics endpoint exposing all device metrics.
- Suitable for scraper-based monitoring.

### 2.5 TUI Mode

- Enabled via `--top` flag.
- Provides the full interactive terminal UI.
- Includes real-time updates, navigation, responsive layouts, detailed pages, and charts.

### 2.6 Static Print Mode

- Default if no other output mode flags are given.
- Prints a one-shot snapshot of devices and processes in a formatted terminal output but without interactivity.

### 2.7 Runtime Data Flow and CLI Dispatch

The `main.zig` orchestrates mode selection based on CLI flags:

- Detects platform capabilities and device backends.
- Starts appropriate platform collectors.
- Initializes the global `SystemState`.
- Depending on CLI flags, runs the relevant mode:

```mermaid
flowchart TB
    A[main.zig: CLI flag parsing] --> B{Mode}
    B --> |--top--> TUI[top.zig::run()]
    B --> |--csv--> CSV[csv.zig::write()]
    B --> |--json--> JSON[json.zig::write()]
    B --> |--api--> API[api.Server.run()]
    B --> |--prometheus-listen--> PROM[prometheus.Server.run()]
    B --> |default| PRINT[print.zig::run()]
```

This dispatch ensures the collector data is provided to output modules for periodic updates or snapshots [bin/zml-smi/main.zig:1-197]().

---

## 3. Release and Remote-Install Scripts

The repository includes shell scripts to streamline releasing and remote installation of `zml-smi`.

### 3.1 Release Script (`scripts/release.sh`)

Automates:

- Tagging git with the release version (e.g., `zml-smi-v1.0.0`)
- Building release archives for supported platforms via Bazel
- Uploading binaries and scripts to a remote storage bucket with `rclone`
- Verifying upload integrity through SHA256 checksum comparisons
- Setting a default install version by copying install script under a stable path

The script uses environment variables:

- `BASE_URL` pointing to the public base URL where release assets are served
- `RCLONE_REMOTE` specifying the remote name for uploads (default `r2`)

It also features user prompt control, dry runs, and verbose console UI with ANSI colors for clarity [bin/zml-smi/scripts/release.sh:1-220]().

### 3.2 Remote Install Script (`scripts/remote-install.sh`)

Designed for end users to:

- Detect platform OS and architecture
- Download the appropriate archived release binary from a configurable base URL
- Extract into an installation directory (default `/opt/zml-smi`, falling back to user home locations)
- Symlink the binary into a binary directory (default `/usr/local/bin`, fallback `~/.local/bin`)
- Print usage hints and handle missing dependency checks (`curl`/`wget`, `zstd`, `tar`)

The script is colorized when a TTY is detected and safely handles failure scenarios [bin/zml-smi/scripts/remote-install.sh:1-172]().

---

## 4. Code Entity Associations and Mermaid Diagrams

### 4.1 TUI Code Structure Mapping

```mermaid
graph LR
    Top["top.zig (run function)"] --> Overview["pages/overview.zig"]
    Top --> Detail["pages/detail/*.zig"]
    Top --> Widgets["widgets/*.zig"]
    Widgets --> Chart["widgets/chart.zig"]
    Widgets --> ProcessTable["widgets/process_table.zig"]
    Widgets --> DeviceCard["widgets/device_card.zig"]
    Widgets --> Logo["widgets/logo.zig"]
    Widgets --> Image["lib/image.zig"]
    Data["data.zig (SystemState)"] --> Top
    Data --> Widgets
    Data --> Pages["pages/*"]
    Image --> vxfw["libvaxis vxfw API"]
```
**Diagram Description:**  
This diagram maps the central `top.zig` entrypoint to its pages, widgets, and data sources, showing dependencies on libvaxis framework (vxfw) for rendering images and UI components.

Sources:  
- `bin/zml-smi/tui/top.zig` (implied via main)  
- `bin/zml-smi/tui/pages/overview.zig:1-120`  
- `bin/zml-smi/tui/pages/detail/gpu_detail.zig:1-138`  
- `bin/zml-smi/tui/widgets/process_table.zig:1-184`  
- `bin/zml-smi/tui/widgets/logo.zig:1-64`  
- `bin/zml-smi/tui/lib/image.zig:1-85`  
- `bin/zml-smi/tui/data.zig:1-156`  

---

### 4.2 CLI Main Mode Dispatch and Output Modes

```mermaid
flowchart TB
    MAIN["main.zig::main()"] --> ARG["CLI Args Parsing (CliArgs)"]
    ARG -->|--top| RUN_TUI["smi_tui.top.run()"]
    ARG -->|--csv| RUN_CSV["csv.write()"]
    ARG -->|--json| RUN_JSON["json.write()"]
    ARG -->|--api| RUN_API["api.Server.run()"]
    ARG -->|--prometheus-listen| RUN_PROM["prometheus.Server.run()"]
    ARG -->|default| RUN_PRINT["static_print.run()"]

    COLLECTOR["Collector"] --> MAIN
    STATE["SystemState (data.zig)"] --> MAIN
    RUN_TUI --> STATE
    RUN_CSV --> STATE
    RUN_JSON --> STATE
    RUN_API --> STATE
    RUN_PROM --> STATE
    RUN_PRINT --> STATE
```

**Diagram Description:**  
This diagram shows the CLI argument parsing routing in `main.zig`, connecting command-line flags to output modes. The shared `Collector` and `SystemState` instances feed data to all output components.

Sources:  
- `bin/zml-smi/main.zig:1-197`  

---

## Summary Table of Output Modes

| Mode             | CLI Flag(s)               | Output Format                                                    | Use Case                                |
|------------------|---------------------------|-----------------------------------------------------------------|----------------------------------------|
| TUI (Interactive)| `--top`                   | Rich interactive terminal UI with charts, tables, navigation     | Real-time monitoring in terminal       |
| CSV              | `--csv`                   | Comma-separated values                                           | Scriptable metric logging               |
| JSON             | `--json`                  | JSON snapshot with full device and process data                  | Integration with JSON tools, analytics |
| API Server       | `--api` + `--api-port`    | HTTP server exposing JSON API                                    | Remote monitoring via HTTP              |
| Prometheus       | `--prometheus-listen`     | HTTP endpoint with Prometheus exposition format                  | Integration with Prometheus scrapers   |
| Static Print     | (default) no flags        | Human-readable snapshot in terminal                              | Quick ad hoc status check               |

---

## References and Sources

- Terminal UI components:  
  - `bin/zml-smi/tui/pages/overview.zig`  
  - `bin/zml-smi/tui/pages/detail/gpu_detail.zig`  
  - `bin/zml-smi/tui/widgets/process_table.zig`  
  - `bin/zml-smi/tui/widgets/logo.zig`  
  - `bin/zml-smi/tui/lib/image.zig`  
  - `bin/zml-smi/tui/data.zig`

- CLI and main dispatch:  
  - `bin/zml-smi/main.zig`

- Release and install script details:  
  - `bin/zml-smi/scripts/release.sh`  
  - `bin/zml-smi/scripts/remote-install.sh`

- Device info structs and process info:  
  - `bin/zml-smi/info/device_info.zig`  
  - `bin/zml-smi/platforms/neuron/process.zig`

---

# End of Section 8.2 Output Modes and TUI

---

# Page: Standard Library Extensions (stdx)

# Standard Library Extensions (stdx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stdx/BUILD.bazel](stdx/BUILD.bazel)
- [stdx/fmt.zig](stdx/fmt.zig)
- [stdx/stdx.zig](stdx/stdx.zig)
- [stdx/unicode.zig](stdx/unicode.zig)

</details>



The `stdx` package serves as ZML's extended standard library, offering utilities that complement and extend Zig’s standard library with specialized functionality tuned for high-performance AI inference workloads. It comprises modules for CLI flags parsing, I/O abstractions, metaprogramming utilities, advanced formatting, JSON handling, mathematical and Unicode helpers, process utilities, and async primitives.

These extensions collectively provide robust, efficient, and convenient building blocks used throughout ZML, bridging the gap between low-level system capabilities and high-level application logic.

## Overview and Module Summary

| Module           | Purpose                                              | Key Components / Types                        |
|------------------|------------------------------------------------------|----------------------------------------------|
| `flags`          | CLI argument and subcommand parsing                  | `parse`, `fatal`, `parseProcessArgs`          |
| `process`        | Self-path resolution, environment and process utils  | `selfSharedObjectPath`, `selfSharedObjectDirPath` |
| `Io`             | Asynchronous I/O abstractions and primitives         | `Io`, `Dir`, `LimitedGroup`, `Mutex`          |
| `fmt`            | Specialized data formatting utilities                 | `slice`, `any`, `formatFloatSlice`, `formatSliceCustom` |
| `json`           | JSON-to-Zig mapping helpers, tagged unions           | `Union`, `TaggedUnion`, `NeverNull`           |
| `math`           | Math utilities (details in child page)                | —                                            |
| `meta`           | Advanced comptime reflection and type introspection  | `isStruct`, `TupleRange`, `FnReturn`          |
| `crypto`         | Cryptographic utilities                               | —                                            |
| `debug`          | Debug helpers                                         | —                                            |
| `queue`          | Queue abstractions                                    | —                                            |
| `BoundedArray`   | Stack-allocated bounded arrays                        | `BoundedArray`, `BoundedArrayAligned`         |
| `SegmentedList`  | Efficient segmented list container                    | `SegmentedList`                                |
| `time`           | Time utilities                                       | —                                            |
| `unicode`        | Unicode encoding conversions and helpers              | `utf8ToUtf32Le`, `calcUtf32LeLen`             |

These modules form the foundation of ZML’s utility layer, enabling consistent patterns and performance optimizations.

Sources: [stdx/stdx.zig:1-18](), [stdx/BUILD.bazel:6-21](), [stdx/fmt.zig:1-97](), [stdx/unicode.zig:1-24]()

---

## System Architecture Overview

The `stdx` library acts as a fundamental toolkit bridging the ZML high-level abstractions and the operating system/hardware layer.

```mermaid
graph TD
    subgraph "ZML_Application_Space"
        zmlTensor["zml.Tensor"] --> fmtSlice["stdx.fmt.slice"]
        safetensorsReader["zml.safetensors.TensorReader"] --> IoFile["stdx.Io.File"]
        mainEntry["Main_Entry"] --> flagsParse["stdx.flags.parse"]
    end

    subgraph "stdx_Utility_Space"
        flagsParse --> debugAssert["stdx.debug.assert"]
        IoLimitedGroup["stdx.Io.LimitedGroup"] --> IoMutex["stdx.Io.Mutex"]
        jsonUnion["stdx.json.Union"] --> meta["stdx.meta"]
        safetensorsFetch["stdx.safetensors.fetchRegistry"] --> IoDir["stdx.Io.Dir"]
    end

    subgraph "OS_Hardware_Space"
        processPath["stdx.process.selfSharedObjectPath"] --> dladdr["dladdr (libc)"]
        IoDirReadFile["stdx.Io.Dir.readFileAlloc"] --> stdDirStat["std.Io.Dir.statFile"]
        pinCore["stdx.stdx.pinToCore"] --> schedSetAffinity["std.os.linux.sched_setaffinity"]
    end
```

Sources: [stdx/stdx.zig:4-18](), [stdx/stdx.zig:41-49](), [stdx/Io.zig:16-23](), [zml/safetensors.zig:66-76](), [stdx/process.zig:12-24]()

---

## CLI Flags and Process Utilities

ZML’s CLI interfaces are built on top of `stdx.flags`, which implements a declarative and type-safe parser patterned after the TigerBeetle style, favoring explicit long-form flags for reliability in production.

- `stdx.flags` enables defining CLI argument structures as Zig `struct`s and `union`s with embedded validation and default handling.
- `stdx.process` includes utilities to resolve the runtime path of the executable or shared object (shared library) using native OS calls like `dladdr`. This capability is crucial for locating resources and sandbox management.
- `stdx.Io` provides asynchronous I/O abstractions with concurrency limiting primitives (`LimitedGroup`) and synchronization (`Mutex`), heavily utilized in file loading operations such as asynchronously reading Safetensors model weights.

These features simplify writing robust CLI tools and runtime self-inspection code.

For detailed information, see [CLI Flags and Process Utilities](#9.1).

Sources: [stdx/flags.zig:1-25](), [stdx/process.zig:3-24](), [stdx/Io.zig:25-30]()

---

## Metaprogramming and Data Structures

`stdx` supplies rich comptime metaprogramming utilities designed for ZML’s dynamic tensor and MLIR code generation frameworks:

- **`stdx.meta`** extends Zig’s `std.meta` with powerful reflection predicates and function introspection helpers supporting safe and ergonomic compile-time code evaluation.
- **Array Containers**:
  - `BoundedArray` is a stack-allocated array with a maximum size known at compile-time, providing fast fixed-capacity lists with no heap overhead.
  - `SegmentedList` allows managing large collections in segmented memory blocks, enhancing allocation flexibility without requiring large contiguous blocks.
- **`stdx.fmt`** specializes the formatting of slices and structured data. Its slicing formatters intelligently truncate large collections with ellipses while supporting data types like floats, complexes, integers, and booleans. See its `FmtSlice` abstraction and custom formatters.
- **`stdx.json`** provides advanced JSON parsing helpers, including support for tagged unions (discriminated unions), unions with optional nulls, and defaulting (via `NeverNull`). This allows mapping flexible JSON into strongly typed Zig structures elegantly.

These components facilitate the extensive type-safe code generation and data serialization required by ZML.

For details, see [Metaprogramming and Data Structures](#9.2).

Sources: [stdx/meta.zig:6-20](), [stdx/stdx.zig:4-16](), [stdx/fmt.zig:4-79](), [stdx/json.zig:166-170]()

---

## Core Utilities and Threading Primitives

`stdx` includes fundamental system programming utilities supporting concurrency and resource safety:

- **Once Primitive**: Implements a thread-safe `Once` struct ensuring a given initialization function executes exactly once, even across multiple threads. The design uses atomic boolean flags with a mutex to serialize initialization calls safely, avoiding repeated calls or race conditions.

```mermaid
sequenceDiagram
    participant Thread1
    participant OnceInstance
    participant Thread2

    Thread1->>OnceInstance: call(io, args)
    OnceInstance->>OnceInstance: atomicLoad(done) == false
    OnceInstance->>OnceInstance: mutex.lock(io)
    Thread2->>OnceInstance: call(io, args)
    Note right of Thread2: Blocks on mutex lock
    OnceInstance->>OnceInstance: call init function f(args)
    OnceInstance->>OnceInstance: atomicStore(done, true)
    OnceInstance->>OnceInstance: mutex.unlock(io)
    Thread2->>OnceInstance: acquires mutex, sees done=true, returns immediately
```

- **CPU Affinity Pinning**: The `pinToCore` function wraps Linux’s `sched_setaffinity` syscall to bind a thread to a specific CPU core, enhancing deterministic performance and cache locality.

- **Stack Slice Utility**: `stackSlice` safely allocates a temporary slice of maximum fixed size on the stack with asserts preventing overflow.

- **Arena Allocator Initialization**: `arenaWithCapacity` creates an arena allocator pre-allocated to a specified capacity, improving allocation predictability by forcing immediate backing allocation.

These primitives are critical for resource control and safe concurrency in ZML.

Sources: [stdx/stdx.zig:24-39](), [stdx/stdx.zig:41-49](), [stdx/stdx.zig:57-87]()

---

## Unicode Handling

The `stdx.unicode` module provides utilities for Unicode codepoint conversions essential for text processing in AI pipelines:

- Functions such as `calcUtf32LeLen` calculate the required length in UTF-32LE codepoints for a UTF-8 input slice.
- UTF-8 to UTF-32LE conversion (`utf8ToUtf32Le` and zero-terminated variant) with bounds checking and error returns.

These helpers facilitate integration with systems requiring UTF-32LE encoding, such as certain GPU or kernel inputs.

Sources: [stdx/unicode.zig:1-24]()

---

## Navigating the stdx Hierarchy

The `stdx` package is large and subdivided into several detailed modules documented in child pages:

| Child Page                                        | Content Summary                                   |
|--------------------------------------------------|-------------------------------------------------|
| [CLI Flags and Process Utilities](#9.1)      | CLI parsing via `stdx.flags`, process path resolution, async I/O, and time utilities. |
| [Metaprogramming and Data Structures](#9.2) | Comptimes utilities, bounded arrays, segmented lists, formatting, JSON mapping, math and Unicode helpers. |
| [Protobuf (upb) and FFI Glue](#9.3)          | Protobuf bindings via upb, FFI compatibility utilities (e.g., `zig_allocator`), and C interop shims. |

Each child page dives into comprehensive details including API usage, code examples, and design rationale.

---

This high-level overview positions `stdx` as a foundational layer of ZML, underpinning CLI interfaces, runtime environment management, data serialization, concurrency, and utility algorithms. The modular design promotes reuse and consistent behavior across complex AI inference workflows.

For detailed, module-specific descriptions and API details, consult the corresponding child pages:

- For CLI and process utilities, see [CLI Flags and Process Utilities](#9.1).
- For metaprogramming and data structures, see [Metaprogramming and Data Structures](#9.2).
- For Protobuf integration and FFI helpers, see [Protobuf (upb) and FFI Glue](#9.3).

---

# References

- `stdx/stdx.zig:1-87` — Core stdx module imports and foundational functions such as `Once` and `pinToCore`.
- `stdx/BUILD.bazel:3-25` — Build configuration listing stdx source files.
- `stdx/fmt.zig:1-171` — Specialized formatting functions for slices and numeric types.
- `stdx/unicode.zig:1-25` — Unicode codepoint utilities.
- `stdx/flags.zig:1-25` — CLI flags parsing.
- `stdx/process.zig:3-24` — Executable path resolution.
- Other referenced files for specific utility details as indicated inline.

Sources: [stdx/stdx.zig:1-87](), [stdx/BUILD.bazel:3-25](), [stdx/fmt.zig:1-171](), [stdx/unicode.zig:1-24](), [stdx/flags.zig:1-25](), [stdx/process.zig:3-24]()

---

# Page: CLI Flags and Process Utilities

# CLI Flags and Process Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/runs-on.yml](.github/runs-on.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [bin/zml-smi/BUILD.bazel](bin/zml-smi/BUILD.bazel)
- [examples/benchmark/BUILD.bazel](examples/benchmark/BUILD.bazel)
- [examples/mnist/BUILD.bazel](examples/mnist/BUILD.bazel)
- [stdx/Io.zig](stdx/Io.zig)
- [stdx/flags.zig](stdx/flags.zig)
- [stdx/process.zig](stdx/process.zig)
- [stdx/time.zig](stdx/time.zig)

</details>



This section covers the `stdx` (Standard Extension) utilities provided by ZML for interacting with the operating system and command-line environment. These utilities focus on robust CLI argument parsing, I/O abstraction optimized for concurrency, process introspection, and time measurement.

---

## CLI Flags Parsing (`stdx.flags`)

ZML adopts the **TigerBeetle** guidelines for command-line interfaces emphasizing explicitness, robustness, and clarity in option parsing [stdx/flags.zig:1-42](). The `stdx.flags` module offers a concise domain-specific language (DSL) for declaring CLI argument schemas as Zig `struct` or `union(enum)` types and parsing runtime arguments into those strongly-typed values.

### Design Principles

- **Robustness:** The parser rigorously validates options, preventing repeated flags and ambiguous input [stdx/flags.zig:9-12]().
- **Explicitness:** Defaults are discouraged for production; all flags should be specified unless validated otherwise [stdx/flags.zig:10-11]().
- **Long Options and Syntax:** Only long options (`--addresses`) are recognized, except for a special `-h`/`--help` flag allowing a help message. Flags requiring arguments must use `--key=value` syntax, disallowing `--key value` form [stdx/flags.zig:13-16]().
- **Subcommands and Positionals:** Supports nested subcommands modeled by `union(enum)` and positional arguments encapsulated in a `positional` struct field [stdx/flags.zig:17-77]().

### Core Classes and Functions

| Entity              | Description                                                                                     |
|---------------------|-------------------------------------------------------------------------------------------------|
| `parse`             | Entry point parsing CLI arguments (skips executable name), dispatches to command or flag parsing depending on the type of `CliArgs` [stdx/flags.zig:78-87]().                           |
| `parseProcessArgs`  | Convenience wrapper for parsing the current process's arguments using minimal process init [stdx/flags.zig:91-93]().                             |
| `parse_commands`    | Parses a `union(enum)` subcommand: verifies the first arg as a known subcommand or `--help`, then delegates to flag parsing for subcommand fields [stdx/flags.zig:95-119]().                  |
| `parse_flags`       | Parses a `struct` of flags using a strict `--key=value` iteration, handling booleans, enums, optional fields, positional fields, and validating no duplicates [stdx/flags.zig:121-165]().  |
| `fatal`             | Prints a formatted error message to stderr and immediately exits with code 1 [stdx/flags.zig:50-53]().                                          |

### Parsing Workflow

1. **Initialization:** Consume CLI arguments via `std.process.Args.Iterator`, skipping the executable name.
2. **Type Inspection:** Determine if the target type is a union (subcommands) or struct (flags).
3. **Subcommand Handling:** Look at the first argument to match a subcommand; if help is requested, print help message and exit.
4. **Flag Parsing:** For the selected subcommand or standalone flags, parse each argument expecting the `--key=value` form, validate, and populate the typed struct.
5. **Positional Arguments:** Gather extra positional arguments from the `positional` nested struct field, ensuring optional positional arguments come after required ones.
6. **Error Reporting:** On any parsing or validation error, abort with the `fatal` function printing the error.

### Diagram: CLI Argument to Zig Type Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["CLI Args (e.g. './zml-smi --verbose --path=foo')"]
    end

    subgraph "Code Entity Space (stdx.flags)"
        B["std.process.Args.Iterator"]
        C["parse()"]
        D["parse_commands()"]
        E["parse_flags()"]
        F["CliArgs as union(enum)/struct"]
    end

    A -->|"args.iterate()"| B
    B -->|identify CLI type| C
    C -->|if union(enum), parse subcommand| D
    C -->|if struct, parse flags| E
    D -->|invokes parse_flags for subcommand fields| E
    E -->|populate & validate struct| F
```

---

## Process and Environment Utilities (`stdx.process`)

ZML relies on robust process introspection to resolve paths for dynamically loaded shared objects and manage environment details required for plugin loading, configuration, or locating resources relative to the running binary.

### Self-Path Resolution

- `selfSharedObjectPath()`: Returns the absolute path of the currently executing shared object or binary as a string slice. It uses the POSIX `dladdr` call passing the return address of the caller to retrieve the `Dl_info` struct, from which the binary path (`dli_fname`) is extracted [stdx/process.zig:12-20]().
- `selfSharedObjectDirPath()`: Returns the directory path containing the shared object, by computing the dirname of the path returned by `selfSharedObjectPath()` [stdx/process.zig:22-24]().

This resolution is crucial for locating resources relative to the executable or shared library (e.g., configuration, sandbox files).

### Diagram: Binary Location Discovery Flow

```mermaid
graph LR
    subgraph "Runtime OS/Loader"
        RAddr["@returnAddress()"]
        DL["dladdr (Native dynamic linker call)"]
        Info["Dl_info (dli_fname, etc.)"]
    end

    subgraph "stdx.process module"
        Impl["selfSharedObjectPathImpl(addr)"]
        SPath["selfSharedObjectPath()"]
        SDir["selfSharedObjectDirPath()"]
    end

    RAddr -->|Pass address| Impl
    Impl -->|call| DL
    DL -->|fills| Info
    Info -->|dli_fname holds path| Impl
    Impl -->|returns path| SPath
    SPath -->|dirname| SDir
```

---

## I/O Abstraction and Concurrency (`stdx.Io`)

`stdx.Io` provides a set of helpers over Zig’s standard asynchronous I/O facilities, emphasizing concurrency control, safe resource management, and convenience functions for file system operations.

### Concurrent Group Management

Two main concurrency primitives are exposed to manage limits for in-flight async I/O operations, which is critical for scalability in multi-file or tensor loads:

- **`LimitedGroup`**: Wraps a `std.Io.Group` plus atomic state and condition variables to restrict concurrent tasks to a specified limit. Tasks block when the limit is reached, avoiding resource exhaustion [stdx/Io.zig:25-81]().
- **`AllocatingLimitedConcurrentGroup`**: Similar to `LimitedGroup`, but allocates an internal FIFO queue buffer dynamically and leverages `std.Io.Queue(bool)` to track task slots in a fixed-capacity FIFO manner. Requires allocator on initialization [stdx/Io.zig:83-137]().

These groups provide `.async()`, `.concurrent()`, `.await()` and `.cancel()` methods to manage task scheduling with backpressure.

### Directory and File I/O Helpers

- `Dir.path.bufJoin` & `bufJoinZ`: Helper functions that use a fixed buffer allocator to join multiple path components into a single buffer or zero-terminated string without heap allocation [stdx/Io.zig:4-13]().
- `Dir.readFileAlloc`: Given a directory handle and file path, reads the entire file content into an allocator-allocated buffer, respecting an I/O size limit after statting the file [stdx/Io.zig:16-22]().

### Time and Duration Utilities

Augments `std.Io.Duration` by adapting standard time operations:

- `Duration.div(rhs)`: Divides nanoseconds by an integer [stdx/time.zig:3-23]() (complementary but conceptually related).
- `hz()` and `hzFloat()`: Converts a duration to frequency in hertz (integer and floating-point) useful for performance measurements [stdx/time.zig:10-16]().
- `Timer`: Convenience wrapper around `std.time.Timer` enabling lap and read of elapsed time as `Duration` [stdx/time.zig:25-43]().

---

## Summary Diagram: stdx Module Overview

```mermaid
graph TD
    subgraph "Natural Language Spaces"
        CLI["Command Line Inputs"]
        OSProc["Operating System / Runtime Environment"]
        Files["Filesystem and Time"]
    end

    subgraph "stdx Modules"
        F["stdx.flags"]
        P["stdx.process"]
        I["stdx.Io"]
        T["stdx.time"]
    end

    CLI --> F["parse CLI args into typed structs/unions (subcommands, flags)"]
    OSProc --> P["lookup shared object path, compute directories"]
    Files --> I["async IO, limited concurrency, path utilities"]
    Files --> T["timing, durations, hz frequency"]
```

---

# References

- `stdx/flags.zig` lines 1-165: TigerBeetle-style CLI parsing library implementation.
- `stdx/process.zig` lines 1-25: Shared object path resolution using `dladdr`.
- `stdx/Io.zig` lines 1-151: Async IO concurrency groups, directory helpers.
- `stdx/time.zig` lines 1-43: Duration and Timer utilities.

Sources:  
[stdx/flags.zig:1-165](),  
[stdx/process.zig:1-24](),  
[stdx/Io.zig:1-151](),  
[stdx/time.zig:1-43](),  
[examples/mnist/BUILD.bazel:8-24]()

---

# Page: Metaprogramming and Data Structures

# Metaprogramming and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [devenv.lock](devenv.lock)
- [devenv.nix](devenv.nix)
- [devenv.yaml](devenv.yaml)
- [mlir/dialects/stablehlo/stablehlo.zig](mlir/dialects/stablehlo/stablehlo.zig)
- [mlir/mlir.zig](mlir/mlir.zig)
- [stdx/BUILD.bazel](stdx/BUILD.bazel)
- [stdx/bounded_array.zig](stdx/bounded_array.zig)
- [stdx/fmt.zig](stdx/fmt.zig)
- [stdx/json.zig](stdx/json.zig)
- [stdx/math.zig](stdx/math.zig)
- [stdx/meta.zig](stdx/meta.zig)
- [stdx/stdx.zig](stdx/stdx.zig)
- [stdx/unicode.zig](stdx/unicode.zig)

</details>



The `stdx` package serves as ZML's extended standard library, providing high-performance data structures and metaprogramming utilities designed to complement the Zig standard library. These utilities are used throughout the codebase to handle tensor shapes, compile-time reflection for model tracing, efficient memory management without mandatory heap allocations, formatted printing, JSON parsing, math operations, and Unicode support.

---

## Metaprogramming (stdx.meta)

The `stdx.meta` module offers a rich set of compile-time (comptime) reflection utilities that assist in introspection and manipulation of Zig types. This is crucial for ZML’s tracing of neural network models, shape validation, and transformation of Zig code entities into MLIR representations.

### Key Reflection Functions

| Function                        | Description                                                                                           | Source                     |
|--------------------------------|---------------------------------------------------------------------------------------------------|----------------------------|
| `isStruct(T)`                  | Returns true if `T` is a Zig `struct`.                                                            | [stdx/meta.zig:6-11]()     |
| `isTuple(T)`                   | Returns true if `T` is a tuple (struct with `is_tuple == true`).                                   | [stdx/meta.zig:13-18]()    |
| `isStructOf(T, Elem)`          | Checks if all fields of struct `T` are exactly of type `Elem`.                                     | [stdx/meta.zig:20-32]()    |
| `isStructOfAny(T, f)`          | Checks if all fields' types satisfy predicate function `f`.                                        | [stdx/meta.zig:34-46]()    |
| `isSliceOf(T, Elem)`           | Returns true if `T` represents a pointer or slice to type `Elem`.                                  | [stdx/meta.zig:56-69]()    |
| `isInteger(T)`                 | Returns true if `T` is an integer type or comptime integer.                                        | [stdx/meta.zig:71-76]()    |
| `UnwrapPtr(T)`                 | If `T` is a pointer to another type, returns the child type; else returns `T` itself.             | [stdx/meta.zig:97-105]()   |
| `asSlice(T)`                   | Converts pointer/array types to their slice element type, else triggers a compile error.          | [stdx/meta.zig:107-121]()  |
| `TupleRange(T, start, end)`    | Constructs a tuple slice type from fields `[start..end]` of tuple `T`.                             | [stdx/meta.zig:123-137]()  |
| `FnParam(func, n)`             | Gets the type of the nth parameter of function `func`.                                            | [stdx/meta.zig:139-145]()  |
| `FnReturn(func)`               | Gets the return type of function `func`.                                                          | [stdx/meta.zig:147-149]()  |
| `FnReturnPayload(func)`        | If return type is an error union, returns the payload type inside it.                            | [stdx/meta.zig:151-157]()  |
| `Head(Tuple)` / `Tail(Tuple)` | Functional utility to get the first element and the rest of a tuple, respectively.                | [stdx/meta.zig:167-189]()  |

### Data Flow Diagram: Type Resolution and Reflection

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputType["Zig Type to Analyze"]
        Reflection["stdx.meta Reflection"]
        Output["Type Metadata for Operations"]
    end

    subgraph "Code Entity Space"
        InputType --> |"Invoke"| isStruct["stdx.meta.isStruct"]
        InputType --> |"Invoke"| UnwrapPtr["stdx.meta.UnwrapPtr"]
        isStruct --> StructInfo["TypeInfo.struct"]
        UnwrapPtr --> PointerInfo["TypeInfo.pointer"]
        StructInfo --> Reflection
        PointerInfo --> Reflection
        Reflection --> |"Provides Metadata to"| CompileModel["zml.compileModel"]
    end
```

This pipeline enables ZML's compile-time model analysis and tensor shape manipulations by categorizing types and extracting their metadata.

Sources: [stdx/meta.zig:1-210](), [stdx/stdx.zig:13]()

---

## Data Structures

ZML extends the Zig standard library with data structures optimized for constrained memory environments and high-performance AI workloads where heap allocations are often avoided.

### BoundedArray and BoundedArrayAligned

`stdx.BoundedArray(T, capacity)` wraps a fixed-size array of type `T` and maintains a length, allowing it to behave like a slice with maximum capacity known at compile-time. This eliminates dynamic memory allocation overhead for small arrays used widely in tensor dimension metadata and related contexts.

`BoundedArrayAligned` variant additionally supports alignment specification, which is essential for vectorized operations and hardware constraints.

**Key capabilities:**

- **Capacity Enforcement**: Ensures no overflow beyond the fixed buffer size [stdx/bounded_array.zig:106-110]().
- **Appending and Insertion**: Supports operations like `addOne()`, `insert()`, with checks [stdx/bounded_array.zig:113-171]().
- **Accessors**: `slice()`, `constSlice()`, `get()`, and `set()`.
- **Pop last element**: `pop()`.
- **Empty Initialization**: Provides an `empty` constant for zero-length initialization.

**Usage Example:**

```zig
var a = try stdx.BoundedArray(u8, 64).init(32);
var slice = a.slice(); // slice of the 64 capacity array with length 32
```

### SegmentedList

`stdx.SegmentedList` is a list-like container that pre-allocates memory in segments, which reduces costly large contiguous memory allocations and reallocations. It is tailored for use-cases like lists of tensors or layers where growth is sporadic but predictable at segment granularity [stdx/stdx.zig:16]().

---

### Stack Slice Utility

`stdx.stackSlice(max_len, T, len)` creates a slice backed by a stack-allocated array, asserting at runtime that `len <= max_len` to guard against stack overflows. This is useful for temporary buffers in inner loops or compile-time known fixed-size operations [stdx/stdx.zig:24-28]().

---

### Memory Allocation Strategy

The diagram below illustrates the decision logic for array allocations used in ZML:

```mermaid
graph LR
    SizeKnown{Size Known at Compile-time?}
    StackAlloc["Stack Allocation (stackSlice)"]
    BoundedArr["stdx.BoundedArray"]
    HeapAlloc["Heap Allocation via Allocator"]

    SizeKnown -->|Yes, small| StackAlloc
    SizeKnown -->|Bounded but runtime sized| BoundedArr
    SizeKnown -->|Unknown/Large| HeapAlloc

    BoundedArr --> slice[".slice() / .constSlice()"]
    BoundedArr --> append[".addOne(), .insert()"]
```

Sources: [stdx/bounded_array.zig:1-180](), [stdx/stdx.zig:24-30]()

---

## Formatting and I/O Helpers (stdx.fmt)

The `stdx.fmt` module specializes in enhanced formatting of slices, numbers, and complex structures, offering consistent and readable console output of ZML's heterogeneous data types such as tensor data buffers.

### Highlights

- **Slice Formatting**: `FmtSlice` wrapper formats slices with "smart truncation", printing only the first and last few elements if very long, with ellipsis (`...`) in the middle [stdx/fmt.zig:4-33]().

- **Type-aware Number Formatting**: Specialized formatter functions for floats, ints, bools, and complex numbers:
  - `formatFloatSlice()` prints floats using `writer.printFloat()` [stdx/fmt.zig:34-49]().
  - `formatIntSlice()` prints integers and vector types [stdx/fmt.zig:50-66]().
  - `formatBoolSlice()` for booleans where `true` → "1", `false` → "0" [stdx/fmt.zig:76-78]().
  - `formatComplexSlice()` prints `.re` and `.im` parts [stdx/fmt.zig:68-75]().

- **Generic Any-Type Formatter**: Attempts to call `.format()` or `.formatNumber()` on values. If unavailable, falls back to printing all struct fields recursively [stdx/fmt.zig:150-160]().

- **Custom Slice Formatter Support**: `formatSliceCustom()` allows arbitrary formatting callback usage for slice elements with stride and pretty-print width specifications [stdx/fmt.zig:98-126]().

Sources: [stdx/fmt.zig:1-178]()

---

## JSON Parsing Utilities (stdx.json)

The `stdx.json` module offers convenient JSON helpers tailored for handling complex unions and tagged unions, which are common for parsing dynamic model configurations and metadata.

### UnionHelpers

- Designed for JSON fields that can map to multiple Zig types depending on message context.
- Provides automatic parsing from JSON to union members by checking type compatibility, including strings, arrays, integers, floats, structs [stdx/json.zig:34-75]().

Example: Parsing the JSON:

```json
[
  { "question": "How old are you?", "answer": 5 },
  { "question": "Count to three.", "answer": [1, 2, 3] }
]
```

Maps to Zig union:

```zig
const Answer = union {
  number: i32,
  numbers: []const i32,

  const Helpers = stdx.json.UnionHelpers(@This());
  pub const jsonParse = Helpers.jsonParse;
  pub const jsonParseFromValue = Helpers.jsonParseFromValue;
  pub const jsonStringify = Helpers.jsonStringify;
};
```

### TaggedUnionHelpers

- Designed for JSON objects that discriminate inner struct variants by a tag field.
- Automates parsing by inspecting the tag value and dispatching to the correct union member [stdx/json.zig:128-169]().

Sources: [stdx/json.zig:1-170]()

---

## Math Utilities (stdx.math)

`stdx.math` provides lightweight math helpers, especially for numeric type conversions:

- `floatCast(T, x)` converts numeric or float types to floating-point of type `T`.
- `intCast(T, x)` converts to integer `T`.
- `divFloat(T, numerator, denominator)` performs division with float conversion [stdx/math.zig:1-23]().

Supports LLVM intrinsics when needed for rounding behavior.

Sources: [stdx/math.zig:1-23]()

---

## Unicode Support (stdx.unicode)

`stdx.unicode` provides helpers for UTF-8 and UTF-32 conversions and related Unicode utilities essential for tokenization and text processing in ZML.

- Converts UTF-8 strings to UTF-32 sequences and vice versa.
- Handles surrogate pairs, code point iteration, and normalization.
- Facilitates integration with external Unicode processing libraries [stdx/unicode.zig:1-24]().

Sources: [stdx/unicode.zig:1-24]()

---

## Concurrency Utilities and Process Primitives (stdx.std)

### The Once Type

- `stdx.Once(f)` wraps a function `f` so it runs exactly once, thread-safely.
- Uses an atomic bool flag and a mutex to protect against race conditions.
- Typical use cases include one-time global initialization of subsystems or drivers [stdx/stdx.zig:57-87]().

### CPU Core Pinning

- `pinToCore(core_id)` binds the current thread's CPU affinity to a specific core on Linux via `sched_setaffinity`.
- Improves performance consistency by reducing cross-core migration overheads [stdx/stdx.zig:41-49]().

---

## Summary Diagram: From Natural Language Concepts to stdx Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserNeed1["Compile-time Reflection for Model Types"]
        UserNeed2["Efficient Small Array Handling"]
        UserNeed3["Formatted Debug Printing"]
        UserNeed4["Flexible JSON Parsing"]
        UserNeed5["Concurrency Utilities"]
        UserNeed6["Unicode Processing"]
    end

    subgraph "Code Entity Space"
        Meta["stdx.meta"]
        BoundedArray["stdx.BoundedArray & BoundedArrayAligned"]
        Fmt["stdx.fmt"]
        Json["stdx.json"]
        Once["stdx.Once"]
        Unicode["stdx.unicode"]
        
        UserNeed1 --> Meta
        UserNeed2 --> BoundedArray
        UserNeed3 --> Fmt
        UserNeed4 --> Json
        UserNeed5 --> Once
        UserNeed6 --> Unicode
    end
```

This mapping shows how core metaprogramming and structural tasks in ZML map directly to specific stdx modules facilitating clean, efficient, and extensible codebase functionality.

Sources: Aggregated from all stdx module files listed above.

---

# End of 9.2 Metaprogramming and Data Structures

---

### References

- [stdx/meta.zig:1-210]()
- [stdx/bounded_array.zig:1-180]()
- [stdx/stdx.zig:1-87]()
- [stdx/fmt.zig:1-178]()
- [stdx/json.zig:1-170]()
- [stdx/math.zig:1-23]()
- [stdx/unicode.zig:1-24]()

---

# Page: Protobuf (upb) and FFI Glue

# 9.3 Protobuf (upb) and FFI Glue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [ffi/BUILD.bazel](ffi/BUILD.bazel)
- [ffi/zig_allocator.zig](ffi/zig_allocator.zig)
- [upb/BUILD.bazel](upb/BUILD.bazel)
- [upb/upb.zig](upb/upb.zig)
- [zml/posix.h](zml/posix.h)

</details>



This section documents the integration of the [upb](https://github.com/protocolbuffers/upb) protobuf runtime with Zig in ZML, focusing on how protobuf messages, especially those related to the XLA CompileOptions, are built and manipulated. It also covers the complementary ffi/ helpers used for Zig allocator interfacing with C, and the minimal C interop shims provided in zml/posix.h.

---

## Overview

ZML leverages upb, a small and efficient protobuf runtime library implemented in C, to handle serialization, deserialization, and manipulation of protobuf messages—specifically targeting XLA-related protobufs such as CompileOptions. The `upb.zig` file provides a Zig binding layer wrapping upb's C API into a more idiomatic Zig interface, enabling proto creation, cloning, parsing, and serialization while working with Zig's allocator system.

Additionally, for seamless interoperability between Zig and C memory management, ffi helpers expose a `ZigAllocator` struct that maps Zig's allocator APIs to a C-style allocator interface, mainly for passing allocators to C code expecting a function pointer interface.

Finally, the `zml/posix.h` header provides minimal C includes (stdlib and sys/mman) to support C interop dependencies needed by other components.

---

## 1. upb Zig Bindings (`upb/upb.zig`)

### Purpose and Structure

The `upb.zig` file implements a low-overhead binding layer to the C upb library to build and process protobuf messages. It adapts upb's message lifecycle operations and allocators into Zig functions and types, enabling safe use of protobufs inside ZML code.

This file exposes:

- **Protobuf Message Allocation & Initialization**  
  The `new` generic function dynamically constructs a new protobuf message instance of a given type using an upb arena allocator, calling generated C initialization functions (e.g., `Type_msg_init`).
  
- **Serialization and Parsing**  
  Functions `serialize` and `serializeEx` handle encoding Zig protobuf structs to a byte slice, with configurable encoding options. Similarly, `parse` and `parseEx` enable decoding raw bytes into protobuf structs with error handling reflecting possible protobuf parsing issues.

- **Cloning Utilities**  
  `deepClone` and `shallowClone` allow creation of fully or shallowly duplicated protobuf message instances in a specified upb arena.

- **Protobuf MiniTable Discovery**  
  The internal `Minitable` function computes the required upb minitable pointer for any Zig protobuf type by leveraging naming conventions in the generated C bindings.

- **Integration with Zig Allocators**  
  The `Allocator` struct wraps a Zig `std.mem.Allocator` into an upb-compatible allocator (`upb_alloc`) struct, with the custom allocation/free functions implemented in Zig, enabling use of Zig-managed memory arenas in protobuf operations.

### Key Functions

```zig
pub fn new(comptime UpbType: type, arena: *c.upb_Arena) std.mem.Allocator.Error!*UpbType;
```
Creates a new protobuf `UpbType` instance backed by `arena` memory.

```zig
pub fn serialize(ptr: anytype, arena: *c.upb_Arena) SerializeError![]const u8;
```
Serializes the protobuf struct pointed to by `ptr` onto a byte slice using the provided arena.

```zig
pub fn parse(comptime UpbType: type, arena: *c.upb_Arena, data: []const u8) ParseError!*UpbType;
```
Parses raw protobuf-encoded data into an `UpbType` message instance using the arena.

```zig
pub fn deepClone(comptime UpbType: type, arena: *c.upb_Arena, msg: *const UpbType) std.mem.Allocator.Error!*UpbType;
```
Creates a deep copy of a protobuf message within the given arena.

### Data Flow Diagram: Zig Protobuf Message Lifecycle

```mermaid
flowchart TB
    subgraph ZigProtobufUpbBinding
        A["Call `new(UpbType, arena)`"] --> B["Invoke C: `UpbType_msg_init`"];
        B --> C["Allocate protobuf instance in upb arena"];
        C --> D["Return pointer to new UpbType struct"];
        D --> E["Modify protobuf fields in Zig"];
        E --> F["Call `serialize(ptr, arena)`"];
        F --> G["Invoke `c.upb_Encode` using Minitable(UpbType)"];
        G --> H["Return serialized byte slice"];
        E --> I["Call `parse(UpbType, arena, data)`"];
        I --> J["Invoke `c.upb_Decode`"];
        J --> D;
        D --> K["Optionally call `deepClone(UpbType, arena, ptr)`"];
    end
```

This diagram shows how Zig initializes, manipulates, serializes, parses, and clones protobuf messages via the upb Zig bindings.

---

## 2. ffi Zig Allocator Shim (`ffi/zig_allocator.zig`)

### Purpose

ZML requires interoperable allocators between Zig and C, especially since many C libraries and bindings expect memory allocators passed as function pointers with a `void*` context. The `ZigAllocator` struct provides a C-compatible wrapper around Zig's allocator interface.

### Implementation Details

- The `ZigAllocator` struct holds:
  - `ctx`: a void pointer cast to the Zig allocator instance.
  - `alloc` and `free`: C callable function pointers to allocator functions.

- The `alloc` function dynamically allocates memory with requested element size, number of elements, and alignment via the underlying Zig allocator's `rawAlloc`.

- The `free` function similarly passes the memory slice back to the Zig allocator's `rawFree`.

- `from` is the constructor converting a `std.mem.Allocator` into a `c.zig_allocator` struct suitable for passing to C APIs.

### Code Snippet

```zig
pub const ZigAllocator = struct {
    pub inline fn from(allocator: std.mem.Allocator) c.zig_allocator {
        return .{
            .ctx = @ptrCast(@alignCast(&allocator)),
            .alloc = &alloc,
            .free = &free,
        };
    }

    pub fn alloc(ctx: ?*const anyopaque, elem: usize, nelems: usize, alignment: usize) callconv(.c) ?*anyopaque {
        const self: *const std.mem.Allocator = @ptrCast(@alignCast(ctx));
        const ret = self.rawAlloc(elem * nelems, .fromByteUnits(alignment), @returnAddress()) orelse return null;
        return @ptrCast(ret);
    }

    pub fn free(ctx: ?*const anyopaque, ptr: ?*anyopaque, elem: usize, nelems: usize, alignment: usize) callconv(.c) void {
        const self: *const std.mem.Allocator = @ptrCast(@alignCast(ctx));
        const memory: [*c]u8 = @ptrCast(ptr);
        const size = elem * nelems;
        self.rawFree(memory[0..size], .fromByteUnits(alignment), @returnAddress());
    }
};
```

### Data Flow Diagram: ZigAllocator Conversion and Usage

```mermaid
flowchart TB
    A["std.mem.Allocator instance in Zig"] --> B["Call ZigAllocator.from(allocator)"];
    B --> C["Returns c.zig_allocator with ctx + function pointers"];
    C --> D["Pass c.zig_allocator to C library expecting allocator"];
    D --> E["C library calls alloc/free function pointers"];
    E -->|alloc()/free()| F["Zig calls self.rawAlloc()/rawFree()"];
    F --> A;
```

---

## 3. zml/posix.h: Minimal C Interop Header

ZML provides `zml/posix.h` as a shim to bring in necessary POSIX C headers for its C dependencies that require system calls and memory management:

```c
#include <stdlib.h>
#include <sys/mman.h>
```

This simple header facilitates compiling C code and Zig C interop layers needing standard C malloc/free and memory mapping primitives.

---

## Summary Table of Key Components

| Component                | Purpose                                                      | Main File            | Key Functions/Types                        |
|--------------------------|--------------------------------------------------------------|----------------------|--------------------------------------------|
| upb Zig bindings         | Zig wrapper for upb protobuf runtime                         | `upb/upb.zig`         | `new()`, `serialize()`, `parse()`, `Allocator` |
| ZigAllocator struct      | C-compatible allocator wrapping Zig standard allocator       | `ffi/zig_allocator.zig` | `from()`, `alloc()`, `free()`               |
| zml/posix.h              | Minimal C interop POSIX includes                             | `zml/posix.h`          | Standard C header includes                  |

---

## Integration and Data Flow: High-Level System View

```mermaid
flowchart TD
    subgraph NaturalLanguage [Human/High-Level View]
        Human["User/Developer"]
    end

    subgraph ZMLCodeEntities [Code Entity Space]
        ZigUpb["upb.zig: Zig Upb bindings"]
        ZigAllocator["ffi/zig_allocator.zig: ZigAllocator"]
        CInterop["zml/posix.h: C POSIX shims"]
    end

    Human -->|Writes code using| ZigUpb
    Human -->|Configures allocators via| ZigAllocator
    ZigUpb -->|Calls C upb APIs via| CInterop
    ZigAllocator -->|Used by Upb allocator in| ZigUpb
    ZigUpb -->|Builds, serializes, parses| Protos["CompileOptions protobuf messages (XLA)"]
```

This diagram connects the roles of humans writing Zig code that uses the upb bindings, leveraging allocator glue, with underlying C interop layers.

---

## Additional Notes

- The `upb.zig` file is automatically generated or heavily dependent on generated upstream C protobuf bindings with naming conventions for MiniTables and `_msg_init` functions, facilitating generic programming over protobuf types.

- `ffi/zig_allocator.zig` ensures minimal overhead calling conventions and strict alignment adherence ensuring safe memory for external C dependencies.

- These abstractions play a crucial role in ZML’s compilation and runtime stack, especially when dealing with XLA backends, where accurately constructed and serialized CompileOptions protobufs are required for execution.

---

## Sources

- `upb/upb.zig:1-157`  
- `ffi/zig_allocator.zig:1-27`  
- `zml/posix.h:1-3`  
- `upb/BUILD.bazel:1-20`  
- `ffi/BUILD.bazel:1-26`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.vscode/settings.json](.vscode/settings.json)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [examples/llm/models/qwen3_5_moe/model.zig](examples/llm/models/qwen3_5_moe/model.zig)
- [pjrt/ffi.zig](pjrt/ffi.zig)
- [pjrt/pjrt.zig](pjrt/pjrt.zig)
- [platforms/tpu/ragged_paged.zig](platforms/tpu/ragged_paged.zig)
- [zml/BUILD.bazel](zml/BUILD.bazel)
- [zml/attention/flashattn.zig](zml/attention/flashattn.zig)
- [zml/attention/metal_attention.zig](zml/attention/metal_attention.zig)
- [zml/attention/paged_attention.zig](zml/attention/paged_attention.zig)
- [zml/attention/tpu_attention.zig](zml/attention/tpu_attention.zig)
- [zml/attention/triton_attention.zig](zml/attention/triton_attention.zig)
- [zml/attention/triton_kernels/unified_attention.zig](zml/attention/triton_kernels/unified_attention.zig)
- [zml/attention/triton_kernels/unified_sparse_mla.zig](zml/attention/triton_kernels/unified_sparse_mla.zig)
- [zml/buffer.zig](zml/buffer.zig)
- [zml/meta.zig](zml/meta.zig)
- [zml/moe/moe.zig](zml/moe/moe.zig)
- [zml/moe/triton.zig](zml/moe/triton.zig)
- [zml/moe/triton_kernels/triton_kernels.zig](zml/moe/triton_kernels/triton_kernels.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/pjrtx.zig](zml/pjrtx.zig)
- [zml/platform.zig](zml/platform.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



This page defines core terminology, abbreviations, and domain-specific concepts used throughout the ZML codebase. It serves as a reference for engineers to map conceptual understanding to specific code entities and understand dataflow and implementation details relevant for onboarding and development.

---

## Core Abstractions

### Tensor
The fundamental **compile-time** abstraction representing a multi-dimensional array. A `zml.Tensor` differs from a runtime array in that it primarily tracks metadata and an MLIR SSA value during the tracing phase, rather than storing actual data.

- **Role**: Symbolic tensor values for model tracing and compilation.
- **Structure**: Contains a unique `id`, a `Shape` capturing dimensions and datatype, and an optional pointer to the MLIR SSA value (`mlir.Value`). [zml/tensor.zig:25-92]()
- **Shape and DType**: Accessors like `.shape()`, `.dtype()`, `.rank()` provide static metadata about the tensor's dimensions and element type.
- **Construction**: Methods like `Tensor.init(shape_like, dt)` or `Tensor.fromMlirValue(val)` build the symbolic tensor during trace compilation.
- **MLIR Integration**: A `Tensor` can wrap an MLIR `Value` for tracing results from compiled operations.
- **Axis Resolution**: Supports querying axes by both integer index or semantic tag (e.g. `.batch`, `.seq`) through `axis()` and `dim()` methods.
- **Auto-Broadcasting**: Supports broadcasting semantics for element-wise operations during IR emission.

```mermaid
flowchart TD
    subgraph "Tensor Concept"
        A[Tensor ID]
        B[Shape (Dims, Tags, DType)]
        C[Optional mlir.Value]
    end
    A --> B --> C
    C -->|wraps| MLIR["mlir.Value"]
```

**Sources:** [zml/tensor.zig:25-92]()

---

### Shape
Logical description of a tensor’s dimensions, types, and tagged axes, defined as `zml.Shape`.

- **Functionality**: Encapsulates tensor rank, dimension sizes, axis tags, and partitioning info.
- **Dimension Tagging**: Named axes improve clarity and correctness (`Shape.Tag` e.g. `.batch`, `.seq`, `.heads`).
- **Partitioning**: Supports distributed tensor sharding metadata.
- **Utility Methods**: `.dim()`, `.axis()`, `.withTags()`, `.withPartitioning()` help resolve dimensions and propagate metadata during compilation.
  
**Sources:** [zml/tensor.zig:53-125]()

---

### Buffer
The runtime counterpart to `Tensor`, representing the **device-resident memory** holding tensor data.

- **Role**: Actual data on accelerators (GPU, TPU, etc.) at runtime.
- **Composition**: A `zml.Buffer` can be composed of multiple shards (`pjrt.Buffer` handles), each representing a partition on a physical device.
- **Sharding**: The buffer contains sharding metadata and shards array used for distributed execution.
- **Creation**: Buffers can be created from host data (`from` methods) or transferred from host to device asynchronously.
- **Deinitialization**: Device memory is freed explicitly with `deinit()`.
  
```mermaid
flowchart TD
    Buffer --contains--> Shards
    Shard --wraps--> PJRT_Buffer["pjrt.Buffer (handle)"]
```

**Sources:** [zml/buffer.zig:31-130]()

---

### Platform
Represents hardware target and runtime context abstraction.

- **Purpose**: Manages accelerator devices, memory kinds, PJRT client handles, and platform-specific capabilities.
- **Device Enumeration**: `Platform` tracks physical devices and memories accessible.
- **Memory Kinds**: Differentiates between device, host-pinned, and unpinned memory for efficient DMA and zero-copy when possible.
- **API Loading**: Loads PJRT APIs dynamically for supported hardware backends (CUDA, ROCm, TPU, etc.).
  
**Sources:** [zml/platform.zig:20-65](), [zml/platform.zig:116-183]()

---

## Compilation Concepts

### Tracing
The process where Zig code running with symbolic `zml.Tensor` inputs records MLIR operations instead of doing numerical computation.

- **CompilationContext**: Maintains the current MLIR module, insertion point, and nested control-flow scopes.
- **Tensor Operations**: Each computation emits an MLIR op and returns a new `Tensor` view for chaining.
- **Scope and Location**: Controls source locations and blocks for high-level constructs.

**Sources:** [zml/tensor.zig:70-92](), [zml/module.zig:61-95]() (not fully shown but known in documentation)

---

### PJRT (Portable JAX Runtime)
A standardized runtime API abstracting hardware backends to provide uniform accelerator execution.

- **Bindings**: Wrapped in `pjrt` namespace providing typed Zig FFI over PJRT C API.
- **Runtime Plugin Loading**: Supports dynamic library loading of PJRT backend implementations at runtime.
- **Error Handling**: Converts PJRT C API errors into Zig error enums.
- **API Methods**: Encapsulates clients, buffers, devices, and execution semantics.
  
```mermaid
flowchart TB
    PJRT_Plugin["PJRT Plugin Library (.so/.dll)"]
    ZmlPJRT["pjrt.Api (Zig)"]
    PJRT_Plugin -->|dlopen| ZmlPJRT
    ZmlPJRT -->|call| PJRT_Client
```

**Sources:** [pjrt/pjrt.zig:50-151]()

---

### Custom Call / FFI
Extends StableHLO by calling specialized kernels (e.g., FlashAttention, MoE dispatch) that do not have standardized MLIR ops.

- **Mechanism**: Uses PJRT's custom call extension to forward opaque buffers and metadata to backend native kernels.
- **Wrapper**: Helpers map PJRT call frames to ZML data structures.
- **Use Cases**: Enables high-performance kernels for specialized attention, MoE layers, quantization.

**Sources:** [zml/attention/flashattn.zig:120-145]() (implied), [zml/pjrtx.zig]()

---

## System Mapping: Natural Language to Code Entities

### 1. Tensor and Compilation Pipeline Mapping

This diagram illustrates how user model code maps to computation and then to runtime executable.

```mermaid
graph TD
    subgraph "User Invocation"
        UserFn["Zig function (e.g. forward method)"]
        InputTensor["zml.Tensor Input"]
    end

    subgraph "Compile-Time IR Emission"
        CompilationCtx["zml.module.CompilationContext"]
        IRValues["mlir.Value (StableHLO ops)"]
    end

    subgraph "Runtime"
        PJRTClient["pjrt.Client (Backend API)"]
        Execution["zml.exe.Exe (Executable)"]
    end

    UserFn --"traced with"--> InputTensor
    InputTensor --"emits MLIR ops"--> IRValues
    CompilationCtx --"holds MLIR IR"--> IRValues
    CompilationCtx --"compiles to"--> Execution
    Execution --"runs on"--> PJRTClient
```

**Sources:** [zml/tensor.zig:25-92](), [pjrt/pjrt.zig:50-151](), [zml/module.zig:190-207]()

---

### 2. Runtime Memory and Device Abstraction Mapping

Shows how logical tensor memory spans from host slices to device shards, connected to physical devices and memory kinds.

```mermaid
graph BT
    HostSlice["zml.Slice (Host Memory)"]
    Buffer["zml.Buffer (Accelerator device memory)"]
    Shard["Buffer.Shard (Single device piece)"]
    PjrtBuffer["pjrt.Buffer (PJRT handle)"]
    Device["zml.platform.Device"]
    MemoryKind["zml.platform.Memory.Kind"]

    HostSlice -->|copy| Buffer
    Buffer -->|partitions| Shard
    Shard -->|wraps| PjrtBuffer
    PjrtBuffer --> Device
    Device --> MemoryKind
```

**Sources:** [zml/buffer.zig:31-130](), [zml/platform.zig:116-183]()

---

## Jargon and Abbreviations

| Term             | Definition                                                                                      | Code Pointer                            |
|------------------|------------------------------------------------------------------------------------------------|---------------------------------------|
| **BFC**          | Best-Fit with Coalescing. Allocator strategy used in CUDA backend for memory management.        | [zml/testing.zig:14-30]()              |
| **StableHLO**    | MLIR dialect providing high-level linear algebra ops; target IR for ZML compilation.            | [zml/ops.zig:140-150]()                |
| **DType**        | Data Type (e.g. `.f32`, `.bf16`, `.i8`) describing tensor element types.                        | [zml/tensor.zig:57-60]()               |
| **Module**       | Container for compiled function graphs or neural networks as traced MLIR modules.               | [zml/module.zig:10-50]() (implied)    |
| **Exe**          | Compiled executable, ready to run on a Platform and underlying hardware via PJRT.               | [zml/module.zig:5-15]() (implied)     |
| **Varlen**       | Variable length sequences in attentions, enabling efficient handling of padded sequence groups. | [zml/attention/flashattn.zig:175-190]() (implied) |
| **KV Cache**     | Key-Value Cache optimized storage of past token states for fast incremental generation.         | [zml/attention/paged_attention.zig:8-10]() |
| **TensorStore**  | Registry mapping loaded model weights to symbolic tensors for compilation and execution.        | [zml/io.zig:26-40]() (implied)        |
| **Sharding**     | Partitioning of tensors across multiple devices with replication or splitting strategies.       | [zml/Sharding.zig:10-40]() (implied)  |
| **Custom Call**  | Extension mechanism for invoking backend-specific kernels not expressible in MLIR ops.          | [pjrt/pjrt.zig:180-191](), [zml/pjrtx.zig:10-40]() |

---

This glossary anchors key concepts in the ZML stack with direct code references, aiding new engineers in navigating terminology, core abstractions, and dataflow from high-level model code down to execution on accelerators.

**Sources**:  
- [zml/tensor.zig]()  
- [zml/buffer.zig]()  
- [zml/platform.zig]()  
- [pjrt/pjrt.zig]()  
- [zml/attention/paged_attention.zig]()  
- [zml/ops.zig]()  
- [zml/testing.zig]()  
- [zml/moe/moe.zig]()  
- [zml/nn.zig]()