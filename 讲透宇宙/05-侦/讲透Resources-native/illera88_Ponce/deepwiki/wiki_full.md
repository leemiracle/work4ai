# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/examples/negate-and-inject.md](docs/examples/negate-and-inject.md)
- [docs/examples/negate-inject-and-restore.md](docs/examples/negate-inject-and-restore.md)
- [docs/examples/symbolic-engine.md](docs/examples/symbolic-engine.md)
- [docs/examples/taint-engine.md](docs/examples/taint-engine.md)
- [docs/misc/port.md](docs/misc/port.md)

</details>



This document provides a technical overview of Ponce, an IDA Pro plugin that implements symbolic execution and taint analysis capabilities for binary analysis. It covers the plugin's architecture, core engines, integration points, and primary use cases for reverse engineering workflows.

For detailed installation and configuration instructions, see [Getting Started](#2). For in-depth coverage of the analysis engines, see [Analysis Engines](#4). For build system documentation, see [Build System](#7).

## What is Ponce

Ponce is an IDA Pro plugin written entirely in C/C++ that provides symbolic execution and taint analysis capabilities directly within the IDA disassembler and debugger environment. The plugin leverages the Triton symbolic execution framework as its backend engine, offering users immediate access to cutting-edge program analysis techniques without requiring separate tool setup or complex scripting.

The plugin name "Ponce" is pronounced ['poN θe] (pon-they) and is named after Spanish explorer Juan Ponce de León, reflecting the plugin's mission to help analysts discover, explore, and conquer different execution paths in binary programs.

**Core Plugin Architecture**

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Disassembler/Debugger"]
        UI["IDA User Interface"]
        SDK["IDA SDK APIs"]
    end
    
    subgraph "Ponce Plugin Core"
        Main["main.cpp<br/>Plugin Entry Point"]
        Actions["actions.cpp<br/>User Action Handlers"]
        Callbacks["callbacks.cpp<br/>IDA Event Callbacks"]
        Context["context.cpp<br/>Execution Context Sync"]
    end
    
    subgraph "Analysis Backend"
        TritonLogic["triton_logic.cpp<br/>Triton Framework Interface"]
        Solver["solver.cpp<br/>SMT Constraint Solver"]
        Snapshot["snapshot.cpp<br/>Execution State Management"]
    end
    
    subgraph "External Framework"
        Triton["Triton Symbolic Execution Framework"]
        Z3["Z3 SMT Solver"]
    end
    
    IDA --> SDK
    SDK --> Main
    Main --> Actions
    Main --> Callbacks
    Actions --> Context
    Callbacks --> TritonLogic
    TritonLogic --> Solver
    Context --> Snapshot
    TritonLogic --> Triton
    Solver --> Z3
    
    UI --> Actions
```

Sources: [README.md:1-190](), [src/main.cpp](), [src/actions.cpp](), [src/callbacks.cpp](), [src/context.cpp](), [src/triton-logic.cpp](), [src/solver.cpp](), [src/snapshot.cpp]()

## Core Analysis Engines

Ponce implements two primary analysis engines that can operate independently or in combination:

### Symbolic Engine
The symbolic engine maintains a symbolic representation of CPU registers and memory locations throughout program execution. It builds mathematical formulas representing program constraints and uses SMT solving to generate concrete input values that satisfy specific conditions.

### Taint Engine  
The taint engine tracks data flow to identify which parts of memory and registers are influenced by user-controllable input. This enables analysts to quickly focus on code sections that process external data.

**Engine Integration with IDA Pro**

```mermaid
graph LR
    subgraph "IDA Debugger Events"
        StepEvent["Debug Step Event"]
        MemAccess["Memory Access Event"] 
        RegAccess["Register Access Event"]
        InstExec["Instruction Execution"]
    end
    
    subgraph "Ponce Processing Pipeline"
        EventHandler["callbacks.cpp<br/>ida_step_callback()"]
        TritonSync["triton_logic.cpp<br/>tritonSyncContext()"]
        SymEngine["Symbolic Engine<br/>processInstruction()"]
        TaintEngine["Taint Engine<br/>spreadTaint()"]
        StateUpdate["Context Update<br/>syncTritonWithIDA()"]
    end
    
    subgraph "Analysis Outputs"
        Constraints["SMT Constraints"]
        TaintMap["Taint Propagation Map"]
        Solutions["Concrete Solutions"]
    end
    
    StepEvent --> EventHandler
    MemAccess --> EventHandler
    RegAccess --> EventHandler
    InstExec --> EventHandler
    
    EventHandler --> TritonSync
    TritonSync --> SymEngine
    TritonSync --> TaintEngine
    SymEngine --> StateUpdate
    TaintEngine --> StateUpdate
    
    SymEngine --> Constraints
    TaintEngine --> TaintMap
    Constraints --> Solutions
```

Sources: [src/callbacks.cpp](), [src/triton_logic.cpp](), [src/context.cpp]()

## System Integration Points

Ponce integrates with multiple external systems to provide its functionality:

| Component | Purpose | Integration Method |
|-----------|---------|-------------------|
| IDA Pro SDK | Disassembler/debugger integration | Plugin callbacks and API calls |
| Triton Framework | Symbolic execution backend | Direct library integration |
| Z3 SMT Solver | Constraint solving | Through Triton framework |
| Hex-Rays Decompiler | Pseudocode analysis (optional) | Optional SDK integration |

**Plugin Lifecycle and Event Flow**

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "Ponce Plugin"
    participant Triton as "Triton Framework"
    
    User->>IDA: Load binary and start debugging
    IDA->>Plugin: PLUGIN_RUN event
    Plugin->>Plugin: Initialize engines (main.cpp)
    Plugin->>Triton: Setup symbolic execution context
    
    User->>Plugin: Mark memory/register as symbolic
    Plugin->>Triton: Create symbolic variables
    
    IDA->>Plugin: Debug step callback
    Plugin->>Triton: Sync CPU context
    Plugin->>Triton: Process instruction symbolically
    Triton->>Plugin: Update symbolic state
    
    User->>Plugin: Solve constraints
    Plugin->>Triton: Build constraint formula
    Triton->>Plugin: Return concrete solution
    Plugin->>IDA: Display solution in UI
```

Sources: [src/main.cpp](), [src/callbacks.cpp](), [src/actions.cpp](), [src/triton_logic.cpp]()

## Primary Use Cases

Ponce addresses several key reverse engineering scenarios:

### Exploit Development
- **Capability**: Identify user-controlled memory and registers
- **Implementation**: Taint analysis tracks input influence
- **Output**: ROP gadget discovery and control flow analysis

### Malware Analysis  
- **Capability**: Analyze command parsing and decision logic
- **Implementation**: Symbolic execution with constraint negation
- **Output**: Supported command enumeration and protocol extraction

### Protocol Reversing
- **Capability**: Extract file formats and network protocols
- **Implementation**: Symbolic input generation and path exploration  
- **Output**: Magic numbers, headers, and structure identification

### CTF Challenge Solving
- **Capability**: Automated constraint solving for challenge binaries
- **Implementation**: Combined symbolic/taint analysis with solution injection
- **Output**: Flag discovery and input generation

## Technical Implementation

Ponce is implemented as a native IDA Pro plugin using the following technical approach:

**Build System Configuration**
- CMake-based build system supporting Windows, Linux, and macOS
- CI/CD pipeline using GitHub Actions and AppVeyor
- Support for IDA Pro versions 7.0 through 8.1
- Optional Hex-Rays decompiler integration

**Memory and Performance Considerations**
- Processes approximately 3,000 instructions per second
- Function blacklisting system for performance optimization  
- Snapshot system for execution state management
- Configurable analysis depth and scope

**User Interface Integration**
- Context menus and keyboard shortcuts for common operations
- Configuration dialogs for engine settings
- Symbolic variable management tables
- Real-time analysis feedback in IDA interface

Sources: [CMakeLists.txt](), [src/formConfiguration.cpp](), [src/symVarTable.cpp](), [src/blacklist.cpp](), [README.md:152-156]()

---

# Page: What is Ponce

# What is Ponce

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/usage/blacklist.md](docs/usage/blacklist.md)
- [docs/usage/enable-disable.md](docs/usage/enable-disable.md)
- [docs/usage/shortcuts.md](docs/usage/shortcuts.md)
- [docs/usage/solve-conditions.md](docs/usage/solve-conditions.md)
- [docs/usage/symbolic-and-taint-engines.md](docs/usage/symbolic-and-taint-engines.md)
- [docs/usage/symbolize-taint-data.md](docs/usage/symbolize-taint-data.md)

</details>



This document explains the fundamental nature of Ponce as a symbolic execution and taint analysis plugin for IDA Pro, including its core concepts, technical architecture, and relationship to underlying frameworks. For installation instructions, see [Installation](#2.1). For usage examples and practical applications, see [Key Features and Use Cases](#1.2).

## Overview

Ponce is an IDA Pro plugin that brings symbolic execution and taint analysis capabilities directly into the reverse engineering workflow. Written entirely in C/C++, Ponce bridges the gap between cutting-edge symbolic execution research and practical reverse engineering by providing an intuitive interface within the industry-standard IDA Pro disassembler.

The plugin operates as a dynamic analysis tool that instruments binary execution, maintaining symbolic representations of program state and tracking data flow to help reverse engineers understand program behavior, identify vulnerabilities, and solve complex constraints.

**Sources:** [README.md:11-19]()

## Symbolic Execution and Taint Analysis Fundamentals

Ponce implements two complementary analysis engines that work by intercepting instruction execution during debugging:

```mermaid
graph TD
    subgraph "Analysis Engines"
        SE["Symbolic Engine<br/>triton_logic.cpp"]
        TE["Taint Engine<br/>triton_logic.cpp"]
    end
    
    subgraph "Core Operations"
        SymTrack["Symbolic State Tracking<br/>Maintains symbolic formulas<br/>for registers and memory"]
        TaintTrack["Taint Propagation<br/>Tracks user-controlled<br/>data flow"]
        ConstraintSolv["Constraint Solving<br/>solver.cpp<br/>Z3 SMT solver integration"]
    end
    
    subgraph "User Input Sources"
        Files["File Input<br/>fread() buffers"]
        Args["Command Line<br/>argv parameters"]
        Network["Network Data<br/>socket buffers"]
        Memory["Direct Memory<br/>user-specified ranges"]
    end
    
    Files --> SymTrack
    Args --> SymTrack
    Network --> SymTrack
    Memory --> SymTrack
    
    Files --> TaintTrack
    Args --> TaintTrack
    Network --> TaintTrack
    Memory --> TaintTrack
    
    SE --> SymTrack
    SE --> ConstraintSolv
    TE --> TaintTrack
    
    SymTrack --> ConstraintSolv
```

### Symbolic Engine

The symbolic engine maintains mathematical formulas representing the relationship between program inputs and program state. When a register or memory location is marked as symbolic, Ponce tracks how that symbolic value propagates through program execution, building constraint formulas that can be solved to determine specific input values needed to reach particular program states.

### Taint Engine

The taint engine performs data flow analysis to identify which parts of program state are influenced by user-controlled input. Unlike symbolic execution, taint analysis doesn't maintain the mathematical relationships but simply tracks whether data has been derived from tainted sources, making it lighter weight and useful for understanding attack surface.

**Sources:** [README.md:42-44](), [docs/usage/symbolic-and-taint-engines.md:1-20]()

## Architecture and Integration

Ponce integrates deeply with both IDA Pro's debugging infrastructure and the Triton symbolic execution framework:

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDACore["IDA Pro Core<br/>Disassembler/Debugger"]
        IDADebugger["IDA Debugger<br/>Instruction interception<br/>Memory/register access"]
        HexRays["Hex-Rays Decompiler<br/>Optional integration"]
    end
    
    subgraph "Ponce Plugin Architecture"
        PluginMain["main.cpp<br/>Plugin initialization<br/>IDA plugin interface"]
        Callbacks["callbacks.cpp<br/>Debug event handlers<br/>Instruction interception"]
        Actions["actions.cpp<br/>User interface actions<br/>Menu/shortcut handlers"]
        Context["context.cpp<br/>State synchronization<br/>IDA ↔ Triton bridge"]
    end
    
    subgraph "Triton Framework"
        TritonCore["Triton Core<br/>Symbolic execution engine<br/>Instruction semantics"]
        TritonAPI["Triton API<br/>triton_logic.cpp<br/>Ponce integration layer"]
        Z3Solver["Z3 SMT Solver<br/>Constraint solving<br/>solver.cpp interface"]
    end
    
    subgraph "Analysis State"
        SymbolicState["Symbolic State<br/>Register/memory formulas<br/>Path constraints"]
        TaintState["Taint State<br/>Tainted locations<br/>Data flow tracking"]
        Snapshots["Execution Snapshots<br/>snapshot.cpp<br/>State capture/restore"]
    end
    
    IDACore --> PluginMain
    IDADebugger --> Callbacks
    HexRays -.-> Actions
    
    PluginMain --> Actions
    Callbacks --> Context
    Actions --> Context
    
    Context --> TritonAPI
    TritonAPI --> TritonCore
    TritonCore --> Z3Solver
    
    TritonCore --> SymbolicState
    TritonCore --> TaintState
    Context --> Snapshots
    
    SymbolicState --> Z3Solver
```

### Plugin Lifecycle

Ponce operates as a standard IDA Pro plugin with these key integration points:

- **Plugin Initialization**: The `PLUGIN` structure in [src/main.cpp:625-633]() defines the plugin interface
- **Debug Event Handling**: Callback functions in [src/callbacks.cpp]() intercept debug events to analyze instructions
- **Context Synchronization**: The [src/context.cpp]() module maintains synchronization between IDA's debugger state and Triton's symbolic execution context
- **User Interface**: Actions defined in [src/actions.cpp]() provide menu items and keyboard shortcuts for analysis operations

### Triton Framework Integration

Ponce leverages the Triton framework for its core symbolic execution capabilities. The integration occurs through:

- **Instruction Semantics**: Triton provides x86/x64 instruction semantics for symbolic execution
- **SMT Solving**: Integration with Z3 solver through Triton's API for constraint solving
- **Architecture Abstraction**: Triton handles differences between x86 and x64 architectures
- **Symbolic Expression Management**: Triton maintains the symbolic expression trees and constraint formulas

**Sources:** [README.md:135-137](), [src/main.cpp:625-633](), [src/callbacks.cpp](), [src/context.cpp](), [src/triton_logic.cpp]()

## Platform and Architecture Support

Ponce provides comprehensive platform support with native execution capabilities:

| Platform | Status | Architecture Support |
|----------|--------|---------------------|
| Windows | Native | x86, x64 |
| Linux | Native | x86, x64 |
| macOS | Native | x86, x64 |

### IDA Pro Compatibility

Ponce supports IDA Pro versions 7.0 and later, with version-specific binary builds to ensure compatibility with IDA's plugin API. The plugin works with both the standard IDA Pro and the Hex-Rays decompiler when available.

### Binary Format Support

The plugin can analyze binaries targeting any architecture supported by both IDA Pro and Triton, with primary focus on:
- **x86 (32-bit)**: Full symbolic execution and taint analysis support
- **x64 (64-bit)**: Full symbolic execution and taint analysis support

**Sources:** [README.md:23-29](), [README.md:149-151]()

## Core Data Structures and State Management

Ponce maintains several critical data structures to track analysis state:

```mermaid
graph LR
    subgraph "State Management"
        SymVars["Symbolic Variables<br/>symVarTable.cpp<br/>Variable metadata"]
        Blacklist["Function Blacklist<br/>blacklist.cpp<br/>Library function exclusions"]
        Config["Configuration<br/>formConfiguration.cpp<br/>Engine settings"]
        Snapshots["Execution Snapshots<br/>snapshot.cpp<br/>State capture points"]
    end
    
    subgraph "Runtime State"
        TritonCtx["Triton Context<br/>Symbolic/taint state<br/>Architecture context"]
        IDACtx["IDA Context<br/>Debugger state<br/>Register/memory values"]
        SolverCtx["Solver Context<br/>Z3 constraints<br/>Solution cache"]
    end
    
    SymVars --> TritonCtx
    Config --> TritonCtx
    Blacklist --> TritonCtx
    Snapshots --> TritonCtx
    Snapshots --> IDACtx
    
    TritonCtx --> SolverCtx
    IDACtx --> TritonCtx
```

The plugin maintains state consistency between IDA Pro's debugger and Triton's symbolic execution engine through careful synchronization of register values, memory contents, and execution context during each instruction step.

**Sources:** [src/symVarTable.cpp](), [src/blacklist.cpp](), [src/formConfiguration.cpp](), [src/snapshot.cpp](), [src/context.cpp]()

---

# Page: Key Features and Use Cases

# Key Features and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/examples/negate-and-inject.md](docs/examples/negate-and-inject.md)
- [docs/examples/negate-inject-and-restore.md](docs/examples/negate-inject-and-restore.md)
- [docs/examples/symbolic-engine.md](docs/examples/symbolic-engine.md)
- [docs/examples/taint-engine.md](docs/examples/taint-engine.md)
- [docs/misc/port.md](docs/misc/port.md)

</details>



This document provides a comprehensive overview of Ponce's core capabilities, supported platforms, and practical applications in reverse engineering workflows. It covers the plugin's dual analysis engines, platform compatibility, and real-world use cases that demonstrate its value in exploit development, malware analysis, protocol reversing, and CTF competitions.

For detailed installation instructions, see [Installation](#2.1). For configuration options, see [Configuration](#2.2).

## Core Analysis Engines

Ponce provides two complementary analysis engines that can be used independently or in combination to analyze binary behavior and user input influence.

```mermaid
graph TB
    subgraph "Analysis Engine Architecture"
        SE["Symbolic Engine<br/>triton_logic.cpp"]
        TE["Taint Engine<br/>triton_logic.cpp"]
        SS["Snapshot System<br/>snapshot.cpp"]
    end
    
    subgraph "Engine Operations"
        Symbolize["symbolizeRegister()<br/>symbolizeMemory()"]
        Taint["taintRegister()<br/>taintMemory()"]
        Solve["solveFormula()<br/>solver.cpp"]
        Negate["negateAndInject()"]
        CreateSnap["takeSnapshot()"]
        RestoreSnap["restoreSnapshot()"]
    end
    
    subgraph "User Interface Actions"
        SymAction["ACTION_SYMBOLIZE_REGISTER<br/>ACTION_SYMBOLIZE_MEMORY"]
        TaintAction["ACTION_TAINT_REGISTER<br/>ACTION_TAINT_MEMORY"]
        SolveAction["ACTION_SOLVE_FORMULA"]
        NegateAction["ACTION_NEGATE_INJECT"]
        SnapAction["ACTION_CREATE_SNAPSHOT<br/>ACTION_RESTORE_SNAPSHOT"]
    end
    
    SE --> Symbolize
    SE --> Solve
    SE --> Negate
    TE --> Taint
    SS --> CreateSnap
    SS --> RestoreSnap
    
    SymAction --> Symbolize
    TaintAction --> Taint
    SolveAction --> Solve
    NegateAction --> Negate
    SnapAction --> CreateSnap
    SnapAction --> RestoreSnap
```

### Symbolic Execution Engine

The symbolic engine maintains symbolic state of registers and memory throughout program execution, enabling constraint solving and path exploration. It tracks symbolic expressions and builds constraint systems that can be solved to generate concrete input values.

| Feature | Function | Description |
|---------|----------|-------------|
| Register Symbolization | `symbolizeRegister()` | Mark CPU registers as symbolic variables |
| Memory Symbolization | `symbolizeMemory()` | Mark memory ranges as symbolic |
| Constraint Solving | `solveFormula()` | Generate concrete values satisfying constraints |
| Path Negation | `negateAndInject()` | Flip conditions and inject solutions |

### Taint Analysis Engine

The taint engine tracks data flow to identify which parts of memory and registers are influenced by user-controlled input. This helps analysts focus on code sections that process external data.

| Feature | Function | Description |
|---------|----------|-------------|
| Register Tainting | `taintRegister()` | Mark registers as tainted by user input |
| Memory Tainting | `taintMemory()` | Mark memory ranges as tainted |
| Propagation Tracking | Automatic | Track taint spread through operations |
| Function Renaming | Automatic | Rename functions influenced by tainted data |

Sources: [README.md:42-43](), [src/actions.cpp](), [src/triton_logic.cpp]()

## Supported Architectures and Platforms

```mermaid
graph LR
    subgraph "Target Architectures"
        X86["x86 (32-bit)"]
        X64["x64 (64-bit)"]
    end
    
    subgraph "Host Platforms"
        Windows["Windows<br/>GitHub Actions CI"]
        Linux["Linux<br/>GitHub Actions CI"]
        MacOS["macOS<br/>GitHub Actions CI"]
    end
    
    subgraph "IDA Pro Versions"
        IDA70["IDA Pro 7.0+"]
        IDA71["IDA Pro 7.1+"]
        IDA72["IDA Pro 7.2+"]
        IDA73["IDA Pro 7.3+"]
        IDA74["IDA Pro 7.4+"]
        IDA75["IDA Pro 7.5+"]
        IDA76["IDA Pro 7.6+"]
        IDA77["IDA Pro 7.7+"]
        IDA80["IDA Pro 8.0+"]
        IDA81["IDA Pro 8.1+"]
    end
    
    X86 --> Windows
    X86 --> Linux
    X86 --> MacOS
    X64 --> Windows
    X64 --> Linux
    X64 --> MacOS
    
    Windows --> IDA70
    Windows --> IDA71
    Windows --> IDA72
    Windows --> IDA73
    Windows --> IDA74
    Windows --> IDA75
    Windows --> IDA76
    Windows --> IDA77
    Windows --> IDA80
    Windows --> IDA81
    
    Linux --> IDA70
    Linux --> IDA71
    Linux --> IDA72
    Linux --> IDA73
    Linux --> IDA74
    Linux --> IDA75
    Linux --> IDA76
    Linux --> IDA77
    Linux --> IDA80
    Linux --> IDA81
    
    MacOS --> IDA70
    MacOS --> IDA71
    MacOS --> IDA72
    MacOS --> IDA73
    MacOS --> IDA74
    MacOS --> IDA75
    MacOS --> IDA76
    MacOS --> IDA77
    MacOS --> IDA80
    MacOS --> IDA81
```

Ponce supports analysis of both 32-bit and 64-bit binaries across all major desktop platforms. The plugin is compiled for each specific IDA Pro version to ensure API compatibility.

Sources: [README.md:23](), [README.md:29](), [.github/workflows/](), [docs/misc/port.md:3]()

## Key Features

### Core Capabilities

| Feature | Keyboard Shortcut | Description |
|---------|------------------|-------------|
| Enable/Disable Tracing | `Ctrl+Shift+E` | Toggle Ponce analysis engines |
| Symbolize Register | `Ctrl+Shift+R` | Mark register as symbolic variable |
| Symbolize Memory | `Ctrl+Shift+M` | Mark memory range as symbolic |
| Taint Register | `Ctrl+Shift+R` | Mark register as tainted by user input |
| Taint Memory | `Ctrl+Shift+M` | Mark memory range as tainted |
| Solve Formula | `Ctrl+Shift+S` | Generate concrete values from constraints |
| Negate & Inject | `Ctrl+Shift+N` | Flip condition and inject solution |
| Create Snapshot | `Ctrl+Shift+C` | Capture current execution state |
| Restore Snapshot | `Ctrl+Shift+I` | Return to saved execution state |
| Execute Native | `Ctrl+Shift+F9` | Run without analysis overhead |

### Advanced Features

- **Function Blacklisting**: Skip analysis in library functions for performance optimization
- **Hex-Rays Integration**: Display symbolic/taint information in decompiled pseudocode  
- **SMT Solver Integration**: Leverage Z3 solver through Triton framework
- **Automatic Configuration**: Guided setup on first run with persistent settings
- **Multi-Engine Support**: Run symbolic and taint engines simultaneously

Sources: [README.md:87-134](), [src/actions.cpp](), [docs/SUMMARY.md:9]()

## Primary Use Cases

### Exploit Development

Ponce accelerates exploit development by identifying user-controlled memory regions and registers, enabling rapid discovery of exploitation primitives.

**Key Benefits:**
- Identify controllable memory and register values
- Discover potential ROP gadgets automatically
- Trace input influence through complex code paths
- Generate precise input values to reach specific code locations

**Typical Workflow:**
1. Symbolize command-line arguments or file input
2. Execute target with analysis enabled
3. Identify symbolic/tainted registers at crash points
4. Solve constraints to generate exploitation payloads

### Malware Analysis

The plugin helps malware analysts understand command parsing logic and protocol implementations by tracking how external input influences program behavior.

**Applications:**
- Analyze malware command structures
- Identify supported protocols and formats
- Trace configuration parsing logic
- Understand communication protocols

**Analysis Approach:**
1. Taint initial input (network data, configuration files)
2. Track taint propagation through parsing routines
3. Identify functions influenced by external data
4. Solve constraints to generate valid commands/protocols

### Protocol Reversing

Ponce excels at discovering file format requirements and network protocol specifications by symbolizing input data and solving format constraints.

**Capabilities:**
- Extract magic numbers and headers automatically
- Identify required field values and checksums
- Discover protocol state machines
- Generate valid protocol messages

**Methodology:**
1. Symbolize input buffer (file/network data)
2. Execute parsing logic with symbolic input
3. Solve constraints at validation points
4. Reconstruct protocol/format specification

### CTF Competitions

The plugin provides rapid analysis capabilities for CTF reverse engineering challenges, eliminating setup overhead and providing immediate symbolic execution.

**Advantages:**
- No external tool setup required
- Integrated debugging and analysis
- Fast constraint solving for challenge solutions
- Intuitive UI for rapid analysis

Sources: [README.md:33-36](), [docs/README.md:25-28](), [docs/examples/]()

## Integration Capabilities

### IDA Pro Integration

Ponce deeply integrates with IDA Pro's debugging and analysis infrastructure:

- **Debugger Callbacks**: Intercepts instruction execution via `IDA_DEBUGGER_CALLBACKS`
- **UI Integration**: Adds menu items, toolbar buttons, and keyboard shortcuts
- **Database Persistence**: Stores analysis results in IDA database
- **Cross-Reference Updates**: Automatically updates function names based on taint analysis

### Triton Framework Bridge

The plugin leverages Triton's symbolic execution capabilities:

- **Architecture Abstraction**: Supports multiple CPU architectures through Triton
- **SMT Solver Access**: Direct integration with Z3 constraint solver
- **Semantic Lifting**: Converts assembly instructions to symbolic expressions
- **Memory Model**: Maintains symbolic memory state synchronized with IDA

### Hex-Rays Decompiler Support

When available, Ponce enhances decompiled pseudocode with analysis information:

- **Symbolic Annotations**: Highlights symbolic variables in pseudocode
- **Taint Visualization**: Shows tainted data flow in high-level representation
- **Interactive Analysis**: Enables symbolization directly from pseudocode view

Sources: [src/main.cpp](), [src/callbacks.cpp](), [src/triton_logic.cpp](), [src/ponce_hexrays.cpp](), [README.md:141]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/misc/debugging.md](docs/misc/debugging.md)
- [src/actions.hpp](src/actions.hpp)
- [src/formConfiguration.cpp](src/formConfiguration.cpp)
- [src/formConfiguration.hpp](src/formConfiguration.hpp)

</details>



This page provides a comprehensive guide for installing, configuring, and beginning to use Ponce for symbolic execution and taint analysis within IDA Pro. It covers the essential steps needed to get Ponce operational and demonstrates the basic workflow for performing analysis.

For detailed information about Ponce's analysis capabilities, see [Analysis Engines](#4). For advanced configuration options and optimization techniques, see [Advanced Features](#6).

## Installation Requirements

Ponce requires IDA Pro version 7.0 or higher and supports both x86 and x64 binaries across Windows, Linux, and OSX platforms. The plugin integrates directly with IDA's debugging and disassembly environment to provide symbolic execution capabilities.

### Installation Process

Installation involves copying the appropriate Ponce binary files to your IDA Pro installation directory:

| Platform | IDA Version | Required Files |
|----------|-------------|----------------|
| Windows | 7.0-8.1 | `ponce.dll`, `ponce64.dll` |
| Linux | 7.0-8.1 | `ponce.so`, `ponce64.so` |
| OSX | 7.0-8.1 | `ponce.dylib`, `ponce64.dylib` |

The binary files should be placed in the `plugins/` folder within your IDA installation directory. Ensure you use the Ponce binary compiled specifically for your IDA version to avoid compatibility issues.

**Installation Workflow:**
```mermaid
flowchart TD
    Download["Download Ponce Release"] --> Check["Check IDA Version"]
    Check --> Select["Select Matching Binary"]
    Select --> Copy["Copy to plugins/ Directory"]
    Copy --> Launch["Launch IDA Pro"]
    Launch --> Verify["Verify Plugin Loaded"]
    
    Verify --> ConfigPrompt["First-Time Configuration"]
    ConfigPrompt --> Ready["Ready for Analysis"]
```

Sources: [README.md:23-25]()

## Initial Configuration

When Ponce is first loaded, it presents a configuration dialog through the `prompt_conf_window` function. This initial setup is critical for defining how the plugin will operate during analysis sessions.

### Configuration Dialog Components

The configuration system is implemented in [src/formConfiguration.cpp:73-204]() and presents several key options:

**Engine Selection:**
- **Symbolic Engine**: Enables full symbolic execution with constraint solving
- **Taint Engine**: Provides data flow tracking for user-controlled input analysis

**Optimization Settings:**
- `CONCRETIZE_UNDEFINED_REGISTERS`: Handles undefined register states
- `CONSTANT_FOLDING`: Optimizes AST representations
- `SYMBOLIZE_INDEX_ROTATION`: Controls complexity of rotation operations
- `AST_OPTIMIZATIONS`: Enables classical arithmetic optimizations

**Analysis Limits:**
- Execution time limits (seconds)
- Instruction count limits
- Solver timeout configuration

```mermaid
flowchart LR
    subgraph ConfigDialog["Configuration Dialog Components"]
        EngineSelect["Engine Selection<br/>Symbolic vs Taint"]
        Optimizations["Optimization Flags<br/>AST_OPTIMIZATIONS<br/>CONSTANT_FOLDING"]
        Limits["Execution Limits<br/>limitTime<br/>limitInstructionsTracingMode"]
        Visualization["Visualization Settings<br/>color_tainted<br/>color_executed_instruction"]
    end
    
    subgraph CodeEntities["Code Implementation"]
        FormConfig["formConfiguration.cpp<br/>prompt_conf_window()"]
        CmdOptions["globals.hpp<br/>cmdOptions struct"]
        ModCallback["formConfiguration.cpp<br/>modcb()"]
    end
    
    EngineSelect --> FormConfig
    Optimizations --> CmdOptions
    Limits --> CmdOptions
    Visualization --> ModCallback
```

The configuration state is managed through the `cmdOptions` global structure and persisted between sessions using the `save_options` function.

Sources: [src/formConfiguration.cpp:73-110](), [src/formConfiguration.hpp:20-56]()

## Basic Analysis Workflow

Once configured, Ponce follows a standard workflow for performing symbolic execution or taint analysis on target binaries. The process involves marking data as symbolic or tainted, executing under analysis, and interpreting results.

### Core Workflow Steps

1. **Load Target Binary**: Open the target executable in IDA Pro
2. **Configure Analysis**: Access configuration via `Ctrl+Shift+P`
3. **Mark Input Data**: Symbolize or taint memory/registers
4. **Execute Analysis**: Run the program under Ponce's control
5. **Analyze Results**: Review constraints, solutions, or taint propagation

```mermaid
graph TB
    subgraph AnalysisFlow["Analysis Execution Flow"]
        LoadBinary["Load Binary in IDA"] --> EnablePonce["Enable Ponce Tracing<br/>Ctrl+Shift+E"]
        EnablePonce --> MarkData["Mark Data as Symbolic/Tainted<br/>Ctrl+Shift+R/M"]
        MarkData --> Execute["Execute Under Debugger"]
        Execute --> Analysis{"Analysis Type"}
        
        Analysis -->|Symbolic| SymbolicOps["Symbolic Operations<br/>Solve Formula<br/>Negate & Inject"]
        Analysis -->|Taint| TaintOps["Taint Operations<br/>Track Data Flow<br/>Identify Control"]
        
        SymbolicOps --> Results["Generate Solutions"]
        TaintOps --> Results
    end
    
    subgraph CodeComponents["Supporting Code Components"]
        Actions["actions.cpp<br/>User Actions"]
        Callbacks["callbacks.cpp<br/>IDA Integration"]
        TritonLogic["triton_logic.cpp<br/>Analysis Engine"]
        Solver["solver.cpp<br/>Constraint Solving"]
    end
    
    MarkData --> Actions
    Execute --> Callbacks
    Analysis --> TritonLogic
    SymbolicOps --> Solver
```

Sources: [README.md:85-134](), [src/actions.hpp:30-60]()

## Essential Actions and Shortcuts

Ponce provides a comprehensive set of actions accessible through keyboard shortcuts and context menus. These actions are defined in the `action_list` structure and integrate with IDA's action system.

### Primary Actions

| Action | Shortcut | Description | Implementation |
|--------|----------|-------------|----------------|
| Show Configuration | `Ctrl+Shift+P` | Open configuration dialog | `action_IDA_show_config` |
| Enable/Disable Tracing | `Ctrl+Shift+E` | Toggle Ponce analysis | Callbacks system |
| Symbolize Register | `Ctrl+Shift+R` | Mark register as symbolic | `action_IDA_taint_symbolize_register` |
| Symbolize Memory | `Ctrl+Shift+M` | Mark memory range as symbolic | `action_IDA_taint_symbolize_memory` |
| Solve Formula | `Ctrl+Shift+S` | Generate concrete values | `action_IDA_solve_formula_sub` |
| Negate & Inject | `Ctrl+Shift+N` | Flip condition and inject solution | `action_IDA_negate_and_inject` |

### Advanced Operations

| Action | Shortcut | Description |
|--------|----------|-------------|
| Create Snapshot | `Ctrl+Shift+C` | Save execution state |
| Restore Snapshot | `Ctrl+Shift+I` | Restore saved state |
| Negate, Inject & Restore | `Ctrl+Shift+I` | Combined operation |
| Execute Native | `Ctrl+Shift+F9` | Bypass analysis temporarily |

### Action Integration Architecture

```mermaid
graph LR
    subgraph UserInterface["User Interface Layer"]
        Shortcuts["Keyboard Shortcuts<br/>Ctrl+Shift+..."]
        ContextMenu["Context Menus<br/>Right-click actions"]
        MainMenu["Main Menu<br/>Edit > Ponce"]
    end
    
    subgraph ActionSystem["IDA Action System"]
        ActionDescs["action_desc_t structures<br/>action_IDA_*"]
        ActionHandlers["Action Handler Functions"]
        ViewFilters["View-specific filtering<br/>ponce_*_views[]"]
    end
    
    subgraph CoreLogic["Core Implementation"]
        FormConfig["formConfiguration.cpp<br/>prompt_conf_window()"]
        TritonOps["triton_logic.cpp<br/>Analysis operations"]
        SolverOps["solver.cpp<br/>Constraint solving"]
        SnapshotOps["snapshot.cpp<br/>State management"]
    end
    
    Shortcuts --> ActionDescs
    ContextMenu --> ActionHandlers
    MainMenu --> ActionDescs
    
    ActionDescs --> FormConfig
    ActionHandlers --> TritonOps
    ActionHandlers --> SolverOps
    ActionHandlers --> SnapshotOps
```

The action system supports view-specific filtering, where certain actions are only available in appropriate IDA views (disassembly, hex dump, registers, etc.) as defined by the `ponce_*_views` arrays.

Sources: [src/actions.hpp:17-60](), [README.md:87-134]()

## Quick Start Example

To demonstrate Ponce's basic functionality, here's a typical workflow for analyzing a simple binary:

1. **Load binary in IDA Pro** and ensure the debugger is attached
2. **Open Ponce configuration** with `Ctrl+Shift+P`, select Symbolic Engine
3. **Enable Ponce tracing** with `Ctrl+Shift+E`
4. **Symbolize program input** (e.g., `argv` or file input buffer) using `Ctrl+Shift+M`
5. **Execute to a comparison instruction** that checks the symbolic input
6. **Solve for specific conditions** using `Ctrl+Shift+S` to generate concrete values
7. **Optionally negate conditions** with `Ctrl+Shift+N` to explore alternate paths

This workflow leverages Ponce's integration with both IDA's debugging capabilities and the Triton symbolic execution framework to provide immediate analysis results within the familiar IDA environment.

Sources: [README.md:47-84]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)

</details>



This document covers the installation process for Ponce, including system requirements, pre-built binary installation, and platform-specific considerations. For information about building Ponce from source code, see [CMake Build Configuration](#7.1). For post-installation configuration, see [Configuration](#2.2).

## System Requirements

Ponce requires specific versions of IDA Pro and has platform-specific dependencies that must be met before installation.

### IDA Pro Version Compatibility

| IDA Pro Version | Support Status | Architecture Support |
|----------------|----------------|---------------------|
| 7.0 - 8.1 | ✅ Supported | x86, x64 |
| < 7.0 | ❌ Not Supported | - |

### Platform Requirements

| Platform | IDA Pro Support | Native Plugin Support |
|----------|----------------|----------------------|
| Windows | ✅ Full Support | ✅ Native |
| Linux | ✅ Full Support | ✅ Native |
| macOS | ✅ Full Support | ✅ Native |

Sources: [README.md:23-29](), [docs/misc/faq.md:7-16]()

## Pre-built Installation Process

The standard installation method uses pre-compiled binaries from the official releases, which eliminates the need to manage dependencies or build tools.

```mermaid
flowchart TD
    Start["Start Installation"] --> Download["Download Release"]
    Download --> Extract["Extract Archive"]
    Extract --> Locate["Locate IDA Installation"]
    Locate --> Copy["Copy Plugin Files"]
    Copy --> Verify["Verify Installation"]
    Verify --> Configure["Configure Plugin"]
    Configure --> Complete["Installation Complete"]
    
    Download --> VersionCheck{"Check IDA Version\nCompatibility"}
    VersionCheck -->|Compatible| Extract
    VersionCheck -->|Incompatible| DownloadCorrect["Download Correct Version"]
    DownloadCorrect --> Extract
    
    Copy --> PluginFolder["plugins/ directory"]
    PluginFolder --> PoncePlugin["ponce.dll/ponce.so/ponce.dylib"]
    PoncePlugin --> Dependencies["Required Dependencies"]
```

### Download Process

1. Navigate to the [latest releases page](https://github.com/illera88/Ponce/releases/latest)
2. Download the appropriate archive for your platform and IDA version:
   - `ponce-win-ida-X.X.zip` for Windows
   - `ponce-linux-ida-X.X.tar.gz` for Linux  
   - `ponce-osx-ida-X.X.tar.gz` for macOS

### File Placement

The installation process involves copying files to the IDA Pro installation directory structure:

```mermaid
graph TD
    subgraph "IDA Installation Directory"
        IDARoot["IDA Pro Root"]
        PluginsDir["plugins/"]
        IDARoot --> PluginsDir
    end
    
    subgraph "Ponce Installation Files"
        PoncePlugin["ponce.dll/.so/.dylib"]
        TritonLib["Triton Framework Libraries"]
        ConfigFiles["Configuration Files"]
    end
    
    subgraph "Installation Targets"
        PluginLocation["plugins/ponce.*"]
        LibLocation["plugins/ or system lib paths"]
    end
    
    PoncePlugin --> PluginLocation
    TritonLib --> LibLocation
    ConfigFiles --> PluginLocation
    
    PluginsDir --> PluginLocation
    PluginsDir --> LibLocation
```

**Standard Installation Steps:**

1. Extract the downloaded archive
2. Copy the plugin file to `{IDA_INSTALL_DIR}/plugins/`
3. Copy any additional dependencies to the appropriate locations
4. Restart IDA Pro if currently running

Sources: [README.md:21-25]()

## Platform-Specific Instructions

### Windows Installation

On Windows systems, Ponce installs as a native DLL plugin:

**File Structure:**
```
{IDA_INSTALL_DIR}/
├── plugins/
│   ├── ponce.dll          # Main plugin binary
│   ├── ponce.p64          # 64-bit plugin loader (if applicable)
│   └── triton.dll         # Triton framework dependency
```

**Installation Commands:**
```cmd
# Extract and copy files
unzip ponce-win-ida-X.X.zip
copy ponce.dll "%IDA_INSTALL_DIR%\plugins\"
copy triton.dll "%IDA_INSTALL_DIR%\plugins\"
```

### Linux Installation

Linux installation uses shared object (.so) files:

**File Structure:**
```
{IDA_INSTALL_DIR}/
├── plugins/
│   ├── ponce.so           # Main plugin binary
│   └── ponce64.so         # 64-bit plugin binary
└── lib/                   # System library dependencies
    └── libtriton.so       # Triton framework
```

**Installation Commands:**
```bash
# Extract and install
tar -xzf ponce-linux-ida-X.X.tar.gz
cp ponce*.so ${IDA_INSTALL_DIR}/plugins/
# Install system dependencies if needed
sudo ldconfig
```

### macOS Installation

macOS uses dynamic library (.dylib) format:

**File Structure:**
```
{IDA_INSTALL_DIR}/
├── plugins/
│   ├── ponce.dylib        # Main plugin binary
│   └── ponce64.dylib      # 64-bit plugin binary
└── Frameworks/            # Framework dependencies
    └── Triton.framework/  # Triton framework
```

**Installation Commands:**
```bash
# Extract and install
tar -xzf ponce-osx-ida-X.X.tar.gz
cp ponce*.dylib ${IDA_INSTALL_DIR}/plugins/
# Handle code signing if necessary
codesign -s - ponce*.dylib
```

Sources: [README.md:23-29](), [docs/misc/faq.md:7-16]()

## Installation Verification

After installation, verify that Ponce is properly loaded and functional:

### Plugin Loading Verification

1. Start IDA Pro
2. Check the plugin loading messages in the output window
3. Verify Ponce appears in the plugin menu: `Edit > Ponce`

### Functionality Tests

```mermaid
flowchart LR
    StartIDA["Start IDA Pro"] --> CheckMenu["Check Edit > Ponce Menu"]
    CheckMenu --> OpenConfig["Open Configuration Dialog"]
    OpenConfig --> CheckEngines["Verify Engine Options"]
    CheckEngines --> TestShortcut["Test Keyboard Shortcuts"]
    TestShortcut --> Success["Installation Verified"]
    
    CheckMenu -->|Menu Missing| InstallError["Installation Error"]
    CheckEngines -->|Engines Unavailable| DependencyError["Dependency Error"]
```

**Verification Checklist:**

| Component | Verification Method | Expected Result |
|-----------|-------------------|-----------------|
| Plugin Loading | IDA Output Window | "Ponce plugin loaded successfully" |
| Menu Integration | Edit Menu | "Ponce" submenu present |
| Configuration | Ctrl+Shift+P | Configuration dialog opens |
| Engine Status | Configuration Dialog | Symbolic/Taint engines available |
| Dependencies | Plugin Loading | No missing library errors |

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Wrong IDA Version | Plugin fails to load | Download correct version-specific binary |
| Missing Dependencies | DLL/SO loading errors | Install required system libraries |
| Permissions | Access denied errors | Run IDA as administrator/with proper permissions |
| Architecture Mismatch | Plugin not recognized | Ensure 32/64-bit compatibility |

Sources: [README.md:38]()

## Building from Source

For users who need to build Ponce from source code, the process uses CMake and requires additional dependencies. This section provides a brief overview with references to detailed build instructions.

### Build Requirements

```mermaid
graph TD
    subgraph "Build Dependencies"
        CMake["CMake >= 3.10"]
        Compiler["C++ Compiler"]
        IDASdk["IDA SDK"]
        Triton["Triton Framework"]
        Z3["Z3 SMT Solver"]
        HexRays["hexrays.hpp (Optional)"]
    end
    
    subgraph "Build Process"
        Configure["cmake -B build"]
        Compile["cmake --build build"]
        Install["cmake --install build"]
    end
    
    CMake --> Configure
    Compiler --> Compile
    IDASdk --> Configure
    Triton --> Configure
    Z3 --> Configure
    HexRays -.-> Configure
    
    Configure --> Compile
    Compile --> Install
```

**Quick Build Commands:**
```bash
# Configure build
cmake -B build -S . -DIDA_SDK_DIR=/path/to/ida/sdk

# Compile
cmake --build build

# Optional: Install
cmake --install build --prefix /path/to/ida/plugins
```

For detailed build instructions, dependency management, and platform-specific build configurations, see [CMake Build Configuration](#7.1).

### Optional Hex-Rays Support

The Hex-Rays decompiler integration requires additional setup:

1. Locate `hexrays.hpp` in `{IDA_INSTALL_DIR}/plugins/hexrays_sdk/`
2. Copy to IDA SDK include directory
3. Build with `-DBUILD_HEXRAYS_SUPPORT=ON` (default)
4. To disable: use `-DBUILD_HEXRAYS_SUPPORT=OFF`

Sources: [docs/misc/building.md:1-9](), [README.md:139-142]()

## Post-Installation Next Steps

After successful installation, proceed with initial configuration:

1. **Launch IDA Pro** and load a binary for analysis
2. **Open Ponce Configuration** using `Ctrl+Shift+P` or `Edit > Ponce > Show Config`
3. **Select Analysis Engine** (Symbolic or Taint) based on your use case
4. **Configure Engine Options** according to your analysis requirements
5. **Test Basic Functionality** using the provided keyboard shortcuts

For detailed configuration instructions, see [Configuration](#2.2). For understanding the available analysis engines, see [Analysis Engines](#4).

Sources: [README.md:38](), [README.md:87-134]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/misc/debugging.md](docs/misc/debugging.md)
- [docs/usage/blacklist.md](docs/usage/blacklist.md)
- [docs/usage/enable-disable.md](docs/usage/enable-disable.md)
- [docs/usage/shortcuts.md](docs/usage/shortcuts.md)
- [docs/usage/solve-conditions.md](docs/usage/solve-conditions.md)
- [docs/usage/symbolic-and-taint-engines.md](docs/usage/symbolic-and-taint-engines.md)
- [docs/usage/symbolize-taint-data.md](docs/usage/symbolize-taint-data.md)
- [src/actions.hpp](src/actions.hpp)
- [src/formConfiguration.cpp](src/formConfiguration.cpp)
- [src/formConfiguration.hpp](src/formConfiguration.hpp)

</details>



This document covers Ponce's configuration system, including the configuration dialog interface, available settings, and how they affect the plugin's behavior during analysis. The configuration system allows users to customize engine selection, optimization settings, debugging options, and performance parameters.

For information about using the configured engines during analysis, see [Analysis Engines](#4). For details about keyboard shortcuts mentioned in this section, see [Actions and Shortcuts](#5.1).

## Configuration Dialog Access

The configuration dialog is accessed through the main Ponce menu or keyboard shortcut `Ctrl+Shift+P`. The dialog is implemented in the `prompt_conf_window()` function and uses IDA's form system to present a comprehensive interface for all plugin settings.

```mermaid
flowchart TD
    User["User"] --> MenuAccess["Edit > Ponce > Show Config"]
    User --> ShortcutAccess["Ctrl+Shift+P"]
    MenuAccess --> ConfigDialog["prompt_conf_window()"]
    ShortcutAccess --> ConfigDialog
    ConfigDialog --> FormDisplay["ask_form() with modcb callback"]
    FormDisplay --> UserInput["User modifies settings"]
    UserInput --> Validation["modcb() validates field dependencies"]
    Validation --> Apply["Settings applied to cmdOptions"]
    Apply --> Persistence["save_options() persists configuration"]
```

**Configuration Dialog Flow**

Sources: [src/formConfiguration.cpp:73-204](), [src/formConfiguration.hpp:16-18]()

## Engine Selection

Ponce offers two primary analysis engines that are mutually exclusive. The engine selection is handled through radio buttons in the configuration dialog.

| Engine | Purpose | Key Features |
|--------|---------|--------------|
| Symbolic Engine | Path exploration and constraint solving | Maintains symbolic state, generates concrete solutions |
| Taint Engine | Data flow tracking | Lighter weight, tracks user-controlled data propagation |

The engine selection logic ensures that optimization settings are properly enabled or disabled based on the chosen engine:

```mermaid
flowchart TD
    EngineSelect["Engine Selection"] --> SymbolicChoice["Symbolic Engine Selected"]
    EngineSelect --> TaintChoice["Taint Engine Selected"]
    
    SymbolicChoice --> EnableSymbOpts["Enable Symbolic Optimizations"]
    SymbolicChoice --> DisableTaintPtr["Disable TAINT_THROUGH_POINTERS"]
    
    TaintChoice --> DisableSymbOpts["Disable Symbolic Optimizations"]
    TaintChoice --> EnableTaintPtr["Enable TAINT_THROUGH_POINTERS"]
    
    EnableSymbOpts --> ConcretizeUndef["CONCRETIZE_UNDEFINED_REGISTERS"]
    EnableSymbOpts --> ConstFold["CONSTANT_FOLDING"]
    EnableSymbOpts --> SymbIndex["SYMBOLIZE_INDEX_ROTATION"]
    EnableSymbOpts --> ASTOpt["AST_OPTIMIZATIONS"]
```

**Engine Selection and Optimization Dependencies**

Sources: [src/formConfiguration.cpp:117-148](), [src/formConfiguration.hpp:25-27]()

## Optimization Settings

The configuration dialog provides several optimization options that affect analysis performance and accuracy. These settings are organized into engine-specific groups.

### Symbolic Engine Optimizations

| Setting | Purpose | Impact |
|---------|---------|---------|
| `CONCRETIZE_UNDEFINED_REGISTERS` | Concretize undefined registers | Reduces symbolic complexity |
| `CONSTANT_FOLDING` | Fold constant sub-expressions | Simplifies AST trees |
| `SYMBOLIZE_INDEX_ROTATION` | Handle rotation operations symbolically | Increases solving complexity |
| `AST_OPTIMIZATIONS` | Classical arithmetic optimizations | Reduces tree depth |

### Taint Engine Optimizations

| Setting | Purpose | Impact |
|---------|---------|---------|
| `TAINT_THROUGH_POINTERS` | Propagate taint through pointer dereferences | More comprehensive taint tracking |

The optimization settings are managed through checkbox groups and validated by the `modcb()` callback function to ensure engine compatibility.

Sources: [src/formConfiguration.cpp:24-62](), [src/formConfiguration.hpp:32-36]()

## Debug and Verbosity Options

Ponce provides two levels of debug output controlled through the configuration dialog:

```mermaid
flowchart TD
    DebugOpts["Debug Options"] --> ShowDebug["showDebugInfo"]
    DebugOpts --> ShowExtra["showExtraDebugInfo"]
    
    ShowExtra --> ForceRegular["Forces showDebugInfo = true"]
    ShowDebug --> BasicOutput["Basic Ponce debug messages"]
    ShowExtra --> VerboseOutput["Maximum verbosity output"]
    
    BasicOutput --> ConfigDump["Configuration dump on change"]
    VerboseOutput --> DetailedTrace["Detailed execution tracing"]
```

**Debug Output Configuration Logic**

The debug configuration includes dependency logic where enabling extra debug info automatically enables regular debug info, implemented in the form callback at lines 54-58.

Sources: [src/formConfiguration.cpp:54-58](), [src/formConfiguration.cpp:166-203](), [src/formConfiguration.hpp:29-30]()

## Visual Customization

The configuration dialog allows customization of instruction coloring to enhance visual analysis in IDA's disassembly view.

| Color Setting | Purpose | Default |
|---------------|---------|---------|
| `color_tainted` | Highlights tainted instructions | -1 (IDA default) |
| `color_executed_instruction` | Marks executed instructions | -1 (IDA default) |
| `color_tainted_condition` | Emphasizes tainted conditions | -1 (IDA default) |

These color values are stored as hexadecimal values and applied during instruction analysis to provide visual feedback about the analysis state.

Sources: [src/formConfiguration.hpp:48-50]()

## Performance Settings

The configuration system includes several timeout and limit settings to control analysis performance:

```mermaid
flowchart TD
    PerfSettings["Performance Settings"] --> TimeLimit["limitTime (seconds)"]
    PerfSettings --> InstrLimit["limitInstructionsTracingMode"]
    PerfSettings --> SolverTimeout["solver_timeout"]
    
    TimeLimit --> UserPrompt1["Prompts user after time elapsed"]
    InstrLimit --> UserPrompt2["Prompts user after instruction limit"]
    SolverTimeout --> SMTLimit["Limits SMT solver execution time"]
    
    UserPrompt1 --> ContinueAnalysis["User can continue or stop analysis"]
    UserPrompt2 --> ContinueAnalysis
    SMTLimit --> SolverFailure["Solver timeout handling"]
```

**Performance Limit Configuration**

These settings help prevent runaway analysis by providing user checkpoints and constraining solver execution time.

Sources: [src/formConfiguration.hpp:43-46](), [src/formConfiguration.cpp:103-105]()

## Function Blacklisting

The configuration dialog includes support for custom function blacklisting through a file path specification:

```mermaid
flowchart TD
    BlacklistConfig["Blacklist Configuration"] --> PathSet["blacklist_path specified"]
    BlacklistConfig --> NoPath["No custom blacklist"]
    
    PathSet --> ClearExisting["Clear existing blacklkistedUserFunctions"]
    ClearExisting --> ReadFile["readBlacklistfile(path)"]
    ReadFile --> CustomBlacklist["Custom function blacklist active"]
    
    NoPath --> DefaultBlacklist["Use built-in blacklist only"]
```

**Custom Blacklist Configuration Flow**

The blacklist system allows users to specify additional functions to skip during analysis, complementing the built-in blacklist for common library functions.

Sources: [src/formConfiguration.cpp:154-163](), [src/formConfiguration.hpp:52]()

## Configuration Persistence

Ponce automatically saves configuration changes through the `save_options()` function, ensuring settings persist across IDA sessions. The configuration state is tracked through the `cmdOptions.already_configured` flag to distinguish between default initialization and user-modified settings.

The configuration system uses checkbox groups (`chkgroup1`, `chkgroup2`, `chkgroup3`) to efficiently manage multiple boolean settings within IDA's form system, with bit manipulation to convert between the packed representation and individual boolean flags.

Sources: [src/formConfiguration.cpp:74-96](), [src/formConfiguration.cpp:114](), [src/formConfiguration.cpp:165]()

---

# Page: Core Architecture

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

# Page: Plugin Lifecycle and Integration

# Plugin Lifecycle and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



This document explains how Ponce integrates with IDA Pro through the plugin interface, manages its lifecycle, and establishes communication channels with the disassembler and debugger. It covers the initialization process, callback registration, action system integration, and cleanup procedures.

For information about Triton framework integration specifically, see [Triton Framework Integration](#3.2).

## Plugin Interface Overview

Ponce follows the standard IDA Pro plugin architecture by implementing the required plugin interface functions and registering with IDA's plugin system. The plugin operates as a dynamically loaded module that extends IDA's functionality.

```mermaid
graph TB
    subgraph "IDA Pro Plugin Interface"
        PLUGIN["PLUGIN descriptor<br/>plugin_t structure"]
        init["init()<br/>Plugin initialization"]
        run["run()<br/>Plugin execution"]
        term["term()<br/>Plugin cleanup"]
    end
    
    subgraph "Ponce Core Integration"
        hooks["Hook Registration<br/>HT_UI, HT_DBG"]
        actions["Action Registration<br/>Menu items & shortcuts"]
        triton_init["Triton Context Setup<br/>Architecture & callbacks"]
        config["Configuration Management<br/>cmdOptions loading"]
    end
    
    subgraph "IDA Subsystems"
        dbg["Debugger Engine<br/>Step tracing events"]
        ui["User Interface<br/>Context menus & popups"]
        kernel["IDA Kernel<br/>Core services"]
    end
    
    PLUGIN --> init
    init --> hooks
    init --> actions
    init --> triton_init
    init --> config
    
    hooks --> dbg
    hooks --> ui
    actions --> ui
    
    run --> config
    term --> hooks
    term --> actions
```

**Plugin Descriptor Structure**

The plugin is defined through a `plugin_t` structure that provides metadata and entry points to IDA:

| Field | Value | Purpose |
|-------|-------|---------|
| `IDP_INTERFACE_VERSION` | Version constant | Ensures compatibility with IDA version |
| `flags` | 0 | No special plugin flags |
| `init` | Function pointer | Plugin initialization callback |
| `term` | Function pointer | Plugin cleanup callback |
| `run` | Function pointer | Plugin execution callback |

Sources: [src/main.cpp:205-216]()

## Initialization Process

The initialization process establishes Ponce's integration with IDA Pro through a series of setup phases that register callbacks, actions, and configure the Triton execution engine.

```mermaid
flowchart TD
    start["Plugin Load"] --> version_check["Version Compatibility Check<br/>get_kernel_version()"]
    
    version_check --> hexrays_check["Hex-Rays Detection<br/>init_hexrays_plugin()"]
    
    hexrays_check --> run_call["run() Function Call<br/>Automatic execution"]
    
    run_call --> config_load["Configuration Loading<br/>load_options(&cmdOptions)"]
    
    config_load --> hook_check{"First Run?<br/>!hooked"}
    
    hook_check -->|Yes| action_reg["Action Registration<br/>register_action()"]
    hook_check -->|No| end_init["Return PLUGIN_KEEP"]
    
    action_reg --> menu_attach["Menu Attachment<br/>attach_action_to_menu()"]
    
    menu_attach --> triton_arch["Triton Architecture Setup<br/>ponce_set_triton_architecture()"]
    
    triton_arch --> action_config["Action Configuration<br/>Engine-specific labels"]
    
    action_config --> hook_reg["Callback Hook Registration<br/>hook_to_notification_point()"]
    
    hook_reg --> ui_hook["UI Callback Hook<br/>HT_UI, ui_callback"]
    ui_hook --> dbg_hook["Debug Callback Hook<br/>HT_DBG, tracer_callback"]
    
    dbg_hook --> complete["Initialization Complete<br/>hooked = true"]
    complete --> end_init
```

**Version Compatibility Check**

Ponce validates compatibility with the running IDA version to prevent issues from SDK mismatches:

- Compares runtime version against compile-time `IDA_SDK_VERSION`
- Enforces minimum requirement of IDA 7.0 or higher
- Issues warnings for version mismatches

**Configuration Management**

The plugin attempts to load saved configuration from `Ponce.cfg`. If no configuration exists, it prompts the user with the configuration dialog through `prompt_conf_window()`.

**Hook Registration Sequence**

Two primary notification hooks are established:
1. **UI Hook (`HT_UI`)**: Handles user interface events and context menu population
2. **Debug Hook (`HT_DBG`)**: Manages debugger events and instruction tracing

Sources: [src/main.cpp:131-170](), [src/main.cpp:47-127]()

## Callback System Integration

Ponce integrates with IDA's event system through notification callbacks that respond to debugger and UI events. This enables real-time analysis and user interaction capabilities.

```mermaid
graph TB
    subgraph "IDA Notification System"
        ida_ui["IDA UI Events"]
        ida_dbg["IDA Debugger Events"]
    end
    
    subgraph "Ponce Callback Handlers"
        ui_callback["ui_callback()<br/>UI event processing"]
        tracer_callback["tracer_callback()<br/>Debug event processing"]
    end
    
    subgraph "Ponce Response Actions"
        menu_popup["Context Menu Population<br/>Dynamic action attachment"]
        instruction_trace["Instruction Analysis<br/>tritonize() execution"]
        breakpoint_handle["Breakpoint Management<br/>Pending action execution"]
        process_events["Process Lifecycle<br/>Engine reset & cleanup"]
    end
    
    ida_ui --> ui_callback
    ida_dbg --> tracer_callback
    
    ui_callback --> menu_popup
    tracer_callback --> instruction_trace
    tracer_callback --> breakpoint_handle
    tracer_callback --> process_events
```

**Debugger Event Handling**

The `tracer_callback` function processes critical debugger events:

| Event Type | Handler Action | Purpose |
|------------|----------------|---------|
| `dbg_process_start` | `triton_restart_engines()` | Reset analysis state for new session |
| `dbg_trace` | `tritonize(pc, tid)` | Analyze executed instruction |
| `dbg_bpt` | Breakpoint action execution | Handle symbolic analysis triggers |
| `dbg_process_exit` | Engine cleanup | Clean up resources |

**UI Event Processing**

The `ui_callback` handles dynamic menu population through the `ui_populating_widget_popup` event:

- Dynamically creates context menu items based on current analysis state
- Registers solve formula actions for symbolic conditions
- Adapts menu content to symbolic vs. taint analysis modes

**Thread Management**

Ponce tracks analysis to a specific thread through `ponce_runtime_status.analyzed_thread` to ensure consistent analysis in multi-threaded environments.

Sources: [src/callbacks.cpp:35-204](), [src/callbacks.cpp:259-426]()

## Action System Integration

Ponce extends IDA's user interface through a comprehensive action system that provides menu items, keyboard shortcuts, and context-sensitive operations.

```mermaid
graph TB
    subgraph "Action Registration System"
        action_desc["action_desc_t Structures<br/>Action definitions"]
        action_handlers["Action Handler Classes<br/>activate() & update() methods"]
        registration["register_action()<br/>IDA registration"]
    end
    
    subgraph "Menu Integration"
        main_menu["Edit/Ponce/ Menu<br/>Main plugin actions"]
        context_menus["Context Menus<br/>Widget-specific actions"]
        dynamic_menus["Dynamic SMT Solver Menus<br/>Runtime action creation"]
    end
    
    subgraph "Core Actions"
        config_action["Show Configuration<br/>Ctrl+Shift+P"]
        symb_reg["Symbolize/Taint Register<br/>Ctrl+Shift+R"]
        symb_mem["Symbolize/Taint Memory<br/>Ctrl+Shift+M"]
        snapshot_create["Create Snapshot<br/>Ctrl+Shift+C"]
        solve_formula["Solve Formula<br/>Dynamic shortcuts"]
    end
    
    action_desc --> registration
    action_handlers --> registration
    registration --> main_menu
    registration --> context_menus
    
    main_menu --> config_action
    context_menus --> symb_reg
    context_menus --> symb_mem
    context_menus --> snapshot_create
    dynamic_menus --> solve_formula
```

**Action Handler Architecture**

Each action implements the `action_handler_t` interface with two key methods:

- **`activate()`**: Executes the action when triggered by user
- **`update()`**: Dynamically updates action state, labels, and availability

**Dynamic Action Adaptation**

Actions adapt their behavior based on the current analysis mode:

```mermaid
flowchart LR
    engine_check{"cmdOptions.use_tainting_engine"}
    
    engine_check -->|True| taint_mode["Taint Mode<br/>TAINT menu path<br/>Taint register/memory labels"]
    engine_check -->|False| symbolic_mode["Symbolic Mode<br/>SYMBOLIC menu path<br/>Symbolize register/memory labels"]
    
    taint_mode --> disable_smt["Disable SMT Solver Actions<br/>No formula solving in taint mode"]
    symbolic_mode --> enable_smt["Enable SMT Solver Actions<br/>Formula solving available"]
```

**Widget-Specific Action Availability**

Actions are enabled/disabled based on the current IDA widget context:

| Widget Type | Available Actions | Restrictions |
|-------------|------------------|--------------|
| `BWN_DISASM` | All symbolic/taint actions | Requires debugger active |
| `BWN_CPUREGS` | Register symbolization | IDA SDK >= 7.4 |
| `BWN_DUMP` | Memory symbolization | Selection required |
| `BWN_STKVIEW` | Stack memory operations | Valid address required |

Sources: [src/actions.cpp:69-124](), [src/actions.cpp:136-293]()

## Runtime State Management

Ponce maintains runtime state through global structures that track analysis progress, configuration, and execution context across the plugin lifecycle.

```mermaid
graph TB
    subgraph "Global State Structures"
        cmd_options["cmdOptionStruct<br/>User configuration"]
        runtime_status["runtime_status_t<br/>Execution state"]
        triton_ctx["triton::Context<br/>Analysis engine"]
        snapshot_obj["Snapshot<br/>State capture"]
    end
    
    subgraph "State Components"
        config_data["Configuration Data<br/>Engine options, colors, limits"]
        execution_stats["Execution Statistics<br/>Instruction counters, timing"]
        analysis_state["Analysis State<br/>Symbolic variables, constraints"]
        trigger_control["Trigger Control<br/>Enable/disable analysis"]
    end
    
    subgraph "State Persistence"
        config_file["Ponce.cfg<br/>Configuration persistence"]
        memory_state["Memory State<br/>Symbolic/taint tracking"]
        ui_state["UI State<br/>Comments, colors"]
    end
    
    cmd_options --> config_data
    runtime_status --> execution_stats
    runtime_status --> trigger_control
    triton_ctx --> analysis_state
    snapshot_obj --> memory_state
    
    config_data --> config_file
    analysis_state --> memory_state
    execution_stats --> ui_state
```

**Runtime Status Structure**

The `runtime_status_t` structure tracks execution state:

| Field | Purpose |
|-------|---------|
| `total_number_traced_ins` | Count of traced instructions |
| `total_number_symbolic_ins` | Count of symbolic instructions |
| `runtimeTrigger` | Analysis enable/disable control |
| `last_triton_instruction` | Reference to last analyzed instruction |
| `analyzed_thread` | Thread ID being analyzed |

**State Transitions**

Key state transitions occur during:
- **Process Start**: Engine reset via `triton_restart_engines()`
- **First Symbolization**: Analysis enablement via `start_tainting_or_symbolic_analysis()`
- **Process Exit**: State cleanup and resource deallocation

Sources: [src/globals.hpp:50-82](), [src/runtime_status.hpp:22-45]()

## Cleanup and Termination

Ponce implements comprehensive cleanup procedures to ensure proper resource deallocation and state restoration when the plugin terminates.

```mermaid
flowchart TD
    term_call["term() Function Call"] --> snapshot_cleanup["Snapshot Cleanup<br/>snapshot.resetEngine()"]
    
    snapshot_cleanup --> comment_cleanup["Comment Cleanup<br/>delete_ponce_comments()"]
    
    comment_cleanup --> hexrays_check{"Hex-Rays Active?"}
    
    hexrays_check -->|Yes| hexrays_cleanup["Remove Hex-Rays Callback<br/>remove_hexrays_callback()"]
    hexrays_check -->|No| hook_cleanup["Unhook Notifications"]
    
    hexrays_cleanup --> hook_cleanup
    
    hook_cleanup --> ui_unhook["Unhook UI Callback<br/>unhook_from_notification_point(HT_UI)"]
    ui_unhook --> dbg_unhook["Unhook Debug Callback<br/>unhook_from_notification_point(HT_DBG)"]
    
    dbg_unhook --> action_cleanup["Action Cleanup<br/>unregister_action() calls"]
    
    action_cleanup --> menu_detach["Menu Detachment<br/>detach_action_from_menu() calls"]
    
    menu_detach --> state_reset["State Reset<br/>hooked = false"]
    
    state_reset --> complete["Termination Complete"]
```

**Resource Cleanup Sequence**

1. **Snapshot Engine**: Reset to free memory tracking structures
2. **UI Elements**: Remove all Ponce-created comments and colors from IDA interface
3. **Hex-Rays Integration**: Unregister callbacks if Hex-Rays was detected
4. **Notification Hooks**: Remove all registered callbacks from IDA notification system
5. **Action System**: Unregister all actions and detach from menus
6. **State Variables**: Reset global state flags

**Comment and Color Management**

Ponce tracks all UI modifications through the `ponce_comments` map to enable complete cleanup:

- Removes instruction comments created during analysis
- Restores original instruction colors
- Preserves snapshot location comments if snapshot exists

The cleanup process ensures IDA returns to its original state without residual artifacts from Ponce analysis.

Sources: [src/main.cpp:173-198](), [src/utils.cpp:476-502]()

---

# Page: Triton Framework Integration

# Triton Framework Integration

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



This document covers how Ponce integrates with the Triton symbolic execution framework to provide symbolic analysis capabilities within IDA Pro. This integration forms the core engine that enables Ponce's symbolic execution and taint analysis features.

For information about the broader plugin architecture, see [Plugin Lifecycle and Integration](#3.1). For details on how the analysis engines use this integration, see [Symbolic Engine](#4.1) and [Taint Engine](#4.2).

## Overview

Ponce serves as a bridge between IDA Pro's debugging environment and the Triton symbolic execution framework. The integration synchronizes execution state between IDA's debugger and Triton's abstract execution model, enabling real-time symbolic analysis of program execution.

## Core Integration Architecture

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDADbg["IDA Debugger"]
        IDAMem["IDA Memory State"]
        IDAReg["IDA Register State"]
    end
    
    subgraph "Ponce Integration Layer"
        tritonCtx["tritonCtx (triton::Context)"]
        MemCallback["needConcreteMemoryValue_cb"]
        RegCallback["needConcreteRegisterValue_cb"]
        TritonizeFunc["tritonize()"]
        ArchSetup["ponce_set_triton_architecture()"]
    end
    
    subgraph "Triton Framework"
        TritonCPU["Triton CPU State"]
        SymEngine["Symbolic Engine"]
        TaintEngine["Taint Engine"]
        ASTContext["AST Context"]
    end
    
    IDADbg --> TritonizeFunc
    IDAMem --> MemCallback
    IDAReg --> RegCallback
    
    TritonizeFunc --> tritonCtx
    MemCallback --> tritonCtx
    RegCallback --> tritonCtx
    ArchSetup --> tritonCtx
    
    tritonCtx --> TritonCPU
    tritonCtx --> SymEngine
    tritonCtx --> TaintEngine
    tritonCtx --> ASTContext
```

**Core Triton Context Integration**
The central integration point is the global `tritonCtx` object that maintains all Triton state and provides the interface for symbolic execution operations.

Sources: [src/globals.hpp:88](), [src/globals.cpp:36](), [src/triton_logic.cpp:63]()

## Context Synchronization System

The integration maintains bidirectional synchronization between IDA's concrete execution state and Triton's abstract symbolic state through a callback-based system.

### Memory Synchronization

```mermaid
graph LR
    subgraph "Memory Access Flow"
        TritonInst["Triton Instruction Processing"]
        MemAccess["Memory Access Detected"]
        Callback["needConcreteMemoryValue_cb"]
        IDARead["IDA_getCurrentMemoryValue"]
        IDADbgMem["IDA Debugger Memory"]
        TritonMem["Triton Memory State"]
    end
    
    TritonInst --> MemAccess
    MemAccess --> Callback
    Callback --> IDARead
    IDARead --> IDADbgMem
    IDARead --> TritonMem
```

**Memory Value Retrieval Process**
When Triton processes an instruction that accesses memory, it calls back to Ponce to retrieve the concrete value from IDA's debugger state.

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `needConcreteMemoryValue_cb` | Sync memory values from IDA to Triton | Calls `IDA_getCurrentMemoryValue`, updates Triton state |
| `IDA_getCurrentMemoryValue` | Retrieve memory from IDA debugger | `invalidate_dbgmem_contents`, `get_bytes` |

Sources: [src/context.cpp:59-89](), [src/context.cpp:31-56]()

### Register Synchronization

```mermaid
graph LR
    subgraph "Register Access Flow"
        TritonInst["Triton Instruction Processing"]
        RegAccess["Register Access Detected"]
        Callback["needConcreteRegisterValue_cb"]
        IDARead["IDA_getCurrentRegisterValue"]
        IDADbgReg["IDA Debugger Registers"]
        TritonReg["Triton Register State"]
    end
    
    TritonInst --> RegAccess
    RegAccess --> Callback
    Callback --> IDARead
    IDARead --> IDADbgReg
    IDARead --> TritonReg
```

**Register Value Retrieval Process**
Similar to memory, register values are synchronized on-demand when Triton requires concrete values for symbolic computation.

Sources: [src/context.cpp:115-139](), [src/context.cpp:92-112]()

## Engine Initialization and Configuration

### Architecture Setup

The integration automatically detects and configures the appropriate Triton architecture based on IDA's loaded binary.

```mermaid
graph TD
    Start["ponce_set_triton_architecture()"]
    CheckPlatform["Check ph.id"]
    
    X86Check["ph.id == PLFM_386?"]
    ARMCheck["ph.id == PLFM_ARM?"]
    
    X86_64["tritonCtx.setArchitecture(ARCH_X86_64)"]
    X86_32["tritonCtx.setArchitecture(ARCH_X86)"]
    ARM64["tritonCtx.setArchitecture(ARCH_AARCH64)"]
    ARM32["tritonCtx.setArchitecture(ARCH_ARM32)"]
    
    Error["Architecture not supported"]
    Success["Return true"]
    
    Start --> CheckPlatform
    CheckPlatform --> X86Check
    CheckPlatform --> ARMCheck
    
    X86Check -->|Yes| X86_64
    X86Check -->|Yes| X86_32
    ARMCheck -->|Yes| ARM64
    ARMCheck -->|Yes| ARM32
    
    X86Check -->|No| ARMCheck
    ARMCheck -->|No| Error
    
    X86_64 --> Success
    X86_32 --> Success
    ARM64 --> Success
    ARM32 --> Success
```

**Supported Architectures and Configuration**

| Architecture | Triton Constant | Detection Method |
|--------------|-----------------|------------------|
| x86-64 | `ARCH_X86_64` | `ph.id == PLFM_386 && ph.use64()` |
| x86-32 | `ARCH_X86` | `ph.id == PLFM_386 && ph.use32()` |
| AArch64 | `ARCH_AARCH64` | `ph.id == PLFM_ARM && ph.use64()` |
| ARM32 | `ARCH_ARM32` | `ph.id == PLFM_ARM && ph.use32()` |

Sources: [src/triton_logic.cpp:156-182]()

### Engine Restart and Mode Configuration

```mermaid
graph TD
    Start["triton_restart_engines()"]
    SetArch["ponce_set_triton_architecture()"]
    Reset["tritonCtx.reset()"]
    
    AddCallbacks["Add Callbacks"]
    MemCB["Memory Callback"]
    RegCB["Register Callback"]
    
    SetModes["Set Triton Modes"]
    CoreModes["Core Modes (Always On)"]
    UserModes["User-Configurable Modes"]
    
    InitStatus["Initialize Runtime Status"]
    
    Start --> SetArch
    SetArch --> Reset
    Reset --> AddCallbacks
    AddCallbacks --> MemCB
    AddCallbacks --> RegCB
    AddCallbacks --> SetModes
    SetModes --> CoreModes
    SetModes --> UserModes
    SetModes --> InitStatus
```

**Core Triton Modes (Always Enabled)**

| Mode | Purpose |
|------|---------|
| `ALIGNED_MEMORY` | Ensure aligned memory access |
| `PC_TRACKING_SYMBOLIC` | Track only symbolic path constraints |
| `ONLY_ON_SYMBOLIZED` | Only keep expressions with symbolic variables |

**User-Configurable Triton Modes**

| Mode | Configuration Variable | Purpose |
|------|----------------------|---------|
| `AST_OPTIMIZATIONS` | `cmdOptions.AST_OPTIMIZATIONS` | Enable AST optimizations |
| `CONCRETIZE_UNDEFINED_REGISTERS` | `cmdOptions.CONCRETIZE_UNDEFINED_REGISTERS` | Concretize undefined registers |
| `CONSTANT_FOLDING` | `cmdOptions.CONSTANT_FOLDING` | Enable constant folding |
| `SYMBOLIZE_INDEX_ROTATION` | `cmdOptions.SYMBOLIZE_INDEX_ROTATION` | Symbolize index rotations |
| `TAINT_THROUGH_POINTERS` | `cmdOptions.TAINT_THROUGH_POINTERS` | Enable pointer tainting |

Sources: [src/triton_logic.cpp:185-230]()

## Instruction Processing Pipeline

The `tritonize()` function serves as the main entry point for processing individual instructions through the Triton framework.

### Instruction Processing Flow

```mermaid
graph TD
    Start["tritonize(ea_t pc, thid_t threadID)"]
    CheckTrigger["Check runtimeTrigger.getState()"]
    ShowAddr["show_addr(pc)"]
    
    CreateInst["new triton::arch::Instruction()"]
    DecodeIDA["decode_insn(&ins, pc)"]
    GetBytes["get_bytes(opcodes, item_size, pc)"]
    
    SetupTriton["Setup Triton Instruction"]
    SetOpcode["setOpcode(opcodes, item_size)"]
    SetAddress["setAddress(pc)"]
    SetThread["setThreadId(threadID)"]
    
    Process["tritonCtx.processing(*tritonInst)"]
    
    HandleResult["Handle Processing Result"]
    NoFault["NO_FAULT: Success"]
    FaultUD["FAULT_UD: Unsupported"]
    FaultOther["Other Faults: Error"]
    
    PostProcess["Post-Processing"]
    Snapshot["Track Memory Writes for Snapshot"]
    Comments["Add Comments"]
    Colors["Set Colors"]
    
    Start --> CheckTrigger
    CheckTrigger -->|Enabled| ShowAddr
    CheckTrigger -->|Disabled| Start
    ShowAddr --> CreateInst
    CreateInst --> DecodeIDA
    DecodeIDA --> GetBytes
    GetBytes --> SetupTriton
    SetupTriton --> SetOpcode
    SetupTriton --> SetAddress
    SetupTriton --> SetThread
    SetupTriton --> Process
    Process --> HandleResult
    HandleResult --> NoFault
    HandleResult --> FaultUD
    HandleResult --> FaultOther
    NoFault --> PostProcess
    PostProcess --> Snapshot
    PostProcess --> Comments
    PostProcess --> Colors
```

**Instruction Processing Return Codes**

| Return Code | Meaning | Action |
|-------------|---------|--------|
| 0 | Success - instruction tritonized | Continue execution |
| 1 | Trigger not activated | Skip processing |
| 2 | Error in processing | Log error and continue |

Sources: [src/triton_logic.cpp:17-154]()

### Symbolic and Taint State Tracking

During instruction processing, Ponce tracks whether instructions involve symbolic or tainted data and provides visual feedback in IDA.

```mermaid
graph LR
    subgraph "State Detection"
        InstProcess["Instruction Processed"]
        CheckSymbolic["tritonInst.isSymbolized()"]
        CheckTainted["tritonInst.isTainted()"]
        CheckBranch["tritonInst.isBranch()"]
    end
    
    subgraph "Actions"
        Counter["Increment Counters"]
        Comment["Add Comments"]
        Color["Set Colors"]
        Rename["Rename Functions"]
        Branch["Handle Symbolic Branch"]
    end
    
    InstProcess --> CheckSymbolic
    InstProcess --> CheckTainted
    CheckSymbolic --> CheckBranch
    CheckTainted --> CheckBranch
    
    CheckSymbolic --> Counter
    CheckTainted --> Counter
    Counter --> Comment
    Comment --> Color
    Color --> Rename
    CheckBranch --> Branch
```

**Visual Indicators for Symbolic/Tainted Instructions**

| Instruction Type | Comment | Color Configuration |
|------------------|---------|-------------------|
| Symbolic instruction | Dynamic comments about controlled operands | `cmdOptions.color_tainted` |
| Tainted instruction | Dynamic comments about controlled operands | `cmdOptions.color_tainted` |
| Symbolic branch | "Symbolic branch, make your choice!" | `cmdOptions.color_tainted_condition` |
| Tainted branch | "Tainted branch!" | `cmdOptions.color_tainted_condition` |

Sources: [src/triton_logic.cpp:113-151](), [src/utils.cpp:569-612]()

## Integration Lifecycle Management

The Triton integration is managed through specific lifecycle events in Ponce's operation.

### Startup Integration

During plugin initialization, the Triton context is configured and prepared for use:

1. Architecture detection and setup
2. Callback registration for memory/register synchronization
3. Mode configuration based on user preferences
4. Runtime status initialization

### Runtime Integration

During active debugging, the integration maintains synchronization:

1. Instruction-by-instruction processing through `tritonize()`
2. On-demand memory and register value synchronization
3. Snapshot tracking for state restoration
4. Dynamic analysis result visualization

### Shutdown Integration

When the plugin terminates or debugging stops:

1. Engine reset through `triton_restart_engines()`
2. Memory cleanup for instruction objects
3. State restoration if snapshots exist

Sources: [src/main.cpp:47-127](), [src/callbacks.cpp:41-47](), [src/main.cpp:173-198]()

---

# Page: Analysis Engines

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/blacklist.md](docs/usage/blacklist.md)
- [docs/usage/enable-disable.md](docs/usage/enable-disable.md)
- [docs/usage/shortcuts.md](docs/usage/shortcuts.md)
- [docs/usage/solve-conditions.md](docs/usage/solve-conditions.md)
- [docs/usage/symbolic-and-taint-engines.md](docs/usage/symbolic-and-taint-engines.md)
- [docs/usage/symbolize-taint-data.md](docs/usage/symbolize-taint-data.md)
- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



This document covers Ponce's three core analysis engines: the Symbolic Engine, Taint Engine, and Snapshot System. These engines work together to provide dynamic symbolic execution and taint analysis capabilities within IDA Pro. For information about user interface components, see [User Interface](#5). For build system details, see [Build System](#7).

## Engine Architecture Overview

Ponce implements three complementary analysis engines that operate on program execution traces captured through IDA Pro's debugger interface. Each engine serves a distinct purpose in the overall analysis workflow.

```mermaid
graph TD
    subgraph "Analysis Engine Core"
        SymbolicEngine["Symbolic Engine<br/>tritonCtx.symbolizeMemory()<br/>tritonCtx.symbolizeRegister()"]
        TaintEngine["Taint Engine<br/>tritonCtx.taintMemory()<br/>tritonCtx.taintRegister()"]
        SnapshotEngine["Snapshot System<br/>snapshot.takeSnapshot()<br/>snapshot.restoreSnapshot()"]
    end
    
    subgraph "Engine Operations"
        Symbolize["symbolize_register()<br/>symbolize_memory()"]
        Taint["taint_register()<br/>taint_memory()"]
        Solve["solve_formula()<br/>negate_inject_maybe_restore_solver()"]
        SnapshotOps["takeSnapshot()<br/>restoreSnapshot()"]
    end
    
    subgraph "Triton Integration"
        TritonCtx["tritonCtx<br/>Global Triton Context"]
        Processing["tritonCtx.processing()<br/>Instruction Analysis"]
        PathConstraints["tritonCtx.getPathConstraints()<br/>Constraint Collection"]
    end
    
    subgraph "IDA Integration"
        Callbacks["tracer_callback()<br/>Execution Interception"]
        Actions["User Actions<br/>ah_taint_symbolize_*"]
        UI["Context Menus<br/>ui_callback()"]
    end
    
    %% Engine relationships
    SymbolicEngine --> Symbolize
    TaintEngine --> Taint
    SnapshotEngine --> SnapshotOps
    
    %% Operations to solving
    Symbolize --> Solve
    Taint --> Solve
    
    %% Triton integration
    TritonCtx --> Processing
    Processing --> PathConstraints
    PathConstraints --> Solve
    
    %% IDA integration
    Actions --> Symbolize
    Actions --> Taint
    Actions --> SnapshotOps
    Callbacks --> Processing
    UI --> Actions
```

**Sources:** [src/triton_logic.cpp:1-252](), [src/actions.cpp:37-66](), [src/solver.cpp:1-439](), [src/callbacks.cpp:35-429]()

## Engine Implementation Architecture

The analysis engines are implemented through a combination of Triton framework integration and custom Ponce logic. The following diagram shows the key code entities and their relationships:

```mermaid
graph TB
    subgraph "Global State Management"
        GlobalsHpp["globals.hpp<br/>tritonCtx, cmdOptions<br/>ponce_runtime_status"]
        RuntimeStatus["runtime_status.hpp<br/>runtime_status_t<br/>last_triton_instruction"]
    end
    
    subgraph "Core Engine Implementation"
        TritonLogic["triton_logic.cpp<br/>tritonize()<br/>start_tainting_or_symbolic_analysis()"]
        ActionsCpp["actions.cpp<br/>taint_symbolize_register()<br/>taint_symbolize_memory()"]
        SolverCpp["solver.cpp<br/>solve_formula()<br/>negate_flag_condition()"]
    end
    
    subgraph "Integration Layer"
        CallbacksCpp["callbacks.cpp<br/>tracer_callback()<br/>ui_callback()"]
        UtilsCpp["utils.cpp<br/>comment_controlled_operands()<br/>rename_tainted_function()"]
    end
    
    subgraph "Triton Framework"
        TritonContext["triton::Context<br/>processing(), symbolizeMemory()<br/>taintMemory(), getPathConstraints()"]
        TritonInst["triton::arch::Instruction<br/>isSymbolized(), isTainted()<br/>isBranch()"]
    end
    
    %% Implementation flow
    GlobalsHpp --> TritonLogic
    RuntimeStatus --> TritonLogic
    ActionsCpp --> TritonLogic
    TritonLogic --> TritonContext
    TritonContext --> TritonInst
    CallbacksCpp --> TritonLogic
    SolverCpp --> TritonContext
    UtilsCpp --> TritonLogic
```

**Sources:** [src/globals.hpp:1-113](), [src/triton_logic.cpp:17-252](), [src/actions.cpp:1-1650](), [src/solver.cpp:1-439]()

## Symbolic Engine

The Symbolic Engine maintains symbolic representations of memory and register values, enabling constraint solving to find concrete input values that satisfy specific conditions.

### Core Functionality

| Operation | Function | Purpose |
|-----------|----------|---------|
| Register Symbolization | `tritonCtx.symbolizeRegister()` | Mark register as symbolic variable |
| Memory Symbolization | `tritonCtx.symbolizeMemory()` | Mark memory bytes as symbolic variables |
| Constraint Collection | `tritonCtx.getPathConstraints()` | Gather conditions for solving |
| Formula Solving | `solve_formula()` | Generate concrete values from constraints |

The symbolic engine is activated through user actions in [src/actions.cpp:37-66]() for registers and [src/actions.cpp:136-232]() for memory. When data is first symbolized, the `start_tainting_or_symbolic_analysis()` function [src/triton_logic.cpp:234-252]() enables step tracing and begins instruction analysis.

### Constraint Solving Workflow

```mermaid
flowchart TD
    UserSymbolize["User Symbolizes Data<br/>taint_symbolize_register()<br/>taint_symbolize_memory()"]
    TritonizeInst["Instruction Processing<br/>tritonize()<br/>tritonCtx.processing()"]
    PathConstraints["Path Constraint Collection<br/>tritonCtx.getPathConstraints()"]
    
    subgraph "Solving Process"
        SolveFormula["solve_formula()<br/>Build constraint AST"]
        SMTSolver["tritonCtx.getModel()<br/>Z3 SMT Solving"]
        InjectSolution["set_SMT_solution()<br/>Apply concrete values"]
    end
    
    ConditionalBranch["Symbolic Branch<br/>tritonInst->isBranch()<br/>tritonInst->isSymbolized()"]
    
    UserSymbolize --> TritonizeInst
    TritonizeInst --> PathConstraints
    PathConstraints --> ConditionalBranch
    ConditionalBranch --> SolveFormula
    SolveFormula --> SMTSolver
    SMTSolver --> InjectSolution
```

**Sources:** [src/solver.cpp:9-139](), [src/triton_logic.cpp:17-78](), [src/actions.cpp:37-232]()

### SMT Solving Implementation

The solver builds constraint expressions by combining previous path constraints with the target condition:

- **Constraint Building**: [src/solver.cpp:22-46]() - Combines taken path predicates with target constraint
- **Model Generation**: [src/solver.cpp:62-64]() - Uses Triton's Z3 integration to solve constraints  
- **Solution Application**: [src/solver.cpp:355-397]() - Applies concrete values to memory and registers

**Sources:** [src/solver.cpp:1-439]()

## Taint Engine

The Taint Engine tracks data flow to identify which parts of memory and registers are influenced by user-controlled input. This provides lighter-weight analysis compared to full symbolic execution.

### Taint Propagation

| Mechanism | Implementation | Purpose |
|-----------|---------------|---------|
| Register Tainting | `tritonCtx.taintRegister()` | Mark register as tainted |
| Memory Tainting | `tritonCtx.taintMemory()` | Mark memory as tainted |
| Propagation | `tritonCtx.processing()` | Automatic taint spreading |
| Checking | `tritonCtx.isRegisterTainted()` | Query taint status |

The taint engine uses the same user interface as the symbolic engine but operates in a different mode controlled by `cmdOptions.use_tainting_engine` [src/globals.hpp:58]().

### Taint Analysis Workflow

When `cmdOptions.use_tainting_engine` is enabled, the same action handlers [src/actions.cpp:55-60]() call taint functions instead of symbolization functions. The `comment_controlled_operands()` function [src/utils.cpp:569-612]() identifies and annotates tainted operands in instructions.

**Sources:** [src/actions.cpp:55-60](), [src/utils.cpp:569-612](), [src/triton_logic.cpp:123-137]()

## Snapshot System

The Snapshot System captures complete execution state to enable backtracking and exploration of alternative execution paths.

### Snapshot Operations

```mermaid
graph LR
    subgraph "Snapshot Creation"
        CreateAction["ah_create_snapshot_t<br/>activate()"]
        TakeSnapshot["snapshot.takeSnapshot()<br/>Capture State"]
        SetAddress["snapshot.setAddress()<br/>Mark Location"]
    end
    
    subgraph "State Tracking"
        MemoryMods["addModification()<br/>Track Memory Changes"]
        StoreAccess["tritonInst->getStoreAccess()<br/>Monitor Writes"]
    end
    
    subgraph "Snapshot Restoration"
        RestoreAction["ah_restore_snapshot_t<br/>activate()"]
        RestoreState["snapshot.restoreSnapshot()<br/>Restore State"]
        SolverRestore["negate_inject_maybe_restore_solver()<br/>Solve + Restore"]
    end
    
    CreateAction --> TakeSnapshot
    TakeSnapshot --> SetAddress
    StoreAccess --> MemoryMods
    RestoreAction --> RestoreState
    SolverRestore --> RestoreState
```

**Sources:** [src/actions.cpp:437-457](), [src/actions.cpp:478-498](), [src/triton_logic.cpp:81-96]()

### Memory Modification Tracking

The snapshot system tracks memory modifications during symbolic execution by monitoring store operations [src/triton_logic.cpp:82-95](). Each write access is recorded with `snapshot.addModification()` to enable complete state restoration.

**Sources:** [src/triton_logic.cpp:81-96](), [src/actions.cpp:437-518]()

## Engine Coordination

The analysis engines coordinate through several mechanisms to provide comprehensive dynamic analysis capabilities.

### Unified Control Interface

Both symbolic and taint engines share the same user interface actions, with behavior controlled by the `cmdOptions.use_tainting_engine` flag [src/globals.hpp:58](). The `update()` methods in action handlers [src/actions.cpp:93-123]() dynamically update menu text based on the active engine.

### Instruction Processing Pipeline

1. **Capture**: `tracer_callback()` [src/callbacks.cpp:35-205]() intercepts instruction execution
2. **Process**: `tritonize()` [src/triton_logic.cpp:17-154]() analyzes instruction with Triton
3. **Track**: Memory modifications recorded for snapshots [src/triton_logic.cpp:81-96]()
4. **Annotate**: Comments and colors applied to identify controlled operands [src/utils.cpp:569-612]()

### Runtime State Management

The `ponce_runtime_status` structure [src/runtime_status.hpp:22-46]() coordinates engine state across the plugin lifecycle, tracking instruction counts, symbolic conditions, and the current analysis thread.

**Sources:** [src/callbacks.cpp:35-205](), [src/triton_logic.cpp:17-154](), [src/runtime_status.hpp:22-46]()

---

# Page: Symbolic Engine

# Symbolic Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/examples/negate-and-inject.md](docs/examples/negate-and-inject.md)
- [docs/examples/negate-inject-and-restore.md](docs/examples/negate-inject-and-restore.md)
- [docs/examples/symbolic-engine.md](docs/examples/symbolic-engine.md)
- [docs/examples/taint-engine.md](docs/examples/taint-engine.md)
- [docs/misc/port.md](docs/misc/port.md)
- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



The symbolic engine is Ponce's core component for performing symbolic execution analysis on binary programs. It enables users to track symbolic data flow, build path constraints, and solve for concrete input values that satisfy specific program conditions. For information about data flow tracking without constraint solving, see [Taint Engine](#4.2).

## Overview

The symbolic engine transforms concrete program execution into symbolic execution by replacing concrete values with symbolic variables and maintaining mathematical expressions that represent program state. It builds upon the Triton framework to provide seamless integration with IDA Pro's debugging capabilities.

**Core Symbolic Engine Architecture**

```mermaid
graph TB
    subgraph "Symbolic Engine Core"
        SymExec["Symbolic Execution Engine<br/>tritonize()"]
        PathMgr["Path Constraint Manager<br/>tritonCtx.getPathConstraints()"]
        SolverCore["SMT Solver Interface<br/>solve_formula()"]
        SymVars["Symbolic Variable Manager<br/>tritonCtx.symbolizeMemory/Register()"]
    end
    
    subgraph "User Actions"
        SymReg["Symbolize Register<br/>taint_symbolize_register()"]
        SymMem["Symbolize Memory<br/>ah_taint_symbolize_memory_t"]
        SolveAction["Solve Formula<br/>ah_solve_formula_sub_t"]
        NegInject["Negate & Inject<br/>ah_negate_and_inject_t"]
    end
    
    subgraph "Integration Layer"
        TracerCB["Tracer Callback<br/>tracer_callback()"]
        TritonCtx["Triton Context<br/>tritonCtx"]
        IdaDebug["IDA Debugger<br/>get_reg_val(), get_bytes()"]
    end
    
    subgraph "Data Structures"
        InputClass["Input Class<br/>solver.hpp"]
        RuntimeStatus["Runtime Status<br/>ponce_runtime_status"]
        PathConstraints["Path Constraints<br/>tritonCtx.getPathConstraints()"]
    end
    
    %% User interactions
    SymReg --> SymVars
    SymMem --> SymVars
    SolveAction --> SolverCore
    NegInject --> SolverCore
    
    %% Engine flow
    TracerCB --> SymExec
    SymExec --> PathMgr
    SymExec --> SymVars
    PathMgr --> SolverCore
    
    %% Integration
    SymExec --> TritonCtx
    TritonCtx --> IdaDebug
    SolverCore --> InputClass
    
    %% State management
    SymExec --> RuntimeStatus
    PathMgr --> PathConstraints
```

Sources: [src/triton_logic.cpp:12-154](), [src/solver.cpp:9-139](), [src/actions.cpp:37-66](), [src/callbacks.cpp:35-204]()

## Symbolic Execution Workflow

The symbolic engine follows a structured workflow during program analysis, intercepting instruction execution and building symbolic representations of program state.

**Symbolic Execution Process Flow**

```mermaid
flowchart TD
    Start["Program Execution Start"] --> Check["tracer_callback()<br/>dbg_trace event"]
    Check --> Validate["Validate Thread & State<br/>ponce_runtime_status.analyzed_thread"]
    Validate --> Blacklist{"Check Blacklist<br/>should_blacklist()"}
    
    Blacklist -->|Skip| Continue["Continue Execution"]
    Blacklist -->|Process| Tritonize["tritonize()<br/>Core symbolic processing"]
    
    Tritonize --> Decode["Decode Instruction<br/>decode_insn()"]
    Decode --> Setup["Setup Triton Instruction<br/>setOpcode(), setAddress()"]
    Setup --> Process["tritonCtx.processing()<br/>Symbolic execution"]
    
    Process --> Branch{"Is Branch &<br/>Symbolized?"}
    Branch -->|Yes| PathConstr["Build Path Constraints<br/>tritonCtx.getPathConstraints()"]
    Branch -->|No| Comment["Add Comments<br/>comment_controlled_operands()"]
    
    PathConstr --> Comment
    Comment --> Color["Color Instructions<br/>ponce_set_item_color()"]
    Color --> Snapshot["Update Snapshot<br/>snapshot.addModification()"]
    Snapshot --> Continue
    
    Continue --> End["Instruction Complete"]
```

Sources: [src/callbacks.cpp:55-134](), [src/triton_logic.cpp:17-154]()

The symbolic execution process operates through several key phases:

### Instruction Interception

The engine intercepts every instruction during IDA debugging through the `tracer_callback()` function. This callback filters execution to the analyzed thread and respects user-configured blacklists to avoid instrumenting library functions.

### Symbolic Processing

The core `tritonize()` function handles symbolic execution of individual instructions:

| Phase | Function | Purpose |
|-------|----------|---------|
| Decode | `decode_insn()` | Extract instruction bytes and metadata |
| Setup | `tritonInst->setOpcode()` | Configure Triton instruction object |
| Execute | `tritonCtx.processing()` | Perform symbolic execution |
| Analyze | `tritonInst->isSymbolized()` | Check if instruction involves symbolic data |

Sources: [src/triton_logic.cpp:42-78]()

### Path Constraint Management

When symbolic branches are encountered, the engine builds path constraints representing the conditions that led to the current execution path. These constraints form the basis for later constraint solving operations.

Sources: [src/callbacks.cpp:316-346](), [src/solver.cpp:20-46]()

## Formula Solving and Constraint Management

The symbolic engine provides sophisticated constraint solving capabilities through integration with SMT solvers via the Triton framework.

**Constraint Solving Architecture**

```mermaid
graph TB
    subgraph "Constraint Sources"
        PathConstr["Path Constraints<br/>tritonCtx.getPathConstraints()"]
        UserConstr["User Constraints<br/>ponce_table_chooser->constrains"]
        BranchConstr["Branch Constraints<br/>getBranchConstraints()"]
    end
    
    subgraph "Solver Core"
        BuildAST["Build AST Expression<br/>ast->land()"]
        SMTSolver["SMT Solver<br/>tritonCtx.getModel()"]
        Timeout["Solver Timeout<br/>setSolverTimeout()"]
    end
    
    subgraph "Solution Processing"
        ModelProc["Process Model<br/>SolverModel"]
        MemSolution["Memory Solutions<br/>setConcreteMemoryValue()"]
        RegSolution["Register Solutions<br/>setConcreteRegisterValue()"]
        InputObj["Input Object<br/>Input class"]
    end
    
    subgraph "Actions"
        SolveOnly["Solve Formula Only<br/>solve_formula()"]
        NegateInject["Negate & Inject<br/>negate_inject_maybe_restore_solver()"]
        FlagManip["Flag Manipulation<br/>negate_flag_condition()"]
    end
    
    %% Flow
    PathConstr --> BuildAST
    UserConstr --> BuildAST
    BranchConstr --> BuildAST
    BuildAST --> SMTSolver
    SMTSolver --> Timeout
    Timeout --> ModelProc
    
    ModelProc --> MemSolution
    ModelProc --> RegSolution
    MemSolution --> InputObj
    RegSolution --> InputObj
    
    SolveOnly --> BuildAST
    NegateInject --> BuildAST
    NegateInject --> FlagManip
```

Sources: [src/solver.cpp:9-139](), [src/actions.cpp:865-903]()

### Constraint Building Process

The solver combines multiple constraint sources to build comprehensive logical expressions:

1. **Previous Path Constraints**: All conditions that were taken to reach the current program point
2. **Target Constraint**: The specific condition being solved (typically negated to find alternative paths)  
3. **User Constraints**: Additional constraints defined through the symbolic variable table

```cpp
// From solve_formula() function
auto previousConstraints = ast->equal(ast->bvtrue(), ast->bvtrue());
for (j = 0; j < path_constraint_index; j++) {
    auto predicate = pathConstrains[j].getTakenPredicate();
    previousConstraints = ast->land(previousConstraints, predicate);
}
```

Sources: [src/solver.cpp:25-46]()

### Solution Types and Processing

The solver produces solutions in the form of `Input` objects that contain:

| Component | Type | Purpose |
|-----------|------|---------|
| `memOperand` | `std::vector<triton::arch::MemoryAccess>` | Memory locations to modify |
| `regOperand` | `std::vector<triton::arch::Register>` | Registers to modify |
| `path_constraint_index` | `int` | Associated constraint index |
| `srcAddr`, `dstAddr` | `triton::uint64` | Branch source and destination |

Sources: [src/solver.hpp:9-29]()

## Integration Points

The symbolic engine integrates deeply with both IDA Pro's debugging infrastructure and the Triton symbolic execution framework.

### IDA Pro Integration

The engine hooks into IDA's debugging events through notification callbacks:

```mermaid
graph LR
    subgraph "IDA Debugger Events"
        ProcessStart["dbg_process_start<br/>dbg_process_attach"]
        Trace["dbg_trace"]
        Breakpoint["dbg_bpt"]
        ProcessExit["dbg_process_exit"]
    end
    
    subgraph "Ponce Handlers"
        RestartEngines["triton_restart_engines()"]
        TracerCallback["tracer_callback()"]
        BpHandler["Breakpoint Handler"]
        Cleanup["Engine Cleanup"]
    end
    
    subgraph "Actions Integration"
        ContextMenu["Context Menu<br/>ui_populating_widget_popup"]
        ActionHandlers["Action Handlers<br/>ah_*_t classes"]
        DynamicActions["Dynamic Action Creation<br/>attach_action_solve()"]
    end
    
    ProcessStart --> RestartEngines
    Trace --> TracerCallback
    Breakpoint --> BpHandler
    ProcessExit --> Cleanup
    
    ContextMenu --> ActionHandlers
    ActionHandlers --> DynamicActions
```

Sources: [src/callbacks.cpp:35-48](), [src/callbacks.cpp:258-426](), [src/main.cpp:114-121]()

### Triton Framework Integration

The engine configures Triton for optimal symbolic execution performance:

| Configuration | Setting | Purpose |
|---------------|---------|---------|
| `ONLY_ON_SYMBOLIZED` | `true` | Process only symbolized instructions |
| `PC_TRACKING_SYMBOLIC` | `true` | Track symbolic path constraints only |
| `ALIGNED_MEMORY` | `true` | Ensure proper memory alignment |
| User Optimizations | Configurable | AST optimizations, constant folding, etc. |

Sources: [src/triton_logic.cpp:203-218]()

### Memory and Register Callbacks

The engine provides concrete values to Triton through callback functions:

- `needConcreteMemoryValue_cb()`: Supplies concrete memory values during symbolic execution
- `needConcreteRegisterValue_cb()`: Supplies concrete register values during symbolic execution

These callbacks ensure that Triton has access to current program state from IDA's debugger.

Sources: [src/triton_logic.cpp:194-196](), [src/context.cpp]() (referenced but not provided)

## Key Data Structures

The symbolic engine relies on several critical data structures to maintain state and coordinate operations.

### Runtime Status Management

The `runtime_status_t` structure tracks the current state of symbolic execution:

```cpp
typedef struct runtime_status_t {
    unsigned int total_number_traced_ins;           // Instructions executed
    unsigned int total_number_symbolic_ins;         // Symbolic instructions
    unsigned int total_number_symbolic_conditions;  // Symbolic branches
    Trigger runtimeTrigger;                         // Enable/disable state
    triton::arch::Instruction* last_triton_instruction; // Current instruction
    std::uint64_t tracing_start_time;              // Performance tracking
    thid_t analyzed_thread;                        // Target thread ID
} runtime_status_t;
```

Sources: [src/runtime_status.hpp:22-45]()

### Instruction Information Tracking

The engine maintains detailed information about analyzed instructions:

```cpp
struct instruction_info {
    std::string comment;          // Analysis comments
    std::string snapshot_comment; // Snapshot-related comments  
    bgcolor_t color;             // UI coloring information
};
```

This information is stored in the global `ponce_comments` map, indexed by instruction address.

Sources: [src/globals.hpp:90-96]()

### Configuration Options

The symbolic engine's behavior is controlled through the `cmdOptionStruct`:

| Option | Type | Purpose |
|--------|------|---------|
| `use_symbolic_engine` | `bool` | Enable symbolic execution mode |
| `solver_timeout` | `unsigned int` | SMT solver timeout in seconds |
| `AST_OPTIMIZATIONS` | `bool` | Enable Triton AST optimizations |
| `addCommentsControlledOperands` | `bool` | Add comments for symbolic operands |
| `color_tainted` | `bgcolor_t` | Color for symbolic instructions |

Sources: [src/globals.hpp:50-81]()

The symbolic engine forms the computational core of Ponce's analysis capabilities, providing users with powerful tools for understanding program behavior through symbolic execution and constraint solving.

---

# Page: Taint Engine

# Taint Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/blacklist.md](docs/usage/blacklist.md)
- [docs/usage/enable-disable.md](docs/usage/enable-disable.md)
- [docs/usage/shortcuts.md](docs/usage/shortcuts.md)
- [docs/usage/solve-conditions.md](docs/usage/solve-conditions.md)
- [docs/usage/symbolic-and-taint-engines.md](docs/usage/symbolic-and-taint-engines.md)
- [docs/usage/symbolize-taint-data.md](docs/usage/symbolize-taint-data.md)
- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



The Taint Engine is one of Ponce's two core analysis engines, designed to track data flow and identify which parts of memory and registers are controllable by user input during program execution. This document covers the taint engine's architecture, operations, and integration with the Triton framework.

For information about the symbolic execution engine, see [Symbolic Engine](#4.1). For snapshot management capabilities, see [Snapshot System](#4.3).

## Overview and Purpose

The Taint Engine provides dynamic taint analysis by tracking the propagation of user-controlled data through registers and memory during program execution. Unlike the symbolic engine which maintains full symbolic expressions, the taint engine simply marks data as "tainted" or "untainted", making it faster and more lightweight for analyzing data flow patterns.

The engine is particularly useful for:
- Identifying which functions process user-controlled data
- Tracing input validation and sanitization routines  
- Exploit development and vulnerability analysis
- Understanding data flow without the overhead of full symbolic execution

Sources: [docs/usage/symbolic-and-taint-engines.md:1-20](), [src/globals.hpp:50-82]()

## Engine Architecture

```mermaid
graph TD
    subgraph "Taint Engine Core"
        TaintOps["Taint Operations"]
        TaintTracker["Taint Tracker"]
        TaintProp["Taint Propagation"]
    end
    
    subgraph "User Interface"
        TaintRegAction["taint_symbolize_register"]
        TaintMemAction["taint_symbolize_memory"] 
        TaintUI["Action Handlers"]
    end
    
    subgraph "Triton Integration"
        TritonCtx["tritonCtx"]
        TaintRegister["taintRegister()"]
        TaintMemory["taintMemory()"]
        IsTainted["isTainted() checks"]
    end
    
    subgraph "IDA Integration"
        TracerCallback["tracer_callback"]
        StepTrace["Step Tracing"]
        Comments["Taint Comments"]
        Colors["Taint Coloring"]
    end
    
    subgraph "Configuration"
        UseTaintEngine["use_tainting_engine"]
        TaintModes["TAINT_THROUGH_POINTERS"]
        TaintColors["color_tainted settings"]
    end
    
    TaintUI --> TaintOps
    TaintOps --> TaintRegister
    TaintOps --> TaintMemory
    TaintRegister --> TritonCtx
    TaintMemory --> TritonCtx
    
    TracerCallback --> TaintTracker
    TaintTracker --> IsTainted
    IsTainted --> TritonCtx
    
    TaintProp --> Comments
    TaintProp --> Colors
    
    UseTaintEngine --> TaintOps
    TaintModes --> TritonCtx
    TaintColors --> Colors
```

Sources: [src/actions.cpp:37-302](), [src/triton_logic.cpp:17-154](), [src/globals.hpp:50-82]()

## Taint Operations

### Register Tainting

The `taint_symbolize_register` function handles tainting of CPU registers based on user selection in IDA's interface:

```mermaid
flowchart TD
    UserSelect["User selects register"]
    ValidateReg["str_to_register() validation"]
    StartTracing["start_tainting_or_symbolic_analysis()"]
    SetConcrete["needConcreteRegisterValue_cb()"]
    TaintOp["tritonCtx.taintRegister()"]
    Tritonize["tritonize() processing"]
    
    UserSelect --> ValidateReg
    ValidateReg --> StartTracing
    StartTracing --> SetConcrete
    SetConcrete --> TaintOp
    TaintOp --> Tritonize
```

The register tainting process involves:
1. Validating the selected register name using `str_to_register()`
2. Enabling step tracing if this is the first taint operation
3. Setting the concrete register value via callback
4. Calling `tritonCtx.taintRegister()` to mark the register as tainted
5. Processing the instruction with `tritonize()`

Sources: [src/actions.cpp:37-66](), [src/utils.cpp:47-56]()

### Memory Tainting

Memory tainting supports selection from multiple IDA views including disassembly, hex dump, stack view, and CPU registers view:

```mermaid
flowchart TD
    subgraph "Input Sources"
        DisasmView["BWN_DISASM"]
        HexView["BWN_DUMP"] 
        StackView["BWN_STKVIEW"]
        RegView["BWN_CPUREGS"]
    end
    
    subgraph "Address Resolution"
        GetSelection["Get selection bounds"]
        ResolveAddr["Resolve target address"]
        PromptUser["prompt_window_taint_symbolize()"]
    end
    
    subgraph "Taint Process"
        SetConcrete["Set concrete memory values"]
        TaintLoop["For each byte in range"]
        TaintMem["tritonCtx.taintMemory()"]
        AddComment["Add taint comments"]
    end
    
    DisasmView --> GetSelection
    HexView --> GetSelection
    StackView --> GetSelection
    RegView --> GetSelection
    
    GetSelection --> ResolveAddr
    ResolveAddr --> PromptUser
    PromptUser --> SetConcrete
    SetConcrete --> TaintLoop
    TaintLoop --> TaintMem
    TaintMem --> AddComment
```

The memory tainting implementation handles various widget types and provides a unified interface for marking memory ranges as tainted.

Sources: [src/actions.cpp:136-232](), [src/actions.cpp:234-293]()

## Taint Propagation and Tracking

### Instruction Processing

During program execution, the taint engine tracks tainted data through the `tritonize` function and instruction callbacks:

```mermaid
graph TD
    subgraph "Execution Flow"
        TracerCB["tracer_callback()"]
        TritonizeCall["tritonize()"]
        ProcessInst["tritonCtx.processing()"]
        CheckTainted["tritonInst->isTainted()"]
    end
    
    subgraph "Taint Detection" 
        TaintedRegs["isRegisterTainted()"]
        TaintedMem["isMemoryTainted()"]
        ControlledOps["comment_controlled_operands()"]
    end
    
    subgraph "Visual Feedback"
        TaintComments["Taint instruction comments"]
        TaintColors["color_tainted coloring"]
        BranchColors["color_tainted_condition"]
        FuncRename["rename_tainted_function()"]
    end
    
    TracerCB --> TritonizeCall
    TritonizeCall --> ProcessInst
    ProcessInst --> CheckTainted
    CheckTainted --> TaintedRegs
    CheckTainted --> TaintedMem
    TaintedRegs --> ControlledOps
    TaintedMem --> ControlledOps
    ControlledOps --> TaintComments
    CheckTainted --> TaintColors
    CheckTainted --> BranchColors
    CheckTainted --> FuncRename
```

Sources: [src/triton_logic.cpp:113-138](), [src/utils.cpp:569-612](), [src/callbacks.cpp:56-134]()

### Taint Status Checking

The `comment_controlled_operands` function demonstrates how taint status is checked for instruction operands:

```mermaid
flowchart TD
    InstCheck["Check if instruction is tainted"]
    ReadRegs["Get read registers"]
    ReadMem["Get memory accesses"]
    
    subgraph "Register Analysis"
        RegLoop["For each register"]
        RegTaintCheck["tritonCtx.isRegisterTainted()"]
        RegComment["Add to register comment"]
    end
    
    subgraph "Memory Analysis"  
        MemLoop["For each memory access"]
        MemTaintCheck["tritonCtx.isMemoryTainted()"]
        MemComment["Add to memory comment"]
    end
    
    InstCheck --> ReadRegs
    InstCheck --> ReadMem
    ReadRegs --> RegLoop
    RegLoop --> RegTaintCheck
    RegTaintCheck --> RegComment
    ReadMem --> MemLoop
    MemLoop --> MemTaintCheck
    MemTaintCheck --> MemComment
```

Sources: [src/utils.cpp:569-612]()

## User Interface Actions

### Action Handlers

The taint engine provides IDA action handlers that dynamically update based on the current engine mode:

| Action | Shortcut | Handler Class | Purpose |
|--------|----------|---------------|---------|
| Taint Register | Ctrl+Shift+R | `ah_taint_symbolize_register_t` | Taint selected register |
| Taint Memory | Ctrl+Shift+M | `ah_taint_symbolize_memory_t` | Taint memory range |

The action handlers implement dynamic labeling based on `cmdOptions.use_tainting_engine`:

```mermaid
graph LR
    subgraph "Action Update Logic"
        CheckEngine["Check use_tainting_engine"]
        TaintLabel["Set 'Taint' labels"]
        SymbLabel["Set 'Symbolize' labels"] 
        UpdateUI["Update action tooltips"]
    end
    
    CheckEngine --> TaintLabel
    CheckEngine --> SymbLabel
    TaintLabel --> UpdateUI
    SymbLabel --> UpdateUI
```

Sources: [src/actions.cpp:93-124](), [src/actions.cpp:234-292]()

### Menu Integration

The taint engine integrates with IDA's context menu system through the `ui_callback` function, which populates menus based on the current widget type and engine selection.

Sources: [src/callbacks.cpp:259-426](), [src/main.cpp:72-90]()

## Configuration and Optimization  

### Engine Configuration

The taint engine behavior is controlled through several configuration options in `cmdOptionStruct`:

| Setting | Type | Purpose |
|---------|------|---------|
| `use_tainting_engine` | bool | Enable taint engine mode |
| `color_tainted` | bgcolor_t | Color for tainted instructions |
| `color_tainted_condition` | bgcolor_t | Color for tainted branches |
| `TAINT_THROUGH_POINTERS` | bool | Enable pointer taint propagation |
| `RenameTaintedFunctionNames` | bool | Rename functions processing tainted data |

Sources: [src/globals.hpp:50-82]()

### Triton Mode Configuration

The taint engine leverages specific Triton framework modes configured in `triton_restart_engines()`:

```mermaid
graph TD
    subgraph "Triton Modes"
        TaintPointers["TAINT_THROUGH_POINTERS"]
        OnlySymbolized["ONLY_ON_SYMBOLIZED"] 
        AlignedMem["ALIGNED_MEMORY"]
        PCTracking["PC_TRACKING_SYMBOLIC"]
    end
    
    subgraph "Configuration Source"
        UserConfig["cmdOptions settings"]
        HardcodedModes["Always-on modes"]
    end
    
    UserConfig --> TaintPointers
    HardcodedModes --> OnlySymbolized
    HardcodedModes --> AlignedMem  
    HardcodedModes --> PCTracking
```

Sources: [src/triton_logic.cpp:184-230]()

## Integration with Triton Framework

### Core Triton API Usage

The taint engine primarily uses these Triton framework APIs:

| API Function | Purpose | Usage Location |
|--------------|---------|----------------|
| `tritonCtx.taintRegister()` | Mark register as tainted | [src/actions.cpp:56]() |
| `tritonCtx.taintMemory()` | Mark memory as tainted | [src/actions.cpp:213]() |
| `tritonCtx.isRegisterTainted()` | Check register taint status | [src/utils.cpp:589]() |
| `tritonCtx.isMemoryTainted()` | Check memory taint status | [src/utils.cpp:599]() |
| `tritonInst->isTainted()` | Check instruction taint status | [src/triton_logic.cpp:113]() |

### Callback Integration

The taint engine integrates with Triton's callback system for concrete value resolution:

```mermaid
graph TD
    subgraph "Triton Callbacks"
        MemCallback["needConcreteMemoryValue_cb"]
        RegCallback["needConcreteRegisterValue_cb"]
    end
    
    subgraph "IDA Integration"
        ReadMem["IDA memory reading"]
        ReadReg["IDA register reading"]
    end
    
    subgraph "Taint Operations"
        TaintReg["Taint register operation"]
        TaintMem["Taint memory operation"]
    end
    
    TaintReg --> RegCallback
    TaintMem --> MemCallback
    RegCallback --> ReadReg
    MemCallback --> ReadMem
```

Sources: [src/triton_logic.cpp:194-196](), [src/actions.cpp:53](), [src/actions.cpp:208]()

---

# Page: Snapshot System

# Snapshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context.cpp](src/context.cpp)
- [src/globals.cpp](src/globals.cpp)
- [src/snapshot.cpp](src/snapshot.cpp)
- [src/snapshot.hpp](src/snapshot.hpp)
- [src/utils.hpp](src/utils.hpp)

</details>



The Snapshot System provides state capture and restoration capabilities for Ponce, enabling users to save the complete execution state at any point during analysis and restore it later. This system captures Triton engine states, CPU registers, memory modifications, and Ponce runtime configuration to support advanced analysis workflows like path exploration and constraint solving from saved states.

For information about the symbolic and taint engines that are captured in snapshots, see [Symbolic Engine](#4.1) and [Taint Engine](#4.2).

## Overview

The snapshot system is implemented through the `Snapshot` class and provides a comprehensive state management mechanism that integrates with IDA Pro's debugger, Triton's symbolic execution framework, and Ponce's analysis engines. The system tracks all modifications made after a snapshot is taken and can restore the complete execution context.

**Core Snapshot Architecture**

```mermaid
graph TB
    subgraph "Snapshot Class"
        SnapshotObj["Snapshot"]
        TakeSnapshot["takeSnapshot()"]
        RestoreSnapshot["restoreSnapshot()"]
        AddModification["addModification()"]
        ResetEngine["resetEngine()"]
    end
    
    subgraph "State Components"
        MemoryMods["memory<br/>std::map<ea_t, char>"]
        SymEngine["snapshotSymEngine<br/>SymbolicEngine*"]
        TaintEngine["snapshotTaintEngine<br/>TaintEngine*"]
        AstContext["astCtx<br/>AstContext*"]
        CPUStates["CPU State Objects<br/>cpu_x8664, cpu_x86, etc."]
        IDAContext["IDAContext<br/>std::map<string, uint512>"]
        RuntimeStatus["saved_ponce_runtime_status<br/>runtime_status_t"]
    end
    
    subgraph "Status Flags"
        Locked["locked<br/>bool"]
        SnapshotTaken["snapshotTaken<br/>bool"]
        MustRestore["mustBeRestore<br/>bool"]
    end
    
    TakeSnapshot --> SymEngine
    TakeSnapshot --> TaintEngine
    TakeSnapshot --> AstContext
    TakeSnapshot --> CPUStates
    TakeSnapshot --> IDAContext
    TakeSnapshot --> RuntimeStatus
    
    RestoreSnapshot --> MemoryMods
    RestoreSnapshot --> SymEngine
    RestoreSnapshot --> TaintEngine
    RestoreSnapshot --> CPUStates
    RestoreSnapshot --> IDAContext
    
    AddModification --> MemoryMods
    ResetEngine --> SymEngine
    ResetEngine --> TaintEngine
```

Sources: [src/snapshot.hpp:29-119](), [src/snapshot.cpp:16-197]()

## Core Components

### Snapshot Class

The `Snapshot` class in [src/snapshot.hpp]() serves as the central component for state management. It maintains separate storage for different types of execution state and provides methods for capturing and restoring complete system state.

| Component | Type | Purpose |
|-----------|------|---------|
| `memory` | `std::map<ea_t, char>` | Tracks memory modifications after snapshot |
| `snapshotSymEngine` | `SymbolicEngine*` | Stores symbolic engine state |
| `snapshotTaintEngine` | `TaintEngine*` | Stores taint engine state |
| `astCtx` | `AstContext*` | Stores AST context |
| `IDAContext` | `std::map<std::string, triton::uint512>` | Stores IDA register values |
| `saved_ponce_runtime_status` | `runtime_status_t` | Stores Ponce runtime configuration |

Sources: [src/snapshot.hpp:34-78]()

### Global Snapshot Instance

The system uses a single global snapshot instance declared in [src/globals.cpp:31]():

```cpp
Snapshot snapshot = Snapshot();
```

This global instance is accessed throughout the codebase to manage snapshot operations during analysis execution.

Sources: [src/globals.cpp:30-31]()

## Snapshot Lifecycle

The snapshot system follows a well-defined lifecycle for capturing and managing execution state:

**Snapshot Lifecycle Flow**

```mermaid
stateDiagram-v2
    [*] --> Locked: "Constructor"
    Locked --> Unlocked: "takeSnapshot()"
    Unlocked --> TrackingModifications: "Memory writes detected"
    TrackingModifications --> TrackingModifications: "addModification()"
    TrackingModifications --> Restoring: "restoreSnapshot()"
    Restoring --> Locked: "Restoration complete"
    Unlocked --> Reset: "resetEngine()"
    TrackingModifications --> Reset: "resetEngine()"
    Reset --> [*]: "Clear all state"
    
    note right of Unlocked: "snapshotTaken = true<br/>locked = false"
    note right of TrackingModifications: "Memory modifications<br/>stored in memory map"
    note right of Restoring: "All state components<br/>restored to snapshot values"
```

Sources: [src/snapshot.cpp:41-89](), [src/snapshot.cpp:97-149](), [src/snapshot.cpp:159-178]()

### Taking a Snapshot

The `takeSnapshot()` method captures the complete execution state in multiple steps:

1. **Unlock Engine**: Sets `locked = false` and `snapshotTaken = true`
2. **Save Symbolic Engine**: Creates copy of Triton's symbolic engine state
3. **Save Taint Engine**: Creates copy of Triton's taint engine state  
4. **Save AST Context**: Preserves abstract syntax tree context
5. **Save CPU State**: Architecture-specific CPU state preservation
6. **Save IDA Registers**: Captures current register values from IDA debugger
7. **Save Runtime Status**: Preserves Ponce plugin runtime configuration

Sources: [src/snapshot.cpp:41-89]()

### Restoring a Snapshot

The `restoreSnapshot()` method restores all captured state components:

1. **Restore Memory**: Applies all tracked memory modifications back to original values
2. **Restore Engines**: Restores symbolic and taint engine states
3. **Restore AST Context**: Restores abstract syntax tree context
4. **Restore CPU State**: Architecture-specific CPU state restoration
5. **Restore IDA Registers**: Sets IDA debugger registers to snapshot values
6. **Restore Runtime Status**: Restores Ponce plugin configuration
7. **Clear Last Instruction**: Prevents double-free of instruction pointers

Sources: [src/snapshot.cpp:97-149]()

## State Management

### Memory Modification Tracking

The snapshot system tracks all memory modifications that occur after a snapshot is taken through the `addModification()` method:

```cpp
void addModification(ea_t mem, char byte)
```

This method stores the original byte value at each modified memory location, enabling complete restoration of memory state during snapshot restoration.

**Memory Modification Tracking**

```mermaid
sequenceDiagram
    participant "Debug Event" as DE
    participant "Snapshot" as S
    participant "Memory Map" as MM
    
    DE->>S: "addModification(ea_t, char)"
    S->>S: "Check if locked == false"
    S->>MM: "Check if address exists"
    Note over MM: "Only store original value<br/>if not already tracked"
    MM-->>S: "Address not found"
    S->>MM: "Store original byte value"
    
    Note over S,MM: "During restore, original<br/>values are written back"
```

Sources: [src/snapshot.cpp:34-37]()

### Architecture Support

The snapshot system supports multiple CPU architectures through architecture-specific state preservation:

| Architecture | CPU Class | Snapshot Member |
|--------------|-----------|-----------------|
| x86_64 | `triton::arch::x86::x8664Cpu` | `cpu_x8664` |
| x86 | `triton::arch::x86::x86Cpu` | `cpu_x86` |
| AArch64 | `triton::arch::arm::aarch64::AArch64Cpu` | `cpu_AArch64` |
| ARM32 | `triton::arch::arm::arm32::Arm32Cpu` | `cpu_Arm32` |

The architecture-specific preservation occurs in both `takeSnapshot()` and `restoreSnapshot()` methods using switch statements based on `tritonCtx.getArchitecture()`.

Sources: [src/snapshot.cpp:58-74](), [src/snapshot.cpp:115-131]()

## Integration with Analysis Systems

### Triton Framework Integration

The snapshot system deeply integrates with Triton's execution engines by preserving their complete internal state:

**Triton Engine State Preservation**

```mermaid
graph LR
    subgraph "Triton Context"
        TritonCtx["tritonCtx"]
        SymEng["getSymbolicEngine()"]
        TaintEng["getTaintEngine()"]
        AstCtx["getAstContext()"]
        CPUInst["getCpuInstance()"]
    end
    
    subgraph "Snapshot Storage"
        SnapSymEng["snapshotSymEngine"]
        SnapTaintEng["snapshotTaintEngine"]
        SnapAstCtx["astCtx"]
        SnapCPU["cpu_x8664/cpu_x86/etc"]
    end
    
    SymEng -->|"Copy constructor"| SnapSymEng
    TaintEng -->|"Copy constructor"| SnapTaintEng
    AstCtx -->|"Copy constructor"| SnapAstCtx
    CPUInst -->|"Architecture-specific copy"| SnapCPU
    
    SnapSymEng -.->|"Restore via assignment"| SymEng
    SnapTaintEng -.->|"Restore via assignment"| TaintEng
    SnapAstCtx -.->|"Restore via assignment"| AstCtx
    SnapCPU -.->|"Architecture-specific restore"| CPUInst
```

Sources: [src/snapshot.cpp:47-54](), [src/snapshot.cpp:106-112]()

### IDA Pro Integration

The snapshot system synchronizes with IDA Pro's debugger context by capturing and restoring register values using IDA's register access APIs:

- **Capture**: Uses `get_reg_val()` to read current register values
- **Restore**: Uses `set_reg_val()` to restore register values
- **Register Iteration**: Processes all registers returned by `tritonCtx.getAllRegisters()`

Sources: [src/snapshot.cpp:77-85](), [src/snapshot.cpp:138-141]()

### Runtime Status Preservation

The snapshot system preserves Ponce's runtime configuration through the `ponce_runtime_status` global variable, ensuring that analysis engine states, triggers, and configuration options are maintained across snapshot operations.

Sources: [src/snapshot.cpp:88](), [src/snapshot.cpp:144]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/misc/debugging.md](docs/misc/debugging.md)
- [src/actions.cpp](src/actions.cpp)
- [src/actions.hpp](src/actions.hpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/formConfiguration.cpp](src/formConfiguration.cpp)
- [src/formConfiguration.hpp](src/formConfiguration.hpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



This document covers Ponce's user interface components, including the action system, configuration dialogs, context menus, and visual feedback mechanisms. The interface integrates seamlessly with IDA Pro's existing UI framework to provide symbolic execution and taint analysis capabilities.

For information about the underlying analysis engines that power these UI components, see [Analysis Engines](#4). For details about Ponce's core architecture and plugin lifecycle, see [Core Architecture](#3).

## Overview

Ponce's user interface is built on IDA Pro's action framework and provides multiple interaction methods:

- **Keyboard shortcuts** for quick access to core functionality
- **Context-sensitive popup menus** that adapt based on the current view and selection
- **Configuration dialogs** for customizing analysis settings
- **Visual feedback** through comments and color coding
- **Symbolic variable management** via a dedicated chooser interface

The UI supports different IDA Pro views including disassembly, CPU registers, memory dumps, and stack views, with actions automatically enabled or disabled based on context.

## Action System Architecture

The core of Ponce's UI is built around IDA's action system, which provides a unified way to handle user interactions across different views.

```mermaid
graph TD
    subgraph "IDA Pro Views"
        DisasmView["BWN_DISASM<br/>Disassembly View"]
        CPURegsView["BWN_CPUREGS<br/>CPU Registers View"]
        DumpView["BWN_DUMP<br/>Memory Dump View"]
        StackView["BWN_STKVIEW<br/>Stack View"]
        ChooserView["BWN_CHOOSER<br/>Chooser Views"]
    end
    
    subgraph "Action Handlers"
        TaintRegHandler["ah_taint_symbolize_register"]
        TaintMemHandler["ah_taint_symbolize_memory"]
        SnapshotHandler["ah_create_snapshot"]
        ConfigHandler["ah_show_config"]
        TracingHandler["ah_enable_disable_tracing"]
        SolverHandler["ah_solve_formula_sub"]
    end
    
    subgraph "Action Descriptors"
        TaintRegAction["action_IDA_taint_symbolize_register"]
        TaintMemAction["action_IDA_taint_symbolize_memory"]
        SnapshotAction["action_IDA_createSnapshot"]
        ConfigAction["action_IDA_show_config"]
        TracingAction["action_IDA_enable_disable_tracing"]
        SolverAction["action_IDA_solve_formula_sub"]
    end
    
    subgraph "Core Functions"
        TaintSymFunc["taint_symbolize_register()"]
        PromptFunc["prompt_conf_window()"]
        TritonizeFunc["tritonize()"]
        SolveFunc["solve_formula()"]
    end
    
    DisasmView --> TaintRegHandler
    CPURegsView --> TaintRegHandler
    DumpView --> TaintMemHandler
    StackView --> TaintMemHandler
    
    TaintRegHandler --> TaintRegAction
    TaintMemHandler --> TaintMemAction
    SnapshotHandler --> SnapshotAction
    ConfigHandler --> ConfigAction
    TracingHandler --> TracingAction
    SolverHandler --> SolverAction
    
    TaintRegAction --> TaintSymFunc
    ConfigAction --> PromptFunc
    TracingAction --> TritonizeFunc
    SolverAction --> SolveFunc
```

Sources: [src/actions.cpp:69-124](), [src/actions.hpp:15-28](), [src/callbacks.cpp:261-426]()

## Core Actions and Shortcuts

Ponce provides a comprehensive set of actions accessible via keyboard shortcuts and context menus:

| Action | Shortcut | Handler | Description |
|--------|----------|---------|-------------|
| Taint/Symbolize Register | `Ctrl+Shift+R` | `ah_taint_symbolize_register` | Mark selected register as tainted or symbolic |
| Taint/Symbolize Memory | `Ctrl+Shift+M` | `ah_taint_symbolize_memory` | Mark selected memory region as tainted or symbolic |
| Create Snapshot | `Ctrl+Shift+C` | `ah_create_snapshot` | Take execution state snapshot |
| Restore Snapshot | `Ctrl+Shift+S` | `ah_restore_snapshot` | Restore execution state |
| Delete Snapshot | `Ctrl+Shift+D` | `ah_delete_snapshot` | Remove existing snapshot |
| Show Configuration | `Ctrl+Shift+P` | `ah_show_config` | Open configuration dialog |
| Show Variables | `Ctrl+Shift+Z` | `ah_show_symbolicVars_Window` | Open symbolic variable table |
| Enable/Disable Tracing | `Ctrl+Shift+E` | `ah_enable_disable_tracing` | Toggle Ponce analysis |
| Negate & Inject | - | `ah_negate_and_inject` | Solve and inject alternative path |
| Unload Plugin | `Ctrl+Shift+U` | `ah_unload` | Terminate Ponce |

### Action State Management

Actions are dynamically enabled or disabled based on:
- **Debugger state**: Most actions require an active debugging session
- **Selection context**: Register/memory actions depend on valid selections
- **Engine mode**: Some actions are specific to symbolic vs. taint analysis
- **Snapshot state**: Restore actions require an existing snapshot

Sources: [src/actions.cpp:37-1165](), [src/actions.hpp:30-60]()

## Context Menu System

Ponce implements dynamic context menus that adapt based on the current view and analysis state:

```mermaid
graph TD
    subgraph "UI Callback System"
        UICallback["ui_callback()"]
        PopulateMenu["ui_populating_widget_popup"]
        AttachAction["attach_action_to_popup()"]
    end
    
    subgraph "Menu Population Logic"
        ViewTypeCheck["get_widget_type()"]
        EngineCheck["cmdOptions.use_tainting_engine"]
        PathConstraints["tritonCtx.getPathConstraints()"]
        SymbolicCheck["tritonInst->isSymbolized()"]
    end
    
    subgraph "Dynamic SMT Menus"
        SingleBranch["Single Formula Menu"]
        MultipleBranch["Multiple Formula Submenus"]
        ChooseIndex["Choose Index Menu"]
    end
    
    subgraph "Action Categories"
        TaintSymbolic["Taint/Symbolic Actions"]
        SMTSolver["SMT Solver Actions"]
        Snapshots["Snapshot Actions"]
        Configuration["Configuration Actions"]
    end
    
    UICallback --> PopulateMenu
    PopulateMenu --> ViewTypeCheck
    ViewTypeCheck --> EngineCheck
    EngineCheck --> PathConstraints
    PathConstraints --> SymbolicCheck
    
    SymbolicCheck --> SingleBranch
    SymbolicCheck --> MultipleBranch
    SymbolicCheck --> ChooseIndex
    
    AttachAction --> TaintSymbolic
    AttachAction --> SMTSolver
    AttachAction --> Snapshots
    AttachAction --> Configuration
```

### SMT Solver Menu Generation

The context menu system dynamically creates SMT solver options based on path constraints:

- **Single branch**: Direct "Solve formula to take ADDRESS" option
- **Multiple branches**: Submenu with "Hit N, taken -> ADDRESS" entries  
- **Many branches**: First two + "Choose index" + last two entries

Sources: [src/callbacks.cpp:259-426](), [src/actions.cpp:207-255]()

## Configuration Interface

The configuration dialog (`formConfiguration.cpp`) provides a comprehensive settings interface:

```mermaid
graph TD
    subgraph "Configuration Form"
        FormPrompt["prompt_conf_window()"]
        FormCallback["modcb()"]
        FormValidation["Form Validation"]
    end
    
    subgraph "Engine Selection"
        SymbolicEngine["Symbolic Engine Radio"]
        TaintEngine["Taint Engine Radio"]
        EngineLogic["Engine-specific Options"]
    end
    
    subgraph "Optimization Settings"
        ASTOpt["AST_OPTIMIZATIONS"]
        ConstFold["CONSTANT_FOLDING"]
        UndefinedRegs["CONCRETIZE_UNDEFINED_REGISTERS"]
        IndexRot["SYMBOLIZE_INDEX_ROTATION"]
        TaintPointers["TAINT_THROUGH_POINTERS"]
    end
    
    subgraph "Visual Settings"
        ColorTainted["color_tainted"]
        ColorCondition["color_tainted_condition"]
        ColorExecuted["color_executed_instruction"]
        Comments["Comment Options"]
    end
    
    subgraph "Runtime Limits"
        TimeLimit["limitTime"]
        InstructionLimit["limitInstructionsTracingMode"]
        SolverTimeout["solver_timeout"]
    end
    
    FormPrompt --> FormCallback
    FormCallback --> EngineLogic
    FormValidation --> ASTOpt
    FormValidation --> ConstFold
    FormValidation --> UndefinedRegs
    FormValidation --> IndexRot
    FormValidation --> TaintPointers
    
    EngineLogic --> ColorTainted
    EngineLogic --> ColorCondition
    EngineLogic --> ColorExecuted
    EngineLogic --> Comments
    
    FormValidation --> TimeLimit
    FormValidation --> InstructionLimit
    FormValidation --> SolverTimeout
```

### Configuration Options

The dialog includes several categories of settings:

**Engine Selection**:
- Symbolic execution engine for constraint solving
- Taint analysis engine for data flow tracking

**Triton Optimizations**:
- `AST_OPTIMIZATIONS`: Classical arithmetic optimizations
- `CONSTANT_FOLDING`: Constant folding for non-symbolic ASTs
- `CONCRETIZE_UNDEFINED_REGISTERS`: Handle undefined register states
- `SYMBOLIZE_INDEX_ROTATION`: Symbolize rotation operations

**Visual Feedback**:
- Color coding for tainted/symbolic instructions and conditions
- Comment generation options
- Function renaming for tainted functions

Sources: [src/formConfiguration.cpp:73-205](), [src/formConfiguration.hpp:20-55]()

## Symbolic Variable Management

The symbolic variable chooser interface provides management capabilities for symbolic variables:

```mermaid
graph TD
    subgraph "Variable Table Interface"
        TableChooser["ponce_table_chooser_t"]
        ShowWindow["ah_show_symbolicVars_Window"]
        RefreshTable["refresh_chooser()"]
    end
    
    subgraph "Table Operations"
        AddConstraint["ah_action_chooser_add_constrain"]
        AddComment["ah_action_chooser_comment"]
        ConstraintDialog["ask_constrain()"]
    end
    
    subgraph "Constraint Management"
        ConstraintMap["ponce_table_chooser->constrains"]
        ASTNodes["triton::ast::SharedAbstractNode"]
        VariableNodes["ast->getVariableNode()"]
    end
    
    subgraph "User Interactions"
        SetLimits["Upper/Lower Limit Input"]
        CommentInput["Comment Input Dialog"]
        SelectionHandling["Multi-selection Support"]
    end
    
    ShowWindow --> TableChooser
    TableChooser --> RefreshTable
    TableChooser --> AddConstraint
    TableChooser --> AddComment
    
    AddConstraint --> ConstraintDialog
    AddConstraint --> ConstraintMap
    ConstraintMap --> ASTNodes
    ASTNodes --> VariableNodes
    
    ConstraintDialog --> SetLimits
    AddComment --> CommentInput
    AddConstraint --> SelectionHandling
```

### Variable Table Features

The symbolic variable table supports:

- **Constraint addition**: Set upper/lower bounds on symbolic variables
- **Comment management**: Add descriptive comments to variables
- **Multi-selection**: Batch operations on multiple variables
- **Real-time updates**: Automatic refresh during analysis

Sources: [src/actions.cpp:610-747](), [src/globals.hpp:15-16]()

## Visual Feedback System

Ponce provides rich visual feedback through IDA's commenting and coloring systems:

### Color Coding

| Element | Purpose | Configuration |
|---------|---------|---------------|
| Executed Instructions | Mark traced instructions | `color_executed_instruction` |
| Tainted/Symbolic Instructions | Highlight controlled data | `color_tainted` |
| Symbolic Conditions | Mark decision points | `color_tainted_condition` |
| Snapshots | Mark snapshot locations | Fixed: `0x00FFFF` |

### Comment System

Ponce automatically generates comments for:

- **Controlled operands**: Register and memory operands under user control
- **Symbolic expressions**: AST representations of symbolic computations  
- **Tainted branches**: Decision points with user-controlled conditions
- **Snapshots**: Execution state capture points

The comment system tracks all Ponce-generated annotations for cleanup when the plugin is unloaded.

Sources: [src/utils.cpp:504-612](), [src/triton_logic.cpp:98-138]()

---

# Page: Actions and Shortcuts

# Actions and Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/examples/negate-and-inject.md](docs/examples/negate-and-inject.md)
- [docs/examples/negate-inject-and-restore.md](docs/examples/negate-inject-and-restore.md)
- [docs/examples/symbolic-engine.md](docs/examples/symbolic-engine.md)
- [docs/examples/taint-engine.md](docs/examples/taint-engine.md)
- [docs/misc/port.md](docs/misc/port.md)
- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



This document provides a comprehensive reference for all available actions and keyboard shortcuts in Ponce, including their implementation and context-sensitive behavior. It covers the action registration system, dynamic menu population, and the relationship between user interactions and symbolic execution operations.

For information about the symbolic variable management interface that these actions operate on, see [Symbolic Variable Management](#5.2). For configuring action behavior and engine settings, see [Configuration](#2.2).

## Action System Overview

Ponce implements a comprehensive action system built on IDA Pro's native action framework. The system provides both keyboard shortcuts and context-sensitive menu items that adapt based on the current view, selected content, and analysis engine state.

```mermaid
graph TD
    User["User Input"] --> Shortcut["Keyboard Shortcut"]
    User --> ContextMenu["Right-click Context Menu"]
    User --> MainMenu["Main Menu"]
    
    Shortcut --> ActionHandler["Action Handler"]
    ContextMenu --> ActionHandler
    MainMenu --> ActionHandler
    
    ActionHandler --> EngineCheck["Engine State Check"]
    EngineCheck --> TaintEngine["Taint Engine Operations"]
    EngineCheck --> SymbolicEngine["Symbolic Engine Operations"]
    
    TaintEngine --> TritonAPI["Triton Framework API"]
    SymbolicEngine --> TritonAPI
    
    TritonAPI --> MemoryManip["Memory/Register Manipulation"]
    TritonAPI --> SMTSolver["SMT Constraint Solving"]
    
    ActionHandler --> UIUpdate["UI Updates"]
    UIUpdate --> Comments["Code Comments"]
    UIUpdate --> Colors["Instruction Coloring"]
    UIUpdate --> StatusBar["Status Messages"]
```

**Action Handler Architecture**

Sources: [src/actions.cpp:69-124](), [src/main.cpp:92-107]()

## Core Actions and Shortcuts

### Analysis Control Actions

| Action | Shortcut | Description |
|--------|----------|-------------|
| Enable/Disable Tracing | `Ctrl+Shift+E` | Toggles Ponce analysis on/off |
| Show Configuration | `Ctrl+Shift+P` | Opens the configuration dialog |
| Show Symbolic Variables | `Ctrl+Shift+Z` | Opens the symbolic variable table |
| Unload Plugin | `Ctrl+Shift+U` | Unloads Ponce from IDA |
| Clean Comments & Colors | `Ctrl+Shift+U` | Removes all Ponce annotations |

### Data Marking Actions

| Action | Shortcut | Context | Description |
|--------|----------|---------|-------------|
| Taint/Symbolize Register | `Ctrl+Shift+R` | Register selection | Marks register as tainted/symbolic |
| Taint/Symbolize Memory | `Ctrl+Shift+M` | Memory selection | Marks memory range as tainted/symbolic |

### Snapshot Management Actions

| Action | Shortcut | Context | Description |
|--------|----------|---------|-------------|
| Create Snapshot | `Ctrl+Shift+C` | Debugging active | Creates execution state snapshot |
| Restore Snapshot | `Ctrl+Shift+S` | Snapshot exists | Restores saved execution state |
| Delete Snapshot | `Ctrl+Shift+D` | Snapshot exists | Removes current snapshot |

### SMT Solving Actions

| Action | Shortcut | Context | Description |
|--------|----------|---------|-------------|
| Negate & Inject | None | Symbolic branch | Negates condition and injects solution |
| Negate, Inject & Restore | `Ctrl+Shift+I` | Symbolic branch + snapshot | Negates, injects, then restores snapshot |
| Solve Formula | Dynamic | Symbolic condition | Solves specific path constraints |

### Variable Management Actions

| Action | Shortcut | Context | Description |
|--------|----------|---------|-------------|
| Set Constraint | `Alt+Shift+5` | Symbolic variable selected | Adds constraint to variable |
| Set Comment | `Alt+Shift+4` | Variable selected | Adds comment to variable |

Sources: [src/actions.cpp:128-135](), [src/actions.cpp:366-372](), [src/actions.cpp:470-476]()

## Context-Sensitive Action System

Ponce implements a sophisticated context-aware menu system that dynamically populates actions based on the current IDA view, selected content, and analysis state.

```mermaid
graph TD
    UICallback["ui_populating_widget_popup"] --> ViewType["Determine Widget Type"]
    
    ViewType --> DisasmView["BWN_DISASM<br/>Disassembly View"]
    ViewType --> HexView["BWN_DUMP<br/>Hex Dump View"]
    ViewType --> StackView["BWN_STKVIEW<br/>Stack View"]
    ViewType --> RegView["BWN_CPUREGS<br/>Register View"]
    
    DisasmView --> CheckSelection["Check Text Selection"]
    CheckSelection --> RegHighlight["Register Highlighted"]
    CheckSelection --> AddrSelection["Address Range Selected"]
    CheckSelection --> SymbolicBranch["Symbolic Branch Analysis"]
    
    RegHighlight --> ValidateReg["str_to_register()"]
    ValidateReg --> RegActions["Register Actions"]
    
    AddrSelection --> MemActions["Memory Actions"]
    
    SymbolicBranch --> PathConstraints["Analyze Path Constraints"]
    PathConstraints --> SolveMenus["Dynamic Solve Menus"]
    
    HexView --> MemActions
    StackView --> StackMemActions["Stack Memory Actions"]
    RegView --> DirectRegActions["Direct Register Actions"]
```

**Dynamic Menu Population Flow**

### View-Specific Action Availability

The action system adapts menu contents based on the active IDA view:

- **Disassembly View**: Full action set, dynamic SMT solving menus
- **Hex Dump View**: Memory marking and solving actions
- **Stack View**: Stack-specific memory actions
- **Register View**: Direct register manipulation actions

Sources: [src/callbacks.cpp:265-416]()

## Action Implementation Architecture

### Action Handler Pattern

Each action in Ponce follows a consistent handler pattern implementing IDA's `action_handler_t` interface:

```mermaid
graph TD
    ActionDesc["action_desc_t<br/>Action Descriptor"] --> ActionHandler["action_handler_t<br/>Implementation"]
    
    ActionHandler --> Activate["activate()<br/>Execute Action"]
    ActionHandler --> Update["update()<br/>Dynamic State"]
    
    Activate --> StateCheck["Check Prerequisites"]
    StateCheck --> EngineOps["Engine Operations"]
    StateCheck --> ErrorReturn["Return Error"]
    
    EngineOps --> TritonCall["Triton API Calls"]
    TritonCall --> UIUpdate["Update UI"]
    UIUpdate --> TimerReset["Reset Tracer Timer"]
    
    Update --> ContextAnalysis["Analyze Context"]
    ContextAnalysis --> LabelUpdate["Update Action Label"]
    ContextAnalysis --> StateReturn["Return Action State"]
    
    StateReturn --> EnableAction["AST_ENABLE"]
    StateReturn --> DisableAction["AST_DISABLE"]
    StateReturn --> AlwaysEnable["AST_ENABLE_ALWAYS"]
```

**Action Handler Lifecycle**

### Engine State Integration

Actions are tightly integrated with the symbolic and taint engines, adapting their behavior based on the current engine configuration:

```mermaid
graph LR
    ActionTrigger["Action Triggered"] --> EngineCheck["Check Active Engine"]
    
    EngineCheck --> TaintMode["cmdOptions.use_tainting_engine"]
    EngineCheck --> SymbolicMode["cmdOptions.use_symbolic_engine"]
    
    TaintMode --> TaintOps["tritonCtx.taintRegister()<br/>tritonCtx.taintMemory()"]
    SymbolicMode --> SymbolicOps["tritonCtx.symbolizeRegister()<br/>tritonCtx.symbolizeMemory()"]
    
    TaintOps --> Analysis["start_tainting_or_symbolic_analysis()"]
    SymbolicOps --> Analysis
    
    Analysis --> Tritonize["tritonize(pc)"]
    Tritonize --> UIFeedback["Comments & Colors"]
```

**Engine-Specific Action Behavior**

Sources: [src/actions.cpp:37-66](), [src/actions.cpp:136-232]()

## Dynamic SMT Solving Menus

One of Ponce's most sophisticated features is the dynamic population of SMT solving menus based on symbolic branch analysis:

### Path Constraint Analysis

When a symbolic branch is encountered, Ponce analyzes all possible path constraints and creates context-specific solving options:

```mermaid
graph TD
    SymbolicBranch["Symbolic Branch Detected"] --> CountConstraints["Count Non-taken Branches"]
    
    CountConstraints --> ZeroBranches["0 Non-taken"]
    CountConstraints --> OneBranch["1 Non-taken"]
    CountConstraints --> MultipleBranches["Multiple Non-taken"]
    CountConstraints --> ManyBranches[">5 Non-taken"]
    
    ZeroBranches --> DisabledMenu["Disabled 'Solve Formula' Menu"]
    OneBranch --> SingleSolve["Direct Solve Menu<br/>with Target Address"]
    MultipleBranches --> SubmenuList["Submenu for Each Branch"]
    ManyBranches --> TruncatedMenu["First 2 + ... + Last 2<br/>+ Choose Index Option"]
    
    SingleSolve --> MenuAction["attach_action_solve(mode=0)"]
    SubmenuList --> MenuAction2["attach_action_solve(mode=1)"]
    TruncatedMenu --> MenuAction3["attach_action_solve(mode=2)"]
```

**Dynamic Solve Menu Generation**

### Solve Menu Implementation

The system creates unique action descriptors for each possible branch target:

- **Single Branch**: Direct "Solve formula to take ADDRESS" menu
- **Multiple Branches**: "Hit N, taken -> ADDRESS" submenus  
- **Many Branches**: Truncated list with manual index selection

Sources: [src/callbacks.cpp:311-415](), [src/actions.cpp:865-922]()

## Action Registration and Lifecycle

### Plugin Initialization

Actions are registered during plugin startup through a systematic process:

```mermaid
graph TD
    PluginInit["Plugin Initialization"] --> SetArchitecture["ponce_set_triton_architecture()"]
    SetArchitecture --> ConfigureLabels["Configure Engine-specific Labels"]
    
    ConfigureLabels --> TaintLabels["Taint Engine Labels"]
    ConfigureLabels --> SymbolicLabels["Symbolic Engine Labels"]
    
    TaintLabels --> RegisterLoop["Action Registration Loop"]
    SymbolicLabels --> RegisterLoop
    
    RegisterLoop --> RegisterAction["register_action()"]
    RegisterAction --> AttachToMenu["attach_action_to_menu()"]
    
    AttachToMenu --> HookCallbacks["Hook UI/DBG Callbacks"]
    HookCallbacks --> ReadyState["Plugin Ready"]
```

**Action Registration Process**

### Menu Structure

Ponce organizes actions into logical menu hierarchies:

- **Edit/Ponce/**: Main plugin actions (config, variables, unload)
- **Context Menus**: Dynamic, view-specific actions
- **SMT Solver/**: Constraint solving operations

Sources: [src/main.cpp:54-126](), [src/main.cpp:173-198]()

## Error Handling and State Validation

### Prerequisites and Guards

Each action implements robust state validation:

```mermaid
graph TD
    ActionActivate["Action Activate"] --> DebuggerCheck["is_debugger_on()"]
    DebuggerCheck --> SnapshotCheck["snapshot.exists()"]
    DebuggerCheck --> EngineCheck["runtimeTrigger.getState()"]
    
    SnapshotCheck --> ValidState["Prerequisites Met"]
    EngineCheck --> ValidState
    
    ValidState --> ExecuteAction["Perform Action"]
    ValidState --> InvalidState["Return Error/Disable"]
    
    ExecuteAction --> UpdateTimer["Reset Tracer Timer"]
    UpdateTimer --> ReturnSuccess["Return 0"]
```

**Action State Validation**

Common validation patterns include:
- Debugger availability checks
- Engine state verification  
- Snapshot existence validation
- Context appropriateness checks

Sources: [src/actions.cpp:459-466](), [src/actions.cpp:490-497](), [src/actions.cpp:835-851]()

---

# Page: Symbolic Variable Management

# Symbolic Variable Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ponce_hexrays.cpp](src/ponce_hexrays.cpp)
- [src/ponce_hexrays.hpp](src/ponce_hexrays.hpp)
- [src/symVarTable.cpp](src/symVarTable.cpp)
- [src/symVarTable.hpp](src/symVarTable.hpp)

</details>



This document covers Ponce's symbolic variable management system, which provides a graphical interface for viewing, analyzing, and constraining symbolic variables during symbolic execution. The system presents symbolic variables in a tabular format within IDA Pro, allowing users to inspect variable properties, add constraints, and manage the symbolic state.

For information about the underlying symbolic execution engine, see [Symbolic Engine](#4.1). For details about user interface actions and shortcuts, see [Actions and Shortcuts](#5.1).

## Overview

The symbolic variable management system is built around the `ponce_table_chooser_t` class, which implements IDA Pro's chooser interface to display symbolic variables in a tabular format. This system integrates directly with the Triton symbolic execution framework to retrieve and present symbolic variable information, including memory addresses, register names, concrete values, and associated constraints.

The interface supports both memory-based and register-based symbolic variables, providing different display modes and interaction capabilities for each type. Users can refresh the table dynamically during execution, add constraints to variables, and view detailed information about the symbolic state.

**Sources:** [src/symVarTable.cpp:1-257](), [src/symVarTable.hpp:1-100]()

## Table Chooser Architecture

The symbolic variable table is implemented using IDA Pro's `chooser_multi_t` interface, providing a multi-column display with sorting and selection capabilities. The architecture follows IDA's standard chooser pattern with specialized handling for symbolic execution data.

```mermaid
classDiagram
    class chooser_multi_t {
        <<IDA SDK>>
        +get_count()
        +get_row()
        +refresh()
        +closed()
    }
    
    class ponce_table_chooser_t {
        -widths_[]
        -header_[]
        -table_item_list
        +constrains
        +fill_entryList()
        +get_row()
        +refresh()
        +closed()
    }
    
    class list_item_t {
        +id: triton::usize
        +address: triton::uint64
        +register_name: string
        +value: triton::uint512
        +comment: string
        +var_name: string
        +constrains: string
    }
    
    chooser_multi_t <|-- ponce_table_chooser_t
    ponce_table_chooser_t *-- list_item_t : contains
    
    note for ponce_table_chooser_t : "Global instance:\nponce_table_chooser"
```

The chooser displays seven columns with predefined widths and headers. The column configuration is defined statically to ensure consistent presentation across different IDA Pro sessions.

| Column | Width | Description |
|--------|-------|-------------|
| SymVarId | 8 | Unique identifier from Triton |
| Var Name | 12 | User-defined variable name |
| Address | 10 | Memory address (memory variables only) |
| Reg Name | 7 | Register name (register variables only) |
| Concrete Value | 16 | Current concrete value |
| Comment | 16 | User-provided comments |
| Constrains | 25 | Applied constraint expressions |

**Sources:** [src/symVarTable.hpp:20-76](), [src/symVarTable.cpp:65-85]()

## Symbolic Variable Data Model

The system manages two distinct types of symbolic variables based on their origin in the execution context. Each variable type requires different data retrieval and display mechanisms.

```mermaid
graph TD
    subgraph "Triton Context"
        TritonCtx["tritonCtx.getSymbolicVariables()"]
    end
    
    subgraph "Variable Types"
        MemVar["MEMORY_VARIABLE<br/>- Origin: Memory Address<br/>- Value: getConcreteMemoryValue()"]
        RegVar["REGISTER_VARIABLE<br/>- Origin: Register ID<br/>- Value: getConcreteRegisterValue()"]
    end
    
    subgraph "Display Data"
        ListItem["list_item_t<br/>- id<br/>- address/register_name<br/>- value<br/>- var_name<br/>- comment<br/>- constrains"]
    end
    
    TritonCtx --> MemVar
    TritonCtx --> RegVar
    MemVar --> ListItem
    RegVar --> ListItem
    
    subgraph "Constraint System"
        ConstraintMap["constrains<br/>Map<SymVarId, Vector<AbstractNode, String>>"]
    end
    
    ConstraintMap --> ListItem
```

The `fill_entryList()` method populates the table by iterating through all symbolic variables registered in the Triton context. For each variable, it determines the type and extracts appropriate information:

- **Memory Variables**: Store the memory address as origin and retrieve concrete values using `getConcreteMemoryValue()`
- **Register Variables**: Store the register ID as origin and retrieve concrete values using `getConcreteRegisterValue()`

**Sources:** [src/symVarTable.cpp:31-62](), [src/symVarTable.hpp:25-35]()

## Constraint Management System

The constraint management system allows users to add restrictions to symbolic variables through a form-based interface. The system supports both custom constraints and predefined constraint templates for common use cases.

```mermaid
flowchart TD
    UserAction["User Selects Variables"] --> ConstraintForm["ask_constrain()"]
    
    ConstraintForm --> FormDialog["IDA Form Dialog<br/>- Lower/Upper bounds<br/>- Predefined templates"]
    
    FormDialog --> Templates["Constraint Templates"]
    
    subgraph "Predefined Templates"
        ASCII["ASCII (0x20-0x7e)"]
        Numeric["Numeric (0x30-0x39)"]
        Uppercase["Uppercase (0x41-0x5a)"]
        Lowercase["Lowercase (0x61-0x7a)"]
    end
    
    Templates --> ASCII
    Templates --> Numeric  
    Templates --> Uppercase
    Templates --> Lowercase
    
    FormDialog --> CustomRange["Custom Range<br/>Lower/Upper bounds"]
    
    ASCII --> ConstraintStorage
    Numeric --> ConstraintStorage
    Uppercase --> ConstraintStorage
    Lowercase --> ConstraintStorage
    CustomRange --> ConstraintStorage
    
    ConstraintStorage["constrains Map<br/>SymVarId -> Vector<AbstractNode, String>"]
    
    ConstraintStorage --> TableDisplay["Table Display Update"]
```

The constraint form provides several interaction modes controlled by the `check_params_cb()` callback function. When users select predefined constraint types, the form automatically populates appropriate value ranges and disables manual input fields to prevent conflicts.

The constraint data is stored in a map structure where each symbolic variable ID maps to a vector of constraint pairs containing both the abstract syntax tree node and a string representation for display purposes.

**Sources:** [src/symVarTable.cpp:124-256](), [src/symVarTable.hpp:41-99]()

## Integration with Triton Framework

The symbolic variable management system serves as a bridge between Triton's internal symbolic execution state and IDA Pro's user interface. This integration ensures that the displayed information remains synchronized with the current execution context.

```mermaid
sequenceDiagram
    participant User
    participant IDA_UI as "IDA Pro UI"
    participant TableChooser as "ponce_table_chooser_t"
    participant TritonCtx as "tritonCtx"
    participant SymVar as "Symbolic Variables"
    
    User->>IDA_UI: Request Symbolic Variables View
    IDA_UI->>TableChooser: Create chooser instance
    TableChooser->>TableChooser: fill_entryList()
    TableChooser->>TritonCtx: getSymbolicVariables()
    TritonCtx->>SymVar: Retrieve all variables
    SymVar-->>TableChooser: Variable collection
    
    loop For each variable
        TableChooser->>TritonCtx: getConcreteMemoryValue() / getConcreteRegisterValue()
        TritonCtx-->>TableChooser: Concrete value
    end
    
    TableChooser->>IDA_UI: Display populated table
    IDA_UI-->>User: Show symbolic variables
    
    User->>IDA_UI: Refresh request
    IDA_UI->>TableChooser: refresh()
    TableChooser->>TableChooser: fill_entryList()
    Note over TableChooser: Re-populate with current state
```

The integration handles both the retrieval of symbolic variable metadata and the resolution of concrete values. The system maintains a global instance `ponce_table_chooser` that persists throughout the analysis session, allowing for consistent state management and efficient updates.

When the chooser is closed, it performs cleanup by clearing the table item list and constraint map, ensuring proper resource management and preventing memory leaks in long-running analysis sessions.

**Sources:** [src/symVarTable.cpp:29-93](), [src/symVarTable.hpp:17-76]()

## Display and Rendering System

The table rendering system implements IDA Pro's chooser interface methods to provide consistent and efficient display of symbolic variable information. The `get_row()` method handles the formatting and presentation of individual table entries.

```mermaid
graph LR
    subgraph "Data Retrieval"
        TableItem["table_item_list[n]"] --> DataExtract["Extract list_item_t"]
    end
    
    subgraph "Column Formatting"
        DataExtract --> Col0["SymVarId<br/>sprintf('%lu', id)"]
        DataExtract --> Col1["Var Name<br/>var_name.c_str()"]
        DataExtract --> Col2["Address<br/>MEM_FORMAT"]
        DataExtract --> Col3["Register<br/>register_name.c_str()"]
        DataExtract --> Col4["Concrete Value<br/>triton::utils::toString()"]
        DataExtract --> Col5["Comment<br/>comment.c_str()"]
        DataExtract --> Col6["Constraints<br/>constrains.c_str()"]
    end
    
    subgraph "Conditional Display"
        VarType{"Variable Type?"}
        VarType -->|Memory| Col2
        VarType -->|Register| Col3
    end
    
    Col0 --> Display["IDA Chooser Display"]
    Col1 --> Display
    Col2 --> Display
    Col3 --> Display
    Col4 --> Display
    Col5 --> Display
    Col6 --> Display
```

The rendering system handles the conditional display of memory addresses versus register names based on the variable type. Memory variables display their origin address using the `MEM_FORMAT` macro, while register variables display the register name obtained from Triton's register naming system.

Concrete values are converted to string representation using Triton's utility functions, ensuring consistent formatting across different numeric types and architectures. The constraint column concatenates multiple constraints using semicolon separators when a variable has multiple applied restrictions.

**Sources:** [src/symVarTable.cpp:95-121]()

---

# Page: Input Forms and Dialogs

# Input Forms and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formTaintSymbolizeInput.cpp](src/formTaintSymbolizeInput.cpp)
- [src/formTaintSymbolizeInput.hpp](src/formTaintSymbolizeInput.hpp)
- [src/ponce_hexrays.cpp](src/ponce_hexrays.cpp)
- [src/ponce_hexrays.hpp](src/ponce_hexrays.hpp)
- [src/symVarTable.cpp](src/symVarTable.cpp)
- [src/symVarTable.hpp](src/symVarTable.hpp)

</details>



This page documents the various input forms and dialog systems in Ponce that allow users to interact with the symbolic execution and taint analysis engines. These dialogs provide interfaces for specifying memory ranges, setting constraints on symbolic variables, and managing symbolic execution state.

For information about the overall user interface architecture, see [User Interface](#5). For details about symbolic variable management workflows, see [Symbolic Variable Management](#5.2).

## Overview

Ponce provides several specialized input forms and dialogs to support its analysis workflows:

- **Taint/Symbolize Input Dialog**: Prompts users to specify memory address ranges for taint or symbolic analysis
- **Constraint Input Dialog**: Allows users to add mathematical constraints to symbolic variables
- **Symbolic Variable Table**: Interactive chooser interface for viewing and managing symbolic variables

These dialogs are implemented using IDA Pro's native form system (`ask_form`) and chooser framework, providing consistent integration with the IDA interface.

## Form System Architecture

```mermaid
graph TB
    subgraph "IDA Pro Form System"
        AskForm["ask_form()"]
        FormActions["form_actions_t"]
        Chooser["chooser_multi_t"]
    end
    
    subgraph "Ponce Form Definitions"
        TaintForm["formTaintSymbolizeInput"]
        ConstrainForm["constrain_form"]
        TableChooser["ponce_table_chooser_t"]
    end
    
    subgraph "Form Callbacks"
        CheckParams["check_params_cb()"]
        GetRow["get_row()"]
        Refresh["refresh()"]
    end
    
    subgraph "User Interactions"
        PromptTaint["prompt_window_taint_symbolize()"]
        AskConstrain["ask_constrain()"]
        ShowTable["Show Symbolic Variables"]
    end
    
    AskForm --> TaintForm
    AskForm --> ConstrainForm
    Chooser --> TableChooser
    
    TaintForm --> PromptTaint
    ConstrainForm --> AskConstrain
    TableChooser --> ShowTable
    
    FormActions --> CheckParams
    TableChooser --> GetRow
    TableChooser --> Refresh
    
    CheckParams --> PromptTaint
    CheckParams --> AskConstrain
```

Sources: [src/formTaintSymbolizeInput.cpp:1-38](), [src/symVarTable.cpp:125-205](), [src/symVarTable.hpp:20-76]()

## Taint/Symbolize Input Dialog

The taint/symbolize input dialog allows users to specify memory address ranges for analysis. This dialog is used when users want to mark specific memory regions as tainted or symbolic.

### Dialog Implementation

The dialog is implemented through the `prompt_window_taint_symbolize()` function, which uses IDA's `ask_form()` API with the `formTaintSymbolizeInput` form definition.

| Field | Type | Purpose |
|-------|------|---------|
| Address | Memory Address (hex) | Starting address of the memory range |
| Size | Decimal Integer | Size in bytes of the memory range |

### Form Definition

The form layout is defined in `formTaintSymbolizeInput`:

```
STARTITEM 1
Symbolize/Taint memory range

Address    :M1:16:16    (Memory address in hex)
Size       :D2:16:16    (Size in decimal)
```

### Usage Flow

```mermaid
flowchart TD
    UserAction["User triggers taint/symbolize action"]
    ShowDialog["prompt_window_taint_symbolize()"]
    ValidateInput["Validate address and size"]
    SetRange["Set selection_start and selection_end"]
    ReturnSuccess["Return true"]
    ReturnCancel["Return false"]
    
    UserAction --> ShowDialog
    ShowDialog --> ValidateInput
    ValidateInput -->|Valid| SetRange
    ValidateInput -->|Cancel| ReturnCancel
    SetRange --> ReturnSuccess
```

Sources: [src/formTaintSymbolizeInput.cpp:24-38](), [src/formTaintSymbolizeInput.hpp:18-25]()

## Constraint Input Dialog

The constraint dialog enables users to add mathematical constraints to symbolic variables, allowing for more precise symbolic execution by limiting the possible values variables can take.

### Constraint Types

The dialog supports several constraint categories:

| Constraint Type | Lower Bound | Upper Bound | Description |
|----------------|-------------|-------------|-------------|
| Custom | User-defined | User-defined | Manual numeric limits |
| ASCII Only | 0x20 | 0x7e | Printable ASCII characters |
| Numeric Only | 0x30 | 0x39 | Digits 0-9 |
| Uppercase Letters | 0x41 | 0x5a | A-Z |
| Lowercase Letters | 0x61 | 0x7a | a-z |

### Form Definition

The constraint form (`constrain_form`) provides:

```
STARTITEM 0
Add constrain to symbolic variable(s)

Set limits:
Lower bound:q1:16:16    (Lower bound restriction)
Upper bound:q2:16:16    (Upper bound restriction)

Common constraints:
<Custom:R3>
<ASCII only:R4>
<Numeric only:R5>
<Uppercase letters only:R6>
<Lowercase letters only:R7>
```

### Interactive Form Behavior

The `check_params_cb()` callback function manages form field interactions:

```mermaid
stateDiagram-v2
    [*] --> FormInit: Form opens
    FormInit --> CustomMode: Custom selected
    FormInit --> PresetMode: Preset selected
    
    CustomMode --> EnableFields: Enable bounds fields
    PresetMode --> SetPresets: Set preset values
    PresetMode --> DisableFields: Disable bounds fields
    
    EnableFields --> UserInput: User can edit bounds
    SetPresets --> DisableFields
    DisableFields --> [*]: Form ready
    UserInput --> [*]: Form ready
```

Sources: [src/symVarTable.cpp:125-205](), [src/symVarTable.cpp:207-257](), [src/symVarTable.hpp:81-99]()

## Symbolic Variable Table

The symbolic variable table provides an interactive interface for viewing and managing all symbolic variables created during analysis.

### Table Structure

The `ponce_table_chooser_t` class extends IDA's `chooser_multi_t` to display symbolic variables:

| Column | Width | Content |
|--------|-------|---------|
| SymVarId | 8 | Unique symbolic variable identifier |
| Var Name | 12 | Variable name from Triton |
| Address | 10 | Memory address (for memory variables) |
| Reg Name | 7 | Register name (for register variables) |
| Concrete Value | 16 | Current concrete value |
| Comment | 16 | User-defined comment |
| Constrains | 25 | Applied constraints |

### Data Population

The table data is populated by the `fill_entryList()` method, which:

1. Clears existing entries
2. Iterates through Triton's symbolic variables
3. Extracts variable information based on type (memory vs register)
4. Collects associated constraints
5. Populates the display list

```mermaid
graph LR
    TritonVars["tritonCtx.getSymbolicVariables()"]
    CheckType["Check Variable Type"]
    MemoryVar["MEMORY_VARIABLE"]
    RegisterVar["REGISTER_VARIABLE"]
    CollectConstraints["Collect Constraints"]
    PopulateList["Add to table_item_list"]
    
    TritonVars --> CheckType
    CheckType --> MemoryVar
    CheckType --> RegisterVar
    MemoryVar --> CollectConstraints
    RegisterVar --> CollectConstraints
    CollectConstraints --> PopulateList
```

### Table Operations

The chooser supports standard operations:

- **Refresh**: Updates table content via `refresh()` method
- **Row Generation**: `get_row()` formats each table row
- **Selection**: Multiple row selection for constraint operations
- **Cleanup**: `closed()` method handles resource cleanup

Sources: [src/symVarTable.cpp:31-62](), [src/symVarTable.cpp:87-121](), [src/symVarTable.hpp:20-76]()

## Form Integration with Analysis Engines

The input forms integrate directly with Ponce's analysis engines:

### Memory Range Processing

When users specify memory ranges through the taint/symbolize dialog:

1. `prompt_window_taint_symbolize()` captures user input
2. Address and size are validated and converted
3. `selection_start` and `selection_end` are calculated
4. Calling functions use these ranges for Triton engine operations

### Constraint Application

The constraint system works with the symbolic variable table:

1. Users select variables in the table chooser
2. `ask_constrain()` presents constraint options
3. Constraints are parsed and validated
4. Results are stored in the chooser's `constrains` map
5. Constraints are applied to the Triton symbolic engine

```mermaid
graph TB
    UserSelection["User Selects Variables"]
    ShowConstrainDialog["ask_constrain()"]
    ParseInput["Parse Constraint Values"]
    ValidateConstraints["Validate Bounds"]
    StoreConstraints["Store in constrains map"]
    ApplyToTriton["Apply to Triton Engine"]
    UpdateDisplay["Update Table Display"]
    
    UserSelection --> ShowConstrainDialog
    ShowConstrainDialog --> ParseInput
    ParseInput --> ValidateConstraints
    ValidateConstraints --> StoreConstraints
    StoreConstraints --> ApplyToTriton
    ApplyToTriton --> UpdateDisplay
```

Sources: [src/symVarTable.cpp:207-257](), [src/symVarTable.cpp:35-61](), [src/formTaintSymbolizeInput.cpp:24-38]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blacklist.cpp](src/blacklist.cpp)
- [src/ponce_hexrays.cpp](src/ponce_hexrays.cpp)
- [src/ponce_hexrays.hpp](src/ponce_hexrays.hpp)
- [src/symVarTable.cpp](src/symVarTable.cpp)
- [src/symVarTable.hpp](src/symVarTable.hpp)

</details>



This document covers the advanced features of Ponce that extend beyond basic symbolic execution and taint analysis. These features include function blacklisting for optimization, Hex-Rays decompiler integration for enhanced pseudocode analysis, and advanced symbolic variable management with constraint manipulation capabilities.

For information about core symbolic and taint analysis engines, see [Analysis Engines](#4). For basic user interface components, see [User Interface](#5).

## Function Blacklisting System

Ponce implements a sophisticated blacklisting system to optimize analysis performance by skipping functions that typically don't affect the symbolic or taint state in meaningful ways. This system automatically handles library functions and allows customization through user-defined blacklists.

### Built-in Blacklist

The system includes a comprehensive built-in blacklist of common library functions that are typically not relevant for symbolic analysis:

| Category | Examples |
|----------|----------|
| I/O Functions | `printf`, `puts`, `fopen`, `fclose`, `fprintf` |
| Memory Management | `malloc`, `calloc`, `realloc`, `free` |
| System Functions | `sleep`, `exit`, `abort` |
| Network Functions | `recv`, `send`, `closesocket` |
| Windows API | `Sleep`, `HeapAlloc`, `CreateThread` |

### Blacklisting Architecture

```mermaid
graph TD
    subgraph "Blacklist Detection"
        CallInstr["Call Instruction Detection<br/>NN_call, NN_callfi, NN_callni"]
        FuncName["Function Name Resolution<br/>get_func_name()"]
        BlacklistCheck["Blacklist Lookup<br/>builtin_black_functions"]
        UserBlacklist["User Blacklist File<br/>blacklkistedUserFunctions"]
    end
    
    subgraph "Blacklist Actions" 
        SetBP["Set Breakpoint<br/>add_bpt() at next instruction"]
        DisableTrace["Disable Step Trace<br/>disable_step_trace()"]
        Tritonize["Execute Call<br/>tritonize() for return address"]
        DisableTrigger["Disable Runtime Trigger<br/>runtimeTrigger.disable()"]
    end
    
    subgraph "Resume Actions"
        EnableTrigger["Enable Runtime Trigger<br/>runtimeTrigger.enable()"]
        ConcretizeRegs["Concretize Volatile Registers<br/>concretizeAndUntaintVolatileRegisters()"]
        RemoveBP["Remove Temporary Breakpoint"]
    end
    
    CallInstr --> FuncName
    FuncName --> BlacklistCheck
    FuncName --> UserBlacklist
    BlacklistCheck --> SetBP
    UserBlacklist --> SetBP
    SetBP --> DisableTrace
    DisableTrace --> Tritonize
    Tritonize --> DisableTrigger
    
    DisableTrigger -.-> EnableTrigger
    EnableTrigger --> ConcretizeRegs
    ConcretizeRegs --> RemoveBP
```

**Blacklist Processing Flow**

The blacklisting system operates through the `should_blacklist` function which:

1. **Detects Call Instructions**: Identifies call instructions (`NN_call`, `NN_callfi`, `NN_callni`)
2. **Resolves Function Names**: Uses `get_func_name` to determine the target function
3. **Checks Blacklists**: Compares against built-in or user-defined blacklists
4. **Sets Recovery Breakpoint**: Places a breakpoint at the instruction following the call
5. **Suspends Analysis**: Disables step tracing and runtime triggers
6. **Executes Call**: Allows the blacklisted function to execute normally
7. **Resumes Analysis**: Re-enables analysis when the breakpoint is hit

**Sources**: [src/blacklist.cpp:169-220](), [src/blacklist.cpp:30-113]()

### Register State Management

After executing blacklisted functions, Ponce manages register state to maintain analysis accuracy:

```mermaid
graph LR
    subgraph "Register Concretization Strategies"
        Volatile["Volatile Register Strategy<br/>concretizeAndUntaintVolatileRegisters()"]
        All["All Register Strategy<br/>concretizeAndUntaintAllRegisters()"]
    end
    
    subgraph "x86 Volatile Registers"
        EAX["eax/rax"]
        ECX["ecx/rcx"] 
        EDX["edx/rdx"]
        R8["r8-r11 (x64)"]
        XMM["xmm6-xmm15 (x64)"]
    end
    
    subgraph "Operations"
        Concretize["tritonCtx.concretizeRegister()"]
        Untaint["tritonCtx.untaintRegister()"]
    end
    
    Volatile --> EAX
    Volatile --> ECX
    Volatile --> EDX
    Volatile --> R8
    Volatile --> XMM
    
    EAX --> Concretize
    ECX --> Concretize
    EDX --> Concretize
    R8 --> Concretize
    XMM --> Concretize
    
    Concretize --> Untaint
```

**Sources**: [src/blacklist.cpp:116-146](), [src/blacklist.cpp:151-155]()

## Hex-Rays Decompiler Integration

Ponce provides deep integration with the Hex-Rays decompiler to enhance pseudocode analysis by displaying symbolic execution results directly in the decompiled code view.

### Integration Architecture

```mermaid
graph TD
    subgraph "Hex-Rays Event System"
        HexRaysCore["Hex-Rays Decompiler"]
        EventCallback["ponce_hexrays_callback()"]
        FuncPrinted["hxe_func_printed Event"]
    end
    
    subgraph "Address Mapping"
        AddrMap["get_compile_coord_by_ea()"]
        ClosestAddr["find_closest_addr()"]
        LineCoords["find_item_coords()"]
    end
    
    subgraph "Pseudocode Enhancement"
        Comments["Comment Injection<br/>ponce_comments"]
        Colors["Line Coloring<br/>bgcolor assignment"]
        Snapshots["Snapshot Comments<br/>snapshot_comment"]
    end
    
    subgraph "Display Integration"
        PseudoView["Pseudocode View"]
        ColoredLines["Colored Lines"]
        InlineComments["Inline Comments"]
    end
    
    HexRaysCore --> EventCallback
    EventCallback --> FuncPrinted
    FuncPrinted --> AddrMap
    AddrMap --> ClosestAddr
    ClosestAddr --> LineCoords
    
    LineCoords --> Comments
    LineCoords --> Colors
    LineCoords --> Snapshots
    
    Comments --> PseudoView
    Colors --> ColoredLines
    Snapshots --> InlineComments
```

**Sources**: [src/ponce_hexrays.cpp:19-53](), [src/ponce_hexrays.cpp:56-110]()

### Comment and Color Integration

The Hex-Rays integration system processes `ponce_comments` data to enhance pseudocode display:

```mermaid
graph LR
    subgraph "Comment Types"
        RegComment["Regular Comments<br/>insinfo.comment"]
        SnapComment["Snapshot Comments<br/>insinfo.snapshot_comment"]
        ColorInfo["Color Information<br/>insinfo.color"]
    end
    
    subgraph "Processing Logic"
        LineCheck["Already Commented Check<br/>already_commented_lines"]
        CommentFormat["Comment Formatting<br/>COLSTR formatting"]
        ColorApply["Background Color<br/>cfunc->sv[y].bgcolor"]
    end
    
    subgraph "Pseudocode Output"
        InlineComment["// Comment Text"]
        BlockComment["/* Block Comment */"]
        ColoredLine["Colored Line Background"]
    end
    
    RegComment --> LineCheck
    SnapComment --> LineCheck
    LineCheck --> CommentFormat
    CommentFormat --> InlineComment
    SnapComment --> BlockComment
    ColorInfo --> ColorApply
    ColorApply --> ColoredLine
```

**Sources**: [src/ponce_hexrays.cpp:74-102]()

## Symbolic Variable Management

Ponce provides an advanced symbolic variable management system through a comprehensive table interface that allows users to view, manage, and constrain symbolic variables.

### Variable Table Architecture

```mermaid
graph TD
    subgraph "Table Components"
        Chooser["ponce_table_chooser_t<br/>chooser_multi_t"]
        TableData["table_item_list<br/>vector<list_item_t>"]
        Constraints["constrains map<br/>SharedAbstractNode tuples"]
    end
    
    subgraph "Variable Information"
        SymVarId["Symbolic Variable ID"]
        VarName["Variable Name"]
        Address["Memory Address"]
        RegName["Register Name"]
        ConcreteVal["Concrete Value"]
        Comment["User Comment"]
        Constrains["Applied Constraints"]
    end
    
    subgraph "Data Sources"
        TritonVars["tritonCtx.getSymbolicVariables()"]
        MemVars["MEMORY_VARIABLE type"]
        RegVars["REGISTER_VARIABLE type"]
    end
    
    subgraph "Display Columns"
        Col0["SymVarId (8 chars)"]
        Col1["Var Name (12 chars)"]
        Col2["Address (10 chars)"]
        Col3["Reg Name (7 chars)"]
        Col4["Concrete Value (16 chars)"]
        Col5["Comment (16 chars)"]
        Col6["Constrains (25 chars)"]
    end
    
    TritonVars --> TableData
    MemVars --> Address
    RegVars --> RegName
    
    TableData --> SymVarId
    TableData --> VarName
    TableData --> ConcreteVal
    TableData --> Comment
    Constraints --> Constrains
    
    SymVarId --> Col0
    VarName --> Col1
    Address --> Col2
    RegName --> Col3
    ConcreteVal --> Col4
    Comment --> Col5
    Constrains --> Col6
    
    Chooser --> Col0
    Chooser --> Col1
    Chooser --> Col2
    Chooser --> Col3
    Chooser --> Col4
    Chooser --> Col5
    Chooser --> Col6
```

**Sources**: [src/symVarTable.cpp:31-62](), [src/symVarTable.cpp:65-85](), [src/symVarTable.hpp:20-76]()

### Constraint Management System

The symbolic variable table provides sophisticated constraint management through an interactive form system:

```mermaid
graph TD
    subgraph "Constraint Types"
        Custom["Custom Range<br/>User-defined bounds"]
        ASCII["ASCII Characters<br/>0x20-0x7e"]
        Numeric["Numeric Characters<br/>0x30-0x39"]
        Uppercase["Uppercase Letters<br/>0x41-0x5a"]
        Lowercase["Lowercase Letters<br/>0x61-0x7a"]
    end
    
    subgraph "Form Interface"
        ConstraintForm["constrain_form dialog"]
        BoundInputs["Lower/Upper bound inputs"]
        PresetButtons["Preset constraint buttons"]
        FormCallback["check_params_cb()"]
    end
    
    subgraph "Constraint Processing"
        BoundParsing["Bound value parsing<br/>Hex/decimal support"]
        RangeValidation["Range validation logic"]
        ConstraintStorage["Constraint storage<br/>SharedAbstractNode tuples"]
    end
    
    subgraph "Applied Constraints"
        LowerBound["Lower Bound Constraint"]
        UpperBound["Upper Bound Constraint"]
        BothBounds["Combined Range Constraint"]
    end
    
    Custom --> BoundInputs
    ASCII --> PresetButtons
    Numeric --> PresetButtons
    Uppercase --> PresetButtons
    Lowercase --> PresetButtons
    
    BoundInputs --> FormCallback
    PresetButtons --> FormCallback
    FormCallback --> BoundParsing
    BoundParsing --> RangeValidation
    RangeValidation --> ConstraintStorage
    
    ConstraintStorage --> LowerBound
    ConstraintStorage --> UpperBound
    ConstraintStorage --> BothBounds
```

**Constraint Form Interface**

The constraint system uses a sophisticated form callback mechanism (`check_params_cb`) that:

1. **Manages Field States**: Enables/disables input fields based on constraint type selection
2. **Applies Presets**: Automatically fills bounds for common constraint types (ASCII, numeric, etc.)
3. **Validates Input**: Parses hexadecimal (0x prefix) and decimal values
4. **Returns Constraint Type**: Indicates whether lower, upper, or both bounds are set

**Sources**: [src/symVarTable.cpp:125-257](), [src/symVarTable.hpp:81-99]()

### Variable Display and Management

The table system provides comprehensive variable information display:

| Column | Type | Description |
|--------|------|-------------|
| SymVarId | `triton::usize` | Unique symbolic variable identifier |
| Var Name | String | User-friendly variable name |
| Address | `triton::uint64` | Memory address (for memory variables) |
| Reg Name | String | Register name (for register variables) |
| Concrete Value | `triton::uint512` | Current concrete value |
| Comment | String | User-defined comment |
| Constrains | String | Applied constraint descriptions |

The table automatically refreshes when symbolic variables change and maintains constraint information through the analysis session.

**Sources**: [src/symVarTable.cpp:96-121](), [src/symVarTable.hpp:25-35]()

---

# Page: Function Blacklisting

# Function Blacklisting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/blacklist.md](docs/usage/blacklist.md)
- [docs/usage/enable-disable.md](docs/usage/enable-disable.md)
- [docs/usage/shortcuts.md](docs/usage/shortcuts.md)
- [docs/usage/solve-conditions.md](docs/usage/solve-conditions.md)
- [docs/usage/symbolic-and-taint-engines.md](docs/usage/symbolic-and-taint-engines.md)
- [docs/usage/symbolize-taint-data.md](docs/usage/symbolize-taint-data.md)
- [src/blacklist.cpp](src/blacklist.cpp)

</details>



Function blacklisting is an optimization mechanism in Ponce that improves analysis performance by temporarily disabling symbolic execution and taint analysis during calls to library functions that typically do not modify user-controlled data. This system allows analysts to focus computational resources on application-specific code while automatically handling common library function calls.

For information about the broader analysis engines that blacklisting optimizes, see [Analysis Engines](#4). For details on manually controlling engine execution, see [Actions and Shortcuts](#5.1).

## Purpose and Scope

The blacklisting system addresses the performance challenges of symbolic execution by identifying function calls that can be safely skipped during analysis. When a blacklisted function is called, Ponce temporarily disables step tracing, allows the function to execute natively, and then re-enables analysis after the function returns. This approach significantly reduces analysis time and memory consumption while maintaining accuracy for user-controlled data flow.

## Built-in Blacklisted Functions

Ponce includes a comprehensive list of commonly used library functions that are automatically blacklisted. These functions are categorized into several groups:

### Standard Library Functions

| Category | Functions |
|----------|-----------|
| **I/O Functions** | `printf`, `puts`, `putc`, `scanf`, `sprintf`, `fprintf` |
| **File Operations** | `fopen`, `fclose`, `fread`, `fwrite`, `fseek`, `ftell` |
| **Memory Management** | `malloc`, `calloc`, `realloc`, `free` |
| **Network Functions** | `recv`, `recvfrom`, `send`, `closesocket` |
| **System Functions** | `sleep`, `exit`, `abort` |

### Windows-specific Functions

| Category | Functions |
|----------|-----------|
| **Memory Management** | `HeapAlloc`, `HeapFree`, `HeapRealloc` |
| **Threading** | `CreateThread`, `ExitThread`, `TerminateThread` |
| **Synchronization** | `EnterCriticalSection`, `LeaveCriticalSection` |
| **System** | `Sleep`, `ExitProcess`, `WaitForSingleObject` |

The complete list is maintained in the `builtin_black_functions` vector and includes over 100 commonly used functions.

**Blacklisting Workflow**

```mermaid
flowchart TD
    A["Instruction Execution"] --> B["should_blacklist()"]
    B --> C{"Is CALL instruction?"}
    C -->|No| D["Continue Analysis"]
    C -->|Yes| E["Get Function Name"]
    E --> F{"Function in Blacklist?"}
    F -->|No| D
    F -->|Yes| G["Set Breakpoint at Return"]
    G --> H["Add Pending Action"]
    H --> I["Disable Step Trace"]
    I --> J["Tritonize CALL"]
    J --> K["Disable Runtime Trigger"]
    K --> L["Execute Function Natively"]
    L --> M["Hit Return Breakpoint"]
    M --> N["enableTrigger_and_concretize_registers()"]
    N --> O["Concretize Volatile Registers"]
    O --> P["Enable Runtime Trigger"]
    P --> Q["Resume Analysis"]
```

Sources: [src/blacklist.cpp:169-220]()

## Custom Blacklist Configuration

Ponce supports custom blacklist files for project-specific optimization. Users can provide a text file containing function names to be blacklisted, with one function name per line.

### Reading Custom Blacklists

The `readBlacklistfile()` function processes custom blacklist files and populates the `blacklkistedUserFunctions` vector. When a custom blacklist is provided, it takes precedence over the built-in list.

```mermaid
flowchart LR
    A["Custom Blacklist File"] --> B["readBlacklistfile()"]
    B --> C["blacklkistedUserFunctions Vector"]
    D["Built-in Blacklist"] --> E["builtin_black_functions Vector"]
    C --> F["should_blacklist()"]
    E --> F
    F --> G{"Custom List Available?"}
    G -->|Yes| C
    G -->|No| E
```

Sources: [src/blacklist.cpp:157-166](), [src/blacklist.cpp:182-187]()

## Blacklisting Mechanism

The core blacklisting logic is implemented in the `should_blacklist()` function, which is called during instruction execution to determine if analysis should be temporarily disabled.

### Function Detection

The system identifies function calls by examining instruction types:
- `NN_call` - Direct function calls
- `NN_callfi` - Far indirect calls  
- `NN_callni` - Near indirect calls

For each call instruction, the system extracts the function name using `get_func_name()` and compares it against the active blacklist.

### Breakpoint Management

When a blacklisted function is detected, Ponce:

1. **Sets Return Breakpoint**: Places a breakpoint at the instruction immediately following the call
2. **Creates Pending Action**: Registers a callback to re-enable analysis when the breakpoint is hit
3. **Adds Context Comment**: Marks the breakpoint with an explanatory comment
4. **Disables Tracing**: Temporarily stops step-by-step analysis

**Breakpoint Pending Actions Structure**

```mermaid
graph TB
    A["breakpoint_pending_action"] --> B["address: ea_t"]
    A --> C["ignore_breakpoint: bool"]
    A --> D["callback: Function Pointer"]
    
    E["breakpoint_pending_actions List"] --> F["Action 1"]
    E --> G["Action 2"]
    E --> H["Action N"]
    
    F --> I["enableTrigger_and_concretize_registers"]
    G --> I
    H --> I
```

Sources: [src/blacklist.cpp:28](), [src/blacklist.cpp:195-206]()

## Register State Management

The blacklisting system includes sophisticated register state management to maintain analysis accuracy across function calls.

### Volatile Register Handling

The `concretizeAndUntaintVolatileRegisters()` function handles calling convention requirements by concretizing registers that may be modified by called functions:

| Architecture | Volatile Registers |
|--------------|-------------------|
| **x86 (32-bit)** | `eax`, `ecx`, `edx` |
| **x64 (64-bit)** | `rax`, `rcx`, `rdx`, `r8`, `r10`, `r11`, `xmm6`-`xmm15` |

### Complete Register Reset

The `concretizeAndUntaintAllRegisters()` function provides a more aggressive approach by concretizing and untainting all registers when needed.

**Register State Management Flow**

```mermaid
flowchart TD
    A["Function Call Detected"] --> B["Blacklist Check"]
    B -->|Blacklisted| C["Execute Natively"]
    B -->|Not Blacklisted| D["Continue Symbolic Analysis"]
    C --> E["Function Returns"]
    E --> F["enableTrigger_and_concretize_registers()"]
    F --> G["concretizeAndUntaintVolatileRegisters()"]
    G --> H["For Each Volatile Register"]
    H --> I["tritonCtx.concretizeRegister()"]
    I --> J["tritonCtx.untaintRegister()"]
    J --> K["Resume Analysis"]
```

Sources: [src/blacklist.cpp:116-146](), [src/blacklist.cpp:151-155]()

## Integration with Analysis Engines

The blacklisting system is tightly integrated with Ponce's runtime control mechanisms and analysis engines.

### Runtime Trigger Integration

The system uses the `ponce_runtime_status.runtimeTrigger` to control analysis execution:
- `disable()` - Stops symbolic/taint analysis during blacklisted calls
- `enable()` - Resumes analysis after function returns

### Triton Context Synchronization

Before disabling analysis, the system calls `tritonize()` to ensure the current instruction is processed by the Triton framework, maintaining proper context synchronization.

**Engine Integration Architecture**

```mermaid
graph TB
    subgraph "Analysis Control"
        A["ponce_runtime_status"]
        B["runtimeTrigger"]
        A --> B
    end
    
    subgraph "Blacklist System"
        C["should_blacklist()"]
        D["enableTrigger_and_concretize_registers()"]
    end
    
    subgraph "Triton Integration"
        E["tritonize()"]
        F["tritonCtx.concretizeRegister()"]
        G["tritonCtx.untaintRegister()"]
    end
    
    subgraph "IDA Debugging"
        H["add_bpt()"]
        I["disable_step_trace()"]
        J["Breakpoint Hit"]
    end
    
    C --> B
    C --> E
    C --> H
    C --> I
    J --> D
    D --> B
    D --> F
    D --> G
```

Sources: [src/blacklist.cpp:208-213](), [src/blacklist.cpp:153-154]()

## Performance Impact

The blacklisting system provides significant performance improvements:

- **Reduced Analysis Time**: Skips complex library function analysis
- **Lower Memory Usage**: Avoids storing symbolic state for irrelevant code
- **Maintained Accuracy**: Preserves symbolic/taint information for user-controlled data
- **Automatic Operation**: Requires no manual intervention during analysis

The system's effectiveness depends on the comprehensiveness of the blacklist and the proportion of library function calls in the analyzed code. Applications with heavy use of standard library functions see the greatest performance improvements.

Sources: [docs/usage/blacklist.md:1-8](), [src/blacklist.cpp:30-113]()

---

# Page: Hex-Rays Integration

# Hex-Rays Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)
- [src/ponce_hexrays.cpp](src/ponce_hexrays.cpp)
- [src/ponce_hexrays.hpp](src/ponce_hexrays.hpp)
- [src/symVarTable.cpp](src/symVarTable.cpp)
- [src/symVarTable.hpp](src/symVarTable.hpp)

</details>



This document covers Ponce's integration with the Hex-Rays decompiler plugin for IDA Pro. The integration enables Ponce to display symbolic execution and taint analysis results directly within decompiled pseudocode, providing enhanced visualization of analysis results in a high-level code representation.

For information about Ponce's core symbolic execution capabilities, see [Symbolic Engine](#4.1). For details about the user interface components, see [User Interface](#5).

## Overview

Ponce's Hex-Rays integration is an optional feature that enhances the decompiler's pseudocode view by overlaying analysis results from symbolic execution and taint analysis. The integration works by registering callbacks with the Hex-Rays decompiler to intercept pseudocode generation events and inject comments, colors, and other visual indicators based on Ponce's analysis data.

The integration supports:
- Comment injection into pseudocode lines
- Background coloring of significant lines
- Address-to-pseudocode line mapping
- Cross-version compatibility with different IDA SDK versions

Sources: [src/ponce_hexrays.cpp:1-111](), [docs/misc/building.md:5-7]()

## Architecture and Components

The Hex-Rays integration consists of several key components that work together to bridge Ponce's analysis results with the decompiler's output:

```mermaid
graph TB
    subgraph "Hex-Rays Integration System"
        HexRaysCallback["ponce_hexrays_callback"]
        AddressMapper["get_compile_coord_by_ea"]
        CommentInjector["Comment Injection Logic"]
        ColorHandler["Background Color Handler"]
    end
    
    subgraph "Data Sources"
        PonceComments["ponce_comments map"]
        CmdOptions["cmdOptions"]
        GlobalState["Global Analysis State"]
    end
    
    subgraph "Hex-Rays API"
        HexRaysEvent["hxe_func_printed event"]
        CFuncT["cfunc_t structure"]
        PseudocodeView["Pseudocode View (sv[])"]
    end
    
    subgraph "IDA Pro SDK"
        FuncT["func_t structure"]
        ItemCoords["find_item_coords"]
        LineItems["get_line_item"]
    end
    
    HexRaysEvent --> HexRaysCallback
    HexRaysCallback --> AddressMapper
    HexRaysCallback --> CommentInjector
    HexRaysCallback --> ColorHandler
    
    AddressMapper --> CFuncT
    AddressMapper --> ItemCoords
    AddressMapper --> LineItems
    
    CommentInjector --> PseudocodeView
    ColorHandler --> PseudocodeView
    
    PonceComments --> CommentInjector
    PonceComments --> ColorHandler
    CmdOptions --> ColorHandler
    
    CFuncT --> FuncT
```

**Hex-Rays Integration Component Architecture**

The system operates through a callback mechanism where `ponce_hexrays_callback` intercepts the `hxe_func_printed` event and processes each function's pseudocode to add relevant analysis information.

Sources: [src/ponce_hexrays.cpp:56-110](), [src/ponce_hexrays.hpp:13-20]()

## Build Configuration

Hex-Rays support is conditionally compiled based on the `BUILD_HEXRAYS_SUPPORT` preprocessor definition. The build system allows disabling this feature for users who don't have the Hex-Rays decompiler:

| Configuration | Purpose | Requirements |
|---------------|---------|--------------|
| `BUILD_HEXRAYS_SUPPORT=ON` | Enable Hex-Rays integration | `hexrays.hpp` in IDA SDK |
| `BUILD_HEXRAYS_SUPPORT=OFF` | Disable Hex-Rays integration | None |

The integration requires the `hexrays.hpp` header file, which is typically found in the `plugins/hexrays_sdk/` directory of the IDA Pro installation.

```mermaid
graph LR
    subgraph "Build Process"
        CMakeConfig["CMake Configuration"]
        PreprocessorCheck["#ifdef BUILD_HEXRAYS_SUPPORT"]
        HexRaysHeader["hexrays.hpp"]
        CompileIntegration["Compile Integration Code"]
    end
    
    subgraph "Runtime Behavior"
        CheckPresence["hexrays_present flag"]
        RegisterCallback["install_hexrays_callback"]
        SkipIntegration["Skip Hex-Rays features"]
    end
    
    CMakeConfig --> PreprocessorCheck
    PreprocessorCheck --> HexRaysHeader
    HexRaysHeader --> CompileIntegration
    
    CompileIntegration --> CheckPresence
    CheckPresence --> RegisterCallback
    CheckPresence --> SkipIntegration
```

**Build Configuration Flow**

Sources: [src/ponce_hexrays.cpp:11](), [docs/misc/building.md:5-8](), [src/ponce_hexrays.hpp:13]()

## Address Mapping Mechanism

The core challenge of the Hex-Rays integration is mapping assembly addresses from Ponce's analysis to corresponding lines in the decompiled pseudocode. This is handled by the `get_compile_coord_by_ea` function, which provides version-specific implementations:

### IDA SDK 7.2+ Implementation

For newer SDK versions, the mapping uses the `find_closest_addr` and `find_item_coords` methods:

```mermaid
graph TD
    InputAddr["Input Address (ea_t addr)"]
    FindClosest["cfunc->body.find_closest_addr(addr)"]
    FindCoords["cfunc->find_item_coords(item, nullptr, &y)"]
    ReturnLine["Return Line Number (y)"]
    
    InputAddr --> FindClosest
    FindClosest --> FindCoords
    FindCoords --> ReturnLine
    
    FindClosest -->|"item == nullptr"| ReturnError["Return -1"]
    FindCoords -->|"coords not found"| ReturnError
```

**Modern Address Mapping (SDK 7.2+)**

### Legacy SDK Implementation

For older SDK versions, the function builds a manual mapping between addresses and line numbers:

```mermaid
graph TD
    subgraph "Legacy Mapping Process"
        GetPseudocode["cfunc->get_pseudocode()"]
        IterateLines["Iterate Each Line"]
        GetLineItem["cfunc->get_line_item()"]
        BuildMap["Build lnmap[ea] = line"]
        FindClosest["Find Closest Address"]
    end
    
    InputAddr["Input Address"] --> GetPseudocode
    GetPseudocode --> IterateLines
    IterateLines --> GetLineItem
    GetLineItem --> BuildMap
    BuildMap --> FindClosest
    FindClosest --> ReturnLine["Return Line Number"]
```

**Legacy Address Mapping (SDK < 7.2)**

Sources: [src/ponce_hexrays.cpp:20-53]()

## Comment and Color Integration

The callback system processes analysis results stored in the global `ponce_comments` map and applies them to the pseudocode view:

### Comment Processing

The system handles two types of comments for each analyzed address:

| Comment Type | Field | Display Format |
|--------------|-------|----------------|
| Primary Comment | `comment` | `// comment_text` (colored) |
| Snapshot Comment | `snapshot_comment` | `/* comment_text */` |

### Color Application

Background colors are applied based on analysis results, with special handling for executed instructions:

```mermaid
graph TB
    subgraph "Comment Processing Flow"
        PonceCommentsMap["ponce_comments map<address, insinfo>"]
        CheckFunction["func_contains(func, address)"]
        GetLineNumber["get_compile_coord_by_ea(cfunc, address)"]
        ProcessComment["Process Comment Data"]
        ApplyColor["Apply Background Color"]
    end
    
    subgraph "Comment Types"
        PrimaryComment["insinfo.comment"]
        SnapshotComment["insinfo.snapshot_comment"]
        ColorInfo["insinfo.color"]
    end
    
    subgraph "Pseudocode Updates"
        LineUpdate["cfunc->sv[y].line.cat_sprnt()"]
        ColorUpdate["cfunc->sv[y].bgcolor = color"]
        DuplicateCheck["already_commented_lines check"]
    end
    
    PonceCommentsMap --> CheckFunction
    CheckFunction --> GetLineNumber
    GetLineNumber --> ProcessComment
    
    ProcessComment --> PrimaryComment
    ProcessComment --> SnapshotComment
    ProcessComment --> ColorInfo
    
    PrimaryComment --> LineUpdate
    SnapshotComment --> LineUpdate
    ColorInfo --> ColorUpdate
    
    LineUpdate --> DuplicateCheck
    ColorUpdate --> DuplicateCheck
```

**Comment and Color Integration System**

The system includes duplicate prevention logic to ensure that multiple addresses mapping to the same pseudocode line don't result in redundant comments.

Sources: [src/ponce_hexrays.cpp:74-102]()

## Event Handling and Callback Registration

The integration uses Hex-Rays' event system to intercept pseudocode generation:

### Callback Function Signature

The callback function signature varies by IDA SDK version:

```c++
// SDK 7.0
int idaapi ponce_hexrays_callback(void*, hexrays_event_t event, va_list va)

// SDK 7.1+
ssize_t idaapi ponce_hexrays_callback(void*, hexrays_event_t event, va_list va)
```

### Event Processing

The callback specifically handles the `hxe_func_printed` event, which occurs when a function's pseudocode is generated:

```mermaid
graph TB
    subgraph "Event Processing"
        HexRaysEvent["hexrays_event_t event"]
        EventCheck["event == hxe_func_printed"]
        ExtractArgs["Extract va_list arguments"]
        GetCFunc["cfunc_t* cfunc"]
        GetMaturity["ctree_maturity_t mat"]
        GetFunction["func_t* func"]
    end
    
    subgraph "Processing Logic"
        IterateComments["Iterate ponce_comments"]
        CheckContainment["func_contains(func, address)"]
        MapToLine["get_compile_coord_by_ea()"]
        ApplyChanges["Apply Comments/Colors"]
    end
    
    HexRaysEvent --> EventCheck
    EventCheck --> ExtractArgs
    ExtractArgs --> GetCFunc
    ExtractArgs --> GetMaturity
    ExtractArgs --> GetFunction
    
    GetFunction --> IterateComments
    IterateComments --> CheckContainment
    CheckContainment --> MapToLine
    MapToLine --> ApplyChanges
```

**Event Handling Flow**

Sources: [src/ponce_hexrays.cpp:56-110](), [src/ponce_hexrays.hpp:15-19]()

## Integration Limitations and Considerations

The Hex-Rays integration has several important limitations and considerations:

### SDK Version Compatibility

The integration must handle differences between IDA SDK versions, particularly in address mapping functionality. The code includes conditional compilation blocks to accommodate these differences.

### Optional Dependency

Since Hex-Rays is a commercial add-on to IDA Pro, the integration is entirely optional and can be disabled at build time. The `hexrays_present` global variable tracks runtime availability.

### Address Mapping Accuracy

The accuracy of address-to-line mapping depends on the complexity of the decompiled code. Optimizations and code transformations in the decompiler may affect the precision of the mapping.

### Performance Considerations

The callback is invoked for every function decompilation, so the comment processing logic must be efficient to avoid impacting decompiler performance.

Sources: [src/ponce_hexrays.cpp:17](), [src/ponce_hexrays.cpp:22-51](), [docs/misc/building.md:7]()

---

# Page: SMT Solving and Constraint Manipulation

# SMT Solving and Constraint Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/ponce_hexrays.cpp](src/ponce_hexrays.cpp)
- [src/ponce_hexrays.hpp](src/ponce_hexrays.hpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/symVarTable.cpp](src/symVarTable.cpp)
- [src/symVarTable.hpp](src/symVarTable.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



This page covers Ponce's SMT (Satisfiability Modulo Theories) solving capabilities and constraint manipulation features. The SMT solver is used to find concrete input values that can drive execution down specific paths by solving symbolic expressions collected during program execution. For information about the underlying symbolic execution engine that generates these expressions, see [Symbolic Engine](#4.1). For details about the user interface for viewing symbolic variables, see [Symbolic Variable Management](#5.2).

## Core SMT Solving Architecture

Ponce's SMT solving system builds upon the Triton framework's constraint solving capabilities, providing an interface for generating concrete values from symbolic constraints and path conditions.

### SMT Solver Components

```mermaid
graph TD
    subgraph "SMT Solving Core"
        solve_formula["solve_formula()"]
        Input["Input class"]
        TritonSolver["Triton SMT Engine"]
    end
    
    subgraph "Path Constraints"
        PathConstraints["tritonCtx.getPathConstraints()"]
        BranchConstraints["getBranchConstraints()"]
        Predicates["getTakenPredicate()"]
    end
    
    subgraph "User Constraints"
        SymVarTable["ponce_table_chooser_t"]
        UserConstraints["constrains map"]
        ASTNodes["SharedAbstractNode"]
    end
    
    subgraph "Solution Application"
        set_SMT_solution["set_SMT_solution()"]
        MemoryInjection["Memory Value Setting"]
        RegisterInjection["Register Value Setting"]
    end
    
    solve_formula --> PathConstraints
    solve_formula --> UserConstraints
    solve_formula --> TritonSolver
    TritonSolver --> Input
    Input --> set_SMT_solution
    set_SMT_solution --> MemoryInjection
    set_SMT_solution --> RegisterInjection
    
    PathConstraints --> BranchConstraints
    PathConstraints --> Predicates
    UserConstraints --> ASTNodes
    SymVarTable --> UserConstraints
```

Sources: [src/solver.cpp:8-139](), [src/solver.hpp:9-29](), [src/symVarTable.cpp:31-62]()

### Formula Solving Process

The primary solving workflow combines path constraints with user-defined constraints to generate satisfiable models:

```mermaid
flowchart TD
    Start["solve_formula(pc, index)"] --> ValidateIndex["Validate path constraint index"]
    ValidateIndex --> BuildPrevious["Build previous constraints"]
    BuildPrevious --> AddUser["Add user constraints"]
    AddUser --> IterateConstraints["Iterate previous path constraints"]
    IterateConstraints --> BuildFinal["Build final expression"]
    BuildFinal --> CallSolver["tritonCtx.getModel()"]
    
    CallSolver --> CheckStatus{Solver Status}
    CheckStatus -->|SAT| ProcessModel["Process model solutions"]
    CheckStatus -->|UNSAT| ReportUnsat["Report UNSAT"]
    CheckStatus -->|TIMEOUT| ReportTimeout["Report timeout"]
    
    ProcessModel --> CreateInput["Create Input object"]
    CreateInput --> SetConcrete["Set concrete values"]
    SetConcrete --> Return["Return solutions vector"]
    
    ReportUnsat --> Return
    ReportTimeout --> Return
```

Sources: [src/solver.cpp:8-139]()

The `solve_formula` function implements this process by:

1. **Validation**: Ensures the requested path constraint index is valid
2. **Constraint Building**: Combines taken path predicates up to the target constraint
3. **User Constraints**: Incorporates any user-defined constraints from the symbolic variable table
4. **SMT Solving**: Uses Triton's SMT engine with configurable timeout
5. **Model Processing**: Converts satisfying assignments into concrete values

## Constraint Manipulation System

Ponce provides extensive facilities for manipulating constraints on symbolic variables, allowing users to guide the solver toward specific types of solutions.

### Symbolic Variable Constraint Management

```mermaid
graph LR
    subgraph "Constraint Sources"
        PathExec["Path Execution Constraints"]
        UserDefined["User-Defined Constraints"]
        CommonPresets["Common Constraint Presets"]
    end
    
    subgraph "Constraint Storage"
        ConstraintsMap["constrains map<usize, vector<tuple>>"]
        ASTContext["triton::ast::SharedAbstractNode"]
        StringRepr["String representations"]
    end
    
    subgraph "Constraint Operations"
        AddConstrain["ah_action_chooser_add_constrain_t"]
        RangeConstraints["bvsge/bvsle operations"]
        PresetConstraints["ASCII/Numeric/Alpha presets"]
    end
    
    PathExec --> ConstraintsMap
    UserDefined --> AddConstrain
    CommonPresets --> PresetConstraints
    
    AddConstrain --> RangeConstraints
    RangeConstraints --> ASTContext
    ASTContext --> ConstraintsMap
    ConstraintsMap --> StringRepr
```

Sources: [src/symVarTable.cpp:207-257](), [src/actions.cpp:610-694]()

### Constraint Types and Presets

The system supports several types of constraints that can be applied to symbolic variables:

| Constraint Type | Range | Use Case |
|----------------|-------|----------|
| Custom Range | User-defined bounds | Specific value restrictions |
| ASCII Printable | 0x20-0x7E | Text input validation |
| Numeric | 0x30-0x39 | Digit-only inputs |
| Uppercase Letters | 0x41-0x5A | Capital letter constraints |
| Lowercase Letters | 0x61-0x7A | Lowercase letter constraints |

Sources: [src/symVarTable.cpp:147-197]()

## Solution Injection and Path Manipulation

Once the SMT solver generates concrete values, Ponce provides mechanisms to inject these solutions into the running program and manipulate execution paths.

### Negate and Inject Operations

```mermaid
sequenceDiagram
    participant User
    participant Actions as "Action Handlers"
    participant Solver as "SMT Solver"
    participant Flags as "Flag Manipulation"
    participant Memory as "Memory/Registers"
    participant Snapshot as "Snapshot System"
    
    User->>Actions: Trigger negate & inject
    Actions->>Solver: solve_formula(pc, index)
    Solver->>Solver: Generate concrete values
    Solver-->>Actions: Return Input solutions
    
    Actions->>Flags: negate_flag_condition()
    Flags->>Flags: Modify CPU flags
    
    opt Restore Mode
        Actions->>Snapshot: restoreSnapshot()
    end
    
    Actions->>Memory: set_SMT_solution()
    Memory->>Memory: Update memory values
    Memory->>Memory: Update register values
```

Sources: [src/solver.cpp:400-439](), [src/actions.cpp:304-436]()

### Flag Negation System

The `negate_flag_condition` function handles the manipulation of CPU flags to force alternative branch paths:

```mermaid
graph TD
    BranchType{Branch Instruction Type}
    
    BranchType -->|JE/JNE| ZeroFlag["Toggle Zero Flag"]
    BranchType -->|JB/JAE| CarryFlag["Toggle Carry Flag"] 
    BranchType -->|JG/JLE| SignOverflow["Modify Sign/Overflow Flags"]
    BranchType -->|JA/JBE| CarryZero["Modify Carry/Zero Flags"]
    BranchType -->|JS/JNS| SignFlag["Toggle Sign Flag"]
    BranchType -->|JO/JNO| OverflowFlag["Toggle Overflow Flag"]
    BranchType -->|JP/JNP| ParityFlag["Toggle Parity Flag"]
    
    ZeroFlag --> FlagUpdate["set_reg_val()"]
    CarryFlag --> FlagUpdate
    SignOverflow --> FlagUpdate
    CarryZero --> FlagUpdate
    SignFlag --> FlagUpdate
    OverflowFlag --> FlagUpdate
    ParityFlag --> FlagUpdate
```

Sources: [src/solver.cpp:143-351]()

## User Interface Integration

The SMT solving system integrates with several UI components to provide user control over constraint solving and solution application.

### Action System Integration

```mermaid
graph TB
    subgraph "Context Menu Actions"
        SolveFormula["action_IDA_solve_formula_sub"]
        NegateInject["action_IDA_negate_and_inject"]
        NegateRestore["action_IDA_negate_inject_and_restore"]
    end
    
    subgraph "Symbolic Variable Actions"
        AddConstraint["action_chooser_add_constrain"]
        SetComment["action_chooser_comment"]
        ShowVariables["action_IDA_show_expressionsWindow"]
    end
    
    subgraph "Dynamic Menu Population"
        UICallback["ui_callback()"]
        PathConstraintCheck["Path constraint analysis"]
        MenuGeneration["Dynamic menu creation"]
    end
    
    SolveFormula --> UICallback
    NegateInject --> UICallback
    AddConstraint --> ShowVariables
    UICallback --> PathConstraintCheck
    PathConstraintCheck --> MenuGeneration
```

Sources: [src/actions.cpp:865-969](), [src/callbacks.cpp:211-414]()

### Dynamic Menu System

The UI callback system dynamically generates solve formula menus based on available path constraints:

- **Single Branch**: Direct "Solve formula to take ADDRESS" option
- **Multiple Branches**: Submenu with individual options for each branch
- **Many Branches**: Limited display with arbitrary selection option for performance

Sources: [src/callbacks.cpp:311-414]()

## Configuration and Optimization

The SMT solving system provides several configuration options to balance solving performance with solution quality.

### Solver Configuration Options

| Setting | Default | Purpose |
|---------|---------|---------|
| `solver_timeout` | 10 seconds | Maximum time for SMT solving |
| `AST_OPTIMIZATIONS` | false | Enable Triton AST optimizations |
| `CONSTANT_FOLDING` | false | Enable constant folding optimizations |
| `showExtraDebugInfo` | false | Display SMT-LIB formulas |

Sources: [src/globals.hpp:68-78](), [src/solver.cpp:62-68]()

### Integration with Triton Framework

```mermaid
graph LR
    subgraph "Ponce Layer"
        SolverCpp["solver.cpp"]
        ActionHandlers["Action Handlers"]
        UIComponents["UI Components"]
    end
    
    subgraph "Triton Framework"
        TritonContext["triton::Context"]
        ASTContext["AST Context"]
        SMTEngine["SMT Engine"]
        PathConstraints["Path Constraints"]
    end
    
    subgraph "Backend Solvers"
        Z3["Z3 Solver"]
        Bitwuzla["Bitwuzla (optional)"]
    end
    
    SolverCpp --> TritonContext
    ActionHandlers --> TritonContext
    TritonContext --> ASTContext
    TritonContext --> SMTEngine
    TritonContext --> PathConstraints
    SMTEngine --> Z3
    SMTEngine --> Bitwuzla
```

Sources: [src/triton_logic.cpp:184-230](), [src/solver.cpp:22-34]()

The SMT solving system leverages Triton's built-in constraint collection and AST manipulation capabilities, providing a high-level interface for interactive constraint solving during reverse engineering workflows.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-linux.yml](.github/workflows/ci-linux.yml)
- [.github/workflows/ci-macos.yml](.github/workflows/ci-macos.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)

</details>



This document covers Ponce's build system architecture, including the CMake configuration, dependency management, continuous integration pipeline, and platform-specific build requirements. The build system supports cross-platform compilation for Windows, macOS, and Linux with multiple IDA SDK versions.

For information about installation and basic configuration, see [Getting Started](#2). For development-specific topics, see [Development and Troubleshooting](#8).

## Overview

Ponce uses CMake as its primary build system with vcpkg for dependency management and GitHub Actions for automated builds. The build system supports multiple IDA Pro SDK versions (7.0 through 8.1) and generates both 32-bit and 64-bit plugin binaries for each supported platform.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Source Control"
        GitHub["GitHub Repository<br/>illera88/Ponce"]
        Submodules["Git Submodules"]
    end
    
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt<br/>Main build configuration"]
        VcpkgManifest["vcpkg.json<br/>Dependency manifest"]
        BuildOptions["Build Options<br/>-DBUILD_HEXRAYS_SUPPORT<br/>-DSTATICLIB<br/>-DIDASDK_ROOT_DIR"]
    end
    
    subgraph "Dependencies"
        TritonFramework["triton::triton<br/>Symbolic execution engine"]
        IDASdk["IDA SDK<br/>Multiple versions<br/>7.0 - 8.1"]
        HexRaysSDK["Hex-Rays SDK<br/>hexrays.hpp<br/>Optional"]
        Z3Solver["Z3 SMT Solver<br/>Via Triton dependency"]
    end
    
    subgraph "Build Targets"
        Ponce32["Ponce<br/>32-bit IDA plugin"]
        Ponce64["Ponce64<br/>64-bit IDA plugin"]
        Examples["Examples<br/>crackme_hash<br/>crackme_xor<br/>fread_SAGE<br/>long_time_to_solve"]
    end
    
    subgraph "Output Artifacts"
        WindowsDLL["Ponce.dll / Ponce64.dll<br/>Windows plugins"]
        LinuxSO["Ponce.so / Ponce64.so<br/>Linux plugins"]
        MacOSDylib["Ponce.dylib / Ponce64.dylib<br/>macOS plugins"]
        DebugSymbols["PDB files<br/>Windows debug symbols"]
    end
    
    GitHub --> CMakeLists
    CMakeLists --> BuildOptions
    CMakeLists --> TritonFramework
    CMakeLists --> IDASdk
    CMakeLists --> HexRaysSDK
    BuildOptions --> Ponce32
    BuildOptions --> Ponce64
    BuildOptions --> Examples
    Ponce32 --> WindowsDLL
    Ponce32 --> LinuxSO
    Ponce32 --> MacOSDylib
    Ponce64 --> WindowsDLL
    Ponce64 --> LinuxSO
    Ponce64 --> MacOSDylib
    Ponce32 --> DebugSymbols
    Ponce64 --> DebugSymbols
```

Sources: [CMakeLists.txt:1-207](), [.github/workflows/ci-windows.yml:1-98](), [.github/workflows/ci-macos.yml:1-195](), [.github/workflows/ci-linux.yml:1-195]()

## CMake Build Configuration

The primary build configuration is defined in `CMakeLists.txt`, which sets up a modern CMake project with C++17 standard requirements and cross-platform support. The build system creates two main targets: `Ponce` for 32-bit EA and `Ponce64` for 64-bit EA.

### Core Build Targets

| Target | Description | Preprocessor Definitions |
|--------|-------------|--------------------------|
| `Ponce` | 32-bit IDA plugin | `__X64__`, `__IDP__` |
| `Ponce64` | 64-bit IDA plugin | `__X64__`, `__IDP__`, `__EA64__` |

The build system automatically detects the target platform and applies appropriate compiler flags and library linking:

**CMake Target Configuration**

```mermaid
graph LR
    subgraph "Source Files"
        SourceGlob["file(GLOB PONCE_SOURCE_FILES src/*.cpp)"]
        HeaderGlob["file(GLOB PONCE_HEADER_FILES src/*.hpp)"]
    end
    
    subgraph "Build Targets"
        PonceTarget["add_library(Ponce SHARED)"]
        Ponce64Target["add_library(Ponce64 SHARED)"]
    end
    
    subgraph "Dependencies"
        TritonLink["target_link_libraries(triton::triton)"]
        IDASdkLink["IDA SDK Libraries<br/>idasdk_ea32<br/>idasdk_ea64"]
    end
    
    subgraph "Platform Definitions"
        WindowsDefs["__NT__<br/>Windows specific"]
        MacOSDefs["__MAC__<br/>USE_DANGEROUS_FUNCTIONS<br/>USE_STANDARD_FILE_FUNCTIONS"]
        LinuxDefs["__LINUX__<br/>USE_DANGEROUS_FUNCTIONS"]
    end
    
    SourceGlob --> PonceTarget
    HeaderGlob --> PonceTarget
    SourceGlob --> Ponce64Target
    HeaderGlob --> Ponce64Target
    
    PonceTarget --> TritonLink
    Ponce64Target --> TritonLink
    PonceTarget --> IDASdkLink
    Ponce64Target --> IDASdkLink
    
    PonceTarget --> WindowsDefs
    PonceTarget --> MacOSDefs
    PonceTarget --> LinuxDefs
    Ponce64Target --> WindowsDefs
    Ponce64Target --> MacOSDefs
    Ponce64Target --> LinuxDefs
```

Sources: [CMakeLists.txt:24-33](), [CMakeLists.txt:114-133](), [CMakeLists.txt:135-163]()

### Dependency Management

The build system requires several key dependencies:

1. **IDA SDK**: Specified via `IDASDK_ROOT_DIR` cache variable
2. **Triton Framework**: Located via `find_package(triton CONFIG REQUIRED)`
3. **Hex-Rays SDK** (optional): Found via `find_file(HEXRAYS_PATH hexrays.hpp)`

Platform-specific library paths are automatically resolved:

```cpp
// Windows
set(idasdk_ea32 "${IDASDK_ROOT_DIR}/lib/x64_win_vc_32/ida.lib")
set(idasdk_ea64 "${IDASDK_ROOT_DIR}/lib/x64_win_vc_64/ida.lib")

// macOS
set(idasdk_ea32 "${IDASDK_ROOT_DIR}/lib/x64_mac_gcc_32/libida.dylib")
set(idasdk_ea64 "${IDASDK_ROOT_DIR}/lib/x64_mac_gcc_64/libida64.dylib")

// Linux
set(idasdk_ea32 "${IDASDK_ROOT_DIR}/lib/x64_linux_gcc_32/libida.so")
set(idasdk_ea64 "${IDASDK_ROOT_DIR}/lib/x64_linux_gcc_64/libida64.so")
```

Sources: [CMakeLists.txt:38-60](), [CMakeLists.txt:75-76](), [CMakeLists.txt:100-108]()

## Platform-Specific Configurations

### Windows Configuration

Windows builds use Visual Studio 2019 with static runtime linking and MSVC-specific optimizations:

- **Runtime Library**: `MultiThreaded` (static)
- **Parallel Compilation**: `/MP` flag enabled
- **Output Extension**: `.dll`
- **Debug Symbols**: `.pdb` files generated

### macOS Configuration

macOS builds support both GCC and Clang compilers with specific optimizations:

- **Dead Code Stripping**: `-dead_strip` linker flag
- **Output Extension**: `.dylib`
- **Library Prefix**: Removed via `SET_TARGET_PROPERTIES(PREFIX "")`
- **Compiler Selection**: Automatic based on `USE_CLANG` option

### Linux Configuration

Linux builds include function and data section optimization:

- **Compiler Flags**: `-ffunction-sections -fdata-sections`
- **Linker Flags**: `-s -Wl,--gc-sections` for release builds
- **Output Extension**: `.so`
- **Position Independent Code**: Disabled via `CMAKE_POSITION_INDEPENDENT_CODE OFF`

Sources: [CMakeLists.txt:135-163](), [CMakeLists.txt:167-180]()

## Continuous Integration Pipeline

The CI/CD pipeline uses GitHub Actions with three platform-specific workflows that build Ponce for multiple IDA SDK versions simultaneously.

**CI/CD Workflow Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PushEvent["git push<br/>Any branch"]
        PREvent["Pull Request<br/>Any target branch"]
        ReleaseEvent["GitHub Release<br/>created event"]
    end
    
    subgraph "Platform Workflows"
        WindowsCI[".github/workflows/ci-windows.yml<br/>windows-2019<br/>Visual Studio 16 2019"]
        MacOSCI[".github/workflows/ci-macos.yml<br/>macos-latest<br/>GCC/Clang"]
        LinuxCI[".github/workflows/ci-linux.yml<br/>ubuntu-latest<br/>GCC"]
    end
    
    subgraph "Build Process"
        VcpkgInstall["vcpkg install triton<br/>--triplet x64-windows-static"]
        SDKClone["git clone IDA-SDKs<br/>illera88/IDA-SDKs"]
        SDKExtract["Extract SDK versions<br/>idasdk70.zip - idasdk81.zip"]
        MultiSDKBuild["Build for all SDKs<br/>cmake -S . -B build_x64_X.Y<br/>cmake --build --config Release"]
    end
    
    subgraph "Artifacts"
        WindowsArtifacts["Ponce.dll<br/>Ponce64.dll<br/>build_x64_*/Release/"]
        MacOSArtifacts["Ponce.dylib<br/>Ponce64.dylib<br/>build_x64_*/"]
        LinuxArtifacts["Ponce.so<br/>Ponce64.so<br/>build_x64_*/"]
    end
    
    subgraph "Release Packaging"
        DownloadArtifacts["Download all artifacts<br/>actions/download-artifact@v2"]
        CreateZip["zip -r ponce-$VERSION-$PLATFORM.zip"]
        UploadRelease["actions/upload-release-asset@v1<br/>Attach to GitHub release"]
    end
    
    PushEvent --> WindowsCI
    PushEvent --> MacOSCI
    PushEvent --> LinuxCI
    PREvent --> WindowsCI
    PREvent --> MacOSCI
    PREvent --> LinuxCI
    ReleaseEvent --> WindowsCI
    ReleaseEvent --> MacOSCI
    ReleaseEvent --> LinuxCI
    
    WindowsCI --> VcpkgInstall
    MacOSCI --> VcpkgInstall
    LinuxCI --> VcpkgInstall
    
    VcpkgInstall --> SDKClone
    SDKClone --> SDKExtract
    SDKExtract --> MultiSDKBuild
    
    MultiSDKBuild --> WindowsArtifacts
    MultiSDKBuild --> MacOSArtifacts
    MultiSDKBuild --> LinuxArtifacts
    
    ReleaseEvent --> DownloadArtifacts
    DownloadArtifacts --> CreateZip
    CreateZip --> UploadRelease
```

Sources: [.github/workflows/ci-windows.yml:1-98](), [.github/workflows/ci-macos.yml:1-195](), [.github/workflows/ci-linux.yml:1-195]()

### Multi-SDK Build Strategy

Each CI workflow automatically detects and builds against all available IDA SDK versions:

```bash
# Extract SDK versions from zip files
for f in idasdk*.zip; do
  if [[ "$f" =~ idasdk([0-9])([0-9])\.zip ]]; then
    major="${BASH_REMATCH[1]}"
    minor="${BASH_REMATCH[2]}"
    versions+=("${major}.${minor}")
    # Build for each version
    cmake -S . -B build_x64_${major}.${minor} \
      -DIDASDK_ROOT_DIR="./idasdk${major}${minor}" \
      -DSTATICLIB=ON -DCMAKE_BUILD_TYPE=Release
  fi
done
```

This approach ensures compatibility across IDA Pro versions 7.0 through 8.1 without manual configuration.

Sources: [.github/workflows/ci-windows.yml:26-56](), [.github/workflows/ci-macos.yml:21-54](), [.github/workflows/ci-linux.yml:21-54]()

## Build Options and Configuration

### Key CMake Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_EXAMPLES` | `ON` | Build example executables |
| `BUILD_HEXRAYS_SUPPORT` | `ON` | Enable Hex-Rays decompiler integration |
| `STATICLIB` | `OFF` | Use static runtime libraries |
| `IDASDK_ROOT_DIR` | Required | Path to extracted IDA SDK |
| `IDA_INSTALLED_DIR` | Optional | Auto-copy plugins to IDA installation |

### Example Build Commands

**Windows (Visual Studio)**:
```bash
cmake -S . -B build -DIDASDK_ROOT_DIR="./idasdk80" -DSTATICLIB=ON \
  -DCMAKE_BUILD_TYPE=Release -G "Visual Studio 16 2019" -A x64 \
  -DVCPKG_TARGET_TRIPLET="x64-windows-static" \
  -DCMAKE_TOOLCHAIN_FILE="$VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake"
cmake --build build --config Release --parallel 2
```

**macOS/Linux**:
```bash
cmake -S . -B build -DIDASDK_ROOT_DIR="./idasdk80" -DSTATICLIB=ON \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake"
cmake --build build --config Release --parallel 2
```

Sources: [CMakeLists.txt:8-11](), [.github/workflows/ci-windows.yml:53-54](), [.github/workflows/ci-macos.yml:52-53]()

### Post-Build Processing

The build system includes several post-build steps:

1. **Symbol Stripping** (Linux/macOS): Uses `strip -S` for release builds
2. **Automatic Installation**: Copies plugins to IDA installation directory if `IDA_INSTALLED_DIR` is set
3. **Debug Symbol Handling**: Copies `.pdb` files on Windows for debugging support

Sources: [CMakeLists.txt:167-206]()

## Advanced Build Features

### Example Projects

When `BUILD_EXAMPLES` is enabled, the build system compiles several demonstration programs:

- `crackme_hash`: Hash-based crackme example
- `crackme_xor`: XOR-based crackme example  
- `fread_SAGE`: File reading with SAGE technique
- `long_time_to_solve`: Performance testing example

These examples are organized in Visual Studio folders for better project management.

### Hex-Rays Integration

The optional Hex-Rays support requires `hexrays.hpp` to be present in the IDA SDK include directory. When enabled, it adds `BUILD_HEXRAYS_SUPPORT` preprocessor definition to both build targets.

Sources: [CMakeLists.txt:78-108]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-linux.yml](.github/workflows/ci-linux.yml)
- [.github/workflows/ci-macos.yml](.github/workflows/ci-macos.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)

</details>



This document covers Ponce's CMake-based build system, including dependency management, platform-specific configurations, and integration with continuous integration pipelines. The build system creates two plugin variants (32-bit and 64-bit) for multiple IDA Pro SDK versions across Windows, macOS, and Linux platforms.

For information about the continuous integration pipeline and automated builds, see [Continuous Integration](#7.2).

## Build System Overview

Ponce uses CMake 3.15+ as its primary build system, creating two shared library targets that serve as IDA Pro plugins. The build configuration manages complex dependencies including the IDA SDK, Triton symbolic execution framework, and optional Hex-Rays decompiler support.

```mermaid
graph TD
    CMakeLists["CMakeLists.txt"]
    
    subgraph "Build Targets"
        Ponce32["Ponce (32-bit)"]
        Ponce64["Ponce64 (64-bit)"]
    end
    
    subgraph "Required Dependencies"
        IDASDK["IDA SDK"]
        Triton["Triton Framework"]
    end
    
    subgraph "Optional Dependencies"
        HexRays["Hex-Rays SDK"]
        Examples["Example Executables"]
    end
    
    subgraph "Platform Libraries"
        WindowsLibs["Windows: ida.lib"]
        LinuxLibs["Linux: libida.so/libida64.so"]
        MacLibs["macOS: libida.dylib/libida64.dylib"]
    end
    
    CMakeLists --> Ponce32
    CMakeLists --> Ponce64
    
    IDASDK --> WindowsLibs
    IDASDK --> LinuxLibs
    IDASDK --> MacLibs
    
    WindowsLibs --> Ponce32
    WindowsLibs --> Ponce64
    LinuxLibs --> Ponce32
    LinuxLibs --> Ponce64
    MacLibs --> Ponce32
    MacLibs --> Ponce64
    
    Triton --> Ponce32
    Triton --> Ponce64
    
    HexRays -.-> Ponce32
    HexRays -.-> Ponce64
    
    CMakeLists --> Examples
```

Sources: [CMakeLists.txt:1-207]()

## Core Target Configuration

The build system defines two primary shared library targets that compile identical source code with different architecture-specific preprocessor definitions.

### Target Creation and Source Files

Both targets are built from the same source base, with the build system automatically discovering all source and header files in the `src/` directory:

| Target | Architecture | Key Definitions |
|--------|-------------|----------------|
| `Ponce` | 32-bit | `__X64__`, `__IDP__` |
| `Ponce64` | 64-bit | `__X64__`, `__IDP__`, `__EA64__` |

The `__EA64__` definition distinguishes the 64-bit version for IDA Pro's effective address handling.

```mermaid
graph LR
    subgraph "Source Discovery"
        SrcGlob["file(GLOB PONCE_SOURCE_FILES src/*.cpp)"]
        HdrGlob["file(GLOB PONCE_HEADER_FILES src/*.hpp)"]
    end
    
    subgraph "Target Creation"
        CreatePonce["add_library(Ponce SHARED)"]
        CreatePonce64["add_library(Ponce64 SHARED)"]
    end
    
    subgraph "Preprocessor Definitions"
        Ponce32Defs["__X64__, __IDP__"]
        Ponce64Defs["__X64__, __IDP__, __EA64__"]
    end
    
    SrcGlob --> CreatePonce
    SrcGlob --> CreatePonce64
    HdrGlob --> CreatePonce
    HdrGlob --> CreatePonce64
    
    CreatePonce --> Ponce32Defs
    CreatePonce64 --> Ponce64Defs
```

Sources: [CMakeLists.txt:24-33](), [CMakeLists.txt:132-133]()

## Dependency Management

### IDA SDK Integration

The build system requires the `IDASDK_ROOT_DIR` cache variable to locate IDA SDK installations. Platform-specific library paths are automatically resolved:

```mermaid
graph TD
    IDASdkRoot["IDASDK_ROOT_DIR cache variable"]
    
    subgraph "Platform Detection"
        Win32["WIN32"]
        Apple["APPLE"] 
        Unix["UNIX AND NOT APPLE"]
    end
    
    subgraph "Library Path Resolution"
        WinLibs["x64_win_vc_32/ida.lib<br/>x64_win_vc_64/ida.lib"]
        MacLibs["x64_mac_gcc_32/libida.dylib<br/>x64_mac_gcc_64/libida64.dylib"]
        LinuxLibs["x64_linux_gcc_32/libida.so<br/>x64_linux_gcc_64/libida64.so"]
    end
    
    IDASdkRoot --> Win32
    IDASdkRoot --> Apple
    IDASdkRoot --> Unix
    
    Win32 --> WinLibs
    Apple --> MacLibs
    Unix --> LinuxLibs
    
    WinLibs --> LinkTargets["Link to Ponce/Ponce64"]
    MacLibs --> LinkTargets
    LinuxLibs --> LinkTargets
```

On macOS, the build system supports both GCC and Clang toolchains, with Clang required for IDA SDK 7.3+.

Sources: [CMakeLists.txt:38-73](), [CMakeLists.txt:118-130]()

### Triton Framework Integration

Triton is located using CMake's `find_package` mechanism with the `CONFIG` mode, typically through vcpkg integration:

```cmake
find_package(triton CONFIG REQUIRED)
```

The framework is linked to both targets using the modern CMake target syntax `triton::triton`.

Sources: [CMakeLists.txt:76](), [CMakeLists.txt:121](), [CMakeLists.txt:128]()

### Optional Hex-Rays Support

Hex-Rays decompiler integration is controlled by the `BUILD_HEXRAYS_SUPPORT` option (default: ON). The build system searches for `hexrays.hpp` in the IDA SDK include directory:

```mermaid
graph TD
    HexRaysOption["BUILD_HEXRAYS_SUPPORT option"]
    
    FindHeader["find_file(HEXRAYS_PATH hexrays.hpp)"]
    
    HexRaysOption --> FindHeader
    
    HeaderFound{"hexrays.hpp found?"}
    HeaderNotFound{"Header missing"}
    
    FindHeader --> HeaderFound
    FindHeader --> HeaderNotFound
    
    HeaderFound --> AddDefinition["target_compile_definitions<br/>BUILD_HEXRAYS_SUPPORT"]
    HeaderNotFound --> FatalError["FATAL_ERROR message"]
    
    DisableOption["BUILD_HEXRAYS_SUPPORT=OFF"] --> SkipHexRays["Skip Hex-Rays integration"]
```

Sources: [CMakeLists.txt:9](), [CMakeLists.txt:100-108]()

## Platform-Specific Configuration

### Compiler Definitions and Flags

Each platform receives specific preprocessor definitions and compiler flags:

| Platform | Definitions | Additional Flags |
|----------|------------|------------------|
| Windows | `__NT__` | `/MP` (multi-processor compilation) |
| macOS | `__MAC__`, `USE_DANGEROUS_FUNCTIONS`, `USE_STANDARD_FILE_FUNCTIONS` | `-dead_strip` (release) |
| Linux | `__LINUX__`, `USE_DANGEROUS_FUNCTIONS` | `-ffunction-sections`, `-fdata-sections`, `-Wl,--gc-sections` |

### Plugin File Extensions and Naming

The build system automatically configures the correct file extension and prevents library prefixes:

```mermaid
graph LR
    subgraph "Platform Detection"
        Windows["Windows"]
        macOS["macOS"]
        Linux["Linux"]
    end
    
    subgraph "Extension Configuration"
        DllExt["PLUGIN_EXTENSION = dll"]
        DylibExt["PLUGIN_EXTENSION = dylib"]
        SoExt["PLUGIN_EXTENSION = so"]
    end
    
    subgraph "Prefix Removal"
        NoPrefix["SET_TARGET_PROPERTIES PREFIX \"\""]
    end
    
    Windows --> DllExt
    macOS --> DylibExt
    macOS --> NoPrefix
    Linux --> SoExt
    Linux --> NoPrefix
```

Sources: [CMakeLists.txt:135-163]()

## Build Options and Features

### Optional Components

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_EXAMPLES` | ON | Build example executables |
| `BUILD_HEXRAYS_SUPPORT` | ON | Enable Hex-Rays decompiler integration |
| `IDA_INSTALLED_DIR` | (empty) | Auto-copy plugins to IDA installation |

### Example Executables

When `BUILD_EXAMPLES` is enabled, the build system creates four example executables demonstrating Triton usage:

- `crackme_hash`
- `crackme_xor` 
- `fread_SAGE`
- `long_time_to_solve`

Sources: [CMakeLists.txt:78-97]()

### Development Features

#### Symbol Stripping

On Unix-like systems, the build system automatically strips debugging symbols from release builds using `/usr/bin/strip`:

```mermaid
graph TD
    UnixCheck["NOT WIN32"]
    StripExists["EXISTS /usr/bin/strip"]
    ReleaseMode["CMAKE_BUILD_TYPE STREQUAL Release"]
    
    UnixCheck --> StripExists
    StripExists --> ReleaseMode
    
    ReleaseMode --> AddStripCommand["add_custom_command<br/>strip -S target"]
```

#### Auto-deployment

When `IDA_INSTALLED_DIR` is specified, built plugins are automatically copied to the IDA installation's plugins directory with correct naming conventions.

Sources: [CMakeLists.txt:167-180](), [CMakeLists.txt:182-206]()

## Continuous Integration Integration

The CMake configuration integrates seamlessly with the CI/CD pipeline through standardized command-line parameters:

### Multi-SDK Build Pattern

The CI system builds against multiple IDA SDK versions using a consistent pattern:

```bash
cmake -S . -B $builddir \
  -DIDASDK_ROOT_DIR="./$sdkdir" \
  -DSTATICLIB=ON \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake"
```

### Platform-Specific Variations

| Platform | Generator | Additional Flags |
|----------|-----------|-----------------|
| Windows | Visual Studio 16 2019 | `-A x64`, `-DVCPKG_TARGET_TRIPLET=x64-windows-static` |
| macOS | Default | Standard vcpkg integration |
| Linux | Default | Standard vcpkg integration |

Sources: [.github/workflows/ci-windows.yml:53](), [.github/workflows/ci-macos.yml:52](), [.github/workflows/ci-linux.yml:52]()

## Build Artifacts and Output Structure

The build system generates the following artifacts per IDA SDK version:

```mermaid
graph TD
    subgraph "Build Directory Structure"
        BuildRoot["build_x64_X.Y/"]
        ReleaseDir["Release/ (Windows only)"]
        Artifacts["Plugin Files"]
    end
    
    subgraph "Output Files"
        Ponce32File["Ponce.dll/dylib/so"]
        Ponce64File["Ponce64.dll/dylib/so"]
        SymbolFiles["*.pdb (Windows Debug)"]
    end
    
    BuildRoot --> ReleaseDir
    BuildRoot --> Artifacts
    ReleaseDir --> Ponce32File
    ReleaseDir --> Ponce64File
    Artifacts --> Ponce32File
    Artifacts --> Ponce64File
    ReleaseDir --> SymbolFiles
```

The naming convention ensures compatibility with IDA Pro's plugin loading mechanism while maintaining version-specific separation during the build process.

Sources: [.github/workflows/ci-windows.yml:64-65](), [.github/workflows/ci-macos.yml:60-62](), [.github/workflows/ci-linux.yml:60-62]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/ci-linux.yml](.github/workflows/ci-linux.yml)
- [.github/workflows/ci-macos.yml](.github/workflows/ci-macos.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document covers Ponce's automated build and release infrastructure, including the multi-platform CI/CD pipeline that builds the plugin against multiple IDA Pro SDK versions and manages dependencies through vcpkg. The system ensures compatibility across Windows, macOS, and Linux platforms while supporting IDA Pro versions 7.0 through 8.1.

For information about the build system configuration and CMake setup, see [CMake Build Configuration](#7.1).

## CI Architecture Overview

Ponce uses GitHub Actions as the primary CI/CD platform with workflows for each supported operating system. Each workflow builds the plugin against multiple IDA SDK versions and publishes artifacts for distribution.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push Events"]
        PR["Pull Requests"] 
        Release["Release Creation"]
    end
    
    subgraph "GitHub Actions Workflows"
        WindowsCI["ci-windows.yml<br/>Windows 2019"]
        MacOSCI["ci-macos.yml<br/>macOS Latest"]
        LinuxCI["ci-linux.yml<br/>Ubuntu Latest"]
    end
    
    subgraph "Build Dependencies"
        VcpkgTriton["vcpkg install triton"]
        IDASDKs["IDA-SDKs Repository<br/>Private Repo"]
        CMakeBuild["CMakeLists.txt<br/>Build Configuration"]
    end
    
    subgraph "Build Matrix"
        Win32Build["Ponce.dll"]
        Win64Build["Ponce64.dll"]
        Mac32Build["Ponce.dylib"] 
        Mac64Build["Ponce64.dylib"]
        Linux32Build["Ponce.so"]
        Linux64Build["Ponce64.so"]
    end
    
    subgraph "Artifact Management"
        WindowsArtifacts["ponce-windows-artifacts"]
        MacOSArtifacts["ponce-macos-artifacts"]
        LinuxArtifacts["ponce-linux-artifacts"]
        ReleaseAssets["Release ZIP Files<br/>ponce-{version}-{platform}.zip"]
    end
    
    Push --> WindowsCI
    Push --> MacOSCI  
    Push --> LinuxCI
    PR --> WindowsCI
    PR --> MacOSCI
    PR --> LinuxCI
    Release --> WindowsCI
    Release --> MacOSCI
    Release --> LinuxCI
    
    WindowsCI --> VcpkgTriton
    MacOSCI --> VcpkgTriton
    LinuxCI --> VcpkgTriton
    
    WindowsCI --> IDASDKs
    MacOSCI --> IDASDKs
    LinuxCI --> IDASDKs
    
    WindowsCI --> CMakeBuild
    MacOSCI --> CMakeBuild
    LinuxCI --> CMakeBuild
    
    WindowsCI --> Win32Build
    WindowsCI --> Win64Build
    MacOSCI --> Mac32Build
    MacOSCI --> Mac64Build
    LinuxCI --> Linux32Build
    LinuxCI --> Linux64Build
    
    Win32Build --> WindowsArtifacts
    Win64Build --> WindowsArtifacts
    Mac32Build --> MacOSArtifacts
    Mac64Build --> MacOSArtifacts
    Linux32Build --> LinuxArtifacts
    Linux64Build --> LinuxArtifacts
    
    WindowsArtifacts --> ReleaseAssets
    MacOSArtifacts --> ReleaseAssets
    LinuxArtifacts --> ReleaseAssets
```

Sources: [.github/workflows/ci-windows.yml:1-98](), [.github/workflows/ci-macos.yml:1-195](), [.github/workflows/ci-linux.yml:1-195]()

## Multi-Platform Build Workflows

### Windows Build Pipeline

The Windows workflow runs on `windows-2019` and uses Visual Studio 2019 for compilation. It configures vcpkg to use static linking for the Triton dependency and builds against all available IDA SDK versions.

```mermaid
flowchart TD
    CheckoutCode["Checkout Repository<br/>actions/checkout@v1<br/>with submodules"]
    InstallTriton["Install Triton Dependencies<br/>vcpkg install triton<br/>--triplet x64-windows-static"]
    CloneSDKs["Clone IDA-SDKs Repository<br/>Private repository access<br/>via GITHUB_TOKEN"]
    ExtractVersions["Extract SDK Versions<br/>Parse idasdk*.zip files<br/>Extract major.minor versions"]
    BuildMatrix["Build for All SDK Versions<br/>cmake -G 'Visual Studio 16 2019'<br/>cmake --build --config Release"]
    UploadArtifacts["Upload Build Artifacts<br/>Ponce.dll + Ponce64.dll<br/>from all build directories"]
    
    CheckoutCode --> InstallTriton
    InstallTriton --> CloneSDKs
    CloneSDKs --> ExtractVersions
    ExtractVersions --> BuildMatrix
    BuildMatrix --> UploadArtifacts
```

The workflow dynamically discovers available IDA SDK versions by parsing filenames matching the pattern `idasdk[0-9][0-9].zip` and extracts version numbers for matrix builds.

Sources: [.github/workflows/ci-windows.yml:11-66]()

### macOS and Linux Build Pipelines

Both macOS and Linux workflows follow similar patterns but use platform-specific configurations. The macOS workflow runs on `macos-latest` while Linux uses `ubuntu-latest`.

Key differences include:
- **Compiler Configuration**: macOS supports both GCC and Clang compilation paths based on IDA SDK version requirements
- **Library Extensions**: `.dylib` for macOS, `.so` for Linux, `.dll` for Windows  
- **Archive Tools**: Uses `unzip` on Unix systems vs `7z.exe` on Windows
- **Static Linking**: All platforms use static linking with vcpkg triplets

Sources: [.github/workflows/ci-macos.yml:38-54](), [.github/workflows/ci-linux.yml:38-54]()

## IDA SDK Version Matrix

The CI system builds against multiple IDA Pro SDK versions to ensure compatibility across different IDA installations. The version detection logic extracts major and minor version numbers from SDK archive filenames.

| IDA Version | SDK Archive | Build Directory | Supported Platforms |
|-------------|-------------|-----------------|-------------------|
| 7.0 | `idasdk70.zip` | `build_x64_7.0` | Windows, macOS, Linux |
| 7.1 | `idasdk71.zip` | `build_x64_7.1` | Windows, macOS, Linux |
| 7.2 | `idasdk72.zip` | `build_x64_7.2` | Windows, macOS, Linux |
| 7.3 | `idasdk73.zip` | `build_x64_7.3` | Windows, macOS, Linux |
| 7.4 | `idasdk74.zip` | `build_x64_7.4` | Windows, macOS, Linux |
| 7.5 | `idasdk75.zip` | `build_x64_7.5` | Windows, macOS, Linux |
| 7.6 | `idasdk76.zip` | `build_x64_7.6` | Windows, macOS, Linux |
| 7.7 | `idasdk77.zip` | `build_x64_7.7` | Windows, macOS, Linux |
| 8.0 | `idasdk80.zip` | `build_x64_8.0` | Windows, macOS, Linux |
| 8.1 | `idasdk81.zip` | `build_x64_8.1` | Windows, macOS, Linux |

The version extraction uses bash regex pattern matching to parse SDK archive names and create corresponding build directories.

Sources: [.github/workflows/ci-windows.yml:26-42](), [.github/workflows/ci-macos.yml:21-36](), [.github/workflows/ci-linux.yml:21-36]()

## Dependency Management

### Triton Framework Integration

All workflows install the Triton symbolic execution framework through vcpkg with platform-specific triplet configurations:

- **Windows**: `x64-windows-static` triplet for static linking
- **macOS**: `x64-osx` triplet  
- **Linux**: `x64-linux` triplet

The vcpkg configuration forces release builds by appending `set(VCPKG_BUILD_TYPE release)` to triplet files.

Sources: [.github/workflows/ci-windows.yml:17-20](), [.github/workflows/ci-macos.yml:38-41](), [.github/workflows/ci-linux.yml:38-41]()

### CMake Build Configuration

The CI workflows use CMake with the following key parameters:

```bash
cmake -S . -B $builddir \
  -DIDASDK_ROOT_DIR="./$sdkdir" \
  -DSTATICLIB=ON \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake"
```

The build process creates both 32-bit and 64-bit plugin variants for each IDA SDK version, resulting in `Ponce.{ext}` and `Ponce64.{ext}` binaries.

Sources: [.github/workflows/ci-windows.yml:53](), [.github/workflows/ci-macos.yml:52](), [.github/workflows/ci-linux.yml:52]()

## Artifact Management and Release Process

### Build Artifact Collection

Each platform workflow uploads build artifacts using `actions/upload-artifact@v3` to collect all generated plugin binaries:

```mermaid
graph LR
    subgraph "Build Outputs"
        WindowsBinaries["build_x64_*/Release/Ponce.dll<br/>build_x64_*/Release/Ponce64.dll"]
        MacOSBinaries["build_x64_*/Ponce.dylib<br/>build_x64_*/Ponce64.dylib"] 
        LinuxBinaries["build_x64_*/Ponce.so<br/>build_x64_*/Ponce64.so"]
    end
    
    subgraph "Artifact Archives"
        WindowsArtifact["ponce-windows-artifacts"]
        MacOSArtifact["ponce-macos-artifacts"]
        LinuxArtifact["ponce-linux-artifacts"]
    end
    
    WindowsBinaries --> WindowsArtifact
    MacOSBinaries --> MacOSArtifact
    LinuxBinaries --> LinuxArtifact
```

Sources: [.github/workflows/ci-windows.yml:59-65](), [.github/workflows/ci-macos.yml:56-62](), [.github/workflows/ci-linux.yml:56-62]()

### Release Asset Creation

When a GitHub release is created, each platform workflow triggers a release job that:

1. Downloads all platform-specific artifacts using `actions/download-artifact@v2`
2. Extracts the release tag version from `${GITHUB_REF#refs/*/}`
3. Creates platform-specific ZIP archives: `ponce-{version}-{platform}.zip`
4. Uploads the archives as release assets using `actions/upload-release-asset@v1`

The release process is conditional on `github.event_name == 'release'` and depends on successful completion of the build job.

Sources: [.github/workflows/ci-windows.yml:67-97](), [.github/workflows/ci-macos.yml:164-194](), [.github/workflows/ci-linux.yml:164-194]()

## Legacy CI Systems

### AppVeyor Configuration

Ponce maintains a legacy AppVeyor configuration file that supports multiple build configurations and platforms. The AppVeyor setup uses Visual Studio 2013 and includes various build configurations:

- `x64ReleaseDyn_IDA7.0`
- `X64ReleaseStatic_IDA6.8`
- `X64ReleaseStatic`
- `x64ReleaseZ3dyn`
- `x86ReleaseStatic_IDA6.8`
- `x86ReleaseStatic`
- `x86ReleaseZ3dyn`

The AppVeyor configuration includes a build matrix that excludes incompatible platform/configuration combinations and uses a pre-build script `version_number_update.sh` for version management.

Sources: [.appveyor.yml:1-93]()

### Migration to GitHub Actions

The current CI infrastructure has migrated from AppVeyor to GitHub Actions, providing better integration with the GitHub repository and more flexible workflow definitions. The GitHub Actions workflows offer superior artifact management, release automation, and multi-platform support compared to the legacy AppVeyor setup.

---

# Page: Development and Troubleshooting

# Development and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)
- [src/actions.cpp](src/actions.cpp)
- [src/callbacks.cpp](src/callbacks.cpp)
- [src/globals.hpp](src/globals.hpp)
- [src/main.cpp](src/main.cpp)
- [src/runtime_status.hpp](src/runtime_status.hpp)
- [src/solver.cpp](src/solver.cpp)
- [src/solver.hpp](src/solver.hpp)
- [src/triton_logic.cpp](src/triton_logic.cpp)
- [src/utils.cpp](src/utils.cpp)

</details>



This page provides resources for developers working on Ponce and guidance for troubleshooting common issues encountered during development, deployment, and usage. It covers the plugin's internal architecture, development environment setup, debugging techniques, and solutions to frequently encountered problems.

For information about current limitations and known issues, see [Limitations and Known Issues](#8.1). For details about the codebase structure and organization, see [Code Organization](#8.2).

## Development Environment Setup

### Build System and Dependencies

Ponce uses CMake as its build system and relies on several key dependencies that must be properly configured for development:

```mermaid
graph TB
    subgraph "Build Dependencies"
        CMake["CMake Build System"]
        IDASDKs["IDA SDKs<br/>(7.0 - 8.1)"]
        Triton["Triton Framework<br/>(via vcpkg)"]
        Z3["Z3 SMT Solver"]
        HexRays["Hex-Rays SDK<br/>(Optional)"]
    end
    
    subgraph "Platform Support"
        Windows["Windows"]
        Linux["Linux"] 
        macOS["macOS"]
    end
    
    subgraph "Target Architectures"
        x86["x86"]
        x64["x86-64"]
        ARM32["ARM32"]
        ARM64["AArch64"]
    end
    
    CMake --> IDASDKs
    CMake --> Triton
    CMake --> Z3
    CMake --> HexRays
    
    IDASDKs --> Windows
    IDASDKs --> Linux
    IDASDKs --> macOS
    
    Triton --> x86
    Triton --> x64
    Triton --> ARM32
    Triton --> ARM64
```

**Architecture Detection and Setup**

The plugin automatically detects and configures the target architecture using the `ponce_set_triton_architecture()` function:

Sources: [src/triton_logic.cpp:156-182](), [src/main.cpp:68-70]()

### Version Compatibility Checks

Ponce performs runtime version validation to ensure compatibility between the compiled plugin and the running IDA instance:

```mermaid
flowchart TD
    Init["init()"] --> VersionCheck["get_kernel_version()"]
    VersionCheck --> Compare["Compare runtime vs compile-time"]
    Compare --> Valid{"Version Compatible?"}
    Valid -->|Yes| HexRaysCheck["Check Hex-Rays Support"]
    Valid -->|No| Warning["Display Warning"]
    Warning --> HexRaysCheck
    HexRaysCheck --> Available{"Hex-Rays Available?"}
    Available -->|Yes| EnableHexRays["install_hexrays_callback()"]
    Available -->|No| Continue["Continue without Hex-Rays"]
    EnableHexRays --> RunPlugin["run()"]
    Continue --> RunPlugin
    RunPlugin --> Success{"Setup Successful?"}
    Success -->|Yes| KeepPlugin["PLUGIN_KEEP"]
    Success -->|No| SkipPlugin["PLUGIN_SKIP"]
```

Sources: [src/main.cpp:138-169]()

## Plugin Architecture and Integration Points

### Core Component Interaction

The following diagram shows how Ponce's main components interact with IDA Pro and external frameworks:

```mermaid
graph TB
    subgraph "IDA Pro Integration"
        DBGCallbacks["tracer_callback()<br/>dbg_trace, dbg_bpt"]
        UICallbacks["ui_callback()<br/>ui_populating_widget_popup"] 
        ActionHandlers["Action Handlers<br/>ah_taint_symbolize_*"]
        MenuSystem["IDA Menu System"]
    end
    
    subgraph "Ponce Core"
        PluginMain["plugin_t PLUGIN<br/>init(), term(), run()"]
        TritonLogic["tritonize()<br/>Instruction Processing"]
        RuntimeStatus["ponce_runtime_status<br/>Runtime State"]
        ConfigOptions["cmdOptions<br/>User Configuration"]
    end
    
    subgraph "Analysis Engines"
        TritonCtx["tritonCtx<br/>Triton Context"]
        Solver["solve_formula()<br/>SMT Solving"]
        Snapshot["snapshot<br/>Execution State"]
    end
    
    subgraph "External Frameworks"
        TritonFramework["Triton Framework"]
        Z3Solver["Z3 SMT Solver"]
        IDADebugger["IDA Debugger API"]
    end
    
    DBGCallbacks --> TritonLogic
    UICallbacks --> ActionHandlers
    ActionHandlers --> MenuSystem
    PluginMain --> RuntimeStatus
    PluginMain --> ConfigOptions
    TritonLogic --> TritonCtx
    TritonLogic --> RuntimeStatus
    Solver --> TritonCtx
    
    TritonCtx --> TritonFramework
    Solver --> Z3Solver
    DBGCallbacks --> IDADebugger
    
    classDef core fill:#e1f5fe
    classDef external fill:#fff3e0
    classDef ida fill:#e8f5e8
    
    class PluginMain,TritonLogic,RuntimeStatus,ConfigOptions core
    class TritonFramework,Z3Solver,IDADebugger external
    class DBGCallbacks,UICallbacks,ActionHandlers,MenuSystem ida
```

Sources: [src/main.cpp:47-127](), [src/callbacks.cpp:35-205](), [src/actions.cpp:1-863]()

### Debugger Event Flow

```mermaid
sequenceDiagram
    participant IDA as "IDA Debugger"
    participant Callback as "tracer_callback()"
    participant Tritonize as "tritonize()"
    participant Triton as "tritonCtx"
    participant Status as "runtime_status"
    
    IDA->>Callback: dbg_trace event
    Callback->>Callback: Check analyzed_thread
    Callback->>Callback: Check runtimeTrigger state
    Callback->>Callback: should_blacklist(pc, tid)
    alt Not Blacklisted
        Callback->>Tritonize: tritonize(pc, tid)
        Tritonize->>Triton: processing(instruction)
        Triton-->>Tritonize: analysis result
        Tritonize->>Status: Update counters
        Tritonize-->>Callback: instruction processed
    else Blacklisted
        Callback->>Callback: Skip analysis
    end
    Callback->>Status: Update trace counters
    Callback->>IDA: Continue execution
```

Sources: [src/callbacks.cpp:55-134](), [src/triton_logic.cpp:17-154]()

## Debugging and Diagnostics

### Debug Output Configuration

Ponce provides multiple levels of debug output controlled through the configuration system:

| Configuration Option | Purpose | Output Location |
|---------------------|---------|-----------------|
| `showDebugInfo` | Basic debugging information | IDA Output Window |
| `showExtraDebugInfo` | Detailed instruction-level debugging | IDA Output Window |
| `addCommentsControlledOperands` | Annotate tainted/symbolic operands | IDA Disassembly |
| `addCommentsSymbolicExpresions` | Show symbolic expressions | IDA Disassembly |

### Runtime Status Monitoring

The `runtime_status_t` structure tracks critical plugin state information:

```mermaid
classDiagram
    class runtime_status_t {
        +total_number_traced_ins: uint
        +total_number_symbolic_ins: uint  
        +total_number_symbolic_conditions: uint
        +current_trace_counter: uint
        +tainted_functions_index: uint
        +runtimeTrigger: Trigger
        +last_triton_instruction: Instruction*
        +tracing_start_time: uint64_t
        +analyzed_thread: thid_t
        +ignore_wow64_switching_step: bool
        +run_and_break_on_symbolic_branch: bool
    }
    
    class Trigger {
        +getState(): bool
        +enable(): void
        +disable(): void
    }
    
    runtime_status_t --> Trigger
```

Sources: [src/runtime_status.hpp:22-45](), [src/globals.hpp:88-96]()

### Error Handling Patterns

Common error handling patterns throughout the codebase:

```mermaid
flowchart TD
    Operation["Plugin Operation"] --> Check{"Validation Check"}
    Check -->|Pass| Execute["Execute Operation"]
    Check -->|Fail| LogError["msg() Error Message"]
    Execute --> Success{"Operation Success?"}
    Success -->|Yes| Continue["Continue Execution"]
    Success -->|No| HandleError["Error Handling"]
    LogError --> EarlyReturn["Early Return"]
    HandleError --> LogDetails["Log Error Details"]
    LogDetails --> Cleanup["Cleanup Resources"]
    Cleanup --> EarlyReturn
```

## Common Troubleshooting Scenarios

### Architecture and Compatibility Issues

**Problem**: Plugin fails to load with architecture mismatch errors
**Solution**: Verify IDA version compatibility and rebuild for correct architecture

**Problem**: Triton context initialization fails
**Solution**: Check that `ponce_set_triton_architecture()` is called before any Triton operations

Sources: [src/main.cpp:140-154](), [src/triton_logic.cpp:156-182]()

### Memory and Register Access Issues

**Problem**: Memory read/write operations fail during symbolic execution
**Solution**: Ensure debugger state is properly invalidated before memory access:

The plugin uses specific IDA API calls to ensure memory consistency:
- `invalidate_dbgmem_contents()` for memory access
- `invalidate_dbg_state(DBGINV_REGS)` for register access

Sources: [src/utils.cpp:185-218](), [src/triton_logic.cpp:84-95]()

### SMT Solver Performance Issues

**Problem**: SMT solver operations timeout or take too long
**Solutions**:
1. Adjust solver timeout: `cmdOptions.solver_timeout`
2. Enable Triton optimizations: `AST_OPTIMIZATIONS`, `CONSTANT_FOLDING`
3. Use instruction limits: `limitInstructionsTracingMode`

```mermaid
graph TD
    SlowSolving["Slow SMT Solving"] --> CheckTimeout["Check solver_timeout setting"]
    CheckTimeout --> IncreaseTimeout["Increase timeout value"]
    IncreaseTimeout --> EnableOpts["Enable Triton optimizations"]
    EnableOpts --> LimitInsts["Set instruction limits"]
    LimitInsts --> CheckFormula["Analyze formula complexity"]
    CheckFormula --> Simplify["Simplify constraints"]
```

Sources: [src/solver.cpp:62-68](), [src/globals.hpp:68-74]()

### Threading and Synchronization Issues

**Problem**: Plugin behavior inconsistent across different threads
**Solution**: Ensure thread-specific analysis is properly configured:

The plugin tracks the analyzed thread and filters events accordingly:

Sources: [src/callbacks.cpp:58-62](), [src/triton_logic.cpp:247]()

### Performance Optimization

**Blacklisting for Performance**: Use function blacklisting to skip analysis of library functions:

**Instruction Counting**: Monitor instruction execution with built-in counters:

**Time Limits**: Configure execution time limits to prevent runaway analysis:

Sources: [src/callbacks.cpp:102-133](), [src/blacklist.cpp]() (referenced), [src/globals.hpp:51-52]()

## Error Recovery and Cleanup

### Plugin Termination and Cleanup

The `term()` function ensures proper cleanup when the plugin is unloaded:

```mermaid
flowchart TD
    TermCall["term()"] --> ResetSnapshot["snapshot.resetEngine()"]
    ResetSnapshot --> DeleteComments["delete_ponce_comments()"]
    DeleteComments --> RemoveHexRays["remove_hexrays_callback()"]
    RemoveHexRays --> UnhookNotifications["unhook_from_notification_point()"]
    UnhookNotifications --> UnregisterActions["unregister_action()"]
    UnregisterActions --> DetachMenus["detach_action_from_menu()"]
    DetachMenus --> Complete["Cleanup Complete"]
```

### Memory Management

The plugin manages several dynamic resources that require careful cleanup:
- Triton instruction objects in `ponce_runtime_status.last_triton_instruction`
- Symbolic variable tables in `ponce_table_chooser`
- Comment and color tracking in `ponce_comments`

Sources: [src/main.cpp:173-198](), [src/triton_logic.cpp:33-37](), [src/utils.cpp:476-502]()

---

# Page: Limitations and Known Issues

# Limitations and Known Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)

</details>



This document outlines the current limitations, known issues, and constraints inherent to Ponce's symbolic execution and taint analysis capabilities. Understanding these limitations is crucial for effective use of Ponce and proper interpretation of analysis results. For general troubleshooting and setup issues, see [Development and Troubleshooting](#8). For build-related problems, see [Build System](#7).

## Fundamental Concolic Execution Limitations

Ponce's analysis capabilities are constrained by the fundamental nature of concolic (concrete + symbolic) execution, which only analyzes the code paths that are actually executed during runtime.

### Path Coverage Limitations

The most significant limitation is that symbolic tracking can be lost when code branches are not executed. This affects the completeness of taint and symbolic analysis.

```mermaid
flowchart TD
    Input["Symbolic Input"] --> Condition{"if (input == 'A')"}
    Condition -->|True Path| TrueBranch["flag = 1<br/>(Executed)"]
    Condition -->|False Path| FalseBranch["flag = -1<br/>(Not Executed)"]
    TrueBranch --> Return["return flag<br/>(Not Symbolic!)"]
    FalseBranch --> Return
    
    style Input fill:#e3f2fd
    style TrueBranch fill:#c8e6c9
    style FalseBranch fill:#ffcdd2
    style Return fill:#fff3e0
```

**Example of Lost Symbolic Tracking**

The following code pattern demonstrates how symbolic information is lost in unexecuted branches:

```c
int check(char myinput)  // Input is symbolic/tainted
{
    int flag = 0;
    if (myinput == 'A')  // This condition is symbolic/tainted
        flag = 1;        // Only this branch executes
    else
        flag = -1;       // This branch is never analyzed
    return flag;         // flag is NOT symbolic/tainted!
}
```

**Sources:** [README.md:171-183](), [docs/misc/ponce-limitations.md:39-57]()

### Symbolic Memory Access Issues

When array indices or memory addresses are symbolic, Ponce may lose track of tainted or symbolized data, leading to incomplete analysis results.

```mermaid
flowchart LR
    SymbolicIndex["Symbolic Index<br/>user_input[i]"] --> MemoryAccess["array[symbolic_index]"]
    MemoryAccess --> LostTracking["Symbolic Tracking Lost"]
    
    ConcreteData["Concrete Array Data<br/>alphabet[]"] --> MemoryAccess
    
    style SymbolicIndex fill:#e3f2fd
    style ConcreteData fill:#f3e5f5
    style LostTracking fill:#ffcdd2
```

**Problematic Code Pattern:**

```c
char * alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"; 

int toUpper(char *userinput) {
    for (int i=0; i < strlen(userinput); i++){
        // Symbolic tracking lost here: symbolic index accessing concrete data
        userinput[i] = alphabet[userinput[i] - 'a'];
    }
}
```

**Sources:** [README.md:169](), [docs/misc/ponce-limitations.md:6-37]()

## Triton Framework Limitations

Since Ponce relies on the Triton framework for symbolic execution, it inherits Triton's limitations and constraints.

### Floating Point Instruction Support

Triton has limited support for floating point instructions, which directly affects Ponce's ability to analyze binaries that heavily use floating point operations.

```mermaid
flowchart TD
    FloatingPointOp["Floating Point<br/>Instructions"] --> TritonEngine["Triton Symbolic<br/>Engine"]
    TritonEngine --> LimitedSupport["Limited/Unreliable<br/>Analysis"]
    
    IntegerOp["Integer<br/>Instructions"] --> TritonEngine
    TritonEngine --> FullSupport["Full Symbolic<br/>Support"]
    
    style FloatingPointOp fill:#ffcdd2
    style LimitedSupport fill:#ffcdd2
    style IntegerOp fill:#c8e6c9
    style FullSupport fill:#c8e6c9
```

**Sources:** [README.md:170](), [docs/misc/ponce-limitations.md:59-61]()

### Performance Constraints

Ponce's analysis speed is limited by Triton's instruction processing capabilities and the overhead of maintaining symbolic state.

| Performance Metric | Typical Value | Limitation |
|-------------------|---------------|------------|
| Instructions/Second | ~3,000 | Sequential analysis only |
| Memory Usage | High | Symbolic state grows with execution |
| Analysis Depth | Limited | Complex constraints slow solving |

**Sources:** [README.md:153-155](), [docs/misc/faq.md:18-20]()

## IDA Pro Integration Constraints

### Version Compatibility

Ponce requires specific IDA Pro versions and has compatibility constraints across different platforms.

```mermaid
graph TB
    subgraph "Supported Versions"
        IDA70["IDA Pro 7.0+"]
        IDA71["IDA Pro 7.1+"]
        IDA80["IDA Pro 8.0+"]
        IDA81["IDA Pro 8.1+"]
    end
    
    subgraph "Platform Support"
        Windows["Windows<br/>Native Support"]
        Linux["Linux<br/>Native Support"]
        OSX["macOS<br/>Native Support"]
    end
    
    subgraph "Architecture Support"
        x86["x86"]
        x64["x86-64"]
        ARM["ARM"]
        ARM64["ARM64"]
    end
    
    IDA70 --> Windows
    IDA70 --> Linux
    IDA70 --> OSX
    
    Windows --> x86
    Windows --> x64
    Linux --> x86
    Linux --> x64
    OSX --> x86
    OSX --> x64
    
    style IDA70 fill:#e3f2fd
    style Windows fill:#c8e6c9
    style x86 fill:#fff3e0
```

**Sources:** [README.md:23-29](), [docs/misc/faq.md:7-16]()

### Hex-Rays Decompiler Dependency

Enhanced pseudocode analysis requires the Hex-Rays decompiler and proper SDK configuration.

**Build Configuration Issues:**
- Missing `hexrays.hpp` from IDA SDK include folder
- Requires `hexrays.hpp` from `plugins/hexrays_sdk/` in IDA installation
- Can build without Hex-Rays support using `-DBUILD_HEXRAYS_SUPPORT=OFF`

**Sources:** [README.md:141](), [docs/misc/building.md:5-7]()

## Analysis Engine Limitations

### Symbolic Engine Constraints

The symbolic engine has several inherent limitations that affect analysis completeness:

```mermaid
flowchart TD
    subgraph "Symbolic Engine Limitations"
        PathExplosion["Path Explosion<br/>Exponential growth"]
        ConstraintComplexity["Complex Constraints<br/>SMT solver timeouts"]
        MemoryModeling["Memory Model<br/>Symbolic addressing"]
        LoopHandling["Loop Analysis<br/>Infinite unrolling"]
    end
    
    subgraph "Impact on Analysis"
        IncompleteResults["Incomplete<br/>Analysis Results"]
        PerformanceDegradation["Performance<br/>Degradation"]
        FalseNegatives["Potential<br/>False Negatives"]
    end
    
    PathExplosion --> IncompleteResults
    ConstraintComplexity --> PerformanceDegradation
    MemoryModeling --> FalseNegatives
    LoopHandling --> PerformanceDegradation
```

### Taint Engine Limitations

The taint analysis engine shares similar constraints with additional propagation-specific issues:

- **Overtainting:** Conservative analysis may mark non-user-controlled data as tainted
- **Undertainting:** Complex data transformations may lose taint information
- **Implicit Flows:** Control-flow dependencies are not always captured

**Sources:** [README.md:167-183](), [docs/misc/ponce-limitations.md:1-61]()

## Known Workarounds and Mitigation Strategies

### Function Blacklisting

Use the blacklist system to skip analysis of library functions that don't contribute meaningful information:

- Improves performance by avoiding complex standard library code
- Reduces false positives from irrelevant taint propagation
- Configurable through the Ponce configuration interface

**Sources:** See [Function Blacklisting](#6.1) for detailed configuration.

### Snapshot Management

Strategic use of snapshots can mitigate some path exploration limitations:

- Create snapshots before complex branching logic
- Use restore functionality to explore multiple paths
- Combine with constraint negation for better coverage

**Sources:** See [Snapshot System](#4.3) for implementation details.

### Analysis Scope Limitation

Restrict analysis to specific code regions to improve performance and reduce complexity:

- Focus on user-input processing functions
- Avoid symbolic analysis of irrelevant system calls
- Use targeted taint sources rather than broad symbolization

**Sources:** [README.md:42-44]()

## Reporting Issues

When encountering limitations or bugs:

1. **Check Known Issues:** Review this documentation and existing GitHub issues
2. **Provide Reproduction:** Include minimal test cases demonstrating the problem
3. **Include Context:** Specify IDA version, target architecture, and Ponce configuration
4. **Log Information:** Enable verbose logging if available

**Sources:** [README.md:157-159](), [docs/misc/faq.md:23-25]()

---

# Page: Code Organization

# Code Organization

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



This document provides an overview of Ponce's codebase structure, explaining how the various source files are organized and how they interact to provide symbolic execution and taint analysis capabilities within IDA Pro. For information about building Ponce from source, see [CMake Build Configuration](#7.1). For details about the plugin's runtime behavior, see [Plugin Lifecycle and Integration](#3.1).

## Plugin Architecture Overview

Ponce follows a layered architecture that integrates tightly with both IDA Pro and the Triton symbolic execution framework. The codebase is organized around several key subsystems that work together to provide analysis capabilities.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Plugin Entry Point"
        main["main.cpp<br/>Plugin lifecycle<br/>init(), run(), term()"]
    end
    
    subgraph "User Interface Layer"
        actions["actions.cpp<br/>Action handlers<br/>UI callbacks"]
        forms["Form modules<br/>Configuration dialogs<br/>Input forms"]
    end
    
    subgraph "Event Processing Layer"
        callbacks["callbacks.cpp<br/>IDA debugger callbacks<br/>UI event handlers"]
    end
    
    subgraph "Analysis Engines"
        triton_logic["triton_logic.cpp<br/>Instruction processing<br/>Engine management"]
        solver["solver.cpp<br/>SMT solving<br/>Constraint handling"]
    end
    
    subgraph "Integration Layer"
        context["context.cpp<br/>IDA-Triton sync<br/>Memory/register access"]
        snapshot["snapshot.cpp<br/>State capture<br/>Restore functionality"]
    end
    
    subgraph "Support Systems"
        utils["utils.cpp<br/>Helper functions<br/>Architecture detection"]
        globals["globals.cpp<br/>Global state<br/>Configuration"]
        blacklist["blacklist.cpp<br/>Function filtering"]
    end
    
    main --> actions
    main --> callbacks
    actions --> solver
    actions --> triton_logic
    callbacks --> triton_logic
    triton_logic --> context
    triton_logic --> snapshot
    triton_logic --> utils
    context --> globals
    solver --> globals
    utils --> globals
```

Sources: [src/main.cpp:1-217](), [src/actions.cpp:1-1658](), [src/callbacks.cpp:1-429](), [src/triton_logic.cpp:1-252]()

## File Organization and Dependencies

The codebase follows a clear separation of concerns with minimal circular dependencies. The following diagram shows the key source files and their primary dependencies:

### File Dependency Structure

```mermaid
graph TD
    subgraph "Headers"
        globals_h["globals.hpp<br/>Global declarations<br/>Configuration structs"]
        actions_h["actions.hpp<br/>Action declarations"]
        callbacks_h["callbacks.hpp<br/>Callback functions"]
        utils_h["utils.hpp<br/>Utility functions"]
        solver_h["solver.hpp<br/>SMT solving"]
    end
    
    subgraph "Implementation Files"
        main_cpp["main.cpp<br/>Plugin entry point<br/>Initialization"]
        actions_cpp["actions.cpp<br/>UI action handlers<br/>Menu operations"]
        callbacks_cpp["callbacks.cpp<br/>Debug callbacks<br/>Event processing"]
        triton_logic_cpp["triton_logic.cpp<br/>Analysis engine<br/>Instruction processing"]
        solver_cpp["solver.cpp<br/>Formula solving<br/>Model generation"]
        context_cpp["context.cpp<br/>State synchronization<br/>Memory access"]
        utils_cpp["utils.cpp<br/>Helper functions<br/>Architecture support"]
        snapshot_cpp["snapshot.cpp<br/>State management<br/>Backup/restore"]
        globals_cpp["globals.cpp<br/>Global variable<br/>definitions"]
    end
    
    main_cpp --> globals_h
    main_cpp --> actions_h
    main_cpp --> callbacks_h
    
    actions_cpp --> globals_h
    actions_cpp --> utils_h
    actions_cpp --> solver_h
    
    callbacks_cpp --> globals_h
    callbacks_cpp --> actions_h
    
    triton_logic_cpp --> globals_h
    triton_logic_cpp --> utils_h
    
    solver_cpp --> globals_h
    context_cpp --> globals_h
    utils_cpp --> globals_h
    snapshot_cpp --> globals_h
```

Sources: [src/main.cpp:11-29](), [src/actions.cpp:21-31](), [src/callbacks.cpp:15-22](), [src/triton_logic.cpp:2-6]()

## Core Component Breakdown

### Plugin Lifecycle Management

The plugin's lifecycle is managed through `main.cpp`, which implements the standard IDA plugin interface:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `init()` | Plugin initialization | Architecture detection, Hex-Rays integration setup |
| `run()` | Main plugin execution | Action registration, callback hooking, UI setup |
| `term()` | Plugin termination | Cleanup, unhooking, resource deallocation |

The `run()` function serves as the primary entry point and handles configuration loading, action registration, and callback setup.

Sources: [src/main.cpp:47-127](), [src/main.cpp:131-170](), [src/main.cpp:173-198]()

### Action System

The action system in `actions.cpp` provides the primary interface between users and Ponce functionality. Each action follows a consistent pattern with handler classes:

```mermaid
graph LR
    subgraph "Action Pattern"
        desc["action_desc_t<br/>Action metadata<br/>Name, label, tooltip"]
        handler["action_handler_t<br/>Implementation<br/>activate(), update()"]
        registration["register_action()<br/>IDA registration<br/>Menu attachment"]
    end
    
    desc --> handler
    handler --> registration
    
    subgraph "Key Actions"
        taint_reg["ah_taint_symbolize_register_t<br/>Register marking"]
        taint_mem["ah_taint_symbolize_memory_t<br/>Memory marking"]
        solve["ah_solve_formula_sub_t<br/>SMT solving"]
        snapshot_create["ah_create_snapshot_t<br/>State capture"]
        negate["ah_negate_and_inject_t<br/>Branch negation"]
    end
```

Each action handler implements `activate()` for execution and `update()` for dynamic menu state management.

Sources: [src/actions.cpp:69-135](), [src/actions.cpp:136-302](), [src/actions.cpp:865-903]()

### Analysis Engine Integration

The `triton_logic.cpp` file contains the core analysis functionality that bridges IDA Pro with Triton's symbolic execution capabilities:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `tritonize()` | Process single instruction | Instruction decoding, Triton processing, state tracking |
| `ponce_set_triton_architecture()` | Architecture setup | Architecture detection and Triton configuration |
| `triton_restart_engines()` | Engine initialization | Callback setup, mode configuration, state reset |
| `start_tainting_or_symbolic_analysis()` | Analysis activation | Trigger setup, tracing enablement |

Sources: [src/triton_logic.cpp:17-154](), [src/triton_logic.cpp:156-182](), [src/triton_logic.cpp:185-230]()

### State Synchronization

The `context.cpp` module handles synchronization between IDA's debugger state and Triton's internal representation:

```mermaid
graph TB
    subgraph "IDA State"
        ida_regs["IDA Registers<br/>get_reg_val()<br/>invalidate_dbg_state()"]
        ida_mem["IDA Memory<br/>get_bytes()<br/>invalidate_dbgmem_contents()"]
    end
    
    subgraph "Synchronization Layer"
        reg_cb["needConcreteRegisterValue_cb<br/>Register sync callback"]
        mem_cb["needConcreteMemoryValue_cb<br/>Memory sync callback"]
    end
    
    subgraph "Triton State"
        triton_regs["Triton Registers<br/>setConcreteRegisterValue()"]
        triton_mem["Triton Memory<br/>setConcreteMemoryValue()"]
    end
    
    ida_regs --> reg_cb
    ida_mem --> mem_cb
    reg_cb --> triton_regs
    mem_cb --> triton_mem
```

Sources: [src/context.cpp:58-89](), [src/context.cpp:114-139](), [src/context.cpp:31-56]()

### SMT Solving Infrastructure

The `solver.cpp` module implements constraint solving and solution injection:

| Component | Responsibility | Key Functions |
|-----------|----------------|---------------|
| `solve_formula()` | Constraint solving | Path constraint collection, SMT query construction |
| `negate_flag_condition()` | Branch manipulation | CPU flag modification for branch direction control |
| `set_SMT_solution()` | Solution application | Memory and register value injection |
| `Input` class | Solution representation | Memory and register operand tracking |

Sources: [src/solver.cpp:9-139](), [src/solver.cpp:146-351](), [src/solver.cpp:355-397]()

## Global State Management

### Configuration System

The global configuration is managed through the `cmdOptionStruct` in `globals.hpp`:

```mermaid
graph LR
    subgraph "Configuration Categories"
        engine["Engine Selection<br/>use_tainting_engine<br/>use_symbolic_engine"]
        limits["Execution Limits<br/>limitInstructionsTracingMode<br/>limitTime"]
        colors["UI Colors<br/>color_tainted<br/>color_executed_instruction"]
        opts["Triton Options<br/>AST_OPTIMIZATIONS<br/>CONSTANT_FOLDING"]
        debug["Debug Settings<br/>showDebugInfo<br/>showExtraDebugInfo"]
    end
    
    subgraph "Persistence"
        load["load_options()<br/>Read from Ponce.cfg"]
        save["save_options()<br/>Write to Ponce.cfg"]
    end
    
    engine --> load
    limits --> load
    colors --> save
    opts --> save
    debug --> save
```

Sources: [src/globals.hpp:50-81](), [src/utils.cpp:306-338](), [src/utils.cpp:342-354]()

### Runtime State Tracking

The `runtime_status_t` structure tracks execution state and statistics:

```mermaid
graph TB
    subgraph "Execution Statistics"
        traced["total_number_traced_ins<br/>Instructions processed"]
        symbolic["total_number_symbolic_ins<br/>Symbolic instructions"]
        conditions["total_number_symbolic_conditions<br/>Branch conditions"]
    end
    
    subgraph "Control State"
        trigger["runtimeTrigger<br/>Analysis enable/disable"]
        thread["analyzed_thread<br/>Target thread ID"]
        timing["tracing_start_time<br/>Performance tracking"]
    end
    
    subgraph "Current Context"
        last_inst["last_triton_instruction<br/>Current instruction state"]
        counter["current_trace_counter<br/>Limit checking"]
    end
```

Sources: [src/runtime_status.hpp:22-45](), [src/globals.cpp:25]()

## Integration Points

### IDA Pro Integration

Ponce integrates with IDA through several key interfaces:

| Interface | Purpose | Implementation Files |
|-----------|---------|---------------------|
| Plugin API | Core plugin lifecycle | `main.cpp` |
| Debugger Callbacks | Execution monitoring | `callbacks.cpp` |
| UI Actions | User interaction | `actions.cpp` |
| Memory Access | State synchronization | `context.cpp` |

### Triton Framework Integration

The integration with Triton is centralized in `triton_logic.cpp` and managed through:

- Architecture configuration based on IDA's processor detection
- Callback registration for memory and register access
- Mode configuration for optimization settings
- Engine lifecycle management tied to debugging sessions

Sources: [src/triton_logic.cpp:185-230](), [src/main.cpp:68-70](), [src/context.cpp:194-196]()

This modular organization allows Ponce to maintain clean separation between IDA integration, analysis logic, and user interface concerns while providing a cohesive symbolic execution experience.