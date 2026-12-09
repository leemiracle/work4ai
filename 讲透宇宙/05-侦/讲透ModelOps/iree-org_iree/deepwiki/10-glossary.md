<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 10 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/bindings/c/iree/compiler/dialects/iree_codegen.h](compiler/bindings/c/iree/compiler/dialects/iree_codegen.h)
- [compiler/bindings/c/iree/compiler/dialects/iree_gpu.h](compiler/bindings/c/iree/compiler/dialects/iree_gpu.h)
- [compiler/bindings/python/IREECompilerDialectsModule.cpp](compiler/bindings/python/IREECompilerDialectsModule.cpp)
- [compiler/bindings/python/test/api/tuner_api_test.py](compiler/bindings/python/test/api/tuner_api_test.py)
- [compiler/bindings/python/test/ir/dialects_test.py](compiler/bindings/python/test/ir/dialects_test.py)
- [compiler/plugins/target/ROCM/test/target_device_features.mlir](compiler/plugins/target/ROCM/test/target_device_features.mlir)
- [compiler/src/iree/compiler/API/Internal/BUILD.bazel](compiler/src/iree/compiler/API/Internal/BUILD.bazel)
- [compiler/src/iree/compiler/API/Internal/CMakeLists.txt](compiler/src/iree/compiler/API/Internal/CMakeLists.txt)
- [compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp](compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp)
- [compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp](compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp)
- [compiler/src/iree/compiler/API/api_exports.c](compiler/src/iree/compiler/API/api_exports.c)
- [compiler/src/iree/compiler/API/api_exports.def](compiler/src/iree/compiler/API/api_exports.def)
- [compiler/src/iree/compiler/API/api_exports.ld](compiler/src/iree/compiler/API/api_exports.ld)
- [compiler/src/iree/compiler/API/api_exports.macos.lst](compiler/src/iree/compiler/API/api_exports.macos.lst)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h)
- [runtime/src/iree/hal/command_buffer.c](runtime/src/iree/hal/command_buffer.c)
- [runtime/src/iree/hal/command_buffer.h](runtime/src/iree/hal/command_buffer.h)
- [runtime/src/iree/hal/command_buffer_validation.c](runtime/src/iree/hal/command_buffer_validation.c)
- [runtime/src/iree/hal/command_buffer_validation.h](runtime/src/iree/hal/command_buffer_validation.h)
- [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/graph_command_buffer.c](runtime/src/iree/hal/drivers/hip/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.c](runtime/src/iree/hal/drivers/hip/native_executable.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.h](runtime/src/iree/hal/drivers/hip/native_executable.h)
- [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](runtime/src/iree/hal/drivers/hip/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](runtime/src/iree/hal/drivers/metal/direct_command_buffer.m)
- [runtime/src/iree/hal/local/inline_command_buffer.c](runtime/src/iree/hal/local/inline_command_buffer.c)
- [runtime/src/iree/hal/utils/deferred_command_buffer.c](runtime/src/iree/hal/utils/deferred_command_buffer.c)
- [runtime/src/iree/schemas/hip_executable_def.fbs](runtime/src/iree/schemas/hip_executable_def.fbs)
- [tests/e2e/matmul/BUILD.bazel](tests/e2e/matmul/BUILD.bazel)
- [tests/e2e/matmul/CMakeLists.txt](tests/e2e/matmul/CMakeLists.txt)
- [tests/e2e/matmul/compilation_info.py](tests/e2e/matmul/compilation_info.py)
- [tests/e2e/matmul/generate_e2e_batch_matmul_tests.py](tests/e2e/matmul/generate_e2e_batch_matmul_tests.py)
- [tests/e2e/matmul/generate_e2e_matmul_tests.py](tests/e2e/matmul/generate_e2e_matmul_tests.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts within the IREE compiler and runtime. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used, including MLIR dialect names, HAL concepts, codegen pipeline terms, GPU architecture abbreviations, and IREE-specific APIs. Each definition includes relevant code pointers to facilitate deeper exploration.

## MLIR Dialects

IREE leverages several custom MLIR dialects to represent different stages of its compilation pipeline.

### Flow Dialect
The `Flow` dialect (`iree_compiler/Dialect/Flow/IR/FlowOps.td`[]) is an MLIR dialect that represents the program after global optimization and before dispatch region formation. It focuses on expressing the high-level data flow and dispatch operations. Key operations include:
- `flow.dispatch.region` (`iree/compiler/Dialect/Flow/IR/FlowOps.td`[]): Defines a region of computation that will be dispatched to a hardware accelerator.
- `flow.dispatch.workgroups` (`iree/compiler/Dialect/Flow/IR/FlowOps.td`[]): Specifies the number of workgroups to launch for a dispatch.
- `flow.executable.export` (`iree/compiler/Dialect/Flow/IR/FlowOps.td`[]): Declares an entry point within an executable, including its workgroup count calculation function.

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:41-74]()  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td]()

### Stream Dialect
The `Stream` dialect (`iree_compiler/Dialect/Stream/IR/StreamOps.td`[]) is an MLIR dialect that represents the program after dispatch region formation and before HAL lowering. It focuses on expressing asynchronous operations, resource management, and synchronization. Key operations include:
- `stream.async.execute` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Represents an asynchronous execution block.
- `stream.async.concurrent` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Represents a group of asynchronous operations that can run concurrently.
- `stream.resource.alloc` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Allocates a persistent resource.
- `stream.resource.alloca` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Allocates a transient resource.
- `stream.resource.pack` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Packs multiple resources into a single resource.
- `stream.resource.constants` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Defines constant resources.
- `stream.timepoint` (`iree/compiler/Dialect/Stream/IR/StreamTypes.td`[]): Represents a point in time for synchronization.

Sources:  
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:39-68]()  
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td]()

### HAL Dialect
The `HAL` (Hardware Abstraction Layer) dialect (`iree_compiler/Dialect/HAL/IR/HALOps.td`[]) is an MLIR dialect that provides a low-level interface to hardware devices. It defines operations for device management, memory allocation, command buffer recording, and synchronization primitives. Key operations include:
- `hal.executable.target` (`iree/compiler/Dialect/HAL/IR/HALAttrs.td`[]): Specifies the target backend for an executable.
- `hal.interface.binding.subspan` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Accesses a subspan of a bound resource.
- `hal.interface.constant.load` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Loads a constant from the interface.
- `hal.tensor.import` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Imports a tensor from a HAL buffer view.
- `hal.tensor.export` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Exports a tensor to a HAL buffer view.

Sources:  
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td]()

### LinalgExt Dialect
The `LinalgExt` dialect (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]) extends the standard MLIR Linalg dialect with operations for common machine learning computations that are not directly expressible or efficiently optimizable with standard Linalg operations. Examples include:
- `linalg_ext.scatter` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Scatter operation.
- `linalg_ext.gather` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Gather operation.
- `linalg_ext.map_load` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Load from a map.
- `linalg_ext.map_store` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Store to a map.
- `linalg_ext.sort` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Sort operation.
- `linalg_ext.fft` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Fast Fourier Transform.
- `linalg_ext.scan` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Scan operation.
- `linalg_ext.topk` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Top-K selection.
- `linalg_ext.attention` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Attention mechanism.
- `linalg_ext.online_attention` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Online attention mechanism.

Sources:  
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td]()

### Encoding Dialect
The `Encoding` dialect (`iree/compiler/Dialect/Encoding/IR/EncodingOps.td`[]) is used to specify and manage data layouts and encodings for tensors, particularly for hardware-specific optimizations. It includes attributes like `EncodingAttr` and operations like `encoding.set_encoding` and `encoding.unset_encoding`. This dialect helps propagate data-tiling hints from dispatch creation through codegen.

Sources:  
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.td]()

## HAL Concepts

The Hardware Abstraction Layer (HAL) provides a unified interface for interacting with various hardware devices.

### `iree_hal_device_t`
The core interface for a HAL device. This C struct defines the contract that all HAL drivers must implement to expose device capabilities to the IREE runtime. It includes functions for device creation, command buffer submission, semaphore synchronization, and memory allocation.

Definition: `runtime/src/iree/hal/api.h` (conceptual, actual implementation is via C structs and function pointers).

Sources:  
- [runtime/src/iree/hal/api.h]()

### HAL Driver Architecture
IREE's HAL drivers translate generic HAL operations into device-specific API calls (e.g., Vulkan, CUDA, HIP, Metal). The driver architecture involves:
- **Driver Registration**: Drivers register themselves with the HAL system, typically during initialization (`init.c` in each driver).
- **Device Creation**: Functions create `iree_hal_device_t` instances representing logical devices.
- **Command Buffer Encoding**: Operations are encoded into device-specific command buffers, e.g.,:
  - AMDGPU uses AQL (Async Queue Language) command buffers.
  - ROCm uses PM4 command buffers.
- **Semaphore Synchronization**: Management of synchronization primitives like semaphores.
- **Memory Allocation**: Device memory allocation and deallocation.

Sources:  
- [runtime/src/iree/hal/drivers/amdgpu/init.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/memory_allocator.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/semaphore.c]()

### AMDGPU HAL Driver
The native AMDGPU HAL driver (`runtime/src/iree/hal/drivers/amdgpu/`) supports AMD GPUs with the following components:
- **Physical and Logical Device Abstraction**: Managing actual hardware and logical device interfaces.
- **AQL Command Buffer Encoding**: Translating operations to AMD's AQL packets.
- **Host Queue Dispatch**: Manages command buffer submission from host to device.
- **PM4 Command Buffer**: Packetized command buffer format.
- **Memory Allocator**: Device memory management.
- **Semaphore Implementation**: Synchronization primitives implemented for AMDGPU.
- **Device-side Binary Infrastructure**: Handling binaries executed on the device GPU.

Sources:  
- [runtime/src/iree/hal/drivers/amdgpu/](runtime/src/iree/hal/drivers/amdgpu/)

## Codegen Pipeline Terms

The code generation pipeline transforms high-level MLIR into low-level, hardware-specific code.

### `lowering_config` and `translation_info`
Attributes attached to MLIR operations that guide code generation:
- `lowering_config`: (Attribute `IREE::Codegen::LoweringConfigAttr`) Specifies tiling sizes, distribution strategies, and other codegen parameters for an operation. It shows hierarchical tiling levels like `distribution`, `vector_common_parallel`, and `vector_reduction`.
  - Example usage in LLVMCPU backend indicating tiling and vectorization:  
    ```mlir
    #iree_cpu.lowering_config<distribution = [32, 0],
                            vector_common_parallel = [16, 0],
                            vector_reduction = [0, 16]>
    ```
    [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23]()

- `translation_info`: (Attribute `IREE::Codegen::TranslationInfoAttr`) Specifies the overall codegen pipeline (e.g., `DoubleTilingExpert`), workgroup, and subgroup size for dispatch functions.
  - Example:  
    ```mlir
    #iree_codegen.translation_info<pipeline = #iree_cpu.pipeline<DoubleTilingExpert>>
    ```
    [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:24]()

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:65-72]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23-24]()

### LLVMGPU Backend
The LLVMGPU backend targets GPUs that compile via LLVM IR, including NVIDIA (NVVM) and AMD (ROCDL). Features:
- Pass pipelines managing vector distribution and lowering for GPU architectures.
- `addGPUVectorDistributePassPipeline`: Pipeline managing vector distribution on GPUs.
- `LLVMGPULowerExecutableTargetPass`: Main pass dispatching to architecture-specific GPU codegen.
- Optimizations like shared memory prefetching (`ROCDLPrefetchSharedMemoryCopy`) and buffer instruction optimization for ROCm.

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULowerExecutableTarget.cpp]()

### LLVMCPU Backend
Targets CPU platform code generation. Key components:
- `LLVMCPULowerExecutableTargetPass`: Dispatches the pipeline for CPU codegen.
- `KernelDispatch`: Selects the appropriate kernel generation strategy including tiling and vectorization patterns.
- Architecture-specific tiling heuristics (e.g., for x86_64 AVX-512, AArch64 SVE/SME, RISC-V).
- Vector pre-processing strategies for loops like peeling and masking.
- `VectorPreProcStrategy` enum defines strategies: Peeling, Masking, None.

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:143-153]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp]()

### SPIRV Backend
Targets Vulkan-compatible GPUs. Features include:
- `SPIRVLowerExecutableTargetPass`: Entry point for SPIR-V codegen pass pipeline.
- Pipelines like `SPIRVBaseVectorize`, `SPIRVCooperativeMatrix`, and `SPIRVMatmulTensorCore`.
- Optimizations for load/store vectorization and tiling plus promotion to cooperative matrix operations.

Sources:  
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVLowerExecutableTarget.cpp]()

## GPU Architecture Abbreviations and Concepts

### MMA (Matrix Multiply Accumulate)
Hardware instructions optimized for matrix multiplication. IREE manages several MMA-related attributes and utilities:

- `IREEGPUAttrs` (`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h`[]): Contains attribute classes like:
  - `MMAAttr`: Represents a standard MMA intrinsic.
  - `VirtualMMAAttr`: Represents a virtual MMA operation.
  - `ScaledMMAAttr`: Represents scaled MMA intrinsics.
  - `DataTiledMMAAttr`: Data-tiled MMA operations.

- `MMAIntrinsic` enum (`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td`[]): Lists MMA intrinsic kinds such as:
  - `MFMA_F32_4x4x4x16B_F16` (AMD)
  - `NV_MMA_M8N8K4_F16_F16` (NVIDIA)

- `KnownTargets` (`compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp`[]): Database of supported GPU targets and their capabilities, including MMA intrinsics.

- `WgpDetails` & `ChipDetails`: Structs describing hardware features and limits of Workgroup Processors (`Wgp`) and chips, e.g., counts of MMA operations supported.

- `MMASingleSubgroupLayout` and `GPUTileSwizzleUtils`: Utilities for memory layout and tile swizzling to optimize MMA memory accesses.

Sources:  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp:119-186]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-62]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:65-79]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.cpp]()

### GPU Architecture Abbreviations
- **NVVM**: NVIDIA Virtual Machine IR dialect in LLVM for NVIDIA GPUs.
- **ROCDL**: Radeon Open Compute Device Language IR dialect in LLVM for AMD GPUs.
- **gfx942**, **gfx1100**: AMD GPU architecture codenames (ex: gfx942 for CDNA3, gfx1100 for RDNA3).
- **sm_80**: NVIDIA GPU architecture codename for Ampere generation.
- **WGP**: Workgroup Processor; hardware unit on AMD GPUs associating software workgroups.
- **SIMD**: Single Instruction, Multiple Data (parallel execution model).
- **VGPR**: Vector General Purpose Register on AMD GPUs vector units.
- **DMA**: Direct Memory Access, hardware feature for fast memory transfers.

Sources:  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:109-110]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-62]()

## IREE-specific APIs

### `iree_tensor_ext.dispatch.workload.ordinal`
Operation used in the Flow dialect within dispatch regions to extract a specific dynamic dimension from the workload size. It supports dynamic shape handling during dispatch codegen.

Example usage:  
```mlir
%dim0 = iree_tensor_ext.dispatch.workload.ordinal %2, 0 : index
```

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:84-87]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_tests.mlir:24]()

### `iree_tensor_ext.dispatch.tensor.load` / `iree_tensor_ext.dispatch.tensor.store`
Operations that load from and store to dispatch tensors, a special tensor type designed for use within dispatch regions. They support slicing and dynamic dimensions.

Notable helpers:
- `getDroppedDimsImpl`: Determines which dimensions are dropped during such operations.
- `doesSliceSpanWholeTarget`: Checks if a slice covers the entire tensor.

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:99-127]()  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:131-157]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_tests.mlir:28-29]()

### `iree_cpu.lowering_config`
An LLVMCPU backend attribute specifying lowering configurations with parameters like distribution and vector tiling.

Example:  
```mlir
#iree_cpu.lowering_config<distribution = [32, 0], vector_common_parallel = [16, 0], vector_reduction = [0, 16]>
```

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23]()

### `iree_codegen.translation_info`
Attribute specifying the overall translation pipeline and parameters like workgroup and subgroup size.

Example:  
```mlir
#iree_codegen.translation_info<pipeline = #iree_cpu.pipeline<DoubleTilingExpert>>
```

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:65-72]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:24]()

### GPU-Specific Lowering Config Attributes

- `iree_gpu.lowering_config`: A GPU-specific lowering configuration attribute that holds dictionary attributes for GPU compilation parameters including tiling strategies.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:24-51`][]

- `iree_gpu.derived_thread_config`: A derived thread-level lowering config for tiling decisions inferred after tile+fuse.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:53-75`][]

- `iree_gpu.use_global_load_dma`: Attribute tagging operations that utilize global load DMA for optimization, deriving tiling from translation info's workgroup/subgroup sizes.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:77-98`][]

- `iree_gpu.promote_with_cache_swizzle`: Indicates promotion of an operand inserting cache swizzle hints to optimize memory layout during promotion.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:100-134`][]

- `iree_gpu.swizzle_operand`: Indicates promotion with XOR swizzle to reduce bank conflicts in memory access patterns.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:136-178`][]

Sources:  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:24-51]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:53-75]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:77-98]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:100-134]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:136-178]()

## Diagrams

### IREE MLIR Dialect Flow

This diagram illustrates the high-level flow of MLIR dialects through the IREE compiler, showing how different dialects represent the program at various stages of compilation.

```mermaid
graph TD
    A[Input Frontends: StableHLO, Torch, TOSA] --> B(MLIR Core Dialects: Linalg, SCF, Arith, Tensor)
    B --> C{IREE Dialects}
    C -->|High-level data flow| D[Flow Dialect]
    D -->|Async ops & resource mgmt| E[Stream Dialect]
    E -->|Hardware device ops| F[HAL Dialect]
    F -->|Low-level code generation| G[Codegen Dialects: LLVMCPU, LLVMGPU, SPIRV]
    G --> H[Target-specific IR: LLVM IR, SPIR-V]
```

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td]()  
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td]()  
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h]()  
- [compiler/src/iree/compiler/Codegen/Passes.h]()

### HAL Device Driver Architecture

This diagram illustrates the architecture of IREE's HAL device drivers, showing the key components and their interactions between runtime, device interface, and concrete drivers.

```mermaid
graph TD
    A[IREE Runtime] --> B(iree_hal_device_t Interface)
    B --> C{HAL Driver Implementations}
    C --> D[AMDGPU Driver]
    C --> E[CUDA Driver]
    C --> F[Vulkan Driver]
    C --> G[Metal Driver]
    D --> D1(AQL Command Buffer Encoding)
    D --> D2(Host Queue Dispatch)
    D --> D3(PM4 Command Buffer)
    D --> D4(Memory Allocator)
    D --> D5(Semaphore Implementation)
    D --> D6(Device-side Binary Infrastructure)
```

Sources:  
- [runtime/src/iree/hal/api.h]()  
- [runtime/src/iree/hal/drivers/amdgpu/init.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/memory_allocator.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/semaphore.c]()

---

This glossary aims to provide immediate clarity on key terms and concepts integral to understanding the IREE codebase, facilitating efficient onboarding and deeper exploration of the repository. For detailed implementation and further exploration, refer to the cited source files.