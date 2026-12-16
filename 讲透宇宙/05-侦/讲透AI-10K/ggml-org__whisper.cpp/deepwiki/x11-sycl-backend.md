<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page SYCL Backend · fetched 2026-11-19 -->

# SYCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/rope.cu](ggml/src/ggml-cuda/rope.cu)
- [ggml/src/ggml-cuda/rope.cuh](ggml/src/ggml-cuda/rope.cuh)
- [ggml/src/ggml-sycl/CMakeLists.txt](ggml/src/ggml-sycl/CMakeLists.txt)
- [ggml/src/ggml-sycl/backend.hpp](ggml/src/ggml-sycl/backend.hpp)
- [ggml/src/ggml-sycl/base.hpp](ggml/src/ggml-sycl/base.hpp)
- [ggml/src/ggml-sycl/binbcast.cpp](ggml/src/ggml-sycl/binbcast.cpp)
- [ggml/src/ggml-sycl/binbcast.hpp](ggml/src/ggml-sycl/binbcast.hpp)
- [ggml/src/ggml-sycl/common.cpp](ggml/src/ggml-sycl/common.cpp)
- [ggml/src/ggml-sycl/common.hpp](ggml/src/ggml-sycl/common.hpp)
- [ggml/src/ggml-sycl/concat.cpp](ggml/src/ggml-sycl/concat.cpp)
- [ggml/src/ggml-sycl/conv.cpp](ggml/src/ggml-sycl/conv.cpp)
- [ggml/src/ggml-sycl/convert.cpp](ggml/src/ggml-sycl/convert.cpp)
- [ggml/src/ggml-sycl/convert.hpp](ggml/src/ggml-sycl/convert.hpp)
- [ggml/src/ggml-sycl/cpy.cpp](ggml/src/ggml-sycl/cpy.cpp)
- [ggml/src/ggml-sycl/cpy.hpp](ggml/src/ggml-sycl/cpy.hpp)
- [ggml/src/ggml-sycl/cumsum.cpp](ggml/src/ggml-sycl/cumsum.cpp)
- [ggml/src/ggml-sycl/cumsum.hpp](ggml/src/ggml-sycl/cumsum.hpp)
- [ggml/src/ggml-sycl/dequantize.hpp](ggml/src/ggml-sycl/dequantize.hpp)
- [ggml/src/ggml-sycl/diag.cpp](ggml/src/ggml-sycl/diag.cpp)
- [ggml/src/ggml-sycl/diag.hpp](ggml/src/ggml-sycl/diag.hpp)
- [ggml/src/ggml-sycl/dmmv.cpp](ggml/src/ggml-sycl/dmmv.cpp)
- [ggml/src/ggml-sycl/dpct/helper.hpp](ggml/src/ggml-sycl/dpct/helper.hpp)
- [ggml/src/ggml-sycl/element_wise.cpp](ggml/src/ggml-sycl/element_wise.cpp)
- [ggml/src/ggml-sycl/element_wise.hpp](ggml/src/ggml-sycl/element_wise.hpp)
- [ggml/src/ggml-sycl/esimd.hpp](ggml/src/ggml-sycl/esimd.hpp)
- [ggml/src/ggml-sycl/fattn-common.hpp](ggml/src/ggml-sycl/fattn-common.hpp)
- [ggml/src/ggml-sycl/fattn-mkl.cpp](ggml/src/ggml-sycl/fattn-mkl.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.cpp](ggml/src/ggml-sycl/fattn-onednn.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.hpp](ggml/src/ggml-sycl/fattn-onednn.hpp)
- [ggml/src/ggml-sycl/fattn-sparse.cpp](ggml/src/ggml-sycl/fattn-sparse.cpp)
- [ggml/src/ggml-sycl/fattn-sparse.hpp](ggml/src/ggml-sycl/fattn-sparse.hpp)
- [ggml/src/ggml-sycl/fattn-tile.cpp](ggml/src/ggml-sycl/fattn-tile.cpp)
- [ggml/src/ggml-sycl/fattn-tile.hpp](ggml/src/ggml-sycl/fattn-tile.hpp)
- [ggml/src/ggml-sycl/fattn-vec.hpp](ggml/src/ggml-sycl/fattn-vec.hpp)
- [ggml/src/ggml-sycl/fattn.cpp](ggml/src/ggml-sycl/fattn.cpp)
- [ggml/src/ggml-sycl/fattn.hpp](ggml/src/ggml-sycl/fattn.hpp)
- [ggml/src/ggml-sycl/fill.cpp](ggml/src/ggml-sycl/fill.cpp)
- [ggml/src/ggml-sycl/fill.hpp](ggml/src/ggml-sycl/fill.hpp)
- [ggml/src/ggml-sycl/fusion.cpp](ggml/src/ggml-sycl/fusion.cpp)
- [ggml/src/ggml-sycl/fusion.hpp](ggml/src/ggml-sycl/fusion.hpp)
- [ggml/src/ggml-sycl/fwht.cpp](ggml/src/ggml-sycl/fwht.cpp)
- [ggml/src/ggml-sycl/fwht.hpp](ggml/src/ggml-sycl/fwht.hpp)
- [ggml/src/ggml-sycl/gated_delta_net.cpp](ggml/src/ggml-sycl/gated_delta_net.cpp)
- [ggml/src/ggml-sycl/gated_delta_net.hpp](ggml/src/ggml-sycl/gated_delta_net.hpp)
- [ggml/src/ggml-sycl/gemm.hpp](ggml/src/ggml-sycl/gemm.hpp)
- [ggml/src/ggml-sycl/getrows.cpp](ggml/src/ggml-sycl/getrows.cpp)
- [ggml/src/ggml-sycl/getrows.hpp](ggml/src/ggml-sycl/getrows.hpp)
- [ggml/src/ggml-sycl/ggml-sycl.cpp](ggml/src/ggml-sycl/ggml-sycl.cpp)
- [ggml/src/ggml-sycl/gla.cpp](ggml/src/ggml-sycl/gla.cpp)
- [ggml/src/ggml-sycl/im2col.cpp](ggml/src/ggml-sycl/im2col.cpp)
- [ggml/src/ggml-sycl/im2col.hpp](ggml/src/ggml-sycl/im2col.hpp)
- [ggml/src/ggml-sycl/mem.cpp](ggml/src/ggml-sycl/mem.cpp)
- [ggml/src/ggml-sycl/mem.hpp](ggml/src/ggml-sycl/mem.hpp)
- [ggml/src/ggml-sycl/mmq.cpp](ggml/src/ggml-sycl/mmq.cpp)
- [ggml/src/ggml-sycl/mmvq.cpp](ggml/src/ggml-sycl/mmvq.cpp)
- [ggml/src/ggml-sycl/mmvq.hpp](ggml/src/ggml-sycl/mmvq.hpp)
- [ggml/src/ggml-sycl/norm.cpp](ggml/src/ggml-sycl/norm.cpp)
- [ggml/src/ggml-sycl/norm.hpp](ggml/src/ggml-sycl/norm.hpp)
- [ggml/src/ggml-sycl/outprod.cpp](ggml/src/ggml-sycl/outprod.cpp)
- [ggml/src/ggml-sycl/pool.cpp](ggml/src/ggml-sycl/pool.cpp)
- [ggml/src/ggml-sycl/pool.hpp](ggml/src/ggml-sycl/pool.hpp)
- [ggml/src/ggml-sycl/presets.hpp](ggml/src/ggml-sycl/presets.hpp)
- [ggml/src/ggml-sycl/quants.hpp](ggml/src/ggml-sycl/quants.hpp)
- [ggml/src/ggml-sycl/rope.cpp](ggml/src/ggml-sycl/rope.cpp)
- [ggml/src/ggml-sycl/rope.hpp](ggml/src/ggml-sycl/rope.hpp)
- [ggml/src/ggml-sycl/set.cpp](ggml/src/ggml-sycl/set.cpp)
- [ggml/src/ggml-sycl/set.hpp](ggml/src/ggml-sycl/set.hpp)
- [ggml/src/ggml-sycl/set_rows.cpp](ggml/src/ggml-sycl/set_rows.cpp)
- [ggml/src/ggml-sycl/set_rows.hpp](ggml/src/ggml-sycl/set_rows.hpp)
- [ggml/src/ggml-sycl/softmax.cpp](ggml/src/ggml-sycl/softmax.cpp)
- [ggml/src/ggml-sycl/solve_tri.cpp](ggml/src/ggml-sycl/solve_tri.cpp)
- [ggml/src/ggml-sycl/solve_tri.hpp](ggml/src/ggml-sycl/solve_tri.hpp)
- [ggml/src/ggml-sycl/ssm_conv.cpp](ggml/src/ggml-sycl/ssm_conv.cpp)
- [ggml/src/ggml-sycl/ssm_conv.hpp](ggml/src/ggml-sycl/ssm_conv.hpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-f16.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-f16.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_0.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_0.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_1.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_1.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_0.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_0.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_1.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_1.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q8_0.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q8_0.cpp)
- [ggml/src/ggml-sycl/topk-radix.cpp](ggml/src/ggml-sycl/topk-radix.cpp)
- [ggml/src/ggml-sycl/topk-radix.hpp](ggml/src/ggml-sycl/topk-radix.hpp)
- [ggml/src/ggml-sycl/tsembd.cpp](ggml/src/ggml-sycl/tsembd.cpp)
- [ggml/src/ggml-sycl/vecdotq.hpp](ggml/src/ggml-sycl/vecdotq.hpp)

</details>



## Purpose and Scope

The SYCL Backend provides GPU acceleration for whisper.cpp on Intel GPUs (Arc, Data Center GPU Flex/Max, and integrated GPUs) using the SYCL programming model and oneAPI DPC++. SYCL is a cross-platform abstraction layer that enables heterogeneous computing across various hardware vendors while maintaining a single-source C++ codebase.

This document covers the SYCL backend implementation within the GGML tensor library, including device management, virtual memory (VMM) handling, DPC++ kernels, oneDNN/oneMKL GEMM and Flash Attention integration, and per-op source file organization. For general backend architecture and scheduling, see [Backend System](2.3) [ggml/src/ggml-sycl/ggml-sycl.cpp:1-56](). For CPU-specific optimizations, see [CPU Optimizations](2.4.7) [ggml/src/ggml-sycl/common.hpp:1-40](). For other GPU backends, see [CUDA Backend](2.4.2), [Vulkan Backend](2.4.1), and [Metal Backend](2.4.3).

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:1-56](), [ggml/src/ggml-sycl/common.hpp:1-40]()

## Architecture Overview

The SYCL backend implements a modular, multi-file source layout in `ggml/src/ggml-sycl/` that interfaces between GGML's tensor operations and Intel GPU hardware via the DPC++ compiler (`icpx` or `clang++` with `-fsycl`) [ggml/src/ggml-sycl/CMakeLists.txt:1-10] [ggml/src/ggml-sycl/backend.hpp:1-53]().

Title: SYCLBackendArchitecture
```mermaid
graph TB
    subgraph GGMLCore["GGML Core Layer"]
        TENSOR["ggml_tensor"]
        BACKEND["ggml_backend"]
    end
    
    subgraph SYCLBackend["SYCL Backend Layer"]
        INIT["ggml_sycl_init"]
        BUFFER_TYPE["ggml_backend_sycl_buffer_type"]
        CONTEXT["ggml_backend_sycl_context"]
        POOL["ggml_sycl_pool"]
    end
    
    subgraph OpDispatch["Operation Dispatch (backend.hpp)"]
        ELEMENT["element_wise.cpp"]
        GEMM["mmvq.cpp / dmmv.cpp"]
        NORM["norm.cpp"]
        CONV["conv.cpp"]
    end
    
    subgraph Runtime["SYCL Runtime & Vendor APIs"]
        QUEUE["sycl::queue"]
        DEVICE["sycl::device"]
        L0["Level Zero ze_api.h"]
        DNNL["oneDNN DNNL::dnnl"]
    end
    
    TENSOR --> BACKEND
    BACKEND --> INIT
    INIT --> BUFFER_TYPE
    BUFFER_TYPE --> CONTEXT
    CONTEXT --> POOL
    CONTEXT --> QUEUE
    
    CONTEXT --> ELEMENT
    CONTEXT --> GEMM
    CONTEXT --> NORM
    CONTEXT --> CONV
    
    GEMM --> DNNL
    ELEMENT --> QUEUE
    GEMM --> QUEUE
    NORM --> QUEUE
    CONV --> QUEUE
    
    QUEUE --> DEVICE
    DEVICE --> L0
```

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:65-112](), [ggml/src/ggml-sycl/backend.hpp:1-52](), [ggml/src/ggml-sycl/common.hpp:1-50](), [ggml/src/ggml-sycl/CMakeLists.txt:21-34]()

### Component Interaction

Title: SYCLInitializationAndBufferFlow
```mermaid
graph LR
    subgraph InitFlow["Initialization Flow"]
        CHECK["ggml_check_sycl"]
        INFO["ggml_sycl_init"]
        VMM_CHECK["ggml_sycl_device_info"]
    end
    
    subgraph BufferOps["Buffer Operations"]
        ALLOC["ggml_backend_sycl_buffer_type_alloc_buffer"]
        INIT_TENSOR["ggml_backend_sycl_buffer_init_tensor"]
        SET_TENSOR["ggml_backend_sycl_buffer_set_tensor"]
        GET_TENSOR["ggml_backend_sycl_buffer_get_tensor"]
    end
    
    subgraph ExecFlow["Execution Flow"]
        SELECT["ggml_sycl_set_device"]
        DISPATCH["backend.hpp"]
        STREAM["stream->parallel_for"]
    end
    
    CHECK --> INFO
    INFO --> VMM_CHECK
    
    ALLOC --> INIT_TENSOR
    INIT_TENSOR --> SET_TENSOR
    SET_TENSOR --> GET_TENSOR
    
    SELECT --> DISPATCH
    DISPATCH --> STREAM
```

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:115-186](), [ggml/src/ggml-sycl/ggml-sycl.cpp:317-433](), [ggml/src/ggml-sycl/backend.hpp:1-52]()

## Device Management

### Device Initialization

The SYCL backend initializes by enumerating available devices and collecting hardware capabilities. The `ggml_sycl_init()` function queries the SYCL device manager (`dpct::dev_mgr`) for all available devices, validates Level Zero backend compatibility on GPUs, checks virtual memory (`vmm`) support with a 2 MiB physical page granularity clamp, and populates the `ggml_sycl_device_info` structure [ggml/src/ggml-sycl/ggml-sycl.cpp:115-185].

**Key Data Structures:**

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `ggml_sycl_device_info` | Global device registry | `device_count`, `devices[]`, `default_tensor_split[]`, `ext_oneapi_level_zero` |
| `sycl_device_info` | Per-device capabilities | `cc` (compute capability), `nsm` (compute units), `smpbo` (shared memory), `vmm`, `usm_system_support` |
| `optimize_feature` | Device-specific optimizations | `reorder` (Intel GPU reordering optimization flag) |

Title: SYCLDeviceDiscoverySequence
```mermaid
sequenceDiagram
    participant APP as Application
    participant INIT as ggml_sycl_init
    participant MGR as dpct::dev_mgr
    participant DEV as sycl::device
    
    APP->>INIT: "Initialize SYCL backend"
    INIT->>MGR: "instance().device_count()"
    MGR-->>INIT: "device_count"
    
    loop For each device index i
        INIT->>MGR: "get_device(i)"
        MGR-->>DEV: "sycl::device reference"
        INIT->>DEV: "dpct::get_device_info()"
        DEV-->>INIT: "prop (compute units, global mem)"
        INIT->>DEV: "has(sycl::aspect::ext_oneapi_virtual_mem)"
        INIT->>INIT: "Clamp VMM granularity to 2 MiB"
        INIT->>DEV: "Check Level Zero backend"
    end
    
    INIT-->>APP: "Return ggml_sycl_device_info"
```

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:115-185]()

### Device Selection and Context

Device selection is managed through `ggml_sycl_set_device()` [ggml/src/ggml-sycl/common.hpp:189-207] and backend contexts. Global configuration flags such as `g_ggml_sycl_enable_dnn`, `g_ggml_sycl_fa_onednn`, `g_ggml_sycl_enable_mkl_fa`, `g_ggml_sycl_enable_vmm`, and `g_ggml_sycl_enable_esimd` control runtime optimizations [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113].

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113](), [ggml/src/ggml-sycl/common.hpp:189-207]()

## Memory Management

### Buffer Types and Allocation

The SYCL backend manages device memory allocations via SYCL USM (`sycl::malloc_device`) and optional Level Zero loader APIs (`ze_api.h`) to bypass DMA-buf/TTM system RAM staging during multi-GPU inference [ggml/src/ggml-sycl/CMakeLists.txt:109-123].

**Buffer Operations & Lifecycle:**
- `ggml_backend_sycl_buffer_type_alloc_buffer`: Allocates device memory [ggml/src/ggml-sycl/ggml-sycl.cpp:317-344].
- `ggml_backend_sycl_buffer_init_tensor`: Initializes tensor extras and quantization alignment [ggml/src/ggml-sycl/ggml-sycl.cpp:370-405].
- `ggml_backend_sycl_buffer_set_tensor` / `get_tensor`: Transfers data between host and device queues [ggml/src/ggml-sycl/ggml-sycl.cpp:407-433].

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:317-433](), [ggml/src/ggml-sycl/CMakeLists.txt:109-123]()

## Operation Execution & Per-Op Source Files

The SYCL backend organizes operation implementations across dedicated source and header files included via `ggml/src/ggml-sycl/backend.hpp` [ggml/src/ggml-sycl/backend.hpp:1-53]:

| Module / File Path | Role and Operations |
|--------------------|---------------------|
| `element_wise.cpp` / `element_wise.hpp` | Unary/binary element-wise ops (`op_gelu`, `op_silu`, `op_tanh`, `op_relu`, `op_sigmoid`, `op_exp`, etc.) supporting `sycl::ext::oneapi::bfloat16` and float types [ggml/src/ggml-sycl/element_wise.cpp:52-202] |
| `mmvq.cpp` / `mmvq.hpp` | Matrix-vector multiplication for quantized weights (`mul_mat_vec_q_reorder`, `mul_mat_vec_q_reorder_ncols` with fused GLU epilogues) [ggml/src/ggml-sycl/mmvq.cpp:27-129] |
| `dmmv.cpp` | Dequantization and matrix-vector product kernels with ESIMD optimizations (`GGML_SYCL_DMMV_HAS_ESIMD`) [ggml/src/ggml-sycl/dmmv.cpp:1-44] |
| `vecdotq.hpp` | Quantized vector dot product routines (`vec_dot_q2_K_q8_1_impl_mmvq`, `get_int_from_table_16`) [ggml/src/ggml-sycl/vecdotq.hpp:1-210] |
| `dequantize.hpp` | Inline dequantization helpers for Q2_0, Q4_0, Q4_1, Q4_K, Q6_K (`dequantize_q4_0`, `dequantize_q4_K`, etc.) [ggml/src/ggml-sycl/dequantize.hpp:28-210] |
| `norm.cpp` / `norm.hpp` | Normalization routines (`norm_f32`, `group_norm_f32`, `rms_norm_f32`) with warp and block reductions [ggml/src/ggml-sycl/norm.cpp:5-155] |
| `convert.cpp` / `convert.hpp` | Tensor conversion and dequantization block dispatch (`dequantize_block_sycl`, `dequantize_row_q2_K_sycl`) [ggml/src/ggml-sycl/convert.cpp:1-90] |

Title: SYCLOperationExecutionFlow
```mermaid
graph TB
    DISPATCH["ggml_backend_sycl_context Dispatch"] --> MOD_SELECT{"Select Module"}
    
    MOD_SELECT -->|Element-wise| Elem["ggml_sycl_gelu / ggml_sycl_silu"]
    MOD_SELECT -->|Quantized MatVec| MMVQ["mul_mat_vec_q_reorder"]
    MOD_SELECT -->|Normalization| Norm["rms_norm_f32"]
    MOD_SELECT -->|Dequantization| Deq["dequantize_block_sycl"]
    
    Elem --> PAR_FOR["stream->parallel_for"]
    MMVQ --> PAR_FOR
    Norm --> PAR_FOR
    Deq --> PAR_FOR
    
    PAR_FOR --> GPU["Intel GPU Execution"]
```

Sources: [ggml/src/ggml-sycl/backend.hpp:1-52](), [ggml/src/ggml-sycl/element_wise.cpp:52-202](), [ggml/src/ggml-sycl/mmvq.cpp:27-129](), [ggml/src/ggml-sycl/norm.cpp:5-155](), [ggml/src/ggml-sycl/dequantize.hpp:28-210]()

### Quantized Matrix-Vector Multiplication & Fusion (`mmvq.cpp`)

The matrix-vector multiplication module (`mmvq.cpp`) implements optimized multi-column kernels (`mul_mat_vec_q_reorder_ncols`) that support fused GLU epilogues (`has_fusion`, `vgate`) [ggml/src/ggml-sycl/mmvq.cpp:80-114]. A row-pairing threshold (`Q4_K_MMVQ_ROW_PAIR_MIN_NROWS = 6272`) determines whether subgroups process one or two output rows concurrently to balance activation load reuse and workgroup parallelism [ggml/src/ggml-sycl/mmvq.cpp:25-26].

Sources: [ggml/src/ggml-sycl/mmvq.cpp:1-129]()

## oneDNN and Flash Attention Integration

The SYCL backend integrates Intel oneDNN (`DNNL::dnnl`) and oneMKL for accelerated GEMM and Flash Attention operations when enabled via CMake (`GGML_SYCL_DNN`) [ggml/src/ggml-sycl/CMakeLists.txt:125-159].

- **Flash Attention Source Generation**: Tile and vector Flash Attention kernels are instantiated via template sources located in `ggml/src/ggml-sycl/template-instances/fattn-tile*.cpp` and `fattn-vec*.cpp` [ggml/src/ggml-sycl/CMakeLists.txt:28-31].
- **oneDNN Interoperability**: `ggml_backend_sycl_context` builds interop engines and streams via `dnnl::sycl_interop::make_engine()` and `dnnl::sycl_interop::make_stream()` [ggml/src/ggml-sycl/common.hpp:40-43].

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:28-31](), [ggml/src/ggml-sycl/common.hpp:40-43]()

## Configuration and Optimization

### Environment Variables & Runtime Flags

The SYCL backend exposes several global configuration variables defined in `ggml-sycl.cpp` [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113]:

| Global Variable | Default | Purpose |
|-----------------|---------|---------|
| `g_ggml_sycl_debug` | 0 | Enable SYCL debug logging |
| `g_ggml_sycl_enable_optimize` | 1 | Enable reordering and tensor optimizations |
| `g_ggml_sycl_enable_dnn` | 1 | Enable oneDNN integration |
| `g_ggml_sycl_fa_onednn` | 1 | Enable oneDNN backend for Flash Attention |
| `g_ggml_sycl_enable_mkl_fa` | 1 | Enable oneMKL Flash Attention acceleration |
| `g_ggml_sycl_enable_vmm` | 1 | Enable Virtual Memory Management |
| `g_ggml_sycl_enable_esimd` | 1 | Enable ESIMD vector extensions |

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113]()

---

