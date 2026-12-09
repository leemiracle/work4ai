<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 7 Remote Execution with NDIF · fetched 2026-11-28 -->

# Remote Execution with NDIF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/remote/api-key-and-config.md](docs/remote/api-key-and-config.md)
- [docs/remote/env-comparison.md](docs/remote/env-comparison.md)
- [docs/remote/index.md](docs/remote/index.md)
- [docs/remote/ndif-overview.md](docs/remote/ndif-overview.md)
- [docs/remote/non-blocking-jobs.md](docs/remote/non-blocking-jobs.md)
- [docs/remote/register-local-modules.md](docs/remote/register-local-modules.md)
- [docs/remote/remote-async.md](docs/remote/remote-async.md)
- [src/nnsight/intervention/backends/remote.py](src/nnsight/intervention/backends/remote.py)
- [src/nnsight/schema/request.py](src/nnsight/schema/request.py)
- [src/nnsight/schema/response.py](src/nnsight/schema/response.py)
- [src/nnsight/util.py](src/nnsight/util.py)
- [tests/test_remote_backend.py](tests/test_remote_backend.py)

</details>



## Purpose and Scope

This page provides a high-level overview of running NNsight traces remotely on NDIF (National Deep Inference Fabric) infrastructure. Remote execution allows users to perform interventions on large models (such as `meta-llama/Llama-3.1-70B`) hosted on shared GPU clusters without needing local weights or hardware, while the client model runs on the `meta` device [docs/remote/ndif-overview.md:13-24]().

This parent page summarizes the architecture spanning request submission, status monitoring, payload serialization, configuration management, and local simulation. For deep technical details, refer to the respective child pages:
- [Remote Backends and Job Lifecycle](#7.1) — RemoteBackend/AsyncRemoteBackend: request envelope, websocket subscribe, blocking vs non-blocking polling, status lifecycle, result download, compression.
- [Serialization System](#7.2) — Source-based function serialization, CustomCloudPickler, persistent objects, request/response schemas, and LocalSimulationBackend for offline validation.
- [ndif Module, API Keys, and Registering Local Code](#7.3) — The nnsight.ndif helpers (login, whoami, status, register), CLI entrypoint, API key/config resolution, and shipping local packages to NDIF.
- [Remote Patterns and Sessions](#7.4) — Remote sessions, dataset sweeps, remote training loops, and remote-specific gotchas.

Sources: [docs/remote/ndif-overview.md:13-24]()

---

## 7.1. Remote Backends and Job Lifecycle

When a trace is executed with `remote=True`, NNsight routes the intervention graph through remote execution backends rather than the local interleaver. The primary client-side drivers are `RemoteBackend` and `AsyncRemoteBackend`, which manage connection setup, payload transport, status updates, and result downloading [src/nnsight/intervention/backends/remote.py:59-75]().

Jobs progress through a strict lifecycle defined by `Status` enumerations (such as `RECEIVED`, `QUEUED`, `PROVISIONING`, `DEPLOYING`, `DISPATCHED`, `RUNNING`, `LOG`, `COMPLETED`, and `ERROR`) [src/nnsight/schema/response.py:23-34](). Clients can wait using blocking WebSockets that stream real-time progress, or opt for non-blocking submission where jobs are polled asynchronously using `blocking=False` [src/nnsight/intervention/backends/remote.py:64-71]().

```mermaid
graph TD
    subgraph "Client-Side"
        A["model.trace(..., remote=True)"] --> B{"RemoteBackend"}
        B --> C["RequestModel.serialize()"]
        C --> D["WebSocket Connect /subscribe (blocking)"]
        C --> E["HTTP POST /request (non-blocking)"]
    end

    subgraph "NDIF Server"
        D --> F["NDIF API Server"]
        E --> F
        F --> G{"Job Processing"}
        G --> H["Model Deployment"]
    end

    subgraph "Client-Side (Updates & Results)"
        F -- "WebSocket Status Updates (ResponseModel)" --> I["StatusDisplay"]
        G -- "Result Download (torch.load)" --> J["_push() to caller's frame"]
        E -- "Poll GET /response/{job_id}" --> K["RemoteBackend.poll()"]
        K --> J
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Remote Backend Lifecycle Architecture**

For details on request envelopes, websocket subscriptions, polling modes, result downloads, and job cost metrics, see [Remote Backends and Job Lifecycle](#7.1).

Sources: [src/nnsight/intervention/backends/remote.py:59-75](), [src/nnsight/schema/response.py:23-34](), [src/nnsight/intervention/backends/remote.py:64-71]()

---

## 7.2. Serialization System

Because remote models reside exclusively on server nodes, entire intervention blocks must be serialized without shipping model weights. NNsight achieves this via source-based function reduction and custom pickling utilities [src/nnsight/schema/request.py:40-49](). The `RequestModel.serialize()` method handles this process, converting a `Tracer` into a binary execution payload [src/nnsight/schema/request.py:38-56]().

The serializer extracts AST representations and referenced local/global variables, turning code blocks into portable payloads. For offline validation, the `LocalSimulationBackend` (invoked via `remote="local"`) deserializes and executes these payloads locally in-process to catch missing references or serialization bugs before hitting production servers [docs/remote/ndif-overview.md:87-102]().

```mermaid
graph TD
    subgraph "Client-Side"
        A["User Intervention Code (Tracer)"] --> B{"RequestModel.serialize()"}
        B --> C["reduce_block(tracer.node, glbls, variables)"]
        C --> D["dumps((tracer, interventions))"]
        D --> E["ZstdCompressor (optional)"]
        E --> F["Serialized Payload (bytes)"]
    end

    subgraph "Local Simulation (remote='local')"
        G["model.trace(..., remote='local')"] --> H{"LocalSimulationBackend"}
        H --> I["RequestModel.deserialize()"]
        I --> J["compile(source, filename, 'exec')"]
        J --> K["Execute Locally (against dispatched model)"]
        K --> L["Validate Serialization/Execution"]
    end

    F -- "Sent to NDIF or LocalSimulationBackend" --> H

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Serialization and Simulation Pipeline**

For details on source extraction, `CustomCloudPickler`, persistent objects, and offline simulation schemas, see [Serialization System](#7.2).

Sources: [src/nnsight/schema/request.py:40-49](), [src/nnsight/schema/request.py:38-56](), [docs/remote/ndif-overview.md:87-102]()

---

## 7.3. ndif Module, API Keys, and Registering Local Code

Authentication and service interaction are managed through the `nnsight.ndif` module and global configuration settings [src/nnsight/ndif.py](). API keys, host endpoints, and compression preferences resolve hierarchically from shipped defaults, user YAML configuration files, and environment variables [src/nnsight/schema/config.py]() [src/nnsight/intervention/backends/remote.py:103-104](). The `nnsight.ndif` module provides helpers like `login`, `whoami`, `status`, and `register` for managing NDIF interactions [docs/remote/api-key-and-config.md:33-36]().

Additionally, users can register local custom modules and helper functions using `nnsight.register()` so that custom code dependencies are correctly packed and shipped alongside the intervention payload [docs/remote/register-local-modules.md:13-16](). This ensures that functions defined in local files or custom packages are available on the remote server [docs/remote/register-local-modules.md:49-52]().

For details on login helpers, CLI entrypoints, config resolution, and shipping local packages, see [ndif Module, API Keys, and Registering Local Code](#7.3).

Sources: [src/nnsight/ndif.py](), [src/nnsight/schema/config.py](), [src/nnsight/intervention/backends/remote.py:103-104](), [docs/remote/api-key-and-config.md:33-36](), [docs/remote/register-local-modules.md:13-16](), [docs/remote/register-local-modules.md:49-52]()

---

## 7.4. Remote Patterns and Sessions

Scaling remote executions often requires managing multiple sequential traces, batching dataset sweeps, or maintaining persistent session state across requests. NNsight supports sessions via `model.session(remote=True)` which bundles several traces into a single NDIF job to share one queue wait and pass values directly between traces server-side [docs/remote/remote-session.md:11-50](). This allows for complex multi-step experiments like activation patching across multiple runs within a single remote job [docs/remote/remote-session.md:31-44]().

Remote-specific patterns require careful handling of asynchronous loops, error propagation, and state boundaries between local scripts and remote worker pods. For example, values shared between traces in a remote session do not need `.save()` unless they are intended to be returned to the client [docs/remote/remote-session.md:48-50](). Asynchronous remote jobs can also be managed using `AsyncRemoteBackend` for non-blocking execution within an `asyncio` event loop [src/nnsight/intervention/backends/remote.py:12-13]().

For details on remote sessions, dataset sweeps, training loops, and remote gotchas, see [Remote Patterns and Sessions](#7.4).

Sources: [docs/remote/remote-session.md:11-50](), [docs/remote/remote-session.md:31-44](), [docs/remote/remote-session.md:48-50](), [src/nnsight/intervention/backends/remote.py:12-13]()

---

