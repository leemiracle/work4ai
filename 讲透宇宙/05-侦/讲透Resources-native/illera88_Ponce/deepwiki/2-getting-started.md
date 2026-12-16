<!-- source: DeepWiki mcp.deepwiki.com · repo illera88/Ponce · page 2 Getting Started · fetched 2026-11-16 -->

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

