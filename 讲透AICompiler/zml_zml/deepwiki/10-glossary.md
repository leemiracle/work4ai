<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 10 Glossary · fetched 2026-11-17 -->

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