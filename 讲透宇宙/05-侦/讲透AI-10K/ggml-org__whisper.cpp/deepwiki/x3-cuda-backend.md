<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page CUDA Backend · fetched 2026-11-19 -->

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/acc.cu](ggml/src/ggml-cuda/acc.cu)
- [ggml/src/ggml-cuda/argsort.cu](ggml/src/ggml-cuda/argsort.cu)
- [ggml/src/ggml-cuda/argsort.cuh](ggml/src/ggml-cuda/argsort.cuh)
- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/cpy-utils.cuh](ggml/src/ggml-cuda/cpy-utils.cuh)
- [ggml/src/ggml-cuda/cpy.cu](ggml/src/ggml-cuda/cpy.cu)
- [ggml/src/ggml-cuda/cpy.cuh](ggml/src/ggml-cuda/cpy.cuh)
- [ggml/src/ggml-cuda/cross-entropy-loss.cuh](ggml/src/ggml-cuda/cross-entropy-loss.cuh)
- [ggml/src/ggml-cuda/cumsum.cu](ggml/src/ggml-cuda/cumsum.cu)
- [ggml/src/ggml-cuda/dequantize.cuh](ggml/src/ggml-cuda/dequantize.cuh)
- [ggml/src/ggml-cuda/getrows.cu](ggml/src/ggml-cuda/getrows.cu)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/mean.cu](ggml/src/ggml-cuda/mean.cu)
- [ggml/src/ggml-cuda/mean.cuh](ggml/src/ggml-cuda/mean.cuh)
- [ggml/src/ggml-cuda/mma.cuh](ggml/src/ggml-cuda/mma.cuh)
- [ggml/src/ggml-cuda/mmf.cu](ggml/src/ggml-cuda/mmf.cu)
- [ggml/src/ggml-cuda/mmf.cuh](ggml/src/ggml-cuda/mmf.cuh)
- [ggml/src/ggml-cuda/mmid.cu](ggml/src/ggml-cuda/mmid.cu)
- [ggml/src/ggml-cuda/mmid.cuh](ggml/src/ggml-cuda/mmid.cuh)
- [ggml/src/ggml-cuda/mmq-config-ampere.cuh](ggml/src/ggml-cuda/mmq-config-ampere.cuh)
- [ggml/src/ggml-cuda/mmq-config-blackwell.cuh](ggml/src/ggml-cuda/mmq-config-blackwell.cuh)
- [ggml/src/ggml-cuda/mmq-config-cdna.cuh](ggml/src/ggml-cuda/mmq-config-cdna.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh](ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-older.cuh](ggml/src/ggml-cuda/mmq-config-pascal-older.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna2.cuh](ggml/src/ggml-cuda/mmq-config-rdna2.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh](ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3.cuh](ggml/src/ggml-cuda/mmq-config-rdna3.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna4.cuh](ggml/src/ggml-cuda/mmq-config-rdna4.cuh)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmq-vec-dot.cuh](ggml/src/ggml-cuda/mmq-vec-dot.cuh)
- [ggml/src/ggml-cuda/mmq.cu](ggml/src/ggml-cuda/mmq.cu)
- [ggml/src/ggml-cuda/mmq.cuh](ggml/src/ggml-cuda/mmq.cuh)
- [ggml/src/ggml-cuda/mmvf.cu](ggml/src/ggml-cuda/mmvf.cu)
- [ggml/src/ggml-cuda/mmvf.cuh](ggml/src/ggml-cuda/mmvf.cuh)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/mmvq.cuh](ggml/src/ggml-cuda/mmvq.cuh)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [ggml/src/ggml-cuda/reduce_rows.cuh](ggml/src/ggml-cuda/reduce_rows.cuh)
- [ggml/src/ggml-cuda/set-rows.cu](ggml/src/ggml-cuda/set-rows.cu)
- [ggml/src/ggml-cuda/set-rows.cuh](ggml/src/ggml-cuda/set-rows.cuh)
- [ggml/src/ggml-cuda/ssm-conv.cu](ggml/src/ggml-cuda/ssm-conv.cu)
- [ggml/src/ggml-cuda/ssm-conv.cuh](ggml/src/ggml-cuda/ssm-conv.cuh)
- [ggml/src/ggml-cuda/ssm-scan.cu](ggml/src/ggml-cuda/ssm-scan.cu)
- [ggml/src/ggml-cuda/ssm-scan.cuh](ggml/src/ggml-cuda/ssm-scan.cuh)
- [ggml/src/ggml-cuda/sum.cu](ggml/src/ggml-cuda/sum.cu)
- [ggml/src/ggml-cuda/sumrows.cu](ggml/src/ggml-cuda/sumrows.cu)
- [ggml/src/ggml-cuda/sumrows.cuh](ggml/src/ggml-cuda/sumrows.cuh)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu)
- [ggml/src/ggml-cuda/top-k.cu](ggml/src/ggml-cuda/top-k.cu)
- [ggml/src/ggml-cuda/top-k.cuh](ggml/src/ggml-cuda/top-k.cuh)
- [ggml/src/ggml-cuda/topk-moe.cu](ggml/src/ggml-cuda/topk-moe.cu)
- [ggml/src/ggml-cuda/topk-moe.cuh](ggml/src/ggml-cuda/topk-moe.cuh)
- [ggml/src/ggml-cuda/vecdotq.cuh](ggml/src/ggml-cuda/vecdotq.cuh)
- [ggml/src/ggml-cuda/vendors/cuda.h](ggml/src/ggml-cuda/vendors/cuda.h)
- [ggml/src/ggml-cuda/vendors/hip.h](ggml/src/ggml-cuda/vendors/hip.h)
- [ggml/src/ggml-cuda/vendors/musa.h](ggml/src/ggml-cuda/vendors/musa.h)
- [ggml/src/ggml-cuda/wkv.cu](ggml/src/ggml-cuda/wkv.cu)

</details>



## Purpose and Scope

The CUDA backend provides high-performance GPU acceleration for `whisper.cpp` on NVIDIA GPUs, with extended support for AMD GPUs via the HIP/ROCm compatibility layer (`ggml/src/ggml-hip/CMakeLists.txt` [ggml/src/ggml-cuda/ggml-cuda.cu:146-164]()) and Moore Threads GPUs via MUSA. This document covers the backend architecture, device and memory management, kernel dispatch mechanisms (MMQ, MMF, MMVQ, and per-op kernels), and vendor layers. 

For deep technical details on the Flash Attention optimization, see [Flash Attention](#2.4.2.1). For alternative GPU backends, see [Vulkan Backend](#2.4.1) and [Metal Backend](#2.4.3).

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:1-170]()

---

## Architecture Overview

The CUDA backend implements the GGML backend interface (`ggml_backend_cuda`), handling buffer allocation, memory transfer, graph execution, and dispatching specialized CUDA kernels across various compute capabilities.

```mermaid
graph TB
    subgraph "BackendSystem [ggml-cuda.cu]"
        REG["ggml_backend_cuda<br/>ggml/src/ggml-cuda/ggml-cuda.cu"]
        BUFT["ggml_backend_cuda_buffer_type<br/>ggml/src/ggml-cuda/ggml-cuda.cu"]
        BUF["ggml_backend_cuda_buffer<br/>ggml/src/ggml-cuda/ggml-cuda.cu"]
    end

    subgraph "KernelDispatch [mmq.cu / mmvq.cu]"
        MMQ_SW["mul_mat_q_switch_type()<br/>ggml/src/ggml-cuda/mmq.cu"]
        MMVQ_SEL["get_vec_dot_q_cuda()<br/>ggml/src/ggml-cuda/mmvq.cu"]
        TOPK["topk_moe_cuda()<br/>ggml/src/ggml-cuda/topk-moe.cu"]
    end

    subgraph "HardwareVendors"
        NVIDIA["CudaRuntime<br/>ggml/src/ggml-cuda/vendors/cuda.h"]
        HIP["HipRuntime<br/>ggml/src/ggml-cuda/vendors/hip.h"]
        MUSA["MusaRuntime<br/>ggml/src/ggml-cuda/vendors/musa.h"]
    end

    REG --> BUFT
    BUFT --> BUF
    BUF --> MMQ_SW
    BUF --> MMVQ_SEL
    MMQ_SW --> NVIDIA
    MMVQ_SEL --> NVIDIA
    TOPK --> NVIDIA
    NVIDIA --> HIP
    NVIDIA --> MUSA
```

**Diagram: CUDA Backend Component to Code Entity Mapping**

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:1-100](), [ggml/src/ggml-cuda/mmq.cu:8-83](), [ggml/src/ggml-cuda/mmvq.cu:11-38]()

---

## Device Initialization and Architecture Detection

The backend initializes through `ggml_cuda_init()` [ggml/src/ggml-cuda/ggml-cuda.cu:113-138](), querying device properties and mapping physical versus virtual device IDs (`ggml_cuda_get_physical_device`) [ggml/src/ggml-cuda/ggml-cuda.cu:112-117](). Compute capabilities are categorized using architectural macros defined in `common.cuh`:

- **NVIDIA Architectures**: Pascal (`GGML_CUDA_CC_PASCAL`, 600), Volta (`GGML_CUDA_CC_VOLTA`, 700), Turing (`GGML_CUDA_CC_TURING`, 750), Ampere (`GGML_CUDA_CC_AMPERE`, 800), Ada Lovelace (`GGML_CUDA_CC_ADA_LOVELACE`, 890), Hopper (`GGML_CUDA_CC_HOPPER`, 900), and Blackwell (`GGML_CUDA_CC_BLACKWELL`, 1200) [ggml/src/ggml-cuda/common.cuh:50-60]().
- **AMD ROCm/HIP Architectures**: CDNA (`GGML_CUDA_CC_CDNA1`-`CDNA4`) and RDNA (`GGML_CUDA_CC_RDNA1`-`RDNA4`) wave-size and MFMA capability mapping [ggml/src/ggml-cuda/common.cuh:67-97]().
- **Moore Threads**: QY1, QY2, and PH1 targets (`GGML_CUDA_CC_QY1`-`PH1`) [ggml/src/ggml-cuda/common.cuh:102-112]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:111-138](), [ggml/src/ggml-cuda/common.cuh:46-112]()

---

## Memory Management

Memory allocation relies on `ggml_cuda_device_malloc()`, which routes allocations to `cudaMalloc` or `cudaMallocManaged` when unified memory is enabled via `GGML_CUDA_ENABLE_UNIFIED_MEMORY` [ggml/src/ggml-cuda/ggml-cuda.cu:140-168](). Virtual Memory Management (VMM) pools optimize memory reuse across graph execution. Quantized weight tensors are padded to align with `MATRIX_ROW_PADDING` to prevent out-of-bounds reads during parallel thread execution [ggml/src/ggml-cuda/mmq.cu:170]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:140-168](), [ggml/src/ggml-cuda/mmq.cu:170-172]()

---

## Kernel Families and Dispatch

### MMQ (Quantized Matrix Multiplication) Kernels

The MMQ subsystem executes quantized matrix multiplication (`GGML_OP_MUL_MAT` and `GGML_OP_MUL_MAT_ID`) by dynamically dispatching based on tensor quantization types [ggml/src/ggml-cuda/mmq.cu:8-92]().

```mermaid
graph TB
    subgraph "DispatchSpace"
        DISPATCH["ggml_cuda_mul_mat_q()<br/>ggml/src/ggml-cuda/mmq.cu"]
        SWITCH["ggml_cuda_mul_mat_q_switch_type()<br/>ggml/src/ggml-cuda/mmq.cu"]
    end

    subgraph "KernelTemplates"
        CASE_Q4["mul_mat_q_case&lt;GGML_TYPE_Q4_0&gt;<br/>ggml/src/ggml-cuda/mmq.cu"]
        CASE_K["mul_mat_q_case&lt;GGML_TYPE_Q4_K&gt;<br/>ggml/src/ggml-cuda/mmq.cu"]
        CASE_FP4["mul_mat_q_case&lt;GGML_TYPE_MXFP4&gt;<br/>ggml/src/ggml-cuda/mmq.cu"]
    end

    DISPATCH --> SWITCH
    SWITCH --> CASE_Q4
    SWITCH --> CASE_K
    SWITCH --> CASE_FP4
```

**Diagram: MMQ Quantization Dispatch Routing**

`block_q8_1_mmq` and `block_fp4_mmq` structures layout activations and weights in shared memory (`SRAM`) with padding to eliminate bank conflicts [ggml/src/ggml-cuda/mmq.cuh:27-58]().

Sources: [ggml/src/ggml-cuda/mmq.cu:8-92](), [ggml/src/ggml-cuda/mmq.cuh:27-151]()

### MMF & MMVQ Kernels

- **MMF (Matrix-Float)**: Handles matrix multiplications involving unquantized floating-point formats (`f16`, `bf16`, `f32`) using cuBLAS or custom tiled MMA instructions (`ggml/src/ggml-cuda/mma.cuh`) [ggml/src/ggml-cuda/mma.cuh:1-20]().
- **MMVQ (Matrix-Vector Quantized)**: Optimized for narrow batch sizes and latency-critical operations. `get_vec_dot_q_cuda()` routes vector dot products to format-specific device functions (e.g., `vec_dot_q4_0_q8_1`, `vec_dot_nvfp4_q8_1`) [ggml/src/ggml-cuda/mmvq.cu:38-67]().

Sources: [ggml/src/ggml-cuda/mmvq.cu:38-67](), [ggml/src/ggml-cuda/mma.cuh:1-20]()

### Per-Op Kernels

Beyond matrix multiplication, the CUDA backend implements individual operation kernels, including:
- **Copy and Conversion**: `dequantize_block`, `dequantize_block_q8_0_f16`, and tensor copy operations (`cpy.cu`, `convert.cu`) [ggml/src/ggml-cuda/convert.cu:8-83]().
- **Mixture of Experts (MoE)**: Fused softmax, top-k selection, and biased reduction routines (`topk_moe_cuda`) in `topk-moe.cu` [ggml/src/ggml-cuda/topk-moe.cu:90-110]().
- **Activation and Normalization**: Softmax, RMSNorm, RoPE, and SSM scans [ggml/src/ggml-cuda/ggml-cuda.cu:37-64]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:5-72](), [ggml/src/ggml-cuda/topk-moe.cu:90-110]()

---

## Flash Attention

Transformer attention operations utilize Flash Attention (`fattn.cuh`) with MMA, tile, and vector kernel variants. For full details on kernel selection logic, template instance generation, and block-level reductions, see [Flash Attention](#2.4.2.1).

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:28-28]()

---

## Vendor Compatibility Layers

The CUDA backend code is shared across NVIDIA, AMD, and Moore Threads via vendor abstraction headers located in `ggml/src/ggml-cuda/vendors/`:
- **HIP (`vendors/hip.h`)**: Maps `cudaMalloc` to `hipMalloc`, `cublasSgemm` to `hipblasSgemm`, and manages device attributes for ROCm [ggml/src/ggml-cuda/vendors/hip.h:80-147]().
- **MUSA (`vendors/musa.h`)**: Provides equivalent bindings for Moore Threads hardware accelerators [ggml/src/ggml-cuda/vendors/musa.h:76-153]().

Sources: [ggml/src/ggml-cuda/vendors/hip.h:80-147](), [ggml/src/ggml-cuda/vendors/musa.h:76-153](), [ggml/src/ggml-cuda/common.cuh:35-41]()

---

