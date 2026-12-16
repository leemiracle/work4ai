<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page Control to Data Dependency Conversion · fetched 2026-11-22 -->

# Control to Data Dependency Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



## Purpose and Scope

This page documents the critical transformation performed by the `convert_ctrl_dep_to_data_dep` method in the PyTorchConverter, which converts control dependencies to data dependencies. This conversion is essential for preparing execution traces for simulation.

**Control dependencies** represent the caller-callee relationship in the execution trace (which function called which other functions), while **data dependencies** represent the actual execution order required by simulators. For information about the overall conversion workflow, see [Format Conversion System](#4.2). For details on how nodes are classified during this process, see [Node Type Classification](#4.2.2).

Sources: [src/converter/pytorch_converter.py:405-492]()

## Control vs Data Dependencies

In Chakra host execution traces collected from PyTorch, control dependencies reflect the call stack structure where a caller function becomes the parent and called functions become children. However, simulators require data dependencies that represent the actual execution sequence.

```mermaid
graph TB
    subgraph "Control Dependencies (Input)"
        direction TB
        A["Function A<br/>calls B and C"]
        B["Function B"]
        C["Function C"]
        A -->|ctrl_dep| B
        A -->|ctrl_dep| C
        
        Note1["Both B and C are children of A<br/>Order not specified"]
    end
    
    subgraph "Data Dependencies (Output)"
        direction TB
        D["Function A<br/>executes first"]
        E["Function B<br/>executes second"]
        F["Function C<br/>executes third"]
        D -->|data_dep| E
        E -->|data_dep| F
        
        Note2["Sequential execution order<br/>B must complete before C starts"]
    end
```

**Control Dependencies Characteristics:**
- Represent hierarchical caller-callee relationships
- Found in the `ctrl_deps` field (or `parent` field in older schemas)
- Multiple children at the same level have no inherent ordering
- Encoded based on function call structure

**Data Dependencies Characteristics:**
- Represent execution order constraints
- Stored in the `data_deps` field of ChakraNode protobuf messages
- Define which nodes must complete before others can execute
- Required by simulators to determine node readiness

Sources: [src/converter/pytorch_converter.py:411-431]()

## Conversion Algorithm Overview

The conversion uses a Depth-First Search (DFS) traversal starting from root nodes. The algorithm maintains state to track the last visited CPU and GPU nodes, ensuring proper execution ordering.

### High-Level Algorithm Flow

```mermaid
graph TD
    Start["Start from root node"] --> InitStack["Initialize:<br/>visited set<br/>stack with root<br/>tracking variables"]
    InitStack --> CheckStack{"Stack<br/>empty?"}
    CheckStack -->|No| PopNode["Pop current_node<br/>from stack"]
    CheckStack -->|Yes| End["End"]
    
    PopNode --> CheckVisited{"Node already<br/>visited?"}
    CheckVisited -->|Yes| CheckStack
    CheckVisited -->|No| MarkVisited["Mark node as visited<br/>Get corresponding PyTorchNode"]
    
    MarkVisited --> CheckType{"Node<br/>type?"}
    CheckType -->|GPU_OP| GPULogic["Add data_dep to last_visited_any<br/>Update last_visited_any = last_visited_non_gpu"]
    CheckType -->|CPU/Other| CPULogic["Add inter_thread_dep if present<br/>Add data_dep to last_visited_non_gpu<br/>Update both tracking variables"]
    
    GPULogic --> CheckSync{"Has<br/>sync_dep?"}
    CPULogic --> CheckSync
    
    CheckSync -->|Yes| AddSync["Validate timestamp<br/>Add sync dependencies"]
    CheckSync -->|No| PushChildren
    AddSync --> PushChildren["Push children to stack<br/>in reverse sorted order"]
    PushChildren --> CheckStack
```

### Key Data Structures

| Variable | Type | Purpose |
|----------|------|---------|
| `visited` | `Set[int]` | Track which node IDs have been processed |
| `stack` | `List[ChakraNode]` | DFS traversal stack |
| `last_visited_non_gpu` | `Optional[ChakraNode]` | Last CPU node processed |
| `last_visited_any` | `Optional[ChakraNode]` | Last node processed (CPU or GPU) |

Sources: [src/converter/pytorch_converter.py:432-492]()

## Node Processing Logic

The conversion handles CPU and GPU nodes differently to maintain correct execution semantics. CPU nodes form the backbone of execution order, while GPU nodes depend on their launching CPU operations.

### Node Type Handling

```mermaid
flowchart TD
    CurrentNode["Process current_node"] --> GetType["Get node_op_type<br/>from PyTorchNode"]
    
    GetType --> IsGPU{"node_op_type ==<br/>GPU_OP?"}
    
    IsGPU -->|Yes| CheckLastAny{"last_visited_any<br/>exists?"}
    CheckLastAny -->|Yes| AddGPUDep["Add data dependency:<br/>current_node.data_deps.append(last_visited_any.id)"]
    CheckLastAny -->|No| UpdateGPU["Update:<br/>last_visited_any = last_visited_non_gpu"]
    AddGPUDep --> UpdateGPU
    
    IsGPU -->|No| CheckInterThread{"Has<br/>inter_thread_dep?"}
    CheckInterThread -->|Yes| AddInterThread["Add data dependency:<br/>current_node.data_deps.append(inter_thread_dep)"]
    CheckInterThread -->|No| CheckLastNonGPU
    AddInterThread --> CheckLastNonGPU{"last_visited_non_gpu<br/>exists?"}
    
    CheckLastNonGPU -->|Yes| AddCPUDep["Add data dependency:<br/>current_node.data_deps.append(last_visited_non_gpu.id)"]
    CheckLastNonGPU -->|No| UpdateCPU["Update:<br/>last_visited_non_gpu = current_node<br/>last_visited_any = current_node"]
    AddCPUDep --> UpdateCPU
    
    UpdateGPU --> ProcessSync["Process sync_dep<br/>and children"]
    UpdateCPU --> ProcessSync
```

### GPU Node Handling

GPU nodes represent device operations (kernels) that are launched from CPU code. They depend on the last visited node (either CPU or GPU) to maintain sequential execution order:

```python
if node_op_type == PyTorchNodeType.GPU_OP:
    if last_visited_any and last_visited_any.id not in current_node.data_deps:
        current_node.data_deps.append(last_visited_any.id)
    last_visited_any = last_visited_non_gpu
```

This ensures:
- GPU operations depend on their CPU launcher (indirectly through `last_visited_any`)
- Sequential GPU operations on the same stream are properly ordered
- The next CPU operation will depend on the last CPU operation (not the GPU operation)

### CPU Node Handling

CPU nodes form the primary execution sequence. Each CPU node depends on:
1. The previous CPU node (`last_visited_non_gpu`)
2. Any inter-thread dependencies (`inter_thread_dep`)
3. Any synchronization dependencies (`sync_dep`)

```python
else:  # CPU or other node type
    if json_node.inter_thread_dep:
        dep_id = json_node.inter_thread_dep
        if dep_id not in current_node.data_deps:
            current_node.data_deps.append(dep_id)
    
    if last_visited_non_gpu and last_visited_non_gpu.id not in current_node.data_deps:
        current_node.data_deps.append(last_visited_non_gpu.id)
    
    last_visited_non_gpu = current_node
    last_visited_any = current_node
```

Sources: [src/converter/pytorch_converter.py:447-472]()

## Inter-Thread and Synchronization Dependencies

Beyond the basic sequential dependencies, the converter also handles cross-thread and synchronization dependencies to capture the full execution constraints.

### Inter-Thread Dependencies

Inter-thread dependencies represent data flow between different execution threads. These are captured during trace collection and encoded in the `inter_thread_dep` field of PyTorchNode objects:

```mermaid
graph LR
    subgraph "Thread 1"
        T1N1["Node A<br/>(Thread 1)"]
        T1N2["Node B<br/>(Thread 1)"]
    end
    
    subgraph "Thread 2"
        T2N1["Node C<br/>(Thread 2)"]
        T2N2["Node D<br/>(Thread 2)"]
    end
    
    T1N1 --> T1N2
    T2N1 --> T2N2
    T1N1 -.->|inter_thread_dep| T2N2
    
    Note["Node D depends on Node A<br/>across thread boundary"]
```

The conversion adds these dependencies to ensure proper cross-thread ordering:

```python
if json_node.inter_thread_dep:
    dep_id = json_node.inter_thread_dep
    if dep_id not in current_node.data_deps:
        current_node.data_deps.append(dep_id)
```

### Synchronization Dependencies

Synchronization dependencies are derived from GPU synchronization operations (e.g., `cudaStreamSynchronize`, `cudaDeviceSynchronize`) and are identified by the HTA (Holistic Trace Analysis) library during trace linking (see [Dependency Resolution](#4.1.2)).

The converter validates and adds these dependencies with timestamp checking to eliminate false positives:

```python
if json_node.sync_dep:
    for sync_dep in json_node.sync_dep:
        if sync_dep not in current_node.data_deps:
            # Validate: prior node must start before current node
            prior_node = protobuf_node_map.get(sync_dep)
            if prior_node is not None and prior_node.start_time_micros < current_node.start_time_micros:
                current_node.data_deps.append(sync_dep)
```

The timestamp validation (`prior_node.start_time_micros < current_node.start_time_micros`) prevents adding synchronization dependencies that would violate causality, which can occur due to bugs in HTA's dependency detection.

Sources: [src/converter/pytorch_converter.py:457-485]()

## Traversal Order and Child Processing

The DFS traversal processes children in a specific order to ensure deterministic conversion results and maintain the semantics of the original execution trace.

### Child Node Processing

After processing a node and adding its dependencies, the converter pushes its children onto the stack for future processing:

```python
# Add children to the stack
children_chakra_ids = [child.id for child in json_node.children]
for child_chakra_id in sorted(children_chakra_ids, reverse=True):
    child_chakra_node = protobuf_node_map.get(child_chakra_id)
    if child_chakra_node and child_chakra_node.id not in visited:
        stack.append(child_chakra_node)
```

**Key aspects:**
- Children are sorted by ID in **reverse order** before being pushed onto the stack
- This ensures that when popping from the stack, children are processed in ascending ID order
- Node IDs are assigned sequentially during trace collection, so lower IDs indicate earlier execution
- The reverse sort ensures LIFO (Last In, First Out) stack behavior produces FIFO (First In, First Out) processing

### Traversal Example

```mermaid
graph TD
    Start["Root Node<br/>ID: 1"] --> Child1["Child A<br/>ID: 2"]
    Start --> Child2["Child B<br/>ID: 5"]
    Child1 --> GrandChild1["Child C<br/>ID: 3"]
    Child1 --> GrandChild2["Child D<br/>ID: 4"]
    Child2 --> GrandChild3["Child E<br/>ID: 6"]
    
    Note["Visit order: 1, 2, 3, 4, 5, 6<br/>Stack operations:<br/>1. Push [5, 2] (reverse sorted)<br/>2. Pop 2, Push [4, 3]<br/>3. Pop 3<br/>4. Pop 4<br/>5. Pop 5, Push [6]<br/>6. Pop 6"]
```

This traversal order ensures:
- Nodes are processed in execution order (ascending ID)
- Dependencies are added before dependent nodes are processed
- The resulting DAG (Directed Acyclic Graph) maintains execution semantics

Sources: [src/converter/pytorch_converter.py:486-491](), [src/converter/pytorch_converter.py:417-419]()

## Method Signature and Entry Point

The `convert_ctrl_dep_to_data_dep` method is invoked from the main `convert` method for each root node in the execution trace:

```python
def convert_ctrl_dep_to_data_dep(
    self,
    json_node_map: Dict[int, PyTorchNode],
    protobuf_node_map: Dict[int, ChakraNode],
    chakra_node: ChakraNode,
) -> None:
```

**Parameters:**
- `json_node_map`: Dictionary mapping node IDs to PyTorchNode objects (contains original trace data including children, inter-thread dependencies)
- `protobuf_node_map`: Dictionary mapping node IDs to ChakraNode protobuf objects (output format where data dependencies are added)
- `chakra_node`: The root ChakraNode to start the DFS traversal from

**Invocation in main conversion flow:**

```python
root_node_list = [node for node in protobuf_node_map.values() if self.is_root_node(node.name)]
for root_node in root_node_list:
    self.convert_ctrl_dep_to_data_dep(json_node_map, protobuf_node_map, root_node)
```

Root nodes are identified by name patterns:
- `[pytorch|profiler|execution_graph|thread]`
- `[pytorch|profiler|execution_trace|thread]`

Multiple root nodes may exist in a trace, representing different execution threads. The conversion is performed independently for each root's subgraph.

Sources: [src/converter/pytorch_converter.py:405-410](), [src/converter/pytorch_converter.py:49-51](), [src/converter/pytorch_converter.py:162-184]()

## Integration with Overall Conversion Pipeline

The control-to-data dependency conversion is one step in the larger PyTorchConverter pipeline:

```mermaid
graph TD
    Load["load_json_execution_traces<br/>Read input JSON file"] --> Parse["parse_json_trace<br/>Create PyTorchNode objects"]
    Parse --> Convert["convert_json_to_protobuf_nodes<br/>Create ChakraNode objects<br/>Copy attributes"]
    Convert --> FindRoots["Identify root nodes<br/>is_root_node check"]
    FindRoots --> CtrlToDep["convert_ctrl_dep_to_data_dep<br/>FOR EACH root node<br/>(THIS MODULE)"]
    CtrlToDep --> RemoveDangling["remove_dangling_nodes<br/>Remove isolated nodes"]
    RemoveDangling --> UpdateMap["update_parent_to_children_map<br/>Build reverse dependency map"]
    UpdateMap --> CheckCycles["identify_cyclic_dependencies<br/>Validate DAG property"]
    CheckCycles --> Write["write_protobuf_execution_trace<br/>Output .et file"]
    Write --> OptSimulate["simulate_execution<br/>(optional validation)"]
```

**Position in pipeline:**
1. **Before**: Protobuf nodes are created with basic attributes but only have control dependencies
2. **During**: This method adds data dependencies based on execution order
3. **After**: The graph is validated (cycles check) and optionally simulated to verify correctness

The conversion must complete successfully for the trace to be usable by simulators. Any cyclic dependencies introduced during conversion would cause the subsequent validation to fail.

Sources: [src/converter/pytorch_converter.py:34-62]()

---

