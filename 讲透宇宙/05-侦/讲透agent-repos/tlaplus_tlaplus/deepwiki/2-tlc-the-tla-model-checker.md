<!-- source: DeepWiki mcp.deepwiki.com · repo tlaplus/tlaplus · page 2 TLC: The TLA+ Model Checker · fetched 2026-11-19 -->

# TLC: The TLA+ Model Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla)
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java](tlatools/org.lamport.tlatools/src/tlc2/TLC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java](tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java)
- [tlatools/org.lamport.tlatools/test-model/TLCSet.tla](tlatools/org.lamport.tlatools/test-model/TLCSet.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg](tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla](tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla](tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java)

</details>



## Purpose and Scope

TLC is the core engine for verifying TLA+ specifications by either exhaustively exploring their state space (model checking) or generating random execution traces (simulation). This page gives a high-level overview of TLC’s architecture, its execution modes, and how TLC processes TLA+ specifications. It serves as an entry point to detailed child pages focused on specific components and features of TLC.

This is a **parent page**. For detailed technical information, refer to these child pages:
- [TLC Core Architecture](#2.1)
- [Specification Processing](#2.2)
- [Model Checking Mode](#2.3)
- [Simulator Mode](#2.4)
- [Debugging Infrastructure](#2.5)
- [Value System and State Representation](#2.6)
- [Trace Management and Serialization](#2.7)
- [Built-in Modules and Extensions](#2.8)

---

## Execution Entry Point: The TLC Class

The `tlc2.TLC` class is the main entry point for running TLC. It parses command-line arguments, configures runtime parameters, and determines the main mode of execution: model checking or simulation.

- **RunMode selection:** TLC supports two primary modes:
  - `MODEL_CHECK` for exhaustive state space exploration.
  - `SIMULATE` for generating random execution traces.
- **Parameter handling:** Command-line options include specification/config files, checkpoint recovery, worker thread count, seed for randomness, liveness checking flags, and trace files.
- **Mode dispatch:** After setting up, TLC dispatches execution to either the `ModelChecker` class (model checking) or the `Simulator` class (simulation).

```mermaid
graph TB
    Main["TLC.main()"] --> HandleParams["handleParameters()"]
    HandleParams --> Process["process()"]
    Process --> Decision{"RunMode?"}
    Decision -->|MODEL_CHECK| MC["ModelChecker.modelCheckImpl()"]
    Decision -->|SIMULATE| Sim["Simulator.simulate()"]
    
    MC --> Workers["Spawn Worker threads"]
    Sim --> SimWorkers["Spawn SimulationWorker threads"]
    
    Workers --> Exploration["State space exploration and checking"]
    SimWorkers --> RandomTraces["Random trace generation"]
```

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:87-237](), [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:301-377]()  

For detailed mechanisms of argument parsing and run mode setup, see [TLC Core Architecture](#2.1).

---

## TLC Specification Processing

TLC relies on the `Tool` abstraction (`tlc2.tool.impl.Tool` and subclasses like `FastTool`) to represent and evaluate TLA+ specifications. Specification files are parsed and processed by SANY, the TLA+ front-end, and then loaded and prepared by `SpecProcessor`.

- **Parsing and semantic analysis** are handled externally by SANY, producing an internal semantic graph.
- **SpecProcessor** applies configuration overrides, identifies constants, invariants, temporal formulas, and properties.
- Tool implementations encapsulate the initial states predicate, next-state relations, invariants, and safety/liveness properties.
- TLC operators such as `TLCGet`/`TLCSet` enable interaction with TLC’s internal runtime state from the specification.

This abstraction enables TLC to evaluate initial/next states and check properties during exploration.

**Sources:** Indirectly referenced in `tlc2.tool.impl.Tool` [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java:112-294]()

For an in-depth explanation, see [Specification Processing](#2.2).

---

## Model Checking Mode Architecture

The model checker explores the full reachable state space of a TLA+ specification by enumerating states and checking properties.

### Key Components

```mermaid
graph TB
    subgraph ModelChecker
        MC["tlc2.tool.ModelChecker"]
        FPSet["tlc2.tool.fp.FPSet"]
        StateQueue["tlc2.tool.queue.IStateQueue"]
        Trace["ConcurrentTLCTrace"]
    end
    
    subgraph WorkerThreads
        W0["Worker Thread 0"]
        W1["Worker Thread 1"]
        Wn["Worker Thread N"]
    end
    
    subgraph SpecEval
        Tool["tlc2.tool.impl.Tool / FastTool"]
        SpecProc["tlc2.tool.impl.SpecProcessor"]
    end
    
    MC --> FPSet
    MC --> StateQueue
    MC --> Trace
    
    W0 --> StateQueue
    W0 --> FPSet
    W0 --> Tool
    
    W1 --> StateQueue
    W1 --> FPSet
    W1 --> Tool
    
    Wn --> StateQueue
    Wn --> FPSet
    Wn --> Tool
    
    Tool --> SpecProc
```

- **`ModelChecker`**: Orchestrates state space search, manages workers, fingerprints, trace files.
- **`Worker` threads**: Each worker dequeues states, computes successor states via `Tool.getNextStates()`, checks invariants, detects deadlocks, and updates coverage statistics.
- **Fingerprint set (`FPSet`)**: Efficiently stores fingerprints of visited states to prevent re-exploration.
- **State queue (`IStateQueue`)**: Maintains states whose successors are yet to be explored.
- **Trace management**: `ConcurrentTLCTrace` stores the path for counterexample reconstruction.
- **Tool instance**: Provides evaluation of next-state relation and predicates.

### Liveness and Deadlock Checking

- Liveness properties are checked by specialized algorithms integrated with model checking.
- Deadlocks are detected when a state has no successors.
- Workers update and consult these checks dynamically during exploration.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java:48-117](), [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java:40-158]()

For more, see [Model Checking Mode](#2.3).

---

## Simulator Mode Architecture

The simulator (`tlc2.tool.Simulator`) executes simulations by generating random execution traces instead of exhaustive exploration.

### Architecture Overview

```mermaid
graph TB
    Sim["tlc2.tool.Simulator"]
    Tool["tlc2.tool.impl.Tool / FastTool"]
    LiveCheck["tlc2.tool.liveness.ILiveCheck"]
    WorkerQueue["BlockingQueue<SimulationWorkerResult>"]
    
    subgraph SimulationWorkers ["SimulationWorker Threads"]
        SW0["SimulationWorker 0"]
        SW1["SimulationWorker 1"]
        SWn["SimulationWorker N"]
    end
    
    Sim --> Tool
    Sim --> LiveCheck
    Sim --> WorkerQueue
    
    SW0 --> Tool
    SW0 --> LiveCheck
    SW0 --> WorkerQueue
    
    SW1 --> Tool
    SW1 --> LiveCheck
    SW1 --> WorkerQueue
    
    SWn --> Tool
    SWn --> LiveCheck
    SWn --> WorkerQueue
```

### Core Concepts

- Simulation workers generate random traces guided by the next-state relation.
- Workers track encountered errors such as invariant or liveness violations and report results asynchronously.
- The simulation supports multiple workers to parallelize trace generation.
- Liveness checking (`ILiveCheck`) is optionally integrated to validate temporal properties along traces.
- Special variants include reinforcement learning-based simulators that adjust trace generation strategies.

### TLCGet and TLCSet Operators

- The simulation environment supports TLC’s built-in `TLCGet` and `TLCSet` operators to inspect and modify runtime parameters dynamically.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:66-166](), [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:83-134]()

For an extensive description, see [Simulator Mode](#2.4).

---

## State Representation and the Value System

TLC represents states and values with a dedicated hierarchy of `Value` classes, enabling efficient evaluation and manipulation of TLA+ data structures.

### Value Type Hierarchy

```mermaid
graph TD
    Value["tlc2.value.impl.Value"]
    RecordValue["RecordValue"]
    FcnRcdValue["FcnRcdValue"]
    TupleValue["TupleValue"]
    SetEnumValue["SetEnumValue"]
    IntValue["IntValue"]
    StringValue["StringValue"]
    
    Value --> RecordValue
    Value --> FcnRcdValue
    Value --> TupleValue
    Value --> SetEnumValue
    Value --> IntValue
    Value --> StringValue
```

- `TLCState` encapsulates a full TLA+ state as mappings from variable names to `Value` instances.
- States are fingerprinted to 64-bit hashes for fast comparison and storage in sets (`FPSet`).
- Value normalization ensures consistent and canonical forms for equivalence testing.
- Serialization and deserialization of states are supported via `ValueOutputStream` and `ValueInputStream`.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java:65-100](), (inferred from knowledge of TLCState and value classes)

For more information, see [Value System and State Representation](#2.6).

---

## Trace Management and Serialization

TLC stores and reconstructs counterexample traces as sequences of states and transitions.

- **Trace Dumping**: On error, TLC writes traces to files in various formats:
  - Binary trace: via `_TLCTrace.tla` module.
  - JSON trace: via `_JsonTrace.tla`.
  - Graph visualization: via `_DotTrace.tla`.
  - TLA+ specification generation: via `_TLCTESpec.tla`.
- **Trace Loading**: TLC can load saved traces to replay or check behavior.
- Trace constraints ensure loaded traces represent valid execution fragments.

**Sources:** [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:1-88](), [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:1-79]()

See [Trace Management and Serialization](#2.7) for full details.

---

## Debugging and Extensions

### Debugging Infrastructure

- The TLC debugger offers an integrated development experience using the Debug Adapter Protocol.
- `TLCDebugger` acts as the DAP server and integrates with tools like the TLA+ Toolbox.
- Debugging features include breakpoints, stepping, stack frames, and external debugger integration.

### Built-in Modules and Extensions

- TLC ships with built-in implementations of key TLA+ modules:
  - `TLC.tla`
  - `Sequences.tla`
  - `Naturals.tla`
  - `Integers.tla`
- These modules are optimized with Java overrides to improve performance.
- The `TLCGet` and `TLCSet` operators provide access to TLC’s internal runtime data.
- Coverage statistics for checking specification completeness are enabled via `CostModelCreator`.
- Action flow graphs assist in understanding action dependencies in the specification.

For more details, see [Debugging Infrastructure](#2.5) and [Built-in Modules and Extensions](#2.8).

---

## Checkpointing and Recovery

TLC periodically saves its current progress to a checkpoint, capturing the state queue, set of visited states, and trace information. This enables recovery and continuation after an interruption.

- The `ModelChecker` controls checkpoint creation and recovery.
- On recovery, TLC restores data structures such as the state queue and fingerprint set from checkpoint files.
- This feature ensures that long-running model checking sessions can be resumed efficiently.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java:108-133](), [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:150-160]()

---

# Summary

TLC provides a robust and extensible framework for verifying TLA+ specifications through two primary modes: exhaustive model checking and randomized simulation. Its architecture cleanly separates specification evaluation, state management, and concurrency control, supported by rich debugging, trace management, and checkpointing features.

For further technical details, explore the dedicated child pages listed at the top of this document.

---

