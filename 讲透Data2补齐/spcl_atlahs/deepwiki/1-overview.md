<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 1 Overview · fetched 2026-11-22 -->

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

