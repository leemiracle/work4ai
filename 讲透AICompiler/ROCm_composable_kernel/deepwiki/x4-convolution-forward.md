<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Convolution Forward · fetched 2026-11-17 -->

# Convolution Forward

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client_example/16_convnd_fwd/CMakeLists.txt](client_example/16_convnd_fwd/CMakeLists.txt)
- [client_example/24_grouped_conv_activation/CMakeLists.txt](client_example/24_grouped_conv_activation/CMakeLists.txt)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/common.hpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/common.hpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_bf8_fp8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_bf8_fp8.cpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_fp8_bf8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale/conv3d_fwd_convscale_fp8_bf8.cpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/common.hpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/common.hpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_amax_fp8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_amax_fp8.cpp)
- [client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_relu_amax_fp8.cpp](client_example/24_grouped_conv_activation/grouped_convnd_fwd_convscale_reduce/conv3d_fwd_convscale_relu_amax_fp8.cpp)
- [client_example/CMakeLists.txt](client_example/CMakeLists.txt)
- [example/01_gemm/CMakeLists.txt](example/01_gemm/CMakeLists.txt)
- [example/09_convnd_fwd/CMakeLists.txt](example/09_convnd_fwd/CMakeLists.txt)
- [example/09_convnd_fwd/convnd_fwd_common.hpp](example/09_convnd_fwd/convnd_fwd_common.hpp)
- [example/62_convnd_activ/CMakeLists.txt](example/62_convnd_activ/CMakeLists.txt)
- [example/62_convnd_activ/convscale/CMakeLists.txt](example/62_convnd_activ/convscale/CMakeLists.txt)
- [example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_bf8_fp8.cpp](example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_bf8_fp8.cpp)
- [example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_fp8_bf8.cpp](example/62_convnd_activ/convscale/convnd_fwd_xdl_convscale_fp8_bf8.cpp)
- [example/62_convnd_activ/convscale_reduce/CMakeLists.txt](example/62_convnd_activ/convscale_reduce/CMakeLists.txt)
- [example/62_convnd_activ/convscale_reduce/convnd_fwd_convscale_reduce_common.hpp](example/62_convnd_activ/convscale_reduce/convnd_fwd_convscale_reduce_common.hpp)
- [example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_amax_fp8.cpp](example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_amax_fp8.cpp)
- [example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_relu_amax_fp8.cpp](example/62_convnd_activ/convscale_reduce/convnd_fwd_xdl_convscale_relu_amax_fp8.cpp)
- [example/62_convnd_activ/convscale_reduce/run_convnd_fwd_example.inc](example/62_convnd_activ/convscale_reduce/run_convnd_fwd_example.inc)
- [include/ck/library/utility/check_err.hpp](include/ck/library/utility/check_err.hpp)
- [include/ck/tensor_operation/gpu/device/impl/codegen_device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/codegen_device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_xdl_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_xdl_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_xdl_large_tensor_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_xdl_large_tensor_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_utils.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_utils.hpp)
- [include/ck/tensor_operation/gpu/element/combined_element_wise_operation.hpp](include/ck/tensor_operation/gpu/element/combined_element_wise_operation.hpp)
- [library/include/ck/library/reference_tensor_operation/cpu/reference_conv_fwd.hpp](library/include/ck/library/reference_tensor_operation/cpu/reference_conv_fwd.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_comp_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_comp_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_merged_groups_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_merged_groups_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_outelementop_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_outelementop_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_comp_xdl.inc](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_comp_xdl.inc)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale_relu.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_convscale_relu.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_mem_inter_xdl.inc](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_mem_inter_xdl.inc)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_mem_intra_xdl.inc](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_mem_intra_xdl.inc)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_xdl.inc](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_xdl.inc)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_xdl_large_tensor.inc](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_xdl_large_tensor.inc)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_xdl_merged_groups.inc](library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward_xdl_merged_groups.inc)
- [library/include/ck/library/tensor_operation_instance/gpu/permute_scale.hpp](library/include/ck/library/tensor_operation_instance/gpu/permute_scale.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/permute_scale/device_permute_scale_instances.hpp](library/include/ck/library/tensor_operation_instance/gpu/permute_scale/device_permute_scale_instances.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_km_kn_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_km_kn_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_km_nk_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_km_nk_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_mk_kn_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_mk_kn_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_mk_nk_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_mk_nk_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f16_f16/device_gemm_xdl_universal_f16_f16_f16_mk_kn_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f16_f16/device_gemm_xdl_universal_f16_f16_f16_mk_kn_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f16_f16/device_gemm_xdl_universal_f16_f16_f16_mk_nk_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f16_f16/device_gemm_xdl_universal_f16_f16_f16_mk_nk_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f8_f16/device_gemm_xdl_universal_f16_f8_f16_mk_kn_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f8_f16/device_gemm_xdl_universal_f16_f8_f16_mk_kn_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f8_f16/device_gemm_xdl_universal_f16_f8_f16_mk_nk_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal/device_gemm_xdl_universal_f16_f8_f16/device_gemm_xdl_universal_f16_f8_f16_mk_nk_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal_reduce/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_mk_kn_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal_reduce/device_gemm_xdl_universal_bf16_bf16_bf16/device_gemm_xdl_universal_bf16_bf16_bf16_mk_kn_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_universal_reduce/device_gemm_xdl_universal_f16_f16_f16/device_gemm_xdl_universal_f16_f16_f16_mk_kn_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_universal_reduce/device_gemm_xdl_universal_f16_f16_f16/device_gemm_xdl_universal_f16_f16_f16_mk_kn_mn.hpp)
- [library/src/tensor_operation_instance/gpu/grouped_conv2d_fwd/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_conv2d_fwd/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale_relu/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_conv3d_fwd_convscale_relu/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/permute_scale/CMakeLists.txt](library/src/tensor_operation_instance/gpu/permute_scale/CMakeLists.txt)
- [profiler/include/profiler/profile_permute_scale_impl.hpp](profiler/include/profiler/profile_permute_scale_impl.hpp)
- [profiler/src/profile_grouped_conv_fwd.cpp](profiler/src/profile_grouped_conv_fwd.cpp)
- [profiler/src/profile_permute_scale.cpp](profiler/src/profile_permute_scale.cpp)
- [test/grouped_convnd_fwd/CMakeLists.txt](test/grouped_convnd_fwd/CMakeLists.txt)
- [test/grouped_convnd_fwd/test_grouped_convnd_fwd.cpp](test/grouped_convnd_fwd/test_grouped_convnd_fwd.cpp)
- [test/permute_scale/test_permute_scale.cpp](test/permute_scale/test_permute_scale.cpp)

</details>



This section 4.3.1 documents the implementation and usage of **grouped convolution forward** kernels in the Composable Kernel (CK) library. It covers key kernel variants including XDL (eXtended Data Layout), WMMA (Wave Matrix Multiply-Accumulate), and DL (Deep Learning) algorithms, the `transform_conv_fwd_to_gemm` operator transformation utility, fused activation and scaling variants, and the device operation instance factories that instantiate these kernels for various data types and tensor layouts.

---

## 1. Purpose and Scope

Grouped convolution forward operations implement convolutions over grouped channels, frequently used in modern CNN layers and other deep learning primitives. CK provides highly optimized GPU device operations specifically tailored for AMD GPUs, supporting a variety of algorithmic approaches:

- **XDL kernels**: Employ AMD-specific extensions for blocked and vectorized GEMM computations with optimized data layouts and access patterns.
- **WMMA kernels**: Utilize AMD WMMA intrinsics for efficient matrix multiply-accumulate using wave-level instructions akin to tensor cores.
- **DL kernels**: Specialized convolution kernels tuned for deep learning layouts prevalent in ML frameworks like MIOpen and cuDNN.

This page details their implementation, kernel data flow, convolution-to-GEMM transformation mechanics, extensible fused elementwise operations (e.g., activation, scale), and the instance factories responsible for enumerating all kernel variants used in compilation and runtime dispatch.

---

## 2. Grouped Convolution Forward Algorithm Variants

### 2.1 XDL (eXtended Data Layout) Kernels

XDL kernels convert grouped convolution into batched or grouped GEMM operations with sophisticated memory layouts optimized for AMD GPU architectures:

- Implementations reside in device kernel headers such as `device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp`.
- The kernels support multiple fused D tensors (intermediate or auxiliary tensors) in addition to A, B, and output E tensors.
- Variants include:
  - **Base XDL kernels** handling multi-dimensional convolutions,
  - **Merged groups versions**, where multiple groups are fused at the kernel level to increase occupancy and throughput,
  - **Version 3 kernels (V3)** offering refined scheduling and data loading strategies (`device_grouped_conv_fwd_multiple_abd_xdl_cshuffle_v3.hpp`),
  - Kernels designed for **large tensors** with special tiled layouts (`device_grouped_conv_fwd_multiple_d_xdl_large_tensor_cshuffle.hpp`).
  
The kernels instantiate a grid of thread blocks, each responsible for computing blocks of the output GEMM matrix corresponding to particular groups and batch indices. Shared memory is heavily used to stage tile data for reuse. Warp/wave-level primitives like `__builtin_amdgcn_readfirstlane` and `amd_wave_read_first_lane` optimize index computations and pointer adjustments for grouped inputs.

### 2.2 WMMA (Wave Matrix Multiply-Accumulate) Kernels

WMMA kernels exploit specialized GPU support for matrix multiplication via wave-instructions:

- Included via guarded compilation in files such as `grouped_convolution_forward_wmma.inc` and `grouped_convolution_forward_wmma_cshufflev3.inc`.
- Target FP16, BF16, INT8, and mixed precision data formats.
- Adopt a pipeline structure with fused epilogues for elementwise post-ops.
- Implement blocked and vectorized memory access similar to XDL but use hardware WMMA APIs where available.
- Enable high-throughput GEMM core computation for grouped convolution forward.

### 2.3 DL (Deep Learning) Specialized Kernels

DL kernels provide specialized implementations targeted at DL framework-standard layouts:

- These focus on layouts such as `GNHWC` for inputs with corresponding weight and output layouts (`GKYXC` for weights, `GNHWK` for outputs), common in CNNs.
- Implemented under the `DL_KERNELS` macro with dedicated instance registrations.
- Support standard filter sizes and tailored data path optimizations.
- Often fused with bias, activation, and scaling operations.

---

## 3. Convolution to GEMM Transformation

A critical step in efficient convolution implementations is transforming convolution into GEMM matrix multiplication problems:

- CK provides the `TransformConvFwdToGemm` utility (in `transform_conv_fwd_to_gemm.hpp`) which calculates the GEMM dimensions and strides from convolution parameters such as spatial dimensions, groups, padding, stride, and dilation.
- The utility also supports heuristics for splitting batch dimension `N` to avoid excessive memory usage.
- Converts the convolution inputs:
  - Input activations (A tensor),
  - Weights (B tensor),
  - and outputs (E tensor)
  
  into reshaped GEMM matrices along derived dimensions `M`, `N`, and `K`.
  
- This abstraction enables reuse of powerful, tuned GEMM kernels to implement convolutions.
  
**Diagram 1: Convolution to GEMM Transformation**

```mermaid
flowchart TD
  ConvInput["Input Tensor A: (G, N, C, Di, Hi, Wi)"]
  ConvWeight["Weight Tensor B: (G, K, C, Z, Y, X)"]
  ConvOutput["Output Tensor E: (G, N, K, Do, Ho, Wo)"]
  Transformer["TransformConvFwdToGemm utility"]
  GemmA["GEMM Matrix A"]
  GemmB["GEMM Matrix B"]
  GemmOutput["GEMM Output Matrix E"]

  ConvInput --> Transformer
  ConvWeight --> Transformer
  Transformer --> GemmA
  Transformer --> GemmB
  GemmOutput --> ConvOutput
```

---

## 4. Activation and Scale Fused Variants

CK supports fused elementwise post-operations combined with grouped conv forward kernels to optimize memory bandwidth and kernel launch overhead:

- Typical fusions include activation functions like ReLU, Clamp, addition (`AddClamp`), bias normalization with clamp (`BiasNormalizeInInferClamp`), and scaling.
- These fused operations are passed as template parameters (`element_wise::PassThrough`, `AddClamp`, etc.) to kernels implementing the epilogue of GEMM computations.
- This reduces memory traversal by applying activation/scale inline with accumulation.
- Fused variants are critical for efficient inference pipelines and complex ML layers.

---

## 5. Device Operation Instance Factories

CK defines compile-time device operation instance factories to generate lists of kernel instances for grouped convolution forward with specific parameter sets:

- Central factory specialization is for `DeviceGroupedConvFwdMultipleABD` which encapsulates parameters like:
  - Number of spatial dimensions,
  - Input/output/weight tensor layouts,
  - Data types of A, B, E,
  - Compute types for internal accumulations,
  - Elementwise post-op functors,
  - Convolution specialization tags (`Filter3x3`, `Default`, etc.),
  - GEMM kernel specializations (e.g., `GemmMNKPadding`),
  - Detailed block and tile sizes for kernel instantiation.
  
- Device operation instances are registered in `grouped_convolution_forward.hpp` and associated kernel instance `.inc` files:
  - `grouped_convolution_forward_xdl.inc`
  - `grouped_convolution_forward_wmma.inc`
  - `grouped_convolution_forward_dl.inc`
  - plus merged groups and memory optimized variants.
  
- Factories produce `std::vector<std::unique_ptr<DeviceOp>>` for runtime selection and kernel launches.
- The instance system supports data types: FP32, FP16, BF16, INT8, FP8, BF8.
- Kernel variations cover different tensor layouts and spatial dimensions.

**Diagram 2: Instance Factory Registration**

```mermaid
classDiagram
  class DeviceGroupedConvFwdMultipleABD {
    <<device_op>>
  }
  class DeviceOperationInstanceFactory {
    +GetInstances(): vector<unique_ptr<DeviceGroupedConvFwdMultipleABD>>
  }
  class grouped_convolution_forward_hpp
  grouped_convolution_forward_hpp ..> DeviceOperationInstanceFactory : defines specialized factories
  DeviceOperationInstanceFactory --> DeviceGroupedConvFwdMultipleABD : create instances

  class KernelVariants {
    <<inc file>>
  }
  grouped_convolution_forward_hpp ..> KernelVariants : includes for kernel variants
```

---

## 6. Data Flow and Kernel Execution

### 6.1 Kernel Invocation and Memory Model

- Grouped convolution forward kernels launch on a 3D grid where:
  - `blockIdx.y` indexes groups,
  - `blockIdx.z` indexes batch dimension `N`,
  - `blockIdx.x` indexes GEMM C-tile blocks.
- For each block, kernel offsets pointers to input tensors (A, B), auxiliary tensors (Ds), and output tensors based on group and batch indices.
- Pointer offset logic is handled by helper classes (`ComputePtrOffset`) that compute base pointer offsets considering grouping and batch strides.
- Shared memory buffers stage tiled fragments of A and B matrices.
- GPU hardware wave intrinsics are used for efficient pointer calculations and thread synchronization.

### 6.2 Pipeline and Data Layouts in Kernels

- Underlying kernels implement gridwise GEMM with advanced data layouts:
  - Block and cluster-based thread mappings (`Block2ETileMap`),
  - Blockwise 2D GEMM pipelines with configurable tile sizes,
  - Data shuffling (`CShuffle`) in LDS to optimize memory coalescing.
- The kernels support multi-D GEMM (multiple D tensors) fusions.
- Elementwise operations (A, B, CDE) apply transformations such as data conversion, scaling, or activation in the GEMM pipeline or epilogue stage.
  
### 6.3 Support for Multiple D Tensors

- Multiple auxiliary tensors (`Ds`) can be fused in the pipeline.
- The number and layout of D tensors are template parameters.
- During kernel execution, Ds pointers are offset and passed similarly to A and B.
- Devices kernels such as those in `device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp` and their evolved versions handle these multi-D tensors efficiently.

---

## 7. Summary Table of Key Kernel Files

| Filename                                                          | Purpose                                            | Notes                                               |
|-------------------------------------------------------------------|----------------------------------------------------|-----------------------------------------------------|
| `device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp`          | Main XDL kernel implementation with multi-D fusion | Core kernel with gridwise GEMM and pointer offset management |
| `device_grouped_conv_fwd_multiple_abd_xdl_cshuffle_v3.hpp`       | Refined XDL V3 kernel                              | Improved scheduling, direct load support for newer GPUs |
| `device_grouped_conv_fwd_multiple_d_xdl_large_tensor_cshuffle.hpp` | Large tensor focused XDL kernel                    | For convolutions with large tensors and multiple Ds |
| `transform_conv_fwd_to_gemm.hpp`                                 | Convolution to GEMM transform utilities            | Dimension mapping, batch splitting, stride calculation |
| `grouped_convolution_forward.hpp`                               | Device operation instance factory entry point      | Includes kernel instances and factories for all variants |
| Kernel instance `.inc` files (XDL, WMMA, DL)                     | Kernel instance registrations                       | Specialized instantiations for various data types and layouts |
| `device_grouped_conv_fwd_xdl_instance.hpp`                       | XDL device operation instance definitions          | Tuples of instantiated kernels for registration     |

---

## 8. Usage and Integration Notes

- Users invoke grouped convolution forward operations selecting the spatial dimensionality, data layouts, and data types.
- The runtime/kernel selection mechanism queries the instance factories to find matching kernels.
- Fused activation and scale variants minimize extra memory phasing by performing elementwise operations during kernel epilogue.
- The `TransformConvFwdToGemm` converts convolution parameters into internal GEMM descriptors used to launch kernels.
- Example client applications and test cases demonstrate usage patterns, including fused activation and scale support.

---

## Conclusion

Composable Kernel offers a comprehensive and highly optimized suite of grouped convolution forward kernels targeting AMD GPUs. It provides:

- Flexible convolution-to-GEMM transformation utilities,
- Multiple kernel variants catering to hardware capabilities and tensor layouts,
- Support for fused activation/scale elementwise operations,
- Extensive device operation instance factories for robust runtime kernel selection.

This layered and extensible design allows high performance and adaptability for modern deep learning workloads involving grouped convolutions.

---

# References

Sources:

- `include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_xdl_cshuffle.hpp:1-152`  
- `include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_xdl_cshuffle_v3.hpp:1-142`  
- `include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_xdl_large_tensor_cshuffle.hpp:1-169`  
- `include/ck/tensor_operation/operator_transform/transform_conv_fwd_to_gemm.hpp:1-139`  
- `library/include/ck/library/tensor_operation_instance/gpu/grouped_convolution_forward.hpp:1-167`  
- `library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_instance.hpp:1-84`  
- `library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_xdl_merged_groups_instance.hpp:1-60`  
- `client_example/24_grouped_conv_activation/CMakeLists.txt:1-105`

---

