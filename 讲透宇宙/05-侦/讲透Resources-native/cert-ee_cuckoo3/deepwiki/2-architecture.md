<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 2 Architecture · fetched 2026-11-16 -->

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

