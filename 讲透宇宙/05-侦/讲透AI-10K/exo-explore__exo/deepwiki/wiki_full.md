# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PLATFORMS.md](PLATFORMS.md)
- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [packaging/pyinstaller/exo.spec](packaging/pyinstaller/exo.spec)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/shared/tests/test_namespace.py](src/exo/shared/tests/test_namespace.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to **exo**, a distributed AI inference system that connects multiple devices into a unified cluster for running large language models (LLMs) and image generation models [README.md:20-31](). It covers the fundamental architecture, core components, and basic execution flow of the system [README.md:20-31]().

Exo's core value proposition is the ability to run models larger than would fit on a single device by pooling memory and compute across a cluster. It achieves this through topology-aware auto-parallelism, supporting both pipeline and tensor parallelism, and specialized communication backends like RDMA over Thunderbolt [README.md:20-28]().

**Sources:** [README.md:8-31](), [src/exo/main.py:1-35]()

## System Overview

Exo is designed to pool computational resources from multiple machines—such as Mac Studios, MacBooks, and Linux PCs—into a single distributed inference cluster [README.md:20-39](). The system automatically discovers peer devices on the network, elects a master coordinator, determines optimal model placement across available hardware, and executes inference tasks [README.md:24-26]().

### High-Level Architecture

The system follows an event-sourced architecture where the `Master` node sequences all state changes into an indexed log that all `Worker` nodes apply to maintain a synchronized `State` [src/exo/master/main.py:122-171](), [src/exo/worker/main.py:140-169]().

#### System Component Map
This diagram bridges the conceptual roles with the primary code entities that implement them.

```mermaid
graph TB
    subgraph "User Interfaces"
        Dashboard["Dashboard<br/>(Svelte web app)<br/>dashboard/src/"]
        MacApp["macOS App<br/>(Swift/SwiftUI)<br/>app/EXO/"]
        RESTAPI["API<br/>(FastAPI)<br/>src/exo/api/main.py"]
    end
    
    subgraph "Orchestration Layer"
        Node["Node<br/>(src/exo/main.py)<br/>Central orchestrator"]
        Election["Election<br/>(src/exo/shared/election.py)<br/>Master selection"]
        Router["Router<br/>(src/exo/routing/router.py)<br/>libp2p messaging"]
    end
    
    subgraph "Control Plane (Master Role)"
        Master["Master<br/>(src/exo/master/main.py)<br/>_command_processor<br/>_event_processor"]
        Placement["PlacementEngine<br/>(src/exo/master/placement.py)<br/>place_instance()"]
        DownloadCoord["DownloadCoordinator<br/>(src/exo/download/coordinator.py)"]
    end
    
    subgraph "Data Plane (Worker Role)"
        Worker["Worker<br/>(src/exo/worker/main.py)<br/>plan_step() loop"]
        RunnerSupervisor["RunnerSupervisor<br/>(src/exo/worker/runner/supervisor.py)"]
        MLXRunner["MLX Runner<br/>(src/exo/worker/engines/mlx/...)<br/>Inference executor"]
    end
    
    Dashboard --> RESTAPI
    MacApp --> RESTAPI
    RESTAPI --> Master
    
    Node --> Election
    Node --> Master
    Node --> Worker
    Node --> Router
    
    Master --> Router
    Worker --> Router
    Master --> Placement
    
    Worker --> RunnerSupervisor
    RunnerSupervisor --> MLXRunner
```

**Key Capabilities:**
- **RDMA over Thunderbolt**: Supports RDMA via `rdma_ctl` and `ThunderboltBridgeService` for 99% reduction in latency on supported macOS hardware [README.md:20-25](), [src/exo/utils/info_gatherer/info_gatherer.py:213-221]().
- **Topology-Aware Parallelism**: Automatically splits models based on a real-time view of device resources and network bandwidth [README.md:26]().
- **OpenAI-Compatible API**: Supports OpenAI Chat Completions, Claude Messages, and Ollama APIs [README.md:29](), [src/exo/api/main.py:19-59]().
- **Event-Sourced State**: Uses `IndexedEvent` and disk event logs to ensure all nodes reconstruct an identical `State` [src/exo/master/main.py:122-155]().

**Sources:** [src/exo/main.py:37-153](), [src/exo/master/main.py:122-150](), [src/exo/worker/main.py:65-101](), [README.md:20-31]()

## Core Components

### Node: The Orchestration Root
The `Node` class in `src/exo/main.py` is the root orchestrator. It initializes the `Router`, `EventRouter`, `Election`, and depending on configuration, the `Master`, `Worker`, and `API` components [src/exo/main.py:76-160]().

- **Lifecycle**: The `Node.create()` method registers core topics like `GLOBAL_EVENTS`, `LOCAL_EVENTS`, `COMMANDS`, `ELECTION_MESSAGES`, `MEMBERSHIP`, and `DOWNLOAD_COMMANDS` [src/exo/main.py:109-115]().
- **Role Transition**: The election mechanism monitors cluster leadership changes [src/exo/main.py:82-84](). When a new master is elected, the node reconfigures its `EventRouter` and local components to reflect the new cluster topology [src/exo/main.py:102-122]().

**Sources:** [src/exo/main.py:76-160]()

### Election: Master Selection
Every node participates in the `Election` process defined in `src/exo/shared/election.py` [src/exo/main.py:82-84]().
- **Seniority**: Nodes can be configured with priority rules for master election [src/exo/main.py:82]().
- **Messages**: Nodes exchange `ElectionMessage` objects containing clocks, seniorities, and command tracking metadata to reach consensus on the cluster leader [src/exo/shared/election.py:1-50]().

**Sources:** [src/exo/main.py:76-84](), [src/exo/shared/election.py:1-50]()

### Master: Command Processing
The `Master` role (`src/exo/master/main.py`) is responsible for [src/exo/master/main.py:1-122]():
- **Command Handling**: Converting incoming `ForwarderCommand` entries (like `TextGeneration` or `CreateDeployment`) into system-wide events via `_command_processor` [src/exo/master/main.py:34-55]().
- **Event Indexing**: The `_event_processor` takes raw events, indexes them, and logs state transitions [src/exo/master/main.py:73]().
- **Placement**: Invokes placement logic (`place_instance`) to determine how to shard a model across the cluster based on the current `State` [src/exo/master/main.py:11-16]().

**Sources:** [src/exo/master/main.py:1-122]()

### Worker: Task Execution
The `Worker` role (`src/exo/worker/main.py`) executes the cluster's workload [src/exo/worker/main.py:90-112]():
- **Planning**: The `plan_step` loop continuously evaluates the current `State` and local runners to determine the next action [src/exo/worker/main.py:167]().
- **Process Isolation**: Manages `RunnerSupervisor` instances which spawn and monitor actual inference subprocesses [src/exo/worker/main.py:78-111]().
- **State Sync**: The `_event_applier` consumes indexed events and updates the local `State` using the shared `apply` function [src/exo/worker/main.py:19-20]().

**Sources:** [src/exo/worker/main.py:90-169]()

## Data Flow: Model Placement and Execution

When a user requests a model through the `API`, the following flow occurs:

#### Inference Initialization Flow
This diagram shows the transition from a user command to code-level tasks and events.

```mermaid
sequenceDiagram
    participant API as REST API (src/exo/api/main.py)
    participant Master as Master (src/exo/master/main.py)
    participant Placement as placement.py
    participant Worker as Worker (src/exo/worker/main.py)
    participant DC as DownloadCoordinator (src/exo/download/coordinator.py)

    API->>Master: Send ForwarderCommand(CreateDeployment)
    Master->>Placement: place_instance(model_id)
    Placement-->>Master: ShardAssignments
    Master->>Master: Emit InstanceCreated Event
    Note over Master, Worker: GLOBAL_EVENTS broadcast via Router
    Worker->>Worker: _event_applier updates State
    Worker->>Worker: plan_step() detects local shard
    Worker->>DC: Send ForwarderDownloadCommand(StartDownload)
    DC->>DC: shard_downloader.download()
    DC-->>Worker: NodeDownloadProgress (Event)
    Worker->>Worker: plan_step() -> CreateRunner
```

1. **Placement**: The `Master` receives a deployment or instance placement command [src/exo/master/main.py:34-55](). It analyzes the cluster topology and hardware memory [src/exo/master/tests/test_master.py:139-173]().
2. **Sharding**: The model is split into `ShardAssignments` across nodes [src/exo/master/tests/test_master.py:141-171]().
3. **Event Broadcast**: The `Master` emits an `InstanceCreated` or deployment event via the router [src/exo/master/tests/test_master.py:23-34]().
4. **Worker Action**: Each `Worker` observes the event through its event loop [src/exo/worker/main.py:167-168](). If its `NodeId` is assigned a shard, it triggers a download command to its local `DownloadCoordinator` [src/exo/worker/main.py:28]().
5. **Download Coordination**: The `DownloadCoordinator` manages the HuggingFace transfer pipeline and emits progress events [src/exo/worker/main.py:37]().
6. **Execution**: Once downloaded, the `Worker` proceeds to spawn runners (`CreateRunner`, `LoadModel`) to perform inference [src/exo/worker/main.py:49-60]().

**Sources:** [src/exo/master/main.py:34-90](), [src/exo/worker/main.py:23-60](), [src/exo/master/tests/test_master.py:139-191]()

## Supported Platforms and Technologies

| Category | Technologies |
| :--- | :--- |
| **Inference Backend** | MLX (Apple Silicon) [README.md:28]() |
| **Networking** | libp2p (via `exo_rs`), RDMA/Thunderbolt [README.md:25]() |
| **Parallelism** | Pipeline Parallelism, Tensor Parallelism [README.md:26-27]() |
| **API Protocols** | OpenAI Chat/Images/Responses, Anthropic Claude, Ollama [README.md:29]() |
| **Supported Hardware** | Apple Silicon (M3 Ultra, M4 Pro, M5, M4 Max) [PLATFORMS.md:5-8]() |

**Sources:** [README.md:20-31](), [PLATFORMS.md:1-10]()

## Model Management
Exo manages models using **Model Cards** [CONTRIBUTING.md:52-58]().
- **Discovery**: Built-in TOML cards define metadata such as `n_layers`, `hidden_size`, and `supports_tensor` [CONTRIBUTING.md:54-75]().
- **HuggingFace Integration**: Exo fetches models directly from HuggingFace Hub using robust download pipelines [CONTRIBUTING.md:56-64]().
- **Custom Models**: Users can add custom models via `POST /models/add`, saving custom model cards locally [docs/api.md:199-214]().

**Sources:** [CONTRIBUTING.md:51-106](), [docs/api.md:183-231]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [packaging/pyinstaller/exo.spec](packaging/pyinstaller/exo.spec)
- [src/exo/shared/constants.py](src/exo/shared/constants.py)
- [src/exo/shared/tests/test_namespace.py](src/exo/shared/tests/test_namespace.py)

</details>



This page provides an overview of how to get `exo` up and running on your devices, serving as a central hub linking to detailed guides on installation, first-run execution, and the macOS application. 

As a distributed AI inference system, `exo` connects multiple local or network-connected devices into a unified cluster [README.md:20](). Getting started involves setting up your environment and dependencies, launching the daemon, and optionally utilizing the macOS menu bar application for simplified management [README.md:73-77]().

For detailed installation instructions, see [Installation and Setup](#2.1). For a complete walkthrough of running your first inference workload, see [Running Your First Model](#2.2). If you are using macOS, see [Using the macOS Application](#2.3) for app-specific features and system integrations.

---

## Overview of Getting Started Flow

The following diagram bridges the high-level user entry points to the underlying core code entities responsible for system initialization.

**Diagram: User Entry Points to Code Entities**

```mermaid
graph TB
    subgraph "User Entry Points"
        CLI["CLI Command<br/>(uv run exo)"]
        Nix["Nix Flake<br/>(nix run .#exo)"]
        App["macOS App<br/>(EXO.app)"]
    end

    subgraph "Initialization Core [src/exo/main.py]"
        Args["Args.parse()<br/>(src/exo/main.py)"]
        Namespace["default_namespace()<br/>(src/exo/main.py)"]
        NodeCreate["Node.create()<br/>(src/exo/main.py)"]
    end

    CLI --> Args
    Nix --> Args
    App --> Args
    Args --> Namespace
    Namespace --> NodeCreate
```
Sources: [src/exo/shared/tests/test_namespace.py:39-49](), [README.md:73-89]()

---

## 2.1. Installation and Setup

`exo` can be installed and configured via multiple methods including pip, source code builds, and Nix environments. The system relies on standard environment variables and XDG base directories defined in `src/exo/shared/constants.py` to manage configuration files, data stores, model repositories, and logs.

Key environment variables and path configurations include:
- `EXO_HOME`: Overrides the default home directory configuration [src/exo/shared/constants.py:7-15]().
- `EXO_MODELS_DIRS`: Writable colon-separated directories for caching and storing downloaded model weights [src/exo/shared/constants.py:47-48]().
- `EXO_MODELS_READ_ONLY_DIRS`: Read-only model directories that are never written to or deleted from [src/exo/shared/constants.py:45-46]().

For complete installation steps, dependency requirements (such as `uv`, Rust nightly, and `macmon`), and path structures, see [Installation and Setup](#2.1).

Sources: [src/exo/shared/constants.py:7-58](), [CONTRIBUTING.md:7-34]()

---

## 2.2. Running Your First Model

Once installed, launching `exo` initializes the orchestrator node, discovers neighboring peers on the network, and exposes an OpenAI-compatible REST API [README.md:24-29](). Command-line arguments are processed via `Args.parse()` [src/exo/shared/tests/test_namespace.py:39-49](), while cluster isolation and discovery are governed by namespace configuration (`default_namespace()`) [src/exo/shared/tests/test_namespace.py:10-37]().

When a node starts up, it invokes `Node.create()` to spin up the underlying master, worker, router, and API subsystems. Users can then submit deployment specifications to split and run models across available hardware topologies.

For step-by-step instructions on launching nodes, cluster discovery, and executing inference requests, see [Running Your First Model](#2.2).

Sources: [src/exo/shared/tests/test_namespace.py:10-49](), [README.md:20-29]()

---

## 2.3. Using the macOS Application

For users on macOS (Sequoia 15.1 or later with Apple Silicon), `exo` provides a native menu bar application that simplifies cluster management and background execution [README.md:75-83](). The application integrates closely with macOS system services, offering visual controls for cluster namespaces, Hugging Face token configuration, and automated Thunderbolt networking setup.

The app architecture centers around components such as `ExoProcessController`, configuration views (`SettingsView`, `WelcomeView`), and background daemon supervisors, along with a dedicated uninstaller script.

For details on menu bar controls, network setup helpers, and app-specific configuration, see [Using the macOS Application](#2.3).

Sources: [README.md:75-99]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/darwin-build-fixes.patch](nix/darwin-build-fixes.patch)
- [pyproject.toml](pyproject.toml)
- [python/parts.nix](python/parts.nix)
- [rust/parts.nix](rust/parts.nix)
- [src/exo/shared/constants.py](src/exo/shared/constants.py)
- [uv.lock](uv.lock)

</details>



This page provides technical documentation for installing and configuring the `exo` distributed inference system. It covers multiple installation methods—including `pip`, source, and Nix—along with a deep dive into environment variables, filesystem conventions, and constants defined in the codebase.

## Purpose and Scope

This guide is intended for technical users and developers. It details:
- **Dependency Management**: How `uv`, `pip`, and `Nix` handle the polyglot codebase (Python, Rust, and TypeScript) [pyproject.toml:1-30](), [flake.nix:60-74]().
- **Environment Configuration**: Exhaustive documentation of constants and path resolutions in `src/exo/shared/constants.py` [src/exo/shared/constants.py:1-116]().
- **Filesystem Hierarchy**: Where models, logs, and configuration are stored across different operating systems [src/exo/shared/constants.py:10-89]().
- **Hardware-Specific Setup**: Apple Silicon (MLX/Metal) and Linux (CPU/CUDA) requirements [pyproject.toml:47-72](), [python/parts.nix:74-149]().

## Prerequisites and Platform Support

`exo` requires a modern development environment to build its polyglot components:

| Component | Requirement | Role | Code Reference |
| :--- | :--- | :--- | :--- |
| **Python** | `== 3.13.*` | Core logic and inference orchestration | [pyproject.toml:6](), [uv.lock:3]() |
| **uv** | `>= 0.8.6` | Fast Python package and environment management | [pyproject.toml:176]() |
| **Rust** | `stable/nightly` | Compiling `exo-rs` for high-performance networking | [pyproject.toml:18]() |
| **Node.js** | `>= 18` | Building the Svelte-based web dashboard | [justfile:28-33](), [flake.nix:165]() |

The system is explicitly configured for `darwin` (macOS) and `linux` platforms [pyproject.toml:178]():
- **macOS**: Optimized for Apple Silicon using the `mlx` framework and Metal toolchains [pyproject.toml:50-61](), [python/parts.nix:74-139]().
- **Linux**: Supports `mlx-cpu`, `mlx-cuda12`, and `mlx-cuda13` variants [pyproject.toml:62-72](), [python/parts.nix:140-149]().

Sources: [pyproject.toml:1-188](), [uv.lock:1-12](), [flake.nix:60-185](), [python/parts.nix:1-149]()

---

## Installation Methods

### 1. Installation from Source (Recommended for Developers)
Running from source allows for the most flexibility and is managed via `uv`.

```bash
git clone https://github.com/exo-explore/exo.git
cd exo
# Install all dependencies and build local workspace packages
uv sync --all-packages --extra mlx
# Build the web dashboard
just build-dashboard
# Run the application
uv run exo
```

Sources: [pyproject.toml:78-82](), [justfile:18-20,28-33,39]()

### 2. Nix-based Setup
For reproducible environments, `exo` provides a Flake-based setup that handles the complex interaction between Python, Rust, and macOS Metal toolchains via `flake.nix` and `python/parts.nix`.

```bash
nix develop
```

The Nix environment provides a `devShell` containing `python313`, `uv`, `rust`, `maturin`, `nodejs`, and platform-specific packages [flake.nix:144-183]().

Title: Nix Build Pipeline and Code Entities
```mermaid
graph TD
    F["flake.nix"] --> P["python/parts.nix"]
    F --> R["rust/parts.nix"]
    F --> D["dashboard/parts.nix"]

    P --> V["exo.passthru.evenv"]
    R --> B["exo-rs (craneLib.buildPackage)"]
    D --> S["dashboard (packages.prettier-svelte)"]

    B --> V
    V --> EXE["exo (packages.exo)"]
    S --> EXE

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class F,P,R,D,V,B,S,EXE code;
```
Sources: [flake.nix:68-73](), [python/parts.nix:46-65](), [rust/parts.nix:85-113]()

---

## Environment Variables and Configuration Constants

`exo` initializes its runtime parameters and filesystem paths through `src/exo/shared/constants.py`. These variables govern XDG directories, model storage tiers, and operational feature flags.

### Filesystem Paths (XDG & EXO_HOME)
Path resolution prioritizes `EXO_HOME` if set; otherwise, it adheres to XDG specifications on Linux and defaults to `~/.exo` on macOS and other platforms [src/exo/shared/constants.py:10-28]().

| Variable | Code Identifier | Default (macOS/Non-Linux) | Description |
| :--- | :--- | :--- | :--- |
| `EXO_HOME` | `_EXO_HOME_ENV` | `None` | Overrides the root directory for all `exo` data [src/exo/shared/constants.py:7-14]() |
| `XDG_CONFIG_HOME` | `EXO_CONFIG_HOME` | `~/.exo/` | Location for `config.toml` and node identity [src/exo/shared/constants.py:25]() |
| `XDG_DATA_HOME` | `EXO_DATA_HOME` | `~/.exo/` | Location for models, deployments, and event logs [src/exo/shared/constants.py:26]() |
| `XDG_CACHE_HOME` | `EXO_CACHE_HOME` | `~/.exo/` | Location for logs, temporary files, and traces [src/exo/shared/constants.py:27]() |

Sources: [src/exo/shared/constants.py:1-28]()

### Model Storage Configuration
`exo` supports multi-tier model storage, separating writable asset caches from read-only pools:
- **`EXO_DEFAULT_MODELS_DIR`**: Defaults to `EXO_DATA_HOME / "models"` or an override via `EXO_DEFAULT_MODELS_DIR` [src/exo/shared/constants.py:30-35]().
- **`EXO_MODELS_DIRS`**: Tuple of writable model directories, with `EXO_DEFAULT_MODELS_DIR` always prepended (unless marked read-only) [src/exo/shared/constants.py:47-56]().
- **`EXO_MODELS_READ_ONLY_DIRS`**: Colon-separated read-only directories parsed via `_parse_colon_dirs` that are never written to or deleted from [src/exo/shared/constants.py:38-42, 57]().

### Operational Feature Flags
| Variable | Code Identifier | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `EXO_ENABLE_IMAGE_MODELS` | `EXO_ENABLE_IMAGE_MODELS` | `bool` | `False` | Enables Flux/Diffusion image model support [src/exo/shared/constants.py:104-106]() |
| `EXO_OFFLINE` | `EXO_OFFLINE` | `bool` | `False` | Disables outbound HuggingFace network requests [src/exo/shared/constants.py:108]() |
| `EXO_TRACING_ENABLED` | `EXO_TRACING_ENABLED` | `bool` | `False` | Enables performance tracing for execution pipelines [src/exo/shared/constants.py:110]() |
| `EXO_MAX_CONCURRENT_REQUESTS` | `EXO_MAX_CONCURRENT_REQUESTS` | `int` | `8` | Limits simultaneous API requests [src/exo/shared/constants.py:114]() |

Sources: [src/exo/shared/constants.py:30-116]()

---

## Filesystem Hierarchy and Model Resolution

When models or artifacts are requested, `exo` queries the directory structures defined in `src/exo/shared/constants.py`.

Title: Model Resolution and Path Evaluation Flow
```mermaid
graph TD
    A["UserRequest"] --> B["_parse_colon_dirs"]
    B --> C["src/exo/shared/constants.py:EXO_MODELS_READ_ONLY_DIRS"]
    B --> D["src/exo/shared/constants.py:EXO_MODELS_DIRS"]
    
    C --> E["Check Read-Only Storage"]
    D --> F["Check Writable Storage"]
    
    E -->|Found| G["Return Read-Only Path"]
    E -->|Not Found| F
    F -->|Found| H["Return Writable Path"]
    F -->|Not Found| I["Trigger download_utils pipeline"]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,D,E,F,G,H,I code;
```
Sources: [src/exo/shared/constants.py:38-57]()

### Key Filesystem Entities
- **Node Identity**: `EXO_CACHE_HOME / "node_zid"` [src/exo/shared/constants.py:85]()
- **Configuration File**: `EXO_CONFIG_HOME / "config.toml"` [src/exo/shared/constants.py:86]()
- **Deployment Store**: `EXO_DATA_HOME / "deployments.json"` [src/exo/shared/constants.py:88]()
- **Event Logs**: `EXO_DATA_HOME / "event_log"` [src/exo/shared/constants.py:100]()
- **Runner Logs**: `EXO_RUNNER_STDOUT_LOG` and `EXO_RUNNER_STDERR_LOG` under `EXO_RUNNER_LOG_DIR` [src/exo/shared/constants.py:77-79]()

Sources: [src/exo/shared/constants.py:75-102]()

---

# Page: Running Your First Model

# Running Your First Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [packaging/pyinstaller/exo.spec](packaging/pyinstaller/exo.spec)
- [src/exo/__main__.py](src/exo/__main__.py)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/shared/tests/test_namespace.py](src/exo/shared/tests/test_namespace.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



This page walks through the technical mechanics of starting an `exo` node, configuring CLI arguments and namespaces, verifying peer discovery, creating deployments or instances, and executing your first inference request. It bridges user-facing workflows with the underlying code entities in `src/exo/main.py`, `src/exo/api/main.py`, and related modules.

---

## Starting Your First Node and CLI Configuration

To start an `exo` node from source, execute:

```bash
uv run exo
```

The application entrypoint parses command-line flags and environment variables via `Args.parse()` (which integrates namespace configuration such as `EXO_ZENOH_NAMESPACE` and legacy `EXO_LIBP2P_NAMESPACE` fallbacks through `default_namespace`) [src/exo/shared/tests/test_namespace.py:39-44](). The core orchestrator is the `Node` class, which initializes all subsystems asynchronously via `Node.create(args)` [src/exo/main.py:96-160]().

### Node Startup & Subsystem Initialization Flow

```mermaid
graph TB
    CLI["CLIInvocation<br/>(\"uv run exo\")"] --> ArgsParse["Args.parse()"]
    ArgsParse --> NodeCreate["Node.create(args)<br/>src/exo/main.py:96"]
    
    subgraph "Networking & Messaging"
        RouterCreate["Router.create()<br/>src/exo/main.py:103"] --> RegisterTopics["router.register_topic()<br/>src/exo/main.py:109"]
        RegisterTopics --> Topics["GLOBAL_EVENTS, LOCAL_EVENTS,<br/>STATE_SNAPSHOTS, COMMANDS,<br/>ELECTION_MESSAGES, MEMBERSHIP,<br/>DOWNLOAD_COMMANDS"]
    end
    
    subgraph "Core Subsystems"
        NodeCreate --> RouterCreate
        NodeCreate --> EventRouterInit["EventRouter<br/>src/exo/main.py:116"]
        NodeCreate --> MembershipInit["Membership<br/>src/exo/main.py:124"]
        NodeCreate --> DownloadCoordInit["DownloadCoordinator<br/>src/exo/main.py:138"]
        NodeCreate --> APIInit["API<br/>src/exo/api/main.py:149"]
        NodeCreate --> MasterInit["Master<br/>src/exo/main.py:175"]
        NodeCreate --> WorkerInit["Worker<br/>src/exo/main.py:195"]
    end

    NodeCreate --> TaskGroupRun["Node._tg (TaskGroup)<br/>src/exo/main.py:215-275"]
```

Sources: [src/exo/main.py:96-160](), [src/exo/shared/tests/test_namespace.py:39-44]()

### CLI Flags and Configuration Options
The `Node.create` initialization checks several key flags and options:
- `--api-port`: Configures the listening port for the FastAPI server (default: `52415`) [src/exo/main.py:98-99]().
- `--zenoh-port`: Sets the communication port for the Zenoh router stack [src/exo/main.py:106]().
- `--discovery-port`: Configures the peer discovery service port [src/exo/main.py:107]().
- `--no-downloads`: When set, instantiates `download_coordinator = None`, preventing weight downloading on this node [src/exo/main.py:136-146]().
- `--offline`: Disables remote HuggingFace network requests in the `DownloadCoordinator` [src/exo/main.py:143]().

Sources: [src/exo/main.py:96-160]()

---

## Automatic Peer Discovery and Namespace Configuration

Nodes running the same version and sharing a Zenoh namespace automatically discover each other over local networks without manual peer configuration [README.md:71](). 

The `Router` binds communication channels, while the `Membership` service (`src/exo/routing/membership.rs`) tracks node liveness states (`Alive`, `Resuming`, `Suspect`, `Gone`) [src/exo/main.py:124-129](). Topic messaging is organized across predefined channels:
- `GLOBAL_EVENTS`: Cluster-wide event stream managed by the master.
- `LOCAL_EVENTS`: Node-local events produced by workers.
- `STATE_SNAPSHOTS`: Periodic snapshots for syncing lagging nodes.
- `COMMANDS`: API and master command dispatches.
- `ELECTION_MESSAGES`: Leader election heartbeats and coordination.
- `MEMBERSHIP`: Peer reachability and heartbeat telemetry.
- `DOWNLOAD_COMMANDS`: Shard download orchestration.

### Verifying Cluster State
You can verify peer discovery and inspect the cluster topology by querying the REST API endpoint:
```bash
curl http://localhost:52415/state
```
This returns the serialized `State` object [src/exo/shared/types/state.py:39]() combining network topology, active node metrics, and running model instances.

Sources: [README.md:71](), [src/exo/main.py:103-129](), [docs/api.md:29-36]()

---

## Creating Deployments and Instances

To run a model, the cluster must establish a deployment or model instance via the API. Placement evaluates available hardware memory, backends, and network latency.

### 1. Creating an Instance via Placement
Send a request to place an instance:
```bash
curl -X POST http://localhost:52415/place_instance \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "mlx-community/Llama-3.2-1B-Instruct-4bit",
    "sharding": "Pipeline",
    "min_nodes": 1
  }'
```

The API handler passes this to the master's placement logic (`src/exo/master/placement.py`), which computes shard distributions and emits `DeploymentCreated` and `InstanceCreated` events [src/exo/master/tests/test_master.py:140-171]().

### 2. Awaiting Model Readiness
Because weights may need to be downloaded and loaded into inference runners, clients should await model readiness using the streaming endpoint:
```bash
curl "http://localhost:52415/instance/await?model_id=mlx-community/Llama-3.2-1B-Instruct-4bit&timeout_seconds=60"
```
The server checks `model_readiness()` [src/exo/shared/model_readiness.py:184-189]() and streams SSE messages indicating whether the instance is downloading, loading, or `ready` [docs/api.md:97-120]().

Sources: [src/exo/master/tests/test_master.py:140-171](), [src/exo/shared/model_readiness.py:184-189](), [docs/api.md:97-120]()

---

## Running Inference

Once model instances reach a `Ready` or `Running` state, inference requests can be sent via any API-compatible adapter (OpenAI, Claude, Ollama, or Responses) [README.md:29]().

### Inference Request Execution & Code Mapping

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API (src/exo/api/main.py)"
    participant Master as "Master (src/exo/master/main.py)"
    participant Worker as "Worker (src/exo/worker/main.py)"
    participant Supervisor as "RunnerSupervisor (src/exo/worker/runner/supervisor.py)"
    participant MLX as "MLX Engine Process"

    Client->>API: POST /v1/chat/completions
    API->>Master: ForwarderCommand(TextGeneration)
    Master->>Master: task_for_command() / Emits TaskCreated
    Master-->>Worker: Broadcast IndexedEvent (GLOBAL_EVENTS)
    
    Worker->>Worker: Worker.plan_step() picks up task
    Worker->>Supervisor: RunnerSupervisor.start_task(task)
    Supervisor->>MLX: Send IPC task payload
    
    loop Token Generation
        MLX->>Supervisor: Token chunks / SSE data
        Supervisor->>Worker: ChunkGenerated event
        Worker->>Master: LocalForwarderEvent
        Master->>API: GlobalForwarderEvent
        API->>Client: SSE Streaming Response
    end
```

Sources: [src/exo/api/main.py:37-59](), [src/exo/master/main.py:146-208](), [src/exo/worker/main.py:157-169]()

---

## Core Subsystem Responsibilities in First-Run

During your first run, four primary components orchestrate cluster behavior:
1. **`Master` (`src/exo/master/main.py`)**: Coordinates cluster state history, processes incoming commands, handles shard placement, and manages failover state replay [src/exo/master/main.py:1-125]().
2. **`Worker` (`src/exo/worker/main.py`)**: Evaluates local duties via `plan_step`, supervises isolated inference runner processes, and coordinates model weight downloads [src/exo/worker/main.py:157-169]().
3. **`DownloadCoordinator` (`src/exo/download/coordinator.py`)**: Manages safe HuggingFace model weight acquisition, verification manifests, and progress broadcasting (`NodeDownloadProgress`) [src/exo/download/coordinator.py:50-120]().
4. **`API` (`src/exo/api/main.py`)**: Serves the FastAPI application, exposes OpenAI/Ollama/Claude endpoints, and hosts the Svelte dashboard at port `52415` [src/exo/api/main.py:22-30](), [README.md:34]().

Sources: [src/exo/master/main.py:1-125](), [src/exo/worker/main.py:157-169](), [src/exo/download/coordinator.py:50-120](), [src/exo/api/main.py:22-30]()

---

# Page: Using the macOS Application

# Using the macOS Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/EXO/EXO/AppDelegate.swift](app/EXO/EXO/AppDelegate.swift)
- [app/EXO/EXO/EXOApp.swift](app/EXO/EXO/EXOApp.swift)
- [app/EXO/EXO/ExoProcessController.swift](app/EXO/EXO/ExoProcessController.swift)
- [app/EXO/EXO/Info.plist](app/EXO/EXO/Info.plist)
- [app/EXO/EXO/Models/HuggingFaceEndpoint.swift](app/EXO/EXO/Models/HuggingFaceEndpoint.swift)
- [app/EXO/EXO/Models/StartupPreferences.swift](app/EXO/EXO/Models/StartupPreferences.swift)
- [app/EXO/EXO/Models/WelcomeFlow.swift](app/EXO/EXO/Models/WelcomeFlow.swift)
- [app/EXO/EXO/Services/LocalNetworkChecker.swift](app/EXO/EXO/Services/LocalNetworkChecker.swift)
- [app/EXO/EXO/Views/MenuBarController.swift](app/EXO/EXO/Views/MenuBarController.swift)
- [app/EXO/EXO/Views/SettingsView.swift](app/EXO/EXO/Views/SettingsView.swift)
- [app/EXO/EXO/Views/SettingsWindowController.swift](app/EXO/EXO/Views/SettingsWindowController.swift)
- [app/EXO/EXO/Views/StartupDashboardOpener.swift](app/EXO/EXO/Views/StartupDashboardOpener.swift)
- [app/EXO/EXO/Views/WelcomeView.swift](app/EXO/EXO/Views/WelcomeView.swift)
- [app/EXO/EXO/Views/WelcomeWindowController.swift](app/EXO/EXO/Views/WelcomeWindowController.swift)
- [app/EXO/EXOTests/SaferDefaultsTests.swift](app/EXO/EXOTests/SaferDefaultsTests.swift)
- [app/EXO/EXOTests/StartupPreferencesTests.swift](app/EXO/EXOTests/StartupPreferencesTests.swift)
- [app/EXO/uninstall-exo.sh](app/EXO/uninstall-exo.sh)
- [tmp/set_rdma_network_config.sh](tmp/set_rdma_network_config.sh)

</details>



## Purpose and Scope

This page documents the native macOS application for `exo`, a Swift-based wrapper residing in `app/EXO/` that manages the lifecycle of a distributed AI cluster node [app/EXO/EXO/EXOApp.swift:13-105](). It covers system integration via the menu bar (`MenuBarController`), the `ExoProcessController` class governing the underlying Python process [app/EXO/EXO/ExoProcessController.swift:13-180](), network verification (`LocalNetworkChecker`) [app/EXO/EXO/Services/LocalNetworkChecker.swift:5-12](), preference management (`StartupPreferences`) [app/EXO/EXO/Models/StartupPreferences.swift:5-15](), and the system uninstaller script (`uninstall-exo.sh`) [app/EXO/uninstall-exo.sh:1-32]().

Sources: [app/EXO/EXO/EXOApp.swift:13-105](), [app/EXO/EXO/ExoProcessController.swift:13-180](), [app/EXO/EXO/Services/LocalNetworkChecker.swift:5-12](), [app/EXO/EXO/Models/StartupPreferences.swift:5-15](), [app/EXO/uninstall-exo.sh:1-32]()

## Overview and Application Architecture

The macOS application initializes through `EXOApp` conforming to Swift's `App` protocol [app/EXO/EXO/EXOApp.swift:13-105](). It provisions core observable services (`ExoProcessController`, `ClusterStateService`, `NetworkStatusService`, `LocalNetworkChecker`, `SparkleUpdater`, `ThunderboltBridgeService`) and presents a menu bar item via `MenuBarController` alongside a multi-tab configuration interface via `SettingsView` [app/EXO/EXO/EXOApp.swift:15-104](), [app/EXO/EXO/Views/SettingsView.swift:7-25]().

Title: "MacOSAppArchitectureBridge"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace:UI_and_Controllers"
        EXOApp["EXOApp"]
        MenuBarController["MenuBarController"]
        SettingsView["SettingsView"]
    end

    subgraph "CodeEntitySpace:Swift_Classes"
        ExoProcessController["ExoProcessController.swift"]
        ClusterStateService["ClusterStateService.swift"]
        LocalNetworkChecker["LocalNetworkChecker.swift"]
        StartupPreferences["StartupPreferences.swift"]
    end

    subgraph "CodeEntitySpace:Scripts_and_Config"
        UninstallScript["uninstall-exo.sh"]
        InfoPlist["Info.plist"]
    end

    EXOApp -->|"installs"| MenuBarController
    EXOApp -->|"exposes"| SettingsView
    EXOApp -->|"initializes"| ExoProcessController
    EXOApp -->|"polls_state"| ClusterStateService
    EXOApp -->|"validates_network"| LocalNetworkChecker
    EXOApp -->|"reads_preferences"| StartupPreferences
    SettingsView -->|"persists_via"| ExoProcessController
    UninstallScript -->|"cleans_up"| InfoPlist
```
Sources: [app/EXO/EXO/EXOApp.swift:13-105](), [app/EXO/EXO/ExoProcessController.swift:13-180](), [app/EXO/EXO/Views/SettingsView.swift:7-25](), [app/EXO/EXO/Models/StartupPreferences.swift:41-45](), [app/EXO/EXO/Views/MenuBarController.swift:13-50]()

## Process Management (`ExoProcessController`)

The `ExoProcessController` (@MainActor final class) oversees the execution and supervision of the `exo` Python process [app/EXO/EXO/ExoProcessController.swift:13-14](). It serializes configuration updates from SwiftUI views down to UserDefaults and Keychain storage [app/EXO/EXO/ExoProcessController.swift:58-124]().

### Lifecycle States and Error Tracking
The controller exposes a `Status` enum containing `.stopped`, `.starting`, `.running`, and `.failed(message: String)` [app/EXO/EXO/ExoProcessController.swift:17-35](). It tracks whether a crash occurred after successfully answering (`failedAfterRunning`) [app/EXO/EXO/ExoProcessController.swift:51-53]().

### Configuration Namespace and Environment Binding
Settings managed by `ExoProcessController` include:
- `customNamespace` mapped to `EXOCustomNamespace` [app/EXO/EXO/ExoProcessController.swift:6-67]()
- `hfToken` secured via `KeychainPassword` [app/EXO/EXO/ExoProcessController.swift:60-78]()
- `hfEndpoint` mapped to `EXOHFEndpoint` [app/EXO/EXO/ExoProcessController.swift:7-84]()
- `enableImageModels` mapped to `EXOEnableImageModels` [app/EXO/EXO/ExoProcessController.swift:8-91]()
- `offlineMode` mapped to `EXOOfflineMode` [app/EXO/EXO/ExoProcessController.swift:9-96]()
- `defaultModelsDir` mapped to `EXODefaultModelsDir` [app/EXO/EXO/ExoProcessController.swift:10-110]()
- `customEnvironmentVariables` mapped to `EXOCustomEnvironmentVariables` [app/EXO/EXO/ExoProcessController.swift:11-124]()

The aggregated settings are exposed through the `launchSettings` computed property as an `ExoLaunchSettings` instance [app/EXO/EXO/ExoProcessController.swift:127-139]().

Title: "ProcessControlAndSettingsDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:User_Settings"
        SettingsPane["SettingsPane (SwiftUI)"]
    end

    subgraph "CodeEntitySpace:ExoProcessController"
        Properties["@Published Properties (ExoProcessController.swift:62-124)"]
        Defaults["UserDefaults Storage"]
        Keychain["KeychainPassword Storage"]
        LaunchSettings["ExoLaunchSettings Struct"]
        Proc["Foundation.Process Execution"]
    end

    SettingsPane -->|"updates"| Properties
    Properties -->|"defaults.set()"| Defaults
    Properties -->|"HuggingFaceToken.save()"| Keychain
    Properties -->|"generates"| LaunchSettings
    LaunchSettings -->|"spawns"| Proc
```
Sources: [app/EXO/EXO/ExoProcessController.swift:6-140](), [app/EXO/EXO/Views/SettingsView.swift:7-25]()

## Network Configuration and Local Network Verification

To ensure robust node discovery across local subnets, the app incorporates a local network validation service and standard startup preferences [app/EXO/EXO/Services/LocalNetworkChecker.swift:5-12](), [app/EXO/EXO/Models/StartupPreferences.swift:5-15]().

### Local Network Checker
The `LocalNetworkChecker` class runs connectivity probes against the mDNS multicast address (`224.0.0.251:5353`) using `NWConnection` [app/EXO/EXO/Services/LocalNetworkChecker.swift:10-145](). 
- **Statuses**: `.unknown`, `.checking`, `.working`, and `.notWorking(reason: String)` [app/EXO/EXO/Services/LocalNetworkChecker.swift:12-49]().
- **Debouncing**: `accessIsOff(current:previous:)` ensures warnings are only flagged if two consecutive checks report access issues, preventing transient network startup flicker [app/EXO/EXO/Services/LocalNetworkChecker.swift:51-58]().

### Startup Preferences and Onboarding
`StartupPreferences` manages flags such as `openDashboardOnStartupKey`, `onboardingCompletedKey`, and `firstRunKey` [app/EXO/EXO/Models/StartupPreferences.swift:5-15](). It handles first-run welcome window presentation via `welcomeIsDue()` and checks translocated bundle execution via `isTranslocated(bundlePath:)` [app/EXO/EXO/Models/StartupPreferences.swift:52-149]().

Sources: [app/EXO/EXO/Services/LocalNetworkChecker.swift:5-145](), [app/EXO/EXO/Models/StartupPreferences.swift:5-149]()

## User Interface Components

The application UI is structured into modular SwiftUI views and AppKit controllers.

| Component Name | File Path | Role / Responsibility |
| -------------- | --------- | --------------------- |
| `EXOApp` | `app/EXO/EXO/EXOApp.swift` | Root scene orchestrating services, status objects, and `SettingsView` scene [app/EXO/EXO/EXOApp.swift:13-105]() |
| `SettingsView` | `app/EXO/EXO/Views/SettingsView.swift` | Tabbed settings interface containing General, Cluster, Models, and Advanced panes [app/EXO/EXO/Views/SettingsView.swift:7-25]() |
| `MenuBarController` | `app/EXO/EXO/Views/MenuBarController.swift` | AppKit-backed status item managing menu bar icon states, pulsing animations, and dropdown menus [app/EXO/EXO/Views/MenuBarController.swift:13-50]() |
| `StartupDashboardOpener` | `app/EXO/EXO/Views/StartupDashboardOpener.swift` | Automatically opens the web dashboard upon initial node readiness during manual launches [app/EXO/EXO/Views/StartupDashboardOpener.swift:8-51]() |

Sources: [app/EXO/EXO/EXOApp.swift:13-105](), [app/EXO/EXO/Views/SettingsView.swift:7-25](), [app/EXO/EXO/Views/MenuBarController.swift:13-50](), [app/EXO/EXO/Views/StartupDashboardOpener.swift:8-51]()

## System Integration and Uninstallation

The macOS app integrates with system mechanisms including Sparkle updates (configured via `Info.plist` with `SUFeedURL`) [app/EXO/EXO/Info.plist:5-10]() and complete cleanup routines [app/EXO/uninstall-exo.sh:1-32]().

### Uninstallation Script (`uninstall-exo.sh`)
The standalone shell script `uninstall-exo.sh` removes system artifacts created during operation:
1. **Daemon Unloading**: Boots out the `io.exo.networksetup` LaunchDaemon via `launchctl` [app/EXO/uninstall-exo.sh:113-121]().
2. **File Cleanup**: Removes LaunchDaemon plists, helper scripts at `/Library/Application Support/EXO/`, and log files [app/EXO/uninstall-exo.sh:123-158]().
3. **Network Restoration**: Switches network location back to `Automatic`, deletes the `exo` location, and recreates the `bridge0` interface for Thunderbolt services [app/EXO/uninstall-exo.sh:162-205]().
4. **Model Preservation**: Keeps downloaded weights under `~/.exo/models` by default, unless the `--delete-models` argument is explicitly passed [app/EXO/uninstall-exo.sh:7-13](), [app/EXO/uninstall-exo.sh:35-65]().

Sources: [app/EXO/EXO/Info.plist:5-10](), [app/EXO/uninstall-exo.sh:1-205]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



This page explains the fundamental architectural patterns that enable the `exo` distributed AI inference system. It covers the master-worker coordination model, event sourcing for state consistency, the topic-based messaging backbone, and major subsystem boundaries.

## Architectural Overview

`exo` implements a **distributed state machine** where multiple nodes coordinate to run large models across heterogeneous hardware devices. The architecture cleanly separates control plane operations (cluster coordination, consensus, task assignment) from data plane operations (model execution, tensor/pipeline parallelism).

### Core Components and Code Entities

```mermaid
graph TB
    subgraph "Node Process [src/exo/main.py]"
        Node["Node [src/exo/main.py:76]"]
        Router["Router [src/exo/routing/router.py]"]
        Worker["Worker [src/exo/worker/main.py:90]"]
        Master["Master [src/exo/master/main.py]"]
        Election["Election [src/exo/shared/election.py]"]
        Membership["Membership [src/exo/routing/membership.py]"]
        API["API [src/exo/api/main.py]"]
        DC["DownloadCoordinator [src/exo/download/coordinator.py]"]
    end
    
    subgraph "State & Event Definitions [src/exo/shared/]"
        State["State [src/exo/shared/types/state.py:31]"]
        Events["Event [src/exo/shared/types/events.py:222]"]
        Commands["Command [src/exo/shared/types/commands.py:152]"]
    end
    
    subgraph "Execution Layer"
        RunnerSupervisor["RunnerSupervisor [src/exo/worker/runner/supervisor.py]"]
    end
    
    Node --> Router
    Node --> Worker
    Node --> Master
    Node --> Election
    Node --> Membership
    Node --> API
    Node --> DC
    
    Worker --> State
    Master --> State
    API --> State
    
    Worker --> Events
    Master --> Events
    Master --> Commands
    
    Worker --> RunnerSupervisor
```

**Sources:** [src/exo/main.py:76-87](), [src/exo/worker/main.py:90-112](), [src/exo/master/main.py:1-62](), [src/exo/shared/types/state.py:31-72]()

### Key Architectural Principles

| Principle | Implementation | Code Pointer | Benefit |
|-----------|---------------|--------------|---------|
| **Event Sourcing** | All state changes are immutable `Event` objects indexed globally | [src/exo/shared/types/events.py:222-258]() | Strong eventual consistency across distributed nodes |
| **Command-Query Separation** | `Command`s represent asynchronous user/system intent; `Event`s represent facts | [src/exo/shared/types/commands.py:152-170]() | Clear separation of request lifecycle from side-effects |
| **Single Master Indexer** | One elected `Master` node assigns global monotonic indices to events | [src/exo/master/main.py:1-62]() | Total ordering enables deterministic state reconstruction |
| **State Replication** | Every node maintains a local `State` replica by folding the event stream | [src/exo/shared/apply.py:100-193]() | Local decision-making without blocking remote RPCs |
| **Process Isolation** | Inference execution runs in isolated child processes | [src/exo/worker/runner/supervisor.py]() | Fault isolation; GPU/metal runner crashes do not kill the node |

**Sources:** [src/exo/shared/apply.py:100-193](), [src/exo/shared/types/commands.py:152-170](), [src/exo/shared/types/events.py:222-258]()

---

## Major Systems & Subsystems

The `exo` runtime is composed of distinct subsystems working together over a topic-based messaging backbone. Detailed specifications are maintained in the following child pages:

1. **Node Orchestration** — Manages the lifecycle of the `Node` orchestrator, topic registration, and background tasks. For details, see [Node Orchestration](#3.1).
2. **Event Sourcing and State Management** — Explains `IndexedEvent`, state reduction via `apply()`, snapshots, and NACK recovery. For details, see [Event Sourcing and State Management](#3.2).
3. **Master and Worker Roles** — Details the `Master` command processor/indexer and the `Worker` plan loop and `RunnerSupervisor` pool. For details, see [Master and Worker Roles](#3.3).
4. **Election and Failover** — Covers the Paxos-style election protocol, heartbeats, session invalidation, and takeover behavior. For details, see [Election and Failover](#3.4).
5. **Membership and Quorum** — Discusses node reachability, tracking via `MembershipView`, quorum rules, and split-brain handling. For details, see [Membership and Quorum](#3.5).
6. **Deployments and Instance Lifecycle** — Explains `DeploymentSpec` revisions, crash-loop windows, tombstones, and how deployments map to `Instance` and `Runner` objects. For details, see [Deployments and Instance Lifecycle](#3.6).

**Sources:** [src/exo/main.py:76-130](), [src/exo/shared/apply.py:100-193](), [src/exo/worker/main.py:90-112]()

---

## Topic-Based Messaging Backbone

Communication across the cluster relies on a topic-based publish-subscribe mechanism built on top of Rust networking bindings (`exo_rs`). The `Router` registers and routes messages across several dedicated topics defined during node initialization [src/exo/main.py:109-115]():

| Topic | Description | Code Symbol |
|-------|-------------|-------------|
| **Global Events** | Master broadcasts indexed events (`IndexedEvent`) to all nodes | `topics.GLOBAL_EVENTS` |
| **Local Events** | Nodes send unindexed events (`LocalForwarderEvent`) to the master | `topics.LOCAL_EVENTS` |
| **State Snapshots** | Full cluster state snapshots sent to nodes catching up | `topics.STATE_SNAPSHOTS` |
| **Commands** | API and workers dispatch imperative `Command` requests to the master | `topics.COMMANDS` |
| **Election Messages** | Nodes negotiate master selection via `ElectionMessage` | `topics.ELECTION_MESSAGES` |
| **Membership** | Heartbeats and liveness updates tracked by membership views | `topics.MEMBERSHIP` |
| **Download Commands** | Master and worker coordinate model shard fetching | `topics.DOWNLOAD_COMMANDS` |

**Sources:** [src/exo/main.py:109-115](), [src/exo/routing/topics.py:1-15]()

---

## State and Event Flow

The sequence below illustrates how an API request is translated into a cluster command, indexed by the master, processed by a worker, and executed by an isolated runner.

```mermaid
sequenceDiagram
    participant API as API [src/exo/api/main.py]
    participant M as Master [src/exo/master/main.py]
    participant W as Worker [src/exo/worker/main.py]
    participant RS as RunnerSupervisor [src/exo/worker/runner/supervisor.py]

    Note over API: Client sends inference request
    API->>M: ForwarderCommand(TextGeneration) [src/exo/shared/types/commands.py]
    M->>M: _command_processor [src/exo/master/main.py:131]
    M->>M: Generate IndexedEvent(TaskCreated) [src/exo/shared/types/events.py]
    M->>W: Broadcast GLOBAL_EVENTS(IndexedEvent)
    
    W->>W: _event_applier calls apply() [src/exo/shared/apply.py:186]
    Note over W: Local State updated with new Task
    W->>W: plan_step() identifies local work [src/exo/worker/plan.py]
    W->>RS: dispatch_task(TextGeneration)
    
    RS->>RS: Execute in isolated process
    RS->>W: RunnerStatusUpdated(Running)
    W->>M: Send LOCAL_EVENTS(RunnerStatusUpdated)
```

**Sources:** [src/exo/master/main.py:131-180](), [src/exo/worker/main.py:157-190](), [src/exo/shared/apply.py:186-193]()

---

### Child Pages
*   [Node Orchestration](#3.1) — Lifecycle, component management, and topic registration.
*   [Event Sourcing and State Management](#3.2) — Deterministic state reduction, `IndexedEvent`, and apply logic.
*   [Master and Worker Roles](#3.3) — Cluster-wide indexing, planning, and runner supervision.
*   [Election and Failover](#3.4) — Master selection protocol and failover handling.
*   [Membership and Quorum](#3.5) — Node states, reachability timers, and quorum management.
*   [Deployments and Instance Lifecycle](#3.6) — Deployment specs, revisions, holds, and tombstones.

---

# Page: Node Orchestration

# Node Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/api.md](docs/api.md)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/routing/topics.py](src/exo/routing/topics.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



## Purpose and Scope

The `Node` class in `src/exo/main.py` serves as the central orchestrator for an exo instance. It manages the lifecycle of all major system components: `Router`, `EventRouter`, `Membership`, `Worker`, `Master`, `API`, `Election`, and `DownloadCoordinator`. The `Node` is responsible for initializing these components, wiring their communication via topic-based messaging, and managing dynamic role transitions (promoting or demoting the local `Master` instance) based on cluster-wide election results.

For information about the event sourcing architecture that nodes participate in, see [Event Sourcing and State Management](3.2). For details about Master and Worker responsibilities, see [Master and Worker Roles](3.3). For election protocol specifics, see [Election and Failover](3.4). For node membership tracking, see [Membership and Quorum](3.5).

## The Node Class Structure

The `Node` is a dataclass that composes the primary functional units of the system. While every node participates in the `Election`, `Membership`, and `Router` systems, other components like the `Worker` or `API` can be disabled via configuration.

Node Orchestration Component Map:
```mermaid
graph TB
    Node["Node<br/>(src/exo/main.py)"]
    
    Node --> Router["router: Router<br/>(src/exo/routing/router.py)"]
    Node --> EventRouter["event_router: EventRouter<br/>(src/exo/routing/event_router.py)"]
    Node --> Membership["membership: Membership<br/>(src/exo/routing/membership.py)"]
    Node --> DC["download_coordinator:<br/>DownloadCoordinator | None"]
    Node --> Worker["worker: Worker | None"]
    Node --> Election["election: Election"]
    Node --> Master["master: Master | None"]
    Node --> API["api: API | None"]
    Node --> EResult["election_result_receiver:<br/>Receiver[ElectionResult]"]
    
    subgraph "Core Infrastructure"
        Router
        EventRouter
        Membership
        Election
        EResult
    end
    
    subgraph "Functional Roles"
        DC
        Worker
        Master
        API
    end
```

**Component Roles and Optionality:**

| Component | Required | Controlled By | Purpose |
|-----------|----------|---------------|---------|
| `router` | Yes | Always | Low-level transport and topic management [src/exo/main.py:77]() |
| `event_router` | Yes | Always | Manages event sequencing and session-based message routing [src/exo/main.py:78]() |
| `membership` | Yes | Always | Tracks node liveness states (Alive, Suspect, Gone) [src/exo/main.py:79]() |
| `election` | Yes | Always | Implements the leader election protocol [src/exo/main.py:82]() |
| `download_coordinator`| No | `args.no_downloads` | Manages HF downloads and shard verification [src/exo/main.py:80]() |
| `worker` | No | `args.no_worker` | Manages local `RunnerSupervisor` and inference execution [src/exo/main.py:81]() |
| `master` | No | Election Result | Processes `Command` objects into `IndexedEvent` logs [src/exo/main.py:84]() |
| `api` | No | `args.spawn_api` | FastAPI server for OpenAI/Ollama compatibility [src/exo/main.py:85]() |

**Sources:** [src/exo/main.py:76-86]()

## Component Initialization and Topic Registration

The `Node.create()` method performs the wiring of the system. It registers the node on specific topics and establishes the data flow between components using `Sender` and `Receiver` channels.

### Topic-Based Messaging Backbone

The `Router` registers seven core topics that define the cluster's communication surface:

| Topic Name | Code Symbol | Description |
|------------|-------------|-------------|
| `GLOBAL_EVENTS` | `topics.GLOBAL_EVENTS` | Master-indexed events broadcast to all nodes [src/exo/main.py:109]() |
| `LOCAL_EVENTS` | `topics.LOCAL_EVENTS` | Un-indexed events sent from Workers to the Master [src/exo/main.py:110]() |
| `STATE_SNAPSHOTS` | `topics.STATE_SNAPSHOTS` | Full state dumps sent to late-joining nodes [src/exo/main.py:111]() |
| `COMMANDS` | `topics.COMMANDS` | External requests (inference, placement) sent to the Master [src/exo/main.py:112]() |
| `ELECTION_MESSAGES`| `topics.ELECTION_MESSAGES`| Protocol messages for the `Election` component [src/exo/main.py:113]() |
| `MEMBERSHIP`| `topics.MEMBERSHIP`| Local membership state change notifications [src/exo/main.py:114]() |
| `DOWNLOAD_COMMANDS`| `topics.DOWNLOAD_COMMANDS`| Commands targeting the `DownloadCoordinator` [src/exo/main.py:115]() |

**Sources:** [src/exo/main.py:109-115](), [src/exo/routing/topics.py:44-55]()

### Component Wiring Diagram

This diagram maps the data flow between the orchestrator's components and the underlying messaging topics.

```mermaid
graph LR
    subgraph "External/Network"
        T_GE["GLOBAL_EVENTS (topics.GLOBAL_EVENTS)"]
        T_LE["LOCAL_EVENTS (topics.LOCAL_EVENTS)"]
        T_CMD["COMMANDS (topics.COMMANDS)"]
        T_DL["DOWNLOAD_COMMANDS (topics.DOWNLOAD_COMMANDS)"]
        T_MEM["MEMBERSHIP (topics.MEMBERSHIP)"]
    end

    subgraph "Node Components"
        API["API (src/exo/api/main.py)"]
        Worker["Worker (src/exo/worker/main.py)"]
        Master["Master (src/exo/master/main.py)"]
        DC["DownloadCoordinator (src/exo/download/coordinator.py)"]
        ER["EventRouter (src/exo/routing/event_router.py)"]
        Mem["Membership (src/exo/routing/membership.py)"]
    end

    API -- "send(TextGeneration)" --> T_CMD
    Worker -- "send(NodeGatheredInfo)" --> T_LE
    T_CMD -- "receive()" --> Master
    T_LE -- "receive()" --> Master
    Master -- "send(IndexedEvent)" --> T_GE
    T_GE -- "receive()" --> ER
    ER -- "receiver()" --> Worker
    ER -- "receiver()" --> API
    Worker -- "send(StartDownload)" --> T_DL
    T_DL -- "receive()" --> DC
    T_MEM -- "receive()" --> Mem
```

**Sources:** [src/exo/main.py:109-159](), [src/exo/master/main.py:40-90](), [src/exo/worker/main.py:90-110](), [src/exo/download/coordinator.py:50-55]()

## Component Lifecycle and `_elect_loop`

The `Node.run()` method starts all components concurrently within an `anyio.TaskGroup`. A critical part of this lifecycle is the `_elect_loop`, which reacts to `ElectionResult` messages to manage the node's role in the cluster.

### Election Lifecycle Flow

The `_elect_loop` handles the transition of a node between "Follower" and "Master" states. When a new master is elected (indicated by `result.is_new_master`), the node must reset its internal state to align with the new session.

```mermaid
sequenceDiagram
    participant E as Election (src/exo/shared/election.py)
    participant NL as Node._elect_loop (src/exo/main.py)
    participant ER as EventRouter (src/exo/routing/event_router.py)
    participant M as Master (src/exo/master/main.py)
    participant W as Worker (src/exo/worker/main.py)

    E->>NL: ElectionResult(is_new_master=True, session_id=S2)
    Note over NL: New Master detected
    NL->>ER: shutdown()
    NL->>NL: Re-create EventRouter(S2)
    
    alt result.master_node_id == self.node_id
        Note over NL: I am the new Master
        NL->>M: Start Master component
    else
        Note over NL: Other node is Master
        NL->>M: shutdown() (if running)
    end

    NL->>W: shutdown()
    NL->>W: Re-create Worker(S2)
    NL->>W: start_soon(worker.run)
```

**Sources:** [src/exo/main.py:180-249](), [src/exo/shared/election.py:128-139]()

### Key Lifecycle Behaviors:
1.  **Event Consistency:** On a new master election, the `EventRouter` is replaced to ensure buffers are cleared and ready for a new sequence of indices starting from the new `SessionId`.
2.  **Master Promotion/Demotion:** If the local node is elected master, it instantiates the `Master` component. If another node wins, any existing local `Master` is shut down.
3.  **Worker Reset:** The `Worker` is re-created or its channels reset on a new master election to ensure it synchronizes its local `State` against the new master's event log.
4.  **API Synchronization:** The `API` component's receivers are updated to ensure it receives events from the correct `EventRouter` instance following a session change.

**Sources:** [src/exo/main.py:180-249]()

## Graceful Shutdown

The `Node` manages a clean exit by capturing `SIGINT` and `SIGTERM` signals. The `shutdown()` method triggers the cancellation of the primary `TaskGroup`, which propagates to all sub-components.

-   **Worker Shutdown:** Closes its event and command senders and shuts down all managed `RunnerSupervisor` processes [src/exo/worker/main.py:119-128]().
-   **Master Shutdown:** Closes event/command channels [src/exo/master/main.py:161-166]().
-   **DownloadCoordinator Shutdown:** Cancels all active download tasks and closes its command receiver [src/exo/download/coordinator.py:149-158]().

**Sources:** [src/exo/main.py:172-179](), [src/exo/worker/main.py:119-128](), [src/exo/master/main.py:161-166](), [src/exo/download/coordinator.py:149-158]()

---

# Page: Event Sourcing and State Management

# Event Sourcing and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/routing/event_router.py](src/exo/routing/event_router.py)
- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/tests/test_apply/test_apply_runner_deleted.py](src/exo/shared/tests/test_apply/test_apply_runner_deleted.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/tests/test_tagged_unions.py](src/exo/shared/tests/test_tagged_unions.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/utils/pydantic_ext.py](src/exo/utils/pydantic_ext.py)

</details>



## Purpose and Scope

This document details EXO's event-sourced architecture, which guarantees that all nodes in a cluster maintain a consistent replica of the system state through globally ordered, immutable event logs. It covers the distinction between `Command` and `Event` types, the Master's event indexing mechanism, the pure application logic in `event_apply()` and `apply()`, state snapshots, network reordering and NACK recovery via `EventRouter` and `OrderedBuffer`, and efficient JSON serialization using custom Pydantic tagged unions (`TaggedModel` and `ByTag`).

---

## Commands vs Events

EXO strictly separates imperative intent from historical facts:

| Concept | Definition | Key Classes / Types | Direction |
|---------|-----------|---------------------|-----------|
| **Command** | An imperative request to alter system state or execute a task. | `Command`, `TextGeneration`, `CreateDeployment`, `RequestEventLog` [src/exo/shared/types/commands.py:152-170]() | API / Worker → Master |
| **Event** | An immutable, historical fact recording a state transition that has occurred. | `Event`, `TaskCreated`, `InstanceCreated`, `DeploymentCreated` [src/exo/shared/types/events.py:222-252]() | Master → All Nodes |

Commands are sent to the Master over the `COMMANDS` message bus, processed, and transformed into indexed events (`IndexedEvent`), which are then broadcast across the cluster to update local state replicas.

Sources: [src/exo/shared/types/commands.py:152-170](), [src/exo/shared/types/events.py:222-252]()

---

## Event Flow Architecture

The following diagram bridges natural language concepts to the underlying code entities responsible for processing commands, indexing events, and updating state replicas.

### System Flow: From Command to State Replicas

```mermaid
graph TB
    subgraph "API and Worker Space"
        API["FastAPI / WorkerNode"]
        CmdRecv["_command_processor"]
    end
    
    subgraph "Master Indexer Space"
        Indexer["_event_processor"]
        DiskLog["DiskEventLog"]
    end
    
    subgraph "State Application Space"
        EventRouter["EventRouter._run_ext_in"]
        ApplyFn["shared/apply.py: event_apply() / apply()"]
        StateModel["State dataclass"]
    end
    
    API -->|"ForwarderCommand"| CmdRecv
    CmdRecv -->|"Produces Event"| Indexer
    Indexer -->|"Assigns idx & Indexing"| DiskLog
    Indexer -->|"Broadcast IndexedEvent"| EventRouter
    EventRouter -->|"Ordered IndexedEvent"| ApplyFn
    ApplyFn -->|"Returns New State"| StateModel
```

**Event Flow Process:**
1. **Command Reception**: The Master receives inbound commands (`ForwarderCommand`) via `_command_processor` [src/exo/shared/types/commands.py:173-176]().
2. **Global Indexing**: The Master's `_event_processor` assigns a globally unique, monotonically increasing integer index (`idx`) to each event, wrapping it in an `IndexedEvent` [src/exo/shared/types/events.py:255-258]().
3. **Broadcast & Buffering**: Nodes ingest the broadcast through `EventRouter`, which uses `OrderedBuffer` to sequence events [src/exo/routing/event_router.py:59-61]().
4. **State Transition**: Ordered events are passed to `apply()` in `shared/apply.py`, producing a new immutable `State` instance [src/exo/shared/apply.py:186-193]().

Sources: [src/exo/shared/types/commands.py:173-176](), [src/exo/shared/types/events.py:255-258](), [src/exo/routing/event_router.py:59-61](), [src/exo/shared/apply.py:186-193]()

---

## The State Dataclass and Topology Snapshots

Every node maintains an immutable `State` instance (`src/exo/shared/types/state.py`) representing cluster ground truth at a specific event index (`last_event_applied_idx`) [src/exo/shared/types/state.py:31-54]().

### State Model Structure

```mermaid
classDiagram
    class State {
        +instances: Mapping[InstanceId, Instance]
        +runners: Mapping[RunnerId, RunnerStatus]
        +downloads: Mapping[NodeId, Sequence[DownloadProgress]]
        +tasks: Mapping[TaskId, Task]
        +topology: Topology
        +last_event_applied_idx: int
        +node_memory: Mapping[NodeId, MemoryUsage]
        +custom_model_cards: Mapping[ModelId, ModelCard]
        +deployments: Mapping[DeploymentId, Deployment]
        +_encode_topology()
        +_deserialize_topology()
    }
```

- **Immutability & Pydantic Config**: `State` inherits from `FrozenModel`, using `alias_generator=to_camel` and `extra="forbid"` [src/exo/shared/types/state.py:39-46]().
- **Topology Serialization**: Because `Topology` graphs cannot be serialized directly to JSON, Pydantic field validators and serializers (`_encode_topology` and `_deserialize_topology`) transparently convert `Topology` to and from immutable `TopologySnapshot` objects [src/exo/shared/types/state.py:80-100]().

Sources: [src/exo/shared/types/state.py:31-100]()

---

## Event Application Logic (`apply()` and `event_apply()`)

State transitions are driven exclusively by `event_apply()` and `apply()` located in `src/exo/shared/apply.py` [src/exo/shared/apply.py:100-193]().

### Application Pipeline

```python
def apply(state: State, event: IndexedEvent) -> State:
    if state.last_event_applied_idx != event.idx - 1:
        logger.warning(
            f"Expected event {state.last_event_applied_idx + 1} but received {event.idx}"
        )
    assert state.last_event_applied_idx == event.idx - 1
    new_state: State = event_apply(event.event, state)
    return new_state.model_copy(update={"last_event_applied_idx": event.idx})
```

- **Strict Sequencing Assertions**: `apply()` validates that incoming events are strictly contiguous (`event.idx == state.last_event_applied_idx + 1`) [src/exo/shared/apply.py:186-192]().
- **Event Dispatch**: `event_apply()` pattern-matches over all concrete `Event` subclasses (`InstanceCreated`, `DeploymentCreated`, `TaskStatusUpdated`, `NodeTimedOut`, etc.), returning a newly copied `State` instance [src/exo/shared/apply.py:100-184](). Pass-through events (like `TestEvent` or `ChunkGenerated`) return the state unmodified [src/exo/shared/apply.py:102-111]().

Sources: [src/exo/shared/apply.py:100-193]()

---

## Ordered Delivery, Gap Detection, and NACK Recovery

Because events travel across an asynchronous network, gaps or out-of-order deliveries can occur. The `EventRouter` (`src/exo/routing/event_router.py`) coordinates message sequencing.

### Sequence Diagram: Gap Detection and NACK Recovery

```mermaid
sequenceDiagram
    participant Master
    participant Router as "EventRouter"
    participant Buffer as "OrderedBuffer"

    Master->>Router: GlobalForwarderEvent(idx=10)
    Router->>Buffer: ingest(10)
    Buffer->>Router: drain_indexed() -> [10]
    
    Note over Router: Network packet loss for idx=11
    
    Master->>Router: GlobalForwarderEvent(idx=12)
    Router->>Buffer: ingest(12)
    Buffer->>Router: drain_indexed() -> [] (Gap detected!)
    
    Router->>Master: RequestEventLog(since_idx=11, snapshot=True)
    Master->>Router: StateSnapshot & missing events
    Router->>Buffer: ingest(11), ingest(12)
    Buffer->>Router: drain_indexed() -> [11, 12]
```

- **OrderedBuffer**: Inbound events are fed into an `OrderedBuffer` (`src/utils/event_buffer.py`) which holds out-of-order items until contiguous indices can be drained [src/exo/routing/event_router.py:59-61]().
- **Session Switching**: When following a new master via `switch_session()`, the router clears delivery tracking, sets `_awaiting_snapshot = True`, and requests a fresh `StateSnapshot` to re-synchronize state without replaying stale history [src/exo/routing/event_router.py:120-137]().

Sources: [src/exo/routing/event_router.py:48-137]()

---

## Serialization, Tagged Unions, and Performance Optimization

Because nodes stream high volumes of events and tokens (especially during text generation), standard Pydantic union validation can become a severe bottleneck. EXO solves this using custom tagged union metaclasses (`src/exo/utils/pydantic_ext.py`) [src/exo/utils/pydantic_ext.py:28-73]().

### Tagged Union Mechanics

```mermaid
graph TB
    subgraph "Code Entity Space"
    TaggedModel["TaggedModel (FrozenModel)"]
    ByTag["ByTag() Metaclass"]
    TagFunc["_tag(value) discriminator"]
    GlobalEvents["GLOBAL_EVENTS topic serializer"]
    end

    GlobalEvents -->|"Raw JSON bytes"| TagFunc
    TagFunc -->|"Inspects single dict key"| ByTag
    ByTag -->|"Directly targets subclass"| TaggedModel
```

- **`TaggedModel`**: Serializes Pydantic models wrapped in a single-key dictionary matching their class name (`{"InstanceCreated": {...}}`) [src/exo/utils/pydantic_ext.py:28-44]().
- **`ByTag`**: Implements custom Pydantic core schemas (`tagged_union_schema`) using `_tag` as a fast discriminator [src/exo/utils/pydantic_ext.py:46-73](). Instead of falling back to trial-and-error validation across all 22+ event types (which degrades streaming performance significantly), Pydantic directly selects the correct class by inspecting the dictionary key [src/exo/utils/pydantic_ext.py:46-54]().
- **Testing**: Test suites in `src/exo/shared/tests/test_tagged_unions.py` verify that tag-based deserialization is orders of magnitude faster and correctly catches malformed payloads [src/exo/shared/tests/test_tagged_unions.py:53-129]().

Sources: [src/exo/utils/pydantic_ext.py:28-73](), [src/exo/shared/tests/test_tagged_unions.py:53-129]()

---

# Page: Master and Worker Roles

# Master and Worker Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/api/tests/test_request_images_sent.py](src/exo/api/tests/test_request_images_sent.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/shared/model_readiness.py](src/exo/shared/model_readiness.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)
- [src/exo/worker/plan.py](src/exo/worker/plan.py)
- [src/exo/worker/tests/constants.py](src/exo/worker/tests/constants.py)
- [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py](src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py](src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py)
- [src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py](src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py)
- [src/exo/worker/tests/unittests/test_plan/test_warmup.py](src/exo/worker/tests/unittests/test_plan/test_warmup.py)
- [src/exo/worker/tests/unittests/test_request_images.py](src/exo/worker/tests/unittests/test_request_images.py)

</details>



This page details the implementation, responsibilities, and data flow of the `Master` and `Worker` components within `exo`'s distributed inference architecture [src/exo/main.py:36-50](). While every participating node in the cluster instantiates both a Worker and the capability to run a Master, only one node's Master is active at any given time, coordinated via the distributed election mechanism [src/exo/main.py:82-84]().

---

## 1. Role Overview & Architecture

The system decouples cluster coordination from task execution using an event-sourced command pattern [src/exo/master/main.py:122-149](), [src/exo/worker/main.py:90-115]().

- **Master (`Master`)**: Responsible for command ingestion (`_command_processor`), event ordering and indexing (`_event_processor`), and cluster-wide resource reconciliation [src/exo/master/main.py:122-149]().
- **Worker (`Worker`)**: Responsible for applying state updates (`_event_applier`), executing local inference and download tasks via `plan()` (`src/exo/worker/plan.py`), and supervising inference subprocesses (`RunnerSupervisor`) [src/exo/worker/main.py:110-169]().

```mermaid
graph TB
    subgraph "Code Entity Space: Master Node"
        Master["Master (src/exo/master/main.py)"]
        CmdProc["_command_processor()"]
        EvtProc["_event_processor()"]
        MasterState["State (src/exo/shared/types/state.py)"]
    end

    subgraph "Code Entity Space: Worker Node"
        Worker["Worker (src/exo/worker/main.py)"]
        PlanStep["plan_step() / plan() (src/exo/worker/plan.py)"]
        EventApplier["_event_applier()"]
        RunnerSup["RunnerSupervisor (src/exo/worker/runner/supervisor.py)"]
    end

    CmdProc -->|"Emits Unindexed Events"| EvtProc
    EvtProc -->|"IndexedEvent (GLOBAL_EVENTS)"| EventApplier
    EventApplier -->|"apply()"| MasterState
    PlanStep -->|"Yields Task"| RunnerSup
    RunnerSup -->|"LocalForwarderEvent"| EvtProc
```
**Sources:** [src/exo/master/main.py:122-149](), [src/exo/worker/main.py:110-169](), [src/exo/worker/plan.py:46-95]()

---

## 2. Master Responsibilities

The `Master` class (`src/exo/master/main.py`) operates as the central authority for translating user requests into indexed cluster events.

### Command Processing via `_command_processor`
Incoming cluster commands (`ForwarderCommand`) arrive over the `COMMANDS` topic [src/exo/main.py:112]`. The `_command_processor` validates these commands against current cluster topology and state, producing unindexed domain events [src/exo/master/main.py:171-303](). For example, a `CreateDeployment` command triggers placement computation via `place_instance()` and results in an `InstanceCreated` event [src/exo/master/main.py:218-228]().

### Event Indexing via `_event_processor`
To guarantee total event ordering across all nodes, the `_event_processor` ingests `LocalForwarderEvent` messages from workers using a `MultiSourceBuffer` [src/exo/master/main.py:145](). It assigns a strict monotonic integer index (`IndexedEvent`), persists it to disk via `DiskEventLog`, and broadcasts it globally as a `GlobalForwarderEvent` on the `GLOBAL_EVENTS` topic [src/exo/main.py:146]().

### Cluster Cleanup and Reconciliation
The master runs a periodic background planning loop defined by `PLAN_INTERVAL = 1.0` seconds [src/exo/master/main.py:125](). It inspects node liveness via the `MembershipView`, cleaning up orphaned instances or emitting `NodeTimedOut` and `NodeLeft` events when nodes drop out of communication range [src/exo/master/main.py:305-324]().

**Sources:** [src/exo/master/main.py:122-324](), [src/exo/shared/types/commands.py:1-180]()

---

## 3. Worker Responsibilities

The `Worker` class (`src/exo/worker/main.py`) acts as the execution agent on each node.

### Event Application via `_event_applier`
Workers subscribe to the `GLOBAL_EVENTS` topic. The asynchronous `_event_applier` loop consumes incoming `IndexedEvent` wrappers and passes them to the state reduction function `apply(state, event)` to keep local state synchronized with the master [src/exo/worker/main.py:140-144](), [src/exo/shared/apply.py:15-16]().

### The `plan()` Decision Tree (`plan_step`)
Every worker runs a continuous `plan_step` loop that evaluates local runners, global download states, and pending tasks against the current `State` [src/exo/worker/main.py:112](), [src/exo/worker/plan.py:46-95](). The pure function `plan()` returns the highest-priority `Task` required to reconcile reality with desired state:

```mermaid
graph TD
    subgraph "Code Entity Space: plan() Decision Tree (src/exo/worker/plan.py)"
        Start["plan() entry"] --> Cancel["_cancel_tasks()"]
        Cancel --> Kill["_kill_runner()"]
        Kill --> Create["_create_runner()"]
        Create --> Download["_model_needs_download()"]
        Download --> Backend["_init_distributed_backend()"]
        Backend --> Load["_load_model()"]
        Load --> Warmup["_ready_to_warmup()"]
        Warmup --> Pending["_pending_tasks()"]
    end
```
**Sources:** [src/exo/worker/plan.py:46-95](), [src/exo/worker/main.py:112]()

### Local Component Management
- **InfoGatherer**: Periodically samples hardware telemetry (RAM, backends, network reachability) and emits `NodeGatheredInfo` [src/exo/worker/main.py:160-166](), [src/exo/utils/info_gatherer/info_gatherer.py:1-73]().
- **RunnerSupervisor**: Manages the lifecycle of isolated inference subprocesses, handling bootstrap, inter-process communication (IPC) channels, and crash recovery [src/exo/worker/runner/supervisor.py:1-100]().
- **DownloadCoordinator**: Coordinates model weight fetching from HuggingFace, tracking progress via `NodeDownloadProgress` [src/exo/download/coordinator.py:50-146]().

**Sources:** [src/exo/worker/main.py:90-169](), [src/exo/worker/plan.py:46-95](), [src/exo/download/coordinator.py:50-146]()

---

## 4. Model Readiness and Launch Validation

Before routing user inference requests to model instances, the API and Master validate that the target model has active, fully loaded instances ready to accept generation tasks [src/exo/shared/model_readiness.py:1-50]().

### Model Readiness Mechanics
The `model_readiness(state, model_id)` function checks if instances exist, whether their assigned runners are in ready states, and if required downloads have completed [src/exo/shared/model_readiness.py:184-189](). If instances are still launching or downloading, it returns a `NotReady` error structure or raises timeout exceptions controlled by constants such as `MODEL_READY_WAIT_SECONDS` [src/exo/shared/model_readiness.py:185-186]().

```mermaid
graph TB
    subgraph "Code Entity Space: Readiness Verification"
        APIReq["API Request (src/exo/api/main.py)"] --> CheckReady["model_readiness() (src/exo/shared/model_readiness.py)
        is_launched() / instance_is_ready()"]
        CheckReady -->|Not Ready| WaitLoop["AwaitInstanceReadyMessage / SSE Keepalive (MODEL_READY_WAIT_SECONDS)"]
        CheckReady -->|Ready| RouteTask["Dispatch to Master / Runner"]
        WaitLoop --> TimeoutOrReady{"Timeout / Ready?"}
        TimeoutOrReady -->|Ready| RouteTask
        TimeoutOrReady -->|Timeout| ErrorResponse["HTTP 503 / INSTANCE_GONE_BEFORE_START"]
    end
```
**Sources:** [src/exo/api/main.py:184-189](), [src/exo/shared/model_readiness.py:1-60](), [src/exo/shared/request_errors.py:147]()

**Sources:** [src/exo/api/main.py:184-189](), [src/exo/shared/model_readiness.py:1-60](), [src/exo/shared/request_errors.py:147]()

---

# Page: Election and Failover

# Election and Failover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/exo_rs/exo_rs.pyi](rust/exo_rs/exo_rs.pyi)
- [rust/exo_rs/src/networking.rs](rust/exo_rs/src/networking.rs)
- [rust/networking/src/membership.rs](rust/networking/src/membership.rs)
- [src/exo/api/command_acceptance.py](src/exo/api/command_acceptance.py)
- [src/exo/api/tests/applying_master.py](src/exo/api/tests/applying_master.py)
- [src/exo/api/tests/test_cluster_commands_resent.py](src/exo/api/tests/test_cluster_commands_resent.py)
- [src/exo/api/tests/test_command_acceptance.py](src/exo/api/tests/test_command_acceptance.py)
- [src/exo/api/tests/test_deployment_endpoints.py](src/exo/api/tests/test_deployment_endpoints.py)
- [src/exo/api/tests/test_launches_at_once.py](src/exo/api/tests/test_launches_at_once.py)
- [src/exo/api/tests/test_place_instance_validation.py](src/exo/api/tests/test_place_instance_validation.py)
- [src/exo/api/tests/test_placement_node_shares_api.py](src/exo/api/tests/test_placement_node_shares_api.py)
- [src/exo/api/tests/test_request_to_deleted_instance.py](src/exo/api/tests/test_request_to_deleted_instance.py)
- [src/exo/api/tests/test_unreachable_placement.py](src/exo/api/tests/test_unreachable_placement.py)
- [src/exo/master/tests/test_deployments.py](src/exo/master/tests/test_deployments.py)
- [src/exo/master/tests/test_event_log_requests.py](src/exo/master/tests/test_event_log_requests.py)
- [src/exo/master/tests/test_master_applies_own_events.py](src/exo/master/tests/test_master_applies_own_events.py)
- [src/exo/master/tests/test_master_change_tasks.py](src/exo/master/tests/test_master_change_tasks.py)
- [src/exo/master/tests/test_master_takeover.py](src/exo/master/tests/test_master_takeover.py)
- [src/exo/master/tests/test_node_departure.py](src/exo/master/tests/test_node_departure.py)
- [src/exo/master/tests/test_repeated_commands.py](src/exo/master/tests/test_repeated_commands.py)
- [src/exo/master/tests/test_requests_to_deleted_instances.py](src/exo/master/tests/test_requests_to_deleted_instances.py)
- [src/exo/master/tests/test_silent_nodes.py](src/exo/master/tests/test_silent_nodes.py)
- [src/exo/routing/membership.py](src/exo/routing/membership.py)
- [src/exo/routing/router.py](src/exo/routing/router.py)
- [src/exo/routing/tests/fake_networking.py](src/exo/routing/tests/fake_networking.py)
- [src/exo/shared/election.py](src/exo/shared/election.py)
- [src/exo/shared/request_errors.py](src/exo/shared/request_errors.py)
- [src/exo/shared/tests/test_election.py](src/exo/shared/tests/test_election.py)
- [src/exo/shared/tests/test_election_heartbeat.py](src/exo/shared/tests/test_election_heartbeat.py)

</details>



## Purpose and Scope

This page details the election protocol used for master selection, `ElectionMessage` fields, heartbeat mechanisms, session invalidation, master takeover behavior, and command resend/idempotency handling. For node orchestration and lifecycle management, see [Node Orchestration](3.1). For state synchronization across nodes, see [Event Sourcing and State Management](3.2).

---

## Election Protocol and ElectionMessage Fields

The EXO cluster uses a seniority-based election protocol to automatically select a master node from all connected peers [src/exo/shared/election.py:71-91](). Nodes communicate their state and vote for masters using `ElectionMessage` [src/exo/shared/election.py:38-47]().

### ElectionMessage Structure

The fields of `ElectionMessage` are defined as follows:

| Field | Type | Description |
|-------|------|-------------|
| `clock` | `int` | Election round counter; higher clock values trigger new rounds [src/exo/shared/election.py:39](). |
| `seniority` | `int` | Priority level based on historical cluster participation [src/exo/shared/election.py:40](). |
| `proposed_session` | `SessionId` | Proposed master session identifier containing `master_node_id` and `election_clock` [src/exo/shared/election.py:41](). |
| `commands_seen` | `int` | Total commands processed by the proposer, serving as a tiebreaker [src/exo/shared/election.py:42](). |
| `heartbeat` | `bool` | Indicates whether the message is a periodic master re-announcement rather than an explicit vote (`False` by default) [src/exo/shared/election.py:43-44](). |
| `following` | `SessionId \| None` | The session that the sender is currently following, allowing elections to preserve the master that most nodes already follow [src/exo/shared/election.py:45-46](). |

**Sources:** [src/exo/shared/election.py:38-47]()

---

## Master Selection and choose_master Logic

When an election round concludes or candidates are evaluated, `choose_master` determines the winner [src/exo/shared/election.py:71-91](). Changing master resets the cluster (stopping instances and failing running requests), so the protocol includes logic to preserve an existing stable master [src/exo/shared/election.py:74-78]().

```python
def choose_master(candidates: list[ElectionMessage]) -> ElectionMessage:
    latest = {c.proposed_session.master_node_id: c for c in candidates}
    followed = Counter(c.following for c in latest.values() if c.following is not None)
    for session, followers in followed.most_common(1):
        master = latest.get(session.master_node_id)
        if (
            2 * followers > len(latest)
            and master is not None
            and master.proposed_session == session
        ):
            return master
    return max(candidates)
```

**Diagram: Master Selection Code Mapping**
```mermaid
graph TB
    subcode["Choose Master Logic"]
        CM["choose_master() <br/> src/exo/shared/election.py:71"]
        LT["latest dict <br/> src/exo/shared/election.py:81"]
        FD["Counter followed <br/> src/exo/shared/election.py:82"]
        MA["max(candidates) fallback <br/> src/exo/shared/election.py:91"]
    end
    
    CM --> LT
    LT --> FD
    FD -->|"Majority follows master"| CM
    FD -->|"No majority"| MA
```
**Sources:** [src/exo/shared/election.py:71-91]()

---

## Heartbeats and Silence Timeouts

To maintain stability and detect silent masters without triggering disruptive elections prematurely, the system uses several time-based parameters defined in `src/exo/shared/election.py` [src/exo/shared/election.py:20-35]():

- `DEFAULT_ELECTION_TIMEOUT = 3.0`: Duration of an active election round timeout [src/exo/shared/election.py:20]().
- `HEARTBEAT_INTERVAL = 5.0`: Interval at which a master re-announces itself so followers synchronized with a delayed master can realign [src/exo/shared/election.py:21-23]().
- `MASTER_SILENCE_TIMEOUT = 30.0`: Duration a follower can remain without hearing from its master before assuming the master is dead and triggering an election [src/exo/shared/election.py:24-27]().
- `RETRY_MIN_DELAY` / `RETRY_MAX_DELAY`: Backoff range for retrying elections started by silent masters [src/exo/shared/election.py:28-32]().

**Sources:** [src/exo/shared/election.py:20-35]()

---

## ResumingHold and Connection Changes

When nodes recover from sleep or restarts, transient disconnections can trigger false master elections. The `ResumingHold` class buffers peer losses while a node is in the `Resuming` state [src/exo/shared/election.py:118-128]().

```python
class ResumingHold:
    def __init__(self, node_id: NodeId):
        self._node_id = node_id
        self._resuming = False
        self._put_off: set[NodeId] = set()
```

`connection_change()` translates membership changes into election-relevant events (`connected` or `disconnected`), ignoring wedged states [src/exo/shared/election.py:94-115]().

**Sources:** [src/exo/shared/election.py:94-157]()

---

## Session Invalidation and Master Takeover

When a new master takes over, its `SessionId` features an incremented `election_clock` [src/exo/shared/types/common.py:49](). 

**Diagram: Session Invalidation & Master Takeover Flow**
```mermaid
sequenceDiagram
    participant API as API / Client (src/exo/api/main.py)
    participant Master as Master (src/exo/master/main.py)
    participant Worker as Worker (src/exo/worker/main.py)
    
    Note over Master: New SessionId with incremented election_clock
    Master->>Worker: Broadcast StateSnapshot & State Updates
    Note over API: Old session events / commands rejected
    API->>Master: Resend pending commands under new SessionId
```
**Sources:** [src/exo/master/main.py:122-166](), [src/exo/api/main.py:100-150]()

---

## Command Resend and Idempotency Behaviour

State-changing commands (such as launching or stopping models) are resent by API clients and nodes until the corresponding change is reflected in the local state snapshot [src/exo/api/tests/test_cluster_commands_resent.py:1-4](). 

- **Idempotency**: The master tracks processed command IDs (`_processed_commands`) to ensure commands are executed exactly once, even if duplicate copies or retries arrive after network partitions [src/exo/master/tests/test_repeated_commands.py:1-3]().
- **Stale Command Drop**: Commands referencing deleted instances or outdated topology states are ignored or rejected cleanly [src/exo/master/tests/test_repeated_commands.py:122-146]().

**Sources:** [src/exo/api/tests/test_cluster_commands_resent.py:1-4](), [src/exo/master/tests/test_repeated_commands.py:1-50]()

---

## Implementation Summary

| Component | File Path | Role |
| :--- | :--- | :--- |
| `ElectionMessage` | `[src/exo/shared/election.py:38-47]()` | Data structure holding clock, seniority, commands seen, heartbeat, and following session. |
| `choose_master` | `[src/exo/shared/election.py:71-91]()` | Resolves election winners, favoring existing majority-followed masters. |
| `ResumingHold` | `[src/exo/shared/election.py:118-157]()` | Postpones peer loss handling while a node is resuming from sleep. |
| `Master` | `[src/exo/master/main.py:122-166]()` | Manages cluster re-planning and state progression upon takeover. |

**Sources:** [src/exo/shared/election.py:1-502](), [src/exo/master/main.py:1-200]()

---

# Page: Membership and Quorum

# Membership and Quorum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/exo_rs/exo_rs.pyi](rust/exo_rs/exo_rs.pyi)
- [rust/exo_rs/src/networking.rs](rust/exo_rs/src/networking.rs)
- [rust/networking/src/membership.rs](rust/networking/src/membership.rs)
- [src/exo/api/tests/test_launches_at_once.py](src/exo/api/tests/test_launches_at_once.py)
- [src/exo/api/tests/test_request_to_deleted_instance.py](src/exo/api/tests/test_request_to_deleted_instance.py)
- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_event_log_requests.py](src/exo/master/tests/test_event_log_requests.py)
- [src/exo/master/tests/test_master_applies_own_events.py](src/exo/master/tests/test_master_applies_own_events.py)
- [src/exo/master/tests/test_master_change_tasks.py](src/exo/master/tests/test_master_change_tasks.py)
- [src/exo/master/tests/test_master_takeover.py](src/exo/master/tests/test_master_takeover.py)
- [src/exo/master/tests/test_node_departure.py](src/exo/master/tests/test_node_departure.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_requests_to_deleted_instances.py](src/exo/master/tests/test_requests_to_deleted_instances.py)
- [src/exo/master/tests/test_silent_nodes.py](src/exo/master/tests/test_silent_nodes.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/routing/membership.py](src/exo/routing/membership.py)
- [src/exo/routing/router.py](src/exo/routing/router.py)
- [src/exo/routing/tests/fake_networking.py](src/exo/routing/tests/fake_networking.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/election.py](src/exo/shared/election.py)
- [src/exo/shared/request_errors.py](src/exo/shared/request_errors.py)
- [src/exo/shared/tests/test_election.py](src/exo/shared/tests/test_election.py)
- [src/exo/shared/tests/test_election_heartbeat.py](src/exo/shared/tests/test_election_heartbeat.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)

</details>



## Purpose and Scope

This page documents the node membership tracking, state machine transitions, reachability timers, quorum enforcement, and split-brain handling mechanisms in `exo`. It details how the Rust networking layer (`rust/networking/src/membership.rs`) and Python routing layer (`src/exo/routing/membership.py`) collaborate to maintain a consistent cluster view, enforce majority/minority quorums, and clean up resources when nodes depart or time out.

Sources: [`src/exo/routing/router.py`]()

---

## 1. Node Membership Tracking Architecture

Membership tracking spans both the Rust networking core and Python upper layers. The Rust networking swarm monitors peer liveliness, connection drops, and protocol versions, exporting a `MembershipSnapshot` to Python via PyO3 bindings (`rust/exo_rs/src/networking.rs`). In Python, `MembershipView` and related classes manage reachability state, grace periods, and quorum evaluations.

```mermaid
graph TD
    subcode["Code Entity Space"]
    RustSwarm["rust/networking/src/membership.rs"] -->|MembershipSnapshot| PyO3["rust/exo_rs/src/networking.rs"]
    PyO3 --> PythonRouter["src/exo/routing/router.py"]
    PythonRouter --> PythonMembership["src/exo/routing/membership.py"]
    MasterCleanup["src/exo/master/main.py"] --> PythonMembership
end
```
*Figure 1: Natural Language to Code Entity Mapping for Membership Architecture.*

Sources: [`src/exo/routing/router.py`]()

---

## 2. Node States and Reachability Timers

Nodes progress through distinct operational states managed by timeout timers and reachability probes:

* **Alive**: The node is fully connected, responsive, and exchanging heartbeats or data packets.
* **Resuming**: The node has recently recovered from a sleep/freeze state or network partition, holding back peer loss events temporarily to prevent spurious elections or cascade failures [`src/exo/shared/election.py`]() [src/exo/shared/election.py:119-157]().
* **Suspect**: The node has missed heartbeat or liveliness checks (e.g., disconnected or wedged transport), entering a grace period before being declared dead. Requests to instances on suspect nodes fail fast [`src/exo/shared/request_errors.py`]() [src/exo/shared/request_errors.py:46-53]().
* **Gone**: The node's grace period has expired, or it has explicitly announced departure (`NodeLeft`), triggering resource cleanup and instance termination [`src/exo/master/tests/test_node_departure.py`]() [src/exo/master/tests/test_node_departure.py:31-97]().
* **Wedged**: Transport layer is technically up, but higher-level application reports are absent.

```mermaid
graph TD
    subcode["State Transitions"]
    Alive["Alive"] -->|HeartbeatMissed| Suspect["Suspect"]
    Suspect -->|Recovered| Alive
    Suspect -->|GracePeriodExpired| Gone["Gone"]
    Resuming["Resuming"] -->|ResumptionComplete| Alive
end
```
*Figure 2: Node State Machine Transitions.*

Sources: [`src/exo/shared/election.py`]() [, `src/exo/shared/request_errors.py`]() [, `src/exo/master/tests/test_node_departure.py`]()

---

## 3. MembershipView and Quorum Handling

To protect the cluster against split-brain scenarios during network partitions, the master evaluates quorum requirements (`Majority` or `Minority`) before pruning unresponsive nodes or mutating cluster topology [`src/exo/master/tests/test_silent_nodes.py`]() [src/exo/master/tests/test_silent_nodes.py:1-4]().

```mermaid
graph TD
    subcode["Quorum Enforcement Code Space"]
    MasterCheck["Master._remove_silent_nodes_and_broken_instances"] -->|Queries| MemView["MembershipView"]
    MemView -->|Evaluates| QuorumCheck["Quorum Rules (Majority/Minority)"]
    QuorumCheck -->|Sufficient Reachable| PruneNode["Remove Node and Instances"]
    QuorumCheck -->|Insufficient Reachable| HaltPrune["Defer Removal (Split-Brain Prevention)"]
end
```
*Figure 3: Quorum Check Flow in Master Node Maintenance.*

Sources: [`src/exo/master/tests/test_silent_nodes.py`]()

---

## 4. Node Departure, Timeout, and Cleanup

When a node departs gracefully (`NodeLeft`) or times out (`NodeTimedOut`), the master immediately initiates cleanup procedures without waiting for regular polling intervals [`src/exo/master/tests/test_node_departure.py`]() [src/exo/master/tests/test_node_departure.py:31-37](). 

1. **Detection**: The membership monitor flags the node as `Gone`.
2. **Event Emission**: A `NodeLeft` or `NodeTimedOut` event is broadcasted across the cluster [`src/exo/master/tests/test_node_departure.py`]() [src/exo/master/tests/test_node_departure.py:78-86]().
3. **Instance Pruning**: Associated runner shards and instances residing on the departed node are terminated, emitting `InstanceDeleted` events with reasons such as `NodeLost` or `NodeLeft` [`src/exo/master/tests/test_node_departure.py`]() [src/exo/master/tests/test_node_departure.py:87-97]().

Sources: [`src/exo/master/tests/test_node_departure.py`]() [, `src/exo/master/tests/test_silent_nodes.py`]()

---

# Page: Deployments and Instance Lifecycle

# Deployments and Instance Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/master/deployments.py](src/exo/master/deployments.py)
- [src/exo/master/tests/test_deployments_running_master.py](src/exo/master/tests/test_deployments_running_master.py)
- [src/exo/routing/wire.py](src/exo/routing/wire.py)
- [src/exo/routing/wire_schema.json](src/exo/routing/wire_schema.json)
- [src/exo/routing/wire_versions.txt](src/exo/routing/wire_versions.txt)
- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/deployments.py](src/exo/shared/types/deployments.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/shared/types/tasks.py](src/exo/shared/types/tasks.py)
- [src/exo/shared/types/worker/runners.py](src/exo/shared/types/worker/runners.py)
- [src/exo/testkit/tests/test_deployment_scenarios.py](src/exo/testkit/tests/test_deployment_scenarios.py)

</details>



This page covers the architecture of user model deployments, the master reconciliation loop, state persistence via event sourcing, crash-loop handling, tombstones, and how high-level deployment specifications map down to cluster-wide `Instance` and `Runner` entities.

---

## 1. DeploymentSpec and Deployment Data Model

A deployment represents a persistent user intent to keep a model running within the `exo` cluster. Unlike ephemeral inference requests, a deployment survives network partitions, node reboots, and master failovers. 

The core data structure is defined by `DeploymentSpec` and the `Deployment` record [src/exo/master/deployments.py:33](). A deployment specification tracks the desired model configuration, sharding strategy, minimum required nodes, and pinned execution targets:

* `model_id`: Identifies the target HuggingFace or custom model card (`ModelId`) [src/exo/master/deployments.py:78]().
* `sharding`: Enumerates the parallelization scheme via `Sharding.Pipeline` or `Sharding.Tensor` [src/exo/master/deployments.py:79-81]().
* `instance_meta`: Specifies the communication backend flavor via `InstanceMeta.MlxRing` or `InstanceMeta.MlxJaccl` [src/exo/master/deployments.py:82-84]().
* `min_nodes`: Minimum node allocation threshold for placement [src/exo/master/deployments.py:85]().
* `pinned_nodes`: Explicit list of `NodeId` strings where the model shards are anchored [src/exo/master/deployments.py:86]().

Deployments are versioned via a monotonically increasing `revision` counter (`Deployment.revision`). User-initiated updates (such as resumes or parameter changes) increment the revision, while master-internal recovery actions maintain or adjust operational flags like `hold`, `waiting`, `losses`, and `last_nodes` [src/exo/shared/apply.py:135-152]().

Sources: `src/exo/master/deployments.py:29-87](), [src/exo/shared/apply.py:135-152]()`

---

## 2. The Deployment Lifecycle and Master Reconciler

The master runs a continuous background reconciliation loop implemented in `src/exo/master/deployments.py` [src/exo/master/deployments.py:1-16](). When an instance loses a node or is explicitly terminated for restarting, the master's reconciler evaluates whether and where to redeploy the model.

Key reconciliation rules enforced by `place_deployment()` include:
1. **User Constraints**: Redeployments respect the user's initial specifications (sharding, minimum nodes, pinned nodes) rather than arbitrary historical placements [src/exo/master/deployments.py:1-6]().
2. **Local File Affinity**: A deployment is only placed on nodes that already contain the model files on disk (`nodes_with_files`), ensuring the system never spontaneously triggers an unprompted model download during recovery [src/exo/master/deployments.py:1-6]().
3. **Grace Periods and Node Restarts**: Deployments wait for nodes they last ran on (`not_before`), preventing thrashing during temporary disconnects [src/exo/master/deployments.py:8-11]().
4. **RDMA Fallback**: If an RDMA-backed instance (`InstanceMeta.MlxJaccl`) fails placement because linked nodes are missing, the reconciler transparently falls back to a TCP ring (`InstanceMeta.MlxRing`) accompanied by `RDMA_FALLBACK_NOTE` [src/exo/master/deployments.py:64-66](), [src/exo/master/deployments.py:166-176]().

```mermaid
graph TD
    sub5["Deployment Reconciliation Lifecycle"]
    sub5_A["MasterPlanLoop"] --> sub5_B["reconcile()"]
    sub5_B --> sub5_C{{"Instance Missing?"}}
    sub5_C -- Yes --> sub5_D["nodes_with_files()"]
    sub5_D --> sub5_E["place_deployment()"]
    sub5_E --> sub5_F{{"RDMA Fit Check"}}
    sub5_F -- Pass --> sub5_G["MlxJacclInstance Assigned"]
    sub5_F -- Fail --> sub5_H["MlxRingInstance Fallback"]
    sub5_C -- No --> sub5_I["No-op / Monitor Running"]
```

Sources: `src/exo/master/deployments.py:1-176]()`

---

## 3. Holds, Crash-Loop Windows, and Waiting States

When a deployment encounters persistent faults, the master applies operational **holds** and tracks crash-loop metrics to protect cluster resources.

### Holds and Status Events
* `DeploymentHeld`: Emitted when a deployment cannot be scheduled due to infrastructure constraints. The hold mechanism belongs to the master, leaving user revisions untouched [src/exo/shared/apply.py:124-130]().
* `DeploymentResumed`: Clears existing holds, resets crash-loop counters, and bumps the revision if initiated by the user (`by_user=True`) [src/exo/shared/apply.py:131-153]().
* `DeploymentStatus`: Updates the `waiting` reason and diagnostic `note` fields associated with a deployment [src/exo/shared/apply.py:154-159]().

### Crash-Loop Windows
If a deployment repeatedly loses its devices within a defined evaluation window (`CRASH_LOOP_WINDOW`), the master trips the `CRASH_LOOP_LIMIT` threshold. Once tripped, the deployment is automatically paused rather than entering an infinite restart loop.

Sources: `src/exo/shared/apply.py:9-39](), [src/exo/shared/apply.py:120-159]()`

---

## 4. Tombstones and Removed Deployments

When a user explicitly stops a model, the cluster issues a `DeleteDeployment` command [src/exo/shared/types/commands.py:54-57]() which results in a `DeploymentRemoved` event [src/exo/shared/types/events.py:100-106]().

To prevent stopped models from being resurrected during node announcements (`AnnounceDeployments`) or master failover recovery, the state machine records a **tombstone** inside `State.removed_deployments` [src/exo/shared/types/state.py:77-78](). 

* The `removed_deployments` mapping stores up to `REMOVED_DEPLOYMENTS_KEPT` deployment IDs alongside the ISO 8601 timestamp of their termination (`at`) [src/exo/shared/apply.py:11](), [src/exo/shared/types/state.py:77-78]().
* Any incoming deployment announcement whose `deployment_id` matches an active tombstone is ignored by the master.

Sources: `src/exo/shared/types/events.py:100-106](), [src/exo/shared/types/state.py:77-78](), [src/exo/shared/apply.py:11]()`

---

## 5. Commands, Events, and State Mapping

Deployments interface with the event-sourcing engine via explicit command-event pairs. The transformation pipeline maps user-facing API intents down to concrete runner assignments across cluster nodes.

```mermaid
graph TD
    sub6["Deployment-to-Instance Mapping Pipeline"]
    sub6_A["CreateDeploymentCommand"] --> sub6_B["MasterEventProcessor"]
    sub6_B --> sub6_C["DeploymentCreatedEvent"]
    sub6_C --> sub6_D["event_apply()"]
    sub6_D --> sub6_E["State.deployments Mapping"]
    sub6_E --> sub6_F["InstanceCreatedEvent"]
    sub6_F --> sub6_G["State.instances Mapping"]
    sub6_G --> sub6_H["ShardAssignments"]
    sub6_H --> sub6_I["RunnerSupervisor Execution"]
```

### Key Classes and Functions Involved
* `CreateDeployment`: Command payload containing `deployment_id`, `spec`, `model_card`, and initial `instance` placement [src/exo/shared/types/commands.py:42-52]().
* `ResumeDeployment`: Command payload carrying `deployment_id` and target `revision` to clear holds and force scheduling [src/exo/shared/types/commands.py:60-68]().
* `DeleteDeployment`: Command payload instructing the master to tear down and tombstone a deployment [src/exo/shared/types/commands.py:54-57]().
* `AnnounceDeployments`: Synchronization command sent by worker nodes upon reconnecting or starting up to reconcile local disk deployments with master state [src/exo/shared/types/commands.py:70-82]().
* `event_apply(event: Event, state: State)`: Pure state transition function residing in `src/exo/shared/apply.py` that processes deployment lifecycle events and updates `State.deployments` [src/exo/shared/apply.py:100-184]().

Sources: `src/exo/shared/types/commands.py:42-83](), [src/exo/shared/apply.py:100-184]()`

---

# Page: Model Placement and Sharding

# Model Placement and Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)

</details>



This page provides a high-level overview of how `exo` determines the optimal distribution of model instances across cluster nodes. Model placement selects the participating nodes and configures their network connectivity, while sharding partitions the model architecture across those nodes.

As a PARENT page, this document outlines the end-to-end placement pipeline and links to dedicated child pages for deep technical details:
- [Placement Engine](#4.1) — Cycle-finding, memory filtering (`usable_memory`, `memory_once_loaded`), download affinity, `allocate_layers_proportionally`, `get_shard_assignments`, and mapping topology cycles to `MlxRingInstance` vs `MlxJacclInstance`.
- [Sharding Strategies](#4.2) — Pipeline, Tensor, and CFG parallelism: `PipelineShardMetadata`, `TensorShardMetadata`, `ShardAssignments`, `Sharding` enum, per-family sharding modules, and the `supports_tensor` flag.
- [Communication Backends](#4.3) — MLX Ring (TCP/IP hostfile, `hosts_by_node`) and MLX Jaccl (RDMA, coordinators, jaccl device matrix).

Sources: [src/exo/master/placement.py:1-112](), [src/exo/master/placement_utils.py:1-461]()

---

## Overview of the Placement Pipeline

The placement workflow begins when a `PlacementRequest` is submitted to the master node [src/exo/master/placement.py:104-110](), [src/exo/shared/types/placement.py:1-13](). The master evaluates the cluster `Topology` [src/exo/shared/topology.py:1-206](), checks available device memory, and applies download heuristics to construct a distributed `Instance` [src/exo/shared/types/worker/instances.py:35-57]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Req["Placement Request"] --> Cycles["Topology Cycles"]
        Cycles --> Mem["Memory Filtering"]
        Mem --> Assign["Shard Assignment"]
        Assign --> Inst["Instance Creation"]
    end

    subgraph "Code_Entity_Space"
        Req --> PlacementRequest["PlacementRequest src/exo/shared/types/placement.py"]
        PlacementRequest --> place_instance["place_instance src/exo/master/placement.py"]
        place_instance --> filter_cycles["filter_cycles_by_memory src/exo/master/placement_utils.py"]
        filter_cycles --> get_shard["get_shard_assignments src/exo/master/placement_utils.py"]
        get_shard --> MlxInstance["MlxRingInstance / MlxJacclInstance src/exo/shared/types/worker/instances.py"]
    end
```
**Title:** End-to-End Placement Pipeline Mapping

Sources: [src/exo/master/placement.py:104-186](), [src/exo/shared/types/placement.py:1-13](), [src/exo/shared/types/worker/instances.py:35-57]()

---

## Placement Engine

The placement engine identifies candidate execution paths (cycles) within the cluster topology graph, filters them against available RAM [src/exo/master/placement_utils.py:21-37](), and scores them based on model caching state (download affinity) [src/exo/master/placement.py:115-152](). 

If a requested configuration fails memory or topology constraints, the engine generates explanatory refusal reasons via helper functions such as `launch_refusal()` and `instance_beyond_memory()` [src/exo/master/placement.py:81-113]().

For deep technical details on cycle traversal, layer proportionality algorithms, and unplaceable request handling, see [Placement Engine](#4.1).

Sources: [src/exo/master/placement.py:81-152](), [src/exo/master/placement_utils.py:21-75]()

---

## Sharding Strategies

Once a valid node cycle is selected, the engine shards the model layers across the participating nodes. `exo` supports multiple execution strategies depending on hardware constraints and model requirements [src/exo/master/placement_utils.py:125-188]().

| Sharding Strategy | Core Code Entity | Description |
| :--- | :--- | :--- |
| **Pipeline Parallelism** | `PipelineShardMetadata` [src/exo/shared/types/worker/shards.py:12-28]() | Sequentially partitions model layers across nodes [src/exo/master/placement_utils.py:125-138](). |
| **Tensor Parallelism** | `TensorShardMetadata` [src/exo/shared/types/worker/shards.py:48-60]() | Splits individual layer weights across devices, requiring all-reduce collectives. |
| **CFG Parallelism** | `CfgShardMetadata` [src/exo/master/placement_utils.py:179-188]() | Runs independent positive/negative prompt pipelines concurrently for image generation [src/exo/master/placement_utils.py:140-151](). |

For deep technical details on per-family sharding modules, tensor support flags, and layer allocation algorithms, see [Sharding Strategies](#4.2).

Sources: [src/exo/master/placement_utils.py:125-188](), [src/exo/shared/types/worker/shards.py:12-60]()

---

## Communication Backends

To coordinate distributed execution, `exo` configures network backends that link the runners across cluster nodes [src/exo/shared/types/worker/instances.py:46-57]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Backend["Communication Backend"] --> Ring["MLX Ring (TCP/IP)"]
        Backend --> Jaccl["MLX Jaccl (RDMA)"]
    end

    subgraph "Code_Entity_Space"
        Ring --> RingInst["MlxRingInstance src/exo/shared/types/worker/instances.py"]
        Jaccl --> JacclInst["MlxJacclInstance src/exo/shared/types/worker/instances.py"]
        RingInst --> HostFile["hosts_by_node src/exo/shared/types/worker/instances.py"]
        JacclInst --> DeviceMatrix["jaccl_devices src/exo/shared/types/worker/instances.py"]
    end
```
**Title:** Communication Backend Mapping

- **MLX Ring**: Standard TCP/IP networking utilizing `hosts_by_node` maps and an `ephemeral_port` for activation passing [src/exo/shared/types/worker/instances.py:46-48]().
- **MLX Jaccl**: High-performance RDMA/Thunderbolt backend leveraging a `jaccl_devices` matrix and node coordinators [src/exo/shared/types/worker/instances.py:51-53]().

For deep technical details on hostfile generation, Thunderbolt topology detection, and `rdma_ctl` integration, see [Communication Backends](#4.3).

Sources: [src/exo/shared/types/worker/instances.py:46-57]()

---

## Child Pages
- [Placement Engine](#4.1) — Cycle-finding, memory filtering (`usable_memory`, `memory_once_loaded`), download affinity, `allocate_layers_proportionally`, `get_shard_assignments`, and mapping topology cycles to `MlxRingInstance` vs `MlxJacclInstance`. Includes unplaceable-request handling.
- [Sharding Strategies](#4.2) — Pipeline, Tensor, and CFG parallelism: `PipelineShardMetadata`, `TensorShardMetadata`, `ShardAssignments`, `Sharding` enum, per-family sharding modules, `supports_tensor` flag, and performance implications.
- [Communication Backends](#4.3) — MLX Ring (TCP/IP hostfile, `hosts_by_node`) and MLX Jaccl (RDMA, coordinators, jaccl device matrix): `initialize_mlx`, `mlx_distributed_init`, config generation, Thunderbolt topology detection, `rdma_ctl` integration.

---

# Page: Placement Engine

# Placement Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_memory_size.py](src/exo/master/tests/test_placement_memory_size.py)
- [src/exo/master/tests/test_placement_tp_divides.py](src/exo/master/tests/test_placement_tp_divides.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/master/tests/test_unplaceable_requests.py](src/exo/master/tests/test_unplaceable_requests.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)

</details>



## Purpose and Scope

The Placement Engine determines how to optimally distribute model instances across nodes in an `exo` cluster. Given a model's requirements, topology constraints, and available resources, it selects participating nodes, divides layers or weights among them via `allocate_layers_proportionally()` and `get_shard_assignments()`, applies memory filtering (`usable_memory`, `memory_once_loaded`), incorporates download affinity, and maps topology cycles to either `MlxRingInstance` or `MlxJacclInstance`. It also handles unplaceable requests gracefully.

For sharding strategies (Pipeline vs Tensor parallelism), see [Sharding Strategies](#4.2). For communication backends (MLX Ring and MLX Jaccl), see [Communication Backends](#4.3).

**Sources:** [src/exo/master/placement.py:1-113](), [src/exo/master/placement_utils.py:1-44]()

## Overview and Algorithm Flow

The placement engine executes within the master node's orchestration loop. When a placement request is evaluated, `place_instance()` inspects the cluster's `Topology`, filters valid paths, computes shard assignments, and materializes backend instances.

```mermaid
flowchart TD
    subgraph "Cycle Discovery & Filtering"
        A["Topology.get_cycles()"] --> B["filter_cycles_by_memory()"]
        B --> C["get_smallest_cycles()"]
    end
    
    subgraph "Assignment & Allocation"
        C --> D["get_shard_assignments()"]
        D --> E["allocate_layers_proportionally()"]
    end
    
    subgraph "Backend Instance Mapping"
        E --> F{"InstanceMeta"}
        F -->|MlxRing| G["get_mlx_ring_hosts_by_node()"]
        F -->|MlxJaccl| H["get_mlx_jaccl_devices_matrix()"]
        G --> I["MlxRingInstance"]
        H --> J["MlxJacclInstance"]
    end
```
**Sources:** [src/exo/master/placement.py:106-231](), [src/exo/master/placement_utils.py:21-44]()

## Memory Filtering: `usable_memory` and `memory_once_loaded`

Before allocating shards, the engine calculates the realistic memory bounds of each node by factoring in already loaded models and ongoing tasks.

- **`memory_once_loaded()`**: Adjusts raw node memory metrics by accounting for memory footprint demands of active instances and running runners.
- **`usable_memory()`**: Computes the net available memory per node after safety margins and overhead allowances.
- **`filter_cycles_by_memory()`**: Evaluates whether the sum of `ram_available` across nodes in a given cycle meets or exceeds the model's `resident_size` or `memory_size`.

```mermaid
flowchart LR
    SM["State.node_memory"] --> MOL["memory_once_loaded()"]
    SI["State.instances / runners"] --> MOL
    MOL --> UM["usable_memory()"]
    UM --> FCB["filter_cycles_by_memory()"]
    FCB --> ValidCycles["Viable Cycles"]
```

**Sources:** [src/exo/master/placement.py:100-113](), [src/exo/master/placement_utils.py:21-37]()

## Cycle Selection and Download Affinity

When multiple valid cycles exist, the placement engine ranks them using scoring heuristics:

1. **Download Score (`_cycle_download_score`)**: Computes the sum of download fractions (`_get_node_download_fraction`) for the requested model across all nodes in the cycle. This prioritizes nodes that have already cached model weights (`DownloadCompleted`, `DownloadOngoing`, or `DownloadPending`).
2. **RDMA Preference**: For `MlxJaccl` requests, cycles consisting entirely of RDMA connections are prioritized.
3. **Leaf Node Preference**: Prefers cycles containing leaf nodes to preserve highly-connected transit nodes for larger topologies.

**Sources:** [src/exo/master/placement.py:115-180]()

## Shard Assignment and Proportional Layer Allocation

Once a cycle is chosen, `get_shard_assignments()` delegates to strategy-specific modules (`Pipeline`, `Tensor`, or `CFG`). For pipeline parallelism, layers are distributed using `allocate_layers_proportionally()` based on each node's proportional memory share.

- **Largest Remainder Method**: Raw fractional layer counts are floored, and remainders are distributed to nodes with the highest fractional fractions.
- **Minimum Constraint**: Ensures each node receives at least one layer.

**Sources:** [src/exo/master/placement_utils.py:47-138]()

## Mapping Topology Cycles to `MlxRingInstance` vs `MlxJacclInstance`

The placement output maps a cycle to a concrete instance class depending on `InstanceMeta`:

```mermaid
flowchart TD
    Req["PlacementRequest"] --> Meta{"request.instance_meta"}
    Meta -->|MlxRing| RingPath["MlxRingInstance creation"]
    Meta -->|MlxJaccl| JacclPath["MlxJacclInstance creation"]
    
    RingPath --> R1["get_mlx_ring_hosts_by_node()"]
    RingPath --> R2["ephemeral_port assignment"]
    
    JacclPath --> J1["get_mlx_jaccl_devices_matrix()"]
    JacclPath --> J2["get_mlx_jaccl_coordinators()"]
```

- **`MlxRingInstance`**: Generated via `get_mlx_ring_hosts_by_node()`, assigning TCP endpoints and loop back/socket connections for ring communication.
- **`MlxJacclInstance`**: Generated via `get_mlx_jaccl_devices_matrix()` and `get_mlx_jaccl_coordinators()`, provisioning an RDMA connectivity grid and rank-0 coordinator bindings.

**Sources:** [src/exo/master/placement.py:75-78](), [src/exo/master/placement_utils.py:200-349]()

## Unplaceable Request Handling

If a request cannot be fulfilled (e.g., due to insufficient cluster memory, missing topology paths, or an instance shutting down before execution), the master prevents hanging streams by returning an explicit `ErrorChunk` through `ChunkGenerated` events. Requests targeting deleted instances receive specific failure diagnostics explaining why the model went away (e.g., `NodeLost`, `UserStopped`, or `StartFailed`).

**Sources:** [src/exo/master/placement.py:154-173](), [src/exo/master/tests/test_unplaceable_requests.py:57-88](), [src/exo/api/tests/test_requests_told_why_their_model_went.py:67-131]()

---

# Page: Sharding Strategies

# Sharding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typings/mlx_lm/models/mla.pyi](.typings/mlx_lm/models/mla.pyi)
- [resources/inference_model_cards/glm/mlx-community--GLM-5.3-4bit.toml](resources/inference_model_cards/glm/mlx-community--GLM-5.3-4bit.toml)
- [resources/inference_model_cards/glm/mlx-community--GLM-5.3-Flash-4bit.toml](resources/inference_model_cards/glm/mlx-community--GLM-5.3-Flash-4bit.toml)
- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)
- [src/exo/worker/engines/mlx/models/glm/__init__.py](src/exo/worker/engines/mlx/models/glm/__init__.py)
- [src/exo/worker/engines/mlx/models/glm/family.py](src/exo/worker/engines/mlx/models/glm/family.py)
- [src/exo/worker/engines/mlx/models/glm/glm5_next.py](src/exo/worker/engines/mlx/models/glm/glm5_next.py)
- [src/exo/worker/engines/mlx/models/glm/glm5_next.pyi](src/exo/worker/engines/mlx/models/glm/glm5_next.pyi)
- [src/exo/worker/engines/mlx/models/glm/glm_moe_dsa.py](src/exo/worker/engines/mlx/models/glm/glm_moe_dsa.py)
- [src/exo/worker/engines/mlx/models/glm/sharding.py](src/exo/worker/engines/mlx/models/glm/sharding.py)
- [src/exo/worker/engines/mlx/models/glm/spec.py](src/exo/worker/engines/mlx/models/glm/spec.py)
- [src/exo/worker/engines/mlx/models/glm/tests/glm5_next_tiny.py](src/exo/worker/engines/mlx/models/glm/tests/glm5_next_tiny.py)
- [src/exo/worker/engines/mlx/models/glm/tests/test_glm5_next.py](src/exo/worker/engines/mlx/models/glm/tests/test_glm5_next.py)
- [src/exo/worker/engines/mlx/models/glm/tests/test_glm_moe_dsa.py](src/exo/worker/engines/mlx/models/glm/tests/test_glm_moe_dsa.py)
- [src/exo/worker/engines/mlx/sharding/pipeline.py](src/exo/worker/engines/mlx/sharding/pipeline.py)
- [src/exo/worker/tests/unittests/test_mlx/test_pipeline_gather.py](src/exo/worker/tests/unittests/test_mlx/test_pipeline_gather.py)
- [src/exo/worker/tests/unittests/test_mlx/test_slow_peer.py](src/exo/worker/tests/unittests/test_mlx/test_slow_peer.py)

</details>



## Purpose and Scope

This document explains the sharding strategies used by exo to distribute model inference across multiple devices: **Pipeline Parallelism**, **Tensor Parallelism**, and **CFG Parallelism**. It covers how each strategy partitions model computation, the implementation mechanics, model-specific adaptations, and performance trade-offs.

For information about how the Placement Engine selects nodes and generates shard assignments, see [Placement Engine](#4.1). For details on the communication backends, see [Communication Backends](#4.3).

Sources: `src/exo/shared/types/worker/shards.py:10-15` [src/exo/shared/types/worker/shards.py:10-15](), `src/exo/master/placement.py:133-173` [src/exo/master/placement.py:133-173](), `src/exo/master/placement_utils.py:12-18` [src/exo/master/placement_utils.py:12-18]()

## Sharding Strategy Overview

Exo supports three fundamental approaches to distributing model computation, defined by the `Sharding` enum:

| Strategy | Partitioning Unit | Distribution Pattern | Communication Pattern |
|----------|-------------------|---------------------|----------------------|
| **Pipeline** | Contiguous layer ranges | Different layers per node | Sequential activation passing |
| **Tensor** | Weight tensors within each layer | All layers per node | All-reduce/All-gather for weights/activations |
| **CFG** | Prompt branches (Positive vs Negative) | Different branches per node | Parallel execution of diffusion branches |

Sources: `src/exo/shared/types/worker/shards.py:10-15` [src/exo/shared/types/worker/shards.py:10-15](), `src/exo/master/placement.py:133-173` [src/exo/master/placement.py:133-173](), `src/exo/master/placement_utils.py:12-18` [src/exo/master/placement_utils.py:12-18]()

## Pipeline Parallelism

### Concept

Pipeline parallelism divides a model's layers into contiguous ranges, assigning each range to a different node. Activations flow sequentially through the pipeline: Node 0 processes layers 0-N, passes activations to Node 1, which processes layers N+1-M, and so on.

```mermaid
graph LR
    Input["Input Tokens"]
    N0["Node 0 (Rank 0)<br/>Layers 0-10"]
    N1["Node 1 (Rank 1)<br/>Layers 11-20"]
    N2["Node 2 (Rank 2)<br/>Layers 21-31"]
    Output["Output Logits"]
    
    Input --> N0
    N0 -->|"mx.distributed.send"| N1
    N1 -->|"mx.distributed.send"| N2
    N2 -->|"mx.distributed.all_gather"| Output
```
**Diagram: Pipeline Parallelism Data Flow**

Sources: `src/exo/worker/engines/mlx/sharding/pipeline.py:1-161` [src/exo/worker/engines/mlx/sharding/pipeline.py:1-161]()

### Layer Allocation

Layer ranges are allocated proportionally to each node's available memory using the `allocate_layers_proportionally` function. It calculates the fraction of total memory each node contributes and distributes layers accordingly, handling remainders to ensure the full model is covered while ensuring a minimum of 1 layer per node.

Sources: `src/exo/master/placement_utils.py:47-75` [src/exo/master/placement_utils.py:47-75](), `src/exo/master/placement_utils.py:96-122` [src/exo/master/placement_utils.py:96-122]()

### Implementation

The sharding engine wraps the first and last layers of each node's shard with custom implementations:

- **`PipelineFirstLayer`**: Receives activations from the previous rank via `mx.distributed.recv_like()`. Rank 0 skips this and uses input data directly [src/exo/worker/engines/mlx/sharding/pipeline.py:44-80]().
- **`PipelineLastLayer`**: Processes its assigned layers, then sends the resulting activations to the next rank via `mx.distributed.send()` [src/exo/worker/engines/mlx/sharding/pipeline.py:82-161]().

#### PipelineShardMetadata

Each node receives a `PipelineShardMetadata` object specifying its layer range:

```python
PipelineShardMetadata(
    model_card=model_card,
    device_rank=0,
    world_size=3,
    start_layer=0,
    end_layer=11,
    n_layers=32
)
```

Sources: `src/exo/shared/types/worker/shards.py:18-24` [src/exo/shared/types/worker/shards.py:18-24]()

#### Deadlock Prevention and Slow-Peer Handling

During prefill, `flush_prefill_sends` manages queued sends to materialize outputs before transmission [src/exo/worker/engines/mlx/sharding/pipeline.py:16-27](). To prevent GPU timeout errors from slow peers or hardware watchdog triggers, `PipelineFirstLayer` and `PipelineLastLayer` evaluate activations on the CPU before and after collective operations.

Sources: `src/exo/worker/engines/mlx/sharding/pipeline.py:16-27` [src/exo/worker/engines/mlx/sharding/pipeline.py:16-27](), `src/exo/worker/tests/unittests/test_mlx/test_slow_peer.py:1-175` [src/exo/worker/tests/unittests/test_mlx/test_slow_peer.py:1-174]()

## Tensor Parallelism

### Concept

Tensor parallelism splits weight tensors within each layer across multiple nodes. All nodes process all layers, but each node only stores a fraction of the weights (e.g., sharding the hidden dimension or attention heads).

```mermaid
graph TB
    subgraph "All Nodes Process All Layers"
        Input["Input (B, T, H)"]
        
        subgraph "Layer N - Attention"
            N0A["Node 0<br/>Q/K/V: heads 0-15"]
            N1A["Node 1<br/>Q/K/V: heads 16-31"]
            
            N0A_out["Node 0<br/>O proj: shard 0"]
            N1A_out["Node 1<br/>O proj: shard 1"]
        end
        
        AllSum["mx.distributed.all_sum()"]
        
        Input --> N0A
        Input --> N1A
        N0A --> N0A_out
        N1A --> N1A_out
        N0A_out --> AllSum
        N1A_out --> AllSum
        
        Output["Output (B, T, H)"]
        AllSum --> Output
    end
```
**Diagram: Tensor Parallelism Weight Sharding**

Sources: `src/exo/worker/engines/mlx/models/glm/sharding.py:30-136` [src/exo/worker/engines/mlx/models/glm/sharding.py:30-136]()

### Implementation Strategy & Per-Family Modules

Exo implements model-specific tensor sharding strategies via per-family modules (e.g., `src/exo/worker/engines/mlx/models/glm/sharding.py` [src/exo/worker/engines/mlx/models/glm/sharding.py:1-230](), deepseek, llama). These strategies inherit from base tensor sharding classes and customize how linear layers, multi-head attention heads, and Mixture-of-Experts (MoE) routers are sharded across the group.

- **GLM MoE & Lite Architectures**: `GLM4MoeLiteShardingStrategy` and `Glm4MoeShardingStrategy` shard query, key, value, and output projections as well as shared and routed experts [src/exo/worker/engines/mlx/models/glm/sharding.py:30-136]().
- **Supports Tensor Flag**: Model cards must declare `supports_tensor=True` to be eligible for tensor parallel placement [src/exo/master/tests/test_placement.py:86-96]().

#### TensorShardMetadata

Nodes in a tensor parallel group receive `TensorShardMetadata`. These metadata objects assign unique `device_rank` values for weight partitioning while typically covering the full layer range.

Sources: `src/exo/shared/types/worker/shards.py:27-33` [src/exo/shared/types/worker/shards.py:27-33]()

## CFG Parallelism (Image Models)

For diffusion models (e.g., FLUX), exo supports CFG (Classifier-Free Guidance) parallelism. This strategy runs two independent pipelines: Group 0 processes the positive prompt, and Group 1 processes the negative prompt.

- **`CfgShardMetadata`**: Defines the `cfg_rank`, `cfg_world_size`, `pipeline_rank`, and `pipeline_world_size` [src/exo/shared/types/worker/shards.py:36-46]().
- **Topology**: The ring topology places Group 1's ranks in reverse order so both "last stages" are neighbors for efficient CFG exchange [src/exo/master/placement_utils.py:145-151]().
- **Assignment**: Handled via `_get_shard_assignments_for_cfg_parallel` [src/exo/master/placement_utils.py:140-200]().

Sources: `src/exo/master/placement_utils.py:140-200` [src/exo/master/placement_utils.py:140-200](), `src/exo/shared/types/worker/shards.py:36-46` [src/exo/shared/types/worker/shards.py:36-46]()

## Performance Implications

| Strategy | Memory Efficiency | Latency (Prefill) | Latency (Decode) | Network Requirement |
|----------|-------------------|-------------------|------------------|---------------------|
| **Pipeline** | High (Sharded weights) | Sequential (Slow) | High (Bubble) | Moderate (Activations) |
| **Tensor** | Low (Full KV Cache*) | Parallel (Fast) | Low (Fast) | Very High (All-Reduce) |
| **CFG** | Moderate | Parallel | N/A | Low (Final Tensors) |

*\*Note: While Tensor Parallelism shards weights, every node still requires significant memory for the full KV cache and base model overhead unless MLA is used.*

Sources: `src/exo/master/placement.py:133-173` [src/exo/master/placement.py:133-173](), `src/exo/worker/engines/mlx/sharding/pipeline.py:1-161` [src/exo/worker/engines/mlx/sharding/pipeline.py:1-161]()

## Code Entity Map

```mermaid
classDiagram
    class Sharding {
        <<enumeration>>
        Pipeline
        Tensor
        CFG
    }
    class ShardMetadata {
        <<abstract>>
        +ModelCard model_card
    }
    class PipelineShardMetadata {
        +int start_layer
        +int end_layer
    }
    class TensorShardMetadata {
        +int device_rank
    }
    class CfgShardMetadata {
        +int cfg_rank
        +int pipeline_rank
    }
    class ShardAssignments {
        +ModelId model_id
        +dict runner_to_shard
        +dict node_to_runner
    }

    ShardMetadata <|-- PipelineShardMetadata
    ShardMetadata <|-- TensorShardMetadata
    ShardMetadata <|-- CfgShardMetadata
    ShardAssignments o-- ShardMetadata
    ShardMetadata --> Sharding : defines
```
**Diagram: Sharding Data Structures and Hierarchy**

Sources: `src/exo/shared/types/worker/shards.py:10-46` [src/exo/shared/types/worker/shards.py:10-46](), `src/exo/shared/types/worker/runners.py:41-41` [src/exo/shared/types/worker/runners.py:41-41](), `src/exo/shared/types/worker/instances.py:20-25` [src/exo/shared/types/worker/instances.py:20-25]()

---

# Page: Communication Backends

# Communication Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/lib/utils/rdma.ts](dashboard/src/lib/utils/rdma.ts)
- [dashboard/tests/rdma.test.ts](dashboard/tests/rdma.test.ts)
- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/models/model_cards.py](src/exo/shared/models/model_cards.py)
- [src/exo/shared/types/chunks.py](src/exo/shared/types/chunks.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)
- [src/exo/shared/types/worker/runner_response.py](src/exo/shared/types/worker/runner_response.py)
- [src/exo/worker/engines/mlx/auto_parallel.py](src/exo/worker/engines/mlx/auto_parallel.py)
- [src/exo/worker/engines/mlx/cache.py](src/exo/worker/engines/mlx/cache.py)
- [src/exo/worker/engines/mlx/generator/generate.py](src/exo/worker/engines/mlx/generator/generate.py)
- [src/exo/worker/engines/mlx/utils_mlx.py](src/exo/worker/engines/mlx/utils_mlx.py)
- [src/exo/worker/runner/runner.py](src/exo/worker/runner/runner.py)
- [src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py](src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py)
- [src/exo/worker/tests/unittests/test_runner/test_event_ordering.py](src/exo/worker/tests/unittests/test_runner/test_event_ordering.py)

</details>



## Purpose and Scope

This document describes the communication backends used by `exo` to enable data transfer between nodes during distributed inference. Communication backends handle the low-level transport of activations between model shards running on different nodes via `mlx.distributed`.

For information about how models are partitioned across nodes, see [Sharding Strategies](4.2). For details on the inference execution flow, see [Inference Execution](5).

Sources: `[src/exo/worker/engines/mlx/utils_mlx.py:103-161]`, `[src/exo/master/placement.py:75-78]()`

---

## Overview

Exo supports two communication backends for distributed inference, both leveraging the `mlx.distributed` framework. The backend selection is handled by the `Master` during the placement phase in `[src/exo/master/placement.py:75-78]()`.

| Backend | Transport | Use Case | Code Entity |
|---------|-----------|----------|-------------|
| **MLX Ring** | TCP/IP via `MLX_HOSTFILE` | Standard network connectivity (WiFi/Ethernet/Thunderbolt) | `[src/exo/shared/types/worker/instances.py:46-48]()` (`MlxRingInstance`) |
| **MLX Jaccl** | RDMA via `MLX_JACCL_COORDINATOR` | Low-latency clusters with RDMA hardware (e.g., RoCE) | `[src/exo/shared/types/worker/instances.py:51-53]()` (`MlxJacclInstance`) |

Sources: `[src/exo/master/placement.py:75-78]`, `[src/exo/worker/engines/mlx/utils_mlx.py:103-161]()`

---

## Backend Type Hierarchy

The communication backend configuration is encapsulated within `Instance` subclasses. These objects are generated by the `Master` and sent to `Workers` to initialize the distributed environment.

```mermaid
classDiagram
    class Instance {
        <<abstract>>
        +InstanceId instance_id
        +ShardAssignments shard_assignments
    }
    
    class MlxRingInstance {
        +dict hosts_by_node
        +int ephemeral_port
    }
    
    class MlxJacclInstance {
        +list jaccl_devices
        +dict jaccl_coordinators
    }
    
    Instance <|-- MlxRingInstance
    Instance <|-- MlxJacclInstance
    
    class ShardAssignments {
        +ModelId model_id
        +dict node_to_runner
        +dict runner_to_shard
    }
    
    Instance --> ShardAssignments
```

Sources: `[src/exo/shared/types/worker/instances.py:35-57]`, `[src/exo/master/placement.py:75-78]()`

---

## Initialization Flow and Code Bridge

When a `Runner` starts, it invokes `[src/exo/worker/engines/mlx/utils_mlx.py:103-161]()` (`mlx_distributed_init`) which triggers the distributed setup. This process translates the high-level `Instance` configuration into environment variables and initializes the MLX C++ runtime backend (`ring` or `jaccl`).

```mermaid
graph TD
    subgraph "Code Entity Space"
    InitFunc["mlx_distributed_init(bound_instance)"]
    RingBranch["MlxRingInstance branch"]
    JacclBranch["MlxJacclInstance branch"]
    HostListModel["HostList.from_hosts()"]
    MxInit["mx.distributed.init()"]
    end

    subgraph "Natural Language Space"
    Start["Runner Initialization"] --> CheckWorld{"World Size > 1?"}
    CheckWorld -- Yes --> InitFunc
    InitFunc --> InspectType{Instance Type?}
    InspectType -- MlxRingInstance --> RingBranch
    InspectType -- MlxJacclInstance --> JacclBranch
    end

    RingBranch --> HostListModel --> MxInit
    JacclBranch --> MxInit
```

Sources: `[src/exo/worker/engines/mlx/utils_mlx.py:97-161]()`

### MLX Ring (TCP/IP) Implementation

The Ring backend utilizes a hostfile to define the topology. `exo` dynamically generates a temporary JSON file for each rank containing the list of IPs it should connect to or listen on.

- **Key Functions**: `[src/exo/master/placement_utils.py:1-18]()` and related topology helpers generate the IP lists.
- **Data Flow**:
    1. `Master` identifies a cycle in the `Topology` `[src/exo/master/placement.py:8-16]()`.
    2. For each node, it calculates neighbors.
    3. It builds a `HostList` where the node's own rank is represented and neighbors are specified with cluster IPs `[src/exo/worker/engines/mlx/utils_mlx.py:97-101]()`.
    4. `Worker` writes this configuration to a temporary directory and sets `os.environ["MLX_HOSTFILE"]` `[src/exo/worker/engines/mlx/utils_mlx.py:112-134]()`.

Sources: `[src/exo/worker/engines/mlx/utils_mlx.py:103-134]`, `[src/exo/master/placement_utils.py:1-18]()`

### MLX Jaccl (RDMA) Implementation

Jaccl (Just Another Collective Communication Library) is the RDMA-enabled backend requiring an all-to-all connectivity matrix.

- **Configuration**:
    - `MLX_IBV_DEVICES`: A JSON matrix where `matrix[i][j]` is the name of the InfiniBand/RDMA device on node `i` used to reach node `j` `[src/exo/worker/engines/mlx/utils_mlx.py:135-146]()`.
    - `MLX_JACCL_COORDINATOR`: The IP and port of rank 0, used for initial handshake `[src/exo/worker/engines/mlx/utils_mlx.py:147-156]()`.
- **rdma_ctl integration**: The `Master` uses `NodeRdmaCtlStatus` and `[src/exo/master/placement_utils.py:8-16]()` utilities to determine if RDMA connectivity is active between nodes.

Sources: `[src/exo/worker/engines/mlx/utils_mlx.py:135-161]`, `[src/exo/master/placement_utils.py:8-16]()`

---

## Topology and Connectivity Detection

The `Master` uses the `Topology` graph to decide which communication backend is viable by discovering cycles and validating memory constraints `[src/exo/master/placement.py:8-16]()`.

```mermaid
graph TD
    subgraph "Code Entity Space"
    PlaceFn["place_instance()"]
    FilterMem["filter_cycles_by_memory()"]
    GetJacclMat["get_mlx_jaccl_devices_matrix()"]
    GetRingHosts["get_mlx_ring_hosts_by_node()"]
    end

    subgraph "Topology Processing"
    PlaceFn --> FilterMem
    FilterMem --> GetJacclMat
    FilterMem --> GetRingHosts
    end
```

Sources: `[src/exo/master/placement.py:8-16]`, `[src/exo/master/placement_utils.py:21-38]()`

### Thunderbolt and IP Prioritization
Exo detects high-bandwidth connections (such as Thunderbolt bridges on macOS) via network profiling. The routing and placement layers inspect socket vs RDMA connection edges to select optimal transport layers.

Sources: `[src/exo/master/placement.py:31-37]`, `[src/exo/master/placement_utils.py:8-18]()`

---

## Distributed Execution Mechanisms

Once the backend is initialized via `[src/exo/worker/engines/mlx/utils_mlx.py:103-161]()`, distributed execution proceeds with specialized sharding strategies (`[src/exo/worker/engines/mlx/auto_parallel.py:27-144]()`).

### Staggered Pipeline Prefill
To prevent network congestion during pipeline parallel prefill, `exo` implements overlapping stages where ranks process the prompt through real caches offset by dummy iterations `[src/exo/worker/engines/mlx/generator/generate.py:165-197]()`.

Sources: `[src/exo/worker/engines/mlx/generator/generate.py:165-197]`, `[src/exo/worker/engines/mlx/auto_parallel.py:27-80]()`

---

## Error Handling and Failover

If distributed initialization or execution encounters errors (e.g., unreachable nodes or failed group handshakes), runners report status updates and handle task acknowledgements accordingly `[src/exo/worker/runner/runner.py:191-205]()`.

Sources: `[src/exo/worker/runner/runner.py:191-205]`, `[src/exo/worker/engines/mlx/utils_mlx.py:103-161]()`

---

# Page: Inference Execution

# Inference Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/worker/engines/image/builder.py](src/exo/worker/engines/image/builder.py)
- [src/exo/worker/runner/supervisor.py](src/exo/worker/runner/supervisor.py)
- [src/exo/worker/tests/unittests/conftest.py](src/exo/worker/tests/unittests/conftest.py)
- [src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py](src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py](src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py](src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py)
- [src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py](src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py)
- [src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py](src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py](src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py](src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py)
- [src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py](src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py)

</details>



This page provides an overview of the runner process isolation model, the runner state machine, and the primary runner types (LLM and image execution) within the `exo` distributed inference architecture. 

For deep technical details, refer to the child pages covering runner lifecycles, task planning, MLX model loading, distributed parallelism, and generation pipelines.

## Runner Process Isolation Model

To prevent memory leaks, segmentation faults, or hardware locks from crashing the central worker or master node, `exo` isolates model execution inside dedicated subprocesses managed by `RunnerSupervisor` [src/exo/worker/runner/supervisor.py:182-201](). The worker uses `AsyncProcess` to spawn runners, communicating via multiprocessing channels (`MpReceiver` and `MpSender`) for tasks, events, and cancellations [src/exo/worker/runner/supervisor.py:56-57]().

```mermaid
graph TB
    subgraph "Worker Process"
        Worker["Worker<br/>(src/exo/worker/main.py)"]
        Supervisor["RunnerSupervisor<br/>(src/exo/worker/runner/supervisor.py)"]
    end
    subgraph "Isolated Runner Process"
        RunnerProc["Runner Entrypoint<br/>(src/exo/worker/runner/bootstrap.py)"]
        EngineImpl["Engine / MLX Backend<br/>(src/exo/worker/engines/base.py)"]
    end
    Worker -->|"creates/supervises"| Supervisor
    Supervisor -->|"spawns AsyncProcess"| RunnerProc
    RunnerProc -->|"executes"| EngineImpl
    RunnerProc -->|"RunnerStatusUpdated"| Supervisor
```
**Diagram: Runner Process Isolation Architecture**

Sources: [src/exo/worker/runner/supervisor.py:56-72](), [src/exo/worker/runner/bootstrap.py:1-60]()

## Runner State Machine and Lifecycle

Runners progress through a strict state machine from initialization to termination [src/exo/shared/types/worker/runners.py:20-83](). `RunnerSupervisor` continuously monitors runner health, enforcing strict timeouts for startup, connection, loading, and warmup steps [src/exo/worker/runner/supervisor.py:101-119]().

```mermaid
stateDiagram-v2
    [*] --> RunnerIdle
    RunnerIdle --> RunnerConnecting : ConnectToGroup
    RunnerConnecting --> RunnerConnected : Distributed Init OK
    RunnerConnected --> RunnerLoading : LoadModel
    RunnerLoading --> RunnerLoaded : Weights Loaded
    RunnerLoaded --> RunnerWarmingUp : StartWarmup
    RunnerWarmingUp --> RunnerReady : Warmup Complete
    RunnerReady --> RunnerRunning : TextGeneration / ImageGeneration
    RunnerRunning --> RunnerReady : Task Complete
    RunnerReady --> RunnerShuttingDown : Shutdown Task
    RunnerRunning --> RunnerShuttingDown : Shutdown Task
    RunnerShuttingDown --> [*]
    RunnerIdle --> RunnerFailed : Timeout / Error
    RunnerConnecting --> RunnerFailed : Timeout / Error
    RunnerLoading --> RunnerFailed : Timeout / Error
    RunnerWarmingUp --> RunnerFailed : Timeout / Error
    RunnerReady --> RunnerFailed : Stall / Error
    RunnerRunning --> RunnerFailed : Stall / Error
    RunnerFailed --> [*]
```
**Diagram: Runner State Machine Transitions**

Sources: [src/exo/shared/types/worker/runners.py:25-83](), [src/exo/worker/runner/supervisor.py:101-120]()

For complete details on process supervision, diagnostics, stdio handling, and crash recovery, see [Runner Lifecycle](#5.1).

## Task Planning and Execution

Workers dispatch lifecycle and generation tasks to supervisors, which queue them to runner subprocesses [src/exo/worker/runner/supervisor.py:28-40](). Supported task types include model management (`LoadModel`, `DownloadModel`, `CreateRunner`), distributed synchronization (`ConnectToGroup`, `StartWarmup`), and execution (`TextGeneration`, `ImageGeneration`, `ImageEdits`, `CancelTask`, `Shutdown`) [src/exo/shared/types/tasks.py:28-40]().

For details on the worker's `plan()` decision logic and task dispatching semantics, see [Task Planning and Execution](#5.2).

Sources: [src/exo/shared/types/tasks.py:28-40](), [src/exo/worker/runner/supervisor.py:28-40]()

## MLX Backend and Distributed Parallelism

Runners leverage the MLX framework for hardware-accelerated inference (Metal on Apple Silicon, CPU/CUDA elsewhere) [src/exo/worker/runner/supervisor.py:122-123](). Model loading involves sharded weight ingestion (`load_mlx_items`), tokenizer setup, and `KVPrefixCache` management [src/exo/worker/engines/mlx/utils_mlx.py:1-60]().

Distributed multi-node instances utilize automatic sharding strategies:
- **Pipeline Parallelism**: Layers are partitioned across ranks with custom wrappers and prefill synchronization (`pipeline_auto_parallel`) [src/exo/worker/engines/mlx/utils_mlx.py:63]()
- **Tensor Parallelism**: Layers split internal dimensions across nodes (`tensor_auto_parallel`)

For deep dives into backend initialization, model loading, and deadlock prevention, see:
- [MLX Backend and Model Loading](#5.3)
- [Distributed Parallelism Implementation](#5.4)

Sources: [src/exo/worker/runner/supervisor.py:122-123](), [src/exo/worker/engines/mlx/utils_mlx.py:1-100]()

## Generation Pipelines: Text and Image

Inference execution supports two primary runner engine types:

1. **Text Generation Pipeline**: Orchestrated via `mlx_generate`, handling chat template parsing, prefix cache lookups, prefill stages, decode loops, logit processing, stop sequences, and tool call parsers [src/exo/worker/engines/mlx/generator/generate.py:1-50]().
2. **Image Generation Pipeline**: Orchestrated via `MfluxBuilder` and `ImageEngine`, driving `DistributedImageModel` instances for diffusion tasks (e.g., FLUX, Qwen adapters) with Classifier-Free Guidance (CFG) parallelism [src/exo/worker/engines/image/builder.py:100-148]().

For detailed generation flows, samplers, model registries, and image editing implementations, see:
- [Text Generation Pipeline](#5.5)
- [Image Generation Pipeline](#5.6)

Sources: [src/exo/worker/engines/image/builder.py:100-148](), [src/exo/worker/engines/mlx/generator/generate.py:1-50]()

## Child Pages

- [Runner Lifecycle](#5.1) — Runner state machine, RunnerSupervisor process management, timeouts, stdio handling, diagnostics, and crash recovery.
- [Task Planning and Execution](#5.2) — Worker `plan()` decision logic, task dispatching, and task type definitions.
- [MLX Backend and Model Loading](#5.3) — MLX distributed init, sharded loading, tokenizers, and KV prefix caching.
- [Distributed Parallelism Implementation](#5.4) — Pipeline and tensor auto-parallelism, custom layer wrappers, and deadlock prevention.
- [Text Generation Pipeline](#5.5) — The `mlx_generate` flow, prefill, decode loop, samplers, tool calls, and model family registries.
- [Image Generation Pipeline](#5.6) — Diffusion adapters, FLUX/Qwen support, CFG parallelism, and primary output node coordination.

---

# Page: Runner Lifecycle

# Runner Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [src/exo/routing/tests/__init__.py](src/exo/routing/tests/__init__.py)
- [src/exo/routing/tests/test_topic_router.py](src/exo/routing/tests/test_topic_router.py)
- [src/exo/routing/tests/test_unreadable_messages.py](src/exo/routing/tests/test_unreadable_messages.py)
- [src/exo/utils/async_process.py](src/exo/utils/async_process.py)
- [src/exo/utils/channels.py](src/exo/utils/channels.py)
- [src/exo/utils/tests/test_async_process.py](src/exo/utils/tests/test_async_process.py)
- [src/exo/utils/tests/test_channels.py](src/exo/utils/tests/test_channels.py)
- [src/exo/worker/engines/image/builder.py](src/exo/worker/engines/image/builder.py)
- [src/exo/worker/runner/bootstrap.py](src/exo/worker/runner/bootstrap.py)
- [src/exo/worker/runner/diagnostics.py](src/exo/worker/runner/diagnostics.py)
- [src/exo/worker/runner/supervisor.py](src/exo/worker/runner/supervisor.py)
- [src/exo/worker/tests/unittests/conftest.py](src/exo/worker/tests/unittests/conftest.py)
- [src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py](src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py](src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py](src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py)
- [src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py](src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py)
- [src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py](src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py)
- [src/exo/worker/tests/unittests/test_runner/test_out_of_memory_diagnostic.py](src/exo/worker/tests/unittests/test_runner/test_out_of_memory_diagnostic.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_blocked_holding_the_gil.py](src/exo/worker/tests/unittests/test_runner/test_runner_blocked_holding_the_gil.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_shutdown.py](src/exo/worker/tests/unittests/test_runner/test_runner_shutdown.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py](src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py](src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py)
- [src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py](src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py)

</details>



## Purpose and Scope

This page details the lifecycle management of inference runners in `exo`. It covers the strictly-ordered state machine (`Idle` through `Ready`, `Running`, `Failed`, and `Shutdown`), the `RunnerSupervisor` process management architecture, process isolation via `AsyncProcess`, stdio capture and diagnostics collection, inter-process communication channels (`mp_channel`), timeout guards, and crash recovery.

Sources:
- [src/exo/worker/runner/supervisor.py:1-125]()
- [src/exo/worker/runner/bootstrap.py:1-110]()

---

## Runner State Machine and Status Types

### Runner Status Hierarchy

The runner's state is represented by a discriminated union of status types defined in `src/exo/shared/types/worker/runners.py`. Each status type is a tagged Pydantic model extending `BaseRunnerStatus`.

| Status Type | Purpose | Valid Task Acceptance |
|-------------|---------|-----------------------|
| `RunnerIdle` | Initial state prior to any initialization | `ConnectToGroup`, `LoadModel` |
| `RunnerConnecting` | Initializing the distributed backend (ring/Jaccl) | None (transitional) |
| `RunnerConnected` | Distributed network established successfully | `LoadModel` |
| `RunnerLoading` | Reading model shards and tokenizers | None (transitional) |
| `RunnerLoaded` | Model weights resident in memory | `StartWarmup` |
| `RunnerWarmingUp` | JIT-compiling kernels via trial inference | None (transitional) |
| `RunnerReady` | Fully operational, awaiting tasks | `TextGeneration`, `ImageGeneration`, `ImageEdits` |
| `RunnerRunning` | Actively processing tokens/images | None (transitional) |
| `RunnerShuttingDown` | Received `Shutdown` task, performing cleanup | None (transitional) |
| `RunnerShutdown` | Process exited successfully | None (terminal) |
| `RunnerFailed` | Unrecoverable error or crash occurred | `LoadModel` (for recovery retry) |

Sources:
- [src/exo/shared/types/worker/runners.py:20-83]()
- [src/exo/worker/runner/supervisor.py:22]()

### State Transition Diagram

```mermaid
stateDiagram-v2
    state "RunnerIdle" as Idle
    state "RunnerConnecting" as Connecting
    state "RunnerConnected" as Connected
    state "RunnerLoading" as Loading
    state "RunnerLoaded" as Loaded
    state "RunnerWarmingUp" as WarmingUp
    state "RunnerReady" as Ready
    state "RunnerRunning" as Running
    state "RunnerShuttingDown" as ShuttingDown
    state "RunnerShutdown" as Shutdown
    state "RunnerFailed" as Failed

    [*] --> Idle: "entrypoint()"
    
    Idle --> Connecting: "ConnectToGroup"
    Idle --> Loading: "LoadModel"
    
    Connecting --> Connected: "initialize_mlx()"
    Connecting --> Failed: "Timeout/Exception"
    
    Connected --> Loading: "LoadModel"
    Connected --> Failed: "Timeout/Exception"
    
    Loading --> Loaded: "Weights loaded"
    Loading --> Failed: "Exception or Timeout"
    
    Loaded --> WarmingUp: "StartWarmup"
    Loaded --> Failed: "Timeout/Exception"
    
    WarmingUp --> Ready: "warmup complete"
    WarmingUp --> Failed: "Exception"
    
    Ready --> Running: "TextGeneration"
    Ready --> Failed: "Exception"
    
    Running --> Ready: "Task complete"
    Running --> Failed: "Inference Exception"
    
    Failed --> Loading: "LoadModel retry"
    
    Idle --> ShuttingDown: "Shutdown"
    Connected --> ShuttingDown: "Shutdown"
    Loaded --> ShuttingDown: "Shutdown"
    Ready --> ShuttingDown: "Shutdown"
    Failed --> ShuttingDown: "Shutdown"
    
    ShuttingDown --> Shutdown: "Process exit"
    Shutdown --> [*]
```

Sources:
- [src/exo/worker/runner/bootstrap.py:40-90]()
- [src/exo/shared/types/worker/runners.py:71-83]()

---

## RunnerSupervisor Process Management and Stdio Handling

The `RunnerSupervisor` class oversees the runner subprocess. It encapsulates process creation via `AsyncProcess`, manages inter-process communication, and monitors operational health.

### Stdio Handling and Diagnostics

`RunnerStdioHandler` captures stdout and stderr from the isolated runner process, streaming them asynchronously to disk logs (`EXO_RUNNER_STDOUT_LOG`, `EXO_RUNNER_STDERR_LOG`) while feeding lines into a `RunnerDiagnosticCollector` [src/exo/worker/runner/supervisor.py:159-178]().

The `RunnerDiagnosticCollector` classifies stderr output into structured diagnostics such as:
- `RunnerMetalGpuTimeout`: GPU execution hanging or watchdog timeout [src/exo/worker/runner/diagnostics.py:42-43]()
- `RunnerMetalOutOfMemory`: Metal OOM errors during allocation or generation [src/exo/worker/runner/diagnostics.py:46-47]()
- `RunnerRingSocketReceivingError`: Network socket failures during distributed tensor/pipeline passes [src/exo/worker/runner/diagnostics.py:54-58]()
- `RunnerRingTransportError`: Aborted ring transport following persistent socket errors [src/exo/worker/runner/diagnostics.py:50-52]()

Sources:
- [src/exo/worker/runner/supervisor.py:159-178]()
- [src/exo/worker/runner/diagnostics.py:36-127]()

### Supervisor and Runner Code Entity Architecture

```mermaid
graph TD
    subgraph "Worker Space (src/exo/worker/)"
        Worker["Worker (main.py)"]
        Supervisor["RunnerSupervisor (supervisor.py)"]
        Handler["RunnerStdioHandler (supervisor.py)"]
        Collector["RunnerDiagnosticCollector (diagnostics.py)"]
    end

    subgraph "Runner Subprocess (src/exo/worker/runner/)"
        Proc["AsyncProcess (utils/async_process.py)"]
        Entry["entrypoint() (bootstrap.py)"]
        Runner["Runner (runner.py)"]
    end

    Worker -->|Spawns & Supervises| Supervisor
    Supervisor -->|Controls| Proc
    Supervisor -->|Uses| Handler
    Proc -->|Spawns| Entry
    Entry -->|Instantiates| Runner
    Runner -.->|Stdout/Stderr| Handler
    Handler -->|Record Lines| Collector
    Collector -.->|Diagnostics| Supervisor
```

Sources:
- [src/exo/worker/runner/supervisor.py:159-200]()
- [src/exo/worker/runner/bootstrap.py:95-154]()
- [src/exo/worker/runner/diagnostics.py:74-107]()

---

## IPC Channels and Communication Backbone

Communication between the parent worker process and the child runner process takes place over multiprocessing pipes wrapped with `mp_channel` from `src/exo/utils/channels.py`.

- **Event Channel (`_ev_recv`)**: Transmits `Event` objects and `RunnerTerminationError` instances from the runner back to the supervisor [src/exo/worker/runner/supervisor.py:44]().
- **Task Channel (`_task_sender`)**: Dispatches `Task` definitions (e.g., `LoadModel`, `StartWarmup`, `TextGeneration`, `Shutdown`) to the runner [src/exo/worker/runner/supervisor.py:42]().
- **Cancel Channel (`_cancel_sender`)**: Sends `TaskId` objects to signal immediate cancellation of in-flight inference tasks [src/exo/worker/runner/supervisor.py:43]().

The channel implementation ensures proper exception translation (`ClosedResourceError`, `BrokenResourceError`, `WouldBlock`) and supports immediate delivery flags (`send_immediately=True`) to prevent deadlocks when subprocesses hold the Python GIL during distributed initialisation [src/exo/utils/channels.py:38-198]().

Sources:
- [src/exo/utils/channels.py:38-198]()
- [src/exo/worker/runner/supervisor.py:42-65]()

---

## Timeouts and Crash Recovery

To prevent deadlocked workers or hung GPU drivers from stalling the entire cluster, `RunnerSupervisor` enforces strict timeout thresholds across all operational stages:

- `RUNNER_WATCH_INTERVAL = 5.0`s: Periodic health-check interval [src/exo/worker/runner/supervisor.py:77]().
- `RUNNER_STALL_TIMEOUT = 90.0`s: Maximum allowable duration without token generation or prefill progress [src/exo/worker/runner/supervisor.py:80]().
- `RUNNER_START_TIMEOUT = 300.0`s: Process bootstrap and initial imports [src/exo/worker/runner/supervisor.py:101]().
- `RUNNER_CONNECT_TIMEOUT = 120.0`s: Distributed group synchronization timeout [src/exo/worker/runner/supervisor.py:105]().
- `RUNNER_LOAD_TIMEOUT_BASE` + disk transfer rate: Weight loading timeout [src/exo/worker/runner/supervisor.py:109-130]().
- `RUNNER_WARMUP_TIMEOUT_BASE` + hardware warmup rate: Kernel compilation and warmup timeout [src/exo/worker/runner/supervisor.py:117-139]().
- `RUNNER_STOP_TIMEOUT = 60.0`s: Grace period for clean shutdown before issuing `SIGKILL` [src/exo/worker/runner/supervisor.py:88]().

### Crash Recovery Flow

When a runner process crashes or times out:
1. The supervisor catches the failure in `_check_runner()` [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py:91]().
2. In-flight tasks receive an `ErrorChunk` with error code `model_failed`, notifying the API [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py:96-102]().
3. A `RunnerStatusUpdated` event with `RunnerFailed` (including captured stderr diagnostics) is emitted [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py:104-105]().
4. The worker applies backoff policies and schedules a replacement runner or error propagation.

Sources:
- [src/exo/worker/runner/supervisor.py:74-140]()
- [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py:85-110]()

---

## Bootstrap and Process Initialization

The runner executable environment is configured in `src/exo/worker/runner/bootstrap.py`:

- **Parent Process Bonding (`exit_with_parent`)**: Spawns a daemon thread that monitors the parent worker process via `multiprocessing.parent_process().join()`. If the parent dies ungracefully, the child runner calls `os._exit(1)` to prevent orphan resource leaks [src/exo/worker/runner/bootstrap.py:67-92]().
- **File Descriptor Limits**: Increases `RLIMIT_NOFILE` soft limits up to 2048 to accommodate distributed sockets and tensor ring connections [src/exo/worker/runner/bootstrap.py:107-108]().
- **Fast Synchronization**: Configures `EXO_FAST_SYNCH` and `MLX_METAL_FAST_SYNCH` environment variables based on instance topology and model capabilities [src/exo/worker/runner/bootstrap.py:47-64]().
- **Builder Selection**: Instantiates either an `MlxBuilder` (for text LLMs via MLX) or an `MfluxBuilder` (for image diffusion models) [src/exo/worker/runner/bootstrap.py:124-142]().

Sources:
- [src/exo/worker/runner/bootstrap.py:1-161]()

---

# Page: Task Planning and Execution

# Task Planning and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/tests/test_request_images_sent.py](src/exo/api/tests/test_request_images_sent.py)
- [src/exo/shared/types/tasks.py](src/exo/shared/types/tasks.py)
- [src/exo/worker/plan.py](src/exo/worker/plan.py)
- [src/exo/worker/tests/constants.py](src/exo/worker/tests/constants.py)
- [src/exo/worker/tests/unittests/test_deletion_request.py](src/exo/worker/tests/unittests/test_deletion_request.py)
- [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py](src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py](src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py)
- [src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py](src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py)
- [src/exo/worker/tests/unittests/test_plan/test_warmup.py](src/exo/worker/tests/unittests/test_plan/test_warmup.py)
- [src/exo/worker/tests/unittests/test_request_images.py](src/exo/worker/tests/unittests/test_request_images.py)

</details>



## Purpose and Scope

This document details the worker-side task planning and execution system in `exo`. The planning loop, driven by `src/exo/worker/plan.py` [src/exo/worker/plan.py:46-95](), determines what action a worker node should take at any given execution cycle by evaluating local `RunnerSupervisor` processes, instance assignments, download progress, and global task queues. 

It implements a priority-based state machine that sequences operations in a strict order: task cancellation, runner cleanup, runner creation, model downloading, distributed backend connection, model weight loading, warmup execution, and task forwarding (text/image generation).

For details regarding master-to-worker task assignment, see [Master and Worker Roles](3.3). For runner process isolation and IPC, see [Runner Lifecycle](5.1). For backend execution, see [MLX Backend and Model Loading](5.3).

Sources: [src/exo/worker/plan.py:46-95](), [src/exo/shared/types/tasks.py:1-103]()

---

## Planning Architecture and Code Mapping

The task planning system relies on a stateless decision function, `plan()`, invoked repeatedly by the `Worker` within its `plan_step` execution loop. 

### Diagram: Planning Architecture to Code Entities

```mermaid
graph TD
    subgraph "Worker Orchestration (src/exo/worker/main.py)"
        Worker["Worker.plan_step()"] --> ReadState["Read State Replica"]
        Worker --> GetRunners["Collect RunnerSupervisor"]
    end

    subgraph "Decision Logic (src/exo/worker/plan.py)"
        ReadState --> Plan["plan(node_id, runners, global_download_status, instances, all_runners, tasks, ...)"]
        GetRunners --> Plan
        Plan --> Cancel["_cancel_tasks()"]
        Plan --> Kill["_kill_runner()"]
        Plan --> Create["_create_runner()"]
        Plan --> Download["_model_needs_download()"]
        Plan --> Backend["_init_distributed_backend()"]
        Plan --> Load["_load_model()"]
        Plan --> Warmup["_ready_to_warmup()"]
        Plan --> Pending["_pending_tasks()"]
    end

    subgraph "Execution & Dispatch (src/exo/worker/runner/supervisor.py)"
        Cancel --> EmitTask["Emit TaskCreated / Dispatch"]
        Kill --> EmitTask
        Create --> EmitTask
        Download --> EmitTask
        Backend --> EmitTask
        Load --> EmitTask
        Warmup --> EmitTask
        Pending --> EmitTask
    end

    style Plan stroke-width:2px
    style Worker stroke-width:2px
```

**Diagram: Mapping planning logic functions to code components**

Sources: [src/exo/worker/plan.py:46-95]()

---

## The plan() Function and Priority Sequence

The core decision logic resides in `plan()` [src/exo/worker/plan.py:46-95](), which evaluates conditions in order using Python's short-circuiting `or` operator. This guarantees that destructive or corrective actions take precedence over progressive initialization steps.

```python
return (
    _cancel_tasks(live, tasks)
    or _kill_runner(live, all_runners, instances)
    or _create_runner(
        node_id, runners, all_runners, instances, instance_backoff, exits_in_flight
    )
    or _model_needs_download(
        node_id,
        live,
        global_download_status,
        download_backoff,
        failed_download_backoff or KeyedBackoff(),
    )
    or _init_distributed_backend(settled, all_runners)
    or _load_model(settled, all_runners, global_download_status)
    or _ready_to_warmup(settled, all_runners)
    or _pending_tasks(live, tasks, all_runners)
)
```

Sources: [src/exo/worker/plan.py:78-95]()

---

## Detailed Task Types and Priority Breakdown

Tasks in `exo` derive from `BaseTask` and represent discrete units of work managed by the worker and its runners [src/exo/shared/types/tasks.py:33-37]().

### 1. Cancel Tasks (`CancelTask`)
* **Function**: `_cancel_tasks()`
* **Definition**: `CancelTask(BaseTask)` [src/exo/shared/types/tasks.py:67-70]()
* **Role**: Checks if active tasks in runner queues have been marked cancelled in global state, instructing the runner to abort execution of `cancelled_task_id`.

### 2. Shutdown (`Shutdown`)
* **Function**: `_kill_runner()` [src/exo/worker/plan.py:124-142]()
* **Definition**: `Shutdown(BaseTask)` [src/exo/shared/types/tasks.py:88-89]()
* **Role**: Highest priority lifecycle cleanup task. Emitted when an instance is removed from the global state, when a runner reports `RunnerFailed`, or when a peer runner in a distributed instance has failed [src/exo/worker/plan.py:132-141]().

### 3. Create Runner (`CreateRunner`)
* **Function**: `_create_runner()` [src/exo/worker/plan.py:144-184]()
* **Definition**: `CreateRunner(BaseTask)` [src/exo/shared/types/tasks.py:39-40]()
* **Role**: Instantiates a new runner supervisor when shard assignments designate this node (`node_id`) but no active `RunnerSupervisor` exists [src/exo/worker/plan.py:152-158](). Respects `instance_backoff` and exits-in-flight constraints [src/exo/worker/plan.py:163-177]().

### 4. Download Model (`DownloadModel`)
* **Function**: `_model_needs_download()`
* **Definition**: `DownloadModel(BaseTask)` [src/exo/shared/types/tasks.py:43-44]()
* **Role**: Dispatched when a runner is idle but the required `ShardMetadata` weights are missing locally [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py:35-71]().

### 5. Connect to Group (`ConnectToGroup`)
* **Function**: `_init_distributed_backend()`
* **Definition**: `ConnectToGroup(BaseTask)` [src/exo/shared/types/tasks.py:51-52]()
* **Role**: Prepares multi-node instances to join distributed transport rings (such as MLX TCP/IP or RDMA groups) once all runners are connected [src/exo/worker/plan.py:91]().

### 6. Load Model (`LoadModel`)
* **Function**: `_load_model()`
* **Definition**: `LoadModel(BaseTask)` [src/exo/shared/types/tasks.py:47-48]()
* **Role**: Triggered when all shards for a distributed instance have completed downloading globally (`DownloadCompleted`), allowing memory weight loading to proceed across nodes [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py:73-124]().

### 7. Start Warmup (`StartWarmup`)
* **Function**: `_ready_to_warmup()`
* **Definition**: `StartWarmup(BaseTask)` [src/exo/shared/types/tasks.py:55-56]()
* **Role**: Initiates dummy inference passes to pre-heat KV caches and hardware allocations. Uses rank-based staging: non-zero ranks start when peers are loaded or warming up [src/exo/worker/tests/unittests/test_plan/test_warmup.py:28-72](), while rank zero waits until all peers enter `RunnerWarmingUp` [src/exo/worker/tests/unittests/test_plan/test_warmup.py:73-114]().

### 8. Inference Tasks (`TextGeneration`, `ImageGeneration`, `ImageEdits`)
* **Function**: `_pending_tasks()`
* **Definitions**: 
  - `TextGeneration(BaseTask)` [src/exo/shared/types/tasks.py:59-64]()
  - `ImageGeneration(BaseTask)` [src/exo/shared/types/tasks.py:72-77]()
  - `ImageEdits(BaseTask)` [src/exo/shared/types/tasks.py:80-85]()
* **Role**: Forwarded to runners once all instance peers reach `RunnerReady` or `RunnerRunning` states [src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py:35-85]().

Sources: [src/exo/shared/types/tasks.py:33-103](), [src/exo/worker/plan.py:78-184]()

---

## Task Dispatching and RunnerSupervisor Integration

Once `plan()` selects a task, the `Worker` dispatches it to the relevant subsystem or `RunnerSupervisor` instance.

### Diagram: Task Dispatch and Inter-Process Communication

```mermaid
graph TD
    subgraph "Worker Process (src/exo/worker/main.py)"
        PlanCall["plan() returns Task"] --> MatchTask["Match Task Type"]
        MatchTask -->|CreateRunner| CreateSup["_create_supervisor(task)"]
        MatchTask -->|TextGeneration / ImageGeneration| DispatchSup["RunnerSupervisor.start_task(task)"]
        MatchTask -->|DownloadModel| DispatchDown["DownloadCoordinator.enqueue()"]
    end

    subgraph "Supervisor & IPC (src/exo/worker/runner/supervisor.py)"
        DispatchSup --> MpSend["MpSender.send(task)"]
    end

    subgraph "Runner Subprocess (src/exo/worker/runner/bootstrap.py)"
        MpSend --> MpRecv["MpReceiver.receive()"]
        MpRecv --> RunnerMain["Runner.main() / Execution Engine"]
    end

    style DispatchSup stroke-width:2px
    style RunnerMain stroke-width:2px
```

**Diagram: Code entity flow for task dispatching through RunnerSupervisor**

Sources: [src/exo/worker/runner/supervisor.py:1-120](), [src/exo/worker/runner/bootstrap.py:40-90]()

Sources: [src/exo/worker/plan.py:46-95](), [src/exo/worker/runner/supervisor.py:1-120](), [src/exo/shared/types/tasks.py:1-103]()

---

# Page: MLX Backend and Model Loading

# MLX Backend and Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typings/mlx_lm/models/cache.pyi](.typings/mlx_lm/models/cache.pyi)
- [src/exo/shared/models/model_cards.py](src/exo/shared/models/model_cards.py)
- [src/exo/shared/types/chunks.py](src/exo/shared/types/chunks.py)
- [src/exo/shared/types/worker/runner_response.py](src/exo/shared/types/worker/runner_response.py)
- [src/exo/worker/engines/mlx/auto_parallel.py](src/exo/worker/engines/mlx/auto_parallel.py)
- [src/exo/worker/engines/mlx/cache.py](src/exo/worker/engines/mlx/cache.py)
- [src/exo/worker/engines/mlx/constants.py](src/exo/worker/engines/mlx/constants.py)
- [src/exo/worker/engines/mlx/generator/generate.py](src/exo/worker/engines/mlx/generator/generate.py)
- [src/exo/worker/engines/mlx/patches/__init__.py](src/exo/worker/engines/mlx/patches/__init__.py)
- [src/exo/worker/engines/mlx/patches/opt_batch_gen.py](src/exo/worker/engines/mlx/patches/opt_batch_gen.py)
- [src/exo/worker/engines/mlx/tests/test_batch_gen_patch.py](src/exo/worker/engines/mlx/tests/test_batch_gen_patch.py)
- [src/exo/worker/engines/mlx/tests/test_extract_top_logprobs.py](src/exo/worker/engines/mlx/tests/test_extract_top_logprobs.py)
- [src/exo/worker/engines/mlx/tests/test_reuse_detokenizer.py](src/exo/worker/engines/mlx/tests/test_reuse_detokenizer.py)
- [src/exo/worker/engines/mlx/utils_mlx.py](src/exo/worker/engines/mlx/utils_mlx.py)
- [src/exo/worker/runner/runner.py](src/exo/worker/runner/runner.py)
- [src/exo/worker/tests/unittests/test_mlx/conftest.py](src/exo/worker/tests/unittests/test_mlx/conftest.py)
- [src/exo/worker/tests/unittests/test_mlx/test_auto_parallel.py](src/exo/worker/tests/unittests/test_mlx/test_auto_parallel.py)
- [src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py](src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py)
- [src/exo/worker/tests/unittests/test_mlx/test_pipeline_prefill_callbacks.py](src/exo/worker/tests/unittests/test_mlx/test_pipeline_prefill_callbacks.py)
- [src/exo/worker/tests/unittests/test_mlx/test_prefix_cache_limits.py](src/exo/worker/tests/unittests/test_mlx/test_prefix_cache_limits.py)
- [src/exo/worker/tests/unittests/test_mlx/test_prompt_waits_for_decode_step.py](src/exo/worker/tests/unittests/test_mlx/test_prompt_waits_for_decode_step.py)
- [src/exo/worker/tests/unittests/test_mlx/test_tokenizers.py](src/exo/worker/tests/unittests/test_mlx/test_tokenizers.py)
- [src/exo/worker/tests/unittests/test_runner/test_event_ordering.py](src/exo/worker/tests/unittests/test_runner/test_event_ordering.py)

</details>



## Purpose and Scope

This page documents the MLX backend's distributed initialization, model loading mechanisms, tokenizer handling, and KV cache management. The MLX backend executes inference tasks on Apple Silicon devices using the MLX framework with support for both single-node and distributed multi-node execution.

For the overall runner lifecycle and state machine, see [Runner Lifecycle](). For task planning and execution, see [Task Planning and Execution](). For distributed parallelism strategies, see [Distributed Parallelism Implementation]().

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:1-171](), [src/exo/worker/engines/mlx/generator/generate.py:1-106]()

---

## MLX Distributed Initialization

The MLX backend supports two distributed communication backends: **Ring** (TCP/IP) and **Jaccl** (RDMA). Initialization is orchestrated by `initialize_mlx` and `mlx_distributed_init`.

### Initialization Flow

```mermaid
flowchart TB
    Start[""initialize_mlx(bound_instance)""] --> CheckMulti{"{"}len(node_to_runner) > 1?{"}"}
    CheckMulti -->|No| Error[""AssertionError: Single node instances should not call this""]
    CheckMulti -->|Yes| InitDist[""mlx_distributed_init(bound_instance)""]
    InitDist --> CheckBackend{"{"}Instance Type?{"}"}
    
    CheckBackend -->|MlxRingInstance| RingSetup[""Setup Ring Backend""]
    CheckBackend -->|MlxJacclInstance| JacclSetup[""Setup Jaccl Backend""]
    
    RingSetup --> RingFile[""Create coordination file: hosts_{instance_id}_{rank}.json""]
    RingFile --> RingHosts[""Write HostList JSON from hosts_by_node""]
    RingHosts --> RingEnv[""Set environment: MLX_HOSTFILE, MLX_RANK""]
    RingEnv --> RingInit[""mx.distributed.init(backend='ring', strict=True)""]
    
    JacclSetup --> JacclFile[""Create coordination file: hosts_{instance_id}_{rank}.json""]
    JacclFile --> JacclMatrix[""Write jaccl_devices matrix (RDMA connectivity)""]
    JacclMatrix --> JacclEnv[""Set environment: MLX_IBV_DEVICES, MLX_RANK, MLX_JACCL_COORDINATOR""]
    JacclEnv --> JacclInit[""mx.distributed.init(backend='jaccl', strict=True)""]
    
    RingInit --> Return[""Return mx.distributed.Group""]
    JacclInit --> Return
```

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:103-161]()

### Ring Backend (TCP/IP)
The Ring backend uses TCP/IP for inter-node communication. Configuration is provided via a temporary JSON hostfile:
- **`MLX_HOSTFILE`**: Path to a JSON file containing a list of peer addresses [src/exo/worker/engines/mlx/utils_mlx.py:129]().
- **`MLX_RANK`**: The integer rank of the current node in the cluster [src/exo/worker/engines/mlx/utils_mlx.py:130]().

### Jaccl Backend (RDMA)
The Jaccl backend utilizes RDMA via `jaccl` for high-performance communication:
- **`MLX_IBV_DEVICES`**: Path to a JSON file containing the RDMA connectivity matrix [src/exo/worker/engines/mlx/utils_mlx.py:153]().
- **`MLX_RANK`**: The integer rank of the current node [src/exo/worker/engines/mlx/utils_mlx.py:154]().
- **`MLX_JACCL_COORDINATOR`**: The address of the coordinator node for the JACCL group [src/exo/worker/engines/mlx/utils_mlx.py:155]().

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:103-161]()

---

## Model Loading and Shard Management

Model loading is handled by `load_mlx_items` and `load_model_checked`, which dispatches to single-device or distributed loading paths.

### Loading Mechanisms

| Loading Mode | Function | Strategy | Progress Tracking |
|--------------|----------|----------|-------------------|
| **Single Device** | `load_model` | Lazy via `mlx_lm` | Layer-by-layer evaluation [src/exo/worker/engines/mlx/utils_mlx.py:167-188]() |
| **Distributed** | `shard_and_load` | Lazy loading + Sharding | Distributed timeouts & callbacks [src/exo/worker/engines/mlx/utils_mlx.py:1-188]() |

### Weight Verification and Safety
- **`_record_loaded_weight_names`**: A context manager wrapping `nn.Module.load_weights` to audit parameter names passed during loading [src/exo/worker/engines/mlx/utils_mlx.py:167-186]().
- **`MissingWeightsError`**: Raised when checkpoint weights fail to provide all parameters required by the model class [src/exo/worker/engines/mlx/utils_mlx.py:163-165]().

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:163-188]()

---

## Tokenizer Loading and Compatibility Patches

Tokenizers are loaded through registry helpers and utility functions.

- **Transformers 5.x Patches**: Includes monkey-patches for `transformers` 5.x compatibility where `bytes_to_unicode` is dynamically bound if missing from older tokenizer scripts like Kimi's `tokenization_kimi.py` [src/exo/worker/engines/mlx/utils_mlx.py:13-24]().
- **Tokenizer Utilities**: Integration with `load_tokenizer` from `mlx_lm.tokenizer_utils` [src/exo/worker/engines/mlx/utils_mlx.py:46-48]().

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:13-48]()

---

## KV Cache Management

Exo implements a sophisticated caching layer (`KVPrefixCache`) to enable prompt reuse and efficient distributed prefilling.

### KVPrefixCache
The `KVPrefixCache` class manages a collection of KV caches indexed by their prompt token prefixes [src/exo/worker/engines/mlx/cache.py:187-202]().

- **Prefix Matching**: Finds common prompt prefixes to reuse precomputed key-value states.
- **Eviction Thresholds**: Evicts entries based on memory pressure thresholds (`EXO_MEMORY_THRESHOLD`, defaults based on total system RAM: e.g., 85% for >=128GB, 80% for >=64GB, 75% for >=32GB, otherwise 70%) [src/exo/worker/engines/mlx/cache.py:35-48]() as well as maximum entry counts (`EXO_PREFIX_CACHE_MAX_ENTRIES`, default 64) and byte limits (`EXO_PREFIX_CACHE_MAX_BYTES`) [src/exo/worker/engines/mlx/cache.py:54-59]().
- **SSM and Non-KV State Support**: Manages `CacheSnapshot` and specialized structures (such as `DeepseekV4Cache` or `ArraysCache`) to capture and restore non-trimmable hidden states [src/exo/worker/engines/mlx/cache.py:62-185]().

### Cache Types
Exo leverages MLX cache implementations [src/exo/worker/engines/mlx/cache.py:10-16]():
- `KVCache`: Standard key-value cache.
- `RotatingKVCache`: Fixed-size cache for long contexts.
- `QuantizedKVCache`: Quantized key-value cache.
- `DeepseekV4Cache`: Specialized cache for DeepSeek architectures.
- `ArraysCache`: Used for SSM and recurrent states.

Sources: [src/exo/worker/engines/mlx/cache.py:33-202]()

---

## Wired Memory Limits and Constants

To maintain system stability on Apple Silicon macOS hosts, Exo configures memory limits and tuning constants.

- **Wired Memory Limit**: Configured via model requirements and device working set limits.
- **Constants**: Defined in `src/exo/worker/engines/mlx/constants.py`, including parameters such as `TRUST_REMOTE_CODE`, default quantization bits, group sizes, and cache parameters [src/exo/worker/engines/mlx/utils_mlx.py:30-41](), [src/exo/worker/engines/mlx/cache.py:21-27]().

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:30-41](), [src/exo/worker/engines/mlx/cache.py:21-27]()

---

## Code Entity Map

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        DistInit[""Distributed Initialization""]
        ModLoad[""Model Loading & Verification""]
        TokenLoad[""Tokenizer & Patches""]
        KVCacheMgt[""KV Cache & KVPrefixCache""]
    end

    subgraph "Code Entity Space"
        DistInit --> mlx_distributed_init[""mlx_distributed_init()""]
        DistInit --> mx_distributed_init[""mx.distributed.init()""]
        
        ModLoad --> load_model_checked[""load_model_checked()""]
        ModLoad --> record_weights["""_record_loaded_weight_names()""]
        ModLoad --> missing_weights[""MissingWeightsError""]
        
        TokenLoad --> bytes_to_unicode[""bytes_to_unicode patch""]
        TokenLoad --> load_tokenizer[""load_tokenizer()""]
        
        KVCacheMgt --> KVPrefixCache[""KVPrefixCache""]
        KVCacheMgt --> CacheSnapshot[""CacheSnapshot""]
        KVCacheMgt --> make_kv_cache[""make_kv_cache()""]
    end
```

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:13-188](), [src/exo/worker/engines/mlx/cache.py:62-202]()

---

# Page: Distributed Parallelism Implementation

# Distributed Parallelism Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/inference_model_cards/glm/mlx-community--GLM-5.3-4bit.toml](resources/inference_model_cards/glm/mlx-community--GLM-5.3-4bit.toml)
- [src/exo/shared/models/model_cards.py](src/exo/shared/models/model_cards.py)
- [src/exo/shared/types/chunks.py](src/exo/shared/types/chunks.py)
- [src/exo/shared/types/worker/runner_response.py](src/exo/shared/types/worker/runner_response.py)
- [src/exo/worker/engines/mlx/auto_parallel.py](src/exo/worker/engines/mlx/auto_parallel.py)
- [src/exo/worker/engines/mlx/cache.py](src/exo/worker/engines/mlx/cache.py)
- [src/exo/worker/engines/mlx/generator/generate.py](src/exo/worker/engines/mlx/generator/generate.py)
- [src/exo/worker/engines/mlx/models/glm/glm_moe_dsa.py](src/exo/worker/engines/mlx/models/glm/glm_moe_dsa.py)
- [src/exo/worker/engines/mlx/models/glm/tests/test_glm_moe_dsa.py](src/exo/worker/engines/mlx/models/glm/tests/test_glm_moe_dsa.py)
- [src/exo/worker/engines/mlx/sharding/pipeline.py](src/exo/worker/engines/mlx/sharding/pipeline.py)
- [src/exo/worker/engines/mlx/utils_mlx.py](src/exo/worker/engines/mlx/utils_mlx.py)
- [src/exo/worker/runner/runner.py](src/exo/worker/runner/runner.py)
- [src/exo/worker/tests/unittests/test_mlx/conftest.py](src/exo/worker/tests/unittests/test_mlx/conftest.py)
- [src/exo/worker/tests/unittests/test_mlx/test_auto_parallel.py](src/exo/worker/tests/unittests/test_mlx/test_auto_parallel.py)
- [src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py](src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py)
- [src/exo/worker/tests/unittests/test_mlx/test_pipeline_gather.py](src/exo/worker/tests/unittests/test_mlx/test_pipeline_gather.py)
- [src/exo/worker/tests/unittests/test_mlx/test_pipeline_prefill_callbacks.py](src/exo/worker/tests/unittests/test_mlx/test_pipeline_prefill_callbacks.py)
- [src/exo/worker/tests/unittests/test_mlx/test_slow_peer.py](src/exo/worker/tests/unittests/test_mlx/test_slow_peer.py)
- [src/exo/worker/tests/unittests/test_mlx/test_tokenizers.py](src/exo/worker/tests/unittests/test_mlx/test_tokenizers.py)
- [src/exo/worker/tests/unittests/test_runner/test_event_ordering.py](src/exo/worker/tests/unittests/test_runner/test_event_ordering.py)

</details>



This page explains how `exo` transforms standard MLX models into distributed versions using pipeline and tensor parallelism. These transformations occur during the model loading phase within the runner process, injecting communication primitives directly into the model's computation graph.

## Overview of Parallelism Transformation

The transformation process is driven by the `shard_and_load` function, which applies either `pipeline_auto_parallel` or `tensor_auto_parallel` based on the provided `ShardMetadata`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User requests distributed inference"]
    end

    subgraph "Code Entity Space"
        direction TB
        SM["ShardMetadata<br/>(PipelineShardMetadata / TensorShardMetadata)"]
        SAL["shard_and_load()<br/>src/exo/worker/engines/mlx/utils_mlx.py"]
        PAP["pipeline_auto_parallel()<br/>src/exo/worker/engines/mlx/auto_parallel.py"]
        TAP["tensor_auto_parallel()<br/>src/exo/worker/engines/mlx/auto_parallel.py"]
        
        SAL -->|if Pipeline| PAP
        SAL -->|if Tensor| TAP
        PAP --> PW["PipelineFirstLayer / PipelineLastLayer"]
        TAP --> TS["Model-Specific Sharding Strategy"]
    end
    
    UserReq -.-> SM
    SM --> SAL
```

Sources: [src/exo/worker/engines/mlx/utils_mlx.py](), [src/exo/worker/engines/mlx/auto_parallel.py]()

## Pipeline Parallelism Implementation

Pipeline parallelism distributes contiguous ranges of model layers across nodes. The implementation relies on wrapping the boundaries of these ranges with custom layers that handle `send` and `recv` operations.

### Custom Layer Wrappers

`exo` defines custom layer wrappers that delegate attribute access to an underlying original layer. This ensures that metadata (like head counts or hidden sizes) remains accessible after wrapping.

*   **`PipelineFirstLayer`**: Handles receiving activations from the previous rank.
    *   Calls `mx.distributed.recv_like` if the current rank `r > 0`.
    *   Forces evaluation of received data to avoid GPU timeouts during distributed synchronization.
*   **`PipelineLastLayer`**: Handles sending activations to the next rank.
    *   Calls `mx.distributed.send` to the next rank `(r + 1) % s`.
    *   Uses `mx.distributed.all_gather` to broadcast the final output to all participating nodes if it is the last rank, ensuring every node has the result for the next token's input.

**Key Functions:**
- `pipeline_auto_parallel`: Orchestrates the wrapping of the first and last layers of a shard range. [src/exo/worker/engines/mlx/auto_parallel.py:27-80]()
- `patch_pipeline_model`: Modifies the model's execution path to ensure the KV cache state depends on the generated logits, forcing execution of the distributed pipeline before the next step. [src/exo/worker/engines/mlx/auto_parallel.py:20-23]()

Sources: [src/exo/worker/engines/mlx/auto_parallel.py]()

### Pipeline Parallel Prefill and Slow-Peer Handling

For long prompts, `exo` implements `pipeline_parallel_prefill` to overlap computation across stages. It uses a staggered execution schedule where each rank processes real chunks of the prompt offset by "dummy" iterations. Slow-peer handling and gather mechanisms ensure that nodes stay synchronized even under uneven hardware performance constraints.

| Iteration | Rank 0 | Rank 1 | Rank 2 |
| :--- | :--- | :--- | :--- |
| 0 | Real Chunk 0 | Dummy | Dummy |
| 1 | Real Chunk 1 | Real Chunk 0 | Dummy |
| 2 | Real Chunk 2 | Real Chunk 1 | Real Chunk 0 |
| 3 | Dummy | Real Chunk 2 | Real Chunk 1 |

Sources: [src/exo/worker/engines/mlx/generator/generate.py:165-197]()

## Tensor Parallelism Implementation

Tensor parallelism shards individual weight matrices (Linear layers) across devices. `exo` supports this for specific architectures that define `supports_tensor = true` in their `ModelCard`.

### Sharding Strategies and Model Patching

The system uses architecture-specific patching logic to handle the nuances of different models (such as Llama, DeepSeek V3, Qwen, and GLM). `tensor_auto_parallel` uses helpers like `shard_linear` and `shard_inplace` with strategies like `"all-to-sharded"` and `"sharded-to-all"` to distribute column-parallel and row-parallel linear layers.

Sources: [src/exo/worker/engines/mlx/auto_parallel.py:82-144](), [src/exo/shared/models/model_cards.py:34]()

## Deadlock Prevention and Timeouts

Distributed operations in MLX can deadlock if one node fails or if the computation graph is evaluated out of sync. `exo` implements several mechanisms to prevent and recover from these states.

### eval_with_timeout

The evaluation watchdog pattern wraps `mx.eval()` with a background watchdog thread. If the evaluation takes longer than the specified threshold, the watchdog terminates the process with an exit code to prevent "zombie" runners from hanging the entire cluster.

```mermaid
sequenceDiagram
    participant R as Runner
    participant W as Watchdog Thread
    participant M as MLX Core
    
    R->>W: Start(timeout=60s)
    R->>M: mx.eval(item)
    M-->>R: Complete
    R->>W: Signal Completion
    Note over W: Thread Exits
    
    Note over R, M: -- If Timeout Occurs --
    W->>W: Wait(60s) expires
    W->>R: os._exit(1)
```

Sources: [src/exo/worker/engines/mlx/auto_parallel.py]()

### Distributed Barriers

`exo` uses `mx_barrier` (a distributed all-reduce on a dummy array) to synchronize nodes at critical lifecycle points, such as before model loading and after prefill.

Sources: [src/exo/worker/engines/mlx/utils_mlx.py]()

## Summary of Key Parallelism Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `pipeline_auto_parallel` | `src/exo/worker/engines/mlx/auto_parallel.py` | Top-level pipeline sharding logic. |
| `tensor_auto_parallel` | `src/exo/worker/engines/mlx/auto_parallel.py` | Top-level tensor sharding logic. |
| `PipelineFirstLayer` | `src/exo/worker/engines/mlx/auto_parallel.py` | Injects `recv` at shard start. |
| `PipelineLastLayer` | `src/exo/worker/engines/mlx/auto_parallel.py` | Injects `send` and `all_gather` at shard end. |
| `shard_and_load` | `src/exo/worker/engines/mlx/utils_mlx.py` | Orchestrates the full sharding/loading flow. |

Sources: [src/exo/worker/engines/mlx/auto_parallel.py](), [src/exo/worker/engines/mlx/utils_mlx.py]()

---

# Page: Text Generation Pipeline

# Text Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-4bit.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-4bit.toml)
- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-8bit.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-8bit.toml)
- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-bf16.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-bf16.toml)
- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-mxfp4.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-mxfp4.toml)
- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-nvfp4.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-27B-nvfp4.toml)
- [src/exo/api/adapters/chat_completions.py](src/exo/api/adapters/chat_completions.py)
- [src/exo/api/adapters/claude.py](src/exo/api/adapters/claude.py)
- [src/exo/api/adapters/ollama.py](src/exo/api/adapters/ollama.py)
- [src/exo/api/collected_response.py](src/exo/api/collected_response.py)
- [src/exo/api/tests/test_context_length_errors.py](src/exo/api/tests/test_context_length_errors.py)
- [src/exo/shared/models/model_cards.py](src/exo/shared/models/model_cards.py)
- [src/exo/shared/tests/test_resolve_reasoning_params.py](src/exo/shared/tests/test_resolve_reasoning_params.py)
- [src/exo/shared/types/chunks.py](src/exo/shared/types/chunks.py)
- [src/exo/shared/types/text_generation.py](src/exo/shared/types/text_generation.py)
- [src/exo/shared/types/worker/runner_response.py](src/exo/shared/types/worker/runner_response.py)
- [src/exo/worker/engines/mlx/auto_parallel.py](src/exo/worker/engines/mlx/auto_parallel.py)
- [src/exo/worker/engines/mlx/builder.py](src/exo/worker/engines/mlx/builder.py)
- [src/exo/worker/engines/mlx/cache.py](src/exo/worker/engines/mlx/cache.py)
- [src/exo/worker/engines/mlx/generator/batch_generate.py](src/exo/worker/engines/mlx/generator/batch_generate.py)
- [src/exo/worker/engines/mlx/generator/generate.py](src/exo/worker/engines/mlx/generator/generate.py)
- [src/exo/worker/engines/mlx/models/glm/reasoning.py](src/exo/worker/engines/mlx/models/glm/reasoning.py)
- [src/exo/worker/engines/mlx/models/glm/tests/test_reasoning_effort.py](src/exo/worker/engines/mlx/models/glm/tests/test_reasoning_effort.py)
- [src/exo/worker/engines/mlx/models/hy_v3/reasoning.py](src/exo/worker/engines/mlx/models/hy_v3/reasoning.py)
- [src/exo/worker/engines/mlx/utils_mlx.py](src/exo/worker/engines/mlx/utils_mlx.py)
- [src/exo/worker/engines/mlx/vision.py](src/exo/worker/engines/mlx/vision.py)
- [src/exo/worker/runner/context_length.py](src/exo/worker/runner/context_length.py)
- [src/exo/worker/runner/llm_inference/batch_generator.py](src/exo/worker/runner/llm_inference/batch_generator.py)
- [src/exo/worker/runner/runner.py](src/exo/worker/runner/runner.py)
- [src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py](src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py)
- [src/exo/worker/tests/unittests/test_runner/test_event_ordering.py](src/exo/worker/tests/unittests/test_runner/test_event_ordering.py)

</details>



## Purpose and Scope

This document describes how `exo` generates text tokens from prompts using the MLX inference engine. It covers the complete flow from chat template application and prompt normalization through KV prefix caching, staggered pipeline-parallel prefill, batch generation via `ExoBatchGenerator`, the `mlx_generate` decode loop, samplers/logits processors, stop sequences, reasoning/thinking modes, and context-length validation.

As a parent page, this section provides a high-level architectural overview. For deep dives into specific parser implementations, see [Tool Calls and Output Parsing](#5.5.1). For model family registrations and architecture specialization, see [Model Family Registry](#5.5.2).

## Generation Pipeline Overview

The text generation pipeline bridges natural language prompts and model specifications to concrete execution entities within the `Runner` and engine packages (`src/exo/worker/engines/mlx/generator/`).

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        Prompt["User Prompt & Messages"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Template["apply_chat_template()<br/>utils_mlx.py"]
        ThinkFix["fix_unmatched_think_end_tokens()<br/>utils_mlx.py"]
        CacheLookup["KVPrefixCache.get_kv_cache()<br/>cache.py"]
        Prefill["pipeline_parallel_prefill()<br/>generate.py"]
        Decode["ExoBatchGenerator / mlx_generate<br/>batch_generate.py"]
        Parsers["apply_all_parsers()<br/>model_output_parsers.py"]
    end

    Prompt --> Template
    Template --> ThinkFix
    ThinkFix --> CacheLookup
    CacheLookup --> Prefill
    Prefill --> Decode
    Decode --> Parsers
```

Sources: [src/exo/worker/engines/mlx/generator/generate.py:281-325](), [src/exo/worker/runner/llm_inference/batch_generator.py:163-215]()

## Prompt Normalization and Chat Templates

Before executing forward passes, incoming chat messages must be flattened into a model-specific string format. 

### Chat Template Application
The `apply_chat_template` function in [src/exo/worker/engines/mlx/utils_mlx.py]() processes `TextGenerationTaskParams` using the HuggingFace tokenizer's native `apply_chat_template` interface. It normalizes roles (`user`, `assistant`, `system`), formats multi-turn histories, and encodes attached tool definitions.

### Thinking Tag Balancing
For reasoning models (such as DeepSeek-R1 or Qwen), `fix_unmatched_think_end_tokens` ensures tag syntax stability. If a prompt opens a `<think>` block without a corresponding closing tag, the token stream correctly initializes inside reasoning mode.

Sources: [src/exo/worker/engines/mlx/utils_mlx.py:653-751]()

## KV Prefix Cache

To optimize multi-turn dialogues and repeated system instructions, `exo` maintains a `KVPrefixCache` instance [src/exo/worker/engines/mlx/cache.py:187]() across inference iterations.

### Cache Lookup and SSM Snapshots
When a request is submitted, `KVPrefixCache.get_kv_cache()` evaluates token prefix matches against cached prompts. For models containing State Space Model (SSM) components or hybrid layers (like Mamba or DeepSeek-V4), non-KV state tensors are managed via `snapshot_ssm_states` and `CacheSnapshot` structures to ensure seamless state rolling.

Sources: [src/exo/worker/engines/mlx/cache.py:62-156](), [src/exo/worker/engines/mlx/generator/generate.py:42-51]()

## Prefill Phase and Pipeline Parallel Prefill

The prefill phase processes prompt tokens in bulk to populate the KV cache. In distributed deployments across multiple devices, `exo` utilizes a staggered execution strategy.

```mermaid
sequenceDiagram
    participant R0 as "Rank0"
    participant R1 as "Rank1"
    Note over R0,R1: "Pipeline Parallel Prefill (2 ranks, 2 chunks)"
    R0->>R0: "Real Chunk 0"
    R1->>R1: "Leading Dummy"
    R0->>R0: "Real Chunk 1"
    R1->>R1: "Real Chunk 0"
    R0->>R0: "Trailing Dummy"
    R1->>R1: "Real Chunk 1"
```

### Staggered Pipeline Prefill
The `pipeline_parallel_prefill` function splits prompt processing into chunked steps offset by leading and trailing dummy iterations across ranks. This overlaps communication and computation phases in pipeline-parallel shards without stalling downstream device ranks.

Sources: [src/exo/worker/engines/mlx/generator/generate.py:164-280]()

## Decode Loop, Samplers, and Stop Sequences

Token generation happens iteratively via `ExoBatchGenerator` [src/exo/worker/engines/mlx/generator/batch_generate.py:96]() and `mlx_generate`.

### Samplers and Logits Processors
Samplers and logits processors are constructed via `mlx_lm` helper utilities (`make_sampler`, `make_logits_processors`), applying temperature scaling, Top-P, Min-P, repetition penalties, and presence penalties.

### Stop Sequences
Custom stop sequences specified in `TextGenerationTaskParams` are tracked during token streaming. The generator buffers candidate tokens when a prefix of a stop sequence is matched until completion or divergence.

Sources: [src/exo/worker/engines/mlx/generator/generate.py:326-345](), [src/exo/worker/engines/mlx/generator/batch_generate.py:67-94]()

## Reasoning/Thinking Modes and Context Length Limits

### Reasoning Modes
Models with integrated chain-of-thought processing toggle specialized generation outputs. These states are handled via model-specific hooks and parsed into designated stream chunks. For details on how thinking and output parsers are structured per family, see [Tool Calls and Output Parsing](#5.5.1) and [Model Family Registry](#5.5.2).

### Context Length Limits
Before scheduling or executing inference tasks, `check_context_length` validates that the combined prompt token count and `max_output_tokens` do not exceed the model's maximum supported context window, raising an `InvalidRequestError` if limits are violated.

Sources: [src/exo/worker/runner/context_length.py](), [src/exo/worker/engines/mlx/generator/batch_generate.py:164-166]()

## Child Pages

- [Tool Calls and Output Parsing](#5.5.1) — Model output parsers, tool-call parsers, finish reasons, and SSE semantics.
- [Model Family Registry](#5.5.2) — Model architecture registration, family specs, and per-family extension packages.

---

# Page: Tool Calls and Output Parsing

# Tool Calls and Output Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/worker/engines/mlx/models/inkling/reasoning.py](src/exo/worker/engines/mlx/models/inkling/reasoning.py)
- [src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py](src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py)
- [src/exo/worker/runner/llm_inference/model_output_parsers.py](src/exo/worker/runner/llm_inference/model_output_parsers.py)
- [src/exo/worker/runner/llm_inference/tool_parsers.py](src/exo/worker/runner/llm_inference/tool_parsers.py)
- [src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py](src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py)
- [src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py](src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py)
- [src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py](src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py)
- [src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py](src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py)

</details>



This page covers the model output parsing and tool-call parsing mechanisms in `exo`, detailing how raw model token streams are translated into structured text chunks, reasoning/thinking tokens, and typed tool calls. It examines family-specific parser registration, argument schema coercion, finish reason handling, and streaming Server-Sent Events (SSE) semantics across architectures like GPT-OSS, DeepSeek (DSML), and Inkling.

## 1. Model Output Parsers and Core Data Flow

The runner output pipeline intercepts raw generation responses from MLX inference engines and passes them through a series of generators that handle thinking blocks, tool calls, reasoning token counting, and chunk mapping. 

The primary entry point is `apply_all_parsers` in `src/exo/worker/runner/llm_inference/model_output_parsers.py` [src/exo/worker/runner/llm_inference/model_output_parsers.py:54-103](). It inspects the model architecture via `architecture_for_model_class` [src/exo/worker/runner/llm_inference/model_output_parsers.py:15-66]() to locate a registered family-specific output parser. If a family-specific parser matches the model ID and prompt, it processes the generator; otherwise, it falls back to standard thinking tag detection and generic tool parsing [src/exo/worker/runner/llm_inference/model_output_parsers.py:68-99]().

```mermaid
graph TD
    A["RawTokenStream"] --> B["apply_all_parsers"]
    B --> C["FamilyOutputParser / parse_thinking_models"]
    C --> D["count_reasoning_tokens"]
    D --> E["map_responses_to_chunks"]
    E --> F["TokenChunk / ToolCallChunk / ErrorChunk"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `src/exo/worker/runner/llm_inference/model_output_parsers.py:54-103`*

Reasoning tokens are tracked dynamically by `count_reasoning_tokens`, which increments a counter whenever `is_thinking=True` and patches the completion token details on the final response usage metadata [src/exo/worker/runner/llm_inference/model_output_parsers.py:28-51](). `map_responses_to_chunks` then converts internal responses (`GenerationResponse` or `ToolCallResponse`) into API-compatible chunks (`TokenChunk`, `ToolCallChunk`, or `ErrorChunk`) [src/exo/worker/runner/llm_inference/model_output_parsers.py:121-158]().

Sources: `src/exo/worker/runner/llm_inference/model_output_parsers.py:1-188`

---

## 2. Tool Call Parsing and Schema Coercion

Tool parsers are defined by the `ToolParser` dataclass in `src/exo/worker/runner/llm_inference/tool_parsers.py`, which encapsulates start and end delimiters alongside an inner parser function [src/exo/worker/runner/llm_inference/tool_parsers.py:9-27](). 

When a model invokes a tool, the extracted arguments are frequently produced as raw strings or unstructured JSON. To ensure strict compliance with client expectations, `exo` implements robust schema coercion via `_coerce_tool_arg_with_schema` [src/exo/worker/runner/llm_inference/tool_parsers.py:49-147]():
- **Objects and Arrays**: JSON strings are parsed and recursively coerced against property schemas [src/exo/worker/runner/llm_inference/tool_parsers.py:67-107]().
- **Primitive Types**: Integers, numbers, booleans, and strings are coerced from string representations or float-encoded integers to match the expected JSON schema types [src/exo/worker/runner/llm_inference/tool_parsers.py:108-146]().
- **Fallbacks**: If a tool call is malformed, unclosed at generation termination, or fails parsing, `exo` gracefully yields the raw text rather than crashing the request, ensuring the client receives the model's textual output [src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py:69-107, test_parse_tool_calls.py:175-178]().

```mermaid
graph TD
    Sub["NaturalLanguageSpace"] -->|"ModelToolCallText"| TP["ToolParser.parse"]
    TP --> Coerce["_coerce_tool_arg_with_schema"]
    Coerce --> Schema["JSONSchemaValidation"]
    Schema -->|"CoercedToolCallItem"| Code["CodeEntitySpace"]

    style Sub fill:#none,stroke:#333,stroke-width:2px
    style TP fill:#none,stroke:#333,stroke-width:2px
    style Coerce fill:#none,stroke:#333,stroke-width:2px
    style Schema fill:#none,stroke:#333,stroke-width:2px
    style Code fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `src/exo/worker/runner/llm_inference/tool_parsers.py:9-188`, `src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py:69-178`*

Sources: `src/exo/worker/runner/llm_inference/tool_parsers.py:1-283`, `src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py:1-180`

---

## 3. Per-Family Output Parsers and Formats

Different model families use distinct formatting for reasoning blocks and tool calls. `exo` registers specialized parsers per architecture:

- **GPT-OSS / Harmony Format**: Handles recipient placements (e.g., `<|channel|>commentary to=functions.X ... <|message|>`) and analysis-then-tool-call sequences, ensuring thinking tokens are routed correctly with `is_thinking=True` [src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py:28-186]().
- **DeepSeek DSML (DeepSeek Structured Model Language)**: Parses custom invocation tags (e.g., `<|DSML|>` markers, `<invoke name="...">`, and parameter blocks) even when tokens are split unpredictably across chunks [src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py:144-191]().
- **Inkling**: Parses special tokens marking reasoning (`CONTENT_THINKING`), text (`CONTENT_TEXT`), and tool invocations (`INVOKE_TOOL_JSON`) with typed argument decoding [src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py:127-202]().

```mermaid
graph TD
    ModelReg["ModelFamilyRegistry"] -->|ArchitectureMatch| ParserSel{Parser Selection}
    ParserSel -->|GPT-OSS| GPT["parse_gpt_oss"]
    ParserSel -->|DeepSeek| DS["parse_deepseek_v32 / parse_deepseek_v4"]
    ParserSel -->|Inkling| Ink["parse_inkling"]
    ParserSel -->|Generic| Gen["ToolParser / parse_tool_calls"]

    style ModelReg fill:#none,stroke:#333,stroke-width:2px
    style ParserSel fill:#none,stroke:#333,stroke-width:2px
    style GPT fill:#none,stroke:#333,stroke-width:2px
    style DS fill:#none,stroke:#333,stroke-width:2px
    style Ink fill:#none,stroke:#333,stroke-width:2px
    style Gen fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `src/exo/worker/runner/llm_inference/model_output_parsers.py:54-103`, `src/exo/worker/engines/mlx/models/deepseek_v3/parser.py:18`*

Sources: `src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py:1-201`, `src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py:1-191`, `src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py:1-259`

---

## 4. Finish Reasons and SSE Semantics

Streaming responses over Server-Sent Events (SSE) require precise coordination between finish reasons and parser state buffers. When a model finishes generating (`finish_reason="stop"`), parsers like DeepSeek DSML or GPT-OSS must flush any buffered prefix or unclosed tool call blocks immediately rather than hanging the chunk stream [src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py:77-119]().

As verified in `TestDeepSeekV32FinishReason`, receiving a `finish_reason` mid-block or at the end of a complete DSML invocation correctly triggers block completion and yields a `ToolCallResponse` or finalized `TokenChunk` with the appropriate stop status before closing the SSE stream [src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py:92-163]().

Sources: `src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py:1-675`

---

# Page: Model Family Registry

# Model Family Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typings/mlx_lm/kernels/__init__.pyi](.typings/mlx_lm/kernels/__init__.pyi)
- [.typings/mlx_lm/models/activations.pyi](.typings/mlx_lm/models/activations.pyi)
- [.typings/mlx_lm/models/base.pyi](.typings/mlx_lm/models/base.pyi)
- [.typings/mlx_lm/models/laguna.pyi](.typings/mlx_lm/models/laguna.pyi)
- [.typings/mlx_lm/models/muse_spark.pyi](.typings/mlx_lm/models/muse_spark.pyi)
- [resources/inference_model_cards/hy_v3/XavierLocalAI--Hy3-4bit.toml](resources/inference_model_cards/hy_v3/XavierLocalAI--Hy3-4bit.toml)
- [resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ4e.toml](resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ4e.toml)
- [resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ6e.toml](resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ6e.toml)
- [resources/inference_model_cards/laguna/poolside--Laguna-S-2.1.toml](resources/inference_model_cards/laguna/poolside--Laguna-S-2.1.toml)
- [resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1-NVFP4-mlx.toml](resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1-NVFP4-mlx.toml)
- [resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1.toml](resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1.toml)
- [resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-3bit.toml](resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-3bit.toml)
- [resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-4bit.toml](resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-4bit.toml)
- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-Flash-Next-4bit.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-Flash-Next-4bit.toml)
- [src/exo/worker/engines/mlx/models/family.py](src/exo/worker/engines/mlx/models/family.py)
- [src/exo/worker/engines/mlx/models/hy_v3/__init__.py](src/exo/worker/engines/mlx/models/hy_v3/__init__.py)
- [src/exo/worker/engines/mlx/models/hy_v3/family.py](src/exo/worker/engines/mlx/models/hy_v3/family.py)
- [src/exo/worker/engines/mlx/models/hy_v3/model.py](src/exo/worker/engines/mlx/models/hy_v3/model.py)
- [src/exo/worker/engines/mlx/models/hy_v3/model_ids.py](src/exo/worker/engines/mlx/models/hy_v3/model_ids.py)
- [src/exo/worker/engines/mlx/models/hy_v3/sharding.py](src/exo/worker/engines/mlx/models/hy_v3/sharding.py)
- [src/exo/worker/engines/mlx/models/hy_v3/spec.py](src/exo/worker/engines/mlx/models/hy_v3/spec.py)
- [src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_format.py](src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_format.py)
- [src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_model.py](src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_model.py)
- [src/exo/worker/engines/mlx/models/laguna/__init__.py](src/exo/worker/engines/mlx/models/laguna/__init__.py)
- [src/exo/worker/engines/mlx/models/laguna/family.py](src/exo/worker/engines/mlx/models/laguna/family.py)
- [src/exo/worker/engines/mlx/models/laguna/sharding.py](src/exo/worker/engines/mlx/models/laguna/sharding.py)
- [src/exo/worker/engines/mlx/models/laguna/spec.py](src/exo/worker/engines/mlx/models/laguna/spec.py)
- [src/exo/worker/engines/mlx/models/llama/family.py](src/exo/worker/engines/mlx/models/llama/family.py)
- [src/exo/worker/engines/mlx/models/llama/parser.py](src/exo/worker/engines/mlx/models/llama/parser.py)
- [src/exo/worker/engines/mlx/models/llama/prompt.py](src/exo/worker/engines/mlx/models/llama/prompt.py)
- [src/exo/worker/engines/mlx/models/llama/spec.py](src/exo/worker/engines/mlx/models/llama/spec.py)
- [src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_1_chat_template.jinja](src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_1_chat_template.jinja)
- [src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_2_chat_template.jinja](src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_2_chat_template.jinja)
- [src/exo/worker/engines/mlx/models/llama/tests/test_llama3_tool_calls.py](src/exo/worker/engines/mlx/models/llama/tests/test_llama3_tool_calls.py)
- [src/exo/worker/engines/mlx/models/muse_spark/__init__.py](src/exo/worker/engines/mlx/models/muse_spark/__init__.py)
- [src/exo/worker/engines/mlx/models/muse_spark/family.py](src/exo/worker/engines/mlx/models/muse_spark/family.py)
- [src/exo/worker/engines/mlx/models/muse_spark/parser.py](src/exo/worker/engines/mlx/models/muse_spark/parser.py)
- [src/exo/worker/engines/mlx/models/muse_spark/reasoning.py](src/exo/worker/engines/mlx/models/muse_spark/reasoning.py)
- [src/exo/worker/engines/mlx/models/muse_spark/sharding.py](src/exo/worker/engines/mlx/models/muse_spark/sharding.py)
- [src/exo/worker/engines/mlx/models/muse_spark/spec.py](src/exo/worker/engines/mlx/models/muse_spark/spec.py)
- [src/exo/worker/engines/mlx/models/muse_spark/tests/test_muse_spark_format.py](src/exo/worker/engines/mlx/models/muse_spark/tests/test_muse_spark_format.py)
- [src/exo/worker/engines/mlx/models/qwen3/__init__.py](src/exo/worker/engines/mlx/models/qwen3/__init__.py)
- [src/exo/worker/engines/mlx/models/qwen3/family.py](src/exo/worker/engines/mlx/models/qwen3/family.py)
- [src/exo/worker/engines/mlx/models/qwen3/qwen4_exp.py](src/exo/worker/engines/mlx/models/qwen3/qwen4_exp.py)
- [src/exo/worker/engines/mlx/models/qwen3/reasoning.py](src/exo/worker/engines/mlx/models/qwen3/reasoning.py)
- [src/exo/worker/engines/mlx/models/qwen3/sharding.py](src/exo/worker/engines/mlx/models/qwen3/sharding.py)
- [src/exo/worker/engines/mlx/models/qwen3/spec.py](src/exo/worker/engines/mlx/models/qwen3/spec.py)
- [src/exo/worker/engines/mlx/models/qwen3/tests/fixtures/qwen3_8_chat_template.jinja](src/exo/worker/engines/mlx/models/qwen3/tests/fixtures/qwen3_8_chat_template.jinja)
- [src/exo/worker/engines/mlx/models/qwen3/tests/test_qwen3_8_reasoning_effort.py](src/exo/worker/engines/mlx/models/qwen3/tests/test_qwen3_8_reasoning_effort.py)
- [src/exo/worker/engines/mlx/models/registry.py](src/exo/worker/engines/mlx/models/registry.py)
- [src/exo/worker/engines/mlx/models/spec.py](src/exo/worker/engines/mlx/models/spec.py)
- [src/exo/worker/engines/mlx/models/spec_registry.py](src/exo/worker/engines/mlx/models/spec_registry.py)
- [src/exo/worker/engines/mlx/models/tests/test_registry.py](src/exo/worker/engines/mlx/models/tests/test_registry.py)
- [src/exo/worker/engines/mlx/models/tests/test_spec_registry.py](src/exo/worker/engines/mlx/models/tests/test_spec_registry.py)

</details>



## Purpose and Scope
This page details the Model Family Registry subsystem (`src/exo/worker/engines/mlx/models/`) [src/exo/worker/engines/mlx/models/tests/test_registry.py](). It explains how model architectures, sharding strategies, EOS rules, prompt encoders, and output parsers are registered, retrieved, and specialized across different model families (including `llama`, `qwen3`, `glm`, `hy_v3`, `laguna`, `inkling`, and `muse_spark`), supporting both text generation and vision models.

---

## 1. Dual-Registry Architecture (`spec_registry.py` vs `registry.py`)

The codebase splits model family registration into two distinct layers to allow the master node and API server to inspect model capabilities without importing heavy machine learning frameworks like `mlx` or `mlx-lm` (enabling the `mlx-none` extra environment):

1. **Master & API Spec Registry (`spec_registry.py`)**: Pure Python registry containing `FamilySpec`, placement rules, EOS rules, and tensor-parallel architecture whitelists [src/exo/worker/engines/mlx/models/spec_registry.py:1-6]().
2. **Worker Registry (`registry.py`)**: Worker-side registry importing `mlx.nn`, providing concrete model classes, sharding strategies, prompt encoders, tokenizers, and custom output parsers [src/exo/worker/engines/mlx/models/registry.py:1-6]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    MasterAPI["spec_registry.py"] --> FamilySpecs["FAMILY_SPECS (FamilySpec)"]
    Worker["registry.py"] --> Families["FAMILIES (ModelFamily)"]
    Worker --> ArchMap["_ARCHITECTURES_BY_CLASS"]
    Worker --> TypeMap["_MODEL_CLASSES_BY_MODEL_TYPE"]
    
    FamilySpecs -.->|"Aligned order"| Families

    subgraph NaturalLanguageSpace
        MasterAPI_NL["Master / API Node (mlx-none compatible)"]
        Worker_NL["Worker Node (MLX Execution Engine)"]
    end

    MasterAPI_NL --> MasterAPI
    Worker_NL --> Worker
```
*Diagram 1: Dual-Registry Bridge connecting master/API metadata inspection with worker-side execution engines.*

Sources: `src/exo/worker/engines/mlx/models/spec_registry.py:1-120` [src/exo/worker/engines/mlx/models/spec_registry.py:1-119](), `src/exo/worker/engines/mlx/models/registry.py:1-67` [src/exo/worker/engines/mlx/models/registry.py:1-67]().

---

## 2. Core Data Structures (`family.py` and `spec.py`)

Model capabilities are declared using structured frozen dataclasses. `FamilySpec` governs master-side placement and token identification, while `ModelFamily` configures worker execution.

### FamilySpec and Placement Rules
`FamilySpec` defines what model types belong to a family, whether fast synchronization is permitted, and which Hugging Face architectures support tensor parallelism [src/exo/worker/engines/mlx/models/spec.py:54-71](). `PlacementRules` configures constraints such as whether tensor parallelism splits key-value heads and if multi-node pipeline parallelism is restricted [src/exo/worker/engines/mlx/models/spec.py:36-50]().

### ModelFamily and Architecture
Worker-side families aggregate `Architecture` definitions, custom `PromptEncoder` logic, `OutputParser` definitions, and tokenization hooks [src/exo/worker/engines/mlx/models/family.py:1-155]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    ModelFamily["ModelFamily"] --> Spec["FamilySpec (spec.py)"]
    ModelFamily --> Arch["Architectures (Architecture[])"]
    ModelFamily --> Encoder["PromptEncoder"]
    ModelFamily --> Parser["OutputParser"]
    
    Arch --> ModelClass["model_class (nn.Module)"]
    Arch --> TensorStrat["tensor_parallel (TensorParallelShardingStrategy)"]
    Arch --> Fixup["fix_pipeline_shard (PipelineShardFixup)"]

    subgraph NaturalLanguageSpace
        ModelFamily_NL["Model Family Definition Package"]
    end

    ModelFamily_NL --> ModelFamily
```
*Diagram 2: Internal composition of a `ModelFamily` entity mapping architectural handlers to execution classes.*

Sources: `src/exo/worker/engines/mlx/models/spec.py:1-72` [src/exo/worker/engines/mlx/models/spec.py:1-71](), `src/exo/worker/engines/mlx/models/family.py:33-155` [src/exo/worker/engines/mlx/models/family.py:33-155]().

---

## 3. Per-Family Specialization and Packages

Each model family resides in its own package under `src/exo/worker/engines/mlx/models/` (e.g., `llama`, `qwen3`, `glm`, `hy_v3`, `laguna`, `inkling`, `muse_spark`) [src/exo/worker/engines/mlx/models/registry.py:17-44](). These packages encapsulate architectural differences, custom metal kernels, and specialized parsers:

- **`llama`**: Standard causal language modeling with custom tool-call parsing (`parse_llama3`) and chat template formatting [src/exo/worker/engines/mlx/models/tests/test_registry.py:78-78]() [src/exo/worker/engines/mlx/models/spec.py:1-71]().
- **`qwen3`**: Advanced mixture-of-experts (MoE) and dense variants, requiring specialized sharding strategies and reasoning/thinking tag extraction [src/exo/worker/engines/mlx/models/tests/test_registry.py:39-44]() [src/exo/worker/engines/mlx/models/qwen3/sharding.py:1-50]().
- **`glm`**: Supports GLM-4 and GLM-5 architectures, custom EOS handling (`eos_token_ids_for_model_id`), and specialized tensor parallel split behaviors [src/exo/worker/engines/mlx/models/tests/test_spec_registry.py:73-78]().
- **`hy_v3`**: Exo's own port (`HYV3ForCausalLM`), incorporating custom sharding strategies (`HyV3ShardingStrategy`) and specialized model definitions [src/exo/worker/engines/mlx/models/tests/test_registry.py:72-136]() [src/exo/worker/engines/mlx/models/hy_v3/model.py:1-50]().
- **`laguna`**: Poolside/Laguna model integration featuring custom pipeline sharding fixups (`laguna_fixup`) and quantization strategies [src/exo/worker/engines/mlx/models/tests/test_registry.py:30-31]().
- **`inkling`**: Custom conditional generation architectures with specialized output parsers (`parse_inkling`) [src/exo/worker/engines/mlx/models/tests/test_registry.py:73-74]().
- **`muse_spark`**: High-parameter models running custom Metal kernels [resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-4bit.toml:1-20](). Includes `MuseSparkShardingStrategy`, custom pre-norm pipeline insertion (`_PreNormedInput`), and ATEM tool-call parsing [src/exo/worker/engines/mlx/models/muse_spark/sharding.py:22-123]() [src/exo/worker/engines/mlx/models/muse_spark/parser.py:1-50]().

Sources: `src/exo/worker/engines/mlx/models/registry.py:17-66` [src/exo/worker/engines/mlx/models/registry.py:17-66](), `src/exo/worker/engines/mlx/models/muse_spark/sharding.py:22-124` [src/exo/worker/engines/mlx/models/muse_spark/sharding.py:22-123]().

---

## 4. Vision Support & Aliases

Vision-language models (VLMs) and multi-modal checkpoints are integrated through `mlx-vlm` model type aliases defined within `FamilySpec` [src/exo/worker/engines/mlx/models/spec.py:65-67]().

```
FamilySpec.mlx_vlm_model_type_aliases
│
├── "kimi_k25"  ──► "kimi_vl"
├── "kimi_k26"  ──► "kimi_vl"
└── [Custom VLM] ──► [Target mlx-vlm Module]
```

These aliases map proprietary or variant model configuration types (e.g., `kimi_k25`, `kimi_k26`) to the correct underlying `mlx-vlm` feature modules during model loading and tokenization [src/exo/worker/engines/mlx/models/tests/test_spec_registry.py:59-62]() [src/exo/worker/engines/mlx/models/spec_registry.py:114-119]().

Sources: `src/exo/worker/engines/mlx/models/spec.py:65-67` [src/exo/worker/engines/mlx/models/spec.py:65-67](), `src/exo/worker/engines/mlx/models/spec_registry.py:114-120` [src/exo/worker/engines/mlx/models/spec_registry.py:114-119]().

---

# Page: Image Generation Pipeline

# Image Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/package-lock.json](dashboard/package-lock.json)
- [dashboard/package.json](dashboard/package.json)
- [dashboard/tests/api_errors.test.ts](dashboard/tests/api_errors.test.ts)
- [dashboard/tsconfig.json](dashboard/tsconfig.json)
- [src/exo/worker/engines/image/builder.py](src/exo/worker/engines/image/builder.py)
- [src/exo/worker/engines/image/config.py](src/exo/worker/engines/image/config.py)
- [src/exo/worker/engines/image/distributed_model.py](src/exo/worker/engines/image/distributed_model.py)
- [src/exo/worker/engines/image/generate.py](src/exo/worker/engines/image/generate.py)
- [src/exo/worker/engines/image/models/__init__.py](src/exo/worker/engines/image/models/__init__.py)
- [src/exo/worker/engines/image/models/base.py](src/exo/worker/engines/image/models/base.py)
- [src/exo/worker/engines/image/models/flux/__init__.py](src/exo/worker/engines/image/models/flux/__init__.py)
- [src/exo/worker/engines/image/models/flux/adapter.py](src/exo/worker/engines/image/models/flux/adapter.py)
- [src/exo/worker/engines/image/models/flux/config.py](src/exo/worker/engines/image/models/flux/config.py)
- [src/exo/worker/engines/image/models/flux/kontext_adapter.py](src/exo/worker/engines/image/models/flux/kontext_adapter.py)
- [src/exo/worker/engines/image/models/qwen/adapter.py](src/exo/worker/engines/image/models/qwen/adapter.py)
- [src/exo/worker/engines/image/models/qwen/config.py](src/exo/worker/engines/image/models/qwen/config.py)
- [src/exo/worker/engines/image/models/qwen/edit_adapter.py](src/exo/worker/engines/image/models/qwen/edit_adapter.py)
- [src/exo/worker/engines/image/pipeline/runner.py](src/exo/worker/engines/image/pipeline/runner.py)
- [src/exo/worker/runner/supervisor.py](src/exo/worker/runner/supervisor.py)
- [src/exo/worker/tests/unittests/conftest.py](src/exo/worker/tests/unittests/conftest.py)
- [src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py](src/exo/worker/tests/unittests/test_plan/test_cancel_deleted_tasks.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py](src/exo/worker/tests/unittests/test_plan/test_runner_never_acknowledging.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py](src/exo/worker/tests/unittests/test_plan/test_runner_replacement.py)
- [src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py](src/exo/worker/tests/unittests/test_plan/test_shutdown_tasks_finish.py)
- [src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py](src/exo/worker/tests/unittests/test_plan/test_worker_task_announcements.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py](src/exo/worker/tests/unittests/test_runner/test_runner_steps_time_out.py)
- [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py](src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py)
- [src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py](src/exo/worker/tests/unittests/test_runner/test_supervisor_acknowledgement.py)

</details>



The image generation pipeline in `exo` provides a distributed execution environment for diffusion models like **FLUX** and **Qwen**-family image editing models. It leverages pipeline parallelism and Classifier-Free Guidance (CFG) parallelism to distribute the computational load of transformer-based diffusion models across multiple devices.

## Overview

The pipeline is centered around `DistributedImageModel`, which abstracts the complexity of sharded execution [src/exo/worker/engines/image/distributed_model.py:28-32](). Unlike text generation, which uses a token-by-token decode loop, the image pipeline follows a multi-step diffusion process coordinated by a specialized runner and engine.

### Key Components

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `DistributedImageModel` | High-level interface for model initialization and generation orchestration | [src/exo/worker/engines/image/distributed_model.py:28-32]() |
| `DiffusionRunner` | Orchestrates the diffusion loop, handling PipeFusion, CFG topology, and distributed communication | [src/exo/worker/engines/image/pipeline/runner.py]() |
| `ModelAdapter` | Base class for model-specific logic (FLUX, Qwen), handling prompt encoding and block slicing | [src/exo/worker/engines/image/models/base.py]() |
| `MfluxBuilder` | Builder that initializes MLX distributed groups and constructs the `ImageEngine` | [src/exo/worker/engines/image/builder.py:100-135]() |
| `ImageEngine` | Manages the task queue, step execution, and warmup inside the worker process | [src/exo/worker/engines/image/builder.py:137-146]() |
| `generate_image` | Entry point function managing multi-image generation, batching, seeding, and partial outputs | [src/exo/worker/engines/image/generate.py:69-83]() |

Sources: `[src/exo/worker/engines/image/distributed_model.py]`, `[src/exo/worker/engines/image/builder.py]`, `[src/exo/worker/engines/image/generate.py]`

---

## Data Flow and Execution Model

The pipeline transitions from a high-level task definition to a distributed diffusion loop where different nodes process distinct layers or prompt branches.

### Image Generation Sequence Diagram
```mermaid
sequenceDiagram
    participant API as "FastAPI /v1/images/generations"
    participant Engine as "ImageEngine (builder.py)"
    participant DIM as "DistributedImageModel (distributed_model.py)"
    participant DR as "DiffusionRunner (runner.py)"
    participant MA as "ModelAdapter (models/base.py)"

    API->>Engine: submit(ImageGenerationTask)
    Engine->>DIM: generate(prompt, task_params)
    DIM->>MA: encode_prompt(prompt)
    DIM->>DR: generate_image(runtime_config, ...)
    loop Diffusion Steps
        DR->>DR: Step t: Transformer Forward Pass
        DR->>DR: PipeFusion / Patch Communication
    end
    DR-->>DIM: Final Latents
    DIM->>MA: decode_latents(latents)
    DIM-->>Engine: PIL.Image
    Engine-->>API: ImageChunk (Base64)
```
Sources: `[src/exo/worker/engines/image/builder.py:156-172]`, `[src/exo/worker/engines/image/distributed_model.py:104-171]`, `[src/exo/worker/engines/image/pipeline/runner.py]`

---

## Parallelism Strategies

The pipeline supports two primary sharding dimensions for image diffusion models:

### 1. Pipeline Parallelism
Models are sliced by transformer blocks. Each node in the pipeline group processes a subset of layers [src/exo/worker/engines/image/distributed_model.py:45-54](). `DistributedImageModel` uses `slice_transformer_blocks` on adapters to prune unused layers before evaluation [src/exo/worker/engines/image/distributed_model.py:50-54]().

### 2. CFG Parallelism
Classifier-Free Guidance (CFG) evaluates the model twice: once with a positive prompt and once with a negative prompt.
- **CfgShardMetadata:** Defines a node's position in either the positive (`cfg_rank=0`) or negative (`cfg_rank=1`) pipeline branch.
- **Topology:** The ring layout structures the final stages of both CFG branches as neighbors to enable efficient guidance merging.

### CFG and Pipeline Topology Mapping
```mermaid
graph LR
    subgraph "CFGGroup0_PositivePrompt"
        P0["cfg0_pipe0"] --> P1["cfg0_pipe1"]
    end
    subgraph "CFGGroup1_NegativePrompt"
        N1["cfg1_pipe1"] --> N0["cfg1_pipe0"]
    end
    P1 <--> N1["GuidanceMergePeer"]
    
    classDef code font-family:monospace;
    class P0,P1,N0,N1 code;
```
Sources: `[src/exo/worker/engines/image/distributed_model.py:38-60]`, `[src/exo/worker/engines/image/builder.py:53-66]`

---

## Core Implementation Details

### `generate_image` Flow and Utilities
The generation helper function in `src/exo/worker/engines/image/generate.py` handles input parsing, batching, and yielding:
1. **Size Parsing:** `parse_size` converts size strings like `"1024x1024"` or `"auto"` into `(width, height)` integer tuples [src/exo/worker/engines/image/generate.py:27-43]().
2. **Seeding:** Generates or increments a base seed for each image in a batch (`n > 1`) [src/exo/worker/engines/image/generate.py:79-113]().
3. **Partial Yielding:** If `partial_images > 0`, intermediate denoised results are yielded as tuples `(Image, partial_index, total_partials)` [src/exo/worker/engines/image/generate.py:93-144]().

### Warmup and Statistics
- **Warmup:** `warmup_image_generator` executes a 2-step inference on a 256x256 dummy image to initialize MLX kernels and cache buffers [src/exo/worker/engines/image/generate.py:46-66]().
- **Statistics:** `ImageGenerationStats` tracks `seconds_per_step`, `total_generation_time`, and `peak_memory_usage` via `mx.get_peak_memory()` [src/exo/worker/engines/image/generate.py:165-175]().

Sources: `[src/exo/worker/engines/image/generate.py:27-175]`

---

## Task Handling and Coordination

### Primary Output Node
In a distributed setup, not all nodes produce the final image output. Only the primary output node encodes and forwards the result [src/exo/worker/engines/image/builder.py:53-66]():
- **CFG Models:** The last pipeline stage in CFG group 0 (positive prompt, `cfg_rank == 0`) [src/exo/worker/engines/image/builder.py:59-63]().
- **Non-CFG Models:** The last pipeline stage (`device_rank == world_size - 1`) [src/exo/worker/engines/image/builder.py:64-65]().

Sources: `[src/exo/worker/engines/image/builder.py:53-66]`

---

# Page: Router and Messaging

# Router and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [rust/exo_rs/exo_rs.pyi](rust/exo_rs/exo_rs.pyi)
- [rust/exo_rs/src/networking.rs](rust/exo_rs/src/networking.rs)
- [rust/networking/Cargo.toml](rust/networking/Cargo.toml)
- [rust/networking/src/discovery.rs](rust/networking/src/discovery.rs)
- [rust/networking/src/lib.rs](rust/networking/src/lib.rs)
- [rust/networking/src/membership.rs](rust/networking/src/membership.rs)
- [rust/networking/src/swarm.rs](rust/networking/src/swarm.rs)
- [src/exo/routing/membership.py](src/exo/routing/membership.py)
- [src/exo/routing/router.py](src/exo/routing/router.py)
- [src/exo/routing/tests/fake_networking.py](src/exo/routing/tests/fake_networking.py)
- [src/exo/shared/election.py](src/exo/shared/election.py)
- [src/exo/shared/tests/test_election.py](src/exo/shared/tests/test_election.py)
- [src/exo/shared/tests/test_election_heartbeat.py](src/exo/shared/tests/test_election_heartbeat.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the Router component and the topic-based messaging system that enables distributed communication across nodes in `exo`. The Router acts as a message bus built on a Rust-backed **Zenoh** implementation via `exo_rs`, providing publish/subscribe channels (topics) through which all cluster components communicate. 

This page summarizes the architecture of the networking layer, message distribution, event resequencing, and topology discovery. For in-depth technical details, refer to the child pages:
- For topics, publish policies, `ForwarderEvent`, and NACK recovery, see [Message Topics and ForwarderEvent](#6.1).
- For cluster topology, reachability, edges, and info gathering, see [Topology Discovery](#6.2).
- For the Rust networking layer (`swarm.rs`, `discovery.rs`, `membership.rs`), PyO3 bindings, and the wire protocol, see [Rust Networking Layer and Wire Protocol](#6.3).

Sources: `[src/exo/routing/router.py:37-140]()`, `[rust/networking/src/lib.rs:51-113]()`

---

## Router Architecture and Rust Bindings

The Router utilizes the **Zenoh** protocol for high-performance, decentralized peer-to-peer messaging. The core networking logic is implemented in Rust (`rust/networking`) and exposed to Python via PyO3 bindings (`rust/exo_rs`) [rust/exo_rs/src/networking.rs:24-32](). Each node runs a `Router` instance that manages a `NetworkingHandle` for communication [src/exo/routing/router.py:116-140]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NodeCluster["Distributed AI Node Cluster"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Router["Router [src/exo/routing/router.py]"]
        TopicRouter["TopicRouter [src/exo/routing/router.py]"]
        NH["NetworkingHandle [rust/exo_rs/src/networking.rs]"]
        Swarm["Swarm [rust/networking/src/swarm.rs]"]
        Discovery["Discovery [rust/networking/src/discovery.rs]"]
    end
    
    NodeCluster --> Router
    Router --> NH
    NH --> Swarm
    Swarm --> Discovery
    TopicRouter -.->|"manages"| Router
```
*(Title: Router Architecture and Code Mapping)*

**Router Initialization Steps**
1. **Handle Creation**: `NetworkingHandle.new(...)` initializes the Rust-backed Zenoh session `[src/exo/routing/router.py:130-139]()`.
2. **Topic Registration**: `router.register_topic(topic)` sets up a `TopicRouter` and subscribes to the underlying GossipSub topic `[src/exo/routing/router.py:151-161]`.
3. **Event Loop**: `router.run()` runs asynchronous loops via `TaskGroup` to dispatch inbound and outbound messages `[src/exo/routing/router.py:51-66]()`.

For details on the Rust swarm and wire protocol implementation, see [Rust Networking Layer and Wire Protocol](#6.3).

Sources: `[src/exo/routing/router.py:116-140]()`, `[rust/exo_rs/src/networking.rs:24-32]()`, `[rust/networking/src/lib.rs:51-113]()`

---

## Topic-Based Message Distribution

The system uses `TopicRouter` to manage distribution policies for different message categories [src/exo/routing/router.py:37-50](). It ensures that messages are either broadcast to the network or restricted locally based on active subscribers.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Pub["Publisher"]
        Sub["Subscribers"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S["Sender[T] [src/exo/utils/channels.py]"]
        TR["TopicRouter [src/exo/routing/router.py]"]
        NH["NetworkingHandle [rust/exo_rs/src/networking.rs]"]
        R["Receiver[T] [src/exo/utils/channels.py]"]
    end

    Pub --> S
    S --> TR
    TR -->|"_send_out"| NH
    NH --"Zenoh Pub/Sub"--> NH
    NH --> TR
    TR --> R
    R --> Sub
```
*(Title: Topic Distribution Data Flow)*

- **PublishPolicy.Minimal**: Sends to the network only if there are no local subscribers `[src/exo/routing/router.py:56-61]()`.
- **PublishPolicy.Always**: Always broadcasts messages across the network `[src/exo/routing/router.py:62-63]()`.

For full details on topic categories (`GLOBAL_EVENTS`, `LOCAL_EVENTS`, `STATE_SNAPSHOTS`, `COMMANDS`, etc.), serialization, and unreadable message handling, see [Message Topics and ForwarderEvent](#6.1).

Sources: `[src/exo/routing/router.py:37-114]()`, `[src/exo/routing/topics.py:27-28]()`

---

## EventRouter and Resequencing

To maintain a consistent event-sourced state across distributed nodes, events are wrapped in a `ForwarderEvent` containing origin metadata, sequence indices, and session identifiers `[src/exo/routing/event_router.py:42-58]()`. 

When gaps occur in the incoming stream of messages, the `EventRouter` uses an `OrderedBuffer` and NACK (Negative Acknowledgment) retries with exponential backoff to request missing log entries `[src/exo/routing/event_router.py:116-182]()`.

For details on resequencing logic and NACK handling, see [Message Topics and ForwarderEvent](#6.1).

Sources: `[src/exo/routing/event_router.py:42-182]`, `[src/exo/utils/event_buffer.py:20-54]()`

---

## Topology and Discovery

The Router underpins cluster topology tracking. It monitors peer discovery via UDP multicast (`rust/networking/src/discovery.rs`) and liveliness tokens (`rust/networking/src/swarm.rs`), translating low-level network states into high-level cluster membership views `[src/exo/routing/membership.py:1-13]()`.

For details on topology snapshots, socket vs. RDMA edges, cycle detection, and Thunderbolt bridge detection, see [Topology Discovery](#6.2).

Sources: `[rust/networking/src/discovery.rs:45-140]()`, `[rust/networking/src/swarm.rs:106-187]()`, `[src/exo/routing/membership.py:1-13]()`

---

## Child Pages

- [Message Topics and ForwarderEvent](#6.1) — Detailed documentation of gossipsub topics, publish policies, `TypedTopic`, `ForwarderEvent`, and `EventRouter` resequencing/NACK recovery.
- [Topology Discovery](#6.2) — Technical deep-dive into cluster topology graphs, socket/RDMA edges, cycle detection, Thunderbolt bridge detection, and info gathering.
- [Rust Networking Layer and Wire Protocol](#6.3) — In-depth coverage of `rust/networking` (`swarm.rs`, `discovery.rs`, `membership.rs`), `exo_rs` PyO3 bindings, and wire protocol compatibility checks.

---

# Page: Message Topics and ForwarderEvent

# Message Topics and ForwarderEvent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [src/exo/routing/event_router.py](src/exo/routing/event_router.py)
- [src/exo/routing/tests/__init__.py](src/exo/routing/tests/__init__.py)
- [src/exo/routing/tests/test_topic_router.py](src/exo/routing/tests/test_topic_router.py)
- [src/exo/routing/tests/test_unreadable_messages.py](src/exo/routing/tests/test_unreadable_messages.py)
- [src/exo/routing/topics.py](src/exo/routing/topics.py)
- [src/exo/worker/runner/diagnostics.py](src/exo/worker/runner/diagnostics.py)
- [src/exo/worker/tests/unittests/test_runner/test_out_of_memory_diagnostic.py](src/exo/worker/tests/unittests/test_runner/test_out_of_memory_diagnostic.py)

</details>



This page details the message topic system, publish policies, `TypedTopic` and `TopicRouter` implementations, `ForwarderEvent` wrappers, `EventRouter` resequencing and retry logic, and robust handling of unreadable messages across the network.

## Message Topics and Publish Policies

The exo messaging infrastructure relies on typed topics defined in `src/exo/routing/topics.py`. Each topic binds a string identifier to a specific Pydantic model type and a `PublishPolicy` dictating whether and how messages are broadcast over the network layer (`exo_rs` / Zenoh).

### Topic Registry

| Topic Name | Pydantic Model Type | Publish Policy | High Priority | Purpose |
|------------|---------------------|----------------|---------------|---------|
| `GLOBAL_EVENTS` | `GlobalForwarderEvent` | `Always` | `False` | Master-indexed events broadcast to all nodes for state synchronization. |
| `LOCAL_EVENTS` | `LocalForwarderEvent` | `Always` | `False` | Worker/DownloadCoordinator events sent to the Master for indexing. |
| `STATE_SNAPSHOTS` | `StateSnapshot` | `Always` | `False` | Full state snapshots sent to late-joining or recovering nodes. |
| `COMMANDS` | `ForwarderCommand` | `Always` | `False` | User and system commands routed to the Master node. |
| `ELECTION_MESSAGES` | `ElectionMessage` | `Always` | `True` | Raft-like master election protocol messages, prioritized ahead of standard traffic. |
| `MEMBERSHIP` | `Member` | `Never` | `False` | Local node state updates and reachability changes (Alive, Suspect, Gone). |
| `DOWNLOAD_COMMANDS` | `ForwarderDownloadCommand` | `Always` | `False` | Download-specific instructions sent to the `DownloadCoordinator`. |

**Sources:** [src/exo/routing/topics.py:1-55]()

### Publish Policy Semantics

The `PublishPolicy` enum controls network transmission behavior:
- **`PublishPolicy.Never`**: Restricts messages strictly to local node channels (e.g., `MEMBERSHIP`).
- **`PublishPolicy.Minimal`**: Publishes to the network only if no local subscribers consume the message type.
- **`PublishPolicy.Always`**: Unconditionally broadcasts messages across the network swarm.

**Sources:** [src/exo/routing/topics.py:15-22]()

```mermaid
graph TB
    subgraph "TypedTopic Definitions [src/exo/routing/topics.py]"
        GE[GLOBAL_EVENTS]
        LE[LOCAL_EVENTS]
        SS[STATE_SNAPSHOTS]
        CMD[COMMANDS]
        EM[ELECTION_MESSAGES]
        MEM[MEMBERSHIP]
        DC[DOWNLOAD_COMMANDS]
    end

    subgraph "TopicRouter [src/exo/routing/router.py]"
        TR[TopicRouter]
    end

    GE -->|PublishPolicy.Always| TR
    LE -->|PublishPolicy.Always| TR
    SS -->|PublishPolicy.Always| TR
    CMD -->|PublishPolicy.Always| TR
    EM -->|PublishPolicy.Always, High Priority| TR
    MEM -->|PublishPolicy.Never| TR
    DC -->|PublishPolicy.Always| TR

    TR -->|Serialization & Routing| Net[Zenoh Swarm via exo_rs]
```

**Sources:** [src/exo/routing/topics.py:1-55](), [src/exo/routing/router.py:1-100]()

---

## Forwarder Event Wrappers

To track causal ordering and detect packet loss across disparate devices, events are wrapped in forwarder structures before network transmission.

1. **`LocalForwarderEvent`**: Encapsulates an `Event` generated locally by a worker or API. It contains an `origin_idx` (per-system sequence counter), an `origin` (`SystemId`), and a `session` (`SessionId`).
2. **`GlobalForwarderEvent`**: Wraps an event after the Master node has assigned it a definitive global index in the event stream.

**Sources:** [src/exo/shared/types/events.py:171-187]()

---

## EventRouter Resequencing and NACK/Retry Logic

The `EventRouter` (`src/exo/routing/event_router.py`) coordinates the flow of inbound and outbound events, maintaining strict sequential delivery to local consumers via an `OrderedBuffer`.

### Key Components of `EventRouter`
- **`_ingest`**: Intercepts local raw `Event` objects, assigns sequential `origin_idx` counters per session, wraps them into `LocalForwarderEvent` instances, and publishes them to `external_outbound`. Unacknowledged events are stored in `out_for_delivery`.
- **`_run_ext_in`**: Consumes incoming `GlobalForwarderEvent` and `StateSnapshot` messages from the network. It feeds them into an `OrderedBuffer` (`src/exo/utils/event_buffer.py`) to resequence out-of-order packets.
- **`_simple_retry`**: Periodically iterates over `out_for_delivery` items and re-transmits `LocalForwarderEvent` payloads that have not been acknowledged within a timeout window.
- **`switch_session`**: Handles master failover transitions by clearing pending delivery queues, resetting session trackers, and awaiting a fresh `StateSnapshot` before releasing subsequent events.

```mermaid
sequenceDiagram
    participant W as Worker / API
    participant ER as EventRouter
    participant OB as OrderedBuffer
    participant M as Master Node

    W->>ER: sender().send(Event)
    Note over ER: _ingest() wraps into<br/>LocalForwarderEvent
    ER->>M: LOCAL_EVENTS (origin_idx, session)
    M->>M: Master indexes event
    M->>ER: GLOBAL_EVENTS (GlobalForwarderEvent)
    Note over ER: _run_ext_in() ingests into buffer
    ER->>OB: OrderedBuffer.ingest(event)
    OB-->>ER: Drains contiguous events
    ER->>W: receiver().send(IndexedEvent)
```

**Sources:** [src/exo/routing/event_router.py:49-167](), [src/exo/shared/types/events.py:171-187]()

---

## Unreadable Message Handling

Because nodes communicate across heterogeneous environments over pub/sub channels, network payloads may occasionally arrive corrupted, malformed, or serialized under incompatible schema revisions. 

The `TopicRouter` and underlying deserializers are designed to handle unreadable or invalid payloads gracefully without halting consumer loops or crashing the node daemon:

- When `TopicRouter.publish_bytes()` receives raw data, deserialization and Pydantic validation occur *only* when active subscribers exist on that router.
- If validation fails (e.g., encountering arbitrary byte strings, truncated JSON, or invalid discriminated union types), the malformed message is caught, dropped, and logged without raising exceptions up to the networking receive loop.

**Sources:** [src/exo/routing/router.py:1-50](), [src/exo/routing/tests/test_unreadable_messages.py:1-80]()

---

# Page: Topology Discovery

# Topology Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/master/tests/test_placement_node_shares.py](src/exo/master/tests/test_placement_node_shares.py)
- [src/exo/shared/tests/test_state_serialization.py](src/exo/shared/tests/test_state_serialization.py)
- [src/exo/shared/topology.py](src/exo/shared/topology.py)
- [src/exo/shared/types/profiling.py](src/exo/shared/types/profiling.py)
- [src/exo/utils/info_gatherer/info_gatherer.py](src/exo/utils/info_gatherer/info_gatherer.py)
- [src/exo/utils/info_gatherer/macmon.py](src/exo/utils/info_gatherer/macmon.py)
- [src/exo/utils/info_gatherer/net_profile.py](src/exo/utils/info_gatherer/net_profile.py)
- [src/exo/utils/info_gatherer/system_info.py](src/exo/utils/info_gatherer/system_info.py)
- [src/exo/utils/info_gatherer/tests/test_gpu_working_set.py](src/exo/utils/info_gatherer/tests/test_gpu_working_set.py)

</details>



## Overview

Topology discovery is the subsystem responsible for discovering peer nodes, testing network reachability, classifying connection types (socket vs. RDMA/Thunderbolt), tracking system telemetry, and building a directed graph representation of the cluster (`Topology`). This topology graph serves as the foundation for cycle detection, sharding, and model placement across the distributed AI cluster.

The core components of topology discovery include:
- **`Topology` & `TopologySnapshot`**: Graph data structures wrapping `rustworkx.PyDiGraph` to track nodes and edges (`SocketConnection` and `RDMAConnection`) with serialization support.
- **Reachability Probing (`net_profile.py`)**: Asynchronous HTTP probing of peer network interfaces to verify live connectivity and validate node identities.
- **Hardware & Interface Profiling (`info_gatherer.py`, `system_info.py`, `macmon.py`)**: Collecting static system specifications, dynamic hardware metrics, and Thunderbolt bridge statuses.
- **RDMA & Thunderbolt Integration**: Detecting high-speed bridges to establish RDMA links for high-performance tensor/pipeline parallel communication.

Sources: [src/exo/shared/topology.py:33-213](), [src/exo/utils/info_gatherer/net_profile.py:17-127](), [src/exo/utils/info_gatherer/info_gatherer.py:1-206]()

---

## Topology Class and Snapshots

The `Topology` class (`[src/exo/shared/topology.py:33]`) encapsulates a directed graph using `rustworkx.PyDiGraph` where vertices represent `NodeId` identifiers and edges represent network connections (`SocketConnection` or `RDMAConnection`).

### Diagram: Topology Class and Graph Mapping

```mermaid
graph TB
    subgraph "Code Entity Space"
        Topology["Topology [src/exo/shared/topology.py:33]"]
        PyDiGraph["_graph: rx.PyDiGraph[NodeId, SocketConnection | RDMAConnection]"]
        VertexIndices["_vertex_indices: dict[NodeId, int]"]
        Snapshot["TopologySnapshot [src/exo/shared/topology.py:23]"]
    end

    subgraph "Natural Language Space"
        ClusterGraph["Cluster Network Graph"]
        NodeMap["Node Index Cache"]
        PersistentState["JSON State Serialization"]
    end

    ClusterGraph -->|"wraps"| Topology
    Topology -->|"contains"| PyDiGraph
    Topology -->|"maintains"| VertexIndices
    PyDiGraph -.->|"node lookup"| VertexIndices
    Topology -->|"to_snapshot()"| Snapshot
    Snapshot -->|"from_snapshot()"| Topology
```

Sources: [src/exo/shared/topology.py:23-74](), [src/exo/shared/topology.py:106-121]()

### Key Methods and Data Structures

- `add_node(node_id)`: Registers a vertex in `_graph` and caches its index in `_vertex_indices` [src/exo/shared/topology.py:75-80]().
- `add_connection(conn)`: Adds a directed edge between a source and sink node, avoiding duplicate edges [src/exo/shared/topology.py:106-121]().
- `to_snapshot()`: Serializes nodes and sorted edges into an immutable `TopologySnapshot` model [src/exo/shared/topology.py:39-56]().
- `from_snapshot(snapshot)`: Rebuilds a `Topology` instance from a `TopologySnapshot` [src/exo/shared/topology.py:59-73]().

```python
class TopologySnapshot(BaseModel):
    nodes: Sequence[NodeId]
    connections: Mapping[
        NodeId, Mapping[NodeId, Sequence[SocketConnection | RDMAConnection]]
    ]
    model_config = ConfigDict(frozen=True, extra="forbid")
```
*(Cited from [src/exo/shared/topology.py:23-30]()*

Sources: [src/exo/shared/topology.py:23-136](), [src/exo/shared/tests/test_state_serialization.py:43-72]()

---

## Socket vs. RDMA Edges

Connections between nodes in the topology are categorized into standard socket connections and high-performance RDMA connections.

- **`SocketConnection`**: Standard TCP/IP networking containing sink multiaddrs (`[src/exo/shared/tests/test_state_serialization.py:53-55]()`).
- **`RDMAConnection`**: Utilized when nodes are interconnected via high-speed hardware paths such as Thunderbolt bridges with active RDMA control (`rdma_ctl`).
- **Edge Management**: The `Topology` class provides methods to replace outgoing RDMA connections (`replace_all_out_rdma_connections`) or clear RDMA edges touching a specific node during disconnects (`remove_all_rdma_connections_touching`) [src/exo/shared/topology.py:177-195]().

Sources: [src/exo/shared/topology.py:177-195](), [src/exo/shared/tests/test_state_serialization.py:50-57]()

---

## Reachability and Networking Profiles (`net_profile`)

Before integrating or trusting a discovered node in routing and placement decisions, `exo` runs asynchronous reachability checks via `net_profile.check_reachable` (`[src/exo/utils/info_gatherer/net_profile.py:82]`).

### Diagram: Net Profile Reachability Probe Flow

```mermaid
sequenceDiagram
    participant CheckReachable as "check_reachable [src/exo/utils/info_gatherer/net_profile.py:82]"
    participant Probe as "_probe [src/exo/utils/info_gatherer/net_profile.py:100]"
    participant CheckRec as "check_reachability [src/exo/utils/info_gatherer/net_profile.py:17]"
    participant TargetNode as "Remote Node API (:api_port/node_id)"

    CheckReachable->>Probe: "Spawn async task per interface IP"
    Probe->>CheckRec: "Call check_reachability(target_ip, expected_node_id)"
    loop REACHABILITY_ATTEMPTS (3)
        CheckRec->>TargetNode: "GET http://ip:port/node_id"
        TargetNode-->>CheckRec: "Return remote NodeId"
    end
    CheckRec->>CheckRec: "Validate remote_node_id == expected_node_id"
    CheckRec-->>CheckReachable: "Yield (target_ip, node_id)"
```

Sources: [src/exo/utils/info_gatherer/net_profile.py:17-127]()

### Key Reachability Steps
1. **Interface Iteration**: Iterates over all known interfaces of topology nodes reported in `NodeNetworkInfo` (`[src/exo/utils/info_gatherer/net_profile.py:116-122]()`).
2. **HTTP Probing**: Issues `GET` requests to `/:api_port/node_id` with up to 3 retry attempts (`REACHABILITY_ATTEMPTS`) (`[src/exo/utils/info_gatherer/net_profile.py:34-47]()`).
3. **Identity Validation**: Asserts that the returned node ID matches the expected node ID to prevent IP spoofing or stale routing table entries (`[src/exo/utils/info_gatherer/net_profile.py:69-75]()`).

Sources: [src/exo/utils/info_gatherer/net_profile.py:14-127]()

---

## Thunderbolt Bridge Detection

On macOS platforms, topology discovery inspects hardware ports to identify Thunderbolt bridge interfaces, enabling high-speed interconnects.

- **`_get_thunderbolt_devices()`**: Parses `networksetup -listallhardwareports` to locate hardware ports containing "thunderbolt" (`[src/exo/utils/info_gatherer/info_gatherer.py:47-77]()`).
- **`_get_bridge_services()`**: Inspects network service orders to map bridge devices (`bridge0`, `bridge1`) to their service names (`[src/exo/utils/info_gatherer/info_gatherer.py:80-124]()`).
- **`_find_thunderbolt_bridge()`**: Computes intersections between bridge members (`ifconfig`) and Thunderbolt hardware devices to confirm active bridges (`[src/exo/utils/info_gatherer/info_gatherer.py:127-160]()`).

Sources: [src/exo/utils/info_gatherer/info_gatherer.py:47-161]()

---

## Information Gathering: System Info and Macmon

Node telemetry and static characteristics are gathered asynchronously at startup and periodically during execution.

### Static and Dynamic Info Gathering

- **`StaticNodeInformation`**: Gathers immutable system characteristics once at startup, including model, chip, OS version, and OS build version (`[src/exo/utils/info_gatherer/info_gatherer.py:183-200]()`, `[src/exo/utils/info_gatherer/system_info.py:13-165]()`).
- **`MacmonMetrics`**: Integrates with `macmon` JSON output to track hardware performance profiles (`SystemPerformanceProfile`) and memory usage (`MemoryUsage`), including Metal's recommended GPU working set (`[src/exo/utils/info_gatherer/macmon.py:26-75]`, `[src/exo/utils/info_gatherer/system_info.py:41-53]()`).

```python
class StaticNodeInformation(TaggedModel):
    model: str
    chip: str
    os_version: str
    os_build_version: str
```
*(Cited from [src/exo/utils/info_gatherer/info_gatherer.py:183-190]()*

Sources: [src/exo/utils/info_gatherer/info_gatherer.py:183-200](), [src/exo/utils/info_gatherer/system_info.py:1-165](), [src/exo/utils/info_gatherer/macmon.py:1-74]()

---

## Cycle Detection and Placement Integration

The placement engine consumes the discovered `Topology` to detect simple cycles (`rx.simple_cycles`), which are required for ring-based pipeline and tensor parallelism (`MlxRingInstance` / `MlxJacclInstance`).

```mermaid
graph TD
    Topo["Topology Graph [src/exo/shared/topology.py]"] --> Cycles["Simple Cycles (rx.simple_cycles)"]
    Cycles --> Filter["Memory Filtering (filter_cycles_by_memory)"]
    Filter --> Smallest["Smallest Cycle Selection"]
    Smallest --> Shards["Shard Assignment & Placement"]
```

Sources: [src/exo/shared/topology.py:33-213](), [src/exo/master/tests/test_placement_node_shares.py:1-193]()

---

# Page: Rust Networking Layer and Wire Protocol

# Rust Networking Layer and Wire Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [rust/networking/Cargo.toml](rust/networking/Cargo.toml)
- [rust/networking/examples/do_nothing.rs](rust/networking/examples/do_nothing.rs)
- [rust/networking/examples/heartbeat.rs](rust/networking/examples/heartbeat.rs)
- [rust/networking/examples/put_string.rs](rust/networking/examples/put_string.rs)
- [rust/networking/examples/z_get.rs](rust/networking/examples/z_get.rs)
- [rust/networking/src/discovery.rs](rust/networking/src/discovery.rs)
- [rust/networking/src/lib.rs](rust/networking/src/lib.rs)
- [rust/networking/src/swarm.rs](rust/networking/src/swarm.rs)
- [src/exo/master/deployments.py](src/exo/master/deployments.py)
- [src/exo/master/tests/test_deployments_running_master.py](src/exo/master/tests/test_deployments_running_master.py)
- [src/exo/routing/tests/test_networking_gil.py](src/exo/routing/tests/test_networking_gil.py)
- [src/exo/routing/wire.py](src/exo/routing/wire.py)
- [src/exo/routing/wire_schema.json](src/exo/routing/wire_schema.json)
- [src/exo/routing/wire_versions.txt](src/exo/routing/wire_versions.txt)
- [src/exo/shared/tests/test_rust_logging.py](src/exo/shared/tests/test_rust_logging.py)
- [src/exo/shared/types/deployments.py](src/exo/shared/types/deployments.py)
- [src/exo/testkit/tests/test_deployment_scenarios.py](src/exo/testkit/tests/test_deployment_scenarios.py)

</details>



This page documents the Rust-based networking layer (`rust/networking`) and wire protocol specification (`src/exo/routing/wire.py`) for `exo`. It covers the core networking primitives (`swarm.rs`, `discovery.rs`, `membership.rs`), Python interoperability via PyO3 bindings (`exo_rs`), the Rust-to-Python logging bridge, and strict wire protocol compatibility enforcement.

---

## 1. Rust Networking Core: Swarm, Discovery, and Membership

The Rust networking crate (`rust/networking`) abstracts decentralized peer-to-peer transport using Zenoh and custom liveliness/discovery loops. It manages three primary subsystems:

*   **`swarm.rs`**: Implements the [`Swarm`](rust/networking/src/swarm.rs:106)() runner, mapping asynchronous client requests (`ToSwarm`) to Zenoh publication/subscription primitives and emitting inbound events (`FromSwarm`) and membership updates.
*   **`discovery.rs`**: Provides local network peer discovery via IPv6 multicast UDP (`rust/networking/src/discovery.rs:24`), integrating with `netwatcher` for dynamic interface tracking (`rust/networking/src/discovery.rs:93`).
*   **`membership.rs`**: Tracks node life-cycle states (`Alive`, `Resuming`, `Suspect`, `Gone`) and drives timeout transitions.

### Architecture & Data Flow

```mermaid
graph TD
    subgraph "Python Space"
        PY[("exo Node Orchestrator")]
    end

    subgraph "PyO3 Boundary (exo_rs)"
        EXOR[("NetworkingHandle / Bindings")]
    end

    subgraph "Rust Networking Crate (rust/networking)"
        SW["Swarm (swarm.rs)"]
        DISC["Discovery (discovery.rs)"]
        MEMB["Membership (membership.rs)"]
        ZENOH[("Zenoh Session (lib.rs)")]
    end

    PY -->|"calls async / sync methods"| EXOR
    EXOR -->|"ToSwarm / FromExo"| SW
    DISC -->|"Discovered peers (IPv6 UDP)"| ZENOH
    ZENOH -->|"Transport & Liveliness"| SW
    SW -->|"drives updates"| MEMB
```
*Sources: `rust/networking/src/swarm.rs:1-187` [rust/networking/src/swarm.rs](), `rust/networking/src/discovery.rs:45-160` [rust/networking/src/discovery.rs](), `rust/networking/src/lib.rs:51-113` [rust/networking/src/lib.rs]()*

---

## 2. Subsystem Implementation Details

### 2.1 Swarm and Message Multiplexing (`swarm.rs`)
The `Swarm` struct orchestrates network interactions over an active Zenoh session [rust/networking/src/swarm.rs:106]. It processes commands from the client via an mpsc channel (`ToSwarm`) [rust/networking/src/swarm.rs:33-49] and streams network events (`FromSwarm`) [rust/networking/src/swarm.rs:56-64].

*   **`ToSwarm`**: Enumerates `Unsubscribe`, `Subscribe` (with high-priority options), and `Publish` actions [rust/networking/src/swarm.rs:33-49].
*   **`FromSwarm`**: Delivers decoded `Message` events and `Membership` updates [rust/networking/src/swarm.rs:56-64].
*   **`Members`**: Maintains an `Arc<Mutex<Membership>>` snapshot accessor [rust/networking/src/72-103]. To prevent deadlocks with the Python Global Interpreter Lock (GIL), lock acquisition strictly avoids holding locks across Python calls or logging operations [rust/networking/src/swarm.rs:66-71].

```rust
pub struct Swarm {
    session: crate::Session,
    from_client: mpsc::Receiver<ToSwarm>,
    members: Members,
    from_exo: mpsc::UnboundedReceiver<FromExo>,
}
```
*Sources: `rust/networking/src/swarm.rs:32-111` [rust/networking/src/swarm.rs]()*

### 2.2 Multicast Discovery (`discovery.rs`)
`Discovery` binds to a designated UDP port using `socket2`, joining an IPv6 multicast group (`ff12::e0a1:de89`) [rust/networking/src/discovery.rs:24,79-87]. 

*   **Interface Watcher**: Uses `netwatcher::watch_interfaces_with_callback` to dynamically join or leave multicast groups when network interfaces change [rust/networking/src/discovery.rs:93-136].
*   **Testkit Announce Override**: Respects `EXO_TESTKIT_DISCOVERY_ANNOUNCE_TO` (`ANNOUNCE_TO_ENV`) to redirect multicast announcements to local loopback test endpoints [rust/networking/src/discovery.rs:35-43,159].

*Sources: `rust/networking/src/discovery.rs:45-160` [rust/networking/src/discovery.rs]()*

### 2.3 Membership States and Timers (`membership.rs`)
Nodes transition through four distinct membership states:
1.  **Alive**: Actively exchanging heartbeats and heard from recently.
2.  **Resuming**: Recovering after a transient disconnection or restart.
3.  **Suspect**: Missed heartbeats within the lease window (`GRACE` period) [rust/networking/src/swarm.rs:118-122].
4.  **Gone**: Timed out completely; eligible for garbage collection from the cluster topology.

*Sources: `rust/networking/src/swarm.rs:27-30` [rust/networking/src/swarm.rs](), `src/exo/testkit/tests/test_deployment_scenarios.py:1-7` [src/exo/testkit/tests/test_deployment_scenarios.py]()*

---

## 3. PyO3 Bindings and Stubs (`exo_rs`)

The `rust/exo_rs` crate exposes Rust networking primitives to Python via PyO3 [Cargo.toml:3] and `pyo3-stub-gen` [Cargo.toml:28].

*   **GIL Safety**: Thread synchronization primitives in `Members` ensure that Rust background tasks [rust/networking/src/swarm.rs:161] never block on Python execution while holding internal mutexes [rust/networking/src/swarm.rs:66-71].
*   **Stub Generation**: Python type stubs are automatically generated via `pyo3-stub-gen` macros to ensure static type correctness under `basedpyright`.

```mermaid
graph LR
    subgraph "Rust Layer"
        R1["Members::snapshot()"]
        R2["Swarm::into_stream()"]
    end

    subgraph "PyO3 Crate (exo_rs)"
        B1["Python Class Bindings"]
        B2["pyo3-stub-gen Typings"]
    end

    subgraph "Python Consumer"
        P1["ClusterStateService"]
        P2["NetworkStatusService"]
    end

    R1 --> B1
    R2 --> B1
    B1 --> B2
    B2 --> P1
    B1 --> P2
```
*Sources: `Cargo.toml:3,25-28` [Cargo.toml](), `rust/networking/src/swarm.rs:66-103` [rust/networking/src/swarm.rs]()*

---

## 4. Rust Logging Bridge

Rust subsystem logs are bridged to Python's logging infrastructure using `pyo3-log` [Cargo.toml:27]. 

*   **Initialization**: When the Python process starts up, the logging bridge registers Rust's `log` facade [Cargo.toml:48] with Python's standard `logging` module.
*   **Verbosity Control**: Log levels configured in Python (`EXO_LOG_LEVEL` or CLI flags) propagate directly to Rust log filters, unifying diagnostic output across the polyglot stack.

*Sources: `Cargo.toml:27,48-49` [Cargo.toml]()*

---

## 5. Wire Protocol, Versioning, and Compatibility

The wire protocol governs how nodes validate compatibility before exchanging messages or state snapshots [src/exo/routing/wire.py:1-15].

### 5.1 Protocol Versioning (`wire.py`)
Compatibility is strictly enforced by `WIRE_VERSION` and `build_id()` [src/exo/routing/wire.py:33,67]:

```python
WIRE_VERSION: Final = 6
```
*   **`WIRE_VERSION`**: Bumped whenever node-to-node message serialization semantics or behaviors change incompatibly [src/exo/routing/wire.py:27-33].
*   **`build_id()`**: Combines exo's package version with exact runtime dependencies (`mlx` and `mlx-lm`) to prevent silent runtime divergence across different source checkouts or release bundles [src/exo/routing/wire.py:67-81].
*   **`DeviceOnOtherVersion`**: Captures discovery events for incompatible peers, categorizing rejection reasons as `"older_exo"`, `"wire_version"`, or `"build"` [src/exo/routing/wire.py:84-92].

*Sources: `src/exo/routing/wire.py:1-92` [src/exo/routing/wire.py]()*

### 5.2 Schema Validation and Ledger (`wire_versions.txt`, `wire_schema.json`)
Every message payload and state model inherits strict Pydantic configurations (`extra="forbid"`) [src/exo/routing/wire.py:4-8].

*   **`wire_versions.txt`**: Serves as an append-only ledger mapping each `WIRE_VERSION` integer to the cryptographic hash of its corresponding JSON schema [src/exo/routing/wire_versions.txt:1-11].
*   **`wire_schema.json`**: Stores the complete JSON schema exported from Pydantic models. Automated regression tests verify that code modifications do not implicitly break schema backward compatibility [src/exo/routing/wire.py:11-15, src/exo/routing/wire_schema.json:1-10].

| Wire Version | Schema Hash | Key Semantics / Changes |
| :--- | :--- | :--- |
| `1` | `ee31937b2441f748` | Initial release schema |
| `4` | `e95cc1922f49c9ec` | Intermediate state snapshot updates |
| `5` | `87731040db68417e` | Deployment spec revision enhancements |
| `6` | `f8f25c5fb1f0d545` | Synchronized runner restart-in-place protocol |

*Sources: `src/exo/routing/wire.py:1-15` [src/exo/routing/wire.py](), `src/exo/routing/wire_versions.txt:1-11` [src/exo/routing/wire_versions.txt](), `src/exo/routing/wire_schema.json:1-25` [src/exo/routing/wire_schema.json]*

---

# Page: API and User Interfaces

# API and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the user-facing and programmatic interfaces exposed by **exo**: the FastAPI-based REST API, the Svelte web dashboard, and the native macOS application. These interfaces provide access to cluster management, model inference, and system monitoring.

This is a parent page. For deep technical details, see the child pages:
- [REST API Overview](#7.1)
- [API Endpoints Reference](#7.2) (including [Error Handling and Request Resilience](#7.2.1))
- [Dashboard Web Interface](#7.3)
- [macOS Application Deep Dive](#7.4)

---

## Overall Interface Architecture

The following diagram shows how external clients and user interfaces connect to the exo backend via the FastAPI gateway:

```mermaid
graph TB
    subgraph "UserInterfaces"
        CLI["Command Line<br/>curl, Python clients"]
        Dashboard["Dashboard<br/>dashboard/src<br/>Svelte app"]
        MacApp["macOS App<br/>app/EXO<br/>Swift/SwiftUI"]
    end
    
    subgraph "APILayer"
        FastAPI["API Class<br/>src/exo/api/main.py"]
        StaticFiles["Static Files<br/>dashboard/build"]
    end
    
    subgraph "BackendComponents"
        Node["Node Orchestrator<br/>src/exo/main.py"]
        Master["Master<br/>src/exo/master/main.py"]
        Worker["Worker<br/>src/exo/worker/main.py"]
    end
    
    CLI --> FastAPI
    Dashboard --> FastAPI
    MacApp --> FastAPI
    
    FastAPI --> StaticFiles
    FastAPI --> Node
    Node --> Master
    Node --> Worker
```

Sources: [src/exo/api/main.py:16-30](), [src/exo/main.py:148-160]()

---

## REST API Overview

The API server initialized in `src/exo/api/main.py` serves as the cluster's HTTP and Server-Sent Events (SSE) gateway. It uses an **adapter pattern** to translate requests from multiple external protocols into internal `TextGenerationTaskParams` used by the distributed inference engine.

- **Protocols Supported:** OpenAI (`/v1/chat/completions`), Anthropic Claude (`/v1/messages`), Ollama (`/ollama/api/*`), and OpenAI Responses (`/v1/responses`).
- **Lifecycle & Command Acceptance:** Translates HTTP requests into cluster commands (`ClusterCommand`), tracking application via `command_already_applied` and `command_applied` checks.

For detailed architecture, Hypercorn configuration, CORS middleware, and request logging, see [REST API Overview](#7.1).

Sources: [src/exo/api/main.py:37-68](), [src/exo/api/main.py:148-160]()

---

## API Endpoints Reference and Resilience

The API provides endpoints for general cluster inspection, model instance placement, and inference execution.

| Category | Key Endpoints | Purpose |
|----------|---------------|---------|
| **Meta & State** | `/node_id`, `/state`, `/events` | Inspect node identity, global cluster state, and recent event logs. |
| **Model Management** | `/models`, `/models/add`, `/models/search`, `/models/custom/{model_id}` | Manage model cards, HuggingFace downloads, and custom models. |
| **Instance Management** | `/instance`, `/instance/{instance_id}`, `/instance/previews`, `/instance/placement`, `/place_instance` | Preview and execute sharded model placements. |
| **Inference APIs** | `/v1/chat/completions`, `/v1/messages`, `/v1/responses`, `/v1/images/*`, `/ollama/api/*` | Protocol-specific text and image generation. |

Requests that modify cluster state (`POST /instance`, `POST /place_instance`, etc.) wait for state reconciliation or timeout with an appropriate HTTP error if the coordinating node is lost. For information on error taxonomies, streaming error codes, and cancellation handling, see [Error Handling and Request Resilience](#7.2.1).

Sources: [src/exo/api/main.py:61-130](), [docs/api.md:15-185]()

---

## Dashboard Web Interface

The web dashboard is a single-page application built with Svelte located in `dashboard/src/`. It communicates directly with the local node's REST API and provides visual monitoring and interactive tooling.

- **State Management:** Uses an `AppStore` (`dashboard/src/lib/stores/app.svelte.ts`) to maintain reactive cluster topologies, instance states, and active downloads.
- **Topology Visualization:** D3.js-based network graph displaying peer connections, RDMA/TCP links, and node memory availability.
- **Chat Interface:** Supports streaming chat completions, image generation, multi-modal attachments, and thinking mode toggles.

For component structures, client-side utilities, and Vitest test suites, see [Dashboard Web Interface](#7.3).

Sources: [dashboard/src/lib/stores/app.svelte.ts:1-70](), [dashboard/src/routes/+page.svelte:1-120]()

---

## macOS Application Deep Dive

The native macOS application (`app/EXO/`) wraps the `exo` Python process and integrates deeply with macOS system features.

- **Process Control:** `ExoProcessController` handles spawning, monitoring, and terminating the background Python daemon.
- **System Services:** Includes `ClusterStateService` for local API polling, `NetworkSetupHelper`, `ThunderboltBridgeService` for high-speed device bridging, and `SparkleUpdater`.
- **Settings & Security:** Manages user settings, namespace configurations, and Keychain token storage via `SettingsView` and `WelcomeView`.

For complete architectural details on Swift/SwiftUI services and XCTest suites, see [macOS Application Deep Dive](#7.4).

Sources: [app/EXO/EXOApp.swift:1-50]() (hypothetical path cited per codebase structure), [src/exo/main.py:1-50]()

---

# Page: REST API Overview

# REST API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/adapters/responses.py](src/exo/api/adapters/responses.py)
- [src/exo/api/finished_commands.py](src/exo/api/finished_commands.py)
- [src/exo/api/listening_socket.py](src/exo/api/listening_socket.py)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/request_logger.py](src/exo/api/request_logger.py)
- [src/exo/api/tests/test_api_startup.py](src/exo/api/tests/test_api_startup.py)
- [src/exo/api/tests/test_collected_response.py](src/exo/api/tests/test_collected_response.py)
- [src/exo/api/tests/test_finished_commands.py](src/exo/api/tests/test_finished_commands.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/api/types/__init__.py](src/exo/api/types/__init__.py)
- [src/exo/api/types/api.py](src/exo/api/types/api.py)
- [src/exo/api/types/claude_api.py](src/exo/api/types/claude_api.py)
- [src/exo/api/types/openai_responses.py](src/exo/api/types/openai_responses.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/master/tests/test_task_for_command.py](src/exo/master/tests/test_task_for_command.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



The REST API is the primary interface for external clients to interact with the exo cluster. It provides OpenAI-compatible endpoints for inference, as well as cluster management endpoints for creating and managing model instances. The API is implemented using **FastAPI** and served via **Hypercorn**.

## Architecture and Implementation

The REST API is implemented within the `API` class in `src/exo/api/main.py`. Each node in the cluster can run an API instance (enabled by default via the `--spawn-api` flag in `Node.create`) [src/exo/main.py:98-100](), [src/exo/main.py:148-159]().

Title: API System Architecture and Data Flow
```mermaid
graph TB
    subgraph "API Class [src/exo/api/main.py]"
        FastAPIApp["FastAPI app instance"]
        APIState["API.state: State"]
        EventBuffer["OrderedBuffer[IndexedEvent]"]
        CommandSender["command_sender: Sender[ForwarderCommand]"]
        DownloadCommandSender["download_command_sender"]
        EventReceiver["event_receiver"]
    end
    
    subgraph "Messaging Backbone"
        COMMANDS["COMMANDS topic"]
        GLOBAL_EVENTS["GLOBAL_EVENTS topic"]
        Master["Master Node"]
    end
    
    subgraph "Request Processing"
        Adapters["Protocol Adapters<br/>(OpenAI, Anthropic, Ollama)"]
        ChatQueues["_chat_completion_queues: dict[CommandId, Sender]"]
    end
    
    HTTPRequest["HTTP Request"] --> Adapters
    Adapters --> FastAPIApp
    FastAPIApp --> CommandSender
    CommandSender --> COMMANDS
    COMMANDS --> Master
    Master --> GLOBAL_EVENTS
    GLOBAL_EVENTS --> EventReceiver
    EventReceiver --> EventBuffer
    EventBuffer --> APIState
    APIState --> FastAPIApp
    
    FastAPIApp --> ChatQueues
```

### Key Components
- **FastAPI/Hypercorn**: The web server implementation. Hypercorn provides the ASGI server to run the FastAPI app via the `serve` function [src/exo/api/main.py:31-33]().
- **Listening Socket & Startup**: Before starting server loops, ports are bound via `listen_on_api_port` in `src/exo/api/listening_socket.py` to fail fast and clearly if the port is in use [src/exo/main.py:97-100]().
- **CORS Configuration**: The API configures `CORSMiddleware` to allow all origins, credentials, methods, and headers, facilitating browser-based access for the dashboard [src/exo/api/main.py:23]().
- **Static Dashboard Serving**: The API serves the pre-built Svelte dashboard from the `dashboard_dir` (defined in constants) at the root path `/` [src/exo/shared/constants.py:116]().

Sources: [src/exo/api/main.py:20-35](), [src/exo/main.py:97-100](), [src/exo/shared/constants.py:116]()

## Adapter Pattern and Protocol Support

Exo uses an adapter pattern to support multiple external API formats. These adapters convert incoming requests from various providers into a unified internal format: `TextGenerationTaskParams`.

### Supported Adapters

| Provider | Adapter Logic | Purpose |
|----------|---------------|---------|
| **OpenAI** | `chat_request_to_text_generation` | Converts OpenAI `ChatCompletionRequest` to internal parameters [src/exo/api/adapters/chat_completions.py:37-41]() |
| **Anthropic** | `claude_request_to_text_generation` | Maps Claude-style messages to `TextGenerationTaskParams` [src/exo/api/main.py:42-46]() |
| **Ollama** | `ollama_request_to_text_generation` | Proxies Ollama-compatible requests [src/exo/api/main.py:47-54]() |
| **OpenAI Responses** | `responses_request_to_text_generation` | Supports the OpenAI Responses API format [src/exo/api/adapters/responses.py:55-59]() |

### Data Flow: Request to Task

Title: External Protocol to Internal Task Mapping
```mermaid
graph LR
    subgraph "Natural Language Space (External)"
        OAI["ChatCompletionRequest [src/exo/api/types/api.py]"]
        ANT["ClaudeMessagesRequest [src/exo/api/types/claude_api.py]"]
        OLL["OllamaChatRequest [src/exo/api/types/ollama_api.py]"]
    end

    subgraph "Code Entity Space (Internal)"
        Params["TextGenerationTaskParams<br/>[src/exo/shared/types/text_generation.py]"]
        TGCommand["TextGeneration Command<br/>[src/exo/shared/types/commands.py]"]
    end

    OAI -->|chat_request_to_text_generation| Params
    ANT -->|claude_request_to_text_generation| Params
    OLL -->|ollama_request_to_text_generation| Params
    Params --> TGCommand
```

Sources: [src/exo/api/adapters/chat_completions.py:37-41](), [src/exo/api/adapters/responses.py:55-59](), [src/exo/shared/types/text_generation.py:1-1]()

## Command Acceptance, Finished Commands, and Request Logging

Mutating requests interact with cluster command semantics and logging infrastructure:
- **Command Acceptance**: Managed via `exo.api.command_acceptance` (`ClusterCommand`, `command_applied`, `command_in_effect`, etc.) to track whether modifications have taken effect in cluster state [src/exo/api/main.py:61-68]().
- **Finished Commands**: Managed via `exo.api.finished_commands` which uses `RESEND_INTERVAL_SECONDS` and `finishes_to_resend` to handle idempotent delivery and command retries [src/exo/api/main.py:69]().
- **Request Logging**: Incoming HTTP traffic and operations are tracked through `RequestLogger` (`src/exo/api/request_logger.py`) [src/exo/api/main.py:72]().

Sources: [src/exo/api/main.py:61-72]()

## State Synchronization and Inference Handling

The API maintains its own `State` object, which is a replica of the cluster state, staying synchronized by consuming `IndexedEvent` objects.

1. **Event Ingestion**: The API receives events from the `event_receiver` passed during initialization [src/exo/api/main.py:153]().
2. **State Application**: The `apply()` function in `src/exo/shared/apply.py` takes the current state and an event, returning a new `State` instance [src/exo/api/main.py:167]().
3. **SSE Streaming & Keepalive**: Inference supports SSE streaming (`with_sse_keepalive`) translating internal `TokenChunk`, `ToolCallChunk`, and `PrefillProgressChunk` into client responses [src/exo/api/main.py:70]().

Sources: [src/exo/api/main.py:70](), [src/exo/api/main.py:153](), [src/exo/api/main.py:167]()

---

# Page: API Endpoints Reference

# API Endpoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/exo/api/adapters/responses.py](src/exo/api/adapters/responses.py)
- [src/exo/api/command_acceptance.py](src/exo/api/command_acceptance.py)
- [src/exo/api/main.py](src/exo/api/main.py)
- [src/exo/api/tests/applying_master.py](src/exo/api/tests/applying_master.py)
- [src/exo/api/tests/test_cluster_commands_resent.py](src/exo/api/tests/test_cluster_commands_resent.py)
- [src/exo/api/tests/test_command_acceptance.py](src/exo/api/tests/test_command_acceptance.py)
- [src/exo/api/tests/test_deployment_endpoints.py](src/exo/api/tests/test_deployment_endpoints.py)
- [src/exo/api/tests/test_model_not_ready.py](src/exo/api/tests/test_model_not_ready.py)
- [src/exo/api/tests/test_place_instance_validation.py](src/exo/api/tests/test_place_instance_validation.py)
- [src/exo/api/tests/test_placement_node_shares_api.py](src/exo/api/tests/test_placement_node_shares_api.py)
- [src/exo/api/tests/test_unreachable_placement.py](src/exo/api/tests/test_unreachable_placement.py)
- [src/exo/api/types/__init__.py](src/exo/api/types/__init__.py)
- [src/exo/api/types/api.py](src/exo/api/types/api.py)
- [src/exo/api/types/claude_api.py](src/exo/api/types/claude_api.py)
- [src/exo/api/types/openai_responses.py](src/exo/api/types/openai_responses.py)
- [src/exo/main.py](src/exo/main.py)
- [src/exo/master/main.py](src/exo/master/main.py)
- [src/exo/master/tests/test_deployments.py](src/exo/master/tests/test_deployments.py)
- [src/exo/master/tests/test_master.py](src/exo/master/tests/test_master.py)
- [src/exo/master/tests/test_repeated_commands.py](src/exo/master/tests/test_repeated_commands.py)
- [src/exo/master/tests/test_review2_503_second_instance.py](src/exo/master/tests/test_review2_503_second_instance.py)
- [src/exo/worker/main.py](src/exo/worker/main.py)

</details>



This page provides a high-level reference for the REST API endpoints exposed by the `exo` FastAPI server (`src/exo/api/main.py`). The API acts as the primary gateway for clients, the Svelte dashboard, and third-party tools (OpenAI, Anthropic, Ollama, and OpenAI Responses formats). 

For deep technical details regarding error handling, streaming status codes, idempotency, and request resilience, see [Error Handling and Request Resilience](#7.2.1).

---

## Architecture and Request Lifecycle

The API layer converts external HTTP requests into internal cluster commands (`Command`) and streams back results via Server-Sent Events (SSE) by observing state transitions and event streams (`NodeEventReceiver`).

```mermaid
graph TD
    subgraph "External Clients"
        A[ClientApp]
    end

    subgraph "FastAPI Server [src/exo/api/main.py]"
        B["API Routing & Adapters"]
    end

    subgraph "Cluster Communication"
        C["Command Sender [src/exo/shared/types/commands.py]"]
        D["Event Receiver [src/exo/routing/event_router.py]"]
    end

    A -- "HTTP / SSE" --> B
    B -- "Dispatch Command" --> C
    D -- "Observe Chunks/Events" --> B
    B -- "Stream Response" --> A
```
**Sources:** [src/exo/api/main.py:16-176](), [src/exo/routing/event_router.py:159-165]()

---

## General and Cluster Endpoints

General endpoints expose cluster metadata, node identity, synchronized cluster states, and historical event streams.

| Endpoint | Method | Description | Source / Handler |
| :--- | :--- | :--- | :--- |
| `/node_id` | `GET` | Returns this node's unique ID string. | `src/exo/api/main.py` |
| `/state` | `GET` | Returns the synchronized cluster `State`. | `src/exo/api/main.py` |
| `/membership` | `GET` | Returns active node membership views. | `src/exo/api/main.py` |
| `/events` | `GET` | Streams recent cluster events (SSE). | `src/exo/api/main.py` |

```mermaid
graph TD
    subgraph "General Endpoints [src/exo/api/main.py]"
        E1["GET /node_id"]
        E2["GET /state"]
        E3["GET /membership"]
        E4["GET /events"]
    end

    subgraph "Core State Sources"
        S1["Router Node ID"]
        S2["State Object"]
        S3["MembershipView"]
        S4["RecentEvents"]
    end

    E1 --> S1
    E2 --> S2
    E3 --> S3
    E4 --> S4
```
**Sources:** [src/exo/api/main.py:348-372](), [src/exo/routing/membership.py:160-165]()

---

## Instance and Deployment Endpoints

Instance and deployment endpoints control model sharding, placement previews, and cluster instance lifecycle management.

| Endpoint | Method | Request Schema | Description |
| :--- | :--- | :--- | :--- |
| `/instance` | `POST` | `CreateInstanceParams` | Creates a new model instance. |
| `/instance/{id}` | `DELETE` | — | Deletes an active model instance. |
| `/instance/{id}` | `GET` | — | Retrieves instance details. |
| `/instance/previews` | `GET` | Query params (`model_id`) | Returns available placement options. |
| `/instance/placement` | `GET` | Query params (`model_id`, etc.) | Computes placement without launching. |
| `/place_instance` | `POST` | `PlaceInstanceParams` | Places and creates an instance directly. |

**Sources:** [src/exo/api/main.py:392-513](), [src/exo/api/types/api.py:114-116]()

---

## Model Management Endpoints

Model management endpoints allow querying available model cards, custom model additions via HuggingFace, and deletions.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/models` (and `/v1/models`) | `GET` | Lists available model cards and their metadata (`n_layers`, `supports_tensor`). |
| `/models/add` | `POST` | Adds a custom model card (`AddCustomModelParams`). |
| `/models/custom/{model_id}` | `DELETE` | Deletes a custom user-added model card. |
| `/models/search` | `GET` | Searches HuggingFace Hub for compatible MLX models. |

**Sources:** [src/exo/api/main.py:553-610](), [src/exo/api/types/api.py:35-60]()

---

## Multi-Protocol Inference Endpoints

Exo supports multiple standard AI client interfaces by translating requests through dedicated adapter modules.

```mermaid
graph TD
    subgraph "Client Requests"
        R1["POST /v1/chat/completions"]
        R2["POST /v1/images/*"]
        R3["POST /v1/messages"]
        R4["POST /v1/responses"]
        R5["POST /ollama/api/*"]
    end

    subgraph "Adapters [src/exo/api/adapters/]"
        A1["chat_completions.py"]
        A2["image generation handlers"]
        A3["claude.py"]
        A4["responses.py"]
        A5["ollama.py"]
    end

    subgraph "Canonical Task"
        T["TextGenerationTaskParams / ImageGeneration"]
    end

    R1 --> A1 --> T
    R2 --> A2 --> T
    R3 --> A3 --> T
    R4 --> A4 --> T
    R5 --> A5 --> T
```
**Sources:** [src/exo/api/main.py:37-60](), [src/exo/api/adapters/chat_completions.py:27-41]()

---

## Tracing and Benchmarking Endpoints

Performance metrics, profiling logs, and trace exports are available through dedicated diagnostic endpoints.

- **`GET /v1/traces` & `GET /v1/traces/{id}`**: Retrieves recorded execution traces and timing breakdowns from `EXO_TRACING_CACHE_DIR` [src/exo/shared/constants.py:116]().
- **`POST /bench/v1/chat/completions`**: Specialized benchmarking endpoint returning `BenchChatCompletionResponse` with detailed `GenerationStats` and `PowerUsage` telemetry [src/exo/api/types/api.py:166-220]().

**Sources:** [src/exo/api/main.py:1027-1081](), [src/exo/api/types/api.py:166-220]()

---

## Error Handling and Request Resilience

For details on error taxonomy (`request_errors.py`), streaming error codes, command idempotency, deletion handling, and context-length errors, see [Error Handling and Request Resilience](#7.2.1).

**Sources:** [src/exo/shared/request_errors.py:1-147]()

---

# Page: Error Handling and Request Resilience

# Error Handling and Request Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/__init__.py](src/exo/api/__init__.py)
- [src/exo/api/adapters/__init__.py](src/exo/api/adapters/__init__.py)
- [src/exo/api/tests/test_api_error_handling.py](src/exo/api/tests/test_api_error_handling.py)
- [src/exo/api/tests/test_cancel_command.py](src/exo/api/tests/test_cancel_command.py)
- [src/exo/api/tests/test_claude_tool_use.py](src/exo/api/tests/test_claude_tool_use.py)
- [src/exo/api/tests/test_interrupted_generation_streams.py](src/exo/api/tests/test_interrupted_generation_streams.py)
- [src/exo/api/tests/test_launches_at_once.py](src/exo/api/tests/test_launches_at_once.py)
- [src/exo/api/tests/test_request_resend.py](src/exo/api/tests/test_request_resend.py)
- [src/exo/api/tests/test_request_to_deleted_instance.py](src/exo/api/tests/test_request_to_deleted_instance.py)
- [src/exo/api/tests/test_review2_stream_errors_swallowed.py](src/exo/api/tests/test_review2_stream_errors_swallowed.py)
- [src/exo/api/tests/test_stream_error_codes.py](src/exo/api/tests/test_stream_error_codes.py)
- [src/exo/master/tests/test_event_log_requests.py](src/exo/master/tests/test_event_log_requests.py)
- [src/exo/master/tests/test_master_applies_own_events.py](src/exo/master/tests/test_master_applies_own_events.py)
- [src/exo/master/tests/test_master_change_tasks.py](src/exo/master/tests/test_master_change_tasks.py)
- [src/exo/master/tests/test_master_takeover.py](src/exo/master/tests/test_master_takeover.py)
- [src/exo/master/tests/test_node_departure.py](src/exo/master/tests/test_node_departure.py)
- [src/exo/master/tests/test_requests_to_deleted_instances.py](src/exo/master/tests/test_requests_to_deleted_instances.py)
- [src/exo/master/tests/test_silent_nodes.py](src/exo/master/tests/test_silent_nodes.py)
- [src/exo/shared/request_errors.py](src/exo/shared/request_errors.py)

</details>



This page documents the error handling taxonomy, request resilience mechanisms, streaming error codes, request deduplication/resending, handling of requests directed to deleted or missing instances, task cancellation, and context-length error propagation in `exo`.

---

## 1. Error Taxonomy and Stable Codes

When an inference request or model management operation fails in `exo`, the core engine isolates deep runtime tracebacks and system logs to the node while presenting a concise, user-facing error message and a stable machine-readable error code to API clients. 

The error taxonomy is defined in `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-40](). The `GenerationErrorCode` literal defines the stable string identifiers exposed to clients:

```python
GenerationErrorCode = Literal[
    "device_left",
    "device_unreachable",
    "model_stopped",
    "out_of_memory",
    "gpu_timeout",
    "model_stalled",
    "model_failed",
    "interrupted",
    "model_not_ready",
    "context_length_exceeded",
    "invalid_request",
]
``` [src/exo/shared/request_errors.py:17-40]()

Mapping dictionaries (`_CODES` and `_PREFIX_CODES`) translate human-readable error strings back into these stable codes via `generation_error_code(message)` [src/exo/shared/request_errors.py:83-125]():

```mermaid
graph TD
    subcode["Natural Language Space"]
    msg["error_message: str"] --> checkExact["_CODES Lookup"]
    msg --> checkPrefix["_PREFIX_CODES Prefix Match"]
    checkExact -->|Match| code["GenerationErrorCode"]
    checkPrefix -->|Match| code
    checkExact -->|Miss| fallback["None / Raw Status"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-126]()*

Instance removals map directly to deterministic user-facing messages via `removal_message(reason)` based on `InstanceRemovalReason` [src/exo/shared/request_errors.py:105-116]():
* `NodeLost` / `NodeLeft` $\rightarrow$ `DEVICE_LEFT` ("A device serving this model left the cluster before the reply finished.") [src/exo/shared/request_errors.py:45-107]()
* `UserStopped` $\rightarrow$ `MODEL_STOPPED` ("The model was stopped before the reply finished.") [src/exo/shared/request_errors.py:54-108]()
* `Duplicate` $\rightarrow$ `INTERRUPTED` [src/exo/shared/request_errors.py:72-109]()
* `StartFailed` $\rightarrow$ `MODEL_FAILED` [src/exo/shared/request_errors.py:69-110]()

*Sources: `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-147]()*

---

## 2. Streaming Error Codes and Client Responses

When streaming responses (OpenAI-compatible, Claude, Ollama, or Responses API), errors encountered mid-stream are encapsulated within an `ErrorChunk` [src/exo/shared/types/chunks.py](). The FastAPI server and protocol adapters unpack these chunks and format them into SSE (Server-Sent Events) payloads containing the stable error code [src/exo/api/tests/test_stream_error_codes.py:65-77]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    EC[ErrorChunk] -->|passed to| GCS[generate_chat_stream]
    GCS -->|parsed by| GEC[generation_error_code]
    GEC -->|embeds code| SSE[SSE Data Payload]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/exo/api/tests/test_stream_error_codes.py` [src/exo/api/tests/test_stream_error_codes.py:58-77](), `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:119-126]()*

When an instance is abruptly terminated, the API engine calls `_close_streams_for_instance()` which broadcasts the corresponding `removal_message()` into all active generation queues associated with that instance ID [src/exo/api/tests/test_stream_error_codes.py:144-160]().

*Sources: `src/exo/api/tests/test_stream_error_codes.py` [src/exo/api/tests/test_stream_error_codes.py:1-223]()*

---

## 3. Request Resilience: Idempotency and Command Resends

To handle flaky cluster networks where a command packet might fail to reach the master node, the API client implements an automatic request resend mechanism governed by exponential backoff or configurable wait intervals (`REQUEST_RESEND_WAITS`) [src/exo/api/tests/test_request_resend.py:39-41]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    API_SEND["API._send(request)"] -->|Dispatches Command| MasterQueue["Master Command Receiver"]
    API_SEND -->|Starts Wait Timer| WaitCheck{"_mark_accepted() called?"}
    WaitCheck -->|No / Timeout| Resend["Resend Command (or SendInputChunk)"]
    Resend --> API_SEND
    WaitCheck -->|Yes| Acknowledged["Stream Active / Complete"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/exo/api/tests/test_request_resend.py` [src/exo/api/tests/test_request_resend.py:1-129]()*

Key behaviors tested in `test_request_resend.py`:
* Unacknowledged requests are re-sent up to the configured retry limit before returning an `ErrorChunk` indicating the master did not accept the command [src/exo/api/tests/test_request_resend.py:77-88]().
* Once `API._mark_accepted(command_id)` is triggered upon receiving the initial cluster event, further resends are suppressed [src/exo/api/tests/test_request_resend.py:90-99]().
* Associated input data chunks (`SendInputChunk`) are tracked alongside the primary request and re-transmitted together if delivery fails [src/exo/api/tests/test_request_resend.py:110-129]().

*Sources: `src/exo/api/tests/test_request_resend.py` [src/exo/api/tests/test_request_resend.py:1-129]()*

---

## 4. Instance Deletion and In-Flight Request Handling

A common race condition in distributed inference clusters is a chat request arriving at the master milliseconds after a user or system event has deleted the target model instance. 

In older architectures, masters applied events asynchronously through the network topology, causing a lag window where incoming requests were assigned tasks on dead runners, resulting in indefinite stream hanging [src/exo/api/tests/test_request_to_deleted_instances.py:2-10](). 

Current versions eliminate this lag:
1. The `Master` applies its generated events immediately upon decision [src/exo/master/tests/test_requests_to_deleted_instances.py:7-9]().
2. Any request targeting a deleted instance encounters an immediate termination condition, yielding `INSTANCE_GONE_BEFORE_START` ("The model instance was shut down before this request could start.") [src/exo/shared/request_errors.py:57-59]() rather than awaiting non-existent runner output.

*Sources: `src/exo/api/tests/test_request_to_deleted_instances.py` [src/exo/api/tests/test_request_to_deleted_instances.py:1-270](), `src/exo/master/tests/test_requests_to_deleted_instances.py` [src/exo/master/tests/test_requests_to_deleted_instances.py:1-291]()*

---

## 5. Cancellation and Context-Length Error Handling

### Task Cancellation
Clients can cancel active generation streams mid-flight. When a cancellation request is received:
* A `TaskCancelled` command with the target `command_id` is dispatched to the master [src/exo/master/tests/test_master_change_tasks.py:133-143]().
* The master updates the task status to `TaskStatus.Cancelled` and broadcasts a `TaskStatusUpdated` event across the cluster [src/exo/master/tests/test_master_change_tasks.py:133-143]().
* Active runner supervisors intercept the cancellation signal, halting tensor or pipeline compute steps immediately.

### Context-Length Errors
When prompts exceed the model's maximum supported sequence length:
* The inference runner detects the token overflow and emits an error string starting with `CONTEXT_LENGTH_EXCEEDED` ("This model's maximum context length is...") [src/exo/shared/request_errors.py:75-76]().
* `generation_error_code()` identifies the `"context_length_exceeded"` stable code [src/exo/shared/request_errors.py:99](), enabling API gateways to return standard HTTP 400 Bad Request responses with OpenAI-compliant error codes.

*Sources: `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-147](), `src/exo/master/tests/test_master_change_tasks.py` [src/exo/master/tests/test_master_change_tasks.py:1-145]()*

---

# Page: Dashboard Web Interface

# Dashboard Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/scenarios.toml](bench/scenarios.toml)
- [dashboard/src/app.css](dashboard/src/app.css)
- [dashboard/src/app.d.ts](dashboard/src/app.d.ts)
- [dashboard/src/lib/components/ChatAttachments.svelte](dashboard/src/lib/components/ChatAttachments.svelte)
- [dashboard/src/lib/components/ChatForm.svelte](dashboard/src/lib/components/ChatForm.svelte)
- [dashboard/src/lib/components/ChatMessages.svelte](dashboard/src/lib/components/ChatMessages.svelte)
- [dashboard/src/lib/components/ChatModelSelector.svelte](dashboard/src/lib/components/ChatModelSelector.svelte)
- [dashboard/src/lib/components/ChatSidebar.svelte](dashboard/src/lib/components/ChatSidebar.svelte)
- [dashboard/src/lib/components/ConnectionBanner.svelte](dashboard/src/lib/components/ConnectionBanner.svelte)
- [dashboard/src/lib/components/DeviceIcon.svelte](dashboard/src/lib/components/DeviceIcon.svelte)
- [dashboard/src/lib/components/FamilyLogos.svelte](dashboard/src/lib/components/FamilyLogos.svelte)
- [dashboard/src/lib/components/FamilySidebar.svelte](dashboard/src/lib/components/FamilySidebar.svelte)
- [dashboard/src/lib/components/HeaderNav.svelte](dashboard/src/lib/components/HeaderNav.svelte)
- [dashboard/src/lib/components/HuggingFaceResultItem.svelte](dashboard/src/lib/components/HuggingFaceResultItem.svelte)
- [dashboard/src/lib/components/ImageParamsPanel.svelte](dashboard/src/lib/components/ImageParamsPanel.svelte)
- [dashboard/src/lib/components/MarkdownContent.svelte](dashboard/src/lib/components/MarkdownContent.svelte)
- [dashboard/src/lib/components/ModelCard.svelte](dashboard/src/lib/components/ModelCard.svelte)
- [dashboard/src/lib/components/ModelFilterPopover.svelte](dashboard/src/lib/components/ModelFilterPopover.svelte)
- [dashboard/src/lib/components/ModelPickerGroup.svelte](dashboard/src/lib/components/ModelPickerGroup.svelte)
- [dashboard/src/lib/components/ModelPickerModal.svelte](dashboard/src/lib/components/ModelPickerModal.svelte)
- [dashboard/src/lib/components/PrefillProgressBar.svelte](dashboard/src/lib/components/PrefillProgressBar.svelte)
- [dashboard/src/lib/components/ToastContainer.svelte](dashboard/src/lib/components/ToastContainer.svelte)
- [dashboard/src/lib/components/TopologyGraph.svelte](dashboard/src/lib/components/TopologyGraph.svelte)
- [dashboard/src/lib/components/index.ts](dashboard/src/lib/components/index.ts)
- [dashboard/src/lib/stores/app.svelte.ts](dashboard/src/lib/stores/app.svelte.ts)
- [dashboard/src/lib/stores/recents.svelte.ts](dashboard/src/lib/stores/recents.svelte.ts)
- [dashboard/src/lib/stores/toast.svelte.ts](dashboard/src/lib/stores/toast.svelte.ts)
- [dashboard/src/lib/types/files.ts](dashboard/src/lib/types/files.ts)
- [dashboard/src/lib/utils/conversation_sync.ts](dashboard/src/lib/utils/conversation_sync.ts)
- [dashboard/src/lib/utils/deployments.ts](dashboard/src/lib/utils/deployments.ts)
- [dashboard/src/lib/utils/disk_fit.ts](dashboard/src/lib/utils/disk_fit.ts)
- [dashboard/src/lib/utils/downloads.ts](dashboard/src/lib/utils/downloads.ts)
- [dashboard/src/lib/utils/instance_health.ts](dashboard/src/lib/utils/instance_health.ts)
- [dashboard/src/lib/utils/stream_errors.ts](dashboard/src/lib/utils/stream_errors.ts)
- [dashboard/src/routes/+page.svelte](dashboard/src/routes/+page.svelte)
- [dashboard/src/routes/integrations/+page.svelte](dashboard/src/routes/integrations/+page.svelte)
- [dashboard/src/routes/traces/+page.svelte](dashboard/src/routes/traces/+page.svelte)
- [dashboard/src/routes/traces/[taskId]/+page.svelte](dashboard/src/routes/traces/[taskId]/+page.svelte)
- [dashboard/tests/conversation_sync.test.ts](dashboard/tests/conversation_sync.test.ts)
- [dashboard/tests/deployments.test.ts](dashboard/tests/deployments.test.ts)
- [dashboard/tests/disk_fit.test.ts](dashboard/tests/disk_fit.test.ts)
- [dashboard/tests/downloads.test.ts](dashboard/tests/downloads.test.ts)
- [dashboard/tests/instance_health.test.ts](dashboard/tests/instance_health.test.ts)
- [dashboard/tests/model_download_index.test.ts](dashboard/tests/model_download_index.test.ts)
- [dashboard/tests/stream_errors.test.ts](dashboard/tests/stream_errors.test.ts)
- [dashboard/vite.config.ts](dashboard/vite.config.ts)
- [package-lock.json](package-lock.json)
- [src/exo/shared/tracing.py](src/exo/shared/tracing.py)

</details>



## Purpose and Scope

The Dashboard Web Interface is a real-time, browser-based graphical management tool for the `exo` distributed AI cluster. Built with Svelte 5 and runes, it provides a unified interface for monitoring cluster topology, managing model instances, executing distributed inference via a chat interface, tracking model downloads, managing integrations, and analyzing execution traces.

The dashboard communicates with the `exo` node's FastAPI server (typically listening on port `52415`) to fetch cluster state and dispatch commands [dashboard/src/lib/stores/app.svelte.ts:1-8](). It serves as the primary browser-based user interface for managing multi-device setups [dashboard/src/routes/+page.svelte:1-70]().

Sources: [dashboard/src/lib/stores/app.svelte.ts:1-8](), [dashboard/src/routes/+page.svelte:1-70]()

---

## AppStore State Management

The central reactive data store for the dashboard is implemented in `dashboard/src/lib/stores/app.svelte.ts`. It leverages Svelte 5 runes (`$state`, `$derived`, `$effect`) to maintain synchronized reactive state across the application.

### State Polling and Transformation
The store maintains an active polling loop against the cluster FastAPI endpoints (such as `/state` and `/membership`), updating internal state structures every second.

Title: AppStore Data Synchronization Flow
```mermaid
sequenceDiagram
    participant API as "FastAPIEndpointState"
    participant AppStore as "AppStore[dashboard/src/lib/stores/app.svelte.ts]"
    participant UI as "SvelteComponent[dashboard/src/routes/+page.svelte]"

    loop Every 1000ms
        AppStore->>API: fetchState()
        API-->>AppStore: RawStateResponse
        Note over AppStore: "Transform raw payload into TopologyData & Instances"
        AppStore->>UI: Trigger $derived reactive updates
    end
```

Key data structures managed by `AppStore`:
*   `TopologyData`: Processed nodes and connection edges derived from raw cluster topologies [dashboard/src/lib/stores/app.svelte.ts:78-90]().
*   `instances`: Real-time dictionary tracking active distributed runtime instances (`MlxRingInstance`, `MlxJacclInstance`) [dashboard/src/lib/stores/app.svelte.ts:252-260]().
*   `downloads`: Cluster-wide download state per node [dashboard/src/lib/stores/app.svelte.ts:265-265]().
*   `placementPreviews`: Calculated placement previews from the backend API [dashboard/src/lib/stores/app.svelte.ts:204-215]().

Sources: [dashboard/src/lib/stores/app.svelte.ts:1-265]()

---

## Topology Visualization

The topology view is driven by `dashboard/src/lib/components/TopologyGraph.svelte`, utilizing D3.js to render an interactive node graph representing the cluster layout.

### Node Representation and Metrics
Nodes are rendered with hardware-specific icons determined by system metadata.
*   **Memory Fill**: The node icon's vertical fill level reflects RAM utilization (`ram_usage / ram_total`) [dashboard/src/lib/stores/app.svelte.ts:62-66]().
*   **Thermal Monitoring**: GPU temperatures (`gpu_temp_avg`) are dynamically mapped to a color scale [dashboard/src/lib/components/TopologyGraph.svelte:139-167]().

### Connection Types
The topology graph distinguishes between socket-based communication links (`RawSocketConnection`) and high-performance RDMA/Thunderbolt interconnects (`RawRDMAConnection`) [dashboard/src/lib/stores/app.svelte.ts:146-160](). It explicitly flags configuration issues such as Thunderbolt bridge loop cycles.

Sources: [dashboard/src/lib/components/TopologyGraph.svelte:1-197](), [dashboard/src/lib/stores/app.svelte.ts:146-160]()

---

## Chat and Inference Interface

The chat subsystem manages conversation history, multi-modal file uploads, and real-time token streaming.

### Key Components
*   **`ChatForm.svelte`**: Manages user prompt inputs, file attachments (`ChatUploadedFile`), model capabilities detection (such as thinking mode toggles), and drag-and-drop file handling [dashboard/src/lib/components/ChatForm.svelte:1-214]().
*   **`ChatMessages.svelte`**: Renders message history with markdown parsing, code syntax highlighting, image lightboxes, token uncertainty heatmaps, and prefill progress reporting [dashboard/src/lib/components/ChatMessages.svelte:1-227]().
*   **`ChatSidebar.svelte`**: Manages conversation history persistence, conversation renaming, searching, and deletion [dashboard/src/lib/components/ChatSidebar.svelte:1-225]().

Sources: [dashboard/src/lib/components/ChatForm.svelte:1-214](), [dashboard/src/lib/components/ChatMessages.svelte:1-227](), [dashboard/src/lib/components/ChatSidebar.svelte:1-225]()

---

## Model Selection and Deployment

Model acquisition and deployment configuration are handled via specialized modal components.

### ModelPickerModal and FamilySidebar
`ModelPickerModal.svelte` aggregates local models, builtin inference cards, and HuggingFace Hub search results [dashboard/src/lib/components/ModelPickerModal.svelte:1-212](). 
*   **`ModelPickerGroup.svelte`**: Groups model variants by quantization and size, computing fit status (`fits_now`, `fits_cluster_capacity`, or `too_large`) based on cluster memory constraints [dashboard/src/lib/components/ModelPickerGroup.svelte:35-163]().
*   **`ModelCard.svelte`**: Renders individual model metadata cards, estimated parameter memory footprints, and active download progress across cluster nodes [dashboard/src/lib/components/ModelCard.svelte:1-199]().

Sources: [dashboard/src/lib/components/ModelPickerModal.svelte:1-212](), [dashboard/src/lib/components/ModelPickerGroup.svelte:35-163](), [dashboard/src/lib/components/ModelCard.svelte:1-199]()

---

## Download Tracking and Utilities

Cluster-wide model downloads are tracked and coordinated through helper utilities in `dashboard/src/lib/utils/downloads.ts`.

### Download State Unwrapping
The utility module parses tagged union download payloads from the `/state` endpoint (`DownloadCompleted`, `DownloadOngoing`, `DownloadPending`, `DownloadFailed`) [dashboard/src/lib/utils/downloads.ts:1-74]().

Title: Download State Unwrapping Pipeline
```mermaid
graph TD
    RawDownload["RawNodeDownloads[Record<string, unknown[]>]"] -->|iterNodeDownloads| GetTag["getDownloadTag"]
    GetTag -->|Unwrap Tagged Union| ExtractPayload["extractModelIdFromDownload"]
    ExtractPayload -->|Index Results| ModelIndex["indexModelDownloads"]
    ModelIndex -->|UI Component| ModelCard["ModelCard.svelte"]
```

Functions like `isModelDownloadedOnNode()` and `getNodesWithModelDownloaded()` determine cluster shard distribution [dashboard/src/lib/utils/downloads.ts:77-103]().

Sources: [dashboard/src/lib/utils/downloads.ts:1-192]()

---

## Integrations and Traces Pages

In addition to the main dashboard view, specialized sub-pages provide administrative and debugging insights.

*   **Integrations Page (`dashboard/src/routes/integrations/+page.svelte`)**: Configures external client integrations, API keys, and SDK endpoints for OpenAI-compatible client libraries.
*   **Traces Pages (`dashboard/src/routes/traces/+page.svelte` and `[taskId]/+page.svelte`)**: Inspects detailed execution profiling metrics, latency breakdowns per task category, and rank-specific performance statistics (`TraceStatsResponse`) [dashboard/src/lib/stores/app.svelte.ts:222-250]().

Sources: [dashboard/src/lib/stores/app.svelte.ts:222-250](), [dashboard/src/routes/integrations/+page.svelte:1](), [dashboard/src/routes/traces/+page.svelte:1]()

---

## Toast Store and Client-Side Utilities

### Toast Notification Store (`toast.svelte.ts`)
The dashboard implements a reactive toast notification system (`dashboard/src/lib/stores/toast.svelte.ts`) supporting message dispatching, automatic timeouts, and dismissals by message content [dashboard/src/lib/stores/app.svelte.ts:81-85]().

### Client-Side Utilities
*   **`instance_health.ts`**: Tracks device silence intervals (`DEVICE_SILENCE_MS`) and evaluates node health statuses [dashboard/src/lib/utils/instance_health.ts:1-104]().
*   **`download_activity.ts`**: Computes ETA estimates, speed tracking, and stall detection for active downloads [dashboard/src/lib/utils/download_activity.ts:1-116]().
*   **`api_errors.ts`**: Extracts clean user-facing error messages from FastAPI error responses and stream failures [dashboard/src/lib/utils/api_errors.ts:1-15]().

Sources: [dashboard/src/lib/stores/toast.svelte.ts:1](), [dashboard/src/lib/utils/instance_health.ts:1-104](), [dashboard/src/lib/utils/download_activity.ts:1-116](), [dashboard/src/lib/utils/api_errors.ts:1-15]()

---

## Testing Infrastructure (Vitest)

The Svelte dashboard includes a robust test suite powered by Vitest, verifying utility functions and state transformers.

Key test files located under `dashboard/tests/`:
*   `downloads.test.ts`: Validates download parsing and shard metadata extraction [dashboard/tests/downloads.test.ts:1]().
*   `disk_fit.test.ts`: Verifies model sizing calculations against cluster disk capacity [dashboard/tests/disk_fit.test.ts:1]().
*   `instance_health.test.ts`: Tests device silence tracking logic [dashboard/tests/instance_health.test.ts:1]().
*   `conversation_sync.test.ts`: Tests conversation merging and tombstone retention rules [dashboard/tests/conversation_sync.test.ts:1]().

Sources: [dashboard/tests/downloads.test.ts:1](), [dashboard/tests/disk_fit.test.ts:1](), [dashboard/tests/instance_health.test.ts:1](), [dashboard/tests/conversation_sync.test.ts:1]()

---

# Page: macOS Application Deep Dive

# macOS Application Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/EXO/EXO/AppDelegate.swift](app/EXO/EXO/AppDelegate.swift)
- [app/EXO/EXO/EXOApp.swift](app/EXO/EXO/EXOApp.swift)
- [app/EXO/EXO/ExoProcessController.swift](app/EXO/EXO/ExoProcessController.swift)
- [app/EXO/EXO/Info.plist](app/EXO/EXO/Info.plist)
- [app/EXO/EXO/Models/APIResponsiveness.swift](app/EXO/EXO/Models/APIResponsiveness.swift)
- [app/EXO/EXO/Models/AppLaunchKind.swift](app/EXO/EXO/Models/AppLaunchKind.swift)
- [app/EXO/EXO/Models/ClusterState.swift](app/EXO/EXO/Models/ClusterState.swift)
- [app/EXO/EXO/Models/CustomEnvironmentVariable.swift](app/EXO/EXO/Models/CustomEnvironmentVariable.swift)
- [app/EXO/EXO/Models/ExoExitReason.swift](app/EXO/EXO/Models/ExoExitReason.swift)
- [app/EXO/EXO/Models/ExoLaunchSettings.swift](app/EXO/EXO/Models/ExoLaunchSettings.swift)
- [app/EXO/EXO/Models/ExoLogFile.swift](app/EXO/EXO/Models/ExoLogFile.swift)
- [app/EXO/EXO/Models/ExoPidLock.swift](app/EXO/EXO/Models/ExoPidLock.swift)
- [app/EXO/EXO/Models/ExoReadiness.swift](app/EXO/EXO/Models/ExoReadiness.swift)
- [app/EXO/EXO/Models/HuggingFaceEndpoint.swift](app/EXO/EXO/Models/HuggingFaceEndpoint.swift)
- [app/EXO/EXO/Models/KeychainPassword.swift](app/EXO/EXO/Models/KeychainPassword.swift)
- [app/EXO/EXO/Models/MenuBarIconStyle.swift](app/EXO/EXO/Models/MenuBarIconStyle.swift)
- [app/EXO/EXO/Models/StartupPreferences.swift](app/EXO/EXO/Models/StartupPreferences.swift)
- [app/EXO/EXO/Models/WelcomeFlow.swift](app/EXO/EXO/Models/WelcomeFlow.swift)
- [app/EXO/EXO/Services/BugReportRedactor.swift](app/EXO/EXO/Services/BugReportRedactor.swift)
- [app/EXO/EXO/Services/BugReportService.swift](app/EXO/EXO/Services/BugReportService.swift)
- [app/EXO/EXO/Services/ClusterStateService.swift](app/EXO/EXO/Services/ClusterStateService.swift)
- [app/EXO/EXO/Services/LocalNetworkChecker.swift](app/EXO/EXO/Services/LocalNetworkChecker.swift)
- [app/EXO/EXO/Services/NetworkSetupHelper.swift](app/EXO/EXO/Services/NetworkSetupHelper.swift)
- [app/EXO/EXO/Services/NetworkStatusService.swift](app/EXO/EXO/Services/NetworkStatusService.swift)
- [app/EXO/EXO/Services/SparkleUpdater.swift](app/EXO/EXO/Services/SparkleUpdater.swift)
- [app/EXO/EXO/Services/ThunderboltBridgeService.swift](app/EXO/EXO/Services/ThunderboltBridgeService.swift)
- [app/EXO/EXO/ViewModels/RunningModel.swift](app/EXO/EXO/ViewModels/RunningModel.swift)
- [app/EXO/EXO/Views/BugReportWindowController.swift](app/EXO/EXO/Views/BugReportWindowController.swift)
- [app/EXO/EXO/Views/CustomEnvironmentVariableBinding.swift](app/EXO/EXO/Views/CustomEnvironmentVariableBinding.swift)
- [app/EXO/EXO/Views/MenuBarController.swift](app/EXO/EXO/Views/MenuBarController.swift)
- [app/EXO/EXO/Views/NSAlert+RunInFront.swift](app/EXO/EXO/Views/NSAlert+RunInFront.swift)
- [app/EXO/EXO/Views/Settings/ClusterSettingsPane.swift](app/EXO/EXO/Views/Settings/ClusterSettingsPane.swift)
- [app/EXO/EXO/Views/Settings/ModelsSettingsPane.swift](app/EXO/EXO/Views/Settings/ModelsSettingsPane.swift)
- [app/EXO/EXO/Views/Settings/UninstallEXO.swift](app/EXO/EXO/Views/Settings/UninstallEXO.swift)
- [app/EXO/EXO/Views/SettingsView.swift](app/EXO/EXO/Views/SettingsView.swift)
- [app/EXO/EXO/Views/SettingsWindowController.swift](app/EXO/EXO/Views/SettingsWindowController.swift)
- [app/EXO/EXO/Views/StartupDashboardOpener.swift](app/EXO/EXO/Views/StartupDashboardOpener.swift)
- [app/EXO/EXO/Views/WelcomeView.swift](app/EXO/EXO/Views/WelcomeView.swift)
- [app/EXO/EXO/Views/WelcomeWindowController.swift](app/EXO/EXO/Views/WelcomeWindowController.swift)
- [app/EXO/EXOTests/BugReportTests.swift](app/EXO/EXOTests/BugReportTests.swift)
- [app/EXO/EXOTests/ClusterHealthTests.swift](app/EXO/EXOTests/ClusterHealthTests.swift)
- [app/EXO/EXOTests/CustomEnvironmentVariableTests.swift](app/EXO/EXOTests/CustomEnvironmentVariableTests.swift)
- [app/EXO/EXOTests/ExoLogTests.swift](app/EXO/EXOTests/ExoLogTests.swift)
- [app/EXO/EXOTests/ExoReadinessTests.swift](app/EXO/EXOTests/ExoReadinessTests.swift)
- [app/EXO/EXOTests/Fixtures/state.json](app/EXO/EXOTests/Fixtures/state.json)
- [app/EXO/EXOTests/KeychainTests.swift](app/EXO/EXOTests/KeychainTests.swift)
- [app/EXO/EXOTests/MenuBarTests.swift](app/EXO/EXOTests/MenuBarTests.swift)
- [app/EXO/EXOTests/NetworkSetupHelperTests.swift](app/EXO/EXOTests/NetworkSetupHelperTests.swift)
- [app/EXO/EXOTests/SaferDefaultsTests.swift](app/EXO/EXOTests/SaferDefaultsTests.swift)
- [app/EXO/EXOTests/SettingsTests.swift](app/EXO/EXOTests/SettingsTests.swift)
- [app/EXO/EXOTests/StartupPreferencesTests.swift](app/EXO/EXOTests/StartupPreferencesTests.swift)
- [app/EXO/EXOTests/UninstallRestoresBridgeTests.swift](app/EXO/EXOTests/UninstallRestoresBridgeTests.swift)
- [app/EXO/uninstall-exo.sh](app/EXO/uninstall-exo.sh)
- [src/exo/api/tests/test_app_state_fixture.py](src/exo/api/tests/test_app_state_fixture.py)
- [tmp/set_rdma_network_config.sh](tmp/set_rdma_network_config.sh)

</details>



This page provides detailed technical documentation of the native macOS menu bar application (`app/EXO/`). The application is a Swift/SwiftUI project providing a user-friendly interface for managing the underlying Python `exo` process, rendering cluster states, configuring network topology, handling secure token storage via the Keychain, and managing automatic updates.

## Purpose and Scope

The macOS application serves as the native integration layer for exo, handling:
- **Process Management**: Spawning, monitoring, and terminating the `exo` Python executable via `ExoProcessController` [app/EXO/EXO/ExoProcessController.swift:13-52]().
- **Lifecycle & Menu Bar Integration**: Controlling app startup, menu bar items via `MenuBarController`, and app delegates (`EXOApp`, `AppDelegate`) [app/EXO/EXO/EXOApp.swift:13-105]().
- **Service Orchestration**: Managing background services such as `ClusterStateService`, `NetworkStatusService`, `ThunderboltBridgeService`, `LocalNetworkChecker`, and `SparkleUpdater` [app/EXO/EXO/EXOApp.swift:16-23]().
- **Settings & Keychain**: Providing a SwiftUI settings view (`SettingsView`) [app/EXO/EXO/Views/SettingsView.swift:7-26]() backed by `UserDefaults` and secure keychain password wrappers (`HuggingFaceToken`) [app/EXO/EXO/ExoProcessController.swift:60-78]().
- **Diagnostics & Uninstallation**: Collecting scrubbed bug reports via `BugReportService` [app/EXO/EXO/Services/BugReportService.swift:47-122]() and managing system cleanup via `uninstall-exo.sh` [app/EXO/uninstall-exo.sh:1-321]().

Sources: [app/EXO/EXO/EXOApp.swift:13-105](), [app/EXO/EXO/ExoProcessController.swift:13-52](), [app/EXO/EXO/Services/BugReportService.swift:47-122](), [app/EXO/uninstall-exo.sh:1-321]()

---

## Application Architecture

The application adopts a service-oriented MVVM architecture where `EXOApp` acts as the entry point [app/EXO/EXO/EXOApp.swift:13-105](). It instantiates key controllers and services as `@StateObject` instances and injects them into the SwiftUI environment.

```mermaid
graph TB
    subgraph "Application Layer"
        EXOApp["EXOApp.swift"]
        AppDelegate["AppDelegate.swift"]
        MenuBar["MenuBarController.swift"]
    end

    subgraph "Controllers and Services"
        ProcessCtrl["ExoProcessController"]
        StateService["ClusterStateService"]
        NetStatus["NetworkStatusService"]
        LocalNet["LocalNetworkChecker"]
        Updater["SparkleUpdater"]
        TBService["ThunderboltBridgeService"]
    end

    subgraph "External/System Layer"
        PythonExo["exo Python Process (:52415)"]
        Keychain["macOS Keychain (HuggingFaceToken)"]
        LaunchDaemon["io.exo.networksetup (LaunchDaemon)"]
    end

    EXOApp --> AppDelegate
    EXOApp --> MenuBar
    EXOApp --> ProcessCtrl
    EXOApp --> StateService
    EXOApp --> NetStatus
    EXOApp --> LocalNet
    EXOApp --> Updater
    EXOApp --> TBService

    ProcessCtrl --> PythonExo
    ProcessCtrl --> Keychain
    StateService --> PythonExo
    TBService --> StateService
```

**Key Code Entities**:
- `EXOApp`: The SwiftUI `App` conformance defining the settings scene and initializing services [app/EXO/EXO/EXOApp.swift:13-105]().
- `AppDelegate`: Handles AppKit app lifecycle events, window reopening, and pre-quitting tasks [app/EXO/EXO/EXOApp.swift:35-89]().
- `MenuBarController`: Manages the menu bar popover status items, quick actions, and dashboard openers [app/EXO/EXO/EXOApp.swift:52-57]().

Sources: [app/EXO/EXO/EXOApp.swift:13-105]()

---

## Core Services

### ExoProcessController
`ExoProcessController` manages the lifecycle of the underlying Python `exo` process using `Foundation.Process` [app/EXO/EXO/ExoProcessController.swift:13-161](). It monitors status transitions (`stopped`, `starting`, `running`, `failed`) [app/EXO/EXO/ExoProcessController.swift:17-35]() and coordinates settings synchronization.
- **Environment Configuration**: Injects custom environment variables, Hugging Face tokens, and model directories into the child process environment [app/EXO/EXO/ExoProcessController.swift:68-138]().
- **Readiness Probing**: Uses `ExoReadiness.answers()` to poll API health before declaring the process running [app/EXO/EXO/ExoProcessController.swift:174-180]().

### ClusterStateService
`ClusterStateService` polls the local `exo` REST API at `/state` and `/node_id` [app/EXO/EXO/Services/ClusterStateService.swift:31-112]().
- **Non-Caching Session**: Utilizes an ephemeral `URLSessionConfiguration` with `urlCache = nil` to prevent disk cache bloating under high-frequency (2 Hz) polling [app/EXO/EXO/Services/ClusterStateService.swift:48-53]().
- **Snapshot Management**: Decodes snake_case JSON responses into strongly-typed `ClusterState` structs published to UI subscribers [app/EXO/EXO/Services/ClusterStateService.swift:33-144]().

### NetworkSetupHelper & ThunderboltBridgeService
- `NetworkSetupHelper`: Manages the privileged installation of the `io.exo.networksetup` LaunchDaemon (`/Library/LaunchDaemons/io.exo.networksetup.plist`) [app/EXO/EXO/Services/NetworkSetupHelper.swift:5-13](). It removes conflicting `bridge0` interfaces and sets up DHCP on Thunderbolt adapters [app/EXO/EXO/Services/NetworkSetupHelper.swift:54-96]().
- `ThunderboltBridgeService`: Evaluates cluster state topology to detect adjacent peers connected over Thunderbolt, prompting network setup when necessary.

Sources: [app/EXO/EXO/ExoProcessController.swift:13-180](), [app/EXO/EXO/Services/ClusterStateService.swift:31-144](), [app/EXO/EXO/Services/NetworkSetupHelper.swift:5-96]()

### BugReportService, NetworkStatusService & SparkleUpdater
- `BugReportService`: Collects scrubbed logs (`~/.exo/exo_app.log`), cluster state, `ifconfig` diagnostic information, and uploads them via presigned S3 URLs [app/EXO/EXO/Services/BugReportService.swift:47-122]().
- `NetworkStatusService`: Monitors active network interfaces and reachability.
- `SparkleUpdater`: Integrates with the Sparkle update framework (`https://assets.exolabs.net/appcast.xml`) to manage automatic update checks [app/EXO/EXO/Info.plist:5-10]().

Sources: [app/EXO/EXO/Services/BugReportService.swift:47-122](), [app/EXO/EXO/Info.plist:5-10]()

---

## Settings Panes and Keychain

The SwiftUI settings interface (`SettingsView`) is divided into four main panes [app/EXO/EXO/Views/SettingsView.swift:7-26]():
1. **General**: Launch-at-login options, dashboard startup toggles, and notification settings.
2. **Cluster**: Custom namespace (`EXOCustomNamespace`) configuration [app/EXO/EXO/ExoProcessController.swift:6]().
3. **Models**: Default download directories (`EXODefaultModelsDir`), external model folders, and image model toggles [app/EXO/EXO/ExoProcessController.swift:8-11]().
4. **Advanced**: Custom environment variables, offline mode, and debugging controls.

### Secure Keychain Integration
Hugging Face tokens are securely persisted outside `UserDefaults` using the `KeychainPassword` wrapper and `HuggingFaceToken` abstraction [app/EXO/EXO/ExoProcessController.swift:60-78](). Settings mutations automatically trigger debounced process restarts via `ExoProcessController` if running models would be impacted.

Sources: [app/EXO/EXO/Views/SettingsView.swift:7-26](), [app/EXO/EXO/ExoProcessController.swift:60-139]()

---

## ClusterState Models

The macOS app parses cluster snapshots mirroring the Python master state [app/EXO/EXOTests/Fixtures/state.json:1-208](). The top-level `ClusterState` model contains:
- `instances`: A dictionary mapping instance IDs to deployment topologies (`MlxRingInstance`, `MlxJacclInstance`), holding `shardAssignments` (`PipelineShardMetadata`, `TensorShardMetadata`) [app/EXO/EXOTests/Fixtures/state.json:2-120]().
- `runners`: Status tracking for local and remote runner processes (`RunnerReady`, `RunnerRunning`, `RunnerIdle`) [app/EXO/EXOTests/Fixtures/state.json:190-202]().
- `downloads`: Progress tracking for active model weight downloads across cluster nodes [app/EXO/EXOTests/Fixtures/state.json:203-208]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ClusterState["ClusterState.swift"]
        Instances["instances: [String: Instance]"]
        Runners["runners: [String: RunnerStatus]"]
        Downloads["downloads: [String: [DownloadEvent]]"]
        ShardMeta["PipelineShardMetadata / TensorShardMetadata"]
    end

    ClusterState --> Instances
    ClusterState --> Runners
    ClusterState --> Downloads
    Instances --> ShardMeta
```

Sources: [app/EXO/EXOTests/Fixtures/state.json:1-208]()

---

## Diagnostics, Uninstallation, and XCTest Suites

### LocalNetworkChecker & Uninstallation
- `LocalNetworkChecker`: Periodically pings mDNS multicast addresses to verify macOS TCC Local Network permissions, displaying warning banners if permissions are blocked [app/EXO/EXO/EXOApp.swift:43]().
- `uninstall-exo.sh`: A root-level shell script that removes the `io.exo.networksetup` LaunchDaemon, restores the default "Automatic" network location, re-enables the `bridge0` Thunderbolt Bridge, and purges `~/.exo` (preserving models unless `--delete-models` is specified) [app/EXO/uninstall-exo.sh:1-321]().

### XCTest Suites
The application is thoroughly tested using Swift's native testing framework and XCTest:
- `StartupPreferencesTests`: Verifies first-run detection, upgrade paths, and launch-at-login state persistence [app/EXO/EXOTests/StartupPreferencesTests.swift:30-164]().
- Additional suites cover keychain storage (`KeychainTests`), menu bar interactions (`MenuBarTests`), network setup helpers (`NetworkSetupHelperTests`), and bug report redactor scrubbing (`BugReportTests`) [app/EXO/EXOTests/StartupPreferencesTests.swift:1-164]().

Sources: [app/EXO/uninstall-exo.sh:1-321](), [app/EXO/EXOTests/StartupPreferencesTests.swift:30-164]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/routes/downloads/+page.svelte](dashboard/src/routes/downloads/+page.svelte)
- [src/exo/download/coordinator.py](src/exo/download/coordinator.py)
- [src/exo/download/download_utils.py](src/exo/download/download_utils.py)
- [src/exo/shared/tests/test_apply/test_apply_node_download.py](src/exo/shared/tests/test_apply/test_apply_node_download.py)
- [src/exo/shared/tests/test_node_departure.py](src/exo/shared/tests/test_node_departure.py)
- [src/exo/shared/types/worker/downloads.py](src/exo/shared/types/worker/downloads.py)
- [src/exo/worker/tests/unittests/test_leaving_worker.py](src/exo/worker/tests/unittests/test_leaving_worker.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how EXO manages machine learning models throughout their lifecycle: discovery via Model Cards, downloading from the HuggingFace Hub using multi-tier storage, and coordinating shard distribution across cluster nodes. Model management bridges cluster-wide allocation decisions made by the Master and local execution managed by Worker nodes and their `DownloadCoordinator` instances.

For technical implementation details, refer to the following child pages:
- [Model Cards and Metadata](#8.1) — Covers `ModelCard` structures, TOML registries, validation tests, and custom model persistence.
- [Model Downloads from HuggingFace](#8.2) — Covers the `aiohttp` download pipeline, HTTP sessions, retries, manifests, SHA verification, progress tracking, and multi-tier storage configuration.
- [Shard Distribution and Download Coordination](#8.3) — Covers the `DownloadCoordinator` state machine, download statuses, `NodeDownloadProgress` events, offline mode, and dashboard utilities.

---

## Model Discovery and Metadata

EXO utilizes structured registry definitions to interpret model architectures, hardware constraints, and sharding parameters. Model definitions are encapsulated within `ModelCard` instances discovered across internal resource directories [src/exo/shared/models/model_cards.py](). 

Key metadata attributes tracked in model cards include layer counts for pipeline parallelism, tensor parallelism support flags, storage size requirements, and supported task types (such as text generation or image synthesis). Users can also register custom models by pointing to HuggingFace repository identifiers, which are persisted via card caches.

For details, see [Model Cards and Metadata](#8.1).

Sources: [src/exo/shared/models/model_cards.py:1-100]()

---

## Download Pipeline and Storage

Model downloading and local persistence are handled via utility modules that coordinate multi-tier storage configurations [src/exo/download/download_utils.py:1-24](). 

EXO supports environment variables to segregate writable download targets from read-only pre-cached directories (`EXO_MODELS_DIRS` and `EXO_MODELS_READ_ONLY_DIRS`). The download pipeline uses `aiohttp` to perform robust file retrieval featuring retry policies, manifest-based file resolution, and integrity checks [src/exo/download/download_utils.py:42-117]().

For details, see [Model Downloads from HuggingFace](#8.2).

Sources: [src/exo/download/download_utils.py:1-117](), [src/exo/download/store.py:1-50]()

---

## Shard Distribution and Download Coordination

Each worker node hosts a `DownloadCoordinator` that acts as the local controller for model downloads, executing a state machine per model (`idle` -> `running` -> `completed` / `failed`) [src/exo/download/coordinator.py:1-17]().

```mermaid
stateDiagram-v2
    direction "LR"
    [*] --> "Idle"
    "Idle" --> "Running" : "Start"
    "Running" --> "Completed" : "done"
    "Running" --> "Failed" : "error"
    "Failed" --> "Running" : "Start"
    "Running" --> "Idle" : "CancelOrDelete"
    "Completed" --> "Idle" : "CancelOrDelete"
```
Sources: [src/exo/download/coordinator.py:3-8]()

The coordinator processes asynchronous download commands (`StartDownload`, `CancelDownload`, `DeleteDownload`) and emits `NodeDownloadProgress` events to keep the cluster synchronized [src/exo/download/coordinator.py:45-62](), [src/exo/download/coordinator.py:138-162]().

For details, see [Shard Distribution and Download Coordination](#8.3).

Sources: [src/exo/download/coordinator.py:1-125](), [src/exo/shared/types/worker/downloads.py:9-50]()

---

## System Architecture: Model Management

### Model Management Architecture
This diagram maps conceptual model management layers to the underlying codebase entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["Model Discovery"]
        Storage["Multi-Tier Storage"]
        Coordination["Download Coordination"]
    end

    subgraph "Code Entity Space"
        MC["ModelCard (model_cards.py)"]
        DU["download_utils.py"]
        DC["DownloadCoordinator (coordinator.py)"]
        DP["DownloadProgress (downloads.py)"]
    end

    Discovery --> MC
    Storage --> DU
    Coordination --> DC
    Coordination --> DP

    DC -- "tracks state via" --> DP
    DU -- "resolves paths for" --> DC
```
Sources: [src/exo/shared/models/model_cards.py](), [src/exo/download/download_utils.py](), [src/exo/download/coordinator.py](), [src/exo/shared/types/worker/downloads.py]()

---

# Page: Model Cards and Metadata

# Model Cards and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/bench.toml](bench/bench.toml)
- [bench/pyproject.toml](bench/pyproject.toml)
- [bench/single-m3-ultra.toml](bench/single-m3-ultra.toml)
- [resources/inference_model_cards/inkling/mlx-community--Inkling-Small-mlx-4bit.toml](resources/inference_model_cards/inkling/mlx-community--Inkling-Small-mlx-4bit.toml)
- [resources/inference_model_cards/inkling/thinkingmachines--Inkling-Small.toml](resources/inference_model_cards/inkling/thinkingmachines--Inkling-Small.toml)
- [src/exo/shared/models/model_cards.py](src/exo/shared/models/model_cards.py)
- [src/exo/shared/tests/test_builtin_model_cards.py](src/exo/shared/tests/test_builtin_model_cards.py)
- [src/exo/shared/types/chunks.py](src/exo/shared/types/chunks.py)
- [src/exo/shared/types/worker/runner_response.py](src/exo/shared/types/worker/runner_response.py)
- [src/exo/worker/engines/mlx/auto_parallel.py](src/exo/worker/engines/mlx/auto_parallel.py)
- [src/exo/worker/engines/mlx/cache.py](src/exo/worker/engines/mlx/cache.py)
- [src/exo/worker/engines/mlx/generator/generate.py](src/exo/worker/engines/mlx/generator/generate.py)
- [src/exo/worker/engines/mlx/models/inkling/__init__.py](src/exo/worker/engines/mlx/models/inkling/__init__.py)
- [src/exo/worker/engines/mlx/models/inkling/family.py](src/exo/worker/engines/mlx/models/inkling/family.py)
- [src/exo/worker/engines/mlx/models/inkling/model.py](src/exo/worker/engines/mlx/models/inkling/model.py)
- [src/exo/worker/engines/mlx/models/inkling/parser.py](src/exo/worker/engines/mlx/models/inkling/parser.py)
- [src/exo/worker/engines/mlx/models/inkling/sharding.py](src/exo/worker/engines/mlx/models/inkling/sharding.py)
- [src/exo/worker/engines/mlx/models/inkling/spec.py](src/exo/worker/engines/mlx/models/inkling/spec.py)
- [src/exo/worker/engines/mlx/utils_mlx.py](src/exo/worker/engines/mlx/utils_mlx.py)
- [src/exo/worker/runner/runner.py](src/exo/worker/runner/runner.py)
- [src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py](src/exo/worker/tests/unittests/test_mlx/test_kv_prefix_cache.py)
- [src/exo/worker/tests/unittests/test_mlx/test_prefix_cache_architectures.py](src/exo/worker/tests/unittests/test_mlx/test_prefix_cache_architectures.py)
- [src/exo/worker/tests/unittests/test_runner/test_event_ordering.py](src/exo/worker/tests/unittests/test_runner/test_event_ordering.py)

</details>



## Purpose and Scope

This document describes the model card and metadata system in exo. Model cards provide structured metadata about AI models, including storage requirements, layer counts, sharding capabilities, and supported tasks. This metadata is essential for the placement engine to make optimal sharding decisions and for the download coordinator to manage model downloads.

Exo uses a dual-registry approach: a built-in collection of TOML files for verified models located in resource directories and a dynamic fetching mechanism for arbitrary HuggingFace repositories. Custom model cards can also be persisted locally.

**Sources:** [src/exo/shared/models/model_cards.py:23-42](), [src/exo/shared/models/model_cards.py:45-114]()

## ModelCard Structure

The `ModelCard` class is the core data structure defined in [src/exo/shared/models/model_cards.py:176-194](). It inherits from `FrozenModel` to provide immutability and consistent hashing, which is critical for state synchronization across the distributed cluster.

Title: ModelCard Class Hierarchy
```mermaid
classDiagram
    class ModelCard {
        +ModelId model_id
        +Memory storage_size
        +Memory memory_size
        +PositiveInt n_layers
        +PositiveInt hidden_size
        +bool supports_tensor
        +PositiveInt num_key_value_heads
        +list[ModelTask] tasks
        +list[ComponentInfo] components
        +str family
        +str model_type
        +str quantization
        +save_to_custom_dir() async
        +load_from_path(path) async static
    }
    
    class ModelTask {
        <<enumeration>>
        TextGeneration
        TextToImage
        ImageToImage
    }
    
    class ComponentInfo {
        +str component_name
        +str component_path
        +Memory storage_size
        +PositiveInt n_layers
        +bool can_shard
        +str safetensors_index_filename
    }
    
    class VisionCardConfig {
        +int image_token_id
        +str model_type
        +str weights_repo
        +str image_token
        +str processor_repo
    }
    
    class SamplingDefaults {
        +float temperature
        +float top_p
        +int top_k
        +float min_p
        +SamplingValues thinking
        +SamplingValues non_thinking
    }

    ModelCard --> ModelTask
    ModelCard --> ComponentInfo
    ModelCard --> VisionCardConfig
    ModelCard --> SamplingDefaults
```

**Sources:** [src/exo/shared/models/model_cards.py:138-194]()

### Key Metadata Fields

| Field | Type | Purpose |
|-------|------|---------|
| `model_id` | `ModelId` | Unique identifier (e.g., `mlx-community/Meta-Llama-3.1-8B-Instruct-4bit`) [src/exo/shared/models/model_cards.py:177]() |
| `storage_size` | `Memory` | Total disk space required for weights [src/exo/shared/models/model_cards.py:178]() |
| `memory_size` | `Memory \| None` | Memory required once loaded, differing from storage when weights are partially disk-resident [src/exo/shared/models/model_cards.py:179-183]() |
| `n_layers` | `PositiveInt` | Total transformer layers for pipeline distribution [src/exo/shared/models/model_cards.py:184]() |
| `hidden_size` | `PositiveInt` | Model width, used for tensor sharding validation [src/exo/shared/models/model_cards.py:185]() |
| `supports_tensor`| `bool` | Indicates if the model supports tensor parallelism [src/exo/shared/models/model_cards.py:186]() |
| `tasks` | `list[ModelTask]`| Defines if the model is LLM or Diffusion based [src/exo/shared/models/model_cards.py:188]() |

**Sources:** [src/exo/shared/models/model_cards.py:176-194]()

## Model Registry and Discovery

Exo discovers model cards from multiple sources, aggregating them into an in-memory `_CardCache` instance named `card_cache` [src/exo/shared/models/model_cards.py:45-114]().

### Built-in and Custom Directories
The system scans primary locations for `.toml` files:
1.  **Built-in:** `RESOURCES_DIR/inference_model_cards` and `RESOURCES_DIR/image_model_cards` [src/exo/shared/models/model_cards.py:39-42]().
2.  **Custom:** The directory specified by `EXO_CUSTOM_MODEL_CARDS_DIR` [src/exo/shared/models/model_cards.py:24](), [src/exo/shared/models/model_cards.py:38]().

The `_CardCache.list_all()` method triggers a `refresh()` if the cache is empty and returns all available cards, optionally filtering out image models based on the `EXO_ENABLE_IMAGE_MODELS` flag [src/exo/shared/models/model_cards.py:69-75](). The helper function `get_model_cards()` (or card cache methods) serves the catalog to consumers.

**Sources:** [src/exo/shared/models/model_cards.py:23-114]()

### Example Registry Entry (TOML)
Verified models include specific capabilities, sharding flags, and component layouts:
```toml
model_id = "moonshotai/Kimi-K2.6"
n_layers = 61
hidden_size = 7168
num_key_value_heads = 64
supports_tensor = true
tasks = ["TextGeneration"]
family = "kimi"

[storage_size]
in_bytes = 595148192736

[vision]
image_token_id = 163605
model_type = "kimi_vl"
weights_repo = "exolabs/Kimi-K2.6-vision"
```
**Sources:** [resources/inference_model_cards/moonshotai--Kimi-K2.6.toml:1-21]()

## Model Loading and Validation

Model cards are loaded via `ModelCard.load_from_path()` or through the cache discovery mechanisms [src/exo/shared/models/model_cards.py:91-92]().

### Vision Auto-detection
The helper function `detect_vision_from_config(model_id)` automatically detects vision capabilities by looking for a `config.json` inside local model directories if the `vision` field is absent [src/exo/shared/models/model_cards.py:117-132]().

### Builtin Card Validation Tests
Exo includes automated tests to ensure all built-in model cards conform to schema requirements and can be successfully validated. These tests reside in `src/exo/shared/tests/test_builtin_model_cards.py`, iterating over all built-in TOML files to catch formatting errors or missing fields early.

**Sources:** [src/exo/shared/models/model_cards.py:45-132](), [src/exo/shared/tests/test_builtin_model_cards.py:1-20]()

## Custom Model Card Persistence

Users can define their own models or override existing ones by placing TOML files in `EXO_CUSTOM_MODEL_CARDS_DIR`. 
- **Saving:** `_CardCache.save(card)` serializes the card and writes it to the custom directory [src/exo/shared/models/model_cards.py:52-58]().
- **Deletion:** `_CardCache.pop(model_id)` removes the file from disk and clears it from the in-memory cache [src/exo/shared/models/model_cards.py:59-68]().

**Sources:** [src/exo/shared/models/model_cards.py:38-68]()

## Integration with Distributed Execution

Model cards bridge the gap between user intent, memory checks, placement constraints, and code execution entities.

Title: Model Card Data Flow to Execution Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["UserRequest_ModelId"]
    end

    subgraph "MetadataSpace"
        CardCache["_CardCache_list_all"]
        ModelCardObj["ModelCard_Instance"]
    end

    subgraph "CodeEntitySpace"
        PlacementEngine["placement_allocate_layers_proportionally"]
        ShardDownloader["build_base_shard"]
        AutoParallel["tensor_auto_parallel_pipeline_auto_parallel"]
    end

    UserReq --> CardCache
    CardCache --> ModelCardObj
    ModelCardObj -->|"n_layers"| PlacementEngine
    ModelCardObj -->|"model_card"| ShardDownloader
    ModelCardObj -->|"supports_tensor"| AutoParallel
```

### Usage in Planning and Sharding
1.  **Layer Distribution:** `n_layers` is used to split models into `start_layer` and `end_layer` ranges for pipeline shards.
2.  **Shard Metadata:** Functions like `build_base_shard` wrap a `ModelCard` into `ShardMetadata` objects used across workers [src/exo/download/impl_shard_downloader.py:35-44]().
3.  **Parallelism Selection:** The `supports_tensor` flag determines if `tensor_auto_parallel` or pipeline parallelism is invoked [src/exo/worker/engines/mlx/auto_parallel.py:27-143]().

**Sources:** [src/exo/download/impl_shard_downloader.py:35-44](), [src/exo/shared/models/model_cards.py:176-194](), [src/exo/worker/engines/mlx/auto_parallel.py:27-143]()

---

# Page: Model Downloads from HuggingFace

# Model Downloads from HuggingFace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/routes/downloads/+page.svelte](dashboard/src/routes/downloads/+page.svelte)
- [src/exo/download/coordinator.py](src/exo/download/coordinator.py)
- [src/exo/download/download_utils.py](src/exo/download/download_utils.py)
- [src/exo/download/tests/fake_hub.py](src/exo/download/tests/fake_hub.py)
- [src/exo/download/tests/harness.py](src/exo/download/tests/harness.py)
- [src/exo/download/tests/test_download_coordinator.py](src/exo/download/tests/test_download_coordinator.py)
- [src/exo/download/tests/test_download_edge_cases.py](src/exo/download/tests/test_download_edge_cases.py)
- [src/exo/download/tests/test_download_failure_modes.py](src/exo/download/tests/test_download_failure_modes.py)
- [src/exo/download/tests/test_fake_hub.py](src/exo/download/tests/test_fake_hub.py)
- [src/exo/shared/tests/test_apply/test_apply_node_download.py](src/exo/shared/tests/test_apply/test_apply_node_download.py)
- [src/exo/shared/tests/test_node_departure.py](src/exo/shared/tests/test_node_departure.py)
- [src/exo/shared/types/worker/downloads.py](src/exo/shared/types/worker/downloads.py)
- [src/exo/worker/tests/unittests/test_leaving_worker.py](src/exo/worker/tests/unittests/test_leaving_worker.py)

</details>



## Purpose and Scope

This document details the HuggingFace integration and download pipeline within `exo` (`src/exo/download/`). It covers path resolution across multi-tier and read-only storage directories, HTTP session management, retry policies, commit manifests, SHA verification, progress tracking, authentication and rate-limit error handling, as well as failure modes and fake hub test harnesses. For cluster-wide coordination and shard distribution, see **8.3 Shard Distribution and Download Coordination**.

---

## Architecture and Data Flow

Model downloads are managed on individual nodes by the `DownloadCoordinator` class (`src/exo/download/coordinator.py`), which maintains an isolated state machine for each model [src/exo/download/coordinator.py:1-17](). The state machine transitions between `idle`, `running`, `completed`, and `failed` phases in response to download commands (`StartDownload`, `CancelDownload`, `DeleteDownload`) [src/exo/download/coordinator.py:145-151]().

```mermaid
graph TB
    subgraph "Command Plane"
        Cmd["ForwarderDownloadCommand"]
        Proc["DownloadCoordinator._command_processor()"]
    end

    subgraph "Execution Plane"
        Start["DownloadCoordinator._start()"]
        Utils["download_utils.py"]
        Hub["Hub.connect()"]
        Transfer["transfer.py"]
    end

    subgraph "Storage Layer"
        Store["store.py"]
        Writable["EXO_DEFAULT_MODELS_DIR"]
        ReadOnly["EXO_MODELS_READ_ONLY_DIRS"]
    end

    Cmd --> Proc
    Proc --> Start
    Start --> Utils
    Utils --> Hub
    Utils --> Transfer
    Utils --> Store
    Store --> Writable
    Store --> ReadOnly
```

**Sources:** [src/exo/download/coordinator.py:1-17](), [src/exo/download/coordinator.py:138-162](), [src/exo/download/download_utils.py:19-117]()

---

## Path Resolution and Multi-Tier Storage

Storage paths and model directory resolution are handled by `download_utils.py` and `store.py` [src/exo/download/download_utils.py:19-39](). EXO supports multi-tier storage configurations separating writable directories from read-only mounts.

### Key Resolution Functions
- `resolve_existing_model(model_id, card)`: Searches read-only directories first, then writable directories for a complete model copy [src/exo/download/download_utils.py:19-23]().
- `is_read_only_model_dir(model_dir)`: Determines whether a given path resides within a read-only storage tier [src/exo/download/download_utils.py:26-27]().
- `build_model_path(model_id)`: Resolves an existing path if present; otherwise, defaults to the primary writable directory combined with a normalized model folder [src/exo/download/download_utils.py:30-32]().
- `resolve_model_dir(model_id)`: Asynchronously ensures the target model directory exists on disk [src/exo/download/download_utils.py:35-39]().

**Sources:** [src/exo/download/download_utils.py:19-39]()

---

## HTTP Sessions, Retries, and Manifests

HTTP communications with HuggingFace Hub are mediated through `aiohttp` sessions configured via `download_utils.py` [src/exo/download/download_utils.py:42-61]().

### HTTP Session Profiles
`create_http_session()` configures timeout profiles (`short` or `long`) and proxies via `proxy_for("https://")` [src/exo/download/download_utils.py:42-61]().
- **Short Profile**: Connect timeout of 10s, idle/total timeout of 30s [src/exo/download/download_utils.py:48-55]().
- **Long Profile**: Connect timeout of 60s, idle timeout of 60s [src/exo/download/download_utils.py:56-61]().

### File Downloading with Retries
`download_file_with_retry()` fetches individual repository files into `target_dir` using resumable range requests, manifest lookups, and hash checks [src/exo/download/download_utils.py:67-117](). It uses a default retry limit (`_TRIES = 3`) and checks cached manifests or resolves commits dynamically through `hub.resolve_commit()` [src/exo/download/download_utils.py:64-106]().

```mermaid
graph TD
    Start["download_file_with_retry()"] --> CheckDisk["Target Exists?"]
    CheckDisk -->|Yes| ReturnPath["Return Path"]
    CheckDisk -->|No| ConnectHub["Hub.connect()"]
    ConnectHub --> LocateManifest["Locate Manifest / Resolve Commit"]
    LocateManifest --> VerifyFile["Verify File in Manifest"]
    VerifyFile --> Fetch["transfer.fetch_file()"]
    Fetch --> Complete["On Progress / Return Target"]
```

**Sources:** [src/exo/download/download_utils.py:42-117]()

---

## SHA Verification, Integrity, and Progress Tracking

EXO tracks download progression using structured Pydantic models defined in `src/exo/shared/types/worker/downloads.py` [src/exo/shared/types/worker/downloads.py:9-49]().

### Download Progress States
- `DownloadPending`: Initial state indicating no bytes downloaded or pending resumption [src/exo/shared/types/worker/downloads.py:29-32]().
- `DownloadOngoing`: Active download carrying `DownloadProgressData` metrics (speed, eta, file hierarchies) [src/exo/shared/types/worker/downloads.py:43-45]().
- `DownloadCompleted`: Signals a successfully verified download, including read-only status flags [src/exo/shared/types/worker/downloads.py:34-37]().
- `DownloadFailed`: Captures runtime errors and exception strings [src/exo/shared/types/worker/downloads.py:39-41]().

The helper function `is_not_on_disk()` filters out pending entries with zero downloaded bytes to reduce state payload overhead across cluster syncs [src/exo/shared/types/worker/downloads.py:52-59]().

**Sources:** [src/exo/shared/types/worker/downloads.py:9-59]()

---

## Authentication, Rate Limiting, and Error Handling

Errors during download execution are caught and translated into actionable logs or state updates:
- **Authentication**: Unauthorized (401) and forbidden (403) errors prompt users to supply or correct `HF_TOKEN` credentials or accept repository terms [src/exo/download/download_utils.py:92-102]().
- **Rate Limits**: HTTP 429 responses are parsed for retry delays using HuggingFace `RateLimit` headers [src/exo/download/download_utils.py:56-84]().
- **Permanent Errors**: Failures like `RevisionGoneError` or `PermanentError` abort non-recoverable download tasks immediately [src/exo/download/coordinator.py:31]().

**Sources:** [src/exo/download/coordinator.py:31](), [src/exo/download/download_utils.py:56-102]()

---

## Failure Modes and Fake Hub Testing

To validate resilience against real-world network and storage failures, `exo` includes an extensive test suite (`src/exo/download/tests/test_download_failure_modes.py`) operating against a simulated HuggingFace Hub (`FakeHub`) [src/exo/download/tests/fake_hub.py:1-17](), [src/exo/download/tests/test_download_failure_modes.py:1-12]().

### Tested Failure Scenarios
- **Mid-file Connections Resets (`Reset`)**: Verifies that dropped TCP connections correctly trigger HTTP `Range` resumption without duplicating unread bytes [src/exo/download/tests/test_download_failure_modes.py:183-195]().
- **Short Bodies (`ShortBody`)**: Handles premature connection closures when servers send fewer bytes than declared in `Content-Length` [src/exo/download/tests/test_download_failure_modes.py:197-203]().
- **Stalls (`Stall`)**: Tests stall timeouts (`stall_timeout`) when sockets hang mid-transfer [src/exo/download/tests/harness.py:77-78]().
- **Storage Errors (`NotEnoughSpaceError`)**: Validates graceful failure and status reporting when disk space is exhausted (`ENOSPC`) [src/exo/download/tests/test_download_failure_modes.py:131-133]().

**Sources:** [src/exo/download/tests/fake_hub.py:1-17](), [src/exo/download/tests/test_download_failure_modes.py:1-12](), [src/exo/download/tests/test_download_failure_modes.py:183-203]()

---

# Page: Shard Distribution and Download Coordination

# Shard Distribution and Download Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/lib/utils/download_activity.ts](dashboard/src/lib/utils/download_activity.ts)
- [dashboard/src/lib/utils/download_progress.ts](dashboard/src/lib/utils/download_progress.ts)
- [dashboard/src/routes/downloads/+page.svelte](dashboard/src/routes/downloads/+page.svelte)
- [dashboard/tests/download_activity.test.ts](dashboard/tests/download_activity.test.ts)
- [dashboard/tests/download_progress.test.ts](dashboard/tests/download_progress.test.ts)
- [dashboard/tests/download_total_review.test.ts](dashboard/tests/download_total_review.test.ts)
- [src/exo/download/coordinator.py](src/exo/download/coordinator.py)
- [src/exo/download/download_utils.py](src/exo/download/download_utils.py)
- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/tests/test_apply/test_apply_node_download.py](src/exo/shared/tests/test_apply/test_apply_node_download.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/tests/test_node_departure.py](src/exo/shared/tests/test_node_departure.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/shared/types/worker/downloads.py](src/exo/shared/types/worker/downloads.py)
- [src/exo/worker/tests/unittests/test_leaving_worker.py](src/exo/worker/tests/unittests/test_leaving_worker.py)

</details>



Shard distribution and download coordination manage the lifecycle of assigning model shards to cluster nodes, synchronizing file downloads, tracking progress across the distributed state store, and handling edge cases such as node departures, master changes, and offline execution.

---

## DownloadCoordinator State Machine and Lifecycle

The central orchestration unit for model downloads on a single node is the `DownloadCoordinator`, defined in `[src/exo/download/coordinator.py:92-106]()`. It maintains one state machine per model, operating across `idle`, `running`, `completed`, and `failed` phases as described in `[src/exo/download/coordinator.py:1-17]()`.

```mermaid
graph TD
    subgraph "DownloadCoordinator State Machine (src/exo/download/coordinator.py)"
      Idle["idle (_Model with status/running=None)"]
      Running["running (_Running active task)"]
      Completed["completed (DownloadCompleted status)"]
      Failed["failed (DownloadFailed status)"]

      Idle -- "StartDownload command / _start()" --> Running
      Running -- "download finishes successfully" --> Completed
      Running -- "CancelDownload / DeleteDownload / error" --> Idle
      Running -- "unrecoverable error" --> Failed
      Failed -- "StartDownload retry / _start()" --> Running
    end
```

**Diagram: DownloadCoordinator State Machine Implementation**

### Key Data Structures
- **`_Running`**: Tracks active download execution context, including `anyio.CancelScope`, completion `anyio.Event`, and synchronization locks `[src/exo/download/coordinator.py:68-80]()`.
- **`_Model`**: Represents a model's tracking record containing its `ShardMetadata`, current `DownloadProgress`, active `_Running` context, and a generation counter to prevent race conditions during rescans `[src/exo/download/coordinator.py:82-89]()`.
- **`DownloadCoordinator`**: Coordinates incoming `ForwarderDownloadCommand` items via `_command_processor` and monitors local storage via `_rescan_loop` `[src/exo/download/coordinator.py:92-114]()`.

Sources:
- [src/exo/download/coordinator.py:1-106]()

---

## Download Statuses and NodeDownloadProgress Events

Download states are strongly typed using a Pydantic-backed union type `DownloadProgress` in `[src/exo/shared/types/worker/downloads.py:47-49]()`. Every state transition produces progress telemetry that is wrapped into events and broadcasted to the cluster state machine.

### Download Progress Subtypes

| Status Class | Code Entity | Description |
| :--- | :--- | :--- |
| **Pending** | `DownloadPending` | Shard is registered, but download has not started or has zero downloaded bytes `[src/exo/shared/types/worker/downloads.py:29-32]()`. |
| **Ongoing** | `DownloadOngoing` | Active transfer session providing `DownloadProgressData` (speed, ETA, total/downloaded bytes) `[src/exo/shared/types/worker/downloads.py:43-45]()`. |
| **Completed** | `DownloadCompleted` | All files verified on disk; contains `model_directory` and read-only flags `[src/exo/shared/types/worker/downloads.py:34-37]()`. |
| **Failed** | `DownloadFailed` | Terminal or retryable failure containing an `error_message` string `[src/exo/shared/types/worker/downloads.py:39-41]()`. |

When progress occurs, the coordinator emits `NodeDownloadProgress` events (`[src/exo/shared/types/events.py:160-162]()`), which are folded into the global `State` object under `State.downloads` (`[src/exo/shared/types/state.py:49]()`) via `event_apply` in `[src/exo/shared/apply.py:162-163]()`.

```mermaid
graph TD
    subgraph "Event Flow Space"
      DC["DownloadCoordinator (src/exo/download/coordinator.py)"] -->|emits event| NDP["NodeDownloadProgress (src/exo/shared/types/events.py)"]
      NDP -->|processed by| EA["event_apply() (src/exo/shared/apply.py)"]
      EA -->|updates mapping| State["State.downloads (src/exo/shared/types/state.py)"]
    end
```

**Diagram: Download Progress Event Pipeline**

Sources:
- [src/exo/shared/types/worker/downloads.py:23-49]()
- [src/exo/shared/types/events.py:160-162]()
- [src/exo/shared/apply.py:162-163]()
- [src/exo/shared/types/state.py:47-51]()

---

## Coordination Protocols: Master Changes, Departures, and Cleanup

The `DownloadCoordinator` implements resilient coordination mechanisms for cluster topology changes, node teardowns, and storage validation.

### Rescan Loop and Offline Mode
- **Rescan Loop (`_rescan_loop`)**: Periodically inspects local storage directories (`EXO_DEFAULT_MODELS_DIR`, `EXO_MODELS_READ_ONLY_DIRS`) to reconcile disk reality with in-memory state (`[src/exo/download/coordinator.py:114]()`).
- **Offline Mode (`offline: bool`)**: When `offline=True` is passed to `DownloadCoordinator`, external Hub communication is disabled (`[src/exo/download/coordinator.py:97]()`), forcing the node to rely entirely on local pre-cached assets.

### Master Changes and Departures
- **Re-announcement (`reannounce`)**: When a master changes or joins a new cluster view, `reannounce()` iterates over all tracked models and re-sends their statuses (`[src/exo/download/coordinator.py:130-135]()`).
- **Departure Teardown (`stop_reporting`)**: When a node prepares to leave the cluster, `stop_reporting()` sets `self._reporting = False` (`[src/exo/download/coordinator.py:126-128]()`). This ensures that download statuses applied after departure do not accidentally re-insert the departed node into the cluster's active state (`[src/exo/shared/tests/test_node_departure.py:198-200]()`).

Sources:
- [src/exo/download/coordinator.py:92-135]()
- [src/exo/shared/tests/test_node_departure.py:198-200]()

---

## Dashboard and Client-Side Progress Utilities

The Svelte-based dashboard provides cluster-wide visualization of model downloads using dedicated client-side utilities defined in `[dashboard/src/lib/utils/download_progress.ts:51-110]()`.

- **`totalDownload()`**: Aggregates per-node download progress into a unified `DownloadTotal` metric. It handles finished devices, missing nodes, and add-on repositories (such as vision weights) without letting the overall percentage drop retroactively (`[dashboard/src/lib/utils/download_progress.ts:51-110]()`).
- **Test Suite Verification**: Aggregation logic and edge cases (e.g., slow nodes, stall recovery, ETA calculations) are rigorously tested in `[dashboard/tests/download_progress.test.ts:1-155]()`.

```mermaid
graph TD
    subgraph "Dashboard Client Space"
      ND["NodeDownload[] (dashboard/src/lib/utils/download_progress.ts)"] -->|passed to| TD["totalDownload() (dashboard/src/lib/utils/download_progress.ts)"]
      TD -->|computes aggregate| DT["DownloadTotal (percentage, speed, etaMs)"]
      DT -->|rendered by| Page["downloads/+page.svelte (dashboard/src/routes/downloads/+page.svelte)"]
    end
```

**Diagram: Dashboard Progress Aggregation Architecture**

Sources:
- [dashboard/src/lib/utils/download_progress.ts:1-110]()
- [dashboard/tests/download_progress.test.ts:1-155]()
- [dashboard/src/routes/downloads/+page.svelte:1-85]()

---

# Page: Benchmarking and Observability

# Benchmarking and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/METHODOLOGY.md](bench/METHODOLOGY.md)
- [bench/eval_tool_calls.py](bench/eval_tool_calls.py)
- [bench/exo_bench.py](bench/exo_bench.py)
- [bench/exo_eval.py](bench/exo_eval.py)
- [src/exo/utils/power_sampler.py](src/exo/utils/power_sampler.py)
- [src/exo/utils/tests/test_power_sampler.py](src/exo/utils/tests/test_power_sampler.py)

</details>



## Overview and Scope

Performance measurement, logging, and observability in `exo` provide the tooling required to evaluate throughput, resource consumption, debugging fidelity, and tracing across distributed cluster nodes. The observability stack combines the automated benchmarking suite (`bench/`), system-level power and metric samplers (`src/exo/utils/power_sampler.py`), structured logging configurations (`src/exo/shared/logging.py`), and distributed tracing views (`src/exo/shared/tracing.py`).

This page serves as a high-level parent overview of these capabilities. For deeper technical details, consult the child pages:
- For benchmark CLI usage, configuration manifests, and evaluation harnesses, see [exo_bench Benchmarking Tool](#9.1).
- For throughput formulas, `GenerationStats`, warmup logic, and telemetry collection, see [Performance Metrics](#9.2).
- For log rotation, Rust log bridging, and tracing dashboards, see [Logging and Tracing](#9.3).

Sources: [bench/exo_bench.py:1-24](), [src/exo/utils/power_sampler.py:14-40](), [bench/METHODOLOGY.md:1-15]()

---

## Benchmarking Suite and Methodologies

The `bench/` directory contains tools for throughput measurement, tool-calling validation (`bench/exo_bench.py`), and quality evaluation (`bench/exo_eval.py`). Benchmarks interact with specialized FastAPI endpoints like `/bench/chat/completions` which bypass KV prefix caching by default and suppress end-of-sequence tokens to guarantee deterministic generation lengths for fair TPS comparisons [bench/METHODOLOGY.md:27-35]().

The following diagram bridges natural language benchmarking concepts to their underlying code implementations:

### Benchmarking Architecture Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_BENCH[""ExoBench CLI Suite""]
        NL_POWER[""Cluster Power Profiling""]
        NL_EVAL[""Quality and Tool Eval""]
    end

    subgraph "CodeEntitySpace"
        EB[""exo_bench.py<br/>(bench/exo_bench.py)""]
        PS[""PowerSampler<br/>(src/exo/utils/power_sampler.py)""]
        EE[""exo_eval.py<br/>(bench/exo_eval.py)""]
        HC[""ExoClient<br/>(exo_tools.client)""]
        BG[""ExoBatchGenerator<br/>(src/exo/worker/engines/mlx/generator/batch_generate.py)""]
    end

    NL_BENCH --> EB
    EB --> HC
    HC --> BG
    NL_POWER --> PS
    NL_EVAL --> EE
    EE --> HC
```
Sources: [bench/exo_bench.py:1-24](), [src/exo/utils/power_sampler.py:14-40](), [bench/exo_eval.py:1-20]()

For full details on command-line options, scenarios (`bench/scenarios.toml`), and configuration files (`bench/single-m3-ultra.toml`), see [exo_bench Benchmarking Tool](#9.1).

Sources: [bench/exo_bench.py:1-24](), [bench/METHODOLOGY.md:1-35]()

---

## Performance Metrics and Profiling

`exo` tracks granular performance statistics during inference execution, encapsulated within `GenerationStats` [src/exo/api/types.py:1-25]() and system profiling profiles [src/exo/shared/types/profiling.py:1-15](). Key metrics include prompt throughput (`prompt_tps`), generation throughput (`generation_tps`), Time to First Token (TTFT), and peak device memory utilization [bench/METHODOLOGY.md:39-64]().

The `PowerSampler` utility samples node-level performance profiles [src/exo/utils/power_sampler.py:14-40]() and uses trapezoidal integration over time-stamped samples to compute precise energy consumption in Joules separated into prefill and generation phases [src/exo/utils/power_sampler.py:143-161]().

For detailed metric definitions, warmup logic, and telemetry gathering, see [Performance Metrics](#9.2).

Sources: [bench/METHODOLOGY.md:39-64](), [src/exo/utils/power_sampler.py:14-40](), [src/exo/utils/power_sampler.py:143-161]()

---

## Logging, Tracing, and Observability Infrastructure

Observability across distributed runner processes and network swarms is unified through structured logging (`src/exo/shared/logging.py`) and tracing (`src/exo/shared/tracing.py`). `exo` bridges Rust networking and worker logs into standardized outputs, manages log rotation and console verbosity levels, and exposes tracing views via the Svelte dashboard web interface.

The observability flow links runtime diagnostics to tracing collectors:

### Observability and Tracing Flow
```mermaid
sequenceDiagram
    participant Worker as "Worker<br/>(src/exo/worker/worker.py)"
    participant Runner as "Runner Process<br/>(RunnerSupervisor)"
    participant Log as "Logging Setup<br/>(src/exo/shared/logging.py)"
    participant Trace as "Tracing<br/>(src/exo/shared/tracing.py)"
    participant Dash as "Dashboard Traces View<br/>(dashboard/src/routes/traces)"

    Worker->>Runner: Spawn execution & pipe stdout/stderr
    Runner->>Log: Emit structured logs & Rust bridge logs
    Log->>Dash: Stream rotation / console output
    Worker->>Trace: Record spans & request metrics
    Trace->>Dash: Render dashboard trace visualization
```
Sources: [src/exo/shared/logging.py:1-30](), [src/exo/shared/tracing.py:1-25]()

For information on log rotation, Rust log bridging, runner stdout/stderr capture, and tracing view dashboards, see [Logging and Tracing](#9.3).

Sources: [src/exo/shared/logging.py:1-30](), [src/exo/shared/tracing.py:1-25]()

---

# Page: exo_bench Benchmarking Tool

# exo_bench Benchmarking Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/METHODOLOGY.md](bench/METHODOLOGY.md)
- [bench/bench.toml](bench/bench.toml)
- [bench/eval_tool_calls.py](bench/eval_tool_calls.py)
- [bench/exo_bench.py](bench/exo_bench.py)
- [bench/exo_eval.py](bench/exo_eval.py)
- [bench/pyproject.toml](bench/pyproject.toml)
- [bench/single-m3-ultra.toml](bench/single-m3-ultra.toml)
- [src/exo/shared/tests/test_builtin_model_cards.py](src/exo/shared/tests/test_builtin_model_cards.py)
- [src/exo/utils/power_sampler.py](src/exo/utils/power_sampler.py)
- [src/exo/utils/tests/test_power_sampler.py](src/exo/utils/tests/test_power_sampler.py)
- [src/exo/worker/tests/unittests/test_mlx/test_prefix_cache_architectures.py](src/exo/worker/tests/unittests/test_mlx/test_prefix_cache_architectures.py)

</details>



The `exo_bench.py` tool is a technical utility for measuring distributed inference performance, resource consumption, and model behavior (including tool calling) on exo clusters [bench/exo_bench.py:3-16](). It enables precise performance characterization across different hardware topologies, sharding strategies, and communication backends.

## Overview

The benchmarking suite consists of several primary components:
1.  **`exo_bench.py`**: The main driver for throughput and latency benchmarking [bench/exo_bench.py:3-16]().
2.  **`harness.py`**: A shared test harness providing the `ExoClient` and instance lifecycle management utilities [bench/harness.py:33-46]().
3.  **`eval_tool_calls.py`**: A specialized evaluator for OpenAI-compatible tool-calling capabilities [bench/eval_tool_calls.py:3-31](), driven by scenario definitions in `bench/scenarios.toml`.
4.  **`exo_eval.py`**: Quality evaluation matching Artificial Analysis methodology (GPQA, MMLU Pro, HumanEval) [bench/exo_eval.py:3-26]().
5.  **`METHODOLOGY.md`**: Technical documentation detailing prompt construction, benchmarking endpoint semantics (`/bench/chat/completions`), timing calculations, concurrency handling, prefix caching, and warmup rules [bench/METHODOLOGY.md:1-127]().

Sources: [bench/exo_bench.py:3-16](), [bench/harness.py:33-46](), [bench/eval_tool_calls.py:3-31](), [bench/exo_eval.py:3-26](), [bench/METHODOLOGY.md:1-127]()

## Command Line Interface and Configuration

### Usage Patterns
The tool supports direct performance testing, scenario-based evaluation, and configuration-driven batch runs via TOML manifests:

```bash
# Performance benchmark for a specific model
uv run python bench/exo_bench.py --model <model-id> --pp 128,512 --tg 128 --repeat 3

# Tool-calling evaluation
uv run python bench/eval_tool_calls.py --model <model-id> --scenarios weather_simple

# Quality evaluation matching Artificial Analysis
uv run python bench/exo_eval.py --model <model-id> --tasks gpqa_diamond
```

### Manifests and Config Files (`bench.toml`, `single-m3-ultra.toml`, `scenarios.toml`)
*   **`bench.toml`**: Canary benchmark manifest that includes suite configuration files such as `single-m3-ultra.toml` [bench/bench.toml:1-5]().
*   **`single-m3-ultra.toml`**: Defines hardware constraints (e.g., `Hosts(=1)`, `GpuCores(=80)`), default prompt sizes (`pp = [512, 2048, 8192, 16384]`), generation limits (`tg = 128`), and benchmark entries with memory requirements ranging from 96GiB to 512GiB [bench/single-m3-ultra.toml:1-189]().
*   **`scenarios.toml`**: Defines functional scenarios for `eval_tool_calls.py`, including tool schemas, expected function calls, required argument keys, and multi-turn message sequences [bench/eval_tool_calls.py:31-118]().

Sources: [bench/bench.toml:1-5](), [bench/single-m3-ultra.toml:1-189](), [bench/eval_tool_calls.py:31-118]()

## Tool Architecture and Data Flow

The benchmark tool interacts with the exo cluster via a specialized `ExoClient` that communicates with the FastAPI-based API.

### Logic to Code Mapping
The following diagram bridges the benchmarking logic to the specific code entities involved in the execution flow.

```mermaid
graph TD
    subgraph "Benchmarking Client (Code Space)"
        EB["exo_bench.py"]
        EC["ExoClient Class"]
        H["harness.py"]
        SM["SystemMetricsSampler"]
        PS["PowerSampler Class"]
    end

    subgraph "Exo Cluster API (System Space)"
        API_M["/models (GET)"]
        API_P["/instance/previews (GET)"]
        API_I["/instance (POST/DELETE)"]
        API_B["/bench/chat/completions (POST)"]
        API_S["/state (GET)"]
    end

    EB -->|1. Resolve Model| EC
    EC -->|Request| API_M
    EB -->|2. Get Placements| EC
    EC -->|Request| API_P
    EB -->|3. Create Instance| EC
    EC -->|Request| API_I
    EB -->|4. Run Inference| EC
    EC -->|Request| API_B
    EB -->|5. Monitor Metrics| SM
    SM -->|Poll| API_S
    EB -->|6. Sample Power| PS
```
Sources: [bench/exo_bench.py:180-190](), [bench/harness.py:33-46](), [src/exo/utils/power_sampler.py:14-41]()

### Component Details
*   **`ExoClient`**: Wraps `httpx` to provide access to cluster state and inference endpoints [bench/harness.py:33-46]().
*   **`SystemMetricsSampler`**: Polls nodes at 1 Hz to collect GPU utilization, temperature, and system power draw (W) [bench/exo_bench.py:180-210]().
*   **`PowerSampler`**: Implements trapezoidal integration over node profiling records to compute total energy consumption (Joules) and prefill/generation energy splits [src/exo/utils/power_sampler.py:14-140]().

Sources: [bench/harness.py:33-46](), [bench/exo_bench.py:180-210](), [src/exo/utils/power_sampler.py:14-140]()

## Performance Metrics and Methodology

According to `METHODOLOGY.md`, benchmarks target the `/bench/chat/completions` endpoint where the KV prefix cache is disabled by default (unless `--use-prefix-cache` is specified), end-of-sequence (EOS) tokens are suppressed to enforce fixed-length generation, and output post-processing is omitted [bench/METHODOLOGY.md:27-35]().

| Metric | Calculation / Definition | Implementation Detail |
|--------|--------------------------|-----------------------|
| **Prefill TPS** | `num_prompt_tokens / prefill_wall_seconds` | Measured server-side per task [bench/METHODOLOGY.md:44-45](). |
| **Generation TPS** | `(completion_tokens - 1) / gen_span` | Excludes the first token to measure inter-token throughput [bench/METHODOLOGY.md:57-61](). |
| **Energy (J)** | $\int \text{sys\_power}(t) dt$ | Uses `trapezoidal_energy` and `trapezoidal_energy_range` for sub-window integration [src/exo/utils/power_sampler.py:143-168](). |
| **Batch Wall Time** | `max(elapsed_s)` | Maximum duration across concurrent threads using a thread barrier [bench/METHODOLOGY.md:73-85](). |

Sources: [bench/METHODOLOGY.md:27-126](), [src/exo/utils/power_sampler.py:143-168]()

## Scenario-Based Evaluation and Tool Calling

The `eval_tool_calls.py` tool uses `bench/scenarios.toml` to validate multi-turn tool interactions, argument JSON schemas, and structured outputs [bench/eval_tool_calls.py:3-118]().

### Evaluation Flow
```mermaid
sequenceDiagram
    participant E as eval_tool_calls.py
    participant S as scenarios.toml
    participant C as Exo Cluster
    
    E->>S: load_scenarios()
    Note over E: Parse Scenario dataclass
    E->>C: POST /v1/chat/completions
    C-->>E: ParsedResponse (finish_reason, tool_call)
    E->>E: validate_args() / validate_nested_args()
    Note over E: Check required_arg_keys
    alt Multi-turn
        E->>C: Follow-up with tool_result
        C-->>E: Final natural language response
    end
```
Sources: [bench/eval_tool_calls.py:48-118](), [bench/eval_tool_calls.py:143-183](), [bench/eval_tool_calls.py:203-225]()

## Power Sampling Implementation

The `PowerSampler` class in `src/exo/utils/power_sampler.py` coordinates background power sampling across cluster nodes, enabling precise energy accounting during prefill and generation phases [src/exo/utils/power_sampler.py:14-41]().

```mermaid
graph TD
    PS["PowerSampler.run()"] -->|Every interval_s| TS["_take_sample()"]
    TS -->|Calls callback| GNS["get_node_system()"]
    GNS -->|Returns map| SPP["SystemPerformanceProfile"]
    PS -->|mark_prefill_done()| ANCHOR["Anchor Prefill Split"]
    PS -->|result()| TE["trapezoidal_energy() / trapezoidal_energy_range()"]
    TE -->|Returns| PU["PowerUsage Statistics"]
```
Sources: [src/exo/utils/power_sampler.py:14-140](), [src/exo/utils/tests/test_power_sampler.py:36-76]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/METHODOLOGY.md](bench/METHODOLOGY.md)
- [bench/eval_tool_calls.py](bench/eval_tool_calls.py)
- [bench/exo_bench.py](bench/exo_bench.py)
- [bench/exo_eval.py](bench/exo_eval.py)
- [src/exo/master/tests/test_placement_node_shares.py](src/exo/master/tests/test_placement_node_shares.py)
- [src/exo/shared/types/profiling.py](src/exo/shared/types/profiling.py)
- [src/exo/utils/info_gatherer/info_gatherer.py](src/exo/utils/info_gatherer/info_gatherer.py)
- [src/exo/utils/info_gatherer/macmon.py](src/exo/utils/info_gatherer/macmon.py)
- [src/exo/utils/info_gatherer/system_info.py](src/exo/utils/info_gatherer/system_info.py)
- [src/exo/utils/info_gatherer/tests/test_gpu_working_set.py](src/exo/utils/info_gatherer/tests/test_gpu_working_set.py)
- [src/exo/utils/power_sampler.py](src/exo/utils/power_sampler.py)
- [src/exo/utils/tests/test_power_sampler.py](src/exo/utils/tests/test_power_sampler.py)

</details>



## Purpose and Scope

This page defines and explains the performance metrics used to measure exo's inference throughput, latency, and resource utilization. These metrics are collected during benchmarking runs and inference tasks to quantify model performance across different placement configurations and distributed backends. It also covers profiling data structures, prefill progress monitoring, warmup mechanisms, and the telemetry gathered by `InfoGatherer` and `PowerSampler`.

For information about running benchmarks, see [exo_bench Benchmarking Tool](9.1). For details about the API endpoints returning these metrics, see [API Endpoints Reference](7.2).

Sources: [bench/METHODOLOGY.md:1-7](), [src/exo/utils/info_gatherer/info_gatherer.py:1-35]()

---

## Core Performance Metrics

exo tracks several primary metrics for evaluating inference performance, encapsulated in `GenerationStats` and `ImageGenerationStats`.

| Metric | Type | Description | File Reference |
|--------|------|-------------|----------------|
| `prompt_tps` | `float` | Prompt processing throughput (tokens/second) | `[src/exo/api/types/api.py]()` |
| `generation_tps` | `float` | Token generation throughput (tokens/second) | `[src/exo/api/types/api.py]()` |
| `prompt_tokens` | `int` | Number of tokens in the input prompt | `[src/exo/api/types/api.py]()` |
| `generation_tokens` | `int` | Number of tokens generated in response | `[src/exo/api/types/api.py]()` |
| `peak_memory_usage` | `Memory` | Peak memory consumption during inference | `[src/exo/api/types/api.py]()` |
| `prefix_cache_hit` | `Literal` | Indicates if KV cache was reused (`none`, `partial`, `exact`) | `[src/exo/api/types/api.py]()` |

Sources: [bench/METHODOLOGY.md:39-65]()

### Prompt Tokens Per Second (`prompt_tps`)
The throughput rate at which the model processes the input prompt during the prefill/encoding phase. Prefill timing is measured around the prefill phase [bench/METHODOLOGY.md:39-45](). When prefix caching is enabled, `prompt_tps` reflects the throughput of the uncached portion of the prompt [bench/METHODOLOGY.md:103-105]().

Sources: [bench/METHODOLOGY.md:39-45](), [bench/METHODOLOGY.md:103-105]()

### Generation Tokens Per Second (`generation_tps`)
The throughput rate at which the model generates new tokens during autoregressive decoding. The generation span (`gen_span`) is calculated from the timestamp of the first generated token to the last token, excluding the first token from the numerator to measure inter-token throughput accurately [bench/METHODOLOGY.md:47-63]().

Sources: [bench/METHODOLOGY.md:47-63]()

### Time To First Token (TTFT)
The latency from the start of processing until the first generated token is emitted. In benchmarking tools, this accounts for the end-to-end HTTP round-trip including network latency and server prefill [bench/METHODOLOGY.md:69-71]().

Sources: [bench/METHODOLOGY.md:69-71]()

### Peak Memory Usage (`peak_memory_usage`)
The maximum memory consumption observed during inference execution, tracked using the `Memory` type and formatted via utilities like `format_peak_memory` [bench/exo_bench.py:169-175]().

Sources: [bench/exo_bench.py:169-175](), [src/exo/shared/types/profiling.py:13-22]()

---

## Metric Data Structures and Profiling Types

Performance and profiling data structures are defined across `src/exo/api/types/api.py` and `src/exo/shared/types/profiling.py`.

### GenerationStats and ImageGenerationStats
```python
# Defined in src/exo/api/types/api.py
class GenerationStats(BaseModel):
    prompt_tps: float
    generation_tps: float
    prompt_tokens: int
    generation_tokens: int
    peak_memory_usage: Memory
    prefix_cache_hit: Literal["none", "partial", "exact"] = "none"

class ImageGenerationStats(BaseModel):
    seconds_per_step: float
    total_generation_time: float
    num_inference_steps: int
    peak_memory_usage: Memory
```
Sources: [src/exo/api/types/api.py:163-183]()

### SystemPerformanceProfile and MemoryUsage
System performance profiling relies on `SystemPerformanceProfile` and `MemoryUsage` to capture GPU usage, temperatures, system power draw, and core activities [src/exo/shared/types/profiling.py:13-81]().

```python
class SystemPerformanceProfile(FrozenModel):
    gpu_usage: float = 0.0
    temp: float = 0.0
    sys_power: float = 0.0
    pcpu_usage: float = 0.0
    ecpu_usage: float = 0.0

class MemoryUsage(FrozenModel):
    ram_total: Memory
    ram_available: Memory
    swap_total: Memory
    swap_available: Memory
    gpu_working_set: Memory | None = None
```
Sources: [src/exo/shared/types/profiling.py:13-81]()

---

## Metric Collection Architecture and Telemetry

The telemetry pipeline aggregates system resource usage, power metrics, and runtime execution statistics through classes like `PowerSampler` [src/exo/utils/power_sampler.py:14-55]() and `MacmonMetrics` [src/exo/utils/info_gatherer/macmon.py:47-70]().

### Diagram: Telemetry and Metric Flow
```mermaid
sequenceDiagram
    participant Bench as "exo_bench.py"
    participant API as "src/exo/api/main.py"
    participant Sampler as "PowerSampler"
    participant Gatherer as "InfoGatherer"
    participant Macmon as "MacmonMetrics"

    Bench->>API: "POST /bench/chat/completions"
    API->>Sampler: "run()"
    loop Every Interval (1s)
        Sampler->>Gatherer: "get_node_system()"
        Gatherer->>Macmon: "from_raw_json()"
        Macmon-->>Sampler: "SystemPerformanceProfile"
    end
    API->>Sampler: "mark_prefill_done()"
    Note over Sampler: "Split prefill & generation energy"
    Sampler-->>API: "PowerUsage"
    API-->>Bench: "Response with GenerationStats & PowerUsage"
```
Sources: [src/exo/utils/power_sampler.py:14-60](), [src/exo/utils/info_gatherer/macmon.py:47-74]()

### PowerSampler Integration
`PowerSampler` runs as a background task polling node performance profiles at a regular interval (default 1s) [src/exo/utils/power_sampler.py:14-41](). It uses the trapezoidal rule to integrate power over time (`trapezoidal_energy` and `trapezoidal_energy_range`) for precise phase-split energy calculations across prefill and generation [src/exo/utils/power_sampler.py:143-183]().

Sources: [src/exo/utils/power_sampler.py:14-183]()

### InfoGatherer Telemetry
Static and dynamic telemetry are gathered via `StaticNodeInformation` [src/exo/utils/info_gatherer/info_gatherer.py:183-199]() and `MacmonMetrics` [src/exo/utils/info_gatherer/macmon.py:47-70](). `StaticNodeInformation` captures immutable characteristics (model, chip, OS version, and build version) once at startup, while `MacmonMetrics` parses live hardware stats including temperatures, memory usage, CPU/GPU frequencies, and power draw [src/exo/utils/info_gatherer/macmon.py:26-46]().

Sources: [src/exo/utils/info_gatherer/info_gatherer.py:183-199](), [src/exo/utils/info_gatherer/macmon.py:26-46]()

---

## Prefill Progress Monitoring

For long prompts, exo provides real-time monitoring of prefill progress via `PrefillProgressChunk` [src/exo/shared/types/chunks.py:97](). 

1. **Batching:** `ExoBatchGenerator` divides large prompts using a `prefill_step_size` (default 4096) [src/exo/worker/engines/mlx/generator/batch_generate.py:108]().
2. **Callbacks:** The generator invocation accepts progress callbacks to report tokens processed incrementally [src/exo/worker/engines/mlx/generator/batch_generate.py:125]().
3. **Chunking:** Progress chunks containing `processed_tokens` and `total_tokens` are streamed to clients monitoring long-context execution [src/exo/shared/types/chunks.py:97]().

Sources: [src/exo/worker/engines/mlx/generator/batch_generate.py:104-128](), [src/exo/shared/types/chunks.py:97]()

---

## Warmup Inference Purpose

Before executing performance benchmarking or production traffic, warmup requests (`--warmup N` in `exo_bench`) are dispatched to ensure critical initializers have run [bench/METHODOLOGY.md:113-115]().

- **Shader Compilation:** MLX and Metal compile kernels and pipeline states on the first execution; warmup runs absorb this latency so it does not skew measured TPS or TTFT.
- **Model Weight Caching:** Warmup ensures model weights are resident in memory and device working sets are fully initialized.
- **Discarded Output:** Warmup responses are intentionally discarded and excluded from metrics reporting [bench/METHODOLOGY.md:113-115]().

Sources: [bench/METHODOLOGY.md:113-115]()

---

# Page: Logging and Tracing

# Logging and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/routes/traces/+page.svelte](dashboard/src/routes/traces/+page.svelte)
- [dashboard/src/routes/traces/[taskId]/+page.svelte](dashboard/src/routes/traces/[taskId]/+page.svelte)
- [rust/exo_rs/Cargo.toml](rust/exo_rs/Cargo.toml)
- [rust/exo_rs/src/lib.rs](rust/exo_rs/src/lib.rs)
- [rust/exo_rs/tests/test_python.py](rust/exo_rs/tests/test_python.py)
- [src/exo/shared/logging.py](src/exo/shared/logging.py)
- [src/exo/shared/tests/test_console_verbosity.py](src/exo/shared/tests/test_console_verbosity.py)
- [src/exo/shared/tests/test_log_rotation.py](src/exo/shared/tests/test_log_rotation.py)
- [src/exo/shared/tracing.py](src/exo/shared/tracing.py)
- [src/exo/utils/banner.py](src/exo/utils/banner.py)
- [src/exo/utils/tests/test_banner.py](src/exo/utils/tests/test_banner.py)

</details>



## Purpose and Scope
This page details the logging, log rotation, console verbosity configuration, Rust-to-Python log bridging, runner output capture, execution tracing systems, dashboard trace views, and startup banner initialization used across the `exo` distributed inference cluster.

---

## 1. Logging Infrastructure and Setup (`src/exo/shared/logging.py`)
Process-wide logging in Python is centralized through `loguru` and unified with Python's standard library logging and Hypercorn web server logs via custom interception handlers defined in `src/exo/shared/logging.py`.

The `_InterceptHandler` subclass of `logging.Handler` catches standard library log records, maps their levels to `loguru` levels, and routes them through `logger.opt(depth=3)` [src/exo/shared/logging.py:56-64](). Similarly, `InterceptLogger` overrides Hypercorn's error logger to utilize `_InterceptHandler` [src/exo/shared/logging.py:49-54]().

Log rotation is managed by `_rotate_at_start_and_by_size`, which forces rotation upon process start and whenever the active log file passes `_MAX_LOG_BYTES` (50 MB) [src/exo/shared/logging.py:16-19, 37-46](). Rotated files are compressed using Zstandard (`_zstd_compress`), retaining up to `_MAX_LOG_ARCHIVES` (5) historical archives [src/exo/shared/logging.py:16, 22-29, 118-120]().

```mermaid
graph TD
    StdLib["Standard Library logging"] --> Intercept["_InterceptHandler src/exo/shared/logging.py:56"]
    Hypercorn["Hypercorn Server logs"] --> InterceptLogger["InterceptLogger src/exo/shared/logging.py:49"]
    InterceptLogger --> Intercept
    Intercept --> Loguru["loguru logger"]
    Loguru --> Console["Console output sys.__stderr__"]
    Loguru --> Disk["Log File with Rotation src/exo/shared/logging.py:112"]
    Rust["Rust exo_rs panics"] --> DiskFile["exo_rs.write_panics_to src/exo/shared/logging.py:111"]

    subcode["Code Entity Space: src/exo/shared/logging.py"]
    style subcode fill:none,stroke:none
```
*Title: Log Interception and Routing Architecture*

Sources: `src/exo/shared/logging.py`

---

## 2. Console Verbosity and Formatting
Console log verbosity is determined by the `console_log_level` function, mapping integer CLI verbosity flags (`-q`, default, `-v`, `-vv`) to log thresholds [src/exo/shared/logging.py:66-77]():
- `verbosity < 0` (`-q` / `--quiet`): `"WARNING"` [src/exo/shared/logging.py:72-73]()
- `verbosity == 0` (default): `"INFO"` [src/exo/shared/logging.py:74-75]()
- `verbosity > 0` (`-v` or higher): `"DEBUG"` [src/exo/shared/logging.py:76]()

At `verbosity <= 0`, console formatting suppresses source module/line metadata to keep standard error clean, printing timestamps, severity levels, and messages [src/exo/shared/logging.py:92-99](). For verbose execution (`verbosity > 0`), log lines include exact file, function, and line numbers [src/exo/shared/logging.py:100-107]().

Sources: `src/exo/shared/logging.py`, `src/exo/shared/tests/test_console_verbosity.py`

---

## 3. Rust Log Bridging and Crash Handling
Rust extensions compiled in `exo_rs` integrate with Python logging and panic handlers. During `logger_setup`, `exo_rs.write_panics_to(str(log_file))` ensures that fatal Rust panics write directly to the log file before the process terminates abruptly [src/exo/shared/logging.py:108-111](). 

During shutdown, `logger_cleanup` flushes Rust logs queued for Python (`exo_rs.flush_logs()`) and flushes `loguru`'s sink completion queues (`logger.complete()`) to prevent truncated logs [src/exo/shared/logging.py:124-129]().

Sources: `src/exo/shared/logging.py`, `rust/exo_rs/src/lib.rs`

---

## 4. Execution Tracing (`src/exo/shared/tracing.py`)
Fine-grained performance profiling and span tracing are implemented in `src/exo/shared/tracing.py`. Tracing is guarded by the `EXO_TRACING_ENABLED` constant [src/exo/shared/constants.py:13]().

```mermaid
graph TD
    Context["ContextVar _current_category src/exo/shared/tracing.py:17"] -->|Inherits Parent| TraceCM["trace() Context Manager src/exo/shared/tracing.py:80"]
    TraceCM -->|Start perf_counter| YieldBlock["Code Block Execution"]
    YieldBlock -->|End perf_counter| RecordSpan["_record_span src/exo/shared/tracing.py:65"]
    RecordSpan --> Buffer["_trace_buffer src/exo/shared/tracing.py:62"]
    Buffer --> Export["export_trace Chrome Format src/exo/shared/tracing.py:130"]

    subcode["Code Entity Space: src/exo/shared/tracing.py"]
    style subcode fill:none,stroke:none
```
*Title: Execution Tracing and Span Recording Data Flow*

The `trace` context manager records operation durations using `time.perf_counter()` and associates them with ranks and hierarchical categories (e.g., `"sync/compute"`) via a `ContextVar` (`_current_category`) [src/exo/shared/tracing.py:8-17, 80-120](). Traces can be exported to Chrome trace JSON format via `export_trace` or loaded and analyzed using `compute_stats` [src/exo/shared/tracing.py:130-222]().

Sources: `src/exo/shared/tracing.py`

---

## 5. Dashboard Traces Views
The Svelte frontend provides dedicated views for inspecting execution traces under `dashboard/src/routes/traces/+page.svelte` and `dashboard/src/routes/traces/[taskId]/+page.svelte` [dashboard/src/routes/traces/+page.svelte:1](), [dashboard/src/routes/traces/[taskId]/+page.svelte:1]().

Users can inspect trace category statistics, download raw JSON trace payloads, delete stored traces, or visualize them directly in the Perfetto UI (`https://ui.perfetto.dev`) via `postMessage` protocol integration [dashboard/src/routes/traces/+page.svelte:87-126](), [dashboard/src/routes/traces/[taskId]/+page.svelte:89-130]().

Sources: `dashboard/src/routes/traces/+page.svelte`, `dashboard/src/routes/traces/[taskId]/+page.svelte`

---

## 6. Startup Banner and First-Run Management (`src/exo/utils/banner.py`)
Upon starting the API server, `print_startup_banner` prints an ASCII art banner and dashboard connection URL to standard error [src/exo/utils/banner.py:42-72]().

First-run detection checks for the existence of `_FIRST_RUN_MARKER` (`EXO_CONFIG_HOME / ".dashboard_opened"`) [src/exo/utils/banner.py:7, 11-15](). If it is the first run and a graphical display is available (`_has_local_display`), a background daemon thread (`open-dashboard`) spawns `webbrowser.open(dashboard_url)` without blocking the main event loop [src/exo/utils/banner.py:23-84]().

Sources: `src/exo/utils/banner.py`, `src/exo/utils/tests/test_banner.py`

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/darwin-build-fixes.patch](nix/darwin-build-fixes.patch)
- [pyproject.toml](pyproject.toml)
- [python/parts.nix](python/parts.nix)
- [rust/parts.nix](rust/parts.nix)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a high-level overview of development workflows, the polyglot build system, continuous integration pipelines, testing infrastructure, and contribution guidelines for the `exo` codebase. `exo` spans Python, Rust, Svelte, and Swift, coordinating multiple build tools, dependency managers, and test suites across platforms.

For detailed information, refer to the child pages:
- [Development Environment Setup](#10.1) — Nix flake configuration (`flake.nix`), `devShell`, `uv2nix`, `crane`/`maturin` for `exo_rs`, `treefmt`, and multi-platform support.
- [Build System and Release Process](#10.2) — GitHub Actions CI pipelines (`pipeline.yml`, `build-app.yml`), PyInstaller bundling, macOS Xcode builds, signing/notarization, and DMG packaging.
- [Testing Infrastructure](#10.3) — Unit tests across `src/exo/*/tests/`, integration frameworks, dashboard Vitest suites, and Swift tests.
- [Cluster Testkit and Network Simulation](#10.3.1) — Multi-node cluster orchestration in `src/exo/testkit/` (`cluster.py`, `netsim.py`, `node.py`) and nightly cluster CI.
- [Contributing Guidelines](#10.4) — AI-assistant developer guidelines (`AGENTS.md`, `CLAUDE.md`, `RULES.md`), code style (Ruff, Basedpyright, `swift-format`), and issue/PR templates.

Sources: [flake.nix:1-66](), [.github/workflows/pipeline.yml:1-27](), [pyproject.toml:36-46]()

## Multi-Language Codebase and Build Architecture

`exo` is implemented across four distinct languages, managed via a unified Nix flake development environment and local `justfile` orchestrations.

| Language | Core Components / Paths | Purpose |
|----------|------------------------|---------|
| Python | `src/exo/`, `pyproject.toml` | Core inference engines, Master/Worker orchestration, and FastAPI server. |
| Rust | `rust/exo_rs/`, `rust/networking/` | Performance-critical libp2p swarm networking, discovery, and PyO3 bindings. |
| TypeScript / Svelte | `dashboard/` | Web-based cluster visualization, node management, and chat interface. |
| Swift | `app/EXO/` | Native macOS menu bar application and system integration controllers. |

The following diagram maps high-level development concepts to their concrete code entities in the repository:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [NixEnvironment] --> [PythonToolchain]
        [NixEnvironment] --> [RustToolchain]
        [BuildOrchestration] --> [TaskRunner]
    end

    subgraph "CodeEntitySpace"
        [flake.nix] --> [devShells.default]
        [python/parts.nix] --> [exo-rs]
        [rust/parts.nix] --> [exo-rust]
        [justfile] --> [justfmt]
        [pyproject.toml] --> [basedpyright]
    end

    [PythonToolchain] -.-> [flake.nix]
    [RustToolchain] -.-> [rust/parts.nix]
    [TaskRunner] -.-> [justfile]
```

Sources: [flake.nix:144-183](), [rust/parts.nix:83-114](), [python/parts.nix:46-64](), [justfile:1-42]()

### Common Development Commands

The `justfile` provides standard entry points for day-to-day development tasks [justfile:1-49](). For comprehensive setup details, see [Development Environment Setup](#10.1).

- **Formatting**: `just fmt` runs `treefmt` or `nix fmt` across all source files [justfile:6-7]().
- **Linting & Type Checking**: `just lint` (`ruff`) and `just check` (`basedpyright`) validate Python code quality [justfile:9-10](), [justfile:15-16]().
- **Testing**: `just test` executes unit and integration tests via `pytest src` [justfile:12-13]().
- **Rust Rebuild**: `just rust-rebuild` regenerates Python stubs and reinstalls the `exo_rs` package [justfile:24-27]().
- **macOS App**: `just build-app` compiles the dashboard, packages Python assets, and invokes `xcodebuild` [justfile:39-41]().

Sources: [justfile:1-49](), [pyproject.toml:127-143]()

## Build System and Release Process

Continuous integration and delivery are driven by GitHub Actions workflows located in `.github/workflows/` [ .github/workflows/pipeline.yml:1-174](). The pipeline handles matrix builds across `aarch64-darwin`, `x86_64-linux`, and `aarch64-linux` [ .github/workflows/pipeline.yml:15-26](). 

For release artifacts, `pyinstaller` bundling (`packaging/pyinstaller/exo.spec`) packages the Python runtime and static dashboard assets into standalone binaries, while Xcode builds the native macOS application [justfile:35-41]().

The relationship between CI workflows and their execution targets is mapped below:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [PipelineTriggers] --> [CrossPlatformBuilds]
        [ClusterScenarios] --> [NightlyValidation]
    end

    subgraph "CodeEntitySpace"
        [.github/workflows/pipeline.yml] --> [ci-pipeline]
        [.github/workflows/pipeline.yml] --> [nix]
        [.github/workflows/pipeline.yml] --> [cluster]
        [packaging/pyinstaller/exo.spec] --> [PyInstallerBundle]
    end

    [CrossPlatformBuilds] -.-> [ci-pipeline]
    [NightlyValidation] -.-> [cluster]
```

Sources: [.github/workflows/pipeline.yml:1-173](), [justfile:35-37]()

For detailed documentation on release signing, notarization, Sparkle auto-updates, and custom MLX builds, see [Build System and Release Process](#10.2).

## Testing Infrastructure and Simulation

Testing spans unit tests across component directories (`src/exo/*/tests/`), API behavioral tests, and an integrated multi-node simulation framework [src/exo/testkit/]() [ .github/workflows/pipeline.yml:167-174]().

- **Unit and Integration Tests**: Executed via `pytest src`, covering individual engine loaders, state application loops, and planner logic [justfile:12-13]().
- **Cluster Testkit**: `src/exo/testkit/` provides utilities (`cluster.py`, `node.py`, `netsim.py`) for spinning up virtual multi-node clusters on a single machine to test consensus, replication, and failover scenarios under simulated network conditions [.github/workflows/pipeline.yml:124-173]().
- **Frontend & Native Tests**: Svelte dashboard components are verified using Vitest, while the macOS application uses XCTest suites.

For deep dives into test harness tooling and network simulation configurations, see [Testing Infrastructure](#10.3) and [Cluster Testkit and Network Simulation](#10.3.1).

Sources: [.github/workflows/pipeline.yml:124-173](), [justfile:12-13]()

## Contributing Guidelines

Contributions to `exo` are guided by repository documents and strict automated quality gates. Developers must adhere to:
- **AI-Assistant Instructions**: `AGENTS.md`, `CLAUDE.md`, and `RULES.md` define conventions for automated tooling and AI agents assisting with the codebase.
- **Code Style & Linting**: Python code must pass Ruff linting and strict `basedpyright` type checks (`pyproject.toml`) [pyproject.toml:127-143](). Swift code formatting is enforced via `swift-format` [flake.nix:128-131]().
- **Git Hooks & Validation**: Local pre-commit formatting is maintained via `treefmt-nix` integration [flake.nix:107-135]().

For complete guidelines on opening issues, pull request workflow, and licensing, see [Contributing Guidelines](#10.4).

Sources: [flake.nix:107-135](), [pyproject.toml:127-143]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.gitignore](.gitignore)
- [.idea/externalDependencies.xml](.idea/externalDependencies.xml)
- [.idea/misc.xml](.idea/misc.xml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/darwin-build-fixes.patch](nix/darwin-build-fixes.patch)
- [pyproject.toml](pyproject.toml)
- [python/parts.nix](python/parts.nix)
- [rust/parts.nix](rust/parts.nix)
- [src/exo/utils/async_process.py](src/exo/utils/async_process.py)
- [src/exo/utils/tests/test_async_process.py](src/exo/utils/tests/test_async_process.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document explains how to set up the exo development environment using Nix flakes. It covers the polyglot toolchain configuration (Python, Rust, JavaScript/TypeScript, Swift), development shell contents, `justfile` commands for common tasks, `uv2nix` integration, `crane` and `maturin` builds for `exo-rs`, `treefmt` formatting policies, editor configurations, and multi-platform support across macOS and Linux.

Sources: `[flake.nix:1-186]()`, `[rust/parts.nix:1-144]`, `[python/parts.nix:1-149]()`

---

## Nix Flake Overview

Exo uses Nix flakes to provide a reproducible development environment across Linux and macOS platforms. The configuration is modularized using `flake-parts` `[flake.nix:7-10]()` and declares dependencies on several key inputs:

| Input | Purpose | Source |
|-------|---------|--------|
| `nixpkgs` | Core package repository | `github:NixOS/nixpkgs/nixos-25.11` `[flake.nix:5]()` |
| `crane` | Rust build infrastructure | `github:ipetkov/crane` `[flake.nix:12]()` |
| `fenix` | Rust toolchain management | `github:nix-community/fenix` `[flake.nix:14]()` |
| `uv2nix` | Python packaging from `uv.lock` | `github:pyproject-nix/uv2nix` `[flake.nix:36]()` |
| `treefmt-nix` | Multi-language formatting | `github:numtide/treefmt-nix` `[flake.nix:19]()` |
| `nixglhost` | OpenGL/GPU support on Linux | `github:numtide/nix-gl-host` `[flake.nix:49]()` |

The flake supports three system architectures: `x86_64-linux`, `aarch64-darwin`, and `aarch64-linux` `[flake.nix:61-66]()`.

### Cachix Binary Cache

The flake configures a binary cache to avoid local compilation of heavy dependencies like MLX and the Rust-based router `[flake.nix:55-58]()`:

```nix
nixConfig = {
  extra-trusted-public-keys = "exo.cachix.org-1:okq7hl624TBeAR3kV+g39dUFSiaZgLRkLsFBCuJ2NZI= cache.nixos-cuda.org:74DUi4Ye579gUqzH4ziL9IyiJBlDpMRn9MBN8oNan9M=";
  extra-substituters = "https://exo.cachix.org https://cache.nixos-cuda.org";
};
```

### Module Organization

The flake imports logic from language-specific parts `[flake.nix:68-73]()`:
- `dashboard/parts.nix`: Svelte dashboard build and Prettier configuration.
- `rust/parts.nix`: Rust toolchain and `exo-rs` wheel build via `crane`.
- `python/parts.nix`: Python virtual environment construction via `uv2nix` and `pyproject.nix`.

**Diagram: Flake Modular Architecture and Code Entities**

```mermaid
graph TB
    subgraph "Nix Root Layer"
        Flake["flake.nix"]
    end

    subgraph "Language Modules"
        PythonParts["python/parts.nix"]
        RustParts["rust/parts.nix"]
        DashParts["dashboard/parts.nix"]
    end

    subgraph "Build Infrastructure"
        UV2Nix["inputs.uv2nix"]
        Crane["inputs.crane"]
        Treefmt["treefmt-nix"]
    end

    subgraph "Derived Code Artifacts"
        ExoRs["packages.exo-rs"]
        Evenv["passthru.evenv"]
        DevShell["devShells.default"]
    end

    Flake --> PythonParts
    Flake --> RustParts
    Flake --> DashParts
    
    PythonParts --> UV2Nix
    RustParts --> Crane
    Flake --> Treefmt

    RustParts --> ExoRs
    PythonParts --> Evenv
    PythonParts --> DevShell
    RustParts --> DevShell
```

Sources: `[flake.nix:1-73]()`, `[python/parts.nix:1-10]()`, `[rust/parts.nix:1-5]()`

---

## Development Shell Configuration

The default development shell provides a unified environment containing all necessary compilers, interpreters, and utilities `[flake.nix:140-183]()`.

### Provisioned Packages

The shell includes:
- **Python**: `python313`, `uv`, and the `exo` virtual environment `[flake.nix:148-155]()`.
- **Rust**: `config.rust.toolchain` (stable fenix with `rust-analyzer`), `maturin` `[flake.nix:157-158]()`.
- **Dashboard**: `nodejs` `[flake.nix:165]()`.
- **Nix**: `nixd`, `nixpkgs-fmt` `[flake.nix:161-162]()`.
- **Utilities**: `just`, `jq` `[flake.nix:168-169]()`.
- **Platform Specific**: `macmon` on Darwin for hardware monitoring `[flake.nix:171-173]()`.

### Shell Hook and LD_LIBRARY_PATH

The `shellHook` ensures that shared libraries (like Python and OpenSSL) are discoverable by the Rust bindings and other binary components `[flake.nix:177-182]()`:

```bash
shellHook = ''
  export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:${python313}/lib"
  ${lib.optionalString stdenv.isLinux ''
    export LD_LIBRARY_PATH="${openssl.out}/lib:$LD_LIBRARY_PATH"
  ''}
'';
```

Sources: `[flake.nix:140-183]()`, `[rust/parts.nix:7-14]()`

---

## Polyglot Build Integration

### Python and uv2nix

Exo uses `uv2nix` to translate the `uv.lock` file into Nix derivations `[python/parts.nix:3-6]()`.
- **Overlays**: Custom overlays inject Nix-built components into the Python environment, such as replacing the `exo-rs` workspace member with a Nix-built wheel that includes `.pyi` stubs for type checking `[python/parts.nix:46-64]()`.
- **MLX Hardware Support**:
    - **Darwin**: Standard `mlx` is overridden to build from source with Metal support, using a specific `metal-toolchain` and `apple-sdk_26` `[python/parts.nix:74-139]()`.
    - **Linux**: Supports `mlx-cpu`, `mlx-cuda12`, and `mlx-cuda13` variants, automatically patching RPATHs for CUDA libraries `[python/parts.nix:13-16]()`, `[python/parts.nix:140-149]()`.

### Rust and Maturin/Crane

The Rust components, specifically the `exo-rs` bindings, are built using `crane` and `maturin` `[rust/parts.nix:85-113]()`.
- **Source Filtering**: `craneLib.cleanSourceWith` ensures only Rust-related files and root `Cargo` files trigger rebuilds, ignoring Python or dashboard changes `[rust/parts.nix:21-38]()`.
- **Wheel Generation**: `maturin build` is invoked with `pyo3/experimental-async` and `pyo3/extension-module` features enabled to produce a wheel compatible with Python 3.13 `[rust/parts.nix:96-102]()`.

**Diagram: Polyglot Binding Data Flow and Code Entities**

```mermaid
graph LR
    subgraph "Rust Entities"
        Cargo["rust/exo_rs/Cargo.toml"]
        PyO3["exo_rs.pyi"]
    end

    subgraph "Nix Build Pipeline"
        CraneLib["rust/parts.nix: craneLib"]
        Maturin["rust/parts.nix: maturin build"]
    end

    subgraph "Python Entities"
        Wheel["exo-rs.whl"]
        ExoOverlay["python/parts.nix: exoOverlay"]
        PythonEnv["python/parts.nix: mkPythonSet"]
    end

    Cargo --> CraneLib
    PyO3 --> Maturin
    CraneLib --> Maturin
    Maturin --> Wheel
    Wheel --> ExoOverlay
    ExoOverlay --> PythonEnv
```

Sources: `[python/parts.nix:1-149]()`, `[rust/parts.nix:1-144]()`, `[uv.lock:1-29]()`

---

## Build and Automation via Justfile

The `justfile` provides a standardized interface for common development tasks `[justfile:1-49]()`.

| Command | Action | Implementation |
|---------|--------|----------------|
| `sync` | Sync Python deps | `uv sync --all-packages` `[justfile:18-19]()` |
| `check` | Static type check | `uv run basedpyright` `[justfile:15-16]()` |
| `test` | Run unit tests | `uv run pytest src` `[justfile:12-13]()` |
| `fmt` | Format all code | `treefmt || nix fmt` `[justfile:6-7]()` |
| `rust-rebuild` | Rebuild bindings | `cargo run --bin stub_gen` + `uv sync --reinstall-package exo_rs` `[justfile:24-26]()` |
| `build-app` | Build macOS App | `rust-rebuild` + `sync-clean` + `package` + `xcodebuild` `[justfile:39-40]()` |
| `clean` | Clean build artifacts | `rm -rf target/ .venv dashboard/node_modules` `[justfile:43-49]()` |

Sources: `[justfile:1-49]()`

---

## Code Quality and Treefmt

The project uses `treefmt` configured in `[flake.nix:107-135]()` to enforce formatting rules across multiple languages:
- **Nix**: `nixpkgs-fmt` `[flake.nix:110]()`
- **Python**: `ruff-format` (excluding `exo_rs.pyi` stubs and vendored files) `[flake.nix:111-118]()`
- **Rust**: `rustfmt` using `config.rust.toolchain` `[flake.nix:119-122]()`
- **Dashboard**: `prettier` via `self'.packages.prettier-svelte` for `.ts` and `.svelte` files `[flake.nix:123-127]()`
- **Swift**: `swift-format` via `pkgs.swiftPackages.swift-format` `[flake.nix:128-131]()`
- **Other Formats**: `shfmt` for shell scripts and `taplo` for TOML files `[flake.nix:132-133]()`

Sources: `[flake.nix:107-135]()`

---

## CI/CD Pipeline Integration

The GitHub Actions pipeline replicates the local development environment using Nix across `aarch64-darwin`, `x86_64-linux`, and `aarch64-linux` `[.github/workflows/pipeline.yml:11-27]`.

### macOS Metal Build
A specialized step handles the extraction of the Metal toolchain from Xcode on macOS runners `[.github/workflows/pipeline.yml:43-96]()`. If the binary cache (`Cachix`) misses, it downloads the Metal toolchain asset via `xcodebuild -downloadComponent MetalToolchain`, mounts the DMG, packages it into a Nix NAR, and registers it in the local Nix store.

### Test Execution
Pytest is executed outside the Nix sandbox on macOS to allow access to the Metal GPU, using a virtual environment built by Nix (`exo-test-env`) with `sandbox relaxed` `[.github/workflows/pipeline.yml:109-123]()`.

Sources: `[.github/workflows/pipeline.yml:1-173]()`, `[flake.nix:136-138]()`

---

# Page: Build System and Release Process

# Build System and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/format/action.yml](.github/actions/format/action.yml)
- [.github/actions/lint-check/action.yml](.github/actions/lint-check/action.yml)
- [.github/actions/lint/action.yml](.github/actions/lint/action.yml)
- [.github/actions/regenerate-protobufs/action.yml](.github/actions/regenerate-protobufs/action.yml)
- [.github/actions/setup-python-uv/action.yml](.github/actions/setup-python-uv/action.yml)
- [.github/actions/unit-test/action.yml](.github/actions/unit-test/action.yml)
- [.github/workflows/build-app.yml](.github/workflows/build-app.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [app/EXO/EXO.xcodeproj/project.pbxproj](app/EXO/EXO.xcodeproj/project.pbxproj)
- [app/EXO/EXO.xcodeproj/project.xcworkspace/contents.xcworkspacedata](app/EXO/EXO.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [app/EXO/EXO.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](app/EXO/EXO.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [app/EXO/EXO.xcodeproj/xcshareddata/xcschemes/EXO.xcscheme](app/EXO/EXO.xcodeproj/xcshareddata/xcschemes/EXO.xcscheme)
- [app/EXO/EXO.xcodeproj/xcuserdata/samikhan.xcuserdatad/xcschemes/xcschememanagement.plist](app/EXO/EXO.xcodeproj/xcuserdata/samikhan.xcuserdatad/xcschemes/xcschememanagement.plist)
- [app/EXO/EXO/Assets.xcassets/AccentColor.colorset/Contents.json](app/EXO/EXO/Assets.xcassets/AccentColor.colorset/Contents.json)
- [app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/1024-mac.png](app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/1024-mac.png)
- [app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/128-mac.png](app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/128-mac.png)
- [app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/16-mac.png](app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/16-mac.png)
- [app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/256-mac 1.png](app/EXO/EXO/Assets.xcassets/AppIcon.appiconset/256-mac 1.png)
- [dashboard/dashboard.nix](dashboard/dashboard.nix)
- [dashboard/parts.nix](dashboard/parts.nix)
- [packaging/pyinstaller/exo.spec](packaging/pyinstaller/exo.spec)
- [src/exo/shared/tests/test_namespace.py](src/exo/shared/tests/test_namespace.py)

</details>



## Purpose and Scope

This document details the polyglot build system, packaging pipeline, and release process for `exo`, combining a Swift menu bar application, a PyInstaller-bundled Python runtime, a Svelte dashboard interface, and Rust-based networking (`exo_rs`) [README.md:38-39](), [app/EXO/EXO.xcodeproj/project.pbxproj:35](), [packaging/pyinstaller/exo.spec:12](), [dashboard/parts.nix:95-97](). The build system orchestrates GitHub Actions CI/CD workflows, composite actions, code signing, notarization, and Sparkle-based auto-updates [.github/workflows/build-app.yml:1-171](), [.github/actions/lint/action.yml:1-10](). For development environment setup, see [Development Environment Setup](); for testing infrastructure, see [Testing Infrastructure]().

Sources: [README.md:38-39](), [.github/workflows/build-app.yml:1-171](), [.github/actions/lint/action.yml:1-10](), [packaging/pyinstaller/exo.spec:12](), [dashboard/parts.nix:95-97](), [app/EXO/EXO.xcodeproj/project.pbxproj:35]()

---

## Build Pipeline Overview

The `exo` build system transforms raw source components into distributable artifacts through a multi-stage pipeline combining Nix, `uv`, PyInstaller, and Xcode `xcodebuild` [packaging/pyinstaller/exo.spec:10-90](), [dashboard/parts.nix:36-97](), [app/EXO/EXO.xcodeproj/project.pbxproj:106-128]().

### Build Pipeline Code Entity Mapping

The following diagram bridges natural language subsystem descriptions to their concrete code entities and build scripts across the codebase:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PythonRuntime["Python Runtime & Entrypoint"]
        DashboardUI["Svelte Dashboard UI"]
        SwiftApp["macOS Menu Bar Application"]
        PyPackaging["PyInstaller Bundler"]
        CiWorkflow["GitHub Release & CI Workflows"]
    end
    
    subgraph "CodeEntitySpace"
        PythonEntry["src/exo/__main__.py"]
        SpecFile["packaging/pyinstaller/exo.spec"]
        DashboardNix["dashboard/parts.nix"]
        Xproj["app/EXO/EXO.xcodeproj/project.pbxproj"]
        WorkflowBuild[".github/workflows/build-app.yml"]
        ActionLint[".github/actions/lint/action.yml"]
    end
    
    PythonRuntime --> PythonEntry
    DashboardUI --> DashboardNix
    SwiftApp --> Xproj
    PyPackaging --> SpecFile
    CiWorkflow --> WorkflowBuild
    CiWorkflow --> ActionLint
```

Sources: [packaging/pyinstaller/exo.spec:10-90](), [dashboard/parts.nix:36-97](), [app/EXO/EXO.xcodeproj/project.pbxproj:106-128](), [.github/workflows/build-app.yml:1-171](), [.github/actions/lint/action.yml:1-10]()

---

## PyInstaller Bundle Construction

Python dependencies, the Svelte dashboard, MLX metal libraries, and system monitoring binaries are bundled into a self-contained directory using PyInstaller [packaging/pyinstaller/exo.spec:10-127]().

### Specification and Layout (`exo.spec`)

The PyInstaller spec file `packaging/pyinstaller/exo.spec` configures the analysis phase, data collection, and binary inclusion:

| Component | Code / Path Reference | Role in Bundle |
|-----------|----------------------|----------------|
| **Entrypoint** | `SOURCE_ROOT / "exo" / "__main__.py"` [packaging/pyinstaller/exo.spec:12]() | Main Python execution entry point for the bundled application. |
| **Dashboard Assets** | `DASHBOARD_DIR` (`dashboard/build`) [packaging/pyinstaller/exo.spec:13]() | Built Svelte frontend static files served by FastAPI. |
| **Model Resources** | `RESOURCES_DIR` (`resources`) [packaging/pyinstaller/exo.spec:14]() | TOML model cards and metadata files. |
| **MLX Metal Libs** | `MLX_LIB_DIR` (`mlx/lib`) [packaging/pyinstaller/exo.spec:44-46]() | Compiled Metal shaders and library files required for Apple Silicon inference. |
| **System Monitor** | `MACMON_PATH` (`macmon`) [packaging/pyinstaller/exo.spec:73-84]() | Pinned hardware monitoring binary included on macOS (`darwin`). |
| **Hidden Imports** | `HIDDEN_IMPORTS` [packaging/pyinstaller/exo.spec:56-63]() | Explicitly collects submodules for `mlx`, `mlx_lm`, `mlx_vlm`, and `transformers`. |

```mermaid
graph TB
    subgraph "AnalysisPhase[packaging/pyinstaller/exo.spec:86-99]"
        Entry[PyInstaller.Analysis]
        Entry -->|Entrypoint| PyMain["src/exo/__main__.py"]
        Entry -->|Hidden Imports| MLXModules["mlx, mlx_lm, mlx_vlm, transformers"]
    end
    
    subgraph "DataCollection[packaging/pyinstaller/exo.spec:65-70]"
        DashData["dashboard/build -> dashboard"]
        ResData["resources -> resources"]
        MlxLib["mlx/lib -> mlx/lib"]
        SharedModels["src/exo/shared/models -> exo/shared/models"]
    end
    
    subgraph "BinaryCollection[packaging/pyinstaller/exo.spec:82-84]"
        MacmonBin["macmon binary (Darwin)"]
    end
    
    AnalysisPhase --> PyZ[PYZ and EXE generation]
    DataCollection --> Coll[COLLECT target]
    BinaryCollection --> Coll
```

Sources: [packaging/pyinstaller/exo.spec:10-127]()

---

## Dashboard Build System via Nix

The Svelte dashboard UI is built using Nix and `dream2nix` modules defined in `dashboard/parts.nix` [dashboard/parts.nix:36-97](). To optimize caching and prevent unnecessary rebuilds when source files change without modifying lockfiles, source filtering and stub derivation strategies are employed [dashboard/parts.nix:8-32]().

- **Lockfile Filtering:** `dashboardLockfileSrc` extracts only `package.json` and `package-lock.json` from the repository tree [dashboard/parts.nix:8-20]().
- **Dependency Caching (`dashboardDeps`):** Evaluates `dream2nix` modules with a stub source, caching `node_modules` independently of application source code modifications [dashboard/parts.nix:36-59]().
- **Full Build (`dashboardFull`):** Injects the filtered dashboard source to produce static HTML/JS/CSS assets in `packages.dashboard` [dashboard/parts.nix:61-97]().
- **Formatting (`prettier-svelte`):** Exposes a custom script runner for formatting Svelte files using the cached node modules environment [dashboard/parts.nix:101-107]().

Sources: [dashboard/parts.nix:1-109]()

---

## macOS Application Build and Xcode Integration

The Swift application (`EXO`) acts as a menu bar process controller that manages the bundled PyInstaller runtime [.github/workflows/build-app.yml:1-171](), [app/EXO/EXO.xcodeproj/project.pbxproj:106-128]().

### Xcode Project Architecture

The Xcode project file `app/EXO/EXO.xcodeproj/project.pbxproj` defines targets for the main application and test suites [app/EXO/EXO.xcodeproj/project.pbxproj:105-175]().

- **EXO Target (`E0140D0E2ED1F79A001F3171`):** A macOS application target containing source files in `EXO/`, frameworks, and resource phases [app/EXO/EXO.xcodeproj/project.pbxproj:106-128]().
- **PyInstaller Reference:** References the output directory `dist/exo` as a file reference container (`E0140D3F2ED1F909001F3171`) included in the application resources build phase (`E0140D402ED1F909001F3171`) [app/EXO/EXO.xcodeproj/project.pbxproj:10-35]().
- **Sparkle Integration:** Pins the Sparkle framework dependency (`v2.9.0-beta.1`) via Swift Package Manager (`Package.resolved`) for automatic background updates [app/EXO/EXO.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:5-11]().

Sources: [app/EXO/EXO.xcodeproj/project.pbxproj:1-197](), [app/EXO/EXO.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-15]()

---

## CI/CD Workflows and Reusable Actions

Continuous integration and release automation are coordinated via GitHub Actions workflows and composite actions [.github/workflows/build-app.yml:1-171](), [.github/actions/lint/action.yml:1-10]().

### Composite Actions

Reusable composite actions encapsulate standard development checks and formatting routines:
- **Lint Code (`.github/actions/lint/action.yml`)**: Runs `just lint` inside the Nix development shell [ .github/actions/lint/action.yml:1-11]().
- **Format Code (`.github/actions/format/action.yml`)**: Executes `just fmt` within Nix [.github/actions/format/action.yml:1-10]().
- **Lint Check (`.github/actions/lint-check/action.yml`)**: Verifies code formatting and lints via `just lint-check` [.github/actions/lint-check/action.yml:1-10]().
- **Regenerate Protobufs (`.github/actions/regenerate-protobufs/action.yml`)**: Invokes `just regenerate-protobufs` [.github/actions/regenerate-protobufs/action.yml:1-10]().

### Release Workflow (`build-app.yml`)

The release workflow (`.github/workflows/build-app.yml`) manages version derivation, semantic version calculations, and tagging checks:
- **Tag Validation:** Ensures production tags originate from the `main` branch while allowing alpha tags on any branch [.github/workflows/build-app.yml:90-101]().
- **Version Computation:** Extracts major, minor, patch, and prerelease indicators from Git tags and computes a monotonic integer version (`EXO_BUILD_VERSION`) required by Sparkle [ .github/workflows/build-app.yml:64-88]().
- **Environment Setup:** Configures Xcode (`/Applications/Xcode_26.2.app`), installs `just` and `awscli` via Homebrew, and initializes Python via Astral `setup-uv` [ .github/workflows/build-app.yml:152-171]().

```mermaid
graph TB
    subgraph "CIWorkflowSpace[.github/workflows/build-app.yml]"
        Trigger[Push Tag v* or workflow_dispatch]
        DeriveVersion["Derive release version & calculate EXO_BUILD_VERSION"]
        ValidateTag["Ensure tag commit is on main (skip if alpha)"]
        FetchNotes["Fetch and validate release notes from GitHub draft release"]
    end
    
    subgraph "CompositeActionSpace[.github/actions/]"
        LintAction[".github/actions/lint/action.yml"]
        FormatAction[".github/actions/format/action.yml"]
        ProtoAction[".github/actions/regenerate-protobufs/action.yml"]
    end
    
    Trigger --> DeriveVersion
    DeriveVersion --> ValidateTag
    ValidateTag --> FetchNotes
    LintAction -. called by CI .-> Trigger
    FormatAction -. called by CI .-> Trigger
    ProtoAction -. called by CI .-> Trigger
```

Sources: [.github/workflows/build-app.yml:1-171](), [.github/actions/lint/action.yml:1-10](), [.github/actions/format/action.yml:1-10](), [.github/actions/lint-check/action.yml:1-10](), [.github/actions/regenerate-protobufs/action.yml:1-10]()

---

## Release, Code Signing, Notarization, and Updates

The release pipeline finalizes the macOS application bundle into a signed and notarized DMG for distribution via Sparkle [.github/workflows/build-app.yml:1-171]().

1. **Packaging & Bundling:** PyInstaller bundles the Python runtime, model cards, dashboard static files, and `macmon` binary [packaging/pyinstaller/exo.spec:10-127]().
2. **Xcode Build:** The Swift app is compiled and the bundled Python distribution is injected into `EXO.app/Contents/Resources/exo` [app/EXO/EXO.xcodeproj/project.pbxproj:10-35]().
3. **Code Signing:** Binaries and dynamic libraries within the PyInstaller bundle and the outer `.app` bundle are signed using Developer ID credentials with Hardened Runtime enabled.
4. **Notarization:** The packaged DMG is submitted to Apple Notary Service via `notarytool`, stapled upon acceptance, and published to S3 alongside the Sparkle `appcast.xml` feed [.github/workflows/build-app.yml:1-171]().

Sources: [.github/workflows/build-app.yml:1-171](), [packaging/pyinstaller/exo.spec:1-127](), [app/EXO/EXO.xcodeproj/project.pbxproj:1-197]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/tests/test_launches_at_once.py](src/exo/api/tests/test_launches_at_once.py)
- [src/exo/api/tests/test_request_images_sent.py](src/exo/api/tests/test_request_images_sent.py)
- [src/exo/api/tests/test_request_to_deleted_instance.py](src/exo/api/tests/test_request_to_deleted_instance.py)
- [src/exo/api/tests/test_requests_told_why_their_model_went.py](src/exo/api/tests/test_requests_told_why_their_model_went.py)
- [src/exo/master/placement.py](src/exo/master/placement.py)
- [src/exo/master/placement_utils.py](src/exo/master/placement_utils.py)
- [src/exo/master/tests/conftest.py](src/exo/master/tests/conftest.py)
- [src/exo/master/tests/test_event_log_requests.py](src/exo/master/tests/test_event_log_requests.py)
- [src/exo/master/tests/test_master_applies_own_events.py](src/exo/master/tests/test_master_applies_own_events.py)
- [src/exo/master/tests/test_master_change_tasks.py](src/exo/master/tests/test_master_change_tasks.py)
- [src/exo/master/tests/test_master_takeover.py](src/exo/master/tests/test_master_takeover.py)
- [src/exo/master/tests/test_node_departure.py](src/exo/master/tests/test_node_departure.py)
- [src/exo/master/tests/test_placement.py](src/exo/master/tests/test_placement.py)
- [src/exo/master/tests/test_placement_utils.py](src/exo/master/tests/test_placement_utils.py)
- [src/exo/master/tests/test_requests_to_deleted_instances.py](src/exo/master/tests/test_requests_to_deleted_instances.py)
- [src/exo/master/tests/test_silent_nodes.py](src/exo/master/tests/test_silent_nodes.py)
- [src/exo/master/tests/test_topology.py](src/exo/master/tests/test_topology.py)
- [src/exo/routing/tests/test_membership.py](src/exo/routing/tests/test_membership.py)
- [src/exo/shared/request_errors.py](src/exo/shared/request_errors.py)
- [src/exo/shared/types/worker/instances.py](src/exo/shared/types/worker/instances.py)
- [src/exo/utils/exit_guard.py](src/exo/utils/exit_guard.py)
- [src/exo/utils/tests/test_exit_guard.py](src/exo/utils/tests/test_exit_guard.py)
- [src/exo/worker/plan.py](src/exo/worker/plan.py)
- [src/exo/worker/tests/constants.py](src/exo/worker/tests/constants.py)
- [src/exo/worker/tests/unittests/test_mlx/conftest.py](src/exo/worker/tests/unittests/test_mlx/conftest.py)
- [src/exo/worker/tests/unittests/test_mlx/test_auto_parallel.py](src/exo/worker/tests/unittests/test_mlx/test_auto_parallel.py)
- [src/exo/worker/tests/unittests/test_mlx/test_pipeline_prefill_callbacks.py](src/exo/worker/tests/unittests/test_mlx/test_pipeline_prefill_callbacks.py)
- [src/exo/worker/tests/unittests/test_mlx/test_tokenizers.py](src/exo/worker/tests/unittests/test_mlx/test_tokenizers.py)
- [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py](src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py)
- [src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py](src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py)
- [src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py](src/exo/worker/tests/unittests/test_plan/test_task_forwarding.py)
- [src/exo/worker/tests/unittests/test_plan/test_warmup.py](src/exo/worker/tests/unittests/test_plan/test_warmup.py)
- [src/exo/worker/tests/unittests/test_request_images.py](src/exo/worker/tests/unittests/test_request_images.py)

</details>



This page documents the testing infrastructure for the **exo** distributed inference system. It covers test organization across codebase directories, unit tests for core systems (`plan`, `runner`, `apply`, `mlx`), API and master behavioural tests, integration suites under `tests/`, the `tools/exo_tools` harness, dashboard Vitest suites, and Swift tests for the macOS client. 

For multi-node testing utilities and network simulation, see [Cluster Testkit and Network Simulation](#10.3.1).

## Test Organization and Structure

Tests in `exo` are organized by component across the codebase, placing unit tests alongside or within feature directories and integration tests in top-level suites.

```mermaid
graph TD
    subgraph "src/exo/worker/tests/"
        UT["unittests/"]
        UT --> UT_MLX["test_mlx/"]
        UT --> UT_PLAN["test_plan/"]
        UT --> UT_RUNNER["test_runner/"]
    end
    
    subgraph "tests/ (Integration)"
        FRAMEWORK["framework.py"]
        ONE_NODE["test_1node.py"]
        TWO_NODE["test_2node.py"]
        RESILIENCE["test_resilience.py"]
    end

    subgraph "tools/src/exo_tools/"
        HARNESS["harness.py"]
        CLUSTER["cluster.py"]
    end

    UT_MLX --- MLX_FILES["test_tokenizers.py<br/>test_kv_prefix_cache.py"]
    UT_PLAN --- PLAN_FILES["test_runner_lifecycle.py<br/>test_download_and_loading.py"]
    UT_RUNNER --- RUNNER_FILES["test_runner_supervisor.py"]
    FRAMEWORK --> HARNESS
```

Sources: [src/exo/worker/tests/unittests/test_plan/test_runner_lifecycle.py:1-25](), [src/exo/worker/tests/unittests/test_runner/test_runner_supervisor.py:1-22](), [tests/framework.py:1-10]()

## Unit Tests: Plan, Runner, Apply, and MLX

Core logic across worker scheduling, state application, and inference engines is heavily covered by unit test suites:

- **Planning (`src/exo/worker/tests/unittests/test_plan/`)**: Validates the `plan()` function [src/exo/worker/plan.py:46-72]() in determining actions like `DownloadModel`, `LoadModel`, `StartWarmup`, and `Shutdown` using mock supervisors [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py:27-65]().
- **Runner Supervision (`src/exo/worker/tests/unittests/test_runner/`)**: Verifies process management, crash handling, and error chunk propagation [src/exo/worker/runner/supervisor.py:182-201]().
- **State Application**: Tests event-sourcing apply rules in `src/exo/shared/apply.py`.
- **MLX Engine (`src/exo/worker/tests/unittests/test_mlx/`)**: Tests model sharding, tokenizers, and prefix cache mechanics [src/exo/worker/tests/unittests/test_mlx/conftest.py:1-24]().

Sources: [src/exo/worker/plan.py:46-72](), [src/exo/worker/tests/unittests/test_plan/test_download_and_loading.py:27-120](), [src/exo/worker/tests/unittests/test_mlx/conftest.py:1-24]()

## API and Master Behavioural Tests

Behavioural tests for the master node and FastAPI server are located under `src/exo/master/tests/` and `src/exo/api/tests/`. These suites ensure correct protocol handling, master failover, event re-sequencing, and robust handling of edge cases like requests sent to deleted instances.

```mermaid
graph LR
    MASTER_TESTS["src/exo/master/tests/"] --> TEST_PLACEMENT["test_placement.py"]
    MASTER_TESTS --> TEST_DEPARTURE["test_node_departure.py"]
    API_TESTS["src/exo/api/tests/"] --> TEST_DELETED["test_request_to_deleted_instance.py"]
    API_TESTS --> TEST_ERRORS["test_requests_told_why_their_model_went.py"]
```

Sources: [src/exo/master/tests/test_placement.py:1-30](), [src/exo/master/tests/test_node_departure.py:1-25](), [src/exo/api/tests/test_request_to_deleted_instance.py:1-25]()

## Integration Testing Suite and Tools

Integration tests validate end-to-end execution across real or simulated node counts.

- **`tests/framework.py`**: Manages cluster lifecycle, provisioning, and teardown for integration tests.
- **Integration Suites**: Includes single-node checks (`tests/test_1node.py`), multi-node pipeline/tensor parallelism (`tests/test_2node.py`, `tests/test_4node.py`), resilience and master re-election checks (`tests/test_resilience.py`), and dashboard integration checks.
- **`tools/exo_tools` Harness**: Provides testing harness helpers (`tools/src/exo_tools/harness.py`, `client.py`, `cluster.py`) to script cluster validation tasks.

Sources: [tests/framework.py:1-10](), [tests/test_1node.py:1-10](), [tests/test_2node.py:1-10]()

## Cluster Testkit and Network Simulation

For multi-node orchestration in tests, scenario evaluations, and nightly cluster pipelines, `exo` relies on `src/exo/testkit`.

For details, see [Cluster Testkit and Network Simulation](#10.3.1).

## Dashboard Vitest and Swift Tests

Client-side applications include dedicated test suites:
- **Dashboard Vitest**: Frontend unit tests verifying Svelte component state management and UI interactions.
- **Swift Tests (`app/EXO/` XCTest suites)**: Validates macOS menu bar application controllers, service bindings, and settings management.

Sources: [app/EXO/]()

---

# Page: Cluster Testkit and Network Simulation

# Cluster Testkit and Network Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cluster-nightly.yml](.github/workflows/cluster-nightly.yml)
- [src/exo/master/deployments.py](src/exo/master/deployments.py)
- [src/exo/master/tests/test_deployments_running_master.py](src/exo/master/tests/test_deployments_running_master.py)
- [src/exo/routing/wire.py](src/exo/routing/wire.py)
- [src/exo/routing/wire_schema.json](src/exo/routing/wire_schema.json)
- [src/exo/routing/wire_versions.txt](src/exo/routing/wire_versions.txt)
- [src/exo/shared/types/deployments.py](src/exo/shared/types/deployments.py)
- [src/exo/testkit/README.md](src/exo/testkit/README.md)
- [src/exo/testkit/__init__.py](src/exo/testkit/__init__.py)
- [src/exo/testkit/cluster.py](src/exo/testkit/cluster.py)
- [src/exo/testkit/netsim.py](src/exo/testkit/netsim.py)
- [src/exo/testkit/network_table.py](src/exo/testkit/network_table.py)
- [src/exo/testkit/node.py](src/exo/testkit/node.py)
- [src/exo/testkit/tests/test_deployment_scenarios.py](src/exo/testkit/tests/test_deployment_scenarios.py)
- [src/exo/testkit/tests/test_scenarios.py](src/exo/testkit/tests/test_scenarios.py)
- [src/exo/worker/tests/unittests/test_runner/test_exit_with_parent.py](src/exo/worker/tests/unittests/test_runner/test_exit_with_parent.py)

</details>



## Purpose and Scope
This page documents the technical implementation of `src/exo/testkit/`, which provides a rigorous multi-node cluster test harness and network simulation engine (`cluster.py`, `node.py`, `netsim.py`, `network_table.py`, `ports.py`, and `stub/`) [src/exo/testkit/cluster.py:1-7](). The testkit allows developers to spin up multiple real `exo` nodes as isolated subprocesses on a single machine without requiring GPUs or the MLX runtime [src/exo/testkit/README.md:1-6](). It forms the backbone of scenario integration tests, deployment preservation tests, and the nightly cluster CI pipelines [src/exo/testkit/README.md:16-19]().

---

## 1. Testkit Architecture and Node Lifecycle

The testkit orchestrates $N$ distinct `exo` nodes by spawning separate Python interpreter instances (`python -m exo.testkit.node`) [src/exo/testkit/cluster.py:1-4](). Each node runs within its own dedicated process group, utilizing isolated configuration directories (`EXO_HOME`), unique port leases, and a sanitized environment structure [src/exo/testkit/cluster.py:3-6]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Test Execution Space"]
        TestDriver["Pytest Scenario Driver"]
        ClusterAPI["Cluster class (cluster.py)"]
    end

    subgraph CodeEntitySpace ["Process & IPC Management"]
        ClusterAPI -->|spawns| NodeProcess["Node Process (node.py)"]
        NodeProcess -->|leases ports| PortLease["PortLease (ports.py)"]
        NodeProcess -->|isolated home| ExoHome["Isolated EXO_HOME"]
        ClusterAPI -->|injects faults| FaultControl["Signal / Cut Controls"]
        FaultControl -->|SIGKILL sparing tracker| ResourceTracker["multiprocessing.resource_tracker"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging cluster orchestration concepts to underlying testkit classes and process modules.*

### Key Components
- **`Cluster` (`src/exo/testkit/cluster.py`)**: The central harness class that controls the lifecycle of all simulated nodes, manages network partitions, tracks master election states, and issues asynchronous chat requests [src/exo/testkit/README.md:86-101]().
- **`node.py` (`src/exo/testkit/node.py`)**: The entrypoint script executed for each node instance, initializing the node orchestration loop, API server, and routing components.
- **`PortLease` (`src/exo/testkit/ports.py`)**: Dynamically allocates unique TCP ports for discovery, Zenoh communication, and the FastAPI service for each node to prevent port collision on a single host.
- **Fault Injection & Resource Protection**: The harness supports `.kill()`, `.pause()`, `.resume()`, `.quit()`, and `.restart()` operations [src/exo/testkit/README.md:96](). Specifically, `.kill()` sends `SIGKILL` to the target node and its child runners while explicitly sparing Python's `multiprocessing.resource_tracker` so that named POSIX semaphores are unlinked correctly rather than leaking until system restart [src/exo/testkit/README.md:76-84]().

Sources: [src/exo/testkit/cluster.py:1-177](), [src/exo/testkit/README.md:1-101]()

---

## 2. Network Simulation and Routing Control

To test partition tolerance, split-brain recovery, and node dropouts without physical network hardware manipulation, `exo.testkit` incorporates a software-defined network simulation layer governed by `NetworkTable` and `NetSim` [src/exo/testkit/cluster.py:46-54]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Simulation Network View"]
        TestScenario["Test Scenario Scenario Setup"]
        RoutingController["NetworkTable (network_table.py)"]
    end

    subgraph CodeEntitySpace ["Simulated Transport Layer"]
        RoutingController -->|writes JSON state| EnvFile["EXO_TESTKIT_NETWORK Env Var"]
        EnvFile -->|reads on use| NetSim["NetSim (netsim.py)"]
        NetSim -->|intercepts frames| ZenohSwarm["Zenoh / P2P Swarm"]
        NetSim -->|applies rules| CutAction["CutMode: blackhole | reset"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow mapping from test scenario network commands to the simulated transport and `NetSim` inspection layer.*

### Network Table and Cuts
- **`NetworkTable` (`src/exo/testkit/network_table.py`)**: Maintains a real-time mapping of API ports, node binding addresses, and active network cuts (`Cut`) between node pairs [src/exo/testkit/network_table.py:31-40]().
- **Cut Modes (`CutMode`)**: 
  - `"blackhole"`: Packets vanish entirely, simulating a pulled cable or dropped Wi-Fi link where connections hang until TCP keepalive timeouts trigger [src/exo/testkit/network_table.py:19-21]().
  - `"reset"`: Connections are immediately refused and torn down with TCP RST flags [src/exo/testkit/network_table.py:20-21]().
- **Persistence**: Updates to the network topology are written atomically via temporary files to `EXO_TESTKIT_NETWORK`, allowing running node processes to poll and adapt to network changes instantaneously [src/exo/testkit/network_table.py:61-64]().

Sources: [src/exo/testkit/network_table.py:1-64](), [src/exo/testkit/cluster.py:46-54]()

---

## 3. Stub Engine Implementation

Because real MLX weights and hardware accelerators are absent in CI and test environments, `exo.testkit` substitutes the inference backend with a deterministic stub engine (`src/exo/testkit/stub/`) [src/exo/testkit/README.md:3-6]().

### Model Mocking and Directives
- **`StubModel` (`src/exo/testkit/cluster.py`)**: Generates custom model cards (e.g., `STUB_MODEL = ModelId("exo-testkit/stub-8l")`) with pre-configured layer counts, hidden sizes, and storage sizes [src/exo/testkit/cluster.py:64-144]().
- **File Pre-installation (`_install_model`)**: Automatically writes dummy model weights (`model.safetensors`) truncated to the required byte size and constructs valid HuggingFace-compatible manifests (`Manifest`) within each node's isolated `EXO_HOME` [src/exo/testkit/cluster.py:147-167]().
- **Directives (`expected_reply`)**: Test cases drive the stub engine using specific prompt directives (e.g., `[stub tokens=3000 rate=50]`) which dictate token generation speed, token count, and streaming behavior [src/exo/testkit/tests/test_scenarios.py:42-43]().

Sources: [src/exo/testkit/cluster.py:56-167](), [src/exo/testkit/tests/test_scenarios.py:41-45]()

---

## 4. Scenario and Deployment-Scenario Tests

The testkit suite is split into fast functional scenarios (`test_scenarios.py`) and long-running deployment resilience scenarios (`test_deployment_scenarios.py`) [src/exo/testkit/tests/test_scenarios.py:1-13](), [src/exo/testkit/tests/test_deployment_scenarios.py:1-24]().

| Test Suite File | Focus Area | Execution Target | Key Assertions |
| :--- | :--- | :--- | :--- |
| `test_scenarios.py` | Fast node coordination, master election, concurrent streaming chats, semaphore cleanup | Fast CI set (`pytest -m "cluster and not slow"`) [src/exo/testkit/README.md:11] | Every token arrives in order; killing nodes does not leak system semaphores [src/exo/testkit/tests/test_scenarios.py:141-181] |
| `test_deployment_scenarios.py` | Split-brain healing, deployment persistence, crash-loop limits, node restarts | Nightly suite (`pytest src/exo/testkit -m ""`) [src/exo/testkit/README.md:12] | Models launched by users survive network cuts, master changes, and recover consistency automatically [src/exo/testkit/tests/test_deployment_scenarios.py:85-114] |

Sources: [src/exo/testkit/tests/test_scenarios.py:1-181](), [src/exo/testkit/tests/test_deployment_scenarios.py:1-174]()

---

## 5. CI/CD Integration and Nightly Cluster Jobs

Cluster test execution is stratified across developer workflows and automated continuous integration:
1. **Pull Request CI (`pipeline.yml`)**: Runs the fast subset (`pytest -m "cluster and not slow"`) on Linux runners to validate core message routing, master failover, and basic inference streaming within roughly 5 minutes [src/exo/testkit/README.md:11-18]().
2. **Nightly CI (`cluster-nightly.yml`)**: Executes the complete scenario catalog (including `@pytest.mark.slow` deployment scenarios) across both macOS and Linux environments to uncover race conditions, timing sensitivities, and state divergence [src/exo/testkit/README.md:12-19]().
3. **Artifact Diagnosis**: Upon test failure, pytest preserves working directories (`tmp_path`) containing individual node logs (`exo.log`, `output.log`), timeline files (`timeline.log`), and diagnostics (`diagnose()`) detailing simulated network packets and active socket holders [src/exo/testkit/README.md:21-29]().

Sources: [src/exo/testkit/README.md:1-101]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [RULES.md](RULES.md)
- [TODO.md](TODO.md)
- [packaging/pyinstaller/exo.spec](packaging/pyinstaller/exo.spec)
- [src/exo/routing/topics.py](src/exo/routing/topics.py)
- [src/exo/shared/tests/test_namespace.py](src/exo/shared/tests/test_namespace.py)

</details>



This page defines the contribution workflow, code quality standards, AI assistant rules, issue and pull request conventions, automated git hooks, technical roadmap tracking via `TODO.md`, and licensing requirements for `exo`.

Sources: `[CONTRIBUTING.md:1-50]()`, `[AGENTS.md:1-10]()`

---

## Contribution Workflow and Development Setup

The `exo` project follows a standard fork-and-pull-request model. Before initiating development, contributors must synchronize with the upstream repository and ensure local dependencies are provisioned via `uv` and `nix` [CONTRIBUTING.md:7-34](), [AGENTS.md:9-44]().

```mermaid
graph TB
    Upstream["exo-explore/exo<br/>(upstream repository)"]
    Fork["your-username/exo<br/>(your fork)"]
    Local["Local working copy"]
    
    Upstream -->|"git clone / fork"| Fork
    Fork -->|"git clone"| Local
    Local -->|"git push origin feature/branch"| Fork
    Fork -->|"open PR"| Upstream
    
    subgraph "Local Development Verification"
        Local --> TypeCheck["uv run basedpyright"]
        TypeCheck --> Lint["uv run ruff check"]
        Lint --> Format["nix fmt"]
        Format --> Test["uv run pytest"]
    end
```
Sources: `[CONTRIBUTING.md:28-34]`, `[AGENTS.md:36-44]`

### Focused Contributions
- **Atomic Pull Requests**: Implement exactly one feature or bugfix per pull request to streamline review cycles [CONTRIBUTING.md:40-41]().
- **Upstream Sync**: Always pull the latest changes from `upstream/main` before starting development [CONTRIBUTING.md:39]().

Sources: `[CONTRIBUTING.md:39-44]`

---

## Code Quality Standards and Tooling

Code contributions across Python, Rust, and TypeScript must adhere to strict static analysis and formatting policies defined in `.cursorrules` and `RULES.md`.

```mermaid
graph LR
    CodeChange["Code Modification"] --> RuffCheck["uv run ruff check"]
    CodeChange --> TypeCheck["uv run basedpyright"]
    CodeChange --> FormatCheck["nix fmt"]
    
    RuffCheck --> CI["GitHub CI Pipeline"]
    TypeCheck --> CI
    FormatCheck --> CI
    
    CI --> Pass["Merge Approved"]
    CI --> Fail["Build Rejected"]
```
Sources: `[AGENTS.md:46-70]`, `[.cursorrules:1-65]`

### Language and Typing Requirements
- **Strict Typing**: Python code must pass Basedpyright type checks with zero errors (`uv run basedpyright`) [.cursorrules:23-28](). Never bypass the type-checker [AGENTS.md:115]().
- **Immutability and Enums**: Use `Literal[...]` for enumerated string sets and `typing.NewType` for distinct primitive types [.cursorrules:23-28](). Pydantic models must use `frozen=True` and `strict=True` configuration [RULES.md:31-32]().
- **Pure Functions**: Core logic must be referentially transparent (same inputs yield same outputs, no hidden side-effects). Isolate side-effects into injectable effect handlers [.cursorrules:12-14]().

### Linting and Formatting Toolchain
- **`nix fmt`**: Automatically formats Python and Swift source files across the workspace [CONTRIBUTING.md:50](), [AGENTS.md:43]().
- **`uv run ruff check`**: Lints Python files for structural errors and PEP 8 compliance [AGENTS.md:40]().
- **`uv run basedpyright`**: Executes strict static type analysis on all Python modules [AGENTS.md:37]().

Sources: `[CONTRIBUTING.md:46-50]`, `[AGENTS.md:36-44]`, `[.cursorrules:9-65]`, `[RULES.md:7-84]`

---

## AI Assistant Guidelines (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`)

AI coding agents interacting with the repository must comply with the directives specified in `AGENTS.md`, `CLAUDE.md`, and `.cursorrules`.

### Mandatory Pre-Commit Validation Sequence
Before submitting any code changes, AI agents and human developers must execute and pass the following sequence locally [AGENTS.md:46-67]():

```bash
uv run basedpyright && uv run ruff check && nix fmt && uv run pytest
```

Sources: `[AGENTS.md:1-67]`, `[CLAUDE.md:1-67]`, `[.cursorrules:1-65]`

---

## Issue and Pull Request Templates

Contributions require explicit categorization and adherence to structured templates.

### Bug Reports & Feature Requests
- **Bug Reports (`bug_report.md`)**: Must specify hardware inventories (e.g., Apple Silicon node specs), network topologies (Thunderbolt vs. Wi-Fi), and exact step-by-step reproduction flows.
- **Feature Requests (`feature_request.md`)**: Must articulate the target distributed inference use-case and architecture impact within `exo`.

### Pull Request Requirements
PR descriptions must document manual verification steps, hardware configurations tested, and confirm execution of pre-commit test suites.

Sources: `[CONTRIBUTING.md:39-44]`, `[AGENTS.md:46-67]`

---

## Git Hooks Setup

The repository provides pre-configured hooks in `.githooks/` to enforce linting and testing boundaries locally.

```mermaid
graph TB
    Commit["git commit"] --> PreCommit["Pre-Commit Hook (.githooks/)"]
    PreCommit --> Lint["uv run ruff check & basedpyright"]
    Lint --> Success["Commit Permitted"]
    Lint --> Fail["Commit Blocked"]
    
    Push["git push"] --> PrePush["Pre-Push Hook"]
    PrePush --> Tests["uv run pytest"]
    Tests --> PushSuccess["Push Permitted"]
    Tests --> PushFail["Push Blocked"]
```
Sources: `[.githooks/pre-push]()`, `[.githooks/post-commit]()`, `[.githooks/post-merge]()`

To activate git hooks locally, execute [AGENTS.md:46-64]():
```bash
git config core.hooksPath .githooks
```

Sources: `[AGENTS.md:46-67]`

---

## Project Roadmap (`TODO.md`) and Licensing (`LICENSE`)

### Roadmap Tracking (`TODO.md`)
Planned improvements, technical debt, and architectural enhancements are tracked in `TODO.md` [TODO.md:1-13](). Key focus areas include network bandwidth profiling [TODO.md:3-4](), continuous batching prefill block mitigation [TODO.md:5](), offline model transfers without Hugging Face validation requirements [TODO.md:6](), and RDMA validation via `ibv_devinfo` [TODO.md:13]().

### Licensing (`LICENSE`)
The `exo` codebase is distributed under the **Apache License 2.0** [README.md:13](). All contributions must comply with license terms, retaining copyright notices and attribution requirements [LICENSE:1-125]().

Sources: `[TODO.md:1-28]`, `[LICENSE:1-125]`, `[README.md:13]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/shared/apply.py](src/exo/shared/apply.py)
- [src/exo/shared/constants.py](src/exo/shared/constants.py)
- [src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py](src/exo/shared/tests/test_apply/test_apply_task_lifecycle.py)
- [src/exo/shared/types/commands.py](src/exo/shared/types/commands.py)
- [src/exo/shared/types/common.py](src/exo/shared/types/common.py)
- [src/exo/shared/types/events.py](src/exo/shared/types/events.py)
- [src/exo/shared/types/state.py](src/exo/shared/types/state.py)
- [src/exo/shared/types/tasks.py](src/exo/shared/types/tasks.py)
- [src/exo/shared/types/worker/runners.py](src/exo/shared/types/worker/runners.py)

</details>



This page provides full technical definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **exo** distributed AI inference system. It details their implementation, data flow, key classes, and functions with precise code pointers.

---

## 1. Core System Entities

### Node
The top-level orchestrator that encapsulates all sub-services (Master, Worker, API, Election, Membership, and DownloadCoordinator) on a single machine. It manages the lifecycle of these components and coordinates their interaction through a local event router.
*   **Implementation**: `Node` class in [src/exo/main.py:37-50]().
*   **Key Function**: `Node.create` initializes the networking stack, configures storage paths, and registers mandatory topics [src/exo/main.py:53-67]().

### Master
The cluster-wide coordinator (at most one active per cluster). It is responsible for processing commands, indexing events, maintaining the global state snapshot, and generating execution/placement plans for workers.
*   **Implementation**: `Master` class in [src/exo/master/main.py:122-149]().
*   **Lifecycle**: Managed via the `Election` protocol and session management [src/exo/main.py:128-139]().

### Worker
The local execution manager on every node. It monitors the global state, identifies tasks assigned to its `NodeId`, manages `RunnerSupervisor` instances to execute inference, and runs the main planning loop.
*   **Implementation**: `Worker` class in [src/exo/worker/main.py:65-101]().
*   **Key Function**: `plan_step` loop which evaluates the current state against node resources to determine local tasks [src/exo/worker/main.py:112]().

### Runner
A dedicated execution component (typically a spawned subprocess) that performs the actual MLX inference or image generation. It maintains an explicit state machine (`RunnerIdle` through `RunnerReady`, `RunnerRunning`, and `RunnerFailed`) and communicates with the Worker via inter-process communication (IPC) channels.
*   **Implementation**: `Runner` class in [src/exo/worker/runner/runner.py:84-127]().
*   **Management**: Handled by `RunnerSupervisor`, which controls process isolation, stdio redirection, and task dispatching [src/exo/worker/main.py:62]().

### Instance
A running logical model representation across the cluster. An `Instance` defines which nodes and runners participate in executing a specific model shard topology (e.g., pipeline-parallel or tensor-parallel).
*   **Implementation**: `Instance` dataclass and union types in [src/exo/shared/types/worker/instances.py:1-65]().

### Deployment
A user-initiated persistent model intent that the cluster keeps running. A `Deployment` encapsulates a `DeploymentSpec`, deployment revisions, hold states, crash-loop windows, and maps directly to an active `Instance`.
*   **Implementation**: `Deployment` model and states in [src/exo/shared/types/deployments.py:1-40](), managed in [src/exo/master/deployments.py:1-80]().

Sources: [src/exo/main.py:37-67](), [src/exo/master/main.py:122-149](), [src/exo/worker/main.py:62-112](), [src/exo/shared/types/deployments.py:1-40]()

---

## 2. State & Messaging Concepts

### Event and Command
*   **Command**: An instruction sent by a client or node to the cluster (e.g., `CreateDeployment`, `TextGeneration`, `ResumeDeployment`). Commands are processed by the Master and turned into events. Defined in [src/exo/shared/types/commands.py:22-170]().
*   **Event**: An immutable fact or state transition emitted across the cluster (e.g., `InstanceCreated`, `TaskStatusUpdated`, `NodeTimedOut`). Events are wrapped as `IndexedEvent` objects with a globally unique monotonically increasing index (`idx`). Defined in [src/exo/shared/types/events.py:39-258]().

### State Snapshot
A complete serialization of the global cluster `State` at a given event index. Used when a new node joins or reconnects and requests the event log or state snapshot via `RequestEventLog`.
*   **Implementation**: `State` class in [src/exo/shared/types/state.py:31-79]().

### Namespace
A logical isolation boundary configured via CLI flags or environment variables to separate distinct clusters or testing environments running on the same physical network.
*   **Implementation**: Configured through constants and CLI parsing in [src/exo/shared/constants.py:1-28]().

### Wire Version
A strict compatibility version identifier used across the networking layer to ensure nodes running different software revisions do not corrupt the shared state or exchange incompatible serialization structures.
*   **Implementation**: Enforced via `wire.py`, `wire_versions.txt`, and schema validation.

### Quorum
The requirement for a minimum number of reachable nodes to participate in master election and split-brain resolution. Implemented via majority/minority checks in membership routing.
*   **Implementation**: Membership tracking in [src/exo/routing/membership.py]() and Rust networking in `rust/networking/src/membership.rs`.

### Tombstone
A historical record kept for deleted entities (such as removed deployments via `DeploymentRemoved`) to prevent them from resurrecting or being automatically redeployed after a master restart or network partition heal.
*   **Implementation**: `removed_deployments` mapping in [src/exo/shared/types/state.py:78]() and handling in [src/exo/shared/apply.py:122-123]().

Sources: [src/exo/shared/types/commands.py:22-170](), [src/exo/shared/types/events.py:39-258](), [src/exo/shared/types/state.py:31-79](), [src/exo/shared/apply.py:120-123]()

---

## 3. Model Placement & Sharding Concepts

### Shard
A partitioned subset of model weights and layers assigned to a specific node/runner for execution. Shards can be structured as pipeline shards (`PipelineShardMetadata`) or tensor shards (`TensorShardMetadata`).
*   **Implementation**: Shard metadata definitions in [src/exo/shared/types/worker/shards.py:1-60]().

### Cycle
A closed loop of interconnected nodes discovered in the physical network topology graph (especially via Thunderbolt bridges or high-speed links) that enables high-performance ring-based parallel execution.
*   **Implementation**: Topology cycle detection in [src/exo/shared/topology.py]() and state tracking (`thunderbolt_bridge_cycles`) in [src/exo/shared/types/state.py:67]().

### MlxRing and MlxJaccl
*   **MlxRing**: An execution instance type where model shards communicate sequentially or in a ring over standard TCP/IP networking or point-to-point links.
*   **MlxJaccl**: An execution instance type optimized for **RDMA** (Remote Direct Memory Access) and high-speed device fabrics (such as Apple Thunderbolt bridge networks) to bypass kernel TCP overhead.
*   **Implementation**: Instance creation and MLX backend setup in [src/exo/worker/engines/mlx/utils_mlx.py:1-150]().

### CFG Parallel
Classifier-Free Guidance (CFG) parallelism, a technique used in image generation pipelines (like FLUX) where conditional and unconditional prompt passes are split across available nodes or runners to accelerate sampling.
*   **Implementation**: `DistributedImageModel` and image generation pipelines in [src/exo/worker/engines/image/].

Sources: [src/exo/shared/types/state.py:67](), [src/exo/shared/types/worker/shards.py:1-60](), [src/exo/worker/engines/mlx/utils_mlx.py:1-150]()

---

## 4. Inference & Execution Concepts

### Prefill
The initial phase of LLM inference where the entire input token sequence (prompt) is processed in parallel to populate the Key-Value cache before token-by-token generation begins.
*   **Implementation**: Prefill execution logic in [src/exo/worker/engines/mlx/generator/generate.py:164]().

### KVPrefixCache
An optimization cache that stores and reuses computed Key-Value (KV) attention pairs for common prompt prefixes across multiple requests, avoiding redundant re-computation.
*   **Implementation**: Caching structures in [src/exo/worker/engines/mlx/generator/generate.py:44]().

### Model Card
A structured TOML-based or programmatic metadata definition describing a model's architecture, default parameters, layer counts, sizes, and family compatibility.
*   **Implementation**: `ModelCard` class and registry in [src/exo/shared/models/model_cards.py:1-160]().

### Membership States
The lifecycle states of nodes tracked by the membership subsystem: `Alive`, `Resuming`, `Suspect`, and `Gone`. These states determine reachability timers, timeouts, and when cluster shards should be re-placed.
*   **Implementation**: Membership states in [src/exo/routing/membership.py]() and `rust/networking/src/membership.rs`.

Sources: [src/exo/shared/models/model_cards.py:1-160](), [src/exo/worker/engines/mlx/generator/generate.py:44-164]()

---

## 5. System to Code Architecture Bridges

### Natural Language Request to Code Execution Mapping
The following diagram bridges user-facing terminology (API request, Master placement, Worker task) directly to code entities and file paths.

```mermaid
graph TD
    User[""User API Request""` /v1/chat/completions ] --> API[""API Router""` src/exo/api/main.py ]
    API -- ""Command Sender"" --> Command[""CreateDeployment Command""` src/exo/shared/types/commands.py ]
    Command -- ""COMMANDS Topic"" --> Master[""Master Coordinator""` src/exo/master/main.py ]
    
    subgraph "Master Processing"
        Master --> Placement[""Placement Engine""` src/exo/master/placement.py ]
        Placement --> Event[""InstanceCreated Event""` src/exo/shared/types/events.py ]
    end
    
    Event -- ""GLOBAL_EVENTS Topic"" --> Worker[""Worker Supervisor""` src/exo/worker/main.py ]
    
    subgraph "Worker Execution"
        Worker --> Plan[""Worker Plan Logic""` src/exo/worker/main.py:112 ]
        Plan --> Task[""LoadModel / CreateRunner Task""` src/exo/shared/types/tasks.py ]
        Task --> Supervisor[""RunnerSupervisor""` src/exo/worker/runner/runner.py ]
    end
    
    Supervisor -- ""IPC / Stdio"" --> Runner[""MLX Runner Process""` src/exo/worker/runner/runner.py ]
```
Sources: [src/exo/api/main.py](), [src/exo/master/main.py:122-149](), [src/exo/master/placement.py](), [src/exo/worker/main.py:65-112](), [src/exo/worker/runner/runner.py:84-127]()

### State Evolution and Event Sourcing Mapping
The following diagram illustrates how incoming network events update cluster state via the event application pipeline.

```mermaid
graph LR
    Wire[""Wire Protocol Stream""` src/exo/routing/ ] --> Router[""EventRouter""` src/exo/routing/event_router.py ]
    Router --> Indexed[""IndexedEvent""` src/exo/shared/types/events.py:255 ]
    
    subgraph "State Application"
        Indexed --> Apply[""event_apply()""` src/exo/shared/apply.py:100 ]
        Apply --> Match[""Pattern Match Event Type""` src/exo/shared/apply.py:102 ]
        Match --> NewState[""Updated State""` src/exo/shared/types/state.py:31 ]
    end
    
    NewState --> NodeState[""Node Memory / State Cache""` src/exo/main.py ]
```
Sources: [src/exo/routing/event_router.py:23](), [src/exo/shared/apply.py:100-193](), [src/exo/shared/types/state.py:31-79]()

---

## 6. Comprehensive Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Node** | Top-level orchestrator encapsulating worker, master, API, and networking services. | [src/exo/main.py:37-50]() |
| **Master** | Cluster-wide coordinator responsible for command processing and state indexing. | [src/exo/master/main.py:122-149]() |
| **Worker** | Local execution manager tracking global state and running tasks. | [src/exo/worker/main.py:65-101]() |
| **Runner** | Subprocess executing model inference with explicit state machine management. | [src/exo/worker/runner/runner.py:84-127]() |
| **Instance** | Logical model execution binding across participating nodes and runners. | [src/exo/shared/types/worker/instances.py:1-65]() |
| **Deployment** | Persistent user-initiated model intent mapped to active instances. | [src/exo/shared/types/deployments.py:1-40]() |
| **Shard** | Partitioned subset of model weights assigned to a node. | [src/exo/shared/types/worker/shards.py:1-60]() |
| **Cycle** | Closed loop of interconnected nodes in the topology graph. | [src/exo/shared/types/state.py:67]() |
| **Namespace** | Isolation boundary separating distinct clusters on the same network. | [src/exo/shared/constants.py:1-28]() |
| **Wire Version** | Protocol version identifier ensuring network node compatibility. | `wire_versions.txt` |
| **Quorum** | Minimum reachable node count required for master election and conflict resolution. | [src/exo/routing/membership.py]() |
| **Tombstone** | Historical record preventing deleted deployments from resurrecting. | [src/exo/shared/apply.py:122-123]() |
| **MlxRing** | Sequential or ring-based instance communication backend. | [src/exo/worker/engines/mlx/utils_mlx.py:1-150]() |
| **MlxJaccl** | RDMA and Thunderbolt-optimized low-latency communication backend. | [src/exo/worker/engines/mlx/utils_mlx.py:51-143]() |
| **RDMA** | Remote Direct Memory Access for high-speed cross-device memory transfers. | [src/exo/shared/types/profiling.py:50]() |
| **Prefill** | Initial parallel prompt token processing phase before token generation. | [src/exo/worker/engines/mlx/generator/generate.py:164]() |
| **KVPrefixCache** | Cache storing attention Key-Value pairs for repeated prompt prefixes. | [src/exo/worker/engines/mlx/generator/generate.py:44]() |
| **CFG parallel** | Classifier-Free Guidance parallelism distributing prompt passes across nodes. | [src/exo/worker/engines/image/]() |
| **Model Card** | TOML metadata describing model architecture, layers, and parameters. | [src/exo/shared/models/model_cards.py:1-160]() |
| **Event / Command** | Immutable state transition facts versus client control instructions. | [src/exo/shared/types/commands.py:22](), [src/exo/shared/types/events.py:39]() |
| **State Snapshot** | Full point-in-time serialization of global cluster state. | [src/exo/shared/types/state.py:31-79]() |
| **Membership states** | Node reachability states (`Alive`, `Resuming`, `Suspect`, `Gone`). | [src/exo/routing/membership.py]() |

Sources: [src/exo/main.py](), [src/exo/master/main.py](), [src/exo/worker/main.py](), [src/exo/shared/apply.py](), [src/exo/shared/types/state.py](), [src/exo/shared/models/model_cards.py]()