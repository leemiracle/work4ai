<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/client/index.rst](docs/source/client/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to LMCache, explaining its role in the LLM inference stack, core architectural components, multiprocess (MP) server architecture, high-level data flow, and operational principles. It is intended to orient new users and developers to the system before diving into specific subsystems.

For detailed information on installation, quickstart examples, and basic configuration, see [Getting Started](#1.1). For documentation on the command-line interface, subcommands, and usage patterns, see [CLI Reference](#1.2). For deep dives into storage backends, integration with serving engines, and configuration, refer to the respective child pages.

Sources: [docs/source/index.rst:20-21](), [docs/source/getting_started/quickstart.rst:1-155](), [docs/source/mp/configuration.rst:1-1280]()

## What is LMCache?

LMCache is a **KV cache management layer** for LLM inference [docs/source/index.rst:36-36](). It transforms the transient key-value (KV) cache generated during LLM inference into reusable, persistent **AI-native knowledge** that can be stored, monitored, and shared across multiple serving engine instances [docs/source/index.rst:36-36](). 

LMCache decouples KV cache management from specific inference engines by operating either in-process or as an independent multiprocess daemon managed by `MPCacheServer` in `lmcache/v1/multiprocess/server.py`. This isolation eliminates fate-sharing—meaning cache survives engine crashes or restarts—and facilitates KV cache reuse across engine instances and requests with overlapping context [docs/source/index.rst:56-59]().

The primary benefits of LMCache include **reduced time-to-first-token (TTFT)** and **improved throughput** for workloads with long contexts, agentic multi-turn dialogue, or retrieval-augmented generation (RAG) patterns [docs/source/index.rst:36-36]().

### Deployment Modes: In-Process vs. Multiprocess (MP)

LMCache supports two primary deployment modes:
- **In-process mode**: LMCache runs directly inside the inference engine process. This is convenient for single-node experiments.
- **Multiprocess (MP) mode (Recommended)**: LMCache runs as a standalone daemon service managed by `MPCacheServer` (`lmcache/v1/multiprocess/server.py`), and serving engines attach via MP connectors such as `LMCacheMPConnector` (`lmcache/integration/vllm/lmcache_mp_connector.py`). This mode scales better, exposes rich management and observability endpoints via FastAPI (`lmcache/v1/multiprocess/http_api_registry.HTTPAPIRegistry`), and supports sharing a single cache across multiple engine instances [docs/source/index.rst:56-62]().

Sources: [docs/source/index.rst:36-62](), [docs/source/client/index.rst:42-47]()

### Key Features

- **Engine-independent deployment**: LMCache runs as a standalone daemon managed by `MPCacheServer` (`lmcache/v1/multiprocess/server.py`), managing KV caches without dependency on the inference engine process [docs/source/index.rst:56-57]().

- **Persistent, tiered KV cache storage**: Offloads KV caches from GPU memory to a multi-tier hierarchy spanning CPU RAM, local disk, and remote backends [docs/source/index.rst:58-59]().

- **Production-quality observability**: Implements a comprehensive observability stack with Kubernetes-compatible metrics, request and token-level cache hits, lifecycle tracking, and telemetry messages (`MPServerMessage` in `lmcache/usage_telemetry/messages.py`) [docs/source/index.rst:60-61]().

- **Flexible, pluggable backends**: Supports diverse storage backends such as CPU RAM, SSD local storage, Redis/Valkey, Mooncake, and S3-compatible storage through unified interfaces [docs/source/index.rst:62-63]().

- **Non-prefix KV reuse**: Goes beyond traditional prefix caching by reusing cached KV blocks at arbitrary prompt positions, using the CacheBlend mechanism to selectively recompute tokens for quality and correctness [docs/source/index.rst:64-65]().

Sources: [docs/source/index.rst:56-68]()

## System Architecture Overview

The system architecture of LMCache bridges high-level serving engines with low-level storage and GPU memory management through a multiprocess server compositor (`MPCacheServer`) and pluggable engine modules. The diagrams below map natural language concepts and system components to concrete code entities.

### Diagram: Component Architecture and Code Entities

```mermaid
graph TB
    subgraph ServingEngines ["Serving Engines"]
        VLLM["vLLM V1 Engine"] -->|KVConnectorBase_V1| Adapter["LMCacheConnectorV1Impl"]
        MPMode["vLLM MP Mode"] -->|kv_transfer_config| MPC["LMCacheMPConnector"]
        SGLang["SGLang Engine"] -->|--enable-lmcache| SGLI["SGLangIntegration"]
    end

    subgraph CoreEngineLayer ["Core Engine Layer"]
        Adapter -->|lmcache.v1.manager| Mgr["LMCacheManager"]
        MPC -->|ZMQ / IPC| MPCE["MPCacheServer<br/>(lmcache/v1/multiprocess/server.py)"]
        Mgr --> Engine["LMCacheEngine<br/>(lmcache/v1/cache_engine.py)"]
        Engine --> DB["ChunkedTokenDatabase<br/>(lmcache/v1/token_database.py)"]
        MPCE --> SM["StorageManager<br/>(lmcache/v1/distributed/storage_manager.py)"]
    end

    subgraph StorageBackends ["Storage Backends"]
        SM --> CPU["LocalCPUBackend<br/>(lmcache/v1/distributed/local_cpu.py)"]
        SM --> Disk["LocalDiskBackend<br/>(lmcache/v1/distributed/local_disk.py)"]
        SM --> Remote["RemoteBackend<br/>(lmcache/v1/distributed/remote_backend.py)"]
    end
```
Sources: [docs/source/index.rst:36-68](), [docs/source/client/index.rst:42-47]()

### Diagram: Serving Engine Request Lifecycle and Code Interaction

```mermaid
sequenceDiagram
    participant Engine as "vLLM / SGLang Engine"
    participant Adapter as "LMCacheMPConnector"
    participant Server as "MPCacheServer<br/>(lmcache/v1/multiprocess/server.py)"
    participant Storage as "StorageManager<br/>(lmcache/v1/distributed/storage_manager.py)"

    Note over Engine, Storage: "Request Initialization & Lookup"
    Engine->>Adapter: "New Request Tokens"
    Adapter->>Server: "lookup(token_ids)"
    Server-->>Adapter: "hit_tokens / CacheEngineKey"
    
    Note over Engine, Storage: "Cache Retrieval (TTFT Reduction)"
    Engine->>Adapter: "start_load_kv()"
    Adapter->>Server: "retrieve(token_ids)"
    Server->>Storage: "fetch(keys)"
    Storage-->>Server: "MemoryObj"
    Server-->>Adapter: "GPU Transfer via IPC/ZMQ"
    
    Note over Engine, Storage: "Cache Storage (Future Reuse)"
    Engine->>Adapter: "save_kv_layer()"
    Adapter->>Server: "store(token_ids, kv_tensors)"
    Server->>Storage: "put(MemoryObj)"
```
Sources: [docs/source/index.rst:36-68](), [docs/source/mp/configuration.rst:30-48]()

## Core Components

- **MPCacheServer**: Composed in `lmcache/v1/multiprocess/server.py` as the main server entry point, managing server context and engine modules.
- **Storage Manager**: Coordinated by `StorageManager` (`lmcache/v1/distributed/storage_manager.py`), spanning L1 memory tiers and L2 storage backends.
- **Token Database and Chunking**: Breaks token sequences into fixed-size chunks or handles specialized multi-token representations like multimodal key derivation.

Sources: [docs/source/index.rst:56-68](), [docs/source/client/index.rst:42-47]()

## Child Pages

For further details, explore the following child pages:
- [Getting Started](#1.1) — Installation (pip, source, Docker), quickstart with vLLM, ROCm/XPU/MUSA support, compatibility matrix and first cache-hit walkthrough.
- [CLI Reference](#1.2) — The lmcache command line: server, coordinator, bench, query, quota, describe, kvcache, trace, tool subcommands, and shared HTTP helpers.

Sources: [docs/source/index.rst:1-97](), [docs/source/client/index.rst:1-186]()

---

