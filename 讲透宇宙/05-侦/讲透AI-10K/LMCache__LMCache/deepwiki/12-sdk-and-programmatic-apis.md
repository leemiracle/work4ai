<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 12 SDK and Programmatic APIs · fetched 2026-11-19 -->

# SDK and Programmatic APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/sdk/context.md](docs/design/sdk/context.md)
- [examples/token_dropping/snapkv_token_dropping.ipynb](examples/token_dropping/snapkv_token_dropping.ipynb)
- [lmcache/sdk/cache_kind.py](lmcache/sdk/cache_kind.py)
- [lmcache/sdk/context.py](lmcache/sdk/context.py)
- [lmcache/sdk/wrapper/__init__.py](lmcache/sdk/wrapper/__init__.py)
- [lmcache/sdk/wrapper/ring_mapping.py](lmcache/sdk/wrapper/ring_mapping.py)
- [lmcache/sdk/wrapper/ring_transfer.py](lmcache/sdk/wrapper/ring_transfer.py)
- [tests/sdk/test_qring_for_qkv.py](tests/sdk/test_qring_for_qkv.py)

</details>



## Purpose and Scope

The LMCache Python SDK provides programmatic APIs for direct KV and object cache interactions outside of a full serving engine integration (such as vLLM or SGLang) [docs/design/sdk/context.md:1-10](). This enables custom clients, offline pipelines, and direct cache storage or retrieval workflows using token-addressed mechanisms [docs/design/sdk/context.md:7-11](). 

This page serves as a high-level overview of the SDK and its components. For detailed documentation, please refer to the child pages:
- [KV Cache SDK](#12.1) — covers `lmcache/sdk` modules including `kvcache`, `qcache`, `qringbuffer`, `batch`, `context` (`lmcache/sdk/context.py:45-143`), and `cache_kind` APIs (`lmcache/sdk/cache_kind.py:13-72`).
- [Request Model and Telemetry](#12.2) — covers request lifecycle objects in `sdk/request.py` and instrumentation under `lmcache/integration/request_telemetry`.

---

## SDK Component Architecture

The SDK acts as an out-of-process, CPU-only client interacting with the LMCache multiprocess (MP) server via ZMQ or gRPC transports and device IPC ring buffers [docs/design/sdk/context.md:3-50](). 

The following diagram bridges the high-level SDK concepts to their concrete Python code entities and file locations within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RequestOrchestration"]
        B["StatelessContext"]
        C["BatchExecution"]
    end

    subgraph "CodeEntitySpace"
        D["lmcache/sdk/request.py:LMCacheRequestStream"]
        E["lmcache/sdk/context.py:LMCacheSDKContext"]
        F["lmcache/sdk/batch.py:LMCacheBatchedStream"]
        G["lmcache/sdk/cache_kind.py:LMCacheSDKCacheKind"]
    end

    A --> D
    B --> E
    B --> G
    C --> F
    D --> E
```
**Sources:** `docs/design/sdk/context.md:1-50`, `lmcache/sdk/context.py:45-143`, `lmcache/sdk/cache_kind.py:13-72`

---

## Request Lifecycle and State Model

Stateful single-request orchestration is handled via `LMCacheRequestStream`, which manages multi-pass interactions such as prefill, KV modification (e.g., token dropping), and decode passes [docs/design/sdk/context.md:7-12](). 

The following diagram maps the logical request states to the methods defined in `lmcache/sdk/request.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["CreateNewRequest"]
        I["RunPrefillPass"]
        J["ModifyOrDropKV"]
        K["RunDecodePass"]
    end

    subgraph "CodeEntitySpace"
        L["lmcache/sdk/request.py:create_request"]
        M["lmcache/sdk/request.py:LMCacheRequestStream.generate"]
        N["lmcache/sdk/request.py:LMCacheRequestStream.modify_kv"]
        O["lmcache/sdk/request.py:LMCacheRequestStream.update"]
    end

    H --> L
    I --> M
    J --> N
    J --> O
    K --> M
```
**Sources:** `lmcache/sdk/context.py:45-143`, `docs/design/sdk/context.md:72-90`

---

## Summary of Child Pages

### 12.1 KV Cache SDK
For deep technical details on core context management and primitive abstractions, see the KV Cache SDK child page. It documents:
- `LMCacheSDKContext` (`lmcache/sdk/context.py:45-143`) and `LMCacheSDKCacheKind` (`lmcache/sdk/cache_kind.py:13-72`) definitions.
- Specialized cache structures including `qcache`, `qringbuffer`, and `kvcache`.
- Batching utilities (`LMCacheBatchedStream`) and wrapper helpers (`RingMapping` in `lmcache/sdk/wrapper/ring_mapping.py:103-155` and `RingSDKTransferWrapper` in `lmcache/sdk/wrapper/ring_transfer.py:68-100`).

**Sources:** `lmcache/sdk/context.py:45-143`, `lmcache/sdk/cache_kind.py:13-72`, `docs/design/sdk/context.md:97-130`

### 12.2 Request Model and Telemetry
For deep technical details on request lifecycle objects, metrics, and telemetry instrumentation, see the Request Model and Telemetry child page. It covers:
- `LMCacheRequestStream`, `StreamPerfMetrics`, `TokenEvent`, and `PostCompletion` protocol implementations in `lmcache/sdk/request.py`.
- Unit tests and request history contracts as verified in `tests/sdk/test_qring_for_qkv.py:1-191`.
- Request telemetry integration modules under `lmcache/integration/request_telemetry`.

**Sources:** `tests/sdk/test_qring_for_qkv.py:1-191`, `docs/design/sdk/context.md:1-50`

---

