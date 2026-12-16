<!-- source: DeepWiki mcp.deepwiki.com · repo illera88/Ponce · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/context.cpp](src/context.cpp)
- [src/globals.cpp](src/globals.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/snapshot.cpp](src/snapshot.cpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)
- [src/utils.hpp](src/utils.hpp)

</details>



This document provides a comprehensive overview of Ponce's internal architecture, focusing on how the plugin integrates with IDA Pro and the Triton symbolic execution framework. It covers the plugin lifecycle, core components, and the flow of data through the system during analysis.

For information about specific analysis engines and their capabilities, see [Analysis Engines](#4). For details on user interface components and interactions, see [User Interface](#5).

## Plugin Integration Model

Ponce follows the standard IDA Pro plugin architecture pattern, implementing the three main lifecycle functions and integrating with IDA's event system through callbacks.

### Plugin Lifecycle Architecture

```mermaid
graph TD
    IDAStart["IDA Pro Startup"]
    PluginInit["init()"]
    PluginRun["run()"]
    DebugSession["Debug Session"]
    PluginTerm["term()"]
    IDAExit["IDA Pro Exit"]
    
    IDAStart --> PluginInit
    PluginInit --> PluginRun
    PluginRun --> DebugSession
    DebugSession --> PluginTerm
    PluginTerm --> IDAExit
    
    subgraph "Initialization Phase"
        ArchCheck["Architecture Check"]
        HexRaysDetect["Hex-Rays Detection"]
        ConfigLoad["Configuration Loading"]
    end
    
    subgraph "Runtime Phase"
        ActionReg["Action Registration"]
        CallbackHook["Callback Hooking"]
        TritonSetup["Triton Setup"]
        UISetup["UI Menu Setup"]
    end
    
    subgraph "Cleanup Phase"
        SnapshotClean["Snapshot Cleanup"]
        CommentClean["Comment Cleanup"]
        CallbackUnhook["Callback Unhooking"]
        ActionUnreg["Action Unregistration"]
    end
    
    PluginInit --> ArchCheck
    PluginInit --> HexRaysDetect
    PluginRun --> ConfigLoad
    PluginRun --> ActionReg
    PluginRun --> CallbackHook
    PluginRun --> TritonSetup
    PluginRun --> UISetup
    PluginTerm --> SnapshotClean
    PluginTerm --> CommentClean
    PluginTerm --> CallbackUnhook
    PluginTerm --> ActionUnreg
```

**Sources:** [src/main.cpp:130-170](), [src/main.cpp:47-127](), [src/main.cpp:173-198]()

The plugin implements the standard IDA plugin interface through three core functions:

- **`init()`** - Performs version checking, detects Hex-Rays availability, and initializes the plugin
- **`run()`** - Registers actions, hooks callbacks, sets up Triton architecture, and initializes the UI
- **`term()`** - Cleans up snapshots, comments, unhooks callbacks, and unregisters actions

## Core Component Architecture

The plugin consists of several interconnected subsystems that work together to provide symbolic execution and taint analysis capabilities.

### Component Interaction Flow

```mermaid
graph TB
    subgraph "IDA Pro Integration Layer"
        IDACbk["IDA Callbacks<br/>tracer_callback()"]
        IDACtx["IDA Context<br/>needConcreteMemoryValue_cb()<br/>needConcreteRegisterValue_cb()"]
        IDADbg["IDA Debugger<br/>get_reg_val()<br/>get_bytes()"]
    end
    
    subgraph "Ponce Core Engine"
        TritonizeFunc["tritonize()<br/>Main Analysis Function"]
        TritonCtx["tritonCtx<br/>Global Triton Context"]
        RuntimeStatus["ponce_runtime_status<br/>Global Runtime State"]
    end
    
    subgraph "Analysis Engines"
        SymEngine["Symbolic Engine<br/>tritonCtx.symbolizeMemory()<br/>tritonCtx.symbolizeRegister()"]
        TaintEngine["Taint Engine<br/>tritonCtx.taintMemory()<br/>tritonCtx.taintRegister()"]
        SnapshotEng["Snapshot Engine<br/>snapshot.takeSnapshot()<br/>snapshot.restoreSnapshot()"]
    end
    
    subgraph "SMT Solving"
        Solver["solve_formula()<br/>tritonCtx.getModel()"]
        ConstraintMgr["Path Constraints<br/>tritonCtx.getPathConstraints()"]
    end
    
    subgraph "User Interface"
        Actions["Action Handlers<br/>ah_taint_symbolize_*"]
        Menus["Context Menus<br/>ui_callback()"]
        Tables["Symbolic Variable Table<br/>ponce_table_chooser"]
    end
    
    IDACbk --> TritonizeFunc
    IDACtx --> TritonCtx
    IDADbg --> IDACtx
    TritonizeFunc --> TritonCtx
    TritonizeFunc --> RuntimeStatus
    TritonCtx --> SymEngine
    TritonCtx --> TaintEngine
    TritonizeFunc --> SnapshotEng
    TritonCtx --> ConstraintMgr
    ConstraintMgr --> Solver
    Actions --> SymEngine
    Actions --> TaintEngine
    Actions --> Solver
    Menus --> Actions
    Actions --> Tables
```

**Sources:** [src/callbacks.cpp:35-205](), [src/triton_logic.cpp:17-154](), [src/context.cpp:58-139](), [src/solver.cpp:8-139]()

## Triton Framework Integration

Ponce integrates deeply with the Triton symbolic execution framework, maintaining synchronized state between IDA's debugger and Triton's analysis engines.

### Triton Context Management

```mermaid
graph LR
    subgraph "IDA Debugger State"
        IDARegs["IDA Registers<br/>get_reg_val()"]
        IDAMem["IDA Memory<br/>get_bytes()"]
        IDAInst["IDA Instructions<br/>decode_insn()"]
    end
    
    subgraph "Synchronization Layer"
        RegCallback["needConcreteRegisterValue_cb()"]
        MemCallback["needConcreteMemoryValue_cb()"]
        InstProcessor["tritonize()"]
    end
    
    subgraph "Triton Context State"
        TritonRegs["Triton Registers<br/>setConcreteRegisterValue()"]
        TritonMem["Triton Memory<br/>setConcreteMemoryValue()"]
        TritonInst["Triton Instructions<br/>processing()"]
    end
    
    subgraph "Analysis Engines"
        SymbolicEng["Symbolic Engine<br/>symbolizeMemory()<br/>symbolizeRegister()"]
        TaintEng["Taint Engine<br/>taintMemory()<br/>taintRegister()"]
        PathConstraints["Path Constraints<br/>getPathConstraints()"]
    end
    
    IDARegs --> RegCallback
    IDAMem --> MemCallback
    IDAInst --> InstProcessor
    
    RegCallback --> TritonRegs
    MemCallback --> TritonMem
    InstProcessor --> TritonInst
    
    TritonRegs --> SymbolicEng
    TritonMem --> SymbolicEng
    TritonInst --> SymbolicEng
    
    TritonRegs --> TaintEng
    TritonMem --> TaintEng
    TritonInst --> TaintEng
    
    SymbolicEng --> PathConstraints
    TaintEng --> PathConstraints
```

**Sources:** [src/context.cpp:30-55](), [src/context.cpp:58-89](), [src/context.cpp:114-139](), [src/triton_logic.cpp:63-78]()

The integration maintains bidirectional synchronization through callback functions that are invoked whenever Triton needs concrete values from the debugger state.

### Architecture Detection and Setup

The plugin automatically detects the target architecture and configures Triton accordingly:

```mermaid
graph TD
    ArchDetect["ponce_set_triton_architecture()"]
    
    X86Check{"ph.id == PLFM_386"}
    ARMCheck{"ph.id == PLFM_ARM"}
    
    X86_64{"ph.use64()"}
    X86_32{"ph.use32()"}
    ARM64{"ph.use64()"}
    ARM32{"ph.use32()"}
    
    SetX8664["tritonCtx.setArchitecture(<br/>ARCH_X86_64)"]
    SetX86["tritonCtx.setArchitecture(<br/>ARCH_X86)"]
    SetAArch64["tritonCtx.setArchitecture(<br/>ARCH_AARCH64)"]
    SetArm32["tritonCtx.setArchitecture(<br/>ARCH_ARM32)"]
    
    Error["Architecture Error"]
    
    ArchDetect --> X86Check
    ArchDetect --> ARMCheck
    
    X86Check -->|Yes| X86_64
    X86Check -->|No| ARMCheck
    
    ARMCheck -->|Yes| ARM64
    ARMCheck -->|No| Error
    
    X86_64 -->|Yes| SetX8664
    X86_64 -->|No| X86_32
    X86_32 -->|Yes| SetX86
    X86_32 -->|No| Error
    
    ARM64 -->|Yes| SetAArch64
    ARM64 -->|No| ARM32
    ARM32 -->|Yes| SetArm32
    ARM32 -->|No| Error
```

**Sources:** [src/triton_logic.cpp:156-182]()

## Event-Driven Analysis Flow

Ponce operates through an event-driven model, responding to IDA debugger events and user actions to perform analysis.

### Debugger Event Processing

```mermaid
sequenceDiagram
    participant IDA as "IDA Debugger"
    participant Callback as "tracer_callback()"
    participant Tritonize as "tritonize()"
    participant Triton as "Triton Context"
    participant Engines as "Analysis Engines"
    
    IDA->>Callback: dbg_trace event
    Callback->>Callback: Check analyzed_thread
    Callback->>Callback: Check runtimeTrigger state
    Callback->>Callback: Check blacklist
    Callback->>Tritonize: tritonize(pc, tid)
    
    Tritonize->>IDA: decode_insn()
    Tritonize->>IDA: get_bytes()
    Tritonize->>Triton: setOpcode()
    Tritonize->>Triton: setAddress()
    Tritonize->>Triton: processing()
    
    Triton->>Engines: Symbolic/Taint Analysis
    Engines->>Tritonize: Analysis Results
    
    Tritonize->>IDA: Add Comments
    Tritonize->>IDA: Set Colors
    Tritonize->>Callback: Return Status
    
    Callback->>IDA: Continue Execution
```

**Sources:** [src/callbacks.cpp:55-134](), [src/triton_logic.cpp:17-154]()

The core analysis loop processes each instruction through the `tritonize()` function, which:

1. Decodes the instruction using IDA's APIs
2. Extracts opcode bytes and sets up Triton instruction object
3. Processes the instruction through Triton's analysis engines
4. Tracks memory modifications for snapshot system
5. Adds comments and colors to the IDA interface
6. Handles symbolic branches and conditions

## Global State Management

Ponce maintains several global state objects that coordinate the various subsystems:

### Core State Objects

| Object | Type | Purpose |
|--------|------|---------|
| `tritonCtx` | `triton::Context` | Main Triton symbolic execution context |
| `ponce_runtime_status` | `runtime_status_t` | Plugin runtime state and statistics |
| `cmdOptions` | `cmdOptionStruct` | User configuration options |
| `snapshot` | `Snapshot` | Execution snapshot management |
| `ponce_comments` | `std::map<ea_t, instruction_info>` | IDA comment and color tracking |

**Sources:** [src/globals.hpp:82-96](), [src/globals.cpp:25-38](), [src/runtime_status.hpp:22-45]()

The `runtime_status_t` structure tracks execution state including:
- Instruction counters (`total_number_traced_ins`, `total_number_symbolic_ins`)
- Current analysis thread (`analyzed_thread`)
- Runtime trigger state (`runtimeTrigger`)
- Last processed instruction (`last_triton_instruction`)
- Timing information (`tracing_start_time`)

## Engine Initialization and Reset

When a new debugging session begins, Ponce reinitializes all engines to ensure clean state:

```mermaid
graph TD
    ProcessStart["dbg_process_start/<br/>dbg_process_attach"]
    
    RestartEngines["triton_restart_engines()"]
    SetArch["ponce_set_triton_architecture()"]
    ResetContext["tritonCtx.reset()"]
    
    AddCallbacks["Add Callbacks:<br/>GET_CONCRETE_MEMORY_VALUE<br/>GET_CONCRETE_REGISTER_VALUE"]
    
    SetModes["Set Triton Modes:<br/>ONLY_ON_SYMBOLIZED<br/>ALIGNED_MEMORY<br/>PC_TRACKING_SYMBOLIC"]
    
    SetUserOpts["Set User Options:<br/>AST_OPTIMIZATIONS<br/>CONSTANT_FOLDING<br/>etc."]
    
    ResetCounters["Reset Statistics:<br/>total_number_traced_ins<br/>total_number_symbolic_ins"]
    
    ClearState["Clear State:<br/>breakpoint_pending_actions<br/>clear_requests_queue()"]
    
    ProcessStart --> RestartEngines
    RestartEngines --> SetArch
    RestartEngines --> ResetContext
    RestartEngines --> AddCallbacks
    RestartEngines --> SetModes
    RestartEngines --> SetUserOpts
    RestartEngines --> ResetCounters
    RestartEngines --> ClearState
```

**Sources:** [src/callbacks.cpp:41-47](), [src/triton_logic.cpp:184-230]()

This initialization process ensures that each debugging session starts with a clean analysis environment, properly configured for the target architecture and user preferences.

---

