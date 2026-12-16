<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page Dependency Resolution · fetched 2026-11-22 -->

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

This document details the dependency resolution mechanisms within the Trace Linking System, specifically covering how inter-thread ordering and synchronization dependencies are established when merging Chakra host and device traces. For information about loading host and device traces, see [Host and Device Trace Loading](#4.1.1). For details on GPU-CPU operation linking, see [GPU-CPU Operation Linking](#4.1.3).

The dependency resolution system addresses two critical challenges:
1. **Inter-Thread Ordering**: Establishing execution order between operator groups across different threads to reflect realistic multi-threaded execution patterns
2. **Synchronization Dependencies**: Identifying true synchronization points between CPU and GPU operations using critical path analysis

## Overview of Dependency Types

The TraceLinker resolves two distinct types of dependencies during the linking process:

| Dependency Type | Purpose | Detection Method | Scope |
|----------------|---------|------------------|-------|
| Inter-Thread Dependencies | Enforce ordering between operator groups in different threads | Gap-based group detection with threshold | Thread-to-thread within Kineto trace |
| Synchronization Dependencies | Capture true sync points (e.g., GPU kernel waits) | HTA Critical Path Analysis | CPU-GPU cross-device |

**Sources:** [src/trace_link/trace_linker.py:159-227](), [src/trace_link/trace_linker.py:266-381]()

## Dependency Resolution Workflow

```mermaid
graph TB
    subgraph "Input Data"
        KTID["kineto_tid_cpu_ops_map<br/>(CPU ops by thread)"]
        KDEV["chakra_device_trace<br/>(Kineto trace file)"]
    end
    
    subgraph "Inter-Thread Ordering"
        EIT["enforce_inter_thread_order()<br/>Line 159"]
        PTI["process_thread_inter_thread_order()<br/>Line 197"]
        FLC["find_last_cpu_node_before_timestamp()<br/>Line 228"]
        
        EIT --> PTI
        PTI --> FLC
    end
    
    subgraph "Synchronization Dependencies"
        LSD["load_sync_dependencies()<br/>Line 96"]
        ESD["enforce_sync_dep()<br/>Line 266"]
        PTS["process_thread_sync_dep()<br/>Line 307"]
        FCS["find_closest_start_kineto_op()<br/>Line 358"]
        
        LSD --> ESD
        ESD --> PTS
        PTS --> FCS
    end
    
    subgraph "External Integration"
        HTA["HTA TraceAnalysis<br/>critical_path_analysis()"]
        CPG["CPGraph<br/>critical_path_edges_set"]
        
        HTA --> CPG
    end
    
    KTID --> EIT
    KDEV --> LSD
    LSD --> HTA
    CPG --> ESD
    
    EIT --> KTID_OUT["Updated kineto_tid_cpu_ops_map<br/>with inter_thread_dep"]
    ESD --> KOPS_OUT["KinetoOperators<br/>with sync_dep list"]
    
    style EIT fill:#FFE4E1
    style ESD fill:#E6E6FA
    style HTA fill:#90EE90
```

**Diagram: Dependency Resolution Components and Data Flow**

The workflow executes in two phases: first establishing inter-thread ordering within Kineto traces, then enriching operators with synchronization dependencies identified through HTA analysis.

**Sources:** [src/trace_link/trace_linker.py:68-77](), [src/trace_link/trace_linker.py:39-94]()

## Inter-Thread Ordering

### Group Detection with Gaps

Multi-threaded Kineto traces exhibit execution patterns where threads operate in turns, creating temporal gaps. The `enforce_inter_thread_order` method identifies these gaps and establishes dependencies between operator groups across threads.

```mermaid
graph TB
    subgraph "Thread 1 Timeline"
        T1G1["Group 1<br/>ops[0-5]<br/>ts: 100-200"]
        T1GAP1["Gap > threshold<br/>(1000us)"]
        T1G2["Group 2<br/>ops[6-10]<br/>ts: 2000-2100"]
    end
    
    subgraph "Thread 2 Timeline"
        T2G1["Group 1<br/>ops[0-3]<br/>ts: 300-500"]
        T2GAP1["Gap > threshold"]
        T2G2["Group 2<br/>ops[4-7]<br/>ts: 2200-2300"]
    end
    
    T1G1 --> T1GAP1
    T1GAP1 --> T1G2
    T2G1 --> T2GAP1
    T2GAP1 --> T2G2
    
    T1G1 -->|"last_cpu_node_rf_id"| T2G2
    T2G1 -->|"last_cpu_node_rf_id"| T1G2
    
    style T1GAP1 fill:#FFE4E1
    style T2GAP1 fill:#FFE4E1
```

**Diagram: Inter-Thread Group Detection and Dependency Linking**

**Algorithm:**

1. **Gap Detection**: For each thread, operators are sorted by timestamp and examined sequentially
2. **Group Boundary Identification**: A new group starts when the gap between consecutive operators exceeds the threshold (default 1000μs)
3. **Dependency Establishment**: Each new group depends on the last CPU operator from other threads before the group's start time

**Sources:** [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:197-227]()

### Implementation: enforce_inter_thread_order

```mermaid
sequenceDiagram
    participant Main as enforce_inter_thread_order
    participant Exec as ThreadPoolExecutor
    participant Worker as process_thread_inter_thread_order
    participant Helper as find_last_cpu_node_before_timestamp
    
    Main->>Exec: Submit tasks for each thread
    loop For each tid, ops in kineto_tid_cpu_ops_map
        Exec->>Worker: process_thread_inter_thread_order(tid, ops)
        Worker->>Worker: Sort ops by timestamp
        loop For each op in sorted_ops
            Worker->>Worker: Check gap: current.ts - prev.ts - prev.dur > threshold?
            alt Gap detected (new group)
                Worker->>Helper: find_last_cpu_node_before_timestamp(ops_by_tid, tid, op.ts)
                Helper-->>Worker: last_cpu_node_rf_id
                Worker->>Worker: Set op.inter_thread_dep = last_cpu_node_rf_id
            else No gap (same group)
                Worker->>Worker: Keep previous last_cpu_node_rf_id
                Worker->>Worker: Set op.inter_thread_dep = last_cpu_node_rf_id
            end
        end
        Worker-->>Exec: Complete
    end
    Exec-->>Main: All threads processed
    Main-->>Main: Return updated kineto_tid_cpu_ops_map
```

**Diagram: Inter-Thread Ordering Execution Sequence**

The method uses parallel processing via `ThreadPoolExecutor` to handle multiple threads concurrently. Each thread is processed independently to identify gaps and establish dependencies.

**Key Parameters:**
- `threshold` (default: 1000μs): Gap duration that defines group boundaries
- `kineto_tid_cpu_ops_map`: Dictionary mapping thread IDs to lists of `KinetoOperator` objects

**Sources:** [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:197-227](), [src/trace_link/trace_linker.py:228-264]()

### Gap Detection Logic

The gap detection in `process_thread_inter_thread_order` uses the following condition:

```
gap = sorted_ops[i].timestamp - sorted_ops[i-1].timestamp - sorted_ops[i-1].inclusive_dur
if (i == 0) or (gap > threshold):
    # New group detected
    find_last_cpu_node_before_timestamp(...)
```

This calculation accounts for:
- The timestamp of the current operator
- The timestamp of the previous operator
- The execution duration of the previous operator

**Sources:** [src/trace_link/trace_linker.py:214-223]()

### Last CPU Node Lookup

```mermaid
graph LR
    subgraph "find_last_cpu_node_before_timestamp"
        Input["Parameters:<br/>ops_by_tid<br/>exclude_tid<br/>timestamp"]
        
        Loop["For each tid != exclude_tid"]
        Filter["Filter ops where:<br/>category in [cpu_op, user_annotation]<br/>op.timestamp < timestamp"]
        Select["Select op with<br/>max timestamp"]
        
        Output["Return:<br/>last_cpu_node_rf_id"]
        
        Input --> Loop
        Loop --> Filter
        Filter --> Select
        Select --> Output
    end
```

**Diagram: Last CPU Node Lookup Algorithm**

The `find_last_cpu_node_before_timestamp` method scans all threads (excluding the current thread) to find the most recent CPU operation that occurred before the specified timestamp. This establishes the cross-thread dependency.

**Sources:** [src/trace_link/trace_linker.py:228-264]()

## Synchronization Dependencies

### HTA Integration for Critical Path Analysis

The TraceLinker leverages Holistic Trace Analysis (HTA) to identify true synchronization dependencies between CPU and GPU operations. This analysis captures critical synchronization points such as GPU kernel launch dependencies and CPU-GPU coordination.

```mermaid
graph TB
    subgraph "HTA Analysis Pipeline"
        KINETO["Kineto Trace File<br/>(chakra_device_trace)"]
        TA["TraceAnalysis<br/>trace_dir, trace_files"]
        CPA["critical_path_analysis()<br/>rank, annotation, instance_id"]
        CPG["CPGraph<br/>critical_path_edges_set"]
        EVENTS["raw_events<br/>traceEvents"]
    end
    
    subgraph "Sync Dependency Extraction"
        FILTER["Filter edges:<br/>CPEdgeType.SYNC_DEPENDENCY"]
        EXTRACT["Extract start/end event IDs<br/>get_events_for_edge()"]
        MAP["Build sync_dependencies<br/>Dict[end_ext_id, List[start_ext_id]]"]
    end
    
    KINETO --> TA
    TA --> CPA
    CPA --> CPG
    TA --> EVENTS
    CPG --> FILTER
    FILTER --> EXTRACT
    EVENTS --> EXTRACT
    EXTRACT --> MAP
    
    MAP --> OUTPUT["sync_dependencies<br/>returned to caller"]
```

**Diagram: HTA Critical Path Analysis Integration**

**Sources:** [src/trace_link/trace_linker.py:96-157]()

### load_sync_dependencies Method

The `load_sync_dependencies` method orchestrates the HTA analysis:

**Parameters:**
- `rank` (int): Rank for the input Kineto trace
- `kineto_file` (str): Path to the Kineto trace file
- `annotation` (str): Annotation to use for analysis (default: "ProfilerStep")
- `instance_id` (int): Instance ID for analysis (default: 0)

**Returns:**
- `Dict[int, List[int]]`: Maps end event's external ID to list of start event's external IDs with synchronization dependencies

**Algorithm:**

1. Initialize `TraceAnalysis` with trace directory and files
2. Execute `critical_path_analysis` to obtain the critical path graph
3. Extract raw trace events
4. Filter edges with type `CPEdgeType.SYNC_DEPENDENCY`
5. For each sync dependency edge:
   - Get start and end event IDs
   - Verify both events have "External id" in args
   - Map `end_event_external_id → [start_event_external_ids]`

**Sources:** [src/trace_link/trace_linker.py:96-157]()

### Sync Dependency Edge Processing

```mermaid
graph TB
    subgraph "Edge Processing Loop"
        EDGE["For edge in<br/>critical_path_edges_set"]
        CHECK_TYPE["Check:<br/>edge.type == SYNC_DEPENDENCY?"]
        GET_EVENTS["cp_graph.get_events_for_edge(edge)<br/>→ (start_event_id, end_event_id)"]
        LOOKUP["raw_events[start_event_id]<br/>raw_events[end_event_id]"]
        
        CHECK_EXT["Verify:<br/>'External id' in both events?"]
        EXTRACT_IDS["start_event_external_id<br/>end_event_external_id"]
        CHECK_DIFF["Check:<br/>start_ext_id != end_ext_id?"]
        
        APPEND["sync_dependencies<br/>[end_ext_id].append(start_ext_id)"]
        
        EDGE --> CHECK_TYPE
        CHECK_TYPE -->|Yes| GET_EVENTS
        CHECK_TYPE -->|No| SKIP
        GET_EVENTS --> LOOKUP
        LOOKUP --> CHECK_EXT
        CHECK_EXT -->|Yes| EXTRACT_IDS
        CHECK_EXT -->|No| WARN["Log warning:<br/>missing external IDs"]
        EXTRACT_IDS --> CHECK_DIFF
        CHECK_DIFF -->|Yes| APPEND
        CHECK_DIFF -->|No| SKIP["Skip edge"]
    end
```

**Diagram: Synchronization Dependency Edge Processing Logic**

**Sources:** [src/trace_link/trace_linker.py:135-155]()

### enforce_sync_dep Method

The `enforce_sync_dep` method applies the sync dependencies identified by HTA to the Kineto operators:

**Process:**

1. Parallelize processing across threads using `ThreadPoolExecutor`
2. For each thread, call `process_thread_sync_dep`
3. Update `KinetoOperator.sync_dep` lists with dependent operators

**Sources:** [src/trace_link/trace_linker.py:266-306]()

### process_thread_sync_dep Implementation

```mermaid
sequenceDiagram
    participant PTSD as process_thread_sync_dep
    participant OP as Current Operator
    participant MAP as kineto_external_id_to_kineto_op_map
    participant HELPER as find_closest_start_kineto_op
    
    loop For each op in thread ops
        PTSD->>PTSD: Check if op.external_id in sync_deps
        alt Has sync dependencies
            PTSD->>PTSD: Get sync_start_external_ids from sync_deps[op.external_id]
            loop For each start_external_id
                PTSD->>MAP: Lookup start_sync_op by external_id
                MAP-->>PTSD: start_sync_op (KinetoOperator)
                PTSD->>HELPER: find_closest_start_kineto_op(op, sorted_cpu_ops, timestamps)
                HELPER-->>PTSD: closest_start_kineto_op
                alt closest_start_kineto_op exists
                    PTSD->>OP: Add start_sync_op to closest_start_kineto_op.sync_dep
                end
            end
        end
    end
```

**Diagram: Synchronization Dependency Processing Sequence**

**Key Logic:**

The method identifies the "closest start Kineto operator" that occurs after the current operator's timestamp. This operator becomes the one that must wait for the synchronization dependency to complete.

**Sources:** [src/trace_link/trace_linker.py:307-357]()

### find_closest_start_kineto_op Algorithm

The `find_closest_start_kineto_op` method locates the next operator that should wait for a synchronization dependency:

**Algorithm:**

1. Use `bisect.bisect_right` to find the insertion point in sorted timestamps
2. Starting from that index, scan forward through operators
3. Return the first operator with `timestamp > op.timestamp`

**Implementation Detail:**

```
index = bisect.bisect_right(sorted_kineto_cpu_op_ts, op.timestamp)
for i in range(index, len(sorted_kineto_cpu_op_ts)):
    potential_sync_op = sorted_kineto_cpu_ops[i]
    if potential_sync_op.timestamp > op.timestamp:
        return potential_sync_op
```

**Sources:** [src/trace_link/trace_linker.py:358-381]()

## Data Structures and Attributes

### KinetoOperator Dependency Attributes

The `KinetoOperator` class is enhanced with dependency-related attributes during resolution:

| Attribute | Type | Purpose | Set By |
|-----------|------|---------|--------|
| `inter_thread_dep` | `Optional[int]` | RF ID of last CPU node from other thread | `enforce_inter_thread_order` |
| `sync_dep` | `List[KinetoOperator]` | List of operators with sync dependencies | `enforce_sync_dep` |
| `external_id` | `int` | External ID from Kineto trace for correlation | Loaded from trace |
| `rf_id` | `int` | Unique identifier for operator lookup | Loaded from trace |

**Sources:** [src/trace_link/trace_linker.py:226](), [src/trace_link/trace_linker.py:350]()

### Sync Dependencies Dictionary Structure

The sync dependencies dictionary returned by `load_sync_dependencies` has the following structure:

```
sync_dependencies: Dict[int, List[int]]
Key: End event's external ID (the event that must wait)
Value: List of start event external IDs (events that must complete first)

Example:
{
    1234: [1100, 1150],  # Event 1234 depends on events 1100 and 1150
    1235: [1200],        # Event 1235 depends on event 1200
}
```

**Sources:** [src/trace_link/trace_linker.py:96-157]()

## Parallel Processing Strategy

Both dependency resolution phases leverage `ThreadPoolExecutor` for parallel processing:

```mermaid
graph TB
    subgraph "Main Thread"
        MAIN["TraceLinker.link()"]
    end
    
    subgraph "Phase 1: Inter-Thread Ordering"
        EIT["enforce_inter_thread_order()"]
        EX1["ThreadPoolExecutor"]
        W1["Worker: process_thread_inter_thread_order<br/>Thread 1"]
        W2["Worker: process_thread_inter_thread_order<br/>Thread 2"]
        W3["Worker: process_thread_inter_thread_order<br/>Thread N"]
    end
    
    subgraph "Phase 2: Sync Dependencies"
        ESD["enforce_sync_dep()"]
        EX2["ThreadPoolExecutor"]
        S1["Worker: process_thread_sync_dep<br/>Thread 1"]
        S2["Worker: process_thread_sync_dep<br/>Thread 2"]
        S3["Worker: process_thread_sync_dep<br/>Thread N"]
    end
    
    MAIN --> EIT
    EIT --> EX1
    EX1 --> W1
    EX1 --> W2
    EX1 --> W3
    
    W1 --> SYNC1["Synchronization Point"]
    W2 --> SYNC1
    W3 --> SYNC1
    
    SYNC1 --> ESD
    ESD --> EX2
    EX2 --> S1
    EX2 --> S2
    EX2 --> S3
    
    S1 --> SYNC2["Synchronization Point"]
    S2 --> SYNC2
    S3 --> SYNC2
    
    SYNC2 --> MAIN
```

**Diagram: Parallel Processing Architecture**

Each thread's operators are processed independently within a phase, allowing for efficient utilization of multi-core systems. The `as_completed` pattern ensures results are collected as workers finish.

**Sources:** [src/trace_link/trace_linker.py:182-193](), [src/trace_link/trace_linker.py:288-305]()

## Error Handling and Edge Cases

### Missing External IDs

When synchronization dependencies are detected but events lack external IDs, the system logs warnings and skips those dependencies:

```
"Synchronization dependency from event {start_event_id} to event {end_event_id} 
will not be considered due to missing external IDs."
```

**Sources:** [src/trace_link/trace_linker.py:152-155]()

### Critical Path Analysis Failures

If HTA's critical path analysis fails to load the graph, the method returns an empty dictionary and logs an error:

```python
if not success:
    logging.error("Critical path analysis completed but failed to load Critical Path Graph.")
    return sync_dependencies
```

**Sources:** [src/trace_link/trace_linker.py:125-127]()

### Invalid Graph Structure

The system catches `ValueError` exceptions from HTA analysis:

```python
except ValueError as e:
    logging.error("Critical path analysis encountered an invalid graph structure: %s", e)
    return sync_dependencies
```

**Sources:** [src/trace_link/trace_linker.py:129-132]()

## Integration with Trace Linking Pipeline

The dependency resolution methods are invoked within the main `link()` method:

```mermaid
graph LR
    LOAD["Load Host & Device Traces"]
    INTER["enforce_inter_thread_order()<br/>kineto_tid_cpu_ops_map"]
    SYNC_LOAD["load_sync_dependencies()<br/>HTA analysis"]
    SYNC_ENF["enforce_sync_dep()<br/>Apply to operators"]
    LINK["link_traces()<br/>Merge traces"]
    
    LOAD --> INTER
    INTER --> SYNC_LOAD
    SYNC_LOAD --> SYNC_ENF
    SYNC_ENF --> LINK
```

**Diagram: Dependency Resolution in Linking Pipeline**

**Execution Order:**
1. Load traces (host and device)
2. Enforce inter-thread ordering
3. Load synchronization dependencies via HTA
4. Enforce synchronization dependencies
5. Link traces (merge host and device)

**Sources:** [src/trace_link/trace_linker.py:68-77]()

## Testing and Validation

The test suite validates dependency resolution through parameterized tests:

**Inter-Thread Ordering Tests:**
- `test_enforce_inter_thread_order_exception`: Verifies exception handling
- `test_process_thread_inter_thread_order`: Tests gap detection and dependency linking
- `test_find_last_cpu_node_before_timestamp`: Validates cross-thread lookups

**Synchronization Dependency Tests:**
- `test_load_sync_dependencies_success`: Tests HTA integration with various edge patterns
- `test_load_sync_dependencies_failure`: Verifies failure handling
- `test_load_sync_dependencies_missing_external_id`: Tests edge case handling
- `test_process_thread_sync_dep`: Validates sync dependency application
- `test_find_closest_start_kineto_op`: Tests temporal operator lookup

**Sources:** [tests/trace_link/test_trace_linker.py:64-94](), [tests/trace_link/test_trace_linker.py:96-181](), [tests/trace_link/test_trace_linker.py:183-277]()

---

