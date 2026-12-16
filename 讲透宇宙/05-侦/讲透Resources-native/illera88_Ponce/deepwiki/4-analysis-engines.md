<!-- source: DeepWiki mcp.deepwiki.com · repo illera88/Ponce · page 4 Analysis Engines · fetched 2026-11-16 -->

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

