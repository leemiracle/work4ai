<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 4 Debugging Tools · fetched 2026-11-16 -->

# Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/callstacks.cc](src/core/callstacks.cc)
- [src/core/callstacks.h](src/core/callstacks.h)
- [src/core/debug.cc](src/core/debug.cc)
- [src/core/debug.h](src/core/debug.h)
- [src/gui/widgets/breakpoints.cc](src/gui/widgets/breakpoints.cc)
- [src/gui/widgets/breakpoints.h](src/gui/widgets/breakpoints.h)
- [src/gui/widgets/callstacks.cc](src/gui/widgets/callstacks.cc)

</details>



PCSX-Redux provides a comprehensive suite of debugging tools designed to assist with analyzing, reverse engineering, and developing PlayStation games. These tools include real-time assembly viewing with breakpoint support, memory searching and manipulation capabilities, structured data visualization, and remote debugging capabilities.

For information about the underlying CPU emulation that these tools analyze, see [CPU Emulation](#2.1). For details about the web server used for remote debugging, see [Remote Debugging](#4.4).

## Debugging System Architecture

The debugging infrastructure in PCSX-Redux is coordinated by the `PCSX::Debug` class [src/core/debug.h:33-33](), which manages breakpoint tracking, execution flow analysis, and integration with the system event bus `PCSX::EventBus` [src/core/debug.cc:45-45](). The system ties together graphical user interface widgets (`src/gui/widgets/`) with core emulation components such as `PCSX::R3000Acpu` [src/core/r3000a.h]() and memory mapping [src/core/psxmem.h]().

Tying GUI Widgets to Core Debugging Entities:
```mermaid
graph TB
    subgraph "GUI Debug Widgets"
        Assembly["AssemblyWidget"]
        MemoryObserver["MemoryObserverWidget"]
        TypedDebugger["TypedDebuggerWidget"]
        Breakpoints["BreakpointsWidget<br/>(src/gui/widgets/breakpoints.cc)"]
        CallStacks["CallStacksWidget<br/>(src/gui/widgets/callstacks.cc)"]
        Log["LogWidget"]
    end
    
    subgraph "Core Debug System"
        DebugCore["PCSX::Debug<br/>(src/core/debug.cc)"]
        Disasm["PCSX::Disasm<br/>(src/core/disr3000a.cc)"]
        BreakpointTree["BreakpointTreeType"]
        SteppingEngine["SteppingEngine"]
    end
    
    subgraph "Emulation Core"
        CPU["PCSX::R3000Acpu"]
        Memory["PCSX::Memory"]
        Registers["psxRegisters"]
    end
    
    subgraph "Remote Interfaces"
        WebServer["PCSX::WebServer"]
        GDBServer["PCSX::GDBServer"]
    end
    
    Assembly --> DebugCore
    MemoryObserver --> Memory
    TypedDebugger --> DebugCore
    Breakpoints --> DebugCore
    CallStacks --> CPU
    
    DebugCore --> CPU
    DebugCore --> Memory
    DebugCore --> BreakpointTree
    DebugCore --> SteppingEngine
    
    Assembly --> Disasm
    Assembly --> Registers
    
    WebServer --> DebugCore
    GDBServer --> DebugCore
```
Sources: [src/core/debug.h:33-153](), [src/gui/widgets/breakpoints.cc:82-160](), [src/gui/widgets/callstacks.cc:47-119]()

## Breakpoint System

PCSX-Redux implements a sophisticated breakpoint system defined in `PCSX::Debug` [src/core/debug.h:33-153]() supporting execution, memory read, and memory write breakpoints with conditional logic [src/core/debug.h:38-41]() and automatic triggering [src/core/debug.cc:151-160](). Breakpoints are stored in an intrusive tree structure (`BreakpointTreeType`) for efficient address lookup [src/core/debug.h:69-69]().

Breakpoint Logic Flow:
```mermaid
graph TB
    subgraph "Breakpoint Types and Storage"
        ExecBP["BreakpointType::Exec"]
        ReadBP["BreakpointType::Read"]
        WriteBP["BreakpointType::Write"]
        TreeNode["PCSX::Debug::Breakpoint<br/>(src/core/debug.h:76)"]
        IntervalTree["BreakpointTreeType<br/>(Intrusive::Tree)"]
        ConditionEngine["BreakpointCondition<br/>(Always/Change/Greater/Less/Equal)"]
    end
    
    subgraph "Execution Flow Hooks"
        ProcessHook["PCSX::Debug::process()<br/>(src/core/debug.cc:116)"]
        CheckBP["PCSX::Debug::checkBP()<br/>(src/core/debug.h:55)"]
        TriggerBP["PCSX::Debug::triggerBP()"]
        InvokerCallback["BreakpointInvoker"]
    end
    
    ExecBP --> TreeNode
    ReadBP --> TreeNode
    WriteBP --> TreeNode
    
    TreeNode --> IntervalTree
    TreeNode --> ConditionEngine
    
    ProcessHook --> CheckBP
    CheckBP --> TriggerBP
    TriggerBP --> InvokerCallback
```
Sources: [src/core/debug.h:38-114](), [src/core/debug.cc:116-160](), [src/gui/widgets/breakpoints.cc:37-51]()

## Assembly Viewer and Debugger

The assembly viewer provides real-time disassembly of MIPS R3000A instructions, symbol resolution, and interactive execution control. It relies on the `PCSX::Disasm` engine and `PCSX::Debug` backends to manage execution state, step through code (`stepIn`, `stepOver`, `stepOut`) [src/core/debug.h:116-125](), and inspect call stacks via `PCSX::CallStacks` [src/core/callstacks.h:33-83]().

For details, see [Assembly Viewer and Debugger](#4.1).

Sources: [src/core/debug.h:116-125](), [src/core/callstacks.h:33-83](), [src/gui/widgets/callstacks.cc:47-119]()

## Memory Observer

The memory observer widget allows searching, viewing, and tracking memory modifications across RAM, BIOS, and scratchpad memory spaces. It integrates with `PCSX::RAMLogger` to record every access type (read, write, execute) for post-run analysis [src/core/debug.cc:162-170](), and features kernel log viewers.

For details, see [Memory Observer](#4.2).

Sources: [src/core/debug.cc:162-170](), [src/core/debug.h:134-138]()

## Typed Debugger

The typed debugger maps structured type metadata (such as C-style structures and function signatures) onto raw emulator memory. This allows developers to inspect heap and global data structures using field names and types rather than raw hexadecimal dumps.

For details, see [Typed Debugger](#4.3).

Sources: [src/core/debug.h:33-153]()

## Remote Debugging

Remote debugging capabilities enable external toolchains, IDEs, and web browsers to connect to a running instance of PCSX-Redux. This includes a GDB server implementation for standard debugging clients, an integrated web server for browser-based monitoring, and GPU command loggers.

For details, see [Remote Debugging](#4.4).

Sources: [src/core/debug.h:33-153]()

---

