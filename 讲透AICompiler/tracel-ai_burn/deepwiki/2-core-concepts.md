<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 2 Core Concepts · fetched 2026-11-17 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [burn-book/src/SUMMARY.md](burn-book/src/SUMMARY.md)
- [burn-book/src/building-blocks/record.md](burn-book/src/building-blocks/record.md)
- [burn-book/src/building-blocks/tensor.md](burn-book/src/building-blocks/tensor.md)
- [burn-book/src/examples.md](burn-book/src/examples.md)
- [burn-book/src/overview.md](burn-book/src/overview.md)
- [contributor-book/src/overview.md](contributor-book/src/overview.md)
- [crates/burn-core/src/config.rs](crates/burn-core/src/config.rs)
- [crates/burn-tensor/src/tensor/api/base.rs](crates/burn-tensor/src/tensor/api/base.rs)
- [crates/burn-tensor/src/tensor/api/bool.rs](crates/burn-tensor/src/tensor/api/bool.rs)
- [crates/burn-tensor/src/tensor/api/check.rs](crates/burn-tensor/src/tensor/api/check.rs)
- [crates/burn-tensor/src/tensor/api/float.rs](crates/burn-tensor/src/tensor/api/float.rs)
- [crates/burn-tensor/src/tensor/api/int.rs](crates/burn-tensor/src/tensor/api/int.rs)
- [crates/burn-tensor/src/tensor/api/numeric.rs](crates/burn-tensor/src/tensor/api/numeric.rs)
- [crates/burn-tensor/src/tensor/api/orderable.rs](crates/burn-tensor/src/tensor/api/orderable.rs)
- [examples/guide/README.md](examples/guide/README.md)

</details>



This page introduces the fundamental abstractions and patterns used throughout Burn: `Tensor`, `TensorData`, `Backend`, `Module`, `Autodiff`, the Intermediate Representation (IR), and specialized math operation libraries. Each abstraction is described at a high level with links to child pages for comprehensive details.

Detailed coverage of each concept is provided in the child pages:

- [Tensor API](#2.1) — Comprehensive coverage of the `Tensor` type [crates/burn-tensor/src/tensor/api/base.rs:31-82](), its generic parameters (rank `D`, `TensorKind` `K`), creation methods, operations, ownership model, and the `TensorCheck` validation system [crates/burn-tensor/src/tensor/api/check.rs:36-39]().
- [Tensor Data and Storage](#2.2) — Internal tensor data representation, `TensorData` type, `DType` system, quantization primitives, and zero-copy loading mechanisms. Covers shape/slice utilities.
- [Backend System](#2.3) — The `Backend` trait architecture (`burn-backend` crate), how backends implement tensor operations, the `DeviceOps` trait, memory pools, and the decorator pattern for composing backend capabilities.
- [Module System](#2.4) — The `Module` derive macro, parameter management with `Param` vs `Tensor`, visitor/mapper patterns, persistence with `Records`, and the `Config` derive macro. Also covers LoRA adapters, reparameterization, and module quantization.
- [Automatic Differentiation](#2.5) — How the `Autodiff` backend tracks operations, builds computation graphs, computes gradients during backward passes, and manages memory with checkpointing strategies.
- [Intermediate Representation](#2.6) — The Burn IR system (`burn-ir` crate) for representing operations backend-agnostically. Covers operation types, tensor handles, and how fusion and router backends consume the IR. Also mentions `burn-capture`.
- [Linalg, Signal, and Einsum Operations](#2.7) — Specialized math op crates: `burn-linalg` (decompositions, solvers), `burn-signal` (FFT/signal processing), and `burn-einsum` (einstein summation), including how they layer on top of the Tensor API.

---

## Abstraction Composition

Burn’s architecture revolves around composable abstractions that interoperate seamlessly. The core entities include `Tensor`, `Device`, `Backend`, `Module`, and runtime decorators like `Autodiff` and `Fusion`. These are orchestrated in user code through procedural macros and runtime device dispatch.

Title: Core Abstraction Flow
```mermaid
graph TD
    UserCode["UserCode"]
    ModuleMacro["#[derive(Module)]"]
    ConfigMacro["#[derive(Config)]"]
    TensorStruct["Tensor<const D: usize, K>"]
    DeviceStruct["Device"]
    BackendTrait["Backend"]
    AutodiffStruct["Autodiff<B>"]
    FusionStruct["Fusion<B>"]
    CubeBackend["CubeCL Backend"]
    LearnerStruct["Learner"]
    TrainStepTrait["TrainStep"]

    UserCode --> ModuleMacro
    UserCode --> ConfigMacro
    ModuleMacro -- "defines parameters with" --> TensorStruct
    TensorStruct -- "associated with" --> DeviceStruct
    DeviceStruct -- "dispatches to" --> BackendTrait
    BackendTrait -- "wrapped by" --> AutodiffStruct
    BackendTrait -- "wrapped by" --> FusionStruct
    CubeBackend -- "implements" --> BackendTrait
    LearnerStruct -- "executes" --> TrainStepTrait
    TrainStepTrait -- "implemented by" --> ModuleMacro
```

This diagram bridges natural language roles to concrete code entities. User-defined modules and configurations rely on the `Tensor` API (`crates/burn-tensor/src/tensor/api/base.rs`), which runs operations dispatched at runtime to a selected `Device` [burn-book/src/basic-workflow/model.md:97-101](). Each `Device` uses a specific backend implementation conforming to the `Backend` trait [burn-book/src/building-blocks/backend.md:3-5](). For additional capabilities like automatic differentiation and kernel fusion, the backend can be dynamically decorated by `Autodiff` or `Fusion` wrappers [burn-book/src/building-blocks/backend.md:118-131]().

Sources: [burn-book/src/basic-workflow/model.md:97-101](), [burn-book/src/building-blocks/backend.md:3-5](), [burn-book/src/building-blocks/backend.md:118-131](), [crates/burn-tensor/src/tensor/api/base.rs:76-82]()

---

## Tensor API

`Tensor<const D: usize, K = Float>` is the central multidimensional array type in Burn, generic over rank `D` and tensor kind `K` (`Float`, `Int`, `Bool`) [burn-book/src/getting-started.md:124-128](), [crates/burn-tensor/src/tensor/api/base.rs:76-82](). Tensors do not carry a compile-time generic for backend; they execute via runtime device dispatch (`Device`) [burn-book/src/building-blocks/backend.md:3-5]().

Tensors are created via constructors like `Tensor::from_data` and `Tensor::ones_like` [burn-book/src/getting-started.md:85-86](). They support a rich set of numeric operations (`crates/burn-tensor/src/tensor/api/numeric.rs`) [crates/burn-tensor/src/tensor/api/numeric.rs:14-17](), activation functions (`crates/burn-tensor/src/tensor/api/float.rs`) [crates/burn-tensor/src/tensor/api/float.rs:37-37](), signal processing transforms, and linear algebra modules. Operations consume input tensors for in-place optimization, requiring explicit cloning for reuse [burn-book/src/basic-workflow/training.md:25-29](). Shape checks and consistency validations are ensured by the `TensorCheck` system [crates/burn-tensor/src/tensor/api/check.rs:36-39]().

Title: Tensor API and Validation Architecture
```mermaid
graph TD
    TensorStruct["Tensor<D, K>"]
    NumericTrait["Numeric"]
    TensorCheckStruct["TensorCheck"]
    BridgeTensorStruct["BridgeTensor"]
    BasicOpsTrait["BasicOps"]

    TensorStruct --> NumericTrait
    NumericTrait --> TensorCheckStruct
    TensorCheckStruct --> BridgeTensorStruct
    BridgeTensorStruct --> BasicOpsTrait
```

For details, see [Tensor API](#2.1).

Sources: [burn-book/src/getting-started.md:124-128](), [burn-book/src/building-blocks/backend.md:3-5](), [burn-book/src/getting-started.md:85-86](), [burn-book/src/basic-workflow/training.md:25-29](), [crates/burn-tensor/src/tensor/api/base.rs:76-82](), [crates/burn-tensor/src/tensor/api/numeric.rs:14-17](), [crates/burn-tensor/src/tensor/api/float.rs:37-37](), [crates/burn-tensor/src/tensor/api/check.rs:36-39]()

---

## Tensor Data and Storage

The underlying numeric data of tensors is managed by the `TensorData` type, which contains the shape, `DType` information, and a byte buffer holding the tensor’s raw elements [burn-book/src/basic-workflow/data.md:74-75](). This representation decouples the tensor API from the actual storage, allowing for flexible backend implementations and zero-copy loading strategies.

Burn supports a rich `DType` system covering standard floating-point and integer types, as well as quantization primitives to optimize for efficient storage and computation across diverse hardware. Advanced storage features include zero-copy loading for datasets or model parameters, enabling memory mapping and minimal copying when loading models from disk [burn-book/src/building-blocks/record.md:10-18]().

For details, see [Tensor Data and Storage](#2.2).

Sources: [burn-book/src/basic-workflow/data.md:74-75](), [burn-book/src/building-blocks/record.md:10-18]()

---

## Backend System

Burn’s `Backend` trait architecture (`burn-backend` crate) centralizes hardware-specific tensor operation implementations. The `Backend` abstracts over kernel executions, memory allocation, and device capabilities [burn-book/src/building-blocks/backend.md:3-5]().

Each backend implements the `DeviceOps` trait, defining primitive operations for various tensor kinds and ranks. Backends can maintain internal memory pools and device-specific context for performance. Functionalities can be composed dynamically using the decorator pattern, where capabilities like automatic differentiation (`Autodiff`) and kernel fusion (`Fusion`) wrap an existing `Backend`, intercept operations, and augment execution behavior transparently [burn-book/src/building-blocks/backend.md:118-131]().

For details, see [Backend System](#2.3).

Sources: [burn-book/src/building-blocks/backend.md:3-5](), [burn-book/src/building-blocks/backend.md:118-131]()

---

## Module System

Neural network layers and models are defined as Rust structs annotated with the `#[derive(Module)]` macro [burn-book/src/basic-workflow/model.md:39-41](). This macro transforms the struct into a parameter container, supporting parameter initialization, state visiting, and device transfer.

Parameters inside modules are represented as `Param<Tensor<D>>` to distinguish trainable parameters from fixed constants. Parameters carry unique IDs to aid in optimizations and are serializable to/from persistent storage using `Records` [burn-book/src/building-blocks/record.md:23-30](). Hyperparameters and configuration data are managed by the `#[derive(Config)]` macro, which generates builders and validation code for flexible model instantiation [burn-book/src/basic-workflow/training.md:73-73]().

For details, see [Module System](#2.4).

Sources: [burn-book/src/basic-workflow/model.md:39-41](), [burn-book/src/basic-workflow/training.md:73-73](), [burn-book/src/building-blocks/record.md:23-30]()

---

## Automatic Differentiation

The `Autodiff` backend decorator intercepts tensor operations to build a computation graph during forward passes, recording metadata about operations and dependencies [burn-book/src/building-blocks/autodiff.md:3-5]().

During backward passes, it computes gradients by traversing the graph, using first-order differentiation only [burn-book/src/building-blocks/autodiff.md:135-136](). Memory management uses checkpointing strategies to balance computational cost with memory usage. `Autodiff` integrates seamlessly with any base backend by wrapping its operations and can be toggled independently per device context [burn-book/src/building-blocks/backend.md:118-131]().

For details, see [Automatic Differentiation](#2.5).

Sources: [burn-book/src/building-blocks/autodiff.md:3-5](), [burn-book/src/building-blocks/autodiff.md:135-136](), [burn-book/src/building-blocks/backend.md:118-131]()

---

## Intermediate Representation

The Burn Intermediate Representation (IR) system, implemented in the `burn-ir` crate, models tensor operations and computation graphs in a backend-agnostically way. It defines operation types, tensor handles, and metadata, facilitating graph-level optimizations, analysis, and kernel fusion.

Backends like `Fusion` and `Router` consume the IR to optimize execution or route operations dynamically. The IR supports operation capture via the `burn-capture` crate, enabling tracing and caching of executed kernels [crates/burn-tensor/src/tensor/api/base.rs:157-160]().

For details, see [Intermediate Representation](#2.6).

Sources: [crates/burn-tensor/src/tensor/api/base.rs:157-160]()

---

## Linalg, Signal, and Einsum Operations

Specialized math operation libraries extend the core Tensor API with advanced mathematical capabilities across separate crates:
- `burn-linalg`: Matrix decompositions, linear solvers, and advanced matrix operations.
- `burn-signal`: Fast Fourier Transforms (FFT) and signal processing utilities.
- `burn-einsum`: Einstein summation notation for complex tensor contractions.

These modules layer directly on top of the core `Tensor` API and backend dispatch system.

For details, see [Linalg, Signal, and Einsum Operations](#2.7).

Sources: []()

---

