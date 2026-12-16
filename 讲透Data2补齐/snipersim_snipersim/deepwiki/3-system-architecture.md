<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 3 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/core/core.cc](common/core/core.cc)
- [common/core/core.h](common/core/core.h)
- [common/misc/circular_queue.h](common/misc/circular_queue.h)
- [common/misc/config.cc](common/misc/config.cc)
- [common/misc/config.h](common/misc/config.h)
- [common/misc/stats.cc](common/misc/stats.cc)
- [common/misc/stats.h](common/misc/stats.h)
- [common/misc/tags.cc](common/misc/tags.cc)
- [common/misc/tags.h](common/misc/tags.h)
- [common/scripting/py_stats.cc](common/scripting/py_stats.cc)
- [common/system/simulator.cc](common/system/simulator.cc)
- [common/system/simulator.h](common/system/simulator.h)
- [pin/instruction_modeling.cc](pin/instruction_modeling.cc)
- [pin/lite/memory_modeling.cc](pin/lite/memory_modeling.cc)
- [pin/lite/memory_modeling.h](pin/lite/memory_modeling.h)
- [scripts/markers.py](scripts/markers.py)
- [scripts/roi-iter.py](scripts/roi-iter.py)
- [tools/checkdependencies.py](tools/checkdependencies.py)

</details>



This document provides an overview of Sniper's system architecture, explaining how the major components interact to simulate multi-core processors. For information about running simulations, see [Getting Started](#2), and for detailed explanations of specific subsystems, see their respective sections: [Core Simulation](#3.1), [Memory Subsystem](#3.2), [Thread Management and Scheduling](#3.3), and [Statistics Collection](#3.4).

## High-Level Architecture Overview

Sniper is built around a modular architecture that simulates processors, caches, memory, and their interactions. The simulator supports different execution modes and can model various aspects of processor behavior with different levels of detail.

```mermaid
graph TD
    Simulator["Simulator"] --> CoreManager["CoreManager"]
    Simulator --> ThreadManager["ThreadManager"]
    Simulator --> SimThreadManager["SimThreadManager"]
    Simulator --> Config["Config"]
    Simulator --> StatsManager["StatsManager"]
    Simulator --> HooksManager["HooksManager"]
    Simulator --> Decoder["dl::Decoder"]
    
    CoreManager --> Core0["Core[0]"]
    CoreManager --> CoreN["Core[N]"]
    
    Core0 --> PerfModel0["PerformanceModel"]
    Core0 --> MemMgr0["MemoryManagerBase"]
    Core0 --> Network0["Network"]
    
    ThreadManager --> Thread0["Thread[0]"]
    ThreadManager --> ThreadN["Thread[N]"]
```

Sources: [common/system/simulator.h:34-125](), [common/system/simulator.cc:106-202]()

The `Simulator` class serves as the central coordinator, instantiating and connecting all other components during initialization in the `start()` method [common/system/simulator.cc:130-202](). Each component has a specific role:

| Component | Class | Primary Responsibility |
|-----------|-------|------------------------|
| Core Management | `CoreManager` | Creates and manages simulated CPU cores [common/system/simulator.cc:147]() |
| Thread Management | `ThreadManager` | Manages application threads and their scheduling [common/system/simulator.cc:152]() |
| Simulation Threads | `SimThreadManager` | Manages host-side threads used for simulation [common/system/simulator.cc:148]() |
| Configuration | `Config` | Stores and provides access to simulation parameters [common/misc/config.h:27-149]() |
| Statistics | `StatsManager` | Collects and reports performance statistics to SQLite [common/misc/stats.cc:43-169]() |
| Event Hooks | `HooksManager` | Allows attaching callbacks to simulation events [common/system/simulator.cc:137]() |
| Decoder | `dl::Decoder` | ISA-specific instruction decoding (Intel/RISC-V) [common/system/simulator.cc:51-91]() |

## Core Component

Each simulated core is represented by a `Core` object that encapsulates core-level functionality:

```mermaid
graph TD
    Core["Core"] --> PerfModel["PerformanceModel"]
    Core --> MemMgr["MemoryManagerBase"]
    Core --> Network["Network"]
    Core --> CSMClient["ClockSkewMinimizationClient"]
    Core --> ShmemPerfModel["ShmemPerfModel"]
    Core --> BBV["BbvCount"]
    
    PerfModel --> BranchPredictor["BranchPredictor"]
    
    Core --> Thread["Thread (assigned)"]
```

Sources: [common/core/core.h:32-186](), [common/core/core.cc:67-105]()

The `Core` class provides key methods for processor simulation:

- `accessMemory()`: Initiates memory operations and tracks their timing [common/core/core.h:92]()
- `countInstructions()`: Increments instruction count and triggers `HOOK_INSTR_COUNT` or `HOOK_PERIODIC_INS` callbacks [common/core/core.cc:137-161]()
- `accessBranchPredictor()`: Models branch prediction accuracy by interfacing with the `BranchPredictor` object [common/core/core.cc:193-209]()

These methods are invoked by the instrumentation frontend (PIN or SIFT) during simulation. For more details, see [Core Simulation](#3.1).

## Memory Subsystem Architecture

The memory subsystem models a complete memory hierarchy. It is constructed during core initialization using `MemoryManagerBase::createMMU` [common/core/core.cc:100-102]().

The subsystem manages:
- **Caches**: L1-I, L1-D, L2, and LLC models.
- **Coherence**: MSI/MESI/MESIF protocols managed by directory controllers.
- **DRAM**: Parametric modeling of memory controllers.

For a detailed breakdown of memory components and interconnects, see [Memory Subsystem](#3.2).

## Thread Management and Scheduling

Sniper manages the relationship between application threads and simulated cores. The `ThreadManager` handles thread creation, while the `SimThreadManager` spawns the actual host threads that run the simulation [common/system/simulator.cc:171]().

Key features include:
- **Syscall Emulation**: Handled via `SyscallServer` [common/system/simulator.cc:138]().
- **Synchronization**: `SyncServer` manages application-level synchronization like mutexes and barriers [common/system/simulator.cc:139]().
- **Scheduling**: Support for various scheduling policies (pinned, dynamic) to map threads to cores.

For details, see [Thread Management and Scheduling](#3.3).

## Statistics Collection

Sniper uses an integrated SQLite database to store simulation results. The `StatsManager` records metrics from various components:

- **Metrics**: Registered via `registerStatsMetric` [common/misc/stats.h:104-107]().
- **Snapshots**: Triggered via `recordStats("prefix")`, which writes all current metric values to `sim.stats.sqlite3` [common/misc/stats.cc:129-169]().
- **Markers**: Allows recording specific application events (e.g., ROI begin/end) [common/misc/stats.h:78-79]().

For details on interpreting results and adding custom stats, see [Statistics Collection](#3.4).

## Initialization and Execution Flow

When Sniper starts, it follows a strict sequence to set up the environment:

```mermaid
sequenceDiagram
    participant Main
    participant Sim as "Simulator"
    participant Config
    participant CM as "CoreManager"
    participant Hooks as "HooksManager"
    
    Main->>Sim: allocate()
    Main->>Sim: setConfig(cfg, mode)
    Main->>Sim: start()
    
    Sim->>Sim: createDecoder()
    Sim->>Hooks: init()
    Sim->>Sim: new CoreManager()
    CM->>CM: Create Core objects
    
    Sim->>Sim: spawnSimThreads()
    Sim->>Hooks: callHooks(HOOK_SIM_START)
    Sim->>Sim: m_running = true
```

Sources: [common/system/simulator.cc:130-202]()

The initialization reads the configuration from the `base.cfg` file and potentially overrides it via command-line parameters. The ISA decoder is configured based on `general/arch` (e.g., "intel" or "riscv") [common/system/simulator.cc:58-64]().

## Instrumentation and Execution Models

Sniper can capture instruction flows through multiple frontends:

1. **PIN Mode**: Uses the Pin dynamic instrumentation framework. The `InstructionModeling` class handles the transition from Pin IR to Sniper performance models [pin/instruction_modeling.cc:26-36]().
2. **SIFT Mode**: Processes pre-recorded instruction traces using a `TraceManager` [common/system/simulator.cc:155]().

The instrumentation frontend provides information about instructions executed, memory addresses accessed, and branches taken. This data is fed into the `PerformanceModel` associated with each core [pin/instruction_modeling.cc:32-35]().

## Configuration System

Sniper's behavior is highly configurable through a hierarchical configuration system. The `Config` class [common/misc/config.h:27-149]() manages parameters for:
- **General Settings**: Total cores, output directory, and ROI (Region of Interest) settings [common/misc/config.cc:57-85]().
- **OS Emulation**: Pthread replacement and clock replacement flags [common/misc/config.cc:95-98]().
- **Simulation Features**: Spin loop detection, instruction-per-core hooks, and SMC support [common/misc/config.cc:101-112]().

Sources: [common/misc/config.cc:52-127](), [common/misc/config.h:70-91]()

## Conclusion

Sniper's architecture is designed for modularity, allowing researchers to swap performance models, cache hierarchies, or ISA decoders. The central `Simulator` singleton [common/system/simulator.h:127-130]() provides access to all major subsystems, ensuring a unified interface for both the instrumentation frontend and the performance-modeling backend.

---

