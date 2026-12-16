<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 5 KV Transfer Paths · fetched 2026-11-19 -->

# KV Transfer Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/bench-quality/SKILL.md](.claude/skills/bench-quality/SKILL.md)
- [docs/design/cli/commands/bench/quality_bench/bench-quality.md](docs/design/cli/commands/bench/quality_bench/bench-quality.md)
- [lmcache/usage_telemetry/messages.py](lmcache/usage_telemetry/messages.py)
- [lmcache/v1/multiprocess/config.py](lmcache/v1/multiprocess/config.py)
- [lmcache/v1/multiprocess/modules/blend/matcher.py](lmcache/v1/multiprocess/modules/blend/matcher.py)
- [lmcache/v1/multiprocess/modules/blend/module.py](lmcache/v1/multiprocess/modules/blend/module.py)
- [lmcache/v1/multiprocess/modules/blend/store.py](lmcache/v1/multiprocess/modules/blend/store.py)
- [lmcache/v1/multiprocess/modules/engine_driven_transfer.py](lmcache/v1/multiprocess/modules/engine_driven_transfer.py)
- [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py](lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py)
- [tests/v1/multiprocess/test_blend_matcher.py](tests/v1/multiprocess/test_blend_matcher.py)
- [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py](tests/v1/multiprocess/test_engine_driven_mixed_geometry.py)

</details>



This page provides a high-level overview of how KV data physically moves between serving engine worker processes and the LMCache multiprocess cache server. LMCache supports multiple transfer paths depending on hardware capabilities, performance requirements, and configuration modes: LMCache-driven zero-copy IPC, engine-driven explicit copies, shared memory (SHM), and inline modes. 

For deep technical details, implementation specifics, and class structures, please refer to the child pages:
- [LMCache-Driven Transfer](#5.1)
- [Engine-Driven Transfer and Transfer Contexts](#5.2)
- [IPC Wrappers and Event IPC](#5.3)
- [Client Library and Worker Transfer](#5.4)

Sources:
[lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-46]()

---

## Overview of Transfer Modes and Architecture

The transfer subsystem abstracts physical tensor movement across process boundaries using configurable transfer modes (`MPTransferMode`). These modes determine whether zero-copy GPU memory sharing via IPC handles or explicit CPU/host staging buffers are utilized.

### Diagram: Natural Language Space to Code Entity Space (Transfer Modes)

```mermaid
graph TB
    subgraph "EngineWorker"
        TC["LMCacheDrivenTransferContext"]
        WC["AsyncEngineDrivenTransferContext"]
    end

    subgraph "TransferRouter"
        Mode["MPTransferMode"]
    end

    subgraph "ServerModules"
        LMCacheMod["LMCacheDrivenTransferModule"]
        EngineMod["EngineDrivenTransferModule"]
    end

    TC -->|"IPC handles & events"| Mode
    WC -->|"CPU/SHM buffers"| Mode
    Mode -->|"zero-copy path"| LMCacheMod
    Mode -->|"explicit copy path"| EngineMod
```

Sources:
[lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:27-58](),
[lmcache/v1/multiprocess/modules/engine_driven_transfer.py:74-88]()

---

## 5.1. LMCache-Driven Transfer

The LMCache-driven transfer path enables zero-copy tensor sharing between engine workers and the cache server using hardware-specific inter-process communication (IPC) handles. 

Managed by `LMCacheDrivenTransferModule`, the server coordinates KV cache registration, unregistration, and asynchronous `store` or `retrieve` operations [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-46](). It dynamically resolves memory layout descriptions (`MemoryLayoutDesc`) per object group and filters out invalid chunks (such as align-mode Mamba/linear states where only the final block carries valid recurrent state) using `all_null_chunk_masks` [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:62-136](). Synchronization across processes relies on device host-function dispatchers (`DeviceHostFuncDispatcher`) and completion hooks.

For details, see [LMCache-Driven Transfer](#5.1).

Sources:
[lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-136]()

---

## 5.2. Engine-Driven Transfer and Transfer Contexts

When zero-copy IPC is unavailable or disabled, LMCache falls back to engine-driven transfer paths. The `EngineDrivenTransferModule` handles CPU-serialized KV caches and tracks registered non-GPU contexts via `EngineDrivenContextEntry` [lmcache/v1/multiprocess/modules/engine_driven_transfer.py:54-88]().

Transfer contexts manage the lifecycle of asynchronous copies, transfer guards, and mixed geometry or multigroup tensor layouts [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py:20-52](). They coordinate multi-layer KV layouts and ensure correct synchronization between engine execution streams and cache operations.

For details, see [Engine-Driven Transfer and Transfer Contexts](#5.2).

Sources:
[lmcache/v1/multiprocess/modules/engine_driven_transfer.py:1-88](),
[tests/v1/multiprocess/test_engine_driven_mixed_geometry.py:20-52]()

---

## 5.3. IPC Wrappers and Event IPC

To support secure and robust cross-process memory mapping, LMCache implements a hardware-agnostic IPC abstraction layer. 

This includes CUDA/VMM IPC wrappers, MUSA IPC handles, file descriptor channels (`FdChannelServer`, `fd_channel_path`), and KV wrappers (`kv_wrap`) [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:54-65](). Furthermore, cross-process timeline semaphore event IPC backends (`EventIPCBackend`) synchronize asynchronous GPU operations across process boundaries without blocking host threads.

For details, see [IPC Wrappers and Event IPC](#5.3).

### Diagram: Natural Language Space to Code Entity Space (IPC and Event Wrappers)

```mermaid
graph TB
    subgraph "PlatformAbstractions"
        IPC["DeviceIPCWrapper"]
        Event["EventIPCBackend"]
        Channel["FdChannelServer"]
    end

    subgraph "ConcreteImplementations"
        CudaWrap["CudaIPCWrapper / VmmCudaIPCWrapper"]
        Timeline["TimelineSemaphoreEventIPC"]
        SocketChannel["fd_channel_path"]
    end

    IPC --> CudaWrap
    Event --> Timeline
    Channel --> SocketChannel
```

Sources:
[lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:54-65]()

---

## 5.4. Client Library and Worker Transfer

The client package (`lmcache/v1/client`) provides the programmatic interface utilized by serving engine workers to communicate with the multiprocess cache server. 

It implements client configuration routines, worker transfer managers (`worker_transfer`), asynchronous engine-driven transfer contexts, background heartbeats, and KV event subscribers. These components package local KV cache references into serializable requests and handle responses from the server.

For details, see [Client Library and Worker Transfer](#5.4).

Sources:
[lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:25-46]()

---

