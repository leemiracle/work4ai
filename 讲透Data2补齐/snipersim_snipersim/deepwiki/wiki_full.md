# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.config](Makefile.config)
- [common/Makefile](common/Makefile)
- [docker/Dockerfile-ubuntu-16.04](docker/Dockerfile-ubuntu-16.04)
- [docker/Dockerfile-ubuntu-18.04](docker/Dockerfile-ubuntu-18.04)
- [docker/Dockerfile-ubuntu-20.04](docker/Dockerfile-ubuntu-20.04)
- [docker/Dockerfile-ubuntu-22.04](docker/Dockerfile-ubuntu-22.04)
- [docker/Makefile](docker/Makefile)
- [frontend/dr-frontend/dr_fe_control.tcc](frontend/dr-frontend/dr_fe_control.tcc)
- [frontend/dr-frontend/dr_fe_lock.tcc](frontend/dr-frontend/dr_fe_lock.tcc)
- [frontend/dr-frontend/dr_frontend.cc](frontend/dr-frontend/dr_frontend.cc)
- [record-trace](record-trace)
- [run-sniper](run-sniper)
- [sift/recorder/sift_recorder.cc](sift/recorder/sift_recorder.cc)
- [standalone/Makefile](standalone/Makefile)

</details>



This page provides an introduction to the Sniper Multi-Core Simulator, explaining how to set up and run your first simulations. It covers the basic architecture, workflow, and essential commands needed to begin using Sniper effectively. For detailed installation instructions, see [Installation and Setup](#2.1), and for comprehensive simulation options, see [Running Simulations](#2.2).

## Sniper Overview

Sniper is a parallel, high-speed and accurate x86 simulator designed for both application analysis and hardware architecture research. It uses a front-end (typically Pin or SDE) to collect instruction traces and a modular back-end to simulate processor architectures.

### Simulation Flow

The diagram below illustrates the basic workflow when using Sniper:

```mermaid
flowchart TD
    subgraph "Trace Generation"
        Application["Application Binary"] --> PinTool["pin_sim.so / sift_recorder"]
        PinTool --> SiftWriter["SiftWriter"]
        SiftWriter --> TraceFiles["SIFT Trace Files (.sift)"]
    end
    
    subgraph "Simulation Engine"
        TraceFiles --> SiftReader["SiftReader"]
        SiftReader --> CoreModel["CoreModel"]
        CoreModel <--> MemorySubsystem["MemorySubsystem"]
        CoreModel --> PerformanceModel["PerformanceModel"]
        PerformanceModel --> SimStats["sim.stats"]
    end
    
    subgraph "Analysis Tools"
        SimStats --> McPAT["mcpat.py"]
        SimStats --> CpiStack["cpistack.py"]
        SimStats --> Viz["viz.py"]
    end
```

Sources: [run-sniper:1-51](), [sift/recorder/sift_recorder.cc:27-38](), [sift/recorder/sift_recorder.cc:227-230]()

## Basic Setup

Before running simulations, you need to set up Sniper on your system. The build system coordinates several libraries and the standalone simulator binary.

### Build Architecture

```mermaid
graph TD
    Makefile["Makefile"] --> CommonMake["common/Makefile"]
    Makefile --> SiftMake["sift/Makefile"]
    Makefile --> StandaloneMake["standalone/Makefile"]
    
    CommonMake --> LIB_CARBON["lib/libcarbon_sim.a"]
    SiftMake --> LIB_SIFT["sift/libsift.a"]
    StandaloneMake --> STANDALONE["lib/sniper"]
    
    LIB_CARBON --> STANDALONE
    LIB_SIFT --> STANDALONE
    LIB_DECODER["decoder_lib/libdecoder.a"] --> STANDALONE
```

Sources: [Makefile:5-14](), [Makefile:108-138](), [standalone/Makefile:25-35]()

### Quick Installation

Sniper requires Linux and a set of dependencies, including Pin or SDE (Intel Software Development Emulator). The system supports automated dependency fetching via the `Makefile`.

1. **Clone the repository**:
   ```bash
   git clone https://github.com/snipersim/snipersim.git
   ```

2. **Build Sniper**:
   ```bash
   cd snipersim
   make
   ```

The `Makefile` detects the architecture [Makefile.config:1-11]() and manages downloads for `pin_kit`, `sde_kit`, `xed`, and `mcpat` [Makefile:189-210](). Dockerfiles are also provided for reproducible environments [docker/Makefile:1-16]().

For detailed installation instructions and troubleshooting, refer to [Installation and Setup](#2.1).

Sources: [Makefile:67-68](), [Makefile.config:14-27](), [docker/Dockerfile-ubuntu-22.04:1-31]()

## Running Your First Simulation

After installation, you can run simulations using the `run-sniper` script. Sniper supports two main modes: direct execution and trace-based simulation.

### Core Components Interaction

```mermaid
graph TD
    RunSniper["run-sniper"] --> RecordTrace["record-trace"]
    RunSniper --> SniperStandalone["lib/sniper"]
    
    RecordTrace --> SiftRecorder["sift_recorder / pin_frontend"]
    SiftRecorder --> SiftWriter["SiftWriter"]
    
    SniperStandalone --> SiftReader["SiftReader"]
    SniperStandalone --> SimControl["SimControl"]
    SniperStandalone --> StatsManager["StatsManager"]
```

Sources: [run-sniper:1-51](), [record-trace:1-14](), [standalone/Makefile:25-35]()

### Basic Command Structure

The `run-sniper` script is the primary entry point [run-sniper:10-51]().

```bash
./run-sniper [options] -- <cmdline>
```

Example commands:
* **Default run**: `./run-sniper -- /bin/ls` [run-sniper:53]()
* **Specific config**: `./run-sniper -c gainestown -- ./hello` [run-sniper:16-17]()
* **Multi-core**: `./run-sniper -n 4 -- ./parallel_app` [run-sniper:14]()

Sources: [run-sniper:10-58]()

### Trace-Based Simulation

For more controlled experiments, you can use `record-trace` to generate SIFT traces [record-trace:11-14]().

1. **Record**:
   ```bash
   ./record-trace -o mytrace -- ./app
   ```
2. **Simulate**:
   ```bash
   ./run-sniper --traces=mytrace
   ```

Sources: [record-trace:13-14](), [run-sniper:46]()

## Simulation Modes and Options

Sniper provides several simulation modes to balance speed and accuracy:

* **Fast-Forward**: Skips detailed simulation until a trigger [run-sniper:38]().
* **Cache-Only**: Only simulates the memory hierarchy [run-sniper:37]().
* **Detailed**: Full performance modeling [sift/recorder/sift_recorder.cc:228]().

| Option | Description | Code Reference |
|--------|-------------|----------------|
| `-c` | Config file(s) | [run-sniper:16]() |
| `-n` | Core count | [run-sniper:14]() |
| `--roi` | Simulation in Region of Interest | [run-sniper:20]() |
| `--viz` | Enable visualization | [run-sniper:23]() |
| `--power` | Enable McPAT power modeling | [run-sniper:36]() |

Sources: [run-sniper:10-51]()

## Region of Interest (ROI)

Sniper uses ROI markers to focus simulation on critical code sections. This is handled via the `sim_api.h` interface.

```mermaid
sequenceDiagram
    participant App as Application
    participant Sift as SIFT Recorder
    participant Sniper as Sniper Backend

    App->>Sift: SimRoiStart() (Magic Instruction)
    Sift->>Sniper: SIM_CMD_ROI_START
    Note over Sniper: Detailed Simulation
    App->>Sift: SimRoiEnd()
    Sift->>Sniper: SIM_CMD_ROI_END
```

The `sift_recorder` handles these magic instructions to toggle instrumentation modes [sift/recorder/sift_recorder.cc:137-181]().

Sources: [sift/recorder/sift_recorder.cc:45-55](), [sift/recorder/sift_recorder.cc:237]()

## Output and Analysis

Simulations generate several files in the output directory (default is current directory `.`) [run-sniper:62]().

| File | Description |
|------|-------------|
| `sim.out` | Text summary of simulation results. |
| `sim.cfg` | The final configuration used for the run. |
| `sim.stats.sqlite3` | Database containing all collected statistics. |

Analysis tools like `cpistack.py` and `viz.py` consume these files to provide insights into bottleneck distribution and power consumption.

Sources: [run-sniper:15](), [.gitignore:21-28]()

## Next Steps

* [Installation and Setup](#2.1) — Detailed instructions for dependencies and environment.
* [Running Simulations](#2.2) — Advanced command-line usage and application annotation.
* [System Architecture](#3) — How the core and memory models are structured.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.config](Makefile.config)
- [common/Makefile](common/Makefile)
- [common/Makefile.common](common/Makefile.common)
- [docker/Dockerfile-ubuntu-16.04](docker/Dockerfile-ubuntu-16.04)
- [docker/Dockerfile-ubuntu-18.04](docker/Dockerfile-ubuntu-18.04)
- [docker/Dockerfile-ubuntu-20.04](docker/Dockerfile-ubuntu-20.04)
- [docker/Dockerfile-ubuntu-22.04](docker/Dockerfile-ubuntu-22.04)
- [docker/Makefile](docker/Makefile)
- [frontend/dr-frontend/dr_fe_control.tcc](frontend/dr-frontend/dr_fe_control.tcc)
- [frontend/dr-frontend/dr_fe_lock.tcc](frontend/dr-frontend/dr_fe_lock.tcc)
- [frontend/dr-frontend/dr_frontend.cc](frontend/dr-frontend/dr_frontend.cc)
- [pin/Makefile](pin/Makefile)
- [sift/Makefile](sift/Makefile)
- [sift/recorder/Makefile](sift/recorder/Makefile)
- [sift/recorder/makefile.sde.rules](sift/recorder/makefile.sde.rules)
- [sift/recorder/sift/makefile.pin](sift/recorder/sift/makefile.pin)
- [standalone/Makefile](standalone/Makefile)
- [tools/env_setup.py](tools/env_setup.py)
- [tools/env_setup.sh](tools/env_setup.sh)
- [tools/makebuildscripts.py](tools/makebuildscripts.py)

</details>



This page provides detailed technical instructions for installing the Sniper Multi-Core Simulator and setting up the environment. It covers the build system, external dependency management (Pin, SDE, XED, McPAT), and containerized setup via Docker.

## System Requirements

Sniper requires a 64-bit Linux environment. While it supports simulating 32-bit targets, the host system and compiler must meet specific version requirements.

### Toolchain and Libraries
Sniper requires a modern C++ toolchain and several development libraries:

| Component | Requirement | Purpose |
|:---|:---|:---|
| **Compiler** | GCC/G++ >= 5.0 | Support for C++20 features [Makefile.config:47-50]() |
| **Build System** | GNU Make, CMake | Orchestrating the multi-component build [Makefile:116-117]() |
| **Python** | Python 3 (with `python3-config`) | Scripting hooks and analysis tools [common/Makefile.common:48-61]() |
| **Libraries** | `libsqlite3`, `zlib`, `libbz2`, `libboost` | Stats storage, trace compression, and utilities [common/Makefile.common:43-57]() |
| **Arch Support** | `libc6:i386`, `libstdc++6:i386` | Required for running the Pin/SDE frontends [docker/Dockerfile-ubuntu-22.04:15-17]() |

Sources: [Makefile.config:44-50](), [common/Makefile.common:48-67](), [docker/Dockerfile-ubuntu-22.04:20-31]()

## Build System Architecture

Sniper's build system is centralized in the root `Makefile`, which orchestrates the compilation of several distinct sub-projects and the retrieval of binary kits.

### Target Mapping
The following diagram maps the high-level build targets to their respective source locations and output entities.

```mermaid
graph TD
    subgraph "Build Targets (Makefile)"
        ALL["make all"]
        LIB_CARBON["libcarbon_sim.a"]
        LIB_SIFT["libsift.a"]
        LIB_DECODER["libdecoder.a"]
        PIN_SIM["pin_sim.so"]
        STANDALONE["sniper (standalone)"]
    end

    subgraph "Code Entities"
        COMMON_DIR["common/"]
        SIFT_DIR["sift/"]
        DECODER_DIR["decoder_lib/"]
        PIN_DIR["pin/"]
        STANDALONE_DIR["standalone/"]
    end

    ALL --> LIB_CARBON
    ALL --> LIB_SIFT
    ALL --> LIB_DECODER
    ALL --> PIN_SIM
    ALL --> STANDALONE

    LIB_CARBON --- COMMON_DIR
    LIB_SIFT --- SIFT_DIR
    LIB_DECODER --- DECODER_DIR
    PIN_SIM --- PIN_DIR
    STANDALONE --- STANDALONE_DIR

    style ALL stroke-width:4px
```
Sources: [Makefile:5-14](), [Makefile:108-138]()

### Build Configuration Logic
The build system detects the host architecture using `uname -m` and sets `SNIPER_TARGET_ARCH` to either `intel64` or `ia32` [Makefile.config:1-11](). It then exports several critical paths:
* `PIN_HOME`: Defaults to `$(SIM_ROOT)/pin_kit` [Makefile.config:14]().
* `SDE_HOME`: Defaults to `$(SIM_ROOT)/sde_kit` [Makefile.config:15]().
* `XED_HOME`: Defaults to `$(SIM_ROOT)/xed_kit` [Makefile.config:27]().

If `USE_SDE=1` (the default), `PIN_HOME` is redirected to the Pin kit bundled inside SDE [Makefile.config:16-17]().

## Dependency Management

Sniper automates the retrieval of complex dependencies like Intel Pin and SDE to ensure version compatibility.

### Front-end Selection
Sniper supports three primary front-ends for instruction acquisition, controlled by environment variables during `make`:
1. **SDE (Default)**: Intel Software Development Emulator. Set via `USE_SDE=1` [Makefile:56]().
2. **Pin**: Standard Intel Pin. Set via `USE_PIN=1` [Makefile:32]().
3. **Pinplay**: For checkpointing/deterministic replay. Set via `USE_PINPLAY=1` [Makefile:40]().

The build system enforces that only one of these front-ends is active at a time [Makefile:58-63]().

### External Components Workflow
The `dependencies` target in the root `Makefile` handles the download and installation of binary kits and support libraries.

```mermaid
sequenceDiagram
    participant M as Makefile
    participant W as Wget/Git
    participant B as Builder (mfile.py/cmake)

    M->>W: Download SDE/Pin Tarball
    W-->>M: sde-external-*.tar.gz
    M->>M: Extract to sde_kit/ [Makefile:214-222]
    
    M->>W: Clone XED & MBUILD [Makefile:177, 185]
    W-->>M: xed/ & mbuild/
    M->>B: Run mfile.py install [Makefile:192]
    B-->>M: xed_kit/
    
    M->>W: Download McPAT [Makefile:240]
    W-->>M: mcpat/
```
Sources: [Makefile:171-193](), [Makefile:210-235](), [Makefile:237-243]()

## Docker-based Setup

For users who prefer a containerized environment, Sniper provides Dockerfiles for various Ubuntu versions (16.04, 18.04, 20.04, 22.04).

### Docker Image Construction
The `docker/Makefile` manages image creation. It automatically detects the local timezone to prevent interactive prompts during `tzdata` installation [docker/Makefile:7-9]().

To build the environment:
```bash
cd docker
make UBUNTU_VERSION=22.04
```

The Dockerfiles perform the following key steps:
1. **Multi-arch Support**: Adds `i386` architecture to support 32-bit Pin/SDE binaries [docker/Dockerfile-ubuntu-22.04:7]().
2. **Toolchain Installation**: Installs `build-essential`, `cmake`, and `python3-dev` [docker/Dockerfile-ubuntu-22.04:20-24]().
3. **Optional ISA Support**: Installs libraries for RISC-V tools (e.g., `libmpc-dev`, `device-tree-compiler`) [docker/Dockerfile-ubuntu-22.04:33-54]().

Sources: [docker/Makefile:1-25](), [docker/Dockerfile-ubuntu-22.04:1-63]()

## Build System Configuration

After compilation, Sniper generates configuration scripts that define the environment for running simulated applications.

### buildconf Generation
The script `tools/makebuildscripts.py` generates `config/buildconf.sh` and `config/buildconf.makefile` [tools/makebuildscripts.py:65-75](). These files contain:
* **SNIPER_CFLAGS**: Includes the path to `sim_api.h` [tools/makebuildscripts.py:9, 46]().
* **SNIPER_LDFLAGS**: Linker flags to include `libcarbon_sim` and `pthread` [tools/makebuildscripts.py:48]().
* **Architecture Flags**: `-m32` for `ia32` targets to ensure proper binary compatibility [tools/makebuildscripts.py:15-16]().

### Optimization Levels
The build system respects the `DEBUG` variable:
* `DEBUG=1`: Sets `-O0 -g` for debugging [Makefile.config:64-65]().
* Default: Sets `-O2 -g` for performance [Makefile.config:67]().

Sources: [tools/makebuildscripts.py:1-76](), [Makefile.config:64-69]()

## Verification and Testing

Once the build completes, the following artifacts should exist in the `lib/` directory:
* `sniper`: The standalone simulator binary [Makefile:5]().
* `libcarbon_sim.a`: The primary simulation engine library [Makefile:8]().
* `pin_sim.so`: The Pintool used for instrumentation [Makefile:9]().
* `libsift.a`: The SIFT (Sniper Instruction Flow Trace) interface library [Makefile:11]().

To verify the installation, users can run the test suite:
```bash
cd test/fft
make run
```
This triggers the `sim_api` which communicates with the simulator via the front-end (Pin/SDE) [tools/makebuildscripts.py:8-10]().

Sources: [Makefile:5-14](), [standalone/Makefile:25-35]()

---

# Page: Running Simulations

# Running Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/beckton.cfg](config/beckton.cfg)
- [config/dunnington.cfg](config/dunnington.cfg)
- [config/gainestown.cfg](config/gainestown.cfg)
- [config/nehalem.cfg](config/nehalem.cfg)
- [include/sim_api.h](include/sim_api.h)
- [record-trace](record-trace)
- [run-sniper](run-sniper)
- [sift/recorder/cond.cc](sift/recorder/cond.cc)
- [sift/recorder/cond.h](sift/recorder/cond.h)
- [sift/recorder/intrabarrier_analysis.h](sift/recorder/intrabarrier_analysis.h)
- [sift/recorder/sift_recorder.cc](sift/recorder/sift_recorder.cc)
- [test/api/Makefile](test/api/Makefile)
- [test/dvfs/Makefile](test/dvfs/Makefile)
- [test/dvfs/dvfs.c](test/dvfs/dvfs.c)
- [test/fft-dvfs/Makefile](test/fft-dvfs/Makefile)
- [test/fft-hetero-cfg/Makefile](test/fft-hetero-cfg/Makefile)
- [test/fft-hetero/Makefile](test/fft-hetero/Makefile)
- [test/fft-marker/Makefile](test/fft-marker/Makefile)
- [test/fft/Makefile](test/fft/Makefile)
- [test/fft/fft.c](test/fft/fft.c)
- [test/signal/Makefile](test/signal/Makefile)
- [test/smc/Makefile](test/smc/Makefile)
- [test/true/Makefile](test/true/Makefile)
- [tools/run_sniper.py](tools/run_sniper.py)

</details>



This document provides a technical guide to executing simulations using the Sniper multi-core simulator. It covers the `run-sniper` driver, simulation modes, the `sim_api.h` interface for application annotation, and configuration management.

## Simulation Driver: run-sniper

The primary entry point for running simulations is the `run-sniper` script. This Python script manages the complex environment setup required for the Pin instrumentation framework, selects the appropriate frontend (SIFT recorder, SIFT reader, or Pinball replayer), and handles output redirection.

### Environment Initialization
The script calls `setup_env` to configure critical environment variables:
*   **`LD_LIBRARY_PATH`**: Updated to include the Sniper Python kit, XED libraries, and the appropriate `libstdc++` version determined by `get_cxx_override` [tools/run_sniper.py:116-138]().
*   **`PIN_APP_LD_LIBRARY_PATH`**: Preserves the original library path for the application being simulated to avoid conflicts with the simulator's internal libraries [tools/run_sniper.py:143-148]().
*   **`PYTHONPATH`**: Pointed to `scripts` and `tools` directories to enable Python-based simulation hooks [tools/run_sniper.py:159-161]().

### Command-Line Interface
The script supports a wide range of options to control simulation behavior [run-sniper:11-51]():

| Option | Description |
|--------|-------------|
| `-n <cores>` | Number of simulated cores (default: 1) [run-sniper:61](). |
| `-c <config>` | Configuration file or section/key=value pair [run-sniper:16-18](). |
| `-d <dir>` | Output directory for results (default: `.`) [run-sniper:62](). |
| `--roi` | Enable Region of Interest (ROI) simulation [run-sniper:20](). |
| `--cache-only` | Run in cache-only instrumentation mode [run-sniper:37](). |
| `--fast-forward` | Start in fast-forward mode [run-sniper:38](). |
| `--power` | Enable McPAT power and energy estimation [run-sniper:36](). |
| `--traces=<files>` | Use pre-recorded SIFT instruction traces [run-sniper:46](). |

Sources: [run-sniper:11-105](), [tools/run_sniper.py:116-163]()

## Data Flow and Process Architecture

The simulation workflow bridges the gap between the application execution (Natural Language Space) and the internal simulator components (Code Entity Space).

### Simulation Workflow Diagram
This diagram illustrates how `run-sniper` orchestrates different frontends to feed the simulation engine.

```mermaid
graph TD
    subgraph "Frontend Layer"
        CLI["run-sniper CLI"]
        REC["sift_recorder (Pin Tool)"]
        READ["sift_reader"]
        PB["PinPlay Replayer"]
    end

    subgraph "Communication Layer"
        PIPE["SIFT Pipe / Socket"]
    end

    subgraph "Simulation Core"
        SIM["Simulator::start"]
        THREAD["ThreadManager"]
        CORE["CoreModel (Interval/ROB)"]
    end

    CLI -->|"-- /bin/ls"| REC
    CLI -->|"--traces=..."| READ
    CLI -->|"--pinballs=..."| PB

    REC -->|SIFT Packets| PIPE
    READ -->|SIFT Packets| PIPE
    PB -->|SIFT Packets| PIPE

    PIPE --> SIM
    SIM --> THREAD
    THREAD --> CORE
```
Sources: [run-sniper:535-560](), [sift/recorder/sift_recorder.cc:183-237](), [tools/run_sniper.py:30-52]()

## Application Annotation (sim_api.h)

To precisely control simulation regions, applications should be annotated using the `sim_api.h` interface. This interface uses "Magic Instructions" (assembly-level triggers) to communicate with the simulator.

### Key API Commands
Defined in `include/sim_api.h`, these macros wrap architecture-specific assembly [include/sim_api.h:5-19]():

*   **`SimRoiStart()`**: Signals the simulator to switch from fast-forward/warmup to detailed simulation mode [include/sim_api.h:126]().
*   **`SimRoiEnd()`**: Signals the end of the detailed region [include/sim_api.h:127]().
*   **`SimMarker(id, value)`**: Inserts a generic marker into the simulation log for analysis [include/sim_api.h:137]().
*   **`SimSetThreadName(name)`**: Assigns a string name to the current thread for better visibility in statistics [include/sim_api.h:130]().

### Implementation Detail (x86)
On x86, these calls use the `xchg %bx, %bx` instruction (a NOP on real hardware) with a specific value in the `EAX` register to signal the simulator [include/sim_api.h:85-94]().

```c
// Example usage in an application
#include "sim_api.h"

int main() {
    SimSetThreadName("main_thread");
    // ... Initialization ...
    SimRoiStart(); // [include/sim_api.h:126]()
    // ... Computation ...
    SimRoiEnd();   // [include/sim_api.h:127]()
    return 0;
}
```
Sources: [include/sim_api.h:1-143](), [test/fft/fft.c:149-150]()

## Simulation Modes

### Direct Application Execution
The default mode uses Pin to instrument the application. The `sift_recorder` tool captures instruction flow and memory accesses [sift/recorder/sift_recorder.cc:183-195]().
*   **ROI Mode**: When `--roi` is used, simulation starts in a fast-forward mode and only switches to detailed modeling when `SimRoiStart()` is encountered [run-sniper:65]().

### Trace-driven Simulation (SIFT)
Users can decouple instrumentation from simulation by using `record-trace` to generate `.sift` files [record-trace:13-14]().
*   The `sift_recorder` implements `Fini` to ensure the SIFT pipe is closed correctly [sift/recorder/sift_recorder.cc:45-55]().
*   Trace replay is initiated via `--traces` [run-sniper:46]().

### Heterogeneous Configuration
Sniper supports simulating heterogeneous cores by combining multiple configuration files. The `make_hetero_config` function merges different `.cfg` files (e.g., a "big" and "small" core) into a single simulation environment [run-sniper:153-191]().

```bash
# Example: 4 cores with different models
./run-sniper -n 4 -c gainestown -c tiny,small,big,tiny -- ./fft
```
Sources: [run-sniper:153-191](), [test/fft-hetero-cfg/Makefile:12]()

## Code Entity Mapping

The following diagram maps simulation concepts to specific files and functions within the codebase.

```mermaid
classDiagram
    class RunSniperScript {
        run-sniper
        setup_env()
        make_hetero_config()
    }
    class SiftRecorder {
        sift_recorder.cc
        main()
        Handler()
        Fini()
    }
    class SimAPI {
        sim_api.h
        SimMagic0(cmd)
        SimRoiStart()
    }
    class TraceRecorder {
        record-trace
        usage()
    }

    RunSniperScript --> SiftRecorder : launches via Pin
    SiftRecorder ..> SimAPI : intercepts magic instructions
    TraceRecorder --> SiftRecorder : uses to generate .sift
```

Sources: [run-sniper:1-191](), [sift/recorder/sift_recorder.cc:1-266](), [include/sim_api.h:1-143](), [record-trace:1-62]()

## Troubleshooting and System Requirements
*   **Physical Address Translation**: Using physical addresses (PA) requires `CAP_SYS_ADMIN` capabilities on Linux kernels 4.0+. The script `va2pa_valid()` checks for these permissions [run-sniper:193-201]().
*   **Config Inclusion**: Configuration files support `#include` directives, handled recursively by `add_config_file` [run-sniper:140-151]().

Sources: [run-sniper:140-201]()

---

# Page: System Architecture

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

# Page: Core Simulation

# Core Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/core/core.cc](common/core/core.cc)
- [common/core/core.h](common/core/core.h)
- [common/misc/config.cc](common/misc/config.cc)
- [common/misc/config.h](common/misc/config.h)
- [common/performance_model/branch_predictor.cc](common/performance_model/branch_predictor.cc)
- [common/performance_model/branch_predictor.h](common/performance_model/branch_predictor.h)
- [common/performance_model/branch_predictors/global_predictor.h](common/performance_model/branch_predictors/global_predictor.h)
- [common/performance_model/branch_predictors/nn_branch_predictor.cc](common/performance_model/branch_predictors/nn_branch_predictor.cc)
- [common/performance_model/branch_predictors/nn_branch_predictor.h](common/performance_model/branch_predictors/nn_branch_predictor.h)
- [common/performance_model/branch_predictors/one_bit_branch_predictor.cc](common/performance_model/branch_predictors/one_bit_branch_predictor.cc)
- [common/performance_model/branch_predictors/one_bit_branch_predictor.h](common/performance_model/branch_predictors/one_bit_branch_predictor.h)
- [common/performance_model/branch_predictors/pentium_m_branch_predictor.cc](common/performance_model/branch_predictors/pentium_m_branch_predictor.cc)
- [common/performance_model/branch_predictors/pentium_m_branch_predictor.h](common/performance_model/branch_predictors/pentium_m_branch_predictor.h)
- [common/performance_model/branch_predictors/saturating_predictor.h](common/performance_model/branch_predictors/saturating_predictor.h)
- [common/performance_model/fastforward_performance_model.cc](common/performance_model/fastforward_performance_model.cc)
- [common/performance_model/fastforward_performance_model.h](common/performance_model/fastforward_performance_model.h)
- [common/performance_model/instruction.cc](common/performance_model/instruction.cc)
- [common/performance_model/instruction.h](common/performance_model/instruction.h)
- [common/performance_model/performance_model.cc](common/performance_model/performance_model.cc)
- [common/performance_model/performance_model.h](common/performance_model/performance_model.h)
- [common/performance_model/performance_models/core_model/core_model.cc](common/performance_model/performance_models/core_model/core_model.cc)
- [common/performance_model/performance_models/core_model/core_model_cortex_a53.cc](common/performance_model/performance_models/core_model/core_model_cortex_a53.cc)
- [common/performance_model/performance_models/core_model/core_model_cortex_a72.cc](common/performance_model/performance_models/core_model/core_model_cortex_a72.cc)
- [common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a53.cc](common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a53.cc)
- [common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a72.cc](common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a72.cc)
- [common/performance_model/performance_models/interval_performance_model/interval_timer.cc](common/performance_model/performance_models/interval_performance_model/interval_timer.cc)
- [common/performance_model/performance_models/interval_performance_model/interval_timer.h](common/performance_model/performance_models/interval_performance_model/interval_timer.h)
- [common/performance_model/performance_models/micro_op/dynamic_micro_op.cc](common/performance_model/performance_models/micro_op/dynamic_micro_op.cc)
- [common/performance_model/performance_models/micro_op/dynamic_micro_op.h](common/performance_model/performance_models/micro_op/dynamic_micro_op.h)
- [common/performance_model/performance_models/micro_op/instruction_decoder.cc](common/performance_model/performance_models/micro_op/instruction_decoder.cc)
- [common/performance_model/performance_models/micro_op/instruction_decoder.h](common/performance_model/performance_models/micro_op/instruction_decoder.h)
- [common/performance_model/performance_models/micro_op/micro_op.cc](common/performance_model/performance_models/micro_op/micro_op.cc)
- [common/performance_model/performance_models/micro_op/micro_op.h](common/performance_model/performance_models/micro_op/micro_op.h)
- [common/performance_model/performance_models/micro_op/register_dependencies.cc](common/performance_model/performance_models/micro_op/register_dependencies.cc)
- [common/performance_model/performance_models/micro_op/register_dependencies.h](common/performance_model/performance_models/micro_op/register_dependencies.h)
- [common/performance_model/performance_models/micro_op_performance_model.cc](common/performance_model/performance_models/micro_op_performance_model.cc)
- [common/performance_model/performance_models/micro_op_performance_model.h](common/performance_model/performance_models/micro_op_performance_model.h)
- [common/performance_model/performance_models/rob_performance_model/rob_contention.h](common/performance_model/performance_models/rob_performance_model/rob_contention.h)
- [common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.cc](common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.cc)
- [common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.h](common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.h)
- [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc](common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc)
- [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.h](common/performance_model/performance_models/rob_performance_model/rob_smt_timer.h)
- [common/performance_model/performance_models/rob_performance_model/rob_timer.cc](common/performance_model/performance_models/rob_performance_model/rob_timer.cc)
- [common/performance_model/performance_models/rob_performance_model/rob_timer.h](common/performance_model/performance_models/rob_performance_model/rob_timer.h)
- [common/performance_model/performance_models/rob_performance_model/smt_timer.cc](common/performance_model/performance_models/rob_performance_model/smt_timer.cc)
- [common/performance_model/performance_models/rob_performance_model/smt_timer.h](common/performance_model/performance_models/rob_performance_model/smt_timer.h)
- [common/system/fastforward_performance_manager.cc](common/system/fastforward_performance_manager.cc)
- [common/system/fastforward_performance_manager.h](common/system/fastforward_performance_manager.h)
- [config/cacheonly.cfg](config/cacheonly.cfg)
- [config/rob.cfg](config/rob.cfg)
- [decoder_lib/Makefile](decoder_lib/Makefile)
- [decoder_lib/decoder.cc](decoder_lib/decoder.cc)
- [pin/instruction_modeling.cc](pin/instruction_modeling.cc)
- [pin/lite/memory_modeling.cc](pin/lite/memory_modeling.cc)
- [pin/lite/memory_modeling.h](pin/lite/memory_modeling.h)

</details>



## Purpose and Scope

Core Simulation is the central component of the Sniper multi-core simulator, responsible for modeling the execution behavior of processor cores. It translates instrumented instructions into operations on simulated cores while tracking performance metrics, instruction decoding, and branch prediction.

Sources: [common/core/core.h:32-186](), [common/performance_model/performance_model.h:24-153]()

## Core Architecture and Components

### Core States
Each core in Sniper maintains a state that represents its operational condition.

| State | Description |
|-------|-------------|
| `RUNNING` | Core actively executing instructions |
| `INITIALIZING` | Core in initialization process |
| `STALLED` | Core waiting for a resource or operation |
| `SLEEPING` | Core in low-power sleep state |
| `WAKING_UP` | Core transitioning from sleep to running |
| `IDLE` | Core with no assigned thread |
| `BROKEN` | Core in error state |

Sources: [common/core/core.h:36-46](), [common/core/core.cc:45-60]()

### Core Component Space
The `Core` class serves as the container for all per-core architectural and performance modeling entities.

```mermaid
classDiagram
    class Core {
        -core_id_t m_core_id
        -PerformanceModel* m_performance_model
        -MemoryManagerBase* m_memory_manager
        -BranchPredictor* m_bp
        +countInstructions()
        +accessMemory()
        +accessBranchPredictor()
    }
    
    class PerformanceModel {
        <<abstract>>
        #Core* m_core
        #InstructionQueue m_instruction_queue
        +create()$
        +queueInstruction()
        +iterate()
    }
    
    class BranchPredictor {
        <<abstract>>
        +predict()
        +update()
    }

    class InstructionDecoder {
        +decode()$
    }

    Core "1" *-- "1" PerformanceModel : m_performance_model
    Core "1" *-- "1" MemoryManagerBase : m_memory_manager
    PerformanceModel "1" *-- "1" BranchPredictor : m_bp
    InstructionDecoder ..> MicroOp : produces
```
Sources: [common/core/core.h:137-149](), [common/performance_model/performance_model.h:24-153](), [common/performance_model/performance_models/micro_op/instruction_decoder.h:12-25]()

## Performance Models

Sniper supports multiple performance models, selectable via the `perf_model/core/type` configuration.

### Model Types
1.  **OneIPC (`OneIPCPerformanceModel`)**: A simple model where every instruction takes exactly one cycle.
2.  **Interval (`IntervalPerformanceModel`)**: Uses interval simulation to model superscalar processors by analyzing "intervals" between miss events (branch mispredicts, cache misses).
3.  **ROB (`RobPerformanceModel`)**: A detailed Reorder Buffer model for out-of-order execution. Supports SMT via `RobSmtPerformanceModel`.

Sources: [common/performance_model/performance_model.cc:17-48](), [common/performance_model/performance_models/interval_performance_model/interval_timer.cc:23-41]()

### Instruction Handling and Micro-Ops
Detailed models (ROB/Interval) do not simulate raw x86 instructions directly. Instead, they use an `InstructionDecoder` to break instructions into `MicroOp` sequences.

*   **UOP Types**: `UOP_LOAD`, `UOP_EXECUTE`, `UOP_STORE`. [common/performance_model/performance_models/micro_op/micro_op.h:59-61]()
*   **Decoding**: The `InstructionDecoder::decode` function uses Intel XED to parse instructions and generate a vector of `MicroOp` objects. [common/performance_model/performance_models/micro_op/instruction_decoder.cc:91-166]()
*   **Dynamic Instructions**: A `DynamicInstruction` wraps an `Instruction` with its runtime state (EIP, branch targets). [common/performance_model/instruction.h:18-45]()

```mermaid
flowchart LR
    subgraph "Instruction Translation"
        INS[x86 Instruction] --> Decoder["InstructionDecoder::decode()"]
        Decoder --> UOPS["std::vector&lt;MicroOp*&gt;"]
    end
    
    subgraph "Execution Pipeline"
        UOPS --> DynIns["DynamicInstruction"]
        DynIns --> Queue["PerformanceModel::m_instruction_queue"]
        Queue --> Iterate["PerformanceModel::iterate()"]
    end
```
Sources: [common/performance_model/performance_models/micro_op/instruction_decoder.cc:91-166](), [common/performance_model/performance_model.cc:186-201]()

## Branch Prediction

Branch prediction is modeled via the `BranchPredictor` class. The core queries the predictor for every branch instruction.

*   **Access Logic**: `Core::accessBranchPredictor` calls `predict()` then `update()` on the predictor instance. [common/core/core.cc:193-209]()
*   **Misprediction Handling**: If a misprediction occurs, the performance model is notified via `handleBranchMispredict()`, which typically triggers a pipeline flush and penalty cycles. [common/performance_model/performance_model.cc:132-138]()

Sources: [common/core/core.cc:193-209](), [common/performance_model/performance_model.h:47-48]()

## Fast-Forward and Instrumentation Modes

Sniper uses different modes to balance simulation speed and accuracy.

| Mode | Core Performance Model State | Instruction Handling |
|------|------------------------------|----------------------|
| **Detailed** | `m_fastforward = false` | Instructions queued to performance model. |
| **Fast-Forward** | `m_fastforward = true` | `FastforwardPerformanceModel` simply counts instructions. |

### Fast-Forward Implementation
When in fast-forward mode, the core uses `FastforwardPerformanceModel::countInstructions`. This avoids the overhead of the detailed ROB or Interval models.

```cpp
void PerformanceModel::countInstructions(IntPtr address, UInt32 count)
{
   if (m_fastforward)
   {
      m_fastforward_model->countInstructions(address, count);
   }
}
```
Sources: [common/performance_model/performance_model.cc:116-122](), [common/performance_model/performance_model.h:69-84]()

## Data Flow: From PIN to Performance Model

The instrumentation layer (PIN) feeds the core simulation through `InstructionModeling`.

1.  **Instruction Encountered**: PIN calls `InstructionModeling::handleInstruction`. [pin/instruction_modeling.cc:26-36]()
2.  **Dynamic Instruction Creation**: `PerformanceModel::createDynamicInstruction` allocates a new instruction object. [common/performance_model/performance_model.cc:140-143]()
3.  **Queuing**: Instructions are pushed into the `m_instruction_queue`. [common/performance_model/performance_model.cc:186-201]()
4.  **Iteration**: The simulation clock advances when `PerformanceModel::iterate()` is called (usually at the end of a basic block). [pin/instruction_modeling.cc:52-53]()

```mermaid
sequenceDiagram
    participant P as PIN (InstructionModeling)
    participant C as Core
    participant PM as PerformanceModel
    participant IQ as InstructionQueue

    P->>C: countInstructions(addr, count)
    P->>PM: createDynamicInstruction(ins, eip)
    PM-->>P: DynamicInstruction*
    P->>PM: queueInstruction(dynins)
    PM->>IQ: push(dynins)
    Note over P, IQ: End of Basic Block
    P->>PM: iterate()
    PM->>PM: handleInstruction(dynins)
```
Sources: [pin/instruction_modeling.cc:26-60](), [common/performance_model/performance_model.cc:186-201]()

---

# Page: Memory Subsystem

# Memory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/core/bbv_count.cc](common/core/bbv_count.cc)
- [common/core/bbv_count.h](common/core/bbv_count.h)
- [common/core/memory_subsystem/cache/cache.cc](common/core/memory_subsystem/cache/cache.cc)
- [common/core/memory_subsystem/cache/cache.h](common/core/memory_subsystem/cache/cache.h)
- [common/core/memory_subsystem/cache/cache_base.h](common/core/memory_subsystem/cache/cache_base.h)
- [common/core/memory_subsystem/cache/cache_block_info.cc](common/core/memory_subsystem/cache/cache_block_info.cc)
- [common/core/memory_subsystem/cache/cache_block_info.h](common/core/memory_subsystem/cache/cache_block_info.h)
- [common/core/memory_subsystem/cache/cache_set.cc](common/core/memory_subsystem/cache/cache_set.cc)
- [common/core/memory_subsystem/cache/cache_set.h](common/core/memory_subsystem/cache/cache_set.h)
- [common/core/memory_subsystem/cache/cache_set_lru.cc](common/core/memory_subsystem/cache/cache_set_lru.cc)
- [common/core/memory_subsystem/cache/cache_set_mru.cc](common/core/memory_subsystem/cache/cache_set_mru.cc)
- [common/core/memory_subsystem/cache/cache_set_nmru.cc](common/core/memory_subsystem/cache/cache_set_nmru.cc)
- [common/core/memory_subsystem/cache/cache_set_nru.cc](common/core/memory_subsystem/cache/cache_set_nru.cc)
- [common/core/memory_subsystem/cache/cache_set_plru.cc](common/core/memory_subsystem/cache/cache_set_plru.cc)
- [common/core/memory_subsystem/cache/cache_set_random.cc](common/core/memory_subsystem/cache/cache_set_random.cc)
- [common/core/memory_subsystem/cache/cache_set_round_robin.cc](common/core/memory_subsystem/cache/cache_set_round_robin.cc)
- [common/core/memory_subsystem/cache/cache_set_srrip.cc](common/core/memory_subsystem/cache/cache_set_srrip.cc)
- [common/core/memory_subsystem/cache/cache_set_srrip.h](common/core/memory_subsystem/cache/cache_set_srrip.h)
- [common/core/memory_subsystem/cheetah/cheetah_manager.cc](common/core/memory_subsystem/cheetah/cheetah_manager.cc)
- [common/core/memory_subsystem/cheetah/cheetah_manager.h](common/core/memory_subsystem/cheetah/cheetah_manager.h)
- [common/core/memory_subsystem/cheetah/cheetah_model.cc](common/core/memory_subsystem/cheetah/cheetah_model.cc)
- [common/core/memory_subsystem/cheetah/cheetah_model.h](common/core/memory_subsystem/cheetah/cheetah_model.h)
- [common/core/memory_subsystem/cheetah/saclru.cc](common/core/memory_subsystem/cheetah/saclru.cc)
- [common/core/memory_subsystem/cheetah/saclru.h](common/core/memory_subsystem/cheetah/saclru.h)
- [common/core/memory_subsystem/cheetah/util.cc](common/core/memory_subsystem/cheetah/util.cc)
- [common/core/memory_subsystem/cheetah/util.h](common/core/memory_subsystem/cheetah/util.h)
- [common/core/memory_subsystem/dram/dram_cache.cc](common/core/memory_subsystem/dram/dram_cache.cc)
- [common/core/memory_subsystem/dram/dram_cache.h](common/core/memory_subsystem/dram/dram_cache.h)
- [common/core/memory_subsystem/dram/dram_cntlr_interface.cc](common/core/memory_subsystem/dram/dram_cntlr_interface.cc)
- [common/core/memory_subsystem/dram/dram_cntlr_interface.h](common/core/memory_subsystem/dram/dram_cntlr_interface.h)
- [common/core/memory_subsystem/fast_nehalem/fast_cache.h](common/core/memory_subsystem/fast_nehalem/fast_cache.h)
- [common/core/memory_subsystem/fast_nehalem/memory_manager.cc](common/core/memory_subsystem/fast_nehalem/memory_manager.cc)
- [common/core/memory_subsystem/fast_nehalem/memory_manager.h](common/core/memory_subsystem/fast_nehalem/memory_manager.h)
- [common/core/memory_subsystem/memory_manager_base.cc](common/core/memory_subsystem/memory_manager_base.cc)
- [common/core/memory_subsystem/memory_manager_base.h](common/core/memory_subsystem/memory_manager_base.h)
- [common/core/memory_subsystem/memory_manager_fast.h](common/core/memory_subsystem/memory_manager_fast.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_atd.cc](common/core/memory_subsystem/parametric_dram_directory_msi/cache_atd.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_atd.h](common/core/memory_subsystem/parametric_dram_directory_msi/cache_atd.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.cc](common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.h](common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc](common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h](common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/nuca_cache.cc](common/core/memory_subsystem/parametric_dram_directory_msi/nuca_cache.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/nuca_cache.h](common/core/memory_subsystem/parametric_dram_directory_msi/nuca_cache.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.cc](common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.h](common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.cc](common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.h](common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/tlb.cc](common/core/memory_subsystem/parametric_dram_directory_msi/tlb.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/tlb.h](common/core/memory_subsystem/parametric_dram_directory_msi/tlb.h)
- [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_cntlr.cc](common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_cntlr.cc)
- [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_cntlr.h](common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_cntlr.h)
- [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc](common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc)
- [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.h](common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.h)
- [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/shmem_msg.cc](common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/shmem_msg.cc)
- [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/shmem_msg.h](common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/shmem_msg.h)
- [common/misc/rng.h](common/misc/rng.h)
- [common/network/network.cc](common/network/network.cc)
- [common/network/network_model.cc](common/network/network_model.cc)
- [common/network/network_model.h](common/network/network_model.h)
- [common/network/network_model_bus.cc](common/network/network_model_bus.cc)
- [common/network/network_model_emesh_hop_by_hop.cc](common/network/network_model_emesh_hop_by_hop.cc)
- [common/network/network_model_emesh_hop_counter.cc](common/network/network_model_emesh_hop_counter.cc)
- [common/network/network_model_emesh_hop_counter.h](common/network/network_model_emesh_hop_counter.h)
- [common/network/network_model_magic.cc](common/network/network_model_magic.cc)
- [common/network/network_model_magic.h](common/network/network_model_magic.h)
- [common/performance_model/queue_model.cc](common/performance_model/queue_model.cc)
- [common/performance_model/queue_model.h](common/performance_model/queue_model.h)
- [common/performance_model/queue_model_history_list.cc](common/performance_model/queue_model_history_list.cc)
- [common/performance_model/queue_model_windowed_mg1.cc](common/performance_model/queue_model_windowed_mg1.cc)
- [common/performance_model/queue_model_windowed_mg1.h](common/performance_model/queue_model_windowed_mg1.h)
- [config/atd.cfg](config/atd.cfg)
- [config/base.cfg](config/base.cfg)
- [config/dram-cache.cfg](config/dram-cache.cfg)
- [config/nuca-cache.cfg](config/nuca-cache.cfg)
- [config/prefetcher.cfg](config/prefetcher.cfg)

</details>



The Memory Subsystem in Sniper implements a flexible memory hierarchy to model multi-level caches, coherence protocols, and memory access patterns in multi-core processors. It provides a parametric implementation of directory-based coherence protocols with configurable components for realistic memory behavior simulation.

## Memory Hierarchy Overview

The Sniper memory hierarchy follows a typical multi-level cache structure with several components working together to provide data to cores.

```mermaid
graph TD
    Core["Core"] --> L1I["L1_ICACHE"]
    Core --> L1D["L1_DCACHE"]
    L1I --> L2["L2_CACHE"]
    L1D --> L2
    L2 --> LLC["LAST_LEVEL_CACHE"]
    LLC --> DIR["DramDirectoryCntlr"]
    DIR --> NUCA["NucaCache"]
    DIR --> DRAM["DramCntlr"]
    
    subgraph "Cache Management"
        CacheCntlr["CacheCntlr"] --> L1I
        CacheCntlr --> L1D
        CacheCntlr --> L2
        CacheCntlr --> LLC
    end
    
    subgraph "Memory Management"
        DirCntlr["PrL1PrL2DramDirectoryMSI::DramDirectoryCntlr"] --> DIR
        DRAMCntlr["PrL1PrL2DramDirectoryMSI::DramCntlr"] --> DRAM
    end
```

Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:86-103](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:201-215](), [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h:29-41]()

## Key Components

### 1. Memory Manager

The `MemoryManager` class (within the `ParametricDramDirectoryMSI` namespace) serves as the central coordinator of the memory subsystem. It:
- Creates and manages cache controllers (`m_cache_cntlrs`) at each level [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h:32]().
- Initializes the DRAM directory (`m_dram_directory_cntlr`) and controllers (`m_dram_cntlr`) [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h:35-36]().
- Routes memory requests between different components via `coreInitiateMemoryAccess` [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:417-441]().
- Manages TLB lookups for instructions and data [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:72-82]().

```mermaid
classDiagram
    class MemoryManager {
        -CacheCntlr* m_cache_cntlrs[]
        -NucaCache* m_nuca_cache
        -DramCache* m_dram_cache
        -DramDirectoryCntlr* m_dram_directory_cntlr
        -DramCntlr* m_dram_cntlr
        -TLB* m_itlb
        -TLB* m_dtlb
        +coreInitiateMemoryAccess()
        +handleMsgFromNetwork()
        +sendMsg()
    }
```

Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h:29-116](), [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:33-83]()

### 2. Cache Controller

The `CacheCntlr` class manages individual cache levels. Each controller handles:
- Memory requests from cores or previous cache levels.
- Cache block management through a `CacheMasterCntlr` which owns the actual `Cache` object [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:152]().
- Coherence protocol implementation, specifically for MSI/MESI/MESIF variants [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:37-51]().

```mermaid
classDiagram
    class CacheCntlr {
        -CacheMasterCntlr* m_master
        -CacheCntlr* m_next_cache_cntlr
        +processMemOpFromCore()
        +handleMsgFromDramDirectory()
    }
    
    class CacheMasterCntlr {
        -Cache* m_cache
        -Prefetcher* m_prefetcher
        -Mshr mshr
        -std::vector~SetLock~ m_setlocks
    }
    
    CacheCntlr --> CacheMasterCntlr: "owns"
    CacheMasterCntlr --> Cache: "manages"
```

Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:149-215](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:165-181]()

### 3. DRAM Directory Controller

The `DramDirectoryCntlr` manages the directory-based coherence protocol. It:
- Tracks line states using a `DramDirectoryCache` [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:55-64]().
- Processes exclusive (`EX_REQ`), shared (`SH_REQ`), and upgrade (`UPGRADE_REQ`) requests from L2 caches [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:119-196]().
- Coordinates data access between caches and DRAM via `handleMsgFromDRAM` [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:201-211]().

Sources: [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.h:18-91](), [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:103-110]()

### 4. Cache Modeling and Replacement

The `Cache` class utilizes `CacheSet` objects to implement associativity. Replacement policies are modular:
- **LRU/LRU_QBS**: Least Recently Used, with optional Query-Based Selection (QBS) [common/core/memory_subsystem/cache/cache_set.cc:147-148]().
- **SRRIP**: Static Re-reference Interval Prediction [common/core/memory_subsystem/cache/cache_set_srrip.cc:8-23]().
- **Others**: NRU, MRU, NMRU, PLRU, and Random [common/core/memory_subsystem/cache/cache_set.cc:150-168]().

Sources: [common/core/memory_subsystem/cache/cache_set.cc:135-176](), [common/core/memory_subsystem/cache/cache_set_srrip.cc:30-80]()

## Cache Coherence Protocol

Sniper implements a parametric directory-based coherence protocol that can be configured as MSI, MESI, or MESIF [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:77-89]().

### Cache and Directory States

| State | Description | String Representation |
|-------|-------------|-----------------------|
| `INVALID` | Block not present or invalid | 'I' |
| `SHARED` | Block present in one or more caches, clean | 'S' |
| `EXCLUSIVE` | Block present in exactly one cache, clean | 'E' |
| `MODIFIED` | Block present in exactly one cache, dirty | 'M' |
| `OWNED` | Block is dirty and shared (MESIF/MOESI) | 'O' |

Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:37-51](), [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:22-32]()

## Memory Access Flow

When a core initiates a memory access through `MemoryManager::coreInitiateMemoryAccess`:
1. **TLB Check**: The request first accesses `m_itlb` or `m_dtlb` [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:430-435]().
2. **Cache Hierarchy**: It checks L1, then L2, up to the Last Level Cache (LLC) [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:86-103]().
3. **Directory/DRAM**: On an LLC miss, a `ShmemMsg` is sent to the `DramDirectoryCntlr`, which may fetch data from DRAM or forward the request to another core's cache [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:103-110]().

Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:417-441](), [common/core/memory_subsystem/pr_l1_pr_l2_dram_directory_msi/dram_directory_cntlr.cc:119-156]()

## Advanced Modeling

### 1. DRAM Cache
Sniper can model a high-bandwidth DRAM cache (e.g., HBM) located between the LLC and main memory. The `DramCache` class implements this, supporting its own prefetcher and queue models [common/core/memory_subsystem/dram/dram_cache.cc:12-66]().

### 2. Queue Modeling
Contention at memory controllers and caches is modeled using `QueueModel`. The `QueueModelWindowedMG1` provides an M/G/1 queue approximation to calculate wait times based on arrival rates and service time distributions [common/performance_model/queue_model_windowed_mg1.cc:25-58]().

### 3. TLB Modeling
The `TLB` class models the translation lookaside buffer. It supports multi-level TLBs (e.g., `m_stlb` as a second-level TLB for `m_itlb` and `m_dtlb`) and configurable miss penalties [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:72-82]().

Sources: [common/core/memory_subsystem/dram/dram_cache.cc:102-153](), [common/performance_model/queue_model_windowed_mg1.cc:7-19](), [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.h:39-41]()

## Configuration Options

Key memory parameters in `base.cfg`:

| Section | Parameter | Description |
|---------|-----------|-------------|
| `[perf_model/l1_dcache]` | `outstanding_misses` | Number of MSHR entries [config/base.cfg:155]() |
| `[caching_protocol]` | `variant` | Coherence protocol (msi, mesi, mesif) [config/base.cfg:213]() |
| `[perf_model/dram_directory]` | `directory_type` | full_map, limited_no_broadcast, etc. [config/base.cfg:219]() |
| `[perf_model/dram]` | `latency` | DRAM access latency in ns [config/base.cfg:233]() |
| `[perf_model/tlb]` | `penalty` | Page walk penalty in cycles [config/base.cfg:106]() |

Sources: [config/base.cfg:123-185](), [config/base.cfg:211-240]()

---

# Page: Thread Management and Scheduling

# Thread Management and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/core/syscall_model.cc](common/core/syscall_model.cc)
- [common/core/syscall_model.h](common/core/syscall_model.h)
- [common/core/thread.cc](common/core/thread.cc)
- [common/core/thread.h](common/core/thread.h)
- [common/scheduler/scheduler.cc](common/scheduler/scheduler.cc)
- [common/scheduler/scheduler.h](common/scheduler/scheduler.h)
- [common/scheduler/scheduler_big_small.cc](common/scheduler/scheduler_big_small.cc)
- [common/scheduler/scheduler_big_small.h](common/scheduler/scheduler_big_small.h)
- [common/scheduler/scheduler_dynamic.cc](common/scheduler/scheduler_dynamic.cc)
- [common/scheduler/scheduler_dynamic.h](common/scheduler/scheduler_dynamic.h)
- [common/scheduler/scheduler_pinned.cc](common/scheduler/scheduler_pinned.cc)
- [common/scheduler/scheduler_pinned.h](common/scheduler/scheduler_pinned.h)
- [common/scheduler/scheduler_pinned_base.cc](common/scheduler/scheduler_pinned_base.cc)
- [common/scheduler/scheduler_pinned_base.h](common/scheduler/scheduler_pinned_base.h)
- [common/scheduler/scheduler_roaming.cc](common/scheduler/scheduler_roaming.cc)
- [common/scheduler/scheduler_roaming.h](common/scheduler/scheduler_roaming.h)
- [common/scheduler/scheduler_sequential.cc](common/scheduler/scheduler_sequential.cc)
- [common/scheduler/scheduler_sequential.h](common/scheduler/scheduler_sequential.h)
- [common/scheduler/scheduler_static.cc](common/scheduler/scheduler_static.cc)
- [common/scheduler/scheduler_static.h](common/scheduler/scheduler_static.h)
- [common/scripting/py_hooks.cc](common/scripting/py_hooks.cc)
- [common/system/barrier_sync_server.cc](common/system/barrier_sync_server.cc)
- [common/system/barrier_sync_server.h](common/system/barrier_sync_server.h)
- [common/system/clock_skew_minimization_object.h](common/system/clock_skew_minimization_object.h)
- [common/system/hooks_manager.cc](common/system/hooks_manager.cc)
- [common/system/hooks_manager.h](common/system/hooks_manager.h)
- [common/system/magic_client.cc](common/system/magic_client.cc)
- [common/system/magic_server.cc](common/system/magic_server.cc)
- [common/system/sync_server.cc](common/system/sync_server.cc)
- [common/system/syscall_server.cc](common/system/syscall_server.cc)
- [common/system/syscall_server.h](common/system/syscall_server.h)
- [common/system/thread_manager.cc](common/system/thread_manager.cc)
- [common/system/thread_manager.h](common/system/thread_manager.h)
- [test/demo-scheduling/Makefile](test/demo-scheduling/Makefile)
- [test/demo-scheduling/big.cfg](test/demo-scheduling/big.cfg)
- [test/demo-scheduling/demo.py](test/demo-scheduling/demo.py)
- [test/demo-scheduling/small.cfg](test/demo-scheduling/small.cfg)

</details>



This page explains how Sniper manages thread lifecycles and schedules threads across cores in a simulated multi-core system. It covers the core components that handle thread creation, execution control, scheduling policies, synchronization mechanisms, and system call modeling.

## Thread Management Architecture

The thread management system in Sniper is primarily implemented through the `ThreadManager` class, which maintains the lifecycle of all threads in the simulation.

```mermaid
classDiagram
    ThreadManager --> Thread
    ThreadManager --> Scheduler
    ThreadManager --> TLS
    Thread --> Core
    Scheduler --> Core
    
    class ThreadManager {
        -m_threads: vector<Thread*>
        -m_thread_state: vector<ThreadState>
        -m_thread_tls: TLS*
        -m_scheduler: Scheduler*
        +createThread() [common/system/thread_manager.cc:68]
        +spawnThread() [common/system/thread_manager.cc:190]
        +stallThread() [common/system/thread_manager.cc:339]
        +resumeThread() [common/system/thread_manager.cc:368]
        +moveThread() [common/system/thread_manager.cc:241]
        +onThreadStart() [common/system/thread_manager.cc:99]
        +onThreadExit() [common/system/thread_manager.cc:148]
        +joinThread() [common/system/thread_manager.cc:291]
    }
    
    class Thread {
        -m_thread_id: thread_id_t
        -m_app_id: app_id_t
        -m_core: Core*
        +getCore() [common/core/thread.h]
        +setCore() [common/core/thread.h]
        +wait() [common/core/thread.cc]
        +signal() [common/core/thread.cc]
    }
    
    class Scheduler {
        +threadCreate() [common/scheduler/scheduler.h]
        +threadYield() [common/scheduler/scheduler.h]
        +threadSetAffinity() [common/scheduler/scheduler.h]
        +threadGetAffinity() [common/scheduler/scheduler.h]
    }
    
    class Core {
        -m_thread: Thread*
        -m_state: State
        +setState() [common/core/core.h]
        +getState() [common/core/core.h]
        +getPerformanceModel() [common/core/core.h]
    }
```

Sources: [common/system/thread_manager.h:17-106](), [common/system/thread_manager.cc:27-31](), [common/core/thread.h:11-50](), [common/scheduler/scheduler.h:11-45]()

### Thread States

Threads in Sniper transition through various states during their lifecycle. The thread state is maintained in the `ThreadState` structure within `ThreadManager` [common/system/thread_manager.h:85-92]().

```mermaid
stateDiagram-v2
    IDLE --> INITIALIZING: createThread_unlocked [74]
    INITIALIZING --> RUNNING: onThreadStart [110]
    RUNNING --> STALLED: stallThread_async [342]
    STALLED --> RUNNING: resumeThread_async [371]
    RUNNING --> IDLE: onThreadExit [161]
    STALLED --> IDLE: onThreadExit [161]
```

### Thread Stall Types

When a thread is stalled, the reason is recorded using the `stall_type_t` enum [common/system/thread_manager.h:22-34]().

| Stall Type | Description |
|------------|-------------|
| `STALL_UNSCHEDULED` | Thread is not scheduled on any core |
| `STALL_BROKEN` | Thread is on a core that suffered hardware failure |
| `STALL_JOIN` | Thread is calling `pthread_join` |
| `STALL_MUTEX` | Thread is calling `pthread_mutex_lock` |
| `STALL_COND` | Thread is calling `pthread_cond_wait` |
| `STALL_BARRIER` | Thread is calling `pthread_barrier_wait` |
| `STALL_FUTEX` | Thread is calling `syscall(SYS_futex, FUTEX_WAIT)` |
| `STALL_PAUSE` | Thread is in `pause` system call |
| `STALL_SLEEP` | Thread is in `sleep` system call |
| `STALL_SYSCALL` | Thread is in another blocking system call |

Sources: [common/system/thread_manager.h:22-34](), [common/system/thread_manager.cc:21-25]()

## Scheduler Framework

Sniper implements multiple scheduling strategies through a pluggable scheduler framework. The base `Scheduler` class defines the interface, and concrete implementations provide specific behaviors.

### Available Scheduler Implementations

1.  **Pinned Scheduler (`SchedulerPinned`)**: Assigns threads to cores in a round-robin fashion and pins them. Supports time-sharing via a configurable quantum [common/scheduler/scheduler_pinned.cc:4-15]().
2.  **Dynamic Scheduler (`SchedulerDynamic`)**: Base class for schedulers that allow dynamic thread movement [common/scheduler/scheduler_dynamic.cc:5-10]().
3.  **Big-Small Scheduler (`SchedulerBigSmall`)**: Designed for heterogeneous architectures with "big" (performance) and "small" (efficiency) cores [common/scheduler/scheduler_big_small.cc:11-20]().
4.  **Static Scheduler (`SchedulerStatic`)**: Fixed mapping of threads to cores based on a core mask [common/scheduler/scheduler_static.cc:11-18]().
5.  **Sequential Scheduler (`SchedulerSequential`)**: Executes threads sequentially, often used for trace replay [common/scheduler/scheduler_sequential.cc:11-25]().

### Pinned Scheduling Implementation
The `SchedulerPinned` implementation uses a `core_mask` to determine available application cores and an `interleaving` factor for distribution [common/scheduler/scheduler_pinned.cc:5-15](). It inherits from `SchedulerPinnedBase`, which manages the `m_quantum` for time-sharing [common/scheduler/scheduler_pinned_base.cc:14-21]().

```mermaid
graph TD
    subgraph "SchedulerPinned Logic"
    A["threadCreate(tid)"] --> B{"Has Affinity?"}
    B -- "No" --> C["threadSetInitialAffinity"]
    C --> D["getFreeCore(m_next_core)"]
    D --> E["getNextCore"]
    E --> F["Check m_core_mask"]
    F -- "Valid" --> G["Assign Core"]
    end
```

Sources: [common/scheduler/scheduler_pinned.cc:17-55](), [common/scheduler/scheduler_pinned_base.cc:35-63]()

## Synchronization and Syscall Modeling

Sniper models thread synchronization by intercepting system calls and using internal servers to manage blocking behavior.

### Futex and Sleep Handling
The `SyscallMdl` intercepts `SYS_futex` and `SYS_nanosleep` [common/core/syscall_model.cc:88-153](). These calls are delegated to the `SyscallServer`.

- **Futex**: `SyscallServer::handleFutexCall` manages `FUTEX_WAIT` and `FUTEX_WAKE` [common/system/syscall_server.cc:35-106](). It uses `SimFutex` objects to track waiting threads at specific virtual addresses [common/system/syscall_server.cc:123-150]().
- **Sleep**: `SyscallServer::handleSleepCall` adds a thread to the `m_sleeping` list and stalls it until the wake time [common/system/syscall_server.cc:27-33]().

### Barrier Synchronization
Sniper uses a `BarrierSyncServer` for clock skew minimization, ensuring cores stay synchronized within a specific `m_barrier_interval` (quantum) [common/system/barrier_sync_server.cc:18-43]().

- **Synchronize**: Cores call `synchronize()` when they reach a synchronization point [common/system/barrier_sync_server.cc:65-113]().
- **Release**: When all running cores have reached the barrier (`isBarrierReached`), `barrierRelease()` is triggered to wake the waiting cores [common/system/barrier_sync_server.cc:104-110]().

Sources: [common/system/barrier_sync_server.cc:18-113](), [common/system/barrier_sync_server.h:13-65]()

## Magic Instructions and API
Applications can interact with the thread manager via "Magic" instructions (using the `sim_api.h` interface).

- **ROI Control**: `SIM_CMD_ROI_START` and `SIM_CMD_ROI_END` toggle performance modeling [common/system/magic_server.cc:43-62]().
- **Thread Naming**: `SIM_CMD_SET_THREAD_NAME` allows naming threads for better identification in stats [common/system/magic_server.cc:76-86]().
- **Scheduling Hooks**: The Python integration allows users to write custom schedulers by hooking into `HOOK_THREAD_CREATE`, `HOOK_THREAD_STALL`, etc. [common/scripting/py_hooks.cc:96-153]().

Sources: [common/system/magic_server.cc:23-195](), [common/scripting/py_hooks.cc:11-179]()

## Configuration Reference

| Parameter | Default | Description |
|-----------|---------|-------------|
| `scheduler/type` | `pinned` | The scheduler implementation to use. |
| `scheduler/pinned/quantum` | `1000000` (ns) | Time slice for time-sharing on a core. |
| `scheduler/pinned/core_mask` | `all` | Bitmask of cores available to the scheduler. |
| `clock_skew_minimization/barrier/quantum` | `100` | Global synchronization interval for all cores. |

Sources: [common/scheduler/scheduler_pinned.cc:5-15](), [common/system/barrier_sync_server.cc:28-38](), [test/demo-scheduling/Makefile:12-18]()

---

# Page: Statistics Collection

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/core/memory_subsystem/mem_component.cc](common/core/memory_subsystem/mem_component.cc)
- [common/core/memory_subsystem/mem_component.h](common/core/memory_subsystem/mem_component.h)
- [common/misc/bottlegraph.cc](common/misc/bottlegraph.cc)
- [common/misc/bottlegraph.h](common/misc/bottlegraph.h)
- [common/misc/circular_log.cc](common/misc/circular_log.cc)
- [common/misc/circular_log.h](common/misc/circular_log.h)
- [common/misc/circular_queue.h](common/misc/circular_queue.h)
- [common/misc/log.cc](common/misc/log.cc)
- [common/misc/log.h](common/misc/log.h)
- [common/misc/logmem.cc](common/misc/logmem.cc)
- [common/misc/stats.cc](common/misc/stats.cc)
- [common/misc/stats.h](common/misc/stats.h)
- [common/performance_model/hit_where.cc](common/performance_model/hit_where.cc)
- [common/performance_model/hit_where.h](common/performance_model/hit_where.h)
- [common/scripting/py_stats.cc](common/scripting/py_stats.cc)
- [common/system/cache_efficiency_tracker.h](common/system/cache_efficiency_tracker.h)
- [common/system/memory_tracker.cc](common/system/memory_tracker.cc)
- [common/system/memory_tracker.h](common/system/memory_tracker.h)
- [common/system/routine_tracer_ondemand.cc](common/system/routine_tracer_ondemand.cc)
- [common/system/routine_tracer_ondemand.h](common/system/routine_tracer_ondemand.h)
- [common/system/thread_stats_manager.cc](common/system/thread_stats_manager.cc)
- [common/system/thread_stats_manager.h](common/system/thread_stats_manager.h)
- [scripts/bottlegraph.py](scripts/bottlegraph.py)
- [scripts/markers.py](scripts/markers.py)
- [scripts/roi-iter.py](scripts/roi-iter.py)
- [tools/checkdependencies.py](tools/checkdependencies.py)
- [tools/gen_memory_profile.py](tools/gen_memory_profile.py)
- [tools/gen_profile.py](tools/gen_profile.py)

</details>



The Sniper simulator provides a comprehensive statistics collection and management system that enables users to track, analyze, and visualize a wide range of performance metrics during simulation. This page explains Sniper's statistics infrastructure, including the stats registry, thread stats manager, memory tracker, and cache efficiency tracker.

## 1. Statistics Infrastructure Overview

The statistics collection system in Sniper revolves around several key components that work together to record, store, and provide access to simulation metrics.

### Code Entity Mapping: Statistics Infrastructure
```mermaid
graph TD
    subgraph "Natural Language Space"
        STAT_REG["Stats Registry"]
        TH_MGR["Thread Stats Manager"]
        MEM_TRK["Memory Tracker"]
        CE_TRK["Cache Efficiency Tracker"]
    end

    subgraph "Code Entity Space"
        SM["StatsManager [common/misc/stats.h]"]
        TSM["ThreadStatsManager [common/system/thread_stats_manager.h]"]
        MT["MemoryTracker [common/system/memory_tracker.h]"]
        CET["CacheEfficiencyTracker [common/system/cache_efficiency_tracker.h]"]
        DB[("SQLite DB (sim.stats.sqlite3)")]
    end

    STAT_REG --> SM
    TH_MGR --> TSM
    MEM_TRK --> MT
    CE_TRK --> CET
    
    SM -->|"sqlite3_step()"| DB
    TSM -->|"registerMetric()"| SM
    MT -->|"setCacheEfficiencyCallbacks()"| CET
```
Sources: [common/misc/stats.h:58-102](), [common/system/thread_stats_manager.h:11-124](), [common/system/memory_tracker.h:16-100]()

The key components are:
1.  **StatsManager**: Central registry and manager for all statistics. It handles the interface to the SQLite database [common/misc/stats.cc:43-51]().
2.  **ThreadStatsManager**: Specializes in thread-specific statistics, such as instruction counts and waiting costs [common/system/thread_stats_manager.cc:10-29]().
3.  **MemoryTracker**: Tracks memory allocations (malloc/free) and attributes cache accesses to specific allocation sites [common/system/memory_tracker.cc:8-11]().
4.  **CacheEfficiencyTracker**: Provides a callback interface for tracking cache hits, misses, and evictions per memory owner [common/system/cache_efficiency_tracker.h:1-20]().

## 2. Statistics Storage and Organization

### 2.1 Database Schema
Sniper stores all statistics in an SQLite database (`sim.stats.sqlite3`). The schema is initialized in `StatsManager::init()` [common/misc/stats.cc:70-102]().

| Table | Purpose | Implementation Citation |
| :--- | :--- | :--- |
| `names` | Maps `nameid` to `objectname` and `metricname` | [common/misc/stats.cc:22]() |
| `prefixes` | Maps `prefixid` to snapshot names (e.g., "roi-begin") | [common/misc/stats.cc:23]() |
| `values` | Stores the actual metric values per core and prefix | [common/misc/stats.cc:24]() |
| `topology` | Records component hierarchy and core IDs | [common/misc/stats.cc:28]() |
| `event` | Stores markers and thread events with timestamps | [common/misc/stats.cc:29]() |

### 2.2 Statistics Snapshots
Statistics are recorded as snapshots using `StatsManager::recordStats(String prefix)` [common/misc/stats.cc:129-169](). This function:
1.  Calls `HOOK_PRE_STAT_WRITE` to allow lazy statistics (like thread stats) to update [common/misc/stats.cc:134]().
2.  Iterates through all registered `StatsObjectList` [common/misc/stats.cc:148]().
3.  Writes non-default values to the `values` table [common/misc/stats.cc:154-162]().

## 3. Thread Statistics Management

The `ThreadStatsManager` tracks metrics on a per-thread basis, even as threads migrate between cores. It uses `ThreadStats` objects to maintain running totals [common/system/thread_stats_manager.h:25-44]().

### 3.1 Key Thread Metrics
The manager registers three fixed metrics by default [common/system/thread_stats_manager.cc:26-28]():
*   `INSTRUCTIONS`: Total instructions executed by the thread.
*   `ELAPSED_NONIDLE_TIME`: Total time the thread spent executing on a core.
*   `WAITING_COST`: A calculated metric representing the time a thread spent waiting for a core, normalized by system over-subscription [common/system/thread_stats_manager.cc:74-109]().

### 3.2 Dynamic Thread Stats
Users can register custom thread statistics using `registerThreadStatMetric` [common/system/thread_stats_manager.cc:38-48](). This is often used by the Python interface to expose new metrics [common/scripting/py_stats.cc:154]().

Sources: [common/system/thread_stats_manager.cc:10-125](), [common/system/thread_stats_manager.h:11-124]()

## 4. Memory and Cache Efficiency Tracking

The `MemoryTracker` provides deep visibility into memory behavior by associating cache events with allocation sites.

### 4.1 Implementation and Data Flow
```mermaid
sequenceDiagram
    participant APP as "Application/Pintool"
    participant MT as "MemoryTracker"
    participant RT as "RoutineTracer"
    participant CE as "CacheEfficiencyTracker"

    APP->>MT: logMalloc(addr, size)
    MT->>RT: getCallsiteStack()
    RT-->>MT: CallStack
    MT->>MT: Store AllocationSite [common/system/memory_tracker.cc:109]

    CE->>MT: ce_get_owner(addr)
    MT-->>CE: AllocationSite pointer

    CE->>MT: ce_notify_access(owner, hit_where)
    MT->>MT: Increment hit_where_load/store [common/system/memory_tracker.cc:154-161]
```
Sources: [common/system/memory_tracker.cc:66-118](), [common/system/memory_tracker.cc:127-162]()

### 4.2 Cache Efficiency Tracker
The `CacheEfficiencyTracker` is a component-agnostic interface. The `MemoryTracker` registers itself as the provider of efficiency callbacks [common/system/memory_tracker.cc:10]():
*   `ce_get_owner`: Identifies which allocation site owns a memory address [common/system/memory_tracker.cc:127]().
*   `ce_notify_access`: Logs hits/misses to specific levels (L1, L2, Remote, etc.) [common/system/memory_tracker.cc:147]().
*   `ce_notify_evict`: Tracks which allocation sites are evicting each other [common/system/memory_tracker.cc:165]().

## 5. Accessing and Interpreting Results

### 5.1 Python API (`sim_stats`)
Sniper exposes its statistics infrastructure to Python scripts via the `sim_stats` module [common/scripting/py_stats.cc:207-217]():
*   `sim_stats.get(obj, idx, metric)`: Retrieves a specific value [common/scripting/py_stats.cc:14]().
*   `sim_stats.write(prefix)`: Triggers a statistics snapshot [common/scripting/py_stats.cc:89]().
*   `sim_stats.register(obj, idx, metric, func)`: Registers a Python callback as a simulator statistic [common/scripting/py_stats.cc:126]().

### 5.2 Analysis Tools
Several tools are provided to interpret the raw SQLite data:
*   **`gen_profile.py`**: Processes `sim.rtntracefull` to generate function-level profiles including instruction counts and L2 MPKI [tools/gen_profile.py:115-170]().
*   **`gen_memory_profile.py`**: Processes `sim.memorytracker` to attribute cache hits/misses to source code allocation sites [tools/gen_memory_profile.py:70-144]().

Sources: [common/scripting/py_stats.cc:1-240](), [tools/gen_profile.py:1-170](), [tools/gen_memory_profile.py:1-168]()

---

# Page: Instrumentation and Tracing

# Instrumentation and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pin/lite/routine_replace.cc](pin/lite/routine_replace.cc)
- [pin/lite/routine_replace.h](pin/lite/routine_replace.h)
- [pin/local_storage.h](pin/local_storage.h)
- [pin/pin_sim.cc](pin/pin_sim.cc)
- [sift/recorder/emulation.cc](sift/recorder/emulation.cc)
- [sift/recorder/globals.cc](sift/recorder/globals.cc)
- [sift/recorder/globals.h](sift/recorder/globals.h)
- [sift/recorder/recorder_base.cc](sift/recorder/recorder_base.cc)
- [sift/recorder/recorder_control.cc](sift/recorder/recorder_control.cc)
- [sift/recorder/recorder_control.h](sift/recorder/recorder_control.h)
- [sift/recorder/syscall_modeling.cc](sift/recorder/syscall_modeling.cc)
- [sift/recorder/threads.cc](sift/recorder/threads.cc)
- [sift/recorder/threads.h](sift/recorder/threads.h)
- [sift/sift_format.h](sift/sift_format.h)
- [sift/sift_reader.cc](sift/sift_reader.cc)
- [sift/sift_reader.h](sift/sift_reader.h)
- [sift/sift_writer.cc](sift/sift_writer.cc)
- [sift/sift_writer.h](sift/sift_writer.h)

</details>



This page documents Sniper's instrumentation and tracing infrastructure, which enables the simulator to collect detailed information about program execution. Instrumentation is the process of adding monitoring code to an application, while tracing refers to recording and analyzing the execution behavior.

## Overview

Sniper uses a combination of dynamic binary instrumentation through PIN and a custom trace format called SIFT (Sniper Instruction Flow Trace) to efficiently capture application behavior. The instrumentation system is responsible for:

1. Collecting instruction-level execution information.
2. Tracking routine (function) entry and exit points.
3. Monitoring memory accesses and system calls.
4. Supporting different instrumentation modes for various simulation requirements.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        App["Target Application"]
        Format["SIFT Trace Format"]
        Analysis["Performance Analysis"]
    end

    subgraph "Code Entity Space"
        PIN["pin_sim.cc / pin.H"]
        Writer["Sift::Writer (sift_writer.cc)"]
        Reader["Sift::Reader (sift_reader.cc)"]
        RT["RoutineTracer (routine_tracer.cc)"]
        Emu["emulation.cc"]
    end

    App --> PIN
    PIN --> Writer
    PIN --> Emu
    Writer -.->|".sift file"| Reader
    Reader --> RT
    RT --> Analysis
    Format --- Writer
    Format --- Reader
```

Sources: [sift/sift_writer.cc:42-59](), [sift/sift_reader.cc:19-51](), [pin/pin_sim.cc:1-18]()

## SIFT Format

The SIFT (Sniper Instruction Flow Trace) format is a compact binary format designed for efficiently capturing and transmitting instruction execution details. It supports features like zlib compression [sift/sift_format.h:41](), 32/64-bit architectures [sift/sift_format.h:42](), and physical address mapping [sift/sift_format.h:44]().

### Format Structure

The SIFT format includes:
- A header (`Sift::Header`) containing a magic number (`0x54464953`) and options [sift/sift_format.h:24-37]().
- Records for different types of events (instructions, syscalls, etc.) encapsulated in the `Sift::Record` union [sift/sift_format.h:47-89]().

```mermaid
classDiagram
    class Header {
        uint32_t magic
        uint32_t size
        uint64_t options
    }
    
    class Record {
        <<union>>
        Instruction instruction
        InstructionExt instructionExt
        Other other
    }
    
    class Instruction {
        uint8_t size:4
        uint8_t num_addresses:2
        uint8_t is_branch:1
        uint8_t taken:1
        uint64_t addresses[]
    }
    
    class Other {
        uint8_t zero
        uint8_t type
        uint32_t size
        uint8_t data[]
    }
    
    Record <|-- Instruction
    Record <|-- Other
```

Sources: [sift/sift_format.h:24-89]()

### Record Types

The SIFT format defines various record types through the `RecOtherType` enum [sift/sift_format.h:91-120]():

| Record Type | Purpose |
|------------|---------|
| `RecOtherIcache` | Instruction cache page contents [sift/sift_format.h:92]() |
| `RecOtherSyscallRequest` | Request to simulate a system call [sift/sift_format.h:94]() |
| `RecOtherNewThread` | Notification of thread creation [sift/sift_format.h:96]() |
| `RecOtherMagicInstruction` | Handling of `sim_api.h` markers [sift/sift_format.h:107]() |
| `RecOtherInstructionCount` | Reporting instruction counts in fast-forward [sift/sift_format.h:115]() |

For details on how these records are serialized and parsed, see [SIFT Format and Processing](#4.2).

## Instrumentation Components

### SIFT Writer and Recorder
The `Sift::Writer` class (used by the `sift_recorder` Pintool) captures execution info. It maintains an `icache` to avoid redundant instruction bytes [sift/sift_writer.cc:53]() and manages virtual-to-physical address mappings if `KnobSendPhysicalAddresses` is enabled [sift/recorder/globals.cc:13]().

The `recorder_control.cc` component manages the Region of Interest (ROI) by switching instrumentation modes via `setInstrumentationMode()` [sift/recorder/recorder_control.cc:131-157]().

### PIN Interface
Sniper's frontend (either integrated in `pin_sim.cc` or standalone in `sift_recorder`) uses PIN to insert callbacks:
- `traceCallback`: Handles basic block instrumentation and mode switching [pin/pin_sim.cc:188-213]().
- `instructionCallback`: Inserts performance modeling calls [pin/pin_sim.cc:140-155]().
- `emulateSyscallFunc`: Captures system call arguments and redirects them to the simulator [sift/recorder/syscall_modeling.cc:45-179]().

For details on the dynamic instrumentation logic and multi-mode execution, see [PIN Interface](#4.1).

## Routine Tracing

Routine tracing captures function entry and exit events, enabling analysis of program behavior at the function level. This is controlled by `KnobRoutineTracing` [sift/recorder/globals.cc:17]().

### RoutineTracer Infrastructure
The `RoutineTracer` class manages routine metadata and creates `RoutineTracerThread` instances to track call stacks for each simulated thread [common/system/routine_tracer.h:27-86]().

Key implementations include:
- `RoutineTracerFunctionStats`: Collects CPI, instruction counts, and cache statistics per function [common/system/routine_tracer_funcstats.h:12-126]().
- `MemoryTracker`: Instruments `malloc` and `free` to track memory allocation patterns [pin/lite/routine_replace.cc:81-99]().

For details on call stack management and performance attribution, see [Routine Tracing](#4.3).

## Advanced Features

### Emulation
Sniper emulates sensitive instructions and time-related syscalls to maintain simulation consistency:
- **CPUID/RDTSC**: Redirected to the simulator to return simulated cycles or feature sets [sift/recorder/emulation.cc:12-61]().
- **Time**: `clock_gettime` and `gettimeofday` return simulated time [sift/recorder/emulation.cc:89-141]().
- **OpenMP**: Specific hacks like `emuKmpReapMonitor` ensure the ICC OpenMP runtime terminates correctly [sift/recorder/emulation.cc:143-163]().

### System Call Modeling
System calls are handled in `syscall_modeling.cc`. Some calls are emulated (e.g., `SYS_futex`, `SYS_sched_setaffinity`) while others are passed through to the OS after being recorded (e.g., `SYS_read`, `SYS_write`) [sift/recorder/syscall_modeling.cc:154-177]().

Sources: [sift/recorder/emulation.cc:1-177](), [sift/recorder/syscall_modeling.cc:1-180]()

---

# Page: PIN Interface

# PIN Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/misc/fxsupport.cc](common/misc/fxsupport.cc)
- [common/system/inst_mode.cc](common/system/inst_mode.cc)
- [common/system/inst_mode.h](common/system/inst_mode.h)
- [common/system/sim_thread_manager.cc](common/system/sim_thread_manager.cc)
- [common/trace_frontend/trace_manager.cc](common/trace_frontend/trace_manager.cc)
- [common/trace_frontend/trace_manager.h](common/trace_frontend/trace_manager.h)
- [common/trace_frontend/trace_thread.cc](common/trace_frontend/trace_thread.cc)
- [common/trace_frontend/trace_thread.h](common/trace_frontend/trace_thread.h)
- [frontend/dr-frontend/CMakeLists.txt](frontend/dr-frontend/CMakeLists.txt)
- [frontend/frontend.h](frontend/frontend.h)
- [frontend/frontend.tcc](frontend/frontend.tcc)
- [frontend/frontend_control.h](frontend/frontend_control.h)
- [frontend/frontend_control.tcc](frontend/frontend_control.tcc)
- [frontend/pin-frontend/globals.cc](frontend/pin-frontend/globals.cc)
- [frontend/pin-frontend/globals.h](frontend/pin-frontend/globals.h)
- [frontend/pin-frontend/makefile.rules](frontend/pin-frontend/makefile.rules)
- [frontend/pin-frontend/pin_frontend.cc](frontend/pin-frontend/pin_frontend.cc)
- [pin/inst_mode.cc](pin/inst_mode.cc)
- [pin/inst_mode_macros.h](pin/inst_mode_macros.h)
- [pin/lite/handle_syscalls.cc](pin/lite/handle_syscalls.cc)
- [pin/lite/routine_replace.cc](pin/lite/routine_replace.cc)
- [pin/lite/routine_replace.h](pin/lite/routine_replace.h)
- [pin/local_storage.h](pin/local_storage.h)
- [pin/pin_sim.cc](pin/pin_sim.cc)
- [pin/spin_loop_detection.cc](pin/spin_loop_detection.cc)
- [pin/spin_loop_detection.h](pin/spin_loop_detection.h)
- [sift/recorder/emulation.cc](sift/recorder/emulation.cc)
- [sift/siftdump.cc](sift/siftdump.cc)
- [standalone/exceptions.cc](standalone/exceptions.cc)
- [standalone/exceptions.h](standalone/exceptions.h)
- [standalone/standalone.cc](standalone/standalone.cc)

</details>



The PIN interface is the primary mechanism by which Sniper performs dynamic binary instrumentation. It bridges the target application's execution with Sniper's simulation core, either through direct instrumentation in a single process or by generating SIFT (Sniper Instruction Flow Trace) files for offline replay.

## Overview of the PIN Tool (`pin_sim.cc`)

The core of the PIN interface is implemented in `pin/pin_sim.cc`. This file defines a Pintool that registers callbacks with the PIN framework to intercept instruction execution, memory accesses, and system calls [pin/pin_sim.cc:13-17]().

### Instrumentation Modes
Sniper utilizes PIN's "versioning" system to hot-swap instrumentation levels dynamically [pin/pin_sim.cc:15-17](). This is managed via `InstMode::inst_mode_t` [pin/pin_sim.cc:140]().

| Mode | Description | Implementation Detail |
| :--- | :--- | :--- |
| `DETAILED` | Full performance modeling, including ROB and timing [pin/pin_sim.cc:207](). | Detailed memory and instruction modeling [pin/pin_sim.cc:140-155](). |
| `CACHE_ONLY` | Only models the memory hierarchy (caches/DRAM) to maintain state [pin/pin_sim.cc:208](). | Skips timing for CPU cores but performs cache lookups [pin/pin_sim.cc:227-230](). |
| `FAST_FORWARD` | Only counts instructions to reach a Region of Interest (ROI) [pin/pin_sim.cc:209](). | Minimal instrumentation for high-speed execution [pin/pin_sim.cc:228-230](). |

Sources: [pin/pin_sim.cc:140-210](), [pin/pin_sim.cc:13-17]().

## Data Flow and Execution Architecture

The following diagram illustrates the interaction between the PIN framework, the Pintool (`pin_sim.cc`), and the Sniper simulator core.

**Pintool Interaction Diagram**
```mermaid
graph TD
    subgraph "Application Space"
        APP["Target Application"]
    end

    subgraph "PIN Framework"
        PIN["PIN Engine"]
        CODECACHE["Code Cache"]
    end

    subgraph "Sniper Pintool (pin_sim.so)"
        CB_TRACE["traceCallback"]
        CB_INS["instructionCallback"]
        TLS["localStore (Thread Local Storage)"]
        RTN_REP["routineCallback"]
    end

    subgraph "Sniper Core"
        SIM["Simulator Singleton"]
        CORE["Core Class"]
        PERF["PerformanceModel"]
    end

    APP --> PIN
    PIN --> CB_TRACE
    CB_TRACE --> CB_INS
    CB_INS --> TLS
    CB_INS --> SIM
    SIM --> CORE
    CORE --> PERF
    RTN_REP -.->|"Replace Routines"| CODECACHE
```
Sources: [pin/pin_sim.cc:188-210](), [pin/pin_sim.cc:140-155](), [pin/local_storage.h:42](), [pin/lite/routine_replace.cc:66-70]().

## Thread Local Storage (TLS)

Sniper maintains its own fast thread-local storage to map PIN's `THREADID` to Sniper's internal `Thread` and `Core` objects. This is implemented using a global vector `localStore` [pin/local_storage.h:42]().

The `ThreadLocalStorage` struct contains:
*   `Thread* thread`: Pointer to the Sniper thread object [pin/local_storage.h:17]().
*   `DynamicInstruction* dynins`: The current instruction being modeled [pin/local_storage.h:18]().
*   `sld`: State for `SpinLoopDetection` [pin/local_storage.h:27]().
*   `malloc`: Metadata for tracking memory allocations [pin/local_storage.h:29-33]().

Sources: [pin/local_storage.h:15-42]().

## Routine Replacement and Interception

Sniper replaces standard library routines to ensure simulation accuracy (e.g., preventing the application from seeing real wall-clock time) and to implement synchronization primitives.

The `lite::routineCallback` function identifies routines by name and applies replacements [pin/lite/routine_replace.cc:66-68]().

### Intercepted Categories:
1.  **Synchronization**: Routines like `pthread_mutex_lock` are mapped to `PthreadEmu` states to model blocking behavior [pin/lite/routine_replace.cc:31-43]().
2.  **Memory Management**: `malloc` and `free` are instrumented to track memory usage if the `MemoryTracker` is enabled [pin/lite/routine_replace.cc:81-99]().
3.  **Simulation Control**: Functions like `CarbonStartSim` and `CarbonStopSim` are replaced with null functions or simulator triggers [pin/lite/routine_replace.cc:116-141]().
4.  **Emulation**: Special handling for `sched_getcpu` and `get_nprocs` to return simulated topology [sift/recorder/emulation.cc:197-202]().

Sources: [pin/lite/routine_replace.cc:31-141](), [sift/recorder/emulation.cc:193-202]().

## System Call Handling

System calls are intercepted via `lite::handleSyscall` [pin/lite/handle_syscalls.cc:17](). Sniper uses two callbacks for syscalls:

1.  **Syscall Entry**: Captured at `IPOINT_BEFORE`. Sniper extracts arguments from registers (e.g., `REG_GDI`, `REG_GSI` for x86_64) [pin/lite/handle_syscalls.cc:37-42]() and notifies the `SyscallMdl` [pin/lite/handle_syscalls.cc:67]().
2.  **Syscall Exit**: Captured at `IPOINT_AFTER`. Sniper retrieves the return value from `REG_GAX` and potentially modifies it if the call was emulated [pin/lite/handle_syscalls.cc:84-95]().

**Emulation Logic**: If a syscall is marked as emulated (like `SYS_clone`), Sniper may suppress the real syscall by changing the syscall number to `SYS_getpid` (a harmless no-op) before it reaches the kernel [pin/lite/handle_syscalls.cc:74-77]().

Sources: [pin/lite/handle_syscalls.cc:17-103]().

## Special Instruction Handling

Certain instructions are emulated to provide simulated values to the application:

*   **RDTSC**: Intercepted at `IPOINT_AFTER` to return simulated cycles in `eax` and `edx` [sift/recorder/emulation.cc:12-27]().
*   **CPUID**: Fully emulated to report simulated core features; the original instruction is deleted using `INS_Delete` [sift/recorder/emulation.cc:29-50](), [sift/recorder/emulation.cc:174]().
*   **Magic Instructions**: Uses `XCHG BX, BX` as a trigger for `SimRoiStart`, `SimRoiEnd`, and other `sim_api.h` commands [pin/pin_sim.cc:35]().

Sources: [sift/recorder/emulation.cc:12-50](), [sift/recorder/emulation.cc:167-176]().

## SIFT Integration

The PIN interface also supports generating SIFT traces. In this mode, the Pintool acts as a "Recorder". It captures instruction data and writes it to a SIFT pipe/file using the `Sift::Writer` class [sift/recorder/emulation.cc:19-20](). 

The `TraceThread` class in the simulator then reads these traces, effectively decoupling the instrumentation (PIN) from the simulation core [common/trace_frontend/trace_thread.cc:30-34]().

**SIFT Communication Flow**
```mermaid
sequenceDiagram
    participant APP as Application (under PIN)
    participant REC as SIFT Recorder (Pintool)
    participant PIPE as SIFT Pipe/File
    participant SIM as Sniper TraceThread

    APP->>REC: Executes Instruction
    REC->>REC: staticDecode()
    REC->>PIPE: Sift::Writer::Instruction()
    PIPE->>SIM: Sift::Reader::Read()
    SIM->>SIM: handleInstructionDetailed()
```
Sources: [sift/recorder/emulation.cc:17-20](), [common/trace_frontend/trace_thread.cc:30-34](), [common/trace_frontend/trace_thread.cc:112]().

## Exception and Signal Handling

Sniper intercepts fatal signals (like `SIGSEGV`) to provide meaningful backtraces. `interceptSignal` in `lite` namespace checks if a debugger is attached via `PIN_GetDebugStatus` [pin/lite/handle_syscalls.cc:105-115](). If `appdebug` is enabled, it can wait for a GDB connection before the application crashes [pin/lite/handle_syscalls.cc:128]().

Sources: [pin/lite/handle_syscalls.cc:105-141]().

---

# Page: SIFT Format and Processing

# SIFT Format and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/misc/barrier.cc](common/misc/barrier.cc)
- [common/misc/subsecond_time.h](common/misc/subsecond_time.h)
- [common/sampling/sampling_manager.h](common/sampling/sampling_manager.h)
- [decoder_lib/x86_decoder.cc](decoder_lib/x86_decoder.cc)
- [pin/pin_exceptions.cc](pin/pin_exceptions.cc)
- [sift/recorder/bbv_count_cluster.cc](sift/recorder/bbv_count_cluster.cc)
- [sift/recorder/bbv_count_cluster.h](sift/recorder/bbv_count_cluster.h)
- [sift/recorder/globals.cc](sift/recorder/globals.cc)
- [sift/recorder/globals.h](sift/recorder/globals.h)
- [sift/recorder/intrabarrier_analysis.cc](sift/recorder/intrabarrier_analysis.cc)
- [sift/recorder/intrabarrier_common.cc](sift/recorder/intrabarrier_common.cc)
- [sift/recorder/intrabarrier_common.h](sift/recorder/intrabarrier_common.h)
- [sift/recorder/intrabarrier_mtng.cc](sift/recorder/intrabarrier_mtng.cc)
- [sift/recorder/mfile.py](sift/recorder/mfile.py)
- [sift/recorder/onlinebbv_count.cc](sift/recorder/onlinebbv_count.cc)
- [sift/recorder/onlinebbv_count.h](sift/recorder/onlinebbv_count.h)
- [sift/recorder/papi.cc](sift/recorder/papi.cc)
- [sift/recorder/papi.h](sift/recorder/papi.h)
- [sift/recorder/pinboost_assert.h](sift/recorder/pinboost_assert.h)
- [sift/recorder/pinboost_debug.cc](sift/recorder/pinboost_debug.cc)
- [sift/recorder/pinboost_debug.h](sift/recorder/pinboost_debug.h)
- [sift/recorder/recorder_base.cc](sift/recorder/recorder_base.cc)
- [sift/recorder/recorder_control.cc](sift/recorder/recorder_control.cc)
- [sift/recorder/recorder_control.h](sift/recorder/recorder_control.h)
- [sift/recorder/syscall_modeling.cc](sift/recorder/syscall_modeling.cc)
- [sift/recorder/threads.cc](sift/recorder/threads.cc)
- [sift/recorder/threads.h](sift/recorder/threads.h)
- [sift/recorder/tool_warmup.cc](sift/recorder/tool_warmup.cc)
- [sift/sift_assert.h](sift/sift_assert.h)
- [sift/sift_format.h](sift/sift_format.h)
- [sift/sift_reader.cc](sift/sift_reader.cc)
- [sift/sift_reader.h](sift/sift_reader.h)
- [sift/sift_writer.cc](sift/sift_writer.cc)
- [sift/sift_writer.h](sift/sift_writer.h)

</details>



The SIFT (Sniper Instruction Flow Trace) format is the cornerstone of Sniper's trace-based simulation methodology. This document explains the SIFT format specification, how traces are generated and recorded, and how they are processed during simulation. For information about the PIN instrumentation interface that feeds into the SIFT recording process, see [PIN Interface]().

## SIFT Overview

SIFT is a binary format designed to efficiently encode instruction execution information, including memory accesses, branch behavior, and system calls. It serves as the intermediate representation between the instrumented application and the simulator core, allowing for decoupling of front-end instrumentation from back-end simulation and supporting both online (piped) and offline (file-based) simulation modes.

```mermaid
flowchart TD
    Application["Application Binary"] --> PIN["PIN Instrumentation Tool"]
    PIN --> SiftRecorder["SIFT Recorder (Pintool)"]
    SiftRecorder --> SiftWriter["Sift::Writer"]
    SiftWriter --> SiftTraceFiles["SIFT Trace Files (.sift / Pipes)"]
    SiftTraceFiles --> SiftReader["Sift::Reader"]
    SiftReader --> SimulatorCore["Sniper Simulator Core"]
    
    classDef component font-weight:bold;
    class SiftRecorder,SiftReader,SiftWriter component;
```

Sources: [sift/sift_writer.cc:42-59](), [sift/sift_reader.cc:19-51](), [sift/recorder/recorder_control.cc:46-85]()

## SIFT File Format

The SIFT file format consists of a header followed by a sequence of records that encode instructions and other events.

### Header Structure

Each SIFT file begins with a `Sift::Header` [sift/sift_format.h:30-37]() containing a magic number, header size, and a bitmask of options.

```mermaid
classDiagram
    class Header {
        uint32_t magic = 0x54464953 ("SIFT")
        uint32_t size
        uint64_t options
        uint8_t reserved[]
    }
    
    class Options {
        CompressionZlib = 1
        ArchIA32 = 2
        IcacheVariable = 4
        PhysicalAddress = 8
    }
    
    Header --> Options
```

Sources: [sift/sift_format.h:24-45](), [sift/sift_writer.cc:95-99]()

### Record Types

SIFT uses a compact encoding scheme defined in the `Sift::Record` union [sift/sift_format.h:47-89](). It distinguishes between records based on the first byte: if the byte is non-zero, it is a `Simple Instruction`; if the first 4 bits are zero, it is an `Extended Instruction` or an `Other` record.

| Record Category | Struct Name | First Byte Check | Contents |
|:---|:---|:---|:---|
| **Simple Instruction** | `Instruction` | `byte > 0` | Size (4b), NumAddr (2b), Branch (1b), Taken (1b), Dynamic Addrs |
| **Extended Instruction**| `InstructionExt` | `(byte & 0xf) == 0` | Full EIP, Predicate bit, Executed bit, Dynamic Addrs |
| **Metadata/Control** | `Other` | `byte == 0` | Type, Size, Payload Data |

Sources: [sift/sift_format.h:56-89](), [sift/sift_format.h:187-187]()

The `RecOtherType` [sift/sift_format.h:91-120]() defines control events:
* `RecOtherIcache` / `RecOtherIcacheVariable`: Transfers instruction bytes to the reader's cache [sift/sift_reader.cc:202-240]().
* `RecOtherSyscallRequest` / `Response`: Handles bi-directional syscall emulation [sift/sift_writer.cc:499-524]().
* `RecOtherMemoryRequest` / `Response`: Allows the simulator to read/write application memory [sift/sift_writer.cc:457-497]().
* `RecOtherMagicInstruction`: Communicates `sim_api` markers like ROI start/end [sift/recorder/recorder_control.cc:159-180]().

## Trace Generation: SIFT Recorder

The SIFT Recorder is a PIN tool that instruments the target application. It uses `Sift::Writer` to generate the stream.

### Instrumentation Modes
The recorder switches between modes using `setInstrumentationMode` [sift/recorder/recorder_control.cc:131-157]():
1. **ModeIcount**: Fast-forwarding; only basic block counts are sent via `InstructionCount()` [sift/recorder/recorder_base.cc:11-36]().
2. **ModeDetailed**: Full tracing; every instruction and memory operand is recorded via `Instruction()` [sift/recorder/recorder_base.cc:38-100]().
3. **ModeMemory**: Specialized mode for cache-only simulation [sift/recorder/recorder_base.cc:112-143]().

### Bi-directional Communication
Unlike standard trace formats, SIFT supports a response channel. If `KnobUseResponseFiles` is enabled [sift/recorder/globals.cc:11](), the `Writer` opens a response pipe [sift/sift_writer.cc:113-122](). This allows:
* **Syscall Emulation**: The recorder sends a request, and the simulator returns the result [sift/recorder/syscall_modeling.cc:154-172]().
* **Memory Access**: The simulator can request raw data from the application's address space via `handleAccessMemory` [sift/recorder/syscall_modeling.cc:10-41]().
* **Flow Control**: The writer periodically calls `Sync()` to wait for the simulator, preventing the trace buffer from overflowing [sift/recorder/recorder_base.cc:81-86]().

## SIFT Processing: Reader and Writer API

### Sift::Writer
The `Writer` class handles the encoding and optional Zlib compression. It maintains an internal `icache` (std::unordered_map) to track which instruction pages have already been sent to the reader [sift/sift_writer.cc:53]().

```cpp
// Example: Sending an instruction
void Sift::Writer::Instruction(uint64_t addr, uint8_t size, uint8_t num_addresses, 
                               uint64_t addresses[], bool is_branch, bool taken, 
                               bool is_predicate, bool executed);
```
Sources: [sift/sift_writer.h:49-69](), [sift/sift_writer.cc:182-249]()

### Sift::Reader
The `Reader` class decodes the stream. It uses a set of function pointers (callbacks) to notify the simulator core of events [sift/sift_reader.h:112-121]().

```mermaid
flowchart LR
    subgraph "Sift::Reader::Read()"
        Peek["Peek First Byte"]
        Peek -->|"0"| HandleOther["Handle RecOtherType"]
        Peek -->|">0"| HandleIns["Handle Instruction"]
    end
    
    HandleOther --> Syscall["handleSyscallFunc"]
    HandleOther --> NewThread["handleNewThreadFunc"]
    HandleIns --> StaticInfo["Lookup/Create StaticInstruction"]
    StaticInfo --> Return["Return Sift::Instruction struct"]
```
Sources: [sift/sift_reader.cc:170-189](), [sift/sift_reader.cc:421-512]()

## Key Optimizations

### Instruction Caching
To minimize bandwidth, instruction bytes are not sent with every record.
1. The `Writer` checks if the instruction's page (4KB) is in its `icache` [sift/sift_writer.cc:224-226]().
2. If not, it sends a `RecOtherIcache` record containing the raw bytes [sift/sift_writer.cc:231-245]().
3. The `Reader` stores these in its own `icache` [sift/sift_reader.cc:202-210]() and `scache` (Static Instruction Cache) [sift/sift_reader.cc:71-74]().

### Physical Address Mapping
If `KnobSendPhysicalAddresses` is enabled [sift/recorder/globals.cc:13](), the recorder reads `/proc/self/pagemap` to resolve Virtual Addresses (VA) to Physical Addresses (PA). These mappings are sent via `RecOtherLogical2Physical` records [sift/sift_writer.cc:435-455](). This allows the simulator to model cache aliasing and memory controllers accurately.

Sources: [sift/sift_writer.cc:78-79](), [sift/sift_format.h:106](), [sift/sift_reader.cc:127-131]()

## Summary of Key Entities

| Code Entity | Role | Source |
|:---|:---|:---|
| `Sift::Writer` | High-level API for generating SIFT records. | [sift/sift_writer.h:16]() |
| `Sift::Reader` | High-level API for consuming SIFT records. | [sift/sift_reader.h:41]() |
| `thread_data_t` | Per-thread state in the recorder (Writer, BBV, icount). | [sift/recorder/threads.h:11]() |
| `emulateSyscallFunc` | PIN callback that intercepts and redirects syscalls to SIFT. | [sift/recorder/syscall_modeling.cc:45]() |
| `Sift::StaticInstruction` | Reader-side representation of immutable instruction data. | [sift/sift_reader.h:17]() |

Sources: [sift/sift_writer.h:16-70](), [sift/sift_reader.h:17-130](), [sift/recorder/threads.h:11-37](), [sift/recorder/syscall_modeling.cc:45-179]()

---

# Page: Routine Tracing

# Routine Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/performance_model/instruction_tracers/instruction_tracer.cc](common/performance_model/instruction_tracers/instruction_tracer.cc)
- [common/performance_model/instruction_tracers/instruction_tracer.h](common/performance_model/instruction_tracers/instruction_tracer.h)
- [common/performance_model/instruction_tracers/instruction_tracer_fpstats.cc](common/performance_model/instruction_tracers/instruction_tracer_fpstats.cc)
- [common/performance_model/instruction_tracers/instruction_tracer_fpstats.h](common/performance_model/instruction_tracers/instruction_tracer_fpstats.h)
- [common/performance_model/instruction_tracers/instruction_tracer_print.cc](common/performance_model/instruction_tracers/instruction_tracer_print.cc)
- [common/performance_model/instruction_tracers/instruction_tracer_print.h](common/performance_model/instruction_tracers/instruction_tracer_print.h)
- [common/performance_model/instruction_tracers/loop_profiler.cc](common/performance_model/instruction_tracers/loop_profiler.cc)
- [common/performance_model/instruction_tracers/loop_profiler.h](common/performance_model/instruction_tracers/loop_profiler.h)
- [common/performance_model/instruction_tracers/loop_tracer.cc](common/performance_model/instruction_tracers/loop_tracer.cc)
- [common/performance_model/instruction_tracers/loop_tracer.h](common/performance_model/instruction_tracers/loop_tracer.h)
- [common/system/routine_tracer.cc](common/system/routine_tracer.cc)
- [common/system/routine_tracer.h](common/system/routine_tracer.h)
- [common/system/routine_tracer_funcstats.cc](common/system/routine_tracer_funcstats.cc)
- [common/system/routine_tracer_funcstats.h](common/system/routine_tracer_funcstats.h)
- [common/system/routine_tracer_print.cc](common/system/routine_tracer_print.cc)
- [common/system/routine_tracer_print.h](common/system/routine_tracer_print.h)
- [pin/trace_rtn.cc](pin/trace_rtn.cc)

</details>



Routine Tracing is a feature in the Sniper multi-core simulator that enables detailed function-level analysis of applications. It provides insights into application behavior by tracking function calls, maintaining thread-local call stacks, and attributing performance metrics (like CPI components and cache efficiency) to specific routines.

For details about trace generation at the instruction level, see [SIFT Format and Processing](4.2).

## Overview

Routine Tracing tracks function entries and exits during program execution. It maintains a call stack for each thread and collects statistics including execution time, instruction count, and cache behavior. This data is recorded in trace files (`sim.rtntrace` and `sim.rtntracefull`) for post-simulation analysis.

```mermaid
flowchart TD
    subgraph "Instrumentation (Frontend)"
        App["Application Binary"]
        Pin["pin/trace_rtn.cc"]
        SIFTW["sift/sift_writer.cc"]
    end
    
    subgraph "Simulation (Backend)"
        SIFTR["sift/sift_reader.cc"]
        RT["RoutineTracer"]
        RTT["RoutineTracerThread"]
        FS["RoutineTracerFunctionStats"]
    end
    
    subgraph "Output Files"
        Flat["sim.rtntrace\n(Flat Profiles)"]
        Full["sim.rtntracefull\n(Call Stack Profiles)"]
    end
    
    App --> Pin
    Pin --> SIFTW
    SIFTW -- "RecOtherRoutineChange" --> SIFTR
    SIFTR --> RT
    RT --> RTT
    RTT --> FS
    FS --> Flat
    FS --> Full
```

Sources: [common/system/routine_tracer.h:27-86](), [common/system/routine_tracer.cc:219-235](), [common/system/routine_tracer_funcstats.h:12-127](), [pin/trace_rtn.cc:6-68]()

## System Architecture

The infrastructure is built on an abstract base class `RoutineTracer` and its thread-local counterpart `RoutineTracerThread`.

```mermaid
classDiagram
    class RoutineTracer {
        <<Abstract>>
        +create() RoutineTracer*
        +addRoutine(eip, name, ...)
        +getThreadHandler(Thread*) RoutineTracerThread*
    }
    
    class RoutineTracerThread {
        <<Abstract>>
        -m_stack CallStack
        +routineEnter(eip, esp, callEip)
        +routineExit(eip, esp)
        +routineAssert(eip, esp)
        #functionEnter(eip, callEip)*
        #functionExit(eip)*
    }
    
    class RtnMaster {
        -m_routines RoutineMap
        -m_callstack_routines RoutineMapFull
        +updateRoutine(eip, calls, values)
        +writeResults(filename)
    }
    
    class RtnThread {
        -m_values_start RtnValues
        -m_values_start_full map~CallStack, RtnValues~
        +functionEnter(eip, callEip)
        +functionExit(eip)
    }
    
    RoutineTracer <|-- RtnMaster
    RoutineTracerThread <|-- RtnThread
    RtnMaster "1" *-- "many" RtnThread : manages
    RtnMaster ..> RoutineTracerFunctionStats : implements
```

### Key Components

1.  **`RoutineTracer`**: The master controller. It stores metadata for all discovered routines in a `RoutineMap` [common/system/routine_tracer_funcstats.h:59-60]().
2.  **`RoutineTracerThread`**: Manages the `CallStack` (a `std::deque<IntPtr>`) for an individual thread [common/system/routine_tracer.h:25-43]().
3.  **`RoutineTracerFunctionStats`**: The primary implementation that aggregates `ThreadStatType` metrics per function [common/system/routine_tracer_funcstats.h:12-15]().

Sources: [common/system/routine_tracer.h:27-86](), [common/system/routine_tracer_funcstats.h:12-104]()

## Call Stack Management

The backend maintains call stack integrity even in the presence of non-standard control flow (e.g., `longjmp` or tail-call optimization) using stack pointer (`esp`) comparisons and explicit assertions.

| Function | Logic | File Reference |
| :--- | :--- | :--- |
| `routineEnter` | Pushes the EIP to `m_stack` and updates `m_last_esp`. | [common/system/routine_tracer.cc:23-41]() |
| `routineExit` | Pops the EIP. If the EIP doesn't match the top, it calls `unwindTo`. | [common/system/routine_tracer.cc:43-74]() |
| `routineAssert` | Validates stack state. If `esp` grew but no call was recorded, it infers a new entry. | [common/system/routine_tracer.cc:76-113]() |
| `unwindTo` | Iteratively pops the stack until the target EIP is found. | [common/system/routine_tracer.cc:115-134]() |

Sources: [common/system/routine_tracer.cc:23-134](), [common/system/routine_tracer.h:46-48]()

## Data Collection and Statistics

The `RoutineTracerFunctionStats` class samples counters from the `ThreadStatsManager` at function boundaries.

### Performance Metrics
The system registers specific metrics for attribution to routines, including:
*   **CPI Components**: `cpiBase`, `cpiBranchPredictor`, and memory-related CPI [common/system/routine_tracer_funcstats.cc:114-118]().
*   **Micro-ops**: Floating point additions/subtractions (`uop_fp_addsub`) and multiplications (`uop_fp_muldiv`) [common/system/routine_tracer_funcstats.cc:109-110]().
*   **Cache Misses**: L2 and L3 load misses [common/system/routine_tracer_funcstats.cc:111-112]().

### Cache Efficiency Attribution
Routine tracing integrates with the `CacheEfficiencyTracker`. It uses callbacks to attribute cache line usage and evictions to the routine that "owned" the data.
*   `__ce_get_owner`: Identifies the current routine ID for a memory access [common/system/routine_tracer_funcstats.cc:128-135]().
*   `__ce_notify_evict`: When a cache block is evicted, its `bits_used` and `bits_total` are added to the owning routine's statistics [common/system/routine_tracer_funcstats.cc:137-153]().

Sources: [common/system/routine_tracer_funcstats.cc:107-153](), [common/system/routine_tracer_funcstats.h:65-71]()

## Instrumentation (Pin)

When using the Pin frontend, Sniper instruments routines and traces to feed the backend.

1.  **Routine Instrumentation**: `RTN_InsertCall` is used to place `routineEnter` and `routineExit` at function boundaries [pin/trace_rtn.cc:63-64]().
2.  **Trace Instrumentation**: `TRACE_InsertCall` places `routineAssert` at the start of every trace to ensure the call stack is synchronized with the actual execution flow [pin/trace_rtn.cc:87-94]().
3.  **Call Site Identification**: The tool scans basic blocks (`BBL`) for procedure calls to identify the `callEip` (the site from which a function was invoked) [pin/trace_rtn.cc:98-106]().

Sources: [pin/trace_rtn.cc:55-108]()

## Output Files

Upon simulation completion, `RtnMaster` writes the accumulated data to two files:

### `sim.rtntrace` (Flat Profile)
Contains statistics for each routine, where child function costs are excluded.
*   **Columns**: `eip`, `name`, `location`, `calls`, `bits_used`, `bits_total`, and various `ThreadStat` values.
*   **Implementation**: `RoutineTracerFunctionStats::RtnMaster::writeResults` [common/system/routine_tracer_funcstats.cc:240-272]().

### `sim.rtntracefull` (Call Stack Profile)
Contains statistics for routines including the costs of all child functions called within that context.
*   **Columns**: `stack` (colon-separated EIPs), `calls`, `bits_used`, `bits_total`, and various `ThreadStat` values.
*   **Implementation**: `RoutineTracerFunctionStats::RtnMaster::writeResultsFull` [common/system/routine_tracer_funcstats.cc:274-301]().

Sources: [common/system/routine_tracer_funcstats.cc:122-126](), [common/system/routine_tracer_funcstats.cc:240-301]()

## Configuration

Routine tracing is enabled via the `routine_tracer/type` setting in the configuration file [common/system/routine_tracer.cc:221]().

| Type | Description |
| :--- | :--- |
| `none` | No routine tracing (default). |
| `funcstats` | Full statistics collection (CPI, cache, etc.). |
| `print` | Prints function entry/exit to stdout for debugging. |
| `ondemand` | Only traces routines specifically requested via magic instructions. |
| `memory_tracker` | Specialized tracer for tracking memory allocations. |

Sources: [common/system/routine_tracer.cc:219-235]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/buildstack.py](tools/buildstack.py)
- [tools/cpistack.py](tools/cpistack.py)
- [tools/cpistack_items.py](tools/cpistack_items.py)
- [tools/cpistack_results.py](tools/cpistack_results.py)
- [tools/dumpstats.py](tools/dumpstats.py)
- [tools/gen_topology.py](tools/gen_topology.py)
- [tools/gnuplot.py](tools/gnuplot.py)
- [tools/mcpat.py](tools/mcpat.py)
- [tools/sniper_config.py](tools/sniper_config.py)
- [tools/sniper_lib.py](tools/sniper_lib.py)
- [tools/sniper_stats.py](tools/sniper_stats.py)
- [tools/sniper_stats_compat.py](tools/sniper_stats_compat.py)
- [tools/sniper_stats_db.py](tools/sniper_stats_db.py)
- [tools/sniper_stats_jobid.py](tools/sniper_stats_jobid.py)
- [tools/sniper_stats_sqlite.py](tools/sniper_stats_sqlite.py)
- [tools/viz/css/visualization.css](tools/viz/css/visualization.css)
- [tools/viz/images/sniperlogo.png](tools/viz/images/sniperlogo.png)
- [tools/viz/index.html](tools/viz/index.html)
- [tools/viz/level2.py](tools/viz/level2.py)
- [tools/viz/level3.py](tools/viz/level3.py)
- [tools/viz/levels/level2/cyclestacks.html](tools/viz/levels/level2/cyclestacks.html)
- [tools/viz/levels/level2/mcpatviz.html](tools/viz/levels/level2/mcpatviz.html)
- [tools/viz/levels/level3/level3.html](tools/viz/levels/level3/level3.html)
- [tools/viz/levels/topology/topology.html](tools/viz/levels/topology/topology.html)
- [tools/viz/rickshaw/src/css/extensions.css](tools/viz/rickshaw/src/css/extensions.css)
- [tools/viz/scripts/header.js](tools/viz/scripts/header.js)
- [tools/viz/topology.py](tools/viz/topology.py)
- [tools/viz/viz.py](tools/viz/viz.py)

</details>



This page provides an overview of the various tools available in Sniper for analyzing simulation results. These tools help researchers understand performance bottlenecks, energy consumption patterns, and other aspects of the simulated system to gain insights into architectural design choices.

For instructions on running simulations, see [Running Simulations](#2.2).

## Overview of Analysis Tools

The Sniper simulator includes a comprehensive set of analysis tools that work together to help interpret simulation results:

```mermaid
graph TD
    SimResults["Simulation Results"] --> CPI["CPI Stack Analysis"]
    SimResults --> McPAT["McPAT Power Analysis"]
    SimResults --> Viz["Visualization Tools"]
    SimResults --> Stats["Statistics Tools"]
    
    CPI --> CpiViz["CPI Stack Visualization"]
    McPAT --> PowerViz["Power/Energy Visualization"]
    
    subgraph "Visualization Levels"
        Viz --> Level1["Level 1: Basic Statistics"]
        Viz --> Level2["Level 2: Time-based Analysis"]
        Viz --> Level3["Level 3: 3D Visualization"]
        Viz --> Topo["Topology Visualization"]
    end
```

Sources: [tools/viz/viz.py:20-149](), [tools/cpistack.py:1-193](), [tools/mcpat.py:3-40]()

## CPI Stack Analysis

CPI (Cycles Per Instruction) stack analysis is a technique for breaking down where processor cycles are spent during program execution. It provides insights into performance bottlenecks by categorizing cycles into different components.

### How CPI Stack Analysis Works

```mermaid
flowchart LR
    stats["SniperStats"] --> cpidata["CpiData: Data Collection"]
    cpidata --> cpistack["cpistack_compute"]
    cpiitems["CpiItems: Component Definition"] --> cpistack
    cpistack --> cpiresults["CpiResults: Result Formatting"]
    cpiresults --> viz["Visualization"]
    cpiresults --> output["output_cpistack_text"]
```

The CPI stack analysis process consists of several steps:
1. Collecting cycle data from simulation statistics using `CpiData` [tools/cpistack_data.py]().
2. Categorizing cycles into components defined in `CpiItems` [tools/cpistack_items.py:125-133]().
3. Calculating the contribution of each component to overall CPI via `cpistack_compute` [tools/cpistack.py:15-32]().
4. Formatting results for visualization or textual output [tools/cpistack.py:35-50]().

For details, see [CPI Stack Analysis](#5.1).

Sources: [tools/cpistack.py:14-33](), [tools/cpistack_items.py:3-42](), [tools/cpistack_results.py:2-44]()

### CPI Stack Components

```mermaid
graph TD
    CPI["CPI Stack Components"] --> Compute["Compute"]
    CPI --> Memory["Memory"]
    CPI --> Sync["Synchronization"]
    
    Compute --> Base["base"]
    Compute --> Branch["branch"]
    Compute --> Issue["dispatch_width"]
    Compute --> Depend["depend"]
    
    Memory --> ITLB["itlb"]
    Memory --> DTLB["dtlb"]
    Memory --> IFetch["ifetch"]
    Memory --> Mem["mem"]
    
    Mem --> L1D["l1d"]
    Mem --> L2["l2"]
    Mem --> L3["l3"]
    Mem --> DRAM["dram"]
    
    Sync --> Futex["futex"]
    Sync --> Mutex["mutex"]
    Sync --> Barrier["barrier"]
```

The CPI stack breaks down execution time into various components, including:
- **Compute**: Base computation, dispatch width limitations, and functional unit dependencies [tools/cpistack_items.py:109-111]().
- **Memory**: Cache accesses (L1/L2/L3), DRAM accesses, and TLB misses [tools/cpistack_items.py:41-52]().
- **Synchronization**: Mutex operations, barriers, and futex calls [tools/cpistack_items.py:78-91]().

Sources: [tools/cpistack_items.py:2-101]()

## Power and Energy Analysis with McPAT

Sniper integrates with McPAT (Multicore Power, Area, and Timing) for power and energy estimation. This integration allows researchers to evaluate the energy efficiency of different architectural configurations.

### How McPAT Analysis Works

```mermaid
flowchart LR
    stats["SniperStats"] --> edit_XML["edit_XML: Generate McPAT XML"]
    edit_XML --> mcpat_run["mcpat_run: Run McPAT Tool"]
    mcpat_run --> parse_output["Parse McPAT Output"]
    parse_output --> power_dat["power_dat: Power Stack"]
    power_dat --> viz["Visualization"]
    power_dat --> output["Text/CSV Output"]
```

The McPAT analysis process consists of several steps:
1. Generating XML input for McPAT based on simulation statistics via `edit_XML` [tools/mcpat.py:135]().
2. Running the McPAT binary via `mcpat_run` [tools/mcpat.py:98-100]().
3. Parsing McPAT output to extract power and energy data [tools/mcpat.py:143-192]().
4. Computing DRAM power separately using `compute_dram_power` [tools/mcpat.py:43-67]().

For details, see [Power and Energy Estimation](#5.2).

Sources: [tools/mcpat.py:78-97](), [tools/mcpat.py:127-207]()

## Visualization Tools

Sniper includes several visualization tools that provide different views of the simulation results, from high-level overviews to detailed time-based analyses.

### Visualization Levels

```mermaid
flowchart TD
    Viz["viz.py"] --> Level1["level1.py: Basic Statistics"]
    Viz --> Level2["level2.py: Time-Based Analysis"]
    Viz --> Level3["level3.py: 3D Visualization"]
    Viz --> Topo["topology.py: Visualization"]
    
    Level2 --> CpiViz["cyclestacks.html"]
    Level2 --> PowerViz["mcpatviz.html"]
    
    Level3 --> WebGL["level3.html: 3D IPC"]
    
    Topo --> SVG["gen_topology.py: SVG Output"]
```

The visualization pipeline in `viz.py` coordinates multiple analysis scripts to generate a web-based interface [tools/viz/viz.py:144-149]().

### Level 2: Time-Based Analysis
Level 2 visualization provides time-based analysis of metrics like CPI stacks and power [tools/viz/level2.py:90-161](). It supports normalized views and absolute CPI values [tools/viz/levels/level2/cyclestacks.html:106-110]().

### Level 3: 3D Visualization
Level 3 provides a 3D view of IPC across time and cores using WebGL [tools/viz/level3.py:18-169]().

### Topology Visualization
The `gen_topology.py` script generates SVG or text representations of the simulated hardware layout, including core-to-cache mappings [tools/gen_topology.py:6-64]().

For details, see [Visualization Tools](#5.3).

Sources: [tools/viz/viz.py:19-180](), [tools/viz/level2.py:10-39](), [tools/gen_topology.py:63-102]()

## Statistics Tools

Sniper collects comprehensive statistics during simulation, managed by the `SniperStats` factory which handles different backend formats [tools/sniper_stats.py:53-67]().

### Statistics Collection Architecture

```mermaid
flowchart LR
    Simulator["Simulator Core"] --> StatsDB["sim.stats.sqlite3"]
    StatsDB --> SnStats["SniperStats Factory"]
    
    SnStats --> SQLite["SniperStatsSqlite"]
    SnStats --> BDB["SniperStatsDb"]
    SnStats --> Compat["SniperStatsCompat"]
    
    subgraph "Access Tools"
        SnLib["sniper_lib.py"]
        DumpStats["dumpstats.py"]
    end
    
    SnStats --> SnLib
    SnLib --> DumpStats
```

The statistics system supports:
- **SQLite Backend**: `SniperStatsSqlite` [tools/sniper_stats_sqlite.py]().
- **Legacy/Compat Backend**: `SniperStatsCompat` [tools/sniper_stats_compat.py]().
- **Dump Utility**: `dumpstats.py` for listing snapshots, markers, and events [tools/dumpstats.py:73-121]().

Sources: [tools/sniper_stats.py:1-67](), [tools/sniper_lib.py:40-58](), [tools/dumpstats.py:5-60]()

## Summary

| Tool | Purpose | Key Features |
|------|---------|--------------|
| `cpistack.py` | Identify performance bottlenecks | Component breakdown, text/graph output |
| `mcpat.py` | Estimate power and energy | McPAT XML generation, DRAM power modeling |
| `viz.py` | Interactive result exploration | Web-based 2D/3D visualizations |
| `dumpstats.py` | Access raw simulation data | Event/Marker listing, snapshot diffs |
| `gen_topology.py` | Visualize hardware layout | SVG generation of cache hierarchy |

Sources: [tools/sniper_lib.py:25-59](), [tools/cpistack.py:123-183](), [tools/mcpat.py:127-142]()

---

# Page: CPI Stack Analysis

# CPI Stack Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/performance_model/dram_perf_model.cc](common/performance_model/dram_perf_model.cc)
- [common/performance_model/dram_perf_model.h](common/performance_model/dram_perf_model.h)
- [common/performance_model/dram_perf_model_constant.cc](common/performance_model/dram_perf_model_constant.cc)
- [common/performance_model/dram_perf_model_constant.h](common/performance_model/dram_perf_model_constant.h)
- [common/performance_model/dram_perf_model_normal.cc](common/performance_model/dram_perf_model_normal.cc)
- [common/performance_model/dram_perf_model_normal.h](common/performance_model/dram_perf_model_normal.h)
- [common/performance_model/dram_perf_model_readwrite.cc](common/performance_model/dram_perf_model_readwrite.cc)
- [common/performance_model/dram_perf_model_readwrite.h](common/performance_model/dram_perf_model_readwrite.h)
- [common/performance_model/performance_models/oneipc_performance_model.cc](common/performance_model/performance_models/oneipc_performance_model.cc)
- [common/performance_model/performance_models/oneipc_performance_model.h](common/performance_model/performance_models/oneipc_performance_model.h)
- [tools/addr2line.py](tools/addr2line.py)
- [tools/attachgdb.py](tools/attachgdb.py)
- [tools/bottlegraph.py](tools/bottlegraph.py)
- [tools/cpistack-collect.py](tools/cpistack-collect.py)
- [tools/cpistack.py](tools/cpistack.py)
- [tools/cpistack_data.py](tools/cpistack_data.py)
- [tools/cpistack_items.py](tools/cpistack_items.py)
- [tools/cpistack_results.py](tools/cpistack_results.py)
- [tools/debugpin.py](tools/debugpin.py)
- [tools/disect.py](tools/disect.py)
- [tools/gen_backtrace.py](tools/gen_backtrace.py)
- [tools/gen_simout.py](tools/gen_simout.py)
- [tools/gnuplot.py](tools/gnuplot.py)

</details>



This document describes the CPI Stack Analysis functionality in Sniper, which helps analyze and visualize where CPU cycles are spent during program execution. CPI (Cycles Per Instruction) stack analysis breaks down execution time into meaningful categories to help identify performance bottlenecks.

For related analysis tools, see [Power and Energy Estimation](#5.2) and [Visualization Tools](#5.3).

## Overview

CPI stack analysis in Sniper provides a hierarchical breakdown of where CPU cycles were spent during simulation. It classifies cycle usage into categories like computation, memory access, branch prediction, synchronization, and more. This information is critical for understanding application performance characteristics and identifying optimization opportunities.

The analysis can be presented in different formats:
- Text output showing CPI contribution per category.
- Data tables with detailed metrics (CPI, Time %, or Absolute Time).
- Stacked bar graphs showing the relative contribution of each component via Gnuplot.

Sources: [tools/cpistack.py:14-32](), [tools/cpistack.py:99-121](), [tools/cpistack.py:52-74]()

## CPI Stack Components

CPI stack divides execution time into hierarchical components that can be collapsed or expanded based on their significance. The main categories include:

- **Base computation**: Basic instruction execution cycles.
- **Branch misprediction**: Cycles lost to incorrect branch predictions.
- **Memory subsystem**: Cycles spent in the memory hierarchy (L1, L2, L3, DRAM) and TLBs.
- **Synchronization**: Cycles spent on thread synchronization primitives (Futex, Mutex, Barrier).
- **Resource contention**: Cycles lost to resource stalls like `rs_full`.
- **Imbalance**: Time when the processor is idle or waiting for other cores to reach a synchronization point.

```mermaid
flowchart TD
    CPI["CPI Stack (CpiItems)"]
    CPI --> Compute["Computation (Group: compute)"]
    CPI --> Branch["Branch Prediction (Group: branch)"]
    CPI --> Memory["Memory Access (Group: memory)"]
    CPI --> Sync["Synchronization (Group: synchronize)"]
    CPI --> DVFS["DVFS Transition"]
    CPI --> Imbalance["Imbalance/Idle"]

    Compute --> Base["Base (Base)"]
    Compute --> Issue["Issue Width (Issue)"]
    Compute --> RS["RS Full (RSFull)"]
    Compute --> Depend["Dependency Stalls (PathInt, PathFP)"]
    Compute --> Serial["Serialization (Serialization)"]

    Memory --> ITLB["I-TLB Misses (ITLBMiss)"]
    Memory --> DTLB["D-TLB Misses (DTLBMiss)"]
    Memory --> IFetch["Instruction Fetch (DataCacheL1I, etc)"]
    Memory --> MemHier["Memory Hierarchy"]

    MemHier --> L1["L1 Cache (DataCacheL1)"]
    MemHier --> L2["L2 Cache (DataCacheL2)"]
    MemHier --> L3["L3 Cache (DataCacheL3)"]
    MemHier --> DRAM["DRAM Access (DataCachedram)"]

    Sync --> Futex["Futex (SyncFutex)"]
    Sync --> Mutex["Mutex (SyncPthreadMutex)"]
    Sync --> Barrier["Barrier (SyncPthreadBarrier)"]
```

Sources: [tools/cpistack_items.py:3-101](), [tools/cpistack_items.py:104-121](), [tools/cpistack_data.py:72-91]()

## Implementation Architecture

The CPI stack analysis in Sniper is implemented through several Python modules that work together to collect, process, and visualize the data.

### Data Flow and Class Interactions

```mermaid
flowchart LR
    Stats["sim.stats / sniper_lib"]
    Stats --> CpiData["CpiData (cpistack_data.py)"]
    CpiData --> CpiResults["CpiResults (cpistack_results.py)"]
    
    CpiItems["CpiItems (cpistack_items.py)"]
    CpiItems --> CpiResults
    
    CpiResults --> OutputText["output_cpistack_text()"]
    CpiResults --> OutputTable["output_cpistack_table()"]
    CpiResults --> OutputGnuplot["output_cpistack_gnuplot()"]
    
    OutputGnuplot --> GnuplotLib["gnuplot.py\nmake_stacked_bargraph()"]
```

Sources: [tools/cpistack.py:15-32](), [tools/cpistack_data.py:5-12](), [tools/cpistack_results.py:3-7]()

## Key Classes and Modules

### CpiData (`tools/cpistack_data.py`)
Collects raw statistical data from Sniper's simulation results. It parses the `.cpi` statistics from the stats database and performs critical path accounting.
- **Critical Path Accounting**: It maps internal interval timer contributors (e.g., `interval_timer.cpContr_load_l1`) to CPI stack items (e.g., `DataCacheL1`).
- **Scaling**: It adjusts cycles based on frequency scales (`fs_to_cycles_cores`) to handle DVFS-enabled simulations.

Sources: [tools/cpistack_data.py:5-12](), [tools/cpistack_data.py:72-91](), [tools/cpistack_data.py:113-123]()

### CpiItems (`tools/cpistack_items.py`)
Defines the hierarchical structure of the CPI stack components. 
- **`build_itemlist`**: Contains the mapping of descriptive names to raw stat keys.
- **`build_grouplist`**: Defines the top-level groups (compute, branch, memory, synchronize) and their base colors.
- **Simplification**: Supports `compact_by_group()` to collapse the stack into the four main categories.

Sources: [tools/cpistack_items.py:3-101](), [tools/cpistack_items.py:104-121](), [tools/cpistack_items.py:134-154]()

### CpiResults (`tools/cpistack_results.py`)
Processes the `CpiData` using the `CpiItems` descriptor.
- **`get_data(metric)`**: Normalizes the raw cycle counts into the requested metric:
    - `cpi`: `value / instruction_count`.
    - `time`: `value / max_cycles`.
    - `abstime`: Converts cycles to seconds using `cycles_scale` and `fastforward_scale`.

Sources: [tools/cpistack_results.py:3-7](), [tools/cpistack_results.py:20-33]()

## Using CPI Stack Analysis

### Command-Line Interface
The `tools/cpistack.py` script is the primary entry point.

```bash
$ ./tools/cpistack.py -d <resultsdir> [options]
```

**Key Options:**
- `-d <resultsdir>`: Directory containing simulation results (default: `.`).
- `--cpi` / `--time` / `--abstime`: Choose the normalization metric.
- `--simplified`: Collapses items into high-level groups (Compute, Branch, Memory, Sync).
- `--no-collapse`: Prevents small contributors from being merged into "Other".
- `--aggregate`: Aggregates data across all cores into a single stack.
- `--partial <from>:<to>`: Analyze a specific section of the simulation (e.g., `roi-begin:roi-end`).

Sources: [tools/cpistack.py:123-180]()

### Visualization with Gnuplot
The `output_cpistack_gnuplot` function uses the `gnuplot.py` utility to generate stacked bar graphs. It assigns colors based on the groups defined in `CpiItems`.

```mermaid
flowchart TD
    subgraph "gnuplot.py (make_stacked_bargraph)"
        Header["Set terminal & styles"]
        Cmd["Build 'plot' command string"]
        Data["Format data rows for '-'"]
        Exec["subprocess.Popen('gnuplot')"]
    end
    Header --> Cmd --> Data --> Exec
```

Sources: [tools/cpistack.py:90-96](), [tools/gnuplot.py:3-54]()

## Integration with Core Models
CPI stack analysis relies on the **Interval Simulation** model. If the simulation did not use an interval core model, the script will raise a `ValueError` because no `.cpi` data will be found in the statistics.

Sources: [tools/cpistack_data.py:54-55](), [tools/gen_simout.py:35-50]()

## Related Tools
- **gen_simout.py**: Provides a high-level summary of instructions, IPC, and cache miss rates, which complements the detailed breakdown of the CPI stack.
- **bottlegraph.py**: Generates "bottle graphs" to visualize parallelism and thread runtimes, often used alongside CPI stacks to understand multi-threaded scaling.

Sources: [tools/gen_simout.py:6-71](), [tools/bottlegraph.py:14-30]()

---

# Page: Power and Energy Estimation

# Power and Energy Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/energystats.py](scripts/energystats.py)
- [scripts/periodic-stats.py](scripts/periodic-stats.py)
- [scripts/periodicins-stats.py](scripts/periodicins-stats.py)
- [scripts/powertrace.py](scripts/powertrace.py)
- [scripts/sim/util.py](scripts/sim/util.py)
- [tools/buildstack.py](tools/buildstack.py)
- [tools/dumpstats.py](tools/dumpstats.py)
- [tools/gen_topology.py](tools/gen_topology.py)
- [tools/mcpat.py](tools/mcpat.py)
- [tools/sniper_config.py](tools/sniper_config.py)
- [tools/sniper_lib.py](tools/sniper_lib.py)
- [tools/sniper_stats.py](tools/sniper_stats.py)
- [tools/sniper_stats_compat.py](tools/sniper_stats_compat.py)
- [tools/sniper_stats_db.py](tools/sniper_stats_db.py)
- [tools/sniper_stats_jobid.py](tools/sniper_stats_jobid.py)
- [tools/sniper_stats_sqlite.py](tools/sniper_stats_sqlite.py)

</details>



This page documents Sniper's power and energy estimation capabilities, explaining how the simulator integrates with McPAT (Multi-Core Power, Area, and Timing) to provide detailed power and energy consumption analyses of simulated systems. For information about visualizing these results, see [Visualization Tools](#5.3).

## Overview

Sniper provides two main approaches to power and energy estimation:

1.  **Post-simulation analysis**: Running McPAT on completed simulation results using the `mcpat.py` tool.
2.  **Runtime estimation**: Using the `energystats.py` script to calculate power and energy metrics during simulation via Python hooks.

Both approaches use the same underlying McPAT integration, but serve different use cases depending on whether you need real-time energy statistics or final power analysis.

```mermaid
flowchart TD
    Simulation["Sniper Simulation"] --> |"Performance Statistics"| McPATInterface["McPAT Interface (mcpat.py)"]
    McPATInterface --> |"XML Configuration"| McPATBinary["McPAT Binary (mcpat-1.0.cache)"]
    McPATBinary --> |"Power Estimates"| PowerProcessing["Power Processing"]
    PowerProcessing --> |"Power Stack"| Visualization["Visualization (viz.py)"]
    PowerProcessing --> |"Energy Statistics"| Statistics["Simulation Statistics (sim.stats.sqlite3)"]
    
    Config["Configuration Parameters\n- technology_node\n- vdd\n- DRAM config"] --> McPATInterface
    
    subgraph "Runtime Estimation (energystats.py)"
      PeriodicUpdate["Periodic Updates (sim.util.Every)"] --> PartialMcPAT["Partial McPAT Run"]
      PartialMcPAT --> EnergyAccumulation["Energy Accumulation"]
    end
```

Sources: [tools/mcpat.py:1-43](), [scripts/energystats.py:1-9]()

## McPAT Integration Architecture

Sniper interfaces with McPAT through a Python-based integration layer that converts Sniper's statistics to McPAT's input format, executes McPAT, and processes the results.

```mermaid
flowchart LR
    SniperStats["Sniper Statistics\n(performance counters)"] --> StatsConverter["edit_XML()\nConverter"]
    StatsConverter --> |"XML Input"| McPAT["McPAT Binary"]
    McPAT --> |"Power Components"| PowerProcessor["power_dat\nDictionary"]
    PowerProcessor --> PowerBreakdown["Component-level\nPower Breakdown"]
    
    Config["Sniper Configuration"] --> StatsConverter
    DRAM["DRAM Statistics"] --> DRAMPower["compute_dram_power()\nCalculator"]
    DRAMPower --> PowerBreakdown
```

Sources: [tools/mcpat.py:80-101](), [tools/mcpat.py:135-191]()

### Key Components and Workflow

1.  **Statistics Collection**: During simulation, Sniper collects detailed statistics about core activity, cache accesses, and memory operations.
2.  **XML Generation**: The `edit_XML()` function in `mcpat.py` converts these statistics into McPAT's XML input format. This includes translating Sniper's performance model parameters (e.g., ROB size, fetch width) into McPAT-compatible values.
3.  **McPAT Execution**: The `mcpat_run()` function executes the McPAT binary (typically `mcpat-1.0.cache`) with the generated XML. It ensures the environment is set up with the correct `LD_LIBRARY_PATH` [tools/mcpat.py:98-101]().
4.  **Results Processing**: Power data is parsed from McPAT's text output into a Python dictionary (`power_dat`). This includes Subthreshold Leakage, Gate Leakage, and Runtime Dynamic power [tools/mcpat.py:146-191]().
5.  **DRAM Power Modeling**: DRAM power is calculated separately using `compute_dram_power()` based on memory access counts (reads/writes) and static power constants [tools/mcpat.py:43-67]().

### Power Component Categories

The power is categorized into a hierarchy of items used for stack analysis:

| Component | McPAT Mapping / Description |
| :--- | :--- |
| **core** | Base core power excluding caches [tools/mcpat.py:105]() |
| **ifetch** | Instruction Fetch Unit / Instruction Cache [tools/mcpat.py:106]() |
| **alu** | Arithmetic Logic Units (Complex, Int, FP) [tools/mcpat.py:107-109]() |
| **mem** | Load Store Unit / Data Cache [tools/mcpat.py:110]() |
| **icache / dcache** | L1 instruction and data caches [tools/mcpat.py:113-114]() |
| **l2 / l3** | Shared or private lower-level caches [tools/mcpat.py:115-116]() |
| **noc** | Network-on-Chip (Interconnect) [tools/mcpat.py:118]() |
| **dram** | Main memory power (Dynamic + Static) [tools/mcpat.py:119]() |

Sources: [tools/mcpat.py:103-120]()

## Runtime Energy Estimation

The `energystats.py` script enables runtime power and energy estimation, making energy statistics available as standard simulation counters.

### Working Principles

`EnergyStats` uses the Sniper Python API to register hooks and statistics. It performs "mini-simulations" of McPAT at specified intervals to update the power model based on recent activity.

```mermaid
sequenceDiagram
    participant Simulation as "Sniper Simulation"
    participant EnergyStats as "EnergyStats (scripts/energystats.py)"
    participant Stats as "sim.stats"
    participant McPAT as "mcpat.py"
    
    Note over Simulation,EnergyStats: Initialization
    EnergyStats->>Stats: register('core', core, 'energy-static', self.get_stat)
    
    Note over Simulation,EnergyStats: During Simulation
    Simulation->>EnergyStats: periodic(time) callback
    EnergyStats->>Stats: write('energystats-tempA')
    EnergyStats->>McPAT: run_power(name_last, current)
    McPAT-->>EnergyStats: return power_dat
    EnergyStats->>EnergyStats: update_energy()
    Note right of EnergyStats: energy += power * time_delta
    
    Note over Simulation,Stats: Statistics Access
    Simulation->>Stats: snapshot write
    Stats->>EnergyStats: get_stat()
    EnergyStats-->>Stats: return accumulated Joules
```

Sources: [scripts/energystats.py:36-60](), [scripts/energystats.py:72-95]()

### Usage and Integration

To enable runtime energy statistics, include the script in the simulation command:
`./run-sniper -s energystats[:interval_ns]`

By default, it updates power every 1ms (1,000,000 ns) [scripts/energystats.py:38](). It registers statistics for `core`, `L1-I`, `L1-D`, `L2`, `processor`, and `dram` for both `energy-static` and `energy-dynamic` [scripts/energystats.py:48-59]().

### DVFS Support

The `energystats.py` script supports Dynamic Voltage and Frequency Scaling (DVFS). It maintains a `dvfs_table` (e.g., for 22nm or 45nm) to map current core frequencies to voltages (`vdd`) [scripts/energystats.py:14-22](). When `update()` is called, it generates a temporary configuration file with the current frequencies and voltages for McPAT to ensure accurate power scaling [scripts/energystats.py:127-140]().

## Post-simulation Power Analysis

The `mcpat.py` tool is the primary interface for post-simulation analysis.

### Execution Flow
1.  **Results Retrieval**: Uses `sniper_lib.get_results()` to fetch statistics from the results directory [tools/mcpat.py:130]().
2.  **XML Modification**: Calls `edit_XML()` which uses `SniperStats` to read specific snapshots (e.g., `roi-begin` and `roi-end`) [tools/mcpat.py:135]().
3.  **McPAT Run**: Executes the binary and redirects output to a `.txt` file [tools/mcpat.py:140]().
4.  **Parsing**: Reads the McPAT text output, splitting by component markers (e.g., `*` characters) and extracting values using regex [tools/mcpat.py:146-179]().

### Post-Processing Scripts
-   **`powertrace.py`**: A hook-based script that periodically triggers statistics writes to create a time-series of power data [scripts/powertrace.py]().
-   **`periodic-stats.py`**: Writes standard snapshots at fixed intervals, which can later be analyzed by `mcpat.py --partial` [scripts/periodic-stats.py:11-42]().

## DRAM Power Modeling

DRAM power calculation is handled in `compute_dram_power`. It distinguishes between 3D-stacked DRAM and standard off-chip DIMMs.

-   **Static Power**: Includes `DRAM_POWER_STATIC` plus interface power (TSV for 3D, Off-chip for standard) [tools/mcpat.py:61-64]().
-   **Dynamic Power**: Calculated based on read/write duty cycles (`read_dc`, `write_dc`) derived from simulation time and access counts [tools/mcpat.py:58-60]().
-   **Configuration**: Respects parameters like `perf_model/dram/num_controllers`, `chips_per_dimm`, and `dimms_per_controller` [tools/mcpat.py:44-50]().

Sources: [tools/mcpat.py:10-22](), [tools/mcpat.py:43-67]()

## Configuration Options

| Option | Section | Description |
| :--- | :--- | :--- |
| `technology_node` | `[power]` | Technology node in nm (e.g., 22, 45) [scripts/energystats.py:40]() |
| `vdd` | `[power]` | Supply voltage. Can be an array for heterogeneous cores [scripts/energystats.py:136]() |
| `3d_dram` | `[power]` | Boolean to enable 3D DRAM interface power modeling [tools/mcpat.py:52]() |
| `num_controllers` | `[perf_model/dram]` | Number of DRAM controllers [tools/mcpat.py:44]() |

Sources: [tools/mcpat.py:44-55](), [scripts/energystats.py:127-140]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/viz/aso.py](tools/viz/aso.py)
- [tools/viz/asohelper.py](tools/viz/asohelper.py)
- [tools/viz/asomodules.py](tools/viz/asomodules.py)
- [tools/viz/css/visualization.css](tools/viz/css/visualization.css)
- [tools/viz/functionbased.py](tools/viz/functionbased.py)
- [tools/viz/functionparser.py](tools/viz/functionparser.py)
- [tools/viz/images/sniperlogo.png](tools/viz/images/sniperlogo.png)
- [tools/viz/index.html](tools/viz/index.html)
- [tools/viz/level2.py](tools/viz/level2.py)
- [tools/viz/level3.py](tools/viz/level3.py)
- [tools/viz/levels/level2/cyclestacks.html](tools/viz/levels/level2/cyclestacks.html)
- [tools/viz/levels/level2/mcpatviz.html](tools/viz/levels/level2/mcpatviz.html)
- [tools/viz/levels/level3/level3.html](tools/viz/levels/level3/level3.html)
- [tools/viz/levels/topology/topology.html](tools/viz/levels/topology/topology.html)
- [tools/viz/rickshaw/src/css/extensions.css](tools/viz/rickshaw/src/css/extensions.css)
- [tools/viz/scripts/header.js](tools/viz/scripts/header.js)
- [tools/viz/topology.py](tools/viz/topology.py)
- [tools/viz/viz.py](tools/viz/viz.py)

</details>



This page documents the visualization tools included with the Sniper simulator. These tools convert raw simulation results into interactive web-based visualizations that help users understand program performance, power consumption, and system behavior.

## Visualization Framework Overview

The Sniper visualization framework consists of several Python scripts that process simulation results and generate JSON data files. These files are then visualized in a web browser using HTML, CSS, and JavaScript (primarily using the Rickshaw charting library and D3.js).

The main entry point is `viz.py`, which coordinates the generation of different "levels" or types of visualizations [tools/viz/viz.py:1-6]().

```mermaid
graph TD
    subgraph "Python Data Processing"
        viz["viz.py (Main Generator)"]
        l1["level1.py (Basic Stats)"]
        l2["level2.py (Time-Series)"]
        l3["level3.py (3D IPC)"]
        topo["topology.py (Topology)"]
        aso["functionbased.py (ASO)"]
        
        viz --> l1
        viz --> l2
        viz --> l3
        viz --> topo
        viz --> aso
    end

    subgraph "Data Storage"
        JSON["JSON Data Files"]
        l1 --> JSON
        l2 --> JSON
        l3 --> JSON
        topo --> JSON
        aso --> JSON
    end

    subgraph "Browser Frontend"
        Index["index.html"]
        Header["header.js"]
        Rickshaw["Rickshaw / D3.js"]
        WebGL["WebGL (SurfacePlot.js)"]
        
        JSON --> Rickshaw
        JSON --> WebGL
        Index --> Header
    end
```
Sources: [tools/viz/viz.py:144-150](), [tools/viz/scripts/header.js:1-38]()

## Main Visualization Components

### Level 2: Time-Series CPI and Power
The `level2.py` script generates time-series data for CPI stacks and power metrics [tools/viz/level2.py:1-20](). It can collect data using two methods:
1.  **Fixed Instruction Counts (FIC)**: Intervals are grouped based on instruction counts to provide a stable basis for comparison [tools/viz/level2.py:91-183]().
2.  **Fixed Cycle Counts (FCC)**: Intervals are based on simulation cycles [tools/viz/level2.py:185-200]().

The script utilizes `cpistack_compute` to calculate the breakdown of cycles [tools/viz/level2.py:114-123]().

**Visualization Features:**
*   **Cycle Stacks**: Interactive area charts showing CPI components over time [tools/viz/levels/level2/cyclestacks.html:88-128]().
*   **McPAT Integration**: If enabled via `--mcpat`, it generates power (W), energy (J), and energy percentage (%) plots [tools/viz/levels/level2/mcpatviz.html:84-112]().

Sources: [tools/viz/level2.py:24-158](), [tools/viz/levels/level2/cyclestacks.html:99-110]()

### Level 3: 3D IPC Visualization
The `level3.py` script generates a 3D surface plot representing Instructions Per Cycle (IPC) across all cores over the simulation timeline [tools/viz/level3.py:18-80]().

*   **Data Flow**: It iterates through periodic snapshots and calls `cpistack.cpistack_compute` with `aggregate = False` to get per-core IPC [tools/viz/level3.py:36-53]().
*   **Rendering**: The frontend uses `SurfacePlot.js` and WebGL to render an interactive 3D mesh where the X-axis is time, the Y-axis is the core ID, and the Z-axis is the IPC value [tools/viz/levels/level3/level3.html:14-18](), [tools/viz/levels/level3/level3.html:159-170]().

Sources: [tools/viz/level3.py:49-53](), [tools/viz/levels/level3/level3.html:164-168]()

### Automatic Suggestions for Optimization (ASO)
The ASO tool provides function-level analysis and suggests code optimizations based on simulation bottlenecks. This is handled by `functionbased.py` [tools/viz/functionbased.py:1-15]().

```mermaid
classDiagram
    class functionparser {
        +parseFunctions(inputfile)
        +cppfilt(name)
    }
    class asomodules {
        +ILPModule(function, config)
        +BranchModule(function)
        +VectorizationModule(function)
        +MemoryModule(function)
    }
    class aso {
        +runModules(functions, config)
        +getTopOptimizations()
    }
    class functionbased {
        +createJSONData()
        +getOptimizationInfo()
    }

    functionbased ..> functionparser : Uses
    functionbased ..> aso : Orchestrates
    aso ..> asomodules : Executes
```

**ASO Modules and Analysis:**
*   **Data Source**: Parses `rtntrace` files to extract function-level statistics including instruction counts, L3 misses, and cycle breakdowns [tools/viz/functionparser.py:22-95]().
*   **Optimization Modules**: `asomodules.py` contains logic to "simulate" the impact of optimizations like ILP (Instruction Level Parallelism), Branch Predictor improvements, and Vectorization [tools/viz/asomodules.py:14-120]().
*   **Roofline Model**: Calculates peak floating-point performance and memory bandwidth to plot functions on a roofline chart [tools/viz/functionbased.py:67-82](), [tools/viz/functionbased.py:127-150]().

Sources: [tools/viz/aso.py:19-29](), [tools/viz/functionbased.py:53-64]()

## Data Generation Pipeline

The `viz.py` script manages the workflow. It first validates the results directory and identifies periodic snapshots [tools/viz/viz.py:99-108]().

| Level | Script | Output Files |
| :--- | :--- | :--- |
| **1** | `level1.py` | Basic simulation summary (JSON) |
| **2** | `level2.py` | `*-ipc.json`, `*-cpific.json`, `mcpat.json` |
| **3** | `level3.py` | `ipcvalues.json`, `ipcvalues.txt` |
| **topo** | `topology.py` | `topology.json` |
| **aso** | `functionbased.py` | `iptstats.json`, `roofline.json` |

Sources: [tools/viz/viz.py:144-149](), [tools/viz/level3.py:63-70]()

## Usage

Generate visualizations using the following command:
```bash
./tools/viz/viz.py -d <sim_results_dir> -o <output_dir> [options]
```

**Key Options:**
*   `-n <num>`: Set the number of intervals to visualize (default 1000) [tools/viz/viz.py:25]().
*   `--mcpat`: Include power/energy plots (requires McPAT results) [tools/viz/viz.py:51-52]().
*   `--level <1,2,3,topo,profile,aso>`: Select specific visualization levels [tools/viz/viz.py:59-64]().
*   `-j <jobid>`: Automatically download results from a cluster job (internal tool dependent) [tools/viz/viz.py:72-90]().

The script copies a static web environment (Rickshaw, CSS, JS) to the output directory and generates an `index.html` [tools/viz/viz.py:169-175]().

Sources: [tools/viz/viz.py:24-35](), [tools/viz/scripts/header.js:19-26]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/misc/progress.cc](common/misc/progress.cc)
- [common/misc/progress.h](common/misc/progress.h)
- [common/scheduler/scheduler_dynamic.cc](common/scheduler/scheduler_dynamic.cc)
- [common/scheduler/scheduler_dynamic.h](common/scheduler/scheduler_dynamic.h)
- [common/scripting/hooks_py.cc](common/scripting/hooks_py.cc)
- [common/scripting/hooks_py.h](common/scripting/hooks_py.h)
- [common/scripting/py_control.cc](common/scripting/py_control.cc)
- [common/scripting/py_hooks.cc](common/scripting/py_hooks.cc)
- [common/scripting/py_mem.cc](common/scripting/py_mem.cc)
- [common/scripting/py_thread.cc](common/scripting/py_thread.cc)
- [common/system/hooks_manager.cc](common/system/hooks_manager.cc)
- [common/system/hooks_manager.h](common/system/hooks_manager.h)
- [common/system/hooks_manager_init.cc](common/system/hooks_manager_init.cc)
- [common/system/magic_server.h](common/system/magic_server.h)
- [scripts/sim/__init__.py](scripts/sim/__init__.py)
- [scripts/stop-by-icount.py](scripts/stop-by-icount.py)
- [scripts/stop-by-time.py](scripts/stop-by-time.py)

</details>



This page covers advanced features and extension mechanisms for power users and developers of the Sniper multi-core simulator. It provides an overview of Python integration, configuration options, and guidelines for extending Sniper's functionality, including specialized features like sampling and multi-ISA support.

## Python Integration and Hooks System

Sniper provides a powerful Python integration system that allows users to extend simulator functionality without modifying the C++ codebase. This is primarily achieved through the hooks system, which allows Python callbacks to be registered for specific simulation events.

### Hook System Architecture

The hook system defines various event types that occur during simulation, such as simulation start/end, thread creation, or periodic time intervals. The `HooksManager` class maintains a registry of these callbacks and executes them when events occur [common/system/hooks_manager.h:56-105]().

```mermaid
flowchart TD
    subgraph "C++ Simulator Core"
        HM["HooksManager"]
        HTEnum["HookType::hook_type_t\n(enum in hooks_manager.h)"]
        HTEnum --> HM
        SimEvents["Simulation Events\n(Thread, ROI, Syscall)"]
        SimEvents --> |"callHooks()"| HM
    end
    
    subgraph "Python Integration (HooksPy)"
        PH["py_hooks.cc / hooks_py.cc"]
        SimMod["sim module API\n(sim_config, sim_stats, etc.)"]
        PH --> |"registerHook()"| HM
    end
    
    subgraph "User Python Scripts"
        UserScript["User Script (.py)"]
        UserScript --> |"import sim"| SimMod
        UserScript --> |"sim.util.register()"| PH
    end

    HM -.-> |"callback to Python"| PH
    PH -.-> |"execute"| UserScript
```
Sources: [common/system/hooks_manager.h:11-105](), [common/scripting/hooks_py.cc:132-144](), [common/scripting/py_hooks.cc:43-179]()

### Available Hook Types and Modules

The `sim` Python module provides access to several sub-modules for controlling the simulation [scripts/sim/__init__.py:1-9]():
*   `sim_config`: Access simulation configuration parameters.
*   `sim_stats`: Query simulation statistics from the SQLite database [scripts/sim/__init__.py:11-12]().
*   `sim_control`: Control simulation state (ROI, instrumentation mode, abort) [common/scripting/py_control.cc:64-70]().
*   `sim_hooks`: Interface for registering event callbacks.
*   `sim_thread`: Query thread-specific information and set affinities [common/scripting/py_thread.cc:139-145]().

For details on the API and example scripts for DVFS or energy modeling, see [Python Integration and Hooks](#6.1).

## Advanced Configuration Options

Sniper uses a comprehensive configuration system based on `.cfg` files. The `base.cfg` file serves as the foundation, which can be overridden by specific architecture or application configurations.

### Configuration Hierarchy and Schedulers

Configuration options are organized by subsystem. A critical area for advanced users is the thread scheduler, which determines how application threads are mapped to simulated cores [common/scheduler/scheduler.cc:13-29]().

| Scheduler Category | Key Class | Purpose |
|--------------------|-----------|---------|
| **Static** | `SchedulerStatic` | Fixed mapping based on `core_mask`. |
| **Pinned** | `SchedulerPinned` | Threads pinned to cores with time-sharing (quantum-based). |
| **Dynamic** | `SchedulerDynamic` | Base class for schedulers that react to periodic events or thread stalls [common/scheduler/scheduler_dynamic.h:9-65](). |
| **Roaming** | `SchedulerRoaming` | Allows threads to migrate between cores during execution. |

For a comprehensive reference of cache parameters, performance model selections (ROB vs. Interval), and heterogeneous core setups, see [Configuration Options](#6.2).

## Building and Extending Sniper

For developers looking to modify Sniper, the simulator provides several extension points, from adding new performance models to supporting new ISAs.

### Extending with Custom Models

Developers can extend Sniper by implementing new C++ classes and registering them in the factory methods. For example, a custom scheduler would inherit from `Scheduler` or `SchedulerDynamic` and register its hooks for events like `HOOK_PERIODIC` [common/scheduler/scheduler_dynamic.cc:11-15]().

### Multi-ISA and Sampling Support

Sniper includes advanced features for modern research needs:
*   **RISC-V Support**: Integration for simulating RISC-V binaries.
*   **PacSim Sampling**: A methodology for accelerated simulation through sampling.
*   **DynamoRIO Frontend**: An alternative to the Pin frontend for instruction flow capture.

### Build System Overview

The build system is managed by a root `Makefile` that coordinates the compilation of the core simulator, the SIFT trace infrastructure, and various frontends [Makefile:1-333]().

```mermaid
graph LR
    subgraph "Build Targets"
        SN["sniper (executable)"]
        LC["libcarbon_sim.a"]
        LS["libsift.a"]
    end

    subgraph "Source Components"
        Common["common/"]
        Sift["sift/"]
        Standalone["standalone/"]
    end

    Common --> LC
    Sift --> LS
    LC --> SN
    LS --> SN
    Standalone --> SN
```
Sources: [Makefile:1-35](), [common/Makefile:1-10](), [standalone/Makefile:1-20]()

For detailed guides on adding performance models, fault injection, and the decoder library for multi-ISA support, see [Building and Extending Sniper](#6.3).

## Specialized Control Scripts

Sniper includes several Python scripts that demonstrate advanced control of the simulation flow. For instance, `stop-by-icount.py` allows users to automatically end the Region of Interest (ROI) after a specific instruction count is reached [scripts/stop-by-icount.py:1-6]().

```mermaid
sequenceDiagram
    participant App as Application
    participant MS as MagicServer
    participant Py as stop-by-icount.py
    participant Ctrl as sim_control

    App->>MS: Magic Marker (ROI Begin)
    MS->>Py: hook_roi_begin()
    Py->>Py: Start counting instructions
    Note over Py: Periodic check (EveryIns)
    Py->>Ctrl: set_roi(False)
    Py->>Ctrl: abort()
    Ctrl->>MS: setPerformance(false)
```
Sources: [scripts/stop-by-icount.py:83-108](), [common/scripting/py_control.cc:7-17](), [common/misc/progress.cc:40-73]()

For more information on these utilities, refer to the [Analysis Tools](#5) and [Python Integration and Hooks](#6.1) sections.

---

# Page: Python Integration and Hooks

# Python Integration and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/misc/progress.cc](common/misc/progress.cc)
- [common/misc/progress.h](common/misc/progress.h)
- [common/scheduler/scheduler_dynamic.cc](common/scheduler/scheduler_dynamic.cc)
- [common/scheduler/scheduler_dynamic.h](common/scheduler/scheduler_dynamic.h)
- [common/scripting/hooks_py.cc](common/scripting/hooks_py.cc)
- [common/scripting/hooks_py.h](common/scripting/hooks_py.h)
- [common/scripting/py_control.cc](common/scripting/py_control.cc)
- [common/scripting/py_hooks.cc](common/scripting/py_hooks.cc)
- [common/scripting/py_mem.cc](common/scripting/py_mem.cc)
- [common/scripting/py_thread.cc](common/scripting/py_thread.cc)
- [common/system/hooks_manager.cc](common/system/hooks_manager.cc)
- [common/system/hooks_manager.h](common/system/hooks_manager.h)
- [common/system/hooks_manager_init.cc](common/system/hooks_manager_init.cc)
- [common/system/magic_server.h](common/system/magic_server.h)
- [pacsim.py](pacsim.py)
- [pacsimscripts/__init__.py](pacsimscripts/__init__.py)
- [pacsimscripts/dumpstats.py](pacsimscripts/dumpstats.py)
- [pacsimscripts/mtng_dump.py](pacsimscripts/mtng_dump.py)
- [pacsimscripts/mtng_dumpjson.py](pacsimscripts/mtng_dumpjson.py)
- [pacsimscripts/mtng_dumpstats.py](pacsimscripts/mtng_dumpstats.py)
- [pacsimscripts/my_utils.py](pacsimscripts/my_utils.py)
- [pacsimscripts/toolset.py](pacsimscripts/toolset.py)
- [scripts/energystats.py](scripts/energystats.py)
- [scripts/periodic-stats.py](scripts/periodic-stats.py)
- [scripts/periodicins-stats.py](scripts/periodicins-stats.py)
- [scripts/powertrace.py](scripts/powertrace.py)
- [scripts/sim/__init__.py](scripts/sim/__init__.py)
- [scripts/sim/util.py](scripts/sim/util.py)
- [scripts/stop-by-icount.py](scripts/stop-by-icount.py)
- [scripts/stop-by-time.py](scripts/stop-by-time.py)
- [scripts/syscall_strings.py](scripts/syscall_strings.py)
- [scripts/syscalls.py](scripts/syscalls.py)
- [tools/gen_syscall_strings.py](tools/gen_syscall_strings.py)

</details>



This page documents Sniper's Python integration system, which allows users to extend simulator functionality, monitor simulation progress, and analyze results through Python scripts. The Python integration provides interfaces to register callbacks for simulator events (hooks) and access simulation statistics.

## Overview

Sniper's Python integration consists of several key components:

1. Native C++ modules exposed to Python through the Python C API.
2. A hooks system for registering Python callbacks that respond to simulator events.
3. Statistics access and manipulation capabilities.
4. Script registration mechanisms for implementing custom behaviors.

The integration allows users to customize simulation behavior without modifying Sniper's core C++ code.

## Python Module Architecture

Sniper embeds a Python interpreter and exposes functionality through several internal modules. The initialization happens in `HooksPy::init()` [common/scripting/hooks_py.cc:9-63](), where it sets up the virtual environment and appends the following modules to the `inittab` [common/scripting/hooks_py.cc:135-142]():

*   `sim_config`: Access to configuration parameters.
*   `sim_stats`: Interface for statistics collection and retrieval.
*   `sim_hooks`: Interface for the hooks system.
*   `sim_dvfs`: Control over Dynamic Voltage and Frequency Scaling.
*   `sim_control`: General simulation control (ROI, abort, etc.).
*   `sim_mem`: Direct memory access from scripts.
*   `sim_thread`: Thread management interface.

The high-level interaction between the C++ core and Python scripts is illustrated below:

```mermaid
graph TD
    subgraph "Code Entity Space (C++)"
        A["Simulator (C++ Core)"]
        E["HooksManager"]
        F["StatsManager"]
        G["HooksPy (Embedding Engine)"]
    end

    subgraph "Python Integration Space"
        B["Python C API Bindings"]
        C1["sim_hooks module"]
        C2["sim_stats module"]
        C3["sim_control module"]
    end

    subgraph "User Space"
        D["User Python Scripts"]
    end

    A --> G
    G --> B
    B --> C1
    B --> C2
    B --> C3
    C1 --> D
    C2 --> D
    C3 --> D
    E -.->|triggers| G
    F -.->|provides data| C2
```
Sources: [common/scripting/hooks_py.cc:132-144](), [common/scripting/py_hooks.cc:1-10](), [scripts/sim/__init__.py:1-9]()

### sim_hooks Module
Provides access to the `HooksManager`. It allows scripts to register functions to specific `HookType` enums. Key functions include:
*   `register(hook_type, callback)`: Registers a Python function for a specific event [common/scripting/py_hooks.cc:245-257]().

### sim_stats Module
Interface for Sniper's statistics database and real-time metrics.
*   `get(object, index, metric)`: Retrieves a specific statistic value [common/scripting/py_stats.cc:13-30]().
*   `write(prefix)`: Triggers a statistics snapshot write to the SQLite database [common/scripting/py_stats.cc:116-127]().
*   `register(object, index, metric, callback)`: Registers a Python function as a source for a statistic [common/scripting/py_stats.cc:129-151]().

## Hooks System

The hooks system is the primary mechanism for extending Sniper. When specific events occur in the C++ core, the `HooksManager` iterates through registered callbacks.

### Hook Types
Defined in `common/system/hooks_manager.h`, these types cover the entire simulation lifecycle:

| Hook Type | Description | Argument Passed to Python |
| :--- | :--- | :--- |
| `HOOK_PERIODIC` | Barrier reached (time-based) | `current_time` (fs) |
| `HOOK_PERIODIC_INS` | Instruction-count based callback | `icount` |
| `HOOK_SIM_START` / `END` | Simulation lifecycle events | None |
| `HOOK_ROI_BEGIN` / `END` | Region of Interest boundaries | None |
| `HOOK_MAGIC_USER` | Application calls `SimUser()` | `core`, `arg` |
| `HOOK_PRE_STAT_WRITE` | Before stats are committed to DB | `prefix` string |
| `HOOK_SYSCALL_ENTER` | System call entry | `thread_id`, `core_id`, `time`, `syscall_number`, `args` |

Sources: [common/system/hooks_manager.h:14-41](), [common/scripting/py_hooks.cc:155-179]()

### Hook Execution Data Flow
The data flow from a C++ event to a Python callback involves argument conversion and Global Interpreter Lock (GIL) management:

```mermaid
graph TD
    subgraph "C++ Core"
        Event["Simulator Event (e.g. HOOK_SYSCALL_ENTER)"]
        Mgr["HooksManager::callHooks"]
    end

    subgraph "py_hooks.cc (Translation Layer)"
        Wrapper["hookCallbackSyscallEnter"]
        Convert["Py_BuildValue (converts C structs to PyObjects)"]
        Call["HooksPy::callPythonFunction"]
    end

    subgraph "Python VM"
        GIL["PyGILState_Ensure"]
        PyFunc["User Python Callback"]
    end

    Event --> Mgr
    Mgr --> Wrapper
    Wrapper --> GIL
    GIL --> Convert
    Convert --> Call
    Call --> PyFunc
```
Sources: [common/scripting/py_hooks.cc:155-166](), [common/system/hooks_manager.cc:43-59]()

## Python API and Utility Classes

Sniper provides a `sim.util` module to simplify common tasks like periodic updates and statistics delta tracking.

### sim.util.Every and EveryIns
These classes allow scripts to run callbacks at fixed intervals of time or instructions.
*   `sim.util.Every(interval_ns, callback)`: Uses `HOOK_PERIODIC` [scripts/sim/util.py:133-168]().
*   `sim.util.EveryIns(interval_ins, callback)`: Uses `HOOK_PERIODIC_INS` [scripts/sim/util.py:170-196]().

### sim.util.StatsDelta
A helper to calculate the difference in statistics between two points in time, useful for calculating IPC or power over an interval [scripts/sim/util.py:75-131]().

## Example Scripts

### Energy Stats and McPAT Integration
The `energystats.py` script demonstrates a complex use of hooks. It registers a `HOOK_PRE_STAT_WRITE` callback to run McPAT before every statistics snapshot, effectively turning power into a first-class statistic.

*   **Implementation**: It saves a temporary snapshot, calls the McPAT tool via `os.system`, and parses the resulting `.py` file to update energy counters [scripts/energystats.py:72-95]().
*   **DVFS Support**: It uses `sim.dvfs.get_frequency(core)` to build the configuration for McPAT [scripts/energystats.py:127-139]().

Sources: [scripts/energystats.py:11-160]()

### Stop-by-Instruction Count
The `stop-by-icount.py` script allows terminating a simulation or toggling ROI after a specific number of instructions have been executed globally.

*   **Mechanism**: It uses `sim.util.EveryIns` to poll the global instruction count and calls `sim.control.set_roi(False)` or `sim.control.abort()` when the target is reached [scripts/stop-by-icount.py:90-108]().

Sources: [scripts/stop-by-icount.py:11-110]()

### System Call Logging
Scripts can monitor application behavior by hooking into the syscall interface.

```python
import sim
class LogSyscalls:
  def hook_syscall_enter(self, threadid, coreid, time, syscall_number, args):
    print('[SYSCALL] @%d ns: %d' % (time/1e6, syscall_number))
sim.util.register(LogSyscalls())
```
Sources: [scripts/syscalls.py:1-14](), [common/scripting/py_hooks.cc:155-166]()

## Summary of `sim` Module API

| Module | Purpose | Key Members |
| :--- | :--- | :--- |
| `sim.config` | Read `.cfg` values | `get()`, `get_bool()`, `ncores` |
| `sim.stats` | DB and metrics | `get()`, `write()`, `time()`, `icount()` |
| `sim.control` | Sim state | `set_roi()`, `abort()`, `set_progress()` |
| `sim.dvfs` | Frequency control | `get_frequency()`, `set_frequency()` |
| `sim.util` | Helpers | `Every()`, `StatsDelta()`, `register()` |

Sources: [scripts/sim/__init__.py:1-9](), [scripts/sim/util.py:1-24]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/config/config.cpp](common/config/config.cpp)
- [common/config/config_exceptions.hpp](common/config/config_exceptions.hpp)
- [common/config/config_file.cpp](common/config/config_file.cpp)
- [common/config/section.cpp](common/config/section.cpp)
- [common/config/section.hpp](common/config/section.hpp)
- [common/core/bbv_count.cc](common/core/bbv_count.cc)
- [common/core/bbv_count.h](common/core/bbv_count.h)
- [common/core/memory_subsystem/cache/cache_block_info.cc](common/core/memory_subsystem/cache/cache_block_info.cc)
- [common/core/memory_subsystem/cache/cache_block_info.h](common/core/memory_subsystem/cache/cache_block_info.h)
- [common/core/memory_subsystem/dram/dram_cache.cc](common/core/memory_subsystem/dram/dram_cache.cc)
- [common/core/memory_subsystem/dram/dram_cache.h](common/core/memory_subsystem/dram/dram_cache.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.cc](common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.h](common/core/memory_subsystem/parametric_dram_directory_msi/ghb_prefetcher.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc](common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.cc](common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.h](common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.cc](common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.h](common/core/memory_subsystem/parametric_dram_directory_msi/simple_prefetcher.h)
- [common/misc/rng.h](common/misc/rng.h)
- [common/performance_model/performance_models/rob_performance_model/rob_contention.h](common/performance_model/performance_models/rob_performance_model/rob_contention.h)
- [common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.cc](common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.cc)
- [common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.h](common/performance_model/performance_models/rob_performance_model/rob_contention_nehalem.h)
- [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc](common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc)
- [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.h](common/performance_model/performance_models/rob_performance_model/rob_smt_timer.h)
- [common/performance_model/performance_models/rob_performance_model/rob_timer.cc](common/performance_model/performance_models/rob_performance_model/rob_timer.cc)
- [common/performance_model/performance_models/rob_performance_model/rob_timer.h](common/performance_model/performance_models/rob_performance_model/rob_timer.h)
- [common/performance_model/performance_models/rob_performance_model/smt_timer.cc](common/performance_model/performance_models/rob_performance_model/smt_timer.cc)
- [common/performance_model/performance_models/rob_performance_model/smt_timer.h](common/performance_model/performance_models/rob_performance_model/smt_timer.h)
- [common/performance_model/queue_model_history_list.cc](common/performance_model/queue_model_history_list.cc)
- [config/base.cfg](config/base.cfg)
- [config/beckton.cfg](config/beckton.cfg)
- [config/dram-cache.cfg](config/dram-cache.cfg)
- [config/dunnington.cfg](config/dunnington.cfg)
- [config/gainestown.cfg](config/gainestown.cfg)
- [config/nehalem.cfg](config/nehalem.cfg)
- [config/nuca-cache.cfg](config/nuca-cache.cfg)
- [config/prefetcher.cfg](config/prefetcher.cfg)
- [config/rob.cfg](config/rob.cfg)
- [config/smt1.cfg](config/smt1.cfg)
- [config/smt2.cfg](config/smt2.cfg)
- [config/smt4.cfg](config/smt4.cfg)
- [config/smt8.cfg](config/smt8.cfg)

</details>



## Purpose and Scope

This page provides a comprehensive reference of configuration options available in the Sniper multi-core simulator. It explains the configuration file structure, performance model parameters, cache/memory hierarchy settings, and specialized configurations for SMT and heterogeneous setups.

## Configuration System Overview

Sniper utilizes a hierarchical configuration system. The primary configuration is defined in `config/base.cfg`, which serves as the global template. This is managed by the `Config` class, which parses sections and keys into a searchable tree structure [common/config/config.cpp:21-45]().

### Configuration Hierarchy and Data Flow

The simulator resolves configuration values through a priority-based merge:
1. **Base Configuration**: `config/base.cfg` [config/base.cfg:1-10]().
2. **Architecture/Machine Configs**: (e.g., `config/nehalem.cfg`) [config/nehalem.cfg:1-10]().
3. **Command Line Overrides**: Passed via `-g` or `--config` flags.

```mermaid
graph TD
    subgraph "Configuration Input Space"
        BASE["base.cfg [config/base.cfg]"]
        ARCH["arch.cfg (e.g. nehalem.cfg)"]
        CMD["Command Line Overrides (-g)"]
    end

    subgraph "Code Entity Space"
        CFG_CLASS["Config Class [common/config/config.cpp]"]
        SECTION["Section Object [common/config/section.cpp]"]
        SIM["Simulator [common/simulator.cc]"]
    end

    BASE --> CFG_CLASS
    ARCH --> CFG_CLASS
    CMD --> CFG_CLASS
    CFG_CLASS --> SECTION
    SECTION --> SIM
    SIM --> COMP["Core/Memory Components"]
```
Sources: [common/config/config.cpp:21-45](), [common/config/section.cpp:15-40](), [config/base.cfg:1-10]()

## Core Performance Models

The core model selection is controlled by `[perf_model/core/type]` [config/base.cfg:62-62]().

### Performance Model Selection
*   **`oneipc`**: A simple model where every instruction takes exactly one cycle (ignoring memory stalls if configured) [config/base.cfg:62-62]().
*   **`interval`**: An analytical model that tracks "intervals" between miss events (branch mispredicts, cache misses) to estimate OOO performance [config/base.cfg:65-74]().
*   **`rob`**: A detailed cycle-level Reorder Buffer model [config/base.cfg:62-62]().

### ROB and Interval Model Parameters
| Section | Parameter | Description | File Reference |
|:---|:---|:---|:---|
| `[perf_model/core/interval_timer]` | `dispatch_width` | Instructions fetched/dispatched per cycle | [config/base.cfg:66-66]() |
| `[perf_model/core/interval_timer]` | `window_size` | Maximum instructions in flight | [config/base.cfg:67-67]() |
| `[perf_model/core/rob_timer]` | `rs_entries` | Reservation Station entries for OOO execution | [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc:62-62]() |
| `[perf_model/core/rob_timer]` | `address_disambiguation` | Enable/Disable memory dependency checking | [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc:65-65]() |

Sources: [config/base.cfg:60-98](), [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc:52-83]()

## Memory Subsystem and Cache Hierarchy

The memory subsystem is instantiated in the `ParametricDramDirectoryMSI::MemoryManager` [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:33-46]().

### Cache Parameters
Caches are configured per level (L1-I, L1-D, L2, L3, LLC). Key parameters in `CacheParameters` [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:76-120]():
*   **`cache_size`**: Size in KB.
*   **`associativity`**: Number of ways.
*   **`address_hash`**: Hash function (e.g., `mask`) [config/base.cfg:130-130]().
*   **`replacement_policy`**: (e.g., `lru`) [config/base.cfg:131-131]().
*   **`data_access_time`**: Latency in cycles [config/base.cfg:132-132]().

### Coherence Protocol
Sniper supports MSI, MESI, and MESIF variants [config/base.cfg:211-214]().
*   **`caching_protocol/type`**: Set to `parametric_dram_directory_msi`.
*   **`caching_protocol/variant`**: `msi`, `mesi`, or `mesif`.

### DRAM and Directory
The directory tracks cache line states across cores.
*   **`dram_directory/directory_type`**: `full_map` or `limited_no_broadcast` [config/base.cfg:219-219]().
*   **`dram_directory/locations`**: Can be `llc` or `dram` [config/nuca-cache.cfg:17-18]().

Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:68-142](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:76-120](), [config/base.cfg:211-227]()

## SMT and Heterogeneous Configurations

### Simultaneous Multi-Threading (SMT)
SMT is enabled by setting `logical_cpus > 1` [config/base.cfg:63-63]().
*   **`RobSmtTimer`**: Handles multiple `RobThread` instances per physical core [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc:29-44]().
*   **`rob_repartition`**: If `true`, the ROB window is dynamically redistributed among active threads [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc:110-125]().

### Heterogeneous Core Setup
Heterogeneity is achieved by using array-based configuration in the `.cfg` file.
```ini
[perf_model/core]
type[] = rob
type[0] = interval  # Core 0 is an Interval core, others are ROB
```
The `MemoryManager` reads these arrays using `Sim()->getCfg()->getIntArray(...)` to customize components per core ID [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:119-142]().

Sources: [common/performance_model/performance_models/rob_performance_model/rob_smt_timer.cc:110-125](), [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:119-142](), [config/base.cfg:60-64]()

## Prefetcher Settings

Prefetchers are created via `Prefetcher::createPrefetcher` [common/core/memory_subsystem/parametric_dram_directory_msi/prefetcher.cc:56-56]().

### Simple and GHB Prefetchers
*   **Simple**: Stream-based prefetcher.
    *   `flows`: Number of streams to track [config/prefetcher.cfg:9-9]().
    *   `num_prefetches`: Degree of prefetching [config/prefetcher.cfg:11-11]().
*   **GHB (Global History Buffer)**:
    *   `ghb_size`: Size of the history buffer [config/prefetcher.cfg:17-17]().

```mermaid
classDiagram
    class CacheMasterCntlr {
        -Prefetcher* m_prefetcher
        -deque m_prefetch_list
        +callPrefetcher()
    }
    class Prefetcher {
        <<interface>>
        +getNextAddress()
    }
    class SimplePrefetcher {
        -UInt32 m_flows
    }
    class GhbPrefetcher {
        -UInt32 m_ghb_size
    }

    CacheMasterCntlr --> Prefetcher
    Prefetcher <|-- SimplePrefetcher
    Prefetcher <|-- GhbPrefetcher
```
Sources: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:149-175](), [config/prefetcher.cfg:1-19](), [common/core/memory_subsystem/dram/dram_cache.cc:56-57]()

## Specialized Memory Models

### NUCA (Non-Uniform Cache Access)
Enabled via `[perf_model/nuca/enabled] = true`. Slices are co-located with directory entries [config/nuca-cache.cfg:1-18]().

### DRAM Cache
A high-bandwidth memory layer modeled before main DRAM.
*   **`tags_access_time`**: Latency for tag lookup in DRAM cache [config/dram-cache.cfg:7-7]().
*   **`bandwidth`**: GB/s of the DRAM cache interface [config/dram-cache.cfg:9-9]().
*   **`QueueModel`**: Can be `history_list` to model contention [common/core/memory_subsystem/dram/dram_cache.cc:50-54]().

Sources: [config/nuca-cache.cfg:1-18](), [config/dram-cache.cfg:1-24](), [common/core/memory_subsystem/dram/dram_cache.cc:12-66]()

---

# Page: Building and Extending Sniper

# Building and Extending Sniper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.config](Makefile.config)
- [README.riscv](README.riscv)
- [common/Makefile](common/Makefile)
- [common/Makefile.common](common/Makefile.common)
- [common/fault_injection/fault_injector_random.cc](common/fault_injection/fault_injector_random.cc)
- [common/fault_injection/fault_injector_random.h](common/fault_injection/fault_injector_random.h)
- [common/performance_model/performance_models/core_model/core_model.cc](common/performance_model/performance_models/core_model/core_model.cc)
- [common/performance_model/performance_models/core_model/core_model_cortex_a53.cc](common/performance_model/performance_models/core_model/core_model_cortex_a53.cc)
- [common/performance_model/performance_models/core_model/core_model_cortex_a72.cc](common/performance_model/performance_models/core_model/core_model_cortex_a72.cc)
- [common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a53.cc](common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a53.cc)
- [common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a72.cc](common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a72.cc)
- [decoder_lib/Makefile](decoder_lib/Makefile)
- [decoder_lib/decoder.cc](decoder_lib/decoder.cc)
- [decoder_lib/riscv_decoder.cc](decoder_lib/riscv_decoder.cc)
- [docker/Dockerfile-ubuntu-16.04](docker/Dockerfile-ubuntu-16.04)
- [docker/Dockerfile-ubuntu-18.04](docker/Dockerfile-ubuntu-18.04)
- [docker/Dockerfile-ubuntu-20.04](docker/Dockerfile-ubuntu-20.04)
- [docker/Dockerfile-ubuntu-22.04](docker/Dockerfile-ubuntu-22.04)
- [docker/Makefile](docker/Makefile)
- [frontend/dr-frontend/CMakeLists.txt](frontend/dr-frontend/CMakeLists.txt)
- [frontend/dr-frontend/dr_fe_control.tcc](frontend/dr-frontend/dr_fe_control.tcc)
- [frontend/dr-frontend/dr_fe_lock.tcc](frontend/dr-frontend/dr_fe_lock.tcc)
- [frontend/dr-frontend/dr_frontend.cc](frontend/dr-frontend/dr_frontend.cc)
- [frontend/frontend.h](frontend/frontend.h)
- [frontend/frontend.tcc](frontend/frontend.tcc)
- [frontend/frontend_control.h](frontend/frontend_control.h)
- [frontend/frontend_control.tcc](frontend/frontend_control.tcc)
- [pacsim.py](pacsim.py)
- [pacsimscripts/__init__.py](pacsimscripts/__init__.py)
- [pacsimscripts/dumpstats.py](pacsimscripts/dumpstats.py)
- [pacsimscripts/mtng_dump.py](pacsimscripts/mtng_dump.py)
- [pacsimscripts/mtng_dumpjson.py](pacsimscripts/mtng_dumpjson.py)
- [pacsimscripts/mtng_dumpstats.py](pacsimscripts/mtng_dumpstats.py)
- [pacsimscripts/my_utils.py](pacsimscripts/my_utils.py)
- [pacsimscripts/toolset.py](pacsimscripts/toolset.py)
- [pin/Makefile](pin/Makefile)
- [riscv/build-riscv.sh](riscv/build-riscv.sh)
- [sift/Makefile](sift/Makefile)
- [sift/recorder/Makefile](sift/recorder/Makefile)
- [sift/recorder/makefile.sde.rules](sift/recorder/makefile.sde.rules)
- [sift/recorder/sift/makefile.pin](sift/recorder/sift/makefile.pin)
- [standalone/Makefile](standalone/Makefile)
- [tools/checkdependencies-riscv.sh](tools/checkdependencies-riscv.sh)

</details>



This page serves as a guide for developers who want to build Sniper from source, modify its components, or extend its functionality. It covers the build system architecture, adding new performance models, fault injection, the DynamoRIO frontend, RISC-V support, PacSim sampling methodology, and the decoder library for multi-ISA support.

## 1. Build System Architecture

Sniper uses a hierarchical Makefile-based build system to handle its components and dependencies. Understanding this structure is crucial for developers who want to modify or extend the simulator.

### 1.1 Core Build Components

The build system creates several main targets that form the simulation environment:

| Target | Description | File Path |
| :--- | :--- | :--- |
| **libcarbon_sim.a** | Core simulation library containing most of Sniper's functionality | `lib/libcarbon_sim.a` |
| **libsift.a** | Library for processing SIFT (Sniper Instruction Flow Trace) files | `sift/libsift.a` |
| **libdecoder.a** | Decoder library for multi-ISA instruction handling | `decoder_lib/libdecoder.a` |
| **sniper** | Standalone simulator executable | `lib/sniper` |
| **pin_frontend** | Frontend for Intel Pin instrumentation | `frontend/pin-frontend/obj-intel64/pin_frontend` |
| **libdr-frontend.so** | Frontend for DynamoRIO instrumentation | `frontend/dr-frontend/build/libdr-frontend.so` |

Sources: [Makefile:5-14](), [Makefile:108-117]()

### 1.2 Build Flow Diagram

The following diagram illustrates the relationship between the various Makefiles and the resulting binary artifacts.

```mermaid
graph TD
    root["Root Makefile"]
    config["Makefile.config"]
    common_rules["common/Makefile.common"]
    
    root --> config
    root --> common_rules
    
    root --> common_make["common/Makefile"]
    root --> sift_make["sift/Makefile"]
    root --> decoder_make["decoder_lib/Makefile"]
    root --> standalone_make["standalone/Makefile"]
    root --> pin_fe_make["frontend/pin-frontend/Makefile"]
    root --> dr_fe_make["frontend/dr-frontend/CMakeLists.txt"]
    
    common_make --> libcarbon["libcarbon_sim.a"]
    sift_make --> libsift["libsift.a"]
    decoder_make --> libdecoder["libdecoder.a"]
    
    libcarbon --> standalone["lib/sniper"]
    libsift --> standalone
    libdecoder --> standalone
    standalone_make --> standalone
    
    libsift --> dr_fe["libdr-frontend.so"]
    dr_fe_make --> dr_fe
```
Sources: [Makefile:1-14](), [common/Makefile.common:1-13](), [standalone/Makefile:32-35]()

## 2. Multi-ISA Support and Decoders

Sniper supports multiple Instruction Set Architectures (ISAs) through a modular decoder library. This allows the simulator to process traces from x86, RISC-V, and ARM.

### 2.1 The Decoder Library (`libdecoder.a`)
The decoder library abstracts ISA-specific instruction details into a common format used by the performance models. 
*   **X86**: Handled via the Intel XED library [Makefile:188-193]().
*   **RISC-V**: Enabled via `BUILD_RISCV=1`. It integrates with the `rv8` project and uses a specialized RISC-V decoder [Makefile.config:31-35](), [decoder_lib/riscv_decoder.cc:1-50]().
*   **ARM**: Enabled via `BUILD_ARM=1`. It utilizes the Capstone disassembly framework [Makefile:69-79](), [Makefile.config:37-41]().

Sources: [Makefile:137-139](), [decoder_lib/decoder.cc:1-100](), [common/Makefile.common:29-39]()

## 3. Extending Performance Models

Sniper's core performance models can be extended by implementing new core models or modifying existing ones.

### 3.1 Adding a New Core Model
New core models are typically added to `common/performance_model/performance_models/core_model/`. Sniper includes templates for modern architectures like Cortex-A53 and A72.

Key classes and functions for extension:
*   `CoreModel`: The base class for all core performance models [common/performance_model/performance_models/core_model/core_model.cc:1-50]().
*   `DynamicMicroOp`: Used to model instruction decomposition into micro-ops [common/performance_model/performance_models/core_model/dynamic_micro_op_cortex_a72.cc:1-40]().

### 3.2 Implementation Example: Cortex-A53/A72
The simulator provides specific implementations for ARM-based cores which can be used as references for adding new models:
*   `CoreModelCortexA53` [common/performance_model/performance_models/core_model/core_model_cortex_a53.cc:1-30]()
*   `CoreModelCortexA72` [common/performance_model/performance_models/core_model/core_model_cortex_a72.cc:1-30]()

Sources: [common/performance_model/performance_models/core_model/core_model.cc:1-100]()

## 4. Fault Injection Framework

Sniper includes a framework for simulating hardware faults (e.g., bit flips) to study application resilience.

### 4.1 Random Fault Injector
The `FaultInjectorRandom` class provides the capability to inject faults at random intervals or locations during simulation.
*   **Key Class**: `FaultInjectorRandom` [common/fault_injection/fault_injector_random.h:1-40]()
*   **Logic**: The `inject()` method determines when and where a fault occurs based on configured probabilities [common/fault_injection/fault_injector_random.cc:1-60]().

Sources: [common/fault_injection/fault_injector_random.cc:1-100]()

## 5. Alternative Frontends: DynamoRIO

While Pin is the default frontend, Sniper supports DynamoRIO for instrumentation, which can be useful for platforms or workloads where Pin is unavailable or less performant.

### 5.1 Building the DynamoRIO Frontend
To build with DynamoRIO support, use `BUILD_DYNAMORIO=1`. The build system will clone the DynamoRIO repository and build the Sniper-specific client.
*   **Git ID**: `246ddb28e7848b2d09d2b9909f99a6da9b2ce35e` [Makefile:140]()
*   **Build Target**: `$(DYNAMORIO_FRONTEND)` [Makefile:114-121]()

### 5.2 Frontend Control
The DynamoRIO frontend uses a control mechanism similar to the Pin frontend to manage ROI (Region of Interest) and thread state.
*   **Implementation**: `DrFrontend` class in `frontend/dr-frontend/dr_frontend.cc`.
*   **Synchronization**: Uses specialized locks for multi-threaded instrumentation [frontend/dr-frontend/dr_fe_lock.tcc:1-50]().

Sources: [Makefile:140-155](), [frontend/dr-frontend/dr_frontend.cc:1-100]()

## 6. PacSim: Sampling and Methodology

PacSim is a sampling methodology integrated into Sniper to accelerate simulations of long-running workloads by only simulating representative portions of the execution.

### 6.1 Sampling Infrastructure
The PacSim logic is primarily implemented in Python scripts that interface with the simulator's control API.
*   **Main Script**: `pacsim.py` [pacsim.py:1-50]()
*   **Toolset**: The `pacsimscripts` directory contains utilities for dumping statistics and managing simulation checkpoints.
    *   `mtng_dumpstats.py`: For extracting metrics from sampled runs [pacsimscripts/mtng_dumpstats.py:1-40]().
    *   `toolset.py`: Core utilities for the sampling pipeline [pacsimscripts/toolset.py:1-50]().

Sources: [pacsim.py:1-100](), [pacsimscripts/toolset.py:1-100]()

## 7. RISC-V Support

Sniper provides experimental support for the RISC-V ISA.

### 7.1 Build Configuration
To enable RISC-V, the `RV8_HOME` variable must point to a valid RISC-V emulator/toolchain.
*   **Detection**: The build system checks for the existence of `RV8_HOME` to set `BUILD_RISCV` [Makefile.config:31-35]().
*   **Tooling**: A script `riscv/build-riscv.sh` is provided to assist in setting up the environment [riscv/build-riscv.sh:1-50]().

### 7.2 Decoder Integration
The RISC-V decoder translates RISC-V instructions into the internal Sniper format.
*   **File**: `decoder_lib/riscv_decoder.cc` [decoder_lib/riscv_decoder.cc:1-100]()

Sources: [README.riscv:1-50](), [tools/checkdependencies-riscv.sh:1-30]()

## 8. Docker-Based Development

For a consistent development environment, Sniper provides Dockerfiles for various Ubuntu versions.

### 8.1 Supported Environments
Makefiles in the `docker/` directory allow building images for Ubuntu 16.04, 18.04, 20.04, and 22.04.
*   **Build Command**: `make -C docker DOCKER_FILE=Dockerfile-ubuntu-22.04` [docker/Makefile:1-16]()
*   **Dependency Management**: Dockerfiles include all necessary packages for Pin, RISC-V tools, and Sniper's core dependencies [docker/Dockerfile-ubuntu-22.04:1-63]().

Sources: [docker/Makefile:1-28](), [docker/Dockerfile-ubuntu-22.04:1-63]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common/core/memory_subsystem/cache/cache_block_info.cc](common/core/memory_subsystem/cache/cache_block_info.cc)
- [common/core/memory_subsystem/cache/cache_block_info.h](common/core/memory_subsystem/cache/cache_block_info.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc](common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc)
- [common/core/syscall_model.cc](common/core/syscall_model.cc)
- [common/core/syscall_model.h](common/core/syscall_model.h)
- [common/performance_model/fastforward_performance_model.cc](common/performance_model/fastforward_performance_model.cc)
- [common/performance_model/fastforward_performance_model.h](common/performance_model/fastforward_performance_model.h)
- [common/performance_model/performance_model.cc](common/performance_model/performance_model.cc)
- [common/performance_model/performance_model.h](common/performance_model/performance_model.h)
- [common/scheduler/scheduler.cc](common/scheduler/scheduler.cc)
- [common/scheduler/scheduler.h](common/scheduler/scheduler.h)
- [common/scheduler/scheduler_pinned.cc](common/scheduler/scheduler_pinned.cc)
- [common/scheduler/scheduler_pinned.h](common/scheduler/scheduler_pinned.h)
- [common/scheduler/scheduler_pinned_base.cc](common/scheduler/scheduler_pinned_base.cc)
- [common/scheduler/scheduler_pinned_base.h](common/scheduler/scheduler_pinned_base.h)
- [common/scheduler/scheduler_roaming.cc](common/scheduler/scheduler_roaming.cc)
- [common/scheduler/scheduler_roaming.h](common/scheduler/scheduler_roaming.h)
- [common/scheduler/scheduler_sequential.cc](common/scheduler/scheduler_sequential.cc)
- [common/scheduler/scheduler_sequential.h](common/scheduler/scheduler_sequential.h)
- [common/scheduler/scheduler_static.cc](common/scheduler/scheduler_static.cc)
- [common/scheduler/scheduler_static.h](common/scheduler/scheduler_static.h)
- [common/system/thread_manager.cc](common/system/thread_manager.cc)
- [common/system/thread_manager.h](common/system/thread_manager.h)
- [config/base.cfg](config/base.cfg)
- [config/cacheonly.cfg](config/cacheonly.cfg)
- [include/sim_api.h](include/sim_api.h)
- [pin/lite/routine_replace.cc](pin/lite/routine_replace.cc)
- [pin/lite/routine_replace.h](pin/lite/routine_replace.h)
- [pin/local_storage.h](pin/local_storage.h)
- [pin/pin_sim.cc](pin/pin_sim.cc)
- [record-trace](record-trace)
- [run-sniper](run-sniper)
- [sift/recorder/cond.cc](sift/recorder/cond.cc)
- [sift/recorder/cond.h](sift/recorder/cond.h)
- [sift/recorder/emulation.cc](sift/recorder/emulation.cc)
- [sift/recorder/intrabarrier_analysis.h](sift/recorder/intrabarrier_analysis.h)
- [sift/recorder/sift_recorder.cc](sift/recorder/sift_recorder.cc)
- [sift/sift_format.h](sift/sift_format.h)
- [sift/sift_reader.cc](sift/sift_reader.cc)
- [sift/sift_reader.h](sift/sift_reader.h)
- [sift/sift_writer.cc](sift/sift_writer.cc)
- [sift/sift_writer.h](sift/sift_writer.h)
- [test/dvfs/dvfs.c](test/dvfs/dvfs.c)
- [test/fft/fft.c](test/fft/fft.c)
- [tools/buildstack.py](tools/buildstack.py)
- [tools/cpistack.py](tools/cpistack.py)
- [tools/cpistack_items.py](tools/cpistack_items.py)
- [tools/cpistack_results.py](tools/cpistack_results.py)
- [tools/dumpstats.py](tools/dumpstats.py)
- [tools/gen_topology.py](tools/gen_topology.py)
- [tools/gnuplot.py](tools/gnuplot.py)
- [tools/mcpat.py](tools/mcpat.py)
- [tools/sniper_config.py](tools/sniper_config.py)
- [tools/sniper_lib.py](tools/sniper_lib.py)
- [tools/sniper_stats.py](tools/sniper_stats.py)
- [tools/sniper_stats_compat.py](tools/sniper_stats_compat.py)
- [tools/sniper_stats_db.py](tools/sniper_stats_db.py)
- [tools/sniper_stats_jobid.py](tools/sniper_stats_jobid.py)
- [tools/sniper_stats_sqlite.py](tools/sniper_stats_sqlite.py)

</details>



This glossary defines technical terms, architectural concepts, and jargon used throughout the Sniper simulator codebase. It serves as a reference for engineers to map high-level simulation concepts to specific code entities.

## Simulation Modes and Lifecycle

### ROI (Region of Interest)
The portion of the application execution that is actually simulated in detail. ROI is typically marked in the application source code using the `SimRoiBegin()` and `SimRoiEnd()` hooks.
*   **Logic:** Managed via `in_roi` flags and magic instruction handlers.
*   **Configuration:** `[general] magic = true` in `base.cfg`.
*   **Code Pointers:**
    *   `SimRoiBegin`/`End` definitions: [include/sim_api.h:1-53]()
    *   SIFT Recorder ROI handling: [sift/recorder/sift_recorder.cc:224-237]()
    *   Configuration keys: [config/base.cfg:14-15]()

### Instrumentation Modes
Sniper supports three primary modes of execution that trade off speed for accuracy:
1.  **DETAILED**: Full performance simulation including timing models for cores and memory.
2.  **CACHE_ONLY**: Only simulates the cache hierarchy to maintain state, but does not model core timing.
3.  **FAST_FORWARD**: Skips detailed simulation, often using a simple functional model or `oneipc` to advance time quickly.

*   **Code Pointers:**
    *   Mode definitions: [pin/pin_sim.cc:206-210]()
    *   Mode switching logic: [pin/pin_sim.cc:183-186]()
    *   Default settings: [config/base.cfg:16-18]()

---

## Trace and Frontend Infrastructure

### SIFT (Sniper Instruction Flow Trace)
The custom, compressed trace format used by Sniper to pass instructions from the frontend (e.g., Pin) to the backend simulator.
*   **Writer:** The `Sift::Writer` class handles the creation of `.sift` files or pipes.
*   **Reader:** The `Sift::Reader` class parses these records in the backend.
*   **Code Pointers:**
    *   Writer Implementation: [sift/sift_writer.cc:42-104]()
    *   Record Types: [sift/sift_format.h]()
    *   Recorder Entry Point: [sift/recorder/sift_recorder.cc:183-210]()

### Frontend
The component responsible for instrumenting the target application and generating instruction streams. Sniper primarily uses a Intel Pin-based frontend.
*   **Code Pointers:**
    *   Pin Frontend Entry: [pin/pin_sim.cc:1-40]()
    *   Trace Recording Script: [record-trace:1-60]()

---

## Core and Performance Modeling

### CPI Stack (Cycles Per Instruction)
A breakdown of where cycles are spent during execution (e.g., base execution, cache misses, branch mispredictions).
*   **Calculation:** Handled by the `cpistack.py` tool.
*   **Code Pointers:**
    *   Computation Logic: [tools/cpistack.py:15-32]()
    *   Result Formatting: [tools/cpistack.py:35-50]()

### Interval Model
A high-level core performance model that uses "intervals" between miss events (like branch mispredictions or long-latency cache misses) to estimate timing without full cycle-accurate ROB simulation.
*   **Configuration:** `[perf_model/core] type = interval`.
*   **Code Pointers:**
    *   Configuration Key: [config/base.cfg:62-65]()

---

## Memory Subsystem

### Cache Controller (`CacheCntlr`)
The primary entity managing cache state transitions, coherence (MSI/MESI), and miss handling.
*   **Master/Slave:** A `CacheMasterCntlr` manages the physical cache structures, while `CacheCntlr` instances interface with specific cores or levels.
*   **Code Pointers:**
    *   Class Definition: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:201-215]()
    *   Implementation: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:123-156]()

### MSHR (Miss Status Holding Register)
Tracks outstanding cache misses to allow multiple concurrent memory requests.
*   **Code Pointers:**
    *   Entry Definition: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:144-147]()
    *   Creation Logic: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:67-71]()

---

## System and Power Analysis

### McPAT Integration
Integration with the "Multicore Power, Area, and Timing" (McPAT) tool for estimating energy consumption.
*   **Process:** Sniper exports an XML file representing the hardware configuration and activity stats, which is then processed by the McPAT binary.
*   **Code Pointers:**
    *   Main Processing Loop: [tools/mcpat.py:127-145]()
    *   DRAM Power Modeling: [tools/mcpat.py:43-67]()

### Thread Manager
The component responsible for mapping application threads to simulated cores and handling synchronization primitives.
*   **Code Pointers:**
    *   Thread Management Logic: [common/system/thread_manager.cc]()

---

## System Architecture Diagram: Code Mapping

The following diagram bridges the conceptual "Natural Language" space to the actual "Code Entity" space.

### Data Flow: Application to Stats
Title: Instruction and Data Flow
```mermaid
graph TD
    subgraph "Frontend Space (Pin/SIFT)"
        A["Application Code"] -- "Instrumented by" --> B["pin_sim.cc"]
        B -- "Record Instruction" --> C["Sift::Writer"]
        C -- ".sift pipe/file" --> D["Sift::Reader"]
    end

    subgraph "Backend Space (Simulator)"
        D -- "Instruction" --> E["PerformanceModel"]
        E -- "Memory Access" --> F["CacheCntlr"]
        F -- "Miss/Fill" --> G["MemoryManager"]
        G -- "Access" --> H["DramCntlr"]
    end

    subgraph "Analysis Space"
        E -- "Update" --> I["SniperStats"]
        F -- "Update" --> I
        I -- "sim.stats" --> J["cpistack.py"]
        I -- "sim.stats" --> K["mcpat.py"]
    end
```
**Sources:** [pin/pin_sim.cc:140-155](), [sift/sift_writer.cc:182-190](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:123-156](), [tools/cpistack.py:15-22]()

### Class Hierarchy: Memory Subsystem
Title: Memory Subsystem Code Entities
```mermaid
classDiagram
    class MemoryManager {
        <<ParametricDramDirectoryMSI>>
        -m_all_cache_cntlrs
        -m_itlb
        -m_dtlb
    }
    class CacheCntlr {
        -m_master: CacheMasterCntlr
        -m_next_cache_cntlr
        +access()
    }
    class CacheMasterCntlr {
        -m_cache: Cache
        -m_prefetcher: Prefetcher
        -m_setlocks: vector~SetLock~
    }
    class Cache {
        -m_cache_block_info_array
    }

    MemoryManager "1" *-- "many" CacheCntlr
    CacheCntlr "1" o-- "1" CacheMasterCntlr
    CacheMasterCntlr "1" *-- "1" Cache
    CacheMasterCntlr "1" *-- "1" Prefetcher
```
**Sources:** [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:33-46](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:149-175](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:201-215]()