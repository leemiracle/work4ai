<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 2 Getting Started · fetched 2026-11-22 -->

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

