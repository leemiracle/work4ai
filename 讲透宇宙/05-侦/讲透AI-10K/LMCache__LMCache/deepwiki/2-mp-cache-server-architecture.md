<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 2 MP Cache Server Architecture · fetched 2026-11-19 -->

# MP Cache Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [lmcache/integration/atom/multi_process_adapter.py](lmcache/integration/atom/multi_process_adapter.py)
- [lmcache/v1/client/worker_transfer.py](lmcache/v1/client/worker_transfer.py)
- [lmcache/v1/multiprocess/engine_context.py](lmcache/v1/multiprocess/engine_context.py)
- [lmcache/v1/multiprocess/modules/lookup.py](lmcache/v1/multiprocess/modules/lookup.py)
- [tests/v1/mp_coordinator/mp_server_harness.py](tests/v1/mp_coordinator/mp_server_harness.py)
- [tests/v1/multiprocess/test_engine_driven_multigroup.py](tests/v1/multiprocess/test_engine_driven_multigroup.py)
- [tests/v1/multiprocess/test_free_locks.py](tests/v1/multiprocess/test_free_locks.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/multiprocess/test_native_state_alias_gpu.py](tests/v1/multiprocess/test_native_state_alias_gpu.py)
- [tests/v1/multiprocess/test_unfull_chunk.py](tests/v1/multiprocess/test_unfull_chunk.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the multiprocess (MP) cache server implemented under `lmcache/v1/multiprocess` [lmcache/v1/multiprocess/server.py:2](). The MP cache server decouples KV cache management, multi-tier storage, and request transports from LLM inference engines (such as vLLM and SGLang) [docs/source/mp/index.rst:10-14](). At its core, the server uses the `MPCacheServer` compositor to assemble pluggable engine modules, manages concurrent sessions, parses unified configurations, and exposes both high-performance RPC message queues and FastAPI HTTP frontends [lmcache/v1/multiprocess/server.py:76-119](), [lmcache/v1/multiprocess/config.py:25-30](), [lmcache/v1/multiprocess/http_server.py:73-124]().

As a parent page, this document outlines the high-level composition and subsystem relationships. For detailed implementation mechanics, refer to the child pages:
- [Server Modules and Request Handlers](#2.1) — Engine module discovery, build order, core operational modules, request handlers, and worker liveness.
- [Configuration Reference](#2.2) — `MPServerConfig`, `CoordinatorConfig`, `HTTPFrontendConfig`, and CLI parsing rules.
- [Tokens, Chunking and Cache Identity](#2.3) — `TokenHasher`, chunk size negotiation, model revision tagging, and object key codecs.
- [MP HTTP API and Frontend Dashboard](#2.4) — FastAPI endpoints, `HTTPAPIRegistry`, authentication, and runtime plugins.

---

## Architecture Overview

The multi-process architecture is anchored by the `MPCacheServer` compositor in `lmcache/v1/multiprocess/server.py` [lmcache/v1/multiprocess/server.py:76-119](). It maintains a shared `MPCacheServerContext` that wraps the global `StorageManager`, session manager, and chunk size parameters [lmcache/v1/multiprocess/server.py:91-114](). Network requests arrive via ZeroMQ (ZMQ) or gRPC transports and are dispatched to registered `EngineModule` instances [lmcache/v1/multiprocess/config.py:29-30](), [lmcache/v1/multiprocess/server.py:117-119]().

Title: "MPCacheServer Component and Code Entity Mapping"
```mermaid
graph TD
    subgraph Transport_Layer ["Transport Layer Code Space"]
        MQS["MessageQueueServer / GrpcMultiprocessServer"]
    end

    subgraph Compositor_Layer ["Server Compositor Code Space"]
        MPS["MPCacheServer (server.py)"]
        CTX["MPCacheServerContext (engine_context.py)"]
        SM["StorageManager (storage_manager.py)"]
    end

    subgraph Module_Layer ["Engine Modules Code Space"]
        EM["EngineModule (engine_module.py)"]
        LTM["LMCacheDrivenTransferModule"]
        MM["ManagementModule"]
        BM["BlendModule"]
    end

    MQS -->|"Dispatches Requests"| MPS
    MPS -->|"Holds"| CTX
    MPS -->|"Composes"| EM
    MPS -->|"Manages Status"| SM
    CTX -->|"Wraps"| SM
    EM --> LTM
    EM --> MM
    EM --> BM
```
Sources: [lmcache/v1/multiprocess/server.py:76-125](), [lmcache/v1/multiprocess/config.py:25-36](), [lmcache/v1/multiprocess/http_server.py:73-124]()

---

## 2.1. Server Modules and Request Handlers

The cache server discovers and constructs engine modules dynamically using `discover_modules` and `order_modules` [lmcache/v1/multiprocess/server.py:53-59](). Modules such as `LMCacheDrivenTransferModule` and `ManagementModule` handle specific RPC operations, request types, and cache clearing routines [lmcache/v1/multiprocess/server.py:64-67](), [lmcache/v1/multiprocess/server.py:138-152](). Sessions track client state and lookup locks, while background monitoring handles worker liveness and reaping [lmcache/v1/multiprocess/config.py:134-144]().

For deep technical details on module build order, lookup/management/transfer/p2p modules, request handler types, sessions, and extension hooks, see [Server Modules and Request Handlers](#2.1).

Sources: [lmcache/v1/multiprocess/server.py:52-152](), [lmcache/v1/multiprocess/config.py:134-156]()

---

## 2.2. Configuration Reference

Server options are consolidated into strongly typed dataclasses defined in `lmcache/v1/multiprocess/config.py` [lmcache/v1/multiprocess/config.py:3](). The primary configuration class is `MPServerConfig`, which governs transport types (`zmq` or `grpc`), ports, thread pool limits (`max_gpu_workers`, `max_cpu_workers`), hash algorithms, and transfer modes [lmcache/v1/multiprocess/config.py:25-98](). Additional configuration classes manage coordinator integration via `CoordinatorConfig` and HTTP frontend bindings via `HTTPFrontendConfig` [lmcache/v1/multiprocess/http_server.py:35-47]().

For exhaustive parameter definitions, distributed L1/L2 storage settings, and command-line interface parsing rules, see [Configuration Reference](#2.2).

Sources: [lmcache/v1/multiprocess/config.py:25-162](), [lmcache/v1/multiprocess/http_server.py:35-47]()

---

## 2.3. Tokens, Chunking and Cache Identity

Cache operations rely on deterministic token processing and chunking to map token sequences to persistent object storage keys [lmcache/v1/multiprocess/config.py:38-41](). The server negotiates minimum chunk sizes with serving engine adapters and uses hashing strategies (such as `blake3` or `sha256_cbor`) to construct unique cache identities [lmcache/v1/multiprocess/server.py:112-113](), [lmcache/v1/multiprocess/config.py:65-66](). Model revision tagging and `cache_salt` isolation ensure strict separation between tenants and model variants.

For full specifications on `TokenHasher`, token codecs, chunk size negotiation, key codecs, and object keys, see [Tokens, Chunking and Cache Identity](#2.3).

Sources: [lmcache/v1/multiprocess/server.py:112-113](), [lmcache/v1/multiprocess/config.py:38-41](), [lmcache/v1/multiprocess/config.py:65-66]()

---

## 2.4. MP HTTP API and Frontend Dashboard

The `lmcache server` entry point combines the low-level RPC transport server with a FastAPI application managed in `lmcache/v1/multiprocess/http_server.py` [lmcache/v1/multiprocess/http_server.py:60-98](). The FastAPI app lifecycle initializes the `MPCacheServer`, registers error handlers, establishes coordinator keep-alive tasks, and mounts endpoints via `HTTPAPIRegistry` [lmcache/v1/multiprocess/http_server.py:73-169](). It also supports authentication middleware and dynamic runtime plugin launching via `MPRuntimePluginLauncher` [lmcache/v1/multiprocess/http_server.py:53-117]().

Title: "HTTP Server Lifecycle and API Registry Code Mapping"
```mermaid
graph TD
    subgraph CLI_Entry ["CLI / Entrypoint"]
        RUN["run_http_server (http_server.py)"]
    end

    subgraph FastAPI_Lifespan ["FastAPI Lifespan Context"]
        LS["lifespan(app)"]
        RCS["run_cache_server()"]
        ENG["MPCacheServer (server.py)"]
        PL["MPRuntimePluginLauncher"]
        REG["keep_registered() (coordinator)"]
    end

    subgraph API_Frontend ["HTTP Endpoints & Routing"]
        REGISTRY["HTTPAPIRegistry"]
        AUTH["HTTPAuthenticationMiddleware"]
        ENDPOINTS["Cache / Quota / Status / Config Endpoints"]
    end

    RUN -->|"Invokes"| LS
    LS -->|"Starts"| RCS
    RCS -->|"Returns"| ENG
    LS -->|"Builds Context & Launches"| PL
    LS -->|"Spawns Coordinator Task"| REG
    LS -->|"Mounts"| REGISTRY
    REGISTRY --> AUTH
    AUTH --> ENDPOINTS
```
Sources: [lmcache/v1/multiprocess/http_server.py:60-169](), [lmcache/v1/multiprocess/server.py:76-119]()

For comprehensive API endpoint schemas, authentication setups, and dashboard integration instructions, see [MP HTTP API and Frontend Dashboard](#2.4).

Sources: [lmcache/v1/multiprocess/http_server.py:53-170](), [docs/source/mp/index.rst:54-61]()

---

