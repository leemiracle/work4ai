<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 3 Integration with Serving Engines · fetched 2026-11-19 -->

# Integration with Serving Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/sglang/lmcache-unified-radix-cache.md](docs/design/integration/sglang/lmcache-unified-radix-cache.md)
- [docs/design/v1/multiprocess/kv_event_subscriber.md](docs/design/v1/multiprocess/kv_event_subscriber.md)
- [docs/design/v1/multiprocess/worker_liveness.md](docs/design/v1/multiprocess/worker_liveness.md)
- [lmcache/cli/commands/bench/server_bench/client.py](lmcache/cli/commands/bench/server_bench/client.py)
- [lmcache/integration/sglang/unified_lmcache_mp_connector.py](lmcache/integration/sglang/unified_lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/heartbeat.py](lmcache/v1/client/heartbeat.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_unified_sglang_mp_connector.py](tests/v1/test_unified_sglang_mp_connector.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how LLM serving engines (vLLM, SGLang, TensorRT-LLM, and Atom) plug into LMCache through multi-process (MP) connectors, scheduler adapters, and worker adapters [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:27-28](). LMCache acts as an external or multiprocess cache management layer that intercepts KV cache lookups, stores, and tensor transfers to reduce Time-To-First-Token (TTFT) and maximize KV cache reuse across distributed instances [docs/source/mp/configuration.rst:14-39]().

As a PARENT page, this document outlines the high-level architecture and relationships between serving engines and LMCache. For deep technical implementation details, see the child pages:
- [vLLM Integration](#3.1) — Overview of vLLM V1 integration: `KVConnectorBase_V1` interface, `LMCacheMPConnector`, scheduler/worker adapters, request lifecycle.
- [SGLang Integration](#3.2) — SGLang unified LMCache MP connector and KV adapter, unified radix cache design, `--enable-lmcache` flow.
- [TensorRT-LLM and Atom Integration](#3.3) — `LMCacheKvConnectorScheduler/Worker` for TensorRT-LLM and the Atom multi-process adapter, plus client heartbeat wiring.
- [Multimodal, Token Dropping and Experimental Features](#3.4) — Multimodal cache keying, encoder cache, token drop adapter/scheduler, experimental dispatcher and examples.

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:27-28](), [docs/source/mp/configuration.rst:14-39]()

---

## Architectural Overview

LMCache integrates with serving engines using a standardized **Connector and Adapter Pattern**. Each serving engine implements its native KV cache transfer interface (such as vLLM's `KVConnectorBase_V1`), which delegates control to LMCache's multiprocess connector classes [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](). 

The architecture bridges the serving engine's scheduling loop with LMCache's multiprocess server via `LMCacheMPSchedulerAdapter` (handling metadata, request routing, and lookups) and `LMCacheMPWorkerAdapter` (managing device memory, IPC handles, and KV transfer contexts) [lmcache/integration/vllm/vllm_multi_process_adapter.py:27-28]().

Title: "Serving Engine to LMCache Integration Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EngineScheduler["ServingEngineScheduler"]
        EngineWorker["ServingEngineWorker"]
    end

    subgraph "CodeEntitySpace"
        Connector["KVConnectorBase_V1<br/>(lmcache.integration.vllm.lmcache_mp_connector.LMCacheMPConnector)"]
        SchedAdapter["LMCacheMPSchedulerAdapter<br/>(lmcache.integration.vllm.vllm_multi_process_adapter.LMCacheMPSchedulerAdapter)"]
        WorkerAdapter["LMCacheMPWorkerAdapter<br/>(lmcache.integration.vllm.vllm_multi_process_adapter.LMCacheMPWorkerAdapter)"]
        TransferCtx["TransferContext<br/>(lmcache.v1.client.worker_transfer.TransferContext)"]
    end

    EngineScheduler --> Connector
    Connector --> SchedAdapter
    EngineWorker --> WorkerAdapter
    WorkerAdapter --> TransferCtx
```
Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:27-28](), [lmcache/v1/client/worker_transfer.py:41]()

---

## Engine Adapter and Protocol Mapping

Different serving engines hook into the LMCache multiprocess architecture using engine-specific adapters that normalize KV cache block representations, token codecs, and tensor layouts into standard LMCache IPC and transport payloads.

Title: "Engine Adapter to MP Protocol Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VLLMEngine["vLLMv1Engine"]
        SGLangEngine["SGLangUnifiedEngine"]
        TRTEngine["TensorRTLLMEngine"]
    end

    subgraph "CodeEntitySpace"
        VLLMConn["LMCacheMPConnector<br/>(lmcache.integration.vllm.lmcache_mp_connector.LMCacheMPConnector)"]
        SGLangConn["UnifiedLMCacheMPConnector<br/>(lmcache.integration.sglang.unified_lmcache_mp_connector.UnifiedLMCacheMPConnector)"]
        TRTConn["LMCacheKvConnectorWorker<br/>(lmcache.integration.trt.connector)"]
        ClientCore["RequestClient<br/>(lmcache.v1.multiprocess.transport.base.RequestClient)"]
        MPServer["MPCacheServer<br/>(lmcache.v1.multiprocess.server.MPCacheServer)"]
    end

    VLLMEngine --> VLLMConn
    SGLangEngine --> SGLangConn
    TRTEngine --> TRTConn
    VLLMConn --> ClientCore
    SGLangConn --> ClientCore
    TRTConn --> ClientCore
    ClientCore --> MPServer
```
Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](), [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-84](), [lmcache/v1/multiprocess/transport/base.RequestClient]()

---

## vLLM Integration

LMCache provides robust support for vLLM V1 through `LMCacheMPConnector`, coordinating directly with vLLM's scheduler outputs and block allocation pools [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](). The integration handles request lifecycles, chunk-size negotiation, LoRA and revision tags, and asynchronous lazy offloading [docs/source/mp/configuration.rst:14-56](), [docs/design/integration/vllm/mp_sleep_mode.md:1-11]().

Features supported include hybrid KV cache groups, layer groups, and sleep-mode cache release/restore hooks (`unregister_kv_caches` and `restore_kv_caches`) to return memory to the GPU device without restarting the service [docs/design/integration/vllm/mp_sleep_mode.md:1-11]().

For detailed information, see [vLLM Integration](#3.1).

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:19-23](), [docs/source/mp/configuration.rst:14-56](), [docs/design/integration/vllm/mp_sleep_mode.md:1-11]()

---

## SGLang Integration

SGLang integrates with LMCache via a unified LMCache MP connector and KV adapter (`UnifiedLMCacheMPConnector`), bridging SGLang's radix cache structure with LMCache's chunk-based hashing and distributed storage backend [tests/v1/test_unified_sglang_mp_connector.py:19-21](), [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-84](). Enabling `--enable-lmcache` in SGLang routes token prefix cache states through LMCache's client transport and multiprocess server.

For detailed information, see [SGLang Integration](#3.2).

Sources: [tests/v1/test_unified_sglang_mp_connector.py:19-21](), [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-84]()

---

## TensorRT-LLM and Atom Integration

TensorRT-LLM and Atom serving engines integrate with LMCache using dedicated connector classes (`LMCacheKvConnectorScheduler` and `LMCacheKvConnectorWorker`) along with multi-process adapters. These adapters manage process-to-process communication, client heartbeat wiring, and tensor layout translations required by TensorRT-LLM execution engines and Atom multi-process runtimes [docs/source/mp/configuration.rst:53-57]().

For detailed information, see [TensorRT-LLM and Atom Integration](#3.3).

Sources: [docs/source/mp/configuration.rst:53-57]()

---

## Multimodal, Token Dropping and Experimental Features

LMCache supports advanced and experimental integration features across serving engines, including multimodal cache keying, encoder cache for non-KV data, token drop adapter/schedulers, and experimental dispatcher workflows [lmcache/integration/vllm/vllm_multi_process_adapter.py:21-22](). These components allow engines to selectively drop tokens or cache vision/audio encoder states alongside text KV caches.

For detailed information, see [Multimodal, Token Dropping and Experimental Features](#3.4).

Sources: [lmcache/integration/vllm/vllm_multi_process_adapter.py:21-22]()

---

