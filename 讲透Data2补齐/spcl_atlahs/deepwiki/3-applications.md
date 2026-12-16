<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 3 Applications · fetched 2026-11-22 -->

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

