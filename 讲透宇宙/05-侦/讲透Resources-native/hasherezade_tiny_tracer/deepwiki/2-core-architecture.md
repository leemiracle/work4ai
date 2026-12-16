<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PinLocker.h](PinLocker.h)
- [ThreadMapper.cpp](ThreadMapper.cpp)
- [ThreadMapper.h](ThreadMapper.h)
- [TinyTracer.cpp](TinyTracer.cpp)
- [TinyTracer.h](TinyTracer.h)
- [TrackReturns.cpp](TrackReturns.cpp)
- [TrackReturns.h](TrackReturns.h)

</details>



This document describes TinyTracer's core architecture, focusing on the main instrumentation engine, PIN framework integration, and execution flow. For configuration details, see [Configuration and Settings](#4). For monitoring systems, see [Monitoring and Logging](#5). For anti-analysis capabilities, see [Anti-Analysis Systems](#3).

## Overview

TinyTracer's core architecture is built around Intel PIN's dynamic binary instrumentation framework. The main orchestrator coordinates instrumentation callbacks, manages global state, and routes events to specialized monitoring systems. The architecture follows a callback-driven model where PIN invokes registered handlers during target application execution.

## Main Components and Data Flow

```mermaid
graph TB
    subgraph "Intel PIN Framework"
        PIN["PIN Engine"]
        CALLBACKS["PIN Callbacks<br/>ImageLoad<br/>InstrumentInstruction<br/>SyscallEntry/Exit"]
    end
    
    subgraph "TinyTracer Core"
        MAIN["main() function<br/>TinyTracer.cpp"]
        SETTINGS["m_Settings<br/>Settings object"]
        PINFO["pInfo<br/>ProcessInfo object"]
        TRACELOG["traceLog<br/>TraceLog object"]
        DISASM_CACHE["m_disasmCache<br/>DisasmCache object"]
        THREAD_MAPPER["g_ThreadMapper<br/>ThreadMapper object"]
    end
    
    subgraph "Instrumentation Handlers"
        SAVE_TRANSITIONS["SaveTransitions()<br/>Control flow tracking"]
        LOG_INSTRUCTION["LogInstruction()<br/>Disassembly logging"]
        SYSCALL_CALLED["SyscallCalled()<br/>System call monitoring"]
        MONITOR_FUNCTIONS["MonitorFunctionArgs()<br/>API parameter logging"]
    end
    
    subgraph "Specialized Systems"
        ANTI_DEBUG["AntiDbg namespace<br/>Anti-debugging detection"]
        ANTI_VM["AntiVm namespace<br/>Anti-VM detection"]
        RET_TRACKER["RetTracker namespace<br/>Return value tracking"]
    end
    
    PIN --> CALLBACKS
    CALLBACKS --> MAIN
    MAIN --> SETTINGS
    MAIN --> PINFO
    MAIN --> TRACELOG
    MAIN --> DISASM_CACHE
    MAIN --> THREAD_MAPPER
    
    CALLBACKS --> SAVE_TRANSITIONS
    CALLBACKS --> LOG_INSTRUCTION
    CALLBACKS --> SYSCALL_CALLED
    CALLBACKS --> MONITOR_FUNCTIONS
    
    SAVE_TRANSITIONS --> TRACELOG
    LOG_INSTRUCTION --> TRACELOG
    SYSCALL_CALLED --> TRACELOG
    MONITOR_FUNCTIONS --> TRACELOG
    
    SAVE_TRANSITIONS --> ANTI_DEBUG
    SAVE_TRANSITIONS --> ANTI_VM
    SYSCALL_CALLED --> RET_TRACKER
```

**Sources:** [TinyTracer.cpp:1-1562](), [ThreadMapper.h:102-104]()

## Global State Management

The core architecture maintains several global objects that coordinate system behavior:

| Object | Type | Purpose |
|--------|------|---------|
| `m_Settings` | `Settings` | Configuration management and runtime options [TinyTracer.cpp:67]() |
| `pInfo` | `ProcessInfo` | Target process and module information tracking [TinyTracer.cpp:68]() |
| `traceLog` | `TraceLog` | Output logging and trace file management [TinyTracer.cpp:69]() |
| `m_tracedShellc` | `std::set<ADDRINT>` | Tracked shellcode memory regions [TinyTracer.cpp:72]() |
| `g_DisasmTracker` | `DisasmTraceTracker` | Manages thread-specific disassembly tracing [TinyTracer.cpp:130]() |
| `g_ThreadMapper` | `ThreadMapper` | Tracks parent-child thread relationships [ThreadMapper.h:104]() |

**Sources:** [TinyTracer.cpp:67-130](), [ThreadMapper.h:11-104]()

## Main Execution Flow

```mermaid
flowchart TD
    START["main() Entry Point"] --> INIT_PIN["PIN_Init()"]
    INIT_PIN --> LOAD_CONFIG["Load Settings & Configuration"]
    LOAD_CONFIG --> INIT_SYMBOLS["PIN_InitSymbolsAlt()"]
    INIT_SYMBOLS --> REGISTER_CALLBACKS["Register PIN Callbacks"]
    
    REGISTER_CALLBACKS --> IMG_CALLBACK["IMG_AddInstrumentFunction(ImageLoad)"]
    REGISTER_CALLBACKS --> INS_CALLBACK["INS_AddInstrumentFunction(InstrumentInstruction)"]
    REGISTER_CALLBACKS --> SYSCALL_CALLBACKS["PIN_AddSyscallEntry/ExitFunction()"]
    REGISTER_CALLBACKS --> THREAD_CALLBACKS["PIN_AddThreadStart/FiniFunction()"]
    
    IMG_CALLBACK --> START_PROGRAM["PIN_StartProgram()"]
    INS_CALLBACK --> START_PROGRAM
    SYSCALL_CALLBACKS --> START_PROGRAM
    THREAD_CALLBACKS --> START_PROGRAM
    
    START_PROGRAM --> RUNTIME["Runtime Execution"]
    
    subgraph "Runtime Callbacks"
        RUNTIME --> ON_IMAGE_LOAD["ImageLoad() called"]
        RUNTIME --> ON_INSTRUCTION["InstrumentInstruction() called"]
        RUNTIME --> ON_SYSCALL["SyscallCalled() called"]
        RUNTIME --> ON_THREAD["OnThreadStarted() called"]
        
        ON_IMAGE_LOAD --> SETUP_MONITORING["Setup function monitoring"]
        ON_INSTRUCTION --> INSTRUMENT_SPECIFIC["Instrument specific instructions"]
        ON_SYSCALL --> LOG_SYSCALL["Log syscall events"]
        ON_THREAD --> MAP_TID["Map OS TID to PIN TID"]
    end
```

**Sources:** [TinyTracer.cpp:1432-1557](), [ThreadMapper.h:106-113]()

## Instrumentation Registration System

The architecture uses PIN's callback registration system to hook into target application execution. For a deep dive into these callbacks, see [Instrumentation Callbacks](#2.1).

### Core Callback Registration

| PIN Registration Function | TinyTracer Handler | Purpose |
|---------------------------|--------------------|---------|
| `IMG_AddInstrumentFunction` | `ImageLoad()` | Monitors module loads and sets up API hooks [TinyTracer.cpp:1511]() |
| `INS_AddInstrumentFunction` | `InstrumentInstruction()` | Analyzes instructions for transitions or specific opcodes [TinyTracer.cpp:1529]() |
| `PIN_AddSyscallEntryFunction`| `SyscallCalled()` | Monitors system call invocation [TinyTracer.cpp:1544]() |
| `PIN_AddThreadStartFunction` | `OnThreadStarted()` | Maps thread IDs and tracks lineage [ThreadMapper.h:106]() |

**Sources:** [TinyTracer.cpp:1511-1548](), [ThreadMapper.h:102-113]()

## Address Watching and Transition Detection

A core architectural feature is the ability to distinguish between different types of memory regions and track transitions between them. For details on transition logic and shellcode detection, see [Address Monitoring and Events](#2.2).

```mermaid
graph TB
    subgraph "Address Classification"
        CHECK_WATCHED["isWatchedAddress()"]
        MY_MODULE["WatchedType::WATCHED_MY_MODULE"]
        SHELLCODE["WatchedType::WATCHED_SHELLCODE"] 
        NOT_WATCHED["WatchedType::NOT_WATCHED"]
    end
    
    subgraph "Transition Tracking"
        SAVE_TRANS["_SaveTransitions()"]
        LOG_CALL["traceLog.logCall()"]
        LOG_SECTION["traceLog.logSectionChange()"]
    end
    
    CHECK_WATCHED --> MY_MODULE
    CHECK_WATCHED --> SHELLCODE
    CHECK_WATCHED --> NOT_WATCHED
    
    MY_MODULE --> SAVE_TRANS
    SHELLCODE --> SAVE_TRANS
    SAVE_TRANS --> LOG_CALL
    SAVE_TRANS --> LOG_SECTION
```

**Sources:** [TinyTracer.h:12-18](), [TinyTracer.cpp:190-210]()

## Thread and Return Tracking

TinyTracer tracks thread relationships and correlates function calls with their returns using Thread Local Storage (TLS).

*   **Thread Mapping**: The `ThreadMapper` class tracks parent-child relationships, particularly during thread creation via `NtCreateThread` or `RtlCreateUserThread` [ThreadMapper.h:11-98]().
*   **Return Tracking**: The `RetTracker` namespace manages a per-thread `CallStack` to log return values and detect memory modifications after API calls [TrackReturns.cpp:52-78]().

**Sources:** [ThreadMapper.h:11-98](), [TrackReturns.cpp:15-31](), [TrackReturns.cpp:189-213]()

## Thread Safety and Synchronization

The architecture uses a `PinLocker` or `PinDataLock` mechanism to ensure thread-safe access to shared state:

```mermaid
graph TB
    subgraph "Thread Safety Pattern"
        CALLBACK_ENTRY["Callback Function Entry"]
        ACQUIRE_LOCK["PinLocker locker; / PinDataLock dLocker;"]
        CRITICAL_SECTION["Access shared state<br/>Log events<br/>Update global data"]
        AUTO_RELEASE["Automatic lock release<br/>(destructor)"]
    end
    
    CALLBACK_ENTRY --> ACQUIRE_LOCK
    ACQUIRE_LOCK --> CRITICAL_SECTION
    CRITICAL_SECTION --> AUTO_RELEASE
```

`PinLocker` wraps `PIN_LockClient` [PinLocker.h:8-20](), while `PinDataLock` provides granular synchronization for internal structures like `ThreadMapper` [PinLocker.h:24-40]().

**Sources:** [PinLocker.h:8-40](), [ThreadMapper.h:22-38]()

---

