<!-- source: DeepWiki mcp.deepwiki.com · repo illera88/Ponce · page 5 User Interface · fetched 2026-11-16 -->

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

