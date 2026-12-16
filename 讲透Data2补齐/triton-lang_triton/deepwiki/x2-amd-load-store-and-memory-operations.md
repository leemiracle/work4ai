<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page AMD Load/Store and Memory Operations · fetched 2026-11-22 -->

# AMD Load/Store and Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/IR/Traits.h](include/triton/Dialect/TritonGPU/IR/Traits.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrBase.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrBase.td)
- [lib/Dialect/TritonGPU/IR/Traits.cpp](lib/Dialect/TritonGPU/IR/Traits.cpp)
- [test/Conversion/amd/amdgpu_membar.mlir](test/Conversion/amd/amdgpu_membar.mlir)
- [test/Conversion/amd/async-ops-alias-scopes.mlir](test/Conversion/amd/async-ops-alias-scopes.mlir)
- [test/Conversion/amd/async_ops_to_llvm.mlir](test/Conversion/amd/async_ops_to_llvm.mlir)
- [test/Conversion/amd/async_ops_to_llvm_invalid.mlir](test/Conversion/amd/async_ops_to_llvm_invalid.mlir)
- [test/Conversion/amd/buffer_load_store.mlir](test/Conversion/amd/buffer_load_store.mlir)
- [test/Conversion/amd/buffer_load_to_local_to_llvm.mlir](test/Conversion/amd/buffer_load_to_local_to_llvm.mlir)
- [test/Conversion/amd/in_thread_transpose.mlir](test/Conversion/amd/in_thread_transpose.mlir)
- [test/Conversion/amd/invalid_async_ops_to_lllvm.mlir](test/Conversion/amd/invalid_async_ops_to_lllvm.mlir)
- [test/Conversion/amd/invalid_concat_op.mlir](test/Conversion/amd/invalid_concat_op.mlir)
- [test/Conversion/amd/invalid_extractslice_to_llvm.mlir](test/Conversion/amd/invalid_extractslice_to_llvm.mlir)
- [test/TritonGPU/amd/amd-canonicalize-extract-slice.mlir](test/TritonGPU/amd/amd-canonicalize-extract-slice.mlir)
- [test/TritonGPU/amd/amd-coalesce-async-copy.mlir](test/TritonGPU/amd/amd-coalesce-async-copy.mlir)
- [test/TritonGPU/amd/amd-concat-op.mlir](test/TritonGPU/amd/amd-concat-op.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-small-tensor.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-small-tensor.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops.mlir](test/TritonGPU/amd/amd-convert-buffer-ops.mlir)
- [test/TritonGPU/amd/amd-extractslice-op.mlir](test/TritonGPU/amd/amd-extractslice-op.mlir)
- [test/TritonGPU/amd/amd-pipeline-shared-layout-async-copy-gfx9.mlir](test/TritonGPU/amd/amd-pipeline-shared-layout-async-copy-gfx9.mlir)
- [test/TritonGPU/amd/amd-update-async-wait-count-without-token.mlir](test/TritonGPU/amd/amd-update-async-wait-count-without-token.mlir)
- [test/TritonGPU/amd/amd-update-async-wait-count.mlir](test/TritonGPU/amd/amd-update-async-wait-count.mlir)
- [test/TritonGPU/amd/in-thread-transpose.mlir](test/TritonGPU/amd/in-thread-transpose.mlir)
- [third_party/amd/include/TritonAMDGPUToLLVM/MembarUtility.h](third_party/amd/include/TritonAMDGPUToLLVM/MembarUtility.h)
- [third_party/amd/include/TritonAMDGPUToLLVM/PatternTritonAMDGPUToLLVM.h](third_party/amd/include/TritonAMDGPUToLLVM/PatternTritonAMDGPUToLLVM.h)
- [third_party/amd/include/Utils/Utility.h](third_party/amd/include/Utils/Utility.h)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUDialectToLLVM/CMakeLists.txt)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/TritonAMDGPUToLLVMPatterns.cpp](third_party/amd/lib/TritonAMDGPUDialectToLLVM/TritonAMDGPUToLLVMPatterns.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h](third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/HistogramOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/HistogramOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp](third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp](third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/InThreadTranspose.cpp](third_party/amd/lib/TritonAMDGPUTransforms/InThreadTranspose.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp](third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp)
- [third_party/amd/python/test/conftest.py](third_party/amd/python/test/conftest.py)
- [third_party/amd/python/test/test_extract_slice_concat_op.py](third_party/amd/python/test/test_extract_slice_concat_op.py)
- [third_party/amd/test/lib/Analysis/TestAMDGPUMembar.cpp](third_party/amd/test/lib/Analysis/TestAMDGPUMembar.cpp)

</details>



This page documents the AMD-specific implementation of memory load and store operations during the LLVM lowering phase. It covers regular pointer-based memory operations, AMD buffer operations using resource descriptors, direct-to-LDS (Local Data Share) optimizations, and the specialized Tensor Data Mover (TDM) system for GFX1250.

For NVIDIA-specific memory operations, see [5.6.2](). For general memory operation lowering framework, see [5.2](). For AMD-specific shuffle and warp operations, see [5.7.3]().

## Overview

AMD memory operations in Triton are lowered through several specialized patterns in the `TritonAMDGPUToLLVM` conversion pass. The implementation handles:

- **Standard loads/stores**: Pointer-based global memory access with predication and cache modifiers [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:536-637]().
- **Buffer operations**: AMD-specific resource descriptor-based memory operations providing better bounds checking [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:639-721]().
- **Direct-to-LDS**: Hardware-accelerated transfers directly from global memory to Local Data Share (shared memory) bypassing registers [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:723-878]().
- **Tensor Data Mover (TDM)**: Specialized asynchronous copy system for GFX1250 that uses multi-dimensional descriptors for high-performance memory movement [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:1-130]().

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:1-50](), [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:1-130]()

## Memory Operation Architecture

```mermaid
graph TB
    subgraph "Triton IR / AMD Dialect"
        A["tt.load"]
        B["amdg.buffer_load"]
        C["amdg.async_tdm_copy_global_to_local"]
        D["ttg.async_copy_global_to_local"]
        P["amdg.buffer_load_to_local"]
        Q["amdg.extract_slice"]
        R["amdg.concat"]
    end
    
    subgraph "Conversion Patterns"
        E["LoadOpConversion"]
        F["BufferLoadOpConversion"]
        G["TDMUtility / AsyncTDMConversion"]
        H["AsyncCopyGlobalToLocalOpConversion"]
        S["BufferLoadToLocalOpConversion"]
        T["ExtractSliceOpConversion"]
        U["ConcatOpConversion"]
    end
    
    subgraph "Helper Components"
        I["LoadStoreConversionBase"]
        J["DirectToLdsLoadConversionBase"]
        K["BufferOpsEmitter"]
    end
    
    subgraph "LLVM Operations"
        L["llLoad / llStore"]
        M["rocdl.raw.ptr.buffer.load"]
        N["llvm.amdgcn.tensor.load.to.lds"]
        O["rocdl.raw.ptr.buffer.load.async.lds"]
        V["llvm.extractvalue"]
        W["llvm.insertvalue"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    P --> S
    Q --> T
    R --> U
    
    E --> I
    F --> I
    F --> K
    G --> N
    H --> J
    S --> K
    S --> O
    
    E --> L
    F --> M
    H --> O
    T --> V
    U --> W
    
    style A fill:#e1f5ff
    style B fill:#e1f5ff
    style C fill:#e1f5ff
    style D fill:#e1f5ff
    style P fill:#e1f5ff
    style Q fill:#e1f5ff
    style R fill:#e1f5ff
    style L fill:#ffe1e1
    style M fill:#ffe1e1
    style N fill:#ffe1e1
    style O fill:#ffe1e1
    style V fill:#ffe1e1
    style W fill:#ffe1e1
```

**Diagram: AMD Memory Operation Lowering Pipeline**

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:536-877](), [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:1-130](), [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp:1-98](), [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp:1-100]()

## Tensor Data Mover (TDM) Operations

TDM is a feature introduced for GFX1250 that allows asynchronous, multi-dimensional tensor transfers between global memory and LDS.

### TDM Descriptors
TDM uses complex descriptors composed of multiple 32-bit words (SGPRs). These descriptors are handled as flat structs in MLIR and unpacked into vector groups for LLVM intrinsics.
- **1D-2D Descriptors**: 2 vector groups (`<4 x i32>` and `<8 x i32>`) [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:18-20]().
- **3D-5D Descriptors**: 4 vector groups (additional `<4 x i32>` groups) [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:19-20]().

### TDM Lowering Logic
The `TDMUtility` handles the generation of TDM instructions. Key functions include:
- `createTDMDescriptor`: Builds the base descriptor from tensor metadata (shape, strides, padding) [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:63-69]().
- `updateTensorDescriptor`: Implements `amdg.update_tensor_descriptor` by incrementally bumping `global_addr` or overwriting bounds [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:52-57]().
- `emitTDMLoadStore`: Emits the actual `llvm.amdgcn.tensor.load.to.lds` or `llvm.amdgcn.tensor.store.from.lds` intrinsics [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:110-120]().

### TDM Warp Distribution
To maximize throughput, TDM requires aligning warps to LDS partitions. `distributeTDMWarpsAlignToPartition` computes a warp distribution that ensures each warp's chunk stays within a single partition piece [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:81-130]().

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:52-130](), [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:52-120]()

## AMD Buffer Operations

AMD buffer operations are a key optimization for global memory access, especially for small tensors or when `tt.pointer_range` is 32-bit. The `ConvertToBufferOps` pass [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:38-39]() identifies `tt.load` and `tt.store` operations that can be converted to `amdg.buffer_load` and `amdg.buffer_store` operations.

### Resource Descriptors
AMD buffer operations use resource descriptors (4x32-bit SGPR values) that encode base pointer, stride, and bounds information. This provides hardware-enforced bounds checking [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:37-109](). The `BufferEmitter::createResourceDescriptor` function constructs this descriptor. For RDNA architectures (RDNA2, RDNA3, RDNA4, GFX1250), specific flags are set, including a reserved bit and an out-of-bounds select field [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:71-77]().

### Conversion Criteria
An `addptr` operation can be converted to a buffer operation if:
1. The pointer is uniform (splatted) and the offset addition is non-uniform [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:141-149]().
2. The offset is 32-bit or 64-bit [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:153-159]().
3. The base pointer has a `tt.pointer_range=32` attribute, or a range analysis confirms the byte offset is smaller than 2GB [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:161-170](). The `isByteOffsetSmallerThan2GB` function performs this check by analyzing the value range of the element index and the element type's bit width [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:58-109]().

If the offset is 64-bit but the byte offset is within 2GB, it is truncated to 32-bit using `arith.trunci` [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:178-181]().

**BufferLoadOpConversion Implementation:**
1. Create resource descriptor from base pointer and stride via `BufferOpsEmitter` [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h]().
2. Unpack offset elements for each thread.
3. Vectorize based on contiguity and optional contiguity hint.
4. Emit `rocdl.raw_ptr_buffer_load` intrinsics [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:111-128]().

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:639-721](), [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h](), [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:38-181](), [test/TritonGPU/amd/amd-convert-buffer-ops.mlir:1-101](), [test/TritonGPU/amd/amd-convert-buffer-ops-small-tensor.mlir:1-106]()

## Direct-to-LDS Operations

Direct-to-LDS allows memory loads to write directly to shared memory without using VGPRs for intermediate storage.

### Architecture Support and Scattering
| Architecture | Scattering Support | Supported Bit Widths |
|--------------|-------------------|---------------------|
| GFX9 (CDNA1) | No | Warp-coalesced only |
| CDNA3 | No | 32 |
| CDNA4 | No | 128, 32 |
| GFX1250 | Yes | 128, 64, 32 |

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:640-698](), [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.h:107-119]()

### Async Copy Lowering
The `AsyncCopyGlobalToLocalOpConversion` pattern manages these transfers. For non-scattering architectures (CDNA3), it uses `shuffleIdx` to redistribute source pointers among lanes to ensure coalesced writes despite swizzled LDS layouts [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:723-878]().

The `amdg.buffer_load_to_local` operation is specifically designed for direct-to-LDS buffer loads. It is lowered to `rocdl.raw.ptr.buffer.load.async.lds` intrinsics [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:131-153](). The `CoalesceAsyncCopy` pass [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp:20-22]() ensures that these writes are coalesced by adjusting the layout of the source, mask, and other operands. It determines the optimal `loadContig` (number of contiguous elements per thread) based on axis analysis, layout contiguity, and supported vector sizes for direct-to-LDS loads [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp:60-98]().

```mermaid
graph LR
    A["ttg.async_copy_global_to_local"] --> B["Compute Vectorization"]
    A["amdg.buffer_load_to_local"] --> B
    B --> C{"Is GFX1250?"}
    C -->|Yes| D["Direct LDS with Scattering"]
    C -->|No| E["Swizzle src pointers via shuffleIdx"]
    D --> F["rocdl.raw.ptr.buffer.load.async.lds"]
    E --> F
```

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:723-878](), [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:440-512](), [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:131-153](), [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp:20-147](), [test/Conversion/amd/buffer_load_to_local_to_llvm.mlir:1-102]()

## Memory Synchronization and Fences

### Fence Emission
The `emitFence` function generates `LLVM::FenceOp` based on the requested `MemSemantic` and `MemSyncScope`. It maps Triton scopes to AMD-specific strings:
- `MemSyncScope::GPU` -> `"agent"` [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:38]().
- `MemSyncScope::CTA` -> `"workgroup"` [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:40]().

### Atomic Operation Ordering
For buffer-atomic instructions, fences are emitted pre- or post-atomic based on release/acquire semantics:
- **Acquire (Agent)**: `s_waitcnt vmcnt(0)` followed by `buffer_inv sc1=1` to invalidate L1/L2 caches [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:109-117]().
- **Release (Agent)**: `buffer_wbl2 sc1=1` followed by `s_waitcnt vmcnt(0)` to ensure dirty lines are written back [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:130-141]().

### Async Wait Count Update
The `UpdateAsyncWaitCount` pass [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:51-52]() computes the number of outstanding async intrinsics that must be waited on for each `ttg.async_wait` operation.
- For waits with `AsyncToken` operands, it walks the def-use chains to sum the number of async intrinsics, taking the minimum count across possible paths [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:20-26]().
- For waits without tokens, it scans backward to find `num` `ttg.async_commit_group` operations and computes the total outstanding async intrinsics [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:26-33]().
- The number of async copy instructions is determined by `getNumberOfAsyncCopyInstructions`, considering global and shared memory layouts, contiguity, mask alignment, and target features [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:56-122]().
- On GFX9, it counts direct-to-LDS instructions, ignoring loads to registers [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:34-37]().
- On GFX1250, it counts (multicast) `async_load` and `async_store` operations [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:38-40]().

The `membarFilter` utility [third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp:90-94]() is used to filter dependencies for memory barriers, specifically for `AsyncLoad` operations and LDS memory barrier operations.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:72-172](), [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:1-136](), [test/TritonGPU/amd/amd-update-async-wait-count.mlir:1-100](), [test/TritonGPU/amd/amd-update-async-wait-count-without-token.mlir:1-139](), [third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp:90-94]()

## Multi-CTA and Cluster Operations

For architectures supporting multi-CTA launches (GFX1250), memory operations use multicast masks to broadcast data across CTAs.

```mermaid
graph TB
    A["TDM Load/Store"] --> B["Get Cluster CTA ID"]
    B --> C["emitCtaMulticastMask"]
    C --> D["Intrinsic Multicast Operand"]
    
    subgraph "TargetInfo Functions"
        B1["TargetInfo::getClusterCTAId"]
        C1["mlir::LLVM::AMD::emitCtaMulticastMask"]
    end
    
    B --- B1
    C --- C1
```

**Multicast Mask Computation:**
- Uses free bits in the block dimension of the `LinearLayout` [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:336-404]().
- Determines which CTAs in a cluster access the same global memory addresses.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:336-404](), [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:582-591](), [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:154-161]()

## Cache Modifiers and Control Bits

AMD GPUs control caching through System Cache (SC) and Non-Temporal (NT) bits. The mapping depends on whether the operation is a load or a store:

| Modifier | Load Bits (SC0, SC1, NT) | Store Bits (SC0, SC1, NT) |
|----------|--------------------------|---------------------------|
| CA / WB  | 0, 0, 0                  | 0, 0, 0                   |
| CG       | 1, 0, 1                  | 0, 0, 0                   |
| CS       | 1, 0, 1                  | 1, 0, 1                   |
| CV / WT  | 1, 1, x                  | 1, 1, x                   |

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:422-513]()

## Extract Slice and Concat Operations

The `amdg.extract_slice` and `amdg.concat` operations are used to manipulate tensor slices, particularly for handling memory layouts and data movement.

### `amdg.extract_slice`
This operation extracts a slice from a tensor. It is lowered to `llvm.extractvalue` operations in LLVM IR, which are used to extract individual elements or sub-structures from an aggregate type (like a vector or struct) [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp:30-50]().

### `amdg.concat`
This operation concatenates multiple tensors into a single tensor. It is lowered to `llvm.insertvalue` operations in LLVM IR, which are used to insert individual elements or sub-structures into an aggregate type [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp:30-50]().

These operations are crucial for reshaping and reordering data in registers or shared memory to match hardware requirements or optimize memory access patterns.

Sources: [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp:30-50](), [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp:30-50](), [test/TritonGPU/amd/amd-extractslice-op.mlir:1-91](), [test/TritonGPU/amd/amd-concat-op.mlir:1-100]()

---

