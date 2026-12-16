# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_rocm_wheel.sh](.github/scripts/build_rocm_wheel.sh)
- [.github/workflows/build_rocm_artifacts.yml](.github/workflows/build_rocm_artifacts.yml)
- [.github/workflows/nightly_build.yml](.github/workflows/nightly_build.yml)
- [.github/workflows/pr_full_build.yml](.github/workflows/pr_full_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.standalone](docker/Dockerfile.standalone)
- [docker/README.md](docker/README.md)
- [docs/source/client/index.rst](docs/source/client/index.rst)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)

</details>



## Purpose and Scope

This page provides a comprehensive guide for installing, configuring, and running LMCache. It covers installation paths including PyPI, `uv`, GitHub releases, source builds, and Docker images (`docker/Dockerfile`, `docker/Dockerfile.standalone`, `docker/Dockerfile.lightweight`) [docker/Dockerfile:1-127](), [docker/Dockerfile.standalone:1-165](), [docker/README.md:1-190](). It details hardware-specific runtimes such as AMD ROCm, Intel XPU, and Moore Threads MUSA [docs/source/getting_started/installation.rst:46-143](), outlines quickstart execution models with serving engines like vLLM, presents the compatibility matrix, and walks through a first cache-hit data flow.

Sources: [docker/Dockerfile:1-127](), [docker/Dockerfile.standalone:1-165](), [docker/README.md:1-190](), [docs/source/getting_started/installation.rst:46-143]()

---

## Installation Guide

LMCache supports Linux environments with Python 3.10–3.14 and various hardware accelerators including NVIDIA GPUs (Compute 7.0+), AMD Instinct GPUs, Intel XPU, and Moore Threads MUSA [docs/source/getting_started/installation.rst:6-143]().

### Prerequisites

- **Operating System:** Linux for GPU/accelerator deployments [docs/source/getting_started/installation.rst:98-99]().
- **Python:** Python 3.10 to 3.14 (Python 3.12 recommended for clean dependency resolution) [docs/source/getting_started/installation.rst:100-105]().
- **Package Manager:** `uv` is recommended for dependency management inside virtual environments [docs/source/client/index.rst:116-123]().

### 1. Python (`pip` / `uv`) Installation

For stable releases using `uv`:

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install lmcache
```

To enable optional transport extras such as NIXL (for disaggregated prefill and P2P sharing):

```bash
uv pip install lmcache[nixl]
```

Sources: [docs/source/client/index.rst:116-139](), [docs/source/getting_started/installation.rst:14-45]()

### 2. Docker Image Deployment

LMCache provides multiple Dockerfiles tailored for integration with vLLM, standalone daemon execution, and lightweight setups [docker/README.md:1-136]():

- **`docker/Dockerfile`**: Full integration with vLLM and NIXL support (`lmcache/vllm-openai:latest`) [docker/README.md:7-23]().
- **`docker/Dockerfile.standalone`**: Standalone LMCache daemon without vLLM (`lmcache/standalone:latest`) [docker/README.md:67-79]().
- **`docker/Dockerfile.lightweight`**: Quick setup extending the official vllm image with PyPI installations [docker/README.md:108-120]().

Sources: [docker/Dockerfile:1-127](), [docker/Dockerfile.standalone:1-165](), [docker/README.md:1-136]()

---

## Hardware-Specific Accelerators

### AMD ROCm Support
The ROCm wheel targets AMD Instinct `gfx942` (MI300X/MI325X) and `gfx950` (MI350X/MI355X) in a single binary, ABI-matched to the upstream `vllm/vllm-openai-rocm` image (torch 2.13, Python 3.12) [docs/source/getting_started/installation.rst:46-51](). It is published to GitHub Releases [docs/source/getting_started/installation.rst:51-53]():

```bash
VERSION=0.5.3
pip install lmcache==${VERSION}+rocm7.2 --no-deps \
    --find-links https://github.com/LMCache/LMCache/releases/expanded_assets/v${VERSION}-rocm
```

### Intel XPU Support
The Intel XPU wheel is ABI-matched to `vllm/vllm-openai-xpu:latest` and integrates via SYCL/oneAPI [docs/source/getting_started/installation.rst:80-88]():

```bash
VERSION=0.5.7
pip install lmcache==${VERSION}+xpu --no-deps --no-index \
    --find-links https://github.com/LMCache/LMCache/releases/expanded_assets/v${VERSION}-xpu
```

### Moore Threads MUSA Support
The MUSA wheel is built for TorchMUSA/MUSA SDK runtimes and installed via vendor releases [docs/source/getting_started/installation.rst:116-123]():

```bash
VERSION=0.5.5
pip install lmcache==${VERSION}+musa --no-deps --no-index \
    --find-links https://github.com/LMCache/LMCache/releases/expanded_assets/v${VERSION}-musa
```

Sources: [docs/source/getting_started/installation.rst:46-143](), [.github/workflows/publish.yml:109-154]()

---

## Quickstart with vLLM

### 1. Multiprocess (MP) Mode (Recommended)
In MP mode, `lmcache server` runs as a standalone daemon process managing storage tiers and cache keys, while the vLLM engine communicates via `LMCacheMPConnector`.

**Start the LMCache Server:**
```bash
lmcache server --host 127.0.0.1 --port 5555 --l1-size-gb 20 --eviction-policy LRU --chunk-size 16
```

**Start vLLM with the MP Connector:**
```bash
vllm serve Qwen/Qwen3-8B \
    --port 8000 \
    --kv-transfer-config '{"kv_connector":"LMCacheMPConnector", "kv_connector_module_path":"lmcache.integration.vllm.lmcache_mp_connector", "kv_role":"kv_both", "kv_connector_extra_config": {"lmcache.mp.host": "127.0.0.1", "lmcache.mp.port": 5555}}'
```

### 2. In-Process Mode
LMCache embeds directly into the serving engine address space using `LMCacheConnectorV1` [docker/Dockerfile:1-127]():

```bash
vllm serve Qwen/Qwen3-8B \
    --kv-transfer-config '{"kv_connector":"LMCacheConnectorV1","kv_role":"kv_both"}'
```

Sources: [docker/Dockerfile:1-127](), [docker/README.md:164-183]()

---

## First Cache-Hit Walkthrough & Data Flow

When an incoming prompt is processed by vLLM, the transfer connector queries LMCache to check for existing key-value (KV) cache entries across tiered storage (L1 DRAM, local SSD, remote backends).

### System Component Code Mapping
The following diagram bridges natural language components to concrete codebase symbols and modules during a cache lookup and store lifecycle:

```mermaid
graph TD
    subgraph "Engine Space"
        vllmServer["vllm.entrypoints.openai.api_server"]
        mpConnector["lmcache.integration.vllm.lmcache_mp_connector.LMCacheMPConnector"]
        inprocAdapter["lmcache.integration.vllm.vllm_v1_adapter.LMCacheConnectorV1"]
    end

    subgraph "Server & Orchestrator Space"
        mpServer["lmcache.v1.multiprocess.server.MPCacheEngine"]
        cacheEngine["lmcache.v1.cache_engine.LMCacheEngine"]
        storageMgr["lmcache.v1.storage_backend.storage_manager.StorageManager"]
    end

    subgraph "Storage Backends"
        cpuBackend["lmcache.v1.storage_backend.local_cpu_backend.LocalCPUBackend"]
        remoteBackend["lmcache.v1.storage_backend.remote_backend.RemoteBackend"]
    end

    vllmServer -->|KVTransferConfig| mpConnector
    vllmServer -->|In-Process| inprocAdapter
    mpConnector -->|ZMQ/gRPC| mpServer
    inprocAdapter --> cacheEngine
    mpServer --> storageMgr
    cacheEngine --> storageMgr
    storageMgr --> cpuBackend
    storageMgr --> remoteBackend
```
Sources: [docker/Dockerfile:1-127]()

### Execution Data Flow
```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["ClientRequest"] --> B["vllm.worker.worker.Worker"]
        B --> C["LMCacheMPConnector.lookup"]
        C -->|Cache Miss| D["Compute Prefill & Execute"]
        C -->|Cache Hit| E["Retrieve KV Blocks from L1/L2"]
        D --> F["LMCacheMPConnector.save"]
        F --> G["StorageManager.store"]
    end
```
Sources: [docker/Dockerfile:1-127]()

---

## Compatibility Matrix

| Serving Engine & Hardware | Integration Class / Mode | Status | Notes |
|---------------------------|--------------------------|--------|-------|
| **vLLM v1 (NVIDIA CUDA)** | `LMCacheConnectorV1` / `LMCacheMPConnector` | ✅ Production | Primary supported integration with full GPU Direct Storage (GDS) and NIXL transport |
| **vLLM ROCm** | `LMCacheMPConnector` | ✅ Validated | Supported on AMD Instinct `gfx942` and `gfx950` via dedicated release wheels |
| **vLLM Intel XPU** | `LMCacheMPConnector` | ✅ Validated | Supported via oneAPI / SYCL native extension profiles |
| **vLLM Moore Threads MUSA** | `LMCacheMPConnector` | ✅ Validated | Supported via TorchMUSA integration |
| **SGLang** | `--enable-lmcache` MP Mode | ✅ Validated | Standalone MP server connection via shared IPC and ZMQ transport |

Sources: [docker/Dockerfile:1-127](), [docker/README.md:1-190](), [docs/source/getting_started/installation.rst:1-143]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/cli/framework-and-metrics.md](docs/design/cli/framework-and-metrics.md)
- [docs/source/mp/sdk.rst](docs/source/mp/sdk.rst)
- [lmcache/cli/commands/base.py](lmcache/cli/commands/base.py)
- [lmcache/cli/commands/describe.py](lmcache/cli/commands/describe.py)
- [lmcache/cli/commands/query/_coordinator.py](lmcache/cli/commands/query/_coordinator.py)
- [lmcache/cli/commands/query/_request.py](lmcache/cli/commands/query/_request.py)
- [lmcache/cli/commands/quota/_helpers.py](lmcache/cli/commands/quota/_helpers.py)
- [lmcache/cli/commands/trace/replay_command.py](lmcache/cli/commands/trace/replay_command.py)
- [lmcache/cli/commands/trace/replay_events_command.py](lmcache/cli/commands/trace/replay_events_command.py)
- [lmcache/cli/metrics/__init__.py](lmcache/cli/metrics/__init__.py)
- [lmcache/sdk/batch.py](lmcache/sdk/batch.py)
- [lmcache/tools/cache_simulator/trace_analyze.py](lmcache/tools/cache_simulator/trace_analyze.py)
- [lmcache/v1/common/metrics/__init__.py](lmcache/v1/common/metrics/__init__.py)
- [tests/cli/commands/query/test_request_fallback.py](tests/cli/commands/query/test_request_fallback.py)

</details>



The purpose of this leaf page is to provide a comprehensive technical reference for the `lmcache` command-line interface (CLI). It details subcommands such as `server`, `coordinator`, `bench`, `query`, `quota`, `describe`, `kvcache`, `trace`, and `tool`, along with the shared HTTP helpers implemented in `lmcache/cli/http.py` and the pluggable metrics system.

Sources: [docs/source/cli/index.rst:4-6](), [lmcache/cli/http.py:1-2]()

## Overview and Scope

The CLI serves as the primary tool for launching servers, coordinating fleets, executing diagnostics, running benchmarks, and managing cache persistence [docs/source/cli/index.rst:4-6](). It is designed around a pluggable command discovery system using `BaseCommand` and explicit registration, enabling robust extension of management capabilities [lmcache/cli/commands/base.py:81-149](), [docs/design/cli/framework-and-metrics.md:14-57]().

Sources: [lmcache/cli/commands/base.py:81-149](), [docs/source/cli/index.rst:1-77](), [docs/design/cli/framework-and-metrics.md:14-57]()

## CLI Architecture & Auto-Discovery Framework

The CLI framework is structured around core classes defined in `lmcache/cli/commands/base.py`:
- `BaseCommand`: Abstract base class that all CLI subcommands must inherit from, requiring implementations of `name`, `help`, `add_arguments`, and `execute` [lmcache/cli/commands/base.py:81-134]().
- Helper validation functions such as `positive_int` and `nonnegative_int` parse command-line integer arguments with bounds checking [lmcache/cli/commands/base.py:25-60]().

Title: "CLI Component Architecture and Subclass Discovery"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI_ROOT["CLI_Entry_Point"]
        DISCOVERY["Command_Registration"]
        LEAF_CMDS["Leaf_Commands"]
    end

    subgraph "Code_Entity_Space"
        BASE["lmcache/cli/commands/base.py:BaseCommand"]
        POS_INT["lmcache/cli/commands/base.py:positive_int()"]
        NONNEG_INT["lmcache/cli/commands/base.py:nonnegative_int()"]
        DESC_CMD["lmcache/cli/commands/describe.py:DescribeCommand"]
        REPLAY_CMD["lmcache/cli/commands/trace/replay_command.py:ReplayCommand"]
        EVENTS_CMD["lmcache/cli/commands/trace/replay_events_command.py:ReplayEventsCommand"]
    end

    CLI_ROOT --> BASE
    BASE --> POS_INT
    BASE --> NONNEG_INT
    BASE --> DESC_CMD
    BASE --> REPLAY_CMD
    BASE --> EVENTS_CMD

    DESC_CMD -.-> LEAF_CMDS
    REPLAY_CMD -.-> LEAF_CMDS
```
Sources: [lmcache/cli/commands/base.py:25-149](), [docs/design/cli/framework-and-metrics.md:14-57]()

## Subcommand Reference

### `lmcache server`
Starts the multi-process LMCache server. This command initializes message queue backends (ZMQ or gRPC), storage managers, the HTTP admin frontend, worker pools, and GPU memory transfer modules [docs/design/cli/commands.md:39-55]().
* Implementation: `ServerCommand` in `lmcache/cli/commands/server.py` [docs/source/developer_guide/cli.rst:143-143]().

### `lmcache coordinator`
Launches the multi-process coordinator service responsible for fleet-wide instance registry, instance heartbeats, and maintaining a global key directory [docs/design/cli/commands.md:57-73](), [docs/source/cli/index.rst:56-57]().
* Implementation: `CoordinatorCommand` in `lmcache/cli/commands/coordinator.py`.

### `lmcache describe`
Provides runtime status introspection for either `kvcache` (fetching `/status` JSON from the LMCache HTTP admin API) or `engine` (inspecting vLLM endpoints `/v1/models`, `/health`, and `/metrics`) [lmcache/cli/commands/describe.py:154-175](), [docs/source/cli/describe.rst:4-97]().
* Implementation: `DescribeCommand` in `lmcache/cli/commands/describe.py` using `KVCacheDescriber`.

### `lmcache ping`
Performs fast liveness probes (`/healthcheck` or `/health`) measuring round-trip latency [docs/design/cli/commands.md:107-131]().
* Implementation: `PingCommand` in `lmcache/cli/commands/ping.py` [docs/source/developer_guide/cli.rst:142-142]().

### `lmcache query`
Issues single-shot queries to inference engines (`query engine`) or read-only HTTP APIs on the MP coordinator (`query coordinator`) [docs/design/cli/commands.md:133-180](), [docs/source/cli/index.rst:60-65]().
* Implementation: `QueryCommand` in `lmcache/cli/commands/query/__init__.py`.

### `lmcache bench`
Runs sustained benchmarks targeting `engine`, `server`, or `l2` storage adapters [docs/design/cli/commands.md:181-185](), [docs/source/cli/index.rst:66-71]().
* Implementation: `BenchCommand` in `lmcache/cli/commands/bench/__init__.py` [lmcache/cli/commands/bench/__init__.py:14-21]().

### `lmcache kvcache`
Manipulates in-memory KV cache state on a running server instance (e.g., clearing cache entries, ending sessions) [docs/design/cli/commands.md:21-21](), [docs/source/cli/index.rst:72-73]().
* Implementation: `KVCacheCommand` in `lmcache/cli/commands/kvcache.py`.

### `lmcache quota`
Manages per-salt cache quotas for capacity control across tenants, supporting operations via `GetCommand`, `SetCommand`, and `DeleteCommand` [lmcache/cli/commands/quota/get_command.py:17-55](), [lmcache/cli/commands/quota/set_command.py:17-64](), [lmcache/cli/commands/quota/delete_command.py:17-51]().

### `lmcache trace`
Manages inspection and replay of LMCache storage trace files recording `StorageManager` API calls [docs/source/cli/index.rst:76-77](), [lmcache/tools/cache_simulator/trace_analyze.py:3-24](). Includes subcommands such as `replay` (`ReplayCommand` in `lmcache/cli/commands/trace/replay_command.py`) and `replay-events` (`ReplayEventsCommand` in `lmcache/cli/commands/trace/replay_events_command.py`).

### `lmcache tool`
Runs offline tools such as cache simulators and analysis utilities [docs/source/cli/index.rst:78-79](), [lmcache/cli/commands/tool/__init__.py:17-20]().
* Implementation: `ToolCommand` in `lmcache/cli/commands/tool/__init__.py`.

Sources: [docs/design/cli/commands.md:39-185](), [docs/source/cli/index.rst:48-80](), [lmcache/cli/commands/server.py:1-31](), [lmcache/cli/commands/describe.py:154-175](), [lmcache/cli/commands/trace/replay_command.py:27-41](), [lmcache/cli/commands/trace/replay_events_command.py:25-67]()

## Shared HTTP Helpers (`lmcache/cli/http.py`)

CLI commands communicating with LMCache HTTP servers rely on shared network utilities defined in `lmcache/cli/http.py` [lmcache/cli/http.py:1-80]().

- `normalize_url(url: str) -> str`: Ensures that a given URL string includes an explicit `http://` or `https://` scheme and strips any trailing slashes [lmcache/cli/http.py:21-34]().
- `fetch_json(url: str, timeout: int = 10) -> dict[str, Any]`: Executes a `GET` request against the specified URL, parses the response body as JSON, and wraps network errors or HTTP errors into `CLIHTTPError` [lmcache/cli/http.py:37-80]().

Sources: [lmcache/cli/http.py:1-80]()

## Metrics Collection and Formatting Subsystem

The metrics subsystem decouples metric collection from rendering, allowing commands to emit terminal-friendly tables or structured JSON output via `Metrics`, `StreamHandler`, and `FileHandler` [docs/source/cli/index.rst:81-93](), [lmcache/cli/metrics/__init__.py:1-27](), [lmcache/cli/commands/base.py:150-189]().

Title: "Metrics Subsystem Data Flow and Formatting"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CMD_EXEC["Command_Execution"]
        METRIC_BUILD["Metric_Construction"]
        EMIT_TARGETS["Terminal_or_JSON_Output"]
    end

    subgraph "Code_Entity_Space"
        EXEC_FN["lmcache.cli.commands.base:BaseCommand.execute()"]
        CREATE_METRICS["lmcache.cli.commands.base:BaseCommand.create_metrics()"]
        METRICS_CLS["lmcache.v1.common.metrics:Metrics"]
        STREAM_HDL["lmcache.v1.common.metrics:StreamHandler"]
        FILE_HDL["lmcache.v1.common.metrics:FileHandler"]
        FORMATTER["lmcache.v1.common.metrics:get_formatter()"]
    end

    CMD_EXEC --> EXEC_FN
    EXEC_FN --> CREATE_METRICS
    CREATE_METRICS --> METRICS_CLS
    METRICS_CLS --> STREAM_HDL
    METRICS_CLS --> FILE_HDL
    STREAM_HDL --> FORMATTER
    FILE_HDL --> FORMATTER
    FORMATTER --> EMIT_TARGETS
```
Sources: [docs/source/cli/index.rst:81-93](), [lmcache/cli/metrics/__init__.py:1-27](), [lmcache/cli/commands/base.py:150-189]()

---

# Page: MP Cache Server Architecture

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

# Page: Server Modules and Request Handlers

# Server Modules and Request Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer_guide/extending_lmcache/server_modules.rst](docs/source/developer_guide/extending_lmcache/server_modules.rst)
- [lmcache/integration/vllm/experimental/dispatcher.py](lmcache/integration/vllm/experimental/dispatcher.py)
- [lmcache/sdk/qringbuffer.py](lmcache/sdk/qringbuffer.py)
- [lmcache/v1/multiprocess/custom_types.py](lmcache/v1/multiprocess/custom_types.py)
- [lmcache/v1/multiprocess/ext_server_module.py](lmcache/v1/multiprocess/ext_server_module.py)
- [lmcache/v1/multiprocess/plugin_modules/qstore.py](lmcache/v1/multiprocess/plugin_modules/qstore.py)
- [lmcache/v1/multiprocess/transport/base.py](lmcache/v1/multiprocess/transport/base.py)
- [lmcache/v1/transport/server_module.py](lmcache/v1/transport/server_module.py)
- [tests/cli/commands/bench/engine_bench/test_stats.py](tests/cli/commands/bench/engine_bench/test_stats.py)
- [tests/cli/commands/bench/engine_bench/workloads/test_kv_tier_pressure.py](tests/cli/commands/bench/engine_bench/workloads/test_kv_tier_pressure.py)
- [tests/cli/commands/bench/engine_bench/workloads/test_multi_round_chat.py](tests/cli/commands/bench/engine_bench/workloads/test_multi_round_chat.py)
- [tests/v1/distributed/test_l1_manager.py](tests/v1/distributed/test_l1_manager.py)
- [tests/v1/distributed/test_l1_memory_manager.py](tests/v1/distributed/test_l1_memory_manager.py)
- [tests/v1/distributed/test_valkey_worker_pool.py](tests/v1/distributed/test_valkey_worker_pool.py)
- [tests/v1/lmcache_native/test_bitmap.py](tests/v1/lmcache_native/test_bitmap.py)
- [tests/v1/lmcache_native/test_ttl_lock.py](tests/v1/lmcache_native/test_ttl_lock.py)
- [tests/v1/multiprocess/test_engine_driven_transfer.py](tests/v1/multiprocess/test_engine_driven_transfer.py)
- [tests/v1/multiprocess/test_ext_server_module.py](tests/v1/multiprocess/test_ext_server_module.py)
- [tests/v1/multiprocess/test_grpc_native_server.py](tests/v1/multiprocess/test_grpc_native_server.py)
- [tests/v1/multiprocess/test_server_module_affinity_call.py](tests/v1/multiprocess/test_server_module_affinity_call.py)
- [tests/v1/multiprocess/test_session.py](tests/v1/multiprocess/test_session.py)

</details>



## Purpose and Scope

This page details the implementation of `MPCacheServer` modules and request handling architecture within LMCache's multi-process (MP) mode (`lmcache/v1/multiprocess`) [lmcache/v1/multiprocess/server.py:2-86](). It covers engine module discovery, topological build order, core server modules (`lookup`, `management`, `transfer`, `kv_events`, and `p2p`), request handler classifications, per-request sessions, worker liveness enforcement, and dynamic extension hooks.

---

## 1. Engine Module Discovery and Build Order

LMCache assembles its multi-process cache server dynamically by discovering available `EngineModule` subclasses and resolving their dependency graph [lmcache/v1/multiprocess/server.py:53-59](). 

The discovery and instantiation process relies on:
- **`discover_modules()`**: Scans internal packages and loaded plugins for classes inheriting from `DiscoverableModule` [lmcache/v1/multiprocess/server.py:53-58]() (such as `LookupModule`, `ManagementModule`, and `KVEventModule`).
- **`order_modules()`**: Sorts discovered modules topologically based on their declared `module_dependencies`, ensuring prerequisite services start before dependent modules [lmcache/v1/multiprocess/server.py:58]().
- **`ModuleBuildContext`**: Encapsulates the shared `MPCacheServerContext`, `MPServerConfig`, and `CoordinatorConfig` provided to each module factory method during construction [lmcache/v1/multiprocess/server.py:162-170](), [tests/v1/multiprocess/test_worker_liveness.py:55-57]().

Title: Engine Module Discovery and Topological Build Order

```mermaid
graph TB
    Discover["discover_modules()<br/>[lmcache/v1/multiprocess/server.py:57]"] --> Order["order_modules()<br/>[lmcache/v1/multiprocess/server.py:58]"]
    Order --> BuildCtx["ModuleBuildContext<br/>[lmcache/v1/multiprocess/server.py:164]"]
    
    BuildCtx --> ModLookup["LookupModule.create()<br/>[lmcache/v1/multiprocess/modules/lookup.py:154]"]
    BuildCtx --> ModMgmt["ManagementModule.create()<br/>[lmcache/v1/multiprocess/modules/management.py:50]"]
    BuildCtx --> ModTransfer["LMCacheDrivenTransferModule.create()<br/>[lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:70]"]
    BuildCtx --> ModEvents["KVEventModule.create()<br/>[lmcache/v1/multiprocess/modules/kv_events.py:149]"]

    ModLookup --> MPCacheServer["MPCacheServer<br/>[lmcache/v1/multiprocess/server.py:76]"]
    ModMgmt --> MPCacheServer
    ModTransfer --> MPCacheServer
    ModEvents --> MPCacheServer
```

Sources: [lmcache/v1/multiprocess/server.py:53-170](), [tests/v1/multiprocess/test_worker_liveness.py:50-65]()

---

## 2. Core Server Modules

The `MPCacheServer` compositor holds a unified context (`MPCacheServerContext`) and delegates incoming remote procedure calls to specialized engine modules [lmcache/v1/multiprocess/server.py:76-119]():

- **`LookupModule`**: Manages token-based prefix cache lookups, integration with `KVLoadPolicy`, and asynchronous prefetch task submission [lmcache/v1/multiprocess/modules/lookup.py:136-163]().
- **`ManagementModule`**: Handles instance registration, chunk-size negotiation, cache clearing operations (`clear`), and worker liveness reaping [lmcache/v1/multiprocess/modules/management.py:30-43]().
- **Transfer Modules**: 
  - `LMCacheDrivenTransferModule`: Implements zero-copy GPU transfers using CUDA IPC wrappers and host-function dispatches [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-67](), [tests/v1/multiprocess/test_worker_liveness.py:116-126]().
  - `EngineDrivenTransferModule`: Manages engine-driven shared memory (SHM) staging policies [tests/v1/multiprocess/test_worker_liveness.py:129-131]().
- **`KVEventModule`**: Tracks CPU KV-event subscriptions, event replay logs, and committed L1 residency via `CommittedKVResidency` [lmcache/v1/multiprocess/modules/kv_events.py:57-155](), [docs/design/v1/multiprocess/modules/kv_events.md:1-13]().
- **P2P Controller**: Coordinates peer discovery and distributed KV chunk exchanges across clustered server nodes [lmcache/v1/multiprocess/server.py:182-184]().

Sources: [lmcache/v1/multiprocess/server.py:76-119](), [lmcache/v1/multiprocess/modules/lookup.py:136-163](), [lmcache/v1/multiprocess/modules/kv_events.py:57-155]()

---

## 3. Request Handlers and Execution Model

RPC operations are registered using the `@request_handler` decorator, which attaches routing metadata and execution behavior classes [lmcache/v1/multiprocess/modules/lookup.py:40](). Handlers are categorized by `HandlerType`:
- **`SYNC`**: Fast, non-blocking administrative calls executed directly on the main transport event loop (e.g., `ping`, `register_kv_cache`).
- **`BLOCKING`**: Computationally heavy or device-synchronizing operations routed to dedicated worker thread pools (`store`, `retrieve`, `lookup`) [lmcache/v1/multiprocess/config.py:42-51]().
- **`NON_BLOCKING`**: Handlers associated with asynchronous streaming futures or poll loops.

Sources: [lmcache/v1/multiprocess/modules/lookup.py:40](), [lmcache/v1/multiprocess/config.py:42-51]()

---

## 4. Sessions and Request State

The server maintains request state through session managers and token codecs:
- **`Session`**: Tracks rolling chunk hashes, token sequences, prefetch hit metrics, and tensor-parallel lookup locks.
- **`SessionManager`**: Enforces session Time-To-Live (`session_ttl_seconds`), ensuring sessions outlive queue wait times under heavy client backlogs [lmcache/v1/multiprocess/config.py:140-145]().
- **Token Hashes**: Computed incrementally using `TokenHasher`, caching intermediate results to avoid redundant hashing during lookup and store flows [lmcache/v1/multiprocess/modules/lookup.py:42, 62-64]().

Sources: [lmcache/v1/multiprocess/config.py:140-145](), [lmcache/v1/multiprocess/modules/lookup.py:42-64]()

---

## 5. Worker Liveness and Management Reaping

Worker instances maintain their registration state with the server via continuous heartbeats (`ping`) processed by `ManagementModule` and subclasses implementing `InstanceLivenessTarget` [lmcache/v1/multiprocess/modules/kv_events.py:126-138]().

Title: Worker Liveness Tracking and Reaping Flow

```mermaid
graph TB
    ClientWorker["Worker Process<br/>[lmcache/integration/vllm/vllm_multi_process_adapter.py:26]"] -->|"ping(instance_id)"| MgmtModule["ManagementModule<br/>[lmcache/v1/multiprocess/modules/management.py:130]"]
    
    MgmtModule --> Touch["Update last_seen Timestamp<br/>[lmcache/v1/multiprocess/modules/management.py:141]"]
    
    ReapThread["Background Reap Cycle<br/>[lmcache/v1/multiprocess/modules/management.py:146]"] --> Check["Check worker_reap_timeout_seconds<br/>[lmcache/v1/multiprocess/config.py:134]"]
    
    Check -->|"Timed out"| Drop["drop_instance_state()<br/>[lmcache/v1/multiprocess/modules/management.py:160]"]
    Check -->|"Active"| Keep["Retain Registration"]
```

Sources: [lmcache/v1/multiprocess/config.py:134-156](), [lmcache/v1/multiprocess/modules/management.py:30-163](), [tests/v1/multiprocess/test_worker_liveness.py:143-162]()

---

## 6. Extension Hooks and External Modules

To support third-party extensions and out-of-tree capabilities without modifying core routing logic, LMCache provides dynamic server loading utilities [lmcache/v1/multiprocess/server.py:60-63]():
- **`load_server_module_classes()`**: Dynamically imports and registers custom server module classes specified via configuration [lmcache/v1/multiprocess/server.py:62]().
- **`build_server_module_router()`**: Integrates external module endpoints into the primary transport dispatcher router [lmcache/v1/multiprocess/server.py:61]().
- **`ExtServerModuleRouter`**: Dispatches incoming requests via `server_module_call` or `server_module_affinity_call` [lmcache/v1/multiprocess/ext_server_module.py:150-193]().
- **`server_module_handler`**: Decorator used by plugins to register namespaced extension methods [lmcache/v1/multiprocess/ext_server_module.py:108-147]().

Sources: [lmcache/v1/multiprocess/server.py:60-63](), [lmcache/v1/multiprocess/ext_server_module.py:108-193]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/distributed/l2_adapters/overall.md](docs/design/v1/distributed/l2_adapters/overall.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [lmcache/v1/distributed/config.py](lmcache/v1/distributed/config.py)
- [tests/v1/distributed/test_multi_l1_serving.py](tests/v1/distributed/test_multi_l1_serving.py)
- [tests/v1/distributed/test_prefetch_controller.py](tests/v1/distributed/test_prefetch_controller.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)

</details>



This page provides a comprehensive technical reference for all configuration options across LMCache, focusing on multiprocess (MPServerConfig), coordinator settings (CoordinatorConfig), HTTP frontend parameters (HTTPFrontendConfig), client configurations (MPClientConfig), distributed L1/L2 storage configurations, and environment-variable/CLI parsing rules.

Sources: `[docs/source/mp/configuration.rst:1-157]`, `[lmcache/v1/multiprocess/config.py:1-162]`, `[lmcache/v1/client/client_config.py:1-51]`, `[lmcache/v1/distributed/config.py:1-155]`

---

## Configuration System Overview and Precedence

LMCache uses a hierarchical configuration loading system that merges defaults, YAML configuration files, environment variables, CLI arguments, and runtime overrides.

### Loading Hierarchy Diagram

Title: "LMCache Configuration Loading Hierarchy"
```mermaid
graph TD
    subgraph "StaticDefinitions"
        DefaultValues["DefaultValues"]
    end
    
    subgraph "FileBased"
        YAMLConfigFile["YAMLConfigFile"]
    end
    
    subgraph "Environment"
        EnvironmentVariables["EnvironmentVariables"]
    end
    
    subgraph "CLIAndRuntime"
        CommandLineArguments["CommandLineArguments"]
        RuntimeOverrides["RuntimeOverrides"]
    end

    DefaultValues --> YAMLConfigFile
    YAMLConfigFile --> EnvironmentVariables
    EnvironmentVariables --> CommandLineArguments
    CommandLineArguments --> RuntimeOverrides
    RuntimeOverrides --> finalConfig["FinalConfigurationObject"]
```

Sources: `[lmcache/v1/client/client_config.py:27-50]`, `[lmcache/v1/multiprocess/config.py:25-162]`

**Precedence Order:**
1. **Runtime Overrides**: Programmatic configuration passed via API calls or engine adapter parameters.
2. **Command Line Arguments**: CLI flags parsed via `argparse` additions (e.g., `--host`, `--port`, `--l1-size-gb`) [docs/source/mp/configuration.rst:70-157]().
3. **Environment Variables**: Prefixed environment variables (e.g., `LMCACHE_MP_HOST`, `LMCACHE_CHUNK_SIZE`) parsed via `load_mp_client_config()` or configuration parsers `[lmcache/v1/client/client_config.py:38-42]()`.
4. **YAML/JSON Files**: Files specified via `LMCACHE_CONFIG_FILE` or loaded explicitly `[lmcache/v1/client/client_config.py:29-36]()`.
5. **Hardcoded Defaults**: Default values defined in dataclasses `[lmcache/v1/multiprocess/config.py:25-162]()`.

Sources: `[lmcache/v1/client/client_config.py:27-50]`, `[lmcache/v1/multiprocess/config.py:25-162]`, `[docs/source/mp/configuration.rst:11-57]`

---

## Core Configuration Data Classes

### 1. `MPServerConfig`
`MPServerConfig` governs the multiprocess cache server behavior, including workers, chunk size, transport selection, hashing algorithms, and transfer modes (`[lmcache/v1/multiprocess/config.py:25-162]()`).

| Field / Argument | Default | Description |
| :--- | :--- | :--- |
| `transport` | `"zmq"` | Request transport exposed by the cache server (`"zmq"`, `"grpc"`) `[docs/source/mp/configuration.rst:70-72]`. |
| `host` | `"localhost"` | Request server host binding address `[docs/source/mp/configuration.rst:81-83]`. |
| `port` | `5555` | Request server port `[docs/source/mp/configuration.rst:84-86]`. |
| `chunk_size` | `256` | Minimum chunk size for KV cache operations `[docs/source/mp/configuration.rst:87-91]`. |
| `max_gpu_workers` | `1` | Worker threads for the GPU affinity pool (`STORE`/`RETRIEVE`) `[docs/source/mp/configuration.rst:103-106]`. |
| `max_cpu_workers` | `1` | Worker threads for the CPU pool (`LOOKUP`, session management) `[docs/source/mp/configuration.rst:107-109]`. |
| `grpc_server_mode` | `"sync"` | gRPC server implementation (`"sync"`, `"aio"`, `"native"`) `[docs/source/mp/configuration.rst:113-121]`. |
| `hash_algorithm` | `"blake3"` | Hash algorithm for token-based operations (`builtin`, `sha256_cbor`, `blake3`) `[docs/source/mp/configuration.rst:126-129]`. |
| `engine_type` | `"default"` | Cache engine backend type (`"default"`, `"blend"`) `[docs/source/mp/configuration.rst:130-136]`. |
| `supported_transfer_mode` | `"lmcache_driven"` | Transfer path loading (`"lmcache_driven"`, `"engine_driven"`, `"auto"`) `[docs/source/mp/configuration.rst:137-146]`. |
| `isolated_ipc` | `false` | Disables host IPC namespace assumptions for isolated container execution `[docs/source/mp/configuration.rst:147-157]`. |
| `instance_id` | UUID v4 | Stable identity of this MP server used for coordinator membership and OTel resource attributes `[docs/source/mp/configuration.rst:73-80]`. |

Sources: `[docs/source/mp/configuration.rst:58-157]`, `[lmcache/v1/multiprocess/config.py:25-162]`

### 2. `MPClientConfig`
`MPClientConfig` defines the client-side settings used by serving engine adapters to connect to the MP server (`[lmcache/v1/client/client_config.py:16-21]`).

- **`mp_host`**: Optional string representing the multiprocess server host `[lmcache/v1/client/client_config.py:19]()`.
- **`mp_port`**: Integer port (default `5555`) for the MP server connection `[lmcache/v1/client/client_config.py:20]()`.
- **`extra_config`**: Dictionary of additional runtime parameters loaded from YAML or `LMCACHE_EXTRA_CONFIG` JSON strings `[lmcache/v1/client/client_config.py:21-44]()`.

Sources: `[lmcache/v1/client/client_config.py:1-51]`

### 3. Coordinator and HTTP Frontend Configs
- **`CoordinatorConfig`**: Manages cluster registration URLs, advertise IPs, heartbeat intervals, and event reporting parameters (`[lmcache/v1/multiprocess/config.py:200-220]()`).
- **`HTTPFrontendConfig`**: Configures FastAPI endpoints, dashboard integrations, and API key auth files for `lmcache server` (`[lmcache/v1/multiprocess/http_server.py:35-47]()`).

Sources: `[lmcache/v1/multiprocess/config.py:200-220]`, `[lmcache/v1/multiprocess/http_server.py:35-47]`

---

## Distributed Storage (L1/L2) and Observability Configuration

### L1 and L2 Storage Parameters
| Argument / Parameter | Default | Description |
| :--- | :--- | :--- |
| `--l1-size-gb` | Required | Total size of L1 DRAM/DAX memory in GB `[lmcache/v1/distributed/config.py:119]()`. |
| `--l1-align-bytes` | `4096` | Memory alignment size in bytes `[lmcache/v1/distributed/config.py:108]()`. |
| `--l1-use-hugepages` | `false` | Allocate L1 memory pool from 2 MiB hugepages `[lmcache/v1/distributed/config.py:152-155]()`. |
| `--l2-adapter` | `""` | JSON string specifying L2 persistent storage connectors `[lmcache/v1/distributed/l2_adapters/config.py:200]()`. |
| `--eviction-policy` | `"LRU"` | Eviction policy for L1 cache (`"LRU"`, `"ARC"`, `"IsolatedLRU"`, `"noop"`) `[lmcache/v1/distributed/config.py:132]()`. |
| `--trigger-watermark` | `0.8` | L1 usage ratio threshold triggering eviction `[lmcache/v1/distributed/config.py:135-141]()`. |

Sources: `[lmcache/v1/distributed/config.py:105-155]`, `[lmcache/v1/distributed/l2_adapters/config.py:200]`

### Observability Configuration
| Argument | Default | Description |
| :--- | :--- | :--- |
| `--prometheus-port` | `9090` | Port for Prometheus metrics extraction `[lmcache/v1/mp_observability/config.py:36]()`. |
| `--disable-prometheus` | `false` | Disable Prometheus metrics endpoint `[lmcache/v1/mp_observability/config.py:33]()`. |
| `--trace-events-level` | `"info"` | Minimum event level to trace (`"debug"`, `"info"`, `"warn"`, `"error"`) `[lmcache/v1/mp_observability/config.py:46]()`. |
| `--trace-events-file` | `""` | Destination path for recorded trace events `[lmcache/v1/mp_observability/config.py:49]()`. |

Sources: `[lmcache/v1/mp_observability/config.py:33-58]`

---

## Configuration Code-to-System Mapping

This diagram associates configuration concepts with the specific classes and modules that handle them, bridging natural language entities to code entities (`MPServerConfig`, `MPClientConfig`, `CoordinatorConfig`, `StorageManagerConfig`).

Title: "Configuration Code-to-System Mapping"
```mermaid
classDiagram
    class MPServerConfig {
        <<DataStructure>>
        +transport: str
        +host: str
        +port: int
        +instance_id: str
        +isolated_ipc: bool
    }
    class MPClientConfig {
        <<DataStructure>>
        +mp_host: Optional[str]
        +mp_port: int
        +extra_config: dict
    }
    class CoordinatorConfig {
        <<DataStructure>>
        +url: str
        +advertise_ip: str
        +heartbeat_interval: float
    }
    class StorageManagerConfig {
        <<Config>>
        +l1_manager_config: L1ManagerConfig
        +l2_adapters: L2AdaptersConfig
    }

    MPServerConfig --> StorageManagerConfig : "manages"
    MPClientConfig --> MPServerConfig : "connects_to"
    MPServerConfig --> CoordinatorConfig : "registers_via"
```

Sources: `[lmcache/v1/multiprocess/config.py:25-162]`, `[lmcache/v1/client/client_config.py:16-21]`, `[lmcache/v1/distributed/config.py:105-155]`

---

## Validation Logic and CLI Parsing Rules

The configuration framework enforces parameter validity and cross-field consistency. For instance, when loading client configuration via `load_mp_client_config()`, environment variables like `LMCACHE_MP_HOST` and `LMCACHE_MP_PORT` override YAML file entries, and JSON payloads in `LMCACHE_EXTRA_CONFIG` populate `extra_config` `[lmcache/v1/client/client_config.py:27-50]()`.

Title: "Configuration Parsing and Validation Flow"
```mermaid
flowchart TD
    LoadYAMLConfigFile["LoadYAMLConfigFile"] --> MergeEnvironmentVariables["MergeEnvironmentVariables"]
    MergeEnvironmentVariables --> ApplyCLIArguments["ApplyCLIArguments"]
    ApplyCLIArguments --> RunValidationChecks["RunValidationChecks"]
    RunValidationChecks -- "Invalid" --> RaiseValueError["RaiseValueError"]
    RunValidationChecks -- "Valid" --> ReturnFinalConfig["ReturnFinalConfig"]
```

Sources: `[lmcache/v1/client/client_config.py:27-50]`, `[lmcache/v1/multiprocess/config.py:25-162]`

---

# Page: Tokens, Chunking and Cache Identity

# Tokens, Chunking and Cache Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/multimodal_cache_keying.md](docs/design/integration/vllm/multimodal_cache_keying.md)
- [lmcache/utils.py](lmcache/utils.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/__init__.py](lmcache/v1/distributed/l2_adapters/raw_block/__init__.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/core.py](lmcache/v1/distributed/l2_adapters/raw_block/core.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py](lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py)
- [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py](lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py)
- [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)
- [lmcache/v1/multiprocess/cache_control/key_resolver.py](lmcache/v1/multiprocess/cache_control/key_resolver.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/v1/distributed/raw_block/test_core.py](tests/v1/distributed/raw_block/test_core.py)
- [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py](tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py)
- [tests/v1/multiprocess/http_apis/test_cache_api.py](tests/v1/multiprocess/http_apis/test_cache_api.py)
- [tests/v1/multiprocess/test_key_resolver.py](tests/v1/multiprocess/test_key_resolver.py)

</details>



## Purpose and Scope
This page details the implementation of tokenization, chunking mechanics, cache identity mechanisms, tagging, multimodal key derivation, key resolution, and key codecs in LMCache (`lmcache/v1`). It covers `TokenHasher`, `IPCCacheServerKey`, `ObjectKey`, `ObjectKeyIdentity`, `resolve_object_keys`, `resolve_grouped_object_keys`, multimodal substitution (`mm_hash_to_token_values`), `encode_storage_key`, `decode_storage_key`, raw-block key specs (`RawBlockKeySpec`), tag codecs, and `cache_salt` tenant isolation. These structures uniquely identify token chunks and coordinate safe retrieval across multiprocess servers and distributed L1/L2 tiers.

Sources: [lmcache/v1/multiprocess/custom_types.py:33-75](), [lmcache/v1/distributed/api.py:159-215](), [lmcache/v1/distributed/key_codec.py:1-142](), [docs/design/integration/vllm/multimodal_cache_keying.md:1-47](), [lmcache/v1/multiprocess/cache_control/key_resolver.py:1-43]()

---

## Token Hashers, Codecs and Multimodal Keying
LMCache processes incoming LLM prompt token sequences into structured request identifiers. Clients transmit request configurations and token ranges using `IPCCacheServerKey` [lmcache/v1/multiprocess/custom_types.py:33-75](). Token sequences are packed into big-endian `bytes` representing token IDs, partitioned into chunk hashes by token databases and chunkers via `TokenHasher`.

To prevent cross-image contamination where identical placeholder token IDs for different multimodal inputs produce colliding cache keys, LMCache substitutes placeholder token IDs with deterministic entropy derived from the multimodal identifier using `mm_hash_to_token_values` and `apply_mm_hashes_to_token_ids` [docs/design/integration/vllm/multimodal_cache_keying.md:7-47]().

Diagram: Token Stream to IPC and Object Keys
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["NaturalLanguageSpace"]
        NL_Prompt ["InputTokenIds"]
        NL_MM ["MultimodalIdentifier"]
    end

    subgraph CodeEntitySpace ["CodeEntitySpace"]
        CE_Hasher ["TokenHasher"]
        CE_IPCC ["IPCCacheServerKey"]
        CE_Obj ["ObjectKey"]
    end

    NL_Prompt --> CE_IPCC
    NL_MM --> CE_Hasher
    CE_IPCC --> CE_Obj
    CE_Hasher --> CE_Obj
```
Sources: [lmcache/v1/multiprocess/custom_types.py:33-75](), [docs/design/integration/vllm/multimodal_cache_keying.md:20-47](), [lmcache/v1/multiprocess/cache_control/key_resolver.py:45-86]()

- `IPCCacheServerKey` encapsulates token ranges (`start`, `end`, `token_bytes`), tensor parallel metadata (`world_size`, `worker_id`), and tenancy information (`cache_salt`, `request_configs`) [lmcache/v1/multiprocess/custom_types.py:33-75]().
- `TokenHasher` computes fixed-width `chunk_hash` fields within `ObjectKeyIdentity` [lmcache/v1/distributed/api.py:202-210]().
- `mm_hash_to_token_values` generates 31-bit position-dependent entropy sequences to guarantee distinct keys across different image contents [docs/design/integration/vllm/multimodal_cache_keying.md:20-41]().

Sources: [lmcache/v1/multiprocess/custom_types.py:33-75](), [docs/design/integration/vllm/multimodal_cache_keying.md:1-50](), [lmcache/v1/distributed/api.py:159-215]()

---

## Key Resolution and Chunk Size Negotiation
Chunking divides continuous token streams into discrete blocks suitable for caching and pipelined transfer. Cache-control and prefetch subsystems use key resolvers to map token sequences to object keys across object groups.

- `resolve_object_keys` hashes `token_ids` and expands each complete chunk into one key per rank in object group `0` [lmcache/v1/multiprocess/cache_control/key_resolver.py:88-133]().
- `resolve_grouped_object_keys` expands every registered object group, each carrying its own layout descriptor and attention window configuration (`AttnWindowDesc`) [lmcache/v1/multiprocess/cache_control/key_resolver.py:135-185]().
- Requests are bounded by `MAX_TOKEN_IDS = 1_000_000` to keep hashing payloads and synchronous key construction proportionate [lmcache/v1/multiprocess/cache_control/key_resolver.py:39-43]().

Sources: [lmcache/v1/multiprocess/cache_control/key_resolver.py:1-185](), [tests/v1/multiprocess/test_key_resolver.py:35-63]()

---

## Cache Identity, Model Revision Tagging and `cache_salt` Isolation
Cache matching requires precise tenant and version isolation. `ObjectKeyIdentity.tags` holds opaque string dimensions that participate in cache matching [docs/design/v1/cache-identity.md:1-5]().
- Tags are copied, sorted by name, and made immutable to prevent caller mutation from altering equality or hashing [docs/design/v1/cache-identity.md:1-5]().
- Multiprocess clients select matching tags using string-valued `lmcache.tag.<name>` entries in `IPCCacheServerKey.request_configs` [docs/design/v1/cache-identity.md:22-25]().
- `cache_salt` provides tenant-level namespace partitioning, preventing cross-tenant cache pollution for identical token sequences [docs/design/v1/cache-identity.md:14-16]().

Diagram: Tenant Salt and Tag Encoding Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["TenantIsolationSpace"]
        NL_Salt ["CacheSaltAndTagsConfig"]
        NL_Path ["PersistentStorageNaming"]
    end

    subgraph CodeEntitySpace ["CodeEntitySpace"]
        CE_Tags ["encode_tags"]
        CE_Key ["encode_storage_key"]
        CE_Dec ["decode_storage_key"]
    end

    NL_Salt --> CE_Tags
    CE_Tags --> CE_Key
    NL_Path --> CE_Dec
```
Sources: [docs/design/v1/cache-identity.md:1-28](), [lmcache/v1/distributed/key_codec.py:17-134]()

- `encode_tags()` generates unpadded base64url-encoded JSON string tokens prefixed with `x1-` [lmcache/v1/distributed/key_codec.py:17-23]().
- `decode_tags()` validates version prefixes, decoding format, and canonical tag sort order [lmcache/v1/distributed/key_codec.py:25-40]().

Sources: [lmcache/v1/distributed/key_codec.py:17-40](), [docs/design/v1/cache-identity.md:1-28]()

---

## Key Codecs and Object Keys
Distributed L2 adapters rely on canonical reversible string names for storage objects. `lmcache.v1.distributed.key_codec` and raw-block key helpers implement storage key serialization and deserialization [lmcache/v1/distributed/key_codec.py:1-142](), [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:1-82]().

### Persistent Naming Templates
Persistent L2 names follow structured templates incorporating model name, KV rank, group ID, chunk hash, salt, and versioned tags tokens [docs/design/v1/cache-identity.md:7-12]().
- Untagged: `<model>@<rank>@<group>@<hash>[@<salt>]` [docs/design/v1/cache-identity.md:10]()
- Tagged: `<model>@<rank>@<group>@<hash>@<salt>@x1-<token>` [docs/design/v1/cache-identity.md:11]()

### Key Codec Functions
- `encode_storage_key(key: ObjectKey) -> str`: Produces the canonical L2 wire name [lmcache/v1/distributed/key_codec.py:43-46]().
- `decode_storage_key(encoded: str) -> ObjectKey`: Recovers an `ObjectKey` from a legacy or tagged storage name [lmcache/v1/distributed/key_codec.py:104-114]().
- `object_key_to_string(key: ObjectKey) -> str` and `decode_object_key(encoded: str) -> ObjectKey`: Handle raw-block reversible key shapes [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:24-53]().
- `encode_object_key(key: ObjectKey) -> RawBlockKeySpec`: Produces encoded keys and deterministic 64-bit slot identities (`object_key_slot_identity`) for durable L2 backends [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:56-82]().

Sources: [lmcache/v1/distributed/key_codec.py:43-142](), [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:1-82](), [docs/design/v1/cache-identity.md:7-21]()

---

# Page: MP HTTP API and Frontend Dashboard

# MP HTTP API and Frontend Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/lazy-offload.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/lazy-offload.sh)
- [.claude/skills/lmcache-p2p-diagnose/references/decision-tree.md](.claude/skills/lmcache-p2p-diagnose/references/decision-tree.md)
- [.claude/skills/lmcache-p2p-test/references/metrics.md](.claude/skills/lmcache-p2p-test/references/metrics.md)
- [.github/scripts/run-cpu-e2e-validation.sh](.github/scripts/run-cpu-e2e-validation.sh)
- [docs/source/mp/frontend_dashboard.rst](docs/source/mp/frontend_dashboard.rst)
- [docs/source/mp/http_api.rst](docs/source/mp/http_api.rst)
- [lmcache/lmcache_frontend/app.py](lmcache/lmcache_frontend/app.py)
- [lmcache/lmcache_frontend/static/index.html](lmcache/lmcache_frontend/static/index.html)
- [lmcache/lmcache_frontend/static/js/app.js](lmcache/lmcache_frontend/static/js/app.js)
- [lmcache/v1/multiprocess/http_apis/cache_api.py](lmcache/v1/multiprocess/http_apis/cache_api.py)
- [lmcache/v1/multiprocess/http_apis/common/metrics_api.py](lmcache/v1/multiprocess/http_apis/common/metrics_api.py)
- [lmcache/v1/multiprocess/http_apis/schemas.py](lmcache/v1/multiprocess/http_apis/schemas.py)
- [tests/lmcache_frontend/dashboard_test_utils.cjs](tests/lmcache_frontend/dashboard_test_utils.cjs)
- [tests/lmcache_frontend/test_javascript.py](tests/lmcache_frontend/test_javascript.py)
- [tests/lmcache_frontend/test_node_management.cjs](tests/lmcache_frontend/test_node_management.cjs)
- [tests/lmcache_frontend/test_uds_allowlist.py](tests/lmcache_frontend/test_uds_allowlist.py)

</details>



## Purpose and Scope

This page documents the FastAPI HTTP frontend exposed by the `lmcache server` command in LMCache Multi-Process (MP) mode [docs/source/mp/index.rst:54-56](). This frontend provides an administrative, diagnostic, and cache-management API for monitoring and controlling the LMCache MP server, which is the standalone caching service used by vLLM, SGLang, TensorRT-LLM, and ATOM to manage KV caches across processes. 

Additionally, this page covers authentication (`HTTPBearerAuthenticationMiddleware`), the Python Software Development Kit (`LMCacheSDKContext`) for remote tensor access, runtime plugin execution via `MPRuntimePluginLauncher`, and the LMCache Frontend Dashboard web UI (`lmcache.lmcache_frontend.app`) for fleet-wide monitoring and management [docs/source/mp/frontend_dashboard.rst:4-66]().

Sources: `[docs/source/mp/index.rst:53-61]`, `[docs/source/cli/server.rst:4-41]`, `[docs/source/mp/frontend_dashboard.rst:4-66]()`

---

## System Architecture and Route Discovery

The LMCache HTTP server is implemented as a FastAPI application in `lmcache/v1/multiprocess/http_server.py` that wraps around core multiprocess cache components. Routes are assembled dynamically via `HTTPAPIRegistry` [tests/v1/multiprocess/test_http_api_registry.py:172-182]() from multiple modular sources:
1. **MP-native API routes**: Modules named `*_api.py` under `lmcache/v1/multiprocess/http_apis/` (such as `cache_api.py`, `info_api.py`, `config_api.py`, `quota_api.py`, `reconfigure_api.py`) exposing a module-level `router` (`fastapi.APIRouter`) [lmcache/v1/multiprocess/http_apis/cache_api.py:46-46]().
2. **Shared common routes**: Aggregated from common internal APIs, forwarding diagnostics like `/env`, `/loglevel`, `/metrics`, and `/run_script` [tests/v1/multiprocess/http_apis/test_common_api.py:31-62]().
3. **Re-exported version routes**: From `info_api.py`, exposing system version telemetry.

### Architecture Diagram

Title: "MP HTTP Server Route Discovery and Component Architecture"

```mermaid
graph TD
    Client["Client/Dashboard"] -->|"HTTP"| FastAPIApp["FastAPI app in http_server.py"]
    FastAPIApp --> Registry["HTTPAPIRegistry in http_api_registry.py"]
    Registry --> NativeRoutes["APIRouter in cache_api.py & info_api.py"]
    Registry --> CommonRoutes["APIRouter in common_api.py"]
    
    FastAPIApp --> Lifespan["lifespan in http_server.py"]
    Lifespan --> RunCacheServer["run_cache_server in server.py"]
    RunCacheServer --> MPCacheServer["MPCacheServer in server.py"]
    MPCacheServer --> StorageMgr["StorageManager in storage_manager.py"]
    
    FastAPIApp -.-> PluginLauncher["MPRuntimePluginLauncher in mp_runtime_plugin_launcher.py"]
```

Sources: `[tests/v1/multiprocess/test_http_api_registry.py:22-26]`, `[lmcache/v1/multiprocess/http_apis/cache_api.py:46-48]`, `[tests/v1/multiprocess/http_apis/test_common_api.py:31-62]()`

---

## HTTP API Endpoints and Operational Surface

The HTTP API provides endpoints for liveness, inspection, cache management, prefetch operations, diagnostics, and quota management [docs/source/mp/http_api.rst:106-122]().

### Core Endpoint Summary

| Endpoint | Method | Purpose | Source Module / Implementation |
| :--- | :--- | :--- | :--- |
| `/` | GET | Static liveness ping (does not touch engine). | `lmcache/v1/multiprocess/http_apis/info_api.py` |
| `/healthcheck` | GET | Liveness/readiness probe; returns `503` until engine is initialized. | `lmcache/v1/multiprocess/http_apis/info_api.py` |
| `/status` | GET | Detailed engine snapshot (L1, L2, registered contexts, sessions). | `lmcache/v1/multiprocess/http_apis/status_api.py` |
| `/config` | GET | Dump merged server configuration objects. | `lmcache/v1/multiprocess/http_apis/config_api.py` |
| `/config/adapters` | GET | Enumerate live cache adapters. | `lmcache/v1/multiprocess/http_apis/config_api.py` |
| `/cache/objects` | GET/DELETE | Paginate or delete resident objects in L1 or L2 tiers [docs/source/mp/http_api.rst:180-186](). | `lmcache/v1/multiprocess/http_apis/cache_api.py` |
| `/cache/prefetches` | POST/GET | Submit and poll warm L1 token sequence preloads from L2 [docs/source/mp/http_api.rst:186-186](). | `lmcache/v1/multiprocess/http_apis/cache_api.py` |
| `/cache/clear` | POST | Force-clear or safe-clear a tier's resident cache [docs/source/mp/http_api.rst:114-122](). | `lmcache/v1/multiprocess/http_apis/cache_api.py` |
| `/metrics` | GET | Provide Prometheus metrics data [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-17](). | `lmcache/v1/multiprocess/http_apis/common/metrics_api.py` |
| `/quota` | GET/PUT/DELETE | Manage `cache_salt` quotas and live usage. | `lmcache/v1/multiprocess/http_apis/quota_api.py` |
| `/reconfigure/{backend}/l2/*` | GET/POST | Runtime-manageable L2 adapters and operations. | `lmcache/v1/multiprocess/http_apis/reconfigure_api.py` |
| `/run_script` | POST | Execute uploaded Python script in-process (disabled by default) [tests/v1/multiprocess/http_apis/test_common_api.py:7-12](). | `lmcache/v1/internal_api_server/common/run_script_api.py` |

Sources: `[docs/source/mp/http_api.rst:124-186]`, `[lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-17]`, `[tests/v1/multiprocess/http_apis/test_common_api.py:7-12]()`

---

## Authentication and Security

HTTP endpoints can be protected via `HTTPBearerAuthenticationMiddleware` and `APIKeyVerifier` [lmcache/lmcache_frontend/app.py:21-30](). 

- **Bearer Authorization**: Clients send credentials using the standard `Authorization: Bearer <key>` header or `X-LMCache-API-Key: <key>` header [docs/source/mp/http_api.rst:85-91]().
- **Frontend-Backend Bridge Security**: When the LMCache Frontend Dashboard proxies requests to backend nodes, it forwards bearer tokens via `_authorization_headers` [lmcache/lmcache_frontend/app.py:40-44]() loaded via `_load_backend_authorization` [lmcache/lmcache_frontend/app.py:47-70]().
- **Unix Domain Socket Allowlist & SSRF Protection**: The frontend proxy validates socket paths through `_socket_allowed` [lmcache/lmcache_frontend/app.py:188-195]() and `_NodeRegistry.is_allowed` [lmcache/lmcache_frontend/app.py:126-132]() to prevent Server-Side Request Forgery against unconfigured endpoints [tests/lmcache_frontend/test_uds_allowlist.py:83-101]().
- **Script Execution Guard**: The `/run_script` endpoint is strictly disabled by default and requires `run_script_api_enabled=True` along with valid app state configuration [tests/v1/multiprocess/http_apis/test_common_api.py:7-12]().

Sources: `[docs/source/mp/http_api.rst:85-91]`, `[lmcache/lmcache_frontend/app.py:21-195]`, `[tests/lmcache_frontend/test_uds_allowlist.py:83-101]`, `[tests/v1/multiprocess/http_apis/test_common_api.py:7-12]()`

---

## SDK Integration (`LMCacheSDKContext`)

Clients outside vLLM or SGLang (such as standalone evaluation harnesses or offline inference scripts) interact with the LMCache MP server using `LMCacheSDKContext` [lmcache/sdk/context.py:51-62]().

- **Initialization**: Connects to the multiprocess request endpoint via `RequestClientFactory.create()` and fetches configuration and layout metadata from `/config` and `/status` HTTP endpoints [lmcache/sdk/context.py:87-121]().
- **Cache Operations**: Stores and retrieves tensor objects mapped to `IPCCacheServerKey` structures using zero-copy or shared memory transports.

Sources: `[lmcache/sdk/context.py:51-135]()`

---

## Runtime Plugins and Frontend Dashboard

The **LMCache Frontend Dashboard** (`lmcache.lmcache_frontend.app`) provides a web interface and reverse proxy to monitor and manage a fleet of LMCache MP servers [docs/source/mp/frontend_dashboard.rst:4-43]().

### Component Architecture

- **`lmcache.lmcache_frontend.app`**: FastAPI application serving the web UI and reverse-proxy routing to registered nodes [docs/source/mp/frontend_dashboard.rst:53-56]().
- **`lmcache_mp_frontend_plugin`**: Runtime plugin subprocess launched by `MPRuntimePluginLauncher` that runs `HeartbeatService` to register the MP server with a discovery service [docs/source/mp/frontend_dashboard.rst:57-60]().
- **`lmcache.tools.simple_discover_service`**: Reference Flask discovery service accepting heartbeats at `/lmcache_heartbeat` and exposing node status via `/lmcache_infos` [docs/source/mp/frontend_dashboard.rst:61-65]().

### Dashboard and Plugin Flow Diagram

Title: "Frontend Dashboard, Discovery Service, and Plugin Subprocess Lifecycle"

```mermaid
sequenceDiagram
    participant MPServer as "LMCache MP Server (server.py)"
    participant Launcher as "MPRuntimePluginLauncher (mp_runtime_plugin_launcher.py)"
    participant Plugin as "HeartbeatService in lmcache_mp_frontend_plugin.py"
    participant Discovery as "simple_discover_service (simple_discover_service.py)"
    participant Dashboard as "Frontend Dashboard (app.py)"

    MPServer->>Launcher: "Spawn plugin subprocess"
    Launcher->>Plugin: "Execute heartbeat loop"
    Plugin->>Discovery: "HTTP GET /lmcache_heartbeat"
    Dashboard->>Discovery: "HTTP GET /lmcache_infos"
    Dashboard->>MPServer: "Proxy HTTP API calls (e.g. /cache/objects)"
```

Sources: `[docs/source/mp/frontend_dashboard.rst:4-66]`, `[lmcache/lmcache_frontend/app.py:105-161]()`

---

## Summary

The LMCache MP HTTP API and Frontend Dashboard provide a robust control plane for distributed KV cache management. Through modular route discovery in `HTTPAPIRegistry`, secure authentication middleware, client SDK support (`LMCacheSDKContext`), and runtime plugins (`MPRuntimePluginLauncher`), operators can seamlessly monitor, inspect, and manage LMCache instances across clusters.

Sources: `[docs/source/mp/index.rst:53-61]`, `[docs/source/mp/frontend_dashboard.rst:4-66]`, `[lmcache/sdk/context.py:51-135]`, `[tests/v1/multiprocess/test_http_api_registry.py:172-182]()`

---

# Page: Integration with Serving Engines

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

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_rocm_torch210_wheel.sh](.github/scripts/build_rocm_torch210_wheel.sh)
- [csrc/engine_kv_format.h](csrc/engine_kv_format.h)
- [docs/design/cli/commands/describe.md](docs/design/cli/commands/describe.md)
- [docs/design/v1/gpu_connector/layout-invariant.md](docs/design/v1/gpu_connector/layout-invariant.md)
- [docs/design/v1/multiprocess/raw_cuda_ipc.md](docs/design/v1/multiprocess/raw_cuda_ipc.md)
- [docs/source/cli/bench.rst](docs/source/cli/bench.rst)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/utils.py](lmcache/integration/vllm/utils.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the vLLM V1 integration architecture within LMCache. LMCache plugs into vLLM by implementing vLLM's KV transfer interface (`KVConnectorBase_V1`) [lmcache/integration/vllm/lmcache_mp_connector.py:17-21]() via `LMCacheMPConnector` [lmcache/integration/vllm/lmcache_mp_connector.py:46-46]() and companion adapters (`LMCacheMPSchedulerAdapter` and `LMCacheMPWorkerAdapter`) [lmcache/integration/vllm/vllm_multi_process_adapter.py:100-101](). 

As a parent page, this document outlines the core integration patterns, request lifecycles, and component interactions, while delegating deep technical specifics to its child pages:
- [LMCacheMPConnector and Adapters](#3.1.1) — Detailed registration, load/save hooks, parallel strategies (TP/PP/DCP), and sleep mode handling.
- [Lookup, Metadata and Request Tracking](#3.1.2) — `mp_lookup_state`, APC-covered lookups, `ReqMeta`, LoRA/multimodal cache keys, and non-blocking lookup semantics.
- [Lazy Offload](#3.1.3) — Lazy offload manager, request registry, FIFO/eviction policies, and block pool interactions.
- [Hybrid KV Cache Groups and Layer Groups](#3.1.4) — `kv_cache_groups`, group edits, hybrid/Mamba unified view layouts, and disaggregated prefill (DCP) support.

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:17-46](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:100-101]()

---

## Architecture and Code Entity Mapping

The integration architecture establishes a clear separation of concerns between vLLM's scheduling/worker loops and LMCache's multiprocess server daemon. The `LMCacheMPConnector` acts as the primary entry point invoked by vLLM runtime hooks, delegating scheduling operations to `LMCacheMPSchedulerAdapter` and tensor/GPU memory transfers to `LMCacheMPWorkerAdapter` [lmcache/integration/vllm/lmcache_mp_connector.py:46-46](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:100-101]().

Title: "vLLM Integration Component Architecture"
```mermaid
graph TB
    subgraph "vLLM Runtime Space"
        Scheduler["vllm.v1.core.sched.Scheduler"] -->|"calls connector hooks"| Connector["LMCacheMPConnector"]
        Worker["vllm.v1.worker.Worker"] -->|"invokes transfer/events"| Connector
    end

    subgraph "LMCache Integration Layer"
        Connector -->|"delegates schedule ops"| SchedAdapter["LMCacheMPSchedulerAdapter"]
        Connector -->|"delegates worker ops"| WorkAdapter["LMCacheMPWorkerAdapter"]
        SchedAdapter -->|"RPC via RequestClient"| Client["RequestClient"]
    end

    subgraph "LMCache Multiprocess Daemon"
        Client -->|"ZMQ / gRPC / IPC"| Server["MPCacheServer"]
        WorkAdapter -->|"zero-copy transfer"| TransferCtx["TransferContext"]
    end
```
Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46-46](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:60-101]()

Title: "vLLM Request Lifecycle and Code Entity Mapping"
```mermaid
graph LR
    subgraph "Request Phase"
        Init[""New Request Arrival""] --> Lookup[""Prefix Lookup""]
        Lookup --> Alloc[""Block Allocation""]
        Alloc --> Trans[""KV Transfer / Storage""]
    end

    subgraph "Code Entities"
        Init --> Tracker["LMCacheMPRequestTracker"]
        Lookup --> SchedAdapter["LMCacheMPSchedulerAdapter"]
        Alloc --> State["LMCacheMPRequestState"]
        Trans --> WorkAdapter["LMCacheMPWorkerAdapter"]
    end
```
Sources: [lmcache/integration/vllm/lmcache_mp_metadata.py:37-121](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:100-101]()

---

## Core Sub-Topics Overview

### 1. LMCacheMPConnector and Adapters

The `LMCacheMPConnector` implements the vLLM V1 connector protocol, orchestrating metadata exchange, worker-side cache registration, and asynchronous KV store/retrieve executions. It coordinates closely with `LMCacheMPSchedulerAdapter` for decision-making during request scheduling and `LMCacheMPWorkerAdapter` for physical memory layout management.

For details on registration hooks, parallel strategies (Tensor Parallelism, Pipeline Parallelism, Disaggregated Caching), and engine sleep mode state machines, see [LMCacheMPConnector and Adapters](#3.1.1).

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46-46](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:100-101]()

### 2. Lookup, Metadata and Request Tracking

Request-scoped configurations (`kv_transfer_params`) are captured and forwarded across the IPC boundary to configure caching behaviors, time-to-live policies, and namespace tagging. The integration tracks lookup states via `mp_lookup_state`, handles automatic prefix caching (APC) ranges, and derives unique cache keys for LoRA adapters and multimodal inputs.

For details on request tracking objects, non-blocking lookup flows, and metadata structures, see [Lookup, Metadata and Request Tracking](#3.1.2).

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:75-81](), [lmcache/integration/vllm/lmcache_mp_metadata.py:53-121]()

### 3. Lazy Offload

To optimize memory pressure and avoid blocking the engine's critical execution path, LMCache provides a lazy offload framework. The `LazyOffloadManager` maintains a registry of active requests and manages asynchronous offloading using FIFO or eviction-aware policies, coordinating directly with vLLM's block pool allocation lifecycle.

For details on the offload state machine, request registries, and eviction interactions, see [Lazy Offload](#3.1.3).

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:74-74](), [tests/v1/test_mp_connector_kv_roles.py:175-185]()

### 4. Hybrid KV Cache Groups and Layer Groups

Modern LLM architectures—such as hybrid attention models, Mamba/MLA layers, and disaggregated prefill/decode setups—require partition-aware block layouts. LMCache handles these via `kv_cache_groups`, group edit validations (`apply_kv_cache_group_edits`), and unified view layouts.

For details on layer grouping, hybrid attention support, and DCP group views, see [Hybrid KV Cache Groups and Layer Groups](#3.1.4).

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:63-73]()

---

## Next Steps

Explore the child pages linked above for granular code references, class definitions, and implementation workflows.

---

# Page: LMCacheMPConnector and Adapters

# LMCacheMPConnector and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

This page provides full technical detail on the multi-process (MP) integration architecture between vLLM v1 and LMCache. Specifically, it covers `LMCacheMPConnector`, `LMCacheMPSchedulerAdapter`, and `LMCacheMPWorkerAdapter`, explaining how they handle KV cache registration, asynchronous load and save hooks, parallel execution strategies (Tensor Parallelism, Pipeline Parallelism, and distributed cache partitioning), and lifecycle sleep/wake-up modes [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [tests/v1/test_vllm_mp_adapter.py:27-28]().

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [tests/v1/test_vllm_mp_adapter.py:27-28]()

---

## Core Components and Architecture

In multi-process mode, vLLM isolates the engine serving logic from storage/caching operations. The integration relies on a triad of classes:
1. `LMCacheMPConnector`: Implements vLLM v1's `KVConnectorBase_V1` interface, bridging scheduler decisions and worker-side data movement [lmcache/integration/vllm/lmcache_mp_connector.py:20-46]().
2. `LMCacheMPSchedulerAdapter`: Manages remote IPC/MQ communication with the multiprocess cache server for cache lookups, token hashing, and matching state updates [lmcache/integration/vllm/vllm_multi_process_adapter.py:27]().
3. `LMCacheMPWorkerAdapter`: Handles GPU tensor memory management, IPC handle exports/imports, and asynchronous offload/prefetch transfers [lmcache/integration/vllm/vllm_multi_process_adapter.py:28]().

Title: "CodeEntityMappingForMPAdapters"

```mermaid
graph TB
    subgraph "vLLM Engine Space"
        Connector["LMCacheMPConnector\n[lmcache/integration/vllm/lmcache_mp_connector.py]"]
    end
    
    subgraph "Adapter Layer"
        SchedAdapter["LMCacheMPSchedulerAdapter\n[lmcache/integration/vllm/vllm_multi_process_adapter.py]"]
        WorkerAdapter["LMCacheMPWorkerAdapter\n[lmcache/integration/vllm/vllm_multi_process_adapter.py]"]
    end
    
    subgraph "Server Space"
        Server["MPCacheServer\n[lmcache/v1/multiprocess/engine_context.py]"]
    end
    
    Connector -->|"delegates scheduler tasks"| SchedAdapter
    Connector -->|"delegates worker tasks"| WorkerAdapter
    SchedAdapter -->|"ZMQ / gRPC RequestClient"| Server
    WorkerAdapter -->|"TransferContext / IPC"| Server
```

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:27-28]()

---

## KV Cache Registration and IPC Strategy

Before handling inference requests, workers register their physical GPU KV cache memory blocks with the LMCache MP server. `LMCacheMPWorkerAdapter` inspects device capabilities, allocation policies (such as `use_vmm_api` or `isolated_ipc`), and sets up IPC channels.

Title: "KVRegisterDataFlow"

```mermaid
sequenceDiagram
    participant Worker as "vLLMWorker\n[vllm.v1.worker.worker]"
    participant WAdapter as "LMCacheMPWorkerAdapter\n[vllm_multi_process_adapter.py]"
    participant TransCtx as "TransferContext\n[lmcache.v1.client.worker_transfer]"
    participant Server as "MPCacheServer\n[lmcache/v1/multiprocess]"

    Worker->>WAdapter: "register_kv_caches(kv_caches)"
    WAdapter->>TransCtx: "create_transfer_context(tensors)"
    Note over WAdapter,TransCtx: "Exports CUDA IPC or VMM fds"
    TransCtx->>Server: "REGISTER_KV_CACHE (IPC Handles)"
    Server-->>TransCtx: "Registration Acknowledged"
    TransCtx-->>WAdapter: "Ready for Store/Retrieve"
```

Depending on whether `use_vmm_api` or `isolated_ipc` is enabled, the adapters use either legacy CUDA IPC, raw CUDA IPC wrappers, or `VmmCudaIPCWrapper` to securely share memory descriptors across process boundaries without violating container isolation constraints [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:89-98]().

Sources: [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:89-98]()

---

## Asynchronous Load and Save Hooks

`LMCacheMPConnector` implements asynchronous load and save hooks that run concurrently with model execution. 

- **Load Hook (`start_load_kv`)**: When the scheduler identifies a prefix cache hit, `LMCacheMPConnector` triggers retrieval tasks. The request tracker records asynchronous futures via `LMCacheMPSchedulerAdapter` and `LMCacheMPWorkerAdapter` [lmcache/integration/vllm/lmcache_mp_metadata.py:36-71]().
- **Save Hook (`save_kv_layer`)**: As attention layers execute during prefill or decode, worker outputs are queued for offloading. `LMCacheMPWorkerAdapter` submits store requests through its active `TransferContext`, pushing blocks to the multiprocess cache server asynchronously [tests/v1/test_vllm_mp_adapter.py:178-186]().

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:46](), [tests/v1/test_vllm_mp_adapter.py:178-186]()

---

## Parallel Strategies: TP, PP, and DCP Support

The `ParallelStrategy` dataclass configures how adapter workers coordinate across Tensor Parallelism (`tp_size`), Pipeline Parallelism (`pp_size`), and Distributed Cache Partitioning (`dcp`) [tests/v1/test_vllm_mp_adapter.py:30,76-96]().

| Parallel Parameter | Code Representation | Role in MP Adapters |
|--------------------|---------------------|---------------------|
| Tensor Parallelism | `tp_size` in `ParallelStrategy` | Groups workers sharing local tensor slices for collective chunk hashing and uniform metadata lookup [tests/v1/test_vllm_mp_adapter.py:76-96](). |
| Pipeline Parallelism | `pp_size` in `ParallelStrategy` | Segments model layers across stages; adapters route layer-specific store/retrieve hooks to the appropriate pipeline rank. |
| Distributed Checkpointing | `_DCP_LAYOUT_NAMESPACE` / layout hints | Manages sharded KV geometry layout matching across instances [lmcache/integration/vllm/lmcache_mp_connector.py:134](). |

Sources: [lmcache/integration/vllm/lmcache_mp_connector.py:134](), [tests/v1/test_vllm_mp_adapter.py:30,76-96]()

---

## Sleep Mode and KV Cache Memory Release

vLLM supports sleep and memory release states (`/sleep`, `/release_kv_cache_memory`) where physical GPU memory is unmapped and reclaimed without restarting the process. `LMCacheMPConnector` exposes `unregister_kv_caches()` and `restore_kv_caches()` to safely manage these transitions [docs/design/integration/vllm/mp_sleep_mode.md:1-10]().

Title: "SleepModeLifecycleFlow"

```mermaid
sequenceDiagram
    participant Engine as "vLLM Engine\n[vllm.v1.worker.worker]"
    participant Connector as "LMCacheMPConnector\n[lmcache_mp_connector.py]"
    participant WorkerAdapter as "LMCacheMPWorkerAdapter\n[vllm_multi_process_adapter.py]"
    participant Server as "MPCacheServer\n[lmcache/v1/multiprocess]"

    Engine->>Connector: "unregister_kv_caches()"
    Connector->>WorkerAdapter: "unregister()"
    Note over WorkerAdapter: "Wait for in-flight store/retrieve futures"
    WorkerAdapter->>Server: "UNREGISTER_KV_CACHE"
    Server-->>WorkerAdapter: "Imports Closed & Released"
    Note over Engine: "Physical memory freed / unmapped"
    
    Engine->>Connector: "restore_kv_caches()"
    Connector->>WorkerAdapter: "restore()"
    WorkerAdapter->>Server: "REGISTER_KV_CACHE (New Chunks)"
    Server-->>WorkerAdapter: "New Memory Mapped & Imported"
```

During sleep unregistration, the adapter waits for active asynchronous transfer futures to complete up to `mq_timeout`, detaches the transfer context, and informs the server to close its cross-process memory imports [docs/design/integration/vllm/mp_sleep_mode.md:30-48](). Upon waking, new physical chunks are wrapped and re-registered [docs/design/integration/vllm/mp_sleep_mode.md:40-48]().

Sources: [docs/design/integration/vllm/mp_sleep_mode.md:1-48]()

---

# Page: Lookup, Metadata and Request Tracking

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

# Page: Lazy Offload

# Lazy Offload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_mp_connector.py](tests/v1/lazy_offload/test_mp_connector.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_mp_connector_unfull_chunk.py](tests/v1/test_mp_connector_unfull_chunk.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

This page documents the lazy offload subsystem in LMCache’s vLLM V1 multiprocess integration layer (`lmcache/integration/vllm/lazy_offload_manager.py`, `lmcache/integration/vllm/lazy_offload_state.py`, and `lmcache/integration/vllm/lazy_offload_policy/`) [tests/v1/lazy_offload/test_mp_connector.py:24-27](). Lazy offload decouples the creation of KV cache store operations from their actual execution, buffering candidate stores and deferring them based on scheduling pressure, memory availability, or eviction urgency.

Specifically, this page covers:
- **Lazy Offload Manager**: `LazyOffloadManager` and `LazyOffloadActions` governing lifecycle event translation and block pin ownership [tests/v1/lazy_offload/test_mp_connector.py:24-27]().
- **Request Registry**: `LazyOffloadRequestRegistry` managing request states, preemption resets, and orphaned batches [tests/v1/lazy_offload/test_request_registry.py:15]() [tests/v1/lazy_offload/test_request_registry.py:46-56]().
- **Offload Policies**: `FIFOOffloadPolicy` and `EvictionAwareStoreQueue` algorithms determining when to drain buffered stores [tests/v1/lazy_offload/test_policy_selection.py:21-25]() [tests/v1/lazy_offload/test_fifo_policy.py:19]().
- **Block Pool Interaction**: GPU block reference counting, hash snapshotting, and worker-adapter store-completion receipts [tests/v1/lazy_offload/block_pool_fake.py:28-150]() [tests/v1/lazy_offload/test_worker_adapter.py:2-9]().

Sources: [tests/v1/lazy_offload/test_mp_connector.py:24-27](), [tests/v1/lazy_offload/test_request_registry.py:15](), [tests/v1/lazy_offload/test_policy_selection.py:21-25](), [tests/v1/lazy_offload/test_fifo_policy.py:19](), [tests/v1/lazy_offload/block_pool_fake.py:28-150](), [tests/v1/lazy_offload/test_worker_adapter.py:2-9]()

---

## Lazy Offload Manager Architecture

The `LazyOffloadManager` acts as the primary coordinator between `LMCacheMPConnector` and the underlying offload policies [tests/v1/lazy_offload/test_mp_connector.py:4-8]() [tests/v1/lazy_offload/test_offload_manager.py:23-26](). It receives scheduler steps, tracks store candidates, and returns `LazyOffloadActions` specifying which stores to submit and which sessions can be torn down [tests/v1/lazy_offload/test_mp_connector.py:56-60]() [tests/v1/lazy_offload/test_offload_manager.py:168-195]().

### Diagram: Manager and Connector Code Mapping

```mermaid
graph TB
    subgraph "ConnectorSpace"
    LMCacheMPConnector["LMCacheMPConnector"]
    LMCacheMPWorkerAdapter["LMCacheMPWorkerAdapter"]
    end
    
    subgraph "ManagerSpace"
    LazyOffloadManager["LazyOffloadManager"]
    LazyOffloadRequestRegistry["LazyOffloadRequestRegistry"]
    end
    
    subgraph "PolicySpace"
    EvictionAwareStoreQueue["EvictionAwareStoreQueue"]
    FIFOOffloadPolicy["FIFOOffloadPolicy"]
    end
    
    LMCacheMPConnector -->|"invokes lifecycle hooks"| LazyOffloadManager
    LazyOffloadManager -->|"queries/updates"| LazyOffloadRequestRegistry
    LazyOffloadManager -->|"delegates to policy"| EvictionAwareStoreQueue
    LazyOffloadManager -->|"or delegates to"| FIFOOffloadPolicy
    LMCacheMPWorkerAdapter -->|"reports store completion receipts"| LMCacheMPConnector
```

*Figure: Architectural mapping between `LMCacheMPConnector`, `LazyOffloadManager`, `LazyOffloadRequestRegistry`, and policy implementations (`EvictionAwareStoreQueue`, `FIFOOffloadPolicy`).*

Sources: [tests/v1/lazy_offload/test_mp_connector.py:24-31](), [tests/v1/lazy_offload/test_offload_manager.py:23-26](), [tests/v1/lazy_offload/test_policy_selection.py:21-25](), [tests/v1/lazy_offload/test_fifo_policy.py:19]()

---

## Request Registry and Lifecycle State Machine

`LazyOffloadRequestRegistry` handles the tracking of request states, ensuring that active batches, preemptions, and ID reuses do not leak GPU block pins or orphan outstanding store work [tests/v1/lazy_offload/test_request_registry.py:4-9]().

### Request Registry States & Handlers
- **Arrival (`arrive`)**: Opens an active slot for a request ID with no in-flight stores [tests/v1/lazy_offload/test_request_registry.py:18-24]().
- **Batch Registration (`register_batch`)**: Associates a set of block IDs with an in-flight store operation [tests/v1/lazy_offload/test_request_registry.py:36-44]().
- **Reset (`reset`)**: Triggered on preemption. Detaches the current in-flight batch from the active generation without dropping block pins (`in_flight_is_orphaned`) [tests/v1/lazy_offload/test_request_registry.py:46-56]().
- **Completion (`complete_batch`)**: Finalizes an in-flight batch and returns its block identifiers and orphan status [tests/v1/lazy_offload/test_request_registry.py:68-70]().

Sources: [tests/v1/lazy_offload/test_request_registry.py:4-9](), [tests/v1/lazy_offload/test_request_registry.py:18-70]()

---

## Offload Policies: FIFO and Eviction-Aware

Two primary offload policies are supported via `create_offload_policy`: `FIFOOffloadPolicy` and `EvictionAwareStoreQueue` [tests/v1/lazy_offload/test_policy_selection.py:31-39]().

### FIFO Offload Policy
`FIFOOffloadPolicy` buffers store operations by request and releases whole requests in admission order once a configurable threshold (`lmcache.mp.lazy_offload_threshold`) of eligible requests accumulates [tests/v1/lazy_offload/test_fifo_policy.py:2-7] [tests/v1/lazy_offload/test_fifo_policy.py:51-60](). It inspects no GPU block pool states [tests/v1/lazy_offload/test_fifo_policy.py:2-7]().

### Eviction-Aware Offload Policy
`EvictionAwareStoreQueue` inspects vLLM's GPU block pool free queue (modeled by `FakeBlockPool` in tests) [tests/v1/lazy_offload/block_pool_fake.py:46-62] [tests/v1/lazy_offload/test_eviction_aware_policy.py:2-8](). It tracks the eviction rank of cached blocks and prioritizes offloading stores whose underlying blocks are nearing eviction, preventing cache loss while minimizing redundant memory copies [tests/v1/lazy_offload/test_eviction_aware_policy.py:21-32]().

Sources: [tests/v1/lazy_offload/test_policy_selection.py:31-39](), [tests/v1/lazy_offload/test_fifo_policy.py:2-60](), [tests/v1/lazy_offload/block_pool_fake.py:46-62](), [tests/v1/lazy_offload/test_eviction_aware_policy.py:2-32]()

---

## Interaction with vLLM Block Pool and Worker Adapters

Lazy offload maintains tight integration with vLLM's `BlockPool` to manage GPU memory pinning and ensure correct synchronization across tensor-parallel (TP) workers [tests/v1/lazy_offload/test_worker_adapter.py:2-9]().

### Store-Receipt Contract
The scheduler unpins a drained batch's GPU blocks only after receiving one store-completion receipt per worker rank [tests/v1/lazy_offload/test_worker_adapter.py:2-9](). Non-writer ranks (e.g., in MLA with TP > 1) and unhealthy workers immediately generate synthetic receipts to prevent permanent block leaks and hanging scheduling loops [tests/v1/lazy_offload/test_worker_adapter.py:86-116]().

Sources: [tests/v1/lazy_offload/test_worker_adapter.py:2-116]()

# End of 3.1.3 Lazy Offload

---

# Page: Hybrid KV Cache Groups and Layer Groups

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

# Page: SGLang Integration

# SGLang Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_harness/setup-env.sh](.buildkite/k3_harness/setup-env.sh)
- [.buildkite/k3_harness/setup-lmcache-only-env.sh](.buildkite/k3_harness/setup-lmcache-only-env.sh)
- [.buildkite/k3_harness/setup-sglang-env.sh](.buildkite/k3_harness/setup-sglang-env.sh)
- [.buildkite/k3_tests/amd/rocm10-mp-stress-container.sh](.buildkite/k3_tests/amd/rocm10-mp-stress-container.sh)
- [.buildkite/k3_tests/unit/run.sh](.buildkite/k3_tests/unit/run.sh)
- [.buildkite/scripts/amd-vllm-bench-container.sh](.buildkite/scripts/amd-vllm-bench-container.sh)
- [.github/scripts/install_lmcache_cpu.sh](.github/scripts/install_lmcache_cpu.sh)
- [docs/design/integration/sglang/lmcache-unified-radix-cache.md](docs/design/integration/sglang/lmcache-unified-radix-cache.md)
- [docs/design/v1/multiprocess/kv_event_subscriber.md](docs/design/v1/multiprocess/kv_event_subscriber.md)
- [docs/design/v1/multiprocess/worker_liveness.md](docs/design/v1/multiprocess/worker_liveness.md)
- [docs/source/mp/index.rst](docs/source/mp/index.rst)
- [lmcache/cli/commands/bench/server_bench/client.py](lmcache/cli/commands/bench/server_bench/client.py)
- [lmcache/integration/sglang/unified_lmcache_mp_connector.py](lmcache/integration/sglang/unified_lmcache_mp_connector.py)
- [lmcache/v1/client/heartbeat.py](lmcache/v1/client/heartbeat.py)
- [lmcache/v1/memory_orchestrator/_proto_gen/__init__.py](lmcache/v1/memory_orchestrator/_proto_gen/__init__.py)
- [tests/v1/test_unified_sglang_mp_connector.py](tests/v1/test_unified_sglang_mp_connector.py)

</details>



## Purpose and Scope

This page documents how LMCache integrates with the SGLang LLM serving engine via the `--enable-lmcache` flag and the unified radix cache design. It details the architecture connecting SGLang's `UnifiedRadixCache` to a standalone LMCache multiprocess (MP) server, the role of `UnifiedLMCacheMPConnector`, the KV pool adapter `SGLangUnifiedKVAdapter`, data structures like `SGLangKVComponentGroup`, and initialization and runtime data flows.

For vLLM integration, see [vLLM V1 Integration](). For the underlying engine, see [LMCache Engine V1]().

Sources: [docs/design/integration/sglang/lmcache-unified-radix-cache.md:1-23](), [lmcache/integration/sglang/unified_lmcache_mp_connector.py:1-67](), [tests/v1/test_unified_sglang_kv_adapter.py:1-30]()

---

## Overview

The SGLang integration connects SGLang's `UnifiedRadixCache` to a standalone LMCache multiprocess (MP) server. SGLang remains responsible for GPU-resident prefix metadata and GPU page allocation, while LMCache independently manages CPU and remote cache tiers. 

The integration relies on two primary cooperating components:
- SGLang's `LMCacheUnifiedRadixCache` (and its underlying adapter logic), which integrates asynchronous external lookup, retrieve, and store operations with the SGLang scheduler and radix tree.
- LMCache's `UnifiedLMCacheMPConnector` and `SGLangUnifiedKVAdapter`, which register SGLang GPU tensors, translate SGLang cache groups into LMCache groups, communicate with the MP server, and synchronize results across tensor-parallel (TP) and pipeline-parallel (PP) ranks.

| File | Role / Code Entities |
|------|----------------------|
| `lmcache/integration/sglang/unified_lmcache_mp_connector.py` | Asynchronous device-IPC connector `UnifiedLMCacheMPConnector`, tensor validation, and parallel geometry mapping [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-177]() |
| `lmcache/integration/sglang/unified_kv_adapter.py` | Component adapter `SGLangUnifiedKVAdapter` mapping unified tree components (`FULL`, `SWA`, `MAMBA`) to LMCache groups [tests/v1/test_unified_sglang_kv_adapter.py:137-164]() |
| `lmcache/integration/sglang/lmcache_mp_metadata.py` | Metadata structures `SGLangKVComponentGroup`, `LMCacheLookupOperation`, `LMCacheLoadOperation`, `LMCacheStoreOperation` [tests/v1/test_unified_sglang_mp_connector.py:13-18]() |
| `docs/design/integration/sglang/lmcache-unified-radix-cache.md` | Architectural design and ownership specifications for the unified radix cache integration [docs/design/integration/sglang/lmcache-unified-radix-cache.md:1-137]() |

Sources: [docs/design/integration/sglang/lmcache-unified-radix-cache.md:5-37](), [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-125](), [tests/v1/test_unified_sglang_kv_adapter.py:137-164]()

---

## Unified Radix Cache Design and Ownership Boundary

In SGLang deployments with LMCache enabled, the ownership of cache states is strictly divided between SGLang and LMCache:
- **SGLang-managed state**: GPU prefix metadata, GPU page allocations, and active execution memory.
- **LMCache-managed state**: CPU offload pools (L1 tier) and remote storage backends (L2 tier).

| Implementation | Local Radix Tree | SGLang-managed L2 | External Storage | GPU Population |
| --- | --- | --- | --- | --- |
| `RadixCache` | GPU prefix tree | None | None | Data is already resident |
| `UnifiedRadixCache` | GPU and host metadata | SGLang host pool | Optional L3 | L2 to L1, with per-layer overlap |
| `LMCacheUnifiedRadixCache` | SGLang GPU-resident data only | None | LMCache-managed CPU or remote tiers | LMCache MP writes through the selected transfer context |

Sources: [docs/design/integration/sglang/lmcache-unified-radix-cache.md:53-68]()

---

## Unified MP Connector and KV Adapter Classes

### Diagram: SGLang Unified Connector Code Entities (Code Entity Space Bridge)

```mermaid
classDiagram
    direction TB
    class UnifiedLMCacheMPConnector {
        +"mla_enabled": bool
        +"mla_only": bool
        +"_sglang_kv_adapter": SGLangUnifiedKVAdapter
        +_slots_to_blocks(slots) list
        +_resolve_parallel_geometry(...)
        +_resolve_kv_geometry(...)
        +_is_mla_only(mla_enabled, groups) bool
    }

    class SGLangUnifiedKVAdapter {
        +"token_to_kv_pool_allocator": Any
        +"req_to_token_pool": Any
        +"tree_components": tuple
        +"mamba_component": Any
        +"page_size": int
        +is_mla_enabled(model_config) bool
        +resolve_registered_groups() list
        +device_indices_by_group(...) list
    }

    class SGLangKVComponentGroup {
        +"name": str
        +"kv_tensors": tuple
        +"sliding_window_size": int
        +"tokens_per_block": int
        +"slots_per_block": int
        +"tensor_rows_per_block": tuple
        +"recurrent_state": bool
    }

    UnifiedLMCacheMPConnector *-- SGLangUnifiedKVAdapter : "delegates layout mapping to"
    SGLangUnifiedKVAdapter ..> SGLangKVComponentGroup : "produces"
```

Sources: [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-177](), [tests/v1/test_unified_sglang_kv_adapter.py:137-164](), [tests/v1/test_unified_sglang_mp_connector.py:13-18]()

### `UnifiedLMCacheMPConnector` Implementation Details

`UnifiedLMCacheMPConnector` acts as the asynchronous device-IPC connector bridging SGLang to the standalone LMCache MP server [lmcache/integration/sglang/unified_lmcache_mp_connector.py:64-67](). 
- During initialization, it loads engine configuration via `load_mp_client_config()` and instantiates a `RequestClient` via `RequestClientFactory.create()` [lmcache/integration/sglang/unified_lmcache_mp_connector.py:85-90]().
- It invokes `SGLangUnifiedKVAdapter` to resolve all registered KV component groups (e.g., `FULL`, `SWA`, `MAMBA`) [lmcache/integration/sglang/unified_lmcache_mp_connector.py:102-110]().
- It validates that all registered KV tensors share a single device, have a valid leading block/slot dimension (`dim >= 2`), and are contiguous [lmcache/integration/sglang/unified_lmcache_mp_connector.py:115-125]().

Sources: [lmcache/integration/sglang/unified_lmcache_mp_connector.py:85-125]()

### `SGLangUnifiedKVAdapter` Component Mapping

`SGLangUnifiedKVAdapter` bridges SGLang's unified memory pool structures with LMCache's group expectations [docs/design/integration/sglang/lmcache-unified-radix-cache.md:14-20]().
- It checks that tree components start with `ComponentType.FULL` and rejects unsupported components like `C128` [tests/v1/test_unified_sglang_kv_adapter.py:165-183]().
- `resolve_registered_groups()` inspects whether the pool is a DeepSeek-V4 pool or standard tree components, returning structured `SGLangKVComponentGroup` instances containing tensor lists, block geometries, and sliding window configurations [tests/v1/test_unified_sglang_kv_adapter.py:184-192]().
- It translates tree indices into physical address spaces via `device_indices_by_group()` [docs/design/integration/sglang/lmcache-unified-radix-cache.md:14-20]().

Sources: [docs/design/integration/sglang/lmcache-unified-radix-cache.md:14-20](), [tests/v1/test_unified_sglang_kv_adapter.py:165-192]()

---

## Initialization Sequence and `--enable-lmcache` Flow

SGLang enables LMCache using the `--enable-lmcache` and `--lmcache-config-file` flags [docs/design/integration/sglang/lmcache-unified-radix-cache.md:107-112]().

### Diagram: Initialization Flow and Code Entities (Code Entity Space Bridge)

```mermaid
sequenceDiagram
    participant CacheRegistry as "LMCacheUnifiedRadixCache"
    participant RadixCache as "UnifiedRadixCache"
    participant KVAdapter as "SGLangUnifiedKVAdapter"
    participant MPConnector as "UnifiedLMCacheMPConnector"
    participant LPServer as "RequestClient"

    CacheRegistry->>RadixCache: "Construct cache instance"
    RadixCache->>KVAdapter: "Initialize pool allocators & components"
    RadixCache->>MPConnector: "Pass GPU tensors & group metadata"
    MPConnector->>LPServer: "GET_CHUNK_SIZE()"
    MPConnector->>MPConnector: "Validate chunk & block geometry"
    MPConnector->>LPServer: "Register selected transfer context"
    LPServer-->>MPConnector: "Established IPC handle / transfer context"
    Note over MPConnector: "Heartbeat starts lazily on first lookup/retrieve/store"
```

Sources: [docs/design/integration/sglang/lmcache-unified-radix-cache.md:138-163](), [lmcache/integration/sglang/unified_lmcache_mp_connector.py:85-140]()

---

## Configuration and Deployment

SGLang configuration requires specifying the LMCache config file:
```yaml
mp_host: 127.0.0.1
mp_port: 5555
extra_config:
  lmcache.mp.mp_transfer_mode: engine_driven
```
The MP server must be started with a compatible supported transfer mode (e.g., `--supported-transfer-mode engine_driven` or `auto`). LMCache is incompatible with `--enable-hierarchical-cache` and `--enable-unified-cache-external-linker`, and requires radix caching to remain enabled in SGLang.

Sources: [docs/design/integration/sglang/lmcache-unified-radix-cache.md:110-137]()

---

# References

- `docs/design/integration/sglang/lmcache-unified-radix-cache.md`
- `lmcache/integration/sglang/unified_lmcache_mp_connector.py`
- `tests/v1/test_unified_sglang_kv_adapter.py`
- `tests/v1/test_unified_sglang_mp_connector.py`

---

# Page: TensorRT-LLM and Atom Integration

# TensorRT-LLM and Atom Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/integration/atom/multi_process_adapter.py](lmcache/integration/atom/multi_process_adapter.py)
- [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py](lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py)
- [lmcache/v1/client/worker_transfer.py](lmcache/v1/client/worker_transfer.py)
- [lmcache/v1/multiprocess/engine_context.py](lmcache/v1/multiprocess/engine_context.py)
- [lmcache/v1/multiprocess/modules/lookup.py](lmcache/v1/multiprocess/modules/lookup.py)
- [tests/v1/mp_coordinator/mp_server_harness.py](tests/v1/mp_coordinator/mp_server_harness.py)
- [tests/v1/multiprocess/test_engine_driven_multigroup.py](tests/v1/multiprocess/test_engine_driven_multigroup.py)
- [tests/v1/multiprocess/test_free_locks.py](tests/v1/multiprocess/test_free_locks.py)
- [tests/v1/multiprocess/test_native_state_alias_gpu.py](tests/v1/multiprocess/test_native_state_alias_gpu.py)
- [tests/v1/multiprocess/test_unfull_chunk.py](tests/v1/multiprocess/test_unfull_chunk.py)

</details>



## Purpose and Scope

This page documents the integration of LMCache with NVIDIA TensorRT-LLM (TRT-LLM) and the Atom inference engine using the KV Cache Connector API and multi-process adapters. It covers system architecture, implementation details for multi-process modes (`lmcache-mp`), `LMCacheMPKvConnectorScheduler` and `LMCacheMPKvConnectorWorker` for TRT-LLM, the Atom multi-process scheduler adapter (`AtomMPSchedulerAdapter`), client heartbeat wiring, cache load/save data flows, and configuration patterns [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:1-16](), [lmcache/integration/atom/multi_process_adapter.py:1-8]().

Sources: [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:1-16](), [lmcache/integration/atom/multi_process_adapter.py:1-8]()

---

## 1. TensorRT-LLM KV Cache Connector Architecture

LMCache acts as an external KV cache manager for TRT-LLM to reduce redundant KV cache computations, accelerate Time-to-First-Token (TTFT), and enable persistent, multi-instance KV cache sharing across processes. The multi-process mode (`lmcache-mp`) relies on two primary classes defined in TRT-LLM's connector configuration interface [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:1-15]():

- **`LMCacheMPKvConnectorScheduler`**: Manages lookup requests, communicates with the LMCache server daemon via ZeroMQ/gRPC through `RequestClient`, and tracks token prefixes [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:75-109]().
- **`LMCacheMPKvConnectorWorker`**: Handles worker-side operations, interfacing directly with TRT-LLM KV pools using `RawCudaIPCWrapper` to bypass standard PyTorch caching allocator restrictions since TRT-LLM allocates its pool outside PyTorch via `cudaMalloc` [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:11-15]().

### Natural Language to Code Entity Mapping: TensorRT-LLM Connector

```mermaid
graph TD
    TRTRequest["LlmRequest"] --> Sched["LMCacheMPKvConnectorScheduler"]
    Sched -->|"calls lookup()"| ReqClient["RequestClient"]
    ReqClient -->|"ZMQ transport"| Server["MPServer"]
    
    TRTWorker["TRT-LLM PyExecutor Worker"] --> Worker["LMCacheMPKvConnectorWorker"]
    Worker -->|"shares pool memory"| RawIPC["RawCudaIPCWrapper"]
    RawIPC -->|"exports IPC handle"| Server
```
Sources: [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:75-109]()

---

## 2. Atom Multi-Process Adapter (`AtomMPSchedulerAdapter`)

The Atom integration provides native client adapters for LMCache multiprocess mode (`lmcache/integration/atom/multi_process_adapter.py`) [lmcache/integration/atom/multi_process_adapter.py:1-8](). It exposes engine-neutral transport, request tracking, lookup submission, and lock cleanup.

### Scheduler-Side Lookup and State Management

`AtomMPSchedulerAdapter` manages client-side interaction with the LMCache multiprocess server for Atom workloads [lmcache/integration/atom/multi_process_adapter.py:72-84]():
- **Initialization & Chunk Validation:** Creates a request client via `RequestClientFactory.create()` [lmcache/integration/atom/multi_process_adapter.py:85](), queries the server chunk size (`_get_chunk_size`) [lmcache/integration/atom/multi_process_adapter.py:48-50](), and validates that the chunk size is divisible by the Atom block size [lmcache/integration/atom/multi_process_adapter.py:90-95]().
- **Lookup Submission (`maybe_submit_lookup_request`):** Submits lookup requests once per `request_id` for aligned token sequences using `IPCCacheServerKey` [lmcache/integration/atom/multi_process_adapter.py:110-140]().
- **Status Checking (`check_lookup_result`):** Queries prefetch status asynchronously via `_client.query_prefetch_status(request_id)` [lmcache/integration/atom/multi_process_adapter.py:141-155]().
- **Lock Management (`free_lookup_locks`, `cleanup_lookup_result`, `end_session`):** Releases lookup locks (`_client.free_lookup_locks`) and ends sessions when requests finish or hand off [lmcache/integration/atom/multi_process_adapter.py:156-183]().

### Natural Language to Code Entity Mapping: Atom MP Adapter

```mermaid
graph TD
    AtomScheduler["AtomScheduler Engine"] --> Adapter["AtomMPSchedulerAdapter"]
    Adapter -->|"invokes Factory"| ClientFactory["RequestClientFactory"]
    ClientFactory -->|"instantiates"| ReqClient["RequestClient"]
    Adapter -->|"submits keys"| ReqClient
    ReqClient -->|"queries status"| Server["MPCacheServer"]
    Adapter -->|"spawns liveness"| HB["HeartbeatThread"]
```
Sources: [lmcache/integration/atom/multi_process_adapter.py:72-185]()

---

## 3. Client Heartbeat Wiring

To maintain robust multi-process sessions and detect dead or unresponsive engine workers, LMCache client integrations (such as Atom and MP workers) wire in a background heartbeat mechanism [lmcache/integration/atom/multi_process_adapter.py:23]().

- **`HeartbeatThread`**: Periodically pings the LMCache multiprocess server at configured intervals (defaulting to `DEFAULT_HEARTBEAT_INTERVAL = 10.0` seconds) to signal active worker sessions [lmcache/integration/atom/multi_process_adapter.py:23](), [lmcache/integration/atom/multi_process_adapter.py:37]().
- **Session Cleanup**: If a worker crashes or disconnects without a graceful shutdown, the server's session monitor reclaims leased locks and cache resources associated with the stale session ID.

Sources: [lmcache/integration/atom/multi_process_adapter.py:23](), [lmcache/integration/atom/multi_process_adapter.py:37]()

---

## 4. Unified Data Flow and Sequence

The interaction between serving engine connectors (TRT-LLM / Atom) and the multi-process LMCache server follows an asynchronous request-polling-transfer pipeline:

```mermaid
sequenceDiagram
    participant Sched as "AtomMPSchedulerAdapter / TRT Sched"
    participant Work as "Worker Adapter"
    participant MQ_C as "RequestClient"
    participant Srv as "MPCacheEngine"

    Sched->>MQ_C: "lookup(key, num_tokens_to_lookup)"
    MQ_C->>Srv: "ZMQ Request (LOOKUP)"
    Note over Srv: "Server KVLoadPolicy decides if to prefetch"
    Note over Srv: "If policy allows, start L2 -> L1 Prefetch"
    
    loop "Polling status"
        Sched->>MQ_C: "query_prefetch_status(request_id)"
        Srv-->>MQ_C: "Ready (matched_tokens)"
        MQ_C-->>Sched: "cached_tokens"
    end

    Sched->>Sched: "Calculate overlap_end"
    Sched->>MQ_C: "free_lookup_locks(overlap_key)"

    Work->>MQ_C: "retrieve(key, blocks)"
    Note over Srv: "Copy L1 (DRAM) -> GPU (IPC)"
    Srv-->>MQ_C: "Success"
    MQ_C-->>Work: "Completed Future"
```
Sources: [lmcache/integration/atom/multi_process_adapter.py:110-174](), [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:130-186]()

---

## 5. Configuration Patterns

### Server URL and Preset Configuration

Clients resolve the target LMCache server address using connector configuration properties or environment variables (`LMCACHE_SERVER_URL`), falling back to default Unix domain sockets or TCP bindings [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:51-61]():

```yaml
# Multi-process TensorRT-LLM configuration example
kv_connector_config:
  connector: lmcache-mp
  server_url: ipc:///tmp/lmcache.sock
```

Sources: [lmcache/integration/tensorrt_llm/tensorrt_mp_adapter.py:51-61]()

---

# Page: Multimodal, Token Dropping and Experimental Features

# Multimodal, Token Dropping and Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cli_artifacts.yml](.github/workflows/build_cli_artifacts.yml)
- [.github/workflows/build_cpu_artifacts.yml](.github/workflows/build_cpu_artifacts.yml)
- [.github/workflows/build_rbln_artifacts.yml](.github/workflows/build_rbln_artifacts.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cpu_device.yml](.github/workflows/cpu_device.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/design/integration/vllm/multimodal_cache_keying.md](docs/design/integration/vllm/multimodal_cache_keying.md)
- [lmcache/integration/vllm/experimental/dispatcher.py](lmcache/integration/vllm/experimental/dispatcher.py)
- [lmcache/integration/vllm/experimental/token_drop_adapter.py](lmcache/integration/vllm/experimental/token_drop_adapter.py)
- [lmcache/sdk/qringbuffer.py](lmcache/sdk/qringbuffer.py)
- [lmcache/utils.py](lmcache/utils.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/__init__.py](lmcache/v1/distributed/l2_adapters/raw_block/__init__.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/core.py](lmcache/v1/distributed/l2_adapters/raw_block/core.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py](lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py)
- [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py](lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py)
- [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)
- [lmcache/v1/multiprocess/custom_types.py](lmcache/v1/multiprocess/custom_types.py)
- [lmcache/v1/multiprocess/plugin_modules/qstore.py](lmcache/v1/multiprocess/plugin_modules/qstore.py)
- [lmcache/v1/multiprocess/transport/base.py](lmcache/v1/multiprocess/transport/base.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/v1/distributed/raw_block/test_core.py](tests/v1/distributed/raw_block/test_core.py)
- [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py](tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py)
- [tests/v1/multiprocess/test_engine_driven_transfer.py](tests/v1/multiprocess/test_engine_driven_transfer.py)
- [tests/v1/test_token_drop_prefix_caching_publication_guard.py](tests/v1/test_token_drop_prefix_caching_publication_guard.py)

</details>



This page provides a comprehensive technical reference for LMCache's support for multimodal cache keying, encoder cache workflows, experimental feature dispatching, token dropping adapters, resident token length schedulers, and token dropping utility implementations.

---

## 1. Overview and Scope

LMCache handles specialized KV cache, multimodal inputs, and auxiliary tensor workflows through modular integration layers. This section covers:
- Multimodal request tracking, hash-based collision avoidance, and placeholder token value substitution [docs/design/integration/vllm/multimodal_cache_keying.md:1-126]().
- The experimental dispatcher (`lmcache/integration/vllm/experimental/dispatcher.py`) for routing non-standard tensor streams such as query tensors (`TRANSFER_QUERY`) [lmcache/integration/vllm/experimental/dispatcher.py:1-40]().
- Token-dropping allocation adapters (`lmcache/integration/vllm/experimental/token_drop_adapter.py`) and resident token length schedulers (`lmcache/integration/vllm/experimental/token_drop_scheduler.py`) [lmcache/integration/vllm/experimental/token_drop_adapter.py:1-20](), [lmcache/integration/vllm/experimental/token_drop_scheduler.py:1-10]().
- Mathematical and RoPE utilities for token dropping cache repositioning (`examples/token_dropping/utils.py`).

Sources: `docs/design/integration/vllm/multimodal_cache_keying.md:1-127]`, `lmcache/integration/vllm/experimental/dispatcher.py:1-40]`, `lmcache/integration/vllm/experimental/token_drop_adapter.py:1-20]`, `lmcache/integration/vllm/experimental/token_drop_scheduler.py:1-10]`

---

## 2. Cache Keying with Multimodal Hashes

### Problem Statement

Serving engines like vLLM emit identical placeholder token IDs for multimodal inputs (images, audio, and video). Raw token hashing on these placeholders would generate identical cache keys across distinct multimodal inputs, leading to cross-contamination of cached KV states [docs/design/integration/vllm/multimodal_cache_keying.md:5-16]().

### LMCache Contract and Implementation

To prevent cross-image contamination, LMCache substitutes placeholder token IDs with deterministic token sequences derived from multimodal identifiers (`mm_hash`) [docs/design/integration/vllm/multimodal_cache_keying.md:13-16]().
- `mm_hash_to_token_values(identifier, length)`: Derives a deterministic sequence of `length` values (each in `[0, 2**31)`) from the full multimodal identifier using SHA-256 counter-mode expansion [docs/design/integration/vllm/multimodal_cache_keying.md:20-28](). Guarantees full entropy, position dependence, and prefix stability (`values(x, m) == values(x, n)[:m]` for `m <= n`) [docs/design/integration/vllm/multimodal_cache_keying.md:24-41]().
- `apply_mm_hashes_to_token_ids(token_ids, mm_hashes, mm_positions)`: Overwrites each placeholder span in-place with the derived sequence [docs/design/integration/vllm/multimodal_cache_keying.md:42-46]().
- `LMCacheMPRequestTracker`: Intercepts request objects to apply these substitutions across MP connectors [docs/design/integration/vllm/multimodal_cache_keying.md:102-110]().

### Diagram: Multimodal Request Keying Lifecycle

```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NL_Req["MultimodalRequestImageAudioVideo"]
        NL_Cache["MultimodalKVCacheReuse"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        VLLM_Req["vllm.v1.request.Request"]
        Tracker["LMCacheMPRequestTracker"]
        MM_Features["mm_features"]
        MM_Hash_To_Tokens["mm_hash_to_token_values"]
        Apply_MM_Hashes["apply_mm_hashes_to_token_ids"]
        Engine["LMCacheEngine"]
    end

    NL_Req --> VLLM_Req
    VLLM_Req --> MM_Features
    VLLM_Req --> Tracker
    MM_Features --> Tracker
    Tracker --> Apply_MM_Hashes
    Apply_MM_Hashes --> MM_Hash_To_Tokens
    Apply_MM_Hashes --> Engine
    Engine --> NL_Cache
```
Sources: `docs/design/integration/vllm/multimodal_cache_keying.md:1-127]`, `tests/v1/test_mp_connector_mm_keys.py:1-138`

---

## 3. Experimental Dispatcher

The experimental dispatcher (`lmcache/integration/vllm/experimental/dispatcher.py`) fans out connector and worker adapter lifecycle hooks to active experimental features without modifying core connector code [lmcache/integration/vllm/experimental/dispatcher.py:1-7]().

### Key Classes and Functions

- `QTensorFeature`: Captures per-layer query tensors into a paged-Q ring buffer and issues stores via `QRingBufferAdapter` and `QRingBufferCapture` [lmcache/integration/vllm/experimental/dispatcher.py:40-96]().
- `FeatureContext`: Holds references to the `LMCacheMPWorkerAdapter` [lmcache/integration/vllm/experimental/dispatcher.py:98-106]().
- `FEATURE_REGISTRY`: Maps feature keys (e.g., `TRANSFER_QUERY`) to their respective feature factories [lmcache/integration/vllm/experimental/dispatcher.py:109-111]().
- `init_dispatcher`: Validates requested experimental capabilities against server advertisements [lmcache/integration/vllm/experimental/dispatcher.py:114-140]().
- `Dispatcher`: Fans out methods such as `register`, `save_kv_layer`, `wait_for_save`, `reclaim`, `reregister`, and `shutdown` across active features [lmcache/integration/vllm/experimental/dispatcher.py:158-211]().

Sources: `lmcache/integration/vllm/experimental/dispatcher.py:1-212]`

---

## 4. Token Dropping Adapter and Scheduler

Token dropping reduces memory consumption by keeping a subset of KV tokens. vLLM integration is managed via `token_drop_adapter.py` and `token_drop_scheduler.py`.

### Token Drop Scheduler (`token_drop_scheduler.py`)

Tracks resident KV token counts per request independently of logical token lengths [lmcache/integration/vllm/experimental/token_drop_scheduler.py:1-9]():
- `get_resident_kv_tokens(request_id)`: Returns the resident token count or `None` [lmcache/integration/vllm/experimental/token_drop_scheduler.py:11-12]().
- `set_resident_kv_tokens(request_id, num_tokens)`: Sets the resident token count [lmcache/integration/vllm/experimental/token_drop_scheduler.py:15-16]().
- `clear_resident_kv_tokens(request_id)`: Clears tracking state for a request [lmcache/integration/vllm/experimental/token_drop_scheduler.py:19-20]().

### Token Drop Allocator Adapter (`token_drop_adapter.py`)

Intersects vLLM's `KVCacheManager.allocate_slots` to adjust allocation bounds based on resident token lengths [lmcache/integration/vllm/experimental/token_drop_adapter.py:1-20]():
- `_ResidentKVRequestView`: Proxies request attributes while overriding `num_computed_tokens` with the resident token count [lmcache/integration/vllm/experimental/token_drop_adapter.py:33-47]().
- `_allocate_with_resident_frontier(...)`: Intercepts slot allocation, checks compatibility modes, invokes original allocation with the resident view, and updates resident counts [lmcache/integration/vllm/experimental/token_drop_adapter.py:49-95]().
- `install_token_drop_allocator_adapter()`: Idempotently monkey-patches `KVCacheManager.allocate_slots` for pinned vLLM versions (e.g., `0.25.1`) [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-118]().

Sources: `lmcache/integration/vllm/experimental/token_drop_adapter.py:1-119]`, `lmcache/integration/vllm/experimental/token_drop_scheduler.py:1-21]`, `tests/v1/test_token_drop_allocator_adapter.py:1-191]`

---

## 5. Token Dropping SDK Examples and RoPE Utilities

When dropping tokens, cached key tensors whose positional indices change must be adjusted via Rotary Position Embedding (RoPE) rerotation.

### RoPE Rerotation Helpers (`examples/token_dropping/utils.py`)

- `_rotate_half_neox` / `_rotate_half_interleaved`: Rotate token pairs using LLaMA/NeoX or GPT-J layouts.
- `_rope_cos_sin`: Computes RoPE cosine and sine components incorporating HuggingFace `rope_scaling` configurations.
- `rerotate_k_cache`: Moves key cache RoPE from `old_positions` to `new_positions` in `fp32` compute precision to prevent numerical drift in low-precision cache dtypes.

### Diagram: Token Dropping & Experimental Feature Integration

```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NL_Drop["TokenDroppingSnapKVRKV"]
        NL_Tensor["IntermediateQueryTensors"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        TD_Sched["token_drop_scheduler.py"]
        TD_Adapt["token_drop_adapter.py"]
        Dispatcher["dispatcher.py"]
        Q_Feature["QTensorFeature"]
        RoPE_Utils["examples/token_dropping/utils.py"]
    end

    NL_Drop --> TD_Sched
    TD_Sched --> TD_Adapt
    TD_Adapt --> RoPE_Utils
    NL_Tensor --> Dispatcher
    Dispatcher --> Q_Feature
```
Sources: `lmcache/integration/vllm/experimental/token_drop_adapter.py:1-119]`, `lmcache/integration/vllm/experimental/token_drop_scheduler.py:1-21]`, `lmcache/integration/vllm/experimental/dispatcher.py:1-96]`

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/security/api_key_authentication.md](docs/design/security/api_key_authentication.md)
- [docs/design/v1/multiprocess/transport/request_transport.md](docs/design/v1/multiprocess/transport/request_transport.md)
- [docs/source/cli/server.rst](docs/source/cli/server.rst)
- [docs/source/mp/request_transport.rst](docs/source/mp/request_transport.rst)
- [lmcache/v1/client/transport/factory.py](lmcache/v1/client/transport/factory.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/__init__.py](lmcache/v1/multiprocess/transport/grpc_impl/__init__.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/auth.py](lmcache/v1/multiprocess/transport/grpc_impl/auth.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server_handlers.py](lmcache/v1/multiprocess/transport/grpc_impl/server_handlers.py)
- [lmcache/v1/multiprocess/transport/server_factory.py](lmcache/v1/multiprocess/transport/server_factory.py)
- [lmcache/v1/multiprocess/transport/zmq_impl/mq.py](lmcache/v1/multiprocess/transport/zmq_impl/mq.py)
- [tests/v1/multiprocess/test_client.py](tests/v1/multiprocess/test_client.py)
- [tests/v1/multiprocess/test_grpc_auth.py](tests/v1/multiprocess/test_grpc_auth.py)
- [tests/v1/multiprocess/test_protocols.py](tests/v1/multiprocess/test_protocols.py)
- [tests/v1/multiprocess/test_transport_factory.py](tests/v1/multiprocess/test_transport_factory.py)

</details>



## Purpose and Scope

The Transport Layer manages low-level request and response routing between serving engines (such as vLLM and SGLang) and the multiprocess (MP) cache server. It abstracts the underlying wire protocol through a shared RPC contract, allowing clients to transparently select between ZeroMQ (ZMQ) and gRPC (including synchronous, asynchronous, and native Rust-backed variants). 

For further details, consult the child pages:
- [ZMQ Message Queue Transport](#4.1)
- [gRPC Transports](#4.2)
- [Authentication and Package Boundaries](#4.3)

```mermaid
title "Transport Layer Client-Server Selection Architecture"
graph TD
    Engine["Serving Engine Integration"] --> Factory["RequestClientFactory\n(lmcache/v1/client/transport/factory.py)"]
    Factory -->|ZMQ Scheme| ZMQClient["ZmqMultiprocessClient\n(lmcache/v1/client/transport/zmq_impl/client.py)"]
    Factory -->|gRPC Scheme| GrpcClient["GrpcMultiprocessClient\n(lmcache/v1/client/transport/grpc_impl/client.py)"]
    
    ZMQClient -->|"TCP/IPC/Inproc"| ZMQServer["MessageQueueServer\n(lmcache/v1/multiprocess/transport/zmq_impl/server.py)"]
    GrpcClient -->|"HTTP/2 gRPC"| GrpcServer["GrpcMultiprocessServer\n(lmcache/v1/multiprocess/transport/grpc_impl/server.py)"]
```
Sources: [docs/design/v1/multiprocess/transport/request_transport.md:1-25](), [lmcache/v1/client/transport/factory.py:31-88]()

---

## 4.1 ZMQ Message Queue Transport

The ZMQ message queue transport provides a high-throughput, low-latency communication backend utilizing a DEALER-ROUTER socket pattern over TCP, IPC, or inproc channels. Client instances coordinate via a shared singleton polling loop (`ClientPollingLoop`) to multiplex socket reads and writes across background threads without spawning redundant system threads per client.

Wire serialization leverages `msgspec` for fast binary encoding of request payloads and object mappings, integrated with custom IPC and memory layout wrappers. Requests return asynchronous futures (`MessagingFuture`) or streaming responses (`MessagingStream`) to support non-blocking interactions between engine workers and the cache server.

For deep technical details, worker thread pools, affinity pools, and socket monitoring, see [ZMQ Message Queue Transport](#4.1).

Sources: [lmcache/v1/multiprocess/transport/zmq_impl/mq.py:1-40](), [docs/design/v1/multiprocess/transport/request_transport.md:26-39]()

---

## 4.2 gRPC Transports

The gRPC transport adapter exposes the uniform RPC contract over Protocol Buffers (`protobuf`), mapping snake-case descriptor methods directly to shared LMCache operations. It supports multiple server execution backends selectable via configuration: standard synchronous worker threads (`sync`), asynchronous event loops (`aio`), and a high-performance native Rust-backed server (`native`) built on `pygrpc-native`.

Error and shutdown semantics are unified across transports: connection drops or timeouts raise `MPServerUnavailableError`, while application-level failures surface as `MPRequestError`.

```mermaid
title "gRPC Server Execution Modes Architecture"
graph TD
    Inbound["Incoming gRPC Calls\n(HTTP/2)"] --> ModeSelect{"--grpc-server-mode"}
    
    ModeSelect -->|sync| SyncWorker["grpc_server_workers\n(GrpcMultiprocessServer)"]
    ModeSelect -->|aio| AioLoop["grpc.aio Event Loop\n(GrpcAioMultiprocessServer)"]
    ModeSelect -->|native| NativeRust["pygrpc-native / Tokio\n(GrpcNativeMultiprocessServer)"]
    
    SyncWorker --> Handler["Business Handlers\n(@request_handler)"]
    AioLoop --> Handler
    NativeRust --> Handler
```
Sources: [docs/design/v1/multiprocess/transport/request_transport.md:112-140](), [tests/v1/multiprocess/test_grpc_auth.py:18-30]()

For concrete implementation details, service definitions, generated stubs, and lifecycle management, see [gRPC Transports](#4.2).

---

## 4.3 Authentication and Package Boundaries

Transport security and authentication are handled via structured auth tokens using `APIKeyVerifier` and HTTP/gRPC authorization headers. The architectural boundaries strictly isolate the client SDK (`lmcache.v1.client`), transport adapters (`lmcache.v1.multiprocess.transport`), and common utility modules to prevent circular dependencies and maintain clean separation of concerns between storage drivers, client engines, and wire protocols.

For full validation rules, boundary enforcement policies, and token mechanics, see [Authentication and Package Boundaries](#4.3).

Sources: [docs/design/security/api_key_authentication.md:1-50](), [tests/v1/multiprocess/test_client.py:95-139]()

---

# Page: ZMQ Message Queue Transport

# ZMQ Message Queue Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/multiprocess/transport/request_transport.md](docs/design/v1/multiprocess/transport/request_transport.md)
- [lmcache/v1/client/transport/zmq_impl/mq_client.py](lmcache/v1/client/transport/zmq_impl/mq_client.py)
- [lmcache/v1/client/transport/zmq_impl/polling_loop.py](lmcache/v1/client/transport/zmq_impl/polling_loop.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server_handlers.py](lmcache/v1/multiprocess/transport/grpc_impl/server_handlers.py)
- [lmcache/v1/multiprocess/transport/zmq_impl/mq.py](lmcache/v1/multiprocess/transport/zmq_impl/mq.py)
- [tests/sdk/test_qringbuffer_ring.py](tests/sdk/test_qringbuffer_ring.py)
- [tests/v1/multiprocess/test_client.py](tests/v1/multiprocess/test_client.py)
- [tests/v1/multiprocess/test_grpc_transport.py](tests/v1/multiprocess/test_grpc_transport.py)
- [tests/v1/multiprocess/test_mq.py](tests/v1/multiprocess/test_mq.py)
- [tests/v1/multiprocess/test_protocols.py](tests/v1/multiprocess/test_protocols.py)
- [tests/v1/multiprocess/test_qstore.py](tests/v1/multiprocess/test_qstore.py)

</details>



## Purpose and Scope

The ZMQ Message Queue Transport module provides low-level asynchronous and synchronous messaging between LMCache serving engine clients and the multiprocess cache server (`MessageQueueServer`). Utilizing ZeroMQ's asynchronous `DEALER`-`ROUTER` socket pattern, it handles request serialization via `msgspec`, unified socket polling via a shared singleton `ClientPollingLoop`, futures and streams (`MessagingFuture`, `MessagingStream`), and integration with thread pools and affinity pools.

Sources:
- `lmcache/v1/multiprocess/transport/zmq_impl/mq.py:1-15` [lmcache/v1/multiprocess/transport/zmq_impl/mq.py]()
- `lmcache/v1/client/transport/zmq_impl/mq_client.py:1-15` [lmcache/v1/client/transport/zmq_impl/mq_client.py]()

---

## Architecture and the DEALER-ROUTER Pattern

LMCache multiprocess communication relies on a ZeroMQ `DEALER`-`ROUTER` topology. Each client instantiates a `MessageQueueClient` backed by a `zmq.DEALER` socket, while the server runs a `MessageQueueServer` using a `zmq.ROUTER` socket. This pattern enables asynchronous request multiplexing over a single connection without blocking individual client threads.

Diagram: ZMQ Transport DEALER-ROUTER Component Mapping
```mermaid
graph TD
    MC["MessageQueueClient"] -->|"zmq.DEALER"| CPL["ClientPollingLoop"]
    CPL -->|"poll and dispatch"| MS["MessageQueueServer"]
    MS -->|"zmq.ROUTER"| BRH["BlockingRequestHandler"]
```
Sources:
- `lmcache/v1/multiprocess/transport/zmq_impl/mq.py:1-47` [lmcache/v1/multiprocess/transport/zmq_impl/mq.py]()
- `lmcache/v1/client/transport/zmq_impl/mq_client.py:187-211` [lmcache/v1/client/transport/zmq_impl/mq_client.py]()

---

## ClientPollingLoop and Concurrency Management

To prevent resource exhaustion from per-client background polling threads, LMCache implements a singleton `ClientPollingLoop`. 

### Key Classes and Lifecycles
- `ClientPollingLoop`: Manages a shared `zmq.Poller` and daemon thread (`mq-client-shared-loop`) that monitors all registered `MessageQueueClient` DEALER sockets `[lmcache/v1/client/transport/zmq_impl/polling_loop.py:57-88]()`.
- `PolledClient`: Protocol defining the interface required by the polling loop (`socket`, `monitor`, `process_inbound()`, `process_outbound_task()`, `cancel_streams()`, `handle_disconnect()`) `[lmcache/v1/client/transport/zmq_impl/polling_loop.py:22-44]()`.
- `get_instance()` / `release_instance()`: Reference-counted lifecycle management ensuring the polling loop thread starts lazily upon the first client registration and shuts down automatically when all clients release their references `[lmcache/v1/client/transport/zmq_impl/polling_loop.py:89-119]()`.
- `_PollOp`: Internal dataclass representing `REGISTER` or `UNREGISTER` operations passed through an internal thread-safe queue (`self._ops_queue`) `[lmcache/v1/client/transport/zmq_impl/polling_loop.py:50-56]()`.

Diagram: ClientPollingLoop Registration and Polling Flow
```mermaid
graph TD
    Client["MessageQueueClient"] -->|"register(PolledClient)"| Loop["ClientPollingLoop"]
    Loop -->|"_ops_queue"| Op["_PollOp"]
    Loop -->|"zmq.Poller"| Poller["zmq.Poller"]
    Poller -->|"_main_loop"| Worker["mq-client-shared-loop"]
```
Sources:
- `lmcache/v1/client/transport/zmq_impl/polling_loop.py:1-189` [lmcache/v1/client/transport/zmq_impl/polling_loop.py]()

---

## msgspec Codecs and Wire Protocol

Payload serialization is handled via `msgspec` messagepack bindings, optimized for low overhead. Special types (such as `DeviceIPCWrapper`, `QRingInfo`, `MemoryLayoutDesc`, and their container lists/dictionaries) map to customized encoders and decoders via `_SPECIAL_ENCODER_DECODERS`.

### Core Codec Helpers
- `msgspec_encode(obj, cls)`: Encodes Python objects into `bytes` using `msgspec.msgpack.encode`, applying type coercion guards for primitives like `bool` and `int` `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py:82-93]()`.
- `msgspec_decode(b_obj, cls)`: Decodes byte payloads back into target classes with strict type checking or customized decoders `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py:95-106]()`.
- `unwrap_request_payloads`: Validates and unpacks lists of raw byte payloads against expected handler parameter classes `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py:45-56]()`.

Sources:
- `lmcache/v1/multiprocess/transport/zmq_impl/mq.py:45-107` [lmcache/v1/multiprocess/transport/zmq_impl/mq.py]()

---

## Request Handlers, Thread Pools, and Affinity Pools

Server-side execution routes through specific request handlers that manage concurrency:
- `SyncRequestHandler`: Handles lightweight operations executed directly in the main server loop (`HandlerType.SERIALIZED`) `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py:123-146]()`.
- `BlockingRequestHandler`: Submits blocking operations to a standard `ThreadPoolExecutor` or an `AffinityThreadPool` (`HandlerType.BLOCKING`) `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py:148-188]()`.
- `NonBlockingRequestHandler`: Manages "fire-and-probe" async tasks returning status handles `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py:190-197]()`.

Sources:
- `lmcache/v1/multiprocess/transport/zmq_impl/mq.py:112-197` [lmcache/v1/multiprocess/transport/zmq_impl/mq.py]()

---

## Futures, Streams, and Error Semantics

Requests submitted through the ZMQ transport return `MessagingFuture` or `MessagingStream` handles.

### Error Handling
When servers encounter failures or disconnect unexpectedly, the transport maps exceptions into standardized error classes defined in `lmcache/v1/client/transport/errors.py`:
- `MPRequestError`: Raised when the server explicitly returns a failure response frame, containing an error code and details `[lmcache/v1/client/transport/zmq_impl/mq_client.py:20-20]()`.
- `MPServerUnavailableError`: Raised when a timeout or connection break occurs before the server answers.
- Stream error propagation helpers like `put_stream_error` ensure stream readers do not block indefinitely on queue dropouts `[lmcache/v1/client/transport/zmq_impl/mq_client.py:93-116]()`.

Sources:
- `lmcache/v1/client/transport/zmq_impl/mq_client.py:93-116` [lmcache/v1/client/transport/zmq_impl/mq_client.py]()
- `docs/design/v1/multiprocess/transport/request_transport.md:26-51` [docs/design/v1/multiprocess/transport/request_transport.md]()

---

# Page: gRPC Transports

# gRPC Transports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/v1/client/transport/grpc_impl/client.py](lmcache/v1/client/transport/grpc_impl/client.py)
- [lmcache/v1/memory_orchestrator/_codec.py](lmcache/v1/memory_orchestrator/_codec.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/aio_server.py](lmcache/v1/multiprocess/transport/grpc_impl/aio_server.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/native_server.py](lmcache/v1/multiprocess/transport/grpc_impl/native_server.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server.py](lmcache/v1/multiprocess/transport/grpc_impl/server.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server_base.py](lmcache/v1/multiprocess/transport/grpc_impl/server_base.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server_builder.py](lmcache/v1/multiprocess/transport/grpc_impl/server_builder.py)
- [lmcache/v1/transport/grpc/codecs/__init__.py](lmcache/v1/transport/grpc/codecs/__init__.py)
- [lmcache/v1/transport/grpc/codecs/base.py](lmcache/v1/transport/grpc/codecs/base.py)
- [lmcache/v1/transport/grpc/codecs/common.py](lmcache/v1/transport/grpc/codecs/common.py)
- [lmcache/v1/transport/grpc/descriptors.py](lmcache/v1/transport/grpc/descriptors.py)
- [lmcache/v1/transport/grpc/method_registry.py](lmcache/v1/transport/grpc/method_registry.py)
- [lmcache/v1/transport/grpc/proto_codec.py](lmcache/v1/transport/grpc/proto_codec.py)
- [tests/v1/multiprocess/test_grpc_handler_errors.py](tests/v1/multiprocess/test_grpc_handler_errors.py)
- [tests/v1/platform/test_ipc_wire.py](tests/v1/platform/test_ipc_wire.py)

</details>



## Purpose and Scope

The gRPC transport layer provides a high-performance, strongly typed remote procedure call (RPC) mechanism for communication between serving engines (such as vLLM or SGLang) and the LMCache multiprocessing (MP) server. It complements the ZMQ-based message queue transport by offering standard HTTP/2 framing, rich multiplexing, and support for high-throughput native frontends. This document outlines the protobuf service definitions, client implementations, server modes (including the Rust-backed native server), and shutdown semantics.

Sources: `lmcache/v1/client/transport/grpc_impl/client.py:1-61()`, `lmcache/v1/multiprocess/transport/grpc_impl/native_server.py:1-52()`, `lmcache/v1/multiprocess/transport/grpc_impl/server_base.py:1-37()`

---

## Protobuf Definitions and Generated Stubs

LMCache defines its MP mode data contracts using Protocol Buffers (`.proto`) and dynamic descriptors. Generated stubs and method codecs bridge Python values to binary protobuf messages.

- **Descriptors & Bindings**: `get_service_bindings()` dynamically discovers generated `*_service_pb2` modules and loads their service descriptors [lmcache/v1/transport/grpc/descriptors.py:42-60()]. `iter_methods()` enumerates all remote procedures across services [lmcache/v1/transport/grpc/descriptors.py:63-69()].
- **Codecs**: Custom message codecs like `RegisteredMessageCodec` map specific protobuf message types (e.g., `DeviceIpcWrapper`) to concrete Python structures, preventing arbitrary pickle execution and ensuring safe wire formats [lmcache/v1/transport/grpc/codecs/base.py:18-35(), lmcache/v1/transport/grpc/codecs/common.py:12-40()].

Sources: `lmcache/v1/transport/grpc/descriptors.py:1-70()`, `lmcache/v1/transport/grpc/codecs/base.py:1-56()`, `lmcache/v1/transport/grpc/codecs/common.py:1-41()`

---

## Client Implementation

The client-side gRPC transport is managed by `GrpcMultiprocessClient`, defined in `lmcache/v1/client/transport/grpc_impl/client.py`. It implements the `RequestClient` interface by exposing generated unary and server-streaming RPCs as dynamic client methods based on method registry descriptors.

### Key Client Behaviors

- **Target Parsing**: `parse_grpc_target()` handles URL schemes like `grpc://` and `grpc+unix://`, mapping them into targets accepted by `grpc.insecure_channel()` [lmcache/v1/client/transport/grpc_impl/client.py:130-137()].
- **Channel Options**: Configured via `_GRPC_OPTIONS`, disabling HTTP proxies for local loopback connections and lifting message size caps (`grpc.max_send_message_length` and `grpc.max_receive_message_length` set to `-1`) [lmcache/v1/client/transport/grpc_impl/client.py:49-58()].
- **Transport Probing**: `_peer_speaks_zmtp()` detects whether a target port is unexpectedly running a ZMQ server rather than gRPC by inspecting the initial ZeroMQ Transport Protocol (ZMTP) signature bytes [lmcache/v1/client/transport/grpc_impl/client.py:77-105()].
- **Error Mapping**: `_request_error()` inspects `grpc.RpcError` status codes, categorizing server-gone statuses (`UNAVAILABLE`, `CANCELLED`) into `MPServerUnavailableError` and others into `MPRequestError` [lmcache/v1/client/transport/grpc_impl/client.py:69-75()].

```mermaid
title "GrpcMultiprocessClient Invocation Flow"
graph TD
    A["EngineWorker"] --> B["GrpcMultiprocessClient"]
    B --> C["parse_grpc_target"]
    C --> D["grpc.insecure_channel"]
    D --> E["GrpcMethodCodec"]
    E --> F["GrpcMultiprocessServer"]

    Sources: lmcache/v1/client/transport/grpc_impl/client.py:126-186()
```

Sources: `lmcache/v1/client/transport/grpc_impl/client.py:1-186()`, `tests/v1/platform/test_ipc_wire.py:116-130()`

---

## Server Implementations: Sync, AIO, and Native

LMCache supports multiple server execution modes: synchronous (`sync`), asynchronous (`aio`), and a high-performance Rust-backed native frontend (`native`). All share base lifecycle logic through `GrpcMultiprocessServerBase` [lmcache/v1/multiprocess/transport/grpc_impl/server_base.py:29-37()].

- **Sync Server (`GrpcMultiprocessServer`)**: Runs calls on `grpc_server_workers` threads with bounded semaphores for normal CPU handlers and an affinity thread pool for GPU/client affinity calls [lmcache/v1/multiprocess/transport/grpc_impl/server.py:144-174()].
- **AsyncIO Server (`GrpcAioMultiprocessServer`)**: Runs on `grpc.aio` with an event loop thread and specialized `ThreadPoolExecutor` instances for normal and serialized handlers [lmcache/v1/multiprocess/transport/grpc_impl/aio_server.py:76-125()].
- **Native gRPC Server (`GrpcNativeMultiprocessServer`)**: Offloads HTTP/2 framing and gRPC transport logic to Rust threads via `NativeGrpcFront` from the `pygrpc-native` package, bypassing Python's Global Interpreter Lock (GIL) [lmcache/v1/multiprocess/transport/grpc_impl/native_server.py:107-179()].

```mermaid
title "GrpcNativeMultiprocessServer Architecture"
graph TD
    subgraph "Python Process"
        A["GrpcNativeMultiprocessServer"] --> B["AffinityThreadPool"]
        B --> C["GrpcRequestHandler"]
    end
    subgraph "Rust Runtime"
        D["NativeGrpcFront"] --> E["HTTP/2 Multiplexing"]
        E --> F["Dispatcher Thread Batching"]
    end
    F --> A

    Sources: lmcache/v1/multiprocess/transport/grpc_impl/native_server.py:107-179(), lmcache/v1/multiprocess/transport/grpc_impl/server_base.py:39-64()
```

Sources: `lmcache/v1/multiprocess/transport/grpc_impl/server_base.py:1-132()`, `lmcache/v1/multiprocess/transport/grpc_impl/server.py:1-174()`, `lmcache/v1/multiprocess/transport/grpc_impl/aio_server.py:1-125()`, `lmcache/v1/multiprocess/transport/grpc_impl/native_server.py:1-179()`

---

## Shutdown Semantics and Error Handling

Both client and server transports implement strict cleanup protocols to prevent resource leaks during termination:

1. **Active Future Tracking**: `GrpcMultiprocessClient` tracks ongoing RPC futures and manages connection state cleanup [lmcache/v1/client/transport/grpc_impl/client.py:141-142()].
2. **Thread Release**: Server base classes gracefully tear down worker threads, affinity pools, and execution thread pools via `_release_threads()` [lmcache/v1/multiprocess/transport/grpc_impl/server_base.py:92-111()].
3. **Structured Exceptions**: Errors encountered during transport invocation or handler execution are logged and wrapped into domain-specific exceptions (`MPRequestError`, `MPServerUnavailableError`) [lmcache/v1/client/transport/grpc_impl/client.py:69-75(), tests/v1/multiprocess/test_grpc_handler_errors.py:33-61()].

Sources: `lmcache/v1/client/transport/grpc_impl/client.py:130-186()`, `lmcache/v1/multiprocess/transport/grpc_impl/server_base.py:92-111()`, `tests/v1/multiprocess/test_grpc_handler_errors.py:33-62()`

---

# Page: Authentication and Package Boundaries

# Authentication and Package Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/coding_standards.md](docs/coding_standards.md)
- [lmcache/security/api_key.py](lmcache/security/api_key.py)
- [lmcache/v1/client/transport/zmq_impl/__init__.py](lmcache/v1/client/transport/zmq_impl/__init__.py)
- [lmcache/v1/client/transport/zmq_impl/client.py](lmcache/v1/client/transport/zmq_impl/client.py)
- [lmcache/v1/mp_coordinator/app.py](lmcache/v1/mp_coordinator/app.py)
- [lmcache/v1/multiprocess/transport/zmq_impl/server.py](lmcache/v1/multiprocess/transport/zmq_impl/server.py)
- [tests/cli/commands/bench/test_server_bench.py](tests/cli/commands/bench/test_server_bench.py)
- [tests/import_utils.py](tests/import_utils.py)
- [tests/security/test_api_key.py](tests/security/test_api_key.py)
- [tests/v1/multiprocess/test_zmq_auth.py](tests/v1/multiprocess/test_zmq_auth.py)
- [tests/v1/multiprocess/transport/test_proto_generator.py](tests/v1/multiprocess/transport/test_proto_generator.py)
- [tests/v1/test_memory_allocator_import_surface.py](tests/v1/test_memory_allocator_import_surface.py)
- [tests/v1/test_unified_sglang_kv_adapter.py](tests/v1/test_unified_sglang_kv_adapter.py)
- [tools/check_test_imports.py](tools/check_test_imports.py)

</details>



## Purpose and Scope

This page details the security infrastructure, token-based request transport authentication, and strict package boundary rules implemented in LMCache V1. It covers how the codebase isolates endpoint-neutral data models, shared wire contracts and codecs (`lmcache.v1.transport`), and client-side execution closures (`lmcache.v1.client` and `lmcache.v1.client.transport`), enabling the publication of a lightweight client wheel alongside the full server distribution. Additionally, it documents API key validation mechanisms and constant-time token verification across multiprocess (MP) server interactions.

Sources: [lmcache/security/api_key.py:1-202](), [tests/v1/multiprocess/test_zmq_auth.py:1-121]()

---

## Package Boundary Rules and the LMCache V1 Layout

To support publishing an independent, lightweight client wheel while maintaining a single canonical source tree for the full `lmcache` package, LMCache enforces strict source code packaging boundaries, test import checks, and dependency direction rules [docs/coding_standards.md:124-133](), [tools/check_test_imports.py:1-224]().

### Distribution Scopes

| Distribution | Scope |
| --- | --- |
| Full `lmcache` wheel | Complete product containing server implementations, local storage backends, and full server dependencies [docs/coding_standards.md:124-133](). |
| Lightweight `lmcache-client` wheel | Client-required source subset excluding server implementations, local orchestration listeners, and heavy server-only dependencies [docs/coding_standards.md:124-133](). |

### Ownership and Directory Structure

The V1 package topology segregates responsibilities across clear namespace directories:
* `lmcache.v1.client`: Inference-worker workflows, worker registration, background subscriptions, and transfer lifecycle management [lmcache/v1/client/transport/zmq_impl/__init__.py:1-68](), [lmcache/v1/client/transport/zmq_impl/client.py:1-94]().
* `lmcache.v1.client.transport`: Outbound RPC clients, pending requests, polling logic, and client-side socket/connection cleanup [lmcache/v1/client/transport/zmq_impl/__init__.py:1-68]().
* `lmcache.security`: Transport-neutral API-key loading, environment variable parsing, and cryptographic verification [lmcache/security/api_key.py:1-202]().

### Dependency Direction Rules and Import Safety

Dependencies must flow inward toward shared contracts, and test infrastructure enforces strict module import boundaries to prevent circular dependencies or leaked checkout paths:
1. Concrete submodules (such as memory allocators) must be imported directly rather than polluting package-level import surfaces [tests/v1/test_memory_allocator_import_surface.py:36-54]().
2. Tests must not inject checkout paths into `sys.path` or force checkout `PYTHONPATH` variables [tools/check_test_imports.py:130-160]().

```mermaid
graph TD
    subgraph "Client Package Namespace"
        client["lmcache.v1.client.transport.zmq_impl"]
        client_cli["ZmqMultiprocessClient"]
    end
    subgraph "Security and Auth"
        security["lmcache.security.api_key"]
        verifier["APIKeyVerifier"]
    end
    subgraph "Multiprocess Server"
        server["lmcache.v1.multiprocess.transport.zmq_impl.server"]
        mq_server["MessageQueueServer"]
    end
    
    client --> security
    client_cli --> security
    mq_server --> verifier
    security --> verifier
```

*Title: Package Boundary and Authentication Dependency Graph*

Sources: [docs/coding_standards.md:124-133](), [tests/v1/test_memory_allocator_import_surface.py:36-103](), [tools/check_test_imports.py:130-160](), [lmcache/security/api_key.py:1-202]()

---

## Request Transport and ZMQ Authentication

LMCache unifies its security model across multiprocess request transports using API keys loaded from explicit command-line flags, key files, or environment variables (`LMCACHE_API_KEY_FILE`, `LMCACHE_API_KEY`) [lmcache/security/api_key.py:15-39]().

### Authentication Configuration and Verification Classes

* `APIKeyVerifier`: Validates incoming token strings against a loaded set of active service keys using constant-time comparisons (`secrets.compare_digest`) [lmcache/security/api_key.py:133-202]().
* `add_api_key_args`: Registers repeatable `--api-key-file` and `--http-api-key-file` flags on service command-line parsers [lmcache/security/api_key.py:21-39]().
* `load_service_api_keys`: Loads shared service keys with legacy HTTP environment fallbacks (`LMCACHE_HTTP_API_KEY`, `LMCACHE_HTTP_API_KEY_FILE`) [lmcache/security/api_key.py:41-67]().

### ZMQ Wire Authentication Flow

When a client submits a request via `MessageQueueClient`, authentication credentials are exchanged and verified by the server prior to operation decoding [tests/v1/multiprocess/test_zmq_auth.py:51-81](). Invalid or missing credentials trigger a `PermissionError` or an authentication error response before any business handler is dispatched [tests/v1/multiprocess/test_zmq_auth.py:74-81](), [tests/v1/multiprocess/test_zmq_auth.py:103-121]().

```mermaid
sequenceDiagram
    participant Client as "MessageQueueClient"
    participant Server as "MessageQueueServer"
    participant Verifier as "APIKeyVerifier"
    participant Handler as "Request Handler"

    Client->>Server: "Submit Request with Auth Frame"
    Server->>Verifier: "verify_token(token)"
    alt Token Valid
        Verifier-->>Server: "True"
        Server->>Handler: "Dispatch RPC Operation"
        Handler-->>Server: "Result"
        Server-->>Client: "Success Response"
    else Token Invalid / Missing
        Verifier-->>Server: "False"
        Server-->>Client: "AUTH_ERROR_FRAME / PermissionError"
    end
```

*Title: ZMQ Authentication Sequence*

Sources: [lmcache/security/api_key.py:1-202](), [tests/v1/multiprocess/test_zmq_auth.py:1-121](), [lmcache/v1/client/transport/zmq_impl/__init__.py:30-66]()

---

# Page: KV Transfer Paths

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

# Page: LMCache-Driven Transfer

# LMCache-Driven Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/bench-quality/SKILL.md](.claude/skills/bench-quality/SKILL.md)
- [csrc/cuda/mp_mem_kernels.cu](csrc/cuda/mp_mem_kernels.cu)
- [csrc/cuda/mp_mem_kernels_detail.cuh](csrc/cuda/mp_mem_kernels_detail.cuh)
- [docs/design/cli/commands/bench/quality_bench/bench-quality.md](docs/design/cli/commands/bench/quality_bench/bench-quality.md)
- [lmcache/usage_telemetry/messages.py](lmcache/usage_telemetry/messages.py)
- [lmcache/v1/multiprocess/config.py](lmcache/v1/multiprocess/config.py)
- [lmcache/v1/multiprocess/modules/blend/matcher.py](lmcache/v1/multiprocess/modules/blend/matcher.py)
- [lmcache/v1/multiprocess/modules/blend/module.py](lmcache/v1/multiprocess/modules/blend/module.py)
- [lmcache/v1/multiprocess/modules/blend/store.py](lmcache/v1/multiprocess/modules/blend/store.py)
- [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py](lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py)
- [tests/v1/multiprocess/test_blend_matcher.py](tests/v1/multiprocess/test_blend_matcher.py)

</details>



## Purpose and Scope

The LMCache-driven transfer module (`LMCacheDrivenTransferModule`) manages physical KV cache transfers between LLM engine workers (such as vLLM or SGLang) and the multi-process cache server (`MPCacheServer`) [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-40](). It handles worker registration, unregistration, cache storage (including chunk masking for sparse or null recurrent states), retrieval, memory layout description generation, and host-function dispatch/completion mechanisms using device event IPC and asynchronous stream synchronization [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-179]().

Sources: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-179`()

---

## 1. Architecture and Core Classes

The LMCache-driven transfer mechanism relies on stateful context management per worker instance. When a worker connects to the MP server, it registers its KV cache handles. 

### Key Classes and Functions

*   `LMCacheDrivenTransferModule`: The discoverable engine module handling RPC requests for registration, storage, and retrieval [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:32-51]().
*   `ContextEntry`: Holds registered cache metadata for a single worker instance, including its `BaseCacheContext` and group descriptors [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:176-179]().
*   `get_layout_desc`: Computes the `MemoryLayoutDesc` (shapes and dtypes per kernel group) for a given object group and token count [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:62-90]().

### Diagram: Registration & Context Management Code Mapping

```mermaid
graph TD
    Client["ClientWorkerTransfer"] -->|RPC: register_kv_cache| Module["LMCacheDrivenTransferModule"]
    Module -->|Calls Hook| CreateCtx["LMCacheDrivenTransferModule._create_cache_context"]
    CreateCtx -->|Instantiates| CacheCtx["BaseCacheContext"]
    Module -->|Stores Entry| Entry["ContextEntry"]
    
    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:32-90`(), `tests/v1/multiprocess/test_mp_extension_hooks.py:155-199`()

---

## 2. Store and Chunk Mask Evaluation

The server provides `store` and `store_with_chunk_mask` methods to ingest KV caches from worker GPU memory into the storage backend hierarchy (L1/L2) [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:1-58]().

### Null Chunk Masking

Some architectures (such as align-mode Mamba or linear attention layers) produce chunks where all block IDs equal the server's null marker (e.g., `0`) [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:92-108](). Committing these chunks would pollute the cache with garbage. The function `all_null_chunk_masks` scans per-kernel-group engine block IDs to identify and mask out chunks that contain no valid KV data [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:92-136]().

```python
def all_null_chunk_masks(
    block_ids: Sequence[Sequence[int]],
    object_groups: Sequence[ObjectGroupInfo],
    blocks_per_chunk: Sequence[int],
    num_chunks: int,
    null_block_id: int = 0,
) -> list[list[bool]]:
    ...
```
*(Source: [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:101-145]())*

### Shard Replication Folding

For tensor-parallel (TP) or disaggregated chunk parallel (DCP) setups, `_fold_shard_replication_desc` aggregates replica counts and shard specifications across kernel groups per object group [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:148-179]().

Sources: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:92-179`()

---

## 3. Retrieve Operation and Layout Descriptions

The `retrieve` entry point fetches requested KV states from L1/L2 storage and streams them directly into the engine worker's registered GPU memory buffers via IPC handles.

### Data Flow for Retrieval

1.  **Lookup & Reservation**: The server verifies cache presence via the storage manager and reserves L1 read blocks.
2.  **Layout Resolution**: `get_layout_desc` determines tensor shapes and data types for each object group [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:71-98]().
3.  **Transfer Execution**: Through `BaseCacheContext.transfer_object_group`, data is copied from L1 staging buffers to the engine's memory destination [csrc/cuda/mp_mem_kernels.cu:131-170]().
4.  **Synchronization**: Event IPC handles synchronize CUDA/device streams across processes.

Sources: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:62-90`(), `csrc/cuda/mp_mem_kernels.cu:131-170`()

---

## 4. Host-Func Dispatch, Completion and Event IPC

Asynchronous transfers require precise stream ordering and callback notifications to signal completion back to clients without blocking worker execution threads.

### Components

*   `DeviceHostFuncDispatcher`: Dispatches host callback functions to device streams [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:41-44]().
*   `submit_callback_to_stream`: Interfaces with underlying driver APIs to queue completion hooks [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:41-44]().
*   `EventIPCBackend`: Manages cross-process event creation, export, import, and stream waiting semantics [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:55-58]().

### Diagram: Transfer, Host-Func Dispatch, and Completion Code Flow

```mermaid
graph TD
    Sub["ClientWorkerTransfer.submit_store"] -->|Exports Event| Exp["EventIPCBackend.export_event"]
    Exp -->|RPC Request| Srv["LMCacheDrivenTransferModule.store"]
    Srv -->|Imports Event| Imp["EventIPCBackend.import_event"]
    Imp -->|Waits on Stream| Wait["EventIPCBackend.wait_event"]
    Wait -->|Copies KV Data| Copy["BaseCacheContext.transfer_object_group"]
    Copy -->|Records Completion| Rec["EventIPCBackend.record_event"]
    Rec -->|Dispatches Host Func| Disp["DeviceHostFuncDispatcher"]
    Disp -->|Finishes Storage Write| Fin["StorageManager.finish_write"]
    
    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:32-60`(), `tests/v1/multiprocess/test_event_ipc_handle_path.py:108-217`()

---

# Page: Engine-Driven Transfer and Transfer Contexts

# Engine-Driven Transfer and Transfer Contexts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/multiprocess/engine_driven_transfer_design.md](docs/design/v1/multiprocess/engine_driven_transfer_design.md)
- [lmcache/v1/client/transfer_context/base.py](lmcache/v1/client/transfer_context/base.py)
- [lmcache/v1/client/transfer_context/inline.py](lmcache/v1/client/transfer_context/inline.py)
- [lmcache/v1/client/transfer_context/shm.py](lmcache/v1/client/transfer_context/shm.py)
- [lmcache/v1/multiprocess/modules/engine_driven_transfer.py](lmcache/v1/multiprocess/modules/engine_driven_transfer.py)
- [lmcache/v1/multiprocess/modules/server_transfer.py](lmcache/v1/multiprocess/modules/server_transfer.py)
- [tests/v1/client/test_async_engine_driven_transfer_context.py](tests/v1/client/test_async_engine_driven_transfer_context.py)
- [tests/v1/multiprocess/test_engine_driven_async_copy_lifetime.py](tests/v1/multiprocess/test_engine_driven_async_copy_lifetime.py)
- [tests/v1/multiprocess/test_engine_driven_device_dispatch.py](tests/v1/multiprocess/test_engine_driven_device_dispatch.py)
- [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py](tests/v1/multiprocess/test_engine_driven_mixed_geometry.py)
- [tests/v1/multiprocess/test_transfer_ctx_guard.py](tests/v1/multiprocess/test_transfer_ctx_guard.py)

</details>



## Purpose and Scope

This page details the architecture and implementation of the **engine-driven transfer module**, **transfer contexts** (`base`, `shm`, `inline`), **transfer-context guards**, **async copy lifetime management**, and **mixed geometry/multigroup handling** in LMCache's multiprocess (MP) V1 architecture. 

In engine-driven transfer mode, the serving engine worker directly orchestrates the memory layout, data gathering, and scattering operations with the cache server, using low-overhead shared memory (SHM) or inline message passing.

Sources: [docs/design/v1/multiprocess/engine_driven_transfer_design.md:1-22](), [lmcache/v1/client/transfer_context/base.py:1-14]()

---

## 1. Engine-Driven Transfer Architecture

Unlike LMCache-driven transfers where the cache server pulls from or pushes to the engine via server-side hooks, **engine-driven transfers** rely on the worker client (`EngineDrivenTransferContext`) executing explicit `prepare_store`, `commit_store`, `prepare_retrieve`, and `commit_retrieve` request phases against the MP cache server's `EngineDrivenTransferModule`.

Diagram: Natural Language Space to Code Entity Space mapping for engine-driven transfer flow.
```mermaid
graph TD
    subcode["Code Entity Space"]
        subgraph Worker["Worker Process"]
            EDTC["EngineDrivenTransferContext\n(lmcache/v1/client/worker_transfer.py)"]
            EDC["EngineDrivenContextShm\n(lmcache/v1/client/transfer_context/shm.py)"]
        end
        subgraph Server["MP Cache Server"]
            EDTM["EngineDrivenTransferModule\n(lmcache/v1/multiprocess/modules/engine_driven_transfer.py)"]
            SM["StorageManager\n(lmcache/v1/distributed/storage_manager.py)"]
        end
    end

    EDTC -->|"prepare_store/retrieve"| EDC
    EDC -->|"RequestClient MQ"| EDTM
    EDTM -->|"Allocate/Reserve Slots"| SM
```

Sources: [docs/design/v1/multiprocess/engine_driven_transfer_design.md:23-47](), [lmcache/v1/client/transfer_context/shm.py:83-100]()

---

## 2. Transfer Context Abstractions (`transfer_context`)

The transfer context layer defines a transport-agnostic interface for CPU/SHM-side KV data staging.

### Base Class: `EngineDrivenContext`
`EngineDrivenContext` serves as the abstract base class for all transfer strategies [lmcache/v1/client/transfer_context/base.py:100-117]. It manages metadata (`EngineDrivenContextMetadata`), tracking of in-flight transfers, and thread-safe closing guards.

### Concrete Implementations
* **Shared Memory (`EngineDrivenContextShm`)**: Maps a server-allocated POSIX shared memory pool into the worker process. It builds zero-copy tensor views over SHM slots using `torch.frombuffer()` [lmcache/v1/client/transfer_context/shm.py:135-152] and registers local memory pinning for fast DMA copy paths [lmcache/v1/client/transfer_context/shm.py:119-123].
* **Inline (`EngineDrivenContextInline`)**: Falls back to serialized tensor payload transmission over the message queue or transport stream when shared memory is disabled or unavailable [lmcache/v1/client/transfer_context/inline.py:25-35].

Sources: [lmcache/v1/client/transfer_context/base.py:73-131](), [lmcache/v1/client/transfer_context/shm.py:31-152](), [lmcache/v1/client/transfer_context/inline.py:25-35]()

---

## 3. Transfer-Context Guards and Lifecycle

To prevent use-after-unmap errors where a context shutdown or reallocation unmaps shared memory while a worker thread is actively performing a gather or scatter, LMCache implements a **transfer guard** mechanism.

Diagram: Transfer guard synchronization flow during context closure.
```mermaid
graph TD
    Title["Transfer Guard and Drain Lifecycle"]
    Start["Call ctx.close()"] --> Drain["_drain_transfers(timeout)"]
    Drain --> Check{"_inflight_transfers == 0?"}
    Check -- Yes --> Close["Release SHM & Resources"]
    Check -- No --> Wait["Cond.wait(remaining)"]
    Wait --> TimeoutCheck{"Timeout Exceeded?"}
    TimeoutCheck -- Yes --> Warn["Log Warning & Proceed/Defer"]
    TimeoutCheck -- No --> Check
```

### Key Methods and Classes
* `ContextClosedError`: Raised when a new transfer is submitted to an actively closing or closed context [lmcache/v1/client/transfer_context/base.py:96-97, 133-143].
* `transfer_guard()`: Context manager that increments `_inflight_transfers`, checks `_closing`, and decrements upon exit [lmcache/v1/client/transfer_context/base.py:133-152].
* `_drain_transfers()`: Blocks until active transfers complete or a timeout expires before tearing down memory mappings [lmcache/v1/client/transfer_context/base.py:153-176].

Sources: [tests/v1/multiprocess/test_transfer_ctx_guard.py:32-63](), [lmcache/v1/client/transfer_context/base.py:133-176]()

---

## 4. Async Copy Lifetime and Synchronization

Engine-driven transfers heavily utilize asynchronous host-to-device (H2D) and device-to-host (D2H) memory copies. Incorrect synchronization leads to silent buffer corruption if host allocators or temporary pinned chunks are reused while hardware DMA is in flight.

* **Scatter Synchronization**: `scatter_cpu_to_paged_kv()` dynamically pins unpinned chunks and launches async H2D copies via raw pointers. It explicitly invokes `synchronize_device()` before returning to prevent the caching host allocator from handing off the memory mid-copy [tests/v1/multiprocess/test_engine_driven_async_copy_lifetime.py:22-68].
* **Inline Store Synchronization**: In inline transfer mode, gather operations create asynchronous device-to-CPU copies. `submit_store()` ensures an explicit device synchronization point is executed *between* the gather operation and `commit_store()` serialization [tests/v1/multiprocess/test_engine_driven_async_copy_lifetime.py:70-135].

Sources: [tests/v1/multiprocess/test_engine_driven_async_copy_lifetime.py:1-134]()

---

## 5. Mixed Geometry and Multigroup Cases

Modern architectures (such as Gemma-4 and hybrid attention models) feature multiple KV cache groups with differing layer counts, hidden dimensions, or block sizes.

### Multi-Group Layouts
* **`EngineGroupInfo`**: Defines group partitions, mapping specific layer indices and `tokens_per_block` configurations to distinct protocol groups [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py:96-107].
* **LCM Chunk Sizing**: When groups have unequal block sizes (e.g., sliding window groups versus global attention groups), the engine schedules in units of the **Least Common Multiple (LCM)** of its group block sizes [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py:53-72]. The context registration calculates chunk token counts using `math.lcm()` across all group layouts to ensure complete data coverage without truncation [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py:53-115].
* **Per-Group Slot Descriptors**: SHM and inline strategies allocate discrete slot descriptors per group, validating per-group tensor shapes (`MemoryLayoutDesc`) during `prepare_store` and `prepare_retrieve` [lmcache/v1/client/transfer_context/inline.py:113-144].

Sources: [tests/v1/multiprocess/test_engine_driven_mixed_geometry.py:1-115](), [lmcache/v1/client/transfer_context/inline.py:113-144]()

---

# Page: IPC Wrappers and Event IPC

# IPC Wrappers and Event IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [lmcache/v1/platform/fd_channel.py](lmcache/v1/platform/fd_channel.py)
- [lmcache/v1/platform/kv_wrap.py](lmcache/v1/platform/kv_wrap.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_fd_channel.py](tests/v1/multiprocess/test_lmcache_driven_transfer_fd_channel.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/platform/test_fd_channel.py](tests/v1/platform/test_fd_channel.py)
- [tests/v1/platform/test_kv_wrap.py](tests/v1/platform/test_kv_wrap.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)

</details>



## Purpose and Scope

This page details the inter-process communication (IPC) wrappers, out-of-band file descriptor delivery channels, device-agnostic KV wrapping utilities, and cross-process event synchronization primitives in LMCache. These mechanisms allow worker processes (e.g., serving engine runners) to share GPU or device memory buffers and coordinate execution timelines securely with the multiprocess cache server without incurring unnecessary host-side serialization overhead.

---

## 1. Device IPC Wrapper Abstraction and CUDA/VMM Implementation

The base class `DeviceIPCWrapper` defined in `lmcache/v1/platform/base/ipc_wrapper.py` establishes the abstract interface for mapping tensors across process boundaries. Concrete subclasses handle platform-specific serialization, tensor reconstruction, and resource lifecycle management.

```mermaid
graph TD
    subgraph "Code Entity Space: lmcache.v1.platform"
        Base["DeviceIPCWrapper\n(lmcache/v1/platform/base/ipc_wrapper.py)"] --> CUDA["CudaIPCWrapper\n(lmcache/v1/platform/devices/cuda/ipc_wrapper.py)"]
        Base --> RawCUDA["RawCudaIPCWrapper\n(lmcache/v1/platform/devices/cuda/ipc_wrapper.py)"]
        Base --> VMM["VmmCudaIPCWrapper\n(lmcache/v1/platform/devices/cuda/ipc_wrapper.py)"]
        Base --> Shm["CpuShmTensorWrapper\n(lmcache/v1/platform/base/ipc_wrapper.py)"]
        Factory["resolve_kv_wrapper_factory()\n(lmcache/v1/platform/__init__.py)"] --> Base
    end
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: IPC wrapper class hierarchy mapping abstract device-agnostic wrapper interfaces to concrete platform implementations.*

Sources: `[lmcache/v1/platform/base/ipc_wrapper.py]()`, `[lmcache/v1/platform/devices/cuda/ipc_wrapper.py]()`, `[lmcache/v1/platform/__init__.py]()`

The CUDA platform provides three distinct wrapper strategies depending on memory allocation patterns and isolation settings:
* `CudaIPCWrapper`: Shares tensors through PyTorch's native storage IPC (`tensor.untyped_storage()._share_cuda_()`) [lmcache/v1/platform/devices/cuda/ipc_wrapper.py]().
* `RawCudaIPCWrapper`: Uses driver-level CUDA IPC memory handles directly, bypassing PyTorch storage bindings to support external allocations (e.g., TensorRT-LLM pools) [lmcache/v1/platform/devices/cuda/ipc_wrapper.py]().
* `VmmCudaIPCWrapper`: Manages CUDA VMM memory (`cuMemCreate`/`cuMemMap`) mapped via `cuMemExportToShareableHandle` and POSIX file descriptors [lmcache/v1/platform/devices/cuda/ipc_wrapper.py](), [tests/v1/platform/devices/cuda/test_vmm_ipc_wrapper.py]().

Sources: `[lmcache/v1/platform/devices/cuda/ipc_wrapper.py]()`, `[tests/v1/platform/devices/cuda/test_vmm_ipc_wrapper.py]()`

---

## 2. Out-of-Band POSIX File Descriptor Channel (`fd_channel`)

Certain IPC descriptors—such as POSIX file descriptors returned by CUDA VMM exports (`POSIX_FILE_DESCRIPTOR`)—cannot be embedded directly inside msgspec wire payloads. The `fd_channel` module provides an out-of-band UNIX domain socket (`AF_UNIX`, `SOCK_SEQPACKET`) located at `/dev/shm` to transfer file descriptors via `SCM_RIGHTS` control messages [lmcache/v1/platform/fd_channel.py]().

```mermaid
sequenceDiagram
    participant Worker as "Worker Process (Engine)"
    participant Client as "FdChannelClient\n(lmcache/v1/platform/fd_channel.py)"
    participant Server as "FdChannelServer\n(lmcache/v1/platform/fd_channel.py)"
    participant Resolver as "set_fd_resolver()\n(lmcache/v1/platform/base/ipc_wrapper.py)"

    Worker->>Client: "send(export_id, fd)"
    Client->>Server: "SOCK_SEQPACKET with SCM_RIGHTS fd"
    Note over Server: "Stores fd in _fds mapping"
    Server-->>Client: "Acknowledge"
    Worker->>Server: "Register IPC wrapper (with export_id)"
    Server->>Resolver: "take(export_id)"
    Resolver-->>Server: "Returns POSIX fd"
    Note over Server: "Reconstructs tensor via DeviceIPCWrapper.to_tensor()"
```
*Figure 2: Data flow for out-of-band POSIX file descriptor delivery via `FdChannelServer` and `FdChannelClient`.*

Sources: `[lmcache/v1/platform/fd_channel.py]()`, `[lmcache/v1/platform/base/ipc_wrapper.py]()`

The server manages incoming worker connections on background threads, storing delivered descriptors in an internal dictionary (`_fds`) keyed by a 16-byte `export_id` [lmcache/v1/platform/fd_channel.py](). The process-global hook `set_fd_resolver` binds `resolve_fd` so that importing wrappers can claim their file descriptors during `to_tensor()` execution [lmcache/v1/platform/base/ipc_wrapper.py]().

Sources: `[lmcache/v1/platform/fd_channel.py]()`, `[lmcache/v1/platform/base/ipc_wrapper.py]()`

---

## 3. Device-Agnostic KV Cache Wrapping (`kv_wrap`)

To decouple engine integrations (like vLLM) from underlying hardware specifics, `kv_wrap.py` provides engine-neutral helper functions that inspect cache tensors and dispatch to the correct platform factories [lmcache/v1/platform/kv_wrap.py]().

* `wrap_one_kv_cache(tensor: torch.Tensor)`: Introspects `tensor.device.type` and invokes `resolve_kv_wrapper_factory` [lmcache/v1/platform/kv_wrap.py]().
* `wrap_kv_caches(kv_caches: dict[str, torch.Tensor])`: Iterates over layer mappings, builds wrapper lists, and performs best-effort rollback (`_release_partial_kv_wrappers`) if allocation or wrapping fails midway [lmcache/v1/platform/kv_wrap.py]().
* `kv_wrapper_fds_delivered`: Context manager that dispatches out-of-band file descriptors via `FdChannelClient` prior to registration and cleans up open file handles upon exit [lmcache/v1/platform/kv_wrap.py]().

Sources: `[lmcache/v1/platform/kv_wrap.py]()`

---

## 4. MUSA IPC Handles and Platform Specifics

For non-CUDA platforms such as MUSA (`torch_musa`), IPC capabilities are encapsulated behind explicit feature flags and module loaders [lmcache/v1/platform/devices/musa/ipc_wrapper.py](). 

The MUSA handle transfer path is strictly fail-closed:
1. Controlled by the environment variable `LMCACHE_MUSA_HANDLE_TRANSFER` (`ENV_MUSA_HANDLE_TRANSFER`) [lmcache/v1/platform/devices/musa/ipc_wrapper.py]().
2. Verified via `is_torch_musa_available()`, which dynamically imports `torch_musa` and tests for `export_tensor` and `open_tensor` symbols under `torch.musa.ipc` [lmcache/v1/platform/devices/musa/ipc_wrapper.py]().
3. Event support validation checks interprocess event creation and handle synchronization methods [lmcache/v1/platform/devices/musa/ipc_wrapper.py]().

Sources: `[lmcache/v1/platform/devices/musa/ipc_wrapper.py]()`, `[tests/v1/platform/devices/musa/test_musa_mp_handle.py]()`

---

## 5. Event IPC Abstraction and Timeline Synchronization

To synchronize asynchronous kernel execution across independent processes without host CPU bottlenecks, LMCache abstracts timeline events through the `EventIPCBackend` protocol [docs/design/v1/platform/base/event_ipc_abstraction.md]().

```mermaid
graph TD
    subgraph "Code Entity Space: Event IPC Abstraction"
        Protocol["EventIPCBackend\n(docs/design/v1/platform/base/event_ipc_abstraction.md)"] --> Default["DefaultEventIPCBackend\n(lmcache/v1/platform/devices/cuda/event_ipc.py)"]
        Protocol --> Musa["MusaEventIPCBackend\n(lmcache/v1/platform/devices/musa/event_ipc.py)"]
        Resolver["get_event_ipc_backend()\n(lmcache/v1/platform/__init__.py)"] --> Protocol
    end
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 3: Event IPC backend abstraction mapping abstract protocols to concrete device implementations (`DefaultEventIPCBackend`, `MusaEventIPCBackend`).*

Sources: `[docs/design/v1/platform/base/event_ipc_abstraction.md]()`, `[lmcache/v1/platform/__init__.py]()`

### Ordering Contract
Cross-process KV cache transfers rely on strict timeline ordering enforced by imported device events:
1. **Worker Recording**: The worker records a producer event on its local stream after writing or reserving KV cache blocks [docs/design/v1/platform/base/event_ipc_abstraction.md]().
2. **Handle Export**: The worker serializes the event handle into `bytes` and transmits it via the wire protocol [docs/design/v1/platform/base/event_ipc_abstraction.md]().
3. **Server Import and Wait**: The server imports the event via `import_event()` and executes `wait_event()` on its transfer stream before reading or writing shared memory [docs/design/v1/platform/base/event_ipc_abstraction.md]().
4. **Completion Signaling**: The server records a completion event, which the worker polls to safely release or reuse cache blocks [docs/design/v1/platform/base/event_ipc_abstraction.md]().

Backends failing to implement true cross-process event handles must raise errors during `check_event_support()` rather than falling back to host synchronization, preventing silent data corruption [docs/design/v1/platform/base/event_ipc_abstraction.md]().

Sources: `[docs/design/v1/platform/base/event_ipc_abstraction.md]()`

---

# Page: Client Library and Worker Transfer

# Client Library and Worker Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/sglang/lmcache-unified-radix-cache.md](docs/design/integration/sglang/lmcache-unified-radix-cache.md)
- [docs/design/v1/multiprocess/kv_event_subscriber.md](docs/design/v1/multiprocess/kv_event_subscriber.md)
- [docs/design/v1/multiprocess/worker_liveness.md](docs/design/v1/multiprocess/worker_liveness.md)
- [lmcache/cli/commands/bench/server_bench/client.py](lmcache/cli/commands/bench/server_bench/client.py)
- [lmcache/integration/atom/multi_process_adapter.py](lmcache/integration/atom/multi_process_adapter.py)
- [lmcache/integration/sglang/unified_lmcache_mp_connector.py](lmcache/integration/sglang/unified_lmcache_mp_connector.py)
- [lmcache/v1/client/heartbeat.py](lmcache/v1/client/heartbeat.py)
- [lmcache/v1/client/worker_transfer.py](lmcache/v1/client/worker_transfer.py)
- [lmcache/v1/multiprocess/engine_context.py](lmcache/v1/multiprocess/engine_context.py)
- [lmcache/v1/multiprocess/modules/lookup.py](lmcache/v1/multiprocess/modules/lookup.py)
- [tests/v1/mp_coordinator/mp_server_harness.py](tests/v1/mp_coordinator/mp_server_harness.py)
- [tests/v1/multiprocess/test_engine_driven_multigroup.py](tests/v1/multiprocess/test_engine_driven_multigroup.py)
- [tests/v1/multiprocess/test_free_locks.py](tests/v1/multiprocess/test_free_locks.py)
- [tests/v1/multiprocess/test_native_state_alias_gpu.py](tests/v1/multiprocess/test_native_state_alias_gpu.py)
- [tests/v1/multiprocess/test_unfull_chunk.py](tests/v1/multiprocess/test_unfull_chunk.py)
- [tests/v1/test_unified_sglang_mp_connector.py](tests/v1/test_unified_sglang_mp_connector.py)

</details>



## Purpose and Scope
The `lmcache/v1/client` package provides the client-side library and worker transfer mechanisms for connecting LLM serving engine workers to the LMCache multiprocess (MP) cache server. This layer handles client configuration loading, synchronous and asynchronous engine-driven KV cache transfer contexts (`EngineDrivenTransferContext`, `AsyncEngineDrivenTransferContext`), LMCache-driven transfers, device-specific IPC wrappers, background heartbeats via `HeartbeatThread`, and asynchronous KV event stream subscriptions (`MPKVEventSubscriber`).

Sources: [lmcache/v1/client/async_engine_driven.py:1-71](), [lmcache/v1/client/heartbeat.py:1-41](), [lmcache/v1/client/worker_transfer.py:1-66]()

## Client Configuration
Client configuration for multiprocess communication is managed through `load_mp_client_config`, parsing YAML configuration files, environment variables (e.g., `LMCACHE_MP_HOST`, `LMCACHE_MP_PORT`), and extra JSON configurations (`LMCACHE_EXTRA_CONFIG`). It governs transport timeouts, heartbeat intervals, and endpoint routing.

Sources: [lmcache/v1/client/worker_transfer.py:133-149]()

## Worker Transfer Contexts and Transfer Mode Routing
`lmcache/v1/client/worker_transfer.py` implements transfer context factories and routing logic between different transfer modes (`MPTransferMode`), supporting `AUTO`, `ENGINE_DRIVEN`, and `LMCACHE_DRIVEN` configurations.

Key functions and classes:
- `_supports_async_primitives()`: Probes whether the device backend supports asynchronous streams, events, and pinned host memory [lmcache/v1/client/worker_transfer.py:69-102]().
- `_build_engine_driven_context()`: Selects between synchronous `EngineDrivenTransferContext` and `AsyncEngineDrivenTransferContext` [lmcache/v1/client/worker_transfer.py:105-131]().
- `_resolve_mode()`: Coerces transfer mode strings or enums, respecting `LMCACHE_MP_TRANSFER_MODE` [lmcache/v1/client/worker_transfer.py:133-149]().
- `_build_lmcache_driven_context()`: Validates and instantiates `LMCacheDrivenTransferContext` [lmcache/v1/client/worker_transfer.py:151-174]().

Sources: [lmcache/v1/client/worker_transfer.py:67-185]()

## Async Engine-Driven Transfer Contexts
`AsyncEngineDrivenTransferContext` in `lmcache/v1/client/async_engine_driven.py` implements a store-only asynchronous transfer path to prevent blocking the forward inference thread during GPU-to-CPU copies and server commits.

Key components:
- Three-phase store pipeline executed in a background `ThreadPoolExecutor`:
  1. **Prepare**: Calls `prepare_store()` to negotiate buffers with the server via ZMQ RPC.
  2. **Gather**: Waits for the forward CUDA event on the copy stream, then enqueues GPU-to-CPU copies into shared memory (SHM) or pinned staging buffers.
  3. **Commit**: Waits for gather completion via recorded CUDA events, performs `commit_store()`, and resolves the asynchronous future.
- `_alloc_pinned_staging()` / `_release_staging()`: Manages a pool of page-locked CPU staging tensors to minimize allocations on the hot path.

Sources: [lmcache/v1/client/async_engine_driven.py:38-163]()

## Heartbeat and Worker Liveness
`HeartbeatThread` in `lmcache/v1/client/heartbeat.py` implements a periodic thread that probes the MP server health using `send_ping()`, carrying the worker's `instance_id` to prevent server-side resource leaks upon unexpected worker termination.

Key mechanisms:
- Periodically calls `send_ping()` with the configured worker `instance_id` or scheduler subscription ID [lmcache/v1/client/heartbeat.py:16-40]().
- Manages adapter health transitions, triggering registered recovery callbacks (`_recover_callback`) when recovering from an unhealthy state [lmcache/v1/client/heartbeat.py:41-172]().

Sources: [lmcache/v1/client/heartbeat.py:1-172]()

## KV Event Subscriber
`MPKVEventSubscriber` in `lmcache/v1/client/kv_event_subscriber.py` provides engine-neutral reception of the multiprocess CPU KV-event stream (`KVEventBatch`).

Key mechanisms:
- Runs a daemon receiver thread (`lmcache-kv-events`) invoking `RequestClient.subscribe_kv_events()`.
- Automatically handles stream drops and reconnections (`_RECONNECT_DELAY = 1.0`), notifying consumers via `KVEventStreamClosed`.
- `drain()`: Extracts pending `KVEventBatch` or `KVEventStreamClosed` updates in source order during callback execution (`on_update`).

Sources: [lmcache/v1/client/kv_event_subscriber.py:1-150]()

## Architectural Diagrams

### Diagram 1: Client Transfer Architecture and Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Client Configuration"] --> B["Transfer Mode Routing"]
        B --> C["Async Engine-Driven Store"]
        B --> D["Heartbeat and Liveness"]
        B --> E["KV Event Subscription"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Config["load_mp_client_config \n lmcache/v1/client/client_config.py"] --> Router["_build_engine_driven_context \n lmcache/v1/client/worker_transfer.py"]
        Router --> AsyncCtx["AsyncEngineDrivenTransferContext \n lmcache/v1/client/async_engine_driven.py"]
        Hb["HeartbeatThread \n lmcache/v1/client/heartbeat.py"] --> Ping["send_ping \n lmcache/v1/client/heartbeat.py"]
        ClientStream["RequestClient.subscribe_kv_events \n lmcache/v1/client/kv_event_subscriber.py"] --> Sub["MPKVEventSubscriber \n lmcache/v1/client/kv_event_subscriber.py"]
    end

    A -.-> Config
    B -.-> Router
    C -.-> AsyncCtx
    D -.-> Hb
    E -.-> Sub
```
Sources: [lmcache/v1/client/async_engine_driven.py:38-163](), [lmcache/v1/client/heartbeat.py:16-172](), [lmcache/v1/client/kv_event_subscriber.py:32-150](), [lmcache/v1/client/worker_transfer.py:67-131]()

### Diagram 2: Async Store Pipeline Flow
```mermaid
sequenceDiagram
    participant Engine as "Forward Inference Thread"
    participant AsyncCtx as "AsyncEngineDrivenTransferContext"
    participant Executor as "ThreadPoolExecutor"
    participant Server as "RequestClient"

    Engine->>AsyncCtx: submit_store() [O(1) Check]
    AsyncCtx->>Executor: Enqueue Prepare, Gather, Commit
    Note over Executor: Phase 1: prepare_store() RPC
    Executor->>Server: prepare_store()
    Server-->>Executor: Buffer Allocation Ack
    Note over Executor: Phase 2: gather GPU->CPU
    Executor->>Executor: Wait for forward stream event & copy tensors
    Note over Executor: Phase 3: commit_store()
    Executor->>Server: commit_store()
    Server-->>Executor: Commit Complete
    Executor-->>AsyncCtx: Resolve MessagingFuture
```
Sources: [lmcache/v1/client/async_engine_driven.py:38-111]()

---

# Page: Distributed Storage (L1/L2)

# Distributed Storage (L1/L2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/l1_manager/l1-manager-types.md](docs/design/v1/distributed/l1_manager/l1-manager-types.md)
- [docs/design/v1/distributed/l2_adapters/overall.md](docs/design/v1/distributed/l2_adapters/overall.md)
- [docs/design/v1/distributed/memory_tags.md](docs/design/v1/distributed/memory_tags.md)
- [lmcache/v1/distributed/api.py](lmcache/v1/distributed/api.py)
- [lmcache/v1/distributed/config.py](lmcache/v1/distributed/config.py)
- [lmcache/v1/distributed/l1_manager/shadow.py](lmcache/v1/distributed/l1_manager/shadow.py)
- [lmcache/v1/distributed/memory_manager/__init__.py](lmcache/v1/distributed/memory_manager/__init__.py)
- [lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py](lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py)
- [lmcache/v1/memory_management.py](lmcache/v1/memory_management.py)
- [tests/v1/distributed/borrowing_mock.py](tests/v1/distributed/borrowing_mock.py)
- [tests/v1/distributed/test_multi_l1_serving.py](tests/v1/distributed/test_multi_l1_serving.py)
- [tests/v1/distributed/test_prefetch_controller.py](tests/v1/distributed/test_prefetch_controller.py)
- [tests/v1/distributed/test_shadow_l1_manager.py](tests/v1/distributed/test_shadow_l1_manager.py)

</details>



## Purpose and Scope

The `StorageManager` serves as the central coordination layer for multi-tier cache storage in LMCache's multiprocess (MP) mode [lmcache/v1/distributed/storage_manager.py:2-4](). It integrates local fast memory (L1) and various persistent L2 storage backends into a unified system, managing asynchronous data flow, consistency, locking, and eviction policies [lmcache/v1/distributed/storage_manager.py:131-182]().

This page provides a high-level overview of the tiered storage architecture, encompassing the L1 memory tier, L2 persistent adapters, background controllers for prefetching, storing, and eviction, and serialization/serde pipelines. Detailed technical specifics are delegated to child pages:

- [L1 Manager and Memory Tier](#6.1) — L1Manager, TTL locks, DRAM/devdax/GDS L1 memory managers, reserve/finish read/write flows and memory tags.
- [Storage Manager and Controllers](#6.2) — DistributedStorageManager, prefetch controller and policies, store controller/write policy, eviction controller, quota manager and adapter lifecycle.
- [L2 Adapters](#6.3) — Overview of the L2 adapter interface, factory, reconfiguration, serde wrappers and fault injection. Links to child pages for adapter families.
- [Serialization, Compression and Codecs](#6.4) — L2 serde pipeline, CacheGen arithmetic coding, fp8/quantization codecs, key/namespace codecs and kv_codec formats.

Sources: [lmcache/v1/distributed/storage_manager.py:2-4](), [lmcache/v1/distributed/storage_manager.py:131-182]()

---

## Architectural Overview

The tiered storage architecture coordinates operations between local memory (`L1ManagerInterface`) and external/persistent storage backends (`L2AdapterInterface`) [lmcache/v1/distributed/storage_manager.py:148-182](). Background controller loops handle prefetching, writing, and eviction asynchronously using event notification file descriptors (`eventfds`) [docs/design/v1/distributed/l2_adapters/overall.md:35-38]().

Title: Storage Orchestration Code Entity Architecture
```mermaid
flowchart TD
    SM["StorageManager (storage_manager.py)"]
    L1["L1ManagerInterface (internal_api.py)"]
    PC["PrefetchController (prefetch_controller.py)"]
    SC["StoreController (store_controller.py)"]
    L2["L2AdapterInterface (base.py)"]
    QM["QuotaManager (quota_manager.py)"]
    L1E["L1EvictionController (eviction_controller.py)"]

    SM -->|"creates"| L1
    SM -->|"spawns"| PC
    SM -->|"spawns"| SC
    SM -->|"manages"| QM
    PC -->|"locks and admits"| L1
    PC -->|"reads from"| L2
    SC -->|"subscribes to L1"| L1
    SC -->|"writes to"| L2
    L1E -->|"evicts from"| L1
```

Sources: [lmcache/v1/distributed/storage_manager.py:148-182](), [lmcache/v1/distributed/storage_controllers/prefetch_controller.py:3-17](), [lmcache/v1/distributed/storage_controllers/store_controller.py:3-158]()

---

## 6.1 L1 Manager and Memory Tier

The L1 tier is managed by implementations of `L1ManagerInterface`, providing object lifecycle state machines for cached memory chunks [docs/design/v1/distributed/l1_manager/l1-manager-types.md:3-6](). It differentiates between resident objects and staging objects across distinct storage media such as pinned host DRAM (`DramL1Manager`), Device-DAX arenas (`DevDaxL1Manager`), and GPUDirect Storage (GDS) slabs (`GdsL1Manager`) [docs/design/v1/distributed/l1_manager/l1-manager-types.md:9-15](). Concurrency relies on `TTLLock` primitives for fine-grained write and read locks [lmcache/v1/distributed/l1_manager/shadow.py:10-10]().

For deep technical details, reserve/finish flows, and TTL locking semantics, see [L1 Manager and Memory Tier](#6.1).

Sources: [docs/design/v1/distributed/l1_manager/l1-manager-types.md:3-15](), [lmcache/v1/distributed/l1_manager/shadow.py:10-10]()

---

## 6.2 Storage Manager and Controllers

The `StorageManager` instantiates and coordinates specialized controllers that manage asynchronous data movement [lmcache/v1/distributed/storage_manager.py:131-182](). 

- **PrefetchController**: Executes two-phase lookup-and-load pipelines from L2 adapters into L1 [docs/design/v1/distributed/l2_adapters/overall.md:20-28]().
- **StoreController**: Listens for L1 write completions and asynchronously replicates data to L2 backends [docs/design/v1/distributed/l2_adapters/overall.md:20-28]().
- **Eviction Controllers**: Maintain watermarks and evict items based on policies like LRU or ARC [lmcache/v1/distributed/config.py:131-133]().
- **QuotaManager**: Enforces capacity allocations across namespaces [lmcache/v1/distributed/storage_manager.py:57]().

Title: Prefetch and Store Controller Sequence
```mermaid
sequenceDiagram
    participant SM as "StorageManager (storage_manager.py)"
    participant PC as "PrefetchController (prefetch_controller.py)"
    participant L1 as "L1Manager (base.py)"
    participant L2 as "L2AdapterInterface (base.py)"

    SM->>PC: "submit_prefetch_task(spec)"
    PC->>L1: "reserve_read() / reserve_write()"
    PC->>L2: "submit_lookup_and_lock_task()"
    L2-->>PC: "query_lookup_and_lock_result()"
    PC->>L2: "submit_load_task(keys, objs)"
    L2-->>PC: "query_load_result()"
```

Sources: [lmcache/v1/distributed/storage_manager.py:131-182](), [docs/design/v1/distributed/l2_adapters/overall.md:20-28]()

For detailed control loops, dynamic adapter registration (`add_l2_adapter`, `delete_l2_adapter`), and policies, see [Storage Manager and Controllers](#6.2).

---

## 6.3 L2 Adapters

Persistent storage backends implement `L2AdapterInterface` [docs/design/v1/distributed/l2_adapters/overall.md:32-37](). Adapters expose asynchronous handles with separate event file descriptors for stores, lookups, and loads [docs/design/v1/distributed/l2_adapters/overall.md:35-38](). 

The adapter ecosystem spans native C++ connectors (`csrc/storage_backends`), cloud/remote adapters (S3, Mooncake, NIXL), and raw block or Device-DAX adapters (`DaxL2Adapter`) [docs/design/v1/distributed/memory_tags.md:110-119](). Reconfiguration and fault injection are wrapped via `SerdeL2AdapterWrapper` [docs/design/v1/distributed/memory_tags.md:119-119]().

For adapter families, factory patterns, and reconfiguration flows, see [L2 Adapters](#6.3).

Sources: [docs/design/v1/distributed/l2_adapters/overall.md:32-38](), [docs/design/v1/distributed/memory_tags.md:110-119]()

---

## 6.4 Serialization, Compression and Codecs

Data crossing the L2 boundary is processed by the serialization pipeline (`create_serde_processor`) [lmcache/v1/distributed/storage_manager.py:58](). This layer handles:
- Object serialization and deserialization wrappers.
- CacheGen arithmetic coding and compression codecs.
- FP8 and quantization codecs for KV cache compaction.
- Key and namespace codecs mapping `ObjectKey` structures to backend-specific identifiers [lmcache/v1/distributed/api.py:204-209]().

For codec implementations and format layouts, see [Serialization, Compression and Codecs](#6.4).

Sources: [lmcache/v1/distributed/storage_manager.py:58](), [lmcache/v1/distributed/api.py:204-209]()

---

# References to Child Pages

- [L1 Manager and Memory Tier](#6.1)
- [Storage Manager and Controllers](#6.2)
- [L2 Adapters](#6.3)
- [Serialization, Compression and Codecs](#6.4)

---

# Page: L1 Manager and Memory Tier

# L1 Manager and Memory Tier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/l1_manager/l1-manager-types.md](docs/design/v1/distributed/l1_manager/l1-manager-types.md)
- [docs/design/v1/distributed/memory_tags.md](docs/design/v1/distributed/memory_tags.md)
- [lmcache/v1/distributed/api.py](lmcache/v1/distributed/api.py)
- [lmcache/v1/distributed/l1_manager/shadow.py](lmcache/v1/distributed/l1_manager/shadow.py)
- [lmcache/v1/distributed/memory_manager/__init__.py](lmcache/v1/distributed/memory_manager/__init__.py)
- [lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py](lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py)
- [lmcache/v1/memory_management.py](lmcache/v1/memory_management.py)
- [tests/cli/commands/bench/engine_bench/test_stats.py](tests/cli/commands/bench/engine_bench/test_stats.py)
- [tests/cli/commands/bench/engine_bench/workloads/test_kv_tier_pressure.py](tests/cli/commands/bench/engine_bench/workloads/test_kv_tier_pressure.py)
- [tests/cli/commands/bench/engine_bench/workloads/test_multi_round_chat.py](tests/cli/commands/bench/engine_bench/workloads/test_multi_round_chat.py)
- [tests/v1/distributed/borrowing_mock.py](tests/v1/distributed/borrowing_mock.py)
- [tests/v1/distributed/test_l1_manager.py](tests/v1/distributed/test_l1_manager.py)
- [tests/v1/distributed/test_l1_memory_manager.py](tests/v1/distributed/test_l1_memory_manager.py)
- [tests/v1/distributed/test_shadow_l1_manager.py](tests/v1/distributed/test_shadow_l1_manager.py)
- [tests/v1/distributed/test_valkey_worker_pool.py](tests/v1/distributed/test_valkey_worker_pool.py)
- [tests/v1/lmcache_native/test_bitmap.py](tests/v1/lmcache_native/test_bitmap.py)
- [tests/v1/lmcache_native/test_ttl_lock.py](tests/v1/lmcache_native/test_ttl_lock.py)
- [tests/v1/multiprocess/test_session.py](tests/v1/multiprocess/test_session.py)

</details>



## Purpose and Scope

This page explains in technical detail the implementation and roles of the `BaseL1Manager`, its medium-specific subclasses (`DramL1Manager`, `DevDaxL1Manager`, `GdsL1Manager`, and `ShadowL1Manager`), and the `TTLLock`-based state machine in LMCache (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-165]()`, `[lmcache/v1/distributed/l1_manager/shadow.py:1-66]()`). It covers concurrency and lifecycle management of L1 cache objects, reserve/finish read and write operations, integration with L1 memory managers, memory tags, residency, and temporary or borrowed object handling (`[docs/design/v1/distributed/memory_tags.md:1-153]()`, `[tests/v1/distributed/test_shadow_l1_manager.py:1-134]()`).

This is a leaf page focused on LMCache's distributed storage manager subsystem dealing primarily with L1 tier locking, object lifecycle, and memory allocation (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-30]()`).

Sources:  
`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-165]()`  
`[docs/design/v1/distributed/memory_tags.md:1-153]()`  
`[lmcache/v1/distributed/l1_manager/shadow.py:1-66]()`  

---

## Architecture Overview and Code Entity Space Bridge

The L1 manager subsystem is structured around a base object-lifecycle state machine (`BaseL1Manager`) with one subclass per memory medium (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-17]`). Every subclass implements `L1ManagerInterface` and delegates memory management to concrete implementations like `L1MemoryManager`, `DevDaxL1MemoryManager`, `GDSL1MemoryManager`, or `ShadowL1MemoryManager` (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:41-60]`, `[lmcache/v1/distributed/memory_manager/__init__.py:1-38]()`).

Synchronization is anchored by a re-entrant lock (`threading.RLock`) protecting the object state maps and staging structures (`[lmcache/v1/distributed/l1_manager/shadow.py:84-87]()`). Every resident and staging object is bound to two atomic `TTLLock` instances (`[lmcache/v1/distributed/l1_manager/shadow.py:150-155]()`):
- `write_lock`: Exclusive writer reservation used during staging.
- `read_lock`: Multi-reader concurrency lock with time-to-live (TTL) expiry.

### Diagram: L1Manager Code Entity Space Integration

```mermaid
graph TB
    subgraph "External Callers"
        SM["StorageManager (storage_manager.py)"]
        PC["PrefetchController (prefetch_controller.py)"]
        SC["StoreController (store_controller.py)"]
        EC["L1EvictionController (eviction.py)"]
    end
    
    subgraph "lmcache/v1/distributed/l1_manager"
        Base["BaseL1Manager (base.py)"]
        Dram["DramL1Manager (dram.py)"]
        DevDax["DevDaxL1Manager (devdax.py)"]
        Gds["GdsL1Manager (gds.py)"]
        Shadow["ShadowL1Manager (shadow.py)"]
    end
    
    subgraph "Memory Managers"
        MemMgr["L1MemoryManager (l1_memory_manager.py)"]
        DevDaxMgr["DevDaxL1MemoryManager (devdax_l1_memory_manager.py)"]
        GdsMgr["GDSL1MemoryManager (gds_l1_memory_manager.py)"]
        ShadowMgr["ShadowL1MemoryManager (shadow_l1_memory_manager.py)"]
    end

    SM -->|"reserve_write/finish_write"| Base
    PC -->|"reserve_read/finish_read"| Base
    SC -->|"on_l1_keys_write_finished"| Base
    EC -->|"get_eviction_candidates"| Base

    Base <|-- Dram
    Base <|-- DevDax
    Base <|-- Gds
    Base <|-- Shadow

    Dram --> MemMgr
    DevDax --> DevDaxMgr
    Gds --> GdsMgr
    Shadow --> ShadowMgr
```

Sources:  
`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-60]()`, `[lmcache/v1/distributed/memory_manager/__init__.py:1-38]()`

---

## L1 Manager Types and Mediums

Each L1 manager instance has exactly one medium, named by its `backend_type` (`L1BackendType`: `DRAM`, `DEVDAX`, or `GDS`), with a unified capacity compartment and intrinsic memory tags (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:18-31]()`):

| File | Class | Medium | `backend_type` | Memory tags |
|---|---|---|---|---|
| `base.py` | `BaseL1Manager` | (abstract) | abstract | abstract |
| `dram.py` | `DramL1Manager` | pinned host DRAM (`L1MemoryManager`) | `DRAM` | `(DRAM, LOCAL)` |
| `devdax.py` | `DevDaxL1Manager` | Device-DAX arenas (`DevDaxL1MemoryManager`) | `DEVDAX` | `(CXL, LOCAL)` |
| `gds.py` | `GdsL1Manager` | NVMe slab via GPUDirect Storage (`GDSL1MemoryManager`) | `GDS` | `(GDS, LOCAL)` |
| `shadow.py` | `ShadowL1Manager` | none: borrowed views (`ShadowL1MemoryManager`) | borrowed segment's | borrowed segment, `SHADOW` |
| `factory.py` | `create_l1_manager` | picks subclass from `L1ManagerConfig` | — | — |

- **`DramL1Manager`**: Manages pinned host DRAM buffers (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:12]()`).
- **`DevDaxL1Manager`**: Manages Device-DAX arenas (CXL / persistent memory), supporting hot-plug operations (`add_devdax_device`, `remove_devdax_device`) (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:13,51-56]()`).
- **`GdsL1Manager`**: Manages GPUDirect Storage (GDS) slabs for NVMe-backed fast caching (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:14,57-59]()`).
- **`ShadowL1Manager`**: Indexes bytes owned by a peer node (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:15]()`). It holds no local payload; instead, it hands out `BorrowedMemoryObj` placeholders that are bound by a borrowing L2 adapter to a remote lease and a `read_into` transfer routine (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:102-126]()`, `[lmcache/v1/distributed/l1_manager/shadow.py:44-66]()`).

Sources:  
`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-126]()`, `[lmcache/v1/distributed/l1_manager/shadow.py:44-66]()`

---

## L1ObjectState Structure

Each cached object in L1 is represented internally by the `L1ObjectState` dataclass (`[lmcache/v1/distributed/l1_manager/shadow.py:148-155]()`):

| Field | Type | Description |
|---|---|---|
| `memory_obj` | `MemoryObj` | Allocated memory backing the object in L1 memory (`[lmcache/v1/distributed/l1_manager/shadow.py:148]()`). |
| `write_lock` | `TTLLock` | Exclusive writer reservation lock held during staging (`[lmcache/v1/distributed/l1_manager/shadow.py:151]()`). |
| `read_lock` | `TTLLock` | Read lock supporting concurrent readers with TTL (`[lmcache/v1/distributed/l1_manager/shadow.py:152]()`). |
| `is_temporary` | `bool` | Flag indicating whether the object should be deleted upon last reader release (`[lmcache/v1/distributed/l1_manager/shadow.py:153]()`). |

### Class Diagram: L1ObjectState and Dependencies

```mermaid
classDiagram
    class L1ObjectState {
        +MemoryObj memory_obj
        +TTLLock write_lock
        +TTLLock read_lock
        +bool native_is_temporary
    }
    
    class TTLLock {
        +lock()
        +unlock()
        +is_locked() bool
    }
    
    class MemoryObj {
        +metadata: MemoryObjMetadata
    }
    
    L1ObjectState --> MemoryObj
    L1ObjectState --> TTLLock
```

Sources:  
`[lmcache/v1/distributed/l1_manager/shadow.py:148-155]()`

---

## TTLLock-based Lock System

`TTLLock` is a C++ implemented primitive (`[lmcache/v1/distributed/l1_manager/shadow.py:10]()`) featuring automatic expiration semantics. Leases expire after configured TTL intervals to prevent permanent deadlocks caused by abnormal client termination:
- `write_ttl_seconds`: Controls write lock expiration timeouts (`[lmcache/v1/distributed/l1_manager/shadow.py:107]()`).
- `read_ttl_seconds`: Controls read lock expiration timeouts (`[lmcache/v1/distributed/l1_manager/shadow.py:108]()`).

Sources:  
`[lmcache/v1/distributed/l1_manager/shadow.py:10-11, 107-108]()`

---

## Object Lifecycle State Machine

Objects transition through states managed by explicit `reserve_*` and `finish_*` API calls (`[lmcache/v1/distributed/l1_manager/shadow.py:115-165]()`).

### Diagram: Object State Transitions and Code Methods

```mermaid
stateDiagram-v2
    [*] --> None
    None --> WriteLocked: "reserve_write(keys, ...)"
    WriteLocked --> None: "delete() or write_lock TTL expire"
    WriteLocked --> Ready: "finish_write(keys)"
    Ready --> WriteLocked: "reserve_write(mode=update)"
    Ready --> ReadLocked1: "reserve_read()"
    ReadLocked1 --> ReadLocked2: "reserve_read()"
    ReadLocked2 --> ReadLockedN: "reserve_read()"
    ReadLockedN --> ReadLocked2: "finish_read()"
    ReadLocked2 --> ReadLocked1: "finish_read()"
    ReadLocked1 --> Ready: "finish_read()"
    Ready --> [*]: "delete()"
    ReadLocked1 --> [*]: "finish_read() if is_temporary"
```

### State Definitions

- **None**: Object is not present in resident storage (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:80-90]()`).
- **WriteLocked (Staging)**: Staged by a single writer under a specific tag; readers cannot observe staging objects (`[lmcache/v1/distributed/l1_manager/shadow.py:122-158]()`).
- **Ready (Resident)**: Object is admitted into resident storage and available for read operations (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:111-115]()`).
- **ReadLocked**: Object is currently held by reader references (`[docs/design/v1/distributed/l1_manager/shadow.py:161-165]()`).
- **Temporary Objects**: Objects marked with `is_temporary=True` are purged immediately when their read count reaches zero (`[lmcache/v1/distributed/l1_manager/shadow.py:153-154]()`).

Sources:  
`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:80-126]()`, `[lmcache/v1/distributed/l1_manager/shadow.py:115-165]()`

---

## Core Locking and Lifecycle Operations

All operations are synchronized via decorators or re-entrant locks (`[lmcache/v1/distributed/l1_manager/shadow.py:84-87, 114]()`).

### reserve_read
Reserves read locks for a batch of keys, incrementing reader reference counts and returning a mapping of keys to `L1OperationResult` (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:105-115]()`).

### finish_read
Releases read locks on supplied keys, decrementing reference counts and purging temporary objects if counts reach zero (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:113-115]()`).

### reserve_write
Allocates staging objects for each key associated with the caller's tag, isolating uncommitted data from readers (`[lmcache/v1/distributed/l1_manager/shadow.py:115-158]()`).

### finish_write
Transitions objects from staging to the resident set, releases write locks, and notifies registered listeners (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:98-101]()`).

### finish_write_and_reserve_read
Performs an atomic transition from write-locked staging to read-locked resident state, utilized by prefetch and borrowing controllers to eliminate race conditions (`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:111-115]()`).

Sources:  
`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:80-126]()`, `[lmcache/v1/distributed/l1_manager/shadow.py:115-165]()`

---

## Memory Tags, Residency, and L1-L2 Affinity

`MemoryTags` defines metadata attributes (`MemorySegment` and `MemoryResidency`) attached to L1 buffers to guide placement and eviction policies (`[docs/design/v1/distributed/memory_tags.md:1-53]()`):
- `MemorySegment`: Identifies physical media types (`VRAM`, `DRAM`, `CXL`, `GDS`, `STORAGE`) (`[docs/design/v1/distributed/memory_tags.md:37-42]()`).
- `MemoryResidency`: Specifies whether buffers are local, remote, or shadow (`LOCAL`, `REMOTE`, `SHADOW`) (`[docs/design/v1/distributed/memory_tags.md:44-47]()`).

L1 managers declare their tags via `get_memory_tags()`, which allows L2 adapters to resolve L1 affinity (`resolve_l1_affinity`) and bind correctly to compatible storage segments (`[docs/design/v1/distributed/memory_tags.md:69-86]()`).

Sources:  
`[docs/design/v1/distributed/memory_tags.md:1-136]()`

---

## Summary

The `BaseL1Manager` subclasses and `TTLLock` system coordinate atomic state transitions, thread-safe staging buffers, and multi-reader concurrency across LMCache's distributed storage tiers. By integrating specialized memory managers for DRAM, Device-DAX, GDS, and shadow borrowing modes, along with rigorous memory tagging and residency rules, the subsystem ensures high-performance, crash-safe KV cache management.

Sources:  
`[docs/design/v1/distributed/l1_manager/l1-manager-types.md:1-165]()`, `[docs/design/v1/distributed/memory_tags.md:1-153]()`

---

# Page: Storage Manager and Controllers

# Storage Manager and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/microbenchmark/isolated_lru_benchmark.py](benchmarks/microbenchmark/isolated_lru_benchmark.py)
- [docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md](docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md)
- [lmcache/v1/distributed/eviction_policy/isolated_lru.py](lmcache/v1/distributed/eviction_policy/isolated_lru.py)
- [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py](lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py)
- [lmcache/v1/mp_coordinator/http_apis/cache_api.py](lmcache/v1/mp_coordinator/http_apis/cache_api.py)
- [lmcache/v1/mp_coordinator/utils/encoding.py](lmcache/v1/mp_coordinator/utils/encoding.py)
- [lmcache/v1/multiprocess/cache_control/prefetch_service.py](lmcache/v1/multiprocess/cache_control/prefetch_service.py)
- [tests/v1/distributed/test_isolated_lru_eviction_policy.py](tests/v1/distributed/test_isolated_lru_eviction_policy.py)
- [tests/v1/distributed/test_native_connector_l2_adapter.py](tests/v1/distributed/test_native_connector_l2_adapter.py)
- [tests/v1/distributed/test_prefetch_task_spec.py](tests/v1/distributed/test_prefetch_task_spec.py)

</details>



The Storage Manager and Controllers form the core orchestration and background execution engine for LMCache’s distributed multi-tier storage architecture (`lmcache/v1/distributed/`) [storage_manager.py](). At the center is `StorageManager` (`lmcache/v1/distributed/storage_manager.py`), which initializes L1 memory managers, manages L2 storage adapters, and spawns background controllers [lmcache/v1/distributed/storage_manager.py:131-184](). These background controllers—including the `StoreController`, `PrefetchController`, `L1EvictionController`, and `L2EvictionController`—operate asynchronously to handle data promotion, demotion, memory watermarks, and tenant quota enforcement without impacting serving engine latency [storage_controllers/store_controller.py:35-38](), [storage_controllers/eviction_controller.py:36-86]().

---

## Distributed Storage Manager (`StorageManager`)

The `StorageManager` class (`lmcache/v1/distributed/storage_manager.py`) is the primary coordinator for multi-tier storage in multiprocess (MP) mode. It initializes configured L1 managers (such as `DramL1Manager` or `DevDaxL1Manager`), sets up affinity-bound storage controllers, and maintains thread-safe registries for L2 adapters and listeners [lmcache/v1/distributed/storage_manager.py:131-182]().

### Title: Storage Manager and Controller Coordination Architecture
```mermaid
graph TB
    subgraph "StorageManager Coordination"
        SM["StorageManager lmcache/v1/distributed/storage_manager.py"]
        L1M["L1ManagerInterface lmcache/v1/distributed/l1_manager.py"]
        QM["QuotaManager lmcache/v1/distributed/quota_manager.py"]
    end

    subgraph "Background Controllers"
        SC["StoreController lmcache/v1/distributed/storage_controllers/store_controller.py"]
        PC["PrefetchController lmcache/v1/distributed/storage_controllers/prefetch_controller.py"]
        L1EC["L1EvictionController lmcache/v1/distributed/storage_controllers/eviction_controller.py"]
        L2EC["L2EvictionController lmcache/v1/distributed/storage_controllers/eviction_controller.py"]
    end

    subgraph "Storage Backends"
        L2A["L2AdapterInterface lmcache/v1/distributed/l2_adapters/base.py"]
    end

    SM -->|"initializes and owns"| L1M
    SM -->|"starts"| SC
    SM -->|"starts"| PC
    SM -->|"manages"| QM
    SM -->|"starts"| L1EC
    SM -->|"starts"| L2EC

    SC -->|"reserve_read / finish_read"| L1M
    SC -->|"submit_store_task"| L2A
    
    PC -->|"lookup and load"| L2A
    PC -->|"reserve_write / finish_write"| L1M

    L1EC -->|"delete"| L1M
    L2EC -->|"evict keys"| L2A
```
Sources: [lmcache/v1/distributed/storage_manager.py:93-170](), [lmcache/v1/distributed/storage_controllers/store_controller.py:196-210](), [lmcache/v1/distributed/storage_controllers/prefetch_controller.py:28-182]()

---

## Natural Language to Code Entity Mappings

To bridge high-level functional concepts with concrete code symbols, the following two mapping diagrams associate system roles with their implementing classes, methods, and files.

### Title: Core Storage Management Code Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Multi-Tier Storage Orchestrator"]
        B["Asynchronous L2 Store Pipeline"]
        C["Asynchronous Prefetch Service"]
        D["Tenant Quota Enforcement"]
    end

    subgraph "Code Entity Space"
        E["StorageManager lmcache/v1/distributed/storage_manager.py"]
        F["StoreController lmcache/v1/distributed/storage_controllers/store_controller.py"]
        G["PrefetchController lmcache/v1/distributed/storage_controllers/prefetch_controller.py"]
        H["QuotaManager lmcache/v1/distributed/quota_manager.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [lmcache/v1/distributed/storage_manager.py:131-184](), [lmcache/v1/distributed/storage_controllers/store_controller.py:35-38](), [lmcache/v1/distributed/storage_controllers/prefetch_controller.py:36-45](), [lmcache/v1/distributed/quota_manager.py:37-138]()

### Title: Eviction and Policy Code Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Tier-1 L1 Eviction Monitor"]
        B["Tier-2 L2 Eviction Monitor"]
        C["Tenant-Isolated LRU Eviction"]
        D["Store and Write Policies"]
    end

    subgraph "Code Entity Space"
        E["L1EvictionController lmcache/v1/distributed/storage_controllers/eviction_controller.py"]
        F["L2EvictionController lmcache/v1/distributed/storage_controllers/eviction_controller.py"]
        G["IsolatedLRUEvictionPolicy lmcache/v1/distributed/eviction_policy/isolated_lru.py"]
        H["DefaultStorePolicy lmcache/v1/distributed/storage_controllers/store_policy.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [lmcache/v1/distributed/storage_controllers/eviction_controller.py:36-193](), [lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-46](), [lmcache/v1/distributed/storage_controllers/store_policy.py:18-26]()

---

## StoreController and Write Policy

The `StoreController` (`lmcache/v1/distributed/storage_controllers/store_controller.py`) asynchronously propagates completed L1 writes to one or more L2 adapters to ensure durability and capacity extension.

### Implementation and Data Flow
- **`StoreListener` Registration:** The controller registers a listener with `L1Manager` to receive notifications (`on_l1_keys_write_finished`) whenever L1 finishes writing new cache keys [tests/v1/distributed/test_store_controller.py:174-177]().
- **Event-Driven Loop:** Runs a background thread using a `select.poll()` loop waiting on completion eventfds [tests/v1/distributed/test_store_controller.py:199-210]().
- **Locking & Pinning:** Reserves L1 read locks (`reserve_read`) before dispatching L2 store tasks to pin buffers and prevent premature eviction.
- **Task Submission:** Calls `submit_store_task` on target L2 adapters [native_connector_l2_adapter.py]().
- **Completion & Cleanup:** Upon completion, releases L1 read locks (`finish_read`) and evaluates the active store policy for optional post-store L1 deletion.

### Title: Asynchronous Store Task Sequence
```mermaid
sequenceDiagram
    participant L1 as "L1Manager"
    participant SL as "StoreListener"
    participant SC as "StoreController"
    participant L2 as "L2AdapterInterface"
    
    Note over L1,L2: "Background Store Loop"
    L1->>SL: "on_l1_keys_write_finished(keys)"
    SL->>SC: "signal event_fd"
    
    SC->>L1: "reserve_read(keys)"
    SC->>L2: "submit_store_task(keys, MemoryObjs)"
    L2-->>SC: "signal store_event_fd on completion"
    SC->>L2: "pop_completed_store_tasks()"
    SC->>L1: "finish_read(keys)"
    SC->>L1: "optionally delete keys"
```
Sources: [tests/v1/distributed/test_store_controller.py:174-210](), [lmcache/v1/distributed/storage_controllers/store_controller.py:35-38]()

### Store Policies
Store policies (`lmcache/v1/distributed/storage_controllers/store_policy.py`) govern target adapter selection and L1 post-store cleanup:
- **`DefaultStorePolicy`**: Stores all keys to all L2 adapters and retains L1 residency for hot access [lmcache/v1/distributed/storage_controllers/store_policy.py:113-117]().
- **`BufferOnlyStorePolicy`**: Stores to L2 adapters but immediately purges keys from L1 after store completion [lmcache/v1/distributed/storage_controllers/store_policy.py:152-158]().

Sources: [lmcache/v1/distributed/storage_controllers/store_policy.py:28-61]()

---

## Prefetch Controller and Policies

The `PrefetchController` (`lmcache/v1/distributed/storage_controllers/prefetch_controller.py`) orchestrates asynchronous data preloading from L2 adapters into L1 memory based on incoming request prefixes and token patterns.

### Prefetch Task Specifications & Policies
- **`PrefetchTaskSpec`**: Defines grouped object keys (`GroupedObjectKeys`), memory layouts (`MemoryLayoutDesc`), sliding window constraints (`AttnWindowDesc`), and prefetching policies (`prefix` or `full`) [tests/v1/distributed/test_prefetch_task_spec.py:19-54]().
- **Fetching Policies**: Pluggable policies determine how cache lookup misses and partial matches are resolved across tiered storage backends.
- **Data Flow (`PrefetchService`)**: When a prefetch request is submitted via `PrefetchService` (`lmcache/v1/multiprocess/cache_control/prefetch_service.py`), tokens are resolved into grouped object keys, L2 adapters are queried, L1 write reserves (`reserve_write`) are allocated, and data is loaded into L1 buffers [prefetch_service.py:36-116]().

Sources: [tests/v1/distributed/test_prefetch_task_spec.py:93-112](), [lmcache/v1/multiprocess/cache_control/prefetch_service.py:36-116]()

---

## Eviction Controllers and Policies

LMCache implements eviction via specialized controllers (`L1EvictionController` and `L2EvictionController`) in `lmcache/v1/distributed/storage_controllers/eviction_controller.py`.

### Eviction Mechanics
- **Watermark Monitoring:** Controllers run daemon threads polling tier memory usage [lmcache/v1/distributed/storage_controllers/eviction_controller.py:45-59](). When usage crosses `trigger_watermark`, eviction actions are computed.
- **`L1EvictionController`:** Evaluates L1 usage, consults the L1 eviction policy while skipping locked/active keys, and invokes `L1Manager.delete()` [lmcache/v1/distributed/storage_controllers/eviction_controller.py:88-200]().
- **`L2EvictionController`:** Tracks usage per adapter via `L2AdapterEvictionState`, invokes adapter deletion APIs, and honors tenant `cache_salt` boundaries [isolated_lru.py:36-50]().

### Eviction Policies (`lmcache/v1/distributed/eviction_policy/`)
| Eviction Policy | Implementation | Description |
|---|---|---|
| **LRU** | `LRUEvictionPolicy` | Tracks recency via `OrderedDict`, evicting least recently used keys first [lru.py](). |
| **ARC** | `ARCEvictionPolicy` | Adaptive Replacement Cache balancing recency and frequency [arc.py](). |
| **IsolatedLRU** | `IsolatedLRUEvictionPolicy` | Scopes eviction per tenant (`cache_salt`) across separate `OrderedDict` buckets to prevent noisy neighbor starvation [isolated_lru.py:36-67](). |
| **noop** | `NoOpEvictionPolicy` | Disables eviction tracking entirely [noop.py](). |

Sources: [lmcache/v1/distributed/storage_controllers/eviction_controller.py:36-193](), [lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-67]()

---

## Quota Manager and Tenant Isolation

The `QuotaManager` (`lmcache/v1/distributed/quota_manager.py`) maintains thread-safe resource byte quotas mapped against tenant identifiers (`cache_salt`) [quota_manager.py:37-138]().
- Enforces multi-tenant isolation by restricting the maximum cache volume a specific client namespace can occupy.
- Integrates with isolation-aware eviction policies (`IsolatedLRUEvictionPolicy`) to trigger scoped eviction when a tenant exceeds its allocated byte ceiling [isolated_lru.py:118-161]().
- Supports dynamic runtime updates (set, delete, and clear operations) that take effect during subsequent eviction cycles.

Sources: [lmcache/v1/distributed/quota_manager.py:10-138](), [lmcache/v1/distributed/eviction_policy/isolated_lru.py:118-161]()

---

## Adapter Lifecycle and Runtime Reconfiguration

`StorageManager` supports dynamic runtime addition and removal of L2 adapters (`add_l2_adapter`, `delete_l2_adapter`) without restarting the multiprocessing cache server [tests/v1/distributed/test_runtime_adapters.py:3-10]().

- **Stable Identifiers:** Each L2 adapter is assigned an immutable stable integer index (`adapter_id`), ensuring consistent metrics and request routing during reconfigurations [tests/v1/distributed/test_runtime_adapters.py:85-96]().
- **Graceful Draining:** When an adapter removal is requested (`request_remove_adapter`), the store and prefetch controllers drain in-flight tasks before releasing resources and detaching the adapter [tests/v1/distributed/test_runtime_adapters.py:188-202]().

Sources: [lmcache/v1/distributed/storage_manager.py:131-182](), [tests/v1/distributed/test_runtime_adapters.py:1-118]()

---

## L1Manager Object State Machine

To ensure data consistency and prevent race conditions during concurrent reads, writes, and evictions, `L1Manager` enforces an internal object state machine:

### Title: L1Manager Object State Machine
```mermaid
stateDiagram-v2
    direction TB
    [*] --> "None"
    "None" --> "WriteLocked" : "L1Manager.reserve_write(key, tag)"
    "WriteLocked" --> "Ready" : "L1Manager.finish_write(keys)"
    "Ready" --> "ReadLocked" : "L1Manager.reserve_read(keys)"
    "ReadLocked" --> "Ready" : "L1Manager.finish_read(keys)"
    "Ready" --> [*] : "L1Manager.delete(keys)"
```
Sources: [lmcache/v1/distributed/l1_manager.py:128-188](), [tests/v1/distributed/test_store_controller.py:100-124]()

---

## References

- StorageManager coordination and lifecycle: [lmcache/v1/distributed/storage_manager.py:93-170]()
- StoreController and StoreListener async writing: [lmcache/v1/distributed/storage_controllers/store_controller.py:35-38](), [tests/v1/distributed/test_store_controller.py:174-210]()
- StorePolicy implementations: [lmcache/v1/distributed/storage_controllers/store_policy.py:10-56]()
- Prefetch controller task specifications & service: [tests/v1/distributed/test_prefetch_task_spec.py:19-54](), [lmcache/v1/multiprocess/cache_control/prefetch_service.py:36-116]()
- EvictionController logic and watermark monitoring: [lmcache/v1/distributed/storage_controllers/eviction_controller.py:30-195]()
- Eviction policies including IsolatedLRU: [lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-161]()
- QuotaManager per-user quota enforcement: [lmcache/v1/distributed/quota_manager.py:10-138]()
- Runtime L2 adapter reconfiguration and draining: [tests/v1/distributed/test_runtime_adapters.py:1-118]()
- L1Manager object state transitions: [lmcache/v1/distributed/l1_manager.py:128-188]()

---

# Page: L2 Adapters

# L2 Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md](docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md)
- [docs/design/v1/distributed/l2_adapters/overall.md](docs/design/v1/distributed/l2_adapters/overall.md)
- [lmcache/v1/distributed/config.py](lmcache/v1/distributed/config.py)
- [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py](lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py)
- [tests/v1/distributed/test_multi_l1_serving.py](tests/v1/distributed/test_multi_l1_serving.py)
- [tests/v1/distributed/test_native_connector_l2_adapter.py](tests/v1/distributed/test_native_connector_l2_adapter.py)
- [tests/v1/distributed/test_prefetch_controller.py](tests/v1/distributed/test_prefetch_controller.py)

</details>



## Purpose and Scope
This page documents the L2 adapter abstraction and its concrete implementations within LMCache's multi-tier storage architecture. Level 2 (L2) storage functions as the secondary, typically remote or persistent, cache layer [lmcache/v1/distributed/l2_adapters/base.py:119-129](). The L2 adapter abstraction provides a non-blocking, event-driven interface that enables LMCache to interact with diverse storage backends—ranging from local filesystems, raw block devices, and S3 buckets to high-performance DMA/RDMA stores [lmcache/v1/distributed/l2_adapters/base.py:80-119]().

As a parent page, this document provides a high-level overview of the L2 adapter interface, factory registry, configuration parsing, serde wrappers, and fault injection, while delegating concrete backend details to its child pages:
- **Native C++ Connectors**: For details, see [Native C++ Connectors](#6.3.1).
- **Remote and Cloud L2 Adapters**: For details, see [Remote and Cloud L2 Adapters](#6.3.2).
- **Raw Block, DAX and Plugin Adapters**: For details, see [Raw Block, DAX and Plugin Adapters](#6.3.3).

Sources: `lmcache/v1/distributed/l2_adapters/base.py:80-129`

---

## L2 Adapter Interface

All L2 adapters implement the `L2AdapterInterface` abstract base class defined in `lmcache/v1/distributed/l2_adapters/base.py` [lmcache/v1/distributed/l2_adapters/base.py:80-119](). This interface is designed for non-blocking, polling-based I/O across three primary operations: **Store**, **Lookup and Lock**, and **Load** [lmcache/v1/distributed/l2_adapters/base.py:84-105]().

### Event-Driven Design
To support efficient polling in background controller threads, each adapter exposes three distinct Linux event file descriptors (`eventfd`) [lmcache/v1/distributed/l2_adapters/base.py:147-150](). These must be distinct to prevent poll-based dispatch misrouting [lmcache/v1/distributed/l2_adapters/base.py:150-154]():
*   **Store Event FD**: Signaled via `get_store_event_fd()` when a batch of store tasks completes [lmcache/v1/distributed/l2_adapters/base.py:157-169]().
*   **Lookup and Lock Event FD**: Signaled via `get_lookup_and_lock_event_fd()` when key existence check and L2-side pinning finishes [lmcache/v1/distributed/l2_adapters/base.py:172-180]().
*   **Load Event FD**: Signaled via `get_load_event_fd()` when data transfer from L2 into L1 memory buffers completes [lmcache/v1/distributed/l2_adapters/base.py:183-195]().

### Key Operations
| Operation | Method | Description |
| :--- | :--- | :--- |
| **Store** | `submit_store_task` | Asynchronously transfers `MemoryObj` data from L1 to L2 [lmcache/v1/distributed/l2_adapters/base.py:206-218](). |
| **Lookup** | `submit_lookup_and_lock_task` | Atomically checks key existence and "locks" (pins) the object in L2 to prevent eviction during prefetch [lmcache/v1/distributed/l2_adapters/base.py:238-249](). |
| **Load** | `submit_load_task` | Transfers data from L2 into provided L1 `MemoryObj` buffers [lmcache/v1/distributed/l2_adapters/base.py:278-290](). |
| **Evict** | `delete` | Removes specific keys from L2 storage [lmcache/v1/distributed/l2_adapters/base.py:315-324](). |

Sources: `lmcache/v1/distributed/l2_adapters/base.py:80-324`

---

## Architecture and Data Flow

L2 adapters are driven by background controllers in multiprocess mode, primarily the `StoreController` and the `PrefetchController`.

### Controller Interaction Diagram
The following diagram bridges the Natural Language space to the Code Entity space for L2 control flows.

**Title: "L2 Adapter Controller Interaction"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StoreOp["Store KV to Remote"]
        LookupOp["Find KV in Remote"]
        LoadOp["Load KV to GPU"]
    end

    subgraph "CodeEntitySpace"
        SC["StoreController"]
        PC["PrefetchController"]
        L2A["L2AdapterInterface"]
        
        SC -- "submit_store_task()" --> L2A
        PC -- "submit_lookup_and_lock_task()" --> L2A
        PC -- "submit_load_task()" --> L2A
    end

    subgraph "OperatingSystem_IO"
        StoreEFD["StoreEventFD"]
        LookupEFD["LookupEventFD"]
        LoadEFD["LoadEventFD"]
        
        L2A -- "get_store_event_fd()" --> StoreEFD
        L2A -- "get_lookup_and_lock_event_fd()" --> LookupEFD
        L2A -- "get_load_event_fd()" --> LoadEFD
        
        StoreEFD -- "poll() wakes" --> SC
        LookupEFD -- "poll() wakes" --> PC
        LoadEFD -- "poll() wakes" --> PC
    end
```
Sources: `lmcache/v1/distributed/l2_adapters/base.py:147-195`, `lmcache/v1/distributed/l2_adapters/nixl_store_l2_adapter.py:143-150`, `lmcache/v1/distributed/l2_adapters/nixl_store_dynamic_l2_adapter.py:152-159`, `lmcache/v1/distributed/l2_adapters/mock_l2_adapter.py:143-150`

---

## L2 Adapter Families (Child Pages Overview)

Concrete L2 adapters span several categories optimized for specific storage backends and deployment topographies.

### 1. Native C++ Connectors
Native backends implemented in C++ (such as `hf3fs`, `fs`, `redis`, `mooncake`, `nixl`, and `aerospike`) leverage pybind extensions and are bridged to Python via `NativeConnectorL2Adapter` [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:114-127](). For full details on shared connector bases, keys, and bridges, see [Native C++ Connectors](#6.3.1).

### 2. Remote and Cloud L2 Adapters
Cloud-native and distributed store adapters include S3 (`s3`), HFBucket (`hfbucket`), SageMaker HyperPod, Bigtable (`bigtable`), Aerospike, Valkey/RESP (`resp`) with RDMA worker pools, Mooncake (`mooncake_store`), and dynamic NIXL adapters (`nixl_store`, `nixl_store_dynamic`). For full details, see [Remote and Cloud L2 Adapters](#6.3.2).

### 3. Raw Block, DAX and Plugin Adapters
Specialized low-overhead storage interfaces include the Rust-backed `raw_block` engine, device-DAX memory adapters (`dax`), external custom plugins (`plugin`, `native_plugin`), and testing/simulation adapters (`mock`, `fault_inject`) [tests/v1/distributed/test_prefetch_controller.py:47-58](). For full details, see [Raw Block, DAX and Plugin Adapters](#6.3.3).

Sources: `lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:114-127`, `tests/v1/distributed/test_prefetch_controller.py:47-58`

---

## Factory Pattern and Configuration

LMCache uses a factory pattern to instantiate L2 adapters dynamically from CLI configurations specified via `--l2-adapter` [lmcache/v1/distributed/l2_adapters/config.py:4-9]().

### Configuration Registry
Adapters register their config classes and creation functions using `register_l2_adapter_type` [lmcache/v1/distributed/l2_adapters/config.py:57-69]() and `register_l2_adapter_factory` [lmcache/v1/distributed/l2_adapters/factory.py:33-40]().
*   `L2AdapterConfigBase` defines common parameters including `eviction_config`, `persist_config`, and `serde_config` [lmcache/v1/distributed/l2_adapters/config.py:156-173]().
*   `_ensure_config_loaded` handles lazy module imports on demand [lmcache/v1/distributed/l2_adapters/config.py:77-93]().

### Configuration & Factory Mapping Diagram
The following diagram illustrates the relationship between config specifications and factory instantiation, bridging natural language configurations to code entities.

**Title: "L2 Adapter Factory and Configuration Hierarchy"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        JSONCfg["CLI JSON Spec (--l2-adapter)"]
    end

    subgraph "CodeEntitySpace"
        BaseCfg["L2AdapterConfigBase"]
        SubCfg1["S3L2AdapterConfig"]
        SubCfg2["NixlStoreL2AdapterConfig"]
        SubCfg3["MockL2AdapterConfig"]
        Factory["L2AdapterFactory"]
        
        JSONCfg --> BaseCfg
        BaseCfg <|-- SubCfg1
        BaseCfg <|-- SubCfg2
        BaseCfg <|-- SubCfg3
        
        SubCfg1 --> Factory
        SubCfg2 --> Factory
        SubCfg3 --> Factory
        
        Factory --> InstS3["S3L2Adapter"]
        Factory --> InstNixl["NixlStoreL2Adapter"]
        Factory --> InstMock["MockL2Adapter"]
    end
```
Sources: `lmcache/v1/distributed/l2_adapters/config.py:132-201`, `lmcache/v1/distributed/l2_adapters/mock_l2_adapter.py:62-92`, `lmcache/v1/distributed/l2_adapters/factory.py:1-40`

---

## Capacity Tracking, Serde, and Fault Injection

### Capacity Tracking & Usage Reporting
`L2AdapterInterface` provides centralized byte accounting via `get_usage()`, returning an immutable `AdapterUsage` snapshot [lmcache/v1/distributed/l2_adapters/base.py:37-78](). This feeds directly into `EvictionController` decision-making [lmcache/v1/distributed/storage_controllers/eviction_controller.py:160-191](). Per-user quota tracking via `cache_salt` enables strict tenant isolation [docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md:62-91]().

### Per-Adapter Serde Wrapping
Adapters can be wrapped with `SerdeL2AdapterWrapper` when `serde_config` is defined in `L2AdapterConfigBase`, enabling format serializers like FP8 quantization or compression to execute transparently around store and load methods [lmcache/v1/distributed/l2_adapters/config.py:183-201](). Temporary buffers for serialization are allocated from the `L1Manager` to ensure proper accounting [lmcache/v1/distributed/l2_adapters/serde_wrapper.py:24-27]().

### Fault Injection
`FaultInjectL2Adapter` wraps concrete adapters to simulate failures, dropped messages, or injected latencies for resilience validation [lmcache/v1/distributed/l2_adapters/fault_inject_l2_adapter.py:1-20]().

Sources: `lmcache/v1/distributed/l2_adapters/base.py:37-78`, `docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md:62-91`, `lmcache/v1/distributed/l2_adapters/config.py:156-201`, `lmcache/v1/distributed/l2_adapters/fault_inject_l2_adapter.py:1-20`, `lmcache/v1/distributed/storage_controllers/eviction_controller.py:160-191`, `lmcache/v1/distributed/l2_adapters/serde_wrapper.py:24-27`

---

# Page: Native C++ Connectors

# Native C++ Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/aerospike_integration.yml](.github/workflows/aerospike_integration.yml)
- [.github/workflows/operator_ci.yml](.github/workflows/operator_ci.yml)
- [docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md](docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md)
- [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py](lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py)
- [tests/v1/distributed/test_native_connector_l2_adapter.py](tests/v1/distributed/test_native_connector_l2_adapter.py)

</details>



This page details LMCache's native C++ storage connectors located under `csrc/storage_backends`, the shared connector base and key infrastructure, and the `NativeConnectorL2Adapter` bridge that connects high-performance C++ storage backends to Python-based multiprocess (MP) L2 storage tiers.

---

## Shared Connector Base and Keys

The C++ storage connector framework is built around a common asynchronous base class and unified key serialization logic to support high-throughput, GIL-free I/O operations across different storage backends (3FS, filesystems, Redis, Mooncake, NIXL, and Aerospike).

### `ConnectorBase` Architecture

Located in `csrc/storage_backends/connector_base.h`, `ConnectorBase` implements the core `IStorageConnector` interface [csrc/storage_backends/connector_base.h:47-71](). It manages worker thread pools, per-operation worker lanes (`per_op_workers`), eventfd-based task notifications, and asynchronous batch submission queues for:
- `submit_batch_get()`
- `submit_batch_set()`
- `submit_batch_exists()`
- `submit_batch_delete()`

Derived classes are required to implement connection lifecycle management and single-operation handlers such as `create_connection()`, `do_single_get()`, `do_single_set()`, and `do_single_exists()` [csrc/storage_backends/connector_base.h:33-38]().

### Key Management (`keys.h`)

Storage keys (`ObjectKey`) are serialized into standardized byte representations and filenames using shared header utilities (`csrc/storage_backends/keys.h`). This ensures that Python-side L2 adapters and C++ native connectors interpret chunk hashes, model names, kv ranks, and cache salts identically without parsing discrepancies.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["BatchStoreGetExistsRequest"] --> B["ConnectorBaseQueue"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> C["ConnectorBase::submit_batch_set()"]
        C --> D["WorkerThreadPool"]
        D --> E["ConnectorBase::do_single_set()"]
        E --> F["EventfdNotification (event_fd)"]
    end

    A --> C
    F --> G["PythonEventLoopCompletion"]
```

Sources: [csrc/storage_backends/connector_base.h:33-71](), [csrc/storage_backends/keys.h]()

---

## Python-C++ Bridge (`NativeConnectorL2Adapter`)

To bridge high-performance C++ connectors with Python's asynchronous L2 storage framework, `NativeConnectorL2Adapter` wraps pybind11-exposed native connector instances [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]().

### Bridge Mechanism

- **EventFD Multiplexing:** Manages separate or shared event file descriptors (`store_efd`, `lookup_efd`, `load_efd`) provided by the native connector [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:35-50]().
- **Demultiplexer Thread (`_demux_thread`):** Runs `_demux_loop()` to poll file descriptors, drain completed task identifiers from the native client via `drain_completions()`, and trigger Python-side futures and callbacks [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:35-50]().
- **Memoryview Management:** Converts Python memory objects (`TensorMemoryObj`, `BytesBufferMemoryObj`) into zero-copy `memoryview` buffers (`_obj_to_memoryview`) passed directly into C++ pointer routines [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-33]().

### Native Connector Space Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["AsynchronousL2StoreLoadTask"] --> B["NativeConnectorL2Adapter"]
        C["NativeCplusplusConnectorClient (pybind11)"] --> D["EventfdSignal (event_fd)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["NativeConnectorL2Adapter::_demux_thread"]
        E --> F["NativeConnectorL2Adapter::_demux_loop()"]
        F --> G["native_client->drain_completions()"]
        G --> H["TaskCompletionDispatch"]
    end

    A --> E
    D --> F
```

Sources: [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50](), [tests/v1/distributed/test_native_connector_l2_adapter.py:52-127]()

---

## Specific Native C++ Connectors

LMCache includes several production-grade native C++ connectors under `csrc/storage_backends/`:

### 1. 3FS Connector (`hf3fs`)

The 3FS (Fire-Flyer File System) native connector (`Hf3fsConnector`) utilizes the 3FS Usrbio API for high-performance distributed KV cache storage [csrc/storage_backends/hf3fs/connector.h:90-116]().
- **Dual I/O Rings (`hf3fs_ior`) & Buffers (`hf3fs_iov`):** Because 3FS I/O rings cannot handle simultaneous reads and writes on the same ring, each worker thread (`WorkerHf3fsConn`) maintains separate read and write `ior` and `iov` structures [csrc/storage_backends/hf3fs/connector.h:36-87]().
- **In-Memory Key Buffer:** Uses a sharded flat hash set (`concurrent_hash::sharded_flat_hash_set`) to cache key existence and avoid redundant remote metadata lookups [csrc/storage_backends/hf3fs/connector.h:174-177]().
- **Directory Sharding (`shard_dirs`):** Spreads files across two-level chunk-hash prefix subdirectories (`<base>/ab/cd/<file>`) to prevent exclusive directory locking bottlenecks on the 3FS meta service [csrc/storage_backends/hf3fs/connector.cpp:179-182]().

Sources: [csrc/storage_backends/hf3fs/connector.cpp:30-115](), [csrc/storage_backends/hf3fs/connector.h:36-116]()

### 2. File System Connector (`fs`)

The native file system connector (`FSConnector`) coordinates direct POSIX/buffered file I/O operations, validating alignment constraints for `O_DIRECT` bypass and managing temporary staging files during atomic renames [csrc/storage_backends/fs/connector.cpp:84-126]().

Sources: [csrc/storage_backends/fs/connector.cpp:84-126]()

### 3. Redis / RESP Connector (`redis`)

The RESP connector (`LMCacheRedisClient`) provides high-performance integration with Redis and Valkey instances. It configures multi-worker connection pooling and robust host/port fallbacks from environment variables [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]().

Sources: [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]()

### 4. Mooncake, NIXL, and Aerospike Connectors

Other high-performance storage and transfer backends—including **Mooncake**, **NIXL**, and **Aerospike**—implement the same underlying `ConnectorBase` API and bind via pybind11 modules. For instance, the Aerospike native integration utilizes the C client SDK (`libaerospike`) for high-throughput records storage in distributed cache pipelines [.github/workflows/aerospike_integration.yml:33-91](). They integrate into LMCache's multiprocess architecture through adapter bridges analogous to `NativeConnectorL2Adapter` [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:114-165]().

Sources: [.github/workflows/aerospike_integration.yml:33-91](), [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:114-165]()

---

## Summary

LMCache's native C++ connectors provide:
- GIL-free asynchronous batch execution via `ConnectorBase` [csrc/storage_backends/connector_base.h:47-71]().
- Thread-safe Python integration via `NativeConnectorL2Adapter` and eventfd demultiplexing [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]().
- Specialized hardware and distributed file system optimizations (3FS Usrbio rings, `O_DIRECT` filesystem alignment, Aerospike client bindings, and sharded key buffers) [csrc/storage_backends/hf3fs/connector.h:36-116](), [.github/workflows/aerospike_integration.yml:33-91]().

Sources: [csrc/storage_backends/connector_base.h:47-71](), [csrc/storage_backends/hf3fs/connector.h:36-116](), [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50](), [.github/workflows/aerospike_integration.yml:33-91]()

---

# Page: Remote and Cloud L2 Adapters

# Remote and Cloud L2 Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/l2_adapters/valkey.md](docs/design/v1/distributed/l2_adapters/valkey.md)
- [docs/design/v1/distributed/l2_adapters/valkey_rdma.md](docs/design/v1/distributed/l2_adapters/valkey_rdma.md)
- [docs/source/mp/l2_storage/valkey.rst](docs/source/mp/l2_storage/valkey.rst)
- [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py)
- [lmcache/v1/distributed/l2_adapters/valkey/rdma_worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/rdma_worker_pool.py)
- [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py](lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py)
- [tests/v1/distributed/test_bigtable_l2_adapter.py](tests/v1/distributed/test_bigtable_l2_adapter.py)
- [tests/v1/distributed/test_hfbucket_l2_adapter.py](tests/v1/distributed/test_hfbucket_l2_adapter.py)
- [tests/v1/distributed/test_s3_l2_adapter.py](tests/v1/distributed/test_s3_l2_adapter.py)
- [tests/v1/distributed/test_valkey_l2_adapter_blob_tcp.py](tests/v1/distributed/test_valkey_l2_adapter_blob_tcp.py)
- [tests/v1/distributed/test_valkey_l2_adapter_blob_tcp_integration.py](tests/v1/distributed/test_valkey_l2_adapter_blob_tcp_integration.py)
- [tests/v1/distributed/test_valkey_l2_adapter_rdma.py](tests/v1/distributed/test_valkey_l2_adapter_rdma.py)
- [tests/v1/distributed/test_valkey_l2_adapter_rdma_integration.py](tests/v1/distributed/test_valkey_l2_adapter_rdma_integration.py)
- [tests/v1/distributed/utils.py](tests/v1/distributed/utils.py)

</details>



## Purpose and Scope

This page details the implementation, data flow, and configuration of remote and cloud-based L2 storage adapters in LMCache. These adapters bridge the distributed L2 adapter interface (`L2AdapterInterface`) with external persistence engines and cloud object stores—including Valkey/RESP (supporting TCP, blob-TCP, and RDMA worker pools), NIXL store agents, S3, Bigtable, Aerospike, Mooncake, HFBucket, and SageMaker HyperPod.

Sources: [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:1-25](), [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25]()

---

## 1. Architecture Overview of Remote and Cloud L2 Adapters

Remote and cloud L2 adapters operate under the tiered storage orchestrator (`DistributedStorageManager`) in LMCache. They accept asynchronous or batched store/load requests from the memory management tier and translate `ObjectKey` representations into network-compatible storage keys using shared codecs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        L2Adapter["L2AdapterInterface\n(lmcache/v1/distributed/l2_adapters/base.py)"]
        NativeBridge["NativeConnectorL2Adapter\n(lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py)"]
        RespConfig["RESPL2AdapterConfig\n(lmcache/v1/distributed/l2_adapters/resp_l2_adapter.py)"]
        ValkeyAdapter["ValkeyL2Adapter\n(lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py)"]
        ValkeyPool["ValkeyWorkerPool / ValkeyRdmaWorkerPool / ValkeyBlobTcpWorkerPool\n(lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)"]
        NixlAgent["DynamicNixlStorageAgent\n(lmcache/v1/distributed/l2_adapters/nixl_store_agents/dynamic_nixl_store_agent.py)"]
    end

    L2Adapter --> NativeBridge
    L2Adapter --> ValkeyAdapter
    RespConfig --> NativeBridge
    ValkeyAdapter --> ValkeyPool
    L2Adapter --> NixlAgent
```
Sources: [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:1-25](), [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25]()

---

## 2. Valkey and RESP Adapters

The Valkey and RESP L2 adapters provide high-throughput communication with Redis, Valkey, and Valkey-Cluster instances.

### RESP Adapter
The RESP adapter uses a native C++ Redis/RESP connector wrapped by `NativeConnectorL2Adapter`. Configuration is managed via `RESPL2AdapterConfig`, which supports fallback to environment variables (`LMCACHE_RESP_HOST`, `LMCACHE_RESP_PORT`, `LMCACHE_RESP_USERNAME`, `LMCACHE_RESP_PASSWORD`).

### Valkey Adapter and Worker Pools
The `valkey` adapter is built on the official `valkey-glide` sync client (`valkey-glide-sync`) [docs/source/mp/l2_storage/valkey.rst:1-12](). It supports standalone (`GlideClient`) and cluster (`GlideClusterClient`) topologies [docs/source/mp/l2_storage/valkey.rst:4-8](), with three transport modes selected via `transport`: `"tcp"`, `"rdma"`, and `"blob-tcp"` [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:86-90]().

- **`ValkeyWorkerPool`**: Manages a thread pool of `num_workers` threads, each utilizing a `threading.local()` cache for its glide client [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py:135-144](). Sync glide clients are used to avoid intermediate buffer allocations present in async bindings, supporting copy-reduced `SET` and buffer `GET` [docs/design/v1/distributed/l2_adapters/valkey.md:17-30]().
- **`ValkeyRdmaWorkerPool`**: Extends `ValkeyWorkerPool` to execute zero-copy `BLOB.RDMA_GET` and `BLOB.RDMA_SET` operations against servers running the `valkey-large-object` module [docs/design/v1/distributed/l2_adapters/valkey_rdma.md:1-10](). The entire L1 memory arena is registered with libfabric once per worker thread [docs/design/v1/distributed/l2_adapters/valkey_rdma.md:100-116]().
- **`ValkeyBlobTcpWorkerPool`**: Sends the `valkey-large-object` module's custom commands (`BLOB.TCP_SET` and `BLOB.TCP_GET`) over ordinary RESP streams using glide's `custom_command` API, requiring no fabric or RDMA hardware [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25]().

```mermaid
graph TD
    subgraph "Valkey Storage Flow and Transports"
        Task["Submit Batch Task\n(ValkeyL2Adapter)"] --> PoolSelect["Select Worker Pool\n(tcp / rdma / blob-tcp)"]
        PoolSelect --> StdPool["ValkeyWorkerPool\n(GlideClient / GlideClusterClient)"]
        PoolSelect --> RdmaPool["ValkeyRdmaWorkerPool\n(BLOB.RDMA_SET / BLOB.RDMA_GET)"]
        PoolSelect --> BlobPool["ValkeyBlobTcpWorkerPool\n(BLOB.TCP_SET / BLOB.TCP_GET)"]
        StdPool --> Server["Redis / Valkey Server"]
        RdmaPool --> Module["valkey-large-object Module\n(RDMA Windows)"]
        BlobPool --> ModuleTcp["valkey-large-object Module\n(RESP Stream)"]
    end
```
Sources: [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:1-24](), [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25](), [docs/design/v1/distributed/l2_adapters/valkey_rdma.md:1-80](), [docs/source/mp/l2_storage/valkey.rst:1-110]()

---

## 3. NIXL Store Adapters and Dynamic Agents

The NIXL storage integration provides backend-neutral data transfer capabilities leveraging the `nixl` framework.

### `DynamicNixlStorageAgent`
`DynamicNixlStorageAgent` manages NIXL agent lifecycle, L1 memory registration, and non-blocking transfer posting.

- **Memory Registration**: Registers L1 buffers (`DRAM` or `VRAM`) with the NIXL backend during initialization.
- **Object Key Mappings**: Derives deterministic object filenames and sharded relative paths using `_object_key_to_filename` and `_object_key_to_relpath`.
- **Non-blocking Polling**: Implements hybrid spin/sleep loops inside `_post_non_blocking` to optimize completion latency for `io_uring`-backed or direct storage agents.

Sources: [lmcache/v1/distributed/l2_adapters/nixl_store_agents/dynamic_nixl_store_agent.py:1-212]()

---

## 4. Cloud and Distributed Adapters: S3, HFBucket, Bigtable, Aerospike, SageMaker HyperPod, and Mooncake

LMCache supports various cloud object stores and distributed key-value engines via standardized L2 adapter abstractions:

- **S3 & HFBucket Adapters**: Utilize object store APIs (such as `awscrt.s3` or custom HF bucket clients) to persist chunk data into buckets [tests/v1/distributed/test_s3_l2_adapter.py:1-40](), [tests/v1/distributed/test_hfbucket_l2_adapter.py:1-55](). They use deterministic serialization rules to map `ObjectKey` structures into path keys [tests/v1/distributed/test_hfbucket_l2_adapter.py:213-227]().
- **Bigtable Adapter**: Employs Google Bigtable asynchronous clients (`BigtableDataClientAsync`) and row mutations (`mutate_row`, `bulk_mutate_rows`) to store cache chunks across distributed key ranges [tests/v1/distributed/test_bigtable_l2_adapter.py:49-120]().
- **Aerospike Adapter**: Connects to Aerospike distributed KV clusters using batch commands for high-performance retrieval.
- **SageMaker HyperPod & Mooncake Adapters**: Interface with specialized orchestrators and distributed stores using shared memory leases or remote direct memory access channels.

Sources: [tests/v1/distributed/test_bigtable_l2_adapter.py:49-120](), [tests/v1/distributed/test_hfbucket_l2_adapter.py:213-227](), [tests/v1/distributed/test_s3_l2_adapter.py:1-40]()

---

# Page: Raw Block, DAX and Plugin Adapters

# Raw Block, DAX and Plugin Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/multimodal_cache_keying.md](docs/design/integration/vllm/multimodal_cache_keying.md)
- [lmcache/utils.py](lmcache/utils.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/__init__.py](lmcache/v1/distributed/l2_adapters/raw_block/__init__.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/core.py](lmcache/v1/distributed/l2_adapters/raw_block/core.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py](lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py)
- [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py](lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py)
- [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/v1/distributed/raw_block/test_core.py](tests/v1/distributed/raw_block/test_core.py)
- [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py](tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py)

</details>



## Purpose and Scope

This page provides full technical documentation for LMCache's specialized L2 storage adapters and extension mechanisms:
- The **Rust Raw Block Engine** (`RawBlockCore`) and its MP L2 adapter (`RawBlockL2Adapter`), which offer high-performance asynchronous block device I/O via `io_uring`, NVMe passthrough commands (`use_uring_cmd`), and Flexible Data Placement (FDP) [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131]().
- The **Device-DAX Adapter** (`DaxL2Adapter`), which maps Persistent Memory (PMEM) and CXL devices via `mmap(MAP_SHARED)` for ultra-low latency L2 caching, utilizing geometry inspection utilities in [lmcache/utils.py:51-165]().
- **External Plugin Adapters** and dynamic loading mechanisms for customized storage backends [rust/raw_block/README.md:3-18]().
- **Mock and Fault-Injection Adapters** used for testing resiliency and lifecycle management [tests/v1/distributed/test_runtime_adapters.py:30-33]().

Sources: [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131](), [lmcache/utils.py:51-165]()

---

## Rust Raw Block Engine and L2 Adapter

The Rust raw block backend stores KV objects in fixed-size slots on raw NVMe block devices or pre-sized regular files using the `lmcache-rust-raw-block-io` wheel [rust/raw_block/src/lib.rs:5-17]().

### Core Components

- **`RawBlockCore`**: Implemented in Python under `lmcache/v1/distributed/l2_adapters/raw_block/core.py`, this class owns device open/close state, slot allocation, key indexing, lock reference counts, and metadata checkpointing/recovery [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131]().
- **`RawBlockL2Adapter`**: Adapts `RawBlockCore` to the asynchronous non-blocking `L2AdapterInterface` contract with separate eventfds (`store_efd`, `lookup_efd`, `load_efd`) [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:3-8](). It manages Flexible Data Placement (FDP) configurations, validation, and policies such as `cache_salt_prefix` and `cache_salt_rank` [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:90-188]().
- **`RawBlockKeySpec` & Key Codec**: Handles reversible encoding of `ObjectKey` structures into stable strings and computes deterministic 64-bit slot identities using `object_key_slot_identity` in `lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py` [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:17-82]().

### I/O Engines and Features

- **Engines**: Supports `"posix"` (synchronous `pread`/`pwrite`) and `"io_uring"` (asynchronous submission and completion loop driven by a background worker thread) [lmcache/v1/distributed/l2_adapters/raw_block/core.py:94-96]().
- **`use_uring_cmd`**: Enables NVMe passthrough via the `io_uring` command interface on character device nodes [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py:114-125]().
- **Flexible Data Placement (FDP)**: Maps `cache_salt` prefixes to NVMe reclaim unit handles to control write amplification and isolate distinct workloads via `_normalize_fdp_data_placement_policy` [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:152-168]().

### Natural Language to Code Entity Space: Raw Block I/O Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Store / Lookup / Prefetch Request"] --> B["RawBlockL2Adapter"]
        C["Rust Extension (lmcache_rust_raw_block_io)"] --> D["Raw Block Device or Character Node"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["RawBlockCore"]
        E --> F["RawBlockIO"]
        F --> G["IoUringBlockIO or PosixBlockIO"]
    end

    A --> B
    C --> F
```

Sources: [lmcache/v1/distributed/l2_adapters/raw_block/core.py:123-131](), [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py:3-188](), [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:17-82]()

---

## Device-DAX L2 Adapter

The Device-DAX (DAX) L2 adapter provides low-overhead LMCache storage on `/dev/dax` character devices backed by Persistent Memory (PMEM) or CXL memory [lmcache/utils.py:51-165]().

### Technical Implementation

- **Geometry Inspection**: `get_dax_device_geometry` queries character device sysfs nodes under `DAX_SYSFS_CHAR_ROOT` to determine device capacity and alignment [lmcache/utils.py:78-135]().
- **Range Validation**: `check_dax_range` validates that mapping boundaries do not exceed device capacity and respect hardware alignment constraints prior to `mmap` [lmcache/utils.py:137-165]().
- **Memory Mapping**: Opens DAX nodes and maps storage directly via `mmap(MAP_SHARED)`, bypassing kernel page caches and redundant memory copies [lmcache/utils.py:51-165]().

### Natural Language to Code Entity Space: DAX L2 Operation Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Multiprocess L2 Store / Load Task"] --> B["DaxL2Adapter"]
        C["Persistent Memory / CXL Device Nodes"] --> D["mmap shared memory region"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["get_dax_device_geometry"]
        E --> F["check_dax_range"]
        F --> G["MemoryObj and DaxAllocator"]
    end

    A --> B
    C --> D
    D --> G
```

Sources: [lmcache/utils.py:51-165]()

---

## External Plugin Adapters and Dynamic Loading

External plugins and storage backends can be loaded dynamically at runtime without requiring static compilation into the core LMCache codebase [rust/raw_block/README.md:3-18]().

### Dynamic Loading Mechanism

- **Configuration Parsing**: Reads configuration entries specifying `module_path` and `class_name` under storage plugin definitions [rust/raw_block/README.md:3-18]().
- **Module Import**: Uses Python's dynamic import utilities to load the target module and retrieve implementing classes [rust/raw_block/README.md:3-18]().
- **Instantiation**: Initializes plugin instances by passing runtime configurations, metadata handles, and local memory references [rust/raw_block/README.md:3-18]().

### External Plugin Loading Sequence

```mermaid
sequenceDiagram
    participant Config as "Engine Configuration"
    participant Launcher as "storage_plugin_launcher"
    participant Importer as "importlib"
    participant Plugin as "StoragePluginInterface"

    Config->>Launcher: "plugin definition parameters"
    Launcher->>Config: "Read storage_plugin.<name>.module_path"
    Launcher->>Importer: "import_module(module_path)"
    Importer-->>Launcher: "module reference"
    Launcher->>Launcher: "plugin_cls = getattr(module, class_name)"
    Launcher->>Plugin: "plugin_cls(config, metadata, ...)"
    Plugin-->>Launcher: "initialized plugin instance"
```

Sources: [rust/raw_block/README.md:3-18]()

---

## Mock, Fault-Inject and Testing Adapters

LMCache includes specialized test and utility adapters to facilitate unit testing, failure recovery verification, and graceful shutdown handling [tests/v1/distributed/test_runtime_adapters.py:30-33]().

- **`MockL2Adapter`**: Implements `L2AdapterInterface` with configurable latency, in-memory backing stores, and simulated bandwidth limits [tests/v1/distributed/test_runtime_adapters.py:30-33](). Used extensively in runtime tests to validate dynamic adapter addition and draining [tests/v1/distributed/test_runtime_adapters.py:159-190]().
- **Fault-Injection Adapter**: Wraps underlying L2 adapters to inject artificial read/write errors, timeouts, or dropped completions for robustness testing [tests/v1/distributed/test_devdax_l1_allocator.py:52-54]().

Sources: [tests/v1/distributed/test_runtime_adapters.py:30-33](), [tests/v1/distributed/test_devdax_l1_allocator.py:52-54]()

---

# Page: Serialization, Compression and Codecs

# Serialization, Compression and Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/musa/ac_dec_musa.mu](csrc/musa/ac_dec_musa.mu)
- [csrc/musa/ac_enc_musa.mu](csrc/musa/ac_enc_musa.mu)
- [csrc/musa/cachegen_kernels_musa.h](csrc/musa/cachegen_kernels_musa.h)
- [csrc/musa/cal_cdf_musa.mu](csrc/musa/cal_cdf_musa.mu)
- [csrc/musa/pybind_musa.mu](csrc/musa/pybind_musa.mu)
- [docs/design/integration/vllm/multimodal_cache_keying.md](docs/design/integration/vllm/multimodal_cache_keying.md)
- [lmcache/utils.py](lmcache/utils.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/__init__.py](lmcache/v1/distributed/l2_adapters/raw_block/__init__.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/core.py](lmcache/v1/distributed/l2_adapters/raw_block/core.py)
- [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py](lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py)
- [lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py](lmcache/v1/distributed/l2_adapters/raw_block_l2_adapter.py)
- [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)
- [lmcache/v1/platform/devices/musa/device_ops.py](lmcache/v1/platform/devices/musa/device_ops.py)
- [setup_extensions/build_profiles/musa.py](setup_extensions/build_profiles/musa.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/v1/distributed/raw_block/test_core.py](tests/v1/distributed/raw_block/test_core.py)
- [tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py](tests/v1/distributed/raw_block/test_fdp_checkpoint_probe.py)
- [tests/v1/platform/devices/musa/test_cachegen_musa.py](tests/v1/platform/devices/musa/test_cachegen_musa.py)
- [tests/v1/platform/test_device_ops.py](tests/v1/platform/test_device_ops.py)

</details>



## Purpose and Scope

This document details LMCache's KV cache serialization, compression, and protocol metadata subsystem. Its function is to transform raw KV cache tensors used by large language models (LLMs) into compact byte streams for efficient remote storage and network transmission. The serialization preserves tensor metadata such as shapes, dtypes, and memory formats (`MemoryLayoutDesc`), while supporting configurable compression options like `naive`, `cachegen`, `fp8`, `kivi`, and `turboquant`, alongside reversible L2 key/namespace codecs and protocol metadata formats (`kv_codec`).

LMCache manages serialization via the `remote_serde` configuration option or per-adapter `serde` settings [lmcache/storage_backend/serde/serde.py:16-75](), supported by a dynamic factory mechanism (`create_serde_processor`, `register_serde_factory`) [lmcache/v1/distributed/serde/factory.py:32-72](), distributed serde wrappers (`AsyncSerdeProcessor`), and protocol-level metadata encoding (`RemoteMetadata`) [lmcache/v1/protocol.py:9-33]().

Sources: `[lmcache/storage_backend/serde/serde.py:16-75]`, `[lmcache/v1/distributed/serde/factory.py:32-72]`, `[lmcache/v1/protocol.py:9-33]()`

---

## Serialization Architecture

The serialization subsystem provides a standardized abstraction for converting `torch.Tensor` objects into byte streams (`bytes`) and back. It relies on the following core components:

- **Serializer (abstract base class)**: Defines the interface for a serializer implementing tensor-to-bytes or serialization workflows `serialize(src, dst, key)` [lmcache/storage_backend/serde/serde.py:16-30]().
- **Deserializer (abstract base class)**: Defines the interface for a deserializer implementing `deserialize(src, dst, key)` [lmcache/storage_backend/serde/serde.py:46-61]().
- **Debug Wrappers**: `SerializerDebugWrapper` and `DeserializerDebugWrapper` wrap serializers and deserializers to log execution timing and annotate profiling blocks [lmcache/storage_backend/serde/serde.py:33-75]().
- **Factory Registration**: Codecs register themselves via `register_serde_factory()` so they can be instantiated dynamically from `SerdeConfig` objects [lmcache/v1/distributed/serde/factory.py:32-48]().

### System Components and Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TensorInput["Input KV Tensor"]
        SerializerProc["Serializer / Deserializer Processor"]
        FormatImpl["Format Implementations"]
    end
    
    subgraph "CodeEntitySpace"
        SerializerClass["Serializer (lmcache/storage_backend/serde/serde.py)"]
        DeserializerClass["Deserializer (lmcache/storage_backend/serde/serde.py)"]
        TurboQuantSerde["TurboQuantSerializer (lmcache/v1/distributed/serde/turboquant/turboquant.py)"]
        CacheGenEnc["CacheGenSerializer (lmcache/storage_backend/serde/cachegen_encoder.py)"]
        SerdeFactory["create_serde_processor (lmcache/v1/distributed/serde/factory.py)"]
        MetaStruct["RemoteMetadata (lmcache/v1/protocol.py)"]
    end

    TensorInput --> SerializerClass
    SerializerClass --> TurboQuantSerde
    SerializerClass --> CacheGenEnc
    CacheGenEnc --> DeserializerClass
    SerdeFactory --> SerializerClass
    SerializerClass --> MetaStruct

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: KV Cache Serialization Code Entity Map
This diagram maps natural language concepts of KV cache tensor serialization and deserialization to their corresponding classes and modules in the codebase, including the TurboQuant and CacheGen serializer implementations and the factory processor.

Sources: `[lmcache/storage_backend/serde/serde.py:16-75]`, `[lmcache/v1/distributed/serde/factory.py:32-72]`, `[lmcache/v1/distributed/serde/turboquant/turboquant.py:19-34]`, `[lmcache/v1/protocol.py:9-33]()`

---

## Serialization Formats (`remote_serde`)

LMCache supports multiple serialization and compression formats selectable via the `remote_serde` configuration key or per-L2-adapter `serde` settings [lmcache/v1/distributed/serde/factory.py:8-13]():

| Format      | Description                                                                                   | Target Backend / Notes                                                                                    |
|-------------|-----------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| `naive`     | Standard PyTorch serialization (`pickle`/`torch.save`)                                       | Simple fallback without compression, supports arbitrary dtypes and shapes.                              |
| `cachegen`  | Custom compression optimized for LLM KV caches using model-aware quantization and entropy encoding. | Compresses large KV caches efficiently, used primarily for GPU-driven rapid serialization.               |
| `fp8`       | Converts tensors to 8-bit floating point (`float8_e4m3fn`, `float8_e5m2`)                   | Significantly reduces byte size; decompressed back to full float during deserialization.                 |
| `kivi`      | Hybrid quantization strategy that stores keys and values with differing quantization bits.   | Hybrid quantization scheme supported across LMCache storage backends.                                    |
| `turboquant`| Triton-accelerated compressor combining FP8 keys and 3/4-bit quantized values with presets.   | High-performance GPU-based compression with boundary-layer protection (`skip_first_layers`, `skip_last_layers`). |

These options can be specified globally or per remote/L2 adapter configuration:

```json
{
  "l2-adapter": {
    "type": "fs",
    "base_path": "/data/lmcache/l2",
    "serde": {
      "type": "turboquant",
      "preset": "turboquant_k8v4",
      "block_size": 16
    }
  }
}
```

Sources: `[docs/design/v1/distributed/serde/turboquant.md:63-77]`, `[lmcache/v1/distributed/serde/factory.py:8-13]()`

---

## CacheGen: Architecture and Implementation

CacheGen serialization is a specialized format designed for fast and compact encoding of LLM KV cache tensors for GPU and multi-hardware accelerated workloads (including CUDA and MUSA ports).

### Data Flow and Pipeline Overview

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawInput["Raw KV Tensor Input"]
        SplitStep["KV Separation"]
        QuantStep["Layer Quantization"]
        CdfStep["CDF Computation"]
        EncodeStep["GPU Entropy Encoding"]
        DecodeStep["GPU Entropy Decoding"]
        DequantStep["Dequantization"]
    end

    subgraph "CodeEntitySpace"
        InputTensor["torch.Tensor (lmcache/storage_backend/serde/cachegen_encoder.py)"]
        SplitFunc["_split_kv (lmcache/storage_backend/serde/cachegen_encoder.py)"]
        QuantFunc["torch_quant_vectorized (lmcache/storage_backend/serde/cachegen_encoder.py)"]
        CdfFunc["compute_cdf (lmcache/storage_backend/serde/cachegen_encoder.py)"]
        EncodeFunc["device_ops.encode_fast_prefsum (lmcache/storage_backend/serde/cachegen_encoder.py)"]
        OutputObj["CacheGenGPUEncoderOutput (lmcache/storage_backend/serde/cachegen_basics.py)"]
        DecodeChunkFunc["decode_chunk (lmcache/storage_backend/serde/cachegen_decoder.py)"]
        DequantFunc["do_dequantize (lmcache/storage_backend/serde/cachegen_decoder.py)"]
    end

    RawInput --> InputTensor
    InputTensor --> SplitFunc
    SplitFunc --> QuantFunc
    QuantFunc --> CdfFunc
    CdfFunc --> EncodeFunc
    EncodeFunc --> OutputObj
    OutputObj --> DecodeChunkFunc
    DecodeChunkFunc --> DequantFunc

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: CacheGen Pipeline Code Entity Mapping
This diagram bridges the natural language concepts of encoding and decoding steps to their corresponding code entities within the CacheGen encoder and decoder modules.

Native implementations handle operations like `calculate_cdf_musa`, `encode_musa_new`, and `decode_musa_prefsum` in `csrc/musa/` (`ac_enc_musa.mu`, `ac_dec_musa.mu`, `cal_cdf_musa.mu`) alongside CUDA counterparts to execute fast arithmetic coding directly on accelerator devices [csrc/musa/ac_enc_musa.mu:94-130](), [csrc/musa/ac_dec_musa.mu:145-154](), [csrc/musa/cal_cdf_musa.mu:75-139]().

Sources: `[lmcache/storage_backend/serde/cachegen_encoder.py:47-101]`, `[lmcache/storage_backend/serde/cachegen_decoder.py:32-74]`, `[lmcache/storage_backend/serde/cachegen_basics.py:178-201]`, `[csrc/musa/ac_enc_musa.mu:94-130]`, `[csrc/musa/ac_dec_musa.mu:145-154]`, `[csrc/musa/cal_cdf_musa.mu:75-139]()`

---

## TurboQuant Serde Backend

`TurboQuant` is a storage-layer transform that compresses LMCache KV tensors before they are written to L2 storage and reconstructs KV tensors after L2 prefetch [docs/design/v1/distributed/serde/turboquant.md:5-9]().

### Configuration and Presets

`TurboQuantSerdeConfig` controls the compression preset, head dimension, token block size, and boundary layer skipping [lmcache/v1/distributed/serde/turboquant/turboquant.py:61-83]().

| Preset | Key Format | Value Format | Norm Correction |
| --- | --- | --- | --- |
| `turboquant_k8v4` | FP8 key (`key_fp8=True`) | 4-bit uniform quantization | No (`False`) |
| `turboquant_4bit_nc` | 4-bit MSE key | 4-bit uniform quantization | Yes (`True`) |
| `turboquant_k3v4_nc` | 3-bit MSE key | 4-bit uniform quantization | Yes (`True`) |
| `turboquant_3bit_nc` | 3-bit MSE key | 3-bit uniform quantization | Yes (`True`) |

By default, `skip_first_layers=2` and `skip_last_layers=2` ensure that the first two and last two attention layers are stored in original raw KV format without quantization, protecting sensitive boundary layers from quantization error [docs/design/v1/distributed/serde/turboquant.md:89-99]().

### Triton Fused Kernels

TurboQuant relies on Triton fused kernels for high-performance store and decode operations [lmcache/v1/distributed/serde/turboquant/store_kernel.py:3-11](), [lmcache/v1/distributed/serde/turboquant/decode_kernel.py:3-9]():
- `_tq_fused_store_fp8` / `_tq_fused_store_mse`: Fused scatter, binary-search bucketization, centroid packing, and value uniform quantization (`_store_quantized_value`) [lmcache/v1/distributed/serde/turboquant/store_kernel.py:30-173]().
- `_tq_full_dequant_kv`: Full deconstruction of compressed MSE centroids or FP8 keys and values back into `float16` buffers [lmcache/v1/distributed/serde/turboquant/decode_kernel.py:46-179]().

Sources: `[docs/design/v1/distributed/serde/turboquant.md:72-112]`, `[lmcache/v1/distributed/serde/turboquant/store_kernel.py:30-173]`, `[lmcache/v1/distributed/serde/turboquant/decode_kernel.py:46-179]()`

---

## Key and Namespace Codecs

L2 storage adapters and namespace routing layers rely on deterministic key serialization and identity tag formatting (`lmcache/v1/distributed/key_codec.py`) to convert structured `ObjectKey` instances into path-safe file names, database row keys, and object paths [lmcache/v1/distributed/key_codec.py:1-142](). Raw block storage extensions provide additional binary-safe slot header hashing via `object_key_slot_identity` and reversible serialization helpers (`encode_object_key`, `decode_object_key`) [lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:20-82]().

- **`encode_storage_key` / `decode_storage_key`**: Serializes an `ObjectKey` into canonical strings (`model@rank@group@hash[@salt[@tags]]`) and back [lmcache/v1/distributed/key_codec.py:43-134]().
- **`encode_tags` / `decode_tags`**: Compresses identity tag mappings into versioned base64 url-safe tokens (`x1-...`) [lmcache/v1/distributed/key_codec.py:17-41]().
- **`format_storage_key`**: Formats backend-specific templates with custom separators (e.g., `-SEP-` for filesystem names or URL quoting) [lmcache/v1/distributed/key_codec.py:48-91]().

Sources: `[lmcache/v1/distributed/key_codec.py:1-143]`, `[lmcache/v1/distributed/l2_adapters/raw_block/key_codec.py:20-83]`, `[tests/v1/distributed/test_key_codec.py:1-46]()`

---

## Protocol Metadata (`kv_codec`)

Network transmission and remote storage adapters rely on structured metadata (`RemoteMetadata`) to encode tensor shapes, dtypes, and memory formats (`MemoryFormat.KV_MLA_FMT`, `MemoryFormat.BINARY_BUFFER`) [tests/v1/test_remote_metadata.py:32-37]():
- **`RemoteMetadata`**: Packed binary structure storing total length, tensor shapes (padded to 4D where applicable), integer-mapped dtypes (`DTYPE_TO_INT`), and memory layout formats [lmcache/v1/protocol.py:9-33](), [tests/v1/test_remote_metadata.py:32-45]().
- **`pad_shape_to_4d` / `strip_shape_padding`**: Utilities for handling sub-4D tensor shapes (such as MLA projections) during serialization round-trips [tests/v1/test_remote_metadata.py:48-77]().

Sources: `[lmcache/v1/protocol.py:9-33]`, `[tests/v1/test_remote_metadata.py:32-77]()`

---

## Distributed Serde Wrappers and `CreateSerde` Factory

LMCache supports distributed and multi-process serialization through a factory-based dynamic codec instantiation design (`lmcache/v1/distributed/serde/factory.py`) [lmcache/v1/distributed/serde/factory.py:3-13]():
- **`register_serde_factory(name, factory)`**: Registers a custom serde factory function under a type string [lmcache/v1/distributed/serde/factory.py:32-47]().
- **`create_serde_processor(config)`**: Instantiates a `SerdeProcessor` instance (such as `AsyncSerdeProcessor`) based on `SerdeConfig` settings [lmcache/v1/distributed/serde/factory.py:55-72]().
- **`AsyncSerdeProcessor`**: Wraps serializers and deserializers to run asynchronous background serialization tasks using task queues and thread pools.

Sources: `[lmcache/v1/distributed/serde/factory.py:32-72]`, `[lmcache/v1/distributed/serde/turboquant/turboquant.py:30-34]()`

---

## Performance, Memory Alignment, and Summary

| Format      | Compression Ratio | Target Backend      | Key Implementation Highlights                                       |
|-------------|-------------------|--------------------|--------------------------------------------------------------------|
| `naive`     | ~1x (no compression) | CPU/GPU            | Uses PyTorch pickle serialization; simple and universal            |
| `cachegen`  | ~4–8x              | GPU accelerated    | Model-aware layer bin quantization and entropy coding; fast GPU kernel encoding/decoding |
| `fp8`       | ~2x                | CPU/GPU            | Applies 8-bit float quantization; balances compression with accuracy|
| `turboquant`| ~2–4x              | GPU accelerated    | Triton kernels for fused quantization and accelerated decode with presets |
| `kivi`      | Hybrid             | CPU/GPU            | Hybrid quantization scheme (keys/values).                          |

- **CacheGen max tokens per chunk is 256** (`CACHEGEN_GPU_MAX_TOKENS_PER_CHUNK`) to optimize GPU kernel throughput and memory reuse [lmcache/storage_backend/serde/cachegen_basics.py:18]().
- **AsyncSerdeProcessor** manages concurrent serialization jobs to prevent blocking storage manager worker threads.
- **All serialization methods support batching and asynchronous operations** configured through JSON-like adapter configurations [lmcache/v1/distributed/serde/factory.py:8-13]().

Sources: `[lmcache/storage_backend/serde/cachegen_basics.py:18]`, `[lmcache/v1/distributed/serde/factory.py:8-13]`, `[docs/design/v1/distributed/serde/turboquant.md:48-51]()`

---

## Summary Diagram: Serialization Formats and Distributed Adapters

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigInput["User Serde Configuration"]
        CodecType["Serializer Factory Processor"]
        PayloadBytes["Encoded Byte Payload & Metadata"]
        BackendStorage["Remote Storage Adapter"]
    end

    subgraph "CodeEntitySpace"
        SerdeConfigObj["SerdeConfig (lmcache/v1/distributed/serde/base.py)"]
        CreateSerdeFunc["create_serde_processor (lmcache/v1/distributed/serde/factory.py)"]
        TurboQuantSerde["TurboQuantSerializer (lmcache/v1/distributed/serde/turboquant/turboquant.py)"]
        FSL2AdapterClass["FSL2Adapter (lmcache/v1/distributed/l2_adapters/fs_l2_adapter.py)"]
    end

    ConfigInput --> SerdeConfigObj
    SerdeConfigObj --> CreateSerdeFunc
    CreateSerdeFunc --> TurboQuantSerde
    TurboQuantSerde --> PayloadBytes
    PayloadBytes --> BackendStorage
    BackendStorage --> FSL2AdapterClass

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Title: Serialization Formats and Distributed Adapters Overview
This diagram maps configuration parsing, factory instantiation, and serialization mapping classes for remote L2 storage adapters.

Sources: `[lmcache/v1/distributed/serde/factory.py:55-72]`, `[lmcache/v1/distributed/serde/turboquant/turboquant.py:61-67]`, `[lmcache/v1/distributed/key_codec.py:43-91]()`

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/coding_standards.md](docs/coding_standards.md)
- [docs/design/v1/distributed/l1_manager/l1-manager-types.md](docs/design/v1/distributed/l1_manager/l1-manager-types.md)
- [docs/design/v1/distributed/memory_tags.md](docs/design/v1/distributed/memory_tags.md)
- [lmcache/v1/distributed/api.py](lmcache/v1/distributed/api.py)
- [lmcache/v1/distributed/l1_manager/shadow.py](lmcache/v1/distributed/l1_manager/shadow.py)
- [lmcache/v1/distributed/memory_manager/__init__.py](lmcache/v1/distributed/memory_manager/__init__.py)
- [lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py](lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py)
- [lmcache/v1/memory_management.py](lmcache/v1/memory_management.py)
- [tests/import_utils.py](tests/import_utils.py)
- [tests/v1/distributed/borrowing_mock.py](tests/v1/distributed/borrowing_mock.py)
- [tests/v1/distributed/test_shadow_l1_manager.py](tests/v1/distributed/test_shadow_l1_manager.py)
- [tests/v1/multiprocess/transport/test_proto_generator.py](tests/v1/multiprocess/transport/test_proto_generator.py)
- [tests/v1/test_memory_allocator_import_surface.py](tests/v1/test_memory_allocator_import_surface.py)
- [tests/v1/test_unified_sglang_kv_adapter.py](tests/v1/test_unified_sglang_kv_adapter.py)
- [tools/check_test_imports.py](tools/check_test_imports.py)

</details>



The memory management subsystem in LMCache provides a comprehensive framework for allocating, tracking, and reclaiming memory buffers used to store key-value (KV) caches across diverse hardware targets including CPU, GPU, and specialized memory spaces `[lmcache/v1/distributed/storage_manager.py:131-182]()`. 

Key responsibilities of this subsystem include:
- Managing memory objects and metadata (`MemoryObj`, `MemoryObjMetadata`) representing physical and logical buffers `[lmcache/v1/memory_management.py:144-209]()`.
- Providing specialized allocators for tensor, mixed, pinned, Device-DAX, cuFile, and paged memory `[lmcache/v1/memory_management.py:7-12]()`.
- Tracking object lifecycles using reference counts and pin counts to safely coordinate eviction `[lmcache/v1/memory_management.py:158-165]()`.
- Coordinating cross-process memory operations via the `lmcache/v1/memory_orchestrator` service.

For comprehensive details on individual allocators, object metadata, reference counting, and eviction policies, see the child page: [Memory Objects and Allocators](#7.1). For cross-process coordination, see [Memory Orchestrator Service](#7.2).

Sources: `[lmcache/v1/distributed/storage_manager.py:131-182]`, `[lmcache/v1/memory_management.py:7-209]()`

---

## 7.1. Memory Objects and Allocators

LMCache implements a robust set of memory allocators and layout abstractions to handle multi-dimensional KV data efficiently `[lmcache/v1/memory_management.py:7-131]()`. Memory buffers are wrapped inside `MemoryObj` instances which link to `MemoryObjMetadata` describing logical tensor shapes, data types, physical addresses, size, reference counts, and pin counts `[lmcache/v1/memory_management.py:144-175]`.

The `MemoryFormat` enumeration defines standardized tensor layouts (such as `KV_2LTD`, `KV_T2D`, `KV_MLA_FMT`, `EC_TD`, and `HS_TD`) to ensure correct interpretation of multi-dimensional KV tensors during serialization and hardware transfers `[lmcache/v1/memory_management.py:75-131]()`. Allocators such as `PagedTensorMemoryAllocator`, `MixedMemoryAllocator`, and `CuFileMemoryAllocator` manage memory fragmentation using an underlying `AddressManager` `[lmcache/v1/memory_management.py:7-12]()`.

For detailed technical documentation on allocator implementations, lazy allocation strategies, metadata structures, and eviction policies, see the child page: [Memory Objects and Allocators](#7.1).

Diagram: "MemoryManagementCodeArchitecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        MA["Memory Allocators"] --> MO["Memory Objects & Metadata"]
        MO --> MF["Memory Formats"]
    end

    subgraph "Code Entity Space"
        MAI["MemoryAllocatorInterface lmcache/v1/memory_management.py"]
        AM["AddressManager lmcache/v1/memory_management.py"]
        MOM["MemoryObjMetadata lmcache/v1/memory_management.py"]
        MOBJ["MemoryObj lmcache/v1/memory_management.py"]
        MFORMAT["MemoryFormat lmcache/v1/memory_management.py"]
    end

    MAI --> AM
    MOBJ --> MOM
    MOM --> MFORMAT
```

Sources: `[lmcache/v1/memory_management.py:7-209]()`

---

## 7.2. Memory Orchestrator Service

The memory orchestrator service (`lmcache/v1/memory_orchestrator`) provides cross-process coordination for memory allocation, capacity tracking, and state synchronization across multiple serving instances and worker processes. 

Key components of the orchestrator service include:
- **Server and Client Modules:** Facilitates remote memory allocation requests and inventory synchronization.
- **State Tracking:** Maintains global views of memory residency and segment allocation across tier boundaries.
- **Codecs and Protobuf Service:** Implements gRPC-based service definitions and efficient serialization codecs for cross-process communication.

For complete architectural details, service APIs, and integration patterns, see the child page: [Memory Orchestrator Service](#7.2).

Diagram: "MemoryOrchestratorArchitecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Client["Orchestrator Client"] -->|"gRPC / Protobuf"| Server["Orchestrator Server"]
        Server --> State["State Tracking & Codecs"]
    end

    subgraph "Code Entity Space"
        OSClient["MemoryOrchestratorClient lmcache/v1/memory_orchestrator"]
        OSServer["MemoryOrchestratorService lmcache/v1/memory_orchestrator"]
        OSState["StateTracker lmcache/v1/memory_orchestrator"]
    end

    OSClient --> OSServer
    OSServer --> OSState
```

Sources: `[lmcache/v1/distributed/storage_manager.py:131-182]()`

---

## Child Pages

For more technical detail and implementation specifics, please refer to the following linked sub-pages:

*   **[Memory Objects and Allocators](#7.1)** — Detailed documentation of allocator implementations (`PagedTensorMemoryAllocator`, `MixedMemoryAllocator`, `CuFileMemoryAllocator`, `DevDaxMemoryAllocator`, etc.), `MemoryObj`, `MemoryObjMetadata`, `MemoryFormat`, reference counting, and eviction policies.
*   **[Memory Orchestrator Service](#7.2)** — Comprehensive guide to `lmcache/v1/memory_orchestrator`, covering client/server components, state tracking, codecs, and the underlying protobuf service definitions.

---

# Page: Memory Objects and Allocators

# Memory Objects and Allocators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [benchmarks/microbenchmark/isolated_lru_benchmark.py](benchmarks/microbenchmark/isolated_lru_benchmark.py)
- [docs/coding_standards.md](docs/coding_standards.md)
- [lmcache/v1/distributed/eviction_policy/isolated_lru.py](lmcache/v1/distributed/eviction_policy/isolated_lru.py)
- [tests/import_utils.py](tests/import_utils.py)
- [tests/v1/distributed/test_isolated_lru_eviction_policy.py](tests/v1/distributed/test_isolated_lru_eviction_policy.py)
- [tests/v1/multiprocess/transport/test_proto_generator.py](tests/v1/multiprocess/transport/test_proto_generator.py)
- [tests/v1/test_memory_allocator_import_surface.py](tests/v1/test_memory_allocator_import_surface.py)
- [tests/v1/test_unified_sglang_kv_adapter.py](tests/v1/test_unified_sglang_kv_adapter.py)
- [tools/check_test_imports.py](tools/check_test_imports.py)

</details>



This page documents the memory management subsystem in LMCache, focusing on `MemoryObj`, `MemoryObjMetadata`, `MemoryFormat`, and concrete allocator implementations (`TensorMemoryAllocator`, `MixedMemoryAllocator`, `LazyMemoryAllocator`, `DevDaxMemoryAllocator`, `CuFileMemoryAllocator`, and `PagedTensorMemoryAllocator`). It also details reference counting, pinning semantics, and eviction policy integration (including isolated LRU eviction).

---

## 1. Memory Objects, Metadata, and MemoryFormat

In LMCache, KV cache chunks and tensors are encapsulated within `MemoryObj` and tracked using `MemoryObjMetadata` [lmcache/v1/memory_management.py:612-630](). 

- **`MemoryObj`**: Serves as the primary wrapper around physical or virtual memory regions (such as slice views of PyTorch tensors or memory-mapped files). It manages reference counts and locking states [lmcache/v1/memory_management.py:612-630]().
- **`MemoryObjMetadata`**: Stores layout details, data types, tensor shapes, and memory residency tags [lmcache/v1/memory_management.py:539-541]().
- **`MemoryFormat`**: Defines the tensor layout convention for KV caches (e.g., `MemoryFormat.KV_2LTD` or related layouts) [tests/v1/test_memory_allocator_import_surface.py:77-77]().

### Allocation to Memory Object Flow

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        direction TB
        UserAllocationRequest["UserAllocationRequest"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        MAI["MemoryAllocatorInterface.allocate"]
        AM["AddressManager.allocate"]
        MO["MemoryObj"]
        MOM["MemoryObjMetadata"]
    end

    UserAllocationRequest --> MAI
    MAI --> AM
    AM --> MO
    MO --> MOM
```
*Figure 1: Allocation flow bridging natural language request semantics to concrete memory object and metadata entities.*

Sources: `[lmcache/v1/memory_management.py:539-541]()`, `[lmcache/v1/memory_management.py:612-630]()`, `[lmcache/v1/memory_management.py:831-942]()`, `[tests/v1/test_memory_allocator_import_surface.py:77-77]()`

---

## 2. MemoryAllocatorInterface and Address Management

`MemoryAllocatorInterface` defines the abstract base class for all memory allocation strategies in LMCache [lmcache/v1/memory_management.py:831-942]().

### Core Interface Methods
- `allocate(shapes, dtypes, fmt, ...)`: Allocates and returns a `MemoryObj` instance [lmcache/v1/memory_management.py:831-942]().
- `batched_allocate(...)`: Allocates a batch of memory objects [lmcache/v1/memory_management.py:831-942]().
- `free(memory_obj)`: Releases a `MemoryObj` back to the allocator pool [lmcache/v1/memory_management.py:831-942]().

`AddressManager` manages a flat virtual address space for allocators like `TensorMemoryAllocator`, utilizing a `SortedList` of `FreeBlock` elements to track free memory regions and perform first-fit allocations with alignment [lmcache/v1/memory_management.py:944-1173]().

### Address Manager Architecture

```mermaid
classDiagram
    class AddressManager {
        -SortedList~FreeBlock~ free_block_list
        +allocate(size) int
        +free(address, size) void
        +sbrk(size) void
    }
    class FreeBlock {
        +start: int
        +size: int
        +can_be_coalesced(succ: FreeBlock) bool
    }
    AddressManager "1" *-- "*" FreeBlock : contains
```
*Figure 2: AddressManager data structures for tracking block allocations and coalescing.*

Sources: `[lmcache/v1/memory_management.py:944-1173]()`, `[lmcache/v1/memory_management.py:13-145]()`

---

## 3. Concrete Allocators

LMCache provides several specialized allocators tailored for different performance profiles and hardware environments:

- **`TensorMemoryAllocator`**: Manages sub-allocations within a single large backing `torch.Tensor` using `AddressManager` [lmcache/v1/memory_management.py:1176-1237]().
- **`MixedMemoryAllocator`**: Delegates allocation requests across heterogeneous underlying allocators (e.g., CPU and GPU pools).
- **`PagedTensorMemoryAllocator`**: Manages memory in fixed-size page segments using `PagedAddressManager`, reducing fragmentation for uniform KV blocks [tests/v1/test_memory_allocator_import_surface.py:61-64]().
- **`LazyMemoryAllocator`**: Allocates pinned CPU or NUMA memory on demand, expanding asynchronously in chunks.
- **`DevDaxMemoryAllocator`**: Allocates L1 memory objects from Device-DAX memory-mapped persistent arenas with device-level locking.
- **`CuFileMemoryAllocator`**: Manages GPU-Direct Storage (GDS) memory registration for zero-copy DMA transfers.

### Allocator Relationships

```mermaid
classDiagram
    class MemoryAllocatorInterface {
        <<interface>>
        +allocate(shapes, dtypes, fmt) MemoryObj
        +free(memory_obj)
    }
    class TensorMemoryAllocator {
        +tensor: torch.Tensor
        +address_manager: AddressManager
    }
    class MixedMemoryAllocator {
        +local_allocator: MemoryAllocatorInterface
    }
    class PagedTensorMemoryAllocator {
        +page_size: int
        +num_pages: int
    }
    class LazyMemoryAllocator {
        +_buffer: torch.Tensor
        +_expand_worker()
    }
    class DevDaxMemoryAllocator {
        +add_device(device_path, size_in_bytes)
        +remove_device(device_path, mode)
    }
    class CuFileMemoryAllocator {
        +register_memory(tensor)
        +deregister_memory(tensor)
    }

    MemoryAllocatorInterface <|-- TensorMemoryAllocator
    MemoryAllocatorInterface <|-- MixedMemoryAllocator
    MemoryAllocatorInterface <|-- PagedTensorMemoryAllocator
    MemoryAllocatorInterface <|-- LazyMemoryAllocator
    MemoryAllocatorInterface <|-- DevDaxMemoryAllocator
    MemoryAllocatorInterface <|-- CuFileMemoryAllocator
```
*Figure 3: Inheritance hierarchy of memory allocators implementing MemoryAllocatorInterface.*

Sources: `[lmcache/v1/memory_management.py:831-1237]()`, `[tests/v1/test_memory_allocator_import_surface.py:61-75]()`

---

## 4. Reference Counting and Pinning

Memory objects maintain internal reference counts to safely manage lifetimes across asynchronous transfer operations and serving engine queries:
- `ref_count_up()` and `ref_count_down()` track active references [lmcache/v1/memory_management.py:612-630]().
- When an object's reference count reaches zero, the underlying allocator's `free()` method is automatically invoked.
- Pinning flags prevent memory regions from being swapped out or reclaimed while in flight for network or disk I/O.

Sources: `[lmcache/v1/memory_management.py:612-630]()`

---

## 5. Eviction Policies and Integration with L1/L2

Memory allocators interact closely with eviction controllers and quota managers to handle resource pressure [lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-46]().
- **Eviction Policies**: Policies such as standard LRU and `IsolatedLRUEvictionPolicy` determine which cached chunks are selected for eviction when storage capacity is exhausted [lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-46]().
- **Per-Salt Tracking**: `IsolatedLRUEvictionPolicy` maintains isolated LRU lists per `cache_salt`, ensuring tenant-level isolation during eviction decisions [lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-50]().

Sources: `[lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-50]()`, `[tests/v1/distributed/test_isolated_lru_eviction_policy.py:30-47]()`

---

## 6. Thread Safety

To guarantee safe concurrent access across multiprocess server threads and worker loops:
- **`@synchronized` Decorator**: Serializes critical sections in `AddressManager` and allocator state mutations [lmcache/v1/memory_management.py:59-75]().
- **Object-Level Locks**: `TensorMemoryObj` instances use `threading.Lock` to guard reference counts and pin states [lmcache/v1/memory_management.py:612-630]().
- **Arena Locks**: Device allocators utilize host/device memory locks to protect arena modifications and allocation pools [lmcache/v1/memory_management.py:59-75]().

Sources: `[lmcache/v1/memory_management.py:59-75]`, `[lmcache/v1/memory_management.py:612-630]()`

---

# Page: Memory Orchestrator Service

# Memory Orchestrator Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/v1/client/transport/grpc_impl/client.py](lmcache/v1/client/transport/grpc_impl/client.py)
- [lmcache/v1/memory_orchestrator/_codec.py](lmcache/v1/memory_orchestrator/_codec.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/aio_server.py](lmcache/v1/multiprocess/transport/grpc_impl/aio_server.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/native_server.py](lmcache/v1/multiprocess/transport/grpc_impl/native_server.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server.py](lmcache/v1/multiprocess/transport/grpc_impl/server.py)
- [lmcache/v1/multiprocess/transport/grpc_impl/server_base.py](lmcache/v1/multiprocess/transport/grpc_impl/server_base.py)
- [lmcache/v1/transport/grpc/codecs/__init__.py](lmcache/v1/transport/grpc/codecs/__init__.py)
- [lmcache/v1/transport/grpc/codecs/base.py](lmcache/v1/transport/grpc/codecs/base.py)
- [lmcache/v1/transport/grpc/codecs/common.py](lmcache/v1/transport/grpc/codecs/common.py)
- [tests/v1/multiprocess/test_grpc_handler_errors.py](tests/v1/multiprocess/test_grpc_handler_errors.py)
- [tests/v1/platform/test_ipc_wire.py](tests/v1/platform/test_ipc_wire.py)

</details>



## Purpose and Scope

The Memory Orchestrator Service (`lmcache/v1/memory_orchestrator`) provides centralized, cross-process memory coordination, state tracking, and lifecycle management for L1 memory regions across multiple multiprocess (MP) LMCache servers. Operating as a dedicated gRPC service, it arbitrates memory reservation, fences stale or crashed client incarnations, coordinates read/write access to shared blocks, and maintains epoch-based consistency guarantees.

Sources: `lmcache/v1/memory_orchestrator/client.py:1-112` [lmcache/v1/memory_orchestrator/client.py](), `tests/v1/memory_orchestrator/test_server.py:1-53` [tests/v1/memory_orchestrator/test_server.py]()

---

## Client Architecture and State Tracking

The client-side interface is centered around `MemoryOrchestratorClient`, which runs within MP servers to communicate with the orchestrator daemon. It maintains a thread-level execution context, tracks client incarnation numbers, handles automatic batch splitting for large requests, and maps gRPC error status codes into domain-specific exceptions.

### Client Architecture and Entity Mapping Diagram

```mermaid
graph TD
    subgraph ClientCodeEntitySpace["Client Code Entity Space"]
        Client["MemoryOrchestratorClient"]
        Stub["MemoryOrchestratorStub"]
        Codec["_codec"]
        Api["api types"]
    end

    subgraph ServerCodeEntitySpace["Server Code Entity Space"]
        Servicer["OrchestratorServicer"]
        State["RegionState"]
    end

    Client -->|"uses"| Codec
    Client -->|"calls"| Stub
    Stub -->|"gRPC wire format"| Servicer
    Servicer -->|"queries/mutates"| State
    Client -->|"returns objects"| Api

    style Client fill:none,stroke:#000,stroke-width:1px
    style Stub fill:none,stroke:#000,stroke-width:1px
    style Codec fill:none,stroke:#000,stroke-width:1px
    style Api fill:none,stroke:#000,stroke-width:1px
    style Servicer fill:none,stroke:#000,stroke-width:1px
    style State fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Component architecture bridging client-side invocation classes and server-side coordination logic.*

Sources: `lmcache/v1/memory_orchestrator/client.py:53-137` [lmcache/v1/memory_orchestrator/client.py]()

### Key Client Classes and Error Handling

`MemoryOrchestratorClient` manages connection lifecycles via an insecure gRPC channel with unlimited receive length options to support high-density block lease payloads [lmcache/v1/memory_orchestrator/client.py:124-130]().

* **Client Incarnation & Region Epochs**: Every client instance generates a random 64-bit `client_incarnation` and tracks the `region_epoch` returned upon successful registration [lmcache/v1/memory_orchestrator/client.py:119-134]().
* **Exception Hierarchy (`_translate_rpc_error`)**:
  * `UNAVAILABLE` and `DEADLINE_EXCEEDED` trigger automatic retries with backoff [lmcache/v1/memory_orchestrator/client.py:41-48]().
  * `FAILED_PRECONDITION` raises `RegionFencedError`, indicating that the region requires an offline reset or client re-registration [lmcache/v1/memory_orchestrator/client.py:62-65]().
  * `INVALID_ARGUMENT`, `RESOURCE_EXHAUSTED`, and `ALREADY_EXISTS` raise `RequestRejectedError` [lmcache/v1/memory_orchestrator/client.py:42-46]().

Sources: `lmcache/v1/memory_orchestrator/client.py:41-137` [lmcache/v1/memory_orchestrator/client.py]()

---

## Codecs and Protobuf Wire Protocol

To ensure lossless serialization across process boundaries, `lmcache/v1/memory_orchestrator/_codec.py` handles translation between native Python API models (such as `WireObjectKey`, `WireLayout`, `WriteRequest`, and `ReadRequest`) and generated protobuf messages (`memory_orchestrator_pb2` and `p2p_service_pb2`) [lmcache/v1/memory_orchestrator/_codec.py:53-144]().

### Serialization Pipeline Diagram

```mermaid
graph TD
    PythonObjects["Python API Objects"] -->|"write_request_to_proto"| ProtoMsg["Protobuf Wire Messages"]
    ProtoMsg -->|"SerializeToString / gRPC"| NetworkTransport["gRPC Transport Layer"]
    NetworkTransport -->|"FromString / grpc reply"| ProtoMsgDecode["Protobuf Wire Messages"]
    ProtoMsgDecode -->|"write_request_from_proto"| PythonObjectsRestored["Restored Python Objects"]

    style PythonObjects fill:none,stroke:#000,stroke-width:1px
    style ProtoMsg fill:none,stroke:#000,stroke-width:1px
    style NetworkTransport fill:none,stroke:#000,stroke-width:1px
    style ProtoMsgDecode fill:none,stroke:#000,stroke-width:1px
    style PythonObjectsRestored fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Serialization pipeline transforming Python memory coordination objects to protobuf descriptors.*

Sources: `lmcache/v1/memory_orchestrator/_codec.py:53-144` [lmcache/v1/memory_orchestrator/_codec.py]()

### Schema Preservation
* **Object Identity & Layout Mapping**: Translates object keys, tensor shapes, and data types (`WireLayout`) into `MemoryLayoutDesc` and `ObjectKey` protobuf structures [lmcache/v1/memory_orchestrator/_codec.py:53-98]().
* **Status Translation**: Maps write/read/token statuses bidirectionally between API enums (`WriteStatus`, `ReadStatus`, `TokenStatus`) and protobuf enums using mapping dictionaries [lmcache/v1/memory_orchestrator/_codec.py:40-46]().

Sources: `lmcache/v1/memory_orchestrator/_codec.py:40-111` [lmcache/v1/memory_orchestrator/_codec.py]()

---

## Coordination Lifecycle and Data Flow

The interaction pattern between clients and the orchestrator service follows a strict protocol lifecycle: registration, reservation (write/read), state completion (finish), and session closure.

### Orchestration Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as MemoryOrchestratorClient
    participant Stub as MemoryOrchestratorStub
    participant Servicer as OrchestratorServicer
    participant State as RegionState

    Client->>Stub: DescribeRegion(env)
    Stub->>Servicer: DescribeRegion()
    Servicer->>State: Fetch contract & limits
    State-->>Servicer: RegionContract
    Servicer-->>Client: Reply contract

    Client->>Stub: Register(layout, mapped_bytes)
    Stub->>Servicer: Register()
    Servicer->>State: Record incarnation & epoch
    State-->>Servicer: RegisterResult
    Servicer-->>Client: Epoch assigned

    Client->>Stub: ReserveWrite(entries)
    Stub->>Servicer: ReserveWrite()
    Servicer->>State: Allocate offset blocks
    State-->>Servicer: Write Grants
    Servicer-->>Client: WriteGrantResult

    Client->>Stub: FinishWrite(handles)
    Stub->>Servicer: FinishWrite()
    Servicer->>State: Mark blocks ready for read
    State-->>Servicer: Close/Ack
    Servicer-->>Client: FinishResult
```

*Figure 3: Sequence of RPC calls during orchestrator registration and write reservation.*

Sources: `tests/v1/memory_orchestrator/test_server.py:175-200` [tests/v1/memory_orchestrator/test_server.py]()

### Write-Finish-Read Flow Verification
As validated in integration tests, writing items requires acquiring a write reservation grant, committing the allocation through `FinishWrite`, and subsequently permitting reader clients to execute `ReserveRead` and `FinishRead` without collision or state corruption [tests/v1/memory_orchestrator/test_server.py:175-200]().

Sources: `tests/v1/memory_orchestrator/test_server.py:175-200` [tests/v1/memory_orchestrator/test_server.py]()

---

# Page: Platform and Device Abstraction

# Platform and Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/musa/ac_dec_musa.mu](csrc/musa/ac_dec_musa.mu)
- [csrc/musa/ac_enc_musa.mu](csrc/musa/ac_enc_musa.mu)
- [csrc/musa/cachegen_kernels_musa.h](csrc/musa/cachegen_kernels_musa.h)
- [csrc/musa/cal_cdf_musa.mu](csrc/musa/cal_cdf_musa.mu)
- [csrc/musa/pybind_musa.mu](csrc/musa/pybind_musa.mu)
- [lmcache/v1/platform/cache_context.py](lmcache/v1/platform/cache_context.py)
- [lmcache/v1/platform/devices/cpu/cache_context.py](lmcache/v1/platform/devices/cpu/cache_context.py)
- [lmcache/v1/platform/devices/cuda/cache_context.py](lmcache/v1/platform/devices/cuda/cache_context.py)
- [lmcache/v1/platform/devices/musa/cache_context.py](lmcache/v1/platform/devices/musa/cache_context.py)
- [lmcache/v1/platform/devices/musa/device_ops.py](lmcache/v1/platform/devices/musa/device_ops.py)
- [lmcache/v1/platform/devices/npu/cache_context.py](lmcache/v1/platform/devices/npu/cache_context.py)
- [setup_extensions/build_profiles/musa.py](setup_extensions/build_profiles/musa.py)
- [tests/v1/multiprocess/test_mq_handler_helpers.py](tests/v1/multiprocess/test_mq_handler_helpers.py)
- [tests/v1/multiprocess/test_native_state_lookup.py](tests/v1/multiprocess/test_native_state_lookup.py)
- [tests/v1/platform/devices/musa/test_cachegen_musa.py](tests/v1/platform/devices/musa/test_cachegen_musa.py)
- [tests/v1/platform/test_device_ops.py](tests/v1/platform/test_device_ops.py)

</details>



## Purpose and Scope

This page provides a high-level overview of LMCache's multi-hardware platform layer, which handles device detection, hardware abstraction via the `DeviceOps` plugin architecture, native compiled kernels, and KV format layout invariance [docs/design/v1/platform/device_ops_design.md:1-16](). 

Key responsibilities include:
1. **Device Detection and Ops Abstraction (`DeviceOps`):** Decoupling hardware-specific operations via a strategy base class (`DeviceOps`) and dynamic registry lookup (`resolve_device_ops`) [docs/design/v1/platform/device_ops_design.md:7-16]().
2. **External Device Plugins:** Allowing third-party hardware accelerators to register via standard Python entry points (`lmcache.device_plugins`) [docs/design/v1/platform/device-plugin-architecture.md:21-30]().
3. **Native Kernels & KV Formats:** Managing compiled C++ kernels (`csrc`) and layout-invariant KV cache specifications [docs/design/v1/platform/device_ops_design.md:24-27]().

For detailed sub-topics, see the child pages:
- [Device Ops and Plugin Architecture](#8.1) — DeviceOps interface, device specs and detection, per-device plugins (CUDA, ROCm, SYCL/XPU, MUSA, MLU, NPU, RBLN, Neuron), cache contexts and streams.
- [Native Kernels (csrc)](#8.2) — CUDA/SYCL/MUSA kernels in csrc: block transfer, blend kernels, cachegen codec, event recorder, lmcache_native module and torch_ops fallbacks.
- [KV Formats and Layout Invariance](#8.3) — gpu_connector/kv_format specs and detectors, layout-invariant design, per-layer tuple formats and format normalization.
- [GPU Direct Storage Backends](#8.4) — gds_backends (cufile, hipfile, mufile, phx, ugds), driver discovery, gds_context and GDS-backed L1 memory.

Sources: [docs/design/v1/platform/device_ops_design.md:1-16](), [docs/design/v1/platform/device-plugin-architecture.md:21-30]()

---

## System Architecture and Platform Abstraction

The platform and device abstraction layer uses an inheritance-based strategy pattern where `DeviceOps` supplies a pure-torch baseline and hardware subclasses selectively bind compiled native modules [docs/design/v1/platform/device_ops_design.md:12-16]().

Title: Platform and Device Abstraction Architecture
```mermaid
graph TB
    subgraph "Detection_Layer"
        Detect["_device_detect.py"] --> Reg["_build_backend_registry()"]
        Reg --> Spec["DeviceSpec Base Class"]
    end

    subgraph "Ops_Abstraction"
        Spec --> Ops["DeviceOps Base Class"]
        Ops --> TorchBase["torch_ops.py Baseline"]
        Ops -. subclass .-> CudaOps["CudaDeviceOps"]
        Ops -. subclass .-> MusaOps["MusaDeviceOps"]
        Ops -. subclass .-> XpuOps["XpuDeviceOps"]
    end

    subgraph "Plugin_System"
        Plugins["lmcache.device_plugins EntryPoints"] -.-> Spec
    end
```
Sources: [docs/design/v1/platform/device_ops_design.md:12-16](), [docs/design/v1/platform/device-plugin-architecture.md:21-30](), [lmcache/v1/platform/__init__.py:50-54]()

For interface specifications, see [Device Ops and Plugin Architecture](#8.1). For native execution details, see [Native Kernels (csrc)](#8.2).

---

## Device Discovery and Resolution Flow

Device and backend resolution occurs dynamically at runtime, prioritizing explicit environment configuration (`LMCACHE_DEVICE_BACKEND`) over automatic availability probing [docs/design/v1/platform/device-plugin-architecture.md:63-90]().

Title: Device Resolution Sequence
```mermaid
sequenceDiagram
    participant Caller as "Client / Runtime"
    participant Platform as "lmcache.v1.platform"
    participant Registry as "_build_backend_registry()"
    participant Spec as "DeviceSpec"

    Caller->>Platform: "resolve_device_ops(device_type)"
    Platform->>Registry: "_resolve_device_spec(device_type)"
    Registry->>Spec: "Check is_available() & Environment Variables"
    Spec-->>Registry: "Selected DeviceSpec"
    Registry-->>Platform: "Cached DeviceSpec Instance"
    Platform->>Spec: "get_ops() / ensure_native()"
    Spec-->>Caller: "Initialized DeviceOps Instance"
```
Sources: [docs/design/v1/platform/__init__.py:130-181](), [docs/design/v1/platform/device-plugin-architecture.md:63-90]()

For format normalization and layout handling, see [KV Formats and Layout Invariance](#8.3). For direct storage mechanisms, see [GPU Direct Storage Backends](#8.4).

---

## Summary of Sub-Topics and Navigation

| Sub-Topic | Description | See Page |
|---|---|---|
| Device Ops and Plugin Architecture | DeviceOps interface, device specs and detection, per-device plugins, cache contexts. | [Device Ops and Plugin Architecture](#8.1) |
| Native Kernels (csrc) | CUDA/SYCL/MUSA kernels, block transfer, blend kernels, cachegen codec, torch fallbacks. | [Native Kernels (csrc)](#8.2) |
| KV Formats and Layout Invariance | gpu_connector/kv_format specs, layout-invariant design, per-layer tuple formats. | [KV Formats and Layout Invariance](#8.3) |
| GPU Direct Storage Backends | gds_backends (cufile, hipfile, mufile, phx, ugds), driver discovery, GDS L1 memory. | [GPU Direct Storage Backends](#8.4) |

Sources: [docs/design/v1/platform/device_ops_design.md:1-16](), [docs/design/v1/platform/device-plugin-architecture.md:1-30]()

---

# Page: Device Ops and Plugin Architecture

# Device Ops and Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/musa/ac_dec_musa.mu](csrc/musa/ac_dec_musa.mu)
- [csrc/musa/ac_enc_musa.mu](csrc/musa/ac_enc_musa.mu)
- [csrc/musa/cachegen_kernels_musa.h](csrc/musa/cachegen_kernels_musa.h)
- [csrc/musa/cal_cdf_musa.mu](csrc/musa/cal_cdf_musa.mu)
- [csrc/musa/pybind_musa.mu](csrc/musa/pybind_musa.mu)
- [lmcache/v1/platform/cache_context.py](lmcache/v1/platform/cache_context.py)
- [lmcache/v1/platform/devices/cpu/cache_context.py](lmcache/v1/platform/devices/cpu/cache_context.py)
- [lmcache/v1/platform/devices/cuda/cache_context.py](lmcache/v1/platform/devices/cuda/cache_context.py)
- [lmcache/v1/platform/devices/musa/cache_context.py](lmcache/v1/platform/devices/musa/cache_context.py)
- [lmcache/v1/platform/devices/musa/device_ops.py](lmcache/v1/platform/devices/musa/device_ops.py)
- [lmcache/v1/platform/devices/npu/cache_context.py](lmcache/v1/platform/devices/npu/cache_context.py)
- [setup_extensions/build_profiles/musa.py](setup_extensions/build_profiles/musa.py)
- [tests/v1/multiprocess/test_mq_handler_helpers.py](tests/v1/multiprocess/test_mq_handler_helpers.py)
- [tests/v1/multiprocess/test_native_state_lookup.py](tests/v1/multiprocess/test_native_state_lookup.py)
- [tests/v1/platform/devices/musa/test_cachegen_musa.py](tests/v1/platform/devices/musa/test_cachegen_musa.py)
- [tests/v1/platform/test_device_ops.py](tests/v1/platform/test_device_ops.py)

</details>



## Purpose and Scope

This document details LMCache's platform and hardware abstraction architecture implemented under `lmcache/v1/platform/`. The subsystem unifies accelerator-specific operations through the `DeviceOps` strategy base class, dynamic `DeviceSpec` discovery, external plugin entry-point loading (`lmcache.device_plugins`), device-specific cache contexts (`BaseCacheContext`, `CPUCacheContext`, `GPUCacheContext`), streams, and synchronization primitives.

Sources: `[docs/design/v1/platform/device_ops_design.md:1-142]`, `[docs/design/v1/platform/device-plugin-architecture.md:1-125]`, `[lmcache/v1/platform/__init__.py:1-230]()`, `[lmcache/v1/platform/cache_context.py:1-140]()`

---

## The `DeviceOps` Interface and Dispatch Model

The `DeviceOps` class (`lmcache/v1/platform/base/device_ops.py`) serves as the single source of truth for all tensor operations, staging copies, shape descriptors, and arithmetic codec kernels. Rather than maintaining a separate pure-CPU python fallback module, the `DeviceOps` base class implements the PyTorch/CPU baseline directly. Subclasses override only accelerated methods while inheriting the baseline via normal Method Resolution Order (MRO).

### Dispatch Mechanism and Native Rebinding

- **Method Derivation:** Op names are dynamically derived from the class body of `DeviceOps` using `inspect.isfunction()`, excluding infrastructure helpers such as `ensure_native` and `bind_native` `[tests/v1/platform/test_device_ops.py:39-49]()`.
- **Lazy Native Binding:** Concrete backend implementations invoke `self.bind_native(module)` inside their `ensure_native()` method. `bind_native` iterates over class-declared methods and attributes, dynamically rebinding compiled native callables (e.g., from `lmcache.cuda_ops`, `lmcache.xpu_ops`, or `lmcache.musa_ops`) as instance attributes to shadow the CPU baseline.
- **Pointer-to-Tensor Construction:** Raw-pointer tensor reconstruction is routed through `DeviceOps.tensor_from_ptr()`, allowing devices like CPU, CUDA, MUSA, and NPU to supply custom buffer wrapping without altering high-level transfer modules.

Sources: `[docs/design/v1/platform/device_ops_design.md:37-142]`, `[tests/v1/platform/test_device_ops.py:39-133]()`, `[lmcache/v1/platform/devices/musa/device_ops.py:1-106]()`

---

## Device Specifications, Detection, and External Plugin Registry

Hardware backend metadata, detection rules, and capabilities are encapsulated by subclasses of `DeviceSpec` (`lmcache/v1/platform/base/device_spec.py`). 

### Detection and Resolution Flow

The platform initializes registries by scanning built-in accelerator implementations under `lmcache/v1/platform/devices/` and querying `importlib.metadata` for external entry points registered under the `lmcache.device_plugins` group.

Title: "DeviceSpecResolutionFlow"
```mermaid
graph TD
    Startup["Startup"] --> BuildRegistry["_build_backend_registry()"]
    BuildRegistry --> ScanPlugins["ScanBuiltinAndExternalPlugins"]
    ScanPlugins --> BuildDeviceReg["_build_device_registry()"]
    BuildDeviceReg --> ResolveOps["resolve_device_ops(device_type)"]
    ResolveOps --> CheckEnv["CheckLMCACHE_DEVICE_BACKEND"]
    CheckEnv --> ProbeDevice["ProbeDeviceIsAvailable()"]
    ProbeDevice --> CachedSpec["CachedDeviceSpecInstance"]
```
Sources: `[docs/design/v1/platform/device-plugin-architecture.md:50-75]`, `[lmcache/v1/platform/__init__.py:130-181]()`

### External Plugin Requirements

External distributions publish a `DeviceSpec` subclass via setuptools entry points:
```toml
[project.entry-points."lmcache.device_plugins"]
foo = "lmcache_foo.device:FooDeviceSpec"
```
Plugins must satisfy strict validation rules:
1. Concrete subclass of `DeviceSpec` with a zero-argument constructor.
2. Non-empty lowercase `backend_name` and `device_type`.
3. Deferred native imports; hardware probing must be isolated inside `is_available()` to prevent import-time failures on absent hardware.

Sources: `[docs/design/v1/platform/device-plugin-architecture.md:21-48]`

---

## Cache Contexts and Platform-Agnostic Creation

Cache contexts manage shape metadata, vLLM/serving engine GPU tensor wrapping, block IDs, and temporary staging buffers for chunk transfers. The platform-agnostic factory function `create_cache_context` (`lmcache/v1/platform/cache_context.py`) dispatches creation based on the device type detected from wrapper classes `[lmcache/v1/platform/cache_context.py:48-140]()`.

- **`create_cache_context`:** Inspects `kv_caches` via `_detect_device_type(kv_caches)`, queries the device spec registry, and delegates construction without serving engine branching `[lmcache/v1/platform/cache_context.py:76-140]()`.
- **`CPUCacheContext`:** Used for CPU-only fallback or POSIX shared memory (POSIX-SHM) scenarios where tensors are reconstructed from `CpuShmTensorWrapper` and stubbed stream objects (`StubStream`) prevent importing `cupy` `[lmcache/v1/platform/devices/cpu/cache_context.py:50-132]()`.

Sources: `[lmcache/v1/platform/cache_context.py:1-140]()`, `[lmcache/v1/platform/devices/cpu/cache_context.py:1-175]()`

---

## Per-Device Plugins, Streams, and Native Kernels

LMCache supports diverse hardware platforms through built-in device plugins and native kernel extensions:

- **CUDA / ROCm:** Managed via `CudaDeviceOps` and `RocmDeviceOps`, loading compiled bindings from `lmcache.cuda_ops` (`csrc/cuda/`).
- **Intel SYCL / XPU:** Implemented via `XpuDeviceOps`, binding optimized SYCL kernels and enums from `lmcache.xpu_ops` (`csrc/sycl/`) with fallback to torch operations.
- **Moore Threads MUSA:** Implemented via `MusaDeviceOps` (`lmcache/v1/platform/devices/musa/device_ops.py`) and built via `MusaProfile` (`setup_extensions/build_profiles/musa.py`). It exports `lmcache.musa_ops` (`csrc/musa/pybind_musa.mu`), compiling CacheGen arithmetic encoder/decoder kernels (`calculate_cdf_musa`, `encode_musa_new`, `decode_musa_new`, `decode_musa_prefsum`) using `mcc` and `torch_musa` `[csrc/musa/ac_enc_musa.mu:1-130]`, `[csrc/musa/ac_dec_musa.mu:1-155]`.
- **Ascend NPU, Rebellions RBLN, AWS Neuron, and MLU:** Integrated via dedicated device specs and specialized block transfer routines (e.g., `transfer_with_address_kernel` in `lmcache/v1/platform/native_block_transfer.py`). Stream-ordered callbacks use backend-specific adapters such as `_MUSAHostCallbackStream` (`lmcache/v1/platform/devices/musa/cache_context.py`) and `_NpuHostCallbackStream` (`lmcache/v1/platform/devices/npu/cache_context.py`).

Sources: `[setup_extensions/build_profiles/musa.py:1-113]`, `[csrc/musa/pybind_musa.mu:1-23]`, `[lmcache/v1/platform/devices/musa/device_ops.py:49-106]`, `[lmcache/v1/platform/devices/musa/cache_context.py:54-96]`, `[lmcache/v1/platform/devices/npu/cache_context.py:38-78]()`, `[docs/design/v1/platform/device_ops_design.md:20-34]`

---

## System Mappings: Natural Language to Code Entities

### Device Abstraction Mapping

Title: "DeviceAbstractionMapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        CPUFallback["CPUTorchBaseline"]
        CUDAAcceleration["CUDANativeKernels"]
        MUSAArithmeticCodec["MUSACacheGenCodec"]
        ExternalPluginLoader["ExternalWheelEntrypoint"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        BaseOps["DeviceOps"]
        CudaOps["CudaDeviceOps"]
        MusaOps["MusaDeviceOps"]
        PluginRegistry["_build_backend_registry"]
        CacheContext["create_cache_context"]
    end

    CPUFallback -->|Inherits| BaseOps
    CUDAAcceleration -->|Binds| CudaOps
    MUSAArithmeticCodec -->|Implements| MusaOps
    ExternalPluginLoader -->|Discovers| PluginRegistry
    PluginRegistry -->|Resolves| CacheContext
```
Sources: `[docs/design/v1/platform/device_ops_design.md:37-142]`, `[docs/design/v1/platform/device-plugin-architecture.md:21-75]`, `[lmcache/v1/platform/devices/musa/device_ops.py:49-106]`

### MUSA Kernel and Codec Mapping

Title: "MUSAKernelAndCodecMapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        CalculateCDF["CalculateCumulativeDistributionFunction"]
        ArithmeticEncode["BoundedArithmeticEncoder"]
        ArithmeticDecode["BoundedArithmeticDecoder"]
        PointerTensor["MusaTensorFromDataPointer"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        CdfKernel["calculate_cdf_musa"]
        EncodeKernel["encode_musa_new"]
        DecodeKernel["decode_musa_new"]
        PrefsumKernel["decode_musa_prefsum"]
        PtrCtor["construct_musa_tensor_from_data_pointer"]
    end

    CalculateCDF --> CdfKernel
    ArithmeticEncode --> EncodeKernel
    ArithmeticDecode --> DecodeKernel
    ArithmeticDecode --> PrefsumKernel
    PointerTensor --> PtrCtor
```
Sources: `[csrc/musa/cachegen_kernels_musa.h:1-25]`, `[csrc/musa/pybind_musa.mu:1-23]`, `[lmcache/v1/platform/devices/musa/device_ops.py:32-34]`

---

# Page: Native Kernels (csrc)

# Native Kernels (csrc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/cuda/mp_mem_kernels.cu](csrc/cuda/mp_mem_kernels.cu)
- [csrc/cuda/mp_mem_kernels_detail.cuh](csrc/cuda/mp_mem_kernels_detail.cuh)
- [csrc/musa/ac_dec_musa.mu](csrc/musa/ac_dec_musa.mu)
- [csrc/musa/ac_enc_musa.mu](csrc/musa/ac_enc_musa.mu)
- [csrc/musa/cachegen_kernels_musa.h](csrc/musa/cachegen_kernels_musa.h)
- [csrc/musa/cal_cdf_musa.mu](csrc/musa/cal_cdf_musa.mu)
- [csrc/musa/pybind_musa.mu](csrc/musa/pybind_musa.mu)
- [lmcache/v1/platform/devices/musa/device_ops.py](lmcache/v1/platform/devices/musa/device_ops.py)
- [setup_extensions/build_profiles/musa.py](setup_extensions/build_profiles/musa.py)
- [tests/v1/platform/devices/musa/test_cachegen_musa.py](tests/v1/platform/devices/musa/test_cachegen_musa.py)
- [tests/v1/platform/test_device_ops.py](tests/v1/platform/test_device_ops.py)

</details>



This page documents the native GPU kernels and compiled C++/CUDA/SYCL/MUSA extension modules in LMCache (`csrc/`), which provide high-performance block transfer, arithmetic coding (CacheGen codec), event recording, and memory layout transformations between GPU paged memory and LMCache storage formats.

---

## 1. Extension Modules and Architecture

LMCache exposes native hardware acceleration through compiled pybind11 extension modules that map directly to hardware backends:
- **`lmcache.cuda_ops` (`lmcache.c_ops`)**: CUDA-based memory and codec bindings compiled from `csrc/cuda/` [csrc/cuda/pybind.cpp:22-125]().
- **`lmcache.xpu_ops`**: SYCL/XPU kernel bindings compiled from `csrc/sycl/` for Intel discrete accelerators [csrc/sycl/pybind_sycl.cpp:22-111]().
- **`lmcache.musa_ops`**: MUSA kernel bindings compiled from `csrc/musa/` for Moore Threads GPUs [setup_extensions/build_profiles/musa.py:73-89](), [csrc/musa/pybind_musa.mu:18-23]().
- **`lmcache_native`**: A portable shared C++ extension module registering foundational enums and data structures across all platforms.

```mermaid
graph TD
  subgraph "Python Namespace Space"
    PyCUDA["lmcache.cuda_ops"]
    PyMusa["lmcache.musa_ops"]
    PyNative["lmcache_native"]
  end

  subgraph "C++ Extension Binding Space"
    CppCUDA["csrc/cuda/pybind.cpp"]
    CppMusa["csrc/musa/pybind_musa.mu"]
    CppNative["csrc/lmcache_native/pybind.cpp"]
  end

  subgraph "Native Kernel Space"
    KernelCUDA["csrc/cuda/mp_mem_kernels.cu"]
    KernelMusa["csrc/musa/ac_enc_musa.mu"]
  end

  PyCUDA --> CppCUDA
  PyMusa --> CppMusa
  PyNative --> CppNative
  CppCUDA --> KernelCUDA
  CppMusa --> KernelMusa
```
Sources: [csrc/cuda/pybind.cpp:22-125](), [csrc/musa/pybind_musa.mu:18-23](), [setup_extensions/build_profiles/musa.py:73-89]()

---

## 2. Common Native Types and Enums (`lmcache_native`)

The `lmcache_native` module provides core structural descriptors and enums that bridge Python control logic and C++ memory operations:
- **`TransferDirection`**: Defines data movement direction (`H2D` = 0, `D2H` = 1) [tests/v1/platform/test_device_ops.py:24]().
- **`EngineKVFormat`**: Identifies serving engine tensor memory layouts (e.g., vLLM paged layouts, FlashAttention, SGLang layouts) [tests/v1/platform/test_device_ops.py:24]().
- **`PageBufferShapeDesc`**: Portable descriptor specifying tensor dimensions, page shapes, and data types across device boundaries [tests/v1/platform/test_device_ops.py:34]().

Sources: [tests/v1/platform/test_device_ops.py:24-34]()

---

## 3. Multi-Layer and Block Transfer Kernels

Multi-layer and block-level KV transfers gather and scatter paged key-value cache entries between serving engine GPU memory pools and LMCache host or device buffers.

- **`multi_layer_block_kv_transfer`**: Executes block-granular copies using GPU thread blocks mapped to token channels and layer indices [tests/v1/platform/test_device_ops.py:153]().
- **MusaDeviceOps Integration**: On MUSA platforms, `MusaDeviceOps` intercepts tensor-backed operands and dispatches to native MUSA routines or falls back to pure-Python/PyTorch references [tests/v1/platform/test_device_ops.py:153](), [lmcache/v1/platform/devices/musa/device_ops.py:164-188]().

```mermaid
graph TD
  subgraph "Python Layer"
    OpCaller["MusaDeviceOps.multi_layer_block_kv_transfer"]
  end

  subgraph "Native Wrapper"
    NativeMod["native_kv_transfer.try_native_multi_layer_block_kv_transfer"]
  end

  subgraph "C++ MUSA Extension"
    MusaOps["lmcache.musa_ops"]
  end

  OpCaller --> NativeMod --> MusaOps
```
Sources: [tests/v1/platform/test_device_ops.py:153](), [lmcache/v1/platform/devices/musa/device_ops.py:164-188]()

---

## 4. CacheGen Arithmetic Codec Kernels

CacheGen kernels implement high-throughput arithmetic coding for compressed KV cache transport. They comprise CDF calculation, encoding, and decoding routines.

- **`calculate_cdf` / `calculate_cdf_musa`**: Computes token frequency histograms and normalized cumulative distribution functions across layer-channel pairs [csrc/musa/cal_cdf_musa.mu:75-139]().
- **`encode_fast_new`**: Performs bounded arithmetic encoding into output byte buffers using shared-memory CDF tables [csrc/musa/ac_enc_musa.mu:36-87]().
- **`decode_fast_new` and `decode_fast_prefsum`**: Arithmetic decoding supporting padded streams or prefix-sum offset tracking [csrc/musa/ac_dec_musa.mu:33-154]().

```mermaid
graph LR
  InputTensor["input_sym"] --> CalcCDF["calculate_cdf_musa"]
  CalcCDF --> EncKernel["encode_kernel"]
  EncKernel --> OutputBuffer["output_buffer"]
  OutputBuffer --> DecKernel["decode_kernel"]
  DecKernel --> OutputTensor["output"]
```
Sources: [csrc/musa/cal_cdf_musa.mu:75-139](), [csrc/musa/ac_enc_musa.mu:36-87](), [csrc/musa/ac_dec_musa.mu:33-154]()

---

## 5. Direct Copy-Engine Transfer (`cudaMemcpyBatchAsync`)

To eliminate SM kernel launch overhead for contiguous token-major tensor layouts, LMCache leverages direct copy engines:
- **`batch_memcpy_supported()`**: Verifies CUDA driver/runtime support (CUDA >= 12.8 or ROCm/HIP >= 7.15) [csrc/cuda/mp_mem_kernels.cuh:66-71]().
- **`direct_copy_format_supported()`**: Confirms format compatibility [csrc/cuda/mp_mem_kernels.cuh:73-80]().
- **`execute_direct_copy_transfer()`**: Issues batched asynchronous 1D/3D memory copies (`cudaMemcpyBatchAsync`) on the active device stream [csrc/cuda/mp_mem_kernels.cuh:110-114]().

Sources: [csrc/cuda/mp_mem_kernels.cuh:53-114]()

---

## 6. Event Recorder and Stream Host Callbacks

The event recorder captures asynchronous CUDA/hardware stream milestones without Python GIL contention using low-overhead driver host callbacks [csrc/cuda/event_recorder.cpp:64-73]().

- **`lmcache_wall_clock_time()`**: Combines `system_clock` and `steady_clock` to provide monotonic timestamps resistant to NTP time adjustments [csrc/cuda/event_recorder.cpp:28-34]().
- **`record_event_on_stream()`**: Enqueues a host function callback (`event_host_callback`) onto a GPU stream [csrc/cuda/event_recorder.cpp:78-93]().
- **`drain_recorded_events()`**: Safely flushes the thread-safe `EventRecorder` ring buffer for consumption by telemetry and tracing pipelines [csrc/cuda/event_recorder.cpp:53-58](), [csrc/cuda/event_recorder.cpp:95-105]().

Sources: [csrc/cuda/event_recorder.cpp:28-105]()

---

## 7. Platform Fallbacks and Pythonic Wrappers (`torch_ops`)

When compiled native extensions are absent (e.g., CPU-only environments or missing accelerator SDKs), LMCache automatically falls back to pure-PyTorch or Numba implementations under `lmcache/v1/platform/torch_ops/` [setup_extensions/build_profiles/musa.py:12-18]().
- `DeviceOps` subclasses dynamically resolve native ops if available, or fall back to baseline implementations ensuring transparent execution across CUDA, SYCL, MUSA, and CPU hosts [tests/v1/platform/test_device_ops.py:114-121]().

Sources: [setup_extensions/build_profiles/musa.py:12-18](), [tests/v1/platform/test_device_ops.py:114-121]()

---

# Page: KV Formats and Layout Invariance

# KV Formats and Layout Invariance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_rocm_torch210_wheel.sh](.github/scripts/build_rocm_torch210_wheel.sh)
- [csrc/engine_kv_format.h](csrc/engine_kv_format.h)
- [docs/design/cli/commands/describe.md](docs/design/cli/commands/describe.md)
- [docs/design/v1/gpu_connector/layout-invariant.md](docs/design/v1/gpu_connector/layout-invariant.md)
- [docs/design/v1/multiprocess/raw_cuda_ipc.md](docs/design/v1/multiprocess/raw_cuda_ipc.md)
- [docs/source/cli/bench.rst](docs/source/cli/bench.rst)
- [lmcache/integration/vllm/utils.py](lmcache/integration/vllm/utils.py)
- [tests/v1/gpu_connector/test_blocks_first_cs_kv_format.py](tests/v1/gpu_connector/test_blocks_first_cs_kv_format.py)
- [tests/v1/gpu_connector/test_per_layer_kv_tuple_format.py](tests/v1/gpu_connector/test_per_layer_kv_tuple_format.py)
- [tests/v1/platform/devices/mlu/test_mlu_transfer.py](tests/v1/platform/devices/mlu/test_mlu_transfer.py)

</details>



## Purpose and Scope
This page details the KV cache layout-invariant design, format specification framework, detection pipelines, and format normalization in LMCache. LMCache relies on a single source of truth for parsing and interpreting GPU KV cache structures across diverse inference engines (such as vLLM and SGLang) and accelerator backends (CUDA, ROCm, Ascend, MLU, etc.) [docs/design/v1/gpu_connector/layout-invariant.md:1-10]().

Sources: [docs/design/v1/gpu_connector/layout-invariant.md:1-15]()

---

## Overview and Layout-Invariant Design Principle

The layout-invariant architecture ensures that `normalize_kv_and_discover_format` is the sole entry point responsible for parsing KV cache layouts [docs/design/v1/gpu_connector/layout-invariant.md:5-10](). It returns both the canonical (post-permute) representation and the detected format identifier, eliminating the need for independent normalization steps across downstream modules [docs/design/v1/gpu_connector/layout-invariant.md:5-10](). 

Downstream consumers query layout dimensions using facade helpers in `lmcache/v1/gpu_connector/utils.py` (or `lmcache/v1/common/utils.py`) that accept an `EngineKVFormat` enum argument [docs/design/v1/gpu_connector/layout-invariant.md:8-15]().

The canonical input type representing any discovered KV cache structure is defined as:
```python
DiscoverableKVCache = Union[torch.Tensor, list["DiscoverableKVCache"]]
```
[docs/design/v1/gpu_connector/layout-invariant.md:17-21]()

Valid input structures map to three primary shapes:
- A single `torch.Tensor` (e.g., vLLM cross-layer, TRT-LLM) [docs/design/v1/gpu_connector/layout-invariant.md:23-25]().
- A flat `list[torch.Tensor]` (e.g., vLLM per-layer and unified SGLang components) [docs/design/v1/gpu_connector/layout-invariant.md:23-26]().
- A nested `list[list[torch.Tensor]]` (e.g., legacy split K/V kernel layouts) [docs/design/v1/gpu_connector/layout-invariant.md:23-27]().

Sources: [docs/design/v1/gpu_connector/layout-invariant.md:1-30](), [lmcache/v1/gpu_connector/utils.py:1-27]()

---

## Package Structure and Single Source of Truth

The layout parsing and format specification system is organized under `lmcache/v1/gpu_connector/kv_format/` [docs/design/v1/gpu_connector/layout-invariant.md:32-38](). The package divides logic into foundational types, view recovery (`attempt_permute_to_contiguous_view`), detection orchestration, geometry specs, and engine detectors [docs/design/v1/gpu_connector/layout-invariant.md:39-51]().

Diagram: KV Format Package Architecture (Code Entity Space)
```mermaid
graph TD
    Root["kv_format/"] --> Types["types.py: DiscoverableKVCache, LayoutHints"]
    Root --> Contig["contiguity.py: attempt_permute_to_contiguous_view"]
    Root --> Detect["detection.py: detect_format()"]
    Root --> Specs["specs/: KVFormatSpec ABC, registry.py, <engine_kv_format>.py"]
    Root --> Detectors["detectors/: EngineDetector ABC, registry.py, <engine>.py"]

    subgraph "Code Entity Space"
        Types
        Contig
        Detect
        Specs
        Detectors
    end
```
Sources: [docs/design/v1/gpu_connector/layout-invariant.md:32-51]()

---

## Format Spec Framework and Static Facts

Each `EngineKVFormat` maps to a unique `KVFormatSpec` subclass defined in `lmcache/v1/gpu_connector/kv_format/specs/` [docs/design/v1/gpu_connector/layout-invariant.md:53-58](). These specs describe physical geometry rather than engine identities [docs/design/v1/gpu_connector/layout-invariant.md:53-58]().

Static layout flags are defined as class attributes on `KVFormatSpec` (in `lmcache/v1/gpu_connector/kv_format/specs/base.py`), defaulting to `False` [docs/design/v1/gpu_connector/layout-invariant.md:58-65](). Consumers access them via `get_spec_class(fmt)` [docs/design/v1/gpu_connector/layout-invariant.md:65-71](). 

Key attributes include:
- Structural shape flags: `is_cross_layer`, `is_kv_list`, `is_layer_list` [docs/design/v1/gpu_connector/kv_format/specs/base.py:146-152]()
- Modifiers: `is_mla`, `is_hnd`, `is_fused_packed`, `is_two_major`, `is_pbs_fused`, `requires_blocked_scale_repacking`, `supports_dim0_padding` [docs/design/v1/gpu_connector/kv_format/specs/base.py:154-175]()

The underlying backend-agnostic enum `EngineKVFormat` is defined in `csrc/engine_kv_format.h`, where member names act as layout legends (`_`-joined tokens where `X` denotes list boundaries) [csrc/engine_kv_format.h:15-36]().

Sources: [docs/design/v1/gpu_connector/layout-invariant.md:53-93](), [csrc/engine_kv_format.h:1-183](), [lmcache/v1/gpu_connector/kv_format/specs/base.py:95-175]()

---

## Detection and Normalization Pipeline

Format detection is managed by engine-specific detectors under `lmcache/v1/gpu_connector/kv_format/detectors/` [docs/design/v1/gpu_connector/layout-invariant.md:105-112](). 

The detection sequence proceeds as follows:
1. `detect_format` performs contiguous-view recovery using `attempt_permute_to_contiguous_view` [docs/design/v1/gpu_connector/layout-invariant.md:105-109]().
2. Control is dispatched to the corresponding `EngineDetector` implementation (e.g., for vLLM or SGLang) [docs/design/v1/gpu_connector/layout-invariant.md:105-109]().
3. The detector inspects list depths and tensor dimensions, returning a normalized `(format, kv)` pair [docs/design/v1/gpu_connector/layout-invariant.md:108-112]().

Diagram: Format Detection Pipeline Flow (Natural Language Space to Code Entity Space)
```mermaid
sequenceDiagram
    participant User as "Caller / Connector"
    participant Utils as "lmcache.v1.gpu_connector.utils"
    participant Detector as "detectors/<engine>.py"
    participant Spec as "kv_format.specs"

    User->>Utils: "normalize_kv_and_discover_format(kv_caches, serving_engine)"
    Utils->>Detector: "detect_format(kv_caches, serving_engine, layout_hints)"
    Detector->>Detector: "attempt_permute_to_contiguous_view()"
    Detector->>Detector: "discover(kv, hints) -> (format, kv)"
    Detector-->>Utils: "Returns (EngineKVFormat, normalized_kv)"
    Utils->>Spec: "get_spec(normalized_kv, format)"
    Spec-->>Utils: "KVFormatSpec instance"
    Utils-->>User: "(EngineKVFormat, normalized_kv)"
```
Sources: [docs/design/v1/gpu_connector/layout-invariant.md:105-112](), [lmcache/v1/gpu_connector/utils.py:148-170]()

---

## Per-Layer Tuple Formats and Geometry Mapping

Certain execution engines (such as vLLM-Ascend) register KV caches as per-layer lists where each layer contains its own `(K, V)` tuple of paged `[num_blocks, block_size, num_heads, head_size]` tensors, classified as `EngineKVFormat.NL_X_TWO_X_NB_BS_NH_HS` [tests/v1/gpu_connector/test_per_layer_kv_tuple_format.py:2-8]().

The spec `NL_X_TWO_X_NB_BS_NH_HS_Spec` in `lmcache/v1/gpu_connector/kv_format/specs/nl_x_two_x_nb_bs_nh_hs.py` manages these structures:
- `kv_size()` returns `2` for separate K and V planes per layer.
- `data_ptrs(layer_indices)` extracts interleaved pointer orders `[K_i, V_i, ...]` required by multi-layer KV transfer kernels.
- `supports_dim0_padding = True` enables pooled or block-stride layouts where dimension 0 serves as the block axis [tests/v1/gpu_connector/test_per_layer_kv_tuple_format.py:122-145]().

Other per-layer and specialized formats include:
- `NL_X_NP_X_NB_BS_ONE_HS_Spec`: Supports MLA/DSA tuple formats with `NP >= 1` planes [csrc/engine_kv_format.h:160-165]().
- `NL_X_NB_BS_HS_Spec`: Handles single-plane per-layer MLA layouts [csrc/engine_kv_format.h:55-61]().
- `NL_X_NB_BSV_BSS_Spec`: Manages DSA indexer k-cache with blocked scales (`requires_blocked_scale_repacking = True`) [csrc/engine_kv_format.h:145-147]().

Sources: [tests/v1/gpu_connector/test_per_layer_kv_tuple_format.py:1-163](), [csrc/engine_kv_format.h:36-183]()

---

# Page: GPU Direct Storage Backends

# GPU Direct Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/distributed/l1_manager/l1-manager-types.md](docs/design/v1/distributed/l1_manager/l1-manager-types.md)
- [docs/design/v1/distributed/memory_tags.md](docs/design/v1/distributed/memory_tags.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [lmcache/v1/distributed/api.py](lmcache/v1/distributed/api.py)
- [lmcache/v1/distributed/l1_manager/shadow.py](lmcache/v1/distributed/l1_manager/shadow.py)
- [lmcache/v1/distributed/memory_manager/__init__.py](lmcache/v1/distributed/memory_manager/__init__.py)
- [lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py](lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py)
- [lmcache/v1/memory_management.py](lmcache/v1/memory_management.py)
- [tests/v1/distributed/borrowing_mock.py](tests/v1/distributed/borrowing_mock.py)
- [tests/v1/distributed/test_shadow_l1_manager.py](tests/v1/distributed/test_shadow_l1_manager.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)

</details>



## Purpose and Scope

The GPU Direct Storage (GDS) subsystem in LMCache enables zero-copy data transfers directly between GPU memory and storage media, bypassing host CPU memory and the kernel page cache. It supports multiple low-level storage drivers and backends—including NVIDIA `cuFile` (`cufile`), AMD `hipFile` (`hipfile`), multi-path implementations (`mufile`), Phoenix (`phx`), and universal GDS (`ugds`) wrappers—along with dynamic driver discovery, execution contexts (`gds_context`), and GDS-backed L1 memory allocation (`GdsL1Manager`).

Sources: `[lmcache/v1/gpu_connector/gds_context.py:1-12]()`, `[lmcache/inprocess/v1/memory_allocators/hip_file_memory_allocator.py:1-34]()`, `[lmcache/v1/storage_backend/gds_backend.py:218-1320]`, `[docs/design/v1/distributed/l1_manager/l1-manager-types.md:57-60]()`

---

## Architecture Overview and Driver Discovery

The `GdsBackend` coordinates direct I/O by interacting with specialized GPU memory allocators and executing asynchronous read/write tasks. It inspects filesystem types and discovers available driver libraries (`cufile`, `hipfile`, `mufile`, `phx`, `ugds`) to determine whether native GDS operations or fallback pathways should be invoked. Additionally, `GdsL1Manager` handles GDS-backed L1 slab initialization and teardown.

### System Architecture and Code Entities

```mermaid
graph TB
    subgraph "CodeEntitySpace_Backend"
        GdsBackend["GdsBackend<br/>[lmcache/v1/storage_backend/gds_backend.py:218-1320]"]
        GetFsType["get_fstype()<br/>[lmcache/v1/storage_backend/gds_backend.py:80-98]"]
        CuFileAlloc["CuFileMemoryAllocator<br/>[lmcache/v1/memory_allocators/cu_file_memory_allocator.py:10]"]
        HipFileAlloc["HipFileMemoryAllocator<br/>[lmcache/inprocess/v1/memory_allocators/hip_file_memory_allocator.py:10]"]
    end

    subgraph "CodeEntitySpace_Utils"
        PackMeta["pack_metadata()<br/>[lmcache/v1/storage_backend/gds_backend.py:101-124]"]
        UnpackMeta["unpack_metadata()<br/>[lmcache/v1/storage_backend/gds_backend.py:126-144]"]
        LoadMemcpy["_load_gpu_memcpy()<br/>[lmcache/v1/storage_backend/gds_backend.py:186-215]"]
    end

    subgraph "CodeEntitySpace_DistributedL1"
        GdsL1Mgr["GdsL1Manager<br/>[docs/design/v1/distributed/l1_manager/l1-manager-types.md:57-60]"]
    end

    GdsBackend --> GetFsType
    GdsBackend --> CuFileAlloc
    GdsBackend --> HipFileAlloc
    GdsBackend --> PackMeta
    GdsBackend --> UnpackMeta
    GetFsType -.->|"determines mode"| GdsBackend
    GdsBackend --> LoadMemcpy
    GdsL1Mgr -.->|"initializes slab"| GdsBackend
```

Sources: `[lmcache/v1/storage_backend/gds_backend.py:80-218]()`, `[lmcache/v1/memory_allocators/hip_file_memory_allocator.py:8-35]()`, `[docs/design/v1/distributed/l1_manager/l1-manager-types.md:57-60]()`

---

## GdsBackend Class and Operational Modes

`GdsBackend` inherits from `AllocatorBackendInterface` `[lmcache/v1/storage_backend/gds_backend.py:218]()`. Upon initialization, it inspects the filesystem type via `get_fstype()` `[lmcache/v1/storage_backend/gds_backend.py:80-98]()` to configure its execution modes:

- **GDS Mode (`cufile`, `hipfile`, `mufile`, `phx`, `ugds`)**: Enabled when corresponding direct-I/O shared libraries or driver hooks are available and the underlying storage filesystem supports block/character direct access. Data transfers bypass host staging buffers via direct GPU-to-storage DMA. This mode is configured by flags such as `use_cufile` `[lmcache/v1/storage_backend/gds_backend.py:245]()` and `use_hipfile` `[lmcache/v1/storage_backend/gds_backend.py:246]()`.
- **GDS_MT Mode**: Activated on distributed high-performance filesystems such as WekaFS (`wekafs`) `[lmcache/v1/storage_backend/gds_backend.py:48]()`. It employs a `ThreadPoolExecutor` `[lmcache/v1/storage_backend/gds_backend.py:4]()` combined with `cuFile` operations and a `.weka1` data file suffix `[lmcache/v1/storage_backend/gds_backend.py:48]()` to achieve high parallelism.
- **POSIX Fallback Mode**: Used when native driver handles (`cufile`/`hipfile`/etc.) cannot be loaded or when operating on filesystems like `tmpfs` or `overlayfs`. It loads the GPU runtime `memcpy` symbol via `_load_gpu_memcpy()` `[lmcache/v1/storage_backend/gds_backend.py:186-215]()` to stage data through host memory. This mode is indicated by `use_posix_fallback` `[lmcache/v1/storage_backend/gds_backend.py:247]()`.

The `GdsBackend` also supports multi-path (multi-device) I/O by sharding paths based on GPU device ID (`gds_path_sharding="by_gpu"`) `[lmcache/v1/storage_backend/gds_backend.py:260-261]()`.

Sources: `[lmcache/v1/gpu_connector/gds_context.py:1-183]()`, `[lmcache/v1/storage_backend/gds_backend.py:218-261]()`

---

## GDS Context and Memory Allocators

`CuFileMemoryAllocator` manages page-aligned GPU memory buffers required by the `cuFile` driver for direct I/O execution. `HipFileMemoryAllocator` (`[lmcache/inprocess/v1/memory_allocators/hip_file_memory_allocator.py:8-35]()`) serves a similar role for AMD ROCm systems, utilizing `hipfile.Buffer` registration. The `gds_context` module initializes driver handles and manages registration contexts for memory regions participating in GDS-backed L1 memory operations.

### Data Flow for Put Operations

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Backend as "GdsBackend<br/>[lmcache/v1/storage_backend/gds_backend.py:218]"
    participant Alloc as "HipFileMemoryAllocator<br/>[lmcache/inprocess/v1/memory_allocators/hip_file_memory_allocator.py:8]"
    participant Storage as "DiskStorage"

    Client->>Backend: "submit_put_task(key, memory_obj)"
    Backend->>Backend: "pack_metadata(tensor, fmt)"
    Backend->>Storage: "Write .metadata header (4KB)"
    alt use_cufile == True or use_hipfile == True
        Backend->>Backend: "Allocate GDS buffer (if needed)"
        Backend->>Storage: "hipFile.write(gpu_ptr, size) or cuFile.write(gpu_ptr, size)"
    else POSIX Fallback
        Backend->>Backend: "Copy GPU to CPU buffer"
        Backend->>Storage: "Write CPU buffer to file"
    end
    Storage-->>Backend: "Transfer complete"
    Backend-->>Client: "Future completed"
```

Sources: `[lmcache/inprocess/v1/memory_allocators/hip_file_memory_allocator.py:8-35]()`, `[tests/v1/gpu_connector/test_gds_context.py:1-83]()`

---

## Metadata Management

KV cache objects stored via `GdsBackend` consist of a metadata sidecar file (`.metadata`) and a primary data file (`.kvcache.safetensors` or `.weka1`):

- `pack_metadata()` serializes tensor shape, dtype, data offsets, and memory format into a fixed-size buffer prefixed with an 8-byte length header `[lmcache/v1/storage_backend/gds_backend.py:101-124]()`.
- `unpack_metadata()` parses the binary buffer back into tensor metadata attributes `[lmcache/v1/storage_backend/gds_backend.py:126-144]()`.

Sources: `[tests/v1/test_gds.py:33-58]()`, `[lmcache/v1/storage_backend/gds_backend.py:101-144]()`

---

# Page: Advanced Cache Features

# Advanced Cache Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/multiprocess/modules/blend.md](docs/design/v1/multiprocess/modules/blend.md)
- [lmcache/integration/vllm/kv_cache_groups.py](lmcache/integration/vllm/kv_cache_groups.py)
- [lmcache/v1/common/transfer_channel/__init__.py](lmcache/v1/common/transfer_channel/__init__.py)
- [lmcache/v1/common/transfer_channel/api.py](lmcache/v1/common/transfer_channel/api.py)
- [lmcache/v1/kv_layer_groups.py](lmcache/v1/kv_layer_groups.py)
- [lmcache/v1/multiprocess/modules/blend/lookup.py](lmcache/v1/multiprocess/modules/blend/lookup.py)
- [lmcache/v1/multiprocess/modules/blend/read_set.py](lmcache/v1/multiprocess/modules/blend/read_set.py)
- [lmcache/v1/multiprocess/modules/p2p_controller.py](lmcache/v1/multiprocess/modules/p2p_controller.py)
- [tests/v1/multiprocess/test_blend_store.py](tests/v1/multiprocess/test_blend_store.py)
- [tests/v1/test_kv_layer_groups_manager.py](tests/v1/test_kv_layer_groups_manager.py)

</details>



This page provides a high-level overview of advanced capabilities in LMCache that extend core KV cache management beyond standard prefix store and retrieve operations. These capabilities include cache blending (`CacheBlend`), peer-to-peer (P2P) cache sharing, disaggregated prefill (PD disaggregation), and hybrid attention model recipes.

For core multiprocess server architecture, see [MP Cache Server Architecture](#2); for transport layers, see [Transport Layer](#4).

---

## 9.1 Cache Blending (CacheBlend)

Cache blending enables KV cache reuse even when prompt tokens are not strict prefixes—such as concatenated or reordered document chunks—by matching chunk fingerprints and blending or recomputing tokens at non-prefix boundaries. This is crucial for Retrieval-Augmented Generation (RAG) and similar workflows.

The system uses blend modules like `BlendModule` [docs/design/v1/multiprocess/modules/blend.md:10-12](), lookup state machines via `LookupMixin` [lmcache/v1/multiprocess/modules/blend/lookup.py:98-100](), and group classification utilities `_classify_cb_read_groups` [lmcache/v1/multiprocess/modules/blend/read_set.py:44-50]() to handle chunk indexing, lookup, and store operations. 

For details, see [Cache Blending (CacheBlend)](#9.1).

### Cache Blending Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CacheBlendingAndLookup"]
        B["ReadSetClassification"]
    end
    subgraph "Code Entity Space"
        A --> C["LookupMixin\n[lmcache/v1/multiprocess/modules/blend/lookup.py:98-100]"]
        A --> D["BlendModule\n[docs/design/v1/multiprocess/modules/blend.md:10-12]"]
        B --> E["_classify_cb_read_groups\n[lmcache/v1/multiprocess/modules/blend/read_set.py:44-50]"]
    end
```
Sources: [docs/design/v1/multiprocess/modules/blend.md:10-12](), [lmcache/v1/multiprocess/modules/blend/lookup.py:98-100](), [lmcache/v1/multiprocess/modules/blend/read_set.py:44-50]()

---

## 9.2 P2P Cache Sharing

Peer-to-peer (P2P) cache sharing allows worker instances across different nodes or processes to exchange KV cache blocks directly without routing everything through centralized storage tiers. This reduces latency and offloads L2 backends during high-concurrency serving.

P2P sharing relies on specialized orchestration managed by `P2PController` [lmcache/v1/multiprocess/modules/p2p_controller.py:161-165](), L2 adapters, multi-channel transfer mechanisms, and transfer address descriptors like `TransferChannelAddress` [lmcache/v1/common/transfer_channel/api.py:10-15]() for low-level offset tracking.

For details, see [P2P Cache Sharing](#9.2).

Sources: [lmcache/v1/multiprocess/modules/p2p_controller.py:161-165](), [lmcache/v1/common/transfer_channel/api.py:10-15]()

---

## 9.3 Disaggregated Prefill

Disaggregated prefill (PD disaggregation) separates the prefill (prompt ingestion) compute phase from the decode (generation) phase across different worker instances or servers. LMCache manages the transfer of generated KV caches from prefill nodes to decode nodes using high-speed interconnects.

The architecture utilizes proxy servers, role configurations, shared storage, and NIXL-based transfer patterns to streamline the handoff of KV states between prefill and decode workers.

For details, see [Disaggregated Prefill](#9.3).

Sources: [docs/design/v1/multiprocess/modules/blend.md:1-5]()

---

## 9.4 Hybrid Models and Recipes

Hybrid models combine different attention mechanisms or state-space models—such as Mamba, KDA, and MLA (Multi-Level Attention)—within a single serving architecture. LMCache provides specialized support for handling varying KV layouts and layer structures.

The framework utilizes `KVLayerGroupsManager` [lmcache/v1/kv_layer_groups.py:44-50]() and `KernelGroupIdentity` [lmcache/v1/kv_layer_groups.py:61-70]() to organize layer formats, alongside integration checks such as `is_scratch_spec` [lmcache/integration/vllm/kv_cache_groups.py:46-55]() and `is_align_mode_mamba_spec` [lmcache/integration/vllm/kv_cache_groups.py:110-128]().

For details, see [Hybrid Models and Recipes](#9.4).

### Hybrid Models and Grouping Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HybridModelKVGrouping"]
        B["ScratchAndStateInspection"]
    end
    subgraph "Code Entity Space"
        A --> C["KVLayerGroupsManager\n[lmcache/v1/kv_layer_groups.py:44-50]"]
        A --> D["KernelGroupIdentity\n[lmcache/v1/kv_layer_groups.py:61-70]"]
        B --> E["is_scratch_spec\n[lmcache/integration/vllm/kv_cache_groups.py:46-55]"]
        B --> F["is_align_mode_mamba_spec\n[lmcache/integration/vllm/kv_cache_groups.py:110-128]"]
    end
```
Sources: [lmcache/v1/kv_layer_groups.py:44-70](), [lmcache/integration/vllm/kv_cache_groups.py:46-128]()

---

This page summarizes advanced features that build upon core LMCache capabilities. Each section corresponds to a dedicated child page with in-depth technical detail, usage guidelines, and code examples.

# References

- Cache Blending: See [Cache Blending (CacheBlend)](#9.1)
- P2P Cache Sharing: See [P2P Cache Sharing](#9.2)
- Disaggregated Prefill: See [Disaggregated Prefill](#9.3)
- Hybrid Models and Recipes: See [Hybrid Models and Recipes](#9.4)

---

# Page: Cache Blending (CacheBlend)

# Cache Blending (CacheBlend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/mp_coordinator/blend_index.md](docs/design/v1/mp_coordinator/blend_index.md)
- [docs/design/v1/mp_coordinator/blend_lookup.md](docs/design/v1/mp_coordinator/blend_lookup.md)
- [docs/design/v1/mp_coordinator/views/key_directory.md](docs/design/v1/mp_coordinator/views/key_directory.md)
- [docs/design/v1/multiprocess/modules/blend.md](docs/design/v1/multiprocess/modules/blend.md)
- [lmcache/integration/vllm/kv_cache_groups.py](lmcache/integration/vllm/kv_cache_groups.py)
- [lmcache/v1/kv_layer_groups.py](lmcache/v1/kv_layer_groups.py)
- [lmcache/v1/mp_coordinator/api.py](lmcache/v1/mp_coordinator/api.py)
- [lmcache/v1/mp_coordinator/blend_client.py](lmcache/v1/mp_coordinator/blend_client.py)
- [lmcache/v1/mp_coordinator/http_apis/directory_api.py](lmcache/v1/mp_coordinator/http_apis/directory_api.py)
- [lmcache/v1/multiprocess/modules/blend/lookup.py](lmcache/v1/multiprocess/modules/blend/lookup.py)
- [lmcache/v1/multiprocess/modules/blend/read_set.py](lmcache/v1/multiprocess/modules/blend/read_set.py)
- [tests/v1/mp_coordinator/test_blend_client.py](tests/v1/mp_coordinator/test_blend_client.py)
- [tests/v1/mp_coordinator/test_blend_index.py](tests/v1/mp_coordinator/test_blend_index.py)
- [tests/v1/multiprocess/test_blend_observability.py](tests/v1/multiprocess/test_blend_observability.py)
- [tests/v1/multiprocess/test_blend_retrieve.py](tests/v1/multiprocess/test_blend_retrieve.py)
- [tests/v1/multiprocess/test_blend_store.py](tests/v1/multiprocess/test_blend_store.py)
- [tests/v1/test_kv_layer_groups_manager.py](tests/v1/test_kv_layer_groups_manager.py)

</details>



## Purpose and Scope

This page details the architecture and implementation of the `BlendEngine`, focusing on content-based caching (CBC) within LMCache's multiprocess cache server environment. It covers critical blend modules (`BlendModule`, mixins for lookup, store, retrieve, rope, and reorder), asynchronous fingerprint registration, blend CUDA kernels, the blend lookup client, non-prefix sub-sequence reuse, and observability emission contracts.

Sources: `lmcache/v1/multiprocess/modules/blend/module.py:59-66](), `lmcache/v1/multiprocess/modules/blend/store.py:42-164](), `lmcache/v1/multiprocess/modules/blend/matcher.py:22-128](), `lmcache/v1/multiprocess/modules/blend/retrieve.py:99-142](), `lmcache/v1/mp_coordinator/blend_client.py:24-116]()

---

## Content-Based Caching Overview

Content-Based Caching (CBC) departs from traditional prefix caching by enabling KV cache reuse anywhere within a request, based on matching token sub-sequences rather than fixed prefix positions.

Key innovations include:

1. **Rolling Fingerprint Hashes:** Tokens are fingerprinted via rolling hash algorithms that slide over token sequences, capturing content signatures at arbitrary alignments (`[lmcache/v1/multiprocess/modules/blend/matcher.py:22-29]()`).
2. **Asynchronous Fingerprint Registration:** The `StoreMixin` enqueues chunk fingerprints via worker queues or device streams, ordering registrations after L1 commits without blocking driver threads (`[lmcache/v1/multiprocess/modules/blend/store.py:58-164]()`).
3. **Local Fingerprint Matcher:** The `BlendTokenRangeMatcher` indexes these fingerprints in a direct-address table (`_TABLE_SIZE = 1 << 20`) for efficient lookup within a single multiprocess cache server (`[lmcache/v1/multiprocess/modules/blend/matcher.py:22-49]()`).
4. **Sparse Prefetch and Re-RoPE:** Once matches are found, sparse prefetch combines block-wise memory fetches, followed by re-RoPE transformations handled during retrieval (`_CBRopeState` encapsulates parameters) (`[tests/v1/multiprocess/test_blend_retrieve.py:116-121]()`).
5. **Fleet-Wide Lookup Support:** The `BlendCoordinatorClient` queries a coordinator service (`KeyDirectory`) to discover chunks cached anywhere in a fleet (`[lmcache/v1/mp_coordinator/blend_client.py:24-50]()`).

Sources: `lmcache/v1/multiprocess/modules/blend/store.py:58-164](), `lmcache/v1/multiprocess/modules/blend/matcher.py:22-49](), `tests/v1/multiprocess/test_blend_retrieve.py:116-121](), `lmcache/v1/mp_coordinator/blend_client.py:24-50]()

---

## BlendEngine Architecture and Code Entity Mapping

The diagram below bridges natural language concepts of the BlendEngine and content-based caching system to concrete code entities across LMCache components.

```mermaid
graph TD
    subgraph ClientSide["Client Side"]
        WorkerAdapter["LMCacheMPWorkerAdapter"]
        MsgQueueClient["MessageQueueClient"]
    end

    subgraph MPServer["Multiprocess Cache Server"]
        MsgQueueServer["MessageQueueServer"]
        BlendModule["BlendModule"]
        StoreMixin["StoreMixin"]
        LookupMixin["LookupMixin"]
        RetrieveMixin["RetrieveMixin"]
        TokenMatcher["BlendTokenRangeMatcher"]
    end

    subgraph CoordinatorFleet["Coordinator Fleet"]
        BlendCoordClient["BlendCoordinatorClient"]
        KeyDir["KeyDirectory"]
    end

    WorkerAdapter --> MsgQueueClient
    MsgQueueClient -->|"ZMQ Request"| MsgQueueServer
    MsgQueueServer -->|"Dispatches Requests"| BlendModule

    BlendModule --> StoreMixin
    BlendModule --> LookupMixin
    BlendModule --> RetrieveMixin
    BlendModule --> TokenMatcher

    BlendModule --> BlendCoordClient
    BlendCoordClient -->|"POST /directory/blend-lookup"| KeyDir
```
*Title*: **BlendEngine System to Code Entity Mapping**

Sources: `lmcache/v1/multiprocess/modules/blend/module.py:59-66](), `lmcache/v1/multiprocess/modules/blend/store.py:42-84](), `lmcache/v1/multiprocess/modules/blend/matcher.py:22-49](), `lmcache/v1/multiprocess/modules/blend/retrieve.py:99-142](), `lmcache/v1/mp_coordinator/blend_client.py:24-50]()

---

## Blend Modules and Mixin Architecture

The server-side `BlendModule` (`[lmcache/v1/multiprocess/modules/blend/module.py:59-66]`) composes multiple mixins driving the CBC lifecycle:

- **`StoreMixin` (`[lmcache/v1/multiprocess/modules/blend/store.py:42-164]`)**: Shadows `STORE` operations. Delegates KV writes to `LMCacheDrivenTransferModule`, then enqueues chunk hashes for asynchronous fingerprint registration ordered after the L1 commit.
- **`LookupMixin` (`[lmcache/v1/multiprocess/modules/blend/lookup.py:92-165]()`)**: Implements `CB_UNIFIED_LOOKUP` FSM handling prefix legs, local fingerprint matching, coordinator queries via `BlendCoordinatorClient`, and sparse leg aggregation.
- **`RegistrationMixin` (`[lmcache/v1/multiprocess/modules/blend/registration.py:1-50]()`)**: Manages rotary position embedding (`_CBRopeState`) registration (`cb_register_rope`) and unregistration.
- **`RetrieveMixin` (`[lmcache/v1/multiprocess/modules/blend/retrieve.py:99-142]`)**: Implements `CB_RETRIEVE_PRE_COMPUTED` for plan-then-execute KV retrieval, staging slot buffers, and calling native CUDA scatter/re-RoPE routines (`_build_cb_retrieve_plan_flat`) (`[tests/v1/multiprocess/test_blend_retrieve.py:61-122]()`).

Sources: `lmcache/v1/multiprocess/modules/blend/module.py:59-66](), `lmcache/v1/multiprocess/modules/blend/store.py:42-164](), `lmcache/v1/multiprocess/modules/blend/registration.py:1-50](), `lmcache/v1/multiprocess/modules/blend/retrieve.py:99-142](), `tests/v1/multiprocess/test_blend_retrieve.py:61-122]()

---

## Blend Kernels, Matcher, and Native Execution

Native CUDA kernels underpin blend operations for GPU efficiency, supported by the `BlendTokenRangeMatcher` class in Python (`[lmcache/v1/multiprocess/modules/blend/matcher.py:22-128]()`).

Key matcher and kernel mechanisms include:
- **Direct-Address Table (`[lmcache/v1/multiprocess/modules/blend/matcher.py:26-37]`)**: Uses a 1-million-entry table (`_TABLE_SIZE = 1 << 20`) mapping polynomial hashes to compact chunk IDs, with Fibonacci-hashing constants (`_BASE = 0x9E3779B97F4A7C15`).
- **Match Sub-Sequence (`[lmcache/v1/multiprocess/modules/blend/matcher.py:141-168]`)**: Employs vectorized rolling hash windows over query tokens, probing `_TABLE_ID` and verifying full poly hashes to reject bucket collisions.
- **Native Retrieve Plans (`[tests/v1/multiprocess/test_blend_retrieve.py:61-115]()`)**: Builds slot-mapping device buffers and invariant specs for optimized flattened retrieve execution (`_build_cb_retrieve_plan_flat`).

Sources: `lmcache/v1/multiprocess/modules/blend/matcher.py:22-168](), `tests/v1/multiprocess/test_blend_retrieve.py:61-115]()

---

## Blend Lookup Client and Unified Lookup FSM

The `BlendCoordinatorClient` (`[lmcache/v1/mp_coordinator/blend_client.py:24-50]()`) manages asynchronous communication with the fleet-wide coordinator. Concurrently, `LookupMixin` coordinates unified lookups using `_CBUnifiedJob` states (`[lmcache/v1/multiprocess/modules/blend/lookup.py:58-90]()`).

```mermaid
stateDiagram-v2
  [*] --> PrefixPending: "1st call - submit prefix prefetch + local match"
  PrefixPending --> PrefixPending: "not resident - None"
  PrefixPending --> Reconcile: "prefix_chunks"
  Reconcile --> CoordPending: "coordinator PENDING, before deadline - None"
  CoordPending --> Reconcile: "resolved or deadline"
  Reconcile --> SparsePending: "candidates cur_st >= prefix - submit sparse prefetch"
  SparsePending --> SparsePending: "not resident - None"
  SparsePending --> Done: "classify and overlap dedup"
  Done --> [*]: "CBUnifiedLookupResult"
```
*Title*: **Unified Lookup Execution FSM**

Sources: `lmcache/v1/multiprocess/modules/blend/lookup.py:58-117](), `lmcache/v1/mp_coordinator/blend_client.py:24-50]()

---

## Sub-Sequence Matching and Asynchronous Fingerprint Registration

Sub-sequence matching enables non-prefix KV cache reuse. `StoreMixin` enqueues fingerprint jobs (`FpJob = tuple[list[int], list[bytes], int, str]`) via `_fingerprint_queue` (`[lmcache/v1/multiprocess/modules/blend/store.py:36-151]()`), which are drained by a background worker (`_drain_fingerprint_queue`) calling `BlendTokenRangeMatcher.on_new_token_hashes` (`[tests/v1/multiprocess/test_blend_store.py:81-110]()`). Fingerprint registration emits telemetry events (`EventType.CB_FINGERPRINTS_REGISTERED`) tracking indexed chunks and tokens (`[tests/v1/multiprocess/test_blend_observability.py:64-80]()`).

Sources: `lmcache/v1/multiprocess/modules/blend/store.py:36-151](), `tests/v1/multiprocess/test_blend_store.py:81-110](), `tests/v1/multiprocess/test_blend_observability.py:64-80]()

---

## Fleet-Wide CacheBlend Lookup Flow

The following sequence diagram bridges system architecture to code entities for local fingerprint matching, coordinator lookups, and sparse prefetch operations:

```mermaid
sequenceDiagram
    participant WorkerAdapter as "LMCacheMPWorkerAdapter"
    participant BlendModule as "BlendModule"
    participant CoordClient as "BlendCoordinatorClient"
    participant KeyDir as "KeyDirectory"
    participant StorageManager as "StorageManager"

    WorkerAdapter->>BlendModule: cb_unified_lookup(key)
    BlendModule->>BlendModule: Run local BlendTokenRangeMatcher match_sub_sequence
    BlendModule->>CoordClient: submit_match(rid, tokens, namespace)
    CoordClient->>KeyDir: POST /directory/blend-lookup
    KeyDir-->>CoordClient: Matched chunk list
    CoordClient-->>BlendModule: Return matched chunks
    BlendModule->>BlendModule: Merge local & fleet matches, overlap dedup
    BlendModule->>StorageManager: Resolve ObjectKeys and prefetch chunks
    StorageManager-->>BlendModule: Provide chunk locked memory
    BlendModule-->>WorkerAdapter: Return CBUnifiedLookupResult
```
*Title*: **Fleet-Wide CacheBlend Lookup Execution Flow**

Sources: `lmcache/v1/multiprocess/modules/blend/lookup.py:92-165](), `lmcache/v1/mp_coordinator/blend_client.py:24-50](), `tests/v1/multiprocess/test_blend_matcher.py:63-70]()

---

## Data Structures and Configuration Reference

| Type | Description | File Reference |
|---|---|---|
| `CBMatchResult` | Matched token sub-sequence segments with query/stored offsets and chunk hash | `[lmcache/v1/multiprocess/custom_types.py:35-38]()` |
| `CBUnifiedLookupResult` | Combined results from prefix and non-prefix matching legs | `[lmcache/v1/multiprocess/custom_types.py:35-38]()` |
| `_CBRopeState` | Per-instance re-RoPE rotary embedding state and rotation windows | `[tests/v1/multiprocess/test_blend_retrieve.py:116-121]()` |
| `_CBUnifiedJob` | Per-request poll state for non-blocking `cb_unified_lookup` | `[lmcache/v1/multiprocess/modules/blend/lookup.py:58-90]()` |
| `FpJob` | Fingerprint job tuple `(tokens_in_range, chunk_hashes, position_offset, request_id)` | `[lmcache/v1/multiprocess/modules/blend/store.py:36-39]()` |

Sources: `lmcache/v1/multiprocess/custom_types.py:35-38](), `tests/v1/multiprocess/test_blend_retrieve.py:116-121](), `lmcache/v1/multiprocess/modules/blend/lookup.py:58-90](), `lmcache/v1/multiprocess/modules/blend/store.py:36-39]()

---

# Page: P2P Cache Sharing

# P2P Cache Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/v1/common/transfer_channel/__init__.py](lmcache/v1/common/transfer_channel/__init__.py)
- [lmcache/v1/common/transfer_channel/api.py](lmcache/v1/common/transfer_channel/api.py)
- [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py](lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py)
- [lmcache/v1/distributed/transfer_channel/__init__.py](lmcache/v1/distributed/transfer_channel/__init__.py)
- [lmcache/v1/distributed/transfer_channel/abstract.py](lmcache/v1/distributed/transfer_channel/abstract.py)
- [lmcache/v1/distributed/transfer_channel/impl/mooncake_te_impl.py](lmcache/v1/distributed/transfer_channel/impl/mooncake_te_impl.py)
- [lmcache/v1/distributed/transfer_channel/impl/nixl_impl.py](lmcache/v1/distributed/transfer_channel/impl/nixl_impl.py)
- [lmcache/v1/multiprocess/modules/p2p_controller.py](lmcache/v1/multiprocess/modules/p2p_controller.py)
- [lmcache/v1/transport/grpc/codecs/p2p.py](lmcache/v1/transport/grpc/codecs/p2p.py)
- [tests/v1/distributed/l2_adapters/test_p2p_l2_adapter.py](tests/v1/distributed/l2_adapters/test_p2p_l2_adapter.py)
- [tests/v1/distributed/transfer_channel/test_api.py](tests/v1/distributed/transfer_channel/test_api.py)
- [tests/v1/distributed/transfer_channel/test_nixl_impl.py](tests/v1/distributed/transfer_channel/test_nixl_impl.py)
- [tests/v1/multiprocess/test_p2p_controller.py](tests/v1/multiprocess/test_p2p_controller.py)

</details>



## Purpose and Scope
Peer-to-peer (P2P) cache sharing in LMCache enables direct KV cache chunk retrieval across multiple worker instances or multiprocess server nodes over high-speed networks (such as InfiniBand or RoCE using RDMA) [docs/source/mp/p2p.rst:9-25](), [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:2-8](). This architecture bypasses remote storage tiers or expensive recomputations by pulling cached chunks directly from peer L1 memory pools [docs/source/mp/p2p.rst:14-25](), [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:5-13](). 

This section covers the P2P controller module (`lmcache/v1/multiprocess/modules/p2p_controller.py`), the `P2PL2Adapter` and `PeerL2AdapterBase` implementation (`lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py`), multi-backend transfer channels (NIXL, UCX, Mooncake), gRPC/MQ request transports, and the P2P launch and diagnostic agent skills.

Sources: [docs/source/mp/p2p.rst:9-25](), [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:2-8](), [lmcache/v1/multiprocess/modules/p2p_controller.py:161-176]()

---

## P2P Architecture and Code Entity Mapping

Peer-to-peer discovery and retrieval orchestrates disparate node instances into a unified logical cache using coordinator registration and low-latency one-sided memory read operations [docs/source/mp/p2p.rst:14-41](), [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:5-13]().

Title: P2P System Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        CoordinatorService["Coordinator Service Fleet"]
        PeerNode["Remote Peer Worker Node"]
    end

    subgraph "Code_Entity_Space"
        P2PCtrl["P2PController"]
        Adapter["P2PL2Adapter"]
        BaseAdapter["PeerL2AdapterBase"]
        StorageMgr["StorageManager"]
        TransferCtx["initialize_transfer_channel_context"]
    end

    CoordinatorService -->|Polls GET /instances| P2PCtrl
    P2PCtrl -->|Services lookup-and-lock RPC| StorageMgr
    StorageMgr -->|Coordinates prefetch tasks| Adapter
    Adapter -->|Inherits RPC control plane| BaseAdapter
    BaseAdapter -->|RDMA read via transfer channel| TransferCtx
    TransferCtx -->|Direct L1 memory pull| PeerNode
```

Sources: [docs/source/mp/p2p.rst:29-45](), [lmcache/v1/multiprocess/modules/p2p_controller.py:59-143](), [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:149-174]()

---

## P2P Controller Module and RPC Handlers

The multiprocess P2P controller (`lmcache/v1/multiprocess/modules/p2p_controller.py`) runs within the LMCache server to process peer-initiated lookup, locking, and unlocking requests [lmcache/v1/multiprocess/modules/p2p_controller.py:161-191]().

- **`p2p_lookup_and_lock`**: Receives prefetch task requests from peer adapters, delegates execution to local storage controllers restricted to DRAM tags (`allowed_l1_memory_tags={(DRAM, LOCAL)}`), and returns an asynchronous task handle ID [lmcache/v1/multiprocess/modules/p2p_controller.py:173-191]().
- **`p2p_query_lookup_results`**: Polls active prefetch tasks and returns resolved `TransferChannelAddress` metadata blocks [tests/v1/multiprocess/test_p2p_controller.py:83-88]().
- **`p2p_unlock_objects`**: Releases read locks acquired on local cache objects once the peer completes its memory transfer [tests/v1/multiprocess/test_p2p_controller.py:91-95]().

Sources: [lmcache/v1/multiprocess/modules/p2p_controller.py:161-191](), [tests/v1/multiprocess/test_p2p_controller.py:75-96]()

---

## `p2p_l2_adapter` Implementation and Task Lifecycle

The `P2PL2Adapter` (`lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py`) implements `L2AdapterInterface` to treat a single peer cache server as a read-only L2 storage tier [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:2-17](), [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:5-13](). 

Title: P2PL2Adapter Task Execution Lifecycle
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        LookupAndLock["submit_lookup_and_lock_task"]
        QueryResults["query_lookup_and_lock_result"]
        LoadTask["submit_load_task"]
        UnlockObjects["P2P_UNLOCK_OBJECTS"]
    end

    LookupAndLock -->|Sends RPC over MQ| QueryResults
    QueryResults -->|Stashes TransferChannelAddress| LoadTask
    LoadTask -->|Issues RDMA read via transfer channel| UnlockObjects
```

### Key Classes and Methods
- **`PeerL2AdapterBase`**: Manages the RPC control plane, event file descriptors, and no-op store paths [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:149-174](), [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:34-39]().
- **`P2PL2Adapter`**: Subclasses the base adapter to execute RDMA reads over the transfer channel context [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:88-108](), [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:35-37]().
- **`PeriodicEventNotifier`**: Because lookup RPCs and transfer-channel reads do not natively expose completion file descriptors, `PeriodicEventNotifier` regularly pulses lookup and load event fds to drive prefetch controller re-polling [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:83-93]().

Sources: [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:2-17](), [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:88-174](), [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:5-93]()

---

## Transfer Channels and Optional Backends

Physical KV movement across nodes relies on transfer channel abstractions supporting engines such as NIXL (using UCX/InfiniBand/RoCE) and Mooncake (`mooncake_te`) [docs/source/mp/p2p.rst:39-41](), [docs/source/mp/p2p.rst:114-142](), [tests/v1/distributed/transfer_channel/test_mooncake_optional_import.py:44-60]().

- **Abstract Base Classes (`lmcache/v1/distributed/transfer_channel/abstract.py`)**: Defines `TransferChannelServer`, `TransferChannelClient`, and `TransferChannelContext` managing L1 memory descriptors and asynchronous read/write task submissions [lmcache/v1/distributed/transfer_channel/abstract.py:25-130]().
- **Nixl Implementation (`lmcache/v1/distributed/transfer_channel/impl/nixl_impl.py`)**: Implements `NixlTransferChannelContext` and `NixlTransferChannelClient` utilizing the underlying `nixl_agent` for zero-copy one-sided transfers [tests/v1/distributed/transfer_channel/test_nixl_impl.py:35-66](), [lmcache/v1/distributed/transfer_channel/impl/nixl_impl.py:105-195]().
- **Mooncake Implementation (`lmcache/v1/distributed/transfer_channel/impl/mooncake_te_impl.py`)**: Implements `MooncakeTeTransferChannelClient` interacting with the Mooncake Transfer Engine (`TransferEngine`) [lmcache/v1/distributed/transfer_channel/impl/mooncake_te_impl.py:30-105]().

Sources: [lmcache/v1/distributed/transfer_channel/abstract.py:25-130](), [lmcache/v1/distributed/transfer_channel/impl/nixl_impl.py:49-195](), [lmcache/v1/distributed/transfer_channel/impl/mooncake_te_impl.py:30-192]()

---

## gRPC P2P Codecs and Services

The P2P gRPC transport layer uses custom protocol buffer codecs and message definitions located under `lmcache/v1/transport/grpc/codecs/p2p.py` to serialize non-structural message types such as `TensorShape` objects into `torch.Size` parameters [lmcache/v1/transport/grpc/codecs/p2p.py:14-39]().

Sources: [lmcache/v1/transport/grpc/codecs/p2p.py:1-39]()

---

## Launch and Diagnose Agent Skills

Deploying and debugging P2P environments involves specialized orchestrations and automated agent skills located under `.claude/skills/` [ .claude/skills/lmcache-p2p-launch/references/flags-and-ports.md:1-22](), [ .claude/skills/lmcache-p2p-diagnose/references/decision-tree.md:1-58]().

- **Flags and Ports (`lmcache-p2p-launch`)**: Configures environment variables (`COORD_IP`, `MP_PORT`, `HTTP_PORT`, `P2P_PORT`) and startup arguments for multi-node clusters or single-node testing [ .claude/skills/lmcache-p2p-launch/references/flags-and-ports.md:1-22](), [ .claude/skills/lmcache-p2p-launch/references/single-node.md:1-20]().
- **Diagnostic Decision Trees (`lmcache-p2p-diagnose`)**: Provides step-by-step remediation procedures for transport initialization failures, UCX/RDMA misconfigurations, low hit ratios, and OOM conditions [ .claude/skills/lmcache-p2p-diagnose/references/decision-tree.md:1-58]().

Sources: [ .claude/skills/lmcache-p2p-launch/references/flags-and-ports.md:1-22](), [ .claude/skills/lmcache-p2p-launch/references/single-node.md:1-20](), [ .claude/skills/lmcache-p2p-diagnose/references/decision-tree.md:1-58]()

---

# References

- P2P controller module: [lmcache/v1/multiprocess/modules/p2p_controller.py:161-191]()
- P2P L2 adapter implementation: [lmcache/v1/distributed/l2_adapters/p2p_l2_adapter.py:1-174]()
- P2P L2 adapter design doc: [docs/design/v1/distributed/l2_adapters/p2p_l2_adapter.md:1-150]()
- Transfer channel abstractions: [lmcache/v1/distributed/transfer_channel/abstract.py:25-130]()
- Nixl transfer channel implementation: [lmcache/v1/distributed/transfer_channel/impl/nixl_impl.py:49-195]()
- Mooncake transfer channel implementation: [lmcache/v1/distributed/transfer_channel/impl/mooncake_te_impl.py:30-192]()
- P2P gRPC codecs: [lmcache/v1/transport/grpc/codecs/p2p.py:14-39]()
- P2P user guide: [docs/source/mp/p2p.rst:1-142]()
- Launch flags reference: [ .claude/skills/lmcache-p2p-launch/references/flags-and-ports.md:1-22]()
- Diagnostic decision tree: [ .claude/skills/lmcache-p2p-diagnose/references/decision-tree.md:1-58]()

---

# Page: Disaggregated Prefill

# Disaggregated Prefill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/transfer_channel/overall.md](docs/design/v1/distributed/transfer_channel/overall.md)
- [docs/source/production/index.rst](docs/source/production/index.rst)
- [docs/source/production/llm_d.rst](docs/source/production/llm_d.rst)
- [examples/README.md](examples/README.md)
- [examples/llm_d_integration/README.md](examples/llm_d_integration/README.md)
- [examples/llm_d_integration/kubernetes/decode.yaml](examples/llm_d_integration/kubernetes/decode.yaml)
- [examples/llm_d_integration/kubernetes/lmcache_engine.yaml](examples/llm_d_integration/kubernetes/lmcache_engine.yaml)
- [examples/llm_d_integration/kubernetes/pd_pods.yaml](examples/llm_d_integration/kubernetes/pd_pods.yaml)
- [examples/llm_d_integration/kubernetes/pd_router_values.yaml](examples/llm_d_integration/kubernetes/pd_router_values.yaml)
- [examples/llm_d_integration/kubernetes/router_values.yaml](examples/llm_d_integration/kubernetes/router_values.yaml)
- [lmcache/tools/transfer_channel_benchmark/README.md](lmcache/tools/transfer_channel_benchmark/README.md)
- [lmcache/tools/transfer_channel_benchmark/benchmark.py](lmcache/tools/transfer_channel_benchmark/benchmark.py)
- [lmcache/tools/transfer_channel_benchmark/config.py](lmcache/tools/transfer_channel_benchmark/config.py)
- [tests/tools/test_transfer_channel_benchmark.py](tests/tools/test_transfer_channel_benchmark.py)

</details>



## Purpose and Scope

The Disaggregated Prefill (P/D) backend decouples the compute-intensive **prefill** phase (computing the initial KV cache from text prompts) from the **decode** phase (autoregressive token generation). By running these phases on independent vLLM instances or GPU pools, the architecture resolves severe latency imbalances where long input contexts block ongoing token generation steps.

Key performance and operational objectives include:
- **Predictable TTFT:** Eliminating prefill latency variance on decoder instances.
- **Stable Inter-Token Latency:** Isolating memory-bound decode workers from compute-bound prefill workloads.
- **Direct KV Transfer:** Streaming prompt KV cache entries from prefill producers to decode consumers via high-performance network transports like NIXL over NVLink, RDMA, or TCP while utilizing LMCache for cross-request caching.

Sources:
[docs/source/mp/disaggregated_prefill.rst:1-30](),
[examples/README.md:27-31]()

---

## Deployment Architecture and Code Mapping

Disaggregated deployments are structured around three primary roles coordinated via ZeroMQ notification streams, HTTP endpoints, and side-channel handshakes:
- **Prefiller vLLM (`kv_producer`):** Computes prompt KV states, writes them to its local LMCache server, and exposes a NIXL side-channel endpoint.
- **Decode vLLM (`kv_consumer`):** Pulls prompt KV data directly from the producer over the NIXL channel and executes token generation.
- **Proxy Server (`examples/disagg_proxy_server.py`):** Acts as the entrypoint for client traffic, load-balancing requests across prefillers and decoders while managing buffer capacity.

```mermaid
flowchart TD
    Client["Client"] -->|"HTTP POST /v1/completions"| Proxy["FastAPIApp\n(examples/disagg_proxy_server.py)"]
    
    Proxy -->|"httpx.AsyncClient\n(Prefiller URL)"| Prefiller["vllm serve\n(disagg_vllm_launcher.sh)"]
    Proxy -->|"zmq.asyncio\n(ProxyNotif)"| Proxy
    
    Prefiller -->|"NixlConnector\n(Side-channel handshake)"| Decoder["vllm serve\n(disagg_vllm_launcher.sh)"]
    Prefiller -->|"ProxyNotif\n(ZMQ pull)"| Proxy
    
    Proxy -->|"httpx.AsyncClient\n(Decoder URL)"| Decoder
    Decoder -->|"StreamingResponse"| Proxy
    Proxy -->|"Streamed tokens"| Client
```
*Figure 1: System-to-code-entity mapping of the 1P1D disaggregated prefill workflow, showing interaction between FastAPI proxy, `examples/disagg_proxy_server.py`, `disagg_vllm_launcher.sh`, and `NixlConnector` components.*

Sources:
[docs/source/mp/disaggregated_prefill.rst:34-45](),
[examples/disagg_proxy_server.py:81-190](),
[examples/disagg_prefill/1p1d/disagg_vllm_launcher.sh:22-56]()

---

## Configuration and Role Assignment

LMCache integrates with vLLM's `MultiConnector` framework, simultaneously loading `NixlConnector` (for cross-instance point-to-point handoffs) and `LMCacheMPConnector` (for offloading and local caching).

In Kubernetes environments, these configurations are managed using custom connection ConfigMaps or the LMCache Operator using `LMCacheEngine` custom resources, which apply annotations such as `lmcache.ai/pd-role` (`prefiller` or `decoder`).

```json
{
  "kv_connector": "MultiConnector",
  "kv_role": "kv_producer",
  "kv_connector_extra_config": {
    "connectors": [
      {
        "kv_connector": "NixlConnector",
        "kv_role": "kv_producer",
        "kv_load_failure_policy": "fail"
      },
      {
        "kv_connector": "LMCacheMPConnector",
        "kv_connector_module_path": "lmcache.integration.vllm.lmcache_mp_connector",
        "kv_role": "kv_both",
        "kv_connector_extra_config": {
          "lmcache.mp.host": "tcp://lmcache-engine.llm-d.svc.cluster.local",
          "lmcache.mp.port": "5555",
          "lmcache.mp.isolated_ipc": true
        }
      }
    ]
  }
}
```

- `kv_role`: Designates the instance type (`kv_producer` vs `kv_consumer`).
- `kv_load_failure_policy`: Configured to `fail` to prevent silent fallbacks to recomputation when cross-node transfers encounter errors.

Sources:
[docs/source/mp/disaggregated_prefill.rst:66-92](),
[examples/llm_d_integration/kubernetes/lmcache_engine.yaml:85-97](),
[operator/config/samples/vllm_pd_disaggregation.yaml:1-16]()

---

## Proxy Server and Weighted Semaphore Concurrency Control

The FastAPI proxy server (`examples/disagg_proxy_server.py`) handles cluster connection routing, load balancing, and buffer management.

```mermaid
classDiagram
    class FastAPIApp {
        +list prefill_clients
        +list decode_clients
        +Task zmq_task
        +lifespan(app)
    }

    class WeightedSemaphore {
        -_capacity int
        -_available int
        -_lock asyncio.Condition
        +acquire(slots int)
        +release(slots int)
        +available int
    }

    class ClientInfo {
        +httpx.AsyncClient client
        +str host
        +list init_ports
        +list alloc_ports
    }

    class PDMsg {
        +str req_id
    }

    class ProxyNotif {
        +str req_id
    }

    FastAPIApp --> ClientInfo : manages
    FastAPIApp --> WeightedSemaphore : enforces buffer limits
    ProxyNotif --> PDMsg : extends message protocol
```
*Figure 2: Class structure of the disaggregated proxy server, highlighting `WeightedSemaphore` concurrency management and `ClientInfo` transport tracking.*

### `WeightedSemaphore` Implementation
To prevent downstream decoder memory exhaustion and deadlocks under heavy parallel request pressure, the proxy employs a `WeightedSemaphore` (`examples/disagg_proxy_server.py`). Each incoming generation request reserves $\lceil L / \text{chunk\_size} \rceil$ slots until decoding is initiated, blocking request dispatch when capacity limits are met.

Sources:
[examples/disagg_proxy_server.py:34-190]()

---

## NIXL-Based and Shared-Storage Transfer Patterns

LMCache includes reference automation scripts covering single-node (1P1D) and multi-instance scaled (xPyD) topologies alongside distributed L1/L2 transfer channels (`lmcache/v1/distributed/transfer_channel/`).

### 1P1D Setup
The single prefill / single decode configuration instantiates a prefiller service, a decoder service, and a proxy server.
- **Prefiller Launcher:** Sets `PYTHONHASHSEED=0`, establishes `UCX_TLS=cuda_ipc,cuda_copy,tcp`, and runs `vllm serve` with `kv_role: "kv_producer"`.
- **Decoder Launcher:** Configures `kv_role: "kv_consumer"` paired with `skip_last_n_tokens: 1`.

### xPyD Scaling & Transfer Channels
For multi-instance deployments, the proxy server parses CSV-formatted arguments (`--prefiller-host`, `--prefiller-port`, `--decoder-host`, `--decoder-port`) and coordinates session-aware routing via `session-id` headers. The underlying `TransferChannelContext` manages L1 memory registration and zero-copy data exchanges across peers using NIXL bindings or UCX.

Sources:
[docs/source/production/llm_d.rst:1-115](),
[docs/design/v1/distributed/transfer_channel/overall.md:1-51](),
[examples/llm_d_integration/kubernetes/pd_pods.yaml:1-164]()

---

# Page: Hybrid Models and Recipes

# Hybrid Models and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma-kimi-k31-correctness.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma-kimi-k31-correctness.sh)
- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma_bit_correctness.py](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/hma_bit_correctness.py)
- [docs/source/mp/hybrid_models.rst](docs/source/mp/hybrid_models.rst)
- [docs/source/recipes/glm5_3.rst](docs/source/recipes/glm5_3.rst)
- [docs/source/recipes/glm5_3_flash.rst](docs/source/recipes/glm5_3_flash.rst)
- [lmcache/integration/tensorrt_llm/__init__.py](lmcache/integration/tensorrt_llm/__init__.py)
- [lmcache/integration/vllm/kv_cache_group_edits.py](lmcache/integration/vllm/kv_cache_group_edits.py)
- [lmcache/usage_telemetry/__init__.py](lmcache/usage_telemetry/__init__.py)
- [lmcache/usage_telemetry/base.py](lmcache/usage_telemetry/base.py)
- [lmcache/v1/protocol.py](lmcache/v1/protocol.py)
- [lmcache/v1/rpc_utils.py](lmcache/v1/rpc_utils.py)
- [tests/v1/multiprocess/test_config.py](tests/v1/multiprocess/test_config.py)
- [tests/v1/test_vllm_mamba_unified_view_layouts.py](tests/v1/test_vllm_mamba_unified_view_layouts.py)

</details>



## Purpose and Scope

This page documents LMCache's support for hybrid attention models (such as Mamba, Gated-DeltaNet/GDN, Kimi Delta Attention/KDA, and Multi-head Latent Attention/MLA), chunk-size negotiation mechanics between serving engines and the multiprocess server, and validated per-model recipes stored in `docs/source/recipes` [docs/source/mp/hybrid_models.rst:1-11](), [docs/source/recipes/glm5_3_flash.rst:6-14]().

Sources: [docs/source/mp/hybrid_models.rst:1-11](), [docs/source/recipes/glm5_3_flash.rst:6-14]()

---

## Hybrid Attention Model Support and Architecture

Models with heterogeneous attention layers—such as interleaved sliding-window and full attention, or linear-attention recurrent states combined with sparse attention—utilize the serving engine's hybrid KV cache manager [docs/source/mp/hybrid_models.rst:4-7](). LMCache's multiprocess connector (`LMCacheMPConnector`) reinterprets these non-standard states (e.g., Mamba convolution and SSM states, KDA recurrent states) as opaque physical cache pages during registration [docs/source/mp/hybrid_models.rst:9-11](), [docs/source/mp/hybrid_models.rst:158-160]().

To handle these topologies correctly, the multiprocess server uses **object-group separation** (`--separate-object-groups`), which groups layers by physical attention identity into distinct cache objects so recurrent states are stored and retrieved independently from full-attention layers [docs/source/mp/hybrid_models.rst:128-151]().

The following diagram bridges natural language configuration space to code entities within the LMCache multiprocess integration:

**Hybrid Model Integration and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Config_Recipe"["Recipe Specification & CLI Flags"]
    end

    subgraph "Code_Entity_Space"
        "Server"["LMCacheServer / lmcache server"]
        "Connector"["LMCacheMPConnector"]
        "GroupInfo"["create_engine_group_infos_from_vllm"]
        "Resolver"["_resolve_per_layer_sw_sizes"]
        "Transfer"["lmcache_driven_transfer.py"]
    end

    "Config_Recipe" -->|"Passes --separate-object-groups"| "Server"
    "Config_Recipe" -->|"Configures kv_transfer_config"| "Connector"
    "Connector" -->|"Invokes group discovery"| "GroupInfo"
    "GroupInfo" -->|"Resolves hybrid block topologies"| "Resolver"
    "Resolver" -->|"Maps groups to object object storage"| "Transfer"
    "Server" <==>|"ZMQ / IPC Wire Protocol"| "Connector"
```
Sources: [docs/source/mp/hybrid_models.rst:9-11](), [docs/source/mp/hybrid_models.rst:128-160]()

---

## Chunk-Size Negotiation and Unified Block Sizes

For linear-attention hybrids (Mamba/GDN/KDA), serving engines enforce a unified block size $N$ across all KV cache groups to ensure attention page sizes accommodate the larger recurrent state payloads [docs/source/mp/hybrid_models.rst:172-183]().

### Negotiation Logic

1. **Configured Minimum:** The server starts with a base `--chunk-size` (default `256`) [docs/source/recipes/glm5_3_flash.rst:46-49]().
2. **Engine Alignment:** The engine (e.g., vLLM) reports its unified block size $N$ during initialization (logged as `"Setting attention block size to N tokens"`), which can vary based on tensor-parallel (TP) size and head dimensions [docs/source/recipes/glm5_3_flash.rst:49-66]().
3. **Connector Resolution:** `LMCacheMPConnector` negotiates and rounds the server's chunk size up to the nearest multiple required by $N$ [docs/source/recipes/glm5_3_flash.rst:96-98]().

The data flow for chunk-size negotiation and geometry resolution is shown below:

**Chunk-Size Negotiation and Geometry Resolution Flow**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Unified_Block"["Engine Log: Setting attention block size to N"]
    end

    subgraph "Code_Entity_Space"
        "Connector_Init"["LMCacheMPConnector.initialize"]
        "Chunk_Negotiate"["negotiate_chunk_size"]
        "Geometry_Resolve"["group_tokens_per_block"]
        "Server_Storage"["LMCacheServer Object Storage"]
    end

    "Unified_Block" -->|"Provides N"| "Connector_Init"
    "Connector_Init" --> "Chunk_Negotiate"
    "Chunk_Negotiate" -->|"Computes multiple of N"| "Geometry_Resolve"
    "Geometry_Resolve" -->|"Establishes fixed block layouts"| "Server_Storage"
```
Sources: [docs/source/recipes/glm5_3_flash.rst:46-98](), [docs/source/mp/hybrid_models.rst:172-186]()

---

## Validated Per-Model Recipes

The following model architectures have been validated end-to-end with LMCache:

| Architecture | Example Model | Attention Layout | Recipe Reference |
|---|---|---|---|
| `Qwen3_5ForConditionalGeneration` | `Qwen/Qwen3.6-27B` | Mamba/GDN + full attention | [qwen3_5.rst]() |
| `Glm5NextForConditionalGeneration` | `zai-org/GLM-5.3-Flash` | KDA linear-attention + NoPE sparse MLA | [glm5_3_flash.rst]() |
| `KimiK3` | `moonshotai/Kimi-K3` | KDA linear-attention + MLA full attention | [kimi_k3.rst]() |
| `Gemma4ForConditionalGeneration` | `google/gemma-4-31B-it` | Sliding window + full attention | [gemma4.rst]() |

### Qwen 3.5 / 3.6 / 3.8 Series Recipe Example

- **Server Command:**
  ```bash
  lmcache server --chunk-size 784 --separate-object-groups \
      --l1-size-gb 100 --eviction-policy LRU
  ```
- **vLLM Command:**
  ```bash
  vllm serve Qwen/Qwen3.6-27B \
      --enable-prefix-caching \
      --mamba-cache-mode align \
      --max-num-batched-tokens 1567 \
      --kv-transfer-config \
      '{"kv_connector":"LMCacheMPConnector", "kv_role":"kv_both"}'
  ```

Sources: [docs/source/recipes/qwen3_5.rst:59-68](), [docs/source/mp/hybrid_models.rst:142-161]()

---

## KV Cache Calculator Tool

To assist operators in provisioning memory tiers and estimating cache footprints across different model topologies, LMCache provides a KV cache calculator tool located under `examples/kv_cache_calculator/` [examples/kv_cache_calculator/kv_cache_calculator.html:1-14]().

- **Model Configuration:** `examples/kv_cache_calculator/modelconfig.json` stores architectural parameters (`hidden_size`, `num_attention_heads`, `kv_lora_rank`, `qk_rope_head_dim`, etc.) [examples/kv_cache_calculator/modelconfig.json:1-51]().
- **Config Generation Script:** `examples/kv_cache_calculator/generate_config.py` uses Hugging Face `transformers.AutoConfig` to fetch and serialize model specs [examples/kv_cache_calculator/generate_config.py:7-35]().
- **Web Interface:** `examples/kv_cache_calculator/kv_cache_calculator.html` renders interactive calculations for sequence lengths, data types, and multi-layer layouts [examples/kv_cache_calculator/kv_cache_calculator.html:126-204]().

Sources: [examples/kv_cache_calculator/modelconfig.json:1-51](), [examples/kv_cache_calculator/generate_config.py:7-35](), [examples/kv_cache_calculator/kv_cache_calculator.html:126-204]()

---

# Page: MP Coordinator and Multi-Server Fleet

# MP Coordinator and Multi-Server Fleet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/mp_coordinator/README.md](docs/design/v1/mp_coordinator/README.md)
- [docs/source/mp/coordinator.rst](docs/source/mp/coordinator.rst)
- [lmcache/v1/mp_coordinator/controllers/eviction_controller.py](lmcache/v1/mp_coordinator/controllers/eviction_controller.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py](lmcache/v1/mp_coordinator/controllers/eviction_http_api.py)
- [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py](lmcache/v1/mp_coordinator/controllers/prefetch_manager.py)
- [lmcache/v1/mp_coordinator/schemas.py](lmcache/v1/mp_coordinator/schemas.py)
- [lmcache/v1/mp_coordinator/utils/http.py](lmcache/v1/mp_coordinator/utils/http.py)
- [tests/v1/mp_coordinator/test_api.py](tests/v1/mp_coordinator/test_api.py)
- [tests/v1/mp_coordinator/test_prefetch_manager.py](tests/v1/mp_coordinator/test_prefetch_manager.py)

</details>



## Purpose and Scope

The **MP Coordinator** is a standalone FastAPI service (`lmcache coordinator`) that acts as the centralized control plane for a fleet of LMCache multi-process (MP) servers deployed across multiple nodes [docs/source/mp/coordinator.rst:4-7](), [docs/design/v1/mp_coordinator/README.md:3-8](). While each MP server manages its local KV cache independently, the coordinator provides a fleet-wide instance registry, heartbeat tracking, a global key directory tracking chunk placements, cache event aggregation, and fleet-level L2 eviction and quota management [docs/design/v1/mp_coordinator/README.md:3-8]().

This page provides a high-level overview of the coordinator service. For deep technical details, refer to the child pages:
- **Registry, Discovery and HTTP APIs**: Registrar, discovery, cache/status APIs, authentication middleware, views, and schemas. See [Registry, Discovery and HTTP APIs](#10.1) [docs/source/mp/coordinator.rst:4-7]().
- **Cache Events, Ingest and Persistence**: Cache event model, Kafka/HTTP event sources, stream positions, background loops, replay, and persistence layers. See [Cache Events, Ingest and Persistence](#10.2) [docs/design/v1/mp_coordinator/README.md:68-74]().
- **Coordinator Controllers**: Global eviction controller, quota and blend index controllers, and cross-instance coordination policies. See [Coordinator Controllers](#10.3) [docs/design/v1/mp_coordinator/README.md:83-88]().

Sources: [docs/source/mp/coordinator.rst:4-7](), [docs/design/v1/mp_coordinator/README.md:3-8]()

---

## Fleet Architecture and Instance Registry

The coordinator maintains a fleet-wide instance registry of all active MP servers via the `InstanceRegistry` read model [docs/design/v1/mp_coordinator/README.md:78](). Each MP server registers itself on startup by sending a `POST /instances` request with its identity, HTTP endpoint parameters, and P2P transfer configurations [docs/design/v1/mp_coordinator/README.md:29](), [lmcache/v1/mp_coordinator/schemas.py:116-146](). Periodic heartbeats (`PUT /instances/{id}/heartbeat`) maintain liveness tracking [docs/design/v1/mp_coordinator/README.md:30]().

A background health eviction loop periodically inspects the registry and evicts instances whose heartbeats have expired past the configured `instance-timeout` [docs/source/mp/coordinator.rst:51-54](). For comprehensive details on registrar operations, discovery APIs, schemas, and HTTP authentication middleware, see [Registry, Discovery and HTTP APIs](#10.1).

### Diagram: Instance Registration and Fleet Registry

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language: Fleet Membership"]
        MPServer["MP Server Node"]
        FleetRegistry["MP Coordinator: Fleet Registry"]
        EvictLoop["Background Health Check & Eviction Loop"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ReqSchema["RegisterRequest [lmcache/v1/mp_coordinator/schemas.py:116-146]()"]
        APIInstances["POST /instances [docs/design/v1/mp_coordinator/README.md:29]()"]
        InstanceReg["InstanceRegistry [docs/design/v1/mp_coordinator/README.md:78]()"]
        MPInstanceObj["MPInstance [docs/design/v1/mp_coordinator/README.md:79]()"]
    end

    MPServer -->|Send registration request| ReqSchema
    ReqSchema -->|POST /instances| APIInstances
    APIInstances -->|Calls register| InstanceReg
    InstanceReg -->|Stores| MPInstanceObj
    EvictLoop -->|Evicts stale instances| InstanceReg
    InstanceReg -.->|Provides registry for| APIInstances
```

Sources: [docs/design/v1/mp_coordinator/README.md:29-79](), [lmcache/v1/mp_coordinator/schemas.py:116-146]()

---

## Global Key Directory and Cache Events

The coordinator's **Key Directory** maintains a global view of KV cache chunk placements across the fleet [lmcache/v1/mp_coordinator/views/key_directory.py](). It ingests ordered cache event batches emitted by MP servers via HTTP push (`HttpCacheEventSource`) or durable Kafka pull streams (`KafkaCacheEventSource`) [docs/source/mp/coordinator.rst:129-150](), [docs/design/v1/mp_coordinator/README.md:68-72](). 

An `EventGate` manages sequencing, deduplication, and incarnation fencing before events reach the key directory [docs/design/v1/mp_coordinator/README.md:68](). When CacheBlend fragment lookup is enabled (`--enable-blend-lookup`), a `BlendIndex` indexes chunk contents to support fleet-wide fragment matching [docs/source/mp/coordinator.rst:81-86](). For complete details on the event model, ingestion pipelines, stream checkpointing, and persistence, see [Cache Events, Ingest and Persistence](#10.2).

### Diagram: Cache Event Ingestion and Fragment Lookup

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language: Event Ingestion & Fragment Lookup"]
        EventSource["Cache Event Stream (MP Servers)"]
        BlendLookupClient["Blend Lookup Client (MP Server)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HttpEventSource["HttpCacheEventSource [docs/design/v1/mp_coordinator/README.md:72]()"]
        KafkaEventSource["KafkaCacheEventSource [docs/design/v1/mp_coordinator/README.md:73]()"]
        EventAPI["POST /events [docs/design/v1/mp_coordinator/README.md:96]()"]
        EventGateComp["EventGate [docs/design/v1/mp_coordinator/README.md:69]()"]
        KeyDir["KeyDirectory [docs/design/v1/mp_coordinator/README.md:80]()"]
        BlendIdx["BlendIndex [docs/design/v1/mp_coordinator/README.md:65]()"]
        APIBlendLookup["POST /directory/blend-lookup [docs/design/v1/mp_coordinator/README.md:40]()"]
    end

    EventSource -->|HTTP Push| HttpEventSource
    EventSource -->|Kafka Pull| KafkaEventSource
    HttpEventSource -->|Calls POST /events| EventAPI
    KafkaEventSource -->|Feeds batches| EventGateComp
    EventAPI -->|Admits batches| EventGateComp
    EventGateComp -->|Feeds events| KeyDir
    KeyDir -->|Updates fragment index| BlendIdx
    BlendIdx -->|Blend lookup| APIBlendLookup
    BlendLookupClient -->|Queries fragment reuse| APIBlendLookup
    APIBlendLookup -->|Queries key directory| KeyDir
```

Sources: [docs/design/v1/mp_coordinator/README.md:40-96](), [lmcache/v1/mp_coordinator/views/key_directory.py]()

---

## Coordinator Controllers and L2 Usage Tracking

The coordinator governs fleet-wide L2 cache usage through the `FleetEvictionController` [docs/design/v1/mp_coordinator/README.md:86](). It continuously monitors tenant quotas (`cache_salt`) and triggers eviction cycles when usage exceeds safety watermarks [docs/source/mp/coordinator.rst:61-70](), [lmcache/v1/mp_coordinator/controllers/eviction_controller.py:75-109](). 

Eviction cycles use the global key directory and pin state to select keys for deletion, issuing `DELETE` commands directly to respective MP servers [docs/design/v1/mp_coordinator/README.md:35-47](). For in-depth coverage of eviction loops, quota management policies, blend index coordination, and out-of-tree controller plugins, see [Coordinator Controllers](#10.3).

Sources: [docs/source/mp/coordinator.rst:61-70](), [docs/design/v1/mp_coordinator/README.md:35-88](), [lmcache/v1/mp_coordinator/controllers/eviction_controller.py:75-109]()

---

## P2P Sharing and Discovery

Peer-to-peer (P2P) cache sharing enables MP servers to transfer KV data fragments directly among themselves without central routing through the coordinator [docs/source/mp/coordinator.rst:4-7](). 

The coordinator acts as a peer discovery service, maintaining registry records of P2P endpoint URLs (`p2p_advertised_url`) and message queue ports (`mq_port`) [lmcache/v1/mp_coordinator/schemas.py:131-136](). MP servers query the coordinator's discovery endpoints to establish direct high-throughput connections. For details on discovery APIs, see [Registry, Discovery and HTTP APIs](#10.1).

Sources: [docs/source/mp/coordinator.rst:4-7](), [lmcache/v1/mp_coordinator/schemas.py:131-136]()

---

## Configuration Reference

The MP Coordinator is configured via CLI flags mapped to `MPCoordinatorConfig` [docs/source/mp/coordinator.rst:35-36]() and launched via `lmcache coordinator` [docs/source/mp/coordinator.rst:16-20]().

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--host` | `0.0.0.0` | Bind address for the coordinator HTTP server [docs/source/mp/coordinator.rst:45-47](). |
| `--port` | `9300` | HTTP server listen port [docs/source/mp/coordinator.rst:48-50](). |
| `--instance-timeout` | `30` | Seconds without heartbeat before instance is dropped [docs/source/mp/coordinator.rst:51-54](). |
| `--health-check-interval` | `10` | Seconds between health sweeps [docs/source/mp/coordinator.rst:55-60](). |
| `--eviction-check-interval` | `5` | Seconds between L2 eviction sweeps [docs/source/mp/coordinator.rst:61-63](). |
| `--eviction-ratio` | `0.2` | Fraction of tracked keys evicted per cycle [docs/source/mp/coordinator.rst:64-66](). |
| `--trigger-watermark` | `1.0` | Quota usage fraction that triggers eviction [docs/source/mp/coordinator.rst:67-70](). |
| `--chunk-size` | `256` | Tokens per KV chunk [docs/source/mp/coordinator.rst:71-75](). |
| `--hash-algorithm` | `blake3` | Token hash algorithm for pin key resolution [docs/source/mp/coordinator.rst:76-80](). |
| `--enable-blend-lookup` | `off` | Enables CacheBlend fragment content indexing [docs/source/mp/coordinator.rst:81-86](). |
| `--blend-probe-stride` | `1` | Stride between CacheBlend match probes [docs/source/mp/coordinator.rst:87-90](). |
| `--checkpoint-path` | `(empty)` | Path for derived state checkpoints [docs/source/mp/coordinator.rst:91-94](). |
| `--checkpoint-interval` | `60` | Seconds between checkpoint writes [docs/source/mp/coordinator.rst:95-99](). |
| `--metadata-path` | `(empty)` | Path for operator-set metadata storage [docs/source/mp/coordinator.rst:100-103](). |
| `--extra-config` | `(empty)` | JSON object for custom controller packages [docs/source/mp/coordinator.rst:104-112](). |
| `--timeout-keep-alive` | `10` | Idle connection keep-alive timeout [docs/source/mp/coordinator.rst:113-119](). |
| `--disable-metrics` | `off` | Skip OpenTelemetry metrics initialization [docs/source/mp/coordinator.rst:120-123](). |
| `--otlp-endpoint` | `unset` | OTLP gRPC endpoint for metrics push [docs/source/mp/coordinator.rst:124-128](). |
| `--event-transport` | `http` | Event transport (`http` or `kafka`) [docs/source/mp/coordinator.rst:129-135](). |
| `--kafka-bootstrap-servers` | `(empty)` | Kafka bootstrap servers [docs/source/mp/coordinator.rst:136-139](). |
| `--kafka-topic` | `lmcache-cache-events` | Kafka topic for events [docs/source/mp/coordinator.rst:140-144](). |
| `--kafka-group-id` | `lmcache-coordinator` | Kafka consumer group ID [docs/source/mp/coordinator.rst:145-151](). |

Sources: [docs/source/mp/coordinator.rst:35-151]()

---

# Page: Registry, Discovery and HTTP APIs

# Registry, Discovery and HTTP APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/mp_coordinator/README.md](docs/design/v1/mp_coordinator/README.md)
- [docs/design/v1/mp_coordinator/memory_pressure.md](docs/design/v1/mp_coordinator/memory_pressure.md)
- [docs/source/mp/coordinator.rst](docs/source/mp/coordinator.rst)
- [lmcache/v1/mp_coordinator/controllers/eviction_controller.py](lmcache/v1/mp_coordinator/controllers/eviction_controller.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py](lmcache/v1/mp_coordinator/controllers/eviction_http_api.py)
- [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py](lmcache/v1/mp_coordinator/controllers/prefetch_manager.py)
- [lmcache/v1/mp_coordinator/http_apis/instances_usage_api.py](lmcache/v1/mp_coordinator/http_apis/instances_usage_api.py)
- [lmcache/v1/mp_coordinator/schemas.py](lmcache/v1/mp_coordinator/schemas.py)
- [lmcache/v1/mp_coordinator/utils/http.py](lmcache/v1/mp_coordinator/utils/http.py)
- [tests/v1/mp_coordinator/test_api.py](tests/v1/mp_coordinator/test_api.py)
- [tests/v1/mp_coordinator/test_cache_api.py](tests/v1/mp_coordinator/test_cache_api.py)
- [tests/v1/mp_coordinator/test_directory_api.py](tests/v1/mp_coordinator/test_directory_api.py)
- [tests/v1/mp_coordinator/test_instances_usage_api.py](tests/v1/mp_coordinator/test_instances_usage_api.py)
- [tests/v1/mp_coordinator/test_prefetch_manager.py](tests/v1/mp_coordinator/test_prefetch_manager.py)

</details>



## Purpose and Scope
This section covers the technical architecture and implementation of the LMCache Multiprocess (MP) Coordinator's FastAPI application factory, instance registry, discovery mechanisms, request/response schemas, HTTP authentication, routing, and domain-specific REST APIs. The coordinator acts as the fleet-level control plane for tracking MP servers, managing global KV cache policies, handling cache events, monitoring memory capacity utilization, and coordinating L2 storage eviction and prefetch operations.

Sources:
- `lmcache/v1/mp_coordinator/app.py` [1-157]()
- `lmcache/v1/mp_coordinator/registrar.py` [1-181]()
- `lmcache/v1/mp_coordinator/schemas.py` [1-116]()
- `docs/design/v1/mp_coordinator/README.md` [1-126]()

---

## FastAPI Application Factory and Component Assembly

The coordinator application is initialized via the `create_app` factory function in `lmcache/v1/mp_coordinator/app.py`. It constructs a FastAPI instance populated with view registries, controllers, an optional token hasher, ingest layers, and durability components stored directly on `app.state`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_App["FastAPI Coordinator Application"]
        NL_Config["Fleet Configuration State"]
    end

    subgraph "Code Entity Space"
        A["create_app"] -->|builds| B["MPCoordinatorConfig"]
        A -->|initializes| C["InstanceRegistry"]
        A -->|initializes| D["ServerConfigRegistry"]
        A -->|builds| E["build_controllers"]
        A -->|instantiates| F["TokenHasher"]
        A -->|configures| G["CacheEventBroadcaster"]
        A -->|sets up| H["EventGate"]
        A -->|binds source| I["KafkaCacheEventSource"]
    end

    NL_App --- A
    NL_Config --- B

    classDef natural fill:none,stroke:none;
```
*Figure 1: Coordinator Component Initialization Flow bridging natural language and code entities*

Sources:
- `lmcache/v1/mp_coordinator/app.py` [90-157]()
- `docs/design/v1/mp_coordinator/README.md` [56-99]()

---

## Instance Registry and MP Server Discovery

MP servers join the coordinator fleet by registering their HTTP endpoints, P2P advertised URLs, and ZMQ message queue ports using helpers defined in `lmcache/v1/mp_coordinator/registrar.py`. The registry tracks active instances, executing periodic health checks and dropping stale registrations [docs/source/mp/coordinator.rst:38-60]().

```mermaid
sequenceDiagram
    participant S as "[CodeEntity:keep_registered]"
    participant R as "[CodeEntity:register]"
    participant C as "[CodeEntity:MPCoordinatorApp]"

    loop Heartbeat Interval
        S->>R: "call register()"
        R->>C: "POST /instances"
        C-->>R: "return instance_id"
        S->>C: "PUT /instances/{assigned_id}/heartbeat"
        alt HTTP 404 Not Found
            C-->>S: "drop registration"
            S->>R: "re-register"
        end
    end
```
*Figure 2: MP Server Registration and Heartbeat Lifecycle*

The `keep_registered` task runs on the MP server's event loop, executing periodic heartbeats and automatically handling recovery if a 404 is received (indicating the coordinator restarted or purged the instance).

Sources:
- `lmcache/v1/mp_coordinator/registrar.py` [64-181]()
- `docs/source/mp/coordinator.rst` [38-60]()

---

## Schemas and Wire Contracts

The request and response payloads exchanged between the coordinator and MP servers are defined using Pydantic models in `lmcache/v1/mp_coordinator/schemas.py`. These models enforce strict wire contracts, such as rejecting URL delimiters in instance IP/hostname fields and utilizing efficient binary serialization for token arrays.

- **`RegisterRequest`**: Validates `instance_id`, bare IP addresses or hostnames via `_validate_instance_host`, `http_port`, `metadata`, `chunk_size`, `p2p_advertised_url`, and `mq_port` [lmcache/v1/mp_coordinator/schemas.py:116-162]().
- **Token Codecs**: `encode_tokens` and `decode_tokens` convert token ID lists or `np.ndarray` structures into compact base64-encoded little-endian `uint32` buffers [lmcache/v1/mp_coordinator/schemas.py:74-114]().

Sources:
- `lmcache/v1/mp_coordinator/schemas.py` [1-196]()

---

## HTTP Authentication and Fleet Security

To prevent unauthorized access to fleet control plane operations (such as instance registration, quota modification, and cache event injection), the coordinator implements API key verification via `CoordinatorAuthenticationConfig` and `CoordinatorAuthenticationMiddleware` located in `lmcache/v1/mp_coordinator/http_auth.py`.

- **Public Paths**: Endpoints such as `/healthz` and `/metrics` remain open without authentication to support Kubernetes liveness probes and Prometheus scrapers.
- **Protected Routes**: All other routes enforce `Authorization: Bearer <token>` or `X-LMCache-API-Key` headers when at least one key is configured.
- **Zero-Downtime Rotation**: Multiple keys can be loaded simultaneously to facilitate secret rotation.

Sources:
- `lmcache/v1/mp_coordinator/http_auth.py` [38-115]()
- `lmcache/v1/mp_coordinator/app.py` [46-49]()

---

## Cache APIs, Prefetch Dispatch, and Memory Status

The coordinator exposes REST endpoints for managing pins, tracking prefetch operations, querying memory status, and ingesting cache events:
- **Prefetch Dispatch**: `PrefetchManager` submits warm-prefetch requests to target MP servers via `POST /cache/prefetches` and proxies execution status polling [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py:97-151]().
- **L2 Pins and Deletes**: `FleetEvictionController` and its associated routes in `lmcache/v1/mp_coordinator/controllers/eviction_http_api.py` handle quota configurations (`/quota/config`, `/quota/{cache_salt}`), L2 pinning (`/cache/pins`), and object deletion (`/cache/delete`) [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py:154-188]().
- **Memory Usage APIs**: `instances_usage_api.py` joins used bytes from `CacheUsageManager` with declared capacities from `ServerConfigRegistry` to serve `/instances/usage` and `/instances/{instance_id}/usage` [lmcache/v1/mp_coordinator/http_apis/instances_usage_api.py:151-193]().
- **Cache Events (`/events`)**: Ingests batch event notifications from MP servers through an event gate to update global key directories [docs/design/v1/mp_coordinator/README.md:38-38]().

Sources:
- `lmcache/v1/mp_coordinator/controllers/prefetch_manager.py` [97-171]()
- `lmcache/v1/mp_coordinator/controllers/eviction_http_api.py` [154-188]()
- `lmcache/v1/mp_coordinator/http_apis/instances_usage_api.py` [151-193]()
- `docs/design/v1/mp_coordinator/README.md` [27-48]()

---

## CLI Integration

The coordinator subcommand is implemented by `CoordinatorCommand` in `lmcache/cli/commands/coordinator.py`. It parses command-line arguments to configure the underlying `MPCoordinatorConfig` parameters (such as host, port, timeouts, checkpoint paths, and hash algorithms).

Sources:
- `lmcache/cli/commands/coordinator.py` [21-199]()
- `tests/cli/commands/test_coordinator.py` [1-191]()

---

# Page: Cache Events, Ingest and Persistence

# Cache Events, Ingest and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/mp_coordinator/blend_index.md](docs/design/v1/mp_coordinator/blend_index.md)
- [docs/design/v1/mp_coordinator/blend_lookup.md](docs/design/v1/mp_coordinator/blend_lookup.md)
- [docs/design/v1/mp_coordinator/views/key_directory.md](docs/design/v1/mp_coordinator/views/key_directory.md)
- [lmcache/cli/commands/trace/_driver.py](lmcache/cli/commands/trace/_driver.py)
- [lmcache/v1/mp_coordinator/api.py](lmcache/v1/mp_coordinator/api.py)
- [lmcache/v1/mp_coordinator/blend_client.py](lmcache/v1/mp_coordinator/blend_client.py)
- [lmcache/v1/mp_coordinator/http_apis/directory_api.py](lmcache/v1/mp_coordinator/http_apis/directory_api.py)
- [tests/cli/commands/trace/test_driver.py](tests/cli/commands/trace/test_driver.py)
- [tests/v1/mp_coordinator/persistence/test_metadata.py](tests/v1/mp_coordinator/persistence/test_metadata.py)
- [tests/v1/mp_coordinator/test_blend_client.py](tests/v1/mp_coordinator/test_blend_client.py)
- [tests/v1/mp_coordinator/test_blend_index.py](tests/v1/mp_coordinator/test_blend_index.py)

</details>



## Purpose and Scope
This document details the architecture and implementation of cache events, ingest pipelines, stream positioning, background execution loops, and persistence layers within the LMCache MP Coordinator service. It covers how multi-process (MP) cache servers emit cache events (such as `STORE` and `DELETE`), how the coordinator ingests these events via HTTP push or Kafka pull sources through `EventGate` [lmcache/v1/mp_coordinator/ingest/event_gate.py:1-50](), how background tasks operate with failure resilience (`BackgroundLoops`) [lmcache/v1/mp_coordinator/background_loops.py:56-64](), and how state is preserved across restarts via `MetadataPersister` [lmcache/v1/mp_coordinator/persistence/metadata.py:1-60]() and `LocalArtifactStore` [lmcache/v1/mp_coordinator/persistence/store.py:1-50]().

Sources: `lmcache/v1/mp_coordinator/api.py:1-189]`, `lmcache/v1/mp_coordinator/persistence/metadata.py:1-60]()`

---

## 1. Cache Event Model & Ingest Gating
MP servers emit cache lifecycle notifications bundled into `CacheEventBatch` payloads, containing entries (`CacheEventEntry`) defined by type (`CacheEventType`), storage tier (`Tier`), and object keys [lmcache/v1/mp_coordinator/api.py:136-189]().

When batches arrive via `POST /events` or stream ingest sources, they pass through the `EventGate`, which acts as the fleet-wide admission authority performing sequence deduplication, instance fencing, and gap detection. Admitted batches are then fanned out via `CacheEventBroadcaster` to consumer views such as the `KeyDirectory` and eviction controllers [lmcache/v1/mp_coordinator/ingest/event_broadcaster.py:1-60]().

```mermaid
flowchart TB
    subgraph NaturalLanguage ["System Components"]
        ES["Kafka / HTTP Event Sources"] --> EG["Event Gate Admission Authority"]
        EG --> CB["Cache Event Broadcaster"]
        CB --> KD["Key Directory View"]
        CB --> FEC["Fleet Eviction Controller"]
    end
    subgraph CodeSpace ["Code Entity Space"]
        KES["KafkaCacheEventSource<br/>kafka_event_source.py"] --> EVG["EventGate<br/>event_gate.py"]
        HEP["POST /events<br/>events_api.py"] --> EVG
        EVG --> CEB["CacheEventBroadcaster<br/>event_broadcaster.py"]
        CEB --> KDIR["KeyDirectory<br/>key_directory.py"]
        CEB --> FECON["FleetEvictionController<br/>eviction_controller.py"]
    end
```
*Figure 1: Bridge from natural language conceptual entities to code entities in the event ingest pipeline.*

Sources: `lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:1-167]`, `lmcache/v1/mp_coordinator/background_loops.py:56-64]`, `lmcache/v1/mp_coordinator/http_apis/status_api.py:24-64]`

---

## 2. Kafka Event Source and Stream Positions
When configured with `--event-transport kafka`, the coordinator utilizes `KafkaCacheEventSource` to consume durable cache event envelopes from a Kafka topic [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:99-167]().

### Kafka Ingest Architecture & State Tracking
The Kafka source runs a dedicated background thread that polls a `confluent_kafka.Consumer` instance [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:163-167](). The consumer is configured with `enable.auto.commit: False` [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:158](), meaning Kafka partition offsets are never auto-committed. Instead, stream continuity and restart checkpoints rely entirely on `StreamPosition` captured synchronously during coordinator checkpoints.

```mermaid
flowchart LR
    subgraph KafkaIngestion ["Kafka Ingest Flow (Code Space)"]
        KT["KafkaTopic<br/>cache-events"] -->|polls records| KCS["KafkaCacheEventSource<br/>kafka_event_source.py"]
        KCS -->|decodes envelope| CER["CacheEventBatch<br/>api.py"]
        CER -->|passes batches| EG["EventGate<br/>event_gate.py"]
        EG -->|records offset| SP["StreamPosition<br/>stream_position.py"]
        SP -->|persisted by| CP["CheckpointPersister<br/>checkpoint.py"]
    end
```
*Figure 2: Data flow for Kafka-backed cache event ingestion, tracking offsets in `StreamPosition` without broker offset commits.*

`KafkaSourceStats` maintains real-time operational counters for the ingestion worker [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:61-86]():
- `records_applied`: Successfully decoded records dispatched to the `EventGate` [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:61-70]().
- `records_undecodable`: Malformed payloads skipped during decoding [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:71-75]().
- `records_failed`: Records raising exceptions during admission evaluation [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:76-80]().
- `unread_records`: Partition-level lag calculated via high watermarks minus current read offsets [lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:81-86]().

Sources: `lmcache/v1/mp_coordinator/ingest/kafka_event_source.py:60-167]`, `tests/v1/mp_coordinator/test_kafka_event_source.py:1-100]`

---

## 3. Background Loops and Event Loop Monitoring
The coordinator runs periodic maintenance tasks (such as instance health sweeps, quota evaluations, and checkpoints) via `BackgroundLoops` [lmcache/v1/mp_coordinator/background_loops.py:56-64](). 

### Resilience and Pass Metrics
Unlike standard `asyncio` task loops that terminate permanently upon raising an unhandled exception, `BackgroundLoops` isolates each execution pass in a `try...except` block, incrementing `passes_failed`, capturing error strings with timestamps in `BackgroundLoopStats`, and ensuring subsequent intervals execute uninterrupted [lmcache/v1/mp_coordinator/background_loops.py:115-134]().

```mermaid
classDiagram
    class BackgroundLoops {
        -dict[str, BackgroundLoopStats] _stats
        +start(name, interval_seconds, run_pass) Task
        +stats() dict[str, BackgroundLoopStats]
        -_run(name, stats, run_pass)
    }
    class BackgroundLoopStats {
        +float interval_seconds
        +float last_success_timestamp
        +int passes_ok
        +int passes_failed
        +str last_error
        +float last_error_timestamp
        +float seconds_since_last_success
    }
    class EventLoopMonitor {
        -float _blocked_seconds
        +stats() EventLoopStats
        +run()
    }
    BackgroundLoops --> BackgroundLoopStats : tracks
    EventLoopMonitor --> EventLoopStats : measures
```
*Figure 3: Class hierarchy and metric structures for background task execution and event-loop blocking detection.*

`EventLoopMonitor` measures event loop responsiveness by sleeping at fixed intervals and accumulating delta time variances exceeding a timer-jitter threshold, exposing blocked duration metrics for debugging synchronization bottlenecks [lmcache/v1/mp_coordinator/background_loops.py:148-174]().

Sources: `lmcache/v1/mp_coordinator/background_loops.py:27-175]`, `tests/v1/mp_coordinator/test_background_loops.py:1-111]`

---

## 4. Events Replay, Checkpointing and Persistence Layers
To survive restarts without losing fleet-level state, the coordinator utilizes robust persistence components:

1. **Metadata Persister (`MetadataPersister`)**: Captures operator-intent mutations (such as L2 pins and per-salt quotas) immediately upon change via `LocalArtifactStore` [tests/v1/mp_coordinator/persistence/test_metadata.py:40-104](). It guarantees atomic writes and survivable document loading.
2. **Trace Replay Drivers (`StorageReplayDriver`)**: Replays recorded storage operations for validation and telemetry analysis across runs without live GPU dependencies [lmcache/cli/commands/trace/_driver.py:114-165]().

Sources: `lmcache/v1/mp_coordinator/persistence/metadata.py:1-100]`, `tests/v1/mp_coordinator/persistence/test_metadata.py:40-104]`, `lmcache/cli/commands/trace/_driver.py:114-165]`

---

# Page: Coordinator Controllers

# Coordinator Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/microbenchmark/isolated_lru_benchmark.py](benchmarks/microbenchmark/isolated_lru_benchmark.py)
- [docs/design/v1/mp_coordinator/README.md](docs/design/v1/mp_coordinator/README.md)
- [docs/source/mp/coordinator.rst](docs/source/mp/coordinator.rst)
- [lmcache/v1/distributed/eviction_policy/isolated_lru.py](lmcache/v1/distributed/eviction_policy/isolated_lru.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_controller.py](lmcache/v1/mp_coordinator/controllers/eviction_controller.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py](lmcache/v1/mp_coordinator/controllers/eviction_http_api.py)
- [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py](lmcache/v1/mp_coordinator/controllers/prefetch_manager.py)
- [lmcache/v1/mp_coordinator/schemas.py](lmcache/v1/mp_coordinator/schemas.py)
- [lmcache/v1/mp_coordinator/utils/http.py](lmcache/v1/mp_coordinator/utils/http.py)
- [tests/v1/distributed/test_isolated_lru_eviction_policy.py](tests/v1/distributed/test_isolated_lru_eviction_policy.py)
- [tests/v1/mp_coordinator/test_api.py](tests/v1/mp_coordinator/test_api.py)
- [tests/v1/mp_coordinator/test_prefetch_manager.py](tests/v1/mp_coordinator/test_prefetch_manager.py)

</details>



This page documents the internal architecture and implementation of the LMCache multiprocess (MP) coordinator controllers located in `lmcache/v1/mp_coordinator/controllers/` and related eviction policies in `lmcache/v1/distributed/`. These components provide fleet-wide resource management, tenant-isolated eviction, quota enforcement, warm prefetch orchestration, and cross-instance coordination for LMCache MP deployments.

---

## 1. Fleet Eviction Controller (`FleetEvictionController`)

The `FleetEvictionController` (`lmcache/v1/mp_coordinator/controllers/eviction_controller.py`) manages global eviction policies across the cluster. It works in tandem with the `CacheUsageManager` (`lmcache/v1/mp_coordinator/views/usage_manager.py`) and tracks key footprints grouped by `cache_salt` (tenant/namespace identifiers).

### Key Responsibilities and Data Structures
- **LRU Tracking per Namespace**: Maintains an ordered structure of cached keys per `cache_salt` to determine eviction candidates.
- **Event Consumption**: Listens to cache events (`CacheEventBatch`, `CacheEventType.STORE`, `CacheEventType.DELETE`) via `consume()` to maintain the exact ledger of stored objects in L2 storage tiers `[lmcache/v1/mp_coordinator/controllers/eviction_controller.py:128-153]()`.
- **Lookup Touches**: Updates key access order when `on_lookup()` is triggered `[lmcache/v1/mp_coordinator/controllers/eviction_controller.py:166-169]()`.
- **Watermark and Eviction Ratios**: Calculates eviction plans based on configured `eviction_ratio` and `trigger_watermark` thresholds `[lmcache/v1/mp_coordinator/controllers/eviction_controller.py:95-108]()`.

### Diagram: Fleet Eviction Controller Data Flow (Natural Language to Code Space)

Title: "Fleet Eviction Controller Data Flow"

```mermaid
graph TD
    CEB["CacheEventBatch\n(CacheEventType.STORE/DELETE)"]
    CUM["CacheUsageManager\nviews/usage_manager.py"]
    FEC["FleetEvictionController\ncontrollers/eviction_controller.py"]
    LRU["IsolatedLRUEvictionPolicy\ndistributed/eviction_policy/isolated_lru.py"]
    QM["QuotaManager\ndistributed/quota_manager.py"]

    CEB -->|consume()| CUM
    CEB -->|consume()| FEC
    FEC -->|on_store() / on_remove()| LRU
    LRU -->|get_eviction_actions()| FEC
    FEC -->|enforces budgets| QM
```
*Sources: `lmcache/v1/mp_coordinator/controllers/eviction_controller.py`, `lmcache/v1/distributed/eviction_policy/isolated_lru.py`*

---

## 2. Quota Controllers and Resource Limits (`QuotaManager`)

Quota controllers enforce capacity boundaries per tenant (`cache_salt`) across the distributed storage fleet. The quota system is exposed via FastAPI HTTP routes on `eviction_http_api.py` `[lmcache/v1/mp_coordinator/controllers/eviction_http_api.py:154-188]()`.

### API Endpoints and Enforcement
- **Set Quota Config**: `PUT /quota/config` updates or creates default limits `[lmcache/v1/mp_coordinator/controllers/eviction_http_api.py:170-188]()`.
- **Quota Persistence**: Changes are persisted using `MetadataPersister` via `_save_or_undo()` to guarantee survival across restarts `[lmcache/v1/mp_coordinator/controllers/eviction_http_api.py:72-97]()`.

### Diagram: Quota Request Routing and Enforcement (Code Entity Space)

Title: "Quota Request Routing and Enforcement"

```mermaid
graph TD
    API["set_quota_config()\neviction_http_api.py"]
    QM["QuotaManager\ndistributed/quota_manager.py"]
    FEC["FleetEvictionController\neviction_controller.py"]
    MP["MetadataPersister\npersistence/metadata.py"]

    API -->|updates limits| QM
    QM -->|enforced by| FEC
    API -->|persists via _save_or_undo| MP
```
*Sources: `lmcache/v1/mp_coordinator/controllers/eviction_http_api.py`, `lmcache/v1/distributed/quota_manager.py`*

---

## 3. Isolated LRU Eviction Policy (`IsolatedLRUEvictionPolicy`)

The `IsolatedLRUEvictionPolicy` (`lmcache/v1/distributed/eviction_policy/isolated_lru.py`) maintains separate `OrderedDict` LRU lists per `cache_salt` `[lmcache/v1/distributed/eviction_policy/isolated_lru.py:36-67]()`.

### Key Functions
- `on_keys_created()`: Inserts keys in reverse order to place the final key at the LRU head `[lmcache/v1/distributed/eviction_policy/isolated_lru.py:78-94]()`.
- `on_keys_touched()`: Moves accessed keys to the end of the bucket's ordering (`move_to_end`) `[lmcache/v1/distributed/eviction_policy/isolated_lru.py:95-103]()`.
- `get_eviction_actions()`: Scopes eviction strictly to the requested `cache_salt`, raising a `ValueError` if `cache_salt` is `None` `[lmcache/v1/distributed/eviction_policy/isolated_lru.py:118-160]()`.

*Sources: `lmcache/v1/distributed/eviction_policy/isolated_lru.py`*

---

## 4. Prefetch Manager (`PrefetchManager`)

The `PrefetchManager` (`lmcache/v1/mp_coordinator/controllers/prefetch_manager.py`) coordinates warm-prefetch requests across MP servers `[lmcache/v1/mp_coordinator/controllers/prefetch_manager.py:97-120]()`.

### Key Methods
- `submit_prefetch()`: Sends a `POST /cache/prefetches` request to a target `MPInstance`, returning a `request_id` for asynchronous tracking `[lmcache/v1/mp_coordinator/controllers/prefetch_manager.py:121-171]()`.
- **Stats Tracking**: Maintains counters for submitted requests, request in flight, chunks requested histograms, and abandoned tasks `[lmcache/v1/mp_coordinator/controllers/prefetch_manager.py:45-96]()`.

*Sources: `lmcache/v1/mp_coordinator/controllers/prefetch_manager.py`, `tests/v1/mp_coordinator/test_prefetch_manager.py`*

---

## 5. Blend Index and Cross-Instance Coordination Policies

For advanced features such as CacheBlend (`lmcache/v1/mp_coordinator/`), the coordinator maintains global blend indices (`BlendIndex`) and background loops (`BackgroundLoops` in `lmcache/v1/mp_coordinator/background_loops.py`).
- **Chunk Binding**: Coordinates fleet-wide chunk size negotiations via `PUT /config/chunk-size`, updating the `TokenHasher` and `KeyDirectory` `[docs/design/v1/mp_coordinator/README.md:118-125]`, `[tests/v1/mp_coordinator/test_api.py:36-58]()`.
- **Instance Liveness Tracking**: Monitors heartbeats and registration states of worker nodes (`InstanceRegistry` in `lmcache/v1/mp_coordinator/views/instance_registry.py`) `[docs/design/v1/mp_coordinator/README.md:79]`.

*Sources: `docs/design/v1/mp_coordinator/README.md`, `lmcache/v1/mp_coordinator/blend_index.py`, `tests/v1/mp_coordinator/test_api.py`*

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/lazy-offload.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/lazy-offload.sh)
- [.claude/skills/lmcache-p2p-diagnose/references/decision-tree.md](.claude/skills/lmcache-p2p-diagnose/references/decision-tree.md)
- [.claude/skills/lmcache-p2p-test/references/metrics.md](.claude/skills/lmcache-p2p-test/references/metrics.md)
- [.github/scripts/run-cpu-e2e-validation.sh](.github/scripts/run-cpu-e2e-validation.sh)
- [docs/source/mp/http_api.rst](docs/source/mp/http_api.rst)
- [lmcache/v1/common/metrics/metrics.py](lmcache/v1/common/metrics/metrics.py)
- [lmcache/v1/multiprocess/http_apis/common/metrics_api.py](lmcache/v1/multiprocess/http_apis/common/metrics_api.py)

</details>



This page provides an overview of metrics, events, tracing, and debugging tooling across the multiprocess (MP) server and coordinator in LMCache. LMCache incorporates comprehensive observability across both the MP cache server and the coordinator service, supporting telemetry export via OpenTelemetry and Prometheus. Components emit metrics and telemetry through centralized initialization and event-driven subscriber pipelines [lmcache/v1/mp_coordinator/observability.py:66-88](), [docs/source/mp/observability/metrics.rst:1-43]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        MPCacheServer["MPCacheServer"]
        MPCoordinatorConfig["MPCoordinatorConfig"]
        EventBus["lmcache.v1.mp_observability.event_bus.EventBus"]
        init_otel_metrics["lmcache.v1.mp_observability.otel_init.init_otel_metrics"]
        L1Manager["lmcache.v1.distributed.l1_manager.L1Manager"]
        StorageManager["lmcache.v1.distributed.storage_manager.DistributedStorageManager"]
    end

    subgraph "Telemetry Sinks"
        MetricsApi["lmcache.v1.multiprocess.http_apis.common.metrics_api.get_metrics"]
        OTelExporter["OpenTelemetry Exporter"]
    end

    MPCacheServer --> EventBus
    MPCoordinatorConfig --> init_otel_metrics
    L1Manager --> EventBus
    StorageManager --> EventBus
    EventBus --> OTelExporter
    MetricsApi --> OTelExporter
```
Sources: [lmcache/v1/mp_coordinator/observability.py:66-88](), [lmcache/v1/mp_observability/otel_init.py:30-50](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]()

---

## 11.1 Metrics and Telemetry

Metrics are collected via OpenTelemetry and exposed to Prometheus either via pull mode (embedded `/metrics` endpoint handled by `get_metrics` in `lmcache.v1.multiprocess.http_apis.common.metrics_api`) or push mode (via an OTLP collector). All MP metrics carry the `lmcache_mp.` prefix, while coordinator metrics use `lmcache_coordinator.` [docs/source/mp/observability/metrics.rst:38-42](), [lmcache/v1/mp_coordinator/observability.py:63](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]().

For detailed configuration, metric specifications, subscribers, and Grafana dashboards, see [Metrics and Telemetry](#11.1).

Sources: [docs/source/mp/observability/metrics.rst:1-43](), [lmcache/v1/mp_coordinator/observability.py:63-88](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]()

---

## 11.2 Event Bus and Tracing

The asynchronous `EventBus` delivers typed `Event` objects from core components like `L1Manager` and `StorageManager` to subscribers that handle logging and OpenTelemetry trace generation [docs/design/v1/mp_observability/METRICS.md:8-13](), [lmcache/v1/mp_observability/event_bus.py](). Traces capture end-to-end request latency profiles and transfer timelines.

For detailed event models, log subscribers, and trace CLI workflows, see [Event Bus and Tracing](#11.2).

Sources: [lmcache/v1/mp_observability/event_bus.py:1-50](), [docs/design/v1/mp_observability/METRICS.md:5-15]()

---

## 11.3 Profiling and Debugging Tools

LMCache includes specialized diagnostic tools such as `FlameProfiler`, the `lmcache tool flamegraph` command, memory garbage collection monitors, status viewers (`mp_status_viewer`), transfer channel benchmarks, and cache simulators to assist operators in diagnosing performance bottlenecks and memory behavior.

For detailed usage guidelines on debugging utilities, see [Profiling and Debugging Tools](#11.3).

Sources: [examples/observability/README.md:1-40]()

---

### Observability Component Mapping Diagram

```mermaid
graph LR
    subgraph "System Names"
        CoordMetrics["Coordinator Metrics"]
        ServerMetrics["Server Metrics"]
        Tracing["Tracing Subsystem"]
    end

    subgraph "Code Entities"
        init_coordinator_metrics["lmcache.v1.mp_coordinator.observability.init_coordinator_metrics"]
        KeyDirectory["lmcache.v1.mp_coordinator.views.key_directory.KeyDirectory"]
        EventBus["lmcache.v1.mp_observability.event_bus.EventBus"]
        MetricsApi["lmcache.v1.multiprocess.http_apis.common.metrics_api.get_metrics"]
    end

    KeyDirectory --> init_coordinator_metrics
    init_coordinator_metrics --> CoordMetrics
    EventBus --> ServerMetrics
    EventBus --> Tracing
    MetricsApi --> ServerMetrics
```
Sources: [lmcache/v1/mp_coordinator/observability.py:66-88](), [lmcache/v1/mp_coordinator/views/key_directory.py:47-51](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]()

---

# Page: Metrics and Telemetry

# Metrics and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/v1/common/metrics/formatter.py](lmcache/v1/common/metrics/formatter.py)
- [lmcache/v1/common/metrics/handler.py](lmcache/v1/common/metrics/handler.py)
- [lmcache/v1/common/metrics/metrics.py](lmcache/v1/common/metrics/metrics.py)
- [lmcache/v1/common/metrics/section.py](lmcache/v1/common/metrics/section.py)

</details>



This page details the core metrics, statistics collection, telemetry, and observability infrastructure in LMCache. The system operates across multiple decoupled layers: structured hierarchical metrics and reporting (`lmcache/v1/common/metrics/`), synchronous statistics tracking for single-process engines via `LMCStatsMonitor`, an asynchronous event-driven observability stack based on an `EventBus` and OpenTelemetry for multi-process (MP) servers and the MP coordinator, alongside anonymous usage telemetry.

---

## 1. Overview and Core Architecture

LMCache's observability stack handles operational metrics, formatting, and tracing through decoupled layers:
1. **Common Hierarchical Metrics & Formatters**: Structured metric grouping, tables, and renderers via `Metrics` (`[lmcache/v1/common/metrics/metrics.py:32-180]()`), `Section` (`[lmcache/v1/common/metrics/section.py:8-76]()`), `MetricsHandler` (`[lmcache/v1/common/metrics/handler.py:24-38]()`), and `MetricsFormatter` (`[lmcache/v1/common/metrics/formatter.py:18-31]()`).
2. **Single-Process Engine Mode**: Collects synchronous statistics via `LMCStatsMonitor` (`[lmcache/observability.py:249-838]()`) and exposes them via `PrometheusLogger` (`[lmcache/observability.py:850-1283]()`).
3. **Multi-Process (MP) Mode & Coordinator**: Decouples metric producers from subscribers using an asynchronous `EventBus` (`[lmcache/v1/mp_observability/event_bus.py]()`) and integrates OpenTelemetry (OTel) SDK providers (`[lmcache/v1/mp_observability/otel_init.py:48-132]()`).

Title: "Single-Process and Common Metrics Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MetricsCollector["Hierarchical Metrics Collector"]
        SingleProcessMonitor["Single-Process Stats Monitor"]
        PrometheusExposition["Prometheus Metrics Logger"]
    end
    
    subgraph "CodeEntitySpace"
        MetricsClass["Metrics<br/>[lmcache/v1/common/metrics/metrics.py:32-181]"]
        SectionClass["Section<br/>[lmcache/v1/common/metrics/section.py:8-76]"]
        LMCStatsMonitorClass["LMCStatsMonitor<br/>[lmcache/observability.py:249-838]"]
        PrometheusLoggerClass["PrometheusLogger<br/>[lmcache/observability.py:850-1283]"]
    end
    
    MetricsCollector --> MetricsClass
    MetricsClass --> SectionClass
    SingleProcessMonitor --> LMCStatsMonitorClass
    PrometheusExposition --> PrometheusLoggerClass
```

Sources: `[lmcache/v1/common/metrics/metrics.py:32-181]`, `[lmcache/v1/common/metrics/section.py:8-76]`, `[lmcache/observability.py:249-1283]`

---

## 2. Hierarchical Metrics Collection and Formatting Framework

LMCache provides a structured metrics collection engine in `lmcache/v1/common/metrics/` that separates metric aggregation from formatting and output emission.

### Metrics Collector and Sections
- **`Metrics`**: The core collector class (`[lmcache/v1/common/metrics/metrics.py:32-180]()`) supporting named sections (`add_section`), list groups (`add_list_section`), tabular datasets (`add_table`), and top-level flat metrics (`add`).
- **`Section`**: Represents a named group of metrics or uniform table rows (`[lmcache/v1/common/metrics/section.py:8-76]()`), supporting `add()`, `set_columns()`, and `add_row()`.

### Handlers and Formatters
- **`MetricsFormatter`**: Abstract base class (`[lmcache/v1/common/metrics/formatter.py:18-31]()`) implemented by formatters like `TerminalFormatter` (`[lmcache/v1/common/metrics/formatter.py:161-208]()`) and `JsonFormatter` to render metrics into human-readable tables or JSON strings.
- **`MetricsHandler`**: Abstract dispatcher (`[lmcache/v1/common/metrics/handler.py:24-38]()`) subclassed by `StreamHandler` (`[lmcache/v1/common/metrics/handler.py:40-67]()`) and `FileHandler` (`[lmcache/v1/common/metrics/handler.py:68-94]()`) to direct formatted output to streams or files.

Title: "Common Metrics Framework Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Collector["Metrics Collector"]
        Renderer["Metrics Formatter"]
        Emitter["Metrics Handler"]
    end

    subgraph "CodeEntitySpace"
        MetricsClass["Metrics<br/>[lmcache/v1/common/metrics/metrics.py:32-181]"]
        SectionClass["Section<br/>[lmcache/v1/common/metrics/section.py:8-76]"]
        FormatterClass["MetricsFormatter<br/>[lmcache/v1/common/metrics/formatter.py:18-31]"]
        TerminalFormatterClass["TerminalFormatter<br/>[lmcache/v1/common/metrics/formatter.py:161-208]"]
        HandlerClass["MetricsHandler<br/>[lmcache/v1/common/metrics/handler.py:24-38]"]
        StreamHandlerClass["StreamHandler<br/>[lmcache/v1/common/metrics/handler.py:40-67]"]
        FileHandlerClass["FileHandler<br/>[lmcache/v1/common/metrics/handler.py:68-95]"]
    end

    Collector --> MetricsClass
    MetricsClass --> SectionClass
    Renderer --> FormatterClass
    FormatterClass --> TerminalFormatterClass
    Emitter --> HandlerClass
    HandlerClass --> StreamHandlerClass
    HandlerClass --> FileHandlerClass
```

Sources: `[lmcache/v1/common/metrics/metrics.py:32-181]`, `[lmcache/v1/common/metrics/section.py:8-76]`, `[lmcache/v1/common/metrics/formatter.py:18-208]`, `[lmcache/v1/common/metrics/handler.py:24-95]`

---

## 3. Prometheus Logger and Grafana Dashboards

### PrometheusLogger Integration
`PrometheusLogger` translates internal statistics into native Prometheus constructs (counters, gauges, histograms) (`[lmcache/observability.py:850-1283]()`), exposing counters like `lmcache_num_retrieve_requests` (`[lmcache/observability.py:886]()`) and gauges like `lmcache_retrieve_hit_rate` (`[lmcache/observability.py:919]()`).

### Grafana Dashboards
LMCache ships with pre-provisioned Grafana dashboard JSON files (`[examples/observability/grafana/provisioning/dashboards/lmcache.json:1-3155]()`) visualizing allocation failures, read/write throughput, and eviction loops.

Sources: `[lmcache/observability.py:850-1283]`, `[examples/observability/grafana/provisioning/dashboards/lmcache.json:1-3155]`

---

## 4. Multi-Process Mode Observability and OpenTelemetry

### EventBus Architecture and Configuration
In multi-process mode, LMCache implements an asynchronous observability stack powered by an `EventBus` (`[docs/design/v1/mp_observability/METRICS.md:5-15]()`):
- **Producers** (`L1Manager`, `StorageManager`, `MPCacheServer`) publish `Event` objects.
- **Subscribers** (e.g., `L1MetricsSubscriber`, `L2MetricsSubscriber`, `L0L1ThroughputSubscriber`) update OTel counters and histograms (`[lmcache/v1/mp_observability/subscribers/metrics/l0_l1_throughput.py:42-70]()`).
- **Configuration**: Managed via `ObservabilityConfig` (`[lmcache/v1/mp_observability/config.py:28-110]()`), which parses CLI arguments via `add_observability_args` (`[lmcache/v1/mp_observability/config.py:115-196]()`).

Sources: `[docs/design/v1/mp_observability/METRICS.md:1-115]`, `[lmcache/v1/mp_observability/config.py:28-196]`, `[lmcache/v1/mp_observability/event.py:1-158]`

### OpenTelemetry Initialization
`init_otel_metrics` and `init_otel_tracing` (`[lmcache/v1/mp_observability/otel_init.py:48-185]()`) configure OTel providers supporting OTLP push mode (`[lmcache/v1/mp_observability/otel_init.py:81-101]()`), Prometheus pull mode (`[lmcache/v1/mp_observability/otel_init.py:102-131]()`), and gRPC runtime metrics via `init_grpc_otel_metrics` (`[lmcache/v1/mp_observability/otel_init.py:133-182]()`).

Sources: `[lmcache/v1/mp_observability/otel_init.py:48-185]`

### MP Coordinator Observability
The MP coordinator monitors ingestion stages, background task loops, and event loops (`[lmcache/v1/mp_coordinator/observability.py:66-121]()`, `[lmcache/v1/mp_coordinator/background_loops.py:56-166]()`, `[lmcache/v1/mp_coordinator/ingest/event_gate.py:143-170]()`).

Sources: `[lmcache/v1/mp_coordinator/observability.py:66-121]`, `[lmcache/v1/mp_coordinator/background_loops.py:56-166]`, `[lmcache/v1/mp_coordinator/ingest/event_gate.py:143-170]`

### Code Entity Bridge: Multi-Process Observability

Title: "Multi-Process Observability Code Entity Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EventDispatcher["Multi-Process Event Dispatcher (EventBus)"]
        TelemetryConfig["Observability Configuration (ObservabilityConfig)"]
        TracingSubscribers["Tracing Subscribers (MPServerTracingSubscriber, BlendTracingSubscriber)"]
        MetricsSubscribers["Metrics Subscribers (L1MetricsSubscriber, L2MetricsSubscriber, LookupMetricsSubscriber, L0L1ThroughputSubscriber)"]
    end

    subgraph "CodeEntitySpace_MP"
        Config["ObservabilityConfig<br/>[lmcache/v1/mp_observability/config.py:28-110]"]
        Bus["EventBus<br/>[lmcache/v1/mp_observability/event_bus.py]"]
        EventTypeEnum["EventType Enum<br/>[lmcache/v1/mp_observability/event.py:15-158]"]
        MPServerTracingSub["MPServerTracingSubscriber<br/>[lmcache/v1/mp_observability/subscribers/tracing/mp_server.py:39-47]"]
        BlendTracingSub["BlendTracingSubscriber<br/>[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-61]"]
        L1MetricsSub["L1MetricsSubscriber<br/>[lmcache/v1/mp_observability/subscribers/metrics/l1.py]"]
        L2MetricsSub["L2MetricsSubscriber<br/>[lmcache/v1/mp_observability/subscribers/metrics/l2.py]"]
        LookupMetricsSub["LookupMetricsSubscriber<br/>[lmcache/v1/mp_observability/subscribers/metrics/lookup.py]"]
        L0L1ThroughputSub["L0L1ThroughputSubscriber<br/>[lmcache/v1/mp_observability/subscribers/metrics/l0_l1_throughput.py:42-70]"]
        OtelInit["init_otel_metrics<br/>[lmcache/v1/mp_observability/otel_init.py:48-132]"]
    end

    TelemetryConfig --> Config
    EventDispatcher --> Bus
    Bus -- "Publishes" --> EventTypeEnum
    EventTypeEnum -- "Subscribed by" --> TracingSubscribers
    EventTypeEnum -- "Subscribed by" --> MetricsSubscribers
    TracingSubscribers --> MPServerTracingSub
    TracingSubscribers --> BlendTracingSub
    MetricsSubscribers --> L1MetricsSub
    MetricsSubscribers --> L2MetricsSub
    MetricsSubscribers --> LookupMetricsSub
    MetricsSubscribers --> L0L1ThroughputSub
    OtelInit -- "Configures" --> OtelCollector["OpenTelemetry Collector / Prometheus Endpoint"]
    MPServerTracingSub -- "Emits Spans to" --> OtelCollector
    BlendTracingSub -- "Emits Spans to" --> OtelCollector
    L1MetricsSub -- "Emits Metrics to" --> OtelCollector
    L2MetricsSub -- "Emits Metrics to" --> OtelCollector
    LookupMetricsSub -- "Emits Metrics to" --> OtelCollector
    L0L1ThroughputSub -- "Emits Metrics to" --> OtelCollector
```

Sources:
- `[lmcache/v1/mp_observability/config.py:28-110]`
- `[lmcache/v1/mp_observability/event.py:15-158]`
- `[lmcache/v1/mp_observability/otel_init.py:48-132]`
- `[lmcache/v1/mp_observability/subscribers/metrics/l0_l1_throughput.py:42-70]`
- `[lmcache/v1/mp_observability/subscribers/tracing/mp_server.py:39-47]`
- `[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-61]`

---

## 5. Anonymous Usage Telemetry

LMCache includes an anonymous usage telemetry package that collects environment diagnostics and engine settings (`[lmcache/usage_telemetry/messages.py:1-214]()`). 
- **Core Messages**: `UsageMessage` (`[lmcache/usage_telemetry/messages.py:63-73]()`), `EnvMessage` (`[lmcache/usage_telemetry/messages.py:75-94]()`), and `MPServerMessage` (`[lmcache/usage_telemetry/messages.py:96-194]()`).
- **Execution Flow**: Managed via `UsageContextBase` (`[lmcache/usage_telemetry/base.py:38-94]()`) and `UsageMessageSender` (`[lmcache/usage_telemetry/transport.py]()`), wrapped with safety error swallowers to ensure telemetry failures never disrupt serving paths.

Sources: `[lmcache/usage_telemetry/messages.py:1-214]`, `[lmcache/usage_telemetry/base.py:38-95]`, `[lmcache/usage_telemetry/transport.py]()`

---

# Page: Event Bus and Tracing

# Event Bus and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmcache/cli/commands/trace/_driver.py](lmcache/cli/commands/trace/_driver.py)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/cli/commands/trace/test_driver.py](tests/cli/commands/trace/test_driver.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



## Purpose and Scope

The Event Bus and Tracing subsystem in LMCache provides a high-throughput, thread-safe observability, tracing, and event-publishing framework across multiprocess (MP) servers, storage tiers, and serving engines. This subsystem covers:

1.  **EventManager (Async Operation Tracking):** Centralized lifecycle tracking of asynchronous KV storage operations (loads, prefetches) within the distributed storage manager `[lmcache/v1/storage_backend/storage_manager.py:288-309]()`.
2.  **MP Observability EventBus and EventType Model:** A pub/sub event-dispatch engine controlled by `EventBusConfig`, decoupling producers from consumers via a thread-safe deque, drain thread, tail-drop backpressure, and CUDA host-function stream callbacks `[lmcache/v1/mp_observability/event_bus.py:47-191]()`, `[lmcache/v1/mp_observability/event.py:15-125]()`.
3.  **KV Cache Event Publishing (`KVEventModule`):** The serialization and CPU residency tracking of chunk-level KV cache events (`KVEventModule`, `CommittedKVResidency`) for fleet coordination and client notifications `[lmcache/v1/multiprocess/modules/kv_events.py:57-189]()`.
4.  **OpenTelemetry Tracing Subscribers:** Translating LMCache internal events into hierarchical OTel trace spans (`MPServerTracingSubscriber`, `BlendTracingSubscriber`), incorporating per-request root span deferral protocols `[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-140]()`.
5.  **Trace Recording, Replay, and the `lmcache trace` CLI:** Capturing operational streams into binary trace files using `@enable_tracing` decorators and executing offline inspection or deterministic replay via the `lmcache trace` CLI `[docs/design/v1/mp_observability/trace.md:1-80]()`, `[lmcache/v1/mp_observability/config.py:92-97]()`.

Sources: `[lmcache/v1/storage_backend/storage_manager.py:288-309]()`, `[lmcache/v1/mp_observability/event_bus.py:47-191]()`, `[lmcache/v1/mp_observability/event.py:15-125]()`, `[lmcache/v1/multiprocess/modules/kv_events.py:57-189]()`, `[docs/design/v1/mp_observability/trace.md:1-80]()`

---

## EventManager System (Async Tracking)

The core `EventManager` orchestrates tracking of asynchronous I/O and cache operations within `StorageManager` to achieve fine-grained status coordination.

### Key Concepts

| Symbol | Description | Location |
| :----- | :---------- | :------- |
| `EventManager` | Registry tracking async operation states | `lmcache.v1.storage_backend.storage_manager` `[lmcache/v1/storage_backend/storage_manager.py:288-309]()` |
| `Event` | Represents an async activity instance | `lmcache.v1.storage_backend.storage_manager` `[lmcache/v1/storage_backend/storage_manager.py:288-309]()` |
| `EventStatus` | Enum: `ONGOING`, `DONE`, `NOT_FOUND` | `lmcache.v1.storage_backend.storage_manager` `[lmcache/v1/storage_backend/storage_manager.py:288-309]()` |
| `EventType` | Operation phases (e.g., `LOADING`) | `lmcache.v1.storage_backend.storage_manager` `[lmcache/v1/storage_backend/storage_manager.py:288-309]()` |

### Event State Lifecycle

Async operations such as prefetches and loads start with event creation, transition through in-flight (`ONGOING`), and terminate at `DONE` or `NOT_FOUND`.

Title: "EventManager Lifecycle State Machine"
```mermaid
stateDiagram-v2
    direction LR
    state "EventManager" as EM
    [*] --> S1: "create_event(LOADING, id)"
    S1 --> ONGOING
    ONGOING --> S2: "update_event_status(..., DONE)"
    ONGOING --> S3: "update_event_status(..., NOT_FOUND)"
    S2 --> S4: "remove_event(...)"
    S4 --> [*]
    S3 --> [*]
```

**Diagram: Event Status State Machine**

Sources: `[lmcache/v1/storage_backend/storage_manager.py:288-309]()`, `[lmcache/v1/storage_backend/storage_manager.py:560-629]()`

---

## Multiprocess Observability EventBus and EventType Model

The `EventBus` subsystem provides an in-process pub/sub queue that asynchronously dispatches observability events produced by core modules to subscribers, including OTel metrics and tracing exporters `[lmcache/v1/mp_observability/event_bus.py:47-116]()`.

### Architecture and Key Components

-   **`EventBusConfig`:** Controls whether the bus is enabled and sets the maximum queue size (default 10,000) `[lmcache/v1/mp_observability/config.py:35-40]()`.
-   **`Event`:** Immutable data objects encapsulating an `EventType`, timestamps, session ID, and metadata dictionary `[lmcache/v1/mp_observability/event.py:15-125]()`.
-   **`EventSubscriber`:** Abstract base class for components subscribing to specific event types `[lmcache/v1/mp_observability/event_bus.py:68-93]()`.
-   **Drain Thread (`EventBus._run`):** A dedicated thread that pops items from an internal `collections.deque` and invokes subscriber callbacks `[lmcache/v1/mp_observability/event_bus.py:100-116]()`.
-   **Tail-Drop Backpressure:** Silently drops new events if the queue is full to prevent memory leaks and thread blocking `[lmcache/v1/mp_observability/event_bus.py:54-56]()`.
-   **CUDA Stream Host Functions (`EventBus.publish_on_stream`):** Leverages `cudaLaunchHostFunc` to dispatch events directly from GPU streams without GIL or CUDA driver deadlocks `[lmcache/v1/mp_observability/event_bus.py:184-191]()`.

Title: "EventBus Pub-Sub Code Entity Flow"
```mermaid
graph TD
    subgraph "Producers [lmcache/v1/mp_observability]"
        L1Manager["BaseL1Manager"]
        StorageManager["StorageManager"]
        MPCacheServer["MPCacheServer"]
    end

    subgraph "EventBus Core [lmcache/v1/mp_observability/event_bus.py]"
        publish["EventBus.publish()"]
        publish_on_stream["EventBus.publish_on_stream()"]
        deque["collections.deque"]
        drain["EventBus._run()"]
    end

    subgraph "Subscribers [EventSubscriber]"
        L1Metrics["L1MetricsSubscriber"]
        MPTracing["MPServerTracingSubscriber"]
        BlendTracing["BlendTracingSubscriber"]
    end

    L1Manager -->|publish(Event)| publish
    StorageManager -->|publish(Event)| publish
    MPCacheServer -->|publish_on_stream()| publish_on_stream
    publish_on_stream -->|CUDA Host Callback| publish
    publish -->|append| deque
    deque -->|popleft| drain
    drain -->|callback(event)| L1Metrics
    drain -->|callback(event)| MPTracing
    drain -->|callback(event)| BlendTracing
```

**Diagram: EventBus Code Entity Flow**

Sources: `[lmcache/v1/mp_observability/event_bus.py:47-191]()`, `[lmcache/v1/mp_observability/event.py:15-125]()`, `[docs/design/v1/mp_observability/METRICS.md:5-15]()`

---

## KV Cache Event Publishing and Committed Residency (`KVEventModule`)

The `KVEventModule` (`lmcache/v1/multiprocess/modules/kv_events.py`) manages CPU event records, token bindings, and worker subscriptions for chunk-level KV cache residency `[lmcache/v1/multiprocess/modules/kv_events.py:126-189]()`.

### Committed KV Residency (`CommittedKVResidency`)

`CommittedKVResidency` projects committed L1 copies onto complete chunks. A chunk is considered resident and announced via events only when every required `(kv_rank, object_group_id)` has a committed, readable L1 copy `[lmcache/v1/multiprocess/modules/kv_events.py:57-124]()`.
-   **`commit(key, l1_tag)`:** Records a completed readable L1 copy. Duplicate notifications are idempotent `[lmcache/v1/multiprocess/modules/kv_events.py:72-80]()`.
-   **`evict(key, l1_tag)`:** Forgets an L1 copy, removing owner state when the final copy is evicted `[lmcache/v1/multiprocess/modules/kv_events.py:81-93]()`.
-   **`is_committed(key)`:** Validates that all ranks and group requirements are fully satisfied across registered geometry `[lmcache/v1/multiprocess/modules/kv_events.py:94-120]()`.

Sources: `[lmcache/v1/multiprocess/modules/kv_events.py:57-189]()`, `[docs/design/v1/multiprocess/modules/kv_events.md:1-52]()`

---

## OpenTelemetry Tracing Subscribers and Root Spans

LMCache translates internal events into standardized OpenTelemetry spans for hierarchical tracing.

### Key Subscribers and Behavior

-   **`MPServerTracingSubscriber`:** Listens for high-level MP request events (`store`, `retrieve`), opening request root spans and nesting child spans for storage operations `[docs/source/mp/observability/README.md:102-108]()`.
-   **`BlendTracingSubscriber`:** Manages Cache Blending (CB) trace sessions, creating a root span (`"cb.request"`) and nested child spans for lookup, retrieve, scatter, and sub-legs `[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-140]()`.
-   **Root Span Deferral Protocol:** Root spans open eagerly on `CB_REQUEST_START` but are held open in memory until pending asynchronous GPU callbacks (`CB_RETRIEVE_END`) decrement pending ref counts to zero `[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-124]()`.

Sources: `[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-140]()`, `[docs/source/mp/observability/README.md:102-108]()`

---

## Metrics and Hit-Rate Attribution Subscribers

Observability subscribers aggregate high-frequency event streams into Prometheus-compatible metrics `[docs/design/v1/mp_observability/METRICS.md:1-15]()`.

### Key Metric Subscribers

-   **`L1MetricsSubscriber` / `L2MetricsSubscriber`:** Tracks L1/L2 read, write, and eviction counters driven by `L1_READ_FINISHED`, `L1_WRITE_FINISHED`, and related events `[docs/design/v1/mp_observability/METRICS.md:77-127]()`, `[lmcache/v1/mp_observability/subscribers/metrics/__init__.py:1-70]()`.
-   **`BlendMetricsSubscriber`:** Maintains OTel counters and duration histograms for cache blending operations across fingerprint matching, prefix lookup, coordinator match, and sparse prefetch `[lmcache/v1/mp_observability/subscribers/metrics/__init__.py:1-70]()`.
-   **`ExtraStatsLoggingSubscriber`:** Periodically logs per-GPU store/retrieve throughput, token counts, and L1 memory utilization `[docs/source/mp/observability/README.md:71-73]()`.

Sources: `[docs/design/v1/mp_observability/METRICS.md:77-127]`, `[lmcache/v1/mp_observability/subscribers/metrics/__init__.py:1-70]()`, `[docs/source/mp/observability/README.md:71-73]()`

---

## Trace Recording, Replay, and the `lmcache trace` CLI

Trace capture records LMCache operational streams into binary `.lct` files for offline inspection and deterministic replay.

### Trace Capture and Replay Pipeline

1.  **Decorator (`@enable_tracing`):** Intercepts API calls, emitting a unified `TRACE_CALL` event containing method qualifiers and call arguments `[docs/design/v1/mp_observability/trace.md:86-115]()`.
2.  **Recorder (`TraceRecorder`):** Encodes event arguments via codecs and streams binary records to disk `[docs/design/v1/mp_observability/trace.md:72-80]()`.
3.  **Replay Driver (`StorageReplayDriver`):** Reads binary trace files and replays operations adhering to recorded timings `[docs/design/v1/mp_observability/trace.md:1-15]()`.

Title: "Trace Capture and Replay Code Entity Pipeline"
```mermaid
graph TD
    subgraph "Execution & Capture"
        StorageManager["StorageManager.<method>"]
        EnableTracing["@enable_tracing() decorator"]
        EventBusPub["EventBus.publish(Event(TRACE_CALL))"]
    end

    subgraph "Recorder & Codecs"
        DrainThread["EventBus._run()"]
        StorageRecorder["TraceRecorder"]
        Codecs["codecs.encode_args()"]
    end

    subgraph "Storage & Replay"
        TraceFile["Trace File (.lct)"]
        TraceReader["TraceReader"]
        ReplayDriver["StorageReplayDriver"]
    end

    StorageManager --> EnableTracing
    EnableTracing -->|if gate enabled| EventBusPub
    EventBusPub --> DrainThread
    DrainThread --> StorageRecorder
    StorageRecorder --> Codecs
    Codecs --> TraceFile
    TraceFile --> TraceReader
    TraceReader --> ReplayDriver
```

**Diagram: Trace Capture and Replay Pipeline**

Sources: `[docs/design/v1/mp_observability/trace.md:1-80]()`, `[lmcache/v1/mp_observability/event.py:114-124]()`

### Trace Levels and CLI Commands

-   `--trace-level storage`: Captures public `StorageManager` API calls `[lmcache/v1/mp_observability/config.py:92-97]()`.
-   `--trace-level events`: Records cache-event streams emitted by servers `[lmcache/v1/mp_observability/config.py:92-97]()`.

Sources: `[lmcache/v1/mp_observability/config.py:92-97]()`, `[docs/design/v1/mp_observability/trace.md:1-46]()`

---

## OpenTelemetry SDK Initialization

The OpenTelemetry SDK is initialized via `ObservabilityConfig` at startup `[lmcache/v1/mp_observability/otel_init.py:69-75]()`.

### Export Modes

1.  **OTLP Push Mode:** Configured via `otlp_endpoint` (e.g., `http://localhost:4317`) to push metrics and traces to an OTel collector `[lmcache/v1/mp_observability/otel_init.py:107-131]()`.
2.  **Prometheus Pull Mode (Fallback):** Exposes metrics on port 9090 via `prometheus_client` when `otlp_endpoint` is `None` `[lmcache/v1/mp_observability/otel_init.py:132-163]()`.
3.  **gRPC Metrics:** Registered via `init_grpc_otel_metrics` to track gRPC Python telemetry `[lmcache/v1/mp_observability/otel_init.py:103-126]()`.

Sources: `[lmcache/v1/mp_observability/otel_init.py:51-163]()`, `[tests/v1/mp_observability/test_otel_init.py:116-116]()`

---

## References

- `[lmcache/v1/storage_backend/storage_manager.py:288-309]()`
- `[lmcache/v1/mp_observability/config.py:28-115]()`
- `[lmcache/v1/mp_observability/event_bus.py:47-191]()`
- `[lmcache/v1/mp_observability/event.py:15-158]()`
- `[lmcache/v1/multiprocess/modules/kv_events.py:57-189]()`
- `[docs/design/v1/mp_observability/METRICS.md:1-115]()`
- `[docs/design/v1/mp_observability/EVENTS.md:1-139]()`
- `[docs/design/v1/multiprocess/modules/kv_events.md:1-52]()`
- `[lmcache/v1/mp_observability/otel_init.py:69-177]()`
- `[lmcache/v1/mp_observability/subscribers/tracing/cb_server.py:51-140]()`
- `[docs/design/v1/mp_observability/trace.md:1-162]()`
- `[docs/source/mp/observability/README.md:1-108]()`

---

# Page: Profiling and Debugging Tools

# Profiling and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/cli/framework-and-metrics.md](docs/design/cli/framework-and-metrics.md)
- [docs/design/v1/distributed/transfer_channel/overall.md](docs/design/v1/distributed/transfer_channel/overall.md)
- [docs/source/mp/sdk.rst](docs/source/mp/sdk.rst)
- [lmcache/cli/commands/base.py](lmcache/cli/commands/base.py)
- [lmcache/cli/commands/describe.py](lmcache/cli/commands/describe.py)
- [lmcache/cli/commands/query/_coordinator.py](lmcache/cli/commands/query/_coordinator.py)
- [lmcache/cli/commands/trace/replay_command.py](lmcache/cli/commands/trace/replay_command.py)
- [lmcache/cli/commands/trace/replay_events_command.py](lmcache/cli/commands/trace/replay_events_command.py)
- [lmcache/cli/metrics/__init__.py](lmcache/cli/metrics/__init__.py)
- [lmcache/sdk/batch.py](lmcache/sdk/batch.py)
- [lmcache/tools/cache_simulator/trace_analyze.py](lmcache/tools/cache_simulator/trace_analyze.py)
- [lmcache/tools/transfer_channel_benchmark/README.md](lmcache/tools/transfer_channel_benchmark/README.md)
- [lmcache/tools/transfer_channel_benchmark/benchmark.py](lmcache/tools/transfer_channel_benchmark/benchmark.py)
- [lmcache/tools/transfer_channel_benchmark/config.py](lmcache/tools/transfer_channel_benchmark/config.py)
- [lmcache/v1/common/metrics/__init__.py](lmcache/v1/common/metrics/__init__.py)
- [tests/tools/test_transfer_channel_benchmark.py](tests/tools/test_transfer_channel_benchmark.py)

</details>



This page details the profiling, simulation, benchmarking, trace replay, and diagnostic utilities bundled with LMCache. These tools allow developers and operators to analyze runtime bottlenecks, predict token cache hit rates under production workloads, measure peer-to-peer memory transfer throughput, replay execution traces against storage backends, and monitor multi-process (MP) server health.

---

## 1. FlameGraph Profiler and `lmcache tool flamegraph`

The `lmcache tool flamegraph` subcommand provides a unified interface over widely adopted performance profilers (`py-spy`, Linux `perf`, and `bcc`), generating SVG flame graphs for running processes `[docs/source/cli/tool.rst:111-130]()`. The underlying logic is implemented in `lmcache/cli/profiling.py` and wrapped by `FlamegraphCommand` `[tests/cli/commands/tool/test_flamegraph.py:1-71]()`.

### Supported Profiling Modes

The profiler supports six distinct recording modes tailored to different bottlenecks `[lmcache/cli/profiling.py:67-76]()`:
* **`gil`** (via `py-spy`): Samples only threads holding the Python Global Interpreter Lock (GIL), making lock contention immediately visible `[lmcache/cli/profiling.py:79-84]`, `[docs/source/cli/tool.rst:183-184]()`.
* **`wall`** (via `py-spy`): Captures wall-clock time across all threads, including blocked or IO-bound routines `[docs/source/cli/tool.rst:185]()`.
* **`on-cpu`** (via `perf`): Samples CPU execution at 99 Hz `[lmcache/cli/profiling.py:38]`, capturing both Python and native C++/Rust/CUDA frames when properly enabled `[docs/source/cli/tool.rst:187-190]()`.
* **`off-cpu`, `wakeup`, `offwake`** (via `bcc` eBPF tools like `offcputime-bpfcc`): Measures blocked time, wakeup latencies, and thread blocking paths `[lmcache/cli/profiling.py:84-87]()`.

### Python Frame Resolution and Trampolines
Because CPython calls do not naturally expose native stack frames to kernel profilers like `perf` or `bcc`, Python functions appear as `[unknown]` unless CPython's stack trampoline is activated via `PYTHONPERFSUPPORT=1` `[lmcache/cli/profiling.py:122-128]()`. The helper `_activate_python_frames` checks for CPython 3.12+ support (`sys.activate_stack_trampoline("perf")`) before initiating captures `[lmcache/cli/profiling.py:129-141]()`.

### Code-Entity Mapping Diagram: Flame Graph Toolchain

```mermaid
graph TD
    CLI["FlamegraphCommand"] --> Profiler["FlameProfiler"]
    Profiler --> ModeCheck["check_profiling_deps"]
    
    ModeCheck -->|py-spy modes: gil, wall| PySpy["External py-spy"]
    ModeCheck -->|perf mode: on-cpu| Perf["External perf record"]
    ModeCheck -->|bcc modes: off-cpu, etc.| Bcc["External bcc bpfcc tools"]
    
    PySpy --> Render["SVG Output Generation"]
    Perf --> Trampoline["CPython Trampoline Map"]
    Trampoline --> Render
    Bcc --> Render
    
    subgraph "Natural Language & Code Space"
        CLI
        Profiler
        ModeCheck
    end
```
*Sources: `lmcache/cli/profiling.py:1-171()`, `tests/cli/commands/tool/test_flamegraph.py:1-72()`, `docs/source/cli/tool.rst:111-188()`*

---

## 2. Cache Simulator and Trace Analyzer (`lmcache tool cache-simulator`)

The cache simulator replays recorded LMCache lookup hashes and OpenTelemetry request traces through a simulated LRU cache to predict token cache hit rates without running actual model hardware `[lmcache/tools/cache_simulator/README.md:1-25]`, `[lmcache/tools/cache_simulator/trace_analyze.py:1-50]()`.

### Token Hit Rate Metric
The simulator tracks **token hit rate** rather than raw chunk hit rate `[lmcache/tools/cache_simulator/README.md:28-32]`:
$$\text{token\_hit\_rate} = \frac{\text{total\_hit\_tokens}}{\text{total\_tokens}}$$

Where:
* `total_tokens`: Sum of `seq_len` across all replayed requests, including tail tokens that do not fill a complete chunk `[lmcache/tools/cache_simulator/simulator.py:10-18]()`. Tail tokens are always considered a miss because LMCache only stores complete chunks `[lmcache/tools/cache_simulator/README.md:36]()`.
* `total_hit_tokens`: Tokens covered by a continuous hit prefix of cache-hit chunks at the start of each request, alongside non-prefix token ranges matched by CacheBlend mechanisms `[lmcache/tools/cache_simulator/trace_analyze.py:15-24]()`.

### Trace Records and Core Cache Implementations
* **`TraceRecord`**: Standardizes parsed input token IDs (`input_ids`), timestamps, request IDs, and model names from OpenTelemetry OTLP JSON logs or flat JSON lines `[lmcache/tools/cache_simulator/trace_analyze.py:55-81]()`.
* **`LRUCacheFast`**: An $O(1)$ implementation backed by a single `collections.OrderedDict` `[lmcache/tools/cache_simulator/lru_cache.py:23-41]()`. Optimized for fast capacity sweeps where rank queries are unnecessary `[lmcache/tools/cache_simulator/lru_cache.py:7-8]()`.
* **`LRUCache`**: An $O(\log n)$ implementation backed by a `dict` for lookups and a `sortedcontainers.SortedList` for rank and position queries (enabling MRU/LRU distance statistics) `[lmcache/tools/cache_simulator/lru_cache.py:7-13]`, `[74-90]()`.

### Code-Entity Mapping Diagram: Cache Simulator Architecture

```mermaid
graph TD
    CLI["cache_simulator CLI"] --> Loader["load_lookup_events"]
    Loader --> Parser["JSONL Lookup Logs / OTLP Traces"]
    
    Loader --> SimEngine["simulate / TraceAnalyzer"]
    
    SimEngine --> FastCache["LRUCacheFast OrderedDict"]
    SimEngine --> DetailedCache["LRUCache SortedList plus dict"]
    
    SimEngine --> Stats["Statistical Analysis & Multi-Panel PNG/JSON Output"]
    
    subgraph "Code Entity Space"
        FastCache
        DetailedCache
        SimEngine
        Loader
    end
```
*Sources: `lmcache/tools/cache_simulator/simulator.py:1-168()`, `lmcache/tools/cache_simulator/lru_cache.py:1-139()`, `lmcache/tools/cache_simulator/trace_analyze.py:1-150()`*

---

## 3. Transfer Channel Benchmark (`lmcache tool transfer-channel-benchmark`)

The `transfer-channel-benchmark` tool measures read and write throughput (GB/s) of peer-to-peer LMCache transfer channels (located under `lmcache/v1/distributed/transfer_channel/`) `[docs/source/cli/tool.rst:58-65]`, `[docs/design/v1/distributed/transfer_channel/overall.md:1-25]()`. 

### Two-Process Execution Model
The benchmark runs across two independent processes to accurately simulate network and memory bus behavior `[docs/source/cli/tool.rst:66-70]`:
1. **Server Role**: Allocates source buffers through the production `L1MemoryManager`, registers an object catalog, and exposes a `TransferChannelServer` for handshake coordination `[docs/source/cli/tool.rst:63-66]`, `[docs/design/v1/distributed/transfer_channel/overall.md:32-40]`.
2. **Client Role**: Connects to the server URL via `TransferChannelClient`, issues batched read/write requests (`submit_read`, `submit_write`) for a subset of objects using the selected transfer channel type (default: `nixl`), and measures aggregate throughput `[docs/source/cli/tool.rst:67-80]`, `[docs/design/v1/distributed/transfer_channel/overall.md:42-50]()`.

```bash
# Terminal 1: Server Process
lmcache tool transfer-channel-benchmark --role server \
    --url 127.0.0.1:7600 --buffer-size 8GB --object-size 10MB

# Terminal 2: Client Process
lmcache tool transfer-channel-benchmark --role client \
    --url 127.0.0.1:7600 --object-size 10MB --num-objects 100 --iters 5
```
*Sources: `docs/source/cli/tool.rst:58-110()`, `docs/design/v1/distributed/transfer_channel/overall.md:1-131()`*

---

## 4. Status Viewer, Trace Replay, and GC Monitors

To inspect multi-process cache servers and debug storage behavior under live or recorded execution, LMCache provides status inspection helpers, trace replay drivers, and telemetry monitors:

* **`mp_status_viewer`**: Connects to the LMCache multiprocess server frontend (`lmcache/v1/multiprocess`) to query active sessions, worker liveness status, memory tier occupancy, and quota allocations.
* **`lmcache trace replay` (`StorageReplayDriver`)**: Replays recorded binary `.lct` trace files against a fresh `StorageManager` instance to validate storage tiers, measure operation latencies, and export JSONL event streams or aggregated summaries `[lmcache/cli/commands/trace/replay_command.py:1-195]()`.
* **`lmcache trace replay-events` (`EventsTrace` / `CoordinatorTarget`)**: Merges and replays server-level `.lct` cache events traces into a coordinator instance, pacing ingestion to evaluate global directory behavior and cache event synchronization `[lmcache/cli/commands/trace/replay_events_command.py:1-157]()`.
* **GC Monitors**: Internal tracking utilities that monitor Python garbage collection pauses and object reference cycles within high-throughput IPC and tensor transfer paths `[lmcache/cli/profiling.py:1-18]()`.

*Sources: `lmcache/cli/commands/trace/replay_command.py:1-195()`, `lmcache/cli/commands/trace/replay_events_command.py:1-158()`, `docs/source/cli/tool.rst:1-15()`, `lmcache/cli/profiling.py:1-18()`*

---

# Page: SDK and Programmatic APIs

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

# Page: KV Cache SDK

# KV Cache SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/sdk/context.md](docs/design/sdk/context.md)
- [examples/token_dropping/snapkv_token_dropping.ipynb](examples/token_dropping/snapkv_token_dropping.ipynb)
- [lmcache/integration/vllm/experimental/dispatcher.py](lmcache/integration/vllm/experimental/dispatcher.py)
- [lmcache/sdk/cache_kind.py](lmcache/sdk/cache_kind.py)
- [lmcache/sdk/context.py](lmcache/sdk/context.py)
- [lmcache/sdk/qringbuffer.py](lmcache/sdk/qringbuffer.py)
- [lmcache/sdk/wrapper/__init__.py](lmcache/sdk/wrapper/__init__.py)
- [lmcache/sdk/wrapper/ring_mapping.py](lmcache/sdk/wrapper/ring_mapping.py)
- [lmcache/sdk/wrapper/ring_transfer.py](lmcache/sdk/wrapper/ring_transfer.py)
- [lmcache/v1/multiprocess/custom_types.py](lmcache/v1/multiprocess/custom_types.py)
- [lmcache/v1/multiprocess/plugin_modules/qstore.py](lmcache/v1/multiprocess/plugin_modules/qstore.py)
- [lmcache/v1/multiprocess/transport/base.py](lmcache/v1/multiprocess/transport/base.py)
- [tests/sdk/test_qring_for_qkv.py](tests/sdk/test_qring_for_qkv.py)
- [tests/v1/multiprocess/test_engine_driven_transfer.py](tests/v1/multiprocess/test_engine_driven_transfer.py)

</details>



## Purpose and Scope

The LMCache KV Cache SDK (`lmcache/sdk`) provides a programmatic Python interface for interacting with an LMCache multiprocess (MP) server or standalone cache cluster outside of a standard LLM serving engine (such as vLLM or SGLang). It abstracts away low-level ZeroMQ / gRPC transport, shared memory IPC, token hashing, and cache identity tagging.

The primary components exposed by the SDK include:
- `LMCacheSDKContext` (`[lmcache/sdk/context.py:45-142]()`): Manages server connectivity, metadata discovery (`/config`, `/status`), and direct `retrieve`/`store` operations.
- `LMCacheSDKCacheKind` (`[lmcache/sdk/cache_kind.py:1-50]()`): Enumerates supported cache types (e.g., standard KV cache vs. Q/attention query cache).
- `RingMapping` (`[lmcache/sdk/wrapper/ring_mapping.py:103-154]()`) and `RingSDKTransferWrapper` (`[lmcache/sdk/wrapper/ring_transfer.py:68-106]()`): Handle device IPC, Q-ring block reservation, and ring piece transfer routines.
- `QRingBuffer` (`[lmcache/sdk/qringbuffer.py:74-122]()`): Provides a paged ring buffer for caching query tensors (`Q`) using the same block layout machinery as KV caches.

Sources: `[lmcache/sdk/context.py:45-142]()`, `[lmcache/sdk/cache_kind.py:1-50]()`, `[lmcache/sdk/wrapper/ring_mapping.py:103-154]()`, `[lmcache/sdk/wrapper/ring_transfer.py:68-106]()`, `[lmcache/sdk/qringbuffer.py:74-122]()`

---

## Core SDK Context and Cache Kinds

The `LMCacheSDKContext` class acts as the primary gateway for moving KV or query tensors into and out of an LMCache server. Upon initialization, it queries the server's HTTP endpoints (`/config` and `/status`) to retrieve chunk sizes, shared memory pool names (`shm_name`), and registered model layout descriptions.

```
Title: "SDK Context Initialization and Server Integration"
graph TD
    subgraph "User Space Code"
        A["LMCacheSDKContext[lmcache/sdk/context.py:45]"]
    end
    subgraph "HTTP Frontend / Server"
        B["GET_/config[lmcache/sdk/context.py:97]"]
        C["GET_/status[lmcache/sdk/context.py:113]"]
    end
    subgraph "Transport & IPC"
        D["RequestClientFactory.create[lmcache/sdk/context.py:86]"]
        E["RequestClient[lmcache/v1/multiprocess/transport/base.py:46]"]
    end

    A -->|"Fetch MP Config"| B
    A -->|"Fetch Cache Meta"| C
    A -->|"Initialize Transport"| D
    D --> E
```
Sources: `[lmcache/sdk/context.py:58-131]()`, `[lmcache/sdk/cache_kind.py:1-50]()`, `[lmcache/v1/multiprocess/transport/base.py:46-59]()`

### Cache Kinds and Model Naming

`LMCacheSDKCacheKind` distinguishes between standard Key-Value (`KV`) caches and Query (`Q`) caches. Each kind defines how model names are mapped to server-side keys via helper methods:
- `kind.server_model_name(model_name)`: Resolves the target model namespace (`[lmcache/sdk/cache_kind.py:1-50]()`).
- `kind.base_model_name(model_name)`: Strips internal suffixes (`[lmcache/sdk/cache_kind.py:1-50]()`).

When `register_caches()` (`[lmcache/sdk/context.py:164-191]`) is invoked, the SDK parses engine KV formats, dimensions, data types, and block sizes from the server's metadata configuration, enabling CPU-side tensor representation in HND (Head-Number-Dimension) order regardless of the backend engine layout.

Sources: `[lmcache/sdk/context.py:164-191]`, `[lmcache/sdk/cache_kind.py:1-50]()`

---

## Ring Buffers and Query Caching

`QRingBuffer` (`[lmcache/sdk/qringbuffer.py:74-122]()`) implements a fixed-size paged ring buffer for attention query tensors (`Q`). Because queries share the same paged geometry structure as KV caches, they leverage LMCache's existing transfer machinery.

```
Title: "Ring Buffer Code Entity Architecture"
graph TD
    subgraph "SDK Wrapper & Mapping"
        A["RingMapping[lmcache/sdk/wrapper/ring_mapping.py:103]"]
        B["RingSDKTransferWrapper[lmcache/sdk/wrapper/ring_transfer.py:68]"]
    end
    subgraph "Engine Ring Buffer"
        C["QRingBuffer[lmcache/sdk/qringbuffer.py:74]"]
    end
    subgraph "Server Module"
        D["QStorePluginModule[lmcache/v1/multiprocess/plugin_modules/qstore.py:2]"]
    end

    A -->|"connect/get_q_ring"| C
    B -->|"reserve/retrieve/store"| A
    C -->|"report_q_ring_state"| D
```
Sources: `[lmcache/sdk/qringbuffer.py:74-122]()`, `[lmcache/sdk/wrapper/ring_mapping.py:103-193]()`, `[lmcache/sdk/wrapper/ring_transfer.py:68-185]()`, `[lmcache/v1/multiprocess/plugin_modules/qstore.py:2-60]()`

### Core Classes and Methods
- `_QLayerStore` (`[lmcache/sdk/qringbuffer.py:43-57]()`): Tracks one request's query tensor store for the current forward step, recording `request_id`, chunk store operations (`op`), `ring_block_ids`, and `cache_salt`.
- `_QStepState` (`[lmcache/sdk/qringbuffer.py:59-71]()`): Maintains step-level plans mapping tokens to ring slot IDs.
- `QRingBuffer` Methods:
  - `allocate(n)` (`[lmcache/sdk/qringbuffer.py:132-152]()`): Reserves `n` blocks from the free block pool.
  - `free(block_ids)` (`[lmcache/sdk/qringbuffer.py:153-174]()`): Returns block IDs to the pool with validation checks.
  - `scatter(layer_index, query, ring_slots)` (`[lmcache/sdk/qringbuffer.py:175-189]()`): Scatters incoming query tensors into the ring buffer storage tensors at the specified layer.

Sources: `[lmcache/sdk/qringbuffer.py:43-189]()`

---

## Wrapper Utilities and Transfer Mechanics

The SDK wrapper subpackage (`lmcache/sdk/wrapper`) provides transport and memory mapping utilities that coordinate between the SDK process and the LLM inference worker.

- `RingMapping` (`[lmcache/sdk/wrapper/ring_mapping.py:103-154]()`): Manages the client-side mapping of the Q ring's IPC wrappers received from `get_q_ring` RPC calls. It handles process-wide transfer slot semaphores (`_transfer_slots`) to regulate concurrency and prevent bandwidth exhaustion (`[lmcache/sdk/wrapper/ring_mapping.py:119-141]()`).
- `check_ring_unchanged` (`[lmcache/sdk/wrapper/ring_mapping.py:48-68]()`): Validates that the inference engine did not allocate new ring blocks or re-register the ring during an active transfer window.
- `RingSDKTransferWrapper` (`[lmcache/sdk/wrapper/ring_transfer.py:68-106]()`): Implements `retrieve` (`[lmcache/sdk/wrapper/ring_transfer.py:117-172]`) and `store` (`[lmcache/sdk/wrapper/ring_transfer.py:173-185]`) routines over chunk-aligned token ranges by copying L1 memory objects into and out of reserved Q-ring pieces via device IPC.

Sources: `[lmcache/sdk/wrapper/ring_mapping.py:48-154]()`, `[lmcache/sdk/wrapper/ring_transfer.py:68-185]()`, `[lmcache/sdk/wrapper/__init__.py:1-12]()`

---

# Page: Request Model and Telemetry

# Request Model and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/cli/framework-and-metrics.md](docs/design/cli/framework-and-metrics.md)
- [docs/design/sdk/request.md](docs/design/sdk/request.md)
- [docs/source/mp/sdk.rst](docs/source/mp/sdk.rst)
- [lmcache/cli/commands/base.py](lmcache/cli/commands/base.py)
- [lmcache/cli/commands/describe.py](lmcache/cli/commands/describe.py)
- [lmcache/cli/commands/query/_coordinator.py](lmcache/cli/commands/query/_coordinator.py)
- [lmcache/cli/commands/trace/replay_command.py](lmcache/cli/commands/trace/replay_command.py)
- [lmcache/cli/commands/trace/replay_events_command.py](lmcache/cli/commands/trace/replay_events_command.py)
- [lmcache/cli/metrics/__init__.py](lmcache/cli/metrics/__init__.py)
- [lmcache/sdk/batch.py](lmcache/sdk/batch.py)
- [lmcache/sdk/request.py](lmcache/sdk/request.py)
- [lmcache/tools/cache_simulator/trace_analyze.py](lmcache/tools/cache_simulator/trace_analyze.py)
- [lmcache/v1/common/metrics/__init__.py](lmcache/v1/common/metrics/__init__.py)
- [tests/sdk/test_request.py](tests/sdk/test_request.py)

</details>



This page details the implementation of request lifecycle management objects in `lmcache/sdk/request.py` and the request telemetry / usage reporting instrumentation. It covers how programmatic requests manage token generation streams, prompt state, cache interaction, and how telemetry collects environment and configuration metrics safely.

---

## 1. Request Lifecycle and Stream Management (`sdk/request.py`)

The SDK request model provides high-level abstractions for managing token generation streams outside a standard serving engine. The core class `LMCacheRequestStream` orchestrates generation passes, updates to the underlying KV cache context, and maintenance of output token histories [lmcache/sdk/request.py:118-126]().

### Key Classes and Functions

- `LMCacheRequestStream`: Manages the iterative generation loop, accumulating prompt tokens and generated outputs across multiple inference passes [lmcache/sdk/request.py:118-126]().
- `TokenEvent`: Represents a single yielded token with its identifier and decoded text string [lmcache/sdk/request.py:58-69]().
- `StreamPerfMetrics`: Collects performance metrics for a single `generate()` call, including duration, token counts, throughputs, TTFT, and TPOT [lmcache/sdk/request.py:35-56]().
- `PostCompletion`: Protocol defining the callable signature required to submit inference requests to an engine [lmcache/sdk/request.py:71-90]().
- `create_request`: Factory function that instantiates a new `LMCacheRequestStream` instance [lmcache/sdk/request.py:93-115]().
- `LMCacheRequestStreamError`: Exception raised when an engine fails mid-stream or encounters unrecoverable sequence errors [lmcache/sdk/request.py:31-33]().

### Methods and Properties

- `generate(sampling_params, suffix_tokens)`: Invokes the underlying engine generator via `PostCompletion`, appends new tokens to the output history, and manages prompt/suffix states [lmcache/sdk/request.py:197-209]().
- `update(cache_kind, tensors, tokens)`: Installs an edited token sequence and KV tensor representation directly [lmcache/sdk/batch.py:124-183]().
- `modify_kv(modifier_func, timeout, poll_interval)`: Applies a transformation to the cached tensors and sequence tokens [lmcache/sdk/batch.py:131-142]().
- `output_tokens`, `decoded_tokens`, `output_text`, `is_done`: Properties reflecting the generated sequence history and completion status, excluding prompt tokens [lmcache/sdk/request.py:156-196]().

```mermaid
graph TD
    UserCaller["User Caller"] -->|Calls generate()| ReqStream["LMCacheRequestStream"]
    ReqStream -->|Retrieves/Stores KV| SDKContext["LMCacheSDKContext"]
    ReqStream -->|Executes generation| Engine["PostCompletion Callable"]
    Engine -->|Yields TokenEvent| ReqStream
    ReqStream -->|Updates History| OutputTokens["output_tokens / output_text"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `LMCacheRequestStream` execution flow.*

Sources: `lmcache/sdk/request.py:31-209`, `lmcache/sdk/batch.py:124-183`

---

## 2. Telemetry and Instrumentation

LMCache includes an anonymous usage telemetry subsystem that reports deployment characteristics, hardware specs, and configuration parameters to upstream stats endpoints without interrupting serving functionality.

### Architecture of Telemetry

- `UsageContextBase`: Abstract base class handling one-shot reporting plumbing, identity management, and message dispatch.
- `swallow_telemetry_errors`: Decorator ensuring that any failure inside telemetry reporting is caught and suppressed, guaranteeing that telemetry errors never impact caching or inference operations.
- `EnvMessage` & `MPServerMessage`: Dataclasses defining wire schemas for hardware profiles and multiprocess server configuration snapshots.
- `UsageMessageSender`: Handles the actual transmission of JSON payloads over HTTP to configured endpoints.

```mermaid
graph TD
    Trigger["Startup / Initialization"] -->|Invokes report_once()| ContextBase["UsageContextBase"]
    ContextBase -->|Collects Messages| Messages["MPServerMessage / EnvMessage"]
    Messages -->|Builds Payload| PayloadBuilder["build_usage_payload()"]
    PayloadBuilder -->|Guarded by swallow_telemetry_errors| Sender["UsageMessageSender"]
    Sender -->|HTTP POST| StatsEndpoint["Stats Server Endpoint"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Data flow pipeline for usage telemetry collection and reporting.*

Sources: `lmcache/sdk/request.py:31-209`

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/common/long-doc-qa-l2.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/common/long-doc-qa-l2.sh)
- [.github/scripts/build_rocm_wheel.sh](.github/scripts/build_rocm_wheel.sh)
- [.github/workflows/build_rocm_artifacts.yml](.github/workflows/build_rocm_artifacts.yml)
- [.github/workflows/nightly_build.yml](.github/workflows/nightly_build.yml)
- [.github/workflows/pr_full_build.yml](.github/workflows/pr_full_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.standalone](docker/Dockerfile.standalone)
- [docker/README.md](docker/README.md)
- [docs/design/v1/distributed/storage_controllers/prefetch_controller.md](docs/design/v1/distributed/storage_controllers/prefetch_controller.md)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/mp/l2_storage/index.rst](docs/source/mp/l2_storage/index.rst)
- [docs/source/mp/operator.rst](docs/source/mp/operator.rst)
- [lmcache/v1/distributed/storage_controllers/prefetch_policy.py](lmcache/v1/distributed/storage_controllers/prefetch_policy.py)
- [operator/api/v1alpha1/lmcacheengine_types.go](operator/api/v1alpha1/lmcacheengine_types.go)
- [operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml](operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml)
- [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml](operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml)

</details>



This page provides a high-level overview of deployment options for LMCache, covering containerized environments, Kubernetes orchestration, and production deployment patterns [docs/source/mp/deployment.rst:1-194](), [docker/README.md:1-224](). It serves as a parent guide linking to dedicated child pages for deep technical details.

For details, see [Docker Images](#13.1), [Kubernetes Operator](#13.2), and [Production Deployment Patterns](#13.3).

Sources: [docs/source/mp/deployment.rst:1-194](), [docker/README.md:1-224]()

---

## 13.1 Docker Images

Containerized deployments package LMCache for integration with vLLM OpenAI servers, standalone multiprocessing servers, and lightweight runtimes [docker/README.md:1-224](). The Dockerfiles support multiple build targets ranging from source-compiled images with NIXL support to lightweight PyPI installations [docker/Dockerfile:1-122](), [docker/Dockerfile.standalone:1-166]().

Essential container configurations involve network and IPC settings, such as `--ipc host` or utilizing isolated IPC configurations for environments lacking shared `/dev/shm` access [docs/source/mp/deployment.rst:37-107](). The `--isolated-ipc` flag configures IPC mechanisms to work in containers that do not share host IPC namespaces [docs/source/mp/deployment.rst:74-97]().

For details, see [Docker Images](#13.1).

Title: "Docker Build Stage Mapping"
```mermaid
graph TD
    BaseStage["base [docker/Dockerfile:17]"] --> ImageBuild["image-build [docker/Dockerfile:56]"]
    BaseStage --> ImageRelease["image-release [docker/Dockerfile:133]"]
    ImageBuild --> WheelInstall["uv_pip_install [docker/Dockerfile:117]"]
    StandAloneBase["base [docker/Dockerfile.standalone:14]"] --> LmCacheBuild["lmcache-build [docker/Dockerfile.standalone:100]"]
    LmCacheBuild --> LmCacheFinal["lmcache-final [docker/Dockerfile.standalone:142]"]

    style BaseStage fill:#fff,stroke:#333,stroke-width:2px;
    style ImageBuild fill:#fff,stroke:#333,stroke-width:2px;
    style ImageRelease fill:#fff,stroke:#333,stroke-width:2px;
    style WheelInstall fill:#fff,stroke:#333,stroke-width:2px;
    style StandAloneBase fill:#fff,stroke:#333,stroke-width:2px;
    style LmCacheBuild fill:#fff,stroke:#333,stroke-width:2px;
    style LmCacheFinal fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [docker/Dockerfile:17-133](), [docker/Dockerfile.standalone:14-142](), [docker/README.md:1-202](), [docs/source/mp/deployment.rst:11-113]()

---

## 13.2 Kubernetes Operator

For large-scale container orchestrations, LMCache provides a Kubernetes Operator (`operator/`) that automates lifecycle management through Custom Resource Definitions (CRDs) such as `LMCacheEngine` and `CacheBlendEngine` [docs/source/mp/deployment.rst:121-194](), [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml:1-37](). The operator reconciles declarative configurations into underlying Kubernetes resources like DaemonSets, Deployments, Services, and ConfigMaps using builder modules [docs/source/mp/deployment.rst:121-194](), [examples/multi_process/lmcache-daemonset.yaml:1-55]().

The operator architecture ensures proper host IPC mapping for CUDA IPC zero-copy memory transfers and coordinates multi-instance discovery [docs/source/mp/deployment.rst:121-194](), [docs/source/mp/operator.rst:1-161]().

For details, see [Kubernetes Operator](#13.2).

Sources: [docs/source/mp/deployment.rst:121-194](), [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml:1-37](), [docs/source/mp/operator.rst:1-161](), [examples/multi_process/lmcache-daemonset.yaml:1-55]()

---

## 13.3 Production Deployment Patterns

Production environments require robust strategies for multi-instance coordination, storage tier selection, health monitoring, and performance tuning [docs/source/mp/index.rst:11-37](), [docs/source/mp/deployment.rst:1-107](). Best practices include running LMCache in multiprocess (MP) mode to decouple cache management from inference engines, configuring affinity pools, and establishing NIXL-based transfer channels [docs/source/mp/index.rst:11-37]().

The L1 memory manager can be configured to use Device-DAX (Direct Access) memory for improved performance, managed by `DevDaxL1MemoryManager` and `DevDaxMemoryAllocator` [lmcache/v1/distributed/memory_manager/devdax_l1_memory_manager.py:23-40](), [lmcache/v1/memory_allocators/devdax_memory_allocator.py:104-187]().

For details, see [Production Deployment Patterns](#13.3).

Title: "Production Storage and Memory Management Architecture"
```mermaid
graph TD
    StorageManager["StorageManager [lmcache.v1.distributed.storage_manager]"] --> DevDaxL1Manager["DevDaxL1MemoryManager [lmcache/v1/distributed/memory_manager/devdax_l1_memory_manager.py:23-40]"]
    DevDaxL1Manager --> DevDaxAllocator["DevDaxMemoryAllocator [lmcache/v1/memory_allocators/devdax_memory_allocator.py:104-187]"]
    DevDaxAllocator --> DevDaxArena["_DevDaxArena [lmcache/v1/memory_allocators/devdax_memory_allocator.py]"]

    style StorageManager fill:#fff,stroke:#333,stroke-width:2px;
    style DevDaxL1Manager fill:#fff,stroke:#333,stroke-width:2px;
    style DevDaxAllocator fill:#fff,stroke:#333,stroke-width:2px;
    style DevDaxArena fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [docs/source/mp/index.rst:11-104](), [docs/source/mp/deployment.rst:1-194](), [lmcache/v1/distributed/memory_manager/devdax_l1_memory_manager.py:23-40](), [lmcache/v1/memory_allocators/devdax_memory_allocator.py:104-187]()

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_rocm_wheel.sh](.github/scripts/build_rocm_wheel.sh)
- [.github/workflows/build_rocm_artifacts.yml](.github/workflows/build_rocm_artifacts.yml)
- [.github/workflows/nightly_build.yml](.github/workflows/nightly_build.yml)
- [.github/workflows/pr_full_build.yml](.github/workflows/pr_full_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.standalone](docker/Dockerfile.standalone)
- [docker/README.md](docker/README.md)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)

</details>



## Purpose and Scope

This page documents the containerization architecture and deployment artifacts of LMCache, focusing on the various Dockerfiles located under the `docker/` directory (`docker/Dockerfile`, `docker/Dockerfile.standalone`, `docker/README.md`) [docker/Dockerfile:1-163](), [docker/README.md:1-278](), [docker/Dockerfile.standalone:1-165](). It covers multi-stage build workflows, build arguments (`CUDA_VERSION`, `UBUNTU_VERSION`, `max_jobs`, `LMCACHE_VERSION`, `SGLANG_VERSION`), base image selection (NVIDIA NGC vs official SGLang/vLLM images), and image publishing and CI pipelines.

Sources: [docker/Dockerfile:1-163](), [docker/README.md:1-278](), [docker/Dockerfile.standalone:1-165]()

## Available Docker Images and Variants

LMCache maintains a suite of container images tailored to specific serving frameworks and execution modes, optimized for different infrastructure targets.

| Image Tag Type | Purpose | Base Image / Environment |
|:---|:---|:---|
| `image-release` | Stable release of LMCache and vLLM. | NVIDIA CUDA 13.0 + Ubuntu 24.04 [docker/Dockerfile:9-12](), [docker/Dockerfile:134-136]() |
| `image-build` | Bleeding-edge builds from source. | Latest vLLM nightly + LMCache source [docker/Dockerfile:56-123]() |
| `standalone` | Cache server without vLLM dependency. | Optimized image for `MPCacheEngine` and standalone server [docker/Dockerfile.standalone:1-165]() |
| `lightweight` | Quick setup using pre-built PyPI packages. | Extends official `vllm/vllm-openai:latest` [docker/README.md:110-135]() |
| `sglang` | SGLang integration via LMCache MP mode. | Official `lmsysorg/sglang` release + LMCache wheel [docker/README.md:140-185]() |

Sources: [docker/Dockerfile:9-163](), [docker/Dockerfile.standalone:1-165](), [docker/README.md:1-188]()

## Multi-Stage Build Architecture

The primary Dockerfile (`docker/Dockerfile`) uses a multi-stage layout to separate the base python/uv environment from specific build/release targets. It leverages `uv` for rapid package resolution [docker/Dockerfile:33-36]() and `ccache` for accelerating C++ compilation [docker/Dockerfile:29-30]().

Title: "LMCache Multi-Stage Docker Build Pipeline"
```mermaid
graph TD
    subgraph BaseBuildStage["BaseBuildStage"]
        A["nvcr.io/nvidia/cuda-dl-base:25.09"] --> B["InstallPython3.12&uv"]
        B --> C["InstallBuildToolingccache,git,sudo"]
    end

    subgraph DevelopmentStage["DevelopmentStage"]
        C --> D["InstallRequirementsBuildTxt"]
        D --> E["InstallVllmNightlyFromWheels"]
        E --> F["BuildLMCacheFromSource"]
        F --> G["ENTRYPOINTvllmserve"]
    end

    subgraph ReleaseStage["ReleaseStage"]
        C --> H["InstallStableVllmPip"]
        H --> I["InstallStableLmcachePip"]
        I --> J["ENTRYPOINTvllmserve"]
    end
```
Sources: [docker/Dockerfile:17-151]()

## Specialized Variants: SGLang, Standalone, and Lightweight

### SGLang Integration Image (`docker/README.md`)
The SGLang image builds upon official `lmsysorg/sglang` release tags, installing the matching LMCache wheel from PyPI [docker/README.md:140-145](). It performs strict version checking against PyTorch and native extensions to prevent silent fallback paths.

### Standalone Image (`docker/Dockerfile.standalone`)
Designed for running LMCache as an independent caching service (`lmcache server`) [docker/README.md:77-100](). It bundles Ray and NVIDIA management utilities while pinning the torch version to ensure ABI compatibility [docker/Dockerfile.standalone:54-95]().

### Lightweight Image (`docker/README.md`)
Extends the official vLLM image and installs LMCache directly from PyPI for rapid prototyping without NIXL storage extensions [docker/README.md:110-135]().

Sources: [docker/Dockerfile.standalone:1-165](), [docker/README.md:77-188]()

## Build Arguments and Publishing Workflows

Users can customize image generation by passing explicit build arguments during `docker build`.

| Argument | Default | Description |
|:---|:---|:---|
| `CUDA_VERSION` | `13.0` | CUDA toolkit major version [docker/Dockerfile:9]() |
| `UBUNTU_VERSION`| `24.04` | Base Ubuntu OS version [docker/Dockerfile:10]() |
| `max_jobs` | `2` | Parallel jobs for `Ninja` compilation [docker/Dockerfile:71]() |
| `nvcc_threads` | `auto` | Threads used by `nvcc` [docker/Dockerfile:75]() |
| `VLLM_VERSION` | `nightly` | vLLM version to install [docker/Dockerfile:79]() |
| `LMCACHE_VERSION` | (required) | LMCache PyPI release version [docker/README.md:148-150]() |
| `SGLANG_VERSION` | `latest` | `lmsysorg/sglang` tag [docker/README.md:151]() |

Sources: [docker/Dockerfile:9-79](), [docker/README.md:146-153](), [.github/workflows/publish.yml:1-167]()

## Code Entity Mappings and Container Execution Flow

The following diagrams map external container execution entrypoints to internal Python classes and modules, bridging Natural Language Space to Code Entity Space.

Title: "Docker Entrypoint to LMCache Engine Code Entity Mapping"
```mermaid
graph LR
    subgraph DockerRuntime["DockerRuntime"]
        EP["vllmserve"] --> KV["--kv-transfer-config"]
    end

    subgraph vLLMIntegrationSpace["vLLMIntegrationSpace"]
        KV --> LMM["LMCacheManager"]
        LMM --> LMC["LMCacheMPConnector"]
        LMC --> LE["MPCacheEngine"]
    end

    subgraph LMCacheCore["LMCacheCore"]
        LE --> SM["DistributedStorageManager"]
        SM --> LCB["LocalCPUBackend"]
        SM --> RB["RemoteBackend"]
    end
```
Sources: [docker/Dockerfile:126](), [docker/README.md:44-46]()

Title: "Standalone Server Container Startup Path"
```mermaid
graph TD
    subgraph DockerRuntime["DockerRuntime"]
        CMD["lmcacheserver"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        CMD --> CLI["lmcache.cli.commands"]
        CLI --> MQS["MessageQueueServer"]
        MQS --> MPE["MPCacheEngine"]
    end
```
Sources: [docker/Dockerfile.standalone:54-62](), [docker/Dockerfile.standalone:157-159]()

Sources: [docker/Dockerfile:126](), [docker/Dockerfile.standalone:54-62](), [docker/Dockerfile.standalone:157-159](), [docker/README.md:44-46]()

---

# Page: Kubernetes Operator

# Kubernetes Operator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/common/long-doc-qa-l2.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/common/long-doc-qa-l2.sh)
- [.github/workflows/aerospike_integration.yml](.github/workflows/aerospike_integration.yml)
- [.github/workflows/operator_ci.yml](.github/workflows/operator_ci.yml)
- [docs/design/v1/distributed/storage_controllers/prefetch_controller.md](docs/design/v1/distributed/storage_controllers/prefetch_controller.md)
- [docs/source/mp/l2_storage/index.rst](docs/source/mp/l2_storage/index.rst)
- [docs/source/mp/operator.rst](docs/source/mp/operator.rst)
- [lmcache/v1/distributed/storage_controllers/prefetch_policy.py](lmcache/v1/distributed/storage_controllers/prefetch_policy.py)
- [operator/api/v1alpha1/lmcacheengine_types.go](operator/api/v1alpha1/lmcacheengine_types.go)
- [operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml](operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml)
- [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml](operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml)

</details>



The Kubernetes Operator for LMCache automates the deployment, lifecycle management, and pod-level configuration of LMCache multiprocess servers and cache-blending engines. Instead of manually administering raw manifests, cluster operators define `LMCacheEngine` or `CacheBlendEngine` Custom Resources (CRDs), and the Go-based controller reconciles them into DaemonSets, ClusterIP Services, ConfigMaps, and Prometheus `ServiceMonitor` resources [operator/api/v1alpha1/lmcacheengine_types.go:25-31]().

Sources: [operator/api/v1alpha1/lmcacheengine_types.go:25-31]()

---

## 1. Custom Resource Definitions (CRDs)

The operator defines two primary custom resources under the `lmcache.lmcache.ai/v1alpha1` API group: `LMCacheEngine` and `CacheBlendEngine` [operator/config/crd/bases/lmcache.lmcache.ai_lmcacheengines.yaml:9](), [operator/config/crd/bases/lmcache.lmcache.ai_cacheblendengines.yaml:9](). These CRDs encapsulate server arguments, L1 memory allocations, eviction triggers, L2 backend targets, and Prometheus metric scrapers.

### Key CRD Specifications
*   **`LMCacheEngineSpec`**: Manages standard LMCache multiprocess instances. Key fields include `ServerSpec` (port, chunk size, max workers, hash algorithm), `L1BackendSpec` (`sizeGB`), `EvictionSpec` (policy, trigger watermark, eviction ratio), and `PrometheusSpec` (metrics port, ServiceMonitor) [operator/api/v1alpha1/lmcacheengine_types.go:106-194]().
*   **`CacheBlendEngineSpec`**: Extends the core engine with specialized cache-blending parameters (`BlendSpec` governing check layers, recomputation ratios, and partial buckets) [operator/api/v1alpha1/lmcacheengine_types.go:57-74]().
*   **`LMCacheInjectionSpec`**: Configures optional payload staging via `payloadImage` and `imagePullSecrets`, allowing vLLM pods to import an exact matching build of the `lmcache` python package [operator/api/v1alpha1/lmcacheengine_types.go:79-104]().

Sources: [operator/api/v1alpha1/lmcacheengine_types.go:54-194]()

---

## 2. Reconciliation Engine & Resource Mapping

The controller loop watches `LMCacheEngine` and `CacheBlendEngine` objects and reconciles them into Kubernetes runtime primitives.

### Core Resource Builders
*   **`BuildDaemonSet` & `buildDaemonSetCore`**: Constructs the DaemonSet ensuring one LMCache server runs per matched GPU node. It configures the runtime class (`nvidia`), `NVIDIA_VISIBLE_DEVICES: all`, security contexts, and memory limits auto-computed from `l1.sizeGB` [operator/internal/resources/daemonset.go:89-162]().
*   **`BuildCBEngineDaemonSet`**: Projects `CacheBlendEngineSpec` onto an `LMCacheEngineSpec` via `cbSpecToEngineSpec` and appends blend-specific CLI arguments (`--engine-type blend`, `--l1-align-bytes 16777216`) [operator/internal/resources/cacheblend_engine.go:66-136]().
*   **`BuildConnectionConfigMap` & `buildPDConnectionConfigMap`**: Generates the `<engine-name>-connection` ConfigMap containing the `kv-transfer-config` JSON. For Prefill-Decode (PD) disaggregation, it supplies multi-connector entries (`kv_producer` and `kv_consumer`) [operator/internal/resources/resources_test.go:37-39](), [operator/internal/resources/configmap.go:100-103]().

### Reconciliation Flow and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CR_LMC["LMCacheEngine CR"] -->|Reconciles| REC_LMC["LMCacheEngineReconciler"]
        CR_CBE["CacheBlendEngine CR"] -->|Reconciles| REC_CBE["CacheBlendEngineReconciler"]
    end

    subgraph "Code Entity Space"
        REC_LMC -->|Calls| BDS_LMC["BuildDaemonSet"]
        REC_CBE -->|Calls| BDS_CBE["BuildCBEngineDaemonSet"]
        BDS_LMC -->|Invokes| COMP["ComputeResources"]
        BDS_CBE -->|Invokes| COMP
        REC_LMC -->|Calls| BCM_LMC["BuildConnectionConfigMap"]
        REC_CBE -->|Calls| BCM_CBE["BuildCBConnectionConfigMap"]
    end
```
*Figure 1: Bridge from Natural Language CRD objects to operator control-plane code entities.*

Sources: [operator/internal/resources/daemonset.go:89-92](), [operator/internal/resources/cacheblend_engine.go:128-136](), [operator/internal/resources/resources_test.go:180-203](), [operator/internal/resources/configmap.go:100-103]()

---

## 3. Pod-Injecting Webhooks & Admission Control

To simplify vLLM deployments, the operator provides mutating admission webhooks (`CacheBlendPodInjector` and `LMCachePodInjector`) that automatically inject connection configurations and storage volume mounts into opted-in vLLM pods.

### Webhook Mechanics
*   **Opt-in Annotations**: Pods must carry the appropriate injection label and engine annotations specifying the target engine name.
*   **`Handle` Method**: Implements `admission.Handler`. It retrieves the referenced engine spec and connection ConfigMap, resolves the target vLLM container, and injects the `kv-transfer-config` environment variable or volume mount [operator/internal/webhook/cacheblend_pod_injector.go:82-151](), [operator/internal/webhook/lmcache_pod_injector.go:82-151]().
*   **PD Role Selection**: If the pod carries an `lmcache.ai/pd-role` annotation (`prefiller` or `decoder`), the webhook selects the corresponding role-specific configuration JSON [operator/api/v1alpha1/lmcacheengine_types.go:33-40](), [operator/internal/resources/resources_test.go:37-39]().

### Webhook Data Flow and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Admission Request"] -->|Dispatches| WH_CBE["CacheBlendPodInjector.Handle"]
        REQ -->|Dispatches| WH_LMC["LMCachePodInjector.Handle"]
    end

    subgraph "Code Entity Space"
        WH_CBE -->|Reads Spec| CBE_CR["CacheBlendEngineSpec"]
        WH_CBE -->|Calls| CM_CBE["BuildCBConnectionConfigMap"]
        WH_LMC -->|Reads Spec| LMC_CR["LMCacheEngineSpec"]
        WH_LMC -->|Calls| CM_LMC["BuildConnectionConfigMap"]
        CM_CBE -->|Returns Config| MUT_CBE["MutatePodSpecCacheBlend"]
        CM_LMC -->|Returns Config| MUT_LMC["MutatePodSpecLMCache"]
    end
```
*Figure 2: Bridge from admission requests to webhook mutation code entities.*

Sources: [operator/internal/webhook/cacheblend_pod_injector.go:82-151](), [operator/internal/resources/cacheblend_engine.go:151-157](), [operator/internal/webhook/lmcache_pod_injector.go:82-151](), [operator/internal/resources/configmap.go:100-103]()

---

## 4. IPC Modes and Hardware Integration

Data transfer between the LMCache server and vLLM workers relies on inter-process communication (IPC) mechanisms governed by `spec.isolatedIPC` and `gpuVendor`.

### Isolated IPC vs. Legacy `/dev/shm` Sharing
*   **Isolated IPC (`spec.isolatedIPC: true`, default for NVIDIA)**: The LMCache server runs with `--isolated-ipc`. KV transfer handles rendezvous directly through the kernel driver. Neither pod requires `hostIPC` or host `/dev/shm` sharing, complying with strict Pod Security Standards.
*   **Legacy `/dev/shm` Sharing (`spec.isolatedIPC: false`, default for AMD ROCm)**: Both the LMCache server and vLLM pods must see the same `/dev/shm` tmpfs. The operator mounts the host's `/dev/shm` via `hostPath` on the engine pod and, through the webhook, on opted-in vLLM pods.

| GPU Vendor | Default IPC Mode | Runtime Class | Key Environment Variables |
| :--- | :--- | :--- | :--- |
| `nvidia` | Isolated IPC (`true`) | `nvidia` [operator/internal/resources/daemonset.go:33-34]() | `NVIDIA_VISIBLE_DEVICES=all`, `NVIDIA_DRIVER_CAPABILITIES=all` [operator/internal/resources/daemonset.go:172-177]() |
| `amd` | Legacy `/dev/shm` (`false`) | None | ROCm-specific runtime configurations |

Sources: [operator/internal/resources/daemonset.go:30-177]()

---

## 5. Prometheus and Observability Integration

The operator supports native metric scraping through Prometheus custom resources.

*   **`PrometheusSpec`**: Configures metrics exposure on the LMCache server (enabled by default on port `8080`) [operator/api/v1alpha1/lmcacheengine_types.go:186-194]().
*   **`ServiceMonitorSpec`**: When `serviceMonitor.enabled: true`, the operator provisions a `ServiceMonitor` Custom Resource compatible with the Prometheus Operator (`kube-prometheus-stack`), automating target discovery and scrape intervals (default `30s`) [operator/api/v1alpha1/lmcacheengine_types.go:169-184]().

Sources: [operator/api/v1alpha1/lmcacheengine_types.go:169-194]()

---

## 6. RBAC Configuration, CI/CD, and E2E Testing

The operator requires specific ClusterRole permissions to manage DaemonSets, Services, ConfigMaps, custom resources, and validation webhooks.

*   **RBAC Rules**: The controller ClusterRole grants full access to `lmcacheengines` and `cacheblendengines` (including status subresources), as well as core resources (`pods`, `services`, `configmaps`, `daemonsets`) needed for reconciliation.
*   **CI Workflows**: Built and validated via GitHub Actions in `operator/` [.github/workflows/operator_ci.yml:20-77](), supporting automated formatting (`gofmt`), linting, and unit tests (`make test`).
*   **End-to-End Tests**: Integration and smoke tests validate controller reconciliation logic, webhook mutations, and end-to-end multi-process cache blending behavior.

Sources: [.github/workflows/operator_ci.yml:20-77]()

---

# Page: Production Deployment Patterns

# Production Deployment Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/production/index.rst](docs/source/production/index.rst)
- [docs/source/production/llm_d.rst](docs/source/production/llm_d.rst)
- [examples/README.md](examples/README.md)
- [examples/llm_d_integration/README.md](examples/llm_d_integration/README.md)
- [examples/llm_d_integration/kubernetes/decode.yaml](examples/llm_d_integration/kubernetes/decode.yaml)
- [examples/llm_d_integration/kubernetes/lmcache_engine.yaml](examples/llm_d_integration/kubernetes/lmcache_engine.yaml)
- [examples/llm_d_integration/kubernetes/pd_pods.yaml](examples/llm_d_integration/kubernetes/pd_pods.yaml)
- [examples/llm_d_integration/kubernetes/pd_router_values.yaml](examples/llm_d_integration/kubernetes/pd_router_values.yaml)
- [examples/llm_d_integration/kubernetes/router_values.yaml](examples/llm_d_integration/kubernetes/router_values.yaml)
- [examples/multi_process/cpu_server/README.md](examples/multi_process/cpu_server/README.md)
- [examples/multi_process/cpu_server/lmcache-daemonset.yaml](examples/multi_process/cpu_server/lmcache-daemonset.yaml)
- [examples/multi_process/cpu_server/vllm-deployment.yaml](examples/multi_process/cpu_server/vllm-deployment.yaml)

</details>



## Purpose and Scope

This page details best practices and architectural patterns for deploying LMCache in production environments. It covers multi-instance fleets, multi-tier storage selection, MP coordinator setup, NVIDIA Dynamo and llm-d integration, the comprehensive observability stack, health monitoring with fallback mechanisms, and performance tuning parameters for containerized architectures using Kubernetes (`DaemonSet + Deployment`) and isolated IPC modes.

Sources: `[docs/source/mp/deployment.rst:1-125]()`, `[docs/source/mp/index.rst:9-35]()`, `[docs/source/mp/p2p.rst:26-94]()`, `[docs/source/production/llm_d.rst:1-119]()`, `[docs/design/v1/mp_coordinator/README.md:1-56]()`, `[docs/design/v1/mp_coordinator/ingest.md:1-117]()`

---

## Architecture Selection: Single-Instance vs. Multiprocess (MP) Mode

LMCache supports two primary deployment topologies. For single-node or multi-node environments requiring process isolation and high resource sharing among multiple vLLM instances, Multiprocess (MP) mode running `MPCacheServer` `[docs/source/mp/index.rst:104]()` is recommended. This mode runs LMCache as a standalone service that vLLM instances connect to via configurable ZMQ or gRPC transport `[docs/source/mp/index.rst:9-10]()`. LMCache ships two main server entry points: `lmcache server` (recommended, bundling ZMQ/gRPC transport with a FastAPI HTTP frontend) and the legacy `python3 -m lmcache.v1.multiprocess.server` `[docs/source/mp/index.rst:47-61]()`.

### Multiprocess Code Entity Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Client[""vLLM_Client_Pod""]
        Server[""LMCache_MP_Server""]
        Storage[""Multi-Tier_Storage""]
    end

    subgraph "CodeEntitySpace"
        Connector[""LMCacheMPConnector<br/>lmcache/v1/multiprocess/""]
        RequestClient[""RequestClient<br/>lmcache/v1/multiprocess/transport/base.py""]
        RequestServerFactory[""RequestServer_factory<br/>lmcache/v1/multiprocess/transport/server_factory.py""]
        MessageQueueServer[""MessageQueueServer<br/>lmcache/v1/multiprocess/transport/zmq_impl/mq.py""]
        GrpcMultiprocessServer[""GrpcMultiprocessServer<br/>lmcache/v1/multiprocess/transport/grpc_impl/server.py""]
        MPCacheServer[""MPCacheServer<br/>lmcache/v1/multiprocess/server.py""]
        EngineModuleHandlers[""EngineModule_handlers<br/>lmcache/v1/multiprocess/engine_module.py""]
        StorageManager[""StorageManager<br/>lmcache/v1/distributed/storage_manager.py""]
    end

    Client --> RequestClient
    RequestClient -- "URL scheme selects ZMQ or gRPC" --> RequestServerFactory
    RequestServerFactory -- "ZMQ" --> MessageQueueServer
    RequestServerFactory -- "gRPC" --> GrpcMultiprocessServer
    MessageQueueServer --> MPCacheServer
    GrpcMultiprocessServer --> MPCacheServer
    MPCacheServer -- "dispatch by RequestType" --> EngineModuleHandlers
    EngineModuleHandlers --> StorageManager
```
Sources: `[docs/source/mp/index.rst:9-10]()`, `[docs/source/mp/index.rst:47-95]()`, `[lmcache/v1/multiprocess/transport/base.py]()`, `[lmcache/v1/multiprocess/transport/server_factory.py]()`, `[lmcache/v1/multiprocess/transport/zmq_impl/mq.py]()`, `[lmcache/v1/multiprocess/transport/grpc_impl/server.py]()`, `[lmcache/v1/multiprocess/server.py]()`, `[lmcache/v1/multiprocess/engine_module.py]()`, `[lmcache/v1/distributed/storage_manager.py]()`

---

## Multi-Instance Coordination, MP Coordinator, and P2P Fleet Configuration

For scaled-out deployments spanning multiple nodes, LMCache supports centralized coordination and peer-to-peer (P2P) cache sharing. The **MP Coordinator** (`lmcache coordinator`) is a standalone FastAPI service that provides a single, fleet-wide view of every running server `[docs/source/mp/coordinator.rst:1-7]()`. 

### MP Coordinator Architecture and Configuration
The coordinator is configured via `MPCoordinatorConfig` `[lmcache/v1/mp_coordinator/config.py:55-120]()` and launched via `CoordinatorCommand` `[lmcache/cli/commands/coordinator.py:20-22]()` or directly through `create_app` in `lmcache/v1/mp_coordinator/app.py` `[lmcache/v1/mp_coordinator/app.py:83-93]()`. 

Key coordinator responsibilities include:
- **Instance Registry**: MP servers register via `POST /instances` and send periodic heartbeats via `PUT /instances/{id}/heartbeat` `[docs/design/v1/mp_coordinator/README.md:29-30]()`. The coordinator evicts instances that lapse past `instance_timeout` (default 30s) `[docs/source/mp/coordinator.rst:51-53]()` using periodic background loops `[docs/source/mp/coordinator.rst:55-60]()`.
- **Chunk-Size Binding**: The first MP server negotiation calls `PUT /config/chunk-size` to bind the fleet-wide chunk size, initializing the `TokenHasher` and optional `BlendIndex` `[docs/design/v1/mp_coordinator/README.md:34,116-120]()`.
- **Event Ingestion**: Cache events from MP servers flow through the ingestion layer (`EventGate`, `StreamPosition`, and `CacheEventBroadcaster`), supporting both non-durable HTTP push (`POST /events`) and durable Kafka pull transports (`KafkaCacheEventSource`) `[docs/design/v1/mp_coordinator/README.md:38]()`, `[docs/design/v1/mp_coordinator/ingest.md:76-107]()`.
- **Shared Context**: Handlers access collaborators via `CoordinatorContext` `[lmcache/v1/mp_coordinator/http_apis/dependencies.py:32-60]()`, which manages views, controllers, the token hasher, and durable metadata persisters.

### P2P Fleet Configuration and Transfer Channels
The `P2PBackend` enables direct data paths between servers using advertise URLs and transfer channels (such as `nixl` over InfiniBand/RoCE or `mooncake_te`) `[docs/source/mp/p2p.rst:55-123]()`. Servers participating in P2P must specify `--p2p-advertise-url` and connect to the central coordinator via `--coordinator-url` `[docs/source/mp/p2p.rst:67-94]()`. Transfer channel contexts are managed centrally via `initialize_transfer_channel_context`, `get_transfer_channel_context`, and `delete_transfer_channel_context` in `lmcache/v1/distributed/transfer_channel/__init__.py` `[lmcache/v1/distributed/transfer_channel/__init__.py:45-106]()`, supporting modular implementations such as `nixl_impl` and `mooncake_te_impl` `[lmcache/v1/distributed/transfer_channel/impl/__init__.py:9-15]()`.

### Fleet Coordination and Ingestion Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Coord[""MP_Coordinator_Service""]
        Node1[""LMCache_Server_Node_1""]
        Node2[""LMCache_Server_Node_2""]
    end

    subgraph "CodeEntitySpace"
        CoordinatorCommand[""CoordinatorCommand<br/>lmcache/cli/commands/coordinator.py""]
        MPCoordinatorConfig[""MPCoordinatorConfig<br/>lmcache/v1/mp_coordinator/config.py""]
        FastAPIApp[""create_app<br/>lmcache/v1/mp_coordinator/app.py""]
        CoordinatorContext[""CoordinatorContext<br/>lmcache/v1/mp_coordinator/http_apis/dependencies.py""]
        TransferChannelInit[""initialize_transfer_channel_context<br/>lmcache/v1/distributed/transfer_channel/__init__.py""]
        NixlImpl[""nixl_impl / mooncake_te_impl<br/>lmcache/v1/distributed/transfer_channel/impl/""]
        InstanceRegistry[""InstanceRegistry<br/>lmcache/v1/mp_coordinator/views/instance_registry.py""]
        P2PConfig[""P2PConfig<br/>lmcache/v1/multiprocess/config.py""]
        MPCacheServer[""MPCacheServer<br/>lmcache/v1/multiprocess/server.py""]
    end

    CoordinatorCommand -- "Launches" --> FastAPIApp
    FastAPIApp -- "Configured by" --> MPCoordinatorConfig
    FastAPIApp -- "Exposes" --> CoordinatorContext
    Node1 -- "POST /instances & /events" --> FastAPIApp
    Node2 -- "POST /instances & /events" --> FastAPIApp
    MPCacheServer -- "P2P configuration" --> P2PConfig
    MPCacheServer -- "Initializes channel" --> TransferChannelInit
    TransferChannelInit -- "Loads" --> NixlImpl
    Node1 -- "P2P RDMA Transfer" --> Node2
```
Sources: `[docs/source/mp/coordinator.rst:1-120]()`, `[docs/source/mp/p2p.rst:55-123]()`, `[docs/design/v1/mp_coordinator/README.md:1-56]()`, `[docs/design/v1/mp_coordinator/ingest.md:1-117]()`, `[lmcache/cli/commands/coordinator.py]()`, `[lmcache/v1/mp_coordinator/app.py:83-93]()`, `[lmcache/v1/mp_coordinator/config.py:55-120]()`, `[lmcache/v1/mp_coordinator/http_apis/dependencies.py:32-60]()`, `[lmcache/v1/distributed/transfer_channel/__init__.py:45-106]()`, `[lmcache/v1/distributed/transfer_channel/impl/__init__.py:9-15]()`

---

## Containerized Deployment and Isolated IPC

For Kubernetes and Docker environments, LMCache utilizes a **DaemonSet + Deployment** pattern where one LMCache server runs per node (`DaemonSet`) and serves multiple vLLM engine pods (`Deployment`) `[docs/source/mp/deployment.rst:124-125]()`.

When running containers without a shared host IPC namespace (`--ipc host`), the `--isolated-ipc` flag configures the system to use raw CUDA IPC handles and timeline-semaphore events instead of PyTorch storage IPC `[docs/source/mp/deployment.rst:60-105]()`. This must be enabled on both the LMCache server and vLLM client sides `[docs/source/mp/deployment.rst:83-93]()`. The `MPServerConfig` dataclass includes the `isolated_ipc` field `[lmcache/v1/multiprocess/config.py:80-83]()`.

### Isolated IPC Configuration Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DockerContainer[""Docker_Container_Isolation""]
        KubernetesPod[""Kubernetes_Pod_Security""]
    end

    subgraph "CodeEntitySpace"
        LMCacheServer[""lmcache_server<br/>--isolated-ipc""]
        VLLMClient[""vllm_serve<br/>kv_connector_extra_config: {lmcache.mp.isolated_ipc: true}""]
        MPServerConfig[""MPServerConfig<br/>lmcache/v1/multiprocess/config.py""]
        CudaIPCWrapper[""CudaIPCWrapper<br/>docs/design/v1/platform/devices/cuda/ipc_wrapper.md""]
        TimelineSemaphoreEventIPC[""TimelineSemaphoreEventIPC<br/>docs/design/v1/platform/devices/cuda/timeline_semaphore_event_ipc.md""]
    end

    DockerContainer --> LMCacheServer
    KubernetesPod --> LMCacheServer
    LMCacheServer -- "Sets isolated_ipc=True in" --> MPServerConfig
    LMCacheServer -- "Enables" --> CudaIPCWrapper
    LMCacheServer -- "Enables" --> TimelineSemaphoreEventIPC
    VLLMClient -- "Configures isolated_ipc=True" --> MPServerConfig
    VLLMClient -- "Configures" --> CudaIPCWrapper
    VLLMClient -- "Configures" --> TimelineSemaphoreEventIPC
```
Sources: `[docs/source/mp/deployment.rst:60-105]()`, `[docs/source/mp/deployment.rst:83-93]()`, `[docs/source/mp/deployment.rst:124-125]()`, `[lmcache/v1/multiprocess/config.py:80-83]()`

---

## Storage Tier Selection, Performance Tuning, and CPU-Server Fallback

Production deployments balance L1 (hot DRAM/NVMe slab) and L2 (remote/persistent) storage tiers. Key tuning parameters for the MP server include worker thread allocation, chunk sizing, and timeout thresholds. The `lmcache server` entry point `[docs/source/mp/index.rst:53-56]()` allows configuration of these parameters.

The `MPServerConfig` dataclass `[lmcache/v1/multiprocess/config.py:20-22]()` defines many of these configurable options, including `chunk_size` `[lmcache/v1/multiprocess/config.py:33-34]()`, `max_workers` `[lmcache/v1/multiprocess/config.py:36-37]()`, `hash_algorithm` `[lmcache/v1/multiprocess/config.py:51-52]()`, and `worker_reap_timeout_seconds` `[lmcache/v1/multiprocess/config.py:113-116]()`.

| Parameter | Recommended Value | Description |
| :--- | :--- | :--- |
| `--l1-size-gb` | `20-100+ GB` | Sizes the L1 DRAM pool for the MP server `[docs/source/mp/deployment.rst:23]()`. |
| `--chunk-size` | `256` | Standard chunk size for production; balances lookup overhead and hit rate. Configured via `MPServerConfig.chunk_size` `[lmcache/v1/multiprocess/config.py:33-34]()`. Can be retrieved via `RequestType.GET_CHUNK_SIZE` `[lmcache/v1/multiprocess/protocols/base.py:113]()` handled by `ManagementModule.get_chunk_size` `[lmcache/v1/multiprocess/modules/management.py:142-149]()`. |
| `--max-workers` | `4-8` | Sets base worker thread pools for GPU and CPU operations `[docs/source/mp/deployment.rst:23]()`. Configured via `MPServerConfig.max_workers` `[lmcache/v1/multiprocess/config.py:36-37]()`. |
| `--isolated-ipc` | `true/false` | Enables container-safe CUDA IPC handles without shared `/dev/shm` `[docs/source/mp/deployment.rst:84]()`. Configured via `MPServerConfig.isolated_ipc` `[lmcache/v1/multiprocess/config.py:80-83]()`. |
| `--worker-reap-timeout-seconds` | `120.0` | Reaps leaked GPU contexts from silent workers. Configured via `MPServerConfig.worker_reap_timeout_seconds` `[lmcache/v1/multiprocess/config.py:113-116]()`. |
| `--hash-algorithm` | `blake3` | Token hash algorithm for operations. Configured via `MPServerConfig.hash_algorithm` `[lmcache/v1/multiprocess/config.py:51-52]()`. |

For node-local resource constraints or CPU-only cache servers cooperating with GPU-driven vLLM workers, LMCache supports CPU-only cache servers via `--supported-transfer-mode engine_driven` and hidden GPU visibility (`NVIDIA_VISIBLE_DEVICES=void`), utilizing pickle/inline transport over loopback without requiring CUDA IPC `[examples/multi_process/cpu_server/README.md:1-142]()`.

Sources: `[docs/source/mp/deployment.rst:23]()`, `[docs/source/mp/deployment.rst:84]()`, `[docs/source/mp/index.rst:53-56]()`, `[lmcache/v1/multiprocess/config.py:20-22]()`, `[lmcache/v1/multiprocess/config.py:33-34]()`, `[lmcache/v1/multiprocess/config.py:36-37]()`, `[lmcache/v1/multiprocess/config.py:51-52]()`, `[lmcache/v1/multiprocess/config.py:80-83]()`, `[lmcache/v1/multiprocess/config.py:113-116]()`, `[lmcache/v1/multiprocess/modules/management.py:142-149]()`, `[lmcache/v1/multiprocess/protocols/base.py]()`, `[examples/multi_process/cpu_server/README.md:1-142]()`

---

## NVIDIA Dynamo and llm-d Integration Patterns

Production LLM serving often incorporates orchestrators and routers such as **llm-d** and **NVIDIA Dynamo** to manage distributed inference fleets. 

### llm-d Integration
`llm-d` is a Kubernetes-native stack for distributed LLM inference that uses an Endpoint Picker (EPP) router to route requests to vLLM model server pods `[docs/source/production/llm_d.rst:4-23]()`. LMCache integrates transparently behind llm-d via node-local `DaemonSet` MP servers (`lmcache-engine`) and `vLLM` deployment pods configured with `LMCacheMPConnector` and `--kv-transfer-config` `[docs/source/production/llm_d.rst:26-94]()`. For Disaggregated Prefill (P/D) disaggregation, `MultiConnector` combines `NixlConnector` and `LMCacheMPConnector` to handle high-bandwidth prefill-to-decode KV transfer across dedicated pods `[examples/llm_d_integration/kubernetes/lmcache_engine.yaml:91-97]()`.

### NVIDIA Dynamo Integration
When running NVIDIA Dynamo vLLM serving stacks, LMCache plugs into vLLM's KV transfer framework to offload and retrieve key-value states through the multiprocess cache server layer `[examples/README.md:48]()`. Dynamo-managed multi-instance deployments configure worker communication pools and endpoint routing while delegating KV cache persistence and prefix sharing to LMCache's L1/L2 storage manager.

Sources: `[docs/source/production/llm_d.rst:1-119]()`, `[examples/README.md:48]()`, `[examples/llm_d_integration/kubernetes/lmcache_engine.yaml:1-97]()`

---

## Observability Stack and HTTP API Operations

The `lmcache server` exposes a FastAPI-based HTTP frontend alongside the ZMQ or gRPC request endpoint `[docs/source/mp/http_api.rst:4-5]()`. This API serves operators, orchestrators, and observability scrapers (e.g., Prometheus and OpenTelemetry) `[docs/source/mp/http_api.rst:6-8]()`.

Routes are auto-discovered and merged from various sources by `HTTPAPIRegistry` `[docs/source/mp/http_api.rst:13-15]()`. Key endpoints include:
- **Liveness and Health**: `/` (static liveness), `/healthcheck` (K8s probe) `[docs/source/mp/http_api.rst:95-100]()`.
- **Inspection and Status**: `/status` (detailed engine snapshot), `/config` (merged server configuration), `/version` `[docs/source/mp/http_api.rst:112-131]()`.
- **Cache Management**: `/cache/objects` (list/delete), `/cache/prefetches` (submit/poll), `/cache/clear` (force-clear tier), `/cache/checksums` (compute KV block checksums) `[docs/source/mp/http_api.rst:143-165]()`. The `/cache/clear` endpoint is handled by `ManagementModule.clear` `[lmcache/v1/multiprocess/modules/management.py:162-169]()`.
- **Quota Management**: `/quota` (list/set/update/remove) `[docs/source/mp/http_api.rst:176-186]()`. The `SetQuotaRequest` `[lmcache/v1/mp_coordinator/schemas.py:141-152]()` and `QuotaResponse` `[lmcache/v1/mp_coordinator/schemas.py:153-165]()` models define the wire contract for quota operations.
- **Metrics**: `/metrics` exposes Prometheus metrics including L1 read/write chunk counters (`lmcache_mp_l1_read_chunks_total`, `lmcache_mp_l1_write_chunks_total`) for monitoring cache hit rates and throughput `[examples/multi_process/cpu_server/README.md:114-119]()`.

### HTTP API Endpoint Overview

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Operator[""Operator/Orchestrator""]
        MonitoringTool[""Monitoring_Tool""]
    end

    subgraph "CodeEntitySpace"
        LMCacheServerCLI[""lmcache_server_CLI""]
        FastAPIApp[""FastAPI_Application<br/>lmcache/v1/multiprocess/http_server.py""]
        lifespan[""lifespan_function<br/>lmcache/v1/multiprocess/http_server.py""]
        HTTPAPIRegistry[""HTTPAPIRegistry<br/>lmcache/v1/multiprocess/http_api_registry.py""]
        CacheAPI[""cache_api.py<br/>lmcache/v1/multiprocess/http_apis/cache_api.py""]
        ManagementModule[""ManagementModule<br/>lmcache/v1/multiprocess/modules/management.py""]
        RequestTypeClear[""RequestType.CLEAR<br/>lmcache/v1/multiprocess/protocols/base.py""]
        QuotaAPI[""quota_api.py<br/>lmcache/v1/mp_coordinator/http_apis/quota_api.py""]
        SetQuotaRequest[""SetQuotaRequest<br/>lmcache/v1/mp_coordinator/schemas.py""]
        QuotaResponse[""QuotaResponse<br/>lmcache/v1/mp_coordinator/schemas.py""]
    end

    LMCacheServerCLI --> FastAPIApp
    FastAPIApp -- "Manages lifecycle via" --> lifespan
    Operator --> FastAPIApp
    MonitoringTool --> FastAPIApp
    FastAPIApp -- "Auto-discovers routes" --> HTTPAPIRegistry
    HTTPAPIRegistry -- "Registers" --> CacheAPI
    HTTPAPIRegistry -- "Registers" --> QuotaAPI
    CacheAPI -- "POST /cache/clear" --> ManagementModule
    ManagementModule -- "Handles" --> RequestTypeClear
    QuotaAPI -- "PUT /quota/{cache_salt}" --> SetQuotaRequest
    QuotaAPI -- "Returns" --> QuotaResponse
```
Sources: `[docs/source/mp/http_api.rst:4-5]()`, `[docs/source/mp/http_api.rst:6-8]()`, `[docs/source/mp/http_api.rst:13-15]()`, `[docs/source/mp/http_api.rst:95-100]()`, `[docs/source/mp/http_api.rst:112-131]()`, `[docs/source/mp/http_api.rst:143-165]()`, `[docs/source/mp/http_api.rst:176-186]()`, `[docs/source/mp/http_api.rst:198-204]()`, `[lmcache/v1/multiprocess/http_apis/cache_api.py]()`, `[lmcache/v1/multiprocess/http_server.py:68-178]()`, `[lmcache/v1/multiprocess/modules/management.py:162-169]()`, `[lmcache/v1/multiprocess/protocols/base.py]()`, `[lmcache/v1/mp_coordinator/schemas.py:141-152]()`, `[lmcache/v1/mp_coordinator/schemas.py:153-165]()`, `[examples/multi_process/cpu_server/README.md:114-119]()`

---

## Health Monitoring and Fallback Setup

LMCache maintains cluster reliability through `HealthMonitor` `[lmcache/v1/health_monitor/base.py:146-183]()`, which evaluates active `HealthCheck` `[lmcache/v1/health_monitor/base.py:36-73]()` instances such as `RemoteBackendHealthCheck` `[lmcache/v1/health_monitor/checks/remote_backend_check.py:44-79]()`. When a remote connector fails, `FallbackPolicy` `[lmcache/v1/health_monitor/constants.py:14-32]()` governs whether the system falls back to recomputation or local CPU caching `[lmcache/v1/health_monitor/checks/remote_backend_check.py:51-55]()`. The `HealthMonitor` runs as a `PeriodicThread` `[lmcache/v1/health_monitor/base.py:191-196]()` and automatically discovers `HealthCheck` subclasses `[lmcache/v1/health_monitor/base.py:154-155]()`.

### Health Monitor and Fallback Architecture

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        HM[""HealthMonitor<br/>lmcache/v1/health_monitor/base.py""]
        HC[""HealthCheck<br/>lmcache/v1/health_monitor/base.py""]
        RBHC[""RemoteBackendHealthCheck<br/>lmcache/v1/health_monitor/checks/remote_backend_check.py""]
        FP[""FallbackPolicy<br/>lmcache/v1/health_monitor/constants.py""]
        LMCacheManager[""LMCacheManager<br/>lmcache/v1/manager.py""]
        StorageManager[""StorageManager<br/>lmcache/v1/storage_backend/storage_manager.py""]
        RemoteBackend[""RemoteBackend<br/>lmcache/v1/storage_backend/remote_backend.py""]
    end

    HM -- "Discovers and Instantiates" --> HC
    HC <|-- RBHC
    RBHC -- "Determines" --> FP
    HM -- "Monitors" --> LMCacheManager
    LMCacheManager -- "Contains" --> StorageManager
    StorageManager -- "Contains" --> RemoteBackend
    RBHC -- "Checks" --> RemoteBackend
```
Sources: `[lmcache/v1/health_monitor/base.py:36-73]()`, `[lmcache/v1/health_monitor/base.py:146-183]()`, `[lmcache/v1/health_monitor/base.py:154-155]()`, `[lmcache/v1/health_monitor/base.py:191-196]()`, `[lmcache/v1/health_monitor/checks/remote_backend_check.py:44-79]()`, `[lmcache/v1/health_monitor/checks/remote_backend_check.py:51-55]()`, `[lmcache/v1/health_monitor/constants.py:14-32]()`

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cli_artifacts.yml](.github/workflows/build_cli_artifacts.yml)
- [.github/workflows/build_cpu_artifacts.yml](.github/workflows/build_cpu_artifacts.yml)
- [.github/workflows/build_rbln_artifacts.yml](.github/workflows/build_rbln_artifacts.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cpu_device.yml](.github/workflows/cpu_device.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [lmcache/integration/vllm/experimental/token_drop_adapter.py](lmcache/integration/vllm/experimental/token_drop_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/v1/test_token_drop_prefix_caching_publication_guard.py](tests/v1/test_token_drop_prefix_caching_publication_guard.py)

</details>



This page provides an overview of LMCache's development infrastructure, including the build system, continuous integration pipelines (`.github/workflows/test.yml` [__file__:1-10]()), testing frameworks, benchmarking tools, and documentation [docs/source/developer_guide/contributing.rst:1-127](). LMCache supports multiple hardware accelerators, platforms, and Python versions (3.10–3.14), distributing packages through PyPI, TestPyPI, and Docker Hub [.github/workflows/test.yml:86-91]().

As a parent page, this section summarizes the core components and links to detailed child pages:
- [Build System](#14.1) — `pyproject.toml`, `pyproject_cli.toml`, `setup.py`, setup_extensions build profiles (CUDA, ROCm, SYCL, MUSA, RBLN) and storage backend profiles, Rust crate, wheel builds [pyproject.toml:1-20](), [.github/workflows/build_cli_artifacts.yml:14-16]().
- [CI/CD Pipelines](#14.2) — GitHub Actions workflows (`test.yml`, `cpu_device.yml`, `build_cli_artifacts.yml`, `codeql.yml`, `build_rbln_artifacts.yml`, `build_cpu_artifacts.yml`) and e2e helper scripts [.github/workflows/test.yml:1-10](), [.github/workflows/cpu_device.yml:1-15]().
- [Testing Infrastructure](#14.3) — `pytest` organization under `tests/`, native C++ tests, token-dropping integration adapters (`lmcache/integration/vllm/experimental/token_drop_adapter.py`) and publication guards [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-149](), [tests/v1/test_token_drop_prefix_caching_publication_guard.py:11-31]().
- [Benchmarking Tools](#14.4) — `benchmarks/` suite and CLI bench subcommands (`server_bench`, `engine_bench`, `l2_adapter_bench`, `quality_bench`) [docs/source/developer_guide/contributing.rst:1-127]().
- [Documentation, Examples and Community](#14.5) — Sphinx docs build and `zh_CN` locale, design docs layout, `examples/` catalog, agent skills (`.claude/.agents`), contributing guidelines [docs/source/developer_guide/contpline:1-127]().

---

## 14.1 Build System

The LMCache build system compiles Python extensions and custom C++, CUDA, and Rust modules for high-performance KV cache operations. Build configuration is driven by `pyproject.toml`, `pyproject_cli.toml`, and `setup.py` [pyproject.toml:1-20](), [.github/workflows/build_cli_artifacts.yml:14-16](), [.github/workflows/build_cpu_artifacts.yml:13-18](). Compilation options and target device profiles are toggled via environment flags like `NO_GPU_EXT=1` and `NO_NATIVE_EXT=1` [.github/workflows/test.yml:129](), [.github/workflows/build_cli_artifacts.yml:65](), [.github/workflows/build_cpu_artifacts.yml:74-75]().

Title: Build System and Wheel Configuration
```mermaid
graph TB
    subgraph Configuration_Files["Configuration Entities"]
        pyproj["pyproject.toml"]
        pycli["pyproject_cli.toml"]
        setup["setup.py"]
    end

    subgraph Build_Environments["Environment Flags & Profiles"]
        no_gpu["NO_GPU_EXT=1"]
        no_native["NO_NATIVE_EXT=1"]
        rbln_ver["RBLN_VERSION"]
    end

    subgraph Compiled_Artifacts["Wheel Outputs"]
        cpu_whl["dist/lmcache-*.whl"]
        cli_whl["dist/lmcache_cli-*.whl"]
        rbln_whl["dist/*+rbln.whl"]
    end

    setup -->|CompilesExtensions| no_gpu
    pyproj -->|BuildsCpuWheel| cpu_whl
    pycli -->|BuildsCliWheel| cli_whl
    rbln_ver -->|BuildsRblnWheel| rbln_whl
```
Sources: [pyproject.toml:1-20](), [.github/workflows/build_cli_artifacts.yml:14-65](), [.github/workflows/build_cpu_artifacts.yml:13-74](), [.github/workflows/build_rbln_artifacts.yml:43-104]()

For details on profiles, extensions, and packaging workflows, see [Build System](#14.1).

---

## 14.2 CI/CD Pipelines

LMCache relies on a suite of GitHub Actions workflows to manage continuous integration, multi-platform artifact generation, security scanning, and automated publishing [.github/workflows/test.yml:1-10](), [.github/workflows/codeql.yml:1-22](), [.github/workflows/cpu_device.yml:1-15](). Workflows are partitioned by responsibility—such as CPU unit tests, GPU device tests, and CLI artifact building—to optimize execution times [.github/workflows/test.yml:79-138](), [.github/workflows/build_cli_artifacts.yml:36-40](), [.github/workflows/cpu_device.yml:41-56]().

Title: CI/CD Workflow and Job Execution Hierarchy
```mermaid
graph TD
    subgraph Workflows[".github/workflows/ Files"]
        test_yml[".github/workflows/test.yml"]
        cpu_yml[".github/workflows/cpu_device.yml"]
        cli_yml[".github/workflows/build_cli_artifacts.yml"]
        codeql_yml[".github/workflows/codeql.yml"]
    end

    subgraph Workflow_Jobs["Workflow Jobs and Steps"]
        changes_job["changes"]
        test_job["test"]
        cpu_device_job["cpu-device-test"]
        cli_artifact_job["build-cli-artifacts"]
        codeql_job["analyze"]
    end

    test_yml --> changes_job
    changes_job --> test_job
    cpu_yml --> cpu_device_job
    cli_yml --> cli_artifact_job
    codeql_yml --> codeql_job
```
Sources: [.github/workflows/test.yml:29-84](), [.github/workflows/cpu_device.yml:41-88](), [.github/workflows/build_cli_artifacts.yml:36-40](), [.github/workflows/codeql.yml:24-32]()

For details, see [CI/CD Pipelines](#14.2).

---

## 14.3 Testing Infrastructure

The testing infrastructure runs unit, integration, and end-to-end correctness validations across multiple Python runtimes (3.10–3.14) and hardware backends [.github/workflows/test.yml:86-91](). Tests are organized under `tests/` using `pytest`, supporting device-specific markers (`cuda`, `musa`, `xpu`, `npu`, `neuron`, `rbln`) [.github/workflows/test.yml:137](). Specialized hooks and guards, such as `install_token_drop_allocator_adapter()` and `install_token_drop_prefix_caching_publication_guard()`, are validated in dedicated test modules like `tests/v1/test_token_drop_prefix_caching_publication_guard.py` [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-149](), [tests/v1/test_token_drop_prefix_caching_publication_guard.py:11-31]().

Sources: [.github/workflows/test.yml:131-197](), [lmcache/integration/vllm/experimental/token_drop_adapter.py:98-149](), [tests/v1/test_token_drop_prefix_caching_publication_guard.py:11-31]()

For details, see [Testing Infrastructure](#14.3).

---

## 14.4 Benchmarking Tools

LMCache provides a dedicated benchmarking suite (`benchmarks/`) along with CLI subcommands (`server_bench`, `engine_bench`, `l2_adapter_bench`, `quality_bench`) to evaluate serving performance, Time to First Token (TTFT), inter-token latency, and L2 storage backend throughput [docs/source/developer_guide/contributing.rst:1-127]().

Sources: [docs/source/developer_guide/contributing.rst:1-127]()

For details, see [Benchmarking Tools](#14.4).

---

## 14.5 Documentation, Examples and Community

Documentation is built using Sphinx with support for multi-language locales (such as `zh_CN`), structured design docs, and an extensive `examples/` catalog [docs/source/developer_guide/contributing.rst:1-127](). Additionally, the project incorporates agent skills under `.claude/.agents` and contribution guidelines to assist developers [docs/source/developer_guide/contributing.rst:1-127]().

Sources: [docs/source/developer_guide/contributing.rst:1-127]()

For details, see [Documentation, Examples and Community](#14.5).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build_rocm_wheel.sh](.github/scripts/build_rocm_wheel.sh)
- [.github/workflows/build_rocm_artifacts.yml](.github/workflows/build_rocm_artifacts.yml)
- [.github/workflows/nightly_build.yml](.github/workflows/nightly_build.yml)
- [.github/workflows/pr_full_build.yml](.github/workflows/pr_full_build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [csrc/musa/ac_dec_musa.mu](csrc/musa/ac_dec_musa.mu)
- [csrc/musa/ac_enc_musa.mu](csrc/musa/ac_enc_musa.mu)
- [csrc/musa/cachegen_kernels_musa.h](csrc/musa/cachegen_kernels_musa.h)
- [csrc/musa/cal_cdf_musa.mu](csrc/musa/cal_cdf_musa.mu)
- [csrc/musa/pybind_musa.mu](csrc/musa/pybind_musa.mu)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.standalone](docker/Dockerfile.standalone)
- [docker/README.md](docker/README.md)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [lmcache/v1/platform/devices/musa/device_ops.py](lmcache/v1/platform/devices/musa/device_ops.py)
- [pyproject.toml](pyproject.toml)
- [setup_extensions/build_profiles/musa.py](setup_extensions/build_profiles/musa.py)
- [tests/v1/platform/devices/musa/test_cachegen_musa.py](tests/v1/platform/devices/musa/test_cachegen_musa.py)
- [tests/v1/platform/test_device_ops.py](tests/v1/platform/test_device_ops.py)

</details>



This page details the LMCache build system, which compiles native C++/CUDA/ROCm/SYCL/MUSA/RBLN extensions, generates gRPC protocol buffer stubs, and packages the Python distribution. The build system implements a policy-driven extension build strategy, handling several distinct hardware platforms via dedicated build profiles under `setup_extensions/build_profiles/` [setup.py:2-7](). It manages declarative build dependencies via `pyproject.toml`, imperative setup logic via `setup.py`, binary wheel creation via `cibuildwheel`, and high-performance I/O through the Rust raw block backend crate [pyproject.toml:10-19](), [setup.py:62-90]().

Sources: `[setup.py:2-7]`, `[pyproject.toml:10-19]`

---

## Build System Overview and Configuration

LMCache uses a modular build configuration split across modern PEP 517 declarative metadata (`pyproject.toml`) and imperative compilation logic (`setup.py`) [setup.py:2-7](), [pyproject.toml:1-20]().

### Build Logic and Profile Resolution

The build script initializes a `BuildPolicy` instance via `setup_extensions` to resolve the active hardware compilation profile [setup.py:73-76](). Build dependencies and package metadata are loaded dynamically, and gRPC stubs are automatically generated prior to package distribution via the `_BuildPyWithGrpcStubs` build command hook [setup.py:62-71]().

Title: "LMCache Build Logic Flow Mapping to Code Entities"
```mermaid
graph TB
    subgraph Build_Entry_Points
        PyprojectToml["pyproject.toml"]
        SetupPy["setup.py"]
        BuildPolicy["setup_extensions.BuildPolicy"]
    end
    
    subgraph Profile_Selection
        Resolve["BuildPolicy.resolve_profile()"]
        CudaProf["setup_extensions/build_profiles/cuda.py"]
        RocmProf["setup_extensions/build_profiles/rocm.py"]
        SyclProf["setup_extensions/build_profiles/sycl.py"]
        MusaProf["setup_extensions/build_profiles/maca.py"]
        RblnProf["setup_extensions/build_profiles/rbln.py"]
        
        Resolve --> CudaProf
        Resolve --> RocmProf
        Resolve --> SyclProf
        Resolve --> MusaProf
        Resolve --> RblnProf
    end
    
    subgraph Extension_Modules
        COpsExt["ext_modules"]
    end
    
    subgraph Build_Outputs
        Wheel["Binary Wheel"]
        Sdist["Source Distribution"]
        
        COpsExt --> Wheel
        Wheel --> Sdist
    end
    
    SetupPy --> BuildPolicy
    BuildPolicy --> Resolve
    CudaProf --> COpsExt
    
    subgraph Version_Management
        ScmVersion["setuptools_scm"]
        VersionPy["lmcache/_version.py"]
        
        ScmVersion --> VersionPy
    end
    
    PyprojectToml --> ScmVersion
```
Sources: `[setup.py:2-7]`, `[setup.py:62-90]`, `[pyproject.toml:1-20]`

---

## Multi-Platform Extension Build Profiles

LMCache supports various hardware platforms through distinct build profiles managed by `setup_extensions/build_profiles/`.

| Platform | Environment Flag / Logic | Compiler | Key Features |
|----------|--------------------------|----------|--------------|
| **CUDA** | Default / `LMCACHE_CUDA_MAJOR` | `nvcc` | Automatic parallelism sizing (`resolve_build_parallelism`) and multiple compute capabilities [setup_extensions/build_profiles/cuda.py:60-95]() |
| **ROCm** | `BUILD_WITH_HIP=1` [.github/scripts/build_rocm_wheel.sh:67]() | `hipcc` [.github/scripts/build_rocm_wheel.sh:68]() | Automatic hipification of CUDA sources via `torch.utils.hipify` and symbol mapping patches [setup_extensions/build_profiles/rocm.py:27-104]() |
| **SYCL** | `BUILD_WITH_SYCL=1` [setup_extensions/build_profiles/sycl.py:34]() | `icpx` [setup_extensions/build_profiles/sycl.py:48]() | Intel XPU support, including `csrc/sycl` kernels, `-no-intel-lib` flag management, and host registration [setup_extensions/build_profiles/sycl.py:27-92]() |
| **MUSA** | `BUILD_WITH_MUSA=1` | `mcc` | Moore Threads support with dedicated wheel build pipelines [.github/scripts/build_musa_wheel.sh]() |
| **MACA** | `BUILD_WITH_MACA=1` [setup_extensions/build_profiles/maca.py:47]() | `maca-cxx` | MetaX MACA support using `torch.utils.cpp_extension.MACA_HOME` detection and cu-bridge wrapper [setup_extensions/build_profiles/maca.py:50-117]() |
| **RBLN** | `BUILD_WITH_RBLN=1` [.github/scripts/build_rbln_wheel.sh:59]() | `rbln-cxx` | Rebellions NPU support, using common C++ extensions linked against `torch-rbln` pinned PyTorch without custom backend extensions [.github/scripts/build_rbln_wheel.sh:1-122]() |

Sources: `[setup_extensions/build_profiles/cuda.py:60-95]`, `[setup_extensions/build_profiles/rocm.py:27-104]`, `[setup_extensions/build_profiles/sycl.py:27-92]`, `[setup_extensions/build_profiles/sycl.py:34-48]`, `[setup_extensions/build_profiles/maca.py:47-117]`, `[setup_extensions/build_profiles/rbln.py:47-49]`, `[.github/scripts/build_rocm_wheel.sh:67-68]`, `[.github/scripts/build_musa_wheel.sh]`, `[.github/scripts/build_rbln_wheel.sh:1-122]`

---

## gRPC Stub Generation

LMCache's multiprocessing transport layer relies on gRPC services for communication. To ensure that generated stubs are always up-to-date during distribution packaging without requiring developers to manually commit generated code, `setup.py` subclasses `setuptools.command.build_py.build_py` into `_BuildPyWithGrpcStubs` [setup.py:62-71]().

During the build execution, `_BuildPyWithGrpcStubs.run()` loads the protocol buffer generator script via `_load_proto_generator()` located at `lmcache/v1/multiprocess/transport/grpc_impl/_proto_gen/_generate.py` and executes code generation before standard package copying proceeds [setup.py:40-70]().

Title: "gRPC Stub Generation Data Flow"
```mermaid
graph TD
    SetupPy["setup.py"]
    BuildPy["_BuildPyWithGrpcStubs.run()"]
    CheckDist["Check distribution name"]
    LoadGen["_load_proto_generator()"]
    GenScript["lmcache/v1/multiprocess/transport/grpc_impl/_proto_gen/_generate.py"]
    ProtoDir["lmcache/v1/multiprocess/transport/grpc_impl/_proto_gen/"]
    SuperRun["super().run()"]

    SetupPy --> BuildPy
    BuildPy --> CheckDist
    CheckDist -- "If not lmcache-cli" --> LoadGen
    LoadGen --> GenScript
    GenScript --> ProtoDir
    ProtoDir --> SuperRun
    CheckDist -- "If lmcache-cli" --> SuperRun
```
Sources: `[setup.py:40-71]`, `[setup.py:62-71]`

---

## Binary Distribution and Wheel Builds

For automated releases, `cibuildwheel` and dedicated workflow scripts build binary wheels across multiple Python versions and Linux architectures [pyproject.toml:7-9](). Build isolation is enabled for standard wheels, locking specific build dependencies including `torch` versions in `pyproject.toml` [pyproject.toml:10-19](). 

Platform-specific CI scripts such as `.github/scripts/build_rocm_wheel.sh`, `.github/scripts/build_xpu_wheel.sh`, and `.github/scripts/build_rbln_wheel.sh` handle environment setup, compiler variables, and wheel repair using `auditwheel` [:.github/scripts/build_rocm_wheel.sh:1-88](), [.github/scripts/build_xpu_wheel.sh:105-124](), [.github/scripts/build_rbln_wheel.sh:70-74](). They exclude heavy runtime libraries (such as `libtorch`, `libc10`, `libsycl`, and compiler runtimes) so that the wheels bind directly against the host serving container's runtime environment [.github/scripts/build_xpu_wheel.sh:107-123](), [.github/scripts/build_rbln_wheel.sh:72-74]().

Sources: `[pyproject.toml:7-19]`, `[.github/scripts/build_rocm_wheel.sh:1-88]`, `[.github/scripts/build_xpu_wheel.sh:105-124]`, `[.github/scripts/build_rbln_wheel.sh:70-74]`

---

## Native Extension Modules (`csrc`)

The `csrc/` directory contains high-performance C++ and CUDA source files for memory allocation, quantization, Cascade-AC compression, and sequence chunking [setup_extensions/build_profiles/cuda.py:125-139](). These are compiled into `lmcache.cuda_ops`, `lmcache.xpu_ops`, or platform-specific extension modules [setup.py:102](), [setup_extensions/build_profiles/sycl.py:69-94]().

At runtime, the package initialization module `lmcache/__init__.py` detects the active hardware platform via `torch_device_type` and resolves device-specific operations via `resolve_device_ops()` [lmcache/__init__.py:7-28](). If compute libraries are absent, the package safely falls back to a CLI-only mode [lmcache/__init__.py:29-34]().

Title: "Runtime Native Extension Integration with Code Entities"
```mermaid
graph LR
    subgraph Platform_Detection
        Platform["lmcache.v1.platform"]
        TorchDev["torch_dev / torch_device_type"]
        ResolveOps["resolve_device_ops()"]
    end
    
    subgraph Initialization
        InitPy["lmcache/__init__.py"]
        DeviceOps["device_ops"]
    end
    
    subgraph Compiled_Extensions
        COps["lmcache.cuda_ops / lmcache.xpu_ops"]
    end
    
    Platform --> TorchDev
    TorchDev --> ResolveOps
    ResolveOps --> DeviceOps
    DeviceOps --> InitPy
    COps -.-> DeviceOps
```
Sources: `[lmcache/__init__.py:7-34]`, `[setup_extensions/build_profiles/cuda.py:125-139]`, `[setup_extensions/build_profiles/sycl.py:69-94]`

---

## Rust Raw Block Backend Crate

LMCache incorporates a Rust-based raw block backend located under `rust/` for high-performance direct I/O operations on block storage devices. This module interfaces with Python through PyO3 bindings (`lmcache_rust_raw_block_io`) [rust/raw_block/src/lib.rs:4-17]().

The Rust crate implements direct block device access with optional `O_DIRECT` support and `io_uring` asynchronous submission and completion queues managed by dedicated worker threads [rust/raw_block/src/lib.rs:8-17](). The Python storage backend plugin leverages `RawBlockDevice` to coordinate alignment constraints, header sizes, and buffer registration with `io_uring` [rust/raw_block/src/lib.rs:14-17](), [tests/v1/storage_backend/test_raw_block_queue_pressure.py:23-29]().

Title: "Rust Raw Block Backend Data Flow"
```mermaid
graph TD
    PythonApp["Python Client"]
    RawBlockL2Adapter["RawBlockL2Adapter"]
    RawBlockCore["RawBlockDevice"]
    RustModule["lmcache_rust_raw_block_io"]
    LinuxKernel["Linux Kernel / io_uring"]
    BlockDevice["Block Device /dev/nvmeXnY"]

    PythonApp --> RawBlockL2Adapter
    RawBlockL2Adapter --> RawBlockCore
    RawBlockCore -- "PyO3 FFI Calls" --> RustModule
    RustModule -- "io_uring / pread / pwrite" --> LinuxKernel
    LinuxKernel --> BlockDevice

    subgraph Async_io_uring_Execution
        RustModule -- "SQE Submission" --> IoUring["io_uring"]
        IoUring -- "Completion" --> LinuxKernel
    end
```
Sources: `[rust/raw_block/src/lib.rs:4-17]`, `[rust/raw_block/README.md:4-11]`, `[tests/v1/storage_backend/test_raw_block_queue_pressure.py:23-29]`

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/classify_runner_failure.py](.github/scripts/classify_runner_failure.py)
- [.github/workflows/actionlint.yml](.github/workflows/actionlint.yml)
- [.github/workflows/build_cli_artifacts.yml](.github/workflows/build_cli_artifacts.yml)
- [.github/workflows/build_cpu_artifacts.yml](.github/workflows/build_cpu_artifacts.yml)
- [.github/workflows/build_rbln_artifacts.yml](.github/workflows/build_rbln_artifacts.yml)
- [.github/workflows/code_quality_checks.yml](.github/workflows/code_quality_checks.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cpu_device.yml](.github/workflows/cpu_device.yml)
- [.github/workflows/cpu_device_rerun.yml](.github/workflows/cpu_device_rerun.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [lmcache/integration/vllm/experimental/token_drop_adapter.py](lmcache/integration/vllm/experimental/token_drop_adapter.py)
- [tests/ci/test_classify_runner_failure.py](tests/ci/test_classify_runner_failure.py)
- [tests/v1/test_token_drop_prefix_caching_publication_guard.py](tests/v1/test_token_drop_prefix_caching_publication_guard.py)

</details>



This page documents the GitHub Actions workflows, automated validation logic, artifact compilation pipelines, and end-to-end (e2e) helper scripts that handle continuous integration, testing, code quality enforcement, and package publishing for LMCache.

---

## 1. Workflow Ecosystem and Trigger Architecture

LMCache employs a modular set of GitHub Actions workflows triggered by pull requests, pushes to development and release branches (`dev`, `release-**`), scheduled cron jobs, or manual dispatches [.github/workflows/test.yml:3-11](), [.github/workflows/cpu_device.yml:6-27](), [.github/workflows/code_quality_checks.yml:3-6](). Change detection filters using `dorny/paths-filter` are deployed across workflows to selectively execute or skip jobs when unrelated file paths are modified [.github/workflows/test.yml:46-78](), [.github/workflows/cpu_device.yml:63-84]().

Title: "Workflow Trigger and Code Entity Topology"
```mermaid
flowchart TD
    subgraph "Triggers"
        push_event["push_event"]
        pr_event["pull_request_event"]
        dispatch_event["workflow_dispatch"]
    end

    subgraph "Workflows & Modules"
        test_yml["test.yml"]
        cpu_device_yml["cpu_device.yml"]
        cpu_rerun_yml["cpu_device_rerun.yml"]
        code_quality_yml["code_quality_checks.yml"]
        codeql_yml["codeql.yml"]
        build_cli_yml["build_cli_artifacts.yml"]
        build_rbln_yml["build_rbln_artifacts.yml"]
    end

    subgraph "Python Scripts & Helpers"
        classify_script["classify_runner_failure.py"]
        classifier_test["test_classify_runner_failure.py"]
        token_drop_adapter["token_drop_adapter.py"]
    end

    push_event --> test_yml
    pr_event --> test_yml
    pr_event --> cpu_device_yml
    pr_event --> code_quality_yml
    pr_event --> codeql_yml
    pr_event --> build_cli_yml
    pr_event --> build_rbln_yml
    dispatch_event --> cpu_device_yml

    cpu_device_yml -.->|workflow_run completed| cpu_rerun_yml
    cpu_rerun_yml --> classify_script
    classifier_test --> classify_script
```
Sources: [.github/workflows/test.yml:3-78](), [.github/workflows/cpu_device.yml:6-84](), [.github/workflows/cpu_device_rerun.yml:12-16](), [.github/scripts/classify_runner_failure.py:1-19](), [tests/ci/test_classify_runner_failure.py:1-21]()

---

## 2. Testing and Rerun Classification Workflows

### Standard Test Suite (`test.yml`)
The main test workflow executes unit tests across multiple Python versions and specialized native connector tests [.github/workflows/test.yml:1-198]().
- **Matrix Configuration**: Runs on `ubuntu-24.04` across Python versions `3.11`, `3.12`, `3.13`, and `3.14` [.github/workflows/test.yml:83-94]().
- **CPU Unit Tests**: Executes `pytest -m "not (cuda or musa or xpu or npu or neuron or rbln)"` with `RUN_DEVDAX_L1_INTEGRATION="1"` and `RUN_DAX_L2_INTEGRATION="1"` [.github/workflows/test.yml:131-138]().
- **Native Connector Validation**: Includes specialized legs like `hf3fs-native-tests` running `tests/native/storage_backends/hf3fs/run_tests.py` [.github/workflows/test.yml:139-160]() and token-dropping allocation tests against pinned vLLM versions [.github/workflows/test.yml:161-198]().

Sources: [.github/workflows/test.yml:1-198]()

### CPU Device Tests and Runner Rerun Recovery (`cpu_device.yml` / `cpu_device_rerun.yml`)
Performs CPU-only device verification combining server benchmarks and vLLM e2e tests [.github/workflows/cpu_device.yml:1-175](). Because GitHub-hosted runners occasionally lose communication before LMCache steps execute, a dedicated recovery workflow `CPU Device Tests rerun` (`cpu_device_rerun.yml`) monitors completed runs [.github/workflows/cpu_device_rerun.yml:1-16](). 

The recovery logic invokes `.github/scripts/classify_runner_failure.py` via `classify` jobs [.github/workflows/cpu_device_rerun.yml:31-97](), checking step markers defined in `EXECUTING_STEP_MARKERS` [.github/scripts/classify_runner_failure.py:47-58]() and pre-work step markers in `PREPARATORY_STEP_MARKERS` [.github/scripts/classify_runner_failure.py:74-81]() to ensure jobs are only rerun when failure happens during preparatory setup (e.g., checkout/runner drops) and no actual LMCache test work has started.

Title: "Runner Failure Classification and Rerun Data Flow"
```mermaid
flowchart TD
    subgraph "GitHub Actions API"
        run_json["run.json"]
        jobs_json["jobs.json"]
        annotations_json["annotations.json"]
    end

    subgraph "Classification Engine"
        classify_py["classify_runner_failure.py"]
        classifier_module["classify() function"]
        decision_json["decision.json"]
    end

    subgraph "Action Execution"
        rerun_step["Rerun the classified job"]
        github_api["POST /repos/{repo}/actions/jobs/{id}/rerun"]
    end

    run_json --> classify_py
    jobs_json --> classify_py
    annotations_json --> classify_py
    
    classify_py --> classifier_module
    classifier_module --> decision_json
    decision_json --> rerun_step
    rerun_step --> github_api
```
Sources: [.github/workflows/cpu_device_rerun.yml:50-117](), [.github/scripts/classify_runner_failure.py:1-136]()

Sources: [.github/workflows/cpu_device.yml:1-175](), [.github/workflows/cpu_device_rerun.yml:1-117](), [.github/scripts/classify_runner_failure.py:1-136](), [tests/ci/test_classify_runner_failure.py:1-195]()

---

## 3. Artifact Building Workflows

### CLI Artifacts (`build_cli_artifacts.yml`)
Builds the pure-Python `lmcache-cli` wheel [.github/workflows/build_cli_artifacts.yml:1-100]().
- **Constraints**: Asserts that no compiled shared libraries (`.so`, `.pyd`) exist in the wheel via `unzip -l` checks [.github/workflows/build_cli_artifacts.yml:71-75]().
- **Safety Assertions**: Confirms `lmcache.cuda_ops` remains unimportable and exercises slim-supported subcommands (`mock`, `kvcache`, `describe`, `ping`, `query`, `bench`, `tool`, `trace`) [.github/workflows/build_cli_artifacts.yml:80-95]().

Sources: [.github/workflows/build_cli_artifacts.yml:1-100]()

### RBLN NPU Artifacts (`build_rbln_artifacts.yml`)
Builds the Rebellions RBLN NPU wheel inside a `manylinux_2_34` container environment (`quay.io/pypa/manylinux_2_34_x86_64`) [.github/workflows/build_rbln_artifacts.yml:1-140]().
- **Build Integration**: Compiles against `TORCH_RBLN_VERSION` (pinning the corresponding torch ABI) and executes `.github/scripts/build_rbln_wheel.sh` [.github/workflows/build_rbln_artifacts.yml:47-105]().
- **Smoke-Check**: Installs the resulting wheel alongside `torch-rbln` in a virtual environment to verify symbol availability (`lmcache.lmcache_native.TransferDirection`) [.github/workflows/build_rbln_artifacts.yml:108-132]().

Sources: [.github/workflows/build_rbln_artifacts.yml:1-140]()

---

## 4. Code Quality and Security Analysis

### Code Quality Checks (`code_quality_checks.yml` / `actionlint.yml`)
- **Pre-commit Linter**: Runs linters, formatters, spelling checks, and static analysis via `pre-commit/action` across all files [.github/workflows/code_quality_checks.yml:16-70]().
- **ActionLint**: Validates GitHub Actions workflow YAML files using a custom container image built from `.github/workflows/actionlint.dockerfile` [.github/workflows/actionlint.yml:1-51]().

Sources: [.github/workflows/code_quality_checks.yml:1-70](), [.github/workflows/actionlint.yml:1-51]()

### CodeQL Advanced (`codeql.yml`)
Executes automated static application security testing (SAST) [.github/workflows/codeql.yml:1-114]().
- **Languages Analyzed**: Evaluates `actions` and `python` codebases on a weekly cron schedule (`29 4 * * 0`) and on pull requests targeting `dev` [.github/workflows/codeql.yml:14-22](), [.github/workflows/codeql.yml:48-55]().
- **Analysis Integration**: Initializes CodeQL analysis using `github/codeql-action/init` and uploads scan results via `github/codeql-action/analyze` [.github/workflows/codeql.yml:83-114]().

Sources: [.github/workflows/codeql.yml:1-114]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/README.md](.buildkite/k3_tests/README.md)
- [.buildkite/k3_tests/amd/BK_WEB_SETUP.md](.buildkite/k3_tests/amd/BK_WEB_SETUP.md)
- [.buildkite/k3_tests/amd/filter.sh](.buildkite/k3_tests/amd/filter.sh)
- [.buildkite/k3_tests/multiprocess/BK_WEB_SETUP.md](.buildkite/k3_tests/multiprocess/BK_WEB_SETUP.md)
- [.buildkite/k3_tests/multiprocess/pipeline.yml](.buildkite/k3_tests/multiprocess/pipeline.yml)
- [.buildkite/k3_tests/multiprocess/scripts/run-single-test.sh](.buildkite/k3_tests/multiprocess/scripts/run-single-test.sh)
- [.buildkite/k3_tests/musa/BK_WEB_SETUP.md](.buildkite/k3_tests/musa/BK_WEB_SETUP.md)
- [.buildkite/k3_tests/rbln/BK_WEB_SETUP.md](.buildkite/k3_tests/rbln/BK_WEB_SETUP.md)
- [.buildkite/k3_tests/rbln/filter.sh](.buildkite/k3_tests/rbln/filter.sh)
- [.buildkite/k3_tests/xpu/filter.sh](.buildkite/k3_tests/xpu/filter.sh)
- [.buildkite/k3_tests/xpu/multiprocess/pipeline.yml](.buildkite/k3_tests/xpu/multiprocess/pipeline.yml)
- [.buildkite/k3_tests/xpu/unittests/BK_WEB_SETUP.md](.buildkite/k3_tests/xpu/unittests/BK_WEB_SETUP.md)
- [.buildkite/k3_tests/xpu/unittests/pipeline.yml](.buildkite/k3_tests/xpu/unittests/pipeline.yml)
- [.buildkite/metax/BK_WEB_SETUP.md](.buildkite/metax/BK_WEB_SETUP.md)
- [.buildkite/metax/common-setup.sh](.buildkite/metax/common-setup.sh)
- [.buildkite/metax/pipeline.yml](.buildkite/metax/pipeline.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/coding_standards.md](docs/coding_standards.md)
- [tests/import_utils.py](tests/import_utils.py)
- [tests/v1/multiprocess/transport/test_proto_generator.py](tests/v1/multiprocess/transport/test_proto_generator.py)
- [tests/v1/test_memory_allocator_import_surface.py](tests/v1/test_memory_allocator_import_surface.py)
- [tests/v1/test_unified_sglang_kv_adapter.py](tests/v1/test_unified_sglang_kv_adapter.py)
- [tools/check_test_imports.py](tools/check_test_imports.py)

</details>



## Purpose and Scope

The LMCache testing infrastructure provides a robust framework for validating KV cache management across diverse storage backends (CPU, Disk, Redis, P2P, NIXL) and serving engine integrations (vLLM, SGLang, TRT-LLM). It encompasses pytest organization under `tests/`, native C++ tests without Python dependencies, static import safety verification tools, and a comprehensive Buildkite CI harness (`k3`) utilizing physical accelerators (CUDA, XPU, AMD, MUSA, RBLN) to verify performance and correctness in production-like environments [tests/README.md:1-23](), [.buildkite/k3_tests/multiprocess/pipeline.yml:1-7](), [.buildkite/k3_tests/xpu/multiprocess/pipeline.yml:1-12]().

Sources: `[tests/README.md:1-23]`, `[.buildkite/k3_tests/multiprocess/pipeline.yml:1-7]`, `[.buildkite/k3_tests/xpu/multiprocess/pipeline.yml:1-12]`.

## Test Organization and pytest Structure (`tests/`)

LMCache organizes tests into specialized hierarchies under the `tests/` directory to ensure component isolation, strict import separation, and integration fidelity [tests/README.md:5-23](), [tests/import_utils.py:1-59]().

| Test Category | Location | Purpose |
|--------------|----------|---------|
| **Unit & V1 Tests** | `tests/v1/` | Validates core v1 abstractions, memory allocators (`tests/v1/test_memory_allocator_import_surface.py`), and platform ops [tests/README.md:15-21](), [tests/v1/test_memory_allocator_import_surface.py:36-54](). |
| **Native C++ Tests** | `tests/native/` | Runs compiled C++ storage backend tests (e.g. `Hf3fsConnector`) against mock SDKs under ASan/UBSan [tests/native/storage_backends/hf3fs/run_tests.py:1-14](). |
| **Multiprocess Tests** | `tests/v1/multiprocess/` | Validates multiprocess runtime behavior, IPC primitives, and protocol code generation (`tests/v1/multiprocess/transport/test_proto_generator.py`) [tests/README.md:19-20](), [tests/v1/multiprocess/transport/test_proto_generator.py:27-49](). |
| **Adapter Contract Tests** | `tests/` | Server-free contract testing for serving engines such as SGLang (`tests/v1/test_unified_sglang_kv_adapter.py`) [tests/v1/test_unified_sglang_kv_adapter.py:1-15](). |
| **CLI & Tools** | `tests/cli()`, `tests/tools/` | Tests CLI command invocations, AST import rules (`tools/check_test_imports.py`), and administrative diagnostics [tests/README.md:10-14](), [tools/check_test_imports.py:1-30](). |

To prevent checkout path pollution and leakage of development roots into test environments, tests rely on `tests/import_utils.py` and static AST checkers (`tools/check_test_imports.py`) enforced via pre-commit hooks [tests/import_utils.py:1-59](), [tools/check_test_imports.py:21-49](), [.pre-commit-config.yaml:22-27]().

Sources: `[tests/README.md:5-23]`, `[tests/import_utils.py:1-60]`, `[tools/check_test_imports.py:21-49]`, `[.pre-commit-config.yaml:22-27]`, `[tests/v1/test_memory_allocator_import_surface.py:36-54]`.

## Native C++ Tests (`tests/native/`)

LMCache includes native C++ regression tests that compile directly without requiring the full Python extension wrapper or external storage daemons. For instance, the HF3FS storage connector tests compile `csrc/storage_backends/hf3fs/connector.cpp` alongside an SDK double (`tests/native/storage_backends/hf3fs/hf3fs_mock.cpp`) and run under AddressSanitizer and UndefinedBehaviorSanitizer [tests/native/storage_backends/hf3fs/run_tests.py:1-14](), [tests/native/storage_backends/hf3fs/hf3fs_mock.cpp:1-19]().

### Native Test Execution Flow

Diagram: NativeTestExecutionFlow bridging script execution to native C++ binaries and mock namespaces.
```mermaid
graph TD
    RunPy["tests/native/storage_backends/hf3fs/run_tests.py"] --> BuildBin["g++ -fsanitize=address,undefined"]
    BuildBin --> ConnectorCpp["csrc/storage_backends/hf3fs/connector.cpp"]
    BuildBin --> MockCpp["tests/native/storage_backends/hf3fs/hf3fs_mock.cpp"]
    BuildBin --> TestCpp["tests/native/storage_backends/hf3fs/test_roundtrip.cpp"]
    TestCpp -- "Executes" --> Binary["test_roundtrip binary"]
    Binary -- "Validates Lifecycle" --> MockObs["hf3fs_mock namespace counters"]
```
Sources: `[tests/native/storage_backends/hf3fs/run_tests.py:30-75]`, `[tests/native/storage_backends/hf3fs/hf3fs_mock.cpp:14-19]`, `[tests/native/storage_backends/hf3fs/test_roundtrip.cpp:48-64]`.

## Buildkite K3 Harness and Pipelines

LMCache uses Buildkite and Kubernetes (`k3`) to execute distributed multiprocess and device-specific test pipelines across various hardware architectures (CUDA, XPU, AMD, MUSA, RBLN). Workloads are orchestrated via scripts under `.buildkite/k3_tests/multiprocess/scripts/run-single-test.sh` [.buildkite/k3_tests/multiprocess/scripts/run-single-test.sh:1-42]().

### Pipeline Matrix and Configurations
- **Unit & Device Pipelines**: Run targeted test suites for CPU, Intel XPU (`.buildkite/k3_tests/xpu/unittests/pipeline.yml`), AMD ROCm, MUSA, and RBLN [AGENTS.md:96-128](), [.buildkite/k3_tests/xpu/unittests/pipeline.yml:1-10]().
- **Multiprocess Pipelines**: Execute integration workloads across `inline` and `shm` transports, evaluating hybrid models (GDN, Mamba, SWA), disaggregated prefill, lazy offload, and full-attention correctness [.buildkite/k3_tests/multiprocess/pipeline.yml:1-75](), [.buildkite/k3_tests/xpu/multiprocess/pipeline.yml:60-182](), [.buildkite/k3_tests/multiprocess/scripts/run-single-test.sh:44-135]().

### Multiprocess Test Architecture and Code Mapping

Diagram: MultiprocessTestArchitecture bridging pipeline definitions to runtime orchestration classes (`run-single-test.sh`, `MPCacheServer`, `LMCacheMPConnector`).
```mermaid
graph TD
    subgraph "Buildkite K3 Pipeline"
        Pipeline["pipeline.yml"] --> PodSpec["x-pod-1gpu / x-pod-1xpu / x-pod-2xpu"]
    end

    subgraph "Runtime Orchestration"
        PodSpec --> RunScript[".buildkite/k3_tests/multiprocess/scripts/run-single-test.sh"]
        RunScript --> EngineSh["engines/vllm.sh or engines/sglang.sh"]
        EngineSh -- "Spawns Server" --> MPServer["lmcache.v1.multiprocess.server.MPCacheServer"]
        EngineSh -- "Spawns Worker" --> VLLMWorker["lmcache.integration.vllm.LMCacheMPConnector"]
    end

    subgraph "Verification & Storage"
        VLLMWorker -- "Engine-Driven / LMCache-Driven" --> MPServer
        MPServer -- "Tiered Backend" --> StorageTier["lmcache.v1.distributed.storage_manager.DistributedStorageManager"]
    end
```
Sources: `[.buildkite/k3_tests/multiprocess/pipeline.yml:1-75]`, `[.buildkite/k3_tests/xpu/multiprocess/pipeline.yml:13-60]`, `[.buildkite/k3_tests/multiprocess/scripts/run-single-test.sh:1-55]`, `[.buildkite/k3_tests/xpu/multiprocess/pipeline.yml:60-182]`.

## Test Utilities, Mocks, and Rules

Contributors and CI workflows must adhere to established testing guidelines and pre-commit checks (`.pre-commit-config.yaml`):
1. **No Hardcoded Device APIs**: Avoid direct calls to `torch.cuda.*` or `torch.device("cuda")` in generic test logic; use `lmcache.torch_dev` and platform abstractions [tests/README.md:39-52](), [.pre-commit-config.yaml:10-21]().
2. **Pytest Markers**: Gate accelerator-specific tests with appropriate pytest marks defined in configuration (`@pytest.mark.cuda`, `@pytest.mark.xpu`, `@pytest.mark.musa`) [tests/README.md:53-70]().
3. **Static Import Guardrails**: CI enforces static checks via `tools/check_test_imports.py` to prevent incorrect checkout path injection and ensure clean package boundaries [tools/check_test_imports.py:1-40](), [.pre-commit-config.yaml:22-27]().

Sources: `[AGENTS.md:51-110]`, `[tests/README.md:26-70]`, `[tools/check_test_imports.py:1-40]`, `[.pre-commit-config.yaml:1-27]`.

---

# Page: Benchmarking Tools

# Benchmarking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/bench-quality/SKILL.md](.claude/skills/bench-quality/SKILL.md)
- [docs/design/cli/commands/bench/quality_bench/bench-quality.md](docs/design/cli/commands/bench/quality_bench/bench-quality.md)
- [lmcache/cli/commands/bench/l2_adapter_bench/command.py](lmcache/cli/commands/bench/l2_adapter_bench/command.py)
- [lmcache/cli/commands/bench/server_bench/helpers.py](lmcache/cli/commands/bench/server_bench/helpers.py)
- [lmcache/integration/vllm/mp_lookup_state.py](lmcache/integration/vllm/mp_lookup_state.py)
- [lmcache/usage_telemetry/messages.py](lmcache/usage_telemetry/messages.py)
- [lmcache/v1/multiprocess/config.py](lmcache/v1/multiprocess/config.py)
- [lmcache/v1/multiprocess/modules/blend/matcher.py](lmcache/v1/multiprocess/modules/blend/matcher.py)
- [lmcache/v1/multiprocess/modules/blend/module.py](lmcache/v1/multiprocess/modules/blend/module.py)
- [lmcache/v1/multiprocess/modules/blend/store.py](lmcache/v1/multiprocess/modules/blend/store.py)
- [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py](lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py)
- [lmcache/v1/multiprocess/session.py](lmcache/v1/multiprocess/session.py)
- [tests/cli/commands/bench/l2_adapter_bench/test_warmup.py](tests/cli/commands/bench/l2_adapter_bench/test_warmup.py)
- [tests/cli/commands/bench/test_server_bench_cases.py](tests/cli/commands/bench/test_server_bench_cases.py)
- [tests/v1/multiprocess/test_blend_matcher.py](tests/v1/multiprocess/test_blend_matcher.py)

</details>



This wiki page documents the benchmarking infrastructure within the LMCache codebase `[docs/source/cli/bench.rst:6-24]()`. The scope encompasses the user-facing command-line interface (CLI) benchmarking subcommands (`engine`, `server`, `l2`, `quality`, and `trace-analyze`) under `lmcache bench` `[docs/source/cli/bench.rst:6-34]()` and the specialized evaluation suites located in the `benchmarks/` directory (`long_doc_qa`, `multi_round_qa`, `rag`, `storage_backend_io`, and microbenchmarks). These tools evaluate LLM serving engine performance under various KV cache reuse patterns, multiprocess cache server interactions, and storage backend I/O throughput.

Sources: `[docs/source/cli/bench.rst:6-34]()`

---

## `lmcache bench` CLI Subcommands

The `lmcache bench` command exposes distinct subcommands targeting different layers of the execution stack `[docs/source/cli/bench.rst:6-29]()`.

```mermaid
graph TD
    A["UserCLI: lmcache bench"] --> B["EngineBench: lmcache bench engine"]
    A --> C["ServerBench: lmcache bench server"]
    A --> D["L2Bench: lmcache bench l2"]
    A --> E["QualityBench: lmcache bench quality"]
    A --> F["TraceAnalysis: lmcache bench trace-analyze"]
    
    B --> B1["ConfigResolver: parse_args_to_config (lmcache/cli/commands/bench/engine_bench/config.py)"]
    B --> B2["AsyncSender: RequestSender (lmcache/cli/commands/bench/engine_bench/request_sender.py)"]
    B --> B3["WorkloadRunner: BaseWorkload (lmcache/cli/commands/bench/engine_bench/workloads/base.py)"]

    C --> C1["ArgumentRegistry: add_server_arguments (lmcache/cli/commands/bench/server_bench/command.py)"]
    C --> C2["ClientManager: ServerBenchClient (lmcache/cli/commands/bench/server_bench/client.py)"]
    C --> C3["TestCase: BaselineBenchCase (lmcache/cli/commands/bench/server_bench/cases/baseline.py)"]

    D --> D1["ArgumentRegistry: add_l2_arguments (lmcache/cli/commands/bench/l2_adapter_bench/command.py)"]
    D --> D2["ExecutionOrchestrator: run_l2_adapter_bench (lmcache/cli/commands/bench/l2_adapter_bench/command.py)"]
```
**Diagram: `lmcache bench` CLI Subcommands Mapped to Code Entities**

Sources: `[docs/source/cli/bench.rst:6-29]()`, `[lmcache/cli/commands/bench/engine_bench/config.py]()`, `[lmcache/cli/commands/bench/engine_bench/request_sender.py]()`, `[lmcache/cli/commands/bench/engine_bench/workloads/base.py]()`, `[lmcache/cli/commands/bench/server_bench/command.py]()`, `[lmcache/cli/commands/bench/server_bench/client.py]()`, `[lmcache/cli/commands/bench/server_bench/cases/baseline.py]()`, `[lmcache/cli/commands/bench/l2_adapter_bench/command.py]()`

---

### `engine` Benchmarking (`lmcache bench engine`)

The `lmcache bench engine` subcommand measures sustained performance against an OpenAI-compatible inference engine (e.g., vLLM) `[docs/source/cli/bench.rst:35-46]()`. It captures Time To First Token (TTFT), decoding speed, request throughput, and answer correctness (`rag-qa-quality`) `[docs/source/cli/bench.rst:45-51]()`.

#### Configuration and Orchestration
* **`EngineBenchConfig`**: Holds general parameters like `engine_url`, `model`, `workload`, `kv_cache_volume_gb`, `tokens_per_gb_kvcache`, and `warmup_policy` `[lmcache/cli/commands/bench/engine_bench/config.py:46-81]()`.
* **`RequestSender`**: Manages asynchronous Server-Sent Events (SSE) streaming via `AsyncOpenAI`, computing TTFT from the first non-empty content or reasoning text, measuring decode speed, and invoking `on_finished` callbacks `[lmcache/cli/commands/bench/engine_bench/request_sender.py:77-164]()`.
* **`BaseWorkload`**: Abstract base class for concrete workload execution loops `[docs/design/cli/commands/bench/engine_bench/bench-engine.md:157-160]()`. Supported workloads include `kv-tier-pressure`, `long-doc-permutator`, `long-doc-qa`, `multi-round-chat`, `prefix-suffix-tuner`, `rag-qa-quality`, and `random-prefill` `[lmcache/cli/commands/bench/engine_bench/command.py:109-117]()`.

Sources: `[docs/source/cli/bench.rst:35-51]()`, `[lmcache/cli/commands/bench/engine_bench/config.py:46-81]()`, `[lmcache/cli/commands/bench/engine_bench/request_sender.py:77-164]()`, `[lmcache/cli/commands/bench/engine_bench/command.py:109-117]()`

---

### `server` Benchmarking (`lmcache bench server`)

The `lmcache bench server` subcommand runs end-to-end sanity tests against a running LMCache Multi-Process (MP) cache server using ZMQ and HTTP `[docs/source/cli/bench.rst:17-20]()`. It exercises the data path: `LOOKUP`, `QUERY_PREFETCH_STATUS`, `RETRIEVE`, `STORE`, and HTTP `CHECKSUM` validation `[lmcache/cli/commands/bench/server_bench/command.py:10-16]()`.

```mermaid
graph TD
    A["CLI Entry: run_server_bench (lmcache/cli/commands/bench/server_bench/command.py)"] --> B["Client Init: ServerBenchClient (lmcache/cli/commands/bench/server_bench/client.py)"]
    B --> C["Execution Case: BaselineBenchCase (lmcache/cli/commands/bench/server_bench/cases/baseline.py)"]
    C --> D["Token Builder: _build_token_ids (lmcache/cli/commands/bench/server_bench/helpers.py)"]
    C --> E["Key Builder: _make_key (lmcache/cli/commands/bench/server_bench/helpers.py)"]
    C --> F["RPC Transport: RequestClient (lmcache/v1/multiprocess/transport/base.py)"]
    C --> G["Buffer Manager: KVCacheBuffers (lmcache/cli/commands/bench/server_bench/buffers.py)"]
```
**Diagram: `lmcache bench server` Data Flow Mapped to Code Entities**

#### Key Components and Data Structures
* **Argument Parsing**: `add_server_arguments` registers options such as `--rpc-url`, `--mode` (`cpu`/`gpu`), `--transfer-mode`, `--tp-size`, and `--kvcache-shape-spec` `[lmcache/cli/commands/bench/server_bench/arguments.py:20-128]()`.
* **`ServerBenchClient`**: Manages mock workers, KV buffer allocations via `KVCacheBuffers`, and connection state `[lmcache/cli/commands/bench/server_bench/client.py:190-204]()`.
* **Data Structures**: `LookupResult`, `TransferResult`, and `RequestContext` encapsulate run outcomes and token/block geometry `[lmcache/cli/commands/bench/server_bench/client.py:67-179]()`.
* **Low-Level Helpers**: `_build_token_ids`, `_make_key`, `_send_lookup`, and `_poll_prefetch_status` handle RPC interactions `[lmcache/cli/commands/bench/server_bench/helpers.py:80-150]()`.

Sources: `[docs/source/cli/bench.rst:17-20]()`, `[lmcache/cli/commands/bench/server_bench/command.py:10-29]()`, `[lmcache/cli/commands/bench/server_bench/client.py:67-204]()`, `[lmcache/cli/commands/bench/server_bench/helpers.py:80-150]()`, `[lmcache/cli/commands/bench/server_bench/arguments.py:20-128]()`, `[lmcache/cli/commands/bench/server_bench/buffers.py:27-130]()`

---

### `l2` Benchmarking (`lmcache bench l2`)

The `lmcache bench l2` subcommand profiles L2 storage adapters directly for store, lookup, and load operations `[docs/source/cli/bench.rst:21-23]()`.

```mermaid
graph TD
    A["CLIParser: add_l2_arguments (lmcache/cli/commands/bench/l2_adapter_bench/command.py)"] --> B["Orchestrator: run_l2_adapter_bench (lmcache/cli/commands/bench/l2_adapter_bench/command.py)"]
    B --> C["Data Prep: make_object_keys & make_memory_objects (lmcache/cli/commands/bench/l2_adapter_bench/data.py)"]
    B --> D["Runners: bench_store, bench_lookup, bench_load (lmcache/cli/commands/bench/l2_adapter_bench/runner.py)"]
    D --> E["Statistics: BenchResult (lmcache/cli/commands/bench/l2_adapter_bench/result.py)"]
```
**Diagram: `lmcache bench l2` Architecture Mapped to Code Entities**

#### Key Components
* **Argument Parsing**: `add_l2_arguments` registers options like `--l2-adapter`, `--num-keys`, `--in-flight`, `--data-size-kb`, and `--rounds` `[lmcache/cli/commands/bench/l2_adapter_bench/command.py:29-178]()`.
* **Execution Orchestrator**: `run_l2_adapter_bench` instantiates adapters, builds test tensors via `make_aligned_tensor` and `make_memory_objects` `[lmcache/cli/commands/bench/l2_adapter_bench/data.py:28-162]()`, and dispatches operations through `bench_store`, `bench_lookup`, and `bench_load` `[lmcache/cli/commands/bench/l2_adapter_bench/runner.py:134-335]()`.
* **Aggregated Statistics**: `BenchResult` computes percentiles, throughput in MB/s, key rates, and error counts across rounds `[lmcache/cli/commands/bench/l2_adapter_bench/result.py:32-191]()`.
* **Profiling**: Integrated support for capturing CPU profiles as SVG flame graphs via `--flamegraph` `[lmcache/cli/commands/bench/l2_adapter_bench/command.py:138-176]()`.

Sources: `[docs/source/cli/bench.rst:21-23]()`, `[lmcache/cli/commands/bench/l2_adapter_bench/command.py:29-204]()`, `[lmcache/cli/commands/bench/l2_adapter_bench/data.py:28-162]()`, `[lmcache/cli/commands/bench/l2_adapter_bench/runner.py:134-335]()`, `[lmcache/cli/commands/bench/l2_adapter_bench/result.py:32-191]()`

---

### `quality` and `trace-analyze` Subcommands

* **`quality`**: Two-stage subcommand (`run` and `analyze`) that checks whether changes in serving configurations (such as quantization or CacheBlend KV reuse) alter model outputs against a reference dataset, returning a `PASS` / `FAIL` / `UNDERPOWERED` / `INVALID` verdict `[docs/source/cli/bench.rst:25-29]()`.
* **`trace-analyze`**: Performs offline replay of recorded request traces through a simulated cache to analyze prefix and CacheBlend hit tokens over capacity and chunk-size grids, exporting an HTML report `[docs/source/cli/bench.rst:30-34]()`.

Sources: `[docs/source/cli/bench.rst:25-34]()`

---

## Standalone `benchmarks/` Suite

The repository includes a standalone `benchmarks/` suite for specialized evaluation of storage I/O and specific NLP workload patterns.

```mermaid
graph TD
    A["StandaloneSuite: benchmarks/"] --> B["StorageIO: benchmarks/storage_backend_io/storage_backend_io_benchmark.py"]
    A --> C["MultiRoundQA: benchmarks/multi_round_qa/multi-round-qa.py"]
    A --> D["RAGSuite: benchmarks/rag/rag.py"]
    
    subgraph "Backend Targets"
        B --> B1["LocalDiskBackend"]
        B --> B2["RustRawBlockBackend"]
        B --> B3["RemoteBackend"]
    end
```
**Diagram: `benchmarks/` Suite Organization Mapped to Code Entities**

### Storage Backend I/O Benchmark (`storage_backend_io`)
Located at `benchmarks/storage_backend_io/storage_backend_io_benchmark.py`, this suite benchmarks storage backends (`LocalDiskBackend`, `RustRawBlockBackend`, `RemoteBackend`) under concurrent read/write workloads `[benchmarks/storage_backend_io/storage_backend_io_benchmark.py:8-12]()`.

Sources: `[benchmarks/storage_backend_io/storage_backend_io_benchmark.py:8-12]()`

### Multi-Round Q&A (`multi_round_qa`)
Evaluates multi-turn conversational workloads. The `multi-round-qa.py` script defines `WorkloadConfig` and `UserConfig` to control session parameters, while `RequestExecutor` coordinates asynchronous chat requests `[benchmarks/multi_round_qa/multi-round-qa.py:19-124]()`.

Sources: `[benchmarks/multi_round_qa/multi-round-qa.py:19-124]()`

### RAG Workload (`rag`)
Measures retrieval-augmented generation throughput and answer quality over datasets from the HuggingFace Hub `[benchmarks/rag/rag.py:1-40]()`.

Sources: `[benchmarks/rag/rag.py:1-40]()`

---

# Page: Documentation, Examples and Community

# Documentation, Exercises and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/amd/run-unit-tests.sh](.buildkite/k3_tests/amd/run-unit-tests.sh)
- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/preemption-correctness.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/preemption-correctness.sh)
- [.buildkite/pipelines/unit-tests.steps.yml](.buildkite/pipelines/unit-tests.steps.yml)
- [.claude/skills/create-pr/SKILL.md](.claude/skills/create-pr/SKILL.md)
- [.claude/skills/hybrid-benchmarking/SKILL.md](.claude/skills/hybrid-benchmarking/SKILL.md)
- [.claude/skills/lmcache-p2p-diagnose/SKILL.md](.claude/skills/lmcache-p2p-diagnose/SKILL.md)
- [.claude/skills/lmcache-p2p-test/SKILL.md](.claude/skills/lmcache-p2p-test/SKILL.md)
- [.claude/skills/pr-review/SKILL.md](.claude/skills/pr-review/SKILL.md)
- [.claude/skills/pre-pr-check/SKILL.md](.claude/skills/pre-pr-check/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [AGENTS.md](AGENTS.md)
- [docs/source/client/index.rst](docs/source/client/index.rst)
- [docs/source/developer_guide/contributing.rst](docs/source/developer_guide/contributing.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/llms.txt](docs/source/llms.txt)

</details>



## Purpose and Scope

This page details the documentation infrastructure, code examples, AI-agent skills, design documents, and contributor workflows for the LMCache codebase. It covers the Sphinx-based documentation build stack (`docs/source/conf.py`), Simplified Chinese (`zh_CN`) localization pipelines, design document layouts under `docs/design/`, sample usage catalogs under `examples/`, agent-driven infrastructure under `.claude/` and `AGENTS.md`, and developer contributing guidelines defined in `CONTRIBUTING.md`.

Sources: `[docs/source/conf.py:1-189]()`, `[requirements/docs.txt:1-18]`, `[CONTRIBUTING.md:1-50]`, `[AGENTS.md:1-50]`

---

## Documentation Stack and Build Pipeline

LMCache uses **Sphinx** as its core documentation engine, combined with `sphinx-multiversion` for handling multiple branches and tags, `sphinx-intl` for localization, `llms.txt` for AI agent consumption, and the `sphinxawesome_theme` for styling `[docs/source/conf.py:2-126]()`, `[requirements/docs.txt:1-18]`.

| Component | Purpose | Configuration File |
|---|---|---|
| Sphinx | Core documentation generation engine | `[docs/source/conf.py:2-8]()` |
| sphinx-multiversion | Multi-branch and multi-tag documentation versioning | `[docs/source/conf.py:176-189]()` |
| sphinx-intl | Internationalization (i18n) and gettext translation support | `[requirements/docs.txt:14]()` |
| sphinxawesome_theme | Responsive, modern documentation theme | `[docs/source/conf.py:78-126]()` |
| sphinxcontrib-mermaid | Mermaid.js diagram rendering in documentation | `[docs/source/conf.py:36]()` |
| sphinx-design | Enhanced UI components (tabs, cards, dropdowns) | `[docs/source/conf.py:40-41]()` |

The complete set of Python dependencies required for building the documentation is defined in `[requirements/docs.txt:1-18]`.

Sources: `[requirements/docs.txt:1-18]`, `[docs/source/conf.py:29-41]`

### Documentation Generation and Translation Flow

Diagram: Documentation Generation and Translation Flow
```mermaid
flowchart TD
    SourceRST[""docs_source_rst_files""] --> SphinxBuild[""sphinx_build_process""]
    ConfPy[""docs_source_conf_py""] --> SphinxBuild
    Assets[""docs_source_static_assets""] --> SphinxBuild
    
    SphinxBuild --> Gettext[""gettext_extraction""]
    Gettext --> PotTemplates[""pot_templates""]
    PotTemplates --> SphinxIntl[""sphinx_intl_update""]
    PoFiles[""docs_source_locale_po_files""] --> SphinxIntl
    
    PoFiles --> Multiversion[""sphinx_multiversion_config""]
    Multiversion --> BuildDev[""build_dev_branch""]
    BuildDev --> OutputZh[""output_zh_cn""]

    subgraph Code_Entity_Space
        ConfPy
        PoFiles
        RequirementsFile[""requirements_docs_txt""]
        WorkflowBuildDoc["github_workflows_build_doc_yml"]
    end
```
Sources: `[docs/source/conf.py:69-189]`, `[requirements/docs.txt:1-18]`, `[.github/workflows/build_doc.yml:42-47]`

**Build Commands:**
The documentation build workflow executes parallel passes. The English documentation is built first, followed by Simplified Chinese localization where `SPHINX_LANGUAGE=zh_CN` is set `[docs/source/conf.py:69]()`. The `build-docs` job in `[.github/workflows/build_doc.yml:15-67]()` first runs `sphinx-multiversion docs/source output` for the English documentation, then `SPHINX_LANGUAGE=zh_CN sphinx-multiversion docs/source output-zh` for the Chinese version `[.github/workflows/build_doc.yml:44-45]()`.

Sources: `[docs/source/conf.py:69-189]`, `[requirements/docs.txt:1-18]`, `[.github/workflows/build_doc.yml:44-45]`

---

## Localization (zh_CN), llms.txt, and Runtime UI

LMCache supports Simplified Chinese (`zh_CN`) localization using standard Sphinx `gettext` message catalogs, client-side runtime scripts, and AI-agent summaries via `llms.txt`.

1. **String Extraction**: `sphinx-build -b gettext` extracts translatable strings from RST files into `.pot` templates.
2. **Catalog Synchronization**: `sphinx-intl update` updates `.po` translation files located under `docs/source/locale/` using the extracted `.pot` templates.
3. **Language Configuration**: The language is dynamically switched via the `SPHINX_LANGUAGE` environment variable, which sets `language = os.environ.get("SPHINX_LANGUAGE", "en")` in `[docs/source/conf.py:69]()`. Localization directories are configured via `locale_dirs = ["locale/"]` and `gettext_compact = False` `[docs/source/conf.py:70-71]()`.
4. **AI-Agent Curation (`llms.txt`)**: Following the https://llmstxt.org/ convention, `[docs/source/conf.py:83]()` configures `html_extra_path = ["llms.txt"]` to copy a curated map of the documentation directly to the root of the built site without Sphinx processing, making it easily discoverable for LLMs and AI agents `[docs/source/llms.txt:1-72]()`.
5. **Client-Side Language Switcher**: The custom JavaScript file `[docs/source/_static/custom.js]()` provides a dynamic language switcher component that detects if the current path is under `zh_CN` and toggles between English and Chinese endpoints with fallback handling.

Sources: `[docs/source/conf.py:69-83]`, `[requirements/docs.txt:14]`, `[docs/source/_static/custom.js]`, `[docs/source/llms.txt:1-72]`

---

## Design Documents Layout

Technical architectural proposals and deep-dive specifications are maintained as Markdown and RST files under `docs/design/`. These documents capture rationale, failure modes, alternative considerations, and phased migration plans prior to implementation.

- **Directory Layout**:
  - `docs/design/integration/vllm/`: Integrations with serving engines, such as multimodal cache keying specifications `[docs/design/integration/vllm/multimodal_cache_keying.md]()`.
  - `docs/design/mp/`: Multiprocess architecture proposals, storage tier interfaces, and network transport designs.
- **Key Design Conventions**:
  - Every design document establishes a clear `Status` (e.g., `implemented`, `proposed`, `deprecated`).
  - Outlines the precise problem statement, concrete contracts, alternative approaches considered, and future roadmap tasks.

Sources: `[docs/design/integration/vllm/multimodal_cache_keying.md]()`

---

## Examples Catalog

The `examples/` directory contains standalone reference scripts and end-to-end integration examples illustrating how to embed LMCache or use its SDK directly outside of serving engines.

- **Catalog Structure**:
  - `examples/token_dropping/`: Token dropping and compression experiments and utility scripts `[examples/token_dropping/utils.py]()`.
  - SDK usage examples demonstrating batch KV cache allocation, asynchronous transfer contexts, and ring buffer management.
- **Integration Examples**: Recipes for wiring serving engines like vLLM and SGLang with multi-process LMCache connectors.

Sources: `[examples/token_dropping/utils.py]()`

---

## AI Agent Skills and Contributor Ecosystem

LMCache incorporates specialized AI agent workflows and rigorous contribution guardrails under `.claude/`, `AGENTS.md`, and `CONTRIBUTING.md`.

### Agent Skills and Contributing Ecosystem

Diagram: Agent Skills and Contributing Ecosystem
```mermaid
flowchart TD
    AgentPrompt[""ai_user_or_agent_prompt""] --> ClaudeFolder[""claude_agent_skills_dir""]
    ClaudeFolder --> P2PLaunch[""lmcache_p2p_launch_skill""]
    ClaudeFolder --> P2pDiagnose[""lmcache_p2p_diagnose_skill""]
    
    P2PLaunch --> ConfigFlags[""flags_and_ports_ref""]
    P2pDiagnose --> RdmaCheck[""check_rdma_script""]
    P2pDiagnose --> NixlProbe[""nixl_probe_script""]

    Contributing[""contributing_guidelines_doc""] --> PullRequest[""pull_request_workflow""]
    AgentsDoc[""agents_instructions_doc""] --> CodeGen[""ai_helper_validation""]

    subgraph Code_Entity_Space
        P2PLaunch
        P2pDiagnose
        RdmaCheck
        NixlProbe
        Contributing
        AgentsDoc
    end
```
Sources: `[.claude/skills/lmcache-p2p-launch/SKILL.md]()`, `[.claude/skills/lmcache-p2p-diagnose/SKILL.md]()`, `[CONTRIBUTING.md:1-50]`, `[AGENTS.md:1-50]`

- **Agent Skills (`.claude/`)**:
  - `lmcache-p2p-launch`: Guides and references for launching P2P cache sharing fleets, including flag specifications (`[.claude/skills/lmcache-p2p-launch/references/flags-and-ports.md]()`) and single-node topographies.
  - `lmcache-p2p-diagnose`: Automated diagnostic tools for RDMA and UCX channels, including `[.claude/skills/lmcache-p2p-diagnose/scripts/check_rdma.sh]()`, `[.claude/skills/lmcache-p2p-diagnose/scripts/rail_check.sh]()`, `[.claude/skills/lmcache-p2p-diagnose/scripts/ucx_lanes.sh]()`, and `[.claude/skills/lmcache-p2p-diagnose/scripts/nixl_probe.py]()`.
- **Contributing Guidelines (`CONTRIBUTING.md` & `AGENTS.md`)**:
  - `CONTRIBUTING.md` defines developer setup, code style standards, testing requirements with `pytest`, and build instructions for C++ extensions and documentation `[CONTRIBUTING.md:1-107]()`.
  - `AGENTS.md` provides rules and constraints for AI agents interacting with the repository, ensuring code citations, test coverage, and adherence to architectural invariants `[AGENTS.md:1-163]()`.

Sources: `[.claude/skills/lmcache-p2p-launch/SKILL.md]()`, `[.claude/skills/lmcache-p2p-diagnose/SKILL.md]()`, `[CONTRIBUTING.md:1-107]`, `[AGENTS.md:1-163]`

---

## Deployment Lifecycle

Documentation deployment is automated via GitHub Actions workflows and static site publishing mechanisms.

### GitHub Pages Deployment Workflow

Diagram: GitHub Pages Deployment Workflow
```mermaid
flowchart TD
    subgraph Source_Control
        PushEvent[""push_to_dev_branch""]
        PathFilter[""docs_path_changes""]
    end

    PushEvent & PathFilter --> BuildJob[""gha_build_docs_job""]
    
    subgraph Build_Phase
        BuildJob --> Checkout[""checkout_code_depth_zero""]
        Checkout --> InstallReqs[""install_requirements_docs_txt""]
        InstallReqs --> RunMultiversion[""sphinx_multiversion_build""]
        RunMultiversion --> RunZh[""sphinx_language_zh_cn_build""]
        RunZh --> SetupDocs[""setup_root_docs""]
        SetupDocs --> UploadArtifacts[""upload_doc_artifacts""]
    end

    subgraph Deployment_Phase
        UploadArtifacts --> DeployJob[""gha_deploy_docs_job""]
        DeployJob --> FetchArtifacts[""fetch_doc_artifacts""]
        FetchArtifacts --> CheckoutTargetRepo[""checkout_website_repository""]
        CheckoutTargetRepo --> CopyFiles[""copy_output_to_target_repo""]
        CopyFiles --> CommitPush[""commit_and_push_github_pages""]
    end

    subgraph Code_Entity_Space
        WorkflowFile["github_workflows_build_doc_yml"]
        TargetRepo[""lm_cache_website_repo""]
        DocsConf[""docs_source_conf_py""]
    end
```
Sources: `[docs/source/conf.py:176-189]`, `[requirements/docs.txt:1-18]`, `[.github/workflows/build_doc.yml:1-107]`

**Workflow Mechanics:**
- **Trigger**: The `build_doc.yml` workflow is triggered on pushes to the `dev` branch when changes occur in `docs/`, `lmcache/`, `examples/`, or the workflow file itself `[.github/workflows/build_doc.yml:7-13]()`.
- **Build Job (`build-docs`)**:
    - Checks out the full git history (`fetch-depth: 0`) for `sphinx-multiversion` `[.github/workflows/build_doc.yml:27-31]()`.
    - Installs documentation dependencies from `requirements/docs.txt` `[.github/workflows/build_doc.yml:37-40]()`.
    - Builds English and Chinese documentation using `sphinx-multiversion` `[.github/workflows/build_doc.yml:44-45]()`.
    - Copies the `dev` branch documentation to the root `output/` directory and Chinese documentation to `output/zh_CN/` `[.github/workflows/build_doc.yml:48-61]()`.
    - Uploads the `output/` directory as a `doc-artifacts` artifact `[.github/workflows/build_doc.yml:63-67]()`.
- **Deploy Job (`deploy-docs`)**:
    - Depends on `build-docs` `[.github/workflows/build_doc.yml:72]()`.
    - Downloads the `doc-artifacts` `[.github/workflows/build_doc.yml:78-83]()`.
    - Checks out the `LM-Cache-Website/lm-cache-website.github.io` repository `[.github/workflows/build_doc.yml:85-90]()`.
    - Copies the built documentation into the target repository `[.github/workflows/build_doc.yml:92-94]()`.
    - Commits and pushes changes to the `main` branch of the target repository, which serves as the GitHub Pages host `[.github/workflows/build_doc.yml:96-104]()`.
- **Versioning Rules**: `sphinx-multiversion` is configured in `[docs/source/conf.py:176-189]()` to whitelist tags matching `smv_tag_whitelist = r"^v\d+\.\d+.*$"` `[docs/source/conf.py:179]()` and branches matching `smv_branch_whitelist = r"^(dev|main)$"` `[docs/source/conf.py:182]()`.
- **Root URL Remapping**: The `dev` branch documentation is mapped to the root output directory so that the latest documentation is served at the base URL, while Simplified Chinese versions are placed under `output/zh_CN/`.

Sources: `[docs/source/conf.py:176-189]`, `[requirements/docs.txt:1-18]`, `[.github/workflows/build_doc.yml:1-107]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/integration/vllm/mp_sleep_mode.md](docs/design/integration/vllm/mp_sleep_mode.md)
- [docs/design/v1/mp_coordinator/README.md](docs/design/v1/mp_coordinator/README.md)
- [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md](docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md)
- [docs/source/mp/configuration.rst](docs/source/mp/configuration.rst)
- [docs/source/mp/coordinator.rst](docs/source/mp/coordinator.rst)
- [lmcache/integration/vllm/lmcache_mp_connector.py](lmcache/integration/vllm/lmcache_mp_connector.py)
- [lmcache/integration/vllm/lmcache_mp_metadata.py](lmcache/integration/vllm/lmcache_mp_metadata.py)
- [lmcache/integration/vllm/vllm_multi_process_adapter.py](lmcache/integration/vllm/vllm_multi_process_adapter.py)
- [lmcache/v1/client/kv_event_subscriber.py](lmcache/v1/client/kv_event_subscriber.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_controller.py](lmcache/v1/mp_coordinator/controllers/eviction_controller.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py](lmcache/v1/mp_coordinator/controllers/eviction_http_api.py)
- [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py](lmcache/v1/mp_coordinator/controllers/prefetch_manager.py)
- [lmcache/v1/mp_coordinator/schemas.py](lmcache/v1/mp_coordinator/schemas.py)
- [lmcache/v1/mp_coordinator/utils/http.py](lmcache/v1/mp_coordinator/utils/http.py)
- [lmcache/v1/multiprocess/modules/kv_events.py](lmcache/v1/multiprocess/modules/kv_events.py)
- [lmcache/v1/multiprocess/modules/management.py](lmcache/v1/multiprocess/modules/management.py)
- [tests/v1/lazy_offload/test_worker_adapter.py](tests/v1/lazy_offload/test_worker_adapter.py)
- [tests/v1/mp_coordinator/test_api.py](tests/v1/mp_coordinator/test_api.py)
- [tests/v1/mp_coordinator/test_prefetch_manager.py](tests/v1/mp_coordinator/test_prefetch_manager.py)
- [tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py](tests/v1/multiprocess/test_lmcache_driven_transfer_skip.py)
- [tests/v1/test_mp_connector_autostart.py](tests/v1/test_mp_connector_autostart.py)
- [tests/v1/test_mp_connector_kv_cache_access.py](tests/v1/test_mp_connector_kv_cache_access.py)
- [tests/v1/test_mp_connector_kv_roles.py](tests/v1/test_mp_connector_kv_roles.py)
- [tests/v1/test_vllm_mp_adapter.py](tests/v1/test_vllm_mp_adapter.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the LMCache project. It serves as a reference for onboarding engineers to understand the mapping between high-level concepts and their implementation in the codebase.

---

## Purpose and Scope

The scope of this glossary covers the architectural components, distributed storage layers, serving engine connectors, serialization pipelines, and hardware abstraction interfaces present across the LMCache codebase (`https://github.com/LMCache/LMCache`).

Sources: [README.md:1-10]()

---

## Core Domain Concepts

### KV Cache
The Key-Value (KV) cache stores intermediate states of an LLM's attention mechanism to avoid redundant computations during generation. LMCache extends this by allowing KV caches to be stored and retrieved across different serving instances [README.md:52-57]().

### APC (Adaptive / Accelerated Prefix Caching)
A caching strategy that optimizes token lookup and reuse by aligning engine-side prefix cache states with LMCache's lookup pipeline, ensuring efficient cache hit detection and minimizing redundant prefill.
*   **Code Pointer**: `tests/v1/multiprocess/test_apc_covered_lookup.py:1-1` [tests/v1/multiprocess/test_apc_covered_lookup.py:1-1]()

### DCP (Distributed / Device Cache Parallelism)
A mechanism that partitions or distributes KV cache blocks across multiple tensor-parallel or pipeline-parallel workers or nodes.
*   **Code Pointer**: `tests/v1/test_vllm_dcp_support.py:1-1` [tests/v1/test_vllm_dcp_support.py:1-1]()

### L1 and L2 Storage Tiers
LMCache's multiprocess storage architecture implements a multi-tier hierarchy:
*   **L1 Tier**: High-performance, low-latency memory tier (e.g., CPU RAM or Device-DAX) managed by `L1Manager` [lmcache/v1/distributed/l1_manager.py:41-41]().
*   **L2 Tier**: Persistent or larger capacity storage backends (e.g., local disk, S3, Mooncake, Aerospike) managed through `StorageManager` [lmcache/v1/distributed/storage_manager.py:102-106]().

### Multiprocess (MP) Mode
A deployment architecture where LMCache runs as a standalone server daemon (`lmcache server`) separate from the inference engine (e.g., vLLM or SGLang), preventing fate-sharing and enabling multi-instance cache sharing [README.md:68-68]().
*   **Code Pointer**: `docs/source/mp/configuration.rst:58-62` [docs/source/mp/configuration.rst:58-62]()

### Lazy Offload
An asynchronous offloading mechanism managed by `LazyOffloadManager` that delays KV cache storage operations using FIFO and eviction-aware policies to prevent blocking the engine's critical generation path.
*   **Code Pointer**: `lmcache/integration/vllm/lazy_offload_manager.py:1-30` [lmcache/integration/vllm/lazy_offload_manager.py:1-30]()

### NIXL
A high-performance data transfer and storage backend layer using advanced transports (such as UCX, POSIX, and GDS) for peer-to-peer (P2P) and disaggregated prefill-decode architectures.
*   **Code Pointer**: `lmcache/v1/config.py:60-64` [lmcache/v1/config.py:60-64]()

### CacheBlend
A non-prefix KV cache reuse feature that allows merging cached KV blocks from arbitrary positions in prompts, using selective recomputation to recover generation quality.
*   **Code Pointer**: `docs/source/mp/configuration.rst:125-128` [docs/source/mp/configuration.rst:125-128]()

### CacheGen
A specialized serialization and compression format for KV cache objects designed to reduce network and storage footprint during remote transfers.
*   **Code Pointer**: `lmcache/v1/storage_backend/naive_serde.py:1-23` [lmcache/v1/storage_backend/naive_serde.py:1-23]()

### GDS (GPU Direct Storage)
A mechanism enabling direct data transfers between storage backends (such as NVMe SSDs) and GPU memory without CPU staging buffers, managed via `GdsBackend`.
*   **Code Pointer**: `lmcache/v1/storage_backend/gds_backend.py:1-1` [lmcache/v1/storage_backend/gds_backend.py:1-1]()

### DAX (Device-DAX)
A direct-access filesystem or character device mapping mechanism used by LMCache's L1 memory tier to achieve zero-copy memory management and persistent shared memory mapping, managed via geometry checks and allocators.
*   **Code Pointer**: `lmcache/utils.py:83-134` [lmcache/utils.py:83-134]()

### Raw Block Engine
A Rust-based engine implementation and L2 adapter providing raw block-level management and low-overhead storage access.
*   **Code Pointer**: `docs/source/mp/configuration.rst:120-140` [docs/source/mp/configuration.rst:120-140]()

### cache_salt
An isolation parameter or salt value incorporated into cache keys to separate cached KV entries across different tenants, models, or user configurations.
*   **Code Pointer**: `lmcache/utils.py:30-31` [lmcache/utils.py:30-31]()

### Transfer Modes
Configuration options determining how KV data moves between engine workers and the cache server: `lmcache_driven` (server-side pulls via GPU IPC/SHM), `engine_driven` (worker-side gather/scatter copies), or `auto` [docs/source/mp/configuration.rst:137-146]().
*   **Code Pointer**: `lmcache/integration/vllm/vllm_multi_process_adapter.py:135-144` [lmcache/integration/vllm/vllm_multi_process_adapter.py:135-144]()

### IPC Wrapper
Abstractions handling inter-process communication and zero-copy tensor sharing (e.g., `CudaIPCWrapper`, `RawCudaIPCWrapper`, `VmmCudaIPCWrapper`) for CUDA and VMM memory allocations.
*   **Code Pointer**: `docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:1-10` [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:1-10]()

### Chunk Mask
A bitmask or array passed alongside store requests (`store_with_chunk_mask`) to indicate which specific token chunks within a block or request are valid for caching.
*   **Code Pointer**: `lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-66` [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-66]()

### Coordinator
A centralized service component responsible for instance registry, global key directories, global eviction control, and cluster-wide synchronization across multiple MP server instances.
*   **Code Pointer**: `lmcache/v1/mp_coordinator/registrar.py:28-28` [lmcache/v1/mp_coordinator/registrar.py:28-28]()

Sources: [README.md:52-68](), [tests/v1/multiprocess/test_apc_covered_lookup.py:1-1](), [tests/v1/test_vllm_dcp_support.py:1-1](), [lmcache/v1/distributed/l1_manager.py:41-41](), [lmcache/v1/distributed/storage_manager.py:102-106](), [docs/source/mp/configuration.rst:58-146](), [lmcache/integration/vllm/lazy_offload_manager.py:1-30](), [lmcache/v1/config.py:60-64](), [lmcache/v1/storage_backend/naive_serde.py:1-23](), [lmcache/v1/storage_backend/gds_backend.py:1-1](), [lmcache/utils.py:30-134](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:135-144](), [docs/design/v1/platform/devices/cuda/vmm_cuda_ipc.md:1-10](), [lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py:64-66](), [lmcache/v1/mp_coordinator/registrar.py:28-28]()

---

## Code Entity Mapping

The following diagrams bridge high-level system concepts to the specific classes and files that implement them.

### System Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["StorageManagement"]
        B["MemoryAllocation"]
        C["TokenHashing"]
        D["ServingIntegration"]
    end

    subgraph CodeEntitySpace
        A1["StorageManager"]
        A2["LocalCPUBackend"]
        A3["LocalDiskBackend"]
        A4["RemoteBackend"]
        B1["MemoryAllocatorInterface"]
        B2["MemoryObj"]
        B3["MemoryFormat"]
        C1["TokenDatabase"]
        C2["CacheEngineKey"]
        D1["KVConnectorBase_V1"]
        D2["LMCacheEngine"]
        D3["RequestTracker"]
    end

    A --- A1
    A1 --- A2
    A1 --- A3
    A1 --- A4
    B --- B1
    B1 --- B2
    B1 --- B3
    C --- C1
    C1 --- C2
    D --- D1
    D1 --- D2
    D2 --- D3
```
Sources: [lmcache/v1/distributed/storage_manager.py:101-106](), [lmcache/v1/storage_backend/local_cpu_backend.py:48-56](), [lmcache/v1/storage_backend/local_disk_backend.py:119-132](), [lmcache/v1/storage_backend/remote_backend.py:27-37](), [lmcache/v1/memory_management.py:49-58](), [lmcache/v1/memory_management.py:77-112](), [lmcache/v1/cache_engine.py:64-68](), [lmcache/utils.py:30-31](), [lmcache/integration/vllm/vllm_v1_adapter.py:14-18](), [lmcache/v1/cache_engine.py:100-106](), [lmcache/integration/vllm/vllm_v1_adapter.py:103-139]()

### LMCacheEngine Data Flow
```mermaid
sequenceDiagram
    participant V as "vLLM"
    participant E as "LMCacheEngine"
    participant SM as "StorageManager"
    participant B as "StorageBackend"

    V->>E: "retrieve(token_ids)"
    E->>E: "token_database.process_tokens()"
    E->>SM: "get(CacheEngineKey)"
    SM->>B: "contains(key)?"
    B-->>SM: "True"
    SM->>B: "get_blocking(key)"
    B-->>SM: "MemoryObj"
    SM-->>E: "MemoryObj"
    E->>E: "gpu_connector.to_gpu(MemoryObj)"
    E-->>V: "GPU Tensors"
```
Sources: [lmcache/v1/cache_engine.py:83-98](), [lmcache/v1/distributed/storage_manager.py:101-106](), [lmcache/v1/storage_backend/local_cpu_backend.py:127-136]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MLA** | Multi-Head Latent Attention. A specialized attention mechanism supported by LMCache. | `MemoryFormat.KV_MLA_FMT` [lmcache/v1/memory_management.py:97-99]() |
| **TTFT** | Time To First Token. The primary latency metric LMCache aims to reduce. | [README.md:54-54]() |
| **Hot Cache** | The in-memory (CPU) storage layer for immediate KV cache access. | `LocalCPUBackend.hot_cache` [lmcache/v1/storage_backend/local_cpu_backend.py:63-63]() |
| **MemoryObj** | An abstraction representing a chunk of KV cache data in memory with metadata. | `MemoryObj` [lmcache/v1/memory_management.py:55-55]() |
| **Slot Mapping** | A mapping of logical token positions to physical memory slots in the serving engine. | `compress_slot_mapping` [lmcache/utils.py:127-142]() |
| **NIXL** | High-performance transfer backend using UCX/GDS for P2P and disaggregated scenarios. | `pd_peer_host` [lmcache/v1/config.py:60-64]() |
| **GDS** | GPU Direct Storage. Direct data transfer between storage and GPU memory. | `CuFileMemoryAllocator` [lmcache/v1/cache_engine.py:47-47]() |
| **EC** | Encoder Cache. Specialized caching for multimodal model encoder outputs (vision/audio). | `MemoryFormat.EC_TD` [lmcache/v1/memory_management.py:101-104]() |
| **HS** | Hidden-State Store. Caching for internal model hidden states. | `MemoryFormat.HS_TD` [lmcache/v1/memory_management.py:106-112]() |
| **IPC** | Inter-Process Communication. Used in MP mode for zero-copy tensor sharing. | `set_isolated_ipc` [lmcache/integration/vllm/vllm_multi_process_adapter.py:149-154]() |
| **LoadSpec** | Dataclass defining the number of tokens cached in vLLM and LMCache, and if loading is allowed. | `LoadSpec` [lmcache/integration/vllm/vllm_v1_adapter.py:65-73]() |
| **SaveSpec** | Dataclass defining the number of leading tokens to skip and if saving is allowed. | `SaveSpec` [lmcache/integration/vllm/vllm_v1_adapter.py:76-80]() |
| **RequestTracker** | Manages the state of a request within LMCache, including prompt length, token IDs, and allocated block IDs. | `RequestTracker` [lmcache/integration/vllm/vllm_v1_adapter.py:103-139]() |
| **WeightedSemaphore** | An asynchronous semaphore that manages a budget of chunks for concurrent operations, preventing resource exhaustion. | `WeightedSemaphore` [lmcache/v1/storage_backend/storage_manager.py:123-131]() |
| **AsyncMultiSerializer** | Prevents race conditions by serializing batched memory allocation requests using a `WeightedSemaphore`. | `AsyncMultiSerializer` [lmcache/v1/storage_backend/storage_manager.py:168-184]() |
| **O_DIRECT** | A flag used for direct I/O to bypass the operating system's page cache, often used with `LocalDiskBackend`. | `LocalDiskBackend.use_odirect` [lmcache/v1/storage_backend/local_disk_backend.py:169-172]() |

Sources: [lmcache/v1/memory_management.py:55-112](), [lmcache/v1/storage_backend/local_cpu_backend.py:63-63](), [lmcache/utils.py:127-142](), [lmcache/v1/config.py:60-64](), [lmcache/v1/cache_engine.py:47-47](), [lmcache/integration/vllm/vllm_v1_adapter.py:65-80](), [lmcache/integration/vllm/vllm_v1_adapter.py:103-139](), [lmcache/v1/storage_backend/storage_manager.py:123-184](), [lmcache/v1/storage_backend/local_disk_backend.py:169-172](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:149-154](), [README.md:54-54]()

---

## Glossary Details

### Memory Formats
LMCache supports multiple tensor layouts for KV caches, optimized for different hardware and attention backends defined in `MemoryFormat` [lmcache/v1/memory_management.py:75-112]():
*   `KV_2LTD`: Layout `[num_tokens, 2, hidden_dim]` [lmcache/v1/memory_management.py:82-85]().
*   `KV_T2D`: Layout `[2, num_tokens, hidden_dim]` [lmcache/v1/memory_management.py:86-89]().
*   `KV_MLA_FMT`: Specialized format for MLA models `[1, num_layers, num_tokens, aligned_head_size]` [lmcache/v1/memory_management.py:97-99]().
*   `EC_TD`: Format for Encoder Cache outputs `[num_tokens, hidden_dim]` [lmcache/v1/memory_management.py:101-104]().
*   `HS_TD`: Format for Hidden-State store `[num_tokens, hidden_dim]` [lmcache/v1/memory_management.py:106-112]().

Sources: [lmcache/v1/memory_management.py:75-112]()

### Configuration System
Configurations are managed via `LMCacheEngineConfig`, which supports loading from YAML, environment variables, or CLI overrides [docs/source/mp/configuration.rst:4-10]().
*   **Extra Configs**: Centralized default values and typed parameters for multiprocess integrations [lmcache/integration/vllm/vllm_multi_process_adapter.py:106-160]().

Sources: [docs/source/mp/configuration.rst:4-10](), [lmcache/integration/vllm/vllm_multi_process_adapter.py:106-160]()

### Request Tracking
In vLLM V1 integration, requests are tracked using specialized classes to manage lifecycle states.
*   **RequestTracker**: Stores prompt length, token IDs, and allocated block IDs for active requests [lmcache/integration/vllm/vllm_v1_adapter.py:104-139]().
*   **LoadSpec/SaveSpec**: Dataclasses defining whether a request can be loaded from or saved to LMCache [lmcache/integration/vllm/vllm_v1_adapter.py:65-80]().

Sources: [lmcache/integration/vllm/vllm_v1_adapter.py:65-139]()

### Storage Synchronization
*   **WeightedSemaphore**: Manages chunk budgets for concurrent storage requests to prevent deadlocks and memory exhaustion [lmcache/v1/storage_backend/storage_manager.py:123-131]().
*   **AsyncMultiSerializer**: Uses the `WeightedSemaphore` to serialize operations based on available memory budget [lmcache/v1/storage_backend/storage_manager.py:168-184]().

Sources: [lmcache/v1/storage_backend/storage_manager.py:123-184]()