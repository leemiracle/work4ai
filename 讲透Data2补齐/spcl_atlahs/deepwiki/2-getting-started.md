<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [entrypoint.sh](entrypoint.sh)
- [scripts/build.py](scripts/build.py)

</details>



This document provides a comprehensive guide for users to build and run the ATLAHS simulation toolchain for the first time. It covers the essential steps to set up the Docker environment, build system components, and execute a quick validation test to verify functionality.

For detailed information about building specific components, see [Building the System](#2.1). For information about running comprehensive validation experiments, see [Validation Experiments](#7.1).

## Prerequisites

Before starting with ATLAHS, ensure you have the following installed on your system:

- **Docker**: Required for containerized execution of the toolchain
- **Git**: Needed to clone the repository with submodules
- **Sufficient disk space**: At least 10GB for the Docker image and trace data
- **Internet connection**: Required for downloading trace data from the SPCL storage server

Clone the repository with all submodules:

```bash
git clone --recurse-submodules https://github.com/spcl/atlahs
cd atlahs
```

**Sources:** [README.md:30-31]()

## Docker Environment Setup

ATLAHS uses a containerized approach to ensure reproducibility across different systems. The Docker environment contains all necessary dependencies and provides a unified interface through the `entrypoint.sh` script.

### Docker Image Build Process

```mermaid
graph TD
    CLONE["git clone --recurse-submodules"] --> BUILD["docker build -t atlahs ."]
    BUILD --> READY["Docker Image Ready"]
    
    subgraph "Container Structure"
        ENTRYPOINT["entrypoint.sh"]
        SCRIPTS["scripts/"]
        WORKSPACE["/workspace mount point"]
    end
    
    READY --> ENTRYPOINT
    ENTRYPOINT --> BUILD_PY["build.py"]
    ENTRYPOINT --> RUN_PY["run.py"] 
    ENTRYPOINT --> PLOT_PY["plot.py"]
```

Build the Docker image:

```bash
docker build -t atlahs .
```

The Docker container mounts your local project directory to `/workspace` and provides three main operations through the entrypoint script:

| Operation | Purpose | Key Script |
|-----------|---------|------------|
| `build` | Compile simulators and applications | `scripts/build.py` |
| `run` | Execute validation tests and experiments | `scripts/run.py` |
| `plot` | Generate visualizations and analysis | `scripts/plot.py` |

**Sources:** [README.md:32-44](), [entrypoint.sh:11-22]()

## Building System Components

ATLAHS provides two build modes depending on your intended usage:

### Reproduction Mode (`-r`)

This mode builds only the essential components needed to reproduce the paper results:

```bash
docker run --user $(id -u):$(id -g) -v $(pwd):/workspace atlahs build -r
```

### Build Process Flow

```mermaid
graph TD
    BUILD_R["build -r"] --> BUILD_PY["build.py -r"]
    BUILD_T["build -t"] --> BUILD_PY_T["build.py -t"]
    
    BUILD_PY --> SIMS["build_sims()"]
    BUILD_PY --> SCHEDGEN["build_schedgen()"]
    
    SIMS --> LGS["build_loggopsim()"]
    SIMS --> HTSIM["build_htsim()"]
    SIMS --> ASTRA["build_astrasim()"]
    
    LGS --> LGS_BIN["LogGOPSim binary"]
    LGS --> TXT2BIN["txt2bin utility"]
    HTSIM --> HTSIM_BIN["HTSim datacenter binary"]
    ASTRA --> ASTRA_BIN["AstraSim_Analytical binaries"]
    
    BUILD_PY_T --> HPC_GOAL["build_hpc_goal_gen()"]
    BUILD_PY_T --> HPC_APPS["build_hpc_apps()"]
    
    HPC_GOAL --> LIBALLPROF["liballprof.so"]
    HPC_GOAL --> SCHEDGEN
    HPC_APPS --> CLOVERLEAF["CloverLeaf application"]
```

#### Components Built in Reproduction Mode

1. **LogGOPSim** - Flow-level network simulator
   - Binary: `sim/LogGOPSim/LogGOPSim`
   - Utility: `sim/LogGOPSim/txt2bin`

2. **HTSim** - Packet-level network simulator  
   - Binary: `sim/htsim-backend/sim/datacenter/`
   - Protocols: UEC, NDP support

3. **AstraSim** - AI training simulator
   - Binaries: `apps/ai/astra-sim/build/astra_analytical/build/bin/`
   - Variants: Congestion-aware and congestion-unaware

4. **Schedgen** - Schedule generation utility
   - Binary: `goal_gen/hpc/Schedgen/schedgen`

### Tracing Mode (`-t`)

This mode builds all applications required for tracing and generating GOAL schedules:

```bash
docker run --user $(id -u):$(id -g) -v $(pwd):/workspace atlahs build -t
```

Additional components in tracing mode include HPC profiling libraries and applications like CloverLeaf.

**Sources:** [entrypoint.sh:32-53](), [build.py:199-214](), [build.py:40-57](), [build.py:60-77](), [build.py:79-104]()

## Running Your First Test

After building the system, verify functionality with a quick validation test:

```bash
docker run --user $(id -u):$(id -g) -v $(pwd):/workspace atlahs run -q
```

### Quick Test Workflow

```mermaid
graph TD
    QUICK_RUN["run -q"] --> RUN_PY["run.py -q"]
    RUN_PY --> FETCH["Fetch subset of traces"]
    FETCH --> CONVERT["Convert to GOAL format"]
    CONVERT --> SIMULATE["Run simulations"]
    SIMULATE --> VALIDATE["Compare results"]
    
    subgraph "Data Flow"
        TRACES["SPCL Trace Collection<br/>storage2.spcl.ethz.ch"]
        AI_TRACES["AI nsys-reports"]
        HPC_TRACES["HPC PMPI traces"]
    end
    
    subgraph "Simulation Backends"
        LGS_SIM["LogGOPSim simulation"]
        HTSIM_SIM["HTSim simulation"]
    end
    
    FETCH --> TRACES
    TRACES --> AI_TRACES
    TRACES --> HPC_TRACES
    
    CONVERT --> LGS_SIM
    CONVERT --> HTSIM_SIM
    
    LGS_SIM --> VALIDATE
    HTSIM_SIM --> VALIDATE
```

The quick test performs the following operations:

1. **Trace Download**: Fetches a small subset of traces from the ATLAHS Trace Collection
2. **Format Conversion**: Converts raw AI (nsys-reports) and HPC (PMPI traces) into GOAL format
3. **Simulation Execution**: Runs workloads through LogGOPSim and HTSim backends
4. **Validation**: Compares simulation predictions with measured performance

Expected output includes simulation completion messages and basic validation results showing the toolchain is functional.

**Sources:** [README.md:47-55](), [entrypoint.sh:62-74]()

## Understanding the Basic Workflow

ATLAHS follows a structured pipeline from application tracing to performance prediction:

### Complete ATLAHS Pipeline

```mermaid
graph LR
    subgraph "Input Applications"
        AI_APPS["AI Applications<br/>Megatron, vLLM"]
        HPC_APPS["HPC Applications<br/>LAMMPS, CloverLeaf"]
    end
    
    subgraph "Tracing Layer"
        NSYS["nsys profile"]
        PMPI["PMPI tracing"]
    end
    
    subgraph "GOAL Generation"
        GOAL_AI["AI GOAL generator"]
        GOAL_HPC["HPC GOAL generator"]
        GOAL_FILES["*.goal files"]
    end
    
    subgraph "Simulation Backends"
        LOGGOPSIM["LogGOPSim"]
        HTSIM["HTSim"]
        ASTRASIM["AstraSim"]
    end
    
    subgraph "Validation"
        COMPARE["Performance comparison"]
        PLOTS["Visualization plots"]
    end
    
    AI_APPS --> NSYS
    HPC_APPS --> PMPI
    
    NSYS --> GOAL_AI
    PMPI --> GOAL_HPC
    
    GOAL_AI --> GOAL_FILES
    GOAL_HPC --> GOAL_FILES
    
    GOAL_FILES --> LOGGOPSIM
    GOAL_FILES --> HTSIM
    GOAL_FILES --> ASTRASIM
    
    LOGGOPSIM --> COMPARE
    HTSIM --> COMPARE
    ASTRASIM --> COMPARE
    
    COMPARE --> PLOTS
```

### Key Directory Structure

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `apps/` | Applications for testing | AI, HPC, storage applications |
| `goal_gen/` | GOAL format generators | Trace conversion tools |
| `sim/` | Simulation backends | LogGOPSim, HTSim directories |
| `scripts/` | Build and execution scripts | `build.py`, `run.py`, `plot.py` |

### Next Steps

After completing the quick test:

1. **Explore Applications**: Learn about supported AI and HPC applications in [Applications](#3)
2. **Understand Tracing**: Study the tracing and profiling process in [Tracing and Profiling](#4)  
3. **Run Full Validation**: Execute comprehensive experiments using [Validation Experiments](#7.1)
4. **Analyze Results**: Generate plots and analysis using the visualization tools

The quick test validates that all major components are working correctly and provides a foundation for more advanced usage of the ATLAHS toolchain.

**Sources:** [README.md:17-21](), [entrypoint.sh:12-22]()

---

