<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page FMHA Forward Operations · fetched 2026-11-17 -->

# FMHA Forward Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dispatcher/codegen/fmha/instance_gen.py](dispatcher/codegen/fmha/instance_gen.py)
- [example/ck_tile/01_fmha/CMakeLists.txt](example/ck_tile/01_fmha/CMakeLists.txt)
- [example/ck_tile/01_fmha/README.md](example/ck_tile/01_fmha/README.md)
- [example/ck_tile/01_fmha/codegen/cpp_symbol_map.py](example/ck_tile/01_fmha/codegen/cpp_symbol_map.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py](example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py](example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py)
- [example/ck_tile/01_fmha/example_fmha_fwd.cpp](example/ck_tile/01_fmha/example_fmha_fwd.cpp)
- [example/ck_tile/01_fmha/fmha_fwd.hpp](example/ck_tile/01_fmha/fmha_fwd.hpp)
- [example/ck_tile/01_fmha/fmha_fwd_runner.hpp](example/ck_tile/01_fmha/fmha_fwd_runner.hpp)
- [example/ck_tile/01_fmha/quant.hpp](example/ck_tile/01_fmha/quant.hpp)
- [example/ck_tile/01_fmha/script/benchmark_bwd.sh](example/ck_tile/01_fmha/script/benchmark_bwd.sh)
- [example/ck_tile/01_fmha/script/benchmark_fwd.sh](example/ck_tile/01_fmha/script/benchmark_fwd.sh)
- [example/ck_tile/01_fmha/script/run_full_test.sh](example/ck_tile/01_fmha/script/run_full_test.sh)
- [example/ck_tile/01_fmha/script/smoke_test_bwd.sh](example/ck_tile/01_fmha/script/smoke_test_bwd.sh)
- [example/ck_tile/01_fmha/script/smoke_test_fwd.sh](example/ck_tile/01_fmha/script/smoke_test_fwd.sh)
- [include/ck_tile/core/tensor/load_tile.hpp](include/ck_tile/core/tensor/load_tile.hpp)
- [include/ck_tile/core/tensor/load_tile_transpose.hpp](include/ck_tile/core/tensor/load_tile_transpose.hpp)
- [include/ck_tile/core/tensor/tensor_view.hpp](include/ck_tile/core/tensor/tensor_view.hpp)
- [include/ck_tile/core/tensor/tile_scatter_gather.hpp](include/ck_tile/core/tensor/tile_scatter_gather.hpp)
- [include/ck_tile/core/tensor/tile_window.hpp](include/ck_tile/core/tensor/tile_window.hpp)
- [include/ck_tile/core/tensor/tile_window_linear.hpp](include/ck_tile/core/tensor/tile_window_linear.hpp)
- [include/ck_tile/ops/fmha.hpp](include/ck_tile/ops/fmha.hpp)
- [include/ck_tile/ops/fmha/block/block_attention_quant_scale_enum.hpp](include/ck_tile/ops/fmha/block/block_attention_quant_scale_enum.hpp)
- [include/ck_tile/ops/fmha/block/block_masking.hpp](include/ck_tile/ops/fmha/block/block_masking.hpp)
- [include/ck_tile/ops/fmha/block/cast_tile_mx.hpp](include/ck_tile/ops/fmha/block/cast_tile_mx.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_batch_prefill_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_batch_prefill_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_appendkv_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_appendkv_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_pagedkv_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_pagedkv_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_combine_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_combine_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_v3_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_v3_kernel.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_pagedkv_pipeline_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_pagedkv_pipeline_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_problem.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_problem.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_trload.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_trload.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_fp8.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_fp8.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_trload.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_trload.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qx_ks_vs_custom_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qx_ks_vs_custom_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/tile_fmha_shape.hpp](include/ck_tile/ops/fmha/pipeline/tile_fmha_shape.hpp)
- [include/ck_tile/ops/fmha/pipeline/tile_fmha_traits.hpp](include/ck_tile/ops/fmha/pipeline/tile_fmha_traits.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_v2.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_v2.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_k.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_k.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_n.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_n.hpp)
- [test/ck_tile/fmha/CMakeLists.txt](test/ck_tile/fmha/CMakeLists.txt)
- [test/ck_tile/fmha/test_fmha_fwd.cpp](test/ck_tile/fmha/test_fmha_fwd.cpp)
- [test/ck_tile/fmha/test_fmha_fwd_sink_exact.cpp](test/ck_tile/fmha/test_fmha_fwd_sink_exact.cpp)
- [test/ck_tile/fmha/test_qr_tdm_causal_mapping.cpp](test/ck_tile/fmha/test_qr_tdm_causal_mapping.cpp)
- [test/ck_tile/fmha/test_qr_tdm_lds_padding.cpp](test/ck_tile/fmha/test_qr_tdm_lds_padding.cpp)

</details>





This page documents the fused multi-head attention (FMHA) forward pass implementation within the Composable Kernel (CK) library. It covers the various forward FMHA kernel pipeline variants, data flow, key classes, custom policies, features such as masks, bias, dropout, quantization, and kernel instance generation.

---

## Forward Pass Purpose and Scope

FMHA forward performs the core attention operation commonly used in transformer models, fusing key matrix multiplications, scaling, bias addition, softmax, dropout, and output projection efficiently on AMD GPUs. The implementations leverage shared memory (LDS), register tiling, and specialized pipelines to optimize performance and reduce memory footprint. The forward pass supports diverse data types including FP16/BF16/FP32/FP8 and specialized quantization modes.

This page focuses on:

- FMHA forward kernel implementations and pipeline variants (QR, QR_Async, QR_TrLoad, QS, V3)
- The `FmhaFwdKernel` class and pipeline dispatch mechanism
- Custom pipeline policies and feature flags (bias types, masking, dropout, quantization)
- The Python-based code generation system that automates generating tuned kernel instances for different configurations

---

## FMHA Forward Pass Data Flow

The FMHA forward operation can be summarized by the following equation sequence:

```
S = Q @ K^T               // Attention score matrix
S' = S * scale            // Apply scaling factor
S'' = S' + bias           // Add attention bias (optional)
P = softmax(S'')          // Softmax normalization
P' = dropout(P)           // Dropout applied to attention probabilities (optional)
O = P' @ V                // Output projection
```

**Diagram: FMHA Forward Data Flow**

```mermaid
graph LR
    Q["Q Tensor:<br/>[seqlen_q, hdim_q]"] --> QK_GEMM["GEMM0: Q @ K^T<br/>BlockGemm"]
    K["K Tensor:<br/>[seqlen_k, hdim_q]"] --> QK_GEMM
    QK_GEMM --> S["S Scores:<br/>[seqlen_q, seqlen_k]"]
    S --> Scale["Scale * s"]
    Scale --> BiasAdd["Add Bias<br/>(optional)"]
    BiasAdd --> Mask["Mask Scores<br/>(optional)"]
    Mask --> Softmax["Online Softmax<br/>BlockReduce"]
    Softmax --> P["P attention matrix"]
    Softmax --> LSE["LSE output<br/>(optional)"]
    P --> Dropout["Dropout (optional)"]
    Dropout --> PV_GEMM["GEMM1: P @ V<br/>BlockGemm"]
    V["V Tensor:<br/>[seqlen_k, hdim_v]"] --> PV_GEMM
    PV_GEMM --> O["O Output:<br/>[seqlen_q, hdim_v]"]
```

Sources: [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:27-32]()

---

## fmha_fwd API and Dispatch

The user interfaces with the forward kernels through the function:

```cpp
float fmha_fwd(const fmha_fwd_traits_& traits, fmha_fwd_args args, const stream_config& s);
```

This API dispatches at runtime to an appropriate kernel instance based on the:

- GPU architecture (e.g. gfx9xx, gfx950, gfx12xx, gfx125)
- Data type (FP16, BF16, FP32, FP8 variants)
- Head dimension parameters (`hdim_q`, `hdim_v`)
- Mode (`batch` or `group`)
- Tensor layout (row-major or column-major V)
- Enabled features: bias, mask, dropout, logsumexp (LSE), quantization type
- Padding and tile size requirements
- Pipeline variant (QR, QR_Async, QR_TrLoad, QS, V3)

At build time, a Python-based code generator creates C++ kernel source files and a dispatch function `fmha_fwd_api.cpp` containing a large nested conditional dispatch tree that picks the correct kernel based on these traits. This runtime dispatch overhead is minimal compared to kernel execution.

**Diagram: fmha_fwd API Dispatch Flow**

```mermaid
graph TD
    User["User Code"] --> API["fmha_fwd(traits, args, config)"]
    API --> Dispatch["Runtime Dispatch<br/>fmha_fwd_api.cpp"]
    Dispatch --> ArchCheck["Check GPU Architecture"]
    ArchCheck --> DtypeCheck["Check Data Type"]
    DtypeCheck --> HdimCheck["Check Head Dimensions"]
    HdimCheck --> ModeCheck["Batch/Group Mode"]
    ModeCheck --> FeaturesCheck["Check Features: bias, mask, dropout, lse"]
    FeaturesCheck --> PaddingCheck["Check Padding Flags"]
    PaddingCheck --> PipelineChoice["Select Pipeline Instance"]
    PipelineChoice --> LaunchKernel["Launch fmha_fwd_<traits, Arch> Kernel"]
```

Sources: [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py:182-252](), [example/ck_tile/01_fmha/fmha_fwd.hpp:156-175]()

---

## fmha_fwd_args: Runtime Arguments Structure

The `fmha_fwd_args` struct encapsulates all parameters and pointers required for kernel execution including:

| Argument | Type | Description |
|---|---|---|
| `const void* q_ptr, k_ptr, v_ptr` | Input pointers to Q, K, V tensors |
| `const void* bias_ptr` | Pointer to bias tensor or ALiBi slope tensor (optional) |
| `void* o_ptr` | Output tensor pointer |
| `void* lse_ptr` | Pointer to Log-Sum-Exp output for backward pass (optional) |
| `void* rand_val_ptr` | Random values for dropout (optional) |
| `index_t seqlen_q, seqlen_k` | Sequence lengths of query and key tensors |
| `index_t hdim_q, hdim_v` | Head dimension sizes for Q and V tensors |
| `index_t nhead_q, nhead_k` | Number of heads in queries and keys (for grouped attention) |
| `float scale_s` | Attention scale |
| `float logits_soft_cap` | Logits softmax capping value |
| `index_t stride_*` | Strides for batch, head, sequence, and dimension |
| `index_t window_size_left, window_size_right` | Sliding window mask sizes |
| `index_t mask_type` | Mask type (causal, generic etc.) |
| `float p_drop` | Dropout probability |
| `variant drop_seed_offset` | Dropout Philox seed and offset (may be host or device value) |

For group mode, additional sequence start arrays are used to handle varying sequence lengths per group.

Sources: [example/ck_tile/01_fmha/fmha_fwd.hpp:176-278]()

---

## FmhaFwdKernel: Kernel Class Template

The `FmhaFwdKernel` template class orchestrates the FMHA forward operation. It is parameterized by:

- `FmhaPipeline`: The pipeline implementation encapsulating the tiled FMHA computation
- `EpiloguePipeline`: The epilogue stage handling output writes and additional processing

**Key static constants and types exposed by `FmhaFwdKernel`:**

| Property | Description |
|---|---|
| `kBlockSize` | Number of threads per thread block |
| `kBlockPerCu` | Target concurrent blocks per compute unit (tuned for occupancy) |
| Type aliases | `QDataType`, `KDataType`, `VDataType`, `ODataType`, `BiasDataType`, `LSEDataType`, etc. |
| Flags | `kIsGroupMode` (batch/group mode), `kPadSeqLenQ/K` (padding flags), `kHasDropout`, `kStoreLSE`, `kHasMask`, etc. |
| `kPipelineName` | Human-readable pipeline string identifier |

The kernel provides static methods:

- `MakeKargs`: Constructs the kernel argument structure for launch
- `GridSize`: Computes kernel grid dimensions
- `BlockSize`: Returns thread block dimensions
- `operator()`: Kernel function call operator that executes the pipeline

**Diagram: FmhaFwdKernel Components**

```mermaid
classDiagram
    class FmhaFwdKernel~FmhaPipeline, EpiloguePipeline~ {
        +static const kBlockSize : index_t
        +static const kBlockPerCu : index_t
        +using QDataType
        +using KDataType
        +using VDataType
        +using ODataType
        +using BiasDataType
        +using LSEDataType
        +static constexpr bool kIsGroupMode
        +static constexpr bool kPadSeqLenQ
        +static constexpr bool kPadSeqLenK
        +static constexpr bool kHasDropout
        +static constexpr bool kStoreLSE
        +static constexpr bool kHasMask
        +static constexpr std::string_view kPipelineName
        +static MakeKargs(fmha_fwd_args)
        +static GridSize(args) : dim3
        +static BlockSize() : dim3
        +operator()(args)
    }

    class Kargs {
        +FmhaFwdCommonKargs
        +FmhaFwdBatchModeKargs or FmhaFwdGroupModeKargs
        +Optional fields (bias, mask, dropout, lse)
    }

    FmhaFwdKernel --> Kargs : creates
```

Sources: [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:126-175]()

---

## Pipeline Variants

FMHA forward provides several pipeline implementations optimized for different conditions and hardware capabilities.

### BlockFmhaPipelineQSKSVS (QS_KS_VS)

- All Q, K, and V tiles are loaded into shared memory (LDS).
- Q, K, V tensors participate entirely in LDS.
- Used typically for smaller or equal head dimensions (≤64).
- Buffers use padding and alignment to minimize bank conflicts.
- Pipeline:
  1. Load Q to LDS
  2. Load K to LDS
  3. GEMM0: Q @ K^T
  4. Softmax on S
  5. Load V to LDS
  6. GEMM1: P @ V
- Pros: Simpler data reuse in LDS for small sizes.
- Cons: Higher LDS usage.

Sources: [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs.hpp:15-38]()

---

### BlockFmhaPipelineQRKSVS (QR_KS_VS)

- Q is held in registers; K and V in LDS.
- Most common pipeline for head dimensions up to 256.
- Optimized for better register usage.
- Pipeline:
  1. Load Q into registers
  2. Load K into LDS
  3. GEMM0: Q (reg) @ K^T (LDS)
  4. Perform softmax online, in registers
  5. Load V to LDS
  6. GEMM1: P (reg) @ V (LDS)
- Pros: Reduced LDS usage compared to QS pipeline.
- Supports large head dimensions.

Sources: [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp:15-48]()

---

### BlockFmhaPipelineQRKSVSAsync (QR_KS_VS Async)

- Extension of QR_KS_VS with async copy for the K tensor.
- Uses AMD's `async_buffer_load` intrinsics to prefetch K tiles asynchronously.
- Potentially overlaps K loading with computation.
- Only supported on gfx950 and newer architectures.
- Improves performance by hiding dRAM-to-LDS latency.

**Prefetch Schematic:**

```
for each tile_idx:
  async copy K[tile_idx+1] → LDS
  wait for previous async copy completion
  compute Q @ K[tile_idx]^T
```

Sources: [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async.hpp:16-69]()

---

### Other Pipelines

- **QR_TrLoad Pipeline (QR_TrLoad)**: Experimental variant using transpose load instructions, reduces register pressure
- **BlockFmhaPipelineV3**: A newer generation pipeline implementing optimized memory layouts and load patterns
- **SplitKV / AppendKV / PagedKV Pipelines**: Variants for special key-value caching or splitting strategies

These pipelines correspond to different kernel implementations and may utilize different custom policies for memory alignment and access.

---

### Pipeline Selection

The code generation and dispatch logic select a pipeline variant based on:

| Criterion | QS_KS_VS | QR_KS_VS | QR_KS_VS Async | QR_TrLoad | QS | V3 |
|-----------|----------|----------|----------------|-----------|----|----|
| Head dim ≤ 64 | Yes | Yes | Conditioned on async support | Experimental | Yes | New V3 style |
| Head dim ≤ 256 | No | Yes | Yes (on gfx950+) | Yes | N/A | Yes |
| Q Storage | LDS | Registers | Registers | Registers with special loads | LDS | Register optimized |
| Async copy used? | No | No | Yes (K tensor) | No | No | No |
| Padding support | Full | Full | Requires padded `sk` | Partial | Partial | Partial |
| Architecture | All | All | gfx950+ | Experimental | Experimental | Experimental |

At runtime, enabled features and architectural constraints control pipeline dispatch.

Sources: [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py:300-377](), [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py:789-829]()

---

## Online Softmax Algorithm

A fundamental optimization is the online softmax, enabling softmax normalization without storing the full attention matrix in memory.

**Algorithm Flow:**

```mermaid
graph TD
    Init["Initialize:<br/>m_old = -inf, l_old = 0, acc = 0"] --> LoadK["Load K tile j"]
    LoadK --> CalculateS["Compute S_j = Q @ K_j^T"]
    CalculateS --> ComputeM["m_new = max(m_old, max(S_j))"]
    ComputeM --> RescaleAcc["acc *= exp(m_old - m_new)"]
    RescaleAcc --> CalcP["P_j = exp(S_j - m_new)"]
    CalcP --> UpdateSum["l_new = l_old * exp(m_old - m_new) + sum(P_j)"]
    UpdateSum --> UpdateAcc["acc += P_j @ V_j"]
    UpdateAcc --> CheckIter["More K tiles?"]
    CheckIter -->|Yes| UpdateOld["m_old = m_new, l_old = l_new"] --> LoadK
    CheckIter -->|No| Finish["O = acc / l_new"]
```

- Maintains running max (`m`) and sum (`l`) per query row.
- Processes attention score tiles (`S_j`) incrementally.
- Rescales accumulation for numerical stability.
- Final output is normalized accumulator.

This approach supports efficient large-sequence attentions.

Sources: [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp:392-534]()

---

## Bias, Masking, Dropout, Quantization Features

### Bias Types

CK FMHA supports different bias modes via `BlockAttentionBiasEnum`:

- **NO_BIAS**: No bias added.
- **ELEMENTWISE_BIAS**: Per-element bias added to attention scores.
- **ALIBI (Attention with Linear Biases)**: Adds a bias proportional to slope * (position difference).

**Bias Flow:**

```mermaid
graph LR
    S["Attention Scores"] --> BiasCheck{"BiasEnum?"}
    BiasCheck -->|NO_BIAS| Continue["No operation"]
    BiasCheck -->|ELEMENTWISE_BIAS| AddBias["Add elementwise bias"]
    BiasCheck -->|ALIBI| AddAlibi["Add ALiBi slope bias"]
    Continue --> Softmax
    AddBias --> Softmax
    AddAlibi --> Softmax
```

Sources: [include/ck_tile/ops/fmha/block/block_attention_bias_enum.hpp:8-15](), [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:382-393]()

---

### Masking

Masking prevents attention from attending to certain positions.

Supported masks via `FmhaMask` types include:

| Mask Type | Implementation | Description |
|---|---|---|
| No mask | `GenericAttentionMask<false>` | Allows attending to all |
| Causal mask | `GenericAttentionMask<true, false>` | Upper-triangular mask (i≥j) |
| Generic mask | `GenericAttentionMask<true, true>` | Mask with customizable sliding window and sink tokens |

Mask parameters like `window_size_left` and `window_size_right` define attention range windows, supporting sliding window attention.

In masked positions, attention scores are set to -∞ before softmax, yielding zero attention weights.

Sources: [include/ck_tile/ops/fmha/block/block_masking.hpp:10-147](), [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:394-399]()

---

### Dropout

Dropout uses `BlockDropout` to randomly zero attention weights during training.

**Dropout Procedure:**

1. Generate random numbers via Philox4x32 RNG seeded by `drop_seed` and `drop_offset`.
2. Compare with dropout probability `p_drop` to create a mask.
3. Apply mask to attention matrix `P`.
4. Scale surviving elements by `1/(1-p_drop)` to maintain expectation.

Optional storage of `rand_val_ptr` allows storing random values for backward pass differentiation.

Sources: [include/ck_tile/ops/fmha/block/block_dropout.hpp:10-139](), [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:413-433]()

---

## Code Generation System

Forward FMHA kernels are generated by a Python code generation framework to create a combinatorial set of tuned kernel instances for various configurations.

### Workflow

```mermaid
graph TD
    GenScript["generate.py --api fmha_fwd"] --> FmhaFwdPy["fmha_fwd.py: Kernel Descriptor Objects"]
    FmhaFwdPy --> GenerateInsts["Create FmhaFwdKernel Instances"]
    GenerateInsts --> CombineDims["Combine: dtype × hdim × mode × tile × pipeline × features"]
    CombineDims --> FilterArch["Filter by Target Architecture"]
    FilterArch --> RenderCPP["Render C++ Kernel Source Files"]
    RenderCPP --> RenderAPI["Render API Dispatch Source"]
    RenderAPI --> CMakeBuild["Compile & Link via CMake"]
```

### Kernel Configuration Dimensions

Key variable dimensions include:

| Dimension                | Examples                              |
|--------------------------|-------------------------------------|
| Data types               | FP16, BF16, FP32, FP8, FP8->BF16    |
| Head dimension values    | 32, 64, 80, 96, 128, 160, 192, 256 |
| Modes                    | batch, group                        |
| V Tensor layout          | row-major, column-major              |
| Pipeline tags            | qr, qr_async, qr_trload, qs, v3     |
| Block tile sizes         | Various M0, N0, K0 groupings        |
| Padding flags            | spad, skpad, dpad, dvpad             |
| Features enabled         | bias, mask, lse, dropout, quantization |

Instances per architecture easily number in the hundreds to thousands due to combinatorial explosion.

Sources: [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py:600-787]()

---

## Summary

The FMHA forward operations in CK implement highly optimized fused attention kernels supporting:

- Multiple precision data types and head dimensions
- Scalable pipelines including QR variants, async copy optimization, and LDS vs register usage tradeoffs
- Custom policies for memory alignment and tiled GEMM
- Features including masking, bias (elementwise and ALiBi), dropout, logsumexp, and quantization modes
- Extensive code generation and runtime dispatch to maximize performance and maintain flexibility
- Architecture-aware tuning for AMD gaming and compute GPUs (gfx9, gfx11, gfx12, gfx125)

This comprehensive implementation enables fast and flexible attention computations integral to transformer-based workloads on AMD GPUs.

---

# Sources

- example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py:1-178,182-252,300-377,600-787,789-829,897-900,130-178]()
- include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:26-175]()
- include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp:15-48,392-534]()
- include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async.hpp:14-69]()
- include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs.hpp:15-38,73-100]()
- include/ck_tile/ops/fmha/block/block_attention_bias_enum.hpp:8-15]()
- include/ck_tile/ops/fmha/block/block_masking.hpp:10-147]()
- include/ck_tile/ops/fmha/block/block_dropout.hpp:10-139]()
- example/ck_tile/01_fmha/fmha_fwd.hpp:56-278]()
- example/ck_tile/01_fmha/fmha_fwd_runner.hpp:30-230]()
- example/ck_tile/01_fmha/CMakeLists.txt:5-10,20-159]()

---

