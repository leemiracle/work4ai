<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 5 Memory Management and KV Cache · fetched 2026-11-19 -->

# Memory Management and KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/mem_cache/base_prefix_cache.py](python/sglang/srt/mem_cache/base_prefix_cache.py)
- [python/sglang/srt/mem_cache/rust_tree_core/adapter.py](python/sglang/srt/mem_cache/rust_tree_core/adapter.py)
- [python/sglang/srt/mem_cache/unified_cache/components/base.py](python/sglang/srt/mem_cache/unified_cache/components/base.py)
- [python/sglang/srt/mem_cache/unified_cache/components/full.py](python/sglang/srt/mem_cache/unified_cache/components/full.py)
- [python/sglang/srt/mem_cache/unified_cache/components/mamba.py](python/sglang/srt/mem_cache/unified_cache/components/mamba.py)
- [python/sglang/srt/mem_cache/unified_cache/components/swa.py](python/sglang/srt/mem_cache/unified_cache/components/swa.py)
- [python/sglang/srt/mem_cache/unified_cache/unified_tree_core.py](python/sglang/srt/mem_cache/unified_cache/unified_tree_core.py)
- [python/sglang/srt/mem_cache/unified_cache/unified_tree_core_interface.py](python/sglang/srt/mem_cache/unified_cache/unified_tree_core_interface.py)
- [python/sglang/srt/mem_cache/unified_radix_cache.py](python/sglang/srt/mem_cache/unified_radix_cache.py)
- [rust/sglang-radix-tree/src/components/full.rs](rust/sglang-radix-tree/src/components/full.rs)
- [rust/sglang-radix-tree/src/components/mamba.rs](rust/sglang-radix-tree/src/components/mamba.rs)
- [rust/sglang-radix-tree/src/components/swa.rs](rust/sglang-radix-tree/src/components/swa.rs)
- [rust/sglang-radix-tree/src/node.rs](rust/sglang-radix-tree/src/node.rs)
- [rust/sglang-radix-tree/src/python_bindings.rs](rust/sglang-radix-tree/src/python_bindings.rs)
- [rust/sglang-radix-tree/src/tests/components/full.rs](rust/sglang-radix-tree/src/tests/components/full.rs)
- [rust/sglang-radix-tree/src/tests/components/mamba.rs](rust/sglang-radix-tree/src/tests/components/mamba.rs)
- [rust/sglang-radix-tree/src/tests/components/swa.rs](rust/sglang-radix-tree/src/tests/components/swa.rs)
- [rust/sglang-radix-tree/src/tests/unified_tree_core.rs](rust/sglang-radix-tree/src/tests/unified_tree_core.rs)
- [rust/sglang-radix-tree/src/unified_tree_core.rs](rust/sglang-radix-tree/src/unified_tree_core.rs)
- [test/registered/radix_cache/test_mamba_cache_kl.py](test/registered/radix_cache/test_mamba_cache_kl.py)
- [test/registered/unit/mem_cache/test_mamba_donated_alloc_ratio.py](test/registered/unit/mem_cache/test_mamba_donated_alloc_ratio.py)
- [test/registered/unit/mem_cache/test_rust_tree_core_integration.py](test/registered/unit/mem_cache/test_rust_tree_core_integration.py)

</details>



This page documents SGLang's memory management system and KV (Key-Value) cache architecture. It covers the hierarchical caching subsystem, memory pools, prefix sharing mechanisms, and their integration with the scheduler and model execution pipeline.

## 5.1. Memory Pools and Token-to-KV Mapping

SGLang separates the abstraction of requests and tokens from physical KV storage through a layered pool design, enhancing efficient memory management and reuse. `ReqToTokenPool` allocates tokens per request, mapping each request’s token ranges into a global token index space [python/sglang/srt/mem_cache/memory_pool.py:17-19](). Meanwhile, `TokenToKVPoolAllocator` variants (such as `PagedTokenToKVPoolAllocator` and `PageInterleavePoolAllocator`) allocate physical KV cache slots to tokens, coordinating indices with the physical KV cache memory [python/sglang/srt/mem_cache/kv_cache_configurator.py:52-61]().

Specialized allocators and memory pools support diverse model and attention architectures, including `MHATokenToKVPool`, `MLATokenToKVPool`, `DSATokenToKVPool`, and page-interleaved sharded pools [python/sglang/srt/mem_cache/kv_cache_configurator.py:73-88](). These ensure that token sequences and multi-tier layouts map correctly onto physical or host-backed buffers.

For details, see [Memory Pools and Token-to-KV Mapping](#5.1).

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL[""UserPromptInput""]
    end

    subgraph "Code Entity Space"
        TokenizerMgr[""TokenizerManager""]
        ReqPool[""ReqToTokenPool (python/sglang/srt/mem_cache/memory_pool.py)""]
        Allocator[""TokenToKVPoolAllocator (python/sglang/srt/mem_cache/kv_cache_configurator.py)""]
        Pools[""MHATokenToKVPool / MLATokenToKVPool (python/sglang/srt/mem_cache/memory_pool.py)""]
    end

    NL --> TokenizerMgr
    TokenizerMgr --> ReqPool
    ReqPool --> Allocator
    Allocator --> Pools
```
*Diagram: Bridging Natural Language Requests to Memory Pool Code Entities.*

**Sources:**
[python/sglang/srt/mem_cache/memory_pool.py:17-19](),
[python/sglang/srt/mem_cache/kv_cache_configurator.py:52-88]()

---

## 5.2. RadixCache and Prefix Sharing

SGLang leverages radix tree data structures (`UnifiedRadixCache`) to enable prefix sharing of KV cache between requests [python/sglang/srt/mem_cache/unified_cache/storage_attachment.py:41-45](). Nodes represent prefix substrings of tokens and hold references to VRAM or host KV cache segments. `UnifiedTreeCore` owns the tree structure and LRU eviction components [python/sglang/srt/mem_cache/unified_cache/unified_tree_core.py:1-12]().

Reference counting, locking, and unified LRU eviction policies ensure that cached nodes currently in use by active requests or execution phases cannot be prematurely evicted. SGLang also supports flexible radix tree tree-core backends and unified cache components for managing complex prompt prefix trees via `RustUnifiedTreeCore` bindings [rust/sglang-radix-tree/src/unified_tree_core.rs:1-8]().

For comprehensive data structures, runtime locking behaviors, eviction policies, and cross-language radix tree implementations, see [RadixCache and Prefix Sharing](#5.2).

```mermaid
graph TB
    subgraph "Query and Prompt Space"
        Prompt[""UserPromptMatch""]
    end

    subgraph "Code Entity Space"
        Cache[""UnifiedRadixCache (python/sglang/srt/mem_cache/unified_radix_cache.py)""]
        TreeCore[""UnifiedTreeCore (python/sglang/srt/mem_cache/unified_cache/unified_tree_core.py)""]
        RustCore[""RustUnifiedTreeCore (rust/sglang-radix-tree/src/unified_tree_core.rs)""]
    end

    Prompt --> Cache
    Cache --> TreeCore
    TreeCore --> RustCore
```
*Diagram: Bridging Prefix Matching Prompts to Radix Tree Code Entities.*

**Sources:**
[python/sglang/srt/mem_cache/unified_cache/storage_attachment.py:41-45](),
[python/sglang/srt/mem_cache/unified_cache/unified_tree_core.py:1-12](),
[rust/sglang-radix-tree/src/unified_tree_core.rs:1-8]()

---

## 5.3. HiCache Multi-Tier Storage

HiCache is SGLang's hierarchical multi-tier cache system spanning device, host, and storage tiers. The device tier manages active VRAM KV caches, while the host tier holds evicted or prefetched KV cache blocks in CPU RAM pools or sidecar buffers [python/sglang/srt/mem_cache/unified_cache/storage_attachment.py:1-10]().

The cache controller (`HybridCacheController`) coordinates runtime events, backend attachments/detachments via `StorageAttachment`, and asynchronous prefetch operations [python/sglang/srt/mem_cache/unified_cache/storage_attachment.py:41-56](). Specialized components and sparse memory pool allocators handle sparse attention and sidecar pool layouts without sacrificing cache consistency.

For a detailed breakdown of architecture, memory pools, events, and backend management, see [HiCache Multi-Tier Storage](#5.3).

**Sources:**
[python/sglang/srt/mem_cache/unified_cache/storage_attachment.py:1-56]()

---

## 5.4. Storage Backends and Transfer Optimization

SGLang supports various storage backends (Mooncake, HF3FS, LMCache, NIXL) for distributed, disaggregated, and heterogeneous caching needs [python/sglang/srt/arg_groups/kv_shard_hook.py:32-35](). These backends provide high-throughput synchronization between prefill and decode workers or persistent object storage loading.

Transfer queues and non-blocking asynchronous pipelines manage contiguous memory block transfers across tiers, minimizing stalls and VRAM contention during model execution.

See [Storage Backends and Transfer Optimization](#5.4) for the full design and backend descriptions.

**Sources:**
[python/sglang/srt/arg_groups/kv_shard_hook.py:32-35]()

---

For detailed technical information, data structures, and runtime behaviors, see the child pages:

- [Memory Pools and Token-to-KV Mapping](#5.1)
- [RadixCache and Prefix Sharing](#5.2)
- [HiCache Multi-Tier Storage](#5.3)
- [Storage Backends and Transfer Optimization](#5.4)

---

