<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 5 Backend Compilation and Code Generation · fetched 2026-11-22 -->

# Backend Compilation and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h](include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt](lib/Conversion/TritonGPUToLLVM/CMakeLists.txt)
- [lib/Conversion/TritonGPUToLLVM/CanonicalizeLLVMIR.cpp](lib/Conversion/TritonGPUToLLVM/CanonicalizeLLVMIR.cpp)
- [lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp](lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp)

</details>



## Purpose and Scope

This page describes the backend compilation stage where optimized TritonGPU IR (TTGIR) is lowered to LLVM IR and subsequently to target-specific machine code (PTX for NVIDIA, AMDGCN for AMD). This corresponds to Stage 4 (TTGIR → LLVM) and Stage 5 (Code Generation) in the project pipeline.

The backend compilation process transforms high-level tensor operations with GPU-specific layout information into efficient LLVM IR that can be compiled to native GPU instructions. This stage is responsible for:
- Converting TTGIR operations to LLVM dialect operations.
- Generating inline PTX/AMDGCN assembly for specialized instructions.
- Mapping distributed tensor layouts to register-level code using `LinearLayout` abstractions.
- Handling memory operations (loads, stores, shared memory access).
- Lowering matrix multiplication operations to hardware MMA instructions.

For details on specific operation lowering patterns, see:
- [TritonGPU to LLVM Lowering Framework](#5.1)
- [Memory Operations Lowering](#5.2)
- [Layout Conversion Lowering](#5.3)
- [Reduction and Scan Operations Lowering](#5.4)
- [MMA and Dot Operation Lowering](#5.5)
- [NVIDIA CUDA Backend](#5.6)
- [AMD HIP Backend](#5.7)

## Backend Compilation Architecture

The backend compilation system is built on MLIR's conversion infrastructure with hardware-specific customization points. The project utilizes `ConversionPatternRewriter` and `LLVMTypeConverter` to transition from Triton dialects to LLVM.

### System Flow to Code Entity Map

The following diagram maps high-level compilation steps to the specific C++ classes and files that implement them.

```mermaid
graph TB
    subgraph "Input: Optimized TTGIR"
        A["triton::gpu::ConvertLayoutOp"]
        B["triton::LoadOp / StoreOp"]
        C["triton::DotOp"]
    end
    
    subgraph "Conversion Framework [lib/Conversion/TritonGPUToLLVM]"
        E["TritonGPUToLLVMTypeConverter"]
        F["ConvertOpToLLVMPattern"]
        G["TargetInfoBase"]
        H["TritonLLVMOpBuilder"]
    end
    
    subgraph "Lowering Patterns"
        I["LoadOpConversion"]
        J["ConvertLayoutOpConversion"]
        K["LocalAllocOpConversion"]
    end
    
    subgraph "LLVM Dialect IR"
        M["LLVM::LoadOp / LLVM::StoreOp"]
        N["LLVM::InlineAsmOp"]
        O["LLVM::LLVMFuncOp"]
    end
    
    A --> J
    B --> I
    C --> F
    
    I --> H
    J --> G
    K --> E
    
    H --> M
    H --> N
    G --> O
```
Sources: [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt:1-44](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp:108-115]()

## Type Conversion System

The `TritonGPUToLLVMTypeConverter` transforms TritonGPU types into LLVM-compatible types. Tensor types are converted into structures containing individual register values.

```mermaid
graph LR
    subgraph "Triton Dialect Space"
        A["RankedTensorType (#blocked)"]
        B["triton::PointerType"]
        C["triton::gpu::MemDescType (#shared)"]
    end
    
    subgraph "LLVM Dialect Space"
        D["LLVM::LLVMStructType (scalars)"]
        E["LLVM::LLVMPointerType"]
        F["SharedMemoryObject (Struct)"]
    end
    
    A -->|"unpackUniqueTensorElements"| D
    B -->|"convertType"| E
    C -->|"getStructFromSharedMemoryObject"| F
```

Tensors with distributed layouts are unpacked into individual scalar values, one per register held by the thread. For a tensor where each thread holds multiple elements, the converted type is an `LLVM::LLVMStructType` containing those elements. Memory descriptors for shared memory are converted to `SharedMemoryObject` structures containing a base pointer and dimension offsets.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp:115-115]()

## Target Abstraction: TargetInfoBase

The `TargetInfoBase` interface provides hardware-specific operations, allowing lowering patterns to remain largely target-independent. Backends implement this interface (e.g., `NVIDIA::TargetInfo`) to provide architecture-specific logic.

| Feature | `TargetInfoBase` Method | Purpose |
|---------|-------------------------|---------|
| **Shared Memory** | `loadDShared()` / `storeDShared()` | Generates shared memory access (e.g., `ld.shared`) |
| **Barrier** | `barrier()` | Emits threadblock-level synchronization |
| **Matrix Core** | `supportLdMatrix()` / `supportStMatrix()` | Queries hardware support for specialized matrix instructions |
| **Warp Sync** | `warpSync()` | Emits warp-level synchronization |

Sources: [include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h:4-6](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:4-6]()

## Key Utility Functions and Data Structures

### TritonLLVMOpBuilder
A helper struct providing shortcuts for creating common LLVM operations like `add`, `sub`, `shl`, and `bitcast` while maintaining project-specific location and builder context.
Sources: [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt:24-24]()

### Index Computation with LinearLayout
The backend uses `LinearLayout` to map logical tensor coordinates to physical register and thread locations. The utility `matrixVectorProd` performs the underlying linear transformation required for layout mapping.
Sources: [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt:24-24]()

### SharedMemoryObject
`SharedMemoryObject` encapsulates shared memory accesses. It tracks the base pointer (address space 3) and dimension offsets. It is often created during `LocalAllocOp` lowering.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp:70-79]()

## Operation Lowering Overview

### Memory Operations
- **Global Memory**: `triton::LoadOp` and `triton::StoreOp` are lowered to global load/store instructions. The `LoadOpConversion` handles vectorization sizes, masking, and cache policies.
- **Shared Memory**: `triton::gpu::LocalAllocOp` allocates shared memory, while `LocalLoadOp` and `LocalStoreOp` handle data movement.
- **Cache Policies**: NVIDIA-specific lowering supports `createpolicy.fractional.L2` for fine-grained cache control.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:31-34](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:54-59]()

### Layout Conversions
- **`triton::gpu::ConvertLayoutOp`**: Transforms data between different distributed layouts. The lowering framework chooses between:
    - `transferWithinThread`: Simple register reordering.
    - `transferWithinWarp`: Using warp shuffles.
    - `transferSwizzlingLocalMem`: Using shared memory for complex exchanges.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:26-29]()

### Compute Operations
- **Matrix Multiply**: `triton::DotOp` is lowered via `convertFMADot` for basic FMA-based multiplication [lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp:50-57]() or specialized MMA patterns for Tensor Cores.
- **Reductions**: `triton::ReduceOp` uses multi-stage tree-based algorithms across threads and warps.
Sources: [lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp:50-57](), [include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h:67-70]()

---

