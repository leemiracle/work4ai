<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 5 Statistics and Observability · fetched 2026-11-22 -->

# Statistics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/CSVWriter.hh](astra-sim/system/CSVWriter.hh)
- [astra-sim/system/CollectivePlan.cc](astra-sim/system/CollectivePlan.cc)
- [astra-sim/system/NetworkStat.hh](astra-sim/system/NetworkStat.hh)
- [astra-sim/system/SharedBusStat.hh](astra-sim/system/SharedBusStat.hh)
- [astra-sim/system/StreamStat.hh](astra-sim/system/StreamStat.hh)
- [astra-sim/system/Usage.cc](astra-sim/system/Usage.cc)
- [astra-sim/system/Usage.hh](astra-sim/system/Usage.hh)
- [astra-sim/system/UsageTracker.cc](astra-sim/system/UsageTracker.cc)
- [astra-sim/system/UsageTracker.hh](astra-sim/system/UsageTracker.hh)
- [astra-sim/workload/LocalMemUsageTracker.cc](astra-sim/workload/LocalMemUsageTracker.cc)
- [astra-sim/workload/LocalMemUsageTracker.hh](astra-sim/workload/LocalMemUsageTracker.hh)
- [astra-sim/workload/Statistics.cc](astra-sim/workload/Statistics.cc)
- [astra-sim/workload/Statistics.hh](astra-sim/workload/Statistics.hh)
- [examples/system/native_collectives/Ring_4chunks.json](examples/system/native_collectives/Ring_4chunks.json)

</details>



## Purpose and Scope

This document describes ASTRA-sim's statistics collection and observability infrastructure, which captures execution metrics, performance characteristics, and memory usage patterns during simulation. The statistics system provides per-operation timing, roofline analysis, compute-communication overlap quantification, and memory usage tracking with visualization outputs.

For information about the workload execution model that generates these statistics, see [Workload Layer](). For scheduling metrics and policies, see [Scheduling System]().

---

## Statistics System Architecture

ASTRA-sim's observability infrastructure consists of two primary subsystems: the `Statistics` class for operation timing and performance metrics, and the `LocalMemUsageTracker` for memory usage monitoring. Both systems operate in parallel during simulation, collecting data that is post-processed and reported at completion.

```mermaid
graph TB
    subgraph "Workload Execution"
        Node["ETFeederNode<br/>COMP/COMM/MEM nodes"]
        Workload["Workload::fire()<br/>Workload::call()"]
    end
    
    subgraph "Statistics Collection"
        Stats["Statistics<br/>(Statistics.hh:20)"]
        RecordStart["record_start()<br/>(Statistics.cc:29-36)"]
        RecordEnd["record_end()<br/>(Statistics.cc:38-42)"]
        OpStats["OperatorStatistics<br/>per NodeId<br/>(Statistics.hh:22-66)"]
    end
    
    subgraph "Memory Tracking"
        MemTracker["LocalMemUsageTracker<br/>(LocalMemUsageTracker.hh:28)"]
        RecordMemStart["recordStart()<br/>(LocalMemUsageTracker.cc:152-159)"]
        RecordMemEnd["recordEnd()<br/>(LocalMemUsageTracker.cc:161-175)"]
        RecordReads["recordReads()<br/>(LocalMemUsageTracker.cc:42-99)"]
        RecordWrites["recordWrites()<br/>(LocalMemUsageTracker.cc:101-150)"]
    end
    
    subgraph "Post-Processing"
        PostProcess["post_processing()<br/>(Statistics.cc:268-291)"]
        ExtractType["extract_type_time()<br/>(Statistics.cc:77-89)"]
        ExtractOverlap["extract_comp_comm_overlap()<br/>(Statistics.cc:91-116)"]
        ExtractUtil["extract_utilizations()<br/>(Statistics.cc:222-266)"]
        BuildTimeline["buildMemoryTimeline()<br/>(LocalMemUsageTracker.cc:263-334)"]
    end
    
    subgraph "Output"
        Report["report()<br/>(Statistics.cc:144-220)"]
        DumpTrace["dumpMemoryTrace()<br/>(LocalMemUsageTracker.cc:248-261)"]
    end
    
    Node --> Workload
    Workload --> RecordStart
    Workload --> RecordEnd
    RecordStart --> OpStats
    RecordEnd --> OpStats
    OpStats --> Stats
    
    Workload --> RecordMemStart
    Workload --> RecordMemEnd
    RecordMemEnd --> RecordReads
    RecordMemEnd --> RecordWrites
    RecordReads --> MemTracker
    RecordWrites --> MemTracker
    
    Stats --> PostProcess
    PostProcess --> ExtractType
    PostProcess --> ExtractOverlap
    PostProcess --> ExtractUtil
    
    MemTracker --> BuildTimeline
    
    PostProcess --> Report
    BuildTimeline --> DumpTrace
```

**Sources:** [astra-sim/workload/Statistics.hh:20-110](), [astra-sim/workload/Statistics.cc:29-291](), [astra-sim/workload/LocalMemUsageTracker.hh:28-56](), [astra-sim/workload/LocalMemUsageTracker.cc:42-502]()

---

## Per-Operation Statistics Collection

### OperatorStatistics Structure

The `OperatorStatistics` class stores detailed metrics for individual operations in the execution trace. Each operation is classified by type and tracked from start to completion.

| Field | Type | Description |
|-------|------|-------------|
| `node_id` | `NodeId (uint64_t)` | Unique identifier from Chakra trace |
| `start_time` | `Tick` | Simulation tick when operation started |
| `end_time` | `Tick` | Simulation tick when operation completed |
| `type` | `OperatorType` | Classification: CPU, GPU, COMM, REMOTE_MEM, REPLAY, INVALID |
| `memory_utilization` | `optional<double>` | Memory subsystem utilization (roofline) |
| `compute_utilization` | `optional<double>` | Compute subsystem utilization (roofline) |
| `operation_intensity` | `optional<double>` | FLOPs per byte ratio (roofline) |
| `is_memory_bound` | `optional<bool>` | Whether operation is memory-bound (roofline) |
| `comm_size` | `optional<uint64_t>` | Communication data size in bytes |
| `network_bandwidth` | `optional<double>` | Achieved bandwidth in bytes/ns |

**Sources:** [astra-sim/workload/Statistics.hh:22-66]()

### Operation Type Classification

The system maps Chakra node types to internal statistics types during recording:

```mermaid
graph LR
    subgraph "Chakra Node Types"
        CompNode["COMP_NODE"]
        MemLoad["MEM_LOAD_NODE"]
        MemStore["MEM_STORE_NODE"]
        CommColl["COMM_COLL_NODE"]
        CommSend["COMM_SEND_NODE"]
        CommRecv["COMM_RECV_NODE"]
    end
    
    subgraph "OperatorStatistics::OperatorType"
        CPU["CPU"]
        GPU["GPU"]
        RemoteMem["REMOTE_MEM"]
        Comm["COMM"]
    end
    
    CompNode -->|"is_cpu_op() == true"| CPU
    CompNode -->|"is_cpu_op() == false"| GPU
    MemLoad --> RemoteMem
    MemStore --> RemoteMem
    CommColl --> Comm
    CommSend --> Comm
    CommRecv --> Comm
```

**Sources:** [astra-sim/workload/Statistics.cc:44-75]()

### Recording Mechanism

The `Statistics` class records operation lifecycles through two methods:

**`record_start(node, start_time)`** [astra-sim/workload/Statistics.cc:29-36]()
- Creates `OperatorStatistics` entry for the node ID
- Determines operator type via `get_operator_type()`
- Inserts into `start_times` multimap for temporal ordering

**`record_end(node, end_time)`** [astra-sim/workload/Statistics.cc:38-42]()
- Retrieves existing `OperatorStatistics` entry
- Updates `end_time` field
- Validates that start was previously recorded

**Sources:** [astra-sim/workload/Statistics.cc:29-42]()

---

## Time Aggregation and Interval Analysis

### Type-Based Time Extraction

The `extract_type_time()` method aggregates execution time by operator type, handling overlapping intervals correctly:

```mermaid
graph TB
    subgraph "Input: Per-Node Statistics"
        OpStats1["Node 1: GPU<br/>[100, 200]"]
        OpStats2["Node 2: GPU<br/>[150, 250]"]
        OpStats3["Node 3: COMM<br/>[120, 180]"]
    end
    
    subgraph "Grouping by Type"
        GPUIntervals["GPU intervals:<br/>[100,200], [150,250]"]
        COMMIntervals["COMM intervals:<br/>[120,180]"]
    end
    
    subgraph "Interval Merging"
        MergeFunc["_calculateTotalRuntimeFromIntervals()<br/>(Statistics.cc:118-142)"]
        SortedGPU["Sorted: [100,200], [150,250]"]
        MergedGPU["Merged: [100,250]<br/>Total: 150 ticks"]
    end
    
    subgraph "Output: type_time map"
        TypeTime["type_time[GPU] = 150<br/>type_time[COMM] = 60"]
    end
    
    OpStats1 --> GPUIntervals
    OpStats2 --> GPUIntervals
    OpStats3 --> COMMIntervals
    
    GPUIntervals --> MergeFunc
    COMMIntervals --> MergeFunc
    
    MergeFunc --> SortedGPU
    SortedGPU --> MergedGPU
    MergedGPU --> TypeTime
```

The interval merging algorithm [astra-sim/workload/Statistics.cc:118-142]():
1. Sorts intervals by start time
2. Iterates through sorted intervals
3. Merges overlapping intervals: if `start <= merged_end`, extend `merged_end`
4. Otherwise, adds completed interval to total and starts new interval
5. Returns total runtime excluding overlaps

**Sources:** [astra-sim/workload/Statistics.cc:77-142]()

### Compute-Communication Overlap Calculation

The `extract_comp_comm_overlap()` method quantifies parallelism between computation and communication:

```
overlap = type_time[GPU] + type_time[COMM] - wall_time
```

**Interpretation:**
- **overlap = 0**: No parallelism, operations are sequential
- **overlap > 0**: Operations overlapped in time
- Higher values indicate better parallelism

**Constraints:**
- Only calculated when both GPU and COMM operations exist [astra-sim/workload/Statistics.cc:107-110]()
- Requires merged intervals (type_time must be extracted first) [astra-sim/workload/Statistics.cc:111-115]()

**Sources:** [astra-sim/workload/Statistics.cc:91-116]()

---

## Roofline Modeling and Utilization Metrics

When `roofline-enabled` is set in the system configuration [examples/system/native_collectives/Ring_4chunks.json:21](), ASTRA-sim collects detailed utilization metrics for compute operations.

### Configuration

```json
{
    "roofline-enabled": 1,
    "peak-perf": 900
}
```

**Sources:** [examples/system/native_collectives/Ring_4chunks.json:21-22]()

### Metrics Collected

The `extract_utilizations()` method [astra-sim/workload/Statistics.cc:222-266]() computes weighted averages across all compute operations:

| Metric | Formula | Description |
|--------|---------|-------------|
| `compute_bound_percentage_` | `sum(duration where !is_memory_bound) / total_compute_time` | Fraction of compute time that is compute-bound |
| `average_compute_utilization_` | `sum(compute_utilization * duration) / total_compute_time` | Time-weighted average compute utilization |
| `average_memory_utilization_` | `sum(memory_utilization * duration) / total_compute_time` | Time-weighted average memory utilization |
| `average_operation_intensity_` | `sum(operation_intensity * duration) / total_compute_time` | Time-weighted average FLOPs/byte ratio |

The algorithm iterates through all CPU and GPU operations, accumulating weighted values and dividing by total compute time to produce averages that reflect the temporal distribution of workload characteristics.

**Sources:** [astra-sim/workload/Statistics.cc:222-266]()

---

## Memory Usage Tracking

The `LocalMemUsageTracker` class monitors tensor lifetimes and memory occupancy throughout simulation, providing detailed visibility into memory allocation patterns.

### Tensor Activity Recording

```mermaid
graph TB
    subgraph "Recording Phase"
        NodeStart["recordStart(node, tick)<br/>(LocalMemUsageTracker.cc:152-159)"]
        NodeEnd["recordEnd(node, tick)<br/>(LocalMemUsageTracker.cc:161-175)"]
        StartMap["activityStartTime[node_id] = tick"]
    end
    
    subgraph "Attribute Parsing"
        ParseInputs["Parse 'inputs' attribute<br/>(LocalMemUsageTracker.cc:42-99)"]
        ParseOutputs["Parse 'outputs' attribute<br/>(LocalMemUsageTracker.cc:101-150)"]
        ParseIOInfos["parseIOInfos()<br/>Extract tensor_name, size pairs<br/>(LocalMemUsageTracker.cc:25-40)"]
    end
    
    subgraph "Activity Storage"
        MemReads["memReads[tensor_name]<br/>vector of MemActivity"]
        MemWrites["memWrites[tensor_name]<br/>MemActivity (single write)"]
        TensorSize["tensorSize[tensor_name]<br/>uint64_t bytes"]
    end
    
    NodeStart --> StartMap
    NodeEnd --> ParseInputs
    NodeEnd --> ParseOutputs
    
    ParseInputs --> ParseIOInfos
    ParseOutputs --> ParseIOInfos
    
    ParseIOInfos --> MemReads
    ParseIOInfos --> MemWrites
    ParseIOInfos --> TensorSize
```

**Key Data Structures:**

| Structure | Type | Purpose |
|-----------|------|---------|
| `memReads` | `unordered_map<TensorId, vector<MemActivity>>` | All read accesses per tensor |
| `memWrites` | `unordered_map<TensorId, MemActivity>` | Single write per tensor (creation) |
| `tensorSize` | `unordered_map<TensorId, uint64_t>` | Size in bytes per tensor |
| `activityStartTime` | `unordered_map<uint64_t, Tick>` | Node start times for duration calculation |

**Sources:** [astra-sim/workload/LocalMemUsageTracker.hh:48-55](), [astra-sim/workload/LocalMemUsageTracker.cc:25-175]()

### Memory Timeline Construction

The `buildMemoryTimeline()` method [astra-sim/workload/LocalMemUsageTracker.cc:263-334]() constructs a timeline showing memory occupancy over simulation time:

**Algorithm:**
1. Collect all tensor write start times and last read end times [astra-sim/workload/LocalMemUsageTracker.cc:270-290]()
2. Create tick-ordered timeline of memory state changes [astra-sim/workload/LocalMemUsageTracker.cc:292-298]()
3. For each tick, compute memory contents as set of live tensors [astra-sim/workload/LocalMemUsageTracker.cc:300-310]()
4. Calculate total memory usage in bytes [astra-sim/workload/LocalMemUsageTracker.cc:312-320]()
5. Generate JSON counter events for Perfetto visualization [astra-sim/workload/LocalMemUsageTracker.cc:322-332]()

**Memory Lifetime Definition:**
- **Start:** Tensor write start time (creation)
- **End:** Last read end time (final usage)
- **Live Tensors:** Set of tensors between their start and end times

**Output:** `memoryUsage` map from `Tick` to `uint64_t` (bytes occupied) [astra-sim/workload/LocalMemUsageTracker.hh:54]()

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:263-334]()

### Tensor Lifetime Heatmap

The `buildTensorLifetimeHeatmap()` method [astra-sim/workload/LocalMemUsageTracker.cc:336-467]() generates a visualization showing tensor lifetimes ordered by duration:

**Visualization Strategy:**
- Tensors sorted by lifetime duration (longest first) [astra-sim/workload/LocalMemUsageTracker.cc:342-355]()
- Y-axis position determined by relative lifetime length [astra-sim/workload/LocalMemUsageTracker.cc:357-365]()
- Color intensity indicates tensor size [astra-sim/workload/LocalMemUsageTracker.cc:367-375]()
- Each tensor displayed as duration slice with metadata [astra-sim/workload/LocalMemUsageTracker.cc:377-400]()

**Perfetto JSON Structure:**
```json
{
  "name": "tensor_name (size MB)",
  "cat": "tensorHeatmap",
  "ph": "X",
  "ts": 0.001 * start_tick,
  "dur": 0.001 * duration,
  "pid": sysId + 3000000,
  "tid": heap_position,
  "args": {
    "tensor_name": "...",
    "size_bytes": 123456
  }
}
```

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:336-467]()

---

## Post-Processing and Reporting

### Post-Processing Pipeline

The `post_processing()` method [astra-sim/workload/Statistics.cc:268-291]() orchestrates all analysis after simulation completes:

```mermaid
graph LR
    Start["post_processing()"] --> CalcWall["Calculate wall_time<br/>max of all end_times"]
    CalcWall --> ExtractType["extract_type_time()"]
    ExtractType --> CheckRoof{"roofline_enabled?"}
    CheckRoof -->|Yes| ExtractUtil["extract_utilizations()"]
    CheckRoof -->|No| ExtractOverlap["extract_comp_comm_overlap()"]
    ExtractUtil --> ExtractOverlap
    ExtractOverlap --> Done["Processing complete"]
```

**Validation:** The method verifies all nodes completed by checking for `INVALID_TICK` end times, exiting with error if any operation did not finish [astra-sim/workload/Statistics.cc:275-278]().

**Sources:** [astra-sim/workload/Statistics.cc:268-291]()

### Console Reporting

The `report()` method [astra-sim/workload/Statistics.cc:144-220]() outputs statistics to the logger with structured formatting:

**Standard Output:**
```
sys[0], Wall time: 1500000
sys[0], CPU time: 200000
sys[0], GPU time: 1200000
sys[0], Comm time: 800000
sys[0], Remote mem time: 50000
sys[0], Total compute-communication overlap: 500000
```

**Roofline Output (when enabled):**
```
sys[0], Compute bound percentage: 65.432%
sys[0], Average compute utilization: 78.543%
sys[0], Average memory utilization: 45.678%
sys[0], Average operation intensity: 12.345
```

**Sources:** [astra-sim/workload/Statistics.cc:144-220]()

### JSON Trace Generation

The `dumpMemoryTrace()` method [astra-sim/workload/LocalMemUsageTracker.cc:248-261]() outputs Perfetto-compatible JSON traces:

**Trace Types Generated:**

| Category | Event Type | Purpose |
|----------|------------|---------|
| `tensorRead` | Duration (`B`/`E` phases) | Individual tensor read operations [astra-sim/workload/LocalMemUsageTracker.cc:194-211]() |
| `tensorWrite` | Duration (`B`/`E` phases) | Tensor creation/write operations [astra-sim/workload/LocalMemUsageTracker.cc:213-230]() |
| `tensorLifetime` | Duration (`B`/`E` phases) | Full tensor lifetime span [astra-sim/workload/LocalMemUsageTracker.cc:232-246]() |
| `GPU Memory` | Counter (`C` phase) | Memory usage timeline in MB [astra-sim/workload/LocalMemUsageTracker.cc:322-332]() |
| `tensorHeatmap` | Duration (`X` phase) | Sorted tensor lifetime visualization [astra-sim/workload/LocalMemUsageTracker.cc:377-400]() |

**File Output:** `{filename}.{sysId}.json` per system instance [astra-sim/workload/LocalMemUsageTracker.cc:250-255]()

**Perfetto Integration:** Traces can be opened directly in https://ui.perfetto.dev for interactive visualization with timelines, counters, and heatmaps.

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:248-261](), [astra-sim/workload/LocalMemUsageTracker.cc:177-246](), [astra-sim/workload/LocalMemUsageTracker.cc:263-334](), [astra-sim/workload/LocalMemUsageTracker.cc:336-467]()

---

## Integration with System Components

Statistics collection also interacts with lower-level system components like the memory bus and network backends.

### Usage Tracking

The `UsageTracker` class [astra-sim/system/UsageTracker.hh:18-31]() monitors the utilization of hardware resources (e.g., memory bus levels) over time.

- `increase_usage()` / `decrease_usage()`: Track transitions between utilization levels [astra-sim/system/UsageTracker.cc:18-34]().
- `report_percentage(cycles)`: Calculates the percentage of activity over a given cycle period [astra-sim/system/UsageTracker.cc:55-85]().
- `report(writer, offset)`: Writes raw usage transitions to a `CSVWriter` [astra-sim/system/UsageTracker.cc:45-53]().

### Bus and Network Stats

- `SharedBusStat`: Tracks delays (transfer and processing) for shared and memory buses [astra-sim/system/SharedBusStat.hh:13-48]().
- `NetworkStat`: Aggregates message latencies across network operations [astra-sim/system/NetworkStat.hh:15-46]().

**Sources:** [astra-sim/system/UsageTracker.cc:12-85](), [astra-sim/system/SharedBusStat.hh:13-146](), [astra-sim/system/NetworkStat.hh:15-46]()

---

## Peak Memory Calculation

The `LocalMemUsageTracker` provides methods to query peak memory usage:

**`getPeakMemUsage()`** [astra-sim/workload/LocalMemUsageTracker.cc:469-474]()
- Returns peak memory usage in bytes (uint64_t)
- Iterates through `memoryUsage` map to find maximum value

**`getPeakMemUsageFormatted()`** [astra-sim/workload/LocalMemUsageTracker.cc:476-502]()
- Returns tuple of `(value, unit)` for human-readable output
- Automatically selects appropriate unit: B, KB, MB, GB, TB
- Example: `(2.5, "GB")` for 2.5 gigabytes

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:469-502]()

---

## Key Classes and Methods Reference

### Statistics Class

| Method | Location | Purpose |
|--------|----------|---------|
| `Statistics(Workload*)` | [astra-sim/workload/Statistics.cc:12]() | Constructor, initializes with workload reference |
| `record_start(node, tick)` | [astra-sim/workload/Statistics.cc:29-36]() | Begin tracking operation |
| `record_end(node, tick)` | [astra-sim/workload/Statistics.cc:38-42]() | Complete operation tracking |
| `post_processing()` | [astra-sim/workload/Statistics.cc:268-291]() | Execute all analysis after simulation |
| `extract_type_time()` | [astra-sim/workload/Statistics.cc:77-89]() | Aggregate time by operator type |
| `extract_comp_comm_overlap()` | [astra-sim/workload/Statistics.cc:91-116]() | Calculate overlap metric |
| `extract_utilizations()` | [astra-sim/workload/Statistics.cc:222-266]() | Compute roofline metrics |
| `report()` | [astra-sim/workload/Statistics.cc:144-220]() | Output statistics to logger |

**Sources:** [astra-sim/workload/Statistics.hh:20-110](), [astra-sim/workload/Statistics.cc:1-292]()

### LocalMemUsageTracker Class

| Method | Location | Purpose |
|--------|----------|---------|
| `LocalMemUsageTracker(sysId)` | [astra-sim/workload/LocalMemUsageTracker.hh:30]() | Constructor with system ID |
| `recordStart(node, tick)` | [astra-sim/workload/LocalMemUsageTracker.cc:152-159]() | Begin tracking node execution |
| `recordEnd(node, tick)` | [astra-sim/workload/LocalMemUsageTracker.cc:161-175]() | Record tensor I/O activity |
| `recordReads(node, start, end)` | [astra-sim/workload/LocalMemUsageTracker.cc:42-99]() | Parse and record tensor reads |
| `recordWrites(node, start, end)` | [astra-sim/workload/LocalMemUsageTracker.cc:101-150]() | Parse and record tensor writes |
| `buildMemoryTimeline()` | [astra-sim/workload/LocalMemUsageTracker.cc:263-334]() | Construct memory usage timeline |
| `buildTensorLifetimeHeatmap()` | [astra-sim/workload/LocalMemUsageTracker.cc:336-467]() | Generate heatmap visualization |
| `dumpMemoryTrace(filename)` | [astra-sim/workload/LocalMemUsageTracker.cc:248-261]() | Write JSON to file |

**Sources:** [astra-sim/workload/LocalMemUsageTracker.hh:28-56](), [astra-sim/workload/LocalMemUsageTracker.cc:1-513]()

---

