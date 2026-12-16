<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 2 Debugger Engine (DBG) · fetched 2026-11-16 -->

# Debugger Engine (DBG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/_dbgfunctions.cpp](src/dbg/_dbgfunctions.cpp)
- [src/dbg/_dbgfunctions.h](src/dbg/_dbgfunctions.h)
- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/stackinfo.cpp](src/dbg/stackinfo.cpp)
- [src/dbg/stackinfo.h](src/dbg/stackinfo.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)

</details>



The **Debugger Engine (DBG)** layer, located in `src/dbg`, serves as the core logic provider for x64dbg [src/dbg/debugger.cpp:1-5](). It sits between the low-level debug events provided by the operating system (via TitanEngine) [src/dbg/debugger.h:5]() and the high-level representation required by the GUI. The DBG layer manages the debug loop [src/dbg/debugger.cpp:114](), maintains the state of the debugged process (debuggee) [src/dbg/debugger.cpp:43-114](), handles symbol resolution [src/dbg/_exports.cpp:199](), and implements the command execution system [src/dbg/x64dbg.cpp:105]().

### Architecture Overview

The DBG engine is organized into several specialized subsystems that interact to provide a cohesive debugging experience. It utilizes **TitanEngine** for hardware abstraction and low-level debugging primitives [src/dbg/debugger.h:5]().

#### Core Subsystems and Code Entities
| Subsystem | Key File(s) | Primary Role |
| :--- | :--- | :--- |
| **Execution Control** | [src/dbg/debugger.cpp:43-114]() | Manages `hDebugLoopThread`, `bIsDebugging`, and process lifecycle. |
| **Command System** | [src/dbg/x64dbg.cpp:105-178]() | Registers and dispatches debugger commands via `dbgcmdnew`. |
| **Memory Management** | [src/dbg/_exports.cpp:46-88]() | Tracks memory pages, protection, and provides `_dbg_memread`/`write`. |
| **Breakpoint System** | [src/dbg/_dbgfunctions.h:143-191]() | Manages breakpoint maps and `BREAKPOINT` data structures. |
| **Thread Management** | [src/dbg/debugger.h:161-185](), [src/dbg/debugger.cpp:203-222]() | Maintains thread state and handles background update threads. |
| **Exported API** | [src/dbg/_exports.cpp:1-40]() | Provides a C-style interface for Bridge and Plugins via `DLL_EXPORT`. |

Sources: [src/dbg/debugger.cpp:43-114](), [src/dbg/debugger.h:5](), [src/dbg/debugger.h:161-185](), [src/dbg/x64dbg.cpp:105-178](), [src/dbg/_exports.cpp:1-40](), [src/dbg/_dbgfunctions.h:143-191]()

#### System Component Mapping
The following diagram illustrates how high-level debugger concepts map to specific code entities within the `src/dbg` directory, bridging natural language concepts to code identifiers.

**Title: DBG Component Mapping**
```mermaid
graph TD
    subgraph "Execution Control Logic"
        hDebugLoopThread["src/dbg/debugger.cpp:hDebugLoopThread"] -- "Manages" --> TitanEngine_API["TitanEngine/TitanEngine.h"]
        hDebugLoopThread -- "Dispatches" --> Debug_Callbacks["src/dbg/debugger.h:cbStep"]
        Debug_Callbacks -- "Includes" --> cbUserBreakpoint["src/dbg/debugger.h:cbUserBreakpoint"]
    end

    subgraph "Data State Entities"
        memoryPages["src/dbg/_exports.cpp:memoryPages"] -- "Tracks" --> VirtualQueryEx["VirtualQueryEx"]
        breakpoints["src/dbg/breakpoint.cpp:breakpoints"] -- "Stores" --> BREAKPOINT_struct["src/dbg/breakpoint.h:BREAKPOINT"]
        g_pi["src/dbg/debugger.cpp:g_pi"] -- "Holds" --> fdProcessInfo["src/dbg/debugger.cpp:fdProcessInfo"]
    end

    subgraph "Command Dispatch"
        hCommandLoopThread["src/dbg/x64dbg.cpp:hCommandLoopThread"] -- "Executes" --> CommandRegistry["Command Registry"]
        CommandRegistry -- "Populated By" --> dbgcmdnew["src/dbg/debugger.h:dbgcmdnew"]
        _exports_cpp["src/dbg/_exports.cpp"] -- "Exposes" --> Bridge_DLL["Bridge DLL"]
    end

    hDebugLoopThread -.-> g_pi
    Debug_Callbacks -.-> hCommandLoopThread
    hCommandLoopThread -.-> memoryPages
```
Sources: [src/dbg/debugger.cpp:43-114](), [src/dbg/debugger.h:132-147](), [src/dbg/debugger.h:161-185](), [src/dbg/breakpoint.cpp:17](), [src/dbg/_exports.cpp:64]()

---

### Subsystems

#### 2.1 Debug Loop and Execution Control
The heart of the engine is the debug loop, running in `hDebugLoopThread` [src/dbg/debugger.cpp:114](). It utilizes **TitanEngine** to abstract low-level Windows Debugging API events. The engine handles various execution states (running, paused, stepping) and manages the transition between them via the `unlock(WAITID_RUN)` mechanism [src/dbg/commands/cmd-debug-control.cpp:60](). Process initialization is handled via `cbDebugInit` which prepares the `INIT_STRUCT` [src/dbg/commands/cmd-debug-control.cpp:67-179](). Tracing logic is supported through conditional steps like `cbTraceIntoConditionalStep` [src/dbg/commands/cmd-tracing.cpp:80]().

For details, see [Debug Loop and Execution Control](#2.1).
Sources: [src/dbg/debugger.cpp:114](), [src/dbg/commands/cmd-debug-control.cpp:60](), [src/dbg/commands/cmd-debug-control.cpp:67-179](), [src/dbg/commands/cmd-tracing.cpp:80]()

#### 2.2 Breakpoint System
The engine supports multiple breakpoint types: Software (`BPNORMAL`), Hardware (`BPHARDWARE`), Memory (`BPMEMORY`), DLL (`BPDLL`), and Exception (`BPEXCEPTION`) [src/dbg/breakpoint.h:17-24](). It manages breakpoint persistence and implements conditional logic evaluated in callbacks like `cbUserBreakpoint` [src/dbg/debugger.h:137](). The engine uses `BREAKPOINT` structures to store properties like `breakCondition`, `logText`, and `hitcount` [src/dbg/breakpoint.h:26-47](). The `BP_REF` structure [src/dbg/_dbgfunctions.h:170-191]() provides a reference to a breakpoint for manipulation via the `DbgFunctions` API.

For details, see [Breakpoint System](#2.2).
Sources: [src/dbg/debugger.h:137](), [src/dbg/breakpoint.h:17-47](), [src/dbg/_dbgfunctions.h:170-191]()

#### 2.3 Memory, Modules, and Symbols
Process memory is tracked via `memoryPages` [src/dbg/_exports.cpp:64](). This is updated asynchronously in the `memMapThread` function to reflect the debuggee's address space [src/dbg/debugger.cpp:203-222](). The engine provides safe wrappers for reading and writing memory, such as `_dbg_memread` and `_dbg_memwrite` [src/dbg/_exports.cpp:52-60](), which handle page protections. It also manages module information and symbol resolution via `SymbolFromAddressExact` [src/dbg/_exports.cpp:201]().

For details, see [Memory, Modules, and Symbols](#2.3).
Sources: [src/dbg/debugger.cpp:203-222](), [src/dbg/_exports.cpp:52-60](), [src/dbg/_exports.cpp:64](), [src/dbg/_exports.cpp:201]()

#### 2.4 Threads, Handles, and OS Interaction
The engine maintains process information in `fdProcessInfo` [src/dbg/debugger.cpp:91]() and manages threads via handles such as `hActiveThread` [src/dbg/debugger.cpp:92](). It updates thread wait reasons during the background polling loop [src/dbg/debugger.cpp:216](). OS interaction is supported through helpers like `GetFileNameFromHandle` [src/dbg/_global.cpp:215-219]() and handling of `THREADNAME_INFO` for debugger-aware naming [src/dbg/debugger.h:63-70](). Stack and SEH chain inspection are managed in `stackinfo.cpp` [src/dbg/stackinfo.cpp:24-45]() using `DBGSEHCHAIN` [src/dbg/_dbgfunctions.h:37-42]() and `DBGCALLSTACK` [src/dbg/_dbgfunctions.h:28-30]() structures.

For details, see [Threads, Handles, and OS Interaction](#2.4).
Sources: [src/dbg/debugger.cpp:91-92](), [src/dbg/debugger.cpp:216](), [src/dbg/debugger.h:63-70](), [src/dbg/_global.cpp:215-219](), [src/dbg/stackinfo.cpp:24-45](), [src/dbg/_dbgfunctions.h:28-30](), [src/dbg/_dbgfunctions.h:37-42]()

#### 2.5 Expression Engine and Value System
The expression engine allows users to evaluate C-like expressions. It resolves register names, memory addresses, and symbols into `duint` values using `valfromstring` [src/dbg/_exports.cpp:90-93](). It also supports internal variables and expression functions registered via `expressionfunctions.h` [src/dbg/x64dbg.cpp:29](). String formatting utilities provide infrastructure for `{?:expr}` syntax [src/dbg/debugger.cpp:24]().

For details, see [Expression Engine and Value System](#2.5).
Sources: [src/dbg/debugger.cpp:24](), [src/dbg/_exports.cpp:90-93](), [src/dbg/x64dbg.cpp:29]()

#### 2.6 Command System and Scripting
Commands are registered using `dbgcmdnew` [src/dbg/x64dbg.cpp:110-178]() and processed by a dedicated command loop thread `hCommandLoopThread` [src/dbg/x64dbg.cpp:38](). This system supports interactive user commands and automated scripts via the `simplescript` engine [src/dbg/x64dbg.cpp:12](). Commands are implemented as `CBCOMMAND` callbacks [src/dbg/debugger.h:101]().

For details, see [Command System and Scripting](#2.6).
Sources: [src/dbg/debugger.h:101](), [src/dbg/x64dbg.cpp:12](), [src/dbg/x64dbg.cpp:38](), [src/dbg/x64dbg.cpp:110-178]()

#### 2.7 Static Analysis Engine
The engine includes a static analysis component that performs passes over the code to identify functions, basic blocks, and control flow. It populates `TraceRecord` structures to track execution coverage [src/dbg/debugger.cpp:25]() and provides analysis helpers like `recursiveanalysis.h` [src/dbg/_exports.cpp:36](). The engine also uses `disasmfast` for quick instruction inspection [src/dbg/_exports.cpp:192](). `TRACERECORDBYTETYPE` [src/dbg/_dbgfunctions.h:60-77]() and `TRACERECORDTYPE` [src/dbg/_dbgfunctions.h:79-84]() define the types of trace records.

For details, see [Static Analysis Engine](#2.7).
Sources: [src/dbg/debugger.cpp:25](), [src/dbg/_exports.cpp:36](), [src/dbg/_exports.cpp:192](), [src/dbg/_dbgfunctions.h:60-77](), [src/dbg/_dbgfunctions.h:79-84]()

#### 2.8 Type System and Data Structures
x64dbg features a C-compatible type system that can parse headers and apply structures to memory. This allows the user to view raw bytes as structured data through the `typevisitor` module [src/dbg/_exports.cpp:39](). It integrates with the engine via `types.h` [src/dbg/_dbgfunctions.cpp:34]() and associated command interfaces [src/dbg/x64dbg.cpp:100]().

For details, see [Type System and Data Structures](#2.8).
Sources: [src/dbg/_dbgfunctions.cpp:34](), [src/dbg/_exports.cpp:39](), [src/dbg/x64dbg.cpp:100]()

---

### Data Flow and Inter-Connectivity

The engine uses a series of callback functions (prefixed with `cb`) to respond to debug events from TitanEngine or the OS. The GUI communicates with these subsystems via the Bridge layer.

**Title: Debug Event Data Flow**
```mermaid
sequenceDiagram
    participant TitanEngine as "TitanEngine/TitanEngine.h"
    participant DebugLoop_cpp as "src/dbg/debugger.cpp"
    participant BreakpointSubsystem as "src/dbg/breakpoint.cpp"
    participant Bridge_cpp as "src/bridge/bridge.cpp"
    participant GUI_Views as "src/gui"

    TitanEngine->>DebugLoop_cpp: EXCEPTION_DEBUG_EVENT
    DebugLoop_cpp->>DebugLoop_cpp: UpdateContext(hActiveThread)
    DebugLoop_cpp->>DebugLoop_cpp: cbUserBreakpoint()
    DebugLoop_cpp->>BreakpointSubsystem: BpGet(valfromstring)
    alt "Should Pause"
        DebugLoop_cpp->>Bridge_cpp: GuiSetDebugStateAsync(paused)
        Bridge_cpp->>GUI_Views: throttleUpdateSlot(GUI_UPDATE_*)
        DebugLoop_cpp->>DebugLoop_cpp: unlock(WAITID_PAUSE)
    else "Should Resume"
        DebugLoop_cpp->>DebugLoop_cpp: unlock(WAITID_RUN)
    end
```
Sources: [src/dbg/debugger.h:132-147](), [src/dbg/commands/cmd-debug-control.cpp:59-60](), [src/dbg/breakpoint.cpp:17]()

### Global State and Synchronization
The DBG engine relies on global variables for state tracking, such as `bIsDebugging` [src/dbg/debugger.cpp:116]() and `fdProcessInfo` [src/dbg/debugger.cpp:91](). Access to shared resources like the memory map or breakpoint list is protected by specialized locks [src/dbg/_exports.cpp:64](). Memory allocation within the engine is managed via `emalloc` and `efree` for tracking and safety [src/dbg/_global.cpp:37-122]().

Sources: [src/dbg/debugger.cpp:91](), [src/dbg/debugger.cpp:116](), [src/dbg/_exports.cpp:64](), [src/dbg/_global.cpp:37-122]()

---

