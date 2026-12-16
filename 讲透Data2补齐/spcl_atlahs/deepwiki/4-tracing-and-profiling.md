<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 4 Tracing and Profiling · fetched 2026-11-22 -->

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

