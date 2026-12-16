<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page Lookup, Metadata and Request Tracking · fetched 2026-11-19 -->

# Lookup, Metadata and Request Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/multimodal_cache_keying.md](docs/design/integration/vllm/multimodal_cache_keying.md)
- [lmcache/cli/commands/bench/server_bench/helpers.py](lmcache/cli/commands/bench/server_bench/helpers.py)
- [lmcache/integration/vllm/mp_lookup_state.py](lmcache/integration/vllm/mp_lookup_state.py)
- [lmcache/utils.py](lmcache/utils.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/__init__.py](lmcache/v1/distributed/l2_adapters/raw_block/__init__.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/core.py](lmcache/v1/distributed/l2_adapters/raw_block/core.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py](lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py)
- [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py](lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py)
- [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)
- [lmcache/v1/multiprocess/session.py](lmcache/v1/multiprocess/session.py)
- [tests/cli/commands/bench/test_server_bench_cases.py](tests/cli/commands/bench/test_server_bench_cases.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/v1/distributed/raw_block/test_core.py](tests/v1/distributed/raw_block/test_core.py)
- [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py](tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py)
- [tests/v1/multiprocess/test_lookup_outcome_attribution.py](tests/v1/multiprocess/test_lookup_outcome_attribution.py)

</details>



## Purpose and Scope

This page details the comprehensive mechanisms LMCache uses to track individual inference requests in integration with serving engines (specifically vLLM's scheduling and multiprocess pipelines). It covers core data structures capturing per-request state (`RequestTracker`, `LMCacheMPRequestTracker`, `LMCacheMPRequestState`), request metadata (`ReqMeta`), LoRA and multimodal cache keys (`LORA_TAG_KEY`, mm-hash token value overrides), multiprocess lookup state machines (`mp_lookup_state`), APC-covered prefix lookups, store-bound trackers, and non-blocking asynchronous lookups.

Sources: [docs/design/integration/vllm/multimodal_cache_keying.md:1-126](), [tests/v1/multiprocess/test_lookup_outcome_attribution.py:1-185]()

---

## Request Tracking Components and Metadata (`ReqMeta`)

LMCache tracks each request's state through dedicated tracker classes that maintain token sequences, block allocations, scheduling metadata, cache load/save permissions, and multimodal/LoRA features.

### LMCacheMPRequestTracker

The `LMCacheMPRequestTracker` class manages the state of an inference request across prompt prefill and streaming decode phases, reconciling vLLM's scheduling iterations with LMCache operations.

| Field | Type | Purpose |
|---|---|---|
| `request_id` | `str` | Unique request identifier inherited from the engine |
| `all_token_ids` | `ConstantList[int]` | Read-only sequence tracking prompt and decode tokens |
| `num_prompt_tokens` | `int` | Total prompt token count |
| `allocated_block_ids` | `dict[int, list[int]]` | vLLM KV block IDs keyed by engine group index |
| `num_scheduled_tokens` | `int` | Cumulative scheduled tokens to avoid saving uncomputed KV |
| `num_engine_computed_tokens` | `int` | vLLM's computed prefix tokens plus latest step tokens |
| `num_stored_tokens` | `int` | Number of tokens successfully persisted to LMCache |
| `num_lmcache_hit_tokens` | `int` | Number of tokens found in LMCache during lookup |
| `apc_covered_tokens` | `int` | Prefix tokens skipped because vLLM's APC covers them |
| `state` | `LMCacheMPRequestState` | Current lifecycle state of the request |

The state transitions of `LMCacheMPRequestState` are governed by allocation and loading phases:

```mermaid
graph TD
    PREFETCHING["LMCacheMPRequestState.PREFETCHING"] -->|"update_state_after_alloc"| WAITING["LMCacheMPRequestState.WAITING_FOR_LOAD"]
    WAITING -->|"process_loading_requests"| READY["LMCacheMPRequestState.READY"]
    READY -->|"failed async load"| BYPASS["LMCacheMPRequestState.BYPASS_LMCACHE"]
    BYPASS -->|"update_state_after_alloc"| READY
```
*Diagram 1: LMCacheMPRequestState State Machine across vLLM Scheduling Steps*

Sources: [tests/v1/multiprocess/test_lookup_outcome_attribution.py:33-121]()

---

## LoRA and Multimodal Cache Keys

To ensure cache isolation and correctness across different model adaptations and multimodal inputs, LMCache embeds adapter tags and multimodal hashing into the cache keys.

### LoRA Tag Integration

Requests running with LoRA adapters attach a `lmcache.tag.lora` request configuration. The tag is derived from the adapter name and path, ensuring that weight modifications or adapter swaps result in clean cache misses instead of stale KV reuse.

### Multimodal Token Overwriting

Because vLLM emits identical placeholder token IDs for every multimodal feature (such as images), `LMCacheMPRequestTracker` overwrites placeholder token spans with unique `mm_hash`-derived values via `mm_hash_to_token_values()` and `apply_mm_hashes_to_token_ids()` before token IDs are packed and used for key derivation (lookup, store, retrieve, lock release) [docs/design/integration/vllm/multimodal_cache_keying.md:20-47]().

```mermaid
graph TD
    REQ["Request(prompt_token_ids, mm_features)"] --> TRACKER["LMCacheMPRequestTracker.__init__"]
    TRACKER --> EXTRACT["mm_hash_to_token_values"]
    EXTRACT --> OVERWRITE["apply_mm_hashes_to_token_ids"]
    OVERWRITE --> PACK["pack_token_ids / IPCCacheServerKey"]
```
*Diagram 2: Code Entity Flow for Multimodal Cache Key Generation*

Sources: [docs/design/integration/vllm/multimodal_cache_keying.md:1-126](), [tests/v1/multiprocess/test_lookup_outcome_attribution.py:33-60]()

---

## APC-Covered Lookup & Store-Bound Trackers

When Automatic Prefix Caching (APC) is active in vLLM, portions of the prompt are already resident in the engine's local KV cache. LMCache coordinates with APC to avoid redundant remote lookups via APC-covered lookup logic [tests/v1/multiprocess/test_lookup_outcome_attribution.py:90-168]().

- `resolve_prefetched_obj_keys` calculates object keys only for token ranges not fully satisfied by the engine's local prefix cache [tests/v1/multiprocess/test_lookup_outcome_attribution.py:128-168]().
- `apc_covered_tokens` on `LMCacheMPRequestTracker` freezes the count of skipped prefix tokens at submission time.
- Store bounds follow vLLM's computed position rather than lookup-time hits, ensuring unaligned APC hits still correctly trigger storage of newly computed chunks.

Sources: [tests/v1/multiprocess/test_lookup_outcome_attribution.py:90-168]()

---

## Non-Blocking Lookup and State Management (`mp_lookup_state`, `MessagingFuture`)

In multiprocess (MP) deployments, LMCache decouples request lookup from the scheduler loop using non-blocking asynchronous primitives.

### LookupState (`mp_lookup_state`)

The `LookupState` module manages asynchronous lookup progression between worker adapters and the MP server, tracking whether a request is pending, completed, or bypassed.

### MessagingFuture and MessagingStream

Asynchronous RPCs and stream operations rely on `MessagingFuture` and `MessagingStream` [tests/cli/commands/bench/test_server_bench_cases.py:32-35]():
- `MessagingFuture`: Manages asynchronous task completion, timeouts (`LMCacheTimeoutError`), and callback execution [tests/cli/commands/bench/test_server_bench_cases.py:96]().
- `MessagingStream`: Implements a cancellable response iterator with transport-provided blocking reads and cancellation callbacks.

```mermaid
sequenceDiagram
    participant WA as LMCacheMPWorkerAdapter
    participant CC as RequestClient
    participant MF as MessagingFuture
    participant SV as MPCacheServer

    WA->>CC: "client.lookup(key)"
    CC->>SV: "RPC lookup request"
    SV-->>CC: "Return future / response"
    CC-->>WA: "Return MessagingFuture"
    Note over WA,MF: "Non-blocking query loop or callback execution"
    WA->>MF: "query() / result(timeout)"
    MF-->>WA: "Resolved cache hits / status"
```
*Diagram 3: Asynchronous Lookup Data Flow via MessagingFuture*

Sources: [tests/cli/commands/bench/test_server_bench_cases.py:32-96]()

---

