<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/TitanEngine · page 3 Debugging System · fetched 2026-11-16 -->

# Debugging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TitanEngine/Global.Debugger.cpp](TitanEngine/Global.Debugger.cpp)
- [TitanEngine/Global.Debugger.h](TitanEngine/Global.Debugger.h)
- [TitanEngine/TitanEngine.Debugger.Control.cpp](TitanEngine/TitanEngine.Debugger.Control.cpp)
- [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp](TitanEngine/TitanEngine.Debugger.DebugLoop.cpp)
- [TitanEngine/TitanEngine.Debugger.cpp](TitanEngine/TitanEngine.Debugger.cpp)

</details>



The Debugging System forms the core functionality of TitanEngine, providing comprehensive debugging capabilities for Windows processes and DLLs. This system handles process attachment, debug event processing, breakpoint management, and debugger state control. It implements both traditional Win32 debugging APIs and native NT debugging interfaces for maximum compatibility and control.

For information about breakpoint implementation details, see [Breakpoint Management](#3.3). For process control and manipulation features, see [Process Manipulation](#4).

## Core Architecture

The debugging system is built around a central event loop that processes Windows debug events, with supporting subsystems for state management and control operations.

### Debug System Overview

```mermaid
graph TB
    subgraph "Public API Layer"
        InitDebug["InitDebug()<br/>InitDebugW()"]
        AttachDebugger["AttachDebugger()"]
        StepControls["StepInto()<br/>StepOver()<br/>StepOut()"]
    end
    
    subgraph "Core Debug Loop"
        DebugLoop["DebugLoop()<br/>Main Event Processing"]
        EventDispatch["Debug Event Dispatcher"]
        EventHandlers["Event Handlers<br/>CREATE_PROCESS<br/>EXCEPTION<br/>LOAD_DLL"]
    end
    
    subgraph "State Management"
        DBGEvent["DBGEvent<br/>Current Debug Event"]
        ProcessInfo["dbgProcessInformation<br/>Process State"]
        CustomHandlers["DBGCustomHandler<br/>User Callbacks"]
    end
    
    subgraph "Process Control"
        ProcessInit["Process Initialization<br/>CREATE_PROCESS handling"]
        ThreadMgmt["Thread Management<br/>hListThread"]
        LibraryMgmt["Library Tracking<br/>hListLibrary"]
    end
    
    InitDebug --> DebugLoop
    AttachDebugger --> DebugLoop
    DebugLoop --> EventDispatch
    EventDispatch --> EventHandlers
    EventHandlers --> ProcessInit
    EventHandlers --> ThreadMgmt
    EventHandlers --> LibraryMgmt
    StepControls --> ProcessInfo
    EventHandlers --> DBGEvent
    ProcessInfo --> DBGEvent
    CustomHandlers --> EventHandlers
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:43-103](), [TitanEngine/TitanEngine.Debugger.cpp:12-44](), [TitanEngine/Global.Debugger.h:1-53]()

### Debug Event Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "TitanEngine API"
    participant Loop as "DebugLoop()"
    participant WinAPI as "Windows Debug API"
    participant Target as "Target Process"
    
    Client->>API: InitDebug() or AttachDebugger()
    API->>WinAPI: CreateProcess() or DebugActiveProcess()
    API->>Loop: Start DebugLoop()
    
    rect rgb(240,240,240)
        note over Loop: Main Debug Event Loop
        loop Event Processing
            Loop->>WinAPI: WaitForDebugEvent()
            WinAPI->>Loop: Debug Event
            Loop->>Loop: Switch on dwDebugEventCode
            alt CREATE_PROCESS
                Loop->>Loop: Initialize Process State
                Loop->>Loop: Update hListProcess
            else EXCEPTION
                Loop->>Loop: Handle Breakpoints
                Loop->>Loop: Process Hardware/Software BP
            else LOAD_DLL
                Loop->>Loop: Update hListLibrary
                Loop->>Loop: Check Library Breakpoints
            end
            Loop->>Client: Execute Callback if set
            Loop->>WinAPI: ContinueDebugEvent()
        end
    end
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:103-128](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:165-485]()

## Process Initialization and Management

The debugging system supports multiple initialization modes, each tailored for different debugging scenarios.

### Initialization Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `InitDebug()` | Standard process debugging | Creates process with `DEBUG_PROCESS` flag |
| `InitNativeDebug()` | Native NT debugging | Uses `NtCreateUserProcess` and debug objects |
| `InitDLLDebug()` | DLL debugging | Injects DLL via loader process |
| `AttachDebugger()` | Attach to running process | Uses `DebugActiveProcess` |

The `InitDebugW()` function demonstrates the standard initialization flow:

```mermaid
flowchart TD
    Start["InitDebugW()"] --> CheckDLL{"DebugDebuggingDLL?"}
    CheckDLL -->|Yes| DLLFlags["Add CREATE_SUSPENDED<br/>CREATE_NO_WINDOW"]
    CheckDLL -->|No| CheckConsole{"engineRemoveConsoleForDebugee?"}
    CheckConsole -->|Yes| NoConsole["Add CREATE_NO_WINDOW"]
    CheckConsole -->|No| CheckASLR{"engineDisableAslr?"}
    CheckASLR -->|Yes| ASLRFlags["CREATE_SUSPENDED only"]
    
    DLLFlags --> CreateProcess["CreateProcessW()"]
    NoConsole --> CreateProcess
    ASLRFlags --> CreateProcess
    
    CreateProcess --> Success{"Success?"}
    Success -->|Yes| CheckASLRProc{"engineDisableAslr?"}
    Success -->|No| Return["Return NULL"]
    
    CheckASLRProc -->|Yes| Hollow["HollowProcessWithoutASLR()"]
    CheckASLRProc -->|No| SetVars["Set DebugAttachedToProcess = false"]
    
    Hollow --> HollowOK{"Success?"}
    HollowOK -->|Yes| DebugAttach["DebugActiveProcess_()"]
    HollowOK -->|No| Terminate["TerminateProcess()<br/>Retry up to 10 times"]
    
    DebugAttach --> Resume["ResumeThread()"]
    SetVars --> ReturnPI["Return &dbgProcessInformation"]
    Resume --> ReturnPI
```

Sources: [TitanEngine/TitanEngine.Debugger.cpp:241-316](), [TitanEngine/TitanEngine.Debugger.cpp:155-239]()

### Native Debug Implementation

The `InitNativeDebugW()` function provides advanced debugging capabilities using NT native APIs:

- Creates debug port using `NtCreateDebugObject()`
- Uses `NtCreateUserProcess()` for process creation
- Stores debug port in TEB: `NtCurrentTeb()->DbgSsReserved[1] = DebugPort`
- Sets process flags: `PROCESS_CREATE_FLAGS_NO_DEBUG_INHERIT`

Sources: [TitanEngine/TitanEngine.Debugger.cpp:352-586]()

## Debug Event Processing

The core of the debugging system is the `DebugLoop()` function, which processes all debug events in a continuous loop until the target process terminates.

### Event Processing Architecture

```mermaid
graph TB
    subgraph "Event Loop Core"
        WaitEvent["WaitForDebugEvent(&DBGEvent, 100)"]
        Timeout{"Timeout?"}
        ProcessDetached{"engineProcessIsNowDetached?"}
        ProcessAlive{"Process still alive?"}
    end
    
    subgraph "Event Dispatching"
        CustomHandler["DBGCustomHandler->chDebugEvent"]
        EventSwitch["Switch(DBGEvent.dwDebugEventCode)"]
        CreateProcess["CREATE_PROCESS_DEBUG_EVENT"]
        Exception["EXCEPTION_DEBUG_EVENT"]
        LoadDLL["LOAD_DLL_DEBUG_EVENT"]
        ExitProcess["EXIT_PROCESS_DEBUG_EVENT"]
    end
    
    subgraph "Event Continuation"
        ContinueEvent["ContinueDebugEvent(DBGCode)"]
        DBGCode["DBGCode<br/>(DBG_CONTINUE or<br/>DBG_EXCEPTION_NOT_HANDLED)"]
    end
    
    WaitEvent --> Timeout
    Timeout -->|Yes| ProcessDetached
    Timeout -->|No| CustomHandler
    ProcessDetached -->|Yes| ExitLoop["Break from loop"]
    ProcessDetached -->|No| ProcessAlive
    ProcessAlive -->|Dead| CreateFakeExitEvent["Create EXIT_PROCESS event"]
    ProcessAlive -->|Alive| WaitEvent
    
    CustomHandler --> EventSwitch
    EventSwitch --> CreateProcess
    EventSwitch --> Exception
    EventSwitch --> LoadDLL
    EventSwitch --> ExitProcess
    
    CreateProcess --> ContinueEvent
    Exception --> ContinueEvent
    LoadDLL --> ContinueEvent
    ExitProcess --> ContinueEvent
    
    ContinueEvent --> DBGCode
    DBGCode --> WaitEvent
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:103-128](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:158-162]()

### Synchronized Stepping Support

The debug loop includes advanced support for synchronized stepping on Windows 10+ using `DBG_REPLY_LATER`:

```mermaid
flowchart TD
    EventReceived["Debug Event Received"] --> CheckSupport{"IsDbgReplyLaterSupported?"}
    CheckSupport -->|No| ProcessNormally["Process Event Normally"]
    CheckSupport -->|Yes| CheckException{"EXCEPTION_DEBUG_EVENT?"}
    
    CheckException -->|Yes| CheckThread{"ThreadBeingProcessed != 0<br/>AND dwThreadId != ThreadBeingProcessed?"}
    CheckException -->|No| CheckExit{"EXIT_THREAD_DEBUG_EVENT?"}
    
    CheckThread -->|Yes| ReplyLater["DBGCode = DBG_REPLY_LATER<br/>Suspend other threads"]
    CheckThread -->|No| ProcessNormally
    
    CheckExit -->|Yes| CheckExitThread{"dwThreadId == ThreadBeingProcessed?"}
    CheckExit -->|No| ProcessNormally
    
    CheckExitThread -->|Yes| ResumeThreads["Resume all suspended threads<br/>Clear ThreadBeingProcessed"]
    CheckExitThread -->|No| ProcessNormally
    
    ReplyLater --> ContinueEvent["goto continue_dbg_event"]
    ResumeThreads --> ProcessNormally
    ProcessNormally --> ContinueEvent
```

Sources: [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:81-87](), [TitanEngine/TitanEngine.Debugger.DebugLoop.cpp:130-155]()

## State Management and Control

The debugging system maintains comprehensive state through global variables and provides control functions for stepping and execution management.

### Global State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `dbgProcessInformation` | `PROCESS_INFORMATION` | Current process being debugged |
| `DBGEvent` | `DEBUG_EVENT` | Current debug event being processed |
| `DBGCode` | `DWORD` | Continue status for debug events |
| `hListProcess` | `std::vector<PROCESS_ITEM_DATA>` | List of all processes |
| `hListThread` | `std::vector<THREAD_ITEM_DATA>` | List of all threads |
| `hListLibrary` | `std::vector<LIBRARY_ITEM_DATAW>` | List of loaded libraries |
| `DebugRegister[4]` | `HARDWARE_DATA` | Hardware breakpoint state |

Sources: [TitanEngine/Global.Debugger.cpp:7-44](), [TitanEngine/Global.Debugger.h:7-44]()

### Step Control Functions

```mermaid
graph LR
    subgraph "Step Control API"
        StepInto["StepInto()"]
        StepOver["StepOver()"]
        StepOut["StepOut()"]
        SingleStep["SingleStep()"]
    end
    
    subgraph "Implementation Details"
        TrapFlag["Set TRAP_FLAG in EFLAGS"]
        Breakpoint["Set temporary breakpoint"]
        Disassemble["StaticDisassembleEx()"]
        StepOutCallback["StepOutStepCallBack()"]
    end
    
    subgraph "Special Cases"
        PUSHF["PUSHF instruction<br/>Use StepOver instead"]
        CALL["CALL instruction<br/>Set BP after instruction"]
        PopSS["POP SS / MOV SS<br/>Set BP to avoid trick"]
        RET["RET instruction<br/>Continue stepping"]
    end
    
    StepInto --> Disassemble
    StepOver --> Disassemble
    StepOut --> StepOutCallback
    SingleStep --> StepInto
    
    Disassemble --> PUSHF
    Disassemble --> CALL
    Disassemble --> PopSS
    Disassemble --> RET
    
    PUSHF --> StepOver
    CALL --> Breakpoint
    PopSS --> Breakpoint
    RET --> StepOutCallback
    
    TrapFlag --> StepInto
    Breakpoint --> StepOver
```

Sources: [TitanEngine/TitanEngine.Debugger.Control.cpp:38-97](), [TitanEngine/Global.Debugger.cpp:104-120]()

The step control system handles special cases like `PUSHF` instructions and `POP SS`/`MOV SS` sequences to prevent common anti-debugging tricks and ensure reliable stepping behavior.

Sources: [TitanEngine/TitanEngine.Debugger.Control.cpp:47-53](), [TitanEngine/Global.Debugger.cpp:104-120]()

---

