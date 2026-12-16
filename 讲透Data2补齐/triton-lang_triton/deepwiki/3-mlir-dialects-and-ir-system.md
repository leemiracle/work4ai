<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 3 MLIR Dialects and IR System · fetched 2026-11-22 -->

# MLIR Dialects and IR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/Triton/IR/CMakeLists.txt](include/triton/Dialect/Triton/IR/CMakeLists.txt)
- [include/triton/Dialect/Triton/IR/Dialect.h](include/triton/Dialect/Triton/IR/Dialect.h)
- [include/triton/Dialect/Triton/IR/OpInterfaces.h](include/triton/Dialect/Triton/IR/OpInterfaces.h)
- [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td](include/triton/Dialect/Triton/IR/TritonOpInterfaces.td)
- [include/triton/Dialect/Triton/IR/TritonOps.td](include/triton/Dialect/Triton/IR/TritonOps.td)
- [include/triton/Dialect/Triton/IR/TritonTypeInterfaces.td](include/triton/Dialect/Triton/IR/TritonTypeInterfaces.td)
- [include/triton/Dialect/Triton/IR/TritonTypes.td](include/triton/Dialect/Triton/IR/TritonTypes.td)
- [include/triton/Dialect/Triton/IR/Types.h](include/triton/Dialect/Triton/IR/Types.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td](include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td)
- [include/triton/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt](include/triton/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUTypes.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUTypes.td)
- [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp](lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp)
- [lib/Dialect/Gluon/Transforms/Canonicalize.cpp](lib/Dialect/Gluon/Transforms/Canonicalize.cpp)
- [lib/Dialect/Triton/IR/OpInterfaces.cpp](lib/Dialect/Triton/IR/OpInterfaces.cpp)
- [lib/Dialect/Triton/IR/Ops.cpp](lib/Dialect/Triton/IR/Ops.cpp)
- [lib/Dialect/Triton/IR/Types.cpp](lib/Dialect/Triton/IR/Types.cpp)
- [lib/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt)
- [test/Triton/canonicalize.mlir](test/Triton/canonicalize.mlir)
- [test/Triton/invalid.mlir](test/Triton/invalid.mlir)
- [test/TritonNvidiaGPU/canonicalize.mlir](test/TritonNvidiaGPU/canonicalize.mlir)

</details>



This page provides an overview of the MLIR-based intermediate representation (IR) system used in Triton, including the dialect hierarchy, core operations, types, layout systems, and memory descriptors. 

As a parent page, this document keeps technical details high-level. For deep dives into specific topics, refer to the child pages:
- [Triton Dialect (TTIR)](#3.1) — Document the Triton dialect operations (`tt.*`) including load, store, dot, reduce, scan, tensor descriptors, and canonicalization passes.
- [TritonGPU Dialect and Layout System](#3.2) — Explain the TritonGPU dialect (`ttg.*`), its operations and types, and its role in GPU-specific transformations.
- [Layout Encoding Attributes](#3.3) — Detail various layout encoding attributes (`BlockedEncodingAttr`, `NvidiaMmaEncodingAttr`, `AMDMfmaEncodingAttr`, etc.).
- [LinearLayout System](#3.4) — Explain the `LinearLayout` abstraction as a canonical representation for layout conversions and utilities.
- [Memory Descriptors and Shared Memory Layouts](#3.5) — Document shared memory layout encodings (`SwizzledSharedEncodingAttr`, `NVMMASharedEncodingAttr`) and memory descriptors (`MemDescType`).
- [TritonNvidiaGPU Dialect and NVWS](#3.6) — Document the TritonNvidiaGPU dialect ops and attributes (`TMEM`, `TCGen5`, `mbarrier`, `CGA`) and NVIDIA warp-specialization.

---

## MLIR Dialect Hierarchy

Triton employs a layered dialect architecture where each dialect represents a progressively lower level of abstraction, moving from hardware-agnostic tensor computations down to hardware-specific LLVM intrinsics.

```mermaid
graph TB
    subgraph "HighLevelIR"
        TT["TritonDialect (tt.*)<br/>lib/Dialect/Triton/IR/Dialect.h"]
    end
    
    subgraph "GPUGenericIR"
        TTG["TritonGPUDialect (ttg.*)<br/>include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td"]
    end
    
    subgraph "VendorSpecificIR"
        TTNG["TritonNvidiaGPUDialect (ttng.*)<br/>include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td"]
    end
    
    subgraph "LowerIR"
        LLVM["LLVM_Dialect<br/>mlir/Dialect/LLVMIR/LLVMDialect.h"]
    end
    
    TT --> TTG
    TTG --> TTNG
    TTNG --> LLVM
```

**Figure 1: MLIR Dialect Hierarchy and Code Entities**

Sources: [include/triton/Dialect/Triton/IR/Dialect.h:1-25](), [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:1-56]()

### Triton Dialect (`tt.*`)

The Triton dialect (`triton::TritonDialect`) provides hardware-agnostic operations for tensor programming. Tensors at this stage are abstract multi-dimensional arrays with shape and element types. Key operations include memory access (`mlir::triton::LoadOp`, `mlir::triton::StoreOp`) [lib/Dialect/Triton/IR/Ops.cpp:84-166](), cast operations (`mlir::triton::BitcastOp`, `mlir::triton::IntToPtrOp`) [include/triton/Dialect/Triton/IR/TritonOps.td:33-82](), and compute primitives defined via interfaces like `DotOpInterface` [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:34-87]().

Sources: [lib/Dialect/Triton/IR/Ops.cpp:84-189](), [include/triton/Dialect/Triton/IR/TritonOps.td:33-206](), [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:34-87]()

### TritonGPU Dialect (`ttg.*`)

The TritonGPU dialect (`triton::gpu::TritonGPUDialect`) extends Triton operations by introducing **layout encodings** that dictate how tensor elements map across threads, warps, and Cooperative Thread Arrays (CTAs). It manages shared memory buffers via `MemDescType` and layout transitions via `convert_layout` [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:44-52]().

Sources: [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:44-52]()

---

## Core IR Concepts: Operations and Types

Triton operations and types are defined using MLIR TableGen (`.td`) files and implemented in C++. Operations carry traits such as `Pure`, `Elementwise`, and custom interfaces like `PredicatedOpInterface` and `AtomicOpInterface` [include/triton/Dialect/Triton/IR/TritonOps.td:27-43](), [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:130-188]().

```mermaid
graph LR
    Op["mlir::Operation"] --> Attrs["Attributes<br/>compile-time parameters"]
    Op --> Operands["Operands<br/>mlir::Value"]
    Op --> Results["Results<br/>mlir::Value"]
    Op --> Traits["Traits & Interfaces<br/>DotOpInterface, Pure"]
```

**Figure 2: Operation Structure**

Sources: [include/triton/Dialect/Triton/IR/TritonOps.td:27-53](), [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:34-87]()

### Key Triton Types

- **`PointerType` (`!tt.ptr`)**: Represents pointers pointing to scalar integer or floating-point types within specific address spaces (global, shared, descriptor) [include/triton/Dialect/Triton/IR/TritonTypes.td:54-81](), [lib/Dialect/Triton/IR/Types.cpp:116-122]().
- **`TensorDescType` (`!tt.tensordesc`)**: A portable abstraction for TMA (Tensor Memory Accelerator) descriptors, wrapping block shape and element types [include/triton/Dialect/Triton/IR/TritonTypes.td:107-167]().

Sources: [include/triton/Dialect/Triton/IR/TritonTypes.td:54-167](), [lib/Dialect/Triton/IR/Types.cpp:116-122]()

---

## Layout and Memory Descriptor Systems

Triton bridges logical tensor operations and physical hardware execution using layout encodings and memory descriptors.

- **Layout Encodings**: Attributes attached to `RankedTensorType` that specify how elements are distributed across threads and registers (e.g., `BlockedEncodingAttr`, `NvidiaMmaEncodingAttr`) [include/triton/Dialect/Triton/IR/Dialect.h:72-148]().
- **LinearLayout**: A uniform abstraction representing layout mappings as linear combinations of bits [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:22-34]().
- **Memory Descriptors (`MemDescType`)**: Used in TritonGPU to describe shared memory (`shared_memory`) or tensor memory (`tensor_memory`) allocations with precise swizzling and layout rules [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:47-49]().

Sources: [include/triton/Dialect/Triton/IR/Dialect.h:72-148](), [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:22-34](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:47-49]()

---

## Summary of Child Topics

For detailed technical documentation, please proceed to the respective child pages:
- **Triton Dialect (TTIR)**: See [Triton Dialect (TTIR)](#3.1)
- **TritonGPU Dialect**: See [TritonGPU Dialect and Layout System](#3.2)
- **Layout Encodings**: See [Layout Encoding Attributes](#3.3)
- **LinearLayout System**: See [LinearLayout System](#3.4)
- **Memory Descriptors**: See [Memory Descriptors and Shared Memory Layouts](#3.5)
- **NVIDIA GPU Backend Dialect**: See [TritonNvidiaGPU Dialect and NVWS](#3.6)

Sources: [include/triton/Dialect/Triton/IR/Dialect.h:1-25](), [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40]()

---

