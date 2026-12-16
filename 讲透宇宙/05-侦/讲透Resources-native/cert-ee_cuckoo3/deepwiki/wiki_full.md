# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/analyses.py](common/cuckoo/common/analyses.py)
- [common/cuckoo/common/db.py](common/cuckoo/common/db.py)
- [common/cuckoo/common/guest.py](common/cuckoo/common/guest.py)
- [common/cuckoo/common/ipc.py](common/cuckoo/common/ipc.py)
- [common/cuckoo/common/machines.py](common/cuckoo/common/machines.py)
- [common/cuckoo/common/node.py](common/cuckoo/common/node.py)
- [common/cuckoo/common/storage.py](common/cuckoo/common/storage.py)
- [common/cuckoo/common/strictcontainer.py](common/cuckoo/common/strictcontainer.py)
- [common/cuckoo/common/submit.py](common/cuckoo/common/submit.py)
- [common/cuckoo/common/task.py](common/cuckoo/common/task.py)
- [common/cuckoo/common/taskflow.py](common/cuckoo/common/taskflow.py)
- [core/cuckoo/config.py](core/cuckoo/config.py)
- [core/cuckoo/control.py](core/cuckoo/control.py)
- [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2](core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2)
- [core/cuckoo/main.py](core/cuckoo/main.py)
- [core/cuckoo/nodeclient.py](core/cuckoo/nodeclient.py)
- [core/cuckoo/retriever.py](core/cuckoo/retriever.py)
- [core/cuckoo/runprocessing.py](core/cuckoo/runprocessing.py)
- [core/cuckoo/scheduler.py](core/cuckoo/scheduler.py)
- [core/cuckoo/startup.py](core/cuckoo/startup.py)

</details>



## Purpose and Scope

This document describes the technical architecture of Cuckoo3's core analysis engine, focusing on the orchestration components, data flow, and distributed execution model. It covers the main system components responsible for managing analysis workflows from submission through completion, including state management, task scheduling, processing pipelines, and node coordination.

For information about the web interface architecture and API design, see [Web Interface Architecture](#2.2). For details about the processing pipeline internals and analysis stages, see [Processing Pipeline](#2.3). For storage and data persistence patterns, see [Storage and Data Management](#2.4).

## System Overview

Cuckoo3 follows a distributed architecture where a central controller coordinates analysis workflow across multiple processing nodes. The system is built around event-driven state management with asynchronous task execution.

### Core Architecture Overview

```mermaid
graph TB
    subgraph "Controller Process"
        CuckooCtx["CuckooCtx<br/>main context"]
        StateController["StateController<br/>analysis workflow"]
        Scheduler["Scheduler<br/>task distribution"]
        ProcessingHandler["ProcessingWorkerHandler<br/>worker management"]
    end
    
    subgraph "Data Layer"
        Database[("SQLite Database<br/>analyses, tasks, targets")]
        CWD["Cuckoo Working Directory<br/>analysis files, configs"]
        TaskQueue[("TaskQueue DB<br/>pending tasks")]
    end
    
    subgraph "Processing Workers"
        IdentWorker["identification worker<br/>WorkReceiver"]
        PreWorker["pre worker<br/>WorkReceiver"] 
        PostWorker["post worker<br/>WorkReceiver"]
    end
    
    subgraph "Node Management"
        NodesTracker["NodesTracker<br/>node coordination"]
        LocalNode["LocalNodeClient<br/>local execution"]
        RemoteNodes["RemoteNodeClient[]<br/>distributed nodes"]
    end
    
    subgraph "Communication"
        UnixSockets["Unix Socket IPC<br/>ReaderWriter"]
        ResultRetriever["ResultRetriever<br/>result collection"]
    end
    
    CuckooCtx --> StateController
    CuckooCtx --> Scheduler
    CuckooCtx --> ProcessingHandler
    CuckooCtx --> NodesTracker
    
    StateController --> Database
    StateController --> CWD
    StateController --> UnixSockets
    
    Scheduler --> TaskQueue
    Scheduler --> NodesTracker
    
    ProcessingHandler --> IdentWorker
    ProcessingHandler --> PreWorker  
    ProcessingHandler --> PostWorker
    
    NodesTracker --> LocalNode
    NodesTracker --> RemoteNodes
    
    ResultRetriever --> RemoteNodes
    ResultRetriever --> CWD
```

Sources: [core/cuckoo/startup.py:25-32](), [core/cuckoo/control.py:499-517](), [core/cuckoo/scheduler.py:22-27](), [core/cuckoo/runprocessing.py:289-303]()

## Core Orchestration Components

The system's orchestration is built around three primary components that coordinate analysis execution.

### CuckooCtx - Central Context

The `CuckooCtx` class serves as the central coordination point, maintaining references to all major system components:

| Component | Type | Purpose |
|-----------|------|---------|
| `nodes` | `NodesTracker` | Manages distributed node coordination |
| `scheduler` | `Scheduler` | Handles task distribution and scheduling |
| `state_controller` | `StateController` | Manages analysis state transitions |
| `processing_handler` | `ProcessingWorkerHandler` | Coordinates processing workers |

```mermaid
graph LR
    CuckooCtx["CuckooCtx"] --> NodesTracker["NodesTracker<br/>node management"]
    CuckooCtx --> Scheduler["Scheduler<br/>task scheduling"]
    CuckooCtx --> StateController["StateController<br/>state management"]
    CuckooCtx --> ProcessingHandler["ProcessingWorkerHandler<br/>worker coordination"]
    
    NodesTracker --> NodeInfos["NodeInfos<br/>machine capabilities"]
    Scheduler --> TaskQueue["TaskQueue<br/>pending work"]
    StateController --> UnixSocketServer["UnixSocketServer<br/>IPC communication"]
    ProcessingHandler --> WorkReceiver["WorkReceiver[]<br/>processing workers"]
```

Sources: [core/cuckoo/startup.py:25-32](), [core/cuckoo/startup.py:328-329]()

### StateController - Analysis Workflow Management

The `StateController` manages analysis state transitions through Unix socket communication. It implements the core analysis workflow orchestration:

**Key Methods:**
- `track_new_analyses()` - Discovers untracked analyses for processing
- `work_done()` - Handles completion of processing stages  
- `work_failed()` - Manages processing failures
- `task_done()` / `task_failed()` - Handles task execution completion

**State Transition Handlers:**
- `handle_identification_done()` - Processes identification results
- `handle_pre_done()` - Manages pre-analysis completion  
- `handle_post_done()` - Handles post-analysis processing
- `handle_manual_done()` - Processes manual analysis settings

```mermaid
graph TD
    StateController["StateController<br/>UnixSocketServer"] --> StateWorkers["StateControllerWorker[]<br/>threaded handlers"]
    StateController --> AnalysisLocker["_AnalysisLocker<br/>concurrency control"]
    
    StateWorkers --> WorkTracker["_WorkTracker<br/>analysis context"]
    WorkTracker --> Analysis["Analysis<br/>strictcontainer"]
    WorkTracker --> Task["Task<br/>strictcontainer"]
    
    StateController --> SubjectHandlers["subject_handler dict"]
    SubjectHandlers --> TrackNew["tracknew"]
    SubjectHandlers --> WorkDone["workdone"] 
    SubjectHandlers --> WorkFail["workfail"]
    SubjectHandlers --> TaskDone["taskrundone"]
    SubjectHandlers --> TaskFail["taskrunfailed"]
```

Sources: [core/cuckoo/control.py:499-517](), [core/cuckoo/control.py:509-517](), [core/cuckoo/control.py:434-464]()

### Scheduler - Task Distribution

The `Scheduler` coordinates task distribution across available nodes using a priority-based queueing system:

**Core Components:**
- `TaskQueue` - SQLite-backed persistent task queue
- `NodesTracker` - Manages node availability and capabilities  
- `TaskStarter` - Threaded task assignment to nodes

```mermaid
graph TB
    Scheduler["Scheduler"] --> TaskQueue["TaskQueue<br/>SQLite database"]
    Scheduler --> NodesTracker["NodesTracker<br/>node management"]
    Scheduler --> TaskStarter["TaskStarter<br/>assignment thread"]
    
    TaskQueue --> QueuedTask["QueuedTask<br/>pending execution"]
    NodesTracker --> NodeClient["NodeClient<br/>local/remote"]
    TaskStarter --> StartableTask["StartableTask<br/>assigned work"]
    
    StartableTask --> Machine["Machine<br/>allocated resource"]
    StartableTask --> ErrorTracker["ErrorTracker<br/>error handling"]
```

Sources: [core/cuckoo/scheduler.py:22-84](), [core/cuckoo/scheduler.py:149-197](), [core/cuckoo/scheduler.py:86-147]()

## Analysis Workflow

The analysis workflow follows a strict state machine pattern with well-defined transitions between processing stages.

### Analysis State Transitions

```mermaid
stateDiagram-v2
    [*] --> UNTRACKED: analysis created
    UNTRACKED --> PENDING_IDENTIFICATION: tracked by StateController
    PENDING_IDENTIFICATION --> WAITING_MANUAL: manual analysis
    PENDING_IDENTIFICATION --> PENDING_PRE: identification complete
    PENDING_IDENTIFICATION --> NO_SELECTED: no target identified
    PENDING_PRE --> TASKS_PENDING: pre-processing complete
    TASKS_PENDING --> FINISHED: all tasks complete
    WAITING_MANUAL --> PENDING_PRE: manual settings applied
    PENDING_IDENTIFICATION --> FATAL_ERROR: processing failed
    PENDING_PRE --> FATAL_ERROR: processing failed
    TASKS_PENDING --> FATAL_ERROR: task creation failed
    FINISHED --> [*]
    FATAL_ERROR --> [*]
    NO_SELECTED --> [*]
```

**State Definitions (from `analyses.py`):**
- `UNTRACKED` - Analysis created but not yet tracked in database
- `PENDING_IDENTIFICATION` - Queued for target identification  
- `WAITING_MANUAL` - Awaiting manual configuration
- `PENDING_PRE` - Queued for pre-analysis processing
- `TASKS_PENDING` - Tasks created and pending execution
- `FINISHED` - All tasks completed successfully
- `FATAL_ERROR` - Unrecoverable error occurred
- `NO_SELECTED` - No execution target was selected

Sources: [common/cuckoo/common/analyses.py:43-82](), [core/cuckoo/control.py:76-118](), [core/cuckoo/control.py:121-187]()

### Task Execution Flow

```mermaid
sequenceDiagram
    participant Sub as "Submission"
    participant SC as "StateController" 
    participant PH as "ProcessingHandler"
    participant S as "Scheduler"
    participant N as "NodeClient"
    participant M as "Machine"
    
    Sub->>SC: analysis created
    SC->>PH: queue identification
    PH->>SC: identification complete
    SC->>PH: queue pre-processing  
    PH->>SC: pre-processing complete
    SC->>S: create tasks
    S->>N: assign task to node
    N->>M: start machine
    N->>M: execute analysis
    M->>N: results ready
    N->>SC: task complete
    SC->>PH: queue post-processing
    PH->>SC: post-processing complete
    SC->>SC: mark analysis finished
```

Sources: [core/cuckoo/control.py:58-74](), [core/cuckoo/control.py:121-187](), [core/cuckoo/scheduler.py:247-295]()

## Data Management Architecture

Cuckoo3 uses a hybrid storage approach combining SQLite for metadata and a hierarchical file system for analysis artifacts.

### Storage Architecture

```mermaid
graph TB
    subgraph "Database Layer"
        DBMS["DBMS<br/>SQLite connection"]
        Analysis_Table["Analysis table<br/>metadata, state"]
        Task_Table["Task table<br/>execution info"]
        Target_Table["Target table<br/>submission details"]
    end
    
    subgraph "File System"
        CWD["cuckoocwd<br/>working directory"]
        StorageDirs["StorageDirs<br/>analyses, binaries"]
        AnalysisPaths["AnalysisPaths<br/>per-analysis structure"]
        TaskPaths["TaskPaths<br/>per-task artifacts"]
    end
    
    subgraph "Data Containers"
        Analysis_SC["Analysis<br/>StrictContainer"]
        Task_SC["Task<br/>StrictContainer"]
        Settings["Settings<br/>StrictContainer"]
        Errors["Errors<br/>StrictContainer"]
    end
    
    DBMS --> Analysis_Table
    DBMS --> Task_Table  
    DBMS --> Target_Table
    
    CWD --> StorageDirs
    StorageDirs --> AnalysisPaths
    AnalysisPaths --> TaskPaths
    
    Analysis_SC --> Analysis_Table
    Task_SC --> Task_Table
    Analysis_SC --> AnalysisPaths
    Task_SC --> TaskPaths
```

**Directory Structure:**
```
$CWD/
├── storage/
│   ├── analyses/
│   │   └── YYYYMMDD/
│   │       └── XXXXXX/          # analysis_id
│   │           ├── analysis.json
│   │           ├── identification.json  
│   │           ├── pre.json
│   │           └── task_N/
│   │               ├── task.json
│   │               ├── report.json
│   │               └── ...
│   ├── binaries/               # deduplicated by SHA256
│   └── untracked/             # newly created analyses
```

Sources: [common/cuckoo/common/storage.py:96-136](), [common/cuckoo/common/storage.py:415-580](), [common/cuckoo/common/db.py:44-126]()

### StrictContainer Data Model

Cuckoo3 uses `StrictContainer` classes for type-safe data serialization with automatic validation:

```mermaid
classDiagram
    class StrictContainer {
        +FIELDS dict
        +ALLOW_EMPTY tuple
        +check_constraints()
        +to_file()
        +from_file()
        +to_dict()
    }
    
    class Analysis {
        +id str
        +state str
        +settings Settings
        +submitted SubmittedFile|SubmittedURL
        +target TargetFile|TargetURL
        +tasks list
        +update_task()
        +update_from_report()
    }
    
    class Task {
        +id str
        +analysis_id str
        +state str
        +platform str
        +machine_tags list
        +errors Errors
    }
    
    class Settings {
        +timeout int
        +priority int
        +platforms list[Platform]
        +route Route
        +options dict
    }
    
    StrictContainer <|-- Analysis
    StrictContainer <|-- Task
    StrictContainer <|-- Settings
    Analysis --> Settings
    Task --> Errors
```

Sources: [common/cuckoo/common/strictcontainer.py:58-294](), [common/cuckoo/common/strictcontainer.py:447-476](), [common/cuckoo/common/strictcontainer.py:384-412]()

## Distributed Architecture

Cuckoo3 supports distributed analysis execution across multiple nodes, coordinated through a central controller.

### Node Management

```mermaid
graph TB
    subgraph "Controller Node"
        NodesTracker["NodesTracker<br/>coordination"]
        NodeInfos["NodeInfos<br/>capabilities cache"]
        ResultRetriever["ResultRetriever<br/>result collection"]
    end
    
    subgraph "Local Node"
        LocalNodeClient["LocalNodeClient<br/>same-process"]
        LocalNode["Node<br/>local execution"]
        LocalMachines["MachinesList<br/>local machines"]
    end
    
    subgraph "Remote Nodes"
        RemoteNodeClient["RemoteNodeClient<br/>API communication"]
        NodeAPIClient["NodeAPIClient<br/>HTTP client"]
        NodeEventReader["NodeEventReader<br/>event streaming"]
    end
    
    NodesTracker --> LocalNodeClient
    NodesTracker --> RemoteNodeClient
    NodesTracker --> NodeInfos
    
    LocalNodeClient --> LocalNode
    LocalNode --> LocalMachines
    
    RemoteNodeClient --> NodeAPIClient
    RemoteNodeClient --> NodeEventReader
    ResultRetriever --> NodeAPIClient
```

**Node Communication Patterns:**

| Component | Communication | Purpose |
|-----------|---------------|---------|
| `LocalNodeClient` | Direct method calls | Same-process execution |
| `RemoteNodeClient` | HTTP API + WebSocket events | Distributed coordination |
| `NodeEventReader` | Async event streaming | Real-time status updates |
| `ResultRetriever` | HTTP download | Artifact collection |

Sources: [core/cuckoo/nodeclient.py:26-79](), [core/cuckoo/scheduler.py:22-84](), [core/cuckoo/retriever.py:25-83]()

### Inter-Process Communication

Cuckoo3 uses Unix domain sockets for local IPC with a custom JSON messaging protocol:

```mermaid
graph TB
    subgraph "IPC Infrastructure"
        UnixSocketServer["UnixSocketServer<br/>base server class"]
        ReaderWriter["ReaderWriter<br/>JSON protocol"]
        UnixSocketPaths["UnixSocketPaths<br/>socket locations"]
    end
    
    subgraph "Socket Servers"
        StateController_Socket["StateController<br/>statecontroller.sock"]
        TaskRunner_Socket["TaskRunner<br/>taskrunner.sock"]
        MachineryManager_Socket["MachineryManager<br/>machinerymanager.sock"]
        ResultServer_Socket["ResultServer<br/>resultserver.sock"]
    end
    
    subgraph "Socket Clients"
        StateControllerClient["StateControllerClient"]
        MachineryManagerClient["MachineryManagerClient"]
        ResultRetrieverClient["ResultRetrieverClient"]
    end
    
    UnixSocketServer --> StateController_Socket
    UnixSocketServer --> TaskRunner_Socket
    UnixSocketServer --> MachineryManager_Socket
    UnixSocketServer --> ResultServer_Socket
    
    ReaderWriter --> StateController_Socket
    ReaderWriter --> TaskRunner_Socket
    
    StateControllerClient --> StateController_Socket
    MachineryManagerClient --> MachineryManager_Socket
    ResultRetrieverClient --> ResultServer_Socket
```

**Socket Protocol:**
- Line-delimited JSON messages
- Bi-directional communication
- Subject-based message routing
- Automatic connection tracking

Sources: [common/cuckoo/common/ipc.py:111-247](), [common/cuckoo/common/storage.py:701-729](), [core/cuckoo/control.py:589-614]()

## Processing Pipeline

The processing pipeline consists of specialized worker processes that handle different analysis stages.

### Worker Architecture

```mermaid
graph TB
    subgraph "ProcessingWorkerHandler"
        WorkerHandler["ProcessingWorkerHandler<br/>worker coordination"]
        WorkQueues["work queues<br/>identification, pre, post"]
        WorkerProcesses["worker processes<br/>multiprocessing"]
    end
    
    subgraph "Worker Process"
        WorkReceiver["WorkReceiver<br/>UnixSocketServer"]
        PluginLoader["Plugin Loader<br/>enumerate_plugins()"]
        ProcessingRunner["ProcessingRunner<br/>execution context"]
    end
    
    subgraph "Plugin Types"
        Processors["Processor<br/>analysis logic"]
        Reporters["Reporter<br/>result output"]
        EventConsumers["EventConsumer<br/>log processing"]
    end
    
    WorkerHandler --> WorkQueues
    WorkerHandler --> WorkerProcesses
    WorkerProcesses --> WorkReceiver
    WorkReceiver --> PluginLoader
    WorkReceiver --> ProcessingRunner
    
    PluginLoader --> Processors
    PluginLoader --> Reporters  
    PluginLoader --> EventConsumers
```

**Worker Types:**
- **Identification Workers** - File type detection, target selection
- **Pre Workers** - Static analysis, platform determination  
- **Post Workers** - Result processing, signature matching, reporting

**Plugin Categories:**
```python
PLUGINS = {
    "identification": {
        "processing": ("cuckoo.processing.identification", Processor),
        "reporting": ("cuckoo.processing.reporting", Reporter)
    },
    "pre": {
        "processing": ("cuckoo.processing.pre", Processor), 
        "reporting": ("cuckoo.processing.reporting", Reporter)
    },
    "post": {
        "eventconsuming": ("cuckoo.processing.post.eventconsumer", EventConsumer),
        "processing": ("cuckoo.processing.post", Processor),
        "reporting": ("cuckoo.processing.reporting", Reporter)
    }
}
```

Sources: [core/cuckoo/runprocessing.py:289-327](), [core/cuckoo/runprocessing.py:51-72](), [core/cuckoo/runprocessing.py:127-176]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/analyses.py](common/cuckoo/common/analyses.py)
- [common/cuckoo/common/guest.py](common/cuckoo/common/guest.py)
- [common/cuckoo/common/ipc.py](common/cuckoo/common/ipc.py)
- [common/cuckoo/common/strictcontainer.py](common/cuckoo/common/strictcontainer.py)
- [common/cuckoo/common/task.py](common/cuckoo/common/task.py)
- [common/cuckoo/common/taskflow.py](common/cuckoo/common/taskflow.py)
- [core/cuckoo/config.py](core/cuckoo/config.py)
- [core/cuckoo/control.py](core/cuckoo/control.py)
- [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2](core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2)
- [core/cuckoo/main.py](core/cuckoo/main.py)
- [core/cuckoo/nodeclient.py](core/cuckoo/nodeclient.py)
- [core/cuckoo/retriever.py](core/cuckoo/retriever.py)
- [core/cuckoo/runprocessing.py](core/cuckoo/runprocessing.py)
- [core/cuckoo/scheduler.py](core/cuckoo/scheduler.py)
- [core/cuckoo/startup.py](core/cuckoo/startup.py)

</details>



The Core Engine is the central orchestration system of Cuckoo3 that coordinates analysis workflows, manages system state, schedules tasks, and handles distributed execution. It serves as the backbone that ties together all other components including the web interface, processing pipeline, and infrastructure layers. For information about the user-facing web interface, see [Web Interface Architecture](#2.2). For details about the analysis processing stages, see [Processing Pipeline](#2.3).

## Architecture Overview

The Core Engine consists of several interconnected components that work together to manage the complete analysis lifecycle:

### Core Engine Component Architecture

```mermaid
graph TB
    subgraph "Core Orchestration"
        CuckooCtx["CuckooCtx<br/>• Main system context<br/>• Component coordination<br/>• Startup orchestration"]
        StateController["StateController<br/>• Analysis state management<br/>• Workflow transitions<br/>• Event handling"]
        Scheduler["Scheduler<br/>• Task scheduling<br/>• Resource allocation<br/>• Work distribution"]
    end
    
    subgraph "Processing Management"
        ProcessingHandler["ProcessingWorkerHandler<br/>• Worker lifecycle<br/>• Plugin execution<br/>• Stage coordination"]
        Workers["Processing Workers<br/>• identification<br/>• pre<br/>• post"]
    end
    
    subgraph "Node Infrastructure"
        NodesTracker["NodesTracker<br/>• Node availability<br/>• Machine tracking<br/>• Resource monitoring"]
        NodeClient["NodeClient<br/>• Remote node interface<br/>• Task assignment<br/>• Result retrieval"]
    end
    
    subgraph "Data Management"
        AnalysisManager["Analysis Management<br/>• State tracking<br/>• Lifecycle control<br/>• Database sync"]
        TaskManager["Task Management<br/>• Task creation<br/>• Resource allocation<br/>• Status tracking"]
    end
    
    CuckooCtx --> StateController
    CuckooCtx --> Scheduler
    CuckooCtx --> ProcessingHandler
    CuckooCtx --> NodesTracker
    
    StateController --> ProcessingHandler
    StateController --> AnalysisManager
    StateController --> TaskManager
    
    Scheduler --> NodesTracker
    Scheduler --> NodeClient
    Scheduler --> TaskManager
    
    ProcessingHandler --> Workers
    NodesTracker --> NodeClient
```

Sources: [core/cuckoo/startup.py:25-32](), [core/cuckoo/control.py:499-518](), [core/cuckoo/scheduler.py:204-220](), [core/cuckoo/runprocessing.py:289-304]()

## Startup and System Initialization

The Core Engine initialization follows a carefully orchestrated sequence managed by the `CuckooCtx` class and startup functions:

### System Startup Flow

```mermaid
sequenceDiagram
    participant Main as main()
    participant Startup as start_cuckoo()
    participant Ctx as CuckooCtx
    participant StateCtrl as StateController
    participant ProcHandler as ProcessingWorkerHandler
    participant Sched as Scheduler
    participant Nodes as NodesTracker
    
    Main->>Startup: Initialize system
    Startup->>Ctx: Create CuckooCtx
    Startup->>ProcHandler: start_processing_handler()
    ProcHandler->>ProcHandler: Start worker processes
    Startup->>StateCtrl: start_statecontroller()
    StateCtrl->>StateCtrl: Create unix socket
    StateCtrl->>StateCtrl: Start worker threads
    Startup->>Sched: make_scheduler()
    Startup->>Nodes: Initialize node tracking
    Startup->>Sched: Start scheduling loop
```

The `CuckooCtx` class serves as the central coordination point, containing references to all major subsystems:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `nodes` | Node and machine tracking | `add_node()`, `find_available()` |
| `scheduler` | Task scheduling and queuing | `queue_task()`, `assign_work()` |
| `state_controller` | Analysis workflow management | `work_done()`, `work_failed()` |
| `processing_handler` | Processing stage coordination | `identify()`, `pre_analysis()`, `post_analysis()` |

Sources: [core/cuckoo/startup.py:25-32](), [core/cuckoo/main.py:77-101](), [core/cuckoo/startup.py:384-429]()

## State Controller and Workflow Management

The `StateController` is the core component responsible for managing analysis workflows and state transitions. It operates as a Unix socket server that receives state change notifications and coordinates the next steps in the analysis pipeline.

### State Controller Architecture

```mermaid
graph TB
    subgraph "State Controller Core"
        StateController["StateController<br/>UnixSocketServer"]
        WorkQueue["work_queue<br/>Queue[_WorkTracker]"]
        Workers["StateControllerWorker[]<br/>NUM_STATE_CONTROLLER_WORKERS=6"]
    end
    
    subgraph "Work Tracking"
        WorkTracker["_WorkTracker<br/>• analysis_id<br/>• task_id<br/>• analysis lock<br/>• error tracking"]
        AnalysisLocker["_AnalysisLocker<br/>• Thread-safe locking<br/>• Prevents race conditions"]
    end
    
    subgraph "Handler Functions"
        IdentHandler["handle_identification_done()<br/>• Target selection<br/>• Platform determination<br/>• State transition"]
        PreHandler["handle_pre_done()<br/>• Task creation<br/>• Resource allocation<br/>• Queue tasks"]
        PostHandler["handle_post_done()<br/>• Score updates<br/>• Final state<br/>• Cleanup"]
    end
    
    StateController --> WorkQueue
    WorkQueue --> Workers
    Workers --> WorkTracker
    WorkTracker --> AnalysisLocker
    
    Workers --> IdentHandler
    Workers --> PreHandler
    Workers --> PostHandler
```

The state controller handles several key workflow transitions:

### Analysis State Transitions

| State | Handler Function | Next State | Actions |
|-------|------------------|------------|---------|
| `PENDING_IDENTIFICATION` | `handle_identification_done()` | `PENDING_PRE` or `NO_SELECTED` | Target validation, platform setup |
| `PENDING_PRE` | `handle_pre_done()` | `TASKS_PENDING` | Task creation, resource checking |
| `PENDING_POST` | `handle_post_done()` | `REPORTED` | Score updates, cleanup |

Sources: [core/cuckoo/control.py:499-646](), [core/cuckoo/control.py:76-119](), [core/cuckoo/control.py:121-187](), [core/cuckoo/control.py:217-249]()

## Processing Worker Management

The `ProcessingWorkerHandler` manages dedicated worker processes that execute the actual analysis processing stages. Each worker type handles specific phases of the analysis pipeline.

### Processing Worker Architecture

```mermaid
graph TB
    subgraph "Worker Handler"
        ProcHandler["ProcessingWorkerHandler<br/>Thread"]
        WorkQueues["Work Queues<br/>• identification[]<br/>• pre[]<br/>• post[]"]
        ConnectedWorkers["connected_workers<br/>Dict[sock, worker_info]"]
    end
    
    subgraph "Worker Processes"
        IdentWorker["Identification Worker<br/>WorkReceiver Process"]
        PreWorker["Pre Worker<br/>WorkReceiver Process"]
        PostWorker["Post Worker<br/>WorkReceiver Process"]
    end
    
    subgraph "Plugin System"
        Processors["Processing Plugins<br/>• identification<br/>• pre<br/>• post"]
        Reporters["Reporting Plugins<br/>• elasticsearch<br/>• misp<br/>• custom"]
    end
    
    ProcHandler --> WorkQueues
    ProcHandler --> ConnectedWorkers
    ConnectedWorkers --> IdentWorker
    ConnectedWorkers --> PreWorker
    ConnectedWorkers --> PostWorker
    
    IdentWorker --> Processors
    PreWorker --> Processors
    PostWorker --> Processors
    
    IdentWorker --> Reporters
    PreWorker --> Reporters
    PostWorker --> Reporters
```

### Worker Communication Flow

```mermaid
sequenceDiagram
    participant Handler as ProcessingWorkerHandler
    participant Worker as WorkReceiver
    participant StateCtrl as StateController
    
    Handler->>Worker: Send analysis job
    Worker->>Worker: Load plugins
    Worker->>Worker: Execute processing
    Worker->>Handler: Report state (FINISHED/WORK_FAIL)
    Handler->>StateCtrl: work_done() / work_failed()
    StateCtrl->>StateCtrl: Trigger next workflow stage
```

The worker configuration is managed through the `_max_workers` dictionary, with separate counts for each processing stage:

- **Identification workers**: File type detection and target selection
- **Pre workers**: Static analysis and task preparation  
- **Post workers**: Result processing and reporting

Sources: [core/cuckoo/runprocessing.py:289-327](), [core/cuckoo/runprocessing.py:51-88](), [core/cuckoo/runprocessing.py:530-585]()

## Task Scheduling and Resource Management

The `Scheduler` component manages task distribution across available nodes and machines. It works closely with the `NodesTracker` to monitor resource availability and assign work optimally.

### Scheduler and Node Management

```mermaid
graph TB
    subgraph "Scheduling Core"
        Scheduler["Scheduler<br/>• Task assignment<br/>• Resource monitoring<br/>• Work distribution"]
        TaskQueue["TaskQueue<br/>• SQLite database<br/>• Priority queuing<br/>• Persistence"]
        TaskStarters["TaskStarter[]<br/>NUM_TASK_STARTERS=1"]
    end
    
    subgraph "Node Management"
        NodesTracker["NodesTracker<br/>• Node availability<br/>• Machine tracking<br/>• Route support"]
        NodeInfos["NodeInfos<br/>• Platform support<br/>• Route capabilities<br/>• Machine status"]
    end
    
    subgraph "Task Execution"
        StartableTask["StartableTask<br/>• Resource allocation<br/>• Node assignment<br/>• Error tracking"]
        LocalNode["LocalNodeClient<br/>• Direct execution<br/>• Local machine pool"]
        RemoteNode["RemoteNodeClient<br/>• API communication<br/>• Event streaming"]
    end
    
    Scheduler --> TaskQueue
    Scheduler --> TaskStarters
    Scheduler --> NodesTracker
    
    NodesTracker --> NodeInfos
    NodesTracker --> StartableTask
    
    StartableTask --> LocalNode
    StartableTask --> RemoteNode
```

### Task Scheduling Flow

The scheduler follows a continuous loop to assign available work:

1. **Resource Discovery**: `NodesTracker.find_available()` locates suitable machines
2. **Task Allocation**: Creates `StartableTask` objects with resource assignments
3. **Execution Handoff**: Passes tasks to `TaskStarter` workers
4. **Node Assignment**: `StartableTask.assign_to_node()` initiates execution

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Scheduler` | Main scheduling logic | `assign_work()`, `queue_task()` |
| `NodesTracker` | Resource monitoring | `find_available()`, `machines_available()` |
| `StartableTask` | Task execution context | `assign_to_node()`, `requeue()` |
| `TaskStarter` | Task execution worker | Background thread processing |

Sources: [core/cuckoo/scheduler.py:204-296](), [core/cuckoo/scheduler.py:22-84](), [core/cuckoo/scheduler.py:86-147](), [core/cuckoo/scheduler.py:149-202]()

## Analysis and Task Lifecycle Management

The Core Engine manages the complete lifecycle of analyses and tasks through dedicated management classes that handle state persistence, validation, and transitions.

### Analysis State Management

```mermaid
stateDiagram-v2
    [*] --> UNTRACKED
    UNTRACKED --> PENDING_IDENTIFICATION: track_analyses()
    PENDING_IDENTIFICATION --> WAITING_MANUAL: handle_identification_done()
    PENDING_IDENTIFICATION --> PENDING_PRE: handle_identification_done()
    PENDING_IDENTIFICATION --> NO_SELECTED: handle_identification_done()
    WAITING_MANUAL --> PENDING_PRE: handle_manual_done()
    PENDING_PRE --> TASKS_PENDING: handle_pre_done()
    TASKS_PENDING --> FINISHED: update_final_analysis_state()
    PENDING_IDENTIFICATION --> FATAL_ERROR: Error conditions
    PENDING_PRE --> FATAL_ERROR: Error conditions
    NO_SELECTED --> [*]
    FATAL_ERROR --> [*]
    FINISHED --> [*]
```

### Task State Management

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> RUNNING: set_task_running()
    RUNNING --> RUN_COMPLETED: Task execution complete
    RUN_COMPLETED --> PENDING_POST: handle_task_done()
    PENDING_POST --> REPORTED: handle_post_done()
    PENDING --> FATAL_ERROR: set_task_failed()
    RUNNING --> FATAL_ERROR: set_task_failed()
    PENDING_POST --> FATAL_ERROR: set_failed()
    FATAL_ERROR --> [*]
    REPORTED --> [*]
```

The analysis and task management systems provide:

| Component | File | Purpose |
|-----------|------|---------|
| `Analysis` class | `common/cuckoo/common/strictcontainer.py` | Analysis data container with validation |
| Analysis functions | `common/cuckoo/common/analyses.py` | State management and database operations |
| `Task` class | `common/cuckoo/common/strictcontainer.py` | Task data container with validation |
| Task functions | `common/cuckoo/common/task.py` | Task creation and lifecycle management |

### Data Validation and Persistence

The Core Engine uses a strict container system for data validation and safe persistence:

- **StrictContainer base class**: Provides validation, serialization, and change tracking
- **Analysis container**: Manages analysis metadata, settings, and state
- **Task container**: Handles task-specific data including platform requirements
- **Atomic updates**: Uses `write_changes()` methods for safe database synchronization

Sources: [common/cuckoo/common/analyses.py:100-164](), [common/cuckoo/common/analyses.py:528-551](), [common/cuckoo/common/task.py:142-180](), [common/cuckoo/common/strictcontainer.py:558-645]()

## Inter-Process Communication and Event Handling

The Core Engine relies heavily on Unix socket-based IPC for coordinating between components and handling asynchronous events.

### IPC Architecture

```mermaid
graph TB
    subgraph "Socket Servers"
        StateControllerSocket["StateController<br/>UnixSocketServer<br/>state_controller.sock"]
        ImportControllerSocket["ImportController<br/>UnixSocketServer<br/>importcontroller.sock"]
        ResultRetrieverSocket["ResultRetriever<br/>UnixSocketServer<br/>result_retriever.sock"]
    end
    
    subgraph "Socket Clients"
        ProcessingWorkers["ProcessingWorkers<br/>UnixSockClient<br/>worker.sock"]
        NodeClients["NodeClients<br/>UnixSockClient<br/>Node communication"]
        WebComponents["Web Components<br/>UnixSockClient<br/>API requests"]
    end
    
    subgraph "Message Types"
        WorkEvents["Work Events<br/>• workdone<br/>• workfail<br/>• taskrundone<br/>• taskrunfailed"]
        ControlEvents["Control Events<br/>• tracknew<br/>• setremote<br/>• manualsetsettings"]
    end
    
    StateControllerSocket --> WorkEvents
    StateControllerSocket --> ControlEvents
    ProcessingWorkers --> StateControllerSocket
    NodeClients --> StateControllerSocket
    WebComponents --> StateControllerSocket
```

The IPC system provides several key capabilities:

### Message Handling Pattern

Each socket server implements a standardized message handling pattern:

1. **Connection Management**: `handle_connection()` establishes client tracking
2. **Message Processing**: `handle_message()` routes incoming JSON messages  
3. **Subject Routing**: Messages contain `subject` fields for handler dispatch
4. **Error Handling**: Graceful handling of malformed messages and disconnections

### Core Message Types

| Subject | Handler | Purpose |
|---------|---------|---------|
| `workdone` | `work_done()` | Processing stage completion |
| `workfail` | `work_failed()` | Processing stage failure |
| `taskrundone` | `task_done()` | Task execution completion |
| `taskrunfailed` | `task_failed()` | Task execution failure |
| `tracknew` | `track_new_analyses()` | New analysis tracking |
| `manualsetsettings` | `manual_set_settings()` | Manual analysis configuration |

Sources: [core/cuckoo/control.py:589-614](), [common/cuckoo/common/ipc.py:111-304](), [core/cuckoo/control.py:509-517]()

---

# Page: Web Interface Architecture

# Web Interface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/cuckoo/web/clientsrc/docs/ui-kit/list.md](web/cuckoo/web/clientsrc/docs/ui-kit/list.md)
- [web/cuckoo/web/clientsrc/docs/ui-kit/tab.md](web/cuckoo/web/clientsrc/docs/ui-kit/tab.md)
- [web/cuckoo/web/clientsrc/sass/_box.sass](web/cuckoo/web/clientsrc/sass/_box.sass)
- [web/cuckoo/web/clientsrc/sass/_column.sass](web/cuckoo/web/clientsrc/sass/_column.sass)
- [web/cuckoo/web/clientsrc/sass/_footer.sass](web/cuckoo/web/clientsrc/sass/_footer.sass)
- [web/cuckoo/web/clientsrc/sass/_form.sass](web/cuckoo/web/clientsrc/sass/_form.sass)
- [web/cuckoo/web/clientsrc/sass/_helpers.sass](web/cuckoo/web/clientsrc/sass/_helpers.sass)
- [web/cuckoo/web/clientsrc/sass/_list.sass](web/cuckoo/web/clientsrc/sass/_list.sass)
- [web/cuckoo/web/clientsrc/sass/_misc.sass](web/cuckoo/web/clientsrc/sass/_misc.sass)
- [web/cuckoo/web/clientsrc/sass/_navbar.sass](web/cuckoo/web/clientsrc/sass/_navbar.sass)
- [web/cuckoo/web/clientsrc/sass/_reset.sass](web/cuckoo/web/clientsrc/sass/_reset.sass)
- [web/cuckoo/web/clientsrc/sass/_section.sass](web/cuckoo/web/clientsrc/sass/_section.sass)
- [web/cuckoo/web/clientsrc/sass/_tab.sass](web/cuckoo/web/clientsrc/sass/_tab.sass)
- [web/cuckoo/web/clientsrc/sass/_table.sass](web/cuckoo/web/clientsrc/sass/_table.sass)
- [web/cuckoo/web/clientsrc/sass/_typography.sass](web/cuckoo/web/clientsrc/sass/_typography.sass)
- [web/cuckoo/web/static/css/ui.css](web/cuckoo/web/static/css/ui.css)
- [web/cuckoo/web/submit/urls.py](web/cuckoo/web/submit/urls.py)
- [web/cuckoo/web/submit/views.py](web/cuckoo/web/submit/views.py)
- [web/cuckoo/web/templates/partial/footer.html.jinja2](web/cuckoo/web/templates/partial/footer.html.jinja2)
- [web/cuckoo/web/templates/partial/navbar.html.jinja2](web/cuckoo/web/templates/partial/navbar.html.jinja2)
- [web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2](web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2)
- [web/cuckoo/web/uiapi/analyses/urls.py](web/cuckoo/web/uiapi/analyses/urls.py)
- [web/cuckoo/web/uiapi/analyses/views.py](web/cuckoo/web/uiapi/analyses/views.py)
- [web/cuckoo/web/uiapi/search/__init__.py](web/cuckoo/web/uiapi/search/__init__.py)
- [web/cuckoo/web/uiapi/search/urls.py](web/cuckoo/web/uiapi/search/urls.py)

</details>



This document describes the architecture of Cuckoo3's web interface, covering the frontend UI framework, backend Django views, template system, and data flow patterns. The web interface provides the primary user interaction layer for submitting samples, configuring analyses, and viewing results.

For information about the core analysis engine that powers the backend, see [Core Engine](#2.1). For details about the processing pipeline that handles submitted samples, see [Processing Pipeline](#2.3).

## Architecture Overview

The web interface follows a classic Model-View-Template (MVT) pattern using Django as the web framework. The frontend uses a custom SASS-based UI framework with component-driven styling, while the backend provides both server-rendered views and JSON APIs for dynamic interactions.

### High-Level Web Interface Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        UIFramework["UI Framework<br/>• SASS Component System<br/>• CSS Grid & Flexbox<br/>• Theme Support"]
        Templates["Jinja2 Templates<br/>• Server-Side Rendering<br/>• Component Partials<br/>• Dynamic Content"]
        ClientJS["Client JavaScript<br/>• API Interactions<br/>• Dynamic Updates<br/>• Form Handling"]
    end
    
    subgraph "Backend Layer"
        DjangoViews["Django Views<br/>• Submit.as_view()<br/>• Analysis.as_view()<br/>• Settings.as_view()"]
        UIAPI["UI API Endpoints<br/>• /uiapi/analyses/<br/>• /uiapi/search/<br/>• JSON Responses"]
        URLRouting["URL Routing<br/>• submit/urls.py<br/>• uiapi/urls.py<br/>• converters.py"]
    end
    
    subgraph "Data Integration"
        SubmissionAPI["Submission Integration<br/>• submit.file()<br/>• submit.url()<br/>• settings_maker"]
        AnalysisData["Analysis Data<br/>• retriever.get_analysis()<br/>• Results enumeration<br/>• ResultDoesNotExistError"]
        ConfigData["Configuration<br/>• cfg() function<br/>• analysissettings.yaml<br/>• web.yaml"]
    end
    
    UIFramework --> Templates
    Templates --> DjangoViews
    ClientJS --> UIAPI
    DjangoViews --> SubmissionAPI
    UIAPI --> AnalysisData
    DjangoViews --> ConfigData
    URLRouting --> DjangoViews
    URLRouting --> UIAPI
```

Sources: [web/cuckoo/web/submit/views.py:1-254](), [web/cuckoo/web/uiapi/analyses/views.py:1-154](), [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-34]()

## Frontend UI Framework

The frontend uses a comprehensive SASS-based component system that provides consistent styling and responsive behavior across the web interface.

### SASS Component Architecture

```mermaid
graph TB
    subgraph "Core Styling System"
        MainCSS["ui.css<br/>• Compiled CSS Output<br/>• 4500+ lines<br/>• Theme Variables"]
        Variables["Variables<br/>• Colors & Typography<br/>• Spacing & Layout<br/>• Theme Definitions"]
        Reset["Reset Styles<br/>• Box Model<br/>• Font Stack<br/>• Base Styling"]
    end
    
    subgraph "Layout Components"
        Container["Container System<br/>• .container<br/>• .is-fixed<br/>• .is-portal-view"]
        Columns["Column System<br/>• .columns<br/>• .is-divided<br/>• .is-vcenter"]
        Section["Section Layout<br/>• .section<br/>• .is-full-page<br/>• .with-navbar"]
    end
    
    subgraph "UI Components"
        Forms["Form Controls<br/>• .field.is-inline<br/>• .control.is-select<br/>• .multi-toggle"]
        Tables["Table System<br/>• .table.has-border<br/>• .has-striped-rows<br/>• .has-sticky-header"]
        Navigation["Navigation<br/>• .navbar<br/>• .tabbar<br/>• .tabbar-link"]
        Buttons["Button System<br/>• .button<br/>• .is-beveled<br/>• .buttons-conjoined"]
    end
    
    subgraph "Utility Classes"
        Typography["Typography<br/>• .has-text-*<br/>• .is-monospace<br/>• .code-block"]
        Helpers["Helper Classes<br/>• .no-padding<br/>• .has-border<br/>• .is-sticky"]
        Theme["Theme Support<br/>• .is-theme-dark<br/>• .is-theme-auto<br/>• +dark-mode"]
    end
    
    Variables --> MainCSS
    Reset --> MainCSS
    Container --> MainCSS
    Columns --> MainCSS
    Section --> MainCSS
    Forms --> MainCSS
    Tables --> MainCSS
    Navigation --> MainCSS
    Buttons --> MainCSS
    Typography --> MainCSS
    Helpers --> MainCSS
    Theme --> MainCSS
```

Sources: [web/cuckoo/web/static/css/ui.css:1-5000](), [web/cuckoo/web/clientsrc/sass/_form.sass:1-240](), [web/cuckoo/web/clientsrc/sass/_table.sass:1-239](), [web/cuckoo/web/clientsrc/sass/_helpers.sass:1-184]()

### Key UI Component Classes

| Component | Primary Classes | Purpose |
|-----------|----------------|---------|
| Layout | `.container`, `.columns`, `.section` | Page structure and responsive layout |
| Forms | `.field.is-inline`, `.control.is-select`, `.input` | Form controls and validation |
| Tables | `.table.has-striped-rows`, `.has-sticky-header` | Data display with sorting and filtering |
| Navigation | `.navbar`, `.tabbar`, `.tabbar-link.is-active` | Site and page navigation |
| Content | `.box`, `.banner`, `.code-block` | Content containers and formatting |

## Backend Django Architecture

The backend implements a Django-based architecture with clear separation between page views and API endpoints.

### View Layer Organization

```mermaid
graph TB
    subgraph "Page Views (submit/views.py)"
        SubmitView["Submit View<br/>• GET: render form<br/>• POST: handle submission<br/>• submit.file() / submit.url()"]
        WaitIdentifyView["WaitIdentify View<br/>• loading.html.jinja2<br/>• Polling interface<br/>• analysis_id context"]
        SettingsView["Settings View<br/>• Manual configuration<br/>• _make_web_platforms()<br/>• analysissettings.yaml"]
        ResubmitView["Resubmit View<br/>• _validate_analysis_id()<br/>• Existing analysis data<br/>• AnalysisPaths.submitted_file()"]
    end
    
    subgraph "API Views (uiapi/analyses/views.py)"
        AnalysisAPI["Analysis API<br/>• analyses.get_analysis()<br/>• JsonResponse<br/>• analysis.to_dict()"]
        SettingsAPI["Settings API<br/>• GET: current settings<br/>• PUT: update settings<br/>• @accepts_json"]
        ReadyForManualAPI["ReadyForManual API<br/>• State checking<br/>• HTTP 202 for pending<br/>• Location header redirect"]
        FileDownloadAPI["SubmittedFileDownload<br/>• cfg() access control<br/>• FileResponse<br/>• IP subnet validation"]
    end
    
    subgraph "URL Routing"
        SubmitURLs["submit/urls.py<br/>• Submit/index<br/>• Submit/settings<br/>• Submit/resubmit"]
        UIAPI_URLs["uiapi/analyses/urls.py<br/>• analysis_id converter<br/>• API endpoints<br/>• task sub-routes"]
        Converters["converters.py<br/>• AnalysisId converter<br/>• Pattern validation<br/>• URL parsing"]
    end
    
    SubmitView --> SubmitURLs
    SettingsView --> SubmitURLs
    ResubmitView --> SubmitURLs
    WaitIdentifyView --> SubmitURLs
    
    AnalysisAPI --> UIAPI_URLs
    SettingsAPI --> UIAPI_URLs
    ReadyForManualAPI --> UIAPI_URLs
    FileDownloadAPI --> UIAPI_URLs
    
    Converters --> SubmitURLs
    Converters --> UIAPI_URLs
```

Sources: [web/cuckoo/web/submit/views.py:81-254](), [web/cuckoo/web/uiapi/analyses/views.py:26-154](), [web/cuckoo/web/submit/urls.py:1-29](), [web/cuckoo/web/uiapi/analyses/urls.py:1-34]()

### Key View Classes and Methods

| View Class | Key Methods | Integration Points |
|------------|-------------|-------------------|
| `Submit` | `get()`, `post()`, `_validate_website_url()` | `submit.file()`, `submit.url()`, `submit.notify()` |
| `Settings` | `get()`, `_make_web_platforms()` | `submit.settings_maker`, `analyses.get_filetree_dict()` |
| `Analysis` | `get()` | `analyses.get_analysis()`, `JsonResponse` |
| `SubmittedFileDownload` | `get()` | `cfg()`, `FileResponse`, IP validation |

## Template System

The web interface uses Jinja2 templates with a component-based approach for reusable UI elements.

### Template Component Structure

```mermaid
graph TB
    subgraph "Template Hierarchy"
        BaseTemplate["Base Template<br/>• HTML structure<br/>• CSS/JS includes<br/>• Theme support"]
        PageTemplates["Page Templates<br/>• submit/index.html.jinja2<br/>• submit/settings.html.jinja2<br/>• submit/loading.html.jinja2"]
        PartialComponents["Partial Components<br/>• partial/navbar.html.jinja2<br/>• partial/footer.html.jinja2<br/>• submit/partial/tabbar.html.jinja2"]
    end
    
    subgraph "Template Context Data"
        NavigationData["Navigation Context<br/>• topleft_nav array<br/>• active_page variable<br/>• url() function"]
        SubmissionData["Submission Context<br/>• possible_settings<br/>• default_settings<br/>• analysis object"]
        ConfigurationData["Configuration Context<br/>• platforms data<br/>• routes data<br/>• browsers data"]
    end
    
    subgraph "Template Features"
        ComponentSystem["Component System<br/>• {% include %} directives<br/>• Reusable partials<br/>• Context inheritance"]
        DataBinding["Data Binding<br/>• {{ variable|filter }}<br/>• {% for %} loops<br/>• {% if %} conditionals"]
        URLGeneration["URL Generation<br/>• url() function<br/>• Named routes<br/>• Parameter passing"]
    end
    
    BaseTemplate --> PageTemplates
    PageTemplates --> PartialComponents
    NavigationData --> PartialComponents
    SubmissionData --> PageTemplates
    ConfigurationData --> PageTemplates
    ComponentSystem --> PageTemplates
    DataBinding --> PageTemplates
    URLGeneration --> PartialComponents
```

Sources: [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-34](), [web/cuckoo/web/templates/partial/footer.html.jinja2:1-47](), [web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2:1-18]()

### Navigation and Layout Components

The `navbar.html.jinja2` template defines the primary navigation structure:

```python
topleft_nav = [
  ('Analyses/index', 'analyses', 'Analyses'),
  ('Dashboard', 'dashboard', 'Statistics'),
  ('Compare/index', 'compare', 'Compare'),
  ('Submit/index', 'submit', 'Submit')
]
```

The navigation supports active page highlighting and responsive behavior through CSS classes like `.navbar-link.is-active` and `.navbar-toggle`.

Sources: [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-6]()

## Data Flow and Integration

The web interface integrates with Cuckoo3's core systems through well-defined API boundaries and data transformation layers.

### Submission Data Flow

```mermaid
sequenceDiagram
    participant User
    participant SubmitView as "Submit View"
    participant SettingsMaker as "submit.settings_maker"
    participant SubmitModule as "submit module"
    participant NotifySystem as "Notification System"
    participant AnalysisState as "Analysis State"

    User->>SubmitView: "POST /submit/ with file/URL"
    SubmitView->>SubmitView: "_validate_website_url()"
    SubmitView->>SettingsMaker: "new_settings()"
    SettingsMaker->>SettingsMaker: "set_manual(True)"
    SettingsMaker->>SettingsMaker: "set_password()"
    SettingsMaker->>SettingsMaker: "make_settings()"
    SubmitView->>SubmitModule: "submit.file() / submit.url()"
    SubmitModule-->>SubmitView: "analysis_id"
    SubmitView->>NotifySystem: "submit.notify()"
    NotifySystem-->>SubmitView: "success/error"
    SubmitView->>User: "redirect to waitidentify"
    
    Note over User,AnalysisState: User polls for identification completion
    User->>AnalysisState: "GET /uiapi/analyses/{id}/manualstatus"
    AnalysisState-->>User: "HTTP 202 (pending) or location redirect"
```

Sources: [web/cuckoo/web/submit/views.py:85-131](), [web/cuckoo/web/uiapi/analyses/views.py:80-111]()

### Settings Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant SettingsView as "Settings View"
    participant SettingsMaker as "settings_maker"
    participant ConfigSystem as "Configuration"
    participant AnalysisData as "Analysis Data"

    User->>SettingsView: "GET /submit/settings/{analysis_id}"
    SettingsView->>AnalysisData: "analyses.get_state()"
    AnalysisData-->>SettingsView: "WAITING_MANUAL check"
    SettingsView->>SettingsMaker: "available_platforms()"
    SettingsMaker-->>SettingsView: "platform data"
    SettingsView->>SettingsView: "_make_web_platforms()"
    SettingsView->>ConfigSystem: "cfg('analysissettings.yaml')"
    ConfigSystem-->>SettingsView: "fallback_platforms, versions"
    SettingsView->>AnalysisData: "analyses.get_filetree_dict()"
    AnalysisData-->>SettingsView: "unpacked files"
    SettingsView->>User: "render settings.html.jinja2"
    
    Note over User: User configures analysis settings
    User->>SettingsView: "PUT /uiapi/analyses/{id}/settings"
    SettingsView->>SettingsMaker: "from_dict(request.json)"
    SettingsMaker->>SettingsMaker: "set_extraction_path()"
    SettingsView->>SubmitModule: "submit.manual_set_settings()"
```

Sources: [web/cuckoo/web/submit/views.py:144-183](), [web/cuckoo/web/uiapi/analyses/views.py:36-78]()

## Component Interaction Patterns

### Form Handling and Validation

The web interface implements consistent form handling patterns across submission and configuration workflows:

| Component | Validation Method | Error Handling |
|-----------|------------------|----------------|
| URL Submission | `_validate_website_url()` | `ValidationError` → template context |
| Analysis ID | `_validate_analysis_id()` | Regex pattern matching |
| File Upload | Django `request.FILES` | `SubmissionError` handling |
| Settings Update | `@accepts_json` decorator | JSON schema validation |

### API Response Patterns

The UI API endpoints follow consistent response patterns:

| Endpoint Type | Success Response | Error Response |
|---------------|------------------|----------------|
| Data Retrieval | `JsonResponse(object.to_dict())` | `JsonResponse({"error": str(e)}, status=400)` |
| State Polling | `HttpResponse(status=202)` + Location header | `HttpResponseNotFound()` |
| File Download | `FileResponse(fp, as_attachment=True)` | `HttpResponseForbidden()` |
| Configuration | `JsonResponse(settings.to_dict())` | `SubmissionError` handling |

Sources: [web/cuckoo/web/uiapi/analyses/views.py:26-154](), [web/cuckoo/web/submit/views.py:186-197]()

## Theme and Responsive Design

The UI framework includes comprehensive theme support and responsive behavior through CSS custom properties and media queries.

### Theme System Implementation

The theme system uses CSS classes and SASS mixins to support light, dark, and auto themes:

```scss
.is-theme-dark .navbar { background-color: #0F485A; }
.is-theme-auto .navbar { background-color: #0F485A; }
@media (prefers-color-scheme: dark) {
  .is-theme-auto .navbar { background-color: #0F485A; }
}
```

### Responsive Breakpoints

| Component | Mobile Behavior | Implementation |
|-----------|----------------|----------------|
| Navbar | Collapsible menu | `.navbar-toggle`, `.is-expanded` |
| Columns | Stack vertically | `@media screen and (max-width: 40rem)` |
| Container | Full width padding | `width: 100vw !important` |
| Tables | Horizontal scroll | Overflow handling |

Sources: [web/cuckoo/web/static/css/ui.css:297-407](), [web/cuckoo/web/clientsrc/sass/_navbar.sass:69-101]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [processing/cuckoo/processing/data/conftemplates/identification.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/identification.yaml.jinja2)
- [processing/cuckoo/processing/family.py](processing/cuckoo/processing/family.py)
- [processing/cuckoo/processing/identification/ignore.py](processing/cuckoo/processing/identification/ignore.py)
- [processing/cuckoo/processing/identification/selection.py](processing/cuckoo/processing/identification/selection.py)
- [processing/cuckoo/processing/pre/launchargs.py](processing/cuckoo/processing/pre/launchargs.py)
- [processing/cuckoo/processing/pre/prepare.py](processing/cuckoo/processing/pre/prepare.py)
- [processing/cuckoo/processing/pre/yara.py](processing/cuckoo/processing/pre/yara.py)
- [processing/cuckoo/processing/reporting/disk.py](processing/cuckoo/processing/reporting/disk.py)
- [processing/cuckoo/processing/signatures/signature.py](processing/cuckoo/processing/signatures/signature.py)
- [processing/cuckoo/processing/static/office.py](processing/cuckoo/processing/static/office.py)
- [processing/cuckoo/processing/static/pe.py](processing/cuckoo/processing/static/pe.py)
- [processing/cuckoo/processing/worker.py](processing/cuckoo/processing/worker.py)

</details>



This document describes the analysis processing pipeline in Cuckoo3, covering the workflow from file submission through static analysis, dynamic execution, and final report generation. The processing pipeline coordinates multiple stages of analysis and manages the flow of data between processing modules, signature detection systems, and reporting components.

For information about the core engine orchestration and state management, see [Core Engine](#2.1). For details about storage and data persistence patterns, see [Storage and Data Management](#2.4).

## Pipeline Overview

The Cuckoo3 processing pipeline operates through distinct stages that transform submitted samples into comprehensive analysis reports. Each stage handles specific aspects of the analysis workflow, from initial file identification to final report generation.

### Processing Stages

```mermaid
graph TB
    subgraph "Pipeline Stages"
        Identification["Identification Stage<br/>• File unpacking<br/>• Target selection<br/>• Platform detection"]
        PreProcessing["Pre-processing Stage<br/>• Static analysis<br/>• Signature matching<br/>• File preparation"]
        DynamicAnalysis["Dynamic Analysis<br/>• VM execution<br/>• Behavioral monitoring<br/>• Event collection"]
        PostProcessing["Post-processing Stage<br/>• Event analysis<br/>• Report generation<br/>• External reporting"]
    end
    
    subgraph "Processing Workers"
        PreRunner["PreProcessingRunner<br/>Class: worker.py"]
        PostRunner["PostProcessingRunner<br/>Class: worker.py"]
    end
    
    subgraph "Core Components"
        ProcessingContext["ProcessingContext<br/>• Error tracking<br/>• Result storage<br/>• Logger management"]
        SignatureTracker["SignatureTracker<br/>• Signature detection<br/>• Score calculation<br/>• IOC extraction"]
        EventReader["NormalizedEventReader<br/>• Event stream processing<br/>• Consumer coordination"]
    end
    
    Identification --> PreProcessing
    PreProcessing --> DynamicAnalysis
    DynamicAnalysis --> PostProcessing
    
    PreRunner --> Identification
    PreRunner --> PreProcessing
    PostRunner --> DynamicAnalysis
    PostRunner --> PostProcessing
    
    ProcessingContext --> PreRunner
    ProcessingContext --> PostRunner
    SignatureTracker --> PreProcessing
    SignatureTracker --> PostProcessing
    EventReader --> PostProcessing
```

**Sources:** [processing/cuckoo/processing/worker.py:291-401](), [processing/cuckoo/processing/worker.py:327-401]()

## Identification Stage

The identification stage handles file unpacking, type detection, and target selection. This stage determines what will be analyzed and how it should be processed.

### File Identification Flow

```mermaid
sequenceDiagram
    participant AnalysisContext as "AnalysisContext"
    participant Identify as "Identify"
    participant sflock as "sflock.unpack"
    participant SelectFile as "SelectFile"
    participant FileSafelist as "FileSafelist"
    
    AnalysisContext->>Identify: "start()"
    Identify->>sflock: "unpack(submitted_file)"
    sflock-->>Identify: "unpacked file tree"
    Identify-->>AnalysisContext: "selection candidates"
    
    AnalysisContext->>FileSafelist: "start()"
    FileSafelist->>FileSafelist: "check safelist hashes"
    FileSafelist-->>AnalysisContext: "ignored files"
    
    AnalysisContext->>SelectFile: "start()"
    SelectFile->>SelectFile: "_determine_target()"
    SelectFile->>SelectFile: "_write_filetree()"
    SelectFile-->>AnalysisContext: "selected target"
```

**Sources:** [processing/cuckoo/processing/identification/selection.py:60-114](), [processing/cuckoo/processing/identification/selection.py:135-264](), [processing/cuckoo/processing/identification/ignore.py:23-61]()

### Key Identification Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Identify` | File unpacking and initial detection | `start()` |
| `SelectFile` | Target file selection from candidates | `_determine_target()`, `_write_filetree()` |
| `SelectURL` | URL target handling | `start()` |
| `FileSafelist` | Safelist filtering | `_safelist_file()` |

**Sources:** [processing/cuckoo/processing/identification/selection.py:60-133](), [processing/cuckoo/processing/identification/ignore.py:23-61]()

## Pre-processing Stage

The pre-processing stage performs static analysis, applies signatures, and prepares files for dynamic analysis. This stage generates initial assessments and prepares the analysis environment.

### Pre-processing Components

```mermaid
graph TD
    subgraph "Static Analysis"
        DetermineTarget["DetermineTarget<br/>• Extract target info<br/>• Handle manual selection"]
        CreateZip["CreateZip<br/>• Normalize archives<br/>• Prepare for VM"]
        StaticYara["StaticYaraRules<br/>• Apply Yara rules<br/>• Generate signatures"]
    end
    
    subgraph "File Preparation"
        PEAnalysis["PEFile<br/>• PE header analysis<br/>• Import/export tables<br/>• Certificate validation"]
        OfficeAnalysis["OfficeDocument<br/>• Macro extraction<br/>• EPS analysis"]
        LaunchArgs["DetermineLaunchArgs<br/>• Platform-specific execution<br/>• Browser launch commands"]
    end
    
    subgraph "Processing Context"
        AnalysisContext["AnalysisContext<br/>• stage: 'pre'<br/>• identification data<br/>• error tracking"]
        SignatureTracker["SignatureTracker<br/>• signature collection<br/>• score calculation"]
    end
    
    DetermineTarget --> CreateZip
    CreateZip --> StaticYara
    StaticYara --> PEAnalysis
    PEAnalysis --> OfficeAnalysis
    OfficeAnalysis --> LaunchArgs
    
    AnalysisContext --> DetermineTarget
    SignatureTracker --> StaticYara
```

**Sources:** [processing/cuckoo/processing/pre/prepare.py:121-227](), [processing/cuckoo/processing/static/pe.py:203-453](), [processing/cuckoo/processing/pre/yara.py:16-81]()

## Dynamic Analysis Stage

During dynamic analysis, the prepared sample executes in an isolated virtual machine while behavioral monitoring systems collect execution data. This stage bridges pre-processing and post-processing phases.

### VM Execution Context

The dynamic analysis stage operates within a controlled virtual machine environment, where the sample executes while multiple monitoring systems capture behavioral data. Event collection includes process creation, file operations, network activity, and registry modifications.

**Sources:** Based on pipeline flow from [processing/cuckoo/processing/worker.py:327-401]()

## Post-processing Stage

The post-processing stage analyzes collected events, applies behavioral signatures, and generates comprehensive reports. This stage processes all dynamic analysis data to produce final analysis results.

### Event Processing Flow

```mermaid
graph TB
    subgraph "Event Processing"
        EventReader["NormalizedEventReader<br/>• read_events()<br/>• Event normalization"]
        ConsumerMap["make_event_consumper_map<br/>• Event type routing<br/>• Consumer ordering"]
        EventConsumers["Event Consumers<br/>• Process tracking<br/>• Network analysis<br/>• File monitoring"]
    end
    
    subgraph "Analysis Processing"
        ProcessTracker["ProcessTracker<br/>• Process tree building<br/>• Execution flow analysis"]
        NetworkContext["NetworkContext<br/>• DNS resolution tracking<br/>• TLS session management"]
        SignatureMatching["Signature Matching<br/>• Behavioral signatures<br/>• IOC extraction"]
    end
    
    subgraph "Report Generation"
        JSONDump["JSONDump Reporter<br/>• report_post_analysis()<br/>• Structured output"]
        TLSMasterSecrets["TLSMasterSecrets<br/>• TLS key extraction<br/>• Decryption support"]
        ExternalReporting["External Reporting<br/>• MISP integration<br/>• IntelMQ feeds"]
    end
    
    EventReader --> ConsumerMap
    ConsumerMap --> EventConsumers
    EventConsumers --> ProcessTracker
    EventConsumers --> NetworkContext
    ProcessTracker --> SignatureMatching
    NetworkContext --> SignatureMatching
    SignatureMatching --> JSONDump
    SignatureMatching --> TLSMasterSecrets
    JSONDump --> ExternalReporting
```

**Sources:** [processing/cuckoo/processing/worker.py:363-401](), [processing/cuckoo/processing/reporting/disk.py:73-113]()

### Post-processing Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `PostProcessingRunner` | Orchestrates post-processing workflow | `start()`, `_read_events()` |
| `NormalizedEventReader` | Processes event logs from dynamic analysis | `read_events()` |
| `ProcessTracker` | Builds process execution trees | `to_dict()` |
| `JSONDump` | Generates structured analysis reports | `report_post_analysis()` |
| `TLSMasterSecrets` | Extracts TLS session keys | `report_post_analysis()` |

**Sources:** [processing/cuckoo/processing/worker.py:327-401](), [processing/cuckoo/processing/reporting/disk.py:11-113]()

## Processing Context Architecture

The processing pipeline uses specialized context objects to manage state, error tracking, and data flow between processing stages.

### Context Hierarchy

```mermaid
classDiagram
    class ProcessingContext {
        +ProcessingResult result
        +ErrorTracker errtracker
        +AnalysisLogger log
        +Analysis analysis
        +TTPTracker ttp_tracker
        +TagTracker tag_tracker
        +FamilyTracker family_tracker
        +SignatureTracker signature_tracker
        +set_completed()
        +set_failed()
        +close()
    }
    
    class AnalysisContext {
        +string stage
        +Identification identification
        +_errtracker_to_file()
    }
    
    class TaskContext {
        +Task task
        +Machine machine  
        +ProcessTracker process_tracker
        +NetworkContext network
        +_errtracker_to_file()
    }
    
    class NetworkContext {
        +ResolveTracker dns
        +TLSSessionTracker tls
    }
    
    ProcessingContext <|-- AnalysisContext
    ProcessingContext <|-- TaskContext
    TaskContext --> NetworkContext
```

**Sources:** [processing/cuckoo/processing/worker.py:29-139]()

### Processing Result Storage

The `ProcessingResult` class manages data flow between processing modules, ensuring results are properly stored and accessible to subsequent stages.

```mermaid
graph LR
    subgraph "Result Storage"
        ProcessingResult["ProcessingResult<br/>• store(key, result)<br/>• get(key, default)<br/>• __contains__(item)"]
        ResultKeys["Result Keys<br/>• 'identify'<br/>• 'selected'<br/>• 'target'<br/>• 'static'<br/>• 'virustotal'<br/>• 'network'<br/>• 'processes'"]
    end
    
    ProcessingResult --> ResultKeys
```

**Sources:** [processing/cuckoo/processing/worker.py:29-44]()

## Plugin Architecture

The processing pipeline uses a plugin-based architecture that allows modular processing components to be loaded and executed in a controlled sequence.

### Plugin Management

```mermaid
graph TB
    subgraph "Plugin Lifecycle"
        MakeInstances["make_plugin_instances<br/>• Category filtering<br/>• Initialization<br/>• Ordering by ORDER attribute"]
        RunProcessing["_run_processing_instances<br/>• Sequential execution<br/>• Result storage<br/>• Error handling"]
        RunReporting["_run_reporting_instances<br/>• Stage-specific handlers<br/>• Report generation"]
        PluginCleanup["run_plugin_cleanup<br/>• Resource cleanup<br/>• Error isolation"]
    end
    
    subgraph "Plugin Types"
        Processor["Processor<br/>• Data processing<br/>• Result generation"]
        Reporter["Reporter<br/>• Report generation<br/>• External integration"]
        EventConsumer["Event Consumer<br/>• Event processing<br/>• Behavioral analysis"]
    end
    
    MakeInstances --> RunProcessing
    RunProcessing --> RunReporting
    RunReporting --> PluginCleanup
    
    MakeInstances --> Processor
    MakeInstances --> Reporter
    MakeInstances --> EventConsumer
```

**Sources:** [processing/cuckoo/processing/worker.py:141-289]()

## Error Handling and Flow Control

The processing pipeline implements comprehensive error handling to manage failures gracefully and provide detailed diagnostic information.

### Error Management Flow

```mermaid
graph TD
    subgraph "Error Types"
        CancelProcessing["CancelProcessing<br/>• Pipeline termination<br/>• Analysis failure"]
        CancelReporting["CancelReporting<br/>• Report generation halt<br/>• External service issues"]
        PluginError["PluginError<br/>• Plugin execution failure<br/>• Initialization problems"]
        DisablePluginError["DisablePluginError<br/>• Plugin disabling<br/>• Configuration issues"]
    end
    
    subgraph "Error Tracking"
        ErrorTracker["ErrorTracker<br/>• Error accumulation<br/>• Fatal error handling<br/>• Diagnostic output"]
        ErrorOutput["Error Output<br/>• processingerr.json<br/>• Structured error data<br/>• Debugging information"]
    end
    
    CancelProcessing --> ErrorTracker
    CancelReporting --> ErrorTracker
    PluginError --> ErrorTracker
    DisablePluginError --> ErrorTracker
    ErrorTracker --> ErrorOutput
```

**Sources:** [processing/cuckoo/processing/worker.py:211-289](), [processing/cuckoo/processing/errors.py]()

The processing pipeline ensures robust error handling while maintaining data integrity and providing comprehensive diagnostic information for troubleshooting analysis failures.

---

# Page: Storage and Data Management

# Storage and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/config.py](common/cuckoo/common/config.py)
- [common/cuckoo/common/db.py](common/cuckoo/common/db.py)
- [common/cuckoo/common/machines.py](common/cuckoo/common/machines.py)
- [common/cuckoo/common/node.py](common/cuckoo/common/node.py)
- [common/cuckoo/common/safelist.py](common/cuckoo/common/safelist.py)
- [common/cuckoo/common/storage.py](common/cuckoo/common/storage.py)
- [common/cuckoo/common/submit.py](common/cuckoo/common/submit.py)
- [core/cuckoo/__init__.py](core/cuckoo/__init__.py)
- [core/cuckoo/clean.py](core/cuckoo/clean.py)
- [core/cuckoo/data/dbmigrations/taskqueuedb/env.py](core/cuckoo/data/dbmigrations/taskqueuedb/env.py)
- [core/cuckoo/scripts/cleanup.py](core/cuckoo/scripts/cleanup.py)
- [core/cuckoo/scripts/migrate.py](core/cuckoo/scripts/migrate.py)
- [core/cuckoo/scripts/safelist.py](core/cuckoo/scripts/safelist.py)
- [core/cuckoo/taskqueue.py](core/cuckoo/taskqueue.py)
- [processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2)

</details>



This document covers Cuckoo3's storage architecture, data organization patterns, and persistence mechanisms. It details how analysis data, binaries, configuration files, and metadata are stored and managed throughout the system lifecycle.

For information about the processing pipeline that generates this data, see [Processing Pipeline](#2.3). For database configuration specifics, see [Core Configuration](#5.1).

## Cuckoo Working Directory Structure

Cuckoo3 organizes all data within a structured **Cuckoo Working Directory (CWD)**. The CWD serves as the central data repository and follows a hierarchical organization defined by directory classes.

### Directory Hierarchy

```mermaid
graph TD
    Root["CWD Root Directory"] --> Conf["conf/"]
    Root --> Storage["storage/"]
    Root --> Operational["operational/"]
    Root --> Log["log/"]
    
    Storage --> Analyses["analyses/"]
    Storage --> Binaries["binaries/"]
    Storage --> Exported["exported/"]
    Storage --> Importables["importables/"]
    Storage --> Untracked["untracked/"]
    Storage --> NodeWork["nodework/"]
    
    Operational --> Sockets["sockets/"]
    Operational --> Generated["generated/"]
    
    Conf --> ConfigFiles["*.yaml config files"]
    Log --> LogFiles["*.log files"]
    
    Analyses --> DateDirs["YYYYMMDD/"]
    DateDirs --> AnalysisDir["ANALYSIS_ID/"]
    AnalysisDir --> TaskDirs["task_N/"]
    
    Binaries --> HashDirs["aa/bb/sha256hash"]
```

**CWD Directory Structure**

The directory structure is implemented through a hierarchy of `_CWDDirs` classes that define creation patterns and relationships:

- **`RootDirs`**: Top-level directories (`conf`, `storage`, `operational`, `log`)
- **`StorageDirs`**: Data storage areas within `storage/`
- **`OperationalDirs`**: Runtime operational files within `operational/`

Sources: [common/cuckoo/common/storage.py:66-136]()

### CWD Management

The `_CuckooCWD` class manages CWD lifecycle operations:

| Operation | Method | Description |
|-----------|---------|-------------|
| **Creation** | `create()` | Creates new CWD with full directory structure |
| **Validation** | `is_valid()` | Checks for `.cuckoocwd` marker file |
| **Setting** | `set()` | Configures active CWD path and validates permissions |
| **Migration** | `discover_outdated_versions()` | Detects version mismatches requiring migration |

The CWD path is determined by the `CUCKOO_CWD` environment variable or defaults to `~/.cuckoocwd`.

Sources: [common/cuckoo/common/storage.py:141-333]()

## Analysis and Task Data Organization

Cuckoo3 organizes analysis data in a date-based hierarchy that supports efficient storage and retrieval of analysis results.

### Analysis ID Format and Directory Structure

```mermaid
graph LR
    AnalysisID["Analysis ID: YYYYMMDD-ABCDEF"] --> DatePart["Date: YYYYMMDD"]
    AnalysisID --> IDPart["Identifier: ABCDEF"]
    
    DatePart --> DayDir["storage/analyses/YYYYMMDD/"]
    IDPart --> AnalysisDir["ABCDEF/"]
    
    DayDir --> AnalysisDir
    AnalysisDir --> AnalysisFiles["analysis.json<br/>identification.json<br/>pre.json<br/>binary (symlink)"]
    AnalysisDir --> TaskDir1["task_1/"]
    AnalysisDir --> TaskDir2["task_2/"]
    AnalysisDir --> TaskDirN["task_N/"]
    
    TaskDir1 --> TaskFiles["task.json<br/>report.json<br/>dump.pcap<br/>screenshots/<br/>dropped/<br/>logs/"]
```

**Analysis and Task Data Organization**

### Path Helper Classes

The system provides structured path access through helper classes:

#### AnalysisPaths
Provides paths for analysis-level files:
- `analysisjson()` - Main analysis metadata
- `identjson()` - File identification results  
- `prejson()` - Pre-processing results
- `submitted_file()` - Symlink to submitted binary
- `filetree()` - Extracted file hierarchy
- `filemap()` - File ID to path mappings

#### TaskPaths
Provides paths for task-level files:
- `taskjson()` - Task configuration and metadata
- `report()` - Final analysis report
- `pcap()` - Network traffic capture
- `screenshot()` - VM screenshots directory
- `dropped_file()` - Files dropped during execution
- `memory_dump()` - Memory snapshots
- `logfile()` - Various log files

Sources: [common/cuckoo/common/storage.py:415-580]()

### ID Generation and Validation

Analysis and task IDs follow strict formats with validation:

| ID Type | Format | Length | Validation Function |
|---------|--------|--------|-------------------|
| **Analysis ID** | `YYYYMMDD-ABCDEF` | 15 chars | `split_analysis_id()` |
| **Task ID** | `YYYYMMDD-ABCDEF_N` | 16-18 chars | `split_task_id()` |

The system generates unique analysis folders using `make_analysis_folder()` with collision detection and retry logic.

Sources: [common/cuckoo/common/storage.py:335-412](), [common/cuckoo/common/storage.py:750-768]()

## Binary Storage and Deduplication

Cuckoo3 implements a content-addressable binary storage system that eliminates duplicate files through SHA256-based deduplication.

### Binary Storage Layout

```mermaid
graph TD
    Binary["Binary File"] --> SHA256["Calculate SHA256"]
    SHA256 --> HashValue["e.g., abcd1234ef567890..."]
    
    HashValue --> Level1["storage/binaries/a/"]
    Level1 --> Level2["b/"]
    Level2 --> FinalFile["abcd1234ef567890..."]
    
    AnalysisDir["Analysis Directory"] --> Symlink["binary (symlink)"]
    Symlink -.-> FinalFile
    
    style FinalFile fill:#f9f9f9
    style Symlink fill:#e1f5fe
```

**Binary Storage Deduplication Architecture**

### Binaries Class Operations

The `Binaries` class manages the storage hierarchy:

```python
# Storage depth configuration
DEPTH = 2  # Creates 2-level directory nesting

# Path calculation: sha256 -> /a/b/abcd1234ef567890...
path, dir_path = Binaries.path(binary_dir, sha256_hash)

# Atomic storage with deduplication
binary_file = Binaries.store(Paths.binaries(), file_helper)
```

**Key Features:**
- **Content Addressing**: Files stored by SHA256 hash
- **Automatic Deduplication**: Identical files share single storage location
- **Atomic Operations**: Safe concurrent access during storage
- **Symlink References**: Analysis directories link to shared binaries

Sources: [common/cuckoo/common/storage.py:859-891]()

### File Helper Classes

The system provides two file abstraction classes:

#### File Class
For filesystem-based files:
- Lazy hash calculation
- Chunk-based reading for large files
- MIME type detection via `sflock.magic`
- Safe copy operations

#### InMemoryFile Class  
For in-memory data:
- Immediate hash calculation
- Same interface as `File` class
- Direct buffer operations

Both classes provide the same interface for hash access (`md5`, `sha1`, `sha256`, `sha512`) and metadata extraction.

Sources: [common/cuckoo/common/storage.py:926-1101]()

## Database Design and Models

Cuckoo3 uses multiple SQLite databases for different data persistence needs, each with its own schema and migration system.

### Primary Database Models

```mermaid
erDiagram
    Analysis {
        string id PK
        string kind
        datetime created_on
        string state
        integer priority
        integer score
        string location
    }
    
    Task {
        string id PK
        string kind
        integer number
        datetime created_on
        string analysis_id FK
        integer priority
        string state
        string machine
        string machine_tags
        string platform
        string os_version
        integer score
    }
    
    Target {
        string analysis_id PK
        string category
        text target
        text media_type
        string md5
        string sha1
        string sha256
        string sha512
    }
    
    Analysis ||--|| Target : "has"
    Analysis ||--o{ Task : "contains"
```

**Core Database Schema Relationships**

### Database Management System

The `DBMS` class provides database lifecycle management:

| Feature | Implementation |
|---------|---------------|
| **Connection Management** | SQLAlchemy with NullPool for SQLite |
| **Schema Versioning** | Alembic integration for migrations |
| **Table Creation** | Automatic schema creation |
| **Migration Detection** | Version comparison and migration triggers |

Sources: [common/cuckoo/common/db.py:128-196]()

### Task Queue Database

A separate database manages the task scheduling queue:

```mermaid
graph LR
    QueuedTask["QueuedTask Table"] --> TaskAttribs["id, kind, analysis_id<br/>priority, platform<br/>os_version, machine_tags<br/>route, dephash"]
    
    TaskQuery["TaskQuery"] --> TempTable["Ignore Table<br/>(temporary)"]
    TaskQuery --> QueuedTask
    
    TaskQueue["TaskQueue"] --> TaskQuery
    TaskQueue --> Scheduling["Task Scheduling<br/>Priority-based<br/>Deduplication"]
```

**Task Queue Database Architecture**

The task queue implements:
- **Priority Scheduling**: Tasks ordered by priority and creation time
- **Deduplication**: Hash-based duplicate task detection
- **Temporary Ignore Lists**: Session-based task filtering
- **Bulk Operations**: Efficient multi-task queuing

Sources: [core/cuckoo/taskqueue.py:38-329]()

## File Operations and Safety

Cuckoo3 implements atomic file operations to ensure data consistency during concurrent access and system failures.

### Safe File Operations

```mermaid
sequenceDiagram
    participant Caller
    participant SafeOp as "Safe Operation"
    participant TempFile as "Temporary File"
    participant FinalFile as "Final Destination"
    
    Caller->>SafeOp: safe_copyfile(source, dest)
    SafeOp->>SafeOp: Check disk space
    SafeOp->>TempFile: Create .uuid temp file
    SafeOp->>TempFile: Copy/write data
    SafeOp->>FinalFile: Create exclusive lock
    SafeOp->>FinalFile: Atomic rename temp→final
    SafeOp->>Caller: Success
    
    Note over SafeOp: On failure: cleanup temp file
```

**Atomic File Operation Pattern**

### Safe Operation Functions

| Function | Purpose | Atomic Guarantee |
|----------|---------|------------------|
| `safe_copyfile()` | Copy files with collision detection | Temp file + atomic rename |
| `safe_writedata()` | Write data to new files | Exclusive create + atomic rename |
| `safe_json_dump()` | JSON serialization | Temp file + atomic replace |
| `move_file()` | Move files safely | Temp location + atomic rename |

All operations include:
- **Disk Space Validation**: Pre-operation space checks
- **Collision Detection**: Optional overwrite protection  
- **Cleanup Guarantees**: Automatic temp file removal on failure
- **UUID Temp Names**: Unique temporary file naming

Sources: [common/cuckoo/common/storage.py:770-857]()

### Deletion Safety

File deletion operations are restricted to approved directory trees:

```python
# Only allowed deletion paths are tracked
_allowed_deletion_dirs = set()

# CWD automatically added to allowed paths
_add_deletion_dir(cuckoocwd.root)

# All deletions validated against allowed paths
def delete_file(path):
    if not _deletion_allowed(path):
        raise OSError("Deletion outside allowed directories")
```

This prevents accidental deletion of system files outside the CWD.

Sources: [common/cuckoo/common/storage.py:41-62](), [common/cuckoo/common/storage.py:1117-1144]()

## Configuration and Metadata Storage

Configuration files and system metadata follow organized storage patterns that support versioning and migration.

### Configuration File Organization

```mermaid
graph TD
    ConfDir["conf/"] --> MainConfigs["cuckoo.yaml<br/>processing.yaml<br/>web.yaml"]
    ConfDir --> SubPackages["subpackage/"]
    SubPackages --> SubConfigs["config.yaml<br/>.versions"]
    
    Versions[".versions"] --> PackageVersions["Package versions<br/>for migration detection"]
    
    Generated["operational/generated/"] --> NodeInfos["nodeinfos.json"]
    Generated --> MachineStates["machinestates.json"]
    
    style Versions fill:#f9f9f9
    style NodeInfos fill:#e1f5fe
    style MachineStates fill:#e1f5fe
```

**Configuration and Metadata Storage Layout**

### Version Tracking System

The `ConfigVersions` class manages configuration file versioning:

```python
# Per-package version tracking
versions_file = Paths.config_versionfile(subpkg="processing")
config_versions = ConfigVersions(versions_file, "cuckoo.processing")

# Migration detection
if config_versions.is_outdated(config_name):
    # Trigger migration process
```

**Features:**
- **Per-Package Versioning**: Independent version tracking for each subpackage
- **Migration Detection**: Automatic detection of outdated configurations
- **Version Persistence**: JSON-based version storage
- **Update Tracking**: Modification time monitoring

Sources: [common/cuckoo/common/storage.py:1164-1209]()

### Runtime State Storage

Operational state is stored in generated files:

| File | Purpose | Update Frequency |
|------|---------|-----------------|
| `nodeinfos.json` | Node information dump | Every 5 minutes |
| `machinestates.json` | Machine state tracking | On state changes |
| Unix sockets | IPC communication | Runtime |

These files support distributed operation and state recovery across system restarts.

Sources: [common/cuckoo/common/storage.py:624-729]()

## Data Migration and Versioning

Cuckoo3 implements comprehensive migration systems for both database schemas and CWD files to support seamless upgrades.

### Migration Architecture

```mermaid
graph LR
    Upgrade["System Upgrade"] --> VersionCheck["Version Detection"]
    VersionCheck --> DBMigration["Database Migration<br/>(Alembic)"]
    VersionCheck --> CWDMigration["CWD File Migration"]
    VersionCheck --> ConfigMigration["Config Migration"]
    
    DBMigration --> AlembicVersions["alembic_version tables"]
    CWDMigration --> VersionFiles[".versions files"]
    ConfigMigration --> ConfigVersions["Config .versions"]
    
    AlembicVersions --> Validation["Migration Validation"]
    VersionFiles --> Validation
    ConfigVersions --> Validation
```

**Migration System Components**

### Database Migration

Each database maintains its own Alembic version table:
- **Main Database**: `AlembicVersion` table in `cuckoo.db`
- **Task Queue**: `AlembicVersion` table in `taskqueue.db`  
- **Safelist Database**: `AlembicVersion` table in `safelist.db`

Migration detection occurs during database initialization with automatic failure on version mismatches.

Sources: [common/cuckoo/common/db.py:137-178](), [core/cuckoo/taskqueue.py:26-36]()

### CWD File Migration  

The CWD tracks package versions in `.versions` files:

```python
# Package version tracking
package_versions = get_package_versions()
cuckoocwd.write_versions_file(cwd_root)

# Migration detection on CWD activation
outdated = cuckoocwd.discover_outdated_versions()
if outdated:
    raise CWDOutdatedError("Migration required")
```

This ensures CWD files remain synchronized with installed package versions.

Sources: [common/cuckoo/common/storage.py:192-270](), [common/cuckoo/common/storage.py:295-331]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mkdocs.yml](docs/mkdocs.yml)
- [install.sh](install.sh)
- [processing/cuckoo/processing/abtracts.py](processing/cuckoo/processing/abtracts.py)
- [processing/cuckoo/processing/cfgextr/__init__.py](processing/cuckoo/processing/cfgextr/__init__.py)
- [processing/cuckoo/processing/cfgextr/cfgextr.py](processing/cuckoo/processing/cfgextr/cfgextr.py)
- [processing/cuckoo/processing/cfgextr/emotet.py](processing/cuckoo/processing/cfgextr/emotet.py)
- [processing/cuckoo/processing/post/cfgextr.py](processing/cuckoo/processing/post/cfgextr.py)
- [processing/cuckoo/processing/signatures/pattern.py](processing/cuckoo/processing/signatures/pattern.py)

</details>



This document provides comprehensive instructions for installing and configuring Cuckoo3, a malware analysis sandbox system. It covers the complete installation process from system dependencies through initial configuration and verification.

For detailed configuration of specific components after installation, see [Configuration](#5). For creating virtual machines and machinery modules, see [Creating](#7). For troubleshooting installation issues, see [Troubleshooting](#8).

## Installation Overview

Cuckoo3 consists of multiple Python packages that work together to provide a complete malware analysis platform. The installation process involves setting up system dependencies, installing Python packages, and configuring the core components.

```mermaid
flowchart TD
    Start["Installation Start"] --> SysDeps["Install System Dependencies"]
    SysDeps --> GitDeps["Install Git Dependencies"]
    GitDeps --> LocalPkgs["Install Local Packages"]
    LocalPkgs --> Config["Initial Configuration"]
    Config --> Verify["Verification"]
    Verify --> Complete["Installation Complete"]
    
    GitDeps --> peepdf["peepdf<br/>PDF Analysis"]
    GitDeps --> sflock["sflock<br/>Archive Extraction"]
    GitDeps --> roach["roach<br/>Binary Analysis"]
    GitDeps --> httpreplay["httpreplay<br/>Network Replay"]
    
    LocalPkgs --> common["./common<br/>Shared Utilities"]
    LocalPkgs --> processing["./processing<br/>Analysis Pipeline"]
    LocalPkgs --> machineries["./machineries<br/>VM Management"]
    LocalPkgs --> web["./web<br/>Web Interface"]
    LocalPkgs --> node["./node<br/>Distributed Nodes"]
    LocalPkgs --> core["./core<br/>Core Engine"]
```

*Sources: [install.sh:1-26](), [docs/mkdocs.yml:60-66]()*

## System Requirements

Before installing Cuckoo3, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (Ubuntu/Debian recommended) |
| Python | 3.8+ |
| Package Manager | pip |
| Virtualization | KVM/QEMU, VirtualBox, or VMware |
| Memory | Minimum 8GB RAM (16GB+ recommended) |
| Storage | 100GB+ available space |
| Network | Isolated network configuration |

## Installation Process

### Step 1: System Dependencies

Install required system packages and dependencies. This typically includes Python development headers, virtualization tools, and network utilities.

### Step 2: Python Dependencies

The installation script handles Python package dependencies in a specific order to ensure compatibility:

```mermaid
flowchart LR
    wheel["wheel"] --> requests["requests"]
    requests --> GitPackages["Git-based Packages"]
    GitPackages --> LocalPackages["Local Packages"]
    
    subgraph "Git Dependencies"
        peepdf["cert-ee/peepdf<br/>PDF Analysis"]
        sflock["cert-ee/sflock<br/>Archive Handling"] 
        roach["cert-ee/roach<br/>Binary Analysis"]
        httpreplay["cert-ee/httpreplay<br/>Network Capture"]
    end
    
    subgraph "Local Package Order"
        common["./common"]
        processing["./processing"]
        machineries["./machineries"] 
        web["./web"]
        node["./node"]
        core["./core"]
    end
    
    GitPackages --> peepdf
    GitPackages --> sflock
    GitPackages --> roach
    GitPackages --> httpreplay
    
    LocalPackages --> common
    common --> processing
    processing --> machineries
    machineries --> web
    web --> node
    node --> core
```

*Sources: [install.sh:3-10](), [install.sh:11-25]()*

### Step 3: Automated Installation

The provided installation script automates the entire process:

The script performs the following operations:
1. Upgrades `wheel` and `requests` packages
2. Installs Git-based dependencies from the cert-ee organization
3. Installs local packages in dependency order
4. Validates each installation step

*Sources: [install.sh:11-25]()*

### Step 4: Package Installation Details

Each local package serves a specific role in the Cuckoo3 ecosystem:

| Package | Purpose | Key Components |
|---------|---------|----------------|
| `./common` | Shared utilities and base classes | Package enumeration, storage utilities |
| `./processing` | Analysis pipeline and processors | Signature matching, config extraction |
| `./machineries` | Virtual machine management | VM lifecycle, snapshots |
| `./web` | Web interface and API | Dashboard, submission forms |
| `./node` | Distributed analysis nodes | Remote execution, result collection |
| `./core` | Core orchestration engine | State management, workflow |

*Sources: [install.sh:11](), [processing/cuckoo/processing/abtracts.py:5-41](), [processing/cuckoo/processing/post/cfgextr.py:21-28]()*

## Component Architecture

Understanding the relationship between installed components helps with configuration and troubleshooting:

```mermaid
graph TB
    subgraph "Core Components"
        CoreEngine["Core Engine<br/>cuckoo.core"]
        StateController["State Controller<br/>Analysis workflow"]
        TaskQueue["Task Queue<br/>Task scheduling"]
    end
    
    subgraph "Processing Pipeline"
        ProcessingModule["Processing Module<br/>cuckoo.processing"]
        Processor["Processor<br/>Base class"]
        ConfigExtractor["ConfigExtractor<br/>Malware config extraction"]
        PatternSignature["PatternSignature<br/>Signature matching"]
    end
    
    subgraph "Infrastructure"
        Machinery["Machinery<br/>VM management"]
        WebInterface["Web Interface<br/>UI and API"]
        Node["Node<br/>Distributed execution"]
    end
    
    subgraph "External Dependencies"
        peepdf["peepdf<br/>PDF analysis"]
        sflock["sflock<br/>Archive extraction"] 
        roach["roach<br/>Binary analysis"]
        httpreplay["httpreplay<br/>Network replay"]
    end
    
    CoreEngine --> StateController
    StateController --> TaskQueue
    TaskQueue --> ProcessingModule
    
    ProcessingModule --> Processor
    Processor --> ConfigExtractor
    Processor --> PatternSignature
    
    CoreEngine --> Machinery
    CoreEngine --> WebInterface
    CoreEngine --> Node
    
    ProcessingModule --> peepdf
    ProcessingModule --> sflock
    ProcessingModule --> roach
    ProcessingModule --> httpreplay
```

*Sources: [processing/cuckoo/processing/abtracts.py:5-41](), [processing/cuckoo/processing/post/cfgextr.py:9-17](), [processing/cuckoo/processing/cfgextr/cfgextr.py:189-194](), [processing/cuckoo/processing/signatures/pattern.py:924-935]()*

## Post-Installation Configuration

After successful installation, several configuration steps are required:

### Core Configuration
- Database setup and connection
- Working directory configuration
- Logging configuration

### Machinery Configuration  
- Virtual machine templates
- Hypervisor connection settings
- Network configuration

### Processing Configuration
- Signature databases
- Analysis timeouts
- Processor modules

For detailed configuration instructions, see [Core Configuration](#5.1), [Machinery Configuration](#5.2), and [Processing Configuration](#5.3).

## Verification

Verify the installation by checking that all components are properly installed and can import correctly:

1. **Package Verification**: Ensure all packages are installed without import errors
2. **Database Connectivity**: Verify database connections work
3. **Machinery Access**: Test virtual machine management functionality
4. **Web Interface**: Confirm the web interface starts correctly

## Installation Error Handling

The installation script includes error checking and will exit if any package fails to install:

*Sources: [install.sh:15-25]()*

Common installation issues include:
- Missing system dependencies
- Python version compatibility
- Network connectivity for Git packages
- Permission issues with package directories

For troubleshooting specific installation errors, see [Common Errors](#8).

## Next Steps

After successful installation:

1. Configure core settings - see [Core Configuration](#5.1)
2. Set up virtual machines - see [Creating Virtual Machines](#7)
3. Configure machinery modules - see [Machinery Configuration](#5.2)  
4. Test the web interface - see [Web UI Guide](#4)

*Sources: [docs/mkdocs.yml:54-87]()*

---

# Page: User Interface Guide

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/cuckoo/web/clientsrc/docs/ui-kit/list.md](web/cuckoo/web/clientsrc/docs/ui-kit/list.md)
- [web/cuckoo/web/clientsrc/docs/ui-kit/tab.md](web/cuckoo/web/clientsrc/docs/ui-kit/tab.md)
- [web/cuckoo/web/clientsrc/sass/_box.sass](web/cuckoo/web/clientsrc/sass/_box.sass)
- [web/cuckoo/web/clientsrc/sass/_column.sass](web/cuckoo/web/clientsrc/sass/_column.sass)
- [web/cuckoo/web/clientsrc/sass/_footer.sass](web/cuckoo/web/clientsrc/sass/_footer.sass)
- [web/cuckoo/web/clientsrc/sass/_form.sass](web/cuckoo/web/clientsrc/sass/_form.sass)
- [web/cuckoo/web/clientsrc/sass/_helpers.sass](web/cuckoo/web/clientsrc/sass/_helpers.sass)
- [web/cuckoo/web/clientsrc/sass/_list.sass](web/cuckoo/web/clientsrc/sass/_list.sass)
- [web/cuckoo/web/clientsrc/sass/_misc.sass](web/cuckoo/web/clientsrc/sass/_misc.sass)
- [web/cuckoo/web/clientsrc/sass/_navbar.sass](web/cuckoo/web/clientsrc/sass/_navbar.sass)
- [web/cuckoo/web/clientsrc/sass/_reset.sass](web/cuckoo/web/clientsrc/sass/_reset.sass)
- [web/cuckoo/web/clientsrc/sass/_section.sass](web/cuckoo/web/clientsrc/sass/_section.sass)
- [web/cuckoo/web/clientsrc/sass/_tab.sass](web/cuckoo/web/clientsrc/sass/_tab.sass)
- [web/cuckoo/web/clientsrc/sass/_table.sass](web/cuckoo/web/clientsrc/sass/_table.sass)
- [web/cuckoo/web/clientsrc/sass/_typography.sass](web/cuckoo/web/clientsrc/sass/_typography.sass)
- [web/cuckoo/web/static/css/ui.css](web/cuckoo/web/static/css/ui.css)
- [web/cuckoo/web/templates/partial/footer.html.jinja2](web/cuckoo/web/templates/partial/footer.html.jinja2)
- [web/cuckoo/web/templates/partial/navbar.html.jinja2](web/cuckoo/web/templates/partial/navbar.html.jinja2)
- [web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2](web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2)

</details>



This guide provides a comprehensive overview of Cuckoo3's web user interface, covering the overall design system, navigation structure, core UI components, and user interaction patterns. The interface is built on a custom CSS framework designed specifically for malware analysis workflows.

For specific workflow guidance, see [Dashboard and Statistics](#4.1), [Submitting Samples](#4.2), [Analysis Results](#4.3), and [Search and Discovery](#4.4). For backend API architecture details, see [Web Interface Architecture](#2.2).

## UI Architecture Overview

The Cuckoo3 web interface follows a modular component-based architecture with a custom CSS framework built using SASS. The system provides both light and dark themes with responsive design principles.

```mermaid
graph TB
    subgraph "Frontend Architecture"
        Templates["`Templates Layer
        • navbar.html.jinja2
        • footer.html.jinja2
        • partial templates`"]
        
        SASS["`SASS Framework
        • _ui.sass (main)
        • _table.sass
        • _form.sass
        • _button.sass`"]
        
        Components["`UI Components
        • .navbar system
        • .table with sorting
        • .form controls
        • .box containers`"]
    end
    
    subgraph "Navigation Structure"
        NavBar["`Navbar Links
        • Analyses/index
        • Dashboard
        • Compare/index
        • Submit/index`"]
        
        TabBars["`Tab Navigation
        • .tabbar containers
        • .tabbar-link elements
        • Active state management`"]
    end
    
    subgraph "Core UI Elements"
        Tables["`Data Tables
        • .table.has-striped-rows
        • .has-sort columns
        • Responsive layouts`"]
        
        Forms["`Form System
        • .field containers
        • .control wrappers
        • .input validation`"]
        
        Layout["`Layout System
        • .container sizing
        • .columns flexbox
        • .section spacing`"]
    end
    
    Templates --> Components
    SASS --> Components
    NavBar --> TabBars
    Components --> Tables
    Components --> Forms
    Components --> Layout
```

Sources: [web/cuckoo/web/static/css/ui.css:1-65516](), [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-34](), [web/cuckoo/web/clientsrc/sass/_table.sass:1-239]()

## Navigation System

The primary navigation is implemented through the `.navbar` component with distinct sections for different functional areas.

### Main Navigation Structure

```mermaid
graph LR
    subgraph "Navbar Component Structure"
        Logo["`navbar-logo
        • Cuckoo3 branding
        • Logo image asset`"]
        
        Start["`navbar-start
        • Primary navigation
        • Analyses, Dashboard, Compare, Submit`"]
        
        End["`navbar-end
        • Secondary features
        • Search, Settings, Loader`"]
        
        Toggle["`navbar-toggle
        • Mobile hamburger menu
        • Responsive behavior`"]
    end
    
    subgraph "Navigation Routes"
        AnalysesRoute["`'Analyses/index'
        • Main analysis listing
        • Task management`"]
        
        DashboardRoute["`'Dashboard'
        • Statistics overview
        • System status`"]
        
        SubmitRoute["`'Submit/index'
        • File upload interface
        • Analysis configuration`"]
        
        SearchRoute["`'Search/index'
        • Analysis search
        • Filter capabilities`"]
    end
    
    Start --> AnalysesRoute
    Start --> DashboardRoute
    Start --> SubmitRoute
    End --> SearchRoute
```

The navbar uses a responsive design that collapses into a hamburger menu on mobile devices. The active page highlighting is controlled through the `active_page` template variable.

Sources: [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-34](), [web/cuckoo/web/clientsrc/sass/_navbar.sass:1-101]()

## Core UI Components

### Table System

The table component provides sophisticated data display capabilities with sorting, theming, and responsive behavior:

```mermaid
graph TB
    subgraph "Table Component Classes"
        BaseTable["`table
        • Base table styling
        • Border collapse behavior`"]
        
        TableMods["`Table Modifiers
        • .has-border
        • .has-striped-rows
        • .has-sticky-header`"]
        
        CellTypes["`Cell Types
        • th.has-sort (sortable headers)
        • td.is-auto-width
        • td.has-ellipsis`"]
        
        SortStates["`Sort States
        • .has-sort.is-asc
        • .has-sort.is-desc
        • Unsorted state`"]
    end
    
    subgraph "Table Features"
        Responsive["`Responsive Design
        • Column auto-sizing
        • Mobile adaptations
        • Horizontal scrolling`"]
        
        Theming["`Theme Support
        • Light/dark mode
        • Row highlighting
        • Border adaptations`"]
        
        Interaction["`User Interaction
        • Click-to-sort
        • Row hover effects
        • Selection states`"]
    end
    
    BaseTable --> TableMods
    TableMods --> CellTypes
    CellTypes --> SortStates
    BaseTable --> Responsive
    BaseTable --> Theming
    CellTypes --> Interaction
```

Sources: [web/cuckoo/web/clientsrc/sass/_table.sass:1-239](), [web/cuckoo/web/static/css/ui.css:767-1578]()

### Form System

The form framework provides comprehensive input handling with validation and responsive layouts:

Key form classes include:
- `.field` - Form field container with margin and layout control
- `.control` - Input control wrapper with positioning and validation states  
- `.input` - Base input styling with focus states and theming
- `.label` - Form labels with consistent typography
- `.field.is-inline` - Inline form layouts using flexbox

Special form components:
- `.multi-toggle` - Radio button groups styled as toggle switches
- `.control.is-file` - File upload controls with custom styling
- `.control.has-addon` - Input fields with icon addons

Sources: [web/cuckoo/web/clientsrc/sass/_form.sass:1-240]()

### Layout System

The layout framework uses a flexbox-based column system:

- `.container` - Main content container with responsive width constraints
- `.columns` - Flexbox container for column layouts
- `.column` - Individual column with flexible sizing options
- `.section` - Content sections with consistent padding

Layout modifiers include sizing (`.is-auto`, `.is-fill`), alignment (`.is-vcenter`, `.is-center`), and responsive behavior.

Sources: [web/cuckoo/web/clientsrc/sass/_column.sass:1-72](), [web/cuckoo/web/static/css/ui.css:409-582]()

## Theme System

Cuckoo3 implements a comprehensive theming system supporting light, dark, and automatic modes based on system preferences.

### Theme Implementation

```mermaid
graph TB
    subgraph "Theme Classes"
        ThemeAuto["`is-theme-auto
        • System preference detection
        • Automatic switching`"]
        
        ThemeDark["`is-theme-dark
        • Forced dark mode
        • Manual selection`"]
        
        ThemeLight["`Default (no class)
        • Light mode styling
        • Default state`"]
    end
    
    subgraph "Theme Controls"
        Toggle["`dark-mode-toggle
        • Range input slider
        • Three position states
        • Cookie persistence`"]
        
        MediaQuery["`@media prefers-color-scheme
        • System detection
        • Automatic application`"]
    end
    
    subgraph "Component Theming"
        Colors["`Color Variables
        • $background-dark
        • $text-color-dark
        • $border-dark`"]
        
        Components["`Component Adaptation
        • Table row colors
        • Button states
        • Border colors`"]
    end
    
    Toggle --> ThemeAuto
    Toggle --> ThemeDark
    MediaQuery --> ThemeAuto
    ThemeAuto --> Colors
    ThemeDark --> Colors
    Colors --> Components
```

The theme toggle is implemented as a three-position range input located in the footer, allowing users to select between light, dark, and automatic modes. The selection is persisted via cookies.

Sources: [web/cuckoo/web/templates/partial/footer.html.jinja2:14-42](), [web/cuckoo/web/clientsrc/sass/_misc.sass:126-196]()

## Responsive Design

The interface adapts to different screen sizes using CSS media queries with a mobile breakpoint at 40rem (640px).

### Responsive Behaviors

- **Navigation**: Navbar collapses to hamburger menu on mobile
- **Tables**: Horizontal scrolling on narrow screens
- **Columns**: Stack vertically on mobile devices
- **Forms**: Full-width inputs and simplified layouts
- **Containers**: Adjusted padding and margins

The responsive system ensures usability across desktop, tablet, and mobile devices while maintaining the full feature set of the interface.

Sources: [web/cuckoo/web/clientsrc/sass/_navbar.sass:69-101](), [web/cuckoo/web/clientsrc/sass/_column.sass:65-72]()

## Key Interface Elements

### Tab Navigation

Secondary navigation within sections uses the `.tabbar` component:

```mermaid
graph LR
    subgraph "Tab Components"
        TabBar["`tabbar
        • Container for tabs
        • Bottom border styling`"]
        
        TabLink["`tabbar-link
        • Individual tab element
        • Active state indicator`"]
        
        TabButton["`tabbar-button
        • Action buttons in tabs
        • Right-aligned placement`"]
    end
    
    subgraph "Tab States"
        Active["`is-active
        • Blue bottom border
        • Bold font weight`"]
        
        Responsive["`is-rs-static
        • Hide inactive on mobile
        • Show only active tab`"]
    end
    
    TabBar --> TabLink
    TabBar --> TabButton
    TabLink --> Active
    TabBar --> Responsive
```

Sources: [web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2:1-18](), [web/cuckoo/web/clientsrc/sass/_tab.sass:1-100]()

### Data Display Components

- **Box containers** (`.box`) - Content areas with consistent padding and theming
- **Lists** (`.list`) - Various list styles including tree views and horizontal layouts  
- **Tags** - Label elements for categorization and status indication
- **Banners** - Alert and notification areas with color coding

### Interactive Elements

- **Buttons** - Multiple styles including `.is-blue`, `.is-red`, and `.is-beveled` variants
- **Popovers** - Contextual overlays for additional information
- **Loaders** - Progress indicators for asynchronous operations

The interface maintains consistency through the shared design system while providing specialized components for malware analysis workflows.

Sources: [web/cuckoo/web/clientsrc/sass/_box.sass:1-154](), [web/cuckoo/web/clientsrc/sass/_list.sass:1-216](), [web/cuckoo/web/static/css/ui.css:589-729]()

---

# Page: Dashboard and Statistics

# Dashboard and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/cuckoo/web/clientsrc/sass/_container.sass](web/cuckoo/web/clientsrc/sass/_container.sass)
- [web/cuckoo/web/clientsrc/sass/_details.sass](web/cuckoo/web/clientsrc/sass/_details.sass)
- [web/cuckoo/web/clientsrc/sass/theme.sass](web/cuckoo/web/clientsrc/sass/theme.sass)
- [web/cuckoo/web/static/css/theme.css](web/cuckoo/web/static/css/theme.css)
- [web/cuckoo/web/static/js/search.js](web/cuckoo/web/static/js/search.js)
- [web/cuckoo/web/static/js/statistics.js](web/cuckoo/web/static/js/statistics.js)
- [web/cuckoo/web/static/js/submit.form.js](web/cuckoo/web/static/js/submit.form.js)
- [web/cuckoo/web/templates/dashboard/index.html.jinja2](web/cuckoo/web/templates/dashboard/index.html.jinja2)
- [web/cuckoo/web/templates/submit/index.html.jinja2](web/cuckoo/web/templates/submit/index.html.jinja2)

</details>



The Dashboard and Statistics system provides a centralized view of Cuckoo3 analysis metrics and operational data through interactive charts and visualizations. This system enables users to monitor system performance, analysis trends, and usage patterns through a web-based interface that dynamically loads statistical data from the API.

For information about configuring statistics collection and external analytics integrations, see [External Integrations Configuration](#5.4). For details about the underlying web interface architecture, see [Web Interface Architecture](#2.2).

## Overview

The dashboard serves as the main landing page for users, presenting key system statistics through dynamically generated charts. The system uses a feature-flag controlled architecture that can be enabled or disabled through configuration, ensuring flexibility in deployment scenarios.

```mermaid
graph TB
    subgraph "Dashboard Frontend"
        DashboardTemplate["dashboard/index.html.jinja2<br/>Main dashboard template"]
        StatisticsJS["statistics.js<br/>Chart rendering engine"]
        Loader["#statistics-loader<br/>Loading indicator"]
        Container["#statistics<br/>Chart container grid"]
    end
    
    subgraph "Chart Rendering"
        ChartJS["Chart.js Library<br/>Chart rendering"]
        Luxon["Luxon Library<br/>Date/time handling"]
        ColorScheme["Color scheme array<br/>Chart styling"]
    end
    
    subgraph "API Layer"
        StatsAPI["/api/statistics/charts<br/>Statistics endpoint"]
        FeatureFlag["statistics feature flag<br/>Enable/disable control"]
    end
    
    subgraph "Chart Types"
        BarChart["createBarChart()<br/>Bar chart renderer"]
        LineChart["createLineChart()<br/>Line chart renderer"]
    end
    
    DashboardTemplate --> StatisticsJS
    StatisticsJS --> ChartJS
    StatisticsJS --> Luxon
    StatisticsJS --> StatsAPI
    StatisticsJS --> BarChart
    StatisticsJS --> LineChart
    FeatureFlag --> DashboardTemplate
    
    Container --> BarChart
    Container --> LineChart
```

Sources: [web/cuckoo/web/templates/dashboard/index.html.jinja2:1-49](), [web/cuckoo/web/static/js/statistics.js:1-228]()

## Dashboard Architecture

The dashboard implements a modular architecture where the template provides the structure and JavaScript handles dynamic content loading and chart rendering.

### Template Structure

The dashboard template uses Jinja2 templating with feature flag integration to conditionally enable statistics functionality:

```mermaid
graph LR
    subgraph "Template Components"
        ExtendBlock["{% extends 'base.html.jinja2' %}"]
        FeatureCheck["{% if 'statistics' | feature_enabled %}"]
        PageScript["{% block page_script %}"]
        LoaderElement["statistics-loader element"]
        StatsGrid["statistics grid container"]
    end
    
    subgraph "JavaScript Dependencies"
        ChartMinJS["chart.min.js"]
        LuxonJS["luxon.min.js"]
        AdapterJS["chartjs-adapter-luxon.min.js"]
        StatisticsMainJS["statistics.js"]
    end
    
    FeatureCheck --> PageScript
    PageScript --> ChartMinJS
    PageScript --> LuxonJS
    PageScript --> AdapterJS
    PageScript --> StatisticsMainJS
    
    LoaderElement --> StatsGrid
```

Sources: [web/cuckoo/web/templates/dashboard/index.html.jinja2:1-15](), [web/cuckoo/web/templates/dashboard/index.html.jinja2:44-48]()

### Grid Layout System

The dashboard uses a responsive grid layout system defined in CSS to organize chart displays:

| CSS Class | Purpose | Flexbox Properties |
|-----------|---------|-------------------|
| `grid-2x2` | Main container layout | Grid-based chart arrangement |
| `#statistics > .column` | Chart column styling | `flex-basis: 30%; flex-grow: 1` |
| `canvas` | Chart canvas constraints | `max-height: 40vh` |

Sources: [web/cuckoo/web/static/css/theme.css:47-55](), [web/cuckoo/web/clientsrc/sass/theme.sass:49-56]()

## Statistics Engine

The statistics engine handles data fetching, chart rendering, and error management through a comprehensive JavaScript system.

### Core Functions

```mermaid
graph TB
    subgraph "Statistics Engine Flow"
        FeatureCheck["window.statistics_enabled check"]
        GetStats["getStatistics()<br/>API data fetching"]
        RenderChart["renderChart()<br/>Chart type routing"]
        ChartView["chartView()<br/>DOM element creation"]
    end
    
    subgraph "Chart Type Handlers"
        CreateBar["createBarChart()<br/>Bar chart creation"]
        CreateLine["createLineChart()<br/>Line chart creation"]
    end
    
    subgraph "Utility Functions"
        RgbFy["rgbfy()<br/>Color conversion"]
        ViewError["viewError()<br/>Error display"]
        LoaderControl["startLoader()/stopLoader()<br/>Loading states"]
    end
    
    FeatureCheck --> GetStats
    GetStats --> RenderChart
    RenderChart --> ChartView
    RenderChart --> CreateBar
    RenderChart --> CreateLine
    
    CreateBar --> RgbFy
    CreateLine --> RgbFy
    GetStats --> ViewError
    GetStats --> LoaderControl
```

Sources: [web/cuckoo/web/static/js/statistics.js:42-46](), [web/cuckoo/web/static/js/statistics.js:200-222]()

### API Integration

The system fetches statistics data from a dedicated API endpoint using modern JavaScript fetch patterns:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `apiURL` | `window.location.origin + "/api/statistics/charts"` | Statistics data endpoint |
| `getStatistics()` | Promise-based fetch with JSON parsing | Async data retrieval |
| Error Handling | `statistics.error` response checking | API error management |

Sources: [web/cuckoo/web/static/js/statistics.js:11](), [web/cuckoo/web/static/js/statistics.js:42-46](), [web/cuckoo/web/static/js/statistics.js:52-63]()

## Chart Rendering System

The chart rendering system supports multiple chart types with consistent styling and interactive features powered by Chart.js.

### Chart Type Support

```mermaid
graph LR
    subgraph "Chart Creation Pipeline"
        ChartData["Chart data object<br/>{type, data, name, description}"]
        TypeSwitch["switch(type) statement"]
        BarHandler["case 'bar'<br/>createBarChart()"]
        LineHandler["case 'line'<br/>createLineChart()"]
        DefaultHandler["default case<br/>Error display"]
    end
    
    subgraph "Chart.js Integration"
        BarConfig["Bar chart configuration<br/>Chart.js options"]
        LineConfig["Line chart configuration<br/>Chart.js options"]
        CanvasContext["canvas.getContext('2d')<br/>Rendering context"]
    end
    
    ChartData --> TypeSwitch
    TypeSwitch --> BarHandler
    TypeSwitch --> LineHandler
    TypeSwitch --> DefaultHandler
    
    BarHandler --> BarConfig
    LineHandler --> LineConfig
    BarConfig --> CanvasContext
    LineConfig --> CanvasContext
```

Sources: [web/cuckoo/web/static/js/statistics.js:200-222](), [web/cuckoo/web/static/js/statistics.js:105-134](), [web/cuckoo/web/static/js/statistics.js:139-193]()

### Color Scheme Management

The system uses a predefined color scheme for consistent chart styling across different visualizations:

```mermaid
graph TB
    subgraph "Color Management"
        ColorScheme["colorScheme array<br/>31 predefined colors"]
        RgbFyFunction["rgbfy(hex, alpha)<br/>Hex to RGBA conversion"]
        ColorApplication["Chart styling application"]
    end
    
    subgraph "Chart Styling"
        BackgroundColors["backgroundColor<br/>Semi-transparent fills"]
        BorderColors["borderColor<br/>Solid border lines"]
        PointColors["pointBackgroundColor<br/>Line chart points"]
    end
    
    ColorScheme --> RgbFyFunction
    RgbFyFunction --> BackgroundColors
    RgbFyFunction --> BorderColors
    RgbFyFunction --> PointColors
    
    BackgroundColors --> ColorApplication
    BorderColors --> ColorApplication
    PointColors --> ColorApplication
```

Sources: [web/cuckoo/web/static/js/statistics.js:13-19](), [web/cuckoo/web/static/js/statistics.js:29-37](), [web/cuckoo/web/static/js/statistics.js:108-112]()

## Loading States and Error Handling

The dashboard implements comprehensive loading states and error handling to provide user feedback during data operations.

### Loading State Management

```mermaid
graph LR
    subgraph "Loading Indicators"
        LoaderElement["#statistics-loader<br/>Page loader element"]
        SpinnerIcon["fa-circle-notch fa-spin<br/>Loading spinner"]
        LoadingText["'Loading statistics data'<br/>Status message"]
    end
    
    subgraph "State Transitions"
        StartLoader["startLoader()<br/>Show loading state"]
        StopLoader["stopLoader()<br/>Hide loader, show content"]
        ErrorState["Error state<br/>fa-exclamation-triangle"]
    end
    
    subgraph "Loader Element Updates"
        IconClasses["Icon class manipulation"]
        TextUpdate["Status text updates"]
        VisibilityControl["Element visibility control"]
    end
    
    LoaderElement --> StartLoader
    StartLoader --> SpinnerIcon
    StartLoader --> LoadingText
    StopLoader --> IconClasses
    StopLoader --> TextUpdate
    ErrorState --> IconClasses
```

Sources: [web/cuckoo/web/templates/dashboard/index.html.jinja2:44-47](), [web/cuckoo/web/static/js/statistics.js:48](), [web/cuckoo/web/static/js/statistics.js:58-62]()

### Error Display System

The error handling system provides user-friendly error messages and visual indicators when statistics loading fails:

| Error Component | Implementation | Visual Effect |
|----------------|---------------|---------------|
| `viewError()` | Error banner creation | Red banner with warning icon |
| Icon replacement | `fa-exclamation-triangle` class | Warning triangle icon |
| Text updates | `'Loading statistics data failed.'` | Clear error message |
| Color changes | `has-text-red` class | Red text color |

Sources: [web/cuckoo/web/static/js/statistics.js:91-100](), [web/cuckoo/web/static/js/statistics.js:54-62]()

## Feature Flag Integration

The statistics system integrates with Cuckoo3's feature flag system to allow runtime enabling and disabling of statistics functionality.

```mermaid
graph TB
    subgraph "Feature Flag Check"
        JinjaCheck["{% if 'statistics' | feature_enabled %}"]
        WindowFlag["window.statistics_enabled"]
        JSCheck["if(!window.statistics_enabled)"]
    end
    
    subgraph "Conditional Loading"
        ScriptInclusion["Statistics JS inclusion"]
        RuntimeExecution["JavaScript execution"]
        ConsoleWarning["Console warning message"]
    end
    
    subgraph "Fallback Behavior"
        DisabledMessage["'Statistics feature is disabled'"]
        EarlyReturn["return; // Exit execution"]
        NoCharts["No chart rendering"]
    end
    
    JinjaCheck --> WindowFlag
    WindowFlag --> JSCheck
    JSCheck --> ConsoleWarning
    JSCheck --> EarlyReturn
    
    JinjaCheck --> ScriptInclusion
    ScriptInclusion --> RuntimeExecution
    EarlyReturn --> NoCharts
```

Sources: [web/cuckoo/web/templates/dashboard/index.html.jinja2:8-10](), [web/cuckoo/web/static/js/statistics.js:3-6]()

---

# Page: Submitting Samples

# Submitting Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/cuckoo/web/static/js/submit.settings.js](web/cuckoo/web/static/js/submit.settings.js)
- [web/cuckoo/web/static/js/ui.js](web/cuckoo/web/static/js/ui.js)
- [web/cuckoo/web/submit/urls.py](web/cuckoo/web/submit/urls.py)
- [web/cuckoo/web/submit/views.py](web/cuckoo/web/submit/views.py)
- [web/cuckoo/web/templates/submit/loading.html.jinja2](web/cuckoo/web/templates/submit/loading.html.jinja2)
- [web/cuckoo/web/templates/submit/partial/filetree.html.jinja2](web/cuckoo/web/templates/submit/partial/filetree.html.jinja2)
- [web/cuckoo/web/templates/submit/partial/machinery.html.jinja2](web/cuckoo/web/templates/submit/partial/machinery.html.jinja2)
- [web/cuckoo/web/templates/submit/partial/options.html.jinja2](web/cuckoo/web/templates/submit/partial/options.html.jinja2)
- [web/cuckoo/web/templates/submit/settings.html.jinja2](web/cuckoo/web/templates/submit/settings.html.jinja2)
- [web/cuckoo/web/uiapi/analyses/urls.py](web/cuckoo/web/uiapi/analyses/urls.py)
- [web/cuckoo/web/uiapi/analyses/views.py](web/cuckoo/web/uiapi/analyses/views.py)
- [web/cuckoo/web/uiapi/search/__init__.py](web/cuckoo/web/uiapi/search/__init__.py)
- [web/cuckoo/web/uiapi/search/urls.py](web/cuckoo/web/uiapi/search/urls.py)

</details>



This page covers the complete sample submission workflow through Cuckoo3's web interface, from initial file/URL upload through analysis configuration and execution. This includes the submission forms, analysis settings configuration, file selection for archives, and machine platform selection.

For information about viewing and interpreting completed analysis results, see [Analysis Results](#4.3). For details about the underlying analysis pipeline architecture, see [Processing Pipeline](#2.3).

## Submission Workflow Overview

The submission process in Cuckoo3 follows a multi-stage workflow that guides users from initial sample upload through detailed configuration before analysis begins.

### Submission Process Flow

```mermaid
sequenceDiagram
    participant User
    participant SubmitView as "Submit View"
    participant SubmissionAPI as "submit module"
    participant WaitIdentifyView as "WaitIdentify View"
    participant PollingAPI as "ReadyForManual API"
    participant SettingsView as "Settings View"
    participant SettingsAPI as "Settings API"
    
    User->>SubmitView: "Upload file or submit URL"
    SubmitView->>SubmissionAPI: "submit.file() or submit.url()"
    SubmissionAPI-->>SubmitView: "analysis_id"
    SubmitView->>WaitIdentifyView: "Redirect to /waitidentify/{analysis_id}"
    
    WaitIdentifyView->>User: "Show loading page"
    loop "Poll for readiness"
        WaitIdentifyView->>PollingAPI: "GET /api/analyses/{id}/manualstatus"
        alt "Still identifying (HTTP 202)"
            PollingAPI-->>WaitIdentifyView: "Status: not ready"
        else "Ready for settings (HTTP 200)"
            PollingAPI-->>WaitIdentifyView: "Location: /settings/{id}"
            WaitIdentifyView->>SettingsView: "Redirect to settings"
        end
    end
    
    SettingsView->>User: "Show configuration interface"
    User->>SettingsView: "Configure options & machines"
    SettingsView->>SettingsAPI: "PUT /api/analyses/{id}/settings"
    SettingsAPI-->>SettingsView: "Settings applied"
    SettingsView->>User: "Redirect to analysis overview"
```

Sources: [web/cuckoo/web/submit/views.py:81-132](), [web/cuckoo/web/templates/submit/loading.html.jinja2:16-52](), [web/cuckoo/web/uiapi/analyses/views.py:80-111]()

## Initial Submission

The submission process begins with the `Submit` view which handles both file uploads and URL submissions through a unified interface.

### Submit View Implementation

The `Submit` class in [web/cuckoo/web/submit/views.py:81-132]() processes initial submissions:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `get()` | Display submission form | Renders `submit/index.html.jinja2` |
| `post()` | Process file/URL submission | Validates input, creates analysis, redirects to `WaitIdentify` |

The submission logic follows this pattern:

1. **Input Validation**: URLs are validated using `_validate_website_url()` function
2. **Settings Creation**: Uses `submit.settings_maker.new_settings()` with `manual=True`
3. **Analysis Creation**: Calls either `submit.file()` or `submit.url()`
4. **Notification**: Triggers `submit.notify()` to inform the core engine
5. **Redirect**: Sends user to `WaitIdentify` view with the new `analysis_id`

### Supported Submission Types

| Type | Input Method | Validation | Processing Function |
|------|-------------|------------|-------------------|
| File Upload | `request.FILES.get("file")` | File presence check | `submit.file(path, settings, file_name)` |
| URL | `request.POST.get("url")` | `URLValidator` with custom message | `submit.url(url, settings)` |
| Password-protected Files | `request.POST.get("password")` | Optional, stored in settings | `s_maker.set_password(password)` |

Sources: [web/cuckoo/web/submit/views.py:85-132]()

## Identification and Loading Phase

After initial submission, users are directed to a loading interface while Cuckoo3 performs file identification and prepares the analysis for configuration.

### WaitIdentify View and Polling

The `WaitIdentify` view at [web/cuckoo/web/submit/views.py:134-141]() displays a loading page that continuously polls the system for identification completion:

```mermaid
graph TD
    WaitIdentify["WaitIdentify View"] --> LoadingPage["loading.html.jinja2"]
    LoadingPage --> JSPoller["JavaScript Poller"]
    JSPoller --> ManualStatusAPI["ReadyForManual API"]
    
    ManualStatusAPI --> PendingID["States.PENDING_IDENTIFICATION<br/>HTTP 202"]
    ManualStatusAPI --> WaitingManual["States.WAITING_MANUAL<br/>HTTP 200 + Location"]
    ManualStatusAPI --> NoSelected["States.NO_SELECTED<br/>Redirect to overview"]
    ManualStatusAPI --> NotFound["Analysis not found<br/>HTTP 404"]
    
    PendingID --> JSPoller
    WaitingManual --> SettingsRedirect["Redirect to Settings"]
    NoSelected --> OverviewRedirect["Redirect to Overview"]
```

The polling mechanism in [web/cuckoo/web/templates/submit/loading.html.jinja2:16-52]() implements these states:

- **HTTP 202**: Identification still in progress, continue polling
- **HTTP 200**: Ready for manual configuration, redirect to settings
- **HTTP 404**: Analysis not found, show error

Sources: [web/cuckoo/web/submit/views.py:134-141](), [web/cuckoo/web/templates/submit/loading.html.jinja2:8-56](), [web/cuckoo/web/uiapi/analyses/views.py:80-111]()

## Settings Configuration Interface

Once identification completes, users access the comprehensive settings interface through the `Settings` view which provides detailed control over analysis parameters.

### Settings View Structure

The `Settings` view at [web/cuckoo/web/submit/views.py:143-183]() renders the main configuration interface:

```mermaid
graph TB
    SettingsView["Settings View"] --> StateCheck["Check States.WAITING_MANUAL"]
    StateCheck --> AnalysisRetrieval["retriever.get_analysis()"]
    AnalysisRetrieval --> ContextBuilding["Build template context"]
    
    ContextBuilding --> PossibleSettings["possible_settings<br/>• platforms<br/>• routes<br/>• browsers"]
    ContextBuilding --> DefaultSettings["default_settings<br/>from settings_maker"]
    ContextBuilding --> AnalysisData["analysis object<br/>category, target info"]
    
    StateCheck --> FileTree["File analysis:<br/>get_filetree_dict()"]
    
    ContextBuilding --> TemplateRender["settings.html.jinja2"]
    TemplateRender --> TabInterface["Tabbed Interface:<br/>Options | Machines"]
```

### Template Structure

The settings template [web/cuckoo/web/templates/submit/settings.html.jinja2:24-118]() provides a tabbed interface:

| Tab | Template Include | Purpose |
|-----|------------------|---------|
| Options | `submit/partial/options.html.jinja2` | Global analysis settings, timeouts, routing |
| Machines | `submit/partial/machinery.html.jinja2` | Platform selection and machine-specific config |

Sources: [web/cuckoo/web/submit/views.py:143-183](), [web/cuckoo/web/templates/submit/settings.html.jinja2:84-96]()

## File Selection for Archives

For file submissions that contain multiple files (archives, containers), Cuckoo3 provides an interactive file tree for selecting which files to analyze.

### File Tree Implementation

The file tree is generated by `analyses.get_filetree_dict()` and rendered using [web/cuckoo/web/templates/submit/partial/filetree.html.jinja2:2-62]():

```mermaid
graph TD
    UnpackedData["unpacked data from<br/>get_filetree_dict()"] --> FileTree["filetree.html.jinja2"]
    
    FileTree --> TreeStructure["Recursive tree structure<br/>with child.children loops"]
    TreeStructure --> NodeTypes["Node Types:<br/>• directory<br/>• container<br/>• file"]
    
    NodeTypes --> SelectionLogic["Selection Logic"]
    SelectionLogic --> Selectable["child.selectable files<br/>radio button selection"]
    SelectionLogic --> Uninteresting["data-uninteresting<br/>hidden by default"]
    SelectionLogic --> Disabled["has_error files<br/>disabled inputs"]
    
    TreeStructure --> UIFeatures["UI Features"]
    UIFeatures --> ToggleHidden["Toggle disabled files<br/>show/hide uninteresting"]
    UIFeatures --> CountHidden["Count hidden files<br/>display in toggle label"]
```

### File Selection JavaScript Logic

The file tree behavior is managed by `fileTreeHandler()` in [web/cuckoo/web/static/js/submit.settings.js:164-186]():

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `countHidden()` | Count uninteresting files | `querySelectorAll('input[data-uninteresting]').length` |
| `setCount()` | Update hidden file count display | Updates span with count number |
| `toggleDisabled()` | Show/hide uninteresting files | Toggles visibility and applies blink effect |

Sources: [web/cuckoo/web/templates/submit/partial/filetree.html.jinja2:1-62](), [web/cuckoo/web/static/js/submit.settings.js:164-186]()

## Analysis Options Configuration

The options tab provides comprehensive control over analysis parameters including timeouts, priorities, network routing, and advanced settings.

### Global Analysis Options

The options interface in [web/cuckoo/web/templates/submit/partial/options.html.jinja2:1-212]() provides these configuration categories:

#### Core Settings

| Setting | Input Type | Options | Purpose |
|---------|------------|---------|---------|
| Timeout | Radio buttons | 30s, 1min, 2min, custom | Analysis execution duration |
| Priority | Select dropdown | Low (1), Medium (2), High (3) | Queue priority for task scheduling |
| Network Routing | Radio buttons | None, Drop, Internet, VPN | Network connectivity type |
| VPN Country | Select dropdown | Available countries | VPN endpoint selection (when VPN routing enabled) |

#### Advanced Options (Collapsible)

| Setting | Input Type | Default | Purpose |
|---------|------------|---------|---------|
| Use original filename | Checkbox | Unchecked | Override file type detection |
| Launch command | Text input | Empty | Custom execution command with `%PAYLOAD%` placeholder |
| Disable behavioral tracking | Checkbox | Unchecked | Skip monitoring during execution |
| Custom options | Key-value table | Empty | Additional analysis parameters |

### JavaScript Settings Model

The `Model` object in [web/cuckoo/web/static/js/submit.settings.js:20-146]() provides a reactive interface to form values:

```mermaid
graph LR
    FormInputs["DOM Form Inputs"] --> ModelGetters["Model Property Getters"]
    ModelGetters --> SerializeMethod["serialize() method"]
    SerializeMethod --> SettingsObject["Settings JSON Object"]
    
    ModelGetters --> fileid["fileid: selected file ID"]
    ModelGetters --> timeout["timeout: parsed timeout value"]
    ModelGetters --> priority["priority: integer priority"]
    ModelGetters --> route["route: {type, options}"]
    ModelGetters --> platforms["platforms: machine configs"]
    ModelGetters --> options["options: custom key-value pairs"]
```

Sources: [web/cuckoo/web/templates/submit/partial/options.html.jinja2:8-125](), [web/cuckoo/web/static/js/submit.settings.js:20-146]()

## Machine and Platform Selection

The machinery tab allows users to specify which operating systems and versions should be used for analysis, with per-machine configuration options.

### Platform Selection Interface

The machinery interface in [web/cuckoo/web/templates/submit/partial/machinery.html.jinja2:1-48]() provides:

1. **Automatic Selection**: Checkbox to let Cuckoo3 choose optimal platforms
2. **Manual Selection**: OS and version dropdowns with "Add Platform" button
3. **Machine List**: Dynamic list of selected platforms with individual configuration

### Machine Configuration Options

Each added machine supports these per-platform settings:

| Setting Category | Options | Implementation |
|------------------|---------|----------------|
| **Tags** | Comma-separated tag list | `handleTagInput()` function with dynamic tag creation |
| **Network Routing** | Override global routing per machine | Radio buttons for None/Drop/Internet/VPN |
| **Browser** | Platform-specific browser selection | Dropdown (URL analysis only) |
| **Commands** | Custom launch commands | Text input with `%PAYLOAD%` placeholder |

### Platform Management JavaScript

The `platformHandler()` function in [web/cuckoo/web/static/js/submit.settings.js:190-439]() manages:

```mermaid
graph TD
    PlatformHandler["platformHandler()"] --> VersionFiltering["Platform/Version Filtering"]
    PlatformHandler --> MachineManagement["Machine Management"]
    PlatformHandler --> CountValidation["Machine Count Validation"]
    
    VersionFiltering --> PlatformChange["platforms.addEventListener('change')"]
    PlatformChange --> VersionShow["Show/hide relevant versions"]
    
    MachineManagement --> AddMachine["addMachine() function"]
    AddMachine --> MachineTemplate["Dynamic HTML template"]
    MachineTemplate --> PerMachineSettings["Per-machine routing/browser/commands"]
    
    CountValidation --> CountMachines["countMachines() function"]
    CountValidation --> EnableDisable["Enable/disable start button"]
    CountValidation --> BannerDisplay["Show validation banners"]
```

Sources: [web/cuckoo/web/templates/submit/partial/machinery.html.jinja2:13-47](), [web/cuckoo/web/static/js/submit.settings.js:190-439]()

## Settings Submission and API Integration

Once users complete their configuration, the settings are submitted to the backend via the Settings API for processing and analysis initiation.

### Settings API Endpoint

The `Settings` view in [web/cuckoo/web/uiapi/analyses/views.py:36-78]() handles settings updates:

```mermaid
graph TD
    SettingsAPI["Settings API PUT"] --> AnalysisRetrieval["analyses.get_analysis()"]
    AnalysisRetrieval --> SettingsMaker["submit.settings_maker.new_settings()"]
    
    SettingsMaker --> PasswordPropagation["Preserve existing password"]
    SettingsMaker --> DictParsing["s_maker.from_dict(request.json)"]
    SettingsMaker --> ManualFlag["s_maker.set_manual(True)"]
    SettingsMaker --> ExtractionPath["Handle fileid/extrpath"]
    
    SettingsMaker --> SettingsGeneration["s_maker.make_settings()"]
    SettingsGeneration --> SubmitSettings["submit.manual_set_settings()"]
    SubmitSettings --> JSONResponse["Return settings.to_dict()"]
```

### Frontend Submission Logic

The `finishSubmission()` function in [web/cuckoo/web/static/js/submit.settings.js:554-580]() handles form submission:

| Step | Validation | Action |
|------|------------|--------|
| **Analysis ID Check** | `!analysis_id` | Show error message |
| **File Selection Check** | `category == "file" && !Model.fileid` | Require file selection |
| **API Request** | `PUT /api/analyses/{id}/settings` | Submit `Model.stringify()` |
| **Response Handling** | Check for errors | Redirect to analysis overview or show error |

### Error Handling

Both frontend and backend implement comprehensive error handling:

- **Frontend**: `handleError()` function displays user-friendly error messages
- **Backend**: Returns JSON error responses for validation failures
- **State Validation**: Ensures analysis is in `WAITING_MANUAL` state before allowing changes

Sources: [web/cuckoo/web/uiapi/analyses/views.py:45-77](), [web/cuckoo/web/static/js/submit.settings.js:554-580](), [web/cuckoo/web/static/js/submit.settings.js:148-162]()

## Resubmission Workflow

Cuckoo3 supports resubmitting existing analyses with the same files/URLs but potentially different configurations through the `Resubmit` view.

### Resubmit Implementation

The `Resubmit` view in [web/cuckoo/web/submit/views.py:199-254]() recreates analyses from existing submissions:

1. **Analysis ID Validation**: Uses regex pattern `[0-9]{8}-[A-Z0-9]{6}` 
2. **Analysis Retrieval**: Fetches original analysis data
3. **Settings Recreation**: Preserves password and manual flag
4. **File/URL Resubmission**: Uses original target with new analysis ID
5. **Redirect**: Follows same flow as new submissions

This enables users to quickly retry analyses with different configurations while maintaining the original sample data.

Sources: [web/cuckoo/web/submit/views.py:199-254](), [web/cuckoo/web/submit/views.py:186-196]()

---

# Page: Analysis Results

# Analysis Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [processing/cuckoo/processing/data/conftemplates/irma.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/irma.yaml.jinja2)
- [processing/cuckoo/processing/data/conftemplates/mhr.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/mhr.yaml.jinja2)
- [web/cuckoo/web/static/js/hashrouter.js](web/cuckoo/web/static/js/hashrouter.js)
- [web/cuckoo/web/templates/analysis/components/compare-tasks.html.jinja2](web/cuckoo/web/templates/analysis/components/compare-tasks.html.jinja2)
- [web/cuckoo/web/templates/analysis/components/irma.html.jinja2](web/cuckoo/web/templates/analysis/components/irma.html.jinja2)
- [web/cuckoo/web/templates/analysis/components/mhr.html.jinja2](web/cuckoo/web/templates/analysis/components/mhr.html.jinja2)
- [web/cuckoo/web/templates/analysis/components/summary.html.jinja2](web/cuckoo/web/templates/analysis/components/summary.html.jinja2)
- [web/cuckoo/web/templates/analysis/index.html.jinja2](web/cuckoo/web/templates/analysis/index.html.jinja2)
- [web/cuckoo/web/templates/analysis/static.html.jinja2](web/cuckoo/web/templates/analysis/static.html.jinja2)
- [web/cuckoo/web/templates/base.html.jinja2](web/cuckoo/web/templates/base.html.jinja2)
- [web/cuckoo/web/templates/macros.html.jinja2](web/cuckoo/web/templates/macros.html.jinja2)
- [web/cuckoo/web/templates/partial/analysis-index.html.jinja2](web/cuckoo/web/templates/partial/analysis-index.html.jinja2)
- [web/cuckoo/web/templates/task/components/network.html.jinja2](web/cuckoo/web/templates/task/components/network.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/dns.html.jinja2](web/cuckoo/web/templates/task/components/network/dns.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/domain.html.jinja2](web/cuckoo/web/templates/task/components/network/domain.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/host.html.jinja2](web/cuckoo/web/templates/task/components/network/host.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/http.html.jinja2](web/cuckoo/web/templates/task/components/network/http.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/smtp.html.jinja2](web/cuckoo/web/templates/task/components/network/smtp.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/tcp.html.jinja2](web/cuckoo/web/templates/task/components/network/tcp.html.jinja2)
- [web/cuckoo/web/templates/task/components/network/udp.html.jinja2](web/cuckoo/web/templates/task/components/network/udp.html.jinja2)
- [web/cuckoo/web/templates/task/components/settings.html.jinja2](web/cuckoo/web/templates/task/components/settings.html.jinja2)
- [web/cuckoo/web/templates/task/components/suricata.html.jinja2](web/cuckoo/web/templates/task/components/suricata.html.jinja2)
- [web/cuckoo/web/templates/task/index.html.jinja2](web/cuckoo/web/templates/task/index.html.jinja2)

</details>



This page covers how to interpret and navigate analysis results in the Cuckoo3 web interface, including understanding the distinction between analysis-level and task-level reports, examining static and dynamic analysis findings, and interpreting network behavior data.

For information about submitting samples for analysis, see [Submitting Samples](#4.2). For details about searching through existing analyses, see [Search and Discovery](#4.4).

## Analysis Structure Overview

Cuckoo3 analysis results are organized in a hierarchical structure with two main levels:

```mermaid
graph TB
    Analysis["Analysis"] --> StaticResults["Static Analysis Results"]
    Analysis --> Tasks["Tasks (Dynamic Analysis)"]
    
    StaticResults --> PE["PE File Analysis"]
    StaticResults --> VirusTotal["VirusTotal Results"]
    StaticResults --> MISP["MISP Intelligence"]
    StaticResults --> IntelMQ["IntelMQ Intelligence"]
    StaticResults --> Office["Office Document Analysis"]
    
    Tasks --> Task1["Task 1 (Platform A)"]
    Tasks --> Task2["Task 2 (Platform B)"]
    Tasks --> TaskN["Task N (Platform N)"]
    
    Task1 --> TaskReport["Task Report"]
    Task1 --> NetworkAnalysis["Network Analysis"]
    Task1 --> Signatures["Signature Matches"]
    Task1 --> Screenshots["Screenshots"]
    Task1 --> Processes["Process Analysis"]
```

**Sources:** [web/cuckoo/web/templates/analysis/index.html.jinja2:96-166](), [web/cuckoo/web/templates/task/index.html.jinja2:26-27]()

## Analysis-Level Results

Analysis-level results contain static analysis findings and overall assessment data that apply to the submitted sample regardless of execution environment.

### Summary Information

The analysis summary displays core metadata and scoring information:

```mermaid
graph LR
    SummaryComponent["analysis/components/summary.html.jinja2"] --> AnalysisScore["Analysis Score (1-10)"]
    SummaryComponent --> TargetInfo["Target File Information"]
    SummaryComponent --> SubmissionData["Submission Details"]
    SummaryComponent --> SettingsInfo["Analysis Settings"]
    
    AnalysisScore --> ColorCoding["Color-coded Threat Level"]
    TargetInfo --> FileHashes["MD5/SHA1/SHA256/SHA512"]
    TargetInfo --> FileMetadata["Size, Type, Media Type"]
    SubmissionData --> SubmissionMethod["File Upload or URL"]
    SettingsInfo --> Platforms["Target Platforms"]
    SettingsInfo --> Timeout["Analysis Timeout"]
```

The summary component uses a tabbed interface with four sections accessible via `#overview:analysis`, `#overview:file-analysis`, `#overview:submission`, and `#overview:settings` hash routes.

**Sources:** [web/cuckoo/web/templates/analysis/components/summary.html.jinja2:1-253](), [web/cuckoo/web/static/js/hashrouter.js:42-76]()

### Static Analysis Components

Static analysis results are displayed through conditionally-rendered components:

| Component | Template Path | Condition |
|-----------|---------------|-----------|
| PE File Analysis | `analysis/components/pefiles.html.jinja2` | `pre.static.pe` exists |
| VirusTotal Results | `analysis/components/virustotal.html.jinja2` | `pre.virustotal` exists |
| IRMA Results | `analysis/components/irma.html.jinja2` | `pre.irma` exists |
| MHR Results | `analysis/components/mhr.html.jinja2` | `pre.mhr` exists |
| MISP Intelligence | `analysis/components/misp.html.jinja2` | `pre.misp` exists |
| IntelMQ Intelligence | `analysis/components/intelmq.html.jinja2` | `pre.intelmq` exists |
| Office Analysis | `analysis/components/office.html.jinja2` | `pre.static.office` exists |

**Sources:** [web/cuckoo/web/templates/analysis/index.html.jinja2:114-164]()

## Task-Level Results

Each task represents dynamic analysis execution on a specific platform/OS combination. Tasks contain behavioral analysis data captured during sandbox execution.

### Task Report Structure

Task reports use a modular component system defined by the `report_components` array:

```mermaid
graph TB
    TaskIndex["task/index.html.jinja2"] --> ReportComponents["report_components = ['network','misp','cfgextr','intelmq','suricata']"]
    
    ReportComponents --> Network["task/components/network.html.jinja2"]
    ReportComponents --> MISPTask["task/components/misp.html.jinja2"]  
    ReportComponents --> ConfigExtraction["task/components/cfgextr.html.jinja2"]
    ReportComponents --> IntelMQTask["task/components/intelmq.html.jinja2"]
    ReportComponents --> Suricata["task/components/suricata.html.jinja2"]
    
    TaskIndex --> CoreComponents["Core Components"]
    CoreComponents --> TaskComponent["task/components/task.html.jinja2"]
    CoreComponents --> SignaturesComponent["task/components/signatures.html.jinja2"]
    CoreComponents --> ProcessesComponent["task/components/processes.html.jinja2"]
    CoreComponents --> ScreenshotComponent["task/components/screenshot.html.jinja2"]
```

The task interface provides three main navigation tabs: "Task" (default), "Settings", and "Machine", controlled by hash routing to `#report`, `#settings`, and `#machine` respectively.

**Sources:** [web/cuckoo/web/templates/task/index.html.jinja2:26-27](), [web/cuckoo/web/templates/task/index.html.jinja2:77-108]()

### Task Navigation Sidebar

The analysis sidebar provides hierarchical navigation between analysis and task levels:

```mermaid
graph TB
    AnalysisIndex["partial/analysis-index.html.jinja2"] --> AnalysisLevel["Analysis Section"]
    AnalysisIndex --> TasksLevel["Tasks Section"]
    
    AnalysisLevel --> AnalysisLink["Analysis Link (report_page == 'sample')"]
    AnalysisLevel --> StaticComponents["Static Component Links"]
    
    TasksLevel --> TaskList["Task List (analysis.tasks)"]
    TaskList --> TaskStates["Task State Indicators"]
    TaskList --> TaskComponents["Task Component Links"]
    
    TaskStates --> Reported["Reported (with score)"]
    TaskStates --> Running["Running (spinner icon)"]
    TaskStates --> Pending["Pending (hourglass icon)"]
    TaskStates --> Error["Fatal Error (exclamation icon)"]
```

**Sources:** [web/cuckoo/web/templates/partial/analysis-index.html.jinja2:6-105]()

## Network Analysis

Network analysis results are organized into categorized views with search functionality:

### Network Component Structure

```mermaid
graph TB
    NetworkComponent["task/components/network.html.jinja2"] --> NetworkTabs["Network Analysis Tabs"]
    
    NetworkTabs --> Host["Host Communications"]
    NetworkTabs --> Domain["Domain Resolutions"] 
    NetworkTabs --> TCP["TCP Connections"]
    NetworkTabs --> UDP["UDP Communications"]
    NetworkTabs --> DNS["DNS Queries/Responses"]
    NetworkTabs --> HTTP["HTTP Requests/Responses"]
    NetworkTabs --> SMTP["SMTP Traffic"]
    
    Host --> HostTemplate["task/components/network/host.html.jinja2"]
    Domain --> DomainTemplate["task/components/network/domain.html.jinja2"]
    TCP --> TCPTemplate["task/components/network/tcp.html.jinja2"]
    UDP --> UDPTemplate["task/components/network/udp.html.jinja2"]
    DNS --> DNSTemplate["task/components/network/dns.html.jinja2"]
    HTTP --> HTTPTemplate["task/components/network/http.html.jinja2"]
    SMTP --> SMTPTemplate["task/components/network/smtp.html.jinja2"]
```

Each network component includes a sticky search box positioned at `top: 2.7rem` that filters results by string occurrence using the `data-enhance` attribute targeting component-specific containers.

**Sources:** [web/cuckoo/web/templates/task/components/network.html.jinja2:10-36]()

### HTTP Analysis Detail

HTTP analysis provides comprehensive request/response information:

```mermaid
graph LR
    HTTPRequest["HTTP Request"] --> RequestData["Request Details"]
    HTTPResponse["HTTP Response"] --> ResponseData["Response Details"]
    
    RequestData --> ReqMethod["Method (GET/POST/etc)"]
    RequestData --> ReqVersion["HTTP Version"]
    RequestData --> ReqHeaders["Request Headers"]
    RequestData --> ReqLength["Content Length"]
    
    ResponseData --> RespStatus["Status Code"]
    ResponseData --> RespVersion["HTTP Version"]
    ResponseData --> RespHeaders["Response Headers"] 
    ResponseData --> RespLength["Content Length"]
    
    HTTPRequest --> ConnectionInfo["Connection Information"]
    ConnectionInfo --> SourceIP["Source IP:Port"]
    ConnectionInfo --> DestIP["Destination IP:Port"]
```

HTTP entries are searchable by multiple fields including URL, method, status, source IP, source port, destination IP, and destination port.

**Sources:** [web/cuckoo/web/templates/task/components/network/http.html.jinja2:16-117]()

## UI Rendering Utilities

The web interface uses several macro utilities for consistent data presentation:

### Data Rendering Macros

| Macro | Purpose | Key Features |
|-------|---------|--------------|
| `render_table()` | Tabular data display | Sticky headers, striped rows, custom styling |
| `render_dict()` | JSON-like data structures | Collapsible nested objects, type-aware rendering |
| `ui_box()` | Container components | Collapsible sections, custom padding, overflow control |
| `ui_signatures()` | Signature match display | Score-based sorting, IOC expansion, truncation handling |
| `ui_strings()` | String list display | Search functionality, datalist integration |
| `trim_string()` | Long text handling | Click-to-copy, character limit annotation |

**Sources:** [web/cuckoo/web/templates/macros.html.jinja2:68-436]()

### Error Handling

Analysis and task errors are displayed using the `error_box()` macro, which renders error arrays in a standardized danger-styled container:

```mermaid
graph TB
    ErrorDetection["Error Detection"] --> AnalysisErrors["analysis.errors.errors|length > 0"]
    ErrorDetection --> TaskErrors["task.errors.errors|length > 0"]
    
    AnalysisErrors --> AnalysisErrorBox["Analysis Error Display"]
    TaskErrors --> TaskErrorBox["Task Error Display"]
    
    AnalysisErrorBox --> ErrorMacro["error_box(analysis.errors.errors)"]
    TaskErrorBox --> ErrorMacro
    
    ErrorMacro --> ErrorContainer["Danger-styled Container"]
    ErrorContainer --> ErrorList["Individual Error Messages"]
```

**Sources:** [web/cuckoo/web/templates/analysis/index.html.jinja2:89-94](), [web/cuckoo/web/templates/task/index.html.jinja2:78-82](), [web/cuckoo/web/templates/macros.html.jinja2:273-288]()

## Hash-Based Navigation

The interface uses hash-based routing for seamless navigation between analysis components:

```mermaid
graph TB
    HashRouter["hashrouter.js"] --> URLParsing["parseHash() Function"]
    HashRouter --> NavigationHandler["onURLChanged() Handler"]
    
    URLParsing --> HashSplit["Split by ':' delimiter"]
    NavigationHandler --> TabActivation["Tab Link Activation"]
    NavigationHandler --> RegionDisplay["Region Visibility Control"]
    
    HashSplit --> SingleLevel["#component"]
    HashSplit --> MultiLevel["#parent:child"]
    
    TabActivation --> RoleTab["[role='tab'] Elements"]
    RegionDisplay --> RoleRegion["[role='region'] Elements"]
```

Navigation supports both single-level tabs (e.g., `#network`) and multi-dimensional nested tabs (e.g., `#network:tcp`) using WAI-ARIA roles for accessibility.

**Sources:** [web/cuckoo/web/static/js/hashrouter.js:27-95]()

---

# Page: Search and Discovery

# Search and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/cuckoo/web/clientsrc/sass/_button.sass](web/cuckoo/web/clientsrc/sass/_button.sass)
- [web/cuckoo/web/clientsrc/sass/_popover.sass](web/cuckoo/web/clientsrc/sass/_popover.sass)
- [web/cuckoo/web/clientsrc/sass/_var.sass](web/cuckoo/web/clientsrc/sass/_var.sass)
- [web/cuckoo/web/templates/overview.html.jinja2](web/cuckoo/web/templates/overview.html.jinja2)
- [web/cuckoo/web/templates/search/index.html.jinja2](web/cuckoo/web/templates/search/index.html.jinja2)

</details>



This page covers the search functionality in Cuckoo3's web interface, including how to construct search queries, interpret results, and navigate through large result sets. The search system provides powerful capabilities for finding specific analyses, behavioral patterns, and artifacts across your analysis database.

For information about the underlying analysis data structure and storage, see [Storage and Data Management](#2.4). For details about Elasticsearch integration and indexing, see [Elasticsearch Integration](#8.1).

## Search Interface Overview

The search interface provides a centralized location for querying analysis data using structured field-based queries. The interface is accessible through the main navigation and presents a clean, focused environment for conducting searches.

```mermaid
graph TB
    subgraph "Search Interface Components"
        SearchForm["Search Form<br/>• Query input field<br/>• Submit button<br/>• Example placeholder"]
        ResultsTable["Results Table<br/>• Analysis ID column<br/>• Task ID column<br/>• Field column<br/>• Matches column"]
        PaginationControls["Pagination Controls<br/>• Rows per page selector<br/>• Page navigation buttons<br/>• Current page indicator"]
    end
    
    subgraph "Backend Processing"
        SearchAPI["Search API<br/>• Query parsing<br/>• Elasticsearch integration<br/>• Result formatting"]
        ElasticsearchEngine["Elasticsearch Engine<br/>• Index searching<br/>• Field matching<br/>• Result aggregation"]
    end
    
    SearchForm --> SearchAPI
    SearchAPI --> ElasticsearchEngine
    ElasticsearchEngine --> ResultsTable
    ResultsTable --> PaginationControls
    
    style SearchForm fill:#f9f9f9,stroke:#666
    style ResultsTable fill:#f9f9f9,stroke:#666
    style PaginationControls fill:#f9f9f9,stroke:#666
```

**Search Interface Architecture**

Sources: [web/cuckoo/web/templates/search/index.html.jinja2:1-101]()

## Query Syntax and Field Structure

The search system uses structured field-based queries that target specific aspects of analysis data. Queries follow a `field:value` format that allows precise targeting of analysis artifacts.

### Query Format

The basic query structure follows this pattern:
- `field.subfield.property:value` - Search for specific values in nested fields
- Field names are dot-separated to navigate nested data structures
- Values can be exact matches or pattern-based depending on the field type

### Common Search Fields

| Field Pattern | Description | Example |
|---------------|-------------|---------|
| `event.file.file_created` | Files created during analysis | `event.file.file_created:malware.exe` |
| `event.process.process_name` | Process names executed | `event.process.process_name:cmd.exe` |
| `event.network.http_request` | HTTP requests made | `event.network.http_request:malicious-domain.com` |
| `static.pe.imports` | PE file imports | `static.pe.imports:CreateProcess` |
| `signatures.name` | Triggered signatures | `signatures.name:ransomware_behavior` |

```mermaid
graph LR
    subgraph "Query Structure"
        QueryInput["Query Input<br/>example: event.file.file_created:somefile"]
        FieldParser["Field Parser<br/>• Split on ':' delimiter<br/>• Validate field path<br/>• Extract search value"]
        FieldMapping["Field Mapping<br/>• Map to Elasticsearch fields<br/>• Apply field-specific logic<br/>• Handle wildcards"]
    end
    
    subgraph "Search Execution"
        ElasticsearchQuery["Elasticsearch Query<br/>• Field-specific queries<br/>• Boolean combinations<br/>• Result scoring"]
        ResultAggregation["Result Aggregation<br/>• Group by analysis<br/>• Collect matching fields<br/>• Format for display"]
    end
    
    QueryInput --> FieldParser
    FieldParser --> FieldMapping
    FieldMapping --> ElasticsearchQuery
    ElasticsearchQuery --> ResultAggregation
    
    style QueryInput fill:#e8f4f8,stroke:#2e94f1
    style FieldMapping fill:#e8f4f8,stroke:#2e94f1
```

**Query Processing Flow**

Sources: [web/cuckoo/web/templates/search/index.html.jinja2:20-21]()

## Results Table Structure

Search results are presented in a structured table format that provides clear identification of matching analyses and the specific fields that matched the query.

### Table Columns

The results table contains four main columns that provide comprehensive information about each match:

| Column | Purpose | Content |
|--------|---------|---------|
| **Analysis ID** | Unique analysis identifier | Links to full analysis report |
| **Task ID** | Specific task within analysis | Identifies which analysis task matched |
| **Field** | Matching field path | Shows the exact field that contained the match |
| **Matches** | Matched values | Displays the specific values that matched the query |

### Result Interpretation

Each row in the results table represents a single field match within an analysis. A single analysis may appear multiple times if the query matches multiple fields or multiple instances of the same field.

```mermaid
graph TB
    subgraph "Result Processing"
        SearchQuery["Search Query<br/>event.file.file_created:malware"]
        FieldMatches["Field Matches<br/>• Analysis 12345, Task 1<br/>• Analysis 12347, Task 2<br/>• Analysis 12349, Task 1"]
    end
    
    subgraph "Table Display"
        AnalysisColumn["Analysis ID Column<br/>• Clickable links<br/>• Unique identifiers<br/>• Navigation to reports"]
        TaskColumn["Task ID Column<br/>• Task identification<br/>• Analysis subdivision<br/>• Execution context"]
        FieldColumn["Field Column<br/>• Full field path<br/>• Nested structure<br/>• Data location"]
        MatchesColumn["Matches Column<br/>• Actual matched values<br/>• Context information<br/>• Highlighted results"]
    end
    
    SearchQuery --> FieldMatches
    FieldMatches --> AnalysisColumn
    FieldMatches --> TaskColumn
    FieldMatches --> FieldColumn
    FieldMatches --> MatchesColumn
    
    style SearchQuery fill:#fff3e0,stroke:#f57c00
    style FieldMatches fill:#fff3e0,stroke:#f57c00
```

**Results Table Data Flow**

Sources: [web/cuckoo/web/templates/search/index.html.jinja2:31-40]()

## Pagination and Navigation Controls

The search interface includes comprehensive pagination controls to handle large result sets efficiently. Users can adjust the number of results displayed per page and navigate through result pages using various controls.

### Rows Per Page Selection

The interface provides a dropdown selector that allows users to choose how many results to display on each page:

- **Available options**: 1, 2, 10, 20 (default), 50, 100 rows per page
- **Interactive popover**: Clicking the current limit opens a selection menu
- **Dynamic updates**: Changing the limit immediately updates the display

### Page Navigation Controls

The pagination system includes several navigation methods:

| Control | Function | Description |
|---------|----------|-------------|
| **Skip -10** | Jump backward 10 pages | Fast backward navigation |
| **Skip -5** | Jump backward 5 pages | Medium backward navigation |
| **Skip -1** | Previous page | Single page backward |
| **Current Page** | Page indicator | Shows current page number |
| **Skip +1** | Next page | Single page forward |
| **Skip +5** | Jump forward 5 pages | Medium forward navigation |
| **Skip +10** | Jump forward 10 pages | Fast forward navigation |

```mermaid
graph LR
    subgraph "Pagination State Management"
        CurrentPage["Current Page<br/>• Page number tracking<br/>• Total pages calculation<br/>• Navigation bounds"]
        PageLimits["Page Limits<br/>• Rows per page setting<br/>• Total result count<br/>• Page boundaries"]
    end
    
    subgraph "Navigation Controls"
        BackwardJump["Backward Navigation<br/>• Skip -10, -5, -1<br/>• Boundary checking<br/>• Disabled state handling"]
        ForwardJump["Forward Navigation<br/>• Skip +1, +5, +10<br/>• Boundary checking<br/>• Disabled state handling"]
        PageSelector["Page Selector<br/>• Current page display<br/>• Total pages indicator<br/>• Direct navigation"]
    end
    
    subgraph "Display Management"
        RowsPerPage["Rows Per Page<br/>• Selection dropdown<br/>• Options: 1,2,10,20,50,100<br/>• Dynamic updates"]
        TableUpdate["Table Update<br/>• Result re-rendering<br/>• Page content refresh<br/>• Control state updates"]
    end
    
    CurrentPage --> BackwardJump
    CurrentPage --> ForwardJump
    CurrentPage --> PageSelector
    PageLimits --> RowsPerPage
    RowsPerPage --> TableUpdate
    BackwardJump --> TableUpdate
    ForwardJump --> TableUpdate
    
    style CurrentPage fill:#e8f5e8,stroke:#388e3c
    style RowsPerPage fill:#e8f5e8,stroke:#388e3c
```

**Pagination Control Flow**

Sources: [web/cuckoo/web/templates/search/index.html.jinja2:41-98]()

## Technical Implementation Details

### Frontend Components

The search interface is implemented using a combination of HTML templates, CSS styling, and JavaScript functionality:

- **Template**: `search/index.html.jinja2` extends the base template and provides the search form structure
- **JavaScript**: `search.js` handles form submission, result display, and pagination logic
- **Styling**: SASS files provide responsive styling for search components

### Form Handling

The search form uses POST method submission with the following characteristics:

- **Form ID**: `search-form` for JavaScript targeting
- **Input field**: Named `query` with placeholder text showing example syntax
- **Submit button**: Styled with `is-blue` class for visual prominence

### Table Implementation

The results table includes several advanced features:

- **Sticky header**: Maintains column headers visible during scrolling
- **Sticky footer**: Keeps pagination controls accessible
- **Striped rows**: Alternating row colors for improved readability
- **Responsive design**: Adapts to different screen sizes

```mermaid
graph TB
    subgraph "Frontend Architecture"
        SearchTemplate["search/index.html.jinja2<br/>• Form structure<br/>• Table layout<br/>• Pagination controls"]
        SearchJS["search.js<br/>• Form submission handling<br/>• AJAX result loading<br/>• Pagination logic"]
        ButtonSASS["_button.sass<br/>• Button styling<br/>• Hover effects<br/>• State management"]
        PopoverSASS["_popover.sass<br/>• Dropdown styling<br/>• Positioning logic<br/>• Interactive behavior"]
    end
    
    subgraph "Backend Integration"
        SearchAPI["Search API Endpoint<br/>• Query processing<br/>• Result formatting<br/>• Pagination support"]
        ElasticsearchBackend["Elasticsearch Backend<br/>• Index querying<br/>• Field matching<br/>• Result aggregation"]
    end
    
    SearchTemplate --> SearchJS
    SearchTemplate --> ButtonSASS
    SearchTemplate --> PopoverSASS
    SearchJS --> SearchAPI
    SearchAPI --> ElasticsearchBackend
    
    style SearchTemplate fill:#f3e5f5,stroke:#7b1fa2
    style SearchJS fill:#f3e5f5,stroke:#7b1fa2
```

**Frontend Technical Stack**

Sources: [web/cuckoo/web/templates/search/index.html.jinja2:1-6](), [web/cuckoo/web/clientsrc/sass/_button.sass:1-152](), [web/cuckoo/web/clientsrc/sass/_popover.sass:1-81]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/config.py](common/cuckoo/common/config.py)
- [common/cuckoo/common/safelist.py](common/cuckoo/common/safelist.py)
- [core/cuckoo/__init__.py](core/cuckoo/__init__.py)
- [core/cuckoo/clean.py](core/cuckoo/clean.py)
- [core/cuckoo/data/dbmigrations/taskqueuedb/env.py](core/cuckoo/data/dbmigrations/taskqueuedb/env.py)
- [core/cuckoo/scripts/cleanup.py](core/cuckoo/scripts/cleanup.py)
- [core/cuckoo/scripts/migrate.py](core/cuckoo/scripts/migrate.py)
- [core/cuckoo/scripts/safelist.py](core/cuckoo/scripts/safelist.py)
- [core/cuckoo/taskqueue.py](core/cuckoo/taskqueue.py)
- [processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2)

</details>



This page provides an overview of Cuckoo3's configuration system, including the type-safe configuration loading framework, YAML-based configuration files, and template rendering mechanisms. This covers the foundational configuration infrastructure used throughout the system.

For specific configuration categories, see [Core Configuration](#5.1), [Machinery Configuration](#5.2), [Processing Configuration](#5.3), and [External Integrations Configuration](#5.4).

## Configuration Architecture Overview

Cuckoo3 uses a sophisticated type-safe configuration system built around TypeLoader classes that provide validation, type conversion, and constraint checking for configuration values. The system supports YAML configuration files with Jinja2 templating and maintains a runtime cache for efficient access.

```mermaid
graph TB
    subgraph "Configuration Files"
        YAMLFiles["YAML Config Files<br/>• cuckoo.yaml<br/>• machinery.yaml<br/>• processing modules<br/>• external integrations"]
        Templates["Jinja2 Templates<br/>• .jinja2 files<br/>• Variable substitution<br/>• Conditional rendering"]
    end
    
    subgraph "TypeLoader System"
        TypeLoader["TypeLoader Base Class<br/>• Value validation<br/>• Type conversion<br/>• Constraint checking"]
        StringLoader["String TypeLoader<br/>• String validation<br/>• Case conversion<br/>• Empty value handling"]
        IntLoader["Int TypeLoader<br/>• Integer parsing<br/>• Min/max constraints<br/>• Type checking"]
        PathLoader["FilePath/DirectoryPath<br/>• Path validation<br/>• Existence checking<br/>• Permission verification"]
        ContainerLoader["List/Dict TypeLoaders<br/>• Nested validation<br/>• Element type checking<br/>• Container constraints"]
    end
    
    subgraph "Configuration Engine"
        ConfigReader["read_config_raw()<br/>• YAML parsing<br/>• File validation<br/>• Error handling"]
        ConfigLoader["load_config()<br/>• TypeLoader instantiation<br/>• Constraint validation<br/>• Cache population"]
        ConfigCache["_cache dictionary<br/>• Runtime storage<br/>• Package organization<br/>• Fast access"]
    end
    
    subgraph "Access Interface"
        CfgFunction["cfg() function<br/>• Cache lookup<br/>• Lazy loading<br/>• Dot notation access"]
        LoadValues["load_values()<br/>• Recursive loading<br/>• Constraint checking<br/>• Error aggregation"]
    end
    
    YAMLFiles --> ConfigReader
    Templates --> ConfigReader
    ConfigReader --> ConfigLoader
    ConfigLoader --> TypeLoader
    TypeLoader --> StringLoader
    TypeLoader --> IntLoader  
    TypeLoader --> PathLoader
    TypeLoader --> ContainerLoader
    ConfigLoader --> LoadValues
    LoadValues --> ConfigCache
    ConfigCache --> CfgFunction
```

**Sources:** [common/cuckoo/common/config.py:1-818]()

## TypeLoader Class Hierarchy

The TypeLoader system provides a comprehensive type validation framework where each configuration value type has a dedicated loader class with specific validation rules and constraints.

```mermaid
classDiagram
    class TypeLoader {
        +value: Any
        +required: bool
        +allow_empty: bool
        +sensitive: bool
        +default: Any
        +parse(value) Any
        +constraints(value) void
        +check_constraints(value) void
        +yaml_value: Any
        +usable_value: Any
    }
    
    class String {
        +to_lower: bool
        +parse(value) str
        +constraints(value) void
        +is_empty(value) bool
    }
    
    class Int {
        +min_value: int
        +max_value: int
        +parse(value) int
        +constraints(value) void
    }
    
    class FilePath {
        +must_exist: bool
        +readable: bool
        +writable: bool
        +executable: bool
        +_exists_check(path) bool
        +constraints(value) void
    }
    
    class DirectoryPath {
        +_exists_check(path) bool
    }
    
    class Boolean {
        +parse(value) bool
        +constraints(value) void
    }
    
    class HTTPUrl {
        +constraints(value) void
    }
    
    class List {
        +element_class: TypeLoader
        +IS_CONTAINER: bool
        +parse(value) list
        +constraints(value) void
        +usable_value: list
    }
    
    class Dict {
        +element_class: TypeLoader
        +parse(value) dict
        +constraints(value) void
        +usable_value: dict
    }
    
    class NetworkInterface {
        +must_exist: bool
        +must_be_up: bool
        +constraints(value) void
    }
    
    TypeLoader <|-- String
    TypeLoader <|-- Int
    TypeLoader <|-- Boolean
    String <|-- FilePath
    String <|-- HTTPUrl
    String <|-- NetworkInterface
    FilePath <|-- DirectoryPath
    TypeLoader <|-- List
    TypeLoader <|-- Dict
```

**Sources:** [common/cuckoo/common/config.py:46-463]()

## Configuration Loading Process

The configuration loading process involves multiple stages of validation, type conversion, and caching to ensure type-safe access to configuration values throughout the system.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CfgFunc as "cfg() Function"
    participant Cache as "Configuration Cache"
    participant Loader as "load_config()"
    participant Reader as "read_config_raw()"
    participant TypeLoaders as "TypeLoader Classes"
    participant YAML as "YAML Files"
    
    App->>CfgFunc: cfg("file.yaml", "key1", "key2")
    CfgFunc->>Cache: Check cached values
    
    alt Cache Miss
        CfgFunc->>Loader: load_config(filepath, subpkg)
        Loader->>Reader: read_config_raw(filepath)
        Reader->>YAML: Read and parse YAML
        YAML-->>Reader: Raw configuration dict
        Reader-->>Loader: Parsed YAML data
        
        Loader->>TypeLoaders: get_conf_typeloaders(package)
        TypeLoaders-->>Loader: TypeLoader definitions
        
        loop For each config key
            Loader->>TypeLoaders: parse(raw_value)
            TypeLoaders->>TypeLoaders: check_constraints(parsed_value)
            TypeLoaders-->>Loader: Validated value
        end
        
        Loader->>Cache: _dump_to_cache(values, filename, subpkg)
        Cache-->>CfgFunc: Cached values
    else Cache Hit
        Cache-->>CfgFunc: Retrieved values
    end
    
    CfgFunc->>CfgFunc: Navigate key path
    CfgFunc-->>App: Configuration value
```

**Sources:** [common/cuckoo/common/config.py:623-667](), [common/cuckoo/common/config.py:700-746](), [common/cuckoo/common/config.py:748-817]()

## Configuration File Structure

Cuckoo3 uses YAML configuration files organized by functional area. Each configuration file follows a consistent structure with TypeLoader definitions that specify validation rules and constraints.

| Configuration Area | File Pattern | Purpose |
|-------------------|--------------|---------|
| Core System | `cuckoo.yaml` | Main system settings, database, logging |
| Machinery | `machinery.yaml` | VM management, hypervisor configuration |
| Processing Modules | `{module}.yaml` | Analysis processing configuration |
| External Integrations | `{service}.yaml` | MISP, IntelMQ, Elasticsearch settings |

### Configuration Value Types

The TypeLoader system supports these configuration value types:

| TypeLoader Class | Purpose | Constraints |
|-----------------|---------|-------------|
| `String` | Text values | Length, case conversion, emptiness |
| `Int` | Integer values | Min/max bounds, type validation |
| `Boolean` | True/false values | Boolean parsing with multiple formats |
| `FilePath` | File system paths | Existence, permissions, readability |
| `DirectoryPath` | Directory paths | Directory existence and permissions |
| `HTTPUrl` | HTTP/HTTPS URLs | Protocol validation, format checking |
| `NetworkInterface` | Network interfaces | Interface existence and status |
| `List` | Array values | Element type validation, emptiness |
| `Dict` | Key-value pairs | Value type validation, nested structures |

**Sources:** [common/cuckoo/common/config.py:101-463]()

## Template System

The configuration system includes Jinja2 template support for dynamic configuration generation, allowing conditional content and variable substitution in configuration files.

```mermaid
graph LR
    subgraph "Template Processing"
        Template["Configuration Template<br/>• .jinja2 extension<br/>• Variable placeholders<br/>• Conditional blocks"]
        Variables["Template Variables<br/>• TypeLoader values<br/>• System information<br/>• Dynamic content"]
        Renderer["render_config_from_dict()<br/>• Jinja2 processing<br/>• Variable substitution<br/>• Template validation"]
        Output["Generated Config<br/>• .yaml output<br/>• Resolved values<br/>• Ready for loading"]
    end
    
    Template --> Renderer
    Variables --> Renderer
    Renderer --> Output
```

The template rendering functions provide safe configuration generation:

- `render_config_from_typeloaders()` - Renders templates using TypeLoader values
- `render_config_from_dict()` - Renders templates using dictionary values  
- `typeloaders_to_templatedict()` - Converts TypeLoaders to template-safe dictionaries

**Sources:** [common/cuckoo/common/config.py:575-621](), [processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2:1-51]()

## Validation and Error Handling

The configuration system provides comprehensive error handling with specific exception types for different validation failures.

### Configuration Exception Hierarchy

```mermaid
classDiagram
    class ConfigurationError {
        +message: str
    }
    
    class ConfigurationIncompleteError {
        +message: str
    }
    
    class MissingValueError {
        +message: str
    }
    
    class IncorrectTypeError {
        +message: str
    }
    
    class ConstraintViolationError {
        +message: str
    }
    
    class MissingConfigurationFileError {
        +message: str
    }
    
    ConfigurationError <|-- ConfigurationIncompleteError
    ConfigurationError <|-- MissingValueError
    ConfigurationError <|-- IncorrectTypeError
    ConfigurationError <|-- ConstraintViolationError
    ConfigurationError <|-- MissingConfigurationFileError
```

### Validation Process

The validation process occurs at multiple levels:

1. **File Level** - YAML syntax validation and file existence
2. **Structure Level** - Required keys and section validation  
3. **Type Level** - Value parsing and type conversion
4. **Constraint Level** - Business rule and constraint checking

Each TypeLoader implements specific validation logic in its `constraints()` method, which is called during the configuration loading process to ensure all values meet their requirements.

**Sources:** [common/cuckoo/common/config.py:16-37](), [common/cuckoo/common/config.py:85-98]()

---

# Page: Core Configuration

# Core Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/config.py](common/cuckoo/common/config.py)
- [common/cuckoo/common/safelist.py](common/cuckoo/common/safelist.py)
- [core/cuckoo/__init__.py](core/cuckoo/__init__.py)
- [core/cuckoo/clean.py](core/cuckoo/clean.py)
- [core/cuckoo/config.py](core/cuckoo/config.py)
- [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2](core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2)
- [core/cuckoo/data/dbmigrations/taskqueuedb/env.py](core/cuckoo/data/dbmigrations/taskqueuedb/env.py)
- [core/cuckoo/main.py](core/cuckoo/main.py)
- [core/cuckoo/nodeclient.py](core/cuckoo/nodeclient.py)
- [core/cuckoo/retriever.py](core/cuckoo/retriever.py)
- [core/cuckoo/runprocessing.py](core/cuckoo/runprocessing.py)
- [core/cuckoo/scheduler.py](core/cuckoo/scheduler.py)
- [core/cuckoo/scripts/cleanup.py](core/cuckoo/scripts/cleanup.py)
- [core/cuckoo/scripts/migrate.py](core/cuckoo/scripts/migrate.py)
- [core/cuckoo/scripts/safelist.py](core/cuckoo/scripts/safelist.py)
- [core/cuckoo/startup.py](core/cuckoo/startup.py)
- [core/cuckoo/taskqueue.py](core/cuckoo/taskqueue.py)
- [processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2)

</details>



This document covers the essential configuration files, startup settings, and core component configuration that form the foundation of a Cuckoo3 deployment. It focuses on the primary configuration files (`cuckoo.yaml`, `distributed.yaml`, `analysissettings.yaml`) and the system initialization process.

For machinery-specific configuration, see [Machinery Configuration](#5.2). For processing pipeline configuration, see [Processing Configuration](#5.3). For external integration settings, see [External Integrations Configuration](#5.4).

## Configuration Architecture

Cuckoo3 uses a layered configuration system built on YAML files with type validation and constraint checking. The configuration architecture separates concerns into distinct files while maintaining relationships between components.

**Configuration File Structure and Loading Process**

```mermaid
graph TB
    subgraph "Configuration Files"
        CuckooYAML["cuckoo.yaml<br/>• Core system settings<br/>• Machinery selection<br/>• Network configuration"]
        DistYAML["distributed.yaml<br/>• Remote node settings<br/>• API keys<br/>• Node configuration"]
        AnalysisYAML["analysissettings.yaml<br/>• Analysis defaults<br/>• Platform settings<br/>• Limits and timeouts"]
    end
    
    subgraph "Configuration Loading"
        LoadConfigs["load_configurations()"]
        TypeLoaders["typeloaders<br/>• Type validation<br/>• Constraint checking<br/>• Default values"]
        ConfigCache["_cache<br/>• Loaded configurations<br/>• Parsed values"]
    end
    
    subgraph "System Components"
        CuckooCtx["CuckooCtx<br/>• System context<br/>• Component references"]
        StartupFuncs["Startup Functions<br/>• start_cuckoo()<br/>• start_cuckoo_controller()"]
    end
    
    CuckooYAML --> LoadConfigs
    DistYAML --> LoadConfigs
    AnalysisYAML --> LoadConfigs
    
    LoadConfigs --> TypeLoaders
    TypeLoaders --> ConfigCache
    
    ConfigCache --> CuckooCtx
    CuckooCtx --> StartupFuncs
```

Sources: [core/cuckoo/config.py:30-102](), [common/cuckoo/common/config.py:623-667](), [core/cuckoo/startup.py:297-430]()

## Core Configuration Files

### cuckoo.yaml - Primary System Configuration

The `cuckoo.yaml` file contains the fundamental system settings that control core Cuckoo behavior.

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `machineries` | VM management backends | List of enabled machinery modules |
| `resultserver` | Analysis result collection | IP address and port for result uploads |
| `tcpdump` | Network traffic capture | Path to tcpdump binary and enable flag |
| `network_routing` | Automated routing | Rooter socket path and enable flag |
| `processing` | Worker configuration | Number of workers per processing stage |
| `platform` | Machine selection | Auto-tagging and platform matching |
| `state_control` | Analysis flow control | Cancellation and error handling |
| `remote_storage` | External storage | API URL and credentials for remote Cuckoo |
| `submit` | File submission limits | Size constraints for submitted files |

**Key Configuration Sections**

```mermaid
graph LR
    subgraph "cuckoo.yaml Structure"
        Machineries["machineries:<br/>- qemu<br/>- proxmox"]
        ResultServer["resultserver:<br/>listen_ip: 192.168.30.1<br/>listen_port: 2042"]
        Processing["processing:<br/>worker_amount:<br/>  identification: 1<br/>  pre: 1<br/>  post: 1"]
        StateControl["state_control:<br/>cancel_unidentified: false"]
    end
    
    subgraph "System Components"
        MachineryMgmt["Machinery Management"]
        WorkerHandler["ProcessingWorkerHandler"]
        StateController["StateController"]
        ResultCollection["Result Collection"]
    end
    
    Machineries --> MachineryMgmt
    Processing --> WorkerHandler
    StateControl --> StateController
    ResultServer --> ResultCollection
```

Sources: [core/cuckoo/config.py:32-65](), [core/cuckoo/data/conftemplates/cuckoo.yaml.jinja2:1-78]()

### distributed.yaml - Multi-Node Configuration

Controls distributed deployment settings when running Cuckoo in controller mode with remote analysis nodes.

```yaml
remote_nodes:
  node1:
    api_url: "http://192.168.1.100:8090"
    api_key: "secretkey123"
  node2:
    api_url: "http://192.168.1.101:8090"
    api_key: "secretkey456"

node_settings:
  api_key: "controller_api_key"
```

Sources: [core/cuckoo/config.py:66-77]()

### analysissettings.yaml - Analysis Behavior

Defines default analysis parameters, platform configurations, and system limits.

| Section | Purpose | Configuration Items |
|---------|---------|-------------------|
| `default` | Analysis defaults | Timeout, priority, routing settings |
| `platform` | Platform management | Available versions, multi-platform support |
| `limits` | System constraints | Maximum timeout, priority, platform count |

Sources: [core/cuckoo/config.py:78-102]()

## Startup Configuration Process

The system initialization follows a structured sequence that loads configurations before starting components.

**System Startup and Configuration Loading**

```mermaid
sequenceDiagram
    participant Main as main()
    participant Startup as start_cuckoo()
    participant Config as load_configurations()
    participant TypeLoaders as TypeLoader System
    participant Components as System Components
    
    Main->>Startup: Call with loglevel
    Startup->>Config: Load all configurations
    Config->>TypeLoaders: Validate and parse YAML
    TypeLoaders->>Config: Return validated config
    Config->>Startup: Configuration ready
    
    Startup->>Components: init_database()
    Startup->>Components: make_task_queue()
    Startup->>Components: start_processing_handler()
    Startup->>Components: start_statecontroller()
    Startup->>Components: start_scheduler()
    
    Note over Components: All components now have<br/>access to validated configuration
```

Sources: [core/cuckoo/startup.py:384-430](), [core/cuckoo/main.py:77-101]()

### CuckooCtx - System Context

The `CuckooCtx` class serves as the central context object that holds references to major system components and configuration state.

```python
class CuckooCtx:
    def __init__(self):
        self.nodes = NodesTracker(self)
        self.loglevel = logging.DEBUG
        self.scheduler = None
        self.state_controller = None
        self.processing_handler = None
```

**System Context and Component Relationships**

```mermaid
graph TB
    subgraph "CuckooCtx Context Object"
        LogLevel["loglevel<br/>• Logging verbosity<br/>• Passed to all components"]
        NodesTracker["nodes: NodesTracker<br/>• Node management<br/>• Machine tracking"]
        Scheduler["scheduler: Scheduler<br/>• Task scheduling<br/>• Work distribution"]
        StateController["state_controller: StateController<br/>• Analysis state management<br/>• Workflow control"]
        ProcessingHandler["processing_handler: ProcessingWorkerHandler<br/>• Worker management<br/>• Processing coordination"]
    end
    
    subgraph "Configuration Access"
        ConfigAPI["cfg() function<br/>• Configuration queries<br/>• Runtime access"]
        ConfigCache["Configuration Cache<br/>• Loaded values<br/>• Type-validated data"]
    end
    
    NodesTracker --> ConfigAPI
    Scheduler --> ConfigAPI
    StateController --> ConfigAPI
    ProcessingHandler --> ConfigAPI
    
    ConfigAPI --> ConfigCache
```

Sources: [core/cuckoo/startup.py:25-32](), [common/cuckoo/common/config.py:623-667]()

## Configuration Type System

Cuckoo3 implements a robust type validation system for configuration values, ensuring system reliability through compile-time validation.

### Type Loaders and Validation

The configuration system uses specialized type loader classes to validate and convert configuration values.

| Type Loader | Purpose | Validation |
|-------------|---------|------------|
| `String` | Text values | Length, format, case conversion |
| `Int` | Numeric values | Range checking, type conversion |
| `Boolean` | True/false flags | Value parsing and validation |
| `FilePath` | File system paths | Existence, permissions, type checking |
| `HTTPUrl` | Web URLs | Protocol validation, format checking |
| `List` | Array values | Element validation, container handling |
| `Dict` | Key-value pairs | Nested validation, structure checking |

**Configuration Type Validation Flow**

```mermaid
graph TB
    subgraph "Configuration Input"
        YAMLFile["YAML Configuration<br/>• Raw values<br/>• String representations"]
    end
    
    subgraph "Type Loading Process"
        Parser["parse() method<br/>• Type conversion<br/>• Value extraction"]
        Constraints["constraints() method<br/>• Range checking<br/>• Format validation"]
        TypeLoader["TypeLoader classes<br/>• String, Int, Boolean<br/>• FilePath, HTTPUrl"]
    end
    
    subgraph "Validated Output"
        UsableValue["usable_value property<br/>• Converted type<br/>• Ready for use"]
        ConfigCache["Configuration Cache<br/>• Validated values<br/>• Runtime access"]
    end
    
    YAMLFile --> Parser
    Parser --> Constraints
    Constraints --> TypeLoader
    TypeLoader --> UsableValue
    UsableValue --> ConfigCache
```

Sources: [common/cuckoo/common/config.py:46-100](), [common/cuckoo/common/config.py:748-818]()

## Working Directory Management

The Cuckoo Working Directory (CWD) contains all runtime data, configurations, and analysis results. Proper CWD management is essential for system operation.

### CWD Structure and Initialization

```mermaid
graph TB
    subgraph "Cuckoo Working Directory"
        Config["conf/<br/>• Configuration files<br/>• Machinery settings"]
        Storage["storage/<br/>• Analysis data<br/>• Results and logs"]
        Monitor["monitor/<br/>• Analysis binaries<br/>• Guest components"]
        Logs["log/<br/>• System logs<br/>• Component output"]
    end
    
    subgraph "CWD Operations"
        CreateCWD["cuckoo createcwd<br/>• Directory creation<br/>• Template installation"]
        SetCWD["cuckoocwd.set()<br/>• Path validation<br/>• Migration checking"]
        ValidateCWD["cuckoocwd.is_valid()<br/>• Structure verification<br/>• Completeness checking"]
    end
    
    CreateCWD --> Config
    CreateCWD --> Storage
    CreateCWD --> Monitor
    CreateCWD --> Logs
    
    SetCWD --> ValidateCWD
    ValidateCWD --> Config
```

Sources: [core/cuckoo/main.py:103-146](), [common/cuckoo/common/storage.py]() (referenced in startup)

### Configuration Template System

Configuration files are generated from Jinja2 templates with default values provided by the type loader system.

```python
def create_configurations():
    # Template rendering with default values
    render_config_from_typeloaders(
        template_path, 
        typeloaders, 
        write_to
    )
```

Sources: [core/cuckoo/main.py:124-145](), [common/cuckoo/common/config.py:595-621]()

## Runtime Configuration Access

Components access configuration values through the `cfg()` function, which provides type-safe access to validated configuration data.

```python
# Access configuration values at runtime
worker_count = cfg("cuckoo.yaml", "processing", "worker_amount", "identification")
listen_ip = cfg("cuckoo.yaml", "resultserver", "listen_ip")
enabled = cfg("elasticsearch.yaml", "enabled", subpkg="processing")
```

**Configuration Access Pattern**

```mermaid
graph LR
    subgraph "Component Code"
        ConfigCall["cfg('cuckoo.yaml', 'section', 'key')"]
    end
    
    subgraph "Configuration System"
        Cache["Configuration Cache<br/>• Loaded values<br/>• Validated data"]
        TypeLoader["TypeLoader.usable_value<br/>• Type-converted<br/>• Ready for use"]
    end
    
    subgraph "Return Value"
        NativeType["Native Python Type<br/>• str, int, bool<br/>• list, dict"]
    end
    
    ConfigCall --> Cache
    Cache --> TypeLoader
    TypeLoader --> NativeType
```

Sources: [common/cuckoo/common/config.py:623-667](), [core/cuckoo/startup.py:42-47]()

---

# Page: Machinery Configuration

# Machinery Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [machineries/cuckoo/machineries/abstracts.py](machineries/cuckoo/machineries/abstracts.py)
- [machineries/cuckoo/machineries/config.py](machineries/cuckoo/machineries/config.py)
- [machineries/cuckoo/machineries/configtools.py](machineries/cuckoo/machineries/configtools.py)
- [machineries/cuckoo/machineries/data/conftemplates/kvm.yaml.jinja2](machineries/cuckoo/machineries/data/conftemplates/kvm.yaml.jinja2)
- [machineries/cuckoo/machineries/data/conftemplates/proxmox.yaml.jinja2](machineries/cuckoo/machineries/data/conftemplates/proxmox.yaml.jinja2)
- [machineries/cuckoo/machineries/data/conftemplates/qemu.yaml.jinja2](machineries/cuckoo/machineries/data/conftemplates/qemu.yaml.jinja2)
- [machineries/cuckoo/machineries/errors.py](machineries/cuckoo/machineries/errors.py)
- [machineries/cuckoo/machineries/modules/libvirt.py](machineries/cuckoo/machineries/modules/libvirt.py)
- [machineries/cuckoo/machineries/modules/proxmox.py](machineries/cuckoo/machineries/modules/proxmox.py)
- [machineries/cuckoo/machineries/modules/qemu.py](machineries/cuckoo/machineries/modules/qemu.py)

</details>



This document covers the configuration of virtualization machinery in Cuckoo3, which manages the virtual machines used for malware analysis. The machinery system abstracts different hypervisor technologies and provides a unified interface for VM lifecycle management, state monitoring, and network capture.

For information about the core analysis pipeline that uses these machines, see [Analysis Pipeline Deep Dive](#6). For details about distributed deployment across multiple nodes, see [Distributed Deployment](#7).

## Overview

The machinery subsystem manages virtual machines across multiple hypervisor platforms including Proxmox VE, QEMU/KVM, and Libvirt. Each machinery module implements a common interface for VM operations while handling platform-specific details internally.

```mermaid
graph TB
    ConfigFiles["Configuration Files<br/>• proxmox.yaml<br/>• qemu.yaml<br/>• kvm.yaml"]
    
    subgraph "Machinery Framework"
        MachineryBase["Machinery<br/>(abstracts.py)"]
        ConfigLoader["Configuration System<br/>(config.py)"]
        ConfigTools["Configuration Tools<br/>(configtools.py)"]
    end
    
    subgraph "Hypervisor Implementations"
        ProxmoxMod["Proxmox<br/>(modules/proxmox.py)"]
        QEMUMod["QEMU<br/>(modules/qemu.py)"]
        LibvirtMod["Libvirt/KVM<br/>(modules/libvirt.py)"]
    end
    
    subgraph "VM Operations"
        StateManagement["State Management<br/>• restore_start()<br/>• stop()<br/>• state()"]
        NetworkCapture["Network Capture<br/>• start_netcapture()<br/>• stop_netcapture()"]
        SnapshotOps["Snapshot Operations<br/>• Restore snapshots<br/>• Memory dumps"]
    end
    
    ConfigFiles --> ConfigLoader
    ConfigLoader --> MachineryBase
    MachineryBase --> ProxmoxMod
    MachineryBase --> QEMUMod
    MachineryBase --> LibvirtMod
    
    ProxmoxMod --> StateManagement
    QEMUMod --> StateManagement
    LibvirtMod --> StateManagement
    
    StateManagement --> NetworkCapture
    StateManagement --> SnapshotOps
    
    ConfigTools --> ConfigFiles
```

**Sources:** [machineries/cuckoo/machineries/abstracts.py](), [machineries/cuckoo/machineries/config.py](), [machineries/cuckoo/machineries/configtools.py]()

## Configuration Architecture

The machinery configuration system uses YAML files with structured schemas that define both global settings and individual machine definitions. Each supported hypervisor has its own configuration file and validation rules.

```mermaid
graph LR
    subgraph "Configuration Schema"
        TypeLoaders["typeloaders dict<br/>(config.py:22-130)"]
        MACAddress["MACAddress<br/>Validator<br/>(config.py:8-18)"]
        NestedDict["NestedDictionary<br/>Machine Config<br/>(config.py:28-50)"]
    end
    
    subgraph "Configuration Files"
        ProxmoxYAML["proxmox.yaml<br/>• dsn, user, pw<br/>• timeout, interface<br/>• machines dict"]
        QEMUYAML["qemu.yaml<br/>• interface, binaries<br/>• disposable_copy_dir<br/>• machines dict"]
        KVMYAML["kvm.yaml<br/>• dsn, interface<br/>• machines dict"]
    end
    
    subgraph "Machine Definition"
        MachineFields["Machine Fields<br/>• label, ip, platform<br/>• os_version, architecture<br/>• agent_port, tags"]
        NetworkFields["Network Fields<br/>• mac_address<br/>• interface"]
        SnapshotFields["Snapshot Fields<br/>• snapshot<br/>• qcow2_path (QEMU)<br/>• machineinfo_path (QEMU)"]
    end
    
    TypeLoaders --> ProxmoxYAML
    TypeLoaders --> QEMUYAML
    TypeLoaders --> KVMYAML
    
    MACAddress --> NetworkFields
    NestedDict --> MachineFields
    NestedDict --> NetworkFields
    NestedDict --> SnapshotFields
```

**Sources:** [machineries/cuckoo/machineries/config.py:22-130](), [machineries/cuckoo/machineries/data/conftemplates/proxmox.yaml.jinja2](), [machineries/cuckoo/machineries/data/conftemplates/qemu.yaml.jinja2](), [machineries/cuckoo/machineries/data/conftemplates/kvm.yaml.jinja2]()

## Hypervisor Support

### Proxmox VE

The Proxmox machinery module connects to Proxmox VE servers via the REST API using the `proxmoxer` library. It manages QEMU virtual machines through the Proxmox web interface.

| Configuration Field | Purpose | Example |
|---------------------|---------|---------|
| `dsn` | Proxmox server IP/hostname | `192.168.1.100` |
| `user` | Authentication username | `root@pam` |
| `pw` | Authentication password | `password123` |
| `timeout` | Connection timeout in seconds | `10` |
| `interface` | Network interface for traffic capture | `vmbr0` |

**Key Operations:**
- **VM Discovery**: [machineries/cuckoo/machineries/modules/proxmox.py:193-233]() - Discovers VMs by name across all Proxmox nodes
- **Snapshot Restoration**: [machineries/cuckoo/machineries/modules/proxmox.py:61-95]() - Restores VM to specified snapshot and starts
- **State Management**: [machineries/cuckoo/machineries/modules/proxmox.py:124-154]() - Maps Proxmox qmpstatus to Cuckoo states

**Sources:** [machineries/cuckoo/machineries/modules/proxmox.py](), [machineries/cuckoo/machineries/config.py:22-51]()

### QEMU Direct

The QEMU machinery provides direct control over QEMU/KVM virtual machines using QMP (QEMU Machine Protocol) for fine-grained management.

| Configuration Field | Purpose | Example |
|---------------------|---------|---------|
| `interface` | Default network bridge | `br0` |
| `disposable_copy_dir` | Directory for temporary disk copies | `/tmp/cuckoo-disks` |
| `binaries.qemu_img` | Path to qemu-img binary | `/usr/bin/qemu-img` |
| `binaries.qemu_system_x86_64` | Path to QEMU emulator | `/usr/bin/qemu-system-x86_64` |

**Machine-Specific Fields:**
- `qcow2_path`: Base disk image path
- `snapshot_path`: Memory snapshot file
- `machineinfo_path`: VMCloak-generated machine configuration

**Key Operations:**
- **QMP Communication**: [machineries/cuckoo/machineries/modules/qemu.py:30-107]() - QMPClient class for VM control
- **Disposable Disks**: [machineries/cuckoo/machineries/modules/qemu.py:541-574]() - Creates temporary disk overlays
- **Memory Restoration**: [machineries/cuckoo/machineries/modules/qemu.py:576-649]() - Restores from compressed/uncompressed snapshots

**Sources:** [machineries/cuckoo/machineries/modules/qemu.py](), [machineries/cuckoo/machineries/config.py:79-129]()

### Libvirt/KVM

The Libvirt machinery provides an abstraction layer supporting multiple hypervisors through the libvirt API, with KVM being the primary implementation.

| Configuration Field | Purpose | Example |
|---------------------|---------|---------|
| `dsn` | Libvirt connection URI | `qemu:///system` |
| `interface` | Network interface for capture | `virbr0` |

**Key Operations:**
- **Connection Management**: [machineries/cuckoo/machineries/modules/libvirt.py:20-71]() - LibvirtConn class with connection pooling
- **Snapshot Operations**: [machineries/cuckoo/machineries/modules/libvirt.py:115-144]() - Named and current snapshot handling
- **State Mapping**: [machineries/cuckoo/machineries/modules/libvirt.py:203-236]() - Libvirt state to Cuckoo state conversion

**Sources:** [machineries/cuckoo/machineries/modules/libvirt.py](), [machineries/cuckoo/machineries/config.py:52-78]()

## Machine Definition Format

All machinery types share a common machine definition structure with hypervisor-specific extensions:

```mermaid
graph TD
    subgraph "Common Machine Fields"
        BasicInfo["Basic Information<br/>• label: VM identifier<br/>• ip: Static IP address<br/>• platform: OS type<br/>• os_version: OS version"]
        HardwareInfo["Hardware Information<br/>• architecture: CPU arch<br/>• mac_address: NIC MAC<br/>• agent_port: Agent TCP port"]
        MetaInfo["Metadata<br/>• tags: Capability tags<br/>• interface: Network interface"]
    end
    
    subgraph "Hypervisor-Specific Fields"
        ProxmoxFields["Proxmox<br/>• snapshot: Snapshot name"]
        QEMUFields["QEMU<br/>• qcow2_path: Disk image<br/>• snapshot_path: Memory dump<br/>• machineinfo_path: VMCloak config"]
        LibvirtFields["Libvirt/KVM<br/>• snapshot: Snapshot name"]
    end
    
    subgraph "Machine Object Creation"
        MachineHelper["machines.Machine<br/>(abstracts.py:49-65)"]
        MachineryRef["machinery: Self-reference<br/>for operations"]
    end
    
    BasicInfo --> MachineHelper
    HardwareInfo --> MachineHelper
    MetaInfo --> MachineHelper
    
    ProxmoxFields --> MachineHelper
    QEMUFields --> MachineHelper
    LibvirtFields --> MachineHelper
    
    MachineHelper --> MachineryRef
```

**Common Required Fields:**
- `label`: Machine identifier known to the hypervisor
- `ip`: Static IP address configured in the guest OS
- `platform`: Operating system type (windows, linux)
- `os_version`: OS version string for compatibility matching
- `architecture`: CPU architecture (amd64, x86)
- `agent_port`: TCP port where the Cuckoo agent listens

**Optional Fields:**
- `mac_address`: Network interface MAC address
- `snapshot`: Named snapshot to restore (if not using current)
- `interface`: Override network interface for this machine
- `tags`: List of capability tags for sample matching

**Sources:** [machineries/cuckoo/machineries/abstracts.py:49-65](), [machineries/cuckoo/machineries/config.py:28-50]()

## Network Capture Configuration

The machinery system handles network traffic capture during analysis using `tcpdump` integration. Network configuration operates at both global and per-machine levels.

```mermaid
graph TB
    subgraph "Network Configuration Hierarchy"
        GlobalInterface["Global Interface<br/>machinery.interface"]
        MachineInterface["Machine Interface<br/>machine.interface"]
        FallbackLogic["Interface Selection<br/>(abstracts.py:93-103)"]
    end
    
    subgraph "Network Capture Process"
        TCPDumpPath["tcpdump Binary<br/>cuckoo.tcpdump.path"]
        CaptureSetup["TCPDump Setup<br/>(abstracts.py:106-119)"]
        HostFiltering["Host-based Filtering<br/>machine.ip"]
        PortIgnoring["Port Ignoring<br/>ignore_ip_ports"]
    end
    
    subgraph "Capture Lifecycle"
        StartCapture["start_netcapture()<br/>(abstracts.py:93-119)"]
        StopCapture["stop_netcapture()<br/>(abstracts.py:121-129)"]
        CaptureStorage["netcaptures dict<br/>Per-machine storage"]
    end
    
    MachineInterface --> FallbackLogic
    GlobalInterface --> FallbackLogic
    FallbackLogic --> CaptureSetup
    
    TCPDumpPath --> CaptureSetup
    CaptureSetup --> HostFiltering
    HostFiltering --> PortIgnoring
    
    StartCapture --> CaptureStorage
    CaptureStorage --> StopCapture
```

**Interface Selection Logic:**
1. Use machine-specific `interface` if configured
2. Fall back to machinery global `interface`
3. Raise `MachineNetCaptureError` if neither is set

**Capture Configuration:**
- **Target Host**: Automatically set to machine IP address
- **Ignore Ports**: Skip specified IP:port combinations
- **PCAP Storage**: Written to analysis-specific path
- **Error Handling**: `NetworkCaptureError` converted to `MachineNetCaptureError`

**Sources:** [machineries/cuckoo/machineries/abstracts.py:93-129]()

## Configuration Management

The machinery system provides tools for dynamic configuration management, including machine import from VMCloak and configuration validation.

### Configuration Tools

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `add_machine()` | Add new machine to config | [machineries/cuckoo/machineries/configtools.py:83-86]() |
| `delete_machines()` | Remove machines from config | [machineries/cuckoo/machineries/configtools.py:72-80]() |
| `import_vmcloak_machines()` | Import VMCloak-generated VMs | [machineries/cuckoo/machineries/configtools.py:93-129]() |

### VMCloak Integration

QEMU machinery supports importing machines created by VMCloak through the `vmcloak_info_to_machineconf()` function:

```mermaid
graph LR
    subgraph "VMCloak Import Process"
        VMCloakDir["VMCloak VM Directory<br/>Contains machineinfo.json"]
        MachineInfo["machineinfo.json<br/>• Machine metadata<br/>• Start arguments<br/>• Network config"]
        ConfigConversion["vmcloak_info_to_machineconf()<br/>(qemu.py:327-381)"]
    end
    
    subgraph "Configuration Generation"
        ExtractedConfig["Extracted Configuration<br/>• qcow2_path<br/>• snapshot_path<br/>• machineinfo_path"]
        ValidationStep["Configuration Validation<br/>• start_args validation<br/>• Required fields check"]
        ConfigUpdate["Configuration Update<br/>Machinery config file"]
    end
    
    VMCloakDir --> MachineInfo
    MachineInfo --> ConfigConversion
    ConfigConversion --> ExtractedConfig
    ExtractedConfig --> ValidationStep
    ValidationStep --> ConfigUpdate
```

**VMCloak Import Requirements:**
- `machineinfo.json` must contain `machine` object
- Required fields: `name`, `ip`, `agent_port`, `os_name`, `os_version`, `architecture`, `bridge`, `disk`, `memory_snapshot`, `tags`, `start_args`
- Start arguments must include `%DISPOSABLE_DISK_PATH%` placeholder
- Start arguments cannot contain forbidden QEMU options

**Sources:** [machineries/cuckoo/machineries/modules/qemu.py:327-381](), [machineries/cuckoo/machineries/configtools.py:93-129]()

## State Management

The machinery system implements a unified state model that maps hypervisor-specific states to common Cuckoo states for consistent analysis workflow management.

```mermaid
graph TB
    subgraph "State Model"
        CuckooStates["Cuckoo States<br/>• POWEROFF<br/>• STARTING<br/>• RUNNING<br/>• PAUSED<br/>• STOPPING"]
    end
    
    subgraph "Hypervisor State Mapping"
        ProxmoxStates["Proxmox qmpstatus<br/>• running → RUNNING<br/>• paused → PAUSED<br/>• stopped → POWEROFF"]
        QEMUStates["QEMU QMP Status<br/>• inmigrate → STARTING<br/>• postmigrate → PAUSED<br/>• running → RUNNING<br/>• paused → PAUSED"]
        LibvirtStates["Libvirt Domain States<br/>• VIR_DOMAIN_RUNNING → RUNNING<br/>• VIR_DOMAIN_PAUSED → PAUSED<br/>• VIR_DOMAIN_SHUTOFF → POWEROFF"]
    end
    
    subgraph "State Operations"
        StateQuery["state() method<br/>Query current state"]
        StateTransitions["State Transitions<br/>• restore_start()<br/>• stop()<br/>• handle_paused()"]
        ErrorHandling["Error Handling<br/>• MachineUnexpectedStateError<br/>• MachineryUnhandledStateError"]
    end
    
    ProxmoxStates --> CuckooStates
    QEMUStates --> CuckooStates  
    LibvirtStates --> CuckooStates
    
    CuckooStates --> StateQuery
    StateQuery --> StateTransitions
    StateTransitions --> ErrorHandling
```

**State Transition Requirements:**
- **restore_start()**: Requires `POWEROFF` state
- **stop()**: Cannot stop already stopped machines
- **handle_paused()**: Resumes paused machines to `RUNNING`

**Error Conditions:**
- Unknown hypervisor states raise `MachineryUnhandledStateError`
- Unexpected state transitions raise `MachineUnexpectedStateError`
- Communication failures raise `MachineryConnectionError`

**Sources:** [machineries/cuckoo/machineries/modules/proxmox.py:258-263](), [machineries/cuckoo/machineries/modules/qemu.py:272-277](), [machineries/cuckoo/machineries/modules/libvirt.py:73-86]()

---

# Page: Processing Configuration

# Processing Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [processing/cuckoo/processing/abtracts.py](processing/cuckoo/processing/abtracts.py)
- [processing/cuckoo/processing/cfgextr/__init__.py](processing/cuckoo/processing/cfgextr/__init__.py)
- [processing/cuckoo/processing/cfgextr/cfgextr.py](processing/cuckoo/processing/cfgextr/cfgextr.py)
- [processing/cuckoo/processing/cfgextr/emotet.py](processing/cuckoo/processing/cfgextr/emotet.py)
- [processing/cuckoo/processing/config.py](processing/cuckoo/processing/config.py)
- [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2)
- [processing/cuckoo/processing/post/cfgextr.py](processing/cuckoo/processing/post/cfgextr.py)
- [processing/cuckoo/processing/post/intelmq.py](processing/cuckoo/processing/post/intelmq.py)
- [processing/cuckoo/processing/post/misp.py](processing/cuckoo/processing/post/misp.py)
- [processing/cuckoo/processing/pre/intelmq.py](processing/cuckoo/processing/pre/intelmq.py)
- [processing/cuckoo/processing/pre/mhr.py](processing/cuckoo/processing/pre/mhr.py)
- [processing/cuckoo/processing/pre/misp.py](processing/cuckoo/processing/pre/misp.py)
- [processing/cuckoo/processing/reporting/intelmq.py](processing/cuckoo/processing/reporting/intelmq.py)
- [processing/cuckoo/processing/reporting/misp.py](processing/cuckoo/processing/reporting/misp.py)
- [processing/cuckoo/processing/signatures/pattern.py](processing/cuckoo/processing/signatures/pattern.py)

</details>



This document covers the configuration of Cuckoo3's analysis processing pipeline, including processors, signatures, external integrations, and analysis modules. This configuration determines how submitted samples are analyzed, what external services are queried, and how results are processed and reported.

For core system configuration, see [Core Configuration](#5.1). For configuring VM management and analysis environments, see [Machinery Configuration](#5.2). For external service integrations like MISP and Elasticsearch, see [External Integrations Configuration](#5.4).

## Configuration Architecture Overview

The processing configuration is organized into multiple YAML files, each handling specific aspects of the analysis pipeline. The configuration system uses type validation and constraint checking to ensure proper settings.

```mermaid
graph TB
    subgraph "Processing Configuration Files"
        IdentConfig["identification.yaml<br/>• File type detection<br/>• Target selection<br/>• Extension priorities"]
        PostConfig["post.yaml<br/>• Signature limits<br/>• Process limits<br/>• IOC constraints"]
        SuricataConfig["suricata.yaml<br/>• Network analysis<br/>• Rule processing<br/>• Alert classification"]
    end
    
    subgraph "External Service Configs"
        VTConfig["virustotal.yaml<br/>• API integration<br/>• Scoring thresholds"]
        MISPConfig["misp.yaml<br/>• Threat intelligence<br/>• Event creation"]
        IntelMQConfig["intelmq.yaml<br/>• Feed processing<br/>• Event reporting"]
        ESConfig["elasticsearch.yaml<br/>• Data indexing<br/>• Search configuration"]
    end
    
    subgraph "Processing Pipeline"
        PreProcessing["Pre-Processing<br/>• Static analysis<br/>• Threat intel lookup"]
        DynamicAnalysis["Dynamic Analysis<br/>• Behavioral monitoring<br/>• Network capture"]
        PostProcessing["Post-Processing<br/>• Signature matching<br/>• Report generation"]
    end
    
    IdentConfig --> PreProcessing
    VTConfig --> PreProcessing
    MISPConfig --> PreProcessing
    IntelMQConfig --> PreProcessing
    
    SuricataConfig --> DynamicAnalysis
    
    PostConfig --> PostProcessing
    MISPConfig --> PostProcessing
    IntelMQConfig --> PostProcessing
    ESConfig --> PostProcessing
```

Sources: [processing/cuckoo/processing/config.py:1-257]()

## Configuration Type System

Cuckoo3 uses a sophisticated configuration validation system with custom type loaders for each configuration file. The system ensures that configuration values meet specific constraints and formats.

```mermaid
graph LR
    subgraph "Configuration Classes"
        ConfigString["config.String<br/>• Basic string validation<br/>• Allow empty options"]
        ConfigInt["config.Int<br/>• Numeric validation<br/>• Min/max constraints"]
        ConfigBoolean["config.Boolean<br/>• True/false values<br/>• Default handling"]
        ConfigHTTPUrl["config.HTTPUrl<br/>• URL validation<br/>• Protocol checking"]
        ScoringLevel["ScoringLevel<br/>• Custom validator<br/>• Signature levels"]
    end
    
    subgraph "Validation Pipeline"
        TypeLoader["typeloaders dictionary<br/>• File-specific schemas<br/>• Nested validation"]
        Constraints["Constraint Checking<br/>• Value ranges<br/>• Format validation"]
        DefaultValues["Default Value Handling<br/>• Fallback configuration<br/>• Required fields"]
    end
    
    ConfigString --> TypeLoader
    ConfigInt --> TypeLoader
    ConfigBoolean --> TypeLoader
    ConfigHTTPUrl --> TypeLoader
    ScoringLevel --> TypeLoader
    
    TypeLoader --> Constraints
    Constraints --> DefaultValues
```

Sources: [processing/cuckoo/processing/config.py:9-21](), [processing/cuckoo/processing/config.py:22-257]()

## File Identification Configuration

The identification configuration controls how submitted files are analyzed and which analysis targets are selected. This is critical for determining the appropriate analysis path for different file types.

| Configuration Key | Type | Purpose | Default |
|------------------|------|---------|---------|
| `tags` | Dict[List[String]] | Maps analysis tags to machine types | Office files → office machines |
| `log_unidentified` | Boolean | Log files that cannot be identified | `false` |
| `extension_priority` | List[String] | Priority order for file extensions | exe, msi, docm, doc, etc. |

```mermaid
graph TD
    subgraph "File Identification Flow"
        SubmittedFile["Submitted File"]
        FileAnalysis["File Type Analysis"]
        TagMapping["Tag Mapping"]
        MachineSelection["Machine Selection"]
        TargetSelection["Target Selection"]
    end
    
    subgraph "Configuration Points"
        TagsConfig["tags configuration<br/>• office → microsoft_word<br/>• dotnet → microsoft_dotnet<br/>• python → python"]
        ExtensionPriority["extension_priority<br/>• exe (highest)<br/>• msi<br/>• docm, doc<br/>• pdf (lower)"]
        LogConfig["log_unidentified<br/>• Debug unrecognized files<br/>• Improve identification"]
    end
    
    SubmittedFile --> FileAnalysis
    FileAnalysis --> TagMapping
    TagsConfig --> TagMapping
    TagMapping --> MachineSelection
    MachineSelection --> TargetSelection
    ExtensionPriority --> TargetSelection
    FileAnalysis --> LogConfig
```

Sources: [processing/cuckoo/processing/config.py:24-78]()

## Processor Configuration Framework

Processors in Cuckoo3 follow a standardized configuration pattern with common attributes and lifecycle methods. Each processor type has specific configuration requirements.

```mermaid
graph TB
    subgraph "Processor Base Classes"
        ProcessorBase["Processor<br/>• ORDER: execution order<br/>• KEY: result storage key<br/>• CATEGORY: file/url types"]
        ReporterBase["Reporter<br/>• ORDER: execution order<br/>• CATEGORY: analysis types<br/>• Stage handlers"]
        EventConsumerBase["EventConsumer<br/>• ORDER: execution order<br/>• event_types: handled events<br/>• CATEGORY: analysis types"]
    end
    
    subgraph "Processor Lifecycle"
        InitOnce["init_once()<br/>• Class-level setup<br/>• Configuration loading"]
        Enabled["enabled()<br/>• Runtime enablement<br/>• Dependency checking"]
        Init["init()<br/>• Instance setup<br/>• Connection establishment"]
        Start["start()<br/>• Main processing<br/>• Result generation"]
        Cleanup["cleanup()<br/>• Resource cleanup<br/>• Connection closing"]
    end
    
    ProcessorBase --> InitOnce
    ReporterBase --> InitOnce
    EventConsumerBase --> InitOnce
    
    InitOnce --> Enabled
    Enabled --> Init
    Init --> Start
    Start --> Cleanup
```

Sources: [processing/cuckoo/processing/abtracts.py:5-41](), [processing/cuckoo/processing/abtracts.py:43-91](), [processing/cuckoo/processing/abtracts.py:129-156]()

## External Service Configuration

Multiple external services can be integrated into the processing pipeline, each with its own configuration requirements and processing stages.

### VirusTotal Configuration

| Setting | Type | Purpose | Default |
|---------|------|---------|---------|
| `enabled` | Boolean | Enable VirusTotal integration | `true` |
| `key` | String (sensitive) | API key for VirusTotal | Default demo key |
| `min_suspicious` | Int | Minimum detections for suspicious rating | 3 |
| `min_malicious` | Int | Minimum detections for malicious rating | 5 |

### MISP Configuration

MISP configuration is split into processing (threat intelligence lookup) and reporting (event creation) sections:

```mermaid
graph LR
    subgraph "MISP Processing Config"
        ProcessingEnabled["enabled: false"]
        ProcessingURL["url: MISP server"]
        ProcessingKey["key: API key"]
        ProcessingPre["pre: file hash queries"]
        ProcessingPost["post: IOC queries"]
    end
    
    subgraph "MISP Reporting Config"
        ReportingEnabled["enabled: false"]
        ReportingURL["url: MISP server"]
        ReportingKey["key: API key"]
        ReportingEvent["event: MISP event settings"]
        ReportingAttributes["attributes: IOC inclusion"]
    end
    
    subgraph "Processing Stages"
        PreStage["Pre-Processing<br/>• Hash lookups<br/>• Known indicators"]
        PostStage["Post-Processing<br/>• Network IOCs<br/>• Behavioral indicators"]
        ReportingStage["Reporting<br/>• Event creation<br/>• Attribute publishing"]
    end
    
    ProcessingPre --> PreStage
    ProcessingPost --> PostStage
    ReportingEvent --> ReportingStage
    ReportingAttributes --> ReportingStage
```

Sources: [processing/cuckoo/processing/config.py:109-181]()

## Signature and Pattern Configuration

The signature system configuration controls behavioral pattern matching and scoring. This includes limits on IOCs (Indicators of Compromise) and signature processing constraints.

```mermaid
graph TD
    subgraph "Signature Configuration"
        PostConfig["post.yaml"]
        MaxIOCs["max_iocs: 100<br/>• IOC count limit per signature"]
        MaxIOCBytes["max_ioc_bytes: 20480<br/>• Maximum IOC data size"]
        MaxProcesses["max_processes: 100<br/>• Process tracking limit"]
    end
    
    subgraph "Signature Processing"
        PatternScanner["PatternScanner<br/>• Hyperscan database<br/>• Pattern matching"]
        SigMatchTracker["SigMatchTracker<br/>• Match tracking<br/>• Signature scoring"]
        LoadedSignatures["LoadedSignatures<br/>• YAML signature loading<br/>• Pattern compilation"]
    end
    
    subgraph "Scoring System"
        ScoringLevel["ScoringLevel validator<br/>• informational<br/>• suspicious<br/>• likely malicious<br/>• malicious<br/>• known bad"]
        Levels["Levels.LEVEL_SCORE<br/>• Score mapping<br/>• Threshold validation"]
    end
    
    PostConfig --> MaxIOCs
    PostConfig --> MaxIOCBytes
    PostConfig --> MaxProcesses
    
    MaxIOCs --> PatternScanner
    MaxIOCBytes --> SigMatchTracker
    MaxProcesses --> LoadedSignatures
    
    ScoringLevel --> Levels
    Levels --> SigMatchTracker
```

Sources: [processing/cuckoo/processing/config.py:250-256](), [processing/cuckoo/processing/config.py:9-20](), [processing/cuckoo/processing/signatures/pattern.py:253-278]()

## Network Analysis Configuration

Suricata network analysis configuration controls how network traffic is processed and how alerts are classified and scored.

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| `enabled` | Enable Suricata processing | Boolean flag |
| `unix_sock_path` | Suricata command socket | Socket file path |
| `evelog_filename` | Event log file name | Default: `eve.json` |
| `classification_config` | Alert classification rules | Classification file path |
| `classtype_scores` | Alert type scoring | Score level mapping |
| `ignore_sigids` | Ignored signature IDs | List of signature IDs |

```mermaid
graph TB
    subgraph "Suricata Configuration"
        SuricataEnabled["enabled: false"]
        SocketPath["unix_sock_path<br/>/var/run/suricata/suricata-command.socket"]
        EveLog["evelog_filename: eve.json"]
        ClassificationConfig["classification_config<br/>/etc/suricata/classification.config"]
    end
    
    subgraph "Alert Classification"
        ClasstypeScores["classtype_scores<br/>• command-and-control: known bad<br/>• trojan-activity: malicious<br/>• external-ip-check: suspicious"]
        IgnoreSigids["ignore_sigids<br/>• List of signature IDs<br/>• Skip specific alerts"]
    end
    
    subgraph "Processing Flow"
        NetworkCapture["Network Capture<br/>• PCAP files<br/>• Traffic analysis"]
        SuricataAnalysis["Suricata Analysis<br/>• Rule matching<br/>• Alert generation"]
        AlertScoring["Alert Scoring<br/>• Classification mapping<br/>• Score assignment"]
    end
    
    SuricataEnabled --> NetworkCapture
    SocketPath --> SuricataAnalysis
    EveLog --> SuricataAnalysis
    ClassificationConfig --> AlertScoring
    ClasstypeScores --> AlertScoring
    NetworkCapture --> SuricataAnalysis
    SuricataAnalysis --> AlertScoring
```

Sources: [processing/cuckoo/processing/config.py:219-249]()

## Configuration Extraction Settings

Configuration extraction from malware memory dumps uses specialized extractors for different malware families. The system is designed to be extensible with new extractors.

```mermaid
graph LR
    subgraph "Config Extraction Framework"
        ConfigExtractor["ConfigExtractor<br/>• FAMILY: malware family<br/>• search(): extraction logic"]
        ConfigMemdump["ConfigMemdump<br/>• Memory dump parsing<br/>• Address validation"]
        ExtractedConfig["ExtractedConfig<br/>• Configuration storage<br/>• Family tracking"]
    end
    
    subgraph "Extraction Process"
        MemoryDumps["Memory Dumps<br/>• Process memory<br/>• Dump files"]
        PatternMatching["Pattern Matching<br/>• YARA rules<br/>• Binary analysis"]
        ConfigParsing["Config Parsing<br/>• C2 extraction<br/>• Key recovery"]
        ResultStorage["Result Storage<br/>• IOC generation<br/>• Signature creation"]
    end
    
    subgraph "Example Extractors"
        EmotetExtractor["Emotet Extractor<br/>• RSA key extraction<br/>• C2 IP/port parsing"]
        GenericExtractor["Generic Extractors<br/>• Pattern-based<br/>• Family-specific"]
    end
    
    ConfigExtractor --> MemoryDumps
    ConfigMemdump --> PatternMatching
    ExtractedConfig --> ConfigParsing
    
    MemoryDumps --> PatternMatching
    PatternMatching --> ConfigParsing
    ConfigParsing --> ResultStorage
    
    EmotetExtractor --> ConfigExtractor
    GenericExtractor --> ConfigExtractor
```

Sources: [processing/cuckoo/processing/cfgextr/cfgextr.py:189-195](), [processing/cuckoo/processing/cfgextr/emotet.py:12-46](), [processing/cuckoo/processing/post/cfgextr.py:21-97]()

## Advanced Configuration Patterns

The processing configuration system supports several advanced patterns for complex analysis scenarios:

### Configuration Dependencies

Many processors have dependencies on external services or specific configurations. The system handles these through the `enabled()` class method and dependency checking:

```mermaid
graph TD
    subgraph "Dependency Resolution"
        ConfigCheck["Configuration Check<br/>• Required settings<br/>• Service availability"]
        ServiceValidation["Service Validation<br/>• Connection testing<br/>• API verification"]
        ProcessorEnabled["Processor Enabled<br/>• Runtime enablement<br/>• Graceful degradation"]
    end
    
    subgraph "Error Handling"
        DisablePluginError["DisablePluginError<br/>• Processor disabling<br/>• Error reporting"]
        GracefulFallback["Graceful Fallback<br/>• Continue processing<br/>• Log warnings"]
    end
    
    ConfigCheck --> ServiceValidation
    ServiceValidation --> ProcessorEnabled
    ServiceValidation --> DisablePluginError
    DisablePluginError --> GracefulFallback
```

### Configuration Inheritance

The configuration system supports default values, constraints, and type validation across multiple configuration files:

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| Default Values | `default_val` parameter | Provide sensible defaults |
| Constraints | `min_value`, `max_value` | Validate configuration ranges |
| Sensitive Data | `sensitive=True` | Mark confidential settings |
| Required Fields | `required=True` | Enforce mandatory configuration |

Sources: [processing/cuckoo/processing/config.py:80-87](), [processing/cuckoo/processing/pre/misp.py:48-49](), [processing/cuckoo/processing/post/misp.py:46-47]()

---

# Page: External Integrations Configuration

# External Integrations Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json](common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json](common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json](common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json)
- [common/cuckoo/common/elastic.py](common/cuckoo/common/elastic.py)
- [common/cuckoo/common/intelmq.py](common/cuckoo/common/intelmq.py)
- [processing/cuckoo/processing/config.py](processing/cuckoo/processing/config.py)
- [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2)
- [processing/cuckoo/processing/post/intelmq.py](processing/cuckoo/processing/post/intelmq.py)
- [processing/cuckoo/processing/post/misp.py](processing/cuckoo/processing/post/misp.py)
- [processing/cuckoo/processing/pre/intelmq.py](processing/cuckoo/processing/pre/intelmq.py)
- [processing/cuckoo/processing/pre/mhr.py](processing/cuckoo/processing/pre/mhr.py)
- [processing/cuckoo/processing/pre/misp.py](processing/cuckoo/processing/pre/misp.py)
- [processing/cuckoo/processing/reporting/intelmq.py](processing/cuckoo/processing/reporting/intelmq.py)
- [processing/cuckoo/processing/reporting/misp.py](processing/cuckoo/processing/reporting/misp.py)

</details>



This document covers the configuration of external integrations in Cuckoo3, including threat intelligence platforms, analysis services, and data storage systems. These integrations enhance analysis capabilities by providing additional context, threat intelligence feeds, and centralized data storage.

For information about core system configuration, see [Core Configuration](#5.1). For processing pipeline configuration, see [Processing Configuration](#5.3).

## Overview

Cuckoo3 supports multiple external integrations that operate during different phases of analysis:

- **Threat Intelligence Platforms**: MISP, IntelMQ for IOC enrichment and reporting
- **Analysis Services**: VirusTotal, IRMA, MHR for additional malware analysis
- **Data Storage**: Elasticsearch for centralized indexing and search
- **Network Analysis**: Suricata for network intrusion detection

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigPy["processing/config.py<br/>typeloaders dict"]
        Templates["data/conftemplates/<br/>YAML templates"]
    end
    
    subgraph "External Services"
        MISP["MISP Platform<br/>misp.yaml"]
        IntelMQ["IntelMQ Feeds<br/>intelmq.yaml"] 
        Elasticsearch["Elasticsearch<br/>elasticsearch.yaml"]
        VirusTotal["VirusTotal API<br/>virustotal.yaml"]
        MHR["MHR Database<br/>mhr.yaml"]
        IRMA["IRMA Platform<br/>irma.yaml"]
        Suricata["Suricata IDS<br/>suricata.yaml"]
    end
    
    subgraph "Processing Phases"
        PreProcessing["Pre-Processing<br/>IOC Lookup"]
        PostProcessing["Post-Processing<br/>IOC Enrichment"]
        Reporting["Reporting<br/>Event Creation"]
    end
    
    ConfigPy --> MISP
    ConfigPy --> IntelMQ
    ConfigPy --> Elasticsearch
    ConfigPy --> VirusTotal
    ConfigPy --> MHR
    ConfigPy --> IRMA
    ConfigPy --> Suricata
    
    MISP --> PreProcessing
    MISP --> PostProcessing
    MISP --> Reporting
    
    IntelMQ --> PreProcessing
    IntelMQ --> PostProcessing
    IntelMQ --> Reporting
    
    Elasticsearch --> Reporting
    VirusTotal --> PreProcessing
    MHR --> PreProcessing
    IRMA --> PreProcessing
    Suricata --> PostProcessing
```

Sources: [processing/cuckoo/processing/config.py:22-257]()

## Configuration Structure

External integrations are configured through YAML files with validation defined in the `typeloaders` dictionary. Each integration has specific configuration sections for different operational phases.

### Configuration Validation

The configuration system uses typed loaders to validate settings:

| Integration | Config File | Validation Class |
|-------------|-------------|-----------------|
| MISP | `misp.yaml` | `config.HTTPUrl`, `config.Boolean`, `config.String` |
| IntelMQ | `intelmq.yaml` | `config.HTTPUrl`, `config.Int`, `config.List` |
| Elasticsearch | `elasticsearch.yaml` | `config.HTTPUrl`, `config.Int`, `config.String` |
| VirusTotal | `virustotal.yaml` | `config.String`, `config.Int`, `config.Boolean` |
| MHR | `mhr.yaml` | `config.HTTPUrl`, `config.String`, `config.Int` |

Sources: [processing/cuckoo/processing/config.py:79-257]()

## MISP Integration Configuration

MISP (Malware Information Sharing Platform) integration supports both intelligence gathering and event reporting.

### MISP Configuration Structure

```mermaid
graph TB
    subgraph "MISP Configuration"
        MispConfig["misp.yaml"]
        
        subgraph "Processing Section"
            ProcEnabled["enabled: Boolean"]
            ProcURL["url: HTTPUrl"] 
            ProcKey["key: String (sensitive)"]
            ProcTLS["verify_tls: Boolean"]
            ProcTimeout["timeout: Int"]
            
            subgraph "Pre-Processing"
                PreEventLimit["event_limit: Int"]
                PreQueryIDs["query_ids_flag: Int"]
                PreTimestamp["publish_timestamp: String"]
                PreHashes["file.hashes: List[String]"]
            end
            
            subgraph "Post-Processing"
                PostQueryLimits["query_limits: Dict[Int]"]
                PostEventLimits["event_limits: Dict[Int]"]
                PostQueryFlags["query_ids_flags: Dict[Int]"]
                PostTimestamps["publish_timestamps: Dict[String]"]
            end
        end
        
        subgraph "Reporting Section"
            RepEnabled["enabled: Boolean"]
            RepURL["url: HTTPUrl"]
            RepKey["key: String (sensitive)"]
            RepMinScore["min_score: Int"]
            RepWebURL["web_baseurl: HTTPUrl"]
            
            subgraph "Event Settings"
                EventDist["distribution: Int"]
                EventShare["sharing_group: Int"]
                EventThreat["threat_level: Int"]
                EventAnalysis["analysis: Int"]
                EventMitre["galaxy_mitre_attack: Boolean"]
                EventPublish["publish: Boolean"]
                EventTags["tags: List[String]"]
                
                subgraph "Attributes"
                    AttrIPs["ip_addresses: include, ids"]
                    AttrDomains["domains: include, ids"]
                    AttrURLs["urls: include, ids"]
                    AttrMutexes["mutexes: include, ids"]
                    AttrHashes["sample_hashes: include, ids, upload_sample"]
                end
            end
        end
    end
```

Sources: [processing/cuckoo/processing/config.py:109-181](), [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2:1-125]()

### MISP Processing Classes

The MISP integration uses several processor and reporter classes:

- **Pre-processing**: `MISPInfoGather` in [processing/cuckoo/processing/pre/misp.py:11-93]()
- **Post-processing**: `MispInfoGather` in [processing/cuckoo/processing/post/misp.py:11-157]()  
- **Reporting**: `MISP` in [processing/cuckoo/processing/reporting/misp.py:15-167]()

## IntelMQ Integration Configuration

IntelMQ integration provides threat intelligence feeds through Elasticsearch and supports event reporting.

### IntelMQ Configuration

```mermaid
graph TB
    subgraph "IntelMQ Configuration"
        IntelMQConfig["intelmq.yaml"]
        
        subgraph "Processing Section"
            ProcEnabled["enabled: Boolean"]
            ProcHosts["hosts: List[HTTPUrl]"]
            ProcIndex["index_name: String"]
            ProcQueryLimit["query_limit: Int"]
            ProcEventLimit["event_limit: Int"]
            ProcLinkURL["link_url: HTTPUrl"]
        end
        
        subgraph "Reporting Section"
            RepEnabled["enabled: Boolean"]
            RepAPIURL["api_url: HTTPUrl"]
            RepTLS["verify_tls: Boolean"]
            RepMinScore["min_score: Int"]
            RepWebURL["web_baseurl: HTTPUrl"]
            RepAccuracy["feed_accuracy: Int"]
            RepDesc["event_description: String"]
        end
    end
    
    subgraph "Processing Classes"
        PreProcessor["IntelMQInfoGather<br/>pre/intelmq.py"]
        PostProcessor["IntelMQInfoGather<br/>post/intelmq.py"]
        Reporter["IntelMQ<br/>reporting/intelmq.py"]
    end
    
    subgraph "Core Classes"
        IntelMQElastic["IntelMQElastic<br/>common/intelmq.py"]
        IntelMQEventMaker["IntelMQEventMaker<br/>common/intelmq.py"]
    end
    
    IntelMQConfig --> PreProcessor
    IntelMQConfig --> PostProcessor
    IntelMQConfig --> Reporter
    
    PreProcessor --> IntelMQElastic
    PostProcessor --> IntelMQElastic
    Reporter --> IntelMQEventMaker
```

Sources: [processing/cuckoo/processing/config.py:182-202](), [common/cuckoo/common/intelmq.py:156-255]()

## Elasticsearch Integration Configuration

Elasticsearch provides centralized indexing and search capabilities for analysis data.

### Elasticsearch Configuration and Components

```mermaid
graph TB
    subgraph "Elasticsearch Configuration"
        ESConfig["elasticsearch.yaml"]
        ESEnabled["enabled: Boolean"]
        ESHosts["hosts: List[HTTPUrl]"]
        ESTimeout["timeout: Int"]
        ESWindow["max_result_window: Int"]
        ESUser["user: String"]
        ESPassword["password: String"]
        ESCerts["ca_certs: String"]
        
        subgraph "Index Configuration"
            IndexNames["indices.names"]
            AnalysesIndex["analyses: String"]
            TasksIndex["tasks: String"]
            EventsIndex["events: String"]
        end
    end
    
    subgraph "Core Components"
        ESManager["_ESManager<br/>common/elastic.py"]
        ManagerInstance["manager<br/>global instance"]
    end
    
    subgraph "Index Mappings"
        AnalysesMapping["analysesmapping.json<br/>Analysis metadata"]
        TasksMapping["tasksmapping.json<br/>Task data"]
        EventsMapping["eventsmapping.json<br/>Event data"]
    end
    
    subgraph "Operations"
        IndexAnalysis["index_analysis()"]
        IndexTask["index_task()"]
        IndexEvents["index_events()"]
        Search["search()"]
        UpdateAnalysis["update_analysis()"]
    end
    
    ESConfig --> ESManager
    ESManager --> ManagerInstance
    
    AnalysesMapping --> AnalysesIndex
    TasksMapping --> TasksIndex
    EventsMapping --> EventsIndex
    
    ManagerInstance --> IndexAnalysis
    ManagerInstance --> IndexTask
    ManagerInstance --> IndexEvents
    ManagerInstance --> Search
    ManagerInstance --> UpdateAnalysis
```

Sources: [processing/cuckoo/processing/config.py:203-218](), [common/cuckoo/common/elastic.py:37-166]()

### Elasticsearch Index Structure

The Elasticsearch integration maintains three primary indices:

| Index | Purpose | Key Fields |
|-------|---------|------------|
| `analyses` | Analysis metadata | `analysis_id`, `category`, `signatures`, `tags`, `families` |
| `tasks` | Task execution data | `task_id`, `analysis_id`, `score`, `machine`, `ttps` |
| `events` | Event data | `type`, `subtype`, `values`, `task_id`, `analysis_id` |

Sources: [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json:1-96](), [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json:1-45](), [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json:1-25]()

## Additional Service Configurations

### VirusTotal Configuration

```yaml
enabled: Boolean (default: true)
key: String (sensitive, API key)
min_suspicious: Int (default: 3)
min_malicious: Int (default: 5)
```

### MHR Configuration

```yaml
enabled: Boolean (default: false)
timeout: Int (default: 60)
url: HTTPUrl
user: String
password: String
min_suspicious: Int (default: 10)
min_malicious: Int (default: 30)
```

### IRMA Configuration

```yaml
enabled: Boolean (default: false)
min_suspicious: Int (default: 3)
min_malicious: Int (default: 5)
timeout: Int (default: 60)
scan: Boolean (default: false)
force: Boolean (default: false)
url: HTTPUrl
probes: String
submitter: String
rescan_time: Int (default: 15)
```

### Suricata Configuration

```yaml
enabled: Boolean (default: false)
unix_sock_path: UnixSocketPath
process_timeout: Int (default: 60)
evelog_filename: String (default: "eve.json")
classification_config: FilePath
classtype_scores: Dict[ScoringLevel]
ignore_sigids: List[Int]
```

Sources: [processing/cuckoo/processing/config.py:79-257]()

## Integration Workflow

```mermaid
sequenceDiagram
    participant Analysis as "Analysis Engine"
    participant Config as "Configuration System"
    participant PreProc as "Pre-Processors"
    participant PostProc as "Post-Processors"
    participant Reporters as "Reporters"
    participant External as "External Services"
    
    Analysis->>Config: Load integration configs
    Config->>Config: Validate configurations
    
    Analysis->>PreProc: Start pre-processing
    PreProc->>External: Query threat intelligence
    External->>PreProc: Return IOC data
    PreProc->>Analysis: Return enriched data
    
    Analysis->>PostProc: Start post-processing
    PostProc->>External: Query additional IOCs
    External->>PostProc: Return context data
    PostProc->>Analysis: Return analysis results
    
    Analysis->>Reporters: Start reporting
    Reporters->>External: Submit events/reports
    External->>Reporters: Confirm submission
    Reporters->>Analysis: Report completion
```

Sources: [processing/cuckoo/processing/pre/misp.py:76-93](), [processing/cuckoo/processing/post/misp.py:126-157](), [processing/cuckoo/processing/reporting/misp.py:122-167]()

## Configuration Management

External integrations support configuration templates and validation:

1. **Template System**: Jinja2 templates in `data/conftemplates/` generate configuration files
2. **Type Validation**: Configuration classes validate data types and constraints
3. **Sensitive Data**: API keys and passwords marked as sensitive
4. **Connection Testing**: Integration classes include verification methods

The configuration system ensures proper validation and secure handling of credentials while maintaining flexibility for different deployment scenarios.

Sources: [processing/cuckoo/processing/config.py:22-257](), [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2:1-125]()

---

# Page: Analysis Pipeline Deep Dive

# Analysis Pipeline Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/analyses.py](common/cuckoo/common/analyses.py)
- [common/cuckoo/common/guest.py](common/cuckoo/common/guest.py)
- [common/cuckoo/common/ipc.py](common/cuckoo/common/ipc.py)
- [common/cuckoo/common/strictcontainer.py](common/cuckoo/common/strictcontainer.py)
- [common/cuckoo/common/task.py](common/cuckoo/common/task.py)
- [common/cuckoo/common/taskflow.py](common/cuckoo/common/taskflow.py)
- [core/cuckoo/control.py](core/cuckoo/control.py)
- [processing/cuckoo/processing/family.py](processing/cuckoo/processing/family.py)
- [processing/cuckoo/processing/reporting/disk.py](processing/cuckoo/processing/reporting/disk.py)
- [processing/cuckoo/processing/signatures/signature.py](processing/cuckoo/processing/signatures/signature.py)
- [processing/cuckoo/processing/worker.py](processing/cuckoo/processing/worker.py)

</details>



This document provides a detailed explanation of how analysis works internally in Cuckoo3, from initial submission to final report generation. It covers the complete pipeline including state management, processing stages, task execution, and result aggregation.

For information about configuring the analysis pipeline, see [Processing Configuration](#5.3). For details about the web interface and user-facing analysis workflows, see [Analysis Results](#4.3).

## Overview

The Cuckoo3 analysis pipeline is built around a state-driven workflow that progresses through distinct phases: identification, pre-processing, dynamic execution, and post-processing. The `StateController` orchestrates this flow, managing transitions between states and coordinating work across distributed nodes.

```mermaid
graph TD
    Submission["Analysis Submission"] --> Untracked["UNTRACKED State"]
    Untracked --> Identification["PENDING_IDENTIFICATION"]
    Identification --> PreProcessing["PENDING_PRE"]
    PreProcessing --> TaskCreation["Task Creation"]
    TaskCreation --> TasksPending["TASKS_PENDING"]
    TasksPending --> DynamicExecution["Dynamic Execution"]
    DynamicExecution --> PostProcessing["PENDING_POST"]
    PostProcessing --> Finished["FINISHED"]
    
    Identification --> Manual["WAITING_MANUAL"]
    Manual --> PreProcessing
    Identification --> NoSelected["NO_SELECTED"]
    
    TaskCreation --> FatalError["FATAL_ERROR"]
    Identification --> FatalError
    PreProcessing --> FatalError
    PostProcessing --> FatalError
```

**Core Analysis Pipeline Flow**

Sources: [core/cuckoo/control.py:76-187](), [common/cuckoo/common/analyses.py:43-82]()

## State Management Architecture

The `StateController` class manages the analysis workflow through a worker-based system that processes state transitions asynchronously. Each analysis progresses through defined states, with workers handling the transition logic.

```mermaid
graph TB
    subgraph "StateController System"
        StateController["StateController"]
        WorkQueue["work_queue<br/>(Queue)"]
        Workers["StateControllerWorker[]<br/>(6 workers)"]
        AnalysisLocker["_AnalysisLocker"]
    end
    
    subgraph "State Handlers"
        TrackNew["track_untracked()"]
        WorkDone["set_next_state()"]
        WorkFailed["set_failed()"]
        TaskDone["handle_task_done()"]
        TaskFailed["set_task_failed()"]
        ManualSettings["handle_manual_done()"]
    end
    
    subgraph "Processing Components"
        ProcessingHandler["processing_handler"]
        Scheduler["scheduler"]
        Nodes["nodes"]
    end
    
    StateController --> WorkQueue
    WorkQueue --> Workers
    Workers --> AnalysisLocker
    
    StateController --> TrackNew
    StateController --> WorkDone  
    StateController --> WorkFailed
    StateController --> TaskDone
    StateController --> TaskFailed
    StateController --> ManualSettings
    
    Workers --> ProcessingHandler
    Workers --> Scheduler
    Workers --> Nodes
```

**StateController Component Architecture**

The `_WorkTracker` class provides thread-safe analysis access and error tracking:

| Component | Purpose | Location |
|-----------|---------|----------|
| `StateController` | Main orchestrator for analysis workflow | [core/cuckoo/control.py:499-633]() |
| `StateControllerWorker` | Worker thread processing state changes | [core/cuckoo/control.py:434-464]() |
| `_WorkTracker` | Thread-safe analysis access wrapper | [core/cuckoo/control.py:359-433]() |
| `_AnalysisLocker` | Per-analysis locking mechanism | [core/cuckoo/control.py:478-497]() |

Sources: [core/cuckoo/control.py:499-646](), [core/cuckoo/control.py:359-497]()

## Analysis States and Transitions

The analysis pipeline defines specific states that represent different phases of processing. State transitions are managed through the `StateController` and triggered by processing completion or failure.

```mermaid
stateDiagram-v2
    [*] --> UNTRACKED : Analysis Created
    UNTRACKED --> PENDING_IDENTIFICATION : track_untracked()
    
    PENDING_IDENTIFICATION --> WAITING_MANUAL : Manual Analysis Required
    PENDING_IDENTIFICATION --> PENDING_PRE : Target Selected
    PENDING_IDENTIFICATION --> NO_SELECTED : No Target Selected
    PENDING_IDENTIFICATION --> FATAL_ERROR : Identification Failed
    
    WAITING_MANUAL --> PENDING_PRE : handle_manual_done()
    
    PENDING_PRE --> TASKS_PENDING : handle_pre_done()
    PENDING_PRE --> FATAL_ERROR : Pre-processing Failed
    
    TASKS_PENDING --> FINISHED : All Tasks Complete
    TASKS_PENDING --> FATAL_ERROR : Task Creation Failed
    
    NO_SELECTED --> [*]
    FATAL_ERROR --> [*]
    FINISHED --> [*]
```

**Analysis State Transition Diagram**

### State Definitions

| State | Description | Handler Function |
|-------|-------------|------------------|
| `UNTRACKED` | Analysis created but not yet tracked in database | `track_untracked()` |
| `PENDING_IDENTIFICATION` | File/URL identification in progress | `handle_identification_done()` |
| `WAITING_MANUAL` | Waiting for manual analysis settings | `handle_manual_done()` |
| `PENDING_PRE` | Pre-processing stage active | `handle_pre_done()` |
| `TASKS_PENDING` | Dynamic analysis tasks running | `handle_task_done()` |
| `NO_SELECTED` | No target selected for analysis | N/A |
| `FATAL_ERROR` | Unrecoverable error occurred | `set_failed()` |
| `FINISHED` | Analysis completed successfully | N/A |

Sources: [common/cuckoo/common/analyses.py:43-82](), [core/cuckoo/control.py:76-308]()

## Processing Stages

### Identification Stage

The identification stage determines what type of target is being analyzed and selects the appropriate target for further processing.

```mermaid
graph LR
    subgraph "Identification Input"
        SubmittedFile["Analysis.submitted<br/>(SubmittedFile)"]
        SubmittedURL["Analysis.submitted<br/>(SubmittedURL)"]
    end
    
    subgraph "Identification Processing"
        FileIdent["File Type Detection"]
        TargetSelect["Target Selection"]
        PlatformIdent["Platform Identification"]
    end
    
    subgraph "Identification Output"
        IdentJSON["ident.json<br/>(Identification)"]
        TargetFile["target: TargetFile"]
        TargetURL["target: TargetURL"]
    end
    
    SubmittedFile --> FileIdent
    SubmittedURL --> TargetSelect
    FileIdent --> TargetSelect
    TargetSelect --> PlatformIdent
    PlatformIdent --> IdentJSON
    IdentJSON --> TargetFile
    IdentJSON --> TargetURL
```

**Identification Stage Data Flow**

The `Identification` container stores the results:

```python
# Identification structure from strictcontainer.py
{
    "selected": bool,           # Whether a target was selected
    "target": TargetFile|TargetURL,  # Selected target details  
    "category": str,           # "file" or "url"
    "identified": bool,        # Whether identification succeeded
    "ignored": list,          # Ignored targets
    "errors": Errors          # Processing errors
}
```

Sources: [common/cuckoo/common/strictcontainer.py:511-521](), [core/cuckoo/control.py:76-119]()

### Pre-Processing Stage

Pre-processing performs static analysis, threat intelligence queries, and finalizes platform selection for task creation.

```mermaid
graph TB
    subgraph "Pre-Processing Input"
        IdentJSON["ident.json"]
        AnalysisSettings["Analysis.settings"]
    end
    
    subgraph "Pre-Processing Operations"
        StaticAnalysis["Static Analysis"]
        ThreatIntel["Threat Intelligence<br/>• VirusTotal<br/>• MISP<br/>• MHR"]
        PlatformDetermination["Platform Determination"]
        CommandMapping["Command Mapping"]
    end
    
    subgraph "Pre-Processing Output"
        PreJSON["pre.json<br/>(Pre)"]
        UpdatedPlatforms["Updated Platforms"]
        FinalTarget["Final Target"]
    end
    
    IdentJSON --> StaticAnalysis
    AnalysisSettings --> PlatformDetermination
    StaticAnalysis --> ThreatIntel
    ThreatIntel --> CommandMapping
    PlatformDetermination --> CommandMapping
    CommandMapping --> PreJSON
    PreJSON --> UpdatedPlatforms
    PreJSON --> FinalTarget
```

**Pre-Processing Stage Operations**

The `Pre` container includes:

```python
# Pre structure from strictcontainer.py
{
    "analysis_id": str,
    "score": int,              # Preliminary threat score
    "signatures": list,        # Static signatures matched
    "target": TargetFile|TargetURL,  # Final target
    "category": str,
    "command": dict,           # Platform-specific commands
    "platforms": list,         # Updated platform list
    "errors": Errors
}
```

Sources: [common/cuckoo/common/strictcontainer.py:523-546](), [core/cuckoo/control.py:121-187]()

## Task Creation and Execution

After pre-processing, the system creates tasks for each specified platform. Tasks represent individual analysis instances that will execute in virtual machines.

```mermaid
graph TB
    subgraph "Task Creation"
        AnalysisData["Analysis + Pre Results"]
        PlatformList["settings.platforms[]"]
        TaskCreation["create_all()"]
        ResourceValidation["Resource Validation"]
    end
    
    subgraph "Task Execution Flow"
        TaskPending["PENDING"]
        TaskRunning["RUNNING"]
        TaskCompleted["RUN_COMPLETED"]
        TaskPostPending["PENDING_POST"]
        TaskReported["REPORTED"]
    end
    
    subgraph "Task Components"
        TaskJSON["task.json<br/>(Task)"]
        TaskDirs["Task Directories<br/>• logs/<br/>• memory/<br/>• shots/<br/>• files/"]
        MachineAllocation["Machine Allocation"]
    end
    
    AnalysisData --> PlatformList
    PlatformList --> TaskCreation
    TaskCreation --> ResourceValidation
    ResourceValidation --> TaskJSON
    TaskJSON --> TaskDirs
    TaskJSON --> MachineAllocation
    
    TaskJSON --> TaskPending
    TaskPending --> TaskRunning
    TaskRunning --> TaskCompleted
    TaskCompleted --> TaskPostPending
    TaskPostPending --> TaskReported
```

**Task Creation and Execution Pipeline**

### Task Structure

Each task contains the necessary information for execution:

| Field | Type | Description |
|-------|------|-------------|
| `id` | str | Unique task identifier (analysis_id + task_number) |
| `analysis_id` | str | Parent analysis identifier |
| `platform` | str | Target platform (windows, linux, etc.) |
| `os_version` | str | Specific OS version |
| `machine_tags` | list | Required machine capabilities |
| `command` | list | Execution command arguments |
| `route` | Route | Network routing configuration |
| `browser` | str | Browser for URL analysis |

Sources: [common/cuckoo/common/task.py:142-179](), [common/cuckoo/common/strictcontainer.py:447-476]()

## Dynamic Analysis Execution

Dynamic analysis involves deploying payloads to virtual machines and monitoring execution through agents.

```mermaid
graph TB
    subgraph "VM Management"
        MachineAcquisition["Machine Acquisition"]
        VMStartup["VM Startup"]
        AgentConnection["Agent Connection"]
    end
    
    subgraph "Payload Deployment"
        PayloadCreation["Payload Creation<br/>(Payload class)"]
        StagerHelper["StagerHelper<br/>(TmStage)"]
        PayloadDelivery["extract_zip() + execute()"]
    end
    
    subgraph "Monitoring Components"
        ThreadMon["threemon.sys<br/>(Kernel Monitor)"]
        TLSCapture["TLS Session Capture"]
        NetworkCapture["Network Capture"]
        ProcessMonitoring["Process Monitoring"]
    end
    
    subgraph "Result Collection"
        EventLogs["Event Logs"]
        NetworkPCAP["network.pcap"]
        Screenshots["Screenshots"]
        DroppedFiles["Dropped Files"]
        MemoryDumps["Memory Dumps"]
    end
    
    MachineAcquisition --> VMStartup
    VMStartup --> AgentConnection
    AgentConnection --> PayloadCreation
    PayloadCreation --> StagerHelper
    StagerHelper --> PayloadDelivery
    
    PayloadDelivery --> ThreadMon
    PayloadDelivery --> TLSCapture
    PayloadDelivery --> NetworkCapture
    PayloadDelivery --> ProcessMonitoring
    
    ThreadMon --> EventLogs
    TLSCapture --> NetworkPCAP
    NetworkCapture --> NetworkPCAP
    ProcessMonitoring --> EventLogs
    VMStartup --> Screenshots
    ProcessMonitoring --> DroppedFiles
    ProcessMonitoring --> MemoryDumps
```

**Dynamic Analysis Execution Architecture**

### Agent Communication

The `Agent` class handles communication with the in-VM agent:

| Method | Purpose | Usage |
|--------|---------|-------|
| `wait_online()` | Wait for agent availability | [common/cuckoo/common/guest.py:129-163]() |
| `version_check()` | Verify agent compatibility | [common/cuckoo/common/guest.py:169-177]() |
| `extract_zip()` | Extract payload to VM | [common/cuckoo/common/guest.py:183-184]() |
| `execute()` | Run stager executable | [common/cuckoo/common/guest.py:186-192]() |
| `kill_agent()` | Terminate agent process | [common/cuckoo/common/guest.py:212-214]() |

Sources: [common/cuckoo/common/guest.py:49-215](), [common/cuckoo/common/guest.py:403-544]()

## Post-Processing and Reporting

After dynamic execution completes, the system processes collected data through event consumers, signature matching, and report generation.

```mermaid
graph TB
    subgraph "Event Processing"
        EventReader["NormalizedEventReader"]
        EventConsumers["Event Consumers<br/>• ProcessTracker<br/>• NetworkContext<br/>• TLSSessionTracker"]
        EventMap["Event Consumer Map"]
    end
    
    subgraph "Analysis Components"
        SignatureMatching["Signature Matching<br/>(SignatureTracker)"]
        TTPExtraction["TTP Extraction<br/>(TTPTracker)"]
        FamilyDetection["Family Detection<br/>(FamilyTracker)"]
        TagAssignment["Tag Assignment<br/>(TagTracker)"]
    end
    
    subgraph "Report Generation"
        PostContainer["Post Container"]
        JSONReport["report.json"]
        TLSSecrets["tlsmaster.txt"]
        DatabaseUpdate["Database Updates"]
    end
    
    EventReader --> EventMap
    EventMap --> EventConsumers
    EventConsumers --> SignatureMatching
    EventConsumers --> TTPExtraction
    EventConsumers --> FamilyDetection
    EventConsumers --> TagAssignment
    
    SignatureMatching --> PostContainer
    TTPExtraction --> PostContainer
    FamilyDetection --> PostContainer
    TagAssignment --> PostContainer
    PostContainer --> JSONReport
    PostContainer --> TLSSecrets
    PostContainer --> DatabaseUpdate
```

**Post-Processing and Reporting Pipeline**

### Post-Processing Context

The `TaskContext` provides the environment for post-processing:

```python
# Key components in TaskContext
{
    "task": Task,                    # Task being processed
    "machine": Machine,              # Machine used for execution
    "process_tracker": ProcessTracker,  # Process hierarchy tracking
    "network": NetworkContext,      # Network activity tracking
    "signature_tracker": SignatureTracker,  # Signature matching
    "ttp_tracker": TTPTracker,      # MITRE ATT&CK mapping
    "family_tracker": FamilyTracker,  # Malware family detection
    "tag_tracker": TagTracker       # Tag assignment
}
```

### Report Structure

The final `Post` report contains:

| Field | Description | Source |
|-------|-------------|---------|
| `task_id` | Task identifier | Task metadata |
| `score` | Threat score (0-10) | Signature aggregation |
| `signatures` | Matched signatures | SignatureTracker |
| `ttps` | MITRE ATT&CK techniques | TTPTracker |
| `tags` | Analysis tags | TagTracker |
| `families` | Detected malware families | FamilyTracker |

Sources: [processing/cuckoo/processing/worker.py:127-140](), [processing/cuckoo/processing/reporting/disk.py:73-101](), [common/cuckoo/common/strictcontainer.py:548-557]()

## Error Handling and Recovery

The analysis pipeline includes comprehensive error handling at each stage, with different recovery strategies based on the type of failure.

```mermaid
graph TD
    subgraph "Error Types"
        ProcessingError["Processing Errors<br/>(Non-fatal)"]
        FatalError["Fatal Errors<br/>(Analysis termination)"]
        TaskError["Task Errors<br/>(Task-specific)"]
    end
    
    subgraph "Error Tracking"
        ErrorTracker["ErrorTracker"]
        ErrorContainer["Errors Container"]
        ErrorFiles["Error JSON Files<br/>• processing_errors.json<br/>• run_errors.json"]
    end
    
    subgraph "Recovery Actions"
        StateRollback["State Rollback"]
        TaskRetry["Task Retry"]
        AnalysisTermination["Analysis Termination"]
        ErrorReporting["Error Reporting"]
    end
    
    ProcessingError --> ErrorTracker
    FatalError --> ErrorTracker
    TaskError --> ErrorTracker
    ErrorTracker --> ErrorContainer
    ErrorContainer --> ErrorFiles
    
    ProcessingError --> StateRollback
    TaskError --> TaskRetry
    FatalError --> AnalysisTermination
    ErrorTracker --> ErrorReporting
```

**Error Handling Architecture**

### Error Categories

| Error Type | Scope | Recovery Strategy | Location |
|------------|-------|------------------|----------|
| Processing Errors | Analysis-wide | Continue with warnings | [core/cuckoo/control.py:278-308]() |
| Fatal Errors | Analysis-wide | Terminate analysis | [core/cuckoo/control.py:278-308]() |
| Task Run Errors | Task-specific | Fail task only | [core/cuckoo/control.py:321-332]() |
| Resource Errors | Task creation | Skip affected tasks | [common/cuckoo/common/task.py:154-156]() |

Sources: [core/cuckoo/control.py:278-332](), [processing/cuckoo/processing/worker.py:64-78](), [common/cuckoo/common/errors.py]()

---

# Page: State Management and Workflow

# State Management and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/analyses.py](common/cuckoo/common/analyses.py)
- [common/cuckoo/common/guest.py](common/cuckoo/common/guest.py)
- [common/cuckoo/common/ipc.py](common/cuckoo/common/ipc.py)
- [common/cuckoo/common/strictcontainer.py](common/cuckoo/common/strictcontainer.py)
- [common/cuckoo/common/task.py](common/cuckoo/common/task.py)
- [common/cuckoo/common/taskflow.py](common/cuckoo/common/taskflow.py)
- [core/cuckoo/control.py](core/cuckoo/control.py)

</details>



This document covers the state management system and workflow orchestration in Cuckoo3. It explains how analyses and tasks progress through various states, how state transitions are managed, and the architecture of the state controller that coordinates the entire analysis pipeline.

For information about the processing pipeline stages themselves, see [Processing Pipeline](#2.3). For details on task execution and VM management, see [Dynamic Analysis](#6.3).

## Overview

Cuckoo3's state management system coordinates the analysis workflow from submission to completion through a series of well-defined states and transitions. The system consists of two primary state machines: one for analyses and one for tasks, orchestrated by the `StateController` that handles state transitions, error propagation, and workflow coordination.

The workflow progresses through distinct phases:
- **Identification**: Determining file type and analysis targets
- **Pre-processing**: Preparing for execution and creating tasks  
- **Task execution**: Running analysis in VMs
- **Post-processing**: Generating reports and signatures

Sources: [core/cuckoo/control.py:1-646](), [common/cuckoo/common/analyses.py:1-630]()

## Analysis State Machine

### Analysis States

```mermaid
stateDiagram-v2
    [*] --> UNTRACKED
    UNTRACKED --> PENDING_IDENTIFICATION: "track_untracked()"
    PENDING_IDENTIFICATION --> WAITING_MANUAL: "manual analysis"
    PENDING_IDENTIFICATION --> PENDING_PRE: "handle_identification_done()"
    PENDING_IDENTIFICATION --> NO_SELECTED: "no target selected"
    PENDING_IDENTIFICATION --> FATAL_ERROR: "identification failed"
    
    WAITING_MANUAL --> PENDING_PRE: "handle_manual_done()"
    PENDING_PRE --> TASKS_PENDING: "handle_pre_done()"
    PENDING_PRE --> FATAL_ERROR: "pre-processing failed"
    
    TASKS_PENDING --> FINISHED: "all tasks completed"
    TASKS_PENDING --> FATAL_ERROR: "task creation failed"
    
    NO_SELECTED --> [*]
    FATAL_ERROR --> [*]
    FINISHED --> [*]
```

The analysis state machine is defined in the `States` class with corresponding human-readable versions in `HumanStates`. Each state represents a specific phase in the analysis lifecycle:

| State | Description | Next States |
|-------|-------------|-------------|
| `UNTRACKED` | Analysis exists but not yet tracked in database | `PENDING_IDENTIFICATION` |
| `PENDING_IDENTIFICATION` | Waiting for file identification and target selection | `WAITING_MANUAL`, `PENDING_PRE`, `NO_SELECTED`, `FATAL_ERROR` |
| `WAITING_MANUAL` | Manual intervention required for analysis settings | `PENDING_PRE` |
| `PENDING_PRE` | Running pre-processing to prepare for execution | `TASKS_PENDING`, `FATAL_ERROR` |
| `TASKS_PENDING` | Tasks created and waiting for or running execution | `FINISHED` |
| `NO_SELECTED` | No suitable target found for analysis | Terminal |
| `FATAL_ERROR` | Unrecoverable error occurred | Terminal |
| `FINISHED` | All tasks completed successfully | Terminal |

Sources: [common/cuckoo/common/analyses.py:32-82](), [core/cuckoo/control.py:76-119]()

### State Transition Handlers

The `StateController` manages state transitions through dedicated handler functions:

```mermaid
flowchart TD
    identification_done["handle_identification_done()"] --> check_manual{"analysis.settings.manual?"}
    check_manual -->|true| set_waiting["state = WAITING_MANUAL"]
    check_manual -->|false| check_selected{"ident.selected?"}
    check_selected -->|true| set_pending_pre["state = PENDING_PRE"]
    check_selected -->|false| check_cancel{"cancel_unidentified?"}
    check_cancel -->|true| set_no_selected["state = NO_SELECTED"] 
    check_cancel -->|false| set_pending_pre
    
    pre_done["handle_pre_done()"] --> create_tasks["task.create_all()"]
    create_tasks --> set_tasks_pending["state = TASKS_PENDING"]
    
    manual_done["handle_manual_done()"] --> update_settings["update analysis.settings"]
    update_settings --> set_pending_pre
```

Each handler function performs specific operations before transitioning states:

- **`handle_identification_done()`**: Processes identification results and determines if manual intervention is needed
- **`handle_pre_done()`**: Creates tasks based on identified platforms and target information  
- **`handle_manual_done()`**: Updates analysis settings from manual input and continues workflow
- **`handle_post_done()`**: Updates task completion and checks if analysis is finished

Sources: [core/cuckoo/control.py:76-188](), [core/cuckoo/control.py:217-257]()

## Task State Machine

### Task States

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> RUNNING: "set_task_running()"
    PENDING --> PENDING: "set_task_pending()" 
    RUNNING --> RUN_COMPLETED: "handle_task_done()"
    RUNNING --> FATAL_ERROR: "set_task_failed()"
    RUN_COMPLETED --> PENDING_POST: "automatic transition"
    PENDING_POST --> REPORTED: "handle_post_done()"
    PENDING_POST --> FATAL_ERROR: "post-processing failed"
    REPORTED --> [*]
    FATAL_ERROR --> [*]
```

Tasks progress through their own state machine managed by the task scheduling system:

| State | Description | Transitions |
|-------|-------------|-------------|
| `PENDING` | Task created and waiting for execution | `RUNNING`, `FATAL_ERROR` |
| `RUNNING` | Task executing in VM | `RUN_COMPLETED`, `FATAL_ERROR` |
| `RUN_COMPLETED` | VM execution finished | `PENDING_POST` |
| `PENDING_POST` | Waiting for post-processing | `REPORTED`, `FATAL_ERROR` |
| `REPORTED` | Post-processing complete with report generated | Terminal |
| `FATAL_ERROR` | Unrecoverable task error | Terminal |

Sources: [common/cuckoo/common/task.py:37-69](), [core/cuckoo/control.py:310-357]()

## State Controller Architecture

### Controller Components

```mermaid
flowchart TD
    subgraph "StateController"
        socket_server["UnixSocketServer"] --> message_handlers["Subject Handlers"]
        message_handlers --> work_queue["Queue[_WorkTracker]"]
        work_queue --> workers["StateControllerWorker[]"]
        workers --> analysis_locker["_AnalysisLocker"]
    end
    
    subgraph "Message Types"
        tracknew["tracknew"]
        workdone["workdone"] 
        workfail["workfail"]
        taskrundone["taskrundone"]
        taskrunfailed["taskrunfailed"]
        manualsetsettings["manualsetsettings"]
    end
    
    subgraph "Work Functions"
        track_untracked["track_untracked()"]
        set_next_state["set_next_state()"]
        set_failed["set_failed()"]
        handle_task_done["handle_task_done()"]
        set_task_failed["set_task_failed()"]
        handle_manual_done["handle_manual_done()"]
    end
    
    tracknew --> track_untracked
    workdone --> set_next_state
    workfail --> set_failed
    taskrundone --> handle_task_done
    taskrunfailed --> set_task_failed
    manualsetsettings --> handle_manual_done
```

The `StateController` operates as a Unix socket server that receives state change notifications and queues work for processing by worker threads. Key components include:

- **`subject_handler`**: Maps message types to handler functions
- **`work_queue`**: Thread-safe queue of `_WorkTracker` instances
- **`StateControllerWorker`**: Worker threads that process state changes
- **`_AnalysisLocker`**: Ensures thread-safe access to analysis state

Sources: [core/cuckoo/control.py:499-646](), [core/cuckoo/control.py:434-464]()

### Work Tracking and Concurrency

```mermaid
flowchart LR
    subgraph "_WorkTracker Lifecycle"
        create["_WorkTracker created"] --> queue_work["Queued in work_queue"]
        queue_work --> worker_pickup["Worker picks up work"]
        worker_pickup --> acquire_lock["Acquire analysis lock"]
        acquire_lock --> init_tracker["tracker.init()"]
        init_tracker --> load_analysis["Load Analysis/Task objects"]
        load_analysis --> run_work["Execute handler function"]
        run_work --> write_changes["Write changes to disk/DB"]
        write_changes --> release_lock["Release analysis lock"]
    end
```

The `_WorkTracker` class coordinates work execution with proper locking and error handling:

- **Analysis Locking**: Prevents concurrent modifications to the same analysis
- **Error Tracking**: Collects and propagates errors to analysis/task objects
- **State Persistence**: Ensures changes are written to disk and database
- **Logger Management**: Provides analysis or task-specific logging

Sources: [core/cuckoo/control.py:359-432](), [core/cuckoo/control.py:466-497]()

## Workflow Orchestration

### Processing Handler Integration

```mermaid
sequenceDiagram
    participant SC as "StateController"
    participant PH as "ProcessingHandler" 
    participant WQ as "WorkQueue"
    participant DB as "Database"
    participant FS as "FileSystem"
    
    SC->>+PH: identify(analysis_id)
    PH-->>SC: workdone(worktype="identification")
    SC->>+WQ: queue_call(set_next_state)
    WQ->>FS: Read identification.json
    WQ->>DB: Update analysis state
    WQ->>+PH: pre_analysis(analysis_id)
    
    PH-->>SC: workdone(worktype="pre")
    SC->>+WQ: queue_call(set_next_state)  
    WQ->>FS: Read pre.json
    WQ->>DB: Create tasks
    WQ->>SC: Queue tasks for execution
```

The state controller integrates with the processing system through the `ProcessingHandler`, which executes the actual analysis stages and reports completion back to the state controller.

Sources: [core/cuckoo/control.py:525-587](), [core/cuckoo/control.py:118]()

### Error Handling and Recovery

```mermaid
flowchart TD
    error_occurred["Error in Processing"] --> error_tracking["ErrorTracker.add_error()"]
    error_tracking --> merge_errors["merge_processing_errors()"]
    merge_errors --> check_fatal{"Fatal Error?"}
    check_fatal -->|Yes| set_fatal["state = FATAL_ERROR"]
    check_fatal -->|No| continue_processing["Continue with warnings"]
    
    set_fatal --> write_state["Write state to analysis.json"]
    write_state --> update_db["Update database state"]
```

The system includes comprehensive error handling:

- **`ErrorTracker`**: Collects errors during processing
- **Error Merging**: Combines processing errors into analysis/task objects
- **Fatal vs Non-Fatal**: Distinguishes between recoverable warnings and fatal errors
- **Error Persistence**: Stores errors in analysis files for debugging

Sources: [core/cuckoo/control.py:278-308](), [common/cuckoo/common/analyses.py:366-381]()

## Data Structures and Persistence

### StrictContainer System

The state management system uses `StrictContainer` objects for type-safe data handling:

```mermaid
classDiagram
    class StrictContainer {
        +FIELDS: dict
        +ALLOW_EMPTY: tuple
        +was_updated: bool
        +updated_fields: set
        +set_updated(fields)
        +to_file_safe(path)
    }
    
    class Analysis {
        +id: str
        +state: str  
        +settings: Settings
        +tasks: list
        +update_task(task_id, **kwargs)
        +update_from_report(post)
    }
    
    class Task {
        +id: str
        +state: str
        +analysis_id: str
        +platform: str
        +score: int
    }
    
    StrictContainer <|-- Analysis
    StrictContainer <|-- Task
```

These containers provide:
- **Type Validation**: Ensures data integrity through field type checking
- **Change Tracking**: Tracks which fields have been modified
- **Atomic Writes**: Safe file writing with `to_file_safe()`
- **Database Sync**: Automatic synchronization with database on state changes

Sources: [common/cuckoo/common/strictcontainer.py:58-293](), [common/cuckoo/common/analyses.py:528-551]()

### State Persistence Pattern

```mermaid
flowchart LR
    modify_state["Modify Analysis/Task"] --> set_updated["set_updated(fields)"]
    set_updated --> write_changes["write_changes()"]
    write_changes --> json_dump["to_file_safe(analysis.json)"]
    json_dump --> db_update["update_db_row(**fields)"]
    db_update --> clear_updated["clear_updated()"]
```

State changes follow a consistent persistence pattern ensuring data consistency between the filesystem JSON files and the database.

Sources: [common/cuckoo/common/analyses.py:528-551](), [common/cuckoo/common/task.py:260-272]()

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [processing/cuckoo/processing/abtracts.py](processing/cuckoo/processing/abtracts.py)
- [processing/cuckoo/processing/cfgextr/__init__.py](processing/cuckoo/processing/cfgextr/__init__.py)
- [processing/cuckoo/processing/cfgextr/cfgextr.py](processing/cuckoo/processing/cfgextr/cfgextr.py)
- [processing/cuckoo/processing/cfgextr/emotet.py](processing/cuckoo/processing/cfgextr/emotet.py)
- [processing/cuckoo/processing/data/conftemplates/identification.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/identification.yaml.jinja2)
- [processing/cuckoo/processing/identification/ignore.py](processing/cuckoo/processing/identification/ignore.py)
- [processing/cuckoo/processing/identification/selection.py](processing/cuckoo/processing/identification/selection.py)
- [processing/cuckoo/processing/post/cfgextr.py](processing/cuckoo/processing/post/cfgextr.py)
- [processing/cuckoo/processing/pre/launchargs.py](processing/cuckoo/processing/pre/launchargs.py)
- [processing/cuckoo/processing/pre/prepare.py](processing/cuckoo/processing/pre/prepare.py)
- [processing/cuckoo/processing/pre/yara.py](processing/cuckoo/processing/pre/yara.py)
- [processing/cuckoo/processing/signatures/pattern.py](processing/cuckoo/processing/signatures/pattern.py)
- [processing/cuckoo/processing/static/office.py](processing/cuckoo/processing/static/office.py)
- [processing/cuckoo/processing/static/pe.py](processing/cuckoo/processing/static/pe.py)

</details>



Static analysis in Cuckoo3 encompasses file identification, format-specific analysis, signature matching, and configuration extraction performed without executing the target file. This stage provides critical insights into file structure, embedded content, and potential malicious indicators before dynamic execution begins.

For information about the overall analysis workflow and state management, see [State Management and Workflow](#6.1). For details about dynamic execution and behavioral monitoring, see [Dynamic Analysis](#6.3).

## File Identification and Selection

The static analysis pipeline begins with file identification using the `sflock` library to determine file types, extract archives, and select appropriate targets for analysis.

### Identification Process

```mermaid
graph TD
    SubmittedFile["Submitted File"] --> Identify["Identify Processor"]
    Identify --> SflockUnpack["sflock.unpack()"]
    SflockUnpack --> FileTree["File Tree Structure"]
    FileTree --> SelectFile["SelectFile Processor"]
    SelectFile --> TargetSelection["Target Selection Logic"]
    TargetSelection --> FileSafelist["FileSafelist Processor"]
    FileSafelist --> HashCheck["Hash Safelist Check"]
    HashCheck --> FinalTarget["Selected Target"]
    
    FileTree --> FileMap["File Map Generation"]
    FileTree --> TreeJSON["filetree.json"]
    
    TargetSelection --> ExtensionPriority["Extension Priority Logic"]
    TargetSelection --> ContainerHandling["Container File Handling"]
```

Sources: [processing/cuckoo/processing/identification/selection.py:60-265]()

The `Identify` processor [processing/cuckoo/processing/identification/selection.py:60-114]() unpacks the submitted file using `sflock.unpack()` and creates a hierarchical representation of all contained files. The `SelectFile` processor [processing/cuckoo/processing/identification/selection.py:135-265]() then applies selection logic based on extension priority and file characteristics.

### Target Selection Logic

| Selection Criteria | Implementation | Priority |
|-------------------|----------------|----------|
| Submitted file marked as selected | `unpackedfile.selected` check | Highest |
| Extension priority matching | `ext_priority` configuration | High |
| First selected by sflock | Default fallback | Medium |
| Submitted file (if nothing selected) | Fallback for manual analysis | Lowest |

The selection process considers extension priorities defined in configuration [processing/cuckoo/processing/data/conftemplates/identification.yaml.jinja2:23-26]() and applies machine tags based on file dependencies [processing/cuckoo/processing/identification/selection.py:157-172]().

Sources: [processing/cuckoo/processing/identification/selection.py:174-196](), [processing/cuckoo/processing/identification/ignore.py:23-62]()

## PE Analysis

The PE analysis module provides comprehensive static analysis of Portable Executable files, extracting structural information, certificates, and metadata.

### PE Analysis Components

```mermaid
graph TB
    PEFile["PEFile Class"] --> Certificates["Certificate Analysis"]
    PEFile --> ImportSymbols["Import Symbol Extraction"]
    PEFile --> ExportSymbols["Export Symbol Extraction"]
    PEFile --> Sections["Section Analysis"]
    PEFile --> Resources["Resource Extraction"]
    PEFile --> VersionInfo["Version Information"]
    PEFile --> PEIDSigs["PEiD Signature Matching"]
    PEFile --> ImpHash["Import Hash Calculation"]
    PEFile --> Metadata["PE Metadata Extraction"]
    
    Certificates --> X509Cert["_PEx509Cert Class"]
    X509Cert --> CertFingerprints["Certificate Fingerprints"]
    X509Cert --> CertExtensions["X.509 Extensions"]
    
    Sections --> SectionEntropy["Entropy Calculation"]
    Resources --> ResourceType["Resource Type Detection"]
    Resources --> FileTypeDetection["Embedded File Detection"]
```

Sources: [processing/cuckoo/processing/static/pe.py:203-454]()

### Certificate Analysis

The PE analysis extracts and validates digital certificates embedded in PE files. The `_PEx509Cert` class [processing/cuckoo/processing/static/pe.py:28-201]() provides detailed certificate information:

- **Fingerprints**: MD5, SHA1, SHA256, SHA512 hashes [processing/cuckoo/processing/static/pe.py:36-49]()
- **Subject/Issuer**: Distinguished name components [processing/cuckoo/processing/static/pe.py:56-67]()
- **Extensions**: X.509 certificate extensions with specialized handlers [processing/cuckoo/processing/static/pe.py:164-188]()

The certificate extraction process [processing/cuckoo/processing/static/pe.py:230-247]() reads the security directory entry and parses PKCS#7 certificate data using the `cryptography` library.

### Import/Export Analysis

PE import and export analysis extracts API dependencies and exposed functions:

```mermaid
graph LR
    ImportAnalysis["Import Analysis"] --> ImportTable["DIRECTORY_ENTRY_IMPORT"]
    ImportTable --> DLLEntries["DLL Import Entries"]
    DLLEntries --> SymbolNames["Symbol Names & Addresses"]
    
    ExportAnalysis["Export Analysis"] --> ExportTable["DIRECTORY_ENTRY_EXPORT"]
    ExportTable --> ExportSymbols["Export Symbol List"]
    ExportSymbols --> OrdinalMapping["Ordinal to Name Mapping"]
```

Sources: [processing/cuckoo/processing/static/pe.py:248-294]()

### PEiD Signature Matching

The PE analyzer includes PEiD signature matching capability [processing/cuckoo/processing/static/pe.py:435-441]() using the `peutils` library. Signatures are loaded from `userdb.txt` in the signatures directory [processing/cuckoo/processing/static/pe.py:422-433]().

Sources: [processing/cuckoo/processing/static/pe.py:421-441]()

## Office Document Analysis

Office document static analysis handles Microsoft Office files and extracts embedded macros and content.

### Office Analysis Components

```mermaid
graph TD
    OfficeDocument["OfficeDocument Class"] --> MacroExtraction["Macro Extraction"]
    OfficeDocument --> EPSExtraction["EPS Content Extraction"]
    
    MacroExtraction --> OLETools["oletools.olevba.VBA_Parser"]
    OLETools --> VBACode["VBA Code Extraction"]
    VBACode --> Deobfuscation["Code Deobfuscation"]
    
    EPSExtraction --> ZipParsing["ZIP Archive Parsing"]
    ZipParsing --> EPSComments["EPS Comment Extraction"]
    
    Deobfuscation --> RegexPatterns["Regex-based String Concatenation"]
```

Sources: [processing/cuckoo/processing/static/office.py:56-104]()

The `OfficeDocument` class [processing/cuckoo/processing/static/office.py:56-104]() provides:

- **Macro Extraction**: Uses `oletools.olevba` to extract VBA macros [processing/cuckoo/processing/static/office.py:80-101]()
- **Code Deobfuscation**: Applies regex-based deobfuscation to VBA code [processing/cuckoo/processing/static/office.py:32-54]()
- **EPS Analysis**: Extracts comments from embedded Encapsulated PostScript files [processing/cuckoo/processing/static/office.py:60-78]()

Sources: [processing/cuckoo/processing/static/office.py:1-104]()

## YARA Rule Matching

Static YARA rule matching applies signature-based detection to submitted files before dynamic execution.

### YARA Analysis Workflow

```mermaid
graph LR
    StaticYaraRules["StaticYaraRules Processor"] --> RuleLoading["Rule Loading Phase"]
    RuleLoading --> YaraFiles["YaraFile Objects"]
    YaraFiles --> Compilation["Rule Compilation"]
    
    TargetFile["Target File"] --> FileSize["File Size Check"]
    FileSize --> MemoryMatch["In-Memory Matching"]
    FileSize --> FileMatch["File-based Matching"]
    
    MemoryMatch --> MatchResults["Match Results"]
    FileMatch --> MatchResults
    MatchResults --> SignatureTrigger["Signature Triggering"]
```

Sources: [processing/cuckoo/processing/pre/yara.py:16-81]()

The `StaticYaraRules` processor [processing/cuckoo/processing/pre/yara.py:16-81]() loads YARA rules from the static signatures directory and applies them to target files. Rules are processed differently based on file size - files under 10MB are loaded into memory for matching, while larger files use file-based matching [processing/cuckoo/processing/pre/yara.py:60-70]().

Sources: [processing/cuckoo/processing/pre/yara.py:1-81]()

## Configuration Extraction

Configuration extraction analyzes memory dumps to identify and extract malware configuration data using family-specific extractors.

### Configuration Extraction Architecture

```mermaid
graph TB
    ProcMemCfgExtract["ProcMemCfgExtract Processor"] --> MemDumpEnum["Memory Dump Enumeration"]
    MemDumpEnum --> ConfigMemdump["ConfigMemdump Objects"]
    ConfigMemdump --> ExtractorPlugins["Extractor Plugins"]
    
    ExtractorPlugins --> EmotetExtractor["Emotet Extractor"]
    ExtractorPlugins --> OtherExtractors["Other Family Extractors"]
    
    EmotetExtractor --> YaraMatching["YARA Pattern Matching"]
    YaraMatching --> RSAKeyExtraction["RSA Key Extraction"]
    YaraMatching --> C2Extraction["C2 Server Extraction"]
    
    ConfigMemdump --> MemoryParsing["Memory Address Parsing"]
    MemoryParsing --> DataStructures["Malware Data Structures"]
    
    DataStructures --> ExtractedConfig["ExtractedConfig Objects"]
    ExtractedConfig --> ConfigTracker["ExtractedConfigTracker"]
```

Sources: [processing/cuckoo/processing/post/cfgextr.py:21-97](), [processing/cuckoo/processing/cfgextr/emotet.py:12-113]()

### Configuration Extractor Framework

The configuration extraction framework [processing/cuckoo/processing/cfgextr/cfgextr.py:1-195]() provides:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `ConfigMemdump` | Memory dump file parsing | Base address, PID extraction |
| `ExtractedConfig` | Configuration data container | C2 servers, keys, metadata |
| `ConfigExtractor` | Abstract extractor base | Family-specific implementations |
| `ExtractedConfigTracker` | Multi-family config tracking | Configuration merging |

### Emotet Configuration Extraction

The Emotet extractor [processing/cuckoo/processing/cfgextr/emotet.py:12-113]() demonstrates family-specific configuration extraction:

- **YARA Pattern Matching**: Identifies Emotet memory structures [processing/cuckoo/processing/cfgextr/emotet.py:14-45]()
- **RSA Key Extraction**: Extracts public keys using the `roach` library [processing/cuckoo/processing/cfgextr/emotet.py:68-83]()
- **C2 Server Enumeration**: Parses IP addresses and ports from memory [processing/cuckoo/processing/cfgextr/emotet.py:86-112]()

Sources: [processing/cuckoo/processing/cfgextr/cfgextr.py:1-195](), [processing/cuckoo/processing/cfgextr/emotet.py:1-113]()

## Integration with Analysis Pipeline

Static analysis integrates with the broader analysis pipeline through the processing framework and feeds information to subsequent stages.

### Static Analysis Integration Points

```mermaid
graph TB
    SubmissionPhase["File Submission"] --> IdentificationStage["Identification Stage"]
    IdentificationStage --> PreProcessing["Pre-processing Stage"]
    PreProcessing --> StaticAnalysis["Static Analysis"]
    StaticAnalysis --> DynamicPrep["Dynamic Analysis Preparation"]
    
    StaticAnalysis --> PEAnalysis["PE Analysis"]
    StaticAnalysis --> OfficeAnalysis["Office Analysis"]
    StaticAnalysis --> YaraMatching["YARA Matching"]
    
    PEAnalysis --> TargetInfo["Target Information"]
    OfficeAnalysis --> MacroData["Macro Data"]
    YaraMatching --> SignatureMatches["Signature Matches"]
    
    TargetInfo --> LaunchArgs["Launch Arguments"]
    MacroData --> BehaviorHints["Behavior Hints"]
    SignatureMatches --> ThreatClassification["Threat Classification"]
    
    LaunchArgs --> TaskCreation["Task Creation"]
    BehaviorHints --> TaskCreation
    ThreatClassification --> TaskCreation
```

Sources: [processing/cuckoo/processing/pre/prepare.py:121-227](), [processing/cuckoo/processing/pre/launchargs.py:9-121]()

The static analysis results influence:

- **Target Selection**: Determines which file to execute dynamically
- **Launch Arguments**: PE analysis affects execution parameters [processing/cuckoo/processing/pre/launchargs.py:74-107]()
- **Machine Tags**: File dependencies map to analysis machine requirements
- **Signature Context**: Static matches provide context for dynamic behavior correlation

Sources: [processing/cuckoo/processing/identification/selection.py:1-265](), [processing/cuckoo/processing/pre/prepare.py:1-227](), [processing/cuckoo/processing/pre/launchargs.py:1-121](), [processing/cuckoo/processing/pre/yara.py:1-81]()

---

# Page: Dynamic Analysis

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [machineries/cuckoo/machineries/abstracts.py](machineries/cuckoo/machineries/abstracts.py)
- [machineries/cuckoo/machineries/config.py](machineries/cuckoo/machineries/config.py)
- [machineries/cuckoo/machineries/configtools.py](machineries/cuckoo/machineries/configtools.py)
- [machineries/cuckoo/machineries/data/conftemplates/kvm.yaml.jinja2](machineries/cuckoo/machineries/data/conftemplates/kvm.yaml.jinja2)
- [machineries/cuckoo/machineries/data/conftemplates/proxmox.yaml.jinja2](machineries/cuckoo/machineries/data/conftemplates/proxmox.yaml.jinja2)
- [machineries/cuckoo/machineries/data/conftemplates/qemu.yaml.jinja2](machineries/cuckoo/machineries/data/conftemplates/qemu.yaml.jinja2)
- [machineries/cuckoo/machineries/errors.py](machineries/cuckoo/machineries/errors.py)
- [machineries/cuckoo/machineries/modules/libvirt.py](machineries/cuckoo/machineries/modules/libvirt.py)
- [machineries/cuckoo/machineries/modules/proxmox.py](machineries/cuckoo/machineries/modules/proxmox.py)
- [machineries/cuckoo/machineries/modules/qemu.py](machineries/cuckoo/machineries/modules/qemu.py)
- [node/cuckoo/node/control.py](node/cuckoo/node/control.py)
- [node/cuckoo/node/machinery.py](node/cuckoo/node/machinery.py)
- [node/cuckoo/node/main.py](node/cuckoo/node/main.py)
- [node/cuckoo/node/node.py](node/cuckoo/node/node.py)
- [node/cuckoo/node/resultserver.py](node/cuckoo/node/resultserver.py)
- [node/cuckoo/node/startup.py](node/cuckoo/node/startup.py)
- [node/cuckoo/node/taskflow.py](node/cuckoo/node/taskflow.py)
- [node/cuckoo/node/taskrunner.py](node/cuckoo/node/taskrunner.py)
- [node/cuckoo/node/webapi.py](node/cuckoo/node/webapi.py)

</details>



Dynamic analysis in Cuckoo3 involves the execution of samples in isolated virtual machines to observe their runtime behavior. This phase follows static analysis and occurs within controlled sandbox environments where samples are executed while their activities are monitored and recorded.

For information about the overall analysis workflow and state management, see [State Management and Workflow](#6.1). For details about signature matching and report generation that occurs after dynamic analysis, see [Processing and Reporting](#6.4).

## Architecture Overview

Dynamic analysis in Cuckoo3 is built around several key components that work together to execute samples safely and collect behavioral data:

### Dynamic Analysis Architecture

```mermaid
graph TB
    subgraph "Task Execution Layer"
        TaskRunner["TaskRunner<br/>Unix Socket Server"]
        FlowRunner["_FlowRunner<br/>Thread-based execution"]
        StandardTask["StandardTask<br/>Task flow implementation"]
    end
    
    subgraph "Machinery Layer"
        MachineryManager["MachineryManager<br/>VM lifecycle coordination"]
        ProxmoxMachinery["Proxmox<br/>Proxmox VE support"]
        QEMUMachinery["QEMU<br/>Direct QEMU control"]
        LibvirtMachinery["Libvirt/KVM<br/>Libvirt abstraction"]
    end
    
    subgraph "VM Infrastructure"
        VirtualMachines["Virtual Machines<br/>Isolated execution environments"]
        GuestAgent["Guest Agent<br/>In-VM communication"]
        NetworkCapture["TCPDump<br/>Network monitoring"]
    end
    
    subgraph "Result Collection"
        ResultServer["ResultServer<br/>Async result collection"]
        FileUpload["FileUpload<br/>Dropped files handler"]
        ScreenshotUpload["ScreenshotUpload<br/>Screenshot handler"]
    end
    
    TaskRunner --> FlowRunner
    FlowRunner --> StandardTask
    StandardTask --> MachineryManager
    MachineryManager --> ProxmoxMachinery
    MachineryManager --> QEMUMachinery
    MachineryManager --> LibvirtMachinery
    
    ProxmoxMachinery --> VirtualMachines
    QEMUMachinery --> VirtualMachines
    LibvirtMachinery --> VirtualMachines
    
    VirtualMachines --> GuestAgent
    VirtualMachines --> NetworkCapture
    GuestAgent --> ResultServer
    
    ResultServer --> FileUpload
    ResultServer --> ScreenshotUpload
```

Sources: [node/cuckoo/node/taskrunner.py:1-436](), [node/cuckoo/node/taskflow.py:1-60](), [node/cuckoo/node/machinery.py:1-796](), [node/cuckoo/node/resultserver.py:1-607](), [machineries/cuckoo/machineries/abstracts.py:1-165]()

## Machinery Management

The machinery system provides an abstraction layer for managing virtual machines across different hypervisor platforms. Each machinery implementation handles the specifics of starting, stopping, and monitoring VMs.

### Supported Hypervisors

| Machinery | Class | Configuration | Description |
|-----------|-------|---------------|-------------|
| Proxmox VE | `Proxmox` | `proxmox.yaml` | Enterprise virtualization platform |
| QEMU | `QEMU` | `qemu.yaml` | Direct QEMU process management |
| KVM/Libvirt | `KVM` | `kvm.yaml` | Libvirt abstraction layer |

### Virtual Machine Lifecycle

```mermaid
stateDiagram-v2
    [*] --> POWEROFF
    POWEROFF --> STARTING: restore_start()
    STARTING --> RUNNING: snapshot_restored
    STARTING --> PAUSED: handle_paused()
    PAUSED --> RUNNING: continue_execution
    RUNNING --> STOPPING: stop()/acpi_stop()
    STOPPING --> POWEROFF: shutdown_complete
    RUNNING --> ERROR: machinery_error
    ERROR --> [*]
    POWEROFF --> [*]
```

Sources: [machineries/cuckoo/machineries/abstracts.py:72-92](), [node/cuckoo/node/machinery.py:49-177]()

### Machinery Operations

The `MachineryManager` coordinates VM operations through worker threads that execute machine actions:

- **Restore Start**: [node/cuckoo/node/machinery.py:84-104]() - Restores VM to snapshot and starts execution
- **Stop**: [node/cuckoo/node/machinery.py:49-61]() - Gracefully shuts down VM
- **ACPI Stop**: [node/cuckoo/node/machinery.py:64-81]() - Sends ACPI shutdown signal with fallback
- **State Monitoring**: [node/cuckoo/node/machinery.py:162-164]() - Retrieves current VM state

Each operation returns an `_ExecutedMachineWork` object containing the expected state, timeout, and optional fallback functions for error handling.

Sources: [node/cuckoo/node/machinery.py:35-47](), [node/cuckoo/node/machinery.py:565-796]()

## Task Execution Flow

Dynamic analysis execution follows a structured flow managed by the `TaskRunner` and implemented through task flows.

### Task Execution Pipeline

```mermaid
sequenceDiagram
    participant TC as TaskRunner
    participant FR as _FlowRunner
    participant ST as StandardTask
    participant MM as MachineryManager
    participant VM as VirtualMachine
    participant GA as GuestAgent
    participant RS as ResultServer
    
    TC->>FR: start_new_taskflow()
    FR->>RS: add_ip_mapping()
    FR->>ST: initialize()
    FR->>MM: restore_start()
    MM->>VM: restore_snapshot()
    VM->>MM: state_running
    FR->>GA: wait_online()
    GA->>FR: agent_ready
    FR->>ST: machine_online()
    ST->>GA: deliver_payload()
    FR->>FR: run_until_timeout()
    FR->>MM: stop()
    MM->>VM: shutdown()
    FR->>RS: remove_ip_mapping()
```

Sources: [node/cuckoo/node/taskrunner.py:168-264](), [node/cuckoo/node/taskflow.py:9-60]()

### StandardTask Implementation

The `StandardTask` class implements the core dynamic analysis flow:

```python
class StandardTask(TaskFlow):
    name = "standard"
    
    def start_machine(self):
        # Restore VM to clean snapshot state
    
    def machine_online(self):
        # Deploy and execute analysis payload
    
    def stop_machine(self):
        # Clean shutdown of VM
```

The flow involves three main phases:

1. **Machine Preparation**: [node/cuckoo/node/taskflow.py:12-18]() - Restores VM to clean state
2. **Payload Delivery**: [node/cuckoo/node/taskflow.py:28-56]() - Deploys monitoring components
3. **Machine Cleanup**: [node/cuckoo/node/taskflow.py:20-26]() - Stops VM after analysis

Sources: [node/cuckoo/node/taskflow.py:9-60]()

## Result Collection

The `ResultServer` operates as an asynchronous server that collects behavioral data from VMs during execution.

### Result Collection Architecture

```mermaid
graph TB
    subgraph "Guest VM"
        Monitor["Monitor<br/>Behavior tracking"]
        Agent["Agent<br/>Communication hub"]
    end
    
    subgraph "ResultServer Process"
        AsyncRS["_AsyncResultServer<br/>Event loop coordination"]
        ProtocolHandlers["Protocol Handlers"]
        FileHandler["FileUpload<br/>Dropped files"]
        ScreenHandler["ScreenshotUpload<br/>Screenshots"]
    end
    
    subgraph "Storage"
        TaskFiles["Task Files<br/>logs/, files/, memory/"]
        Screenshots["Screenshots<br/>timestamped captures"]
    end
    
    Monitor --> Agent
    Agent --> AsyncRS
    AsyncRS --> ProtocolHandlers
    ProtocolHandlers --> FileHandler
    ProtocolHandlers --> ScreenHandler
    
    FileHandler --> TaskFiles
    ScreenHandler --> Screenshots
```

Sources: [node/cuckoo/node/resultserver.py:330-470](), [node/cuckoo/node/resultserver.py:185-287]()

### Supported Upload Protocols

The result server supports multiple upload protocols for different data types:

| Protocol | Handler Class | Purpose | Storage Location |
|----------|---------------|---------|------------------|
| `FILE` | `FileUpload` | Dropped files and logs | `logs/`, `files/`, `memory/` |
| `SCREENSHOT` | `ScreenshotUpload` | Runtime screenshots | Task directory |

Each protocol handler validates uploads and enforces size limits:

- **File uploads**: 128MB limit with path validation [node/cuckoo/node/resultserver.py:185-227]()
- **Screenshots**: 4MB limit with JPEG header validation [node/cuckoo/node/resultserver.py:229-286]()

Sources: [node/cuckoo/node/resultserver.py:331](), [node/cuckoo/node/resultserver.py:100-114]()

## Network Monitoring

Network traffic capture is integrated into the machinery layer and operates during VM execution.

### Network Capture Integration

```mermaid
graph LR
    subgraph "Machinery"
        Machine["Machine<br/>VM instance"]
        TCPDump["TCPDump<br/>Network capture"]
    end
    
    subgraph "Network Infrastructure"
        Interface["Network Interface<br/>Bridge/vSwitch"]
        Traffic["Network Traffic<br/>VM communications"]
    end
    
    subgraph "Storage"
        PCAP["PCAP File<br/>TaskPaths.pcap()"]
    end
    
    Machine --> Interface
    Interface --> Traffic
    TCPDump --> Interface
    TCPDump --> PCAP
```

Network capture is managed through the machinery abstraction:

- **Start Capture**: [machineries/cuckoo/machineries/abstracts.py:93-119]() - Initializes tcpdump on machine interface
- **Filter Configuration**: Excludes result server and agent traffic [node/cuckoo/node/machinery.py:135-144]()
- **Stop Capture**: [machineries/cuckoo/machineries/abstracts.py:121-130]() - Terminates capture and saves PCAP

Sources: [machineries/cuckoo/machineries/abstracts.py:93-130](), [node/cuckoo/node/machinery.py:130-149]()

## Error Handling and State Management

Dynamic analysis includes robust error handling and state tracking throughout the execution pipeline.

### Error Categories

| Error Type | Source | Handler | Recovery Action |
|------------|--------|---------|-----------------|
| `MachineryError` | VM operations | `MachineryWorker` | Disable machine |
| `TaskFlowError` | Task execution | `_FlowRunner` | Mark task failed |
| `NetworkCaptureError` | Traffic monitoring | Machinery | Log error, continue |
| `AgentTimeout` | Guest communication | Task flow | Fail task |

### State Monitoring

The `MachineryWorker` continuously monitors VM states and handles transitions:

```python
def _handle_state(self, work, state):
    if state == work.expected_state:
        # Normal state transition
    elif state == machines.States.ERROR:
        # Disable machine on error
    elif state == machines.States.PAUSED:
        # Handle pause state (resume VM)
    elif work.timeout_reached():
        # Execute fallback or cancel work
```

State monitoring includes timeout handling with configurable fallback actions for recovery scenarios.

Sources: [node/cuckoo/node/machinery.py:227-298](), [node/cuckoo/node/taskrunner.py:168-213]()

## Configuration and Setup

Dynamic analysis configuration is managed through machinery-specific YAML files that define VM properties and hypervisor connections.

### Machinery Configuration Schema

Each machinery type defines its configuration structure in [machineries/cuckoo/machineries/config.py:20-130]():

- **Connection settings**: DSN, credentials, timeouts
- **Machine definitions**: IP addresses, platforms, snapshots, tags
- **Network configuration**: Interfaces, MAC addresses
- **Agent settings**: Communication ports

### Machine Tags and Selection

Machines are selected for analysis based on tags that describe their capabilities:

```yaml
tags:
  - "windows"
  - "office2019"
  - "acrobat" 
  - "chrome"
```

These tags enable the system to select appropriate VMs based on sample requirements and installed software.

Sources: [machineries/cuckoo/machineries/config.py:20-130](), [machineries/cuckoo/machineries/data/conftemplates/]()

---

# Page: Processing and Reporting

# Processing and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [processing/cuckoo/processing/family.py](processing/cuckoo/processing/family.py)
- [processing/cuckoo/processing/reporting/disk.py](processing/cuckoo/processing/reporting/disk.py)
- [processing/cuckoo/processing/signatures/signature.py](processing/cuckoo/processing/signatures/signature.py)
- [processing/cuckoo/processing/worker.py](processing/cuckoo/processing/worker.py)

</details>



This document covers the post-analysis processing and reporting components of Cuckoo3, which are responsible for analyzing behavioral data collected during dynamic analysis, applying signature detection, and generating structured reports. This stage occurs after dynamic analysis execution and transforms raw behavioral data into actionable intelligence.

For information about the analysis workflow and state management, see [State Management and Workflow](#6.1). For details about dynamic analysis execution, see [Dynamic Analysis](#6.3).

## Processing Pipeline Architecture

The processing and reporting system operates through a multi-stage pipeline that processes analysis results and generates reports in different formats.

**Processing Pipeline Flow**

```mermaid
graph TD
    subgraph "Event Processing"
        EventReader["NormalizedEventReader"]
        EventConsumers["Event Consumer Plugins"]
        ProcessTracker["ProcessTracker"]
    end
    
    subgraph "Analysis Trackers"
        SignatureTracker["SignatureTracker"]
        TTPTracker["TTPTracker"]
        TagTracker["TagTracker"]
        FamilyTracker["FamilyTracker"]
    end
    
    subgraph "Processing Contexts"
        AnalysisContext["AnalysisContext<br/>(pre-processing)"]
        TaskContext["TaskContext<br/>(post-processing)"]
        ProcessingResult["ProcessingResult"]
    end
    
    subgraph "Report Generation"
        JSONDump["JSONDump Reporter"]
        TLSMasterSecrets["TLSMasterSecrets Reporter"]
        ReportFiles["Report Files<br/>• analysis.json<br/>• report.json<br/>• tlsmaster.txt"]
    end
    
    EventReader --> EventConsumers
    EventConsumers --> ProcessTracker
    EventConsumers --> SignatureTracker
    
    SignatureTracker --> TTPTracker
    SignatureTracker --> TagTracker
    SignatureTracker --> FamilyTracker
    
    AnalysisContext --> ProcessingResult
    TaskContext --> ProcessingResult
    ProcessingResult --> JSONDump
    TaskContext --> TLSMasterSecrets
    
    JSONDump --> ReportFiles
    TLSMasterSecrets --> ReportFiles
```

Sources: [processing/cuckoo/processing/worker.py:46-140](), [processing/cuckoo/processing/reporting/disk.py:11-114]()

## Processing Stages and Contexts

Cuckoo3 uses different processing contexts for different stages of analysis, each with specialized responsibilities and data structures.

**Processing Context Hierarchy**

```mermaid
classDiagram
    class ProcessingContext {
        +ProcessingResult result
        +ErrorTracker errtracker
        +Analysis analysis
        +SignatureTracker signature_tracker
        +TTPTracker ttp_tracker
        +TagTracker tag_tracker
        +FamilyTracker family_tracker
        +set_completed()
        +set_failed()
        +close()
    }
    
    class AnalysisContext {
        +string stage
        +Identification identification
        +report_identification()
        +report_pre_analysis()
    }
    
    class TaskContext {
        +Task task
        +Machine machine
        +ProcessTracker process_tracker
        +NetworkContext network
        +report_post_analysis()
    }
    
    class NetworkContext {
        +ResolveTracker dns
        +TLSSessionTracker tls
    }
    
    ProcessingContext <|-- AnalysisContext
    ProcessingContext <|-- TaskContext
    TaskContext --> NetworkContext
```

Sources: [processing/cuckoo/processing/worker.py:46-140]()

### Processing Context Types

| Context Type | Stage | Purpose | Key Components |
|--------------|-------|---------|----------------|
| `AnalysisContext` | Pre-processing | Static analysis and threat intelligence | `Identification`, basic trackers |
| `TaskContext` | Post-processing | Behavioral analysis and reporting | `ProcessTracker`, `NetworkContext`, full trackers |

Sources: [processing/cuckoo/processing/worker.py:80-140]()

## Signature Detection and Scoring

The signature system provides behavioral pattern detection with hierarchical scoring and metadata tracking.

**Signature System Architecture**

```mermaid
graph TB
    subgraph "Signature Components"
        Signature["Signature Class<br/>• Score calculation<br/>• IOC management<br/>• Metadata tracking"]
        IOC["IOC Class<br/>• Indicator storage<br/>• Truncation handling<br/>• Hash-based deduplication"]
        SignatureTracker["SignatureTracker<br/>• Signature aggregation<br/>• Score calculation<br/>• Cross-tracker integration"]
    end
    
    subgraph "Scoring System"
        Scores["Scores Constants<br/>• NOTHING_DETECTED: 0<br/>• INFORMATIONAL: 1<br/>• SUSPICIOUS: 6<br/>• LIKELY_MALICIOUS: 8<br/>• MALICIOUS: 9<br/>• KNOWN_BAD: 10"]
        Levels["Levels Mapping<br/>• String to score conversion<br/>• Validation"]
    end
    
    subgraph "Metadata Trackers"
        TTPTracker["TTPTracker<br/>• MITRE ATT&CK TTPs"]
        TagTracker["TagTracker<br/>• Behavior tags"]
        FamilyTracker["FamilyTracker<br/>• Malware families"]
    end
    
    SignatureTracker --> Signature
    Signature --> IOC
    Signature --> Scores
    Scores --> Levels
    
    SignatureTracker --> TTPTracker
    SignatureTracker --> TagTracker
    SignatureTracker --> FamilyTracker
```

Sources: [processing/cuckoo/processing/signatures/signature.py:5-255](), [processing/cuckoo/processing/family.py:5-15]()

### Signature Scoring Levels

The scoring system uses predefined constants to classify threat levels:

| Level | Score | Description |
|-------|-------|-------------|
| `NOTHING_DETECTED` | 0 | No malicious activity detected |
| `INFORMATIONAL` | 1 | Informational findings |
| `SUSPICIOUS` | 6 | Suspicious behavior patterns |
| `LIKELY_MALICIOUS` | 8 | High probability of malicious activity |
| `MALICIOUS` | 9 | Clear malicious behavior |
| `KNOWN_BAD` | 10 | Known malware family detected |

Sources: [processing/cuckoo/processing/signatures/signature.py:5-36]()

## Report Generation and Storage

The reporting system generates structured outputs in JSON format with configurable truncation and size limits.

**Report Generation Workflow**

```mermaid
sequenceDiagram
    participant Worker as "Processing Worker"
    participant JSONDump as "JSONDump Reporter"
    participant TLSReporter as "TLSMasterSecrets"
    participant Storage as "File Storage"
    participant Context as "Processing Context"
    
    Worker->>Context: "Collect analysis data"
    Worker->>JSONDump: "report_identification()"
    JSONDump->>Storage: "Write ident.json"
    
    Worker->>JSONDump: "report_pre_analysis()"
    JSONDump->>Context: "Get signature data"
    JSONDump->>Storage: "Write pre.json"
    
    Worker->>JSONDump: "report_post_analysis()"
    Worker->>TLSReporter: "report_post_analysis()"
    
    JSONDump->>Context: "Get process data (max_processes limit)"
    JSONDump->>Context: "Get signature data (max_iocs limit)"
    JSONDump->>Storage: "Write report.json"
    
    TLSReporter->>Context: "Get TLS sessions"
    TLSReporter->>Storage: "Write tlsmaster.txt"
```

Sources: [processing/cuckoo/processing/reporting/disk.py:23-114]()

### Report File Types

| File Type | Stage | Content | Configuration |
|-----------|-------|---------|---------------|
| `ident.json` | Identification | File categorization and target selection | `Identification` container |
| `pre.json` | Pre-processing | Static analysis and threat intelligence | `Pre` container |
| `report.json` | Post-processing | Full behavioral analysis | `Post` container |
| `tlsmaster.txt` | Post-processing | TLS master secrets for decryption | Wireshark format |

Sources: [processing/cuckoo/processing/reporting/disk.py:32-114]()

## Processing Plugin Architecture

The processing system uses a plugin-based architecture with ordered execution and error handling.

**Plugin Execution Flow**

```mermaid
graph TD
    subgraph "Plugin Management"
        PluginClasses["Plugin Classes<br/>• Processing plugins<br/>• Reporting plugins<br/>• Event consumers"]
        InstanceCreation["make_plugin_instances()<br/>• Category filtering<br/>• Initialization<br/>• Ordering by ORDER attribute"]
        PluginExecution["Plugin Execution<br/>• _run_processing_instances()<br/>• _run_reporting_instances()<br/>• Error handling"]
    end
    
    subgraph "Processing Runners"
        PreRunner["PreProcessingRunner<br/>• Static analysis stage<br/>• Threat intelligence<br/>• Initial reporting"]
        PostRunner["PostProcessingRunner<br/>• Event processing<br/>• Behavioral analysis<br/>• Final reporting"]
    end
    
    subgraph "Error Handling"
        ErrorTypes["Error Types<br/>• PluginError<br/>• CancelProcessing<br/>• CancelReporting<br/>• DisablePluginError"]
        ErrorTracking["ErrorTracker<br/>• Error collection<br/>• Fatal error handling<br/>• Error reporting"]
    end
    
    PluginClasses --> InstanceCreation
    InstanceCreation --> PluginExecution
    PluginExecution --> PreRunner
    PluginExecution --> PostRunner
    
    PluginExecution --> ErrorTypes
    ErrorTypes --> ErrorTracking
```

Sources: [processing/cuckoo/processing/worker.py:141-401]()

### Plugin Execution Order

The plugin system executes components in a specific order controlled by the `ORDER` attribute:

1. **Processing Plugins**: Execute in `ORDER` sequence during processing stages
2. **Event Consumers**: Process behavioral events with ordered consumption
3. **Reporting Plugins**: Generate outputs with `ORDER`-based sequencing

Sources: [processing/cuckoo/processing/worker.py:170-172](), [processing/cuckoo/processing/worker.py:320-324]()

## Data Structures and Containers

The processing system uses structured containers for different types of analysis data with validation and serialization capabilities.

**Data Container Architecture**

```mermaid
graph LR
    subgraph "Analysis Containers"
        Identification["Identification Container<br/>• File categorization<br/>• Target selection<br/>• Ignored files"]
        Pre["Pre Container<br/>• Static analysis results<br/>• Threat intelligence<br/>• Initial signatures"]
        Post["Post Container<br/>• Behavioral analysis<br/>• Full signatures<br/>• Process data"]
    end
    
    subgraph "Supporting Structures"
        ProcessingResult["ProcessingResult<br/>• Key-value storage<br/>• Overwrite protection<br/>• Plugin data collection"]
        NetworkContext["NetworkContext<br/>• DNS resolution tracking<br/>• TLS session management"]
        TLSSessionTracker["TLSSessionTracker<br/>• Master secret storage<br/>• Session correlation"]
    end
    
    Identification --> ProcessingResult
    Pre --> ProcessingResult
    Post --> ProcessingResult
    
    NetworkContext --> TLSSessionTracker
    ProcessingResult --> NetworkContext
```

Sources: [processing/cuckoo/processing/worker.py:29-126]()

### Configuration Parameters

The reporting system supports various configuration parameters for output control:

| Parameter | Purpose | Default Location |
|-----------|---------|-----------------|
| `max_processes` | Limit process data in reports | `post.yaml` → `processes` → `max_processes` |
| `max_iocs` | Limit IOCs per signature | `post.yaml` → `signatures` → `max_iocs` |
| `max_ioc_size` | Limit IOC data size | `post.yaml` → `signatures` → `max_ioc_bytes` |

Sources: [processing/cuckoo/processing/reporting/disk.py:15-21]()

---

# Page: Distributed Deployment

# Distributed Deployment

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
- [node/cuckoo/node/control.py](node/cuckoo/node/control.py)
- [node/cuckoo/node/machinery.py](node/cuckoo/node/machinery.py)
- [node/cuckoo/node/main.py](node/cuckoo/node/main.py)
- [node/cuckoo/node/node.py](node/cuckoo/node/node.py)
- [node/cuckoo/node/resultserver.py](node/cuckoo/node/resultserver.py)
- [node/cuckoo/node/startup.py](node/cuckoo/node/startup.py)
- [node/cuckoo/node/taskflow.py](node/cuckoo/node/taskflow.py)
- [node/cuckoo/node/taskrunner.py](node/cuckoo/node/taskrunner.py)
- [node/cuckoo/node/webapi.py](node/cuckoo/node/webapi.py)

</details>



This document covers Cuckoo3's distributed deployment architecture, which allows analysis workloads to be distributed across multiple nodes. For information about single-node deployment and basic installation, see [Installation and Setup](#3). For details on configuring individual components, see [Configuration](#5).

## Overview

Cuckoo3 supports distributed deployment where a central controller coordinates analysis tasks across multiple remote analysis nodes. This architecture enables horizontal scaling, separation of concerns, and improved resource utilization across different machines or environments.

The distributed architecture consists of:
- **Controller Node**: Central coordination, web interface, task scheduling, and result aggregation
- **Analysis Nodes**: Remote workers that execute malware analysis tasks
- **Result Retrieval System**: Automated downloading and integration of analysis results
- **Node Communication Layer**: HTTP API and event streaming for real-time coordination

**Distributed Architecture Overview**

```mermaid
graph TB
    subgraph "Controller Node"
        WebUI[WebUI<br/>"Web Interface"]
        StateController[StateController<br/>"Analysis State Management"]
        Scheduler[Scheduler<br/>"Task Assignment"]
        ResultRetriever[ResultRetriever<br/>"Result Download"]
    end
    
    subgraph "Analysis Node 1"
        Node1API[Node1API<br/>"WebAPI Server"]
        Node1Core[Node1Core<br/>"Task Execution"]
        Node1Machinery[Node1Machinery<br/>"VM Management"]
    end
    
    subgraph "Analysis Node 2"
        Node2API[Node2API<br/>"WebAPI Server"]
        Node2Core[Node2Core<br/>"Task Execution"]
        Node2Machinery[Node2Machinery<br/>"VM Management"]
    end
    
    WebUI --> StateController
    StateController --> Scheduler
    Scheduler --> Node1API
    Scheduler --> Node2API
    Node1API --> Node1Core
    Node2API --> Node2Core
    Node1Core --> Node1Machinery
    Node2Core --> Node2Machinery
    
    ResultRetriever --> Node1API
    ResultRetriever --> Node2API
    
    Node1API -.->|"Events"| StateController
    Node2API -.->|"Events"| StateController
```

Sources: [core/cuckoo/startup.py:297-352](), [core/cuckoo/main.py:19-101](), [node/cuckoo/node/startup.py:200-259]()

## Controller Node Architecture

The controller node runs the main Cuckoo instance with the `--distributed` flag and coordinates all analysis activities without performing analysis itself.

**Controller Node Components**

```mermaid
graph TB
    subgraph "startup.start_cuckoo_controller"
        LoadConfig[LoadConfig<br/>"load_configurations()"]
        MakeAPIClients[MakeAPIClients<br/>"make_node_api_clients()"]
        StartRetriever[StartRetriever<br/>"start_resultretriever()"]
        MakeRemoteClients[MakeRemoteClients<br/>"make_remote_node_clients()"]
        StartStateController[StartStateController<br/>"start_statecontroller()"]
        StartScheduler[StartScheduler<br/>"scheduler.start()"]
    end
    
    subgraph "Core Components"
        NodeAPIClient[NodeAPIClient<br/>"HTTP client per node"]
        RemoteNodeClient[RemoteNodeClient<br/>"Node state management"]
        NodesTracker[NodesTracker<br/>"Available nodes tracking"]
        TaskQueue[TaskQueue<br/>"Pending analysis queue"]
    end
    
    LoadConfig --> MakeAPIClients
    MakeAPIClients --> NodeAPIClient
    StartRetriever --> ResultRetriever
    MakeRemoteClients --> RemoteNodeClient
    RemoteNodeClient --> NodesTracker
    StartStateController --> StateController
    StartScheduler --> Scheduler
    
    NodesTracker --> TaskQueue
    Scheduler --> NodesTracker
```

Sources: [core/cuckoo/startup.py:297-352](), [core/cuckoo/nodeclient.py:251-297](), [core/cuckoo/scheduler.py:22-84]()

### Key Controller Components

#### RemoteNodeClient
The `RemoteNodeClient` class manages communication with individual analysis nodes, handling task assignment, status monitoring, and error recovery.

Key responsibilities:
- Maintains HTTP connections to node APIs
- Tracks machine availability and capabilities
- Handles node disconnection and reconnection
- Manages task state synchronization

#### NodesTracker  
The `NodesTracker` coordinates multiple nodes and provides machine allocation services to the scheduler.

Key methods:
- `find_available()`: Locates nodes with suitable machines for tasks
- `machines_available()`: Checks overall machine availability
- `ready_cb()`/`notready_cb()`: Handles node state changes

#### Result Retriever
The `ResultRetriever` automatically downloads completed analysis results from remote nodes in a separate process.

**Result Retrieval Flow**

```mermaid
sequenceDiagram
    participant SC as StateController
    participant RR as ResultRetriever
    participant NC as NodeClient
    participant NA as NodeAPI
    
    SC->>RR: Task completed notification
    RR->>NC: Request result download
    NC->>NA: GET /task/{task_id}
    NA->>NC: Zipped result file
    NC->>RR: Downloaded zip
    RR->>RR: unpack_noderesult()
    RR->>SC: Results available
```

Sources: [core/cuckoo/retriever.py:151-289](), [core/cuckoo/startup.py:193-227]()

## Analysis Node Architecture

Analysis nodes are independent Cuckoo instances that execute malware analysis tasks and expose results via HTTP API.

**Analysis Node Components**

```mermaid
graph TB
    subgraph "startup.start_remote"
        InitNode[InitNode<br/>"Node initialization"]
        StartResultServer[StartResultServer<br/>"start_resultserver()"]
        StartMachinery[StartMachinery<br/>"start_machinerymanager()"]
        StartTaskRunner[StartTaskRunner<br/>"start_taskrunner()"]
        StartAPI[StartAPI<br/>"make_api_runner()"]
        StartStateControl[StartStateControl<br/>"start_nodestatecontrol()"]
    end
    
    subgraph "Core Node Services"
        WebAPI[WebAPI<br/>"HTTP API Server"]
        Node[Node<br/>"Task Coordination"]
        TaskRunner[TaskRunner<br/>"Analysis Execution"]
        MachineryManager[MachineryManager<br/>"VM Lifecycle"]
        ResultServer[ResultServer<br/>"File Upload Handler"]
    end
    
    InitNode --> StartResultServer
    StartResultServer --> ResultServer
    StartMachinery --> MachineryManager
    StartTaskRunner --> TaskRunner
    StartAPI --> WebAPI
    StartStateControl --> NodeTaskController
    
    WebAPI --> Node
    Node --> TaskRunner
    TaskRunner --> MachineryManager
    TaskRunner --> ResultServer
```

Sources: [node/cuckoo/node/startup.py:217-259](), [node/cuckoo/node/node.py:261-394]()

### Node Web API

Each analysis node exposes a REST API for task management and result retrieval:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/ping` | GET | Health check |
| `/machines` | GET | Available machines list |
| `/routes` | GET | Network routing capabilities |
| `/uploadwork` | POST | Upload analysis work package |
| `/task/{task_id}/start` | POST | Start specific task |
| `/task/{task_id}` | GET | Download task results |
| `/reset` | POST | Cancel all work and reset |
| `/events` | GET | Server-sent events stream |

Sources: [node/cuckoo/node/webapi.py:364-383]()

### Task Execution Flow

**Node Task Processing**

```mermaid
sequenceDiagram
    participant RC as RemoteNodeClient
    participant API as NodeAPI
    participant Node as Node
    participant TR as TaskRunner
    participant MM as MachineryManager
    
    RC->>API: POST /uploadwork (task package)
    API->>API: unzip_noderesult()
    RC->>API: POST /task/{task_id}/start
    API->>Node: add_work()
    Node->>MM: acquire_available()
    MM->>Node: Machine acquired
    Node->>TR: start_task()
    TR->>TR: StandardTask execution
    TR->>Node: Task completed
    Node->>API: Task state update
    API->>RC: SSE event stream
```

Sources: [node/cuckoo/node/webapi.py:254-282](), [node/cuckoo/node/node.py:272-298](), [node/cuckoo/node/taskrunner.py:289-341]()

## Configuration

### Controller Configuration

The controller node requires a `distributed.yaml` configuration file specifying remote nodes:

```yaml
remote_nodes:
  node1:
    api_url: "http://192.168.1.10:8090"
    api_key: "secretkey123"
  node2:
    api_url: "http://192.168.1.11:8090" 
    api_key: "secretkey456"

node_settings:
  api_key: "randomly-generated-key"
```

Sources: [core/cuckoo/config.py:66-77]()

### Node Configuration

Each analysis node needs the distributed configuration with its API key:

```yaml
node_settings:
  api_key: "randomly-generated-key"
```

The node also requires standard Cuckoo configuration files for machinery, processing, etc.

Sources: [node/cuckoo/node/webapi.py:53-56]()

## Startup and Operation

### Starting the Controller

```bash
cuckoo --distributed
```

This invokes `start_cuckoo_controller()` which:
1. Loads distributed configuration
2. Creates HTTP clients for each remote node
3. Starts the result retriever process
4. Initializes remote node clients with event streaming
5. Starts the scheduler and state controller

Sources: [core/cuckoo/main.py:80-83](), [core/cuckoo/startup.py:297-352]()

### Starting Analysis Nodes

```bash
cuckoo-node --host 0.0.0.0 --port 8090
```

This starts a node in remote mode which:
1. Initializes machinery and task execution components
2. Starts the HTTP API server
3. Begins accepting work from the controller

Sources: [node/cuckoo/node/main.py:77-82](), [node/cuckoo/node/startup.py:217-259]()

### Node Communication Protocol

**Event Streaming and State Synchronization**

```mermaid
graph LR
    subgraph "Controller"
        RC[RemoteNodeClient]
        NSC[NodeEventReader]
    end
    
    subgraph "Node"
        SSE[StateSSE]
        API[WebAPI]
    end
    
    RC -->|"HTTP Long Poll"| API
    API -->|"Server-Sent Events"| NSC
    SSE -->|"JSON Events"| NSC
    NSC -->|"State Updates"| RC
```

Event types transmitted:
- `TASK_STATE`: Task status changes (running, completed, failed)
- `MACHINE_DISABLED`: Machine availability changes

Sources: [node/cuckoo/node/webapi.py:61-127](), [core/cuckoo/nodeclient.py:329-348]()

## Error Handling and Recovery

The distributed system includes several recovery mechanisms:

### Node Disconnection Recovery
When a node becomes unavailable, the `RemoteNodeClient` automatically:
1. Requeues assigned tasks to other nodes
2. Attempts to reconnect periodically
3. Requests node reset upon reconnection
4. Deletes stale analysis work

### Node Reset Process
The reset process (`_nodereset_and_reopen()`) ensures clean recovery:
1. Requeue all assigned tasks
2. Request remote node to cancel all work
3. Delete analysis directories for cancelled tasks
4. Re-establish event stream connection
5. Mark node as ready for new work

Sources: [core/cuckoo/nodeclient.py:350-411]()

### Task Failure Handling
Failed tasks are handled through:
- Error tracking and reporting via `ErrorTracker`
- Automatic machine cleanup and release
- State propagation to the controller
- Optional task rescheduling

Sources: [node/cuckoo/node/node.py:238-254]()

This distributed architecture enables Cuckoo3 to scale horizontally while maintaining centralized coordination and result aggregation, providing robust malware analysis capabilities across multiple machines or environments.

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json](common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json](common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json](common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json)
- [common/cuckoo/common/elastic.py](common/cuckoo/common/elastic.py)
- [common/cuckoo/common/intelmq.py](common/cuckoo/common/intelmq.py)
- [processing/cuckoo/processing/config.py](processing/cuckoo/processing/config.py)
- [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2)
- [processing/cuckoo/processing/post/intelmq.py](processing/cuckoo/processing/post/intelmq.py)
- [processing/cuckoo/processing/post/misp.py](processing/cuckoo/processing/post/misp.py)
- [processing/cuckoo/processing/pre/intelmq.py](processing/cuckoo/processing/pre/intelmq.py)
- [processing/cuckoo/processing/pre/mhr.py](processing/cuckoo/processing/pre/mhr.py)
- [processing/cuckoo/processing/pre/misp.py](processing/cuckoo/processing/pre/misp.py)
- [processing/cuckoo/processing/reporting/intelmq.py](processing/cuckoo/processing/reporting/intelmq.py)
- [processing/cuckoo/processing/reporting/misp.py](processing/cuckoo/processing/reporting/misp.py)

</details>



This document covers Cuckoo3's integrations with external platforms and services that enhance analysis capabilities through threat intelligence, search functionality, and additional malware scanning. These integrations provide contextual information before analysis (pre-processing), enrichment after analysis (post-processing), and automated sharing of results (reporting).

For core system configuration, see [Configuration](#5). For processing pipeline details, see [Processing Pipeline Deep Dive](#6).

## Integration Architecture Overview

Cuckoo3 integrates with external services at three key stages in the analysis workflow:

```mermaid
graph TB
    subgraph "Pre-Processing"
        Pre_MISP["MISPInfoGather"]
        Pre_IntelMQ["IntelMQInfoGather"] 
        Pre_MHR["MHRInfoGather"]
        Pre_VT["VirusTotal"]
        Pre_IRMA["IRMA"]
    end
    
    subgraph "Analysis Engine"
        Core["Core Analysis"]
        Results["Analysis Results"]
    end
    
    subgraph "Post-Processing" 
        Post_MISP["MispInfoGather"]
        Post_IntelMQ["IntelMQInfoGather"]
        Elastic_Index["ElasticSearch Indexing"]
    end
    
    subgraph "Reporting"
        MISP_Report["MISP Reporter"]
        IntelMQ_Report["IntelMQ Reporter"]
    end
    
    subgraph "External Systems"
        MISP_Sys["MISP Platform"]
        IntelMQ_Sys["IntelMQ Platform"]
        Elastic_Sys["Elasticsearch"]
        MHR_Sys["MHR Service"]
        VT_Sys["VirusTotal"]
        IRMA_Sys["IRMA Platform"]
    end
    
    Pre_MISP --> Core
    Pre_IntelMQ --> Core
    Pre_MHR --> Core
    Pre_VT --> Core
    Pre_IRMA --> Core
    
    Core --> Results
    Results --> Post_MISP
    Results --> Post_IntelMQ
    Results --> Elastic_Index
    
    Results --> MISP_Report
    Results --> IntelMQ_Report
    
    Pre_MISP <--> MISP_Sys
    Post_MISP <--> MISP_Sys
    MISP_Report --> MISP_Sys
    
    Pre_IntelMQ <--> IntelMQ_Sys
    Post_IntelMQ <--> IntelMQ_Sys
    IntelMQ_Report --> IntelMQ_Sys
    
    Elastic_Index --> Elastic_Sys
    Pre_MHR --> MHR_Sys
    Pre_VT --> VT_Sys
    Pre_IRMA --> IRMA_Sys
```

Sources: [processing/cuckoo/processing/config.py:79-257](), [processing/cuckoo/processing/pre/misp.py:11-93](), [processing/cuckoo/processing/post/misp.py:11-157](), [processing/cuckoo/processing/reporting/misp.py:15-167]()

## Elasticsearch Integration

Elasticsearch serves as the primary search and analytics backend for Cuckoo3, providing advanced querying capabilities and data visualization support.

### Core Components

The Elasticsearch integration centers around the `_ESManager` class which handles connection management, index creation, and data operations:

```mermaid
graph TB
    subgraph "Elasticsearch Manager"
        ESManager["_ESManager"]
        ESManager --> Configure["configure()"]
        ESManager --> Verify["verify()"]
        ESManager --> CreateIndices["create_missing_indices()"]
    end
    
    subgraph "Index Operations"
        IndexAnalysis["index_analysis()"]
        IndexTask["index_task()"] 
        IndexEvents["index_events()"]
        UpdateAnalysis["update_analysis()"]
    end
    
    subgraph "Search Operations"
        SearchQuery["_SearchQueryParser"]
        SearchRunner["_SearchQueryRunner"]
        SearchTracker["_SearchResultTracker"]
    end
    
    subgraph "Elasticsearch Indices"
        AnalysesIndex["analyses"]
        TasksIndex["tasks"] 
        EventsIndex["events"]
    end
    
    Configure --> IndexAnalysis
    Configure --> IndexTask
    Configure --> IndexEvents
    
    IndexAnalysis --> AnalysesIndex
    IndexTask --> TasksIndex
    IndexEvents --> EventsIndex
    
    SearchQuery --> SearchRunner
    SearchRunner --> SearchTracker
    SearchRunner --> AnalysesIndex
    SearchRunner --> TasksIndex
    SearchRunner --> EventsIndex
```

Sources: [common/cuckoo/common/elastic.py:37-164](), [common/cuckoo/common/elastic.py:166-328](), [common/cuckoo/common/elastic.py:391-928]()

### Index Structure

Cuckoo3 maintains three primary Elasticsearch indices with specific data mappings:

| Index | Purpose | Key Fields |
|-------|---------|------------|
| `analyses` | Analysis metadata and results | `analysis_id`, `category`, `submitted`, `target`, `signatures`, `tags`, `families`, `ttps` |
| `tasks` | Task execution details | `task_id`, `analysis_id`, `score`, `machine`, `signatures`, `tags` |
| `events` | Behavioral events and IOCs | `analysis_id`, `task_id`, `type`, `subtype`, `values` |

Sources: [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json:1-96](), [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json:1-45](), [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json:1-25]()

### Search Query Processing

The search system supports complex queries with field-specific filtering:

```mermaid
graph LR
    QueryInput["User Query String"]
    QueryParser["_SearchQueryParser"]
    QueryRunner["_SearchQueryRunner"] 
    ResultTracker["_SearchResultTracker"]
    
    QueryInput --> QueryParser
    QueryParser --> ParseFilters["parse filters"]
    ParseFilters --> GuessPatterns["guess hash patterns"]
    
    QueryParser --> QueryRunner
    QueryRunner --> InitialQuery["execute initial query"]
    QueryRunner --> SecondaryQueries["execute secondary queries"]
    
    InitialQuery --> ResultTracker
    SecondaryQueries --> ResultTracker
    ResultTracker --> FinalResults["formatted results"]
```

Sources: [common/cuckoo/common/elastic.py:391-546](), [common/cuckoo/common/elastic.py:650-928]()

## Threat Intelligence Platforms

### MISP Integration

MISP (Malware Information Sharing Platform) integration provides threat intelligence lookup and automated event creation:

```mermaid
graph TB
    subgraph "MISP Processing Flow"
        PreMISP["MISPInfoGather (Pre)"]
        PostMISP["MispInfoGather (Post)"]
        MISPReport["MISP Reporter"]
    end
    
    subgraph "MISP Operations"
        FindFile["find_file_*()"]
        FindURL["find_url()"]
        FindIP["find_ip_dst()"]
        FindDomain["find_domain()"]
        CreateEvent["create_event()"]
    end
    
    subgraph "MISP Client"
        MispClient["MispClient"]
        NewEvent["NewMispEvent"]
    end
    
    PreMISP --> FindFile
    PreMISP --> FindURL
    PostMISP --> FindIP
    PostMISP --> FindDomain
    PostMISP --> FindURL
    
    MISPReport --> NewEvent
    NewEvent --> CreateEvent
    
    FindFile --> MispClient
    FindURL --> MispClient
    FindIP --> MispClient
    FindDomain --> MispClient
    CreateEvent --> MispClient
```

Sources: [processing/cuckoo/processing/pre/misp.py:11-93](), [processing/cuckoo/processing/post/misp.py:11-157](), [processing/cuckoo/processing/reporting/misp.py:15-167]()

### IntelMQ Integration

IntelMQ provides structured threat intelligence feeds through Elasticsearch queries:

```mermaid
graph TB
    subgraph "IntelMQ Components"
        IntelMQElastic["IntelMQElastic"]
        IntelMQEventMaker["IntelMQEventMaker"]
    end
    
    subgraph "Query Operations"
        FindIP["find_ip()"]
        FindDomain["find_domain()"] 
        FindURL["find_url()"]
        FindHashes["find_file_*()"]
    end
    
    subgraph "Event Creation"
        AddDstIP["add_dst_ip()"]
        AddDstDomain["add_dst_domain()"]
        AddDstURL["add_dst_url()"]
        AddMalwareFile["add_malware_file()"]
        Submit["submit()"]
    end
    
    IntelMQElastic --> FindIP
    IntelMQElastic --> FindDomain
    IntelMQElastic --> FindURL
    IntelMQElastic --> FindHashes
    
    IntelMQEventMaker --> AddDstIP
    IntelMQEventMaker --> AddDstDomain
    IntelMQEventMaker --> AddDstURL
    IntelMQEventMaker --> AddMalwareFile
    IntelMQEventMaker --> Submit
```

Sources: [common/cuckoo/common/intelmq.py:156-255](), [common/cuckoo/common/intelmq.py:69-154](), [processing/cuckoo/processing/pre/intelmq.py:11-71]()

## File Reputation Services

### MHR (Malware Hash Repository)

MHR provides antivirus detection rates for file hashes:

| Configuration | Purpose |
|---------------|---------|
| `url` | MHR API endpoint |
| `min_suspicious` | Threshold for suspicious classification |
| `min_malicious` | Threshold for malicious classification |
| `user`, `password` | HTTP Basic Auth credentials |

Sources: [processing/cuckoo/processing/pre/mhr.py:16-96](), [processing/cuckoo/processing/config.py:100-108]()

### VirusTotal Integration

VirusTotal provides commercial malware scanning and reputation services:

| Configuration | Purpose |
|---------------|---------|
| `key` | VirusTotal API key |
| `min_suspicious` | Detection threshold for suspicious |
| `min_malicious` | Detection threshold for malicious |

Sources: [processing/cuckoo/processing/config.py:79-87]()

### IRMA Integration

IRMA (Incident Response & Malware Analysis) provides distributed antivirus scanning:

| Configuration | Purpose |
|---------------|---------|
| `url` | IRMA API endpoint |
| `scan` | Enable active scanning |
| `force` | Force rescan of known files |
| `probes` | Specific antivirus engines to use |

Sources: [processing/cuckoo/processing/config.py:88-99]()

## Configuration Structure

All external integrations are configured through YAML files in the processing configuration:

```mermaid
graph TB
    subgraph "Configuration Files"
        ESConfig["elasticsearch.yaml"]
        MISPConfig["misp.yaml"]
        IntelMQConfig["intelmq.yaml"]
        MHRConfig["mhr.yaml"]
        VTConfig["virustotal.yaml"]
        IRMAConfig["irma.yaml"]
        SuricataConfig["suricata.yaml"]
    end
    
    subgraph "Configuration Loader"
        TypeLoaders["typeloaders"]
        ConfigValidation["Configuration Validation"]
    end
    
    subgraph "Integration Types"
        Processing["Processing Modules"]
        Reporting["Reporting Modules"]
        SearchBackend["Search Backend"]
    end
    
    ESConfig --> TypeLoaders
    MISPConfig --> TypeLoaders
    IntelMQConfig --> TypeLoaders
    MHRConfig --> TypeLoaders
    VTConfig --> TypeLoaders
    IRMAConfig --> TypeLoaders
    SuricataConfig --> TypeLoaders
    
    TypeLoaders --> ConfigValidation
    ConfigValidation --> Processing
    ConfigValidation --> Reporting
    ConfigValidation --> SearchBackend
```

Sources: [processing/cuckoo/processing/config.py:22-257](), [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2:1-125]()

## Integration Data Flow

External integrations follow a consistent pattern for data enrichment and sharing:

```mermaid
sequenceDiagram
    participant Analysis as "Analysis Engine"
    participant PreProc as "Pre-Processing"
    participant ExtSys as "External Systems"
    participant PostProc as "Post-Processing" 
    participant Reporting as "Reporting"
    
    Analysis->>PreProc: Submit target for analysis
    PreProc->>ExtSys: Query known IOCs (MISP, IntelMQ, MHR)
    ExtSys->>PreProc: Return threat intelligence
    PreProc->>Analysis: Provide context for analysis
    
    Analysis->>Analysis: Execute dynamic analysis
    Analysis->>PostProc: Analysis complete
    
    PostProc->>ExtSys: Query behavioral IOCs (MISP, IntelMQ)
    ExtSys->>PostProc: Return additional context
    PostProc->>ExtSys: Index results (Elasticsearch)
    
    PostProc->>Reporting: Trigger reporting
    Reporting->>ExtSys: Create events/alerts (MISP, IntelMQ)
```

Sources: [processing/cuckoo/processing/pre/misp.py:76-93](), [processing/cuckoo/processing/post/misp.py:126-157](), [processing/cuckoo/processing/reporting/misp.py:122-167]()

The external integrations system enhances Cuckoo3's analysis capabilities by providing contextual threat intelligence, advanced search functionality, and automated sharing of analysis results with security platforms.

---

# Page: Elasticsearch Integration

# Elasticsearch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json](common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json](common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json](common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json)
- [common/cuckoo/common/elastic.py](common/cuckoo/common/elastic.py)
- [common/cuckoo/common/intelmq.py](common/cuckoo/common/intelmq.py)
- [processing/cuckoo/processing/post/network.py](processing/cuckoo/processing/post/network.py)
- [processing/cuckoo/processing/reporting/elastic.py](processing/cuckoo/processing/reporting/elastic.py)

</details>



This document covers Cuckoo3's Elasticsearch integration, which provides search and analytics capabilities for analysis data. The integration automatically indexes analysis results, task information, and behavioral events to enable fast searching, filtering, and data visualization.

For general external integrations overview, see [External Integrations](#8). For threat intelligence platform integrations, see [Threat Intelligence Platforms](#8.2).

## Architecture Overview

The Elasticsearch integration consists of three main components: index management, data indexing during analysis processing, and search functionality exposed through the web interface.

```mermaid
graph TB
    subgraph "Analysis Processing"
        PostProcessing["Post-Processing Pipeline"]
        ElasticReporter["ElasticSearch Reporter"]
    end
    
    subgraph "Elasticsearch Core"
        ESManager["_ESManager"]
        IndexFunctions["Index Functions<br/>• index_analysis<br/>• index_task<br/>• index_events"]
        SearchEngine["Search Engine<br/>• _SearchQueryParser<br/>• _SearchQueryRunner"]
    end
    
    subgraph "Elasticsearch Cluster"
        AnalysesIndex["analyses index"]
        TasksIndex["tasks index"]
        EventsIndex["events index"]
    end
    
    subgraph "Web Interface"
        SearchAPI["Search API"]
        WebUI["Search Interface"]
    end
    
    PostProcessing --> ElasticReporter
    ElasticReporter --> IndexFunctions
    IndexFunctions --> ESManager
    ESManager --> AnalysesIndex
    ESManager --> TasksIndex
    ESManager --> EventsIndex
    
    SearchAPI --> SearchEngine
    SearchEngine --> ESManager
    WebUI --> SearchAPI
```

Sources: [common/cuckoo/common/elastic.py:37-166](), [processing/cuckoo/processing/reporting/elastic.py:22-46]()

## Index Structure and Data Mappings

The Elasticsearch integration uses three distinct indices to store different types of analysis data. Each index has a specific purpose and structure optimized for its data type.

### Index Architecture

```mermaid
graph LR
    subgraph "analyses Index"
        AnalysisDoc["Analysis Document<br/>• analysis_id<br/>• category<br/>• submitted metadata<br/>• target metadata<br/>• signatures<br/>• tags, families, ttps"]
    end
    
    subgraph "tasks Index"  
        TaskDoc["Task Document<br/>• task_id<br/>• analysis_id<br/>• score<br/>• machine info<br/>• signatures<br/>• tags, families, ttps"]
    end
    
    subgraph "events Index"
        EventDoc["Event Document<br/>• analysis_id<br/>• task_id<br/>• type, subtype<br/>• values<br/>• timestamp"]
    end
    
    AnalysisDoc -.->|"analysis_id"| TaskDoc
    TaskDoc -.->|"task_id, analysis_id"| EventDoc
```

Sources: [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json:1-96](), [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json:1-45](), [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json:1-25]()

### Index Mapping Details

| Index | Purpose | Key Fields | Document Type |
|-------|---------|------------|---------------|
| `analyses` | Analysis metadata and target info | `analysis_id`, `category`, `submitted.*`, `target.*` | One per analysis |
| `tasks` | Task execution results | `task_id`, `analysis_id`, `score`, `machine.*` | One per task |
| `events` | Behavioral events and network activity | `type`, `subtype`, `values`, `task_id` | Many per task |

The `_ESManager` class manages these indices through the `index_mapping_filename` mapping and `_names_realnames` configuration:

Sources: [common/cuckoo/common/elastic.py:38-50]()

## Data Indexing Process

During analysis processing, the `ElasticSearch` reporter automatically indexes data at specific points in the analysis lifecycle.

### Indexing Workflow

```mermaid
sequenceDiagram
    participant Analysis as "Analysis Pipeline"
    participant Reporter as "ElasticSearch Reporter"
    participant IndexFuncs as "Index Functions"
    participant ESManager as "_ESManager"
    participant ES as "Elasticsearch Cluster"
    
    Analysis->>Reporter: report_pre_analysis()
    Reporter->>IndexFuncs: index_analysis()
    IndexFuncs->>ESManager: client.index()
    ESManager->>ES: Store analysis document
    
    Analysis->>Reporter: report_post_analysis()
    Reporter->>Reporter: _store_behavioral_events()
    Reporter->>IndexFuncs: index_events()
    IndexFuncs->>ES: Store event documents
    
    Reporter->>Reporter: _store_network_events()
    Reporter->>IndexFuncs: index_events()
    IndexFuncs->>ES: Store network events
    
    Reporter->>IndexFuncs: index_task()
    IndexFuncs->>ES: Store task document
    
    Reporter->>IndexFuncs: update_analysis()
    IndexFuncs->>ES: Update analysis with final data
```

Sources: [processing/cuckoo/processing/reporting/elastic.py:47-231]()

### Event Types and Processing

The reporter processes multiple types of behavioral and network events:

| Event Type | Source | Processing Method | Values Indexed |
|------------|--------|-------------------|----------------|
| File events | `file.json` | `_store_behavioral_events()` | File paths (`srcpath`) |
| Registry events | `registry.json` | `_store_behavioral_events()` | Registry paths (`path`) |
| Process events | `process.json` | `_store_behavioral_events()` | Command lines (`commandline`) |
| Network hosts | PCAP analysis | `_make_hosts()` | IP addresses |
| DNS queries/responses | PCAP analysis | `_make_dns()` | DNS queries and responses |
| HTTP requests | PCAP analysis | `_make_http_request()` | URLs and HTTP data |
| SMTP traffic | PCAP analysis | `_make_smtp()` | Email data |

Sources: [processing/cuckoo/processing/reporting/elastic.py:86-203]()

## Search Functionality

The search system provides a powerful query interface that can search across all three indices with support for filters, wildcards, and cross-index queries.

### Search Query Processing

```mermaid
graph TD
    QueryString["User Query String"]
    
    QueryString --> SearchQueryParser["_SearchQueryParser"]
    SearchQueryParser --> TokenAnalysis["Token Analysis<br/>• Filter detection<br/>• Field parsing<br/>• Wildcard detection"]
    
    TokenAnalysis --> QueryBuilder["Query Builder<br/>• _make_analyses_query<br/>• _make_tasks_query<br/>• _make_events_query"]
    
    QueryBuilder --> SearchQueryRunner["_SearchQueryRunner"]
    SearchQueryRunner --> InitialQuery["Initial Query Execution"]
    InitialQuery --> SecondaryQueries["Secondary Query Execution"]
    SecondaryQueries --> ResultTracker["_SearchResultTracker"]
    ResultTracker --> SearchResults["Formatted Results"]
```

Sources: [common/cuckoo/common/elastic.py:391-929]()

### Query Syntax and Filters

The search system supports several filter prefixes that target specific indices:

| Filter Prefix | Target Index | Example Usage | Field Types |
|---------------|--------------|---------------|-------------|
| `analysis.*` | analyses | `analysis.target.md5:abc123` | Hash values, filenames, categories |
| `task.*` | tasks | `task.tags:trojan` | Tags, families, TTPs, scores |
| `event.*` | events | `event.network.host:192.168.1.1` | Event types, values |

The parser automatically detects hash patterns and applies them to appropriate fields:

Sources: [common/cuckoo/common/elastic.py:384-388](), [common/cuckoo/common/elastic.py:466-529]()

### Search Result Processing

The `_SearchResultTracker` class aggregates results from multiple indices and provides highlighting of matched terms:

Sources: [common/cuckoo/common/elastic.py:548-648]()

## Configuration and Initialization

### Manager Configuration

The `_ESManager` is configured through the `configure()` method with connection parameters and index names:

```python
manager.configure(
    hosts=["localhost:9200"],
    analyses_index="cuckoo-analyses",
    tasks_index="cuckoo-tasks", 
    events_index="cuckoo-events",
    max_result_window=10000,
    timeout=60,
    user="elastic_user",
    password="elastic_pass",
    ca_certs="/path/to/ca.crt"
)
```

Sources: [common/cuckoo/common/elastic.py:82-103]()

### Index Management

The manager can automatically create missing indices using predefined mapping templates:

Sources: [common/cuckoo/common/elastic.py:113-163]()

### Reporter Initialization

The `ElasticSearch` reporter initializes the Elasticsearch connection during processing startup:

Sources: [processing/cuckoo/processing/reporting/elastic.py:28-45]()

## Integration Points

### Web Interface Integration

The Elasticsearch integration connects to Cuckoo3's web interface through search APIs that expose the query functionality to users.

### IntelMQ Integration  

The system includes `IntelMQElastic` class for querying threat intelligence data stored in Elasticsearch indices:

Sources: [common/cuckoo/common/intelmq.py:156-255]()

### Error Handling

The integration defines specific exception types for different error conditions:

- `ElasticSearchError` - General Elasticsearch operation failures
- `SearchError` - Search query parsing and execution errors

Sources: [common/cuckoo/common/elastic.py:23-28]()

---

# Page: Threat Intelligence Platforms

# Threat Intelligence Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json](common/cuckoo/common/data/cwd/elasticsearch/analysesmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json](common/cuckoo/common/data/cwd/elasticsearch/eventsmapping.json)
- [common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json](common/cuckoo/common/data/cwd/elasticsearch/tasksmapping.json)
- [common/cuckoo/common/elastic.py](common/cuckoo/common/elastic.py)
- [common/cuckoo/common/intelmq.py](common/cuckoo/common/intelmq.py)
- [processing/cuckoo/processing/config.py](processing/cuckoo/processing/config.py)
- [processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/misp.yaml.jinja2)
- [processing/cuckoo/processing/post/intelmq.py](processing/cuckoo/processing/post/intelmq.py)
- [processing/cuckoo/processing/post/misp.py](processing/cuckoo/processing/post/misp.py)
- [processing/cuckoo/processing/pre/intelmq.py](processing/cuckoo/processing/pre/intelmq.py)
- [processing/cuckoo/processing/pre/mhr.py](processing/cuckoo/processing/pre/mhr.py)
- [processing/cuckoo/processing/pre/misp.py](processing/cuckoo/processing/pre/misp.py)
- [processing/cuckoo/processing/reporting/intelmq.py](processing/cuckoo/processing/reporting/intelmq.py)
- [processing/cuckoo/processing/reporting/misp.py](processing/cuckoo/processing/reporting/misp.py)

</details>



This document covers Cuckoo3's integration with external threat intelligence platforms and feeds. These integrations enable Cuckoo3 to enrich analysis with external threat data and contribute analysis results back to threat intelligence sharing platforms.

For information about Elasticsearch integration specifically, see [Elasticsearch Integration](#8.1). For details about configuring these integrations, see [External Integrations Configuration](#5.4).

## Overview

Cuckoo3 integrates with multiple threat intelligence platforms to enhance malware analysis through bidirectional data exchange. The system can query external threat intelligence sources during analysis to enrich findings, and report analysis results back to these platforms to share discovered indicators of compromise (IOCs).

The threat intelligence integrations operate at different phases of the analysis pipeline:
- **Pre-processing**: Query threat intelligence for submitted files/URLs before dynamic analysis
- **Post-processing**: Query threat intelligence for discovered IOCs after dynamic analysis  
- **Reporting**: Submit analysis results and IOCs to external platforms

## Supported Platforms

### MISP Integration

MISP (Malware Information Sharing Platform) integration provides comprehensive threat intelligence capabilities through the `MispClient` class. The integration supports both querying MISP for existing threat intelligence and creating new MISP events with analysis results.

#### Architecture Overview

```mermaid
graph TB
    subgraph "Pre-Processing"
        PreMISP["MISPInfoGather<br/>pre/misp.py"]
    end
    
    subgraph "Post-Processing"
        PostMISP["MispInfoGather<br/>post/misp.py"]
    end
    
    subgraph "Reporting"
        ReportMISP["MISP Reporter<br/>reporting/misp.py"]
    end
    
    subgraph "Common Layer"
        MispClient["MispClient<br/>common/misp.py"]
        NewMispEvent["NewMispEvent<br/>common/misp.py"]
    end
    
    subgraph "External MISP"
        MispAPI["MISP API<br/>Events & Attributes"]
    end
    
    PreMISP --> MispClient
    PostMISP --> MispClient
    ReportMISP --> MispClient
    ReportMISP --> NewMispEvent
    
    MispClient --> MispAPI
    NewMispEvent --> MispAPI
    
    PreMISP --> |"Hash/URL Queries"| MispAPI
    PostMISP --> |"IOC Queries"| MispAPI
    ReportMISP --> |"Event Creation"| MispAPI
```

Sources: [processing/cuckoo/processing/pre/misp.py](), [processing/cuckoo/processing/post/misp.py](), [processing/cuckoo/processing/reporting/misp.py]()

#### MISP Query Operations

The MISP integration performs different types of queries depending on the analysis phase:

**Pre-processing Queries** ([processing/cuckoo/processing/pre/misp.py:51-74]()):
- File hash lookups using configurable hash algorithms (MD5, SHA1, SHA256, SHA512)
- URL lookups for URL analysis targets
- Configurable event limits and timestamp filtering

**Post-processing Queries** ([processing/cuckoo/processing/post/misp.py:49-121]()):
- Destination IP address lookups from network analysis
- Domain name lookups from DNS analysis  
- URL lookups from HTTP analysis
- Configurable query limits per IOC type

#### MISP Event Creation

The MISP reporter creates comprehensive events containing analysis results ([processing/cuckoo/processing/reporting/misp.py:122-168]()):

```mermaid
graph LR
    subgraph "Analysis Results"
        Signatures["Signatures"]
        TTPs["MITRE ATT&CK TTPs"]
        IPs["IP Addresses"]
        Domains["Domains"]
        URLs["URLs"]
        Samples["File Hashes"]
    end
    
    subgraph "MISP Event Creation"
        EventBuilder["NewMispEvent"]
        TaskInfo["Task Information"]
        Attributes["MISP Attributes"]
    end
    
    subgraph "Filtering"
        ScoreFilter["Min Score Filter"]
        Safelist["Safelist Filtering"]
    end
    
    Signatures --> EventBuilder
    TTPs --> EventBuilder
    IPs --> Safelist
    Domains --> Safelist
    URLs --> Safelist
    Samples --> EventBuilder
    
    Safelist --> Attributes
    ScoreFilter --> EventBuilder
    EventBuilder --> TaskInfo
    EventBuilder --> Attributes
```

Sources: [processing/cuckoo/processing/reporting/misp.py:51-168]()

### IntelMQ Integration

IntelMQ integration provides access to threat intelligence feeds through Elasticsearch and enables reporting to IntelMQ collector APIs. The integration uses the `IntelMQElastic` class for querying and `IntelMQEventMaker` for reporting.

#### IntelMQ Query Architecture

```mermaid
graph TB
    subgraph "IntelMQ Processors"
        PreIntelMQ["IntelMQInfoGather<br/>pre/intelmq.py"]
        PostIntelMQ["IntelMQInfoGather<br/>post/intelmq.py"]
    end
    
    subgraph "Common Layer"
        IntelMQElastic["IntelMQElastic<br/>common/intelmq.py"]
        QueryMethods["Query Methods<br/>find_ip, find_domain<br/>find_url, find_file_*"]
    end
    
    subgraph "External Systems"
        ESCluster["Elasticsearch Cluster<br/>IntelMQ Index"]
        IntelMQAPI["IntelMQ Collector API<br/>/intelmq/push"]
    end
    
    PreIntelMQ --> IntelMQElastic
    PostIntelMQ --> IntelMQElastic
    IntelMQElastic --> QueryMethods
    QueryMethods --> ESCluster
    
    IntelMQReporter["IntelMQ Reporter<br/>reporting/intelmq.py"] --> IntelMQEventMaker["IntelMQEventMaker<br/>common/intelmq.py"]
    IntelMQEventMaker --> IntelMQAPI
```

Sources: [common/cuckoo/common/intelmq.py:156-256](), [processing/cuckoo/processing/pre/intelmq.py](), [processing/cuckoo/processing/post/intelmq.py]()

#### IntelMQ Field Mapping

The IntelMQ integration maps between IntelMQ standard fields and Elasticsearch storage ([common/cuckoo/common/intelmq.py:28-67]()):

| IntelMQ Field | Elasticsearch Field | Purpose |
|---------------|-------------------|---------|
| `destination.ip` | `destination_ip` | Destination IP addresses |
| `source.ip` | `source_ip` | Source IP addresses |
| `destination.fqdn` | `destination_fqdn` | Destination domains |
| `source.fqdn` | `source_fqdn` | Source domains |
| `destination.url` | `destination_url` | Destination URLs |
| `malware.hash.md5` | `malware_hash_md5` | Malware MD5 hashes |
| `malware.hash.sha256` | `malware_hash_sha256` | Malware SHA256 hashes |
| `classification.taxonomy` | `classification_taxonomy` | Threat taxonomy |
| `feed.accuracy` | `feed_accuracy` | Feed accuracy rating |

### MHR Integration

The MHR (Malware Hash Registry) integration provides malware reputation scoring based on antivirus detection rates ([processing/cuckoo/processing/pre/mhr.py]()):

```mermaid
graph LR
    subgraph "MHR Integration"
        MHRProcessor["MHRInfoGather<br/>pre/mhr.py"]
        HTTPRequest["HTTP Request<br/>GET /sha256"]
        ScoreEval["Score Evaluation<br/>min_suspicious<br/>min_malicious"]
    end
    
    subgraph "External MHR"
        MHRAPI["MHR API<br/>Antivirus Results"]
    end
    
    subgraph "Cuckoo Processing"
        Signatures["Signature Creation<br/>IOC Generation"]
    end
    
    MHRProcessor --> HTTPRequest
    HTTPRequest --> MHRAPI
    MHRAPI --> ScoreEval
    ScoreEval --> Signatures
```

Sources: [processing/cuckoo/processing/pre/mhr.py:16-97]()

## Processing Pipeline Integration

### Analysis Workflow Integration

Threat intelligence platforms integrate into Cuckoo3's analysis pipeline at specific phases:

```mermaid
graph TB
    subgraph "Analysis Pipeline"
        Submit["File/URL Submission"]
        PrePhase["Pre-Processing Phase"]
        DynPhase["Dynamic Analysis Phase"]
        PostPhase["Post-Processing Phase"]
        ReportPhase["Reporting Phase"]
    end
    
    subgraph "Threat Intel Pre"
        MISPPre["MISP Hash/URL Lookup"]
        IntelMQPre["IntelMQ Hash/URL Lookup"]
        MHRPre["MHR Reputation Check"]
    end
    
    subgraph "Threat Intel Post"
        MISPPost["MISP IOC Lookup"]
        IntelMQPost["IntelMQ IOC Lookup"]
    end
    
    subgraph "Threat Intel Reporting"
        MISPReport["MISP Event Creation"]
        IntelMQReport["IntelMQ Event Submission"]
    end
    
    Submit --> PrePhase
    PrePhase --> DynPhase
    DynPhase --> PostPhase
    PostPhase --> ReportPhase
    
    PrePhase --> MISPPre
    PrePhase --> IntelMQPre
    PrePhase --> MHRPre
    
    PostPhase --> MISPPost
    PostPhase --> IntelMQPost
    
    ReportPhase --> MISPReport
    ReportPhase --> IntelMQReport
```

Sources: [processing/cuckoo/processing/config.py:100-201]()

### Configuration Structure

The threat intelligence platforms are configured through YAML files in the processing configuration:

**MISP Configuration** ([processing/cuckoo/processing/config.py:109-181]()):
- Processing and reporting sections with separate enable flags
- Connection settings (URL, API key, TLS verification, timeout)
- Query parameters (event limits, IDS flags, publish timestamps)
- Event creation settings (distribution, threat level, attributes)

**IntelMQ Configuration** ([processing/cuckoo/processing/config.py:182-202]()):
- Elasticsearch connection settings for querying feeds
- IntelMQ collector API settings for reporting
- Query and event limits
- Feed accuracy and event description settings

**MHR Configuration** ([processing/cuckoo/processing/config.py:100-108]()):
- HTTP authentication and connection settings
- Scoring thresholds for suspicious and malicious ratings

## Data Flow Patterns

### Query Data Flow

The threat intelligence query flow follows a consistent pattern across platforms:

```mermaid
sequenceDiagram
    participant AP as "Analysis Processor"
    participant TI as "Threat Intel Client"
    participant EXT as "External Platform"
    participant ST as "Signature Tracker"
    
    AP->>TI: Initialize with config
    AP->>TI: Query IOCs from analysis
    TI->>EXT: HTTP API Request
    EXT->>TI: Threat intelligence data
    TI->>AP: Parsed events/results
    AP->>ST: Add signatures if threats found
    AP->>AP: Return enriched data
```

Sources: [processing/cuckoo/processing/pre/misp.py:76-93](), [processing/cuckoo/processing/post/intelmq.py:88-98]()

### Reporting Data Flow

The threat intelligence reporting flow creates structured events from analysis results:

```mermaid
sequenceDiagram
    participant RP as "Reporter"
    participant EM as "Event Maker" 
    participant SL as "Safelist"
    participant EXT as "External Platform"
    
    RP->>RP: Check minimum score threshold
    RP->>EM: Create event maker instance
    RP->>SL: Filter IOCs through safelist
    RP->>EM: Add filtered IOCs to event
    RP->>EM: Add signatures and TTPs
    RP->>EM: Add task metadata
    EM->>EXT: Submit event via API
    EXT->>EM: Confirmation response
```

Sources: [processing/cuckoo/processing/reporting/misp.py:122-168](), [processing/cuckoo/processing/reporting/intelmq.py:80-99]()

## Error Handling and Resilience

All threat intelligence integrations implement robust error handling:

- **Connection Verification**: Platforms verify connectivity during initialization ([common/cuckoo/common/intelmq.py:174-183]())
- **Graceful Degradation**: Failed queries log warnings but don't halt analysis ([processing/cuckoo/processing/post/misp.py:153-155]())
- **Plugin Disabling**: Connection failures during init disable the plugin ([processing/cuckoo/processing/pre/misp.py:48-49]())
- **Timeout Handling**: Configurable timeouts prevent hanging requests ([processing/cuckoo/processing/config.py:115]())

The threat intelligence integrations enhance Cuckoo3's analysis capabilities by providing external context for submitted samples and sharing discovered threats with the security community, while maintaining system stability through comprehensive error handling.

Sources: [processing/cuckoo/processing/errors.py](), [processing/cuckoo/processing/abtracts.py]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [processing/cuckoo/processing/abtracts.py](processing/cuckoo/processing/abtracts.py)
- [processing/cuckoo/processing/cfgextr/__init__.py](processing/cuckoo/processing/cfgextr/__init__.py)
- [processing/cuckoo/processing/cfgextr/cfgextr.py](processing/cuckoo/processing/cfgextr/cfgextr.py)
- [processing/cuckoo/processing/cfgextr/emotet.py](processing/cuckoo/processing/cfgextr/emotet.py)
- [processing/cuckoo/processing/post/cfgextr.py](processing/cuckoo/processing/post/cfgextr.py)
- [processing/cuckoo/processing/signatures/pattern.py](processing/cuckoo/processing/signatures/pattern.py)
- [web/cuckoo/web/clientsrc/docs/ui-kit/list.md](web/cuckoo/web/clientsrc/docs/ui-kit/list.md)
- [web/cuckoo/web/clientsrc/sass/_box.sass](web/cuckoo/web/clientsrc/sass/_box.sass)
- [web/cuckoo/web/clientsrc/sass/_column.sass](web/cuckoo/web/clientsrc/sass/_column.sass)
- [web/cuckoo/web/clientsrc/sass/_form.sass](web/cuckoo/web/clientsrc/sass/_form.sass)
- [web/cuckoo/web/clientsrc/sass/_helpers.sass](web/cuckoo/web/clientsrc/sass/_helpers.sass)
- [web/cuckoo/web/clientsrc/sass/_list.sass](web/cuckoo/web/clientsrc/sass/_list.sass)
- [web/cuckoo/web/clientsrc/sass/_table.sass](web/cuckoo/web/clientsrc/sass/_table.sass)
- [web/cuckoo/web/clientsrc/sass/_typography.sass](web/cuckoo/web/clientsrc/sass/_typography.sass)
- [web/cuckoo/web/static/css/ui.css](web/cuckoo/web/static/css/ui.css)

</details>



This guide covers development practices, code organization, and extension points for contributors to Cuckoo3. It focuses on the codebase structure, development workflows, and how to extend core functionality through custom processors, extractors, and UI components.

For system configuration and deployment, see [Configuration](#5). For analysis pipeline internals, see [Analysis Pipeline Deep Dive](#6).

## Development Environment Setup

Cuckoo3 follows a modular package structure with multiple installable components. The development installation process uses the provided installation script to set up all packages in editable mode.

```mermaid
graph TD
    InstallScript["install.sh"] --> Dependencies["External Dependencies<br/>• peepdf<br/>• sflock<br/>• roach<br/>• httpreplay"]
    InstallScript --> Packages["Core Packages<br/>• common<br/>• processing<br/>• machineries<br/>• web<br/>• node<br/>• core"]
    Dependencies --> DevEnv["Development Environment"]
    Packages --> DevEnv
```

The installation script installs packages in a specific order to handle dependencies between components. Each package is installed in editable mode using `pip install -e`, allowing for live code changes during development.

**Sources:** [install.sh:1-26]()

## Web Interface Development

### UI Framework Architecture

Cuckoo3 includes a custom SASS-based UI framework that provides consistent styling and components across the web interface. The framework follows a modular approach with separate files for different UI concerns.

```mermaid
graph TD
    SassSource["SASS Source Files<br/>clientsrc/sass/"] --> Compilation["CSS Compilation"]
    Compilation --> UIStyles["ui.css<br/>Compiled Styles"]
    
    Components["UI Components<br/>• _table.sass<br/>• _form.sass<br/>• _box.sass<br/>• _list.sass<br/>• _typography.sass<br/>• _helpers.sass"] --> SassSource
    
    Variables["_var.sass<br/>Design System"] --> Components
    Documentation["UI Kit Docs<br/>clientsrc/docs/ui-kit/"] --> Components
```

The framework includes several key component categories:

| Component | File | Purpose |
|-----------|------|---------|
| Tables | `_table.sass` | Data display with sorting, striping, responsive features |
| Forms | `_form.sass` | Input controls, validation, inline fields |
| Layout | `_box.sass`, `_column.sass` | Container components, grid system |
| Typography | `_typography.sass` | Text styling, code blocks, error states |
| Lists | `_list.sass` | Various list presentations including tree diagrams |
| Utilities | `_helpers.sass` | Spacing, borders, visibility helpers |

**Sources:** [web/cuckoo/web/static/css/ui.css:1-50](), [web/cuckoo/web/clientsrc/sass/_table.sass:1-20](), [web/cuckoo/web/clientsrc/sass/_form.sass:1-30]()

### Component Development Patterns

The UI framework follows consistent patterns for component development:

```mermaid
graph LR
    BaseClass["Base Component Class"] --> Modifiers["Modifier Classes<br/>• .is-*<br/>• .has-*"]
    BaseClass --> States["State Classes<br/>• .is-active<br/>• .is-disabled"]
    BaseClass --> Responsive["Responsive Variants<br/>• Mobile breakpoints<br/>• Adaptive layouts"]
    
    DarkMode["Dark Mode Support<br/>+dark-mode mixin"] --> BaseClass
    ThemeVariables["Theme Variables<br/>$border, $background"] --> DarkMode
```

Components support theming through SASS mixins and variables, with automatic dark mode variants generated using the `+dark-mode` mixin pattern.

**Sources:** [web/cuckoo/web/clientsrc/sass/_helpers.sass:70-85](), [web/cuckoo/web/clientsrc/sass/_box.sass:40-50]()

## Processing Module Development

### Processor Architecture

The processing system follows an abstract base class pattern where custom processors extend the `Processor` class to implement specific analysis functionality.

```mermaid
graph TD
    ProcessorBase["Processor<br/>abtracts.py"] --> ProcessorImpl["Custom Processors<br/>• ProcMemCfgExtract<br/>• Other processors"]
    
    ProcessorContext["ProcessingContext<br/>• Task information<br/>• Logging interface<br/>• Signature tracker"] --> ProcessorImpl
    
    ProcessorImpl --> Lifecycle["Lifecycle Methods<br/>• init_once()<br/>• init()<br/>• start()<br/>• cleanup()"]
    
    ProcessorImpl --> PluginSystem["Plugin Discovery<br/>enumerate_plugins()"]
```

Key processor attributes and methods:

| Attribute/Method | Purpose |
|------------------|---------|
| `KEY` | Unique identifier for processor output |
| `ORDER` | Execution order relative to other processors |
| `PLATFORMS`, `CATEGORY` | Filtering criteria for processor activation |
| `init_once()` | Class-level initialization, plugin discovery |
| `start()` | Main processing logic |

**Sources:** [processing/cuckoo/processing/abtracts.py:5-42]()

### Configuration Extraction Framework

The configuration extraction system provides a specialized framework for extracting malware configurations from memory dumps.

```mermaid
graph TD
    ConfigExtractor["ConfigExtractor<br/>Base Class"] --> FamilyExtractors["Family-Specific Extractors<br/>• Emotet<br/>• Other families"]
    
    ConfigMemdump["ConfigMemdump<br/>Memory dump parser"] --> FamilyExtractors
    ExtractedConfig["ExtractedConfig<br/>Configuration container"] --> FamilyExtractors
    
    FamilyExtractors --> YaraRules["YARA Rules<br/>Pattern matching"]
    FamilyExtractors --> DataTypes["Data Types<br/>• C2<br/>• Key<br/>• ExtractedDataType"]
    
    ExtractedConfigTracker["ExtractedConfigTracker<br/>Aggregates configurations"] --> ProcessingResult["Processing Results"]
```

The extraction framework supports multiple data types for extracted configurations:

| Data Type | Purpose | Key Attributes |
|-----------|---------|----------------|
| `C2` | Command & control servers | `address`, `ip`, `port`, `domain` |
| `Key` | Cryptographic keys | `keytype`, `value` |
| `ExtractedDataType` | Base for custom types | `KEY`, `TYPE`, `to_dict()` |

**Sources:** [processing/cuckoo/processing/cfgextr/cfgextr.py:87-132](), [processing/cuckoo/processing/cfgextr/emotet.py:12-46]()

### Signature Pattern System

The signature system provides pattern matching capabilities for behavioral analysis using hyperscan for performance.

```mermaid
graph TD
    LoadedSignatures["LoadedSignatures<br/>Pattern management"] --> PatternTypes["Pattern Types<br/>• LoadedPattern<br/>• LoadedIndicatorPattern"]
    
    PatternTypes --> HyperscanDB["Hyperscan Database<br/>Compiled patterns"]
    PatternTypes --> TriggerSystem["Trigger System<br/>Pattern grouping"]
    
    TriggerSystem --> SafelistSystem["Safelist System<br/>False positive filtering"]
    TriggerSystem --> IndicatorSystem["Indicator System<br/>Reusable pattern groups"]
    
    YAMLSignatures["YAML Signature Files"] --> LoadedSignatures
```

The pattern system supports complex trigger logic with safelisting and indicator references for building sophisticated detection rules.

**Sources:** [processing/cuckoo/processing/signatures/pattern.py:33-71](), [processing/cuckoo/processing/signatures/pattern.py:253-310]()

## Core Abstractions and Extension Points

### Reporter System

The reporter system provides hooks for processing results at different stages of analysis.

```mermaid
graph TD
    ReporterBase["Reporter<br/>Base class"] --> StageHandlers["Stage Handlers<br/>• report_identification<br/>• report_pre_analysis<br/>• report_post_analysis"]
    
    ProcessingContext["ProcessingContext"] --> StageHandlers
    StageHandlers --> CustomReporters["Custom Reporters<br/>Result storage/forwarding"]
    
    CustomReporters --> ExternalSystems["External Systems<br/>• Elasticsearch<br/>• MISP<br/>• Custom APIs"]
```

Reporters can implement stage-specific handlers to process results at different points in the analysis pipeline.

**Sources:** [processing/cuckoo/processing/abtracts.py:43-91]()

### Event Processing System

The event processing framework handles behavioral events from analysis VMs through specialized consumers.

```mermaid
graph TD
    LogFileTranslator["LogFileTranslator<br/>Log file parsing"] --> EventStream["Normalized Events"]
    EventConsumer["EventConsumer<br/>Event processing"] --> EventStream
    
    EventStream --> ProcessingPipeline["Processing Pipeline<br/>• Filtering<br/>• Aggregation<br/>• Analysis"]
    
    ProcessingPipeline --> SignatureMatching["Signature Matching<br/>Pattern detection"]
    ProcessingPipeline --> BehaviorAnalysis["Behavior Analysis<br/>Activity correlation"]
```

Event consumers specify which event types they handle and implement the `use_event()` method to process individual events.

**Sources:** [processing/cuckoo/processing/abtracts.py:93-156]()

## Development Workflows

### Adding Custom Processors

1. Create a new processor class extending `Processor`
2. Implement required methods (`start()` at minimum)
3. Set class attributes (`KEY`, `ORDER`, etc.)
4. Add to appropriate package directory
5. Processor discovery happens automatically via plugin enumeration

### Extending the UI Framework

1. Create new SASS component files following naming conventions
2. Import into main stylesheet compilation
3. Follow modifier class patterns (`.is-*`, `.has-*`)
4. Include dark mode support using `+dark-mode` mixin
5. Document components in UI kit documentation

### Creating Configuration Extractors

1. Extend `ConfigExtractor` base class
2. Define `FAMILY` attribute and YARA rules
3. Implement `search()` method for pattern detection
4. Use `ExtractedConfig` to store results
5. Handle `UnexpectedDataError` for robust parsing

The modular architecture allows developers to extend functionality without modifying core components, following established patterns for plugin discovery and lifecycle management.

**Sources:** [processing/cuckoo/processing/post/cfgextr.py:21-28](), [processing/cuckoo/processing/cfgextr/emotet.py:47-66]()