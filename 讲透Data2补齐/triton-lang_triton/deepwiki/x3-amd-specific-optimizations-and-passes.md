<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page AMD-Specific Optimizations and Passes · fetched 2026-11-22 -->

# AMD-Specific Optimizations and Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/Conversion/amd/ds_transpose.mlir](test/Conversion/amd/ds_transpose.mlir)
- [test/Conversion/amd/tritongpu_wmma_dot_scaled_to_llvm.mlir](test/Conversion/amd/tritongpu_wmma_dot_scaled_to_llvm.mlir)
- [test/Conversion/amd/tritongpu_wmma_dot_to_llvm.mlir](test/Conversion/amd/tritongpu_wmma_dot_to_llvm.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-mfma-gfx950.mlir](test/TritonGPU/amd/accelerate-amd-matmul-mfma-gfx950.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-mfma.mlir](test/TritonGPU/amd/accelerate-amd-matmul-mfma.mlir)
- [test/TritonGPU/amd/amd-block-pingpong-asyncmark-multi-token.mlir](test/TritonGPU/amd/amd-block-pingpong-asyncmark-multi-token.mlir)
- [test/TritonGPU/amd/amd-block-pingpong-chained-dots.mlir](test/TritonGPU/amd/amd-block-pingpong-chained-dots.mlir)
- [test/TritonGPU/amd/amd-block-pingpong.mlir](test/TritonGPU/amd/amd-block-pingpong.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers-different-bases.mlir](test/TritonGPU/amd/amd-canonicalize-pointers-different-bases.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers-dont-run-mlir-canonicalizer.mlir](test/TritonGPU/amd/amd-canonicalize-pointers-dont-run-mlir-canonicalizer.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers-no-large-tensor.mlir](test/TritonGPU/amd/amd-canonicalize-pointers-no-large-tensor.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers.mlir](test/TritonGPU/amd/amd-canonicalize-pointers.mlir)
- [test/TritonGPU/amd/amd-fold-true-cmpi.mlir](test/TritonGPU/amd/amd-fold-true-cmpi.mlir)
- [test/TritonGPU/amd/amd-optimize-descriptor-encoding.mlir](test/TritonGPU/amd/amd-optimize-descriptor-encoding.mlir)
- [test/TritonGPU/amd/amd-pid-bounds.mlir](test/TritonGPU/amd/amd-pid-bounds.mlir)
- [test/TritonGPU/amd/amd-pipeline-asyncmark-wait-num.mlir](test/TritonGPU/amd/amd-pipeline-asyncmark-wait-num.mlir)
- [test/TritonGPU/amd/amd-pipeline-chained-dots.mlir](test/TritonGPU/amd/amd-pipeline-chained-dots.mlir)
- [test/TritonGPU/amd/amd-pipeline-padded-layout-gfx1250.mlir](test/TritonGPU/amd/amd-pipeline-padded-layout-gfx1250.mlir)
- [test/TritonGPU/amd/amd-pipeline-tdm.mlir](test/TritonGPU/amd/amd-pipeline-tdm.mlir)
- [test/TritonGPU/amd/amd-range-analysis.mlir](test/TritonGPU/amd/amd-range-analysis.mlir)
- [test/TritonGPU/amd/amd-update-async-wait-count-asyncmark.mlir](test/TritonGPU/amd/amd-update-async-wait-count-asyncmark.mlir)
- [test/TritonGPU/invalid-attributes.mlir](test/TritonGPU/invalid-attributes.mlir)
- [test/TritonGPU/loop-pipeline-combine-waits.mlir](test/TritonGPU/loop-pipeline-combine-waits.mlir)
- [test/lib/Proton/CMakeLists.txt](test/lib/Proton/CMakeLists.txt)
- [third_party/amd/include/Analysis/RangeAnalysis.h](third_party/amd/include/Analysis/RangeAnalysis.h)
- [third_party/amd/include/TritonAMDGPUTransforms/MfmaGroup.h](third_party/amd/include/TritonAMDGPUTransforms/MfmaGroup.h)
- [third_party/amd/include/TritonAMDGPUTransforms/WmmaGroup.h](third_party/amd/include/TritonAMDGPUTransforms/WmmaGroup.h)
- [third_party/amd/lib/Analysis/CMakeLists.txt](third_party/amd/lib/Analysis/CMakeLists.txt)
- [third_party/amd/lib/Analysis/RangeAnalysis.cpp](third_party/amd/lib/Analysis/RangeAnalysis.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/MFMA.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/MFMA.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/WMMA.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/WMMA.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp](third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp](third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp](third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToTensorOps.cpp](third_party/amd/lib/TritonAMDGPUTransforms/ConvertToTensorOps.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/FoldTrueCmpIOp.cpp](third_party/amd/lib/TritonAMDGPUTransforms/FoldTrueCmpIOp.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/LowerLoops.cpp](third_party/amd/lib/TritonAMDGPUTransforms/LowerLoops.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/MfmaGroup.cpp](third_party/amd/lib/TritonAMDGPUTransforms/MfmaGroup.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/Pipeline.cpp](third_party/amd/lib/TritonAMDGPUTransforms/Pipeline.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/PipelineUtility.h](third_party/amd/lib/TritonAMDGPUTransforms/PipelineUtility.h)
- [third_party/amd/lib/TritonAMDGPUTransforms/ScheduleLoops.cpp](third_party/amd/lib/TritonAMDGPUTransforms/ScheduleLoops.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp](third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/Utility.h](third_party/amd/lib/TritonAMDGPUTransforms/Utility.h)
- [third_party/amd/lib/TritonAMDGPUTransforms/WmmaGroup.cpp](third_party/amd/lib/TritonAMDGPUTransforms/WmmaGroup.cpp)
- [third_party/amd/test/lib/Analysis/CMakeLists.txt](third_party/amd/test/lib/Analysis/CMakeLists.txt)
- [third_party/amd/test/lib/Analysis/TestAMDRangeAnalysis.cpp](third_party/amd/test/lib/Analysis/TestAMDRangeAnalysis.cpp)

</details>



## Purpose and Scope

This page documents the AMD-specific compiler passes and optimizations in the Triton compiler backend for AMD GPUs. These passes operate on TritonGPU IR (TTGIR) and during lowering to LLVM IR, targeting CDNA (MI200/MI300 series) and RDNA (RX 7000/8000 series) architectures.

For general backend compilation and code generation concepts, see [Backend Compilation and Code Generation](). For AMD-specific memory operations like buffer loads/stores and LDS operations, see [AMD Load/Store and Memory Operations](). For AMD shuffle and reduction implementations, see [Shuffle and Warp Reduction on AMD]().

**Sources:** [third_party/amd/backend/compiler.py:1-134](), [third_party/amd/python/triton_amd.cc:47-136]()

---

## Pass Organization and Pipeline

AMD-specific passes are organized into two main stages in the compilation pipeline:

1.  **TTGIR Transformation Passes** - Operate on `TritonGPU` dialect before lowering to LLVM.
2.  **LLVMIR Conversion Passes** - Handle AMD-specific lowering and LLVM-level transformations.

### TTGIR Pass Pipeline

The following diagram maps the high-level pass sequence to the specific C++ registration names found in the backend.

```mermaid
graph TB
    subgraph "Early Layout Optimization"
        P1["ttgpuir.add_coalesce"]
        P2["ttgpuir.add_f32_dot_tc"]
        P3["ttgpuir.add_remove_layout_conversions"]
    end

    subgraph "AMD Matmul Acceleration"
        A1["add_accelerate_matmul"]
        A2["add_optimize_epilogue"]
        A3["add_optimize_dot_operands"]
    end

    subgraph "AMD Layout Management"
        L1["add_hoist_layout_conversions"]
        L2["add_sink_layout_conversions"]
        L3["add_in_thread_transpose"]
    end

    subgraph "AMD Pipelining"
        S1["add_schedule_loops"]
        S2["add_pipeline"]
        S3["add_coalesce_async_copy"]
        S4["add_block_pingpong"]
    end

    subgraph "AMD Memory Operations"
        M1["add_canonicalize_pointers"]
        M2["add_convert_to_buffer_ops"]
        M3["add_convert_to_tensor_ops"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> L1
    L1 --> L2
    L2 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> M3
    M3 --> L3
    L3 --> S4
    S4 --> M1
    M1 --> M2
```

**Sources:** [third_party/amd/python/triton_amd.cc:68-131](), [third_party/amd/backend/compiler.py:212-273]()

### LLVMIR Lowering Pass Pipeline

```mermaid
graph TB
    subgraph "Pre-Lowering AMD Passes"
        L1["add_update_async_wait_count"]
        L2["add_warp_pipeline_conversion"]
    end

    subgraph "Memory Allocation"
        L3["add_allocate_shared_memory"]
    end

    subgraph "Main AMD Lowering"
        L4["add_to_llvmir"]
        L5["add_warp_specialize_to_llvm"]
    end

    subgraph "Builtin Functions"
        L7["add_builtin_func_to_llvmir"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L7
```

**Sources:** [third_party/amd/python/triton_amd.cc:49-135](), [third_party/amd/backend/compiler.py:297-361]()

---

## Matrix Multiplication Acceleration Passes

### TritonAMDGPUAccelerateMatmul

**Purpose:** Select and configure optimal matrix instruction layouts for AMD matrix cores (MFMA for CDNA, WMMA for RDNA).

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp]()

**Key Functions:**
- `getMfmaVersion(ISAFamily isaFamily)`: Returns 1-4 based on CDNA generation [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:36-50]().
- `getWmmaVersion(ISAFamily isaFamily)`: Returns 1-3 for RDNA3/4 and GFX1250 [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:52-65]().
- `planWarps()`: Determines the 2D grid of warps for a given `dot` operation to minimize reduction overhead. It handles chained dots (like Flash Attention) by setting `warpsPerCTA` to `{numWarps, 1}` for head dots [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:106-167]().
- `chooseMfmaInstruction()`: Selects the hardware-specific MFMA intrinsic based on input types and shapes, supporting OCP and UZ fp8 variants [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:172-230]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:36-230](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:41-62]()

### TritonAMDGPUOptimizeDotOperands

**Purpose:** Optimize shared memory usage and layout for matrix multiplication operands, including handling of `DotOperandEncodingAttr`.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDotOperands.cpp]() (Referenced in [third_party/amd/python/triton_amd.cc:78-80]())

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:301-316](), [third_party/amd/python/triton_amd.cc:78-80]()

### TritonAMDGPUOptimizeEpilogue

**Purpose:** Store dot operation accumulators directly to global memory without roundtripping through shared memory (LDS).

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:64-72](), [third_party/amd/python/triton_amd.cc:71-72]()

---

## Pipelining and Scheduling Passes

### TritonAMDGPUScheduleLoops

**Purpose:** Generate software pipelining schedules for loops. This pass identifies operations that can be moved across loop iterations to hide latency.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/ScheduleLoops.cpp]()

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:6-21](), [third_party/amd/python/triton_amd.cc:113-114]()

### TritonAMDGPUPipeline

**Purpose:** Expand loops using the schedule generated by `ScheduleLoops`. It handles LDS buffer allocation and converts global loads to asynchronous copies where supported (e.g., `gfx950`, `gfx1250`).

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/Pipeline.cpp]()

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:23-39](), [third_party/amd/python/triton_amd.cc:115-116](), [third_party/amd/backend/compiler.py:32-33]()

### TritonAMDGPUBlockPingpong

**Purpose:** Interleaves the execution of two warps on each SIMD unit by grouping instructions into "Dot" and "Memory" clusters. This is specifically enabled for `gfx942` and `gfx950` architectures.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp]()

**Mechanism:**
- Inserts `rocdl.s.setprio` to control warp priority (0/1) within a SIMD [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:94-103]().
- Uses `amdgpu-synchronize-as` local fences via `createLocalMMRAFence` to synchronize warps [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:33-41]().
- Prevents warps from entering the dot cluster while another warp is busy to maintain the ping-pong pattern [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:97-101]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:31-103](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:187-204](), [third_party/amd/backend/compiler.py:22-24]()

---

## Memory Operation Passes

### TritonAMDGPUCanonicalizePointers

**Purpose:** Rewrites pointers as a `<basePtr, offset>` pair to isolate uniform and non-uniform updates. This pass is critical for revealing base pointers for buffer-op optimization.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp]()

**Logic:**
- Associative updates to pointers are tracked in a `FatPtr` structure containing a scalar `basePtr` and a tensor `offset` [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:59-64]().
- Uniform updates (scalar) are added to the `basePtr`, while non-uniform updates (tensor) are added to the `offset` [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:66-76]().
- Handles "small-tensors" (<= 2GB) specially by using the `tt.pointer_range=32` attribute to allow 32-bit offset optimizations [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:99-151]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:48-153](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:114-155]()

### TritonAMDGPUConvertToBufferOps

**Purpose:** Converts standard memory operations to AMD-specific buffer instructions (e.g., `llvm.amdgcn.raw.buffer.load`).

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp]()

**Safety Checks:**
- Uses `DataFlowSolver` and `IntegerValueRangeLattice` to verify if the byte offset is within the 2GB limit for 32-bit buffer offsets [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:58-110]().
- Checks for the `tt.pointer_range=32` attribute on function arguments using `isFuncArgWith32bitPtrRange` [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:112-130]().
- If the offset is `i64` but proven safe, it inserts `arith.trunci` to convert it to `i32` via `truncateOffsetToI32` [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:178-189]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:41-189](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:169-185]()

---

## LLVM Lowering and Code Generation

### TritonAMDGPUToLLVM

**Purpose:** The final conversion pass from TTGIR to the LLVM dialect, incorporating AMD-specific patterns for layouts and intrinsics.

**Implementation:** [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp]()

**Data Flow:**
1.  **Type Conversion**: Uses `TritonAMDGPUToLLVMTypeConverter` to map Triton types to LLVM types [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:101]().
2.  **Allocation Analysis**: Runs `AMDAllocationAnalysis` to determine LDS requirements [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:105-109]().
3.  **Membar Insertion**: `ModuleMembarAnalysis` determines where synchronization barriers are required based on LDS usage [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:114-116]().
4.  **Pattern Application**: Applies patterns for Layout Conversion, Dot operations (MFMA/WMMA), and Memory operations [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:166-185]().

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:78-200](), [third_party/amd/python/triton_amd.cc:49-52]()

### LDS Optimization (ds_read_tr)

**Purpose:** Lowers transpose operations in shared memory to hardware-accelerated `ds_read_tr` instructions on GFX1250 and CDNA4.

**Implementation:** [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp]()

**Key Functions:**
- `createDsReadTr()`: Generates calls to `llvm.amdgcn.ds.load.tr*` or `ROCDL::ds_read_tr*` based on the target ISA [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:35-80]().
- `lowerDsReadTr()`: Maps logical layouts to the hardware-specific bijective linear map required by the `ds_read_tr` instruction [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:106-160]().

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:33-160]()

---

## Range Analysis

**Purpose:** The `TritonAMDGPUIRRangeAnalysis` pass performs dataflow analysis to determine the possible integer value ranges for SSA values. This information is crucial for various optimizations, such as proving the safety of 32-bit pointer offsets for buffer operations.

**Implementation:** [third_party/amd/lib/Analysis/RangeAnalysis.cpp]()

**Mechanism:**
- It extends MLIR's dataflow framework, specifically `DataFlowSolver` and `IntegerRangeAnalysis`, to Triton-specific operations.
- It tracks `ConstantIntRanges` for `arith` operations, `tt.get_program_id`, `tt.get_num_programs`, `tt.make_range`, `tt.addptr`, and `tt.gather` [third_party/amd/lib/Analysis/RangeAnalysis.cpp:102-156]().
- `llvm.intr.assume` operations are used to refine value ranges based on explicit assumptions in the IR [third_party/amd/lib/Analysis/RangeAnalysis.cpp:42-57]().
- The analysis considers loop-invariant values and loop-carried arguments within `scf.for` loops to accurately propagate ranges across iterations [third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp:86-112]().

**Sources:** [third_party/amd/lib/Analysis/RangeAnalysis.cpp:1-156](), [third_party/amd/include/Analysis/RangeAnalysis.h](), [third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp:86-112]()

---

## In-Thread Transpose

**Purpose:** The `TritonAMDGPUInThreadTranspose` pass optimizes transpose operations by performing them directly within threads, avoiding shared memory roundtrips when possible. This is particularly beneficial for certain layouts and data types.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/InThreadTranspose.cpp]()

**Mechanism:**
- This pass identifies `ttg.convert_layout` operations that represent a transpose and attempts to replace them with in-thread register-level permutations.
- It leverages the `LinearLayout` system to determine if a transpose can be efficiently performed without shared memory.
- The pass is enabled for specific architectures and configurations where in-thread transposes are advantageous.

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:206-221](), [third_party/amd/python/triton_amd.cc:120-121]()

---

## Architecture-Specific Feature Mapping

The following diagram bridges architecture-specific configurations to the code entities that handle them.

```mermaid
graph LR
    subgraph "Hardware Targets"
        G942["gfx942 (CDNA3)"]
        G950["gfx950 (CDNA4)"]
        G1250["gfx1250 (RDNA4?)"]
    end

    subgraph "Optimization Controls"
        PP["is_pingpong_schedule_enabled"]
        AC["is_async_copy_enabled"]
        TT["is_in_thread_transpose_enabled"]
        CS["is_coexec_scheduler_enabled"]
    end

    subgraph "Pass Implementation"
        BP["TritonAMDGPUBlockPingpong"]
        PL["TritonAMDGPUPipeline"]
        IT["TritonAMDGPUInThreadTranspose"]
        SL["TritonAMDGPUScheduleLoops"]
    end

    G942 --> PP
    G942 --> TT
    G950 --> AC
    G950 --> PP
    G1250 --> AC
    G1250 --> CS

    PP --> BP
    AC --> PL
    TT --> IT
    CS --> SL
```

**Sources:** [third_party/amd/backend/compiler.py:22-45](), [third_party/amd/python/triton_amd.cc:101-131]()

---

