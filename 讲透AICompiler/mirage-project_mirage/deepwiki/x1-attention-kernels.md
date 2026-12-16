<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · extra page Attention Kernels · fetched 2026-11-17 -->

# Attention Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh](include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_prefill_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_sm100_2sm.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_sm100_2sm.cuh)
- [include/mirage/persistent_kernel/tasks/common/utils.cuh](include/mirage/persistent_kernel/tasks/common/utils.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/task_header.cuh](include/mirage/persistent_kernel/tasks/hopper/task_header.cuh)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_decode.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_decode.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_prefill.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_mla_prefill.cu)
- [tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_sm100_mla.cu](tests/runtime_python/blackwell/sm100_mla/runtime_kernel_wrapper_sm100_mla.cu)
- [tests/runtime_python/blackwell/sm100_mla/setup.py](tests/runtime_python/blackwell/sm100_mla/setup.py)
- [tests/runtime_python/blackwell/sm100_mla/test_mla_attention.py](tests/runtime_python/blackwell/sm100_mla/test_mla_attention.py)
- [tests/runtime_python/blackwell/sm100_mla/test_mla_mtp.py](tests/runtime_python/blackwell/sm100_mla/test_mla_mtp.py)
- [tests/runtime_python/runtime_kernel_wrapper.cu](tests/runtime_python/runtime_kernel_wrapper.cu)
- [tests/runtime_python/setup.py](tests/runtime_python/setup.py)
- [tests/runtime_python/test_attention/runtime_kernel_wrapper.cu](tests/runtime_python/test_attention/runtime_kernel_wrapper.cu)
- [tests/runtime_python/test_attention/setup.py](tests/runtime_python/test_attention/setup.py)
- [tests/runtime_python/test_attention/test_multitoken_paged_attention.py](tests/runtime_python/test_attention/test_multitoken_paged_attention.py)
- [tests/runtime_python/test_linear.py](tests/runtime_python/test_linear.py)
- [tests/runtime_python/test_norm_linear.py](tests/runtime_python/test_norm_linear.py)
- [tests/runtime_python/test_silu_mul_linear.py](tests/runtime_python/test_silu_mul_linear.py)

</details>



This page documents the paged attention kernel implementations used by the PersistentKernel runtime system. These are custom CUDA kernels optimized for LLM inference that support multi-token prefill and decoding with paged KV-cache management, FlashAttention-2 optimizations, and architecture-specific features (Ampere, Hopper, Blackwell).

For attention kernel integration with the persistent kernel task system, see [Task Graph Generation and Runtime](3.3). For KV-cache page management and memory allocation, see [Paged KV-Cache Management](3.6). For other CUDA kernels like linear algebra operations, see [Linear Algebra Kernels](3.5.1).

## Overview

Mirage implements paged attention kernels that process multiple tokens per request in a single kernel invocation, supporting both prefill (processing multiple query tokens) and decoding (single query token) phases:

| Kernel Variant | Function Name | Architecture | Key Features |
|----------------|---------------|--------------|--------------|
| Ampere Multi-token | `multitoken_paged_attention_task_impl_4_16` | sm_80 | MMA m16n16k16, async copy, tiled layouts |
| Hopper Multi-token | `multitoken_paged_attention_hopper_impl` | sm_90a | WGMMA m64n64k16, TMA, producer-consumer warpgroups |
| Blackwell Multi-token | `multitoken_paged_attention_sm100_task_impl` | sm_100 | WGMMA m64n64k16, 2SM multicast, enhanced barriers |
| Blackwell MLA | `mla_decode_sm100_task_impl` | sm_100 | Multi-head Latent Attention, TMA tiled descriptors |
| Blackwell MLA MTP | `mla_mtp_decode_sm100_task_impl` | sm_100 | Multi-Token Prediction (Q_LEN 1-4), Split-K support |

All variants share common architectural patterns:
- **Paged KV-cache access**: Use indirect indexing through page tables to access non-contiguous memory [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:108-129]().
- **Multi-token processing**: Handle 1-8 query tokens per request with causal masking [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:39-40]().
- **Chunked KV processing**: Process KV cache in 64-128 token tiles to fit in shared memory [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:68-71]().
- **Double buffering**: Overlap memory loads with computation for KV tiles [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:77-80]().
- **Online FlashAttention**: Track running max and sum to avoid materializing full attention matrix [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:480-550]().
- **Optional features**: RMS normalization and rotary position embeddings (RoPE) [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:51-57]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:1-689](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:1-1000](), [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh:1-689](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:1-91]()

## Paged Attention Architecture

The paged attention system uses an indirect memory access pattern where KV-cache is allocated in fixed-size pages, allowing non-contiguous memory allocation and efficient memory utilization for variable-length sequences.

**Title: Paged KV-Cache Access Pattern**

```mermaid
graph TB
    subgraph "Per-Request Metadata"
        QO_INDPTR["qo_indptr_buffer_ptr<br/>Token ranges per request"]
        KV_INDPTR["paged_kv_indptr_buffer_ptr<br/>Page ranges per request"]
        KV_INDICES["paged_kv_indices_buffer_ptr<br/>Physical page IDs"]
        LAST_LEN["paged_kv_last_page_len_buffer_ptr<br/>Tokens in final page"]
    end
    
    subgraph "Logical View"
        REQUEST["request_id<br/>Tokens: [first_token_pos - last_token_pos]<br/>Seq Length: seq_len"]
        LOGICAL["Logical KV sequence<br/>[0, 1, 2, ..., seq_len]"]
    end
    
    subgraph "Physical Memory"
        PAGE0["Page Index[0]<br/>Tokens [0-PAGE_SIZE]"]
        PAGE1["Page Index[1]<br/>Tokens [PAGE_SIZE-2*PAGE_SIZE]"]
        PAGEN["Page Index[N]<br/>Tokens in last page"]
    end
    
    REQUEST --> QO_INDPTR
    REQUEST --> KV_INDPTR
    KV_INDPTR --> KV_INDICES
    KV_INDICES --> PAGE0
    KV_INDICES --> PAGE1
    KV_INDICES --> PAGEN
    LOGICAL -.maps to.-> PAGE0
    LOGICAL -.maps to.-> PAGE1
    LOGICAL -.maps to.-> PAGEN
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:81-104](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:91-113]()

The kernel loads page indices into shared memory at the start of execution and uses them to compute physical addresses for each KV tile access:

```cpp
// Load the paged KV indices into shared memory [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:108-116]
__shared__ __align__(16) int page_indices[MAX_PAGES_PER_REQUEST];
#pragma unroll
for (int i = threadIdx.x; i < num_pages * sizeof(int) / 16; i += NUM_THREADS) {
    __uint128_t const *src_ptr = reinterpret_cast<__uint128_t const *>(paged_kv_indices_buffer_ptr) + i;
    __uint128_t *dst_ptr = reinterpret_cast<__uint128_t *>(page_indices) + i;
    *dst_ptr = *src_ptr;
}
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:108-129](), [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:260-273]()

## Multitoken Paged Attention Kernel (Ampere)

The Ampere implementation serves as the baseline architecture, using traditional MMA instructions and async copy primitives available on sm_80 hardware.

### Template Parameters and Configuration

The `multitoken_paged_attention_task_impl_4_16` function is defined with the following template signature:

```cpp
template <typename T,
          int NUM_QO_HEADS,
          int NUM_KV_HEADS,
          int KV_CACHE_STRIDE,
          int QKV_STRIDE,
          int O_STRIDE,
          int HEAD_DIM,
          int MAX_SEQ_LEN,
          int PAGE_SIZE,
          int MAX_TOKENS = 8>
__device__ __forceinline__ void multitoken_paged_attention_task_impl_4_16(...)
```

Key compile-time constants:
- `MAX_TOKENS = 8`: Maximum query tokens processed per invocation [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:39]().
- `KV_TILE_SIZE = 64`: Number of KV tokens per shared memory tile [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:68]().
- `CP_CHUNK_SIZE = 16 / sizeof(T)`: Elements per async copy (8 for bfloat16) [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:67]().
- `MMA_ITERS_M = (MAX_TOKENS * NUM_QO_PER_KV + 15) / 16`: MMA iterations over M dimension [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:73]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:30-76]()

### Shared Memory Layout

The kernel uses carefully orchestrated shared memory buffers to enable double buffering and efficient tensor core operations:

**Title: Ampere Shared Memory Layout**

```mermaid
graph TB
    subgraph "Device Memory"
        QKV["qkv_ptr<br/>Packed QKV tensor"]
        PAGED_K["paged_k_cache_ptr<br/>K Cache Pages"]
        PAGED_V["paged_v_cache_ptr<br/>V Cache Pages"]
    end
    
    subgraph "Shared Memory"
        S_Q["S_Q_OFFSET<br/>Query buffer"]
        S_K["S_K_OFFSET<br/>K Tile 0"]
        S_K_BUF["S_K_BUFFER_OFFSET<br/>K Tile 1"]
        S_V["S_V_OFFSET<br/>V Tile 0"]
        S_V_BUF["S_V_BUFFER_OFFSET<br/>V Tile 1"]
        META["Flash Meta Buffers<br/>S_M_BUFFER_OFFSET<br/>S_D_BUFFER_OFFSET<br/>S_O_BUFFER_OFFSET"]
    end
    
    QKV --> S_Q
    PAGED_K --> S_K
    PAGED_K --> S_K_BUF
    PAGED_V --> S_V
    PAGED_V --> S_V_BUF
```

The shared memory layout carefully reuses space, with the output buffer overlapping with FlashAttention metadata buffers since they are used in different kernel phases [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:173-200]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:153-208]()

## Hopper Architecture Optimizations

The Hopper (sm_90a) implementation introduces significant architectural improvements through WGMMA instructions and producer-consumer warpgroups.

### Producer-Consumer Warpgroup Model

Hopper kernels utilize a split model where one warpgroup handles data movement (Producer) and another handles computation (Consumer).

**Title: Hopper Producer-Consumer Execution**

```mermaid
graph TB
    subgraph "Producer Warpgroup"
        LOAD_Q["load_smem(q_smem, q_dmem)"]
        LOAD_KV["cp_async_wait<0><br/>Load KV Tile into S_K/S_V"]
        ARRIVE["arrive(k_barrier, 1)<br/>arrive(v_barrier, 1)"]
    end
    
    subgraph "Consumer Warpgroup"
        WAIT["wait(k_barrier, phase)<br/>wait(v_barrier, phase)"]
        COMPUTE["WGMMA Q @ K^T<br/>Softmax<br/>WGMMA P @ V"]
        DONE["arrive(compute_done, 1)"]
    end
    
    ARRIVE --> WAIT
    DONE --> LOAD_KV
```

The producer-consumer model uses named barriers for synchronization [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:79-80]().

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:73-90](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:269-403]()

## Blackwell and MLA Kernels

Mirage includes specialized support for DeepSeek V3's Multi-head Latent Attention (MLA) on Blackwell (SM100) hardware.

### MLA Decode and MTP

The Blackwell implementation provides high-performance MLA kernels using `tcgen05` (Tensor Core Generation 5) instructions and TMA.

**Title: Blackwell MLA Decode Data Flow**

```mermaid
graph LR
    subgraph "Inputs"
        Q_TM["Q_tm_ptr<br/>TMA Descriptor for Q"]
        KV_TM["KV_tm_ptr<br/>TMA Descriptor for KV"]
    end
    
    subgraph "Kernel Pipeline"
        TMA_LD["TMA Load to SMEM<br/>mbar_tx & cp.async.bulk"]
        TC_MMA["tcgen05.mma<br/>m128n128k16 MMA"]
        SOFTMAX["Online Softmax<br/>row_max & row_sum"]
        TMA_ST["TMA Store to Global<br/>Oout"]
    end
    
    Q_TM --> TMA_LD
    KV_TM --> TMA_LD
    TMA_LD --> TC_MMA
    TC_MMA --> SOFTMAX
    SOFTMAX --> TMA_ST
```

**MLA Configuration Constants:**
- `MLA_D_K = 576`: Total latent key dimension [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:31]().
- `MLA_D_V = 512`: Latent value dimension [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:32]().
- `MLA_TILE_S = 128`: Sequence tile size [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:33]().

The **MLA Multi-Token Prediction (MTP)** kernel variant (`mla_mtp_decode_sm100_task_impl`) supports processing multiple queries (`Q_LEN` up to 4) against the same KV cache, utilizing Split-K parallelism [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:17-23]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:30-50](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:35-63](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:78-91]()

### TMA Tiled Descriptors

Blackwell kernels heavily leverage TMA (Tensor Memory Accelerator) descriptors. In the MLA kernel, `tcgen05.mma` instructions reference shared memory offsets via `make_desc` and instruction descriptors (`idesc_qk`, `idesc_pv`) to control matrix shapes and layouts [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:137-142]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/mla_decode_sm100.cuh:118-142](), [include/mirage/persistent_kernel/tasks/blackwell/mla_mtp_decode_sm100.cuh:158-163]()

## Common Optimization Patterns

### Attention Scaling Optimization

All kernels use base-2 exponentials instead of natural exponentials for better performance by pre-multiplying the scale factor by `log2e`:

```cpp
// include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:76
float const sm_scale = 1.0f / sqrtf(static_cast<float>(HEAD_DIM)) * log2e;
```

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh:76](), [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh:85]()

### Single Batch Decoding

For low-latency single-batch scenarios, Mirage provides a simplified `single_batch_decoding_kernel` that avoids the overhead of general paged metadata when processing a single request [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh:37-50](). This kernel uses a fixed `MAX_SEQ_LEN` of 512 and performs direct cache updates [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh:52-78]().

**Sources:** [include/mirage/persistent_kernel/tasks/ampere/single_batch_decoding.cuh:28-78]()

---

