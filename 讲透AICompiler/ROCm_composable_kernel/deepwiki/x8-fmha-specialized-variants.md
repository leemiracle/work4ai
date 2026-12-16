<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page FMHA Specialized Variants · fetched 2026-11-17 -->

# FMHA Specialized Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dispatcher/codegen/fmha/instance_gen.py](dispatcher/codegen/fmha/instance_gen.py)
- [example/31_batched_gemm_gemm/batched_gemm_gemm_xdl_fp16.cpp](example/31_batched_gemm_gemm/batched_gemm_gemm_xdl_fp16.cpp)
- [example/32_batched_gemm_scale_softmax_gemm/CMakeLists.txt](example/32_batched_gemm_scale_softmax_gemm/CMakeLists.txt)
- [example/32_batched_gemm_scale_softmax_gemm/batched_gemm_lower_triangle_scale_softmax_gemm_permute_xdl_fp16.cpp](example/32_batched_gemm_scale_softmax_gemm/batched_gemm_lower_triangle_scale_softmax_gemm_permute_xdl_fp16.cpp)
- [example/32_batched_gemm_scale_softmax_gemm/batched_gemm_scale_softmax_gemm_permute_xdl_fp16.cpp](example/32_batched_gemm_scale_softmax_gemm/batched_gemm_scale_softmax_gemm_permute_xdl_fp16.cpp)
- [example/32_batched_gemm_scale_softmax_gemm/grouped_gemm_lower_triangle_scale_softmax_gemm_permute_xdl_fp16.cpp](example/32_batched_gemm_scale_softmax_gemm/grouped_gemm_lower_triangle_scale_softmax_gemm_permute_xdl_fp16.cpp)
- [example/32_batched_gemm_scale_softmax_gemm/grouped_gemm_scale_softmax_gemm_permute_xdl_fp16.cpp](example/32_batched_gemm_scale_softmax_gemm/grouped_gemm_scale_softmax_gemm_permute_xdl_fp16.cpp)
- [example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py](example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_xdlops.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_xdlops.hpp)
- [include/ck/tensor_operation/gpu/device/device_batched_gemm_gemm.hpp](include/ck/tensor_operation/gpu/device/device_batched_gemm_gemm.hpp)
- [include/ck/tensor_operation/gpu/device/device_batched_gemm_softmax_gemm.hpp](include/ck/tensor_operation/gpu/device/device_batched_gemm_softmax_gemm.hpp)
- [include/ck/tensor_operation/gpu/device/device_grouped_gemm_softmax_gemm_permute.hpp](include/ck/tensor_operation/gpu/device/device_grouped_gemm_softmax_gemm_permute.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_gemm_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_gemm_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_multiple_d_gemm_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_multiple_d_gemm_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_reduce_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_reduce_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_softmax_gemm_permute_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_softmax_gemm_permute_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_softmax_gemm_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_softmax_gemm_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv3d_fwd_xdl_ndhwc_kzyxc_ndhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv3d_fwd_xdl_ndhwc_kzyxc_ndhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_softmax_gemm_permute_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_softmax_gemm_permute_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_gemm_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_gemm_xdl_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_multiple_d_softmax_gemm_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_multiple_d_softmax_gemm_xdl_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_softmax_gemm_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_softmax_gemm_xdl_cshuffle_v1.hpp)
- [include/ck_tile/core/tensor/tile_scatter_gather.hpp](include/ck_tile/core/tensor/tile_scatter_gather.hpp)
- [include/ck_tile/ops/fmha.hpp](include/ck_tile/ops/fmha.hpp)
- [include/ck_tile/ops/fmha/block/block_masking.hpp](include/ck_tile/ops/fmha/block/block_masking.hpp)
- [include/ck_tile/ops/fmha/block/cast_tile_mx.hpp](include/ck_tile/ops/fmha/block/cast_tile_mx.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_batch_prefill_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_batch_prefill_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_appendkv_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_appendkv_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_pagedkv_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_pagedkv_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_combine_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_combine_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_pagedkv_pipeline_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_pagedkv_pipeline_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_combine_pipeline_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_nwarp_sshuffle_qr_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_splitkv_pipeline_qr_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_problem.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_problem.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_trload.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async_trload.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_fp8.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_fp8.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_trload.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_whole_k_prefetch_trload.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qs_ks_vs_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qx_ks_vs_custom_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qx_ks_vs_custom_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/tile_fmha_shape.hpp](include/ck_tile/ops/fmha/pipeline/tile_fmha_shape.hpp)
- [include/ck_tile/ops/fmha/pipeline/tile_fmha_traits.hpp](include/ck_tile/ops/fmha/pipeline/tile_fmha_traits.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_k.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_k.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_n.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_bsmem_creg_v2_prefetch_n.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/batched_gemm_gemm.hpp](library/include/ck/library/tensor_operation_instance/gpu/batched_gemm_gemm.hpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_gemm/CMakeLists.txt](library/src/tensor_operation_instance/gpu/batched_gemm_gemm/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/batched_gemm_gemm/device_batched_gemm_gemm_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_gemm/device_batched_gemm_gemm_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_gemm/device_batched_gemm_gemm_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gon_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_gemm/device_batched_gemm_gemm_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gon_gmo_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm/device_batched_gemm_softmax_gemm_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm/device_batched_gemm_softmax_gemm_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_bias_softmax_gemm_permute_xdl_cshuffle_bf16_bf16_bf16_bf16_gmk_gnk_gno_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_bias_softmax_gemm_permute_xdl_cshuffle_bf16_bf16_bf16_bf16_gmk_gnk_gno_gmo_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_bias_softmax_gemm_permute_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_bias_softmax_gemm_permute_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_softmax_gemm_permute_xdl_cshuffle_bf16_bf16_bf16_bf16_gmk_gnk_gno_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_softmax_gemm_permute_xdl_cshuffle_bf16_bf16_bf16_bf16_gmk_gnk_gno_gmo_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_softmax_gemm_permute_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm_softmax_gemm_permute/device_batched_gemm_softmax_gemm_permute_xdl_cshuffle_f16_f16_f16_f16_gmk_gnk_gno_gmo_instance.cpp)
- [test/batched_gemm_gemm/test_batched_gemm_gemm_fp16.cpp](test/batched_gemm_gemm/test_batched_gemm_gemm_fp16.cpp)
- [test/batched_gemm_softmax_gemm/test_batched_gemm_softmax_gemm_util.hpp](test/batched_gemm_softmax_gemm/test_batched_gemm_softmax_gemm_util.hpp)
- [test/ck_tile/fmha/test_fmha_fwd_sink_exact.cpp](test/ck_tile/fmha/test_fmha_fwd_sink_exact.cpp)

</details>



This page provides an in-depth technical documentation of specialized variants of Flash Multi-Head Attention (FMHA) kernels supported in the Composable Kernel (CK) library. It covers advanced implementations such as SplitKV, AppendKV, PagedKV, batch prefill operations, and legacy batched-gemm-softmax-gemm attention kernels. These variants enable scaling to very long sequences, efficient incremental generation, memory-efficient serving, and support various cache layouts.

---

## Overview of Specialized Variants

The FMHA specialized variants extend the baseline fused attention kernels to cover additional use cases:

| Variant                        | Primary Use Case               | Key Characteristics                                                                                      |
|-------------------------------|-------------------------------|----------------------------------------------------------------------------------------------------------|
| Split-KV                      | Extremely long sequences       | Splits KV cache along the sequence dimension; two-stage compute with partial results merging (LSE sum)   |
| Append-KV                     | Incremental Autoregressive Decoding | Incrementally append new tokens to KV caches; supports rotary embeddings                                  |
| Batch Prefill                 | Variable-length batch serving  | Supports paged KV cache with page table lookup (e.g., SGLang-style); async pipeline variant               |
| Paged KV                     | Memory-efficient caching        | Uses block-based KV cache with page table indirection; supports vectorized and linear layouts             |
| Legacy batched-gemm-softmax-gemm | Original fused attention kernels | Fusion of batched GEMM, softmax, and GEMM for attention computation                                       |

These implementations enable scaling to very long sequences in NLP, efficient incremental decoding, and memory-efficient serving for transformer-based architectures.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:1-43](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:1-30](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:1-33]()

---

## Split-KV Attention

Split-KV attention tackles extremely long sequences by partitioning (splitting) the KV cache into segments along the sequence length dimension, allowing staged computation and numerically stable recombination.

### Architecture and Data Flow

Split-KV implements a **two-stage pipeline**:

1. **Stage 1 (SplitKV Kernel)**: Runs one kernel per split of K and V, computing partial attention results (Q @ K split), producing partial accumulators and log-sum-exp (LSE) values.

2. **Stage 2 (Combine Kernel)**: Combines LSE values and normalizes partial outputs from all splits into a final attention output using log-sum-exp stable arithmetic.

```mermaid
flowchart TD
    Q["Q tensor"]
    K_splits["K/V splits along seqlen"]

    subgraph "Stage 1: FmhaFwdSplitKVKernel"
        SK1["Split 0: Q@K0, softmax, @V0"]
        SK2["Split 1: Q@K1, softmax, @V1"]
        SKN["Split N: Q@KN, softmax, @VN"]
    end

    LSE_acc["LSE accumulators per split"]
    O_acc["O accumulators per split"]

    subgraph "Stage 2: FmhaFwdSplitKVCombineKernel"
        Combine["Combine LSEs<br/>Normalize accumulators"]
    end

    O_final["Final output O"]

    Q --> SK1
    Q --> SK2
    Q --> SKN
    K_splits --> SK1
    K_splits --> SK2
    K_splits --> SKN

    SK1 --> LSE_acc
    SK2 --> LSE_acc
    SKN --> LSE_acc
    SK1 --> O_acc
    SK2 --> O_acc
    SKN --> O_acc

    LSE_acc --> Combine
    O_acc --> Combine
    Combine --> O_final
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:44-173](),  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp:1-108]()

### Key Classes and Pipelines

- `FmhaFwdSplitKVKernel`: Computes partial attention outputs per KV split.
- `FmhaFwdSplitKVCombineKernel`: Merges partial LSE and output accumulators from splits.
- Pipelines supporting split KV:
  - `BlockFmhaFwdSplitKVPipelineQRKSVS`: Primary pipeline with register-packed Q loading.
  - `BlockFmhaFwdSplitKVPipelineNWarpSShuffleQRKSVS`: Multiwarp pipeline with shuffle optimizations.

```mermaid
classDiagram
    class FmhaFwdSplitKVKernel {
        +FmhaPipeline
        +EpiloguePipeline
        +kBlockPerCu
        +operator()
    }
    
    class BlockFmhaFwdSplitKVPipelineQRKSVS {
        +name = "qr"
        +operator()
    }
    
    class BlockFmhaFwdSplitKVPipelineNWarpSShuffleQRKSVS {
        +name = "qr_nwarp_sshuffle"
        +operator()
    }
    
    class FmhaFwdSplitKVCombineKernel {
        +BlockFmhaSplitKVCombinePipeline
        +kLogMaxSplits
        +operator()
    }
    
    FmhaFwdSplitKVKernel --> BlockFmhaFwdSplitKVPipelineQRKSVS
    FmhaFwdSplitKVKernel --> BlockFmhaFwdSplitKVPipelineNWarpSShuffleQRKSVS
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:38-47](),  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp:22-108]()

### Split Count Optimization

The combine kernel’s template parameter `kLogMaxSplits` dictates maximum splits as powers of two. The runtime dispatch selects the smallest suitable kernel based on actual splits.

```cpp
// Pseudocode for combine kernel dispatch:
if (a.num_splits <= 8) {
    instance<3>::run(s, a);  // 2^3=8 splits supported
} else if (a.num_splits <= 16) {
    instance<4>::run(s, a);
} else if (a.num_splits <= 32) {
    instance<5>::run(s, a);
} else if (a.num_splits <= 64) {
    instance<6>::run(s, a);
} else if (a.num_splits <= 128) {
    instance<7>::run(s, a);
}
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:227-239](),  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_combine_kernel.hpp:1-100]()

### Paged KV Cache Support in Split-KV

Paged KV caches are supported via a block table indirection. Logical KV blocks map to physical pages through a `block_table_ptr` array, enabling memory-efficient large KV cache management.

```mermaid
flowchart LR
    subgraph "Logical KV Blocks"
        L0["Block 0"]
        L1["Block 1"]
        L2["Block 2"]
        L3["Block 3"]
    end
    
    subgraph "Block Table"
        BT["block_table_ptr<br/>[batch, max_blocks]"]
    end
    
    subgraph "Physical Pages"
        P5["Page 5"]
        P12["Page 12"]
        P3["Page 3"]
        P8["Page 8"]
    end
    
    L0 --> BT
    L1 --> BT
    L2 --> BT
    L3 --> BT
    
    BT --> P5
    BT --> P12
    BT --> P3
    BT --> P8
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:75-76](),  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp:210-221]()

---

## Append-KV for Incremental Decoding

Append-KV is optimized for autoregressive decoding scenarios where KV caches are updated incrementally with newly generated tokens without recomputing existing KV entries.

### Data Flow Diagram for Append-KV

```mermaid
flowchart LR
    subgraph "Existing Cache"
        K_old["K cache<br/>[batch, seqlen_k, nhead, hdim]"]
        V_old["V cache<br/>[batch, seqlen_k, nhead, hdim]"]
    end
    
    subgraph "New Tokens"
        K_new["K_new<br/>[batch, seqlen_knew, nhead, hdim]"]
        V_new["V_new<br/>[batch, seqlen_knew, nhead, hdim]"]
        Q["Q (current)<br/>[batch, seqlen_q, nhead, hdim]"]
    end
    
    subgraph "FmhaFwdAppendKVKernel"
        Append["Append K_new to K<br/>Append V_new to V<br/>Optional: Apply Rotary Embedding"]
    end
    
    subgraph "Updated Cache"
        K_updated["K updated<br/>[batch, seqlen_k+seqlen_knew, ...]"]
        V_updated["V updated"]
    end
    
    K_old --> Append
    V_old --> Append
    K_new --> Append
    V_new --> Append
    Append --> K_updated
    Append --> V_updated
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:28-71](),  
[example/ck_tile/01_fmha/fmha_fwd.hpp:416-460]()

### Rotary Embedding Integration

Optionally, rotary embeddings (RoPE) can be applied only to the new key tokens during the append operation. The cosine and sine tables are passed by pointer, and a rotary dimension limit governs how many dimensions are rotated.

```mermaid
flowchart TD
    K_new["New K tokens"]
    Rotary_cos["rotary_cos_ptr"]
    Rotary_sin["rotary_sin_ptr"]
    
    subgraph "BlockFmhaFwdAppendKVPipeline"
        Check{"rotary_dim > 0?"}
        Apply["Apply rotary to first rotary_dim dims"]
        NoRotary["Use K_new as-is"]
    end
    
    Cache["Append to K cache"]
    
    K_new --> Check
    Rotary_cos --> Apply
    Rotary_sin --> Apply
    Check -->|Yes| Apply
    Check -->|No| NoRotary
    Apply --> Cache
    NoRotary --> Cache
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:142-151](),  
[example/ck_tile/01_fmha/fmha_fwd.hpp:434-437]()

### Kernel Tile Size Parameters

Append-KV kernels offer several tile size parameters to tune performance, controlling dimensions over Q sequence length, K sequence length, and Q/V head dimensions:

| Parameter | Description                  | Typical Values                  |
|-----------|------------------------------|--------------------------------|
| `F_bs`    | Tile size along Q sequence length | 16, 32                       |
| `F_bsk`   | Tile size along K sequence length | 64, 128, 256                 |
| `F_bd`    | Tile size along Q head dim    | 32, 64, 128, 256              |
| `F_bdv`   | Tile size along V head dim    | 32, 64, 128, 256              |

These parameters define the block processing granularity.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:91-107](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:209-320]()

### Paged KV Cache Support

Append-KV supports paged KV cache with block table indirection, allowing incremental updates in the paged KV cache context.

```cpp
// excerpt from fmha_fwd_appendkv_args struct:
void* block_table_ptr;
ck_tile::index_t batch_stride_block_table;
ck_tile::index_t page_block_size;
const void* cache_batch_idx;  // For batch-mode KV cache access
```

Sources:  
[example/ck_tile/01_fmha/fmha_fwd.hpp:439-443](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:147-151]()

---

## Batch Prefill for Variable-Length Batches

Batch Prefill kernels efficiently serve batches of variable-length sequences in a single kernel. This uses paged KV cache with explicit page table lookup and asynchronous pipeline loading.

### Data Flow and Components

```mermaid
flowchart TD
    subgraph "Input Batch"
        Q["Q varying seqlens<br/>[total_tokens, nhead, hdim]"]
        seqstart_q["seqstart_q_ptr<br/>Offsets per sequence"]
        seqstart_k["seqstart_k_ptr<br/>KV offsets"]
    end
    
    subgraph "Paged KV Cache"
        PT["block_table_ptr<br/>Page table per batch"]
        Pages["Physical pages<br/>[num_pages, page_size, ...]"]
    end
    
    subgraph "FmhaBatchPrefillKernel"
        Lookup["Lookup pages via<br/>block_table_ptr"]
        Compute["Compute attention per sequence"]
    end
    
    O["Output<br/>[total_tokens, nhead, hdim]"]
    
    Q --> Compute
    seqstart_q --> Compute
    seqstart_k --> Lookup
    PT --> Lookup
    Pages --> Lookup
    Lookup --> Compute
    Compute --> O
```

Supports sequences with varied lengths by batch-aware page indirection.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:30-100](),  
[example/ck_tile/01_fmha/fmha_fwd.hpp:462-497]()

### Pipeline Variants and Kernel Classes

Batch Prefill uses asynchronous pipeline variants:

```python
FMHA_BATCH_PREFILL_PIPELINE_MAP = {
    "qr_async": "ck_tile::BlockFmhaBatchPrefillPipelineQRKSVSAsync",
}
```

**Kernel Class Structure:**

```mermaid
classDiagram
    class FmhaBatchPrefillKernel {
        +BlockFmhaBatchPrefillPipelineQRKSVSAsync
        +kBlockPerCu
        +operator()
    }
    
    class fmha_batch_prefill_args {
        +block_table_ptr
        +batch_stride_block_table
        +page_block_size
        +is_gappy
        +seqstart_q_ptr
        +seqstart_k_ptr
        +seqlen_k_ptr
    }
    
    FmhaBatchPrefillKernel --> fmha_batch_prefill_args
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:28-33](),  
[example/ck_tile/01_fmha/fmha_fwd.hpp:462-497]()

### Gappy and Non-Gappy Modes

Two modes handle variable-length batches differently:

- **Non-gappy mode**: `seqstart_k_ptr` stores cumulative KV offsets, sequences are contiguous.
- **Gappy mode**: `seqstart_k_ptr` stores local offsets; KV sequence lengths use `seqlen_k_ptr`; supports sparse or paged KV cache.

Sources:  
[example/ck_tile/01_fmha/fmha_fwd.hpp:275-283](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:1-150]()

---

## Legacy Batched-GEMM-Softmax-GEMM Attention Kernels

Older fused attention kernels perform the attention mechanism by combining batched GEMM, softmax, and GEMM in a single kernel. These remain in the CK codebase for compatibility and certain use-cases.

### Kernel Characteristics

- Implements fusion of:
  - Batched GEMM: Q @ K^T
  - Softmax applied on logits
  - Batched GEMM: softmax outputs @ V
- Uses XDL and buffer load intrinsics for high performance.
- Supports various tensor layouts and element-wise operations.

Found primarily in the `ck/tensor_operation/gpu/grid` and `ck/tensor_operation/gpu/device/impl` namespaces.

Sources:  
[include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_softmax_gemm_xdl_cshuffle_v1.hpp:1-173](),  
[include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_softmax_gemm_xdl_cshuffle.hpp:1-200]()

---

## Comparison of FMHA Specialized Variants

| Feature                   | Split-KV                    | Append-KV                    | Batch Prefill                |
|---------------------------|-----------------------------|------------------------------|------------------------------|
| Use Case                  | Very long sequences          | Incremental decoding          | Variable-length batch         |
| Kernel Count              | Two-stage (split + combine) | Single kernel                 | Single kernel                 |
| KV Splitting              | Yes (along sequence dim)    | No                           | No                           |
| KV Cache Update           | No                          | Yes (append new tokens)       | Read-only                    |
| Rotary Embedding Support  | No                          | Yes                          | No                           |
| Paged KV Cache            | Optional                    | Optional                     | Mandatory                    |
| Log-Sum-Exp Combination   | Yes                         | No                           | No                           |
| Variable Sequence Length  | Batch only                  | Yes                          | Native support               |
| Page Table Use            | Optional                    | Optional                     | Required                    |

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:1-300](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:1-250](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:1-200]()

---

## Data Type and Configuration Support

FMHA specialized kernels support a wide range of floating-point types and tensor layouts:

| Data Type        | Description                | Typical Head Dimensions       |
|------------------|----------------------------|------------------------------|
| `fp32`           | 32-bit floating-point      | 32, 64, 128, 256             |
| `fp16`           | 16-bit floating-point      | 32, 64, 128, 256             |
| `bf16`           | bfloat16                   | 32, 64, 128, 256             |
| `fp8`            | 8-bit floating-point       | 64, 128, 256                 |
| `fp8bf16`        | FP8 input, BF16 output     | 64, 128, 256                 |
| `fp8fp32`        | FP8 input, FP32 output     | 64, 128, 256                 |

### Split-KV Tile Size Examples

| Head Dim | M0  | N0  | K0  | N1  | K1  | K0max |
|----------|-----|-----|-----|-----|-----|--------|
| 64       | 64  | 64  | 32  | 64  | 32  | 64     |
| 128      | 64  | 128 | 32  | 128 | 32  | 128    |
| 256      | 64  | 128 | 32  | 256 | 32  | 256    |

### Append-KV Tile Size Examples

| Head Dim | bs  | bsk | bd  | bdv  |
|----------|-----|-----|-----|------|
| 64       | 16  | 64  | 64  | 64   |
| 64       | 32  | 128 | 64  | 64   |
| 128      | 16  | 128 | 128 | 128  |
| 128      | 32  | 256 | 128 | 128  |
| 256      | 16  | 256 | 256 | 256  |
| 256      | 32  | 512 | 256 | 256  |

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:622-654](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:209-320](),  
[example/ck_tile/01_fmha/fmha_fwd.hpp:52-165]()

### Other Key Configuration Aspects

- Layouts (`LAYOUT_MAP`): Typically RowMajor or ColumnMajor for the V tensor.
- Padding flags to zero-pad sequence lengths or head dims for alignment.
- Bias support: No bias, elementwise bias, Alibi bias, etc.
- Masking: Generic attention masks including causal masks via `FmhaMask`.
- LSE Storage: Optional storage of log-sum-exp for numeric stability.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:407-482](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:142-177](),  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:46-62]()

---

## API Usage and Integration

### Kernel Launch API Functions

Specialized variants expose generated API functions for kernel launch with traits and argument structs defining configuration and pointers.

```mermaid
flowchart LR
    subgraph "Split-KV"
        API1["fmha_fwd_splitkv()<br/>Trait, Args"]
    end
    
    subgraph "Append-KV"
        API2["fmha_fwd_appendkv()<br/>Trait, Args"]
    end
    
    subgraph "Batch Prefill"
        API3["fmha_batch_prefill()<br/>Trait, Args"]
    end
    
    Stream["stream_config<br/>Log Level, Stream ID"]
    
    API1 --> Stream
    API2 --> Stream
    API3 --> Stream
```

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:250-274](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:73-80](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:199-220]()

### Example: Split-KV Kernel Launcher Usage

```cpp
fmha_fwd_splitkv_traits traits;
traits.dtype = "fp16";
traits.hdim_q = 128;
traits.hdim_v = 128;
// Additional traits configuration

fmha_fwd_splitkv_args args;
args.q_ptr = q_device_ptr;
args.k_ptr = k_device_ptr;
args.v_ptr = v_device_ptr;
args.num_splits = 4;
args.lse_acc_ptr = lse_acc_buffer;
args.o_acc_ptr = o_acc_buffer;
args.lse_ptr = lse_output;
args.o_ptr = o_output;
// Set dimensions, strides, and flags accordingly

ck_tile::stream_config stream{stream_id, true, 1};
float elapsed_ms = fmha_fwd_splitkv(traits, args, stream);
```

Sources:  
[example/ck_tile/01_fmha/fmha_fwd.hpp:327-414](),  
[example/ck_tile/01_fmha/fmha_fwd_runner.hpp:1-50]()

### Example: Append-KV Kernel Launcher Usage

```cpp
fmha_fwd_appendkv_args args;
args.q_ptr = q_ptr;
args.k_ptr = k_cache_ptr;
args.v_ptr = v_cache_ptr;
args.knew_ptr = knew_ptr;   // new keys
args.vnew_ptr = vnew_ptr;   // new values
args.seqlen_knew = new_token_count;

// Rotary embedding parameters
args.rotary_cos_ptr = cos_table;
args.rotary_sin_ptr = sin_table;
args.rotary_dim = 64; // rotate first 64 dims

float elapsed_ms = fmha_fwd_appendkv(traits, args, stream);
```

Sources:  
[example/ck_tile/01_fmha/fmha_fwd.hpp:416-460](),  
[example/ck_tile/01_fmha/fmha_fwd_runner.hpp:100-200]()

---

## Hardware and Performance Optimizations

### Occupancy and Scheduling

Kernel occupancy (blocks per compute unit) is tuned based on kernel parameters like bias presence, dropout, and head dimension sizes to maximize GPU utilization.

```cpp
static constexpr ck_tile::index_t kBlockPerCu = [] {
    if constexpr(BiasEnum != BlockAttentionBiasEnum::NO_BIAS && kHasDropout)
        return 1; // reduce resource use for bias + dropout

    if constexpr(kQKHeaddim <= 32)
        return kPadSeqLenK ? 1 : 2;
    else if constexpr(kQKHeaddim <= 64)
        return kPadSeqLenK ? 2 : 3;
    else if constexpr(kQKHeaddim <= 128)
        return 2;
    else
        return 1;
}();
```

Sources:  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:30-34](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:66-78]()

### Memory and Pipeline Optimizations

- Vectorized data access with AMD-specific buffer load intrinsics.
- Use of LDS for intra-block data sharing.
- Async copy pipelines to hide memory latency.
- Specialized scheduling and pipeline selection per kernel variant for reduced synchronization and improved throughput.

Sources:  
[include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp:1-108](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:28-71](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:30-100]()

---

## Relationship with Other FMHA Components

The FMHA specialized variants are integrated within the broader FMHA framework in CK, alongside standard forward and backward pass kernels and various pipeline components.

```mermaid
graph TD
    FMHA["Flash Multi-head Attention (FMHA)"]

    FMHA_FWD["FMHA Forward"]
    FMHA_BWD["FMHA Backward"]
    FMHA_SPLIT["FMHA Split KV"]
    FMHA_APPEND["FMHA Append KV"]

    FMHA --> FMHA_FWD
    FMHA --> FMHA_BWD
    FMHA --> FMHA_SPLIT
    FMHA --> FMHA_APPEND

    subgraph "Split KV Components"
        SPLIT_KERNEL["FmhaFwdSplitKVKernel"]
        COMBINE_KERNEL["FmhaFwdSplitKVCombineKernel"]
        QR_PIPELINE["QR Pipeline Variants"]
        SPLIT_KERNEL --- QR_PIPELINE
        SPLIT_KERNEL --- COMBINE_KERNEL
    end

    FMHA_SPLIT --> SPLIT_KERNEL
```

Sources:  
[include/ck_tile/ops/fmha.hpp:16-17](),  
[include/ck_tile/ops/fmha.hpp:28-32]()

---

## Performance Considerations and Best Practices

- **Split count selection for Split-KV** should balance compute overhead and memory use.
- **Tile sizes** should be chosen to match GPU architecture capabilities (e.g., GFX11 tuning).
- **Data type choice** impacts speed and stability: FP8/BF8 for speed, FP16/BF16 for numeric stability.
- **Paged KV cache** saves memory but adds indirection overhead.
- For shorter sequences, prefer standard FMHA variants for lower latency.

Sources:  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:622-636](),  
[example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:662-693]()

---

# Summary

This section detailed the specialized FMHA variants:

- **Split-KV**: For very long sequences with two-stage pipeline and log-sum-exp combination.
- **Append-KV**: Efficient incremental KV cache update with rotary embedding support for autoregressive decoding.
- **Batch Prefill**: Variable-length batch processing using a paged KV cache and asynchronous table lookup.
- **Legacy batched-gemm-softmax-gemm** kernels remain for backward compatibility.

These extend the CK FMHA landscape to cover diverse transformer workloads with optimized memory usage, kernel occupancy, and pipeline designs driving state-of-the-art AMD GPU performance.

---

# Sources

- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:1-166]  
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:1-206]  
- [example/ck_tile/01_fmha/codegen/ops/fmha_batch_prefill.py:1-165]  
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_kernel.hpp:1-108]  
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_splitkv_combine_kernel.hpp:1-100]  
- [include/ck_tile/ops/fmha/kernel/fmha_batch_prefill_kernel.hpp:1-171]  
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_appendkv_kernel.hpp:1-206]  
- [include/ck_tile/ops/fmha/block/block_masking.hpp:1-171]  
- [include/ck_tile/ops/fmha/pipeline/block_fmha_batch_prefill_pipeline_qr_ks_vs_async.hpp:1-156]  
- [include/ck/tensor_operation/gpu/grid/gridwise_batched_gemm_softmax_gemm_xdl_cshuffle_v1.hpp:1-173]  
- [include/ck_tile/ops/fmha.hpp:1-76]

---

