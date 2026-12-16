<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 5 Symbolic Execution · fetched 2026-11-16 -->

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/engines/__init__.py](angr/engines/__init__.py)
- [angr/engines/engine.py](angr/engines/engine.py)
- [angr/engines/successors.py](angr/engines/successors.py)
- [angr/exploration_techniques/__init__.py](angr/exploration_techniques/__init__.py)
- [angr/exploration_techniques/dfs.py](angr/exploration_techniques/dfs.py)
- [angr/exploration_techniques/director.py](angr/exploration_techniques/director.py)
- [angr/exploration_techniques/driller_core.py](angr/exploration_techniques/driller_core.py)
- [angr/exploration_techniques/explorer.py](angr/exploration_techniques/explorer.py)
- [angr/exploration_techniques/lengthlimiter.py](angr/exploration_techniques/lengthlimiter.py)
- [angr/exploration_techniques/manual_mergepoint.py](angr/exploration_techniques/manual_mergepoint.py)
- [angr/exploration_techniques/oppologist.py](angr/exploration_techniques/oppologist.py)
- [angr/exploration_techniques/threading.py](angr/exploration_techniques/threading.py)
- [angr/exploration_techniques/veritesting.py](angr/exploration_techniques/veritesting.py)
- [angr/misc/plugins.py](angr/misc/plugins.py)
- [angr/misc/ux.py](angr/misc/ux.py)
- [angr/sim_manager.py](angr/sim_manager.py)
- [angr/sim_options.py](angr/sim_options.py)
- [angr/sim_state.py](angr/sim_state.py)
- [angr/state_plugins/__init__.py](angr/state_plugins/__init__.py)
- [angr/state_plugins/callstack.py](angr/state_plugins/callstack.py)
- [angr/state_plugins/history.py](angr/state_plugins/history.py)
- [angr/state_plugins/inspect.py](angr/state_plugins/inspect.py)
- [angr/state_plugins/plugin.py](angr/state_plugins/plugin.py)
- [angr/state_plugins/solver.py](angr/state_plugins/solver.py)
- [angr/state_plugins/view.py](angr/state_plugins/view.py)

</details>



## Purpose and Scope

This page provides an overview of symbolic execution capabilities in angr, explaining how the framework executes binaries with symbolic (unconstrained) values to explore multiple execution paths simultaneously. Symbolic execution is the core dynamic analysis technique in angr, enabling automated exploration of program behavior, vulnerability discovery, and program understanding.

For detailed information about specific subsystems, see:
- State representation and memory management: [SimState and Memory Model](#5.1)
- State organization and management: [Simulation Manager](#5.2)
- Execution implementation details: [Execution Engines](#5.3)
- Path exploration strategies: [Exploration Techniques](#5.4)
- Execution behavior configuration: [State Options and Configuration](#5.5)
- Java/Soot specific support: [Java/Soot Support](#5.6)

## Core Architecture

Symbolic execution in angr operates through a layered architecture where states flow through engines, managed by a simulation manager, with various techniques guiding exploration.

### Component Overview

```mermaid
graph TB
    User["User Code"]
    Project["Project"]
    Factory["AngrObjectFactory"]
    
    subgraph "State Creation"
        BlankState["blank_state()"]
        EntryState["entry_state()"]
        CallState["call_state()"]
        FullInitState["full_init_state()"]
    end
    
    subgraph "State Management"
        SimState["SimState"]
        SimMgr["SimulationManager"]
        Stashes["Stashes:<br/>active, deadended,<br/>found, errored"]
    end
    
    subgraph "Execution Layer"
        UberEngine["UberEngine"]
        VEXEngine["VEX Symbolic Engine"]
        UnicornEngine["Unicorn Concrete Engine"]
        ProcEngine["Procedure Engine<br/>(SimProcedures)"]
        SootEngine["Soot Engine<br/>(Java Bytecode)"]
    end
    
    subgraph "Exploration Control"
        Techniques["ExplorationTechnique<br/>DFS, Tracer,<br/>Veritesting, Explorer"]
    end
    
    User --> Project
    Project --> Factory
    Factory --> BlankState
    Factory --> EntryState
    Factory --> CallState
    Factory --> FullInitState
    
    BlankState --> SimState
    EntryState --> SimState
    CallState --> SimState
    FullInitState --> SimState
    
    SimState --> SimMgr
    SimMgr --> Stashes
    SimMgr --> Techniques
    
    SimMgr --> UberEngine
    UberEngine --> VEXEngine
    UberEngine --> UnicornEngine
    UberEngine --> ProcEngine
    UberEngine --> SootEngine
    
    Techniques -.controls.-> SimMgr
```

**Sources:** [angr/sim_state.py:60-81](), [angr/sim_manager.py:27-66](), [angr/engines/engine.py:14-24]()

### Key Classes and Responsibilities

| Class | Location | Responsibility |
|-------|----------|----------------|
| `SimState` | [angr/sim_state.py:60]() | Represents program state including memory, registers, and constraints |
| `SimulationManager` | [angr/sim_manager.py:27]() | Manages collections of states organized into stashes |
| `SimEngine` | [angr/engines/engine.py:14]() | Base class for execution engines that perform state transitions |
| `SimSuccessors` | [angr/engines/successors.py:31]() | Categorizes the result states produced by an engine step |
| `ExplorationTechnique` | [angr/exploration_techniques/__init__.py:3]() | Base class for plugins that guide the SimulationManager |

**Sources:** [angr/sim_state.py:60-95](), [angr/sim_manager.py:27-156](), [angr/engines/successors.py:31-66](), [angr/exploration_techniques/__init__.py:3-53]()

## SimState and Memory Model

The `SimState` is the fundamental object representing a program's condition at a specific point in time. It includes plugins for memory, registers, and the symbolic solver.

### State Plugin Architecture

```mermaid
graph TD
    SimState["SimState"]
    Solver["SimSolver (solver)"]
    Memory["DefaultMemory (memory)"]
    Registers["DefaultMemory (registers)"]
    History["SimStateHistory (history)"]
    Scratch["SimStateScratch (scratch)"]
    Posix["SimSystemPosix (posix)"]
    Filesystem["SimFilesystem (fs)"]
    Libc["SimStateLibc (libc)"]
    CallStack["CallStack (callstack)"]
    Inspector["SimInspector (inspect)"]
    JNIReferences["SimStateJNIReferences (jni_references)"]
    Heap["SimHeapBase (heap)"]
    RegsView["SimRegNameView (regs)"]
    MemView["SimMemView (mem)"]

    SimState --> Solver
    SimState --> Memory
    SimState --> Registers
    SimState --> History
    SimState --> Scratch
    SimState --> Posix
    SimState --> Filesystem
    SimState --> Libc
    SimState --> CallStack
    SimState --> Inspector
    SimState --> JNIReferences
    SimState --> Heap
    SimState --> RegsView
    SimState --> MemView
```

**Sources:** [angr/sim_state.py:84-97](), [angr/state_plugins/history.py:21-73](), [angr/state_plugins/inspect.py:230-251](), [angr/state_plugins/solver.py:197-213](), [angr/state_plugins/view.py:22-32]()

For more details on how memory and registers are handled symbolically, see [SimState and Memory Model](#5.1).

## Simulation Manager

The `SimulationManager` (often abbreviated as `simgr`) is the primary interface for driving symbolic execution. It maintains states in "stashes" to prevent path explosion from overwhelming the analysis.

### Stash Management

States are moved between stashes based on execution results or exploration goals:
- **active**: States currently being explored [angr/sim_manager.py:170]().
- **deadended**: States that have finished execution [angr/sim_manager.py:174]().
- **unsat**: States that became unsatisfiable due to added constraints [angr/sim_manager.py:173]().
- **errored**: States that encountered an execution error [angr/sim_manager.py:92]().
- **unconstrained**: States where the instruction pointer became unconstrained [angr/sim_manager.py:69]().

For details on managing stashes and stepping execution, see [Simulation Manager](#5.2).

## Execution Engines

Execution in angr is modular. The `SimEngine` interface allows different backends to process a `SimState` and produce `SimSuccessors`.

### Successor Categorization

When an engine executes a step, it populates `SimSuccessors` with different types of resulting states:
- `successors`: Valid next states with satisfiable constraints [angr/engines/successors.py:62]().
- `unsat_successors`: States where the path constraint became unsatisfiable [angr/engines/successors.py:65]().
- `unconstrained_successors`: States where the instruction pointer became unconstrained [angr/engines/successors.py:66]().

For details on specific engines like VEX or Unicorn, see [Execution Engines](#5.3).

## Exploration Techniques

`ExplorationTechnique` objects are used to implement search strategies and execution modifiers.

### Common Techniques

- **Explorer**: Implements "find" and "avoid" logic for targeted search [angr/exploration_techniques/explorer.py:15]().
- **Veritesting**: Implements static symbolic execution for state merging [angr/exploration_techniques/veritesting.py:25]().
- **Tracer**: Follows a concrete execution trace to reach deep code paths [angr/exploration_techniques/tracer.py:23]().
- **DFS**: Performs a depth-first search [angr/exploration_techniques/dfs.py:5]().
- **Director**: Prioritizes states based on reaching specific addresses or calling functions [angr/exploration_techniques/director.py:20]().
- **LengthLimiter**: Limits the length of paths [angr/exploration_techniques/lengthlimiter.py:9]().
- **Oppologist**: Uses the Unicorn engine to concretize and execute instructions that angr cannot lift [angr/exploration_techniques/oppologist.py:15]().
- **Threading**: Enables multi-threaded execution of the simulation manager [angr/exploration_techniques/threading.py:21]().

For a full list and implementation details, see [Exploration Techniques](#5.4).

## State Options and Configuration

Execution behavior is heavily influenced by `sim_options`. These flags control aspects like:
- **Constraint Solving**: `TRACK_CONSTRAINTS`, `LAZY_SOLVES`, `COMPOSITE_SOLVER` [angr/sim_options.py:10](), [angr/sim_options.py:145](), [angr/sim_options.py:141]().
- **Memory Handling**: `ABSTRACT_MEMORY`, `SYMBOLIC_WRITE_ADDRESSES`, `MEMORY_SYMBOLIC_BYTES_MAP` [angr/sim_options.py:57](), [angr/sim_options.py:84](), [angr/sim_options.py:130]().
- **Execution Mode**: `SYMBOLIC`, `UNICORN`, `SUPER_FASTPATH` [angr/sim_options.py:50](), [angr/sim_options.py:163](), [angr/sim_options.py:151]().
- **Simplification**: `SIMPLIFY_EXPRS`, `SIMPLIFY_MEMORY_READS`, `SIMPLIFY_CONSTRAINTS` [angr/sim_options.py:13](), [angr/sim_options.py:14](), [angr/sim_options.py:23]().

For a comprehensive guide to configuration, see [State Options and Configuration](#5.5).

## Error Handling

Symbolic execution can fail for various reasons, from solver timeouts to unsupported instructions. Angr uses a hierarchy of exceptions to manage these cases.

| Exception Class | Description |
|-----------------|-------------|
| `SimError` | Base class for simulation-related errors [angr/sim_manager.py:17](). |
| `SimUnsatError` | Raised when a state is determined to be unsatisfiable [angr/sim_manager.py:20](). |
| `SimEmptyCallStackError` | Raised when a return is attempted with no caller [angr/state_plugins/callstack.py:12](). |
| `SimUnsupportedSyscallError` | Raised when an engine encounters an unsupported syscall [angr/engines/successors.py:15]().
| `SimSolverModeError` | Raised when a solver operation is incompatible with the current solver mode [angr/state_plugins/solver.py:11]().

**Sources:** [angr/sim_manager.py:17-21](), [angr/state_plugins/callstack.py:11-13](), [angr/engines/successors.py:15-18](), [angr/state_plugins/solver.py:11-11]().

---

