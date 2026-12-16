# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FuncWatch.h](FuncWatch.h)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [TinyTracer.cpp](TinyTracer.cpp)

</details>



## Purpose and Scope

TinyTracer is a dynamic binary instrumentation (DBI) tool built on the Intel PIN framework, designed for high-fidelity runtime analysis of Windows and Linux executables. It is primarily utilized for malware analysis and reverse engineering, providing visibility into program behavior without the overhead of a full debugger or the limitations of static analysis.

TinyTracer specializes in monitoring API calls, system calls, instruction execution, and detecting anti-analysis techniques used by evasive malware. It generates structured reports in a `.tag` format, which can be imported into disassemblers like IDA Pro or Ghidra to map dynamic behavior back to static code.

Sources: [README.md:1-19](), [TinyTracer.cpp:1-6]()

## Core Architecture and PIN Integration

TinyTracer operates as a "Pin Tool," a DLL or shared object that is injected into a target process by the PIN engine. The main orchestrator, defined in `TinyTracer.cpp`, coordinates instrumentation through PIN's callback mechanism.

### TinyTracer System Architecture

```mermaid
graph TB
    subgraph PIN_FRAMEWORK["Intel PIN Framework"]
        PIN_ENGINE["PIN Engine"]
        PIN_CALLBACKS["PIN Callbacks"]
    end
    
    subgraph CORE_SYSTEMS["TinyTracer Core Systems"]
        MAIN["TinyTracer.cpp<br/>Main Orchestrator"]
        SETTINGS["Settings m_Settings"]
        TRACELOG["TraceLog traceLog"]
        P_INFO["ProcessInfo pInfo"]
    end
    
    subgraph MONITORING["Monitoring Components"]
        WATCHED_ADDR["isWatchedAddress()"]
        FUNC_WATCH["FuncWatchList<br/>watchedFuncs"]
        DISASM_TRACK["DisasmTraceTracker<br/>g_DisasmTracker"]
    end
    
    subgraph EVASION_SYS["Evasion Systems"]
        ANTIDBG["AntiDebug (Windows)"]
        ANTIVM["AntiVm (Windows)"]
    end
    
    PIN_ENGINE --> PIN_CALLBACKS
    PIN_CALLBACKS --> MAIN
    
    MAIN --> SETTINGS
    MAIN --> TRACELOG
    MAIN --> P_INFO
    MAIN --> WATCHED_ADDR
    MAIN --> FUNC_WATCH
    
    WATCHED_ADDR --> DISASM_TRACK
    MAIN --> ANTIDBG
    MAIN --> ANTIVM
```
Sources: [TinyTracer.cpp:67-72](), [TinyTracer.cpp:130-130](), [TinyTracer.cpp:43-49]()

## Key Capabilities and Monitoring Types

TinyTracer provides comprehensive runtime monitoring across several dimensions of execution:

| Monitoring Category | Specific Capabilities | Code Entity |
|---------------------|----------------------|-------------|
| **API Tracing** | Logs function names and parameters | `_LogFunctionArgs` |
| **Syscall Monitoring** | Tracks inline system calls and IDs | `WSyscallInfo` |
| **Section Transitions** | Detects jumps between PE/ELF sections | `_SaveTransitions` |
| **Shellcode Following** | Tracks execution in non-module memory | `m_tracedShellc` |
| **Disassembly Trace** | Full instruction logging for code regions | `DisasmTraceTracker` |
| **Anti-Analysis** | Evasion of RDTSC, CPUID, and Debug checks | `AntiDebug`, `AntiVm` |

The tool classifies memory regions using the `WatchedType` enumeration to determine the level of instrumentation required:

```mermaid
graph LR
    ADDR["Target Address"] --> CLASSIFY["isWatchedAddress()"]
    
    CLASSIFY --> NOT_WATCHED["WatchedType::NOT_WATCHED"]
    CLASSIFY --> WATCHED_MY["WatchedType::WATCHED_MY_MODULE"]
    CLASSIFY --> WATCHED_SC["WatchedType::WATCHED_SHELLCODE"]
    
    WATCHED_MY --> TRACE["Instrumentation Active"]
    WATCHED_SC --> TRACE
    TRACE --> LOG["TraceLog::logLine"]
```
Sources: [TinyTracer.cpp:190-210](), [TinyTracer.cpp:175-188](), [README.md:11-17]()

## Data Flow and Instrumentation Pipeline

TinyTracer's instrumentation follows a pipeline from raw CPU events to structured logs.

```mermaid
flowchart TD
    subgraph EXECUTION["Process Execution"]
        INSTR["Instruction"]
        IMG["Image Load"]
        SYS["Syscall"]
    end
    
    subgraph INSTRUMENTATION["PIN Instrumentation Pipeline"]
        CB_INSTR["InstrumentInstruction"]
        CB_IMG["ImageLoad"]
        CB_SYS["SyscallCalled"]
    end
    
    subgraph PROCESSING["TinyTracer Logic"]
        WATCH_CHECK["isWatchedAddress()"]
        CACHE_CHECK["DisasmCache::get"]
        ARG_LOG["_LogFunctionArgs"]
    end
    
    subgraph OUTPUT["Logging"]
        TLOG["TraceLog"]
        TAG[".tag File"]
    end
    
    INSTR --> CB_INSTR
    IMG --> CB_IMG
    SYS --> CB_SYS
    
    CB_INSTR --> WATCH_CHECK
    CB_INSTR --> CACHE_CHECK
    CB_IMG --> WATCH_CHECK
    CB_SYS --> ARG_LOG
    
    WATCH_CHECK --> TLOG
    CACHE_CHECK --> TLOG
    ARG_LOG --> TLOG
    TLOG --> TAG
```
Sources: [TinyTracer.cpp:157-157](), [TinyTracer.cpp:77-128](), [README.md:21-39]()

## Configuration and Settings Architecture

TinyTracer uses a global `Settings` object initialized via command-line "Knobs" and `.ini` files.

*   **Global Settings**: Managed by `m_Settings` [TinyTracer.cpp:67]().
*   **Watch Lists**: Managed by `FuncWatchList` for tracking specific APIs [FuncWatch.h:176-181]().
*   **Exclusion Lists**: Managed by `FuncList` to reduce noise [FuncWatch.h:84-115]().

```mermaid
graph TB
    subgraph INPUTS["Configuration Inputs"]
        KNOBS["KNOB Command Line"]
        INI["TinyTracer.ini"]
        WATCH_FILE["params.txt / func.csv"]
    end
    
    subgraph PARSING["Settings Engine"]
        SET_CLASS["Settings Class"]
        FWATCH_CLASS["FuncWatchList"]
    end
    
    KNOBS --> SET_CLASS
    INI --> SET_CLASS
    WATCH_FILE --> FWATCH_CLASS
    
    SET_CLASS --> MAIN_LOGIC["TinyTracer Instrumentation"]
    FWATCH_CLASS --> MAIN_LOGIC
```
Sources: [TinyTracer.cpp:135-152](), [TinyTracer.cpp:55-60]()

## Output Format and Integration

The primary output is the `.tag` file, a semicolon-delimited text file mapping Relative Virtual Addresses (RVA) to events.

**Format:** `RVA;traced event` [README.md:24]()

This format allows TinyTracer to remain lightweight while providing sufficient data for external tools to reconstruct the execution flow. The `TraceLog` class ensures thread-safe writing to this file [TinyTracer.cpp:69]().

## Platform Support

TinyTracer is cross-platform but features Windows-specific enhancements:
*   **Windows**: Full support for API parameter tracing, anti-debug, and anti-VM evasion [TinyTracer.cpp:38-53]().
*   **Linux**: Core tracing and syscall monitoring via `tiny_runner.sh` and Linux-specific syscall tables [README.md:45]().

Sources: [README.md:41-47](), [TinyTracer.cpp:38-41]()

---

# Page: Core Architecture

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

# Page: Instrumentation Callbacks

# Instrumentation Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModuleInfo.cpp](ModuleInfo.cpp)
- [ModuleInfo.h](ModuleInfo.h)
- [ProcessInfo.cpp](ProcessInfo.cpp)
- [ProcessInfo.h](ProcessInfo.h)
- [TinyTracer.cpp](TinyTracer.cpp)

</details>



This document covers TinyTracer's instrumentation callback system, which implements the core dynamic binary instrumentation interface with Intel PIN. These callbacks enable TinyTracer to monitor and intercept program execution at multiple levels including instruction execution, function calls, system calls, and module loading events.

For information about the specific monitoring and logging functionality triggered by these callbacks, see [Trace Logging System](5.1). For details about anti-analysis detection that occurs within these callbacks, see [Anti-Analysis Systems](3).

## Overview

TinyTracer's instrumentation callbacks form the foundation of its dynamic analysis capabilities. The callback system registers handler functions with Intel PIN that are triggered at specific execution events. These callbacks implement the core monitoring logic that enables function tracing, shellcode detection, anti-analysis monitoring, and comprehensive program behavior logging.

**Callback Registration Architecture**

```mermaid
graph TD
    main["main()"] --> IMG_AddInstrumentFunction["IMG_AddInstrumentFunction(ImageLoad)"]
    main --> INS_AddInstrumentFunction["INS_AddInstrumentFunction(InstrumentInstruction)"]
    main --> PIN_AddSyscallEntryFunction["PIN_AddSyscallEntryFunction(SyscallCalled)"]
    main --> PIN_AddSyscallExitFunction["PIN_AddSyscallExitFunction(SyscallCalledAfter)"]
    main --> PIN_AddContextChangeFunction["PIN_AddContextChangeFunction(OnCtxChange)"]
    main --> PIN_AddThreadStartFunction["PIN_AddThreadStartFunction(ThreadStart)"]
    main --> PIN_AddFollowChildProcessFunction["PIN_AddFollowChildProcessFunction(FollowChild)"]
    main --> PIN_AddFiniFunction["PIN_AddFiniFunction(Fini)"]
    
    IMG_AddInstrumentFunction --> ImageLoad["ImageLoad()"]
    INS_AddInstrumentFunction --> InstrumentInstruction["InstrumentInstruction()"]
    PIN_AddSyscallEntryFunction --> SyscallCalled["SyscallCalled()"]
    PIN_AddSyscallExitFunction --> SyscallCalledAfter["SyscallCalledAfter()"]
    PIN_AddContextChangeFunction --> OnCtxChange["OnCtxChange()"]
    PIN_AddThreadStartFunction --> ThreadStart["ThreadStart()"]
    PIN_AddFollowChildProcessFunction --> FollowChild["FollowChild()"]
    PIN_AddFiniFunction --> Fini["Fini()"]
```

Sources: [TinyTracer.cpp:1510-1552]()

## PIN Callback Registration

The `main` function registers all instrumentation callbacks with the Intel PIN framework during initialization. Each callback type serves a specific monitoring purpose and is conditionally registered based on configuration settings.

| Callback Function | PIN Registration Function | Purpose |
|---|---|---|
| `ImageLoad` | `IMG_AddInstrumentFunction` | Monitor module loading and set up function hooks |
| `InstrumentInstruction` | `INS_AddInstrumentFunction` | Instrument individual instructions for monitoring |
| `SyscallCalled` | `PIN_AddSyscallEntryFunction` | Monitor system call entry points |
| `SyscallCalledAfter` | `PIN_AddSyscallExitFunction` | Monitor system call return values |
| `OnCtxChange` | `PIN_AddContextChangeFunction` | Track execution context changes |
| `ThreadStart` | `PIN_AddThreadStartFunction` | Initialize per-thread tracking |
| `FollowChild` | `PIN_AddFollowChildProcessFunction` | Handle child process creation |
| `Fini` | `PIN_AddFiniFunction` | Cleanup and final logging |

Sources: [TinyTracer.cpp:1510-1552]()

## Image Loading Callbacks

The `ImageLoad` callback is triggered whenever a new module (DLL or executable) is loaded into the process. This callback performs several critical initialization tasks for each loaded module.

**ImageLoad Callback Flow**

```mermaid
graph TD
    ImageLoad["ImageLoad(IMG Image, VOID *v)"] --> addModule["pInfo.addModule(Image)"]
    ImageLoad --> funcWatch["Monitor Function Arguments"]
    ImageLoad --> hookSleep["Hook Sleep Functions"]
    ImageLoad --> antiDebug["AntiDbg::MonitorAntiDbgFunctions"]
    ImageLoad --> antiVm["AntiVm::MonitorAntiVmFunctions"]
    
    addModule --> isMyImg["ProcessInfo::isMyImg(Image)"]
    isMyImg --> addModuleSections["ProcessInfo::addModuleSections(Image, ImageBase)"]
    
    funcWatch --> findDll["Find matching DLL name"]
    findDll --> MonitorFunctionArgs["MonitorFunctionArgs()"]
    
    hookSleep --> findNtdll["Find ntdll.dll"]
    findNtdll --> HookNtDelayExecution["Hook NtDelayExecution"]
```

The callback performs these key operations:
- **Module Registration**: Adds the module to `pInfo` (an instance of `ProcessInfo`) for tracking [TinyTracer.cpp:1307]().
- **Function Monitoring Setup**: Configures argument logging for watched functions via `MonitorFunctionArgs` [TinyTracer.cpp:1308-1313]().
- **Sleep Hook Installation**: Patches `NtDelayExecution` to control sleep behavior [TinyTracer.cpp:1314-1328]().
- **Anti-Analysis Monitoring**: Sets up detection for anti-debugging and anti-VM functions via `AntiDbg::MonitorAntiDbgFunctions` and `AntiVm::MonitorAntiVmFunctions` [TinyTracer.cpp:1329-1342]().

Sources: [TinyTracer.cpp:1303-1343](), [ProcessInfo.cpp:54-66](), [ProcessInfo.h:37-60]()

## Instruction Instrumentation Callbacks

The `InstrumentInstruction` callback examines each instruction and selectively instruments it based on the instruction type and monitoring requirements. This is the most performance-critical callback as it processes every instruction.

**Instruction Instrumentation Decision Tree**

```mermaid
graph TD
    InstrumentInstruction["InstrumentInstruction(INS ins, VOID *v)"] --> returnTrack["Return Value Tracking"]
    InstrumentInstruction --> moduleCheck["Check if in watched module"]
    InstrumentInstruction --> controlFlow["Control Flow Analysis"]
    InstrumentInstruction --> specialInst["Special Instruction Handling"]
    
    returnTrack --> CheckIfFunctionReturned["Insert CheckIfFunctionReturned callback"]
    
    moduleCheck --> disasm["Disassembly Logging"]
    disasm --> LogInstruction["Insert LogInstruction callback"]
    
    controlFlow --> farJump["Far Jump/Call Detection"]
    controlFlow --> indirect["Indirect Control Flow"]
    farJump --> SaveHeavensGateTransitions["Insert SaveHeavensGateTransitions callback"]
    indirect --> SaveTransitions["Insert SaveTransitions callback"]
    
    specialInst --> cpuid["CPUID Instruction"]
    specialInst --> interrupt["Interrupt Instruction"]
    specialInst --> rdtsc["RDTSC Instruction"]
    specialInst --> memRead["Memory Read Operations"]
    
    cpuid --> CpuidCalled["Insert CpuidCalled callback"]
    interrupt --> InterruptCalled["Insert InterruptCalled callback"]
    rdtsc --> RdtscCalled["Insert RdtscCalled callback"]
    memRead --> WatchMemoryAccess["Insert AntiDbg::WatchMemoryAccess callback"]
```

Key instrumentation categories:

- **Return Tracking**: Monitors function returns using `RetTracker::HandleFunctionReturn` when `logReturn` is enabled [TinyTracer.cpp:1103-1110]().
- **Disassembly Logging**: Captures instruction disassembly for trace output using `LogInstruction` [TinyTracer.cpp:1120-1132]().
- **Control Flow Monitoring**: Tracks jumps, calls, and transitions between code sections using `SaveTransitions` and `SaveHeavensGateTransitions` [TinyTracer.cpp:1154-1165]().
- **Anti-Analysis Detection**: Instruments suspicious instructions like `CPUID`, interrupts, and memory access patterns [TinyTracer.cpp:1181-1280]().

Sources: [TinyTracer.cpp:1101-1281](), [TrackReturns.h:20-25]()

## System Call Monitoring Callbacks

TinyTracer implements comprehensive system call monitoring through entry and exit callbacks that track syscall numbers, arguments, and return values.

**System Call Monitoring Flow**

```mermaid
graph TD
    syscallEntry["SyscallCalled(THREADID tid, CONTEXT* ctxt, SYSCALL_STANDARD std)"] --> fetchData["_fetchSyscallData()"]
    fetchData --> watchCheck["Check if address is watched"]
    watchCheck --> syscallNum["Extract syscall number"]
    syscallNum --> storeTid["Store syscall info by thread ID"]
    storeTid --> logSyscall["Log syscall entry"]
    storeTid --> argCheck["Check if arguments should be logged"]
    argCheck --> LogSyscallsArgs["LogSyscallsArgs()"]
    
    syscallExit["SyscallCalledAfter(THREADID tid, CONTEXT* ctxt, SYSCALL_STANDARD std)"] --> retrieveInfo["Retrieve stored syscall info"]
    retrieveInfo --> saveReturn["SaveReturnValue()"]
    retrieveInfo --> antiVmExit["AntiVm::MonitorSyscallExit()"]
    
    logSyscall --> traceLogSyscall["traceLog.logSyscall()"]
    LogSyscallsArgs --> _LogFunctionArgs["_LogFunctionArgs()"]
```

The syscall monitoring system:

- **Entry Processing**: Captures syscall number via `PIN_GetSyscallNumber`, validates calling context, and logs entry [TinyTracer.cpp:744-817]().
- **Argument Logging**: Dumps syscall parameters for watched functions using `LogSyscallsArgs` [TinyTracer.cpp:644-683]().
- **Thread Tracking**: Maintains per-thread syscall state using the `syscallFromThread` map [TinyTracer.cpp:742-763]().
- **Exit Processing**: Records return values using `SaveReturnValue` and triggers anti-VM exit monitoring via `AntiVm::MonitorSyscallExit` [TinyTracer.cpp:819-848]().

Sources: [TinyTracer.cpp:744-848](), [TinyTracer.cpp:644-683](), [TinyTracer.cpp:742]()

## Thread and Context Callbacks

Additional callbacks handle thread lifecycle events and execution context changes that are critical for comprehensive monitoring.

**Thread and Context Callback Integration**

```mermaid
graph TD
    ThreadStart["ThreadStart(THREADID tid, CONTEXT* ctxt)"] --> InitTracker["RetTracker::InitTrackerForThread(tid)"]
    
    OnCtxChange["OnCtxChange(THREADID tid, CONTEXT_CHANGE_REASON reason)"] --> getAddresses["Extract from/to addresses"]
    getAddresses --> _SaveTransitions["_SaveTransitions(addrFrom, addrTo, FALSE)"]
    
    Fini["Fini(INT32 code, VOID* v)"] --> LogAllTracked["RetTracker::LogAllTrackedCalls()"]
    
    FollowChild["FollowChild(CHILD_PROCESS childProcess)"] --> checkSetting["Check followChildprocesses setting"]
    checkSetting --> buildArgs["Build PIN command line arguments"]
    buildArgs --> SetPinCommandLine["CHILD_PROCESS_SetPinCommandLine()"]
```

Callback responsibilities:

- **ThreadStart**: Initializes return value tracking for new threads via `RetTracker::InitTrackerForThread` [TinyTracer.cpp:146-150]().
- **OnCtxChange**: Monitors execution context switches (like exceptions or system calls) and saves transitions using `_SaveTransitions` [TinyTracer.cpp:1345-1359]().
- **Fini**: Performs cleanup and logs remaining tracked function calls via `RetTracker::LogAllTrackedCalls` [TinyTracer.cpp:152-156]().
- **FollowChild**: Configures child process instrumentation with same settings using `CHILD_PROCESS_SetPinCommandLine` [TinyTracer.cpp:1361-1407]().

Sources: [TinyTracer.cpp:146-156](), [TinyTracer.cpp:1345-1407]()

## Callback Execution Data Flow

The instrumentation callbacks work together to provide comprehensive program monitoring through a coordinated data flow system.

**Callback Data Flow and Interactions**

```mermaid
graph TD
    target["Target Application Execution"] --> pinEngine["Intel PIN Engine"]
    
    pinEngine --> imgLoad["ImageLoad Callback"]
    pinEngine --> insInstr["InstrumentInstruction Callback"]
    pinEngine --> syscallEnt["SyscallCalled Callback"]
    pinEngine --> syscallExt["SyscallCalledAfter Callback"]
    
    imgLoad --> pInfo["ProcessInfo System"]
    imgLoad --> funcWatch["Function Watch Setup"]
    
    insInstr --> logInst["Instruction Logging"]
    insInstr --> transition["Transition Tracking"]
    insInstr --> antiAnalysis["Anti-Analysis Detection"]
    
    syscallEnt --> syscallLog["Syscall Logging"]
    syscallExt --> retTrack["Return Value Tracking"]
    
    pInfo --> traceLog["TraceLog System"]
    funcWatch --> traceLog
    logInst --> traceLog
    transition --> traceLog
    antiAnalysis --> traceLog
    syscallLog --> traceLog
    retTrack --> traceLog
    
    traceLog --> output["Tag File Output"]
```

The callback system maintains several shared data structures:

- **ProcessInfo (`pInfo`)**: Tracks loaded modules and sections [ProcessInfo.h:8-72]().
- **TraceLog (`traceLog`)**: Centralized logging system for all trace output [TinyTracer.cpp:69]().
- **Settings (`m_Settings`)**: Configuration affecting callback behavior [TinyTracer.cpp:67]().
- **Thread-specific state**: Per-thread tracking for syscalls via `syscallFromThread` and return values via `RetTracker` [TinyTracer.cpp:742]().

Sources: [TinyTracer.cpp:67-70](), [TinyTracer.cpp:742](), [ProcessInfo.h:8-72]()

---

# Page: Address Monitoring and Events

# Address Monitoring and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModuleInfo.cpp](ModuleInfo.cpp)
- [ModuleInfo.h](ModuleInfo.h)
- [ProcessInfo.cpp](ProcessInfo.cpp)
- [ProcessInfo.h](ProcessInfo.h)
- [TinyTracer.cpp](TinyTracer.cpp)

</details>



This section covers TinyTracer's address watching system, shellcode detection capabilities, and transition tracking between different code sections. This forms the foundation for determining which memory regions and code transitions should be monitored and logged. For function-specific monitoring details, see [Function Call Monitoring](#5.2). For anti-analysis address monitoring, see [Anti-Analysis Systems](#3).

## Address Classification System

TinyTracer classifies every address into distinct categories to determine monitoring behavior. The core classification function `isWatchedAddress()` returns a `WatchedType` enum value that drives all subsequent monitoring decisions.

```mermaid
graph TD
    subgraph "Address Classification Pipeline"
        INPUT["Address (ADDRINT)"]
        UNKNOWN_CHECK{"Address == UNKNOWN_ADDR?"}
        FIND_MODULE["IMG_FindByAddress()"]
        IS_MY_MODULE{"pInfo.isMyAddress(Address)"}
        IS_SHELLCODE{"!IMG_Valid(currModule) && followShellcode?"}
        TRACED_SHELLC_CHECK{"isInTracedShellc(Address)"}
        
        WATCHED_MY["WatchedType::WATCHED_MY_MODULE"]
        WATCHED_SHELL["WatchedType::WATCHED_SHELLCODE"] 
        NOT_WATCHED["WatchedType::NOT_WATCHED"]
    end
    
    INPUT --> UNKNOWN_CHECK
    UNKNOWN_CHECK -- "Yes" --> NOT_WATCHED
    UNKNOWN_CHECK -- "No" --> FIND_MODULE
    FIND_MODULE --> IS_MY_MODULE
    IS_MY_MODULE -- "Yes" --> WATCHED_MY
    IS_MY_MODULE -- "No" --> IS_SHELLCODE
    IS_SHELLCODE -- "No" --> NOT_WATCHED
    IS_SHELLCODE -- "Yes, SHELLC_FOLLOW_ANY" --> WATCHED_SHELL
    IS_SHELLCODE -- "Yes, Other" --> TRACED_SHELLC_CHECK
    TRACED_SHELLC_CHECK -- "Yes" --> WATCHED_SHELL
    TRACED_SHELLC_CHECK -- "No" --> NOT_WATCHED
```

Sources: [TinyTracer.cpp:190-210](), [ProcessInfo.cpp:37-51]()

The classification depends on three key factors:

| Classification | Criteria | Purpose |
|----------------|----------|---------|
| `WATCHED_MY_MODULE` | Address belongs to the main traced module | Monitor primary application code |
| `WATCHED_SHELLCODE` | Address in unmapped memory regions being followed | Track dynamically generated code |
| `NOT_WATCHED` | Address in system modules or excluded regions | Ignore system/library code |

The `m_tracedShellc` set maintains a collection of shellcode region base addresses that have been discovered during execution.

Sources: [TinyTracer.cpp:72](), [TinyTracer.cpp:175-188]()

## Shellcode Detection and Tracking

TinyTracer implements shellcode detection by monitoring transitions to unmapped memory regions. When execution flows from the traced module to an address not backed by a valid PE image, it triggers shellcode detection logic.

```mermaid
graph TD
    subgraph "Shellcode Detection Flow"
        TRANSITION["Code Transition Detected"]
        TARGET_CHECK{"IMG_Valid(targetModule)?"}
        FROM_WATCHED{"fromWType == WATCHED_MY_MODULE?"}
        QUERY_BASE["query_region_base(addrTo)"]
        ADD_SHELLC["m_tracedShellc.insert(pageTo)"]
        LOG_CALL["traceLog.logCall(0, RvaFrom, pageTo, addrTo)"]
        
        FOLLOW_MODE{"m_Settings.followShellcode"}
        RECURSIVE_ADD["Add to m_tracedShellc for recursive following"]
        
        SHELLC_TRANS{"Log shellcode transitions?"}
        LOG_SHELLC_TRANS["traceLog.logCall(base, RvaFrom, pageTo, addrTo)"]
    end
    
    TRANSITION --> FROM_WATCHED
    FROM_WATCHED -- "Yes" --> TARGET_CHECK
    TARGET_CHECK -- "No" --> QUERY_BASE
    QUERY_BASE --> ADD_SHELLC
    ADD_SHELLC --> LOG_CALL
    
    FROM_WATCHED -- "shellcode-to-shellcode" --> FOLLOW_MODE
    FOLLOW_MODE -- "SHELLC_FOLLOW_RECURSIVE" --> RECURSIVE_ADD
    FOLLOW_MODE --> SHELLC_TRANS
    SHELLC_TRANS -- "Yes" --> LOG_SHELLC_TRANS
```

Sources: [TinyTracer.cpp:396-411](), [ModuleInfo.cpp:87-93]()

The system supports different shellcode following modes controlled by `m_Settings.followShellcode`:

- `SHELLC_DO_NOT_FOLLOW`: Ignore shellcode entirely.
- `SHELLC_FOLLOW_ANY`: Monitor any unmapped memory execution.
- `SHELLC_FOLLOW_RECURSIVE`: Track shellcode-to-shellcode transitions.

## Code Section Transition Monitoring

TinyTracer monitors transitions between different sections within the traced module to understand execution flow patterns. This enables detection of control flow hijacking and unusual execution patterns.

```mermaid
graph TD
    subgraph "Section Transition System"
        TARGET_MY{"isTargetMy?"}
        CONVERT_RVA["addr_to_rva(addrTo)"]
        UPDATE_SEC["pInfo.updateTracedModuleSection(rva)"]
        SECTION_CHANGED{"Section changed?"}
        
        GET_SEC_INFO["pInfo.getSecByAddr(rva)"]
        FROM_MY{"isCallerMy?"}
        GET_PREV_SEC["pInfo.getSecByAddr(rvaFrom)"]
        
        LOG_NEW_SECTION["traceLog.logNewSectionCalled()"]
        LOG_SECTION_CHANGE["traceLog.logSectionChange()"]
    end
    
    TARGET_MY -- "Yes" --> CONVERT_RVA
    CONVERT_RVA --> UPDATE_SEC
    UPDATE_SEC --> SECTION_CHANGED
    SECTION_CHANGED -- "Yes" --> GET_SEC_INFO
    GET_SEC_INFO --> FROM_MY
    FROM_MY -- "Yes" --> GET_PREV_SEC
    GET_PREV_SEC --> LOG_NEW_SECTION
    FROM_MY --> LOG_SECTION_CHANGE
```

Sources: [TinyTracer.cpp:457-474](), [ProcessInfo.cpp:68-82](), [ModuleInfo.cpp:6-15]()

The section tracking system maintains state in `ProcessInfo` and logs transitions when `m_Settings.logSectTrans` is enabled. Each section transition includes the previous section name, current section name, and the RVA of the transition point.

## DisasmTraceTracker Helper

The `DisasmTraceTracker` class manages thread-level disassembly tracing. It ensures that if a parent thread is being traced at the disassembly level, its children can also be followed if configured.

| Method | Role |
|--------|------|
| `followChildThread` | Inherits tracing status from parent to child if `disasmDepth >= DISASM_FOLLOW_THREADS` |
| `contains` | Checks if a specific `THREADID` is currently being traced for disassembly |
| `insert` / `erase` | Manages the `m_tidDisasmTrace` set of active thread IDs |

Sources: [TinyTracer.cpp:77-128]()

## Heaven's Gate Detection

TinyTracer detects "Heaven's Gate" transitions—jumps between 32-bit (x86) and 64-bit (x64) code segments—using `SaveHeavensGateTransitions`. These are often used by malware for anti-analysis or to bypass security hooks.

- **Detection**: Uses `INS_IsFarJump`, `INS_IsFarCall`, and `INS_IsFarRet`.
- **Handling**: If a far transition is detected, TinyTracer logs the event and terminates the process, as the PIN framework cannot follow execution across the bitness boundary.

Sources: [TinyTracer.cpp:282-309]()

## Event Types and Address-based Logging

The address monitoring system generates several types of events based on the source and destination of control flow transitions:

| Event Type | Trigger Condition | Information Logged |
|------------|-------------------|-------------------|
| API Call | `WATCHED_MY_MODULE` → External module | DLL name, function name, call site RVA |
| Shellcode Transition | `WATCHED_MY_MODULE` → Unmapped memory | Page base, target address |
| Proxy Call | Untraced shellcode → API → Traced return | Return address, API details |
| Indirect Call | `WATCHED_MY_MODULE` → `WATCHED_MY_MODULE` (indirect) | Source RVA, target RVA |

Sources: [TinyTracer.cpp:361-372](), [TinyTracer.cpp:384-411](), [TinyTracer.cpp:418-437](), [TinyTracer.cpp:442-452]()

## Address-based Instrumentation Integration

The address monitoring system integrates with PIN's instrumentation callbacks to capture control flow events in real-time. The core instrumentation occurs in `InstrumentInstruction()` and related callback functions.

```mermaid
graph TD
    subgraph "PIN Integration Architecture"
        PIN_CALLBACK["PIN Instruction Callback"]
        CONTROL_FLOW_CHECK{"INS_IsControlFlow() && !isFar?"}
        INDIRECT_CHECK{"INS_IsIndirectControlFlow()?"}
        
        SAVE_TRANSITIONS["_SaveTransitions()"]
        IS_WATCHED_CHECK["isWatchedAddress()"]
        LOG_EVENT["Log Appropriate Event Type"]
        
        CONTEXT_CHANGE["PIN Context Change Callback"]
        ON_CTX_CHANGE["OnCtxChange()"]
        
        HEAVEN_GATE{"INS_IsFarCall/Jump/Ret()?"}
        SAVE_HEAVEN["SaveHeavensGateTransitions()"]
    end
    
    PIN_CALLBACK --> CONTROL_FLOW_CHECK
    CONTROL_FLOW_CHECK -- "Yes" --> INDIRECT_CHECK
    INDIRECT_CHECK --> SAVE_TRANSITIONS
    SAVE_TRANSITIONS --> IS_WATCHED_CHECK
    IS_WATCHED_CHECK --> LOG_EVENT
    
    PIN_CALLBACK --> HEAVEN_GATE
    HEAVEN_GATE -- "Yes" --> SAVE_HEAVEN
    
    CONTEXT_CHANGE --> ON_CTX_CHANGE
    ON_CTX_CHANGE --> SAVE_TRANSITIONS
```

Sources: [TinyTracer.cpp:1154-1165](), [TinyTracer.cpp:1345-1359](), [TinyTracer.cpp:1136-1152]()

---

# Page: Anti-Analysis Systems

# Anti-Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiDebug.h](AntiDebug.h)
- [EvasionWatch.cpp](EvasionWatch.cpp)
- [EvasionWatch.h](EvasionWatch.h)

</details>



TinyTracer includes comprehensive anti-analysis detection capabilities designed to identify and counteract evasive malware techniques. These systems monitor for anti-debugging tricks, anti-virtual machine detection methods, and other analysis evasion attempts commonly employed by sophisticated malware. The anti-analysis systems operate at the instruction level through Intel PIN's dynamic instrumentation framework, allowing detection of both API-based and low-level assembly techniques.

For detailed information about specific anti-debugging techniques, see [Anti-Debugging Features](#3.1). For anti-virtual machine detection capabilities, see [Anti-VM Detection](#3.2). For the underlying monitoring framework, see [Evasion Monitoring Framework](#3.3).

## System Architecture

The anti-analysis systems are built around a unified `EvasionWatch` framework that provides consistent monitoring and callback mechanisms for different types of evasion techniques.

### Component Overview

```mermaid
graph TB
    subgraph "Anti-Analysis Systems"
        EW["EvasionWatch<br/>Base Framework"]
        AD["AntiDbgWatch<br/>Anti-Debugging Monitor"]
        AV["AntiVmWatch<br/>Anti-VM Monitor"]
    end
    
    subgraph "TinyTracer Core"
        MAIN["TinyTracer.cpp<br/>Main Controller"]
        SETTINGS["Settings System<br/>Configuration"]
        TRACE["TraceLog<br/>Output System"]
    end
    
    subgraph "Intel PIN Framework"
        IMG["Image Callbacks<br/>Function Hooking"]
        INS["Instruction Callbacks<br/>Assembly Monitoring"]
        SYS["Syscall Callbacks<br/>System API Monitoring"]
    end
    
    AD -->|"extends"| EW
    AV -->|"extends"| EW
    
    MAIN -->|"configures"| AD
    MAIN -->|"configures"| AV
    SETTINGS -->|"watch levels"| AD
    SETTINGS -->|"watch levels"| AV
    
    AD -->|"logs to"| TRACE
    AV -->|"logs to"| TRACE
    
    EW -->|"installs"| IMG
    AD -->|"monitors"| INS
    AV -->|"monitors"| INS
    EW -->|"intercepts"| SYS
```

Sources: [EvasionWatch.h:93-110](), [AntiDebug.h:8-16](), [EvasionWatch.cpp:85-125]()

### Detection Categories

```mermaid
graph LR
    subgraph "Anti-Debugging Detection"
        PEB["PEB Flag Access<br/>BeingDebugged"]
        HEAP["Heap Flags<br/>ForceFlags"]
        BRK["Breakpoint Detection<br/>0xCC Comparison"]
        TRAP["Trap Flag<br/>POPF Instruction"]
        API_AD["API Calls<br/>IsDebuggerPresent"]
        INT["Interrupts<br/>INT1, INT3, INT2D"]
    end
    
    subgraph "Anti-VM Detection"
        CPUID["CPUID Instruction<br/>Hypervisor Detection"]
        WMI["WMI Queries<br/>Hardware Information"]
        ACPI["ACPI Table Access<br/>SystemFirmwareTableInformation"]
        API_AV["API Calls<br/>System Information"]
    end
    
    subgraph "Common Framework"
        CALLBACKS["Function Callbacks<br/>Before/After Hooks"]
        LEVELS["t_watch_level<br/>STANDARD/DEEP"]
        LOGGING["Event Logging<br/>Anti-Analysis Labels"]
    end
    
    PEB --> LOGGING
    HEAP --> LOGGING
    BRK --> LOGGING
    TRAP --> LOGGING
    API_AD --> CALLBACKS
    INT --> LOGGING
    
    CPUID --> LOGGING
    WMI --> CALLBACKS
    ACPI --> CALLBACKS
    API_AV --> CALLBACKS
    
    CALLBACKS --> LEVELS
    LEVELS --> LOGGING
```

Sources: [AntiDebug.h:8-16](), [EvasionWatch.h:9-14](), [EvasionWatch.h:74-89]()

## Watch Levels and Configuration

The anti-analysis systems support configurable detection levels defined in the `t_watch_level` enumeration [EvasionWatch.h:9-14](). These levels balance thoroughness against false positive rates.

### Watch Level Definitions

| Level | Value | Description | Usage |
|-------|-------|-------------|-------|
| `WATCH_DISABLED` | 0 | No evasion detection | Performance-critical scenarios |
| `WATCH_STANDARD` | 1 | Common, reliable techniques | Default malware analysis |
| `WATCH_DEEP` | 2 | Additional techniques, may cause false positives | Thorough analysis mode |

Sources: [EvasionWatch.h:9-14](), [EvasionWatch.h:16-23]()

### Function Monitoring Framework

The framework uses the `EvasionFuncInfo` structure [EvasionWatch.h:78-89]() to define targets for monitoring. It allows for capturing arguments before a call and the result after execution.

```mermaid
graph TB
    subgraph "EvasionFuncInfo Structure"
        EFI["EvasionFuncInfo<br/>Function Metadata"]
        DLL["dllName<br/>Target Library"]
        FUNC["funcName<br/>Target Function"]
        PARAMS["paramCount<br/>Argument Count"]
        CBB["callbackBefore<br/>Pre-execution Hook"]
        CBA["callbackAfter<br/>Post-execution Hook"]
        LEVEL["type<br/>t_watch_level"]
    end
    
    subgraph "Callback Execution Flow"
        BEFORE["EvasionWatchBeforeCallBack<br/>Address, TID, Name, Args"]
        STORE["storeData<br/>Save FuncData to Map"]
        EXECUTE["Function Execution<br/>Target API Call"]
        RETRIEVE["retrieveData<br/>Restore FuncData"]
        AFTER["EvasionWatchAfterCallBack<br/>Address, TID, Name, Result"]
    end
    
    EFI --> CBB
    EFI --> CBA
    CBB --> BEFORE
    BEFORE --> STORE
    STORE --> EXECUTE
    EXECUTE --> RETRIEVE
    RETRIEVE --> AFTER
    CBA --> AFTER
```

Sources: [EvasionWatch.h:27-47](), [EvasionWatch.h:51-70](), [EvasionWatch.h:78-89]()

## Integration with Core Systems

The anti-analysis systems integrate with TinyTracer's core instrumentation pipeline through multiple callback mechanisms defined in `AntiDebug.h`.

### Instrumentation Integration Points

| Callback Type | Function in Code | Purpose |
|---------------|------------------|---------|
| Image Loading | `MonitorAntiDbgFunctions(IMG)` | Installs hooks on specific library exports [AntiDebug.h:12]() |
| Instruction | `WatchMemoryAccess` | Monitors access to sensitive structures like PEB [AntiDebug.h:9]() |
| Instruction | `WatchCompareSoftBrk` | Detects checks for software breakpoints (0xCC) [AntiDebug.h:11]() |
| Instruction | `InstrumentFlagsCheck` | Detects manipulation of CPU flags (e.g., Trap Flag) [AntiDebug.h:15]() |
| Syscall | `MonitorSyscallEntry` | Intercepts direct system calls used for evasion [AntiDebug.h:13]() |
| Thread | `WatchThreadStart` | Initializes per-thread evasion tracking [AntiDebug.h:10]() |

Sources: [AntiDebug.h:8-16](), [EvasionWatch.cpp:85-125]()

## Event Logging and Output

Anti-analysis detections are logged with specific labels to distinguish them from standard API traces. The framework utilizes `EvasionWatchBeforeCallBack` [EvasionWatch.h:74]() and `EvasionWatchAfterCallBack` [EvasionWatch.h:76]() to generate these events.

Each detection typically includes:
- **Event Type**: Categorized by `t_watch_level` [EvasionWatch.h:9]().
- **Context**: The `FuncData` structure [EvasionWatch.h:27]() stores arguments (up to 5) to provide context for why a specific call was flagged as evasive.
- **Location**: The `ADDRINT Address` where the evasion attempt was detected.

Sources: [EvasionWatch.h:27-47](), [EvasionWatch.h:51-60](), [EvasionWatch.cpp:6-34]()

---

# Page: Anti-Debugging Features

# Anti-Debugging Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiDebug.cpp](AntiDebug.cpp)
- [AntiDebug.h](AntiDebug.h)
- [EvasionWatch.h](EvasionWatch.h)

</details>



TinyTracer's anti-debugging detection system identifies when the target application attempts to detect or evade debuggers. This system monitors memory access patterns, API calls, and assembly-level techniques commonly used by malware to detect analysis environments.

For anti-virtual machine detection capabilities, see [Anti-VM Detection](#3.2). For the underlying framework that enables these detection capabilities, see [Evasion Monitoring Framework](#3.3).

## Detection Architecture

The anti-debugging system operates through multiple detection layers that monitor different aspects of the target application's behavior. The `AntiDbgWatch` class, inheriting from `EvasionWatch`, serves as the primary manager for API and syscall monitoring [AntiDebug.cpp:35-42]().

```mermaid
graph TB
    subgraph "AntiDbg Detection Engine"
        MAIN["`AntiDbg Namespace
        Core Detection Logic`"]
        WATCH["`AntiDbgWatch Class
        Function Monitoring`"]
        MEMORY["`WatchMemoryAccess
        Memory Pattern Detection`"]
        THREAD["`WatchThreadStart
        PEB Initialization`"]
        FLAGS["`InstrumentFlagsCheck
        Assembly Detection`"]
        INTERRUPT["`InterruptCheck
        Interrupt Monitoring`"]
    end
    
    subgraph "Target Application"
        APIS["`API Calls
        IsDebuggerPresent, etc.`"]
        MEMACCESS["`Memory Access
        PEB, Heap Flags`"]
        ASSEMBLY["`Assembly Instructions
        INT1, INT3, POPF`"]
        SYSCALLS["`System Calls
        NtQueryInformationProcess`"]
    end
    
    subgraph "Detection Targets"
        PEB["`PEB Monitoring
        BeingDebugged Flag`"]
        HEAP["`Heap Flags
        Debug Indicators`"]
        KUSER["`KUSER_SHARED_DATA
        KdDebuggerEnabled`"]
        BREAKPOINTS["`Software Breakpoints
        0xCC Comparison`"]
        TRAPFLAG["`Trap Flag
        Single Step Detection`"]
    end
    
    APIS --> WATCH
    MEMACCESS --> MEMORY
    ASSEMBLY --> FLAGS
    ASSEMBLY --> INTERRUPT
    SYSCALLS --> WATCH
    
    WATCH --> MAIN
    MEMORY --> MAIN
    FLAGS --> MAIN
    INTERRUPT --> MAIN
    THREAD --> MAIN
    
    MEMORY --> PEB
    MEMORY --> HEAP
    MEMORY --> KUSER
    FLAGS --> BREAKPOINTS
    FLAGS --> TRAPFLAG
```

**Sources:** [AntiDebug.cpp:27-44](), [AntiDebug.h:8-16]()

## Memory Access Detection

The system monitors specific memory locations that debuggers commonly modify or that applications check to detect debugging. This is implemented via `AntiDbg::WatchMemoryAccess`, which is called whenever a monitored memory address is accessed [AntiDebug.cpp:117-145]().

### PEB and Debug Flags Monitoring

```mermaid
graph LR
    subgraph "PEB Structure Monitoring"
        PEBBASE["`AntiDbg::m_pebAddr
        PEB Base Address`"]
        BEINGDEBUGGED["`PEB+2
        BeingDebugged Flag`"]
        NTGLOBALFLAG["`PEB+0x68/0xBC
        NtGlobalFlag`"]
    end
    
    subgraph "Heap Monitoring"
        HEAPBASE["`Heap Base
        From PEB+0x18/0x30`"]
        HEAPFLAGS["`AntiDbg::m_heapFlags
        Heap Flags`"]
        HEAPFORCEFLAGS["`AntiDbg::m_heapForceFlags
        Heap Force Flags`"]
    end
    
    subgraph "System Monitoring"
        KUSER["`0x7ffe02d4
        KdDebuggerEnabled`"]
    end
    
    PEBBASE --> BEINGDEBUGGED
    PEBBASE --> NTGLOBALFLAG
    PEBBASE --> HEAPBASE
    HEAPBASE --> HEAPFLAGS
    HEAPBASE --> HEAPFORCEFLAGS
```

The `WatchMemoryAccess` function detects access to these critical debugging indicators:

| Memory Location | Detection Purpose | Offset |
|----------------|-------------------|---------|
| `PEB+2` | BeingDebugged flag | Fixed offset [AntiDebug.cpp:126-128]() |
| `PEB+0x68/0xBC` | NtGlobalFlag | Arch dependent: 0x68 (x86), 0xBC (x64) [AntiDebug.cpp:133-140]() |
| `0x7ffe02d4` | KdDebuggerEnabled | Fixed system location [AntiDebug.cpp:129-132]() |
| Heap flags | Debug heap indicators | `m_heapFlags` / `m_heapForceFlags` [AntiDebug.cpp:141-144]() |

**Sources:** [AntiDebug.cpp:117-145](), [AntiDebug.cpp:27-33]()

### Thread Initialization and PEB Discovery

The system captures PEB information during thread startup via `AntiDbg::WatchThreadStart` to establish monitoring targets [AntiDebug.cpp:507-566]().

```mermaid
graph TB
    subgraph "Thread Start Process"
        THREADSTART["`AntiDbg::WatchThreadStart
        First Thread Only`"]
        GETPEB["`getPEB Function
        Read from FS/GS Segment`"]
        CALCOFFSETS["`Calculate Offsets
        Architecture Dependent`"]
    end
    
    subgraph "Architecture Detection"
        WIN64["`64-bit Windows
        GS:[60h]`"]
        WIN32["`32-bit Windows
        FS:[30h]`"]
        VISTA["`WinIsWindowsVistaOrGreater
        Version Detection`"]
        NATIVE32["`WinIsNativeOs32
        Architecture Detection`"]
    end
    
    subgraph "Offset Calculation"
        HEAPBASEOFFSET["`Heap Base Offset
        0x18/0x30/0x1030`"]
        HEAPFLAGSOFFSET["`Heap Flags Offset
        0x0C/0x40/0x70`"]
        HEAPFORCEFLAGSOFFSET["`Heap Force Flags Offset
        0x10/0x44/0x74`"]
    end
    
    THREADSTART --> GETPEB
    GETPEB --> WIN64
    GETPEB --> WIN32
    CALCOFFSETS --> VISTA
    CALCOFFSETS --> NATIVE32
    CALCOFFSETS --> HEAPBASEOFFSET
    CALCOFFSETS --> HEAPFLAGSOFFSET
    CALCOFFSETS --> HEAPFORCEFLAGSOFFSET
```

**Sources:** [AntiDebug.cpp:507-566](), [AntiDebug.cpp:76-102]()

## Assembly-Level Detection

### Software Breakpoint Detection

The system tracks repeated comparisons with the software breakpoint instruction `0xCC` using the `cmpOccurrences` map [AntiDebug.cpp:150-172]().

```mermaid
graph LR
    subgraph "Breakpoint Detection"
        COMPARE["`AntiDbg::WatchCompareSoftBrk
        Compare Instruction Monitor`"]
        COUNTER["`AntiDbg::cmpOccurrences
        Per-Address Counters`"]
        THRESHOLD["`kMinOccur = 3
        Detection Threshold`"]
    end
    
    subgraph "Detection Logic"
        IMMVAL["`immVal & 0xFF
        Extract Byte Value`"]
        CHECK0xCC["`val == 0xCC
        Breakpoint Check`"]
        INCREMENT["`Increment Counter
        Track Occurrences`"]
        TRIGGER["`Trigger Alert
        After 3 Occurrences`"]
    end
    
    COMPARE --> IMMVAL
    IMMVAL --> CHECK0xCC
    CHECK0xCC --> INCREMENT
    INCREMENT --> COUNTER
    COUNTER --> THRESHOLD
    THRESHOLD --> TRIGGER
```

**Sources:** [AntiDebug.cpp:150-172]()

### Trap Flag and Single-Step Detection

The system monitors `POPF` instructions for trap flag manipulation via `AntiDbg::InstrumentFlagsCheck` [AntiDebug.cpp:240-270](). If `emulateSingleStep` is enabled in settings, it can emulate the resulting exception [AntiDebug.cpp:200-202]().

```mermaid
graph TB
    subgraph "Flags Detection"
        POPFDETECT["`AntiDbg::InstrumentFlagsCheck
        POPF/POPFQ Detection`"]
        FLAGSCHECK["`AntiDbg::FlagsCheck
        Before POPF Execution`"]
        FLAGSAFTER["`AntiDbg::FlagsCheck_after
        Single Step Emulation`"]
    end
    
    subgraph "Trap Flag Processing"
        READSTACK["`Read Stack Value
        Get Pushed Flags`"]
        CHECKTRAP["`pushedVal & 0x100
        Test Trap Flag`"]
        CLEARTRAP["`pushedVal ^= 0x100
        Clear Trap Flag`"]
        WRITESTACK["`Write Back to Stack
        Modified Flags`"]
    end
    
    subgraph "Exception Emulation"
        TRACKTHREAD["`AntiDbg::popfThreads
        Per-Thread Tracking`"]
        STEPCOUNT["`Step Counter
        Two-Instruction Delay`"]
        RAISEEXCEPTION["`PIN_RaiseException
        DBG_SINGLE_STEP_TRAP`"]
    end
    
    POPFDETECT --> FLAGSCHECK
    FLAGSCHECK --> READSTACK
    READSTACK --> CHECKTRAP
    CHECKTRAP --> CLEARTRAP
    CLEARTRAP --> WRITESTACK
    
    FLAGSCHECK --> TRACKTHREAD
    FLAGSAFTER --> STEPCOUNT
    STEPCOUNT --> RAISEEXCEPTION
```

**Sources:** [AntiDebug.cpp:174-238](), [AntiDebug.cpp:240-270]()

### Interrupt Detection

The `AntiDbg::InterruptCheck` function monitors specific interrupt instructions commonly used for debugging detection [AntiDebug.cpp:272-294]():

| Interrupt | Purpose | Detection Logic |
|-----------|---------|----------------|
| `INT 1` | Ice breakpoint | Checks `INS_IsInterrupt(ins)` and `INS_OperandImmediate(ins, 0) == 1` [AntiDebug.cpp:278-281]() |
| `INT 3` | Software breakpoint | Standard breakpoint check [AntiDebug.cpp:282-284]() |
| `INT 2D` | Kernel debugging | Checks for `0x2D` immediate [AntiDebug.cpp:285-287]() |

**Sources:** [AntiDebug.cpp:272-294]()

## API Function Monitoring

### Core API Detection Functions

The anti-debugging system monitors a comprehensive set of Windows APIs via `AntiDbg::MonitorAntiDbgFunctions` [AntiDebug.cpp:572-633]():

- **Debug Flags:** `IsDebuggerPresent`, `CheckRemoteDebuggerPresent`, `NtQueryInformationProcess`.
- **Object/Handles:** `NtQueryObject`, `CloseHandle` (with invalid handles).
- **Process/Thread Control:** `NtSetInformationThread` (ThreadHideFromDebugger), `DebugActiveProcess`.
- **Exceptions:** `RaiseException` (with `DBG_CONTROL_C` or `DBG_RIPEVENT`).

**Sources:** [AntiDebug.cpp:572-633]()

### Specialized API Handlers

#### NtQueryInformationProcess Handler
The `NtQueryInfoProcBefore` callback detects specific process information classes [AntiDebug.cpp:405-430]():
- `ProcessDebugPort` (0x7)
- `ProcessDebugFlags` (0x1f)
- `ProcessDebugObjectHandle` (0x1e)

#### CreateFile Handler
The `CreateFileBefore` callback monitors file access attempts on the current module or loaded libraries using exclusive access (ShareMode = 0) to detect if a debugger has the file locked [AntiDebug.cpp:448-483]().

**Sources:** [AntiDebug.cpp:405-430](), [AntiDebug.cpp:448-483]()

## Configuration Integration

The anti-debugging system integrates with TinyTracer's settings through the `m_Settings.antidebug` configuration parameter [AntiDebug.cpp:637-667]().

| Setting Level | Description |
|---------------|-------------|
| `WATCH_STANDARD` | Monitors standard APIs like `IsDebuggerPresent` and `NtQueryInformationProcess` [AntiDebug.cpp:582-620](). |
| `WATCH_DEEP` | Adds monitoring for noisier or less common techniques like `OutputDebugString`, `GetWindowText`, and `EnumWindows` [AntiDebug.cpp:623-630](). |

**Sources:** [AntiDebug.cpp:637-667](), [EvasionWatch.h:9-14]()

---

# Page: Anti-VM Detection

# Anti-VM Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiVm.cpp](AntiVm.cpp)
- [AntiVm.h](AntiVm.h)
- [EvasionWatch.cpp](EvasionWatch.cpp)
- [EvasionWatch.h](EvasionWatch.h)

</details>



This system provides comprehensive anti-virtual machine detection capabilities, allowing TinyTracer to identify and optionally bypass common VM detection techniques used by malware. The system monitors CPUID instructions, WMI queries, and system information calls that are frequently used to detect virtual environments.

For information about the broader evasion monitoring framework that this system extends, see [Evasion Monitoring Framework](#3.3). For anti-debugging capabilities, see [Anti-Debugging Features](#3.1).

## Architecture Overview

The anti-VM detection system is built around the `AntiVm` namespace and `AntiVmWatch` class, which extends the base `EvasionWatch` framework. The system provides both passive monitoring and active bypass capabilities.

```mermaid
graph TB
    subgraph "AntiVm Detection System"
        AntiVmWatch["AntiVmWatch"]
        MonitorAntiVmFunctions["AntiVm::MonitorAntiVmFunctions()"]
        MonitorSyscallEntry["AntiVm::MonitorSyscallEntry()"]
        MonitorSyscallExit["AntiVm::MonitorSyscallExit()"]
        InstrumentCPUIDCheck["AntiVm::InstrumentCPUIDCheck()"]
    end
    
    subgraph "Detection Targets"
        CPUID["CPUID Instructions"]
        WMI["WMI Queries"]
        NtQuery["NtQuerySystemInformation"]
        Syscalls["System Calls"]
    end
    
    subgraph "Base Framework"
        EvasionWatch["EvasionWatch"]
        EvasionFuncInfo["EvasionFuncInfo"]
        LogAntiVm["LogAntiVm()"]
    end
    
    subgraph "Configuration"
        Settings["m_Settings.antivm"]
        HyperVSet["m_Settings.isHyperVSet"]
    end
    
    AntiVmWatch -- "Inherits" --> EvasionWatch
    MonitorAntiVmFunctions -- "Installs" --> AntiVmWatch
    InstrumentCPUIDCheck -- "Monitors" --> CPUID
    MonitorSyscallEntry -- "Hooks" --> Syscalls
    MonitorSyscallExit -- "Hooks" --> Syscalls
    
    AntiVmWatch -- "Watches" --> NtQuery
    AntiVmWatch -- "Watches" --> WMI
    
    Settings -- "Enables" --> MonitorAntiVmFunctions
    HyperVSet -- "Controls" --> InstrumentCPUIDCheck
    
    LogAntiVm -- "Calls" --> EvasionWatch
```

Sources: [AntiVm.cpp:45-52](), [AntiVm.cpp:61-64](), [AntiVm.h:8-13](), [EvasionWatch.h:93-111]()

## CPUID Instruction Monitoring

The system provides sophisticated monitoring and manipulation of CPUID instructions, which are commonly used by malware to detect hypervisors and virtual machines.

### CPUID Detection Types

The system recognizes several categories of CPUID checks based on the `EAX` register value:

| Operation ID | Purpose | Detection Message |
|--------------|---------|-------------------|
| `0x0` | Vendor identification | "CPUID - vendor check" |
| `0x1` | Hypervisor bit detection | "CPUID - HyperVisor bit check" |
| `0x80000002-0x80000004` | CPU brand string | "CPUID - brand check" |
| `0x40000000` | Hypervisor vendor | "CPUID - HyperVisor vendor check" |
| `0x40000002` | Hypervisor system identity | "CPUID - HyperVisor system identity" |
| `0x40000003` | Hypervisor features | "CPUID - HyperVisor feature identification" |

Sources: [AntiVm.cpp:231-264]()

### CPUID Instruction Flow

```mermaid
sequenceDiagram
    participant Target as "Target Process"
    participant PIN as "PIN Framework"
    participant CpuidCheck as "CpuidCheck()"
    participant AlterCpuidValue as "AlterCpuidValue()"
    participant Logger as "LogAntiVm()"
    
    Target->>PIN: Execute CPUID instruction
    PIN->>CpuidCheck: IPOINT_BEFORE callback
    CpuidCheck->>Logger: Log detection attempt
    Note over CpuidCheck: Store operation ID in cpuidThreads map
    PIN->>AlterCpuidValue: IPOINT_AFTER callback (4x for EAX,EBX,ECX,EDX)
    AlterCpuidValue->>AlterCpuidValue: Modify register values based on m_Settings.isHyperVSet
    AlterCpuidValue->>Logger: Log value modifications
    AlterCpuidValue-->>PIN: Return modified register value
    PIN-->>Target: Continue execution with modified registers
```

Sources: [AntiVm.cpp:266-376](), [AntiVm.cpp:379-432]()

### CPUID Value Manipulation

The system can actively modify CPUID results based on the `m_Settings.isHyperVSet` configuration. For operation `0x40000000` (hypervisor vendor check):

- **When simulating hypervisor**: Sets EAX=`0x40000006`, EBX=`0x7263694d` ("Micr"), ECX=`0x666f736f` ("osof"), EDX=`0x76482074` ("t Hv") [AntiVm.cpp:298-311]()
- **When hiding hypervisor**: Sets EAX=`0xc1c`, EBX=`0x14b4`, ECX=`0x64`, EDX=`0` [AntiVm.cpp:314-321]()

Sources: [AntiVm.cpp:298-332]()

## WMI Query Detection

The system monitors Windows Management Instrumentation (WMI) queries through the `CWbemObject::Get` method, detecting common VM detection patterns by inspecting the property name requested in the second argument.

### Monitored WMI Fields

```mermaid
graph LR
    subgraph "WMI Query Constants"
        CORES["WMI_NUMBER_CORES"]
        PROCESSOR["WMI_PROCESSOR"] 
        SIZE["WMI_SIZE"]
        DEVICE["WMI_DEVICE_ID"]
        MAC["WMI_MAC_ADDRESS"]
        TEMP["WMI_TEMPERATURE"]
        SERIAL["WMI_SERIAL"]
        MODEL["WMI_MODEL"]
        MANUFACTURER["WMI_MANUFACTURER"]
        GPU["WMI_GPU_ADAPTER"]
        PRODUCT["WMI_PRODUCT"]
        NAME["WMI_NAME"]
    end
    
    subgraph "Detection Categories"
        Hardware["Hardware Profiling"]
        System["System Identity"]
        Network["Network Interface"]
        Thermal["Thermal Monitoring"]
    end
    
    CORES --> Hardware
    PROCESSOR --> Hardware
    SIZE --> Hardware
    GPU --> Hardware
    
    DEVICE --> System
    SERIAL --> System
    MODEL --> System
    MANUFACTURER --> System
    PRODUCT --> System
    NAME --> System
    
    MAC --> Network
    TEMP --> Thermal
```

The `AntiVm_WmiQueries` function intercepts calls to the `CWbemObject::Get` method and analyzes the requested property names using `util::iequals` against known VM detection patterns.

Sources: [AntiVm.cpp:25-36](), [AntiVm.cpp:70-120]()

## System Information Monitoring

The system monitors `NtQuerySystemInformation` calls, specifically targeting `SystemFirmwareTableInformation` (0x4C) queries used to access ACPI tables for VM detection.

### NtQuerySystemInformation Flow

```mermaid
sequenceDiagram
    participant Target as "Target Process"
    participant Before as "AntiVm_NtQuerySystemInformation_before()"
    participant After as "AntiVm_NtQuerySystemInformation_after()"
    participant FuncData as "AntiVm::m_funcData"
    participant Logger as "LogAntiVm()"
    
    Target->>Before: System call entry
    Before->>FuncData: storeData(AntiVm::m_funcData, tid, args...)
    Before->>Logger: Log "SystemFirmwareTableInformation" detection
    Target->>After: System call exit (status == 0)
    After->>FuncData: retrieveData(AntiVm::m_funcData, tid)
    After->>After: memset(arg2, 0, buf_size) - Zero out ACPI data
    After->>Logger: Log bypass result ("OK" or "Failed")
```

The system not only detects these calls but can actively bypass them by zeroing out the returned ACPI data using `::memset` if `PIN_CheckWriteAccess` succeeds, preventing malware from accessing firmware information used for VM detection.

Sources: [AntiVm.cpp:128-176](), [AntiVm.cpp:55]()

## Function Registration and Callbacks

The `AntiVmWatch::Init()` method registers monitored functions with the evasion framework:

| Library | Function | Architecture | Callback |
|---------|----------|--------------|----------|
| `ntdll` | `NtQuerySystemInformation` | Both | `AntiVm_NtQuerySystemInformation_before`/`after` |
| `fastprox` | `CWbemObject::Get` (x64) | 64-bit | `AntiVm_WmiQueries` |
| `fastprox` | `CWbemObject::Get` (x86) | 32-bit | `AntiVm_WmiQueries` |

The system uses mangled C++ function names for the WMI monitoring, reflecting the different calling conventions between 32-bit and 64-bit builds.

```mermaid
graph TB
    subgraph "Function Registration Logic"
        Init["AntiVmWatch::Init()"]
        appendFunc["watchedFuncs.appendFunc()"]
        EvasionFuncInfo["EvasionFuncInfo"]
    end
    
    subgraph "Target Entities"
        NtQuery["NtQuerySystemInformation"]
        WMI64["?Get@CWbemObject@@UEAAJPEBGJPEAUtagVARIANT@@PEAJ2@Z"]
        WMI32["?Get@CWbemObject@@UAGJPBGJPAUtagVARIANT@@PAJ2@Z"]
    end
    
    subgraph "Callback Implementation"
        BeforeNt["AntiVm_NtQuerySystemInformation_before"]
        AfterNt["AntiVm_NtQuerySystemInformation_after"] 
        WmiQueries["AntiVm_WmiQueries"]
    end
    
    Init --> appendFunc
    appendFunc --> EvasionFuncInfo
    EvasionFuncInfo --> NtQuery
    EvasionFuncInfo --> WMI64
    EvasionFuncInfo --> WMI32
    
    NtQuery -- "Uses" --> BeforeNt
    NtQuery -- "Uses" --> AfterNt
    WMI64 -- "Uses" --> WmiQueries
    WMI32 -- "Uses" --> WmiQueries
```

Sources: [AntiVm.cpp:436-447](), [EvasionWatch.h:78-90]()

## Integration Points

The anti-VM system integrates with TinyTracer through several key entry points defined in the `AntiVm` namespace:

- **Image loading**: `AntiVm::MonitorAntiVmFunctions(IMG Image)` is called during module loading to install RTN-level hooks. [AntiVm.cpp:178-221]()
- **Instruction instrumentation**: `AntiVm::InstrumentCPUIDCheck(INS ins)` is called for every instruction to detect and instrument CPUID. [AntiVm.cpp:449-452]()
- **System call monitoring**: `AntiVm::MonitorSyscallEntry()` and `AntiVm::MonitorSyscallExit()` provide syscall-level visibility for anti-VM checks. [AntiVm.h:10-11]()

The system uses the global `m_Settings.antivm` flag to control activation and `m_Settings.isHyperVSet` to determine the specific values used in CPUID spoofing.

Sources: [AntiVm.cpp:178-221](), [AntiVm.cpp:449-452](), [AntiVm.h:8-13]()

---

# Page: Evasion Monitoring Framework

# Evasion Monitoring Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiDebug.h](AntiDebug.h)
- [EvasionWatch.cpp](EvasionWatch.cpp)
- [EvasionWatch.h](EvasionWatch.h)

</details>



The Evasion Monitoring Framework provides the foundational infrastructure for implementing anti-analysis detection systems in TinyTracer. This framework serves as the base class for specialized evasion detection modules such as anti-debugging and anti-VM systems. It provides a standardized approach to function hooking, callback management, and watch level configuration for monitoring suspicious API calls and behaviors.

For specific anti-analysis implementations, see [Anti-Debugging Features](3.1) and [Anti-VM Detection](3.2). For general function monitoring capabilities, see [Function Call Monitoring](5.2).

## Framework Architecture

The `EvasionWatch` class serves as an abstract base class that provides common functionality for all evasion detection systems. It manages function monitoring through a hierarchical watch level system and provides callback mechanisms for intercepting function calls.

### Class Structure

```mermaid
classDiagram
    class EvasionWatch {
        +BOOL isInit
        +FuncList~EvasionFuncInfo~ watchedFuncs
        +virtual BOOL Init()*
        +EvasionFuncInfo* fetchFunctionInfo(string dllName, string funcName, t_watch_level maxLevel)
        +EvasionFuncInfo* fetchSyscallFuncInfo(string funcName, t_watch_level maxLevel)
        +size_t installCallbacks(IMG Image, EvasionWatchBeforeCallBack defaultCallback, t_watch_level maxLevel)
        +static bool EvasionAddCallbackBefore(IMG Image, const char* fName, uint32_t argNum, EvasionWatchBeforeCallBack callback)
        +static bool EvasionAddCallbackAfter(IMG Image, const char* fName, EvasionWatchAfterCallBack callback)
    }
    
    class EvasionFuncInfo {
        +EvasionWatchBeforeCallBack* callbackBefore
        +EvasionWatchAfterCallBack* callbackAfter
        +t_watch_level type
    }
    
    class WFuncInfo {
        +string dllName
        +string funcName
        +size_t paramCount
    }
    
    class FuncData {
        +string name
        +size_t argsNum
        +VOID* args[5]
    }
    
    EvasionWatch "1" *-- "many" EvasionFuncInfo : "manages"
    EvasionFuncInfo --|> WFuncInfo : "extends"
    EvasionWatch ..> FuncData : "uses for thread-local storage"
```

Sources: [EvasionWatch.h:78-89](), [EvasionWatch.h:93-110](), [EvasionWatch.h:27-47]()

## Watch Levels and Configuration

The framework implements a three-tier watch level system via the `t_watch_level` enumeration, allowing fine-grained control over detection sensitivity and false positive rates.

### Watch Level Types

| Level | Value | Description | Use Case |
|-------|-------|-------------|----------|
| `WATCH_DISABLED` | 0 | Evasion detection is disabled | Performance-critical scenarios |
| `WATCH_STANDARD` | 1 | Track "standard" and easily identifiable techniques | Standard malware analysis |
| `WATCH_DEEP` | 2 | Track more techniques, may lead to false positives | Comprehensive evasion analysis |

The `ConvertWatchLevel` function provides bounds checking to ensure valid watch level values:

```mermaid
flowchart TD
    A["ConvertWatchLevel(int value)"] --> B{"value >= WATCH_OPTIONS_COUNT?"}
    B -->|Yes| C["Return WATCH_DEEP (WATCH_OPTIONS_COUNT - 1)"]
    B -->|No| D["Return (t_watch_level)value"]
```

Sources: [EvasionWatch.h:9-23]()

## Function Data Management

The framework provides thread-safe storage and retrieval of function call data through the `FuncData` structure and associated utility functions `storeData` and `retrieveData`.

### Data Storage System

```mermaid
sequenceDiagram
    participant T as "Target Thread (THREADID)"
    participant S as "storeData()"
    participant M as "std::map<THREADID, FuncData> funcDataStorage"
    participant R as "retrieveData()"
    
    T->>S: Function entry with args
    S->>M: Store FuncData at tid index
    Note over M: FuncData contains:<br/>- name (string)<br/>- argsNum (size_t)<br/>- args (VOID* [5])
    T->>R: Function exit (AfterCallBack)
    R->>M: Lookup by THREADID
    M->>R: Return FuncData if name matches
    R->>T: Function data retrieved
```

The `FuncData` structure supports up to 5 function arguments and maintains thread isolation through per-thread storage in a `std::map`:

- **Name matching**: `retrieveData` ensures the stored data belongs to the expected function by comparing the `name` field [EvasionWatch.h:65-67]().
- **Thread isolation**: Each thread maintains separate function data using the PIN `THREADID` as a key [EvasionWatch.h:59-64]().
- **Argument preservation**: Stores original function arguments captured at the entry point for later analysis at the exit point [EvasionWatch.h:53-58]().

Sources: [EvasionWatch.h:27-47](), [EvasionWatch.h:51-70]()

## Callback System

The framework defines two primary callback types for monitoring function execution at different points in the call lifecycle.

### Callback Types and Signatures

```mermaid
graph TB
    subgraph "Callback Types"
        BC["EvasionWatchBeforeCallBack"]
        AC["EvasionWatchAfterCallBack"]
    end
    
    subgraph "Before Callback Parameters [EvasionWatch.h:74]"
        BP1["ADDRINT Address"]
        BP2["THREADID tid"]
        BP3["CHAR* name"]
        BP4["uint32_t argCount"]
        BP5["VOID* arg1-5"]
    end
    
    subgraph "After Callback Parameters [EvasionWatch.h:76]"
        AP1["ADDRINT Address"]
        AP2["THREADID tid"]
        AP3["CHAR* name"]
        AP4["ADDRINT result"]
    end
    
    BC --> BP1
    BC --> BP2
    BC --> BP3
    BC --> BP4
    BC --> BP5
    
    AC --> AP1
    AC --> AP2
    AC --> AP3
    AC --> AP4
```

### Callback Installation Process

The `installCallbacks` method iterates through the `watchedFuncs` list and integrates with the Intel PIN framework to instrument target functions within a specific `IMG` (image).

```mermaid
flowchart TD
    A["installCallbacks(Image, defaultCallback, maxLevel)"] --> B["Iterate watchedFuncs.funcs"]
    B --> C{"Watch level (type) <= maxLevel?"}
    C -->|No| B
    C -->|Yes| D{"DLL name match IMG_Name?"}
    D -->|No| B
    D -->|Yes| E{"Has callbackBefore?"}
    E -->|No| F{"Has callbackAfter?"}
    F -->|No| G["Set callbackBefore = defaultCallback"]
    G --> H["EvasionAddCallbackBefore()"]
    E -->|Yes| H
    F -->|Yes| I["EvasionAddCallbackAfter()"]
    H --> J["Increment added counter"]
    I --> J
    J --> B
```

Sources: [EvasionWatch.h:74-76](), [EvasionWatch.cpp:85-125]()

## Integration with PIN Framework

The framework provides static methods that directly interface with Intel PIN's `RTN` (routine) instrumentation capabilities.

### PIN Integration Points

```mermaid
graph LR
    subgraph "PIN API"
        RTN_I["RTN_InsertCall"]
        RTN_O["RTN_Open / RTN_Close"]
        IARG_B["IARG_FUNCARG_ENTRYPOINT_VALUE"]
        IARG_A["IARG_FUNCRET_EXITPOINT_VALUE"]
    end
    
    subgraph "EvasionWatch Methods"
        EACB["EvasionAddCallbackBefore()"]
        EACA["EvasionAddCallbackAfter()"]
    end
    
    EACB --> RTN_O
    EACB --> RTN_I
    EACB --> IARG_B
    
    EACA --> RTN_O
    EACA --> RTN_I
    EACA --> IARG_A
```

The framework handles up to 5 function arguments through PIN's `IARG_FUNCARG_ENTRYPOINT_VALUE` mechanism [EvasionWatch.cpp:22-26]() and captures return values using `IARG_FUNCRET_EXITPOINT_VALUE` [EvasionWatch.cpp:48]().

### Syscall Function Resolution

The framework provides specialized syscall function lookup via `fetchSyscallFuncInfo` that searches across multiple system DLLs:

1. **Primary lookup**: `ntdll` for standard syscall wrappers [EvasionWatch.cpp:78]().
2. **Fallback lookup**: `win32u` for graphics and user interface syscalls [EvasionWatch.cpp:80]().

Sources: [EvasionWatch.cpp:6-55](), [EvasionWatch.cpp:76-83]()

## Function Information Management

The `EvasionFuncInfo` structure extends the base `WFuncInfo` class to include evasion-specific metadata and callback pointers.

### Function Lookup and Filtering

The `fetchFunctionInfo` method implements the filtering logic used during callback installation:

```mermaid
flowchart TD
    A["fetchFunctionInfo(dllName, funcName, maxLevel)"] --> B["Iterate watchedFuncs.funcs"]
    B --> C{"util::iequals(dllName, wfunc.dllName)?"}
    C -->|No| B
    C -->|Yes| D{"wfunc.funcName == funcName?"}
    D -->|No| B
    D -->|Yes| E{"wfunc.type <= maxLevel?"}
    E -->|No| B
    E -->|Yes| F["Return &wfunc"]
    B --> G["Return nullptr"]
```

The lookup process implements case-insensitive DLL name matching using `util::iequals()` and strict function name matching. Watch level filtering ensures only appropriate detection techniques are activated based on the configured sensitivity level.

Sources: [EvasionWatch.cpp:59-74](), [EvasionWatch.cpp:76-83]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings.cpp](Settings.cpp)
- [Settings.h](Settings.h)
- [install32_64/TinyTracer.ini](install32_64/TinyTracer.ini)

</details>



This document covers TinyTracer's comprehensive configuration system, which allows users to customize instrumentation behavior, logging options, anti-analysis features, and monitoring parameters. The configuration system is primarily managed through the `Settings` class and INI-based configuration files.

For information about specific function monitoring configuration, see [Function Watch Lists](#4.3). For details about the internal settings architecture, see [Settings System Architecture](#4.1).

## Configuration System Overview

TinyTracer's configuration system provides centralized management of all runtime parameters through the `Settings` class. The system supports INI file-based configuration with key-value pairs, automatic type conversion, and validation.

### Settings Class Architecture

```mermaid
classDiagram
    class Settings {
        +followShellcode: t_shellc_options
        +followChildprocesses: bool
        +traceRDTSC: bool
        +traceSYSCALL: bool
        +antidebug: t_watch_level
        +antivm: t_watch_level
        +syscallsTable: SyscallsTable
        +funcWatch: FuncWatchList
        +excludedFuncs: FuncList~WFuncInfo~
        +stopOffsets: set~StopOffset~
        +loadINI(filename): bool
        +saveINI(filename): bool
        +loadStopOffsetsList(filename, offsetsList): size_t
        +stripComments(str): void
    }
    
    class SyscallsTable {
        -syscallToFuncName: map~int,string~
        +load(file): size_t
        +getName(syscallID): string
        +isSyscallFuncName(name): bool
        +isSyscallDll(dllName): bool
        +convertNameToNt(funcName): string
    }
    
    class StopOffset {
        +rva: ADDRINT
        +times: size_t
        +load(sline, delimiter): bool
    }
    
    class t_shellc_options {
        <<enumeration>>
        SHELLC_DO_NOT_FOLLOW
        SHELLC_FOLLOW_FIRST
        SHELLC_FOLLOW_RECURSIVE
        SHELLC_FOLLOW_ANY
    }
    
    Settings *-- SyscallsTable : "contains"
    Settings *-- StopOffset : "manages set of"
    Settings --> t_shellc_options : "uses"
```

Sources: [Settings.h:145-181](), [Settings.h:23-62](), [Settings.h:66-95](), [Settings.h:11-17]()

### Configuration Loading Flow

```mermaid
flowchart TD
    INI["TinyTracer.ini<br/>Configuration File"] --> LOAD["Settings::loadINI()"]
    LOAD --> PARSE["Parse each line"]
    PARSE --> STRIP["Settings::stripComments()"]
    STRIP --> SPLIT["util::splitList(line, DELIM)"]
    SPLIT --> FILL["fillSettings()"]
    
    FILL --> VALIDATE["Validate parameter"]
    VALIDATE --> CONVERT["Type conversion"]
    CONVERT --> STORE["Store in Settings object"]
    
    SYSCALLS["syscalls.txt"] --> SYSCALL_LOAD["SyscallsTable::load()"]
    OFFSETS["stop_offsets.txt"] --> OFFSET_LOAD["Settings::loadStopOffsetsList()"]
    
    SYSCALL_LOAD --> STORE
    OFFSET_LOAD --> STORE
    
    STORE --> READY["Configuration Ready"]
```

Sources: [Settings.cpp:331-352](), [Settings.cpp:166-228](), [Settings.cpp:273-279](), [Settings.cpp:281-302](), [Settings.cpp:66-90]()

## Configuration Categories

### Shellcode and Process Monitoring

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `followShellcode` | `FOLLOW_SHELLCODES` | `t_shellc_options` | `SHELLC_FOLLOW_FIRST` | Controls shellcode following behavior |
| `followChildprocesses` | `FOLLOW_CHILDPROCESSES` | bool | false | Follow child processes |

The `t_shellc_options` enum provides four levels of shellcode monitoring:
- `SHELLC_DO_NOT_FOLLOW` (0): Trace only the main target module
- `SHELLC_FOLLOW_FIRST` (1): Follow only the first shellcode called from main module  
- `SHELLC_FOLLOW_RECURSIVE` (2): Follow shellcodes called recursively from original shellcode
- `SHELLC_FOLLOW_ANY` (3): Follow any shellcodes

Sources: [Settings.h:185-206](), [Settings.h:11-17](), [Settings.cpp:180-188]()

### Instruction Tracing Options

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `traceRDTSC` | `TRACE_RDTSC` | bool | false | Trace RDTSC instructions |
| `traceINT` | `TRACE_INT` | bool | false | Trace INT instructions |
| `traceSYSCALL` | `TRACE_SYSCALL` | bool | true | Trace syscall instructions |

These options control which instruction types are monitored during execution.

Sources: [Settings.h:207-209](), [Settings.cpp:189-200]()

### Logging Configuration

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `logSectTrans` | `LOG_SECTIONS_TRANSITIONS` | bool | true | Watch transitions between sections |
| `logShelcTrans` | `LOG_SHELLCODES_TRANSITIONS` | bool | true | Watch transitions between shellcodes |
| `shortLogging` | `ENABLE_SHORT_LOGGING` | bool | true | Use short call logging without full DLL path |
| `logIndirect` | `LOG_INDIRECT_CALLS` | bool | false | Log indirect calls |
| `hexdumpSize` | `HEXDUMP_SIZE` | size_t | 8 | Size of memory dumps |
| `logReturn` | `LOG_RETURN_VALUE` | bool | false | Log return values |
| `followArgReturn` | `FOLLOW_ARGS_RETURN` | bool | false | Log changes of args and returns ptr |
| `flushInterval` | `FLUSH_INTERVAL` | long | 1 | Interval for forcing log flush (seconds) |

Sources: [Settings.h:210-228](), [Settings.cpp:201-227](), [Settings.cpp:213-216]()

### Anti-Analysis Features

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `antidebug` | `ANTIDEBUG` | `t_watch_level` | `WATCH_DISABLED` | Anti-debugging detection level |
| `antivm` | `ANTIVM` | `t_watch_level` | `WATCH_DISABLED` | Anti-VM detection level |
| `isHyperVSet` | `EMULATE_HYPERV` | bool | false | Emulate HyperV via CPUID |
| `emulateSingleStep` | `EMULATE_SINGLE_STEP` | bool | true | Emulate single-step exceptions |

The `t_watch_level` enum (defined in `EvasionWatch.h`) controls the intensity of anti-analysis monitoring.

Sources: [Settings.h:220-224](), [Settings.cpp:240-260]()

### Performance and Sleep Configuration

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `hookSleep` | `HOOK_SLEEP` | bool | false | Hook sleep functions |
| `sleepTime` | `SLEEP_TIME` | size_t | 0 | Time passed to hooked sleep (milliseconds) |
| `stopOffsetTime` | `STOP_OFFSET_TIME` | size_t | 30 | Sleep time at stop offsets (seconds) |

Sources: [Settings.h:216-219](), [Settings.cpp:228-238]()

### Disassembly Options

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| `disasmCtx` | `DISASM_CTX` | bool | false | Show context in disasm mode |
| `disasmDepth` | `DISASM_DEPTH` | `t_disasm_level` | `DISASM_INNER` | Follow depth for disassembly range |
| `useDebugSym` | `USE_DEBUG_SYMBOLS` | bool | false | Use debug symbols |

Sources: [Settings.h:222-226](), [Settings.cpp:250-270]()

## Configuration File Format

TinyTracer uses a simple INI-style configuration format with key-value pairs separated by equals signs (`=`). Comments are supported using semicolon (`;`) prefixes.

### Example Configuration

The default `TinyTracer.ini` demonstrates the standard structure:

```ini
ENABLE_SHORT_LOGGING=True
FLUSH_INTERVAL=1
USE_DEBUG_SYMBOLS=False
FOLLOW_SHELLCODES=1
FOLLOW_CHILDPROCESSES=False
TRACE_RDTSC=False
TRACE_INT=False
TRACE_SYSCALL=True
LOG_SECTIONS_TRANSITIONS=True
LOG_SHELLCODES_TRANSITIONS=True
LOG_INDIRECT_CALLS=False
HEXDUMP_SIZE=8
HOOK_SLEEP=False
SLEEP_TIME=10
STOP_OFFSET_TIME=30
DISASM_CTX=False
DISASM_DEPTH=3
ANTIDEBUG=0
ANTIVM=0
EMULATE_HYPERV=False
EMULATE_SINGLE_STEP=True
LOG_RETURN_VALUE=False
FOLLOW_ARGS_RETURN=False
PARSE_EXPORTS=False
VOLUME_ID=0
```

Sources: [install32_64/TinyTracer.ini:1-59]()

### Boolean Value Formats

The configuration parser accepts multiple formats for boolean values via `loadBoolean`:
- **True values**: `True`, `on`, `yes`, or any non-zero integer
- **False values**: `False`, `off`, `no`, or `0`

Sources: [Settings.cpp:112-123]()

## Specialized Configuration Components

### Syscalls Table

The `SyscallsTable` class manages mapping between syscall IDs and function names. It supports loading from external files (typically `syscalls.txt`) and automatic name conversion between `Zw` and `Nt` prefixes.

```mermaid
classDiagram
    class SyscallsTable {
        -syscallToFuncName: map~int,string~
        +load(file): size_t
        +getName(syscallID): string
        +isSyscallFuncName(name): bool
        +isSyscallDll(dllName): bool
        +convertNameToNt(funcName): string
    }
    
    note for SyscallsTable "Identifies syscall functions:\n- Names starting with 'Zw'\n- Names starting with 'Nt' + uppercase\n- DLLs: ntdll, win32u"
```

The syscall detection logic identifies function names matching specific patterns and converts `Zw` prefixes to `Nt` for consistency.

Sources: [Settings.h:23-62](), [Settings.cpp:57-90]()

### Stop Offsets

The `StopOffset` structure represents execution breakpoints with optional hit count limits. Stop offsets are loaded from external files and stored as an ordered set in `Settings::stopOffsets`.

```mermaid
classDiagram
    class StopOffset {
        +rva: ADDRINT
        +times: size_t
        +StopOffset(rva, times)
        +load(sline, delimiter): bool
        +operator<(other): bool
    }
    
    note for StopOffset "Format: RVA[,times]\nExample: 0x1000,5\nStops at offset 0x1000 after 5 hits"
```

Stop offsets support comma-separated format with optional hit count specification.

Sources: [Settings.h:66-95](), [Settings.cpp:93-108](), [Settings.cpp:281-302]()

## Integration with TinyTracer Systems

The `Settings` class integrates with multiple TinyTracer subsystems:

```mermaid
flowchart TB
    SETTINGS["Settings Class"] --> FUNCWATCH["FuncWatchList<br/>Function Monitoring"]
    SETTINGS --> EXCLUDES["FuncList&lt;WFuncInfo&gt;<br/>Excluded Functions"]
    SETTINGS --> SYSCALLS["SyscallsTable<br/>Syscall Mapping"]
    SETTINGS --> OFFSETS["StopOffset Set<br/>Execution Breakpoints"]
    
    SETTINGS --> ANTIDEBUG["AntiDebug System"]
    SETTINGS --> ANTIVM["AntiVm System"]
    SETTINGS --> TRACER["TinyTracer Main"]
    SETTINGS --> LOGGING["TraceLog System"]
    
    ANTIDEBUG --> EVASION_WATCH["EvasionWatch<br/>t_watch_level"]
    ANTIVM --> EVASION_WATCH
```

Sources: [Settings.h:231-234](), [Settings.h:8-9]()

---

# Page: Settings System Architecture

# Settings System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings.cpp](Settings.cpp)
- [Settings.h](Settings.h)

</details>



## Purpose and Scope

This document describes the internal architecture of TinyTracer's settings system, which manages runtime configuration through INI files and provides centralized access to configuration parameters throughout the application. The settings system handles configuration validation, type conversion, and persistence of user preferences, as well as managing specialized data structures for syscall resolution and disassembly range checking.

For information about specific configuration options and their usage, see [Configuration Files](#4.2). For details on function monitoring configuration, see [Function Watch Lists](#4.3).

## Architecture Overview

The settings system is built around a central `Settings` class that coordinates multiple specialized configuration subsystems and provides a unified interface for configuration management.

```mermaid
graph TB
    subgraph "Configuration Input"
        INI["TinyTracer.ini<br/>Main Configuration"]
        SYSCALLS["syscalls.txt<br/>Syscall Mappings"]
        OFFSETS["offsets.txt<br/>Stop Points"]
    end
    
    subgraph "Settings System Core"
        SETTINGS["Settings Class<br/>Central Configuration Manager"]
        PARSER["INI Parser<br/>fillSettings()"]
        VALIDATOR["Type Validation<br/>loadBoolean(), loadInt()"]
    end
    
    subgraph "Specialized Subsystems"
        SYSCALL_TABLE["SyscallsTable<br/>Syscall ID Mapping"]
        FUNC_WATCH["FuncWatchList<br/>Function Monitoring"]
        STOP_OFFSETS["StopOffset Collection<br/>Execution Breakpoints"]
        DISASM_RANGES["DisasmRange Set<br/>Boundary Checking"]
    end
    
    subgraph "Configuration Categories"
        TRACE_CONFIG["Trace Configuration<br/>followShellcode, traceSYSCALL"]
        EVASION_CONFIG["Evasion Settings<br/>antidebug, antivm"]
        LOGGING_CONFIG["Logging Options<br/>shortLogging, hexdumpSize"]
        DEBUG_CONFIG["Debug Features<br/>useDebugSym, disasmCtx"]
    end
    
    INI --> PARSER
    SYSCALLS --> SYSCALL_TABLE
    OFFSETS --> STOP_OFFSETS
    
    PARSER --> SETTINGS
    VALIDATOR --> SETTINGS
    
    SETTINGS --> SYSCALL_TABLE
    SETTINGS --> FUNC_WATCH
    SETTINGS --> STOP_OFFSETS
    SETTINGS --> DISASM_RANGES
    
    SETTINGS --> TRACE_CONFIG
    SETTINGS --> EVASION_CONFIG
    SETTINGS --> LOGGING_CONFIG
    SETTINGS --> DEBUG_CONFIG
```

**Sources:** [Settings.h:145-236](), [Settings.cpp:166-229]()

## Core Settings Class Design

The `Settings` class serves as the central configuration repository, implementing a comprehensive set of configuration parameters with default values and type-safe access methods.

```mermaid
classDiagram
    class Settings {
        +t_shellc_options followShellcode
        +bool followChildprocesses
        +bool traceRDTSC
        +bool traceSYSCALL
        +bool logSectTrans
        +bool shortLogging
        +size_t hexdumpSize
        +t_watch_level antidebug
        +t_watch_level antivm
        +SyscallsTable syscallsTable
        +FuncWatchList funcWatch
        +set~StopOffset~ stopOffsets
        +set~DisasmRange~ disasmRanges
        +loadINI(filename) bool
        +saveINI(filename) bool
        +stripComments(str) void
        +loadStopOffsetsList(filename, offsetsList) size_t
        +findInDisasmRange(addr, rangeLabel) t_disasm_status
    }
    
    class SyscallsTable {
        -map~int,string~ syscallToFuncName
        +load(filename) size_t
        +getName(syscallID) string
        +count() size_t
        +isSyscallFuncName(name) bool
        +isSyscallDll(dllName) bool
        +convertNameToNt(funcName) string
    }
    
    class StopOffset {
        +ADDRINT rva
        +size_t times
        +load(sline, delimiter) bool
        +operator<(other) bool
    }

    class DisasmRange {
        +ADDRINT start
        +ADDRINT stop
        +string label
        +isInRange(addr) bool
    }
    
    Settings *-- SyscallsTable : "contains"
    Settings *-- StopOffset : "manages collection"
    Settings *-- DisasmRange : "manages set"
    
    note for Settings "Default constructor initializes\nall configuration with\nsafe default values"
    note for SyscallsTable "Maps syscall IDs to\nfunction names for\nruntime resolution"
```

**Sources:** [Settings.h:23-62](), [Settings.h:66-95](), [Settings.h:98-127](), [Settings.h:145-236]()

## Configuration Data Structures

The settings system employs specialized data structures to handle different types of configuration data with appropriate validation and type safety.

### Enumerated Configuration Types

The system uses several enumerations to define behavior levels for shellcode following, disassembly depth, and instrumentation status.

*   **`t_shellc_options`**: Defines how the tracer follows shellcode execution, from `SHELLC_DO_NOT_FOLLOW` to `SHELLC_FOLLOW_ANY` [Settings.h:11-17]().
*   **`t_disasm_level`**: Controls disassembly depth, including `DISASM_DISABLED`, `DISASM_OUTER`, `DISASM_INNER`, and `DISASM_FOLLOW_THREADS` [Settings.h:137-143]().
*   **`t_disasm_status`**: Tracks the state of the instruction pointer relative to defined disassembly ranges: `DISASM_NONE`, `DISASM_START`, `DISASM_IN_RANGE`, or `DISASM_STOP` [Settings.h:129-135]().

### Stop Offset Management

The `StopOffset` structure provides execution control capabilities by defining specific addresses where execution should pause. It is typically loaded from a dedicated file via `Settings::loadStopOffsetsList` [Settings.h:149]().

| Field | Type | Purpose |
|-------|------|---------|
| `rva` | `ADDRINT` | Relative virtual address for the stop point [Settings.h:68]() |
| `times` | `size_t` | Number of times to trigger before stopping (optional) [Settings.h:69]() |

**Sources:** [Settings.h:66-95](), [Settings.cpp:93-108]()

### Disassembly Range Boundary Checking

The `DisasmRange` structure defines memory boundaries where detailed instruction disassembly is required. The `Settings::findInDisasmRange` function iterates through these ranges to determine if a given address falls within a monitored boundary [Settings.h:187-204]().

**Sources:** [Settings.h:98-127](), [Settings.cpp:130-155]()

## INI File Processing Pipeline

The settings system implements a robust INI file processing pipeline that handles parsing, validation, and type conversion.

```mermaid
flowchart TD
    subgraph "Input Processing"
        FILE_READ["File Reading<br/>std::ifstream"]
        LINE_PARSE["Line-by-Line Parsing<br/>std::getline"]
        COMMENT_STRIP["Comment Stripping<br/>stripComments()"]
    end
    
    subgraph "Parsing Engine"
        DELIM_SPLIT["Delimiter Splitting<br/>DELIM '='"]
        KEY_EXTRACT["Key Extraction<br/>args[0]"]
        VALUE_EXTRACT["Value Extraction<br/>args[1]"]
        TRIM_SPACES["Whitespace Trimming<br/>util::trim()"]
    end
    
    subgraph "Type Conversion"
        BOOL_CONVERT["Boolean Conversion<br/>loadBoolean()"]
        INT_CONVERT["Integer Conversion<br/>util::loadInt()"]
        ENUM_CONVERT["Enum Conversion<br/>ConvertShcOption() / ConvertDisasmLevel()"]
    end
    
    subgraph "Settings Assignment"
        FIELD_UPDATE["Field Assignment<br/>fillSettings()"]
        SUCCESS_FLAG["isFilled = true"]
    end
    
    FILE_READ --> LINE_PARSE
    LINE_PARSE --> COMMENT_STRIP
    COMMENT_STRIP --> DELIM_SPLIT
    
    DELIM_SPLIT --> KEY_EXTRACT
    DELIM_SPLIT --> VALUE_EXTRACT
    KEY_EXTRACT --> TRIM_SPACES
    VALUE_EXTRACT --> TRIM_SPACES
    
    TRIM_SPACES --> BOOL_CONVERT
    TRIM_SPACES --> INT_CONVERT
    TRIM_SPACES --> ENUM_CONVERT
    
    BOOL_CONVERT --> FIELD_UPDATE
    INT_CONVERT --> FIELD_UPDATE
    ENUM_CONVERT --> FIELD_UPDATE
    
    FIELD_UPDATE --> SUCCESS_FLAG
```

**Sources:** [Settings.cpp:112-123](), [Settings.cpp:166-229](), [Settings.cpp:231-237]()

## Configuration Key Mapping

The settings system uses a comprehensive key mapping system that associates INI file keys with specific configuration fields through case-insensitive string matching in `fillSettings`.

| Configuration Key | Settings Field | Type | Default Value |
|-------------------|----------------|------|---------------|
| `FOLLOW_SHELLCODES` | `followShellcode` | `t_shellc_options` | `SHELLC_FOLLOW_FIRST` |
| `TRACE_SYSCALL` | `traceSYSCALL` | `bool` | `true` |
| `ANTIDEBUG` | `antidebug` | `t_watch_level` | `WATCH_DISABLED` |
| `ANTIVM` | `antivm` | `t_watch_level` | `WATCH_DISABLED` |
| `ENABLE_SHORT_LOGGING` | `shortLogging` | `bool` | `true` |
| `HEXDUMP_SIZE` | `hexdumpSize` | `size_t` | `8` |
| `EMULATE_HYPERV` | `isHyperVSet` | `bool` | `false` |
| `LOG_RETURN_VALUE` | `logReturn` | `bool` | `false` |
| `DISASM_DEPTH` | `disasmDepth` | `t_disasm_level` | `DISASM_INNER` |

**Sources:** [Settings.cpp:12-36](), [Settings.h:153-178](), [Settings.cpp:180-227]()

## Configuration Serialization via saveINI

The `Settings::saveINI` function allows the current runtime configuration to be serialized back to an INI file. This is used to persist changes or generate template configurations. It maps internal fields back to their string representations using helpers like `booleanToStr` and `rangesToStr` [Settings.cpp:125-128](), [Settings.cpp:157-164]().

**Sources:** [Settings.cpp:241-294]()

## Type Validation and Safety

The settings system implements comprehensive type validation to ensure configuration integrity and prevent runtime errors.

### Boolean Value Processing

The `loadBoolean()` function provides flexible boolean parsing that accepts multiple string representations:
- **True values**: "True", "on", "yes", or any non-zero integer [Settings.cpp:114-115](), [Settings.cpp:122]().
- **False values**: "False", "off", "no", or zero integer [Settings.cpp:117-118](), [Settings.cpp:121]().

### Integer and Range Processing

Integer configuration uses `util::loadInt()` [Settings.cpp:120](). Memory ranges for disassembly are parsed via `parseRange`, which expects a comma-separated format `start,stop,label` [Settings.cpp:130-155]().

### Enumeration Validation

Enumerated types use dedicated conversion functions like `ConvertShcOption` and `ConvertDisasmLevel` that validate input ranges and provide fallback to the last valid option if the value exceeds defined bounds [Settings.cpp:38-45](), [Settings.cpp:47-54]().

**Sources:** [Settings.cpp:38-54](), [Settings.cpp:112-155]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings.h](Settings.h)
- [install32_64/TinyTracer.ini](install32_64/TinyTracer.ini)
- [install32_64/excluded.txt](install32_64/excluded.txt)
- [install32_64/params.txt](install32_64/params.txt)

</details>



This document provides a comprehensive reference for TinyTracer's configuration files, including the main configuration file format, auxiliary configuration files, and the relationship between configuration options and runtime behavior. For information about the internal Settings system architecture that processes these files, see [Settings System Architecture](#4.1). For details on function monitoring configuration, see [Function Watch Lists](#4.3).

## Overview

TinyTracer uses multiple configuration files to control its instrumentation behavior, monitoring scope, and anti-analysis capabilities. The primary configuration is handled through `TinyTracer.ini`, while auxiliary files provide specialized configuration for function watching, exclusions, and execution control.

## Configuration File Architecture

The `Settings` class acts as the central repository for all configuration data, populating its members from various files during initialization.

### Data Flow from Configuration Files

Title: Configuration Data Mapping
```mermaid
graph TB
    subgraph "Configuration Files"
        INI["TinyTracer.ini<br/>(Main Settings)"]
        PARAMS["params.txt<br/>(Watch List)"]
        EXCLUDED["excluded.txt<br/>(Exclusion List)"]
        SYSCALLS["syscalls.txt<br/>(Syscall Mapping)"]
        STOP_OFF["stop_offsets.txt<br/>(Breakpoints)"]
    end
    
    subgraph "Settings Class Entities"
        S_VARS["Settings Member Variables<br/>(bool, int, t_shellc_options)"]
        S_FUNC["FuncWatchList funcWatch"]
        S_EXCL["FuncList excludedFuncs"]
        S_SYS["SyscallsTable syscallsTable"]
        S_STOP["std::set&lt;StopOffset&gt; stopOffsets"]
    end
    
    INI -- "loadINI()" --> S_VARS
    PARAMS -- "funcWatch.load()" --> S_FUNC
    EXCLUDED -- "loadExcluded()" --> S_EXCL
    SYSCALLS -- "syscallsTable.load()" --> S_SYS
    STOP_OFF -- "loadStopOffsetsList()" --> S_STOP
```
Sources: [Settings.h:145-233](), [Settings.h:23-62](), [Settings.h:66-95]()

## Primary Configuration File (TinyTracer.ini)

The main configuration file `TinyTracer.ini` uses a standard INI format with key-value pairs that control TinyTracer's core behavior.

### Basic Logging Configuration

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `ENABLE_SHORT_LOGGING` | Boolean | True | Use short call logging without full DLL paths [Settings.h:212]() |
| `USE_DEBUG_SYMBOLS` | Boolean | False | Enable debug symbol resolution [Settings.h:222]() |
| `HEXDUMP_SIZE` | Integer | 8 | Size of memory hexdumps in trace output [Settings.h:215]() |
| `LOG_RETURN_VALUE` | Boolean | False | Log function return values [Settings.h:227]() |
| `FOLLOW_ARGS_RETURN` | Boolean | False | Log changes to arguments and return pointers [Settings.h:228]() |
| `FLUSH_INTERVAL` | Integer | 1 | Interval (seconds) to force log flush; 0=every write, -1=disabled [Settings.h:213]() |

### Shellcode and Process Tracking

The `FOLLOW_SHELLCODES` option uses the `t_shellc_options` enumeration to define how the tracer handles code execution outside of known modules.

Title: Shellcode Following Logic
```mermaid
graph LR
    subgraph "t_shellc_options Enum"
        S0["SHELLC_DO_NOT_FOLLOW (0)"]
        S1["SHELLC_FOLLOW_FIRST (1)"]
        S2["SHELLC_FOLLOW_RECURSIVE (2)"]
        S3["SHELLC_FOLLOW_ANY (3)"]
    end
    
    subgraph "Behavior"
        B0["Main module only"]
        B1["First shellcode from main"]
        B2["Recursive shellcode calls"]
        B3["All shellcode transitions"]
    end
    
    S0 --> B0
    S1 --> B1
    S2 --> B2
    S3 --> B3
```
Sources: [Settings.h:11-17](), [install32_64/TinyTracer.ini:7-12]()

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `FOLLOW_CHILDPROCESSES` | Boolean | False | Whether to trace child processes [Settings.h:206]() |
| `LOG_SECTIONS_TRANSITIONS` | Boolean | True | Log transitions between code sections [Settings.h:210]() |
| `LOG_SHELLCODES_TRANSITIONS` | Boolean | True | Log transitions to/from shellcodes [Settings.h:211]() |
| `LOG_INDIRECT_CALLS` | Boolean | False | Log indirect function calls [Settings.h:214]() |

### Instruction Tracing Options

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `TRACE_RDTSC` | Boolean | False | Trace RDTSC timestamp instructions [Settings.h:207]() |
| `TRACE_INT` | Boolean | False | Trace interrupt instructions [Settings.h:208]() |
| `TRACE_SYSCALL` | Boolean | True | Trace syscall instructions (syscall, int 2Eh, sysenter) [Settings.h:209]() |

### Anti-Analysis Configuration

Both `ANTIDEBUG` and `ANTIVM` use levels defined in `t_watch_level` (from `EvasionWatch.h`).

| Setting | Type | Values | Purpose |
|---------|------|--------|---------|
| `ANTIDEBUG` | Integer | 0-2 | 0: Disabled, 1: Standard, 2: Deep [install32_64/TinyTracer.ini:35-39]() |
| `ANTIVM` | Integer | 0-1 | 0: Disabled, 1: Standard [install32_64/TinyTracer.ini:40-43]() |
| `EMULATE_HYPERV` | Boolean | False | Emulate HyperV via CPUID to influence protectors like VMProtect [Settings.h:223]() |
| `EMULATE_SINGLE_STEP` | Boolean | True | Throw SINGLE_STEP exception if Trap Flag is set [Settings.h:224]() |

### Disassembly Mode Configuration

Disassembly behavior is controlled by the `t_disasm_level` enum, which determines the depth of instruction tracing when a range is active.

| Setting | Type | Values | Purpose |
|---------|------|--------|---------|
| `DISASM_DEPTH` | Integer | 0-3 | 0: Disabled, 1: Linear range only, 2: Follow calls, 3: Follow new threads [Settings.h:137-143]() |
| `DISASM_CTX` | Boolean | False | Show registers changed by every instruction in disasm mode [Settings.h:225]() |

Sources: [Settings.h:174](), [install32_64/TinyTracer.ini:26-34]()

## Auxiliary Configuration Files

### Function Watch Lists and Exclusions

TinyTracer uses separate text files to manage which APIs are monitored or ignored.

*   **`params.txt`**: Defines functions to monitor and the number of parameters to log. Format: `dll;function;param_count`. [install32_64/params.txt:1-5]()
*   **`excluded.txt`**: Lists functions that should be ignored by the tracer to reduce noise. [install32_64/excluded.txt:1]()

### Stop Offsets Configuration

The `stop_offsets.txt` file defines execution breakpoints where TinyTracer will pause the process. This is managed by the `StopOffset` struct.

| Component | Type | Purpose |
|-----------|------|---------|
| `rva` | ADDRINT | Relative virtual address for breakpoint [Settings.h:68]() |
| `times` | size_t | Number of times to trigger before stopping [Settings.h:69]() |
| `STOP_OFFSET_TIME` | Integer | Duration (seconds) to pause execution at the offset [Settings.h:219]() |

### Syscalls Table

The `SyscallsTable` class maps syscall IDs to function names, allowing TinyTracer to resolve `Nt`/`Zw` functions during syscall monitoring.

Title: Syscall Resolution Logic
```mermaid
graph LR
    subgraph "Input Source"
        SYS_FILE["syscalls.txt"]
    end
    
    subgraph "SyscallsTable Class"
        MAP["syscallToFuncName map&lt;int, string&gt;"]
        LOAD["load(filename)"]
        GET["getName(syscallID)"]
    end
    
    subgraph "Utility Methods"
        IS_SYS["isSyscallFuncName()"]
        CONV["convertNameToNt()"]
    end
    
    SYS_FILE -- "Parsed by" --> LOAD
    LOAD -- "Populates" --> MAP
    GET -- "Lookups" --> MAP
    IS_SYS -- "Checks prefix" --> ZW_NT["Zw/Nt Prefix"]
    CONV -- "Normalizes" --> NT_ONLY["Nt Prefix"]
```
Sources: [Settings.h:23-62]()

## File Format Specifications

### INI File Format
- **Boolean**: `True` or `False`.
- **Numeric**: Decimal integers (e.g., `HEXDUMP_SIZE=8`) or Hexadecimal (e.g., `VOLUME_ID=0`).
- **Comments**: Lines starting with `;` are ignored. [Settings.h:148]()

### Stop Offsets File Format
The `StopOffset::load` function parses lines using a delimiter (usually `;` or `,`).
- Format: `RVA;Count` (e.g., `1234;1`). [Settings.h:89]()

### Params File Format
- Format: `Module;FunctionName;ParamCount` (e.g., `kernel32;LoadLibraryW;1`). [install32_64/params.txt:1]()

Sources: [Settings.h:145-233](), [install32_64/TinyTracer.ini:1-59]()

---

# Page: Function Watch Lists

# Function Watch Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FuncWatch.cpp](FuncWatch.cpp)
- [FuncWatch.h](FuncWatch.h)
- [README.md](README.md)
- [install32_64/excluded.txt](install32_64/excluded.txt)
- [install32_64/params.txt](install32_64/params.txt)

</details>



Function Watch Lists provide TinyTracer with the ability to selectively monitor specific API functions and system calls during program execution. This system allows users to define which functions should be traced, logged, and analyzed, enabling targeted monitoring of critical operations without the overhead of tracing every function call.

This page covers the configuration and internal architecture of function watch lists, including the `FuncWatchList` class and the specific data structures used for API and syscall tracking.

## Watch List Types

TinyTracer supports two distinct types of monitoring targets through its watch list system: Windows API functions and system calls.

### API Function Monitoring

API function monitoring tracks calls to specific functions within loaded DLLs. Each monitored function is defined by its DLL name, function name, and optional parameter count for enhanced logging. The `WFuncInfo` structure handles the storage and parsing of this data.

```mermaid
flowchart TD
    WFuncInfo["WFuncInfo (struct)"] --> dllName["dllName: std::string"]
    WFuncInfo --> funcName["funcName: std::string"] 
    WFuncInfo --> paramCount["paramCount: size_t"]
    
    WFuncInfo --> load["load(line, delimiter)"]
    WFuncInfo --> update["update(func_info)"]
    WFuncInfo --> isValid["isValid()"]
```

**API Function Watch List Format**
- Format: `DLL_NAME;FUNCTION_NAME;PARAMETER_COUNT`
- Example: `kernel32;LoadLibraryW;1` [install32_64/params.txt:1]()
- Example: `advapi32;RegQueryValueW;3` [install32_64/params.txt:4]()

Sources: [FuncWatch.h:26-57](), [FuncWatch.cpp:7-31](), [install32_64/params.txt:1-5]()

### System Call Monitoring

System call monitoring tracks direct system calls by their numerical identifiers. This enables detection of programs that bypass Windows API layers. The `WSyscallInfo` structure manages syscall IDs and parameter counts.

```mermaid
flowchart TD
    WSyscallInfo["WSyscallInfo (struct)"] --> syscallId["syscallId: uint32_t"]
    WSyscallInfo --> paramCount["paramCount: size_t"]
    WSyscallInfo --> INVALID_SYSCALL["INVALID_SYSCALL = -1"]
    
    WSyscallInfo --> load["load(line, delimiter)"]
    WSyscallInfo --> update["update(syscall_info)"]
    WSyscallInfo --> formatSyscallName["formatSyscallName(syscallID)"]
```

**System Call Watch List Format**
- Format: `<SYSCALL>;0xSYSCALL_ID;PARAMETER_COUNT`
- Example: `<SYSCALL>;0x26;3` (Note: ID is parsed as hexadecimal in `WSyscallInfo::load`) [FuncWatch.cpp:51-55]()

Sources: [FuncWatch.h:59-81](), [FuncWatch.cpp:35-69]()

## Configuration File Format

Watch lists are defined in text files (typically `params.txt`) using a semicolon-delimited format. The system supports comments and mixed content within the same file.

### File Structure

```mermaid
flowchart LR
    file["Watch List File (e.g. params.txt)"] --> comment["# Comment Lines"]
    file --> api["API Function Lines"]
    file --> syscall["Syscall Lines"]
    file --> empty["Empty Lines"]
    
    api --> format1["dll;function;paramcount"]
    syscall --> format2["<SYSCALL>;0xID;paramcount"]
```

### Parsing Rules

| Element | Format | Example | Notes |
|---------|--------|---------|-------|
| Comments | `# comment text` | `# System file operations` | Ignored in `FuncWatchList::loadList` [FuncWatch.cpp:100-102]() |
| API Functions | `dll;function;params` | `kernel32;CreateFileW;6` | Third parameter optional [FuncWatch.cpp:17-20]() |
| System Calls | `<SYSCALL>;0xID;params` | `<SYSCALL>;0x3e;4` | ID parsed via `util::loadInt` [FuncWatch.cpp:52]() |
| Empty Lines | (blank) | | Ignored during parsing [FuncWatch.cpp:100]() |

The delimiter is defined as `LIST_DELIMITER` with value `;` in [FuncWatch.h:14]().

Sources: [FuncWatch.cpp:84-121](), [FuncWatch.h:14](), [install32_64/params.txt:1-5]()

## Exclusion Lists

TinyTracer supports exclusion lists (typically `excluded.txt`) to prevent monitoring of specific functions. This is managed by the `FuncList<WFuncInfo>` template.

### Exclusion Processing

```mermaid
flowchart TD
    parse["FuncWatchList::loadList"] --> check_exclusion["FuncList::contains"]
    check_exclusion --> excluded{"Function Excluded?"}
    excluded -->|Yes| skip["Skip Function"]
    excluded -->|No| add["appendFunc()"]
    
    exclusion_file["excluded.txt"] --> exclusion_list["FuncList&lt;WFuncInfo&gt;"]
    exclusion_list --> check_exclusion
```

The exclusion system uses case-insensitive matching for DLL names (via `util::getDllName` and `util::iequals`) and function names. When loading a watch list, each function is checked against the exclusion list before being added to the active monitoring set.

Sources: [FuncWatch.cpp:113-118](), [FuncWatch.h:99-115](), [install32_64/excluded.txt:1]()

## Implementation Architecture

The function watch list system is built around a template-based architecture in `FuncWatch.h` that supports both API functions and system calls through a unified interface.

### Class Hierarchy

```mermaid
classDiagram
    class RoutineInfo {
        +size_t paramCount
        +load(line, delimiter)* bool
        +isValid()* bool
    }
    
    class WFuncInfo {
        +string dllName
        +string funcName
        +load(line, delimiter) bool
        +update(func_info) bool
        +isValid() bool
    }
    
    class WSyscallInfo {
        +uint32_t syscallId
        +INVALID_SYSCALL uint32_t
        +formatSyscallName(syscallID) string
        +load(line, delimiter) bool
        +update(syscall_info) bool
        +isValid() bool
    }
    
    class FuncList_T_ {
        +vector~T~ funcs
        +isEmpty() bool
        +contains(dll_name, func) bool
        +appendFunc(func_info) bool
        +loadList(filename) size_t
        +findFunc(dllName, funcName) T*
    }
    
    class FuncWatchList {
        +map~uint32_t, WSyscallInfo~ syscalls
        +isEmpty() bool
        +loadList(filename, exclusions) size_t
        -appendSyscall(syscall_info) void
    }
    
    RoutineInfo <|-- WFuncInfo
    RoutineInfo <|-- WSyscallInfo
    FuncList_T_ <|-- FuncWatchList : T=WFuncInfo
```

### Loading and Management Flow

The `FuncWatchList::loadList` method orchestrates the parsing of the configuration file, distinguishing between syscall entries and standard API entries.

```mermaid
flowchart TD
    start["FuncWatchList::loadList(filename, exclusions)"] --> open["Open std::ifstream"]
    open --> read_line["myfile.getline(line, 300)"]
    read_line --> empty_check{"Empty or #?"}
    empty_check -->|Yes| read_line
    empty_check -->|No| try_syscall["WSyscallInfo::load"]
    
    try_syscall --> syscall_valid{"Success?"}
    syscall_valid -->|Yes| add_syscall["appendSyscall()"]
    syscall_valid -->|No| try_function["WFuncInfo::load"]
    
    try_function --> func_valid{"Success?"}
    func_valid -->|Yes| check_exclusion["exclusions->contains?"]
    func_valid -->|No| read_line
    
    check_exclusion --> excluded{"Yes?"}
    excluded -->|Yes| read_line
    excluded -->|No| add_func["appendFunc()"]
    
    add_syscall --> read_line
    add_func --> read_line
    read_line --> eof{"myfile.eof()?"}
    eof -->|No| read_line
    eof -->|Yes| return_count["Return total added"]
```

The system maintains separate collections for API functions (`std::vector<WFuncInfo> funcs` in `FuncList`) and system calls (`std::map<uint32_t, WSyscallInfo> syscalls` in `FuncWatchList`), allowing efficient lookup during instrumentation.

Sources: [FuncWatch.h:84-191](), [FuncWatch.cpp:73-121]()

---

# Page: Monitoring and Logging

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TinyTracer.h](TinyTracer.h)
- [TraceLog.cpp](TraceLog.cpp)
- [TraceLog.h](TraceLog.h)
- [TrackReturns.cpp](TrackReturns.cpp)
- [TrackReturns.h](TrackReturns.h)

</details>



TinyTracer provides comprehensive monitoring and logging capabilities for dynamic binary analysis. This system captures execution events, function calls, system interactions, and anti-analysis activities, producing detailed trace files for malware analysis and reverse engineering.

This page covers the overall monitoring and logging architecture. For specific implementations, see [Trace Logging System](#5.1) for output generation, [Function Call Monitoring](#5.2) for call tracking, [Process and Module Information](#5.3) for system state monitoring, and [Return Value Tracking](#5.4) for advanced parameter analysis.

## Architecture Overview

TinyTracer's monitoring system operates as a centralized logging hub that receives events from multiple monitoring subsystems. The `TraceLog` class serves as the primary output engine [TraceLog.h:9-114](), while the `RetTracker` namespace manages advanced call/return correlation and memory state snapshots [TrackReturns.cpp:52-146]().

```mermaid
graph TB
    subgraph "PIN Instrumentation Layer"
        PIN_CALLBACKS["PIN Callbacks"]
        FUNCTION_HOOKS["Function Hooks"]
        SYSCALL_HOOKS["Syscall Hooks"]
        INSTRUCTION_HOOKS["Instruction Hooks"]
    end
    
    subgraph "Monitoring Sources"
        ANTI_DEBUG["AntiDebug System"]
        ANTI_VM["AntiVm System"] 
        FUNC_MONITOR["Function Call Monitor"]
        RET_TRACKER["RetTracker (TrackReturns.cpp)"]
        PROC_INFO["ProcessInfo"]
        MOD_INFO["ModuleInfo"]
        ADDR_MONITOR["Address Monitor"]
    end
    
    subgraph "Configuration System"
        FUNC_WATCH["FuncWatchList"]
        EXCLUSIONS["Exclusion Lists"]
        SETTINGS["m_Settings (Settings.h)"]
    end
    
    subgraph "Core Logging Engine"
        TRACE_LOG["traceLog (TraceLog.h)"]
        OUTPUT_FILE["Output .tag File"]
    end
    
    PIN_CALLBACKS --> FUNC_MONITOR
    FUNCTION_HOOKS --> FUNC_MONITOR
    SYSCALL_HOOKS --> FUNC_MONITOR
    INSTRUCTION_HOOKS --> ADDR_MONITOR
    
    FUNC_WATCH --> FUNC_MONITOR
    EXCLUSIONS --> FUNC_MONITOR
    SETTINGS --> TRACE_LOG
    SETTINGS --> RET_TRACKER
    
    ANTI_DEBUG --> TRACE_LOG
    ANTI_VM --> TRACE_LOG
    FUNC_MONITOR --> TRACE_LOG
    RET_TRACKER --> TRACE_LOG
    PROC_INFO --> TRACE_LOG
    MOD_INFO --> TRACE_LOG
    ADDR_MONITOR --> TRACE_LOG
    
    TRACE_LOG --> OUTPUT_FILE
```

Sources: [TraceLog.h:9-114](), [TrackReturns.cpp:52-146](), [TinyTracer.h:9-10]()

## Event Types and Logging Methods

The `TraceLog` class provides specialized logging methods for different types of execution events. Each method formats events consistently using the `DELIMITER` (`;`) and hexadecimal addresses [TraceLog.h:12]().

| Event Type | Method | Description |
|------------|--------|-------------|
| Function Calls | `logCall()` | API function invocations with module and function names [TraceLog.cpp:6-28]() |
| Function Returns | `logCallRet()` | Return from monitored functions with correlation [TraceLog.cpp:44-63]() |
| Indirect Calls | `logIndirectCall()` | Calls to dynamically resolved addresses with disassembly [TraceLog.cpp:76-91]() |
| System Calls | `logSyscall()` | System call invocations with IDs and names [TraceLog.cpp:120-135]() |
| Instructions | `logInstruction()` | Individual instruction execution with mnemonics [TraceLog.cpp:93-118]() |
| Section Changes | `logSectionChange()` | Transitions between memory sections [TraceLog.cpp:66-74]() |
| Generic Events | `logLine()` | Thread-safe formatted log entries [TraceLog.cpp:137-145]() |

```mermaid
flowchart LR
    subgraph "Event Sources"
        API_CALLS["API Function Calls"]
        SYSCALLS["System Calls"]
        INSTRUCTIONS["Individual Instructions"]
        SECTIONS["Section Transitions"]
        RETURNS["Function Returns"]
        INDIRECT["Indirect Calls"]
    end
    
    subgraph "TraceLog Methods (TraceLog.cpp)"
        LOG_CALL["logCall()"]
        LOG_SYSCALL["logSyscall()"]
        LOG_INSTRUCTION["logInstruction()"]
        LOG_SECTION["logSectionChange()"]
        LOG_RET["logCallRet()"]
        LOG_INDIRECT["logIndirectCall()"]
    end
    
    subgraph "Output Formatting Logic"
        DELIMITER["DELIMITER (';')"]
        HEX_ADDR["Hex Addresses"]
        MODULE_INFO["util::getDllName()"]
        RVA_FORMAT["RVA Calculation"]
    end
    
    API_CALLS --> LOG_CALL
    SYSCALLS --> LOG_SYSCALL
    INSTRUCTIONS --> LOG_INSTRUCTION
    SECTIONS --> LOG_SECTION
    RETURNS --> LOG_RET
    INDIRECT --> LOG_INDIRECT
    
    LOG_CALL --> DELIMITER
    LOG_SYSCALL --> DELIMITER
    LOG_INSTRUCTION --> DELIMITER
    LOG_SECTION --> DELIMITER
    LOG_RET --> DELIMITER
    LOG_INDIRECT --> DELIMITER
    
    DELIMITER --> HEX_ADDR
    DELIMITER --> MODULE_INFO
    DELIMITER --> RVA_FORMAT
```

Sources: [TraceLog.h:41-51](), [TraceLog.cpp:6-155]()

## Return Value and Parameter Tracking

The `RetTracker` subsystem extends basic logging by tracking function results and memory modifications across the call lifecycle. It utilizes Thread Local Storage (TLS) to maintain a `CallStack` of `CallInfo` structures for each thread [TrackReturns.cpp:15-31]().

Key capabilities include:
- **Call State Preservation**: Capturing arguments and taking memory snapshots via `MakeMemorySnapshot` at the time of the call [TrackReturns.cpp:81-98]().
- **Change Detection**: Comparing post-call memory state with snapshots using `IsMemorySame` to detect buffers modified by the API [TrackReturns.cpp:101-121]().
- **Return Correlation**: Mapping `HandleFunctionReturn` events back to their original calls using the stored `returnAddress` [TrackReturns.cpp:189-213]().

Sources: [TrackReturns.cpp:52-213](), [TrackReturns.h:8-21]()

## Output File Format

TinyTracer generates trace files with a consistent semicolon-delimited format. The `TraceLog` class manages the file lifecycle, including periodic flushing based on `m_flushInterval` [TraceLog.h:33-36]().

### Address Formatting
- **Absolute addresses**: `> BaseAddress+RVA;event_data` [TraceLog.cpp:11-15]()
- **RVA only**: `RVA;event_data` [TraceLog.cpp:14-15]()
- **Module-relative**: Uses `util::getDllName` for concise logging when `m_shortLog` is enabled [TraceLog.cpp:17-23]().

### Event Format Examples
```
> 140000000+1234;called: kernel32.CreateFileA
5678;SYSCALL:0x55(NtCreateFile)
> 140000000+9abc;section: [.text]
def0;RET from: [140000000+1234] -> kernel32.CreateFileA
```

The `TraceLog::logLine` method ensures thread safety during writes using `m_fileMutex` [TraceLog.cpp:139]().

Sources: [TraceLog.h:12](), [TraceLog.h:105-113](), [TraceLog.cpp:9-28](), [TraceLog.cpp:137-145]()

---

# Page: Trace Logging System

# Trace Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TraceLog.cpp](TraceLog.cpp)
- [TraceLog.h](TraceLog.h)

</details>



The Trace Logging System is TinyTracer's core output mechanism, responsible for capturing and writing execution traces to `.tag` files. This system provides structured logging of function calls, returns, instruction execution, system calls, and memory section transitions during dynamic analysis. The `TraceLog` class serves as the central component that formats and writes all trace events in a standardized format for post-analysis processing.

For information about configuring what gets logged, see [Function Watch Lists](#4.3). For details about the broader monitoring framework, see [Monitoring and Logging](#5).

## Architecture Overview

The Trace Logging System is built around the `TraceLog` class, which provides a unified interface for writing various types of execution events to output files. The system operates as a thread-safe logger that manages file I/O, formatting, and periodic flushing for all trace events.

### Data Flow and Code Entity Mapping

The following diagram illustrates how the Trace Logging System bridges high-level analysis events to specific code entities and the final output.

```mermaid
graph TB
    subgraph "Instrumentation Layer"
        INST["Instrumentation Callbacks"]
    end
    
    subgraph "TraceLog System [TraceLog.h/cpp]"
        LOG_CLASS["class TraceLog"]
        
        subgraph "Event Handlers"
            LOG_CALL["TraceLog::logCall"]
            LOG_RET["TraceLog::logCallRet"]
            LOG_SEC["TraceLog::logSectionChange"]
            LOG_SYS["TraceLog::logSyscall"]
        end
        
        subgraph "Internal Mechanics"
            LOG_LINE["TraceLog::logLine"]
            MUTEX["m_fileMutex (std::mutex)"]
            FLUSH["TraceLog::autoFlush / maybeFlush"]
        end
    end
    
    subgraph "Storage"
        FSTREAM["m_traceFile (std::ofstream)"]
        TAG_FILE[".tag Output File"]
    end
    
    INST --> LOG_CALL
    INST --> LOG_RET
    INST --> LOG_SEC
    INST --> LOG_SYS
    
    LOG_CALL --> LOG_LINE
    LOG_RET --> LOG_LINE
    LOG_SEC --> LOG_LINE
    LOG_SYS --> LOG_LINE
    
    LOG_LINE --> MUTEX
    MUTEX --> FSTREAM
    FSTREAM --> FLUSH
    FLUSH --> TAG_FILE
```

**Sources:** [TraceLog.h:9-114](), [TraceLog.cpp:1-155]()

## TraceLog Class Structure

The `TraceLog` class provides the core logging functionality with a clean, method-based interface for different event types. Each logging method handles specific formatting requirements and address resolution (e.g., converting absolute addresses to RVAs).

```mermaid
classDiagram
    class TraceLog {
        -string m_logFileName
        -ofstream m_traceFile
        -bool m_shortLog
        -mutex m_fileMutex
        -milliseconds m_flushInterval
        +DELIMITER : char = ';'
        
        +init(fileName, is_short, flushIntervalSeconds)
        +logCall(prevModuleBase, prevAddr, isRVA, module, func)
        +logCall(prevBase, prevAddr, calledPageBase, callAddr)
        +logCallRet(prevBase, prevAddr, retPageBase, retAddr, module, func)
        +logSectionChange(addr, sectionName)
        +logNewSectionCalled(addFrom, prevSection, currSection)
        +logIndirectCall(prevModuleBase, prevAddr, isRVA, calledBase, callRVA, disasm)
        +logInstruction(base, rva, mnem, param)
        +logSyscall(base, rva, param, funcName)
        +logLine(str, forceFlush)
        
        #createFile(reset) bool
        #maybeFlush(forceFlush) bool
        #autoFlush(forceFlush, close)
    }
```

**Sources:** [TraceLog.h:9-114](), [TraceLog.cpp:6-155]()

## Output Format and Structure

The TraceLog system produces structured output using a semicolon delimiter (defined as `DELIMITER` in [TraceLog.h:12]()). Each line represents a single execution event with standardized formatting for addresses, modules, and function information.

### Address Format and RVA Conversion

The system uses a consistent address representation scheme. It frequently converts absolute addresses to Relative Virtual Addresses (RVA) by subtracting the module base [TraceLog.cpp:9-14]().

| Format | Description | Example |
|--------|-------------|---------|
| `> BASE+RVA` | Module base + relative virtual address | `> 140000000+1234` |
| `RVA` | Direct RVA when context is clear | `1234` |
| `[BASE + RVA]` | Bracketed format for indirect references | `[140000000 + 1234]` |

### Event Types and Formats

| Event Type | Format Pattern | Example |
|------------|----------------|---------|
| Function Call | `RVA;called: module.function` | `1234;called: kernel32.CreateFileA` |
| Function Return | `RVA;RET from: [BASE+ADDR] -> module.function` | `5678;RET from: [140000000+1234] -> kernel32.CreateFileA` |
| Section Change | `ADDR;section: [name]` | `1234;section: [.text]` |
| Indirect Call | `RVA;[disasm] to: ADDR [BASE + RVA]` | `1234;[call rax] to: 140001000 [140000000 + 1000]` |
| System Call | `RVA;SYSCALL:0xNUM(name)` | `1234;SYSCALL:0x123(NtCreateFile)` |
| Instruction | `RVA;MNEMONIC:PARAM` | `1234;mov:eax` |

**Sources:** [TraceLog.cpp:6-28](), [TraceLog.cpp:44-63](), [TraceLog.cpp:66-74](), [TraceLog.cpp:76-91](), [TraceLog.cpp:120-135]()

## Thread Safety and Flush Management

### Thread-Safe Logging

Logging is thread-safe through the use of `m_fileMutex`. Every call to `logLine` (the bottleneck for all logging methods) acquires a `std::lock_guard<std::mutex>` to prevent race conditions during file writes [TraceLog.cpp:137-145]().

### Flush Management

To balance performance and data integrity (preventing log loss during crashes), `TraceLog` implements a configurable flush mechanism:

1.  **Interval-based**: Controlled by `m_flushInterval` (defaulting to 1000ms if not specified) [TraceLog.h:106]().
2.  **`maybeFlush`**: Checks if the time elapsed since `m_lastFlushTime` exceeds `m_flushInterval` [TraceLog.h:71-92]().
3.  **`autoFlush`**: Called after every line write. It flushes the stream and, by default, closes the file handle to ensure the filesystem metadata is updated [TraceLog.h:94-103]().

**Sources:** [TraceLog.h:71-109](), [TraceLog.cpp:137-145]()

## Key Logging Methods

### Function Call Logging

The system provides overloaded `logCall()` methods:
-   **Named Calls**: Handles known API calls. If `m_shortLog` is enabled, it uses `util::getDllName` to truncate the module path [TraceLog.cpp:6-28]().
-   **Unknown Calls**: Logs calls to raw addresses where no module/function name is resolved, formatting the destination as `?? [PageBase+RVA]` [TraceLog.cpp:30-42]().

### Section and Transition Tracking

`logSectionChange` captures simple transitions [TraceLog.cpp:66-74](), while `logNewSectionCalled` provides a "from -> to" context for transitions between different memory sections (e.g., from `.text` to a shellcode section) [TraceLog.cpp:147-155]().

### System Call Logging

The `logSyscall` method logs the RVA of the instruction triggering the syscall, the syscall number (param), and the resolved name if available in the syscall table [TraceLog.cpp:120-135]().

**Sources:** [TraceLog.cpp:6-155]()

---

# Page: Function Call Monitoring

# Function Call Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExportsInfo.cpp](ExportsInfo.cpp)
- [ExportsInfo.h](ExportsInfo.h)
- [FuncWatch.cpp](FuncWatch.cpp)
- [TinyTracer.cpp](TinyTracer.cpp)
- [mini_pe.h](mini_pe.h)

</details>



This document describes TinyTracer's function call monitoring system, which tracks API calls, system calls, and their parameters/return values during dynamic binary instrumentation. The system provides comprehensive logging of function invocations, argument values, return values, and memory changes for tracked pointers.

For information about the broader trace logging infrastructure, see [Trace Logging System](#5.1). For process and module tracking capabilities, see [Process and Module Information](#5.3).

## Core Components

The function call monitoring system consists of several primary subsystems:

1.  **Function Watch System**: Manages which functions and syscalls to monitor based on configuration files.
2.  **ExportsInfo System**: Resolves function names by parsing PE export directories from disk.
3.  **Call Tracking System**: Records detailed information about function calls, arguments, and return values during execution, including type heuristics.

## Function Watch System Architecture

The function watch system is built around a flexible template-based architecture that supports both API functions and system calls.

### Data Structures

```mermaid
classDiagram
    class RoutineInfo {
        +size_t paramCount
        +load(string line, char delimiter) bool
        +isValid() bool
    }
    
    class WFuncInfo {
        +string dllName
        +string funcName
        +size_t paramCount
        +load(string line, char delimiter) bool
        +update(WFuncInfo func_info) bool
    }
    
    class WSyscallInfo {
        +uint32_t syscallId
        +size_t paramCount
        +formatSyscallName(int syscallID) string
        +load(string line, char delimiter) bool
        +update(WSyscallInfo syscall_info) bool
    }
    
    class FuncList~T~ {
        +vector~T~ funcs
        +contains(string dll_name, string func) bool
        +appendFunc(T func_info) bool
        +loadList(char* filename) size_t
        +findFunc(string dllName, string funcName) T*
    }
    
    class FuncWatchList {
        +vector~WFuncInfo~ funcs
        +map~uint32_t, WSyscallInfo~ syscalls
        +loadList(char* filename, FuncList* exclusions) size_t
        +appendSyscall(WSyscallInfo syscall_info) void
    }
    
    RoutineInfo <|-- WFuncInfo
    RoutineInfo <|-- WSyscallInfo
    FuncList <|-- FuncWatchList
    FuncList --> WFuncInfo : contains
    FuncWatchList --> WSyscallInfo : contains
```

The system uses inheritance and templates to provide a unified interface for managing both API functions and system calls. The `RoutineInfo` base class defines common functionality, while `WFuncInfo` and `WSyscallInfo` provide specific implementations.

**Sources:** [FuncWatch.h:16-81](), [FuncWatch.h:84-191](), [FuncWatch.cpp:7-21](), [FuncWatch.cpp:35-59]()

### Configuration File Format

Functions and syscalls are configured using semicolon-delimited text files (defined by `FuncList::DELIM` [FuncWatch.h:88-88]()):

| Entry Type | Format | Example |
|------------|--------|---------|
| API Function | `DLL;FunctionName;ParamCount` | `kernel32.dll;CreateFileA;7` |
| System Call | `<SYSCALL>;0xNN;ParamCount` | `<SYSCALL>;0x55;4` |
| Comment | `# Comment text` | `# Windows file operations` |

**Sources:** [FuncWatch.cpp:9-23](), [FuncWatch.cpp:44-61](), [FuncWatch.cpp:86-120](), [TinyTracer.cpp:55-59]()

## ExportsInfo: Function Name Resolution

On Windows, TinyTracer includes an `ExportsInfo` system to manually resolve function names from PE files on disk when PIN's standard symbol resolution might be insufficient.

```mermaid
flowchart TD
    subgraph "ExportsInfo::addFromFile"
        LOAD["Read PE file from disk"]
        MAP["manual_map() to memory buffer"]
        FILL["fillExports()"]
    end
    
    subgraph "PE Parsing"
        DOS["Check IMAGE_DOS_HEADER"]
        NT["Check IMAGE_NT_HEADERS"]
        EXP["Locate IMAGE_DIRECTORY_ENTRY_EXPORT"]
    end

    subgraph "PIN Integration"
        RTN_C["RTN_CreateAt(funcVA, name)"]
    end

    LOAD --> DOS
    DOS --> NT
    NT --> MAP
    MAP --> EXP
    EXP --> FILL
    FILL --> RTN_C
```

The `ExportsInfo::addFromFile` function reads the target DLL, maps its sections manually into a buffer using `manual_map`, and then iterates through the Export Address Table (EAT). For every exported function, it uses `RTN_CreateAt` to register the function name with the PIN engine at the calculated Virtual Address.

**Sources:** [ExportsInfo.cpp:33-56](), [ExportsInfo.cpp:80-123](), [ExportsInfo.cpp:127-156](), [mini_pe.h:183-195]()

## Argument Logging and Type Heuristics

When a watched function is called, `_LogFunctionArgs` is invoked to process up to 11 arguments (`LOGGED_ARGS_MAX` [TinyTracer.cpp:33-33]()).

### Type Detection Heuristics (`paramToStr`)

TinyTracer uses the `paramToStr` utility to heuristically determine the type of an argument and format it as a string:

1.  **Pointer Validation**: Uses `PIN_SafeCopy` to check if the argument is a valid memory pointer.
2.  **UNICODE_STRING**: Detects Windows `UNICODE_STRING` structures by checking if the length/buffer fields are consistent.
3.  **Strings**: Detects ASCII or Unicode strings by checking for printable characters and null terminators.
4.  **Hexdump**: If a pointer is valid but not a recognizable string, it performs a small hexdump of the memory.
5.  **Integers**: If not a valid pointer, it treats the value as a hexadecimal integer.

**Sources:** [TinyTracer.cpp:157-157](), [Util.cpp:115-180](), [Util.cpp:218-253]()

## Call Tracking and Return Monitoring

The `RetTracker` system provides comprehensive monitoring of function execution, including argument capture, return value tracking, and memory change detection.

### Memory Change Detection

The system implements memory change detection for pointer arguments to identify "out" parameters:

```mermaid
sequenceDiagram
    participant PIN as "PIN Framework"
    participant RT as "RetTracker"
    participant CI as "CallInfo"
    participant MEM as "Target Memory"
    
    PIN->>RT: Function call detected
    RT->>CI: Create CallInfo structure
    RT->>MEM: Take 8-byte snapshots for pointer args
    MEM-->>CI: Store snapshots in argSnapshots
    PIN->>RT: Function returns
    RT->>CI: Store return value
    
    Note over RT: On next call or return
    RT->>MEM: Compare current memory with snapshots
    alt Memory changed
        RT->>TraceLog: logLine("MODIFIED: ...")
    end
```

The system uses 8-byte memory snapshots (`argSnapshots` [TrackReturns.h:32-32]()) to detect changes in memory pointed to by function arguments after the function returns.

**Sources:** [TrackReturns.cpp:117-149](), [TrackReturns.cpp:151-188](), [TrackReturns.h:14-36]()

### Thread-Safe Call Tracking

The monitoring system handles multi-threaded applications using PIN's thread-local storage (TLS) and locking mechanisms. Each thread maintains its own call stack to correctly correlate calls with returns.

**Sources:** [TrackReturns.cpp:91-114](), [TrackReturns.cpp:193-247](), [ThreadMapper.h:11-30]()

## Key Monitoring Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `_LogFunctionArgs` | Dispatches argument logging | Address, name, argCount, arg1...arg11 |
| `RetTracker::LogCallDetails` | Captures function call with arguments | Address, function name, argument count, arguments |
| `RetTracker::CheckIfFunctionReturned` | Processes function return | Thread ID, instruction pointer, return value |
| `RetTracker::CheckAndLogChanges` | Detects memory modifications | CallInfo structure with snapshots |
| `ExportsInfo::addFromFile` | Resolves exports from disk | IMG object |

**Sources:** [TinyTracer.cpp:157-157](), [TrackReturns.h:14-25](), [TrackReturns.cpp:193-247](), [ExportsInfo.h:9-9]()

---

# Page: Process and Module Information

# Process and Module Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExportsInfo.cpp](ExportsInfo.cpp)
- [ExportsInfo.h](ExportsInfo.h)
- [ModuleInfo.cpp](ModuleInfo.cpp)
- [ModuleInfo.h](ModuleInfo.h)
- [ProcessInfo.cpp](ProcessInfo.cpp)
- [ProcessInfo.h](ProcessInfo.h)
- [mini_pe.h](mini_pe.h)

</details>



This system provides comprehensive tracking and analysis of process state, loaded modules, and memory sections within TinyTracer. It serves as the foundation for identifying which code belongs to the target application versus system libraries, tracking section transitions, and resolving addresses to meaningful module information.

For information about trace output generation, see [Trace Logging System](#5.1). For function-specific monitoring capabilities, see [Function Call Monitoring](#5.2).

## Purpose and Architecture

The Process and Module Information system consists of two main components: the `ProcessInfo` class that manages process-level tracking, and a collection of module information functions that handle address resolution and module metadata. This system enables TinyTracer to distinguish between target application code and system code, track memory layout changes, and provide meaningful context for traced execution.

### Core Components

```mermaid
classDiagram
    class ProcessInfo {
        -m_Sections : map~ADDRINT, s_module~
        -myModuleBase : ADDRINT
        -m_AnalysedApp : string
        -m_myPid : INT
        -isInit : bool
        +init(app string) bool
        +addModule(Image IMG) bool
        +getSecByAddr(Address ADDRINT) s_module*
        +isMyAddress(Address ADDRINT) bool
        +updateTracedModuleSection(Rva ADDRINT) bool
        +isMyImg(Image IMG) bool
        #addModuleSections(Image IMG, ImageBase ADDRINT) void
    }
    
    class s_module {
        +name : string
        +start : ADDRINT
        +end : ADDRINT
        +is_valid : bool
    }
    
    class ModuleInfoFunctions {
        <<Namespace>>
        +init_section(section s_module, ImageBase ADDRINT, sec SEC) bool
        +get_by_addr(Address ADDRINT, modules map) s_module*
        +get_func_at(callAddr ADDRINT, diff ADDRINT&) string
        +get_mod_base(Address ADDRINT) ADDRINT
        +get_base(Address ADDRINT) ADDRINT
        +addr_to_rva(Address ADDRINT) ADDRINT
        +query_region_base(memoryAddr ADDRINT) ADDRINT
        +get_unmangled_name(rtn RTN) string
        +find_by_unmangled_name(img IMG, fName CHAR*) RTN
    }
    
    ProcessInfo --> s_module : "manages collection of"
    ProcessInfo ..> ModuleInfoFunctions : "uses for address resolution"
```

Sources: [ProcessInfo.h:8-72](), [ModuleInfo.h:9-32](), [ModuleInfo.cpp:6-111]()

## Module Tracking and Identification

The `ProcessInfo` class maintains awareness of which modules belong to the target application versus system libraries. When a new module is loaded, the system determines if it matches the analyzed application and sets up tracking accordingly.

### Module Registration Process

```mermaid
flowchart TD
    A["IMG Image loaded"] --> B["ProcessInfo::addModule(Image)"]
    B --> C{"is_my_name(IMG_Name, m_AnalysedApp)"}
    C -->|Yes| D["Set m_myPid = PIN_GetPid()"]
    D --> E["Calculate myModuleBase"]
    E --> F["addModuleSections(Image, myModuleBase)"]
    F --> G["Enumerate SEC sections"]
    G --> H["init_section() for each section"]
    H --> I["Store in m_Sections map"]
    C -->|No| J["Skip tracking"]
    
    K["isMyImg(Image)"] --> L["is_my_name(IMG_Name, m_AnalysedApp)"]
    L --> M["Return true/false"]
    
    N["isMyAddress(Address)"] --> O["IMG_FindByAddress(myModuleBase)"]
    O --> P["IMG_FindByAddress(Address)"]
    P --> Q["Compare IMG_LoadOffset values"]
    Q --> R["Return match result"]
```

Sources: [ProcessInfo.cpp:54-66](), [ProcessInfo.cpp:47-52](), [ProcessInfo.h:37-51]()

The `is_my_name` function performs flexible name matching that handles both full paths and filenames, converting to lowercase for case-insensitive comparison via `to_lowercase`.

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `addModule` | Register new module for tracking | `IMG Image` | `bool` success |
| `isMyImg` | Check if image belongs to target app | `IMG Image` | `bool` match |
| `isMyAddress` | Check if address belongs to target app | `ADDRINT Address` | `bool` match |

Sources: [ProcessInfo.cpp:6-34](), [ProcessInfo.cpp:54-66]()

## Section Management

The system maintains a detailed map of memory sections within the target module, enabling precise tracking of code execution across different sections like `.text`, `.data`, and `.rdata`.

### Section Structure and Initialization

Each section is represented by the `s_module` structure containing name, start offset, and end offset relative to the module base. The `init_section` function populates this structure from PIN's `SEC` objects.

```mermaid
graph LR
    A["SEC sec"] --> B["init_section()"]
    B --> C["section.name = SEC_Name(sec)"]
    B --> D["section.start = SEC_Address(sec) - ImageBase"]
    B --> E["section.end = section.start + SEC_Size(sec)"]
    C --> F["s_module structure"]
    D --> F
    E --> F
    F --> G["m_Sections[section.start] = section"]
```

Sources: [ModuleInfo.cpp:6-15](), [ProcessInfo.cpp:37-45]()

The `updateTracedModuleSection` method tracks transitions between sections, maintaining a static pointer to the previously accessed section and returning `true` when the section changes.

```cpp
const bool updateTracedModuleSection(ADDRINT Rva)
{
    // saved section (of the target module)
    static s_module* prevSec = nullptr;

    // current section of the target module (by RVA)
    const s_module* currSec = getSecByAddr(Rva);

    if (prevSec != currSec) {
        // update the stored section
        prevSec = const_cast<s_module*>(currSec);
        return true;
    }
    return false;
}
```

Sources: [ProcessInfo.cpp:68-82]()

## Address Resolution and Conversion

The module information system provides comprehensive address resolution capabilities, converting between absolute addresses, relative virtual addresses (RVAs), and module-relative offsets.

### Address Resolution Hierarchy

```mermaid
flowchart TD
    A["ADDRINT Address"] --> B["get_base(Address)"]
    B --> C["get_mod_base(Address)"]
    C --> D{"IMG_FindByAddress(Address)"}
    D -->|Valid| E["IMG_LoadOffset(img)"]
    D -->|Invalid| F["query_region_base(Address)"]
    E -->|zero| G["IMG_LowAddress(img)"]
    E -->|non-zero| H["Return load offset"]
    G --> H
    F --> I["GetPageOfAddr(Address)"]
    
    J["addr_to_rva(Address)"] --> K["base = get_base(Address)"]
    K --> L{"base == UNKNOWN_ADDR"}
    L -->|Yes| M["Return Address unchanged"]
    L -->|No| N["Return Address - base"]
```

Sources: [ModuleInfo.cpp:53-85](), [ModuleInfo.cpp:87-93]()

### Function Resolution

The `get_func_at` function resolves addresses to function names, handling cases where the address may not correspond to a valid function or module.

| Address Validity | Return Format | Example |
|------------------|---------------|---------|
| Invalid image | `[ <address>]*` | `[ 0x1234567]*` |
| Valid image, invalid function | `[ + <offset>]*` | `[ + 0x1000]*` |
| Valid function | `<function_name>` | `CreateFileW` |

Sources: [ModuleInfo.cpp:31-51]()

## Export Symbol Recovery

When standard symbols are unavailable, TinyTracer can manually parse PE export directories to populate PIN's routine (`RTN`) database.

### ExportsInfo Mechanism

The `ExportsInfo::addFromFile` function reads a module's file from disk, maps it into a temporary buffer using `manual_map`, and parses the `IMAGE_EXPORT_DIRECTORY` to identify exported functions.

```mermaid
flowchart LR
    A["IMG img"] --> B["ExportsInfo::addFromFile"]
    B --> C["Read PE file from disk"]
    C --> D["loadPE / manual_map"]
    D --> E["fillExports"]
    E --> F["Parse IMAGE_DIRECTORY_ENTRY_EXPORT"]
    F --> G["Iterate AddressOfNames"]
    G --> H{"RTN exists at VA?"}
    H -->|No| I["RTN_CreateAt(funcVA, name)"]
```

Sources: [ExportsInfo.cpp:127-156](), [ExportsInfo.cpp:80-123](), [ExportsInfo.cpp:33-56]()

## Integration with PIN Framework

The system integrates closely with Intel PIN's image and symbol management APIs, using PIN's `IMG`, `SEC`, and `RTN` objects to extract module and function information.

### PIN API Usage

```mermaid
graph TB
    subgraph "PIN Framework APIs"
        A["IMG_FindByAddress()"]
        B["IMG_LoadOffset()"]
        C["IMG_LowAddress()"]
        D["SEC_Address()"]
        E["SEC_Size()"]
        F["RTN_FindByAddress()"]
        G["PIN_UndecorateSymbolName()"]
    end
    
    subgraph "TinyTracer Functions"
        H["get_mod_base()"]
        I["init_section()"]
        J["get_func_at()"]
        K["get_unmangled_name()"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> I
    E --> I
    F --> J
    G --> K
```

Sources: [ModuleInfo.cpp:33-65](), [ModuleInfo.cpp:95-98]()

The `find_by_unmangled_name` function demonstrates advanced symbol resolution, iterating through a module's symbol table via `IMG_RegsymHead` to find functions by their unmangled names using `PIN_UndecorateSymbolName`.

Sources: [ModuleInfo.cpp:100-111]()

---

# Page: Return Value Tracking

# Return Value Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TinyTracer.cpp](TinyTracer.cpp)
- [TinyTracer.h](TinyTracer.h)
- [TrackReturns.cpp](TrackReturns.cpp)
- [TrackReturns.h](TrackReturns.h)

</details>



## Purpose and Scope

The Return Value Tracking system provides advanced monitoring of function calls, their arguments, return values, and memory modifications. This system extends beyond basic function call logging by capturing memory snapshots of pointer arguments and return values, then monitoring these memory locations for changes. This capability is essential for analyzing how functions modify data structures and tracking the propagation of changes through memory.

For basic function call monitoring without return value tracking, see [5.2 Function Call Monitoring](). For general trace output and logging mechanisms, see [5.1 Trace Logging System]().

## Architecture Overview

The return value tracking system is encapsulated in the `RetTracker` namespace. It uses Thread-Local Storage (TLS) to manage call stacks independently for each thread, preventing data corruption in multi-threaded environments.

```mermaid
graph TB
    subgraph "PIN Instrumentation Layer"
        FUNC_ENTRY["_LogFunctionArgs"]
        FUNC_EXIT["HandleFunctionReturn"]
    end
    
    subgraph "RetTracker Namespace"
        LOG_CALL["LogCallDetails()"]
        H_RET["HandleFunctionReturn()"]
        SNAPSHOT["MakeMemorySnapshot()"]
        CHECK_CHANGES["CheckAndLogChanges()"]
    end
    
    subgraph "Data Storage (TLS)"
        TLS_KEY["RetTracker::tlsKey"]
        CALL_STACK["CallStack Structure"]
        CALL_INFO["CallInfo Objects"]
    end
    
    subgraph "Output"
        TRACE_LOG["TraceLog traceLog"]
        LOG_BUFF["LogBuffer()"]
    end
    
    FUNC_ENTRY --> LOG_CALL
    FUNC_EXIT --> H_RET
    
    LOG_CALL --> CALL_STACK
    LOG_CALL --> SNAPSHOT
    
    CALL_STACK --> CALL_INFO
    CALL_INFO --> TLS_KEY
    
    H_RET --> CHECK_CHANGES
    CHECK_CHANGES --> LOG_BUFF
    LOG_BUFF --> TRACE_LOG
```

Sources: [TrackReturns.h:8-21](), [TrackReturns.cpp:52-146](), [TinyTracer.cpp:157-157]()

## Core Data Structures

The system relies on two primary structures to maintain the state of function calls and their associated memory.

### CallInfo Structure
Defined in [TrackReturns.cpp:15-25](), `CallInfo` serves as the primary data container for a single function call instance.

| Field | Type | Purpose |
|-------|------|---------|
| `returnAddress` | `ADDRINT` | The expected return address or syscall address [TrackReturns.cpp:17](). |
| `functionName` | `std::string` | Resolved name of the API [TrackReturns.cpp:18](). |
| `argCount` | `size_t` | Number of arguments captured [TrackReturns.cpp:19](). |
| `args` | `std::vector<std::wstring>` | String representations of argument values [TrackReturns.cpp:20](). |
| `argPointers` | `std::vector<VOID*>` | Raw pointers for arguments (if they are valid pointers) [TrackReturns.cpp:21](). |
| `argSnapshots` | `std::vector<std::vector<uint8_t>>` | 8-byte memory snapshots of pointer targets [TrackReturns.cpp:22](). |
| `returnValue` | `std::wstring` | String representation of the function's return value [TrackReturns.cpp:23](). |
| `returnPtr` | `ADDRINT` | Raw return value if it represents a pointer [TrackReturns.cpp:24](). |

### CallStack Structure
Defined in [TrackReturns.cpp:27-31](), this structure wraps a `std::stack<CallInfo>` to manage nested function calls on a per-thread basis.

Sources: [TrackReturns.cpp:15-31]()

## Call Tracking Workflow

The workflow is split between capturing data at the start of a function and verifying modifications upon return.

### Function Call Lifecycle

```mermaid
sequenceDiagram
    participant PIN as "PIN Framework"
    participant RT as "RetTracker"
    participant TLS as "CallStack (TLS)"
    participant MS as "Memory Snapshot"
    participant TL as "TraceLog"
    
    PIN->>RT: _LogFunctionArgs (Entry)
    RT->>RT: LogCallDetails()
    RT->>TLS: Push CallInfo to Stack
    RT->>MS: MakeMemorySnapshot(args)
    
    Note over PIN,TL: Function executes...
    
    PIN->>RT: HandleFunctionReturn (Exit)
    RT->>TLS: Pop CallInfo
    RT->>RT: CheckAndLogChanges()
    RT->>MS: IsMemorySame()
    RT->>TL: Log return value & changes
```

### Implementation Details

- **`LogCallDetails`**: Initializes `CallInfo`, converts arguments to strings using `paramToStr`, and takes memory snapshots for any argument that is a valid read pointer [TrackReturns.cpp:148-187]().
- **`HandleFunctionReturn`**: Retrieves the `CallStack` for the current thread via `GetCallStackForThread` [TrackReturns.cpp:191-192](). It verifies the return address matches the top of the stack [TrackReturns.cpp:195]().
- **`CheckAndLogChanges`**: Iterates through `argSnapshots`. If `m_Settings.followArgReturn` is enabled, it compares the current memory at the stored `argPointers` against the snapshots [TrackReturns.cpp:123-145]().

Sources: [TrackReturns.cpp:148-213](), [TrackReturns.cpp:123-145]()

## Memory Snapshot Mechanism

TinyTracer uses a fixed-size snapshot mechanism to detect if a function has modified the buffers passed to it as arguments.

- **Snapshot Size**: Defined by `MEM_SNAPSHOT_SIZE` as 8 bytes [TrackReturns.cpp:13]().
- **`MakeMemorySnapshot`**: Uses `PIN_SafeCopy` to read memory safely. It determines the readable size of the memory region using `getReadableMemSize` to avoid access violations [TrackReturns.cpp:81-98]().
- **`IsMemorySame`**: Compares the stored `uint8_t` vector with a fresh snapshot taken at the time of return [TrackReturns.cpp:101-121]().

Sources: [TrackReturns.cpp:13-13](), [TrackReturns.cpp:81-121]()

## Thread-Local Storage (TLS) Management

To support multi-threading, `RetTracker` uses PIN's TLS APIs.

- **`InitTracker`**: Allocates a global `TLS_KEY` using `PIN_CreateThreadDataKey`. It specifies `deleteCallstack` as the destructor to clean up memory when a thread exits [TrackReturns.cpp:56-65]().
- **`InitTrackerForThread`**: Allocates a new `CallStack` object and associates it with the thread via `PIN_SetThreadData` [TrackReturns.cpp:68-72]().
- **`GetCallStackForThread`**: Retrieves the `CallStack` pointer using `PIN_GetThreadData` [TrackReturns.cpp:75-78]().

Sources: [TrackReturns.cpp:54-78](), [TrackReturns.cpp:33-37]()

## Configuration Flags

The behavior of the return value tracking is governed by the `Settings` object:

- **`followArgReturn`**: When this flag is true, `HandleFunctionReturn` triggers `CheckAndLogChanges` to identify and log modifications to memory buffers pointed to by function arguments [TrackReturns.cpp:209-211]().
- **Logging**: All output is directed to `traceLog` via `LogBuffer`, which converts `std::wstring` results to `std::string` for the final log file [TrackReturns.cpp:42-49]().

Sources: [TrackReturns.cpp:209-212](), [TrackReturns.cpp:42-49](), [TinyTracer.h:9-10]()

---

# Page: Deployment and Usage

# Deployment and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install32_64/gen_linux_syscalls.sh](install32_64/gen_linux_syscalls.sh)
- [install32_64/pin_attach.bat](install32_64/pin_attach.bat)
- [install32_64/run_me.bat](install32_64/run_me.bat)
- [install32_64/run_me_benchmark.bat](install32_64/run_me_benchmark.bat)
- [install32_64/tiny_runner.sh](install32_64/tiny_runner.sh)
- [make_linux.sh](make_linux.sh)
- [make_mingw.sh](make_mingw.sh)

</details>



This document provides a comprehensive guide to building, installing, and running TinyTracer on both Windows and Linux platforms. It covers the deployment architecture, build processes, execution scripts, and platform-specific integration features. For configuration details of TinyTracer's settings and monitoring capabilities, see [Configuration and Settings](#4). For information about building the core components, see [Building TinyTracer](#6.1).

## Deployment Architecture

TinyTracer follows a structured deployment model designed to work seamlessly with Intel PIN across multiple platforms and architectures.

### Deployment Directory Structure

```mermaid
graph TB
    subgraph "install32_64 Directory"
        SCRIPTS["Execution Scripts<br/>run_me.bat<br/>tiny_runner.sh<br/>pin_attach.bat"]
        TOOLS32["32-bit Tools<br/>TinyTracer32.dll<br/>TinyTracer32.so"]
        TOOLS64["64-bit Tools<br/>TinyTracer64.dll<br/>TinyTracer64.so"]
        CONFIG["Configuration Files<br/>TinyTracer.ini<br/>params.txt<br/>excluded.txt"]
        UTILS["Utility Programs<br/>pe_check.exe<br/>kdb_check.exe<br/>syscall_extract.exe<br/>dll_load32.exe<br/>dll_load64.exe"]
        SUPPORT["Support Scripts<br/>sudo.vbs"]
    end
    
    subgraph "PIN Framework Integration"
        PIN_DIR["PIN_DIR<br/>C:\\pin\\"]
        PIN_TOOLS["PIN_TOOLS_DIR<br/>C:\\pin\\source\\tools\\tiny_tracer\\install32_64\\"]
        PIN_EXE["pin.exe<br/>PIN Engine"]
    end
    
    subgraph "Build System"
        MAKE_LINUX["make_linux.sh<br/>Linux Orchestrator"]
        MAKE_MINGW["make_mingw.sh<br/>MinGW Orchestrator"]
        VS_PROJ["Visual Studio Projects<br/>Windows Build"]
    end
    
    PIN_DIR --> PIN_TOOLS
    PIN_EXE --> TOOLS32
    PIN_EXE --> TOOLS64
    SCRIPTS --> PIN_EXE
    
    MAKE_LINUX --> TOOLS32
    MAKE_LINUX --> TOOLS64
    MAKE_MINGW --> TOOLS32
    MAKE_MINGW --> TOOLS64
    VS_PROJ --> TOOLS32
    VS_PROJ --> TOOLS64
```

Sources: [install32_64/run_me.bat:23-54](), [install32_64/tiny_runner.sh:52-75](), [make_linux.sh:3-9]()

### Execution Flow and Script Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        USER["User Input<br/>Target Application"]
        CONTEXT["Windows Context Menu<br/>Registry Integration"]
        CMDLINE["Command Line<br/>Direct Script Execution"]
    end
    
    subgraph "Platform Detection"
        PE_CHECK["pe_check.exe<br/>Windows Arch Detection"]
        FILE_CMD["file command<br/>Linux ELF Detection"]
    end
    
    subgraph "Script Selection"
        RUN_ME["run_me.bat<br/>Windows Main Runner"]
        TINY_RUNNER["tiny_runner.sh<br/>Linux Main Runner"]
        PIN_ATTACH["pin_attach.bat<br/>Windows Attach Mode"]
        RUN_BENCH["run_me_benchmark.bat<br/>Performance Profiling"]
    end
    
    subgraph "Pre-execution Checks"
        KDB_CHECK["kdb_check.exe<br/>Kernel Debugger Check"]
        SYSCALL_EXT["syscall_extract.exe<br/>Windows Syscall Dump"]
        GEN_LINUX["gen_linux_syscalls.sh<br/>Linux Syscall Dump"]
        ADMIN_CHECK["Admin Rights<br/>sudo.vbs Elevation"]
    end
    
    subgraph "PIN Tool Selection"
        TOOL32["TinyTracer32.dll/.so<br/>32-bit PIN Tool"]
        TOOL64["TinyTracer64.dll/.so<br/>64-bit PIN Tool"]
    end
    
    subgraph "PIN Execution"
        PIN_ENGINE["pin.exe<br/>Intel PIN Framework"]
        DLL_LOAD["dll_load32/64.exe<br/>DLL Loader Helper"]
        TARGET_APP["Target Application<br/>Instrumented Execution"]
    end
    
    USER --> CONTEXT
    USER --> CMDLINE
    CONTEXT --> RUN_ME
    CMDLINE --> RUN_ME
    CMDLINE --> TINY_RUNNER
    CMDLINE --> PIN_ATTACH
    CMDLINE --> RUN_BENCH
    
    RUN_ME --> PE_CHECK
    TINY_RUNNER --> FILE_CMD
    PIN_ATTACH --> PE_CHECK
    RUN_BENCH --> PE_CHECK
    
    PE_CHECK --> TOOL32
    PE_CHECK --> TOOL64
    FILE_CMD --> TOOL32
    FILE_CMD --> TOOL64
    
    RUN_ME --> KDB_CHECK
    RUN_ME --> SYSCALL_EXT
    RUN_ME --> ADMIN_CHECK
    TINY_RUNNER --> GEN_LINUX
    
    TOOL32 --> PIN_ENGINE
    TOOL64 --> PIN_ENGINE
    DLL_LOAD --> TARGET_APP
    PIN_ENGINE --> TARGET_APP
```

Sources: [install32_64/run_me.bat:71-81](), [install32_64/tiny_runner.sh:77-93](), [install32_64/pin_attach.bat:63-71](), [install32_64/run_me_benchmark.bat:71-81]()

## Build Process

TinyTracer supports cross-platform builds with architecture-specific outputs for both 32-bit and 64-bit systems.

### Linux and MinGW Build System

The build process uses standard makefiles orchestrated by shell scripts to generate both architectures. For details, see [Building TinyTracer](#6.1).

| Build Target | Output File | Script |
|-------------|-------------|---------------|
| Linux 32-bit | `TinyTracer32.so` | `make_linux.sh` |
| Linux 64-bit | `TinyTracer64.so` | `make_linux.sh` |
| Windows (MinGW) 32-bit | `TinyTracer32.dll` | `make_mingw.sh` |
| Windows (MinGW) 64-bit | `TinyTracer64.dll` | `make_mingw.sh` |

The `make_linux.sh` script invokes `make all TARGET=ia32` and `make all TARGET=intel64` [make_linux.sh:25-26](), then verifies the ELF bitness of the resulting binaries [make_linux.sh:31-57]().

Sources: [make_linux.sh:1-57](), [make_mingw.sh:1-57]()

### Windows Build System

Windows builds primarily utilize Visual Studio projects. These generate the `TinyTracer32.dll` and `TinyTracer64.dll` files required for the PIN engine.

## Execution Scripts

TinyTracer provides platform-specific execution scripts that handle the complexity of Intel PIN integration and parameter management. For details, see [Running TinyTracer](#6.3).

### Windows Execution Scripts

#### Primary Runner: `run_me.bat`
The main runner handles both EXE and DLL tracing. It sets the `PIN_DIR` [install32_64/run_me.bat:24]() and `PIN_TOOLS_DIR` [install32_64/run_me.bat:27](), detects architecture via `pe_check.exe` [install32_64/run_me.bat:71](), and executes PIN with the `-follow_execv` flag [install32_64/run_me.bat:97-98]().

#### Performance Profiling: `run_me_benchmark.bat`
A specialized version of the runner that calculates execution time using `%time%` snapshots [install32_64/run_me_benchmark.bat:100-119]() and outputs the total duration in seconds [install32_64/run_me_benchmark.bat:136-137]().

#### Attach Mode: `pin_attach.bat`
Allows tracing a live process by specifying a PID [install32_64/pin_attach.bat:5](). It uses the `-pid` parameter in the PIN command line [install32_64/pin_attach.bat:79]().

Sources: [install32_64/run_me.bat:1-126](), [install32_64/run_me_benchmark.bat:1-148](), [install32_64/pin_attach.bat:1-88]()

### Linux Execution Scripts

#### Primary Runner: `tiny_runner.sh`
The Linux runner detects architecture using the `file` command [install32_64/tiny_runner.sh:77](). It supports tracing the main module or a specific sub-module [install32_64/tiny_runner.sh:31-36]().

Sources: [install32_64/tiny_runner.sh:1-103]()

## Pre-execution Validation

TinyTracer performs several validation steps before execution to ensure proper environment setup. For details, see [Installation and Setup](#6.2).

### System Compatibility Checks

- **Kernel Debugger**: Scripts call `kdb_check.exe` to ensure no kernel debugger is active, which would interfere with PIN [install32_64/run_me.bat:56-63]().
- **Syscall Tables**: If `syscalls.txt` is missing, the scripts attempt to generate it using `syscall_extract.exe` (Windows) [install32_64/run_me.bat:65-69]() or `gen_linux_syscalls.sh` (Linux) [install32_64/tiny_runner.sh:95-99]().

Sources: [install32_64/run_me.bat:56-69](), [install32_64/tiny_runner.sh:95-99]()

## Command Line Parameter Structure

The runners construct a complex command for the PIN engine. Key parameters include:

| Parameter | Script Variable | Purpose |
|-----------|-----------------|---------|
| `-t` | `%PINTOOL%` | Path to the TinyTracer DLL/SO |
| `-m` | `%TRACED_MODULE%` | Module to instrument |
| `-o` | `%OUT_PATH%` | Destination `.tag` file |
| `-s` | `%SETTINGS_FILE%` | Path to `TinyTracer.ini` |
| `-b` | `%WATCH_ARGS%` | List of functions to log (params.txt) |
| `-x` | `%EXCLUDED_FUNC%` | Functions to ignore (excluded.txt) |
| `-l` | `%SYSCALLS_TABLE%` | Mapping of syscall IDs to names |

Sources: [install32_64/run_me.bat:97-98](), [install32_64/tiny_runner.sh:101]()

## Windows Integration Features

TinyTracer provides enhanced Windows integration through context menu setup and privilege elevation. For details, see [Windows Integration](#6.4).

- **Elevation**: Uses `sudo.vbs` to request administrative privileges when `IS_ADMIN` is set to `A` [install32_64/run_me.bat:91-95]().
- **DLL Tracing**: Uses `dll_load32.exe` or `dll_load64.exe` as a host process to load and execute specific exports of a target DLL [install32_64/run_me.bat:53-54, 97]().
- **Syscall Generation**: The `gen_linux_syscalls.sh` script uses the C preprocessor to evaluate `__NR_*` macros and generate a CSV table [install32_64/gen_linux_syscalls.sh:24-42]().

Sources: [install32_64/run_me.bat:91-97](), [install32_64/gen_linux_syscalls.sh:1-50]()

---

# Page: Building TinyTracer

# Building TinyTracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [CppProperties.json](CppProperties.json)
- [SysUtil.h](SysUtil.h)
- [build_env.bat](build_env.bat)
- [find_sdk_win.sh](find_sdk_win.sh)
- [make_linux.sh](make_linux.sh)
- [make_mingw.sh](make_mingw.sh)
- [makefile.rules](makefile.rules)
- [tasks.vs.json](tasks.vs.json)

</details>



This document provides comprehensive instructions for building TinyTracer from source code on both Windows and Linux platforms. TinyTracer is a dynamic binary instrumentation tool that must be compiled as a library compatible with the Intel PIN framework.

## Build System Overview

TinyTracer supports multiple build environments, including modern Visual Studio IDE integration, MinGW/MSYS2 for Windows, and standard Makefiles for Linux.

### Build System Architecture

```mermaid
graph TD
    subgraph "Build Environments"
        VS["Visual Studio (IDE Integration)"]
        MINGW["MinGW/MSYS2 (Windows)"]
        MAKE["Linux Makefiles"]
        CI["AppVeyor CI/CD"]
    end
    
    subgraph "Build Scripts & Logic"
        TASK_VS["tasks.vs.json"]
        BUILD_ENV["build_env.bat"]
        FIND_SDK["find_sdk_win.sh"]
        MAKE_RULES["makefile.rules"]
        MAKE_LINUX["make_linux.sh"]
        MAKE_MINGW["make_mingw.sh"]
    end
    
    subgraph "Target Selection"
        IA32["TARGET=ia32 (32-bit)"]
        INTEL64["TARGET=intel64 (64-bit)"]
    end
    
    subgraph "Output Artifacts"
        DLL32["TinyTracer32.dll"]
        DLL64["TinyTracer64.dll"]
        SO32["TinyTracer32.so"]
        SO64["TinyTracer64.so"]
    end
    
    VS --> TASK_VS
    TASK_VS --> BUILD_ENV
    MINGW --> MAKE_MINGW
    MAKE --> MAKE_LINUX
    CI --> APPVEYOR[".appveyor.yml"]
    
    BUILD_ENV --> MAKE_RULES
    MAKE_MINGW --> MAKE_RULES
    MAKE_LINUX --> MAKE_RULES
    APPVEYOR --> MAKE_RULES
    
    MAKE_RULES --> IA32
    MAKE_RULES --> INTEL64
    
    IA32 --> DLL32
    IA32 --> SO32
    INTEL64 --> DLL64
    INTEL64 --> SO64
```

Sources: [tasks.vs.json:1-31](), [build_env.bat:1-100](), [makefile.rules:1-86](), [make_linux.sh:1-58](), [make_mingw.sh:1-59](), [.appveyor.yml:1-52]()

## Windows Build Process

Windows builds primarily target Intel PIN 4.x using `clang-cl`. The project provides deep integration with Visual Studio via `tasks.vs.json` and `CppProperties.json`.

### Visual Studio IDE Integration

TinyTracer uses Visual Studio "Open Folder" mode rather than traditional `.sln` files for newer PIN versions.

*   **IntelliSense**: Configured in `CppProperties.json`, which defines include paths for PIN headers, XED, and the PIN CRT [CppProperties.json:5-18](). It also defines required macros such as `__PIN__=1` and `PIN_CRT=1` [CppProperties.json:24-25]().
*   **Build Tasks**: Defined in `tasks.vs.json`, allowing users to trigger builds directly from the IDE context menu [tasks.vs.json:5-12]().
*   **Environment Setup**: `build_env.bat` automates the initialization of the Visual Studio environment via `vcvarsall.bat` [build_env.bat:80-86]() and adds necessary MSYS2/LLVM paths to the environment [build_env.bat:92]().

### Windows SDK Dependency

For PIN 4.x `clang-cl` builds, the Windows SDK `kernel32.lib` is required. The build system includes a helper script, `find_sdk_win.sh`, to locate these libraries [find_sdk_win.sh:2-3](). This script generates `sdk_lib.mk`, which is then included by the main makefile to set `TOOL_LPATHS` [makefile.rules:34-47]().

### Build Commands (Windows)

To build using the provided scripts in an MSYS2 or CMD environment:

1.  **Using make_mingw.sh**: Automates both 32-bit and 64-bit builds and moves them to the `install32_64` directory [make_mingw.sh:25-57]().
2.  **Using build_env.bat**:
    ```cmd
    build_env.bat x64 all
    build_env.bat x86 all
    ```

## Linux Build Process

The Linux build process uses standard GNU Make and the `make_linux.sh` wrapper.

### Makefile Logic

The `makefile.rules` file handles platform-specific differences. On non-Windows platforms (Linux), evasion checks (`AntiDebug`, `AntiVm`, `EvasionWatch`) and `ExportsInfo` are excluded from the build [makefile.rules:74-80]().

### Linux Build Script

The `make_linux.sh` script performs the following:
1.  Cleans previous builds [make_linux.sh:11-23]().
2.  Invokes `make` for both `ia32` and `intel64` targets [make_linux.sh:25-26]().
3.  Validates the output using the `file` command to ensure correct ELF bitness [make_linux.sh:28-32]().
4.  Deploys the `.so` files to the `install32_64` directory [make_linux.sh:34-53]().

## Automated CI/CD (AppVeyor)

TinyTracer uses AppVeyor for continuous integration on Windows [ .appveyor.yml:1]().

### CI Pipeline Flow

```mermaid
graph LR
    subgraph "Setup"
        INIT["Download PIN 4.2"]
        MSYS["Install MSYS2 make"]
    end
    
    subgraph "Compilation"
        CLANG["Locate clang-cl"]
        MAKE_X86["make TARGET=ia32"]
        MAKE_X64["make TARGET=intel64"]
    end
    
    subgraph "Artifacts"
        COLLECT["Collect TinyTracer32/64.dll"]
        UPLOAD["Upload to AppVeyor"]
    end
    
    INIT --> MSYS
    MSYS --> CLANG
    CLANG --> MAKE_X86
    CLANG --> MAKE_X64
    MAKE_X86 --> COLLECT
    MAKE_X64 --> COLLECT
    COLLECT --> UPLOAD
```

Sources: [.appveyor.yml:23-33](), [.appveyor.yml:35-44](), [.appveyor.yml:45-51]()

The CI environment specifically targets the `clang-windows` distribution of PIN [ .appveyor.yml:20-21]() and utilizes `mingw32-make` for the build execution [ .appveyor.yml:42-43]().

## Build Configuration Reference

### Makefile Targets and Rules

The main build rule in `makefile.rules` defines the link order and dependencies for the PIN tool [makefile.rules:82-85]():

| Component | Object Dependency |
| :--- | :--- |
| **Core** | `TinyTracer$(OBJ_SUFFIX)` |
| **Logging** | `TraceLog$(OBJ_SUFFIX)` |
| **Settings** | `Settings$(OBJ_SUFFIX)` |
| **Monitoring** | `FuncWatch$(OBJ_SUFFIX)`, `TrackReturns$(OBJ_SUFFIX)` |
| **System Info** | `ModuleInfo$(OBJ_SUFFIX)`, `ProcessInfo$(OBJ_SUFFIX)` |
| **Utilities** | `Util$(OBJ_SUFFIX)`, `SysUtil$(OBJ_SUFFIX)` |
| **Evasion (Win)** | `AntiDebug$(OBJ_SUFFIX)`, `AntiVm$(OBJ_SUFFIX)`, `EvasionWatch$(OBJ_SUFFIX)` |

Sources: [makefile.rules:82-84]()

### Target Architectures

| TARGET Value | Bitness | PIN Architecture | Output Suffix |
| :--- | :--- | :--- | :--- |
| `ia32` | 32 | `ia32` | `32.dll` / `32.so` |
| `intel64` | 64 | `intel64` | `64.dll` / `64.so` |

Sources: [makefile.rules:19-23](), [make_linux.sh:3-4](), [make_mingw.sh:3-4]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install32_64/README.md](install32_64/README.md)
- [install32_64/add_menu.reg](install32_64/add_menu.reg)
- [install32_64/delete_menu.reg](install32_64/delete_menu.reg)
- [install32_64/kdb_check.exe](install32_64/kdb_check.exe)
- [install32_64/pe_check.exe](install32_64/pe_check.exe)
- [install32_64/syscall_extract.exe](install32_64/syscall_extract.exe)
- [install_vs.bat](install_vs.bat)

</details>



This page covers the complete installation and setup process for TinyTracer, including Intel PIN framework configuration, directory structure setup, binary installation, and Windows integration. For information about building TinyTracer from source, see [Building TinyTracer](6.1). For usage instructions and command-line options, see [Running TinyTracer](6.3).

## Prerequisites

TinyTracer requires the Intel PIN dynamic binary instrumentation framework as its foundation. The installation assumes PIN is installed in the default location `C:\pin\` on Windows systems.

### Intel PIN Framework Requirements

- Intel PIN 3.x framework.
- Visual C++ Redistributable (for Windows).
- Administrative privileges (for registry integration).
- Architecture-specific binaries (32-bit and 64-bit support).

## Installation via install_vs.bat

For developers using Visual Studio, the `install_vs.bat` script automates the deployment of compiled DLLs from the build output directories to the central `install32_64` deployment folder.

### Deployment Logic
1.  **Directory Initialization**: The script checks for the existence of the `install32_64` directory and creates it if missing [install_vs.bat:18-24]().
2.  **Binary Discovery**: It looks for `TinyTracer32.dll` in `obj-ia32\` and `TinyTracer64.dll` in `obj-intel64\` [install_vs.bat:7-11]().
3.  **Cleanup and Copy**: Existing binaries in the target directory are deleted before the new builds are copied over to ensure no version mismatch [install_vs.bat:26-51]().

**Sources:** [install_vs.bat:1-55]()

## Directory Structure

TinyTracer follows a specific directory layout within the PIN installation that integrates with the PIN tools ecosystem.

### Standard Installation Layout

```mermaid
graph TB
    subgraph "C_pin[\"C:\\pin\\\"]"
        pin_exe["pin.exe"]
        
        subgraph "source_tools[\"source\\tools\\\"]"
            subgraph "tiny_tracer[\"tiny_tracer\\\"]"
                subgraph "install32_64[\"install32_64\\\"]"
                    run_me["run_me.bat"]
                    pin_attach["pin_attach.bat"]
                    
                    tracer32["TinyTracer32.dll"]
                    tracer64["TinyTracer64.dll"]
                    
                    config_ini["TinyTracer.ini"]
                    params_txt["params.txt"]
                    excluded_txt["excluded.txt"]
                    
                    pe_check["pe_check.exe"]
                    kdb_check["kdb_check.exe"]
                    syscall_extract["syscall_extract.exe"]
                end
            end
        end
    end
```

**Sources:** [install32_64/README.md:3-8](), [install_vs.bat:4-15]()

## Windows Registry Integration

TinyTracer provides Windows Explorer context menu integration through registry entries that enable right-click execution on PE files.

### Context Menu Registration

The `add_menu.reg` file creates context menu entries for both executable and DLL files [install32_64/add_menu.reg:3-25](). It points to the `run_me.bat` script located in the `install32_64` directory.

| Registry Key | Menu Text | Target Type | Mode |
|--------------|-----------|-------------|------|
| `HKEY_CLASSES_ROOT\exefile\shell\PIN_run` | "Run with PIN (Tiny Tracer)" | EXE | User |
| `HKEY_CLASSES_ROOT\dllfile\shell\PIN_run` | "Run with PIN (Tiny Tracer)" | DLL | User |
| `HKEY_CLASSES_ROOT\exefile\shell\PIN_run_admin` | "Run with PIN (Tiny Tracer) - as Administrator" | EXE | Admin |
| `HKEY_CLASSES_ROOT\dllfile\shell\PIN_run_admin` | "Run with PIN (Tiny Tracer) - as Administrator" | DLL | Admin |

**Sources:** [install32_64/add_menu.reg:1-26]()

### Registry Cleanup

The `delete_menu.reg` file removes all context menu entries for clean uninstallation by deleting the relevant `shell\PIN_run` keys [install32_64/delete_menu.reg:3-11]().

**Sources:** [install32_64/delete_menu.reg:1-11]()

## System Dependencies and Validation

TinyTracer utilizes several standalone Windows utilities (source available in `pe_utils`) to manage environment validation and architecture detection.

### Helper Utility Mapping

```mermaid
graph LR
    subgraph "Execution_Scripts[\"Execution Scripts\"]"
        run_me["run_me.bat"]
    end

    subgraph "Validation_Utilities[\"Validation Utilities\"]"
        kdb_check["kdb_check.exe"]
        pe_check["pe_check.exe"]
        syscall_extract["syscall_extract.exe"]
    end

    subgraph "System_States[\"System States\"]"
        kdb_state["Kernel Debugger Status"]
        arch_state["PE Architecture (x86/x64)"]
        syscall_state["Syscall Table Generation"]
    end

    run_me --> kdb_check
    run_me --> pe_check
    run_me --> syscall_extract

    kdb_check --> kdb_state
    pe_check --> arch_state
    syscall_extract --> syscall_state
```

### Utility Roles

| Utility | Purpose | Technical Detail |
|---------|---------|------------------|
| `kdb_check.exe` | **Kernel Debugger Validation** | Verifies if a kernel debugger is active to prevent conflicts with the PIN framework. |
| `pe_check.exe` | **Architecture Detection** | Inspects the PE header of the target to determine if it is 32-bit or 64-bit, allowing `run_me.bat` to select the correct `TinyTracer` DLL. |
| `syscall_extract.exe` | **Syscall Table Generation** | Extracts the system call numbers and names from system DLLs to generate a mapping used for syscall monitoring. |

**Sources:** [install32_64/README.md:14-16](), [install32_64/pe_check.exe:1-10](), [install32_64/kdb_check.exe:1-10](), [install32_64/syscall_extract.exe:1-10]()

## Linux Installation

For Linux environments, installation is managed via the `tiny_runner.sh` script. Users should refer to the internal documentation within that script for environment-specific setup instructions [install32_64/README.md:18-21]().

**Sources:** [install32_64/README.md:18-21]()

---

# Page: Running TinyTracer

# Running TinyTracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install32_64/dll_load32.exe](install32_64/dll_load32.exe)
- [install32_64/dll_load64.exe](install32_64/dll_load64.exe)
- [install32_64/gen_linux_syscalls.sh](install32_64/gen_linux_syscalls.sh)
- [install32_64/pin_attach.bat](install32_64/pin_attach.bat)
- [install32_64/run_me.bat](install32_64/run_me.bat)
- [install32_64/run_me_benchmark.bat](install32_64/run_me_benchmark.bat)
- [install32_64/sudo.vbs](install32_64/sudo.vbs)
- [install32_64/tiny_runner.sh](install32_64/tiny_runner.sh)

</details>



This document provides a comprehensive guide for executing TinyTracer to trace target applications and analyze their behavior. It covers the various execution methods, command-line options, configuration parameters, and output interpretation.

For information about building TinyTracer from source, see [Building TinyTracer](#6.1). For installation and setup procedures, see [Installation and Setup](#6.2). For Windows-specific integration features like context menu support, see [Windows Integration](#6.4).

## Execution Methods Overview

TinyTracer provides multiple execution methods depending on your analysis requirements and target platform:

### Execution Component Map
```mermaid
graph TB
    subgraph "Execution Entry Points"
        RUNME["run_me.bat / run_me_benchmark.bat<br/>Windows Main Scripts"]
        RUNNER["tiny_runner.sh<br/>Linux Main Script"] 
        ATTACH["pin_attach.bat<br/>Process Attachment"]
    end
    
    subgraph "PIN Framework Integration"
        PIN32["pin.exe (32-bit)<br/>Intel PIN Engine"]
        PIN64["pin.exe (64-bit)<br/>Intel PIN Engine"]
        PINLINUX["pin (Linux)<br/>Intel PIN Engine"]
    end
    
    subgraph "TinyTracer Tools"
        TOOL32["TinyTracer32.dll<br/>Windows 32-bit Tool"]
        TOOL64["TinyTracer64.dll<br/>Windows 64-bit Tool"]
        SO32["TinyTracer32.so<br/>Linux 32-bit Tool"]
        SO64["TinyTracer64.so<br/>Linux 64-bit Tool"]
    end
    
    subgraph "Helper Executables"
        DLL_LOAD32["dll_load32.exe<br/>32-bit DLL Loader"]
        DLL_LOAD64["dll_load64.exe<br/>64-bit DLL Loader"]
        PE_CHECK["pe_check.exe<br/>Arch Detector"]
        KDB_CHECK["kdb_check.exe<br/>KDB Validator"]
        SUDO_VBS["sudo.vbs<br/>UAC Elevation"]
    end
    
    subgraph "Output"
        TAG["*.tag Files<br/>Trace Results"]
    end
    
    RUNME --> PE_CHECK
    RUNME --> KDB_CHECK
    RUNME --> SUDO_VBS
    
    RUNME --> PIN32
    RUNME --> PIN64
    RUNNER --> PINLINUX
    ATTACH --> PIN32
    ATTACH --> PIN64
    
    PIN32 --> TOOL32
    PIN64 --> TOOL64
    PINLINUX --> SO32
    PINLINUX --> SO64
    
    TOOL32 --> DLL_LOAD32
    TOOL64 --> DLL_LOAD64
    
    TOOL32 --> TAG
    TOOL64 --> TAG
    SO32 --> TAG
    SO64 --> TAG
```

Sources: [install32_64/run_me.bat:1-126](), [install32_64/tiny_runner.sh:1-103](), [install32_64/pin_attach.bat:1-88](), [install32_64/run_me_benchmark.bat:1-148]()

## Windows Execution with run_me.bat

The primary execution method on Windows uses the `run_me.bat` script, which handles automatic architecture detection, configuration setup, and privilege elevation.

### Basic Usage

The script accepts three parameters through the Windows context menu integration or command line:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `TARGET_APP` | Path to target application | Full path to .exe or .dll file |
| `PE_TYPE` | Target file type | `exe` or `dll` |
| `IS_ADMIN` | Elevation request | `A` for admin mode, empty for normal |

### Execution Flow

```mermaid
flowchart TD
    START["run_me.bat Execution"]
    ARGS["Parameter Validation<br/>TARGET_APP, PE_TYPE, IS_ADMIN"]
    KDB["Kernel Debugger Check<br/>kdb_check.exe"]
    ARCH["Architecture Detection<br/>pe_check.exe"]
    SYSCALL["Syscall Table Generation<br/>syscall_extract.exe"]
    CONFIG["Configuration Setup<br/>Environment Variables"]
    EXEC["PIN Execution<br/>EXE_CMD or DLL_CMD"]
    ADMIN["Privilege Elevation<br/>sudo.vbs"]
    OUTPUT["Trace Output<br/>.tag file generation"]
    
    START --> ARGS
    ARGS --> KDB
    KDB --> ARCH
    ARCH --> SYSCALL
    SYSCALL --> CONFIG
    CONFIG --> EXEC
    EXEC --> ADMIN
    EXEC --> OUTPUT
    ADMIN --> OUTPUT
    
    ARGS -->|"Invalid args"| DISPLAY["Display Help Message"]
    KDB -->|"KDB enabled"| ERROR["Error: Disable KDB"]
    ARCH -->|"32-bit"| SET32["Set PINTOOL32"]
    ARCH -->|"64-bit"| SET64["Set PINTOOL64"]
    SET32 --> SYSCALL
    SET64 --> SYSCALL
```

Sources: [install32_64/run_me.bat:19-124]()

### Key Environment Variables

The script configures these critical environment variables:

- `PIN_DIR`: Intel PIN installation directory (default `C:\pin\`) [install32_64/run_me.bat:24]()
- `PIN_TOOLS_DIR`: TinyTracer installation directory [install32_64/run_me.bat:27]()
- `TRACED_MODULE`: Target module for tracing [install32_64/run_me.bat:34]()
- `OUT_PATH`: Output trace file path [install32_64/run_me.bat:36]()
- `SETTINGS_FILE`: Path to `TinyTracer.ini` [install32_64/run_me.bat:39]()
- `WATCH_ARGS`: Path to `params.txt` [install32_64/run_me.bat:44]()
- `EXCLUDED_FUNC`: Path to `excluded.txt` [install32_64/run_me.bat:48]()

### DLL and EXE Tracing Modes

The script distinguishes between direct executable execution and DLL loading:

1.  **EXE Mode**: Executes the target directly with optional `EXE_ARGS` [install32_64/run_me.bat:87, 98]().
2.  **DLL Mode**: Uses `dll_load32.exe` or `dll_load64.exe` to load the target DLL and call specific exports (defaulting to ordinal #1) [install32_64/run_me.bat:53-54, 84, 97]().

Sources: [install32_64/run_me.bat:72-115]()

## Linux Execution with tiny_runner.sh

The Linux execution script provides similar functionality with platform-specific adaptations for ELF binaries and Linux system calls.

### Usage Syntax

```bash
./tiny_runner.sh <target_app> [target_module]
```

Where:
- `target_app`: Path to the target executable (required) [install32_64/tiny_runner.sh:28]()
- `target_module`: Optional specific module to trace (defaults to main module) [install32_64/tiny_runner.sh:35]()

### Linux-Specific Configuration

- `PIN_DIR`: Defaults to `$HOME/pin/` [install32_64/tiny_runner.sh:53]().
- `SYSCALLS_TABLE`: Defaults to `syscalls.txt` [install32_64/tiny_runner.sh:71]().
- **Syscall Generation**: Uses `gen_linux_syscalls.sh` to dynamically generate the table if missing [install32_64/tiny_runner.sh:95-99]().

### Architecture Detection

The script uses the `file` command to identify `ELF 64-bit` or `ELF 32-bit` targets and selects the appropriate `.so` pintool [install32_64/tiny_runner.sh:77-93]().

Sources: [install32_64/tiny_runner.sh:73-101]()

## Performance Benchmarking

The `run_me_benchmark.bat` script extends `run_me.bat` by calculating total execution time for the traced process. It captures the `%time%` before and after the PIN execution, performing arithmetic to output the duration in `HH:MM:SS.ms` format [install32_64/run_me_benchmark.bat:100, 119, 137]().

Sources: [install32_64/run_me_benchmark.bat:100-137]()

## Process Attachment with pin_attach.bat

For analyzing already running processes, `pin_attach.bat` attaches TinyTracer via PID.

### Attachment Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| `TARGET_APP` | Path to target module | Yes |
| `TARGET_PID` | Process ID to attach to | Yes |
| `TAG_FILE` | Output file path | Optional |

Sources: [install32_64/pin_attach.bat:4-6, 79]()

## Privilege Elevation and Helpers

### sudo.vbs
TinyTracer uses `sudo.vbs` to request UAC elevation for tracing processes requiring administrative privileges. It builds a command string using `%COMSPEC%` and executes it with the `runas` verb via `Shell.Application` [install32_64/sudo.vbs:11, 20]().

### dll_load32/64.exe
These are specialized loaders used when `PE_TYPE` is set to `dll`. They are passed to PIN as the application to run, which then loads the actual target DLL for instrumentation [install32_64/run_me.bat:97]().

Sources: [install32_64/run_me.bat:95-97](), [install32_64/sudo.vbs:1-21]()

## PIN Command-Line Parameters

TinyTracer uses Intel PIN's command-line interface with specific parameters for instrumentation control:

| Parameter | Purpose | Configuration Source |
|-----------|---------|---------------------|
| `-t` | Specifies TinyTracer DLL/SO path | `PINTOOL` variable |
| `-m` | Target module to trace | `TRACED_MODULE` variable |
| `-o` | Output trace file | `OUT_PATH` / `TAG_FILE` |
| `-s` | Settings configuration file | `SETTINGS_FILE` (TinyTracer.ini) |
| `-b` | Function parameters watch list | `WATCH_ARGS` (params.txt) |
| `-x` | Function exclusion list | `EXCLUDED_FUNC` (excluded.txt) |
| `-l` | System call mapping table | `SYSCALLS_TABLE` (syscalls.txt) |
| `-follow_execv` | Follow child processes | Hardcoded in `run_me.bat` |
| `-pid` | Attach to process by PID | Used in `pin_attach.bat` |

Sources: [install32_64/run_me.bat:97-98](), [install32_64/tiny_runner.sh:101](), [install32_64/pin_attach.bat:79]()

## Output Interpretation

TinyTracer generates output in `.tag` format. The output path defaults to `[TARGET_APP].tag` [install32_64/run_me.bat:36]().

### Automatic File Generation
- **Syscall Table**: If `syscalls.txt` is missing, the scripts attempt to run `syscall_extract.exe` (Windows) [install32_64/run_me.bat:65-69]() or `gen_linux_syscalls.sh` (Linux) [install32_64/tiny_runner.sh:95-99]().
- **KDB Check**: `kdb_check.exe` is executed to ensure the Kernel Mode Debugger is disabled, as it conflicts with Intel PIN [install32_64/run_me.bat:56-63]().

Sources: [install32_64/run_me.bat:56-71](), [install32_64/tiny_runner.sh:95-99]()

---

# Page: Windows Integration

# Windows Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install32_64/add_menu.reg](install32_64/add_menu.reg)
- [install32_64/delete_menu.reg](install32_64/delete_menu.reg)
- [install32_64/gen_linux_syscalls.sh](install32_64/gen_linux_syscalls.sh)
- [install32_64/pe_check.exe](install32_64/pe_check.exe)
- [install32_64/run_me_benchmark.bat](install32_64/run_me_benchmark.bat)
- [install32_64/tiny_runner.sh](install32_64/tiny_runner.sh)

</details>



This document covers TinyTracer's Windows-specific integration features that enable seamless execution from the Windows shell and context menus. The Windows integration provides a user-friendly interface for launching TinyTracer analysis sessions without requiring command-line knowledge.

For information about general deployment and cross-platform usage, see [Deployment and Usage](#6). For build-specific Windows configurations, see [Building TinyTracer](#6.1).

## Overview

TinyTracer's Windows integration consists of three main components: Windows Explorer context menu integration through registry entries, batch script orchestration for execution, and administrative privilege elevation support. This integration allows users to right-click on executable files or DLLs and immediately start tracing them with TinyTracer.

## Windows Integration Architecture

```mermaid
graph TB
    subgraph "Windows Shell Integration"
        EXPLORER["Windows Explorer"]
        CONTEXT["Context Menu"]
        REGISTRY["Windows Registry<br/>HKEY_CLASSES_ROOT"]
    end
    
    subgraph "Execution Layer"
        RUN_ME["run_me.bat / run_me_benchmark.bat<br/>Main Execution Scripts"]
        PIN_ATTACH["pin_attach.bat<br/>Process Attachment"]
        SUDO_VBS["sudo.vbs<br/>Privilege Elevation"]
    end
    
    subgraph "TinyTracer Components"
        PE_CHECK["pe_check.exe<br/>Architecture Detection"]
        KDB_CHECK["kdb_check.exe<br/>Kernel Debugger Check"]
        SYSCALL_EXTRACT["syscall_extract.exe<br/>Syscall Table Generation"]
        PINTOOL32["TinyTracer32.dll"]
        PINTOOL64["TinyTracer64.dll"]
    end
    
    subgraph "Intel PIN Framework"
        PIN_EXE["pin.exe"]
        PIN_DIR["C:\\pin\\"]
    end
    
    EXPLORER --> CONTEXT
    CONTEXT --> REGISTRY
    REGISTRY --> RUN_ME
    RUN_ME --> PE_CHECK
    RUN_ME --> KDB_CHECK
    RUN_ME --> SYSCALL_EXTRACT
    RUN_ME --> SUDO_VBS
    RUN_ME --> PIN_EXE
    PIN_ATTACH --> PIN_EXE
    PIN_EXE --> PINTOOL32
    PIN_EXE --> PINTOOL64
```

Sources: [install32_64/run_me_benchmark.bat:24-98](), [install32_64/add_menu.reg:1-26](), [install32_64/pe_check.exe:1-13]()

## Context Menu Integration

The Windows context menu integration is implemented through registry entries that add "Run with PIN (Tiny Tracer)" options to executable files and DLLs. The system provides both standard and administrator execution modes.

### Registry Structure

```mermaid
graph TB
    subgraph "HKEY_CLASSES_ROOT Registry Structure"
        EXEFILE["exefile\\shell"]
        DLLFILE["dllfile\\shell"]
        
        subgraph "Standard Execution"
            PIN_RUN_EXE["PIN_run<br/>@='Run with PIN (Tiny Tracer)'"]
            PIN_RUN_DLL["PIN_run<br/>@='Run with PIN (Tiny Tracer)'"]
            EXE_CMD["command<br/>run_me.bat %1 exe U"]
            DLL_CMD["command<br/>run_me.bat %1 dll U"]
        end
        
        subgraph "Administrator Execution"
            PIN_RUN_ADMIN_EXE["PIN_run_admin<br/>@='Run with PIN (Tiny Tracer) - as Administrator'"]
            PIN_RUN_ADMIN_DLL["PIN_run_admin<br/>@='Run with PIN (Tiny Tracer) - as Administrator'"]
            EXE_ADMIN_CMD["command<br/>run_me.bat %1 exe A"]
            DLL_ADMIN_CMD["command<br/>run_me.bat %1 dll A"]
        end
    end
    
    EXEFILE --> PIN_RUN_EXE
    EXEFILE --> PIN_RUN_ADMIN_EXE
    DLLFILE --> PIN_RUN_DLL
    DLLFILE --> PIN_RUN_ADMIN_DLL
    
    PIN_RUN_EXE --> EXE_CMD
    PIN_RUN_DLL --> DLL_CMD
    PIN_RUN_ADMIN_EXE --> EXE_ADMIN_CMD
    PIN_RUN_ADMIN_DLL --> DLL_ADMIN_CMD
```

The registry entries are managed through two files:

| File | Purpose |
|------|---------|
| `add_menu.reg` | Installs context menu entries for `exefile` and `dllfile` [install32_64/add_menu.reg:3-25]() |
| `delete_menu.reg` | Removes context menu entries from registry [install32_64/delete_menu.reg:3-11]() |

The context menu commands pass three parameters to `run_me.bat`: the target file path (`%1`), the file type (`exe` or `dll`), and the execution mode (`U` for user, `A` for administrator) [install32_64/add_menu.reg:7-25]().

Sources: [install32_64/add_menu.reg:3-25](), [install32_64/delete_menu.reg:3-11]()

## Main Execution Script

The `run_me.bat` (and its benchmark variant `run_me_benchmark.bat`) serves as the primary orchestrator for TinyTracer execution on Windows. It handles parameter validation, environment setup, architecture detection, and PIN tool invocation.

### Script Execution Flow

```mermaid
flowchart TD
    START["Script Start<br/>run_me_benchmark.bat"]
    VALIDATE["Parameter Validation<br/>TARGET_APP, PE_TYPE, IS_ADMIN"]
    ENV_SETUP["Environment Setup<br/>PIN_DIR, PIN_TOOLS_DIR<br/>Configuration Files"]
    KDB_CHECK["Kernel Debugger Check<br/>kdb_check.exe"]
    SYSCALL_GEN["Syscall Table Generation<br/>syscall_extract.exe"]
    ARCH_DETECT["Architecture Detection<br/>pe_check.exe"]
    ARCH_32["32-bit Mode<br/>TinyTracer32.dll"]
    ARCH_64["64-bit Mode<br/>TinyTracer64.dll"]
    ADMIN_CHECK{"Administrator Mode?<br/>IS_ADMIN == 'A'"}
    SUDO_EXEC["Elevated Execution<br/>sudo.vbs"]
    DIRECT_EXEC["Direct Execution<br/>pin.exe"]
    
    START --> VALIDATE
    VALIDATE --> ENV_SETUP
    ENV_SETUP --> KDB_CHECK
    KDB_CHECK --> SYSCALL_GEN
    SYSCALL_GEN --> ARCH_DETECT
    ARCH_DETECT --> ARCH_32
    ARCH_DETECT --> ARCH_64
    ARCH_32 --> ADMIN_CHECK
    ARCH_64 --> ADMIN_CHECK
    ADMIN_CHECK -->|Yes| SUDO_EXEC
    ADMIN_CHECK -->|No| DIRECT_EXEC
```

### Configuration and File Paths

The script establishes a standardized directory structure and configuration file locations:

| Configuration | Default Path | Purpose |
|---------------|--------------|---------|
| `PIN_DIR` | `C:\pin\` | Intel PIN framework root [install32_64/run_me_benchmark.bat:24]() |
| `PIN_TOOLS_DIR` | `C:\pin\source\tools\tiny_tracer\install32_64\` | TinyTracer installation [install32_64/run_me_benchmark.bat:27]() |
| `SETTINGS_FILE` | `TinyTracer.ini` | Main configuration [install32_64/run_me_benchmark.bat:39]() |
| `WATCH_ARGS` | `params.txt` | Function parameter logging [install32_64/run_me_benchmark.bat:44]() |
| `EXCLUDED_FUNC` | `excluded.txt` | Function exclusion list [install32_64/run_me_benchmark.bat:48]() |
| `SYSCALLS_TABLE` | `syscalls.txt` | Syscall mapping table [install32_64/run_me_benchmark.bat:51]() |

The script automatically detects the target architecture using `pe_check.exe` [install32_64/run_me_benchmark.bat:71]() and selects the appropriate PIN tool version (`TinyTracer32.dll` or `TinyTracer64.dll`) based on the error level returned [install32_64/run_me_benchmark.bat:72-81]().

Sources: [install32_64/run_me_benchmark.bat:23-81](), [install32_64/run_me_benchmark.bat:97-98]()

## Linux Syscall Generation Utility

While primarily a Windows-focused tool, TinyTracer includes `gen_linux_syscalls.sh` to generate compatible syscall tables for Linux environments. This ensures that the `syscalls.txt` format remains consistent across platforms.

The script performs the following:
1.  Identifies `__NR_*` macros using the C preprocessor [install32_64/gen_linux_syscalls.sh:24-27]().
2.  Generates and compiles a temporary C program to evaluate these macros to their integer values [install32_64/gen_linux_syscalls.sh:32-42]().
3.  Outputs a CSV file in the format `0x[hex_id],[name]`, mirroring the Windows `ntdll` dump format [install32_64/gen_linux_syscalls.sh:45-49]().

Sources: [install32_64/gen_linux_syscalls.sh:1-50](), [install32_64/tiny_runner.sh:95-99]()

## System Requirements and Dependencies

The Windows integration requires several system components and utilities to function properly:

### Required Utilities

| Utility | Purpose | Source Pointer |
|---------|---------|-------------------|
| `pe_check.exe` | Determines target architecture (32/64-bit) | [install32_64/pe_check.exe:1-13]() |
| `kdb_check.exe` | Detects kernel debugger presence to avoid PIN conflicts | [install32_64/run_me_benchmark.bat:56-63]() |
| `syscall_extract.exe` | Generates syscall mapping tables from the host OS | [install32_64/run_me_benchmark.bat:65-69]() |
| `dll_load32.exe` | Helper to load 32-bit DLLs for tracing | [install32_64/run_me_benchmark.bat:53]() |
| `dll_load64.exe` | Helper to load 64-bit DLLs for tracing | [install32_64/run_me_benchmark.bat:54]() |

### Environment Checks

The scripts perform several environment validation checks before execution:

1.  **Kernel Debugger Detection**: The script `kdb_check.exe` is invoked to ensure no kernel-mode debuggers are active, as they can cause PIN to crash or behave unexpectedly [install32_64/run_me_benchmark.bat:56-63]().
2.  **Architecture Validation**: `pe_check.exe` is used to determine if the target is 32-bit or 64-bit, setting the `PINTOOL` and `DLL_LOAD` variables accordingly [install32_64/run_me_benchmark.bat:71-81]().
3.  **Syscall Table Presence**: If `syscalls.txt` is missing, the script attempts to generate it using `syscall_extract.exe` [install32_64/run_me_benchmark.bat:65-69]().

Sources: [install32_64/run_me_benchmark.bat:53-81](), [install32_64/pe_check.exe:1-13]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crc.h](Crc.h)
- [DisasmCache.h](DisasmCache.h)
- [SysUtil.cpp](SysUtil.cpp)
- [Util.cpp](Util.cpp)
- [Util.h](Util.h)

</details>



This document covers the utility functions and performance optimization features that support TinyTracer's core instrumentation and analysis capabilities. These systems provide essential services for string manipulation, memory safety, data conversion, and performance optimization across all TinyTracer components.

For detailed information about utility functions, see [Utility Functions](#7.1). For performance optimization through instruction caching, see [Disassembly Cache](#7.2).

## Overview

TinyTracer's supporting systems consist of two primary components that provide foundational services to the main instrumentation engine:

1.  **Utility Functions** - A comprehensive set of string manipulation, memory safety, and data conversion utilities.
2.  **Disassembly Cache** - A performance optimization system that caches instruction disassembly results using CRC64 checksums.

## System Architecture

### Supporting Systems Integration

```mermaid
graph TB
    subgraph "Core TinyTracer Components"
        MAIN["TinyTracer.cpp<br/>Main Orchestrator"]
        ANTIDEBUG["AntiDebug System"]
        ANTIVM["AntiVm System"] 
        TRACE["TraceLog System"]
        SETTINGS["Settings System"]
        FUNCWATCH["FuncWatch System"]
    end
    
    subgraph "Supporting Systems"
        UTIL["util namespace<br/>Utility Functions"]
        CACHE["DisasmCache<br/>Instruction Cache"]
        CRC["crc64()<br/>Checksum Engine"]
        SYS["SysUtil<br/>Platform Abstractions"]
    end
    
    subgraph "Core Functions"
        HEXDUMP["hexdump()"]
        STRUTILS["String Utilities<br/>iequals(), trim(), etc."]
        MEMUTILS["Memory Safety<br/>getAsciiLen(), etc."]
        CONVERT["loadInt()"]
        PATHUTILS["makePath(), getDllName()"]
    end
    
    MAIN --> UTIL
    ANTIDEBUG --> UTIL
    ANTIVM --> UTIL
    TRACE --> UTIL
    SETTINGS --> UTIL
    FUNCWATCH --> UTIL
    
    MAIN --> CACHE
    TRACE --> CACHE
    
    UTIL --> HEXDUMP
    UTIL --> STRUTILS
    UTIL --> MEMUTILS
    UTIL --> CONVERT
    UTIL --> PATHUTILS
    
    CACHE --> CRC
    UTIL --> SYS
```

**Sources:** [Util.h:28-83](), [Util.cpp:1-157](), [DisasmCache.h:11-54](), [Crc.h:1-42](), [SysUtil.cpp:43-104]()

### Data Flow and Dependencies

```mermaid
flowchart LR
    subgraph "Input Data"
        BINDATA["Binary Data<br/>Memory Buffers"]
        STRINGS["String Data<br/>Paths, Names, etc."]
        INSTRUCTIONS["Instruction Data<br/>Disassembly Strings"]
    end
    
    subgraph "Utility Processing"
        SAFETY["Memory Safety<br/>PIN_CheckReadAccess()"]
        PARSING["String Parsing<br/>splitList(), trim()"]
        CONVERSION["Data Conversion<br/>loadInt(), stripQuotes()"]
        FORMATTING["Data Formatting<br/>hexdump(), getDllName()"]
        PLATFORM["SysUtil<br/>getReadableMemSize()"]
    end
    
    subgraph "Cache Processing"
        CHECKSUMS["CRC64 Calculation<br/>calcChecks()"]
        LOOKUP["Cache Lookup<br/>get()"]
        STORAGE["Cache Storage<br/>put()"]
    end
    
    subgraph "Output"
        SAFEDATA["Validated Data"]
        FORMATTED["Formatted Output"]
        CACHED["Cached Results"]
    end
    
    BINDATA --> SAFETY
    STRINGS --> PARSING
    STRINGS --> CONVERSION
    BINDATA --> FORMATTING
    BINDATA --> PLATFORM
    
    INSTRUCTIONS --> CHECKSUMS
    CHECKSUMS --> LOOKUP
    CHECKSUMS --> STORAGE
    
    SAFETY --> SAFEDATA
    PARSING --> SAFEDATA
    CONVERSION --> SAFEDATA
    FORMATTING --> FORMATTED
    PLATFORM --> SAFEDATA
    
    LOOKUP --> CACHED
    STORAGE --> CACHED
```

**Sources:** [Util.cpp:9-24](), [Util.cpp:26-52](), [DisasmCache.h:13-17](), [DisasmCache.h:28-50](), [SysUtil.cpp:43-104]()

## Utility Functions Categories

The utility functions in the `util` namespace are organized into several functional categories to support the tool's operations:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **String Comparison** | `iequals()`, `isStrEqualI()` | Case-insensitive string comparison [Util.cpp:68-77](), [Util.cpp:116-127]() |
| **String Manipulation** | `trim()`, `stripQuotes()`, `splitList()`, `wstr_to_str()` | Text processing and parsing [Util.cpp:79-114](), [Util.h:71-78]() |
| **Memory Safety** | `getAsciiLen()`, `getAsciiLenW()`, `getReadableMemSize()` | Safe memory access and validation [Util.cpp:44-52](), [SysUtil.cpp:43-104]() |
| **Data Conversion** | `loadInt()` | Template-based integer parsing from strings [Util.h:42-64]() |
| **Path Processing** | `getDllName()`, `getDirectory()`, `makePath()` | Filesystem path manipulation [Util.cpp:54-66](), [Util.cpp:129-156]() |
| **Binary Formatting** | `hexdump()` | Convert memory buffers to readable hex strings [Util.cpp:9-24]() |

**Sources:** [Util.h:28-83](), [Util.cpp:1-157](), [SysUtil.cpp:43-104]()

## Disassembly Cache Architecture

### Cache Implementation Details

The `DisasmCache` structure provides a high-performance mechanism to avoid redundant disassembly of frequently executed instructions. It maps 64-bit checksums of disassembly strings to pre-allocated character buffers.

```mermaid
graph TB
    subgraph "Cache Operations"
        INPUT["Disassembly String<br/>Input"]
        CALC["calcChecks()<br/>CRC64 Calculation"]
        CHECK["get()<br/>Cache Lookup"]
        STORE["put()<br/>Cache Storage"]
    end
    
    subgraph "Storage Layer"
        MAP["std::map<uint64_t, char*><br/>disasmLines"]
        KEYS["CRC64 Keys<br/>uint64_t checksums"]
        VALUES["String Buffers<br/>malloc'd char arrays"]
    end
    
    subgraph "CRC64 Engine"
        TABLE["crc64_tab[256]<br/>Lookup Table"]
        FUNC["crc64()<br/>Hash Function"]
    end
    
    INPUT --> CALC
    CALC --> CHECK
    CHECK --> MAP
    CHECK -->|miss| STORE
    STORE --> MAP
    
    CALC --> FUNC
    FUNC --> TABLE
    
    MAP --> KEYS
    MAP --> VALUES
```

**Sources:** [DisasmCache.h:11-54](), [Crc.h:44-183]()

### Performance Characteristics

The disassembly cache provides significant performance benefits by:

1.  **Hash-based Lookup** - Uses CRC64 checksums for efficient cache access via `std::map<uint64_t, char*>` [DisasmCache.h:53]().
2.  **Manual Memory Management** - Allocates string buffers using `malloc` in `put()` [DisasmCache.h:45]() and ensures cleanup in the destructor [DisasmCache.h:21-26]().
3.  **Collision Resistance** - Employs the "Jones" CRC64 variant with a 256-entry lookup table for high-speed, low-collision hashing [Crc.h:3-13](), [Crc.h:44-183]().

The cache stores instruction disassembly strings using their CRC64 checksums as keys, implemented in the `calcChecks()` method [DisasmCache.h:13-17]().

## Memory Safety and Platform Abstraction

TinyTracer integrates closely with Intel PIN's memory validation system and provides platform-specific abstractions for memory querying.

*   **Memory Validation**: Functions like `hexdump` and `getStrLen` utilize `PIN_CheckReadAccess` to verify memory readability before access [Util.cpp:13-15](), [Util.cpp:33-35]().
*   **Platform Abstraction**: `getReadableMemSize` provides a cross-platform way to determine the size of a readable memory region, using `VirtualQuery` on Windows [SysUtil.cpp:51-73]() and parsing `/proc/self/maps` on Linux [SysUtil.cpp:75-102]().
*   **Constants**: Defines essential constants like `PAGE_SIZE` (0x1000) and `PATH_SEPARATOR` based on the target OS [Util.h:17-25]().

**Sources:** [Util.h:11-25](), [Util.cpp:9-52](), [SysUtil.cpp:43-104]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PinLocker.h](PinLocker.h)
- [SysUtil.cpp](SysUtil.cpp)
- [ThreadMapper.cpp](ThreadMapper.cpp)
- [ThreadMapper.h](ThreadMapper.h)
- [Util.cpp](Util.cpp)
- [Util.h](Util.h)

</details>



This document covers the utility functions that provide essential string manipulation, memory safety, data conversion, and path processing capabilities throughout TinyTracer. These functions form the foundation layer that supports higher-level systems including anti-analysis detection, configuration parsing, and trace logging.

For information about the disassembly cache optimization system, see [7.2](). For details about the main instrumentation architecture that uses these utilities, see [2]().

## Overview

The utility system is implemented across several components that provide a comprehensive set of helper functions used throughout TinyTracer:

| Category | Purpose | Key Entities |
|----------|---------|---------------|
| **String Processing** | Case-insensitive comparison, trimming, splitting | `util::iequals`, `util::trim`, `util::splitList` |
| **Memory Safety** | Safe string length calculation with PIN protection | `util::getAsciiLen`, `util::getAsciiLenW` |
| **Data Conversion** | String to integer conversion, hex dumping | `util::loadInt`, `util::hexdump` |
| **Path Processing** | DLL name extraction, path construction | `util::getDllName`, `util::makePath` |
| **Platform Abstraction**| Cross-platform memory querying | `getReadableMemSize`, `PAGE_SIZE` |
| **Thread Safety** | Synchronization wrappers for PIN locks | `PinLocker`, `PinDataLock` |

## String Manipulation Utilities

### Case-Insensitive String Operations

TinyTracer provides multiple functions for case-insensitive string comparison to handle Windows API names and configuration values:

- `iequals()` [Util.cpp:68-77]() - Compares two strings ignoring case, with early length check optimization.
- `isStrEqualI()` [Util.cpp:116-127]() - Alternative case-insensitive comparison implementation.

### String Processing Functions

The utility system includes comprehensive string processing capabilities:

- `trim()` [Util.cpp:103-107]() - Removes whitespace from both ends of strings using internal `ltrim` and `rtrim` helpers [Util.cpp:89-101]().
- `splitList()` [Util.cpp:79-87]() - Splits strings by delimiter into vector components.
- `stripQuotes()` [Util.cpp:109-114]() - Removes quotation marks from configuration values.

```mermaid
graph TB
    subgraph "String Processing Pipeline"
        INPUT["Raw Configuration String"]
        STRIP["util::stripQuotes"]
        TRIM["util::trim"]
        SPLIT["util::splitList"]
        COMPARE["util::iequals / util::isStrEqualI"]
        OUTPUT["Processed Values"]
    end
    
    INPUT --> STRIP
    STRIP --> TRIM  
    TRIM --> SPLIT
    SPLIT --> COMPARE
    COMPARE --> OUTPUT
```

**Sources:** [Util.h:36-70](), [Util.cpp:68-127]()

## Memory Safety Utilities

### Safe String Length Calculation

TinyTracer implements memory-safe string length functions that use PIN's memory access checking to prevent crashes when analyzing potentially corrupted or malicious code. The internal template `getStrLen<CHAR_T>` [Util.cpp:28-41]() performs the core logic, which is then wrapped for specific types.

- `getAsciiLen()` [Util.cpp:44-47]() - Calculates ASCII string length with `PIN_CheckReadAccess()` validation.
- `getAsciiLenW()` [Util.cpp:49-52]() - Wide character string length calculation with memory safety.

### Character Classification Macros

The system defines character classification macros for consistent string validation:

- `IS_PRINTABLE(c)` [Util.h:11]() - Checks if character is printable (0x20-0x7e range).
- `IS_ENDLINE(c)` [Util.h:12]() - Identifies line ending characters (0x0A, 0x0D).

```mermaid
graph TB
    subgraph "Memory Safety Validation"
        PTR["Memory Pointer"]
        CHECK["PIN_CheckReadAccess"]
        VALIDATE["util::getStrLen Template"]
        RESULT["Safe String Length"]
    end
    
    subgraph "Character Classes"
        PRINT["IS_PRINTABLE"]
        ENDLINE["IS_ENDLINE"]
        NULL["Null Terminator"]
    end
    
    PTR --> CHECK
    CHECK --> VALIDATE
    VALIDATE --> PRINT
    VALIDATE --> ENDLINE  
    VALIDATE --> NULL
    PRINT --> RESULT
    ENDLINE --> RESULT
    NULL --> RESULT
```

**Sources:** [Util.h:11-12](), [Util.cpp:28-52]()

## Data Conversion Utilities

### Hexadecimal Dump Generation

The `hexdump()` function [Util.cpp:9-24]() creates readable hex representations of memory buffers. It checks read access for every byte using `PIN_CheckReadAccess` [Util.cpp:13]() and uses `IS_PRINTABLE` to decide between showing the character or a `\x` escaped hex value.

### Integer Parsing

The `loadInt<T_INT>` template [Util.h:42-64]() provides flexible string-to-integer conversion. It supports:
- Automatic removal of parentheses (e.g., `(-1)` to `-1`) [Util.h:46-51]().
- Hexadecimal parsing via the `as_hex` flag [Util.h:55-57]().

### Wide String Conversion

The inline function `wstr_to_str()` [Util.h:71-78]() handles wide character to ASCII conversion by truncating `wchar_t` values into a provided `char` buffer.

```mermaid
graph LR
    subgraph "Data Conversion Functions"
        HEX["util::hexdump"]
        INT["util::loadInt"]
        WSTR["util::wstr_to_str"]
    end
    
    subgraph "Input Types"
        MEMORY["Memory Buffer"]
        STRING["String Value"]
        WIDE["Wide String"]
    end
    
    subgraph "Output Formats"
        HEXOUT["Hex Dump (std::wstring)"]
        INTOUT["Integer Value (T_INT)"]
        ASCII["ASCII String (char*)"]
    end
    
    MEMORY --> HEX
    STRING --> INT
    WIDE --> WSTR
    
    HEX --> HEXOUT
    INT --> INTOUT
    WSTR --> ASCII
```

**Sources:** [Util.h:42-78](), [Util.cpp:9-24]()

## Path and System Utilities

### Path Processing

TinyTracer provides functions to normalize and construct file paths across the tracer components:

- `getDllName()` [Util.cpp:54-66]() - Extracts the base name from full paths, removes extensions, and converts to lowercase.
- `getDirectory()` / `getFilename()` [Util.cpp:129-145]() - Splits paths into directory and file components.
- `makePath()` [Util.cpp:147-156]() - Constructs a full path string using the platform-specific `PATH_SEPARATOR` [Util.h:21-25]().

### Platform Abstractions (SysUtil)

The `SysUtil` component provides abstractions for OS-level queries:

- `getReadableMemSize()` [SysUtil.cpp:43-104]() - Determines the size of a readable memory region starting at a given address. On Windows, it uses `VirtualQuery` [SysUtil.cpp:52](); on Linux, it parses `/proc/self/maps` [SysUtil.cpp:76]().
- `PAGE_SIZE` [Util.h:18]() - Constant defined as `0x1000`.

**Sources:** [Util.h:17-25](), [Util.cpp:54-66, 129-156](), [SysUtil.cpp:43-104]()

## Thread Safety and Synchronization

TinyTracer uses custom RAII wrappers to manage PIN locks, ensuring thread safety during instrumentation and logging.

### Lock Wrappers

- `PinLocker` [PinLocker.h:8-20]() - Automatically calls `PIN_LockClient()` on construction and `PIN_UnlockClient()` on destruction.
- `PinDataLock` [PinLocker.h:24-40]() - Manages a specific `PIN_LOCK` object using `PIN_GetLock()` and `PIN_ReleaseLock()`.

### Thread Mapping

The `ThreadMapper` class [ThreadMapper.h:11-98]() tracks relationships between threads, specifically mapping parent threads to their spawned children. It uses `PinDataLock` internally [ThreadMapper.h:22, 28, 36, 42, 55, 62, 76]() to protect its internal maps (`m_threadToParent`, `m_PinTid_to_OsTid`, etc.).

```mermaid
graph TD
    subgraph "Thread Safety Entities"
        PL["PinLocker"]
        PDL["PinDataLock"]
        TM["ThreadMapper"]
    end

    subgraph "PIN API Calls"
        PLC["PIN_LockClient"]
        PUL["PIN_UnlockClient"]
        PGL["PIN_GetLock"]
        PRL["PIN_ReleaseLock"]
    end

    PL -- "RAII Wrap" --> PLC
    PL -- "RAII Wrap" --> PUL
    PDL -- "RAII Wrap" --> PGL
    PDL -- "RAII Wrap" --> PRL
    TM -- "Uses" --> PDL
```

**Sources:** [PinLocker.h:1-40](), [ThreadMapper.h:11-98]()

## Function Reference

| Function | Purpose | Input/Output | Memory Safe |
|----------|---------|--------------|-------------|
| `hexdump()` | Create hex dump of memory buffer | `uint8_t*` → `std::wstring` | ✓ |
| `getAsciiLen()` | Calculate ASCII string length | `char*` → `size_t` | ✓ |
| `getAsciiLenW()` | Calculate wide string length | `wchar_t*` → `size_t` | ✓ |
| `getDllName()` | Extract DLL basename from path | `std::string` → `std::string` | ✓ |
| `iequals()` | Case-insensitive string comparison | `std::string` × 2 → `bool` | ✓ |
| `splitList()` | Split string by delimiter | `std::string` → `size_t` (count) | ✓ |
| `trim()` | Remove whitespace from string | `std::string&` (in-place) | ✓ |
| `loadInt()` | Parse integer from string | `std::string` → `T_INT` | ✓ |
| `getReadableMemSize()`| Query readable memory region size | `VOID*` → `size_t` | ✓ |
| `wstr_to_str()` | Convert wide string to ASCII | `wchar_t*` → `char*` | ✓ |

**Sources:** [Util.h:28-83](), [Util.cpp:9-156](), [SysUtil.cpp:43-104]()

---

# Page: Disassembly Cache

# Disassembly Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Crc.h](Crc.h)
- [DisasmCache.h](DisasmCache.h)
- [TinyTracer.cpp](TinyTracer.cpp)

</details>



The Disassembly Cache system provides performance optimization for TinyTracer by caching disassembled instruction strings to avoid redundant disassembly operations during binary instrumentation. This system uses CRC64 checksums to efficiently identify and retrieve previously disassembled instructions, reducing computational overhead during dynamic analysis.

This document covers the caching mechanism, checksum calculation, and memory management. For information about the broader utility functions framework, see [7.1 Utility Functions]().

## Architecture Overview

The Disassembly Cache operates as a standalone optimization layer that can be integrated into TinyTracer's instrumentation pipeline. The system consists of two main components: the cache management structure and the CRC64 checksum calculation engine.

### Cache System Architecture

The following diagram maps the high-level cache system to the specific implementation entities in `DisasmCache.h` and `Crc.h`.

```mermaid
graph TB
    subgraph "DisasmCache_Struct [DisasmCache.h]"
        DC["DisasmCache"]
        MAP["std::map<uint64_t, char*> disasmLines"]
        GET["get(uint32_t crc32)"]
        PUT["put(const std::string& _disasm)"]
        CALC["calcChecks(const std::string& _disasm)"]
    end
    
    subgraph "CRC64_Engine [Crc.h]"
        CRC64["crc64(uint64_t crc, const unsigned char* s, uint64_t l)"]
        TABLE["crc64_tab[256]"]
    end
    
    subgraph "Memory_Management [Standard Lib]"
        MALLOC["malloc(len + 1)"]
        MEMCPY["memcpy(buf, _disasm.c_str(), len)"]
        FREE["free(buf)"]
    end
    
    DC --> MAP
    DC --> GET
    DC --> PUT
    DC --> CALC
    
    CALC --> CRC64
    CRC64 --> TABLE
    
    PUT --> MALLOC
    PUT --> MEMCPY
    DC --> FREE
    
    GET --> MAP
    PUT --> MAP
```

Sources: [DisasmCache.h:11-54](), [Crc.h:175-183]()

### Cache Workflow

The data flow within the cache system ensures that unique disassembly strings are only processed once.

```mermaid
flowchart TD
    START["Disassembly Request"]
    CALC_CRC["DisasmCache::calcChecks(_disasm)"]
    CRC64_FUNC["crc64(init, data, length)"]
    LOOKUP["DisasmCache::get(checksum)"]
    CACHE_HIT{"Cache Hit?"}
    RETURN_CACHED["Return Cached char*"]
    ALLOCATE["malloc(len + 1)"]
    COPY["memcpy(buf, _disasm.c_str(), len)"]
    STORE["disasmLines[checksum] = buf"]
    RETURN_NEW["Return New char*"]
    
    START --> CALC_CRC
    CALC_CRC --> CRC64_FUNC
    CRC64_FUNC --> LOOKUP
    LOOKUP --> CACHE_HIT
    CACHE_HIT -->|Yes| RETURN_CACHED
    CACHE_HIT -->|No| ALLOCATE
    ALLOCATE --> COPY
    COPY --> STORE
    STORE --> RETURN_NEW
```

Sources: [DisasmCache.h:13-17](), [DisasmCache.h:28-35](), [DisasmCache.h:37-50]()

## CRC64 Checksum System

The cache uses CRC64 checksums with "Jones" coefficients, the same variant used by Redis, for reliable and fast identification of disassembly strings [Crc.h:3-13]().

### CRC64 Implementation Details

| Property | Value |
|----------|-------|
| Algorithm | `crc-64-jones` |
| Width | 64 bits |
| Polynomial | `0xad93d23594c935a9` |
| Reflected In | True |
| Xor_In | `0xffffffffffffffff` |
| Reflected_Out | True |
| Xor_Out | `0x0` |
| Test Vector | `Check("123456789"): 0xe9c6d914c4b8d9ca` |

The `calcChecks` function computes the CRC64 checksum for a disassembly string [DisasmCache.h:13-17]():

```cpp
static uint64_t calcChecks(const std::string& _disasm)
{
    uint64_t init = 0;
    return crc64(init, (unsigned char*)_disasm.c_str(), _disasm.length());
}
```

The core `crc64` calculation iterates through each byte of the input string, using a precomputed lookup table `crc64_tab` for efficiency [Crc.h:44-173]().

Sources: [DisasmCache.h:13-17](), [Crc.h:3-13](), [Crc.h:175-183]()

## Cache Operations

The `DisasmCache` struct provides two primary operations for cache management: retrieval and storage of disassembled instruction strings.

### Cache Retrieval

The `get` method performs lookups in the `disasmLines` map using the CRC64 checksum [DisasmCache.h:28-35]():

```cpp
const char* get(uint32_t crc32)
{
    auto itr = disasmLines.find(crc32);
    if (itr == disasmLines.end()) {
        return nullptr;
    }
    return disasmLines[crc32];
}
```

### Cache Storage

The `put` method handles both cache lookups and new entry creation. It first calls `calcChecks` to generate a key, then attempts a `get`. If the string is missing, it performs manual memory allocation to store a persistent copy of the string [DisasmCache.h:37-50]().

Sources: [DisasmCache.h:28-35](), [DisasmCache.h:37-50]()

## Memory Management

The cache implements manual memory lifecycle management to ensure that cached strings remain valid for the duration of the tool's execution.

### Memory Allocation Strategy

Each cached disassembly string is allocated as a separate buffer using `malloc` to ensure the pointer remains stable regardless of `std::map` rebalancing [DisasmCache.h:44-49]():

```cpp
const size_t len = _disasm.length();
char *buf = (char*)::malloc(len + 1);
::memcpy(buf, _disasm.c_str(), len);
buf[len] = 0;
```

### Cleanup Process

The `~DisasmCache` destructor iterates through the `disasmLines` map and explicitly calls `free` on every stored pointer to prevent memory leaks [DisasmCache.h:21-26]():

```cpp
~DisasmCache() {
    for (auto itr = disasmLines.begin(); itr != disasmLines.end(); ++itr) {
        char* buf = itr->second;
        if (buf) free(buf);
    }
}
```

### Data Structure Layout

| Component | Type | Purpose |
|-----------|------|---------|
| `disasmLines` | `std::map<uint64_t, char*>` | Maps CRC64 checksums to persistent string buffers [DisasmCache.h:53]() |
| Buffer allocation | `char*` | Null-terminated C strings for disassembly text [DisasmCache.h:45]() |
| Checksum keys | `uint64_t` | CRC64 hashes for O(log n) lookup [DisasmCache.h:13]() |

Sources: [DisasmCache.h:21-26](), [DisasmCache.h:44-49](), [DisasmCache.h:53]()

## Integration and Performance

The `DisasmCache` is integrated into the core tracing logic (referenced in `TinyTracer.cpp` [TinyTracer.cpp:23]()) to optimize the instruction-level instrumentation pipeline.

### Performance Benefits

1. **Eliminating Redundant Operations**: Frequently encountered instruction patterns (e.g., in loops) are disassembled only once.
2. **Pointer Stability**: By returning a `const char*` to a `malloc`'d buffer, the system avoids repeated `std::string` object creation and destruction.
3. **Collision Resistance**: The use of `crc-64-jones` [Crc.h:6-13]() provides a much lower collision probability than standard 32-bit hashes, ensuring that different instructions are not incorrectly identified as the same.

Sources: [TinyTracer.cpp:23](), [DisasmCache.h:11-54](), [Crc.h:175-183]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiDebug.cpp](AntiDebug.cpp)
- [AntiVm.cpp](AntiVm.cpp)
- [AntiVm.h](AntiVm.h)
- [Crc.h](Crc.h)
- [DisasmCache.h](DisasmCache.h)
- [EvasionWatch.h](EvasionWatch.h)
- [FuncWatch.h](FuncWatch.h)
- [ModuleInfo.cpp](ModuleInfo.cpp)
- [ModuleInfo.h](ModuleInfo.h)
- [ProcessInfo.cpp](ProcessInfo.cpp)
- [ProcessInfo.h](ProcessInfo.h)
- [README.md](README.md)
- [Settings.h](Settings.h)
- [TinyTracer.cpp](TinyTracer.cpp)
- [TinyTracer.h](TinyTracer.h)
- [TraceLog.h](TraceLog.h)
- [TrackReturns.cpp](TrackReturns.cpp)
- [TrackReturns.h](TrackReturns.h)

</details>



This glossary defines the technical terminology, codebase-specific jargon, and internal concepts used within the TinyTracer project. It is intended to help onboarding engineers navigate the relationships between the Intel PIN framework, Windows internal structures, and TinyTracer's monitoring logic.

## PIN Framework Concepts

TinyTracer is built as a **Pintool**, utilizing the Intel PIN dynamic binary instrumentation framework.

| Term | Definition |
| :--- | :--- |
| **Instrumentation** | The process of inserting analysis code into a program at runtime. In TinyTracer, this is primarily handled via `INS_AddInstrumentFunction` in `TinyTracer.cpp`. |
| **Analysis Routine** | Code executed when a specific instrumented instruction or event is reached. For example, `_LogFunctionArgs` [TinyTracer.cpp:157-157]() is an analysis routine. |
| **Callback** | A function registered with PIN to be executed on specific events, such as `IMG_AddInstrumentFunction` for module loads [TinyTracer.cpp:1153-1153](). |
| **IMG / SEC / RTN / INS** | PIN abstractions for Image (DLL/EXE), Section (.text, .data), Routine (Function), and Instruction. |
| **KNOB** | A PIN command-line switch used to configure the tool at runtime (e.g., `KnobIniFile` [TinyTracer.cpp:138-139]()). |
| **TLS (Thread Local Storage)** | Memory unique to each thread. TinyTracer uses `PIN_CreateThreadDataKey` to manage per-thread call stacks [TrackReturns.cpp:59-59](). |

### Instrumentation Data Flow
The following diagram illustrates how PIN events are translated into TinyTracer logic.

**Logic Mapping: PIN Events to Code Entities**
```mermaid
graph TD
    subgraph PIN_Runtime ["PIN Runtime"]
        E1["IMG_AddInstrumentFunction"]
        E2["INS_AddInstrumentFunction"]
        E3["PIN_AddSyscallEntryFunction"]
    end

    subgraph TinyTracer_Handlers ["TinyTracer Handlers"]
        H1["ImageLoad callback"]
        H2["InstrumentInstruction"]
        H3["SyscallCalled"]
    end

    subgraph Logic_Entities ["Logic Entities"]
        L1["ProcessInfo::addModule"]
        L2["_SaveTransitions"]
        L3["AntiDbg::WatchMemoryAccess"]
        L4["TraceLog::logSyscall"]
    end

    E1 -->|calls| H1
    E2 -->|calls| H2
    E3 -->|calls| H3

    H1 -->|updates| L1
    H2 -->|checks| L2
    H2 -->|monitors| L3
    H3 -->|records| L4
```
**Sources:** [TinyTracer.cpp:1153-1160](), [TinyTracer.cpp:645-700](), [AntiDebug.cpp:117-145]().

---

## TinyTracer-Specific Terminology

| Term | Definition |
| :--- | :--- |
| **.tag File** | The primary output format of TinyTracer, consisting of `RVA;traced event` pairs [README.md:21-25](). |
| **RVA (Relative Virtual Address)** | An address relative to the base of the module. TinyTracer converts absolute addresses to RVAs using `addr_to_rva` [ModuleInfo.cpp:78-85]() for portable logs. |
| **Shellcode Following** | The logic that decides whether to track execution when it moves into non-module memory (e.g., heap/stack). Managed by `t_shellc_options` [Settings.h:11-17](). |
| **Disasm Mode** | A high-intensity tracing mode where every instruction in a specific range is logged. Controlled by `g_DisasmTracker` [TinyTracer.cpp:130-130](). |
| **Stop Offset** | A specific RVA where the tracer will force the thread to sleep or pause to allow manual debugger attachment. Defined in `StopOffset` [Settings.h:66-95](). |
| **Evasion Watch** | The framework for detecting and bypassing anti-analysis techniques. Base class is `EvasionWatch` [EvasionWatch.h:93-110](). |

### Return Tracking System
The `RetTracker` namespace manages the correlation between function calls and their eventual returns.

**Code Entity Space: Return Tracking**
```mermaid
graph LR
    subgraph Storage ["Thread Local Storage"]
        C1["CallStack struct"]
        C2["CallInfo struct"]
    end

    subgraph Functions ["TrackReturns.cpp Entities"]
        F1["RetTracker::LogCallDetails"]
        F2["RetTracker::HandleFunctionReturn"]
        F3["RetTracker::CheckAndLogChanges"]
        F4["RetTracker::MakeMemorySnapshot"]
    end

    F1 -->|pushes| C2
    C2 -->|stored in| C1
    F2 -->|pops| C2
    F2 -->|calls| F3
    F3 -->|uses| F4
    F4 -->|reads| MEM["Target Process Memory"]
```
**Sources:** [TrackReturns.cpp:15-31](), [TrackReturns.cpp:148-187](), [TrackReturns.cpp:189-213]().

---

## Windows Internals Terms

TinyTracer interacts deeply with Windows structures, particularly for anti-debugging and anti-VM logic.

| Term | Definition |
| :--- | :--- |
| **PEB (Process Environment Block)** | A user-mode data structure containing process info. TinyTracer monitors access to `BeingDebugged` and `NtGlobalFlag` within the PEB [AntiDebug.cpp:126-139](). |
| **Heaven's Gate** | A transition from 32-bit (WoW64) to 64-bit mode. Detected via `OnCtxChange` callbacks [TinyTracer.cpp:1063-1077](). |
| **KUSER_SHARED_DATA** | A fixed memory region (0x7ffe0000) shared between kernel and user mode. TinyTracer watches `KdDebuggerEnabled` at 0x7ffe02d4 [AntiDebug.cpp:129-132](). |
| **Trap Flag (TF)** | The 8th bit of the EFLAGS register. TinyTracer detects if malware sets this to detect single-stepping [AntiDebug.cpp:191-196](). |
| **WMI Query** | Windows Management Instrumentation queries used by malware to check for VM artifacts (e.g., "NUMBEROFCORES"). Monitored in `AntiVm_WmiQueries` [AntiVm.cpp:70-120](). |

---

## Analysis Concepts

| Term | Definition |
| :--- | :--- |
| **Transition Tracking** | Logging when execution moves from one PE section to another (e.g., `.text` to `.data`), often indicating an Unpacking OEP (Original Entry Point). Handled by `_SaveTransitions` [TinyTracer.cpp:645-700](). |
| **Indirect Call** | A call where the destination is in a register or memory (e.g., `call eax`). TinyTracer can log these via `logIndirectCall` [TraceLog.h:46-46](). |
| **Syscall Hooking** | Intercepting the `syscall` or `int 2Eh` instruction. TinyTracer maps syscall IDs to names using `SyscallsTable` [Settings.h:23-62](). |
| **Param To Str** | A heuristic-based system in `Util.cpp` (referenced in `TrackReturns.cpp` [TrackReturns.cpp:169-169]()) that attempts to identify if a register value is a pointer to a string, a handle, or a raw integer. |

**Sources:**
- [TinyTracer.cpp:1-130]()
- [AntiDebug.cpp:27-45, 117-203]()
- [AntiVm.cpp:24-56, 70-120]()
- [Settings.h:11-145]()
- [TrackReturns.cpp:15-100, 148-213]()
- [ModuleInfo.cpp:78-85]()
- [EvasionWatch.h:9-110]()