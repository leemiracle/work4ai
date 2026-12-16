<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page NVIDIA-Specific Optimizations and Passes · fetched 2026-11-22 -->

# NVIDIA-Specific Optimizations and Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.h](include/triton/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h)
- [lib/Conversion/TritonToTritonGPU/RelayoutTritonGPU.cpp](lib/Conversion/TritonToTritonGPU/RelayoutTritonGPU.cpp)
- [lib/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.cpp](lib/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp)
- [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/OptimizePartitionWarps.cpp](lib/Dialect/TritonGPU/Transforms/WarpSpecialization/OptimizePartitionWarps.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp)
- [test/Conversion/amd/mbarrier_ops_to_llvm_gfx1250.mlir](test/Conversion/amd/mbarrier_ops_to_llvm_gfx1250.mlir)
- [test/Conversion/nvgpu_to_llvm.mlir](test/Conversion/nvgpu_to_llvm.mlir)
- [test/Conversion/relayout_tritongpu.mlir](test/Conversion/relayout_tritongpu.mlir)
- [test/Conversion/warp_specialize_to_llvm.mlir](test/Conversion/warp_specialize_to_llvm.mlir)
- [test/TritonGPU/optimize-partition-warps.mlir](test/TritonGPU/optimize-partition-warps.mlir)
- [test/TritonNvidiaGPU/optimize_descriptor_encoding.mlir](test/TritonNvidiaGPU/optimize_descriptor_encoding.mlir)
- [test/TritonNvidiaGPU/tma_lowering.mlir](test/TritonNvidiaGPU/tma_lowering.mlir)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ScalarizePackedFOps.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ScalarizePackedFOps.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDescriptorEncoding.cpp](third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDescriptorEncoding.cpp)
- [third_party/amd/python/test/test_scalarize_packed_fops.py](third_party/amd/python/test/test_scalarize_packed_fops.py)
- [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td](third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td)
- [third_party/nvidia/lib/NVGPUToLLVM/NVGPUToLLVMPass.cpp](third_party/nvidia/lib/NVGPUToLLVM/NVGPUToLLVMPass.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp)

</details>



## Purpose and Scope

This document describes the NVIDIA-specific optimization passes and transformations applied during compilation for CUDA targets. These passes operate on the TritonGPU IR (TTGIR) and during lowering to LLVM IR, tailoring the code for specific NVIDIA GPU architectures (Ampere, Hopper, Blackwell). The pipeline is designed to exploit hardware-specific features like the Tensor Memory Accelerator (TMA), Warp Group MMA (WGMMA), and Blackwell's Tensor Memory (TMEM).

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:1-716](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:1-208](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:1-111]()

---

## Architecture Tiers and Feature Support

NVIDIA-specific optimizations are applied based on the target GPU's compute capability. The compiler recognizes three major architecture tiers:

| Architecture | Compute Capability | Key Features | Specific Optimizations |
|--------------|-------------------|--------------|------------------------|
| **Ampere and Earlier** | < 90 | MMAv2, standard async copy | Standard pipeline, tensor descriptor rewriting |
| **Hopper** | 90 | TMA (Tensor Memory Accelerator), Warp Specialization, MMAv3 (WGMMA) | Hopper warp specialization, TMA lowering, multi-stage pipelining |
| **Blackwell** | ≥ 100 | TMEM (Tensor Memory), TCGen5 (MMAv5), Enhanced TMA | TMEM allocation/optimization, LHS TMEM promotion, TMEM interleaving |

**Sources:** [test/Conversion/nvgpu_to_llvm.mlir:75](), [test/Conversion/nvgpu_to_llvm.mlir:125]()

---

## Compilation Pipeline Architecture

The following diagram shows where NVIDIA-specific passes are inserted in the overall compilation flow, highlighting the divergence between Hopper (SM90) and Blackwell (SM100+).

```mermaid
graph TB
    subgraph "TTIR Phase"
        A["Python AST"]
        B["Triton IR (TTIR)"]
        C["make_ttir()"]
    end
    
    subgraph "TTGIR Phase (make_ttgir)"
        D["Convert to TTGPUIR"]
        E["Generic TritonGPU Passes"]
        F["nvidia.passes.ttnvgpuir.add_plan_cta"]
        G["nvidia.passes.ttnvgpuir.add_optimize_descriptor_encoding"]
        H{"Arch Target"}
        I1["Hopper Path (SM90):<br/>add_hopper_warpspec<br/>add_assign_latencies<br/>add_schedule_loops<br/>add_pipeline"]
        I2["Blackwell Path (SM100+):<br/>add_optimize_accumulator_init<br/>add_hoist_tmem_alloc<br/>add_promote_lhs_to_tmem<br/>add_warp_specialize<br/>add_pipeline"]
        I3["Legacy Path:<br/>add_triton_licm"]
        J["nvidia.passes.ttnvgpuir.add_optimize_tmem_layouts"]
        K["nvidia.passes.ttnvgpuir.add_tma_lowering"]
        L["nvidia.passes.ttnvgpuir.add_interleave_tmem"]
        M["nvidia.passes.ttnvgpuir.add_fence_insertion"]
        N["nvidia.passes.ttnvgpuir.add_lower_mma"]
    end
    
    subgraph "LLIR Phase (make_llir)"
        O["nvidia.passes.ttgpuir.add_allocate_shared_memory_nv"]
        P["nvidia.passes.ttnvgpuir.add_allocate_tensor_memory"]
        Q["nvidia.passes.ttnvgpuir.add_check_matmul_two_cta"]
        R["nvidia.passes.ttnvgpuir.add_proxy_fence_insertion"]
        S["nvidia.passes.ttgpuir.add_to_llvmir"]
        T["nvidia.passes.ttnvgpuir.add_nvgpu_to_llvm"]
        U["nvidia.passes.ttnvgpuir.add_warp_specialize_to_llvm"]
    end
    
    A --> C
    C --> B
    B --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "sm90" --> I1
    H -- "sm100" --> I2
    H -- "sm80" --> I3
    I1 --> J
    I2 --> J
    I3 --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
    T --> U
```

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:1-716](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:1-208](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:1-111]()

---

## Hopper and Blackwell Core Operations

### Warp Group Dot (WGMMA)
On Hopper (SM90), `ttng.warp_group_dot` leverages the `wgmma` instruction set. 
- **Requirements:** The number of warps must be divisible by 4 for warp-group operations.
- **Precision:** Supports `f16`, `bf16`, `tf32`, `s8`, `e5m2`, and `e4m3` operand types [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:82-95]().
- **Async Execution:** Utilizes `nvgpu.wgmma` to overlap computation with memory transfers [test/Conversion/nvgpu_to_llvm.mlir:40-52]().

### TCGen5 MMA (Blackwell)
Blackwell introduces `ttng.tc_gen5_mma`, targeting the MMAv5 architecture.
- **Tensor Memory (TMEM):** Accumulators are stored in TMEM using `#ttng.tensor_memory_encoding`.
- **Scaled MMA:** `ttng.tc_gen5_mma_scaled` provides hardware acceleration for scaled dot products, particularly for FP4/MX formats.
- **Instruction Descriptor:** The compiler generates a 32-bit `TCGen5InstructionDescriptor` to configure sparsity, data types, and negation for the `tcgen05.mma` PTX instruction.

**Sources:** [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:82-95](), [test/Conversion/nvgpu_to_llvm.mlir:40-52]()

---

## NVIDIA-Specific Passes

### Plan CTA Pass
The **Plan CTA** pass establishes Cooperative Thread Array (CTA) layouts. It is critical for multi-CTA kernels and cluster-scoped operations.

### TMA Lowering (SM90+)
The **TMA Lowering** pass (`TritonNvidiaGPUTMALoweringPass`) converts high-level tensor descriptor operations into TMA-specific instructions.
- **Implementation:** Lowers `tt.descriptor_load`, `tt.descriptor_gather`, `tt.descriptor_store`, `tt.descriptor_reduce`, and `tt.descriptor_scatter` operations into their asynchronous TMA counterparts like `ttng.async_tma_copy_global_to_local`, `ttng.async_tma_gather`, `ttng.async_tma_copy_local_to_global`, `ttng.async_tma_reduce`, and `ttng.async_tma_scatter` [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:64-157]().
- **Descriptor Management:** Manages the creation and encoding of `tensordesc` attributes, including shared memory allocation (`ttg.local_alloc`) and barrier synchronization (`ttng.init_barrier`, `ttng.wait_barrier`, `ttng.inval_barrier`) [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:27-61]().
- **Pipelining TMA Stores:** The `pipelineTMAStores` function in `TMAStoresPipeline.cpp` handles pipelining of TMA store operations within loops, creating asynchronous copies and managing shared memory allocations to overlap computation and memory transfers [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:105-150]().

### Blackwell TMEM Optimizations
- **`add_hoist_tmem_alloc`**: Hoists TMEM allocations out of loops to prevent repeated allocation overhead and maintain persistence of values in TMEM.
- **`add_promote_lhs_to_tmem`**: Moves the LHS operand of a dot operation into TMEM to utilize the higher bandwidth between TMEM and the TCGen5 MMA unit.
- **`add_interleave_tmem`**: Optimizes the scheduling of TMEM accesses to overlap with computation.

### Warp Specialization
NVIDIA targets support automatic warp specialization, where different warp groups within a CTA perform different tasks (e.g., one group for memory loading, another for MMA).
- **`add_warp_specialize`**: Partitions the kernel into specialized regions.
- **`add_optimize_partition_warps`**: Reduces the number of warps assigned to specific partitions to save registers.
- **`ConvertWarpSpecializeToLLVM`**: This pass lowers `ttg.warp_specialize` operations to LLVM IR. It handles barrier allocation and synchronization for warp groups, including dynamic register reallocation to optimize register usage between specialized warp groups [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:129-177](). It also rewrites `ttg.warp_id` operations to be relative to the start of a warp group [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:92-113]().

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:27-157](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:105-150](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:129-177](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:92-113]()

---

## LLVM Lowering Implementation

### NVGPU-to-LLVM Conversion
The `ConvertNVGPUToLLVM` pass is responsible for lowering operations from the `nvgpu` dialect to LLVM and NVVM IR.
- **Generic Op Lowering:** It uses `NVGPUOpGenericPattern` to convert `nvgpu` operations into `nvvm.inline_asm` calls, allowing direct PTX emission [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:173-182]().
- **Operand Handling:** It unpacks struct operands and converts them to appropriate LLVM types based on constraints, then creates `PTXBuilder::Operand` objects for inline assembly [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:91-132]().
- **PTX Assembly Patching:** The `patchPtxAsm` function handles dynamic values in PTX assembly strings by replacing placeholders with integer attributes from the MLIR operation [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:134-171]().

### Memory Operations
NVIDIA lowering uses `PTXBuilder` to emit specialized instructions for different memory spaces:
- **Shared Memory:** Uses `ldmatrix` and `stmatrix` for efficient vector access.
- **TMEM Access:** Uses `tcgen05.st.sync.aligned` and `tcgen05.ld.sync.aligned`. The `TMemCopyAtom` determines the row/column shape and multicast properties for these accesses.
- **Tensor Memory Base Address:** The `nvg.tensor_memory_base` operation is lowered to allocate and manage tensor memory, using `tcgen05.alloc` and `tcgen05.dealloc` PTX instructions [test/Conversion/nvgpu_to_llvm.mlir:81-88]().

### Synchronization
- **MBarrier:** Implements `ttng.init_barrier` and `ttng.wait_barrier` using PTX `mbarrier` instructions.
- **NVVM Barriers:** Lowers synchronization points to `nvvm.barrier` and `nvvm.elect.sync` for warp-level control flow [test/Conversion/nvgpu_to_llvm.mlir:5-8]().
- **Warp Group Barriers:** `nvg.warp_group_barrier_id` is used to get a unique barrier ID for a warp group, which is then used in `nvvm.barrier` instructions [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:113-117](), [test/Conversion/warp_specialize_to_llvm.mlir:106]().

### Instruction Selection Logic

```mermaid
graph TD
    Op[Dot Operation] --> Cap{Compute Capability}
    Cap -- "80 (Ampere)" --> MMAv2["mma.sync (MMAv2)"]
    Cap -- "90 (Hopper)" --> MMAv3["wgmma.mma_async (MMAv3)"]
    Cap -- "100 (Blackwell)" --> MMAv5["tcgen05.mma (MMAv5)"]
    
    MMAv3 --> Src{Source}
    Src -- "Shared Memory" --> WGMMA_Smem["wgmma.mma_async.b64 (Descriptor)"]
    Src -- "Registers" --> WGMMA_Reg["wgmma.mma_async.b32 (Registers)"]
    
    MMAv5 --> Acc{Accumulator}
    Acc -- "TMEM" --> TCGen5_TMEM["tcgen05.mma.cta_group (TMEM-backed)"]
```

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:173-182](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:91-132](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:134-171](), [test/Conversion/nvgpu_to_llvm.mlir:81-88](), [test/Conversion/nvgpu_to_llvm.mlir:5-8](), [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:113-117](), [test/Conversion/warp_specialize_to_llvm.mlir:106]()

---

## System Entities and Code Mapping

| System Concept | MLIR Op / Attribute | Implementation File |
|----------------|---------------------|---------------------|
| **TMA Descriptor** | `tt.tensordesc` | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp]() |
| **Warp Group MMA** | `nvg.wgmma` | [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:99-106]() |
| **Tensor Memory Base Address** | `nvg.tensor_memory_base` | [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:130-137]() |
| **MBarrier** | `ttng.init_barrier`, `ttng.wait_barrier` | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49-58]() |
| **TCGen5 MMA** | `ttng.tc_gen5_mma` | (Not explicitly shown in provided files, but implied by Blackwell support) |
| **Warp Specialization** | `ttg.warp_specialize` | [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:131]() |
| **NVGPU to LLVM Pass** | `ConvertNVGPUToLLVM` | [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:23-24]() |
| **TMA Lowering Pass** | `TritonNvidiaGPUTMALoweringPass` | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:21-22]() |
| **Optimize Descriptor Encoding Pass** | `TritonNvidiaGPUOptimizeDescriptorEncodingPass` | [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:96-97]()

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:21-22](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49-58](), [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:99-106](), [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:130-137](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:131](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:23-24](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:96-97]()

---

