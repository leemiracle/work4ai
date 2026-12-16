<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 5 Backend Analysis System · fetched 2026-11-16 -->

# Backend Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compare/compare.py](src/compare/compare.py)
- [src/helperFunctions/__init__.py](src/helperFunctions/__init__.py)
- [src/helperFunctions/process.py](src/helperFunctions/process.py)
- [src/scheduler/comparison_scheduler.py](src/scheduler/comparison_scheduler.py)
- [src/statistic/analysis_stats.py](src/statistic/analysis_stats.py)
- [src/test/unit/helperFunctions/test_process.py](src/test/unit/helperFunctions/test_process.py)
- [src/test/unit/scheduler/test_analysis.py](src/test/unit/scheduler/test_analysis.py)

</details>



The Backend Analysis System is the core processing component of FACT that handles all firmware analysis tasks. It consists of three main schedulers that work together to unpack, analyze, and compare firmware files. The backend operates as a separate service from the frontend, communicating via Redis-based message queues (InterCom).

This page provides an overview of the backend architecture. For detailed information about specific components, see:
- [Analysis Scheduler](#5.1) - Plugin-based analysis coordination
- [Unpacking System](#5.2) - Firmware extraction and file storage
- [Plugin Framework](#5.3) - Analysis plugin architecture
- [Comparison System](#5.4) - Multi-firmware comparison
- [Process Management](#5.5) - Worker processes and exception handling

## Backend Service Components

The backend service (`start_fact_backend.py`) initializes and manages three primary schedulers:

**Backend Service Architecture**
```mermaid
graph TB
    StartBackend["start_fact_backend.py"]
    
    subgraph Backend["Backend Service"]
        UnpackSched["UnpackingScheduler"]
        AnalysisSched["AnalysisScheduler"]
        CompareSched["ComparisonScheduler"]
        BinarySearch["BinarySearchService"]
    end
    
    subgraph Communication["InterCom System"]
        TaskQueues["Redis Task Queues<br/>analysis_task<br/>compare_task"]
        ResponseQueues["Redis Response Keys"]
    end
    
    subgraph Storage["Storage Layer"]
        FSOrg["FSOrganizer<br/>File storage"]
        BackendDB["BackendDbInterface<br/>Write results"]
    end
    
    StartBackend -->|"initializes"| UnpackSched
    StartBackend -->|"initializes"| AnalysisSched
    StartBackend -->|"initializes"| CompareSched
    StartBackend -->|"initializes"| BinarySearch
    
    TaskQueues -->|"unpacking tasks"| UnpackSched
    TaskQueues -->|"analysis tasks"| AnalysisSched
    TaskQueues -->|"comparison tasks"| CompareSched
    
    UnpackSched -->|"extracted files"| AnalysisSched
    UnpackSched -->|"store binaries"| FSOrg
    AnalysisSched -->|"analysis results"| BackendDB
    AnalysisSched -.->|"results feed"| CompareSched
    CompareSched -->|"comparison results"| BackendDB
```

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:16-33](), [src/compare/compare.py:17-27]()

| Scheduler | Responsibility | Input Queue | Output |
|-----------|---------------|-------------|---------|
| **UnpackingScheduler** | Extracts firmware files using Docker containers, manages file storage | `unpacking_jobs` | Extracted FileObjects → AnalysisScheduler |
| **AnalysisScheduler** | Coordinates plugin-based analysis, manages worker pools | `analysis_jobs` | Analysis results → Database |
| **ComparisonScheduler** | Compares multiple firmware objects using comparison plugins | `compare_jobs` | Comparison results → Database |
| **BinarySearchService** | Executes YARA pattern searches across firmware binaries | `binary_search_jobs` | Search results → Cache |

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:16-20]()

## Process Architecture

All backend schedulers follow a similar multi-process architecture for parallel processing:

**Worker Process Model**
```mermaid
graph TB
    subgraph Scheduler["Scheduler Process"]
        MainThread["Main Thread"]
        InputQ["Input Queue<br/>process_queue"]
        OutputQ["Output Queue<br/>post_analysis_queue"]
    end
    
    subgraph Workers["Worker Pool (ExceptionSafeProcess)"]
        Worker1["Worker Process 1<br/>Analysis-Worker-1"]
        Worker2["Worker Process 2<br/>Analysis-Worker-2"]
        WorkerN["Worker Process N<br/>Analysis-Worker-N"]
    end
    
    subgraph Monitoring["Exception Monitoring"]
        CheckExceptions["check_worker_exceptions()"]
        RestartWorker["Restart Failed Worker"]
    end
    
    MainThread -->|"add job"| InputQ
    InputQ -->|"distribute"| Worker1
    InputQ -->|"distribute"| Worker2
    InputQ -->|"distribute"| WorkerN
    
    Worker1 -->|"result"| OutputQ
    Worker2 -->|"result"| OutputQ
    WorkerN -->|"result"| OutputQ
    
    OutputQ -->|"process result"| MainThread
    
    MainThread -->|"check periodically"| CheckExceptions
    CheckExceptions -->|"exception found"| RestartWorker
    RestartWorker -->|"spawn new"| Workers
```

Sources: [src/helperFunctions/process.py:61-105](), [src/helperFunctions/process.py:147-181](), [src/test/unit/helperFunctions/test_process.py:12-27]()

### ExceptionSafeProcess

The `ExceptionSafeProcess` class extends Python's `multiprocessing.Process` to provide exception handling across process boundaries:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Exception Capture | Uses `Pipe` to send exceptions from subprocess to parent | Allows parent to detect and log subprocess failures |
| Stack Trace Preservation | Serializes full traceback with exception | Enables debugging of worker process crashes |
| Optional Re-raise | Configurable `reraise` parameter | Can suppress exceptions to allow worker restart |
| Graceful Termination | `terminate_process_and_children()` | Recursively stops process trees with SIGTERM then SIGKILL |

The worker monitoring system (`check_worker_exceptions()`) runs periodically to:
1. Check each worker process for exceptions
2. Log the exception and stack trace
3. Terminate the failed worker and its children
4. Optionally restart the worker if `backend.throw_exceptions` is `False`

Sources: [src/helperFunctions/process.py:61-105](), [src/helperFunctions/process.py:147-181](), [src/test/unit/helperFunctions/test_process.py:35-48]()

## Data Flow Through Backend

The complete firmware processing pipeline involves all three schedulers working in sequence:

**Complete Backend Processing Pipeline**
```mermaid
sequenceDiagram
    participant Frontend as "Frontend<br/>(InterCom)"
    participant Redis as "Redis Queues"
    participant Unpack as "UnpackingScheduler"
    participant FSOrg as "FSOrganizer"
    participant Analysis as "AnalysisScheduler"
    participant Plugins as "Analysis Plugins<br/>(Worker Pool)"
    participant Compare as "ComparisonScheduler"
    participant DB as "BackendDbInterface"
    
    Frontend->>Redis: Add firmware upload task
    Redis->>Unpack: Pull unpacking job
    Unpack->>Unpack: Extract with Docker container
    Unpack->>FSOrg: Store binary files
    Unpack->>Analysis: Add extracted files
    
    loop For each file
        Analysis->>Analysis: Check cache/version
        Analysis->>Analysis: Apply whitelist/blacklist
        Analysis->>Analysis: Resolve dependencies
        Analysis->>Plugins: Distribute to plugin workers
        Plugins->>Plugins: Execute analysis
        Plugins->>Analysis: Return results
        Analysis->>DB: Store analysis entry
    end
    
    Analysis->>Redis: Analysis complete
    
    opt Comparison requested
        Frontend->>Redis: Add comparison task
        Redis->>Compare: Pull comparison job
        Compare->>Compare: Execute comparison plugins
        Compare->>DB: Store comparison result
        Compare->>Redis: Comparison complete
    end
```

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:51-78](), [src/compare/compare.py:29-45]()

### Task Queue System

The backend receives work through Redis-based task queues managed by InterCom:

| Queue Name | Producer | Consumer | Content |
|------------|----------|----------|---------|
| `analysis_task` | Frontend (IORoutes) | AnalysisScheduler | Firmware/FileObject UIDs to analyze |
| `compare_task` | Frontend (CompareRoutes) | ComparisonScheduler | Comparison IDs (semicolon-separated UIDs) |
| `binary_search_task` | Frontend (DatabaseRoutes) | BinarySearchService | YARA rules and search parameters |

Results are written back to PostgreSQL via `BackendDbInterface` and become immediately available to the frontend through `FrontEndDbInterface`.

Sources: [src/scheduler/analysis.py](), [src/scheduler/comparison_scheduler.py:43-49]()

## Analysis Workflow

### Job Processing Flow

```mermaid
sequenceDiagram
    participant FS as Frontend Service
    participant S as Scheduler
    participant AS as AnalysisScheduler
    participant P as Plugin
    participant W as Worker
    participant DB as Database
    
    FS->>S: Upload firmware
    S->>AS: Schedule analysis
    loop For each plugin
        AS->>AS: Check dependencies
        AS->>AS: Check blacklist/whitelist
        AS->>P: Add job
        P->>W: Process object
        W->>W: Run analysis
        W->>P: Return result
        P->>AS: Return processed object
        AS->>DB: Store analysis result
    end
    AS->>S: Analysis complete
    S->>FS: Update status
```

Sources: [src/analysis/PluginBase.py:141-156](), [src/analysis/PluginBase.py:157-169](), [src/analysis/PluginBase.py:197-229]()

### Worker Processing

When a worker receives a file to analyze:

1. The worker checks if the plugin dependencies are satisfied
2. If analysis is recursive or the file is at the root level, processing continues
3. The `process_object` method (implemented by the specific plugin) is called
4. Plugin version and timestamp are added to the result
5. Results are sanitized and structured
6. Processed object is put in the output queue

If a timeout or exception occurs during processing, the error is logged and the file is marked as failed for that analysis.

Sources: [src/analysis/PluginBase.py:206-229](), [src/analysis/PluginBase.py:240-248]()

## Plugin Management

### Plugin Discovery and Loading

The Analysis Scheduler discovers and loads plugins at startup:

```mermaid
flowchart TD
    AS["AnalysisScheduler"]
    AS -->|"1. load"| AP["Available Plugins"]
    AS -->|"2. initialize"| PI["Plugin Instances"]
    AS -->|"3. start"| WP["Worker Processes"]
    
    subgraph "Plugin Initialization"
        PI --> Check["Check Required Attributes"]
        Check --> Setup["Additional Setup"]
        Setup --> Start["Start Workers"]
    end
```

Sources: [src/test/unit/scheduler/test_analysis.py:35-42](), [src/analysis/PluginBase.py:80-94](), [src/analysis/PluginBase.py:108-113]()

### Dependencies and Execution Order

Plugins specify dependencies which determine execution order. For example:

```mermaid
flowchart TD
    FT["file_type"]
    FH["file_hashes"]
    SC["software_components"]
    UP["unpacker"]
    
    FT -->|"depends on"| None
    FH -->|"depends on"| FT
    SC -->|"depends on"| FT
    UP -->|"depends on"| FT
    
    subgraph "Execution Order"
        direction LR
        1["1. file_type"] --> 2["2. file_hashes"] 
        1 --> 3["2. unpacker"]
        3 --> 4["3. software_components"]
    end
```

The scheduler ensures that all dependencies are analyzed before a plugin runs. This creates an implicit execution order based on the dependency graph.

Sources: [src/analysis/PluginBase.py:149-152](), [src/test/unit/scheduler/test_analysis.py:142-151]()

## Performance Monitoring

The Analysis System collects performance statistics for each plugin:

- Analysis duration (min, max, mean, median, standard deviation)
- Number of analyses performed
- Success and failure rates

These statistics help identify performance bottlenecks and problematic plugins.

```mermaid
flowchart TD
    AP["Analysis Plugin"]
    AP -->|"tracks"| AS["Analysis Stats"]
    AS -->|"stores"| D["Duration Data"]
    D -->|"calculates"| M["Metrics"]
    
    subgraph "Statistics"
        M --> Min["Minimum Time"]
        M --> Max["Maximum Time"]
        M --> Avg["Average Time"]
        M --> Med["Median Time"]
        M --> SD["Standard Deviation"]
    end
```

Sources: [src/analysis/PluginBase.py:78-93](), [src/analysis/PluginBase.py:230-239](), [src/statistic/analysis_stats.py:15-36]()

## Integration with Frontend

Analysis results are displayed in the web interface, allowing users to:

1. View analysis results
2. Request additional analyses
3. Compare results across firmware versions
4. Generate dependency graphs from analysis data

```mermaid
flowchart TD
    AR["Analysis Results"]
    AR -->|"displayed in"| AV["Analysis View"]
    AR -->|"used for"| DG["Dependency Graph"]
    AR -->|"feeds"| ST["Statistics"]
    
    subgraph "Web Interface"
        AV
        DG
        ST
    end
```

Sources: [src/web_interface/components/dependency_graph.py:10-86](), [src/test/unit/web_interface/test_app_show_analysis.py:46-95](), [src/web_interface/templates/dependency_graph.html:1-91]()

## Error Handling

The Analysis System includes robust error handling:

- Timeouts for analyses that take too long
- Process termination for hung analyses
- Exception capturing and reporting
- Worker process monitoring and restarting
- Result validation

When an error occurs during analysis, the system:
1. Terminates the worker process and its children
2. Logs the error with the stack trace
3. Marks the analysis as failed in the result
4. Optionally restarts the worker process

Sources: [src/analysis/PluginBase.py:240-248](), [src/helperFunctions/process.py:108-116](), [src/helperFunctions/process.py:145-178]()

## Conclusion

The Analysis System is a core component of FACT that provides an extensible framework for firmware analysis. It manages the execution of analysis plugins, handles dependencies between plugins, and ensures efficient processing through parallel worker processes. By providing a common interface for plugins, it allows for easy addition of new analysis capabilities.

---

