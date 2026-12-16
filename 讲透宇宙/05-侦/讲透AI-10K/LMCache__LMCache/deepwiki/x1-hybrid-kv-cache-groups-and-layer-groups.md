<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page Hybrid KV Cache Groups and Layer Groups · fetched 2026-11-19 -->

# Hybrid KV Cache Groups and Layer Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma-kimi-k31-correctness.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma-kimi-k31-correctness.sh)
- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma_bit_correctness.py](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma_bit_correctness.py)
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md](docs/design/integration/vllm/hybrid-kv-cache-groups.md)
- [docs/design/v1/multiprocess/modules/blend.md](docs/design/v1/multiprocess/modules/blend.md)
- [lmcache/cli/commands/bench/server_bench/buffers.py](lmcache/cli/commands/bench/server_bench/buffers.py)
- [lmcache/integration/vllm/kv_cache_group_edits.py](lmcache/integration/vllm/kv_cache_group_edits.py)
- [lmcache/integration/vllm/kv_cache_groups.py](lmcache/integration/vllm/kv_cache_groups.py)
- [lmcache/v1/common/attn_window.py](lmcache/v1/common/attn_window.py)
- [lmcache/v1/kv_layer_groups.py](lmcache/v1/kv_layer_groups.py)
- [lmcache/v1/multiprocess/modules/blend/lookup.py](lmcache/v1/multiprocess/modules/blend/lookup.py)
- [lmcache/v1/multiprocess/modules/blend/read_set.py](lmcache/v1/multiprocess/modules/blend/read_set.py)
- [tests/v1/multiprocess/test_blend_store.py](tests/v1/multiprocess/test_blend_store.py)
- [tests/v1/test_kv_layer_groups_manager.py](tests/v1/test_kv_layer_groups_manager.py)
- [tests/v1/test_vllm_mamba_unified_view_layouts.py](tests/v1/test_vllm_mamba_unified_view_layouts.py)

</details>



## Purpose and Scope

Modern large language models often employ hybrid attention mechanisms, such as interleaving sliding-window attention with full attention layers, Mamba/GDN linear attention, or sparse-MLA [docs/source/mp/hybrid_models.rst:4-7](). This poses challenges for KV cache management, as different layers may have distinct caching requirements, page layouts, and block structures [docs/source/mp/hybrid_models.rst:4-7](). LMCache addresses this by introducing concepts like "engine KV cache groups" and "LMCache KV groups" to efficiently manage and transfer KV cache data for these complex models [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-16](). This page explains how LMCache identifies, groups, and processes these diverse KV cache structures, including reinterpreting recurrent state caches and managing block and chunk geometry under DCP [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-16](), [lmcache/integration/vllm/kv_cache_group_edits.py:2-12]().

Sources:
- [docs/source/mp/hybrid_models.rst:4-11]()
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-16]()
- [lmcache/integration/vllm/kv_cache_group_edits.py:2-12]()

## Hybrid Attention Models Overview

Some models interleave multiple attention types across their layers, commonly combining sliding-window attention with full attention, recurrent state caches, or indexer layers [docs/source/mp/hybrid_models.rst:4-7](). vLLM handles these with its hybrid KV cache manager, which partitions the model's layers into multiple KV cache groups, one for each attention behavior [docs/source/mp/hybrid_models.rst:6-7](). The `LMCacheMPConnector` supports these hybrid models by storing and retrieving KV cache for each group, ensuring prefix caching and KV reuse function seamlessly [docs/source/mp/hybrid_models.rst:9-11]().

LMCache automatically detects a model's KV cache groups during registration [docs/source/mp/hybrid_models.rst:110-111](). The `LMCacheMPConnector` advertises hybrid support to vLLM, ensuring vLLM's hybrid KV cache manager remains enabled without requiring manual fallback flags [docs/source/mp/hybrid_models.rst:113-118]().

Examples of validated hybrid-attention architectures include:
* Gemma 3 & Gemma 4 (Sliding-window + full) [docs/source/mp/hybrid_models.rst:29-34]()
* gpt-oss (Sliding-window + full) [docs/source/mp/hybrid_models.rst:35-37]()
* Qwen3.5 / Qwen3.6 / Qwen3.8 series (Mamba / GDN + full) [docs/source/mp/hybrid_models.rst:38-40]()
* Qwen3.8-Flash-Next (GDN linear-attention + QSA sparse full) [docs/source/mp/hybrid_models.rst:41-43]()
* Kimi-Linear / Kimi K3 (KDA linear-attention + MLA full) [docs/source/mp/hybrid_models.rst:44-49]()
* DeepSeek-V4-Flash / DeepSeek-V4.1-Flash (Sparse-MLA, multiple KV groups) [docs/source/mp/hybrid_models.rst:50-55]()
* GLM 5.1 / 5.2 / 5.3 (Dynamic Sparse Attention) [docs/source/mp/hybrid_models.rst:56-61]()
* MiniMax-M3 (Sparse attention + lightning indexer) [docs/source/mp/hybrid_models.rst:62-64]()

### Object-Group Separation

At KV-cache registration, LMCache can bucket a hybrid model's layers into **object groups** — the unit it stores and retrieves as one object [docs/source/mp/hybrid_models.rst:128-136](). With `--separate-object-groups`, each distinct cross-chunk attention window becomes its own object group: full-attention layers form one group, and each sliding-window size (mamba/GDN included) forms another [docs/source/mp/hybrid_models.rst:133-136](). For Mamba/linear-attention hybrids, object group separation is required so that recurrent states are stored and loaded independently of full-attention layers [docs/source/mp/hybrid_models.rst:146-150]().

Sources:
- [docs/source/mp/hybrid_models.rst:4-11]()
- [docs/source/mp/hybrid_models.rst:29-64]()
- [docs/source/mp/hybrid_models.rst:110-150]()

## Core Concepts and Group Views

LMCache distinguishes between several key concepts for managing hybrid KV caches:

* **Engine KV cache group**: A group defined by the serving engine (e.g., vLLM's `KVCacheConfig.kv_cache_groups`) [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-10](). Each represents a distinct paged-block address space where block IDs are meaningful only within that group [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-10]().
* **`EngineGroupInfo`**: LMCache's engine-neutral, `msgspec`-encoded record of an engine KV cache group [docs/design/integration/vllm/hybrid-kv-cache-groups.md:11-13](), [lmcache/v1/multiprocess/group_view.py:25](). It contains `engine_group_id`, `layer_indices`, `tokens_per_block`, `sw_size_tokens`, `extra_object_group_tag`, and `recurrent_state`.
* **`KVLayerGroupInfo` (`KernelGroupInfo`)**: The server's runtime transfer-kernel dispatch unit [docs/design/integration/vllm/hybrid-kv-cache-groups.md:14-16](), [lmcache/v1/kv_layer_groups.py:160-169](). It is built from `EngineGroupInfo`s and the actual tensors, containing layer indices, `PageBufferShapeDesc`, dtype, and block metrics.
* **`KernelGroupIdentity`**: A `NamedTuple` defined in [lmcache/v1/kv_layer_groups.py:61-68]() that uniquely identifies a set of kernel-equivalent layers. This identity determines which layers can be grouped together for a single kernel launch based on `kv_size`, `num_heads`, `head_size`, `block_size`, `engine_group_idx`, `dtype`, `engine_kv_format`, and `block_stride_elems` [lmcache/v1/kv_layer_groups.py:61-68]().

### `EngineGroupInfo` Structure

The `EngineGroupInfo` class describes one LMCache KV group:
* `engine_group_id`: The ID of the engine group these layers belong to (dense integer starting from 0) [docs/design/integration/vllm/hybrid-kv-cache-groups.md:39-45]().
* `layer_indices`: A tuple of registered KV tensor indices assigned to this group [docs/design/integration/vllm/hybrid-kv-cache-groups.md:40-42]().
* `tokens_per_block`: Logical tokens covered by one paged chunk of this engine group [docs/design/integration/vllm/hybrid-kv-cache-groups.md:41-43]().
* `sw_size_tokens`: Sliding window size in tokens, or `-1` for non-sliding-window attention [docs/design/integration/vllm/hybrid-kv-cache-groups.md:52-54]().

Sources:
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-16]()
- [lmcache/v1/kv_layer_groups.py:61-68]()

## vLLM KV Cache Group Edits and Mamba Unified View Layouts

LMCache applies specialized edits to vLLM KV cache group specifications for Mamba-hybrid and sub-paged models via `lmcache/integration/vllm/kv_cache_group_edits.py` [lmcache/integration/vllm/kv_cache_group_edits.py:1-11](). These edits reinterpret registered tensors for correctness without memory copies.

### Applied Edits

1. **Mamba State Pages**: Mamba / linear-attention layers register state (e.g., convolution and SSM states) packed into a page [lmcache/integration/vllm/kv_cache_group_edits.py:64-68](). Depending on `mamba_cache_mode` (`"align"` or `"all"`), LMCache reinterprets the state as an opaque page or tensor view that aligns with block boundaries [tests/v1/test_vllm_mamba_unified_view_layouts.py:36-55]().
2. **Sub-paged Full Attention**: vLLM inflates logical block sizes across hybrid groups while hardware backends use smaller kernel block sizes. The edit re-views the tensor to match underlying geometry [docs/design/integration/vllm/hybrid-kv-cache-groups.md:49-108]().
3. **Sub-paged MLA**: Re-pages MLA-style caches matching `spec.num_states` while preserving declared slot compression [docs/design/integration/vllm/hybrid-kv-cache-groups.md:109-124]().

### Startup Validation

`validate_kv_cache_groups` rejects group specs that the transfer path cannot serve, such as `CrossAttentionSpec` and Mamba groups with `mamba_cache_mode` other than `"align"` or `"all"` [lmcache/integration/vllm/kv_cache_group_edits.py:133-170]().

Sources:
- [lmcache/integration/vllm/kv_cache_group_edits.py:1-170]()
- [tests/v1/test_vllm_mamba_unified_view_layouts.py:36-55]()
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md:1-136]()

## DCP Support and Group Views

Under Distributed Cache Partitioning (DCP) or tensor-parallel sharding strategies, attention blocks span `block_size * dcp_size` tokens according to vLLM's `resolve_kv_cache_block_sizes` rule [lmcache/integration/vllm/kv_cache_groups.py:92-108](). Conversely, recurrent states remain replicated rather than sharded, keeping their token span at `block_size` [lmcache/integration/vllm/kv_cache_groups.py:92-108](). 

The function `get_tokens_per_block` in `lmcache/integration/vllm/kv_cache_groups.py` computes these global token counts per block for each cache spec, factoring in DCP size and attention vs recurrent state kinds [lmcache/integration/vllm/kv_cache_groups.py:92-108]().

Sources:
- [lmcache/integration/vllm/kv_cache_groups.py:92-108]()

## Data Flow and Registration

### KV Cache Group Registration Data Flow

```mermaid
graph TD
    A[vLLMKVCacheConfig] --> B[create_engine_group_infos_from_vllm]
    B --> C[EngineGroupInfoList]
    C --> D[REGISTER_KV_CACHE_IPC_Payload]
    D --> E[ServerSideMsgspecDecode]
    E --> F[KVLayerGroupsManager]
    F --> G[KVLayerGroupInfoList]
    G --> H[TransferKernelsDispatcher]
```

Sources:
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md:55-63]()
- [lmcache/integration/vllm/kv_cache_groups.py:1-2]()
- [lmcache/v1/kv_layer_groups.py:160-169]()

## Store, Retrieve, and Slicing Operations

During store and retrieve operations, vLLM reports block IDs per engine group. The worker adapter re-indexes these block IDs to match the `EngineGroupInfo` order [docs/design/integration/vllm/hybrid-kv-cache-groups.md:92-98]().

### Scratch Specs and Token Slicing
Certain vLLM specs are marked non-cacheable (`prefix_cacheable = False`, e.g., `CircularBufferSpec` and `KpoolTailSpec`) [lmcache/integration/vllm/kv_cache_groups.py:42-64](). These are **scratch specs** that cover 0 tokens (`tokens_per_block = 0`) and are automatically skipped by LMCache during serialization and lookup [lmcache/integration/vllm/kv_cache_groups.py:92-108](). 

Block IDs are sliced per group according to `tokens_per_block`. Cross-layer KV sharing models leave shared layers unregistered, tagging them with `EXCLUDED_ENGINE_GROUP` [lmcache/v1/kv_layer_groups.py:134-135]() to prevent redundant storage.

Sources:
- [lmcache/integration/vllm/kv_cache_groups.py:42-108]()
- [lmcache/v1/kv_layer_groups.py:134-135]()
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md:92-98]()

## Natural Language Space to Code Entity Mappings

### Conceptual Architecture to Code Symbols

```mermaid
graph TD
    EngineGroup["EngineKVGroup"] --> KVCacheConfig["vllm.v1.kv_cache_interface.KVCacheConfig"]
    EngineGroupInfoObj["EngineGroupInfoRecord"] --> GroupViewStruct["lmcache.v1.multiprocess.group_view.EngineGroupInfo"]
    LayerIdentity["LayerGroupIdentity"] --> KernelGroupIdentityStruct["lmcache.v1.kv_layer_groups.KernelGroupIdentity"]
    TransferUnit["RuntimeTransferUnit"] --> KVLayerGroupsMgr["lmcache.v1.kv_layer_groups.KVLayerGroupsManager"]
```

Sources:
- [docs/design/integration/vllm/hybrid-kv-cache-groups.md:8-16]()
- [lmcache/v1/multiprocess/group_view.py:25]()
- [lmcache/v1/kv_layer_groups.py:61-68]()
- [lmcache/v1/kv_layer_groups.py:160-169]()

### Registration and Editing Pipeline to Code Functions

```mermaid
graph TD
    RawConfig["RawEngineKVCacheConfig"] --> ApplyEditsFunc["lmcache.integration.vllm.kv_cache_group_edits.apply_kv_cache_group_edits"]
    ApplyEditsFunc --> GroupInfoFunc["lmcache.integration.vllm.kv_cache_groups.create_engine_group_infos_from_vllm"]
    GroupInfoFunc --> PartitionFunc["lmcache.v1.kv_layer_groups.group_layers_by_identity"]
    PartitionFunc --> ExpandBlockIdsFunc["lmcache.v1.multiprocess.group_view.expand_engine_block_ids"]
```

Sources:
- [lmcache/integration/vllm/kv_cache_group_edits.py:7-9]()
- [lmcache/integration/vllm/kv_cache_groups.py:12-13]()
- [lmcache/v1/kv_layer_groups.py:75-80]()
- [lmcache/v1/multiprocess/group_view.py:25]()

---

