<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page CK Tile Grouped Convolution · fetched 2026-11-17 -->

# 4.3.3 CK Tile Grouped Convolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ck_tile/20_grouped_convolution/CMakeLists.txt](example/ck_tile/20_grouped_convolution/CMakeLists.txt)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data.cpp](example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data.cpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data_invoker.hpp](example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data_invoker.hpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight.cpp](example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight.cpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp](example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage.cpp](example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage.cpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage_invoker.hpp](example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage_invoker.hpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_forward.cpp](example/ck_tile/20_grouped_convolution/grouped_convolution_forward.cpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_forward_invoker.hpp](example/ck_tile/20_grouped_convolution/grouped_convolution_forward_invoker.hpp)
- [example/ck_tile/20_grouped_convolution/grouped_convolution_utils.hpp](example/ck_tile/20_grouped_convolution/grouped_convolution_utils.hpp)
- [example/ck_tile/20_grouped_convolution/run_grouped_convolution_bwd_data_example.inc](example/ck_tile/20_grouped_convolution/run_grouped_convolution_bwd_data_example.inc)
- [example/ck_tile/20_grouped_convolution/run_grouped_convolution_bwd_weight_example.inc](example/ck_tile/20_grouped_convolution/run_grouped_convolution_bwd_weight_example.inc)
- [example/ck_tile/20_grouped_convolution/run_grouped_convolution_fwd_example.inc](example/ck_tile/20_grouped_convolution/run_grouped_convolution_fwd_example.inc)
- [experimental/builder/include/ck_tile/builder/builder_utils.hpp](experimental/builder/include/ck_tile/builder/builder_utils.hpp)
- [experimental/builder/include/ck_tile/builder/factory/helpers/ck/conv_tuning_params.hpp](experimental/builder/include/ck_tile/builder/factory/helpers/ck/conv_tuning_params.hpp)
- [experimental/builder/include/ck_tile/builder/factory/helpers/ck_tile/conv_tile_tuning_params.hpp](experimental/builder/include/ck_tile/builder/factory/helpers/ck_tile/conv_tile_tuning_params.hpp)
- [experimental/builder/include/ck_tile/builder/reflect/tree_formatter.hpp](experimental/builder/include/ck_tile/builder/reflect/tree_formatter.hpp)
- [experimental/builder/include/ck_tile/builder/testing/conv/ck_tile.hpp](experimental/builder/include/ck_tile/builder/testing/conv/ck_tile.hpp)
- [experimental/grouped_convolution_tile_instances/generate_instances.py](experimental/grouped_convolution_tile_instances/generate_instances.py)
- [include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_data_kernel.hpp](include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_data_kernel.hpp)
- [include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp](include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp)
- [include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_forward_kernel.hpp](include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_forward_kernel.hpp)
- [include/ck_tile/ops/grouped_convolution/utils/grouped_convolution_utils.hpp](include/ck_tile/ops/grouped_convolution/utils/grouped_convolution_utils.hpp)
- [include/ck_tile/ops/grouped_convolution/utils/transform_conv_bwd_data_to_gemm.hpp](include/ck_tile/ops/grouped_convolution/utils/transform_conv_bwd_data_to_gemm.hpp)
- [include/ck_tile/ops/grouped_convolution/utils/transform_conv_bwd_weight_to_gemm.hpp](include/ck_tile/ops/grouped_convolution/utils/transform_conv_bwd_weight_to_gemm.hpp)
- [include/ck_tile/ops/grouped_convolution/utils/transform_conv_fwd_to_gemm.hpp](include/ck_tile/ops/grouped_convolution/utils/transform_conv_fwd_to_gemm.hpp)
- [profiler/src/profile_grouped_conv_bwd_data_tile.cpp](profiler/src/profile_grouped_conv_bwd_data_tile.cpp)
- [profiler/src/profile_grouped_conv_bwd_weight_tile.cpp](profiler/src/profile_grouped_conv_bwd_weight_tile.cpp)
- [profiler/src/profile_grouped_conv_fwd_tile.cpp](profiler/src/profile_grouped_conv_fwd_tile.cpp)
- [script/convert_miopen_driver_to_tile_profiler.py](script/convert_miopen_driver_to_tile_profiler.py)
- [test/ck_tile/grouped_conv/CMakeLists.txt](test/ck_tile/grouped_conv/CMakeLists.txt)
- [test/ck_tile/grouped_conv/test_ck_tile_grouped_conv_bwd_weight.cpp](test/ck_tile/grouped_conv/test_ck_tile_grouped_conv_bwd_weight.cpp)
- [test/ck_tile/grouped_conv/test_ck_tile_grouped_conv_fwd.cpp](test/ck_tile/grouped_conv/test_ck_tile_grouped_conv_fwd.cpp)
- [test/grouped_convnd_bwd_data/CMakeLists.txt](test/grouped_convnd_bwd_data/CMakeLists.txt)
- [test/grouped_convnd_bwd_data/test_grouped_convnd_bwd_data_tile.cpp](test/grouped_convnd_bwd_data/test_grouped_convnd_bwd_data_tile.cpp)
- [test/grouped_convnd_bwd_weight/CMakeLists.txt](test/grouped_convnd_bwd_weight/CMakeLists.txt)
- [test/grouped_convnd_bwd_weight/test_grouped_convnd_bwd_weight_tile.cpp](test/grouped_convnd_bwd_weight/test_grouped_convnd_bwd_weight_tile.cpp)
- [test/grouped_convnd_fwd/test_grouped_convnd_fwd_tile.cpp](test/grouped_convnd_fwd/test_grouped_convnd_fwd_tile.cpp)

</details>



## Purpose and Scope

This page documents the **ck_tile** implementation of grouped convolution operations within the Composable Kernel (CK) library, focusing on the forward, backward data, and backward weight convolution kernels, their utility functions, example invokers, and generated kernel instance templates. These components reside primarily under the `experimental/grouped_convolution_tile_instances` directory and are supported by utilities in `include/ck_tile/ops/grouped_convolution/`.

The implementations provide an experimental, highly-optimized GPU kernel framework for grouped convolution targeting AMD GPUs. They leverage implicit GEMM transformations, tile partitioning strategies, epilogue pipelines, and advanced scheduling techniques to achieve high-performance and scalability.

---

## Contents

- [Implementation Overview](#implementation-overview)  
- [Grouped Convolution Kernel Architecture](#grouped-convolution-kernel-architecture)  
  - [Forward Kernel](#forward-kernel)  
  - [Backward Data Kernel](#backward-data-kernel)  
  - [Backward Weight Kernel](#backward-weight-kernel)  
- [Kernel Utilities and Traits](#kernel-utilities-and-traits)  
- [Invoker Examples](#invoker-examples)  
- [Instance Generation and Configuration](#instance-generation-and-configuration)  
- [Data Flow and Tile Partitioning](#data-flow-and-tile-partitioning)  
- [Code Entity Mapping Diagrams](#code-entity-mapping-diagrams)  

---

## Implementation Overview

The ck_tile grouped convolution kernels adopt an **implicit GEMM** methodology that transforms grouped convolution operations into GEMM (General Matrix Multiplication) problems through specialized tensor descriptor transformations. This permits leveraging high-performance matrix multiplication pipelines optimized for AMD GPUs.

Key implementation aspects:

- **Kernel Argument Structures:**  
  Each kernel type (forward, backward-data, backward-weight) has dedicated argument structs (`GroupedConvFwdKernelArgs`, `GroupedConvBwdDataKernelArgs`, `GroupedConvBwdWeightKernelArgs`) containing precomputed grid descriptors, pointers to tensor data, and convolution parameters converted to GEMM problem terms.

- **Transformers:**  
  Classes like `TransformConvFwdToGemm`, `TransformConvBwdDataToGemm`, `TransformConvBwdWeightToGemm` convert convolution tensor layouts and parameters into GEMM descriptors defining matrices A, B, and C, used internally by the kernels.

- **Tile Partitioners:**  
  Partition the GEMM workload spatially across thread blocks. Examples include `GemmSpatiallyLocalTilePartitioner` (the default split-K strategy) and `StreamKTilePartitioner` supporting StreamK reduction and persistent launch strategies.

- **GEMM Pipelines:**  
  Several pipeline versions exist, such as `COMPUTE_V3`, `COMPUTE_V6`, and `STREAMK`, offering different optimization points in computation, scheduling, and memory usage.

- **Epilogue Pipelines:**  
  Used to apply post-GEMM operations like elementwise transformations or activation fusion.

- **Utility Functions and Traits:**  
  The utilities provide type traits, pipeline detection, memory layout validation, and wavelet load/math wave special handling for synchronization.

- **Examples and Invokers:**  
  Host-side wrappers simplify launching kernels with correct configurations and parameters, illustrated with several example executables.

Sources:  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_forward_kernel.hpp:6-148`  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_data_kernel.hpp:6-151`  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp:9-157`  
`include/ck_tile/ops/grouped_convolution/utils/grouped_convolution_utils.hpp:15-176`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_forward_invoker.hpp:4-144`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp:1-145`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage_invoker.hpp:1-140`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data_invoker.hpp:4-151`  
`experimental/grouped_convolution_tile_instances/generate_instances.py:1-184`  

---

## Grouped Convolution Kernel Architecture

### Forward Kernel

The forward kernel template `GroupedConvolutionForwardKernel` is parameterized by the convolution traits, tile partitioner, GEMM pipeline, and an elementwise epilogue functor.

- Uses `TransformConvFwdToGemm` to convert input (e.g., NWGC), weight (e.g., GKXC), and output (e.g., NWGK) tensors to matrices A, B, and C for GEMM.
- Kernel arguments (`GroupedConvFwdKernelArgs`) store these transform results plus tensor pointers and convolution parameters like strides, dilations, and padding.
- Dispatch is done using a tile partitioner that spatially divides the GEMM workload between thread blocks (`GemmSpatiallyLocalTilePartitioner` is common).
- The GEMM pipeline executes the matrix multiplication with configurable scheduling and memory optimizations.
- The epilogue applies fusion or elementwise operations (e.g., activations).

The invoker `GroupedConvolutionForwardInvoker` encapsulates host-side kernel setup, computing grid/block sizes, validating arguments, and launching.

Sources:  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_forward_kernel.hpp:25-148`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_forward_invoker.hpp:4-144`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_forward.cpp:6-66`  

---

### Backward Data Kernel

`GroupedConvolutionBackwardDataKernel` handles the gradient computation w.r.t. the input tensor.

- Converts the backward-data convolution problem into GEMM via `TransformConvBwdDataToGemm`.
- Supports split-N optimizations to handle large batch sizes by dividing the GEMM problem.
- Kernel arguments (`GroupedConvBwdDataKernelArgs`) maintain multiple GEMM descriptors for partitioned workloads.
- Tile partitioners and grid sizing are tuned to cover all GEMM splits and blocks.
- Padding, stride, and dilation parameters are correctly propagated.

The `GroupedConvolutionBackwardDataInvoker` supports building and launching these kernels efficiently.

Sources:  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_data_kernel.hpp:21-151`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data_invoker.hpp:4-151`  

---

### Backward Weight Kernel

Backward-weight kernels compute the gradient w.r.t. convolution filters.

- Use `TransformConvBwdWeightToGemm` to map the problem into GEMM form.
- Support merging multiple convolution groups into one GEMM batch to enhance GPU utilization.
- Kernel arguments (`GroupedConvBwdWeightKernelArgs`) aggregate convolution parameters, strides, and GEMM descriptors.
- Tile partitioning schemes may include split-K (traditional) and StreamK (advanced) partitioners, enabling work division and parallel reduction.
- Two-stage backward weight invokers enable pipelining and workspace management, improving performance.

Invoker examples:
- `GroupedConvolutionBackwardWeightInvoker` for standard split-K or StreamK launches.
- `GroupedConvolutionBackwardWeightTwoStageInvoker` for more complex pipelined backward weight execution.

Sources:  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp:27-157`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp:1-145`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage_invoker.hpp:1-140`  

---

## Kernel Utilities and Traits

Several helper structures and utilities facilitate kernel operation and validation:

- **GroupedConvTraits:**  
  Defines static parameters such as spatial dimensions, layout types, vectorization size, split-image options, explicit GEMM use, and the fixed layouts for implicit GEMM (e.g., `RowMajor` for data).

- **Pipeline Traits and Detection:**  
  Utilities detect if GEMM pipelines support wavelet style dispatch with separate load and math waves, which affects synchronization and kernel launch block sizes.

- **Epilogue Helpers:**  
  Functions like `RunWaveletAwareEpilogue` handle epilogue execution differently based on whether the pipeline is wavelet-enabled, ensuring deadlock-free barrier operations.

- **Host Argument Structures:**  
  Host-side argument structs (`GroupedConvFwdHostArgs`, etc.) bundle pointers, parameters, and elementwise functors for kernel invokers.

- **Transformer Utilities:**  
  Transformers provide layout conversions and compute split-N or split-image parameters to handle large tensors within memory constraints.

Sources:  
`include/ck_tile/ops/grouped_convolution/utils/grouped_convolution_utils.hpp:15-176`  
`include/ck_tile/ops/grouped_convolution/utils/transform_conv_fwd_to_gemm.hpp:4-165`  

---

## Invoker Examples

Invoker classes serve as high-level host APIs for kernel configuration and launching:

- `GroupedConvolutionForwardInvoker`:  
  Prepares kernel traits, transforms, tile partitioning and orchestrates forward kernel launches.

- `GroupedConvolutionBackwardDataInvoker`:  
  Similar for backward-data kernel, handling multiple GEMM splits for large batch sizes.

- `GroupedConvolutionBackwardWeightInvoker`:  
  Handles constructing and launching backward-weight kernels with split-K or StreamK partitioning.

- `GroupedConvolutionBackwardWeightTwoStageInvoker`:  
  Specialized two-stage backward-weight invoker managing additional workspace and pipelined kernel execution.

Example programs such as `grouped_convolution_forward.cpp` provide command-line parsing and runnable examples for practical usage.

Sources:  
`example/ck_tile/20_grouped_convolution/grouped_convolution_forward_invoker.hpp:4-144`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp:4-145`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage_invoker.hpp:4-140`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_forward.cpp:6-66`  

---

## Instance Generation and Configuration

Kernel instances for the grouped convolution tiles are generated using a Python script located in the `experimental/grouped_convolution_tile_instances` directory:

- `generate_instances.py` dynamically constructs instance templates based on configurable parameters such as specialization (default, 1x1 filter variants, 3x3 filter), tile sizes, warp counts, pipeline versions (COMPUTE_V3, V6, STREAMK), scheduling policies (Intrawave, Interwave), vector sizes, group merging, split-image, and explicit GEMM mode.

- The generator enforces validation rules on vector sizes, warp tile compatibility, and hardware acceleration features (e.g., WMMA usage).

- Instance files produced include common headers and runtime scripts (`instance_includes.inc`, `instance_run.inc`).

This scripted generation enables scalable and targeted generation of tuning configurations for diverse convolution workloads.

Sources:  
`experimental/grouped_convolution_tile_instances/generate_instances.py:1-184`  

---

## Data Flow and Tile Partitioning

The data flow and transformation from natural convolution tensors to tiled GEMM kernels happens through several stages as below:

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    InputTensor["Input Tensor (e.g., NWGC layout)"]
    WeightTensor["Weight Tensor (e.g., GKXC layout)"]
    OutputTensor["Output Tensor (e.g., NWGK layout)"]
    ConvParams["Convolution Parameters\n(strides, pads, dilations, groups)"]
  end

  subgraph "Transformation Space"
    Transformer["TransformConvFwdToGemm / TransformConvBwdDataToGemm /\nTransformConvBwdWeightToGemm"]
    GridDescriptors["GEMM Grid Descriptors\n(A_grid_desc, B_grid_desc, C_grid_desc)"]
  end

  subgraph "CK Tile Kernel Space"
    KernelArgs["Kernel Arguments\n(Grid descriptors, tensor pointers, params)"]
    TilePartitioner["Tile Partitioner\n(e.g., GemmSpatiallyLocalTilePartitioner,\nStreamKTilePartitioner)"]
    GemmPipeline["GEMM Pipeline\n(COMPUTE_V3/V6/STREAMK)"]
    EpiloguePipeline["Epilogue Pipeline\n(Post-GEMM elementwise ops)"]
    DeviceKernel["GPU Kernel Execution"]
  end

  InputTensor -->|Layout & Parameters| Transformer
  WeightTensor --> Transformer
  OutputTensor --> Transformer
  ConvParams --> Transformer
  Transformer --> GridDescriptors
  GridDescriptors --> KernelArgs
  KernelArgs --> TilePartitioner
  TilePartitioner --> GemmPipeline
  GemmPipeline --> EpiloguePipeline
  EpiloguePipeline --> DeviceKernel
```

- **Tensor Layouts and Parameters:** Input, weight, and output tensors laid out conventionally (e.g., NWGC) are inputs alongside convolution descriptors.
- **Transformer:** Converts convolution domain data into GEMM descriptors and aligns tensor data for matrix multiplication.
- **Kernel Arguments:** Encapsulate all transformed data and pointers needed by the kernel.
- **Tile Partitioning:** Divides GEMM problem spatially to distribute workload.
- **GEMM Pipeline:** Executes matrix multiplication leveraging hardware optimized instructions for AMD GPUs.
- **Epilogue Pipeline:** Applies additional elementwise transformations or activation before writing back results.

Sources:  
`include/ck_tile/ops/grouped_convolution/utils/transform_conv_fwd_to_gemm.hpp:26-165`  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_forward_kernel.hpp:25-148`  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp:27-157`  

---

## Code Entity Mapping Diagrams

### CK Tile Grouped Convolution System to Code Entities

```mermaid
classDiagram
  direction LR
  class CKTileGroupedConvolution {
    <<system>>
    +GroupedConvFwdKernel
    +GroupedConvBwdDataKernel
    +GroupedConvBwdWeightKernel
  }
  class Transformers {
    <<module>>
    +TransformConvFwdToGemm<>
    +TransformConvBwdDataToGemm<>
    +TransformConvBwdWeightToGemm<>
  }
  class TilePartitioners {
    <<module>>
    +GemmSpatiallyLocalTilePartitioner<>
    +StreamKTilePartitioner<>
  }
  class GemmPipelines {
    <<module>>
    +COMPUTE_V3
    +COMPUTE_V6
    +STREAMK
  }
  class EpiloguePipeline {
    <<component>>
    +CShuffleEpilogue<>
    +TdmEpilogue<>
  }
  class KernelInvokers {
    <<component>>
    +GroupedConvolutionForwardInvoker
    +GroupedConvolutionBackwardDataInvoker
    +GroupedConvolutionBackwardWeightInvoker
    +GroupedConvolutionBackwardWeightTwoStageInvoker
  }
  class InstanceGeneration {
    <<script>>
    +generate_instances.py
  }

  CKTileGroupedConvolution --> Transformers
  CKTileGroupedConvolution --> TilePartitioners
  CKTileGroupedConvolution --> GemmPipelines
  CKTileGroupedConvolution --> EpiloguePipeline
  KernelInvokers --> CKTileGroupedConvolution
  InstanceGeneration --> CKTileGroupedConvolution
```

Sources: Combination of files cited above.

---

### Kernel Argument Flow for GroupedConvBackwardWeightKernel

```mermaid
flowchart TD
  InHostArgs["GroupedConvBwdWeightHostArgs\n(host convolution params, pointers)"]
  KernelArgsMaker["GroupedConvBwdWeightKernel::MakeKernelArgs\n(converts host args to kernel args)"]
  ConvToGemmTransformer["TransformConvBwdWeightToGemm\n(converts conv params to GEMM descriptors)"]
  KernelArgs["GroupedConvBwdWeightKernelArgs\n(GEMM grid descriptors, strides, pointers)"]
  KernelLaunch["Kernel launch\n(launch dim3 grids, blocks)"]

  InHostArgs --> KernelArgsMaker
  KernelArgsMaker --> ConvToGemmTransformer
  ConvToGemmTransformer --> KernelArgs
  KernelArgs --> KernelLaunch
```

- The host receives raw convolution parameters and tensor pointers.
- `MakeKernelArgs` produces the kernel-ready argument structure.
- The transformer computes GEMM problem descriptors for efficient GEMM execution.
- Kernel arguments are then dispatched at launch.

Sources:  
`include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp:57-157`  
`example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp:27-145`  

---

# Summary

The ck_tile grouped convolution module offers a highly modular and extensively optimized framework for performing grouped convolution on AMD GPUs. By leveraging implicit GEMM transformations, flexible tile partitioners, and diverse GEMM pipeline implementations, it achieves high performance across forward and backward passes of grouped convolution workloads. This page has provided detailed technical descriptions, usage examples, and generated instance configuration insights facilitating developer understanding and expansion.

---

# References

- `include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_forward_kernel.hpp`  
- `include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_data_kernel.hpp`  
- `include/ck_tile/ops/grouped_convolution/kernel/grouped_convolution_backward_weight_kernel.hpp`  
- `include/ck_tile/ops/grouped_convolution/utils/grouped_convolution_utils.hpp`  
- `include/ck_tile/ops/grouped_convolution/utils/transform_conv_fwd_to_gemm.hpp`  
- `example/ck_tile/20_grouped_convolution/grouped_convolution_forward_invoker.hpp`  
- `example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_invoker.hpp`  
- `example/ck_tile/20_grouped_convolution/grouped_convolution_backward_weight_two_stage_invoker.hpp`  
- `example/ck_tile/20_grouped_convolution/grouped_convolution_backward_data_invoker.hpp`  
- `example/ck_tile/20_grouped_convolution/grouped_convolution_forward.cpp`  
- `experimental/grouped_convolution_tile_instances/generate_instances.py`

---

