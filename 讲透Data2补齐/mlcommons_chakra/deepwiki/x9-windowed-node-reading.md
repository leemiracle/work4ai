<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page Windowed Node Reading · fetched 2026-11-22 -->

# Windowed Node Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [src/feeder/et_feeder.cpp](src/feeder/et_feeder.cpp)
- [src/feeder/et_feeder.h](src/feeder/et_feeder.h)

</details>



## Purpose and Scope

This document explains the windowed reading strategy implemented by the `ETFeeder` class to efficiently load and manage execution trace nodes from protobuf files. The windowed approach enables processing of large trace files without loading the entire trace into memory, while maintaining dependency relationships between nodes.

For information about the `ETFeederNode` structure that represents individual nodes, see [4.3.1](#4.3.1). For details on multi-format support through `WrapperNode`, see [4.3.3](#4.3.3).

## Overview

The `ETFeeder` uses a sliding window mechanism to read nodes from a trace file in batches. As nodes are issued to the simulator and completed, the window advances to load new nodes. This strategy balances memory usage with the need to maintain dependency information for nodes that have not yet been issued.

**Key Design Goals:**
- Limit memory usage by loading nodes in windows rather than all at once
- Maintain dependency graph integrity across window boundaries
- Provide dependency-free nodes to the simulator in correct order
- Handle forward dependencies (child nodes loaded before parent nodes)

**Sources:** [src/feeder/et_feeder.cpp:8-21](), [src/feeder/et_feeder.h:24-54]()

## Core Data Structures

The `ETFeeder` maintains four primary data structures to manage windowed reading and dependency tracking:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `dep_graph_` | `unordered_map<uint64_t, shared_ptr<ETFeederNode>>` | Stores all nodes currently in memory, indexed by node ID |
| `dep_free_node_queue_` | `priority_queue<shared_ptr<ETFeederNode>, ..., CompareNodes>` | Priority queue of nodes with all dependencies satisfied, ordered by node ID |
| `dep_free_node_id_set_` | `unordered_set<uint64_t>` | Set of node IDs currently in the dependency-free queue |
| `dep_unresolved_node_set_` | `unordered_set<shared_ptr<ETFeederNode>>` | Nodes with parent dependencies not yet loaded |

### Dependency Graph Data Structure Relationships

```mermaid
graph TB
    ETFeeder["ETFeeder"]
    
    DepGraph["dep_graph_<br/>(map: node_id → ETFeederNode)"]
    DepFreeQueue["dep_free_node_queue_<br/>(priority_queue)"]
    DepFreeSet["dep_free_node_id_set_<br/>(unordered_set)"]
    UnresolvedSet["dep_unresolved_node_set_<br/>(unordered_set)"]
    
    ETFeeder --> DepGraph
    ETFeeder --> DepFreeQueue
    ETFeeder --> DepFreeSet
    ETFeeder --> UnresolvedSet
    
    DepGraph -.->|"contains nodes in"| DepFreeQueue
    DepFreeSet -.->|"tracks IDs of nodes in"| DepFreeQueue
    UnresolvedSet -.->|"subset of nodes in"| DepGraph
    
    Node1["ETFeederNode<br/>(no dependencies)"]
    Node2["ETFeederNode<br/>(unresolved deps)"]
    Node3["ETFeederNode<br/>(pending deps)"]
    
    DepGraph -->|"stores"| Node1
    DepGraph -->|"stores"| Node2
    DepGraph -->|"stores"| Node3
    
    DepFreeQueue -->|"contains"| Node1
    UnresolvedSet -->|"contains"| Node2
```

**Sources:** [src/feeder/et_feeder.h:46-53]()

## Window Reading Process

The windowed reading process is initiated in the constructor and continues throughout the feeder's lifetime as nodes are consumed by the simulator.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Constructor
    participant readGlobalMetadata
    participant readNextWindow
    participant readNode
    participant resolveDep
    
    Constructor->>readGlobalMetadata: Read trace header
    readGlobalMetadata->>trace_: Read GlobalMetadata protobuf
    Constructor->>readNextWindow: Load initial window
    
    loop Until window_size_ nodes read OR no unresolved deps
        readNextWindow->>readNode: Read next node from file
        readNode->>trace_: Read Node protobuf
        readNode->>readNextWindow: Return ETFeederNode
        readNextWindow->>resolveDep: Resolve forward dependencies
    end
    
    readNextWindow->>readNextWindow: Populate dep_free_node_queue_
```

**Sources:** [src/feeder/et_feeder.cpp:8-21](), [src/feeder/et_feeder.cpp:148-176]()

### Window Size and Completion Tracking

The window size is set to `4096 * 256 = 1,048,576` nodes [src/feeder/et_feeder.cpp:9](). This value balances memory usage with the need to maintain sufficient nodes for dependency resolution.

```cpp
// From et_feeder.cpp
ETFeeder::ETFeeder(string filename)
    : trace_(filename), window_size_(4096 * 256), et_complete_(false)
```

The `et_complete_` flag [src/feeder/et_feeder.cpp:9]() tracks whether the end of the trace file has been reached. Once set to `true`, no further window reads are attempted.

**Sources:** [src/feeder/et_feeder.cpp:8-9](), [src/feeder/et_feeder.h:43-44]()

## Dependency Resolution Mechanism

The dependency resolution mechanism handles two scenarios:
1. **Normal Case:** Parent nodes are already loaded when a child node is read
2. **Forward Reference:** A child node is read before its parent nodes

### Node Reading with Dependency Checking

```mermaid
graph TB
    Start["readNode()"]
    ReadProto["Read Node protobuf<br/>from trace_"]
    CheckDeps["Iterate through<br/>node->data_deps()"]
    
    Start --> ReadProto
    ReadProto --> CheckDeps
    
    CheckDeps --> CheckParent{"Parent in<br/>dep_graph_?"}
    
    CheckParent -->|Yes| AddChild["parent->addChild(node)"]
    CheckParent -->|No| MarkUnresolved["node->addDepUnresolvedParentID()<br/>dep_unresolved = true"]
    
    AddChild --> MoreDeps{"More<br/>dependencies?"}
    MarkUnresolved --> MoreDeps
    
    MoreDeps -->|Yes| CheckDeps
    MoreDeps -->|No| CheckUnresolved{"dep_unresolved?"}
    
    CheckUnresolved -->|Yes| AddToUnresolved["dep_unresolved_node_set_<br/>.emplace(node)"]
    CheckUnresolved -->|No| Return["Return node"]
    AddToUnresolved --> Return
```

**Sources:** [src/feeder/et_feeder.cpp:97-121]()

### Dependency Resolution Algorithm

The `resolveDep()` method [src/feeder/et_feeder.cpp:123-146]() is called after each node is read to resolve forward references:

```mermaid
graph TB
    Start["resolveDep()"]
    Iterate["For each node in<br/>dep_unresolved_node_set_"]
    
    Start --> Iterate
    
    Iterate --> GetUnresolved["Get node's<br/>dep_unresolved_parent_ids"]
    GetUnresolved --> CheckEach["For each unresolved parent ID"]
    
    CheckEach --> FindParent{"Parent now in<br/>dep_graph_?"}
    
    FindParent -->|Yes| LinkParent["parent->addChild(node)<br/>Remove from unresolved list"]
    FindParent -->|No| KeepUnresolved["Keep in unresolved list"]
    
    LinkParent --> MoreParents{"More unresolved<br/>parents?"}
    KeepUnresolved --> MoreParents
    
    MoreParents -->|Yes| CheckEach
    MoreParents -->|No| AllResolved{"All parents<br/>resolved?"}
    
    AllResolved -->|Yes| RemoveFromSet["Remove node from<br/>dep_unresolved_node_set_"]
    AllResolved -->|No| UpdateNode["Update node's<br/>unresolved parent list"]
    
    RemoveFromSet --> MoreNodes{"More nodes in<br/>unresolved set?"}
    UpdateNode --> MoreNodes
    
    MoreNodes -->|Yes| Iterate
    MoreNodes -->|No| End["End"]
```

**Sources:** [src/feeder/et_feeder.cpp:123-146]()

## Node Issuance Queue

The dependency-free node queue (`dep_free_node_queue_`) provides nodes to the simulator in a deterministic order. Nodes are prioritized by their ID (lower IDs first) using the `CompareNodes` comparator.

### CompareNodes Comparator

```cpp
// From et_feeder.h
struct CompareNodes : public std::binary_function<
                          std::shared_ptr<ETFeederNode>,
                          std::shared_ptr<ETFeederNode>,
                          bool> {
  bool operator()(
      const std::shared_ptr<ETFeederNode> lhs,
      const std::shared_ptr<ETFeederNode> rhs) const {
    return lhs->getChakraNode()->id() > rhs->getChakraNode()->id();
  }
};
```

The greater-than comparison creates a min-heap, ensuring nodes with lower IDs have higher priority.

**Sources:** [src/feeder/et_feeder.h:13-22]()

### Node Issuance Flow

```mermaid
sequenceDiagram
    participant Simulator
    participant ETFeeder
    participant Queue as dep_free_node_queue_
    participant Graph as dep_graph_
    
    Simulator->>ETFeeder: getNextIssuableNode()
    ETFeeder->>Queue: top() and pop()
    ETFeeder->>ETFeeder: Remove from dep_free_node_id_set_
    ETFeeder-->>Simulator: Return node
    
    Simulator->>Simulator: Execute node
    
    Simulator->>ETFeeder: freeChildrenNodes(node_id)
    ETFeeder->>Graph: Lookup node
    
    loop For each child
        ETFeeder->>ETFeeder: Remove node_id from child's data_deps
        alt child->data_deps().size() == 0
            ETFeeder->>Queue: emplace(child)
            ETFeeder->>ETFeeder: Add to dep_free_node_id_set_
        end
    end
    
    Simulator->>ETFeeder: removeNode(node_id)
    ETFeeder->>Graph: erase(node_id)
    
    alt dep_free_node_queue_.size() < window_size_
        ETFeeder->>ETFeeder: readNextWindow()
    end
```

**Sources:** [src/feeder/et_feeder.cpp:41-50](), [src/feeder/et_feeder.cpp:68-85](), [src/feeder/et_feeder.cpp:29-35]()

## Memory Management and Window Advancement

The window advances when nodes are removed from the dependency graph. The `removeNode()` method [src/feeder/et_feeder.cpp:29-35]() checks if the dependency-free queue size has fallen below the window size and triggers a new window read if needed.

### Window Read Termination Conditions

The `readNextWindow()` method [src/feeder/et_feeder.cpp:148-176]() continues reading until one of two conditions is met:

1. **Window Size Reached:** `num_read >= window_size_`
2. **All Dependencies Resolved:** `dep_unresolved_node_set_.size() == 0`

The second condition is critical: even if the window size quota is reached, reading continues until all forward dependencies are resolved. This ensures that the dependency graph remains consistent.

```cpp
// From et_feeder.cpp:154-165
do {
    shared_ptr<ETFeederNode> new_node = readNode();
    if (new_node == nullptr) {
        et_complete_ = true;
        break;
    }
    
    addNode(new_node);
    ++num_read;
    
    resolveDep();
} while ((num_read < window_size_) || (dep_unresolved_node_set_.size() != 0));
```

**Sources:** [src/feeder/et_feeder.cpp:148-176]()

### Final Queue Population

After reading the window, the feeder scans the entire dependency graph to identify any newly dependency-free nodes and adds them to the issuance queue:

```cpp
// From et_feeder.cpp:167-175
for (auto node_id_node : dep_graph_) {
    uint64_t node_id = node_id_node.first;
    shared_ptr<ETFeederNode> node = node_id_node.second;
    if ((dep_free_node_id_set_.count(node_id) == 0) &&
        (node->getChakraNode()->data_deps().size() == 0)) {
        dep_free_node_id_set_.emplace(node_id);
        dep_free_node_queue_.emplace(node);
    }
}
```

This ensures that nodes which had their dependencies satisfied during the window read are immediately available for issuance.

**Sources:** [src/feeder/et_feeder.cpp:167-175]()

## ETFeeder API Methods

The following table summarizes the key methods involved in windowed node reading:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `readGlobalMetadata()` | Read trace file header | Reads `GlobalMetadata` protobuf message [src/feeder/et_feeder.cpp:87-95]() |
| `readNode()` | Read single node from file | Reads `Node` protobuf, checks dependencies, handles forward references [src/feeder/et_feeder.cpp:97-121]() |
| `readNextWindow()` | Load batch of nodes | Reads up to `window_size_` nodes, resolves dependencies, populates queue [src/feeder/et_feeder.cpp:148-176]() |
| `resolveDep()` | Resolve forward dependencies | Links children to parents as parents are loaded [src/feeder/et_feeder.cpp:123-146]() |
| `addNode()` | Add node to dependency graph | Inserts node into `dep_graph_` [src/feeder/et_feeder.cpp:25-27]() |
| `removeNode()` | Remove completed node | Erases from `dep_graph_`, triggers window advance if needed [src/feeder/et_feeder.cpp:29-35]() |
| `getNextIssuableNode()` | Get next node to execute | Pops from `dep_free_node_queue_` [src/feeder/et_feeder.cpp:41-50]() |
| `freeChildrenNodes()` | Update children after parent completes | Removes parent from children's dependencies, adds to queue if ready [src/feeder/et_feeder.cpp:68-85]() |
| `hasNodesToIssue()` | Check if nodes available | Returns true if `dep_graph_` or `dep_free_node_queue_` not empty [src/feeder/et_feeder.cpp:37-39]() |
| `lookupNode()` | Find node by ID | Returns node from `dep_graph_`, throws if not found [src/feeder/et_feeder.cpp:58-66]() |
| `pushBackIssuableNode()` | Return node to queue | Re-adds node to `dep_free_node_queue_` [src/feeder/et_feeder.cpp:52-56]() |

**Sources:** [src/feeder/et_feeder.cpp:1-176](), [src/feeder/et_feeder.h:24-54]()

## Error Handling

The `ETFeeder` includes error handling for common failure scenarios:

- **File Open Failure:** Constructor throws `runtime_error` if trace file cannot be opened [src/feeder/et_feeder.cpp:10-11]()
- **Unexpected File Closure:** `readGlobalMetadata()` and `readNextWindow()` check file state [src/feeder/et_feeder.cpp:88-91](), [src/feeder/et_feeder.cpp:149-152]()
- **Node Lookup Failure:** `lookupNode()` catches `out_of_range` exception and provides diagnostic message [src/feeder/et_feeder.cpp:58-66]()

**Sources:** [src/feeder/et_feeder.cpp:10-11](), [src/feeder/et_feeder.cpp:58-66](), [src/feeder/et_feeder.cpp:88-91](), [src/feeder/et_feeder.cpp:149-152]()

---

