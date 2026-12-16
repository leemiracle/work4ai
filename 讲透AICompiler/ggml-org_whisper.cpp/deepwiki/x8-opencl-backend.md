<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page OpenCL Backend · fetched 2026-11-17 -->

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-opencl/CMakeLists.txt](ggml/src/ggml-opencl/CMakeLists.txt)
- [ggml/src/ggml-opencl/fa_tune.h](ggml/src/ggml-opencl/fa_tune.h)
- [ggml/src/ggml-opencl/ggml-opencl.cpp](ggml/src/ggml-opencl/ggml-opencl.cpp)
- [ggml/src/ggml-opencl/kernels/add_id.cl](ggml/src/ggml-opencl/kernels/add_id.cl)
- [ggml/src/ggml-opencl/kernels/clamp.cl](ggml/src/ggml-opencl/kernels/clamp.cl)
- [ggml/src/ggml-opencl/kernels/concat.cl](ggml/src/ggml-opencl/kernels/concat.cl)
- [ggml/src/ggml-opencl/kernels/cpy.cl](ggml/src/ggml-opencl/kernels/cpy.cl)
- [ggml/src/ggml-opencl/kernels/cvt.cl](ggml/src/ggml-opencl/kernels/cvt.cl)
- [ggml/src/ggml-opencl/kernels/diag_mask_inf.cl](ggml/src/ggml-opencl/kernels/diag_mask_inf.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_repack.cl](ggml/src/ggml-opencl/kernels/flash_attn_repack.cl)
- [ggml/src/ggml-opencl/kernels/gelu.cl](ggml/src/ggml-opencl/kernels/gelu.cl)
- [ggml/src/ggml-opencl/kernels/gemm_noshuffle_q4_1_f32.cl](ggml/src/ggml-opencl/kernels/gemm_noshuffle_q4_1_f32.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/get_rows.cl](ggml/src/ggml-opencl/kernels/get_rows.cl)
- [ggml/src/ggml-opencl/kernels/glu.cl](ggml/src/ggml-opencl/kernels/glu.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_l4_lm.cl](ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_l4_lm.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_f32_f32_l4_lm.cl](ggml/src/ggml-opencl/kernels/mul_mm_f32_f32_l4_lm.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_q8_0_f32_l4_lm.cl](ggml/src/ggml-opencl/kernels/mul_mm_q8_0_f32_l4_lm.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl](ggml/src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_mxfp4_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_mxfp4_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32_flat.cl](ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32_flat.cl)
- [ggml/src/ggml-opencl/kernels/pad.cl](ggml/src/ggml-opencl/kernels/pad.cl)
- [ggml/src/ggml-opencl/kernels/repeat.cl](ggml/src/ggml-opencl/kernels/repeat.cl)
- [ggml/src/ggml-opencl/kernels/scale.cl](ggml/src/ggml-opencl/kernels/scale.cl)
- [ggml/src/ggml-opencl/kernels/set_rows.cl](ggml/src/ggml-opencl/kernels/set_rows.cl)
- [ggml/src/ggml-opencl/kernels/tanh.cl](ggml/src/ggml-opencl/kernels/tanh.cl)
- [ggml/src/ggml-opencl/kernels/transpose.cl](ggml/src/ggml-opencl/kernels/transpose.cl)
- [ggml/src/ggml-opencl/kernels/unary_ext.cl](ggml/src/ggml-opencl/kernels/unary_ext.cl)
- [ggml/src/ggml-opencl/kernels/upscale.cl](ggml/src/ggml-opencl/kernels/upscale.cl)

</details>



## Purpose and Scope

The OpenCL backend provides hardware acceleration for GGML tensor operations on GPUs and other compute devices that support OpenCL. It targets multi-vendor GPU compatibility, including AMD, Intel, ARM Mali, and Qualcomm Adreno GPUs. The backend compiles and executes OpenCL C kernels at runtime to accelerate matrix multiplications, element-wise operations, normalization, attention operations, and Mixture of Experts (MoE) layers.

For other GPU backends with vendor-specific optimizations, see [CUDA Backend]() for NVIDIA GPUs, [Vulkan Backend]() for cross-platform GPU support, [Metal Backend]() for Apple Silicon, and [SYCL Backend]() for Intel GPUs.

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:10-75]()

## Backend Architecture

The OpenCL backend integrates into the GGML backend registry system as a dynamically loadable compute backend. It provides a device-agnostic interface that dispatches operations to OpenCL compute units while supporting vendor-specific optimizations, particularly for Qualcomm Adreno and Intel GPUs.

```mermaid
graph TB
    subgraph "GGML Backend System"
        SCHED["ggml_backend_sched<br/>Operation Scheduler"]
        REG["Backend Registry"]
    end
    
    subgraph "OpenCL Backend [ggml-opencl.cpp]"
        DEV_CTX["ggml_backend_opencl_device_context<br/>Device Management"]
        BACK_CTX["ggml_backend_opencl_context<br/>Runtime Context"]
        
        subgraph "Kernel Management"
            LOAD["load_cl_kernels()<br/>Kernel Loading"]
            CACHE["cl-program-cache.cpp<br/>Binary Compilation Caching"]
            BUILD["build_program_from_source()<br/>Program Compilation"]
            PROGRAMS["cl_program handles"]
            KERNELS["cl_kernel handles"]
        end
        
        subgraph "Operation Dispatch"
            COMPUTE["ggml_cl_compute_forward()<br/>Main Dispatcher"]
            NOSHUFFLE["Noshuffle Quantized GEMV/GEMM"]
            MOE["MoE Kernels & Routing"]
            ATTN["Flash Attention Kernels"]
            NORM["Normalization & Activations"]
        end
        
        subgraph "Device Detection"
            GPU_FAM["GPU_FAMILY Detection<br/>ADRENO/INTEL/UNKNOWN"]
            ADRENO_GEN["ADRENO_GPU_GEN<br/>A7X/A8X/X1E"]
            COMPILER_VER["Compiler Version<br/>E031/DX"]
        end
    end
    
    subgraph "OpenCL Runtime"
        CL_CTX["cl_context"]
        CL_QUEUE["cl_command_queue"]
        CL_DEV["cl_device_id"]
        CL_PLAT["cl_platform_id"]
    end
    
    subgraph "Profiling [GGML_OPENCL_PROFILING]"
        PROF_INFO["ProfilingInfo Vector"]
        CSV_OUT["cl_profiling.csv"]
        JSON_OUT["cl_trace.json"]
    end
    
    SCHED --> REG
    REG --> DEV_CTX
    DEV_CTX --> BACK_CTX
    BACK_CTX --> COMPUTE
    
    BACK_CTX --> LOAD
    LOAD --> CACHE
    CACHE --> BUILD
    BUILD --> PROGRAMS
    PROGRAMS --> KERNELS
    
    COMPUTE --> NOSHUFFLE
    COMPUTE --> MOE
    COMPUTE --> ATTN
    COMPUTE --> NORM
    
    BACK_CTX --> GPU_FAM
    GPU_FAM --> ADRENO_GEN
    GPU_FAM --> COMPILER_VER
    
    BACK_CTX --> CL_CTX
    BACK_CTX --> CL_QUEUE
    DEV_CTX --> CL_DEV
    DEV_CTX --> CL_PLAT
    
    BACK_CTX --> PROF_INFO
    PROF_INFO -.-> CSV_OUT
    PROF_INFO -.-> JSON_OUT
    
    KERNELS --> CL_QUEUE
```

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:331-663](), [ggml/src/ggml-opencl/CMakeLists.txt:1-12]()

## Backend Context and Device Management

The OpenCL backend maintains two primary context structures that manage device state and runtime resources.

### Device Context Structure

```mermaid
graph LR
    subgraph "ggml_backend_opencl_device_context"
        PLATFORM["cl_platform_id platform"]
        DEVICE["cl_device_id device"]
        PNAME["string platform_name"]
        DNAME["string device_name"]
        DTYPE["cl_device_type device_type"]
        DVER["string device_version"]
        BCTX["backend_ctx pointer"]
        BUFTYPE["buffer_type"]
        CONTEXT["cl_context context"]
    end
    
    PLATFORM --> DEVICE
    DEVICE --> CONTEXT
    BCTX --> CONTEXT
```

The device context stores platform and device identification information, including device name for GPU family detection. Each device context links to a backend context that manages the actual OpenCL runtime state.

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:333-350]()

### Backend Context Structure

The `ggml_backend_opencl_context` structure maintains the active OpenCL runtime state, compiled programs, and kernel handles:

| Component | Type | Purpose |
|-----------|------|---------|
| `device` | `cl_device_id` | OpenCL device handle [ggml/src/ggml-opencl/ggml-opencl.cpp:355]() |
| `context` | `cl_context` | OpenCL context for the device [ggml/src/ggml-opencl/ggml-opencl.cpp:356]() |
| `queue` | `cl_command_queue` | Command queue for kernel execution [ggml/src/ggml-opencl/ggml-opencl.cpp:357]() |
| `program_*` | `cl_program` | Compiled program objects [ggml/src/ggml-opencl/ggml-opencl.cpp:379-463]() |
| `kernel_*` | `cl_kernel` | Executable kernel objects [ggml/src/ggml-opencl/ggml-opencl.cpp:379-521]() |
| `gpu_family` | `GPU_FAMILY` | Detected GPU family (`ADRENO`/`INTEL`/`UNKNOWN`) [ggml/src/ggml-opencl/ggml-opencl.cpp:359]() |
| `adreno_gen` | `ADRENO_GPU_GEN` | Adreno GPU generation (`A7X`/`A8X`/`X1E`) [ggml/src/ggml-opencl/ggml-opencl.cpp:360]() |
| `fp16_support` | `bool` | Half-precision floating point support [ggml/src/ggml-opencl/ggml-opencl.cpp:365]() |
| `profiling_info` | `vector<ProfilingInfo>` | Performance profiling data [ggml/src/ggml-opencl/ggml-opencl.cpp:611]() |

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:353-663]()

### GPU Family and Feature Detection

The backend detects GPU vendor and generation to enable optimizations:

```mermaid
graph TB
    START["Device Detection"]
    
    GET_NAME["Get device_name from<br/>CL_DEVICE_NAME"]
    
    CHECK_ADRENO{"Contains 'Adreno'?"}
    CHECK_INTEL{"Contains 'Intel'?"}
    
    ADRENO_FAM["GPU_FAMILY = ADRENO"]
    INTEL_FAM["GPU_FAMILY = INTEL"]
    UNKNOWN_FAM["GPU_FAMILY = UNKNOWN"]
    
    ADRENO_GEN["get_adreno_gpu_gen()<br/>Check for 730/740/750/830/X1"]
    COMPILER["get_adreno_cl_compiler_version()<br/>Parse E031 or DX version"]
    
    FEATURES["Detect Features:<br/>fp16_support<br/>has_vector_subgroup_broadcast<br/>non_uniform_workgroups"]
    
    START --> GET_NAME
    GET_NAME --> CHECK_ADRENO
    CHECK_ADRENO -->|Yes| ADRENO_FAM
    CHECK_ADRENO -->|No| CHECK_INTEL
    CHECK_INTEL -->|Yes| INTEL_FAM
    CHECK_INTEL -->|No| UNKNOWN_FAM
    
    ADRENO_FAM --> ADRENO_GEN
    ADRENO_GEN --> COMPILER
    
    ADRENO_FAM --> FEATURES
    INTEL_FAM --> FEATURES
    UNKNOWN_FAM --> FEATURES
```

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:87-126](), [ggml/src/ggml-opencl/ggml-opencl.cpp:222-264]()

## Kernel Compilation, Loading, and Caching

To mitigate long online compilation times typical of OpenCL drivers, the backend integrates compilation caching (`cl-program-cache.cpp` / `cl-program-cache.h`) alongside embedded source options.

### Kernel Loading and Caching Flow

```mermaid
graph TB
    START["load_cl_kernels()<br/>Backend Initialization"]
    
    CHECK_CACHE["cl_program_cache_load()<br/>Check cached binary"]
    
    CACHE_HIT{"Cache Hit?"}
    
    LOAD_BIN["clCreateProgramWithBinary()"]
    
    COMPILE["clCreateProgramWithSource()<br/>clBuildProgram()"]
    
    STORE_CACHE["cl_program_cache_save()<br/>Store compiled binary"]
    
    CREATE_KERNELS["clCreateKernel()<br/>Extract kernel handles"]
    
    START --> CHECK_CACHE
    CHECK_CACHE --> CACHE_HIT
    CACHE_HIT -->|Yes| LOAD_BIN
    CACHE_HIT -->|No| COMPILE
    COMPILE --> STORE_CACHE
    LOAD_BIN --> CREATE_KERNELS
    STORE_CACHE --> CREATE_KERNELS
```

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:16-17](), [ggml/src/ggml-opencl/CMakeLists.txt:6-10]()

## Noshuffle Quantized GEMM and GEMV Kernels

The OpenCL backend implements specialized "noshuffle" quantized matrix multiplication (`gemm_noshuffle_*`) and matrix-vector (`gemv_noshuffle_*`) kernels. Unlike conventional backends that require costly preprocessing or layout transposition (shuffling) of weights at runtime, noshuffle kernels operate directly on standard GGUF block formats (such as `Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0`, `Q4_K`, `Q5_K`, `Q6_K`, and `IQ4_NL`).

### Key Mechanics of Noshuffle Kernels
- **Subgroup Broadcasts & Dot Products:** They leverage OpenCL subgroup extensions (`cl_khr_subgroups`, `cl_qcom_reqd_sub_group_size`, `cl_khr_integer_dot_product`) to perform warp/wave-level reductions and hardware accelerated `dp4a` dot-products where available [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:1-8](), [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:2-5]().
- **Split-K Decodes:** For small-M decode GEMVs (e.g., batch size 1 generation), kernels like `kernel_gemv_noshuffle_q8_0_f32_splitk` partition the K-dimension across multiple subgroups and workgroups, resolving under-occupation on high-core-count GPUs [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q8_0_f32.cl:121-140]().

Sources: [ggml/src/ggml-opencl/CMakeLists.txt:135-193](), [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:1-32]()

## Mixture of Experts (MoE) Kernels

For models featuring Mixture of Experts architectures, the backend provides dedicated MoE routing, sorting, and GEMM/GEMV kernels:
- **Expert Sorting & Reordering:** Kernels like `moe_sort_by_expert`, `moe_reorder_b`, and `moe_reorder_quant_a_q8_1` group activation vectors by target expert to maximize tensor core and arithmetic unit efficiency [ggml/src/ggml-opencl/CMakeLists.txt:134-155]().
- **MoE GEMM/GEMV:** Specialized operations (`gemm_moe_q4_0_f32_ns`, `gemm_moe_q4_0_q8_1_dp4a`, `gemv_moe_q4_0_f32_ns`, `gemm_moe_mxfp4_f32`) execute expert weight computations concurrently or sequentially depending on batch dimensions [ggml/src/ggml-opencl/CMakeLists.txt:120-153]().
- **Combination:** `moe_combine` aggregates expert output tensors weighted by gating routing probabilities [ggml/src/ggml-opencl/CMakeLists.txt:154]().

Sources: [ggml/src/ggml-opencl/CMakeLists.txt:120-155]()

## Flash Attention Implementation

Flash Attention is implemented across multiple precision and quantization combinations (`flash_attn_f32`, `flash_attn_f16`, `flash_attn_f32_f16`, `flash_attn_f32_q4_0`, `flash_attn_f32_q8_0`) to eliminate high global memory round-trips for the $O(N^2)$ attention matrix.

### Flash Attention Data Flow

```mermaid
graph TB
    subgraph "Inputs"
        Q["Query Tensor (Q)"]
        K["Key Tensor (K) [FP16 / Q4_0 / Q8_0]"]
        V["Value Tensor (V)"]
        MASK["Causal / ALiBi Mask"]
    end
    
    subgraph "Workgroup Tile Processing (BLOCK_M x BLOCK_N)"
        LOAD_KV["Load K, V Tiles into __local memory"]
        COMPUTE_QW["Compute Q * K^T dot products<br/>with scaling & softcap"]
        MASK_APPLY["Apply ALiBi slopes & Causal Mask"]
        ONLINE_SOFTMAX["Online Softmax scaling & m_i, l_i updates"]
        ACC_V["Accumulate weighted V into o_acc"]
    end
    
    subgraph "Output"
        DST["Output Tensor (O)"]
    end
    
    Q --> LOAD_KV
    K --> LOAD_KV
    V --> LOAD_KV
    MASK --> MASK_APPLY
    
    LOAD_KV --> COMPUTE_QW
    COMPUTE_QW --> MASK_APPLY
    MASK_APPLY --> ONLINE_SOFTMAX
    ONLINE_SOFTMAX --> ACC_V
    ACC_V --> DST
```

### Key Flash Attention Features
- **Tiled Shared Memory Loading:** Queries, Keys, and Values are loaded into `__local` memory blocks (`l_k`, `l_v`) to reuse data across threads in a workgroup [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl:118-151]().
- **Quantized Key-Value Support:** Flash attention kernels support quantized K/V states (such as `q4_0` and `q8_0`), dequantizing on-the-fly or leveraging integer dot-product instructions (`FA_HAVE_INT_DOT`) to preserve memory bandwidth on mobile GPUs [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:2-77]().
- **ALiBi and Soft-Cap Support:** Built-in calculation of ALiBi slope offsets (`get_alibi_slope`) and logit soft-capping directly inside the attention kernel [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl:33-43]().

Sources: [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl:1-176](), [ggml/src/ggml-opencl/kernels/flash_attn_f16.cl:1-174](), [ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl:1-202](), [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:1-181]()

## Adreno and Intel GPU Optimizations

The backend includes specialized code paths and compilation parameters depending on the target GPU family:
- **Qualcomm Adreno:** Utilizes extension pragmas (`cl_qcom_reqd_sub_group_size`, `cl_qcom_subgroup_shuffle`), constant memory loading (`cl_qcom_subgroup_constant_load`), and wave-pair arithmetic optimizations [ggml/src/ggml-opencl/kernels/cvt.cl:13-18](), [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:4-8]().
- **Intel GPUs:** Utilizes Intel subgroup extensions (`cl_intel_subgroups`, `intel_reqd_sub_group_size`) and 16/32 element subgroup size tuning [ggml/src/ggml-opencl/kernels/cvt.cl:8-12](), [ggml/src/ggml-opencl/kernels/rms_norm.cl:1-20]().

Sources: [ggml/src/ggml-opencl/kernels/cvt.cl:1-19](), [ggml/src/ggml-opencl/kernels/rms_norm.cl:1-20]()

## Profiling and Performance Analysis

When compiled with `GGML_OPENCL_PROFILING` enabled, the backend collects detailed timing information for every kernel execution [ggml/src/ggml-opencl/CMakeLists.txt:14-17]().

### Profiling Metadata
The backend context tracks performance using a `profiling_info` vector [ggml/src/ggml-opencl/ggml-opencl.cpp:611](). It captures:
- **Kernel Name**: The specific OpenCL function executed.
- **Execution Duration**: Time taken on the device.
- **Workgroup Sizes**: Global and local sizes for performance tuning.

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:524-624](), [ggml/src/ggml-opencl/CMakeLists.txt:14-17]()

---

