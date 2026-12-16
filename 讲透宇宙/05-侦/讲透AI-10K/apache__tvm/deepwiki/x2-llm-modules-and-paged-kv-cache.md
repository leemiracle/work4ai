<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · extra page LLM Modules and Paged KV Cache · fetched 2026-11-19 -->

# LLM Modules and Paged KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/contrib/CLML.cmake](cmake/modules/contrib/CLML.cmake)
- [docs/how_to/tutorials/optimize_llm.py](docs/how_to/tutorials/optimize_llm.py)
- [python/tvm/relax/backend/cuda/flashinfer.py](python/tvm/relax/backend/cuda/flashinfer.py)
- [python/tvm/relax/frontend/nn/llm/__init__.py](python/tvm/relax/frontend/nn/llm/__init__.py)
- [python/tvm/relax/frontend/nn/llm/_decode_kernels.py](python/tvm/relax/frontend/nn/llm/_decode_kernels.py)
- [python/tvm/relax/frontend/nn/llm/_kernel_common.py](python/tvm/relax/frontend/nn/llm/_kernel_common.py)
- [python/tvm/relax/frontend/nn/llm/_page_kernels.py](python/tvm/relax/frontend/nn/llm/_page_kernels.py)
- [python/tvm/relax/frontend/nn/llm/_prefill_kernels.py](python/tvm/relax/frontend/nn/llm/_prefill_kernels.py)
- [python/tvm/relax/frontend/nn/llm/kv_cache.py](python/tvm/relax/frontend/nn/llm/kv_cache.py)
- [python/tvm/relax/frontend/nn/llm/position_embedding.py](python/tvm/relax/frontend/nn/llm/position_embedding.py)
- [python/tvm/relax/frontend/nn/llm/tree_attn.py](python/tvm/relax/frontend/nn/llm/tree_attn.py)
- [src/runtime/extra/disco/distributed/socket_session.cc](src/runtime/extra/disco/distributed/socket_session.cc)
- [src/runtime/vm/attn_backend.cc](src/runtime/vm/attn_backend.cc)
- [src/runtime/vm/attn_backend.h](src/runtime/vm/attn_backend.h)
- [src/runtime/vm/attn_utils.h](src/runtime/vm/attn_utils.h)
- [src/runtime/vm/cuda/cuda_graph_builtin.cc](src/runtime/vm/cuda/cuda_graph_builtin.cc)
- [src/runtime/vm/kv_state.cc](src/runtime/vm/kv_state.cc)
- [src/runtime/vm/kv_state.h](src/runtime/vm/kv_state.h)
- [src/runtime/vm/paged_kv_cache.cc](src/runtime/vm/paged_kv_cache.cc)
- [tests/cpp/runtime/attn_aux_data_test.cc](tests/cpp/runtime/attn_aux_data_test.cc)
- [tests/python/relax/nvshmem/test_runtime_builtin_kv_cache_transfer.py](tests/python/relax/nvshmem/test_runtime_builtin_kv_cache_transfer.py)
- [tests/python/relax/test_frontend_nn_llm_kernel_config.py](tests/python/relax/test_frontend_nn_llm_kernel_config.py)
- [tests/python/relax/test_frontend_nn_llm_sequence_prefill_masked.py](tests/python/relax/test_frontend_nn_llm_sequence_prefill_masked.py)
- [tests/python/relax/test_group_gemm_flashinfer.py](tests/python/relax/test_group_gemm_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_cpu.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_cpu.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_metadata.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_metadata.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_mla_flashinfer.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_mla_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_tir.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_tir.py)
- [tests/python/relax/test_runtime_sampling_flashinfer.py](tests/python/relax/test_runtime_sampling_flashinfer.py)
- [tests/scripts/task_jvm_build.sh](tests/scripts/task_jvm_build.sh)

</details>



This page documents the `tvm.relax.frontend.nn.llm` module and its underlying runtime implementation in TVM. It covers paged attention KV cache management, rotary position embeddings (RoPE), tree attention, specialized prefill/decode kernel generation, and the C++ runtime `kv_state` execution engine.

---

## 1. Runtime KV Cache Architecture and State Management (`kv_state`)

TVM implements sequence batching and memory management for large language models through the paged KV cache runtime (`src/runtime/vm/paged_kv_cache.cc` [src/runtime/vm/paged_kv_cache.cc:1-22]()). The cache manages key-value tensors by paging them along the sequence-length dimension into fixed-size blocks (`Page`), avoiding memory fragmentation and enabling efficient prefix sharing across multiple decoding sequences [src/runtime/vm/attn_utils.h:117-168]().

### Key Runtime Data Structures

The runtime uses several core C++ structures defined in `src/runtime/vm/attn_utils.h`:
* `Block`: Represents a contiguous span of pages holding cached KV tokens. It tracks `page_ids`, `seq_length`, `start_pos`, `sink_length`, `sliding_window_offset`, `parent_idx`, and an `external_ref_cnt` to support common prefixes [src/runtime/vm/attn_utils.h:117-168]().
* `Sequence`: Manages active generation sequences, pointing to the last `Block` and tracking total sequence lengths and state flags [src/runtime/vm/attn_utils.h:177-193]().
* `AttnKind`: Enum distinguishing multi-head attention (`kMHA`), multi-head latent attention (`kMLA`), linear attention (`kLinearAttn`), and sliding-window attention (`kMHASliding`) [src/runtime/vm/attn_utils.h:82-87]().
* `RoPEMode`: Enum dictating how rotary position embeddings are applied (`kNone`, `kNormal`, or `kInline`) [python/tvm/relax/frontend/nn/llm/_kernel_common.py:101-110]().

### Runtime Sequence Lifecycle Diagram

```mermaid
graph TD
    A["Client Request"] --> B["vm.builtin.paged_attention_kv_cache_create"]
    B --> C["PagedAttentionKVCacheObj"]
    C --> D["vm.builtin.kv_state_add_sequence"]
    D --> E["vm.builtin.kv_state_begin_forward"]
    E --> F["vm.builtin.attention_kv_cache_attention_with_fused_qkv"]
    F --> G["vm.builtin.kv_state_end_forward"]
    G --> H["vm.builtin.kv_state_remove_sequence"]

    subspan ["C++ Runtime State Machine"]
        C
        D
        E
        F
        G
        H
    end
```
*Sources: `src/runtime/vm/paged_kv_cache.cc:131-300` [src/runtime/vm/paged_kv_cache.cc:131-300](), `src/runtime/vm/attn_utils.h:45-168` [src/runtime/vm/attn_utils.h:45-168]()*

---

## 2. Kernel Factories and Specialized Attention Kernels

The `tvm.relax.frontend.nn.llm` package contains Python kernel factories that generate specialized TensorIR (`s_tir`) functions for hardware backends (CUDA, Metal, WebGPU, and CPU). These are partitioned across modular submodule files:
* `_kernel_common.py`: Shared enums, tile allocators, causal mask builders, RoPE helpers, and the online-softmax macro bundle (`_make_prefill_macros`) [python/tvm/relax/frontend/nn/llm/_kernel_common.py:20-33]().
* `_page_kernels.py`: Page management routines including `_kv_cache_transpose_append`, `_copy_single_page`, and `_compact_kv_copy` [python/tvm/relax/frontend/nn/llm/kv_cache.py:28-34]().
* `_prefill_kernels.py`: Online-softmax prefill attention kernels supporting paged, ragged, dense, and MLA storage layouts (`_attention_prefill`, `_attention_prefill_ragged`, `_attention_prefill_mla`) [python/tvm/relax/frontend/nn/llm/_prefill_kernels.py:20-27]().
* `_decode_kernels.py`: Token decode attention kernels and state-merge helpers (`_attention_decode`, `_merge_state_inplace`) [python/tvm/relax/frontend/nn/llm/kv_cache.py:30-30]().

### Kernel Generation and Dispatch Flow

```mermaid
graph TD
    subspan ["Python Frontend Layer"]
        A["PagedKVCache"] --> B["_attention_prefill"]
        A --> C["_attention_decode"]
        A --> D["_kv_cache_transpose_append"]
    end
    subspan ["TensorIR Generation"]
        B --> E["_make_prefill_macros"]
        C --> F["_merge_state_inplace"]
        D --> G["S-TIR IRModule"]
    end
    subspan ["Target Compilation"]
        G --> H["tvm_tirx.tirx.compile"]
        H --> I["Compiled GPU/CPU Kernel"]
    end
```
*Sources: `python/tvm/relax/frontend/nn/llm/kv_cache.py:20-120` [python/tvm/relax/frontend/nn/llm/kv_cache.py:20-120](), `python/tvm/relax/frontend/nn/llm/_kernel_common.py:20-50` [python/tvm/relax/frontend/nn/llm/_kernel_common.py:20-50]()*

---

## 3. Rotary Position Embeddings (RoPE)

Positional encodings such as LLaMA-style RoPE, GPT-J RoPE, and extended scaling variants (LLaMA-3, LLaMA-4, LongRoPE) are implemented in `python/tvm/relax/frontend/nn/llm/position_embedding.py` [python/tvm/relax/frontend/nn/llm/position_embedding.py:18-20]().

### Supported RoPE Scaling Rules

| Function Name | Description | Key Parameters |
| :--- | :--- | :--- |
| `rope_freq_default` | Standard inverse frequency computation | `theta`, `d_range` [python/tvm/relax/frontend/nn/llm/position_embedding.py:33-68]() |
| `rope_freq_gptj` | GPT-J style strided dimension frequency | `theta`, `d_range` [python/tvm/relax/frontend/nn/llm/position_embedding.py:71-78]() |
| `rope_freq_llama3` | LLaMA-3 smoothed low/high frequency scaling | `factor`, `low_freq_factor`, `high_freq_factor` [python/tvm/relax/frontend/nn/llm/position_embedding.py:131-163]() |
| `rope_freq_longrope` | LongRoPE scaling with external factors | `max_position_embeddings`, `ext_factors` [python/tvm/relax/frontend/nn/llm/position_embedding.py:165-189]() |

*Sources: `python/tvm/relax/frontend/nn/llm/position_embedding.py:33-189` [python/tvm/relax/frontend/nn/llm/position_embedding.py:33-189]()*

---

## 4. Tree Attention

Tree attention (implemented in `python/tvm/relax/frontend/nn/llm/tree_attn.py`) optimizes speculative decoding by computing attention over tree-structured candidate token verification graphs [python/tvm/relax/frontend/nn/llm/tree_attn.py:20-22]().

### Tree Attention Checking Logic

The kernel validates tree relationships using parent-child index arrays passed alongside the query and key-value buffers [python/tvm/relax/frontend/nn/llm/tree_attn.py:49-66]():
```python
def _check_tree_order(tree_order_indptr, tree_order, batch, row, col, kv_len, qo_len):
    tree_order_len = tree_order_indptr[batch + 1] - tree_order_indptr[batch]
    tree_start = kv_len - tree_order_len
    child_idx_in_tree = row + tree_order_len - qo_len
    parent_idx_in_tree = col - tree_start
    return tirx.all(
        col < kv_len,
        tirx.any(
            col < tree_start,
            tirx.all(
                tree_order[tree_order_indptr[batch] + child_idx_in_tree, 0]
                >= tree_order[tree_order_indptr[batch] + parent_idx_in_tree, 0],
                tree_order[tree_order_indptr[batch] + child_idx_in_tree, 0]
                < tree_order[tree_order_indptr[batch] + parent_idx_in_tree, 1],
            ),
        ),
    )
```
*Sources: `python/tvm/relax/frontend/nn/llm/tree_attn.py:49-66` [python/tvm/relax/frontend/nn/llm/tree_attn.py:49-66]()*

---

## 5. Frontend Abstractions and Python Bindings (`PagedKVCache`)

The `PagedKVCache` class exposed in `python/tvm/relax/frontend/nn/llm/kv_cache.py` provides high-level Relax `nn.Module` abstractions used when compiling end-to-end language models [python/tvm/relax/frontend/nn/llm/kv_cache.py:122-124]().

### Methods of `PagedKVCache`
* `attention_with_fused_qkv(layer_id, qkv, num_qo_heads, sm_scale)`: Computes attention with fused QKV input tensors, applying inline rotary position embeddings and updating the cache [python/tvm/relax/frontend/nn/llm/kv_cache.py:127-162]().
* `self_attention(layer_id, q, k, v, sm_scale)`: Fine-grained ragged self-attention computation API [python/tvm/relax/frontend/nn/llm/kv_cache.py:164-185]().

*Sources: `python/tvm/relax/frontend/nn/llm/kv_cache.py:122-185` [python/tvm/relax/frontend/nn/llm/kv_cache.py:122-185]()*

---

