<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Reaching Definitions Analysis · fetched 2026-11-16 -->

# Reaching Definitions Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/reaching_definitions/dep_graph.py](angr/analyses/reaching_definitions/dep_graph.py)
- [angr/analyses/reaching_definitions/engine_ail.py](angr/analyses/reaching_definitions/engine_ail.py)
- [angr/analyses/reaching_definitions/engine_vex.py](angr/analyses/reaching_definitions/engine_vex.py)
- [angr/analyses/reaching_definitions/function_handler.py](angr/analyses/reaching_definitions/function_handler.py)
- [angr/analyses/reaching_definitions/rd_initializer.py](angr/analyses/reaching_definitions/rd_initializer.py)
- [angr/analyses/reaching_definitions/rd_state.py](angr/analyses/reaching_definitions/rd_state.py)
- [angr/analyses/reaching_definitions/reaching_definitions.py](angr/analyses/reaching_definitions/reaching_definitions.py)
- [angr/analyses/variable_recovery/engine_vex.py](angr/analyses/variable_recovery/engine_vex.py)
- [angr/analyses/variable_recovery/irsb_scanner.py](angr/analyses/variable_recovery/irsb_scanner.py)
- [angr/code_location.py](angr/code_location.py)
- [angr/engines/light/engine.py](angr/engines/light/engine.py)
- [angr/knowledge_plugins/key_definitions/atoms.py](angr/knowledge_plugins/key_definitions/atoms.py)
- [angr/knowledge_plugins/key_definitions/definition.py](angr/knowledge_plugins/key_definitions/definition.py)
- [angr/knowledge_plugins/key_definitions/live_definitions.py](angr/knowledge_plugins/key_definitions/live_definitions.py)
- [angr/knowledge_plugins/key_definitions/undefined.py](angr/knowledge_plugins/key_definitions/undefined.py)
- [tests/analyses/reaching_definitions/results/x86_64/all_definitions.pickle](tests/analyses/reaching_definitions/results/x86_64/all_definitions.pickle)
- [tests/analyses/reaching_definitions/results/x86_64/fauxware_definitions.pickle](tests/analyses/reaching_definitions/results/x86_64/fauxware_definitions.pickle)
- [tests/analyses/reaching_definitions/results/x86_64/loop_definitions.pickle](tests/analyses/reaching_definitions/results/x86_64/loop_definitions.pickle)
- [tests/analyses/reaching_definitions/test_dep_graph.py](tests/analyses/reaching_definitions/test_dep_graph.py)
- [tests/analyses/reaching_definitions/test_function_handler.py](tests/analyses/reaching_definitions/test_function_handler.py)
- [tests/analyses/reaching_definitions/test_reachingdefinitions.py](tests/analyses/reaching_definitions/test_reachingdefinitions.py)
- [tests/knowledge_plugins/key_definitions/test_atoms.py](tests/knowledge_plugins/key_definitions/test_atoms.py)
- [tests/knowledge_plugins/key_definitions/test_register_atom.py](tests/knowledge_plugins/key_definitions/test_register_atom.py)

</details>



## Purpose and Scope
Reaching Definitions Analysis (RDA) is a textbook implementation of a static data-flow analysis that works on either a function or a block, supporting both VEX IR and AIL (Angr Intermediate Language) [angr/analyses/reaching_definitions/reaching_definitions.py:37-43](). It tracks how values propagate through a program, identifying which definitions of variables "reach" each program point and recording all uses of those definitions [angr/analyses/reaching_definitions/reaching_definitions.py:37-43]().

RDA is fundamental to angr's static analysis stack, providing core services for:
- **Decompilation and Variable Recovery**: Tracking variable lifetimes, definitions, and types.
- **Program Slicing**: Computing backward and forward slices via dependency tracking [angr/analyses/reaching_definitions/dep_graph.py:81-136]().
- **Dependency Analysis**: Building use-def and def-use chains (`DepGraph`) [angr/analyses/reaching_definitions/reaching_definitions.py:38-42]().

Sources: [angr/analyses/reaching_definitions/reaching_definitions.py:37-48](), [angr/analyses/reaching_definitions/dep_graph.py:81-136]()

---

## Overview
The `ReachingDefinitionsAnalysis` class inherits from `ForwardAnalysis` and `Analysis` [angr/analyses/reaching_definitions/reaching_definitions.py:35-37](). It computes reaching definitions by propagating `ReachingDefinitionsState` across a graph (such as a function graph or block graph) [angr/analyses/reaching_definitions/reaching_definitions.py:121-125]().

The analysis coordinates several key components:
- `ReachingDefinitionsState`: Manages the abstract dataflow state including `LiveDefinitions` and code locations [angr/analyses/reaching_definitions/rd_state.py:36-55]().
- `SimEngineRDVEX` and `SimEngineRDAIL`: Lightweight execution engines (`SimEngineLight`) that interpret VEX IR or AIL statements and update the state [angr/analyses/reaching_definitions/engine_vex.py:43-50](), [angr/analyses/reaching_definitions/engine_ail.py:31-35]().
- `FunctionHandler`: Manages inter-procedural effects, summaries, and call semantics [angr/analyses/reaching_definitions/function_handler.py:64-107]().
- `DepGraph`: Maintains dependency edges between `Definition` nodes [angr/analyses/reaching_definitions/dep_graph.py:33-51]().

Diagram 1: Natural Language Space to Code Entity Space Mapping for RDA Core Architecture
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        Subj["Subject Analysis Target"]
        EngineSelector["Engine Dispatcher"]
        StateStore["Dataflow State Store"]
        DepTracker["Dependency Graph Tracker"]
    end
    
    subgraph CodeEntitySpace
        SubjectClass["Subject<br/>(angr.analyses.reaching_definitions.subject.Subject)"]
        RDAnalysis["ReachingDefinitionsAnalysis<br/>(angr.analyses.reaching_definitions.reaching_definitions.ReachingDefinitionsAnalysis)"]
        VEXEngine["SimEngineRDVEX<br/>(angr.analyses.reaching_definitions.engine_vex.SimEngineRDVEX)"]
        AILEngine["SimEngineRDAIL<br/>(angr.analyses.reaching_definitions.engine_ail.SimEngineRDAIL)"]
        RDState["ReachingDefinitionsState<br/>(angr.analyses.reaching_definitions.rd_state.ReachingDefinitionsState)"]
        LiveDefs["LiveDefinitions<br/>(angr.knowledge_plugins.key_definitions.live_definitions.LiveDefinitions)"]
        DepGraphClass["DepGraph<br/>(angr.analyses.reaching_definitions.dep_graph.DepGraph)"]
    end
    
    Subj --> SubjectClass
    EngineSelector --> RDAnalysis
    RDAnalysis --> VEXEngine
    RDAnalysis --> AILEngine
    StateStore --> RDState
    RDState --> LiveDefs
    DepTracker --> DepGraphClass
```
Sources: [angr/analyses/reaching_definitions/reaching_definitions.py:35-125](), [angr/analyses/reaching_definitions/engine_vex.py:43-50](), [angr/analyses/reaching_definitions/engine_ail.py:31-35](), [angr/analyses/reaching_definitions/rd_state.py:36-55](), [angr/knowledge_plugins/key_definitions/live_definitions.py:80-110](), [angr/analyses/reaching_definitions/dep_graph.py:33-51]()

---

## Core Architecture and Engines

### ReachingDefinitionsAnalysis
`ReachingDefinitionsAnalysis` is instantiated with a subject (a `Function`, `Block`, or `Subject` wrapper) and optional configuration parameters like `track_tmps`, `observation_points`, `dep_graph`, and `function_handler` [angr/analyses/reaching_definitions/reaching_definitions.py:51-77](). It sets up the graph visitor and initializes state via `RDAStateInitializer` [angr/analyses/reaching_definitions/reaching_definitions.py:118-125]().

### ReachingDefinitionsState
`ReachingDefinitionsState` represents the analysis state at a given `CodeLocation` [angr/analyses/reaching_definitions/rd_state.py:36-74](). It encapsulates:
- `live_definitions`: A `LiveDefinitions` instance storing register, stack, memory, and temp definitions [angr/analyses/reaching_definitions/rd_state.py:73]().
- `all_definitions`: A set tracking all definitions ever generated [angr/analyses/reaching_definitions/rd_state.py:66]().
- `codeloc`: The current `CodeLocation` (`CodeLocation`) [angr/analyses/reaching_definitions/rd_state.py:69]().
- `heap_allocator`: A `HeapAllocator` for modeling heap addresses [angr/analyses/reaching_definitions/rd_state.py:108]().

### SimEngineRDVEX and SimEngineRDAIL
RDA uses specialized lightweight engines inheriting from `SimEngineLight` [angr/engines/light/engine.py:48-52]():
- `SimEngineRDVEX`: Processes VEX `IRSB` blocks, handling `WrTmp`, `Put`, `Store`, and jumpkind-based function calls (`_handle_function`) [angr/analyses/reaching_definitions/engine_vex.py:43-104]().
- `SimEngineRDAIL`: Processes AIL blocks, handling assignments (`_handle_stmt_Assignment`), stores, and calls [angr/analyses/reaching_definitions/engine_ail.py:31-149]().

Diagram 2: Engine Execution and Statement Observation Flow
```mermaid
sequenceDiagram
    participant RDA as ReachingDefinitionsAnalysis
    participant Engine as SimEngineRDVEX
    participant State as ReachingDefinitionsState
    participant Model as ReachingDefinitionsModel
    
    RDA->>Engine: process(state, block)
    loop For each statement
        Engine->>State: stmt_observe(BEFORE)
        State->>Model: at_new_stmt(codeloc)
        Engine->>Engine: _handle_stmt_...()
        Engine->>State: kill_and_add_definition(Atom, data)
        Engine->>State: stmt_observe(AFTER)
    end
    Engine->>RDA: Return updated ReachingDefinitionsState
```
Sources: [angr/analyses/reaching_definitions/reaching_definitions.py:35-125](), [angr/analyses/reaching_definitions/rd_state.py:36-140](), [angr/analyses/reaching_definitions/engine_vex.py:43-177](), [angr/analyses/reaching_definitions/engine_ail.py:31-149]()

---

## Tracking Definitions and Uses: Atoms and Definitions

### Atoms
An `Atom` represents a data storage location manipulated by IR instructions [angr/knowledge_plugins/key_definitions/atoms.py:26-31](). Supported atom classes include:
- `Register`: Represents a hardware register offset and size (`Register`) [angr/knowledge_plugins/key_definitions/atoms.py:80-84]().
- `MemoryLocation`: Represents memory addresses, such as stack locations via `SpOffset` or heap/global addresses (`MemoryLocation`) [angr/knowledge_plugins/key_definitions/atoms.py:150-161]().
- `Tmp`: Represents intermediate temporary variables in VEX or AIL (`Tmp`) [angr/knowledge_plugins/key_definitions/atoms.py:21]().

### Definitions
A `Definition` records the assignment of data to an `Atom` at a specific `CodeLocation` [angr/knowledge_plugins/key_definitions/definition.py:147-158](). It links the atom, its code location, and any associated tags (e.g., `ParameterTag`, `LocalVariableTag`) [angr/knowledge_plugins/key_definitions/definition.py:157-160](). Definitions can be attached to claripy ASTs via `DefinitionAnnotation` [angr/knowledge_plugins/key_definitions/live_definitions.py:52-77]().

### LiveDefinitions
`LiveDefinitions` maintains the current mapping of storage locations (registers, stack, memory, heap, tmps) to active `Definition` objects using `MultiValuedMemory` [angr/knowledge_plugins/key_definitions/live_definitions.py:80-150](). It tracks uses (`register_uses`, `stack_uses`, `memory_uses`, `tmp_uses`) and supports merging across control flow paths [angr/knowledge_plugins/key_definitions/live_definitions.py:199-245]().

Sources: [angr/knowledge_plugins/key_definitions/atoms.py:26-161](), [angr/knowledge_plugins/key_definitions/definition.py:147-165](), [angr/knowledge_plugins/key_definitions/live_definitions.py:52-245]()

---

## Memory Model and MultiValues
RDA leverages `MultiValues` to represent memory contents and register values where multiple possible values or definitions may coexist [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:13-19](). `MultiValuedMemory` implements paged memory where each byte offset stores a set of values or definitions [angr/knowledge_plugins/key_definitions/live_definitions.py:137-189](). When values diverge or precision is lost, TOP values are introduced according to `merge_into_tops` configuration settings [angr/knowledge_plugins/key_definitions/live_definitions.py:130-146]().

Sources: [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:13-19](), [angr/knowledge_plugins/key_definitions/live_definitions.py:137-189]()

---

## Dependency Graph (`DepGraph`)
When `dep_graph` is enabled, RDA constructs a `DepGraph`, which is a directed graph (`networkx.DiGraph`) where nodes are `Definition` objects and edges represent use-definition relationships [angr/analyses/reaching_definitions/dep_graph.py:33-51]().
Key methods on `DepGraph`:
- `add_node(node)`: Adds a definition node [angr/analyses/reaching_definitions/dep_graph.py:56-60]().
- `add_edge(source, destination)`: Connects a definition (source) to a referencing definition/use (destination) [angr/analyses/reaching_definitions/dep_graph.py:62-70]().
- `transitive_closure(definition)`: Computes the transitive closure of ancestor definitions for slicing and dependency analysis [angr/analyses/reaching_definitions/dep_graph.py:81-132]().

Sources: [angr/analyses/reaching_definitions/dep_graph.py:33-132]()

---

## Function Handlers and Inter-Procedural Analysis
To handle function calls during RDA without necessarily analyzing every callee fully, angr uses `FunctionHandler` subclasses (such as `LibcHandlers`) [angr/analyses/reaching_definitions/function_handler.py:1-64](), [tests/analyses/reaching_definitions/test_reachingdefinitions.py:14]().

`FunctionCallData` encapsulates information about a function call during RDA processing, including callsite location, callee address/function, calling convention (`SimCC`), prototype, argument atoms/values, and return atoms [angr/analyses/reaching_definitions/function_handler.py:65-107](). Function handlers define `depends()` methods to declare how effects (argument consumption, return value production, and register clobbering) modify the `ReachingDefinitionsState` [angr/analyses/reaching_definitions/function_handler.py:138-167]().

Diagram 3: Natural Language Space to Code Entity Space Mapping for Function Handlers
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        HandlerBase["Function Handler Base"]
        CallBundle["Function Call Data Bundle"]
        LibraryHandlers["Standard Library Handlers"]
    end
    
    subgraph CodeEntitySpace
        FunctionHandlerClass["FunctionHandler<br/>(angr.analyses.reaching_definitions.function_handler.FunctionHandler)"]
        FunctionCallDataClass["FunctionCallData<br/>(angr.analyses.reaching_definitions.function_handler.FunctionCallData)"]
        FunctionEffectClass["FunctionEffect<br/>(angr.analyses.reaching_definitions.function_handler.FunctionEffect)"]
        LibcHandlersClass["LibcHandlers<br/>(angr.analyses.reaching_definitions.function_handler_library.LibcHandlers)"]
    end
    
    HandlerBase --> FunctionHandlerClass
    CallBundle --> FunctionCallDataClass
    CallBundle --> FunctionEffectClass
    LibraryHandlers --> LibcHandlersClass
```
Sources: [angr/analyses/reaching_definitions/function_handler.py:1-167](), [tests/analyses/reaching_definitions/test_reachingdefinitions.py:14]()

---

## Observation Points
Observation points allow users to capture state snapshots at specific program locations during analysis [angr/analyses/reaching_definitions/reaching_definitions.py:58-64](). They are defined as tuples or `ObservationPoint` objects specifying whether observation occurs before (`OP_BEFORE`) or after (`OP_AFTER`) a statement or instruction [angr/knowledge_plugins/key_definitions/constants.py:20-22]().

Sources: [angr/analyses/reaching_definitions/reaching_definitions.py:58-64](), [angr/knowledge_plugins/key_definitions/constants.py:20-22]()

---

