<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 6 Advanced Process Monitoring · fetched 2026-11-16 -->

# Advanced Process Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/close_watcher.cpp](pd/close_watcher.cpp)
- [pd/pd.vcxproj.filters](pd/pd.vcxproj.filters)

</details>



## Purpose and Scope

The Advanced Process Monitoring system provides sophisticated real-time monitoring and interception of Windows processes, specifically focusing on detecting and handling process termination events. This system enables automatic dumping of process memory just before processes terminate, making it invaluable for malware analysis scenarios where malicious processes attempt to exit before analysis can be completed.

This document covers the high-level architecture and coordination mechanisms of the monitoring system. For detailed information about the core monitoring engine, see [Close Watcher System](#6.1). For low-level process interception mechanisms, see [Termination Hook Engine](#6.2). For process dumping capabilities, see [Process Dumping Engine](#4.2).

## System Overview

The Advanced Process Monitoring system operates as a continuous background service that tracks all running processes on the system and establishes termination monitoring hooks. When a monitored process attempts to terminate, the system intercepts the termination request, performs a complete memory dump of the process, and then allows the termination to proceed.

### Key Capabilities

- **System-wide Process Monitoring**: Continuously tracks all processes using Windows Toolhelp32 APIs
- **Termination Interception**: Hooks `NtTerminateProcess` calls to detect termination attempts
- **Multi-threaded Processing**: Parallel dumping of multiple processes using configurable thread pools
- **Selective Monitoring**: Filters processes based on configurable criteria and exclusion lists
- **Clean Hash Integration**: Leverages the hash database system to skip dumping known clean processes

## Architecture Overview

The monitoring system is built around a multi-layered architecture that separates process discovery, hook management, and dump processing into distinct components.

```mermaid
graph TB
    subgraph "Monitoring Coordination Layer"
        CW["close_watcher"]
        MT["_monitoring_thread"]
        WQ["_work_queue"]
    end
    
    subgraph "Process Discovery"
        PE["Process Enumeration"]
        CTS["CreateToolhelp32Snapshot"]
        P32F["Process32First/Next"]
    end
    
    subgraph "Hook Management"
        HP["hooked_pids (unordered_set)"]
        HPR["hooked_processes (unordered_map)"]
        DP["dump_process instances"]
    end
    
    subgraph "Processing Workers"
        WT1["Worker Thread 1"]
        WT2["Worker Thread 2"]
        WTN["Worker Thread N"]
        DPW["_dump_process_worker_and_close"]
    end
    
    subgraph "Low-Level Interception"
        TMH["terminate_monitor_hook"]
        NTP["NtTerminateProcess Hook"]
        MI["Memory Injection"]
    end
    
    CW --> MT
    MT --> PE
    PE --> CTS
    CTS --> P32F
    
    MT --> HP
    MT --> HPR
    HPR --> DP
    
    DP --> TMH
    TMH --> NTP
    TMH --> MI
    
    MT --> WQ
    WQ --> WT1
    WQ --> WT2
    WQ --> WTN
    WT1 --> DPW
    WT2 --> DPW
    WTN --> DPW
```

Sources: [pd/close_watcher.cpp:1-175]()

## Process Monitoring Workflow

The monitoring system follows a continuous cycle of process discovery, hook establishment, termination detection, and dump processing.

```mermaid
graph TD
    subgraph "Main Monitoring Loop"
        START["start_monitor()"]
        ENUM["Process Enumeration"]
        CHECK["Check New Processes"]
        HOOK["Establish Hooks"]
        WAIT["monitor_close_is_waiting()"]
        QUEUE["Add to Work Queue"]
    end
    
    subgraph "Hook Establishment"
        DP_NEW["new dump_process()"]
        MCS["monitor_close_start()"]
        TRACK["Add to hooked_processes"]
    end
    
    subgraph "Termination Detection"
        TERM_INT["Termination Intercepted"]
        SUSPEND["Process Suspended"]
        SIGNAL["Signal Ready for Dump"]
    end
    
    subgraph "Dump Processing"
        POP["_work_queue.pop()"]
        DUMP["monitor_close_dump_and_resume()"]
        RESUME["Process Resumed & Terminated"]
        CLEANUP["Delete dump_process"]
    end
    
    START --> ENUM
    ENUM --> CHECK
    CHECK --> HOOK
    HOOK --> DP_NEW
    DP_NEW --> MCS
    MCS --> TRACK
    
    TRACK --> WAIT
    WAIT --> TERM_INT
    TERM_INT --> SUSPEND
    SUSPEND --> SIGNAL
    SIGNAL --> QUEUE
    
    QUEUE --> POP
    POP --> DUMP
    DUMP --> RESUME
    RESUME --> CLEANUP
    
    WAIT --> |"Sleep(10), Continue Loop"| ENUM
```

Sources: [pd/close_watcher.cpp:44-144](), [pd/close_watcher.cpp:147-168]()

## Threading Architecture

The system employs a multi-threaded architecture to handle concurrent process monitoring and dumping operations efficiently.

### Thread Structure

| Thread Type | Count | Purpose | Implementation |
|-------------|-------|---------|----------------|
| Monitoring Thread | 1 | Process enumeration and hook management | `_monitor_dump_on_close()` |
| Worker Threads | Configurable | Parallel process dumping | `_dump_process_worker_and_close()` |

### Work Queue System

The `work_queue` template class provides thread-safe coordination between the monitoring thread and worker threads:

```mermaid
graph LR
    subgraph "Producer (Monitoring Thread)"
        DETECT["Process Close Detected"]
        PUSH["_work_queue.push(dump_process*)"]
    end
    
    subgraph "Work Queue"
        WQ["work_queue<dump_process*>"]
        MUTEX["Thread-Safe Operations"]
    end
    
    subgraph "Consumers (Worker Threads)"
        POP1["Worker 1: _work_queue.pop()"]
        POP2["Worker 2: _work_queue.pop()"]
        POPN["Worker N: _work_queue.pop()"]
    end
    
    DETECT --> PUSH
    PUSH --> WQ
    WQ --> MUTEX
    MUTEX --> POP1
    MUTEX --> POP2
    MUTEX --> POPN
```

Sources: [pd/close_watcher.cpp:50-56](), [pd/close_watcher.cpp:109](), [pd/close_watcher.cpp:151-167]()

## Key Data Structures

The monitoring system maintains several critical data structures for tracking process state and managing operations:

### Process Tracking Collections

- **`hooked_pids`** (`unordered_set<DWORD>`): Fast lookup set containing process IDs that have been hooked
- **`hooked_processes`** (`unordered_map<DWORD, dump_process*>`): Maps process IDs to their corresponding `dump_process` management objects

### Configuration Integration

The system integrates with the global configuration through the `PD_OPTIONS` structure:

- **`NumberOfThreads`**: Controls the size of the worker thread pool
- Process filtering options and exclusion criteria
- Hash database references for clean file filtering

Sources: [pd/close_watcher.cpp:47-48](), [pd/close_watcher.cpp:5-11]()

## Process Selection and Filtering

The monitoring system implements intelligent process selection to avoid hooking system-critical processes and focus on potentially interesting targets.

### Exclusion Criteria

- **Self-exclusion**: Skips the current Process Dump process using `GetCurrentProcessId()`
- **System process protection**: Excludes `csrss.exe` to prevent system instability
- **Already hooked**: Uses `hooked_pids.count()` to prevent duplicate hooks

### Dynamic Process Discovery

The system uses Windows Toolhelp32 APIs for continuous process discovery:

```mermaid
graph TD
    CTS["CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)"]
    P32F["Process32First(snapshot, &entry)"]
    P32N["Process32Next(snapshot, &entry)"]
    CHECK["Filter & Hook Check"]
    HOOK["Establish Hook"]
    CLOSE["CloseHandle(snapshot)"]
    
    CTS --> P32F
    P32F --> P32N
    P32N --> CHECK
    CHECK --> HOOK
    CHECK --> P32N
    P32N --> CLOSE
    HOOK --> P32N
```

Sources: [pd/close_watcher.cpp:59-97]()

## Integration with Core Systems

The Advanced Process Monitoring system integrates closely with other core components:

- **Hash Database System**: Uses `pe_hash_database*` for filtering known clean processes
- **Process Dumping Engine**: Creates and manages `dump_process` instances for each monitored process
- **Termination Hook Engine**: Leverages low-level hooking mechanisms for termination detection

The system serves as the orchestration layer that coordinates these subsystems to provide comprehensive process monitoring capabilities for malware analysis scenarios.

Sources: [pd/close_watcher.cpp:5-8](), [pd/close_watcher.cpp:82-91]()

---

