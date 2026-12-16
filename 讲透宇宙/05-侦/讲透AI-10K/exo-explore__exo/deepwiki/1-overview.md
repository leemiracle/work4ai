<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 1 Overview · fetched 2026-11-19 -->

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

