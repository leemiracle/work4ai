<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · extra page Composable Kernel (CK) Backend · fetched 2026-11-19 -->

# Composable Kernel (CK) Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/attn_bias_utils.py](xformers/attn_bias_utils.py)
- [xformers/csrc/attention/hip_fmha/ck_fmha_util.h](xformers/csrc/attention/hip_fmha/ck_fmha_util.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer_dispatch.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer_dispatch.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h)
- [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h](xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h)
- [xformers/ops/fmha/attn_bias.py](xformers/ops/fmha/attn_bias.py)
- [xformers/ops/fmha/ck.py](xformers/ops/fmha/ck.py)
- [xformers/ops/fmha/ck_splitk.py](xformers/ops/fmha/ck_splitk.py)

</details>



The Composable Kernel (CK) backend provides AMD ROCm GPU support for memory-efficient attention operations in xFormers. This backend implements flash attention-style algorithms optimized for AMD GPUs using the Composable Kernel library.

For NVIDIA GPU backends, see [CUTLASS Backend](#2.1.2) and [Flash Attention Integration](#2.1.1). For the Triton-based implementation, see [Triton Split-K Backend](#2.1.3).

## Backend Architecture

The CK backend is automatically selected when running on AMD ROCm platforms. It provides both forward and backward pass implementations through the `FwOp` and `BwOp` classes, registered as xFormers operators.

**CK Backend Position in Memory-Efficient Attention System**

```mermaid
graph TB
    subgraph "Python API Layer"
        MEA["memory_efficient_attention()"]
        MEA_FW["memory_efficient_attention_forward()"]
        MEA_BW["memory_efficient_attention_backward()"]
    end
    
    subgraph "Dispatch Layer"
        DISPATCH_FW["_dispatch_fw()"]
        DISPATCH_BW["_dispatch_bw()"]
        PRIORITY["Priority List<br/>CUDA: flash3 > flash > cutlass<br/>ROCm: ck"]
    end
    
    subgraph "CK Backend Operators"
        CK_FWOP["ck.FwOp<br/>forward pass"]
        CK_BWOP["ck.BwOp<br/>backward pass"]
        CK_APPLY["FwOp.apply()<br/>BwOp.apply()"]
    end
    
    subgraph "C++ Bindings"
        CPP_FW["efficient_attention_forward_ck"]
        CPP_BW["efficient_attention_backward_ck"]
        CPP_DROPOUT["_ck_rand_uniform"]
    end
    
    subgraph "Composable Kernel Library"
        CK_KERNELS["CK GPU Kernels<br/>AMD-optimized GEMM<br/>Fused attention ops"]
    end
    
    MEA --> DISPATCH_FW
    MEA --> DISPATCH_BW
    MEA_FW --> DISPATCH_FW
    MEA_BW --> DISPATCH_BW
    
    DISPATCH_FW --> PRIORITY
    DISPATCH_BW --> PRIORITY
    PRIORITY --> CK_FWOP
    PRIORITY --> CK_BWOP
    
    CK_FWOP --> CK_APPLY
    CK_BWOP --> CK_APPLY
    
    CK_APPLY --> CPP_FW
    CK_APPLY --> CPP_BW
    CK_APPLY --> CPP_DROPOUT
    
    CPP_FW --> CK_KERNELS
    CPP_BW --> CK_KERNELS
    CPP_DROPOUT --> CK_KERNELS
```

Sources: [xformers/ops/fmha/ck.py:6-7](), [xformers/ops/fmha/dispatch.py:86-189](), [xformers/csrc/attention/attention.cpp:23-37]()

## Forward Operator (`FwOp`)

The `FwOp` class implements the forward pass of memory-efficient attention for AMD ROCm GPUs.

### Implementation and Tiling Strategy

The backend uses a tiled approach to maximize occupancy on AMD GPUs. It dynamically selects tile sizes (MTile) based on the number of Compute Units (CUs) and sequence lengths.

```mermaid
graph TB
    subgraph "Kernel Selection"
        DETERMINE_MTILE["get_fmha_fwd_mtile()<br/>Check CUs vs Batch*Heads*Blocks"]
        SPLIT_KV_CHECK["use_splitkv_smallq()<br/>Check if M is small"]
    end
    
    subgraph "Dispatch Logic"
        BATCHED_DISPATCH["run_batched_forward_mask_bias_dropout_dispatch"]
        GROUPED_DISPATCH["run_grouped_infer_mask_bias_dropout_dispatch"]
    end
    
    subgraph "Tile Configurations"
        TILE_32["FmhaFwdBlockTile<32>"]
        TILE_64["FmhaFwdBlockTile<64>"]
        TILE_128["FmhaFwdBlockTile<128>"]
    end

    DETERMINE_MTILE --> BATCHED_DISPATCH
    BATCHED_DISPATCH --> TILE_128
    BATCHED_DISPATCH --> TILE_64
```

Sources: [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h:177-194](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h:23-81](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h:23-84]()

### Supported Attention Bias Types

The CK backend supports a comprehensive set of attention bias types for various masking patterns:

| Bias Type | Description |
|-----------|-------------|
| `type(None)` | No bias/mask |
| `torch.Tensor` | Arbitrary additive bias |
| `LowerTriangularMask` | Causal mask from top-left |
| `LowerTriangularFromBottomRightMask` | Causal mask aligned bottom-right |
| `BlockDiagonalMask` | Variable sequence lengths |
| `BlockDiagonalCausalMask` | Batched causal sequences |
| `PagedBlockDiagonalPaddedKeysMask` | Paged KV cache for LLM serving |
| `BlockDiagonalCausalLocalAttentionMask` | Causal + sliding window |

Sources: [xformers/ops/fmha/attn_bias.py:21-49](), [xformers/ops/fmha/ck.py:6-7]()

### Tensor Format Handling

The CK backend handles transformations between standard `BMHK` (Batch, Multi-head, Head) and `BMGHK` (Grouped Query Attention) formats.

**Bias Dimension Normalization**
Kernels expect 4D bias tensors. The `get_bias_4d_view` utility expands 2D and 3D biases into the required `(batch_sz, n_heads, n_queries, n_keys)` shape without copying data.

Sources: [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:61-93]()

## Split-K Optimization

For cases with small query lengths but large key/value lengths, the CK backend implements a Split-K strategy to increase parallelism.

**Split-K Dispatch Flow**
1. `use_splitkv_smallq` determines if Split-K is beneficial based on sequence length `M` and head dimension `K`. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_splitkv_smallq_selector.h]()
2. If selected, it dispatches to `batched_infer_splitkv_smallq_mask_bias_dropout_dispatch`. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer.h:32-38]()
3. The Split-K implementation is provided in several variants (`FwOp_S1` to `FwOp_S128`). [xformers/ops/fmha/ck_splitk.py:6-16]()

## Kernel Dispatch and Traits

The backend uses `ck_tile::TileFmhaTraits` to configure kernels at compile-time for specific hardware capabilities and operator requirements.

| Trait | Description |
|-------|-------------|
| `kPadSeqLenK` | Handles sequence lengths that are not multiples of tile size |
| `kPadHeadDimQ` | Handles head dimensions that are not multiples of load length |
| `kBiasEnum` | Specifies `ELEMENTWISE_BIAS` or `NO_BIAS` |
| `kHasDropout` | Enables dropout logic in the pipeline |

Sources: [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_infer_dispatch.h:92-103](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h:86-97]()

## C++ Implementation Details

The core logic resides in templated C++ headers that bridge the PyTorch `at::Tensor` interface with the `ck_tile` library.

### Key Files and Components

- **`ck_fmha_util.h`**: Contains validation macros like `CHECK_NOSPARSE_CONTIGUOUS_CUDA` and hardware detection `get_number_of_cu`. [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:23-48,95-105]()
- **`ck_tiled_fmha_params.h`**: Defines `BatchedForwardParams` and `GroupedForwardParams` structs used to pass data between Python and C++. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_params.h]()
- **`ck_tiled_fmha_fwd_setting.h`**: Defines the `FmhaFwdBlockTile` mappings for different head dimensions (32, 64, 96, 128, 256, 512). [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_fwd_setting.h:14-76]()

### Data Flow (Forward Grouped Mode)

```mermaid
graph LR
    subgraph "Python"
        PY_IN["GroupedForwardParams"]
    end
    
    subgraph "C++ Dispatch"
        GRP_INF["run_grouped_infer_mask_bias_dropout_dispatch"]
        GRP_DISP["grouped_infer_mask_bias_dropout_dispatch::Run"]
    end
    
    subgraph "CK Tile Kernel"
        MK_ARGS["FmhaKernel::MakeKargs"]
        LAUNCH["ck_tile::launch_kernel"]
    end
    
    PY_IN --> GRP_INF
    GRP_INF --> GRP_DISP
    GRP_DISP --> MK_ARGS
    MK_ARGS --> LAUNCH
```

Sources: [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer.h:23-84](), [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_grouped_infer_dispatch.h:61-170]()

## Platform-Specific Considerations

1. **ROCm Only**: This backend is strictly for AMD hardware. It relies on `hipStream_t` and ROCm-specific headers. [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:39-48]()
2. **Contiguity**: Inputs must be contiguous in their last dimension. The `CHECK_NOSPARSE_LASTCONTIGUOUS_CUDA` macro enforces this. [xformers/csrc/attention/hip_fmha/ck_fmha_util.h:33-37]()
3. **Dropout Restrictions**: Currently, the Split-KV implementation does not support dropout. If dropout is requested, the system falls back to the standard (non-split) pipeline. [xformers/csrc/attention/hip_fmha/ck_tiled_fmha_batched_forward.h:29-30]()

---

