<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/cuckoo/config.py](core/cuckoo/config.py)
- [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2](core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2)
- [core/cuckoo/main.py](core/cuckoo/main.py)
- [core/cuckoo/nodeclient.py](core/cuckoo/nodeclient.py)
- [core/cuckoo/retriever.py](core/cuckoo/retriever.py)
- [core/cuckoo/runprocessing.py](core/cuckoo/runprocessing.py)
- [core/cuckoo/scheduler.py](core/cuckoo/scheduler.py)
- [core/cuckoo/startup.py](core/cuckoo/startup.py)
- [docs/mkdocs.yml](docs/mkdocs.yml)

</details>



This document provides a comprehensive overview of Cuckoo3, explaining its purpose, architecture, and core components. This overview serves as an entry point for understanding the system before diving into specific configuration and deployment topics.

For detailed installation instructions, see [Installation and Setup](#3). For configuration details, see [Configuration](#5). For information about using the web interface, see [User Interface Guide](#4).

## What is Cuckoo3

Cuckoo3 is an automated malware analysis sandbox system designed to analyze suspicious files and URLs in isolated virtual machine environments. It provides dynamic behavioral analysis by executing samples in controlled environments while monitoring their activities, network communications, and system interactions.

The system supports both standalone and distributed deployments, allowing organizations to scale analysis capacity across multiple nodes. Cuckoo3 can analyze various file types and URLs, providing comprehensive reports that include behavioral signatures, network traffic analysis, and extracted configurations.

**Sources:** [core/cuckoo/main.py:1-50](), [docs/mkdocs.yml:54-87]()

## System Architecture Overview

Cuckoo3 follows a modular architecture with distinct layers for user interaction, analysis orchestration, processing, and infrastructure management.

```mermaid
graph TB
    subgraph "User Interface Layer"
        WebUI["Web Interface"]
        WebAPI["Web API"] 
        CLI["CLI Interface"]
    end
    
    subgraph "Core Control Layer"
        StateController["StateController"]
        Scheduler["Scheduler"]
        TaskQueue["TaskQueue"]
    end
    
    subgraph "Processing Layer"
        ProcessingHandler["ProcessingWorkerHandler"]
        IdentWorkers["Identification Workers"]
        PreWorkers["Pre-processing Workers"] 
        PostWorkers["Post-processing Workers"]
    end
    
    subgraph "Execution Layer"
        NodeClients["Node Clients"]
        LocalNode["Local Node"]
        RemoteNodes["Remote Nodes"]
    end
    
    subgraph "Infrastructure Layer"
        Machinery["Machinery Managers"]
        VMs["Virtual Machines"]
        Storage["Storage System"]
    end
    
    WebUI --> WebAPI
    WebAPI --> StateController
    CLI --> StateController
    
    StateController --> Scheduler
    Scheduler --> TaskQueue
    StateController --> ProcessingHandler
    
    ProcessingHandler --> IdentWorkers
    ProcessingHandler --> PreWorkers
    ProcessingHandler --> PostWorkers
    
    Scheduler --> NodeClients
    NodeClients --> LocalNode
    NodeClients --> RemoteNodes
    
    LocalNode --> Machinery
    RemoteNodes --> Machinery
    Machinery --> VMs
    
    StateController --> Storage
    ProcessingHandler --> Storage
```

**Sources:** [core/cuckoo/startup.py:25-32](), [core/cuckoo/main.py:19-101]()

## Core Components

### CuckooCtx and Startup System

The `CuckooCtx` class serves as the central context object that coordinates all system components during startup and runtime. The startup system in [core/cuckoo/startup.py:1-430]() orchestrates the initialization of all subsystems.

```mermaid
graph LR
    subgraph "Core Context"
        CuckooCtx["CuckooCtx"]
        NodesTracker["nodes: NodesTracker"]
        StateController["state_controller: StateController"] 
        Scheduler["scheduler: Scheduler"]
        ProcessingHandler["processing_handler: ProcessingWorkerHandler"]
    end
    
    subgraph "Startup Functions"
        start_cuckoo["start_cuckoo()"]
        start_statecontroller["start_statecontroller()"]
        start_processing_handler["start_processing_handler()"]
        make_scheduler["make_scheduler()"]
        start_localnode["start_localnode()"]
    end
    
    start_cuckoo --> CuckooCtx
    start_statecontroller --> StateController
    start_processing_handler --> ProcessingHandler
    make_scheduler --> Scheduler
    start_localnode --> NodesTracker
```

**Sources:** [core/cuckoo/startup.py:25-32](), [core/cuckoo/startup.py:384-429]()

### State Management and Workflow Control

The `StateController` manages analysis states and coordinates workflow transitions. The `Scheduler` handles task assignment to available nodes and machines.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `StateController` | Analysis lifecycle management | `track_new_analyses()`, `set_remote()` |
| `Scheduler` | Task-to-node assignment | `assign_work()`, `queue_task()` |
| `TaskQueue` | Persistent task storage | `queue_task()`, `get_unscheduled_tasks()` |

**Sources:** [core/cuckoo/startup.py:61-83](), [core/cuckoo/scheduler.py:204-425]()

### Processing Pipeline

The processing system uses dedicated worker processes for different analysis stages:

```mermaid
graph TB
    subgraph "Processing Stages"
        Identification["Identification Stage"]
        PreProcessing["Pre-processing Stage"]
        PostProcessing["Post-processing Stage"]
    end
    
    subgraph "Worker Types"
        IdentWorker["identification workers"]
        PreWorker["pre workers"] 
        PostWorker["post workers"]
    end
    
    subgraph "Plugin System"
        IdentPlugins["identification plugins"]
        PrePlugins["pre plugins"]
        PostPlugins["post plugins + eventconsumer plugins"]
    end
    
    Identification --> IdentWorker
    PreProcessing --> PreWorker
    PostProcessing --> PostWorker
    
    IdentWorker --> IdentPlugins
    PreWorker --> PrePlugins
    PostWorker --> PostPlugins
```

**Sources:** [core/cuckoo/runprocessing.py:55-72](), [core/cuckoo/runprocessing.py:289-318]()

## Analysis Workflow

The analysis workflow progresses through distinct phases, each handled by specialized processing workers:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "StateController" as SC
    participant "ProcessingHandler" as PH
    participant "Scheduler" as Sched
    participant "NodeClient" as NC
    participant "Machinery" as Mach
    
    User->>SC: "Submit file/URL"
    SC->>PH: "Queue identification work"
    PH->>SC: "Identification complete"
    SC->>PH: "Queue pre-processing"
    PH->>SC: "Pre-processing complete"
    SC->>Sched: "Queue dynamic analysis task"
    Sched->>NC: "Assign task to node"
    NC->>Mach: "Start VM and execute"
    Mach->>NC: "Analysis complete"
    NC->>SC: "Task finished"
    SC->>PH: "Queue post-processing"
    PH->>SC: "Analysis complete"
```

**Sources:** [core/cuckoo/scheduler.py:86-147](), [core/cuckoo/runprocessing.py:305-314]()

## Distributed Architecture

Cuckoo3 supports distributed deployments where a controller node coordinates multiple analysis nodes:

```mermaid
graph TB
    subgraph "Controller Node"
        MainController["Main Controller"]
        StateCtrl["StateController"]
        MainScheduler["Scheduler"] 
        ResultRetriever["ResultRetriever"]
    end
    
    subgraph "Analysis Node 1"
        LocalNode1["LocalNodeClient"]
        NodeAPI1["Node API"]
        Machinery1["Machinery"]
    end
    
    subgraph "Analysis Node 2" 
        RemoteNode1["RemoteNodeClient"]
        NodeAPI2["Node API"]
        Machinery2["Machinery"]
    end
    
    MainController --> StateCtrl
    MainController --> MainScheduler
    MainController --> ResultRetriever
    
    MainScheduler --> LocalNode1
    MainScheduler --> RemoteNode1
    
    LocalNode1 --> NodeAPI1
    RemoteNode1 --> NodeAPI2
    
    NodeAPI1 --> Machinery1
    NodeAPI2 --> Machinery2
    
    ResultRetriever --> RemoteNode1
```

The system distinguishes between two deployment modes:
- **Standalone mode**: Single node with `LocalNodeClient` managing local machinery
- **Distributed mode**: Controller node with multiple `RemoteNodeClient` instances connecting to remote analysis nodes

**Sources:** [core/cuckoo/startup.py:297-352](), [core/cuckoo/nodeclient.py:251-662](), [core/cuckoo/retriever.py:151-289]()

## Configuration System

Cuckoo3 uses a centralized configuration system with YAML files and type validation:

| Configuration File | Purpose |
|-------------------|---------|
| `cuckoo.yaml` | Core system settings, machinery, networking |
| `distributed.yaml` | Remote node configuration |
| `analysissettings.yaml` | Analysis defaults and limits |

The configuration system in [core/cuckoo/config.py:9-102]() provides type-safe configuration loading with constraint validation.

**Sources:** [core/cuckoo/config.py:30-102](), [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2:1-78]()

## Integration Points

Cuckoo3 integrates with external systems for enhanced capabilities:

- **Elasticsearch**: Analysis result indexing and search
- **MISP**: Threat intelligence integration  
- **IntelMQ**: Security event processing
- **Network Routing**: Dynamic network route management via rooter socket

**Sources:** [core/cuckoo/startup.py:354-381](), [core/cuckoo/config.py:42-47]()

This overview establishes the foundational understanding needed to work with Cuckoo3. The following sections of this documentation provide detailed information about installation, configuration, and operation of each component described here.

---

