<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [LICENSE](LICENSE)
- [LICENSE.academic](LICENSE.academic)
- [Makefile](Makefile)
- [Makefile.config](Makefile.config)
- [NOTICE](NOTICE)
- [common/Makefile](common/Makefile)
- [common/misc/tags.cc](common/misc/tags.cc)
- [common/misc/tags.h](common/misc/tags.h)
- [common/performance_model/performance_models/interval_performance_model/interval_contention_boom_v1.cc](common/performance_model/performance_models/interval_performance_model/interval_contention_boom_v1.cc)
- [common/performance_model/performance_models/interval_performance_model/interval_contention_boom_v1.h](common/performance_model/performance_models/interval_performance_model/interval_contention_boom_v1.h)
- [common/system/simulator.cc](common/system/simulator.cc)
- [common/system/simulator.h](common/system/simulator.h)
- [record-trace](record-trace)
- [run-sniper](run-sniper)
- [sift/recorder/sift_recorder.cc](sift/recorder/sift_recorder.cc)
- [standalone/Makefile](standalone/Makefile)
- [tools/viz/css/jquery.svg.css](tools/viz/css/jquery.svg.css)
- [tools/viz/scripts/jquery-1.8.3.min.js](tools/viz/scripts/jquery-1.8.3.min.js)
- [tools/viz/scripts/jquery.svg.min.js](tools/viz/scripts/jquery.svg.min.js)

</details>



Sniper is a high-performance, multi-core x86 simulator designed for rapid yet accurate simulation of complex multi-threaded and multi-program workloads. This document provides a technical overview of Sniper's architecture, components, and simulation capabilities.

Sniper bridges the gap between high-level analytical models and detailed cycle-accurate simulators by using interval simulation for core modeling, delivering a favorable balance between simulation speed and accuracy.

## Key Capabilities

- **Fast yet accurate simulation**: Utilizes interval-based core models to achieve high simulation throughput.
- **Multi-ISA Support**: Support for x86 (Intel/SDE), and initial support for RISC-V and ARM64 [CHANGELOG:15-40]().
- **Flexible Frontend**: Integration with Intel Pin, Intel SDE, and DynamoRIO for instruction stream generation [Makefile:6-14]().
- **Heterogeneous Modeling**: Supports different core configurations within a single simulation using a tag-based configuration system [common/misc/tags.cc:18-43]().
- **Extensive Analysis**: Built-in support for CPI stack analysis, McPAT power modeling, and interactive visualization [run-sniper:22-36]().

Sources: [CHANGELOG:1-239](), [run-sniper:10-57](), [Makefile:6-14]()

## System Architecture

The following diagram maps the high-level functional blocks to the primary classes and scripts in the codebase.

```mermaid
flowchart TB
    subgraph "Simulation Control (Python Space)"
        RunSniper["run-sniper script\n(Entry Point)"]
        RecordTrace["record-trace\n(SIFT Generation)"]
        SniperLib["sniper_lib.py\n(Environment Setup)"]
    end

    subgraph "Simulator Core (C++ Space)"
        SimulatorClass["Simulator\n(common/system/simulator.cc)"]
        CoreManager["CoreManager\n(common/system/core_manager.cc)"]
        ThreadManager["ThreadManager\n(common/system/thread_manager.cc)"]
        MagicServer["MagicServer\n(common/system/magic_server.cc)"]
        StatsManager["StatsManager\n(common/system/stats.cc)"]
    end

    subgraph "Performance & Memory"
        CoreModels["PerformanceModels\n(Interval/ROB)"]
        MemSubsystem["Memory Subsystem\n(Caches/DRAM)"]
        Decoder["dl::Decoder\n(decoder_lib/)"]
    end
    
    subgraph "Trace Infrastructure"
        SiftRecorder["sift_recorder\n(sift/recorder/)"]
        SiftWriter["SiftWriter\n(sift/sift_writer.cc)"]
        TraceManager["TraceManager\n(common/system/trace_manager.cc)"]
    end

    RunSniper --> RecordTrace
    RunSniper --> SimulatorClass
    SimulatorClass --> CoreManager
    SimulatorClass --> ThreadManager
    SimulatorClass --> MagicServer
    SimulatorClass --> StatsManager
    SimulatorClass --> Decoder
    CoreManager --> CoreModels
    CoreManager --> MemSubsystem
    SiftRecorder --> SiftWriter
    SiftWriter -.-> TraceManager
    TraceManager --> CoreModels
```

Sources: [common/system/simulator.cc:130-202](), [common/system/simulator.h:34-125](), [run-sniper:1-51](), [Makefile:108-139]()

## Simulation Modes and Execution Flow

Sniper transitions through different instrumentation modes to balance speed and detail. These transitions are often triggered by application markers (ROI) or instruction counts.

- **Fast-Forward**: High-speed instruction counting with minimal timing modeling.
- **Cache-Only**: Models memory hierarchy but assumes 1-IPC for cores [CHANGELOG:67-68]().
- **Detailed**: Full timing simulation using the selected performance model (e.g., Interval or ROB).

```mermaid
sequenceDiagram
    participant App as Application Binary
    participant Recorder as Sift::Recorder
    participant Sim as Simulator::Simulator
    participant Perf as PerformanceModel
    
    Note over App,Sim: Initialization
    Sim->>Sim: createDecoder() [simulator.cc:51]
    Sim->>Sim: spawnSimThreads() [simulator.cc:171]
    
    Note over App,Recorder: Fast-Forward Phase
    App->>Recorder: Instructions
    Recorder->>Sim: Sift::ModeFastForward
    
    Note over App,Recorder: ROI Start (sim_api.h)
    App->>Recorder: Magic(SIM_CMD_ROI_START) [sift_recorder.cc:237]
    Recorder->>Sim: setInstrumentationMode(Sift::ModeDetailed)
    
    Note over Sim,Perf: Detailed Simulation
    Sim->>Perf: Process Instruction Stream
    
    Note over App,Recorder: ROI End
    App->>Recorder: Magic(SIM_CMD_ROI_END) [sift_recorder.cc:47]
    Sim->>Sim: recordStats("stop") [simulator.cc:216]
```

Sources: [common/system/simulator.cc:171-181](), [sift/recorder/sift_recorder.cc:45-55](), [sift/recorder/sift_recorder.cc:237-248]()

## Core Components

### SIFT Trace System
The Sniper Instruction Flow Trace (SIFT) system decouples the instrumentation frontend from the simulation backend. The `sift_recorder` is a Pintool (or SDE tool) that captures the instruction stream and transmits it via pipes or files using `SiftWriter` [sift/recorder/sift_recorder.cc:183-210]().

### Simulator Core
The `Simulator` class is a singleton coordinating all sub-managers. It handles the lifecycle of the simulation from `start()` to `release()` [common/system/simulator.cc:33-43](). Key members include:
- `m_decoder`: A `dl::Decoder` instance initialized for the target architecture (Intel or RISC-V) [common/system/simulator.cc:51-91]().
- `m_core_manager`: Manages the lifecycle and distribution of `Core` objects [common/system/simulator.h:51]().
- `m_magic_server`: Handles `sim_api.h` calls like ROI markers and instruction counting [common/system/simulator.h:49]().

### Configuration and Tags
Sniper uses a hierarchical configuration system. The `TagsManager` allows for heterogeneous systems by parsing sections in the `.cfg` files that assign specific properties to specific core IDs [common/misc/tags.cc:18-43]().

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Simulator` | Central Coordination | [common/system/simulator.h:34]() |
| `dl::Decoder` | Multi-ISA Decoding | [common/system/simulator.cc:89]() |
| `TagsManager` | Heterogeneous Configs | [common/misc/tags.cc:18]() |
| `SiftWriter` | Trace Generation | [sift/recorder/sift_recorder.cc:34]() |

Sources: [common/system/simulator.cc:51-91](), [common/system/simulator.h:34-125](), [common/misc/tags.cc:18-43]()

## Analysis and Visualization

Sniper provides a post-processing pipeline to turn raw statistics into insights:
1. **Statistics Collection**: `StatsManager` records metrics into `sim.stats.sqlite3` [common/system/simulator.cc:184-190]().
2. **Power Modeling**: Integration with McPAT for energy estimation [CHANGELOG:68-73]().
3. **Visualization**: The `--viz` and `--viz-aso` flags trigger Python scripts that generate interactive HTML/SVG views of the simulation [run-sniper:23-24]().

Sources: [run-sniper:23-24](), [common/system/simulator.cc:216-217](), [CHANGELOG:68-73]()

---

