<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page ETFeederNode Structure · fetched 2026-11-22 -->

# ETFeederNode Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/feeder/et_feeder_node.cpp](src/feeder/et_feeder_node.cpp)
- [src/feeder/et_feeder_node.h](src/feeder/et_feeder_node.h)

</details>



## Purpose and Scope

The `ETFeederNode` class is a C++ wrapper around the protobuf `ChakraProtoMsg::Node` that provides efficient access to node attributes and manages dependency relationships during trace execution. This class serves as the fundamental data structure used by the ETFeeder system to stream nodes to simulators like ASTRA-sim.

This page documents the internal structure of `ETFeederNode`, its attributes, and methods for managing node relationships. For information about how ETFeeder uses these nodes to manage windowed reading and dependency resolution, see [Windowed Node Reading](#4.3.2). For details on format abstraction, see [Multi-Format Support (WrapperNode)](#4.3.3).

---

## Class Overview

The `ETFeederNode` class wraps a protobuf node and provides:
1. **Fast attribute access** - Extracts and caches frequently-accessed attributes from protobuf
2. **Dependency graph management** - Tracks parent-child relationships between nodes
3. **Custom attribute storage** - Handles arbitrary attributes not part of the core schema

```mermaid
graph TB
    subgraph "Protobuf Layer"
        ProtoNode["ChakraProtoMsg::Node<br/>(protobuf message)"]
    end
    
    subgraph "ETFeederNode Wrapper"
        ETFNode["ETFeederNode"]
        CoreAttrs["Core Attributes<br/>id_, name_, runtime_<br/>is_cpu_op_, num_ops_"]
        CommAttrs["Communication Attributes<br/>comm_type_, comm_size_<br/>comm_src_, comm_dst_<br/>comm_tag_, comm_priority_"]
        TensorAttrs["Tensor Attributes<br/>tensor_size_, tensor_loc_<br/>inputs_*, outputs_*"]
        DepGraph["Dependency Graph<br/>children_set_<br/>children_vec_<br/>dep_unresolved_parent_ids_"]
        OtherAttrs["other_attrs_<br/>(unordered_map)"]
        
        ETFNode --> CoreAttrs
        ETFNode --> CommAttrs
        ETFNode --> TensorAttrs
        ETFNode --> DepGraph
        ETFNode --> OtherAttrs
    end
    
    ProtoNode -->|"wrapped by<br/>node_ member"| ETFNode
    
    subgraph "ETFeeder Usage"
        Feeder["ETFeeder"]
        DepGraph["Dependency Resolution"]
        NodeQueue["Node Issuance Queue"]
    end
    
    ETFNode -->|"used by"| Feeder
    ETFNode -->|"builds"| DepGraph
    ETFNode -->|"enqueued in"| NodeQueue
```

**Sources:** [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:6-54]()

---

## Constructor and Initialization

The `ETFeederNode` constructor takes a shared pointer to a protobuf node and extracts its attributes into member variables for efficient access during simulation.

```mermaid
graph LR
    ProtoNode["ChakraProtoMsg::Node<br/>(shared_ptr)"]
    
    subgraph "Constructor Initialization"
        Init1["Extract Core Attributes<br/>id, name, duration_micros"]
        Init2["Parse Input Tensors<br/>values, shapes, types"]
        Init3["Parse Output Tensors<br/>values, shapes, types"]
        Init4["Parse Node Attributes<br/>is_cpu_op, num_ops,<br/>tensor_size, comm_*"]
        Init5["Store Other Attributes<br/>other_attrs_ map"]
    end
    
    ETFNodeObj["ETFeederNode object<br/>with cached attributes"]
    
    ProtoNode --> Init1
    Init1 --> Init2
    Init2 --> Init3
    Init3 --> Init4
    Init4 --> Init5
    Init5 --> ETFNodeObj
```

**Initialization Process:**

| Step | Lines | Description |
|------|-------|-------------|
| 1. Wrap protobuf node | [src/feeder/et_feeder_node.cpp:6-7]() | Store shared pointer to underlying protobuf node |
| 2. Extract core fields | [src/feeder/et_feeder_node.cpp:8-12]() | Cache `id`, `name`, `duration_micros` into member variables |
| 3. Parse input tensors | [src/feeder/et_feeder_node.cpp:14-18]() | Extract input `values`, `shapes`, `types` if present |
| 4. Parse output tensors | [src/feeder/et_feeder_node.cpp:20-24]() | Extract output `values`, `shapes`, `types` if present |
| 5. Parse attributes | [src/feeder/et_feeder_node.cpp:26-53]() | Extract known attributes and store others in map |

**Attribute Parsing Logic:**

The constructor iterates through all protobuf attributes and extracts recognized ones into typed member variables. Known attributes include:

- **`is_cpu_op`** - Boolean flag indicating CPU vs GPU operation
- **`num_ops`** - Number of operations (for FLOPs calculation)
- **`tensor_size`** - Size of tensor in bytes
- **`comm_type`** - Type of collective communication (AllReduce, AllGather, etc.)
- **`comm_priority`** - Priority level for communication scheduling
- **`comm_size`** - Size of communication in bytes
- **`comm_src`** - Source rank for point-to-point operations
- **`comm_dst`** - Destination rank for point-to-point operations
- **`comm_tag`** - Message tag for point-to-point operations
- **`pg_name`** - Process group name

Unrecognized attributes are stored in the `other_attrs_` map [src/feeder/et_feeder_node.cpp:51]().

**Sources:** [src/feeder/et_feeder_node.cpp:6-54]()

---

## Core Attributes and Accessor Methods

`ETFeederNode` provides getter methods for all cached attributes, enabling efficient attribute access without repeated protobuf parsing.

### Basic Node Properties

| Attribute | Type | Accessor Method | Description |
|-----------|------|-----------------|-------------|
| `id_` | `uint64_t` | `id()` | Unique node identifier |
| `name_` | `std::string` | `name()` | Node name (operator type) |
| `runtime_` | `uint64_t` | `runtime()` | Execution time in microseconds |
| `is_cpu_op_` | `bool` | `is_cpu_op()` | True if CPU operation, false if GPU |
| `num_ops_` | `uint64_t` | `num_ops()` | Number of operations (FLOPs) |

**Sources:** [src/feeder/et_feeder_node.h:62-66](), [src/feeder/et_feeder_node.cpp:101-123]()

### Communication Operation Attributes

Communication nodes (collective or point-to-point) contain additional attributes:

| Attribute | Type | Accessor Method | Description |
|-----------|------|-----------------|-------------|
| `tensor_loc_` | `uint32_t` | `tensor_loc()` | Tensor location identifier |
| `tensor_size_` | `uint64_t` | `tensor_size()` | Tensor size in bytes |
| `comm_type_` | `ChakraProtoMsg::CollectiveCommType` | `comm_type()` | Collective type (AllReduce, etc.) |
| `comm_priority_` | `uint32_t` | `comm_priority()` | Communication priority |
| `comm_size_` | `uint64_t` | `comm_size()` | Communication size in bytes |
| `comm_src_` | `uint32_t` | `comm_src()` | Source rank (Send/Recv) |
| `comm_dst_` | `uint32_t` | `comm_dst()` | Destination rank (Send/Recv) |
| `comm_tag_` | `uint32_t` | `comm_tag()` | Message tag (Send/Recv) |
| `pg_name_` | `std::string` | `pg_name()` | Process group name |

**Sources:** [src/feeder/et_feeder_node.h:67-75](), [src/feeder/et_feeder_node.cpp:125-159]()

### Tensor Metadata

Input and output tensor information is stored as strings encoding the tensor values, shapes, and types:

| Attribute | Accessor Method | Description |
|-----------|-----------------|-------------|
| `inputs_values_` | `get_inputs_values()` | Input tensor values (serialized) |
| `inputs_shapes_` | `get_inputs_shapes()` | Input tensor shapes (serialized) |
| `inputs_types_` | `get_inputs_types()` | Input tensor data types (serialized) |
| `outputs_values_` | `get_outputs_values()` | Output tensor values (serialized) |
| `outputs_shapes_` | `get_outputs_shapes()` | Output tensor shapes (serialized) |
| `outputs_types_` | `get_outputs_types()` | Output tensor data types (serialized) |

These accessors check if the underlying protobuf node has inputs/outputs before returning the cached string values [src/feeder/et_feeder_node.cpp:161-201]().

**Sources:** [src/feeder/et_feeder_node.h:76-81](), [src/feeder/et_feeder_node.cpp:161-201]()

---

## Dependency Graph Management

`ETFeederNode` maintains bidirectional dependency relationships to support efficient graph traversal during simulation.

```mermaid
graph TB
    subgraph "Parent Nodes"
        P1["Parent Node 1"]
        P2["Parent Node 2"]
        P3["Parent Node 3<br/>(unresolved)"]
    end
    
    subgraph "Current ETFeederNode"
        Node["ETFeederNode<br/>id: 42"]
        Children["children_vec_<br/>vector<shared_ptr>"]
        ChildSet["children_set_<br/>unordered_set"]
        UnresolvedParents["dep_unresolved_parent_ids_<br/>vector<uint64_t>"]
        
        Node --> Children
        Node --> ChildSet
        Node --> UnresolvedParents
    end
    
    subgraph "Child Nodes"
        C1["Child Node 1"]
        C2["Child Node 2"]
    end
    
    P1 -.->|"dependency"| Node
    P2 -.->|"dependency"| Node
    P3 -.->|"not yet loaded"| Node
    
    Node -->|"addChild()"| C1
    Node -->|"addChild()"| C2
    
    UnresolvedParents -.->|"stores ID of"| P3
    Children -->|"maintains order"| C1
    Children -->|"maintains order"| C2
    ChildSet -->|"deduplication"| C1
    ChildSet -->|"deduplication"| C2
```

### Child Node Management

The class maintains two data structures for child nodes to support both fast lookups and ordered iteration:

- **`children_set_`** (`std::unordered_set`) - Enables O(1) duplicate detection [src/feeder/et_feeder_node.h:56]()
- **`children_vec_`** (`std::vector`) - Preserves insertion order for traversal [src/feeder/et_feeder_node.h:57]()

The `addChild()` method uses the set to avoid adding duplicate children, which can occur when resolving complex dependency graphs:

```cpp
void addChild(shared_ptr<ETFeederNode> node) {
  // Avoid adding the same child node multiple times
  if (children_set_.find(node) != children_set_.end()) {
    return;
  }
  children_vec_.emplace_back(node);
  children_set_.emplace(node);
}
```

**Sources:** [src/feeder/et_feeder_node.cpp:60-68]()

### Unresolved Parent Dependencies

The `dep_unresolved_parent_ids_` vector tracks parent node IDs that haven't been loaded yet during windowed reading:

| Method | Purpose |
|--------|---------|
| `addDepUnresolvedParentID(uint64_t)` | Add a parent ID to unresolved list |
| `getDepUnresolvedParentIDs()` | Retrieve all unresolved parent IDs |
| `setDepUnresolvedParentIDs(vector<uint64_t>)` | Replace entire unresolved parent list |

This mechanism enables ETFeeder to track when a node's dependencies are satisfied and it becomes ready for execution. As parent nodes are loaded in subsequent windows, the unresolved ID list shrinks until the node becomes dependency-free.

**Sources:** [src/feeder/et_feeder_node.h:58](), [src/feeder/et_feeder_node.cpp:74-85]()

---

## Custom Attribute Access

For attributes not part of the core schema, `ETFeederNode` provides generic attribute access via the `other_attrs_` map:

```mermaid
graph LR
    ProtoAttrs["Protobuf Attributes"]
    
    subgraph "Attribute Classification"
        Known["Known Attributes<br/>is_cpu_op, comm_type, etc."]
        Unknown["Unknown Attributes"]
    end
    
    ProtoAttrs --> Known
    ProtoAttrs --> Unknown
    
    Known --> TypedMembers["Typed Member Variables<br/>is_cpu_op_, comm_type_, etc."]
    Unknown --> OtherMap["other_attrs_<br/>unordered_map<string, AttributeProto>"]
    
    OtherMap --> HasAttr["has_other_attr(name)<br/>returns bool"]
    OtherMap --> GetAttr["get_other_attr(name)<br/>returns AttributeProto&"]
```

### Custom Attribute Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `has_other_attr(const string&)` | `bool` | Check if custom attribute exists |
| `get_other_attr(const string&)` | `const AttributeProto&` | Retrieve custom attribute (throws if missing) |

The `get_other_attr()` method throws a `std::runtime_error` if the requested attribute doesn't exist, ensuring failures are caught immediately rather than returning default values [src/feeder/et_feeder_node.cpp:87-94]().

**Example Usage Pattern:**

```cpp
if (node->has_other_attr("custom_field")) {
  const auto& attr = node->get_other_attr("custom_field");
  // Process custom attribute
}
```

**Sources:** [src/feeder/et_feeder_node.h:23-25](), [src/feeder/et_feeder_node.h:59-60](), [src/feeder/et_feeder_node.cpp:87-99]()

---

## Protobuf Node Access

The underlying protobuf node remains accessible via `getChakraNode()` for scenarios requiring direct protobuf access:

```cpp
shared_ptr<ChakraProtoMsg::Node> getChakraNode() {
  return node_;
}
```

This is useful for:
- Accessing protobuf-specific methods
- Serializing nodes back to protobuf format
- Interfacing with code that expects protobuf nodes directly

The `type()` method also delegates directly to the protobuf node [src/feeder/et_feeder_node.cpp:113-115](), returning a `ChakraProtoMsg::NodeType` enum value.

**Sources:** [src/feeder/et_feeder_node.cpp:56-58](), [src/feeder/et_feeder_node.cpp:113-115]()

---

## Memory Management

`ETFeederNode` uses `std::shared_ptr` throughout for safe memory management:

```mermaid
graph TB
    subgraph "Shared Ownership"
        ProtoNode["ChakraProtoMsg::Node<br/>(shared_ptr)"]
        ETFNode1["ETFeederNode<br/>wrapper 1"]
        ETFNode2["ETFeederNode<br/>wrapper 2"]
    end
    
    subgraph "Dependency Graph"
        Parent["Parent Node<br/>(shared_ptr<ETFeederNode>)"]
        Child1["Child Node 1<br/>(shared_ptr<ETFeederNode>)"]
        Child2["Child Node 2<br/>(shared_ptr<ETFeederNode>)"]
    end
    
    ProtoNode -->|"shared by"| ETFNode1
    ProtoNode -->|"shared by"| ETFNode2
    
    Parent -->|"children_vec_"| Child1
    Parent -->|"children_vec_"| Child2
    Child1 -.->|"may reference"| Parent
    Child2 -.->|"may reference"| Parent
```

**Key Design Decisions:**

1. **Protobuf nodes use `shared_ptr`** - Multiple `ETFeederNode` wrappers can reference the same protobuf node
2. **Child relationships use `shared_ptr`** - Enables shared ownership in complex dependency graphs
3. **Unresolved parents use IDs only** - Avoids circular references by storing IDs rather than pointers

This design prevents memory leaks while allowing flexible graph structures needed for dependency resolution.

**Sources:** [src/feeder/et_feeder_node.h:14-15](), [src/feeder/et_feeder_node.h:55-58]()

---

## Integration with ETFeeder

`ETFeederNode` instances are created and managed by the `ETFeeder` class during trace loading. The relationship is:

```mermaid
graph TB
    ETFile[".et file<br/>(protobuf trace)"]
    
    subgraph "ETFeeder Operations"
        Reader["Read Protobuf Nodes<br/>in windows"]
        Wrapper["Wrap in ETFeederNode"]
        DepResolve["Resolve Dependencies<br/>addChild() calls"]
        Queue["Enqueue Ready Nodes"]
    end
    
    subgraph "ETFeederNode Usage"
        CheckDeps["Check dep_unresolved_parent_ids_"]
        UpdateGraph["Update children_vec_"]
        ExtractAttrs["Access cached attributes"]
    end
    
    Simulator["ASTRA-sim<br/>or other simulator"]
    
    ETFile --> Reader
    Reader --> Wrapper
    Wrapper --> DepResolve
    DepResolve --> Queue
    
    Queue --> CheckDeps
    DepResolve --> UpdateGraph
    Queue --> ExtractAttrs
    
    ExtractAttrs --> Simulator
```

The ETFeeder creates `ETFeederNode` wrappers as it loads protobuf nodes, builds the dependency graph using `addChild()`, and uses the `dep_unresolved_parent_ids_` tracking to determine when nodes are ready for execution. For detailed information on this process, see [Windowed Node Reading](#4.3.2).

**Sources:** [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:1-202]()

---

