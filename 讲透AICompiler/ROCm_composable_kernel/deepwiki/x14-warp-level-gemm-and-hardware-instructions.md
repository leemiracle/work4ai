<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Warp-Level GEMM and Hardware Instructions · fetched 2026-11-17 -->

# Warp-Level GEMM and Hardware Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client_example/25_wrapper/wrapper_basic_gemm.cpp](client_example/25_wrapper/wrapper_basic_gemm.cpp)
- [client_example/25_wrapper/wrapper_optimized_gemm.cpp](client_example/25_wrapper/wrapper_optimized_gemm.cpp)
- [example/01_gemm/gemm_wmma_fp16.cpp](example/01_gemm/gemm_wmma_fp16.cpp)
- [example/02_gemm_bilinear/CMakeLists.txt](example/02_gemm_bilinear/CMakeLists.txt)
- [example/02_gemm_bilinear/gemm_bilinear_wmma_fp16.cpp](example/02_gemm_bilinear/gemm_bilinear_wmma_fp16.cpp)
- [example/29_batched_gemm_bias_e_permute/CMakeLists.txt](example/29_batched_gemm_bias_e_permute/CMakeLists.txt)
- [example/29_batched_gemm_bias_e_permute/batched_gemm_bias_e_permute_wmma_fp16.cpp](example/29_batched_gemm_bias_e_permute/batched_gemm_bias_e_permute_wmma_fp16.cpp)
- [example/30_grouped_conv_fwd_multiple_d/CMakeLists.txt](example/30_grouped_conv_fwd_multiple_d/CMakeLists.txt)
- [example/30_grouped_conv_fwd_multiple_d/common.hpp](example/30_grouped_conv_fwd_multiple_d/common.hpp)
- [example/30_grouped_conv_fwd_multiple_d/common_wmma.hpp](example/30_grouped_conv_fwd_multiple_d/common_wmma.hpp)
- [example/30_grouped_conv_fwd_multiple_d/grouped_conv_fwd_bias_relu_add_wmma_fp16.cpp](example/30_grouped_conv_fwd_multiple_d/grouped_conv_fwd_bias_relu_add_wmma_fp16.cpp)
- [example/30_grouped_conv_fwd_multiple_d/grouped_conv_fwd_bias_relu_add_wmma_int8.cpp](example/30_grouped_conv_fwd_multiple_d/grouped_conv_fwd_bias_relu_add_wmma_int8.cpp)
- [example/30_grouped_conv_fwd_multiple_d/run_grouped_conv_fwd_bias_relu_add_wmma_example.inc](example/30_grouped_conv_fwd_multiple_d/run_grouped_conv_fwd_bias_relu_add_wmma_example.inc)
- [example/67_gemm_microscaling/CMakeLists.txt](example/67_gemm_microscaling/CMakeLists.txt)
- [example/67_gemm_microscaling/README.md](example/67_gemm_microscaling/README.md)
- [example/67_gemm_microscaling/gemm_mx_bf6.cpp](example/67_gemm_microscaling/gemm_mx_bf6.cpp)
- [example/67_gemm_microscaling/gemm_mx_common.hpp](example/67_gemm_microscaling/gemm_mx_common.hpp)
- [include/ck/library/utility/host_tensor.hpp](include/ck/library/utility/host_tensor.hpp)
- [include/ck/library/utility/host_tensor_generator.hpp](include/ck/library/utility/host_tensor_generator.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_mx_pipeline_xdlops_base.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_mx_pipeline_xdlops_base.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_wmma.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_wmma.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_contraction_multiple_d_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_contraction_multiple_d_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_column_to_image_impl.hpp](include/ck/tensor_operation/gpu/device/impl/device_column_to_image_impl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_wmma.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_wmma.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_mx.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_dl.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_dl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_dl_multiple_d_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_dl_multiple_d_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_dl_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_dl_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_multiple_r_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_multiple_r_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_image_to_column_impl.hpp](include/ck/tensor_operation/gpu/device/impl/device_image_to_column_impl.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_gemm_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_gemm_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_softmax_gemm_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_softmax_gemm_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_fpAintB_gemm_wmma.hpp](include/ck/tensor_operation/gpu/grid/gridwise_fpAintB_gemm_wmma.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_multiple_d_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_multiple_d_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_wmma.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_wmma.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_mx.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_mx.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_mx_bpreshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_mx_bpreshuffle.hpp)
- [include/ck/tensor_operation/gpu/warp/wmma_gemm.hpp](include/ck/tensor_operation/gpu/warp/wmma_gemm.hpp)
- [include/ck/tensor_operation/gpu/warp/xdlops_gemm.hpp](include/ck/tensor_operation/gpu/warp/xdlops_gemm.hpp)
- [include/ck/utility/amd_xdlops.hpp](include/ck/utility/amd_xdlops.hpp)
- [include/ck/utility/dtype_vector.hpp](include/ck/utility/dtype_vector.hpp)
- [include/ck_tile/core/numeric/mxfp_scale.hpp](include/ck_tile/core/numeric/mxfp_scale.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm.hpp](include/ck_tile/ops/gemm/warp/warp_gemm.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_16bit_traits.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_16bit_traits.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_8bit_traits.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_8bit_traits.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_base_traits.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl_base_traits.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp)
- [include/ck_tile/ops/gemm/warp/warp_gemm_impl.hpp](include/ck_tile/ops/gemm/warp/warp_gemm_impl.hpp)
- [include/ck_tile/ops/gemm/warp/warp_wmma_gemm.hpp](include/ck_tile/ops/gemm/warp/warp_wmma_gemm.hpp)
- [library/include/ck/library/reference_tensor_operation/cpu/reference_gemm.hpp](library/include/ck/library/reference_tensor_operation/cpu/reference_gemm.hpp)
- [library/include/ck/library/reference_tensor_operation/cpu/reference_mx_gemm.hpp](library/include/ck/library/reference_tensor_operation/cpu/reference_mx_gemm.hpp)
- [test/ck_tile/warp_gemm/CMakeLists.txt](test/ck_tile/warp_gemm/CMakeLists.txt)
- [test/ck_tile/warp_gemm/test_f32_16x16x128_fp4.cpp](test/ck_tile/warp_gemm/test_f32_16x16x128_fp4.cpp)
- [test/ck_tile/warp_gemm/test_f32_32x16x128_fp4.cpp](test/ck_tile/warp_gemm/test_f32_32x16x128_fp4.cpp)
- [test/ck_tile/warp_gemm/test_f64_16x16x4_mfma.cpp](test/ck_tile/warp_gemm/test_f64_16x16x4_mfma.cpp)
- [test/ck_tile/warp_gemm/test_fp8_bf8_mfma_asymmetric_access.cpp](test/ck_tile/warp_gemm/test_fp8_bf8_mfma_asymmetric_access.cpp)
- [test/ck_tile/warp_gemm/test_gemm_util.hpp](test/ck_tile/warp_gemm/test_gemm_util.hpp)
- [test/ck_tile/warp_gemm/test_wmma_bf16f32_16x16x32.cpp](test/ck_tile/warp_gemm/test_wmma_bf16f32_16x16x32.cpp)
- [test/data_type/test_bf6.cpp](test/data_type/test_bf6.cpp)
- [test/data_type/test_fp6.cpp](test/data_type/test_fp6.cpp)
- [test/mx_mfma_op/mx_mfma_op.cpp](test/mx_mfma_op/mx_mfma_op.cpp)
- [test/mx_mfma_op/mx_mfma_op.hpp](test/mx_mfma_op/mx_mfma_op.hpp)
- [test/wmma_op/wmma_op_util.hpp](test/wmma_op/wmma_op_util.hpp)

</details>



This document describes the warp-level General Matrix Multiplication (GEMM) operations in the Composable Kernel (CK) library and their direct mapping to AMD GPU hardware instructions. Warp-level GEMM is the core computational unit within GEMM pipelines. It manages hardware-specific execution details, register allocation, and vectorization on a warp granularity to efficiently perform matrix-multiply-accumulate operations on AMD GPUs.

**Scope**: This page covers warp GEMM dispatch mechanisms, usage of MFMA/WMMA/SMFMAC hardware instructions, warp gemm attribute classes defining register and data layout, architecture-specific implementation details, and integration with CK’s buffer addressing and memory system. For broader GEMM scheduling and pipeline details, see [GEMM Pipelines and Scheduling Policies (4.1.6)](). For block-level GEMM, refer to [Standard GEMM Operations and Configuration (4.1.1)]().

---

## System Overview

Warp-level GEMM executes matrix multiplications on small fixed-size tile fragments cooperatively within a warp. AMD GPU warps (wavefronts) vary by architecture:

- **GFX9 / CDNA** : 64-thread wavefronts using a combination of Vector General Purpose Registers (VGPRs) and Accumulation General Purpose Registers (AGPRs).
- **GFX11 / GFX12 (RDNA3 / RDNA4)**: 32-thread wavefronts using VGPR-only WMMA instructions.

The CK library exposes a unified `WarpGemmDispatcher` abstraction that selects among different warp GEMM implementations according to the input/output data types, tile sizes, GPU architecture, sparsity features, and required data layout.

The core hardware instruction families exploited are:

- **MFMA (Matrix Fused Multiply-Add)** — native to GFX9/CDNA, supporting 64-thread wavefronts and hybrid VGPR/AGPR register usage.
- **WMMA (Wave MMA)** — used on RDNA architectures (GFX11/12), supporting 32-thread wavefronts with VGPR-only registers.
- **SMFMAC (Sparse MFMA)** — MFMA variants optimized for 2:4 structured sparsity on supported GFX942/GFX950 devices.

```mermaid
graph TB
    subgraph "High-Level Interface"
        Dispatcher["WarpGemmDispatcher<br/>Type, Tile, Arch selection"]
    end
    
    subgraph "Warp GEMM Implementations"
        MFMA["WarpGemmMfma*<br/>GFX9/CDNA, 64-thread waves"]
        WMMA["WarpGemmWmma*<br/>GFX11/12 RDNA, 32-thread waves"]
        SMFMAC["WarpGemmSmfmac*<br/>Sparse MFMA 2:4 sparsity"]
    end
    
    subgraph "Attribute Layer"
        MfmaAttr["WarpGemmAttributeMfma<br/>Register mapping & data layout"]
        WmmaAttr["WarpGemmAttributeWmma<br/>Traits & intrinsic control"]
    end
    
    subgraph "Hardware Instructions"
        MfmaInstr["MFMA Instructions<br/> eg. v_mfma_f32_32x32x8f16"]
        WmmaInstr["WMMA Instructions<br/> eg. v_wmma_f32_16x16x16_f16"]
        SmfmacInstr["SMFMAC Instr.<br/> eg. v_smfmac_f32_16x16x32_f16"]
    end

    Dispatcher --> MFMA
    Dispatcher --> WMMA
    Dispatcher --> SMFMAC

    MFMA --> MfmaAttr --> MfmaInstr
    WMMA --> WmmaAttr --> WmmaInstr
    SMFMAC --> MfmaAttr --> SmfmacInstr
```

**Figure:** Warp GEMM system architecture showing dispatcher directing to hardware-specific implementations through attribute layers that manage register allocation and data layout, culminating in specific GPU instructions.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-105](), [include/ck_tile/ops/gemm/warp/warp_gemm.hpp:1-88](), [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:1-181]()

---

## Warp GEMM Dispatcher

The `WarpGemmDispatcher` is a key C++ template struct that selects the optimal warp GEMM implementation variant at compile-time based on template parameters specifying data types, tile sizes, layout flags, and hardware features.

### Template Parameters

| Parameter                         | Description                                                              |
|----------------------------------|--------------------------------------------------------------------------|
| `AType, BType`                   | Input matrix element types (e.g., `half_t`, `bf16_t`, `fp8_t`, `int8_t`) |
| `AccType`                        | Accumulator data type (`float`, `int32_t`, etc.)                         |
| `MPerWave, NPerWave, KPerWave`  | Warp-level GEMM tile dimensions                                          |
| `TransposeC`                    | Whether the output accumulator matrix C distribution is transposed      |
| `SwizzleA`                     | Enables data swizzling for input A to optimize memory access patterns    |
| `UseStructuredSparsity`          | Enable structured sparsity acceleration                                |
| `AttrNumAccessA, AttrNumAccessB` | Access width (Single, Double, Quad) controlling instruction-level parallelism |

### Selected Dispatch Examples

The dispatcher maps these parameters to corresponding internal warp GEMM types that wrap MFMA, WMMA, or SMFMAC implementations. Examples include:

```mermaid
graph LR
    subgraph "FP16 Warp GEMM Dispatch"
        FP16_32x32x8["fp16, fp16, fp32, 32x32x8"] --> Impl_MfmaF16_32_32_8["WarpGemmMfmaF16F16F32M32N32K8"]
        FP16_32x32x16_TC["fp16, fp16, fp32, 32x32x16, TransposeC=true"] --> Impl_MfmaF16_32_32_16_TC["WarpGemmMfmaF16F16F32M32N32K16TransposedCDistribution"]
        FP16_16x16x16_WMMA["fp16, fp16, fp32, 16x16x16 (GFX11/12 WMMA)"] --> Impl_WmmaF16_16_16_16["WarpGemmWmma_f32_16x16x16_f16_f16"]
    end
    
    subgraph "FP8 Warp GEMM Dispatch"
        FP8_32x32x16["fp8, fp8, fp32, 32x32x16"] --> Impl_MfmaF8_32_32_16["WarpGemmMfmaFp8Fp8F32M32N32K16"]
        FP8_16x16x128_TC["fp8, fp8, fp32, 16x16x128, TransposeC=true"] --> Impl_MfmaF8_16_16_128_TC["WarpGemmMfmaF32_16x16x128_fp8_fp8_CTransposed"]
    end
```

The dispatcher logic handles asymmetry in NumAccess (different numbers of loading instructions per input matrix), transpose distributions, and architecture-specific specializations transparently.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:33-105](), [include/ck_tile/ops/gemm/warp/warp_gemm.hpp:10-60]()

---

## Hardware Instruction Families

### MFMA (Matrix Fused Multiply-Add)

MFMA instructions are the fundamental matrix multiply-accumulate instructions on AMD GFX9 and CDNA architectures. They run on 64-thread wavefronts and support mixed VGPR/AGPR register allocation to optimize performance and resource pressure.

| Instruction                       | Tile Size (M×N×K)       | Input Types          | Output Type     | Wave Size | Notes                         |
|---------------------------------|-------------------------|----------------------|-----------------|-----------|-------------------------------|
| `v_mfma_f32_32x32x1f32`         | 32×32×1                 | fp32                 | fp32            | 64        | Basic FP32 MFMA               |
| `v_mfma_f32_32x32x8f16`         | 32×32×8                 | fp16                 | fp32            | 64        | FP16 to FP32 accumulator     |
| `v_mfma_f32_16x16x16f16`        | 16×16×16                | fp16                 | fp32            | 64        | Intermediate FP16 precision   |
| `v_mfma_f32_32x32x16bf16`       | 32×32×16                | bf16                 | fp32            | 64        | BF16 inputs with FP32 output |
| `v_mfma_f32_16x16x128f8f6f4`    | 16×16×128               | fp8/fp6/fp4           | fp32            | 64        | High throughput low-bit packed|
| `v_mfma_scale_f32_16x16x128f8f6f4` | 16×16×128             | fp8/fp6/fp4 + scales | fp32            | 64        | Micro-scale supported variant |
| `v_mfma_i32_32x32x16i8`         | 32×32×16                | int8 (signed)        | int32           | 64        | Integer ISA                  |

#### MFMA Register Allocation Modes

MFMA operand registers are configurable between VGPR and AGPR classes to balance throughput and register pressure. The enum `WGAttrCtlEnum` defines modes:

| Mode        | Description                                  |
|-------------|----------------------------------------------|
| `Raw_vvv`   | C, A, B all in VGPR                         |
| `Raw_vaa`   | C in VGPR, A and B in AGPR                   |
| `Raw_vav`   | C in VGPR, A in AGPR, B in VGPR              |
| `Raw_vva`   | C in VGPR, A in VGPR, B in AGPR              |
| `Raw_avv`   | C in AGPR accumulator, A and B in VGPR      |

Assembly instruction snippets reflect these modes:

```mermaid
graph TB
    VVV["Raw_vvv (VGPR C,A,B)"] --> ASM_VVV["v_mfma_f32_32x32x8f16 v[...], v[...], v[...], v[...]"]
    VAA["Raw_vaa (VGPR C, AGPR A,B)"] --> ASM_VAA["v_mfma_f32_32x32x8f16 v[...], a[...], a[...], v[...]"]
    AVV["Raw_avv (AGPR C, VGPR A,B)"] --> ASM_AVV["v_mfma_f32_32x32x8f16 a[...], v[...], v[...], a[...]"]
```

This flexibility allows tuning the warp gemm for balancing VGPR and AGPR usage and matching the requirements of specific matrix instruction operations.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:17-66](), [include/ck_tile/core/arch/mma/mfma/mfma_gfx9.hpp:1-150]()


---

### WMMA (Wave MMA)

WMMA is AMD’s matrix multiply-accumulate extension available on RDNA3/4 (GFX11/GFX12), operating on 32-thread wavefronts and using VGPR-only registers. WMMA primarily supports fp16, bf16, int8, and more recently fp8 and bf8 low-precision formats.

| Instruction                              | Tile Size        | Input Types          | Output Type  | Architecture |
|----------------------------------------|------------------|----------------------|--------------|--------------|
| `v_wmma_f32_16x16x16_f16_gfx12`        | 16×16×16         | fp16                 | fp32         | GFX12        |
| `v_wmma_f32_16x16x16_bf16_gfx12`       | 16×16×16         | bf16                 | fp32         | GFX12        |
| `v_wmma_i32_16x16x16_iu8_gfx12`        | 16×16×16         | uint8/int8           | int32        | GFX12        |
| Low precision variants for fp8 and bf8 are also supported. |                  |                      |              |              |

The trait-based implementation `WarpGemmAttributeWmmaImpl` uses classes such as `WmmaTraits` to expose instruction and data layout details.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl.hpp:1-166](),  
[include/ck_tile/ops/gemm/warp/warp_wmma_gemm.hpp:1-100] (inferred)

---

### SMFMAC (Sparse MFMA)

SMFMAC instructions target matrix multiplies with structured 2:4 sparsity (half zeros in every group of 4 elements in the A matrix), doubling throughput by skipping zero operands. These are supported on GFX942/GFX950 devices.

| Instruction                     | Tile Size     | Sparsity Type        | Throughput |
|--------------------------------|---------------|----------------------|------------|
| `v_smfmac_f32_16x16x32_f16`    | 16×16×32      | 2:4 sparse in A matrix | 2× K lanes |
| `v_smfmac_f32_32x32x16_f16`    | 32×32×16      | 2:4 sparse in A matrix | 2× K lanes |

The implementations provide an additional `idx` mask parameter representing bitmasks controlling the sparse multiply.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_smfmac_impl.hpp:1-80](),  
[include/ck_tile/core/arch/mma/sparse/mfma/sparse_gfx9.hpp:1-153]()

---

## MFMA Implementation Details

### Conceptual MFMA Operation

A typical MFMA warp gemm performs:

```
C[m, n] += A[m, k] * B[k, n]
```

Where `A`, `B`, and `C` are represented as vector registers distributed across the warp threads. The hardware MFMA instruction performs multiply-accumulate on vector fragments and updates accumulators in place.

```mermaid
graph LR
    A_VRegs["Registers: A input vectors (VGPR/AGPR)"]
    B_VRegs["Registers: B input vectors (VGPR/AGPR)"]
    C_VRegs["Registers: C accumulator registers"]
    MFMA_Instr["MFMA Intrinsic<br/>__builtin_amdgcn_mfma_*"]

    A_VRegs --> MFMA_Instr
    B_VRegs --> MFMA_Instr
    C_VRegs --> MFMA_Instr
    MFMA_Instr --> C_VRegs
```

### Example: FP16 32×32×8 MFMA

- Each thread holds 4 FP16 elements for the A matrix (total M=32, K=8).
- Each thread holds 4 FP16 elements for the B matrix (total K=8, N=32).
- Each thread accumulates 16 FP32 elements for the C matrix (total 32×32).

The warp gemm attribute `WarpGemmAttributeMfmaImplF16F16F32M32N32K8` defines this data layout and vector sizes.

```mermaid
graph TB
    A_Data["A Data: fp16 4 elements per thread"] --> MfmaAttr["WarpGemmAttributeMfmaImplF16F16F32M32N32K8"]
    B_Data["B Data: fp16 4 elements per thread"] --> MfmaAttr
    C_Data["C Data: fp32 16 elements per thread"] --> MfmaAttr
    MfmaAttr --> BuiltinCall["MFMA Built-in Instruction<br/>__builtin_amdgcn_mfma_f32_32x32x8f16"]
```

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:267-354]()

---

### High-Throughput Low-Precision MFMA: FP8/FP6/FP4 16×16×128

To support recent mixed-precision use cases, a 16×16×128 MFMA variant is implemented for packed FP8/FP6/FP4 formats, often with scale metadata to support dynamic scaling (microscaling):

- Tile size: M=16, N=16, K=128
- A and B inputs: packed 16 elements per thread, low-bit precision formats (fp8, bf8, fp6, fp4)
- C output: 4 FP32 elements accumulated per thread
- Optional scaling metadata passed as additional int32 scale parameters per input vector element.

```mermaid
graph LR
    A_FP8["A: fp8x16 per thread"] --> MfmaInstrStd["mfma_f32_16x16x128f8f6f4"]
    B_FP8["B: fp8x16 per thread"] --> MfmaInstrStd
    C_FP32["C: fp32x4 per thread"] --> MfmaInstrStd
    
    A_FP8_Scale["Optional A scale: e8m0_bexp_t"] --> MfmaInstrScale["mfma_scale_f32_16x16x128f8f6f4"]
    B_FP8_Scale["Optional B scale: e8m0_bexp_t"] --> MfmaInstrScale
    
    MfmaInstrStd --> Output["FP32 C Accumulator"]
    MfmaInstrScale --> Output
```

These packed low-bit GEMMs represent the cutting edge of hardware utilization on AMD MI300-class GPUs.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:1780-1900]()

---

## Architecture-Specific Implementation

The dispatch and warp GEMM attribute layers use architectures detected via macros such as `__gfx908__`, `__gfx90a__`, `__gfx942__`, `__gfx950__`, `__gfx11__`, `__gfx12__`, and `__gfx125__`. This facilitates compiling in or out specific implementations and instruction wrappers according to hardware capabilities.

```mermaid
graph TB
    ArchDetect["Compile-time Architecture Detection"]
    GFX9_CDNA["GFX9 / CDNA (MI100/MI200/MI300)\n- MFMA 64-thread waves\n- AGPR/VGPR usage\n- Scale-MFMA support"]
    RDNA11["GFX11 (RDNA3)\n- WMMA, 32-thread waves\n- VGPR only"]
    RDNA12["GFX12 (RDNA4)\n- WMMA, 32-thread waves\n- FP8/BF8 support"]

    ArchDetect --> GFX9_CDNA
    ArchDetect --> RDNA11
    ArchDetect --> RDNA12
```

Different warp gemm types and dispatcher specializations select hardware instructions and attribute layouts appropriate for these GPU generations.

Sources:  
[include/ck_tile/core/config.hpp:1-50](), [include/ck_tile/core/arch/arch.hpp:50-160](), [include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:20-100]()

---

## Warp GEMM Attributes and NumAccess Feature

Warp GEMM attribute classes encapsulate instruction-level details including number of accesses to A and B elements per K iteration (`NumAccess`), register mapping, vector lengths per lane, and data partitioning scheme.

The enum `WGAttrNumAccessEnum` controls instruction-level widening:

| Mode          | Description                          |
|---------------|------------------------------------|
| `Single`      | Single register group access per `kABKPerLane` width |
| `Double`      | Double register groups accessed per iteration |
| `Quad`        | Quadruple register groups access (unrolled K) |

Increasing `NumAccess` enables instruction-level parallelism by fetching larger data blocks per iteration, improving throughput while increasing VGPR/AGPR usage.

```mermaid
graph LR
    NumAccessSingle["Single: 1 access"]
    NumAccessDouble["Double: 2 accesses"]
    NumAccessQuad["Quad: 4 accesses"]
    WarpGemmAttribute["WarpGemmAttribute methods handle data and register layout"]

    NumAccessSingle --> WarpGemmAttribute
    NumAccessDouble --> WarpGemmAttribute
    NumAccessQuad --> WarpGemmAttribute
```

This feature is particularly leveraged in MFMA implementations for fp16 and bf16 instructions.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp:1-180]()

---

## TransposeC Output Distribution

The `TransposeC` template boolean in dispatch specifies if the output accumulator matrix distribution should be transposed relative to the standard layout. This affects how output fragments are laid out across the warp lanes and is used to match epilogue memory access patterns optimized for column-major output or swizzled loads/stores.

```mermaid
graph TB
    NormalCDist["Normal C Distribution Layout:<br/> (M_lanes, N_lanes) × (M_per_lane, N_per_lane)"]
    TransposedCLayout["Transposed C Distribution Layout:<br/> (N_lanes, M_lanes) × (N_per_lane, M_per_lane)"]
    
    AttrNormal["WarpGemmAttributeMfma Normal"]
    AttrTransposed["WarpGemmAttributeMfma TransposedC"]

    AttrNormal --> NormalCDist
    AttrTransposed --> TransposedCLayout
```

The attribute implementations for MFMA differ by adjusting lane and per-lane distributions of vector components accordingly.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm.hpp:200-280](), [include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp:250-350]()

---

## Integration With Buffer Addressing and Memory

Warp GEMM operations interact closely with the buffer addressing abstraction in CK, which handles AMD-specific memory access intrinsics, global/LDS address translation, and vectorized loads/stores.

```mermaid
graph TB
    GlobalMem["Global Memory<br/>Input matrices A, B tiles"]
    LDS["Local Data Share (LDS)<br/>Shared tile buffers"]
    LoadTile["buffer_load<br/>Load input tiles to VGPR/AGPR"]
    StoreTile["buffer_store<br/>Store results to memory"]

    VGPR["VGPR: Vector General-Purpose Registers<br/>Hold A, B inputs and C accumulators"]
    AGPR["AGPR: Accumulation Registers (GFX9 only)"]

    GlobalMem --> LoadTile --> VGPR
    LDS --> LoadTile --> VGPR
    VGPR --> WarpGemm
    AGPR --> WarpGemm
    WarpGemm --> VGPR
    WarpGemm --> AGPR
    VGPR --> StoreTile --> GlobalMem
    StoreTile --> LDS
```

Memory access instructions are leveraged for efficient warp-level loads and stores from global and LDS memory with support for vectorized and swizzled addressing.

Sources:  
[include/ck_tile/core/arch/amd_buffer_addressing.hpp:1-90](), [include/ck/utility/dynamic_buffer.hpp:1-100]()

---

## Post-NOP Handling for MFMA Instructions

Due to certain AMD hardware pipeline constraints, some MFMA instructions require a small number of `s_nop` instructions immediately following their execution to avoid hazards.

An example macro implementation for MFMA call with `post_nop`:

```cpp
if constexpr(post_nop_)
{
    asm volatile("v_mfma_f32_32x32x8f16 %0, %1, %2, %3 ; s_nop 3\n"
                 : "+v"(c_vec)
                 : "v"(a_vec), "v"(b_vec), "v"(c_vec));
}
else
{
    asm volatile("v_mfma_f32_32x32x8f16 %0, %1, %2, %3\n"
                 : "+v"(c_vec)
                 : "v"(a_vec), "v"(b_vec), "v"(c_vec));
}
```

The boolean `post_nop_` is set based on the specific MFMA variant and targeted GPU architecture.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:20-62]()

---

## Data Type Support Summary Across Architectures

| Input A × B           | Acc Type | GFX9 (MFMA) | RDNA11 (WMMA) | RDNA12 (WMMA) | Instruction Family     |
|-----------------------|----------|-------------|---------------|----------------|-----------------------|
| fp32 × fp32           | fp32     | ✓           | -             | -              | MFMA                  |
| fp16 × fp16           | fp32     | ✓           | ✓             | ✓              | MFMA, WMMA            |
| bf16 × bf16           | fp32     | ✓           | ✓             | ✓              | MFMA, WMMA            |
| fp8 × fp8             | fp32     | ✓ (GFX94+)  | -             | ✓              | MFMA, WMMA            |
| bf8 × bf8             | fp32     | ✓ (GFX94+)  | -             | ✓              | MFMA, WMMA            |
| fp8 × bf8             | fp32     | ✓ (GFX94+)  | -             | ✓              | MFMA, WMMA            |
| fp6 × fp6             | fp32     | ✓ (GFX950)  | -             | -              | MFMA                  |
| fp4 × fp4             | fp32     | ✓ (GFX950)  | -             | -              | MFMA                  |
| int8 × int8           | int32    | ✓           | ✓             | ✓              | MFMA, WMMA            |
| fp64 × fp64           | fp64     | ✓ (CDNA2/3) | -             | -              | MFMA                  |

---

## Typical Warp GEMM Usage Flow

Typical usage inside a warp GEMM pipeline invocation proceeds as:

```mermaid
sequenceDiagram
    participant Pipeline
    participant Dispatcher as WarpGemmDispatcher
    participant Attribute as WarpGemmAttribute (MFMA/WMMA/SMFMAC)
    participant HW_Instructions as Hardware_Builtin_Intrinsic

    Pipeline->>Dispatcher: Instantiate warp GEMM with parameters
    Dispatcher->>Attribute: Instantiate attribute class (register layout, NumAccess, traits)

    loop Over K-Partitions in warp tile
        Pipeline->>Attribute: Load A and B fragments into registers
        Attribute->>HW_Instructions: Call intrinsic MFMA/WMMA/SMFMAC instruction
        HW_Instructions-->>Attribute: Update C accumulators
    end

    Attribute-->>Pipeline: Return C fragment accumulators
```

This modular layering cleanly separates high-level pipeline control and data loading from low-level hardware instruction invocation and register management.

Sources:  
[include/ck_tile/ops/gemm/warp/warp_gemm.hpp:1-88]()

---

This warp-level GEMM abstraction enables the CK library to efficiently harness AMD GPU matrix instructions with a unified and extensible interface, supporting evolving GPU architectures, diverse data types, and advanced features such as structured sparsity and microscaling.

# End of Section 4.1.5: Warp-Level GEMM and Hardware Instructions

---

# References and Sources

- include/ck_tile/ops/gemm/warp/warp_gemm_dispatcher.hpp:1-105  
- include/ck_tile/ops/gemm/warp/warp_gemm.hpp:1-88  
- include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma_impl.hpp:1-181  
- include/ck_tile/ops/gemm/warp/warp_gemm_attribute_mfma.hpp:1-180  
- include/ck_tile/core/arch/mma/mfma/mfma_gfx9.hpp:1-150  
- include/ck_tile/ops/gemm/warp/warp_gemm_smfmac_impl.hpp:1-80  
- include/ck_tile/core/arch/mma/sparse/mfma/sparse_gfx9.hpp:1-153  
- include/ck_tile/ops/gemm/warp/warp_gemm_attribute_wmma_impl.hpp:1-166  
- include/ck_tile/core/config.hpp:1-50  
- include/ck_tile/core/arch/arch.hpp:50-160  
- include/ck_tile/core/arch/amd_buffer_addressing.hpp:1-90  
- include/ck/utility/dynamic_buffer.hpp:1-100

---

