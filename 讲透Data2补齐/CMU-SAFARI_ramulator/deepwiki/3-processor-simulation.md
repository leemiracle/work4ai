<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 3 Processor Simulation · fetched 2026-11-22 -->

# Processor Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Cache.cpp](src/Cache.cpp)
- [src/Cache.h](src/Cache.h)
- [src/Processor.cpp](src/Processor.cpp)
- [src/Processor.h](src/Processor.h)

</details>



## Purpose and Scope

This document covers Ramulator's processor simulation capabilities, which provide CPU modeling to drive memory system simulation. The processor simulation supports trace-driven execution with configurable multi-core architectures and cache hierarchies. For detailed implementation of individual processor and cache components, see [Processor and Cache Architecture](#3.1).

## Processor Architecture Overview

Ramulator's processor simulation is built around a hierarchical architecture where the `Processor` class manages multiple `Core` instances, each with their own cache hierarchy and trace execution capabilities.

```mermaid
graph TB
    subgraph ProcessorSystem["Processor System"]
        Processor["Processor<br/>Multi-core Manager"]
        CacheSystem["CacheSystem<br/>Cache Coordination"]
        LLC["Cache (L3)<br/>Last Level Cache"]
    end
    
    subgraph CoreArray["Core Array"]
        Core0["Core[0]<br/>ID: 0"]
        Core1["Core[1]<br/>ID: 1"]
        CoreN["Core[N]<br/>ID: N"]
    end
    
    subgraph CoreComponents["Per-Core Components"]
        L1Cache["Cache (L1)<br/>First Level"]
        L2Cache["Cache (L2)<br/>Second Level"]
        Window["Window<br/>Instruction Buffer"]
        Trace["Trace<br/>Instruction Stream"]
    end
    
    subgraph MemoryInterface["Memory Interface"]
        SendMemory["send_memory<br/>Function Callback"]
        RequestQueue["Request Processing"]
        MemoryBase["MemoryBase<br/>Memory System"]
    end
    
    Processor --> Core0
    Processor --> Core1
    Processor --> CoreN
    Processor --> CacheSystem
    Processor --> LLC
    
    Core0 --> L1Cache
    Core0 --> L2Cache
    Core0 --> Window
    Core0 --> Trace
    
    L1Cache --> L2Cache
    L2Cache --> LLC
    LLC --> SendMemory
    
    SendMemory --> RequestQueue
    RequestQueue --> MemoryBase
```
Sources: [src/Processor.h:59-147](), [src/Processor.cpp:7-51]()

## Core Simulation Model

Each `Core` represents an individual CPU core with out-of-order execution capabilities modeled through an instruction window. The core processes instructions from trace files and generates memory requests.

### Core Execution Flow

```mermaid
graph TD
    subgraph TraceProcessing["Trace Processing"]
        TraceFile["Trace File<br/>Input Stream"]
        GetRequest["get_unfiltered_request()<br/>get_filtered_request()"]
        ParseInst["Parse Instruction<br/>bubble_cnt, req_addr, req_type"]
    end
    
    subgraph InstructionWindow["Instruction Window"]
        WindowCheck["window.is_full()<br/>Check Capacity"]
        WindowInsert["window.insert()<br/>Add Instruction"]
        WindowRetire["window.retire()<br/>Complete Instructions"]
    end
    
    subgraph MemoryRequests["Memory Request Generation"]
        CreateRequest["Request(req_addr, req_type, callback, id)"]
        SendRequest["send(req)<br/>To Cache Hierarchy"]
        Callback["receive(Request& req)<br/>Completion Handler"]
    end
    
    subgraph Statistics["Core Statistics"]
        CPUInst["cpu_inst<br/>Instruction Count"]
        MemoryAccessCycles["memory_access_cycles<br/>Memory Latency"]
        RecordCycs["record_cycs<br/>Cycle Count"]
    end
    
    TraceFile --> GetRequest
    GetRequest --> ParseInst
    ParseInst --> WindowCheck
    WindowCheck --> WindowInsert
    WindowInsert --> CreateRequest
    CreateRequest --> SendRequest
    SendRequest --> Callback
    Callback --> WindowRetire
    WindowRetire --> CPUInst
    Callback --> MemoryAccessCycles
```
Sources: [src/Processor.cpp:139-290](), [src/Processor.h:59-114]()

## Trace-Driven Execution

The processor simulation operates in trace-driven mode, reading instruction traces that specify memory access patterns and non-memory instruction counts (bubbles).

### Trace Formats

The `Trace` class supports multiple trace formats:

| Method | Format | Description |
|--------|--------|-------------|
| `get_unfiltered_request()` | `[bubbles] [address] [R/W]` | Raw memory access with read/write type |
| `get_filtered_request()` | `[bubbles] [read_addr] [write_addr]` | Read with optional write-back address |
| `get_dramtrace_request()` | `[address_hex] [R/W]` | DRAM-only trace format |

The trace system automatically restarts from the beginning when `expected_limit_insts` is configured, allowing precise control over simulation length.

Sources: [src/Processor.cpp:377-473](), [src/Processor.h:19-35]()

## Cache Hierarchy Integration

The processor simulation integrates with a configurable cache hierarchy through the `CacheSystem` class. Cores can operate in different cache configurations:

### Cache Configuration Modes

```mermaid
graph LR
    subgraph NoCache["No Cache Mode"]
        CoreNone["Core"] --> MemoryDirect["Memory<br/>Direct Access"]
    end
    
    subgraph CoreCacheOnly["Core Cache Only"]
        CoreL1L2["Core"] --> L1["L1 Cache"] --> L2["L2 Cache"] --> MemoryL2["Memory"]
    end
    
    subgraph FullHierarchy["Full Cache Hierarchy"]
        CoreFull["Core"] --> L1Full["L1 Cache"] --> L2Full["L2 Cache"] --> L3["L3 Cache (LLC)"] --> MemoryFull["Memory"]
    end
```
Sources: [src/Processor.cpp:27-39](), [src/Processor.cpp:150-169]()

The cache configuration is determined by configuration flags:
- `no_core_caches`: Disables L1/L2 caches
- `no_shared_cache`: Disables L3 cache

## Multi-Core Support

The `Processor` class manages multiple cores through a vector of `Core` instances, each with independent execution contexts and statistics tracking.

### Multi-Core Coordination

| Component | Responsibility |
|-----------|----------------|
| `Processor::cores` | Vector of core instances |
| `Processor::ipcs` | Per-core IPC tracking |
| `Processor::early_exit` | Exit on first core completion |
| `Cache llc` | Shared L3 cache across cores |

The processor coordinates core execution through:
- **Tick Synchronization**: All cores advance on each `Processor::tick()`
- **Statistics Aggregation**: IPC and instruction counts collected across cores
- **Completion Detection**: Simulation ends when all cores finish (or first core if `early_exit`)

Sources: [src/Processor.cpp:53-84](), [src/Processor.cpp:85-117]()

## Statistics and Performance Metrics

The processor simulation collects comprehensive performance statistics:

### Core-Level Statistics

| Statistic | Description |
|-----------|-------------|
| `cpu_instructions_core_X` | Instructions issued per core |
| `memory_access_cycles_core_X` | Memory access latency per core |
| `record_cycs_core_X` | Cycles at instruction limit |
| `record_insts_core_X` | Instructions at cycle record point |

### Processor-Level Statistics

| Statistic | Description |
|-----------|-------------|
| `cpu_cycles` | Total processor cycles |
| IPC calculation | Instructions per cycle per core |

The statistics support weighted speedup calculations through the `expected_limit_insts` mechanism, enabling precise performance comparisons.

Sources: [src/Processor.cpp:45-50](), [src/Processor.cpp:181-201](), [src/Processor.cpp:205-209]()

---

