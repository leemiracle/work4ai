<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [burn-book/src/SUMMARY.md](burn-book/src/SUMMARY.md)
- [burn-book/src/building-blocks/record.md](burn-book/src/building-blocks/record.md)
- [burn-book/src/examples.md](burn-book/src/examples.md)
- [burn-book/src/overview.md](burn-book/src/overview.md)
- [contributor-book/src/overview.md](contributor-book/src/overview.md)
- [crates/burn-autodiff/src/ops/module.rs](crates/burn-autodiff/src/ops/module.rs)
- [crates/burn-backend-tests/Cargo.toml](crates/burn-backend-tests/Cargo.toml)
- [crates/burn-backend-tests/tests/tensor/float/module/attention.rs](crates/burn-backend-tests/tests/tensor/float/module/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/attention.rs](crates/burn-backend/src/backend/ops/modules/attention.rs)
- [crates/burn-backend/src/backend/ops/modules/base.rs](crates/burn-backend/src/backend/ops/modules/base.rs)
- [crates/burn-core/Cargo.toml](crates/burn-core/Cargo.toml)
- [crates/burn-core/src/config.rs](crates/burn-core/src/config.rs)
- [crates/burn-cubecl-fusion/Cargo.toml](crates/burn-cubecl-fusion/Cargo.toml)
- [crates/burn-cubecl/Cargo.toml](crates/burn-cubecl/Cargo.toml)
- [crates/burn-cubecl/src/kernel/attention/base.rs](crates/burn-cubecl/src/kernel/attention/base.rs)
- [crates/burn-cubecl/src/kernel/attention/mod.rs](crates/burn-cubecl/src/kernel/attention/mod.rs)
- [crates/burn-cubecl/src/ops/module.rs](crates/burn-cubecl/src/ops/module.rs)
- [crates/burn-dispatch/Cargo.toml](crates/burn-dispatch/Cargo.toml)
- [crates/burn-dispatch/src/ops/module.rs](crates/burn-dispatch/src/ops/module.rs)
- [crates/burn-flex/src/ops/attention.rs](crates/burn-flex/src/ops/attention.rs)
- [crates/burn-fusion/src/ops/module.rs](crates/burn-fusion/src/ops/module.rs)
- [crates/burn-fusion/src/stream/context.rs](crates/burn-fusion/src/stream/context.rs)
- [crates/burn-ir/src/builder.rs](crates/burn-ir/src/builder.rs)
- [crates/burn-ir/src/operation.rs](crates/burn-ir/src/operation.rs)
- [crates/burn-router/Cargo.toml](crates/burn-router/Cargo.toml)
- [crates/burn-router/src/ops/module.rs](crates/burn-router/src/ops/module.rs)
- [crates/burn-std/src/ops.rs](crates/burn-std/src/ops.rs)
- [crates/burn-tensor/Cargo.toml](crates/burn-tensor/Cargo.toml)
- [crates/burn-tensor/src/tensor/module.rs](crates/burn-tensor/src/tensor/module.rs)
- [crates/burn/Cargo.toml](crates/burn/Cargo.toml)
- [crates/burn/src/lib.rs](crates/burn/src/lib.rs)
- [examples/guide/README.md](examples/guide/README.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/commands/build.rs](xtask/src/commands/build.rs)
- [xtask/src/commands/doc.rs](xtask/src/commands/doc.rs)
- [xtask/src/commands/test.rs](xtask/src/commands/test.rs)
- [xtask/src/commands/validate.rs](xtask/src/commands/validate.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

This wiki page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Burn framework. It serves as a technical reference for navigating the relationship between high-level deep learning concepts and their specific implementations in Rust across the codebase.

---

## Core Abstractions and Architecture

### Backend, Bridge, and Dispatch

- **Backend**  
  A trait defining the implementation of tensor operations (`[crates/burn-backend/src/lib.rs]()`). Backends can be hardware-specific (e.g., CUDA, ROCm, Wgpu via CubeCL, `burn-flex`) or functional decorators (e.g., autodiff, fusion). Each backend manages its own memory and execution strategies, such as asynchronous dispatch or JIT compilation.  
  Relevant traits and implementations can be found in the `burn-backend` crate (`[crates/burn-dispatch/src/backend.rs:1-190]()`), with runtime device selection handled via `burn-dispatch` (`[crates/burn-dispatch/src/device.rs:40-121]()`).  
  Sources: [README.md:67-70](), [crates/burn-dispatch/src/backend.rs:1-190](), [crates/burn-dispatch/src/device.rs:40-121]()

- **Bridge**  
  The abstraction layer bridging tensor data representations and operations across backend boundaries. It erases backend details, enabling runtime dispatch and type-erased operation calls (`[crates/burn-tensor/src/tensor/module.rs:40-48]()`). The bridge is implemented primarily within `burn-tensor` and `burn-dispatch`, decoupling frontend tensor APIs from backend-specific implementations.  
  Relevant files: `crates/burn-tensor/src/device.rs`, `crates/burn-dispatch/src/lib.rs`  
  Sources: [crates/burn-tensor/src/tensor/module.rs:40-48]()

- **Dispatch**  
  The dynamic backend dispatch system (`Dispatch` struct in `[crates/burn-dispatch/src/backend.rs:129-155]()`) that routes tensor operations at runtime to the correct backend implementation. Managed by the `burn-dispatch` crate, it uses the `DispatchDevice` enum (`[crates/burn-dispatch/src/device.rs:40-64]()`) to represent various backend devices uniformly and `DispatchTensor` as a type-erased tensor container.  
  Dispatch supports multiple backends (CubeCL family, Flex, Remote, Capture) and decorators like Autodiff and Fusion.  
  Relevant files: `crates/burn-dispatch/src/device.rs`, `crates/burn-dispatch/src/backend.rs`  
  Sources: [crates/burn-dispatch/src/device.rs:40-64](), [crates/burn-dispatch/src/backend.rs:129-155]()

### Diagram: Backend, Bridge, Dispatch Stack

```mermaid
graph TD
    UserTensor["User Tensor API (`Tensor<D, K>`)"] --> Bridge["BridgeTensor / Opaque Storage"]
    Bridge --> Dispatch["Dispatch (runtime backend router)"]
    subgraph Backends
        CubeCL["CubeCL Backend (burn-cubecl, CUDA, ROCm, WGPU...)"]
        Flex["Flex Backend (burn-flex, pure Rust CPU)"]
        Remote["Remote Backend (burn-remote)"]
        Capture["Capture Backend (burn-capture)"]
    end
    Dispatch --> CubeCL
    Dispatch --> Flex
    Dispatch --> Remote
    Dispatch --> Capture
    
    subgraph "Natural Language Space"
    UserTensor
    end
    subgraph "Code Entity Space"
    Bridge
    Dispatch
    CubeCL
    Flex
    Remote
    Capture
    end
```

Sources: [crates/burn-tensor/src/tensor/module.rs:40-48](), [crates/burn-dispatch/src/device.rs:40-64](), [crates/burn-dispatch/src/backend.rs:129-155]()

---

### CubeCL

CubeCL is a GPU JIT compilation framework enabling writing GPU kernels once in Rust and running them on CUDA, ROCm, Metal, Vulkan, WebGPU, and CPU via LLVM (`[README.md:56-56]()`). It underpins the `burn-cubecl` backend family (`[crates/burn-cubecl/Cargo.toml]()`). CubeCL exposes `CubeTensor` types and provides element-wise traits, complex kernels (matmul, conv, reduction, attention via `cubek`), and autotuning to select optimal variants at runtime based on kernel inputs and hardware.  
Relevant crates: `burn-cubecl`, `cubecl`.  
Sources: [README.md:56-56](), [crates/burn-cubecl/Cargo.toml]()

---

### Intermediate Representation (IR)

The Burn Intermediate Representation (`burn-ir` crate) provides a backend-agnostic representation of computational graphs via `OperationIr` types. This IR enables backend-neutral analysis, optimization, fusion, and routing fallback strategies. The IR workflow includes:

- Representing tensor operations as IR nodes with typed handles (`[crates/burn-core/Cargo.toml:93-93]()`).  
- Supporting operation fusion and code generation in `burn-fusion` and `burn-cubecl-fusion`.  
- Enabling multi-backend routing with Burn Router.  
- Backend decorators and remote execution tasks consume IR graphs.  

Relevant files: `crates/burn-ir/src/operation.rs` (`[crates/burn-ir/src/operation.rs:111-141]()`).  
Sources: [crates/burn-core/Cargo.toml:93-93](), [crates/burn-ir/src/operation.rs:111-141]()

---

### Fusion Traces and Autotune Keys

- **Fusion Traces**:  
  In `burn-fusion` and `burn-cubecl-fusion`, fusion collects sequences of tensor operations into traces during execution. These traces are relativized with context types and converted into fused kernel code, improving runtime performance by reducing kernel launch overhead and memory accesses (`[crates/burn-fusion/src/stream/context.rs:137-147]()`).  
  The trace system manages handle containers, converters, and runner streams to execute fused kernels seamlessly.  
  Sources: [crates/burn-fusion/src/stream/context.rs:137-147]()

- **Autotune Keys**:  
  Burn's autotuning system generates keys based on tensor shapes, operation parameters, and hardware info to dynamically select the most performant kernel implementations at runtime, especially for CubeCL kernels (`[crates/burn-core/Cargo.toml:104-110]()`). This balances optimized kernel use with general applicability across devices.  
  Sources: [crates/burn-core/Cargo.toml:104-110]()

---

### Param and ParamId

- **Param**:  
  Wrapper over a trainable tensor representing model parameters such as weights or biases. Unlike ordinary intermediate tensors, `Param` explicitly marks these for optimization and serialization (`[crates/burn-backend/src/backend/ops/modules/base.rs]()`).  

- **ParamId**:  
  A unique identifier assigned to model parameters for tracking across the lifetime of training, optimizer updates, and distribution, including the `DistributedParamId` used in distributed training and synchronization primitives (`[crates/burn-backend/src/backend/ops/modules/base.rs]()`).  
  Sources: [crates/burn-backend/src/backend/ops/modules/base.rs]()

---

## Data Persistence, Formats, and Quantization

### Records and Burnpack

- **Record**:  
  Serialized representation of a model's parameters and configuration, enabling saving/loading model states consistently (`[crates/burn/src/lib.rs]()`).  
- **Burnpack**:  
  Burn's native optimized binary format (`burn-pack` crate, `[crates/burn-core/Cargo.toml:60-60]()`) providing zero-copy loading, filtering, and remapping of tensors in saved model records. Supported via the `burn-store` crate, allowing cross-language interoperability and efficient storage.  

Sources: [crates/burn/src/lib.rs](), [crates/burn-core/Cargo.toml:60-60]()

---

### QuantScheme

Defines the scheme and strategies for quantized tensor support. It encapsulates parameterization (scale, zero point) and calibration techniques for post-training quantization, supporting per-tensor, per-block, static, and dynamic strategies (`[README.md]()`).  
The `QuantScheme` trait and `QTensorOps` implementations provide the quantization APIs for backends.  
The `QuantScheme` enum is defined in `burn_backend::quantization::QuantScheme` (`[crates/burn-ir/src/operation.rs:17-17]()`).

Sources: [README.md](), [crates/burn-ir/src/operation.rs:17-17]()

---

## Distributed Computing, CPU Backends, and Domain Frameworks

### DistributedBackend

A trait in `burn-backend` that exposes primitives for multi-device distributed operations such as all-reduce, reduce, and broadcast (`[crates/burn-backend/src/backend/ops/modules/base.rs]()`). It is foundational for implementing distributed data parallel (DDP) training strategies in Burn.  

Sources: [crates/burn-backend/src/backend/ops/modules/base.rs]()

---

### burn-flex

The pure Rust CPU backend designed for CPU computations without native dependencies (`[crates/burn/Cargo.toml:136-136]()`). Features include Arc-based Copy-On-Write tensor storage for zero-copy views, native support for `f16`/`bf16` tensors, FFT implementations, flash attention kernels, and SIMD acceleration (`[crates/burn/Cargo.toml:136-136]()`).  
This backend supports `no_std` and WebAssembly targets, making it suitable for embedded and WASM inference.  

Sources: [crates/burn/Cargo.toml:136-136]()

---

### burn-rl

The reinforcement learning building block crate for Burn (`[README.md:60-60]()`). It provides training orchestrators, environment and policy traits, transition buffer management for experience replay, and supports off-policy algorithms like DQN (`[README.md:60-60]()`).  
The `burn-rl` crate integrates with the Burn training ecosystem to implement reinforcement learning workflows (`[crates/burn/Cargo.toml:108-108]()`).  

Sources: [README.md:60-60](), [crates/burn/Cargo.toml:108-108]()

---

### burn-pack

The dedicated crate (`burn-pack`) responsible for serializing, deserializing, and managing Burn's native binary format (`Burnpack`) for model weights and records, facilitating efficient memory mapped zero-copy reads.  
Sources: [crates/burn-core/Cargo.toml:60-60]()

---

### burn-instrument

The instrumentation and profiling crate (`burn-instrument`, `burn-instrument-macros`, and `burn-instrument-report`) used to annotate code blocks with `#[compute]`, monitor execution phases, capture execution trees, and generate performance and roofline analysis reports.  
Sources: [crates/burn-core/Cargo.toml:42-42]()

---

### ONNX Import Note

Burn's ONNX model import machinery does **not** live inside core crates. Instead, it is implemented in the **external** `burn-onnx` crate (`[README.md:57-57]()`), which handles:

- Parsing protocol buffers of ONNX files.  
- Translating ONNX opsets into `burn-ir` operations.  
- Running shape inference and dimension propagation.  
- Generating Rust code to instantiate native Burn modules representing the ONNX model graph.  

Hence, users and contributors should look to the separate repository for details on ONNX integration.

Sources: [README.md:57-57]()

---

### Removed Backends Note (NdArray & LibTorch)

The legacy `burn-ndarray` and `burn-tch` (LibTorch) backends have been removed. Users should migrate from NdArray to `burn-flex` (`Device::flex()`) and from LibTorch to CubeCL-based GPU backends (`cuda`, `rocm`, `metal`, `vulkan`, `webgpu`) or CPU backends (`cpu`, `flex`).

Sources: [README.md]()

---

## Natural Language to Code Entity Mapping

### Tensor Operation Lifecycle

This diagram maps the pathway of a high-level tensor API call through the system layers to backend execution.

```mermaid
graph TD
    UserCode["Tensor::add / other ops"] --> TensorApi["burn-tensor API (`Tensor<D, K>` methods)"]
    TensorApi --> Dispatch["burn-dispatch Runtime Dispatcher (`Dispatch`)"]
    Dispatch --> BackendImpl["Concrete Backend Implementation\n(CubeCL, Flex, Remote)"]

    subgraph "Natural Language Space"
    UserCode
    end

    subgraph "Code Entity Space"
    TensorApi
    Dispatch
    BackendImpl
    end
```

Sources: [crates/burn-dispatch/src/backend.rs:129-155]()

---

### Fusion Stream Execution Model

This diagram illustrates the flow of fusion trace management from operation queueing through context handling to fused kernel execution.

```mermaid
graph TD
    OpQueue["Operation Queue"] --> Context["Context / HandleContainer (burn-fusion)"]
    Context --> OperationConverter["OperationConverter"]
    OperationConverter --> FusedKernel["Fused Kernel Execution"]

    subgraph "Natural Language Space"
    OpQueue
    FusedKernel
    end

    subgraph "Code Entity Space"
    Context
    OperationConverter
    end
```

Sources: [crates/burn-fusion/src/stream/context.rs:1-25]()

---

## Jargon and Abbreviations

| Term             | Definition                                                        | Code Pointer                                  |
|------------------|-------------------------------------------------------------------|-----------------------------------------------|
| **AD**           | Autodiff (Automatic Differentiation). Tracking gradients and building computation graphs. | [crates/burn-tensor/Cargo.toml:60-60]()|
| **DType**        | Data Type (e.g., `F32`, `F16`, `I32`, `U8`, `Bool`).             | [crates/burn-ir/src/operation.rs:10-18]()     |
| **Rank**         | The number of dimensions in a tensor (const `D: usize`).          | [crates/burn/src/lib.rs]()        |
| **IR**           | Intermediate Representation. Backend-agnostic description of operations. | [crates/burn-core/Cargo.toml:93-93]()  |
| **DDP**          | Distributed Data Parallel. Strategy for multi-device training synchronization. | [crates/burn-backend/src/backend/ops/modules/base.rs]()     |
| **Burnpack**     | The native binary format for Burn model records (`burn-pack`).    | [crates/burn-core/Cargo.toml:60-60]()       |

Sources: [crates/burn-tensor/Cargo.toml:60-60](), [crates/burn-ir/src/operation.rs:10-18](), [crates/burn/src/lib.rs](), [crates/burn-core/Cargo.toml:93-93](), [crates/burn-backend/src/backend/ops/modules/base.rs](), [crates/burn-core/Cargo.toml:60-60]()

---

## Technical Definitions Table

| Term             | Implementation Detail                                               | Relevant Files                              |
|------------------|-------------------------------------------------------------------|---------------------------------------------|
| **Autotuning**   | Dynamic selection of optimal GPU kernels based on hardware and tensor shapes, primarily for CubeCL backends. | [crates/burn-core/Cargo.toml:104-110]() |
| **Kernel Fusion** | Combining element-wise, reduction, or other ops into a single GPU kernel via fusion traces resulting in faster runtime. | [crates/burn-core/Cargo.toml:118-126]() |
| **Learner**      | Training orchestrator managing training loops, optimizers, and metrics aggregation. | [crates/burn/src/lib.rs]()                         |
| **Record**       | Serializable state snapshot of a `Module` including weights and configs, handled via `burn-store`. | [crates/burn/src/lib.rs]()                         |
| **burn-pack**    | Standalone crate for native Burn model record binary format.       | [crates/burn-core/Cargo.toml:60-60]()       |
| **AutodiffBackend** | Decorator trait that wraps a backend to add automatic differentiation support. | [crates/burn-tensor/Cargo.toml:60-60]()   |

Sources: [crates/burn/src/lib.rs](), [crates/burn-core/Cargo.toml:104-110](), [crates/burn-core/Cargo.toml:118-126](), [crates/burn-core/Cargo.toml:60-60](), [crates/burn-tensor/Cargo.toml:60-60]()