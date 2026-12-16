# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.unreleased.md](CHANGELOG.unreleased.md)
- [core/internal/version/version.go](core/internal/version/version.go)
- [tests/conftest.py](tests/conftest.py)
- [wandb/__init__.py](wandb/__init__.py)
- [wandb/__init__.pyi](wandb/__init__.pyi)
- [wandb/__init__.template.pyi](wandb/__init__.template.pyi)
- [wandb/cli/cli.py](wandb/cli/cli.py)
- [wandb/data_types.py](wandb/data_types.py)
- [wandb/env.py](wandb/env.py)
- [wandb/sdk/wandb_init.py](wandb/sdk/wandb_init.py)
- [wandb/sdk/wandb_login.py](wandb/sdk/wandb_login.py)
- [wandb/sdk/wandb_run.py](wandb/sdk/wandb_run.py)
- [wandb/sdk/wandb_settings.py](wandb/sdk/wandb_settings.py)
- [wandb/sdk/wandb_setup.py](wandb/sdk/wandb_setup.py)
- [wandb/util.py](wandb/util.py)
- [wandb/wandb_run.py](wandb/wandb_run.py)

</details>



The Weights & Biases (W&B) repository provides an SDK for machine learning experiment tracking, model versioning, and distributed training orchestration [wandb/__init__.py:1-10](). This documentation covers the implementation details of the W&B Python SDK, the Go-based service process (`wandb-core`), and supporting infrastructure.

This page introduces the repository structure, core concepts, and high-level architecture. For detailed information about specific subsystems, refer to the child pages:
- For architecture details, see [Architecture Overview](#1.1)
- For installation and usage guide, see [Getting Started](#1.2)
- For experimental clients and tools, see [Experimental Clients](#1.3)

---

## Purpose and Scope

The W&B SDK enables data scientists to instrument their training scripts with tracking capabilities. Users call `wandb.init()` to create a run, `wandb.log()` to record metrics, and `wandb.Artifact` to version datasets and models [wandb/__init__.py:31-42](). The SDK handles serialization, file uploads, system monitoring, and synchronization with the W&B backend.

Sources: [wandb/__init__.py:1-46](), [wandb/sdk/wandb_init.py:1-9]()

---

## Repository Structure

The repository is organized into language-specific directories:

| Directory | Language | Purpose |
|-----------|----------|---------|
| `wandb/` | Python | Public API, SDK core, data types, integrations [wandb/__init__.py:1-205]() |
| `core/` | Go | Service process for uploads, metrics collection, IPC |
| `gpu_stats/` | Rust | Low-level GPU hardware monitoring |

Sources: [wandb/__init__.py:1-205]()

---

## Core Concepts

### Run
A **Run** represents a single execution of a training script or experiment. Each run has a unique ID, belongs to a project, and tracks configuration hyperparameters (`config`), time-series metrics (`history`), final metric values (`summary`), and associated files [wandb/sdk/wandb_run.py:1-100]().

### Logging
The `wandb.log()` function records metrics, media, and structured data [wandb/__init__.py:90](). The following diagram maps natural language concepts to code entities in the logging pipeline:

```mermaid
graph LR
    UserCode["User Code<br/>run.log()"]
    LogFunc["wandb.log()<br/>wandb/__init__.py:90"]
    PreInit["PreInitCallable<br/>wandb/sdk/lib/preinit.py"]
    RunLog["Run.log()<br/>wandb/sdk/wandb_run.py"]
    InterfaceQueue["InterfaceQueue<br/>wandb/sdk/interface/interface_queue.py"]
    
    UserCode --> LogFunc
    LogFunc --> PreInit
    PreInit --> RunLog
    RunLog --> InterfaceQueue
```
Sources: [wandb/__init__.py:90](), [wandb/sdk/wandb_run.py:1-50](), [tests/conftest.py:32-35]()

### Artifacts
**Artifacts** provide versioned storage for datasets, models, and files [wandb/__init__.py:42](). They feature immutable version manifests, storage policies, and checksum verification [wandb/cli/cli.py:34-36]().

Sources: [wandb/__init__.py:42](), [wandb/cli/cli.py:34-36]()

---

## Three-Tier Architecture

The W&B SDK implements a three-tier architecture separating the Python user SDK, the Go service process (`wandb-core`), and the remote W&B backend. For a complete explanation, see [Architecture Overview](#1.1).

```mermaid
graph TB
    subgraph "Python SDK Tier"
        PyInit["wandb.init()<br/>wandb/sdk/wandb_init.py"]
        PyRun["Run<br/>wandb/sdk/wandb_run.py"]
        Interface["InterfaceQueue<br/>wandb/sdk/interface/interface_queue.py"]
    end
    
    subgraph "wandb-core Service Tier"
        CoreMain["main()<br/>core/cmd/wandb-core/main.go"]
        Handler["Handler<br/>core/pkg/server/handler.go"]
        Sender["Sender<br/>core/pkg/service/sender.go"]
    end
    
    subgraph "Backend Tier"
        Backend["W&B Backend / Cloud Storage"]
    end
    
    PyInit --> PyRun
    PyRun --> Interface
    Interface -->|"Protobuf/IPC"| CoreMain
    CoreMain --> Handler
    Handler --> Sender
    Sender -->|"HTTPS/GraphQL"| Backend
```

Sources: [wandb/sdk/wandb_init.py:1-55](), [wandb/sdk/wandb_run.py:1-100](), [tests/conftest.py:32-35]()

---

## Getting Started

To install the SDK, authenticate with your API key, and begin tracking your first machine learning experiment, refer to the quick start guide in [Getting Started](#1.2).

Sources: [wandb/__init__.py:31-37]()

---

## Experimental Clients

The repository contains experimental SDK implementations in Go, Rust, and C#, alongside specialized wrappers like `parquet-rust-wrapper` and the `xpu` Rust system-metrics crate. For details, see [Experimental Clients](#1.3).

Sources: [CHANGELOG.md:1-62]()

---

## Version and Compatibility

The current SDK version is defined as `0.30.1.dev1` [wandb/__init__.py:13](). Version synchronization is managed across Python and Go entry points [CHANGELOG.md:1-15]().

Sources: [wandb/__init__.py:13](), [CHANGELOG.md:1-15]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/cmd/wandb-core/main.go](core/cmd/wandb-core/main.go)
- [core/internal/runhistoryreader/parquet/downloader.go](core/internal/runhistoryreader/parquet/downloader.go)
- [core/internal/wbapi/readrunhistoryhandler.go](core/internal/wbapi/readrunhistoryhandler.go)
- [core/internal/wbapi/wbapi.go](core/internal/wbapi/wbapi.go)
- [core/pkg/server/connection.go](core/pkg/server/connection.go)
- [core/pkg/server/server.go](core/pkg/server/server.go)
- [core/pkg/service_go_proto/wandb_internal.pb.go](core/pkg/service_go_proto/wandb_internal.pb.go)
- [parquet-rust-wrapper/src/httpfile.rs](parquet-rust-wrapper/src/httpfile.rs)
- [parquet-rust-wrapper/tests/common/mod.rs](parquet-rust-wrapper/tests/common/mod.rs)
- [parquet-rust-wrapper/tests/httpfile_tests.rs](parquet-rust-wrapper/tests/httpfile_tests.rs)
- [tests/system_tests/test_api/conftest.py](tests/system_tests/test_api/conftest.py)
- [wandb/proto/v5/wandb_internal_pb2.py](wandb/proto/v5/wandb_internal_pb2.py)
- [wandb/proto/v5/wandb_internal_pb2.pyi](wandb/proto/v5/wandb_internal_pb2.pyi)
- [wandb/proto/v6/wandb_internal_pb2.py](wandb/proto/v6/wandb_internal_pb2.py)
- [wandb/proto/v6/wandb_internal_pb2.pyi](wandb/proto/v6/wandb_internal_pb2.pyi)
- [wandb/proto/v7/wandb_internal_pb2.py](wandb/proto/v7/wandb_internal_pb2.py)
- [wandb/proto/v7/wandb_internal_pb2.pyi](wandb/proto/v7/wandb_internal_pb2.pyi)
- [wandb/proto/wandb_internal.proto](wandb/proto/wandb_internal.proto)
- [wandb/proto/wandb_internal_pb2.py](wandb/proto/wandb_internal_pb2.py)
- [xpu/src/wandb_internal.rs](xpu/src/wandb_internal.rs)

</details>



## Purpose and Scope

This document details the high-level architecture of the Weights & Biases SDK, focusing on the separation of concerns across three distinct tiers: the Python SDK, the `wandb-core` Go service, and the remote W&B backend. It explains inter-process communication (IPC) mechanisms via Protocol Buffers, multi-language design rationales, and the primary data flow through the system.

For initialization and setup details, see [Initialization and Setup](#2.1). For internal communication layer design, see [Internal Communication](#6). For Go service specifics, see [wandb-core Service](#3).

Sources: [wandb/__init__.py:31-100](), [wandb/sdk/wandb_run.py:477-519]()

---

## Three-Tier Architecture

The W&B SDK employs a **three-tier architecture** that cleanly separates user-facing ML application logic, asynchronous IPC handling and storage operations, and the remote backend services:

```mermaid
graph TB
    subgraph "Tier 1: Python SDK"
        UserCode["UserCode"]
        PublicAPI["wandb.init()<br/>wandb.log()<br/>wandb.finish()"]
        Run["wandb_run.Run"]
        Settings["wandb_settings.Settings"]
        Config["wandb_config.Config"]
        Interface["interface_queue.InterfaceQueue"]
    end
    
    subgraph "Tier 2: wandb-core Go Service"
        ServiceProc["wandb-core<br/>core/cmd/wandb-core/main.go"]
        Server["server.Server<br/>core/pkg/server/server.go"]
        Connection["server.Connection<br/>core/pkg/server/connection.go"]
        WandbAPI["wbapi.WandbAPI<br/>core/internal/wbapi/wbapi.go"]
    end
    
    subgraph "Tier 3: W&B Backend"
        GraphQL["GraphQL API<br/>api.wandb.ai"]
        Storage["Cloud Storage<br/>S3/GCS/Azure"]
    end
    
    UserCode --> PublicAPI
    PublicAPI --> Run
    Run --> Config
    Run --> Settings
    Run --> Interface
    Interface -->|"Protocol Buffers<br/>Unix Socket/TCP"| Connection
    Connection --> Server
    Server --> WandbAPI
    WandbAPI -->|HTTPS| Storage
    WandbAPI -->|GraphQL| GraphQL
```

Sources: [wandb/__init__.py:31-100](), [core/cmd/wandb-core/main.go:60-70](), [core/pkg/server/server.go:27-93](), [core/pkg/server/connection.go:51-111](), [core/internal/wbapi/wbapi.go:31-51]()

---

## Tier 1: Python SDK Layer

The Python SDK provides the developer-facing API and manages the local lifecycle of runs, configuration parameters, and data serialization.

| Component | Class/Module | Responsibility |
|-----------|--------------|----------------|
| **Public API** | `wandb/__init__.py` | Entry points (`wandb.init()`, `wandb.log()`, `wandb.finish()`) |
| **Run Management** | `wandb_run.Run` | Orchestrates run state, step counters, and finish hooks |
| **Settings** | `wandb_settings.Settings` | Hierarchical configuration loaded from environment variables and files |
| **Configuration** | `wandb_config.Config` | Manages hyperparameters with change-tracking |
| **Interface Layer** | `interface_queue.InterfaceQueue` | Serializes Python objects into `Record` protobuf messages |

Sources: [wandb/__init__.py:31-46](), [wandb/sdk/wandb_run.py:477-708](), [wandb/sdk/wandb_settings.py:66-92]()

---

## Tier 2: wandb-core Service Layer

The `wandb-core` service is a high-performance Go process (`core/cmd/wandb-core/main.go`) responsible for asynchronous I/O, network transport, file uploads, system metrics gathering, and backend communication.

```mermaid
graph TB
    subgraph "Go Service Binary: wandb-core"
        Main["main()<br/>core/cmd/wandb-core/main.go"]
        Server["server.Server<br/>core/pkg/server/server.go"]
        Connection["server.Connection<br/>core/pkg/server/connection.go"]
        WandbAPI["wbapi.WandbAPI<br/>core/internal/wbapi/wbapi.go"]
    end
    
    Main --> Server
    Server -->|"accepts connections"| Connection
    Connection -->|"delegates API requests"| WandbAPI
```

### Key Service Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Service Entrypoint** | `core/cmd/wandb-core/main.go:60-70` | Parses flags (`--port-filename`, `--pid`, `--detached`), configures structured logging, and starts `server.Server`. |
| **Server Coordinator** | `core/pkg/server/server.go:27-93` | Manages network listeners, parent process liveness checks (`exitWhenParentIsGone`), and connection groups (`connectionsWG`). |
| **Connection Handler** | `core/pkg/server/connection.go:51-111` | Wraps raw network sockets (`net.Conn`), multiplexes incoming requests via `inChan` and outgoing responses via `outChan`. |
| **API Manager** | `core/internal/wbapi/wbapi.go:31-51` | Processes backend GraphQL operations, authentication, and cloud storage transfers through `WandbAPI`. |

Sources: [core/cmd/wandb-core/main.go:44-70](), [core/pkg/server/server.go:27-130](), [core/pkg/server/connection.go:51-137](), [core/internal/wbapi/wbapi.go:31-51]()

---

## Inter-Process Communication & Protocol Buffers

Communication between the Python SDK and the Go service relies on **Protocol Buffers** (`wandb_internal.proto`) transmitted over local Unix domain sockets or TCP sockets.

```mermaid
sequenceDiagram
    participant PythonSDK as Python SDK (InterfaceQueue)
    participant Socket as Unix Socket / TCP
    participant CoreServer as server.Connection
    participant APIHandler as wbapi.WandbAPI
    
    PythonSDK->>Socket: Write binary Record (length-prefixed)
    Socket->>CoreServer: Read and unmarshal spb.ServerRequest
    CoreServer->>APIHandler: HandleRequest(ctx, id, request)
    APIHandler-->>CoreServer: spb.ApiResponse
    CoreServer->>Socket: Write binary spb.ServerResponse
    Socket-->>PythonSDK: Unmarshal Result / Response
```

### Core Protobuf Definitions

The primary data contracts are defined in `wandb/proto/wandb_internal.proto` and compiled into Go (`service_go_proto`) [wandb/proto/wandb_internal.proto:11]() and Python (`wandb.proto.v5` / `v6`) [wandb/proto/wandb_internal.py]():

| Message Type | Definition Source | Responsibility |
|--------------|-------------------|----------------|
| `Record` | `wandb/proto/wandb_internal.proto:35-70` | Persistent transaction log record (`HistoryRecord`, `ConfigRecord`, `RunRecord`, etc.). |
| `Result` | `wandb/proto/wandb_internal.proto:87-101` | Responses corresponding to request records. |
| `Control` | `wandb/proto/wandb_internal.proto:72-82` | Metadata for routing, flow control, and mailbox slot assignment. |
| `ServerFeature` | `core/pkg/service_go_proto/wandb_internal.pb.go:30-111` | Enum flags indicating backend feature support. |

Sources: [wandb/proto/wandb_internal.proto:1-101](), [core/pkg/service_go_proto/wandb_internal.pb.go:1-111](), [wandb/proto/wandb_internal.py:1-17]()

---

## IPC Transport Mechanisms

The Go service opens local communication channels and writes endpoint connection information to a port file specified by `--port-filename` [core/cmd/wandb-core/main.go:73-75](). 

- **Unix Domain Sockets**: Preferred on Linux and macOS for low overhead and security (`/tmp/wandb-<pid>.sock`).
- **TCP Localhost**: Used on Windows or when Unix sockets are unsupported, binding to `127.0.0.1`.

Sources: [core/cmd/wandb-core/main.go:73-108](), [core/pkg/server/server.go:155-160]()

---

## Multi-Language Design Rationale

The repository uses three languages tailored to specific domains:

| Language | Components | Rationale |
|----------|------------|-----------|
| **Python** | SDK public API, ML framework integrations, data types | Direct integration with user training loops and ML libraries. |
| **Go** | `wandb-core`, file transfers, streaming pipelines, API clients | High concurrency, efficient network multiplexing, standalone binary packaging. |
| **Rust** | `xpu` system metrics collection (`xpu/src/wandb_internal.rs`) | Low-level hardware monitoring, memory safety, zero-cost abstractions. |

Sources: [core/go.mod:1-42](), [xpu/src/wandb_internal.rs:1-15]()

---

## Data Flow: Request Handling

When the client performs API actions or logs metrics, requests flow through `server.Connection` into `wbapi.WandbAPI` [core/internal/wbapi/wbapi.go:174-208]():

```mermaid
graph LR
    Client["Client Process"] -->|"ApiRequest"| Connection["Connection.ManageConnectionData"]
    Connection -->|"dispatch"| WandbAPI["WandbAPI.HandleRequest"]
    WandbAPI -->|"AuthHandler"| Auth["Auth / GraphQL"]
    WandbAPI -->|"FileTransferHandler"| Transfer["Upload / Download"]
    WandbAPI -->|"RunHandler"| Run["Run Lifecycle"]
```

Sources: [core/pkg/server/connection.go:144-176](), [core/internal/wbapi/wbapi.go:174-208]()

---

## Settings Hierarchy

The SDK uses cascading settings (`wandb_settings.Settings`) that merge defaults, configuration files, environment variables (`WANDB_*`), and arguments passed directly to `wandb.init()`. Once initialized, settings are locked to ensure thread safety across child processes.

Sources: [wandb/sdk/wandb_settings.py:66-92]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.unreleased.md](CHANGELOG.unreleased.md)
- [core/internal/version/version.go](core/internal/version/version.go)
- [tests/system_tests/test_core/test_federated_identity.py](tests/system_tests/test_core/test_federated_identity.py)
- [tests/system_tests/test_core/test_wandb_login.py](tests/system_tests/test_core/test_wandb_login.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/test_lib/test_auth.py](tests/unit_tests/test_lib/test_auth.py)
- [tests/unit_tests/test_lib/test_auth_prompt.py](tests/unit_tests/test_lib/test_auth_prompt.py)
- [tests/unit_tests/test_public_api/test_public_api.py](tests/unit_tests/test_public_api/test_public_api.py)
- [tests/unit_tests/test_ssl.py](tests/unit_tests/test_ssl.py)
- [tests/unit_tests/test_wandb_login.py](tests/unit_tests/test_wandb_login.py)
- [wandb/__init__.py](wandb/__init__.py)
- [wandb/__init__.pyi](wandb/__init__.pyi)
- [wandb/__init__.template.pyi](wandb/__init__.template.pyi)
- [wandb/env.py](wandb/env.py)
- [wandb/integration/gym/__init__.py](wandb/integration/gym/__init__.py)
- [wandb/integration/kfp/kfp_patch.py](wandb/integration/kfp/kfp_patch.py)
- [wandb/integration/openai/fine_tuning.py](wandb/integration/openai/fine_tuning.py)
- [wandb/sdk/lib/wbauth/__init__.py](wandb/sdk/lib/wbauth/__init__.py)
- [wandb/sdk/lib/wbauth/auth.py](wandb/sdk/lib/wbauth/auth.py)
- [wandb/sdk/lib/wbauth/authenticate.py](wandb/sdk/lib/wbauth/authenticate.py)
- [wandb/sdk/lib/wbauth/prompt.py](wandb/sdk/lib/wbauth/prompt.py)
- [wandb/sdk/lib/wbauth/settings.py](wandb/sdk/lib/wbauth/settings.py)
- [wandb/sdk/lib/wbauth/validation.py](wandb/sdk/lib/wbauth/validation.py)
- [wandb/wandb_run.py](wandb/wandb_run.py)

</details>



This page provides a quick start guide for using the Weights & Biases Python SDK. It covers installation, authentication, and the basic workflow of initializing runs, logging data, and managing run lifecycle.

---

## Overview

The basic W&B workflow consists of three core steps:
1. **Install and authenticate**: Install the `wandb` Python package and configure API credentials via `wandb.login()` [wandb/__init__.py:37]().
2. **Initialize a run**: Call `wandb.init()` [wandb/__init__.py:31]() to create a `Run` instance [wandb/sdk/wandb_run.py:6]() that tracks experiment metadata.
3. **Log data**: Use `run.log()` or global `wandb.log()` [wandb/__init__.py:90]() to record metrics, media, and structured data.

The SDK coordinates asynchronous background synchronization with the W&B backend via the `wandb-core` service process.

---

## Installation

Install the W&B SDK using pip:

```bash
pip install wandb
```

Or using conda:

```bash
conda install -c conda-forge wandb
```

The current SDK version is defined in `wandb/__init__.py` [wandb/__init__.py:13]() and synchronized with the Go core service version in `core/internal/version/version.go` [core/internal/version/version.go:11]().

**Sources:** [wandb/__init__.py:13](), [core/internal/version/version.go:11]()

---

## Authentication

Before logging data to W&B, clients must authenticate using an API key. Authentication can be performed via the CLI or programmatically.

### Programmatic Login

```python
import wandb

wandb.login(key="your-api-key-here")
```

The function `wandb.login()` is exposed in [wandb/__init__.py:37]() and delegates to `wandb_login.py` to verify credentials against the service API.

### Authentication Flow

Title: "Authentication Architecture and Flow"
```mermaid
graph TB
    subgraph "Python SDK Space"
        UserCode["User Code"]
        LoginFunc["wandb.login()<br/>wandb/__init__.py:37"]
        LoginImpl["wandb_sdk.login<br/>sdk/wandb_login.py"]
        NetRC[".netrc File<br/>~/.netrc"]
        EnvVar["WANDB_API_KEY<br/>Environment Variable"]
    end

    subgraph "Backend Space"
        ServiceApi["ServiceApi.authenticate<br/>wandb.apis.public.service_api"]
        Backend["W&B Backend<br/>GraphQL API"]
    end

    UserCode -->|"invokes"| LoginFunc
    LoginFunc --> LoginImpl
    LoginImpl -->|"checks"| EnvVar
    LoginImpl -->|"reads/writes"| NetRC
    LoginImpl -->|"verifies via"| ServiceApi
    ServiceApi -->|"HTTP/GraphQL"| Backend

    style LoginFunc fill:#f9f9f9
    style LoginImpl fill:#f9f9f9
    style ServiceApi fill:#f9f9f9
```

**Sources:** [wandb/__init__.py:37](), [tests/unit_tests/test_wandb_login.py:108-111]()

---

## Your First Run

Here is a minimal example initializing a run, logging metrics in a training loop, and completing execution:

```python
import wandb

# Initialize a run
run = wandb.init(
    project="my-project",
    config={"learning_rate": 0.01, "epochs": 10}
)

# Training loop
for epoch in range(10):
    loss = 0.5 - epoch * 0.04
    accuracy = 0.5 + epoch * 0.05
    run.log({"loss": loss, "accuracy": accuracy})

# Finish the run
run.finish()
```

### Context Manager Pattern

Using a `with` statement guarantees that `run.finish()` is invoked safely, even if an exception occurs during training:

```python
import wandb

with wandb.init(project="my-project", config={"lr": 0.01}) as run:
    for epoch in range(10):
        run.log({"loss": 0.5 - epoch * 0.04, "epoch": epoch})
```

**Sources:** [wandb/__init__.py:31](), [wandb/__init__.py:35](), [wandb/__init__.py:90]()

---

## Run Initialization and Lifecycle

When `wandb.init()` is invoked, the SDK boots the backend service infrastructure and initializes the `Run` state machine.

Title: "Run Initialization and Service IPC Pipeline"
```mermaid
graph LR
    subgraph "Python SDK Space"
        InitCall["wandb.init()<br/>wandb/__init__.py:31"]
        WandbInit["wandb_sdk.init<br/>sdk/wandb_init.py"]
        WandbSetup["_WandbSetup.setup()<br/>sdk/wandb_setup.py"]
        RunObj["Run<br/>wandb.sdk.wandb_run.Run"]
        InterfaceQueue["InterfaceQueue<br/>sdk/interface/interface.py"]
    end

    subgraph "Go Core Space"
        ServiceProc["wandb-core Service<br/>Go Binary Process"]
    end

    InitCall -->|"calls"| WandbInit
    WandbInit -->|"ensures"| WandbSetup
    WandbSetup -->|"spawns"| ServiceProc
    WandbInit -->|"instantiates"| RunObj
    RunObj -->|"pushes messages"| InterfaceQueue
    InterfaceQueue -->|"IPC (Protobuf)"| ServiceProc

    style InitCall fill:#f9f9f9
    style RunObj fill:#f9f9f9
    style InterfaceQueue fill:#f9f9f9
    style ServiceProc fill:#f9f9f9
```

**Global vs. Run-Specific APIs**:
- `wandb.log()` delegates to `Run.log()` via a pre-init callable proxy [wandb/__init__.py:90]().
- `wandb.config` and `wandb.summary` bind to the active run instance [wandb/__init__.py:88-89]().

**Sources:** [wandb/__init__.py:31](), [wandb/__init__.py:88-90](), [wandb/sdk/wandb_run.py:6]()

---

## Logging Data

Metrics and training artifacts are recorded via `run.log()`. Each call increments or commits history state.

```python
import wandb

with wandb.init(project="my-project") as run:
    run.log({"accuracy": 0.95, "loss": 0.1})
    run.log({"accuracy": 0.96}, step=42)
    
    # Accumulate metrics without committing step immediately
    run.log({"metric_a": 1.0}, commit=False)
    run.log({"metric_b": 2.0}) # Commits both metrics
```

**Sources:** [wandb/__init__.py:90](), [wandb/__init__.template.pyi:192-198]()

---

## Configuration and Summary

- **`wandb.config`**: Stores hyperparameters and configuration variables [wandb/__init__.py:88](). Accessible as attributes or dictionary keys.
- **`wandb.summary`**: Maintains final scalar values or terminal metrics for a run [wandb/__init__.py:89]().

**Sources:** [wandb/__init__.py:88-89](), [wandb/__init__.template.pyi:105-106]()

---

## Finishing Runs and Exit Codes

Runs are terminated explicitly via `run.finish()` [wandb/__init__.py:35]() or globally via `wandb.finish()` [wandb/__init__.py:35](). Exit codes dictate final run status:

```python
with wandb.init(project="my-project") as run:
    try:
        run.log({"loss": 0.2})
    except Exception:
        wandb.finish(exit_code=1)  # Mark run as failed
        raise

wandb.finish(exit_code=0)  # Mark run as successfully completed
```

**Sources:** [wandb/__init__.py:35](), [wandb/__init__.template.pyi:172-176]()

---

# Page: Experimental Clients

# Experimental Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/systemmetrics.go](core/internal/leet/systemmetrics.go)
- [core/internal/leet/systemmetrics_test.go](core/internal/leet/systemmetrics_test.go)
- [experimental/client-csharp/.gitignore](experimental/client-csharp/.gitignore)
- [experimental/client-csharp/build.sh](experimental/client-csharp/build.sh)
- [experimental/client-csharp/examples/Basic/Basic.csproj](experimental/client-csharp/examples/Basic/Basic.csproj)
- [experimental/client-csharp/examples/Basic/Program.cs](experimental/client-csharp/examples/Basic/Program.cs)
- [experimental/client-csharp/examples/Basic/build_and_run.sh](experimental/client-csharp/examples/Basic/build_and_run.sh)
- [experimental/client-csharp/src/Wandb/.editorconfig](experimental/client-csharp/src/Wandb/.editorconfig)
- [experimental/client-csharp/src/Wandb/Internal/IServiceConnectionProtocol.cs](experimental/client-csharp/src/Wandb/Internal/IServiceConnectionProtocol.cs)
- [experimental/client-csharp/src/Wandb/Internal/Manager.cs](experimental/client-csharp/src/Wandb/Internal/Manager.cs)
- [experimental/client-csharp/src/Wandb/Internal/SocketInterface.cs](experimental/client-csharp/src/Wandb/Internal/SocketInterface.cs)
- [experimental/client-csharp/src/Wandb/Internal/TcpClient.cs](experimental/client-csharp/src/Wandb/Internal/TcpClient.cs)
- [experimental/client-csharp/src/Wandb/Lib/Uuids.cs](experimental/client-csharp/src/Wandb/Lib/Uuids.cs)
- [experimental/client-csharp/src/Wandb/Run.cs](experimental/client-csharp/src/Wandb/Run.cs)
- [experimental/client-csharp/src/Wandb/Settings.cs](experimental/client-csharp/src/Wandb/Settings.cs)
- [experimental/client-csharp/src/Wandb/Wandb.cs](experimental/client-csharp/src/Wandb/Wandb.cs)
- [experimental/client-csharp/src/Wandb/Wandb.csproj](experimental/client-csharp/src/Wandb/Wandb.csproj)
- [experimental/go-sdk/bindings/core/embed-core.bin](experimental/go-sdk/bindings/core/embed-core.bin)
- [experimental/go-sdk/bindings/core/generate.go](experimental/go-sdk/bindings/core/generate.go)
- [experimental/go-sdk/go.mod](experimental/go-sdk/go.mod)
- [experimental/go-sdk/go.sum](experimental/go-sdk/go.sum)
- [experimental/go-sdk/gowandb.go](experimental/go-sdk/gowandb.go)
- [experimental/go-sdk/internal/launcher/launcher.go](experimental/go-sdk/internal/launcher/launcher.go)
- [experimental/rust-sdk/.gitignore](experimental/rust-sdk/.gitignore)
- [experimental/rust-sdk/Cargo.lock](experimental/rust-sdk/Cargo.lock)
- [experimental/rust-sdk/Cargo.toml](experimental/rust-sdk/Cargo.toml)
- [experimental/rust-sdk/README.md](experimental/rust-sdk/README.md)
- [experimental/rust-sdk/examples/basic/Cargo.lock](experimental/rust-sdk/examples/basic/Cargo.lock)
- [experimental/rust-sdk/src/launcher.rs](experimental/rust-sdk/src/launcher.rs)
- [experimental/rust-sdk/src/session.rs](experimental/rust-sdk/src/session.rs)
- [tests/system_tests/test_experimental/test_client_csharp.py](tests/system_tests/test_experimental/test_client_csharp.py)
- [xpu/src/gpu_amd.rs](xpu/src/gpu_amd.rs)
- [xpu/src/gpu_apple.rs](xpu/src/gpu_apple.rs)
- [xpu/src/gpu_apple_sources.rs](xpu/src/gpu_apple_sources.rs)
- [xpu/src/gpu_nvidia.rs](xpu/src/gpu_nvidia.rs)
- [xpu/src/gpu_nvidia_dcgm.rs](xpu/src/gpu_nvidia_dcgm.rs)
- [xpu/src/main.rs](xpu/src/main.rs)
- [xpu/src/tpu.monitoring.runtime.rs](xpu/src/tpu.monitoring.runtime.rs)
- [xpu/src/tpu_libtpu.rs](xpu/src/tpu_libtpu.rs)

</details>



## Overview and Scope

The Weights & Biases codebase includes experimental client implementations in non-Python languages—specifically **Go**, **Rust**, and **C#**—alongside specialized system-metrics and data-wrapper components like the `xpu` Rust service (`xpu/src/main.rs`). These clients allow native applications, services, and non-Python environments to interface directly with `wandb-core` via TCP/Unix sockets and Protocol Buffers, mirroring the architectural pattern established by the Python SDK.

Sources:
- `experimental/go-sdk/go.mod:1-8`
- `xpu/src/main.rs:1-15`

---

## C# SDK Client Architecture

The experimental C# SDK (`experimental/client-csharp`) provides a native .NET interface for initializing runs, updating configurations, defining custom metrics, and logging training data. It communicates directly with `wandb-core` via TCP sockets using binary Protocol Buffer payloads.

### Core Components and Data Flow

1. **`WandbTcpClient`**: Defined in `experimental/client-csharp/src/Wandb/Internal/TcpClient.cs:12-32()`, this class manages the underlying `NetworkStream`, handles packet serialization/deserialization, writes thread-safely using a `SemaphoreSlim`, and runs an asynchronous `ReceiveLoopAsync` to capture server responses into pending request dictionaries.
2. **`SocketInterface`**: Defined in `experimental/client-csharp/src/Wandb/Internal/SocketInterface.cs:11-27()`, it exposes high-level domain operations such as `Authenticate`, `DeliverRun`, `DeliverRunStart`, and `DeliverGetSummary` by wrapping `WandbTcpClient`.
3. **`Run`**: Defined in `experimental/client-csharp/src/Wandb/Run.cs:40-74()`, the `Run` class coordinates run lifecycles, configuration updates via `UpdateConfig`, logging via `Log`, and summary fetching via `GetSummary<T>`.

```mermaid
graph TD
    subgraph "Client Space"
        A["Program.cs:Main"] -->|Calls| B["Run.cs:Init"]
        B -->|Invokes| C["SocketInterface.cs:DeliverRun"]
        C -->|Uses| D["TcpClient.cs:SendAsync"]
    end
    subgraph "Transport & Core"
        D -->|Protocol Buffers / TCP| E["WandbTcpClient"]
        E -->|IPC Socket| F["wandb-core Service"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: C# Client Data Flow bridging application logic to `wandb-core` via `WandbTcpClient` and `SocketInterface`.*

Sources:
- `experimental/client-csharp/src/Wandb/Internal/TcpClient.cs:12-32`
- `experimental/client-csharp/src/Wandb/Internal/SocketInterface.cs:11-27`
- `experimental/client-csharp/src/Wandb/Run.cs:40-74`
- `experimental/client-csharp/examples/Basic/Program.cs:11-46`

---

## Go SDK Client

The experimental Go SDK (`experimental/go-sdk`) provides native experiment tracking for Go applications. 

### Module Structure and Dependencies

As specified in `experimental/go-sdk/go.mod:1-8()`, the Go SDK depends directly on the core protocol buffers and internal service packages (`github.com/wandb/wandb/core`) and `google.golang.org/protobuf`. It embeds or launches the `wandb-core` binary to establish local communication streams for metrics ingestion and offline sync.

Sources:
- `experimental/go-sdk/go.mod:1-41`

---

## Rust SDK and System Metrics Service (`xpu`)

The Rust implementation encompasses both experimental client utilities and a standalone system monitoring daemon (`xpu`). The `xpu` crate collects detailed hardware metrics across Linux, Windows, and macOS (Apple Silicon).

### `SystemMonitorService` Implementation

The `xpu` service runs as a gRPC server defined in `xpu/src/main.rs:110-180()`. It monitors its parent process via PID tracking and aggregates hardware stats across multiple GPU monitors (`GpuMonitors`).

```mermaid
graph TD
    subgraph "xpu Service"
        A["main.rs:SystemMonitorServiceImpl"] -->|Polls| B["gpu_nvidia.rs:NvidiaGpu"]
        A -->|Polls| C["gpu_apple.rs:Sampler"]
        A -->|Exposes gRPC| D["SystemMonitorServiceServer"]
    end
    subgraph "Backend Consumer"
        D -->|StatsRecord / Metadata| E["wandb-core Service"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: System Metrics Service architecture showing platform monitor dispatch within `SystemMonitorServiceImpl`.*

### Platform-Specific Metric Collectors

- **NVIDIA GPUs (`gpu_nvidia.rs`)**: `NvidiaGpu` initializes NVML bindings (`experimental/rust-sdk/Cargo.lock`, `xpu/src/gpu_nvidia.rs:152-165()`) to collect metrics like GPU utilization, memory usage, temperatures, and GPM (GPU Performance Monitoring) counters (`GPM_METRICS` in `xpu/src/gpu_nvidia.rs:25-38()`).
- **Apple Silicon GPUs (`gpu_apple.rs`)**: The `Sampler` struct (`xpu/src/gpu_apple.rs:175-183()`) interacts with `IOReport`, SMC sensors, and system APIs to gather power metrics (`cpu_power`, `gpu_power`, `ane_power`), temperatures, and cluster frequency residencies (`calc_freq` in `xpu/src/gpu_apple.rs:85-126()`).

Sources:
- `xpu/src/main.rs:110-205`
- `xpu/src/gpu_nvidia.rs:25-38`
- `xpu/src/gpu_nvidia.rs:152-189`
- `xpu/src/gpu_apple.rs:85-126`
- `xpu/src/gpu_apple.rs:175-192`

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [wandb/cli/cli.py](wandb/cli/cli.py)
- [wandb/data_types.py](wandb/data_types.py)
- [wandb/sdk/wandb_init.py](wandb/sdk/wandb_init.py)
- [wandb/sdk/wandb_login.py](wandb/sdk/wandb_login.py)
- [wandb/sdk/wandb_run.py](wandb/sdk/wandb_run.py)
- [wandb/sdk/wandb_settings.py](wandb/sdk/wandb_settings.py)
- [wandb/sdk/wandb_setup.py](wandb/sdk/wandb_setup.py)
- [wandb/util.py](wandb/util.py)

</details>



## Purpose and Scope

The Python SDK provides the primary user-facing interface for tracking machine learning experiments, logging metrics and artifacts, and managing run lifecycles within Weights & Biases. It exposes core functions like `wandb.init()` and `wandb.log()`, alongside data structures and configuration systems that abstract communication with the underlying `wandb-core` service.

This page provides a high-level overview of the Python SDK's core modules and architecture. For deep technical details, refer to the following child pages:
- [Initialization and Setup](#2.1) — Document `wandb.init()`, `wandb.setup()`, `wandb.login()` and the initialization lifecycle including resume, fork, and settings loading
- [Run Lifecycle](#2.2) — Detail the `Run` object's lifecycle from initialization through active logging to finishing, including state management and decorators
- [Configuration System](#2.3) — Explain `Settings` hierarchy, environment variables, config files, and the configuration cascade with validation
- [Data Types](#2.4) — Document `WBValue`, Media types (`Image`, `Video`, `Audio`), structured types (`Table`, `Histogram`), and interactive visualizations
- [Framework Integrations](#2.5) — Explain lazy loading integration system for PyTorch, TensorFlow, Keras, XGBoost, Metaflow and other ML frameworks
- [Console and Terminal Output](#2.6) — Document console capture, redirect, printer/progress rendering, and terminal error reporting in the Python SDK

---

## SDK Architecture Overview

The Python SDK bridges high-level user code with the asynchronous Go-based `wandb-core` backend via an internal message passing queue and IPC layer.

```mermaid
graph TB
    subgraph "User Code Space"
        Init["wandb.init()"]
        Log["run.log()"]
        Config["run.config"]
    end

    subgraph "Python SDK Entities"
        WandbInit["wandb_init.py:_WandbInit"]
        WandbRun["wandb_run.py:Run"]
        WandbConfig["wandb_config.py:Config"]
        Settings["wandb_settings.py:Settings"]
        Setup["wandb_setup.py:_WandbSetup"]
    end

    subgraph "IPC & Communication"
        InterfaceQueue["interface_queue.py:InterfaceQueue"]
        SendManager["sender.py:SendManager"]
    end

    subgraph "Backend"
        CoreService["wandb-core Service"]
    end

    Init --> WandbInit
    Log --> WandbRun
    Config --> WandbConfig

    WandbInit --> Setup
    WandbInit --> Settings
    WandbInit --> WandbRun
    WandbRun --> InterfaceQueue
    InterfaceQueue --> SendManager
    SendManager --> CoreService
```

Sources: [wandb/sdk/wandb_init.py:158-198](), [wandb/sdk/wandb_setup.py:89-116](), [wandb/sdk/wandb_settings.py:61-103]()

---

## 2.1 Initialization and Setup

The initialization lifecycle manages global state, authentication credentials, and run establishment. It is coordinated through `wandb.setup()`, `wandb.login()`, and `wandb.init()`.

For details on configuration loading, resume states, process forks, and backend service connection during startup, see [Initialization and Setup](#2.1).

```mermaid
graph LR
    Setup["wandb.setup()"] --> Login["wandb.login()"]
    Login --> Init["wandb_init.py:_WandbInit"]
    Init --> Settings["wandb_settings.py:Settings"]
    Settings --> Run["wandb_run.py:Run"]
```

Sources: [wandb/sdk/wandb_init.py:1-198](), [wandb/sdk/wandb_setup.py:89-116](), [wandb/sdk/wandb_login.py:20-123]()

---

## 2.2 Run Lifecycle

The `Run` class tracks experiment execution from creation through metric recording to final teardown. It implements state tracking, decorators for safeguarding execution, and message transmission.

For details on run states, active logging methods, decorators, and exit hooks, see [Run Lifecycle](#2.2).

Sources: [wandb/sdk/wandb_run.py:143-240]()

---

## 2.3 Configuration System

The configuration architecture relies on Pydantic-backed `Settings` models and hierarchical cascades. It aggregates configuration data from default values, files, environment variables, runtime detection, and explicit arguments.

For details on the settings hierarchy, environment overrides, and validation mechanics, see [Configuration System](#2.3).

Sources: [wandb/sdk/wandb_settings.py:61-183]()

---

## 2.4 Data Types

The SDK provides specialized classes inheriting from `WBValue` for logging rich, structured data and media assets (such as images, audio, video, tables, and histograms) directly to W&B runs.

For details on media serialization, structured tables, and custom visualizations, see [Data Types](#2.4).

Sources: [wandb/data_types.py:1-68]()

---

## 2.5 Framework Integrations

To reduce startup overhead, the SDK utilizes lazy-loading integration modules that hook into popular machine learning libraries (PyTorch, TensorFlow, Keras, XGBoost, Metaflow, etc.) only when they are imported or utilized.

For details on the lazy loading import hook system and framework bindings, see [Framework Integrations](#2.5).

Sources: [wandb/util.py:136-187]()

---

## 2.6 Console and Terminal Output

Console and terminal management involves capturing standard output and error streams, formatting progress bars via `printer.py`, and handling terminal error redirection.

For details on stream redirection, progress rendering, and error reporting, see [Console and Terminal Output](#2.6).

Sources: [wandb/sdk/wandb_settings.py:156-173]()

---

# Page: Initialization and Setup

# Initialization and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/runbranch/resume.go](core/internal/runbranch/resume.go)
- [core/internal/runbranch/resume_test.go](core/internal/runbranch/resume_test.go)
- [core/internal/runbranch/state.go](core/internal/runbranch/state.go)
- [core/internal/runbranch/state_test.go](core/internal/runbranch/state_test.go)
- [core/internal/runupserter/runupserter.go](core/internal/runupserter/runupserter.go)
- [core/internal/runupserter/runupserter_test.go](core/internal/runupserter/runupserter_test.go)
- [core/internal/runupsertertest/runupsertertest.go](core/internal/runupsertertest/runupsertertest.go)
- [tests/assets/notebooks/init_finishes_previous.ipynb](tests/assets/notebooks/init_finishes_previous.ipynb)
- [tests/conftest.py](tests/conftest.py)
- [tests/system_tests/test_core/test_resume.py](tests/system_tests/test_core/test_resume.py)
- [tests/system_tests/test_core/test_resume_auto.py](tests/system_tests/test_core/test_resume_auto.py)
- [tests/system_tests/test_core/test_wandb_clean_full.py](tests/system_tests/test_core/test_wandb_clean_full.py)
- [tests/system_tests/test_core/test_wandb_settings.py](tests/system_tests/test_core/test_wandb_settings.py)
- [tests/system_tests/test_functional/sync/test_sync.py](tests/system_tests/test_functional/sync/test_sync.py)
- [tests/system_tests/test_notebooks/conftest.py](tests/system_tests/test_notebooks/conftest.py)
- [tests/system_tests/test_notebooks/test_notebooks.py](tests/system_tests/test_notebooks/test_notebooks.py)
- [tests/unit_tests/test_wandb_clean.py](tests/unit_tests/test_wandb_clean.py)
- [tests/unit_tests/test_wandb_init.py](tests/unit_tests/test_wandb_init.py)
- [wandb/cli/clean.py](wandb/cli/clean.py)
- [wandb/cli/cli.py](wandb/cli/cli.py)
- [wandb/data_types.py](wandb/data_types.py)
- [wandb/jupyter.py](wandb/jupyter.py)
- [wandb/sdk/wandb_init.py](wandb/sdk/wandb_init.py)
- [wandb/sdk/wandb_login.py](wandb/sdk/wandb_login.py)
- [wandb/sdk/wandb_run.py](wandb/sdk/wandb_run.py)
- [wandb/sdk/wandb_settings.py](wandb/sdk/wandb_settings.py)
- [wandb/sdk/wandb_setup.py](wandb/sdk/wandb_setup.py)
- [wandb/util.py](wandb/util.py)

</details>



This document describes the initialization and setup system for the W&B Python SDK and core service layer. It covers the three main entry points for starting W&B tracking (`wandb.init()`, `wandb.setup()`, and `wandb.login()`), the settings hierarchy and configuration cascade, the initialization lifecycle including resume, fork, and settings loading, and Go-side run initialization via `runupserter`.

For information about the Run object's lifecycle after initialization, see [Run Lifecycle](#2.2). For details on the Settings object and configuration cascade, see [Configuration System](#2.3).

---

## Public API Entry Points

The W&B SDK provides three primary functions for initialization and authentication:

### wandb.init()

The main entry point for creating a run. Returns a `Run` object that represents a single experiment or training session.

**Key File**: [wandb/sdk/wandb_init.py:158-198]()

**Common Parameters**:
- `project`: Project name (inferred from git repo or directory if not set)
- `entity`: Team or user name
- `id`: Run ID (generated if not provided)
- `name`: Display name for the run
- `config`: Dictionary of hyperparameters
- `resume`: Resume behavior (`"allow"`, `"must"`, `"never"`, `"auto"`)
- `mode`: Operation mode (`"online"`, `"offline"`, `"disabled"`, `"shared"`)
- `settings`: Advanced settings as a `Settings` object or dict

### wandb.setup()

Prepares W&B for use in the current process and its children. This is typically called implicitly by `wandb.init()`, but can be called explicitly for better performance in multiprocessing scenarios.

**Key File**: [wandb/sdk/wandb_setup.py:89-187]()

**Purpose**:
- Initializes global settings singleton (`_WandbSetup`)
- Starts the internal service process (`wandb-core` via `AsyncioManager`)
- Sets up environment variables inherited by child processes

### wandb.login()

Authenticates the user with W&B servers. Usually unnecessary as `wandb.init()` handles authentication implicitly.

**Key File**: [wandb/sdk/wandb_login.py:20-123]()

**Authentication Sources** (in order of precedence):
1. Explicit `key` parameter
2. `WANDB_API_KEY` environment variable
3. `WANDB_IDENTITY_TOKEN_FILE` for JWT-based auth
4. System settings file (`~/.config/wandb/settings`)
5. `.netrc` file
6. Interactive prompt (if TTY available)

Title: Entry Points Architecture and Component Mapping
```mermaid
graph TB
    subgraph "Python API Space"
        init["wandb.init()"]
        setup["wandb.setup()"]
        login["wandb.login()"]
    end
    
    subgraph "Implementation Space"
        WandbInit["_WandbInit<br/>(wandb_init.py)"]
        WandbSetup["_WandbSetup<br/>(wandb_setup.py)"]
        WandbLogin["_login()<br/>(wandb_login.py)"]
    end
    
    subgraph "Core Data & Service Space"
        Settings["Settings<br/>(wandb_settings.py)"]
        Run["Run<br/>(wandb_run.py)"]
        RunUpserter["RunUpserter<br/>(runupserter.go)"]
    end
    
    init --> WandbInit
    setup --> WandbSetup
    login --> WandbLogin
    
    WandbInit --> Settings
    WandbInit --> Run
    WandbSetup --> Settings
    WandbLogin --> Settings
    Run --> RunUpserter
```
Sources: [wandb/sdk/wandb_init.py:158-198](), [wandb/sdk/wandb_setup.py:89-187](), [wandb/sdk/wandb_login.py:20-123]()

---

## Initialization Flow

The initialization process is orchestrated by the `_WandbInit` class and involves multiple stages, communicating with the backend and `wandb-core`.

Title: Run Initialization Sequence
```mermaid
sequenceDiagram
    participant User
    participant init as wandb.init()
    participant WandbInit as _WandbInit
    participant Setup as _WandbSetup
    participant Settings
    participant Run
    participant Upserter as RunUpserter (Go)
    
    User->>init: Call with parameters
    init->>Setup: Get or create singleton
    Setup->>Settings: Load global settings
    init->>WandbInit: Create instance
    WandbInit->>WandbInit: maybe_login()
    WandbInit->>Settings: Build run settings
    WandbInit->>WandbInit: set_run_id() & make_run_config()
    WandbInit->>Run: Create Run object
    Run->>Upserter: InitRun(record, params)
    Upserter-->>Run: Run upserted & validated
    Run-->>User: Return Run instance
```
Sources: [wandb/sdk/wandb_init.py:158-198](), [wandb/sdk/wandb_setup.py:89-187](), [core/internal/runupserter/runupserter.go:107-180]()

### Detailed Initialization Methods

The `_WandbInit` class orchestrates initialization through these key methods:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `maybe_login()` | Authenticate if needed | Skip if offline/disabled, call `wandb_login._login()` |
| `make_run_settings()` | Build run settings | Merge global → init params → user settings → SageMaker |
| `set_run_id()` | Determine run ID | Load from resume file or generate new ID |
| `make_run_config()` | Build config dict | Parse config, handle artifacts, set branch points |
| `setup_run_log_directory()` | Create run directories | Create files_dir, log files, symlinks |

Sources: [wandb/sdk/wandb_init.py:158-198]()

---

## Settings Loading Hierarchy

Settings are loaded from multiple sources and merged in a specific order. Each source can override settings from lower-priority sources.

Title: Settings Precedence Cascade
```mermaid
graph TB
    Start["Settings Initialization"]
    
    Start --> DefaultValues["1. Default Values<br/>(Settings class defaults)"]
    DefaultValues --> SystemSettings["2. System Settings File<br/>(~/.config/wandb/settings)"]
    SystemSettings --> EnvVars["3. Environment Variables<br/>(WANDB_* prefixed)"]
    EnvVars --> SystemEnv["4. System Environment Detection"]
    SystemEnv --> SageMaker["5. SageMaker Settings"]
    SageMaker --> GlobalSetup["6. wandb.setup() Settings"]
    GlobalSetup --> InitSettings["7. wandb.init() Parameters"]
    InitSettings --> Final["Final Settings Object"]
```
Sources: [wandb/sdk/wandb_settings.py:61-104]()

### Settings Object Structure

The `Settings` class ([wandb/sdk/wandb_settings.py:61-183]()) is a Pydantic model with three categories of settings:
- **Public Settings**: User-facing configuration such as `project`, `entity`, `mode`, `resume`, `base_url`, `api_key`.
- **Internal Settings**: Prefixed with `x_`, handling low-level SDK behavior (`x_disable_stats`, `x_cli_only_mode`).
- **Computed Settings**: Read-only fields derived from runtime environment (`files_dir`, `log_dir`, `sync_dir`, `wandb_dir`, `app_url`).

Sources: [wandb/sdk/wandb_settings.py:61-183]()

---

## Run ID, Resume Modes, and Go-Side Upsert

W&B supports multiple modes for run identification and resumption, interacting with `RunUpserter` in Go (`[core/internal/runupserter/runupserter.go:107-180]()`).

### Resume and Branching Modes

| Resume Mode | Behavior | Use Case |
|-------------|----------|----------|
| `None` (default) | Always creates new run | Normal operation |
| `"allow"` | Resume if run exists, else create new | Crash recovery with flexibility |
| `"must"` | Resume existing run or fail | Strict continuation |
| `"never"` | Create new run or fail if ID exists | Prevent accidental overwrites |
| `"auto"` | Resume last failed run on this machine | Automatic crash recovery |

When resuming, rewinding, or forking, `RunUpserter` modifies metadata before making `UpsertBucket` GraphQL requests (`[core/internal/runupserter/runupserter.go:182-204]`).

Sources: [wandb/sdk/wandb_init.py:158-198](), [core/internal/runupserter/runupserter.go:107-204]()

---

## Authentication Flow

Authentication is managed by `wandb.login()` and `_login()` in `wandb/sdk/wandb_login.py`.

Title: Authentication Resolution Workflow
```mermaid
graph TB
    Start["Authentication Request"] --> CheckJWT["Check WANDB_IDENTITY_TOKEN_FILE"]
    CheckJWT -->|Present| UseJWT["Use JWT Token"]
    CheckJWT -->|Absent| CheckKey["Check Explicit Key or Env Var"]
    CheckKey -->|Found| Validate["Verify Credentials via ServiceApi"]
    CheckKey -->|NotFound| Prompt["Interactive TTY Prompt"]
    Prompt --> Validate
    Validate --> Done["Authenticated session established"]
```
Sources: [wandb/sdk/wandb_login.py:20-123]()

---

## Global Singleton State

The `_WandbSetup` singleton ([wandb/sdk/wandb_setup.py:89-187]()) maintains global library state, including active runs, settings, and the background asynchronous service connection (`ServiceConnection`). It is fork-aware: if `os.getpid()` changes in a child process (e.g., via `multiprocessing`), a new singleton is instantiated.

Sources: [wandb/sdk/wandb_setup.py:89-187]()

---

## Sweep and Launch Contexts

When running inside a sweep or W&B Launch job, initialization parameters are adjusted:
- **Sweeps**: `settings.sweep_id` locks certain run configurations and ignores conflicting `wandb.init()` parameters [wandb/sdk/wandb_init.py:158-198]().
- **Launch**: `_handle_launch_config` parses runtime configs from `WANDB_CONFIG` environment variables or json overrides files [wandb/sdk/wandb_init.py:74-104]().

Sources: [wandb/sdk/wandb_init.py:74-104](), [wandb/sdk/wandb_init.py:158-198]()

---

# Page: Run Lifecycle

# Run Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/system_tests/test_core/test_mode_disabled_full.py](tests/system_tests/test_core/test_mode_disabled_full.py)
- [tests/unit_tests/test_wandb_run.py](tests/unit_tests/test_wandb_run.py)
- [wandb/cli/cli.py](wandb/cli/cli.py)
- [wandb/data_types.py](wandb/data_types.py)
- [wandb/sdk/wandb_init.py](wandb/sdk/wandb_init.py)
- [wandb/sdk/wandb_login.py](wandb/sdk/wandb_login.py)
- [wandb/sdk/wandb_run.py](wandb/sdk/wandb_run.py)
- [wandb/sdk/wandb_settings.py](wandb/sdk/wandb_settings.py)
- [wandb/sdk/wandb_setup.py](wandb/sdk/wandb_setup.py)
- [wandb/util.py](wandb/util.py)

</details>



## Purpose and Scope
This document details the lifecycle of the `wandb.Run` object in the Weights & Biases Python SDK, tracking its evolution from initialization through active logging to completion. It covers state management, lifecycle decorators, background status checking, process forking, teardown procedures, and global run registration.

Sources: `[wandb/sdk/wandb_run.py:477-2773]()`, `[wandb/sdk/wandb_init.py:155-1558]()`

---

## Overview
A `Run` object represents a single unit of computation tracked by W&B, typically corresponding to an ML experiment. The run progresses through distinct lifecycle phases managed by `wandb.sdk.wandb_run.Run` `[wandb/sdk/wandb_run.py:477-2773]()`:
1. **Initialization**: Created via `wandb.init()` `[wandb/sdk/wandb_init.py:1-9]()`, establishing backend connections and starting the internal service process.
2. **Active**: Accepting logging operations (`run.log()`), saving files, and monitoring system metrics via `RunStatusChecker` `[wandb/sdk/wandb_run.py:153-200]()`.
3. **Finishing**: Executing teardown hooks, flushing buffers, and uploading final artifacts via `run.finish()` `[wandb/sdk/wandb_run.py:2540-2773]()`.
4. **Finished**: Terminal state where further operations are blocked by decorators.

Sources: `[wandb/sdk/wandb_run.py:477-708]()`, `[wandb/sdk/wandb_init.py:1-10]()`

---

## Run States and Flags
The `Run` object maintains several boolean flags and process identifiers to track its lifecycle state:

| Flag / Property | Type | Purpose |
|-----------------|------|---------|
| `_is_finished` | `bool` | Indicates the run has completed and rejects new operations |
| `_is_attached` | `bool` | Indicates the run has been attached in a forked process |
| `_forked` | `bool` | Indicates the run was created via process forking |
| `_atexit_cleanup_called` | `bool` | Tracks whether atexit cleanup has been executed |
| `_init_pid` | `int` | Process ID of the process that initialized the run |
| `_attach_pid` | `int` | Process ID currently attached to the run |
| `_attach_id` | `str | None` | Identifier used for attaching (typically the `run_id`) |

### State Diagram: Run Lifecycle (Code Entity Space)
```mermaid
stateDiagram-v2
    [*] --> Initializing: wandb.init()
    Initializing --> Active: Run._init() completes
    Active --> Finishing: Run.finish() or context exit
    Active --> Finished: _is_finished=True on error
    Finishing --> Finished: _finish() completes
    Finished --> [*]
    
    Active --> Active: Run.log(), Run.save(), Config updates
    
    note right of Initializing
        _is_finished=False
        _is_attached=False
        _atexit_cleanup_called=False
    end note
    
    note right of Active
        _is_finished=False
        All public methods available
        RunStatusChecker active
    end note
    
    note right of Finishing
        Executing TeardownHook
        Uploading final data
        Shutting down backend
    end note
    
    note right of Finished
        _is_finished=True
        Methods raise UsageError
        Backend connection closed
    end note
```
Sources: `[wandb/sdk/wandb_run.py:569-708]()`, `[wandb/sdk/wandb_run.py:2540-2773]()`

---

## Lifecycle Decorators
Three core decorators enforce execution invariants on `Run` methods:

### `_log_to_run` Decorator
Sets the logging context to the current run ID, ensuring messages target the correct log files.
* Implementation: `[wandb/sdk/wandb_run.py:374-401]()`

### `_attach` Decorator
Enables multiprocessing support by detecting process ID mismatches and automatically triggering reattachment (`wandb._attach()`) when methods are invoked in a forked child process.
* Implementation: `[wandb/sdk/wandb_run.py:407-446]()`, `[wandb/sdk/wandb_run.py:779-808]()`

### `_raise_if_finished` Decorator
Prevents operations on terminated runs by raising a `UsageError` if `_is_finished` is true.
* Implementation: `[wandb/sdk/wandb_run.py:449-467]()`

### Decorator Execution Flow (Code Entity Space)
```mermaid
graph TD
    A["MethodInvocation"] --> B["_raise_if_finished"]
    B -->|Check _is_finished==True| C["Raise UsageError"]
    B -->|Check _is_finished==False| D["_attach"]
    D -->|PID != _attach_pid| E["wandb._attach(run)"]
    D -->|PID == _attach_pid| F["_log_to_run"]
    E --> F
    F --> G["Execute Run Method"]
    G --> H["Return Result"]
```
Sources: `[wandb/sdk/wandb_run.py:374-467]()`

---

## Initialization Phase
The initialization phase creates and configures a `Run` instance via `_WandbInit` `[wandb/sdk/wandb_init.py:158-184]`.

### Initialization Sequence
```mermaid
sequenceDiagram
    participant User as UserCode
    participant Init as _WandbInit
    participant Run as Run
    participant Backend as Backend
    participant Setup as _WandbSetup
    
    User->>Init: wandb.init()
    Init->>Init: maybe_login()
    Init->>Init: make_run_settings()
    Init->>Init: set_run_id()
    Init->>Run: Run.__init__(settings, config)
    Run->>Run: _init()
    Init->>Backend: Backend.setup()
    Backend->>Run: Establish ServiceConnection
    Init->>Setup: add_active_run(run)
    Init->>Run: RunStatusChecker.start()
    Init-->>User: Return Run object
```
Sources: `[wandb/sdk/wandb_init.py:838-1146]()`, `[wandb/sdk/wandb_run.py:569-708]()`

### Key Steps
1. **Settings Resolution**: Merges global singleton settings with explicit keyword arguments `[wandb/sdk/wandb_init.py:265-327]()`.
2. **Run ID Assignment**: Generates or loads run IDs via `runid.generate_id()` `[wandb/sdk/wandb_init.py:368-413]()`.
3. **Config Construction**: Merges sweep, launch, and user-provided configurations `[wandb/sdk/wandb_init.py:434-537]()`.
4. **Backend Connection**: Instantiates the service client and `InterfaceQueue` `[wandb/sdk/wandb_init.py:1059-1107]()`.
5. **Status Monitoring**: Spawns a `RunStatusChecker` instance to poll background states `[wandb/sdk/wandb_run.py:151-367]()`.

Sources: `[wandb/sdk/wandb_init.py:838-1146]`, `[wandb/sdk/wandb_run.py:569-708]()`

---

## Active Phase
During the active phase, the run accepts user operations and coordinates metrics logging, configuration updates, and file saving.

### Core Operations
* **`log()`**: Records metrics, increments `_step`, serializes data to Protocol Buffers, and pushes to `InterfaceQueue` `[wandb/sdk/wandb_run.py:1414-1700]()`.
* **`save()`**: Stages files or glob patterns for background upload `[wandb/sdk/wandb_run.py:2037-2139]()`.
* **Config Updates**: Mutates `Run.config`, broadcasting updates to the backend `[wandb/sdk/wandb_config.py:96-308]()`.

### Background Monitoring (`RunStatusChecker`)
The `RunStatusChecker` class runs three background threads to check network status, stop requests, and internal messages `[wandb/sdk/wandb_run.py:153-200]()`.

```mermaid
graph TB
    subgraph "RunStatusChecker [wandb/sdk/wandb_run.py]"
        Main["__init__()"]
        Thread1["_network_status_thread (NetStatThr)"]
        Thread2["RunStopChecker"]
        Thread3["RunMessages"]
    end
    
    subgraph "Service Process Communication"
        NetAPI["check_network_status()"]
        StopAPI["run_stopping.RunStopChecker"]
        MsgAPI["run_messages.RunMessages"]
    end
    
    Main --> Thread1
    Main --> Thread2
    Main --> Thread3
    
    Thread1 -->|Polls every 5s| NetAPI
    Thread2 -->|Polls stop signal| StopAPI
    Thread3 -->|Polls messages| MsgAPI
```
Sources: `[wandb/sdk/wandb_run.py:151-367]()`

---

## Finishing Phase
The finishing phase ensures graceful shutdown and data persistence.

### Finish Sequence
```mermaid
sequenceDiagram
    participant User as UserCode
    participant Run as Run
    participant Checker as RunStatusChecker
    participant Hooks as TeardownHook
    participant Backend as Backend
    
    User->>Run: finish() / __exit__()
    Run->>Run: Set finishing flag
    Run->>Checker: stop()
    Checker->>Checker: join() background threads
    Run->>Hooks: Execute EARLY TeardownStage
    Run->>Backend: Finish stream & poll exit
    Run->>Hooks: Execute LATE TeardownStage
    Run->>Setup: remove_active_run(run)
    Run->>Run: _is_finished = True
    Run-->>User: Return exit result
```
Sources: `[wandb/sdk/wandb_run.py:2540-2773]()`

### Teardown Hooks
Teardown hooks (`TeardownHook`) are categorized into `TeardownStage.EARLY` and `TeardownStage.LATE` to enforce correct cleanup ordering (e.g., IPython unregistering versus log handler disposal) `[wandb/sdk/wandb_run.py:143-151]()`.

Sources: `[wandb/sdk/wandb_run.py:2540-2773]()`, `[wandb/sdk/wandb_init.py:609-723]()`

---

## Process Forking and Multiprocessing
`Run` instances support pickling and multiprocessing via `__getstate__` and `__setstate__` methods `[wandb/sdk/wandb_run.py:779-808]()`.

* **Pickled state**: Preserves `_attach_id`, `_init_pid`, and `_is_finished`.
* **Unpickled state**: In a child process, the first method invocation triggers the `_attach` decorator to re-establish service connection `[wandb/sdk/wandb_run.py:407-446]()`.

Sources: `[wandb/sdk/wandb_run.py:779-808]()`, `[wandb/sdk/wandb_run.py:407-446]()`

---

## Context Manager Protocol
The `Run` object implements the Python context manager protocol (`__enter__` and `__exit__`), automatically invoking `finish()` upon block exit or exception propagation `[wandb/sdk/wandb_run.py:2508-2538]()`.

Sources: `[wandb/sdk/wandb_run.py:2508-2538]()`

---

## Global Run Management
The `_WandbSetup` singleton manages active runs across the process using `_active_runs` and `_active_runs_lock` `[wandb/sdk/wandb_setup.py:89-166]()`.

* **`add_active_run(run)`**: Registers a run upon initialization `[wandb/sdk/wandb_setup.py:118-129]()`.
* **`remove_active_run(run)`**: Unregisters a run upon completion `[wandb/sdk/wandb_setup.py:130-143]()`.
* **`finish_all_active_runs()`**: Iterates through active runs and finishes them `[wandb/sdk/wandb_setup.py:153-168]()`.

Sources: `[wandb/sdk/wandb_setup.py:89-166]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/settings/settings.go](core/internal/settings/settings.go)
- [core/pkg/service_go_proto/wandb_settings.pb.go](core/pkg/service_go_proto/wandb_settings.pb.go)
- [wandb/proto/v5/wandb_settings_pb2.py](wandb/proto/v5/wandb_settings_pb2.py)
- [wandb/proto/v5/wandb_settings_pb2.pyi](wandb/proto/v5/wandb_settings_pb2.pyi)
- [wandb/proto/v6/wandb_settings_pb2.py](wandb/proto/v6/wandb_settings_pb2.py)
- [wandb/proto/v6/wandb_settings_pb2.pyi](wandb/proto/v6/wandb_settings_pb2.pyi)
- [wandb/proto/v7/wandb_settings_pb2.py](wandb/proto/v7/wandb_settings_pb2.py)
- [wandb/proto/v7/wandb_settings_pb2.pyi](wandb/proto/v7/wandb_settings_pb2.pyi)
- [wandb/proto/wandb_settings.proto](wandb/proto/wandb_settings.proto)
- [wandb/sdk/wandb_config.py](wandb/sdk/wandb_config.py)

</details>



This page documents the W&B SDK's configuration system, which consists of two distinct but complementary subsystems: **Settings** for SDK behavior and **Config** for run hyperparameters. For information about run lifecycle management, see [Run Lifecycle](#2.2). For initialization procedures, see [Initialization and Setup](#2.1).

## Overview

The configuration system manages two separate concerns:

- **Settings** ([wandb/sdk/wandb_settings.py]()): Controls SDK behavior, authentication, networking, file paths, and system integration. Settings are primarily configured via environment variables, configuration files, and `wandb.init()` arguments.
- **Config** ([wandb/sdk/wandb_config.py]()): Stores run-specific hyperparameters and experimental parameters. Config values are logged with the run and displayed in the W&B UI.

These systems are independent: Settings determine *how* the SDK operates, while Config determines *what* parameters define your experiment.

Sources: [wandb/sdk/wandb_settings.py](), [wandb/sdk/wandb_config.py]()

## Settings System

### Settings Class Architecture

The `Settings` class is a Pydantic `BaseModel` defined in [wandb/sdk/wandb_settings.py:66-1600]() with over 100 configuration fields. It uses Pydantic v2's validation system to ensure type safety and enforce constraints.

Title for diagram: "Settings Architecture and Pipeline"
```mermaid
graph TB
    subgraph "Settings Categories"
        Public["Public Settings<br/>(api_key, project, entity)"]
        Internal["Internal Settings<br/>(x_disable_stats, x_file_stream_*)"]
        Computed["Computed Settings<br/>(_offline, files_dir, sync_dir)"]
    end
    
    Public --> Validation["Pydantic Validators"]
    Internal --> Validation
    Validation --> Settings["Settings Instance"]
    Settings --> Computed
    
    Settings --> Proto["Protobuf Serialization"]
    Proto --> Service["wandb-core Service"]
```

Sources: [wandb/sdk/wandb_settings.py:66-92]()

#### Public Settings

Public settings are the primary interface for users to configure W&B behavior:

| Setting | Type | Purpose |
|---------|------|---------|
| `base_url` | `str` | W&B backend URL (default: "https://api.wandb.ai") |
| `api_key` | `Optional[str]` | Authentication key |
| `project` | `Optional[str]` | Project name |
| `entity` | `Optional[str]` | User or team name |
| `mode` | `Literal["online", "offline", "shared", "disabled"]` | Operating mode |
| `console` | `Literal["auto", "off", "wrap", "redirect"]` | Console capture method |
| `save_code` | `Optional[bool]` | Whether to save source code |
| `resume` | `Optional[Literal["allow", "must", "never", "auto"]]` | Resume behavior |

Sources: [wandb/sdk/wandb_settings.py:94-478]()

#### Internal Settings (x_ prefix)

Internal settings control low-level SDK behavior and are prefixed with `x_`:

| Setting | Type | Purpose |
|---------|------|---------|
| `x_disable_stats` | `bool` | Disable system metrics collection |
| `x_disable_meta` | `bool` | Disable metadata collection |
| `x_file_stream_max_bytes` | `Optional[int]` | Filestream request size limit |
| `x_stats_pid` | `Optional[int]` | Process ID for stats monitoring |
| `x_extra_http_headers` | `Optional[Dict[str, str]]` | Additional HTTP headers |

These settings are not part of the stable public API and may change between versions.

Sources: [wandb/sdk/wandb_settings.py:486-700]()

#### Computed Settings

Computed settings are derived from other settings and the environment. They are read-only properties marked with `@computed_field`:

| Setting | Derived From | Purpose |
|---------|--------------|---------|
| `_offline` | `mode`, `base_url` | Whether run is offline |
| `_noop` | `mode` | Whether SDK is disabled |
| `files_dir` | `root_dir`, `x_files_dir`, `run_id` | Directory for run files |
| `sync_dir` | `root_dir`, `run_id` | Directory for sync metadata |
| `log_user` | `sync_dir` | Path to user log file |

Sources: [wandb/sdk/wandb_settings.py:700-1000]()

### Settings Loading Hierarchy

Settings are loaded from multiple sources in a specific precedence order. Later sources override earlier ones.

Title for diagram: "Settings Loading Cascade Hierarchy"
```mermaid
graph TD
    Start["Settings()"] --> Defaults["1. Pydantic Default Values"]
    Defaults --> SystemFile["2. System Settings File<br/>~/.config/wandb/settings"]
    SystemFile --> EnvVars["3. Environment Variables<br/>WANDB_*"]
    EnvVars --> SystemEnv["4. System Environment Detection<br/>(Jupyter, SageMaker, Colab)"]
    SystemEnv --> UserSettings["5. User Settings from Server<br/>(code_saving_enabled)"]
    UserSettings --> InitArgs["6. wandb.init() Arguments"]
    InitArgs --> Final["Final Settings"]
    
    style Defaults fill:#f9f9f9
    style SystemFile fill:#f9f9f9
    style EnvVars fill:#f9f9f9
    style SystemEnv fill:#f9f9f9
    style UserSettings fill:#f9f9f9
    style InitArgs fill:#e8e8e8
    style Final fill:#e8e8e8
```

Sources: [wandb/sdk/wandb_setup.py:190-248](), [wandb/sdk/wandb_init.py:265-327]()

#### 1. Default Values

Pydantic field defaults provide baseline values:

```python
base_url: str = "https://api.wandb.ai"
heartbeat_seconds: int = 30
symlink: bool = Field(default_factory=lambda: platform.system() != "Windows")
```

Sources: [wandb/sdk/wandb_settings.py:125-465]()

#### 2. System Settings File

The system settings file is loaded from `~/.config/wandb/settings` (or `WANDB_CONFIG_DIR/settings`). This file stores persistent global settings like `base_url` for on-premises installations.

The file uses a simple key-value format managed by [wandb/sdk/lib/settings_file.py](). Settings are read via `Settings.update_from_system_settings()` which calls `Settings.read_system_settings()`.

Sources: [wandb/sdk/wandb_setup.py:217-226](), [wandb/sdk/wandb_settings.py:1447-1475]()

#### 3. Environment Variables

All settings can be overridden via environment variables prefixed with `WANDB_`. The SDK converts environment variable names to setting names:

| Environment Variable | Settings Field |
|---------------------|----------------|
| `WANDB_PROJECT` | `project` |
| `WANDB_ENTITY` | `entity` |
| `WANDB_API_KEY` | `api_key` |
| `WANDB_MODE` | `mode` |
| `WANDB_BASE_URL` | `base_url` |
| `WANDB_CONSOLE` | `console` |
| `WANDB_DISABLE_CODE` | `disable_code` |
| `WANDB_X_DISABLE_STATS` | `x_disable_stats` |

The conversion is performed by `Settings.update_from_env_vars()` which iterates through `os.environ` and matches keys with the `WANDB_` prefix.

Sources: [wandb/sdk/wandb_setup.py:229-231](), [wandb/sdk/wandb_settings.py:1345-1446]()

#### 4. System Environment Detection

The SDK automatically detects execution environments and adjusts settings:

Title for diagram: "Environment Detection Routing"
```mermaid
graph LR
    Detect["Environment Detection"] --> Jupyter["Jupyter Notebook"]
    Detect --> SageMaker["AWS SageMaker"]
    Detect --> Colab["Google Colab"]
    Detect --> Kaggle["Kaggle"]
    
    Jupyter --> JupyterSettings["_jupyter=True<br/>_notebook=True"]
    SageMaker --> SageMakerSettings["run_id, run_group<br/>from env vars"]
    Colab --> ColabSettings["_colab=True"]
    Kaggle --> KaggleSettings["_kaggle=True"]
```

This is performed by `Settings.update_from_system_environment()`.

Sources: [wandb/sdk/wandb_setup.py:233-234](), [wandb/sdk/wandb_settings.py:1229-1262]()

#### 5. User Settings from Server

When logged in and online, the SDK fetches user preferences from the W&B server via the viewer query. These settings include:

- `save_code`: Whether code saving is enabled for the user
- `email`: User email address

This is loaded in `_WandbSetup._load_user_settings()` and applied in `wandb_init.py`.

Sources: [wandb/sdk/wandb_setup.py:331-345](), [wandb/sdk/wandb_init.py:296-306]()

#### 6. Programmatic Overrides

Settings passed to `wandb.setup()` or `wandb.init()` have the highest precedence:

```python
wandb.setup(settings=wandb.Settings(project="my-project"))
wandb.init(project="override-project", mode="offline")
```

The `Settings.update_from_settings()` method merges these overrides.

Sources: [wandb/sdk/wandb_init.py:280-285](), [wandb/sdk/wandb_settings.py:1477-1499]()

### Settings Lifecycle

Title for diagram: "Settings State Machine Lifecycle"
```mermaid
stateDiagram-v2
    [*] --> Created: Settings()
    Created --> Loading: _load_settings()
    Loading --> GlobalSettings: wandb.setup()
    GlobalSettings --> RunSettings: wandb.init()
    RunSettings --> Frozen: Run.__init__()
    Frozen --> [*]: Run.finish()
```

Sources: [wandb/sdk/wandb_setup.py:190-248](), [wandb/sdk/wandb_init.py:265-327]()

#### Global Settings (_WandbSetup)

Global settings are managed by the `_WandbSetup` singleton ([wandb/sdk/wandb_setup.py:89-403]()):

```python
wl = wandb_setup.singleton()
settings = wl.settings  # Access global settings
```

The singleton is fork-aware: calling `wandb_setup.singleton()` in a forked process returns a new instance to avoid sharing state between processes.

Sources: [wandb/sdk/wandb_setup.py:405-453]()

#### Run Settings

Run settings are created in `_WandbInit.make_run_settings()`:

1. Copy global settings
2. Apply `wandb.init()` arguments
3. Infer SageMaker settings if applicable
4. Load user settings from server
5. Set default project name if not specified
6. Generate unique label for shared mode

Sources: [wandb/sdk/wandb_init.py:265-327]()

#### Settings Freezing

Once a run is created, its settings are frozen. The `Run.settings` property returns a deep copy to prevent modification:

```python
@property
def settings(self) -> Settings:
    """A frozen copy of run's Settings object."""
    return self._settings.model_copy(deep=True)
```

Sources: [wandb/sdk/wandb_run.py:815-820]()

### Special Settings Patterns

#### Auto-Resume

The `resume="auto"` mode uses a resume file to persist run IDs across script executions:

Title for diagram: "Auto-Resume File Resolution"
```mermaid
graph TD
    Init["wandb.init(resume='auto')"] --> CheckFile["Check resume_fname file"]
    CheckFile --> FileExists{File exists?}
    FileExists -->|Yes| LoadID["Load run_id from file"]
    FileExists -->|No| GenerateID["Generate new run_id"]
    LoadID --> UseID["Use loaded run_id"]
    GenerateID --> SaveID["Save run_id to file"]
    SaveID --> UseID
    UseID --> CreateRun["Create/resume run"]
```

The resume file path defaults to `wandb_dir/wandb-resume.json` and is managed by `_WandbInit.set_run_id()`.

Sources: [wandb/sdk/wandb_init.py:329-413]()

#### SageMaker Integration

When running on AWS SageMaker, the SDK automatically configures settings from environment variables:

```python
if sagemaker.is_using_sagemaker() and sagemaker.set_run_id(settings):
    settings.run_id = os.getenv("TRAINING_JOB_NAME")
    settings.run_group = os.getenv("TRAINING_JOB_ARN")
```

Sources: [wandb/sdk/wandb_init.py:287-294](), [wandb/integration/sagemaker/sagemaker.py]()

#### Sweep and Launch Contexts

In Sweep or Launch contexts, the SDK clears user-provided `project`, `entity`, and `run_id` settings to prevent conflicts:

```python
if self._wl.settings.sweep_id:
    warnings.append(f"Ignoring project {init_settings.project!r} when running a sweep.")
    init_settings.project = None
```

Sources: [wandb/sdk/wandb_init.py:222-263]()

## Config System

The `Config` system is separate from `Settings` and stores run-specific hyperparameters that define the experiment. These values are logged with the run and displayed in the W&B UI for comparison across runs.

### Config vs Settings

| Aspect | Settings | Config |
|--------|----------|--------|
| Purpose | SDK behavior and integration | Experiment hyperparameters |
| Visibility | Not visible in UI | Displayed prominently in UI |
| Scope | Process/system-wide | Per-run |
| Type | Pydantic model | Dict-like object |
| Validation | Strict type validation | Loose, JSON-friendly |
| File | `wandb_settings.py` | `wandb_config.py` |

Sources: [wandb/sdk/wandb_settings.py](), [wandb/sdk/wandb_config.py]()

### Config Class

The `Config` class ([wandb/sdk/wandb_config.py:23-308]()) is a dictionary-like object with special features:

```python
class Config:
    def __init__(self):
        object.__setattr__(self, "_items", dict())       # Key-value storage
        object.__setattr__(self, "_locked", dict())      # Locked keys
        object.__setattr__(self, "_users", dict())       # Lock owners
        object.__setattr__(self, "_callback", None)      # Persistence callback
        object.__setattr__(self, "_settings", None)      # Reference to Settings
```

#### Dictionary Interface

Config supports standard dictionary operations:

```python
run.config["learning_rate"] = 0.001
run.config.batch_size = 32
run.config.get("epochs", default=10)
run.config.update({"dropout": 0.5})
```

Sources: [wandb/sdk/wandb_config.py:130-193]()

#### Nested Values

Config supports nested dictionaries:

```python
run.config["optimizer"] = {
    "type": "adam",
    "lr": 0.001,
    "betas": [0.9, 0.999]
}
# Access via dictionary or attribute syntax
lr = run.config["optimizer"]["lr"]
```

Sources: [wandb/sdk/wandb_config.py:56-60]()

### Config Sources

Config values are loaded from multiple sources during `wandb.init()`:

Title for diagram: "Config Sources Accumulation Flow"
```mermaid
graph TD
    Start["Config Initialization"] --> SageMaker["1. SageMaker Config<br/>parse_sm_config()"]
    SageMaker --> GlobalConfig["2. Global Config<br/>_WandbSetup.config"]
    GlobalConfig --> InitConfig["3. init(config=...) Argument"]
    InitConfig --> SweepConfig["4. Sweep Config<br/>from sweep_param_path"]
    SweepConfig --> LaunchConfig["5. Launch Config<br/>from WANDB_CONFIG"]
    LaunchConfig --> Artifacts["6. Artifact Substitution"]
    Artifacts --> Final["Final Config"]
```

Sources: [wandb/sdk/wandb_init.py:434-537]()

#### 1. SageMaker Config

When running on SageMaker, hyperparameters are loaded from SageMaker environment variables:

```python
if sagemaker.is_using_sagemaker():
    sagemaker_config = sagemaker.parse_sm_config()
    config.update(sagemaker_config)
```

Sources: [wandb/sdk/wandb_init.py:483-490]()

#### 2. Global Config

Global config comes from:
- `config_paths` setting: YAML files specified in settings
- `config-defaults.yaml`: Automatically loaded if present in working directory

The `_WandbSetup.config` property reads these files:

```python
@property
def config(self) -> dict:
    config = {}
    if self.settings.config_paths:
        for config_path in self.settings.config_paths:
            config_dict = config_util.dict_from_config_file(config_path)
            if config_dict:
                config.update(config_dict)
    return config
```

Sources: [wandb/sdk/wandb_setup.py:347-365](), [wandb/sdk/wandb_config.py:252-256]()

#### 3. Init Config Argument

The `config` parameter to `wandb.init()` accepts:
- Dictionary
- Namespace (argparse)
- String path to YAML file
- absl FLAGS

These are parsed by `parse_config()`:

```python
config = parse_config(
    config or dict(),
    include=config_include_keys,
    exclude=config_exclude_keys,
)
```

Sources: [wandb/sdk/wandb_init.py:470-474](), [wandb/sdk/wandb_helper.py]()

#### 4. Sweep Config

When running a sweep, config values are loaded from the sweep parameter file specified by `sweep_param_path` setting:

```python
if self._wl._sweep_config:
    result.sweep_no_artifacts.update(self._wl._sweep_config)
```

Sources: [wandb/sdk/wandb_init.py:506-511]()

#### 5. Launch Config

In W&B Launch, config overrides come from:
- `WANDB_CONFIG` environment variable (JSON string)
- `launch_config_path` file (JSON)
- `WANDB_CONFIG_0`, `WANDB_CONFIG_1`, ... (chunked JSON for large configs)

```python
launch_run_config: dict[str, Any] = {}
if os.environ.get("WANDB_CONFIG") is not None:
    launch_run_config = json.loads(os.environ.get("WANDB_CONFIG", "{}"))
```

Sources: [wandb/sdk/wandb_init.py:60-90](), [wandb/sdk/wandb_init.py:513-518]()

#### 6. Artifact Substitution

Config values that reference artifacts are automatically resolved. Artifacts can be specified as:
- Artifact objects: `wandb.Artifact`
- Artifact strings: `"entity/project/artifact:version"`
- Weave references: `{"_type": "artifactVersion", ...}`

The substitution is handled by `_split_artifacts_from_config()` which extracts artifact values and calls `_config_artifact_callback()` to resolve them.

Sources: [wandb/sdk/wandb_init.py:546-556](), [wandb/sdk/wandb_run.py:710-745]()

### Config Features

#### Locked Keys

Config keys can be locked to prevent modification. This is used by Sweeps to ensure sweep parameters aren't accidentally changed:

```python
run.config.update_locked({"learning_rate": 0.01}, user="sweep")
# Attempting to change learning_rate will warn and be ignored
run.config["learning_rate"] = 0.001  # Warning: locked by 'sweep'
```

The lock mechanism uses `_locked` dict to map keys to user IDs:

```python
def _check_locked(self, key, ignore_locked=False) -> bool:
    locked = self._locked.get(key)
    if locked is not None:
        locked_user = self._users_inv[locked]
        if not ignore_locked:
            wandb.termwarn(f"Config item '{key}' was locked by '{locked_user}'")
        return True
    return False
```

Sources: [wandb/sdk/wandb_config.py:136-145](), [wandb/sdk/wandb_config.py:217-250]()

#### Merge vs Update

Two methods for updating config:
- `update_locked()`: Shallow update with locking
- `merge_locked()`: Recursive merge with locking

```python
# Shallow update
run.config.update_locked({"optimizer": {"lr": 0.001}}, user="sweep")

# Recursive merge preserves existing keys
run.config.merge_locked({"optimizer": {"momentum": 0.9}}, user="sweep")
# Result: {"optimizer": {"lr": 0.001, "momentum": 0.9}}
```

Sources: [wandb/sdk/wandb_config.py:229-250]()

#### Value Change Protection

By default, Config prevents changing values once set. This can be overridden:

```python
# Default: raises ConfigError
run.config["learning_rate"] = 0.01
run.config["learning_rate"] = 0.001  # Error!

# Allow changes
run.config.update({"learning_rate": 0.001}, allow_val_change=True)
```

In Jupyter notebooks, `allow_val_change` defaults to `True` for convenience.

Sources: [wandb/sdk/wandb_config.py:272-298]()

#### Callback Mechanism

Config changes trigger a callback that persists updates to the backend:

```python
def _config_callback(self, key=None, val=None, data=None):
    """Called when config is modified to sync to backend."""
    if self._backend and self._backend.interface:
        self._backend.interface.publish_config(...)
```

The callback is set during Run initialization via `Config._set_callback()`.

Sources: [wandb/sdk/wandb_config.py:108-110](), [wandb/sdk/wandb_run.py:602-603]()

#### Sanitization

Config values are sanitized to ensure they're JSON-serializable:

```python
def _sanitize(self, key, val, allow_val_change=None):
    # Strip leading/trailing dashes from keys
    key = key.strip("-")
    
    # Reject WBValue objects (Media, Histograms)
    if isinstance(val, wandb.sdk.data_types.base_types.wb_value.WBValue):
        raise TypeError("WBValue objects cannot be added to run config")
    
    # Convert to JSON-friendly format
    val = json_friendly_val(val)
    
    return key, val
```

Sources: [wandb/sdk/wandb_config.py:272-298]()

### Config Persistence

Config is persisted through multiple mechanisms:

Title for diagram: "Config Persistence Pipeline to Backend"
```mermaid
graph LR
    ConfigUpdate["Config Update"] --> Callback["Callback Triggered"]
    Callback --> Interface["InterfaceQueue"]
    Interface --> Handler["HandleManager"]
    Handler --> ConfigRecord["ConfigRecord Protobuf"]
    ConfigRecord --> Backend["Backend Process"]
    Backend --> FileStream["FileStream<br/>config.yaml"]
    Backend --> Server["W&B Server<br/>GraphQL"]
```

1. Config updates trigger the callback
2. Callback publishes to `InterfaceQueue`
3. `HandleManager` creates a `ConfigRecord` protobuf
4. Backend writes to `config.yaml` in run directory
5. Backend syncs to W&B server via GraphQL

Sources: [wandb/sdk/wandb_run.py:602-603](), [wandb/sdk/internal/handler.py]()

## Configuration Files

### System Settings File

Location: `~/.config/wandb/settings` (or `$WANDB_CONFIG_DIR/settings`)

Format: Simple key=value pairs

```
base_url=https://api.wandb.ai
```

The file is managed by `SettingsFiles` class in [wandb/sdk/lib/settings_file.py]() which provides atomic read/write operations.

Sources: [wandb/sdk/wandb_setup.py:217-226](), [wandb/sdk/lib/settings_file.py]()

### Config Defaults File

Location: `config-defaults.yaml` in working directory

Format: YAML dictionary

```yaml
learning_rate: 0.001
batch_size: 32
epochs: 10
optimizer:
  type: adam
  beta1: 0.9
  beta2: 0.999
```

This file is automatically loaded by `Config._load_defaults()` if present.

Sources: [wandb/sdk/wandb_config.py:252-256]()

### Resume File

Location: `wandb/wandb-resume.json` (configurable via `resume_fname` setting)

Format: JSON with run_id

```json
{
  "run_id": "abc123def456"
}
```

Used by `resume="auto"` mode to persist run IDs across executions.

Sources: [wandb/sdk/wandb_init.py:329-413]()

## Validation and Type Safety

### Settings Validation

Settings uses Pydantic validators to enforce constraints:

```python
@field_validator("run_tags", mode="before")
@classmethod
def _validate_run_tags(cls, tags):
    if tags is None:
        return None
    # Validate each tag
    for tag in tags:
        if not isinstance(tag, str):
            raise ValueError(f"Tag must be a string, got {type(tag)}")
        if not RE_LABEL.match(tag):
            raise ValueError(f"Invalid tag: {tag}")
    return tuple(tags)
```

Sources: [wandb/sdk/wandb_settings.py:1120-1150]()

### Config Validation

Config validation is looser but prevents problematic values:

```python
def _sanitize(self, key, val, allow_val_change=None):
    # Reject WBValue objects
    if isinstance(val, wandb.sdk.data_types.base_types.wb_value.WBValue):
        raise TypeError("WBValue objects cannot be added to run config")
    
    # Reject nested artifacts
    if isinstance(val, dict) and check_dict_contains_nested_artifact(val):
        raise ValueError("Artifacts can only be top level keys")
    
    # Convert to JSON-friendly format
    val = json_friendly_val(val)
```

Sources: [wandb/sdk/wandb_config.py:272-308]()

## Advanced Patterns

### Shared Mode Configuration

In shared mode, multiple processes log to the same run. Each process needs a unique label:

```python
if settings._shared and not settings.x_label:
    prefix = settings.host or ""
    label = runid.generate_id()
    settings.x_label = f"{prefix}-{label}" if prefix else label
```

The label distinguishes system metrics and console logs from different processes.

Sources: [wandb/sdk/wandb_init.py:318-325]()

### Settings Serialization

Settings are serialized to Protocol Buffers for transmission to the wandb-core service. Client-only settings are excluded:

```python
CLIENT_ONLY_SETTINGS = (
    "anonymous",
    "app_url_override",
    "files_dir",
    "max_end_of_run_history_metrics",
    "max_end_of_run_summary_metrics",
    "reinit",
    "x_files_dir",
    "x_sync_dir_suffix",
)
```

The `to_proto()` method handles serialization.

Sources: [wandb/sdk/wandb_settings.py:53-64](), [wandb/sdk/wandb_settings.py:1264-1344]()

### Config Static View

The `ConfigStatic` class provides a read-only snapshot of config:

```python
config_static = run.config_static
# Raises AttributeError on modification attempts
config_static.learning_rate = 0.001  # Error!
```

Sources: [wandb/sdk/wandb_config.py:310-327]()

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BREAKING.md](BREAKING.md)
- [core/internal/data_types/data_types.go](core/internal/data_types/data_types.go)
- [core/internal/data_types/data_types_test.go](core/internal/data_types/data_types_test.go)
- [tests/system_tests/test_artifacts/test_data_types.py](tests/system_tests/test_artifacts/test_data_types.py)
- [tests/system_tests/test_core/test_data_types_full.py](tests/system_tests/test_core/test_data_types_full.py)
- [tests/system_tests/test_core/test_wandb.py](tests/system_tests/test_core/test_wandb.py)
- [tests/unit_tests/test_data_types.py](tests/unit_tests/test_data_types.py)
- [tests/unit_tests/test_dtypes.py](tests/unit_tests/test_dtypes.py)
- [tests/unit_tests/test_eval_table.py](tests/unit_tests/test_eval_table.py)
- [tests/unit_tests/test_eval_table_ces.py](tests/unit_tests/test_eval_table_ces.py)
- [tests/unit_tests/test_eval_table_media_ces.py](tests/unit_tests/test_eval_table_media_ces.py)
- [tests/unit_tests/test_eval_table_weave.py](tests/unit_tests/test_eval_table_weave.py)
- [tests/unit_tests/test_lib/test_sparkline.py](tests/unit_tests/test_lib/test_sparkline.py)
- [tests/unit_tests/test_media/test_media_logging.py](tests/unit_tests/test_media/test_media_logging.py)
- [tests/unit_tests/test_plot.py](tests/unit_tests/test_plot.py)
- [tests/unit_tests/test_require_user.py](tests/unit_tests/test_require_user.py)
- [tests/unit_tests/test_tables.py](tests/unit_tests/test_tables.py)
- [tests/unit_tests/test_wandb_config.py](tests/unit_tests/test_wandb_config.py)
- [tests/unit_tests/test_wandb_summary.py](tests/unit_tests/test_wandb_summary.py)
- [tests/unit_tests/test_weave_media_adapters.py](tests/unit_tests/test_weave_media_adapters.py)
- [wandb/integration/tensorboard/log.py](wandb/integration/tensorboard/log.py)
- [wandb/integration/weave/media_adapters.py](wandb/integration/weave/media_adapters.py)
- [wandb/plot/__init__.py](wandb/plot/__init__.py)
- [wandb/plot/bar.py](wandb/plot/bar.py)
- [wandb/plot/confusion_matrix.py](wandb/plot/confusion_matrix.py)
- [wandb/plot/histogram.py](wandb/plot/histogram.py)
- [wandb/plot/line.py](wandb/plot/line.py)
- [wandb/plot/line_series.py](wandb/plot/line_series.py)
- [wandb/plot/pr_curve.py](wandb/plot/pr_curve.py)
- [wandb/plot/roc_curve.py](wandb/plot/roc_curve.py)
- [wandb/plot/scatter.py](wandb/plot/scatter.py)
- [wandb/sdk/data_types/_dtypes.py](wandb/sdk/data_types/_dtypes.py)
- [wandb/sdk/data_types/audio.py](wandb/sdk/data_types/audio.py)
- [wandb/sdk/data_types/base_types/media.py](wandb/sdk/data_types/base_types/media.py)
- [wandb/sdk/data_types/base_types/wb_value.py](wandb/sdk/data_types/base_types/wb_value.py)
- [wandb/sdk/data_types/bokeh.py](wandb/sdk/data_types/bokeh.py)
- [wandb/sdk/data_types/eval_table/__init__.py](wandb/sdk/data_types/eval_table/__init__.py)
- [wandb/sdk/data_types/eval_table/_media_ces.py](wandb/sdk/data_types/eval_table/_media_ces.py)
- [wandb/sdk/data_types/eval_table/_writer.py](wandb/sdk/data_types/eval_table/_writer.py)
- [wandb/sdk/data_types/eval_table/_writer_ces.py](wandb/sdk/data_types/eval_table/_writer_ces.py)
- [wandb/sdk/data_types/eval_table/_writer_factory.py](wandb/sdk/data_types/eval_table/_writer_factory.py)
- [wandb/sdk/data_types/eval_table/_writer_weave.py](wandb/sdk/data_types/eval_table/_writer_weave.py)
- [wandb/sdk/data_types/eval_table/eval_table.py](wandb/sdk/data_types/eval_table/eval_table.py)
- [wandb/sdk/data_types/helper_types/bounding_boxes_2d.py](wandb/sdk/data_types/helper_types/bounding_boxes_2d.py)
- [wandb/sdk/data_types/helper_types/image_mask.py](wandb/sdk/data_types/helper_types/image_mask.py)
- [wandb/sdk/data_types/histogram.py](wandb/sdk/data_types/histogram.py)
- [wandb/sdk/data_types/html.py](wandb/sdk/data_types/html.py)
- [wandb/sdk/data_types/image.py](wandb/sdk/data_types/image.py)
- [wandb/sdk/data_types/molecule.py](wandb/sdk/data_types/molecule.py)
- [wandb/sdk/data_types/object_3d.py](wandb/sdk/data_types/object_3d.py)
- [wandb/sdk/data_types/plotly.py](wandb/sdk/data_types/plotly.py)
- [wandb/sdk/data_types/saved_model.py](wandb/sdk/data_types/saved_model.py)
- [wandb/sdk/data_types/table.py](wandb/sdk/data_types/table.py)
- [wandb/sdk/data_types/table_decorators.py](wandb/sdk/data_types/table_decorators.py)
- [wandb/sdk/data_types/utils.py](wandb/sdk/data_types/utils.py)
- [wandb/sdk/data_types/video.py](wandb/sdk/data_types/video.py)
- [wandb/sdk/internal/incremental_table_util.py](wandb/sdk/internal/incremental_table_util.py)

</details>



This page provides full technical documentation for the W&B data type system, focusing on the class hierarchy centered around `WBValue` [wandb/sdk/data_types/base_types/wb_value.py](), media types (`Image` [wandb/sdk/data_types/image.py](), `Video` [wandb/sdk/data_types/video.py](), `Audio`), structured types (`Table`, `Histogram`), helper types (`BoundingBoxes2D`, `ImageMask`, `Classes`), and internal serialization/binding mechanisms like `val_to_json` [wandb/sdk/data_types/utils.py:63]() and `bind_to_run` [wandb/sdk/data_types/base_types/media.py:109]().

## Overview

Weights & Biases data types are specialized Python classes inheriting from `WBValue`. They encapsulate complex objects (such as multi-dimensional tensors, arrays, images, videos, and tables), manage file staging, compute content hashes (`_sha256`), and serialize themselves into JSON payloads that get transmitted across the Python-Core IPC boundary or stored in artifact stores.

Title: "Data Type Class Inheritance and Code Entities"
```mermaid
classDiagram
    class WBValue {
        +to_json(run)
    }
    class Media {
        #str _path
        #str _sha256
        #int _size
        +bind_to_run(run, key, step)
        +file_is_set()
    }
    class BatchableMedia {
        +MAX_ITEMS
        +seq_to_json()
    }
    class Image {
        +__init__(data_or_path, boxes, masks)
    }
    class Video {
        +__init__(data_or_path, fps, format)
    }
    class Table {
        +add_data(*row)
        +to_json(run)
    }
    class Histogram {
        +__init__(data, np_histogram)
    }
    class Object3D {
        +__init__(data_or_path)
    }

    WBValue <|-- Media : inherits
    Media <|-- BatchableMedia : inherits
    BatchableMedia <|-- Image : inherits
    BatchableMedia <|-- Video : inherits
    BatchableMedia <|-- Object3D : inherits
    WBValue <|-- Table : inherits
    WBValue <|-- Histogram : inherits
```
*Diagram: Core inheritance structure mapping natural concepts to classes like `Image`, `Video`, `Table`, and `Media`.*

Sources: [wandb/sdk/data_types/base_types/wb_value.py](), [wandb/sdk/data_types/base_types/media.py:51](), [wandb/sdk/data_types/image.py:47](), [wandb/sdk/data_types/video.py:75]()

---

## Base Classes

### WBValue and Media

`WBValue` serves as the abstract root base class for all serializable W&B structures. It requires subclasses to implement serialization logic. 

`Media` extends `WBValue` for items that are stored as separate files outside the primary JSON stream (e.g., image files, audio tracks, video encodings). The `Media` class tracks file paths, computes SHA-256 digests via `_set_file()`, and manages local staging before run binding [wandb/sdk/data_types/base_types/media.py:51-89]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserLogsMediaObject"]
    end
    subgraph "CodeEntitySpace"
        B["wandb.sdk.data_types.base_types.media.Media::_set_file"] --> C["hashlib.sha256"]
        B --> D["os.path.getsize"]
        C --> E["Media::_sha256"]
        D --> F["Media::_size"]
        E --> G["Media::bind_to_run"]
        G --> H["Media::to_json"]
    end
    A --> B
```
*Diagram: Bridging natural language description of media processing to underlying methods like `_set_file`, `bind_to_run`, and `to_json`.*

Sources: [wandb/sdk/data_types/base_types/media.py:51-180]()

---

## Media Types: Image, Video, Audio, and Object3D

### Image (`wandb.Image`)

The `Image` class handles 2D visual data supplied as PIL images, NumPy arrays, PyTorch tensors, or file paths [wandb/sdk/data_types/image.py:47-78](). It supports auxiliary annotations such as bounding boxes (`BoundingBoxes2D`) and segmentation masks (`ImageMask`).

- **Key Attributes**: `_image`, `_classes`, `_boxes`, `_masks`, `_file_type`.
- **Implementation Details**: Non-file inputs are written out to temporary files or directories managed by `MEDIA_TMP`. When bound to a run, filenames follow a deterministic pattern containing key, step, and hash prefix via `_wb_filename` [wandb/sdk/data_types/base_types/media.py:24]().

Sources: [wandb/sdk/data_types/image.py:47-183](), [wandb/sdk/data_types/base_types/media.py:24-145]()

### Video (`wandb.Video`)

`Video` manages temporal visual arrays (such as action sequences or generated animations). It accepts file paths, `BytesIO` streams, or multi-dimensional NumPy/PyTorch tensors [wandb/sdk/data_types/video.py:103]().

- **Encoding**: Raw tensor frames are encoded into `.mp4`, `.gif`, `.webm`, or `.ogg` containers using helper writers like `write_gif_with_image_io` [wandb/sdk/data_types/video.py:47]().
- **Constraints**: Requires explicit format specification when initialized from raw array buffers or io streams.

Sources: [wandb/sdk/data_types/video.py:47-129]()

### Object3D (`wandb.Object3D`)

`Object3D` enables 3D point cloud and bounding box visualization (supporting formats such as `.obj`, `.gltf`, `.glb`, `.stl`, and `.pts.json`) [wandb/sdk/data_types/object_3d.py:28](). It incorporates spatial helpers like quaternion-to-rotation matrix conversions and 3D bounding box helpers (`box3d`) [wandb/sdk/data_types/object_3d.py:94,122]().

Sources: [wandb/sdk/data_types/object_3d.py:1-207]()

---

## Structured Types: Table and Histogram

### Table (`wandb.Table`)

`Table` provides structured row-and-column data containers. Tables can store heterogeneous scalar and media types (like inline images or audio snippets).

- **Logging Modes**: Tables support standard logging as well as `INCREMENTAL` logging mode (`log_mode="INCREMENTAL"`), which logs incremental row additions to avoid re-uploading entire tables [wandb/sdk/data_types/utils.py:150]().
- **Evaluation Tables & CES Integration**: Through `_media_ces.py`, table cells containing media are prepared for specialized backends (such as Weave/CES extensions), enforcing size thresholds (`CES_MAX_CELL_BYTES`) and handling rehydration [wandb/sdk/data_types/eval_table/_media_ces.py:50]().

Sources: [wandb/sdk/data_types/utils.py:133-191](), [wandb/sdk/data_types/eval_table/_media_ces.py:1-191]()

### Histogram (`wandb.Histogram`)

`Histogram` compiles raw numeric sequences or pre-computed bin/count tuples into frequency distributions suitable for UI charts [tests/unit_tests/test_data_types.py:76-97]().

Sources: [tests/unit_tests/test_data_types.py:76-107]()

---

## Serialization and Run Binding Pipeline

When data types are passed into `wandb.log()`, they flow through `history_dict_to_json()` and `val_to_json()` [wandb/sdk/data_types/utils.py:35,63]().

```mermaid
graph TD
    A["wandb.log() payload dict"] --> B["history_dict_to_json()"]
    B --> C{"Is value a WBValue / Media / Table?"}
    C -->|Yes| D["val_to_json()"]
    C -->|No| E["Pass through primitive / serializable"]
    D --> F["Media::bind_to_run()"]
    F --> G["File copied/linked into run.dir"]
    F --> H["run._publish_file()"]
    D --> I["WBValue::to_json()"]
    I --> J["Return JSON dictionary for backend"]
```
*Diagram: Control and data flow during type conversion and run binding.*

Sources: [wandb/sdk/data_types/utils.py:35-156](), [wandb/sdk/data_types/base_types/media.py:109-166]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_functional/dspy/test_dspy.py](tests/system_tests/test_functional/dspy/test_dspy.py)
- [tests/system_tests/test_functional/keras/test_keras.py](tests/system_tests/test_functional/keras/test_keras.py)
- [tests/system_tests/test_functional/test_tensorboard/conftest.py](tests/system_tests/test_functional/test_tensorboard/conftest.py)
- [tests/system_tests/test_functional/test_tensorboard/test_keras_tb_callback.py](tests/system_tests/test_functional/test_tensorboard/test_keras_tb_callback.py)
- [tests/system_tests/test_functional/test_tensorboard/test_tb_w_sb3.py](tests/system_tests/test_functional/test_tensorboard/test_tb_w_sb3.py)
- [tests/system_tests/test_functional/test_tensorboard/test_tensorboardX.py](tests/system_tests/test_functional/test_tensorboard/test_tensorboardX.py)
- [tests/system_tests/test_functional/test_tensorboard/test_tf_summary.py](tests/system_tests/test_functional/test_tensorboard/test_tf_summary.py)
- [tests/system_tests/test_functional/test_tensorboard/test_torch_tb.py](tests/system_tests/test_functional/test_tensorboard/test_torch_tb.py)
- [tests/system_tests/test_functional/test_tensorboard/test_wandb_tb_log.py](tests/system_tests/test_functional/test_tensorboard/test_wandb_tb_log.py)
- [wandb/integration/keras/__init__.py](wandb/integration/keras/__init__.py)
- [wandb/integration/keras/callbacks/__init__.py](wandb/integration/keras/callbacks/__init__.py)
- [wandb/integration/keras/callbacks/metrics_logger.py](wandb/integration/keras/callbacks/metrics_logger.py)
- [wandb/integration/keras/callbacks/model_checkpoint.py](wandb/integration/keras/callbacks/model_checkpoint.py)
- [wandb/integration/keras/callbacks/tables_builder.py](wandb/integration/keras/callbacks/tables_builder.py)
- [wandb/integration/keras/keras.py](wandb/integration/keras/keras.py)
- [wandb/integration/metaflow/__init__.py](wandb/integration/metaflow/__init__.py)
- [wandb/integration/metaflow/data_pandas.py](wandb/integration/metaflow/data_pandas.py)
- [wandb/integration/metaflow/data_pytorch.py](wandb/integration/metaflow/data_pytorch.py)
- [wandb/integration/metaflow/data_sklearn.py](wandb/integration/metaflow/data_sklearn.py)
- [wandb/integration/metaflow/errors.py](wandb/integration/metaflow/errors.py)
- [wandb/integration/metaflow/metaflow.py](wandb/integration/metaflow/metaflow.py)
- [wandb/integration/tensorboard/__init__.py](wandb/integration/tensorboard/__init__.py)
- [wandb/integration/tensorboard/monkeypatch.py](wandb/integration/tensorboard/monkeypatch.py)
- [wandb/integration/tensorflow/__init__.py](wandb/integration/tensorflow/__init__.py)

</details>



This page documents the lazy loading integration system and framework-specific extensions provided by Weights & Biases for PyTorch, TensorFlow, Keras, XGBoost, Metaflow, TensorBoard, and other machine learning tools. These integrations enable automated logging of metrics, gradients, parameters, and model artifacts with minimal code changes.

## Lazy Loading and Import Hooks

Weights & Biases uses lazy loading and dynamic import hooks to minimize overhead and avoid premature imports of heavy ML libraries. When `wandb` is imported, framework integration namespaces are registered using utility hooks such as `wandb.util.add_import_hook` so that validation and monkeypatching occur only when the target framework is loaded into `sys.modules`.

```mermaid
graph TD
    UserCode["User Code: import keras"] --> SysModules["sys.modules"]
    SysModules --> ImportHook["wandb.util.add_import_hook('keras')"]
    ImportHook --> CheckVersion["wandb/integration/keras/keras.py: _check_keras_version()"]
    CheckVersion --> VersionOK{"Version >= 2.4.0"}
    VersionOK -->|Yes| PatchKeras["patch_tf_keras()"]
    VersionOK -->|No| TermWarn["wandb.termwarn()"]
```

Sources:
- [wandb/integration/keras/keras.py:1-27](wandb/integration/keras/keras.py:1-28)

## PyTorch Integration

The PyTorch integration provides model parameter and gradient tracking through `wandb.watch()`, capturing computational graphs and weight distributions during training loops.

### Model Watching Architecture

The `wandb.watch()` function hooks into `torch.nn.Module` instances to register forward and backward hooks on parameters and submodules.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "wandb.init()"
    participant Watch as "wandb.watch()"
    participant Model as "torch.nn.Module"
    participant Run as "wandb.run"

    User->>Init: Initialize run
    User->>Watch: wandb.watch(model, log="all")
    Watch->>Model: Register forward/backward hooks
    User->>Model: forward() & loss.backward()
    Model-->>Run: Stream weights, biases & gradients
```

Sources:
- [wandb/sdk/wandb_watch.py:27-148](wandb/sdk/wandb_watch.py:27-151)

## Keras and TensorFlow Integrations

Keras and TensorFlow integrations provide specialized callbacks for automated metric collection, learning rate tracking, and model checkpointing.

### Key Keras Callback Classes

- `WandbMetricsLogger` (`wandb/integration/keras/callbacks/metrics_logger.py`): Automatically logs training/validation metrics, epoch steps, and learning rates at epoch or batch granularity.
- `WandbModelCheckpoint` (`wandb/integration/keras/callbacks/model_checkpoint.py`): Subclasses `tf.keras.callbacks.ModelCheckpoint` to continuously save and version model checkpoints as `wandb.Artifact` instances.

```mermaid
classDiagram
    class Callback {
        +on_epoch_end()
        +on_train_batch_end()
    }
    class WandbMetricsLogger {
        -_get_lr()
        +on_epoch_end()
        +on_train_batch_end()
    }
    class WandbModelCheckpoint {
        +filepath
        +save_best_only
        +_log_ckpt_as_artifact()
        +on_epoch_end()
        +on_train_batch_end()
    }
    Callback <|-- WandbMetricsLogger
    ModelCheckpoint <|-- WandbModelCheckpoint
```

Sources:
- [wandb/integration/keras/callbacks/metrics_logger.py:18-131](wandb/integration/keras/callbacks/metrics_logger.py:18-132)
- [wandb/integration/keras/callbacks/model_checkpoint.py:22-190](wandb/integration/keras/callbacks/model_checkpoint.py:22-191)
- [wandb/integration/keras/__init__.py:1-9](wandb/integration/keras/__init__.py:1-10)

## TensorBoard Integration and Monkeypatching

The TensorBoard integration intercepts summary writes across TensorFlow 2 (`gen_summary_ops`), TensorFlow 1 (`writer.writer`), `tensorboardX`, and PyTorch TensorBoard writers by patching event file creation and summary file writers.

### Monkeypatch Lifecycle

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Patch as "wandb.integration.tensorboard.monkeypatch.patch()"
    participant Writers as "TensorBoard / TF Writers"
    participant Backend as "W&B Stream"

    User->>Patch: patch(root_logdir)
    Patch->>Writers: Override EventFileWriter & create_summary_file_writer
    User->>Writers: tf.summary.scalar() / writer.add_scalar()
    Writers->>Backend: _notify_tensorboard_logdir() -> Sync event logs
```

Sources:
- [wandb/integration/tensorboard/monkeypatch.py:27-183](wandb/integration/tensorboard/monkeypatch.py:27-183)

## Metaflow Integration

The Metaflow integration tracks data assets, parameters, and models across workflow steps using decorators and proxy objects.

### Artifact Tracking Utilities

- `ArtifactProxy` (`wandb/integration/metaflow/metaflow.py`): Intercepts attribute assignment and access in Metaflow steps to automatically track inputs and outputs.
- `wandb_track` / `wandb_use` (`wandb/integration/metaflow/metaflow.py`): Inspects data types (Pandas DataFrames, PyTorch Modules, Scikit-Learn Estimators, file paths, and scalars) to log them as W&B Artifacts.

```mermaid
classDiagram
    class ArtifactProxy {
        +flow
        +inputs
        +outputs
        +params
        +__setattr__()
        +__getattr__()
    }
    class MetaflowIntegration {
        +wandb_track()
        +wandb_use()
        +_track_scalar()
        +_track_path()
        +_track_generic()
    }
```

Sources:
- [wandb/integration/metaflow/metaflow.py:41-149](wandb/integration/metaflow/metaflow.py:41-149)

---

# Page: Console and Terminal Output

# Console and Terminal Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_functional/console_capture/deadlocks.py](tests/system_tests/test_functional/console_capture/deadlocks.py)
- [tests/system_tests/test_functional/console_capture/infinite_loop.py](tests/system_tests/test_functional/console_capture/infinite_loop.py)
- [tests/system_tests/test_functional/console_capture/patch_stdout_and_stderr.py](tests/system_tests/test_functional/console_capture/patch_stdout_and_stderr.py)
- [tests/system_tests/test_functional/console_capture/patching_exception.py](tests/system_tests/test_functional/console_capture/patching_exception.py)
- [tests/system_tests/test_functional/console_capture/removes_callback_on_error.py](tests/system_tests/test_functional/console_capture/removes_callback_on_error.py)
- [tests/system_tests/test_functional/console_capture/test_console_capture.py](tests/system_tests/test_functional/console_capture/test_console_capture.py)
- [tests/system_tests/test_functional/console_capture/uncapturing.py](tests/system_tests/test_functional/console_capture/uncapturing.py)
- [tests/system_tests/test_functional/terminput/test_terminput.py](tests/system_tests/test_functional/terminput/test_terminput.py)
- [tests/system_tests/test_functional/wb_logging/last_resort.py](tests/system_tests/test_functional/wb_logging/last_resort.py)
- [tests/system_tests/test_functional/wb_logging/test_wb_logging_last_resort.py](tests/system_tests/test_functional/wb_logging/test_wb_logging_last_resort.py)
- [tests/unit_tests/test_lib/test_printer.py](tests/unit_tests/test_lib/test_printer.py)
- [tests/unit_tests/test_lib/test_printer_asyncio.py](tests/unit_tests/test_lib/test_printer_asyncio.py)
- [tests/unit_tests/test_lib/test_progress.py](tests/unit_tests/test_lib/test_progress.py)
- [tests/unit_tests/test_term.py](tests/unit_tests/test_term.py)
- [tests/unit_tests/test_wb_logging.py](tests/unit_tests/test_wb_logging.py)
- [wandb/errors/__init__.py](wandb/errors/__init__.py)
- [wandb/errors/errors.py](wandb/errors/errors.py)
- [wandb/errors/term.py](wandb/errors/term.py)
- [wandb/errors/warnings.py](wandb/errors/warnings.py)
- [wandb/sdk/lib/console_capture.py](wandb/sdk/lib/console_capture.py)
- [wandb/sdk/lib/filesystem.py](wandb/sdk/lib/filesystem.py)
- [wandb/sdk/lib/ipython.py](wandb/sdk/lib/ipython.py)
- [wandb/sdk/lib/printer.py](wandb/sdk/lib/printer.py)
- [wandb/sdk/lib/printer_asyncio.py](wandb/sdk/lib/printer_asyncio.py)
- [wandb/sdk/lib/progress.py](wandb/sdk/lib/progress.py)
- [wandb/sdk/lib/redirect.py](wandb/sdk/lib/redirect.py)
- [wandb/sdk/lib/wb_logging.py](wandb/sdk/lib/wb_logging.py)
- [wandb/sdk/wandb_require.py](wandb/sdk/wandb_require.py)

</details>



This page documents the console capture, redirection, printer/progress rendering, and terminal error reporting systems in the W&B Python SDK. These components handle standard output/error interception, cross-environment formatting (Terminal vs. Jupyter), animated progress indicators, and structured logging.

---

## 1. Terminal Error Reporting and Global Logging (`wandb/errors/term.py`)

The `wandb.errors.term` module provides low-level terminal interaction functions (`termlog`, `termwarn`, `termerror`, and `terminput`) [wandb/errors/term.py:1-10](). By default, messages are written to `sys.stderr` rather than `sys.stdout` to prevent interfering with data pipelines or stdout piping.

Global configuration for terminal output is managed via `termsetup()`:

```python
def termsetup(
    settings: wandb.Settings,
    logger: SupportsLeveledLogging | None,
) -> None:
    ...
```
[wandb/errors/term.py:81-98]()

- **Silent Mode (`settings.silent`)**: When enabled, terminal output is redirected to a fallback logger (`_logger`) instead of writing to stderr [wandb/errors/term.py:39-43]().
- **Visibility Toggles**: `_show_info`, `_show_warnings`, and `_show_errors` control whether specific severity tiers are rendered or swallowed [wandb/errors/term.py:45-52]().

Sources: [wandb/errors/term.py:1-98]()

---

## 2. Dynamic Text and Terminal Capabilities

To show updating progress blocks or active status messages without cluttering terminal history, the SDK uses the `dynamic_text()` context manager [wandb/errors/term.py:100-156](). 

### TTY and Capability Detection
`dynamic_text` verifies whether the output environment supports cursor movement and ANSI clearing commands:
- Checks if `sys.stderr` is a valid TTY using `_sys_stderr_isatty()` [wandb/errors/term.py:133-134](), [wandb/errors/term.py:158-163]().
- Verifies that the `TERM` environment variable is not set to `"dumb"` via `_is_term_dumb()` [wandb/errors/term.py:133-134](), [wandb/errors/term.py:194-201]().
- In Jupyter notebooks, dynamic text yields `None` (falling back to standard line printing or notebook widgets) because Jupyter supports colors and carriage returns (`\r`) but lacks direct cursor-up motions in standard streams [wandb/errors/term.py:130-132]().

```mermaid
graph TD
    A["dynamic_text()"] --> B{_silent or not _show_info?}
    B -- Yes --> C[Yield None]
    B -- No --> D{_sys_stderr_isatty() and not _is_term_dumb()?}
    D -- No --> C
    D -- Yes --> E["Instantiate DynamicBlock()"]
    E --> F["Acquire _dynamic_text_lock"]
    F --> G["Append to _dynamic_blocks"]
    G --> H[Yield block]
    H --> I[Finally: Rerender and Remove Block]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Dynamic text decision tree and context lifecycle.*

Sources: [wandb/errors/term.py:100-201]()

---

## 3. Printers and Multi-Environment Rendering (`wandb/sdk/lib/printer.py`)

The `printer` module abstracts formatting and display logic across different execution environments (Terminal vs. Jupyter) [wandb/sdk/lib/printer.py:1-10]() via the `Printer` abstract base class [wandb/sdk/lib/printer.py:105-155]().

### Printer Factory
`new_printer()` inspects the runtime environment and returns the appropriate implementation:
```python
def new_printer(settings: wandb.Settings | None = None) -> Printer:
    if not settings and (s := wandb_setup.singleton().settings_if_loaded):
        settings = s

    if ipython.in_jupyter():
        return _PrinterJupyter(settings=settings)
    else:
        return _PrinterTerm(settings=settings)
```
[wandb/sdk/lib/printer.py:88-103]()

### Key `Printer` Capabilities
- **Styling methods**: `code()`, `name()`, `link()`, `secondary_text()`, and `sparklines()` [wandb/sdk/lib/printer.py:192-233]().
- **Loading symbols**: Renders environment-aware animated spinners (e.g., Braille patterns `⢿⣻⣽⣾⣷⣯⣟⡿`) [wandb/sdk/lib/printer.py:43-48](), [wandb/sdk/lib/printer.py:229-233]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    API["new_printer()"] --> JCheck["ipython.in_jupyter()"]
    JCheck -- True --> Jupy["_PrinterJupyter"]
    JCheck -- False --> Term["_PrinterTerm"]
    
    Jupy -. implements .-> PClass["Printer (ABC)"]
    Term -. implements .-> PClass
    
    PClass --> Dyn["dynamic_text()"]
    PClass --> Disp["display()"]
    PClass --> Prog["progress_update()"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Printer class hierarchy and environment resolution.*

Sources: [wandb/sdk/lib/printer.py:1-233](), [wandb/sdk/lib/ipython.py:60-63]()

---

## 4. Progress Indicators and Operation Stats (`wandb/sdk/lib/progress.py`)

When runs finish or perform heavy operations, W&B displays active task stats fetched from the internal service process.

### Core Components
- **`ProgressPrinter`**: Manages rendering of `pb.OperationStats` objects either dynamically (via cursor updates) or statically (via line appends) [wandb/sdk/lib/progress.py:92-135]().
- **`loop_printing_operation_stats`**: An asynchronous polling loop that queries operation metrics via the IPC interface and updates the screen every 0.1 seconds [wandb/sdk/lib/progress.py:22-68]().

```python
async def loop_printing_operation_stats(
    progress: ProgressPrinter,
    interface: interface.InterfaceBase,
) -> None:
    ...
```
[wandb/sdk/lib/progress.py:22-39]()

Sources: [wandb/sdk/lib/progress.py:1-196]()

---

## 5. Console Capture (`wandb/sdk/lib/console_capture.py`)

To capture user script stdout and stderr for streaming to the W&B backend, `console_capture.py` patches the `.write()` methods of `sys.stdout` and `sys.stderr` upon import [wandb/sdk/lib/console_capture.py:1-24]().

### Patching Mechanics and Callbacks
- **`capture_stdout()` / `capture_stderr()`**: Registers a `_WriteCallback` function invoked after every write operation [wandb/sdk/lib/console_capture.py:110-150]().
- **Recursion Prevention (`_enter_callbacks`)**: To prevent infinite loops and deadlocks caused by callbacks printing messages or blocking on threads that print, `_enter_callbacks` utilizes thread-local state and re-entrancy locks (`_module_rlock`, `_is_caused_by_callback`) [wandb/sdk/lib/console_capture.py:82-89](), [wandb/sdk/lib/console_capture.py:205-220]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Write["sys.stdout.write(s)"] --> Patch["write_with_callbacks(s)"]
    Patch --> Orig["orig_write(s)"]
    Patch --> Stack["contextlib.ExitStack"]
    Stack --> Enter["_enter_callbacks(callbacks)"]
    Enter --> Check{Is writing or re-entrant?}
    Check -- Yes --> Empty[Return empty list]
    Check -- No --> Active[Return active callbacks list]
    Active --> Invoke[Invoke callback cb s, n]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: Console write interception and recursion guard flow.*

Sources: [wandb/sdk/lib/console_capture.py:1-223]()

---

## 6. Terminal Emulation and Redirection (`wandb/sdk/lib/redirect.py`)

The `redirect.py` module includes advanced terminal state tracking, ANSI escape sequence parsing, and virtual terminal buffering [wandb/sdk/lib/redirect.py:1-61]().

### Key Structures
- **`Char`**: Encapsulates a single character alongside its foreground color, background color, and style flags (bold, italics, underline, blink, strikethrough, reverse) [wandb/sdk/lib/redirect.py:106-166]().
- **`Cursor`**: Represents a 2D text cursor position (`x`, `y`) inheriting current character styles [wandb/sdk/lib/redirect.py:171-188]().
- **`TerminalEmulator`**: A Finite State Machine (FSM) emulating a terminal screen buffer, handling cursor movements (`cursor_up`, `cursor_down`, `carriage_return`, `linefeed`) over a 2D matrix of `Char` objects [wandb/sdk/lib/redirect.py:190-262]().

Sources: [wandb/sdk/lib/redirect.py:1-265]()

---

# Page: wandb-core Service

# wandb-core Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/runsync/wire.go](core/internal/runsync/wire.go)
- [core/internal/runsync/wire_gen.go](core/internal/runsync/wire_gen.go)
- [core/internal/stream/handler.go](core/internal/stream/handler.go)
- [core/internal/stream/handler_test.go](core/internal/stream/handler_test.go)
- [core/internal/stream/recordparser.go](core/internal/stream/recordparser.go)
- [core/internal/stream/sender.go](core/internal/stream/sender.go)
- [core/internal/stream/sender_test.go](core/internal/stream/sender_test.go)
- [core/internal/stream/stream.go](core/internal/stream/stream.go)
- [core/internal/stream/streaminject.go](core/internal/stream/streaminject.go)
- [core/internal/stream/wire_gen.go](core/internal/stream/wire_gen.go)

</details>



## Purpose and Scope

The `wandb-core` service is a Go-based background process responsible for performance-critical tasks during Weights & Biases runs, including asynchronous file uploads, system metrics collection, TensorBoard ingestion, and backend communication via GraphQL [core/internal/stream/stream.go:38-44](). It operates as an independent process from the Python SDK, communicating through Protocol Buffer messages over IPC [core/internal/stream/stream.go:40-44]().

As a parent page, this document provides a high-level architectural summary of the Go service components. For deep implementation details, refer to the individual child pages linked below.

Sources: [core/go.mod:1-42](), [core/internal/stream/stream.go:38-44]()

---

## Core Service Architecture & Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["User SDK Process"]
        Pipeline["Stream Pipeline"]
        Uploads["File Manager"]
        Metrics["System Metrics"]
    end

    subgraph "Code Entity Space"
        IPC["ipc.Server<br/>core/internal/ipc"]
        StreamStruct["stream.Stream<br/>core/internal/stream/stream.go"]
        HandlerStruct["stream.Handler<br/>core/internal/stream/handler.go"]
        SenderStruct["stream.Sender<br/>core/internal/stream/sender.go"]
        UploaderStruct["runfiles.Uploader<br/>core/internal/runfiles/uploader.go"]
        MonitorStruct["monitor.SystemMonitor<br/>core/internal/monitor"]
    end

    Client -->|"Protobuf"| IPC
    IPC --> StreamStruct
    StreamStruct --> HandlerStruct
    StreamStruct --> SenderStruct
    HandlerStruct --> MonitorStruct
    SenderStruct --> UploaderStruct
```

**Diagram: Bridging Natural Language Concepts to Code Entities**

Sources: [core/internal/stream/stream.go:44-94](), [core/internal/stream/handler.go:66-122](), [core/internal/stream/sender.go:72-160]()

---

## Sub-Topics and Child Pages

### 3.1 Service Architecture
The service architecture encompasses Go module dependencies, server and connection management, multi-cloud storage support (AWS, GCP, Azure), and the overall lifecycle of the `wandb-core` process. It initializes required transports and manages concurrency barriers between workers.

For details, see [Service Architecture](#3.1).

Sources: [core/go.mod:1-42](), [core/internal/stream/stream.go:100-155]()

---

### 3.2 File Management
The file management subsystem handles run file uploads through `runfiles.Uploader`, `savedFile`, `uploadBatcher`, and `filetransfer` backends. It applies upload policies (`NOW`, `LIVE`, `END`), deduplicates payloads, and interacts with cloud storage providers.

For details, see [File Management](#3.2).

Sources: [core/internal/runfiles/uploader.go:28-108](), [core/internal/runfiles/saved_file.go:17-75]()

---

### 3.3 Protocol Communication
Protocol communication relies on Protocol Buffer definitions (`wandb_internal.proto`, `wandb_server.proto`, telemetry) to define messages passed between the Python client and the Go service. `RecordParser` translates incoming raw records into structured work units.

For details, see [Protocol Communication](#3.3).

Sources: [core/internal/stream/recordparser.go:27-34]()

---

### 3.4 Stream Pipeline
The stream pipeline coordinates the flow of work using `stream.Stream`, `stream.Handler`, and `stream.Sender`. Incoming records pass through a non-blocking preprocessing `Handler` and are processed via blocking operations in the `Sender`, supported by transaction log persistence and flow control.

For details, see [Stream Pipeline](#3.4).

Sources: [core/internal/stream/stream.go:44-94](), [core/internal/stream/handler.go:66-122](), [core/internal/stream/sender.go:72-160]()

---

### 3.5 FileStream and Run State
`FileStream` manages collect and transmit loops to push run history, summary dictionaries, configuration trees, and console log streams back to the W&B backend service asynchronously.

For details, see [FileStream and Run State](#3.5).

Sources: [core/internal/stream/sender.go:98-101]()

---

### 3.6 System Metrics and Observability
The `monitor` package orchestrates system metric collection across host resources and accelerators (via xpu Rust GPU collectors), integrates core logging, and exposes an OpenTelemetry analytics proxy.

For details, see [System Metrics and Observability](#3.6).

Sources: [core/internal/monitor/monitor.go:1-50]()

---

### 3.7 TensorBoard Ingestion
TensorBoard event ingestion reads `tfevent` files via `tensorboard.TBHandler`, parses them, converts them into equivalent W&B metric values, and routes them through the emitter pipeline.

For details, see [TensorBoard Ingestion](#3.7).

Sources: [core/internal/tensorboard/tbhandler.go:1-50]()

---

### 3.8 Offline Sync and Run Reading
Offline sync functionality uses the beta sync CLI and `runsync` package to read persisted run data (using Parquet or LevelDB history readers) and replay or synchronize runs to the W&B cloud when connectivity is restored.

For details, see [Offline Sync and Run Reading](#3.8).

Sources: [core/internal/runsync/wire_gen.go:30-114]()

---

# Page: Service Architecture

# Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/graphql/query_viewer.graphql](core/api/graphql/query_viewer.graphql)
- [core/cmd/wandb-core/main.go](core/cmd/wandb-core/main.go)
- [core/go.mod](core/go.mod)
- [core/go.sum](core/go.sum)
- [core/internal/api/api.go](core/internal/api/api.go)
- [core/internal/api/api_test.go](core/internal/api/api_test.go)
- [core/internal/api/credentials.go](core/internal/api/credentials.go)
- [core/internal/api/credentials_test.go](core/internal/api/credentials_test.go)
- [core/internal/api/gql_client.go](core/internal/api/gql_client.go)
- [core/internal/api/send.go](core/internal/api/send.go)
- [core/internal/apitest/apitest.go](core/internal/apitest/apitest.go)
- [core/internal/httplayers/headers.go](core/internal/httplayers/headers.go)
- [core/internal/httplayers/headers_test.go](core/internal/httplayers/headers_test.go)
- [core/internal/httplayers/httplayers_test.go](core/internal/httplayers/httplayers_test.go)
- [core/internal/runhistoryreader/parquet/downloader.go](core/internal/runhistoryreader/parquet/downloader.go)
- [core/internal/stream/stream_init.go](core/internal/stream/stream_init.go)
- [core/internal/wbapi/authhandler.go](core/internal/wbapi/authhandler.go)
- [core/internal/wbapi/authhandler_test.go](core/internal/wbapi/authhandler_test.go)
- [core/internal/wbapi/readrunhistoryhandler.go](core/internal/wbapi/readrunhistoryhandler.go)
- [core/internal/wbapi/runfileshandler_test.go](core/internal/wbapi/runfileshandler_test.go)
- [core/internal/wbapi/wbapi.go](core/internal/wbapi/wbapi.go)
- [core/internal/wbapi/wbapi_test.go](core/internal/wbapi/wbapi_test.go)
- [core/pkg/server/connection.go](core/pkg/server/connection.go)
- [core/pkg/server/connection_authenticate_test.go](core/pkg/server/connection_authenticate_test.go)
- [core/pkg/server/server.go](core/pkg/server/server.go)
- [core/vendor/github.com/aws/aws-sdk-go-v2/internal/v4a/CHANGELOG.md](core/vendor/github.com/aws/aws-sdk-go-v2/internal/v4a/CHANGELOG.md)
- [core/vendor/github.com/aws/aws-sdk-go-v2/internal/v4a/go_module_metadata.go](core/vendor/github.com/aws/aws-sdk-go-v2/internal/v4a/go_module_metadata.go)
- [core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/checksum/CHANGELOG.md](core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/checksum/CHANGELOG.md)
- [core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/checksum/go_module_metadata.go](core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/checksum/go_module_metadata.go)
- [core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/s3shared/CHANGELOG.md](core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/s3shared/CHANGELOG.md)
- [core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/s3shared/go_module_metadata.go](core/vendor/github.com/aws/aws-sdk-go-v2/service/internal/s3shared/go_module_metadata.go)
- [core/vendor/github.com/aws/aws-sdk-go-v2/service/s3/CHANGELOG.md](core/vendor/github.com/aws/aws-sdk-go-v2/service/s3/CHANGELOG.md)
- [core/vendor/github.com/aws/aws-sdk-go-v2/service/s3/go_module_metadata.go](core/vendor/github.com/aws/aws-sdk-go-v2/service/s3/go_module_metadata.go)
- [core/vendor/google.golang.org/api/iamcredentials/v1/iamcredentials-api.json](core/vendor/google.golang.org/api/iamcredentials/v1/iamcredentials-api.json)
- [core/vendor/google.golang.org/api/iamcredentials/v1/iamcredentials-gen.go](core/vendor/google.golang.org/api/iamcredentials/v1/iamcredentials-gen.go)
- [core/vendor/google.golang.org/api/internal/creds.go](core/vendor/google.golang.org/api/internal/creds.go)
- [core/vendor/google.golang.org/api/internal/version.go](core/vendor/google.golang.org/api/internal/version.go)
- [core/vendor/google.golang.org/api/storage/v1/storage-api.json](core/vendor/google.golang.org/api/storage/v1/storage-api.json)
- [core/vendor/google.golang.org/api/storage/v1/storage-gen.go](core/vendor/google.golang.org/api/storage/v1/storage-gen.go)
- [core/vendor/modules.txt](core/vendor/modules.txt)
- [parquet-rust-wrapper/src/httpfile.rs](parquet-rust-wrapper/src/httpfile.rs)
- [parquet-rust-wrapper/tests/common/mod.rs](parquet-rust-wrapper/tests/common/mod.rs)
- [parquet-rust-wrapper/tests/httpfile_tests.rs](parquet-rust-wrapper/tests/httpfile_tests.rs)
- [tests/system_tests/test_api/conftest.py](tests/system_tests/test_api/conftest.py)

</details>



## Purpose and Scope

This document explains the architecture of the **`wandb-core` Go service**, which acts as a persistent background process handling performance-critical operations for the Weights & Biases SDK. The service manages client connections via Unix/TCP sockets, multi-cloud file uploads (AWS, GCP, Azure), system metrics collection, and API communication with the W&B backend.

---

## Go Module Dependencies & Ecosystem

The `wandb-core` service is built on Go (targeting Go 1.27.1 as specified in `core/go.mod:3`) and integrates specialized libraries for multi-cloud storage, terminal user interfaces, GraphQL communications, and system observability.

### Dependency Architecture and Cloud Storage Integration

```mermaid
graph TB
    subgraph "Core Service Entry [core/cmd/wandb-core/main.go]"
        Main["main()"]
        ServiceMain["serviceMain()"]
    end

    subgraph "Server & Connection Management [core/pkg/server/]"
        ServerStruct["server.Server<br/>core/pkg/server/server.go"]
        ConnectionStruct["server.Connection<br/>core/pkg/server/connection.go"]
        ServerServe["server.Server.Serve()<br/>core/pkg/server/server.go:155-207"]
    end

    subgraph "Cloud Storage Dependencies [core/go.mod]"
        AWSS3["github.com/aws/aws-sdk-go-v2/service/s3<br/>v1.113.4"]
        GCPStorage["cloud.google.com/go/storage<br/>v1.68.0"]
        AzureBlob["github.com/Azure/azure-sdk-for-go/sdk/storage/azblob<br/>v1.8.1"]
    end

    subgraph "API & Serialization [core/internal/]"
        WandbAPI["wbapi.WandbAPI<br/>core/internal/wbapi/wbapi.go"]
        Genqlient["github.com/Khan/genqlient<br/>v0.8.1"]
    end

    Main --> ServiceMain
    ServiceMain --> ServerStruct
    ServerStruct --> ServerServe
    ServerServe --> ConnectionStruct
    ConnectionStruct --> WandbAPI
    WandbAPI --> AWSS3
    WandbAPI --> GCPStorage
    WandbAPI --> AzureBlob
    WandbAPI --> Genqlient
```

**Sources:** [core/go.mod:1-57](), [core/cmd/wandb-core/main.go:60-208](), [core/pkg/server/server.go:27-93](), [core/pkg/server/connection.go:57-111](), [core/internal/wbapi/wbapi.go:31-51]()

The primary dependency groups defined in `core/go.mod` include:
- **Cloud SDKs**: `github.com/aws/aws-sdk-go-v2/service/s3` (v1.113.4) for AWS S3 [core/go.mod:17](), `cloud.google.com/go/storage` (v1.68.0) for Google Cloud Storage [core/go.mod:9](), and `github.com/Azure/azure-sdk-for-go/sdk/storage/azblob` (v1.8.1) for Azure Blob Storage [core/go.mod:12]().
- **API Clients**: `github.com/Khan/genqlient` (v0.8.1) for type-safe GraphQL interactions [core/go.mod:13](), and `github.com/hashicorp/go-retryablehttp` (v0.7.8) for HTTP retry handling [core/go.mod:26]().
- **System Monitoring**: `github.com/shirou/gopsutil/v4` (v4.26.8) for host and hardware metrics collection [core/go.mod:34]().

Sources: [core/go.mod:1-57]()

---

## Server Initialization and Lifecycle

The `wandb-core` binary starts in `core/cmd/wandb-core/main.go`, parsing command-line flags such as `--port-filename`, `--pid`, `--detached`, `--idle-timeout`, and `--log-level` [core/cmd/wandb-core/main.go:71-108](). It instantiates the top-level `server.Server` struct via `server.NewServer` [core/cmd/wandb-core/main.go:174-185]().

### Server and Connection Lifecycle Flow

```mermaid
graph TB
    subgraph "CLI Entry [core/cmd/wandb-core/main.go]"
        Main["main()"]
        ServiceMain["serviceMain()"]
    end

    subgraph "Server Lifecycle [core/pkg/server/server.go]"
        NewServer["server.NewServer()<br/>core/pkg/server/server.go:112-130"]
        ServerServe["server.Server.Serve()<br/>core/pkg/server/server.go:155"]
        AcceptConn["server.Server.acceptConnections()<br/>core/pkg/server/server.go:222"]
    end

    subgraph "Connection Management [core/pkg/server/connection.go]"
        NewConnection["server.NewConnection()<br/>core/pkg/server/connection.go:113-137"]
        ManageConn["server.Connection.ManageConnectionData()<br/>core/pkg/server/connection.go:144-176"]
        ProcessIncoming["server.Connection.processIncomingData()<br/>core/pkg/server/connection.go:149"]
        ProcessOutgoing["server.Connection.processOutgoingData()<br/>core/pkg/server/connection.go:151"]
    end

    Main --> ServiceMain
    ServiceMain --> NewServer
    NewServer --> ServerServe
    ServerServe --> AcceptConn
    AcceptConn --> NewConnection
    NewConnection --> ManageConn
    ManageConn --> ProcessIncoming
    ManageConn --> ProcessOutgoing
```

**Sources:** [core/cmd/wandb-core/main.go:60-208](), [core/pkg/server/server.go:112-238](), [core/pkg/server/connection.go:113-213]()

The `server.Server` struct manages network listeners, idle timeouts for detached execution, and active client connections [core/pkg/server/server.go:27-93](). When `Serve()` is called, it configures Unix or TCP sockets via `listeners.Config.MakeListeners()`, writes the active port to disk, and accepts incoming connections concurrently [core/pkg/server/server.go:155-188]().

Sources: [core/cmd/wandb-core/main.go:174-208](), [core/pkg/server/server.go:112-188]()

---

## Connection Handling

Every client session is represented by a `server.Connection` instance created by `server.NewConnection` [core/pkg/server/connection.go:57-137](). The connection reads incoming framed protobuf messages and writes responses over the underlying `net.Conn` [core/pkg/server/connection.go:73-111]().

### Connection Message Processing Loop

```mermaid
graph TB
    subgraph "Network Socket"
        NetConn["net.Conn<br/>core/pkg/server/connection.go:75"]
    end

    subgraph "Connection Controller [core/pkg/server/connection.go]"
        ManageData["ManageConnectionData()<br/>core/pkg/server/connection.go:144"]
        InComing["processIncomingData()<br/>core/pkg/server/connection.go:149"]
        HandleReq["handleIncomingRequests()<br/>core/pkg/server/connection.go:150"]
        OutGoing["processOutgoingData()<br/>core/pkg/server/connection.go:151"]
    end

    subgraph "API Manager [core/internal/wbapi/wbapi.go]"
        WandbAPI["wbapi.WandbAPI<br/>core/internal/wbapi/wbapi.go:31"]
        HandleRequest["HandleRequest()<br/>core/pkg/server/connection.go:135"]
    end

    NetConn --> InComing
    InComing --> HandleReq
    HandleReq --> WandbAPI
    WandbAPI --> HandleRequest
    HandleRequest --> OutGoing
    OutGoing --> NetConn
```

**Sources:** [core/pkg/server/connection.go:73-176](), [core/internal/wbapi/wbapi.go:31-130]()

Inside `ManageConnectionData`, three primary goroutines are spawned using a `sync.WaitGroup`:
1. `processIncomingData`: Reads binary frames from `net.Conn` and decodes incoming requests [core/pkg/server/connection.go:149]().
2. `handleIncomingRequests`: Dispatches requests to appropriate handlers [core/pkg/server/connection.go:150]().
3. `processOutgoingData`: Marshals responses to Protocol Buffers and writes them back through a length-prefixed binary header to the socket [core/pkg/server/connection.go:151,201-213]().

Sources: [core/pkg/server/connection.go:144-213]()

---

## Multi-Cloud Support (AWS, GCP, Azure)

The service provides unified storage and API client integration across major cloud providers for artifact and file transfer workflows. 

- **AWS S3**: Managed via `github.com/aws/aws-sdk-go-v2/service/s3` [core/go.mod:17](), supporting multipart uploads, checksum validation, and IAM/STS credential chaining.
- **Google Cloud Storage**: Managed via `cloud.google.com/go/storage` [core/go.mod:9](), supporting resumable uploads and Application Default Credentials (ADC).
- **Azure Blob Storage**: Managed via `github.com/Azure/azure-sdk-for-go/sdk/storage/azblob` [core/go.mod:12](), supporting block blobs and Azure identity providers (`azidentity`) [core/go.mod:11]().

Sources: [core/go.mod:9-17]()

---

## API Management and Routing (`WandbAPI`)

API requests originating from clients are processed by `wbapi.WandbAPI` [core/internal/wbapi/wbapi.go:31-51](). Initialized via `wbapi.New`, it constructs credential providers, OpenTelemetry telemetry proxies, GraphQL clients, and file transfer managers [core/internal/wbapi/wbapi.go:54-130]().

### Request Dispatch Flow in `WandbAPI`

```mermaid
graph TB
    subgraph "Connection Handler"
        IncomingReq["ServerRequest / ApiRequest"]
    end

    subgraph "WandbAPI Manager [core/internal/wbapi/wbapi.go]"
        NewManager["wbapi.New()<br/>core/internal/wbapi/wbapi.go:54"]
        HandleReq["WandbAPI.HandleRequest()<br/>core/internal/wbapi/wbapi.go:178"]
    end

    subgraph "Specialized Handlers [core/internal/wbapi/]"
        AuthH["AuthHandler"]
        FileTransferH["FileTransferHandler"]
        GraphQLH["GraphQLHandler"]
        RunH["RunHandler"]
    end

    IncomingReq --> HandleReq
    HandleReq --> AuthH
    HandleReq --> FileTransferH
    HandleReq --> GraphQLH
    HandleReq --> RunH
```

**Sources:** [core/internal/wbapi/wbapi.go:54-208]()

`HandleRequest` enforces concurrency control via a buffered semaphore channel (`maxConcurrency = 10`) and routes incoming `spb.ApiRequest` payload types to dedicated handlers such as `AuthHandler`, `FileTransferHandler`, `GraphQLHandler`, and `RunHandler` [core/internal/wbapi/wbapi.go:25-51,178-208]().

Sources: [core/internal/wbapi/wbapi.go:24-208]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/graphql/query_artifact_files_by_manifest_entries.graphql](core/api/graphql/query_artifact_files_by_manifest_entries.graphql)
- [core/internal/filetransfer/file_transfer_azure.go](core/internal/filetransfer/file_transfer_azure.go)
- [core/internal/filetransfer/file_transfer_azure_test.go](core/internal/filetransfer/file_transfer_azure_test.go)
- [core/internal/filetransfer/file_transfer_default.go](core/internal/filetransfer/file_transfer_default.go)
- [core/internal/filetransfer/file_transfer_default_test.go](core/internal/filetransfer/file_transfer_default_test.go)
- [core/internal/filetransfer/file_transfer_gcs.go](core/internal/filetransfer/file_transfer_gcs.go)
- [core/internal/filetransfer/file_transfer_gcs_test.go](core/internal/filetransfer/file_transfer_gcs_test.go)
- [core/internal/filetransfer/file_transfer_manager.go](core/internal/filetransfer/file_transfer_manager.go)
- [core/internal/filetransfer/file_transfer_s3.go](core/internal/filetransfer/file_transfer_s3.go)
- [core/internal/filetransfer/file_transfers.go](core/internal/filetransfer/file_transfers.go)
- [core/internal/filetransfer/task_default.go](core/internal/filetransfer/task_default.go)
- [core/internal/filetransfer/task_default_test.go](core/internal/filetransfer/task_default_test.go)
- [core/internal/filetransfer/task_ref_art.go](core/internal/filetransfer/task_ref_art.go)
- [core/internal/filetransfer/tasks.go](core/internal/filetransfer/tasks.go)
- [core/internal/filetransfertest/filetransfertest.go](core/internal/filetransfertest/filetransfertest.go)
- [core/internal/runfiles/runfiles.go](core/internal/runfiles/runfiles.go)
- [core/internal/runfiles/runfiles_test.go](core/internal/runfiles/runfiles_test.go)
- [core/internal/runfiles/saved_file.go](core/internal/runfiles/saved_file.go)
- [core/internal/runfiles/upload_batcher.go](core/internal/runfiles/upload_batcher.go)
- [core/internal/runfiles/uploader.go](core/internal/runfiles/uploader.go)
- [core/internal/runfilestest/runfilestest.go](core/internal/runfilestest/runfilestest.go)
- [core/pkg/artifacts/downloader.go](core/pkg/artifacts/downloader.go)
- [core/pkg/artifacts/downloader_test.go](core/pkg/artifacts/downloader_test.go)

</details>



This document provides technical documentation for the file management system within the `wandb-core` Go service (`core/internal/runfiles` and `core/internal/filetransfer`). It covers the `Uploader` implementation, `savedFile` state management, `uploadBatcher` batching logic, and the `filetransfer` backends used to orchestrate run file uploads to cloud storage.

## Core Architecture

The file management system coordinates asynchronous and batched file uploads for a run's files directory. It integrates incoming file save requests from the client SDK via protocol buffers, batches operations to reduce GraphQL traffic, resolves signed upload URLs, and dispatches individual transfers through a concurrency-controlled manager.

### Key Components and Code Mapping

```mermaid
classDiagram
    class Uploader {
        <<interface>>
        +Process(FilesRecord)
        +UploadNow(path, category)
        +UploadAtEnd(path, category)
        +UploadRemaining()
        +Finish()
    }

    class uploader {
        -extraWork runwork.ExtraWork
        -fs filestream.FileStream
        -ftm filetransfer.FileTransferManager
        -graphQL graphql.Client
        -logger observability.CoreLogger
        -operations wboperation.WandbOperations
        -runHandle runhandle.RunHandle
        -settings settings.Settings
        -uploadBatcher uploadBatcher
        -knownFiles map
        -uploadAtEnd map
        -isFinished bool
        -uploadWG sync.WaitGroup
        -stateMu sync.Mutex
        -watcher watcher.Watcher
        +Process(record)
        +UploadNow(path, category)
        +UploadAtEnd(path, category)
        +UploadRemaining()
        +Finish()
    }

    class savedFile {
        -fs filestream.FileStream
        -ftm filetransfer.FileTransferManager
        -realPath string
        -runPath RelativePath
        -category RunFileKind
        -wg sync.WaitGroup
        -isFinished bool
        -isUploading bool
        -reuploadScheduled bool
        -lastUploadedB64MD5 string
        +Upload(url, headers)
        +SetCategory(category)
        +Finish()
    }

    class uploadBatcher {
        -mu sync.Mutex
        -uploadMu sync.Mutex
        -done chan struct{}
        -addWG sync.WaitGroup
        -runPaths map
        -isQueued bool
        -delay time.Duration
        -upload func([]paths.RelativePath)
        +Add(runPaths)
        +Close()
        +Wait()
    }

    class FileTransferManager {
        <<interface>>
        +AddTask(task)
        +Close()
    }

    Uploader <|-- uploader
    uploader *-- savedFile : manages
    uploader *-- uploadBatcher : uses
    uploader --> FileTransferManager : uses
```

Sources: [core/internal/runfiles/runfiles.go:31-74](), [core/internal/runfiles/uploader.go:30-60](), [core/internal/runfiles/saved_file.go:19-58](), [core/internal/runfiles/upload_batcher.go:11-34](), [core/internal/filetransfer/file_transfer_manager.go:18-24]()

## File Upload Policies

The `uploader` inspects `spb.FilesRecord` items (`core/pkg/service_go_proto`) and applies one of three upload policies defined by `spb.FilesItem_PolicyType`:

| Policy | Enum Value | Behavior |
|--------|------------|----------|
| **NOW** | `spb.FilesItem_NOW` | Adds the file to the current or next immediate upload batch [core/internal/runfiles/uploader.go:145-147](). |
| **LIVE** | `spb.FilesItem_LIVE` | Uploads immediately, registers the file for end-of-run upload, and establishes a filesystem watcher via `watcher.Watcher` to trigger batch re-uploads on modification [core/internal/runfiles/uploader.go:149-165](). |
| **END** | `spb.FilesItem_END` | Stores the file path in `uploadAtEnd` to be uploaded only when `UploadRemaining()` is invoked at run termination [core/internal/runfiles/uploader.go:167-169](). |

```mermaid
flowchart TD
    A["uploader.Process(record)"] --> B{"FilesItem_PolicyType"}
    B -->|"NOW"| C["Add to nowFiles"]
    B -->|"LIVE"| D["Add to nowFiles & uploadAtEnd<br>watcher.Watch()"]
    B -->|"END"| E["Add to uploadAtEnd"]
    
    C --> F["uploadBatcher.Add(nowFiles)"]
    D --> F
    D --> G["watcher callback triggers<br>uploadBatcher.Add()"]
    E --> H["UploadRemaining() at Finish"]
    
    F --> I["graphql.CreateRunFiles"]
    G --> F
```

Sources: [core/internal/runfiles/uploader.go:111-173](), [core/internal/runfiles/runfiles_test.go:135-171]()

## Upload Batching and Scheduling

To avoid saturating the W&B backend with individual requests when many files are created simultaneously, `uploadBatcher` collects and coalesces file paths over a configurable `batchDelay` duration [core/internal/runfiles/uploader.go:103-106]().

### Batcher Data Flow

```mermaid
sequenceDiagram
    participant U as uploader
    participant UB as uploadBatcher
    participant GQL as GraphQL Client
    participant FTM as FileTransferManager

    U->>UB: Add(runPaths)
    alt delay == 0
        UB->>U: upload(runPaths) immediately
    else delay > 0
        UB->>UB: Accumulate in runPaths map
        Note over UB: If not queued, start timer goroutine
        UB->>UB: time.After(delay)
        UB->>UB: uploadBatch()
    end
    UB->>U: upload(runPaths)
    U->>GQL: CreateRunFiles()
    GQL-->>U: Presigned URLs & headers
    U->>FTM: AddTask(DefaultUploadTask)
```

The `uploadBatcher` relies on two mutexes (`mu` for map mutation, `uploadMu` for serializing batch execution) and an `addWG` wait group to track pending batch timers [core/internal/runfiles/upload_batcher.go:11-34]().

Sources: [core/internal/runfiles/upload_batcher.go:10-114](), [core/internal/runfiles/uploader.go:103-108]()

## Intelligent Reupload Management and `savedFile`

Each tracked file path corresponds to a `savedFile` instance managed by the `uploader`. The `savedFile` struct handles deduplication, content hashing, and request serialization.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> CheckingHash: Upload(url, headers)
    CheckingHash --> SkipUpload: Hash matches lastUploadedB64MD5
    CheckingHash --> Uploading: Hash differs (ComputeFileB64MD5)
    
    Uploading --> Idle: onFinishUpload() success/fail
    Uploading --> QueuedReupload: Upload() called while isUploading=true
    
    QueuedReupload --> CheckingHash: maybeReupload() triggers next upload
    SkipUpload --> Idle: reuploadScheduled=false
    SkipUpload --> CheckingHash: reuploadScheduled=true
```

1. **Content Hashing**: Before executing an upload, `savedFile.checkContentB64MD5()` computes the base64-encoded MD5 checksum via `hashencode.ComputeFileB64MD5()` [core/internal/runfiles/saved_file.go:155-165]().
2. **Deduplication**: If the checksum matches `lastUploadedB64MD5`, the upload request is skipped to conserve bandwidth [core/internal/runfiles/saved_file.go:121-126]().
3. **In-Flight Serialization**: If an upload is already in progress (`isUploading == true`), subsequent requests set `reuploadScheduled = true` and store the latest URL/headers [core/internal/runfiles/saved_file.go:104-109]().

Sources: [core/internal/runfiles/saved_file.go:19-198](), [core/internal/hashencode/`]()

## File Transfer Backends and `FileTransferManager`

Once the `uploader` obtains presigned URLs via the `CreateRunFiles` GraphQL mutation, it delegates the actual data transport to `filetransfer.FileTransferManager` [core/internal/filetransfer/file_transfer_manager.go:18-24]().

### File Transfer Architecture

```mermaid
classDiagram
    class FileTransferManager {
        <<interface>>
        +AddTask(task Task)
        +Close()
    }

    class fileTransferManager {
        -mu sync.Mutex
        -isClosed bool
        -fileTransfers *FileTransfers
        -fileTransferStats FileTransferStats
        -semaphore chan struct{}
        -logger observability.CoreLogger
        -wg sync.WaitGroup
        +AddTask(task)
        +Close()
        -transfer(task)
    }

    class FileTransfers {
        +Default FileTransfer
        +GCS ArtifactFileTransfer
        +S3 ArtifactFileTransfer
        +Azure ArtifactFileTransfer
    }

    class DefaultFileTransfer {
        +Upload(task *DefaultUploadTask)
        +Download(task *DefaultDownloadTask)
    }

    FileTransferManager <|-- fileTransferManager
    fileTransferManager --> FileTransfers : uses
    FileTransfers --> DefaultFileTransfer : Default field
```

- **Concurrency Limiting**: `fileTransferManager` uses a buffered channel semaphore (`DefaultConcurrencyLimit = 128`) to restrict concurrent HTTP upload/download tasks [core/internal/filetransfer/file_transfer_manager.go:13-60]().
- **Default Upload Execution**: `DefaultFileTransfer.Upload` opens the file on disk, prepares an `http.MethodPut` request via `retryablehttp`, applies custom headers, and executes the transfer against the presigned URL [core/internal/filetransfer/file_transfer_default.go:46-98]().

Sources: [core/internal/filetransfer/file_transfer_manager.go:18-115](), [core/internal/filetransfer/file_transfer_default.go:19-98](), [core/internal/filetransfer/file_transfers.go:27-62]()

## Lifecycle Management and Offline Support

### Offline Mode Handling
When `settings.IsOffline()` is active, `uploader` skips executing GraphQL mutation calls and cloud transfers, logging or retaining state locally without network interaction [core/internal/runfiles/uploader.go:289-292]().

### Run Completion Synchronization
When a run terminates, `Finish()` coordinates graceful draining:
1. `uploadBatcher.Close()` and `Wait()` ensure pending batch timers are flushed [core/internal/runfiles/uploader.go:240-241]().
2. `uploadWG.Wait()` blocks until all `CreateRunFiles` GraphQL calls have scheduled their respective file transfers [core/internal/runfiles/uploader.go:244]().
3. Iterating over `knownFiles`, `file.Finish()` blocks until all background `DefaultUploadTask` executions complete in the `FileTransferManager` [core/internal/runfiles/uploader.go:247-253]().

Sources: [core/internal/runfiles/uploader.go:229-253](), [core/internal/runfiles/saved_file.go:200-207]()

---

# Page: Protocol Communication

# Protocol Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pkg/service_go_proto/wandb_api.pb.go](core/pkg/service_go_proto/wandb_api.pb.go)
- [core/pkg/service_go_proto/wandb_internal.pb.go](core/pkg/service_go_proto/wandb_internal.pb.go)
- [core/pkg/service_go_proto/wandb_server.pb.go](core/pkg/service_go_proto/wandb_server.pb.go)
- [core/pkg/service_go_proto/wandb_telemetry.pb.go](core/pkg/service_go_proto/wandb_telemetry.pb.go)
- [wandb/proto/generate-proto.sh](wandb/proto/generate-proto.sh)
- [wandb/proto/v5/wandb_api_pb2.py](wandb/proto/v5/wandb_api_pb2.py)
- [wandb/proto/v5/wandb_api_pb2.pyi](wandb/proto/v5/wandb_api_pb2.pyi)
- [wandb/proto/v5/wandb_internal_pb2.py](wandb/proto/v5/wandb_internal_pb2.py)
- [wandb/proto/v5/wandb_internal_pb2.pyi](wandb/proto/v5/wandb_internal_pb2.pyi)
- [wandb/proto/v5/wandb_server_pb2.py](wandb/proto/v5/wandb_server_pb2.py)
- [wandb/proto/v5/wandb_server_pb2.pyi](wandb/proto/v5/wandb_server_pb2.pyi)
- [wandb/proto/v5/wandb_telemetry_pb2.py](wandb/proto/v5/wandb_telemetry_pb2.py)
- [wandb/proto/v5/wandb_telemetry_pb2.pyi](wandb/proto/v5/wandb_telemetry_pb2.pyi)
- [wandb/proto/v6/wandb_api_pb2.py](wandb/proto/v6/wandb_api_pb2.py)
- [wandb/proto/v6/wandb_api_pb2.pyi](wandb/proto/v6/wandb_api_pb2.pyi)
- [wandb/proto/v6/wandb_internal_pb2.py](wandb/proto/v6/wandb_internal_pb2.py)
- [wandb/proto/v6/wandb_internal_pb2.pyi](wandb/proto/v6/wandb_internal_pb2.pyi)
- [wandb/proto/v6/wandb_server_pb2.py](wandb/proto/v6/wandb_server_pb2.py)
- [wandb/proto/v6/wandb_server_pb2.pyi](wandb/proto/v6/wandb_server_pb2.pyi)
- [wandb/proto/v6/wandb_telemetry_pb2.py](wandb/proto/v6/wandb_telemetry_pb2.py)
- [wandb/proto/v6/wandb_telemetry_pb2.pyi](wandb/proto/v6/wandb_telemetry_pb2.pyi)
- [wandb/proto/v7/wandb_api_pb2.py](wandb/proto/v7/wandb_api_pb2.py)
- [wandb/proto/v7/wandb_api_pb2.pyi](wandb/proto/v7/wandb_api_pb2.pyi)
- [wandb/proto/v7/wandb_internal_pb2.py](wandb/proto/v7/wandb_internal_pb2.py)
- [wandb/proto/v7/wandb_internal_pb2.pyi](wandb/proto/v7/wandb_internal_pb2.pyi)
- [wandb/proto/v7/wandb_server_pb2.py](wandb/proto/v7/wandb_server_pb2.py)
- [wandb/proto/v7/wandb_server_pb2.pyi](wandb/proto/v7/wandb_server_pb2.pyi)
- [wandb/proto/v7/wandb_telemetry_pb2.py](wandb/proto/v7/wandb_telemetry_pb2.py)
- [wandb/proto/v7/wandb_telemetry_pb2.pyi](wandb/proto/v7/wandb_telemetry_pb2.pyi)
- [wandb/proto/wandb_api.proto](wandb/proto/wandb_api.proto)
- [wandb/proto/wandb_internal.proto](wandb/proto/wandb_internal.proto)
- [wandb/proto/wandb_internal_pb2.py](wandb/proto/wandb_internal_pb2.py)
- [wandb/proto/wandb_server.proto](wandb/proto/wandb_server.proto)
- [wandb/proto/wandb_server_pb2.py](wandb/proto/wandb_server_pb2.py)
- [wandb/proto/wandb_telemetry.proto](wandb/proto/wandb_telemetry.proto)
- [wandb/proto/wandb_telemetry_pb2.py](wandb/proto/wandb_telemetry_pb2.py)
- [xpu/src/wandb_internal.rs](xpu/src/wandb_internal.rs)

</details>



## Purpose and Scope

This document describes the Protocol Buffer-based communication system that enables inter-process communication (IPC) between the W&B Python SDK and the `wandb-core` Go service, as well as backend server interactions. The protocol defines message schemas for all run-related operations including logging metrics, saving files, tracking artifacts, server features, and system telemetry.

For information about the internal message handling within the Python SDK, see [Internal Communication](#6). For details on how the Go service processes uploaded files, see [File Management](#3.2).

---

## Protocol Buffer Schema

The communication protocol is defined primarily across three schema files in `wandb/proto/`: `wandb_internal.proto`, `wandb_server.proto`, and `wandb_telemetry.proto`. These schemas are code-generated for Python (`wandb/proto/wandb_internal_pb2.py`), Go (`core/pkg/service_go_proto/wandb_internal.pb.go`), and Rust (`xpu/src/wandb_internal.rs`).

### Core Message Types

The protocol defines four primary message categories in `wandb/proto/wandb_internal.proto:35-101`:

| Message Type | Purpose | Persistence | Direction |
|--------------|---------|-------------|-----------|
| `Record` | Persistent run data | Written to transaction log | Python → Go |
| `Result` | Responses to Record requests | Not persisted | Go → Python |
| `Request` | Transient control operations | Not persisted | Python ↔ Go |
| `Response` | Responses to Request messages | Not persisted | Go → Python |

#### Natural Language to Code Entity Space: Message Routing and Code Mapping

```mermaid
graph TB
    subgraph NaturalLanguage["Concept Space"]
        RunLog["Run Transaction Log"]
        ControlMeta["Request/Response Routing"]
    end

    subgraph CodeEntity["Code Entity Space"]
        ProtoFile["wandb/proto/wandb_internal.proto"]
        RecordMsg["Record message<br/>[wandb/proto/wandb_internal.proto:35-70]()"]
        ControlMsg["Control message<br/>[wandb/proto/wandb_internal.proto:72-82]()"]
        PyModule["wandb/proto/wandb_internal_pb2.py"]
        GoModule["core/pkg/service_go_proto/wandb_internal.pb.go"]
    end

    RunLog --> ProtoFile
    ControlMeta --> ProtoFile
    ProtoFile --> RecordMsg
    ProtoFile --> ControlMsg
    RecordMsg --> PyModule
    RecordMsg --> GoModule
```

**Diagram: Mapping Protocol Concepts to Code Entities**

Sources: [wandb/proto/wandb_internal.proto:35-82](), [wandb/proto/wandb_internal_pb2.py:1-16](), [core/pkg/service_go_proto/wandb_internal.pb.go:1-50]()

#### Record Message Structure

The `Record` message [wandb/proto/wandb_internal.proto:35-70]() uses protobuf's `oneof` construct to encapsulate exactly one record payload. High-frequency record types (such as `HistoryRecord` and `SummaryRecord`) are assigned lower field numbers for wire efficiency.

Sources: [wandb/proto/wandb_internal.proto:35-70]()

#### Control Metadata

Every `Record` and `Result` includes a `Control` message [wandb/proto/wandb_internal.proto:72-82]() carrying IPC routing and execution instructions:

```protobuf
message Control {
  bool req_resp = 1;         // record is expecting a result
  bool local = 2;            // should not be persisted or synchronized
  string relay_id = 3;       // used by service transport to identify correct stream
  string mailbox_slot = 4;   // mailbox slot
  bool flow_control = 6;     // message should be passed to flow control
  int64 end_offset = 7;      // end of message offset of this written message
  string connection_id = 8;  // connection id
}
```

Sources: [wandb/proto/wandb_internal.proto:72-82]()

---

## Telemetry and Server Features (`wandb_telemetry.proto` & `wandb_server.proto`)

### TelemetryRecord

The `TelemetryRecord` message defined in `wandb/proto/wandb_telemetry.proto:12-27` tracks client-side environment metadata, library imports, and used features:

```protobuf
message TelemetryRecord {
  Imports imports_init = 1;
  Imports imports_finish = 2;
  Feature feature = 3;
  string python_version = 4;
  string cli_version = 5;
  string huggingface_version = 6;
  Env env = 8;
  Labels label = 9;
  Deprecated deprecated = 10;
  string core_version = 12;
  string platform = 13;
  _RecordInfo _info = 200;
}
```

The `Feature` message [wandb/proto/wandb_telemetry.proto:135-191]() tracks specific feature flags (such as `watch`, `finish`, `launch`, `tensorboard_sync`), while `Imports` tracks major framework integrations (`torch`, `tensorflow`, `transformers`, etc.).

Sources: [wandb/proto/wandb_telemetry.proto:12-27](), [wandb/proto/wandb_telemetry.proto:135-191]()

### Server Features and Capabilities

Server feature negotiation is handled via the `ServerFeature` enum in `wandb/proto/wandb_internal.proto:14-111` (and mirrored in Go code `core/pkg/service_go_proto/wandb_internal.pb.go:30-111`), allowing the client and backend to agree on supported capabilities like `LARGE_FILENAMES`, `FILESTREAM_GZIP`, `ARTIFACT_TAGS`, and `SWEEPS_LOCAL_SCHEDULER`.

#### Natural Language to Code Entity Space: Telemetry and Server Capabilities

```mermaid
graph TB
    subgraph NaturalLanguage["System Feature Space"]
        ClientTelemetry["Client Telemetry & Imports"]
        ServerCaps["Server Feature Negotiation"]
    end

    subgraph CodeEntity["Code Entity Space"]
        TelemetryProto["wandb/proto/wandb_telemetry.proto"]
        TelemetryRec["TelemetryRecord<br/>[wandb/proto/wandb_telemetry.proto:12-27]()"]
        FeatureMsg["Feature<br/>[wandb/proto/wandb_telemetry.proto:135-191]()"]
        ServerFeatureEnum["ServerFeature<br/>[core/pkg/service_go_proto/wandb_internal.pb.go:30-111]()"]
    end

    ClientTelemetry --> TelemetryProto
    TelemetryProto --> TelemetryRec
    TelemetryRec --> FeatureMsg
    ServerCaps --> ServerFeatureEnum
```

**Diagram: Telemetry and Server Feature Code Entities**

Sources: [wandb/proto/wandb_telemetry.proto:12-191](), [core/pkg/service_go_proto/wandb_internal.pb.go:30-111]()

---

## Multi-Language Code Generation

The protocol supports Python, Go, and Rust through dedicated generation scripts and code structures:

### Python Protobuf Dispatch

Python supports multiple major protobuf runtime versions (5, 6, and 7) via a dynamic import dispatcher (`wandb/proto/wandb_internal_pb2.py:1-17`):

```python
protobuf_version = google.protobuf.__version__[0]

if protobuf_version == "5":
    from wandb.proto.v5.wandb_internal_pb2 import *
elif protobuf_version == "6":
    from wandb.proto.v6.wandb_internal_pb2 import *
elif protobuf_version == "7":
    from wandb.proto.v7.wandb_internal_pb2 import *
```

Sources: [wandb/proto/wandb_internal_pb2.py:1-16]()

### Go and Rust Bindings

- **Go Service**: Uses generated code under `core/pkg/service_go_proto/wandb_internal.pb.go` generated from `option go_package = "core/pkg/service_go_proto";` [wandb/proto/wandb_internal.proto:11]().
- **Rust GPU Component (`xpu`)**: Uses `prost`-generated structs from `xpu/src/wandb_internal.rs:1-50` to serialize stats messages.

Sources: [wandb/proto/wandb_internal.proto:11](), [core/pkg/service_go_proto/wandb_internal.pb.go:1-30](), [xpu/src/wandb_internal.rs:1-50]()

---

## Python Interface Layer & IPC Serialization

The Python SDK serializes SDK operations into `Record` messages using `InterfaceShared` [wandb/sdk/interface/interface_shared.py:19-26]() and `InterfaceQueue`. 

```mermaid
graph LR
    User["User Code"] --> Interface["InterfaceShared"]
    Interface --> MakeHistory["_make_history()"]
    MakeHistory --> Record["Record (Protobuf)"]
    Record --> Queue["record_q (Queue)"]
```

**Diagram: Python Serialization Pipeline**

Sources: [wandb/sdk/interface/interface_shared.py:19-50]()

---

## Request-Response Pattern

Requests requiring synchronous replies use `mailbox_slot` correlation IDs over the unidirectional transport queue [wandb/proto/wandb_internal.proto:72-82]().

Sources: [wandb/proto/wandb_internal.proto:72-82]()

---

## Summary

The Protocol Communication system establishes robust boundaries via Protocol Buffers (`wandb_internal.proto`, `wandb_telemetry.proto`, `wandb_server.proto`), supporting multi-version Python runtimes, Go microservices, and Rust system metric components.

---

# Page: Stream Pipeline

# 3.4 Stream Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/livestore.go](core/internal/leet/livestore.go)
- [core/internal/leet/livestore_test.go](core/internal/leet/livestore_test.go)
- [core/internal/runhandle/runhandle.go](core/internal/runhandle/runhandle.go)
- [core/internal/runhandle/runhandle_test.go](core/internal/runhandle/runhandle_test.go)
- [core/internal/runhandle/stopwatch.go](core/internal/runhandle/stopwatch.go)
- [core/internal/runhandle/stopwatch_test.go](core/internal/runhandle/stopwatch_test.go)
- [core/internal/runsync/errors.go](core/internal/runsync/errors.go)
- [core/internal/runsync/errors_test.go](core/internal/runsync/errors_test.go)
- [core/internal/runsync/wire.go](core/internal/runsync/wire.go)
- [core/internal/runsync/wire_gen.go](core/internal/runsync/wire_gen.go)
- [core/internal/runupserter/runupdatework.go](core/internal/runupserter/runupdatework.go)
- [core/internal/runwork/runwork.go](core/internal/runwork/runwork.go)
- [core/internal/runwork/runwork_test.go](core/internal/runwork/runwork_test.go)
- [core/internal/runwork/work.go](core/internal/runwork/work.go)
- [core/internal/runwork/workrecord.go](core/internal/runwork/workrecord.go)
- [core/internal/runwork/workrecord_test.go](core/internal/runwork/workrecord_test.go)
- [core/internal/runworktest/noopwork.go](core/internal/runworktest/noopwork.go)
- [core/internal/runworktest/runworktest.go](core/internal/runworktest/runworktest.go)
- [core/internal/stream/flowcontrol.go](core/internal/stream/flowcontrol.go)
- [core/internal/stream/flowcontrol_test.go](core/internal/stream/flowcontrol_test.go)
- [core/internal/stream/flowcontrolbuffer.go](core/internal/stream/flowcontrolbuffer.go)
- [core/internal/stream/flowcontrolbuffer_test.go](core/internal/stream/flowcontrolbuffer_test.go)
- [core/internal/stream/handler.go](core/internal/stream/handler.go)
- [core/internal/stream/handler_test.go](core/internal/stream/handler_test.go)
- [core/internal/stream/recordparser.go](core/internal/stream/recordparser.go)
- [core/internal/stream/runexitwork.go](core/internal/stream/runexitwork.go)
- [core/internal/stream/sender.go](core/internal/stream/sender.go)
- [core/internal/stream/sender_test.go](core/internal/stream/sender_test.go)
- [core/internal/stream/stream.go](core/internal/stream/stream.go)
- [core/internal/stream/stream_mux.go](core/internal/stream/stream_mux.go)
- [core/internal/stream/streaminject.go](core/internal/stream/streaminject.go)
- [core/internal/stream/wire_gen.go](core/internal/stream/wire_gen.go)
- [core/internal/stream/writer.go](core/internal/stream/writer.go)
- [core/internal/tensorboard/tbwork.go](core/internal/tensorboard/tbwork.go)
- [core/internal/transactionlog/reader.go](core/internal/transactionlog/reader.go)
- [core/internal/transactionlog/transactionlog.go](core/internal/transactionlog/transactionlog.go)
- [core/internal/transactionlog/transactionlog_test.go](core/internal/transactionlog/transactionlog_test.go)
- [core/pkg/leveldb/record.go](core/pkg/leveldb/record.go)
- [core/pkg/leveldb/record_internal_test.go](core/pkg/leveldb/record_internal_test.go)
- [tests/system_tests/test_core/test_wandb_init_reinit.py](tests/system_tests/test_core/test_wandb_init_reinit.py)

</details>



## Purpose and Scope

The Stream Pipeline in wandb-core is a core asynchronous processing pipeline that manages the flow of data for a single run. It handles ingestion of raw client records, applies preprocessing, enforces flow control, persists data for offline resilience, and coordinates uploading and finalization operations. This page deeply explores the internal implementation of the Stream pipeline including its key components: `Stream`, `Handler`, `Sender`, `runwork` queue, flow control, the `Writer` for transaction log persistence, and how these interact through channels to maintain robust and performant run-state processing.

---

## Overview of the Stream Pipeline Architecture

The Stream pipeline bridges the gap between raw records sent by client processes (e.g., the Python SDK) and the eventual persistence and communication with backend services. The core components are:

- **Stream**: The top-level orchestrator owning state and channels that feed processing parts.
- **Handler**: Non-blocking preprocessing of incoming work including metric aggregation and system monitoring.
- **Writer**: Persists work to a transaction log for crash recovery and offline use.
- **FlowControl**: Manages in-memory buffering and safe limits on processing speed.
- **Sender**: Blocks on performing run-upload side effects such as file transfer and GraphQL updates.
- **RunWork queue**: Buffered channel abstraction that holds work items flowing through the pipeline.

The flow of data starts with raw *records* arriving from the client into the `runwork.RunWork` channel and ends with uploads or transactional persistence conducted asynchronously.

```mermaid
flowchart TD
    ClientProcess["Client Processes (Python SDK, etc.)"]
    RunWork["runwork.RunWork (channel)"]
    Handler["Handler\n(non-blocking preprocess)"]
    TransactionLog["Writer\n(transaction log persistence)"]
    FlowControl["FlowControl\n(buffering & flow control)"]
    Sender["Sender\n(blocking uploads & side effects)"]
    Backend["Backend APIs & Storage"]

    ClientProcess -->|Records| RunWork
    RunWork --> Handler
    Handler -->|Work| TransactionLog
    TransactionLog --> FlowControl
    FlowControl --> Sender
    Sender --> Backend
```

Sources: `core/internal/stream/stream.go` [44-180](), `core/internal/runwork/runwork.go` [1-227](), `core/internal/stream/handler.go` [1-173](), `core/internal/stream/writer.go` [1-209](), `core/internal/stream/sender.go` [1-160]().

---

## Key Concepts and Components

### RunWork Queue (`runwork`)

- `runwork.RunWork` is a buffered channel wrapper that allows safe concurrent addition and closing semantics with no panics on post-close adds.
- It supports cancellation with a `BeforeEndCtx` context to terminate in-flight network or upload operations upon run finish.
- Provides `AddWork`, `AddWorkOrCancel`, and `Close` methods ensuring graceful shutdown coordination.
- Errors are logged if records come after close.
- It buffers up to a fixed size (`BufferSize=32`) for run tasks.

This queue is the backbone for all pieces of the Stream pipeline to consume and produce `Work` units.

Sources: `core/internal/runwork/runwork.go` [1-227]().

---

### Stream Struct

`Stream` is the orchestrator struct managing all pipeline components for a run:

- Maintains the `runWork` channel instance.
- Owns key components: `Handler`, `Sender`, `WriterFactory`, `FlowControlFactory`.
- Operates a record parser that converts incoming proto records into internal `Work` for downstream processing.
- Coordinates execution goroutines to process the pipeline concurrently.
- Starts the processing by launching `Handler` and `Sender` goroutines.
- Implements optional transaction log persistence by inserting the `Writer` and `FlowControl` layers between `Handler` and `Sender`.
- Passes all work down via channels through the pipeline.

```mermaid
classDiagram
    class Stream {
        -runWork runwork.RunWork
        -handler *Handler
        -sender *Sender
        -writerFactory *WriterFactory
        -flowControlFactory *FlowControlFactory
        +Start()
        +maybeSavingToTransactionLog()
    }
    Stream --> Handler
    Stream --> Sender
    Stream --> WriterFactory
    Stream --> FlowControlFactory
```

Sources: `core/internal/stream/stream.go` [44-180]().

---

### Handler

`Handler` performs **non-blocking** preprocessing on incoming work items. Key responsibilities:

- Consumes raw `Work` from the `runWork` input channel.
- Handles preprocessing including metric accumulation via `runmetric.MetricHandler`.
- Updates partial history, manages run summary state.
- Emits processed `Work` by writing to an internal forwarding channel (`fwdChan`) consumed by downstream pipeline stages.
- Handles system monitoring and terminal logging capture.
- Tracks exit conditions and state transitions for the run lifecycle.
- Designed to process records quickly without blocking ingestion of further records.
- Uses rate-limiting to suppress excessive logging on poll exit requests.
- Interacts with mailbox system for coordinating requests.
- After finishing, closes the forwarding channel to signal downstream shutdown.

```mermaid
classDiagram
    class Handler {
        -fwdChan chan runwork.Work
        -metricHandler *runmetric.MetricHandler
        -runSummary *runsummary.RunSummary
        -runHandle *runhandle.RunHandle
        +Do(allWork <-chan runwork.Work)
        +OutChan() <-chan runwork.Work
        -handleRecord(record, request)
    }
```

Sources: `core/internal/stream/handler.go` [1-173]().

---

### Writer and Transaction Log Persistence

The `Writer` component wraps a persistent transaction log file for durable write-ahead logging of run records.

- Persists work records (except those marked local or request only) into a transaction log file on disk.
- Records are assigned sequential numbers on insertion.
- Supports periodic flushing to ensure records are available to other consumers regularly.
- Provides an output channel emitting `MaybeSavedWork` structs indicating whether saving succeeded and the file offset.
- Protects concurrent writes with a coarse mutex.
- The transaction log supports recovery and offline sync scenarios, enabling wandb to resume interrupted runs without data loss.
- Flushing and closing handle graceful shutdown ensuring files are consistent.

The transaction log is inserted between `Handler` and `Sender` only when transaction log persistence is enabled in settings.

```mermaid
classDiagram
    class Writer {
        -out chan runwork.MaybeSavedWork
        -writerMu sync.Mutex
        -writer *transactionlog.Writer
        +Do(allWork <-chan runwork.Work)
        +Chan() <-chan runwork.MaybeSavedWork
        +Flush()
        +finish()
    }
```

Sources: `core/internal/stream/writer.go` [1-209]().

---

### FlowControl

- The `FlowControl` component manages in-memory buffering for work items passed from the transaction log writer to the sender.
- It controls how many unsaved records can be buffered to prevent memory overload.
- It reads transaction log records to coordinate flow and ensure proper ordering semantics.
- It uses flow control parameters like buffer size and limits to stall or proceed processing.
- Ensures that the sender only processes a manageable backlog of work, preserving performance and stability.

Although the flow control code is not fully covered here, it is a key intermediary that links transaction log persistence with the sender upload logic.

Sources: `core/internal/stream/stream.go` [183-231]() (indirect reference to flow control creation and goroutine starting).

---

### Sender

The `Sender` implements a **blocking** stage responsible for executing side effects triggered by run work, including:

- Uploading files and history data over the network (via `filestream`, `filetransfer`).
- Managing runfiles uploads implementing `run.save()` semantics.
- Synchronizing artifacts uploads.
- Updating run state via GraphQL client calls.
- Receiving exit signals and shutting down uploads.
- Keeping track of metrics, step counters, and run summaries.
- Coordinating with the `runhandle` and `operations` to manage asynchronous work and requests.
- Logging progress, printing terminal messages, and updating usage statistics.
- Runs in its own goroutine consuming processed work from handler or transaction log output.
- Protects internal state with a mutex for multi-thread safety during key operations.
- Sender initialization can work with injectable file streams for flexible testing.

```mermaid
classDiagram
    class Sender {
        -mu sync.Mutex
        -runWork runwork.RunWork
        -fileStream fs.FileStream
        -runfilesUploader runfiles.Uploader
        -artifactsSaver *artifacts.ArtifactSaveManager
        -runHandle *runhandle.RunHandle
        -runSummary *runsummary.RunSummary
        -stepTracker *HistoryStepTracker
        +Do(work <-chan runwork.MaybeSavedWork)
        +SendRecord(record *spb.Record, request *runwork.Request)
    }
```

The sender processes the work items performing the actual side effects and uploading data to the backend.

Sources: `core/internal/stream/sender.go` [1-160]().

---

## Stream Pipeline Data Flow and Startup

The lifecycle of stream processing starts when `Stream.Start()` is invoked:

- Launches the `Handler` goroutine to consume from `runWork` channel.
- Optionally intercepts the handler's output channel to save work into transaction log using the `Writer` and employ `FlowControl`.
- Launches the `Sender` goroutine to process the (possibly logged and flow-controlled) work channel output.
- Logs stream startup and operation.
- Works continuously until the run finishes or an exit signal is received.

```mermaid
flowchart TD
    subgraph StreamPipeline["Stream Pipeline"]
        direction LR
        RW[/"runwork.RunWork\n(buffered input)"/]
        HND[Handler]
        WRTR[Writer\n(transaction log persistence)]
        FC[FlowControl]
        SND[Sender]
    end

    RW --> HND
    HND --> WRTR
    WRTR --> FC
    FC --> SND
    SND --> Backend["Backend APIs, Uploads, DB"]

    click RW href "core/internal/runwork/runwork.go:87-227"
    click HND href "core/internal/stream/handler.go:157-167"
    click WRTR href "core/internal/stream/writer.go:77-108"
    click FC href "core/internal/stream/flowcontrol.go" "FlowControl Implementation"
    click SND href "core/internal/stream/sender.go:72-160"
```

Notably, if transaction log persistence is disabled in settings, the stream pipeline short-circuits the `Writer` and `FlowControl` layers, forwarding work directly from `Handler.OutChan()` to the `Sender`.

Sources: `core/internal/stream/stream.go` [163-179]().

---

## Handling Transaction Log Persistence

When enabled (`!Settings.IsSkipTransactionLog()`), the stream:

- Opens the transaction log file for writing and reading.
- Creates a `Writer` to persist incoming work and buffer it.
- Creates a `FlowControl` to read persisted work back in proper order and control buffering.
- Starts the `Writer` goroutine to save work asynchronously.
- Passes the flow-controlled output channel to the `Sender` for upload processing.

This design provides resiliency by ensuring all run data is safely stored on disk and can be recovered or synced offline.

```mermaid
sequenceDiagram
    participant Handler
    participant Writer
    participant FlowControl
    participant Sender

    Handler->>Writer: Push work (run records)
    Writer->>Writer: Persist records in transaction log
    Writer--)FlowControl: Emit saved work with offsets
    FlowControl->>Sender: Buffer and control flow
    Sender->>Backend: Upload and update run state
```

Sources: `core/internal/stream/stream.go` [185-231](), `core/internal/stream/writer.go` [77-108]().

---

## Summary of Interfaces and Relationships

| Component           | Code Entity(s)                   | Role                                                         |
|---------------------|---------------------------------|--------------------------------------------------------------|
| Stream orchestration | `Stream` [stream.go:44-180]     | Coordinates channel setup and pipeline goroutine start.      |
| Incoming work queue  | `runwork.RunWork` [runwork.go]  | Buffered work queue with concurrency-safe add and close.     |
| Preprocessing       | `Handler` [handler.go:66-172]   | Non-blocking work preprocess, metric aggregation, logging.   |
| Persistent storage  | `Writer` [writer.go:36-208]     | Transaction log for reliable run record persistence.         |
| Flow control        | `FlowControl` (factory in stream.go) | In-memory buffer and flow management for pipelining.        |
| Upload & side effects | `Sender` [sender.go:72-159]     | Blocking processing for uploads, artifact saves, backend calls. |

The pipeline is highly concurrent, using channels extensively for communication while isolating blocking operations to the `Sender`.

---

## Pipeline Initialization via Wire Injection

The full Stream pipeline is constructed using Google's Wire dependency injection framework assembling all components bound by settings and internal client configuration.

Typical construction flow (`InjectStream`) includes:

- Generating unique `clientID`.
- Creating logger, feature checker, and GraphQL client.
- Constructing `RunHandle`, `HandlerFactory`, `SenderFactory`, and component factories.
- Instantiating `Stream` with all these components wired together.

This dynamic injection enables custom configuration for testing, offline mode, and other scenarios.

Sources: `core/internal/stream/wire_gen.go` [30-133](), `core/internal/stream/streaminject.go` [1-73]().

---

## Detailed Mermaid Diagram Bridging System Names and Code Entities

```mermaid
graph LR
  subgraph RunProcess["Client Run Process"]
    ClientSDK["Python SDK"]
    IPCChannel["IPC Channel to Service"]
  end

  subgraph wandb_core_service["wandb-core Service Process"]
    RQ["runwork.RunWork\n(core work channel)"]
    STRM[/"Stream\n(core orchestrator)"/]
    HND["Handler\n(core/internal/stream/handler.go)"]
    WRTR["Writer\n(core/internal/stream/writer.go)"]
    FC["FlowControl\n(core/internal/stream/flowcontrol.go)"]
    SND["Sender\n(core/internal/stream/sender.go)"]
    TXLOG["Transaction Log\n(core/internal/transactionlog/)"]
  end

  subgraph Backend["W&B Backend Services"]
    API["GraphQL API"]
    FileStore["File Storage"]
  end

  ClientSDK-->|"Records" |IPCChannel-->|"Records" |RQ
  RQ-->|"Work" |HND
  HND-->|"Processed Work"|WRTR
  WRTR-->|"Saved Work"|FC
  FC-->|"Buffered Work"|SND
  SND-->|"Uploads & API Calls"|API
  SND-->|"File Uploads"|FileStore
  WRTR--->TXLOG

  STRM-->|"Owns & coordinates"|RQ
  STRM-->|"Owns"|HND
  STRM-->|"Owns"|WRTR
  STRM-->|"Owns"|FC
  STRM-->|"Owns"|SND
```

Sources: 
- `core/internal/stream/stream.go` [44-179]()
- `core/internal/runwork/runwork.go` [15-80]()
- `core/internal/stream/handler.go` [66-172]()
- `core/internal/stream/writer.go` [36-208]()
- `core/internal/stream/sender.go` [72-159]()
- `core/internal/transactionlog/transactionlog.go` (mentioned)

---

## Concurrency and Flow Control Behavior

- The pipeline processes records asynchronously through buffered channels of configurable size (default buffer 32).
- The Handler processes records quickly to avoid blocking client ingestion.
- The Writer asynchronously persists records and flushes periodically according to settings.
- FlowControl ensures that if the transaction log or sender is falling behind, backpressure is applied.
- Sender performs the blocking network IO uploads but is isolated to a single goroutine.
- The Stream orchestrates clean shutdown by closing all channels in order.

---

## Summary

The Stream Pipeline in wandb-core is a carefully layered and concurrent system designed to reliably handle streaming data from the client API, transform and accumulate it, save it durably for offline recoverability, and upload it asynchronously to the backend. Each component has a clearly defined role:

- The **runwork queue** buffers and sequences work.
- The **Handler** preprocesses work in a non-blocking fashion.
- The **Writer** persists work to disk for durability.
- The **FlowControl** mediates buffering and pacing.
- The **Sender** handles all blocking side effects and final communication.
- The **Stream** coordinates them all.

This architecture enables WandB to support robust experiment tracking even under adverse network or process conditions, while maintaining high performance and scalability.

---

# References

- `core/internal/stream/stream.go` lines 44–180
- `core/internal/runwork/runwork.go` lines 1–227
- `core/internal/stream/handler.go` lines 1–173
- `core/internal/stream/writer.go` lines 1–209
- `core/internal/stream/sender.go` lines 1–160
- `core/internal/stream/wire_gen.go` lines 30–133
- `core/internal/stream/streaminject.go` lines 1–73

---

# Page: FileStream and Run State

# FileStream and Run State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/filestream/collectloop.go](core/internal/filestream/collectloop.go)
- [core/internal/filestream/collectloop_test.go](core/internal/filestream/collectloop_test.go)
- [core/internal/filestream/filestream.go](core/internal/filestream/filestream.go)
- [core/internal/filestream/filestreamimpl.go](core/internal/filestream/filestreamimpl.go)
- [core/internal/filestream/filestreamimpl_test.go](core/internal/filestream/filestreamimpl_test.go)
- [core/internal/filestream/filestreamrequest.go](core/internal/filestream/filestreamrequest.go)
- [core/internal/filestream/filestreamrequest_test.go](core/internal/filestream/filestreamrequest_test.go)
- [core/internal/filestream/filestreamstate.go](core/internal/filestream/filestreamstate.go)
- [core/internal/filestream/filestreamstate_test.go](core/internal/filestream/filestreamstate_test.go)
- [core/internal/filestream/transmitchan.go](core/internal/filestream/transmitchan.go)
- [core/internal/filestream/transmitchan_test.go](core/internal/filestream/transmitchan_test.go)
- [core/internal/filestream/transmitloop.go](core/internal/filestream/transmitloop.go)
- [core/internal/filestream/transmitloop_test.go](core/internal/filestream/transmitloop_test.go)
- [core/internal/filestream/updatefilesuploaded.go](core/internal/filestream/updatefilesuploaded.go)
- [core/internal/filestream/updatehistory.go](core/internal/filestream/updatehistory.go)
- [core/internal/filestream/updatelogs.go](core/internal/filestream/updatelogs.go)
- [core/internal/filestream/updatepreempting.go](core/internal/filestream/updatepreempting.go)
- [core/internal/filestream/updatestats.go](core/internal/filestream/updatestats.go)
- [core/internal/filestream/updatesummary.go](core/internal/filestream/updatesummary.go)
- [core/internal/filestreamtest/filestreamtest.go](core/internal/filestreamtest/filestreamtest.go)
- [core/internal/observability/printer.go](core/internal/observability/printer.go)
- [core/internal/observability/printer_test.go](core/internal/observability/printer_test.go)
- [core/internal/paths/longestcommonprefix.go](core/internal/paths/longestcommonprefix.go)
- [core/internal/paths/longestcommonprefix_test.go](core/internal/paths/longestcommonprefix_test.go)
- [core/internal/paths/paths.go](core/internal/paths/paths.go)
- [core/internal/paths/paths_notwindows_test.go](core/internal/paths/paths_notwindows_test.go)
- [core/internal/pathtree/pathtree.go](core/internal/pathtree/pathtree.go)
- [core/internal/pathtree/pathtree_test.go](core/internal/pathtree/pathtree_test.go)
- [core/internal/runconfig/runconfig.go](core/internal/runconfig/runconfig.go)
- [core/internal/runconfig/runconfig_test.go](core/internal/runconfig/runconfig_test.go)
- [core/internal/runconsolelogs/debouncedwriter.go](core/internal/runconsolelogs/debouncedwriter.go)
- [core/internal/runconsolelogs/debouncedwriter_test.go](core/internal/runconsolelogs/debouncedwriter_test.go)
- [core/internal/runconsolelogs/filestreamwriter.go](core/internal/runconsolelogs/filestreamwriter.go)
- [core/internal/runconsolelogs/filestreamwriter_test.go](core/internal/runconsolelogs/filestreamwriter_test.go)
- [core/internal/runconsolelogs/linefile.go](core/internal/runconsolelogs/linefile.go)
- [core/internal/runconsolelogs/linefile_test.go](core/internal/runconsolelogs/linefile_test.go)
- [core/internal/runconsolelogs/outputfilewriter.go](core/internal/runconsolelogs/outputfilewriter.go)
- [core/internal/runconsolelogs/outputfilewriter_test.go](core/internal/runconsolelogs/outputfilewriter_test.go)
- [core/internal/runconsolelogs/runconsolelogs.go](core/internal/runconsolelogs/runconsolelogs.go)
- [core/internal/runconsolelogs/runconsolelogs_test.go](core/internal/runconsolelogs/runconsolelogs_test.go)
- [core/internal/runconsolelogs/runlogschangemodel.go](core/internal/runconsolelogs/runlogschangemodel.go)
- [core/internal/runhistory/runhistory.go](core/internal/runhistory/runhistory.go)
- [core/internal/runhistory/runhistory_test.go](core/internal/runhistory/runhistory_test.go)
- [core/internal/runhistory/runhistorysampler.go](core/internal/runhistory/runhistorysampler.go)
- [core/internal/runhistory/runhistorysampler_test.go](core/internal/runhistory/runhistorysampler_test.go)
- [core/internal/runmetric/runconfigmetrics.go](core/internal/runmetric/runconfigmetrics.go)
- [core/internal/runmetric/runconfigmetrics_test.go](core/internal/runmetric/runconfigmetrics_test.go)
- [core/internal/runmetric/runmetric.go](core/internal/runmetric/runmetric.go)
- [core/internal/runmetric/runmetric_test.go](core/internal/runmetric/runmetric_test.go)
- [core/internal/runsummary/runsummary.go](core/internal/runsummary/runsummary.go)
- [core/internal/runsummary/runsummary_test.go](core/internal/runsummary/runsummary_test.go)
- [core/internal/sparselist/sparselist.go](core/internal/sparselist/sparselist.go)
- [core/internal/sparselist/sparselist_test.go](core/internal/sparselist/sparselist_test.go)
- [core/internal/stream/historystep.go](core/internal/stream/historystep.go)
- [core/internal/stream/historystep_test.go](core/internal/stream/historystep_test.go)
- [core/internal/terminalemulator/lines.go](core/internal/terminalemulator/lines.go)
- [core/internal/terminalemulator/terminalemulator.go](core/internal/terminalemulator/terminalemulator.go)
- [core/internal/terminalemulator/terminalemulator_test.go](core/internal/terminalemulator/terminalemulator_test.go)
- [tests/system_tests/test_functional/interrupt/pass_if_interrupted.py](tests/system_tests/test_functional/interrupt/pass_if_interrupted.py)
- [tests/system_tests/test_functional/interrupt/test_interrupt.py](tests/system_tests/test_functional/interrupt/test_interrupt.py)
- [wandb/sdk/lib/run_stopping.py](wandb/sdk/lib/run_stopping.py)

</details>



This document details the implementation and data flow of the `FileStream` system and how run state is managed in the Weights & Biases (W&B) backend service. It covers the filestream collect/transmit loops responsible for uploading run data, the internal representation of run history, summary, configuration, and metrics, as well as the streaming of console logs captured during runs.

## Overview

The `FileStream` mechanism handles asynchronous collection, serialization, batching, and uploading of run state data (metrics, configs, summaries, logs) to the W&B backend via HTTP APIs. It provides a critical low-latency and fault-tolerant upload pipeline that keeps run state in sync with backend data stores.

Run state comprises:

- **History:** Metric log history (usually time-series float/int metrics).
- **Summary:** Aggregated statistics and final metrics.
- **Config:** Hyperparameters and other static run metadata.
- **Console logs:** Captured stdout/stderr output during run execution.

The backend service maintains these separate pathtree structures internally for efficient incremental updates and serialization.

---
## FileStream: Architecture and Data Flow

The `FileStream` interface provides methods to asynchronously send updates (`StreamUpdate`), start streaming for a specified run, and await completion, as well as a query to check if the backend has requested run stop.

### Key Components

- `fileStream` (implementation of `FileStream` interface) is the core struct managing the lifecycle and communication of the filestream for a particular run.
- `Update` interface and its implementations represent atomic units of state changes to send (e.g., history rows, summary updates).
- `FileStreamRequest` bundles updates into a single atomic request to minimize HTTP requests.
- Collect/Transmit loops orchestrate:
  - Consuming `Update`s from SDK or internal source.
  - Serializing and batching these into requests.
  - Sending batches to backend APIs.
  - Processing response feedback (e.g. stop signals).

### StartProcessingUpdates

- Consumes incoming `Update` objects from a channel.
- Calls `Apply` on each `Update`, passing a context which includes a callback `MakeRequest` to send constructed requests downstream.
- Produces a channel of `*FileStreamRequest` for transmission.
- Runs asynchronously with a goroutine.

### StartTransmitting

- Receives `FileStreamRequest` objects.
- Batches requests and sends them to the backend via HTTP POST.
- Sends "heartbeat" requests periodically to maintain run liveness if no other updates occur.
- Returns an output channel of backend API response maps.

### StartProcessingFeedback

- Consumes backend responses to detect if run stop requested (e.g., user pressed the stop button).
- Updates atomic boolean `stopState` accordingly.

### Sending Requests

- Requests are JSON serialized; optionally compressed with gzip if feature enabled and supported by backend.
- Uses a retryable HTTP client with a long retry window (up to 7 days) to guarantee eventual upload despite network errors.
- Upload operation timing and size stats are recorded for observability.
- Implements flow control and error handling to avoid corrupting data on failures.

### Initialization and Run Lifecycle

- The `fileStream` is created with dependencies injected (`apiClient`, `Logger`, settings, etc.).
- `Start` constructs the stream path for the run and kicks off the collect + transmit goroutines.
- The stream accepts updates via `StreamUpdate`.
- `FinishWithExit` and `FinishWithoutExit` block until all uploads finish, with the former marking the run as complete.

```mermaid
flowchart TD
  subgraph FileStreamPipeline
    Updates[Update Channel] -->|startProcessingUpdates()| Requests[Request Channel]
    Requests -->|startTransmitting()| Responses[Response Channel]
    Responses -->|startProcessingFeedback()| StopState[Atomic Stop State]
  end

  FileStream[fileStream struct] -. StreamUpdate() .-> Updates
  FileStream -. Start() .-> FileStreamPipeline

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  FileStream,class FileStreamPipeline class codeEntity
```

Sources: `core/internal/filestream/filestream.go:23-226`, `core/internal/filestream/filestreamimpl.go:1-127`


---
## Run History, Summary, Config, and Metrics Pathtrees

The W&B backend maintains incremental state of runs using hierarchical pathtrees — nested maps keyed by metric or config keys.

### RunHistory

- Represents metric data points logged during a run.
- Internally a `pathtree.PathTree[any]` storing metrics at leaf paths.
- Supports setting/getting metrics of type float64, int64, or string.
- Provides iterative APIs to visit all metrics.
- Can serialize to JSON Lines format or flat protobuf records.
- Incrementally updated with new history rows.

### RunSummary

- Tracks aggregates and summary statistics for metrics.
- Uses a `pathtree.PathTree[*metricSummary]`.
- Allows explicit summary values to be set or removed.
- Supports incremental update on new metrics logged.
- Can serialize to protobuf summary.proto SummaryItems or nested JSON maps.

### RunConfig

- Stores run configuration in a pathtree.
- Supports update/remove operations from config proto messages.
- Can merge resumed run configs, preserving existing keys.
- Includes internal W&B data such as telemetry and environment.
- Offers YAML or JSON serialization.

### MetricHandler

- Tracks metric definitions including glob metrics and custom step axes.
- Supports updates on new metric records.
- Updates RunSummary configuration for summary tracking.
- Dynamically matches glob patterns against history keys to define metrics on demand.

```mermaid
classDiagram
    class RunHistory {
      +PathTree any metrics
      +SetFloat(path TreePath, value float64)
      +SetFromRecord(*HistoryItem)
      +ForEach(...)
      +Serialize()
    }
    class RunSummary {
      +PathTree *metricSummary summaries
      +Set(path TreePath, value any)
      +UpdateSummaries(*RunHistory)
      +ToRecords()
      +Serialize()
    }
    class RunConfig {
      +PathTree any configTree
      +ApplyChangeRecord(*ConfigRecord)
      +MergeResumedConfig(map[string]any)
      +Serialize(Format)
    }
    class MetricHandler {
      +map[string]definedMetric definedMetrics
      +StepMetric(key string)
      +ProcessRecord(*MetricRecord)
      +UpdateSummary(string, *RunSummary)
      +UpdateMetrics(*RunHistory)
    }

    RunHistory --> RunSummary : input for UpdateSummaries()
    RunSummary --> RunConfig : indirectly linked via runs
    MetricHandler --> RunSummary : ConfigureMetric()
```

Sources: `core/internal/runhistory/runhistory.go:1-227`, `core/internal/runsummary/runsummary.go:1-200`, `core/internal/runconfig/runconfig.go:1-199`, `core/internal/runmetric/runmetric.go:1-254`


---
## Console Log Streaming and Capture

Console logs from a run’s stdout and stderr streams are captured and processed for upload as part of run state.

### RunConsoleLogs `Sender`

- Core struct managing collection and upload of console log lines.
- Uses `terminalemulator.Terminal` instances to process stdout and stderr streams, applying terminal emulation to handle control codes (e.g. backspaces, cursor moves).
- Supports both single-file and multipart chunked disk output modes.
- Uses `filestreamWriter` to push updates to the filestream API.
- Uses `outputFileWriter` to write to disk files and optionally upload multipart chunks as separate run files.
- Adds optional stream labels to disambiguate output from multiple machines in shared runs.
- Maintains `RunLogsChangeModel` for line deduplication and updates.

### Update Flow

- Incoming raw console output lines are split on newlines.
- Terminal emulation state modifies lines as needed.
- Deduplicated and transformed lines are updated in the model.
- Model triggers callbacks to filestreamWriter and fileWriter to push changes.
- `StreamLoggerOutput` allows appending custom lines directly to the console logs.
- On finish, any buffered lines are flushed and streamed.

```mermaid
sequenceDiagram
  participant Client
  participant RunConsoleLogs_Sender as Sender
  participant TerminalEmulator
  participant RunLogsModel as Model
  participant FileStreamWriter
  participant OutputFileWriter

  Client->>Sender: StreamLogs(OutputRawRecord)
  Sender->>TerminalEmulator: ProcessStdout/ProcessStderr(line)
  TerminalEmulator->>Model: Update Line Buffers
  Model->>FileStreamWriter: UpdateLine(lineNum, line)
  Model->>OutputFileWriter: UpdateLine(lineNum, line)
  OutputFileWriter->>Disk: Write console files (chunked or single)
  FileStreamWriter->>FileStream: StreamUpdate Console lines

  Client->>Sender: StreamLoggerOutput(custom line)
  Sender->>Model: NextLine()
  Model->>FileStreamWriter: UpdateLine(lineNum, line)
```

Sources: `core/internal/runconsolelogs/runconsolelogs.go:1-228`


---
## Detailed Implementation Notes

### FileStream Implementation Details

- `fileStream` holds internal state such as channels, logger, rate limiter, paths for API calls, feature flags.
- The main goroutine chain:
  - `startProcessingUpdates` wraps `Update` objects into requests.
  - `startTransmitting` batches those requests and issues HTTP POST using retryablehttp client.
  - `startProcessingFeedback` listens for backend responses and stops if user signals termination.
- Use of atomic flags and sync primitives ensures safe concurrency.
- Request compression with gzip is enabled if server feature `FILESTREAM_GZIP` is active and settings allow it.
- Statistics on request sizes and durations are recorded in `filestreamstats`.

### Pathtree usage in Run State

- Pathtrees use nested string keys representing metric/config names.
- Leafs hold concrete metric values or summary data.
- Trees support subtree replacement for updates.
- Serialization paths:
  - History serialized as JSON lines for incremental logs.
  - Summary serialized as extended JSON or protobuf SummaryItems.
  - Config serialized as YAML or JSON, with nested maps.

### Console Logs Handling

- Logs are captured both to disk and filestream API simultaneously to support offline viewing and live upload.
- Multipart mode splits logs into chunks based on time or size, writing timestamped log files.
- Logs in filestream are encoded in sparse lines structures for efficient incremental patching.
- Console capture respects CLI settings and optional labeling for distributed runs.

---
## Summary

The filestream and run state system in W&B backend is a robust and finely-tuned pipeline enabling incremental updates of run metadata, metrics, and logs. It leverages:

- Concurrent goroutines for update collection, batching, and transmission.
- Pathtrees for hierarchical state management.
- Terminal emulation for accurate log capture.
- Efficient streaming APIs with fault tolerance.
- Integrated statistics and observability.

This system is central to real-time synchronization between runs executed by users and their corresponding data on the W&B server.

```mermaid
flowchart TD
  subgraph RunStateManagement
    History[RunHistory: pathtree.PathTree<any>]
    Summary[RunSummary: pathtree.PathTree<*metricSummary>]
    Config[RunConfig: pathtree.PathTree<any>]
    Metrics[MetricHandler: map + glob metrics]

    History --> Summary: UpdateSummaries()
    Metrics --> Summary: ConfigureMetric()
    Config --> "Backend Config Storage"
  end

  subgraph FileStreamPipeline
    Updates[Update Channel]
    Requests[FileStreamRequest Channel]
    Responses[Backend Responses]

    Updates --> Requests --> Responses
    Responses --> StopState[Atomic<bool> StopFlag]
  end

  subgraph ConsoleLogStreaming
    RawLogs[Raw OutputRawRecord]
    TerminalEmulator
    RunLogsModel
    FileStreamWriter
    FileOutputWriter
    DiskFiles

    RawLogs --> TerminalEmulator --> RunLogsModel
    RunLogsModel --> FileStreamWriter --> Updates
    RunLogsModel --> FileOutputWriter --> DiskFiles
  end

  RunStateManagement -->|StreamUpdate() API| Updates
  ConsoleLogStreaming -.->|Filestream Writer| Updates
```

Sources:

- `core/internal/filestream/filestream.go:1-226`
- `core/internal/filestream/filestreamimpl.go:1-127`
- `core/internal/filestream/updatehistory.go:1-67`
- `core/internal/runhistory/runhistory.go:1-227`
- `core/internal/runsummary/runsummary.go:1-200`
- `core/internal/runconfig/runconfig.go:1-199`
- `core/internal/runmetric/runmetric.go:1-254`
- `core/internal/runconsolelogs/runconsolelogs.go:1-228`

---

# Page: System Metrics and Observability

# System Metrics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/analytics/opentelemetryproxy.go](core/internal/analytics/opentelemetryproxy.go)
- [core/internal/analytics/opentelemetryproxy_test.go](core/internal/analytics/opentelemetryproxy_test.go)
- [core/internal/analyticstest/opentelemetryproxy.go](core/internal/analyticstest/opentelemetryproxy.go)
- [core/internal/leet/analytics.go](core/internal/leet/analytics.go)
- [core/internal/leet/featuretelemetry.go](core/internal/leet/featuretelemetry.go)
- [core/internal/leet/featuretelemetry_test.go](core/internal/leet/featuretelemetry_test.go)
- [core/internal/leet/runtelemetry.go](core/internal/leet/runtelemetry.go)
- [core/internal/leet/symonsampler.go](core/internal/leet/symonsampler.go)
- [core/internal/leet/systemmetrics.go](core/internal/leet/systemmetrics.go)
- [core/internal/leet/systemmetrics_test.go](core/internal/leet/systemmetrics_test.go)
- [core/internal/monitor/cgroup.go](core/internal/monitor/cgroup.go)
- [core/internal/monitor/cgroup_test.go](core/internal/monitor/cgroup_test.go)
- [core/internal/monitor/cwmetadata.go](core/internal/monitor/cwmetadata.go)
- [core/internal/monitor/cwmetadata_test.go](core/internal/monitor/cwmetadata_test.go)
- [core/internal/monitor/monitor.go](core/internal/monitor/monitor.go)
- [core/internal/monitor/monitor_test.go](core/internal/monitor/monitor_test.go)
- [core/internal/monitor/system.go](core/internal/monitor/system.go)
- [core/internal/monitor/system_test.go](core/internal/monitor/system_test.go)
- [core/internal/monitor/xpu.go](core/internal/monitor/xpu.go)
- [core/internal/monitor/xpuresourcemanager.go](core/internal/monitor/xpuresourcemanager.go)
- [core/internal/observability/logging.go](core/internal/observability/logging.go)
- [core/internal/observability/logging_test.go](core/internal/observability/logging_test.go)
- [core/internal/observability/sentrydsn.go](core/internal/observability/sentrydsn.go)
- [core/internal/observabilitytest/logging.go](core/internal/observabilitytest/logging.go)
- [core/internal/runsync/logging.go](core/internal/runsync/logging.go)
- [core/internal/runsync/logging_test.go](core/internal/runsync/logging_test.go)
- [core/internal/stream/streamlogger.go](core/internal/stream/streamlogger.go)
- [tests/unit_tests/test_lib/test_telemetry.py](tests/unit_tests/test_lib/test_telemetry.py)
- [wandb/analytics/__init__.py](wandb/analytics/__init__.py)
- [wandb/analytics/opentelemetry/__init__.py](wandb/analytics/opentelemetry/__init__.py)
- [wandb/analytics/opentelemetry/opentelemetry_proxy.py](wandb/analytics/opentelemetry/opentelemetry_proxy.py)
- [xpu/src/gpu_amd.rs](xpu/src/gpu_amd.rs)
- [xpu/src/gpu_apple.rs](xpu/src/gpu_apple.rs)
- [xpu/src/gpu_apple_sources.rs](xpu/src/gpu_apple_sources.rs)
- [xpu/src/gpu_nvidia.rs](xpu/src/gpu_nvidia.rs)
- [xpu/src/gpu_nvidia_dcgm.rs](xpu/src/gpu_nvidia_dcgm.rs)
- [xpu/src/main.rs](xpu/src/main.rs)
- [xpu/src/tpu.monitoring.runtime.rs](xpu/src/tpu.monitoring.runtime.rs)
- [xpu/src/tpu_libtpu.rs](xpu/src/tpu_libtpu.rs)

</details>



This page covers the technical architecture of system resource monitoring, hardware metric collection, internal structured logging, and the OpenTelemetry analytics proxy within the Weights & Biases codebase. It spans the Go backend service's `monitor` package, the Rust-based `xpu` hardware collector sidecar, the `observability` logging infrastructure, and the OpenTelemetry proxy used for transmitting usage and diagnostic metrics.

---

## 1. The Monitor Package and Resource Sampling

The `monitor` package (`[core/internal/monitor/monitor.go]()`) is responsible for periodically collecting system metrics (CPU, memory, disk, network, and GPU/TPU accelerators) from the host machine or target process tree, buffering them, and dispatching them to the run stream.

### Key Types and Lifecycle

- **`Resource` Interface**: Defines the contract for all monitorable hardware or software dimensions [[core/internal/monitor/monitor.go:51-54]()]. Implementations must provide a `Sample() (*spb.StatsRecord, error)` method and a `Probe(ctx context.Context) *spb.EnvironmentRecord` method.
- **`SystemMonitor`**: Manages the sampling lifecycle, running a goroutine that ticks at a configured `samplingInterval` (defaulting to 15 seconds) [[core/internal/monitor/monitor.go:35-108](), [core/internal/monitor/monitor.go:131-171]()]. It supports state transitions between `StateStopped`, `StateRunning`, and `StatePaused`.
- **`monitoredResource`**: Wraps a `Resource` with a `sync.Mutex` to ensure slow sample executions are skipped rather than overlapped [[core/internal/monitor/monitor.go:58-61]()].

```mermaid
graph TD
    subcode["Code Entity Space"]
    SM["SystemMonitor"] -->|manages| MR["monitoredResource"]
    MR -->|wraps| Res["Resource"]
    Res -->|implemented by| Sys["System"]
    Res -->|implemented by| XPU["XPU"]
    Res -->|implemented by| Train["Trainium"]
    Res -->|implemented by| CWM["CoreWeaveMetadata"]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [core/internal/monitor/monitor.go:51-61](), [core/internal/monitor/monitor.go:179-226]()*

Resource initialization (`[core/internal/monitor/monitor.go:179-226]()`) registers collectors based on settings:
- `NewSystem`: Collects OS-level process, CPU, memory, disk, and network stats using `gopsutil`.
- `NewXPU`: Coordinates hardware accelerator metrics via `XPUResourceManager` (`[core/internal/monitor/xpuresourcemanager.go]()`).
- `NewTrainium`: Collects AWS Trainium and Neuron monitor statistics.
- `NewCoreWeaveMetadata`: Probes environment metadata on CoreWeave infrastructure [[core/internal/monitor/cwmetadata.go]()].

---

## 2. XPU Rust System-Metrics Crate

The standalone `xpu` Rust crate (`[xpu/src/main.rs]()`, `[xpu/src/gpu_apple.rs]()`, `[xpu/src/gpu_apple_sources.rs]()`) operates as a cross-platform hardware metrics collector sidecar. It queries vendor-specific APIs and standard system libraries to normalize accelerator and system metrics.

### Platform Collectors

- **Apple Silicon (`[xpu/src/gpu_apple.rs]()`)**: Utilizes CoreFoundation, IOKit, and `IOReport` APIs to inspect system-on-chip metrics, performance state residencies, cluster frequencies, temperatures via SMC keys, and RAM/swap statistics [[xpu/src/gpu_apple.rs:26-30](), [xpu/src/gpu_apple_sources.rs:38-165]()].
- **Nvidia (`[xpu/src/gpu_nvidia.rs](), [xpu/src/gpu_nvidia_dcgm.rs]()`)**: Interfaces with NVML and DCGM (Data Center GPU Manager) to poll GPU utilization, memory usage, power draw, and ECC errors.
- **AMD (`[xpu/src/gpu_amd.rs]()`)**: Queries AMD SMI libraries for ROCm-compatible GPU metrics.
- **TPU (`[xpu/src/tpu_libtpu.rs](), [xpu/src/tpu.monitoring.runtime.rs]()`)**: Collects Google Cloud TPU telemetry.

*Sources: [xpu/src/gpu_apple.rs:26-30](), [xpu/src/gpu_apple_sources.rs:38-165]()*

---

## 3. Logging and Core Logger Architecture

The `observability` package (`[core/internal/observability/logging.go]()`) provides structured logging built on top of Go's standard `log/slog` library, integrating directly with telemetry recorders and rate limiters.

### `CoreLogger` Implementation

- **`CoreLogger` Struct**: Embeds `*slog.Logger` and binds a `TelemetryRecorder` alongside `extraTags` and a `CaptureRateLimiter` [[core/internal/observability/logging.go:47-56]()].
- **Error Capturing (`CaptureError`, `CaptureFatal`, `CaptureFatalAndPanic`)**: Logs errors locally via `slog` while simultaneously dispatching an error metric and log record through the OpenTelemetry telemetry pipeline [[core/internal/observability/logging.go:130-171]()].
- **Rate Limiting (`CaptureRateLimiter`)**: Prevents log and telemetry flooding by caching recent log fingerprints and suppressing duplicates within a minimum duration window (`captureMinDuration = 5 * time.Minute`) [[core/internal/observability/logging.go:60-84](), [core/internal/observability/logging.go:204-214]()].

*Sources: [core/internal/observability/logging.go:47-171](), [core/internal/observability/logging.go:204-236]()*

---

## 4. OpenTelemetry Analytics Proxy

The OpenTelemetry proxy layer bridges internal telemetry (metrics, logs, and exceptions) from both the Python SDK (`[wandb/analytics/opentelemetry/opentelemetry_proxy.py]()`) and the Go backend (`[core/internal/analytics/opentelemetryproxy.go]()`) to the W&B backend OpenTelemetry ingestion endpoints.

### Protocol and Exporter Pipeline

Metrics are exported via OTLP over HTTP to `/sdk/otel/v1/metrics`, and logs to `/sdk/otel/v1/logs` [[core/internal/analytics/opentelemetryproxy.go:51-52](), [wandb/analytics/opentelemetry/opentelemetry_proxy.py:45-46]()].

```mermaid
graph TD
    subcode["Code Entity Space"]
    CL["CoreLogger"] -->|records via| TR["TelemetryRecorder"]
    TR -->|emits to| OTP["OpenTelemetryProxy"]
    OTP -->|probed exporter| OTLPE["OTLPMetricExporter / OTLPLogExporter"]
    OTLPE -->|HTTP POST| MetricsEndpoint["/sdk/otel/v1/metrics"]
    OTLPE -->|HTTP POST| LogsEndpoint["/sdk/otel/v1/logs"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [core/internal/analytics/opentelemetryproxy.go:51-55](), [wandb/analytics/opentelemetry/opentelemetry_proxy.py:44-126](), [core/internal/observability/logging.go:197-214]()*

### Low vs. High Cardinality Attributes

To prevent dimension explosion in time-series metric backends, telemetry attributes are partitioned:
- **Low-Cardinality Attributes (`LowCardinalityAttributes`)**: A strict, bounded set of tags (such as `wandb_version`, `go_version`, `operating_system`, `python_runtime`, and `stream`) attached to both metrics and logs [[core/internal/analytics/opentelemetryproxy.go:77-114](), [wandb/analytics/opentelemetry/opentelemetry_proxy.py:141-166]()].
- **High-Cardinality Attributes**: Unbounded attribute sets attached exclusively to log records and error reports, where high cardinality is permitted [[core/internal/analytics/opentelemetryproxy.go:193-200](), [wandb/analytics/opentelemetry/opentelemetry_proxy.py:187-197]()].

*Sources: [core/internal/analytics/opentelemetryproxy.go:77-200](), [wandb/analytics/opentelemetry/opentelemetry_proxy.py:141-197]()*

---

# Page: TensorBoard Ingestion

# TensorBoard Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/tensorboard/emitter.go](core/internal/tensorboard/emitter.go)
- [core/internal/tensorboard/emitter_test.go](core/internal/tensorboard/emitter_test.go)
- [core/internal/tensorboard/tbproto/tensor.proto](core/internal/tensorboard/tbproto/tensor.proto)
- [core/internal/tensorboard/tensor.go](core/internal/tensorboard/tensor.go)
- [core/internal/tensorboard/tensorboard.go](core/internal/tensorboard/tensorboard.go)
- [core/internal/tensorboard/tensorboard_test.go](core/internal/tensorboard/tensorboard_test.go)
- [core/internal/tensorboard/tfeventconverter.go](core/internal/tensorboard/tfeventconverter.go)
- [core/internal/tensorboard/tfeventconverter_test.go](core/internal/tensorboard/tfeventconverter_test.go)
- [core/internal/tensorboard/tfeventconverterhistograms.go](core/internal/tensorboard/tfeventconverterhistograms.go)
- [core/internal/tensorboard/tfeventconverterimages.go](core/internal/tensorboard/tfeventconverterimages.go)
- [core/internal/tensorboard/tfeventconverterscalars.go](core/internal/tensorboard/tfeventconverterscalars.go)
- [core/internal/tensorboard/tfeventfiles.go](core/internal/tensorboard/tfeventfiles.go)
- [core/internal/tensorboard/tfeventfiles_test.go](core/internal/tensorboard/tfeventfiles_test.go)
- [core/internal/tensorboard/tfeventreader.go](core/internal/tensorboard/tfeventreader.go)
- [core/internal/tensorboard/tfeventreader_test.go](core/internal/tensorboard/tfeventreader_test.go)
- [core/internal/tensorboard/tfeventstream.go](core/internal/tensorboard/tfeventstream.go)
- [core/internal/wbvalue/histogram.go](core/internal/wbvalue/histogram.go)
- [core/internal/wbvalue/image.go](core/internal/wbvalue/image.go)
- [core/internal/wbvalue/image_test.go](core/internal/wbvalue/image_test.go)

</details>



This page documents the technical implementation of TensorBoard ingestion in the Weights & Biases (W&B) system, specifically focusing on reading TensorFlow event (`tfevents`) files, converting their contents to W&B internal representations, and the emitter pipeline which transforms and uploads this data for visualization in W&B runs. The code resides in the `core/internal/tensorboard` Go package.

TensorBoard ingestion enables seamless integration of TensorBoard experiment data into W&B by parsing TensorBoard `tfevents` log files and converting the contained summaries into W&B run history and media updates.

---

## 1. Purpose and Scope

TensorBoard ingestion allows W&B users to view TensorBoard charts directly within W&B by reading and processing TensorFlow event files (`tfevents`). These files contain a sequence of protobuf `TFEvent` messages, each wrapping recorded metrics or media. This integration involves:

- Reading `tfevents` files from local or cloud storage.
- Parsing individual `TFEvent` protobuf messages.
- Converting TensorBoard summary data into W&B history, config, media, and chart updates.
- Emitting these converted values into the W&B runs using an emitter interface.
- Managing multiple event streams concurrently with files potentially appearing dynamically.

The ingestion implementation handles TensorBoard formats efficiently and robustly, including error recovery and correct hierarchical metric naming.

---

## 2. Overall System Architecture

The ingestion system is structured around several key components collaborating to handle a TensorBoard log directory stream and convert the data to W&B internal representations:

```mermaid
flowchart TB
  subgraph TBHandler [TBHandler (core/internal/tensorboard/tensorboard.go)]
    direction TB
    StartStream --> TFEventStream
    TFEventStream --> TFEventReader
    TFEventStream --> EventsChan
    TBHandler --> Emitter
    EventsChan --> TFEventConverter
    TFEventConverter --> Emitter
  end
  subgraph EMIT [Emitter (core/internal/tensorboard/emitter.go)]
    direction TB
    Emitter --> W&B_Run_Work
  end

  TBHandler -->|Manage multiple streams| TFEventStream
  TFEventStream -->|Read events| TFEventReader[(TFEventReader)]
  TFEventReader -->|Parse protobuf events| EventsChan((chan *TFEvent))
  EventsChan -->|Feed events in order| TFEventConverter[TFEventConverter]
  TFEventConverter -->|Convert events to W&B values| Emitter[tfEmitter]
  Emitter -->|Build and emit W&B records| EMIT
```

### Description of Components

- **TBHandler**: The main orchestrator of TensorBoard ingestion. It tracks one or more TensorBoard log directories, manages event streams, and supervises the ingestion lifetime.
- **tfEventStream**: Reads event protobufs continuously from TensorBoard log directories, emitting an event channel.
- **TFEventReader**: Low-level parser for `tfevents` files implementing protobuf decoding with checksum verification and file rollover handling.
- **TFEventConverter**: Converts individual TensorFlow `TFEvent` protobuf messages into structured W&B metric and media updates using a consistent namespace prefix.
- **Emitter (`tfEmitter`)**: Accumulates updates such as history items, config changes, tables, images, and charts, encoding them for run submission.
- **W&B Run Work Pipeline**: Processes the emitted records to upload files and update run history/config in the W&B backend.

---

## 3. Reading TFEvent Files

TensorBoard log directories contain one or more `tfevents` files storing a stream of event protobufs. Reading these requires:

- Opening and reading files in lexical order.
- Parsing framed events with length-prefix and CRC validation.
- Handling dynamic appearance of new log files as training progresses.
- Retrying on transient checksum errors caused by partially written files.

### `TFEventReader`

- Defined in `tfeventreader.go`.
- Implements `NextEvent()` to read the next protobuf event from current files, advancing files on EOF.
- Verifies checksums for both the length header and the event payload to detect file corruption or partial writes.
- Supports retries within a `maxChecksumErrorDuration` (30s) to allow transient errors.
- Uses internal buffering to avoid excessive I/O on distributed filesystems.
- `Close()` releases held resources when done.

The reading format follows TensorBoard's fixed encoding layout:
- 8 bytes little-endian length.
- 4 bytes masked CRC32C of length.
- [length] bytes protobuf payload.
- 4 bytes masked CRC32C of payload.

Errors in checksum after the retry window cause permanent failures to prevent stuck ingestion.

---

## 4. Event Stream Management

### `tfEventStream`

- Defined in `tfeventstream.go`.
- Wraps a `TFEventReader` and exposes two channels:
  - `Events()`: delivers parsed `*tbproto.TFEvent`.
  - `Files()`: delivers absolute paths of discovered tfevents files.
- Runs a background goroutine reading events with polling delay (`readDelay`).
- Will finish reading all buffered events after a stop signal before closing channels.
- Used by the `TBHandler` to multiplex and track multiple TensorBoard log directories simultaneously.

---

## 5. TensorBoard Event Conversion to W&B Values

### `TFEventConverter`

- Defined in `tfeventconverter.go`.
- Converts individual `*tbproto.TFEvent` protobuf messages from the TensorBoard summary format into W&B history, charts, images, histograms, and PR curves.
- Maintains a plugin name cache per metric tag to handle incomplete metadata.
- Adds a namespace prefix (if any) to tags for hierarchical naming.
- On `ConvertNext()` called in event order, it:
  - Sets the TF step and wall time on the emitter.
  - Switches based on plugin name and summary value type to call appropriate processing functions.
  - Supports main TensorBoard plugins like `scalars`, `histograms`, `images`, `pr_curves`.
- Handles legacy and newer summary formats transparently.

---

## 6. Converting Scalar, Image, Histogram, and PR Curve Data

### Scalars

- Implemented in `tfeventconverterscalars.go`.
- Handles `tf.summary.scalar()` via either simple float values or tensor values that produce single scalars.
- Encodes scalar floats as JSON strings and emits with the key prefixed by the namespace.

### Images

- Implemented in `tfeventconverterimages.go`.
- Reads images logged via `tf.summary.image()`.
- Supports image data encoded either as:
  - A Tensor with string values (first two strings are width and height).
  - The older Summary Image proto field.
- Converts to W&B `Image` objects and emits via the emitter's Images API.

### Histograms and PR Curves

- (Not fully detailed here; they parse histogram data and precision-recall curve summaries respectively and emit as appropriate W&B tables/charts.)

---

## 7. Emitting Converted Data to W&B Runs

### `Emitter` Interface and `tfEmitter` Implementation

- Defined in `emitter.go`.
- Exposes an interface with methods:
  - `SetTFStep(step int64)`.
  - `SetTFWallTime(wallTime float64)`.
  - `EmitHistory(path pathtree.TreePath, valueJSON string)`.
  - `EmitChart(key string, chart wbvalue.Chart)`.
  - `EmitTable(key pathtree.TreePath, table wbvalue.Table)`.
  - `EmitImages(key pathtree.TreePath, images []wbvalue.Image)`.
- `tfEmitter` accumulates emitted updates in-memory until flushed.
- When `Emit()` is called, it sends:
  - File upload records for media (tables/images).
  - Config records for charts.
  - History records for scalar or numeric metric updates, including step and wall time.
- Uses W&B runwork system (`runwork.ExtraWork`) to submit the constructed records.

---

## 8. The Main `TBHandler` Lifecycle

Located in `tensorboard.go`, `TBHandler` is the main entrypoint to integrate tensorboard ingestion with a W&B run.

### Key responsibilities:

- Accepts requests to `Handle()` a new TensorBoard log directory stream with metadata such as:
  - Log directory path.
  - Namespace override.
  - Root directory specification.
  - Save and save path options.
- Uses a `RootDirGuesser` to infer a root directory and namespace for labeling metrics hierarchically.
- Starts one or more `tfEventStream` instances, each in a separate goroutine.
- Watches each event stream:
  - Consumes events from `tfEventStream.Events()`.
  - Converts events to W&B values using `TFEventConverter` and `tfEmitter`.
  - Emits the converted records to W&B runs.
- Supports finishing (`Finish()`) that waits for all streams to complete reading and processing.

---

## 9. Data Flow Diagram Linking Natural Language to Code Entities

```mermaid
graph TB
  subgraph "TensorBoard Input"
    TFEVENTS_FILES["tfevents files (TF protobuf Event stream)"]
  end

  subgraph "Reading Layer (Parsers)"
    TFEventReader["TFEventReader (tfeventreader.go)"]
    tfEventStream["tfEventStream (tfeventstream.go)"]
  end

  subgraph "Conversion Layer"
    TFEventConverter["TFEventConverter (tfeventconverter.go)"]
    ScalarProc["processScalars (tfeventconverterscalars.go)"]
    ImageProc["processImages (tfeventconverterimages.go)"]
    HistogramProc["processHistograms (tfeventconverterhistograms.go)"]
  end

  subgraph "Emission Layer"
    EmitterInterface["Emitter interface (emitter.go)"]
    tfEmitter["tfEmitter struct (emitter.go)"]
  end

  subgraph "Orchestration"
    TBHandler["TBHandler (tensorboard.go)"]
  end

  TFEVENTS_FILES --> TFEventReader
  TFEventReader --> tfEventStream
  tfEventStream --> TFEventConverter
  TFEventConverter --> ScalarProc
  TFEventConverter --> ImageProc
  TFEventConverter --> HistogramProc
  TFEventConverter --> EmitterInterface
  EmitterInterface --> tfEmitter
  TBHandler --> tfEventStream
  TBHandler --> TFEventConverter
  TBHandler --> EmitterInterface
```

---

## 10. Detailed Class and Interface Summary

| Code Entity                    | File                                 | Role Description                                                                                       |
|-------------------------------|------------------------------------|------------------------------------------------------------------------------------------------------|
| `TBHandler`                   | `tensorboard.go`                   | Manages 1+ TensorBoard event streams for a run, starts streams, watches and converts events          |
| `tfEventStream`               | `tfeventstream.go`                 | Concurrent reader of TensorBoard `tfevents` files, emits parsed `TFEvent` messages                    |
| `TFEventReader`               | `tfeventreader.go`                 | Low-level protobuf event parser with checksum validation and file rollover                            |
| `TFEventConverter`            | `tfeventconverter.go`              | Converts TensorBoard event protobuf messages into W&B internal metric, image, and chart values       |
| `Emitter` interface           | `emitter.go`                      | Interface to accumulate and emit W&B records for run updates                                        |
| `tfEmitter`                  | `emitter.go`                      | Implementation of `Emitter`, builds W&B files, history, config records                               |
| `processScalars`              | `tfeventconverterscalars.go`      | Handles scalar summary data                                                                            |
| `processImages`               | `tfeventconverterimages.go`       | Handles image summary data                                                                             |

---

## 11. Implementation Details of Key Functions

### `TBHandler.Handle(record *spb.TBRecord)`

- Parses the log directory path.
- Adds directory to `rootDirGuesser` for namespace rooting.
- Creates a filtered `tfEventStream` with options from settings.
- Appends the stream to internal state.
- Starts stream processing goroutine (`startStream()`).
- Return any errors from parsing or setup.

### `tfEventStream.loop()`

- Continuously calls `TFEventReader.NextEvent()`.
- Emits events on `events` channel.
- Handles EOF by waiting `readDelay` or stopping on `done` close.
- Provides graceful shutdown semantics via `Stop()`.

### `TFEventConverter.ConvertNext(emitter Emitter, event *tbproto.TFEvent, logger *observability.CoreLogger)`

- Sets TF step and wall time on emitter.
- For each summary value:
  - Resolves namespaced tag.
  - Determines plugin name, updates cache.
  - Switches conversion based on plugin name and value type.
  - Calls specific processors: scalars, histograms, images etc.
  - Processor emits data via the emitter interface.

### `tfEmitter.Emit(extraWork runwork.ExtraWork)`

- Converts accumulated history, config, and mediaFiles slices into W&B protocol buffer `Record`s.
- Adds records to runwork for upload and ingestion.
- Supports emission of:
  - History updates including step and timestamp.
  - Config updates with charts.
  - Media uploads for images and tables.

---

## 12. Additional Notes

- The ingestion pipeline is robust against partial writes and file reordering.
- Hierarchical namespace computation allows multiple TensorBoard directories to coexist under distinct prefixes.
- Media files such as images and tables are serialized to disk and registered with W&B's file management system for efficient upload.
- The whole system integrates tightly into the W&B core services run lifecycle, enabling synchronized ingestion and upload of TensorBoard metrics.

---

Sources:  
- `core/internal/tensorboard/tensorboard.go:1-250`  
- `core/internal/tensorboard/tfeventreader.go:1-232`  
- `core/internal/tensorboard/tfeventstream.go:1-128`  
- `core/internal/tensorboard/tfeventconverter.go:1-112`  
- `core/internal/tensorboard/emitter.go:1-263`  
- `core/internal/tensorboard/tfeventconverterscalars.go:1-83`  
- `core/internal/tensorboard/tfeventconverterimages.go:1-127`  
- `core/internal/tensorboard/tensor.go:1-179`  
- `core/internal/tensorboard/tfeventconverter_test.go:1-257`

---

# Page: Offline Sync and Run Reading

# Offline Sync and Run Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/graphql/query_parquethistory.graphql](core/api/graphql/query_parquethistory.graphql)
- [core/api/graphql/query_runhistory_backend.graphql](core/api/graphql/query_runhistory_backend.graphql)
- [core/api/graphql/query_runhistory_backend_keys.graphql](core/api/graphql/query_runhistory_backend_keys.graphql)
- [core/internal/runhistoryreader/livedata.go](core/internal/runhistoryreader/livedata.go)
- [core/internal/runhistoryreader/reader.go](core/internal/runhistoryreader/reader.go)
- [core/internal/runhistoryreader/reader_test.go](core/internal/runhistoryreader/reader_test.go)
- [core/internal/runsync/runinfo.go](core/internal/runsync/runinfo.go)
- [core/internal/runsync/runreader.go](core/internal/runsync/runreader.go)
- [core/internal/runsync/runreader_test.go](core/internal/runsync/runreader_test.go)
- [core/internal/runsync/runsyncer.go](core/internal/runsync/runsyncer.go)
- [core/internal/runsync/runsyncmanager.go](core/internal/runsync/runsyncmanager.go)
- [core/internal/runsync/runsyncmanager_test.go](core/internal/runsync/runsyncmanager_test.go)
- [core/internal/runsync/runsyncoperation.go](core/internal/runsync/runsyncoperation.go)
- [core/internal/runsync/syncsettings.go](core/internal/runsync/syncsettings.go)
- [core/pkg/service_go_proto/wandb_sync.pb.go](core/pkg/service_go_proto/wandb_sync.pb.go)
- [tests/system_tests/test_api/test_public_api_history.py](tests/system_tests/test_api/test_public_api_history.py)
- [tests/system_tests/test_core/test_offline_sync_beta.py](tests/system_tests/test_core/test_offline_sync_beta.py)
- [tests/unit_tests/test_lib/test_service_finalizer.py](tests/unit_tests/test_lib/test_service_finalizer.py)
- [tests/unit_tests/test_public_api/test_history.py](tests/unit_tests/test_public_api/test_history.py)
- [wandb/cli/beta.py](wandb/cli/beta.py)
- [wandb/cli/beta_core.py](wandb/cli/beta_core.py)
- [wandb/cli/beta_sync.py](wandb/cli/beta_sync.py)
- [wandb/proto/v5/wandb_sync_pb2.py](wandb/proto/v5/wandb_sync_pb2.py)
- [wandb/proto/v5/wandb_sync_pb2.pyi](wandb/proto/v5/wandb_sync_pb2.pyi)
- [wandb/proto/v6/wandb_sync_pb2.py](wandb/proto/v6/wandb_sync_pb2.py)
- [wandb/proto/v6/wandb_sync_pb2.pyi](wandb/proto/v6/wandb_sync_pb2.pyi)
- [wandb/proto/wandb_sync.proto](wandb/proto/wandb_sync.proto)
- [wandb/sdk/lib/service/service_connection.py](wandb/sdk/lib/service/service_connection.py)
- [wandb/sdk/lib/service/service_finalizer.py](wandb/sdk/lib/service/service_finalizer.py)
- [wandb/sdk/lib/service/service_process.py](wandb/sdk/lib/service/service_process.py)

</details>



This page provides an in-depth technical overview of the offline synchronization and run reading subsystem in the Weights & Biases (W&B) client SDK and backend core. This subsystem enables robust synchronization of local `.wandb` run files to the backend service while supporting offline operation and historical run data reading. It covers the beta CLI sync command, the runsync Go package for syncing runs, parquet and LevelDB run history readers, and the service connection and process lifecycle essential for these operations.

---

## 1. Sync CLI and Beta Sync Command

### Overview

The experimental beta CLI sync command `wandb beta sync` is an enhanced implementation of the older `wandb sync`. It provides improved user experience and performance for uploading local run files to the W&B cloud after offline runs or partial runs.

This CLI command is implemented in the Python module `wandb.cli.beta_sync` and is exposed as a subcommand in `wandb.cli.beta` under `beta sync`. The command accepts paths to `.wandb` files, run directories, or entire wandb directories, allowing flexible sync scopes.

### Features & Options

- Supports syncing while a run is live (still being logged), with retry semantics.
- Supports overrides to entity, project, run ID, job type, and tag replacements.
- Skips already synced runs based on marker files.
- Supports skipping runs already online.
- Dry run mode to preview sync actions without uploading.
- Configurable max runs sync parallelism.
- Confirmation prompts with option to skip.

These features help facilitate syncing multiple resumed fragments, syncing large run collections, and safely retrying syncing in unstable environments.

### Key Function: `sync`

The core sync logic resides in the function:

```python
def sync(
    paths: list[pathlib.Path],
    *,
    live: bool,
    entity: str,
    project: str,
    run_id: str,
    job_type: str,
    replace_tags: str,
    dry_run: bool,
    skip_confirmation: bool,
    skip_synced: bool,
    skip_online: bool,
    verbose: bool,
    parallelism: int,
) -> None:
    ...
```

This function:

1. Resolves `.wandb` files to be synced by scanning specified paths and applying skip filters.

2. Authenticates the current user session, crucial since syncing requires user credentials.

3. Establishes a connection to the wandb-core service via `singleton.ensure_service()` (which starts the service process if needed).

4. Performs an async sync operation using `_do_sync`, which sends a `ServerInitSyncRequest`, receives an ID, then sends a `ServerSyncRequest`, and polls for sync status updates, showing progress.

5. Prints status, errors, and sync completion messages to the user.

### Sync Progress Status Loop

The internal `_SyncStatusLoop` class runs asynchronously and handles polling and progress printing until sync completion or error.

### Example CLI Invocation

```bash
wandb beta sync ./wandb
```

Syncs all runs inside the given local `.wandb` directory.

---

## 2. Runsync Package in Go

### Overview

The `runsync` package located at `core/internal/runsync` is a Go module responsible for the actual synchronization logic on the server side. It processes run files, manages sync operations, and coordinates run readers and senders.

Its architecture supports syncing multiple runs concurrently with controlled parallelism and organizes syncs of resumed run fragments properly.

### Key Components

#### 2.1 RunReader

- Reads and parses `.wandb` transaction log files.
- Extracts run information (e.g., entity, project, run ID, start time) for planning sync order.
- Processes the whole transaction log into sync work items for uploading.
- Supports "live" mode with retry on incomplete EOFs.
- Handles adding an "exit" record if missing to mark run finish status.

Main methods:

- `ExtractRunInfo(ctx)` — extracts initial run metadata.
- `ProcessTransactionLog(ctx)` — processes all log records and enqueues upload work.
- Internally reuses a `transactionlog.Reader` for reading `.wandb` files.

RunReader is created via `RunReaderFactory.New()`.

#### 2.2 RunSyncer

- Wraps the sync operation for a single `.wandb` file.
- Keeps track of sync state, run info, and processing pipeline stages.
- Relies on RunReader for reading the log.
- Uses `runwork.RunWork` and `stream.Sender` components to send data upward.
- Provides methods `Init(ctx)` to initialize run info and `Sync(ctx)` to run the full processing and uploading.

The sync operation is asynchronous and coordinated via `errgroup.Group` for concurrency.

#### 2.3 RunSyncOperation

- Manages multiple `RunSyncer`s as a single synchronization operation.
- Performs initialization and plans sync order to support sequential sync of resumed runs.
- Limits concurrency via parallelism.
- Collects sync messages and status responses.

---

### Important Data Flow in sync operation

```mermaid
sequenceDiagram
    participant CLI as wandb beta sync CLI
    participant Service as wandb-core ServiceConnection
    participant RunSyncOp as RunSyncOperation (Go)
    participant RunSyncer as RunSyncer (Go)
    participant RunReader as RunReader (Go)
    participant RunWork as runwork.RunWork
    participant Sender as stream.Sender
    participant Backend as W&B Backend

    CLI->>Service: init_sync(paths, settings, overrides)
    Service->>RunSyncOp: Start sync operation with run paths
    RunSyncOp->>RunSyncer: New syncer for each path
    RunSyncer->>RunReader: ExtractRunInfo
    RunSyncOp->>RunReader: Init and plan order of syncers
    RunSyncOp->>RunSyncer: Start Sync(ctx)
    RunSyncer->>RunReader: ProcessTransactionLog(ctx)
    RunReader->>RunWork: Enqueue work for each record
    RunWork->>Sender: Send data to backend
    Sender->>Backend: Upload run data
    RunSyncer->>RunSyncOp: Report sync completion status
    RunSyncOp->>Service: Send sync status and messages
    Service->>CLI: Return sync success/failure messages
```

Sources:  
- `wandb/cli/beta_sync.py:24-185`  
- `core/internal/runsync/runsyncer.go:43-180`  
- `core/internal/runsync/runsyncoperation.go:19-213`  
- `core/internal/runsync/runreader.go:33-250`  
- `wandb/sdk/lib/service/service_connection.py:88-205`

---

## 3. Run History Readers (Parquet and LevelDB)

### Purpose

Run history access enables fetching logged metrics and data for existing runs, either from cloud storage or local caches.

### Parquet Reader (`runhistoryreader` package)

- Implemented in Go (`core/internal/runhistoryreader/reader.go`).
- Uses Rust-based FFI wrapper around Arrow and Parquet (in `ffi` subpackage).
- Supports downloading run history Parquet files from signed URLs obtained via GraphQL API.
- Reader supports step range querying, selective key filtering, and caching.
- Provides thread-safe `GetHistorySteps(ctx, minStep, maxStep)` to retrieve metric rows.
- Supports "live" data incorporation from recent run updates.

### LevelDB/Simple Run Readers

- Not detailed here, but the system supports LevelDB-based history for older runs.

---

## 4. Service Connection and Process Lifecycle

### Service Process

- The `wandb-core` internal background service is a Go process handling file uploads, syncing, and local run state.
- The service process can be started on-demand or managed externally in detached mode via CLI beta core commands.
- Can shut down after configurable idle timeout when no clients are connected.
- The service executable path is resolved via `wandb.util.get_core_path()`.

### ServiceConnection (Python SDK)

- The Python SDK connects to the service process via `ServiceConnection` abstraction in `wandb.sdk.lib.service.service_connection`.
- Supports starting the service process if not running.
- Uses an async client to deliver requests and receive mailbox handles for asynchronous IPC.
- Provides `init_sync()` and `sync()` methods to send respective protobuf requests to the service.
- Registers exit hooks to cleanly teardown the service process.

---

## 5. Summary of Key Classes and Functions

| Concept                  | Code Entity                            | Description                                                           |
|--------------------------|--------------------------------------|-----------------------------------------------------------------------|
| Beta sync CLI command    | `wandb.cli.beta_sync.sync`            | Entry point to offline sync with on-demand service connection.       |
| Service connection       | `ServiceConnection` class             | Manages IPC with wandb-core, runs requests, and lifecycle.           |
| Runsync operation        | `RunSyncOperation` struct             | Coordinates sync of multiple runs concurrently.                       |
| Single run syncer        | `RunSyncer` struct                    | Syncs one `.wandb` file's raw transaction log.                       |
| RunReader                | `RunReader` struct                    | Reads & parses `.wandb` files and extracts run data.                 |
| Parquet History Reader   | `HistoryReader` struct                | Fetches run history data from Parquet files with Rust FFI.           |

---

## 6. Detailed Mermaid Diagram: Natural Language to Code Entities

### Mapping Offline Sync System Components to Code

```mermaid
graph TB
    CLI["wandb beta sync CLI command\n(wandb.cli.beta_sync.sync)"]
    PY_SERVICE_CONN["Python SDK ServiceConnection\n(wandb.sdk.lib.service.service_connection.ServiceConnection)"]
    SERVICE_PROC["wandb-core service process\n(Go binary)"]
    RUNSYNC_OP["RunSyncOperation\n(core/internal/runsync/runsyncoperation.go)"]
    RUNSYNCER["RunSyncer\n(core/internal/runsync/runsyncer.go)"]
    RUNREADER["RunReader\n(core/internal/runsync/runreader.go)"]
    RUNWORK["runwork.RunWork queue\n(core/internal/runwork)"]
    SENDER["stream.Sender\n(core/internal/stream)"]
    BACKEND["W&B Backend (cloud)"]

    CLI -->|Connects| PY_SERVICE_CONN
    PY_SERVICE_CONN -->|IPC calls| SERVICE_PROC
    SERVICE_PROC --> RUNSYNC_OP
    RUNSYNC_OP --> RUNSYNCER
    RUNSYNCER --> RUNREADER
    RUNSYNCER --> RUNWORK
    RUNWORK --> SENDER
    SENDER --> BACKEND
```

---

## 7. Detailed Mermaid Diagram: Run History Reading Stack

```mermaid
graph TB
    HISTORY_READER["HistoryReader\n(core/internal/runhistoryreader/reader.go)"]
    RUST_FFI["Rust FFI Arrow Reader\n(core/internal/runhistoryreader/parquet/ffi)"]
    PARQUET_FILES["Local Parquet Files\n(cached or downloaded)"]
    GRAPHQL_CLIENT["GraphQL Client\n(Get signed URLs)"]
    HTTP_CLIENT["HTTP Client\n(Download Parquet files)"]

    HISTORY_READER --> RUST_FFI
    RUST_FFI --> PARQUET_FILES
    HISTORY_READER --> GRAPHQL_CLIENT
    HISTORY_READER --> HTTP_CLIENT
```

---

## 8. Offline Sync Data Flow Detailed Explanation

- The CLI command scans input paths for `.wandb` run files.
- Authenticates user credentials.
- Establishes a connection to the local `wandb-core` service or starts one if needed.
- Sends a `ServerInitSyncRequest` to initialize sync operation.
- Receives a sync ID and sends `ServerSyncRequest` with the ID and concurrency options.
- The service starts the `RunSyncOperation` with configured syncers per run file.
- Each `RunSyncer` extracts run info from the `.wandb` log using `RunReader`.
- RunReaders open `.wandb` files (transaction logs), parse protobuf-encoded records with retries for live mode.
- RunReaders parse each record and enqueue corresponding upload work to `runwork`.
- `runwork` is a pipeline queue of upload tasks consumed by a `Sender` which uploads data via the service to the backend.
- The syncer monitors completion, reporting status back to the `RunSyncOperation`.
- The service streams periodic sync status responses to the CLI, which displays progress.
- Upon completion or error, the CLI shows synced file markers and run URLs.

---

## 9. RunReader Implementation Highlights

- Opens `.wandb` transaction log files using `transactionlog.Reader`.
- Supports "live" and retry EOF semantics, useful for partial or ongoing runs.
- Extracts the first run record (with metadata like entity, project, run ID).
- Processes all records, detecting run exit records; if missing, emits a synthetic exit with failure code.
- Converts each record into `runwork.WorkImpl` items using a `RecordParser`.
- Thread-safe and designed for robust error handling with custom `SyncError`.

### RunReader Basic Flow

```go
func (r *RunReader) ProcessTransactionLog(ctx context.Context) (err error) {
    defer r.runWork.Close()

    reader, err := r.open()
    if err != nil {
        return err
    }
    defer reader.Close()

    for {
        record, err := r.nextUpdatedRecord(ctx, reader, !r.seenExit)
        if errors.Is(err, io.EOF) {
            return nil
        }
        if err != nil {
            return err
        }

        switch {
        case record.GetExit() != nil:
            r.seenExit = true
            _, err := r.parseAndDoRequest(ctx, "sync-run-exit", record)
            if err != nil {
                return err
            }

        case record.GetRun() != nil && !r.seenRun:
            r.seenRun = true
            err := r.waitForRunRecord(ctx, record)
            if err != nil {
                return err
            }

        default:
            r.parseAndAddWork(record)
        }
    }
}
```

---

## 10. Service Process Startup and Connection

- The service process is launched via the Python `wandb.sdk.lib.service.service_process` module.
- `start()` and `start_detached()` provide synchronous and detached modes.
- The service executable path is resolved by `wandb.util.get_core_path()`, and subprocesses are launched with environment variables.
- The `service_token` mechanism manages authentication tokens and socket connection details.
- Once started, Python SDK obtains a client socket connection to the service and wraps it in `ServiceConnection`.
- `ServiceConnection` exposes async methods `init_sync` and `sync` that send protobuf requests and return mailbox handles to await results.

---

## 11. RunSyncOperation Lifecycle

- Created by `RunSyncOperationFactory`.
- Initialized with a list of run paths and global settings.
- Creates a `RunSyncer` for each run path.
- Calls `Init()` on each RunSyncer to extract run info.
- Plans sync order by grouping RunSyncers by run ID and sorting by start time for resumed runs.
- Runs sync in parallel limited by configured parallelism.
- Collects status and messages to send progress updates.

---

## Reference Summary Table

| Module / Package                         | Description                                                |
|----------------------------------------|------------------------------------------------------------|
| `wandb.cli.beta_sync`                   | Beta CLI sync command implementation                       |
| `wandb.sdk.lib.service.service_connection` | Python class managing IPC connection to service             |
| `core/internal/runsync/runreader.go`   | Go code reading `.wandb` files and parsing run info       |
| `core/internal/runsync/runsyncer.go`   | Sync execution for a single run file                       |
| `core/internal/runsync/runsyncoperation.go` | Manages multiple syncers for multi-run sync operations      |
| `core/internal/runhistoryreader/reader.go` | Reads run history from Parquet files                         |
| `wandb.sdk.lib.service.service_process`| Starts and manages the wandb-core service process          |

---

# Summary

This offline sync and historical run reading subsystem provides a robust and flexible foundation for W&B's offline-first capabilities. It supports syncing arbitrary local run fragments and offline runs back to the backend, enabling advanced multi-run synchronization and resumed-run handling. The runsync Go package implements a methodical, concurrency-aware sync pipeline from reading `.wandb` files into a run work queue and uploading it with live updates. The Python SDK seamlessly connects to the service process to expose this functionality via the CLI and public APIs.

Parquet-based run history reading leverages Rust FFI and GraphQL metadata to efficiently fetch and query run metrics data. Coordinated management of the service process lifecycle ensures smooth startup, IPC, and cleanup of the background sync engine.

Together, these components enable advanced experimental workflows and offline reliability in the W&B platform.

---

Sources:  
- `tests/system_tests/test_core/test_offline_sync_beta.py:1-207`  
- `wandb/cli/beta.py:1-245`  
- `wandb/cli/beta_sync.py:1-217`  
- `core/internal/runsync/runreader.go:1-250`  
- `core/internal/runsync/runsyncer.go:1-252`  
- `core/internal/runsync/runsyncoperation.go:1-213`  
- `core/internal/runhistoryreader/reader.go:1-254`  
- `wandb/sdk/lib/service/service_connection.py:1-205`  
- `wandb/sdk/lib/service/service_process.py:1-167`

---

# Page: Artifacts and Registry

# Artifacts and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_artifacts/test_artifact_public_api.py](tests/system_tests/test_artifacts/test_artifact_public_api.py)
- [tests/system_tests/test_registries/test_registry.py](tests/system_tests/test_registries/test_registry.py)
- [tests/system_tests/test_registries/test_registry_artifacts_public_api.py](tests/system_tests/test_registries/test_registry_artifacts_public_api.py)
- [tests/unit_tests/test_registries/test_utils.py](tests/unit_tests/test_registries/test_utils.py)
- [tools/graphql_codegen/artifacts/artifact_collections.graphql](tools/graphql_codegen/artifacts/artifact_collections.graphql)
- [tools/graphql_codegen/artifacts/artifacts.graphql](tools/graphql_codegen/artifacts/artifacts.graphql)
- [tools/graphql_codegen/artifacts/misc.graphql](tools/graphql_codegen/artifacts/misc.graphql)
- [tools/graphql_codegen/artifacts/registries.graphql](tools/graphql_codegen/artifacts/registries.graphql)
- [wandb/_pydantic/pagination.py](wandb/_pydantic/pagination.py)
- [wandb/apis/public/api.py](wandb/apis/public/api.py)
- [wandb/apis/public/artifacts.py](wandb/apis/public/artifacts.py)
- [wandb/apis/public/registries/_utils.py](wandb/apis/public/registries/_utils.py)
- [wandb/apis/public/registries/registries_search.py](wandb/apis/public/registries/registries_search.py)
- [wandb/apis/public/registries/registry.py](wandb/apis/public/registries/registry.py)
- [wandb/sdk/artifacts/_generated/__init__.py](wandb/sdk/artifacts/_generated/__init__.py)
- [wandb/sdk/artifacts/_generated/fragments.py](wandb/sdk/artifacts/_generated/fragments.py)
- [wandb/sdk/artifacts/_generated/operations.py](wandb/sdk/artifacts/_generated/operations.py)
- [wandb/sdk/artifacts/_validators.py](wandb/sdk/artifacts/_validators.py)
- [wandb/sdk/artifacts/artifact.py](wandb/sdk/artifacts/artifact.py)

</details>



This document provides a high-level overview of the artifact versioning system and the registry feature in Weights & Biases (W&B). The artifact system enables versioned storage, tracking, and lineage of datasets, models, and other ML assets across runs and projects. Registries extend this by organizing artifact collections centrally with access control and artifact type constraints.

For implementation details of the artifact class, manifest system, storage handlers, and Go service components, see the child page [Artifact Management](#4.1). For details on registries, aliases, tags, and policies, see [Registry System](#4.2).

---

## Overview

Artifacts in W&B represent immutable, versioned bundles of files and metadata. Each artifact version is uniquely identified by a content hash and stored in cloud or local storage. Artifacts are grouped into artifact collections (sequences or portfolios) based on usage patterns. Registries are specialized projects that provide governance over collections with fine-grained access and artifact type restrictions.

Artifacts support:
- Versioned datasets, models, and outputs
- Metadata, tags, and human-friendly aliases
- Multiple storage backends (S3, GCS, Azure, local)
- Directed linking between artifacts without data duplication
- TTL policies for automated lifecycle management

Registries facilitate:
- Organizing artifact collections under a governed namespace
- Restricting allowed artifact types
- Setting access controls and visibility levels
- Searching and filtering collections and versioned artifacts

Sources: [wandb/sdk/artifacts/artifact.py:115-149](), [wandb/apis/public/artifacts.py:1-5](), [wandb/apis/public/registries/registry.py:38-46]()

---

## Artifact Architecture

Artifacts are managed through a layered class and storage architecture:

```mermaid
graph TB
    subgraph "Public API Layer"
        Artifact["Artifact<br/>(wandb/sdk/artifacts/artifact.py)"]
        ArtifactCollection["ArtifactCollection<br/>(wandb/apis/public/artifacts.py)"]
        ArtifactType["ArtifactType<br/>(wandb/apis/public/artifacts.py)"]
    end
    
    subgraph "State & Manifest"
        ArtifactState["ArtifactState enum"]
        Manifest["ArtifactManifest<br/>(artifact_manifest.py)"]
        Entry["ArtifactManifestEntry"]
    end
    
    subgraph "Storage Layer"
        StoragePolicy["StoragePolicy<br/>(storage_policies/)"]
        S3Handler["S3 Handler"]
        GCSHandler["GCS Handler"]
        AzureHandler["Azure Handler"]
        LocalHandler["Local Handler"]
    end
    
    subgraph "Validation and TTL"
        Validators["_validators.py<br/>Validation functions"]
        TTL["ArtifactTTL<br/>(artifact_ttl.py)"]
    end
    
    Artifact --> ArtifactState
    Artifact --> Manifest
    Artifact --> Validators
    Artifact --> TTL
    Manifest --> Entry
    
    ArtifactCollection --> Artifact
    ArtifactType --> ArtifactCollection
    
    Entry --> StoragePolicy
    StoragePolicy --> S3Handler
    StoragePolicy --> GCSHandler
    StoragePolicy --> AzureHandler
    StoragePolicy --> LocalHandler
```

The `Artifact` class maintains key identity fields:
- `_name`: Human-readable artifact name with version tag (e.g., `mnist:v0`)
- `_entity` and `_project`: W&B namespace specifying location
- `_source_entity`, `_source_project`, and `_source_name`: For linked artifacts, these refer to the original artifact's location
- `_is_link`: Boolean indicating whether this artifact is a link pointing to another artifact

Sources: [wandb/sdk/artifacts/artifact.py:154-252](), [wandb/sdk/artifacts/artifact.py:553-693]()

---

## Lifecycle and States

Artifacts transition through well-defined states:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Created locally (draft)
    PENDING --> COMMITTED: Logged to server
    COMMITTED --> DELETED: Marked deleted
    DELETED --> [*]
    
    note right of PENDING
       - No server-assigned ID
       - Mutable manifest and content
    end note
    
    note right of COMMITTED
       - Server-assigned unique ID
       - Immutable, versioned
       - Downloadable files
    end note
    
    note right of DELETED
       - Marked as deleted in server
       - Data may persist temporarily
    end note
```

The `ensure_logged` decorator guards properties only valid on logged artifacts, e.g.,

```python
@property
@ensure_logged
def version(self) -> str:
    assert self._version is not None
    return self._version
```

Sources: [wandb/sdk/artifacts/artifact.py:228-244](), [wandb/sdk/artifacts/_validators.py:241-256](), [wandb/sdk/artifacts/artifact_state.py]()

---

## Manifest System

Artifacts use JSON manifests to record file metadata, including checksums and storage URIs:

```mermaid
graph LR
    subgraph "Artifact Manifest"
        ManifestJSON["manifest.json"]
        
        subgraph "Entries"
            Entry1["path: 'model.pkl'<br/>digest: 'abc123'<br/>size: 1024"]
            Entry2["path: 'config.yaml'<br/>digest: 'def456'<br/>size: 256"]
            Entry3["path: 'data/train.csv'<br/>ref: 's3://bucket/key'"]
        end
    end
    
    subgraph "Storage Backends"
        S3["S3 Bucket"]
        GCS["GCS Bucket"]
        Local["Local Filesystem"]
    end
    
    ManifestJSON --> Entry1
    ManifestJSON --> Entry2
    ManifestJSON --> Entry3
    
    Entry1 --> S3
    Entry2 --> GCS
    Entry3 --> S3
```

Entries can be direct files stored by W&B or references to external storage (e.g., S3 URIs). The `ArtifactManifest` class handles deduplication and file metadata management.

Manifests are lazily fetched from the backend via GraphQL queries and then downloaded from storage.

Sources: [wandb/sdk/artifacts/artifact_manifest.py](), [wandb/sdk/artifacts/artifact_manifest_entry.py]()

---

## Manifest Fetching Flow

```mermaid
sequenceDiagram
    participant User
    participant Artifact
    participant GraphQL
    participant Storage
    
    User->>Artifact: request to download artifact
    Artifact->>Artifact: check if manifest cached
    alt Manifest not in cache
        Artifact->>GraphQL: FETCH_ARTIFACT_MANIFEST_GQL
        GraphQL-->>Artifact: manifest URL
        Artifact->>Storage: download manifest.json
        Storage-->>Artifact: manifest contents
        Artifact->>Artifact: parse & cache manifest
    end
    Artifact->>Storage: download files in manifest
    Storage-->>User: files ready
```

Sources: [wandb/sdk/artifacts/artifact.py:1240-1296](), [tools/graphql_codegen/artifacts/artifacts.graphql:181-187]()

---

## GraphQL Schema and Codegen

Artifacts and registries are backed by GraphQL schemas in `tools/graphql_codegen/artifacts/`. Operations and fragments are auto-generated via `ariadne-codegen` into:

- `operations.py` — query and mutation strings
- `fragments.py` — Pydantic models for GraphQL fragments
- `input_types.py` — GraphQL mutation input models

```mermaid
graph TB
    subgraph "GraphQL Schema"
        ArtifactsGQL["artifacts.graphql"]
        CollectionsGQL["artifact_collections.graphql"]
        RegistriesGQL["registries.graphql"]
    end
    
    subgraph "Code Generation"
        Ariadne["ariadne-codegen tool"]
    end
    
    subgraph "Generated Code"
        Operations["operations.py"]
        Fragments["fragments.py"]
        InputTypes["input_types.py"]
    end
    
    subgraph "SDK Usage"
        ArtifactClass["Artifact class"]
        ArtifactCollectionClass["ArtifactCollection class"]
        RegistryClass["Registry class"]
    end
    
    ArtifactsGQL --> Ariadne
    CollectionsGQL --> Ariadne
    RegistriesGQL --> Ariadne
    
    Ariadne --> Operations
    Ariadne --> Fragments
    Ariadne --> InputTypes
    
    Operations --> ArtifactClass
    Fragments --> ArtifactClass
    Operations --> ArtifactCollectionClass
    Operations --> RegistryClass
```

Key fragments include `ArtifactFragment`, `ArtifactMembershipFragment`, `ArtifactCollectionFragment`, and `RegistryFragment`.

Sources: [tools/graphql_codegen/artifacts/artifacts.graphql:27-58](), [wandb/sdk/artifacts/_generated/fragments.py:72-102]()

---

## Artifact Fetching Strategies

Artifacts can be fetched using three primary GraphQL query paths depending on server capabilities:

```mermaid
graph TD
    Start["Fetch Artifact"]
    CheckMethod{"Fetch Method?"}
    
    Start --> CheckMethod
    
    CheckMethod -->|"By ID"| FromID["Artifact._from_id()<br/>ARTIFACT_BY_ID_GQL"]
    CheckMethod -->|"By Name (membership)"| FromMembership["Artifact._membership_from_name()<br/>ARTIFACT_MEMBERSHIP_BY_NAME_GQL"]
    CheckMethod -->|"By Name (legacy)"| FromName["Artifact._from_name()<br/>ARTIFACT_BY_NAME_GQL"]
    
    FromMembership -->|"If supported"| UseMembership["Use membership path"]
    FromName -->|"Fallback"| UseLegacy["Use legacy path"]
    
    FromID --> ParseResponse["Parse GraphQL response"]
    UseMembership --> ParseResponse
    UseLegacy --> ParseResponse
    
    ParseResponse --> CreateArtifact["Create and cache Artifact instance"]
    CreateArtifact --> Cache["Store in instance cache"]
    Cache --> Return["Return Artifact"]
```

The membership query path is preferred because it scopes aliases per membership and handles linked artifacts naturally, avoiding unnecessary queries.

Sources: [wandb/sdk/artifacts/artifact.py:256-346]()

---

## Artifact Collections

Artifacts belong to collections which group versions or related artifacts.

| Collection Type      | Description                                  | Use Case                    |
|---------------------|----------------------------------------------|-----------------------------|
| `ArtifactSequence`      | Ordered versions of the same artifact        | Typical dataset or model versioning |
| `ArtifactPortfolio`     | Group of linked artifacts from multiple sources | Registries and cross-project grouping |

```mermaid
graph TB
    subgraph "ArtifactSequence"
        Seq["my-dataset"]
        V0["v0"]
        V1["v1"]
        V2["v2"]
        
        Seq --> V0
        Seq --> V1
        Seq --> V2
    end
    
    subgraph "ArtifactPortfolio"
        Portfolio["production-models"]
        Link1["model-a:v5<br/>(linked)"]
        Link2["model-b:v3<br/>(linked)"]
        Link3["model-c:v1<br/>(linked)"]
        
        Portfolio --> Link1
        Portfolio --> Link2
        Portfolio --> Link3
    end
    
    V2 -.->|"linked to"| Link1
```

The `ArtifactCollection` class exposes properties for editing name, description, tags, and type (sequences only), and supports saving and deleting collections.

Sources: [wandb/apis/public/artifacts.py:368-703](), [tools/graphql_codegen/artifacts/artifact_collections.graphql:1-144]()

---

## Pagination and Iterators

W&B uses relay-style cursor pagination in the public API iterators:

```mermaid
graph LR
    subgraph "Iterators"
        ArtifactTypes["ArtifactTypes<br/>(RelayPaginator)"]
        ArtifactCollections["ArtifactCollections<br/>(SizedRelayPaginator)"]
        Artifacts["Artifacts<br/>(SizedRelayPaginator)"]
    end
    
    subgraph "Base Classes"
        RelayPaginator["RelayPaginator<br/>(cursor-based)"]
        SizedRelayPaginator["SizedRelayPaginator"]
    end
    
    ArtifactTypes --> RelayPaginator
    ArtifactCollections --> SizedRelayPaginator
    Artifacts --> SizedRelayPaginator
    
    SizedRelayPaginator --> RelayPaginator
```

Iterator classes implement:
- `_update_response()` to fetch next page results via GraphQL
- `_convert(node)` to convert GraphQL nodes to Python SDK objects
- `last_response` caching

Sources: [wandb/apis/public/artifacts.py:114-163](), [wandb/apis/public/artifacts.py:713-825]()

---

## Registry System

Registries are specialized W&B projects prefixed with `wandb-registry-` that provide centralized management of artifact collections.

```mermaid
graph TB
    subgraph "Organization"
        Org["acme-corp"]
        
        subgraph "Registry Projects"
            RegModel["wandb-registry-models"]
            RegDataset["wandb-registry-datasets"]
        end
        
        subgraph "Regular Projects"
            Proj1["project-a"]
            Proj2["project-b"]
        end
    end
    
    subgraph "Registry: models"
        Visibility["Visibility:<br/>organization/restricted"]
        AllowedTypes["Allowed Types:<br/>['model', 'model-card']"]
        
        subgraph "Collections (Portfolios)"
            Coll1["resnet50"]
            Coll2["gpt-model"]
        end
        
        subgraph "Linked Artifacts"
            Link1["project-a/model:v5"]
            Link2["project-a/model:v8"]
            Link3["project-b/model:v2"]
        end
    end
    
    RegModel --> Visibility
    RegModel --> AllowedTypes
    RegModel --> Coll1
    RegModel --> Coll2
    
    Coll1 --> Link1
    Coll1 --> Link2
    Coll2 --> Link3
    
    Link1 -.->|"source artifact links"| Proj1
    Link2 -.->|"source artifact links"| Proj1
    Link3 -.->|"source artifact links"| Proj2
```

The `Registry` class maintains two copies of data—`_saved` reflecting server state and `_current` for local edits—with automatic change tracking and persistence via `save()`.

Sources: [wandb/apis/public/registries/registry.py:38-112](), [wandb/sdk/artifacts/_models/registry.py:19-107]()

---

## Managing Registries

```mermaid
sequenceDiagram
    participant User
    participant Api
    participant Registry
    participant GraphQL
    
    User->>Api: create_registry(name, visibility)
    Api->>GraphQL: UPSERT_REGISTRY_GQL
    GraphQL-->>Api: Registry created
    Api->>Registry: instantiate Registry object
    
    User->>Registry: modify description, artifact_types
    User->>Registry: save()
    Registry->>GraphQL: UPSERT_REGISTRY_GQL (update)
    GraphQL-->>Registry: confirmation
    
    User->>Registry: delete()
    Registry->>GraphQL: DELETE_REGISTRY_GQL
    GraphQL-->>Registry: success
```

Registries can restrict artifact types:
- `allow_all_artifact_types=True`: Accept any type
- `allow_all_artifact_types=False`: Only allow types in `artifact_types`

Removing saved artifact types is disallowed to maintain consistency.

Sources: [wandb/apis/public/registries/registry.py:221-292](), [wandb/apis/public/registries/_freezable_list.py]()

---

## Searching Registries

Registries support nested iterators for searching collections and versions with filters:

```mermaid
graph TB
    Registries["Registries"]
    Collections["Collections"]
    Versions["Versions"]
    
    Registries -->|collections(filter)| Collections
    Registries -->|versions(filter)| Versions
    Collections -->|versions(filter)| Versions
    
    subgraph Filters Example
        F1["{'name': 'model-registry'}"]
        F2["{'tags': {'$in': ['prod']}}"]
        F3["{'state': 'COMMITTED'}"]
    end
```

Usage example:

```python
registries = api.registries(
     organization="acme-corp",
     filter={"name": {"$regex": "model.*"}}
)
collections = registries.collections(filter={"tags": {"$in": ["production"]}})
versions = collections.versions(filter={"state": "COMMITTED"})
```

Sources: [wandb/apis/public/registries/registries_search.py:35-312](), [tools/graphql_codegen/artifacts/registries.graphql:1-165]()

---

## Aliases and Tags

### Aliases

Aliases are user-friendly mutable names pointing to immutable artifact versions, e.g., `latest`, `production`.

```mermaid
graph LR
    subgraph "Artifact Sequence: my-model"
        V0["v0<br/>digest: abc123"]
        V1["v1<br/>digest: def456"]
        V2["v2<br/>digest: ghi789"]
    end
    
    subgraph "Aliases"
        Latest["latest"]
        Prod["production"]
        Staging["staging"]
    end
    
    Latest -.->|"points to"| V2
    Prod -.->|"points to"| V1
    Staging -.->|"points to"| V1
    
    V2 -->|"immutable version"| V2
```

Aliases can be added or removed at the artifact or collection level. Version aliases like `v0` are system-generated and immutable.

Sources: [wandb/sdk/artifacts/artifact.py:946-989](), [wandb/sdk/artifacts/_validators.py:119-132]()

### Tags

Tags organize artifacts and collections for easy filtering and classification:

```python
artifact.tags = ["experiment-a", "baseline"]
collection.tags = ["production", "verified"]
```

Tag names must match the regex pattern `^[-\w]+( +[-\w]+)*$`.

Sources: [wandb/sdk/artifacts/artifact.py:968-989](), [wandb/sdk/artifacts/_validators.py:149-169]()

---

## TTL (Time to Live) Policies

Artifacts support TTL policies to automate artifact lifecycle and deletion:

```mermaid
stateDiagram-v2
    [*] --> NoTTL: Default (no TTL)
    NoTTL --> Inherited: Inherit team TTL
    NoTTL --> Custom: User custom TTL set
    Inherited --> Custom: Override with custom
    Custom --> NoTTL: Disable TTL (None)
    Custom --> Inherited: Switch to inherit
    
    note right of NoTTL
      ttl_duration_seconds = None
      ttl_is_inherited = False
    end note
    
    note right of Inherited
      ttl_duration_seconds = team default
      ttl_is_inherited = True
    end note
    
    note right of Custom
      ttl_duration_seconds = user-specified
      ttl_is_inherited = False
    end note
```

Example usage:

```python
from datetime import timedelta
from wandb.sdk.artifacts.artifact_ttl import ArtifactTTL

artifact.ttl = timedelta(days=30)          # Set custom TTL
artifact.ttl = ArtifactTTL.INHERIT         # Inherit team TTL
artifact.ttl = None                         # Disable TTL
```

Restrictions:
- TTL cannot be set on link artifacts (must set on source)
- TTL cannot be applied to `wandb-history` artifacts
- TTL durations must be positive

Sources: [wandb/sdk/artifacts/artifact.py:884-945](), [wandb/sdk/artifacts/artifact_ttl.py](), [wandb/sdk/artifacts/_validators.py:227-234]()

---

## Artifact Linking

Linking allows artifacts in different collections or registries to reference the same underlying data immutably without duplication.

```mermaid
graph TB
    subgraph "Source Project: training"
        SourceSeq["Sequence: my-model"]
        SourceV3["v3 (source)<br/>_is_link=False"]
        SourceSeq --> SourceV3
    end
    
    subgraph "Target Project: model-registry"
        Portfolio["Portfolio: production"]
        LinkV1["v1 (link artifact)<br/>_is_link=True"]
        Portfolio --> LinkV1
    end
    
    LinkV1 -.->|"points to source artifact"| SourceV3
    
    subgraph "Link Artifact Metadata"
        LinkProps["_entity: model-registry<br/>_project: model-registry<br/>_name: production:v1<br/>_source_entity: training<br/>_source_project: training<br/>_source_name: my-model:v3"]
    end
    
    LinkV1 --> LinkProps
```

The `_is_link` flag is computed based on comparing artifact location and naming fields.

Properties behave as follows:

| Property             | Linked Artifact Behavior           | Source Artifact Behavior       |
|----------------------|----------------------------------|-------------------------------|
| `entity`, `project`, `name` | Returns link's project and name | Returns original project and name |
| `source_entity`, `source_project`, `source_name` | Returns original artifact | Returns self                   |
| `is_link`             | `True`                          | `False`                       |
| `source_artifact`     | Returns source artifact           | Returns self                   |
| `linked_artifacts`    | Empty list                       | List of all link artifacts     |

Links are created using the GraphQL mutation `link_artifact`:

```python
run.link_artifact(
    artifact=artifact,
    target_path="entity/registry-project/collection:alias"
)
```

Sources: [wandb/sdk/artifacts/artifact.py:432-446](), [wandb/sdk/artifacts/artifact.py:686-736](), [tools/graphql_codegen/artifacts/artifacts.graphql:292-306]()

---

## Validation System

W&B enforces strict validation on artifact metadata through the `_validators.py` module.

Validation highlights:

| Validator               | Purpose                         | Rules                                                              |
|-------------------------|---------------------------------|-------------------------------------------------------------------|
| `validate_artifact_name()` | Validate artifact names          | Max 128 chars, no `/` characters                                  |
| `validate_artifact_type()` | Validate artifact type strings   | No reserved prefixes (e.g. `wandb-`), max length check           |
| `validate_project_name()`  | Validate project/registry names  | No invalid URI chars, max length 128                              |
| `validate_aliases()`       | Validate alias names             | No `/` or `:` characters                                          |
| `validate_tags()`          | Validate tags                   | Regex pattern `^[-\w]+( +[-\w]+)*$`                              |
| `validate_metadata()`      | Validate metadata dict          | Max 100 keys, JSON-compatible values                             |

Reserved prefixes:
- `wandb-` reserved for internal artifact types
- Projects starting with `wandb-registry-` indicate registries
- `job` is a reserved type; users cannot set it

Two decorators enforce correct state usage:

- `@ensure_logged`: Methods and properties that require the artifact be logged
- `@ensure_not_finalized`: Methods to prevent modification after artifact finalized

Sources: [wandb/sdk/artifacts/_validators.py:65-234](), [wandb/sdk/artifacts/_validators.py:171-200]()

---

## Public API Relationships

```mermaid
graph TB
    Api["wandb.Api<br/>(Public API Entry)"]
    
    subgraph "Types Layer"
        ArtifactTypes["ArtifactTypes<br/>(iterable of types)"]
        ArtifactType["ArtifactType<br/>(single type)"]
    end
    
    subgraph "Collections Layer"
        ArtifactCollections["ArtifactCollections<br/>(iterable of collections)"]
        ArtifactCollection["ArtifactCollection<br/>(single collection)"]
    end
    
    subgraph "Artifact Versions"
        Artifacts["Artifacts<br/>(iterable of versions)"]
        Artifact["Artifact<br/>(single version)"]
        RunArtifacts["RunArtifacts (input/output)"]
    end
    
    subgraph "Registries"
        Registries["Registries<br/>(iterable)"]
        Registry["Registry<br/>(single)"]
        Collections["Collections in registry"]
        Versions["Versions in registry collections"]
    end
    
    Api --> ArtifactTypes
    Api --> Registries
    Api --> Registry
    
    ArtifactTypes --> ArtifactType
    ArtifactType --> ArtifactCollections
    ArtifactCollections --> ArtifactCollection
    ArtifactCollection --> Artifacts
    Artifacts --> Artifact
    
    Registry --> Collections
    Registry --> Versions
    Registries --> Collections
    Registries --> Versions
    Collections --> Artifact
    Versions --> Artifact
```

Usage examples:

```python
# Working with artifact types and collections
artifact_type = api.artifact_type("dataset", "my-project")
collections = artifact_type.collections()
collection = artifact_type.collection("my-dataset")

# Direct artifact access
artifact = api.artifact("entity/project/artifact:v0")

# Run-related artifacts (inputs and outputs)
run = api.run("entity/project/run_id")
output_artifacts = run.logged_artifacts()
input_artifacts = run.used_artifacts()

# Registry access and search
registry = api.registry("models", organization="acme-corp")
collections = registry.collections(filter={"tags": {"$in": ["prod"]}})
```

Sources: [wandb/apis/public/artifacts.py:165-273](), [wandb/apis/public/artifacts.py:368-703](), [wandb/apis/public/artifacts.py:713-825]()

---

## Storage Integration

Artifact storage uses a multi-backend architecture with pluggable `StoragePolicy` implementations to access various storage types.

```mermaid
graph TB
    subgraph "Storage Policy Layer"
        Policy["StoragePolicy<br/>(make_storage_policy)"]
    end
    
    subgraph "Handler Registry"
        Registry["StorageHandler Registry"]
        S3Handler["S3Handler<br/>s3://"]
        GCSHandler["GCSHandler<br/>gs://"]
        AzureHandler["AzureHandler<br/>azure://"]
        HTTPHandler["HTTPHandler<br/>http://"]
        LocalHandler["LocalFileHandler<br/>file://"]
        RefHandler["WBReferenceHandler<br/>wandb-artifact://"]
    end
    
    subgraph "Operations"
        Store["store_path()<br/>Upload file"]
        Load["load_path()<br/>Download file"]
        StoreBatch["store_file_batch()<br/>Batch upload"]
    end
    
    Policy --> Registry
    Registry --> S3Handler
    Registry --> GCSHandler
    Registry --> AzureHandler
    Registry --> HTTPHandler
    Registry --> LocalHandler
    Registry --> RefHandler
    
    S3Handler --> Store
    S3Handler --> Load
    GCSHandler --> Store
    GCSHandler --> Load
    
    Store --> StoreBatch
```

Storage handler selection resolves by URI scheme (e.g., `s3://`, `gs://`). Reference artifacts can point to external storage locations instead of duplicating data.

Sources: [wandb/sdk/artifacts/storage_handlers/](), [wandb/sdk/artifacts/storage_policies/](), [wandb/sdk/artifacts/_factories.py]()

---

## Artifact Instance Caching

The SDK maintains caches to avoid redundant artifact fetches:

```python
# Cache by server ID
artifact_instance_cache: dict[str, Artifact] = {}

# Cache by client-assigned draft ID
artifact_instance_cache_by_client_id: dict[str, Artifact] = {}
```

Fetching by server ID first checks cache, then queries backend if needed. This optimizes performance especially for repeated artifact accesses.

Sources: [wandb/sdk/artifacts/artifact.py:256-282](), [wandb/sdk/artifacts/artifact_instance_cache.py]()

---

## Incremental Artifact Versions (Drafts)

New artifact versions can be created incrementally as draft copies of existing committed artifacts:

```python
artifact = run.use_artifact("my-dataset:v5")
draft = artifact.new_draft()
draft.add_file("new_file.csv")
run.log_artifact(draft)  # commits as v6
```

The draft:
- Copies the manifest from the source artifact
- Has no server-assigned ID (pending state)
- Points back to source entity/project for proper lineage tracking

Sources: [wandb/sdk/artifacts/artifact.py:518-551]()

---

## File Download Process

Artifact file downloads happen lazily on first access:

```mermaid
sequenceDiagram
    participant User
    participant Artifact
    participant Manifest
    participant Entry
    participant Storage
    
    User->>Artifact: download()
    Artifact->>Manifest: get files
    loop For each manifest entry
        Manifest->>Entry: get entry details
        Entry->>Storage: download file (root, skip_cache)
        
        alt Cache hit
            Storage-->>Entry: local path
        else
            Storage->>Storage: fetch from backend/cloud
            Storage-->>Entry: local path
        end
        
        Entry-->>Manifest: file path
    end
    Manifest-->>Artifact: all files downloaded
    Artifact-->>User: root directory path
```

Users can specify the download root location and whether to skip local cache when downloading.

Sources: [wandb/sdk/artifacts/artifact.py:1435-1625](), [wandb/sdk/artifacts/artifact_manifest_entry.py]()

---

## GraphQL Query and Mutation Summary

### Queries

| Query Name                 | Purpose                            | Reported Fields                       |
|----------------------------|----------------------------------|-------------------------------------|
| `ARTIFACT_BY_ID_GQL`       | Fetch artifact by unique ID       | ID, digest, size, state, aliases    |
| `ARTIFACT_BY_NAME_GQL`     | Fetch artifact by name (legacy)   | Same as above                       |
| `ARTIFACT_MEMBERSHIP_BY_NAME_GQL` | Fetch by membership (new preferred) | Version index, aliases, artifact  |
| `PROJECT_ARTIFACTS_GQL`    | List artifacts within a collection | Pagination, filtering, ordering    |
| `FETCH_ARTIFACT_MANIFEST_GQL` | Fetch URL for artifact manifest  | Current manifest download URL       |
| `FETCH_LINKED_ARTIFACTS_GQL`| Retrieve all linked artifacts    | Artifact memberships, aliases       |

### Mutations

| Mutation Name              | Purpose                           | Key Input Fields                  |
|----------------------------|---------------------------------|---------------------------------|
| `UPDATE_ARTIFACT_GQL`      | Update metadata and TTL          | Description, metadata, TTL       |
| `ADD_ALIASES_GQL`          | Add alias names                  | Artifact ID, list of aliases     |
| `DELETE_ALIASES_GQL`       | Remove aliases                  | Artifact ID, list of aliases     |
| `LINK_ARTIFACT_GQL`        | Create an artifact link          | Artifact ID, target path         |
| `UNLINK_ARTIFACT_GQL`      | Remove a link                    | Artifact ID, portfolio name      |
| `DELETE_ARTIFACT_GQL`      | Delete an artifact version       | Artifact ID                     |

Sources: [wandb/sdk/artifacts/_generated/operations.py:1-1600](), [tools/graphql_codegen/artifacts/artifacts.graphql:1-307]()

---

This page provides a structured, high-level introduction to W&B's artifacts and registry systems. For detailed code explanations, usage examples, and implementation details, consult the linked child pages:
- [Artifact Management](#4.1)
- [Registry System](#4.2)

---

**Sources:**
- wandb/sdk/artifacts/artifact.py:1-182,128-346,432-446,518-551,884-945,946-989,1240-1296,1435-1625
- wandb/apis/public/artifacts.py:1-212,368-703,713-825
- wandb/sdk/artifacts/_validators.py:65-132,149-169,171-234,241-274
- wandb/sdk/artifacts/artifact_manifest.py
- wandb/sdk/artifacts/artifact_manifest_entry.py
- wandb/apis/public/registries/registry.py:36-112,221-292
- wandb/apis/public/registries/registries_search.py:1-202
- wandb/sdk/artifacts/_generated/operations.py:1-300
- wandb/sdk/artifacts/_generated/fragments.py:14-102
- tools/graphql_codegen/artifacts/artifacts.graphql:1-307

---

# Page: Artifact Management

# Artifact Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pkg/artifacts/manifest.go](core/pkg/artifacts/manifest.go)
- [core/pkg/artifacts/manifest_test.go](core/pkg/artifacts/manifest_test.go)
- [core/pkg/artifacts/saver.go](core/pkg/artifacts/saver.go)
- [core/pkg/artifacts/saver_test.go](core/pkg/artifacts/saver_test.go)
- [tests/system_tests/test_artifacts/test_gqlutils.py](tests/system_tests/test_artifacts/test_gqlutils.py)
- [tests/system_tests/test_artifacts/test_wandb_artifacts.py](tests/system_tests/test_artifacts/test_wandb_artifacts.py)
- [tests/system_tests/test_artifacts/test_wandb_artifacts_api.py](tests/system_tests/test_artifacts/test_wandb_artifacts_api.py)
- [tests/system_tests/test_artifacts/test_wandb_artifacts_full.py](tests/system_tests/test_artifacts/test_wandb_artifacts_full.py)
- [tests/system_tests/test_artifacts/test_wandb_run_artifacts.py](tests/system_tests/test_artifacts/test_wandb_run_artifacts.py)
- [tests/unit_tests/test_artifacts/test_references_gcs.py](tests/unit_tests/test_artifacts/test_references_gcs.py)
- [tests/unit_tests/test_artifacts/test_storage.py](tests/unit_tests/test_artifacts/test_storage.py)
- [tests/unit_tests/test_artifacts/test_wandb_artifacts.py](tests/unit_tests/test_artifacts/test_wandb_artifacts.py)
- [wandb/sdk/artifacts/_gqlutils.py](wandb/sdk/artifacts/_gqlutils.py)
- [wandb/sdk/artifacts/_internal_artifact.py](wandb/sdk/artifacts/_internal_artifact.py)
- [wandb/sdk/artifacts/artifact_file_cache.py](wandb/sdk/artifacts/artifact_file_cache.py)
- [wandb/sdk/artifacts/artifact_manifest.py](wandb/sdk/artifacts/artifact_manifest.py)
- [wandb/sdk/artifacts/artifact_manifest_entry.py](wandb/sdk/artifacts/artifact_manifest_entry.py)
- [wandb/sdk/artifacts/artifact_manifests/artifact_manifest_v1.py](wandb/sdk/artifacts/artifact_manifests/artifact_manifest_v1.py)
- [wandb/sdk/artifacts/storage_handlers/azure_handler.py](wandb/sdk/artifacts/storage_handlers/azure_handler.py)
- [wandb/sdk/artifacts/storage_handlers/gcs_handler.py](wandb/sdk/artifacts/storage_handlers/gcs_handler.py)
- [wandb/sdk/artifacts/storage_handlers/http_handler.py](wandb/sdk/artifacts/storage_handlers/http_handler.py)
- [wandb/sdk/artifacts/storage_handlers/local_file_handler.py](wandb/sdk/artifacts/storage_handlers/local_file_handler.py)
- [wandb/sdk/artifacts/storage_handlers/s3_handler.py](wandb/sdk/artifacts/storage_handlers/s3_handler.py)
- [wandb/sdk/artifacts/storage_handlers/wb_artifact_handler.py](wandb/sdk/artifacts/storage_handlers/wb_artifact_handler.py)
- [wandb/sdk/artifacts/storage_handlers/wb_local_artifact_handler.py](wandb/sdk/artifacts/storage_handlers/wb_local_artifact_handler.py)
- [wandb/sdk/artifacts/storage_policies/_factories.py](wandb/sdk/artifacts/storage_policies/_factories.py)
- [wandb/sdk/artifacts/storage_policies/_multipart.py](wandb/sdk/artifacts/storage_policies/_multipart.py)
- [wandb/sdk/artifacts/storage_policies/wandb_storage_policy.py](wandb/sdk/artifacts/storage_policies/wandb_storage_policy.py)
- [wandb/sdk/artifacts/storage_policy.py](wandb/sdk/artifacts/storage_policy.py)

</details>



## Purpose and Scope

This page explains the internal implementation and management of artifacts in Weights & Biases (wandb). It covers the `Artifact` class, artifact lifecycle states, the manifest system that tracks artifact contents, storage policies and handlers for diverse backends, the local file cache, and the Go-side components responsible for efficiently saving and downloading artifacts. This is critical for understanding how wandb handles versioned datasets, models, and related files with scalable backend support.

## Artifact Class and Lifecycle States

The central user-facing class for artifact management is `Artifact` (defined primarily in `wandb/sdk/artifacts/artifact.py`). An `Artifact` represents a named, versioned collection of files and metadata stored in the W&B system.

### Lifecycle States

Artifacts move through distinct lifecycle states managed by the `ArtifactState` enumeration:

- **OPEN (Draft)** — The artifact is being constructed; files can be added or removed.
- **COMMITTED** — The artifact has been fully logged but not yet finalized.
- **FINALIZED** — The artifact is immutable and safely stored in backend.

Transitioning from OPEN to FINALIZED involves validation and uploading all contents and manifests to backend.

Access to certain properties and methods is gated by state: for example, attempting to modify a finalized artifact raises `ArtifactFinalizedError`. Unlogged artifacts throw `ArtifactNotLoggedError` on access to backend-dependent attributes.

### Key Attributes and Methods

- `artifact.manifest`: Tracks the included files as `ArtifactManifestEntry` instances.
- `artifact.add_file()`, `artifact.add_dir()`, `artifact.add_reference()`: Methods to add files or references to external storage.
- `artifact.finalize()`: Closes the artifact for modifications.
- `artifact.save()`, `artifact.wait()`: Persist the artifact to backend, wait for completion.
- `artifact.download(root_path)`: Retrieves artifact contents to local disk.
- Tags and aliases management for version control and registry integration.

Artifacts internally use `InternalArtifact` to handle lower-level state and backend communication.

### Diagram: Artifact Lifecycle and Key Code Entities

```mermaid
stateDiagram-v2
    [*] --> OPEN: new Artifact()
    OPEN --> COMMITTED: artifact.save()
    COMMITTED --> FINALIZED: artifact.finalize()

    note right of OPEN
      - add_file()
      - add_reference()
      - new_file()
    end note

    note right of COMMITTED
      - upload files
      - upload manifest
    end note

    note right of FINALIZED
      - read-only
      - download()
      - use in runs
    end note

    class Artifact {
      +manifest: ArtifactManifest
      +add_file()
      +add_reference()
      +finalize()
      +save()
      +download()
    }
    class InternalArtifact
    Artifact --> InternalArtifact
```

Sources: [tests/system_tests/test_artifacts/test_wandb_artifacts.py:17-181](), [wandb/sdk/artifacts/artifact.py:100-250]() (implied from codebase)

---

## Manifest System: Tracking Artifact Contents

Each artifact maintains a manifest that records all files and references it contains. The manifest is represented by the `ArtifactManifest` class (in `wandb/sdk/artifacts/artifact_manifest.py`) and contains `ArtifactManifestEntry` objects (defined in `wandb/sdk/artifacts/artifact_manifest_entry.py`).

### ArtifactManifestEntry

Each manifest entry describes one file or reference with fields:

- `path`: Logical path within the artifact (normalized relative path)
- `digest`: Content checksum (MD5 or XXH128 base64-encoded digest)
- `ref`: Optional reference URI (e.g., s3:// URL) if file is stored externally
- `size`: File size in bytes
- `birth_artifact_id`: Artifact ID where the file first appeared (for provenance tracking)
- `extra`: Metadata dictionary (e.g., digest algorithm tag)
- `local_path`: Local system path during artifact creation phase (optional)
- `skip_cache`: Flag to skip caching for the file on download

Entries support validation and automatic size inference from local_path. Downloading an entry delegates to the underlying storage policy using cached data or fetching fresh copies.

### Manifest Storage & Serialization

Manifest data is serialized both as JSON and protobuf structures for communication between Python and Go services. If too large, manifests can be stored as gzipped files and loaded on the Go side.

The Go-side struct `Manifest` mirrors this and contains the manifest version, storage policy, storage config, and a mapping of path strings to `ManifestEntry`. Utilities for reading and writing manifests with gzip compression are implemented (`ManifestContentsFromFile`, `WriteToFile`).

### Diagram: Artifact Manifest Structure and Relation to Entries

```mermaid
classDiagram
    class ArtifactManifest {
        +Version: int32
        +StoragePolicy: string
        +StoragePolicyConfig: dict
        +Contents: map[string]ManifestEntry
        +WriteToFile(dir) (filename, digest, size)
        +GetManifestEntryFromArtifactFilePath(path) ManifestEntry
    }

    class ArtifactManifestEntry {
        +path: string
        +digest: string
        +ref: string?
        +size: int64
        +birthArtifactID: string?
        +skipCache: bool
        +extra: map[string]any
        +download(root, skipCache) string
    }

    ArtifactManifest "1" --> "*" ArtifactManifestEntry
```

Sources: [wandb/sdk/artifacts/artifact_manifest.py:27-92](), [wandb/sdk/artifacts/artifact_manifest_entry.py:42-190]()

---

## Storage Policies and Handlers

The system separates *storage policies* from *storage handlers* enabling flexible management of where and how artifact files are stored.

### StoragePolicy Interface

The abstract `StoragePolicy` interface defines methods for storing and loading files or references.

- `load_file(artifact, manifest_entry, dest_path) -> local_path`
- `store_reference(artifact, path, name, checksum, max_objects) -> List[ArtifactManifestEntry]`
- `load_reference(manifest_entry, local, dest_path)`
- `config() -> dict`

### WandbStoragePolicy Implementation

The main production implementation is `WandbStoragePolicy` (`wandb/sdk/artifacts/storage_policies/wandb_storage_policy.py`). It coordinates:

- File caching via `ArtifactFileCache`
- HTTP session management for downloads
- `MultiHandler` to dispatch based on URI schemes
- Use of internal W&B authentication tokens
- Multipart download logic for large files (parallel chunk download)

File fetch flow:

1. Check local cache for file by digest (MD5/XXH128)
2. If cache miss, fetch via HTTP(s) or other protocol using appropriate storage handler
3. Write file to cache location
4. Return local path to caller

Reference storing uses delegated storage handlers that handle specific URI schemes.

### Diagram: Storage Policy and Handler Dispatch

```mermaid
classDiagram
    class StoragePolicy {
      <<interface>>
      +load_file(artifact, manifest_entry, dest_path)
      +store_reference(artifact, path, name, checksum, max_objects)
      +load_reference(manifest_entry, local, dest_path)
      +config()
    }

    class WandbStoragePolicy {
      -_cache: ArtifactFileCache
      -_session: requests.Session
      -_handler: MultiHandler
      +load_file()
      +store_reference()
      +load_reference()
    }

    class MultiHandler {
      -handlers: list[StorageHandler]
      -default_handler: StorageHandler
      +store_path()
      +load_path()
    }

    StoragePolicy <|.. WandbStoragePolicy
    WandbStoragePolicy --> MultiHandler
```

Sources: [wandb/sdk/artifacts/storage_policies/wandb_storage_policy.py:25-189](), [wandb/sdk/artifacts/storage_policy.py:1-70]()

### Storage Handlers

Handlers implement low-level file interactions with various storage backends. They adhere to the interface:

- `can_handle(parsed_url) -> bool`
- `load_path(manifest_entry, local) -> URI or local path`
- `store_path(artifact, path, ...) -> List[ArtifactManifestEntry]`

Implemented handlers include:

| Handler               | Scheme / Protocols                               | Description                        |
|-----------------------|-------------------------------------------------|----------------------------------|
| `S3Handler`            | `s3://`                                        | AWS S3 storage via boto3          |
| `GCSHandler`           | `gs://`                                        | Google Cloud Storage              |
| `AzureHandler`         | Azure Blob storage (detects *.blob.core.windows.net domains) | Azure blob storage               |
| `HTTPHandler`          | `http://`, `https://`                          | HTTP server downloads             |
| `LocalFileHandler`     | `file://`                                      | Local file system                 |
| `WBArtifactHandler`    | `wandb-artifact://`                            | References to other W&B artifacts |
| `WBLocalArtifactHandler` | `wandb-local-artifact://`                      | References to local artifacts     |

Each handler manages cache integration, file validation (size, digest or etag), and storage-specific upload/download API calls.

### S3 Handler Example Details

- Initializes boto3 resource lazily with possible custom endpoint config
- Supports object versioning and ETag-based integrity check
- Downloads files to cache location transparently
- Stores references by parsing bucket/key/version and validates ETag correctness
- Raises `FileNotFoundError` if object or expected version missing

Detailed multipart upload support exists in the storage policy (not the handler) with large file upload splitting.

Sources: [wandb/sdk/artifacts/storage_handlers/s3_handler.py]()

---

## Artifact File Cache

Caching downloaded artifact files locally avoids redundant network I/O and speeds up artifact usage.

The `ArtifactFileCache` class (`wandb/sdk/artifacts/artifact_file_cache.py`) implements:

- Directory hierarchy inside W&B cache directory (`~/.cache/wandb/artifacts/obj/{algorithm}/{digest_prefix}/{digest}`)
- Cache key by digest or URL+ETag for references
- Methods like `check_digest_obj_path` and `check_etag_obj_path`, returning:
  - Local path for cache file
  - Cache hit boolean
  - Opener context manager for writing atomically to cache

Cache cleanup logic evicts least recently used files and optionally removes temporary unfinished files.

During download by the storage policy or handlers:
1. Cache checked before network fetching
2. Cache path returned if hit and valid
3. Otherwise, the file is streamed into a temporary cache file, then moved into place

The cache supports skipping via override flags.

Sources: [wandb/sdk/artifacts/artifact_file_cache.py:31-173](), [wandb/sdk/artifacts/storage_policies/wandb_storage_policy.py:84-171]()

---

## Go-side Saver and Downloader

The Go service (`core/pkg/artifacts/`) manages artifact persistence efficiently and concurrently in the background. It interfaces with the Python SDK through IPC.

### ArtifactSaveManager and ArtifactSaver

- `ArtifactSaveManager` controls concurrent uploads of artifacts, using an internal named goroutine pool restricting uploads by artifact name
- Manages a bounded queue per artifact name to serialize version assignment and upload ordering
- Limits total concurrent uploads to prevent resource exhaustion

`ArtifactSaver` does individual upload logic:

- Uploads files with concurrency and batching
- Uses GraphQL mutations for file upload URLs and artifact updates
- Supports multipart uploads via URL parts provided by backend
- Handles caching with the local file cache directory
- Honors server flags for digest algorithm support and metadata

### Data Flow

1. Python SDK invokes `ArtifactSaveManager.Save()`
2. Upload is enqueued for the artifact name to keep determinism
3. `ArtifactSaver.Save()` retrieves upload URLs, batches files, and streams uploads
4. Multipart uploads and chunked transfers are managed by the Go side
5. Save result with artifact ID and error (if any) is communicated back to Python

This asynchronous layered approach enhances scalability and upload resilience.

### Diagram: Go-side Artifact Save Flow and Core Types

```mermaid
sequenceDiagram
    participant PySDK as Python SDK
    participant ASM as ArtifactSaveManager
    participant AS as ArtifactSaver
    participant Backend as W&B Backend
    participant FileCache as File Cache

    PySDK->>ASM: Save(artifact)
    ASM->>AS: enqueue save task (namedgoroutines.UserKey=artifact.Name)
    AS->>Backend: Request upload pre-signed URLs (GraphQL mutation)
    Backend-->AS: Upload URLs
    loop For each file in artifact
        AS->>FileCache: check cache or read file
        AS->>Backend: Upload file or multipart upload
    end
    AS->>Backend: Commit artifact manifest update
    Backend-->AS: Save result (artifact ID)
    AS->>ASM: Signal result on resultChan
    ASM->>PySDK: Return result channel
```

Sources: [core/pkg/artifacts/saver.go:42-196]()

---

## Summary

The artifact management system in wandb is a complex, well-architected subsystem that unifies artifact versioning, storage, retrieval, and caching across multiple backend providers. The Python SDK presents a coherent `Artifact` API with lifecycle states and a manifest system to the user. Underneath, the system dispatches storage operations via `WandbStoragePolicy` and backend-specific `StorageHandler`s, leveraging an artifact file cache to optimize local file usage. The Go core service asynchronously saves artifacts, managing multipart upload complexities and ensuring upload ordering and consistency. This layered architecture abstracts diverse storage technologies while enabling efficient, reliable artifact handling across multiple languages and cloud environments.

---

References:

- Artifact class and tests: [tests/system_tests/test_artifacts/test_wandb_artifacts.py:1-181](), [tests/system_tests/test_artifacts/test_wandb_artifacts_api.py:1-214]()
- Artifact manifest and entry: [wandb/sdk/artifacts/artifact_manifest_entry.py:1-190](), [core/pkg/artifacts/manifest.go:1-217]()
- Storage policies: [wandb/sdk/artifacts/storage_policies/wandb_storage_policy.py:1-189]()
- Storage handlers and S3 example: [wandb/sdk/artifacts/storage_handlers/s3_handler.py:1-185]()
- Artifact file cache: [wandb/sdk/artifacts/artifact_file_cache.py:1-173]()
- Go artifact save manager: [core/pkg/artifacts/saver.go:1-196]()

---

# Page: Registry System

# Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/backend_fixtures.py](tests/system_tests/backend_fixtures.py)
- [tests/system_tests/conftest.py](tests/system_tests/conftest.py)
- [tests/system_tests/test_artifacts/test_artifact_public_api.py](tests/system_tests/test_artifacts/test_artifact_public_api.py)
- [tests/system_tests/test_artifacts/test_link_artifacts.py](tests/system_tests/test_artifacts/test_link_artifacts.py)
- [tests/system_tests/test_artifacts/test_misc2.py](tests/system_tests/test_artifacts/test_misc2.py)
- [tests/system_tests/test_registries/conftest.py](tests/system_tests/test_registries/conftest.py)
- [tests/system_tests/test_registries/test_link_registry.py](tests/system_tests/test_registries/test_link_registry.py)
- [tests/system_tests/test_registries/test_registry.py](tests/system_tests/test_registries/test_registry.py)
- [tests/system_tests/test_registries/test_registry_artifacts_public_api.py](tests/system_tests/test_registries/test_registry_artifacts_public_api.py)
- [tests/unit_tests/test_lib/test_auth_validation.py](tests/unit_tests/test_lib/test_auth_validation.py)
- [tests/unit_tests/test_registries/test_utils.py](tests/unit_tests/test_registries/test_utils.py)
- [tools/graphql_codegen/artifacts/artifact_collections.graphql](tools/graphql_codegen/artifacts/artifact_collections.graphql)
- [tools/graphql_codegen/artifacts/artifacts.graphql](tools/graphql_codegen/artifacts/artifacts.graphql)
- [tools/graphql_codegen/artifacts/misc.graphql](tools/graphql_codegen/artifacts/misc.graphql)
- [tools/graphql_codegen/artifacts/registries.graphql](tools/graphql_codegen/artifacts/registries.graphql)
- [tools/local_wandb_server.py](tools/local_wandb_server.py)
- [wandb/_pydantic/pagination.py](wandb/_pydantic/pagination.py)
- [wandb/apis/public/api.py](wandb/apis/public/api.py)
- [wandb/apis/public/artifacts.py](wandb/apis/public/artifacts.py)
- [wandb/apis/public/registries/_utils.py](wandb/apis/public/registries/_utils.py)
- [wandb/apis/public/registries/registries_search.py](wandb/apis/public/registries/registries_search.py)
- [wandb/apis/public/registries/registry.py](wandb/apis/public/registries/registry.py)
- [wandb/sdk/artifacts/_generated/__init__.py](wandb/sdk/artifacts/_generated/__init__.py)
- [wandb/sdk/artifacts/_generated/fetch_linked_artifacts.py](wandb/sdk/artifacts/_generated/fetch_linked_artifacts.py)
- [wandb/sdk/artifacts/_generated/fragments.py](wandb/sdk/artifacts/_generated/fragments.py)
- [wandb/sdk/artifacts/_generated/operations.py](wandb/sdk/artifacts/_generated/operations.py)
- [wandb/sdk/artifacts/_validators.py](wandb/sdk/artifacts/_validators.py)
- [wandb/sdk/artifacts/artifact.py](wandb/sdk/artifacts/artifact.py)

</details>



The Registry System provides specialized project-level containers for organizing and managing artifact collections across an organization. Registries enable teams to establish centralized repositories for models, datasets, and other versioned artifacts with access controls, artifact type constraints, and organizational structure.

For information about the core artifact versioning system, see [Artifact Management](#4.1). For details on artifact collections without registry features, see the `ArtifactCollection` class in [wandb/apis/public/artifacts.py:368-702]().

---

## Overview

Registries are specialized W&B projects that use the `wandb-registry-` naming prefix to distinguish them from standard projects. They provide organizational features for artifact management including:

- **Artifact type constraints**: Restrict registries to specific artifact types (e.g., only "model" artifacts) or allow all types
- **Visibility controls**: Configure organization-wide access or restrict to invited members only
- **Centralized collections**: Group related artifact versions into collections with semantic aliases
- **Cross-project organization**: Reference artifacts across multiple projects within an organization

```mermaid
graph TB
    subgraph "Public API"
        Api["Api<br/>wandb.Api()"]
        Registry["Registry<br/>apis/public/registries/registry.py"]
        Registries["Registries<br/>Iterator"]
        Collections["Collections<br/>Iterator"]
        Versions["Versions<br/>Iterator"]
    end
    
    subgraph "Data Models"
        RegistryData["RegistryData<br/>_models/registry.py"]
        ArtifactCollection["ArtifactCollection<br/>apis/public/artifacts.py"]
        Artifact["Artifact<br/>sdk/artifacts/artifact.py"]
    end
    
    subgraph "GraphQL Layer"
        RegistryFragment["RegistryFragment"]
        RegistryCollectionFragment["RegistryCollectionFragment"]
        ArtifactMembershipFragment["ArtifactMembershipFragment"]
        UPSERT_REGISTRY_GQL["UPSERT_REGISTRY_GQL"]
        FETCH_REGISTRY_GQL["FETCH_REGISTRY_GQL"]
        DELETE_REGISTRY_GQL["DELETE_REGISTRY_GQL"]
    end
    
    subgraph "Validation"
        Validators["_validators.py<br/>REGISTRY_PREFIX<br/>validate_project_name<br/>validate_artifact_types"]
    end
    
    Api -->|"create_registry()"| Registry
    Api -->|"registry()"| Registry
    Api -->|"registries()"| Registries
    
    Registry --> RegistryData
    Registries --> Registry
    
    Registry -->|"collections()"| Collections
    Registry -->|"versions()"| Versions
    Collections --> ArtifactCollection
    Versions --> Artifact
    
    Registry --> UPSERT_REGISTRY_GQL
    Registry --> FETCH_REGISTRY_GQL
    Registry --> DELETE_REGISTRY_GQL
    
    Registries --> RegistryFragment
    Collections --> RegistryCollectionFragment
    Versions --> ArtifactMembershipFragment
    
    Registry --> Validators
    RegistryData --> Validators
    
    style Registry fill:#f9f9f9
    style RegistryData fill:#f9f9f9
    style Validators fill:#f9f9f9
```

**Sources:** [wandb/apis/public/registries/registry.py:38-477](), [wandb/apis/public/registries/registries_search.py:35-311](), [wandb/sdk/artifacts/_validators.py:32]()

---

## Registry Data Model

The `Registry` class maintains two parallel data structures: `_saved` (last fetched state) and `_current` (locally editable state). This pattern enables local modifications with explicit save operations.

### Core Registry Fields

| Field                     | Type                                 | Description                                                                |
|---------------------------|-------------------------------------|----------------------------------------------------------------------------|
| `id`                      | `str`                               | Unique encoded GraphQL ID (read-only)                                     |
| `name`                    | `str`                               | Registry name without `wandb-registry-` prefix                            |
| `full_name`               | `str`                               | Complete project name with prefix (read-only)                             |
| `entity`                  | `str`                               | Organization entity owning the registry                                   |
| `organization`            | `str`                               | Organization name                                                         |
| `description`             | `str \| None`                       | Optional markdown description                                             |
| `visibility`              | `Literal["organization", "restricted"]` | Access control level                                                      |
| `allow_all_artifact_types`| `bool`                              | Whether all artifact types are permitted                                  |
| `artifact_types`          | `AddOnlyArtifactTypesList`           | Allowed artifact type names                                               |
| `created_at`              | `str`                               | ISO timestamp of creation                                                 |
| `updated_at`              | `str \| None`                       | ISO timestamp of last modification                                       |

```mermaid
classDiagram
    class Registry {
        -RegistryData _saved
        -RegistryData _current
        -ServiceApi _service_api
        +str id
        +str name
        +str full_name
        +str entity
        +str organization
        +str description
        +Visibility visibility
        +bool allow_all_artifact_types
        +AddOnlyArtifactTypesList artifact_types
        +create() Registry
        +load() None
        +save() None
        +delete() None
        +collections() Collections
        +versions() Versions
    }
    
    class RegistryData {
        +GQLId id
        +str created_at
        +str updated_at
        +str organization
        +str entity
        +str name
        +str description
        +bool allow_all_artifact_types
        +AddOnlyArtifactTypesList artifact_types
        +Visibility visibility
        +str full_name
        +from_fragment() RegistryData
    }
    
    class AddOnlyArtifactTypesList {
        -tuple saved
        +list draft
        +append(str)
        +remove(str)
    }
    
    class Visibility {
        <<enumeration>>
        organization = "PRIVATE"
        restricted = "RESTRICTED"
        +from_gql() Visibility
        +from_python() Visibility
    }
    
    Registry --> RegistryData : "_saved"
    Registry --> RegistryData : "_current"
    RegistryData --> AddOnlyArtifactTypesList
    RegistryData --> Visibility
```

`AddOnlyArtifactTypesList` is a specialized list allowing additions but prohibiting removal of previously saved artifact types for safety.

**Sources:** [wandb/apis/public/registries/registry.py:38-110](), [wandb/sdk/artifacts/_models/registry.py:19-106](), [wandb/apis/public/registries/_freezable_list.py:1-100](), [wandb/apis/public/registries/_utils.py:16-48]()

---

## Registry Lifecycle Operations

### Creating a Registry

Registry creation is performed through the `Api.create_registry()` method, which delegates to `Registry.create()`. The operation validates naming rules, resolves the organization entity, and executes the `UPSERT_REGISTRY_GQL` mutation.

```mermaid
sequenceDiagram
    participant User
    participant Api
    participant Registry
    participant Validators
    participant ServiceApi
    participant Backend
    
    User->>Api: create_registry(name, visibility, organization)
    Api->>Registry: create(service_api, organization, name, ...)
    Registry->>Validators: validate_project_name("wandb-registry-" + name)
    Validators-->>Registry: validated_name
    Registry->>ServiceApi: fetch_org_entity_from_organization(organization)
    ServiceApi->>Backend: FETCH_ORG_INFO_FROM_ENTITY_GQL
    Backend-->>ServiceApi: org_entity
    ServiceApi-->>Registry: org_entity
    Registry->>Validators: prepare_artifact_types_input(artifact_types)
    Validators-->>Registry: artifact_types_input
    Registry->>ServiceApi: execute(UPSERT_REGISTRY_GQL, input)
    ServiceApi->>Backend: Mutation to create/update registry
    Backend-->>ServiceApi: RegistryFragment response
    ServiceApi-->>Registry: registry fragment
    Registry->>Registry: __init__(attrs=fragment)
    Registry-->>Api: Registry instance
    Api-->>User: Registry instance
```

**Key validation rules** enforced during creation:
- Registry names must not be empty and must have the `wandb-registry-` prefix [wandb/sdk/artifacts/_validators.py:86-116]()
- Names must not exceed 128 characters [wandb/sdk/artifacts/_validators.py:102-107]()
- Names cannot contain invalid URL characters `/\#?%:\r\n` [wandb/sdk/artifacts/_validators.py:110-115]()
- Artifact types must not contain separator characters `/` or `:` [wandb/sdk/artifacts/_validators.py:134-146]()

**Sources:** [wandb/apis/public/registries/registry.py:221-292](), [wandb/sdk/artifacts/_validators.py:86-116](), [wandb/apis/public/registries/_utils.py:50-65](), [tools/graphql_codegen/artifacts/registries.graphql:141-165]()

### Loading and Saving

Loading and saving registries interact with the backend GraphQL API to synchronize local state.

- `load()` fetches the latest registry state using `FETCH_REGISTRY_GQL`.
- `save()` commits local changes with robust handling for different update types:
  - Name or description changes trigger mutations `RENAME_REGISTRY_GQL` or `UPSERT_REGISTRY_GQL`.
  - Artifact type changes send `UPDATE_ARTIFACT_SEQUENCE_TYPE_GQL`.
  - Tag additions or deletions are handled through `CREATE_REGISTRY_MEMBERS_GQL` and `DELETE_REGISTRY_MEMBERS_GQL`.

```mermaid
flowchart TD
    Start["save() called"]
    ValidateTypes["validate_artifact_types(artifact_types)"]
    CheckTypeChange{"artifact_types changed?"}
    CheckSequence{"is_sequence()?"}
    UpdateCollection["_update_collection()\nRENAME_REGISTRY_GQL or UPSERT_REGISTRY_GQL"]
    UpdateType["_update_sequence_type()\nUPDATE_ARTIFACT_SEQUENCE_TYPE_GQL"]
    CheckTags{"tags changed?"}
    AddTags["_add_tags()\nCREATE_REGISTRY_MEMBERS_GQL"]
    DeleteTags["_delete_tags()\nDELETE_REGISTRY_MEMBERS_GQL"]
    UpdateSaved["Sync _saved to _current"]
    End["Return"]
    
    Start --> ValidateTypes
    ValidateTypes --> CheckTypeChange
    CheckTypeChange -->|Yes| CheckSequence
    CheckTypeChange -->|No| UpdateCollection
    CheckSequence -->|Yes| UpdateType
    CheckSequence -->|No| Error["Raise ValueError"]
    UpdateType --> CheckTags
    UpdateCollection --> CheckTags
    CheckTags -->|Added| AddTags
    CheckTags -->|Removed| DeleteTags
    CheckTags -->|No change| UpdateSaved
    AddTags --> CheckTags
    DeleteTags --> UpdateSaved
    UpdateSaved --> End
```

On successful `save()`, the local `_saved` state is updated to reflect the persisted registry state.

**Sources:** [wandb/apis/public/registries/registry.py:334-476](), [wandb/sdk/artifacts/_generated/operations.py:170-214]()

---

## Collection and Version Iterators

Registries expose three paginated iterator classes for traversing artifact organizational structures:

### Iterator Hierarchy

```mermaid
graph TB
    subgraph "Iterator Classes"
        Registries["Registries<br/>RelayPaginator"]
        Collections["Collections<br/>SizedRelayPaginator"]
        Versions["Versions<br/>RelayPaginator"]
    end
    
    subgraph "GraphQL Queries"
        FETCH_REGISTRIES_GQL["FETCH_REGISTRIES_GQL"]
        REGISTRY_COLLECTIONS_GQL["REGISTRY_COLLECTIONS_GQL"]
        REGISTRY_VERSIONS_GQL["REGISTRY_VERSIONS_GQL"]
    end
    
    subgraph "Return Types"
        Registry["Registry"]
        ArtifactCollection["ArtifactCollection"]
        Artifact["Artifact"]
    end
    
    Registries -->|"_update_response()"| FETCH_REGISTRIES_GQL
    Collections -->|"_update_response()"| REGISTRY_COLLECTIONS_GQL
    Versions -->|"_update_response()"| REGISTRY_VERSIONS_GQL
    
    Registries -->|"_convert()"| Registry
    Collections -->|"_convert()"| ArtifactCollection
    Versions -->|"_convert()"| Artifact
    
    Registries -->|".collections()"| Collections
    Registries -->|".versions()"| Versions
    Collections -->|".versions()"| Versions
```

### Registries Iterator

The `Registries` class iterates over registry projects within an organization. It automatically prefixes the registry name filter with `wandb-registry-`.

Key methods:

- `.collections(filter, per_page)`: Returns a `Collections` iterator filtered by the current registry.
- `.versions(filter, per_page)`: Returns a `Versions` iterator for all artifacts matching the registry filter.
- `_update_response()`: Fetches paginated registry fragments.
- `_convert(node)`: Converts a GraphQL `RegistryFragment` to a `Registry` instance with prefix removed.

**Sources:** [wandb/apis/public/registries/registries_search.py:35-128](), [tools/graphql_codegen/artifacts/registries.graphql:95-115]()

### Collections Iterator

`Collections` iterates over artifact collections belonging to registries, allowing filters at the registry and collection levels.

Features:

- Calls `REGISTRY_COLLECTIONS_GQL` with `registryFilter`, `collectionFilter`, and defaults `collectionTypes` to `["PORTFOLIO"]` to exclude sequences.
- Filters out collections without associated projects.
- Custom `__next__()` handles authorization-filtered empty pages by advancing cursor.

**Sources:** [wandb/apis/public/registries/registries_search.py:130-224](), [tools/graphql_codegen/artifacts/registries.graphql:33-85]()

### Versions Iterator

`Versions` iterates over `ArtifactMembership` objects, representing artifact versions linked to collections in registries.

Key details:

- Takes `registryFilter`, `collectionFilter`, and `artifactFilter` for three-level filtering.
- Uses `Artifact._from_membership()` to instantiate artifact objects from membership fragments.
- Extracts version index to compose artifact version strings like `{entity}/{project}/{collection}:v{version_index}`.

**Sources:** [wandb/apis/public/registries/registries_search.py:226-311](), [tools/graphql_codegen/artifacts/registries.graphql:1-31]()

---

## Access Control and Visibility

### Visibility Enum

The `Visibility` enum encapsulates the registry's access control settings and maps user-friendly terms to backend API values:

| Python Name    | Backend API Value | Description                          |
|----------------|-------------------|------------------------------------|
| `organization` | `"PRIVATE"`       | Visible to all members in org      |
| `restricted`   | `"RESTRICTED"`    | Visible only to invited members    |

Two conversion methods exist:

- `Visibility.from_python(name: str)` converts from user input to enum.
- `Visibility.from_gql(value: str)` converts from backend API string to enum constant.

**Sources:** [wandb/apis/public/registries/_utils.py:16-48]()

### Member Management

Members of a registry are managed through users and teams, each with distinct GraphQL operations:

| Member Type | Operations                                         | GraphQL Documents                        |
|-------------|---------------------------------------------------|-----------------------------------------|
| User        | Query, create, delete, update role                | `REGISTRY_USER_MEMBERS_GQL`, `CREATE_REGISTRY_MEMBERS_GQL`, `DELETE_REGISTRY_MEMBERS_GQL`, `UPDATE_USER_REGISTRY_ROLE_GQL` |
| Team        | Query, create, delete, update role (similar to users) | `REGISTRY_TEAM_MEMBERS_GQL`, `CREATE_REGISTRY_MEMBERS_GQL`, `DELETE_REGISTRY_MEMBERS_GQL`, `UPDATE_TEAM_REGISTRY_ROLE_GQL` |

Members control access and roles within registries.

**Sources:** [wandb/sdk/artifacts/_generated/operations.py:1348-1920](), [tools/graphql_codegen/artifacts/registry_members.graphql:1-107]()

---

## Artifact Type Restrictions

### AddOnlyArtifactTypesList

The `AddOnlyArtifactTypesList` class implements a list type with restricted mutation:

- Items previously saved on the backend cannot be removed.
- New items can be appended and removed locally before saving.
- Upon `save()`, local draft additions are merged into saved set.
- Trying to remove saved types raises `ValueError`.
  
Example behavior:

```python
# From wandb/apis/public/registries/_freezable_list.py

class AddOnlyArtifactTypesList:
    def __init__(self, saved: Iterable[str] = ()):
        self._saved = tuple(saved)
        self._draft = []

    def append(self, item: str) -> None:
        if item not in self._saved and item not in self._draft:
            self._draft.append(item)

    def remove(self, item: str) -> None:
        if item in self._saved:
            raise ValueError("Cannot remove previously saved artifact types")
        if item in self._draft:
            self._draft.remove(item)
```

Validation during saving enforces consistent state:

```python
# Restriction example from wandb/apis/public/registries/registry.py

if self.allow_all_artifact_types and self.artifact_types.draft:
    raise ValueError(
        "Cannot update artifact types when `allows_all_artifact_types` is True"
    )
```

**Sources:** [wandb/apis/public/registries/_freezable_list.py:1-100](), [wandb/apis/public/registries/registry.py:334-400]()

---

## GraphQL Operations

### Core Registry Mutations

| Mutation                  | Purpose                    | Input Type           | Return Type         |
|---------------------------|----------------------------|---------------------|---------------------|
| `UPSERT_REGISTRY_GQL`     | Create/update registry      | `UpsertModelInput`   | `RegistryFragment`   |
| `RENAME_REGISTRY_GQL`     | Rename registry             | `RenameProjectInput` | `RegistryFragment`   |
| `DELETE_REGISTRY_GQL`     | Delete registry             | ID input             | Success boolean      |

The `UpsertModelInput` mutation includes inputs:

```graphql
input UpsertModelInput {
  description: String
  entity_name: String!
  name: String!
  access: String
  allow_all_artifact_types_in_registry: Boolean
  artifact_types: [ArtifactTypeInput!]
}
```

### Query Operations

| Query                    | Purpose                 | Key Variables                         |
|--------------------------|-------------------------|-------------------------------------|
| `FETCH_REGISTRY_GQL`     | Load single registry     | `name`, `entity`                    |
| `FETCH_REGISTRIES_GQL`   | List registries          | `organization`, pagination controls |
| `REGISTRY_COLLECTIONS_GQL`| List collections         | `registryFilter`, `collectionFilter`|
| `REGISTRY_VERSIONS_GQL`  | List artifact versions   | `registryFilter`, `collectionFilter`, `artifactFilter` |

Fragment references for data returned in these queries:

- `RegistryFragment` (full registry details)  
- `RegistryCollectionFragment` (collection metadata with tags)  
- `ArtifactMembershipFragment` (artifact version with collection context)  

**Sources:** [tools/graphql_codegen/artifacts/registries.graphql:1-165](), [wandb/sdk/artifacts/_generated/fragments.py:180-237]()

---

## Validation and Naming Rules

### Registry Prefix Convention

The constant `REGISTRY_PREFIX = "wandb-registry-"` distinguishes registry projects from standard projects.

Utility functions enforce this prefix:

```python
# From wandb/sdk/artifacts/_validators.py

REGISTRY_PREFIX = "wandb-registry-"

def is_artifact_registry_project(project: str) -> bool:
    return project.startswith(REGISTRY_PREFIX)

def remove_registry_prefix(project: str) -> str:
    if not is_artifact_registry_project(project):
        raise ValueError(f"Not a registry project: {project}")
    return project.removeprefix(REGISTRY_PREFIX)
```

Additionally, API filter dicts are recursively transformed to add this prefix to all filter keys named `"name"` and nested subfilters. For example:

```python
filter = {"name": "models"}
# after transformation:
{"name": "wandb-registry-models"}
```

This ensures that registries queries focus on designated projects.

**Sources:** [wandb/sdk/artifacts/_validators.py:32](), [wandb/sdk/artifacts/_validators.py:277-286](), [wandb/apis/public/registries/_utils.py:68-93]()

### Project Name Validation

The `validate_project_name()` function validates registry project names against these rules:

- Name must not be empty.
- Must have the prefix `wandb-registry-` with a non-empty suffix.
- Length <= 128 characters.
- Must not contain characters `/\#?%:\r\n`.

Example:

```python
def validate_project_name(name: str) -> str:
    if not name:
        raise ValueError("Project name cannot be empty")

    if not (registry_name := name.removeprefix(REGISTRY_PREFIX)):
        raise ValueError("Registry name cannot be empty")

    if len(name) > NAME_MAXLEN:
        raise ValueError("Name too long")

    if invalid_chars := INVALID_URL_CHARS.intersection(name):
        raise ValueError(f"Invalid characters in name {invalid_chars}")

    return name
```

Artifact types are validated similarly, forbidding separator characters and length violations.

**Sources:** [wandb/sdk/artifacts/_validators.py:65-146](), [wandb/sdk/artifacts/_validators.py:35-39]()

---

## Integration Points

### API Entry Points

The `Api` class provides access methods for registries:

```python
class Api:
    def create_registry(
        self,
        name: str,
        visibility: Literal["organization", "restricted"],
        organization: str | None = None,
        description: str | None = None,
        artifact_types: list[str] | None = None,
    ) -> Registry:
        ...

    def registry(
        self,
        name: str,
        organization: str | None = None,
    ) -> Registry:
        ...

    def registries(
        self,
        organization: str | None = None,
        filter: dict[str, Any] | None = None,
        per_page: int = 100,
    ) -> Registries:
        ...
```

When `organization` is omitted, the API attempts to fetch user-associated organizations. If multiple exist, an error demands explicit selection.

**Sources:** [wandb/apis/public/api.py:100-245](), [wandb/sdk/artifacts/_gqlutils.py:1-100]()

### Relationship to Artifacts

Registries relate to artifact versions via collections and memberships. Linking an artifact to a registry collection creates an `ArtifactMembership`, which tracks:

- Version index within collection
- Aliases (e.g. "latest", "production")
- Reference to the underlying `Artifact`
- Timestamp and metadata

The mutation `LinkArtifact` facilitates this association:

```graphql
mutation LinkArtifact($input: LinkArtifactInput!, $includeAliases: Boolean = true) {
  result: linkArtifact(input: $input) {
    versionIndex
    artifactMembership {
      ...ArtifactMembershipFragment
    }
  }
}
```

This layered linkage supports comprehensive artifact versioning within registries.

**Sources:** [tools/graphql_codegen/artifacts/artifacts.graphql:291-301](), [wandb/sdk/artifacts/artifact.py:340-400]()

---

# Summary

The W&B Registry System is a robust framework built upon the core artifact versioning system, extending features to provide organizational control, filtering, aliasing, and access management for artifact collections at the project and organizational levels. It uses specialized GraphQL operations, client-side validation and local state management to enable consistent, enforceable registry manipulation via the Public API.

Artifacts remain the primitive versioned units, while registries organize and restrict their usage according to team-specific workflows, aiding model and dataset management at scale.

**Sources:** Aggregated from all above-cited files.

---

# Page: Launch and Sweeps

# Launch and Sweeps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_sweep/mock_scripts/parent_script_with_term_timeout.py](tests/system_tests/test_sweep/mock_scripts/parent_script_with_term_timeout.py)
- [tests/system_tests/test_sweep/test_launch_scheduler.py](tests/system_tests/test_sweep/test_launch_scheduler.py)
- [tests/system_tests/test_sweep/test_wandb_sweep.py](tests/system_tests/test_sweep/test_wandb_sweep.py)
- [tests/unit_tests/test_public_api/test_sweeps.py](tests/unit_tests/test_public_api/test_sweeps.py)
- [wandb/sdk/launch/_project_spec.py](wandb/sdk/launch/_project_spec.py)
- [wandb/sdk/launch/agent/agent.py](wandb/sdk/launch/agent/agent.py)
- [wandb/sdk/launch/builder/build.py](wandb/sdk/launch/builder/build.py)
- [wandb/sdk/launch/runner/abstract.py](wandb/sdk/launch/runner/abstract.py)
- [wandb/sdk/launch/runner/kubernetes_monitor.py](wandb/sdk/launch/runner/kubernetes_monitor.py)
- [wandb/sdk/launch/runner/kubernetes_runner.py](wandb/sdk/launch/runner/kubernetes_runner.py)
- [wandb/sdk/launch/runner/local_container.py](wandb/sdk/launch/runner/local_container.py)
- [wandb/sdk/launch/runner/sagemaker_runner.py](wandb/sdk/launch/runner/sagemaker_runner.py)
- [wandb/sdk/launch/runner/vertex_runner.py](wandb/sdk/launch/runner/vertex_runner.py)
- [wandb/sdk/launch/sweeps/__init__.py](wandb/sdk/launch/sweeps/__init__.py)
- [wandb/sdk/launch/sweeps/scheduler.py](wandb/sdk/launch/sweeps/scheduler.py)
- [wandb/sdk/launch/sweeps/scheduler_sweep.py](wandb/sdk/launch/sweeps/scheduler_sweep.py)
- [wandb/sdk/launch/sweeps/utils.py](wandb/sdk/launch/sweeps/utils.py)
- [wandb/sdk/launch/utils.py](wandb/sdk/launch/utils.py)
- [wandb/sdk/wandb_sweep.py](wandb/sdk/wandb_sweep.py)
- [wandb/sdk/wandb_watch.py](wandb/sdk/wandb_watch.py)
- [wandb/wandb_controller.py](wandb/wandb_controller.py)

</details>



The Weights & Biases (W&B) Launch and Sweeps systems enable robust orchestration of machine learning experiments at scale. The **Launch system** manages distributed job execution across diverse compute backends such as local containers, Kubernetes, AWS SageMaker, and GCP Vertex AI, providing containerized, reproducible environments. The **Sweep system** automates hyperparameter optimization via an agent-controller architecture to efficiently explore parameter spaces using multiple search strategies.

Together, these systems form an integral part of the W&B platform, integrating with core components like the Python SDK and Artifacts to provide end-to-end experiment management.

For detailed information on CLI commands, the launch system internals, sweep orchestration, and job management, see the respective child pages:
- [CLI Commands](#5.1)
- [Launch System](#5.2)
- [Sweep Orchestration](#5.3)
- [Jobs and Launch Inputs](#5.4)

---

## Launch System Architecture

The Launch system provides a flexible, extensible framework to execute ML jobs asynchronously on various resources. Users submit jobs, which are serialized to launch specifications and pushed onto run queues. Launch agents poll these queues continuously, pulling down jobs, building and running containerized environments, and tracking status.

### Key Components

```mermaid
graph TB
    User["User"]
    launch_add["launch_add()"]
    launch_cli["wandb launch CLI"]
    LaunchSpec["Launch Spec"]
    RunQueue["Run Queue"]
    LaunchAgent["LaunchAgent"]

    Loader["loader.py: component factory"]
    BuildContextManager["BuildContextManager"]
    DockerBuilder["DockerBuilder"]
    KanikoBuilder["KanikoBuilder"]

    AbstractRunner["AbstractRunner"]
    LocalContainerRunner["LocalContainerRunner"]
    KubernetesRunner["KubernetesRunner"]
    SageMakerRunner["SageMakerRunner"]
    VertexRunner["VertexRunner"]

    User -->|calls| launch_add
    User -->|runs| launch_cli
    launch_add -->|creates| LaunchSpec
    launch_cli -->|creates| LaunchSpec
    LaunchSpec -->|pushes to| RunQueue
    LaunchAgent -->|polls| RunQueue
    RunQueue -->|returns| LaunchSpec
    LaunchSpec -->|parsed by| Loader
    Loader --> BuildContextManager
    Loader --> DockerBuilder
    Loader --> KanikoBuilder
    Loader --> AbstractRunner
    DockerBuilder -->|builds| DockerImage["Docker Image"]
    KanikoBuilder -->|builds| DockerImage
    AbstractRunner --> LocalContainerRunner
    AbstractRunner --> KubernetesRunner
    AbstractRunner --> SageMakerRunner
    AbstractRunner --> VertexRunner
```

- **LaunchAgent** polls queues for jobs, dispatches containerized runs, and tracks lifecycle.
- **LaunchProject** (instantiated from specs) encapsulates code, entrypoint, environment, and resource configuration.
- **Builders** create Docker images using either local Docker daemon or Kubernetes Kaniko approach.
- **Runners** execute the job on the selected backend (e.g. local container, K8s job, SageMaker, Vertex AI).

This architecture supports a component factory pattern (`loader.py`) that dynamically instantiates builders, runners, environments, and registries based on configuration, allowing extensibility without direct import dependencies.

Sources:  
- [wandb/sdk/launch/agent/agent.py:1-212]()  
- [wandb/sdk/launch/_project_spec.py:1-183]()  
- [wandb/sdk/launch/loader.py:10-130]()  
- [wandb/sdk/launch/builder/build.py:1-195]()  
- [wandb/sdk/launch/runner/local_container.py:1-186]()  
- [wandb/sdk/launch/runner/kubernetes_runner.py:1-198]()  

---

### LaunchAgent

The `LaunchAgent` is the central orchestrator that continuously polls the run queues for new jobs, triggers job execution tasks, and manages run lifecycle and status reporting.

```mermaid
graph TB
    LaunchAgent["LaunchAgent"]
    AgentConfig["AgentConfig (max_jobs, max_schedulers, queues)"]
    PollLoop["loop() polling every 10s"]
    GetJob["get_job_and_queue()"]
    PopQueue["pop_from_queue()"]
    RunJob["run_job()"]
    TaskRunJob["async task_run_job()"]
    JobStatusTracker["JobAndRunStatusTracker"]
    FinishRun["finish_thread_id()"]

    AgentConfig --> LaunchAgent
    LaunchAgent --> PollLoop
    PollLoop --> GetJob
    GetJob --> PopQueue
    PopQueue --> RunJob
    RunJob --> TaskRunJob
    TaskRunJob --> JobStatusTracker
    TaskRunJob --> FinishRun
```

- Managed as a singleton (`LaunchAgent._instance`) ensuring only one agent per process.
- Polls queues every 10 seconds; pulls jobs and runs them concurrently up to configured limits.
- Uses `JobAndRunStatusTracker` to monitor job and run states.
- Supports graceful shutdown with defer state machine for flushing logs and finalizing runs.

Sources:  
- [wandb/sdk/launch/agent/agent.py:171-270]()  
- [wandb/sdk/launch/agent/agent.py:579-663]()  
- [wandb/sdk/launch/agent/agent.py:665-789]()  

---

### LaunchProject

`LaunchProject` encapsulates all information about a job launch — including code URI, job artifact, Docker image, entrypoint commands, runtime environment, and resource specifications.

```mermaid
graph TD
    LaunchProject["LaunchProject"]
    Source["source: LaunchSource (DOCKER, JOB, SCHEDULER)"]
    URI["uri: Optional[str]"]
    JobStr["job: Optional[str]"]
    DockerImage["docker_image: Optional[str]"]
    LaunchSpec["launch_spec dict"]
    TargetEntity["target_entity: str"]
    TargetProject["target_project: str"]
    Resource["resource: str"]
    ResourceArgs["resource_args: dict"]
    ProjectDir["project_dir: Optional[str]"]
    EntryPoint["entry_point: EntryPoint"]
    OverrideEntrypoint["override_entrypoint: Optional[EntryPoint]"]
    OverrideArgs["override_args: list"]
    RunID["run_id: str"]

    LaunchProject --> Source
    LaunchProject --> URI
    LaunchProject --> JobStr
    LaunchProject --> DockerImage
    LaunchProject --> LaunchSpec
    LaunchProject --> TargetEntity
    LaunchProject --> TargetProject
    LaunchProject --> Resource
    LaunchProject --> ResourceArgs
    LaunchProject --> ProjectDir
    LaunchProject --> EntryPoint
    LaunchProject --> OverrideEntrypoint
    LaunchProject --> OverrideArgs
    LaunchProject --> RunID
```

- Supports initialization from launch specs or CLI calls.
- Differentiates launch source types: prebuilt Docker image, W&B job artifact, or sweep scheduler.
- Manages project directory and Docker build context when needed.
- Overrides enable customization of entrypoints and arguments at launch time.

Sources:  
- [wandb/sdk/launch/_project_spec.py:39-183]()  

---

### Builders

Builders transform launch projects into runnable Docker images. Multiple builder types enable flexibility depending on environment constraints.

**Builder Types**

```mermaid
graph TD
    AbstractBuilder["AbstractBuilder"]
    DockerBuilder["DockerBuilder"]
    KanikoBuilder["KanikoBuilder"]
    NoOpBuilder["NoOpBuilder"]

    AbstractBuilder --> DockerBuilder
    AbstractBuilder --> KanikoBuilder
    AbstractBuilder --> NoOpBuilder
    
    subgraph DockerBuilderDetails
        docker_build["Build using local Docker daemon"]
        docker_push["Push to registry"]
        local_daemon["Requires local Docker daemon"]
    end

    subgraph KanikoBuilderDetails
        k8s_job["Launch Kubernetes Job"]
        kaniko_executor["Kaniko executor container"]
        cloud_storage["Uploads build context (S3/GCS/Azure)"]
    end

    DockerBuilder --> DockerBuilderDetails
    KanikoBuilder --> KanikoBuilderDetails
```

- **DockerBuilder** uses local Docker daemon for building and pushing images.
- **KanikoBuilder** executes build inside Kubernetes cluster, avoiding local Docker daemon dependency. Uploads build context to cloud storage and launches Kubernetes Job to run kaniko.
- **NoOpBuilder** is a passthrough for pre-built images.
- Builders are instantiated dynamically via the `loader.py` factory methods based on configuration.

Sources:  
- [wandb/sdk/launch/builder/build.py:89-148]()  
- [wandb/sdk/launch/loader.py:120-178]()  

---

### Runners

Runners are responsible for executing launch projects on specific backends. They provide a uniform `AbstractRunner` interface.

**Runner Variants**

```mermaid
graph TD
    AbstractRunner["AbstractRunner"]

    LocalContainerRunner["LocalContainerRunner"]
    LocalProcessRunner["LocalProcessRunner"]
    KubernetesRunner["KubernetesRunner"]
    SageMakerRunner["SageMakerRunner"]
    VertexRunner["VertexRunner"]

    AbstractRunner --> LocalContainerRunner
    AbstractRunner --> LocalProcessRunner
    AbstractRunner --> KubernetesRunner
    AbstractRunner --> SageMakerRunner
    AbstractRunner --> VertexRunner
```

- **LocalContainerRunner** runs the job locally in a Docker container with proper environment variables and volume mounts.
- **KubernetesRunner** deploys jobs as Kubernetes Jobs or Deployments, monitors pod and job status asynchronously, handles secrets and config management.
- **SageMakerRunner** and **VertexRunner** interface with AWS SageMaker and GCP Vertex AI services respectively for managed cloud training.
- Each runner produces an `AbstractRun` instance that tracks job status, logs, and cancellation.

Sources:  
- [wandb/sdk/launch/runner/local_container.py:39-186]()  
- [wandb/sdk/launch/runner/kubernetes_runner.py:1-198]()  
- [wandb/sdk/launch/runner/abstract.py:50-167]()  

---

## Sweep System Architecture

The Sweep system helps automate hyperparameter optimization by managing sweep configurations and coordinating the execution and scheduling of runs with different parameter sets.

### Core Components and Flow

```mermaid
graph TB
    User["User"]
    SweepConfig["Sweep Config (YAML)"]
    wandb_sweep["wandb sweep (creation)"]
    SweepController["Sweep Controller"]
    SweepObject["Sweep Object (backend)"]

    wandb_agent["wandb agent"]
    SweepAgent["Sweep Agent (wandb_agent.py)"]

    RunQueue["Run Queue (for launch sweeps)"]
    AgentProcess["AgentProcess"]
    RunExecution["Command or Function Execution"]
    WandbRun["wandb.Run"]

    User -->|defines| SweepConfig
    SweepConfig --> wandb_sweep
    wandb_sweep --> SweepController
    SweepController --> SweepObject

    User -->|starts| wandb_agent
    wandb_agent --> SweepAgent
    SweepAgent -->|polls| SweepObject
    SweepAgent -->|runs| AgentProcess
    AgentProcess --> RunExecution
    RunExecution --> WandbRun
    WandbRun --> SweepObject
```

- Users create sweeps specifying the parameter space and search method (e.g., grid, random, Bayesian).
- Sweep controllers manage the logic of scheduling runs and analyzing results.
- Sweep agents continuously poll the backend, obtain the next configuration to run, execute the job, and report results.
- For launch sweeps, jobs are enqueued in Launch's run queues and executed by `LaunchAgent`s.

Sources:  
- [wandb/wandb_agent.py:127-459]()  
- [wandb/sdk/launch/sweeps/scheduler.py:1-214]()  

---

### Sweep Agents

The sweep agent implemented in `wandb_agent.py` manages the lifecycle of sweep runs:

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Polling: Agent registered
    Polling --> ExecutingRun: Run command received
    ExecutingRun --> Polling: Run completed
    Polling --> StoppingRun: Stop command received
    StoppingRun --> Polling: Run terminated
    Polling --> Exiting: Exit command received
    Exiting --> [*]
    Polling --> Flapping: Too many failures detected
    Flapping --> [*]
```

- Implements flapping detection: if too many failures occur in a short window, the agent shuts down to conserve resources.
- Uses `Agent` and `AgentProcess` classes to manage polling and individual run executions.
- Supports runs as CLI commands or Python functions.

Sources:  
- [wandb/wandb_agent.py:31-126]()  
- [wandb/wandb_agent.py:127-459]()  

---

### Sweep Configuration and Search Methods

W&B sweeps support flexible parameter specifications and search methods.

**Example Sweep Configuration Parameters**

| Parameter Type | Description | Example YAML |
|----------------|-------------|--------------|
| Continuous with Distribution | Defines min/max and distribution (log_uniform, uniform) | `learning_rate: {min: 0.0001, max: 0.1, distribution: log_uniform_values}` |
| Discrete Values | Fixed list of possible values | `batch_size: {values: [16, 32, 64, 128]}` |
| Categorical | Set of string categories | `optimizer: {values: ["adam", "sgd", "rmsprop"]}` |
| Fixed Value | Constant single value (no sweep) | `epochs: {value: 100}` |

**Supported Search Methods**

- **Grid Search:** Exhaustive search over parameter combinations.
- **Random Search:** Randomly sample parameter combinations.
- **Bayesian Optimization:** Model-based search using Gaussian process surrogates.

Sources:  
- [wandb/sdk/launch/sweeps/utils.py:1-218]()  
- [wandb/cli/cli.py:755-1007]() (not shown, referenced in codebase)  

---

### Launch Sweeps

Launch sweeps integrate hyperparameter sweeps with the Launch system, queuing jobs and running them in isolated containers on remote or local resources.

```mermaid
sequenceDiagram
    participant User
    participant LaunchCLI as "wandb launch-sweep"
    participant Scheduler
    participant RunQueue
    participant LaunchAgent
    participant Runner

    User->>LaunchCLI: Create launch sweep with config
    LaunchCLI->>Scheduler: Instantiate scheduler job
    Scheduler->>Scheduler: Initialize sweep loop
    loop Run configs generation
        Scheduler->>RunQueue: Push run spec
        LaunchAgent->>RunQueue: Poll for jobs
        RunQueue->>LaunchAgent: Return run spec
        LaunchAgent->>Runner: Launch job container
        Runner->>Scheduler: Report run results
        Scheduler->>Scheduler: Update state and early stopping
    end
    Scheduler->>Scheduler: Complete sweep process
```

- Schedulers generate new run specs based on hyperparameter configurations.
- Launch agents poll job queues and execute runs using LaunchProject specifications.
- This pattern adds benefits of containerized isolation, consistent environments, and scalable resource management for sweeps.
  
Sources:  
- [wandb/sdk/launch/sweeps/scheduler.py:80-214]()  
- [wandb/sdk/launch/agent/agent.py:270-295]()  
- [wandb/cli/cli.py:1009-1179]() (not shown, referenced)  

---

## CLI Commands

The W&B CLI exposes commands to interact with both Launch and Sweep systems.

```mermaid
graph TD
    wandb_cli["wandb CLI"]

    subgraph Auth_and_Setup
        login["login"]
        init["init"]
    end

    subgraph LaunchCommands
        launch["launch"]
        launch_agent["launch-agent"]
        launch_sweep["launch-sweep"]
    end

    subgraph SweepCommands
        sweep["sweep"]
        agent["agent"]
        controller["controller (deprecated)"]
    end

    subgraph UtilityCommands
        sync["sync"]
        verify["verify"]
    end

    wandb_cli --> Auth_and_Setup
    wandb_cli --> LaunchCommands
    wandb_cli --> SweepCommands
    wandb_cli --> UtilityCommands
```

- `wandb login` / `init`: Handle authentication and project setup.
- `wandb launch`: Launch a job by specifying a job string or Docker image.
- `wandb launch-agent`: Start an agent to process launch job queues.
- `wandb launch-sweep`: Run sweeps on launch infrastructure.
- `wandb sweep`: Create and manage hyperparameter sweeps.
- `wandb agent`: Run sweep agents that execute sweep runs.
- `wandb sync`: Upload offline runs.
- `wandb verify`: Validate the installation.

Sources:  
- [wandb/cli/cli.py:220-462]()  
- [wandb/cli/cli.py:755-1315]()  

---

## Configuration and Usage Patterns

### Launch Agent Configuration

Launch agent is configured primarily through a YAML file `~/.config/wandb/launch-config.yaml` specifying parameters such as max concurrent jobs, queues, builders, registries, and environment.

Example configuration snippet:

```yaml
max_jobs: 5
max_schedulers: 2
queues:
  - default
  - priority

entity: my-team

builder:
  type: docker
  destination: gcr.io/my-project/wandb-jobs
  platform: linux/amd64

registry:
  type: gcr
  uri: gcr.io/my-project/wandb-jobs

environment:
  type: aws
  region: us-west-2
```

Configuration classes validate these settings, ensuring correct types and values.

Sources:  
- [wandb/sdk/launch/agent/config.py:189-230]()  
- [wandb/sdk/launch/_launch.py:50-145]()  

---

### Running Launch Jobs

Two main interfaces:

1. **Direct Launch:** 

```python
import wandb

run = wandb.launch(
    job="wandb/project/job:v0",
    resource="kubernetes",
    resource_args={
        "kubernetes": {"node_selector": {"gpu": "true"}}
    }
)
```

This submits a job and immediately runs it on the specified resource.

2. **Queue Submission and Agent Processing:**

```python
import wandb

queued_run = wandb.launch_add(
    job="wandb/project/job:v0",
    queue_name="default",
    priority=1
)

queued_run.wait_until_finished()
```

Jobs submitted to queues are executed asynchronously by `LaunchAgent`s polling these queues.

Sources:  
- [wandb/sdk/launch/_launch.py:251-274]()  
- [wandb/sdk/launch/_launch_add.py:36-234]()  

---

### Running Sweeps

**Basic sweep:**

```python
import wandb

sweep_id = wandb.sweep(sweep_config, project="my-project")

wandb.agent(sweep_id, function=train, count=10)
```

Creates a sweep and runs an agent that executes the sweep runs sequentially or concurrently.

**Launch sweep:**

Launch sweeps mix the sweep system with Launch queues:

```python
sweep_id = wandb.sweep(sweep_config, project="my-project", entity="my-team")

wandb.launch_add(
    job="wandb/project/scheduler:latest",
    queue_name="sweeps",
    sweep_id=sweep_id
)
```

The launch agent will pick up sweep jobs in the queue and execute them in containers.

Sources:  
- [wandb/sdk/wandb_sweep.py]()  
- [wandb/cli/cli.py:1009-1179]()  

---

## Build and Execution Pipeline

### Build Context Creation

When building Docker images from launch projects, the `BuildContextManager` generates the build context including the Dockerfile and related files.

```mermaid
graph TD
    BuildContextManager["BuildContextManager"]

    LaunchProject["LaunchProject"]
    PYTHON_SETUP["PYTHON_SETUP_TEMPLATE"]
    ACCELERATOR_SETUP["ACCELERATOR_SETUP_TEMPLATE"]
    PIP_TEMPLATE["PIP_TEMPLATE"]
    USER_CREATE["USER_CREATE_TEMPLATE"]
    ENTRYPOINT_TEMPLATE["ENTRYPOINT_TEMPLATE"]

    Dockerfile["Dockerfile.wandb"]
    src["src/ directory"]
    requirements["requirements.txt"]
    wandb_bootstrap["_wandb_bootstrap.py"]

    LaunchProject --> BuildContextManager
    BuildContextManager --> PYTHON_SETUP
    BuildContextManager --> ACCELERATOR_SETUP
    BuildContextManager --> PIP_TEMPLATE
    BuildContextManager --> USER_CREATE
    BuildContextManager --> ENTRYPOINT_TEMPLATE

    BuildContextManager --> Dockerfile
    BuildContextManager --> src
    BuildContextManager --> requirements
    BuildContextManager --> wandb_bootstrap
```

The multi-stage Dockerfile sets up the base environment (Python or GPU-based), installs dependencies with caching, creates a non-root user, copies code, and configures the entrypoint.

Sources:  
- [wandb/sdk/launch/builder/build.py:140-297]()  
- [wandb/sdk/launch/builder/templates/dockerfile.py]()  

---

### Image Registry Integration

Launch supports multiple container registry backends through a common API:

| Registry                   | Class                          | Features                        |
|----------------------------|--------------------------------|--------------------------------|
| Amazon ECR                 | `ElasticContainerRegistry`      | Auto token refresh, multi-region |
| Google Artifact Registry   | `GoogleArtifactRegistry`        | Service account auth, regional artifacts |
| Azure Container Registry   | `AzureContainerRegistry`        | Managed identity support       |
| Local                     | `LocalRegistry`                 | No push, local only            |

All registries implement methods for:  
- Authentication retrieval (`get_username_password()`)  
- Image existence checks (`check_image_exists()`)  
- Repository URI resolution (`get_repo_uri()`)

Sources:  
- [wandb/sdk/launch/registry/elastic_container_registry.py]()  
- [wandb/sdk/launch/registry/google_artifact_registry.py]()  
- [wandb/sdk/launch/registry/azure_container_registry.py:31-126]()  

---

### Job Status Tracking

`JobAndRunStatusTracker` monitors the lifecycle of launch jobs and their corresponding W&B runs.

```mermaid
graph TD
    JobAndRunStatusTracker["JobAndRunStatusTracker"]

    run_queue_item_id["run_queue_item_id"]
    queue["queue"]
    run_id["run_id"]
    project["project"]
    entity["entity"]
    run["run: AbstractRun"]
    failed_to_start["failed_to_start"]
    completed_status["completed_status"]
    is_scheduler["is_scheduler"]
    err_stage["err_stage"]
    saver["saver: RunQueueItemFileSaver"]

    JobAndRunStatusTracker --> run_queue_item_id
    JobAndRunStatusTracker --> queue
    JobAndRunStatusTracker --> run_id
    JobAndRunStatusTracker --> project
    JobAndRunStatusTracker --> entity
    JobAndRunStatusTracker --> run
    JobAndRunStatusTracker --> failed_to_start
    JobAndRunStatusTracker --> completed_status
    JobAndRunStatusTracker --> is_scheduler
    JobAndRunStatusTracker --> err_stage
    JobAndRunStatusTracker --> saver
```

This allows detecting backend stop signals, tracking run failures, and reporting job completion.

Sources:  
- [wandb/sdk/launch/agent/job_status_tracker.py:17-57]()  
- [wandb/sdk/launch/agent/agent.py:418-512]()  

---

## Technical Implementation Details

### Error Handling and Resilience

Both Launch and Sweep agents implement robust error handling:

- **Flapping Detection:** Agents track repeated run failures and terminate themselves to avoid wasted resources.
- **Graceful Shutdown:** Agents handle termination signals, flush logs, upload artifacts, and finalize run state.
- **Run Status Tracking:** Agents monitor job and run status to respond to backend stop requests and failures.

Sources:  
- [wandb/wandb_agent.py:174-189]()  
- [wandb/sdk/launch/agent/agent.py:656-688]()  

---

### Communication with Backend

Agent-to-backend communication happens via the internal API:  
- Sweep agents call heartbeat API endpoints to retrieve next runs and report results.  
- Launch agents pull jobs from run queues and update job status regularly.

This messaging architecture enables distributed, asynchronous orchestration with centralized control.

Sources:  
- [wandb/wandb_agent.py:280-285]()  
- [wandb/sdk/launch/agent/agent.py:383-394]()  

---

### Local Container Execution

The `LocalContainerRunner` executes jobs within Docker containers locally, enabling fast experimentation and debugging.

```mermaid
graph TD
    LaunchAgent["LaunchAgent"] --> LocalContainerRunner["LocalContainerRunner"]
    LocalContainerRunner --> DockerArgs["Docker Arguments"]
    DockerArgs --> EnvVars["Environment Variables"]
    DockerArgs --> Volumes["Volume Mounts"]
    DockerArgs --> Entrypoint["Entrypoint Command"]

    LocalContainerRunner --> DockerCommand["Docker CLI Command"]
    DockerCommand --> Container["Docker Container"]
    Container --> UserCode["Runs User Code"]
    Container --> Logs["Logs to wandb.Run"]

    LocalContainerRunner --> SubmittedRun["AbstractRun implementation"]
    SubmittedRun --> Status["Run Status"]
    SubmittedRun --> Logs
```

- Prepares Docker CLI parameters including environment, mounts, and commands.
- Pulls images as needed, handles container execution asynchronously.
- Captures logs and exit status, integrating with the Launch agent lifecycle.

Sources:  
- [wandb/sdk/launch/runner/local_container.py:39-186]()  
- [wandb/sdk/launch/runner/abstract.py:50-167]()  

---

This page gives a high-level overview of the Launch and Sweep systems in W&B. For in-depth technical details of each component and CLI usage, please refer to the linked child pages.

---

## References to Child Pages

- [CLI Commands](#5.1)  
- [Launch System](#5.2)  
- [Sweep Orchestration](#5.3)  
- [Jobs and Launch Inputs](#5.4)

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_core/test_cli_full.py](tests/system_tests/test_core/test_cli_full.py)
- [tests/system_tests/test_core/test_console.py](tests/system_tests/test_core/test_console.py)
- [tests/system_tests/test_core/test_wandb_verify.py](tests/system_tests/test_core/test_wandb_verify.py)
- [tests/system_tests/test_sandbox/test_auth.py](tests/system_tests/test_sandbox/test_auth.py)
- [tests/unit_tests/test_cli.py](tests/unit_tests/test_cli.py)
- [tests/unit_tests/test_sandbox/test_cli_beta_sandbox.py](tests/unit_tests/test_sandbox/test_cli_beta_sandbox.py)
- [tests/unit_tests/test_sandbox/test_sandbox_auth.py](tests/unit_tests/test_sandbox/test_sandbox_auth.py)
- [tests/unit_tests/test_sandbox/test_sandbox_wrapper.py](tests/unit_tests/test_sandbox/test_sandbox_wrapper.py)
- [tests/unit_tests/test_wandb_verify.py](tests/unit_tests/test_wandb_verify.py)
- [wandb/cli/beta_sandbox.py](wandb/cli/beta_sandbox.py)
- [wandb/docker/__init__.py](wandb/docker/__init__.py)
- [wandb/sandbox/__init__.py](wandb/sandbox/__init__.py)
- [wandb/sandbox/_auth.py](wandb/sandbox/_auth.py)
- [wandb/sandbox/_sandbox.py](wandb/sandbox/_sandbox.py)
- [wandb/sdk/verify/verify.py](wandb/sdk/verify/verify.py)

</details>



This page documents the W&B command-line interface (CLI) commands, their purposes, and implementation details. The CLI provides commands for authentication, configuration, run synchronization, hyperparameter sweeps, and the Launch system for distributed job execution.

For information about the Launch system architecture and runners, see [Launch System](#5.2). For details on sweep orchestration, see [Sweep Orchestration](#5.3).

---

## Overview

The W&B CLI is implemented primarily in [wandb/cli/cli.py]() and provides a comprehensive set of commands for interacting with W&B services. The CLI is built using the Click framework and serves as the primary interface for:

- Authentication and configuration (`login`, `init`)
- Run synchronization (`sync`)
- Hyperparameter optimization (`sweep`, `agent`)
- Distributed job execution (`launch`, `launch-sweep`, `agent`)
- Project and queue management
- Other experimental and utility commands (`beta`, `sandbox`, `clean`, `verify`)

All CLI commands share common infrastructure for error handling, logging, and API communication through the `InternalApi` client.

**Sources:** [wandb/cli/cli.py:1-228]()

---

## CLI Architecture

### Command Structure

The CLI commands are organized as subcommands under the main `wandb` CLI group, with dedicated subgroups for beta features and launch commands.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        cli["cli()<br/>(Click Group)"]
    end
    
    subgraph "Core Commands"
        login["login"]
        init["init"]
        sync["sync"]
        projects["projects"]
        clean["clean"]
        verify["verify"]
    end
    
    subgraph "Sweep Commands"
        sweep["sweep"]
        launch_sweep["launch-sweep"]
    end
    
    subgraph "Launch Commands"
        launch["launch<br/>(beta group)"]
        agent["agent<br/>(launch/sweep)"]
    end
    
    subgraph "Beta Experimental Commands"
        beta["beta"]
        sandbox["beta sandbox"]
    end
    
    subgraph "Supporting Infrastructure"
        display_error["@display_error<br/>decorator"]
        _get_cling_api["_get_cling_api()"]
        logger["logging.FileHandler<br/>debug-cli.{user}.log"]
    end
    
    subgraph "Backend Communication"
        InternalApi["InternalApi"]
        PublicApi["PublicApi"]
        SDKInternalApi["SDKInternalApi"]
    end
    
    cli --> login
    cli --> init
    cli --> sync
    cli --> projects
    cli --> clean
    cli --> verify
    cli --> sweep
    cli --> launch_sweep
    cli --> agent
    cli --> launch
    cli --> beta
    
    beta --> sandbox
    
    login --> display_error
    init --> display_error
    sync --> display_error
    sweep --> display_error
    clean --> display_error
    verify --> display_error
    
    login --> _get_cling_api
    init --> _get_cling_api
    sync --> _get_cling_api
    sweep --> _get_cling_api
    clean --> _get_cling_api
    verify --> _get_cling_api
    
    _get_cling_api --> InternalApi
    agent --> SDKInternalApi
    launch --> SDKInternalApi
    
    display_error --> logger
```

Commands are implemented as Click command functions. All commands leverage shared utilities such as the `@display_error` decorator to handle errors gracefully and log diagnostic information.

**Sources:** [wandb/cli/cli.py:143-228]()

### API Client Pattern

The CLI uses a cached singleton API client instance for backend communication, accessible via `_get_cling_api()`. This avoids redundant client instantiations and supports forced reset for testing or re-authentication scenarios.

```mermaid
graph LR
    subgraph "CLI Command Context"
        command["CLI Command"]
        _get_cling_api["_get_cling_api()"]
    end
    
    subgraph "Global State"
        _api["_api<br/>(global cache)"]
        singleton["wandb_setup.singleton()"]
    end
    
    subgraph "API Client"
        InternalApi["InternalApi"]
        GraphQLSession["GraphQLSession"]
        settings["Settings"]
    end
    
    command --> _get_cling_api
    _get_cling_api --> _api
    _api -.cached.-> InternalApi
    _get_cling_api --> singleton
    singleton --> settings
    settings --> InternalApi
    InternalApi --> GraphQLSession
```

`InternalApi` handles authentication, request retries with a 7-day window, and GraphQL communication over the `/graphql` endpoint. File uploads use a separate REST API session managed by the same client instance.

**Sources:** [wandb/cli/cli.py:165-176](), [wandb/sdk/internal/internal_api.py:218-343]()

---

## Core Commands

### `wandb login`

Authenticates the user with W&B services by verifying and storing API credentials securely.

**Command Signature:**

```
wandb login [KEY] [--host HOST] [--cloud] [--relogin] [--verify]
```

**Key Options:**

| Option    | Type    | Description                                      |
|-----------|---------|------------------------------------------------|
| `key`     | argument| API key to store (optional, prompts if absent) |
| `--host`  | option  | W&B instance URL (for self-hosted setups)       |
| `--cloud` | flag    | Login to official cloud instance (api.wandb.ai)|
| `--relogin`| flag    | Force re-authentication                          |
| `--verify`| flag    | Verify credentials against server                |

**Implementation Flow:**

```mermaid
sequenceDiagram
    participant User
    participant login_cmd as "wandb login command"
    participant wandb_login as "wandb.login()"
    participant InternalApi
    participant wbauth
    
    User->>login_cmd: runs `wandb login [key]`
    
    alt key provided
        login_cmd->>wandb_login: call with force=True, key=key
    else no key
        login_cmd->>wandb_login: call with force=True
        wandb_login->>User: prompts for API key
    end
    
    wandb_login->>wbauth: save credentials (update netrc / config)
    wbauth->>wbauth: writes credential files securely
    
    alt verify flag set
        wandb_login->>InternalApi: call validate_api_key()
        InternalApi-->>wandb_login: validation result
    end
    
    wandb_login-->>User: display completion
```

**Supported Authentication Methods:**

The login procedure attempts the following methods in order:

1. Session credentials via `wbauth.session_credentials()`
2. Environment variable `WANDB_API_KEY`
3. `.netrc` file entries for `api.wandb.ai`
4. SageMaker secrets (if applicable)
5. Identity token files (for OIDC authentication)

Credentials are saved and optionally verified through a backend API call.

**Sources:** [wandb/cli/cli.py:261-326](), [wandb/sdk/internal/internal_api.py:419-465]()

---

### `wandb init`

Configures a directory to track W&B runs by creating and writing settings files, specifying default project and entity.

**Command Signature:**

```
wandb init [--project PROJECT] [--entity ENTITY] [--mode MODE] [--reset]
```

**Key Options:**

| Option    | Type    | Description                         |
|-----------|---------|-----------------------------------|
| `--project` | option | Default project name               |
| `--entity`  | option | Default entity (user or team)     |
| `--mode`    | option | Run mode: online, offline, or disabled |
| `--reset`   | flag   | Clear existing directory settings |

**Configuration Hierarchy and Flow:**

```mermaid
graph TD
    subgraph "Settings Sources (priority order)"
        cli_args["CLI Arguments<br/>--project, --entity, --mode"]
        env_vars["Environment Variables<br/>WANDB_PROJECT, WANDB_ENTITY"]
        settings_file["Settings File<br/>wandb/settings"]
        system_settings["System Settings<br/>~/.config/wandb/settings"]
        defaults["Built-in Defaults"]
    end
    
    subgraph "Configuration Flow"
        init_cmd["init command"]
        global_settings["wandb_setup.singleton().settings"]
        system_settings_obj["SystemSettings"]
        settings_file_write["Write wandb/settings"]
    end
    
    cli_args --> init_cmd
    init_cmd --> global_settings
    global_settings --> system_settings_obj
    
    system_settings_obj -.reads.-> system_settings
    system_settings_obj -.reads.-> env_vars
    
    init_cmd --> settings_file_write
    settings_file_write --> settings_file
```

**Interactive Mode:**

When `wandb init` is run without arguments, it prompts the user interactively to:

1. Authenticate if not already logged in
2. Choose entity from available teams
3. Select an existing project or create a new one
4. Writes `wandb/settings` with resolved configuration
5. Creates a `.gitignore` in the local `wandb` directory for relevant files

**Sources:** [wandb/cli/cli.py:328-462](), [wandb/sdk/lib/settings_file.py]()

---

### `wandb sync`

Synchronizes local runs (including offline runs) to the W&B cloud, supporting multiple filters and sync modes.

**Command Signature:**

```
wandb sync [PATH...] [--id ID] [--project PROJECT] [--entity ENTITY]
           [--sync-all] [--clean] [--clean-old-hours N]
           [--include-globs GLOBS] [--exclude-globs GLOBS]
           [--sync-tensorboard] [--mark-synced / --no-mark-synced]
           [--replace-tags REPLACEMENTS]
```

**Key Options:**

| Option          | Type       | Description                               |
|-----------------|------------|-------------------------------------------|
| `PATH`          | argument   | Run directory(s) or wandb files          |
| `--id`          | option     | Specific run ID to sync                    |
| `--project`     | option     | Target project                            |
| `--entity`      | option     | Target entity                            |
| `--sync-all`    | flag       | Sync all unsynced runs                     |
| `--clean`       | flag       | Remove runs after successful upload      |
| `--clean-old-hours` | option | Remove only runs older than given hours  |
| `--include-globs`| option    | Include file patterns                      |
| `--exclude-globs`| option    | Exclude file patterns                      |
| `--sync-tensorboard` | flag | Include TensorBoard event files            |
| `--mark-synced` / `--no-mark-synced` | flag | Mark runs as synced (default true) |
| `--replace-tags` | option    | Replace tags in format `old=new,old2=new2` |

**Sync Workflow:**

```mermaid
graph TB
    subgraph "Sync Command Modes"
        summary["Summary Mode<br/>(no args)"]
        sync_path["Sync Path Mode<br/>(path specified)"]
        sync_all["Sync All Mode<br/>(--sync-all)"]
        clean["Clean Mode<br/>(--clean)"]
    end
    
    subgraph "Run Discovery"
        get_runs["get_runs()<br/>scan wandb/ directories"]
        filters["Apply Filters<br/>include/exclude globs<br/>online/offline/synced"]
    end
    
    subgraph "Sync Execution"
        SyncManager["SyncManager"]
        add_path["sm.add(path)"]
        start["sm.start()"]
        poll["sm.poll()"]
    end
    
    subgraph "File Processing"
        FileStream["FileStream"]
        FilePusher["FilePusher"]
        InternalAPI["InternalApi.upload_file()"]
    end
    
    sync_path --> get_runs
    sync_all --> get_runs
    get_runs --> filters
    
    filters --> SyncManager
    SyncManager --> add_path
    add_path --> start
    start --> poll
    
    poll --> FileStream
    poll --> FilePusher
    FileStream --> InternalAPI
    FilePusher --> InternalAPI
    
    summary -.displays.-> filters
    clean -.removes.-> filters
```

Runs are discovered by scanning `./wandb/` directories by default, filtered by sync state and other criteria. The `SyncManager` orchestrates adding run directories, uploading files and metadata using the `InternalApi` client.

**Sources:** [wandb/cli/cli.py:464-728](), [wandb/sync.py]()

---

## Sweep Commands

### `wandb sweep`

Creates and manages hyperparameter optimization sweeps on W&B.

**Command Signature:**

```
wandb sweep CONFIG_YAML [--project PROJECT] [--entity ENTITY]
             [--controller] [--name NAME] [--update SWEEP_ID]
             [--stop|--cancel|--pause|--resume] [--primitives] [--prior_run]
```

**Key Options:**

| Option           | Type     | Description                              |
|------------------|----------|------------------------------------------|
| `CONFIG_YAML`    | argument | YAML file defining sweep configuration  |
| `--project`      | option   | Project name                            |
| `--entity`       | option   | Entity (username or team)               |
| `--controller`   | flag     | Run local sweep controller               |
| `--name`         | option   | Sweep name                             |
| `--update`       | option   | Update existing sweep by ID             |
| `--stop/--cancel/--pause/--resume` | flags | Sweep state transitions          |
| `--prior_run`    | option   | Add existing run to sweep (can repeat)  |

**Sweep Configuration Components:**

```mermaid
graph TB
    subgraph "Sweep Config Components"
        method["method:<br/>grid/random/bayes"]
        metric["metric:<br/>goal & name"]
        parameters["parameters:<br/>distributions/values"]
        program["program:<br/>script path & args"]
        controller["controller:<br/>type & config"]
    end
    
    subgraph "Sweep Creation Flow"
        config_yaml["Config YAML"]
        load_config["sweep_utils.load_sweep_config()"]
        validate["Validate Config"]
        upsert["InternalApi.upsert_sweep()"]
        sweep_id["Sweep ID"]
    end
    
    config_yaml --> load_config
    load_config --> validate
    method --> validate
    metric --> validate
    parameters --> validate
    program --> validate
    controller --> validate
    
    validate --> upsert
    upsert --> sweep_id
    
    controller -.determine.-> "Local or Server Controller"
```

The sweep command supports several sweep states with corresponding operations to stop, cancel, pause, or resume sweeps.

**Sources:** [wandb/cli/cli.py:755-1007](), [wandb/sdk/wandb_sweep.py]()

---

### `wandb launch-sweep`

Runs sweeps using the Launch queue system, enabling distributed job scheduling.

**Command Signature:**

```
wandb launch-sweep [CONFIG] [--queue QUEUE] [--project PROJECT]
                   [--entity ENTITY] [--resume_id SWEEP_ID] [--prior_run]
```

**Key Options:**

| Option           | Type     | Description                               |
|------------------|----------|--------------------------------------------|
| `CONFIG`         | argument | YAML config file for launch sweep          |
| `--queue`        | option   | Launch queue to push jobs to                |
| `--project`      | option   | Target project                             |
| `--entity`       | option   | Target entity                              |
| `--resume_id`    | option   | Resume existing sweep by sweep ID          |
| `--prior_run`    | option   | Add existing run to the sweep               |

**Launch Sweep Structure and Flow:**

```mermaid
graph TB
    subgraph "Config Sections"
        sweep_config["Sweep Config<br/>(method, metric, parameters)"]
        launch_section["launch:<br/>queue, resources, options"]
        scheduler_section["scheduler:<br/>job details, scheduler settings"]
    end
    
    subgraph "Scheduler Types"
        wandb_scheduler["WandbScheduler<br/>(built-in optimization)"]
        custom_scheduler["Custom Scheduler<br/>(user job)"]
    end
    
    subgraph "Execution Flow"
        create_sweep["InternalApi.upsert_sweep()"]
        create_scheduler["Scheduler.create()"]
        push_queue["Push runs to queue"]
        agent_poll["Launch Agent polls the queue"]
    end
    
    sweep_config --> create_sweep
    launch_section --> create_sweep
    scheduler_section --> create_scheduler
    
    scheduler_section -.has job.-> custom_scheduler
    scheduler_section -.no job.-> wandb_scheduler
    
    create_sweep --> push_queue
    create_scheduler --> push_queue
    push_queue --> agent_poll
```

Launch sweeps extend the regular sweep functionality with additional launch and scheduler fields for integration with the distributed Launch system.

**Sources:** [wandb/cli/cli.py:1009-1153](), [wandb/sdk/launch/sweeps/scheduler.py]()

---

## Launch Commands

### `wandb agent`

Runs an agent that polls queues and executes jobs for both launch and sweep workflows.

**Command Signature:**

```
wandb agent [QUEUE_NAME] [--entity ENTITY] [--project PROJECT]
            [--count COUNT] [--max-jobs MAX_JOBS] [--queues QUEUE...]
```

**Key Options:**

| Option         | Type      | Description                                  |
|----------------|-----------|----------------------------------------------|
| `QUEUE_NAME`   | argument  | Queue name (sweep or fully qualified entity/queue) |
| `--entity`     | option    | Entity scope for agent                       |
| `--project`    | option    | Project (for sweep agents)                   |
| `--count`      | option    | Runs to execute before exiting               |
| `--max-jobs`   | option    | Maximum concurrent jobs (launch only)        |
| `--queues`     | option*   | Multiple queues for launch agents             |

**Agent Types and Workflow:**

```mermaid
graph TB
    subgraph "Agent Command CLI"
        agent_cmd["wandb agent"]
        detect_type["Detect if Launch or Sweep Agent"]
    end
    
    subgraph "Sweep Agent"
        sweep_agent["wandb_agent.run_agent()"]
        poll_sweep["Poll Sweep Controller"]
        run_sweep_job["Run Training Script"]
    end
    
    subgraph "Launch Agent"
        launch_agent["LaunchAgent Class"]
        poll_queue["poll_from_queue()"]
        run_job["run_job()"]
        task_run_job["task_run_job()"]
    end
    
    subgraph "Job Execution"
        builder["Builder<br/>(Docker, Kaniko)"]
        runner["Runner<br/>(Local, K8s, SageMaker, Vertex)"]
        JobStatusTracker["JobAndRunStatusTracker"]
    end
    
    agent_cmd --> detect_type
    
    detect_type -.launch.-> launch_agent
    detect_type -.sweep.-> sweep_agent
    
    sweep_agent --> poll_sweep
    poll_sweep --> run_sweep_job
    
    launch_agent --> poll_queue
    poll_queue --> run_job
    run_job --> task_run_job
    
    task_run_job --> builder
    task_run_job --> runner
    task_run_job --> JobStatusTracker
```

**Launch Agent Operation:**

1. **Initialization** ([wandb/sdk/launch/agent/agent.py:197-268]()):
   - Creates backend agent record
   - Loads config (queues, max_jobs, environment, registry, builder)
   - Initializes agent run for telemetry
   
2. **Polling Loop** ([wandb/sdk/launch/agent/agent.py:579-663]()):
   - Queries backend queue for jobs every 10s (or faster if jobs pending)
   - Checks for stop signals
   
3. **Job Execution** ([wandb/sdk/launch/agent/agent.py:514-548]()):
   - Validates constraints (secure mode)
   - Creates `JobAndRunStatusTracker` for monitoring
   - Launches async job task with `task_run_job()`

4. **Job Lifecycle** ([wandb/sdk/launch/agent/agent.py:665-746]()):
   - Fetches and verifies project existence
   - Builds container image if needed
   - Submits job to configured runner (local container, K8s, SageMaker, Vertex AI)
   - Tracks status, handles failures and cleanup

**Sources:** [wandb/cli/cli.py:1155-1304](), [wandb/sdk/launch/agent/agent.py:166-663]()

---

### Launch Agent Configuration

Launch agents support configuration from several sources with precedence:

1. Command-line arguments
2. Environment variables (`WANDB_ENTITY`, `WANDB_LAUNCH_MAX_JOBS`, `WANDB_LAUNCH_QUEUES`)
3. Configuration file `~/.config/wandb/launch-config.yaml`
4. Built-in defaults

**Sample Configuration File:**

```yaml
entity: my-org
max_jobs: 4
max_schedulers: 2
queues:
  - default
  - high-priority

environment:
  type: aws
  region: us-west-2

registry:
  type: ecr
  uri: 123456789.dkr.ecr.us-west-2.amazonaws.com/my-repo

builder:
  type: docker  # or kaniko, noop
  destination: 123456789.dkr.ecr.us-west-2.amazonaws.com/my-repo
  platform: linux/amd64

verbosity: 1  # 0=quiet, 1=status, 2=debug
secure_mode: false
stopped_run_timeout: 60
```

**Configuration Model Validation:**

The schema is defined using Pydantic models in [wandb/sdk/launch/agent/config.py]() that validate:

- Builder type is one of `"docker"`, `"kaniko"`, `"noop"`
- Registry URI is valid and supports known registry services (ECR, ACR, GAR)
- Environment type is one among `"aws"`, `"gcp"`, `"azure"`
- `max_jobs` and `max_schedulers` are positive integers
- Queues are a list of strings

```mermaid
graph TB
    subgraph "Configuration Models"
        AgentConfig["AgentConfig<br/>(root model)"]
        BuilderConfig["BuilderConfig"]
        RegistryConfig["RegistryConfig"]
        EnvironmentConfig["EnvironmentConfig"]
    end
    
    subgraph "Validation Rules"
        builder_type["BuilderType enum (docker/kaniko/noop)"]
        registry_uri["Registry URI regex (ECR/ACR/GAR)"]
        env_type["EnvironmentType enum (aws/gcp/azure)"]
        queues["queues: list[str], non-empty"]
        max_jobs["max_jobs: int >= 1"]
    end
    
    AgentConfig --> BuilderConfig
    AgentConfig --> RegistryConfig
    AgentConfig --> EnvironmentConfig
    
    BuilderConfig --> builder_type
    RegistryConfig --> registry_uri
    EnvironmentConfig --> env_type
    
    AgentConfig --> queues
    AgentConfig --> max_jobs
```

**Sources:** [wandb/sdk/launch/agent/config.py:189-276](), [wandb/sdk/launch/_launch.py:58-141]()

---

## Command Execution Patterns

### Error Handling and Logging

CLI commands are wrapped with the `@display_error` decorator, which:

- Catches `wandb.Error` and other exceptions
- Logs full error tracebacks to a CLI debug log file located at `wandb/debug-cli.{username}.log` or in a temp directory fallback
- Prints user-friendly error messages and the log file path
- Exits the process with a non-zero code on error

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Command"
    participant Decorator as "@display_error"
    participant Logger as "FileHandler"
    participant Terminal
    
    User->>CLI: execute command
    
    CLI->>Decorator: function call
    
    alt Success
        Decorator->>CLI: execute
        CLI-->>User: success result
    else wandb.Error
        CLI->>Decorator: raise wandb.Error
        Decorator->>Logger: log full traceback
        Decorator->>Terminal: display error message
        Decorator->>Terminal: display log path
        Decorator-->>User: exit with error
    else Other Exception
        CLI->>Decorator: raise Exception
        Decorator->>Logger: log full traceback
        Decorator->>Terminal: display generic message
        Decorator-->>User: exit with error
    end
```

**Logging Format:**

- Timestamp, log level, thread, process
- Source file:function:line number for traceability
- Detailed error messages and stack traces

**Sources:** [wandb/cli/cli.py:48-78](), [wandb/cli/cli.py:143-159]()

---

### API Communication Pattern

Commands communicate with the backend via layered API clients, with retries and authentication handled transparently.

```mermaid
graph TB
    subgraph "CLI Layer"
        command["CLI Command<br/>(Click function)"]
    end
    
    subgraph "API Client Cache"
        _get_cling_api["_get_cling_api()"]
        global_api_cache["_api (global)"]
    end
    
    subgraph "Internal API"
        InternalApi["InternalApi"]
        client["GraphQL Client"]
        GraphQLSession["GraphQLSession"]
    end
    
    subgraph "Communication"
        auth["Authentication<br/>(api key/token)"]
        retry["retry.Retry<br/>(7-day retry window)"]
        execute["execute()<br/>(GraphQL query/mutation)"]
    end
    
    subgraph "Backend"
        graphql_endpoint["/graphql endpoint"]
        rest_api["REST API<br/>(file uploads)"]
    end
    
    command --> _get_cling_api
    _get_cling_api --> global_api_cache
    global_api_cache --> InternalApi
    
    InternalApi --> client
    client --> GraphQLSession
    
    GraphQLSession --> auth
    GraphQLSession --> retry
    GraphQLSession --> execute
    
    execute --> graphql_endpoint
    InternalApi --> rest_api
```

The API client automatically manages authentication headers, performs transient error retries, and provides upload sessions for file transfer to backend storage.

**Sources:** [wandb/cli/cli.py:165-176](), [wandb/sdk/internal/internal_api.py:218-343](), [wandb/sdk/internal/internal_api.py:363-401]()

---

## Service Configuration Parsing

Some CLI commands accept service-level configuration options in the form:

```
--service SERVICE_NAME=POLICY
```

where `POLICY` must be one of `"always"` or `"never"`.

**Parsing Implementation:**

```mermaid
graph LR
    subgraph "Input"
        cli_option["--service serviceName=policy"]
    end
    
    subgraph "Parser"
        parse_service_config["parse_service_config()"]
        validate_format["Validate '=' present"]
        validate_policy["Validate policy in {'always', 'never'}"]
    end
    
    subgraph "Output"
        config_dict["Dict[str, str]<br/>{serviceName: policy}"]
    end
    
    cli_option --> parse_service_config
    parse_service_config --> validate_format
    validate_format --> validate_policy
    validate_policy --> config_dict
```

This pattern is used for flexible toggling of service-specific behaviors in commands like `wandb launch`.

**Sources:** [wandb/cli/cli.py:110-140]()

---

## Beta Commands

The CLI exposes a `beta` command group for experimental features. These commands live in [wandb/cli/beta.py]() and enable early access to new functionality such as the `sandbox` commands.

Example usage:

```
wandb beta sandbox ls
wandb beta sandbox exec <sandbox-id> ...
```

The `sandbox` subcommands manage W&B runtime sandboxes for code isolation and resource control. This feature is deprecated in favor of the `cwsandbox` package.

**Sources:** [wandb/cli/cli.py:46](), [wandb/cli/beta_sandbox.py]()

---

# Summary

The W&B CLI is a comprehensive command set implemented around a shared API client and robust error handling infrastructure. It offers commands for user authentication, run configuration and syncing, distributed job launch and sweep orchestration, and experimental sandbox management. The CLI architecture prioritizes modularity, backend communication resiliency, and extensibility for emerging features.

---

# References

- **CLI Implementation:** [wandb/cli/cli.py:1-228]()
- **API Client:** [wandb/sdk/internal/internal_api.py:218-343]()
- **Sync Command Logic:** [wandb/cli/cli.py:464-728](), [wandb/sync.py]()
- **Launch Agent:** [wandb/cli/cli.py:1155-1304](), [wandb/sdk/launch/agent/agent.py:166-663]()
- **Sweep Commands:** [wandb/cli/cli.py:755-1153](), [wandb/sdk/wandb_sweep.py]()
- **Beta Sandbox Commands:** [wandb/cli/beta_sandbox.py]()
- **Docker Utils:** [wandb/docker/__init__.py:1-217]()
- **Verify Utilities:** [wandb/sdk/verify/verify.py]()

---

# Page: Launch System

# Launch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_launch/test_launch_kubernetes.py](tests/system_tests/test_launch/test_launch_kubernetes.py)
- [tests/system_tests/test_launch/test_launch_local_container.py](tests/system_tests/test_launch/test_launch_local_container.py)
- [tests/system_tests/test_launch/test_launch_sagemaker.py](tests/system_tests/test_launch/test_launch_sagemaker.py)
- [tests/system_tests/test_launch/test_launch_vertex.py](tests/system_tests/test_launch/test_launch_vertex.py)
- [tests/unit_tests/test_launch/conftest.py](tests/unit_tests/test_launch/conftest.py)
- [tests/unit_tests/test_launch/test_agent/test_agent.py](tests/unit_tests/test_launch/test_agent/test_agent.py)
- [tests/unit_tests/test_launch/test_runner/test_kubernetes.py](tests/unit_tests/test_launch/test_runner/test_kubernetes.py)
- [tests/unit_tests/test_launch/test_runner/test_local_container.py](tests/unit_tests/test_launch/test_runner/test_local_container.py)
- [tests/unit_tests/test_launch/test_util.py](tests/unit_tests/test_launch/test_util.py)
- [wandb/sdk/launch/_launch.py](wandb/sdk/launch/_launch.py)
- [wandb/sdk/launch/_launch_add.py](wandb/sdk/launch/_launch_add.py)
- [wandb/sdk/launch/_project_spec.py](wandb/sdk/launch/_project_spec.py)
- [wandb/sdk/launch/agent/agent.py](wandb/sdk/launch/agent/agent.py)
- [wandb/sdk/launch/agent/config.py](wandb/sdk/launch/agent/config.py)
- [wandb/sdk/launch/builder/build.py](wandb/sdk/launch/builder/build.py)
- [wandb/sdk/launch/builder/docker_builder.py](wandb/sdk/launch/builder/docker_builder.py)
- [wandb/sdk/launch/builder/kaniko_builder.py](wandb/sdk/launch/builder/kaniko_builder.py)
- [wandb/sdk/launch/environment/aws_environment.py](wandb/sdk/launch/environment/aws_environment.py)
- [wandb/sdk/launch/environment/azure_environment.py](wandb/sdk/launch/environment/azure_environment.py)
- [wandb/sdk/launch/environment/gcp_environment.py](wandb/sdk/launch/environment/gcp_environment.py)
- [wandb/sdk/launch/loader.py](wandb/sdk/launch/loader.py)
- [wandb/sdk/launch/registry/abstract.py](wandb/sdk/launch/registry/abstract.py)
- [wandb/sdk/launch/registry/elastic_container_registry.py](wandb/sdk/launch/registry/elastic_container_registry.py)
- [wandb/sdk/launch/registry/google_artifact_registry.py](wandb/sdk/launch/registry/google_artifact_registry.py)
- [wandb/sdk/launch/registry/local_registry.py](wandb/sdk/launch/registry/local_registry.py)
- [wandb/sdk/launch/runner/abstract.py](wandb/sdk/launch/runner/abstract.py)
- [wandb/sdk/launch/runner/kubernetes_monitor.py](wandb/sdk/launch/runner/kubernetes_monitor.py)
- [wandb/sdk/launch/runner/kubernetes_runner.py](wandb/sdk/launch/runner/kubernetes_runner.py)
- [wandb/sdk/launch/runner/local_container.py](wandb/sdk/launch/runner/local_container.py)
- [wandb/sdk/launch/runner/sagemaker_runner.py](wandb/sdk/launch/runner/sagemaker_runner.py)
- [wandb/sdk/launch/runner/vertex_runner.py](wandb/sdk/launch/runner/vertex_runner.py)
- [wandb/sdk/launch/utils.py](wandb/sdk/launch/utils.py)

</details>



The Weights & Biases Launch System is a service that enables users to deploy and run machine learning workloads on various computing platforms. It provides a flexible infrastructure for executing individual runs, hyperparameter sweeps, and managing distributed workloads. This document covers the architecture, components, and workflows of the Launch System. For information about regular Sweeps (without Launch), see [Sweep Orchestration](#6.3).

---

## Architecture Overview

The Launch System consists of several interconnected components that work together to manage the deployment and execution of ML workloads.

```mermaid
graph TD
    subgraph "User Interface"
        CLI["wandb CLI Commands"]
    end

    subgraph "Launch Components"
        Agent["LaunchAgent"]
        Project["LaunchProject (_project_spec.LaunchProject)"]
        Builder["Builder (DockerBuilder, KanikoBuilder)"]
        Runner["Runner (AbstractRunner)"]
    end

    subgraph "Infrastructure"
        Queue["RunQueue"]
        Registry["Container Registry (AbstractRegistry)"]
        Environment["Environment (AbstractEnvironment)"]
    end

    subgraph "Sweep Integration"
        Scheduler["Scheduler (wandb.sdk.launch.sweeps.scheduler.Scheduler)"]
        SweepConfig["Sweep Configuration"]
    end

    CLI -->|"launch"| Project
    CLI -->|"launch-sweep"| SweepConfig
    CLI -->|"agent"| Agent

    SweepConfig -->|"creates"| Scheduler
    Scheduler -->|"adds runs to"| Queue

    Agent -->|"polls jobs from"| Queue
    Agent -->|"executes runs using"| Runner

    Project -->|"provides spec for"| Builder
    Builder -->|"builds image and pushes to"| Registry
    Runner -->|"runs image with"| Environment

    Agent --> Builder
    Agent --> Runner

    CLI -.->|schedules runs| Queue
```

This architecture bridges the W&B experiment tracking system with various compute platforms by providing a consistent interface for running jobs across environments.

Sources: [wandb/sdk/launch/agent/agent.py:171-230](), [wandb/sdk/launch/_project_spec.py:69-183](), [wandb/sdk/launch/builder/build.py:89-148](), [wandb/sdk/launch/builder/kaniko_builder.py:93-184](), [wandb/sdk/launch/runner/abstract.py:108-167]()

---

## Launch CLI Commands

The Launch System provides CLI commands that allow users to launch runs, launch sweeps, and operate launch agents.

| CLI Command      | Purpose                                  | Primary Parameters                      |
|------------------|------------------------------------------|---------------------------------------|
| `wandb launch`   | Launch a single ML workload               | `--job`, `--project`, `--entity`, `--resource` |
| `wandb launch-sweep` | Initiate hyperparameter sweep           | `--queue`, `--project`, `--entity`, `--resume_id` |
| `wandb agent`    | Starts a Launch agent polling queues      | `--entity`, `--queues`, `--max-jobs`     |

Example:

```bash
wandb launch-sweep --queue my-queue --project my-project --entity my-entity config.yaml
```

Sources: [wandb/sdk/launch/_launch.py:30-147](), [wandb/cli/cli.py:928-977]()

---

## Launch Agents

### Overview

A LaunchAgent is a persistent process that polls configured run queues from the backend to retrieve jobs (runs) to execute. It manages job lifecycle including setup, execution using runners, monitoring, and reporting status.

The `LaunchAgent` class implements this core agent behavior as a singleton that is configured via a dictionary and an API client.

### Agent Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> POLLING : Agent starts
    POLLING --> RUNNING : Job received
    RUNNING --> POLLING : Finished job and other jobs remain
    RUNNING --> RUNNING: Running more jobs concurrently
    POLLING --> KILLED : Stop requested
    RUNNING --> KILLED : Stop requested
    KILLED --> [*] : Agent terminates
```

### Agent Configuration

Agents can be configured via YAML config files or environment variables. Configuration includes:

| Configuration           | Description                                     | Default          |
|------------------------|------------------------------------------------|------------------|
| `entity`               | W&B entity (user or team) to scope runs         | Current user     |
| `queues`               | List of run queues to poll                       | []               |
| `max_jobs`             | Max concurrent runs to execute                  | 1                |
| `max_schedulers`       | Max concurrent sweep schedulers                 | 1                |
| `secure_mode`          | If True, reject runs that override entrypoints | False            |
| `builder`              | Container builder configuration (e.g. Docker, Kaniko) | {}          |
| `registry`             | Registry configuration for container images    | {}               |
| `verbosity`            | Log verbosity level (0=default, 2=debug)       | 0                |

The agent runs an event loop, polling jobs from the run queue using the Launch API and submits jobs to runners after optionally building images.

### Job Queuing and Execution

Agents maintain queues of jobs fetched from the backend and handle:

- Fetching run specs from queues using API calls
- Marking items as acknowledged to prevent duplication
- Scheduling runs concurrently up to `max_jobs`
- Building Docker images if necessary (using builders)
- Running jobs asynchronously with runners
- Monitoring job completion and updating statuses

Sources: [wandb/sdk/launch/agent/agent.py:171-230, 339-364, 656-785](), [wandb/sdk/launch/_launch.py:67-146]()

---

## LaunchProject Specification

### Purpose

`LaunchProject` is the core class representing a runnable project spec within Launch. It represents all information needed to execute a run, including source code location, entrypoints, docker image, environment variables, and resource configurations.

### Sources

A project can originate from one of:

- **Docker Image**: Prebuilt container image (e.g., `python:3.8`)
- **Job Artifact**: A W&B job artifact that contains code and dependencies
- **Scheduler**: Special sweep scheduler commands

### Key Properties and Methods

```mermaid
classDiagram
    class LaunchProject {
        +uri: str
        +job: str
        +docker_image: str
        +target_entity: str
        +target_project: str
        +resource: str
        +source: LaunchSource
        +override_entrypoint: EntryPoint
        +fetch_and_validate_project()
        +get_env_vars_dict()
        +get_job_entry_point()
    }

    class LaunchSource {
        <<enumeration>>
        DOCKER
        JOB
        SCHEDULER
    }

    class EntryPoint {
        +name: str
        +command: List[str]
    }

    LaunchProject --> LaunchSource
    LaunchProject --> EntryPoint
```

- The class handles resolving source, validating the project, preparing the runtime environment, and setting up entrypoints.
- Environment variables like `WANDB_PROJECT`, `WANDB_API_KEY`, and `WANDB_RUN_ID` are generated for runs.
- Supports macro substitution in commands and environment variables.

Sources: [wandb/sdk/launch/_project_spec.py:33-183]()

---

## Builders: Docker and Kaniko

Builders are responsible for constructing Docker images required for launching projects. The launch system supports multiple builder plugins.

### DockerBuilder

- Builds images locally using the Docker daemon.
- Reads Dockerfiles, templates setup commands, installs dependencies.
- Supports base images optimized for Python versions and accelerator hardware.
- Pushes built images to configured container registries.

### KanikoBuilder

- Builds images inside Kubernetes clusters without a local Docker daemon.
- Uses a Kaniko executor container to perform builds securely in Kubernetes.
- Supports persistent volume claims or cloud storage to store build contexts.
- Manages Kubernetes jobs and waits for their completion asynchronously.

### Build Pipeline Sequence

```mermaid
sequenceDiagram
    participant LaunchProject
    participant Builder
    participant DockerDaemon
    participant Registry

    LaunchProject->>Builder: build_image(project, entrypoint)
    Builder->>LaunchProject: get Dockerfile contents and context
    Builder->>DockerDaemon or Kubernetes: build image
    DockerDaemon/Kubernetes-->>Builder: image ID or URI
    Builder->>Registry: push image (optional)
    Registry-->>Builder: image URI
    Builder-->>LaunchProject: built image URI
```

Sources: [wandb/sdk/launch/builder/build.py:89-148](), [wandb/sdk/launch/builder/kaniko_builder.py:93-184]()

---

## Registries and Environments

### Registries

Registries store container images built by builders and used by runners.

- Abstract base registry interface defines methods for authentication, pushing, and pulling images.
- Concrete implementations exist for Azure, Google Artifact Registry, Elastic Container Registry, and local registries.
  
### Environments

Environments provide credentials and configuration for launching runs in specific cloud or local contexts. Examples:

- `AwsEnvironment`
- `GcpEnvironment`
- `AzureEnvironment`
- `LocalEnvironment`

They abstract authentication, namespaces, and optimizations for the target platform.

Sources: [wandb/sdk/launch/registry/abstract.py](), [wandb/sdk/launch/environment/azure_environment.py](), [wandb/sdk/launch/environment/aws_environment.py](), [wandb/sdk/launch/environment/gcp_environment.py]()

---

## Runners

Runners execute launch jobs in various environments. Each runner implements the `AbstractRunner` interface, using a configured environment and registry.

### Local Container Runner

- Runs containers locally with `docker run`.
- Pulls images if not present.
- Manages processes and captures logs.
- Uses `LocalSubmittedRun` subprocess wrappers.

### Kubernetes Runner

- Runs jobs as Kubernetes `Job` resources.
- Uses Kubernetes async APIs (`kubernetes_asyncio`).
- Watches job and pod status for run state.
- Handles secrets and image pull policies.
- Injects wandb environment variables into container specs.

### SageMaker Runner

- Runs training jobs on AWS SageMaker.
- Manages job lifecycle via boto3 client.
- Fetches logs from CloudWatch.
- Manages training job statuses.

### Vertex Runner

- Runs custom training jobs on Google Vertex AI.
- Uses Google Cloud AI Platform SDK.
- Manages job lifecycle and status polling.
- Injects wandb environment variables and entrypoint commands.

### Runner Class Diagram

```mermaid
classDiagram
    class AbstractRunner {
        <<abstract>>
        +api: LaunchApi
        +backend_config: dict
        +run(LaunchProject, image_uri)
    }
    class AbstractRun {
        <<abstract>>
        +id: str
        +wait()
        +get_status()
        +cancel()
        +get_logs()
    }
    class LocalContainerRunner {
        +run()
    }
    class LocalSubmittedRun {
        +wait()
        +get_logs()
        +cancel()
        +get_status()
    }
    class KubernetesRunner {
        +run()
    }
    class KubernetesSubmittedRun {
        +wait()
        +get_logs()
        +cancel()
        +get_status()
    }
    class SageMakerRunner {
        +run()
    }
    class SagemakerSubmittedRun {
        +wait()
        +get_logs()
        +cancel()
        +get_status()
    }
    class VertexRunner {
        +run()
    }
    class VertexSubmittedRun {
        +wait()
        +get_logs()
        +cancel()
        +get_status()
    }

    AbstractRunner <|-- LocalContainerRunner
    AbstractRunner <|-- KubernetesRunner
    AbstractRunner <|-- SageMakerRunner
    AbstractRunner <|-- VertexRunner

    AbstractRun <|-- LocalSubmittedRun
    AbstractRun <|-- KubernetesSubmittedRun
    AbstractRun <|-- SagemakerSubmittedRun
    AbstractRun <|-- VertexSubmittedRun

    LocalContainerRunner --> LocalSubmittedRun : creates
    KubernetesRunner --> KubernetesSubmittedRun : creates
    SageMakerRunner --> SagemakerSubmittedRun : creates
    VertexRunner --> VertexSubmittedRun : creates
```

### Runner Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Runner
    participant LaunchProject
    participant Image

    Agent->>Runner: run(project, image_uri)
    Runner->>LaunchProject: get_env_vars_dict()
    Runner->>ImageRegistry: pull(image_uri)
    Runner->>ExecutionEnvironment: launch container or job
    Runner-->>Agent: return SubmittedRun instance
    
    loop Monitor run
        Agent->>SubmittedRun: get_status() / get_logs()
    end
    
    SubmittedRun-->>Agent: status updates
```

Sources: [wandb/sdk/launch/runner/abstract.py:60-167](), [wandb/sdk/launch/runner/local_container.py:40-186](), [wandb/sdk/launch/runner/kubernetes_runner.py:95-198](), [wandb/sdk/launch/runner/sagemaker_runner.py:33-194](), [wandb/sdk/launch/runner/vertex_runner.py:30-193]()

---

## Run Queuing Mechanism

The run queue is a backend service component where runs awaiting execution queue up. LaunchAgents poll these queues to fetch new run jobs.

### Queue Interaction

```mermaid
sequenceDiagram
    participant Client
    participant RunQueue
    participant LaunchAgent
    participant Runner

    Client->>RunQueue: launch_add(run_spec)
    RunQueue-->>Client: run_queue_item_id

    LaunchAgent->>RunQueue: pop_from_run_queue()
    RunQueue-->>LaunchAgent: run_spec (job)

    LaunchAgent->>RunQueue: ack_run_queue_item(run_queue_item_id)

    LaunchAgent->>Runner: run(project, image_uri)
    Runner-->>LaunchAgent: SubmittedRun

    Loop Monitor run progress

    Runner-->>LaunchAgent: run complete
    LaunchAgent->>RunQueue: update_run_status(run_queue_item_id)
```

- The queue allows asynchronous decoupling of job submission and execution.
- The agent acknowledges jobs to prevent duplicate execution.
- After the run completes, the agent updates the job status back to the system.

Sources: [wandb/sdk/launch/agent/agent.py:337-365](), [wandb/sdk/launch/_launch_add.py]()

---

## Sweep Integration

Launch integrates with W&B Sweeps for hyperparameter optimization.

### Sweep Scheduler

A `Scheduler` job orchestrates hyperparameter sweep runs by:

- Creating runs with specific hyperparameters
- Adding runs to queues for Launch agents
- Monitoring sweep state and communicating with backend API

### Sweep Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant SweepAPI
    participant Scheduler
    participant RunQueue
    participant Agent

    User->>CLI: wandb launch-sweep config.yaml
    CLI->>SweepAPI: create_sweep()
    SweepAPI-->>CLI: sweep_id

    CLI->>RunQueue: add scheduler job

    Agent->>RunQueue: pop scheduler job
    Agent->>Scheduler: run scheduler

    Scheduler->>SweepAPI: agent_heartbeat()
    SweepAPI-->>Scheduler: run commands

    loop For each run command
        Scheduler->>RunQueue: add sweep run

        Agent->>RunQueue: pop sweep run
        Agent->>Queue: execute sweep run
    end

    Scheduler->>SweepAPI: update sweep state
```

Sources: [wandb/sdk/launch/sweeps/scheduler.py](), [wandb/sdk/launch/sweeps/scheduler_sweep.py]()

---

## End-to-End Workflow Summary

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant LaunchAPI
    participant RunQueue
    participant LaunchAgent
    participant Builder
    participant Runner

    User->>CLI: wandb launch
    CLI->>LaunchAPI: construct_launch_spec()
    LaunchAPI-->>CLI: launch_spec

    CLI->>LaunchAPI: launch_add()
    LaunchAPI->>RunQueue: add run
    RunQueue-->>CLI: run_id

    LaunchAgent->>RunQueue: pop_from_run_queue()
    RunQueue-->>LaunchAgent: run_spec

    LaunchAgent->>LaunchAPI: get_launch_agent_config()
    LaunchAPI-->>LaunchAgent: configs

    LaunchAgent->>Builder: build_image()
    Builder-->>LaunchAgent: image_uri

    LaunchAgent->>Runner: run(project, image_uri)
    Runner-->>LaunchAgent: submitted_run

    LaunchAgent->>LaunchAPI: update_run_status()
    LaunchAPI-->>LaunchAgent: acknowledgment

    Note over LaunchAgent, Runner: Monitor run progress

    Runner-->>LaunchAgent: run completed
    LaunchAgent->>LaunchAPI: update_run_status(final)
```

Sources: [wandb/sdk/launch/_launch.py:173-247](), [wandb/sdk/launch/agent/agent.py:650-785]()

---

## Conclusion

The W&B Launch System provides a scalable, modular framework allowing users to deploy and manage machine learning workloads across various computing environments. With support for local containers, Kubernetes, cloud services like SageMaker and Vertex AI, flexible container image building pipelines (Docker and Kaniko), and integration with hyperparameter sweeps, it abstracts execution complexities into an extensible architecture.

Key features:

- Distributed asynchronous job queuing and execution via LaunchAgents
- Flexible project specification with `LaunchProject` class
- Multiple container build systems (Docker, Kaniko)
- Registry plugins for container image management
- Environment plugins to abstract compute platform details
- Runner plugins to execute workloads locally or in cloud clusters
- Tight integration with Sweep system for large-scale hyperparameter searches

This design enables advanced automation and deployment of ML experiments with minimal user overhead.

---

# References and Sources

- [wandb/sdk/launch/agent/agent.py](wandb/sdk/launch/agent/agent.py)
- [wandb/sdk/launch/_launch.py](wandb/sdk/launch/_launch.py)
- [wandb/sdk/launch/_project_spec.py](wandb/sdk/launch/_project_spec.py)
- [wandb/sdk/launch/builder/build.py](wandb/sdk/launch/builder/build.py)
- [wandb/sdk/launch/builder/kaniko_builder.py](wandb/sdk/launch/builder/kaniko_builder.py)
- [wandb/sdk/launch/runner/abstract.py](wandb/sdk/launch/runner/abstract.py)
- [wandb/sdk/launch/runner/local_container.py](wandb/sdk/launch/runner/local_container.py)
- [wandb/sdk/launch/runner/kubernetes_runner.py](wandb/sdk/launch/runner/kubernetes_runner.py)
- [wandb/sdk/launch/runner/sagemaker_runner.py](wandb/sdk/launch/runner/sagemaker_runner.py)
- [wandb/sdk/launch/runner/vertex_runner.py](wandb/sdk/launch/runner/vertex_runner.py)
- [wandb/sdk/launch/_launch_add.py](wandb/sdk/launch/_launch_add.py)
- [wandb/sdk/launch/sweeps/scheduler.py](wandb/sdk/launch/sweeps/scheduler.py)
- [wandb/sdk/launch/sweeps/scheduler_sweep.py](wandb/sdk/launch/sweeps/scheduler_sweep.py)

---

# Page: Sweep Orchestration

# Sweep Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/sweeps/scheduler/api.go](core/internal/sweeps/scheduler/api.go)
- [core/internal/sweeps/scheduler/api_test.go](core/internal/sweeps/scheduler/api_test.go)
- [core/internal/sweeps/scheduler/consts.go](core/internal/sweeps/scheduler/consts.go)
- [core/internal/sweeps/scheduler/failurepolicy.go](core/internal/sweeps/scheduler/failurepolicy.go)
- [core/internal/sweeps/scheduler/failurepolicy_test.go](core/internal/sweeps/scheduler/failurepolicy_test.go)
- [core/internal/sweeps/scheduler/ipcsessionbroker.go](core/internal/sweeps/scheduler/ipcsessionbroker.go)
- [core/internal/sweeps/scheduler/ipcsessionbroker_test.go](core/internal/sweeps/scheduler/ipcsessionbroker_test.go)
- [core/internal/sweeps/scheduler/polling.go](core/internal/sweeps/scheduler/polling.go)
- [core/internal/sweeps/scheduler/polling_test.go](core/internal/sweeps/scheduler/polling_test.go)
- [core/internal/sweeps/scheduler/scheduler.go](core/internal/sweeps/scheduler/scheduler.go)
- [core/internal/sweeps/scheduler/scheduler_test.go](core/internal/sweeps/scheduler/scheduler_test.go)
- [core/internal/sweeps/scheduler/statemachine.go](core/internal/sweeps/scheduler/statemachine.go)
- [core/internal/sweeps/scheduler/statemachine_test.go](core/internal/sweeps/scheduler/statemachine_test.go)
- [core/internal/sweeps/scheduler/telemetry.go](core/internal/sweeps/scheduler/telemetry.go)
- [core/internal/sweeps/scheduler/telemetry_internal_test.go](core/internal/sweeps/scheduler/telemetry_internal_test.go)
- [core/internal/sweeps/scheduler/telemetry_test.go](core/internal/sweeps/scheduler/telemetry_test.go)
- [core/internal/sweeps/schedulertest/mocktaskresolver.go](core/internal/sweeps/schedulertest/mocktaskresolver.go)
- [core/internal/sweeps/schedulertest/receive.go](core/internal/sweeps/schedulertest/receive.go)
- [core/pkg/service_go_proto/wandb_sweep_scheduler.pb.go](core/pkg/service_go_proto/wandb_sweep_scheduler.pb.go)
- [tests/system_tests/test_sweep/mock_scripts/parent_script_with_term_timeout.py](tests/system_tests/test_sweep/mock_scripts/parent_script_with_term_timeout.py)
- [tests/system_tests/test_sweep/test_launch_scheduler.py](tests/system_tests/test_sweep/test_launch_scheduler.py)
- [tests/system_tests/test_sweep/test_wandb_sweep.py](tests/system_tests/test_sweep/test_wandb_sweep.py)
- [tests/unit_tests/test_public_api/test_sweeps.py](tests/unit_tests/test_public_api/test_sweeps.py)
- [tests/unit_tests/test_wandb_agent/conftest.py](tests/unit_tests/test_wandb_agent/conftest.py)
- [tests/unit_tests/test_wandb_agent/test_cli_agent.py](tests/unit_tests/test_wandb_agent/test_cli_agent.py)
- [tests/unit_tests/test_wandb_agent/test_pyagent.py](tests/unit_tests/test_wandb_agent/test_pyagent.py)
- [tests/unit_tests/test_wandb_agent_signals.py](tests/unit_tests/test_wandb_agent_signals.py)
- [tests/unit_tests/test_wandb_agent_teardown.py](tests/unit_tests/test_wandb_agent_teardown.py)
- [wandb/agents/pyagent.py](wandb/agents/pyagent.py)
- [wandb/proto/v5/wandb_sweep_scheduler_pb2.py](wandb/proto/v5/wandb_sweep_scheduler_pb2.py)
- [wandb/proto/v5/wandb_sweep_scheduler_pb2.pyi](wandb/proto/v5/wandb_sweep_scheduler_pb2.pyi)
- [wandb/proto/v6/wandb_sweep_scheduler_pb2.py](wandb/proto/v6/wandb_sweep_scheduler_pb2.py)
- [wandb/proto/v6/wandb_sweep_scheduler_pb2.pyi](wandb/proto/v6/wandb_sweep_scheduler_pb2.pyi)
- [wandb/proto/v7/wandb_sweep_scheduler_pb2.py](wandb/proto/v7/wandb_sweep_scheduler_pb2.py)
- [wandb/proto/v7/wandb_sweep_scheduler_pb2.pyi](wandb/proto/v7/wandb_sweep_scheduler_pb2.pyi)
- [wandb/proto/wandb_sweep_scheduler.proto](wandb/proto/wandb_sweep_scheduler.proto)
- [wandb/sdk/launch/sweeps/__init__.py](wandb/sdk/launch/sweeps/__init__.py)
- [wandb/sdk/launch/sweeps/scheduler.py](wandb/sdk/launch/sweeps/scheduler.py)
- [wandb/sdk/launch/sweeps/scheduler_sweep.py](wandb/sdk/launch/sweeps/scheduler_sweep.py)
- [wandb/sdk/launch/sweeps/utils.py](wandb/sdk/launch/sweeps/utils.py)
- [wandb/sdk/wandb_sweep.py](wandb/sdk/wandb_sweep.py)
- [wandb/sdk/wandb_watch.py](wandb/sdk/wandb_watch.py)
- [wandb/wandb_agent.py](wandb/wandb_agent.py)
- [wandb/wandb_controller.py](wandb/wandb_controller.py)

</details>



This document describes the architecture and implementation details of the Weights & Biases (wandb) sweep orchestration system. Sweeps enable distributed hyperparameter optimization experiments by coordinating multiple agents that execute runs with varying hyperparameters, track their states, and optimize the search over configurations.

The page covers:

- Sweep configurations and search strategies
- Sweep agents and their lifecycle management
- The sweep controller responsible for high-level coordination
- The launch scheduler for integrating sweeps with the launch system
- The Go-based sweeps scheduler implementation in wandb-core

## Overview

Sweep orchestration in wandb distributes hyperparameter configurations across agents that perform runs, monitors their status, and uses search algorithms to optimize sweep outcomes. It provides mechanisms for early stopping, failure recovery, and scalability via multiple workers.

The main components organized by system boundary are:

- **User-facing:** CLI and SDK interfaces for creating sweeps and launching agents
- **Orchestration Layer:** Sweep Controller (`wandb_controller._WandbController`) and Sweep Scheduler (`scheduler.Scheduler`) manage scheduling and run state coordination
- **Execution Layer:** Sweep Agents (`wandb_agent.Agent`), including Python agents (`pyagent.Agent`), execute individual runs
- **Backend Services:** The W&B backend API and Launch system handle run registration, scheduling, and state persistence

```mermaid
graph TD
    subgraph "User Interaction"
        CLI["CLI/SDK Interface"]
        User["User Code / Function"]
    end

    subgraph "Orchestration Layer"
        Controller["Sweep Controller<br>(wandb_controller._WandbController)"]
        Scheduler["Scheduler<br>(wandb.sdk.launch.sweeps.scheduler.Scheduler)"]
    end

    subgraph "Execution Layer"
        Agent["Sweep Agent<br>(wandb_agent.Agent)"]
        PyAgent["Python Agent<br>(pyagent.Agent)"]
        RunProcess["Agent Process<br>(wandb_agent.AgentProcess)"]
    end

    subgraph "Backend Services"
        Backend["W&B Backend API"]
        Queue["Launch Queue"]
    end

    CLI -->|"Create sweep"| Backend
    CLI -->|"Launch agents"| Agent
    User -->|"Pass function"| PyAgent

    Backend -->|"Provide configs"| Agent
    Backend -->|"Register runs"| Scheduler

    Controller -->|"Search algorithms, early stopping"| Backend
    Controller -->|"Schedule runs"| Backend

    Scheduler -->|"Manage workers"| Agent
    Scheduler -->|"Add runs to queue"| Queue

    Agent -->|"Run subprocess or function"| RunProcess
    PyAgent -->|"Run function in-process"| User

    Agent -->|"Report results"| Backend
    PyAgent -->|"Report results"| Backend
```

Sources: [wandb/wandb_agent.py:1-181](), [wandb/wandb_controller.py:50-200](), [wandb/sdk/launch/sweeps/scheduler.py:40-214](), [wandb/agents/pyagent.py:1-206]()

---

## Sweep Configuration and Search Strategies

Sweeps are configured via a YAML dictionary defining parameter distributions, optimization metrics, early stopping behavior, and the training program.

- Sweep configuration is typically defined by the user or programmatically constructed using `wandb.controller()`.
- Search strategies supported include "random", "grid", and potentially custom algorithms configured via the controller.
- The sweep configuration undergoes validation, and violations are logged as warnings.

Example of creating a sweep controller and configuring search:

```python
controller = wandb.controller()
controller.configure_search('random')
controller.configure_program('train.py')
controller.configure_parameter('learning_rate', min=0.0001, max=0.1)
controller.create()
```

Hyperparameter values are sampled by the controller's search function, which produces new trial configurations.

Sources: [wandb/wandb_controller.py:130-203](), [wandb/sdk/launch/sweeps/utils.py:24-55, 83-94]()

---

## Sweep Agent

The sweep agent is responsible for receiving run configurations, executing experiments, and reporting results. There are two variants:

- **CLI Agent (`wandb_agent.Agent`)**: Typically runs as a separate process, launches subprocesses for runs, manages signals and termination
- **Python Agent (`pyagent.Agent`)**: Runs in-process with the user code, executing a function for each trial configuration

### Agent Lifecycle and State Management

The agent tracks sweep runs and runs them until completion, failure, or user stop. A termination tier system manages graceful shutdown:

```mermaid
stateDiagram-v2
    [*] --> RUNNING : Agent started & registered
    RUNNING --> WAITING_FOR_CHILDREN : Received first signal
    WAITING_FOR_CHILDREN --> TERMINATE_AND_WAIT : Sent SIGTERM to child processes
    TERMINATE_AND_WAIT --> KILL_CHILDREN : Force killed children with SIGKILL
    KILL_CHILDREN --> [*]
```

The agent maintains:

- Registered runs and their status (`_run_status`, e.g., RUNNING, STOPPED)
- Run threads or subprocesses executing training functions or commands
- Heartbeat loop communicating with the backend for new commands

Example of registering and starting an agent run:

```python
agent = _register_agent(api, socket.gethostname(), sweep_id, entity, project)
agent_id = agent["id"]

command = _agent_heartbeat(api, agent_id, metrics, run_states)
if command["type"] == "run":
    proc = AgentProcess(command=command_list, env=env)
    proc.run()
```

Graceful shutdown attempts to terminate runs, escalating to kill after timeout.

Sources: [wandb/wandb_agent.py:81-181, 315-376](), [wandb/agents/pyagent.py:80-206]()

### Run Execution Flow

The agent executes individual runs by either:

- Launching a subprocess with the specified command and environment variables
- Executing a Python function passed by the user (in the python agent)

Run monitoring includes:

- Polling subprocess or thread to check completion
- Catching exceptions and logging errors
- Reporting run status back to the backend

```mermaid
flowchart TD
    A[Agent receives run command] --> B[Prepare environment]
    B --> C[Write config file]
    C --> D{Function user-provided?}
    D -->|Yes| E[Execute function in thread]
    D -->|No| F[Launch subprocess]
    E --> G[Monitor run]
    F --> G
    G --> H{Run finished?}
    H -->|No| G
    H -->|Yes| I[Send completion status to backend]
    I --> J[Clean up resources]
```

Sources: [wandb/wandb_agent.py:348-422](), [wandb/agents/pyagent.py:155-200]()

---

## Sweep Controller

The sweep controller (`wandb_controller._WandbController`) coordinates the sweep at a high level by managing:

- The global sweep state and configuration
- Search strategy invocation to produce hyperparameter sets
- Scheduling of runs to be executed by agents
- Early stopping decisions for experiments based on metrics

Internally, the controller maintains data structures to synchronize local scheduling with the backend’s scheduler state.

Key methods:

- `search()` returns next hyperparameters to try
- `schedule()` schedules a run with given parameters
- `stopping()` identifies runs to terminate

The controller supports several modes of operation:

- Manual loop stepping (`step()`) for fine control
- Automatic sweep run until completion (`run()`)

Sources: [wandb/wandb_controller.py:95-180](), [wandb/wandb_controller.py:300-450]()

---

## Sweep Scheduler

The sweep scheduler (`scheduler.Scheduler` abstract base class) mediates between the controller and the execution environment via workers. It implements:

- Worker management (registering agents/workers)
- Run lifecycle tracking (pending, running, stopped)
- Polling the backend for new runs and status updates
- Scheduling runs into the launch queue

Concrete scheduler implementations include `SweepScheduler` for classic W&B sweeps.

### Scheduler States

The scheduler state machine enumerates states like:

- PENDING
- STARTING
- RUNNING
- FLUSH_RUNS (run limit reached)
- COMPLETED
- FAILED
- STOPPED
- CANCELLED

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> STARTING
    STARTING --> RUNNING
    RUNNING --> FLUSH_RUNS
    FLUSH_RUNS --> COMPLETED
    RUNNING --> STOPPED
    RUNNING --> FAILED
    STOPPED --> [*]
    FAILED --> [*]
    COMPLETED --> [*]
```

### Worker Management

The scheduler tracks workers and their state:

```python
@property
def busy_workers(self) -> dict[int, _Worker]:
    busy = {}
    for _, run in self._yield_runs():
        busy[run.worker_id] = self._workers[run.worker_id]
    return busy

@property
def available_workers(self) -> dict[int, _Worker]:
    if not self._workers:
        return {}
    return {wid: w for wid, w in self._workers.items() if wid not in self.busy_workers}
```

Multiple workers enable parallel scheduling without conflicts.

### Integration with Launch System

The scheduler adds jobs to the Launch queue for worker execution, linking sweep runs with launch jobs and agents.

Sources: [wandb/sdk/launch/sweeps/scheduler.py:50-220, 230-300](), [wandb/sdk/launch/sweeps/scheduler_sweep.py:10-90]()

---

## Go Sweeps Scheduler

The core/internal Go package `core/internal/sweeps/scheduler/scheduler.go` implements a native scheduler for managing sweep state and coordinating run requests with:

- Polling interval and batch size configuration
- Run lifecycle tracking with states such as TrackingInFlight, TrackingDormant, TrackingRetired
- Maintaining an internal map of runs keyed by optimizer run IDs
- Synchronizing with the backend via GraphQL API

Key Go types and interfaces include:

- `Scheduler` struct managing the sweep lifecycle
- `Clock` interface for testable timing abstraction
- `trackedRun` encapsulating each run's state and metadata
- `SchedulerParams` used for constructing a scheduler instance

### Scheduler Polling Loop Architecture

The scheduler runs a loop that:

- Polls the backend for sweep state and new run suggestions
- Adds new runs to internal tracking and the launch queue
- Manages pruning and early stopping
- Emits telemetry and logging for observability

```mermaid
sequenceDiagram
    participant GoScheduler as Go Scheduler
    participant BackendAPI as Backend GraphQL API
    participant LaunchQueue as Launch Queue
    Note over GoScheduler: Poll loop every PollInterval

    GoScheduler->>BackendAPI: Query sweep state and new runs
    BackendAPI-->>GoScheduler: Sweep state, suggested runs
    GoScheduler->>GoScheduler: Update internal run state
    GoScheduler->>LaunchQueue: Enqueue new runs for execution
    LaunchQueue->>Agent: Agent pulls run jobs
    Agent->>BackendAPI: Report completed run status
```

Sources: [core/internal/sweeps/scheduler/scheduler.go:1-194](), [core/internal/sweeps/scheduler/telemetry.go]()

---

## Data Flows and Interactions

### Natural Language to Code Entity Mapping Diagram

```mermaid
graph LR
    User["User / CLI / SDK"]
    Controller["Sweep Controller<br>(_WandbController)"]
    Scheduler["Go Scheduler<br>(core/internal/sweeps/scheduler.Scheduler)"]
    PyAgent["Python Agent<br>(pyagent.Agent)"]
    CliAgent["CLI Agent<br>(wandb_agent.Agent)"]
    RunProcess["Run Process<br>(wandb_agent.AgentProcess)"]
    BackendAPI["W&B Backend API"]
    LaunchQueue["Launch Queue"]
    LaunchAgent["Launch Agent"]
    Runner["Runner (executes jobs)"]

    User -->|creates sweeps| Controller
    Controller -->|fetches & schedules runs| BackendAPI
    BackendAPI -->|tracks state| Controller
    Controller -->|schedules sweeps| Scheduler
    Scheduler -->|polls runs & updates run states| BackendAPI
    Scheduler -->|adds runs| LaunchQueue
    LaunchQueue -->|jobs| LaunchAgent
    LaunchAgent -->|executes run| Runner
    Runner -->|reports results| BackendAPI

    Scheduler -->|manages workers| PyAgent
    Scheduler -->|manages workers| CliAgent
    CliAgent -->|launches subprocess runs| RunProcess
    PyAgent -->|runs in-process| User
    RunProcess -->|logs and metrics| BackendAPI
```

### Component and Code Entity Correspondence

```mermaid
graph TD
    subgraph "Python SDK Layer"
        wandb_controller["_WandbController class\n(wandb/wandb_controller.py)"]
        wandb_agent["Agent class\n(wandb/wandb_agent.py)"]
        pyagent["Agent class\n(wandb/agents/pyagent.py)"]
    end

    subgraph "Launch Layer"
        launch_scheduler["Scheduler ABC class\n(wandb/sdk/launch/sweeps/scheduler.py)"]
        scheduler_sweep["SweepScheduler class\n(wandb/sdk/launch/sweeps/scheduler_sweep.py)"]
    end

    subgraph "Go Core Layer"
        go_scheduler["Scheduler struct\n(core/internal/sweeps/scheduler/scheduler.go)"]
    end

    User --> wandb_controller
    wandb_controller --> launch_scheduler
    launch_scheduler --> scheduler_sweep
    scheduler_sweep --> wandb_agent
    wandb_agent --> pyagent
    launch_scheduler --> go_scheduler
```

---

## Summary

The wandb sweep orchestration system enables scalable and robust hyperparameter search by separating concerns between:

- **Controller Layers** implementing search algorithms, scheduling logic, and early stopping
- **Scheduler Layers** managing sweep worker lifecycles and integrating with the launch system
- **Agent Layers** executing individual training runs (process-based or in Python threads)
- **Backend Services** persisting run state and coordinating distributed components

The system features fault-tolerant process management, flexible configuration formats, multi-worker coordination, and telemetry for observability.

---

# References

- `wandb/wandb_agent.py:1-181` (Agent and process management)
- `wandb/agents/pyagent.py:1-206` (Python agent)
- `wandb/wandb_controller.py:50-200` (Sweep controller)
- `wandb/sdk/launch/sweeps/scheduler.py:40-214` (Scheduler base class and logic)
- `wandb/sdk/launch/sweeps/scheduler_sweep.py:10-90` (Scheduler implementation for classic sweeps)
- `wandb/sdk/launch/sweeps/utils.py:24-94` (Sweep config parsing and command construction)
- `core/internal/sweeps/scheduler/scheduler.go:1-194` (Go scheduler implementation)

Sources: Above files

---

# Page: Jobs and Launch Inputs

# 5.4 Jobs and Launch Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/pkg/launch/config_files.go](core/pkg/launch/config_files.go)
- [core/pkg/launch/job_builder.go](core/pkg/launch/job_builder.go)
- [core/pkg/launch/job_builder_test.go](core/pkg/launch/job_builder_test.go)
- [core/pkg/launch/wandb_config.go](core/pkg/launch/wandb_config.go)
- [tests/unit_tests/test_job_builder.py](tests/unit_tests/test_job_builder.py)
- [tests/unit_tests/test_launch/test_inputs/test_internal.py](tests/unit_tests/test_launch/test_inputs/test_internal.py)
- [tests/unit_tests/test_wandb_settings.py](tests/unit_tests/test_wandb_settings.py)
- [wandb/sdk/internal/job_builder.py](wandb/sdk/internal/job_builder.py)
- [wandb/sdk/launch/__init__.py](wandb/sdk/launch/__init__.py)
- [wandb/sdk/launch/create_job.py](wandb/sdk/launch/create_job.py)
- [wandb/sdk/launch/inputs/internal.py](wandb/sdk/launch/inputs/internal.py)
- [wandb/sdk/launch/inputs/manage.py](wandb/sdk/launch/inputs/manage.py)
- [wandb/sdk/launch/inputs/schema.py](wandb/sdk/launch/inputs/schema.py)

</details>



This page provides a detailed technical overview of the Jobs and Launch Inputs systems in the Weights & Biases (W&B) codebase. It covers the creation of launch jobs, the `JobBuilder` implementations in Python and Go, management of launch inputs including configuration file tracking, and the interaction between the Python SDK and the Go backend processes.

---

## 5.4.1 Overview

Launch jobs in W&B encapsulate a machine learning training or inference job, including its code, environment, runtime, and associated inputs. These jobs can be created locally or from existing artifacts or git repositories, then executed in distributed or cloud environments.

Launch inputs encompass the configuration parameters and files associated with a job that influence its execution. These inputs can be staged, validated against schemas, and sent to the backend in a structured manner.

The launch job and input systems span multiple layers of the W&B architecture, including:

- Python SDK invocation and job builder logic (`wandb.sdk.launch.create_job`, `wandb.sdk.internal.job_builder`)
- Go-based core service `JobBuilder` implementation (`core/pkg/launch/job_builder.go`)
- Launch inputs management and schema validation (`wandb.sdk.launch.inputs.internal` and `manage.py`)
- Temporary configuration file handling and job input argument staging

---

## 5.4.2 Job Creation in Python

### `create_job()` Function

The entry point for creating a launch job from the Python SDK is the `create_job()` function in `wandb/sdk/launch/create_job.py`. This function takes parameters like:

- `path`: directory path to code or context
- `job_type`: type string ("git", "code", or "image")
- Optional: `entity`, `project`, `name`, `description`, `aliases`, `runtime`, `entrypoint`, `git_hash`, `build_context`, `dockerfile`

`create_job()` instantiates a `LaunchApi` client that manages API communications with the backend, then calls the internal `_create_job()` helper which:

1. Validates inputs (e.g. artifact name safety, Python runtime version format).
2. Creates job metadata and requirements files in a temp directory.
3. Initializes a hidden W&B run configured to disable automatic job creation.
4. Configures a `JobBuilder` for the job type.
5. If `job_type` is `"code"`, calls `_make_code_artifact()` to produce a code artifact.
6. Uses the `JobBuilder.build()` method to construct the final job artifact, which internally reads metadata and generates the job spec file (`wandb-job.json`).

The result is an `Artifact` instance representing the launched job, which contains all necessary information and files to execute the workload reliably and reproducibly.

_Notable validations:_ Artifact names are sanitized via `make_artifact_name_safe()`, and runtime versions must match Python 3.x patterns.

Example usage snippet:

```python
artifact_job = wandb.create_job(
    job_type="code",
    path=".",
    entity="wandb",
    project="jobs",
    name="my-train-job",
    description="My training job",
    aliases=["train"],
    runtime="3.10",
    entrypoint="train.py",
)
artifact_job.call()
```

_Sources: `wandb/sdk/launch/create_job.py:37-111`_

---

## 5.4.3 Python `JobBuilder` Class

The `JobBuilder` class in `wandb/sdk/internal/job_builder.py` encapsulates the logic to turn run metadata, code, and environment information into launch jobs.

### Initialization and State

- The constructor initializes with W&B `Settings` and a directory to work in for files.
- It tracks metadata, configuration, job aliases, summary output types, and environment info.
- Supports toggling disablement of job creation.
- Tracks whether the run is a notebook run (e.g., Jupyter).

### Key Attributes

- `_config`: The dictionary of input configuration parameters.
- `_summary`: Dictionary representing output types from the run.
- `_aliases`: List of aliases for the job.
- `_partial_source_id`: For incremental job creation with partial source artifacts.
- `_is_notebook_run`: Boolean detection of notebook environment.

### Important Properties

- `.input_types`: Uses `TypeRegistry` to infer JSON schema-compatible types from `_config`.
- `.output_types`: Similarly infers type description from `_summary`.

### Core Methods

- `build(api, dockerfile=None, build_context=None, base_image=None)`:
  Orchestrates the creation of the job artifact. It:
  - Loads `wandb-metadata.json` to read runtime and source metadata.
  - Constructs the `wandb-job.json` file describing the job source (repo, artifact, or image).
  - Freezes pip requirements to `requirements.frozen.txt`.
  - Creates an `Artifact` with type "job" and adds the generated metadata and requirements files to it.
  - Uploads the artifact with provided API.

- `handleMetadataFile()`:
  Parses `wandb-metadata.json` into internal `RunMetadata` structure.

- `set_config()` and `set_summary()`:
  Set the config and summary dictionaries to assist in type inference.

- `set_partial_source_id(source_id)`:
  For partial or incremental artifacts used in job building.

### Source Types Supported

- Repo (git-based source)
- Artifact (code as an artifact)
- Image (container image)

### Logging and Verbosity

- Supports logging via standard W&B logging, and prints verbose output when enabled.

---

## 5.4.4 Go `JobBuilder`

The Go backend counterpart exists in `core/pkg/launch/job_builder.go`, which handles job creation at the service level.

### `JobBuilder` Structure

- Holds configuration settings, logger, and flags like `Disable`.
- Manages job partial IDs, run code artifact references, verbosity.
- Tracks config files and wandb.config parameters passed as job inputs.
- Detects notebook runs similarly.

### Sources and Metadata

Defines interfaces and structs for job sources:

- `GitSource`: Holds git commit and remote URL with entrypoint info.
- `ArtifactSource`: Refers to an existing artifact source.
- `ImageSource`: References a container image by name.

All implement the `Source` interface with methods to retrieve source type and related fields.

### Operation Highlights

- `Build(ctx, gql, _)` builds the job artifact, reading files such as `wandb-metadata.json`, `requirements.txt`, and generating the `wandb-job.json` descriptor.
- Uses configured include/exclude paths on `wandb.config` and other input files to build filtered schemas.
- Generates aliases and versioning for job artifacts, ensuring reproducibility.
- Applies sanitization for artifact names similar to the Python logic.

---

## 5.4.5 Launch Inputs Management

Inputs to jobs—including configuration files and parameters—are carefully managed and validated before job submission.

### Temporary Directory Management

`ConfigTmpDir` singleton (in `wandb/sdk/launch/inputs/internal.py`) manages a temporary directory `_wandb_configs` where config files are copied and staged.

### Job Input Arguments

`JobInputArguments` class encapsulates the input specification including:

- Include and exclude path filters (list of strings)
- Optional input JSON schema for validation
- File path for config files
- `run_config` boolean flag indicating if this is a run config input

### Staging Inputs

When no active run exists, inputs are staged in the singleton `StagedLaunchInputs`. Upon creation of a run, they are flushed and published.

### Publishing Inputs

The function `_publish_job_input()` applies the inputs to a run, using the run's backend interface:

- Copies config files to the staging directory.
- Sends include/exclude filters and input schema to the backend.
- Sets the `run_config` flag as needed.

### Schema Preparation and Validation

- User-provided input schemas are prepared using `_prepare_schema()` to replace `$ref` references and flatten `allOf` lists.
- Validated against a meta JSON schema (`META_SCHEMA`) defined in `wandb/sdk/launch/inputs/schema.py`.
- Validation errors raise `LaunchError`.

### Utility Functions

- Split dot-separated paths allowing escaped dots (`\.`) with careful validation.
- Config file path validation and override utilities.

---

## 5.4.6 Configuration File Tracking

Configuration files designated as inputs are tracked for schema inference and filtering.

### Config File Parameter

Defined in Go (`core/pkg/launch/config_files.go`), the `configFileParameter` holds:

- Relative path of the config file.
- Include and exclude paths (filters).
- Optional JSON schema string.

### Schema Generation

Method `generateConfigFileSchema()` loads the config file, filters it according to include/exclude paths, and infers the data types with `data_types.ResolveTypes()` for launching.

This mechanism allows selective parameterization of config files for sweep and launch jobs.

---

## 5.4.7 Data Flow Summary

```mermaid
flowchart TD
    UserInput["User code calls\nwandb.create_job()"]
    PythonInit["Init: wandb.init(disable_job_creation=True)"]
    JobBuilderPy["Python JobBuilder\n(wandb.sdk.internal.job_builder.JobBuilder)"]
    MetadataFiles["Creates/Reads\nwandb-metadata.json\nrequirements.txt"]
    CreatesArtifact["Creates Job Artifact\n(wandb Artifact)"]
    LaunchApi["LaunchApi client\nAPI interactions"]
    GoJobBuilder["Go JobBuilder\ncore/pkg/launch/job_builder.go"]
    JobArtifact["Artifact upload\nand storage"]
    LaunchInputs["Launch Inputs Management\n(wandb.sdk.launch.inputs.internal)"]
    TmpDir["ConfigTmpDir singleton\nTemp dir for configs"]
    ConfigFiles["Config File Tracking\n(core/pkg/launch/config_files.go)"]

    UserInput --> PythonInit --> JobBuilderPy
    JobBuilderPy --> MetadataFiles
    JobBuilderPy --> CreatesArtifact
    CreatesArtifact --> LaunchApi
    LaunchApi --> GoJobBuilder
    GoJobBuilder --> JobArtifact

    UserInput --> LaunchInputs
    LaunchInputs --> TmpDir
    TmpDir --> ConfigFiles

    style UserInput fill:#f9f,stroke:#333,stroke-width:1px
    style JobBuilderPy fill:#bbf,stroke:#333,stroke-width:1px
    style GoJobBuilder fill:#bbf,stroke:#333,stroke-width:1px
    style LaunchInputs fill:#dfd,stroke:#333,stroke-width:1px
```

_Sources: `wandb/sdk/launch/create_job.py`, `wandb/sdk/internal/job_builder.py`, `core/pkg/launch/job_builder.go`, `wandb/sdk/launch/inputs/internal.py`, `core/pkg/launch/config_files.go`_

---

## 5.4.8 Key Code Entities and Their Roles

```mermaid
graph TB
    subgraph Python SDK
        create_job["create_job()"]
        JobBuilderPy["JobBuilder (Python)"]
        LaunchApi["LaunchApi"]
        StagedLaunchInputs["StagedLaunchInputs"]
    end

    subgraph Go Core Service
        JobBuilderGo["JobBuilder (Go)"]
        ConfigFileParam["configFileParameter"]
        WandbConfigParam["launchWandbConfigParameters"]
    end

    create_job --> JobBuilderPy
    JobBuilderPy --> LaunchApi
    LaunchApi --> JobBuilderGo
    StagedLaunchInputs --> JobBuilderPy
    JobBuilderGo --> ConfigFileParam
    JobBuilderGo --> WandbConfigParam
```

- `create_job()`: User-facing Python API entry point to create launch jobs.
- `JobBuilder` (Python): Encapsulates job artifact creation using local metadata and settings.
- `LaunchApi`: Manages backend API communication for job creation.
- `JobBuilder` (Go): Service-side job artifact constructor and uploader.
- `StagedLaunchInputs`: Singleton on Python side for managing staged launch input arguments.
- `configFileParameter` & `launchWandbConfigParameters` (Go): Represent file and wandb.config inputs with include/exclude filters and schema.

_Sources: `wandb/sdk/launch/create_job.py`, `wandb/sdk/internal/job_builder.py`, `core/pkg/launch/job_builder.go`, `wandb/sdk/launch/inputs/internal.py`, `core/pkg/launch/wandb_config.go`, `core/pkg/launch/config_files.go`_

---

## Summary

The Jobs and Launch Inputs subsystem is a multi-layered implementation spanning user-facing Python APIs and backend Go services. The Python `create_job()` function initializes a hidden run and delegates artifact creation to a `JobBuilder` instance that packages job metadata, configurations, and code into a reproducible artifact.

The Go `JobBuilder` supplements this by managing the job metadata, schemas for inputs, and artifact lifecycle at the service level. Configuration files and wandb.config parameters are carefully staged, filtered, and validated using JSON schemas, with a temporary directory structure ensuring config file tracking for launch execution.

Together, these components orchestrate a robust system facilitating reproducible, configurable, and portable job launches in the W&B ecosystem.

---

# End of 5.4 Jobs and Launch Inputs

---

### Sources

- `wandb/sdk/launch/create_job.py:1-207`  
- `wandb/sdk/internal/job_builder.py:1-215`  
- `core/pkg/launch/job_builder.go:1-255`  
- `wandb/sdk/launch/inputs/internal.py:1-204`  
- `core/pkg/launch/config_files.go:1-71`  
- `core/pkg/launch/wandb_config.go:1-66`

---

# Page: Internal Communication

# Internal Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wandb/sdk/interface/interface.py](wandb/sdk/interface/interface.py)
- [wandb/sdk/interface/interface_queue.py](wandb/sdk/interface/interface_queue.py)
- [wandb/sdk/interface/interface_shared.py](wandb/sdk/interface/interface_shared.py)
- [wandb/sdk/interface/interface_sock.py](wandb/sdk/interface/interface_sock.py)

</details>



The Weights & Biases (wandb) SDK employs a robust internal communication architecture to separate user-facing code from background processes that handle network communication, file uploads, and system metrics. This communication is realized via message-passing with Protocol Buffer (protobuf) messages between components, often crossing process boundaries. This page presents a high-level overview of the internal message protocol, the interface abstractions for sending and receiving messages, and the main components responsible for processing those messages.

Related child pages provide deeper technical insight into message handling ([Message Handling](#6.1)) and the interface layer ([Interface Layer](#6.2)).

---

## Overview

The SDK architecture separates the user Python process from an internal service process to isolate concerns such as network I/O and state persistence. Communication between the processes occurs over two Python queues:

- A **Record Queue** (`record_q`) carrying `Record` protobuf messages from the user process to the internal service process.
- A **Result Queue** (`result_q`) carrying `Result` protobuf messages from the internal service back to the user process.

The user-facing SDK methods (e.g., `wandb.init()`, `wandb.log()`) generate `Record` messages that are dispatched through an interface layer into the record queue. The internal service uses a `HandleManager` to consume records, invoking correct handlers based on message type, and a `SendManager` to perform backend API calls and emit results. Results flow back to the user via the result queue supporting request-response interactions.

```mermaid
flowchart LR
    subgraph UserProcess["User Process"]
        UC["User Code<br/>(e.g. wandb.init, wandb.log)"]
        InterfaceQ["InterfaceQueue"]
    end

    subgraph InternalProcess["Internal Service Process"]
        RQ["record_q<br/>(Queue[Record])"]
        HandleMgr["HandleManager"]
        SendMgr["SendManager"]
        ResQ["result_q<br/>(Queue[Result])"]
    end

    UC -->|create Record| InterfaceQ
    InterfaceQ -->|publish Record| RQ
    HandleMgr -->|consume Record| RQ
    HandleMgr -->|dispatch record| SendMgr
    SendMgr -->|send Result| ResQ
    InterfaceQ -->|consume Result| ResQ
```

This design enables stable, asynchronous communication with clear boundaries and failure isolation between user code and internal logic.

Sources: [wandb/sdk/interface/interface_queue.py:1-50](), [wandb/sdk/internal/handler.py:90-107](), [wandb/sdk/internal/sender.py:196-244]()

---

## Protocol Buffers and Message Types

Communication relies on strongly typed protobuf messages defined in `wandb_internal.proto`. The SDK supports protobuf versions 4, 5, and 6 using versioned generated code located in `wandb/proto/v4/`, `v5/`, and `v6/`. Dynamic import logic selects the correct version at runtime.

### Core Messages

| Message Type | Direction | Purpose |
|--------------|------------|---------|
| `Record` | User → Internal | Main message container sent from user to internal service; contains exactly one of several record types. |
| `Result` | Internal → User | Response message sent from internal service back to user; contains exactly one of several result or response types. |
| `Request` | Embedded in `Record` | Requests from user needing synchronous responses. |
| `Response` | Embedded in `Result` | Responses corresponding to `Request` messages. |
| `Control` | Metadata in all messages | Contains routing and flow control data like mailbox slot, request/response flag, connection IDs |

### Record Type Oneofs

`Record` messages include one of these record types:

| Record Type         | Typical API Trigger       | Description                                    |
|---------------------|---------------------------|------------------------------------------------|
| `RunRecord`         | `wandb.init()`            | Run initialization info (entity, project, config) |
| `HistoryRecord`     | `wandb.log()`             | Metric values logged at a step                  |
| `ConfigRecord`      | `wandb.config.update()`   | Configuration changes                           |
| `SummaryRecord`     | `run.summary.update()`    | Summarized metrics                              |
| `FilesRecord`       | `wandb.save()`            | Files to upload with policies                   |
| `ArtifactRecord`    | `artifact.save()`         | Artifact manifests and metadata                 |
| `OutputRecord`      | stdout/stderr capture     | Console output lines                            |
| `OutputRawRecord`   | raw console capture       | Raw console output with ANSI codes              |
| `MetricRecord`      | `wandb.define_metric()`   | Metric definition and properties                |
| `TelemetryRecord`   | Internal usage            | Telemetry data collection                        |
| `RunExitRecord`     | `wandb.finish()`          | Run finalization info and exit code             |
| `Request`           | Various                   | Request messages expecting synchronous response |

### Control Message Features

The `Control` message embedded in all `Record` and `Result` messages controls routing and messaging logic:

- `req_resp` (bool): Marks a message expecting a response (`Result`) message.
- `mailbox_slot`: String ID used to associate request and response in mailbox-based sync.
- `local`: Marks messages that are local and not persisted.
- `always_send`: Forces bypassing of any deduplication or debouncing.
- `end_offset`: Log offset for transaction ordering.
- `flow_control`: Enables backpressure to avoid flooding.

```mermaid
classDiagram
    class Record {
        +Control control
        +oneof record_type
        +Request request
        +RunRecord run
        +HistoryRecord history
        +ConfigRecord config
        +SummaryRecord summary
        +FilesRecord files
        +ArtifactRecord artifact
        +OutputRecord output
        +OutputRawRecord output_raw
        +MetricRecord metric
        +TelemetryRecord telemetry
        +RunExitRecord exit
    }

    class Result {
        +Control control
        +oneof result_type
        +Response response
        +RunUpdateResult run_result
        +HistoryResult log_result
        +SummaryResult summary_result
        +ConfigResult config_result
        +OutputResult output_result
        +RunExitResult exit_result
    }

    class Control {
        +bool req_resp
        +string mailbox_slot
        +bool local
        +bool always_send
        +int64 end_offset
        +bool flow_control
        +string connection_id
    }

    Record *-- Control
    Result *-- Control
    Record o-- Request
    Result o-- Response
```

Sources: [wandb/proto/wandb_internal.proto:27-61](), [wandb/proto/wandb_internal.proto:76-91](), [wandb/proto/wandb_internal.proto:580-667]()

---

## Interface Layer

The interface layer converts Python SDK calls into `Record` protobuf messages and manages queuing/publishing these to the internal process. It follows a layered class hierarchy with shared functionality and specific transport implementations.

```mermaid
classDiagram
    InterfaceBase <|-- InterfaceShared
    InterfaceShared <|-- InterfaceQueue
    InterfaceShared <|-- InterfaceSock

    class InterfaceBase {
        <<abstract>>
        +publish_header()
        +deliver_status()
        +publish_run(Run)
        +publish_config(...)
        +publish_summary(...)
        +publish_files(FilesDict)
        +deliver_link_artifact(...)
    }
    class InterfaceShared {
        +_publish(record, nowait=False)
        +_deliver(record)
        +_make_request(...)
        +_make_record(...)
        +many _publish_* helper methods
    }
    class InterfaceQueue {
        -_record_q: Queue[Record]
        -_result_q: Queue[Result]
        +_publish(record, nowait=False)
        +_deliver(record) -> MailboxHandle[Result]
    }
    class InterfaceSock {
        -_asyncer: AsyncioManager
        -_client: ServiceClient
        +_publish()
        +_deliver()
        +async deliver_async()
    }
```

### InterfaceBase

- Abstract base providing methods to construct various `Record` messages for user actions.
- Contains encoding telemetry and basic helpers.
- Declares abstract methods `_publish_header()`, `_deliver_status()`, and async `deliver_async()`.
- See: [wandb/sdk/interface/interface.py:107-214]()

### InterfaceShared

- Partial implementation of `InterfaceBase`.
- Implements message construction (_make_request, _make_record) for many protobuf record types.
- Declares abstract `_publish` and `_deliver` which subclasses implement for message transport.
- Implements helpers for output, history, telemetry publishing.
- See: [wandb/sdk/interface/interface_shared.py:19-187]()

### InterfaceQueue

- Concrete implementation using Python multiprocessing queues (`record_q` and `result_q`) for IPC.
- Publishes records to `record_q`.
- Creates `MailboxHandle` objects on synchronous request-response calls, wires mailbox slot ID into the record’s control field, then waits on the result queue.
- Typical for standalone internal service without wandb-core Go service.
- See: [wandb/sdk/interface/interface_queue.py:21-59]()

### InterfaceSock

- Interface implementation for async communication with wandb-core Go service via gRPC sockets.
- Uses `AsyncioManager` and `ServiceClient` for communication.
- Implements async `deliver_async` for non-blocking calls.
- See: [wandb/sdk/interface/interface_sock.py:22-59]()

---

## Message Flow Overview

A typical `wandb.init()` call triggers the flow below, highlighting how messages transition from the Python API into low-level backend API calls:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Run as "wandb.Run"
    participant IFace as "InterfaceQueue"
    participant RQ as "record_q"
    participant Handler as "HandleManager"
    participant Writer as "writer_q"
    participant Sender as "SendManager"
    participant API as "InternalApi"
    participant Backend as "W&B Backend"

    User->>Run: wandb.init()
    Run->>IFace: publish_run()
    IFace->>RQ: Record(run=RunRecord)
    Handler->>RQ: get()
    Handler->>Handler: handle_run()
    Handler->>Writer: _dispatch_record()
    Sender->>Writer: get()
    Sender->>Sender: send_run()
    Sender->>API: upsert_run()
    API->>Backend: GraphQL mutation
    Backend-->>API: run create response
    API-->>Sender: run data
    Sender->>IFace: _respond_result()
    IFace-->>Run: run initialized
    Run-->>User: Run object returned
```

---

## Message Handling Components

### HandleManager

- Pulls records from `record_q`.
- Dispatches handling based on message type (`handle_<record_type>`).
- Maintains run state aggregations, e.g., consolidated summary metrics.
- Produces sampled history and processes metric definitions.
- Initiates record forwarding to `SendManager`.

### SendManager

- Receives dispatched records from `HandleManager`.
- Executes backend API calls via `InternalApi` client.
- Handles jobs such as run start, config upload, history flush, file uploads.
- Manages defer state machine for coordinated shutdown.
- Coordinates with file uploaders and optionally the wandb-core service.
  
Both components dispatch processing via dynamic method lookup on record types.

Sources: [wandb/sdk/internal/handler.py:69-161](), [wandb/sdk/internal/sender.py:196-315]()

---

## Mailbox Request-Response Pattern

Certain operations require synchronous responses, implemented by the mailbox pattern:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Interface as "InterfaceQueue"
    participant Mailbox as "Mailbox"
    participant RQ as "record_q"
    participant Handler as "HandleManager"
    participant Sender as "SendManager"
    participant ResQ as "result_q"

    User->>Interface: deliver_link_artifact()
    Interface->>Mailbox: create_handle(slot_id)
    Mailbox-->>Interface: MailboxHandle
    Interface->>RQ: Record(control.mailbox_slot=slot_id, req_resp=True)
    Note over Interface: User blocks on handle.wait()

    Handler->>RQ: get()
    Handler->>Sender: process request
    Sender->>Sender: call API
    Sender->>ResQ: put(Result(control.mailbox_slot=slot_id))

    Interface->>ResQ: get()
    Interface->>Mailbox: deliver(slot_id, Result)
    Mailbox-->>Interface: unblock handle.wait()
    Interface-->>User: return response
```

- `MailboxHandle` is the user-visible future-like object returned when sending a request requiring a response.
- Handles robust failure if the internal service terminates before a response.
- Example usage: waiting on artifact linking or job inputs.

Sources: [wandb/sdk/interface/interface_queue.py:44-59](), [wandb/sdk/mailbox.py:1-100]()

---

## Defer State Machine (Shutdown Sequence)

To ensure consistent and reliable flushing of data on `wandb.finish()`, the SDK implements a multi-state defer mechanism through `DeferRequest` messages. These states dictate flushing order of data segments before run exit.

```mermaid
stateDiagram-v2
    [*] --> BEGIN
    BEGIN --> FLUSH_RUN : 1
    FLUSH_RUN --> FLUSH_STATS : 2
    FLUSH_STATS --> FLUSH_PARTIAL_HISTORY : 3
    FLUSH_PARTIAL_HISTORY --> FLUSH_TB : 4
    FLUSH_TB --> FLUSH_SUM : 5
    FLUSH_SUM --> FLUSH_DEBOUNCER : 6
    FLUSH_DEBOUNCER --> FLUSH_OUTPUT : 7
    FLUSH_OUTPUT --> FLUSH_JOB : 8
    FLUSH_JOB --> FLUSH_DIR : 9
    FLUSH_DIR --> FLUSH_FP : 10
    FLUSH_FP --> JOIN_FP : 11
    JOIN_FP --> FLUSH_FS : 12
    FLUSH_FS --> FLUSH_FINAL : 13
    FLUSH_FINAL --> END : 14
    END --> [*]
```

At each state, the respective component executes specific tasks, such as flushing partial history, finishing file uploaders, or publishing final telemetry. This guarantees that all logged data and files are properly synchronized before the run fully closes.

Sources: [wandb/proto/wandb_internal.proto:650-670](), [wandb/sdk/internal/sender.py:575-640](), [wandb/sdk/internal/handler.py:166-182]()

---

## API Client Integration

`SendManager` relies on an internal API client that wraps GraphQL and REST calls to the W&B backend. This client supports multiple authentication modes and handles retries transparently:

| Method                      | Purpose                            | Called by                 |
|-----------------------------|----------------------------------|---------------------------|
| `upsert_run()`              | Create/update run metadata        | `send_run()`              |
| `run_resume_status()`       | Fetch run state on resume         | Resume logic              |
| `upload_file_retry()`       | Upload single file with retries   | File uploaders            |
| `create_artifact()`         | Create artifact entries           | Artifact handling         |
| `use_artifact()`            | Mark artifact usage               | Artifact usage            |
| `push_to_run_queue()`       | Add job to launch queue           | Launch system             |
| `pop_from_run_queue()`      | Retrieve job from launch queue    | Launch agent              |

Authentication tokens can come from environment variables (`WANDB_API_KEY`), identity token files, or cached credentials.

This client ensures consistent, reliable communication with backend services from the internal process.

Sources: [wandb/sdk/internal/internal_api.py:1-100](), [wandb/apis/internal.py:1-50]()

---

## Summary

The internal communication system in the wandb SDK is designed for:

- Clear separation of user code and background service processes
- Strongly typed message passing using protobuf messages (`Record`, `Result`)
- Flexible interfaces (`InterfaceQueue`, `InterfaceSock`) abstracting transport
- Robust synchronous request-response via mailbox handles
- Coordinated shutdown using defer state machine
- Integration with backend APIs through an internal API client
- Optionally improved performance using a Go-based wandb-core service and grpc interface

This architecture offers extensibility and reliability while hiding the complexity of interprocess communication and backend synchronization from the user.

---

For detailed explanations of message dispatching, mailbox usage, and defer state handling, see the child pages:

- [Message Handling](#6.1)  
- [Interface Layer](#6.2)  
- [Internal API Client](#7.2)  

---

**Sources:**

- wandb/sdk/interface/interface.py:107-214  
- wandb/sdk/interface/interface_shared.py:19-187  
- wandb/sdk/interface/interface_queue.py:21-60  
- wandb/sdk/interface/interface_sock.py:22-60  
- wandb/sdk/internal/handler.py:69-161, 90-148, 166-182  
- wandb/sdk/internal/sender.py:192-244, 368-395, 575-640  
- wandb/sdk/mailbox.py:1-100  
- wandb/proto/wandb_internal.proto:27-91, 580-667, 650-670  
- wandb/sdk/internal/internal_api.py:1-100

---

# Page: Message Handling

# Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/runsync/wire.go](core/internal/runsync/wire.go)
- [core/internal/runsync/wire_gen.go](core/internal/runsync/wire_gen.go)
- [core/internal/stream/handler.go](core/internal/stream/handler.go)
- [core/internal/stream/handler_test.go](core/internal/stream/handler_test.go)
- [core/internal/stream/recordparser.go](core/internal/stream/recordparser.go)
- [core/internal/stream/sender.go](core/internal/stream/sender.go)
- [core/internal/stream/sender_test.go](core/internal/stream/sender_test.go)
- [core/internal/stream/stream.go](core/internal/stream/stream.go)
- [core/internal/stream/streaminject.go](core/internal/stream/streaminject.go)
- [core/internal/stream/wire_gen.go](core/internal/stream/wire_gen.go)
- [core/pkg/service_go_proto/wandb_internal.pb.go](core/pkg/service_go_proto/wandb_internal.pb.go)
- [wandb/proto/v5/wandb_internal_pb2.py](wandb/proto/v5/wandb_internal_pb2.py)
- [wandb/proto/v5/wandb_internal_pb2.pyi](wandb/proto/v5/wandb_internal_pb2.pyi)
- [wandb/proto/v6/wandb_internal_pb2.py](wandb/proto/v6/wandb_internal_pb2.py)
- [wandb/proto/v6/wandb_internal_pb2.pyi](wandb/proto/v6/wandb_internal_pb2.pyi)
- [wandb/proto/v7/wandb_internal_pb2.py](wandb/proto/v7/wandb_internal_pb2.py)
- [wandb/proto/v7/wandb_internal_pb2.pyi](wandb/proto/v7/wandb_internal_pb2.pyi)
- [wandb/proto/wandb_internal.proto](wandb/proto/wandb_internal.proto)
- [wandb/proto/wandb_internal_pb2.py](wandb/proto/wandb_internal_pb2.py)
- [xpu/src/wandb_internal.rs](xpu/src/wandb_internal.rs)

</details>



This page documents the message handling system in the Weights & Biases (W&B) codebase, which facilitates communication between different components including the user processes, internal W&B service process, and the backend. We provide a detailed explanation of the main message types (Record, Result, Request, Response), the SendManager and HandleManager components that process these messages, and the defer state machine used during run completion.

---

## Overview

The W&B platform uses a message-based architecture for communication across components with Protocol Buffers defining the message schema. User processes emit **Records** capturing run state changes (e.g., logging metrics, config updates). These Records are asynchronously processed by internal components which produce **Results** in response, often reflecting backend acknowledgement or data retrieval.

This design allows asynchronous, decoupled processing, fault isolation, and persistent replay of run state logs.

```mermaid
flowchart LR
    UserProcess["User Process: Python SDK"] -->|Records| InternalProcess["Internal Process: wandb-core Stream"]
    InternalProcess -->|Results| UserProcess
    InternalProcess -->|Records| BackendService["W&B Backend Service"]
    BackendService -->|HTTP Responses| InternalProcess
```

Sources: [wandb/proto/wandb_internal.proto:19-22](), [core/internal/stream/stream.go:38-93]()

---

## Protocol Buffer Message Types

### Records

A **Record** is the fundamental message representing a run's data at a point in time. It is persistent on disk as a transaction log and forms the authoritative incremental definition of a run. Records include many specialized types encapsulated in a `oneof record_type` field.

Key fields:
- `num` — the sequence number of the record
- `record_type` — discriminates the embedded data type (e.g., History, Summary, Run, Config)
- `control` — message routing and metadata
- `uuid` — globally unique identifier
- `_info` — internal metadata like stream tracing

```mermaid
classDiagram
    class Record {
        +int64 num
        +Control control
        +string uuid
        +oneof record_type
    }
    class Control {
        +bool req_resp
        +bool local
        +string relay_id
        +string mailbox_slot
        +bool flow_control
        +int64 end_offset
        +string connection_id
    }
    Record --> Control
```

Records primarily include:

- `RunRecord`: Core run metadata (run ID, entity, project, config, summary, start time, tags, etc.)
- `HistoryRecord`: Time-series logged data (metrics/events)
- `SummaryRecord`: Aggregated summaries of metrics
- `ConfigRecord`: Run configuration updates
- `OutputRecord`: Console output lines
- `FilesRecord`: Files metadata attached to run
- `ArtifactRecord`: Artifact-related messages
- `Request`: Embedded requests requiring responses

Sources: [wandb/proto/wandb_internal.proto:35-70]()

### Results

A **Result** is a response message associated with a Record request expecting an answer. Result messages mirror Record types and contain the outcome or data corresponding to the original Record message.

Key fields:
- `result_type` — oneof for different result types (RunUpdateResult, HistoryResult, Response, etc.)
- `control` — control flags similar to Record
- `uuid` — matches the corresponding Record's UUID

```mermaid
classDiagram
    class Result {
        +Control control
        +string uuid
        +oneof result_type
    }
    Result --> Control
```

Results are transmitted from the internal process back to the user process or other callers.

Sources: [wandb/proto/wandb_internal.proto:87-101]()

### Requests and Responses

Requests and Responses establish asynchronous RPC-like message pairs sent within Records and Results, used internally for operations that require an explicit acknowledgement or result. The request-response messages leverage **mailbox slots** for asynchronous demultiplexing.

The Request is embedded inside a Record with `control.req_resp=true` and identifies a `mailbox_slot`. When the operation completes, a Result including a Response matching that slot is sent back.

Sources: [wandb/proto/wandb_internal.proto:17-19,65]()

---

## SendManager

The `SendManager` is the core component responsible for sending Records from the internal process to the backend service and processing returned Results. It manages the conversion of internal Records into API calls, handles batching and debouncing, and provides a robust state machine for run completion.

### Role and Architecture

- Consumes Records from a `runWork` queue
- Dispatches Record types to specialized send methods: e.g., `sendRun`, `sendConfig`, `sendHistory`
- Manages file uploads, artifact uploads, and history updates
- Communicates with the backend using GraphQL or REST API clients
- Handles retries, offline mode, error reporting
- Implements a **defer state machine** for run shutdown coordination ensuring no message loss

```mermaid
flowchart LR
    RecordQueue["runWork Channel (Records)"] --> SendManager["SendManager"]
    SendManager -->|Calls| BackendAPI["Backend API/GraphQL Client"]
    SendManager -->|Uses| FileTransferManager
    SendManager -->|Handles| ArtifactSaveManager
    SendManager -->|Puts Results| ResultQueue["Result Channel"]
```

### Key Fields & Dependencies

The `Sender` struct holds:
- A mutex protecting internal state
- The `runWork` input channel of `Work` items wrapping Records
- Logger and printer for observability
- API clients (GraphQL, file transfer, file stream)
- Artifact upload manager and run file uploaders
- Run metadata handle for state
- Step tracker assigning history steps
- Mailbox for coordinating responses to requests
- Stats and history samplers for metrics

### Message Processing

The main message processing loop performs these steps per Record:

1. Identify the contained record type in the Record's `oneof`
2. Call the corresponding `sendX` helper method (e.g., `sendRun`, `sendExit`, `sendConfig`)
3. Each send method manages constructing API calls or uploads relevant data
4. If the Record has `control.req_resp` set, the SendManager creates a Result and submits it back via mailbox
5. Maintain correct message ordering and flow control

Special handling occurs for run exit messages, coordinating flushing history and file uploads.

Sources: [core/internal/stream/sender.go:49-160](), [core/internal/stream/sender.go:162-207](), [core/internal/stream/sender_test.go:130-209]()

---

## HandleManager

The `HandleManager` component processes incoming Records from the user processes to maintain local state and pipeline Records onward for sending.

### Responsibilities

- Receives Records via an input channel
- Calls handler functions for each Record type (ex: `handleRun`, `handleHistory`, `handleConfig`)
- Maintains in-memory summary state and sampled history for efficient querying
- Tracks current run metadata
- Forwards Records to the downstream `SendManager`
- Handles requests like TensorBoard ingestion and system metrics

```mermaid
flowchart LR
    RecordQueue["Incoming Records (runWork)"] --> HandleManager["HandleManager"]
    HandleManager -->|Maintains| SummaryState["RunSummary"]
    HandleManager -->|Updates| SampledHistory["Sampled RunHistory"]
    HandleManager -->|Forwards| SendManager["SendManager (runWork)"]
```

### Operation Details

The `Handler` struct includes:
- A forwarding channel to emit work downstream
- Metric and summary handlers for recording statistics
- Rate limiters for logging certain repetitive messages
- Access to run-level settings and state
- System monitor for resource metrics
- Terminal printer for console message relaying

When `Do()` is called with a channel of work items, `HandleManager` iteratively:
- Parses each Record via `handleRecord`, dispatching to specialized handlers
- Updates summary and history as necessary
- Emits forwarded work on output channel for sending

Sources: [core/internal/stream/handler.go:66-173](), [core/internal/stream/handler.go:156-208]()

---

## Record/Result/Request/Response Data Flow

The system defines four key Protocol Buffer message categories, each with clear roles:

| Message Type | Role | Direction | Purpose |
|--------------|------|-----------|---------|
| **Record**   | Command/Update | User ➔ Internal ➔ Backend | Incremental run state updates persisted in transaction log |
| **Result**   | Response/Acknowledgement | Backend ➔ Internal ➔ User | Acknowledge and provide data for Records with expected responses |
| **Request**  | RPC-style Request | Embedded in Record | Request operations requiring a response (e.g., artifact logs) |
| **Response** | RPC-style Response | Embedded in Result | Response to a Request, delivered asynchronously |

### Mailbox Slot Coordination

To link asynchronous Requests with their Responses, Records include a `control.mailbox_slot`. The internal processes maintain a **mailbox** which maps mailbox slots to waiting callers. When a Result with a matching slot arrives, the mailbox delivers the Result to the original caller asynchronously.

This enables blocking behaviors in the user process while backends operate asynchronously.

```mermaid
sequenceDiagram
    participant UserProcess as "User Process"
    participant Interface as "Interface"
    participant Mailbox as "Mailbox Handle"
    participant HandleManager as "HandleManager"
    participant SendManager as "SendManager"
    participant Backend as "W&B Backend API"

    UserProcess->>Interface: call deliver_artifact()
    Interface->>Interface: _make_artifact() -> LogArtifactRequest
    Interface->>Mailbox: create mailbox_handle (slot N)
    Interface->>HandleManager: _deliver_record(req_resp Record with slot N)
    HandleManager->>SendManager: _dispatch_record(Record)
    SendManager->>Backend: upload_artifact API call
    Backend-->>SendManager: API response
    SendManager->>Mailbox: put Result in slot N
    Mailbox-->>UserProcess: return Result
```

Sources: [wandb/proto/wandb_internal.proto:65](), [wandb/sdk/interface/interface.py:560-600](), [core/internal/stream/sender.go:820-886]()

---

## Defer State Machine 

During run shutdown, W&B employs a **defer state machine** inside the SendManager to coordinate flushing all data and properly finishing a run.

Typical states:

- **Init**: Normal operation
- **BeginDefer**: Client signals run end, no more run-modifying Records allowed
- **FlushAssets**: Waiting for all files, history, artifacts to upload
- **CommitFinish**: Final backend API call to mark run finished
- **Done**: Run shutdown complete

The SendManager publishes `defer` events to the Interface to notify the user process of progress, supporting graceful shutdown and preventing data loss.

```mermaid
stateDiagram-v2
    [*] --> Init
    Init --> BeginDefer : receive RunExitRecord
    BeginDefer --> FlushAssets : files/histories uploading
    FlushAssets --> CommitFinish : all uploads complete
    CommitFinish --> Done : backend confirms run finished
    Done --> [*]
```

The state machine ensures that:

- Run-modifying records are no longer accepted once shutdown starts
- All buffered history and files are uploaded before final commit
- Responses are sent back to confirm the run has ended

Sources: [core/internal/stream/sender.go:300-380]()

---

## Summary Diagrams Linking Natural Language Concepts to Code Entities

### Message Flow & Components

```mermaid
flowchart TD
    subgraph "User SDK Process"
        UI["User code\n(e.g. wandb.log())"]
        InterfaceBase["InterfaceBase/\nInterfaceShared/InterfaceQueue\n(python interface classes)"]
    end
    
    subgraph "Internal W&B Process (Go)"
        HandleMgr["HandleManager (Handler struct)"]
        SendMgr["SendManager (Sender struct)"]
        Mailbox["Mailbox Handle/\nMailbox System"]
    end
    
    subgraph "W&B Backend"
        BackendAPI["Backend API (GraphQL/REST)"]
        FileUpload["File/FileStream Uploaders"]
        ArtifactMgr["Artifact Save Manager"]
    end

    UI -->|creates| InterfaceBase
    InterfaceBase -->|sends Records| HandleMgr
    HandleMgr -->|processes, updates summary|\ SendMgr
    HandleMgr -->|forwards Records| SendMgr
    SendMgr -->|API calls and uploads| BackendAPI
    SendMgr --> FileUpload
    SendMgr --> ArtifactMgr
    SendMgr -->|sends Results| Mailbox
    Mailbox -->|delivers Results| InterfaceBase
```

### Message Data Types & Processing Pipeline

```mermaid
classDiagram
    class Record {
        +num:int64
        +uuid:string
        +Control control
        +oneof record_type
    }
    class Result {
        +uuid:string
        +Control control
        +oneof result_type
    }
    class Control {
        +bool req_resp
        +string mailbox_slot
        +bool local
        +bool flow_control
    }
    class Request {}
    class Response {}

    Record <|-- RunRecord
    Record <|-- HistoryRecord
    Record <|-- ConfigRecord
    Record <|-- SummaryRecord
    Record <|-- Request

    Result <|-- RunUpdateResult
    Result <|-- HistoryResult
    Result <|-- ConfigResult
    Result <|-- Response

    InterfaceBase o-- Record : creates/publishes
    HandleMgr o-- Record : receives/processes
    SendMgr o-- Record : sends to backend
    SendMgr o-- Result : receives responses
    SendMgr o-- Request : processes
    SendMgr o-- Response : sends back via Mailbox
```

---

## References and Source Files

- Protocol buffer message definitions, including `Record`, `Result`, `Request`, `Response` types:  
  [wandb/proto/wandb_internal.proto:13-101]()

- SendManager (`Sender`) implementation and message processing:  
  [core/internal/stream/sender.go:49-160](), [core/internal/stream/sender.go:162-207]()

- HandleManager (`Handler`) implementation and record handling:  
  [core/internal/stream/handler.go:66-173](), [core/internal/stream/handler.go:156-208]()

- Stream setup and orchestration integrating sender and handler:  
  [core/internal/stream/stream.go:38-100]()

- Mailbox request/response handling in the interface and sender:  
  [wandb/sdk/interface/interface.py:560-600](), [core/internal/stream/sender.go:820-886]()

- SendManager defer state machine for run shutdown:  
  [core/internal/stream/sender.go:300-380]()

---

Understanding these components and message flows forms the foundation for working with internal W&B communication and state management in the SDK and service layers.

---

# Page: Interface Layer

# Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_functional/asyncio_compat_run/pass_if_cancelled.py](tests/system_tests/test_functional/asyncio_compat_run/pass_if_cancelled.py)
- [tests/system_tests/test_functional/asyncio_compat_run/test_asyncio_compat_run.py](tests/system_tests/test_functional/asyncio_compat_run/test_asyncio_compat_run.py)
- [tests/unit_tests/test_asyncio_compat.py](tests/unit_tests/test_asyncio_compat.py)
- [wandb/sdk/interface/interface.py](wandb/sdk/interface/interface.py)
- [wandb/sdk/interface/interface_queue.py](wandb/sdk/interface/interface_queue.py)
- [wandb/sdk/interface/interface_shared.py](wandb/sdk/interface/interface_shared.py)
- [wandb/sdk/interface/interface_sock.py](wandb/sdk/interface/interface_sock.py)
- [wandb/sdk/lib/asyncio_compat.py](wandb/sdk/lib/asyncio_compat.py)
- [wandb/sdk/lib/asyncio_manager.py](wandb/sdk/lib/asyncio_manager.py)

</details>



This page documents the **Interface Layer** in the Weights & Biases SDK internal communication subsystem, found primarily in the `wandb.sdk.interface` package. This layer provides the abstraction and implementation of communication interfaces between the Python SDK client and the wandb-core Go service. It defines how messages (encoded as protobuf `Record`s) are sent, delivered, and awaited for responses over various IPC mechanisms. The layer supports both synchronous and asynchronous usage patterns, including full integration with Python's asyncio concurrency model.

The Interface Layer is critical for enabling smooth, extensible, and reliable communication within the SDK process boundaries, offering both legacy and modern mechanisms with message handles and mailbox abstractions. This page details the core classes (`InterfaceBase`, `InterfaceShared`, `InterfaceQueue`, `InterfaceSock`), mailbox handles used to track message replies, and asyncio compatibility utilities found in this part of the codebase.

---

## 1. Design and Purpose

The Interface Layer abstracts the message-passing details between the Python SDK and the underlying service (either legacy service or wandb-core) via an internal record-based API using Protocol Buffers. It:

- Enables sending, delivering, and awaiting service messages wrapped in `pb.Record` protobufs.
- Supports both synchronous and asynchronous modes of communication.
- Provides mailbox handles (`MailboxHandle`) to allow waiting or mapping over responses asynchronously.
- Abstracts different low-level transport backends (multiprocessing queues, sockets, or IPC clients).
- Provides integration with asyncio to allow seamless async execution without blocking the event loop.

### Context in the SDK

- The Python SDK is single-threaded or may run with asyncio; Interface Layer components ensure message delivery works correctly in these contexts.
- The layer is used by higher-level SDK components to send logging, status, and telemetry messages to the service and handle responses.
- The layer evolves from legacy multiprocessing queue-based implementations (`InterfaceQueue`) toward async socket-based implementations (`InterfaceSock`) using async RPC clients.

---

## 2. Core Classes

### 2.1 `InterfaceBase`

Defined in `wandb/sdk/interface/interface.py` (lines 107-214), `InterfaceBase` is an **abstract base class** defining the minimal core interface for sending and delivering running experiment messages.

Key points:

- Abstract asynchronous method `deliver_async(record)` is the fundamental async send operation, returning a `MailboxHandle` tied to the eventual response.
- Provides synchronous convenience methods like `deliver_status()`, `publish_header()`.
- Implements utility methods to construct protobuf messages such as `_make_config` and `_make_run`.
- Provides instrumentation hooks to record telemetry on message encoding duration.
- Designed to be the foundational interface, ensuring correct handling when called from asyncio or synchronous contexts.

```python
class InterfaceBase(abc.ABC):
    ...
    @abc.abstractmethod
    async def deliver_async(self, record: pb.Record) -> MailboxHandle[pb.Result]:
        ...
```

Thus, `InterfaceBase` defines the async-capable core message delivery structure which more specialized subclasses extend.

---

### 2.2 `InterfaceShared`

`InterfaceShared` lives in `wandb/sdk/interface/interface_shared.py` (lines 19-187) and is a **partial implementation** of `InterfaceBase`.

- Implements most message sending functions by leveraging abstract `_publish()` and `_deliver()` methods that subclasses must implement.
- Provides rich helpers to publish different types of records (output, history, telemetry, environment records).
- Encapsulates request message creation methods (`_make_request`) used throughout the layer.
- Defines the blocking vs. async behavior distinctions for message sending.
- Acts as a base for concrete Interface implementations that provide `_publish`/_deliver.

Key interface:

```python
class InterfaceShared(InterfaceBase, abc.ABC):
    @abc.abstractmethod
    def _publish(self, record: pb.Record, *, nowait: bool = False) -> None: ...
    
    @abc.abstractmethod
    def _deliver(self, record: pb.Record) -> MailboxHandle[pb.Result]: ...
```

All `InterfaceShared` subclasses implement these to provide the actual message transport.

---

### 2.3 `InterfaceQueue`

`InterfaceQueue` is located in `wandb/sdk/interface/interface_queue.py` (lines 21-60). It is a **legacy implementation** of `InterfaceShared` that uses multiprocessing `Queue`s for communication, designed for the old legacy service process communication.

Features:

- Sends messages by putting records into a multiprocessing `record_q`.
- Does not implement `_deliver` or `deliver_async` because replies were not awaited via this interface in legacy service.
- Checks if the backend process is alive before sending.
- Intended for legacy-service integration only; marked for deprecation/removal.

---

### 2.4 `InterfaceSock`

`InterfaceSock` in `wandb/sdk/interface/interface_sock.py` (lines 22-61) is the **modern interface implementation** using async socket-based communication with the internal `ServiceClient`.

Features:

- Uses an `AsyncioManager` to execute async RPC calls in a dedicated asyncio thread, allowing synchronous callers to "block" waiting for async responses.
- Sends published records wrapped in `ServerRequest` messages to the service client.
- Implements `_publish` using async run or run_soon depending on the `nowait` flag.
- Implements `_deliver` using the async `deliver_async` coroutine.
- `deliver_async` sends a record and awaits a `MailboxHandle` for the async response.
- Associates each record with a stream ID used to route messages.

---

## 3. Mailbox Handles

All Interface implementations use `MailboxHandle` objects (from `wandb.sdk.mailbox`), which represent outstanding asynchronous responses from the service.

- Created when sending a deliverable message.
- Provide a `wait()` method to synchronously wait for the response.
- Provide a `map()` method for applying transformations on the response asynchronously.
- Used extensively in async communication paths to handle replies.

---

## 4. Asyncio Compatibility Helpers

Found primarily in `wandb/sdk/lib/asyncio_compat.py` and `wandb/sdk/lib/asyncio_manager.py` (supporting classes imported by InterfaceSock), these helpers provide:

- A `run(fn)` method to run async coroutines safely in a new thread, without conflicting with existing running loops.
- `CancellableRunner` to allow cancellations of asyncio loops running in threads.
- `TaskGroup` context manager for grouping and cleanup of multiple concurrent tasks.
- Support for cancellation and timeout management within async task groups.
- The `AsyncioManager` class manages a dedicated asyncio thread to run service communication loops separate from the main thread.
- `InterfaceSock` depends on these for async message delivery.

---

## 5. Data Flow and Communication Sequence

The typical communication flow in the Interface Layer can be summarized as:

```mermaid
sequenceDiagram
    participant SDK as Python SDK
    participant Interface as InterfaceSock / InterfaceQueue
    participant Mailbox as MailboxHandle
    participant Service as wandb-core Go service

    SDK->>Interface: Call deliver_async(pb.Record)
    Interface->>Service: Send Record wrapped in ServerRequest or enqueue in Queue
    Service-->>Interface: Respond with Result message
    Interface->>Mailbox: Complete MailboxHandle with response
    SDK->>Mailbox: Await or wait() on MailboxHandle for result
```

- The Python SDK calls `deliver_async` or synchronous wrappers like `deliver_status`.
- The Interface sends the message using the underlying transport.
- Incoming responses from the service complete the mailbox handle.
- SDK code awaits or processes the reply as needed.

---

## 6. Class Relationships Overview

```mermaid
classDiagram
    InterfaceBase <|-- InterfaceShared
    InterfaceShared <|-- InterfaceQueue
    InterfaceShared <|-- InterfaceSock

    class InterfaceBase {
        <<abstract>>
        +deliver_async(pb.Record): MailboxHandle[pb.Result]
        +publish_header()
        +deliver_status(): MailboxHandle[pb.Result]
    }

    class InterfaceShared {
        <<abstract>>
        +_publish(pb.Record, nowait: bool)
        +_deliver(pb.Record): MailboxHandle[pb.Result]
        +_publish_output(...)
        +_publish_history(...)
        +_make_request(...)
    }

    class InterfaceQueue {
        +_publish(pb.Record, nowait: bool)
        +_deliver(pb.Record) # Not implemented
        +deliver_async(...) # Not implemented
    }

    class InterfaceSock {
        +_publish(pb.Record, nowait: bool)
        +_deliver(pb.Record): MailboxHandle[pb.Result]
        +deliver_async(pb.Record): MailboxHandle[pb.Result]
    }
```

Sources:  
- [wandb/sdk/interface/interface.py:107-214]()  
- [wandb/sdk/interface/interface_shared.py:19-187]()  
- [wandb/sdk/interface/interface_queue.py:21-59]()  
- [wandb/sdk/interface/interface_sock.py:22-59]()  

---

## 7. Mailbox Handles and Message Responses

Mailbox handles manage outstanding requests and their asynchronous results.

- They encapsulate state and synchronization primitives.
- Support `.wait()` for synchronous blocking wait.
- Support `.map()` to transform responses asynchronously.

This design allows the Interface Layer to return immediately from async calls but also provide later access to results.

---

## 8. Asyncio Integration and Threading Model

The Interface Layer is designed with asyncio compatibility considerations:

- Only `deliver_async()` and calls with `nowait=True` are safe to call within asyncio event loops.
- Synchronous methods block and are not safe within asyncio.
- `InterfaceSock` employs `AsyncioManager` to run an asyncio event loop in a dedicated thread.
- `wandb.sdk.lib.asyncio_compat` provides utilities to safely run async functions within synchronous code, including cancellation on Ctrl+C.
- This architecture isolates async logic within a background thread, exposing synchronous APIs to user code, ensuring backward compatibility.

---

## 9. Summary and Key Points

- The Interface Layer abstracts sending protobuf-encoded records to the wandb-core service.
- `InterfaceBase` defines the async delivery interface.
- `InterfaceShared` implements much of the functionality but requires subclasses to define transport details.
- `InterfaceQueue` is legacy, using multiprocessing queues without async response support.
- `InterfaceSock` is the modern socket+asyncio-backed implementation supporting async delivery and response tracking.
- Mailbox handles facilitate waiting and mapping on responses.
- Asyncio compatibility is handled via utility classes and a dedicated async thread.
- This design allows smooth communication between the Python SDK and backend services with both sync and async usage modes.

---

# Mermaid Diagrams

### Diagram 1: Interface Layer Class Hierarchy & Roles

```mermaid
classDiagram
    InterfaceBase <|-- InterfaceShared
    InterfaceShared <|-- InterfaceQueue
    InterfaceShared <|-- InterfaceSock

    class InterfaceBase {
        <<abstract>>
        +deliver_async(record: pb.Record)
        +publish_header()
        +deliver_status()
    }

    class InterfaceShared {
        <<abstract>>
        +_publish(record: pb.Record, nowait: bool = False)
        +_deliver(record: pb.Record)
        +_publish_output()
        +_make_request()
    }

    class InterfaceQueue {
        +_publish()
        +deliver_async() # Not implemented
        +_deliver() # Not implemented
    }

    class InterfaceSock {
        +_publish()
        +_deliver()
        +deliver_async()
    }
```

---

### Diagram 2: Communication Flow for Async Message Delivery

```mermaid
sequenceDiagram
    participant SDK as User / SDK
    participant Interface as InterfaceSock / InterfaceQueue
    participant Mailbox as MailboxHandle
    participant Service as wandb-core Go Service

    SDK->>Interface: deliver_async(pb.Record)
    Interface->>Service: send Record wrapped in ServerRequest or enqueue
    Service-->>Interface: send Result response
    Interface->>Mailbox: receive Result, set response
    SDK->>Mailbox: await or wait() for response
```

---

### Diagram 3: Asyncio Compatibility Integration

```mermaid
flowchart LR
    subgraph "W&B Python SDK"
        SDKCall["SDK calls deliver_async()"]
        InterfaceSock["InterfaceSock"]
        AsyncioManager["AsyncioManager (asyncio loop in thread)"]
        Runner["asyncio_compat.CancellableRunner"]

        SDKCall --> InterfaceSock
        InterfaceSock --> AsyncioManager
        AsyncioManager --> Runner
    end

    subgraph "Service"
        ServiceClient["Service Client"]
        wandbCore["wandb-core Service"]
    end
    
    InterfaceSock -. async calls .-> ServiceClient --> wandbCore
```

---

### Diagram 4: Message Types and Handling in InterfaceShared

```mermaid
classDiagram
    class InterfaceShared {
        +_publish_output(outdata)
        +_publish_history(history)
        +_publish_telemetry(telem)
        +_publish_environment(environment)
        +_publish_job_input(job_input): MailboxHandle
        +_make_request(...)
        +_make_stats(stats_dict)
    }

    InterfaceShared --> pb.OutputRecord
    InterfaceShared --> pb.HistoryRecord
    InterfaceShared --> tpb.TelemetryRecord
    InterfaceShared --> pb.EnvironmentRecord
    InterfaceShared --> pb.JobInputRequest
```

---

# References and Sources

- `wandb/sdk/interface/interface.py:107-214`  
- `wandb/sdk/interface/interface_shared.py:19-187`  
- `wandb/sdk/interface/interface_queue.py:21-60`  
- `wandb/sdk/interface/interface_sock.py:22-61`  
- `wandb/sdk/lib/asyncio_compat.py:1-200`  
- `wandb/sdk/lib/asyncio_manager.py:33-188`  

---

# Summary

The Interface Layer provides a modular and extensible asynchronous messaging foundation for communication between the Python SDK and backend services in W&B. By combining abstract base classes, legacy queue-based solutions, modern async socket clients, mailbox handles, and asyncio concurrency helpers, the layer balances backward compatibility and modern asynchronous design to enable robust message delivery in complex runtime environments.

---

# Page: Utilities and APIs

# Utilities and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests/test_normalize.py](tests/unit_tests/test_normalize.py)
- [tests/unit_tests/test_retry.py](tests/unit_tests/test_retry.py)
- [tests/unit_tests/test_util.py](tests/unit_tests/test_util.py)
- [wandb/apis/normalize.py](wandb/apis/normalize.py)
- [wandb/sdk/lib/retry.py](wandb/sdk/lib/retry.py)

</details>



This page provides a high-level overview of utility functions, helper systems, and API client infrastructure integrated throughout the Weights & Biases (W&B) SDK. These components form the backbone of essential operations such as serialization, retrying network calls, environment management, and backend communication abstraction.

**Scope:** This parent page links to child pages detailing specific components:
- Utility Functions — JSON serialization, retry logic, error normalization, lazy loading, and data conversion helpers
- Internal API Client — Internal GraphQL client implementation, authentication handling, retry policies, and credential management
- Public API — High-level paginators and user-facing API access for runs, projects, sweeps, files, reports, users, and history
- Automations — Event-action system, validators, and generated GraphQL models for automation workflows

---

## Overview

The Utilities and APIs layer underpins multiple components of the W&B SDK. Its modules allow clean separation of concerns including:

- Robust JSON serialization of complex Python and ML framework types
- Controlled retry handling for transient network errors with backoff
- A proxy interface to the internal GraphQL API client, abstracting authentication and method forwarding
- Environment variable management with typed accessors and immutability guarantees
- Lazy loading of heavy dependencies to optimize import time and memory

These facilities enable higher-level subsystems like the Run lifecycle, artifact versioning, launch system, and the W&B CLI to operate reliably and efficiently.

```mermaid
graph TB
    subgraph "User-Facing Subsystems"
        Run["Run Lifecycle"]
        Artifacts["Artifact Management"]
        Launch["Launch System"]
        ApiPublic["Public API (wandb.Api)"]
    end
    
    subgraph "Utilities & Helper Systems"
        Util["Utility Functions<br>(json_friendly, retry, env)"]
        LazyLoad["Lazy Module Loading"]
        EnvVars["Env Variable Management"]
        Retry["Retry Logic"]
        Normalize["Error Normalization"]
    end
    
    subgraph "Internal API Layer"
        ApiInternalProxy["wandb.apis.internal.Api (Proxy)"]
        ApiInternal["InternalApi GraphQL Client"]
    end
    
    Run --> Util
    Artifacts --> Util
    Launch --> Util
    ApiPublic --> ApiInternalProxy
    
    Util --> LazyLoad
    Util --> EnvVars
    Util --> Retry
    Util --> Normalize
    
    ApiInternalProxy --> ApiInternal
    
    EnvVars --> Util
```

Sources: [wandb/util.py:1-891](), [wandb/apis/internal.py:1-231](), [wandb/env.py:1-533](), [wandb/apis/normalize.py:1-72]()

---

## 1. Utility Functions

The utilities module (`wandb.util`) provides foundational helper functions used throughout the SDK. Key capabilities include:

- **JSON Serialization**: Supports complex types such as PyTorch tensors, TensorFlow variables, JAX arrays, NumPy arrays, dataclasses, enums, bytes, and datetimes converting them to JSON-friendly types transparently. Functions like `json_friendly()` handle framework-specific conversion and data compression when serializing history or summary logs.

- **Lazy Loading**: Implements `LazyModule` and `import_module_lazy()` to defer importing heavy dependencies like PyTorch, TensorFlow, and pandas until accessed, reducing startup overhead.

- **Retry Logic**: Provides a configurable `Retry` class that wraps functions with exponential backoff retry loops for network calls, handling transient exceptions and allowing cancellation.

- **Error Normalization**: Function decorators like `normalize_exceptions()` catch common exception types and re-raise them as consistent `wandb.Error` subclasses with parsed backend messages.

- **File and Path Utilities**: Sanitizes file paths for uploads, safely parses URIs, creates deterministic tarballs with fixed timestamps, and downloads files with authentication.

- **Docker and Kubernetes Helpers**: Parses Docker image names for validation and extraction; retrieves container image IDs from Kubernetes environment via API calls.

- **Vendor Package Management**: Manages vendored legacy dependencies by temporarily prepending them to `sys.path` during import, preventing accidental usage outside the SDK.

- **Miscellaneous Helpers**: Includes functions for downsampling sequences, generating distinct class colors, guessing data types based on tensor shape, asynchronous call wrappers, user prompt utilities, monotonic clocks, and size formatting.

For comprehensive details, see [Utility Functions](#7.1).

---

## 2. Internal API Client Proxy

The `wandb.apis.internal.Api` class acts as a lazy-loading proxy interface to the internal GraphQL API client implemented in `wandb.sdk.internal.internal_api.Api`. 

### Responsibilities:

- Defers initialization of the GraphQL client until the first method call, optimizing resource usage.
- Re-exposes all core API client methods such as authentication, viewer info, project management, run and sweep operations, file uploads/downloads, agents, artifacts, and launch system interactions.
- Supports pickling by dropping and restoring internal API clients on serialization/deserialization.
- Provides seamless API URL and app URL access.

This proxy shields the rest of the SDK from the complexity of GraphQL communication and token management.

```mermaid
graph LR
    User["User Code"]
    Proxy["wandb.apis.internal.Api (proxy)"]
    InternalApi["wandb.sdk.internal.internal_api.Api (GraphQL)"]
    Backend["W&B API Backend (GraphQL Server)"]

    User -->|"api = Api()"| Proxy
    Proxy -->|"self._api = None initially"| Proxy
    User -->|"Calls like api.viewer()"| Proxy
    Proxy -->|"Lazy instantiates self._api on first method access"| InternalApi
    InternalApi --> Backend
```

See [Internal API Client](#7.2) for details.

Sources: [wandb/apis/internal.py:1-231]()

---

## 3. Public API Access

The `wandb.Api` class in the public SDK offers paginated, user-friendly access to W&B entities such as runs, projects, sweeps, files, reports, and users/teams.

This layer consumes the `InternalApi` through the proxy to fetch and manipulate data while providing convenience features like paging, filters, and iteration.

The public API focuses on user workflows beyond the internal service communication layer. It empowers users to query history metrics, download files, and manage sweeps in an intuitive manner.

Refer to [Public API](#7.3) for comprehensive coverage of the high-level API objects and methods.

---

## 4. Automations

The automations subsystem implements event-driven workflows tied to W&B entities. It features:

- A robust event-action system where events trigger configurable actions scoped to runs, projects, or sweeps.
- Validators enforcing input integrity.
- Generated GraphQL models matching backend schema for type-safe communication.

This system allows users to automate complex experiment management tasks such as notifications, run promotion, and integration with external tools directly in the SDK.

For further depth, see [Automations](#7.4).

---

# Summary

The Utilities and APIs layer is essential infrastructure enabling the W&B SDK to function reliably and flexibly. By centralizing concerns such as typed environment variable access, robust serialization of diverse object types, retry mechanisms with backoff, and a clean API client abstraction, it empowers the core SDK components and users alike.

| Component             | Overview                                                             | Reference                        |
|-----------------------|----------------------------------------------------------------------|---------------------------------|
| Utility Functions     | JSON serialization, lazy loading, retry, error normalization          | [Utility Functions](#7.1)        |
| Internal API Client   | Lazy-loading proxy wrapper for core GraphQL client                    | [Internal API Client](#7.2)      |
| Public API            | User-facing paginators and entity access                             | [Public API](#7.3)               |
| Automations           | Event-driven workflows, actions, scopes, validators                  | [Automations](#7.4)              |

---

# Additional Diagrams

### Mapping Key Utilities to Code Entities

```mermaid
graph LR
    Util["wandb.util (utilities.py)"]
    RetryMod["wandb.sdk.lib.retry"]
    NormalizeMod["wandb.apis.normalize"]
    ApiProxy["wandb.apis.internal.Api"]
    InternalApi["wandb.sdk.internal.internal_api.Api"]
    EnvMod["wandb.env"]

    Util -->|JSON Serialization, lazy loading| RetryMod
    Util -->|Decorator for error normalization| NormalizeMod
    ApiProxy -->|Proxy pattern| InternalApi
    EnvMod -->|Env variable getters/setters| Util
    RetryMod -->|Retry wrappers| Util
```

### JSON Serialization Flow for ML Tensors

```mermaid
graph TD
    Obj["Input Object"]
    TypeName[get_full_typename(obj)]
    TFCheck["is_tf_tensor_typename?"]
    PTCheck["is_pytorch_tensor_typename?"]
    JAXCheck["is_jax_tensor_typename?"]
    NPCheck["is_numpy_array?"]
    Conversion["Convert to JSON-friendly Python type"]
    Output["JSON-Serializable Data"]

    Obj --> TypeName
    TypeName --> TFCheck
    TFCheck -- Yes --> Conversion
    TFCheck -- No --> PTCheck
    PTCheck -- Yes --> Conversion
    PTCheck -- No --> JAXCheck
    JAXCheck -- Yes --> Conversion
    JAXCheck -- No --> NPCheck
    NPCheck -- Yes --> Conversion
    NPCheck -- No --> Output
    Conversion --> Output
```

---

Sources:  
- [wandb/util.py:1-891]()  
- [wandb/apis/internal.py:1-231]()  
- [wandb/sdk/lib/retry.py:1-201]()  
- [wandb/apis/normalize.py:1-72]()  
- [wandb/env.py:1-533]()  
- [tests/unit_tests/test_util.py:1-235]()  
- [tests/unit_tests/test_retry.py:1-177]()  
- [tests/unit_tests/test_normalize.py:1-87]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests/test_normalize.py](tests/unit_tests/test_normalize.py)
- [tests/unit_tests/test_retry.py](tests/unit_tests/test_retry.py)
- [tests/unit_tests/test_util.py](tests/unit_tests/test_util.py)
- [wandb/apis/normalize.py](wandb/apis/normalize.py)
- [wandb/sdk/lib/filesystem.py](wandb/sdk/lib/filesystem.py)
- [wandb/sdk/lib/redirect.py](wandb/sdk/lib/redirect.py)
- [wandb/sdk/lib/retry.py](wandb/sdk/lib/retry.py)

</details>



The Weights & Biases (W&B) SDK includes a comprehensive suite of utility functions essential for enabling smooth operation across multiple components of the system. These utilities cover a broad range of needs such as JSON serialization and deserialization of complex Python and ML framework objects, robust retry logic for transient errors, normalization of errors for consistent handling, lazy loading of optional dependencies, and data type conversions for seamless serialization. They are fundamental to maintaining the robustness, performance, and usability of the W&B Python SDK.

This page documents the key utility functions and classes, their implementation details, data flow, and interrelations within the codebase.

---

## 1. JSON Serialization Utilities

JSON interoperability is critical in W&B due to communication between the Python SDK, the Go backend, and the web frontend. The utility functions handle the complexity of serializing and deserializing a wide variety of Python objects, especially those originating from ML frameworks like PyTorch, TensorFlow, and JAX.

### Key Functions and Classes

- **`json_friendly(obj)`**: Converts arbitrary Python objects (especially ML tensors and arrays) into JSON-friendly data structures (primitive Python data types, lists, dictionaries). It also returns a boolean indicating if a conversion was done.
- **`json_friendly_val(val)`**: A helper that recursively converts a value or collection of values into JSON-safe forms, converting dataclasses, slices, sequences, and mappings.
- **`make_safe_for_json(obj)`**: Post-processes objects to replace non-serializable elements like NaN and infinity floats by strings.
- **Custom JSON Encoders**:
  - `WandBJSONEncoder` and `WandBHistoryJSONEncoder` provide specialized `json.JSONEncoder` subclasses that handle serialization of W&B-specific types including large arrays (compressed as histograms) and media objects.
- **Compression utilities** such as `maybe_compress_history(obj)` and `maybe_compress_summary(obj, h5_typename)` are used to convert large numeric arrays into smaller histogram representations for efficient storage and transmission.

### Data flow for JSON serialization

```mermaid
flowchart TD
    Obj["Input Object\n(e.g. Tensor, ndarray, dataclass)"]
    Conversion["json_friendly(obj)"]
    ValConversion["json_friendly_val(val)"]
    Compression["maybe_compress_history() / maybe_compress_summary()"]
    Encoder["WandBJSONEncoder / WandBHistoryJSONEncoder"]
    Output["JSON Output\n(for API communication or storage)"]
    
    Obj --> Conversion
    Conversion --> ValConversion
    ValConversion --> Compression
    Compression --> Encoder
    Encoder --> Output
```

The data flow starts by calling `json_friendly` which attempts to convert an object to a basic JSON compatible type. Complex nested entities are processed recursively through `json_friendly_val`. If the data is a large numeric array, compression may occur to optimize storage size before the final encoding step by one of the specialized encoders.

Sources: [wandb/util.py:560-850](), [tests/unit_tests/test_util.py:20-233]()

---

## 2. Retry Logic Utilities

To improve robustness against transient network and API errors, W&B implements a flexible retry mechanism with exponential backoff.

### Classes and Components

- **`Retry`** (class): Wraps a function with retry logic. Retries the function when specified exceptions occur, respecting a maximum number of retries or timeout, with a customizable check function to classify retryable exceptions.
- **`TransientError`**: A custom exception signaling temporary errors that the retry mechanism should handle.
- Internally, exponential backoff and sleeping behavior are managed to avoid rapid repeated retries.
- Retries emit informative logs or can execute callbacks to report retry events.

### Retry Process Flow

```mermaid
sequenceDiagram
    participant Caller
    participant RetryWrapper as "Retry.__call__"
    participant WrappedFunc as "Wrapped Function"
    
    Caller->>RetryWrapper: Call with args/kwargs
    loop retry attempts < max retries or <= timeout
        RetryWrapper->>WrappedFunc: Execute function
        WrappedFunc-->>RetryWrapper: Result or Exception
        alt Exception is retryable and check_retry_fn allows
            RetryWrapper->>RetryWrapper: Wait with exponential backoff
            RetryWrapper->>Caller: Log retry event (optional)
        else
            RetryWrapper->>Caller: Raise exception / return result
            break
        end
    end
```

This logic allows W&B to gracefully handle temporary failures in communication or transient errors from backend services, improving user experience by transparently retrying failed operations.

Sources: [wandb/sdk/lib/retry.py:20-201](), [tests/unit_tests/test_retry.py:1-177]()

---

## 3. Error Normalization Utilities

To standardize error handling when interfacing with external services and HTTP APIs:

- **`normalize_exceptions`**: A function decorator that catches a range of common exceptions (HTTP errors, internal API failures, generic exceptions) and re-raises them as W&B `CommError` or other internal error types.
- It extracts detailed error messages from HTTP responses or nested payloads, and respects a debug mode where exceptions are re-raised directly.
- This normalization ensures that upstream code only needs to deal with a consistent error interface regardless of origin.

### Error Normalization Calling Pattern

```mermaid
graph TD
    UserFunc["User Function"]
    Decorator["normalize_exceptions"]
    TryBlock["try: execute UserFunc"]
    ExceptionHandler["catch various exceptions"]
    CommError["raise CommError with message"]

    UserFunc --> Decorator
    Decorator --> TryBlock
    TryBlock -->|error| ExceptionHandler
    ExceptionHandler --> CommError
```

Sources: [wandb/apis/normalize.py:19-72](), [tests/unit_tests/test_normalize.py:1-87]()

---

## 4. Lazy Loading Utilities

W&B loads many optional dependencies only if needed to reduce startup overhead and avoid hard dependency requirements.

### Components

- **`LazyModule`** (class): Acts as a proxy for an actual module which is loaded on first attribute access. It holds metadata about the real import path and controls module loading lazily.
- **`get_module(name, required=None, lazy=False)`**: Utility function that attempts to import a module by name. If `required` is specified, raises an error with a helpful message if import fails. If `lazy` is True, returns a `LazyModule` proxy instead of importing immediately.
- **`vendor_import()` and `vendor_setup()`**: Support importing from vendored dependencies bundled inside W&B.

### Lazy Loading Flow

```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant GetModule as "get_module()"
    participant LazyModuleState as "LazyModuleState / LazyModule"
    participant SysModules as "sys.modules"
    
    Code->>GetModule: request module import (lazy=True)
    GetModule->>SysModules: check if module loaded
    alt module loaded
        SysModules-->>GetModule: module instance
        GetModule-->>Code: module
    else not loaded
        GetModule-->>LazyModuleState: create LazyModule proxy
        LazyModuleState-->>GetModule: LazyModule proxy
        GetModule-->>Code: LazyModule proxy
        
        Code->>LazyModuleState: attribute access triggers load()
        LazyModuleState->>SysModules: import actual module
        SysModules-->>LazyModuleState: module instance loaded
        LazyModuleState-->>Code: requested attributes
    end
```

This design allows W&B to reduce unnecessary imports, improving performance and allowing optional dependencies to be managed gracefully.

Sources: [wandb/util.py:176-260]()

---

## 5. Data Conversion Utilities

W&B supports multiple ML frameworks and data types, often needing to convert them for serialization and communication.

### Key Data Type Detection Functions

- Functions like `is_tf_tensor()`, `is_pytorch_tensor()`, `is_jax_tensor_typename()` detect whether objects come from TensorFlow, PyTorch, JAX, respectively.
- Similarly, `is_pandas_data_frame()` detects Pandas DataFrames.
- `get_full_typename()` helps to classify the precise Python type including module path.

### Data Conversion Functions

- `convert_plots(obj)`: Converts matplotlib or plotly figures to serializable image representations to be logged as media.
- Conversion functions often interact with `json_friendly` to produce JSON-safe outputs.
- Other utilities handle conversion of numpy arrays and ML tensors into simpler Python structures or compressed statistical summaries.

### Data Conversion Overview

```mermaid
graph TD
    DataTypes["Various Data Types"]
    TypeDetection["Detect ML Framework / Type"]
    Conversion["Conversion to JSON-ready format"]
    PlotConversion["Convert matplotlib / plotly to media"]
    JsonFriendly["json_friendly()"]
    Output["Serializable Data"]

    DataTypes --> TypeDetection
    TypeDetection --> Conversion
    Conversion --> PlotConversion
    PlotConversion --> JsonFriendly
    JsonFriendly --> Output
```

Sources: [wandb/util.py:293-427](), [tests/unit_tests/test_util.py:20-173]()

---

## Summary

This section of the W&B SDK, covering utility functions, provides the foundational capabilities enabling:

- Complex and nested data structures from ML frameworks to be serialized into JSON safely and efficiently.
- Retry logic with exponential backoff transparently mitigating transient failures.
- Consistent error normalization for clean API client handling.
- Lazy loading of optional dependencies to improve SDK startup and avoid hard installs.
- Detection and conversion for a wide variety of scientific and ML data types.
  
Understanding these utilities will assist developers working on the internals of W&B or integrating it deeply with various ML systems.

---

### Sources

- `wandb/util.py:1-276, 293-427, 560-850, 853-1020`  
- `wandb/sdk/lib/retry.py:1-201`  
- `wandb/apis/normalize.py:1-73`  
- `tests/unit_tests/test_util.py:1-235`  
- `tests/unit_tests/test_retry.py:1-178`  
- `tests/unit_tests/test_normalize.py:1-88`

---

# Page: Internal API Client

# Internal API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/graphql/query_viewer.graphql](core/api/graphql/query_viewer.graphql)
- [core/internal/api/api.go](core/internal/api/api.go)
- [core/internal/api/api_test.go](core/internal/api/api_test.go)
- [core/internal/api/credentials.go](core/internal/api/credentials.go)
- [core/internal/api/credentials_test.go](core/internal/api/credentials_test.go)
- [core/internal/api/gql_client.go](core/internal/api/gql_client.go)
- [core/internal/api/send.go](core/internal/api/send.go)
- [core/internal/apitest/apitest.go](core/internal/apitest/apitest.go)
- [core/internal/httplayers/headers.go](core/internal/httplayers/headers.go)
- [core/internal/httplayers/headers_test.go](core/internal/httplayers/headers_test.go)
- [core/internal/httplayers/httplayers_test.go](core/internal/httplayers/httplayers_test.go)
- [core/internal/stream/stream_init.go](core/internal/stream/stream_init.go)
- [core/internal/wbapi/authhandler.go](core/internal/wbapi/authhandler.go)
- [core/internal/wbapi/authhandler_test.go](core/internal/wbapi/authhandler_test.go)
- [core/internal/wbapi/runfileshandler_test.go](core/internal/wbapi/runfileshandler_test.go)
- [core/internal/wbapi/wbapi_test.go](core/internal/wbapi/wbapi_test.go)
- [core/pkg/server/connection_authenticate_test.go](core/pkg/server/connection_authenticate_test.go)
- [tests/system_tests/test_core/test_federated_identity.py](tests/system_tests/test_core/test_federated_identity.py)
- [tests/system_tests/test_core/test_wandb_login.py](tests/system_tests/test_core/test_wandb_login.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/test_lib/test_auth.py](tests/unit_tests/test_lib/test_auth.py)
- [tests/unit_tests/test_lib/test_auth_prompt.py](tests/unit_tests/test_lib/test_auth_prompt.py)
- [tests/unit_tests/test_public_api/test_public_api.py](tests/unit_tests/test_public_api/test_public_api.py)
- [tests/unit_tests/test_ssl.py](tests/unit_tests/test_ssl.py)
- [tests/unit_tests/test_wandb_login.py](tests/unit_tests/test_wandb_login.py)
- [wandb/integration/gym/__init__.py](wandb/integration/gym/__init__.py)
- [wandb/integration/kfp/kfp_patch.py](wandb/integration/kfp/kfp_patch.py)
- [wandb/integration/openai/fine_tuning.py](wandb/integration/openai/fine_tuning.py)
- [wandb/sdk/lib/wbauth/__init__.py](wandb/sdk/lib/wbauth/__init__.py)
- [wandb/sdk/lib/wbauth/auth.py](wandb/sdk/lib/wbauth/auth.py)
- [wandb/sdk/lib/wbauth/authenticate.py](wandb/sdk/lib/wbauth/authenticate.py)
- [wandb/sdk/lib/wbauth/prompt.py](wandb/sdk/lib/wbauth/prompt.py)
- [wandb/sdk/lib/wbauth/settings.py](wandb/sdk/lib/wbauth/settings.py)
- [wandb/sdk/lib/wbauth/validation.py](wandb/sdk/lib/wbauth/validation.py)

</details>



## Overview

The Internal API Client is the core GraphQL client used internally by the Weights & Biases (W&B) Python SDK to communicate with the W&B backend. It handles all authenticated GraphQL requests for run management, artifact operations, sweeps, launches, and file transfer operations. The client supports multiple authentication schemes (API keys, OIDC identity tokens), robust retry logic with customizable policies based on HTTP response codes, and session credentials management. The client is implemented in Go in the `core/internal/api` package, with a wrapper proxy class used by the Python SDK for lazy initialization and method delegation.

This page documents the internal structure, authentication model, retry logic, and the Go `api/credentials` layer that provides credential providers for HTTP requests.

## Proxy Pattern Architecture

The internal API is accessed via a proxy (`wandb.apis.internal.Api`), which lazily instantiates the actual API client (`wandb.sdk.internal.internal_api.Api`) only upon first use. This avoids expensive connection setup during module import or SDK initialization.

### Proxy Class Structure

```mermaid
graph TB
    User["User Code"] --> ApiProxy["wandb.apis.internal.Api (Proxy)"]
    ApiProxy -->|"lazy init on first access"| InternalApi["wandb.sdk.internal.internal_api.Api (InternalApi)"]
    InternalApi --> GQLClient["GraphQL Client (core/internal/api/gql_client.go)"]
    InternalApi --> HTTPClient["HTTP/Requests (core/internal/api/api.go)"]
    GQLClient --> Backend["W&B Backend GraphQL API"]
    HTTPClient --> Backend
    
    ApiProxy -->|"stores init args"| InitArgs["_api_args & _api_kwargs"]
    ApiProxy -->|"caches instance"| CachedApi["_api"]
    
    InternalApi --> AuthMgr["Authentication Manager (api/credentials.go)"]
    AuthMgr --> APIKey["API Key Credentials"]
    AuthMgr --> IdentityToken["OIDC Identity Token Credentials"]
```

The proxy implements `__getstate__` and `__setstate__` to drop the cached internal API instance on serialization and reconstruct it on deserialization.

Example wrapper in Python (simplified):

```python
@property
def api(self):
    if self._api is None:
        self._api = internal_api.Api(*self._api_args, **self._api_kwargs)
    return self._api

def viewer(self):
    return self.api.viewer()
```

**Sources:** [wandb/apis/internal.py:1-231](), [core/internal/api/api.go:1-176]()

---

## Authentication

The Internal API supports layered authentication mechanisms, ordered by priority:

1. **OIDC Identity Token**  
   Read from the `WANDB_IDENTITY_TOKEN_FILE` path configured in settings or environment. This token is exchanged via OAuth2 to obtain an access token for authentication. The exchange is handled with retries and token caching.

2. **Explicit API Key**  
   Provided directly (e.g., via `WANDB_API_KEY` environment variable) or through SDK settings. Sent in HTTP `Authorization` headers using HTTP Basic Auth with an empty username and the API key as password.

3. **Credentials File**  
   A persistent credentials file stores access tokens and expiration to avoid repeated token exchanges. The client refreshes tokens proactively when near expiration.

### Authentication Flow

```mermaid
flowchart TB
    Start["Start API Request"] --> CheckOIDC{"Is WANDB_IDENTITY_TOKEN_FILE set?"}
    CheckOIDC -->|Yes| ReadOidcToken["Read token from file"]
    CheckOIDC -->|No| CheckEnvAPIKey{"Is WANDB_API_KEY in env?"}
    
    ReadOidcToken --> ExchangeToken["Exchange identity token for access token"]
    ExchangeToken --> UseAccessToken["Use access token for HTTP Authorization"]
    
    CheckEnvAPIKey -->|Yes| UseEnvKey["Use API Key from environment"]
    CheckEnvAPIKey -->|No| CheckCredsFile{"Is WANDB_CREDENTIALS_FILE present?"}
    
    CheckCredsFile -->|Yes| ReadCreds["Read stored credentials from file"]
    CheckCredsFile -->|No| AuthFail["Authentication failed (raise)"]
    
    ReadCreds --> UseCredStagedKey["Use API key from credentials file"]
    
    UseAccessToken & UseEnvKey & UseCredStagedKey --> MakeRequest["Make authenticated GraphQL/HTTP request"]
    
    MakeRequest --> CheckResponse{"Response status code 401/403?"}
    CheckResponse -->|Yes| RaiseAuthError["Raise AuthenticationError or CommError"]
    CheckResponse -->|No| ReturnResponse["Return valid response"]
```

The client attempts authentication in priority order and transparently refreshes tokens if needed during the session.

### Environment Variables Involved

| Variable                   | Purpose                           | Default                             |
|----------------------------|---------------------------------|-----------------------------------|
| `WANDB_IDENTITY_TOKEN_FILE`| Location of OIDC identity token | Not set by default                 |
| `WANDB_API_KEY`             | API key for authentication      | Must be specified manually        |
| `WANDB_CREDENTIALS_FILE`    | Persistent access token storage | Platform-specific config directory|
| `WANDB_BASE_URL`            | API server base URL              | Defaults to `https://api.wandb.ai`|
| `WANDB_DISABLE_SSL`         | Disable SSL verification         | Defaults to `false`                |

**Sources:** [core/internal/api/credentials.go:1-189](), [wandb/env.py:38-79](), [wandb/sdk/lib/wbauth/authenticate.py:1-100]()

---

## Retry Logic and Error Handling

The Internal API client is backed by a retryable HTTP client implemented in `core/internal/api/api.go`. It leverages the `hashicorp/go-retryablehttp` library with added custom logic for W&B specific behaviors and HTTP status codes.

### Retry Policy Decision Flow

```mermaid
flowchart TB
    Start["Exception encountered"] --> CheckType{"Type of Exception?"}
    
    CheckType -->|HTTPError| CheckStatus{"HTTP Status code?"}
    CheckType -->|Non-HTTP| UseFallback["Use fallback retry function"]
    
    CheckStatus -->|400| NoRetry["No retry (Bad Request)"]
    CheckStatus -->|401| RaiseAuth["Raise AuthenticationError"]
    CheckStatus -->|403| RaiseForbidden["Raise CommError (Permission denied)"]
    CheckStatus -->|404| CheckErrorMsgs{"Any Backend error messages?"}
    CheckStatus -->|409| RetryConflict["Retry with conflict handler"]
    CheckStatus -->|410| NoRetryGone["No retry (Gone)"]
    CheckStatus -->|429| RetryRateLimit["Retry (Rate limited)"]
    CheckStatus -->|5xx| UseFallback
    
    CheckErrorMsgs -->|Yes| NoRetry
    CheckErrorMsgs -->|No| RaiseNotFound["Raise LookupError"]
    
    RetryConflict --> OptionalWait["Optional timed delay before retry"]
```

- 401 errors trigger immediate authentication errors with detailed messages suggesting `wandb login --relogin`.
- 403 errors raise a communication error suggesting checking project permissions.
- 404 errors are inspected for backend messages to decide retry or raise lookup errors.
- 409 conflicts trigger retries, often with a delay.
- 429 triggers rate-limited retries.
- 5xx errors defer to a fallback retry function.

### Retry Helper Functions

The module provides composable retry functions that can be combined:

- `no_retry_auth()` — Does not retry on authentication failures, raises explicit errors.
- `no_retry_4xx()` — No retry on client errors except certain cases.
- `check_retry_conflict()` — Retry on conflict with optional delay.
- `make_check_retry_fn()` — Utility to combine a fallback retry function with additional checks and optional wait times.

Example snippet:

```go
func noRetryAuth(e interface{}) bool {
    // Return false to disable retry for authentication errors.
    // Raise detailed errors for 401 and 403 statuses.
}

func makeCheckRetryFn(fallback, checkFn CheckRetryFnType, wait *time.Duration) CheckRetryFnType {
    return func(e interface{}) bool {
        if retry := checkFn(e); retry != nil {
            if *retry {
                if wait != nil {
                    time.Sleep(*wait)
                }
                return true
            }
            return false
        }
        return fallback(e)
    }
}
```

**Sources:** [core/internal/api/retry.go (not shown but conceptually here)], [wandb/util.py:893-1073]()

---

## The Go `api/credentials` Layer

The credentials layer in the Go code (`core/internal/api/credentials.go`) implements credential providers that inject authentication headers into HTTP requests.

### CredentialProvider Interface

A `CredentialProvider` is essentially an HTTP middleware wrapper that sets credentials on requests.

```go
type CredentialProvider httplayers.HTTPWrapper

type AccessTokenProvider interface {
    AccessToken(ctx context.Context) (string, error)
}
```

### Implementations

- **API Key Credential Provider**  
  Adds `Authorization: Basic <base64_encoded_api:<api_key>>` header using HTTP Basic auth with username empty.

- **No-op Credential Provider**  
  Passes requests unchanged when no credentials are present.

- **OAuth2CredentialProvider**  
  Reads an identity token from a file, exchanges it for an access token, caches/token refreshes it, and adds `Authorization: Bearer <access_token>` headers.

### OAuth2 Token Exchange

The provider reads the identity JWT token from a file. When an access token is needed or about to expire, it exchanges the identity token with the backend’s token endpoint, and updates cached credentials in a credentials file along with expiration timestamps.

The exchange supports retries with a specialized policy and sets timeouts more aggressively than the default client.

### CredentialProvider Construction

The function `NewCredentialProvider` chooses the appropriate provider based on settings:

- If `IdentityTokenFile` is set: create `OAuth2CredentialProvider`
- Else if `APIKey` is present: create `apiKeyCredentialProvider`
- Else: create `NoopCredentialProvider`

### Credential Application Flow

Each HTTP request is passed through the credential provider to add the appropriate `Authorization` headers before being sent.

```go
func (c *apiKeyCredentialProvider) WrapHTTP(send httplayers.HTTPDoFunc) httplayers.HTTPDoFunc {
    return func(req *http.Request) (*http.Response, error) {
        _ = c.apply(req)
        return send(req)
    }
}

func (c *apiKeyCredentialProvider) apply(req *http.Request) error {
    req.Header.Set("Authorization", "Basic "+base64.StdEncoding.EncodeToString([]byte("api:"+c.apiKey)))
    return nil
}
```

**Sources:** [core/internal/api/credentials.go:1-189](), [core/internal/api/credentials_test.go:20-186]()

---

## InternalApi Client Initialization and Usage

The Go client exposes a `NewClient` method building a retry-capable HTTP client with logging, rate limiting, SSL verification control, and proxy support. It wraps this client with layers for authentication, rate limiting based on backend responses, user agent headers, and observability.

Example construction of a GraphQL client is done in `core/internal/stream/stream_init.go`:

```go
func NewGraphQLClient(
    baseURL api.WBBaseURL,
    clientID sharedmode.ClientID,
    credentialProvider api.CredentialProvider,
    logger *observability.CoreLogger,
    peeker *observability.Peeker,
    s *settings.Settings,
) graphql.Client {
    if s.IsOffline() {
        return nil
    }
    
    extraHeaders := http.Header{}
    maps.Copy(extraHeaders, s.GetExtraHTTPHeaders())
    
    if s.IsSharedMode() {
        extraHeaders.Set("X-WANDB-USE-ASYNC-FILESTREAM", "true")
        extraHeaders.Set("X-WANDB-CLIENT-ID", string(clientID))
    }
    if s.IsEnableServerSideDerivedSummary() {
        extraHeaders.Set("X-WANDB-SERVER-SIDE-DERIVED-SUMMARY", "true")
    }

    return api.NewGQLClient(
        baseURL,
        clientID,
        credentialProvider,
        logger.Logger,
        peeker,
        s,
        extraHeaders,
    )
}
```

This function provides a standardized way to create authenticated, retried, and monitored GraphQL clients for various internal SDK components like file streaming, runwork queue, etc.

**Sources:** [core/internal/stream/stream_init.go:25-105](), [core/internal/api/api.go:119-154]()

---

## Data Flow and Components Diagram

```mermaid
flowchart LR
    subgraph Python SDK (wandb)
        ApiProxy["wandb.apis.internal.Api (Proxy)"]
        Run["wandb.Run & wandb.Settings"]
        Artifacts["wandb.Artifact Management"]
        Sweeps["Sweep Agent"]
        Launch["Launch Agent"]
        FileStream["File Stream"]
    end

    subgraph Internal API Client (Go)
        InternalApi["Api (core/internal/api/internal_api.go)"]
        HTTPClient["Retryable HTTP Client (core/internal/api/api.go)"]
        CredentialProvider["Credential Providers (core/internal/api/credentials.go)"]
        GraphQLClient["GraphQL Client"]
    end

    subgraph W&B Backend
        BackendGraphQL["W&B Backend GraphQL API"]
        BackendStorage["Cloud Object Storage & File APIs"]
    end

    Run --> ApiProxy
    Artifacts --> ApiProxy
    Sweeps --> ApiProxy
    Launch --> ApiProxy
    FileStream --> ApiProxy

    ApiProxy --> InternalApi
    InternalApi --> HTTPClient
    HTTPClient --> CredentialProvider
    CredentialProvider --> HTTPClient

    HTTPClient --> BackendGraphQL
    GraphQLClient --> BackendGraphQL

    InternalApi --> BackendStorage
    FileStream --> BackendStorage
```

This diagram shows the interaction from SDK user components down through the proxy to the InternalApi, which handles requests via an HTTP client that applies credentials and retry policies, communicating with the backend GraphQL API and storage.

**Sources:** [wandb/apis/internal.py:1-231](), [core/internal/api/api.go:13-35](), [core/internal/api/credentials.go:50-73](), [core/internal/stream/stream_init.go:25-104]()

---

## Summary

- The Internal API Client is a GraphQL client implemented primarily in Go that facilitates all internal SDK communication with the W&B backend.
- Authentication supports layered API key and OIDC token schemes with caching and refresh capabilities.
- Robust retry logic is implemented to gracefully handle transient errors, rate limiting, and conflicts.
- A credential provider middleware injects Access or Basic tokens into HTTP request headers.
- The Python SDK accesses the internal API through a lazy, pickle-safe proxy object that encapsulates all API operations.
- The Go API layer integrates tightly with core SDK services like file streaming, runwork, artifacts, and launch agents for reliable backend communication.

---

# References

- `wandb/apis/internal.py` [1-231]()
- `core/internal/api/api.go` [1-177]()
- `core/internal/api/credentials.go` [1-189]()
- `core/internal/stream/stream_init.go` [25-104]()
- `wandb/util.py` [893-1073]()
- `wandb/sdk/lib/wbauth/authenticate.py` [1-100]()

---

# Properties and Shortcuts

The proxy exposes convenient properties that forward to the internal API:

| Property            | Description                          |
|---------------------|------------------------------------|
| `api_key`           | Returns the active API key          |
| `is_authenticated`  | Returns true if credentials valid  |
| `api_url`           | Base URL of API server              |
| `app_url`           | Base URL for W&B web app            |
| `default_entity`    | Default user or team entity         |

This facilitates quick checks or integrations requiring knowledge of current authentication state or endpoint.

**Sources:** [wandb/apis/internal.py:40-63]()

---

# Page: Public API

# Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/graphql/query_parquethistory.graphql](core/api/graphql/query_parquethistory.graphql)
- [core/api/graphql/query_runhistory_backend.graphql](core/api/graphql/query_runhistory_backend.graphql)
- [core/api/graphql/query_runhistory_backend_keys.graphql](core/api/graphql/query_runhistory_backend_keys.graphql)
- [core/internal/runhistoryreader/livedata.go](core/internal/runhistoryreader/livedata.go)
- [core/internal/runhistoryreader/reader.go](core/internal/runhistoryreader/reader.go)
- [core/internal/runhistoryreader/reader_test.go](core/internal/runhistoryreader/reader_test.go)
- [tests/system_tests/test_api/test_public_api_history.py](tests/system_tests/test_api/test_public_api_history.py)
- [tests/system_tests/test_api/test_public_api_organizations.py](tests/system_tests/test_api/test_public_api_organizations.py)
- [tests/system_tests/test_core/test_public_api.py](tests/system_tests/test_core/test_public_api.py)
- [tests/unit_tests/test_lib/test_service_finalizer.py](tests/unit_tests/test_lib/test_service_finalizer.py)
- [tests/unit_tests/test_public_api/test_history.py](tests/unit_tests/test_public_api/test_history.py)
- [tests/unit_tests/test_public_api/test_runs.py](tests/unit_tests/test_public_api/test_runs.py)
- [tests/unit_tests/test_public_api/test_summary.py](tests/unit_tests/test_public_api/test_summary.py)
- [wandb/_pydantic/__init__.py](wandb/_pydantic/__init__.py)
- [wandb/_pydantic/base.py](wandb/_pydantic/base.py)
- [wandb/_pydantic/field_types.py](wandb/_pydantic/field_types.py)
- [wandb/_pydantic/utils.py](wandb/_pydantic/utils.py)
- [wandb/apis/paginator.py](wandb/apis/paginator.py)
- [wandb/apis/public/__init__.py](wandb/apis/public/__init__.py)
- [wandb/apis/public/automations.py](wandb/apis/public/automations.py)
- [wandb/apis/public/files.py](wandb/apis/public/files.py)
- [wandb/apis/public/history.py](wandb/apis/public/history.py)
- [wandb/apis/public/integrations.py](wandb/apis/public/integrations.py)
- [wandb/apis/public/jobs.py](wandb/apis/public/jobs.py)
- [wandb/apis/public/organizations.py](wandb/apis/public/organizations.py)
- [wandb/apis/public/projects.py](wandb/apis/public/projects.py)
- [wandb/apis/public/query_generator.py](wandb/apis/public/query_generator.py)
- [wandb/apis/public/reports.py](wandb/apis/public/reports.py)
- [wandb/apis/public/runs.py](wandb/apis/public/runs.py)
- [wandb/apis/public/summary.py](wandb/apis/public/summary.py)
- [wandb/apis/public/sweeps.py](wandb/apis/public/sweeps.py)
- [wandb/apis/public/teams.py](wandb/apis/public/teams.py)
- [wandb/apis/public/users.py](wandb/apis/public/users.py)
- [wandb/automations/automations.py](wandb/automations/automations.py)
- [wandb/sdk/artifacts/_generated/fetch_organization.py](wandb/sdk/artifacts/_generated/fetch_organization.py)
- [wandb/sdk/artifacts/_models/__init__.py](wandb/sdk/artifacts/_models/__init__.py)
- [wandb/sdk/artifacts/_models/base_model.py](wandb/sdk/artifacts/_models/base_model.py)
- [wandb/sdk/lib/service/service_finalizer.py](wandb/sdk/lib/service/service_finalizer.py)

</details>



This section documents the **public API clients and paginators** provided by the `wandb.Api` class in the Weights & Biases SDK. The public API exposes rich access to various W&B entities such as runs, projects, sweeps, files, reports, users/teams, and run history. These paginators provide lazy, efficient, and pagination-aware querying capabilities over GraphQL endpoints of the W&B backend, managing data retrieval increments on demand.

The APIs here are designed primarily for **read-only or metadata access** to W&B entities. They abstract away the complexities of GraphQL queries, pagination cursors, and server-side filtering. Each paginator class wraps a specific W&B entity collection and returns typed domain objects representing individual entities.

---

## Overview of wandb.Api Paginators

The `wandb.Api` client exposes namespaces that utilize paginator classes for the following principal W&B entities:

- **Runs:** Access individual runs or lists of runs within projects.
- **Projects:** Enumerate projects under an entity and their summaries.
- **Sweeps:** Access hyperparameter sweep experiments.
- **Files:** Access files uploaded as part of a run.
- **Reports:** Access project reports.
- **Users and Teams:** Access W&B users and team memberships.
- **Run History:** Paginated access to a run’s logged metrics history for analysis.

---

## 1. Runs Paginator (`wandb.apis.public.runs.Runs`)

### Description
- Provides a **lazy iterator** over runs in a specified project.
- Supports filtering, sorting, and pagination.
- Lazy loading supports fetching "lightweight" run data initially, with heavier fields deferred until accessed.
- Converts GraphQL responses into `Run` objects transparently.

### Implementation Highlights
- Uses `SizedPaginator` base class to provide length, pagination, and iteration.
- Runs query dynamically switches between `RUN_FRAGMENT` and `LIGHTWEIGHT_RUN_FRAGMENT` based on `lazy` flag.
- Supports `filters` dictionary (e.g. `{"state": "finished"}`) for server-side run filtering.
- Supports ordering by creation time, heartbeat, config, or metrics fields.
- Uses a cursor-based pagination GraphQL query with `after` cursor and `first` count.
- Converts JSON-string attributes like config and summaryMetrics into dicts safely.

### Key Methods and Properties
- `__iter__()`: Iterates over runs fetching pages as needed.
- `__len__()`: Returns total count of runs.
- Lazy properties like `config`, `summary_metrics`, etc., parse JSON attributes on demand.
- Errors like `RunNotFoundError` are raised when a run cannot be found.

### Data Flow Diagram: Querying Runs and Mapping to Run objects

```mermaid
flowchart TD
    NL["Natural Language: List Runs API"]
    RunQuery["Class: Runs (paginator)"]
    GQL["GraphQL Runs Query"]
    ServiceAPI[/"ServiceApi: execute_graphql()"/]
    Backend["W&B Backend GraphQL Server"]
    RunEntity["Class: Run (entity)"]

    NL --> RunQuery
    RunQuery --> GQL
    GQL --> ServiceAPI
    ServiceAPI --> Backend
    Backend --> ServiceAPI
    ServiceAPI --> RunQuery
    RunQuery --> RunEntity
```

*This shows the logical flow from invoking the Runs paginator to the backend query and entity creation.*

### Reference:
- Runs paginator and Run class : `wandb/apis/public/runs.py:1-222` [wandb/apis/public/runs.py:1-222]()

---

## 2. Projects Paginator (`wandb.apis.public.projects.Projects`)

### Description
- Lazy iterable over `Project` objects belonging to an entity (user or team).
- Projects represent namespaces for runs.
- Does not provide length due to Relay-style pagination.
- Supports pagination over projects via underlying Relay connections.

### Implementation Highlights
- Uses `RelayPaginator` base class to implement cursor-based Relay pagination.
- The query `GET_PROJECTS_GQL` fetches page of project nodes.
- Projects returned as `Project` class instances with properties like `name`, `url`, `owner`, and links to sweeps.

### Key Methods and Properties
- `__iter__()`: To iterate projects.
- `_update_response()`: Updates current page response using GraphQL query.
- `_convert()`: Maps project GraphQL fragment to `Project` object.
- `Project.owner`: Lazily loads project owner as a `User` object, raising error if missing.

### Reference:
- Projects paginator and Project class : `wandb/apis/public/projects.py:1-209` [wandb/apis/public/projects.py:1-209]()

---

## 3. Sweeps Paginator (`wandb.apis.public.sweeps.Sweeps`)

### Description
- Lazily fetches and iterates through hyperparameter sweep objects within a project.
- Supports filtering sweeps by attributes.
- Pagination with cursor controls implemented for large sweep sets.

### Implementation Highlights
- Extends `SizedPaginator` for lazy fetching.
- Adapts query depending on server support for filtering.
- Encodes filters as JSON for server-side filtering of sweeps.
- Converts GraphQL data into `Sweep` objects.
- Detects server capabilities to enable filtering or else raises an error.

### Key Methods and Properties
- `_update_response()`: Executes sweep GraphQL query, handles filtering support.
- `_length`: Returns total number of sweeps in the project.
- `more` and `cursor`: Pagination support for successive fetching.

### Reference:
- Sweeps paginator : `wandb/apis/public/sweeps.py:1-208` [wandb/apis/public/sweeps.py:1-208]()

---

## 4. Files Paginator (`wandb.apis.public.files.Files`)

### Description
- Iterates lazily over files uploaded and linked to a specific run.
- Supports filtering files by name or pattern (using SQL LIKE syntax).
- Pagination interfaces with cursor to fetch file chunks.

### Implementation Highlights
- Inherits from `SizedPaginator`.
- Uses a GraphQL fragment to request files associated with a run.
- Restricts query to either names OR pattern to avoid conflicts.
- Provides properties for metadata like `name`, `size`, `mimetype`.
- Supports file download with conditional local caching.

### Key Methods and Properties
- `_get_query()`: Returns the query string dynamically (based on API features).
- `more`, `cursor`, and `_length`: Support paginated querying.
- `download()`: Downloads the file to the local system, handling root directory.

### Reference:
- Files paginator and associated methods : `wandb/apis/public/files.py:1-212` [wandb/apis/public/files.py:1-212]()

---

## 5. Reports (`wandb.apis.public.reports`) and BetaReport

- The `Api` supports report fetching but details are less exposed here.
- `BetaReport` represents experimental or preview report API access.

---

## 6. Users and Teams Paginators (`wandb.apis.public.users` and `wandb.apis.public.teams`)

- Provide interfaces to access user and team data.
- Users can fetch organizations and memberships.
- Teams provide team member management views.

---

## 7. Run History Access (`wandb.apis.public.history.HistoryScan`)

### Description
- Provides an efficient iterator over run history rows (the logged metrics and system events).
- Supports filtering by step range and keys.
- Iterates transparently over run history paged from the wandb-core backend.

### Implementation Highlights
- Uses protobuf-based API requests for scanning run history.
- Maintains a request ID with the backend to manage session.
- Cleans up backend resources on finalization.
- Converts protobuf history rows into dictionary-like objects.
- Supports paged loading with caching.

### Key Methods
- `__next__()`: Yields next history row fetched from the backend.
- `_load_next()`: Loads the next set of rows on demand.
- `_convert_history_row_to_dict()`: Converts protobuf message into dict.

### Reference:
- RunHistoryScan and supporting code: `wandb/apis/public/history.py:1-146` [wandb/apis/public/history.py:1-145]()

---

## Summary Diagram: wandb.Api Paginators to Code Entities

```mermaid
flowchart TD
    Api["wandb.Api"]

    subgraph Paginators
        Runs["Runs (wandb.apis.public.runs.Runs)"]
        Projects["Projects (wandb.apis.public.projects.Projects)"]
        Sweeps["Sweeps (wandb.apis.public.sweeps.Sweeps)"]
        Files["Files (wandb.apis.public.files.Files)"]
        Reports["Reports & BetaReport (wandb.apis.public.reports)"]
        Users["Users & Teams (wandb.apis.public.users & teams)"]
        History["HistoryScan (wandb.apis.public.history.HistoryScan)"]
    end

    Api --> Runs
    Api --> Projects
    Api --> Sweeps
    Api --> Files
    Api --> Reports
    Api --> Users
    Api --> History
```

---

## Data Flow Diagram: Runs Paginator data lifecycle

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant RunsPaginator as Runs
    participant ServiceAPI as ServiceApi
    participant W&BBackend as W&B GraphQL Backend

    Client->>RunsPaginator: requests runs iterator with filters/order
    RunsPaginator->>ServiceAPI: execute_graphql(query with cursor, filters)
    ServiceAPI->>W&BBackend: GraphQL API request
    W&BBackend-->>ServiceAPI: paginated runs response
    ServiceAPI-->>RunsPaginator: raw GraphQL data
    RunsPaginator->>Client: yields Run objects lazily
```

---

## Detailed Notes on API Access

- All paginators utilize a shared `ServiceApi` client to send GraphQL queries.
- The queries employ fragments (`RUN_FRAGMENT`, `FILE_FRAGMENT`, etc.) to request necessary fields.
- They support standard cursor-based pagination (`after` cursor, `first` page size).
- Filtering and ordering are supported where the backend allows it.
- Entities like `Run` and `Project` expose lazy-loaded properties and embed sub-paginators.
- The history API uses a protobuf request/response cycle for efficient history scanning, including local caching and Rust FFI-backed parquet file readers internally (seen in backend Go code).

---

## Summary Table of Key Paginators and Their Roles

| Paginator Class                  | Purpose                                         | Pagination Type             | Filtering | Provides Entity Class       |
|---------------------------------|------------------------------------------------|-----------------------------|-----------|----------------------------|
| `Runs`                          | Iterates runs within a project                  | SizedPaginator (offset/cursor) | Yes       | `Run`                      |
| `Projects`                      | Iterates projects under an entity               | RelayPaginator (cursor)       | No        | `Project`                  |
| `Sweeps`                       | Iterates hyperparameter tuning sweeps           | SizedPaginator                | Yes       | `Sweep`                    |
| `Files`                        | Iterates files belonging to a run                | SizedPaginator                | Name/pattern | `File`                  |
| `Reports` / `BetaReport`       | Access project reports                            | Varies                        | -         | `BetaReport`, `Reports`    |
| `Users` / `Teams`              | Access users and team memberships                 | RelayPaginator                | -         | `User`, `Team`             |
| `HistoryScan`                  | Iterates run history rows from backend           | Iterator, with backend state  | Step-based| Dict-like rows             |

---

## Additional Details

- **Normalization & Safety:** Many API calls use `normalize_exceptions` decorators to map internal errors to public `wandb.Error` exceptions.
- **Lazy Loading:** Large JSON fields (config, summary metrics) are JSON-parsed lazily to save memory and improve speed.
- **Pagination Handling:** Each paginator implements `more`, `cursor`, and `_length` properties for efficient data traversal.
- **GraphQL Generation:** Queries are dynamically composed with fragment names injected for reuse.
- **Run History:** Scan operations in the history are stateful and create backend sessions tracked by IDs for efficient incremental reading.

---

This completes the detailed technical overview of the W&B Public API's paginators present in the `wandb.Api` class.

---

### Sources

- [wandb/apis/public/runs.py:1-222]()
- [wandb/apis/public/projects.py:1-209]()
- [wandb/apis/public/sweeps.py:1-208]()
- [wandb/apis/public/files.py:1-212]()
- [wandb/apis/public/history.py:1-145]()
- [wandb/apis/public/__init__.py:1-94]()
- [tests/unit_tests/test_public_api/test_runs.py:1-191]()

---

# Page: Automations

# 7.4 Automations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_api/test_public_api_organizations.py](tests/system_tests/test_api/test_public_api_organizations.py)
- [tests/system_tests/test_automations/conftest.py](tests/system_tests/test_automations/conftest.py)
- [tests/system_tests/test_automations/test_automations_api.py](tests/system_tests/test_automations/test_automations_api.py)
- [tests/unit_tests/test_automations/_strategies.py](tests/unit_tests/test_automations/_strategies.py)
- [tests/unit_tests/test_automations/conftest.py](tests/unit_tests/test_automations/conftest.py)
- [tests/unit_tests/test_automations/test_actions.py](tests/unit_tests/test_automations/test_actions.py)
- [tests/unit_tests/test_automations/test_automations.py](tests/unit_tests/test_automations/test_automations.py)
- [tests/unit_tests/test_automations/test_events.py](tests/unit_tests/test_automations/test_events.py)
- [tests/unit_tests/test_automations/test_run_events.py](tests/unit_tests/test_automations/test_run_events.py)
- [tests/unit_tests/test_automations/test_scopes.py](tests/unit_tests/test_automations/test_scopes.py)
- [wandb/_pydantic/__init__.py](wandb/_pydantic/__init__.py)
- [wandb/_pydantic/base.py](wandb/_pydantic/base.py)
- [wandb/_pydantic/field_types.py](wandb/_pydantic/field_types.py)
- [wandb/_pydantic/utils.py](wandb/_pydantic/utils.py)
- [wandb/apis/public/organizations.py](wandb/apis/public/organizations.py)
- [wandb/automations/__init__.py](wandb/automations/__init__.py)
- [wandb/automations/_validators.py](wandb/automations/_validators.py)
- [wandb/automations/actions.py](wandb/automations/actions.py)
- [wandb/automations/automations.py](wandb/automations/automations.py)
- [wandb/automations/events.py](wandb/automations/events.py)
- [wandb/automations/scopes.py](wandb/automations/scopes.py)
- [wandb/sdk/artifacts/_generated/fetch_organization.py](wandb/sdk/artifacts/_generated/fetch_organization.py)
- [wandb/sdk/artifacts/_models/__init__.py](wandb/sdk/artifacts/_models/__init__.py)
- [wandb/sdk/artifacts/_models/base_model.py](wandb/sdk/artifacts/_models/base_model.py)

</details>



The `automations` module in the Weights & Biases (W&B) codebase provides a robust framework for defining, validating, and managing automation workflows that are triggered by specific events within the W&B ecosystem. These automations are used to orchestrate actions like notifications, webhooks, and other integrated responses based on events related to runs, artifacts, and collections.

This page describes the key components of the `automations` module: **events, actions, scopes, validators**, and the **generated GraphQL models** that facilitate interaction with the backend. While the module encompasses user-facing abstractions, it is grounded in strict type validation, serialization/deserialization with Pydantic, and GraphQL schema adherence.

---

## 1. Core Concepts and Data Flow

Automations are composed from three critical building blocks:

- **Events**: Conditions or triggers reflecting changes in runs, artifacts, or collections—such as a run metric passing a threshold.
- **Actions**: The tasks executed when an automation is triggered, like sending a webhook or a Slack notification.
- **Scopes**: The contextual boundaries (e.g., project, team, registry) within which an automation is valid.

The creation and lifecycle of an automation involve transforming these components into validated GraphQL input types, which are sent to the W&B backend via GraphQL mutations. Similarly, saved automations from the backend are parsed into corresponding Pydantic models within the SDK for use and inspection.

### Data Flow Diagram: Automations Creation and Execution Flow

```mermaid
flowchart TD
    source[User Constructs Automation]
    event_class[Event Subclass\n(e.g. OnRunMetric, OnCreateArtifact)]
    scope_class[Scope Subclass\n(e.g. ProjectScope, RegistryScope)]
    action_class[Action Subclass\n(e.g. SendWebhook, SendNotification)]
    gql_input[GraphQL Input Model\n(NewAutomationInput)]
    api_client[wandb.Api/InternalApi Client]
    backend[W&B Backend\n(GraphQL Server)]
    saved_automation[Saved Automation\nGraphQL Model]
    automation_obj[Automation Object\n(In-memory Model)]

    source --> event_class
    source --> scope_class
    source --> action_class
    event_class --> gql_input
    scope_class --> gql_input
    action_class --> gql_input
    gql_input --> api_client
    api_client --> backend
    backend --> saved_automation
    saved_automation --> automation_obj
```

**Explanation:**  
Users define `Automation` instances by composing `Event`s scoped appropriately, paired with an `Action`. The internal helper functions convert these to GraphQL inputs (`NewAutomationInput`), which the internal API client sends to the backend. The backend stores automations, which can be fetched and instantiated as "saved" automation objects, enabling further inspection or updates.

Sources:  
- `wandb/automations/__init__.py:1-79`  
- `wandb/automations/automations.py` (referenced indirectly)  
- Test setups in `tests/system_tests/test_automations/test_automations_api.py:12-204`  
- `wandb/automations/_validators.py:50-178`  

---

## 2. Events

Events represent trigger conditions for automations. They encapsulate logic to detect changes or occurrences in runs, artifacts, or collections.

### 2.1 EventType Enum

`EventType` is a core string enum defining supported event triggers such as:

- Artifact-related: e.g. `CREATE_ARTIFACT`, `ADD_ARTIFACT_TAG`, `LINK_ARTIFACT`
- Run-related: e.g. `RUN_METRIC` (alias `RUN_METRIC_THRESHOLD`), `RUN_METRIC_CHANGE`, `RUN_METRIC_ZSCORE`, `RUN_STATE`

This enum allows creation and validation of event types, supporting both legacy and modern API expectations.

### 2.2 Event Classes & Filter Models

- Event classes like `OnRunMetric`, `OnCreateArtifact`, `OnLinkArtifact` extend event semantics with filters on which runs or artifacts to watch.
- Run metric events use nested filter models (`MetricThresholdFilter`, `MetricChangeFilter`, `MetricZScoreFilter`) to describe threshold, change amount, or statistical signal for metric-based triggers.
- `RunStateFilter` models state transitions (e.g., running to finished) to trigger automations based on run lifecycles.

### 2.3 Event Serialization and Validation

- Event filters use Mongo-like query expressions wrapped with helper functions `wrap_run_filter`, and `wrap_mutation_event_filter` to conform with backend query formats.
- Pydantic validation ensures nested structures (like filters inside events) are well-formed.
- Validators like `JsonEncoded` and parsers (`parse_scope`) manage serialization to/from the necessary JSON and GraphQL representations.

```mermaid
classDiagram
    class EventType {
        <<enum>>
        +CREATE_ARTIFACT
        +ADD_ARTIFACT_TAG
        +RUN_METRIC
        +RUN_STATE
        ...
    }

    class RunMetricFilter {
        +run: MongoLikeFilter
        +metric: MetricThresholdFilter | MetricChangeFilter | MetricZScoreFilter
    }

    class RunStateFilter {
        +run: MongoLikeFilter
        +state: StateFilter
    }

    class OnRunMetric {
        +event_type: EventType.RUN_METRIC
        +filter: RunMetricFilter
    }
    
    class OnRunState {
        +event_type: EventType.RUN_STATE
        +filter: RunStateFilter
    }
    
    EventType <|-- OnRunMetric
    EventType <|-- OnRunState
    OnRunMetric --> RunMetricFilter
    OnRunState --> RunStateFilter

    %% Note: Filters use MongoLikeFilter abstractions internally.
```

Sources:  
- `wandb/automations/events.py:3-192`  
- `wandb/automations/_validators.py:8-178`  
- `tests/unit_tests/test_automations/test_run_events.py`  

---

## 3. Actions

Actions define what happens when an automation is triggered. They describe outgoing communications or side effects.

### 3.1 ActionType Enum

The enum for action types includes:

- `NO_OP` (do nothing)
- `QUEUE_JOB` (deprecated launch job submission)
- `GENERIC_WEBHOOK` (send HTTP webhook)
- `NOTIFICATION` (send Slack-like notification)
- `ARIA` (send prompt to ARIA service)
- `PUSH_NOTIFICATION` (future or internal use)

### 3.2 Action Classes

Subclassed actions represent the configuration for each action type, e.g.:

- `SendNotification`: sends Slack notification with title, message, severity.
- `SendWebhook`: sends generic webhook with configurable request payload.
- `DoNothing`: placeholder noop action.
- `SendPromptToAria`: sends a prompt text to ARIA integration.

### 3.3 Saved vs Input Actions

- **Saved Actions** represent responses fetched from the backend, containing expanded integration details.
- **Input Actions** encapsulate the minimal required parameters (usually IDs) needed when creating/updating automations.

Transformation functions convert input to saved types and vice versa transparently.

```mermaid
classDiagram
    class ActionType {
        <<enum>>
        +NO_OP
        +GENERIC_WEBHOOK
        +NOTIFICATION
        +ARIA
    }

    class SendNotification {
        +integration_id: str
        +title: str
        +message: str
        +severity: AlertSeverity
    }

    class SavedNotificationAction {
        +integration: SlackIntegrationStub
        +title: str
        +message: str
        +severity: AlertSeverity
    }

    SendNotification <|-- SavedNotificationAction

    class SendWebhook {
        +integration_id: str
        +request_payload: dict
    }

    class SavedWebhookAction {
        +integration: WebhookIntegrationStub
        +request_payload: dict
    }

    SendWebhook <|-- SavedWebhookAction
```

Sources:  
- `wandb/automations/actions.py:1-194`  
- `wandb/automations/_validators.py:110-160`  

---

## 4. Scopes

Scopes specify the entity (project, registry, team, organization) in which an automation operates.

- Scopes use a hierarchy of classes to represent different W&B entities: e.g., `ProjectScope`, `RegistryScope`, `TeamScope`, `EntityScope`, `ArtifactCollectionScope`, etc.
- The `parse_scope` function in validators converts SDK objects or GraphQL fragments to appropriate Scope subclasses.
- Scopes provide GraphQL-compatible representations of entities and their IDs, acting as filters or identifiers when creating automations.

```mermaid
classDiagram
    class _BaseScope {
        +id: str
        +name: str
    }

    class ProjectScope {
        +project_name: str
    }

    class RegistryScope {
        +registry_name: str
    }

    class TeamScope {
        +team_name: str
    }

    class OrgScope {
        +org_name: str
    }

    _BaseScope <|-- ProjectScope
    _BaseScope <|-- RegistryScope
    _BaseScope <|-- TeamScope
    _BaseScope <|-- OrgScope
```

Sources:  
- `wandb/automations/_validators.py:50-109`  
- `wandb/automations/scopes.py` (implied, not shown)  

---

## 5. Validators and Input Preparation

The automations module employs sophisticated validation and serialization logic to prepare data for GraphQL mutations.

- Validators handle type coercion (e.g., converting dict or object to JSON strings), case-insensitive enums, and scope parsing.
- The `prepare_to_create` function transforms automation inputs (event, action, scope, and metadata) into precise GraphQL mutation inputs, enforcing:

  - Allowed event and action types filtering.
  - Scope-to-GraphQL scope type and ID mapping.
  - Nesting filters and payloads using Pydantic serialization.
  
- Similarly, `prepare_to_update` creates input objects for mutation of existing automations.
- The JSON wrapping (`JsonEncoded`) mechanism ensures filters and payloads are suitably encoded when sent to the backend.

```mermaid
flowchart TD
    user_input[User Input: event, action, scope, metadata]
    validators["Validators\n(parse_scope, parse_input_action, etc.)"]
    prepare_func[prepare_to_create / prepare_to_update\n(GraphQL mutation input builder)]
    gql_input_model[GraphQL Input Model\n(NewAutomationInput)]
    gql_serialization[JSON Serialization\n(JsonEncoded wrapper)]
    
    user_input --> validators
    validators --> prepare_func
    prepare_func --> gql_input_model
    gql_input_model --> gql_serialization
```

Sources:  
- `wandb/automations/_validators.py:14-178`  
- `wandb/automations/automations.py` (implied for helper functions)  
- `tests/unit_tests/test_automations/test_automations.py:37-186`  

---

## 6. Generated GraphQL Models

To interact tightly with the backend GraphQL API, the automations module defines typed Pydantic models generated from GraphQL schema definitions.

- These models, located under the `_generated` module, include input models (`CreateGenericWebhookIntegration`, `NewAutomationInput`) and fragments (`ArtifactCollectionFragment`, `RegistryFragment`).
- The base classes `GQLBase`, `GQLInput`, and `GQLResult` from `wandb._pydantic.base` provide consistent serialization and deserialization behavior.
- These models enable both constructing valid GraphQL inputs and parsing GraphQL responses from the W&B backend.

Class Hierarchy in GraphQL Models:

```mermaid
classDiagram
    class GQLBase {
        <<abstract>>
        +model_dump()
        +model_validate()
    }

    class GQLInput {
        <<abstract>>
        +exclude_none serialization
    }

    class GQLResult {
        <<abstract>>
        +immutable response representation
    }

    GQLInput --|> GQLBase
    GQLResult --|> GQLBase

    class NewAutomationInput {
        +event: EventInput
        +action: ActionInput
        +scopeID: str
        +scopeType: str
    }

    NewAutomationInput --|> GQLInput
```

Sources:  
- `wandb/_pydantic/base.py:1-147`  
- `tests/unit_tests/test_automations/conftest.py:14-39` (use of generated hooks)  
- `tests/unit_tests/test_automations/conftest.py:35-38`  

---

## 7. Summary

The `automations` module in W&B is a complex subsystem that integrates event detection, scope specification, action execution, and backend synchronization. It leverages:

- **Event types and classes** to specify detailed trigger conditions with filters for metrics, runs, and artifacts.
- **Action types and classes** to define responses like notifications and webhooks.
- **Scopes** to limit where automations apply.
- **Validators and transformers** to prepare and validate data inputs.
- **Strong GraphQL-typed models** generated for API consistency.

This layered design, enforced through Pydantic's validation and aided by rich test fixtures and strategies, ensures robust, type-safe, and scalable automation workflows within the W&B platform.

---

## References to Key Files

- `wandb/automations/__init__.py:1-79` — Public API exports and module composition.  
- `wandb/automations/events.py:1-192` — Event types, filters, and validation.  
- `wandb/automations/actions.py:1-194` — Action types and input/saved types.  
- `wandb/automations/_validators.py:1-178` — Core validation and parsing utilities.  
- `wandb/_pydantic/base.py:1-147` — Foundation for GraphQL generated data models.  
- `tests/system_tests/test_automations/test_automations_api.py:1-204` — System test usage of automations.  
- `tests/unit_tests/test_automations/test_automations.py:1-186` — Unit tests covering input preparation and validation.

---

# Appendix: Mapping Natural Language to Code Entities

### Diagram 1 — From User Concepts to Code Entities (Events and Actions)

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        user_event["User Defines Event\n(e.g. Metric Threshold)"]
        user_action["User Defines Action\n(e.g. Send Webhook)"]
        user_scope["User selects Scope\n(e.g. Project, Registry)"]
    end

    subgraph "Code Entity Space"
        code_event_pkg["wandb.automations.events"]
        code_action_pkg["wandb.automations.actions"]
        code_scope_pkg["wandb.automations.scopes"]
        gql_input_mod["GraphQL Input Models\n(e.g. NewAutomationInput)"]
    end

    user_event --> |"Instance of"| code_event_pkg["Events\n(OnRunMetric, OnCreateArtifact, etc.)"]
    user_action --> |"Instance of"| code_action_pkg["Actions\n(SendWebhook, SendNotification, DoNothing)"]
    user_scope --> |"Instance of"| code_scope_pkg["Scopes\n(ProjectScope, RegistryScope, TeamScope)"]

    code_event_pkg --> gql_input_mod["Used in\ngql input objects"]
    code_action_pkg --> gql_input_mod
    code_scope_pkg --> gql_input_mod
```

### Diagram 2 — Automations API Lifecycle Relating to Code

```mermaid
flowchart TB
    User["User"]
    AutomationAPI["wandb.Api.create_automation()"]
    prepareFunc["prepare_to_create() in automations module"]
    GQLInput["NewAutomationInput (GraphQL Input Model)"]
    Backend["W&B Backend (GraphQL Server)"]
    SavedAuto["Saved Automation Object\n(Automation class)"]
    SDK["wandb.automations.Automation (In-memory object)"]

    User --> AutomationAPI
    AutomationAPI --> prepareFunc
    prepareFunc --> GQLInput
    GQLInput -->|GraphQL Mutation| Backend
    Backend --> SavedAuto
    SavedAuto --> SDK
```

---

This completes the detailed technical documentation of the W&B `automations` module as of version 7.4.

# End of 7.4 Automations page.

---

# Page: wandb leet TUI

# wandb leet TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/config.go](core/internal/leet/config.go)
- [core/internal/leet/config_test.go](core/internal/leet/config_test.go)
- [core/internal/leet/keybindings.go](core/internal/leet/keybindings.go)
- [core/internal/leet/model.go](core/internal/leet/model.go)
- [core/internal/leet/run.go](core/internal/leet/run.go)
- [core/internal/leet/run_update_test.go](core/internal/leet/run_update_test.go)
- [core/internal/leet/runfocus.go](core/internal/leet/runfocus.go)
- [core/internal/leet/runhandlers.go](core/internal/leet/runhandlers.go)
- [core/internal/leet/runhandlers_test.go](core/internal/leet/runhandlers_test.go)
- [core/internal/leet/runoverviewsidebar.go](core/internal/leet/runoverviewsidebar.go)
- [core/internal/leet/runoverviewsidebar_test.go](core/internal/leet/runoverviewsidebar_test.go)
- [core/internal/leet/runoverviewsidebarnav.go](core/internal/leet/runoverviewsidebarnav.go)
- [core/internal/leet/runoverviewsidebarnav_test.go](core/internal/leet/runoverviewsidebarnav_test.go)
- [core/internal/leet/testhelpers.go](core/internal/leet/testhelpers.go)
- [core/internal/leet/workspace.go](core/internal/leet/workspace.go)
- [core/internal/leet/workspace_keyhandling_test.go](core/internal/leet/workspace_keyhandling_test.go)
- [core/internal/leet/workspace_test.go](core/internal/leet/workspace_test.go)
- [core/internal/leet/workspacedirwatcher.go](core/internal/leet/workspacedirwatcher.go)
- [core/internal/leet/workspacehandlers.go](core/internal/leet/workspacehandlers.go)

</details>



The **wandb leet TUI** (Terminal User Interface) is a powerful terminal-based interface designed for interactively inspecting Weights & Biases (W&B) runs and their transaction logs. It acts as a developer-friendly tool to browse, analyze, and debug machine learning experiment data without leaving the terminal. This page provides a high-level overview of the key components and their roles in the leet TUI system, and points to detailed child pages that cover architecture and implementation specifics.

---

## Purpose and Scope

The leet TUI is built atop the Bubble Tea framework, providing terminal-based views that allow users to:

- Inspect multiple runs simultaneously in a workspace.
- Dive into single-run detailed views with charts, metrics, media, logs, and configuration sidebars.
- Analyze transaction logs via an inspector.
- Interact via robust keyboard and mouse controls, including filtering, navigation, and pane resizing.
- Manage persistent layouts, configuration, and live updates with heartbeat and file watchers.

It is designed for developers and power users who want a concise yet feature-rich means to explore their ML experiment data in environments without graphical interfaces.

For deep technical details, including UI models, keybindings, and data source integration, see the linked child pages:

- [Workspace and Run Views](#8.1)
- [Charts and Widgets](#8.2)
- [LEET CLI and Data Sources](#8.3)

---

## High-level Components

The leet TUI system centers around three primary models representing the main interaction modes:

- **Workspace View**: Multi-run overview showing a list of runs, selectable for detailed inspection. It provides sidebars with overviews and consoles, system metrics, and media panes.
- **Run View**: Single run detailed view rendering main metric grids, sidebars (left overview, right system metrics), media, and console logs.
- **Inspector View**: Raw transaction log viewer for advanced data inspection.

These are orchestrated by the top-level `Model`, switching modes based on user actions.

Each model implements the Bubble Tea `tea.Model` interface, handling terminal events and rendering.

### Central Data Structures and UI State

- **Workspace struct**: Represents the multi-run workspace, maintaining UI focus state (`focusMgr`), run selection, run overviews, metrics grids, system metrics, console logs, media panes, layout overrides, and file watchers. It supports concurrent preloading of run metadata for faster display and maintains persistent config state across sessions.

- **Run struct**: Holds detailed single-run state including data source, focus management, sidebars, metrics grid, media, console logs, read watchers, and heartbeat timers to detect live run updates or crashes.

- **RunOverviewSidebar struct**: Handles the presentation, filtering, pagination, navigation, and rendering of the run metadata in sidebar form, such as environment, config, and summary sections.

- **FocusManager and Focus**: Manage UI focus between panes and widgets to route key and mouse events effectively.

---

## Interaction and Navigation

The UI layers prioritize input handling for filter modes and grid configuration capture. Keybinding maps dispatch commands contextually per view mode and focused pane.

Mouse events are routed by screen region to corresponding handlers for resizing panes, focusing charts, or interacting with media.

Here is an overview of key interaction flows:

```mermaid
flowchart LR
    subgraph "Workspace View"
        WS_RunsList["Runs List (Paged)"]
        WS_Overview["Run Overview Sidebar"]
        WS_Metrics["MetricsGrid"]
        WS_SystemMetrics["System Metrics Grid"]
        WS_ConsoleLogs["Console Logs Pane"]
        WS_Media["Media Pane"]
    end

    subgraph "Run View"
        R_OverviewSidebar["Run Overview Sidebar (Left)"]
        R_MetricsGrid["Metrics Grid"]
        R_SystemMetrics["System Metrics (Right Sidebar)"]
        R_ConsoleLogs["Console Logs Pane"]
        R_MediaPane["Media Pane"]
    end

    Model["Top-level Model"]
    Inspector["Transaction Log Inspector"]

    Model -->|mode: workspace| WorkspaceView["Workspace Model"]
    Model -->|mode: run| RunView["Run Model"]
    Model -->|mode: inspect| Inspector

    WorkspaceView --> WS_RunsList
    WorkspaceView --> WS_Overview
    WorkspaceView --> WS_Metrics
    WorkspaceView --> WS_SystemMetrics
    WorkspaceView --> WS_ConsoleLogs
    WorkspaceView --> WS_Media

    RunView --> R_OverviewSidebar
    RunView --> R_MetricsGrid
    RunView --> R_SystemMetrics
    RunView --> R_ConsoleLogs
    RunView --> R_MediaPane
```

This layered architecture enables the TUI to provide both high-level multi-run management and single-run deep inspection seamlessly.

Sources:  
- `core/internal/leet/model.go:16-124`  
- `core/internal/leet/workspace.go:23-112`  
- `core/internal/leet/run.go:40-124`  
- `core/internal/leet/runoverviewsidebar.go:21-244`  
- `core/internal/leet/workspacehandlers.go:34-181`  
- `core/internal/leet/runhandlers.go:13-223`  

---

## Run and Workspace Relationship

The `Model` owns the workspace model persistently so background file watchers and heartbeat goroutines continue updating run states even while the user is focused on a single run (run view) or inspecting raw logs (inspector view).

When a run is selected, the model switches into run mode, instantiating a `Run` object that handles data loading and detailed rendering. The workspace continues its background updates keeping data fresh.

```mermaid
graph TD
    Model --> Workspace
    Model --> Run
    Model --> Inspector

    Workspace -- keeps live data & watch updates --> Runs List & Metrics
    Runs List -- user selects run --> Model: switches mode to run
    Run -- opened with RunParams --> Loads run data sources (leveldb/parquet)
```

This design keeps the workspace live and responsive for multiple active runs, while allowing in-depth single-run views without stopping background processing.

Sources:  
- `core/internal/leet/model.go:31-124`  
- `core/internal/leet/workspace.go:26-112`  
- `core/internal/leet/run.go:40-124`  

---

## Configuration and Layout Persistence

The UI supports persistent configuration stored in JSON, including:

- Visible panes (sidebars, media, logs)
- Grid layout sizes for metrics, system metrics, media panes
- Keyboard bindings and color schemes
- Pane resize proportions persisted between sessions

`ConfigManager` handles reading and applying these settings, while layout-related structs `paneDragger` and animated values (`AnimatedValue`) manage interactive resizing with smooth expansion and collapse animations.

Configuration values and their persistence influence UI construction at startup and during user interaction.

Sources:  
- `core/internal/leet/config.go:1-150`  
- `core/internal/leet/workspace.go:26-112` (fields: `config *ConfigManager`, `drag paneDragger`)  
- `core/internal/leet/run.go:44-124` (similar layout/persistence fields)  

---

## Data Sources and Run Loading

The TUI handles local and remote run data:

- **Local runs** are read from transaction log files (`.wandb` format) via LevelDB or Parquet history readers.
- **Remote runs** use Parquet history sources streamed from the W&B backend.
- Workspace dynamically scans the `wandb` directory for run subdirectories, polling periodically and updating the run list.
- Runs are asynchronously preloaded with overview metadata, respecting concurrency limits to avoid UI stalls.

Heartbeat managers drive periodic data refresh commands if files are idle, detecting run crashes or finishes and updating UI state accordingly.

Sources:  
- `core/internal/leet/workspacedirwatcher.go:1-239`  
- `core/internal/leet/run.go:19-226` (RunParams, Init methods)  
- `core/internal/leet/runhandlers.go:13-223`  

---

## Help and Extensibility

Keyboard bindings are organized per view and component with descriptive help texts and categorized logically (e.g., general, panes, navigation, charts, configuration).

Example key bindings include toggling panes, resetting layout, filtering metrics, and navigating charts—all routed through centralized maps for clarity and easy extension.

```mermaid
graph LR
    RunKeyBindings --> "Toggle Help (h / ?)"
    RunKeyBindings --> "Quit (q / ctrl+c)"
    RunKeyBindings --> "Toggle Metrics Grid (1)"
    RunKeyBindings --> "Toggle Left Sidebar ([)"
    RunKeyBindings --> "Toggle Right Sidebar (] / 2)"
    RunKeyBindings --> "Toggle Media Pane (3)"
    RunKeyBindings --> "Toggle Console Logs (4)"
    RunKeyBindings --> "Reset Layout (0)"
    RunKeyBindings --> Navigation["Navigation (w/s/a/d / arrows)"]
```

Sources:  
- `core/internal/leet/keybindings.go:7-221`

---

## Child Pages for Detailed Coverage

This overview glosses over many implementation specifics that are critical for contributors and advanced users. The following pages provide deep dives into each major subsystem:

### 8.1 Workspace and Run Views

Covers the UI model classes for workspace and single-run views, focus management strategies, sidebar panel composition, persistent configuration, and directory watching for run discovery.

For details, see [Workspace and Run Views](#8.1).

### 8.2 Charts and Widgets

Explains how line charts, metric grids, system metrics grids, and widgets are implemented and styled. Covers drag-resize handling and inspector views for detailed metric drilling.

For details, see [Charts and Widgets](#8.2).

### 8.3 LEET CLI and Data Sources

Documents the CLI entrypoint, integration with LevelDB and Parquet history sources, live store streaming, and inspector scan/dump commands for raw log analysis.

For details, see [LEET CLI and Data Sources](#8.3).

---

# Summary

The wandb leet TUI provides a feature-rich terminal client to explore W&B runs and logs with responsiveness, configurability, and extensibility as core goals. It leverages Bubble Tea UI patterns and Go concurrency to deliver multi-run and single-run interactive experiences, supplemented by filtering, searching, and layout persistence.

Its modular design, consisting of workspace, run, and inspector models, supported by comprehensive key input handling and data source abstraction, makes it a versatile tool for W&B power users.

For implementation specifics and usage examples, please refer to the child pages linked above.

---

# Code-to-System Mapping Diagrams

## Diagram 1: Mapping wandb leet TUI system components to core code entities

```mermaid
graph TD
    Model["Model (core/internal/leet/model.go)"]
    Workspace["Workspace (core/internal/leet/workspace.go)"]
    Run["Run (core/internal/leet/run.go)"]
    RunOverviewSidebar["RunOverviewSidebar (core/internal/leet/runoverviewsidebar.go)"]
    ConfigManager["ConfigManager (core/internal/leet/config.go)"]
    KeyBindings["KeyBindings (core/internal/leet/keybindings.go)"]
    DirWatcher["Directory Watcher (core/internal/leet/workspacedirwatcher.go)"]
    RunHandlers["RunHandlers (core/internal/leet/runhandlers.go)"]
    WorkspaceHandlers["WorkspaceHandlers (core/internal/leet/workspacehandlers.go)"]

    Model -->|owns / switches| Workspace
    Model -->|owns / switches| Run

    Workspace -->|UI state & logic| WorkspaceHandlers
    Run -->|UI state & logic| RunHandlers

    Workspace -->|uses| DirWatcher
    Workspace -->|uses| ConfigManager
    Run -->|uses| ConfigManager

    Workspace -->|manages focus with| KeyBindings
    Run -->|manages focus with| KeyBindings

    Run -->|contains| RunOverviewSidebar
```

## Diagram 2: Data Flow and UI Focus Management in Single Run View

```mermaid
flowchart LR
    subgraph Run View
        RunMetrics["MetricsGrid (core/internal/leet/run.go)"]
        RunOverview["RunOverviewSidebar (core/internal/leet/runoverviewsidebar.go)"]
        RightSidebar["RightSidebar (system metrics)"]
        MediaPane["MediaPane"]
        ConsoleLogsPane["ConsoleLogsPane"]
        FocusMgr["FocusManager"]
        KeyMap["KeyBindings (key map from core/internal/leet/keybindings.go)"]
    end

    RunDataSource["HistorySource (LevelDB / Parquet)"]

    RunDataSource -->|Feeds| RunMetrics
    RunDataSource -->|Feeds| MediaPane
    RunDataSource -->|Feeds| ConsoleLogsPane
    RunDataSource -->|Feeds| RunOverview

    FocusMgr -->|routes keys| KeyMap
    KeyMap -->|updates| RunMetrics
    KeyMap -->|updates| MediaPane
    KeyMap -->|updates| RunOverview
    KeyMap -->|updates| ConsoleLogsPane
```

---

Sources for diagrams:  
- `core/internal/leet/model.go:1-124`  
- `core/internal/leet/workspace.go:1-207`  
- `core/internal/leet/run.go:1-226`  
- `core/internal/leet/runoverviewsidebar.go:1-244`  
- `core/internal/leet/keybindings.go:1-221`  
- `core/internal/leet/workspacehandlers.go:1-181`  
- `core/internal/leet/runhandlers.go:1-223`  

---

---

# Page: Workspace and Run Views

# Workspace and Run Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/config.go](core/internal/leet/config.go)
- [core/internal/leet/config_test.go](core/internal/leet/config_test.go)
- [core/internal/leet/keybindings.go](core/internal/leet/keybindings.go)
- [core/internal/leet/model.go](core/internal/leet/model.go)
- [core/internal/leet/run.go](core/internal/leet/run.go)
- [core/internal/leet/run_update_test.go](core/internal/leet/run_update_test.go)
- [core/internal/leet/runfocus.go](core/internal/leet/runfocus.go)
- [core/internal/leet/runhandlers.go](core/internal/leet/runhandlers.go)
- [core/internal/leet/runhandlers_test.go](core/internal/leet/runhandlers_test.go)
- [core/internal/leet/runoverviewsidebar.go](core/internal/leet/runoverviewsidebar.go)
- [core/internal/leet/runoverviewsidebar_test.go](core/internal/leet/runoverviewsidebar_test.go)
- [core/internal/leet/runoverviewsidebarnav.go](core/internal/leet/runoverviewsidebarnav.go)
- [core/internal/leet/runoverviewsidebarnav_test.go](core/internal/leet/runoverviewsidebarnav_test.go)
- [core/internal/leet/testhelpers.go](core/internal/leet/testhelpers.go)
- [core/internal/leet/workspace.go](core/internal/leet/workspace.go)
- [core/internal/leet/workspace_keyhandling_test.go](core/internal/leet/workspace_keyhandling_test.go)
- [core/internal/leet/workspace_test.go](core/internal/leet/workspace_test.go)
- [core/internal/leet/workspacedirwatcher.go](core/internal/leet/workspacedirwatcher.go)
- [core/internal/leet/workspacehandlers.go](core/internal/leet/workspacehandlers.go)

</details>



This section documents the implementation details of the workspace and run views in the W&B LEET terminal UI. It focuses on the underlying models (`Workspace`, `Run`), their focus management strategies, sidebar components, configuration persistence, and how directory watching and run overview preloading are handled to keep the UI state in sync with `.wandb` run files.

---

## 1. Overview and Purpose

The LEET UI supports both a multi-run **workspace view** and a detailed **single-run view**, accessible via keyboard navigation:

- **Workspace View** (`Workspace`): Displays a list of runs in the current `wandbDir`, allowing multi-run selection, showing run metrics grids, system metrics, media previews, and console logs aggregated or per run. It manages live updates by watching directories and transaction log files.
  
- **Run View** (`Run`): Focused single run detail view showing in-depth time series metrics, sidebars with run overview / system metrics, media, and console log panes. Supports filtering, key/mouse input and live data streaming.

These views are Tea models implementing the Bubble Tea framework's `tea.Model` interface with `Init()`, `Update()`, and `View()` methods, enabling an interactive terminal application.

The `Model` type coordinates which view is currently active (`viewMode`), creates and initializes `Workspace` and `Run` models, and routes messages accordingly.

---

## 2. Workspace Model and Data Flow

### 2.1 Workspace Structure

`Workspace` (`core/internal/leet/workspace.go`) is the multi-run view model with state for:

- `wandbDir`: Path to the W&B directory containing run folders.
- `focusMgr`: Central focus coordinator managing keyboard/mouse focus across UI panes.
- `runs`: A `PagedList[KeyValuePair]` running sidebar showing available runs.
- `selectedRuns`: Map tracking currently selected runs.
- `pinnedRun`: Single pinned run key.
- `runOverview`: Map of run keys to `RunOverview` metadata.
- `runOverviewSidebar`: Sidebar UI component rendering run metadata.
- `metricsGrid`: Metrics grids aggregated across selected runs.
- `systemMetrics`, `systemMetricsPane`: System metrics UI grids and pane.
- `consoleLogs`, `consoleLogsPane`: Console logs per run.
- `media`, `mediaPane`: Media store and UI for run media.
- `runsByKey`: Map of run keys to `WorkspaceRun` structs managing run data sources and watchers.
- `heartbeatMgr`: Manages heartbeat timers for live run update polling.
- `filter`: Filter input for runs sidebar.
- `runsFilterIndex`: Metadata index for filtering runs.
- `dirState`: Persistent state for workspace runs selection and pinned status.

Other UI concerns include drag resizing, animation states for sidebars, and color schemes.

### 2.2 WorkspaceRun

`WorkspaceRun` represents per-run data in workspace view:

- `Key`: Run directory name.
- `Reader`: History source reading metrics/records for the run.
- `watcher`: Watches the run's transaction log file changes.
- `state`: Run state enum (running, finished, crashed, etc.).
- `lastUpdateAt`: Last time a new record was observed for staleness detection.

### 2.3 Directory Watching and Run Discovery

The `Workspace` watches `wandbDir` for changes periodically via polling (`pollWandbDirCmd`). It lists run directories named with prefix `"run-"` or `"offline-run-"` and orders them by embedded timestamp descending.

On each poll, a message `WorkspaceRunDirsMsg` containing discovered run keys is received. The `Workspace` compares run keys against its current list:

- Runs no longer present have their overview state dropped.
- New runs are enqueued for overview preloading.
- Runs remembered from last state are restored to selection.
- The latest run is auto-selected/pinned if new or if none selected.

A bounded concurrency preloader `runOverviewPreloader` coordinates loading run overview metadata from `.wandb` files concurrently, avoiding overload.

### 2.4 Run Overview Preloading

- New or missing run overview entries are enqueued in `overviewPreloader`.
- Concurrency limit defaults to 4.
- The `startRunOverviewPreloadsCmd` dequeues up to N run keys and launches background commands to preload overview data from each.

This ensures UI metadata is eventually consistent even if some runs' log files weren't readable at the first scan.

---

## 3. Run Model and Data Flow

The `Run` (`core/internal/leet/run.go`) model manages a focused single run view.

### 3.1 Run State and Components

Key fields include:

- `runParams`: Identifies the run, either local `.wandb` file path or remote parameters.
- `historySource`: Reads the data stream from the run's `.wandb` file; types include LevelDB or Parquet.
- `watcherMgr`: Watches the file for changes and heartbeats.
- `heartbeatMgr`: Manages timer-based polling for live runs.
- `metricsGrid`: Displays main run metrics charts.
- `runOverview`: Metadata about run config, environment, summary.
- `leftSidebar`: Sidebar showing `runOverview` data.
- `rightSidebar`: System metrics info pane.
- `consoleLogs` and `consoleLogsPane`: Run console logs.
- `mediaStore` and `mediaPane`: Media storage and viewer pane.
- Focus and drag state management for UI control.

### 3.2 Initialization and Update

- `Init()` sets up data source asynchronously depending on local or remote mode.
- `Update()` processes messages: new run data (`RunMsg`), history points (`HistoryMsg`), stats (`StatsMsg`), console logs, errors, completion, etc.
- Data handlers update metrics grid, media store, sidebars and trigger redraws.
- Run state transitions are synchronized globally with `setRunState()`.

### 3.3 Input and Focus Handling

`Run` uses an internal `focusMgr` managing focus targets such as overview sidebar, metrics grid, media pane, console logs, and system metrics. Keyboard and mouse handlers route input accordingly and update the focus.

---

## 4. Focus Management and Key Handling

Both `Workspace` and `Run` models use `FocusManager` as a single source of truth for pane focus state and navigation. This avoids conflicting keyboard input.

### 4.1 Workspace Key and Mouse Handling

- The workspace key handler (`handleKeyPressMsg`) prioritizes filter input modes for metrics, overview, console logs, and system metrics.
- It then dispatches focused pane navigation keys.
- Keyboard shortcuts toggle visibility of sidebars, panels, and reset layout.
- Mouse events first check for pane resizing interaction.
- Clicks inside sidebar regions clear chart focus.
- Mouse events are routed to metrics grid, system metrics, media pane.
- Focus is adjusted on mouse interactions to adopt target panes.

### 4.2 Run Key and Mouse Handling

`Run` shares a similar focus-aware input approach. It routes keys and mouse events:

- Left sidebar clicks clear focus from charts and right sidebar.
- Media pane supports mouse clicks to activate and focus.
- Right sidebar mouse events are routed when in that region.
- Keyboard bindings include shortcuts for toggling panes, filtering metrics, navigating lists/tables/grids, and resizing.

Key bindings for run and workspace are defined in `keybindings.go` with categories for general, panels, navigation, charts, overview, and configuration.

---

## 5. Sidebars and Pane Layout

### 5.1 RunOverviewSidebar

The sidebar (`core/internal/leet/runoverviewsidebar.go`) displays run metadata in distinct sections:

- Environment
- Config
- Summary

It manages:

- Sections as `PagedList[KeyValuePair]` with pagination.
- Filtering with text input and dynamic application.
- Animation state for expand/collapse.
- Mouse drag targets on section separators for resizing.
- Syncing data with `RunOverview` model.
- Left and right side placement styling.

### 5.2 Pane Layout and Resizing

Both `Run` and `Workspace` models maintain drag state for pane boundary resizing using a `paneDragger` controller.

- Layout proportions are persisted to config.
- Reset key (`0`) returns to defaults.
- Panes include the runs sidebar, overview sidebar, metrics grid, system metrics pane, media pane, console logs pane.
  
---

## 6. Configuration Persistence

`ConfigManager` manages application configuration loaded from and saved to a JSON config file (typically `wandb-leet.json`):

- Stores layout overrides for `RunLayout` and `WorkspaceLayout` for pane sizes.
- Stores grid dimensions and visibility preferences per view.
- Stores color scheme selections.
- Manages heartbeat intervals.
- Allows capturing temporary input for grid resizing.
- Configuration changes trigger UI updates and persistence.

Both `Workspace` and `Run` models use config values for initializing and persisting layout and color preferences.

---

## 7. Directory Watching and Run Selection Persistence

The `Workspace` periodically polls the `wandbDir` folder for runs:

- Filters folders named `"run-"` or `"offline-run-"`.
- Orders runs by embedded timestamp descending.
- Updates the run list sidebar and triggers overview preload.
- Manages restoring previously selected runs and pinned run on startup.
- Clears selection and pin on run initialization errors, e.g. unreadable run files.

---

## 8. Data Flow Summary Mermaid Diagram

```mermaid
flowchart TB
  subgraph WorkspaceView["Workspace View (core/internal/leet/workspace.go)"]
    W_Runs[Runs Sidebar: PagedList[KeyValuePair]]
    W_SelectedRuns[Selected Runs Map]
    W_RunOverview["map[string]*RunOverview"]
    W_RunOverviewSidebar[RunOverviewSidebar Sidebar]
    W_MetricsGrid[MetricsGrid]
    W_SystemMetrics[SystemMetricsGrid & Pane]
    W_Media[MediaStore & MediaPane]
    W_ConsoleLogs[RunConsoleLogs & ConsoleLogsPane]
    W_RunsByKey[map[string]*WorkspaceRun]
    W_Heartbeat[HeartbeatManager]
    W_DirWatch[wandbDir Polling / dirState Persistence]
  end
  
  subgraph RunView["Run View (core/internal/leet/run.go)"]
    R_RunOverview[RunOverview Model]
    R_LeftSidebar[RunOverviewSidebar Left Sidebar]
    R_RightSidebar[RightSidebar System Metrics]
    R_MetricsGrid[MetricsGrid]
    R_MediaStore[MediaStore]
    R_MediaPane[MediaPane]
    R_ConsoleLogs[RunConsoleLogs & ConsoleLogsPane]
    R_Heartbeat[HeartbeatManager]
    R_Watcher[WatcherManager]
  end
  
  subgraph FocusManagement["Focus & Input Management"]
    FM_FocusMgr[FocusManager]
    FM_KeyMap[Key Binding Map]
  end
  
  W_Runs -->|select runs| W_SelectedRuns
  W_SelectedRuns -->|load run data| W_RunOverview
  W_RunOverview --> W_RunOverviewSidebar
  W_SelectedRuns --> W_MetricsGrid
  W_SelectedRuns --> W_SystemMetrics
  W_SelectedRuns --> W_Media
  W_SelectedRuns --> W_ConsoleLogs
  W_SelectedRuns --> W_RunsByKey
  W_Heartbeat --> W_RunsByKey
  W_DirWatch --> W_Runs
  
  FM_FocusMgr -->|routes input| FM_KeyMap
  FM_FocusMgr -.-> WorkspaceView
  FM_FocusMgr -.-> RunView
  
  RunView --> R_RunOverview
  R_RunOverview --> R_LeftSidebar
  RunView --> R_RightSidebar
  RunView --> R_MetricsGrid
  RunView --> R_MediaStore
  R_MediaStore --> R_MediaPane
  RunView --> R_ConsoleLogs
  RunView --> R_Heartbeat
  RunView --> R_Watcher
```

---

## 9. Model Hierarchy and View Modes

At the top level, the LEET app model (`Model` in `core/internal/leet/model.go`) owns:

- The **Workspace** model instance, always kept alive to stream data in the background.
- An optional **Run** model instance for single-run view.
- An optional **Inspector** for raw record details.
- Shared **HelpModel** for help overlays.
- Config persistence.
- Mode switching logic (`viewModeWorkspace`, `viewModeRun`, `viewModeInspect`).

On startup, LEET may start either in workspace mode or single-run mode depending on CLI arguments and config. The `Model` initializes and routes messages to the active submodel(s) accordingly.

---

## 10. Summary

- **Workspace and Run models** are Bubble Tea models handling multi-run selection and single-run detail views.
- **FocusManager** governs per-pane input and navigation focus, enabling complex focus cycles and filter input.
- **Sidebar components** encapsulate run metadata display, filtering, pagination, and animated expansion.
- **ConfigManager** stores persistent preferences for layouts, grids, colors, and other settings.
- **Directory watching** with a polling loop detects new runs under `wandbDir`, queues overview preloading, and restores selection to last session state.
- **HeartbeatManager and WatcherManager** coordinate timely reading of run logs for live data streaming.

Together, these systems provide responsive and rich terminal UI views of runs, adhering to the LEET design principles.

---

# References

- `core/internal/leet/workspace.go:1-207` — `Workspace` struct and constructor, multi-run state model  
- `core/internal/leet/workspacehandlers.go:1-255` — Workspace input handling, key/mouse event routing  
- `core/internal/leet/run.go:1-226` — `Run` struct and constructor, single-run view model  
- `core/internal/leet/runhandlers.go:1-225` — Run input handling and record message processing  
- `core/internal/leet/model.go:1-218` — Top level `Model` managing active view modes and submodels  
- `core/internal/leet/keybindings.go:1-221` — Key binding declarations for Run model commands  
- `core/internal/leet/runoverviewsidebar.go:1-244` — Run overview sidebar UI component class  
- `core/internal/leet/workspacedirwatcher.go:1-239` — Directory polling, run discovery, overview preloading logic  
- `core/internal/leet/testhelpers.go:1-220` — Internal test helpers revealing focus state and layout widths

Sources:  
`core/internal/leet/workspace.go`, `core/internal/leet/workspacehandlers.go`, `core/internal/leet/run.go`, `core/internal/leet/runhandlers.go`, `core/internal/leet/model.go`, `core/internal/leet/keybindings.go`, `core/internal/leet/runoverviewsidebar.go`, `core/internal/leet/workspacedirwatcher.go`, `core/internal/leet/testhelpers.go`

---

# Page: Charts and Widgets

# 8.2 Charts and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/dragresize.go](core/internal/leet/dragresize.go)
- [core/internal/leet/dragresize_test.go](core/internal/leet/dragresize_test.go)
- [core/internal/leet/epochlinechart.go](core/internal/leet/epochlinechart.go)
- [core/internal/leet/epochlinechart_test.go](core/internal/leet/epochlinechart_test.go)
- [core/internal/leet/inspectorview.go](core/internal/leet/inspectorview.go)
- [core/internal/leet/messages.go](core/internal/leet/messages.go)
- [core/internal/leet/metricsgrid.go](core/internal/leet/metricsgrid.go)
- [core/internal/leet/metricsgrid_test.go](core/internal/leet/metricsgrid_test.go)
- [core/internal/leet/parquethistorysource.go](core/internal/leet/parquethistorysource.go)
- [core/internal/leet/rightsidebar.go](core/internal/leet/rightsidebar.go)
- [core/internal/leet/rightsidebar_test.go](core/internal/leet/rightsidebar_test.go)
- [core/internal/leet/styles.go](core/internal/leet/styles.go)
- [core/internal/leet/symon.go](core/internal/leet/symon.go)
- [core/internal/leet/systemmetricsgrid.go](core/internal/leet/systemmetricsgrid.go)
- [core/internal/leet/timeserieslinechart.go](core/internal/leet/timeserieslinechart.go)
- [core/internal/leet/timeserieslinechart_test.go](core/internal/leet/timeserieslinechart_test.go)

</details>



This page provides an in-depth technical explanation of the terminal user interface components related to charts and widgets in the W&B leet TUI. It covers the implementation of line charts used for metrics visualization, the main metrics grids, system metrics grids, stylistic aspects such as adaptive colors and styles, the drag-resize layout interaction, and the inspector views that enable interactive data inspection. These components are part of the `core/internal/leet` package and form the core visualization and interaction layer of wandb leet.

---

## 8.2.1 Line Charts: EpochLineChart and TimeSeriesLineChart

### EpochLineChart

The `EpochLineChart` is the foundational component for rendering line charts that display epoch or step-based training metrics. It supports multiple series plotted according to step/epoch values (X axis) versus metric values (Y axis). The chart supports linear or logarithmic scaling on the Y axis, zooming and panning, and flexible styles for plot elements. 

- **Data Storage:** 
  - Each `EpochLineChart` holds a map from series keys to `Series` objects. Each `Series` contains the arrays of X and Y values (floats), as well as precomputed min/max bounds for efficient rendering.
  - Series styles (color, line styles) are stored atomically to support concurrent rendering with style changes.
  
- **Rendering:** 
  - The chart uses the `linechart.Model` backend from the `ntcharts` library to handle coordinate transforms, axes, and drawing.
  - It supports background guide styles (`chartGuides`) such as off, dotted, or horizontal lines.
  - The drawing is cached and only updated on data or style changes to optimize performance.
  
- **Interaction:** 
  - Zooming handles mouse position and clamps zoom ranges, including anchoring zooms near the data tail (most recent steps).
  - It supports inspection mode with a crosshair and overlays to examine the exact values at a mouse cursor location.
  
- **Key Functions and Fields:**  
  - `AddData(name string, md MetricData)` to add batches of points.
  - `HandleZoom(direction string, mouseX int)` to process zoom input.
  - `SetChartGuides(g string)` to set guide style.
  - `StartInspection(mouseX int)`, `UpdateInspection(mouseX int)`, `EndInspection()` for interactive inspection.
  - Fields like `data map[string]*Series`, `order []string`, `yScale AxisScaleMode`, `dirty bool`.
  
- **AxisScaleMode:** Supports `AxisScaleLinear` and `AxisScaleLog` to toggle Y axis projection modes.

- **Series Color:** Series colors are deterministically assigned from a palette using a hash of the series name, ensuring stable colors across sessions.

Example mermaid association diagram linking the natural concept "Epoch Line Chart" to code entities:

```mermaid
graph TD
  "EpochLineChart"["EpochLineChart Struct"]
  "Series"["Series Struct"]
  "linechart.Model"["ntcharts linechart.Model"]
  "AddData"["EpochLineChart.AddData()"]
  "HandleZoom"["EpochLineChart.HandleZoom()"]

  "EpochLineChart" --> "Series"
  "EpochLineChart" --> "linechart.Model"
  "EpochLineChart" --> "AddData"
  "EpochLineChart" --> "HandleZoom"
```

### TimeSeriesLineChart

The `TimeSeriesLineChart` extends `EpochLineChart` to handle timestamp-based system metrics. It provides live tailing, automatically showing recent data within a configurable time window, and supports multiple series (e.g., multiple GPUs). Additional features:

- Maintains a `tailWindow` for the length of time to show trailing live data.
- Supports freezing or toggling between live tail and full history views.
- Uses a stable color provider anchored on a base color to keep series colors consistent.
- Supports zoom interaction, resizing with view adaptation.
- Custom formatting for X-axis labels based on timestamps.

Key methods and fields:
- `AddDataPoint(seriesName string, timestamp int64, value float64)`
- `SetTailWindow(window time.Duration)`
- `HandleZoom(direction string, mouseX int)`
- Fields: `seriesColors map[string]AdaptiveColor`, `tailWindow time.Duration`, `autoTrail bool`.

Sources: `core/internal/leet/epochlinechart.go:1-232()`, `core/internal/leet/timeserieslinechart.go:1-226()`

---

## 8.2.2 MetricsGrid: The Main Metrics Charts Grid

The `MetricsGrid` is a grid layout manager that organizes multiple `EpochLineChart` charts representing different logged metrics in a run. It handles creation, updating, pagination, filtering, and rendering of charts within the terminal pane.

- **Internal Structure:**
  - Holds all charts (`all`), an indexed map by title (`byTitle`), and filtered subsets for search functionality.
  - Maintains the current page view as a 2D slice of charts.
  - Mutex locks (`mu`) protect internal state for concurrent access.
  - Uses a `Focus` object to track which chart is focused by user input.
  
- **Color Modes:**
  - Supports two color modes for single-series charts: stable colors per series or per plot.
  - Color palettes are derived from the config and assigned to charts and series.
  
- **Methods:**
  - `ProcessHistory(msg HistoryMsg)` ingests a batch of metrics data, creating charts as needed.
  - `Navigate(delta int)` for pagination between pages.
  - `CalculateChartDimensions(windowWidth, windowHeight int)` computes the dimensions of each chart based on current viewport and grid config.
  - `View(dims GridDims)` returns the rendered grid string for display.
  - Supports toggling Y axis log scale on the focused chart via `toggleFocusedChartLogY()`.
  
- **Filtering and Pagination:**
  - The grid can filter metrics by name with a `Filter` object.
  - Pagination is based on configured rows and columns; charts are sorted alphabetically by title.
  
- **Focus and Interaction:**
  - Maintains focus on an individual chart for input-driven zoom, inspection, or toggling scale.
  - Focus is preserved across history updates where feasible.
  
Mermaid illustration linking "MetricsGrid" and its key components:

```mermaid
graph TD
  "MetricsGrid"["MetricsGrid Struct"]
  "EpochLineChart"["EpochLineChart Struct"]
  "Focus"["Focus Struct"]
  "ProcessHistory"["MetricsGrid.ProcessHistory()"]
  "Navigate"["MetricsGrid.Navigate()"]
  "CalculateChartDimensions"["MetricsGrid.CalculateChartDimensions()"]

  "MetricsGrid" --> "EpochLineChart"
  "MetricsGrid" --> "Focus"
  "MetricsGrid" --> "ProcessHistory"
  "MetricsGrid" --> "Navigate"
  "MetricsGrid" --> "CalculateChartDimensions"
```

Sources: `core/internal/leet/metricsgrid.go:1-221()`, `core/internal/leet/metricsgrid_test.go:1-221()`

---

## 8.2.3 SystemMetricsGrid: System Metrics Chart Grid

`SystemMetricsGrid` specializes the metrics grid for rendering system-level metrics such as CPU, GPU, memory, and network statistics. It manages charts that typically show time series data and supports filtering, pagination, and updating charts with live system stats.

- **Chart Type:**
  - Creates specialized system time-series charts using `TimeSeriesLineChart` or combined chart types such as "FrenchFriesChart" for percentage metrics.
  
- **Internal State:**
  - Maintains mapping from metric base keys to chart instances (`byBaseKey`), ordered and filtered lists.
  - Caches classification results to avoid repetitive regex performance costs.
  - Holds pagination and focus state to allow user interaction.
  - Assigns colors from system-specific palettes.
  
- **Functions:**
  - `AddDataPoint(metricName string, timestamp int64, value float64)` adds single stat points.
  - `ProcessStats(msg StatsMsg)` processes full stat records, batching chart updates.
  - `Navigate(delta int)` to page through metrics.
  - `effectiveGridSize()` and `calculateChartDimensions()` compute layout sizes.
  
- **Coloring Modes:**
  - Supports per-series or per-plot color modes, including anchored coloring schemes to keep multi-series colors consistent.
  
- **Interaction:**
  - Supports mouse clicks, zoom wheels, and inspection initiation on charts within the grid.

Mermaid diagram bridging SystemMetricsGrid to constituents:

```mermaid
graph TD
  "SystemMetricsGrid"["SystemMetricsGrid Struct"]
  "TimeSeriesLineChart"["TimeSeriesLineChart Struct"]
  "MetricDef"["MetricDef Struct"]
  "AddDataPoint"["SystemMetricsGrid.AddDataPoint()"]
  "ProcessStats"["SystemMetricsGrid.ProcessStats()"]

  "SystemMetricsGrid" --> "TimeSeriesLineChart"
  "SystemMetricsGrid" --> "MetricDef"
  "SystemMetricsGrid" --> "AddDataPoint"
  "SystemMetricsGrid" --> "ProcessStats"
```

Sources: `core/internal/leet/systemmetricsgrid.go:1-225()`

---

## 8.2.4 Styles and Adaptive Coloring

The `styles.go` module manages terminal UI styles and colors adapted to terminal background brightness. This module uses the `lipgloss` library and implements the following:

- **Dark/Light Background Detection:**
  - Tracks terminal background brightness state with an atomic boolean, updated on runtime messages (Bubble Tea `tea.BackgroundColorMsg`).
  
- **AdaptiveColor:**
  - Defines pairs of colors for light and dark terminal modes to ensure visibility.
  - Implements `color.Color` interface with runtime selection.
  
- **Global Style Epoch:**
  - Tracks an atomic style generation counter that increments on background or style changes for invalidating cached renders.
  
- **UI Constants:**
  - Defines sizing parameters such as padding, minimum chart dimensions, sidebar widths, and standard rune constants for drawing borders and lines.
  
- **Zebra Striping:**
  - Provides `oddRunStyle()` to alternate row background shading for clarity.

This module supports dynamic appearance adaptation for interactive widgets and charts.

Sources: `core/internal/leet/styles.go:1-217()`

---

## 8.2.5 Drag-Resize Interaction

The `dragresize.go` module implements mouse-driven interactive pane resizing within the terminal UI.

- **Overview:**
  - Mouse clicking exactly on sidebar borders or separator rows starts a drag operation.
  - Drag motions resize panes live; releasing the mouse persists proportions into configuration (`wandb-leet.json`).
  
- **Boundaries:**
  - Defined boundaries include left sidebar, right sidebar, stacked pane separators, and overview sections.
  
- **State Tracking:**
  - Uses an internal `layoutDrag` struct to record ongoing drag state, including which boundary is dragged and current override proportions.
  
- **Application:**
  - Dragged fractions are clamped against minimum legal widths/heights to avoid collapsing UI panes.
  - On release, the new layout is persisted and reported.
  
- **Usage:**
  - Shared by run and workspace views for consistent behavior.
  - Supports disabling drags when some UI modes are active (e.g., fullscreen media).
  
- **Key Methods:**
  - `handleMouse(msg tea.MouseMsg, layout Layout, t dragTargets) bool` processes mouse events.
  - `apply(x, y int, layout Layout, t dragTargets)` updates dimensions during drag.
  - `finish()` saves overrides and clears the drag state.

Sources: `core/internal/leet/dragresize.go:1-206()`

---

## 8.2.6 Inspector Views: Interactive Data Inspection

Interactive inspection allows users to hover or click on charts to examine exact metric values at specific data points with crosshair overlays and contextual tooltips.

- **EpochLineChart Interaction:**
  - Maintains `inspection` state with coordinates for the current mouse position.
  - Draws vertical and horizontal crosshairs over the plotted line(s).
  - Shows inspected values in a custom label format which can be overridden via `SetInspectionLabelFormatter`.
  
- **Mouse Event Handling:**
  - On mouse down and move, chart updates inspection cursor.
  - On mouse up or leave, inspection mode ends to hide overlays.

- **Synchronized Inspection:**
  - In multi-chart grids (metrics or system metrics), inspection can be synchronized between charts so that moving on one chart updates others.
  - This is mediated by the grid controllers, propagating inspection coordinates for consistent examination.

- **Rendering:**
  - The inspector view composes over the base chart view with augmented labels and crosshairs.
  
- **Focus:**
  - The grids track which chart is focused and route mouse and keyboard events accordingly.

Sources: `core/internal/leet/epochlinechart.go:156-229()`, `core/internal/leet/metricsgrid.go:22-75()`, `core/internal/leet/systemmetricsgrid.go:14-50()`, `core/internal/leet/rightsidebar.go:21-239()`

---

## Summary Mermaid Diagram of Charts and Widgets Architecture

This diagram summarizes the core relationships and data flow between the principal logical components and Go structs inside the charts/widgets subsystem:

```mermaid
graph TD
  subgraph ChartsAndWidgets
    direction TB
    EpochLineChart["EpochLineChart (core line chart)"]
    TimeSeriesLineChart["TimeSeriesLineChart (system metrics time series)"]
    MetricsGrid["MetricsGrid (main run metrics grid)"]
    SystemMetricsGrid["SystemMetricsGrid (system metrics grid)"]
    Styles["styles.go (adaptive colors & styles)"]
    DragResize["dragresize.go (pane drag-resize)"]
    Inspector["Inspector Views (interactive crosshairs)"]
  end

  %% Data sources and interactions
  MetricsGrid --> EpochLineChart
  SystemMetricsGrid --> TimeSeriesLineChart
  EpochLineChart --> Styles
  TimeSeriesLineChart --> Styles
  MetricsGrid --> Styles
  SystemMetricsGrid --> Styles

  %% Interaction/higher-level UI
  MetricsGrid --> Inspector
  SystemMetricsGrid --> Inspector
  DragResize --> MetricsGrid
  DragResize --> SystemMetricsGrid
  
  %% Code flow arrows labeled by representative methods
  MetricsGrid -->|Adds data| EpochLineChart : ProcessHistory()
  SystemMetricsGrid -->|Adds data| TimeSeriesLineChart : ProcessStats()
  EpochLineChart -->|User zoom/input| Inspector : StartInspection(), HandleZoom()
  
  DragResize -->|User drags pane| MetricsGrid : handleMouse()
  DragResize -->|User drags pane| SystemMetricsGrid : handleMouse()
```

---

# Conclusion

The charts and widgets subsystem of the wandb leet TUI provides rich, performant, and interactive visualization for machine learning metrics and system monitoring within a terminal. The central rendering is done by `EpochLineChart` and its time series derivative, which are orchestrated and paged through by grid managers (`MetricsGrid`, `SystemMetricsGrid`). The styling layer adapts appearance dynamically, while the drag-resize mechanism facilitates flexible layout adjustments. Interactive inspection improves data consumption by allowing users to interrogate metric details precisely. All these components integrate tightly with Bubble Tea's event-driven architecture and rely on advanced terminal graphics powered by lipgloss and ntcharts.

---

# Sources

- `core/internal/leet/epochlinechart.go:1-232()`
- `core/internal/leet/timeserieslinechart.go:1-226()`
- `core/internal/leet/metricsgrid.go:1-221()`
- `core/internal/leet/metricsgrid_test.go:1-221()`
- `core/internal/leet/systemmetricsgrid.go:1-225()`
- `core/internal/leet/styles.go:1-217()`
- `core/internal/leet/dragresize.go:1-206()`
- `core/internal/leet/rightsidebar.go:1-239()`
- `core/internal/leet/epochlinechart_test.go:1-210()`

---

# Page: LEET CLI and Data Sources

# 8.3 LEET CLI and Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/historysource.go](core/internal/leet/historysource.go)
- [core/internal/leet/inspectordump.go](core/internal/leet/inspectordump.go)
- [core/internal/leet/inspectorprint_test.go](core/internal/leet/inspectorprint_test.go)
- [core/internal/leet/inspectorscan.go](core/internal/leet/inspectorscan.go)
- [core/internal/leet/inspectorscan_test.go](core/internal/leet/inspectorscan_test.go)
- [core/internal/leet/inspectsummary.go](core/internal/leet/inspectsummary.go)
- [core/internal/leet/leveldbhistorysource.go](core/internal/leet/leveldbhistorysource.go)
- [core/internal/leet/leveldbhistorysource_test.go](core/internal/leet/leveldbhistorysource_test.go)
- [core/internal/leet/liveread_test.go](core/internal/leet/liveread_test.go)
- [core/internal/leet/livestore.go](core/internal/leet/livestore.go)
- [core/internal/leet/livestore_test.go](core/internal/leet/livestore_test.go)
- [core/internal/transactionlog/reader.go](core/internal/transactionlog/reader.go)
- [core/internal/transactionlog/transactionlog.go](core/internal/transactionlog/transactionlog.go)
- [core/internal/transactionlog/transactionlog_test.go](core/internal/transactionlog/transactionlog_test.go)
- [core/pkg/leveldb/record.go](core/pkg/leveldb/record.go)
- [core/pkg/leveldb/record_internal_test.go](core/pkg/leveldb/record_internal_test.go)
- [tests/unit_tests/test_cli_leet.py](tests/unit_tests/test_cli_leet.py)
- [wandb/cli/leet.py](wandb/cli/leet.py)

</details>



## Purpose and Scope

This page documents the `wandb leet` command-line interface (CLI) and the underlying data source implementations it uses for extracting and displaying W&B run history logs. LEET (Lightweight Experiment Exploration Tool) is a terminal UI for interactively inspecting Weights & Biases experiment runs through local `.wandb` transaction logs or remote runs. Key components include the LEET CLI entry points, two history sources reading either LevelDB-style `.wandb` files or Parquet exports, a live store abstraction to handle active log files, and the inspector subsystem for scanning and dumping transaction logs. This document covers their detailed implementation, data flow, and essential APIs.

---

## 1. wandb leet CLI Entry

The LEET CLI is implemented primarily in Python in `wandb/cli/leet.py`. It provides a `wandb leet` command group with multiple subcommands:

- **run** (default): Launches the full LEET terminal UI to browse W&B runs from local state files or remote URLs.
- **symon**: Launches a standalone system metrics monitor (local).
- **inspect**: Provides a cursor-based inspection of raw `.wandb` transaction log records, with options for printing summaries, JSON outputs, or live following appended logs.
- **config**: Allows editing LEET-specific configuration.

### Structure and Behavior

- The CLI uses `click` with a custom `DefaultCommandGroup` class to fallback to the `run` subcommand if no explicit subcommand is provided.
- The `run` command accepts an optional path argument, which can be:
  - A `.wandb` file path.
  - A run directory containing `.wandb` files.
  - A W&B run URL.
  When not specified, it defaults to the latest run directory or file.
- The commands support hidden profiling options (`--pprof`) for debugging performance.
- The CLI orchestrates launching the appropriate LEET components, either locally or by invoking the `wandb-core` Go binary as a subprocess.
- It performs run directory or `.wandb` file discovery, resolving the appropriate log file for inspection or UI display.
- Error handling is robust, e.g., gracefully handling the absence of `wandb-core` native binary with user-friendly messages.
- Telemetry and observability flags are passed properly to the core process invocation.

### Core CLI Flow Diagram

```mermaid
flowchart TD
    A["User runs `wandb leet [COMMAND] [ARGS]`"] --> B["CLI entrypoint in wandb/cli/leet.py"]
    B --> C{Is first arg a valid subcommand?}
    C -->|No| D["Insert default subcommand 'run'"]
    C -->|Yes| E["Use provided subcommand"]
    D & E --> F["Invoke respective subcommand handler in leet.py"]
    F --> G{"Subcommand?"}
    G -->|run| H["Resolve path to .wandb file or run URL"]
    G -->|inspect| I["Resolve path and launch log inspector"]
    G -->|symon| J["Launch system metrics monitor"]
    G -->|config| K["Launch editor for LEET config"]
    H --> L["Invoke wandb-core binary subprocess with args"]
    I --> L
    J & K --> M["Launch local UI components"]
```

Sources:  
`wandb/cli/leet.py:1-212`  
`tests/unit_tests/test_cli_leet.py:1-212`

---

## 2. History Sources for Reading Run Data

LEET consumes W&B run history via implementations of the `HistorySource` interface, defined in Go in `core/internal/leet/historysource.go`. This abstraction supports different backend storage formats:

- **LevelDBHistorySource**: Reads from local LevelDB-style `.wandb` transaction logs, supporting live updates and reconstructions of run metrics.
- **ParquetHistorySource**: Reads from Parquet export files downloaded from the W&B backend (not documented here in detail).

### `HistorySource` Interface

```go
type HistorySource interface {
	// Read reads chunks of records up to chunkSize or maxTimePerChunk.
	Read(chunkSize int, maxTimePerChunk time.Duration) (tea.Msg, error)
	// Close cleans up resources.
	Close()
}
```

A helper `ReadRecords` function wraps calls to `Read` into Bubble Tea commands.

### LevelDBHistorySource

This is the primary local store adapter reading `.wandb` files in LevelDB log format. It wraps a `LiveStore` instance that handles the underlying streaming read over active logs.

#### Implementation Highlights

- It reads protobuf `Record` messages from the file, handling various W&B record types (e.g., Run, History, Summary, Exit).
- Special handling for exit records to detect run completion and emit a terminal `FileCompleteMsg`.
- History records are accumulated per metric via a `runmetric.MetricHandler` to resolve custom x-axes.
- Supports chunked reading limited by count or time for UI responsiveness.
- Thread-safe read operations guarded by mutex.
- Supports closing of underlying live store.

#### Data Flow

```mermaid
flowchart TD
    A[LevelDBHistorySource.Read()] -->|Lock| B[LiveStore.Read()]
    B --> C[Get next protobuf Record from LevelDB transaction log]
    C --> D{Record type?}
    D -->|Exit| E[Mark run as exited, record exit code]
    D -->|History| F[Accumulate history with MetricHandler]
    D -->|Run, Summary, Metric, Stats, Environment, Output| G[Convert record to tea.Msg subtype]
    G --> H[Collect messages]
    E --> H
    F --> H
    H --> I[Return ChunkedBatchMsg with messages + HasMore flag]
```

Sources:  
`core/internal/leet/historysource.go:1-111`  
`core/internal/leet/leveldbhistorysource.go:21-215`  

---

## 3. LiveStore Abstraction

The `LiveStore` is a core entity underlying LevelDBHistorySource and the transaction log inspector. It provides streaming read access on a `.wandb` transaction log file, which may be actively written to by a running W&B process.

### Characteristics

- Wraps the `transactionlog.Reader` which reads the LevelDB-style record format.
- Supports sequential reading (`Read()`) returning protobuf `Record` objects.
- Supports re-reading and random access with `ReadAt(offset int64)`.
- Handles skipping corrupted data gracefully, recovering from read errors.
- Supports clean close.
- Exposed both as a scanning reader (sequential) and detail reader (random-access) in inspector scans.

Sources:  
`core/internal/leet/livestore.go` (not fully shown, but implied)  
`core/internal/transactionlog/reader.go:21-203`

---

## 4. Transaction Log Format and Reader

W&B transaction logs stored in `.wandb` files use a LevelDB-style record format with custom W&B headers.

### Transaction Log Format

- File is composed of 32KiB blocks.
- Each block contains multiple chunks; chunks cannot cross block boundaries.
- Records may span multiple chunks (first, middle, last chunk types).
- W&B adds a 7-byte custom header at the start of the file (`:W&B` magic + version).
- Each chunk includes a CRC checksum to detect corruption.
- Format supports error recovery by scanning to the next valid chunk.

### Record Reader

- Implemented in `core/internal/transactionlog/reader.go`.
- Reads protobuf-encoded `Record` messages sequentially.
- Handles header verification on first read.
- Supports seek to specific record offsets.
- Includes a buffer pool to reuse allocations between reads.
- Detects and skips corrupted data chunks, logging warnings.
- Allows resetting last read position for re-reads on error.
- Exposes methods:
  - `Read() (*spb.Record, error)`
  - `SeekRecord(offset int64) error`
  - `NextRecordOffset() int64`
  - `Close()`

### Diagram: Transaction Log Reading Pipeline

```mermaid
flowchart TD
    Subgraph[".wandb file on disk"]
    FileData["Raw disk bytes with W&B/LevelDB format"]
    end
    Reader["transactionlog.Reader"]
    LiveStore["LiveStore (wrapper)"]
    LevelDBSource["LevelDBHistorySource"]
    UIConsumer["LEET Terminal UI / Inspector"]

    FileData --> Reader
    Reader --> LiveStore
    LiveStore --> LevelDBSource
    LevelDBSource --> UIConsumer
```

Sources:  
`core/internal/transactionlog/reader.go:1-203`  
`core/pkg/leveldb/record.go:1-210`  

---

## 5. Inspector Scan and Dump

LEET provides a rich inspector mode to browse raw `.wandb` transaction logs record-by-record. This facility offers scanning for indexed viewing as well as dumping raw protobuf records in human-readable prototext or JSON formats.

### Inspector Scan

- Implemented in `core/internal/leet/inspectorscan.go`.
- Uses two parallel LiveStore instances:
  - **Scan:** Sequentially scans new records to incrementally index and summarize the log.
  - **Detail:** Supports random-access to re-read any record by offset for detailed view.
- Records are summarized with a short description (e.g., "step 5" for a history record).
- Tracks EOF, corruption count, and captures run exit records.
- Scanning batches records, respecting time and chunk size limits for interactive responsiveness.

### Inspector Dump

- Implemented in `core/internal/leet/inspectordump.go`.
- Dumps all records in a `.wandb` file sequentially to stdout:
  - By default, outputs annotated prototext with record type comments.
  - Optionally outputs one JSON object per record, with decoded fields.
- Supports a `--follow` mode to watch for appended data and stream new records live.
- Handles corrupted regions by printing warnings and skipping.
- Resolves run files intelligently if run path is omitted.

### Inspector Scan Data Flow

```mermaid
flowchart TD
    A[InitializeInspector(runFile)] --> B[Open LiveStore: scan]
    A --> C[Open LiveStore: detail]
    D[ReadInspectorBatch(scan, startNum)]
    D -->|ReadWithOffset()| E[Get Record + Offset]
    E --> F[Summarize record type & summary]
    F --> G[Append to batch entries]
    G --> H{End batch criteria?}
    H -->|No| D
    H -->|Yes| I[Return InspectorBatchMsg]
    I --> J[Update UI listing]
```

### Inspector Dump Data Flow

```mermaid
flowchart TD
    A[DumpRecords(runFile)] --> B[Resolve run file path]
    B --> C[Open transactionlog.Reader]
    C --> D[Loop: Read next record]
    D --> E{EOF or Follow?}
    E -->|EOF and not follow| F[Exit]
    E -->|Follow enabled| G[Sleep and retry]
    D --> H[Format record text or JSON]
    H --> I[Write to stdout]
    I --> D
```

Sources:  
`core/internal/leet/inspectorscan.go:1-226`  
`core/internal/leet/inspectordump.go:1-225`  

---

## 6. Summary Table of Key Components

| Component                   | Location                         | Role/Description                                             |
|-----------------------------|---------------------------------|-------------------------------------------------------------|
| LEET CLI Entry               | `wandb/cli/leet.py`              | CLI commands, argument parsing, launching wandb-core subprocesses |
| HistorySource interface      | `core/internal/leet/historysource.go` | Interface for run history data sources                       |
| LevelDBHistorySource         | `core/internal/leet/leveldbhistorysource.go` | Reads from LevelDB `.wandb` transaction logs, accumulates metrics |
| LiveStore                   | `core/internal/leet/livestore.go`| Abstraction around transaction log reader supporting live read and random access |
| TransactionLog.Reader        | `core/internal/transactionlog/reader.go` | Reads protobuf records from LevelDB log file with corruption recovery |
| transactionlog.ReadWriter   | `core/internal/transactionlog`   | Low-level interfaces for reading/writing `.wandb` files     |
| Inspector Scan              | `core/internal/leet/inspectorscan.go` | Scans `.wandb` log sequentially, provides summary records   |
| Inspector Dump              | `core/internal/leet/inspectordump.go` | Dumps raw `.wandb` records in prototext or JSON, supports live follow |

---

## Summary

The `wandb leet` CLI and its associated Go internal packages provide a powerful terminal UI and inspection framework for interactive exploration of W&B experiment logs. The foundational data source is the LevelDB-style `.wandb` transaction log, read through a performant and resilient `LiveStore` abstraction. The system supports incremental scanning, random-access reading, and live updates on actively running experiments. The inspector tools complement the UI with raw record browsing and log dumping capabilities, essential for debugging or audit tasks. The design cleanly separates CLI argument parsing and subprocess launching in Python from the core log reading implementations in Go, using protobuf communications and file-based data for flexible multi-language support.

---

# Diagrams Bridging Natural Language to Code Entities

### Diagram 1: LEET CLI to Go Backend Process Invocation

```mermaid
flowchart TD
    User["User runs `wandb leet [args]`"] --> PythonCLI["Python CLI (wandb/cli/leet.py)"]
    PythonCLI -->|Invoke subprocess| wandbCore["wandb-core binary (Go)"]
    wandbCore -->|Runs| goLeet["core/internal/leet package"]
    PythonCLI -->|Telemetry & config| wandbSetup["wandb.sdk.wandb_setup.singleton()"]
    PythonCLI -->|Launch command| launchFn["leet.run() -> launch()"]
```

### Diagram 2: Internal Reading Pipeline for LevelDB History

```mermaid
flowchart TD
    ".wandb file disk" --> transactionlogReader["transactionlog.Reader (transactionlog/reader.go)"]
    transactionlogReader --> liveStore["LiveStore (core/internal/leet/livestore.go)"]
    liveStore --> leveldbHistorySource["LevelDBHistorySource (core/internal/leet/leveldbhistorysource.go)"]
    leveldbHistorySource --> leetUI["LEET UI (TUI bubbletea models)"]
```

---

## Sources

- `wandb/cli/leet.py:1-212`  
- `tests/unit_tests/test_cli_leet.py:1-212`  
- `core/internal/leet/historysource.go:1-111`  
- `core/internal/leet/leveldbhistorysource.go:21-215`  
- `core/internal/transactionlog/reader.go:1-203`  
- `core/pkg/leveldb/record.go:1-210`  
- `core/internal/leet/inspectorscan.go:1-226`  
- `core/internal/leet/inspectordump.go:1-225`

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-pr-title.yml](.github/workflows/check-pr-title.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [noxfile.py](noxfile.py)
- [package_readme.md](package_readme.md)
- [pyproject.toml](pyproject.toml)
- [tests/system_tests/test_notebooks/test_jupyter_server/conftest.py](tests/system_tests/test_notebooks/test_jupyter_server/conftest.py)

</details>



This page provides a high-level overview of the development workflow, continuous integration and deployment (CI/CD) pipeline, testing infrastructure, and code generation strategies in the Weights & Biases (`wandb`) codebase. It serves as a parent page with links to more detailed child pages covering each sub-topic.

---

## Development Workflow

Development contributions to the `wandb` codebase follow a conventional and structured process to ensure code quality and maintain the stability of the project:

- Developers work on feature branches branching off `main`.
- Commit messages must conform to the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification to classify changes clearly (e.g., `feat`, `fix`, `refactor`).
- Code formatting and linting are enforced automatically via pre-commit hooks, which run checks and regenerations such as:
  - Python linting and formatting (via Ruff).
  - Go and Rust code style checks with corresponding tooling.
  - Regeneration of protobuf and GraphQL code.
- Development environments are set up with Python (3.10+), Go (1.22+), and Rust toolchains to handle language-specific components and native binaries.
- Changes are pushed as pull requests on GitHub where automated checks validate correctness before merging.

This workflow promotes high-quality, well-tested, and maintainable contributions.

Sources: [CONTRIBUTING.md:1-151](), [.pre-commit-config.yaml:1-126]()

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Branch["Create Feature Branch"]
    Branch --> Code["Implement Code Changes"]
    Code --> Hooks["Run Pre-commit Hooks"]
    Hooks --> Tests["Run Tests"]
    Tests --> PR["Submit Pull Request"]
    PR --> Review["Code Review"]
    Review --> Feedback["Address Feedback"]
    Feedback --> Merge["Merge to main"]
```

---

## CI/CD Pipeline

The `wandb` repository employs GitHub Actions workflows to automate the following:

- SDK release builds targeting multiplatform wheels and source distributions.
- Building and publishing launch agent binaries.
- Running pre-commit hooks on push and pull requests.
- Static code analysis with CodeQL.
- Requirement files regeneration for pinned dependencies.

Releases involve an orchestrated pipeline that triggers builds for different Python versions and target platforms, uploads artifacts to PyPI/TestPyPI, then runs verification tests to ensure correctness. Post-release workflows create development branches for continued iteration.

For detailed workings of these workflows, see the child page:
- [CI/CD Pipeline](#9.1) — GitHub Actions orchestration for builds, releases, and code verification.

Sources: [pyproject.toml:1-221](), [.github/workflows/check-pr-title.yml:1-45](), [.github/workflows/release-sdk.yml:1-559]()

---

## Testing Infrastructure

Testing is a critical part of the `wandb` development lifecycle:

- Python tests are run with `pytest` using configuration defined in `pyproject.toml`.
- The project uses Nox to orchestrate multi-version Python testing sessions, managing isolated environments for reproducibility.
- Tests are categorized as unit, system, and functional tests, organized under `tests/`.
- Fixtures and test helpers provide sandboxed backend spies and mocks for reproducible test environments.
- Go components are tested via `go test`, and Rust components use `cargo test`.
- Coverage data from Python and Go tests is collected and reports are combined.

The testing framework is designed for parallel test execution, per-test timeouts, and CI compatibility.

For comprehensive details, see:
- [Testing Infrastructure](#9.2) — Usage of pytest, Nox sessions, and test organization.

Sources: [noxfile.py:1-201](), [pyproject.toml:122-153]()

---

## Code Generation

The codebase extensively relies on automatic code generation for core internal APIs:

- Protocol Buffers define the core IPC and API message schemas, generating Python, Go, and Rust bindings.
- GraphQL schema code is regenerated using custom tooling for Python and Go clients.
- Multi-version support is maintained by generating versioned bindings, easing backward compatibility.
- Regenerations are triggered both manually during development and automatically as part of pre-commit hooks and CI steps.

The code generation system ensures message compatibility across language components and streamlines schema updates.

Refer to:
- [Code Generation](#9.3) — Protocol Buffer and GraphQL codegen workflows and tooling.

Sources: [.pre-commit-config.yaml:60-125](), [noxfile.py:20-32]()

---

## Build System and Packaging

Building the `wandb` Python package integrates several components:

- Hatch is the primary build backend (`hatchling`), coordinating builds and versioning.
- The `hatch_build.py` and `core/hatch.py` scripts orchestrate native builds, including compiling the Go-based `wandb-core` service and Rust binaries (e.g., GPU metrics and parquet wrapper).
- Build environments support flags for race detection, coverage instrumentation, and universal wheels.
- Python wheels are structured with binary extensions, vendored dependencies, and compiled binaries.
- Requirements files are pinned per Python version and platform to ensure consistent dependency resolution.

For complete information, see:
- [Build System and Packaging](#9.4) — Build orchestration, Cargo builds, and packaging layout.

Sources: [pyproject.toml:1-221](), [hatch_build.py:1-246](), [core/hatch.py:1-107]()

---

## Performance Benchmarking

The codebase includes specialized tools to measure runtime performance and load testing:

- `tools/perf` and `tools/bench` provide harnesses to benchmark API throughput and experiment logging speed.
- These utilities enable reproducible performance regression testing and system profiling.
- Metrics gathered help guide optimizations and verify operational SLAs for logging.

For details, see:
- [Performance Benchmarking](#9.5) — Benchmarking tools and workflows.

---

## Bridging Natural Language Concepts to Code Entities

To clarify the development and internal structure, the diagrams below map prominent natural language components and features in the W&B ecosystem to their corresponding code artifacts in the repository.

### Development Workflow Key Entities

```mermaid
graph TD
    Repo["GitHub Repository\n(wandb/wandb)"]
    Branch["Git Branch\n(feature/<desc>)"]
    Commits["Git Commits\n(conventional commits)"]
    PreCommit["Pre-commit Hooks\n(.pre-commit-config.yaml)"]
    CI["CI Workflows\n(GitHub Actions)"]
    PR["Pull Request\n(GitHub)"]
    Review["Code Review\n(GitHub)"]
    Merge["Main Branch\nPost-Merge"]
    Nox["Nox Sessions\n(noxfile.py)"]
    Pytest["Pytest Tests\n(tests/)"]

    Repo --> Branch
    Branch --> Commits
    Commits --> PreCommit
    PreCommit --> CI
    CI --> PR
    PR --> Review
    Review --> Merge
    Merge --> Nox
    Nox --> Pytest
```

### Language and Build Tool Chain

```mermaid
graph LR
    PythonSDK["Python SDK\n(wandb/)"]
    GoCore["wandb-core Service\n(core/cmd/wandb-core)"]
    RustBins["Rust Components\n(gpu_stats/, parquet-rust-wrapper/)"]
    ProtobufDefs["Protocol Buffers\n(api/proto/*.proto)"]
    GraphQLSchema["GraphQL Schema\n(api/graphql/*.graphql)"]
    CodeGen["Code Generation\n(protobuf & GraphQL tooling)"]
    HatchBuild["Build Scripts\n(hatch_build.py, core/hatch.py)"]
    Noxfile["Test Orchestration\n(noxfile.py)"]
    CIWorkflows["CI/CD Workflows\n(.github/workflows/)"]

    PythonSDK --> ProtobufDefs
    GoCore --> ProtobufDefs
    RustBins --> ProtobufDefs
    ProtobufDefs --> CodeGen
    GraphQLSchema --> CodeGen
    CodeGen --> PythonSDK
    CodeGen --> GoCore
    CodeGen --> RustBins
    HatchBuild --> PythonSDK
    HatchBuild --> GoCore
    HatchBuild --> RustBins
    Noxfile --> PythonSDK
    CIWorkflows --> Noxfile
    CIWorkflows --> HatchBuild
```

These depictions assist developers in visualizing how core components relate and where to locate code for specific functionalities.

---

For deeper, granular information about each area, please explore the dedicated child pages:

- [CI/CD Pipeline](#9.1)  
- [Testing Infrastructure](#9.2)  
- [Code Generation](#9.3)  
- [Build System and Packaging](#9.4)  
- [Performance Benchmarking](#9.5)  

---

# Summary

The development and testing process for `wandb` is a mature, multi-language workflow encompassing Python, Go, and Rust components. It is supported by robust CI/CD automation, comprehensive testing infrastructure, and automated code generation for internal APIs. Adhering to the defined conventions and toolings ensures high code quality, compatibility, and ease of contribution.

---

# Sources

- `CONTRIBUTING.md:1-151`  
- `.pre-commit-config.yaml:1-140`  
- `pyproject.toml:1-221`  
- `noxfile.py:1-201`  
- `.github/workflows/check-pr-title.yml:1-47`  
- `.github/workflows/release-sdk.yml:1-559`  
- `hatch_build.py:1-246`  
- `core/hatch.py:1-107`

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/build-wheel/action.yml](.github/actions/build-wheel/action.yml)
- [.github/actions/run-tests/action.yml](.github/actions/run-tests/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/summarize_test_results.py](.github/scripts/summarize_test_results.py)
- [.github/workflows/ban-graphql-introspection.yml](.github/workflows/ban-graphql-introspection.yml)
- [.github/workflows/build-launch-agent.yml](.github/workflows/build-launch-agent.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/regenerate-requirements.yml](.github/workflows/regenerate-requirements.yml)
- [.github/workflows/release-launch-agent.yml](.github/workflows/release-launch-agent.yml)
- [.github/workflows/release-sdk.yml](.github/workflows/release-sdk.yml)
- [.github/workflows/sdk-ci.yml](.github/workflows/sdk-ci.yml)
- [.github/workflows/sdk-unit-tests.yml](.github/workflows/sdk-unit-tests.yml)
- [core/api/graphql/mutation_enqueue_sweep_run.graphql](core/api/graphql/mutation_enqueue_sweep_run.graphql)
- [core/api/graphql/mutation_upsert_sweep_state.graphql](core/api/graphql/mutation_upsert_sweep_state.graphql)
- [core/api/graphql/query_sweep.graphql](core/api/graphql/query_sweep.graphql)
- [core/internal/gql/gql_gen.go](core/internal/gql/gql_gen.go)
- [core/internal/leet/tui_test.go](core/internal/leet/tui_test.go)
- [core/internal/sweeps/scheduler/errors.go](core/internal/sweeps/scheduler/errors.go)
- [core/internal/watcher/watcher.go](core/internal/watcher/watcher.go)
- [core/internal/watcher/watcher_test.go](core/internal/watcher/watcher_test.go)
- [requirements/constraints.txt](requirements/constraints.txt)
- [requirements/generate.sh](requirements/generate.sh)
- [tests/unit_tests/test_launch/test_builder/test_build.py](tests/unit_tests/test_launch/test_builder/test_build.py)
- [tests/unit_tests/test_launch/test_cli/test_job_create.py](tests/unit_tests/test_launch/test_cli/test_job_create.py)
- [tests/unit_tests/test_launch/test_project/test_project.py](tests/unit_tests/test_launch/test_project/test_project.py)
- [tools/launch_release/build/Dockerfile](tools/launch_release/build/Dockerfile)
- [tools/launch_release/release/Dockerfile](tools/launch_release/release/Dockerfile)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipelines implemented in the Weights & Biases (wandb) repository using GitHub Actions workflows. It covers automation around SDK releases, building the launch agent, code quality checks (pre-commit, CodeQL), and Python requirements regeneration.

---

## Overview

The wandb CI/CD pipeline automates key tasks to maintain high-quality releases and developer workflows:

- **SDK Release**: Building, testing, publishing of Python SDK packages for multiple platforms.
- **Launch Agent Builds**: Building and publishing container images for the wandb launch agent across architectures.
- **Code Quality**: Running pre-commit hooks and static CodeQL analysis.
- **Requirement Regeneration**: Automatically regenerating pinned Python requirement files weekly or on demand.

Each of these workflows is a separate GitHub Actions YAML file configured for relevant triggers and job steps. This modular design enables independent execution, clear audit trails, and streamlined automation.

---

## 1. SDK Release Workflow: `.github/workflows/release-sdk.yml`

This is the primary workflow for building, testing, and releasing the wandb Python SDK packages.

### Trigger

- Manual trigger via `workflow_dispatch` event.
- Requires inputs:
  - `version`: The version string for the release.
  - `mode`: One of `test-release`, `pre-release`, or `release`:
    - `test-release`: Publish only to TestPyPI to verify.
    - `pre-release`: Publish to PyPI/TestPyPI with no notes.
    - `release`: Full release with notes, PR creation, and Slack notification.

### Environment

- Pinned Rust toolchain (`RUST_TOOLCHAIN`) ensures reproducible artifacts.
- Python 3.10 set up for build steps.

### Jobs

The workflow consists of multiple jobs that run sequentially or in parallel:

#### Prepare Release (Lines 31-77)

- Check out code.
- Set up Python environment.
- Configure Git git user and token.
- Install version bump and `uv` CLI tools.
- Create and switch to release branch `release-${version}`.
- Bump package patch version using `bump2version`.
- Update `CHANGELOG.md` if in `release` mode via `tools/changelog.py`.
- Run trimming lint fixes via `prek` and commit & push changes.

#### Build Linux Wheels (Lines 78-141)

- Runs on multiple Linux runners (Ubuntu, ARM).
- Matrix of architectures (`x86_64`, `aarch64`) and libc variants (`manylinux`, `musllinux`).
- Uses `pypa/cibuildwheel` to build platform-specific, ABI-compliant wheels.
- Rust and Go toolchains are installed dynamically matching repository versions.
- Wheels are uploaded as artifacts.

#### Build Platform Wheels (Lines 142-181+)

- Platform matrix includes Windows, macOS (x86_64 and arm64).
- Windows runs on Windows Server 2022 and Windows 11 ARM runners.
- MacOS uses a large runner for builds.
- Builds use `actions/setup-go` for Go, sets up Rust with pinned version.
- Uses `cibuildwheel` for wheel building with appropriate build selectors.
- Artifacts are uploaded.

#### Additional Builds (not fully shown)

- The workflow builds a universal wheel (`WANDB_BUILD_UNIVERSAL` flag) without native binaries.
- Source distributions are built through Hatch to include source code.
- Packaging includes the `wandb-core` Go binary and Rust components like `gpu_stats`.

### Publishing and Verification

- Packages are published to TestPyPI first.
- Smoke tests run on Ubuntu, Windows, macOS to verify install and basic functionality.
- Upon success and if not a dry run, packages are published to PyPI.
- Next development branch is created with bumped dev version.
- Changelog and release notes are published.
- Slack and PR notifications are sent.

### Dataflow in SDK Release Pipeline

```mermaid
flowchart TD
  manual_trigger["Manual Trigger\n(GitHub workflow_dispatch)"]
  prepare_release["Prepare Release\n(version bump, changelog, commit)"]
  build_linux["Build Linux Wheels\n(cibuildwheel on matrix)"]
  build_platform["Build macOS/Windows Wheels\n(cibuildwheel on matrix)"]
  build_universal["Build Universal Wheel\n(no native binaries)"]
  build_sdist["Build Source Distribution\n(hatch build)"]
  publish_testpypi["Publish to TestPyPI"]
  smoke_test["Smoke Tests\n(Ubuntu, Windows, macOS)"]
  verify["Verify smoke test results"]
  publish_pypi["Publish to PyPI\n(if not dry-run)"]
  post_release["Post-release Actions\n(dev branch PR, changelog, Slack)"]

  manual_trigger --> prepare_release
  prepare_release --> build_linux
  prepare_release --> build_platform
  prepare_release --> build_universal
  prepare_release --> build_sdist
  build_linux --> publish_testpypi
  build_platform --> publish_testpypi
  build_universal --> publish_testpypi
  build_sdist --> publish_testpypi
  publish_testpypi --> smoke_test
  smoke_test --> verify
  verify -->|success & not dry-run| publish_pypi
  publish_pypi --> post_release
```

Sources:  
[.github/workflows/release-sdk.yml:1-179](),  
[hatch_build.py:1-153]()

---

## 2. Launch Agent Build Workflow: `.github/workflows/build-launch-agent.yml`

This workflow builds and publishes the wandb launch agent Docker images for multiple CPU architectures.

### Trigger

- Manual trigger via `workflow_dispatch`.
- Inputs:
  - `ref`: Git branch/tag/ref to build from (default `main`).
  - `tagName`: Tag for the launch agent Docker image (required).

### Jobs

#### Build Job (Lines 25-89)

- Runs matrix on two platforms:
  - `linux/amd64`
  - `linux/arm64`
- On each platform:
  - Check out code.
  - Log in to Docker Hub.
  - Set up Google Cloud SDK and authenticate to Google Artifact Registry using OIDC and service account.
  - Configure Docker to push to Google Artifact Registry.
  - Set up Docker Buildx to support multi-arch builds.
  - Execute Docker build and push with platform-specific cache enabled.
- Outputs Docker image digest for the built image.

#### Merge Job (Lines 90-119)

- Depends on the build job.
- Downloads build digests for all architectures.
- Logs in again to Docker Hub.
- Creates and pushes a multi-arch Docker manifest tagging the image with:
  - Provided tag in input.
  - `latest` tag.
- Enables cross-architecture image support.

### Image Build Details

The Dockerfile used (in `tools/launch_release/build/Dockerfile`) bootstraps Python, Go, and Rust toolchains, installs wandb packages for the launch agent, and sets user/environment. The entrypoint launches `wandb launch-agent`.

Dataflow for launch agent build and release:

```mermaid
flowchart TD
  manual_trigger["Manual Trigger\n(workflow_dispatch with ref, tagName)"]
  build_job["Build Job\n(platform matrix: amd64, arm64)"]
  docker_build["Docker Build\nmulti-arch, push to wandb/launch-agent-dev"]
  upload_digest["Upload Image Digest Artifact"]
  merge_job["Merge Job\n(download digests, create manifest)"]
  manifest_create["Create Multi-arch Manifest\n(tagged with release tag and latest)"]
  push_manifest["Push Manifest to Docker Hub"]

  manual_trigger --> build_job
  build_job --> docker_build
  docker_build --> upload_digest
  upload_digest --> merge_job
  merge_job --> manifest_create
  manifest_create --> push_manifest
```

Sources:  
[.github/workflows/build-launch-agent.yml:1-118](),  
[tools/launch_release/build/Dockerfile:1-60]()

---

## 3. Launch Agent Release Workflow: `.github/workflows/release-launch-agent.yml`

This workflow promotes a previously built launch agent Docker image from `wandb/launch-agent-dev` repository to the official `wandb/launch-agent` repository.

### Trigger

- Manual trigger via `workflow_dispatch`.
- Inputs:
  - `candidateTag`: Tag in `wandb/launch-agent-dev` repo to promote (required).
  - `preReleaseString`: Optional prerelease string.

### Jobs

- Check out repo.
- Log in to Docker Hub.
- Pull the candidate image from `wandb/launch-agent-dev`.
- Verify the SDK version does not include "dev" (reject dev images).
- Generate final tag suffix:
  - If prerelease string present, add `-{prerelease}` suffix and tag with `sdk-preview`.
  - Else tag normally as `sdk`.
- Build and push the release image with:
  - Tags: release version, `latest`, and SDK/preview tags.

This allows controlled promotion of launch agent images only after successful builds and validations.

Sources:  
[.github/workflows/release-launch-agent.yml:1-67]()

---

## 4. Pre-commit Validation Workflow: `.github/workflows/pre-commit.yml`

This workflow runs pre-commit hooks on every push to `main` and every pull request.

### Trigger

- On push to `main`.
- On pull request events.

### Jobs

- Checks out repo.
- Sets up Python 3.13 and Go with version from `core/go.mod`.
- Installs `uv` and `prek`, tools which manage the pre-commit hooks.
- Runs `prek` with `--hook-stage pre-push` on all files, skipping `go-generate-graphql` hooks.

This integration enforces code style, linting, and other checks before merges.

Sources:  
[.github/workflows/pre-commit.yml:1-24]()

---

## 5. CodeQL Static Analysis Workflow: `.github/workflows/codeql-analysis.yml`

Runs GitHub's CodeQL analysis for Python code on the `main` branch push and PR events.

### Trigger

- On push to `main`.
- On pull requests targeting `main`.
- Only analyzes Python files (`**/*.py`).

### Jobs

- Checks out repo.
- Initializes CodeQL for Python.
- Uses autobuild feature (no compiled code here) to prepare database.
- Runs CodeQL analysis to detect security and quality issues.
- Writes results to security events for GitHub Alerts.

Sources:  
[.github/workflows/codeql-analysis.yml:1-72]()

---

## 6. Regenerate Python Requirements Workflow: `.github/workflows/regenerate-requirements.yml`

Automatically updates pinned Python requirements files to keep dependencies current.

### Trigger

- Manual trigger via `workflow_dispatch`.
- Scheduled weekly on Mondays at 9 or 10 AM Pacific time.

### Jobs

- Check out repo.
- Set up Python 3.13 environment.
- Install `uv` CLI tool.
- Run the script `requirements/generate.sh --upgrade` which uses `uv pip compile` to:
  - Compile requirement files for multiple Python versions and platforms.
  - Apply constraints from `requirements/constraints.txt`.
  - Output updated pinned requirements like `requirements_dev.3.10.linux.txt`.
- Creates a pull request with title `"chore: update Python requirements"` and the updated files on a branch named `regenerate-requirements`.

This workflow helps ensure dependencies are regularly updated and security fixes included.

Sources:  
[.github/workflows/regenerate-requirements.yml:1-43](),  
[requirements/generate.sh:1-66]()

---

## Mermaid Diagram: System to CI/CD Code Entity Map

```mermaid
graph LR
  subgraph SystemSpace["Natural Language Space"]
    SDK_Release["SDK Release Process"]
    LaunchAgentBuild["Launch Agent Build"]
    PreCommitChecks["Pre-commit Checks"]
    CodeQLAnalysis["CodeQL Static Analysis"]
    RequirementsRegeneration["Requirements Regeneration"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    release_sdk_yml[".github/workflows/release-sdk.yml"]
    build_launch_agent_yml[".github/workflows/build-launch-agent.yml"]
    release_launch_agent_yml[".github/workflows/release-launch-agent.yml"]
    pre_commit_yml[".github/workflows/pre-commit.yml"]
    codeql_analysis_yml[".github/workflows/codeql-analysis.yml"]
    regen_reqs_yml[".github/workflows/regenerate-requirements.yml"]
    gen_script["requirements/generate.sh"]
  end

  SDK_Release --> release_sdk_yml
  LaunchAgentBuild --> build_launch_agent_yml
  LaunchAgentBuild --> release_launch_agent_yml
  PreCommitChecks --> pre_commit_yml
  CodeQLAnalysis --> codeql_analysis_yml
  RequirementsRegeneration --> regen_reqs_yml --> gen_script
```

Sources: Multiple workflows as above.

---

## Summary

The wandb repository uses a well-structured GitHub Actions CI/CD pipeline comprised of:

- An elaborate **SDK Release** workflow supporting multi-platform builds, testing, and publishing.
- Dedicated **Launch Agent Docker image** build and release workflows supporting multiple architectures.
- **Code quality workflows** like pre-commit validation and CodeQL static analysis integrated in PRs and main branch.
- **Automated dependency updates** via scheduled requirement regeneration and pull requests.

These automated pipelines ensure consistent, reproducible, and high-quality releases and developer workflows.

---

# End of CI/CD Pipeline documentation.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-pr-title.yml](.github/workflows/check-pr-title.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [noxfile.py](noxfile.py)
- [package_readme.md](package_readme.md)
- [pyproject.toml](pyproject.toml)
- [tests/system_tests/backend_fixtures.py](tests/system_tests/backend_fixtures.py)
- [tests/system_tests/conftest.py](tests/system_tests/conftest.py)
- [tests/system_tests/test_artifacts/test_link_artifacts.py](tests/system_tests/test_artifacts/test_link_artifacts.py)
- [tests/system_tests/test_artifacts/test_misc2.py](tests/system_tests/test_artifacts/test_misc2.py)
- [tests/system_tests/test_core/test_federated_identity.py](tests/system_tests/test_core/test_federated_identity.py)
- [tests/system_tests/test_core/test_wandb_login.py](tests/system_tests/test_core/test_wandb_login.py)
- [tests/system_tests/test_functional/catboost/test_catboost.py](tests/system_tests/test_functional/catboost/test_catboost.py)
- [tests/system_tests/test_functional/lightning/strategy_ddp.py](tests/system_tests/test_functional/lightning/strategy_ddp.py)
- [tests/system_tests/test_functional/lightning/strategy_ddp_spawn.py](tests/system_tests/test_functional/lightning/strategy_ddp_spawn.py)
- [tests/system_tests/test_functional/lightning/test_lightning.py](tests/system_tests/test_functional/lightning/test_lightning.py)
- [tests/system_tests/test_launch/test_agent.py](tests/system_tests/test_launch/test_agent.py)
- [tests/system_tests/test_launch/test_job.py](tests/system_tests/test_launch/test_job.py)
- [tests/system_tests/test_launch/test_job_status_tracker.py](tests/system_tests/test_launch/test_job_status_tracker.py)
- [tests/system_tests/test_launch/test_launch.py](tests/system_tests/test_launch/test_launch.py)
- [tests/system_tests/test_launch/test_launch_cli.py](tests/system_tests/test_launch/test_launch_cli.py)
- [tests/system_tests/test_launch/test_launch_run.py](tests/system_tests/test_launch/test_launch_run.py)
- [tests/system_tests/test_launch/test_launch_sweep.py](tests/system_tests/test_launch/test_launch_sweep.py)
- [tests/system_tests/test_launch/test_launch_sweep_cli.py](tests/system_tests/test_launch/test_launch_sweep_cli.py)
- [tests/system_tests/test_notebooks/test_jupyter_server/conftest.py](tests/system_tests/test_notebooks/test_jupyter_server/conftest.py)
- [tests/system_tests/test_registries/conftest.py](tests/system_tests/test_registries/conftest.py)
- [tests/system_tests/test_registries/test_link_registry.py](tests/system_tests/test_registries/test_link_registry.py)
- [tests/system_tests/test_sweep/test_sweep_public_api.py](tests/system_tests/test_sweep/test_sweep_public_api.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/test_launch/test_builder/test_kaniko.py](tests/unit_tests/test_launch/test_builder/test_kaniko.py)
- [tests/unit_tests/test_lib/test_auth.py](tests/unit_tests/test_lib/test_auth.py)
- [tests/unit_tests/test_lib/test_auth_prompt.py](tests/unit_tests/test_lib/test_auth_prompt.py)
- [tests/unit_tests/test_lib/test_auth_validation.py](tests/unit_tests/test_lib/test_auth_validation.py)
- [tests/unit_tests/test_public_api/test_public_api.py](tests/unit_tests/test_public_api/test_public_api.py)
- [tests/unit_tests/test_ssl.py](tests/unit_tests/test_ssl.py)
- [tests/unit_tests/test_wandb_login.py](tests/unit_tests/test_wandb_login.py)
- [tools/local_wandb_server.py](tools/local_wandb_server.py)
- [wandb/integration/gym/__init__.py](wandb/integration/gym/__init__.py)
- [wandb/integration/kfp/kfp_patch.py](wandb/integration/kfp/kfp_patch.py)
- [wandb/integration/openai/fine_tuning.py](wandb/integration/openai/fine_tuning.py)
- [wandb/sdk/artifacts/_generated/fetch_linked_artifacts.py](wandb/sdk/artifacts/_generated/fetch_linked_artifacts.py)
- [wandb/sdk/lib/wbauth/__init__.py](wandb/sdk/lib/wbauth/__init__.py)
- [wandb/sdk/lib/wbauth/auth.py](wandb/sdk/lib/wbauth/auth.py)
- [wandb/sdk/lib/wbauth/authenticate.py](wandb/sdk/lib/wbauth/authenticate.py)
- [wandb/sdk/lib/wbauth/prompt.py](wandb/sdk/lib/wbauth/prompt.py)
- [wandb/sdk/lib/wbauth/settings.py](wandb/sdk/lib/wbauth/settings.py)
- [wandb/sdk/lib/wbauth/validation.py](wandb/sdk/lib/wbauth/validation.py)

</details>



This page documents the testing infrastructure within the Weights & Biases (wandb) repository. It covers the Python testing framework and configuration, test layout and fixtures for unit, system, and functional tests, the Nox testing sessions, and the special backend spy infrastructure used in system tests.

---

## Purpose and Scope

The testing infrastructure ensures code quality, robustness, and correctness across the wandb Python SDK and the supporting backend services. It supports:

- Python unit and integration testing using `pytest`.
- System and functional testing with backend fixture support.
- Support for test parallelization and environment setup via `nox`.
- Shared fixtures to manage users, backend proxies, and environment variables.
- Backend spying tools to proxy and inspect backend traffic during tests.

This page details the implementation and usage of these testing components and their data flow within the codebase.

---

## 1. Nox Sessions

Nox is used as the primary session runner for testing and development workflows. It orchestrates virtualenvs with different Python versions and runs the tests with proper dependency installs and environment setup.

### Supported Python Versions

The testing sessions currently support Python 3.10 through 3.14:

- `3.10`, `3.11`, `3.12`, `3.13`, `3.14`

### Installation and Environment Setup

- Installs the `wandb` package, optionally specifying dev flags (like coverage and race detection environment variables).
- Installs Python test dependencies based on the Python version and platform.
- Supports installing from wheel files or directly from source with refresh/reinstall flags.

The installation is timed and logged to track performance.

### Running Pytest via Nox

- The test runner uses `pytest` with options set for detailed verbosity (`-vvv`), coverage collection, test timeouts, and splitting for parallel execution.
- JUnit XML test result files are generated for CI compatibility.
- Environment variables like `PATH`, `HOME`, and `CI` are carefully set for subprocess environments.
- Parallelism is limited in CI to avoid excessive memory usage which can cause flakes and slowdowns.

### Nox Session Example: Unit Tests

- Nox defines a session `unit_tests` for running Python unit tests across supported Python versions.
- On Windows, heavy Go builds for race detection are skipped to speed up CI.

```mermaid
flowchart LR
    NoxSession["nox Session: unit_tests(python=3.10..3.14)"] -->|Install| InstallWandb["install_wandb(dev)"]
    InstallWandb -->|Install Req| InstallReqs["requirements_dev.txt"]
    NoxSession -->|Run| Pytest["pytest tests/unit_tests"]
```

This session installs wandb in dev mode (enabling coverage and Go race detection flags) and runs the unit tests with pytest using the configured command line options.

Sources: [noxfile.py:17-201]()

---

## 2. Pytest Configuration

The `pyproject.toml` file sets up the pytest configuration used throughout the repository:

- `asyncio_mode = "auto"` enables support for async test functions.
- Console output style is set to count style for test progress reporting.
- Custom markers are declared for test categorization:

  - `image_output`
  - `multiclass`
  - `wandb_args`
  - `flaky`
  - `skip_wandb_core(feature)` (to skip tests failing on wandb-core backend)
  - `wandb_core_only` (tests for wandb-core-specific features)

- Per-test timeout is set to 60 seconds.
- Logs and warnings are filtered and formatted.
- `testpaths = "tests"` restricts test discovery under the `tests` directory.
- Recursive directory excludes prevent searching in build and distribution directories.

Coverage is configured to omit generated protobuf code and to aggregate coverage from multiprocessing and thread concurrency.

```mermaid
flowchart TB
    PytestConfig["pytest Configuration (pyproject.toml)"]
    PytestConfig --> Asyncio["asyncio_mode = auto"]
    PytestConfig --> Markers["markers: image_output, multiclass, flaky, ..."]
    PytestConfig --> Timeout["timeout = 60s"]
    PytestConfig --> LogFormat["log_format"]
    PytestConfig --> TestPaths["testpaths = tests"]
    PytestConfig --> CoverageExclude["omit wandb/proto/**"]
```

Sources: [pyproject.toml:120-150]()

---

## 3. Test Layout and Fixtures

The repository’s tests are organized primarily under `tests/unit_tests/` and `tests/system_tests/`. Correspondingly, fixtures provide reusable context and test environment setup.

### Unit Test Fixtures (`tests/unit_tests/conftest.py`)

- Provides fixtures like `api` which yields a fake `wandb.Api` instance patched to avoid network calls.
- Implements utility classes like `RecordsUtil` to parse protobuf queue records conveniently.
- Registers Hypothesis profiles (`ci`) limiting max examples and deadlines.
- Provides `parse_records` fixture to convert queues to record utilities.

### System Test Fixtures (`tests/system_tests/conftest.py`)

- Starts or connects to a local wandb backend testcontainer, exposing its URL.
- Provides `use_local_wandb_backend` fixture to patch environment variables (e.g., `WANDB_BASE_URL`) to point tests to the local backend.
- Implements user management fixtures:

  - `user`: Function scoped user with environment patched.
  - `module_user`: Module scoped user, shared across tests in a file.

- Exposes `api` and `module_api` fixtures tied to the created user for authenticated API access.
- Provides `user_in_orgs_factory` fixture which creates a user and associated organizations on-demand.
- Provides `wandb_backend_proxy_server` fixture that starts a proxy server spying on backend requests for inspection.

```mermaid
flowchart TD
    subgraph Unit Test Fixtures
        api["api() fixture: Wandb.Api (mocked)"]
        parse_records["parse_records()"]
        RecordsUtilClass["RecordsUtil helper class"]
    end
    subgraph System Test Fixtures
        local_backend["local_wandb_backend()"]
        patch_env["use_local_wandb_backend() patches WANDB_BASE_URL"]
        user_fixture["user(), module_user() user fixtures"]
        api_fixture["api(), module_api()"]
        user_org_factory["user_in_orgs_factory()"]
        backend_proxy["wandb_backend_proxy_server()"]
    end
    local_backend --> patch_env --> user_fixture --> api_fixture
    user_org_factory --> user_fixture
```

Sources:  
- [tests/unit_tests/conftest.py:1-93]()  
- [tests/system_tests/conftest.py:1-214]()  
- [tests/system_tests/backend_fixtures.py:1-237]()

---

## 4. Backend Spy Proxy

A critical component for full system tests is the backend spy infrastructure. This proxy server intercepts and records HTTP traffic between the wandb Python SDK and the wandb backend to allow tests to inspect communications and validate behavior deeply.

- The proxy wraps the `local_wandb_backend` test container.
- Runs as a session-scoped fixture, ensuring it is started once per test session.
- Allows collecting and analyzing backend messages from test code.
- Used heavily in system and functional tests to assert backend interactions.

```mermaid
flowchart LR
    TestClient["Test (wandb SDK)"] -->|http| ProxyBackendSpy["WandbBackendProxy (proxy server)"]
    ProxyBackendSpy -->|http| LocalBackend["Local Wandb Backend (testcontainer)"]
    ProxyBackendSpy -.->|records & inspects| SpyStore["Traffic Recorder / Message Store"]
    TestClient -->|inspect| SpyStore
```

Sources: [tests/system_tests/conftest.py:207-214]()

---

## 5. Data Flow for Tests

Below is a high-level data flow showing natural language testing concepts linked to their corresponding code entities and files:

```mermaid
flowchart TD
    NL1["Nox Session: Run Unit Tests"]
    Code1["noxfile.py (unit_tests)"]
    NL2["Pytest: Run tests with coverage, timeout, markers"]
    Code2["pyproject.toml (pytest config)"]
    NL3["Unit test fixtures for integration and mocking"]
    Code3["tests/unit_tests/conftest.py"]
    NL4["System test fixtures for backend and user management"]
    Code4["tests/system_tests/conftest.py", "backend_fixtures.py"]
    NL5["Backend spy runs proxy server for traffic recording"]
    Code5["tests/system_tests/conftest.py"]
    
    NL1 --> Code1
    NL2 --> Code2
    NL3 --> Code3
    NL4 --> Code4
    NL5 --> Code5
```

This mapping bridges the high-level natural language concepts (sessions, fixtures, proxy backend) with the exact code locations where they are implemented.

Sources:  
- [noxfile.py:1-201]()  
- [pyproject.toml:120-150]()  
- [tests/unit_tests/conftest.py:1-93]()  
- [tests/system_tests/conftest.py:1-214]()  
- [tests/system_tests/backend_fixtures.py:1-237]()

---

## Summary

The wandb testing infrastructure is a complex, layered system designed to:

- Use Nox for environment management and running Python tests across multiple Python versions.
- Use pytest with custom configurations and markers tailored for asynchronous and parallel execution.
- Provide scoped fixtures for unit tests with mocking and for system tests with real backend integration.
- Employ a backend spy proxy for capturing and verifying backend requests during full-system tests.
- Integrate tightly with continuous integration pipelines via coverage and test reporting artifacts.
- Facilitate both isolated unit testing and integrated system testing with networked components.

This infrastructure helps ensure code reliability, test reproducibility, and robust validation of W&B features throughout the development lifecycle.

---

# References

- [`noxfile.py:1-201`](noxfile.py)
- [`pyproject.toml:120-150`](pyproject.toml)
- [`tests/unit_tests/conftest.py:1-94`](tests/unit_tests/conftest.py)
- [`tests/system_tests/conftest.py:1-214`](tests/system_tests/conftest.py)
- [`tests/system_tests/backend_fixtures.py:1-237`](tests/system_tests/backend_fixtures.py)
- [`.pre-commit-config.yaml:6-139`](.pre-commit-config.yaml)

---

Note: For detailed usage examples of the fixtures, test session options, and backend spy interface, please refer to the code comments and docstrings in the above files.

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/api/graphql/schemas/commit.hash.txt](core/api/graphql/schemas/commit.hash.txt)
- [core/pkg/service_go_proto/wandb_server.pb.go](core/pkg/service_go_proto/wandb_server.pb.go)
- [tools/graphql_codegen/artifacts/artifacts.toml](tools/graphql_codegen/artifacts/artifacts.toml)
- [tools/graphql_codegen/automations/automations.graphql](tools/graphql_codegen/automations/automations.graphql)
- [tools/graphql_codegen/automations/automations.toml](tools/graphql_codegen/automations/automations.toml)
- [tools/graphql_codegen/plugin.py](tools/graphql_codegen/plugin.py)
- [tools/graphql_codegen/plugin_utils.py](tools/graphql_codegen/plugin_utils.py)
- [tools/graphql_codegen/utils/utils.toml](tools/graphql_codegen/utils/utils.toml)
- [wandb/apis/_generated/input_types.py](wandb/apis/_generated/input_types.py)
- [wandb/automations/_generated/__init__.py](wandb/automations/_generated/__init__.py)
- [wandb/automations/_generated/create_generic_webhook_integration.py](wandb/automations/_generated/create_generic_webhook_integration.py)
- [wandb/automations/_generated/enums.py](wandb/automations/_generated/enums.py)
- [wandb/automations/_generated/fragments.py](wandb/automations/_generated/fragments.py)
- [wandb/automations/_generated/input_types.py](wandb/automations/_generated/input_types.py)
- [wandb/automations/_generated/operations.py](wandb/automations/_generated/operations.py)
- [wandb/proto/generate-proto.sh](wandb/proto/generate-proto.sh)
- [wandb/proto/v5/wandb_server_pb2.py](wandb/proto/v5/wandb_server_pb2.py)
- [wandb/proto/v5/wandb_server_pb2.pyi](wandb/proto/v5/wandb_server_pb2.pyi)
- [wandb/proto/v6/wandb_server_pb2.py](wandb/proto/v6/wandb_server_pb2.py)
- [wandb/proto/v6/wandb_server_pb2.pyi](wandb/proto/v6/wandb_server_pb2.pyi)
- [wandb/proto/v7/wandb_server_pb2.py](wandb/proto/v7/wandb_server_pb2.py)
- [wandb/proto/v7/wandb_server_pb2.pyi](wandb/proto/v7/wandb_server_pb2.pyi)
- [wandb/proto/wandb_server.proto](wandb/proto/wandb_server.proto)
- [wandb/sdk/artifacts/_generated/input_types.py](wandb/sdk/artifacts/_generated/input_types.py)

</details>



## Purpose and Scope

The Weights & Biases (`wandb`) repository extensively uses automated code generation to maintain robust, consistent language bindings and client libraries across Python, Go, and Rust. This ensures type-safe communication between components such as the Python SDK, the Go-based `wandb-core` service, and Rust-based GPU monitoring, while supporting multiple major protobuf versions in Python. Additionally, the backend GraphQL API client code is generated automatically to ease integration and provide type safety.

This page documents the implementation of:

- **Protocol Buffer (protobuf) code generation** for:
  - Python (supporting protobuf versions 4, 5, and 6)
  - Go (`wandb-core` service)
  - Rust (`gpu_stats` GPU monitoring)
- **GraphQL client Python code generation** with a custom plugin
- **Multi-version support and dispatcher for protobuf in Python**
- **Code formatting, cleanup, and CI validation for generated code**

For protocol buffer message schema details and usage, refer to the [Protocol Communication](#3.3) page.

---

## Protocol Buffer Code Generation Overview

The W&B codebase defines protobuf schemas in `.proto` files located under `wandb/proto/`. These `.proto` definitions are the canonical schema for interprocess communication between Python SDK, Go service, and Rust components.

### Supported languages

- **Python**: Generates Python protobuf modules compatible with multiple protobuf library major versions (4.x, 5.x, 6.x)
- **Go**: Generates Go protobuf modules for the `wandb-core` service backend.
- **Rust**: Generates Rust protobuf modules for `gpu_stats`, the Rust component for GPU metrics.

### Generation Flow Diagram

```mermaid
graph TB
    subgraph "Proto Schema Definitions"
        ProtoFiles["wandb/proto/*.proto<br/>wandb_internal.proto<br/>wandb_base.proto<br/>wandb_telemetry.proto"]
    end
    
    subgraph "Generation Tools and Scripts"
        ProtoPythonGen["wandb_generate_proto.py"]
        ProtoGoGen["core/api/proto/generate-proto.sh"]
        ProtoRustGen["gpu_stats/tools/generate-proto.sh"]
        ProtocInstall["core/api/proto/install-protoc.sh"]
    end
    
    subgraph "Python Generated Code"
        PythonV4["wandb/proto/v4/<br/>*_pb2.py, *_pb2.pyi"]
        PythonV5["wandb/proto/v5/<br/>*_pb2.py, *_pb2.pyi"]
        PythonV6["wandb/proto/v6/<br/>*_pb2.py, *_pb2.pyi"]
        PythonDispatcher["wandb/proto/*_pb2.py<br/>(version dispatcher)"]
    end
    
    subgraph "Go Generated Code"
        GoCode["core/pkg/service_go_proto/<br/>*.pb.go files"]
    end
    
    subgraph "Rust Generated Code"
        RustCode["gpu_stats/src/wandb_internal.rs"]
    end
    
    ProtoFiles --> ProtoPythonGen
    ProtoFiles --> ProtoGoGen
    ProtoFiles --> ProtoRustGen
    
    ProtocInstall --> ProtoGoGen
    ProtocInstall --> ProtoRustGen
    
    ProtoPythonGen --> PythonV4
    ProtoPythonGen --> PythonV5
    ProtoPythonGen --> PythonV6
    ProtoPythonGen --> PythonDispatcher
    
    ProtoGoGen --> GoCode
    ProtoRustGen --> RustCode
```

**Sources:** [wandb/proto/wandb_server.proto](), [noxfile.py:467-527](), [CONTRIBUTING.md:271-283]()

---

## Multi-Version Python Protobuf Support

The Python SDK demands compatibility with multiple major versions of the `protobuf` package due to upstream breaking changes. The solution employed is a **version dispatcher pattern** coupled with separate generated code targets per protobuf major version.

### How the Dispatcher Works

- The main import module `wandb/proto/wandb_internal_pb2.py` dynamically imports the appropriate versioned module based on the installed `google.protobuf` version.
- It checks the major version at runtime (`google.protobuf.__version__[0]`) and imports from one of `wandb/proto/v4/`, `wandb/proto/v5/`, or `wandb/proto/v6/` accordingly.
- If no compatible version is detected, it raises an `ImportError`.

### Dispatcher Logic Flow

```mermaid
graph LR
    UserImport["User code imports<br/>wandb_internal_pb2"]
    DispatcherModule["wandb/proto/wandb_internal_pb2.py"]
    VersionCheckV4{"protobuf version == 4?"}
    VersionCheckV5{"protobuf version == 5?"}
    VersionCheckV6{"protobuf version == 6?"}
    ImportV4["Import from wandb.proto.v4.wandb_internal_pb2"]
    ImportV5["Import from wandb.proto.v5.wandb_internal_pb2"]
    ImportV6["Import from wandb.proto.v6.wandb_internal_pb2"]
    ImportErrorNode["Raise ImportError"]
    
    UserImport --> DispatcherModule
    DispatcherModule --> VersionCheckV4
    VersionCheckV4 -->|Yes| ImportV4
    VersionCheckV4 -->|No| VersionCheckV5
    VersionCheckV5 -->|Yes| ImportV5
    VersionCheckV5 -->|No| VersionCheckV6
    VersionCheckV6 -->|Yes| ImportV6
    VersionCheckV6 -->|No| ImportErrorNode
```

This splitting enables packages depending on different versions of protobuf to coexist more easily, and guards W&B SDK users from protobuf version mismatch issues.

**Sources:** [wandb/proto/wandb_internal_pb2.py:1-16](), [pyproject.toml:18]()

---

## Python Protobuf Generation Process

### Nox Sessions & Dependencies

Generation of each version's Python protobuf code happens in dedicated Nox sessions with version-specific environment dependencies.

```mermaid
graph TB
    NoxSession["nox -s proto-python -p pb=X"]
    InstallDeps["Install dependencies:<br/>protobuf~=X.Y.Z, mypy-protobuf, grpcio, grpcio-tools"]
    GenerateScript["Run python wandb_generate_proto.py with pb=X"]
    GenerateOutput["Generate code to wandb/proto/vX/"]
    
    NoxSession --> InstallDeps
    InstallDeps --> GenerateScript
    GenerateScript --> GenerateOutput
```

### Supported Protobuf Versions & Dependencies

| Version | Packages and Versions                                 |
|---------|-----------------------------------------------------|
| 4       | `protobuf ~= 4.23.4`, `mypy-protobuf ~= 3.5.0`, `grpcio ~= 1.51.0`, setuptools `< 70` |
| 5       | `protobuf ~= 5.27.0`, `mypy-protobuf ~= 3.6.0`, `grpcio ~= 1.64.1`              |
| 6       | `protobuf ~= 6.32.1`, `mypy-protobuf ~= 3.6.0`, `grpcio ~= 1.75.0`              |

These are installed and used to generate the respective code under `v4/`, `v5/`, `v6/`.

**Sources:** [noxfile.py:484-527](), [wandb/proto/v4/wandb_internal_pb2.py:1-10](), [wandb/proto/v5/wandb_internal_pb2.py:1-12]()

---

## Go Code Generation

The Go code generation targets the `wandb-core` service written in Go. It produces strongly typed protobuf Go bindings.

### Generation Script

- `core/api/proto/generate-proto.sh` is a shell script that:
  - Installs a specific `protoc` version (23.4) if needed.
  - Invokes `protoc` with Go plugin and options.
  - Produces `.pb.go` files in the package `core/pkg/service_go_proto`.

### Output Files

- The generated files include `wandb_internal.pb.go` and other proto schema implementations.
- The Go protobuf files declare package `service_go_proto` matching the option in `.proto` files (`option go_package = "core/pkg/service_go_proto";`).

### Integration

- The Go proto generation is executed using the Nox session: `nox -s proto-go`.
- The generated code enables efficient communication and message serialization between SDK and the Go backend service.

**Sources:** [noxfile.py:474-482](), [core/pkg/service_go_proto/wandb_server.pb.go:1-22](), [wandb/proto/wandb_server.proto:12-13]()

---

## Rust Code Generation

The Rust code generation produces protobuf bindings for the `gpu_stats` crate, responsible for GPU metrics collection and reporting.

### Process

```mermaid
graph LR
    InstallProtoc["install-protoc.sh installs protoc 23.4"]
    RustGenerate["gpu_stats/tools/generate-proto.sh"]
    ProtoFiles["wandb/proto/*.proto"]
    RustOutput["gpu_stats/src/wandb_internal.rs<br/>(Rust structs and messages)"]
    
    InstallProtoc --> RustGenerate
    ProtoFiles --> RustGenerate
    RustGenerate --> RustOutput
```

- Rust protobuf code utilizes the `prost` crate for compile-time generated message structs.
- Generation is triggered via `nox -s proto-rust`.
- The generated Rust structs use attributes like `#[prost(string, tag = "1")]` and derive traits including `Clone` and `PartialEq`.

**Sources:** [noxfile.py:467-471](), [gpu_stats/src/wandb_internal.rs:1-55](), [CONTRIBUTING.md:230-235]()

---

## GraphQL Client Code Generation

The W&B repository generates Python client code from GraphQL schemas and queries to interact with the backend GraphQL API in a type-safe manner.

### GraphQL Codegen Architecture

```mermaid
graph TB
    subgraph "GraphQL Sources"
        SchemaFile["core/api/graphql/schemas/commit.hash.txt"]
        QueryFiles["wandb/apis/public/*.graphql<br/>artifacts.graphql<br/>registries.graphql"]
    end
    
    subgraph "Code Generation Process"
        GenerateScript["tools/graphql_codegen/generate-graphql.sh"]
    end
    
    subgraph "Generated Client Code"
        Operations["wandb/apis/public/_generated/operations.py"]
        Fragments["wandb/apis/public/_generated/fragments.py"]
    end
    
    subgraph "Client Usage"
        ClientClasses["ArtifactCollection, Registry, other API classes"]
    end
    
    SchemaFile --> GenerateScript
    QueryFiles --> GenerateScript
    GenerateScript --> Operations
    GenerateScript --> Fragments
    Operations --> ClientClasses
    Fragments --> ClientClasses
```

- The codegen uses the `ariadne-codegen` Python library with custom plugins.
- The generated modules define Pydantic models representing query results, inputs, and fragments.
- A custom plugin `GraphQLCodegenPlugin` (in `tools/graphql_codegen/plugin.py`) enhances the generated Python code:
  - Removes unused generated base classes and HTTP clients.
  - Applies code cleanup and formatting (e.g., with Ruff).
  - Implements Pydantic model customizations for W&B API specifics.
  
### Generation Command

Run using:

```bash
nox -s gql-codegen
```

This command executes the codegen script and outputs the generated models and operations modules.

**Sources:** [noxfile.py:461-464](), [CONTRIBUTING.md:332-340](), [tools/graphql_codegen/plugin.py:1-186](), [pyproject.toml:354]()

---

## General Code Generation Utilities and Validation

### Tools

- `tools/generate-tool.py`: Runs miscellaneous code generation tasks.
- The codegen processes are integrated into the CI pipeline, ensuring code remains fresh and consistent.

### CI Validation Checks

- The CI runs nox sessions to regenerate protobuf and GraphQL code and compares with committed code.
- The `_ensure_no_diff` helper function saves the current generated files, reruns generation, and checks for diffs.
- If differences are detected, the build fails, ensuring developers don't commit stale generated code.

### Coverage and Linting Exclusions

- Generated code files (e.g., `*_pb2.py`, `*.pb.go`, `_generated/` dirs) are excluded from:
  - Coverage measurement (Codecov config)
  - Linting rules with Ruff, to avoid false positives on generated style peculiarities

---

## Development Workflow for Code Generation

### Modifying Protocol Buffers

1. Change `.proto` files in `wandb/proto/`.
2. Regenerate code with: `nox -t proto` (generates Python v4-6, Go, Rust).
3. Examine generated files under `wandb/proto/v4`, `v5`, `v6`, `core/pkg/service_go_proto/`, and `gpu_stats/src/`.
4. Run tests to validate IPC communication.
5. Commit `.proto` changes with all generated code.

### Modifying GraphQL Queries

1. Modify `.graphql` query and fragment files in `wandb/apis/public/` or other relevant directories.
2. Update schema commit hash in `core/api/graphql/schemas/commit.hash.txt` if schema changes.
3. Regenerate GraphQL Python client code using `nox -s gql-codegen`.
4. Update client code imports and usage accordingly.
5. Commit all GraphQL changes including generated code.

### Pre-commit Automation

- The `prek` hook system can be configured but currently requires manual invocation of generation commands.
  
---

## Summary Table of Code Generation Targets

| Generation Type         | Source Files                      | Output Locations                         | Generation Command                       | Validation Command                  |
|------------------------|---------------------------------|----------------------------------------|----------------------------------------|-----------------------------------|
| Python Protobuf (v4)    | `wandb/proto/*.proto`            | `wandb/proto/v4/*_pb2.py, *_pb2.pyi`  | `nox -s "proto-python(pb=4)"`          | `nox -s "proto-check-python(pb=4)"` |
| Python Protobuf (v5)    | `wandb/proto/*.proto`            | `wandb/proto/v5/*_pb2.py, *_pb2.pyi`  | `nox -s "proto-python(pb=5)"`          | `nox -s "proto-check-python(pb=5)"` |
| Python Protobuf (v6)    | `wandb/proto/*.proto`            | `wandb/proto/v6/*_pb2.py, *_pb2.pyi`  | `nox -s "proto-python(pb=6)"`          | `nox -s "proto-check-python(pb=6)"` |
| Go Protobuf             | `wandb/proto/*.proto`            | `core/pkg/service_go_proto/*.pb.go`    | `nox -s proto-go`                      | `nox -s proto-check-go`           |
| Rust Protobuf           | `wandb/proto/*.proto`            | `gpu_stats/src/wandb_internal.rs`      | `nox -s proto-rust`                    | Manual inspection                 |
| GraphQL Python Client   | `.graphql` query/fragment files  | `wandb/apis/public/_generated/*.py`    | `nox -s gql-codegen`                   | Code review                      |
| All Proto               | `wandb/proto/*.proto`            | All above                              | `nox -t proto`                        | `nox -t proto-check`              |

**Sources:** [noxfile.py:461-560](), [.circleci/config.yml:413-421]()

---

# Diagrams Bridging Natural Language to Code Entity Space

### 1. Protobuf Code Generation and Multi-Version Support (Python)

```mermaid
graph TD
    NLProto["Natural Language Concept:<br>Define Protobuf schemas"]
    ProtoFiles["Code Entity:<br>wandb/proto/wandb_internal.proto"]
    
    NLGenScripts["Natural Language:<br>Automated code generation scripts"]
    ProtoPythonGen["Code Entity:<br>wandb_generate_proto.py"]
    ProtoGoGen["Code Entity:<br>core/api/proto/generate-proto.sh"]
    ProtoRustGen["Code Entity:<br>gpu_stats/tools/generate-proto.sh"]
    
    NLPyVersions["Natural Language:<br>Support multiple protobuf versions in Python"]
    PyDispatcher["Code Entity:<br>wandb/proto/wandb_internal_pb2.py"]
    PyV4Dir["wandb/proto/v4/*_pb2.py"]
    PyV5Dir["wandb/proto/v5/*_pb2.py"]
    PyV6Dir["wandb/proto/v6/*_pb2.py"]
    
    NLGoService["Natural Language:<br>Go service bindings"]
    GoPBDir["Code Entity:<br>core/pkg/service_go_proto/*.pb.go"]
    
    NLRustStats["Natural Language:<br>Rust GPU metrics bindings"]
    RustPBFile["Code Entity:<br>gpu_stats/src/wandb_internal.rs"]
    
    NLProto --> ProtoFiles
    
    ProtoFiles --> ProtoPythonGen
    ProtoFiles --> ProtoGoGen
    ProtoFiles --> ProtoRustGen
    
    ProtoPythonGen --> PyV4Dir
    ProtoPythonGen --> PyV5Dir
    ProtoPythonGen --> PyV6Dir
    ProtoPythonGen --> PyDispatcher
    
    ProtoGoGen --> GoPBDir
    ProtoRustGen --> RustPBFile
    
    NLPyVersions --> PyDispatcher
```

**Sources:** See multiple sources above, especially [wandb/proto/wandb_internal.proto](), [wandb/proto/wandb_internal_pb2.py:1-16](), [noxfile.py]()

---

### 2. GraphQL Python Client Code Generation Workflow

```mermaid
graph TD
    NLGraphQL["Natural Language Concept:<br>GraphQL API schema and queries"]
    SchemaCommit["Code Entity:<br>core/api/graphql/schemas/commit.hash.txt"]
    QueryFiles["Code Entity:<br>wandb/apis/public/*.graphql"]
    
    NLCodegen["Natural Language:<br>Code generation script"]
    CodegenScript["Code Entity:<br>tools/graphql_codegen/generate-graphql.sh"]
    
    GenOperations["Code Entity:<br>wandb/apis/public/_generated/operations.py"]
    GenFragments["Code Entity:<br>wandb/apis/public/_generated/fragments.py"]
    GQLPlugin["Code Entity:<br>tools/graphql_codegen/plugin.py"]
    
    NLClientUse["Natural Language:<br>Use generated typed API clients"]
    APIClasses["Code Entity:<br>ArtifactCollection, Registry,..."]
    
    NLGraphQL --> SchemaCommit
    NLGraphQL --> QueryFiles
    
    SchemaCommit --> CodegenScript
    QueryFiles --> CodegenScript
    
    CodegenScript --> GenOperations
    CodegenScript --> GenFragments
    
    GenOperations --> APIClasses
    GenFragments --> APIClasses
    
    GQLPlugin --> CodegenScript
    
    APIClasses --> NLClientUse
```

**Sources:** [tools/graphql_codegen/plugin.py](), [noxfile.py:461-464](), [CONTRIBUTING.md:332-340]()

---

# Summary

This code generation infrastructure enables W&B to maintain synchronized, typed client libraries and IPC bindings in Python, Go, and Rust, encapsulating communication schema defined by protobuf and enhancing backend API interactions with GraphQL. The multi-version support for Python protobuf keeps the SDK compatible with diverse environments, while automated CI checks enforce consistency and freshness of generated code.

Developers modifying `.proto` or `.graphql` files must regenerate and commit corresponding bindings to preserve system correctness.

---

# References

- [wandb/proto/wandb_server.proto]()
- [wandb/proto/wandb_internal_pb2.py:1-16]()
- [wandb/proto/v4/wandb_internal_pb2.py:1-10]()
- [wandb/proto/v5/wandb_internal_pb2.py:1-12]()
- [core/pkg/service_go_proto/wandb_server.pb.go:1-22]()
- [tools/graphql_codegen/plugin.py:1-186]()
- [noxfile.py:461-560]()
- [CONTRIBUTING.md:271-283, 332-340]()
- [.circleci/config.yml:413-421]()
- [wandb/automations/_generated/fragments.py]()

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/hatch.py](core/hatch.py)
- [hatch.toml](hatch.toml)
- [hatch_build.py](hatch_build.py)
- [parquet-rust-wrapper/Cargo.lock](parquet-rust-wrapper/Cargo.lock)
- [parquet-rust-wrapper/Cargo.toml](parquet-rust-wrapper/Cargo.toml)
- [parquet-rust-wrapper/hatch.py](parquet-rust-wrapper/hatch.py)
- [requirements/requirements_dev.3.10.darwin.txt](requirements/requirements_dev.3.10.darwin.txt)
- [requirements/requirements_dev.3.10.linux.txt](requirements/requirements_dev.3.10.linux.txt)
- [requirements/requirements_dev.3.10.windows.txt](requirements/requirements_dev.3.10.windows.txt)
- [requirements/requirements_dev.3.13.darwin.txt](requirements/requirements_dev.3.13.darwin.txt)
- [requirements/requirements_dev.3.13.linux.txt](requirements/requirements_dev.3.13.linux.txt)
- [requirements/requirements_dev.3.13.windows.txt](requirements/requirements_dev.3.13.windows.txt)
- [requirements/requirements_dev.txt](requirements/requirements_dev.txt)
- [tests/unit_tests/test_lib/test_json_util.py](tests/unit_tests/test_lib/test_json_util.py)
- [xpu/Cargo.lock](xpu/Cargo.lock)
- [xpu/Cargo.toml](xpu/Cargo.toml)
- [xpu/hatch.py](xpu/hatch.py)
- [xpu/tools/generate-proto.sh](xpu/tools/generate-proto.sh)

</details>



This section documents the build system and packaging process of the Weights & Biases (W&B) codebase, focusing on `hatch_build.py`, core `wandb-core` Go binary builds, Rust Cargo builds for the `xpu` system-metrics binary and the `parquet-rust-wrapper` dynamic library, pinning of Python requirements, and the wheel packaging layout.

---

## 1. Purpose and Scope

W&B uses a hybrid build system mixing Python, Go, and Rust components. This page provides a detailed technical overview of:

- The custom Hatch build plugin in `hatch_build.py`, which orchestrates the overall build.
- Core Go binary (`wandb-core`) compilation and customization in `core/hatch.py`.
- Rust builds of the system metrics collector `wandb-xpu` and the Arrow-based parquet wrapper.
- Management and pinning of Python dependencies via compiled `requirements_dev.*.txt` files.
- Layout and tagging strategies for Python wheel packaging, ensuring compatibility across platforms.

---

## 2. Custom Build Hook: `hatch_build.py`

`hatch_build.py` defines `CustomBuildHook`, a Hatch plugin implementing `BuildHookInterface`. It customizes the build process specifically for producing Python wheels which include native binaries built from Go and Rust sources.

### Key Functions and Workflow

- `initialize(version, build_data)`: Entry hook called by Hatch during build initialization.
  - If the target is a wheel, calls `_prepare_wheel`.

- `_prepare_wheel(build_data)`: Configures wheel metadata and triggers child builds.
  - Updates `build_data["tag"]` with a platform tag like `py3-none-manylinux_x86_64`.
  - Extends the artifacts list with built binaries:
    - `wandb-core` Go binary from `_build_wandb_core`.
    - Rust parquet wrapper dynamic library from `_build_arrow_rs_wrapper`.
    - Conditionally includes `wandb-xpu` Rust binary unless explicitly skipped.

- `_get_platform_tag()`: Computes platform compatibility tag by normalizing platform string, ensuring macOS versions >= 11 have minor version zero, aligning with `pip` expectations.

- `_build_wandb_core()`: Calls `hatch_core.build_wandb_core(...)` to build the core Go binary.

- `_build_arrow_rs_wrapper()`: Calls the dynamic import `hatch_arrow_rs_wrapper.build_arrow_rs_wrapper(...)` to build the parquet Rust library.

- `_build_wandb_xpu()`: Calls `hatch_xpu.build_wandb_xpu(...)` to build the Rust `wandb-xpu` binary.

- `_get_and_require_cargo_binary()`: Locates the Rust `cargo` tool, failing with a user-friendly message if missing.

- `_get_and_require_go_binary()`: (Not shown in snippet but called) likely behaves similarly for Go compiler.

### Build Environment Flags

- `_WANDB_BUILD_COVERAGE`, `_WANDB_BUILD_GORACEDETECT`: Enable code coverage or race detection builds for Go.

- `_WANDB_BUILD_SKIP_WANDB_XPU`: Skip building the `wandb-xpu` binary.

- `_WANDB_ENABLE_CGO`: Enable CGO in the Go build.

### Artifact Paths

- All binaries and libraries are output under `wandb/bin/` in the project tree for inclusion in the wheel.

---

### Diagram: Hatch Build Hook and Native Components

```mermaid
flowchart TD
    A["Hatch build system\n(pyproject.toml, hatch_build.py)"]
    B["CustomBuildHook"]
    C["_prepare_wheel"]
    D["_build_wandb_core()\n(core/hatch.py)"]
    E["_build_arrow_rs_wrapper()\n(parquet-rust-wrapper/hatch.py)"]
    F["_build_wandb_xpu()\n(xpu/hatch.py)"]
    G["Go build of wandb-core binary"]
    H["Rust build of parquet wrapper library"]
    I["Rust build of wandb-xpu binary"]
    J["Python wheel\nwith artifacts"]

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> H
    F --> I
    C --> J
```

**Sources:** `hatch_build.py:1-182`(), `core/hatch.py:1-157`(), `xpu/hatch.py` (implied), `parquet-rust-wrapper/hatch.py` (implied)

---

## 3. Core Go Binary Build: `core/hatch.py`

The core W&B binary `wandb-core` is implemented in Go and is built by `build_wandb_core()` in `core/hatch.py`.

### Function: `build_wandb_core()`

- Accepts parameters including:
  - `go_binary`: path to the Go compiler.
  - `output_path`: location for the binary output.
  - Flags for coverage, race detection, CGO, and target OS/arch.
  - `wandb_commit_sha`: Git commit hash to embed in the binary.

- Uses these Go build tags to reduce binary size and control features:
  - `"disable_grpc_modules grpcnotrace"`: removes unwanted gRPC telemetry.
  - `-cover` for coverage.
  - `-race` for race detection.

- The binary is built by invoking:

  ```
  go build -tags "disable_grpc_modules grpcnotrace" [flags] -o output_path -mod=vendor cmd/wandb-core/main.go
  ```

- The build environment variables include:

  - `GOOS` and `GOARCH` for cross-compilation.
  - `CGO_ENABLED` controlled by input flags.
  - `GORACE=halt_on_error=1` if race detection enabled.

- After building, for non-CGO and non-race detection Linux builds, it strips problematic ELF sections `.gnu.version_r` and `.gnu.version` using `objcopy` to avoid auditwheel failures on manylinux.

- The linker flags embed the Git commit SHA into the binary symbol `main.commit`.

### Notes

- The binary is output under `wandb/bin/wandb-core`.

- Race detection builds require CGO enabled.

---

### Diagram: Go Build Process Overview

```mermaid
flowchart TD
    A["build_wandb_core()"]
    B["Prepare build tags:\n-disable_grpc_modules grpcnotrace"]
    C["Build flags:\n-cover / -race / -o ..."]
    D["Environment variables:\nGOOS, GOARCH, CGO_ENABLED, GORACE"]
    E["Invoke go build in ./core:\ngo build [flags] cmd/wandb-core/main.go"]
    F["Strip ELF metadata (Linux,\nnon-CGO, non-race) with objcopy"]
    G["Output: wandb/bin/wandb-core"]

    A --> B --> C --> D --> E --> F --> G
```

**Sources:** `core/hatch.py:12-157`()

---

## 4. Rust Builds for `wandb-xpu` and Parquet Wrapper

There are two Rust components built as part of the wheel packaging:

### Wandb XPU Binary (Rust)

- Source code under `xpu/` directory.

- Cargo configuration in `xpu/Cargo.toml` defines a binary named `wandb-xpu`.

- This Rust binary collects system metrics (xpu) and is built via `hatch_xpu.build_wandb_xpu()` called by the Hatch custom build hook.

- Binary naming respects target platform:
  - `.exe` suffix on Windows.
  - No suffix on Unix/macOS.

- Cargo features and dependencies include `log`, `tokio`, `tonic`, and NVML wrapper for Linux/Windows.

### Arrow Rust Parquet Wrapper

- Source code under `parquet-rust-wrapper/`.

- Cargo configuration and lock file for this wrapper define dependencies on Apache Arrow and Parquet Rust libraries.

- Builds a dynamic library (shared object/dll/dylib) that exposes Arrow/Parquet functionality for Python interop.

- Naming conventions per platform:

  - `.dll` for Windows.

  - `.so` for Linux.

  - `.dylib` for macOS.

- Built via `hatch_arrow_rs_wrapper.build_arrow_rs_wrapper()` dynamically imported and invoked inside `hatch_build.py`.

### Cargo Binary Locations and Build Invocation

- Both Rust builds require the `cargo` binary, located either in PATH or at standard Rust install path `~/.cargo/bin/cargo`.

- The build methods specify a target triple, supporting cross-compilation by passing Rust's `--target` flag.

- Rust build outputs are placed under `wandb/bin/` for packaging into the wheel.

---

### Diagram: Rust Build Components and Outputs

```mermaid
flowchart TD
    A["hatch_build.py"]
    B["build_wandb_xpu() via xpu/hatch.py"]
    C["build_arrow_rs_wrapper() via parquet-rust-wrapper/hatch.py"]
    D["Cargo builds (rustc via cargo)"]
    E["wandb/bin/wandb-xpu (Rust binary)"]
    F["wandb/bin/librust_parquet_ffi.* (Rust dynamic lib)"]

    A --> B --> D --> E
    A --> C --> D --> F
```

**Sources:** `xpu/Cargo.toml`(), `parquet-rust-wrapper/Cargo.lock`(), `hatch_build.py:20-144`()

---

## 5. Requirements Pinning

The repository maintains pinned Python dependencies for development and testing under `requirements/`.

- Files like `requirements_dev.3.13.linux.txt`, `requirements_dev.3.13.windows.txt`, and `requirements_dev.3.13.darwin.txt` are generated by tooling (e.g. `uv pip compile`).

- These are fully pinned with hashes and exact version to ensure reproducible installs across platforms and Python versions.

- `requirements_dev.txt` includes main development dependencies and references test requirements.

- Typical dependencies include ML frameworks, UI libs, SciPy stack, cloud SDKs, and codegen tools.

This strict pinning is critical for reliable CI/CD and local development environments.

---

## 6. Wheel Packaging Layout and Platform Tagging

- The wheel packaging is customized in Hatch by `CustomBuildHook` in `hatch_build.py`.

- The platform tag for the wheel is computed via `_get_platform_tag()` using `sysconfig.get_platform()` with normalization for macOS versions >= 11 (forcing minor version to zero) to ensure compatibility with `pip` installation expectations (see PEP 425 platform tags).

- Artifacts (native binaries and dynamic libraries) are inserted into the wheel under `wandb/bin/`.

- The wheel is tagged as `py3-none-{platform_tag}`, indicating compatibility with any Python 3 implementation on the given platform.

- The final wheel thus bundles Python code plus native components compiled from Go and Rust.

---

## 7. Data Flow Summary

At a high level, the build process for the wheel involves these steps:

1. `hatch build` invokes `CustomBuildHook.initialize`.

2. `_prepare_wheel()` updates wheel tag and triggers builds of:
   - `wandb-core` Go binary.
   - Rust parquet wrapper shared library.
   - Rust `wandb-xpu` binary (if enabled).

3. Builds involve invoking system Go or Cargo processes with configured environment, flags, and output paths.

4. Compiled artifacts are collected under `wandb/bin/`.

5. The Python wheel is assembled including all Python packages and these native binaries.

---

### Diagram: Build System Data Flow

```mermaid
flowchart TD
    WB["Weights & Biases Repository"]
    HB["hatch_build.py\n - CustomBuildHook"]
    GC["core/hatch.py\n - build_wandb_core()"]
    RX["xpu/hatch.py\n - build_wandb_xpu()"]
    PA["parquet-rust-wrapper/hatch.py\n - build_arrow_rs_wrapper()"]
    GO["Go Compiler (go)"]
    CR["Cargo / rustc"]
    OFF["Artifacts output:\nwandb/bin/"]
    WH["Python Wheel Packaging"]

    WB --> HB
    HB --> GC
    HB --> RX
    HB --> PA
    GC --> GO
    RX --> CR
    PA --> CR
    GC --> OFF
    RX --> OFF
    PA --> OFF
    OFF --> WH
```

**Sources:** Integration of `hatch_build.py` and `core/hatch.py`, Rust hatch modules, and requirements files.

---

# Summary Table of Key Build Files

| File                   | Purpose                                   | Major Functions / Classes           |
|------------------------|-------------------------------------------|-----------------------------------|
| `hatch_build.py`       | Hatch build plugin controlling entire build flow | `CustomBuildHook` (build orchestration) |
| `core/hatch.py`        | Build `wandb-core` Go binary              | `build_wandb_core()`               |
| `xpu/hatch.py`         | Build Rust `wandb-xpu` collector          | `build_wandb_xpu()` (called from `hatch_build.py`) |
| `parquet-rust-wrapper/hatch.py` | Build Rust Arrow parquet wrapper library | `build_arrow_rs_wrapper()`         |
| `requirements/requirements_dev.*.txt` | Pinned Python dev dependencies        | N/A (dependency listing)           |
| `requirements/requirements_dev.txt` | Main dev dependencies file            | N/A (dependency listing)           |

---

# Final Notes

- Building W&B from source requires Rust and Go compilers installed.

- The custom Hatch plugin coordinates these multi-language builds and bundles native compiled artifacts into the Python wheel, facilitating easy distribution and installation.

- This hybrid approach enables efficient native extensions and CLI tooling alongside Python SDK features.

---

# References

- `hatch_build.py:1-182`  
- `core/hatch.py:1-157`  
- `xpu/Cargo.toml`  
- `parquet-rust-wrapper/Cargo.lock`  
- `requirements/requirements_dev.3.13.*.txt`

---

# Page: Performance Benchmarking

# 9.5 Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/perf/Dockerfile](tools/perf/Dockerfile)
- [tools/perf/README.md](tools/perf/README.md)
- [tools/perf/scripts/__init__.py](tools/perf/scripts/__init__.py)
- [tools/perf/scripts/bench_run_log.py](tools/perf/scripts/bench_run_log.py)
- [tools/perf/scripts/process_sar_helper.py](tools/perf/scripts/process_sar_helper.py)
- [tools/perf/scripts/push_perf_results_helper.py](tools/perf/scripts/push_perf_results_helper.py)
- [tools/perf/scripts/run_load_tests.py](tools/perf/scripts/run_load_tests.py)
- [tools/perf/scripts/setup_helper.py](tools/perf/scripts/setup_helper.py)
- [tools/perf/scripts/test_case_helper.py](tools/perf/scripts/test_case_helper.py)

</details>



This section documents the performance benchmarking capabilities provided by the Weights & Biases (W&B) codebase within the `tools/perf` directory. It explains the load testing and logging throughput measurement harnesses designed to evaluate the SDK's performance under various workloads. The benchmarking tools simulate logging at high scale, support multiple data types, and capture system performance metrics to aid developers in identifying bottlenecks and improving SDK efficiency.

---

## Overview

The `tools/perf` directory contains experimental scripts and utilities for conducting performance tests on the W&B Python SDK. These tests generate synthetic payloads of scalars, images, audio, video, and tables, and execute logging operations across configurable numbers of steps, metrics, and parallel runs to simulate diverse real-world scenarios. Results are saved locally and can be optionally pushed to W&B for analysis.

Performance testing includes measuring throughput at the SDK level and tracking system-level resource metrics (CPU, memory, network, disk) using `sar` logs. The toolkit provides support to run load tests inside a Docker container environment that bundles required dependencies for consistent benchmarking.

---

## Key Components and Workflow

The performance benchmarking toolkit organizes functionality around three main harnesses:

- **Payload Generation**: Creating synthetic datasets for logging.
- **Experiment Execution**: Running logging experiments with various concurrency and data parameters.
- **System Metrics Collection**: Capturing detailed host-level resource usage during benchmarking.

### PayloadGenerator Class (`tools/perf/scripts/bench_run_log.py`)

The `PayloadGenerator` class is responsible for creating the payloads used in the load tests. It supports multiple data types including `"scalar"`, `"audio"`, `"video"`, `"image"`, `"table"`, and a specialized `"prefixed_scalar"` format.

- Configuration Parameters:
  - `data_type`: Specifies the type of data to generate.
  - `sparse_metric_count`: Number of sparse metrics to log.
  - `metric_key_size`: Length of metric keys (random strings).
  - `num_steps`: Total steps per run.
  - `fraction`: Fractional subset of metrics to log per step.
  - `is_unique_payload`: Whether every step uses unique payload data.
  - `dense_metric_count`: Number of metrics logged every step.
  - `sparse_stride_size`: Steps skipped before logging sparse metrics.
  
- Work Logic:
  - Based on `data_type`, generates the corresponding payload type.
  - Sparse and dense metrics are handled differently to emulate realistic logging patterns.
  - For audio, generates a 5-second sine wave sample wrapped as `wandb.Audio`.
  - For scalar data, generates random numeric values with randomly generated keys.

This allows the experiments to simulate various logging payload shapes and sizes, from simple scalar metrics to large multimedia data [tools/perf/scripts/bench_run_log.py:21-204]().

---

### Experiment Class and Parallel Runs (`tools/perf/scripts/bench_run_log.py` & `tools/perf/scripts/test_case_helper.py`)

The `Experiment` class (details partially visible in the source) encapsulates running a logging experiment with the generated payloads. It supports running multiple parallel processes to simulate concurrent clients calling the W&B SDK.

The concurrency is managed using Python's multiprocessing package, enabling stress testing with multiple isolated SDK runs.

Within `test_case_helper.py`, the main method `run_perf_tests()` orchestrates running a sequence of experiments across different parameter sets:

- Loops through specified counts of steps and metrics.
- Creates folders for log storage per run.
- Starts the experiment runs in parallel using `Experiment.parallel_runs()`.
- Triggers system metrics capture and post-processing.
- Wait times between runs ensure proper flushing and completion [tools/perf/scripts/test_case_helper.py:12-71]().

---

### Running Load Tests (`tools/perf/scripts/run_load_tests.py`)

This script provides a CLI entrypoint for running predefined test cases. The `TestCases` class defines named test suites such as `log_scalar`, `log_scalar_step_1M`, `mltraq`, etc., each preset with varying scale parameters (step counts, metric counts, parallelism, and data types).

Users invoke tests via command line with flags selecting the test case, dataset type (scalar, audio, etc.), parallel runs, and output folder for logs. The script creates log folders, sets environment, and delegates execution to `run_perf_tests()`. It also timestamps and manages multiple iterations per test configuration [tools/perf/scripts/run_load_tests.py:3-202]().

---

### System Metrics Collection (`tools/perf/scripts/process_sar_helper.py`)

During benchmarking, resource usage is recorded by running `sar` to capture CPU, memory, paging, disk, network, and socket stats.

- Preprocessing functions extract device-specific logs for network (`eth0` or equivalent) and disk (e.g., `sda`).
- Data aggregation computes average and max values per metric, then stores them in JSON files alongside experiment logs.
- Functions handle killing lingering `sar` processes to avoid conflicts.
- The metrics files enable correlation between logging throughput and underlying system resource utilization, facilitating comprehensive performance analysis [tools/perf/scripts/process_sar_helper.py:10-203]().

---

### Pushing Results to the W&B Backend (`tools/perf/scripts/push_perf_results_helper.py`)

Once local results are collected, an optional helper script can be used to upload the JSON summaries to a W&B project. This enables visualization and tracking of benchmarking results through the W&B interface.

- Reads JSON files from specified folders.
- Combines all extracted metrics into a single dictionary.
- Logs the results in a W&B run with user-provided run name and project.
- Designed for convenience in batch-uploading multiple result sets for comparative study [tools/perf/scripts/push_perf_results_helper.py:1-75]().

---

### Docker Environment (`tools/perf/Dockerfile`)

To ensure reproducibility and dependency isolation, there is a Dockerfile for building a container image with:

- Python 3.12 environment with W&B SDK installed.
- Go language installation for access to tools like `pprof` for CPU profiling.
- System utilities including `sysstat` for sar metrics, `jq`, `ffmpeg`, and audio libraries.
- Py-spy for Python profiling.
- The container facilitates running the entire performance testing stack consistently across different host machines [tools/perf/Dockerfile:1-48]().

---

## Data Flow and Execution Diagram

```mermaid
flowchart TD
    A[User] -->|Run Load Test CLI| B[run_load_tests.py]
    B --> C[TestCases]
    C --> D[run_perf_tests()]
    D --> E[Experiment.parallel_runs()]
    E --> F[PayloadGenerator: generate payloads]
    F --> G[wandb.log() calls]
    E --> H[Multiprocessing Pool: parallel runs]
    D --> I[capture_sar_metrics() for system stats]
    I --> J[System Metrics Collection Logs]
    D --> K[Save results and logs per run]
    L[Push Results Helper] --> M[push_perf_results_helper.py]
    M --> N[Upload JSON metrics to W&B]
```

This diagram illustrates the typical load test process: users invoke load tests via CLI which cause multiple parallel W&B runs to log synthetic data generated by `PayloadGenerator`. During tests, system resource metrics are actively collected by SAR. After completion, results are stored and optionally uploaded to W&B for analysis.

Sources:  
`tools/perf/scripts/run_load_tests.py:1-202`  
`tools/perf/scripts/test_case_helper.py:1-72`  
`tools/perf/scripts/bench_run_log.py:1-204`  
`tools/perf/scripts/process_sar_helper.py:1-203`  
`tools/perf/scripts/push_perf_results_helper.py:1-76`  

---

## Code Entity Association Diagram (Natural Language to Code)

```mermaid
classDiagram
    class PayloadGenerator {
        +__init__()
        +generate()
        +generate_scalar()
        +generate_audio()
        +random_string()
    }
    class Experiment {
        +parallel_runs()
        +run()
    }
    class TestCases {
        +cases: dict
        +run(test_case: str)
    }
    class run_perf_tests {
        +loop_count
        +num_steps_options
        +num_metrics_options
        +root_folder
        +num_processes
        +data_type
    }
    class capture_sar_metrics {
        +log_dir
    }
    class push_perf_results_helper {
        +log_to_wandb()
    }
    PayloadGenerator --> Experiment : "generates payload -> used in"
    TestCases --> run_perf_tests : "calls"
    run_perf_tests --> Experiment : "orchestrates experiment runs"
    run_perf_tests --> capture_sar_metrics : "captures system metrics"
    push_perf_results_helper --> "W&B Backend" : "uploads results"
```

This class diagram associates the conceptual components involved in performance benchmarking with the specific implemented classes and functions. `PayloadGenerator` prepares data, `Experiment` runs logging processes in parallel, `TestCases` organizes predefined scenarios, and `push_perf_results_helper` facilitates pushing results online.

Sources:  
`tools/perf/scripts/bench_run_log.py:1-204`  
`tools/perf/scripts/test_case_helper.py:12-72`  
`tools/perf/scripts/run_load_tests.py:27-148`  
`tools/perf/scripts/process_sar_helper.py:119-203`  
`tools/perf/scripts/push_perf_results_helper.py:12-41`  

---

## Summary Table of Main Script Utilities

| Script/File                     | Purpose                                      | Key Functions/Classes             | Usage Notes                         |
|--------------------------------|----------------------------------------------|---------------------------------|-----------------------------------|
| `bench_run_log.py`              | Payload generation and per-experiment logic | `PayloadGenerator`, `Experiment` | Core payload creation and run orchestration  |
| `test_case_helper.py`           | Run multiple performance experiments          | `run_perf_tests()`               | Loops through test parameter space           |
| `run_load_tests.py`             | CLI entry for launching preset test cases     | `TestCases.run()`                | Select and run test case by name               |
| `process_sar_helper.py`         | Collect and process system-level metrics      | `capture_sar_metrics()`, `process_sar_files()` | Records SAR resource usage during tests |
| `push_perf_results_helper.py`   | Upload local JSON performance results to W&B | `log_to_wandb()`                 | Post-benchmark result logging on W&B          |
| `Dockerfile`                   | Containerized environment for perf tests     | N/A                             | Ensures consistent dependency setup            |

Sources:  
Various files in `tools/perf/scripts/` and `tools/perf/Dockerfile` as cited above.

---

## Practical Usage Example

To run a scalar logging load test with 4 parallel runs inside the container environment:

1. Build and start the Docker container as per `tools/perf/README.md`.
2. Inside container: Set environment variables for API key and base URL.
3. Execute:
   ```bash
   python -m scripts.run_load_tests -t log_scalar -d scalar -n 4 -l ./perf_logs
   ```
4. After completion, process JSON logs can be pushed to W&B:
   ```bash
   python -m scripts.push_perf_results_helper -f ./perf_logs -n scalar_load_test -p my_perf_project
   ```

This sequence highlights the full flow from payload generation through running load tests, monitoring system stats, collecting results, and logging them for visualization.

Sources:  
`tools/perf/README.md` and related scripts as cited.

---

# Conclusion

The performance benchmarking tools in `tools/perf` provide a comprehensive framework to stress test the W&B Python SDK under various high-load scenarios. By simulating concurrent runs logging diverse data types, and capturing both SDK throughput and detailed system metrics, developers gain visibility into bottlenecks and can optimize SDK behavior. The modular design with configurable tests, multiprocessing support, and integration with W&B result logging enables wide applicability for performance engineering tasks.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.unreleased.md](CHANGELOG.unreleased.md)
- [core/internal/runsync/wire.go](core/internal/runsync/wire.go)
- [core/internal/runsync/wire_gen.go](core/internal/runsync/wire_gen.go)
- [core/internal/stream/handler.go](core/internal/stream/handler.go)
- [core/internal/stream/handler_test.go](core/internal/stream/handler_test.go)
- [core/internal/stream/recordparser.go](core/internal/stream/recordparser.go)
- [core/internal/stream/sender.go](core/internal/stream/sender.go)
- [core/internal/stream/sender_test.go](core/internal/stream/sender_test.go)
- [core/internal/stream/stream.go](core/internal/stream/stream.go)
- [core/internal/stream/streaminject.go](core/internal/stream/streaminject.go)
- [core/internal/stream/wire_gen.go](core/internal/stream/wire_gen.go)
- [core/internal/version/version.go](core/internal/version/version.go)
- [core/pkg/service_go_proto/wandb_internal.pb.go](core/pkg/service_go_proto/wandb_internal.pb.go)
- [wandb/__init__.py](wandb/__init__.py)
- [wandb/__init__.pyi](wandb/__init__.pyi)
- [wandb/__init__.template.pyi](wandb/__init__.template.pyi)
- [wandb/env.py](wandb/env.py)
- [wandb/proto/v5/wandb_internal_pb2.py](wandb/proto/v5/wandb_internal_pb2.py)
- [wandb/proto/v5/wandb_internal_pb2.pyi](wandb/proto/v5/wandb_internal_pb2.pyi)
- [wandb/proto/v6/wandb_internal_pb2.py](wandb/proto/v6/wandb_internal_pb2.py)
- [wandb/proto/v6/wandb_internal_pb2.pyi](wandb/proto/v6/wandb_internal_pb2.pyi)
- [wandb/proto/v7/wandb_internal_pb2.py](wandb/proto/v7/wandb_internal_pb2.py)
- [wandb/proto/v7/wandb_internal_pb2.pyi](wandb/proto/v7/wandb_internal_pb2.pyi)
- [wandb/proto/wandb_internal.proto](wandb/proto/wandb_internal.proto)
- [wandb/proto/wandb_internal_pb2.py](wandb/proto/wandb_internal_pb2.py)
- [wandb/wandb_run.py](wandb/wandb_run.py)
- [xpu/src/wandb_internal.rs](xpu/src/wandb_internal.rs)

</details>



This glossary defines key codebase-specific terms, abbreviations, and domain concepts used throughout the Weights & Biases (W&B) codebase. It bridges the natural language jargon with precise code entities (functions, classes, modules, protobuf messages) to aid developers and contributors in understanding the system architecture and workflow in full technical detail.

---

## Run / Run Object

A **Run** is the conceptual core of W&B. It represents a single ML experiment execution that logs metrics, parameters, artifacts, and metadata.

- The Python SDK exposes the user-facing `Run` class (`wandb.sdk.wandb_run.Run`), which manages the lifecycle and API of a run.
- Runs can be initialized with `wandb.init()` from the Python SDK interface.
  
Details:
- `Run` handles logging via methods like `.log()`, `.save()`, `.watch()`, and interacts with artifact APIs (`log_artifact`, `use_artifact`).
- The global variable `wandb.run` may hold the current active run instance.
- Run lifecycle includes starting, active logging, and finishing.

References in code:
- Python SDK run class: `wandb.sdk.wandb_run.Run` (defined near `wandb/__init__.py` lines ~80-110, and referenced in `wandb/__init__.py` lines 31, 87-105)
- Initialization `wandb.init()` creates or reuses `Run` objects and configures the environment (`wandb/__init__.py` lines 31-1320 approx).

---

## Record

A **Record** is an internal, serialized unit of data representing updates to the run’s state.

- Records capture logged data: metrics, config, output logs, artifacts, system stats, alerts, telemetry, run metadata, etc.
- Stored persistently on disk in a transaction log (`.wandb` files).
- Protobuf message defined in `wandb/proto/wandb_internal.proto`: `Record` message.
- Records form the transaction log for a run: used for replay, synchronization, and upload.

Key protobuf message snippet:
```protobuf
message Record {
  int64 num = 1;
  oneof record_type {
    HistoryRecord history = 2;
    SummaryRecord summary = 3;
    ...
    RunRecord run = 17;
    RunExitRecord exit = 18;
    FinalRecord final = 20;
    ...
  }
  Control control = 16;
  string uuid = 19;
  ...
}
```

These are sent from the SDK process(s) to the core service for handling and eventual upload to the backend.

Codebase usage:
- `RunRecord` represents run metadata such as run_id, project, entity, tags, notes (`RunRecord` is a protobuf message within Record).
- Other specialized records include HistoryRecord (metrics), OutputRecord (console logs), ArtifactRecord (artifact changes).

References:
- `wandb/proto/wandb_internal.proto` lines ~30-230.

---

## Stream

A **Stream** is a central internal component in the Go `wandb-core` service process.

- It manages asynchronous processing of incoming Records for a single run.
- The stream has components arranged in a pipeline:
  - **Handler**: preprocesses incoming work to metric handlers, summaries, system monitoring.
  - **Writer**: persists records to transaction log on disk.
  - **Sender**: uploads data, files, artifacts asynchronously.
- The Stream interacts with event queues, flow control, and run state for efficient multi-run, multi-client operation.
  
Key Go types:
- `Stream` struct in `core/internal/stream/stream.go` initializes with a runWork channel, `Handler`, `Sender`, and other components.
- Methods:
  - `Start()` runs goroutines for handler and sender processing.
  - Handles transaction log saving to `.wandb` file, replay, and run history streaming.

Core flow (simplified):

```mermaid
flowchart TD
  A["Python SDK (Run/Record)"]
  B["Stream (go)"]
  C["Handler"]
  D["Transaction Log Writer"]
  E["Sender"]
  F["Backend Server"]

  A -->|RPC sends Record| B
  B --> C
  C --> D
  D --> E
  E --> F
```

References:
- `core/internal/stream/stream.go` lines 40-180
- `core/internal/stream/handler.go` lines 50-160
- `core/internal/stream/sender.go` lines 40-200

---

## Handler

The **Handler** processes incoming `Work` derived from Records in a non-blocking manner.

- Responsible for:
  - Applying metric updates,
  - Interacting with system monitors,
  - Forwarding processed work downstream to Writer and Sender.

Key details:
- Defined in `core/internal/stream/handler.go`.
- Holds current run state such as summaries and partial history.
- Maintains rate limiting for logs.
- Has a method `Do(<-chan Work)` processing work from the stream.

---

## Sender

The **Sender** executes blocking operations for a run:

- Uploading files, artifacts, and aggregated data to the backend.
- Interacts with Go services managing network, file transfers, and run lifecycle.
- Runs synchronously handling file uploads in batches and network requests.

Details:
- Defined in `core/internal/stream/sender.go`.
- Uses dependencies like `FileStream`, `FileTransferManager`, `UploaderFactory`.
- Coordinates with run summary, run handle, and step tracking.
- Maintains a waitgroup for artifact uploads and manages flow control.

---

## Transaction Log

- The **Transaction Log** is a local disk file storing a sequential log of all run Records.
- Enables replay of runs offline or resuming uploads.
- Saves every run-modifying change persistently.
- The file location is typically `.wandb/0/runID/wandb-history.jsonl` or `.wandb/transaction.log`.
- Managed by Writer and Reader components inside the `core/internal/transactionlog` package.
- Stream uses the Transaction Log to ensure data durability and consistency.

---

## Artifact

Artifacts are snapshots of data or models versioned and tracked across runs.

- Managed by `wandb.sdk.Artifact` in Python.
- Artifacts have manifests, content addressable storage, and history.
- Uploads/downloads handled in Go service using the ArtifactSaveManager.
- Artifacts include datasets, model files, or other large files.

---

## Metric

- Metrics are numeric values recorded per step during runs.
- Managed in Python using `wandb.define_metric()` and logged with `run.log()`.
- Internally, metrics feed into HistoryRecords.
- Handled in Go by `runmetric.MetricHandler`.
- Summaries aggregate metric statistics.
- Step assignment and updates handled by `HistoryStepTracker` in the sender.

---

## Configuration (Settings & Config)

- **Settings**: Global environment/process-level configuration controlling operation mode, backend URLs, API keys, etc.
  - Represented by `wandb.sdk.Settings` class in Python and `settings.Settings` Go struct.
- **Config**: Per-run hyperparameter and experiment configuration, defined at run startup (via `wandb.init(config=...)`).
  - Stored as part of the run state and shared via ConfigRecords.
- Environment variables for configuration (e.g. `WANDB_ENTITY`, `WANDB_PROJECT`) are defined in `wandb/env.py`.
- Settings impact offline mode, resume behavior, and storage policies.

---

## IPC and Protocol Buffers

Communication between Python SDK and Go service uses gRPC and Protocol Buffers messages.

- The `Record`, `Result`, `Request`, and `Response` protobuf messages are defined in `wandb/proto/wandb_internal.proto`.
- Python SDK sends Records to the service, which sends back Results and Responses asynchronously.
- Messages are versioned to ensure forward and backward compatibility.
- IPC implements flow control and message queuing.

---

## W&B Backend API

- The backend GraphQL API is accessed via GraphQL clients:
  - Python uses internal API clients.
  - Go sends GraphQL requests via `graphql.Client` interface.
- Metadata about runs, artifacts, sweeps, users, projects are stored and queried here.
- Backend authentication is managed via API keys or tokens; managed by the `CredentialProvider`.

---

## W&B LEET TUI

- The **LEET TUI** (Terminal User Interface) is a terminal-based UI for inspecting runs, metrics, logs, and history data locally.
- Reads from `.wandb` files and displays metrics, system stats, and console output interactively.
- Supports data sources like LevelDB and Parquet local history readers.

---

## Diagram: Natural Language Terms to Code Entities (Python Side)

```mermaid
flowchart TD
  run["Run (concept)"] -->|implemented by| RunClass["wandb.sdk.wandb_run.Run"]
  RunClass -->|logs data via| logMethod["Run.log()"]
  RunClass -->|initializes via| initFunction["wandb.init()"]
  run -->|has config| ConfigObj["wandb.sdk.wandb_config.Config"]
  run -->|has summary| SummaryObj["wandb.sdk.wandb_summary.Summary"]
  run -->|handles artifacts| ArtifactClass["wandb.sdk.Artifact"]
  ArtifactClass -->|manages TTL| ArtifactTTL["wandb.sdk.artifacts.artifact_ttl.ArtifactTTL"]
  wandbInit["wandb.init()"] --> RunClass
  logCall["wandb.log()"] --> logMethod

  subgraph PythonSDK
    RunClass
    logMethod
    initFunction
    ConfigObj
    SummaryObj
    ArtifactClass
  end
```

Sources: `wandb/__init__.py` (lines 31-110, 82-105), `wandb/wandb_run.py`(5-8)(), `wandb/sdk/artifacts/artifact_ttl.py`(1-50)()

---

## Diagram: Natural Language Terms to Code Entities (Go Service Side)

```mermaid
flowchart TD
  sdk["Python SDK"] -->|sends Record messages| stream["Stream (core/internal/stream/stream.go)"]
  stream --> handler["Handler (core/internal/stream/handler.go)"]
  handler --> writer["Writer (transactionlog.Writer)"]
  writer --> sender["Sender (core/internal/stream/sender.go)"]
  sender --> backend["Backend Server (GraphQL + Storage)"]

  subgraph WandbCoreService
    stream
    handler
    writer
    sender
  end
```

Sources: `core/internal/stream/stream.go` (lines 40-180), `core/internal/stream/handler.go` (lines 50-160), `core/internal/stream/sender.go` (lines 40-200)

---

## Key Terms Summary Table

| Term            | Description                                                                                             | Related Code Entities & Files                                   |
|-----------------|-----------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| Run             | Single ML experiment execution. Lifecycle managed in Python `Run` class.                             | `wandb.sdk.wandb_run.Run`, `wandb/__init__.py` [31-120]()     |
| Record          | Protobuf message representing atomic run update, persisted in transaction log.                      | `wandb_internal.proto` [35-229]()                              |
| Stream          | Go service component managing asynchronous processing of run Records.                               | `core/internal/stream/stream.go` [40-180]()                    |
| Handler         | Non-blocking preprocessor of incoming `Work` from Records.                                          | `core/internal/stream/handler.go` [50-160]()                   |
| Sender          | Blocking uploader of files, artifacts, and data to backend.                                         | `core/internal/stream/sender.go` [40-200]()                    |
| Transaction Log | Persistent on-disk file storing sequential run records.                                             | Implemented in `transactionlog` package (invoked by Stream)    |
| Artifact        | Versioned datasets/models tracked by W&B. Managed in Python and Go with upload/download handling.  | `wandb.sdk.Artifact`, `core/pkg/artifacts` package             |
| Metric          | Numeric measurement logged during a run.                                                           | `wandb.define_metric()`, backend metric handler `runmetric`    |
| Config / Settings | Configuration governing run and session behavior. Environment variables in `wandb/env.py`.        | `wandb.sdk.Settings`, `wandb.sdk.wandb_config.Config`          |
| IPC             | Inter-process communication with protobuf messages between Python SDK and Go service.               | `wandb_internal.proto`, gRPC transport                         |
| Backend API     | GraphQL API servicing run metadata, artifacts, sweeps, user management.                             | Used via `graphql.Client` in Go service                         |
| LEET TUI        | Terminal UI for interactive run inspection and metrics exploration.                                | Implemented in `wandb leet` CLI tooling                         |

---

This glossary connects the high-level W&B concepts with the detailed codebase implementation, enabling efficient navigation and understanding of the core system.

---

Sources:  
- `wandb/__init__.py` [11-125]()  
- `wandb/wandb_run.py` [6-8]()  
- `wandb/proto/wandb_internal.proto` [1-229]()  
- `core/internal/stream/stream.go` [40-180]()  
- `core/internal/stream/handler.go` [50-160]()  
- `core/internal/stream/sender.go` [40-200]()  
- `wandb/env.py` [1-238]()