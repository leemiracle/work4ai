<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 8 Configuration and Advanced Usage · fetched 2026-11-22 -->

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