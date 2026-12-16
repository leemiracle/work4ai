<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page Shuffle and Warp Reduction on AMD · fetched 2026-11-22 -->

# Shuffle and Warp Reduction on AMD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/test/unit/language/test_libdevice.py](python/test/unit/language/test_libdevice.py)
- [python/triton/language/extra/libdevice.py](python/triton/language/extra/libdevice.py)
- [test/Conversion/amd/async_ops_to_llvm_gfx1250.mlir](test/Conversion/amd/async_ops_to_llvm_gfx1250.mlir)
- [test/Conversion/amd/builtin_func_to_llvm.mlir](test/Conversion/amd/builtin_func_to_llvm.mlir)
- [test/Conversion/amd/cluster_load.mlir](test/Conversion/amd/cluster_load.mlir)
- [test/Conversion/amd/load_store.mlir](test/Conversion/amd/load_store.mlir)
- [test/Conversion/amd/math-denorm-handling.mlir](test/Conversion/amd/math-denorm-handling.mlir)
- [test/Conversion/amd/minmax.mlir](test/Conversion/amd/minmax.mlir)
- [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir](test/Conversion/amd/tritongpu_to_llvm_rdna.mlir)
- [test/Conversion/amd/warp_id_to_llvm.mlir](test/Conversion/amd/warp_id_to_llvm.mlir)
- [test/Conversion/amd/wmma-v1-shortcut.mlir](test/Conversion/amd/wmma-v1-shortcut.mlir)
- [test/Conversion/amd/wmma-v2-shortcut.mlir](test/Conversion/amd/wmma-v2-shortcut.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-fma.mlir](test/TritonGPU/amd/accelerate-amd-matmul-fma.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen1.mlir](test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen1.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen2.mlir](test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen2.mlir)
- [test/TritonGPU/amd/amd-buffer-cache-modifiers-rdna3.mlir](test/TritonGPU/amd/amd-buffer-cache-modifiers-rdna3.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fadd.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fadd.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fminmax.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fminmax.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-atomic-rmw.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-atomic-rmw.mlir)
- [third_party/amd/include/Dialect/TritonAMDGPU/IR/TargetFeatures.h](third_party/amd/include/Dialect/TritonAMDGPU/IR/TargetFeatures.h)
- [third_party/amd/language/hip/libdevice.py](third_party/amd/language/hip/libdevice.py)
- [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp](third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/MaskedOpsToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/MaskedOpsToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp)
- [third_party/nvidia/language/cuda/libdevice.py](third_party/nvidia/language/cuda/libdevice.py)
- [third_party/nvidia/language/cuda/utils.py](third_party/nvidia/language/cuda/utils.py)

</details>





## Purpose and Scope

This page documents AMD-specific implementations of warp-level shuffle operations and reduction algorithms in the Triton compiler. These operations enable efficient inter-thread communication within a warp (wavefront) and are fundamental building blocks for collective operations like reductions and layout conversions.

For general layout conversion lowering mechanisms, see [Layout Conversion Lowering](5.3). For general reduction operation lowering, see [Reduction and Scan Operations Lowering](5.4). For other AMD-specific memory operations, see [AMD Load/Store and Memory Operations](5.7.2).

**Key Topics Covered:**
- Shuffle instruction selection and implementation (XOR, Up, Index-based).
- Warp reduction strategies using DPP and permlane instructions.
- Architecture-specific optimizations for CDNA and RDNA families.
- Layout conversion optimizations using `permlane_swap`.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13](), [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:1-39]()

## Shuffle Operations

### Overview

AMD GPUs provide multiple instruction types for shuffling data between lanes in a warp. The Triton compiler selects the appropriate instruction based on the ISA family, shuffle type, and distance/stride parameters. The main shuffle variants are:

| Shuffle Type | Function | Purpose |
|-------------|----------|---------|
| **Butterfly (XOR)** | `shuffleXor(val, i)` | XOR-based shuffle for tree-like communication patterns |
| **Up** | `shuffleUp(val, i)` | Read from lane at `laneId - i` |
| **Index** | `shuffleIdx(val, i)` | Read from specific lane `i` |
| **Permute** | `permute(a, b, selector)` | Byte-level permutation across two values |

All shuffle operations handle data types by promoting values smaller than 32 bits to `i32`, splitting 64-bit values into two `f32` values, and recursively shuffling each part.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13]()

### Shuffle Implementation Strategy

The logic for selecting shuffle instructions is implemented in `shuffleCommonImpl`. It prioritizes Data Parallel Primitives (DPP) on modern architectures and falls back to `ds_swizzle` or `ds_bpermute` on older hardware.

**Shuffle Instruction Selection Flow**

```mermaid
graph TB
    Start["shuffleCommonImpl(val, i, strideInt, mode)"]
    
    CheckBits["Check bit width"]
    Promote32["Promote to i32<br/>if bits < 32"]
    Split64["Split to 2x f32<br/>if bits == 64"]
    Process32["Process 32-bit value"]
    
    CheckMode["Check ShflKind mode"]
    ModeBfly["mode == bfly<br/>(Butterfly XOR)"]
    ModeUp["mode == up<br/>(Shuffle Up)"]
    ModeIdx["mode == idx<br/>(Index)"]
    
    CheckStride["Check stride"]
    Stride_GT16["stride > 16"]
    Stride_EQ16["stride == 16"]
    Stride_LT16["stride < 16"]
    
    Bpermute["ds_bpermute_b32<br/>(lineId XOR 32)"]
    
    CheckArch16["Check ISA family"]
    RDNA16["RDNA / GFX1250"]
    CDNA16["CDNA/Other"]
    
    Permlane16["emitPermlaneX16Xor<br/>(cross 16-lane swap)"]
    Swizzle16["ds_swizzle<br/>(offset 0x401F)"]
    
    CheckArchLT16["Check ISA family"]
    SupportDPP["CDNA2/3/4<br/>RDNA3/4"]
    NoDPP["Other"]
    
    UseDPP["Use DPP operations<br/>(ROCDL::DPPUpdateOp)"]
    UseSwizzle["ds_swizzle<br/>with pattern masks"]
    
    CalcUp["Calculate<br/>delta = laneId - i"]
    BpermuteUp["ds_bpermute_b32<br/>(delta)"]
    
    BpermuteIdx["ds_bpermute_b32<br/>(i)"]
    
    Start --> CheckBits
    CheckBits --> Promote32
    CheckBits --> Split64
    CheckBits --> Process32
    
    Promote32 --> Process32
    Split64 --> Process32
    
    Process32 --> CheckMode
    
    CheckMode --> ModeBfly
    CheckMode --> ModeUp
    CheckMode --> ModeIdx
    
    ModeBfly --> CheckStride
    
    CheckStride --> Stride_GT16
    CheckStride --> Stride_EQ16
    CheckStride --> Stride_LT16
    
    Stride_GT16 --> Bpermute
    
    Stride_EQ16 --> CheckArch16
    CheckArch16 --> RDNA16
    CheckArch16 --> CDNA16
    
    RDNA16 --> Permlane16
    CDNA16 --> Swizzle16
    
    Stride_LT16 --> CheckArchLT16
    CheckArchLT16 --> SupportDPP
    CheckArchLT16 --> NoDPP
    
    SupportDPP --> UseDPP
    NoDPP --> UseSwizzle
    
    ModeUp --> CalcUp
    CalcUp --> BpermuteUp
    
    ModeIdx --> BpermuteIdx
```

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13]()

### DPP-Based Shuffle Patterns

For modern AMD architectures (CDNA2+, RDNA3+), the compiler uses Data Parallel Primitives (DPP) instructions for efficient intra-row shuffles. DPP operations are performed using `ROCDL::DPPUpdateOp` with specific control codes defined in `DppCtrl`.

| Stride | DPP Pattern | Row Mask | Bank Mask | Description |
|--------|------------|----------|-----------|-------------|
| 1 | `QUAD_PERM` 1,0,3,2 | 0xf | 0xf | Swap adjacent pairs in quads |
| 2 | `QUAD_PERM` 2,3,0,1 | 0xf | 0xf | Swap quad halves |
| 4 | `ROW_SHR:4` + `ROW_SHL:4` | 0xf | 0xa/0x5 | Right shift 4, combine with left shift 4 |
| 8 | `ROW_SHR:8` + `ROW_SHL:8` | 0xf | 0xc/0x3 | Right shift 8, combine with left shift 8 |

**Implementation Details:**
- `emitDpp` creates a `ROCDL::DPPUpdateOp`.
- `emitPermlaneX16Xor` uses `ROCDL::PermlaneX16Op` to perform a shuffleXor with mask `rowMask ^ 16`.
- `emitPermlaneSwapXor` uses `llvm.amdgcn.permlane32.swap` or `permlane16.swap` for power-of-2 masks.

Sources: [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir:8-22]()

### Permute Operation

The `permute` function implements byte-level permutation using the `llvm.amdgcn.perm` intrinsic. The selector is transformed from nybble mask to byte mask format through bit manipulation.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13]()

## Warp Reduction

### Reduction Strategy Overview

The `TargetInfo::warpReduce` method implements warp-level reductions with architecture-specific optimizations. It prioritizes hardware-backed permlane swaps for specific small reductions and falls back to DPP trees for full warp reductions.

**Warp Reduction Dispatch Logic**

```mermaid
graph TB
    Start["TargetInfo::warpReduce"]
    
    CheckCDNA4["ISAFamily == CDNA4?"]
    TrySwap32["warpReduceSwap16or32()"]
    Swap32Success["Success?"]
    
    CheckGFX1250["ISAFamily == GFX1250?"]
    TrySwap16["warpReduceSwap16()"]
    Swap16Success["Success?"]
    
    CheckFullWarp["reduceLaneIdMask<br/>== warpSize - 1?"]
    CheckISA["Check ISA family"]
    
    Supported["CDNA2/3/4<br/>RDNA3/4/GFX1250"]
    
    CheckOp["Check reduction op"]
    SingleCombiner["Single combiner?"]
    
    DPPReduce["DPP-based<br/>full warp reduction"]
    
    ReturnTrue["Return true<br/>(specialized impl)"]
    ReturnFalse["Return false<br/>(use generic)"]
    
    Start --> CheckCDNA4
    CheckCDNA4 -->|Yes| TrySwap32
    CheckCDNA4 -->|No| CheckGFX1250
    
    TrySwap32 --> Swap32Success
    Swap32Success -->|Yes| ReturnTrue
    Swap32Success -->|No| CheckGFX1250
    
    CheckGFX1250 -->|Yes| TrySwap16
    CheckGFX1250 -->|No| CheckFullWarp
    
    TrySwap16 --> Swap16Success
    Swap16Success -->|Yes| ReturnTrue
    Swap16Success -->|No| CheckFullWarp
    
    CheckFullWarp -->|No| ReturnFalse
    CheckFullWarp -->|Yes| CheckISA
    
    CheckISA --> Supported
    CheckISA -->|Other| ReturnFalse
    
    Supported --> CheckOp
    CheckOp --> SingleCombiner
    
    SingleCombiner -->|No| ReturnFalse
    SingleCombiner -->|Yes| DPPReduce
    
    DPPReduce --> ReturnTrue
```

Sources: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:42-58]()

### Hardware Permlane-Based Reduction

For CDNA4 and GFX1250, specialized reduction intrinsics provide efficient warp reductions for specific interleaved patterns. These are implemented via `permuteAndReduce` which wraps the `llvm.amdgcn.permlane32.swap` and `llvm.amdgcn.permlane16.swap` intrinsics.

- **CDNA4 (`warpReduceSwap16or32`)**: Handles cases where `numLaneToReduce == 2` with `interleave == 32`, or `numLaneToReduce == 4` with `interleave == 16`.
- **GFX1250 (`warpReduceSwap16`)**: Handles cases where `numLaneToReduce == 2` with `interleave == 16`.

Sources: [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir:48-54]()

### DPP-Based Full Warp Reduction

For full warp reductions on GCN/CDNA/RDNA (where `reduceLaneIdMask == warpSize - 1`), the compiler emits a tree reduction using DPP instructions.

**Reduction Steps for CDNA (64-lane warp):**
1. **Intra-row reduction**: Uses `ROW_SHR` with distances 8, 4, 2, and 1 to reduce within each 16-lane row.
2. **Cross-row reduction**:
   - Uses `BCAST15` to reduce across the first two rows.
   - Uses `BCAST31` to reduce across the 32-lane halves.
3. **Final Broadcast**: Uses `ROCDL::ReadlaneOp` to broadcast the result from lane 63 to all threads.

Sources: [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir:8-22]()

## Architecture-Specific Capabilities

### Warp Size and Memory Configuration

AMD architectures supported by Triton have varying warp sizes and shared memory bank counts.

| Property | CDNA1/2/3/4 | RDNA3/4 | GFX1250 |
|----------|-------------|---------|---------|
| Warp Size | 64 | 32 | 32 |
| SMEM Banks | 32 | 32 | 64 |
| SMEM Partition Size | 64 | 32 | 64 |

Sources: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:123-161]()

### Feature Matrix

The `TargetInfo` class provides queries for specific ISA features that gate shuffle and reduction optimizations.

| Feature | Code Entity | Description |
|---------|-------------|-------------|
| **Permlane Swap** | `supportsPermlaneSwap()` | True for CDNA4 and GFX1250. |
| **DPP Broadcast** | `supportDppBroadcast()` | True for CDNA2+ and RDNA3+. |
| **TDM** | `supportsTDM()` | True for CDNA4 and GFX1250. |
| **Wave ID** | `supportsWaveId()` | True for RDNA4 and GFX1250. |

Sources: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:136-139](), [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp:43-51]()

### Builtin Function Lowering

The `ConvertBuiltinFuncToLLVM` pass handles the lowering of Triton's `__triton_hip_` and `__ocml_` prefixed builtin functions to LLVM intrinsics or ROCDL operations. This includes mathematical functions like `abs`, `rint`, `fast_expf`, and `fast_tanhf`.

For example, `__triton_hip_iabs` is lowered to `LLVM::AbsOp`, `__triton_hip_fabs` to `LLVM::FAbsOp`, and `__triton_hip_fast_expf` is implemented using `ROCDL::ROCDLExp2` after scaling the input by `log2e`. The `__triton_hip_fast_tanhf` function implements a numerically stable `tanh` using `fabs`, `fmul`, `fadd`, `fdiv`, `fsub`, `fcmp`, and `select` operations to avoid overflow for large inputs.

```mermaid
graph TD
    A[LLVM::CallOp] --> B{Callee Name?};
    B -- "__triton_hip_iabs" --> C[LLVM::AbsOp];
    B -- "__triton_hip_fabs" --> D[LLVM::FAbsOp];
    B -- "__triton_hip_llrint" --> E[LLVM::RintOp -> LLVM::FPToSIOp];
    B -- "__triton_hip_rint" --> F[LLVM::RintOp];
    B -- "__triton_hip_fast_fdividef" --> G[ROCDL::ROCDLRcp -> LLVM::FMulOp];
    B -- "__triton_hip_fast_expf" --> H[createFastExpf];
    H --> H1[LLVM::FMulOp (input * log2e)];
    H1 --> H2{FTZ enabled?};
    H2 -- Yes --> H3[ROCDL::ROCDLExp2];
    H2 -- No --> H4[LLVM::Exp2Op];
    B -- "__triton_hip_fast_tanhf" --> I[Numerically Stable Tanh];
    I --> I1[LLVM::FAbsOp (abs(x))];
    I1 --> I2[LLVM::FMulOp (2 * abs(x))];
    I2 --> I3[createFastExpf (exp(2*abs(x)))];
    I3 --> I4[LLVM::FAddOp (exp(2*abs(x)) + 1)];
    I4 --> I5[LLVM::FDivOp (2 / (exp(2*abs(x)) + 1))];
    I5 --> I6[LLVM::FSubOp (1 - ratio)];
    I6 --> I7[LLVM::FCmpOp (x < 0)];
    I7 --> I8[LLVM::SelectOp (sign)];
    I8 --> I9[LLVM::FMulOp (result * sign)];
    B -- "__ocml_*" --> J[Direct ROCDL/LLVM Intrinsics];
```

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:19-168](), [third_party/amd/language/hip/libdevice.py:23-105]()

### Warp ID and Target Features

The `WarpIdOpPattern` is responsible for lowering the `ttg.warp_id` operation to LLVM IR.

- On architectures that support `wave_id` (RDNA4, GFX1250, as determined by `TargetFeatures::supportsWaveId()`), the `ROCDL::WaveId` intrinsic is used directly. An optional `AttrWarpIdOffsetName` attribute on the function can adjust the `warpId`.
- For other architectures (e.g., GFX9, GFX11), the `warpId` is computed by dividing the thread ID (`rocdl.workitem.id.x`) by the `threadsPerWarp`. To ensure uniformity for subsequent operations, the result is passed through `ROCDL::ReadfirstlaneOp`.
- If the operation is within a warp-specialized partition, an additional offset is applied to the `warpId`.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp:17-73](), [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:136-139](), [test/Conversion/amd/warp_id_to_llvm.mlir:9-59]()

---

