# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [entrypoint.sh](entrypoint.sh)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [sim/README.md](sim/README.md)

</details>



ATLAHS (Application-centric Toolchain for Large-scale Aggregated High-performance Systems) is a comprehensive network simulation toolchain designed to model and analyze communication patterns of AI, HPC, and distributed storage applications. The system traces real application workloads, converts them to standardized network operation descriptions, and simulates their performance using multiple simulation backends.

This document provides a high-level overview of the ATLAHS architecture and core components. For detailed information about building and running the system, see [Getting Started](#2). For specific application documentation, see [Applications](#3). For simulation backend details, see [Simulation Backends](#6).

## System Architecture

The ATLAHS toolchain follows a three-stage pipeline: application tracing, GOAL generation, and network simulation.

**ATLAHS Core Pipeline Architecture**
```mermaid
graph TD
    subgraph "Applications" 
        AI_APPS[AI_Applications]
        HPC_APPS[HPC_Applications] 
        STORAGE_APPS[Storage_Applications]
    end

    subgraph "Tracing_Layer"
        NCCL_TRACE["NCCL Tracing<br/>nsys profile<br/>nccl_nvtx_v2.20.5"]
        PMPI_TRACE["PMPI Tracing<br/>MPI intercepts"]
        BLOCKIO_TRACE["Block I/O Tracing<br/>block-io-tracer"]
    end

    subgraph "GOAL_Generation"
        AI_GOAL["get_traced_events.py<br/>NCCL → GOAL"]
        HPC_GOAL["PMPI → GOAL<br/>converter"]
        STORAGE_GOAL["DirectDriveSim<br/>Block I/O → GOAL"]
    end

    subgraph "Simulation_Backends"
        LOGGOPSIM["LogGOPSim<br/>Flow-level simulation"]
        HTSIM["HTSim<br/>Packet-level simulation"] 
        ASTRASIM["AstraSim<br/>AI training simulation"]
    end

    AI_APPS --> NCCL_TRACE
    HPC_APPS --> PMPI_TRACE
    STORAGE_APPS --> BLOCKIO_TRACE

    NCCL_TRACE --> AI_GOAL
    PMPI_TRACE --> HPC_GOAL
    BLOCKIO_TRACE --> STORAGE_GOAL

    AI_GOAL --> LOGGOPSIM
    AI_GOAL --> HTSIM
    AI_GOAL --> ASTRASIM
    HPC_GOAL --> LOGGOPSIM
    HPC_GOAL --> HTSIM
    STORAGE_GOAL --> LOGGOPSIM
    STORAGE_GOAL --> HTSIM
```

Sources: [README.md:17-21](), [.gitmodules:1-48](), [goal_gen/ai/README.md:9-14](), [goal_gen/storage/README.md:1-7]()

## Component Overview

The ATLAHS repository is organized into three main directories that correspond to the pipeline stages:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `apps/` | Application collection | AI (Megatron-LM, vLLM, DLRM), HPC (LAMMPS, LULESH), Storage workloads |
| `goal_gen/` | Trace conversion tools | NCCL parser (`get_traced_events.py`), Storage converter (DirectDriveSim) |
| `sim/` | Simulation backends | LogGOPSim, HTSim packet simulator |

### Application Support

ATLAHS supports applications across three domains through Git submodules:

**Supported Application Matrix**
```mermaid
graph LR
    subgraph "AI_Domain"
        MEGATRON["apps/ai/Megatron-LM<br/>Transformer training"]
        DLRM["apps/ai/dlrm<br/>Recommendation models"]
        VLLM["apps/ai/vllm<br/>LLM inference"]
        MMADA["apps/ai/MMaDA<br/>Multimodal training"]
    end

    subgraph "HPC_Domain" 
        LAMMPS["apps/hpc/lammps<br/>Molecular dynamics"]
        LULESH["apps/hpc/lulesh<br/>Hydrodynamics proxy"]
        HPCG["apps/hpc/hpcg<br/>Conjugate gradient"]
        CLOVERLEAF["apps/hpc/CloverLeaf_ref<br/>Euler equations"]
    end

    subgraph "Storage_Domain"
        DIRECTDRIVE["goal_gen/storage/DirectDriveSim<br/>Azure Direct Drive"]
        BLOCKIO["goal_gen/storage/block-io-tracer<br/>Generic I/O tracing"]
    end

    subgraph "GOAL_Format"
        GOALFILES["*.goal files<br/>Network operation descriptions"]
    end

    MEGATRON --> GOALFILES
    DLRM --> GOALFILES
    VLLM --> GOALFILES
    MMADA --> GOALFILES
    LAMMPS --> GOALFILES
    LULESH --> GOALFILES
    HPCG --> GOALFILES
    CLOVERLEAF --> GOALFILES
    DIRECTDRIVE --> GOALFILES
    BLOCKIO --> GOALFILES
```

Sources: [.gitmodules:31-48](), [README.md:18-19]()

## Docker Environment and Entry Points

ATLAHS uses a containerized environment with a unified interface through `entrypoint.sh`. The system provides distinct workflows for building, running, and analyzing results.

**Docker Environment Structure**
```mermaid
graph TD
    subgraph "Docker_Container"
        ENTRYPOINT["entrypoint.sh<br/>Main orchestrator"]
        
        subgraph "Build_System"
            BUILD_PY["scripts/build.py<br/>-r: reproduction builds<br/>-t: tracing builds"]
        end
        
        subgraph "Execution_System"
            RUN_PY["scripts/run.py<br/>-q: quick validation<br/>-f: full reproduction"]
        end
        
        subgraph "Analysis_System"
            PLOT_PY["scripts/plot.py<br/>Result visualization"]
        end
    end

    subgraph "External_Resources"
        TRACES["storage2.spcl.ethz.ch<br/>ATLAHS Trace Collection"]
        WORKSPACE["/workspace<br/>Mounted project directory"]
    end

    ENTRYPOINT --> BUILD_PY
    ENTRYPOINT --> RUN_PY  
    ENTRYPOINT --> PLOT_PY

    RUN_PY <--> TRACES
    BUILD_PY --> WORKSPACE
    RUN_PY --> WORKSPACE
    PLOT_PY --> WORKSPACE
```

Sources: [entrypoint.sh:11-82](), [README.md:27-55]()

The entry point supports three main operations:

- **Build**: Compiles simulators and applications using `build.py` with flags `-r` (reproduction requirements) or `-t` (tracing requirements)
- **Run**: Executes validation experiments using `run.py` with flags `-q` (quick test) or `-f` (full reproduction)  
- **Plot**: Generates visualization plots using `plot.py` for result analysis

## GOAL Format Integration

The Group Operation Assembly Language (GOAL) serves as the central interchange format between application tracing and network simulation. GOAL files describe network operations as dependency graphs that can be consumed by multiple simulation backends.

**GOAL Processing Workflow**
```mermaid
graph LR
    subgraph "Trace_Sources"
        NSYS_REP["*.nsys-rep<br/>Nsight Systems reports"]
        SQLITE_DB["*.sqlite<br/>Converted trace database"]
        PMPI_LOGS["PMPI trace logs"]
        BLOCKIO_LOGS["Block I/O trace logs"]
    end

    subgraph "Conversion_Tools"
        NSYS_TO_SQLITE["nsys_reports_to_sqlite.sh"]
        GET_EVENTS["get_traced_events.py<br/>NCCL trace parser"]
        DIRECTDRIVE["DirectDriveSim<br/>Storage trace parser"]
    end

    subgraph "GOAL_Output"
        GOAL_TEXT["*.goal<br/>Text format"]
        GOAL_BIN["*.bin<br/>Binary format"]
    end

    NSYS_REP --> NSYS_TO_SQLITE
    NSYS_TO_SQLITE --> SQLITE_DB
    SQLITE_DB --> GET_EVENTS
    PMPI_LOGS --> GET_EVENTS
    BLOCKIO_LOGS --> DIRECTDRIVE

    GET_EVENTS --> GOAL_TEXT
    DIRECTDRIVE --> GOAL_TEXT
    GOAL_TEXT --> GOAL_BIN
```

Sources: [goal_gen/ai/README.md:103-118](), [goal_gen/storage/README.md:5-7]()

The GOAL generation process varies by application domain but produces standardized network operation descriptions that capture communication patterns, dependencies, and timing constraints for accurate simulation across different backends.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [entrypoint.sh](entrypoint.sh)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [sim/README.md](sim/README.md)

</details>



This document provides a comprehensive overview of the ATLAHS (Application-centric Network Simulator Toolchain) system architecture, detailing how applications, tracing systems, GOAL generation, and simulation backends integrate to form a complete network simulation toolchain. For specific deployment instructions, see [Docker Environment](#1.2). For detailed application documentation, see [Applications](#3). For simulation backend details, see [Simulation Backends](#6).

## Overview

ATLAHS implements a multi-stage pipeline that transforms real-world application execution into network simulation models. The system supports three application domains (AI, HPC, Storage) and converts their communication patterns into standardized GOAL (Group Operation Assembly Language) files that can be consumed by multiple simulation backends.

## High-Level System Architecture

The ATLAHS toolchain follows a three-tier architecture with clear separation between application domains, intermediate representation, and simulation backends:

```mermaid
graph TD
    subgraph "Application Layer"
        AI_APPS["AI Applications<br/>apps/ai/"]
        HPC_APPS["HPC Applications<br/>apps/hpc/"]
        STORAGE_APPS["Storage Applications<br/>DirectDriveSim"]
    end

    subgraph "Tracing & Instrumentation"
        NCCL_TRACE["NCCL Tracing<br/>nccl_nvtx_v2.20.5/<br/>nsys profiling"]
        PMPI_TRACE["PMPI Tracing<br/>MPI call interception"]
        BLOCKIO_TRACE["Block I/O Tracing<br/>block-io-tracer/"]
    end

    subgraph "GOAL Generation Layer"
        AI_GOAL["AI GOAL Generator<br/>goal_gen/ai/<br/>get_traced_events.py"]
        HPC_GOAL["HPC GOAL Generator<br/>goal_gen/hpc/"]
        STORAGE_GOAL["Storage GOAL Generator<br/>goal_gen/storage/<br/>DirectDriveSim/"]
    end

    subgraph "Simulation Backend Layer"
        LGS["LogGOPSim<br/>sim/LogGOPSim/"]
        HTSIM["HTSim<br/>sim/htsim-backend/"]
        ASTRASIM["AstraSim<br/>apps/ai/astra-sim/"]
    end

    subgraph "Orchestration & Control"
        ENTRYPOINT["entrypoint.sh<br/>Docker entry point"]
        BUILD_PY["scripts/build.py<br/>Component builder"]
        RUN_PY["scripts/run.py<br/>Execution orchestrator"]
        PLOT_PY["scripts/plot.py<br/>Result visualization"]
    end

    AI_APPS --> NCCL_TRACE
    HPC_APPS --> PMPI_TRACE
    STORAGE_APPS --> BLOCKIO_TRACE

    NCCL_TRACE --> AI_GOAL
    PMPI_TRACE --> HPC_GOAL
    BLOCKIO_TRACE --> STORAGE_GOAL

    AI_GOAL --> LGS
    AI_GOAL --> HTSIM
    AI_GOAL --> ASTRASIM
    HPC_GOAL --> LGS
    HPC_GOAL --> HTSIM
    STORAGE_GOAL --> LGS
    STORAGE_GOAL --> HTSIM

    ENTRYPOINT --> BUILD_PY
    ENTRYPOINT --> RUN_PY
    ENTRYPOINT --> PLOT_PY
```

Sources: [.gitmodules:1-49](), [README.md:17-21](), [entrypoint.sh:1-87]()

## Application Domain Architecture

The system supports three distinct application domains, each with its own collection of reference applications and tracing methodologies:

```mermaid
graph TB
    subgraph "AI Domain (apps/ai/)"
        MEGATRON["Megatron-LM/<br/>Large language model training"]
        DLRM["dlrm/<br/>Recommendation models"]
        MMADA["MMaDA/<br/>Multi-modal applications"]
        VLLM["vllm/<br/>Inference serving"]
        ASTRASIM_APP["astra-sim/<br/>AI training simulation"]
    end

    subgraph "HPC Domain (apps/hpc/)"
        LAMMPS["lammps/<br/>Molecular dynamics"]
        LULESH["lulesh/<br/>Shock hydrodynamics"]
        HPCG["hpcg/<br/>High Performance Conjugate Gradient"]
        CLOVERLEAF["CloverLeaf_ref/<br/>Hydrodynamics mini-app"]
        MILC["milc_qcd/<br/>Quantum chromodynamics"]
        ICON["icon/<br/>Weather/climate modeling"]
    end

    subgraph "HPC Dependencies (apps/hpc/deps/)"
        HDF5["hdf5/<br/>Data format library"]
        NETCDF_C["netcdf-c/<br/>NetCDF C library"]
        NETCDF_F["netcdf-fortran/<br/>NetCDF Fortran library"]
    end

    subgraph "Storage Domain"
        DIRECTDRIVE["DirectDriveSim/<br/>Azure Direct Drive simulation"]
    end

    LAMMPS -.-> HDF5
    ICON -.-> NETCDF_C
    ICON -.-> NETCDF_F
    NETCDF_F -.-> NETCDF_C
    NETCDF_C -.-> HDF5
```

Sources: [.gitmodules:7-48](), [goal_gen/storage/README.md:1-7]()

## GOAL Generation Pipeline Architecture

The GOAL generation system transforms domain-specific traces into a unified intermediate representation:

```mermaid
graph LR
    subgraph "AI GOAL Pipeline (goal_gen/ai/)"
        NSYS_REPORTS["*.nsys-rep<br/>Nsight Systems reports"]
        SQLITE_CONV["nsys_reports_to_sqlite.sh<br/>SQLite conversion"]
        SQLITE_DB["*.sqlite<br/>Trace database"]
        TRACE_PARSER["get_traced_events.py<br/>Event extraction"]
        AI_GOAL_FILE["InterNode_MicroEvents_Dependency.goal<br/>AI GOAL output"]
    end

    subgraph "Storage GOAL Pipeline (goal_gen/storage/)"
        BIO_TRACES["Block I/O traces<br/>bpftrace output"]
        DIRECTDRIVE_SIM["DirectDriveSim/<br/>Storage simulator"]
        STORAGE_GOAL_FILE["*.goal<br/>Storage GOAL output"]
    end

    subgraph "Configuration & Profiling"
        NODE_GPU_CONFIG["config_node_gpu.yaml<br/>Hardware topology"]
        NPKIT_SIMPLE["npkit_benchmark_results/<br/>Simple protocol timings"]
        NPKIT_LL["npkit_benchmark_results/<br/>LL protocol timings"]
    end

    NSYS_REPORTS --> SQLITE_CONV
    SQLITE_CONV --> SQLITE_DB
    SQLITE_DB --> TRACE_PARSER
    NODE_GPU_CONFIG --> TRACE_PARSER
    NPKIT_SIMPLE --> TRACE_PARSER
    NPKIT_LL --> TRACE_PARSER
    TRACE_PARSER --> AI_GOAL_FILE

    BIO_TRACES --> DIRECTDRIVE_SIM
    DIRECTDRIVE_SIM --> STORAGE_GOAL_FILE
```

Sources: [goal_gen/ai/README.md:103-118](), [goal_gen/storage/README.md:1-7]()

## Simulation Backend Architecture

The system provides three simulation backends with different levels of fidelity and specialization:

```mermaid
graph TD
    subgraph "Input Processing"
        GOAL_TEXT["*.goal<br/>Text format"]
        GOAL_BIN["*.bin<br/>Binary format"]
        CHAKRA_FILES["*.et<br/>Chakra execution traces"]
    end

    subgraph "LogGOPSim Backend (sim/LogGOPSim/)"
        LGS_TXT2BIN["txt2bin<br/>Format converter"]
        LGS_CORE["loggopsim<br/>Flow-level simulator"]
        LGS_PARSER["schedule_parser<br/>GOAL schedule parser"]
    end

    subgraph "HTSim Backend (sim/htsim-backend/)"
        HTSIM_CORE["main<br/>Packet-level simulator"]
        UEC_PROTO["uec.cpp<br/>UEC congestion control"]
        NDP_PROTO["ndp.cpp<br/>NDP protocol"]
        FATTREE_TOPO["fattree_topology.cpp<br/>Fat-tree topology"]
        LEAFSPINE_TOPO["leafspine_topology.cpp<br/>Leaf-spine topology"]
    end

    subgraph "AstraSim Backend (apps/ai/astra-sim/)"
        ASTRA_CORE["astra-sim<br/>AI training simulator"]
        ASTRA_SYS["astrasim_sys.json<br/>System configuration"]
        ASTRA_NET["astrasim_network.yml<br/>Network configuration"]
    end

    GOAL_TEXT --> LGS_TXT2BIN
    LGS_TXT2BIN --> GOAL_BIN
    GOAL_BIN --> LGS_CORE
    LGS_PARSER --> LGS_CORE

    GOAL_BIN --> HTSIM_CORE
    UEC_PROTO --> HTSIM_CORE
    NDP_PROTO --> HTSIM_CORE
    FATTREE_TOPO --> HTSIM_CORE
    LEAFSPINE_TOPO --> HTSIM_CORE

    CHAKRA_FILES --> ASTRA_CORE
    ASTRA_SYS --> ASTRA_CORE
    ASTRA_NET --> ASTRA_CORE
```

Sources: [sim/README.md:1-7](), [.gitmodules:40-42]()

## Build and Execution Control Flow

The system orchestrates builds and executions through a hierarchical script architecture:

```mermaid
graph TD
    subgraph "Docker Entry Point (entrypoint.sh)"
        ENTRY_BUILD["build option<br/>Lines 32-54"]
        ENTRY_RUN["run option<br/>Lines 56-74"]
        ENTRY_PLOT["plot option<br/>Lines 75-77"]
    end

    subgraph "Build System (scripts/build.py)"
        BUILD_R["build.py -r<br/>Required components"]
        BUILD_T["build.py -t<br/>Tracing components"]
    end

    subgraph "Execution System (scripts/run.py)"
        RUN_Q["run.py -q<br/>Quick validation"]
        RUN_F["run.py -f<br/>Full reproduction"]
    end

    subgraph "Analysis System (scripts/plot.py)"
        PLOT_GEN["plot.py<br/>Result visualization"]
    end

    subgraph "Environment Variables"
        HDF5_DIR["HDF5_INSTALL_DIR<br/>Line 5"]
        NETCDF_C_DIR["NETCDF_C_INSTALL_DIR<br/>Line 6"]
        NETCDF_F_DIR["NETCDF_FORTRAN_INSTALL_DIR<br/>Line 7"]
        DATA_DIR["DATA_DIR=/workspace/data<br/>Line 29"]
    end

    ENTRY_BUILD --> BUILD_R
    ENTRY_BUILD --> BUILD_T
    ENTRY_RUN --> RUN_Q
    ENTRY_RUN --> RUN_F
    ENTRY_PLOT --> PLOT_GEN

    HDF5_DIR --> BUILD_R
    NETCDF_C_DIR --> BUILD_R
    NETCDF_F_DIR --> BUILD_R
    DATA_DIR --> RUN_Q
    DATA_DIR --> RUN_F
    DATA_DIR --> PLOT_GEN
```

Sources: [entrypoint.sh:4-29](), [entrypoint.sh:32-77]()

## File System Organization

The ATLAHS codebase follows a domain-driven directory structure that separates concerns across application types, generation tools, and simulation backends:

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `apps/ai/` | AI applications and frameworks | Megatron-LM, vLLM, DLRM, MMaDA |
| `apps/hpc/` | HPC applications and benchmarks | LAMMPS, LULESH, HPCG, CloverLeaf |
| `apps/hpc/deps/` | HPC library dependencies | HDF5, NetCDF-C, NetCDF-Fortran |
| `goal_gen/ai/` | AI trace to GOAL conversion | `get_traced_events.py`, NCCL toolchain |
| `goal_gen/storage/` | Storage trace to GOAL conversion | DirectDriveSim, block-io-tracer |
| `sim/LogGOPSim/` | Flow-level network simulation | LogGOPSim simulator, txt2bin utility |
| `sim/htsim-backend/` | Packet-level network simulation | HTSim simulator, protocol implementations |
| `scripts/` | Build and execution orchestration | `build.py`, `run.py`, `plot.py` |

Sources: [README.md:17-21](), [.gitmodules:1-49]()

## Data Flow and Integration Points

The ATLAHS system processes data through several well-defined transformation stages, each with specific input/output formats and integration points. The `.goal` file format serves as the primary intermediate representation, enabling interoperability between different domain-specific tracers and multiple simulation backends. The Docker environment provides a unified execution context that manages dependencies and orchestrates the entire pipeline from application tracing through simulation to result analysis.

Sources: [README.md:24-55](), [entrypoint.sh:1-87]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/ai/dockerfiles/Dockerfile.common](apps/ai/dockerfiles/Dockerfile.common)
- [apps/ai/dockerfiles/Dockerfile.vllm](apps/ai/dockerfiles/Dockerfile.vllm)
- [entrypoint.sh](entrypoint.sh)

</details>



This document explains the Docker-based execution environment that serves as the primary interface for running the ATLAHS toolchain. The Docker environment provides a consistent, reproducible platform for building applications, running simulations, and generating results. For information about the overall system architecture, see [System Architecture](#1.1). For building-specific details, see [Building the System](#2.1).

## Container Architecture

The ATLAHS Docker environment is built around a single unified container that includes all necessary dependencies for AI, HPC, and storage applications. The container architecture centers on the `entrypoint.sh` script which serves as the main orchestrator for all operations.

**Docker Container Structure**
```mermaid
graph TD
    subgraph "Docker Container"
        ENTRYPOINT["entrypoint.sh<br/>Main Orchestrator"]
        
        subgraph "Python Scripts (/workspace/scripts/)"
            BUILD["build.py<br/>Application builder"]
            RUN["run.py<br/>Experiment runner"]
            PLOT["plot.py<br/>Result visualizer"]
        end
        
        subgraph "Application Dependencies"
            AI_DEPS["AI Dependencies<br/>PyTorch, NCCL, Flash Attention"]
            HPC_DEPS["HPC Dependencies<br/>HDF5, NetCDF, MPI"]
            SIM_DEPS["Simulator Dependencies<br/>C++ build tools"]
        end
        
        subgraph "Data Management"
            WORKSPACE["/workspace<br/>Host mount point"]
            DATA_DIR["/workspace/data<br/>Experiment data"]
        end
    end
    
    subgraph "Host System"
        HOST_DIR["Project Directory<br/>$(pwd)"]
    end

    ENTRYPOINT --> BUILD
    ENTRYPOINT --> RUN
    ENTRYPOINT --> PLOT
    
    BUILD --> AI_DEPS
    BUILD --> HPC_DEPS
    BUILD --> SIM_DEPS
    
    RUN --> DATA_DIR
    PLOT --> DATA_DIR
    
    HOST_DIR --> WORKSPACE
```

Sources: [README.md:27-55](), [entrypoint.sh:1-87]()

## Entrypoint Operations

The `entrypoint.sh` script provides a unified command-line interface for all ATLAHS operations. It validates arguments, sets up environment variables, and routes commands to appropriate Python scripts.

**Command Routing Architecture**
```mermaid
graph TD
    USER["docker run atlahs <option> <args>"]
    
    ENTRYPOINT["entrypoint.sh"]
    
    subgraph "Build Operations"
        BUILD_R["build -r<br/>build.py -r -v"]
        BUILD_T["build -t<br/>build.py -t -v"]
    end
    
    subgraph "Run Operations"
        RUN_Q["run -q<br/>run.py -v -q -d"]
        RUN_F["run -f<br/>run.py -v -f -d"]
    end
    
    subgraph "Analysis Operations"
        PLOT_OP["plot<br/>plot.py -d"]
    end
    
    USER --> ENTRYPOINT
    ENTRYPOINT --> BUILD_R
    ENTRYPOINT --> BUILD_T
    ENTRYPOINT --> RUN_Q
    ENTRYPOINT --> RUN_F
    ENTRYPOINT --> PLOT_OP
```

The entrypoint script handles three main operation types:

| Operation | Arguments | Purpose | Python Script Called |
|-----------|-----------|---------|---------------------|
| `build` | `-r` | Build required applications for reproduction | `build.py -r -v` |
| `build` | `-t` | Build all applications for tracing | `build.py -t -v` |
| `run` | `-q` | Quick validation test | `run.py -v -q -d $DATA_DIR` |
| `run` | `-f` | Full reproduction run | `run.py -v -f -d $DATA_DIR` |
| `plot` | (none) | Generate visualizations | `plot.py -d $DATA_DIR` |

Sources: [entrypoint.sh:31-82]()

## Environment Variable Management

The entrypoint script manages several critical environment variables for HPC dependencies and data directories:

**HPC Dependencies Configuration**
```mermaid
graph LR
    subgraph "Environment Variables"
        HDF5["HDF5_INSTALL_DIR<br/>/workspace/apps/hpc/deps/hdf5/install"]
        NETCDF_C["NETCDF_C_INSTALL_DIR<br/>/workspace/apps/hpc/deps/netcdf-c/install"]
        NETCDF_F["NETCDF_FORTRAN_INSTALL_DIR<br/>/workspace/apps/hpc/deps/netcdf-fortran/install"]
        DATA["DATA_DIR<br/>/workspace/data"]
    end
    
    subgraph "Build System"
        BUILD_SCRIPTS["build.py<br/>HPC application builds"]
    end
    
    subgraph "Runtime System"
        RUN_SCRIPTS["run.py<br/>Experiment execution"]
    end
    
    HDF5 --> BUILD_SCRIPTS
    NETCDF_C --> BUILD_SCRIPTS
    NETCDF_F --> BUILD_SCRIPTS
    DATA --> RUN_SCRIPTS
```

The script sets default values for HPC library installation paths but allows override via Docker environment variables:
- `HDF5_INSTALL_DIR`: HDF5 library installation directory
- `NETCDF_C_INSTALL_DIR`: NetCDF C library installation directory  
- `NETCDF_FORTRAN_INSTALL_DIR`: NetCDF Fortran library installation directory
- `DATA_DIR`: Base directory for experiment data storage

Sources: [entrypoint.sh:4-10](), [entrypoint.sh:29]()

## Docker Image Variants

The ATLAHS system includes specialized Docker configurations for different application domains:

**AI Application Containers**
The AI-focused containers include comprehensive Python ML stacks and specialized libraries:

| Component | Purpose | Key Dependencies |
|-----------|---------|------------------|
| PyTorch Base | Core ML framework | `nvcr.io/nvidia/pytorch:24.10-py3` |
| DLRM/Chakra | Recommendation models | `mlperf-logging`, `chakra`, `param` |
| HolisticTraceAnalysis | Trace processing | `HTA`, custom patches |
| Flash Attention | Efficient attention | `flash-attn`, `nvtx` |
| Transformers | Language models | `transformers`, `tokenizers` |

The vLLM-specific container extends this with inference-focused dependencies:
- OpenAI API compatibility (`openai>=1.52.0`)
- Grammar-constrained generation (`xgrammar`, `outlines`)
- Monitoring and observability (`prometheus_client`)

Sources: [apps/ai/dockerfiles/Dockerfile.common:1-44](), [apps/ai/dockerfiles/Dockerfile.vllm:1-96]()

## Volume Mounting and Data Flow

The Docker environment uses volume mounting to provide seamless integration between the host filesystem and container operations:

**Data Flow Architecture**
```mermaid
graph TD
    subgraph "Host System"
        HOST_PROJECT["Host Project Directory<br/>$(pwd)"]
        HOST_DATA["Host Data Output<br/>./data/"]
    end
    
    subgraph "Docker Container"
        WORKSPACE_MOUNT["/workspace<br/>Volume Mount Point"]
        DATA_DIR_INTERNAL["/workspace/data<br/>Internal Data Directory"]
        
        subgraph "Script Operations"
            BUILD_SCRIPTS["build.py<br/>Compiles to /workspace"]
            RUN_SCRIPTS["run.py<br/>Downloads to DATA_DIR"]
            PLOT_SCRIPTS["plot.py<br/>Reads from DATA_DIR"]
        end
    end
    
    HOST_PROJECT --> WORKSPACE_MOUNT
    WORKSPACE_MOUNT --> BUILD_SCRIPTS
    WORKSPACE_MOUNT --> DATA_DIR_INTERNAL
    DATA_DIR_INTERNAL --> RUN_SCRIPTS
    DATA_DIR_INTERNAL --> PLOT_SCRIPTS
    DATA_DIR_INTERNAL --> HOST_DATA
```

The standard Docker invocation pattern mounts the current directory to `/workspace`:
```bash
docker run --user $(id -u):$(id -g) -v $(pwd):/workspace atlahs <command>
```

This mounting strategy ensures:
- Build artifacts persist on the host system
- Downloaded trace data is accessible after container exit
- Generated plots and results are available for analysis
- File permissions match the host user

Sources: [README.md:41-50](), [entrypoint.sh:29]()

## Process Cleanup and Exit Handling

The entrypoint script includes cleanup procedures to ensure proper container shutdown:

```bash
# Kill all wget processes
pkill -9 wget
# Exit the script  
exit 0
```

This cleanup handles the termination of background download processes that may be spawned during trace data retrieval operations. The explicit process killing prevents containers from hanging on exit when network operations are in progress.

Sources: [entrypoint.sh:84-87]()

---

# Page: Getting Started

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

# Page: Building the System

# Building the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build.py](scripts/build.py)

</details>



This document provides a comprehensive guide to building the ATLAHS system using the automated build infrastructure. The build system handles compilation of network simulators, profiling libraries, and applications required for tracing and validation experiments.

For information about running the system after building, see [Quick Validation Run](#2.2). For application-specific build details, see [Applications](#3).

## Build Overview

The ATLAHS build system is implemented in [scripts/build.py]() and provides two distinct build modes depending on your intended use case:

| Build Mode | Flag | Purpose | Components Built |
|------------|------|---------|------------------|
| **Reproduce** | `-r` | Reproduce published results | Simulators only |
| **Trace** | `-t` | Generate new traces and GOAL files | Simulators + applications + profiling tools |

## Build Architecture

The build system orchestrates compilation of multiple independent components across the ATLAHS toolchain:

```mermaid
graph TD
    subgraph "build.py Entry Points"
        buildapps["build_apps()"]
        reproduce["-r --reproduce"]
        trace["-t --trace"]
    end

    subgraph "Simulator Components"
        lgs["build_loggopsim()"]
        htsim["build_htsim()"]  
        astrasim["build_astrasim()"]
        buildsims["build_sims()"]
    end

    subgraph "Application Components"
        liballprof["build_liballprof()"]
        liballprof2["build_liballprof2()"]
        schedgen["build_schedgen()"]
        hpcgoalgen["build_hpc_goal_gen()"]
        hpcapps["build_hpc_apps()"]
        allapps["build_all_apps()"]
    end

    buildapps --> reproduce
    buildapps --> trace
    reproduce --> buildsims
    trace --> allapps

    buildsims --> lgs
    buildsims --> htsim
    buildsims --> astrasim

    allapps --> hpcgoalgen
    allapps --> hpcapps
    hpcgoalgen --> liballprof
    hpcgoalgen --> liballprof2
    hpcgoalgen --> schedgen
```

**Build System Architecture**: The main `build_apps()` function routes to either reproduce or trace mode, which then orchestrate building of appropriate component subsets.

Sources: [scripts/build.py:199-215](), [scripts/build.py:106-111](), [scripts/build.py:190-197]()

## Simulator Build Process

When building simulators, the system compiles three distinct simulation backends, each with specific build requirements:

```mermaid
graph LR
    subgraph "LogGOPSim Build"
        lgsmake["make clean && make all"]
        lgsbins["LogGOPSim + txt2bin"]
    end

    subgraph "HTSim Build"  
        htmake["make clean && make -j 8"]
        htdcmake["datacenter/make -j 8"]
        htbins["HTSim binaries"]
    end

    subgraph "AstraSim Build"
        astrabuild["bash build.sh"]
        astrabins["AstraSim_Analytical_*"]
        astrarun["run_network_analytical.sh"]
    end

    lgsmake --> lgsbins
    htmake --> htdcmake
    htdcmake --> htbins  
    astrabuild --> astrabins
    astrabins --> astrarun
```

**Simulator Build Dependencies**: Each simulator has distinct build processes and output binaries that are validated after compilation.

Sources: [scripts/build.py:40-58](), [scripts/build.py:60-77](), [scripts/build.py:79-104]()

### LogGOPSim Build Details

The `build_loggopsim()` function builds the flow-level network simulator:

- **Directory**: `sim/LogGOPSim` 
- **Build commands**: `make clean` followed by `make all`
- **Output binaries**: `LogGOPSim` (main simulator) and `txt2bin` (converter utility)
- **Skip condition**: Existing `LogGOPSim` binary triggers build skip

Sources: [scripts/build.py:40-58]()

### HTSim Build Details

The `build_htsim()` function builds the packet-level network simulator:

- **Directory**: `sim/htsim-backend/sim`
- **Build process**: Two-stage compilation of main simulator and datacenter components
- **Parallel compilation**: Uses `-j 8` for faster builds
- **Components**: Main HTSim binary plus datacenter topology implementations

Sources: [scripts/build.py:60-77]()

### AstraSim Build Details

The `build_astrasim()` function builds the AI training simulator:

- **Directory**: `apps/ai/astra-sim/build/astra_analytical/`
- **Build script**: Uses provided `build.sh` script
- **Output binaries**: `AstraSim_Analytical_Congestion_Aware` and `AstraSim_Analytical_Congestion_Unaware`
- **Additional setup**: Copies run script to examples directory

Sources: [scripts/build.py:79-104]()

## Application Build Process

The trace mode (`-t`) builds additional components required for generating GOAL files from application traces:

```mermaid
graph TD
    subgraph "Profiling Libraries"
        allprof1["liballprof/.libs/liballprof.so"]
        allprof1f77["liballprof/.libs/liballprof_f77.so"] 
        allprof2["liballprof2/liballprof.so"]
        allprof2f77["liballprof2/liballprof_f77.so"]
    end

    subgraph "Schedule Generation"
        schedgenbin["Schedgen/schedgen"]
    end

    subgraph "HPC Applications"
        cloverleaf["CloverLeaf"]
        buildapps["build_apps.py -v -j 16 --app cloverleaf"]
    end

    allprof1 --> schedgenbin
    allprof2 --> schedgenbin
    schedgenbin --> buildapps
    buildapps --> cloverleaf
```

**Application Build Dependencies**: Profiling libraries are built first, followed by schedule generation tools, then HPC applications.

Sources: [scripts/build.py:169-187](), [scripts/build.py:113-151](), [scripts/build.py:152-166]()

### Profiling Library Build

Two versions of the `liballprof` profiling library are built:

**liballprof** ([scripts/build.py:113-133]()):
- Uses autotools build system (`autoreconf -i` and `bash setup.sh`)
- Outputs: `.libs/liballprof.so` and `.libs/liballprof_f77.so`

**liballprof2** ([scripts/build.py:134-151]()):
- Uses simple Makefile (`make`)
- Outputs: `liballprof.so` and `liballprof_f77.so`

### Schedule Generator Build

The `build_schedgen()` function compiles the schedule generation utility:
- **Directory**: `Schedgen`
- **Build**: Simple `make` command
- **Output**: `schedgen` binary

Sources: [scripts/build.py:152-166]()

## Build Execution

To build the system, execute the build script from the repository root:

```bash
# For reproducing results (simulators only)
python3 scripts/build.py -r -v

# For tracing and GOAL generation (full build)
python3 scripts/build.py -t -v
```

The `-v` flag enables verbose output with colored status messages indicating build progress and completion.

## Build Validation

The build system includes automatic validation to ensure all required binaries are created:

| Component | Required Binaries | Validation Logic |
|-----------|------------------|------------------|
| LogGOPSim | `LogGOPSim`, `txt2bin` | Assert files exist after build |
| HTSim | HTSim binaries, datacenter components | Successful make completion |
| AstraSim | `AstraSim_Analytical_Congestion_Aware`, `AstraSim_Analytical_Congestion_Unaware` | Assert both binaries exist |
| liballprof | `.libs/liballprof.so`, `.libs/liballprof_f77.so` | Assert shared objects exist |
| Schedgen | `schedgen` | Assert binary exists |

Build failures result in assertion errors that halt the build process with clear error messages.

Sources: [scripts/build.py:54-55](), [scripts/build.py:95-96](), [scripts/build.py:128-129](), [scripts/build.py:163]()

---

# Page: Quick Validation Run

# Quick Validation Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [entrypoint.sh](entrypoint.sh)
- [scripts/plot.py](scripts/plot.py)
- [scripts/run.py](scripts/run.py)
- [scripts/run_simulator.py](scripts/run_simulator.py)
- [scripts/run_validation_exp.py](scripts/run_validation_exp.py)

</details>



This page describes how to perform a quick validation test to verify that the ATLAHS system is functioning correctly. The quick validation run downloads a small subset of representative traces and exercises the complete toolchain pipeline from trace processing through simulation to validation.

For information about building the system components, see [Building the System](#2.1). For comprehensive validation experiments covering all traces, see [Validation Experiments](#7.1).

## Purpose and Workflow

The quick validation run serves as a functional test that verifies the ATLAHS toolchain can:
- Download traces from the SPCL storage server
- Convert raw application traces to GOAL format
- Execute multiple simulation backends (LogGOPSim, HTSim, AstraSim)
- Compare simulation predictions against measured runtimes
- Generate validation results in CSV format

The test uses a minimal set of traces to complete quickly while still exercising all major system components.

## Quick Test Execution Flow

```mermaid
graph TD
    subgraph "Docker Entry Point"
        ENTRY["entrypoint.sh"] --> RUN_Q["run -q command"]
    end
    
    subgraph "Main Controller"
        RUN_Q --> RUN_PY["scripts/run.py"]
        RUN_PY --> QUICK_TEST["run_quick_test()"]
    end
    
    subgraph "Data Acquisition"
        QUICK_TEST --> DOWNLOAD["download_data()"]
        DOWNLOAD --> AI_TRACES["AI Traces Download"]
        DOWNLOAD --> HPC_TRACES["HPC Traces Download"] 
        DOWNLOAD --> ASTRASIM_TRACES["AstraSim Traces Download"]
    end
    
    subgraph "Validation Execution"
        AI_TRACES --> VAL_AI["run_validation_exp.py -t ai"]
        HPC_TRACES --> VAL_HPC["run_validation_exp.py -t hpc"]
        VAL_AI --> AI_RESULTS["AI Results CSV"]
        VAL_HPC --> HPC_RESULTS["HPC Results CSV"]
    end
    
    QUICK_TEST --> VAL_AI
    QUICK_TEST --> VAL_HPC
```

Sources: [entrypoint.sh:62-67](), [scripts/run.py:165-194](), [scripts/run_validation_exp.py:224-365]()

## Trace Download Process

The quick test downloads a curated subset of traces from the SPCL storage server:

| Application Type | Traces Downloaded | Purpose |
|------------------|-------------------|---------|
| AI Workloads | `llama/Llama7B_N4_GPU16_TP1_PP1_DP16_BS32`<br/>`llama/Llama7B_N32_GPU128_PP1_DP128_7B_BS128` | Test NCCL trace processing and AI simulation |
| HPC Workloads | `lulesh/lulesh_8`<br/>`icon/icon_8`<br/>`hpcg/hpcg_8` | Test MPI trace processing and HPC simulation |
| AstraSim Workloads | `Llama7B_N4_GPU16_TP1_PP1_DP16_BS32`<br/>`Llama7B_N32_GPU128_PP1_DP128_7B_BS128` | Test Chakra format and AstraSim backend |

The download process uses `wget` with recursive flags to fetch trace directories from `http://storage2.spcl.ethz.ch/traces/`.

Sources: [scripts/run.py:36-39](), [scripts/run.py:61-148]()

## Validation Pipeline Architecture

```mermaid
graph TD
    subgraph "Trace Processing"
        RAW_AI["Raw AI Traces<br/>(nsys_reports/)"] --> NCCL_GOAL["convert_raw_traces_to_bin_for_ai()"]
        RAW_HPC["Raw HPC Traces<br/>(mpi_traces/)"] --> PMPI_GOAL["convert_raw_traces_to_bin_for_hpc()"]
        NCCL_GOAL --> BIN_AI["*.bin files"]
        PMPI_GOAL --> BIN_HPC["*.bin files"]
    end
    
    subgraph "Simulation Backends"
        BIN_AI --> LGS_AI["run_lgs_simulator()"]
        BIN_HPC --> LGS_HPC["run_lgs_simulator()"]
        BIN_AI --> HTSIM_AI["HTSim UEC Protocol"]
        BIN_HPC --> HTSIM_HPC["HTSim UEC Protocol"]
        RAW_AI --> ASTRASIM["run_astrasim_simulator()"]
    end
    
    subgraph "Runtime Extraction"
        RAW_AI --> AI_RUNTIME["get_real_runtime_for_ai_traces()"]
        RAW_HPC --> HPC_RUNTIME["get_real_runtime_for_hpc_traces()"]
    end
    
    subgraph "Validation Results"
        LGS_AI --> CSV_LGS["atlahs_lgs.csv"]
        HTSIM_AI --> CSV_HTSIM["atlahs_htsim.csv"]
        ASTRASIM --> CSV_ASTRA["astra_sim.csv"]
        AI_RUNTIME --> CSV_MEASURED["measured.csv"]
        HPC_RUNTIME --> CSV_MEASURED
    end
```

Sources: [scripts/run_validation_exp.py:224-365](), [scripts/run_simulator.py:250-306](), [scripts/run_simulator.py:285-306]()

## Simulator Configuration and Execution

### LogGOPSim Execution

The validation run uses LogGOPSim with application-specific configurations:

```mermaid
graph LR
    subgraph "LGS Configuration"
        CONFIG_AI["lgs_ai_config.yaml<br/>L=5000, o=250, g=5, G=0.04"]
        CONFIG_HPC["lgs_hpc_config.yaml<br/>L=5000, o=250, g=5, G=0.04"]
    end
    
    subgraph "LGS Execution"
        BIN_FILE["workload.bin"] --> LGS_EXEC["/workspace/sim/LogGOPSim/LogGOPSim"]
        CONFIG_AI --> LGS_EXEC
        CONFIG_HPC --> LGS_EXEC
        LGS_EXEC --> RUNTIME_NS["Predicted Runtime (ns)"]
    end
    
    subgraph "Runtime Parsing"
        RUNTIME_NS --> REGEX["Pattern: [hH]ost \\d+: (\\d+)"]
        REGEX --> MAX_TIME["max(host_times)"]
    end
```

The LogGOPSim command executed is:
```bash
{LGS_EXEC} -b {bin_file} -L {L} -o {o} -g {g} -G {G} -O {O} -S {S} -f {bin_file}
```

Sources: [scripts/run_simulator.py:121-152](), [scripts/run_simulator.py:105-114](), [scripts/run_validation_exp.py:14]()

### HTSim Execution

HTSim runs with different topology configurations based on application type:

| Application Type | Topology | Link Speed | LGS Offset |
|------------------|----------|------------|------------|
| AI | `leaf_spine_1024.topo` | 200000 Mbps | 0 |
| HPC | `leaf_spine_1024_hpc.topo` | 43000 Mbps | 5000 |

The HTSim command structure:
```bash
{HTSIM_EXEC} -topo {topology} -lgs_o {lgso} -goal {goal_file} 
-linkspeed {linkspeed} -nodes 1024 -strat ecmp_host -mtu 4096 -paths 128 -q 1000000
```

Sources: [scripts/run_validation_exp.py:286-308](), [scripts/run_validation_exp.py:21]()

### AstraSim Execution

For AI workloads, AstraSim processes Chakra execution traces:

```mermaid
graph TD
    subgraph "AstraSim Setup"
        CHAKRA_DIR["workload_dir/chakra/*.et"] --> ENV_WORKLOAD["ASTRA_SIM_WORKLOAD"]
        NETWORK_CONFIG["astrasim_network.yml"] --> ENV_NETWORK["ASTRA_SIM_NETWORK"]
        SYSTEM_CONFIG["astrasim_sys.json"] --> ENV_SYSTEM["ASTRA_SIM_SYSTEM"]
    end
    
    subgraph "Execution"
        ENV_WORKLOAD --> ASTRA_SCRIPT["run_network_analytical.sh"]
        ENV_NETWORK --> ASTRA_SCRIPT
        ENV_SYSTEM --> ASTRA_SCRIPT
        ASTRA_SCRIPT --> CYCLES["Simulation Cycles"]
    end
    
    subgraph "Result Parsing"
        CYCLES --> PATTERN["Pattern: finished, (\\d+) cycle"]
        PATTERN --> MAX_CYCLES["max(cycle_counts)"]
    end
```

Sources: [scripts/run_simulator.py:155-199](), [scripts/run_validation_exp.py:22-23]()

## Runtime Measurement Extraction

### AI Runtime Extraction

For AI workloads, the system extracts measured runtimes from NVIDIA Nsight Systems traces:

1. **SQLite Conversion**: Convert `.nsys-rep` files to SQLite databases using `nsys_reports_to_sqlite.sh`
2. **Runtime Extraction**: Use `get_measured_runtime_ai.py` to parse SQLite databases
3. **Output Parsing**: Extract runtime from script output using pattern `"Measured runtime: (\d+)"`

Sources: [scripts/run_validation_exp.py:154-189](), [scripts/run_validation_exp.py:16-17]()

### HPC Runtime Extraction

For HPC workloads, runtime is calculated from MPI trace timestamps:

1. **Start Time**: Find first `MPI_Init_thread` or `MPI_Init` timestamp
2. **End Time**: Find last `MPI_Finalize` timestamp  
3. **Duration**: `(end_time - start_time) * 1e3` to convert to nanoseconds
4. **Max Runtime**: Take maximum duration across all MPI ranks

Sources: [scripts/run_validation_exp.py:114-151]()

## Output Format and Results

The validation run generates CSV files in `/workspace/data/validation/{ai,hpc}/`:

| File | Content | Format |
|------|---------|--------|
| `measured.csv` | Actual application runtimes | `workload_name,runtime_ns` |
| `atlahs_lgs.csv` | LogGOPSim predictions | `workload_name,runtime_ns` |
| `atlahs_htsim.csv` | HTSim predictions | `workload_name,runtime_ns` |
| `astra_sim.csv` | AstraSim predictions (AI only) | `workload_name,cycles` |
| `trace_sizes.csv` | Trace file sizes (AI only) | `workload_name,goal_size_mib,chakra_size_mib` |

The validation results enable comparison of simulation accuracy across different backends and provide trace size metrics for storage analysis.

Sources: [scripts/run_validation_exp.py:38-54](), [scripts/run_validation_exp.py:207-221](), [scripts/run_simulator.py:78-91]()

## Executing the Quick Validation Run

To perform a quick validation test:

```bash
docker run --user $(id -u):$(id -g) -v $(pwd):/workspace atlahs run -q
```

This command:
1. Mounts the current directory to `/workspace` 
2. Downloads test traces to `/workspace/data/`
3. Runs validation experiments for AI and HPC workloads
4. Generates results in `/workspace/data/validation/`

The quick test typically completes in under 30 minutes and verifies that all system components are functioning correctly.

Sources: [README.md:47-55](), [entrypoint.sh:62-67]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [apps/README.md](apps/README.md)
- [apps/ai/README.md](apps/ai/README.md)
- [apps/ai/patches/megatron_atlahs_trace.patch](apps/ai/patches/megatron_atlahs_trace.patch)
- [apps/ai/patches/mmada_atlahs_trace.patch](apps/ai/patches/mmada_atlahs_trace.patch)
- [apps/hpc/README.md](apps/hpc/README.md)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/hpc/README.md](goal_gen/hpc/README.md)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [sim/README.md](sim/README.md)

</details>



This page provides an overview of the applications supported by ATLAHS across three key domains: AI/machine learning, high-performance computing (HPC), and distributed storage systems. These applications serve as the source workloads for network simulation and analysis within the ATLAHS toolchain.

The applications are instrumented to generate traces that capture their communication patterns, which are then converted to GOAL files for simulation. For detailed information about the tracing process, see [Tracing and Profiling](#4). For information about converting traces to GOAL files, see [GOAL Generation](#5).

## Application Ecosystem Overview

ATLAHS supports applications from three distinct domains, each with specialized tracing and analysis requirements:

### Application Domain Architecture

```mermaid
graph TD
    subgraph "AI Applications"
        MEGATRON["Megatron-LM<br/>apps/ai/Megatron-LM"]
        DLRM["DLRM<br/>apps/ai/dlrm"]
        MMADA["MMaDA<br/>apps/ai/MMaDA"]
        VLLM["vLLM<br/>apps/ai/vllm"]
        ASTRASIM["AstraSim<br/>apps/ai/astra-sim"]
    end

    subgraph "HPC Applications"
        HPCG["HPCG<br/>apps/hpc/hpcg"]
        LULESH["LULESH<br/>apps/hpc/lulesh"]
        LAMMPS["LAMMPS<br/>apps/hpc/lammps"]
        MILC["MILC QCD<br/>apps/hpc/milc_qcd"]
        ICON["ICON<br/>apps/hpc/icon"]
        CLOVERLEAF["CloverLeaf<br/>apps/hpc/CloverLeaf_ref"]
    end

    subgraph "Storage Applications"
        DIRECTDRIVE["DirectDriveSim<br/>goal_gen/storage/DirectDriveSim"]
        UMASS["UMass Traces<br/>External storage traces"]
    end

    subgraph "Dependencies"
        HDF5["HDF5<br/>apps/hpc/deps/hdf5"]
        NETCDFC["NetCDF-C<br/>apps/hpc/deps/netcdf-c"]
        NETCDFFORT["NetCDF-Fortran<br/>apps/hpc/deps/netcdf-fortran"]
    end

    HDF5 --> ICON
    NETCDFC --> ICON
    NETCDFFORT --> ICON
```

Sources: [.gitmodules:1-49](), [apps/README.md:1-20](), [apps/ai/README.md:1-8](), [apps/hpc/README.md:1-10]()

### Application Integration Workflow

```mermaid
graph LR
    subgraph "AI Domain"
        AI_APPS["AI Applications<br/>Megatron, DLRM, MMaDA, vLLM"]
        NCCL_TRACE["NCCL Tracing<br/>nccl_nvtx_v2.20.5"]
        NSYS["Nsight Systems<br/>nsys profile"]
    end

    subgraph "HPC Domain"
        HPC_APPS["HPC Applications<br/>HPCG, LULESH, LAMMPS, etc."]
        PMPI_TRACE["PMPI Tracing<br/>liballprof.so"]
        MPI_CALLS["MPI Call Traces<br/>PMPI interface"]
    end

    subgraph "Storage Domain"
        STORAGE_APPS["Storage Applications<br/>DirectDrive, UMass traces"]
        BLOCKIO_TRACE["Block I/O Tracing<br/>block-io-tracer"]
        IO_EVENTS["I/O Events<br/>bpftrace"]
    end

    subgraph "GOAL Generation"
        AI_GOAL["get_traced_events.py<br/>goal_gen/ai/"]
        HPC_GOAL["schedgen<br/>goal_gen/hpc/Schedgen"]
        STORAGE_GOAL["DirectDriveSim<br/>goal_gen/storage/"]
    end

    AI_APPS --> NCCL_TRACE
    NCCL_TRACE --> NSYS
    NSYS --> AI_GOAL

    HPC_APPS --> PMPI_TRACE
    PMPI_TRACE --> MPI_CALLS
    MPI_CALLS --> HPC_GOAL

    STORAGE_APPS --> BLOCKIO_TRACE
    BLOCKIO_TRACE --> IO_EVENTS
    IO_EVENTS --> STORAGE_GOAL

    AI_GOAL --> GOALFILES["GOAL Files<br/>*.goal, *.bin"]
    HPC_GOAL --> GOALFILES
    STORAGE_GOAL --> GOALFILES
```

Sources: [goal_gen/ai/README.md:1-138](), [goal_gen/hpc/README.md:1-56](), [goal_gen/storage/README.md:1-7]()

## Build System Integration

All applications are integrated into the ATLAHS build system through the `build.py` script, which provides unified compilation and dependency management:

| Application Type | Build Command | Build Location |
|------------------|---------------|----------------|
| AI Applications | `build.py -t` | `apps/ai/` |
| HPC Applications | `build.py -t` | `apps/hpc/` |
| Simulators | `build.py -r` | `sim/` |

The build system handles complex dependency chains, particularly for HPC applications that require scientific computing libraries like HDF5 and NetCDF.

Sources: [apps/hpc/README.md:7-10](), [apps/ai/README.md:5-8]()

## Application Instrumentation

Each application domain uses specialized instrumentation approaches:

### AI Application Instrumentation

AI applications use NCCL instrumentation with NVTX annotations to capture GPU communication patterns:

```mermaid
graph TD
    APP["AI Application<br/>(PyTorch/CUDA)"]
    NCCL["NCCL Library<br/>nccl_nvtx_v2.20.5"]
    NVTX["NVTX Annotations<br/>Custom markers"]
    NSYS_PROF["nsys profile<br/>--trace='nvtx,cuda'"]
    SQLITE["SQLite Files<br/>nsys_reports_to_sqlite.sh"]
    PARSER["get_traced_events.py<br/>Trace parser"]

    APP --> NCCL
    NCCL --> NVTX
    NVTX --> NSYS_PROF
    NSYS_PROF --> SQLITE
    SQLITE --> PARSER
```

Key instrumentation patches are applied to applications:
- **Megatron**: Modified training loop with PyTorch profiler integration [apps/ai/patches/megatron_atlahs_trace.patch:1-160]()
- **MMaDA**: Added NVTX markers for profiling control [apps/ai/patches/mmada_atlahs_trace.patch:1-326]()

Sources: [goal_gen/ai/README.md:25-37](), [apps/ai/patches/megatron_atlahs_trace.patch:1-160](), [apps/ai/patches/mmada_atlahs_trace.patch:1-326]()

### HPC Application Instrumentation  

HPC applications use PMPI (MPI profiling interface) to intercept MPI calls:

```mermaid
graph TD
    HPC_APP["HPC Application<br/>(MPI-based)"]
    LIBALLPROF["liballprof.so<br/>PMPI library"]
    MPI_INTERCEPT["MPI Call Interception<br/>LD_PRELOAD"]
    TRACE_FILES["PMPI Traces<br/>/tmp/*.trace"]
    SCHEDGEN["schedgen<br/>-p trace --traces"]

    HPC_APP --> LIBALLPROF
    LIBALLPROF --> MPI_INTERCEPT
    MPI_INTERCEPT --> TRACE_FILES
    TRACE_FILES --> SCHEDGEN
```

The PMPI trace format captures: `<function>:<start_time>:<other-args>:<end_time>`

Sources: [goal_gen/hpc/README.md:4-35]()

### Storage Application Instrumentation

Storage applications use block I/O tracing to capture storage access patterns:

```mermaid
graph TD
    STORAGE_APP["Storage Application<br/>(I/O intensive)"]
    BLOCKIO["block-io-tracer<br/>BPF-based tracing"]
    IO_TRACE["Block I/O Events<br/>bpftrace output"]
    DIRECTDRIVE["DirectDriveSim<br/>Azure Direct Drive model"]

    STORAGE_APP --> BLOCKIO
    BLOCKIO --> IO_TRACE
    IO_TRACE --> DIRECTDRIVE
```

Sources: [goal_gen/storage/README.md:4-7]()

## Application Configuration

Applications are configured through environment variables and command-line parameters:

### Environment Variables

| Variable | Purpose | Used By |
|----------|---------|---------|
| `LD_PRELOAD` | Library preloading for tracing | All domains |
| `TRACE_DIR` | Output directory for traces | AI applications |
| `HTOR_PMPI_FILE_PREFIX` | PMPI trace output path | HPC applications |
| `CUDA_HOME` | CUDA installation path | AI applications |

### Docker Integration

All applications are containerized with domain-specific Dockerfiles:
- **AI**: `apps/ai/dockerfiles/Dockerfile.common` (Megatron, DLRM, MMaDA)
- **AI**: `apps/ai/dockerfiles/Dockerfile.vllm` (vLLM v0.8.6)
- **HPC**: `apps/hpc/Dockerfile` (base image for all HPC apps)

Sources: [apps/ai/README.md:5-8](), [apps/hpc/README.md:5-6](), [goal_gen/ai/README.md:80-84](), [goal_gen/hpc/README.md:24-29]()

The applications in ATLAHS provide comprehensive coverage of modern distributed computing workloads, enabling realistic network simulation and performance analysis across diverse computational domains.

---

# Page: AI Applications

# AI Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [apps/README.md](apps/README.md)
- [apps/ai/README.md](apps/ai/README.md)
- [apps/ai/megatron_atlahs_trace.patch](apps/ai/megatron_atlahs_trace.patch)
- [apps/ai/mmada_atlahs_trace.patch](apps/ai/mmada_atlahs_trace.patch)
- [apps/ai/patches/megatron_atlahs_trace.patch](apps/ai/patches/megatron_atlahs_trace.patch)
- [apps/ai/patches/mmada_atlahs_trace.patch](apps/ai/patches/mmada_atlahs_trace.patch)
- [apps/ai/scripts/run_dlrm.sh](apps/ai/scripts/run_dlrm.sh)
- [apps/ai/scripts/run_mmada.sh](apps/ai/scripts/run_mmada.sh)
- [apps/hpc/README.md](apps/hpc/README.md)
- [goal_gen/hpc/README.md](goal_gen/hpc/README.md)

</details>



This page documents the AI applications supported by ATLAHS for network simulation testing, including training and inference workloads. These applications serve as test cases for evaluating network simulation accuracy by generating realistic distributed computing communication patterns.

For information about HPC applications, see [HPC Applications](#3.2). For details about tracing these applications, see [AI/NCCL Tracing](#4.1).

## Overview

ATLAHS supports four primary AI applications that represent different categories of distributed machine learning workloads:

| Application | Type | Description | Primary Use Case |
|-------------|------|-------------|------------------|
| **DLRM** | Training | Deep Learning Recommendation Model | Recommendation systems with large embedding tables |
| **Megatron-LM** | Training | Large Language Model training framework | Large-scale transformer model training |
| **MMaDA** | Training | Multi-Modal Diffusion for Autoregressive | Multi-modal AI model training |
| **vLLM** | Inference | Large Language Model inference engine | High-throughput LLM serving |

Sources: [apps/README.md:6-10](), [apps/ai/README.md:1-7]()

## AI Application Ecosystem

```mermaid
graph TD
    subgraph "Docker Images"
        COMMON["Dockerfile.common<br/>DLRM + Megatron + MMaDA"]
        VLLM["Dockerfile.vllm<br/>vLLM v0.8.6"]
    end

    subgraph "Application Sources"
        DLRM_SRC["DLRM<br/>dlrm_s_pytorch.py"]
        MEGATRON_SRC["Megatron-LM<br/>training/training.py"]
        MMADA_SRC["MMaDA<br/>train_mmada_stage3.py"]
        VLLM_SRC["vLLM<br/>Inference Engine"]
    end

    subgraph "Instrumentation Patches"
        DLRM_PATCH["dlrm_atlahs_trace.patch"]
        MEGATRON_PATCH["megatron_atlahs_trace.patch"]
        MMADA_PATCH["mmada_atlahs_trace.patch"]
    end

    subgraph "Execution Scripts"
        DLRM_SCRIPT["run_dlrm.sh"]
        MEGATRON_SCRIPT["run_megatron.sh"]
        MMADA_SCRIPT["run_mmada.sh"]
        VLLM_SCRIPT["run_vllm.sh"]
    end

    COMMON --> DLRM_SRC
    COMMON --> MEGATRON_SRC
    COMMON --> MMADA_SRC
    VLLM --> VLLM_SRC

    DLRM_PATCH --> DLRM_SRC
    MEGATRON_PATCH --> MEGATRON_SRC
    MMADA_PATCH --> MMADA_SRC

    DLRM_SCRIPT --> DLRM_SRC
    MEGATRON_SCRIPT --> MEGATRON_SRC
    MMADA_SCRIPT --> MMADA_SRC
    VLLM_SCRIPT --> VLLM_SRC
```

Sources: [apps/ai/README.md:5-7](), [apps/ai/patches/](), [apps/ai/scripts/]()

## Instrumentation Architecture

All AI applications are instrumented to enable comprehensive tracing of their communication patterns. The instrumentation approach integrates multiple profiling technologies:

```mermaid
graph TD
    subgraph "Application Layer"
        APP["AI Application<br/>(DLRM/Megatron/MMaDA/vLLM)"]
    end

    subgraph "Profiling Integration"
        PYTORCH["PyTorch Profiler<br/>torch.profiler.profile"]
        ET["ExecutionTraceObserver<br/>Execution trace export"]
        NVTX["NVTX Markers<br/>torch.cuda.nvtx.mark"]
    end

    subgraph "System-Level Tracing"
        NSYS["Nsight Systems<br/>nsys profile"]
        NCCL_TRACE["NCCL Tracing<br/>libnccl.so with NVTX"]
    end

    subgraph "Trace Output"
        KINETO["Kineto Traces<br/>kineto_trace_{rank}.json"]
        PYTORCH_ET["PyTorch ET<br/>pytorch_et_{rank}.json"]
        NSYS_REP["Nsys Reports<br/>nsys_report_%h_%p.nsys-rep"]
    end

    APP --> PYTORCH
    APP --> NVTX
    PYTORCH --> ET
    NSYS --> NSYS_REP
    NVTX --> NSYS
    NCCL_TRACE --> NSYS
    PYTORCH --> KINETO
    ET --> PYTORCH_ET
```

### Profiling Components

The instrumentation patches add several key components to enable comprehensive tracing:

**PyTorch Profiler Integration**
- `torch.profiler.profile` with custom scheduling
- `trace_handler` function for exporting Chrome traces
- Kineto trace export to JSON format

**Execution Trace Observer**
- `ExecutionTraceObserver` for detailed execution tracking
- Per-rank trace file generation
- Integration with profiler lifecycle

**NVTX Markers**
- Process ID tracking for correlation
- Training step boundary marking
- Custom event annotation

Sources: [apps/ai/patches/megatron_atlahs_trace.patch:19-31](), [apps/ai/patches/megatron_atlahs_trace.patch:96-119]()

## Execution Environment

### Docker Configuration

AI applications use specialized Docker environments optimized for distributed training:

**Common Dependencies** ([Dockerfile:26-39]())
- MLPerf logging and Chakra framework integration
- HolisticTraceAnalysis for trace processing
- PyTorch ecosystem packages (transformers, tokenizers, flash-attn)
- Distributed training libraries (accelerate, deepspeed)

**Environment Variables**
Key environment variables for distributed execution:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `CUDA_DEVICE_MAX_CONNECTIONS` | Limit CUDA contexts | `1` |
| `NCCL_DEBUG` | NCCL logging level | `WARN` |
| `OMP_NUM_THREADS` | OpenMP threading | `1` |
| `TRACE_DIR` | Trace output directory | `/path/to/traces` |
| `LD_PRELOAD` | NCCL instrumentation | `libnccl.so` |

Sources: [apps/ai/scripts/run_dlrm.sh:11-14](), [apps/ai/scripts/run_mmada.sh:59-62]()

### SLURM Integration

Execution scripts provide SLURM-based distributed launching with automatic resource discovery:

```mermaid
graph LR
    subgraph "SLURM Environment"
        NODES["SLURM_NNODES<br/>Node count"]
        NODELIST["SLURM_JOB_NODELIST<br/>Node names"]
        NODEID["SLURM_NODEID<br/>Node rank"]
        GPUS["SLURM_GPUS_PER_NODE<br/>GPU count"]
    end

    subgraph "Derived Variables"
        WORLD_SIZE["WORLD_SIZE<br/>Total processes"]
        MASTER_ADDR["MASTER_ADDR<br/>Head node"]
        MASTER_PORT["MASTER_PORT<br/>Communication port"]
        NODE_RANK["NODE_RANK<br/>Process rank"]
    end

    subgraph "Launcher Configuration"
        TORCHRUN["torchrun<br/>--nproc_per_node<br/>--nnodes<br/>--master_addr"]
        ACCELERATE["accelerate launch<br/>--num_processes<br/>--num_machines<br/>--machine_rank"]
    end

    NODES --> WORLD_SIZE
    NODELIST --> MASTER_ADDR
    NODEID --> NODE_RANK
    GPUS --> WORLD_SIZE

    WORLD_SIZE --> TORCHRUN
    MASTER_ADDR --> TORCHRUN
    WORLD_SIZE --> ACCELERATE
    MASTER_ADDR --> ACCELERATE
```

Sources: [apps/ai/scripts/run_dlrm.sh:20-26](), [apps/ai/scripts/run_mmada.sh:68-74]()

## Application-Specific Details

### DLRM Configuration

DLRM (Deep Learning Recommendation Model) is configured for distributed training with large embedding tables:

**Architecture Parameters** ([apps/ai/scripts/run_dlrm.sh:42-53]())
- Embedding size: 8 tables of 80,000 entries each
- Sparse feature size: 64 dimensions
- MLP bottom: 128→128→128→128→64
- MLP top: 512→512→512→256→1

**Training Configuration** ([apps/ai/scripts/run_dlrm.sh:55-64]())
- Batch size: 2048 samples
- Backend: NCCL for distributed communication
- Profiling window: batches 10-15

### Megatron-LM Integration

Megatron-LM patches provide comprehensive profiling integration:

**Profiler Lifecycle Management** ([apps/ai/patches/megatron_atlahs_trace.patch:57-65]())
```python
if args.use_pytorch_profiler and iteration == args.profile_step_end:
    prof.stop()
    et.stop()
    et.unregister_callback()
```

**NVTX Marker Integration** ([apps/ai/patches/megatron_atlahs_trace.patch:67-69]())
```python
if args.profile and iteration == args.profile_step_end:
    torch.cuda.nvtx.mark(f"nsys profiling stopped, pid: {pid}")
```

### MMaDA Multi-Modal Training

MMaDA provides multi-modal training with specialized data handling:

**Accelerate Integration** ([apps/ai/patches/mmada_atlahs_trace.patch:44-53]())
- DistributedDataParallelKwargs for unused parameter handling
- Custom timeout configuration for initialization
- Multi-dataloader support for different modalities

**Trace Boundary Control** ([apps/ai/patches/mmada_atlahs_trace.patch:141-152]())
```python
if global_step == trace_start:
    torch.cuda.nvtx.mark(f"nsys profiling start, pid: {os.getpid()}")
if global_step == trace_start + trace_duration:
    torch.cuda.nvtx.mark(f"nsys profiling stopped, pid: {os.getpid()}")
```

Sources: [apps/ai/patches/megatron_atlahs_trace.patch](), [apps/ai/patches/mmada_atlahs_trace.patch](), [apps/ai/scripts/run_dlrm.sh]()

---

# Page: Megatron and Training Launchers

# Megatron and Training Launchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [apps/ai/megatron_atlahs_trace.patch](apps/ai/megatron_atlahs_trace.patch)
- [apps/ai/mmada_atlahs_trace.patch](apps/ai/mmada_atlahs_trace.patch)
- [apps/ai/scripts/run_dlrm.sh](apps/ai/scripts/run_dlrm.sh)
- [apps/ai/scripts/run_megatron.sh](apps/ai/scripts/run_megatron.sh)
- [apps/ai/scripts/run_mmada.sh](apps/ai/scripts/run_mmada.sh)
- [apps/ai/scripts/run_moe.sh](apps/ai/scripts/run_moe.sh)
- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py)

</details>



This page documents the AI training applications and their launcher scripts within the ATLAHS system, specifically focusing on Megatron-LM, Mixture of Experts (MoE), DLRM, and MMaDA training workloads. These applications serve as the source workloads for AI/NCCL tracing and GOAL generation. For information about the tracing process itself, see [AI/NCCL Tracing](#4.1). For details about converting traces to GOAL files, see [AI GOAL Generation](#5.1).

## Training Launcher Scripts Overview

The ATLAHS system provides several SLURM-based training launcher scripts that execute different AI workloads with integrated tracing capabilities:

```mermaid
graph TD
    subgraph "AI Training Scripts"
        MEGATRON["run_megatron.sh<br/>Standard LLM Training"]
        MOE["run_moe.sh<br/>Mixture of Experts Training"]
        DLRM["run_dlrm.sh<br/>Recommendation Model Training"]
        MMADA["run_mmada.sh<br/>Multimodal Training"]
    end
    
    subgraph "Tracing Backends"
        ATLAHS["ATLAHS Tracing<br/>nsys + NCCL NVTX"]
        ASTRASIM["AstraSim Tracing<br/>PyTorch Profiler + Kineto"]
    end
    
    subgraph "Training Frameworks"
        MEGATRON_CORE["Megatron-LM<br/>pretrain_gpt.py"]
        DLRM_CORE["DLRM<br/>dlrm_s_pytorch.py"]
        MMADA_CORE["MMaDA<br/>train_mmada_stage3.py"]
    end
    
    MEGATRON --> ATLAHS
    MEGATRON --> ASTRASIM
    MOE --> ATLAHS
    MOE --> ASTRASIM
    DLRM --> ATLAHS
    MMADA --> ATLAHS
    
    MEGATRON --> MEGATRON_CORE
    MOE --> MEGATRON_CORE
    DLRM --> DLRM_CORE
    MMADA --> MMADA_CORE
```

**Sources**: [apps/ai/scripts/run_megatron.sh:1-325](), [apps/ai/scripts/run_moe.sh:1-332](), [apps/ai/scripts/run_dlrm.sh:1-118](), [apps/ai/scripts/run_mmada.sh:1-191]()

## Megatron-LM Training Configuration

The `run_megatron.sh` script provides standard Megatron-LM training with configurable model sizes and distributed training parameters:

### Model Size Configurations

| Model Size | Hidden Size | Attention Heads | Query Groups | Layers | FFN Hidden Size |
|------------|-------------|-----------------|--------------|--------|-----------------|
| 7B | 4096 | 32 | 32 | 32 | 11008 |
| 13B | 5120 | 40 | 40 | 40 | 13824 |
| 70B | 8192 | 64 | 8 | 80 | 28672 |
| tiny | 128 | 4 | 4 | 4 | 512 |

### Distributed Training Parameters

The launcher configures distributed training through several key parameter groups:

```mermaid
graph LR
    subgraph "Parallelism Configuration"
        TP["TP=1<br/>Tensor Parallel"]
        PP["PP=1<br/>Pipeline Parallel"] 
        DP["DP=GPU_NUM/(TP*PP)<br/>Data Parallel"]
    end
    
    subgraph "Batch Configuration"
        MICRO["MICRO_BATCH_SIZE=1"]
        GLOBAL["GLOBAL_BATCH_SIZE<br/>max(MICRO*DP, 32)"]
    end
    
    subgraph "Training Arguments"
        DIST_ARGS["DISTRIBUTED_ARGS<br/>--tensor-model-parallel-size<br/>--pipeline-model-parallel-size<br/>--distributed-backend nccl"]
        TRAIN_ARGS["TRAINING_ARGS<br/>--micro-batch-size<br/>--global-batch-size<br/>--train-iters 12"]
    end
    
    TP --> DIST_ARGS
    PP --> DIST_ARGS
    MICRO --> TRAIN_ARGS
    GLOBAL --> TRAIN_ARGS
```

**Sources**: [apps/ai/scripts/run_megatron.sh:72-85](), [apps/ai/scripts/run_megatron.sh:131-139](), [apps/ai/scripts/run_megatron.sh:176-188]()

## Mixture of Experts (MoE) Training

The `run_moe.sh` script extends Megatron training with MoE-specific configurations:

### MoE-Specific Parameters

The script adds specialized MoE arguments to the standard Megatron configuration:

```bash
MOE_ARGS=" \
    --num-experts 8 \
    --expert-model-parallel-size ${EP} \
    --moe-router-load-balancing-type aux_loss \
    --moe-router-topk 2 \
    --moe-aux-loss-coeff 1e-2 \
    --moe-grouped-gemm \
    --moe-token-dispatcher-type alltoall \
    "
```

### Pipeline Parallel Configuration

MoE training uses a different parallelism configuration optimized for expert routing:

- **Pipeline Parallel Size**: `PP=8` (vs PP=1 for standard Megatron)
- **Data Parallel**: Adjusted to `DP=$((${GPU_NUM}/${TP}/${PP}))`
- **Expert Parallel**: `EP=1` for expert model parallelism

**Sources**: [apps/ai/scripts/run_moe.sh:75-82](), [apps/ai/scripts/run_moe.sh:257-265]()

## DLRM Training Configuration

The `run_dlrm.sh` script configures Deep Learning Recommendation Model training with NCCL communication patterns:

### DLRM Architecture Parameters

```bash
DLRM_ARGS=" \
       --arch-embedding-size=\"80000-80000-80000-80000-80000-80000-80000-80000\" \
       --arch-sparse-feature-size=64 \
       --arch-mlp-bot=\"128-128-128-128-64\" \
       --arch-mlp-top=\"512-512-512-256-1\" \
       --max-ind-range=40000000 \
       --data-generation=random \
       --loss-function=bce \
       "
```

### DLRM Profiling Integration

DLRM includes built-in profiling support for tracing embedding lookups and all-to-all communications:

```bash
PROFILING_ARGS="\
       --enable-profiling \
       --profiling-start=10 \
       --profiling-end=15 \
       "
```

**Sources**: [apps/ai/scripts/run_dlrm.sh:42-53](), [apps/ai/scripts/run_dlrm.sh:66-70]()

## MMaDA Multimodal Training

The `run_mmada.sh` script launches multimodal training using the Accelerate framework instead of torchrun:

### Accelerate Launch Configuration

```bash
LAUNCHER=" \
       accelerate launch \
       "

CMD="${LAUNCHER} \
         --config_file=${ACCELERATE_CONFIG_FILE} \
         --main_process_port=${MASTER_PORT} \
         --main_process_ip=${MASTER_ADDR} \
         --num_processes=$((SLURM_GPUS_PER_NODE * NNODES)) \
         --num_machines=${NNODES} \
         --machine_rank=${SLURM_NODEID} \
         --rdzv_backend=c10d \
         ${SRC_PATH} \
         config=${TRAINING_CONFIG_FILE} \
         "
```

**Sources**: [apps/ai/scripts/run_mmada.sh:113-127]()

## Tracing Integration

All training scripts support two tracing modes controlled by the `--trace` parameter:

### ATLAHS Tracing Mode

When `--trace atlahs` is specified, scripts enable NVIDIA Nsight Systems profiling with NCCL NVTX markers:

```bash
if [[ "$USE_TRACING" == true && "$trace" == "atlahs" ]]; then
       NSYS="\
              nsys profile \
              --trace='nvtx,cuda' \
              --cuda-memory-usage=false \
              --force-overwrite true \
              --cuda-um-cpu-page-faults=false \
              --cuda-um-gpu-page-faults=false \
              -s none \
              --output='${TRACE_DIR}/nsys_report_%h_%p.nsys-rep' \
              "
fi
```

### AstraSim Tracing Mode

When `--trace astrasim` is specified, scripts enable PyTorch Profiler for Kineto trace generation:

```bash
if [[ "$USE_TRACING" == true && "$trace" == "astrasim" ]]; then
       TRAINING_ARGS=" \
              ${TRAINING_ARGS} \
              --use-pytorch-profiler \
              --profile-step-start 8 \
              --profile-step-end 10 \
              "
fi
```

**Sources**: [apps/ai/scripts/run_megatron.sh:200-216](), [apps/ai/scripts/run_moe.sh:191-207]()

## Training Environment Setup

### SLURM Integration

All scripts use SLURM environment variables for distributed coordination:

```mermaid
graph LR
    subgraph "SLURM Variables"
        NNODES["SLURM_NNODES"]
        NODEID["SLURM_NODEID"] 
        JOBID["SLURM_JOBID"]
        NODELIST["SLURM_JOB_NODELIST"]
    end
    
    subgraph "Derived Variables"
        WORLD_SIZE["WORLD_SIZE<br/>GPUS_PER_NODE * NNODES"]
        MASTER_ADDR["MASTER_ADDR<br/>scontrol show hostnames"]
        MASTER_PORT["MASTER_PORT<br/>10000 + JOBID tail"]
        NODE_RANK["NODE_RANK<br/>SLURM_NODEID"]
    end
    
    NNODES --> WORLD_SIZE
    NODELIST --> MASTER_ADDR
    JOBID --> MASTER_PORT
    NODEID --> NODE_RANK
```

### NCCL Preload Configuration

All scripts preload a custom NCCL library with NVTX instrumentation:

```bash
srun --export=ALL,LD_PRELOAD=/users/sshen/workspace/nccl_goal_generator/third_party/nccl_nvtx/nccl/build/lib/libnccl.so --mpi=pmi2
```

**Sources**: [apps/ai/scripts/run_megatron.sh:68-77](), [apps/ai/scripts/run_megatron.sh:320-324]()

## Training Modifications for Tracing

### Megatron Patch Integration

The `megatron_atlahs_trace.patch` modifies Megatron's training loop to add NVTX markers and PyTorch profiler support:

#### Key Modifications

1. **NVTX Marker Integration**: Adds process ID markers for trace correlation
2. **PyTorch Profiler Setup**: Configures `ExecutionTraceObserver` for Kineto traces
3. **Trace Handler Function**: Exports traces to specified directory

```python
def trace_handler(prof):
    rank = torch.distributed.get_rank()
    trace_dir = os.environ.get('TRACE_DIR', None)
    trace_path = os.path.join(trace_dir, f"kineto_trace_{rank}.json")
    prof.export_chrome_trace(trace_path)
```

### MMaDA Patch Integration

The `mmada_atlahs_trace.patch` adds similar tracing capabilities to MMaDA training:

#### Key Modifications

1. **NVTX Profiling Markers**: Adds start/stop markers at specific training steps
2. **Vocabulary Clamping**: Ensures token IDs don't exceed embedding matrix size
3. **Debug Logging**: Adds extensive debug output for training monitoring

**Sources**: [apps/ai/megatron_atlahs_trace.patch:19-31](), [apps/ai/mmada_atlahs_trace.patch:148-153]()

## NCCL Communication Pattern Analysis

The training launchers generate NCCL communication traces that are processed by the GOAL generation system. The `in_gpu_dependency.py` module analyzes these patterns to create dependency graphs:

### Ring AllReduce Processing

The system specifically handles Ring AllReduce operations, which are common in distributed training:

```mermaid
graph TD
    subgraph "Ring AllReduce Steps"
        SEND["Step 0: Send<br/>chunk = modRanks(ringIx + nranks - 1, nranks)"]
        RECV_REDUCE["Steps 1-(k-2): RecvReduceSend<br/>chunk = modRanks(ringIx + nranks - j, nranks)"]
        RECV_COPY["Step (k-1): RecvReduceCopySend<br/>chunk = ringIx + 0"]
        COPY_SEND["Steps k-(2k-3): RecvCopySend<br/>Forward results to other ranks"]
    end
    
    subgraph "Protocol Support"
        LL["NCCL_PROTO_LL<br/>proto = '0'"]
        SIMPLE["NCCL_PROTO_SIMPLE<br/>proto = '2'"]
    end
    
    SEND --> RECV_REDUCE
    RECV_REDUCE --> RECV_COPY
    RECV_COPY --> COPY_SEND
    
    LL --> SEND
    SIMPLE --> SEND
```

**Sources**: [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py:175-448]()

---

# Page: vLLM Inference System

# vLLM Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ai/dockerfiles/Dockerfile.common](apps/ai/dockerfiles/Dockerfile.common)
- [apps/ai/dockerfiles/Dockerfile.vllm](apps/ai/dockerfiles/Dockerfile.vllm)
- [apps/ai/scripts/build_vllm.sh](apps/ai/scripts/build_vllm.sh)
- [apps/ai/scripts/run_vllm.sh](apps/ai/scripts/run_vllm.sh)
- [apps/ai/scripts/vllm_inference.py](apps/ai/scripts/vllm_inference.py)
- [apps/ai/vllm_atlahs_trace.patch](apps/ai/vllm_atlahs_trace.patch)

</details>



## Purpose and Scope

The vLLM Inference System provides distributed large language model inference capabilities within the ATLAHS network simulation toolchain. This system enables the execution and tracing of vLLM workloads for performance analysis and network simulation input generation. The system supports multi-node, multi-GPU inference with comprehensive NCCL communication tracing.

For information about training workloads, see [Megatron and Training Launchers](#3.1.1). For details on how inference traces are converted to simulation inputs, see [AI GOAL Generation](#5.1).

## System Architecture and Integration

The vLLM inference system integrates into the ATLAHS architecture as an application under test, providing inference workload traces for network simulation validation.

```mermaid
graph TD
    subgraph "vLLM Infrastructure"
        SCRIPT[vllm_inference.py]
        LAUNCHER[run_vllm.sh]
        BUILD[build_vllm.sh]
        PATCH[vllm_atlahs_trace.patch]
    end
    
    subgraph "Execution Environment"
        SLURM["SLURM Job Manager"]
        DOCKER["Docker Container"]
        NODES["Multi-Node Cluster"]
    end
    
    subgraph "vLLM Core Components"
        LLM["LLM Class"]
        ENGINE["LLMEngine"]
        RUNNER["ModelRunner"]
        EXECUTOR["DistributedExecutor"]
    end
    
    subgraph "Tracing System"
        NSYS["Nsight Systems"]
        NVTX["NVTX Annotations"]
        NCCL["NCCL Communication"]
    end
    
    subgraph "Output Generation"
        TRACES["Trace Files (.nsys-rep)"]
        SQLITE["SQLite Conversion"]
        GOAL["GOAL Files"]
    end
    
    LAUNCHER --> SLURM
    SCRIPT --> LLM
    BUILD --> DOCKER
    PATCH --> ENGINE
    PATCH --> RUNNER
    
    SLURM --> NODES
    LLM --> ENGINE
    ENGINE --> RUNNER
    RUNNER --> EXECUTOR
    
    NSYS --> NVTX
    NVTX --> NCCL
    PATCH --> NVTX
    
    EXECUTOR --> TRACES
    TRACES --> SQLITE
    SQLITE --> GOAL
```

**Sources:** [apps/ai/scripts/vllm_inference.py:1-206](), [apps/ai/scripts/run_vllm.sh:1-102](), [apps/ai/vllm_atlahs_trace.patch:1-109]()

## Configuration System

The vLLM inference system provides extensive configuration options through command-line arguments and environment variables, supporting various model types, parallelization strategies, and performance tuning parameters.

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model` | str | `meta-llama/Llama-3.1-70B-Instruct` | Model name or path |
| `--tensor-parallel-size` | int | 4 | Number of GPUs per node for tensor parallelism |
| `--pipeline-parallel-size` | int | 1 | Number of nodes for pipeline parallelism |
| `--gpu-memory-utilization` | float | 0.95 | GPU memory utilization ratio |
| `--max-model-len` | int | 8192 | Maximum sequence length |
| `--distributed-executor-backend` | str | `mp` | Backend: `mp`, `ray`, `external_launcher` |

### Performance and Batching Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--max-num-batched-tokens` | int | 8192 | Maximum number of batched tokens |
| `--max-num-seqs` | int | 256 | Maximum number of sequences |
| `--dtype` | str | `auto` | Model data type: `auto`, `float16`, `bfloat16`, `float32` |
| `--quantization` | str | None | Quantization method: `awq`, `gptq`, `squeezellm`, `fp8` |

**Sources:** [apps/ai/scripts/vllm_inference.py:8-115]()

## Distributed Execution Workflow

The system supports both single-node and multi-node distributed execution with automatic launcher selection and SLURM integration.

```mermaid
graph TD
    subgraph "SLURM Configuration"
        SBATCH["#SBATCH Directives"]
        NNODES["SLURM_NNODES"]
        NODELIST["SLURM_JOB_NODELIST"]
        MASTER["Master Node Selection"]
    end
    
    subgraph "Launcher Selection Logic"
        CHECK{"NNODES > 1?"}
        TORCHRUN["torchrun launcher"]
        PYTHON["python3 launcher"]
        BACKEND_EXT["external_launcher"]
        BACKEND_MP["mp backend"]
    end
    
    subgraph "Distributed Parameters"
        TP["Tensor Parallel Size"]
        PP["Pipeline Parallel Size"]
        GPUS["GPUs Per Node"]
        CALC["TP = NNODES * GPUS"]
    end
    
    subgraph "Execution Flow"
        SRUN["srun command"]
        ENV["Environment Setup"]
        VLLM_RUN["vLLM Execution"]
        TRACE["NSYS Profiling"]
    end
    
    SBATCH --> NNODES
    SBATCH --> NODELIST
    NODELIST --> MASTER
    
    NNODES --> CHECK
    CHECK -->|Yes| TORCHRUN
    CHECK -->|No| PYTHON
    TORCHRUN --> BACKEND_EXT
    PYTHON --> BACKEND_MP
    
    NNODES --> CALC
    GPUS --> CALC
    CALC --> TP
    
    BACKEND_EXT --> SRUN
    BACKEND_MP --> SRUN
    TP --> ENV
    PP --> ENV
    ENV --> VLLM_RUN
    VLLM_RUN --> TRACE
```

**Sources:** [apps/ai/scripts/run_vllm.sh:19-47](), [apps/ai/scripts/run_vllm.sh:93-102]()

### Multi-Node Execution Logic

The launcher selection follows this logic in `run_vllm.sh`:

```bash
if [ ${NNODES} -gt 1 ]; then
    LAUNCHER="torchrun --nproc_per_node ${GPUS_PER_NODE} --nnodes ${NNODES} ..."
    DISTRIBUTED_EXECUTOR_BACKEND="external_launcher"
else
    LAUNCHER="python3"
    DISTRIBUTED_EXECUTOR_BACKEND="mp"
fi
```

**Sources:** [apps/ai/scripts/run_vllm.sh:27-42]()

## Tracing Integration

The vLLM system includes comprehensive tracing capabilities through NVTX annotations and NCCL instrumentation, enabling detailed analysis of inference performance and communication patterns.

```mermaid
graph LR
    subgraph "vLLM Core Modifications"
        LLM_ENTRY["LLM.generate()"]
        ENGINE_EXEC["LLMEngine.execute_model()"]
        MODEL_RUNNER["ModelRunner"]
    end
    
    subgraph "NVTX Annotations"
        START_MARK["nsys profiling start"]
        END_MARK["nsys profiling stopped"]
        EXEC_START["MODEL_EXECUTION_STEP_START"]
        EXEC_END["MODEL_EXECUTION_STEP_END"]
    end
    
    subgraph "Tracing Infrastructure"
        NSYS_PROF["nsys profile"]
        NCCL_LIB["libnccl.so with NVTX"]
        TRACE_OUTPUT["nsys_report_%h_%p.nsys-rep"]
    end
    
    subgraph "Analysis Pipeline"
        SQLITE_CONV["SQLite Conversion"]
        EVENT_PARSE["Event Parsing"]
        GOAL_GEN["GOAL Generation"]
    end
    
    LLM_ENTRY --> START_MARK
    LLM_ENTRY --> END_MARK
    ENGINE_EXEC --> EXEC_START
    ENGINE_EXEC --> EXEC_END
    
    START_MARK --> NSYS_PROF
    END_MARK --> NSYS_PROF
    EXEC_START --> NSYS_PROF
    EXEC_END --> NSYS_PROF
    
    NSYS_PROF --> NCCL_LIB
    NCCL_LIB --> TRACE_OUTPUT
    
    TRACE_OUTPUT --> SQLITE_CONV
    SQLITE_CONV --> EVENT_PARSE
    EVENT_PARSE --> GOAL_GEN
```

**Sources:** [apps/ai/vllm_atlahs_trace.patch:38-96](), [apps/ai/scripts/run_vllm.sh:68-78](), [apps/ai/scripts/run_vllm.sh:99]()

### NVTX Annotation Implementation

The patch adds tracing markers at key execution points:

- **LLM Entry Point**: Process ID tracking in `LLM.generate()` method
- **Engine Execution**: Model execution step boundaries in `LLMEngine.execute_model()`
- **NCCL Integration**: Custom NCCL library with NVTX support

Key modifications include:
```python
# Process tracking
pid = os.getpid()
torch.cuda.nvtx.mark(f"nsys profiling start, pid: {pid}")

# Model execution boundaries
torch.cuda.nvtx.mark("MODEL_EXECUTION_STEP_START")
outputs = self.model_executor.execute_model(execute_model_req=execute_model_req)
torch.cuda.nvtx.mark("MODEL_EXECUTION_STEP_END")
```

**Sources:** [apps/ai/vllm_atlahs_trace.patch:73-82](), [apps/ai/vllm_atlahs_trace.patch:45-52]()

## Build and Deployment System

The vLLM system includes a comprehensive build and deployment pipeline supporting CUDA architecture optimization and containerized environments.

### Build Configuration

The build system configures vLLM for specific hardware architectures:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `TORCH_CUDA_ARCH_LIST` | `90` | Target CUDA architecture |
| `CUDAARCHS` | `90` | CUDA compiler architectures |
| `FLASH_ATTENTION_CUDA_ARCH_LIST` | `90` | Flash Attention optimization |
| `CMAKE_ARGS` | `-DCMAKE_CUDA_ARCHITECTURES=90` | CMake CUDA configuration |
| `MAX_JOBS` | `24` | Parallel build jobs |

**Sources:** [apps/ai/scripts/build_vllm.sh:12-18]()

### Docker Environment

The Docker environment provides a complete runtime with all dependencies:

```mermaid
graph TD
    subgraph "Base Environment"
        PYTORCH["nvcr.io/nvidia/pytorch:24.12-py3"]
        SYSTEM["System Packages"]
        BUILD_TOOLS["Build Tools"]
    end
    
    subgraph "AI Framework Dependencies"
        CHAKRA["Chakra Ecosystem"]
        MLPERF["MLPerf Logging"]
        HTA["HolisticTraceAnalysis"]
        PARAM["Facebook Param"]
    end
    
    subgraph "vLLM Dependencies"
        CORE_DEPS["Core Dependencies"]
        TRANSFORMERS["Transformers Stack"]
        INFERENCE["Inference Libraries"]
        ATTENTION["Flash Attention"]
    end
    
    subgraph "Performance Libraries"
        CUTLASS["nvidia-cutlass"]
        RAY["Ray Framework"]
        FLASH_ATTN["flash_attn"]
        HF_TRANSFER["hf-transfer"]
    end
    
    PYTORCH --> SYSTEM
    SYSTEM --> BUILD_TOOLS
    BUILD_TOOLS --> CHAKRA
    CHAKRA --> MLPERF
    MLPERF --> HTA
    HTA --> PARAM
    
    PARAM --> CORE_DEPS
    CORE_DEPS --> TRANSFORMERS
    TRANSFORMERS --> INFERENCE
    INFERENCE --> ATTENTION
    
    ATTENTION --> CUTLASS
    CUTLASS --> RAY
    RAY --> FLASH_ATTN
    FLASH_ATTN --> HF_TRANSFER
```

**Sources:** [apps/ai/dockerfiles/Dockerfile.vllm:1-96](), [apps/ai/dockerfiles/Dockerfile.common:1-44]()

### Installation and Runtime Setup

The build process includes dependency management and environment configuration:

1. **Dependency Installation**: Core packages including `transformers`, `datasets`, `tokenizers`
2. **Performance Libraries**: `flash_attn`, `nvidia-cutlass`, specialized attention implementations
3. **Distributed Computing**: `ray` framework for distributed execution
4. **Model Management**: `huggingface-hub`, `hf-transfer` for efficient model downloads

The system supports both development installation (`pip install -e .`) and production deployment through containerized environments.

**Sources:** [apps/ai/scripts/build_vllm.sh:20-23](), [apps/ai/dockerfiles/Dockerfile.vllm:35-96]()

---

# Page: HPC Applications

# HPC Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/README.md](apps/README.md)
- [apps/ai/README.md](apps/ai/README.md)
- [apps/ai/patches/megatron_atlahs_trace.patch](apps/ai/patches/megatron_atlahs_trace.patch)
- [apps/ai/patches/mmada_atlahs_trace.patch](apps/ai/patches/mmada_atlahs_trace.patch)
- [apps/hpc/README.md](apps/hpc/README.md)
- [goal_gen/hpc/README.md](goal_gen/hpc/README.md)

</details>



This document covers the High-Performance Computing (HPC) applications supported by ATLAHS, their instrumentation for network communication tracing, and the process of converting traces to GOAL files for simulation. For AI applications and their NCCL-based tracing, see [AI Applications](#3.1). For storage applications, see [Storage Applications](#3.3).

## Overview

ATLAHS supports a comprehensive collection of HPC benchmarks and applications that represent diverse computational domains and communication patterns. These applications are instrumented using the PMPI (Profiling MPI) interface to capture MPI communication behavior, which is then converted to standardized GOAL files for simulation.

The HPC application ecosystem in ATLAHS includes both traditional HPC benchmarks and real-world scientific applications, covering domains from molecular dynamics to climate modeling. All applications are containerized and can be built using the unified build system.

**Supported HPC Applications:**

| Application | Domain | Description |
|-------------|---------|-------------|
| **HPCG** | Linear Algebra | High-Performance Conjugate Gradient benchmark |
| **LULESH** | Hydrodynamics | Livermore Unstructured Lagrangian Explicit Shock Hydrodynamics |
| **ICON** | Climate Science | Climate model workloads |
| **LAMMPS** | Molecular Dynamics | Large-scale Atomic/Molecular Massively Parallel Simulator |
| **MILC_QCD** | Physics | Lattice Quantum Chromodynamics simulation |
| **NPB** | Benchmarking | NAS Parallel Benchmarks suite |
| **OpenMX** | Materials Science | Nano-scale material simulation |
| **CloverLeaf** | Hydrodynamics | Lagrangian-Eulerian hydrodynamics benchmark |

Sources: [apps/README.md:11-19]()

## HPC Application Build System

```mermaid
graph TD
    subgraph "Build Infrastructure"
        DOCKERFILE["Dockerfile<br/>(HPC base image)"]
        BUILD_SCRIPT["build_apps.py<br/>(Application builder)"]
        DOCKER_CMD["docker run -v $(pwd):/workspace<br/>atlahs build -t"]
    end
    
    subgraph "HPC Applications"
        HPCG["HPCG<br/>(Linear algebra benchmark)"]
        LULESH["LULESH<br/>(Hydrodynamics)"]
        ICON["ICON<br/>(Climate model)"]
        LAMMPS["LAMMPS<br/>(Molecular dynamics)"]
        MILC["MILC_QCD<br/>(QCD simulation)"]
        NPB["NPB<br/>(NAS benchmarks)"]
        OPENMX["OpenMX<br/>(Materials simulation)"]
        CLOVER["CloverLeaf<br/>(Hydrodynamics)"]
    end
    
    subgraph "Build Outputs"
        BINARIES["Application Binaries<br/>(MPI executables)"]
        LIBS["Shared Libraries<br/>(Dependencies)"]
    end
    
    DOCKERFILE --> BUILD_SCRIPT
    DOCKER_CMD --> BUILD_SCRIPT
    BUILD_SCRIPT --> HPCG
    BUILD_SCRIPT --> LULESH
    BUILD_SCRIPT --> ICON
    BUILD_SCRIPT --> LAMMPS
    BUILD_SCRIPT --> MILC
    BUILD_SCRIPT --> NPB
    BUILD_SCRIPT --> OPENMX
    BUILD_SCRIPT --> CLOVER
    
    HPCG --> BINARIES
    LULESH --> BINARIES
    ICON --> BINARIES
    LAMMPS --> BINARIES
    MILC --> BINARIES
    NPB --> BINARIES
    OPENMX --> BINARIES
    CLOVER --> BINARIES
    
    BUILD_SCRIPT --> LIBS
```

The HPC applications are built using a unified Docker-based build system. The base Dockerfile contains dependencies for all HPC applications, and the `build_apps.py` script orchestrates the compilation of individual applications.

Sources: [apps/hpc/README.md:5-10]()

## MPI Communication Tracing Workflow

```mermaid
graph TD
    subgraph "MPI Applications"
        APP_C["C/C++ MPI Applications<br/>(LULESH, HPCG, etc.)"]
        APP_FORTRAN["Fortran MPI Applications<br/>(ICON)"]
    end
    
    subgraph "PMPI Tracing Libraries"
        LIBALLPROF["liballprof.so<br/>(C/C++ applications)"]
        LIBALLPROF_F77["liballprof_f77.so<br/>(Fortran applications)"]
        LIBALLPROF2["liballprof2.so<br/>(ICON-specific)"]
    end
    
    subgraph "Trace Collection"
        LD_PRELOAD["LD_PRELOAD environment<br/>(Library injection)"]
        TRACE_PREFIX["HTOR_PMPI_FILE_PREFIX<br/>(Output directory)"]
        PMPI_TRACES["PMPI Trace Files<br/>(Raw MPI call traces)"]
    end
    
    subgraph "Trace Processing"
        SCHEDGEN["Schedgen<br/>(PMPI to GOAL converter)"]
        GOAL_FILES["GOAL Files<br/>(Simulation input)"]
    end
    
    APP_C --> LIBALLPROF
    APP_C --> LIBALLPROF_F77
    APP_FORTRAN --> LIBALLPROF2
    
    LIBALLPROF --> LD_PRELOAD
    LIBALLPROF_F77 --> LD_PRELOAD
    LIBALLPROF2 --> LD_PRELOAD
    
    LD_PRELOAD --> TRACE_PREFIX
    TRACE_PREFIX --> PMPI_TRACES
    
    PMPI_TRACES --> SCHEDGEN
    SCHEDGEN --> GOAL_FILES
```

The tracing workflow uses the PMPI interface to intercept MPI calls and record communication patterns. Different libraries are used depending on the programming language and specific requirements of the application.

Sources: [goal_gen/hpc/README.md:4-35]()

## PMPI Trace Format and Processing

The PMPI tracing system captures detailed information about each MPI operation. The trace format follows a structured pattern that enables accurate reconstruction of communication dependencies.

**PMPI Trace Line Format:**
```
<function>:<start_time>:<other-args>:<end_time>
```

Where:
- `<function>`: Name of the MPI function (e.g., `MPI_Send`, `MPI_Recv`, `MPI_Allreduce`)
- `<start_time>`: Timestamp when the MPI call started
- `<other-args>`: Function-specific arguments (message size, destination rank, etc.)
- `<end_time>`: Timestamp when the MPI call completed

**Environment Configuration:**
- `LD_PRELOAD`: Path to the appropriate `liballprof` library
- `HTOR_PMPI_FILE_PREFIX`: Directory for trace file output (default: `/tmp/`)

**Library Selection:**
- `liballprof.so`: Standard C/C++ MPI applications
- `liballprof_f77.so`: Fortran MPI applications  
- `liballprof2.so`: ICON climate model (specialized Fortran handling)

Sources: [goal_gen/hpc/README.md:18-34]()

## GOAL Generation Process

```mermaid
graph TD
    subgraph "Input Processing"
        RANK0_TRACE["Rank 0 PMPI Trace<br/>(Primary trace file)"]
        AUTO_DETECT["Automatic Detection<br/>(Other rank traces)"]
    end
    
    subgraph "Schedgen Conversion"
        SCHEDGEN_CMD["./schedgen -p trace<br/>--traces <rank-0-file><br/>-o <goal-file>"]
        TRACE_PARSER["PMPI Trace Parser<br/>(Communication analysis)"]
        DEP_ANALYSIS["Dependency Analysis<br/>(MPI operation ordering)"]
    end
    
    subgraph "GOAL Output"
        GOAL_TEXT["GOAL Text Files<br/>(.goal format)"]
        GOAL_BINARY["GOAL Binary Files<br/>(.bin format)"]
    end
    
    subgraph "Simulation Backends"
        LGS["LogGOPSim<br/>(Flow-level simulation)"]
        HTSIM["HTSim<br/>(Packet-level simulation)"]
    end
    
    RANK0_TRACE --> AUTO_DETECT
    AUTO_DETECT --> SCHEDGEN_CMD
    SCHEDGEN_CMD --> TRACE_PARSER
    TRACE_PARSER --> DEP_ANALYSIS
    
    DEP_ANALYSIS --> GOAL_TEXT
    GOAL_TEXT --> GOAL_BINARY
    
    GOAL_TEXT --> LGS
    GOAL_BINARY --> LGS
    GOAL_BINARY --> HTSIM
```

The `Schedgen` tool converts raw PMPI traces into standardized GOAL files that can be consumed by different simulation backends. The conversion process analyzes MPI communication patterns and reconstructs the dependency graph between operations.

**Key Schedgen Options:**
- `-p trace`: Specifies PMPI trace conversion mode
- `--traces`: Path to rank 0 trace file (other ranks auto-detected)
- `-o`: Output GOAL file path

Sources: [goal_gen/hpc/README.md:37-51]()

## Integration with Simulation Backends

HPC GOAL files are compatible with multiple simulation backends, each offering different levels of detail and accuracy:

**LogGOPSim Integration:**
- Consumes both text (.goal) and binary (.bin) GOAL formats
- Provides flow-level network simulation
- Suitable for large-scale performance prediction

**HTSim Integration:**
- Requires binary GOAL format
- Offers packet-level simulation with detailed protocol modeling
- Supports UEC, NDP, and other advanced protocols

**Compilation and Setup:**
Both `liballprof` libraries and `Schedgen` are automatically compiled when building the system using the unified build command.

Sources: [goal_gen/hpc/README.md:53-56]()

## Application-Specific Considerations

Different HPC applications may require specific considerations for optimal tracing:

**ICON Climate Model:**
- Requires `liballprof2` instead of standard `liballprof`
- Specialized Fortran instrumentation for complex communication patterns

**Molecular Dynamics (LAMMPS):**
- High-frequency neighbor communication patterns
- Benefits from detailed packet-level simulation in HTSim

**Linear Algebra Benchmarks (HPCG):**
- Regular collective communication patterns
- Suitable for LogGOPSim flow-level analysis

The choice of simulation backend depends on the specific communication patterns of the application and the required level of simulation fidelity.

Sources: [goal_gen/hpc/README.md:12-16](), [apps/README.md:11-19]()

---

# Page: Storage Applications

# Storage Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [goal_gen/storage/block-io-tracer/README.md](goal_gen/storage/block-io-tracer/README.md)
- [goal_gen/storage/block-io-tracer/src/block-io-tracer.py](goal_gen/storage/block-io-tracer/src/block-io-tracer.py)
- [sim/README.md](sim/README.md)

</details>



This page documents the storage applications supported by ATLAHS, specifically focusing on the DirectDrive storage system simulation and the associated block I/O tracing infrastructure. The storage applications demonstrate ATLAHS's capability to simulate distributed storage workloads by converting block I/O traces into GOAL files for network simulation.

For AI applications and their NCCL tracing, see [AI Applications](#3.1). For HPC applications and PMPI tracing, see [HPC Applications](#3.2).

## DirectDrive Storage System

ATLAHS includes support for simulating Azure DirectDrive storage systems through the DirectDriveSim toolchain. DirectDrive represents a specific storage architecture that serves as an example implementation for converting storage block I/O traces into GOAL files suitable for network simulation.

```mermaid
graph TB
    subgraph "DirectDrive Storage Architecture"
        APP["Storage Application"]
        BLOCKIO["Block I/O Interface"]
        DIRECTDRIVE["DirectDrive System"]
    end
    
    subgraph "ATLAHS Integration"
        TRACER["block-io-tracer.py"]
        DIRECTDRIVESIM["DirectDriveSim"]
        GOALGEN["Storage GOAL Generator"]
    end
    
    subgraph "Simulation Pipeline"
        GOALFILES["Storage GOAL Files"]
        LGS["LogGOPSim"]
        HTSIM["HTSim"]
    end
    
    APP --> BLOCKIO
    BLOCKIO --> DIRECTDRIVE
    DIRECTDRIVE --> TRACER
    TRACER --> DIRECTDRIVESIM
    DIRECTDRIVESIM --> GOALGEN
    GOALGEN --> GOALFILES
    GOALFILES --> LGS
    GOALFILES --> HTSIM
```

The DirectDriveSim component is integrated as a Git submodule and provides the core functionality for modeling DirectDrive-specific storage patterns and converting them into network communication patterns represented in GOAL format.

**Sources:** [.gitmodules:1-3](), [goal_gen/storage/README.md:7-8]()

## Block I/O Tracing Infrastructure

The storage tracing infrastructure uses bpftrace to capture block I/O operations at the kernel level. The `block-io-tracer.py` script provides a comprehensive solution for tracing storage applications.

### BPF Script Generation

The tracer dynamically generates BPF scripts to monitor specific applications:

```mermaid
graph LR
    subgraph "Tracing Components"
        APPS["Target Applications"]
        SCRIPT_GEN["write_bpf_script()"]
        BPF_SCRIPT["io-trace.bt"]
        BPFTRACE["bpftrace"]
    end
    
    subgraph "Trace Collection"
        BLOCK_IO["block:block_rq_issue"]
        TRACE_DATA["I/O Trace Data"]
        OUTPUT_FILE["Output File"]
    end
    
    APPS --> SCRIPT_GEN
    SCRIPT_GEN --> BPF_SCRIPT
    BPF_SCRIPT --> BPFTRACE
    BPFTRACE --> BLOCK_IO
    BLOCK_IO --> TRACE_DATA
    TRACE_DATA --> OUTPUT_FILE
```

The `write_bpf_script()` function creates application-specific tracing scripts that monitor the `block:block_rq_issue` tracepoint for each target application. Each application receives a unique identifier for trace correlation.

**Sources:** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:20-58]()

### Trace Data Format

The block I/O tracer captures essential storage operation metadata:

| Field | Description | Source |
|-------|-------------|---------|
| `app_id` | Application identifier | Generated by tracer |
| `sector` | Storage sector address | `args->sector` |
| `bytes` | Transfer size | `args->bytes` |
| `rwbs` | Read/write operation type | `args->rwbs` |
| `elapsed` | Timestamp | bpftrace `elapsed` |

The tracer supports both timed and indefinite tracing modes, with optional time limits specified through the interval mechanism.

**Sources:** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:34-52]()

## Storage GOAL Generation Pipeline

The storage GOAL generation process transforms block I/O traces into network communication patterns suitable for simulation. This pipeline demonstrates how storage operations translate into network traffic patterns.

```mermaid
graph TD
    subgraph "Input Processing"
        IO_TRACE["Block I/O Traces"]
        DIRECTDRIVE_SIM["DirectDriveSim"]
        CONFIG["Storage Configuration"]
    end
    
    subgraph "GOAL Transformation"
        STORAGE_PARSER["Storage Trace Parser"]
        DEPENDENCY_GRAPH["Storage Dependency Graph"]
        NETWORK_OPS["Network Operations"]
    end
    
    subgraph "Output Generation"
        GOAL_FILE["Storage GOAL Files"]
        VALIDATION["Trace Validation"]
    end
    
    IO_TRACE --> DIRECTDRIVE_SIM
    CONFIG --> DIRECTDRIVE_SIM
    DIRECTDRIVE_SIM --> STORAGE_PARSER
    STORAGE_PARSER --> DEPENDENCY_GRAPH
    DEPENDENCY_GRAPH --> NETWORK_OPS
    NETWORK_OPS --> GOAL_FILE
    GOAL_FILE --> VALIDATION
```

The DirectDriveSim component serves as the primary engine for this transformation, converting storage-specific operations into network communication patterns. The resulting GOAL files represent the network traffic generated by storage operations, enabling simulation of distributed storage system performance under various network conditions.

**Sources:** [goal_gen/storage/README.md:1-8]()

## Tracing Execution Workflow

The block I/O tracer implements a comprehensive workflow for capturing storage application behavior:

```mermaid
graph TB
    subgraph "Pre-execution Validation"
        CHECK_BPFTRACE["Check bpftrace Installation"]
        CHECK_APPS["Validate Target Applications"]
        CHECK_OUTPUT["Verify Output Path"]
    end
    
    subgraph "Trace Execution"
        GEN_SCRIPT["write_bpf_script()"]
        START_TRACE["trace_io_operations()"]
        MONITOR["Process Monitoring"]
    end
    
    subgraph "Signal Handling"
        SIGNAL_HANDLER["Signal Handler"]
        GRACEFUL_EXIT["Graceful Termination"]
        CLEANUP["Cleanup Resources"]
    end
    
    CHECK_BPFTRACE --> CHECK_APPS
    CHECK_APPS --> CHECK_OUTPUT
    CHECK_OUTPUT --> GEN_SCRIPT
    GEN_SCRIPT --> START_TRACE
    START_TRACE --> MONITOR
    MONITOR --> SIGNAL_HANDLER
    SIGNAL_HANDLER --> GRACEFUL_EXIT
    GRACEFUL_EXIT --> CLEANUP
```

The tracer includes robust error handling and validation mechanisms. It verifies that `bpftrace` is installed, confirms target applications are running using `pgrep`, and provides proper signal handling for graceful termination.

**Sources:** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:92-128]()

## Integration with Simulation Backends

Storage GOAL files generated by the DirectDriveSim pipeline integrate seamlessly with ATLAHS simulation backends. The storage workloads can be simulated using both LogGOPSim for flow-level analysis and HTSim for detailed packet-level simulation.

The storage applications represent a key example of ATLAHS's extensibility, demonstrating how domain-specific tracing tools can be integrated to support diverse application types beyond AI and HPC workloads. Users can reference the DirectDrive implementation as a template for developing GOAL parsers for other storage systems.

**Sources:** [goal_gen/storage/README.md:7-8](), [sim/README.md:1-7]()

---

# Page: Tracing and Profiling

# Tracing and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py)
- [goal_gen/ai/nccl_goal_generator/get_traced_events.py](goal_gen/ai/nccl_goal_generator/get_traced_events.py)
- [scripts/configs/astrasim_network.yml](scripts/configs/astrasim_network.yml)
- [scripts/configs/astrasim_sys.json](scripts/configs/astrasim_sys.json)
- [scripts/configs/lgs_ai_config.yaml](scripts/configs/lgs_ai_config.yaml)
- [scripts/configs/lgs_hpc_config.yaml](scripts/configs/lgs_hpc_config.yaml)
- [scripts/get_measured_runtime_ai.py](scripts/get_measured_runtime_ai.py)
- [scripts/nsys_reports_to_sqlite.sh](scripts/nsys_reports_to_sqlite.sh)
- [scripts/run_network_analytical.sh](scripts/run_network_analytical.sh)

</details>



This document covers the comprehensive tracing and profiling infrastructure in ATLAHS that captures performance data from AI, HPC, and storage applications. The tracing system extracts communication patterns, runtime measurements, and I/O behavior to generate inputs for network simulation. For information about converting traces to GOAL files, see [GOAL Generation](#5). For details about simulation backends that consume trace data, see [Simulation Backends](#6).

## Overview

ATLAHS supports three major tracing approaches for different application domains:

| Domain | Tracing Method | Primary Tools | Output Format |
|--------|---------------|---------------|---------------|
| AI Applications | NCCL Communication Tracing | NVIDIA Nsight Systems | SQLite databases |
| HPC Applications | PMPI Tracing | MPI call interception | MPI traces |
| Storage Applications | Block I/O Tracing | bpftrace, system calls | I/O traces |

The tracing infrastructure captures both high-level application behavior and low-level communication details needed for accurate network simulation.

```mermaid
graph TD
    subgraph "Application Layer"
        AI["AI Training Apps<br/>Megatron, vLLM, DLRM"]
        HPC["HPC Applications<br/>LAMMPS, LULESH"]
        STORAGE["Storage Applications<br/>DirectDrive"]
    end
    
    subgraph "Tracing Infrastructure"
        NSYS["nsys profile<br/>NCCL instrumentation"]
        PMPI["PMPI Wrapper<br/>MPI call tracking"]
        BLOCKIO["bpftrace<br/>Block I/O monitoring"]
    end
    
    subgraph "Trace Processing"
        SQLITE["SQLite Conversion<br/>nsys_reports_to_sqlite.sh"]
        PARSER["Event Parser<br/>get_traced_events.py"]
        RUNTIME["Runtime Analysis<br/>get_measured_runtime_ai.py"]
    end
    
    subgraph "Analysis Output"
        EVENTS["NCCL Events<br/>Communication patterns"]
        MEASUREMENTS["Runtime Measurements<br/>Performance metrics"]
        PROFILES["I/O Profiles<br/>Storage behavior"]
    end
    
    AI --> NSYS
    HPC --> PMPI
    STORAGE --> BLOCKIO
    
    NSYS --> SQLITE
    SQLITE --> PARSER
    PARSER --> EVENTS
    SQLITE --> RUNTIME
    RUNTIME --> MEASUREMENTS
    
    PMPI --> PROFILES
    BLOCKIO --> PROFILES
```

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:1-153](), [scripts/get_measured_runtime_ai.py:1-99](), [scripts/nsys_reports_to_sqlite.sh:1-27]()

## AI/NCCL Tracing Pipeline

The AI tracing pipeline focuses on capturing NCCL collective communication patterns from distributed training workloads. The system uses NVIDIA Nsight Systems to instrument GPU applications and extract detailed communication traces.

### Trace Collection Workflow

```mermaid
graph LR
    subgraph "Instrumentation"
        APP["AI Application<br/>Training Script"]
        NVTX["NVTX Markers<br/>Custom annotations"]
        PYTORCH["PyTorch Profiler<br/>Kineto backend"]
    end
    
    subgraph "Collection"
        NSYS_PROF["nsys profile<br/>--trace=nvtx,cuda"]
        NSYS_REP["NSYS Reports<br/>*.nsys-rep files"]
    end
    
    subgraph "Conversion"
        NSYS_EXPORT["nsys export<br/>--type=sqlite"]
        SQLITE_DB["SQLite Database<br/>*.sqlite files"]
    end
    
    subgraph "Parsing"
        NSYS_EVENTS["get_nsys_events()<br/>Extract NCCL patterns"]
        COMM_INFO["Communication Info<br/>Topology & ranks"]
        NCCL_EVENTS["NCCL Events<br/>Collective operations"]
    end
    
    APP --> NSYS_PROF
    NVTX --> NSYS_PROF
    PYTORCH --> NSYS_PROF
    NSYS_PROF --> NSYS_REP
    NSYS_REP --> NSYS_EXPORT
    NSYS_EXPORT --> SQLITE_DB
    SQLITE_DB --> NSYS_EVENTS
    NSYS_EVENTS --> COMM_INFO
    NSYS_EVENTS --> NCCL_EVENTS
```

The `nsys_reports_to_sqlite.sh` script automates the conversion of nsys reports to SQLite format:

```bash
# Convert all .nsys-rep files in directory to SQLite
for file in ${REPORT_DIR}/*.nsys-rep; do
    nsys export --type=sqlite --force-overwrite=true \
        --output=${REPORT_DIR}/${file}.sqlite ${nsys_report_file}
done
```

**Sources:** [scripts/nsys_reports_to_sqlite.sh:16-24](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:15-62]()

### NCCL Event Extraction

The core parsing logic in `nsys_events.py` extracts structured communication data from SQLite traces. The `get_nsys_events()` function processes multiple trace files and builds a comprehensive view of the distributed training communication.

#### Communication Discovery

The parser identifies NCCL communicators and topology information using regex patterns:

```python
pattern_Comm_Info = r'commHash (\S+) commId (\S+) rank (\d+) nranks (\d+) pid (\d+)'
pattern_Ring = r'commHash (\S+) Rings \[(\d+)\] (\d+)->(\d+)->(\d+) pid (\d+)'
pattern_Tree = r'commHash (\S+) Trees \[(\d+)\] (-?\d+)/(-?\d+)/(-?\d+)->(-?\d+)->(-?\d+) pid (\d+)'
```

The system builds mapping structures between processes, GPUs, and communicator ranks:

| Data Structure | Purpose |
|---------------|---------|
| `HostName_To_GoalRank` | Maps hostnames to simulation ranks |
| `comm_info[commId]['gpuId_To_rank']` | Maps GPU IDs to communicator ranks |
| `comm_info[commId]['rank_To_rankInfo']` | Stores topology and channel information |

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:69-179]()

#### Collective Operation Parsing

The parser extracts different types of NCCL operations with their parameters:

```python
# AllReduce operations
pattern_nccl_AllReduce = r'ncclAllReduce\(\): commHash (\S+), stream (\S+), data_size (\d+), type_size (\d+), red_op (\d+), pid (\d+)'

# Point-to-point operations  
pattern_nccl_Send = r'ncclSend\(\): commHash (\S+), stream (\S+), data_size (\d+), type_size (\d+), receiver_rank (\d+), pid (\d+)'
pattern_nccl_Recv = r'ncclRecv\(\): commHash (\S+), stream (\S+), data_size (\d+), type_size (\d+), sender_rank (\d+), pid (\d+)'

# Group operations
pattern_nccl_GroupStart = r'ncclGroupStart\(\): pid (\d+)'
pattern_nccl_GroupEnd = r'ncclGroupEnd\(\): pid (\d+)'
```

Each extracted event contains:
- Event type (`AllReduce`, `Broadcast`, `Send`, `Recv`, etc.)
- Communication parameters (data size, ranks, algorithms)
- Timing information (host and GPU timestamps)
- Stream and communicator context

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:211-328]()

### Event Processing and Grouping

The `manipulate_events.py` module processes raw NCCL events to create structured parallel groups. The `get_events_parallel_group()` function organizes events that execute concurrently:

```mermaid
graph TD
    subgraph "Raw Events"
        INDIVIDUAL["Individual NCCL Calls<br/>AllReduce, Send, Recv"]
        GROUP_COLL["GroupColl Events<br/>Batched collectives"]
        GROUP_P2P["GroupP2P Events<br/>Batched point-to-point"]
    end
    
    subgraph "Event Grouping"
        TIMELINE["Timeline Analysis<br/>ts_group_gpu_start/end"]
        DEPENDENCIES["Dependency Tracking<br/>Stream relationships"]
        PARALLEL_GROUPS["Parallel Groups<br/>Concurrent operations"]
    end
    
    subgraph "Structured Output"
        EVENTS_GROUP["events_group['events']<br/>List of operations"]
        TIMING["Timing Boundaries<br/>Group start/end times"]
        HIERARCHY["Event Hierarchy<br/>Groups and sub-events"]
    end
    
    INDIVIDUAL --> TIMELINE
    GROUP_COLL --> TIMELINE
    GROUP_P2P --> TIMELINE
    
    TIMELINE --> DEPENDENCIES
    DEPENDENCIES --> PARALLEL_GROUPS
    
    PARALLEL_GROUPS --> EVENTS_GROUP
    PARALLEL_GROUPS --> TIMING
    PARALLEL_GROUPS --> HIERARCHY
```

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:132-224]()

## Runtime Measurement and Analysis

The `get_measured_runtime_ai.py` script extracts actual execution times from trace data for validation against simulation predictions. It supports two methods for measuring runtime:

### Profiling Marker Method

Applications can insert explicit profiling markers to define measurement boundaries:

```python
def nsys_profiling_marks_present(trace_dir: str) -> Optional[float]:
    """
    Checks if nsys profiling marks are present and returns actual runtime.
    Looks for 'nsys profiling start' and 'nsys profiling stopped' markers.
    """
    pattern_nsys_profile_start = r"nsys profiling start, pid: (\d+)"
    pattern_nsys_profile_end = r"nsys profiling stopped, pid: (\d+)"
```

The function processes multiple SQLite files and calculates the maximum runtime across all processes:

```python
for text, start in cursor.fetchall():
    if text.startswith("nsys profiling start"):
        pid_start[pid] = start
    elif text.startswith("nsys profiling stopped"):
        runtime = start - pid_start[pid]
        res = max(res, runtime) if res is not None else runtime
```

**Sources:** [scripts/get_measured_runtime_ai.py:8-48]()

### NCCL Kernel Method

When profiling markers are absent, the system measures runtime using NCCL kernel boundaries:

```python
def get_actual_runtime(trace_dir: str) -> None:
    """Retrieves runtime from first to last NCCL kernel execution"""
    start_time_query = """SELECT kern.start, sid_dn.value AS demangledNameStr 
                         FROM CUPTI_ACTIVITY_KIND_KERNEL AS kern 
                         JOIN StringIds AS sid_dn ON sid_dn.id = kern.demangledName 
                         WHERE demangledNameStr LIKE 'ncclDevKernel%' 
                         ORDER BY start ASC LIMIT 1"""
    
    end_time_query = """SELECT kern.end, sid_dn.value AS demangledNameStr 
                       FROM CUPTI_ACTIVITY_KIND_KERNEL AS kern 
                       JOIN StringIds AS sid_dn ON sid_dn.id = kern.demangledName 
                       WHERE demangledNameStr LIKE 'ncclDevKernel%' 
                       ORDER BY end DESC LIMIT 1"""
```

This method provides a fallback when explicit timing markers are not available in the application code.

**Sources:** [scripts/get_measured_runtime_ai.py:51-81]()

## Storage I/O Tracing

Storage application tracing captures block-level I/O operations and file system behavior. The tracing infrastructure uses system-level monitoring tools to capture storage access patterns.

### Block I/O Monitoring

```mermaid
graph LR
    subgraph "Storage Applications"
        DIRECTDRIVE["DirectDrive<br/>Storage simulation"]
        FILESYSTEM["File Operations<br/>read/write/seek"]
        BLOCKDEV["Block Devices<br/>Raw device access"]
    end
    
    subgraph "Tracing Tools"
        BPFTRACE["bpftrace<br/>eBPF monitoring"]
        SYSCALLS["System Call Tracing<br/>open/read/write"]
        IOSTAT["I/O Statistics<br/>Performance counters"]
    end
    
    subgraph "Trace Data"
        IOPROFILE["I/O Patterns<br/>Access sequences"]
        LATENCY["Latency Measurements<br/>Operation timing"]
        BANDWIDTH["Bandwidth Utilization<br/>Throughput metrics"]
    end
    
    DIRECTDRIVE --> BPFTRACE
    FILESYSTEM --> SYSCALLS
    BLOCKDEV --> IOSTAT
    
    BPFTRACE --> IOPROFILE
    SYSCALLS --> LATENCY
    IOSTAT --> BANDWIDTH
```

The storage tracing system captures:
- File access patterns and sizes
- I/O operation latencies
- Sequential vs. random access behavior
- Storage device utilization

**Sources:** Based on system architecture diagrams and storage application context

## Trace Processing Integration

The main entry point `get_traced_events.py` orchestrates the complete trace processing pipeline:

### Command Line Interface

```python
parser.add_argument("-i", "--trace-dir", type=str, required=True,
                    help="Directory containing nsys profiles")
parser.add_argument("-o", "--output-dir", type=str, required=True,
                    help="Output directory for goal files")
parser.add_argument("-q", "--no-intermediate-output", action="store_true",
                    help="Do not generate intermediate output files")
parser.add_argument("--merge-non-overlap", action='store_true', 
                    help="Merge non-overlapping events for all streams")
parser.add_argument("--unique-nic", action='store_true', 
                    help="Assign separate NIC ID for each GPU")
```

### Processing Pipeline

The script coordinates multiple processing stages:

1. **Trace Parsing**: Extract events using `get_nsys_events()`
2. **Event Merging**: Combine NCCL and CUPTI data with `merge_nsys_events()`
3. **Group Analysis**: Create parallel groups with `get_events_parallel_group()`
4. **Configuration**: Apply user configs with `apply_user_config()`
5. **Dependency Analysis**: Generate dependencies for simulation

Each stage produces intermediate outputs that can be inspected for debugging:

| Output File | Content |
|------------|---------|
| `nsys_events_intermediate_output.json` | Raw parsed events |
| `nsys_events_merged_output.json` | Merged NCCL/CUPTI data |
| `nsys_events_parallel_group_output.json` | Parallel event groups |
| `SendRecvEvents_To_TaskCounter.json` | P2P operation mapping |

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:24-152]()

## Configuration and Customization

The tracing system supports various configuration options to adapt to different hardware setups and simulation requirements:

### NPKit Integration

The system integrates with NPKit benchmark data for realistic timing models:

```python
parser.add_argument('-s', '--npkit_file_Simple', type=str, 
                    default="npkit_benchmark_results/clariden/npkit_data_summary_Simple.json",
                    help='NPKit benchmark results for Simple Protocol')
parser.add_argument('-l', '--npkit_file_LL', type=str,
                    default="npkit_benchmark_results/clariden/npkit_data_summary_LL.json", 
                    help='NPKit benchmark results for LL Protocol')
```

### Performance Optimizations

- `--zero-red-copy`: Set reduction/copy times to zero for pure network analysis
- `--merge-non-overlap`: Optimize stream merging for better simulation performance
- `--unique-nic`: Model separate network interfaces per GPU

These configuration options allow researchers to focus on specific aspects of the communication behavior while abstracting away others.

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:42-58]()

---

# Page: AI/NCCL Tracing

# AI/NCCL Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py)
- [goal_gen/ai/nccl_goal_generator/get_traced_events.py](goal_gen/ai/nccl_goal_generator/get_traced_events.py)
- [scripts/configs/astrasim_network.yml](scripts/configs/astrasim_network.yml)
- [scripts/configs/astrasim_sys.json](scripts/configs/astrasim_sys.json)
- [scripts/configs/lgs_ai_config.yaml](scripts/configs/lgs_ai_config.yaml)
- [scripts/configs/lgs_hpc_config.yaml](scripts/configs/lgs_hpc_config.yaml)
- [scripts/get_measured_runtime_ai.py](scripts/get_measured_runtime_ai.py)
- [scripts/nsys_reports_to_sqlite.sh](scripts/nsys_reports_to_sqlite.sh)
- [scripts/run_network_analytical.sh](scripts/run_network_analytical.sh)

</details>



This document covers the AI application tracing infrastructure in ATLAHS, which captures and analyzes NCCL communication patterns from distributed AI training and inference workloads. The tracing system uses NVIDIA Nsight Systems to profile GPU activities and NCCL operations, then processes these traces to extract communication dependencies for network simulation.

For information about converting traces to GOAL files, see [AI GOAL Generation](#5.1). For general tracing concepts across different application domains, see [Tracing and Profiling](#4).

## Tracing Pipeline Overview

The AI tracing pipeline transforms raw application execution into structured communication events that can be simulated. The process involves collecting detailed profiling data from distributed AI applications, processing NCCL communication patterns, and extracting timing dependencies.

```mermaid
graph TD
    APP["AI Application<br/>(Megatron, vLLM, etc.)"] --> NSYS["nsys profile<br/>NVIDIA Nsight Systems"]
    NSYS --> REPORTS["*.nsys-rep files<br/>Raw profile reports"]
    REPORTS --> CONVERT["nsys_reports_to_sqlite.sh<br/>Convert to SQLite"]
    CONVERT --> SQLITE["*.sqlite files<br/>Structured trace data"]
    SQLITE --> EXTRACT["get_traced_events.py<br/>Event extraction"]
    EXTRACT --> EVENTS["Structured NCCL Events<br/>Communication patterns"]
    EVENTS --> GOAL["GOAL Generation<br/>Network simulation input"]
    
    EXTRACT --> NSYS_EVENTS["nsys_events.py<br/>Core event processing"]
    EXTRACT --> MANIPULATE["manipulate_events.py<br/>Event organization"]
    EXTRACT --> RUNTIME["get_measured_runtime_ai.py<br/>Runtime extraction"]
```

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:1-154](), [scripts/nsys_reports_to_sqlite.sh:1-27](), [scripts/get_measured_runtime_ai.py:1-99]()

## Input Data Collection

### Nsight Systems Profiling

AI applications are instrumented using NVIDIA Nsight Systems (`nsys`) to capture comprehensive execution traces. The profiling captures both host-side NCCL API calls and GPU kernel executions with precise timing information.

| Profiling Component | Data Captured | File Format |
|-------------------|---------------|-------------|
| NCCL API Calls | Communication operations, data sizes, ranks | NVTX events |
| GPU Kernels | Kernel execution timing, CUDA stream mapping | CUPTI activities |
| Host Timeline | Application control flow, profiling intervals | Timeline events |

The profiling process generates `.nsys-rep` files that contain raw binary trace data. These reports are converted to SQLite format using the [nsys_reports_to_sqlite.sh:1-27]() script for structured processing.

**Sources:** [scripts/nsys_reports_to_sqlite.sh:1-27](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:31-49]()

### Profiling Markers and Runtime Measurement

The system supports explicit profiling intervals marked with NVTX annotations to focus analysis on specific execution regions:

```mermaid
graph TD
    START_MARKER["nsys profiling start, pid: X"] --> PROFILE_REGION["Application Execution<br/>NCCL Communications"]
    PROFILE_REGION --> END_MARKER["nsys profiling stopped, pid: X"]
    END_MARKER --> RUNTIME_CALC["Runtime Calculation<br/>end_time - start_time"]
    
    PROFILE_REGION --> NCCL_EVENTS["NCCL Events<br/>ncclAllReduce, ncclSend, etc."]
    PROFILE_REGION --> GPU_KERNELS["GPU Kernels<br/>ncclDevKernel executions"]
```

The `nsys_profiling_marks_present` function in [get_measured_runtime_ai.py:8-48]() extracts actual runtime measurements from these markers, providing ground truth data for simulation validation.

**Sources:** [scripts/get_measured_runtime_ai.py:8-48](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:181-207]()

## Trace Processing Architecture

### Core Event Extraction

The main processing logic is implemented in `nsys_events.py`, which parses SQLite trace databases and extracts structured communication events:

```mermaid
graph TD
    SQLITE_DB["SQLite Trace Database"] --> CONN["sqlite3.connect()"]
    CONN --> NVTX_QUERY["SELECT text, start, end<br/>FROM NVTX_EVENTS"]
    NVTX_QUERY --> PATTERN_MATCH["Regex Pattern Matching"]
    
    PATTERN_MATCH --> COMM_INFO["Communicator Information<br/>commHash, ranks, topology"]
    PATTERN_MATCH --> NCCL_OPS["NCCL Operations<br/>AllReduce, Broadcast, Send/Recv"]
    PATTERN_MATCH --> GROUP_OPS["Group Operations<br/>ncclGroupStart/End"]
    
    CONN --> CUPTI_QUERY["SELECT kern.start, kern.end<br/>FROM CUPTI_ACTIVITY_KIND_KERNEL"]
    CUPTI_QUERY --> GPU_TIMING["GPU Kernel Timing<br/>ncclDevKernel execution"]
    
    NCCL_OPS --> EVENT_MERGE["Event Merging<br/>Host + GPU timing"]
    GPU_TIMING --> EVENT_MERGE
```

The `get_nsys_events` function processes multiple trace files simultaneously, handling distributed training scenarios where each GPU rank generates separate trace files.

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:15-72](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:208-232]()

### Event Type Detection and Processing

The system recognizes and processes various NCCL communication patterns through regex pattern matching:

| Event Type | Pattern | Data Extracted |
|-----------|---------|----------------|
| AllReduce | `ncclAllReduce\(\): commHash (\S+), stream (\S+), data_size (\d+)` | Communicator, stream, data size, reduction operation |
| Broadcast | `ncclBroadcast\(\): commHash (\S+).*root (\d+)` | Root rank, data size, communicator |
| Send/Recv | `ncclSend\(\): commHash (\S+).*receiver_rank (\d+)` | Peer rank, data size, protocol |
| Group Operations | `ncclGroupStart\(\): pid (\d+)` | Process grouping, collective batching |

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:210-230](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:275-330]()

## Event Processing and Analysis

### Host-GPU Event Correlation

The system correlates host-side NCCL API calls with GPU kernel executions using the `merge_nsys_events` function:

```mermaid
graph TD
    NCCL_EVENTS["NCCL Host Events<br/>ts_start, ts_end"] --> MATCHER["events_list_equal()"]
    CUPTI_EVENTS["GPU Kernel Events<br/>ts_gpu_start, ts_gpu_end"] --> MATCHER
    
    MATCHER --> SUCCESS["Successful Match"]
    MATCHER --> FAIL["No Match Found"]
    
    SUCCESS --> MERGED["Merged Event<br/>Host + GPU timing"]
    FAIL --> ERROR["Error: Unmatched Events"]
    
    MERGED --> VALIDATION["Event Validation<br/>Timing consistency"]
```

The correlation ensures that each NCCL operation has complete timing information from both host initiation and GPU execution perspectives.

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:15-35](), [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:1-14]()

### Communicator and Topology Analysis

The tracing system extracts detailed communicator information including rank mappings and communication topologies:

```mermaid
graph TD
    COMM_HASH["commHash Parsing"] --> COMM_INFO["Communicator Information"]
    COMM_INFO --> RANK_MAP["Rank Mapping<br/>gpuId_To_rank<br/>rank_To_rankInfo"]
    COMM_INFO --> TOPOLOGY["Communication Topology"]
    
    TOPOLOGY --> RING_INFO["Ring Topology<br/>previous_rank → my_rank → next_rank"]
    TOPOLOGY --> TREE_INFO["Tree Topology<br/>parent_rank, child ranks"]
    
    RANK_MAP --> HOST_MAP["Host Assignment<br/>goal_rank, host_name"]
    RING_INFO --> CHANNEL_INFO["Channel Information<br/>Multiple communication channels"]
```

This topology information is crucial for accurately modeling communication patterns in network simulation.

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:69-179](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:139-179]()

### Group Operation Handling

NCCL group operations allow batching multiple communications for improved efficiency. The system tracks group boundaries and processes collective operations within groups:

```mermaid
graph TD
    GROUP_START["ncclGroupStart()"] --> STATE_CHANGE["Parse_State = 1"]
    STATE_CHANGE --> COLLECT_OPS["Collect Operations<br/>AllReduce, Broadcast, etc."]
    COLLECT_OPS --> GROUP_END["ncclGroupEnd()"]
    GROUP_END --> GROUP_EVENT["GroupColl Event<br/>Combined operation"]
    
    GROUP_EVENT --> INDIVIDUAL_OPS["Individual Operations<br/>Within group context"]
    INDIVIDUAL_OPS --> TIMING_INFO["Shared Group Timing<br/>ts_group_start, ts_group_end"]
```

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:264-266](), [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:132-178]()

## Integration with GOAL Generation

The processed events serve as input to the GOAL generation pipeline, which converts communication patterns into simulation-ready dependency graphs. The `get_traced_events.py` script orchestrates this entire process:

```mermaid
graph TD
    CLI_ARGS["Command Line Arguments<br/>--trace-dir, --output-dir"] --> INIT["init_data()<br/>NPKit benchmark loading"]
    INIT --> EXTRACT["get_nsys_events()<br/>Core event extraction"]
    EXTRACT --> MERGE_STREAMS["merge_stream_if_no_overlap()<br/>Optional stream merging"]
    MERGE_STREAMS --> MERGE_EVENTS["merge_nsys_events()<br/>Host-GPU correlation"]
    MERGE_EVENTS --> CHECK_PAIRS["check_events_pair()<br/>Event validation"]
    CHECK_PAIRS --> PARALLEL_GROUPS["get_events_parallel_group()<br/>Group processing"]
    PARALLEL_GROUPS --> CONFIG["apply_user_config()<br/>Optional configuration"]
    CONFIG --> GOAL_OUTPUT["GOAL File Generation<br/>Dependency graphs"]
```

The pipeline generates multiple intermediate outputs for debugging and analysis, including JSON files containing processed events, communicator information, and parallel group structures.

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:24-152](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:77-99]()

## Configuration and Options

The tracing system supports various configuration options to customize processing behavior:

| Option | Purpose | Default |
|--------|---------|---------|
| `--no-intermediate-output` | Skip intermediate JSON output | Generate all outputs |
| `--merge-non-overlap` | Merge non-overlapping stream events | No merging |
| `--zero-red-copy` | Set reduction/copy times to zero | Use NPKit benchmarks |
| `--unique-nic` | Assign separate NIC per GPU | Shared NIC |

These options allow users to adapt the tracing analysis to different experimental scenarios and validation requirements.

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:26-57](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:74-76]()

---

# Page: Runtime Measurement and Analysis

# Runtime Measurement and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/configs/astrasim_network.yml](scripts/configs/astrasim_network.yml)
- [scripts/configs/astrasim_sys.json](scripts/configs/astrasim_sys.json)
- [scripts/configs/lgs_ai_config.yaml](scripts/configs/lgs_ai_config.yaml)
- [scripts/configs/lgs_hpc_config.yaml](scripts/configs/lgs_hpc_config.yaml)
- [scripts/get_measured_runtime_ai.py](scripts/get_measured_runtime_ai.py)
- [scripts/nsys_reports_to_sqlite.sh](scripts/nsys_reports_to_sqlite.sh)
- [scripts/run_ai_app.py](scripts/run_ai_app.py)
- [scripts/run_ai_app.sh](scripts/run_ai_app.sh)
- [scripts/run_network_analytical.sh](scripts/run_network_analytical.sh)

</details>



This document covers the extraction and analysis of runtime measurements from application trace data in the ATLAHS system. It focuses on the post-processing phase where collected trace files are converted to analyzable formats and runtime metrics are extracted for validation purposes.

For information about the initial collection of trace data, see [AI/NCCL Tracing](#4.1). For storage-specific tracing approaches, see [Storage I/O Tracing](#4.3).

## Overview

The runtime measurement and analysis system processes trace data collected from distributed applications to extract precise timing measurements. This process is essential for validating simulator accuracy by comparing predicted performance against measured execution times.

The system supports two primary measurement approaches:
- **NVTX Profiling Marks**: Uses explicit profiling markers inserted into application code
- **NCCL Kernel Analysis**: Extracts timing from CUDA kernel execution patterns

## Trace Processing Workflow

```mermaid
flowchart TD
    NSYS["nsys-rep files<br/>(Binary trace data)"] --> CONVERT["nsys_reports_to_sqlite.sh<br/>(Batch conversion)"]
    CONVERT --> SQLITE["SQLite databases<br/>(Structured trace data)"]
    SQLITE --> EXTRACT["get_measured_runtime_ai.py<br/>(Runtime extraction)"]
    EXTRACT --> MARKS["nsys_profiling_marks_present()<br/>(Check for NVTX marks)"]
    EXTRACT --> KERNELS["get_actual_runtime()<br/>(NCCL kernel analysis)"]
    MARKS --> RUNTIME["Measured runtime<br/>(nanoseconds)"]
    KERNELS --> RUNTIME
    RUNTIME --> VALIDATE["Validation comparison<br/>(vs simulation results)"]
```

Sources: [scripts/nsys_reports_to_sqlite.sh:1-27](), [scripts/get_measured_runtime_ai.py:51-99]()

## SQLite Database Conversion

The first step in runtime analysis involves converting binary nsys reports to queryable SQLite databases. The `nsys_reports_to_sqlite.sh` script handles this conversion process.

### Conversion Process

The conversion script processes all nsys-rep files in a given directory:

| Step | Description | Command |
|------|-------------|---------|
| Discovery | Find all `*.nsys-rep` files | `ls ${REPORT_DIR}/*.nsys-rep` |
| Parallel conversion | Convert each file to SQLite | `nsys export --type=sqlite --force-overwrite=true` |
| Synchronization | Wait for all conversions | `wait` |

The script uses parallel processing to convert multiple trace files simultaneously, significantly reducing processing time for multi-node traces.

Sources: [scripts/nsys_reports_to_sqlite.sh:13-26]()

## Runtime Extraction Methods

The `get_measured_runtime_ai.py` script implements two complementary approaches for extracting runtime measurements from SQLite trace databases.

### NVTX Profiling Marks Method

```mermaid
flowchart LR
    SQLITE["SQLite Database"] --> QUERY["NVTX_EVENTS table<br/>WHERE text LIKE 'nsys profiling%'"]
    QUERY --> PARSE["Parse PID and timestamps<br/>from NVTX events"]
    PARSE --> MATCH["Match start/stop pairs<br/>by process ID"]
    MATCH --> CALCULATE["Calculate runtime<br/>(stop - start)"]
    CALCULATE --> MAX["Return maximum runtime<br/>across all processes"]
```

The function `nsys_profiling_marks_present()` searches for explicit profiling markers:

- Queries the `NVTX_EVENTS` table for profiling markers
- Extracts process IDs and timestamps from marker text
- Pairs start and stop events by PID
- Returns the maximum runtime across all processes

Sources: [scripts/get_measured_runtime_ai.py:8-48]()

### NCCL Kernel Analysis Method

```mermaid
flowchart LR
    SQLITE["SQLite Database"] --> CUPTI["CUPTI_ACTIVITY_KIND_KERNEL<br/>JOIN StringIds"]
    CUPTI --> FILTER["Filter kernels<br/>WHERE demangledName LIKE 'ncclDevKernel%'"]
    FILTER --> EARLIEST["Find earliest start time<br/>ORDER BY start ASC LIMIT 1"]
    FILTER --> LATEST["Find latest end time<br/>ORDER BY end DESC LIMIT 1"]
    EARLIEST --> RUNTIME["Calculate total runtime<br/>(latest_end - earliest_start)"]
    LATEST --> RUNTIME
```

The function `get_actual_runtime()` analyzes NCCL kernel execution patterns:

- Queries the `CUPTI_ACTIVITY_KIND_KERNEL` table for NCCL kernels
- Joins with `StringIds` table to get demangled kernel names
- Finds the earliest NCCL kernel start time across all ranks
- Finds the latest NCCL kernel end time across all ranks
- Calculates total application runtime as the span of NCCL activity

Sources: [scripts/get_measured_runtime_ai.py:51-81]()

## Automated Runtime Measurement Orchestration

The `run_ai_app.py` script provides a complete orchestration system for running applications and extracting runtime measurements across multiple trials.

### Execution Workflow

```mermaid
flowchart TD
    START["Application command<br/>(SLURM or direct)"] --> CLEAN["Clean trace directory<br/>rm -rf trace_dir"]
    CLEAN --> EXECUTE["Execute application<br/>(sbatch or direct)"]
    EXECUTE --> SLURM{"SLURM job?"}
    SLURM -->|Yes| WAIT["Monitor job completion<br/>sacct polling"]
    SLURM -->|No| CONVERT
    WAIT --> CONVERT["Convert traces<br/>nsys_reports_to_sqlite.sh"]
    CONVERT --> EXTRACT["Extract runtime<br/>get_measured_runtime_ai.py"]
    EXTRACT --> SAVE["Save to CSV<br/>trial,runtime format"]
    SAVE --> ARCHIVE["Archive traces<br/>Move to DATA_DIR/tmp_traces"]
    ARCHIVE --> NEXT{"More trials?"}
    NEXT -->|Yes| CLEAN
    NEXT -->|No| COMPLETE["Complete"]
```

### SLURM Integration

The system includes sophisticated SLURM job management:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `fetch_slurm_job_id()` | Extract job ID from sbatch output | Regex pattern matching |
| `slurm_job_finished()` | Poll job completion status | `sacct` command monitoring |
| Job monitoring | Block until completion | Configurable polling interval |

Sources: [scripts/run_ai_app.py:55-86](), [scripts/run_ai_app.py:128-137]()

## Data Management and Output Formats

### CSV Output Format

Runtime measurements are stored in a standardized CSV format:

```csv
trial,runtime
1,4500000000
2,4520000000
3,4480000000
```

Each row represents one trial execution with runtime measured in nanoseconds.

### Trace Archiving Strategy

The system implements a structured archiving approach:

- **Active traces**: Stored in working `trace_dir` during processing
- **Archived traces**: Moved to `DATA_DIR/tmp_traces/trial_N/` after processing
- **Cleanup**: Working directory cleaned between trials to prevent contamination

Sources: [scripts/run_ai_app.py:187-205]()

## Error Handling and Validation

### Database Validation

The runtime extraction process includes multiple validation steps:

| Validation | Check | Error Condition |
|------------|-------|-----------------|
| File existence | SQLite files present | No `.sqlite` files found |
| Query results | Expected column count | Malformed database schema |
| PID pairing | Start/stop event matching | Unpaired NVTX events |
| Runtime values | Positive runtime values | Invalid timestamp calculations |

### Process Monitoring

The system monitors execution at multiple levels:

- **Application execution**: Return code validation
- **SLURM job status**: State monitoring via `sacct`
- **File generation**: Verification of expected output files
- **Conversion success**: SQLite file count validation

Sources: [scripts/get_measured_runtime_ai.py:18-47](), [scripts/run_ai_app.py:123-126]()

## Integration with Validation Pipeline

Runtime measurements extracted by this system feed directly into the validation pipeline where they are compared against simulator predictions. The measurements provide ground truth data for assessing simulator accuracy across different workloads and system configurations.

The extracted runtime data is consumed by validation experiments that compare predicted execution times from LogGOPSim, HTSim, and AstraSim against these measured values to quantify simulator accuracy and identify performance bottlenecks.

Sources: [scripts/run_ai_app.py:166-185]()

---

# Page: Storage I/O Tracing

# Storage I/O Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goal_gen/storage/block-io-tracer/README.md](goal_gen/storage/block-io-tracer/README.md)
- [goal_gen/storage/block-io-tracer/src/block-io-tracer.py](goal_gen/storage/block-io-tracer/src/block-io-tracer.py)

</details>



This document covers the storage I/O tracing capabilities within ATLAHS, specifically focused on capturing block-level I/O operations from storage applications using eBPF-based tracing. This tracing forms the foundation for generating GOAL files that can be consumed by network simulators to model storage workload behavior.

For information about AI application tracing using NCCL, see [AI/NCCL Tracing](#4.1). For details on how storage traces are converted to GOAL files, see [GOAL Generation](#5).

## Overview

The storage I/O tracing system in ATLAHS captures block-level I/O operations from storage applications running on Linux systems. Unlike application-level tracing that focuses on communication patterns, storage I/O tracing monitors the fundamental disk operations that drive network traffic in distributed storage systems.

The tracing approach uses eBPF (Extended Berkeley Packet Filter) technology through the `bpftrace` utility to instrument kernel-level block I/O operations without requiring application modifications or significant performance overhead.

```mermaid
graph TD
    subgraph "Storage Applications"
        APP["Storage Application<br/>(e.g., DirectDrive)"]
    end
    
    subgraph "Kernel Block Layer"
        KERNEL["Linux Block Layer<br/>block_rq_issue tracepoint"]
    end
    
    subgraph "Tracing Infrastructure"
        BPF["BPF Script<br/>io-trace.bt"]
        BPFTRACE["bpftrace Runtime<br/>Kernel instrumentation"]
    end
    
    subgraph "Trace Output"
        IOTRACE["I/O Trace File<br/>*.io format"]
    end
    
    subgraph "GOAL Generation"
        GOALGEN["Storage GOAL Generator<br/>DirectDriveSim"]
        GOALFILE["GOAL Files<br/>*.goal"]
    end

    APP --> KERNEL
    KERNEL --> BPFTRACE
    BPF --> BPFTRACE
    BPFTRACE --> IOTRACE
    IOTRACE --> GOALGEN
    GOALGEN --> GOALFILE
```

**Storage I/O Tracing Architecture**

Sources: [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:1-130](), [goal_gen/storage/block-io-tracer/README.md:1]()

## Block I/O Tracer Implementation

The core storage I/O tracing functionality is implemented in the `block-io-tracer.py` script, which provides a Python wrapper around eBPF tracing capabilities.

### Tracer Components

```mermaid
graph TD
    subgraph "block-io-tracer.py"
        MAIN["main()<br/>Argument parsing"]
        VALIDATE["Application Validation<br/>pgrep checks"]
        BPFGEN["write_bpf_script()<br/>Dynamic BPF generation"]
        TRACER["trace_io_operations()<br/>bpftrace execution"]
    end
    
    subgraph "Generated Assets"
        BPFSCRIPT["io-trace.bt<br/>eBPF script"]
        OUTPUT["*.io trace file<br/>CSV format"]
    end
    
    subgraph "External Dependencies"
        BPFTRACE["bpftrace utility<br/>eBPF runtime"]
        PGREP["pgrep command<br/>Process validation"]
    end

    MAIN --> VALIDATE
    VALIDATE --> PGREP
    VALIDATE --> BPFGEN
    BPFGEN --> BPFSCRIPT
    BPFSCRIPT --> TRACER
    TRACER --> BPFTRACE
    TRACER --> OUTPUT
```

**Block I/O Tracer Component Architecture**

The tracer operates through several key functions:

- **`write_bpf_script()`** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:20-58]() - Dynamically generates eBPF scripts that target specific applications by process name
- **`trace_io_operations()`** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:60-90]() - Executes the generated BPF script using `bpftrace` and manages the tracing session
- **Application validation** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:119-123]() - Verifies target applications are running before starting trace

Sources: [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:20-90](), [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:119-123]()

### eBPF Script Generation

The system dynamically generates eBPF scripts tailored to the specific applications being traced. Each application is assigned a unique identifier to distinguish I/O operations in the trace output.

```mermaid
graph LR
    subgraph "Input"
        APPS["Application Names<br/>['app1', 'app2']"]
        TIME["Optional Time Limit<br/>seconds"]
    end
    
    subgraph "BPF Script Generation"
        APPIDS["app_ids mapping<br/>{app: id}"]
        TRACEPOINT["block:block_rq_issue<br/>Kernel tracepoint"]
        FILTER["Process Name Filter<br/>comm == 'app'"]
        TIMER["Optional Timer<br/>interval:s:1"]
    end
    
    subgraph "Output"
        BPFFILE["io-trace.bt<br/>Generated script"]
    end

    APPS --> APPIDS
    TIME --> TIMER
    APPIDS --> TRACEPOINT
    TRACEPOINT --> FILTER
    FILTER --> BPFFILE
    TIMER --> BPFFILE
```

**BPF Script Generation Process**

The generated BPF script structure includes:
- **Tracepoint attachment** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:34-38]() - Attaches to `tracepoint:block:block_rq_issue` for each target application
- **Process filtering** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:35]() - Uses `comm == "{app}"` to filter by process name
- **Data extraction** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:37]() - Captures sector, bytes, rwbs (read/write/barrier/sync flags), and elapsed time
- **Optional time limiting** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:40-52]() - Adds timer-based exit logic when duration is specified

Sources: [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:28-58]()

## Trace Output Format

The block I/O tracer generates trace files in CSV format with the following structure:

| Field | Description | Source |
|-------|-------------|---------|
| `app_id` | Application identifier (0-indexed) | Generated by `app_ids` mapping |
| `sector` | Block device sector number | `args->sector` from tracepoint |
| `bytes` | Number of bytes in I/O operation | `args->bytes` from tracepoint |
| `rwbs` | Read/Write/Barrier/Sync flags | `args->rwbs` from tracepoint |
| `elapsed` | Timestamp in nanoseconds | `elapsed` from bpftrace |

Example trace output:
```
0,2048,4096,WS,1234567890
1,4096,8192,R,1234567891
0,6144,4096,W,1234567892
```

The trace format is designed for efficient parsing by downstream GOAL generation tools that need to reconstruct storage access patterns and timing relationships.

Sources: [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:37]()

## Usage and Requirements

### Prerequisites

The storage I/O tracer requires several system-level dependencies:

- **Root privileges** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:100]() - Required for eBPF kernel instrumentation
- **bpftrace utility** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:103-107]() - eBPF frontend for script execution
- **Running target applications** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:119-123]() - Applications must be active during tracing

### Command Line Interface

```bash
# Basic usage - trace specific applications
sudo python block-io-tracer.py -a app1 app2

# Specify output file
sudo python block-io-tracer.py -a myapp -o custom-trace.io

# Time-limited tracing
sudo python block-io-tracer.py -a myapp -t 60
```

**Arguments:**
- **`-a/--apps`** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:94]() - Required list of application names to trace
- **`-o/--output`** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:95]() - Optional output file path (defaults to `<hostname>-io-trace.io`)
- **`-t/--time`** [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:96-97]() - Optional time limit in seconds

The tracer validates that target applications are running using `pgrep` before starting the trace session, ensuring that meaningful I/O data will be captured.

Sources: [goal_gen/storage/block-io-tracer/src/block-io-tracer.py:92-127]()

## Integration with GOAL Generation

The storage I/O traces generated by this system serve as input to the storage GOAL generation pipeline. The trace data captures the temporal patterns and access characteristics of storage workloads, which can then be modeled in network simulators to understand how storage traffic behaves under different network conditions.

The trace files are designed to be consumed by DirectDriveSim and other storage simulation components that convert low-level I/O operations into network communication patterns suitable for LogGOPSim and HTSim simulation backends.

Sources: [goal_gen/storage/block-io-tracer/README.md:1]()

---

# Page: GOAL Generation

# GOAL Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py)
- [goal_gen/ai/nccl_goal_generator/get_traced_events.py](goal_gen/ai/nccl_goal_generator/get_traced_events.py)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [sim/README.md](sim/README.md)

</details>



This document covers the GOAL generation process in ATLAHS, which converts application traces from various domains (AI, HPC, storage) into standardized GOAL files that can be consumed by simulation backends. For information about specific AI GOAL generation workflows, see [AI GOAL Generation](#5.1). For details on combining multiple GOAL files for complex scenarios, see [GOAL File Merging](#5.2).

## Overview

GOAL generation is the critical transformation layer in ATLAHS that bridges the gap between domain-specific application traces and simulator-agnostic execution models. The process takes raw performance traces from different application domains and converts them into structured dependency graphs that preserve timing relationships and communication patterns.

```mermaid
graph TD
    subgraph "Domain Traces"
        NSYS["NCCL Traces<br/>(nsys sqlite files)"]
        PMPI["MPI Traces<br/>(PMPI logs)"] 
        BLOCKIO["Block I/O Traces<br/>(bpftrace output)"]
    end
    
    subgraph "GOAL Generators"
        AIGEN["get_traced_events.py<br/>AI GOAL Generator"]
        HPCGEN["HPC GOAL Generator<br/>(PMPI parser)"]
        STORAGEN["DirectDriveSim<br/>Storage GOAL Generator"]
    end
    
    subgraph "GOAL Output"
        GOALFILES["*.goal files<br/>Dependency graphs"]
        GOALBIN["*.bin files<br/>Binary format"]
    end
    
    subgraph "Simulation Backends"
        LGS["LogGOPSim<br/>txt2bin converter"]
        HTSIM["HTSim<br/>Packet simulation"]
        ASTRASIM["AstraSim<br/>AI training simulation"]
    end
    
    NSYS --> AIGEN
    PMPI --> HPCGEN  
    BLOCKIO --> STORAGEN
    
    AIGEN --> GOALFILES
    HPCGEN --> GOALFILES
    STORAGEN --> GOALFILES
    
    GOALFILES --> LGS
    GOALFILES --> HTSIM
    GOALFILES --> ASTRASIM
    
    LGS --> GOALBIN
```

**GOAL Generation Process Overview**

The GOAL format represents computational tasks and their dependencies as a directed acyclic graph (DAG), where vertices represent computation or communication operations and edges represent dependencies between operations.

Sources: [goal_gen/ai/README.md:7-36](), [sim/README.md:1-7]()

## Domain-Specific GOAL Generators

ATLAHS supports three primary domains, each with specialized GOAL generation toolchains:

| Domain | Generator | Input Format | Key Components |
|--------|-----------|--------------|----------------|
| AI/NCCL | `get_traced_events.py` | SQLite traces from nsys | `nsys_events.py`, `manipulate_events.py` |
| HPC/MPI | PMPI parser | MPI trace logs | Event correlation, dependency analysis |
| Storage | DirectDriveSim | Block I/O traces | Request dependency modeling |

### AI GOAL Generation Architecture

The AI domain uses the most sophisticated GOAL generation pipeline, processing NCCL communication traces from distributed GPU training:

```mermaid
graph TD
    subgraph "Trace Processing Pipeline"
        SQLITE["SQLite Files<br/>(nsys exports)"]
        NSYSEVENTS["get_nsys_events()<br/>Parse NVTX events"]
        MERGEEVENTS["merge_nsys_events()<br/>Correlate GPU timings"]
        CHECKPAIRS["check_events_pair()<br/>Validate event consistency"]
        PARALLELGROUPS["get_events_parallel_group()<br/>Group concurrent events"]
    end
    
    subgraph "Dependency Generation"
        EVENTSDEP["get_events_dependency()<br/>High-level dependencies"]
        INGPUDEP["get_in_gpu_microevents_dependency()<br/>Intra-GPU operations"]
        INTERNODEDEP["get_inter_node_microevents_dependency()<br/>Network communication"]
    end
    
    subgraph "Output GOAL Files"
        EVENTGOAL["Events_Dependency.goal<br/>Event-level graph"]
        INGPUGOAL["InGPU_MicroEvents_Dependency.goal<br/>GPU micro-operations"]
        INTERNODEGOAL["InterNode_MicroEvents_Dependency.goal<br/>Final simulation input"]
    end
    
    SQLITE --> NSYSEVENTS
    NSYSEVENTS --> MERGEEVENTS
    MERGEEVENTS --> CHECKPAIRS
    CHECKPAIRS --> PARALLELGROUPS
    
    PARALLELGROUPS --> EVENTSDEP
    PARALLELGROUPS --> INGPUDEP
    PARALLELGROUPS --> INTERNODEDEP
    
    EVENTSDEP --> EVENTGOAL
    INGPUDEP --> INGPUGOAL
    INTERNODEDEP --> INTERNODEGOAL
```

**AI GOAL Generation Pipeline**

Sources: [goal_gen/ai/nccl_goal_generator/get_traced_events.py:24-153](), [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:132-224]()

## GOAL File Structure and Syntax

GOAL files use a text-based format that represents computational tasks and their dependencies. The key elements include:

### Task Definitions

```
l<task_id>: <operation_type> <parameters>
```

Common operation types:
- `calc <time> cpu <cpu_id>` - Computation task
- `send <bytes>b to <rank> tag <tag> cpu <cpu_id> nic <nic_id>` - Network send
- `recv <bytes>b from <rank> tag <tag> cpu <cpu_id> nic <nic_id>` - Network receive

### Dependency Specifications

```
l<task_id> requires l<dependency_task_id>
```

### File Header

```
num_ranks <number_of_ranks>
rank <rank_id> {
    // tasks for this rank
}
```

Sources: [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py:18-40]()

## NCCL Communication Pattern Processing

The AI GOAL generator implements detailed models of NCCL collective communication algorithms:

```mermaid
graph LR
    subgraph "NCCL Event Types"
        ALLREDUCE["AllReduce<br/>Ring/Tree algorithms"]
        BROADCAST["Broadcast<br/>Ring algorithm"]
        ALLGATHER["AllGather<br/>Ring algorithm"]
        REDUCESCATTER["ReduceScatter<br/>Ring algorithm"]
        P2P["Send/Recv<br/>Point-to-point"]
    end
    
    subgraph "Protocol Handlers"
        LL["LL Protocol<br/>protocol='0'"]
        SIMPLE["Simple Protocol<br/>protocol='2'"] 
    end
    
    subgraph "Micro-Operations"
        SEND["Network Send"]
        RECV["Network Receive"]
        REDUCE["Reduction Compute"]
        COPY["Memory Copy"]
    end
    
    ALLREDUCE --> LL
    ALLREDUCE --> SIMPLE
    BROADCAST --> LL
    BROADCAST --> SIMPLE
    
    LL --> SEND
    LL --> RECV
    LL --> REDUCE
    LL --> COPY
    
    SIMPLE --> SEND
    SIMPLE --> RECV
    SIMPLE --> REDUCE
    SIMPLE --> COPY
```

**NCCL Communication Pattern Decomposition**

The generator processes NCCL events by parsing communication patterns from `nsys_events.py` and decomposing them into micro-operations based on the specific algorithm and protocol used.

Sources: [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:275-700](), [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py:206-985]()

## Configuration and Profiling Integration

The GOAL generation process incorporates performance profiling data to accurately model computation times:

### NPKit Profiling Integration

```mermaid
graph TD
    subgraph "Profiling Data"
        NPKIT_SIMPLE["npkit_file_Simple<br/>Simple protocol timings"]
        NPKIT_LL["npkit_file_LL<br/>LL protocol timings"]
    end
    
    subgraph "Timing Functions"
        REDTIME["get_reduction_time()<br/>Compute reduction latency"]
        COPYTIME["get_copy_time()<br/>Memory copy latency"]
        INTRETIME["get_intra_node_gpu_transfer_time()<br/>GPU-GPU transfer"]
    end
    
    subgraph "Configuration"
        NODECONFIG["config_node_gpu<br/>YAML topology config"]
        USERCONFIG["apply_user_config()<br/>Custom GPU mapping"]
    end
    
    NPKIT_SIMPLE --> REDTIME
    NPKIT_LL --> REDTIME
    NPKIT_SIMPLE --> COPYTIME
    NPKIT_LL --> COPYTIME
    
    NODECONFIG --> USERCONFIG
    USERCONFIG --> REDTIME
    USERCONFIG --> COPYTIME
```

**Profiling and Configuration Integration**

Sources: [goal_gen/ai/nccl_goal_generator/get_traced_events.py:42-58](), [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/reduction_copy_time.py]()

## Storage GOAL Generation

For storage applications, ATLAHS includes the DirectDriveSim tool for converting block I/O traces into GOAL files:

```mermaid
graph LR
    subgraph "Storage Tracing"
        BPFTRACE["bpftrace<br/>Block I/O events"]
        BLOCKTRACER["block-io-tracer<br/>Request capture"]
    end
    
    subgraph "DirectDriveSim"
        PARSER["Trace Parser<br/>I/O pattern analysis"]
        DEPGEN["Dependency Generator<br/>Request ordering"]
        GOALGEN["GOAL Generator<br/>Storage request graph"]
    end
    
    subgraph "Storage GOAL"
        STORAGEGOAL["Storage GOAL files<br/>I/O dependency graph"]
    end
    
    BPFTRACE --> BLOCKTRACER
    BLOCKTRACER --> PARSER
    PARSER --> DEPGEN
    DEPGEN --> GOALGEN
    GOALGEN --> STORAGEGOAL
```

**Storage GOAL Generation Pipeline**

The DirectDriveSim component specifically targets Azure Direct Drive storage patterns but serves as a reference implementation for other storage systems.

Sources: [goal_gen/storage/README.md:1-7](), [.gitmodules:1-3]()

---

# Page: AI GOAL Generation

# AI GOAL Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ai/scripts/run_megatron.sh](apps/ai/scripts/run_megatron.sh)
- [apps/ai/scripts/run_moe.sh](apps/ai/scripts/run_moe.sh)
- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py)
- [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py](goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py)
- [goal_gen/ai/nccl_goal_generator/get_traced_events.py](goal_gen/ai/nccl_goal_generator/get_traced_events.py)

</details>



The AI GOAL Generation system converts NCCL traces from distributed AI training applications into GOAL files suitable for network simulation. This process captures communication patterns from frameworks like Megatron-LM and transforms them into standardized simulation inputs that can be consumed by LogGOPSim, HTSim, and AstraSim backends.

For information about HPC GOAL generation from MPI traces, see [HPC GOAL Generation](#5.2). For merging multiple GOAL files for multi-job scenarios, see [GOAL File Merging](#5.2).

## Overview

The AI GOAL generation pipeline consists of four main stages: application tracing, trace parsing, event processing, and dependency analysis. The system instruments AI training applications using NVIDIA Nsight Systems (`nsys`) to capture NCCL communication events, then converts these traces into GOAL format files that preserve both temporal dependencies and communication patterns.

```mermaid
graph TD
    subgraph "AI_Training_Applications"
        MEGATRON["Megatron-LM Training"]
        MOE["Mixture of Experts"]
        VLLM["vLLM Inference"]
    end

    subgraph "Tracing_Infrastructure"
        NSYS["nsys profile --trace='nvtx,cuda'"]
        NVTX["NVTX Annotations"]
        NCCL_LIB["Custom NCCL Library with NVTX"]
    end

    subgraph "Trace_Processing"
        SQLITE_CONVERT["nsys_reports_to_sqlite.sh"]
        GET_EVENTS["get_traced_events.py"]
        NSYS_EVENTS["nsys_events.py::get_nsys_events()"]
    end

    subgraph "Event_Analysis"
        MERGE_EVENTS["manipulate_events.py::merge_nsys_events()"]
        PARALLEL_GROUP["manipulate_events.py::get_events_parallel_group()"]
        IN_GPU_DEP["in_gpu_dependency.py::get_in_gpu_microevents_dependency()"]
        INTER_NODE_DEP["inter_node_dependency.py::get_inter_node_microevents_dependency()"]
    end

    subgraph "GOAL_Output"
        EVENTS_GOAL["Events_Dependency.goal"]
        INGPU_GOAL["InGPU_MicroEvents_Dependency.goal"]
        INTERNODE_GOAL["InterNode_MicroEvents_Dependency.goal"]
    end

    MEGATRON --> NSYS
    MOE --> NSYS
    VLLM --> NSYS
    NSYS --> SQLITE_CONVERT
    NVTX --> NSYS
    NCCL_LIB --> NVTX

    SQLITE_CONVERT --> GET_EVENTS
    GET_EVENTS --> NSYS_EVENTS
    NSYS_EVENTS --> MERGE_EVENTS
    MERGE_EVENTS --> PARALLEL_GROUP
    PARALLEL_GROUP --> IN_GPU_DEP
    PARALLEL_GROUP --> INTER_NODE_DEP
    IN_GPU_DEP --> INGPU_GOAL
    INTER_NODE_DEP --> INTERNODE_GOAL
    PARALLEL_GROUP --> EVENTS_GOAL
```

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:24-153](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:14-32](), [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:15-224]()

## AI Application Tracing

AI applications are instrumented using NVIDIA Nsight Systems (`nsys`) to capture NCCL communication events during distributed training. The tracing process leverages a custom NCCL library that injects NVTX annotations for each communication operation.

### Trace Collection Setup

Training scripts like `run_megatron.sh` and `run_moe.sh` support automatic trace collection when the `--trace atlahs` flag is provided. The tracing infrastructure captures:

- **NCCL Communication Events**: AllReduce, Broadcast, Reduce, AllGather, ReduceScatter, Send/Recv operations
- **Communicator Information**: Rank mappings, channel topologies (Ring/Tree), protocol details
- **Timing Information**: Host event timestamps, GPU kernel execution intervals
- **Protocol Details**: Algorithm selection (Ring/Tree), protocol type (LL/Simple), chunk and slice parameters

```mermaid
graph LR
    subgraph "Training_Launch"
        SLURM["SLURM Job Scheduler"]
        TORCHRUN["torchrun launcher"]
        MEGATRON_SCRIPT["run_megatron.sh --trace atlahs"]
    end

    subgraph "Instrumentation"
        CUSTOM_NCCL["/users/.../nccl_nvtx/nccl/build/lib/libnccl.so"]
        NSYS_PROFILE["nsys profile --trace='nvtx,cuda' --output=nsys_report_%h_%p.nsys-rep"]
        NVTX_MARKERS["NVTX event annotations"]
    end

    subgraph "Trace_Files"
        NSYS_REPORTS["nsys_report_hostname_pid.nsys-rep"]
        SQLITE_DB["nsys_report_hostname_pid.sqlite"]
    end

    SLURM --> TORCHRUN
    TORCHRUN --> MEGATRON_SCRIPT
    MEGATRON_SCRIPT --> NSYS_PROFILE
    NSYS_PROFILE --> CUSTOM_NCCL
    CUSTOM_NCCL --> NVTX_MARKERS
    NVTX_MARKERS --> NSYS_REPORTS
    NSYS_REPORTS --> SQLITE_DB
```

**Sources:** [apps/ai/scripts/run_megatron.sh:303-325](), [apps/ai/scripts/run_moe.sh:305-331](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:62-77]()

### NCCL Event Patterns

The tracing system captures detailed NCCL events with regex patterns that extract communication parameters. Each event contains communicator hash, stream information, data sizes, and operation-specific details.

| Event Type | Pattern | Key Information |
|------------|---------|-----------------|
| AllReduce | `ncclAllReduce\(\): commHash (\S+), stream (\S+), data_size (\d+), type_size (\d+), red_op (\d+)` | Reduction operation, data size |
| Broadcast | `ncclBroadcast\(\): commHash (\S+), stream (\S+), data_size (\d+), type_size (\d+), root (\d+)` | Root rank, broadcast size |
| Send/Recv | `ncclSend\(\): commHash (\S+), stream (\S+), data_size (\d+), type_size (\d+), receiver_rank (\d+)` | Peer rank, message size |

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:211-230](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:275-330]()

## Trace Data Processing

The `get_traced_events.py` script orchestrates the conversion of nsys SQLite reports into structured event data. The process involves parsing communicator topologies, extracting timing information, and correlating NCCL events with GPU kernel execution.

### SQLite Report Parsing

The `get_nsys_events()` function processes each SQLite report file to extract NCCL events and communicator information. The parser handles multiple GPUs per host and correlates process IDs with GPU identifiers.

```mermaid
graph TD
    subgraph "SQLite_Parsing"
        SQLITE_FILES["*.sqlite files"]
        HOSTNAME_EXTRACT["Regex: nsys_report_([^.]+)\."]
        PID_TO_GPU["pid_to_gpuId mapping"]
        COMM_INFO_EXTRACT["Regex: commHash (\S+) commId (\S+) rank (\d+) nranks (\d+)"]
    end

    subgraph "Event_Extraction"
        NVTX_QUERY["SELECT text, start, end FROM NVTX_EVENTS"]
        NCCL_PATTERNS["Pattern matching for NCCL operations"]
        TOPOLOGY_PARSING["Ring/Tree channel extraction"]
        TIMING_CORRELATION["Correlate host and GPU timestamps"]
    end

    subgraph "Data_Structures"
        COMM_INFO_DICT["comm_info: {commId: {nranks, gpuId_To_rank, rank_To_rankInfo}}"]
        NCCL_EVENTS_DICT["nccl_events: {goal_rank: {gpuId: {streamId: [events]}}}"]
        PROFILE_INTERVALS["profile_interval: {gpuId: {start, end}}"]
    end

    SQLITE_FILES --> HOSTNAME_EXTRACT
    HOSTNAME_EXTRACT --> PID_TO_GPU
    PID_TO_GPU --> COMM_INFO_EXTRACT
    COMM_INFO_EXTRACT --> NVTX_QUERY
    NVTX_QUERY --> NCCL_PATTERNS
    NCCL_PATTERNS --> TOPOLOGY_PARSING
    TOPOLOGY_PARSING --> TIMING_CORRELATION
    TIMING_CORRELATION --> COMM_INFO_DICT
    TIMING_CORRELATION --> NCCL_EVENTS_DICT
    TIMING_CORRELATION --> PROFILE_INTERVALS
```

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:15-32](), [goal_gen/ai/nccl_goal_generator/generator_modules/nsys_events.py:62-180](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:64-90]()

### Event Merging and Validation

The `merge_nsys_events()` function correlates NCCL host events with CUPTI GPU kernel execution data. This ensures that each communication operation has both host-side timing information and GPU execution intervals.

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:15-35](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:92-99]()

## Event Organization and Dependencies

The processed events are organized into parallel groups and analyzed for dependencies. The system distinguishes between grouped operations (using `ncclGroupStart`/`ncclGroupEnd`) and individual operations, maintaining proper dependency relationships.

### Parallel Event Grouping

The `get_events_parallel_group()` function organizes events into execution groups that can run concurrently on the GPU. This grouping preserves the original NCCL operation batching while providing timing boundaries for simulation.

```mermaid
graph TD
    subgraph "Event_Types"
        INDIVIDUAL["Individual NCCL Operations"]
        GROUP_COLL["GroupColl (ncclGroupStart/End)"]
        GROUP_P2P["GroupP2P (Point-to-Point batches)"]
    end

    subgraph "Timing_Information"
        HOST_START["ts_group_host_start"]
        GPU_START["ts_group_gpu_start"]
        GPU_END["ts_group_gpu_end"]
    end

    subgraph "Event_Structure"
        EVENTS_ARRAY["events: [operation_details]"]
        STREAM_GROUPING["Per-stream event organization"]
        RANK_HIERARCHY["goal_rank -> gpuId -> streamId -> [groups]"]
    end

    INDIVIDUAL --> HOST_START
    GROUP_COLL --> HOST_START
    GROUP_P2P --> HOST_START
    HOST_START --> GPU_START
    GPU_START --> GPU_END
    GPU_START --> EVENTS_ARRAY
    EVENTS_ARRAY --> STREAM_GROUPING
    STREAM_GROUPING --> RANK_HIERARCHY
```

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/manipulate_events.py:132-224](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:114-119]()

### In-GPU Dependency Analysis

The `get_in_gpu_microevents_dependency()` function decomposes high-level NCCL operations into primitive send/receive operations based on the specific algorithm and protocol used. For Ring AllReduce operations, this includes detailed modeling of the reduction phases.

#### Ring AllReduce Decomposition

Ring AllReduce operations are decomposed into multiple phases based on NCCL's internal algorithm:

1. **Initial Send Phase**: Each rank sends its chunk to the next rank
2. **Reduce-Send Phases**: Intermediate reduction and forwarding steps
3. **Reduce-Copy-Send Phase**: Final reduction with result copying
4. **Copy-Send Phases**: Distribution of final results
5. **Final Receive Phase**: Reception of the last chunk

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py:175-610](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:136-145]()

### Inter-Node Dependency Generation

The `get_inter_node_microevents_dependency()` function translates the micro-events into GOAL file format, distinguishing between intra-node GPU transfers and inter-node network communication. It assigns CPU and NIC identifiers for proper resource modeling.

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py:5-1326](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:147-151]()

## GOAL File Output

The system generates three levels of GOAL files with increasing detail:

| File | Purpose | Content |
|------|---------|---------|
| `Events_Dependency.goal` | High-level operations | NCCL operation boundaries and host-GPU synchronization |
| `InGPU_MicroEvents_Dependency.goal` | Micro-operation structure | Detailed send/receive decomposition without network modeling |
| `InterNode_MicroEvents_Dependency.goal` | Full simulation model | Complete network communication with CPU/NIC assignment |

### GOAL File Format Structure

Each GOAL file contains rank-specific task definitions with dependencies, computation times, and communication operations:

```
num_ranks 4

rank 0 {
l1: calc 0 cpu 0
l2: calc 0 cpu 0
l3: calc 1500000 cpu 1
l3 requires l1
l4: send 4194304b to 1 tag 00000101 cpu 1 nic 0
l4 requires l3
l2 requires l4
}
```

**Sources:** [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py:18-40](), [goal_gen/ai/nccl_goal_generator/get_traced_events.py:130-151]()

## Configuration and Advanced Options

The AI GOAL generator supports several configuration options for customizing the trace processing and output generation:

### Command Line Options

- `--zero-red-copy`: Sets reduction and copy computation times to zero for pure communication analysis
- `--merge-non-overlap`: Merges non-overlapping events across streams to reduce simulation complexity
- `--unique-nic`: Assigns separate NIC identifiers for each GPU to model independent network interfaces
- `--config_node_gpu`: Applies user-defined node and GPU mappings from YAML configuration

### NPKit Integration

The system integrates with NPKit benchmark results to provide realistic computation times for reduction and copy operations based on the specific protocol and data sizes used.

**Sources:** [goal_gen/ai/nccl_goal_generator/get_traced_events.py:34-58](), [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/inter_node_dependency.py:8-14]()

---

# Page: GOAL File Merging

# GOAL File Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goal_gen/README.md](goal_gen/README.md)
- [goal_gen/merge_goals.py](goal_gen/merge_goals.py)
- [goal_gen/merge_goals_config.json](goal_gen/merge_goals_config.json)

</details>



## Purpose and Scope

GOAL File Merging enables simulation of multi-job and multi-tenant scenarios by combining multiple individual GOAL files into a single unified GOAL file. This capability is essential for studying network performance under realistic datacenter conditions where multiple applications compete for shared network resources.

The merging process handles rank mapping, schedule remapping, and dependency preservation across different job placement strategies. For information about generating individual GOAL files from application traces, see [AI GOAL Generation](#5.1).

## Merging Modes

The GOAL file merging system supports two primary modes that reflect different datacenter deployment scenarios:

### Multi-Job Mode
In multi-job mode, each application's ranks are placed on separate physical nodes. This simulates scenarios where different applications are allocated to distinct hardware resources but share the same network infrastructure.

### Multi-Tenant Mode  
In multi-tenant mode, ranks from different applications can be co-located on the same physical nodes. This simulates containerized or virtualized environments where multiple workloads share compute resources.

**Multi-Job vs Multi-Tenant Rank Placement**
```mermaid
graph TD
    subgraph "Multi-Job Mode"
        App1["App1 (4 ranks)"] --> Node0["Node 0: Rank 0"]
        App1 --> Node1["Node 1: Rank 1"] 
        App1 --> Node2["Node 2: Rank 2"]
        App1 --> Node3["Node 3: Rank 3"]
        
        App2["App2 (4 ranks)"] --> Node4["Node 4: Rank 0"]
        App2 --> Node5["Node 5: Rank 1"]
        App2 --> Node6["Node 6: Rank 2"] 
        App2 --> Node7["Node 7: Rank 3"]
    end
    
    subgraph "Multi-Tenant Mode"
        App1_MT["App1 (4 ranks)"] --> NodeA0["Node 0: App1 Rank 0, App2 Rank 0"]
        App1_MT --> NodeA1["Node 1: App1 Rank 1, App2 Rank 1"]
        App1_MT --> NodeA2["Node 2: App1 Rank 2, App2 Rank 2"]
        App1_MT --> NodeA3["Node 3: App1 Rank 3, App2 Rank 3"]
        
        App2_MT["App2 (4 ranks)"] --> NodeA0
        App2_MT --> NodeA1
        App2_MT --> NodeA2
        App2_MT --> NodeA3
    end
```

Sources: [goal_gen/README.md:7-8](), [goal_gen/merge_goals.py:47-64]()

## Configuration System

GOAL file merging is controlled through a JSON configuration file that specifies the merging parameters and job placement strategy.

### Configuration Parameters

| Parameter | Type | Description | Supported Values |
|-----------|------|-------------|------------------|
| `mode` | string | Merging mode | `"multi-job"`, `"multi-tenant"` |
| `goal_files` | array | List of GOAL files to merge | File paths |
| `pattern` | string/array | Rank placement pattern | `"packed"`, `"round_robin"`, `"random"`, custom array |
| `share-nic` | boolean | Whether ranks share NICs (multi-tenant only) | `true`, `false` |

**Configuration Processing Flow**
```mermaid
graph TD
    ConfigFile["merge_goals_config.json"] --> LoadConfig["get_config()"]
    LoadConfig --> ValidateMode["Validate mode parameter"]
    ValidateMode --> LoadRanks["load_number_of_ranks()"]
    LoadRanks --> GenerateMapping["get_rank_mapping()"]
    GenerateMapping --> ExecuteMode["generate_multi_job_goal() or generate_multi_tenant_goal()"]
    ExecuteMode --> OutputFile["Merged GOAL file"]
    
    subgraph "Mapping Functions"
        PackedMap["get_packed_mapping()"]
        RoundRobinMap["get_round_robin_mapping()"]
        RandomMap["get_random_mapping()"]
        CustomPattern["verify_custom_pattern()"]
    end
    
    GenerateMapping --> PackedMap
    GenerateMapping --> RoundRobinMap
    GenerateMapping --> RandomMap
    GenerateMapping --> CustomPattern
```

Sources: [goal_gen/merge_goals.py:35-41](), [goal_gen/merge_goals.py:288-301](), [goal_gen/merge_goals_config.json:1-9]()

## Rank Mapping Patterns

The system provides multiple strategies for mapping application ranks to global node positions:

### Packed Pattern
Assigns consecutive ranks from each job to consecutive global nodes. This maximizes locality within each application.

### Round-Robin Pattern  
Interleaves ranks from different jobs across nodes. Only supported in multi-job mode.

### Random Pattern
Randomly distributes ranks across available nodes. Supports both multi-job and multi-tenant modes.

### Custom Pattern
Allows explicit specification of rank-to-node mappings through nested arrays.

**Rank Mapping Pattern Examples**
```mermaid
graph TD
    subgraph "Input: 2 Jobs, 4 Ranks Each"
        Job0["Job 0: [0,1,2,3]"]
        Job1["Job 1: [0,1,2,3]"]
    end
    
    subgraph "Packed Pattern"
        Packed["[[0,1,2,3], [4,5,6,7]]"]
    end
    
    subgraph "Round-Robin Pattern"  
        RoundRobin["[[0,2,4,6], [1,3,5,7]]"]
    end
    
    subgraph "Random Pattern"
        Random["[[4,0,6,2], [5,1,7,3]]"]
    end
    
    Job0 --> Packed
    Job1 --> Packed
    Job0 --> RoundRobin
    Job1 --> RoundRobin
    Job0 --> Random
    Job1 --> Random
```

Sources: [goal_gen/merge_goals.py:47-109](), [goal_gen/README.md:11-15]()

## Implementation Architecture

The merging implementation follows a modular design with separate components for mapping generation, GOAL file processing, and output generation.

### Core Components

**Merging System Components**
```mermaid
graph TD
    subgraph "Input Processing"
        LoadNumRanks["load_number_of_ranks()"]
        GetRankPos["get_rank_pos_in_goal_files()"]
    end
    
    subgraph "Mapping Generation"
        GetRankMapping["get_rank_mapping()"]
        RankMappingToJobRanks["rank_mapping_to_job_ranks()"]
        RankRemapForJob["rank_remap_for_job()"]
    end
    
    subgraph "Output Generation"
        WriteRankSched["write_rank_sched_to_output()"]
        GenerateMultiJob["generate_multi_job_goal()"]
        GenerateMultiTenant["generate_multi_tenant_goal()"]
    end
    
    subgraph "Utility Functions"
        PrintWarning["print_warning()"]
        PrintError["print_error()"] 
        PrintSuccess["print_success()"]
        VerifyCustomPattern["verify_custom_pattern()"]
    end
    
    LoadNumRanks --> GetRankMapping
    GetRankPos --> GenerateMultiJob
    GetRankMapping --> RankMappingToJobRanks
    RankMappingToJobRanks --> GenerateMultiJob
    WriteRankSched --> GenerateMultiJob
    
    GenerateMultiJob --> PrintSuccess
    VerifyCustomPattern --> GetRankMapping
```

Sources: [goal_gen/merge_goals.py:164-279](), [goal_gen/merge_goals.py:13-33]()

### Rank Schedule Processing

The system processes individual rank schedules by:

1. **Locating rank boundaries** in source GOAL files using `get_rank_pos_in_goal_files()`
2. **Remapping communication targets** in send/recv operations using `write_rank_sched_to_output()`
3. **Preserving dependency structure** while updating rank references

The rank remapping process handles both send and recv operations by updating the target rank numbers according to the global mapping:

```
Original: rank 0 { send 1000 dep 0 to 2 tag 100 bytes 4096 }
Remapped: rank 0 { send 1000 dep 0 to 6 tag 100 bytes 4096 }
```

Sources: [goal_gen/merge_goals.py:223-247](), [goal_gen/merge_goals.py:164-179]()

## Usage Workflow

The typical workflow for merging GOAL files involves configuration setup, execution, and validation:

### Command Line Interface

The `merge_goals.py` script provides the primary interface:

```bash
python merge_goals.py -c config.json -o merged_output.goal -v
```

**CLI Parameters:**
- `-c, --config`: Path to JSON configuration file
- `-o, --output`: Path for merged GOAL output file  
- `-v, --verbose`: Enable detailed logging

### Workflow Steps

**GOAL File Merging Workflow**
```mermaid
graph TD
    CreateConfig["Create merge_goals_config.json"]
    ValidateInputs["Validate input GOAL files exist"]
    ExecuteMerge["Execute merge_goals.py"]
    VerifyOutput["Verify merged GOAL file structure"]
    RunSimulation["Use merged file with simulators"]
    
    CreateConfig --> ValidateInputs
    ValidateInputs --> ExecuteMerge
    ExecuteMerge --> VerifyOutput
    VerifyOutput --> RunSimulation
    
    subgraph "Configuration Options"
        ModeSelect["Select multi-job or multi-tenant"]
        PatternSelect["Choose mapping pattern"]
        FileList["List input GOAL files"]
    end
    
    CreateConfig --> ModeSelect
    CreateConfig --> PatternSelect  
    CreateConfig --> FileList
```

### Validation and Error Handling

The system includes comprehensive validation for:

- **File existence** checking for all input GOAL files
- **Rank count verification** ensuring pattern matches actual ranks
- **Pattern validation** for custom mappings
- **Mode compatibility** checking pattern support per mode

Sources: [goal_gen/merge_goals.py:281-309](), [goal_gen/merge_goals.py:111-136](), [goal_gen/README.md:4-16]()

---

# Page: Simulation Backends

# Simulation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [sim/LogGOPSim/LogGOPSim.cpp](sim/LogGOPSim/LogGOPSim.cpp)
- [sim/LogGOPSim/LogGOPSim.hpp](sim/LogGOPSim/LogGOPSim.hpp)
- [sim/LogGOPSim/Parser.hpp](sim/LogGOPSim/Parser.hpp)
- [sim/LogGOPSim/simulator.ggo](sim/LogGOPSim/simulator.ggo)
- [sim/README.md](sim/README.md)

</details>



## Purpose and Scope

This document covers the simulation backends in ATLAHS that consume GOAL files to perform network simulation. The simulation backends are responsible for executing the network communication patterns extracted from applications and predicting their performance on different network configurations.

For information about GOAL file generation, see [GOAL Generation](#5). For validation of simulation results against real measurements, see [Validation and Analysis](#7).

## Overview of Simulation Backends

ATLAHS provides three distinct simulation backends, each optimized for different use cases and accuracy requirements:

```mermaid
graph TB
    subgraph "Input Formats"
        GOALBIN["GOAL Binary Files<br/>(.bin format)"]
        GOALTEXT["GOAL Text Files<br/>(.goal format)"]
        CHAKRA["Chakra Files<br/>(AstraSim format)"]
    end

    subgraph "LogGOPSim Backend"
        LGS_CORE["LogGOPSim Core<br/>(LogGOPSim.cpp)"]
        LGS_PARSER["Parser<br/>(Parser.hpp)"]
        LGS_CONVERTER["txt2bin<br/>(Converter utility)"]
    end

    subgraph "HTSim Backend"
        HTS_CORE["HTSim Core<br/>(Packet simulation)"]
        HTS_UEC["UEC Protocol"]
        HTS_NDP["NDP Protocol"]
        HTS_TOPO["Network Topologies<br/>(FatTree, LeafSpine)"]
    end

    subgraph "AstraSim Backend"
        ASTRA_CORE["AstraSim Core<br/>(AI training simulation)"]
        ASTRA_SYS["System Config<br/>(astrasim_sys.json)"]
        ASTRA_NET["Network Config<br/>(astrasim_network.yml)"]
    end

    GOALTEXT --> LGS_CONVERTER
    LGS_CONVERTER --> GOALBIN
    GOALBIN --> LGS_PARSER
    LGS_PARSER --> LGS_CORE

    GOALBIN --> HTS_CORE
    HTS_UEC --> HTS_CORE
    HTS_NDP --> HTS_CORE
    HTS_TOPO --> HTS_CORE

    CHAKRA --> ASTRA_CORE
    ASTRA_SYS --> ASTRA_CORE
    ASTRA_NET --> ASTRA_CORE
```

**Backend Comparison**

| Backend | Simulation Level | Accuracy | Speed | Primary Use Case |
|---------|-----------------|----------|-------|------------------|
| LogGOPSim | Flow-level | Medium | Fast | Large-scale HPC/AI workloads |
| HTSim | Packet-level | High | Slow | Detailed network analysis |
| AstraSim | System-level | High (AI) | Medium | AI training optimization |

Sources: [sim/README.md:1-7](), [.gitmodules:40-42]()

## LogGOPSim: Flow-Level Network Simulation

LogGOPSim is an event-driven flow-level network simulator based on the LogGOPS performance model. It provides fast simulation of large-scale workloads by modeling network communication at the message level rather than individual packets.

### Core Architecture

```mermaid
graph TB
    subgraph "LogGOPSim Event-Driven Engine"
        AQ["Active Queue<br/>(priority_queue)"]
        RQ["Receive Queues<br/>(ruq_t per host)"]
        UQ["Unexpected Queues<br/>(ruq_t per host)"]
        NEXTO["nexto<br/>(CPU resources)"]
        NEXTGR["nextgr<br/>(NIC receive)"]
        NEXTGS["nextgs<br/>(NIC send)"]
    end

    subgraph "Event Types"
        OP_SEND["OP_SEND<br/>(Send operations)"]
        OP_RECV["OP_RECV<br/>(Receive operations)"]
        OP_LOCOP["OP_LOCOP<br/>(Local operations)"]
        OP_MSG["OP_MSG<br/>(Network messages)"]
    end

    subgraph "LogGOPS Parameters"
        L_PARAM["L (Latency)"]
        O_PARAM["o (Overhead)"]
        G_PARAM["g (Gap per message)"]
        BIG_G["G (Gap per byte)"]
        S_PARAM["S (Eager threshold)"]
    end

    AQ --> OP_SEND
    AQ --> OP_RECV
    AQ --> OP_LOCOP
    AQ --> OP_MSG

    OP_SEND --> RQ
    OP_RECV --> UQ
    OP_MSG --> RQ

    L_PARAM --> OP_MSG
    O_PARAM --> OP_SEND
    G_PARAM --> NEXTGR
    BIG_G --> NEXTGS
    S_PARAM --> OP_SEND
```

### Key Data Structures

The simulation engine uses several critical data structures defined in [sim/LogGOPSim/LogGOPSim.hpp:13-34]():

- `graph_node_properties`: Core event structure containing timing, size, target, and resource information
- `ruqelem_t`: Queue elements for message matching between sends and receives
- Resource tracking vectors: `nexto`, `nextgr`, `nextgs` for CPU and NIC availability

### Simulation Process

The main simulation loop in [sim/LogGOPSim/LogGOPSim.cpp:296-804]() implements:

1. **Event Processing**: Dequeue events from active queue in timestamp order
2. **Resource Checking**: Verify CPU/NIC availability for operations
3. **Message Matching**: Match sends with receives using queue-based matching
4. **Dependency Resolution**: Update executable operations as dependencies complete
5. **Event Generation**: Create new events (e.g., convert sends to network messages)

### Parser Integration

The `Parser` class in [sim/LogGOPSim/Parser.hpp:730-823]() handles GOAL file loading:

- **Memory Mapping**: Uses `mmap` for efficient large file handling
- **Binary Format**: Supports serialized binary GOAL files for performance
- **Dependency Tracking**: Maintains execution dependencies between operations

### Configuration Parameters

LogGOPSim supports extensive configuration through [sim/LogGOPSim/simulator.ggo:7-12]():

```bash
# Core LogGOPS parameters
--LogGOPS_L 2500    # Latency (nanoseconds)
--LogGOPS_o 1500    # Overhead per message
--LogGOPS_g 1000    # Gap per message 
--LogGOPS_G 6       # Gap per byte
--LogGOPS_S 65535   # Eager/rendezvous threshold
```

Sources: [sim/LogGOPSim/LogGOPSim.cpp:1-824](), [sim/LogGOPSim/Parser.hpp:1-824](), [sim/LogGOPSim/LogGOPSim.hpp:1-71](), [sim/LogGOPSim/simulator.ggo:1-24]()

## HTSim Backend: Packet-Level Network Simulation

HTSim provides detailed packet-level network simulation for more accurate modeling of network behavior, including congestion control, packet scheduling, and topology-specific effects.

### HTSim Capabilities

```mermaid
graph LR
    subgraph "HTSim Core Engine"
        PKT_SIM["Packet Simulation<br/>(Event-driven)"]
        FLOW_CTRL["Flow Control"]
        QUEUE_MGMT["Queue Management"]
    end

    subgraph "Protocol Support"
        UEC_PROTO["UEC Protocol<br/>(Ultra Ethernet Consortium)"]
        NDP_PROTO["NDP Protocol<br/>(New Datacenter Protocol)"]
        TCP_PROTO["TCP Variants"]
    end

    subgraph "Network Topologies"
        FATTREE["Fat-Tree<br/>(Multi-level tree)"]
        LEAFSPINE["Leaf-Spine<br/>(Two-tier architecture)"]
        CUSTOM_TOPO["Custom Topologies<br/>(DOT format)"]
    end

    subgraph "GOAL Integration"
        GOAL_PARSER["GOAL Parser<br/>(Binary format)"]
        SCHED_ENGINE["Schedule Engine"]
        RESULT_GEN["Result Generation"]
    end

    PKT_SIM --> UEC_PROTO
    PKT_SIM --> NDP_PROTO
    PKT_SIM --> TCP_PROTO

    FLOW_CTRL --> FATTREE
    FLOW_CTRL --> LEAFSPINE
    FLOW_CTRL --> CUSTOM_TOPO

    GOAL_PARSER --> SCHED_ENGINE
    SCHED_ENGINE --> PKT_SIM
    PKT_SIM --> RESULT_GEN
```

### Protocol Implementations

HTSim includes implementations of advanced datacenter protocols:

- **UEC (Ultra Ethernet Consortium)**: Modern datacenter protocol with advanced congestion control
- **NDP (New Datacenter Protocol)**: Research protocol optimized for short flows
- **Custom protocols**: Extensible framework for new protocol development

### Topology Support

HTSim supports various network topologies with detailed switch modeling:
- **Fat-Tree**: Hierarchical topology with multiple switching levels
- **Leaf-Spine**: Two-tier architecture common in modern datacenters  
- **Custom topologies**: DOT format support for arbitrary network graphs

Sources: [sim/README.md:4-6]()

## AstraSim Integration: AI Training Simulation

AstraSim specializes in simulating distributed AI training workloads with detailed modeling of computation and communication patterns specific to deep learning.

### AstraSim Architecture

```mermaid
graph TB
    subgraph "AstraSim Core"
        ASTRA_ENGINE["AstraSim Engine<br/>(Analytical + simulation)"]
        COLLECTIVE_LIB["Collective Library<br/>(AllReduce, AllGather, etc.)"]
        TOPO_MODEL["Topology Model<br/>(Network hierarchy)"]
    end

    subgraph "Input Formats"
        CHAKRA_FORMAT["Chakra Files<br/>(Execution traces)"]
        SYS_CONFIG["System Config<br/>(astrasim_sys.json)"]
        NET_CONFIG["Network Config<br/>(astrasim_network.yml)"]
    end

    subgraph "AI Workload Modeling"
        LAYER_SCHED["Layer Scheduling"]
        MEMORY_MODEL["Memory Hierarchy"]
        COMPUTE_MODEL["Compute Units"]
    end

    CHAKRA_FORMAT --> ASTRA_ENGINE
    SYS_CONFIG --> TOPO_MODEL
    NET_CONFIG --> COLLECTIVE_LIB

    ASTRA_ENGINE --> LAYER_SCHED
    COLLECTIVE_LIB --> MEMORY_MODEL
    TOPO_MODEL --> COMPUTE_MODEL
```

### AI-Specific Features

AstraSim provides specialized modeling for AI training:

- **Collective Operations**: Optimized simulation of AllReduce, AllGather, and other AI communication patterns
- **Memory Hierarchy**: Models GPU memory, host memory, and inter-node communication
- **Training Pipeline**: Simulates forward/backward pass scheduling and overlapping
- **Scale Modeling**: Supports simulation of thousands of GPUs with realistic performance

### Integration with ATLAHS

AstraSim integrates with ATLAHS through:
- **Chakra Format**: Input format for AI execution traces
- **GOAL Conversion**: Capability to consume GOAL files for AI workloads
- **Validation Framework**: Comparison with real AI training measurements

Sources: [.gitmodules:40-42]()

## Backend Selection Guide

### When to Use LogGOPSim

**Ideal for:**
- Large-scale HPC applications (1000+ processes)
- Initial performance estimates and scaling studies
- Parameter sweeps and design space exploration
- Workloads where network is not the bottleneck

**Limitations:**
- No detailed congestion modeling
- Limited protocol-specific behavior
- May miss packet-level effects

### When to Use HTSim

**Ideal for:**
- Detailed network analysis and protocol evaluation
- Congestion-sensitive workloads
- Custom protocol development
- Accuracy-critical simulations

**Limitations:**
- Slower simulation speed
- Higher memory requirements
- Complex configuration

### When to Use AstraSim

**Ideal for:**
- AI training workload optimization
- Collective communication analysis
- GPU cluster design
- Deep learning framework evaluation

**Limitations:**
- Specialized for AI workloads only
- Requires Chakra format traces
- Limited general-purpose applicability

### Performance vs Accuracy Trade-offs

```mermaid
graph LR
    subgraph "Simulation Speed"
        FAST["Fast<br/>(LogGOPSim)"]
        MEDIUM["Medium<br/>(AstraSim)"]
        SLOW["Slow<br/>(HTSim)"]
    end

    subgraph "Accuracy Level"
        LOW["Flow-level<br/>(LogGOPSim)"]
        AI_HIGH["AI-specific<br/>(AstraSim)"]
        PKT_HIGH["Packet-level<br/>(HTSim)"]
    end

    subgraph "Use Cases"
        EXPLORATION["Design Space<br/>Exploration"]
        AI_OPT["AI Training<br/>Optimization"]
        NET_ANALYSIS["Network<br/>Analysis"]
    end

    FAST --> EXPLORATION
    MEDIUM --> AI_OPT
    SLOW --> NET_ANALYSIS

    LOW --> EXPLORATION
    AI_HIGH --> AI_OPT
    PKT_HIGH --> NET_ANALYSIS
```

Sources: [sim/README.md:1-7]()

---

# Page: LogGOPSim

# LogGOPSim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/LogGOPSim/LogGOPSim.cpp](sim/LogGOPSim/LogGOPSim.cpp)
- [sim/LogGOPSim/LogGOPSim.hpp](sim/LogGOPSim/LogGOPSim.hpp)
- [sim/LogGOPSim/Parser.hpp](sim/LogGOPSim/Parser.hpp)
- [sim/LogGOPSim/simulator.ggo](sim/LogGOPSim/simulator.ggo)
- [sim/htsim-backend/.gitignore](sim/htsim-backend/.gitignore)
- [sim/htsim-backend/sim/.gitignore](sim/htsim-backend/sim/.gitignore)
- [sim/htsim-backend/sim/datacenter/logsim-interface.cpp](sim/htsim-backend/sim/datacenter/logsim-interface.cpp)
- [sim/htsim-backend/sim/datacenter/main_uec.cpp](sim/htsim-backend/sim/datacenter/main_uec.cpp)

</details>



LogGOPSim is a flow-level network simulator that implements the LogGOP performance model for evaluating communication patterns in distributed applications. It serves as one of the three simulation backends in the ATLAHS toolchain, providing fast simulation of network communication without packet-level detail.

For packet-level simulation with detailed protocol modeling, see [HTSim Backend](#6.2). For AI training-specific simulation, see [Datacenter Simulation Integration](#6.3).

## Purpose and Scope

LogGOPSim simulates network communication using the LogGOP analytical model, which characterizes network performance through six parameters: L (latency), o (overhead), g (gap), G (bandwidth), O (overhead per byte), and S (eager/rendezvous threshold). The simulator processes GOAL files containing application dependency graphs and produces timing predictions for message-passing workloads.

LogGOPSim can operate in two modes:
1. **Standalone mode**: Direct simulation using only LogGOP parameters
2. **Integrated mode**: Hybrid simulation where compute operations use LogGOP while network operations are handled by HTSim for detailed packet-level modeling

## LogGOP Performance Model

The LogGOP model extends the classical LogGP model with additional parameters to capture modern network behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| **L** | Network latency (fixed per message) | 2500 ns |
| **o** | CPU overhead per message | 1500 ns |
| **g** | Gap between successive messages | 1000 ns |
| **G** | Gap per byte (inverse bandwidth) | 6 ns/byte |
| **O** | CPU overhead per byte | 0 ns/byte |
| **S** | Eager/rendezvous protocol threshold | 65535 bytes |

**Sources:** [sim/LogGOPSim/simulator.ggo:8-12]()

## System Architecture

### Core Event Processing Flow

```mermaid
graph TD
    Parser["Parser"] --> AQ["Active Queue (aq)"]
    AQ --> EventSwitch["Event Type Switch"]
    
    EventSwitch --> LocOp["OP_LOCOP<br/>Local Operations"]
    EventSwitch --> Send["OP_SEND<br/>Send Operations"] 
    EventSwitch --> Recv["OP_RECV<br/>Receive Operations"]
    EventSwitch --> Msg["OP_MSG<br/>Message Arrivals"]
    
    LocOp --> UpdateCPU["Update nexto[host][proc]"]
    Send --> UpdateNet["Update nextgs[host][nic]"]
    Send --> CreateMsg["Create OP_MSG"]
    
    Recv --> CheckUQ["Check uq (Unexpected Queue)"]
    Msg --> CheckRQ["Check rq (Receive Queue)"]
    
    CheckUQ --> Match1["match() function"]
    CheckRQ --> Match2["match() function"]
    
    Match1 --> MarkDone1["MarkNodeAsDone()"]
    Match2 --> MarkDone2["MarkNodeAsDone()"]
    
    MarkDone1 --> NewEvents["GetExecutableNodes()"]
    MarkDone2 --> NewEvents
    UpdateCPU --> NewEvents
    
    NewEvents --> AQ
    CreateMsg --> AQ
```

The event processing loop in `LogGOPSim.cpp` operates on a priority queue where events are ordered by simulation time. Each event represents a communication or computation operation with dependencies.

**Sources:** [sim/LogGOPSim/LogGOPSim.cpp:296-804]()

### Key Data Structures

```mermaid
graph LR
    subgraph "Core Simulation State"
        AQ["priority_queue<br/>graph_node_properties"]
        RQ["rq[host] - Receive Queues<br/>hash_map<pair<tag,src>, queue>"]
        UQ["uq[host] - Unexpected Queues<br/>hash_map<pair<tag,src>, queue>"]
    end
    
    subgraph "Resource Tracking"
        NextO["nexto[host][cpu]<br/>CPU availability times"]
        NextGS["nextgs[host][nic]<br/>Send NIC availability"]
        NextGR["nextgr[host][nic]<br/>Recv NIC availability"]
    end
    
    subgraph "Input Processing"
        Parser["Parser class"]
        SerializedGraph["SerializedGraph"]
        GOAL["GOAL Binary Files"]
    end
    
    GOAL --> Parser
    Parser --> SerializedGraph
    SerializedGraph --> AQ
    
    AQ --> RQ
    AQ --> UQ
    NextO --> AQ
    NextGS --> AQ
    NextGR --> AQ
```

The `graph_node_properties` structure represents individual operations with timing, dependency, and resource information. The simulation maintains separate queues for message matching and tracks resource availability across CPUs and NICs.

**Sources:** [sim/LogGOPSim/LogGOPSim.hpp:13-34](), [sim/LogGOPSim/LogGOPSim.cpp:58-137]()

## Message Matching Implementation

LogGOPSim implements MPI-style message matching using receive queues (RQ) and unexpected queues (UQ):

```mermaid
graph TD
    MsgArrival["OP_MSG arrives"] --> CheckRQ["Check rq[host] for<br/>matching receive"]
    CheckRQ --> RQFound["Found in RQ?"]
    
    RQFound -->|Yes| ProcessMatch["Process matched pair<br/>Update CPU/NIC times"]
    RQFound -->|No| AddUQ["Add to uq[host]<br/>unexpected queue"]
    
    RecvPost["OP_RECV posted"] --> CheckUQ["Check uq[host] for<br/>matching message"]
    CheckUQ --> UQFound["Found in UQ?"]
    
    UQFound -->|Yes| ProcessMatch
    UQFound -->|No| AddRQ["Add to rq[host]<br/>receive queue"]
    
    ProcessMatch --> UpdateResources["Update nexto, nextgr<br/>resource timers"]
    ProcessMatch --> MarkComplete["MarkNodeAsDone()<br/>for both endpoints"]
```

The `match()` function handles both list-based and hash-based matching depending on compilation flags. Hash-based matching provides O(1) lookup performance for large message queues.

**Sources:** [sim/LogGOPSim/LogGOPSim.cpp:122-137](), [sim/LogGOPSim/LogGOPSim.cpp:419-746]()

## Integration with HTSim

LogGOPSim can be integrated with HTSim through the `LogSimInterface` class for hybrid simulation:

```mermaid
graph TD
    subgraph "LogGOPSim Components"
        LGS_AQ["LogGOPSim Active Queue"]
        LGS_Parser["Parser (GOAL files)"]
        LGS_Match["Message Matching"]
    end
    
    subgraph "Interface Layer"
        LSI["LogSimInterface"]
        ComputeEvent["ComputeEvent handler"]
        SendEvent["SendEvent handler"]
    end
    
    subgraph "HTSim Components"
        HTSim_Net["HTSim Network Layer"]
        HTSim_API["HTSim API"]
        EventList["HTSim EventList"]
    end
    
    LGS_Parser --> LGS_AQ
    LGS_AQ --> LSI
    
    LSI --> ComputeEvent
    LSI --> SendEvent
    
    ComputeEvent --> HTSim_API
    SendEvent --> HTSim_Net
    
    HTSim_Net --> EventList
    HTSim_API --> EventList
    
    EventList --> LSI
```

In hybrid mode, LogGOPSim handles compute operations (`OP_LOCOP`) while delegating network operations (`OP_SEND`) to HTSim for detailed packet-level simulation. The interface synchronizes simulation time between both simulators.

**Sources:** [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:45-253](), [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:341-504]()

## Input Format: GOAL Files

LogGOPSim reads application dependency graphs from GOAL (Graph of Operations And Links) files. The Parser handles both text (`.goal`) and binary (`.bin`) formats:

```mermaid
graph LR
    subgraph "GOAL File Structure"
        Header["Header:<br/>num_ranks, num_nodes<br/>max_cpu, max_nic"]
        Nodes["Node Data:<br/>Type, Size, Dependencies<br/>Proc, NIC assignments"]
        Deps["Dependency Lists:<br/>Offset arrays in appendix"]
    end
    
    subgraph "Parser Processing"
        Deserialize["DeserializedNode creation"]
        ExecNodes["GetExecutableNodes()"]
        MarkStarted["MarkNodeAsStarted()"]
        MarkDone["MarkNodeAsDone()"]
    end
    
    Header --> Deserialize
    Nodes --> Deserialize
    Deps --> Deserialize
    
    Deserialize --> ExecNodes
    ExecNodes --> MarkStarted
    MarkStarted --> MarkDone
    MarkDone --> ExecNodes
```

The binary format uses memory mapping for efficient processing of large dependency graphs. Each node contains operation type (`OPTYPE_SEND`, `OPTYPE_RECV`, `OPTYPE_CALC`), size, peer information, and dependency lists.

**Sources:** [sim/LogGOPSim/Parser.hpp:30-58](), [sim/LogGOPSim/Parser.hpp:427-524]()

## Configuration and Command Line Options

LogGOPSim accepts configuration through command-line parameters defined in `simulator.ggo`:

| Option | Purpose | Type |
|--------|---------|------|
| `--filename` | GOAL file prefix | string |
| `--LogGOPS_L` | Latency parameter | int |
| `--LogGOPS_o` | CPU overhead | int |
| `--LogGOPS_g` | Message gap | int |
| `--LogGOPS_G` | Bandwidth gap | double |
| `--LogGOPS_S` | Eager threshold | int |
| `--verbose` | Debug output | flag |
| `--progress` | Progress reporting | flag |

The simulator also supports noise injection, network congestion modeling, and detailed queue statistics for performance analysis.

**Sources:** [sim/LogGOPSim/simulator.ggo:5-24](), [sim/LogGOPSim/LogGOPSim.cpp:164-182]()

## Performance and Scalability

LogGOPSim is optimized for large-scale simulations through several mechanisms:

- **Memory mapping**: Large GOAL files are mapped with `MAP_SHARED` to handle datasets larger than main memory
- **Hash-based matching**: O(1) message queue lookups using `hash_map` instead of linear search
- **Event ordering**: Strict timestamp ordering ensures deterministic simulation results
- **Resource tracking**: Separate timers for CPU and NIC resources enable accurate contention modeling

The simulator reports performance metrics including events processed per second and maximum queue sizes during simulation.

**Sources:** [sim/LogGOPSim/LogGOPSim.cpp:806-825](), [sim/LogGOPSim/LogGOPSim.cpp:143-161]()

---

# Page: HTSim Backend

# HTSim Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/htsim-backend/sim/compositequeue.cpp](sim/htsim-backend/sim/compositequeue.cpp)
- [sim/htsim-backend/sim/datacenter/logsim-interface.h](sim/htsim-backend/sim/datacenter/logsim-interface.h)
- [sim/htsim-backend/sim/datacenter/main_ndp.cpp](sim/htsim-backend/sim/datacenter/main_ndp.cpp)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo)
- [sim/htsim-backend/sim/ndp.cpp](sim/htsim-backend/sim/ndp.cpp)
- [sim/htsim-backend/sim/network.h](sim/htsim-backend/sim/network.h)
- [sim/htsim-backend/sim/uec.cpp](sim/htsim-backend/sim/uec.cpp)
- [sim/htsim-backend/sim/uec.h](sim/htsim-backend/sim/uec.h)
- [sim/htsim-backend/sim/uecpacket.h](sim/htsim-backend/sim/uecpacket.h)

</details>



HTSim Backend provides packet-level network simulation capabilities within the ATLAHS framework. It implements detailed packet transmission, queueing, and congestion control mechanisms to accurately model network behavior at the packet granularity level.

For flow-level simulation, see [LogGOPSim](#6.1). For AI training-specific simulation, see [AstraSim](#6.3). For overall simulation backend comparison, see [Simulation Backends](#6).

## Overview

HTSim Backend is a discrete-event packet-level network simulator that models individual packet transmission through datacenter network topologies. It supports multiple transport protocols, implements sophisticated queue management with ECN marking, and provides detailed congestion control mechanisms.

**HTSim Backend Architecture**
```mermaid
graph TB
    subgraph "Protocol Layer"
        UecSrc["UecSrc<br/>Transport Source"]
        UecSink["UecSink<br/>Transport Sink"]
        NdpSrc["NdpSrc<br/>NDP Protocol Source"]
        NdpSink["NdpSink<br/>NDP Protocol Sink"]
    end
    
    subgraph "Packet Management"
        UecPacket["UecPacket<br/>Data Packets"]
        UecAck["UecAck<br/>Acknowledgments"]
        UecNack["UecNack<br/>Negative Acks"]
        PacketDB["PacketDB<br/>Packet Pool"]
    end
    
    subgraph "Queue System"
        CompositeQueue["CompositeQueue<br/>Priority Scheduling"]
        HostQueue["HostQueue<br/>Host-side Queuing"]
        ECNMarking["ECN Marking<br/>Congestion Signaling"]
    end
    
    subgraph "Network Infrastructure"
        FatTreeTopology["FatTreeTopology<br/>Network Structure"]
        Route["Route<br/>Path Management"]
        EventList["EventList<br/>Discrete Events"]
    end
    
    subgraph "Integration"
        AtlahsHtsimApi["AtlahsHtsimApi<br/>ATLAHS Interface"]
        LogSimInterface["LogSimInterface<br/>LGS Integration"]
    end
    
    UecSrc --> UecPacket
    UecSrc --> CompositeQueue
    UecPacket --> PacketDB
    CompositeQueue --> ECNMarking
    FatTreeTopology --> Route
    AtlahsHtsimApi --> UecSrc
    LogSimInterface --> EventList
```

Sources: [sim/htsim-backend/sim/uec.h:41-500](), [sim/htsim-backend/sim/uecpacket.h:13-210](), [sim/htsim-backend/sim/compositequeue.cpp:8-293](), [sim/htsim-backend/sim/datacenter/logsim-interface.h:50-135]()

## Protocol Support

HTSim Backend implements multiple transport protocols, with UEC (Unspecified Enhanced Congestion) as the primary protocol and NDP (New Datacenter Protocol) for comparison studies.

### UEC Protocol Implementation

The `UecSrc` class implements the UEC transport protocol with multiple congestion control algorithms:

| Algorithm Type | Description | Congestion Response |
|---------------|-------------|-------------------|
| `standard_trimming` | Default UEC with packet trimming | RTT-based window adjustment |
| `mprdma` | RDMA-style congestion control | Halve window on congestion |
| `min_cc` | Minimal congestion control | Fixed single MSS window |
| `no_cc` | No congestion control | Fixed BDP window |
| `swift_like` | Swift-inspired algorithm | RTT-based additive/multiplicative |

**UEC Protocol Flow**
```mermaid
graph LR
    subgraph "Sender Side"
        StartFlow["startflow()"]
        SendPackets["send_packets()"]
        WindowAdjust["adjust_window()"]
        ChooseRoute["choose_route()"]
    end
    
    subgraph "Network"
        CompositeQ["CompositeQueue"]
        ECNMark["ECN Marking"]
        PacketForward["Packet Forwarding"]
    end
    
    subgraph "Receiver Side"
        ReceivePacket["receivePacket()"]
        SendAck["send_ack()"]
        SendNack["send_nack()"]
    end
    
    subgraph "Feedback Processing"
        ProcessAck["processAck()"]
        ProcessNack["processNack()"]
        MarkReceived["mark_received()"]
    end
    
    StartFlow --> SendPackets
    SendPackets --> ChooseRoute
    ChooseRoute --> CompositeQ
    CompositeQ --> ECNMark
    ECNMark --> PacketForward
    PacketForward --> ReceivePacket
    ReceivePacket --> SendAck
    ReceivePacket --> SendNack
    SendAck --> ProcessAck
    SendNack --> ProcessNack
    ProcessAck --> WindowAdjust
    ProcessNack --> WindowAdjust
    WindowAdjust --> SendPackets
```

Sources: [sim/htsim-backend/sim/uec.cpp:147-905](), [sim/htsim-backend/sim/uec.h:41-499]()

### Route Strategy Support

HTSim implements multiple routing strategies through the `RouteStrategy` enumeration:

- `SINGLE_PATH` - Single static path
- `SCATTER_PERMUTE` - Cycle through path permutations  
- `SCATTER_RANDOM` - Random path selection
- `ECMP_FIB` - Equal-cost multi-path with FIB
- `ECMP_FIB_ECN` - ECMP with ECN-based path selection
- `REACTIVE_ECN` - React to ECN by switching paths
- `PULL_BASED` - Avoid bad paths based on feedback

Sources: [sim/htsim-backend/sim/network.h:55-69](), [sim/htsim-backend/sim/uec.cpp:314-408]()

## Packet-Level Simulation Engine

HTSim uses discrete-event simulation to model packet transmission with nanosecond precision. The `EventList` class manages simulation events, while packet objects are recycled through `PacketDB` for efficiency.

**Packet Processing Pipeline**
```mermaid
graph TD
    subgraph "Packet Creation"
        NewPkt["UecPacket::newpkt()"]
        SetRoute["set_route()"]
        SetPathID["set_pathid()"]
    end
    
    subgraph "Queue Processing"
        Enqueue["receivePacket()"]
        QueueDecision{"Queue Type?"}
        HighPrio["High Priority Queue"]
        LowPrio["Low Priority Queue"]
        ServiceTime["drainTime()"]
    end
    
    subgraph "Forwarding"
        ECNCheck["decide_ECN()"]
        ECNMark["Set ECN_CE Flag"]
        SendOn["sendOn()"]
        NextHop["Next Hop"]
    end
    
    subgraph "Reception"
        Arrive["Packet Arrival"]
        ProcessType{"Packet Type?"}
        DataPkt["Process Data"]
        AckPkt["Process ACK"]
        NackPkt["Process NACK"]
    end
    
    NewPkt --> SetRoute
    SetRoute --> SetPathID
    SetPathID --> Enqueue
    Enqueue --> QueueDecision
    QueueDecision -->|Header| HighPrio
    QueueDecision -->|Data| LowPrio
    HighPrio --> ServiceTime
    LowPrio --> ServiceTime
    ServiceTime --> ECNCheck
    ECNCheck -->|Congested| ECNMark
    ECNCheck -->|Normal| SendOn
    ECNMark --> SendOn
    SendOn --> NextHop
    NextHop --> Arrive
    Arrive --> ProcessType
    ProcessType -->|UEC| DataPkt
    ProcessType -->|UECACK| AckPkt
    ProcessType -->|UECNACK| NackPkt
```

Sources: [sim/htsim-backend/sim/uecpacket.h:20-43](), [sim/htsim-backend/sim/compositequeue.cpp:142-287](), [sim/htsim-backend/sim/network.h:83-226]()

## Queue Management System

HTSim implements a sophisticated queue management system with the `CompositeQueue` class providing priority scheduling and ECN marking.

### CompositeQueue Architecture

The `CompositeQueue` maintains separate high and low priority queues with configurable service ratios:

- **High Priority Queue**: Headers, ACKs, NACKs, control packets
- **Low Priority Queue**: Data packets with ECN marking
- **Service Ratio**: Configurable via `_ratio_high` and `_ratio_low`

**Queue Management Flow**
```mermaid
graph TB
    subgraph "Packet Arrival"
        PktArrive["receivePacket()"]
        HeaderCheck{"header_only()?"}
        QueueFull{"Queue Full?"}
    end
    
    subgraph "Queue Assignment"
        HighQueue["High Priority<br/>_enqueued_high"]
        LowQueue["Low Priority<br/>_enqueued_low"]
        TrimPacket["strip_payload()"]
        DropPacket["Drop/Bounce"]
    end
    
    subgraph "Service Scheduling"
        BeginService["beginService()"]
        ServiceRatio{"Service Ratio<br/>_crt vs _ratio_high"}
        ServeHigh["Serve High Priority"]
        ServeLow["Serve Low Priority"]
    end
    
    subgraph "ECN Processing"
        ECNDecision["decide_ECN()"]
        ECNThresh{"Queue > Threshold?"}
        SetECN["Set ECN_CE Flag"]
        ForwardPkt["Forward Packet"]
    end
    
    PktArrive --> HeaderCheck
    HeaderCheck -->|Yes| HighQueue
    HeaderCheck -->|No| QueueFull
    QueueFull -->|No| LowQueue
    QueueFull -->|Yes| TrimPacket
    TrimPacket --> HighQueue
    TrimPacket --> DropPacket
    
    BeginService --> ServiceRatio
    ServiceRatio -->|< _ratio_high| ServeHigh
    ServiceRatio -->|>= _ratio_high| ServeLow
    
    ServeLow --> ECNDecision
    ECNDecision --> ECNThresh
    ECNThresh -->|Yes| SetECN
    ECNThresh -->|No| ForwardPkt
    SetECN --> ForwardPkt
```

Sources: [sim/htsim-backend/sim/compositequeue.cpp:36-287]()

### ECN Marking Algorithm

ECN marking uses RED-like probabilistic marking between minimum and maximum thresholds:

```
_ecn_maxthresh = _maxsize * 0.8  // 80% of queue size
_ecn_minthresh = _maxsize * 0.2  // 20% of queue size
```

Marking probability increases linearly between thresholds, with 100% marking above `_ecn_maxthresh`.

Sources: [sim/htsim-backend/sim/compositequeue.cpp:67-83]()

## Network Topology Support

HTSim supports various datacenter topologies through the topology framework. The system includes predefined topologies for common datacenter architectures.

### Leaf-Spine Topology Configuration

HTSim includes leaf-spine topology configurations with different oversubscription ratios:

| Configuration | Nodes | Tiers | Downlink Speed | Oversubscription |
|--------------|-------|-------|----------------|------------------|
| `leaf_spine_64_1os` | 64 | 2 | 200 Gbps | 1:1 |
| `leaf_spine_64_4os` | 64 | 2 | 200 Gbps | 4:1 |

**Topology Structure**
```mermaid
graph TB
    subgraph "Tier 1 - Spine Switches"
        Spine1["Spine Switch 1<br/>Radix_Down: 8"]
        Spine2["Spine Switch 2<br/>Radix_Down: 8"]
    end
    
    subgraph "Tier 0 - Leaf Switches"
        Leaf1["Leaf Switch 1<br/>Radix_Down: 8<br/>Radix_Up: 2/8"]
        Leaf2["Leaf Switch 2<br/>Radix_Down: 8<br/>Radix_Up: 2/8"]
        Leaf3["Leaf Switch N<br/>Radix_Down: 8<br/>Radix_Up: 2/8"]
    end
    
    subgraph "Servers"
        Server1["Server 0-7"]
        Server2["Server 8-15"]
        Server3["Server N"]
    end
    
    Spine1 -.-> Leaf1
    Spine1 -.-> Leaf2
    Spine2 -.-> Leaf1
    Spine2 -.-> Leaf2
    Leaf1 --> Server1
    Leaf2 --> Server2
    Leaf3 --> Server3
```

Sources: [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo:1-18](), [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo:1-18]()

## Integration with ATLAHS

HTSim Backend integrates with ATLAHS through the `AtlahsHtsimApi` class, which provides the interface for GOAL file processing and event management.

### GOAL File Processing

HTSim processes GOAL files containing network communication patterns generated from application traces. The `LogSimInterface` class coordinates between LogGOPSim schedules and HTSim packet-level simulation.

**ATLAHS Integration Architecture**
```mermaid
graph LR
    subgraph "ATLAHS Framework"
        GOALFiles["GOAL Files<br/>*.goal, *.bin"]
        EventScheduler["Event Scheduler"]
        ValidationEngine["Validation Engine"]
    end
    
    subgraph "HTSim Interface"
        AtlahsAPI["AtlahsHtsimApi"]
        LogSimIface["LogSimInterface"]
        ComputeEvent["ComputeEvent"]
        FlowInfo["FlowInfo Collection"]
    end
    
    subgraph "HTSim Core"
        UecProtocol["UEC Protocol"]
        PacketSim["Packet Simulation"]
        QueueMgmt["Queue Management"]
        EventList["EventList"]
    end
    
    GOALFiles --> AtlahsAPI
    AtlahsAPI --> LogSimIface
    LogSimIface --> ComputeEvent
    ComputeEvent --> UecProtocol
    UecProtocol --> PacketSim
    PacketSim --> QueueMgmt
    QueueMgmt --> EventList
    EventList --> FlowInfo
    FlowInfo --> ValidationEngine
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:50-135](), [sim/htsim-backend/sim/datacenter/main_ndp.cpp:558-588]()

### Performance Metrics Collection

HTSim collects detailed performance metrics including:
- Flow completion times
- Packet-level statistics (sent, acked, nacked)
- Queue occupancy and ECN marking rates
- Congestion window evolution
- RTT measurements

The `FlowInfo` structure captures per-flow statistics for validation against measured performance.

Sources: [sim/htsim-backend/sim/uec.cpp:492-496](), [sim/htsim-backend/sim/ndp.cpp:696-700]()

---

# Page: UEC Protocol Implementation

# UEC Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/htsim-backend/sim/compositequeue.cpp](sim/htsim-backend/sim/compositequeue.cpp)
- [sim/htsim-backend/sim/datacenter/logsim-interface.h](sim/htsim-backend/sim/datacenter/logsim-interface.h)
- [sim/htsim-backend/sim/datacenter/main_ndp.cpp](sim/htsim-backend/sim/datacenter/main_ndp.cpp)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo)
- [sim/htsim-backend/sim/ndp.cpp](sim/htsim-backend/sim/ndp.cpp)
- [sim/htsim-backend/sim/network.h](sim/htsim-backend/sim/network.h)
- [sim/htsim-backend/sim/uec.cpp](sim/htsim-backend/sim/uec.cpp)
- [sim/htsim-backend/sim/uec.h](sim/htsim-backend/sim/uec.h)
- [sim/htsim-backend/sim/uecpacket.h](sim/htsim-backend/sim/uecpacket.h)

</details>



This document covers the UEC (Unspecified Enhanced Congestion) protocol implementation within the HTSim packet-level simulator. UEC is a reliable transport protocol designed for datacenter networks, featuring congestion control mechanisms optimized for high-bandwidth, low-latency communication.

For information about other transport protocols in HTSim, see [NDP and Other Protocols](#6.2.2). For broader simulation backend architecture, see [HTSim Backend](#6.2).

## Architecture Overview

The UEC protocol implementation consists of three primary components working together to provide reliable data transport with advanced congestion control:

**UEC Protocol Architecture**
```mermaid
graph TB
    subgraph "UEC Source (UecSrc)"
        SRC_CWND["Congestion Window<br/>_cwnd"]
        SRC_SENT["Sent Packets<br/>_sent_packets"]
        SRC_RTX["Retransmission<br/>_rtx_pending"]
        SRC_CC["Congestion Control<br/>adjust_window()"]
    end
    
    subgraph "UEC Sink (UecSink)"
        SINK_ACK["ACK Generation<br/>send_ack()"]
        SINK_NACK["NACK Generation<br/>send_nack()"]
        SINK_CUMACK["Cumulative ACK<br/>_cumulative_ack"]
    end
    
    subgraph "Packet Types"
        UEC_PKT["UecPacket<br/>Data packets"]
        UEC_ACK["UecAck<br/>Acknowledgments"]
        UEC_NACK["UecNack<br/>Negative ACKs"]
    end
    
    subgraph "Queue Management"
        COMP_QUEUE["CompositeQueue<br/>ECN marking"]
        TRIM["Packet Trimming<br/>strip_payload()"]
    end
    
    SRC_CWND --> UEC_PKT
    UEC_PKT --> COMP_QUEUE
    COMP_QUEUE --> SINK_ACK
    COMP_QUEUE --> SINK_NACK
    SINK_ACK --> UEC_ACK
    SINK_NACK --> UEC_NACK
    UEC_ACK --> SRC_CC
    UEC_NACK --> SRC_RTX
    TRIM --> UEC_NACK
```

Sources: [sim/htsim-backend/sim/uec.h:41-499](), [sim/htsim-backend/sim/uec.cpp:62-143](), [sim/htsim-backend/sim/uecpacket.h:13-210]()

## Core Classes and Components

### UecSrc Class

The `UecSrc` class implements the sender-side logic, inheriting from both `PacketSink` and `EventSource` to handle incoming packets and generate transmission events.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Congestion Window | Controls transmission rate | `adjust_window()`, `check_limits_cwnd()` |
| Sent Packets Tracking | Maintains packet state | `mark_received()`, `get_sent_packet_idx()` |
| Retransmission | Handles packet loss | `retransmit_packet()`, `resend_packet()` |
| Route Selection | Path diversity | `choose_route()`, `next_route()` |

**UEC Source State Management**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Sending : startflow()
    Sending --> Waiting : send_packets()
    Waiting --> Processing : receivePacket()
    Processing --> Sending : processAck()
    Processing --> Retransmitting : processNack()
    Retransmitting --> Sending : resend_packet()
    Sending --> [*] : Flow Complete
```

Sources: [sim/htsim-backend/sim/uec.h:41-499](), [sim/htsim-backend/sim/uec.cpp:147-149](), [sim/htsim-backend/sim/uec.cpp:688-738]()

### UecSink Class

The `UecSink` class handles packet reception and generates appropriate feedback packets.

| Function | Implementation | Line Reference |
|----------|----------------|----------------|
| Packet Reception | `receivePacket()` | [sim/htsim-backend/sim/uec.cpp:953-1038]() |
| ACK Generation | `send_ack()` | [sim/htsim-backend/sim/uec.cpp:1040-1077]() |
| NACK Generation | `send_nack()` | [sim/htsim-backend/sim/uec.cpp:914-935]() |
| Duplicate Detection | `already_received()` | [sim/htsim-backend/sim/uec.cpp:937-951]() |

Sources: [sim/htsim-backend/sim/uec.h:501-551](), [sim/htsim-backend/sim/uec.cpp:910-1144]()

## Packet Flow and Processing

**UEC Packet Flow Diagram**
```mermaid
sequenceDiagram
    participant S as "UecSrc"
    participant Q as "CompositeQueue"
    participant R as "UecSink"
    
    Note over S: "Flow Start"
    S->>S: startflow()
    S->>S: send_packets()
    
    loop "For each packet in cwnd"
        S->>Q: UecPacket::newpkt()
        Note over Q: "Queue processing"
        alt "Queue not full"
            Q->>R: Forward packet
        else "Queue full"
            Q->>Q: strip_payload()
            Q->>R: Send header only
        end
    end
    
    alt "Packet received successfully"
        R->>S: UecAck
        S->>S: processAck()
        S->>S: adjust_window()
    else "Packet trimmed"
        R->>S: UecNack
        S->>S: processNack()
        S->>S: resend_packet()
    end
```

Sources: [sim/htsim-backend/sim/uec.cpp:688-738](), [sim/htsim-backend/sim/uec.cpp:422-522](), [sim/htsim-backend/sim/compositequeue.cpp:142-287]()

## Congestion Control Mechanisms

UEC supports multiple congestion control algorithms configured via the `algorithm_type` static parameter:

### Algorithm Types

| Algorithm | Behavior | Implementation |
|-----------|----------|----------------|
| `"standard_trimming"` | Default UEC behavior | Custom congestion control |
| `"mprdma"` | RDMA-style | Halve window on congestion |
| `"min_cc"` | Minimal control | Fixed 1 MSS window |
| `"no_cc"` | No congestion control | Fixed BDP window |
| `"swift_like"` | Swift-inspired | RTT-based control |

**Congestion Control Implementation**
```mermaid
graph TD
    RECV_ACK["receivePacket()<br/>ACK received"]
    CHECK_ECN["Check ECN marking<br/>pkt.flags() & ECN_ECHO"]
    MEASURE_RTT["Calculate RTT<br/>now_time - ts"]
    
    ADJUST["adjust_window()<br/>ts, ecn, rtt"]
    
    ALG_CHECK["algorithm_type"]
    MPRDMA["MPRDMA:<br/>halve on ECN"]
    SWIFT["Swift-like:<br/>RTT comparison"]
    STANDARD["Standard:<br/>check_limits_cwnd()"]
    
    SEND_MORE["send_packets()"]
    
    RECV_ACK --> CHECK_ECN
    CHECK_ECN --> MEASURE_RTT
    MEASURE_RTT --> ADJUST
    ADJUST --> ALG_CHECK
    ALG_CHECK --> MPRDMA
    ALG_CHECK --> SWIFT
    ALG_CHECK --> STANDARD
    MPRDMA --> SEND_MORE
    SWIFT --> SEND_MORE
    STANDARD --> SEND_MORE
```

Sources: [sim/htsim-backend/sim/uec.cpp:584-622](), [sim/htsim-backend/sim/uec.cpp:276-312](), [sim/htsim-backend/sim/uec.cpp:264-273]()

### Key Parameters

The UEC implementation includes numerous static configuration parameters:

| Parameter Category | Key Variables | Purpose |
|-------------------|---------------|---------|
| Window Control | `starting_cwnd`, `target_rtt_percentage_over_base` | Initial and target window sizing |
| Timing | `precision_ts`, `reaction_delay` | Timestamp precision and reaction timing |
| ECN Handling | `exp_avg_ecn_value`, `use_exp_avg_ecn` | ECN averaging and processing |
| Path Selection | `_route_strategy`, `simple_numb_paths` | Routing strategy configuration |

Sources: [sim/htsim-backend/sim/uec.h:266-340](), [sim/htsim-backend/sim/uec.cpp:16-58]()

## Route Strategy Support

UEC integrates with HTSim's routing infrastructure to support multiple path selection strategies:

**Route Strategy Implementation**
```mermaid
graph LR
    subgraph "Route Strategies"
        SINGLE["SINGLE_PATH"]
        ECMP["ECMP_FIB"]
        SCATTER["SCATTER_PERMUTE"]
        REACTIVE["REACTIVE_ECN"]
    end
    
    subgraph "Path Selection"
        CHOOSE["choose_route()"]
        NEXT["next_route()"]
        SET_PATHS["set_paths()"]
    end
    
    subgraph "Packet Routing"
        PKT_PATH["p->set_pathid()"]
        PATH_IDS["_path_ids[]"]
    end
    
    SINGLE --> CHOOSE
    ECMP --> CHOOSE
    SCATTER --> CHOOSE
    REACTIVE --> NEXT
    
    CHOOSE --> PKT_PATH
    NEXT --> PKT_PATH
    SET_PATHS --> PATH_IDS
    PATH_IDS --> PKT_PATH
```

Sources: [sim/htsim-backend/sim/uec.cpp:314-408](), [sim/htsim-backend/sim/uec.cpp:410-420](), [sim/htsim-backend/sim/uec.cpp:740-832]()

## Integration with Composite Queues

UEC packets are processed through `CompositeQueue` instances that provide ECN marking and packet trimming capabilities:

| Queue Feature | Implementation | UEC Impact |
|---------------|----------------|------------|
| ECN Marking | `decide_ECN()` in CompositeQueue | Triggers congestion response |
| Packet Trimming | `strip_payload()` when queue full | Causes NACK generation |
| Priority Queuing | High/low priority separation | ACKs get high priority |

Sources: [sim/htsim-backend/sim/compositequeue.cpp:67-83](), [sim/htsim-backend/sim/compositequeue.cpp:172-214](), [sim/htsim-backend/sim/uecpacket.h:84-90]()

## Configuration and Usage

UEC flows are typically configured through the ATLAHS interface with parameters controlling congestion control behavior, routing strategy, and performance characteristics. The protocol integrates with the broader HTSim simulation framework to provide realistic datacenter transport simulation.

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:26-33](), [sim/htsim-backend/sim/datacenter/main_ndp.cpp:558-588]()

---

# Page: NDP and Other Protocols

# NDP and Other Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/htsim-backend/sim/datacenter/htsim_eqds](sim/htsim-backend/sim/datacenter/htsim_eqds)
- [sim/htsim-backend/sim/datacenter/htsim_ndp](sim/htsim-backend/sim/datacenter/htsim_ndp)
- [sim/htsim-backend/sim/datacenter/htsim_uec](sim/htsim-backend/sim/datacenter/htsim_uec)
- [sim/htsim-backend/sim/datacenter/logsim-interface.h](sim/htsim-backend/sim/datacenter/logsim-interface.h)
- [sim/htsim-backend/sim/datacenter/main_ndp.cpp](sim/htsim-backend/sim/datacenter/main_ndp.cpp)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo)
- [sim/htsim-backend/sim/ndp.cpp](sim/htsim-backend/sim/ndp.cpp)
- [sim/htsim-backend/sim/tests/htsim_bidir_ndp](sim/htsim-backend/sim/tests/htsim_bidir_ndp)
- [sim/htsim-backend/sim/tests/htsim_bidir_swift](sim/htsim-backend/sim/tests/htsim_bidir_swift)
- [sim/htsim-backend/sim/tests/htsim_dumbell_hpcc](sim/htsim-backend/sim/tests/htsim_dumbell_hpcc)
- [sim/htsim-backend/sim/tests/htsim_dumbell_ndp](sim/htsim-backend/sim/tests/htsim_dumbell_ndp)
- [sim/htsim-backend/sim/tests/htsim_dumbell_ndptunnel](sim/htsim-backend/sim/tests/htsim_dumbell_ndptunnel)
- [sim/htsim-backend/sim/tests/htsim_dumbell_roce](sim/htsim-backend/sim/tests/htsim_dumbell_roce)
- [sim/htsim-backend/sim/tests/htsim_dumbell_strack](sim/htsim-backend/sim/tests/htsim_dumbell_strack)
- [sim/htsim-backend/sim/uec.h](sim/htsim-backend/sim/uec.h)

</details>



This document covers the implementation of NDP (New Datacenter Protocol) and other transport protocols supported by the HTSim packet-level simulator backend. For information about the UEC protocol specifically, see [UEC Protocol Implementation](#6.2.1). For broader HTSim backend documentation, see [HTSim Backend](#6.2).

## Protocol Ecosystem Overview

HTSim supports multiple transport protocols through a unified simulation framework. The protocols are managed through the `LogSimInterface` class which coordinates between different protocol implementations and the simulation engine.

```mermaid
graph TB
    LogSimInterface["LogSimInterface<br/>Protocol Coordinator"]
    
    subgraph "Supported Protocols"
        NDP["NDP_PROTOCOL<br/>New Datacenter Protocol"]
        UEC["UEC_PROTOCOL<br/>Ultra-low Latency"]
        SWIFT["SWIFT_PROTOCOL<br/>Swift Transport"]
        EQDS["EQDS_PROTOCOL<br/>Earliest Queue Departure First"]
        SENDER["SENDER_PROTOCOL<br/>Generic Sender"]
        UEC_DROP["UEC_DROP_PROTOCOL<br/>UEC with Dropping"]
    end
    
    subgraph "Implementation Classes"
        NdpSrc["NdpSrc<br/>NDP Source"]
        NdpSink["NdpSink<br/>NDP Sink"]
        UecSrc["UecSrc<br/>UEC Source"]
        UecSink["UecSink<br/>UEC Sink"]
    end
    
    LogSimInterface --> NDP
    LogSimInterface --> UEC
    LogSimInterface --> SWIFT
    LogSimInterface --> EQDS
    LogSimInterface --> SENDER
    LogSimInterface --> UEC_DROP
    
    NDP --> NdpSrc
    NDP --> NdpSink
    UEC --> UecSrc
    UEC --> UecSink
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:26-33]()

## NDP Protocol Implementation

NDP (New Datacenter Protocol) is a pull-based transport protocol designed for datacenter environments. The implementation consists of source and sink components that work together to provide reliable, efficient data transfer with congestion control.

### Core NDP Classes

```mermaid
graph TB
    subgraph "NDP Core Components"
        NdpSrc["NdpSrc<br/>PacketSink, EventSource, TriggerTarget"]
        NdpSink["NdpSink<br/>PacketSink, DataReceiver"]
        NdpRtxTimerScanner["NdpRtxTimerScanner<br/>Retransmission Timer"]
    end
    
    subgraph "Packet Types"
        NdpPacket["NdpPacket<br/>Data Packet"]
        NdpAck["NdpAck<br/>Acknowledgment"]
        NdpNack["NdpNack<br/>Negative Ack"]
        NdpPull["NdpPull<br/>Pull Request"]
        NdpRTS["NdpRTS<br/>Request to Send"]
    end
    
    subgraph "Support Components"
        NdpLogger["NdpLogger<br/>Event Logging"]
        TrafficLogger["TrafficLogger<br/>Traffic Analysis"]
        Route["Route<br/>Path Management"]
    end
    
    NdpSrc --> NdpPacket
    NdpSrc --> NdpRTS
    NdpSink --> NdpAck
    NdpSink --> NdpNack
    NdpSink --> NdpPull
    
    NdpSrc --> NdpLogger
    NdpSrc --> TrafficLogger
    NdpSrc --> Route
    NdpSink --> Route
```

Sources: [sim/htsim-backend/sim/ndp.cpp:57-112](), [sim/htsim-backend/sim/ndp.cpp:501-551]()

### NDP Flow Control Mechanism

NDP uses a pull-based flow control system where the receiver explicitly requests data from the sender. This helps prevent buffer overflow and provides better congestion control.

```mermaid
sequenceDiagram
    participant Sender as "NdpSrc"
    participant Network as "Network Path"
    participant Receiver as "NdpSink"
    
    Note over Sender,Receiver: Initial Window Setup
    Sender->>Network: NdpPacket (initial window)
    Network->>Receiver: NdpPacket
    
    Note over Sender,Receiver: Pull-based Flow Control
    Receiver->>Network: NdpPull (request more data)
    Network->>Sender: NdpPull
    Sender->>Network: NdpPacket (respond to pull)
    Network->>Receiver: NdpPacket
    
    Note over Sender,Receiver: Acknowledgment
    Receiver->>Network: NdpAck (with pull bit)
    Network->>Sender: NdpAck
    
    Note over Sender,Receiver: Congestion Handling
    Network-->>Sender: NdpPacket (return-to-sender)
    Note over Sender: Queue for retransmission
```

Sources: [sim/htsim-backend/sim/ndp.cpp:586-711](), [sim/htsim-backend/sim/ndp.cpp:745-784]()

### Route Selection Strategies

NDP supports multiple routing strategies for path selection and load balancing:

```mermaid
graph LR
    subgraph "Route Strategies"
        SINGLE["SINGLE_PATH<br/>Fixed single path"]
        SCATTER_RANDOM["SCATTER_RANDOM<br/>Random path selection"]
        SCATTER_PERMUTE["SCATTER_PERMUTE<br/>Permuted path cycling"]
        SCATTER_ECMP["SCATTER_ECMP<br/>ECMP load balancing"]
        PULL_BASED["PULL_BASED<br/>Adaptive path selection"]
        ECMP_FIB["ECMP_FIB<br/>Switch-based ECMP"]
        REACTIVE_ECN["REACTIVE_ECN<br/>ECN-reactive routing"]
    end
    
    subgraph "Path Management"
        choose_route["choose_route()<br/>Path selection logic"]
        permute_paths["permute_paths()<br/>Path randomization"]
        count_feedback["count_feedback()<br/>Path quality tracking"]
    end
    
    SINGLE --> choose_route
    SCATTER_RANDOM --> choose_route
    SCATTER_PERMUTE --> choose_route
    SCATTER_ECMP --> choose_route
    PULL_BASED --> choose_route
    ECMP_FIB --> choose_route
    REACTIVE_ECN --> choose_route
    
    choose_route --> permute_paths
    choose_route --> count_feedback
```

Sources: [sim/htsim-backend/sim/ndp.cpp:786-843](), [sim/htsim-backend/sim/ndp.cpp:367-422]()

## Other Supported Protocols

### SWIFT Protocol
SWIFT is a low-latency transport protocol optimized for short flows in datacenter environments. It uses different congestion control mechanisms compared to NDP.

### EQDS Protocol  
EQDS (Earliest Queue Departure First) implements a scheduling-based approach to packet transmission, prioritizing packets based on their expected departure times from network queues.

### Protocol Selection and Configuration

The protocol selection is handled through the `LogSimInterface` class:

```mermaid
graph TB
    subgraph "Protocol Configuration"
        LogSimInterface["LogSimInterface"]
        set_protocol["set_protocol(ProtocolName)"]
        get_protocol["get_protocol()"]
    end
    
    subgraph "Protocol-Specific Settings"
        NDP_Config["NDP Configuration<br/>• Pull window size<br/>• Path entropy<br/>• RTX timeouts"]
        UEC_Config["UEC Configuration<br/>• Congestion window<br/>• ECN thresholds<br/>• Fast recovery"]
        SWIFT_Config["SWIFT Configuration<br/>• Priority queues<br/>• Deadline scheduling"]
    end
    
    LogSimInterface --> set_protocol
    LogSimInterface --> get_protocol
    
    set_protocol --> NDP_Config
    set_protocol --> UEC_Config
    set_protocol --> SWIFT_Config
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:67-68]()

## Integration with HTSim

### Main NDP Simulation Setup

The NDP protocol integrates with HTSim through the main simulation loop defined in `main_ndp.cpp`:

```mermaid
graph TB
    subgraph "Simulation Setup"
        main["main(argc, argv)"]
        parse_args["Argument Parsing<br/>• Topology parameters<br/>• Protocol settings<br/>• Route strategies"]
        create_topology["FatTreeTopology Creation"]
        setup_connections["Connection Matrix Setup"]
    end
    
    subgraph "Protocol Instantiation"
        create_sources["NdpSrc Creation"]
        create_sinks["NdpSink Creation"]
        setup_routes["Route Configuration"]
        register_scanner["NdpRtxTimerScanner Registration"]
    end
    
    subgraph "Simulation Execution"
        event_loop["Event Loop<br/>eventlist.doNextEvent()"]
        flow_completion["Flow Completion Tracking"]
        statistics["Statistics Collection"]
    end
    
    main --> parse_args
    parse_args --> create_topology
    create_topology --> setup_connections
    setup_connections --> create_sources
    create_sources --> create_sinks
    create_sinks --> setup_routes
    setup_routes --> register_scanner
    register_scanner --> event_loop
    event_loop --> flow_completion
    flow_completion --> statistics
```

Sources: [sim/htsim-backend/sim/datacenter/main_ndp.cpp:76-817]()

### GOAL File Integration

When using GOAL files for workload specification, NDP integrates through the ATLAHS API:

```mermaid
graph LR
    subgraph "GOAL Integration"
        goal_file["GOAL File Input"]
        AtlahsHtsimApi["AtlahsHtsimApi"]
        LogSimInterface_goal["LogSimInterface"]
        protocol_setup["Protocol Setup<br/>NDP_PROTOCOL"]
    end
    
    subgraph "Simulation Execution"
        start_lgs["start_lgs()"]
        event_processing["Event Processing"]
        flow_completion_api["Flow Completion<br/>via ATLAHS API"]
    end
    
    goal_file --> AtlahsHtsimApi
    AtlahsHtsimApi --> LogSimInterface_goal
    LogSimInterface_goal --> protocol_setup
    protocol_setup --> start_lgs
    start_lgs --> event_processing
    event_processing --> flow_completion_api
```

Sources: [sim/htsim-backend/sim/datacenter/main_ndp.cpp:558-590]()

## Configuration Examples

### Basic NDP Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `cwnd` | 50 packets | Initial congestion window |
| `_min_rto` | 50ms | Minimum retransmission timeout |
| `_path_entropy_size` | Variable | Number of paths for load balancing |
| `route_strategy` | NOT_SET | Routing strategy selection |

### Route Strategy Configuration

```cpp
// Example route strategy settings from main_ndp.cpp
NdpSrc::setRouteStrategy(route_strategy);
NdpSink::setRouteStrategy(route_strategy);
NdpSrc::setPathEntropySize(path_entropy_size);
```

Sources: [sim/htsim-backend/sim/datacenter/main_ndp.cpp:454-457]()

The protocol implementations provide a flexible foundation for experimenting with different transport protocols in datacenter environments, with NDP serving as the primary pull-based protocol and other protocols offering alternative approaches to congestion control and flow management.

---

# Page: Datacenter Simulation Integration

# Datacenter Simulation Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/htsim-backend/.gitignore](sim/htsim-backend/.gitignore)
- [sim/htsim-backend/sim/.gitignore](sim/htsim-backend/sim/.gitignore)
- [sim/htsim-backend/sim/datacenter/logsim-interface.cpp](sim/htsim-backend/sim/datacenter/logsim-interface.cpp)
- [sim/htsim-backend/sim/datacenter/main_uec.cpp](sim/htsim-backend/sim/datacenter/main_uec.cpp)

</details>



This document describes how ATLAHS integrates LogGOPSim with HTSim for datacenter-scale network simulation. The integration enables flow-level LogGOPSim schedules to drive detailed packet-level HTSim simulations while maintaining synchronization between compute and network events.

For information about the individual simulation backends, see [LogGOPSim](#6.1) and [HTSim Backend](#6.2). For protocol-specific details, see [UEC Protocol Implementation](#6.2.1) and [NDP and Other Protocols](#6.2.2).

## LogSimInterface Architecture

The `LogSimInterface` class serves as the primary bridge between LogGOPSim's event-driven scheduling and HTSim's packet-level simulation. This integration allows GOAL files generated from application traces to drive detailed network simulations while maintaining proper event ordering and resource contention modeling.

```mermaid
graph TB
    subgraph "LogGOPSim Domain"
        GOAL["GOAL Schedule Files<br/>.goal format"]
        PARSER["Parser<br/>schedules.size()"]
        AQ["Active Queue<br/>priority_queue&lt;graph_node_properties&gt;"]
        EVENTS["Event Types<br/>OP_SEND, OP_RECV, OP_LOCOP"]
    end

    subgraph "HTSim Domain" 
        EVENTLIST["EventList<br/>doNextEvent()"]
        TOPOLOGY["FatTreeTopology<br/>switches, queues, routes"]
        PROTOCOLS["Protocol Stack<br/>UEC, NDP, EQDS"]
        PACKETS["Packet Simulation<br/>detailed congestion control"]
    end

    subgraph "LogSimInterface Bridge"
        INTERFACE["LogSimInterface<br/>event coordination"]
        COMPUTE["ComputeEvent<br/>compute_over()"]
        SEND["SendEvent<br/>send_event()"]
        MATCH["Message Matching<br/>match() function"]
    end

    GOAL --> PARSER
    PARSER --> AQ
    AQ --> INTERFACE
    INTERFACE --> EVENTLIST
    INTERFACE --> TOPOLOGY
    INTERFACE --> COMPUTE
    INTERFACE --> SEND
    SEND --> PROTOCOLS
    PROTOCOLS --> PACKETS
    PACKETS --> MATCH
    MATCH --> AQ
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:1-1000](), [sim/htsim-backend/sim/datacenter/main_uec.cpp:892-942]()

## Event Processing Pipeline

The integration processes different types of LogGOPSim events and translates them into appropriate HTSim actions. The system maintains separate queues for message matching and tracks resource availability across CPUs and NICs.

### Event Type Handling

```mermaid
graph LR
    subgraph "LogGOPSim Events"
        LOCOP["OP_LOCOP<br/>Local computation"]
        SEND["OP_SEND<br/>Message send"]
        RECV["OP_RECV<br/>Message receive"]
        MSG["OP_MSG<br/>Message arrival"]
    end

    subgraph "Resource Tracking"
        NEXTO["nexto[host][cpu]<br/>CPU availability"]
        NEXTGS["nextgs[host][nic]<br/>Send NIC availability"] 
        NEXTGR["nextgr[host][nic]<br/>Receive NIC availability"]
    end

    subgraph "HTSim Actions"
        COMPUTE["execute_compute()<br/>ComputeEvent"]
        NETSEND["send_event()<br/>Network transmission"]
        MATCH["Message Matching<br/>RQ/UQ queues"]
    end

    LOCOP --> NEXTO
    NEXTO --> COMPUTE
    SEND --> NEXTGS
    NEXTGS --> NETSEND
    RECV --> MATCH
    MSG --> NEXTGR
    NEXTGR --> MATCH
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:562-875](), [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:107-121]()

## Message Matching System

The integration implements MPI-style message matching with receive queues (RQ) and unexpected queues (UQ) to handle out-of-order message arrivals. This ensures correct semantics when LogGOPSim events arrive before their corresponding network messages.

```mermaid
graph TD
    subgraph "Message Matching Algorithm"
        RECV_EVENT["OP_RECV Event<br/>from LogGOPSim"]
        CHECK_UQ["Check Unexpected Queue<br/>match(elem, &uq[host])"]
        FOUND_UQ["Found in UQ<br/>Complete immediately"]
        ADD_RQ["Add to Receive Queue<br/>rq[host].push()"]
        
        MSG_EVENT["OP_MSG Event<br/>from HTSim"]
        CHECK_RQ["Check Receive Queue<br/>match(elem, &rq[host])"] 
        FOUND_RQ["Found in RQ<br/>Complete receive"]
        ADD_UQ["Add to Unexpected Queue<br/>uq[host].push()"]
    end

    RECV_EVENT --> CHECK_UQ
    CHECK_UQ -->|"match_attempts >= 0"| FOUND_UQ
    CHECK_UQ -->|"match_attempts < 0"| ADD_RQ
    
    MSG_EVENT --> CHECK_RQ
    CHECK_RQ -->|"match_attempts >= 0"| FOUND_RQ
    CHECK_RQ -->|"match_attempts < 0"| ADD_UQ
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:664-746](), [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:748-871](), [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:319-335]()

## Datacenter Topology Integration

The system integrates with HTSim's `FatTreeTopology` to provide realistic datacenter network modeling. The topology defines switch hierarchies, link capacities, and routing paths that HTSim uses for detailed packet simulation.

```mermaid
graph TB
    subgraph "Topology Configuration"
        TOPO_FILE["Topology File<br/>-topo parameter"]
        LOAD_TOPO["FatTreeTopology::load()<br/>or new FatTreeTopology()"]
        SWITCHES["switches_lp[]<br/>FatTreeSwitch instances"]
        QUEUES["queues_ns_nlp[][][]<br/>Queue hierarchy"]
    end

    subgraph "Network Parameters"
        LINKSPEED["linkspeed_bps<br/>from -linkspeed"]
        HOP_LATENCY["hop_latency<br/>from -hop_latency"] 
        SWITCH_LATENCY["switch_latency<br/>from -switch_latency"]
        QUEUE_SIZE["queuesize<br/>from BDP calculation"]
    end

    subgraph "Protocol Integration"
        ROUTE_STRATEGY["RouteStrategy<br/>ECMP_FIB, SINGLE_PATH"]
        UEC_SRC["UecSrc instances<br/>per flow"]
        HOST_PORTS["addHostPort()<br/>src/sink registration"]
    end

    TOPO_FILE --> LOAD_TOPO
    LOAD_TOPO --> SWITCHES
    SWITCHES --> QUEUES
    LINKSPEED --> LOAD_TOPO
    HOP_LATENCY --> LOAD_TOPO
    SWITCH_LATENCY --> LOAD_TOPO
    QUEUE_SIZE --> LOAD_TOPO
    QUEUES --> UEC_SRC
    ROUTE_STRATEGY --> UEC_SRC
    UEC_SRC --> HOST_PORTS
```

Sources: [sim/htsim-backend/sim/datacenter/main_uec.cpp:752-763](), [sim/htsim-backend/sim/datacenter/main_uec.cpp:895-903](), [sim/htsim-backend/sim/datacenter/main_uec.cpp:874-876]()

## Simulation Orchestration

The main simulation loop coordinates between LogGOPSim event processing and HTSim packet simulation. The system alternates between processing LogGOPSim events and advancing HTSim time, maintaining synchronization through careful event scheduling.

### Main Loop Components

| Component | Function | Purpose |
|-----------|----------|---------|
| `start_lgs()` | [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:341-987]() | Main LogGOPSim integration loop |
| `htsim_simulate_until()` | [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:210-253]() | Advance HTSim to specific time |
| `aq.empty()` | Priority queue check | Determine if LogGOPSim events remain |
| `sends_active` | Counter | Track outstanding network sends |
| `compute_started` | Counter | Track active compute operations |

### Simulation Control Flow

```mermaid
graph TD
    START["start_lgs(filename, lgs)"]
    PARSE["Parser(filename)<br/>Load GOAL schedule"]
    INIT_AQ["Initialize Active Queue<br/>push initial free operations"]
    
    MAIN_LOOP["Main Loop<br/>while(!aq.empty() || sends_active > 0)"]
    POP_EVENT["Pop next event from aq<br/>elem = aq.top()"]
    PROCESS_EVENT["Process by type<br/>OP_SEND/RECV/LOCOP/MSG"]
    
    CHECK_HOSTS["Check updated hosts<br/>GetExecutableNodes()"]
    ADD_FREE["Add new free operations<br/>to active queue"]
    
    HTSIM_ADVANCE["htsim_simulate_until()<br/>Advance HTSim simulation"]
    CHECK_DONE["Check completion<br/>aq.empty() && sends_active == 0"]
    
    START --> PARSE
    PARSE --> INIT_AQ
    INIT_AQ --> MAIN_LOOP
    MAIN_LOOP --> POP_EVENT
    POP_EVENT --> PROCESS_EVENT
    PROCESS_EVENT --> CHECK_HOSTS
    CHECK_HOSTS --> ADD_FREE
    ADD_FREE --> HTSIM_ADVANCE
    HTSIM_ADVANCE --> CHECK_DONE
    CHECK_DONE -->|Continue| MAIN_LOOP
    CHECK_DONE -->|Done| START
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:504-987](), [sim/htsim-backend/sim/datacenter/logsim-interface.cpp:891-947]()

## AtlahsHtsimApi Integration

The `AtlahsHtsimApi` class provides the high-level interface for GOAL file processing and simulation setup. It coordinates between the LogSimInterface and the underlying HTSim infrastructure.

### API Setup and Configuration

```mermaid
graph LR
    subgraph "API Initialization"
        API["AtlahsHtsimApi<br/>new instance"]
        SET_TOPO["setTopology(top)<br/>FatTreeTopology"]
        SET_EVENTS["setEventList(&eventlist)<br/>HTSim EventList"]
        SET_COMPUTE["setComputeEvent()<br/>ComputeEvent handler"]
    end

    subgraph "LGS Integration" 
        LGS_IF["LogSimInterface<br/>new instance"]
        SET_API["lgs->htsim_api = api"]
        SET_PROTOCOL["set_protocol(SENDER_PROTOCOL)"]
        CALC_PARAMS["Calculate LGS parameters<br/>G, BDP, RTT"]
    end

    subgraph "Simulation Execution"
        SETUP["api->Setup()<br/>Initialize simulation"]
        START_LGS["start_lgs(goal_filename, *lgs)<br/>Begin simulation"]
        COLLECT["Collect flow statistics<br/>if enabled"]
    end

    API --> SET_TOPO
    SET_TOPO --> SET_EVENTS  
    SET_EVENTS --> SET_COMPUTE
    SET_COMPUTE --> LGS_IF
    LGS_IF --> SET_API
    SET_API --> SET_PROTOCOL
    SET_PROTOCOL --> CALC_PARAMS
    CALC_PARAMS --> SETUP
    SETUP --> START_LGS
    START_LGS --> COLLECT
```

Sources: [sim/htsim-backend/sim/datacenter/main_uec.cpp:905-937](), [sim/htsim-backend/sim/datacenter/main_uec.cpp:920-933]()

---

# Page: Validation and Analysis

# Validation and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/plot.py](scripts/plot.py)
- [scripts/run.py](scripts/run.py)
- [scripts/run_case_studies.py](scripts/run_case_studies.py)
- [scripts/run_simulator.py](scripts/run_simulator.py)
- [scripts/run_validation_exp.py](scripts/run_validation_exp.py)

</details>



This document covers the validation and analysis capabilities of ATLAHS, which provide systematic methods to evaluate simulator accuracy and demonstrate system capabilities through predefined case studies. The validation system compares predicted simulator runtimes against measured application performance, while the analysis components generate comprehensive visualizations and performance insights.

For detailed information about running specific validation experiments, see [Validation Experiments](#7.1). For information about predefined case studies and performance comparisons, see [Case Studies](#7.2).

## Overview

The ATLAHS validation and analysis system serves three primary functions:

1. **Simulator Validation**: Compares predicted runtimes from LogGOPSim, HTSim, and AstraSim against measured application performance to quantify simulator accuracy
2. **Case Study Evaluation**: Demonstrates system capabilities through predefined scenarios including storage protocol comparisons, job allocation strategies, and simulator trade-offs  
3. **Results Analysis**: Generates comprehensive visualizations and statistical analysis of validation results and case study outcomes

## Validation Workflow

The validation process follows a systematic workflow from trace collection to accuracy analysis:

```mermaid
graph TD
    subgraph "Data Sources"
        TRACED[["Traced Applications"]]
        STORAGE[["Storage Server\nstorage2.spcl.ethz.ch"]]
    end

    subgraph "Validation Orchestration"
        RUNVAL["run_validation_exp.py\nMain validation orchestrator"]
        RUNSIM["run_simulator.py\nIndividual simulator runner"]
    end

    subgraph "Runtime Extraction"
        AIRUNTIME["get_measured_runtime_ai.py\nExtract AI runtime from nsys"]
        HPCRUNTIME["get_real_runtime_for_hpc_traces()\nExtract HPC runtime from MPI traces"]
    end

    subgraph "Simulator Execution"
        LGS["LogGOPSim\nFlow-level simulation"]
        HTSIM["HTSim\nPacket-level simulation"] 
        ASTRASIM["AstraSim\nAI training simulation"]
    end

    subgraph "Results Collection"
        MEASURED["measured.csv\nReal application runtimes"]
        LGSCV["atlahs_lgs.csv\nLGS predicted runtimes"]
        HTSIMCSV["atlahs_htsim.csv\nHTSim predicted runtimes"]
        ASTRACSV["astra_sim.csv\nAstraSim predicted runtimes"]
    end

    subgraph "Analysis"
        PLOT["plot.py\nVisualization generator"]
        VALIDATION["Validation Analysis\nAccuracy metrics & error analysis"]
    end

    TRACED --> RUNVAL
    STORAGE --> RUNVAL
    RUNVAL --> RUNSIM
    RUNVAL --> AIRUNTIME
    RUNVAL --> HPCRUNTIME
    
    RUNSIM --> LGS
    RUNSIM --> HTSIM  
    RUNSIM --> ASTRASIM

    AIRUNTIME --> MEASURED
    HPCRUNTIME --> MEASURED
    LGS --> LGSCV
    HTSIM --> HTSIMCSV
    ASTRASIM --> ASTRACSV

    MEASURED --> PLOT
    LGSCV --> PLOT
    HTSIMCSV --> PLOT
    ASTRACSV --> PLOT
    PLOT --> VALIDATION
```

**Sources:** [scripts/run_validation_exp.py:1-379](), [scripts/run_simulator.py:1-391](), [scripts/plot.py:1-741]()

## Key Components

### Validation Experiment Runner

The `run_validation_exp.py` script serves as the main orchestrator for validation experiments:

```mermaid
graph TD
    subgraph "run_validation_exp.py Functions"
        GETWORKLOADS["get_workload_dirs()\nDiscover AI/HPC workload directories"]
        GETREAL["get_real_runtime_for_workload()\nExtract measured runtime"]
        WRITEREAL["write_real_runtime_to_file()\nSave measured.csv"]
        RUNSIMS["Execute simulators\nLGS, HTSim, AstraSim"]
    end

    subgraph "Runtime Extraction Methods"
        AIREAL["get_real_runtime_for_ai_traces()\nParse nsys SQLite databases"]
        HPCREAL["get_real_runtime_for_hpc_traces()\nParse MPI trace timestamps"]
    end

    subgraph "Configuration"
        LGSCONFIG["lgs_{app_type}_config.yaml\nLogGOPS parameters"]
        ASTRACONFIG["astrasim_network.yml\nAstraSim network config"]
    end

    GETWORKLOADS --> GETREAL
    GETREAL --> AIREAL
    GETREAL --> HPCREAL
    GETREAL --> WRITEREAL
    WRITEREAL --> RUNSIMS
    LGSCONFIG --> RUNSIMS
    ASTRACONFIG --> RUNSIMS
```

**Sources:** [scripts/run_validation_exp.py:56-87](), [scripts/run_validation_exp.py:114-151](), [scripts/run_validation_exp.py:154-189](), [scripts/run_validation_exp.py:224-365]()

### Simulator Runner

The `run_simulator.py` script handles individual simulator execution and trace processing:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `run_lgs_simulator()` | Execute LogGOPSim | Binary file + config | Predicted runtime (ns) |
| `run_astrasim_simulator()` | Execute AstraSim | Workload dir + config | Predicted runtime (cycles) |
| `convert_raw_traces_to_bin_for_ai()` | Convert AI traces | nsys reports | GOAL binary file |
| `convert_raw_traces_to_bin_for_hpc()` | Convert HPC traces | MPI traces | GOAL binary file |
| `get_pred_runtime_for_lgs_simulator()` | Parse LGS output | Simulator stdout | Max host time |

**Sources:** [scripts/run_simulator.py:121-152](), [scripts/run_simulator.py:155-199](), [scripts/run_simulator.py:285-306](), [scripts/run_simulator.py:250-282]()

## Case Studies System

The case studies demonstrate specific ATLAHS capabilities through predefined scenarios:

```mermaid
graph TD
    subgraph "Case Study Types"
        STORAGE["Storage Protocol Comparison\nUEC vs NDP performance"]
        JOBALLOC["Job Allocation Strategies\nPacked vs Random placement"]
        SIMCOMP["Simulator Comparison\nLGS vs HTSim trade-offs"]
    end

    subgraph "run_case_studies.py Functions"
        RUNSTORAGE["run_storage()\nExecute storage scenarios"]
        RUNJOB["run_job_alloc()\nExecute allocation scenarios"]
        RUNLGSHTSIM["run_lgs_vs_htsim()\nExecute simulator comparison"]
    end

    subgraph "Execution Parameters"
        TOPOLOGIES["Network Topologies\nleaf_spine_128_1os.topo\nleaf_spine_128_8os.topo"]
        PROTOCOLS["Protocol Executables\nhtsim_uec\nhtsim_ndp"]
        GOALFILES["Workload Files\nstorage.bin\nllama_packed.bin\nllama_random.bin"]
    end

    STORAGE --> RUNSTORAGE
    JOBALLOC --> RUNJOB
    SIMCOMP --> RUNLGSHTSIM

    RUNSTORAGE --> TOPOLOGIES
    RUNSTORAGE --> PROTOCOLS
    RUNSTORAGE --> GOALFILES
    RUNJOB --> TOPOLOGIES
    RUNJOB --> GOALFILES
    RUNLGSHTSIM --> TOPOLOGIES
    RUNLGSHTSIM --> GOALFILES
```

**Sources:** [scripts/run_case_studies.py:38-63](), [scripts/run_case_studies.py:64-83](), [scripts/run_case_studies.py:85-102]()

## Analysis and Visualization

The plotting system generates comprehensive visualizations for validation results and case studies:

### Validation Plots

The validation plotting functions compare predicted vs measured runtimes:

| Plot Type | Function | Purpose | Metrics Displayed |
|-----------|----------|---------|-------------------|
| AI Validation | `plot_ai_validation_exp()` | Compare AI simulators | Runtime per iteration, error percentages |
| HPC Validation | `plot_hpc_validation_exp()` | Compare HPC simulators | Total runtime, error percentages |
| Trace Size | `plot_ai_validation_exp()` | Compare trace formats | GOAL vs Chakra file sizes |

**Sources:** [scripts/plot.py:478-641](), [scripts/plot.py:351-474](), [scripts/plot.py:644-708]()

### Case Study Plots

The case study plotting functions demonstrate specific performance scenarios:

```mermaid
graph TD
    subgraph "Case Study Visualizations"
        VIOLIN["plot_four_violins()\nStorage protocol comparison\nViolin plots with statistics"]
        JOBPLOT["plot_job_allocation_case_study()\nAllocation strategy comparison\nGrouped bar charts"]
        LGSHTSIM["plot_lgs_vs_htsim()\nSimulator comparison\nRuntime & packet drops"]
    end

    subgraph "Statistical Analysis"
        MAXVALS["Maximum values\nPeak performance"]
        P99["99th percentile\nTail latency"]
        MEANS["Mean values\nAverage performance"]
        PCTDIFF["Percentage differences\nRelative performance"]
    end

    subgraph "Output Formats"
        PDF["PDF files\nHigh-resolution plots"]
        ANNOTATIONS["Text annotations\nPerformance metrics"]
    end

    VIOLIN --> MAXVALS
    VIOLIN --> P99
    VIOLIN --> MEANS
    JOBPLOT --> PCTDIFF
    LGSHTSIM --> PCTDIFF

    MAXVALS --> PDF
    P99 --> PDF
    MEANS --> PDF
    PCTDIFF --> ANNOTATIONS
```

**Sources:** [scripts/plot.py:87-165](), [scripts/plot.py:191-256](), [scripts/plot.py:258-330]()

## Data Flow and File Organization

The validation system organizes results in a structured directory hierarchy:

```
/workspace/data/
├── validation/
│   ├── ai/
│   │   ├── measured.csv          # Real AI application runtimes
│   │   ├── atlahs_lgs.csv       # LGS predicted runtimes
│   │   ├── atlahs_htsim.csv     # HTSim predicted runtimes
│   │   ├── astra_sim.csv        # AstraSim predicted runtimes
│   │   └── trace_sizes.csv      # GOAL vs Chakra size comparison
│   └── hpc/
│       ├── measured.csv          # Real HPC application runtimes
│       ├── atlahs_lgs.csv       # LGS predicted runtimes
│       └── atlahs_htsim.csv     # HTSim predicted runtimes
├── case_studies/
│   ├── case_study_storage/       # Storage protocol results
│   ├── case_study_job_alloc/     # Job allocation results
│   └── case_study_lgs_vs_htsim/  # Simulator comparison results
└── plots/
    ├── validation_ai_runtime.pdf
    ├── validation_hpc_runtime.pdf
    └── case_studies/
        ├── case_study_1.pdf      # Storage protocols
        ├── case_study_2.pdf      # LGS vs HTSim
        └── case_study_3.pdf      # Job allocation
```

**Sources:** [scripts/run_validation_exp.py:12-13](), [scripts/run_case_studies.py:10-16](), [scripts/plot.py:161-164]()

## Configuration and Parameters

The validation system uses several configuration files to control simulator behavior:

| Configuration | Purpose | Key Parameters |
|---------------|---------|----------------|
| `lgs_ai_config.yaml` | LogGOPSim for AI workloads | L=5000, o=250, g=5, G=0.04 |
| `lgs_hpc_config.yaml` | LogGOPSim for HPC workloads | L=5000, o=250, g=5, G=0.04 |
| `astrasim_network.yml` | AstraSim network configuration | NPU counts, topology settings |
| `astrasim_sys.json` | AstraSim system configuration | Hardware specifications |

The HTSim simulator parameters are configured directly in the validation scripts with topology-specific settings for link speeds, queue sizes, and routing strategies.

**Sources:** [scripts/run_validation_exp.py:14](), [scripts/run_validation_exp.py:23-24](), [scripts/run_simulator.py:23](), [scripts/run_validation_exp.py:286-304]()

---

# Page: Validation Experiments

# Validation Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/plot.py](scripts/plot.py)
- [scripts/run.py](scripts/run.py)
- [scripts/run_simulator.py](scripts/run_simulator.py)
- [scripts/run_validation_exp.py](scripts/run_validation_exp.py)

</details>



This document describes the validation experiments system in ATLAHS, which compares simulator predictions against measured application runtimes to validate simulator accuracy. The validation workflow processes both AI and HPC workloads through multiple simulation backends and generates accuracy analysis.

For information about running case studies that compare different scenarios, see [Case Studies](#7.2). For details about individual simulation backends, see [Simulation Backends](#6).

## Validation Workflow Overview

The validation experiment system follows a structured workflow that processes traced workloads through multiple simulators and compares their predictions against measured runtimes.

### High-Level Validation Process

```mermaid
graph TD
    subgraph "Input Data"
        TraceData["Workload Trace Directories<br/>/data/{ai,hpc}/{app}/{workload}"]
        NSYSReports["nsys_reports/<br/>NVIDIA traces"]
        MPITraces["mpi_traces/<br/>PMPI traces"]
    end

    subgraph "Runtime Measurement"
        GetAIRuntime["get_real_runtime_for_ai_traces()"]
        GetHPCRuntime["get_real_runtime_for_hpc_traces()"]
        MeasuredCSV["measured.csv"]
    end

    subgraph "Simulator Execution"
        RunLGS["run_lgs_simulator()"]
        RunHTSim["HTSim execution"]
        RunAstraSim["run_astrasim_simulator()"]
        SimCSVs["atlahs_lgs.csv<br/>atlahs_htsim.csv<br/>astra_sim.csv"]
    end

    subgraph "Analysis & Visualization"
        PlotValidation["plot_validation_exp()"]
        ValidationPlots["validation_ai_runtime.pdf<br/>validation_hpc_runtime.pdf"]
    end

    TraceData --> GetAIRuntime
    TraceData --> GetHPCRuntime
    NSYSReports --> GetAIRuntime
    MPITraces --> GetHPCRuntime

    GetAIRuntime --> MeasuredCSV
    GetHPCRuntime --> MeasuredCSV

    TraceData --> RunLGS
    TraceData --> RunHTSim
    TraceData --> RunAstraSim

    RunLGS --> SimCSVs
    RunHTSim --> SimCSVs
    RunAstraSim --> SimCSVs

    MeasuredCSV --> PlotValidation
    SimCSVs --> PlotValidation
    PlotValidation --> ValidationPlots
```

Sources: [scripts/run_validation_exp.py:224-378](), [scripts/plot.py:711-723]()

### Validation Experiment Entry Points

The validation system can be accessed through multiple entry points depending on the scope of validation required.

```mermaid
graph LR
    subgraph "Entry Points"
        RunScript["run.py --quick"]
        ValidationScript["run_validation_exp.py"]
        DirectSimulator["run_simulator.py"]
    end

    subgraph "Main Functions"
        RunValidationExp["run_validation_exp()"]
        RunSimulator["run_simulator()"]
        RunValidationExpForWorkload["run_validation_exp_for_workload()"]
    end

    subgraph "Output Structure"
        OutputDir["/workspace/data/validation/"]
        AIDir["ai/"]
        HPCDir["hpc/"]
        CSVFiles["*.csv files"]
    end

    RunScript --> RunValidationExp
    ValidationScript --> RunValidationExp
    DirectSimulator --> RunSimulator

    RunValidationExp --> RunSimulator
    RunSimulator --> RunValidationExpForWorkload

    RunValidationExp --> OutputDir
    OutputDir --> AIDir
    OutputDir --> HPCDir
    AIDir --> CSVFiles
    HPCDir --> CSVFiles
```

Sources: [scripts/run.py:180-187](), [scripts/run_validation_exp.py:10-23](), [scripts/run_simulator.py:327-359]()

## Runtime Measurement Process

The validation system extracts real application runtimes from different trace formats depending on the application type.

### AI Runtime Measurement

For AI workloads, runtime measurement processes NVIDIA Nsight Systems traces and extracts timing information from SQLite databases.

| Component | Function | Input | Output |
|-----------|----------|-------|---------|
| SQLite Conversion | `nsys_reports_to_sqlite.sh` | `.nsys-rep` files | `.sqlite` files |
| Runtime Extraction | `get_measured_runtime_ai.py` | SQLite databases | Runtime in nanoseconds |
| Runtime Aggregation | `get_real_runtime_for_ai_traces()` | Trace directory | Maximum runtime across GPUs |

The AI runtime measurement process:

1. **SQLite Conversion**: Converts `.nsys-rep` files to SQLite format if not already present [scripts/run_validation_exp.py:167-172]()
2. **Runtime Extraction**: Executes the measurement script and parses output [scripts/run_validation_exp.py:176-189]()
3. **Result Parsing**: Extracts runtime from script output using pattern matching [scripts/run_validation_exp.py:183-188]()

Sources: [scripts/run_validation_exp.py:154-189]()

### HPC Runtime Measurement

HPC runtime measurement analyzes MPI trace files to find application start and end times.

```mermaid
graph TD
    subgraph "HPC Trace Processing"
        TraceFiles["pmpi-trace-rank-*.txt"]
        StartPattern["MPI_Init_thread or MPI_Init"]
        EndPattern["MPI_Finalize"]
        MaxRuntime["max(end_time - start_time)"]
    end

    subgraph "Processing Logic"
        ReadLines["Read all lines from trace file"]
        FindStart["Find first MPI_Init* line"]
        FindEnd["Find last MPI_Finalize line"]
        CalcDuration["Calculate duration per rank"]
        TakeMax["Take maximum across all ranks"]
    end

    TraceFiles --> ReadLines
    ReadLines --> FindStart
    ReadLines --> FindEnd
    FindStart --> CalcDuration
    FindEnd --> CalcDuration
    CalcDuration --> TakeMax
    TakeMax --> MaxRuntime

    StartPattern --> FindStart
    EndPattern --> FindEnd
```

The HPC measurement process iterates through all trace files in the `mpi_traces` directory and finds the maximum runtime across all MPI ranks [scripts/run_validation_exp.py:114-151]().

Sources: [scripts/run_validation_exp.py:114-151]()

## Simulator Execution Framework

The validation system executes multiple simulators on the same workloads to enable accuracy comparison.

### Simulator Configuration and Execution

| Simulator | Executable Path | Configuration | Input Format |
|-----------|----------------|---------------|--------------|
| LogGOPSim | `/workspace/sim/LogGOPSim/LogGOPSim` | `lgs_{app_type}_config.yaml` | `.bin` files |
| HTSim | `/workspace/sim/htsim-backend/sim/datacenter/htsim_uec` | Hardcoded parameters | `.bin` files |
| AstraSim | `/workspace/apps/ai/astra-sim/examples/network_analytical/run_network_analytical.sh` | `astrasim_network.yml` | Chakra `.et` files |

### LogGOPSim Execution Process

LogGOPSim execution involves loading configuration parameters and running the flow-level simulator:

```mermaid
graph LR
    subgraph "LGS Configuration"
        ConfigYAML["lgs_{app_type}_config.yaml"]
        LGSParams["L, o, g, G, O, S parameters"]
    end

    subgraph "LGS Execution"
        BinFile["{workload}.bin"]
        LGSExec["/workspace/sim/LogGOPSim/LogGOPSim"]
        LGSOutput["Host completion times"]
    end

    subgraph "Result Parsing"
        HostPattern["Host \\d+: (\\d+)"]
        MaxTime["Maximum host time"]
    end

    ConfigYAML --> LGSParams
    BinFile --> LGSExec
    LGSParams --> LGSExec
    LGSExec --> LGSOutput
    LGSOutput --> HostPattern
    HostPattern --> MaxTime
```

The LogGOPSim execution extracts LogGOPS parameters from YAML configuration and runs the simulator with the specified binary file [scripts/run_simulator.py:121-152]().

Sources: [scripts/run_simulator.py:121-152](), [scripts/run_validation_exp.py:260-265]()

### HTSim Execution Process

HTSim execution uses packet-level simulation with topology-specific parameters:

```mermaid
graph TD
    subgraph "HTSim Configuration"
        AppType["Application Type"]
        TopoAI["leaf_spine_1024.topo<br/>linkspeed=200000<br/>lgso=0"]
        TopoHPC["leaf_spine_1024_hpc.topo<br/>linkspeed=43000<br/>lgso=5000"]
    end

    subgraph "HTSim Execution"
        HTSimExec["htsim_uec"]
        HTSimParams["-topo -lgs_o -goal -linkspeed -nodes -strat -mtu -paths -q"]
        HTSimOutput["Host completion times"]
    end

    subgraph "Result Processing"
        OutputFile["htsim_output.tmp"]
        HostTimePattern["Host \\d+: (\\d+)"]
        MaxHostTime["Maximum host time"]
        CSVAppend["Append to atlahs_htsim.csv"]
    end

    AppType --> TopoAI
    AppType --> TopoHPC
    TopoAI --> HTSimParams
    TopoHPC --> HTSimParams
    HTSimParams --> HTSimExec
    HTSimExec --> OutputFile
    OutputFile --> HostTimePattern
    HostTimePattern --> MaxHostTime
    MaxHostTime --> CSVAppend
```

HTSim uses different topology configurations and parameters based on application type (AI vs HPC) [scripts/run_validation_exp.py:286-336]().

Sources: [scripts/run_validation_exp.py:267-336]()

## Result Comparison and Analysis

The validation system generates comprehensive accuracy analysis by comparing simulator predictions against measured runtimes.

### Data Aggregation Process

The validation results are aggregated into CSV files for analysis:

| CSV File | Contents | Format |
|----------|----------|---------|
| `measured.csv` | Real application runtimes | `workload_name,runtime_ns` |
| `atlahs_lgs.csv` | LogGOPSim predictions | `workload_name,runtime_ns` |
| `atlahs_htsim.csv` | HTSim predictions | `workload_name,runtime_ns` |
| `astra_sim.csv` | AstraSim predictions | `workload_name,runtime_cycles` |

### Error Calculation

The plotting system calculates percentage errors for each simulator:

```mermaid
graph LR
    subgraph "Data Loading"
        CSVFiles["CSV result files"]
        DataFrames["pandas DataFrames"]
        MergedDF["Merged DataFrame on workload"]
    end

    subgraph "Error Calculation"
        ErrorLGS["error_lgs = (lgs - measured) / measured * 100"]
        ErrorHTSim["error_htsim = (htsim - measured) / measured * 100"]
        ErrorAstra["error_astra = (astra - measured) / measured * 100"]
    end

    subgraph "Visualization"
        BarChart["Grouped bar charts"]
        ErrorAnnotations["Error percentages on bars"]
        ValidationPlots["PDF output files"]
    end

    CSVFiles --> DataFrames
    DataFrames --> MergedDF
    MergedDF --> ErrorLGS
    MergedDF --> ErrorHTSim
    MergedDF --> ErrorAstra
    ErrorLGS --> BarChart
    ErrorHTSim --> BarChart
    ErrorAstra --> BarChart
    BarChart --> ErrorAnnotations
    ErrorAnnotations --> ValidationPlots
```

Sources: [scripts/plot.py:570-572](), [scripts/plot.py:424-425]()

## Validation Experiment Execution

To run validation experiments, use the main validation script with appropriate parameters:

### Command Line Interface

| Parameter | Description | Values |
|-----------|-------------|---------|
| `-d, --data-dir` | Directory containing trace data | Path to data directory |
| `-t, --app-type` | Type of application traces | `ai`, `hpc` |
| `--overwrite` | Overwrite existing results | Flag |

Example execution:
```bash
python /workspace/scripts/run_validation_exp.py -d /workspace/data -t ai --overwrite
```

### Output Structure

The validation system creates a structured output directory:

```
/workspace/data/validation/
├── ai/
│   ├── measured.csv
│   ├── atlahs_lgs.csv
│   ├── atlahs_htsim.csv
│   ├── astra_sim.csv
│   └── trace_sizes.csv
└── hpc/
    ├── measured.csv
    ├── atlahs_lgs.csv
    └── atlahs_htsim.csv
```

The validation results can be visualized using the plotting system, which generates PDF files with runtime comparisons and error analysis.

Sources: [scripts/run_validation_exp.py:367-378](), [scripts/plot.py:711-723]()

---

# Page: Case Studies

# Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_case_studies.py](scripts/run_case_studies.py)

</details>



This page documents the predefined case studies available in ATLAHS for performance comparison and analysis. Case studies provide structured experiments that demonstrate specific aspects of network simulation behavior across different scenarios, workloads, and simulator backends.

For information about validation experiments that compare predicted vs measured runtimes, see [Validation Experiments](#7.1). For general information about visualization and analysis of results, see [Configuration and Advanced Usage](#8).

## Overview

The ATLAHS case studies are implemented through the `run_case_studies.py` script and provide three main categories of analysis:

1. **Simulator Comparison**: LogGOPSim vs HTSim performance and accuracy trade-offs
2. **Job Allocation**: Impact of different job placement strategies on network performance  
3. **Storage Workloads**: Protocol comparison for storage-intensive applications

All case studies generate detailed output files and performance metrics that can be analyzed to understand simulator behavior and network performance characteristics.

## Case Study Execution Flow

The following diagram shows how case studies are organized and executed within the ATLAHS framework:

```mermaid
graph TD
    ENTRY["run_case_studies.py"] --> MAIN["run_case_studies()"]
    MAIN --> LGS_HTSIM["run_lgs_vs_htsim()"]
    MAIN --> JOBSCHED["run_job_alloc()"] 
    MAIN --> STORAGE["run_storage()"]
    
    subgraph "LGS vs HTSim Study"
        LGS_HTSIM --> LGS_CMD["LogGOPSim execution"]
        LGS_HTSIM --> HTSIM_1OS["HTSim 1os topology"]
        LGS_HTSIM --> HTSIM_4OS["HTSim 4os topology"]
    end
    
    subgraph "Job Allocation Study"
        JOBSCHED --> LLAMA_PACKED["Llama packed allocation"]
        JOBSCHED --> LLAMA_RANDOM["Llama random allocation"]
        JOBSCHED --> LULESH_PACKED["LULESH packed allocation"]
        JOBSCHED --> LULESH_RANDOM["LULESH random allocation"]
    end
    
    subgraph "Storage Study"
        STORAGE --> UEC_1OS["UEC protocol 1os"]
        STORAGE --> NDP_1OS["NDP protocol 1os"]
        STORAGE --> UEC_8OS["UEC protocol 8os"]
        STORAGE --> NDP_8OS["NDP protocol 8os"]
    end
    
    subgraph "Output Structure"
        LGS_CMD --> RESULTS1["/workspace/data/case_studies/case_study_lgs_vs_htsim/"]
        HTSIM_1OS --> RESULTS1
        HTSIM_4OS --> RESULTS1
        LLAMA_PACKED --> RESULTS2["/workspace/data/case_studies/case_study_job_alloc/"]
        LLAMA_RANDOM --> RESULTS2
        LULESH_PACKED --> RESULTS2
        LULESH_RANDOM --> RESULTS2
        UEC_1OS --> RESULTS3["/workspace/data/case_studies/case_study_storage/"]
        NDP_1OS --> RESULTS3
        UEC_8OS --> RESULTS3
        NDP_8OS --> RESULTS3
    end
```

Sources: [scripts/run_case_studies.py:104-128]()

## LogGOPSim vs HTSim Comparison

This case study compares the performance predictions and execution characteristics between LogGOPSim (flow-level) and HTSim (packet-level) simulators using the same workload.

### Configuration

The comparison uses a Llama model workload with the following simulation parameters:

| Simulator | Topology | Parameters | Output File |
|-----------|----------|------------|-------------|
| LogGOPSim | N/A | `-L 3700 -o 200 -g 5 -G 0.04` | `llama_lgs.tmp` |
| HTSim (No OS) | `leaf_spine_32_1os.topo` | 32 nodes, 1x oversubscription | `llama_no_os_htsim.tmp` |
| HTSim (With OS) | `leaf_spine_32_4os.topo` | 32 nodes, 4x oversubscription | `llama_os_htsim.tmp` |

### Execution Commands

The case study executes three simulation configurations:

```mermaid
graph LR
    GOAL["llama_lgs_vs_htsim.bin"] --> LGS["LogGOPSim"]
    GOAL --> HTSIM_1["HTSim 1os"]
    GOAL --> HTSIM_4["HTSim 4os"]
    
    LGS --> LGS_OUT["llama_lgs.tmp"]
    HTSIM_1 --> HTSIM_1_OUT["llama_no_os_htsim.tmp"]
    HTSIM_4 --> HTSIM_4_OUT["llama_os_htsim.tmp"]
    
    subgraph "LogGOPSim Parameters"
        LGS_PARAMS["-L 3700 -o 200 -g 5 -G 0.04"]
    end
    
    subgraph "HTSim Parameters"
        HTSIM_PARAMS["-linkspeed 200000<br/>-nodes 32<br/>-strat ecmp_host<br/>-mtu 4096<br/>-paths 128<br/>-lgs_flow_stats<br/>-q 1000000"]
    end
```

Sources: [scripts/run_case_studies.py:85-102]()

## Job Allocation Strategies

This case study analyzes the impact of different job allocation strategies on network performance by comparing packed vs random allocation for AI and HPC workloads.

### Workload Configurations

The study compares two allocation strategies across different application types:

| Application | Allocation Strategy | GOAL File | Output File |
|-------------|-------------------|-----------|-------------|
| Llama | Packed | `llama_packed.bin` | `llama_packed.tmp` |
| Llama | Random | `llama_random.bin` | `llama_random.tmp` |
| LULESH | Packed | `lulesh_packed.bin` | `lulesh_packed.tmp` |
| LULESH | Random | `lulesh_random.bin` | `lulesh_random.tmp` |

All simulations use the `leaf_spine_128_8os.topo` topology with 128 nodes and 8x oversubscription.

### Network Configuration

```mermaid
graph TD
    subgraph "Job Allocation Comparison"
        PACKED["Packed Allocation<br/>Jobs co-located on same switches"]
        RANDOM["Random Allocation<br/>Jobs distributed across fabric"]
    end
    
    subgraph "Topology Configuration"
        TOPO["leaf_spine_128_8os.topo<br/>128 nodes, 8x oversubscription"]
        PARAMS["Link Speed: 200 Gbps<br/>MTU: 4096<br/>Queue Size: 1M packets<br/>Paths: 128<br/>Strategy: ecmp_host"]
    end
    
    subgraph "Workloads"
        LLAMA["Llama AI Model<br/>Communication patterns"]
        LULESH["LULESH HPC<br/>3D stencil operations"]
    end
    
    PACKED --> HTSIM_SIM["HTSim UEC Simulation"]
    RANDOM --> HTSIM_SIM
    TOPO --> HTSIM_SIM
    PARAMS --> HTSIM_SIM
    LLAMA --> HTSIM_SIM
    LULESH --> HTSIM_SIM
```

Sources: [scripts/run_case_studies.py:64-83]()

## Storage Application Analysis

This case study compares different network protocols (UEC vs NDP) and oversubscription levels for storage-intensive workloads.

### Protocol and Topology Matrix

The study evaluates four different configurations:

| Protocol | Topology | Oversubscription | Output File |
|----------|----------|------------------|-------------|
| UEC | `leaf_spine_128_1os.topo` | 1x (No OS) | `1os_mprdma.tmp` |
| NDP | `leaf_spine_128_1os.topo` | 1x (No OS) | `1os_eqds.tmp` |
| UEC | `leaf_spine_128_8os.topo` | 8x (With OS) | `8os_mprdma.tmp` |
| NDP | `leaf_spine_128_8os.topo` | 8x (With OS) | `8os_eqds.tmp` |

### Protocol Comparison Framework

```mermaid
graph TB
    STORAGE_GOAL["storage.bin<br/>Storage workload GOAL file"] 
    
    subgraph "Network Protocols"
        UEC["UEC Protocol<br/>htsim_uec"]
        NDP["NDP Protocol<br/>htsim_ndp -cwnd 10000000"]
    end
    
    subgraph "Network Topologies"
        TOPO_1OS["leaf_spine_128_1os.topo<br/>No oversubscription"]
        TOPO_8OS["leaf_spine_128_8os.topo<br/>8x oversubscription"]
    end
    
    subgraph "Simulation Matrix"
        UEC_1OS["UEC + 1os"]
        UEC_8OS["UEC + 8os"]
        NDP_1OS["NDP + 1os"]
        NDP_8OS["NDP + 8os"]
    end
    
    STORAGE_GOAL --> UEC
    STORAGE_GOAL --> NDP
    UEC --> TOPO_1OS
    UEC --> TOPO_8OS
    NDP --> TOPO_1OS
    NDP --> TOPO_8OS
    
    UEC --> UEC_1OS
    UEC --> UEC_8OS
    NDP --> NDP_1OS
    NDP --> NDP_8OS
```

Sources: [scripts/run_case_studies.py:38-63]()

## Execution Environment

### File Paths and Dependencies

The case studies rely on several key file paths and executables:

| Component | Path | Purpose |
|-----------|------|---------|
| Output Directory | `/workspace/data/case_studies/` | Base directory for all case study results |
| LogGOPSim Executable | `/workspace/sim/LogGOPSim/LogGOPSim` | Flow-level simulator |
| HTSim UEC Executable | `/workspace/sim/htsim-backend/sim/datacenter/htsim_uec` | Packet-level UEC protocol |
| HTSim NDP Executable | `/workspace/sim/htsim-backend/sim/datacenter/htsim_ndp` | Packet-level NDP protocol |
| Topology Files | `/workspace/sim/htsim-backend/sim/datacenter/topologies/` | Network topology definitions |

### Command Execution Framework

```mermaid
graph LR
    subgraph "Command Execution"
        CMD_FUNC["run_command()"]
        PRINT_INFO["print_info()"]
        PRINT_SUCCESS["print_success()"]
        PRINT_ERROR["print_error()"]
    end
    
    subgraph "Case Study Functions"
        RUN_LGS["run_lgs_vs_htsim()"]
        RUN_JOB["run_job_alloc()"]
        RUN_STORAGE["run_storage()"]
    end
    
    subgraph "Output Management"
        OUTPUT_DIRS["Case study directories<br/>case_study_lgs_vs_htsim/<br/>case_study_job_alloc/<br/>case_study_storage/"]
        TMP_FILES["Simulation output files<br/>*.tmp format"]
    end
    
    RUN_LGS --> CMD_FUNC
    RUN_JOB --> CMD_FUNC
    RUN_STORAGE --> CMD_FUNC
    
    CMD_FUNC --> PRINT_INFO
    CMD_FUNC --> PRINT_SUCCESS
    CMD_FUNC --> PRINT_ERROR
    
    CMD_FUNC --> OUTPUT_DIRS
    OUTPUT_DIRS --> TMP_FILES
```

Sources: [scripts/run_case_studies.py:10-36]()

## Usage

To execute all case studies, use the `run_case_studies.py` script with the data directory containing the required GOAL files:

```bash
python /workspace/scripts/run_case_studies.py -d /workspace/data --overwrite
```

The script will automatically create the output directory structure and execute all three case studies in sequence. Each case study generates temporary output files (`.tmp`) containing simulation results that can be processed by the analysis and plotting tools.

Sources: [scripts/run_case_studies.py:116-128]()

---

# Page: Configuration and Advanced Usage

# Configuration and Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goal_gen/README.md](goal_gen/README.md)
- [goal_gen/merge_goals.py](goal_gen/merge_goals.py)
- [goal_gen/merge_goals_config.json](goal_gen/merge_goals_config.json)
- [scripts/configs/astrasim_network.yml](scripts/configs/astrasim_network.yml)
- [scripts/configs/astrasim_sys.json](scripts/configs/astrasim_sys.json)
- [scripts/configs/lgs_ai_config.yaml](scripts/configs/lgs_ai_config.yaml)
- [scripts/configs/lgs_hpc_config.yaml](scripts/configs/lgs_hpc_config.yaml)
- [scripts/get_measured_runtime_ai.py](scripts/get_measured_runtime_ai.py)
- [scripts/nsys_reports_to_sqlite.sh](scripts/nsys_reports_to_sqlite.sh)
- [scripts/run_network_analytical.sh](scripts/run_network_analytical.sh)

</details>



This document covers advanced configuration options and customization capabilities within the ATLAHS system. It details how to configure simulation backends, merge GOAL files for multi-job scenarios, customize tracing parameters, and tune execution settings for specific research needs.

For basic system usage and running predefined experiments, see [Getting Started](#2). For understanding how GOAL files are generated from traces, see [GOAL Generation](#5). For details on the simulation backends themselves, see [Simulation Backends](#6).

## Simulator Configuration

ATLAHS supports extensive configuration options for each simulation backend to model different network conditions, protocols, and system parameters.

### LogGOPSim Configuration

LogGOPSim uses YAML configuration files to specify network parameters according to the LogGOPSim model. The system provides domain-specific configurations optimized for different workload types.

**LogGOPSim Configuration Structure**
```mermaid
graph TD
    subgraph "AI Workload Config"
        AI_L["L: 3700<br/>Latency (ns)"]
        AI_o["o: 200<br/>Overhead (ns)"]
        AI_g["g: 5<br/>Gap (ns)"]
        AI_G["G: 0.04<br/>Gap bandwidth"]
        AI_O["O: 0<br/>OS noise"]
        AI_S["S: 0<br/>Switch delay"]
    end

    subgraph "HPC Workload Config"
        HPC_L["L: 3000<br/>Latency (ns)"]
        HPC_o["o: 8000<br/>Overhead (ns)"]
        HPC_g["g: 0<br/>Gap (ns)"]
        HPC_G["G: 0.18<br/>Gap bandwidth"]
        HPC_O["O: 0<br/>OS noise"]
        HPC_S["S: 256000<br/>Switch delay"]
    end

    subgraph "Configuration Files"
        AI_CONFIG["lgs_ai_config.yaml"]
        HPC_CONFIG["lgs_hpc_config.yaml"]
    end

    AI_CONFIG --> AI_L
    AI_CONFIG --> AI_o
    AI_CONFIG --> AI_g
    AI_CONFIG --> AI_G
    AI_CONFIG --> AI_O
    AI_CONFIG --> AI_S

    HPC_CONFIG --> HPC_L
    HPC_CONFIG --> HPC_o
    HPC_CONFIG --> HPC_g
    HPC_CONFIG --> HPC_G
    HPC_CONFIG --> HPC_O
    HPC_CONFIG --> HPC_S
```

| Parameter | AI Workload | HPC Workload | Description |
|-----------|-------------|--------------|-------------|
| L (Latency) | 3700 ns | 3000 ns | Network latency |
| o (Overhead) | 200 ns | 8000 ns | CPU overhead per message |
| g (Gap) | 5 ns | 0 ns | Gap between consecutive sends |
| G (Gap BW) | 0.04 | 0.18 | Bandwidth gap factor |
| O (OS Noise) | 0 | 0 | Operating system noise |
| S (Switch) | 0 | 256000 ns | Switch processing delay |

The AI configuration emphasizes low overhead and gap values optimized for GPU-to-GPU communication, while HPC configuration accounts for higher CPU overhead and switch delays typical in traditional HPC environments.

Sources: [scripts/configs/lgs_ai_config.yaml:1-6](), [scripts/configs/lgs_hpc_config.yaml:1-6]()

### AstraSim Configuration

AstraSim requires both system and network configuration files to model AI training workloads with detailed collective communication patterns.

**AstraSim Configuration Architecture**
```mermaid
graph LR
    subgraph "System Configuration"
        SYS_FILE["astrasim_sys.json"]
        SCHED["scheduling-policy: LIFO"]
        DELAY["endpoint-delay: 10"]
        CHUNKS["active-chunks-per-dimension: 1"]
        SPLITS["preferred-dataset-splits: 4"]
        COLLECTIVES["Collective Implementations<br/>all-reduce: ring<br/>all-gather: ring<br/>reduce-scatter: ring<br/>all-to-all: ring"]
        MEMORY["local-mem-bw: 4000"]
    end

    subgraph "Network Configuration"
        NET_FILE["astrasim_network.yml"]
        BANDWIDTH["bandwidth: [150, 25]"]
        LATENCY["latency: [1000, 37000.0]"]
        NPUS["npus_count: [4, 4]"]
        TOPOLOGY["topology: [Switch, Switch]"]
    end

    subgraph "Execution Script"
        RUN_SCRIPT["run_network_analytical.sh"]
        ASTRA_SIM["ASTRA_SIM executable"]
        WORKLOAD["ASTRA_SIM_WORKLOAD env"]
        SYSTEM["ASTRA_SIM_SYSTEM env"]
        NETWORK["ASTRA_SIM_NETWORK env"]
    end

    SYS_FILE --> SCHED
    SYS_FILE --> DELAY
    SYS_FILE --> CHUNKS
    SYS_FILE --> SPLITS
    SYS_FILE --> COLLECTIVES
    SYS_FILE --> MEMORY

    NET_FILE --> BANDWIDTH
    NET_FILE --> LATENCY
    NET_FILE --> NPUS
    NET_FILE --> TOPOLOGY

    RUN_SCRIPT --> ASTRA_SIM
    RUN_SCRIPT --> WORKLOAD
    RUN_SCRIPT --> SYSTEM
    RUN_SCRIPT --> NETWORK
```

The system configuration controls scheduling policies, collective algorithms, and memory bandwidth parameters. The network configuration specifies hierarchical bandwidth and latency values for different network levels, supporting multi-tier network topologies.

Sources: [scripts/configs/astrasim_sys.json:1-21](), [scripts/configs/astrasim_network.yml:1-13](), [scripts/run_network_analytical.sh:16-47]()

## GOAL File Merging Configuration

The `merge_goals.py` system enables simulation of multi-job and multi-tenant scenarios by combining multiple GOAL files with configurable placement patterns.

### Merge Configuration Structure

**GOAL Merging Workflow**
```mermaid
graph TD
    subgraph "Configuration Input"
        CONFIG["merge_goals_config.json"]
        MODE["mode: multi-job|multi-tenant"]
        FILES["goal_files: [list]"]
        PATTERN["pattern: packed|round_robin|random|custom"]
        NIC["share-nic: boolean"]
    end

    subgraph "Mapping Functions"
        PACKED["get_packed_mapping()"]
        ROUND_ROBIN["get_round_robin_mapping()"]
        RANDOM["get_random_mapping()"]
        CUSTOM["verify_custom_pattern()"]
    end

    subgraph "Generation Functions"
        MULTI_JOB["generate_multi_job_goal()"]
        MULTI_TENANT["generate_multi_tenant_goal()"]
        RANK_MAP["rank_mapping_to_job_ranks()"]
        WRITE_RANK["write_rank_sched_to_output()"]
    end

    subgraph "Output"
        MERGED_GOAL["Merged GOAL File"]
    end

    CONFIG --> MODE
    CONFIG --> FILES
    CONFIG --> PATTERN
    CONFIG --> NIC

    PATTERN --> PACKED
    PATTERN --> ROUND_ROBIN
    PATTERN --> RANDOM
    PATTERN --> CUSTOM

    MODE --> MULTI_JOB
    MODE --> MULTI_TENANT

    PACKED --> RANK_MAP
    ROUND_ROBIN --> RANK_MAP
    RANDOM --> RANK_MAP
    CUSTOM --> RANK_MAP

    RANK_MAP --> WRITE_RANK
    WRITE_RANK --> MERGED_GOAL
```

### Configuration Parameters

| Parameter | Values | Description |
|-----------|--------|-------------|
| `mode` | `"multi-job"`, `"multi-tenant"` | Placement strategy for ranks |
| `goal_files` | Array of file paths | List of GOAL files to merge |
| `pattern` | `"packed"`, `"round_robin"`, `"random"`, custom array | Rank placement pattern |
| `share-nic` | `true`, `false` | Whether ranks share NICs (multi-tenant only) |

### Placement Pattern Examples

For two GOAL files with 4 ranks each:

**Packed Pattern**: `[[0,1,2,3], [4,5,6,7]]` - Sequential node assignment
**Round-Robin Pattern**: `[[0,2,4,6], [1,3,5,7]]` - Interleaved assignment  
**Random Pattern**: `[[4,0,6,2], [5,1,7,3]]` - Randomized assignment
**Custom Pattern**: User-defined placement array

Sources: [goal_gen/merge_goals.py:47-109](), [goal_gen/merge_goals_config.json:1-9](), [goal_gen/README.md:4-16]()

## Tracing and Profiling Configuration

ATLAHS provides configurable tracing mechanisms for different application types, with customizable conversion and analysis parameters.

### NVIDIA Nsight Systems Configuration

**Tracing Pipeline Configuration**
```mermaid
graph LR
    subgraph "Trace Generation"
        NSYS["nsys profile"]
        NVTX["NVTX markers"]
        PYTORCH["PyTorch Profiler"]
        NSYS_REP["*.nsys-rep files"]
    end

    subgraph "Conversion Process"
        CONVERT_SCRIPT["nsys_reports_to_sqlite.sh"]
        SQLITE_FILES["*.sqlite files"]
        PARALLEL["Parallel conversion<br/>using & operator"]
    end

    subgraph "Runtime Analysis"
        RUNTIME_SCRIPT["get_measured_runtime_ai.py"]
        PROFILING_MARKS["nsys_profiling_marks_present()"]
        NCCL_ANALYSIS["get_actual_runtime()"]
        KERNEL_QUERY["CUPTI_ACTIVITY_KIND_KERNEL"]
    end

    NSYS --> NSYS_REP
    NVTX --> NSYS_REP
    PYTORCH --> NSYS_REP

    NSYS_REP --> CONVERT_SCRIPT
    CONVERT_SCRIPT --> SQLITE_FILES
    CONVERT_SCRIPT --> PARALLEL

    SQLITE_FILES --> RUNTIME_SCRIPT
    RUNTIME_SCRIPT --> PROFILING_MARKS
    RUNTIME_SCRIPT --> NCCL_ANALYSIS
    NCCL_ANALYSIS --> KERNEL_QUERY
```

The conversion script [scripts/nsys_reports_to_sqlite.sh:16-24]() processes all `.nsys-rep` files in parallel, using background processes to maximize conversion throughput. The runtime analysis script [scripts/get_measured_runtime_ai.py:8-48]() provides two analysis methods:

1. **NVTX Profiling Marks**: Searches for `nsys profiling start/stopped` markers
2. **NCCL Kernel Analysis**: Analyzes `ncclDevKernel` start and end times

Sources: [scripts/nsys_reports_to_sqlite.sh:1-27](), [scripts/get_measured_runtime_ai.py:8-99]()

### Runtime Measurement Configuration

**SQL Query Configuration for Runtime Analysis**
```mermaid
graph TD
    subgraph "SQLite Database Analysis"
        DB_FILES["*.sqlite files"]
        NVTX_QUERY["SELECT text, start FROM NVTX_EVENTS<br/>WHERE text LIKE 'nsys profiling%'"]
        KERNEL_START["SELECT kern.start FROM CUPTI_ACTIVITY_KIND_KERNEL<br/>WHERE demangledNameStr LIKE 'ncclDevKernel%'<br/>ORDER BY start ASC LIMIT 1"]
        KERNEL_END["SELECT kern.end FROM CUPTI_ACTIVITY_KIND_KERNEL<br/>WHERE demangledNameStr LIKE 'ncclDevKernel%'<br/>ORDER BY end DESC LIMIT 1"]
    end

    subgraph "Runtime Calculation"
        PROFILING_RUNTIME["profiling_mark_runtime"]
        NCCL_RUNTIME["nccl_kernel_runtime"]
        MAX_RUNTIME["max_runtime across ranks"]
    end

    DB_FILES --> NVTX_QUERY
    DB_FILES --> KERNEL_START
    DB_FILES --> KERNEL_END

    NVTX_QUERY --> PROFILING_RUNTIME
    KERNEL_START --> NCCL_RUNTIME
    KERNEL_END --> NCCL_RUNTIME

    PROFILING_RUNTIME --> MAX_RUNTIME
    NCCL_RUNTIME --> MAX_RUNTIME
```

The system prioritizes NVTX profiling marks when available, falling back to NCCL kernel analysis for comprehensive runtime measurement across all ranks.

Sources: [scripts/get_measured_runtime_ai.py:27-46](), [scripts/get_measured_runtime_ai.py:64-76]()

## Advanced Execution Configuration

### Environment Variable Configuration

The ATLAHS system uses environment variables to configure simulation backends and execution parameters:

| Variable | Purpose | Example |
|----------|---------|---------|
| `ASTRA_SIM_WORKLOAD` | AstraSim workload file path | `/path/to/workload.txt` |
| `ASTRA_SIM_SYSTEM` | AstraSim system config path | `/path/to/system.json` |
| `ASTRA_SIM_NETWORK` | AstraSim network config path | `/path/to/network.yml` |

### Custom GOAL Merging Patterns

Advanced users can specify custom placement patterns using nested arrays. The pattern verification system [goal_gen/merge_goals.py:111-136]() validates custom patterns based on the selected mode:

**Multi-job Mode**: Each rank list length must match expected job ranks, with non-negative rank values
**Multi-tenant Mode**: Rank values must be within `[0, max_nodes)` range

### Debugging and Verbose Output

The merge goals system provides comprehensive logging through utility functions [goal_gen/merge_goals.py:13-33]():

- `print_warning()`: Highlights configuration issues
- `print_error()`: Reports critical errors with red coloring
- `print_success()`: Confirms successful operations with green coloring
- `print_info()`: Provides detailed progress information

Enable verbose output using the `-v` flag when running `merge_goals.py` to access detailed execution logs and progress tracking.

Sources: [scripts/run_network_analytical.sh:19-26](), [goal_gen/merge_goals.py:111-136](), [goal_gen/merge_goals.py:13-33]()