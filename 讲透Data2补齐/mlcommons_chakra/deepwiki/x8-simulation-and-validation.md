<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page Simulation and Validation · fetched 2026-11-22 -->

# Simulation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



This page explains the optional simulation mode in the PyTorch Converter that validates converted execution traces by simulating their execution in dependency order. This validation ensures that the dependency conversion process (see [4.2.1](#4.2.1)) produces correct, executable traces before they are fed to actual simulators.

For information about the broader conversion process, see [Format Conversion System](#4.2). For details on how the converted traces are consumed by simulators, see [C++ Execution Trace Feeder](#4.3).

---

## Overview and Purpose

The simulation mode is an optional validation step invoked via the `simulate` flag in the `PyTorchConverter.convert()` method. When enabled, it performs a simplified execution simulation to verify that:

1. All data dependencies are correctly resolved
2. Nodes can execute in a valid topological order
3. No deadlocks or impossible execution sequences exist
4. CPU and GPU node scheduling follows expected patterns

This validation catches errors introduced during control-to-data dependency conversion before the traces reach production simulators like ASTRA-sim.

**Sources:** [src/converter/pytorch_converter.py:34-62]()

---

## Simulation Architecture

The simulation uses a discrete event simulation model with a global clock measured in microseconds. It maintains separate execution contexts for CPU and GPU operations, with GPU operations further separated by stream IDs.

```mermaid
graph TB
    subgraph "Input Data Structures"
        JNM["json_node_map<br/>Dict[int, PyTorchNode]"]
        PNM["protobuf_node_map<br/>Dict[int, ChakraNode]"]
        PCM["parent_to_children_map<br/>Dict[int, List[int]]"]
    end
    
    subgraph "Simulation State"
        Clock["current_time: int<br/>(microseconds)"]
        ReadyCPU["ready_cpu_nodes<br/>List[Tuple[int, ChakraNode]]"]
        ReadyGPU["ready_gpu_nodes<br/>List[Tuple[int, ChakraNode]]"]
        CurrentCPU["current_cpu_node<br/>Optional[Tuple[int, int]]"]
        CurrentGPU["current_gpu_nodes<br/>Dict[stream_id, Tuple[int, int]]"]
        Issued["issued_nodes<br/>Set[int]"]
    end
    
    subgraph "Execution Loop"
        CheckReady["Check Ready Nodes"]
        IssueCPU["Issue CPU Node"]
        IssueGPU["Issue GPU Node(s)"]
        AdvanceClock["Advance Clock"]
        CheckComplete["Check Completions"]
        UpdateDeps["Update Dependencies"]
    end
    
    JNM --> CheckReady
    PNM --> CheckReady
    PCM --> UpdateDeps
    
    CheckReady --> IssueCPU
    CheckReady --> IssueGPU
    IssueCPU --> AdvanceClock
    IssueGPU --> AdvanceClock
    AdvanceClock --> CheckComplete
    CheckComplete --> UpdateDeps
    UpdateDeps --> CheckReady
    
    ReadyCPU -.-> IssueCPU
    ReadyGPU -.-> IssueGPU
    IssueCPU --> CurrentCPU
    IssueGPU --> CurrentGPU
    CheckComplete --> CurrentCPU
    CheckComplete --> CurrentGPU
    UpdateDeps --> Issued
```

**Simulation State Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `current_time` | `int` | Global simulation clock in microseconds |
| `ready_cpu_nodes` | `List[Tuple[int, ChakraNode]]` | CPU nodes with all dependencies satisfied |
| `ready_gpu_nodes` | `List[Tuple[int, ChakraNode]]` | GPU nodes with all dependencies satisfied |
| `current_cpu_node` | `Optional[Tuple[int, int]]` | Currently executing CPU node (ID, start time) |
| `current_gpu_nodes` | `Dict[int, Tuple[int, int]]` | Currently executing GPU nodes per stream |
| `issued_nodes` | `Set[int]` | Nodes issued in current time step |

**Sources:** [src/converter/pytorch_converter.py:677-714]()

---

## Node Initialization and Queuing

At simulation start, the system identifies all root nodes (nodes with no data dependencies) and separates them into CPU and GPU queues based on their operation type.

```mermaid
flowchart TD
    Start["simulate_execution()<br/>Line 677"]
    
    InitQueues["Initialize Queues<br/>Lines 696-707"]
    
    FindReady["Find Root Nodes<br/>protobuf_node.data_deps == []"]
    
    CheckType{"is_gpu_op()?"}
    
    AddCPU["Add to ready_cpu_nodes"]
    AddGPU["Add to ready_gpu_nodes"]
    
    SortQueues["Sort by Node ID<br/>Lines 706-707"]
    
    MainLoop["Enter Main Loop<br/>Line 715"]
    
    Start --> InitQueues
    InitQueues --> FindReady
    FindReady --> CheckType
    CheckType -->|False| AddCPU
    CheckType -->|True| AddGPU
    AddCPU --> SortQueues
    AddGPU --> SortQueues
    SortQueues --> MainLoop
```

The initialization logic creates two separate queues:

```python
# Lines 696-705
ready_cpu_nodes = [
    (node_id, protobuf_node_map[node_id])
    for node_id in protobuf_node_map
    if not protobuf_node_map[node_id].data_deps and not json_node_map[node_id].is_gpu_op()
]
ready_gpu_nodes = [
    (node_id, protobuf_node_map[node_id])
    for node_id in protobuf_node_map
    if not protobuf_node_map[node_id].data_deps and json_node_map[node_id].is_gpu_op()
]
```

Nodes are sorted by ID to ensure deterministic execution order when multiple nodes become ready simultaneously.

**Sources:** [src/converter/pytorch_converter.py:696-707]()

---

## Execution Model

### CPU Node Execution

The simulator models a single-threaded CPU execution context. Only one CPU node can execute at a time. When the CPU is idle and ready CPU nodes are available, the next node is issued.

```mermaid
sequenceDiagram
    participant Loop as Main Loop
    participant ReadyQueue as ready_cpu_nodes
    participant Current as current_cpu_node
    participant Clock as current_time
    
    Loop->>Current: Check if idle
    alt CPU is idle
        Current-->>Loop: None (idle)
        Loop->>ReadyQueue: Pop first node
        ReadyQueue-->>Loop: (node_id, node)
        Loop->>Current: Set (node_id, current_time)
        Loop->>Loop: Add to issued_nodes
        Note over Loop: Log: "Issuing CPU Node ID X at Tus"
    end
    
    Loop->>Clock: Increment time
    Clock-->>Loop: current_time + 1
    
    Loop->>Current: Check completion
    alt Duration elapsed
        Note over Loop: current_time - start_time >= duration
        Loop->>Current: Set to None
        Note over Loop: Log: "CPU Node ID X completed"
    end
```

**CPU Issuance Logic:**

| Condition | Action |
|-----------|--------|
| `ready_cpu_nodes` not empty AND `current_cpu_node` is `None` | Pop node, record start time, add to `issued_nodes` |
| Node duration elapsed | Set `current_cpu_node` to `None` |

**Sources:** [src/converter/pytorch_converter.py:716-749]()

### GPU Node Execution

GPU nodes execute on separate streams, allowing multiple GPU operations to run concurrently. Each stream can execute one node at a time, modeling the behavior of CUDA streams.

```mermaid
graph TB
    subgraph "GPU Stream Model"
        ReadyGPU["ready_gpu_nodes<br/>Global Queue"]
        
        subgraph "Stream 0"
            S0Node["Current Node<br/>(node_id, start_time)"]
        end
        
        subgraph "Stream 1"
            S1Node["Current Node<br/>(node_id, start_time)"]
        end
        
        subgraph "Stream N"
            SNNode["Current Node<br/>(node_id, start_time)"]
        end
    end
    
    subgraph "Stream Assignment"
        GetStream["json_node.stream<br/>from Kineto trace"]
        CheckAvail["Stream Available?"]
    end
    
    ReadyGPU --> GetStream
    GetStream --> CheckAvail
    CheckAvail -->|"Yes"| S0Node
    CheckAvail -->|"Yes"| S1Node
    CheckAvail -->|"Yes"| SNNode
```

The GPU execution logic iterates through all ready GPU nodes and issues any node whose stream is currently idle:

```python
# Lines 726-738
if ready_gpu_nodes:
    for gpu_node_id, gpu_node in ready_gpu_nodes[:]:
        json_node = json_node_map[gpu_node_id]
        stream_id = json_node.stream
        if stream_id not in current_gpu_nodes:
            ready_gpu_nodes.remove((gpu_node_id, gpu_node))
            current_gpu_nodes[stream_id] = (gpu_node_id, current_time)
            issued_nodes.add(gpu_node_id)
            # Log issuance
```

**Sources:** [src/converter/pytorch_converter.py:726-761]()

---

## Dependency Resolution and Node Readiness

After each time step, the simulator checks completed nodes and updates their children's dependency lists. When a node's dependency list becomes empty, it moves to the ready queue.

```mermaid
flowchart TD
    Start["For each issued_node"]
    
    GetChildren["Get children from<br/>parent_to_children_map"]
    
    ForEachChild["For each child_id"]
    
    GetChild["Get child_node from<br/>protobuf_node_map"]
    
    RemoveDep["Remove node_id from<br/>child_node.data_deps"]
    
    CheckEmpty{"data_deps<br/>empty?"}
    
    CheckType{"is_gpu_op()?"}
    
    AddCPU["Append to<br/>ready_cpu_nodes"]
    
    AddGPU["Append to<br/>ready_gpu_nodes"]
    
    ClearIssued["Clear issued_nodes set"]
    
    Start --> GetChildren
    GetChildren --> ForEachChild
    ForEachChild --> GetChild
    GetChild --> RemoveDep
    RemoveDep --> CheckEmpty
    CheckEmpty -->|Yes| CheckType
    CheckEmpty -->|No| ForEachChild
    CheckType -->|False| AddCPU
    CheckType -->|True| AddGPU
    AddCPU --> ForEachChild
    AddGPU --> ForEachChild
    ForEachChild --> ClearIssued
```

The dependency update logic is crucial for simulation correctness:

```python
# Lines 763-773
for node_id in list(issued_nodes):
    children_ids = parent_to_children_map.get(node_id, [])
    for child_id in children_ids:
        child_node = protobuf_node_map[child_id]
        child_node.data_deps.remove(node_id)  # Remove completed dependency
        if not child_node.data_deps:  # All dependencies satisfied
            if not json_node_map[child_id].is_gpu_op():
                ready_cpu_nodes.append((child_id, child_node))
            else:
                ready_gpu_nodes.append((child_id, child_node))
```

**Important Note:** The simulation modifies `data_deps` in place. This is acceptable because simulation is the final step after trace writing.

**Sources:** [src/converter/pytorch_converter.py:763-774]()

---

## Timing and Duration Model

The simulation uses a simplified timing model where:

1. Time advances in 1-microsecond increments
2. Node durations are specified in `duration_micros` field
3. Completion is checked by comparing elapsed time against duration

```mermaid
stateDiagram-v2
    [*] --> Issued: Issue Node at T_start
    Issued --> Executing: duration_micros > 0
    Executing --> Executing: T_current - T_start < duration_micros
    Executing --> Completed: T_current - T_start >= duration_micros
    Completed --> [*]
    
    note right of Issued
        Record (node_id, T_start)
    end note
    
    note right of Executing
        Check every time step:
        current_time - start_time
    end note
    
    note right of Completed
        Remove from current_*_node(s)
        Update children dependencies
    end note
```

**Completion Check Examples:**

| Node Type | Start Time | Duration | Current Time | Status |
|-----------|-----------|----------|--------------|--------|
| CPU Node | 1000 | 50 | 1049 | Executing |
| CPU Node | 1000 | 50 | 1050 | Completed |
| GPU Stream 0 | 2000 | 100 | 2099 | Executing |
| GPU Stream 1 | 2000 | 80 | 2080 | Completed |

**Sources:** [src/converter/pytorch_converter.py:742-761]()

---

## Main Simulation Loop

The simulation continues until all queues are empty and no nodes are executing. The loop structure ensures that:

1. All ready nodes get a chance to be issued
2. Time advances consistently
3. Completions are processed before new issuances
4. Dependencies are updated correctly

```mermaid
flowchart TB
    LoopStart["while any queues/nodes active"]
    
    CheckCPUIdle{"ready_cpu_nodes<br/>AND !current_cpu_node"}
    IssueCPU["Issue CPU Node<br/>Lines 716-724"]
    
    CheckGPU{"ready_gpu_nodes"}
    IssueGPU["Issue GPU Nodes<br/>Lines 726-738"]
    
    AdvanceTime["current_time += 1<br/>Line 740"]
    
    CheckCPUComplete{"CPU node<br/>completed?"}
    CompleteCPU["Set current_cpu_node = None<br/>Lines 742-749"]
    
    CheckGPUComplete["Check all GPU streams"]
    CompleteGPU["Remove completed<br/>from current_gpu_nodes<br/>Lines 751-761"]
    
    UpdateDeps["Update Dependencies<br/>Lines 763-774"]
    
    ClearIssued["issued_nodes.clear()<br/>Line 774"]
    
    LoopStart --> CheckCPUIdle
    CheckCPUIdle -->|True| IssueCPU
    CheckCPUIdle -->|False| CheckGPU
    IssueCPU --> CheckGPU
    
    CheckGPU -->|True| IssueGPU
    CheckGPU -->|False| AdvanceTime
    IssueGPU --> AdvanceTime
    
    AdvanceTime --> CheckCPUComplete
    CheckCPUComplete -->|Yes| CompleteCPU
    CheckCPUComplete -->|No| CheckGPUComplete
    CompleteCPU --> CheckGPUComplete
    
    CheckGPUComplete --> CompleteGPU
    CompleteGPU --> UpdateDeps
    UpdateDeps --> ClearIssued
    ClearIssued --> LoopStart
```

**Loop Termination Condition:**

```python
# Line 715
while any([ready_cpu_nodes, ready_gpu_nodes, current_cpu_node, current_gpu_nodes]):
```

The simulation terminates when:
- Both ready queues are empty
- No CPU node is executing
- No GPU nodes are executing on any stream

**Sources:** [src/converter/pytorch_converter.py:715-776]()

---

## Logging and Debugging

The simulation generates detailed debug logs for each significant event:

```mermaid
graph LR
    subgraph "Log Events"
        IssueLog["Issuing Node<br/>Lines 721-724, 735-738"]
        CompleteLog["Node Completed<br/>Lines 748, 754-757"]
    end
    
    subgraph "Log Information"
        NodeInfo["Node ID, Name"]
        TimeInfo["Timestamp"]
        DurationInfo["Duration"]
        ThreadInfo["TID or Stream ID"]
    end
    
    IssueLog --> NodeInfo
    IssueLog --> TimeInfo
    IssueLog --> DurationInfo
    IssueLog --> ThreadInfo
    
    CompleteLog --> NodeInfo
    CompleteLog --> TimeInfo
    CompleteLog --> ThreadInfo
```

**Log Message Examples:**

| Event | Message Format | Example |
|-------|----------------|---------|
| CPU Issue | `"Issuing CPU Node ID {id} ({name}) at {time}us with duration {dur}us, tid: {tid}"` | `"Issuing CPU Node ID 42 (aten::add) at 1000us with duration 50us, tid: 1"` |
| GPU Issue | `"Issuing GPU Node ID {id} ({name}) at {time}us on stream {stream} with duration {dur}us, tid: stream {stream}"` | `"Issuing GPU Node ID 100 (ncclKernel_AllReduce) at 2000us on stream 7 with duration 100us, tid: stream 7"` |
| CPU Complete | `"CPU Node ID {id} completed at {time}us, tid: {tid}"` | `"CPU Node ID 42 completed at 1050us, tid: 1"` |
| GPU Complete | `"GPU Node ID {id} on stream {stream} completed at {time}us, tid: stream {stream}"` | `"GPU Node ID 100 on stream 7 completed at 2100us, tid: stream 7"` |

These logs enable developers to trace the simulated execution step-by-step for debugging dependency issues.

**Sources:** [src/converter/pytorch_converter.py:721-757]()

---

## Integration with Conversion Pipeline

The simulation mode is invoked at the end of the conversion pipeline, after all trace writing is complete:

```mermaid
sequenceDiagram
    participant CLI as chakra_converter CLI
    participant Conv as PyTorchConverter
    participant Write as write_protobuf_execution_trace
    participant Sim as simulate_execution
    
    CLI->>Conv: convert(input, output, simulate=True)
    Note over Conv: Load & Parse JSON<br/>Lines 44-45
    Note over Conv: Convert to Protobuf<br/>Lines 47-51
    Note over Conv: Remove Dangling Nodes<br/>Line 53
    Note over Conv: Update Parent Map<br/>Line 55
    Note over Conv: Check for Cycles<br/>Line 57
    Conv->>Write: Write protobuf file
    Write-->>Conv: Done
    
    alt simulate flag is True
        Conv->>Sim: simulate_execution()
        Note over Sim: Validate execution order<br/>Log simulation events
        Sim-->>Conv: Validation complete
    end
    
    Conv-->>CLI: Conversion complete
```

The `simulate` flag is controlled via the CLI:

```bash
# With simulation validation
chakra_converter pytorch --input trace.json --output trace.et --simulate

# Without simulation (default)
chakra_converter pytorch --input trace.json --output trace.et
```

**Pipeline Integration Points:**

1. **Input:** Uses `json_node_map`, `protobuf_node_map`, and `parent_to_children_map` from conversion
2. **Timing:** Executes after file write to avoid interfering with trace generation
3. **Output:** Debug logs only; does not modify output files
4. **Purpose:** Catches dependency errors before simulator consumption

**Sources:** [src/converter/pytorch_converter.py:61-62]()

---

## Testing and Validation

The simulation functionality is tested as part of the converter test suite:

```mermaid
graph TB
    subgraph "Test Coverage"
        TestConvert["test_convert<br/>Full conversion test"]
        TestEstablish["test_establish_parent_child_relationships<br/>Dependency setup"]
        TestCtrlToDep["test_convert_ctrl_dep_to_data_dep<br/>Dependency conversion"]
    end
    
    subgraph "Validation Checks"
        NodeOrder["Nodes execute in<br/>topological order"]
        NoDeadlock["No execution<br/>deadlocks"]
        DepResolution["Dependencies<br/>resolve correctly"]
        StreamModel["GPU streams<br/>execute independently"]
    end
    
    TestConvert --> NodeOrder
    TestConvert --> NoDeadlock
    TestEstablish --> DepResolution
    TestCtrlToDep --> DepResolution
    
    NodeOrder -.-> StreamModel
```

While there is no dedicated unit test specifically for `simulate_execution()`, the method is implicitly validated through integration tests that verify the correctness of dependency conversion.

**Sources:** [tests/converter/test_pytorch_converter.py:146-154]()

---

## Limitations and Assumptions

The simulation mode makes several simplifying assumptions:

| Assumption | Limitation | Rationale |
|-----------|------------|-----------|
| Single CPU thread | Does not model CPU parallelism | Simplifies validation; traces represent serialized execution |
| Global clock | No realistic timing model | Focus is on correctness, not performance accuracy |
| Stream independence | Ignores synchronization overhead | GPU execution traces already capture actual timing |
| Linear time | 1μs increments | Sufficient granularity for validation purposes |
| In-place modification | Modifies `data_deps` during simulation | Acceptable as simulation is the final step |

**Not Simulated:**

- Memory operations and bandwidth constraints
- Network latency for distributed operations
- GPU kernel launch overhead
- Inter-device communication delays
- Cache effects or memory hierarchy

**What Is Validated:**

- Topological ordering correctness
- Absence of circular dependencies
- Proper parent-child relationships
- Stream-based GPU execution model
- Node reachability from roots

**Sources:** [src/converter/pytorch_converter.py:677-693]()

---

## Summary

The simulation and validation system provides a lightweight execution model that:

1. **Validates** converted traces before simulator consumption
2. **Models** both CPU and GPU execution contexts
3. **Resolves** dependencies in topological order
4. **Logs** detailed execution traces for debugging
5. **Ensures** correctness of the control-to-data dependency conversion

This validation step is optional but recommended for debugging conversion issues, especially when working with new trace formats or complex execution patterns. The simulation catches dependency errors early, preventing failures in production simulators like ASTRA-sim.

**Sources:** [src/converter/pytorch_converter.py:677-776]()

---

