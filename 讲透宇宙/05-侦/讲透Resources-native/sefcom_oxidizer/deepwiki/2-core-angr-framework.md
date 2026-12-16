<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 2 Core angr Framework · fetched 2026-11-16 -->

# Core angr Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/disassembly.py](angr/analyses/disassembly.py)
- [angr/block.py](angr/block.py)
- [angr/engines/__init__.py](angr/engines/__init__.py)
- [angr/engines/engine.py](angr/engines/engine.py)
- [angr/engines/failure.py](angr/engines/failure.py)
- [angr/engines/hook.py](angr/engines/hook.py)
- [angr/engines/successors.py](angr/engines/successors.py)
- [angr/engines/syscall.py](angr/engines/syscall.py)
- [angr/engines/vex/lifter.py](angr/engines/vex/lifter.py)
- [angr/factory.py](angr/factory.py)
- [angr/project.py](angr/project.py)
- [angr/sim_state.py](angr/sim_state.py)
- [angr/state_plugins/__init__.py](angr/state_plugins/__init__.py)
- [angr/state_plugins/callstack.py](angr/state_plugins/callstack.py)
- [angr/state_plugins/history.py](angr/state_plugins/history.py)
- [angr/state_plugins/inspect.py](angr/state_plugins/inspect.py)
- [angr/state_plugins/plugin.py](angr/state_plugins/plugin.py)
- [tests/analyses/test_disassembly.py](tests/analyses/test_disassembly.py)

</details>



The Core angr Framework provides the foundational abstractions for binary analysis, symbolic execution, and program state modeling. It is designed to be highly modular, utilizing a plugin system for state management and a composable engine architecture for execution.

## Architectural Overview

At the center of the framework is the `Project`, which acts as the primary container for the binary and its associated analyses. The `SimState` represents the snapshot of a program's execution environment, while `SimEngine` implementations define how a state transitions from one point to the next.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level concepts to the specific classes and files that implement them.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Analysis Container** | `Project` | [angr/project.py:66-108]() |
| **Object Creator** | `AngrObjectFactory` | [angr/factory.py:38-50]() |
| **Program State** | `SimState` | [angr/sim_state.py:60-81]() |
| **Execution Engine** | `SimEngine` | [angr/engines/engine.py:14-20]() |
| **Execution Result** | `SimSuccessors` | [angr/engines/successors.py:31-56]() |
| **State Instrumentation** | `SimInspector` | [angr/state_plugins/inspect.py:230-252]() |

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Binary Project"]
        B["Program Snapshot"]
        C["Execution Step"]
        D["Analysis Results"]
    end

    subgraph "Code Entity Space"
        A1["Project (angr/project.py)"]
        B1["SimState (angr/sim_state.py)"]
        C1["SimEngine (angr/engines/engine.py)"]
        D1["KnowledgeBase (angr/knowledge_base.py)"]
        E1["SimSuccessors (angr/engines/successors.py)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    C1 --> E1
    B1 -.->|"Step"| E1
```
Sources: [angr/project.py:66-108](), [angr/sim_state.py:60-81](), [angr/engines/engine.py:14-20](), [angr/engines/successors.py:31-56]().

## Foundational Abstractions

### Project and Factory
The `Project` class [angr/project.py:66]() is the entry point for most angr operations. It manages the `cle.Loader` for binary loading and provides the `factory` [angr/factory.py:38]() for creating states, blocks, and simulation managers.
*   For details, see [Project and Binary Loading](#2.1).

### SimState and Plugins
A `SimState` [angr/sim_state.py:60]() tracks all aspects of a program's status, including memory, registers, and the symbolic solver. It uses a `SimStatePlugin` system [angr/state_plugins/plugin.py:7]() to remain extensible. Key plugins include:
*   `solver`: The interface to the `claripy` constraint solver [angr/state_plugins/solver.py:7]().
*   `memory` / `registers`: Composable storage models for data [angr/sim_state.py:86-88]().
*   `history`: Tracks the path taken to reach the current state [angr/state_plugins/history.py:21]().
*   `inspect`: Provides breakpoints and instrumentation [angr/state_plugins/inspect.py:230]().

For details, see [SimState, Engines, and Execution Successors](#2.2) and [State Plugins and OS Environments](#2.5).

### Engines and Execution
Execution in angr is performed by engines. The `UberEngine` [angr/factory.py:59]() typically dispatches to specific engines like the `VEXLifter` [angr/engines/vex/lifter.py:23]() for symbolic execution or `SimEngineUnicorn` for concrete acceleration. Every execution step produces a `SimSuccessors` object [angr/engines/successors.py:31](), which categorizes resulting states into "satisfiable", "unsatisfiable", or "unconstrained" [angr/engines/successors.py:62-66]().

```mermaid
sequenceDiagram
    participant P as Project
    participant F as AngrObjectFactory
    participant E as SimEngine
    participant S as SimState
    participant SS as SimSuccessors

    P->>F: factory.entry_state()
    F->>S: create initial state
    P->>F: factory.successors(state)
    F->>E: process(state)
    E->>S: lift & execute blocks
    E->>SS: return successors
    SS->>S: produce sat/unsat states
```
Sources: [angr/factory.py:98-113](), [angr/engines/successors.py:122-157](), [angr/engines/vex/lifter.py:77-100]().

*   For details on engine types, see [Symbolic Execution Engines](#2.4).
*   For details on memory management, see [Memory Model and Storage Mixins](#2.6).

## Simulation and Exploration
The `SimulationManager` [angr/sim_manager.py:21]() (accessible via `project.factory.simgr()`) manages collections of states organized into "stashes". It applies `ExplorationTechnique` plugins to guide the search through the program's state space.
*   For details, see [SimulationManager and Exploration Techniques](#2.3).

## Detailed Subsystems

- **[Project and Binary Loading](#2.1)** — Binary loading (CLE), architecture detection, and basic block lifting.
- **[SimState, Engines, and Execution Successors](#2.2)** — The lifecycle of a single execution step and the state history mechanism.
- **[SimulationManager and Exploration Techniques](#2.3)** — High-level path exploration, stashes, and search strategies (DFS, BFS, Explorer).
- **[Symbolic Execution Engines](#2.4)** — Deep dive into VEX, Unicorn, P-Code, and Soot engines.
- **[State Plugins and OS Environments](#2.5)** — Extensibility via plugins and the SimOS layer for environment modeling.
- **[Memory Model and Storage Mixins](#2.6)** — The architecture of symbolic memory, address concretization, and paged storage.

---

