<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 5 GOAL Generation · fetched 2026-11-22 -->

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

