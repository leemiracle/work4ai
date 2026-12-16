<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 6 Analysis Pipeline Deep Dive · fetched 2026-11-16 -->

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

