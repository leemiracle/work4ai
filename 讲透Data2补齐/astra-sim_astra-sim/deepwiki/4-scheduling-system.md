<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 4 Scheduling System · fetched 2026-11-22 -->

# Scheduling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/CSVWriter.cc](astra-sim/system/CSVWriter.cc)
- [astra-sim/system/QueueLevelHandler.cc](astra-sim/system/QueueLevelHandler.cc)
- [astra-sim/system/QueueLevelHandler.hh](astra-sim/system/QueueLevelHandler.hh)
- [astra-sim/system/QueueLevels.cc](astra-sim/system/QueueLevels.cc)
- [astra-sim/system/QueueLevels.hh](astra-sim/system/QueueLevels.hh)
- [astra-sim/system/Sys.cc](astra-sim/system/Sys.cc)
- [astra-sim/system/Sys.hh](astra-sim/system/Sys.hh)
- [astra-sim/system/Usage.cc](astra-sim/system/Usage.cc)
- [astra-sim/system/Usage.hh](astra-sim/system/Usage.hh)
- [astra-sim/system/UsageTracker.cc](astra-sim/system/UsageTracker.cc)
- [astra-sim/system/UsageTracker.hh](astra-sim/system/UsageTracker.hh)
- [astra-sim/system/WorkloadLayerHandlerData.hh](astra-sim/system/WorkloadLayerHandlerData.hh)
- [astra-sim/system/scheduling/OfflineGreedy.cc](astra-sim/system/scheduling/OfflineGreedy.cc)
- [astra-sim/system/scheduling/OfflineGreedy.hh](astra-sim/system/scheduling/OfflineGreedy.hh)

</details>



The ASTRA-sim Scheduling System implements a multi-level scheduling architecture that controls when and how collective communication operations execute. The system operates at three distinct levels:

1.  **Ready List Scheduling**: Determines when streams move from `ready_list` to `active_Streams` based on `SchedulingPolicy` (FIFO/LIFO/EXPLICIT).
2.  **Per-Queue Scheduling**: Controls concurrent stream execution within each network queue via `SchedulerUnit`.
3.  **Inter-Dimension Scheduling**: Determines the order in which network dimensions are traversed during multi-dimensional collectives (e.g., `OfflineGreedy`).

This hierarchical approach enables fine-grained control over resource utilization across multiple network dimensions while respecting system-wide and per-queue concurrency limits.

## System Architecture

The scheduling system's core components are distributed across `Sys`, `SchedulerUnit`, `QueueLevels`, and `OfflineGreedy`. Each component manages a different aspect of stream scheduling and execution.

### Scheduling Component Interaction
Title: Scheduling System Components and Data Flow
```mermaid
graph TB
    subgraph "Sys [astra-sim/system/Sys.hh]"
        READY["ready_list<br/>list&lt;BaseStream*&gt;"]
        ACTIVE["active_Streams<br/>map&lt;int, list&lt;BaseStream*&gt;&gt;"]
        PRIORITY["stream_priorities<br/>map&lt;int, list&lt;int&gt;&gt;"]
        SCHED_POL["scheduling_policy<br/>FIFO/LIFO/EXPLICIT"]
    end
    
    subgraph "SchedulerUnit [astra-sim/system/Sys.hh]"
        MAX_RUN["max_running_streams"]
        READY_THRESH["ready_list_threshold"]
        QUEUE_THRESH["queue_threshold"]
        RUNNING["running_streams<br/>map&lt;int, int&gt;"]
    end
    
    subgraph "OfflineGreedy [astra-sim/system/scheduling/OfflineGreedy.hh]"
        DIM_TIME["dim_elapsed_time<br/>vector&lt;DimElapsedTime&gt;"]
        CHUNK_MAP["chunk_schedule<br/>static map"]
    end
    
    subgraph "QueueLevels [astra-sim/system/QueueLevels.hh]"
        QUEUE_SEL["get_next_queue_at_level()"]
    end
    
    READY -->|"schedule()"| ACTIVE
    ACTIVE -->|"init()"| RUNNING
    SCHED_POL -->|"controls"| READY
    MAX_RUN -->|"limits"| READY
    READY_THRESH -->|"triggers"| READY
    QUEUE_THRESH -->|"limits"| RUNNING
    DIM_TIME -->|"orders"| CHUNK_MAP
```
Sources: [astra-sim/system/Sys.hh:288-318](), [astra-sim/system/Sys.hh:35-61](), [astra-sim/system/scheduling/OfflineGreedy.hh:16-46]()

## Scheduling Policies

ASTRA-sim implements scheduling policies at multiple levels, each controlling different aspects of stream execution.

### Level 1: Ready List Scheduling (`SchedulingPolicy`)

The `scheduling_policy` field in `Sys` controls how streams are selected from `ready_list` and moved to `active_Streams`:

| Policy | Description | Implementation in `Sys::schedule()` |
| :--- | :--- | :--- |
| `FIFO` | First-In-First-Out | Streams scheduled from `ready_list.begin()` |
| `LIFO` | Last-In-First-Out | Streams scheduled from `ready_list.end()` |
| `EXPLICIT` | Priority-based | Streams sorted by priority before scheduling |
| `None` | No specific policy | Default to FIFO behavior |

Configured via `"scheduling-policy"` field in system configuration JSON.

### Level 2: Intra-Dimension Scheduling

Controls stream ordering within a single network dimension. Currently, the primary mechanism is the `queue_threshold` parameter in `SchedulerUnit`, which limits concurrent streams per queue [astra-sim/system/Sys.cc:53-53](). Queue selection within a dimension is handled by `QueueLevels::get_next_queue_at_level()` [astra-sim/system/QueueLevels.cc:34-37]().

### Level 3: Inter-Dimension Scheduling (`InterDimensionScheduling`)

Determines the order in which network dimensions are traversed during multi-dimensional collective operations:

| Policy | Description | Use Case |
| :--- | :--- | :--- |
| `Ascending` | Traverse dimensions 0→N | Default for most collectives |
| `OnlineGreedy` | Dynamic per-stream selection | Adaptive load balancing |
| `RoundRobin` | Round-robin dimension rotation | Fair dimension access |
| `OfflineGreedy` | Pre-computed optimal order | Static load balancing with fixed chunks |
| `OfflineGreedyFlex` | Dynamic chunk size adjustment | Adaptive load balancing with variable chunks |

The `inter_dimension_scheduling` field in `Sys` is set during initialization and affects how `generate_collective()` creates collective phases [astra-sim/system/Sys.cc:746-752]().

Sources: [astra-sim/system/Sys.hh:292-294](), [astra-sim/system/Sys.cc:325-336](), [astra-sim/system/QueueLevels.cc:34-37](), [astra-sim/system/scheduling/OfflineGreedy.cc:87-93]()

## SchedulerUnit: Per-Queue Stream Management

The `SchedulerUnit` class manages concurrent stream execution within individual network queues. It enforces per-queue concurrency limits and tracks dimension-level performance metrics.

### SchedulerUnit Class Structure
Title: SchedulerUnit and Sys Relationship
```mermaid
classDiagram
    class SchedulerUnit {
        +Sys* sys
        +int max_running_streams
        +int ready_list_threshold
        +int queue_threshold
        +map~int,int~ running_streams
        +map~int,list~BaseStream*~::iterator~ stream_pointer
        +vector~Tick~ latency_per_dimension
        +vector~double~ total_chunks_per_dimension
        +vector~uint64_t~ total_active_chunks_per_dimension
        +map~int,int~ queue_id_to_dimension
        +vector~UsageTracker~ usage
        +notify_stream_added(int vnet)
        +notify_stream_added_into_ready_list()
        +notify_stream_removed(int vnet, Tick running_time)
        +get_average_latency_per_dimension()
    }
    
    class Sys {
        +list~BaseStream*~ ready_list
        +map~int,list~BaseStream*~~ active_Streams
        +int first_phase_streams
        +int total_running_streams
    }
    
    SchedulerUnit --> Sys : manages
```
Sources: [astra-sim/system/Sys.hh:38-61](), [astra-sim/system/Sys.cc:45-128]()

### Threshold Parameters

| Parameter | Type | Purpose | Configured in Constructor |
| :--- | :--- | :--- | :--- |
| `max_running_streams` | `int` | Global limit on concurrent streams across all queues | `max_running` [astra-sim/system/Sys.cc:51-51]() |
| `ready_list_threshold` | `int` | Maximum streams in `ready_list` before scheduling triggered | `active_first_phase` [astra-sim/system/Sys.cc:52-52]() |
| `queue_threshold` | `int` | Maximum concurrent streams per queue | `concurrent_streams` [astra-sim/system/Sys.cc:53-53]() |

The `SchedulerUnit` is constructed in `Sys::Sys()` [astra-sim/system/Sys.cc:234-235]().

### Stream Lifecycle Management

*   **`notify_stream_added(int vnet)`**: Called when a stream is added to `active_Streams[vnet]`. Initializes up to `queue_threshold` streams from the queue by calling `stream->init()` [astra-sim/system/Sys.cc:74-87]().
*   **`notify_stream_added_into_ready_list()`**: Called when a stream is added to `ready_list`. Triggers `Sys::schedule()` if thresholds allow [astra-sim/system/Sys.cc:89-99]().
*   **`notify_stream_removed(int vnet, Tick running_time)`**: Called when a stream completes. Updates statistics (`latency_per_dimension`, `total_chunks_per_dimension`), decrements `running_streams[vnet]`, and may schedule additional streams from the queue or ready list [astra-sim/system/Sys.cc:101-128]().

Sources: [astra-sim/system/Sys.hh:38-61](), [astra-sim/system/Sys.cc:45-128](), [astra-sim/system/Sys.cc:234-235]()

## OfflineGreedy: Inter-Dimension Load Balancing

The `OfflineGreedy` class implements dimension ordering and chunk sizing for multi-dimensional collectives to balance load across network dimensions.

### Architecture and Global Coordination
Title: OfflineGreedy Load Balancing Logic
```mermaid
graph TB
    subgraph "OfflineGreedy Instance [astra-sim/system/scheduling/OfflineGreedy.cc]"
        DIM_TIME["dim_elapsed_time<br/>vector&lt;DimElapsedTime&gt;<br/>(per-instance state)"]
        DIM_BW["dim_BW<br/>vector&lt;double&gt;<br/>(from AstraNetworkAPI)"]
        DIM_SIZE["dim_size<br/>vector&lt;int&gt;<br/>(from physical_dims)"]
    end
    
    subgraph "Global Static Maps (Rank 0 Only)"
        CHUNK_SCHED["chunk_schedule<br/>static map&lt;chunk_id, vector&lt;int&gt;&gt;"]
        SCHED_CONSUMER["schedule_consumer<br/>static map&lt;chunk_id, int&gt;"]
        GLOBAL_CHUNK["global_chunk_size<br/>static map&lt;chunk_id, uint64_t&gt;"]
    end
    
    DIM_TIME -->|"sorted by elapsed_time"| CHUNK_SCHED
    DIM_BW -->|"used in chunk size calc"| GLOBAL_CHUNK
    DIM_SIZE -->|"used in chunk size calc"| GLOBAL_CHUNK
    
    CHUNK_SCHED -->|"dimension order"| SCHED_CONSUMER
    SCHED_CONSUMER -->|"ref count across ranks"| CHUNK_SCHED
```
Sources: [astra-sim/system/scheduling/OfflineGreedy.hh:16-46](), [astra-sim/system/scheduling/OfflineGreedy.cc:17-19]()

The `OfflineGreedy` uses static maps to ensure all ranks use the same chunk schedule. Only rank 0 computes the schedule; other ranks retrieve it from the static maps [astra-sim/system/scheduling/OfflineGreedy.cc:94-112]().

### Load Balancing Algorithm

The `get_chunk_scheduling()` method implements the core scheduling logic [astra-sim/system/scheduling/OfflineGreedy.cc:87-332]():

1.  **Sort Dimensions by Load**: Dimensions are sorted by `elapsed_time` [astra-sim/system/scheduling/OfflineGreedy.cc:116-119]().
2.  **Calculate Chunk Size (OfflineGreedyFlex)**: Computes a chunk size that equalizes load between dimensions based on bandwidth and topology [astra-sim/system/scheduling/OfflineGreedy.cc:135-158]().
3.  **Update Load Tracking**: After determining the order, it updates `elapsed_time` for the chosen dimensions to reflect the added load.

### Chunk Size Calculation

The `get_chunk_size_from_elapsed_time()` method converts elapsed time difference to data size [astra-sim/system/scheduling/OfflineGreedy.cc:63-78]():

*   **For Reduce-Scatter**: `result = ((elapsed_time * (dim_BW[dim] / dim_BW[0])) / (((double)(dim_size[dim] - 1)) / (dim_size[dim]))) * 1048576` [astra-sim/system/scheduling/OfflineGreedy.cc:66-71]().
*   **For All-Gather**: `result = ((elapsed_time * (dim_BW[dim] / dim_BW[0])) / (((double)(dim_size[dim] - 1)) / (1))) * 1048576` [astra-sim/system/scheduling/OfflineGreedy.cc:72-77]().

Sources: [astra-sim/system/scheduling/OfflineGreedy.cc:63-78](), [astra-sim/system/scheduling/OfflineGreedy.cc:87-128](), [astra-sim/system/scheduling/OfflineGreedy.cc:17-19]()

## Queue Allocation and Management

The scheduling system partitions the network into queues based on physical dimensions. Each dimension has a set number of queues, and streams are assigned to these based on their collective phases.

### Queue Initialization

During `Sys` construction, queues are mapped to dimensions [astra-sim/system/Sys.cc:58-71](). The `SchedulerUnit` maintains this mapping in `queue_id_to_dimension`.

### Queue Selection via QueueLevels

The `QueueLevels` class manages multiple `QueueLevelHandler` instances to distribute streams across available virtual networks (VNETs) [astra-sim/system/QueueLevels.hh:17-32]().

| Method | Purpose | Implementation |
| :--- | :--- | :--- |
| `get_next_queue_id()` | Round-robin VNET selection | `allocator++ % queues.size()` [astra-sim/system/QueueLevelHandler.cc:24-40]() |
| `get_next_queue_id_first()` | Select from first half of queues | `first_allocator++` [astra-sim/system/QueueLevelHandler.cc:42-54]() |
| `get_next_queue_id_last()` | Select from second half of queues | `last_allocator++` [astra-sim/system/QueueLevelHandler.cc:56-68]() |

Sources: [astra-sim/system/QueueLevels.cc:34-47](), [astra-sim/system/QueueLevelHandler.cc:24-68](), [astra-sim/system/Sys.cc:58-71]()

## Performance Tracking and Usage

The system tracks resource utilization via the `UsageTracker` and `Usage` classes.

### Metric Updates

*   **Utilization**: When the first chunk becomes active in a dimension, `increase_usage()` is called [astra-sim/system/Sys.cc:74-78](). When the last chunk completes, `decrease_usage()` is called [astra-sim/system/Sys.cc:101-105]().
*   **Usage Tracking**: The `UsageTracker` records levels and timestamps [astra-sim/system/UsageTracker.cc:18-34]().
*   **Reporting**: Results can be reported as percentages over specific cycle intervals [astra-sim/system/UsageTracker.cc:55-85]().

Sources: [astra-sim/system/UsageTracker.cc:12-85](), [astra-sim/system/Usage.cc:10-14](), [astra-sim/system/Sys.cc:74-87](), [astra-sim/system/Sys.cc:101-128]()

---

